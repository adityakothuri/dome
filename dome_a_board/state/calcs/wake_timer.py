#!/usr/bin/env python3
"""Pi recovery timer (V6b, critic 2026-12-02_v6_netlist H4; ARCHITECTURE_V6 'Put to the owner' item 3). Agent's pick, needs Adi.
V6c (2 Dec 2026, DECISIONS D-030): the HAT EEPROM and the GPIO26 button input are cut, which frees J1001 circuit 13; the pet is now a
dedicated Pi GPIO (GPIO26, header pin 37, rpi5.md section 1 table) through R1026 1.00 k to DONE, pull-down R1027 4.7 k on the Pi line.

Writes state/calcs/wake_timer.md. Run: .venv/bin/python state/calcs/wake_timer.py
A TPL5010 watchdog timer (state/datasheets/tpl5010.md), supplied from VLOAD by a TPS70933 LDO (state/datasheets/tps709.md),
pulls the Pi buck EN low for its RSTn pulse whenever the Pi has not pulsed its pet line (V6c: a rising edge on GPIO26 at DONE; V6b used the bus-A clock)
within its interval. Every datasheet figure carries its page; [calc] = arithmetic here; ASSUMED / NOT ON FILE = not in the repo.
"""
import math
import pathlib

OUT = pathlib.Path(__file__).with_suffix(".md")

# ---- TPL5010 (tpl5010.md; SNAS651A)
A5, B5, C5 = 0.3177, -136.2571, 34522.4680   # Table 1 set 5, T > 1000 s (p.13)
REXT_MAX = 170e3                             # allowed REXT range 500 ohm to 170 k (p.10)
SET_ACC = 0.006                              # interval setting accuracy +/-0.6 % excluding REXT (p.6)
OSC_ACC = 0.005                              # oscillator accuracy +/-0.5 % (p.6)
OSC_TC = 400e-6                              # +/-400 ppm/C max over -40 to 105 C (p.6)
OSC_LIFE = 0.0024                            # 0.24 % over life (p.6)
OSC_V = 0.004                                # +/-0.4 %/V over VDD (p.6); VDD here is regulated: 1 % of 3.3 V = 0.033 V
T_DONE_MARGIN = 0.020                        # DONE at least 20 ms before the next WAKE (p.9, p.7 tDDONE max = tIP - 20 ms)
T_RST = 0.320                                # RSTn pulse 320 ms typ, no min / max (p.6)
VOL_RST, IOL_RST = 0.3, 1e-3                 # RSTn VOL 0.3 V max at 1 mA (p.6)
I_PIN_MAX = 5e-3                             # input current on any pin +/-5 mA (p.5)
VDD_ABS_MARGIN = 0.3                         # any pin <= VDD + 0.3 V (p.5)
IDD = (35e-9, 50e-9)                         # operation (p.6)
IDD_READ = 400e-6                            # REXT conversion, max (p.6), for 120 ms max (p.7)
T_READ = 0.120
# ---- TPS70933 (tps709.md; SBVS186H)
V_LDO = (3.3 * 0.99, 3.3, 3.3 * 1.01)        # +/-1 % for VOUT >= 3.3 V (p.5)
IGND = (1.3e-6, 2.05e-6)                     # IOUT 0 (p.5)
VIN_ABS = 32.0                               # (p.4)
# ---- Pi buck EN (calcs/pi_uv_cut.md; B10)
R1023, R1007, R1022 = 97.6e3, 10.7e3, 86.6e3
C1018 = 1.0e-6
EN_FALL_MIN = 1.00                           # TPS56837 EN falling threshold min (tps56837.md p.5)
V_CLAMP = 26.0
V_BUS = (9.2, 12.8, 14.6)
IP, IH = 1e-6, 3e-6                          # TPS56837 EN currents, typ (p.5)
# ---- chosen parts [design choice]
REXT = 165e3                                 # R1024 165 k 1 %
REXT_TOL = 0.01
R_SER = 1.5e3                                # R1025 1.50 k, RSTn to EN: 80 % rule on the C1018 discharge peak, EN still pulled under 1.00 V
T_BOOT_PET = 120.0                           # s from the RTC alarm to the Pi's first pet after boot: ASSUMED (Pi boot time NOT ON FILE)
# ---- V6c pet line (B10): Pi GPIO26 -> J1001.13 (PI_TMR_PET) -> R1026 -> DONE (PI_TMR_DONE); R1027 pull-down on PI_TMR_PET
R_PET_SER = 1.00e3                           # R1026 1.00 k [design choice]: limits the current into DONE's input clamp
R_PET_PD = 4.7e3                             # R1027 4.7 k [design choice], under rules.yaml max_pulldown_ohm 5.34 k
PI_VOH_MIN = 2.9                             # RP1 VOH min (rpi5.md section 2, [DOC-GPIO] RP1 table)
PI_3V3_MAX = 3.465                           # Pi 3.3 V + 5 % ASSUMED (tolerance NOT FOUND; rules.yaml e9_source)
PI_PAD_PU_I = 93.6e-6                        # Pi pad pull-up bound 3.465 V / 37 k (rpi5.md section 2; rules.yaml e9_leak_uA)
VIL_FRAC, VIH_FRAC = 0.3, 0.7                # DONE VIL 0.3 x VDD, VIH 0.7 x VDD (tpl5010.md pin 4 row, p.6)
TEMP_SPAN = 45.0                             # C away from 25 C: box air 70 C (starlink_hss.md section 7)


def t_of_r(r):
    """Equation 3 inverse of Equation 1 (p.12, p.14): T = (a RD^2 + b RD + c) / 100, RD = REXT / 100. [calc]"""
    rd = r / 100.0
    return (A5 * rd * rd + B5 * rd + C5) / 100.0


def r_of_t(t):
    """Equation 1 (p.12)."""
    return 100.0 * (-B5 + math.sqrt(B5 * B5 - 4 * A5 * (C5 - 100.0 * t))) / (2 * A5)


def main():
    L = []
    w = L.append
    # self-check of the equation against Table 3 (p.14)
    tbl = [(3600, 124.91e3), (5400, 149.39e3), (7200, 170.00e3)]
    eq_err = max(abs(r_of_t(t) - r) / r for t, r in tbl)
    t_nom = t_of_r(REXT)
    t_lo_r, t_hi_r = t_of_r(REXT * (1 - REXT_TOL)), t_of_r(REXT * (1 + REXT_TOL))
    drift = SET_ACC + OSC_ACC + OSC_TC * TEMP_SPAN + OSC_LIFE + OSC_V * 0.033
    t_min, t_max = t_lo_r * (1 - drift), t_hi_r * (1 + drift)
    window = t_min - T_DONE_MARGIN                  # guaranteed time after the last pet with no cut
    cut_max = 2 * t_max + T_RST                     # latest the cut can come after the last pet
    halt_max = window - T_BOOT_PET                  # longest RTC alarm after the last pet that is never cut
    # RSTn pulling EN: Thevenin of the divider (+ JP1001 fitted)
    rth = 1 / (1 / R1023 + 1 / R1007)
    rth_j = 1 / (1 / R1023 + 1 / R1022 + 1 / R1007)
    def vthev(vbus, jp):
        rt = 1 / (1 / R1023 + (1 / R1022 if jp else 0))
        r = rth_j if jp else rth
        return vbus * R1007 / (rt + R1007) + (IP + IH) * r
    rows = []
    for vb in V_BUS + (V_CLAMP,):
        for jp in (False, True):
            vt = vthev(vb, jp)
            r = rth_j if jp else rth
            v_en_low = VOL_RST + (vt - VOL_RST) * R_SER / (R_SER + r)
            i_sink = (vt - 0) / (R_SER + r)
            rows.append((vb, jp, vt, v_en_low, i_sink))
    en_low_worst = max(r[3] for r in rows if not (r[1] and r[0] == V_CLAMP))
    en_low_jp_clamp = max(r[3] for r in rows if r[1] and r[0] == V_CLAMP)
    i_sink_worst = max(r[4] for r in rows)
    # C1018 discharge peak into RSTn through R1025
    i_peak = max(r[2] for r in rows) / R_SER
    # RSTn above VDD + 0.3 (JP1001 fitted, clamp): current into the pin's clamp, limited by the divider source and R1025
    vdd_min = V_LDO[0]
    over = [(r[0], r[1], (r[2] - (vdd_min + VDD_ABS_MARGIN)) / (R_SER + (rth_j if r[1] else rth))) for r in rows if r[2] > vdd_min + VDD_ABS_MARGIN]
    i_inj = max([o[2] for o in over], default=0.0)
    # supply
    i_q = (IGND[0] + IDD[0], IGND[1] + IDD[1])
    # area: courtyards (state/placement/README.md table for 0402 / 0603 / 0805; SOT-23-5 / -6 ESTIMATED)
    cy = {"U1004 SOT-23-6": 3.9 * 3.4, "U1005 SOT-23-5": 3.9 * 3.4, "R1024 0603": 2.96 * 1.46, "R1025 0603": 2.96 * 1.46,
          "C1019 0402": 1.82 * 0.92, "C1020 0805": 3.40 * 1.96, "C1021 0603": 2.96 * 1.46,
          "R1026 0402": 1.82 * 0.92, "R1027 0402": 1.82 * 0.92}   # V6c pet-line resistors
    area = sum(cy.values())

    checks = [
        ("Equation 1 reproduces TI's Table 3 within 0.5 %", eq_err < 0.005, f"{eq_err*100:.2f} %"),
        ("REXT with its tolerance inside the 170 k limit (p.10)", REXT * (1 + REXT_TOL) <= REXT_MAX, f"{REXT*(1+REXT_TOL)/1e3:.2f} k"),
        ("RSTn pulls EN under the falling threshold minimum 1.00 V (every case but JP1001 fitted during a 26 V clamp)", en_low_worst < EN_FALL_MIN, f"{en_low_worst:.2f} V"),
        ("RSTn sink current at or under the 1 mA of its VOL row (p.6)", i_sink_worst <= IOL_RST, f"{i_sink_worst*1e3:.2f} mA"),
        ("C1018 discharge peak into RSTn at or under 80 % of 5 mA (p.5; ground truth 16.1)", i_peak <= 0.8 * I_PIN_MAX, f"{i_peak*1e3:.2f} mA"),
        ("current into RSTn's clamp above VDD + 0.3 V under 5 mA (p.5)", i_inj < I_PIN_MAX, f"{i_inj*1e3:.3f} mA"),
        ("LDO input at the 26 V clamp under its 32 V abs max", V_CLAMP < VIN_ABS, f"{V_CLAMP/VIN_ABS*100:.0f} %"),
        ("DONE high level: Pi VOH min 2.9 V over VIH 0.7 x VDD max (R1026 carries no DC current: DONE is a CMOS input, the pull-down R1027 is on the Pi side)", PI_VOH_MIN > VIH_FRAC * V_LDO[2], f"{PI_VOH_MIN} V > {VIH_FRAC*V_LDO[2]:.2f} V"),
        ("V6c: DONE low with the Pi pad pull-up bound through R1027 under VIL 0.3 x VDD min (no false pet edge from a floating line)", PI_PAD_PU_I * R_PET_PD < VIL_FRAC * V_LDO[0], f"{PI_PAD_PU_I*R_PET_PD:.2f} V < {VIL_FRAC*V_LDO[0]:.2f} V"),
        ("V6c: Pi high at DONE within VDD + 0.3 V (p.5) with the timer powered", PI_3V3_MAX <= V_LDO[0] + VDD_ABS_MARGIN, f"{PI_3V3_MAX} V <= {V_LDO[0]+VDD_ABS_MARGIN:.3f} V"),
        ("V6c: current into DONE's clamp with the timer unpowered and the Pi driving high, at or under 80 % of 5 mA (p.5; ground truth 16.1)", (PI_3V3_MAX - VDD_ABS_MARGIN) / R_PET_SER <= 0.8 * I_PIN_MAX, f"{(PI_3V3_MAX - VDD_ABS_MARGIN)/R_PET_SER*1e3:.2f} mA"),
        ("guaranteed no-cut window after a pet longer than 1.75 h (the energy calc's T_PET_MAX)", window > 1.75 * 3600, f"{window/3600:.2f} h"),
    ]

    w("# Pi recovery timer: hardware wake / reset by power cycle (V6b, agent's pick, needs Adi)\n")
    w("Generated by `state/calcs/wake_timer.py`. Do not edit by hand. Paper only. Answers critic `2026-12-02_v6_netlist.md` H4 and ARCHITECTURE_V6 'Put to the owner' item 3.\n")
    w("## 1. Why, and what it does\n")
    w("- With the MCU gone nothing brings back a Pi that halts without a valid RTC alarm, misses the alarm, or hangs: from STANDBY only the RTC alarm, "
      "the J2 power-button pads or a 5 V cycle wake a Pi 5, and its watchdog cannot act there (`raspberry_pi_5_power.md` sections 4, 5). The J2 pads' "
      "electrical details are NOT FOUND (`raspberry_pi_5_power.md` section 9), so the timer does not drive J2 (V6c, D-030: only the panel button's bare contact does, B17); a 5 V cycle is: the Pi boots when 5 V is "
      "reapplied (section 4 item 3, with `WAIT_FOR_POWER_BUTTON=0`, the default).")
    w("- **Circuit (B10, 9 parts since V6c):** U1005 TPS70933 (VLOAD -> 3.3 V, EN floating = on) feeds U1004 TPL5010. U1004 RSTn (open drain) pulls the Pi buck EN "
      "(PI_5V_EN) low through R1025 1.50 k; the EN divider R1023 / R1007 is its pull-up. V6c (D-030): DONE is a dedicated Pi line, GPIO26 (header pin 37, rpi5.md section 1) on J1001 circuit 13, "
      "through R1026 1.00 k, with the pull-down R1027 4.7 k on the Pi side: the Pi pets by a low-to-high edge (TPL5010 takes a low-to-high edge as DONE, p.9; tDONE 100 ns min, p.6). "
      "V6b had DONE on the bus-A clock only because J1001 had no free circuit; cutting the HAT EEPROM and the GPIO26 button input freed one. R1024 165 k sets the interval. C1019 0.1 uF at VDD (p.18), C1020 1 uF 100 V and C1021 2.2 uF at the LDO (tps709 p.14, p.15). WAKE unused.")
    w("- **Pet missed -> RSTn low for about 320 ms (p.6) -> EN low -> the buck stops -> the Pi loses 5 V -> 5 V returns -> the Pi boots.** The timer runs from "
      "VLOAD, so it counts while the Pi is halted and its own 3.3 V is off.\n")
    w("## 2. Interval [calc]\n")
    w(f"- Equation 1 / Table 1 set 5 (p.12, p.13); the script reproduces Table 3 (1 h 124.91 k, 1.5 h 149.39 k, 2 h 170.00 k, p.14) within {eq_err*100:.2f} %.")
    w(f"- R1024 = 165 k 1 % (169 k would exceed the 170 k limit at +1 %): nominal {t_nom:.0f} s ({t_nom/3600:.2f} h); with the resistor tolerance "
      f"{t_lo_r:.0f} to {t_hi_r:.0f} s; with the timer's own spread (setting 0.6 %, oscillator 0.5 %, 400 ppm/C over {TEMP_SPAN:.0f} C, 0.24 % life, supply) "
      f"**{t_min:.0f} to {t_max:.0f} s ({t_min/3600:.2f} to {t_max/3600:.2f} h)**.")
    w(f"- After the last pet the timer waits at least tIP - 20 ms and at most 2 x tIP before RSTn (p.9, p.10; tpl5010.md section 6): **never cut within "
      f"{window:.0f} s ({window/3600:.2f} h) of a pet; always cut within {cut_max:.0f} s ({cut_max/3600:.2f} h).**")
    w(f"- **Firmware rule (halt length):** the RTC alarm must fire within {halt_max:.0f} s ({halt_max/60:.0f} min) of the Pi's last pet, allowing "
      f"{T_BOOT_PET:.0f} s from the alarm to the first pet after boot (ASSUMED; Pi boot time NOT ON FILE). Then a Pi waiting for its alarm is "
      "never cut; one that overruns is cut and boots. Longer quiet periods are a chain of short halts (each wake costs a boot: `energy_v6.md` section 2 'forced pets').\n")
    w("## 3. RSTn on the EN node [calc]\n")
    w(f"EN divider source: R1023 || R1007 = {rth/1e3:.2f} k ({rth_j/1e3:.2f} k with JP1001 fitted). RSTn low (VOL 0.3 V max at 1 mA, p.6) through R1025 {R_SER/1e3:.2f} k:\n")
    w("| Bus (V) | JP1001 | EN open-circuit (V) | EN with RSTn low (V) | RSTn sink (mA) |\n|---|---|---|---|---|")
    for vb, jp, vt, vl, isk in rows:
        w(f"| {vb} | {'fitted' if jp else 'open'} | {vt:.2f} | {vl:.2f} | {isk*1e3:.2f} |")
    w("")
    w(f"- EN with RSTn low is at most {en_low_worst:.2f} V, under the TPS56837 falling threshold minimum 1.00 V (tps56837.md p.5): the buck stops. The one exception is the force-on jumper JP1001 fitted DURING a 26 V clamp surge ({en_low_jp_clamp:.2f} V, under the 1.07 V typical but not the 1.00 V minimum): a surge lasts milliseconds, the cut 320 ms.")
    w(f"- C1018 (1.0 uF, the EN filter, pi_uv_cut.md section 5) discharges into RSTn through R1025: peak {i_peak*1e3:.2f} mA, under the 5 mA pin row (p.5); "
      f"time constant {R_SER*C1018*1e3:.1f} ms. After RSTn releases, EN recovers with the {rth*C1018*1e3:.1f} ms filter constant.")
    w(f"- RSTn above VDD + 0.3 V (p.5): only with JP1001 fitted at the 26 V clamp (EN {max(r[2] for r in rows):.2f} V against {vdd_min+0.3:.2f} V); the current "
      f"into the pin's clamp is then at most {i_inj*1e3:.3f} mA (divider source + R1025), against the 5 mA row. With the bus normal the EN node stays under "
      f"{max(r[2] for r in rows if r[0] <= 14.6 and not r[1]):.2f} V.")
    w("- Why the timer is supplied from VLOAD and not from the Pi's 5 V: an unpowered TPL5010 would clamp the EN node through its RSTn pin and the buck could "
      "never start (abs max VDD + 0.3 V, p.5). From VLOAD it is powered before the buck can start. At its own power-up RSTn is LOW during POR and the REXT read "
      "(at most 120 ms, p.7, p.10): the Pi's 5 V comes up that much later the first time a bank is connected. No effect after that.\n")
    w("## 4. Behaviour by state\n")
    w("| State | Timer | Pi 5 V |\n|---|---|---|")
    w(f"| Pi awake, its watchdog task pulsing GPIO26 at least every {window/3600:.2f} h (V6c; was any bus-A read) | pet each interval | never cut |")
    w(f"| Pi halted for its RTC alarm, alarm within {halt_max/60:.0f} min of its last pet | counts; the Pi wakes and pets in time | never cut |")
    w(f"| Pi halted with no alarm, or alarm too far, or alarm missed | no pet | cut for about 320 ms within {cut_max/3600:.2f} h of the last pet; the Pi boots |")
    w("| Pi hung awake (kernel, or the pet task stopped) | no pet | same: power-cycled |")
    w("| Pi hung in user space while a kernel driver still polls bus A | no pet (V6c: the pet is the GPIO, not SCL) | power-cycled (V6b could not: its pet was the bus-A clock) |")
    w("| Pi halted, its 3.3 V off (pads unpowered, raspberry_pi_5_power.md section 6) | R1027 holds DONE low: no false pet | as the rows above |")
    w(f"| Pi powered from its own USB-C on the bench with VLOAD off (timer unpowered) | GPIO26 high drives DONE's clamp through R1026: at most {(PI_3V3_MAX - VDD_ABS_MARGIN)/R_PET_SER*1e3:.2f} mA (section 6) | n/a |")
    w("| Bus below the Pi buck's UV cut | counts; RSTn pulses do nothing (EN already low) | off (hardware UV cut) |")
    w("| JP1001 force-on fitted | still cuts on a missed pet (RSTn wins over R1022, section 3) | cut and reboot as above |")
    w("| Bring-up / disable | remove R1025 | timer has no effect |\n")
    w("## 5. Cost\n")
    w(f"- Standing current from the bus: LDO ground current {IGND[0]*1e6:.1f} / {IGND[1]*1e6:.2f} uA + timer {IDD[0]*1e9:.0f} / {IDD[1]*1e9:.0f} nA = "
      f"{i_q[0]*1e6:.2f} / {i_q[1]*1e6:.2f} uA typ / max (tps709 p.5, tpl5010 p.6) [calc]. REXT read at power-up: 400 uA for 120 ms max (p.6, p.7), once.")
    w("- Energy: the forced pets (`energy_v6.md` section 2) dominate: one short boot per halt longer than 1.75 h.")
    w(f"- **Area: about {area:.0f} mm2 of courtyard, {area*1.5:.0f} mm2 with the 19.1 routing factor 1.5 (ESTIMATE: 0402 / 0603 / 0805 courtyards from "
      "`state/placement/README.md` size table; SOT-23-5 / SOT-23-6 taken as 3.9 x 3.4 mm, NOT from the footprint file).**\n")
    w("## 6. Checks (the script stops if one fails)\n")
    w("| Check | Result | Numbers |\n|---|---|---|")
    bad = []
    for name, ok, txt in checks:
        w(f"| {name} | {'PASS' if ok else 'FAIL'} | {txt} |")
        if not ok:
            bad.append(name)
    w("")
    w("## 7. Open / bench\n")
    w("- tRSTn has a typical value only (320 ms, p.6); whether a 320 ms cut restarts a halted Pi 5 (its 5 V input capacitance and PMIC reset level are NOT ON FILE) "
      "is a bench test: halt without an alarm, wait for the cut, see it boot. If it does not, the cut must be stretched (RC on the EN side or a larger C1018).")
    w("- Pi boot time to its first pet: ASSUMED 120 s.")
    w("- V6c: the pet is a dedicated GPIO (D-030 freed J1001 circuit 13). Firmware duty: a watchdog task that pulses GPIO26 low-high at least every 1.77 h while it is healthy, "
      "and once at boot. The Pi's default pull on GPIO26 after reset is NOT ON FILE (rpi5.md); R1027 holds the line under VIL against the pull-up bound (section 6), and one rising edge at boot is only a pet.")
    OUT.write_text("\n".join(L) + "\n")
    if bad:
        raise SystemExit(f"check failed: {bad}")
    print(f"tIP {t_nom:.0f} s ({t_min:.0f}..{t_max:.0f}); window {window/3600:.2f} h; cut max {cut_max/3600:.2f} h; halt max {halt_max/60:.0f} min; "
          f"EN low {en_low_worst:.2f} V; area {area:.0f} mm2 x1.5 = {area*1.5:.0f}")


if __name__ == "__main__":
    main()
