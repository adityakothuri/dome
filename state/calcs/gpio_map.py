#!/usr/bin/env python3
"""RP2350B GPIO map for Dome A (MCU-004, MCU-009, MCU-013, MCU-014). Writes gpio_map.md.

The function table is NOT typed here: it is parsed from state/datasheets/rp2350b.md section 3
(itself extracted from the RP2350 datasheet, DS p.541-542, and script-checked there). The script
fails (exit 1) on a double-booked pin, a function the datasheet table does not offer on that pin,
or an ADC net on a non-ADC pin.

Revised 2026-11-29 (F-39): the enable pull-down values are no longer typed here. Each one is read from its block file in
state/intent/ (read-only) at run time, and the script fails if a pull-down named below is missing, is not on its net, or is
above the 8.2 k of RP2350 erratum E9 without being listed as a known exception.

Revised again 2026-11-29 (F-40): the block files now give every enable pull-down as 4.7 k. The values are still read, not typed;
the text and the pull-down table now put the pad voltage at the erratum's 120 uA against the off level of the part on each net.

Revised 2026-12-01 (D-022 item 1, CRITIC 2026-12-01 whole design M3): the Starlink boost is removed. SL_BOOST_EN (GPIO24) and SL_PG (GPIO25)
no longer exist; both pins are spare on test pads, as state/intent/B08_mcu.yaml has them (SPARE_GPIO24 on TP805, SPARE_GPIO25 on TP806).
The spare rows are checked against that block file (read-only): net name, package pin and test pad.

Revised 2026-12-02 (D-028 items 2, 3d; revision 2 of state/calcs/pack_isolation_a3.md, PROPOSAL / UNVERIFIED): the spare outputs (B13) and the
env port (B16) are cut, so SP1_EN, SP2_EN, SP_FLT_N, ENV_EN, SP1_IMON, SP2_IMON are gone; their six pins carry the pack-isolation signals
A1_OFF, A2_OFF, P1_WAKE, P2_WAKE, PK_A1_VSENSE, PK_A2_VSENSE. The four new lines have 2.2 k pull-downs (read from B03 / B04 like the others).
Each of the six rows is checked against B08_mcu.yaml (net of that name on the package pin the datasheet table gives).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
src = (ROOT / "state/datasheets/rp2350b.md").read_text().splitlines()

table = {}  # gpio -> dict(pin, F1, F2, F3, F4, F9, F10, F11, ADC, pad)
for line in src:
    m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+)\s*\|(.*)\|\s*$", line)
    if not m:
        continue
    cells = [c.strip().strip("*") for c in m.group(3).split("|")]
    if len(cells) != 10:
        continue
    g = int(m.group(1))
    if g in table:
        continue
    table[g] = dict(pin=int(m.group(2)), F0=cells[0], F1=cells[1], F2=cells[2], F3=cells[3], F4=cells[4],
                    F9=cells[5], F10=cells[6], F11=cells[7], ADC=cells[8], pad=cells[9])
assert sorted(table) == list(range(48)), f"function table incomplete: {len(table)} rows"

# (gpio, net, direction, function column, expected function text or None for SIO/ADC, block, default / note)
PU = "open-drain source, 10 k pull-up to +3V3_AON"

# net -> (pull-down reference, block file). Values are READ from the block file, not typed here.
PULLDOWN = {
    "PI_SHDN_REQ": ("R1019", "B10_pi.yaml"), "PI_5V_EN": ("R1007", "B10_pi.yaml"),
    "CHG_CE_N": ("R122", "B01_charger.yaml"), "CHG_ICHG_HI": ("R116", "B01_charger.yaml"), "CHG_VABS": ("R113", "B01_charger.yaml"),
    "LOAD_EN": ("R601", "B03_hub.yaml"),
    "PORT1_EN": ("R409", "B04_ports.yaml"), "PORT1_ARM": ("R410", "B04_ports.yaml"),
    "PORT2_EN": ("R439", "B04_ports.yaml"), "PORT2_ARM": ("R440", "B04_ports.yaml"),
    "SL_SW_EN": ("R1211", "B12_starlink.yaml"),
    "A1_OFF": ("R356", "B03_hub.yaml"), "A2_OFF": ("R366", "B03_hub.yaml"), "P1_WAKE": ("R427", "B04_ports.yaml"), "P2_WAKE": ("R457", "B04_ports.yaml"),
    "AM_EN": ("R1402", "B14_audiomoth.yaml"), "BTN_LED": ("R1703", "B17_ui.yaml"),
}
E9_MAX = 8.2e3          # "an external pull-down of 8.2 k or less" (state/datasheets/rp2350a.md 6a, DS p.1359, p.1360)
E9_LEAK = 120e-6        # "typically around 120 uA" (same place); typical only, no maximum
KNOWN_OVER = set()         # empty since F-40: R601 (LOAD_EN) was the one exception while the hub block was being redesigned; it is 4.7 k now
PD_F40 = 4.7e3             # the value F-40 gives for every enable pull-down (PHASE1_FINDINGS F-40; 17 then, 16 since R1220 went with the boost, D-022); used only for the text, the table uses what is read
N_PD_BEFORE_D022 = 17      # enable pull-downs in the previous issue of this file (state/calcs/gpio_map.md as generated 2026-11-29, with SL_BOOST_EN / R1220)
# Off level of the part on each enable net: (volts, what it is, source file with page, extra current the part itself sources into the net in A, note).
# Read from the datasheet summaries named; nothing from memory.
NX = (0.5, "NX138BK gate threshold minimum at 25 C (defined at 250 uA; about 0.33 V at 85 C, Fig. 12 p.9 [curve])", "nx138bk.md section 5 (p.7)", 0.0)
OFFLVL = {
    "PI_SHDN_REQ": NX + ("FET on = shutdown request to the Pi",),
    "PI_5V_EN": (1.00, "TPS56837 EN falling threshold minimum", "calcs/pi_rail.md section 7 (tps56837.md p.5)", 1e-6, "pin sources 1 uA typ"),
    "CHG_CE_N": (0.4, "BQ25756 CE VIL maximum (CE low = charging allowed)", "bq25756.md 5.12 (p.13)", 0.0, "above VIL the charger is not guaranteed enabled: loss of charging, the safe direction"),
    "CHG_ICHG_HI": NX + ("FET on = high charge ceiling",),
    "CHG_VABS": NX + ("FET on = absorb level; 1 uA of drain current already shifts the hold voltage by 0.25 V (F-36)",),
    "LOAD_EN": (1.027, "LM74502 EN/UVLO falling threshold minimum", "lm74502.md section 5 (p.5)", 0.0, ""),
    "PORT1_EN": (0.8, "SN74LVC1G74 VIL maximum at 3 to 3.6 V", "sn74lvc1g74.md section 4 (p.6)", 0.0, ""),
    "PORT1_ARM": (0.8, "SN74LVC1G74 VIL maximum at 3 to 3.6 V", "sn74lvc1g74.md section 4 (p.6)", 0.0, ""),
    "PORT2_EN": (0.8, "SN74LVC1G74 VIL maximum at 3 to 3.6 V", "sn74lvc1g74.md section 4 (p.6)", 0.0, ""),
    "PORT2_ARM": (0.8, "SN74LVC1G74 VIL maximum at 3 to 3.6 V", "sn74lvc1g74.md section 4 (p.6)", 0.0, ""),
    "SL_SW_EN": (0.41, "LM74910 EN falling threshold V(ENF) minimum (rising threshold minimum 0.6 V)", "lm74910-q1.md section 5 (p.7)", 0.0, "a switch that is off stays off below 0.6 V; one that is on is only guaranteed to shut down below 0.41 V"),
    "A1_OFF": NX + ("gate of the A1 test load FET Q351 behind 22 k (FET on = test load on); the same line opens stage A1 through the LM74502 OV pin at 1.52 V or more on the line (calcs/pack_isolation_a3.md 3.1)",),
    "A2_OFF": NX + ("gate of the A2 test load FET Q361 behind 22 k; opens stage A2 at 1.52 V or more on the line",),
    "P1_WAKE": NX + ("gate of Q407 behind 22 k: FET on = recovery bypass of dock 1 on, dock pins live behind 4.7 k (PRT-004; calcs/pack_isolation_a3.md 1.3)",),
    "P2_WAKE": NX + ("gate of Q437 behind 22 k: recovery bypass of dock 2 on",),
    "AM_EN": (0.66, "TPS2553 EN threshold minimum", "tps2553.md section 5 (p.6)", 0.0, ""),
    "BTN_LED": NX + ("FET on = LED lit: harmless",),
}
pd_err = []


def read_pd(net):
    ref, fname = PULLDOWN[net]
    txt = (ROOT / "state/intent" / fname).read_text()
    m = re.search(r"^\s*" + ref + r": \{role: \"([^\"]*)\", value: \"([0-9.]+)\s*([kM]?)", txt, re.M)
    if not m:
        pd_err.append(f"{ref} not found in {fname}")
        return None
    val = float(m.group(2)) * {"k": 1e3, "M": 1e6, "": 1.0}[m.group(3)]
    n = re.search(r"^\s*\"?" + re.escape(net) + r"\"?:\s*\{[^\n]*pins: \[([^\]]*)\]", txt, re.M)
    if not n or not re.search(r"\b" + ref + r"\.[12]\b", n.group(1)):
        pd_err.append(f"{ref} is not on net {net} in {fname}")
    if "pull-down" not in m.group(1):
        pd_err.append(f"{ref} in {fname} is not described as a pull-down: '{m.group(1)[:60]}'")
    if val > E9_MAX and net not in KNOWN_OVER:
        pd_err.append(f"{ref} on {net} is {val/1e3:g} k in {fname}: above the 8.2 k of erratum E9")
    return val


PDV = {net: read_pd(net) for net in PULLDOWN}


def k(net):
    v = PDV[net]
    return "?" if v is None else f"{v/1e3:g} k"


def pd(net, more=""):
    return f"{k(net)} pull-down {PULLDOWN[net][0]} on the net: OFF with a blank MCU" + more


M = [
    (0, "I2C_A_SDA", "IO", "F3", "I2C0 SDA", "bus A", "MCU is the only master; pull-up to +3V3_AON"),
    (1, "I2C_A_SCL", "IO", "F3", "I2C0 SCL", "bus A", "as above"),
    (2, "I2C_PI_SDA", "IO", "F3", "I2C1 SDA", "B10 Pi link", "MCU is slave; behind the PCA9306 enabled by the Pi's 3.3 V"),
    (3, "I2C_PI_SCL", "IO", "F3", "I2C1 SCL", "B10 Pi link", "as above"),
    (4, "PI_HEARTBEAT", "in", "SIO", None, "B10", "from a Pi GPIO, series resistor; FT pad"),
    (5, "PI_SHDN_REQ", "out", "SIO", None, "B10", f"active high; {k('PI_SHDN_REQ')} pull-down R1019 on the MCU side of the 1 k gate resistor of the N-FET that pulls the Pi line low (PRT-014)"),
    (6, "PI_3V3_PRESENT", "in", "SIO", None, "B10", "Pi 3.3 V through a series resistor; FT pad"),
    (7, "PI_5V_EN", "out", "SIO", None, "B10 buck EN", pd("PI_5V_EN", ". Also the watchdog power-cycle path (MCU-005)")),
    (8, "PI_5V_PG", "in", "SIO", None, "B10 buck PG",
     "open-drain source, 100 k pull-up to +3V3_AON (R1008; TI's value, calcs/pi_rail.md section 8: 33 uA while PG is low, not the 330 uA of 10 k). "
     "PG reads high with the buck's VIN below 2 V: qualify with PI_5V_EN and LOAD_EN"),
    (9, "CHG_INT_N", "in", "SIO", None, "B1 BQ25756 INT", PU),
    (10, "CHG_STAT1", "in", "SIO", None, "B1 STAT1", PU),
    (11, "CHG_STAT2", "in", "SIO", None, "B1 STAT2", PU),
    (12, "CHG_PG_N", "in", "SIO", None, "B1 PG (solar present)", PU),
    (13, "CHG_CE_N", "out", "SIO", None, "B1 CE", f"default set by a strap pair, one fitted (Gate 1 decision, D-009 item 1): {k('CHG_CE_N')} pull-down R122 as drawn (charger on with a blank MCU), or 10 k pull-up R121"),
    (14, "CHG_ICHG_HI", "out", "SIO", None, "B1 second ICHG resistor FET", f"{k('CHG_ICHG_HI')} pull-down R116. NO FUNCTION since revision 2 of calcs/pack_isolation_a3.md (Q106 and R115 are footprints only): firmware holds the pin low"),
    (15, "CHG_VABS", "out", "SIO", None, "B1 FB divider leg FET", f"{k('CHG_VABS')} pull-down R113: 13.5 V hold voltage with a blank MCU"),
    (16, "INA_ALERT_N", "in", "SIO", None, "B5 INA228 ALERT", PU),
    (17, "RTC_INT_N", "in", "SIO", None, "B9 RV-3028 INT", PU + ". Wake source"),
    (18, "LOAD_EN", "out", "SIO", None, "B6 LM74502 EN", pd("LOAD_EN", ". **Still above 8.2 k in `B03_hub.yaml`**" if (PDV["LOAD_EN"] or 0) > E9_MAX else ". High whenever the load disconnect is closed: the pull-down then carries current all the time (design rule 1)")),
    (19, "PORT1_EN", "out", "SIO", None, "B4 port 1 latch data input", pd("PORT1_EN", ". Port closes only after PORT1_ARM clocks this in")),
    (20, "PORT1_OC_N", "in", "SIO", None, "B4 port 1 latch output read-back", "high = port commanded on; goes low when the hardware trip clears the latch"),
    (21, "PORT2_EN", "out", "SIO", None, "B4 port 2", pd("PORT2_EN")),
    (22, "PORT2_OC_N", "in", "SIO", None, "B4 port 2", "as port 1"),
    (23, "SL_SW_EN", "out", "SIO", None, "B12 LM74910 EN", pd("SL_SW_EN")),
    (24, "SPARE_GPIO24", "", "spare", None, "spare, test pad TP805 (B08)", "freed by D-022 item 1 (was SL_BOOST_EN). No external part on the pin, only the test pad. How firmware parks an unused pin is not in any repo file; erratum E9 applies if its input buffer is left on (`rp2350a.md` 6a)"),
    (25, "SPARE_GPIO25", "", "spare", None, "spare, test pad TP806 (B08)", "freed by D-022 item 1 (was SL_PG). As GPIO24"),
    (26, "SL_FLT_N", "in", "SIO", None, "B12 LM74910 FLT", PU),
    (27, "A1_OFF", "out", "SIO", None, "B3 A stage 1: stage-off line (LM74502 U301 OV) and test load Q351", pd("A1_OFF", ": stage enabled and test load off with a blank MCU. High = stage A1 open; the test load is on for 0.26 to 28 s after the rising edge (one-shot). PROPOSAL (calcs/pack_isolation_a3.md section 3)")),
    (28, "A2_OFF", "out", "SIO", None, "B3 A stage 2: stage-off line (U321 OV) and test load Q361", pd("A2_OFF", ". As A1_OFF")),
    (29, "P1_WAKE", "out", "SIO", None, "B4 dock 1 recovery bypass gate switch Q407", pd("P1_WAKE", ": bypass off, dock pins dead (PRT-004). High = bypass on; firmware pulse of 2 s at most. PROPOSAL (calcs/pack_isolation_a3.md section 1)")),
    (30, "AM_EN", "out", "SIO", None, "B14 AudioMoth USB switch EN", pd("AM_EN")),
    (31, "PORT1_ARM", "out", "SIO", None, "B4 port 1 latch clock", f"{k('PORT1_ARM')} pull-down R410. A rising edge with PORT1_EN high closes the port (calcs/port_switch.md)"),
    (32, "P2_WAKE", "out", "SIO", None, "B4 dock 2 recovery bypass gate switch Q437", pd("P2_WAKE", ". As P1_WAKE")),
    (33, "AUX_FLT_N", "in", "SIO", None, "B14 AudioMoth TPS2553 FAULT", PU),
    (34, "DBG_UART_TX", "out", "F11", "UART0 TX", "debug pads", "test pads only"),
    (35, "DBG_UART_RX", "in", "F11", "UART0 RX", "debug pads", "test pads only"),
    (36, "LED_STATUS", "out", "SIO", None, "on-board LED", ""),
    (37, "BTN_N", "in", "SIO", None, "panel button", "pull-up to +3V3_AON, ESD part (PRT-012). Wake source"),
    (38, "BTN_LED", "out", "F4", "PWM11 A", "button LED ring driver", pd("BTN_LED", " (gate of the LED switch Q1701)")),
    (39, "PORT2_ARM", "out", "SIO", None, "B4 port 2 latch clock", f"{k('PORT2_ARM')} pull-down R440"),
    (40, "PORT1_VSENSE", "adc", "ADC", "ADC0", "B4 port 1 port-side voltage", "divider + clamp: pad is not fault tolerant (F-19)"),
    (41, "PORT1_ISENSE", "adc", "ADC", "ADC1", "B4 port 1 INA181 output", ""),
    (42, "PORT2_VSENSE", "adc", "ADC", "ADC2", "B4 port 2 port-side voltage", "divider + clamp"),
    (43, "PORT2_ISENSE", "adc", "ADC", "ADC3", "B4 port 2 INA181 output", ""),
    (44, "SL_IMON", "adc", "ADC", "ADC4", "B12 LM74910 IMON", "clamped"),
    (45, "SL_VOUT_SENSE", "adc", "ADC", "ADC5", "B12 Starlink output divider on SL_OUT (switched battery bus since D-022; R1226 27 k / R1227 3.3 k)", "divider + clamp; also proves 0 V when off (PWR-021)"),
    (46, "PK_A1_VSENSE", "adc", "ADC", "ADC6", "B3 pack node A1 voltage (2 x 1.00 M / 309 k, follower U351)", "divider + follower on the always-on rail: the follower output cannot exceed the rail. PROPOSAL (calcs/pack_isolation_a3.md section 3)"),
    (47, "PK_A2_VSENSE", "adc", "ADC", "ADC7", "B3 pack node A2 voltage", "as GPIO46"),
]

errors = []
seen_g, seen_n = set(), set()
for g, net, d, col, want, block, note in M:
    if g in seen_g:
        errors.append(f"GPIO{g} double-booked")
    if net in seen_n:
        errors.append(f"net {net} used twice")
    seen_g.add(g)
    seen_n.add(net)
    row = table[g]
    if col in ("F3", "F4", "F11", "F2", "F1") and row[col] != want:
        errors.append(f"GPIO{g}: datasheet {col} is '{row[col]}', map wants '{want}'")
    if col == "ADC" and row["ADC"] != want:
        errors.append(f"GPIO{g}: datasheet ADC cell is '{row['ADC']}', map wants '{want}'")
    if col != "ADC" and d != "" and row["ADC"] and col == "SIO":
        errors.append(f"GPIO{g}: digital net on an ADC pad")
# Spare pins: each must exist in state/intent/B08_mcu.yaml (read-only) as a net of the same name on the MCU package pin the datasheet
# table gives for that GPIO, with a test pad on it.
b08 = (ROOT / "state/intent/B08_mcu.yaml").read_text()
spare_tp = {}
for g, net, d, col, want, block, note in M:
    if col != "spare":
        continue
    n = re.search(r"^\s*" + re.escape(net) + r":\s*\{[^\n]*pins: \[([^\]]*)\]", b08, re.M)
    if not n:
        errors.append(f"spare net {net} not found in B08_mcu.yaml")
        continue
    pins = [x.strip() for x in n.group(1).split(",")]
    if f"U801.{table[g]['pin']}" not in pins:
        errors.append(f"{net}: B08_mcu.yaml has {pins}, the datasheet table puts GPIO{g} on package pin {table[g]['pin']}")
    tps = [x.split(".")[0] for x in pins if x.startswith("TP")]
    if not tps:
        errors.append(f"{net}: no test pad on the net in B08_mcu.yaml")
    spare_tp[g] = tps[0] if tps else "?"
    if tps and tps[0] not in block:
        errors.append(f"{net}: map says '{block}', B08_mcu.yaml has {tps[0]}")
A3_NETS = ("A1_OFF", "A2_OFF", "P1_WAKE", "P2_WAKE", "PK_A1_VSENSE", "PK_A2_VSENSE")
for g, net, d, col, want, block, note in M:
    if net not in A3_NETS:
        continue
    n = re.search(r"^\s*" + re.escape(net) + r":\s*\{[^\n]*pins: \[([^\]]*)\]", b08, re.M)
    pins = [x.strip() for x in n.group(1).split(",")] if n else []
    if f"U801.{table[g]['pin']}" not in pins:
        errors.append(f"{net}: B08_mcu.yaml has {pins or 'no such net'}, the datasheet table puts GPIO{g} on package pin {table[g]['pin']}")
for gone in ("SP1_EN", "SP2_EN", "SP_FLT_N", "ENV_EN", "SP1_IMON", "SP2_IMON", "SPARE_GPIO27", "SPARE_GPIO28", "SPARE_GPIO29", "SPARE_GPIO32", "SPARE_GPIO46", "SPARE_GPIO47"):
    if re.search(r"^\s*" + gone + r":", b08, re.M):
        errors.append(f"net {gone} still exists in B08_mcu.yaml: this map no longer has it")
for gone in ("SL_BOOST_EN", "SL_PG"):
    if re.search(r"^\s*" + gone + r":", b08, re.M) or re.search(r"^\s*" + gone + r":", (ROOT / "state/intent/B12_starlink.yaml").read_text(), re.M):
        errors.append(f"net {gone} still exists in a block file: this map no longer has it")
missing = sorted(set(range(48)) - seen_g)
if missing:
    errors.append(f"GPIOs with no entry: {missing}")
errors += pd_err
for net in PULLDOWN:
    if net not in seen_n:
        errors.append(f"pull-down table names a net that is not in the map: {net}")

n_spare = sum(1 for m_ in M if m_[2] == "")
n_adc = sum(1 for m_ in M if m_[2] == "adc")
n_adc_pads = sum(1 for g_ in table if table[g_]["ADC"])
n_pd_ok = sum(1 for n_ in PULLDOWN if PDV[n_] is not None and PDV[n_] <= E9_MAX)
over = [n_ for n_ in PULLDOWN if PDV[n_] is not None and PDV[n_] > E9_MAX]
L = ["# RP2350B GPIO map\n",
     "Generated by `state/calcs/gpio_map.py`, which parses the function table in `state/datasheets/rp2350b.md` section 3 "
     "(RP2350 datasheet p.541, p.542) and checks every row. Requirements: MCU-004, MCU-009, MCU-013, MCU-014. "
     "Depends on the RP2350B being approved in place of the RP2350A (D-008). Pin numbers are QFN-80 package pins from the same file.\n",
     f"**Check result: {f'PASS, {48 - n_spare} of 48 GPIOs assigned, {n_spare} spare on test pads, no double booking, every peripheral function exists on its pin' if not errors else 'FAIL'}**\n"]
for e in errors:
    L.append(f"- ERROR: {e}")
vals = sorted({v for v in PDV.values() if v is not None})
all_f40 = vals == [PD_F40]
not_met = [n_ for n_ in PULLDOWN if PDV[n_] is not None and (E9_LEAK + OFFLVL[n_][3]) * PDV[n_] >= OFFLVL[n_][0]]
L += ["## Changes in this revision (2026-12-02, D-028 and revision 2 of `calcs/pack_isolation_a3.md`: PROPOSAL / UNVERIFIED)\n",
      "1. **The six pins freed by D-028 are used.** D-028 item 2 took the env port (B16) off the board and item 3d cut the spare outputs (B13): SP1_EN, SP2_EN, SP_FLT_N, ENV_EN, SP1_IMON, SP2_IMON no longer exist in any block file. "
      "Their pins now carry GPIO27 A1_OFF, GPIO28 A2_OFF (A stage off + test load, B03), GPIO29 P1_WAKE, GPIO32 P2_WAKE (dock recovery bypass, B04), GPIO46 / ADC6 PK_A1_VSENSE, GPIO47 / ADC7 PK_A2_VSENSE (pack node voltages, B03). "
      "The script checks each of the six against `state/intent/B08_mcu.yaml` (net on the package pin of the datasheet table).",
      f"2. **Enable pull-downs: {len(PULLDOWN)}.** Gone with their blocks: R1304, R1314 (B13), R1602 (B16). New: R356, R366 (B03), R427, R457 (B04), 2.2 k each, not 4.7 k: {E9_LEAK*2.2e3:.2f} V at the erratum's 120 uA, under the NX138BK's 0.33 V at 85 C.",
      "3. **GPIO14 (CHG_ICHG_HI) has no function.** Q106 and R115 are footprints only since revision 2 of `calcs/pack_isolation_a3.md` (section 4); R116 stays fitted and holds the line low. Firmware drives it low.",
      f"4. Counts: {n_spare} spare digital pins (GPIO24, GPIO25, held for the boost under D-026 item 1); ADC inputs {n_adc} of {n_adc_pads} used.",
      "5. All of this follows a proposal that waits for the BQ25756EVM bench test and the owner's rulings (status lines of B01, B03, B04, B08).\n",
      "## Changes in the revision of 2026-12-01 (D-022 item 1: the Starlink boost is removed)\n",
      f"1. **GPIO24 and GPIO25 are spare.** SL_BOOST_EN (GPIO24, output to the LM5123 UVLO/EN pin) and SL_PG (GPIO25, input from its PGOOD pin) went with the boost (`DECISIONS.md` D-022 item 1; `state/intent/B12_starlink.yaml` no longer has either net). "
      f"`state/intent/B08_mcu.yaml` has them as SPARE_GPIO24 on {spare_tp.get(24, '?')} and SPARE_GPIO25 on {spare_tp.get(25, '?')}; the script now checks the two spare rows against that file (net, package pin, test pad).",
      f"2. **Enable pull-downs: {len(PULLDOWN)}, was {N_PD_BEFORE_D022}.** R1220 (SL_BOOST_EN) is gone, with its row in the pull-down table and its off-level entry (LM5123 UVLO threshold).",
      f"3. Counts: {n_spare} spare digital pins (was 0); ADC inputs {n_adc} of {n_adc_pads} used, unchanged. GPIO45 SL_VOUT_SENSE now reads the divider on SL_OUT, the switched battery bus, not a 30 V rail (`B12_starlink.yaml` R1226 / R1227).",
      "4. No other pin moved.",
      "5. D-026 item 1 (1 Dec 2026, about 23:00): the boost may come back if a passing floorplan has room. If it does, GPIO24 and GPIO25 go back to SL_BOOST_EN and SL_PG as in the previous issue of this file (block file at git bd4deaa), and the two pins are no longer free for the pack-isolation signals.\n",
      "## Changes in the revision of 2026-11-29 (after F-40)\n",
      (f"1. **All {len(PULLDOWN)} enable pull-downs are {PD_F40/1e3:g} k in the block files** (F-40; they were 8.2 k after F-39, 10 k before), LOAD_EN (R601) included: the exception list in the script is empty. "
       if all_f40 else f"1. **Enable pull-down values as read from the block files: {', '.join(f'{v/1e3:g} k' for v in vals)}** (F-40 expected {PD_F40/1e3:g} k everywhere). ")
      + "Each value is read from its block file by the script, not typed. Table rows, design rule 1 and the pull-down section follow; every place that said 8.2 k is updated.",
      f"2. **Pull-down section extended:** the pad voltage at the erratum's 120 uA ({E9_LEAK*PD_F40:.2f} V with {PD_F40/1e3:g} k; it was {E9_LEAK*8.2e3:.2f} V) is now put against the off level of the part on each net, with the source of each level. "
      f"{len(PULLDOWN) - len(not_met)} of {len(PULLDOWN)} nets are under their level on numbers; **{len(not_met)} are not: {', '.join(not_met)}**.",
      "3. Design rule 1: the cost of a line held high is recomputed, and LOAD_EN is named as the enable that is high in every state with the load disconnect closed (`calcs/idle_budget.md`, section \"Enable pull-downs\").",
      "4. No pin moved; the check logic (double booking, function per pin, pull-down present, on its net, 8.2 k or less) is unchanged.\n"]
L += ["| GPIO | Pkg pin | Net | Dir | Function (datasheet column) | Pad | Block | Default state / note |", "|---|---|---|---|---|---|---|---|"]
for g, net, d, col, want, block, note in M:
    row = table[g]
    fn = "SIO (F5)" if col == "SIO" else "none (spare)" if col == "spare" else f"{want} ({col})"
    d = d or "-"
    L.append(f"| {g} | {row['pin']} | {net} | {d} | {fn} | {row['pad']} | {block} | {note} |")
n_out = sum(1 for m in M if m[2] == "out")
L += ["",
      "## Counts",
      f"- Outputs {n_out}, inputs {sum(1 for m in M if m[2] == 'in')}, bidirectional {sum(1 for m in M if m[2] == 'IO')}, ADC {sum(1 for m in M if m[2] == 'adc')}, spare {sum(1 for m in M if m[2] == '')}.",
      f"- **ADC inputs: {n_adc} of {n_adc_pads} used" + (", none free" if n_adc == n_adc_pads else "") + f". Spare digital pins: {n_spare}" + (" (" + ", ".join(f"GPIO{m_[0]} on {spare_tp.get(m_[0], '?')}" for m_ in M if m_[2] == "") + ")" if n_spare else "")
      + ".** A new digital signal can take a spare pin; a new analog signal still means dropping one or adding a converter on I2C (the two debug UART pins are digital only as well).",
      "- Not on GPIOs (dedicated pins, see `datasheets/rp2350b.md`): QSPI flash, USB D+/D-, SWD, RUN, crystal.",
      "- Not wired to the MCU at all: bank voltage and load current (INA228 U501 over I2C), charger rail voltage and charge current (INA228 U103 at 0x41, proposal), PV voltage (BQ25756 ADC registers over I2C, SNS-008), board temperature (SHT40, INA228 die). The two wing-pack NTCs and the A2 pack NTC node are read by the ADS1115 on bus A at 0x48 (`calcs/wing_ntc.md`, D-018; `calcs/pack_isolation_a3.md` 5.4): no MCU pin and no MCU ADC input used.",
      "",
      "## Design rules that go with the map",
      f"1. Every enable net has an external pull-down of 8.2 k or less (`rp2350a.md` 6a, DS p.1359, p.1360: \"an external pull-down of 8.2 k or less\"); the block files use {PD_F40/1e3:g} k on all {len(PULLDOWN)} since F-40. "
      "Firmware leaves the input buffer off on output-only pins (F-19, erratum E9). "
      f"Each enable held high costs 3.3 V / {PD_F40/1e3:g} k = {3.3/PD_F40*1e3:.2f} mA at 3.3 V ({3.47/PD_F40*1e3:.2f} mA at 3.47 V; {3.3/8.2e3*1e3:.2f} mA with 8.2 k, 0.33 mA with 10 k) [calc], "
      f"about {0.333*3.3/PD_F40*1e6:.0f} to {0.417*3.47/PD_F40*1e6:.0f} uA at the battery (`calcs/idle_budget.md`); the four 2.2 k lines cost {3.3/2.2e3*1e3:.2f} mA each while high. In the idle state of that file every one of them rests low. "
      "The ones that can be high at night are CHG_CE_N and CHG_VABS (firmware rules), A1_OFF / A2_OFF while an A pack is held offline after an alarm, and **LOAD_EN, which is high whenever the load disconnect is closed**."
      + (f" **Not yet met by: {', '.join(over)}.**" if over else ""),
      "2. GPIO40 to 47 are not fault tolerant: no more than IOVDD + 0.5 V, which is 0.5 V when the 3.3 V rail is down. Every ADC source that can be live with the rail down gets a high-value divider and a clamp.",
      "3. AUX_FLT_N has one source since D-028, the AudioMoth TPS2553 FAULT (open drain, `tps2553.md`, p.4), with its 10 k pull-up.",
      "4. I2C: the RP2350 has two controllers. I2C0 masters bus A; I2C1 is the slave on the Pi link. No off-board cable is on bus A since D-028 (the env sensor is a USB device on the Pi side). (`calcs/i2c_map.md`.)",
      "5. Pin order within a group may change at placement to shorten routes. Any change is made here first and the script re-run; the schematic follows this file.",
      "",
      "## Enable pull-downs as read from the block files\n",
      "| Net | GPIO | Resistor | Value in the block file | Block file | 8.2 k or less (E9)? | Pad voltage if the E9 leak of about 120 uA still flowed [calc] | Off level of the part on the net | Source | Margin | Leak the resistor carries before that level |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
gp = {m_[1]: m_[0] for m_ in M}
for net, (ref, fname) in sorted(PULLDOWN.items(), key=lambda x: gp[x[0]]):
    v = PDV[net]
    lvl, what, srcf, iself, note = OFFLVL[net]
    if v is None:
        L.append(f"| {net} | {gp[net]} | {ref} | ? | `state/intent/{fname}` | ? | ? | {lvl} V | `{srcf}` | ? | ? |")
        continue
    vp = (E9_LEAK + iself) * v
    marg = f"under by {lvl - vp:.2f} V" if vp < lvl else f"**OVER by {vp - lvl:.2f} V**"
    L.append(f"| {net} | {gp[net]} | {ref} | {k(net)} | `state/intent/{fname}` | {'yes' if v <= E9_MAX else '**NO**'} | {vp:.2f} V{' (incl. the pin current)' if iself else ''} | "
             f"{lvl} V: {what}{'. ' + note if note else ''} | `{srcf}` | {marg} | {(lvl / v - iself) * 1e6:.0f} uA ({(lvl / v - iself) / E9_LEAK:.2f} x typ) |")
L += ["",
      f"- The pad-voltage column is (120 uA + what the part's own pin sources) x R: {E9_LEAK*PD_F40:.2f} V with {PD_F40/1e3:g} k, {E9_LEAK*8.2e3:.2f} V with 8.2 k, {E9_LEAK*10e3:.2f} V with 10 k. The datasheet says only that 8.2 k or less \"will overcome the erroneous leakage\" "
      "(the leak flows while the pad is between VIL and VIH, and VIL is 0.8 V: `rp2350a.md` section 5, DS p.1337); it gives no pad voltage and no maximum for the 120 uA. "
      "So the column is a bound for a pad that the resistor did NOT pull out of the leak region, not a prediction. The last column is the leak current at which the bound reaches the off level.",
      f"- **Under their level on numbers with {PD_F40/1e3:g} k ({len(PULLDOWN) - len(not_met)} nets):** " + ", ".join(n_ for n_ in sorted(PULLDOWN, key=lambda x: gp[x]) if n_ not in not_met) + ". "
      "Detail where the load is: `calcs/pi_rail.md` section 7 (buck EN), `calcs/port_switch.md` section 4.5 (flip-flop inputs), `calcs/pack_isolation_a3.md` 1.3 and 3.1 (the four 2.2 k lines).",
      (f"- **Not under their level on numbers ({len(not_met)} nets): " + ", ".join(not_met) + ".** "
       f"The four NX138BK gates on 4.7 k (CHG_VABS, CHG_ICHG_HI, PI_SHDN_REQ, BTN_LED) have a 0.5 V minimum threshold at 25 C and about 0.33 V at 85 C (`nx138bk.md` section 5, p.7; Fig. 12, p.9 [curve]): {E9_LEAK*PD_F40:.2f} V is above both. "
       f"CHG_CE_N needs 0.4 V or less to be a guaranteed low (`bq25756.md` 5.12, p.13). SL_SW_EN is under the LM74910's 0.6 V rising minimum, so an off switch stays off, but over the 0.41 V below which an on switch is guaranteed to shut down. "
       f"A pull-down that puts all of them under their level at 85 C would be {0.33/E9_LEAK/1e3:.2f} k or less (2.2 k: {E9_LEAK*2.2e3:.2f} V, {3.3/2.2e3*1e3:.1f} mA while high). "
       "Consequences if it happened: CHG_VABS / CHG_ICHG_HI raise the charge voltage or current setting; PI_SHDN_REQ asks the Pi to shut down; CHG_CE_N stops charging; BTN_LED lights. "
       "Decision or a bench check on an A2 part (F-40 still owes it); keeping the input buffer off on these output-only pins removes the leak on any stepping." if not_met else "- Every net is under its level on numbers."),
      f"- Thin but inside: AM_EN, {0.66 - E9_LEAK*PD_F40:.2f} V under the TPS2553's 0.66 V minimum threshold (a leak of {0.66/PD_F40*1e6:.0f} uA, {0.66/PD_F40/E9_LEAK:.2f} x the typical figure, would reach it).",
      "- Not in this table: the 100 k pull-downs on the MCU INPUT nets PI_HEARTBEAT (R1014) and PI_3V3_PRESENT (R1018) in `B10_pi.yaml`, and the port read-back series resistors R411 / R441 "
      "(10 k, MCU inputs; `calcs/port_switch.md` section 4.5 recommends 2.2 k). They are not enables; 100 k cannot hold an affected pad low (F-39).",
      "",
      "## Not yet covered",
      "- Pack isolation: the test load of an A pack on its own line, and a gate for the A stage's recovery bypass (`calcs/pack_isolation_a3.md` 3.3, 3.6, question 9) have no pin. The second A pack's NTC needs none (comparator on the charger's TS pin, read back on ADS1115 AIN2). "
      f"What the map can offer today: {n_spare} digital pins" + (" (GPIO24, GPIO25, held for the boost)" if n_spare == 2 else "") + f", GPIO14 if the 8 A footprints are given up, and {n_adc_pads - n_adc} ADC inputs.",
      "- Charger STAT pins could be dropped (the same status is in I2C registers) if two more pins are needed; MCU-004 lists them, so they stay.",
      "- The port overcurrent trip latches in hardware (flip-flop per port, `calcs/port_switch.md`); PORTn_ARM re-arms it.",
      ]
(pathlib.Path(__file__).parent / "gpio_map.md").write_text("\n".join(L) + "\n")
print(L[2])
for e in errors:
    print("ERROR", e)
sys.exit(1 if errors else 0)
