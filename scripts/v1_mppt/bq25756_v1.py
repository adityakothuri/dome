#!/usr/bin/env python3
"""V1 prototype: drive the BQ25756EVM (charger chip at I2C 0x6B) from the Raspberry Pi.

What it does, every 10 s:
- (re)applies the settings below if the chip has reset (power loss) — detected by EN_MPPT reading 0;
- logs panel and battery voltage/current, the MPPT point and status to a CSV;
- stops charging when a pack is too hot (DS18B20 probe) or the packs are full, and restarts later.

Register facts are from TI's BQ25756 datasheet (SLUSEN5A), as recorded in state/datasheets/bq25756.md:
 16-bit registers are little-endian (low byte at the lower address); current/voltage fields start at bit 2.
Needs: sudo apt install python3-smbus2 (or pip install smbus2); I2C enabled; 1-wire on GPIO26 for the probe.
"""
import csv, glob, os, time, datetime
from smbus2 import SMBus

ADDR = 0x6B          # BQ25756 fixed I2C address (datasheet p.35)
BUS = 1              # Pi GPIO2 / GPIO3

# ---- settings (change here) -------------------------------------------------
VFB_CODE = 0x0D       # REG0x00 VFB_REG: 1504 mV + 2 mV x code -> 1530 mV -> 14.19 V with R28 249k / R64 30.1k
ICHG_MA = 4500        # REG0x02 charge current (includes the Pi/Starlink load on the bus). 4 packs: <= 4500 is safe.
VAC_DPM_MV = 10000    # REG0x08 lowest panel voltage the MPPT sweep may use (EVM's hardware ACUV is 10 V)
FULL_V = 14.15        # packs counted full at/above this ...
FULL_MIN = 30         # ... for this many minutes -> stop charging
RESTART_V = 13.30     # restart charging below this
HOT_C, COOL_C = 45.0, 40.0   # stop charging at/above HOT_C, resume at/below COOL_C
LOG = os.path.expanduser("~/mppt_log.csv")
PERIOD_S = 10


def rd8(b, reg):
    return b.read_byte_data(ADDR, reg)


def wr8(b, reg, val):
    b.write_byte_data(ADDR, reg, val & 0xFF)


def rd16(b, reg):
    return b.read_word_data(ADDR, reg)          # SMBus word = low byte first = little-endian


def wr16(b, reg, val):
    b.write_word_data(ADDR, reg, val & 0xFFFF)


def setbits(b, reg, mask, value):
    v = rd8(b, reg)
    wr8(b, reg, (v & ~mask) | (value & mask))


def s16(v):
    return v - 0x10000 if v & 0x8000 else v


def configure(b):
    """Order matters: current first, then everything else. Datasheet register / bit positions in comments."""
    wr16(b, 0x02, (ICHG_MA // 50) << 2)          # ICHG_REG bits 10:2, 50 mA step (with the EVM's 5 mohm battery shunt)
    setbits(b, 0x15, 0b0011_0000, 0b0000_0000)    # WATCHDOG bits 5:4 = 00 -> disabled (keeps settings if the Pi stops)
    wr8(b, 0x00, VFB_CODE & 0x1F)                 # VFB_REG bits 4:0
    wr16(b, 0x08, (VAC_DPM_MV // 20) << 2)        # VAC_DPM bits 13:2, 20 mV step
    setbits(b, 0x14, 0b0000_0110, 0b0000_0010)    # VBAT_LOWV bits 2:1 = 01 (55 %, TI's LiFePO4 row)
    setbits(b, 0x19, 0b0010_0000, 0b0000_0000)    # EN_PFM bit 5 = 0 (fixed frequency)
    setbits(b, 0x1A, 0b0000_0111, 0b0000_0011)    # FULL_SWEEP_TMR bits 2:1 = 01 (10 min), EN_MPPT bit 0 = 1
    setbits(b, 0x2B, 0b1100_0000, 0b1000_0000)    # ADC_EN bit 7 = 1, ADC_RATE bit 6 = 0 (continuous)


def set_charge(b, on):
    setbits(b, 0x17, 0b0000_0001, 1 if on else 0)  # EN_CHG bit 0


def read_all(b):
    return dict(
        vac=rd16(b, 0x31) * 0.002,                       # VAC_ADC, 2 mV/LSB
        iac=s16(rd16(b, 0x2D)) * 0.0008,                  # IAC_ADC, 0.8 mA/LSB with a 5 mohm input shunt (check R2 = 5 mohm)
        vbat=rd16(b, 0x33) * 0.002,                       # VBAT_ADC, 2 mV/LSB
        ibat=s16(rd16(b, 0x2F)) * 0.002,                  # IBAT_ADC, 2 mA/LSB, signed
        vmpp=((rd16(b, 0x1F) >> 2) & 0x0FFF) * 0.020,     # VAC_MPP bits 13:2, 20 mV
        mppt=rd8(b, 0x22) & 0x03,                         # MPPT_STAT: 0 off, 1 on/idle, 2 sweeping, 3 MPP found
        en_chg=rd8(b, 0x17) & 0x01,
    )


def pack_temp():
    for f in glob.glob("/sys/bus/w1/devices/28-*/w1_slave"):
        try:
            txt = open(f).read()
            if "YES" in txt:
                return int(txt.rsplit("t=", 1)[1]) / 1000.0
        except (OSError, ValueError):
            pass
    return None   # no probe -> treated as unsafe (no charging)


def main():
    full_since = None
    new = not os.path.exists(LOG)
    with SMBus(BUS) as b, open(LOG, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["time", "vac_V", "iac_A", "pin_W", "vbat_V", "ibat_A", "pout_W", "vmpp_V", "mppt_stat", "charging", "pack_C", "note"])
        configure(b)
        while True:
            note = ""
            try:
                if rd8(b, 0x1A) & 0x01 == 0:          # EN_MPPT back at 0 -> chip was reset -> re-apply settings
                    configure(b)
                    note = "reconfigured"
                r = read_all(b)
                t = pack_temp()
                want = bool(r["en_chg"])
                if t is None or t >= HOT_C:
                    want, note = False, (note + " hot/no-probe").strip()
                elif t <= COOL_C and not r["en_chg"] and r["vbat"] < RESTART_V:
                    want, full_since = True, None
                if r["vbat"] >= FULL_V and r["en_chg"]:
                    full_since = full_since or time.time()
                    if time.time() - full_since >= FULL_MIN * 60:
                        want, note = False, (note + " full").strip()
                else:
                    full_since = None if r["vbat"] < FULL_V else full_since
                if want != bool(r["en_chg"]):
                    set_charge(b, want)
                w.writerow([datetime.datetime.now().isoformat(timespec="seconds"), f"{r['vac']:.2f}", f"{r['iac']:.3f}",
                            f"{r['vac'] * r['iac']:.1f}", f"{r['vbat']:.3f}", f"{r['ibat']:.3f}", f"{r['vbat'] * r['ibat']:.1f}",
                            f"{r['vmpp']:.2f}", r["mppt"], int(want), "" if t is None else f"{t:.1f}", note])
                fh.flush()
            except OSError as e:                          # charger asleep (no sun and no battery) or a loose wire
                w.writerow([datetime.datetime.now().isoformat(timespec="seconds")] + [""] * 10 + [f"i2c error {e}"])
                fh.flush()
            time.sleep(PERIOD_S)


if __name__ == "__main__":
    main()
