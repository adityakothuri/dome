#!/usr/bin/env python3
"""Two LF-H1P6S4R2WRH-V1 packs in parallel as battery A (working direction, CAD_SYNC exchange 34, NOT approved).
Electrical consequences as calculations and a proposal only. Nothing in state/intent, SPEC.md or the netlist is changed.
Every constant names the repo file it came from (and the datasheet page where that file carries one).
Pack figures are vendor-page records in DECISIONS.md / CAD_SYNC.md: there is no pack datasheet file in this repo, so no page.
Output: state/calcs/two_pack_a.md
Requirements touched (none marked): PRT-003, PRT-009, PWR-003, PWR-006, PWR-010, SNS-005, SNS-007, INT-003.
"""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from eseries import nearest, fmt   # read only

out = []
P = out.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


# ================================================================ INPUTS
SRC_PACK = "DECISIONS.md D-018 (line 185) and CAD_SYNC.md exchange 34 (line 175); vendor-page record, no datasheet file, no page"
V_NOM, V_MAX, V_CUT = 12.8, 14.6, 8.0      # D-018; cut-off "set at >= 8 V"
PACK_WH = 57.6                             # D-018
PACK_AH = PACK_WH / V_NOM                  # 4.5 Ah [calc], same as idle_budget.py line 148 and the task brief
I_PACK = 7.0                               # D-018: 7 A (CAD_SYNC exchange 13: "7 A protection + 7 A PTC")
I_STD, I_MAXC = 2.25, 3.45                 # D-018: charge standard / maximum per pack
LEAD_AWG, LEAD_LEN = 18, 0.152             # CAD_SYNC.md exchange 13 (line 100): "18 AWG leads 152 mm"
OLD_A = dict(name="PR-CU-R567", wh=84.0, ah=6.6, lead=0.305)   # D-018, battery_side.py
T_AIR, T_BOARD = 70.0, 85.0                # battery_side.py (PHASE1_FINDINGS F-30)

# physical constants (battery_side.py lines 41 to 45)
RHO_CU, ALPHA_CU = 1.7241e-8, 0.00393


def r_per_m(awg):
    d = 0.127e-3 * 92 ** ((36 - awg) / 39)
    return RHO_CU / (math.pi * d * d / 4)


def wire(awg, length_one_way, t):
    return 2 * length_one_way * r_per_m(awg) * (1 + ALPHA_CU * (t - 20.0))


# fuse: Littelfuse LP MINI 0891 (fuses_lowprofile.md section 2: LPM p.1 table, p.2 curve; battery_side.py lines 49 to 52)
FUSE_R = {10: (7.59e-3, 9.70e-3), 15: (4.70e-3, 5.0e-3)}     # cold typ / at rated current (97 mV at 10 A, 75 mV at 15 A)
FUSE_I2T = {7.5: 53.0, 10: 102.0, 15: 198.0, 20: 420.0}      # p.1 list as copied in fuses_lowprofile.md line 38
FUSE_V, FUSE_IR = 58.0, 1000.0
OPEN = [(1.10, 360000, None), (1.35, 0.75, 120), (2.00, 0.15, 5), (3.50, 0.08, 0.25), (6.00, 0.03, 0.1)]
rerate = lambda t: (110.0 - 0.15 * (t + 40.0)) / 100.0       # [curve]
# connector: Mini-Fit Jr with HCS terminals, wire-to-board (molex_ps-45750-001-001_minifit_plus_hcs.txt p.9; battery_side.py lines 57 to 64; connectors.md slot 2)
HCS_18_4, HCS_18_2, HCS_18_6, HCS_16_2 = 9.5, 10.5, 8.5, 12.5
R_CONTACT = 10e-3                          # Molex PS-5556 p.10: 10 mohm initial maximum; HCS figure NOT FOUND (battery_side.py line 63)
MEGA_16 = (15.0, 17.0)                     # connectors.md slot 3.2 (MEGA-PS p.7): 2 circuit, 16 AWG bare / tinned
# input stage FETs (battery_input_stage.md 4.5; battery_side.py lines 66 to 69)
PAIR_A = (2.23e-3, 2.69e-3, 4.17e-3)       # SQJA36EP + BSC014N06NS: typ 25 C / max 25 C / max 125 C
# port path (port_switch.md sections 0, 3, 3a, 5a; port_switch.py lines 26, 27, 45, 70, 71)
PAIR_P = (2.40e-3, 2.90e-3, 4.54e-3)       # 2 x BSC014N06NS
RSH_P, RSH_P_TOL, RSH_P_TCR = 2e-3, 0.01, 275e-6
PORT_TRIP = (9.35, 10.72)
DOCK_RMAX, DOCK_RMIN_ASSUMED, DOCK_IDER = 25e-3, 10e-3, 7.2
HARNESS_AWG, HARNESS_LEN = 16, 0.3         # port_switch.md section 0 ("harness, 0.3 m"); connectors.md slot 2 (16 AWG)
# bank shunt and monitor (battery_side.md section 3; css2h-2512r-1l00f.md p.1, p.3; ina228.md p.3, p.5)
RSH, RSH_P70, INA_FS1 = 1e-3, 5.0, 40.96e-3
# stage standing current (battery_input_stage.md 4.8) and stage timing (same file section 5; low_voltage.md 3.4)
STAGE_IQ = (68.6e-6, 91.4e-6)
STAGE_ON = (0.14, 0.77, 0.96)              # s after mating: earliest / latest at 9.2 V / latest at 8.0 V
R303, V_REV_LOOP = 4.7e3, 29.2             # bypass resistor; reversed pack against a 14.6 V bus (battery_input_stage.md 4.2, 4.6)
# loads (low_voltage.md 3.1 table; battery_side.md 1.2)
LOADS = [("12.80 V, nominal", 7.83), ("11.00 V, firmware load cut", 9.11), ("10.50 V, boost design minimum", 9.54),
         ("9.20 V, old cut-off (the 10.9 A figure of battery_side.md)", 10.89), ("8.77 V, lowest voltage the Starlink switch stays closed", 11.39)]
# charger (charger_bq25756.py lines 20 to 34; bq25756.md 5.2 p.8, p.24; 5.4 p.9, p.29; 5.7 p.10, p.11, p.27)
K_ICHG = (48.0, 50.0, 52.0)
I_CEILING = 8.0
VT1, VT5 = 0.7325, 0.34375
RT1_FIT, RT2_FIT = 9.09e3, 226e3           # R119, R120 (B01_charger.yaml lines 90, 91)
REGN = (4.8, 5.0, 5.2)                     # bq25756.md 5.9 (p.11)
NTC_R25, NTC_B = 10e3, 3380.0              # ASSUMED (charger_bq25756.py line 43; part NOT FOUND)
CMP_VOS, CMP_HYST, CMP_VOL, CMP_IQ = 8e-3, 15e-3, 0.35, (4.7e-6, 9e-6)   # tlv7022.md (p.8); port_switch.py line 50
# idle budget (idle_budget.md totals table) and its conversion factors
IDLE = {"A. INA228 continuous, ports off": (472, 984), "B. INA228 continuous, both ports on": (646, 1226),
        "C. INA228 duty-cycled, ports off": (262, 532), "D. INA228 duty-cycled, both ports on": (436, 774)}
POLY = 1092.0
DIODE_HOT = 7.0                            # uA, ASSUMED hot maximum per PMEG diode (idle_budget.md "What this says" item 7)
# thermal.md line 39 / 171: pack internal resistance ASSUMED 50 mohm (NOT FOUND anywhere)
R_PACK_ASSUMED = 50e-3
# trace widths: IPC-2221B as trace_widths.md (outer layer, 20 C rise, 0.035 mm copper)
K_OUT, DT_TR, T_CU_MIL = 0.048, 20.0, 0.035 / 0.0254


def width_mm(i):
    a = (i / (K_OUT * DT_TR ** 0.44)) ** (1 / 0.725)
    return a / T_CU_MIL * 0.0254


def band(x):
    if x <= 0.80:
        return "inside the 80 % rule"
    if x < 1.10:
        return "over 80 %, holds"
    if x < 1.35:
        return "MAY OPEN"
    return "opens"


def opens(i, a, t=25.0):
    x = i / (a * rerate(t))
    if x < 1.10:
        return f"{x * 100:.0f} %: never"
    if x < 1.35:
        return f"{x * 100:.0f} %: not guaranteed to open"
    for k in range(len(OPEN) - 1, 0, -1):
        if x >= OPEN[k][0]:
            return f"{x * 100:.0f} %: opens within {OPEN[k][2]:g} s"


# ---------------------------------------------------------------- path resistances, pack terminals to BAT_BANK (board copper NOT in it: no layout)
lead = (wire(LEAD_AWG, LEAD_LEN, 20.0), wire(LEAD_AWG, LEAD_LEN, T_AIR))
harn = (wire(HARNESS_AWG, HARNESS_LEN, 20.0), wire(HARNESS_AWG, HARNESS_LEN, T_AIR))
A_ELEMS = [("Pack leads, 2 x 152 mm 18 AWG", lead[0], lead[1], "copper at 20 C / 70 C [calc]; length CAD_SYNC exchange 13"),
           ("Header contacts, + and -", 0.0, 2 * R_CONTACT, "0 / Molex 10 mohm limit each (PS-5556 p.10)"),
           ("Fuse 0891010", FUSE_R[10][0], FUSE_R[10][1], "cold typ / at rated current (LPM p.1)"),
           ("Stage FET pair", PAIR_A[0], PAIR_A[2], "typ 25 C / max 125 C (battery_input_stage.md 4.5)")]
shp = (RSH_P * (1 - RSH_P_TOL), RSH_P * (1 + RSH_P_TOL) * (1 + RSH_P_TCR * 60))
dock = (2 * DOCK_RMIN_ASSUMED / 2, 2 * DOCK_RMAX / 2)
W_ELEMS = [("Wing pack leads, 2 x 152 mm 18 AWG", lead[0], lead[1], "as above"),
           ("Mini-Fit contacts: wing carrier, A carrier, J401 (6 contacts)", 0.0, 6 * R_CONTACT, "0 / 10 mohm each; carriers are D-010 (PROPOSED)"),
           ("Dock pins, two in parallel per pole, two poles", dock[0], dock[1], "ASSUMED 10 mohm per pin / 25 mohm maximum (port_switch.md 3a; D-018)"),
           ("Harness, 2 x 0.3 m 16 AWG", harn[0], harn[1], "copper at 20 C / 70 C [calc]; port_switch.md section 0"),
           ("Port shunt 2 mohm", shp[0], shp[1], "-1 % / +1 % and 275 ppm/C x 60 C (port_switch.py line 45)"),
           ("Port FET pair", PAIR_P[0], PAIR_P[2], "typ 25 C / max 125 C (port_switch.md 5a)")]
RA = (sum(e[1] for e in A_ELEMS), sum(e[2] for e in A_ELEMS))
RW = (sum(e[1] for e in W_ELEMS), sum(e[2] for e in W_ELEMS))
RA_NOCONT = RA[1] - 2 * R_CONTACT          # high corner without the contact limit


def share(target, others, x):
    g = [1 / (target + x)] + [1 / (o + x) for o in others]
    return g[0] / sum(g)


# ================================================================ HEADER
P("# Two LF-H packs in parallel as battery A: electrical consequences (calculation and proposal only)\n")
P("Generated by `state/calcs/two_pack_a.py`. New file (2026-11-30). **Working direction relayed by the enclosure side (CAD_SYNC exchange 34), not approved by Adi.** "
  "Nothing in `state/intent/`, `SPEC.md` or the netlist is changed by this file. [calc] = arithmetic here. ASSUMED = not from a datasheet. NOT FOUND = not in this repo. Nothing is measured.\n")
P("**The change.** Battery A becomes two BatterySpace LF-H1P6S4R2WRH-V1 packs in parallel, inside the main unit, instead of one PR-CU-R567 bar. The wings stay one LF-H each on the two dock ports. The bank is 2 to 4 identical packs.\n")
P("## 0. Inputs\n")
table(["Input", "Value", "Source"], [
    ["LF-H pack: voltage, energy", f"{V_NOM} V nominal, {V_MAX} V charge, {PACK_WH} Wh", SRC_PACK],
    ["LF-H pack: capacity", f"{PACK_AH:.1f} Ah", "57.6 Wh / 12.8 V [calc], as `idle_budget.py` line 148"],
    ["LF-H pack: discharge limit", f"{I_PACK:.0f} A protection + 7 A polyswitch", "D-018; CAD_SYNC exchange 13 (line 100)"],
    ["LF-H pack: charge", f"{I_STD} A standard, {I_MAXC} A maximum", "D-018 (line 185)"],
    ["LF-H pack: cut-off", "\"set at >= 8 V\"", "D-018 (line 185)"],
    ["LF-H pack: leads", f"{LEAD_AWG} AWG, {LEAD_LEN * 1e3:.0f} mm", "CAD_SYNC exchange 13 (line 100)"],
    ["LF-H pack: NTC", "none inside; a 10 k NTC is taped to each pack", "D-018 item 3; CAD_SYNC exchange 34"],
    ["LF-H pack: internal resistance, short-circuit current, protection thresholds and delays, charge over-current protection, temperature limits, discharge curve", "**NOT FOUND**", "no pack datasheet in `state/datasheets/` or `refs/datasheets/`"],
    ["Pack internal resistance used as an indication", f"{R_PACK_ASSUMED * 1e3:.0f} mohm ASSUMED", "`thermal.md` line 39 (its own assumption)"],
    ["Fuse 0891 (LP MINI): 10 A", "7.59 mohm cold, 9.7 mohm at rated current, I2t 102 A2s, 58 V, 1000 A interrupting", "`fuses_lowprofile.md` section 2 (LPM p.1); re-rating curve p.2"],
    ["Mini-Fit HCS, 18 AWG, wire-to-board", f"2 circuits {HCS_18_2} A, 4 circuits {HCS_18_4} A, 6 circuits {HCS_18_6} A", "`molex_ps-45750-001-001_minifit_plus_hcs.txt` p.9 (`battery_side.py` lines 57 to 64)"],
    ["Mini-Fit contact resistance", "10 mohm initial maximum", "Molex PS-5556 p.10 (`battery_side.py` line 63); HCS figure NOT FOUND"],
    ["Stage FET pair (SQJA36EP + BSC014N06NS)", "2.23 typ / 2.69 max at 25 C / 4.17 mohm at 125 C", "`battery_input_stage.md` 4.5 (sqja36ep.md p.2; bsc014n06ns.md p.5, p.9)"],
    ["Port path: FET pair, shunt, trip", "2.40 / 2.90 / 4.54 mohm; 2 mohm; trip 9.35 to 10.72 A", "`port_switch.md` sections 3, 5a"],
    ["Dock pins", "25 mohm maximum per pin, two per pole; 10 mohm minimum ASSUMED; 7.2 A de-rated", "`port_switch.md` 3a (D-018 record, no datasheet)"],
    ["Loads", "Starlink 66 W + Pi 5 A: 7.83 A at 12.8 V to 11.39 A at 8.77 V; 10.9 A at 9.2 V", "`low_voltage.md` 3.1; `battery_side.md` 1.2"],
    ["Charger ICHG pin", "ICHG_MAX = KICHG / RICHG, KICHG 48 / 50 / 52 A x kohm", "`bq25756.md` 5.2 (p.8, p.24); `charger_bq25756.py` line 21"],
    ["Charger TS thresholds", "cold 73.25 %, hot 34.375 % of REGN; RT1 9.09 k, RT2 226 k", "`bq25756.md` 5.7 (p.10, p.11, p.27); `charger_bq25756.md` section 5"],
    ["Input stage (D-017)", "68.6 / 91.4 uA; on 0.14 to 0.77 s after mating (0.96 s at 8 V); off 1.6 to 2.0 s", "`battery_input_stage.md` 4.8, section 5; `low_voltage.md` 3.4"],
    ["Module sizes", "read from the files at run time", "`state/placement/modules/b03_hub.json`, `conn_battery.json`, `b04_port.json`, `b04_shared.json`"]])

P("Path resistance, pack terminals to the bank node BAT_BANK. Board copper is NOT in it (no layout).\n")
table(["Battery A path, per pack", "Low (mohm)", "High (mohm)", "Basis"], [[n, f"{lo * 1e3:.2f}", f"{hi * 1e3:.2f}", b] for n, lo, hi, b in A_ELEMS]
      + [["**Total**", f"**{RA[0] * 1e3:.1f}**", f"**{RA[1] * 1e3:.1f}**", f"high corner without the 20 mohm contact limit: {RA_NOCONT * 1e3:.1f} mohm"]])
table(["Wing path, per pack", "Low (mohm)", "High (mohm)", "Basis"], [[n, f"{lo * 1e3:.2f}", f"{hi * 1e3:.2f}", b] for n, lo, hi, b in W_ELEMS]
      + [["**Total**", f"**{RW[0] * 1e3:.1f}**", f"**{RW[1] * 1e3:.1f}**", ""]])
P(f"- A battery A path is {RA[0] * 1e3:.0f} to {RA[1] * 1e3:.0f} mohm. A wing path is {RW[0] * 1e3:.0f} to {RW[1] * 1e3:.0f} mohm. Most of each spread is the contact limit (0 to 10 mohm per contact), which is a maximum, not a likely value.")
P("- The pack's own resistance is in series with each path and is NOT FOUND. Every sharing and inrush figure below is given twice: with zero pack resistance (the bound) and with the 50 mohm that `thermal.md` assumes (an indication).\n")

# ================================================================ 1. ARCHITECTURE
P("## 1. How to connect two packs in A: three options\n")
P("- **(i)** Two headers. Each has its own fuse and its own reverse-battery stage (the D-017 circuit). They join at BAT_BANK.")
P("- **(ii)** Two headers and two fuses, joined after the fuses into one shared stage.")
P("- **(iii)** The two packs' leads are joined in the harness and arrive on one header, one fuse, one stage.\n")

# 1.1 reversed pack
P("### 1.1 One pack plugged in reversed while the other is connected correctly\n")
loop_i = 2 * (lead[0] + FUSE_R[10][0] + PAIR_A[0])
loop_ii = 2 * (lead[0] + FUSE_R[10][0])
loop_iii = 2 * lead[0]
loop_i_hi, loop_ii_hi, loop_iii_hi = 2 * RA[1], 2 * (RA[1] - PAIR_A[2]), 2 * lead[1]


def ifault(r, x=0.0):
    return V_REV_LOOP / (r + 2 * x)


rows = [["(i) own stage each", "The reversed pack's own stage stays open. Its bus-side FET holds 29.2 V (49 % of 60 V). The good pack and the bus do not move.",
         f"Only in the three windows of D-017: {ifault(loop_i):.0f} A bound, {ifault(loop_i, R_PACK_ASSUMED):.0f} A with 50 mohm packs. Two 10 A fuses are in the loop.",
         f"{ifault(loop_i) / FUSE_IR * 100:.0f} % of the fuse's 1000 A interrupting rating on the bound", "**Protected, except in the D-017 windows** (section 5.6)"],
        ["(ii) shared stage", "The two packs are joined in series through the two fuses, before the stage. The stage is not in the loop and cannot act. Its supply node sits near 0 V.",
         f"{ifault(loop_ii):.0f} A bound, {ifault(loop_ii, R_PACK_ASSUMED):.0f} A with 50 mohm packs, at once, at the plug contacts.",
         f"**{ifault(loop_ii) / FUSE_IR * 100:.0f} % of the 1000 A interrupting rating on the bound**", "**Not protected.** Only the fuses and the packs' own protection act"],
        ["(iii) joined in the harness", "The two packs are joined in series at the splice, off the board. No fuse and no board part is in the loop.",
         f"{ifault(loop_iii):.0f} A bound, {ifault(loop_iii, R_PACK_ASSUMED):.0f} A with 50 mohm packs, in the harness.",
         "no fuse in the loop", "**Not protected.** Only the packs' own protection acts. The board cannot even see it"]]
table(["Option", "What happens", "Fault current: 29.2 V round the loop [calc]", "Against the fuse", "Verdict"], rows)
P(f"- Loop resistance without the packs, low corner: (i) {loop_i * 1e3:.1f} mohm, (ii) {loop_ii * 1e3:.1f} mohm, (iii) {loop_iii * 1e3:.1f} mohm. Pack resistance and the delay of the pack's protection are NOT FOUND, so the real current is not known; the bound is what the fuse must be able to break.")
P("- In (i), with the fuses at 6 times their rating or more, the fuse table gives opening within 0.1 s (`battery_side.py` line 51). Both fuses are in the loop; either one clears it.")
P(f"- In (i) a reversed pack left in place drains the good pack through the bypass resistor R303: {V_REV_LOOP / R303 * 1e3:.1f} mA, {V_REV_LOOP ** 2 / R303 * 1e3:.0f} mW in the resistor (73 % of an ASSUMED 0.25 W, `battery_input_stage.md` 4.2). "
  f"That is {V_REV_LOOP / R303 * 24:.2f} Ah a day, {V_REV_LOOP / R303 * 24 / PACK_AH * 100:.1f} % of one pack a day [calc]. With one pack in A this happened only with sun or a wing on the bus. With two it happens whenever the second pack is the reversed one.")
P("- The series pair is 29.2 V. The LP MINI fuse is rated 58 V DC (50 %). A 32 V MINI (the fallback in `connectors.md` 10.1) would be at 91 %: keep the 58 V part.\n")

# 1.2 different state of charge
P("### 1.2 Packs at different states of charge are joined\n")
P("The LM74502 is a switch, not an ideal diode: once on, current flows both ways (`lm74502.md` line 158, datasheet p.1). So in every option the fuller pack charges the emptier one as soon as they are joined. "
  "Nothing limits it but resistance. The current is the voltage difference divided by the loop resistance [calc].\n")
loops = [("(i)", 2 * RA[0], 2 * RA[1]), ("(ii)", 2 * (RA[0] - PAIR_A[0]), 2 * (RA[1] - PAIR_A[2])), ("(iii)", loop_iii, loop_iii_hi + 2 * R_CONTACT)]
dvs = [0.1, 0.2, 0.5, 1.0, 2.0, V_MAX - V_CUT]
rows = []
for dv in dvs:
    r = [f"{dv:.1f} V" + (" (full on charge against a pack at cut-off: the largest possible)" if dv > 5 else "")]
    for n, lo, hi in loops:
        r.append(f"{dv / hi:.0f} to {dv / lo:.0f} A")
    r.append(f"{dv / (2 * RA[1] + 2 * R_PACK_ASSUMED):.1f} to {dv / (2 * RA[0] + 2 * R_PACK_ASSUMED):.1f} A")
    rows.append(r)
table(["Voltage difference", "(i), zero-ohm packs", "(ii), zero-ohm packs", "(iii), zero-ohm packs", "(i) with 50 mohm per pack (ASSUMED)"], rows)
rows = []
for lab, lim in ((f"{I_MAXC} A (maximum charge of the receiving pack)", I_MAXC), (f"{I_PACK:.0f} A (protection of the giving pack)", I_PACK), ("10 A (fuse rating)", 10.0)):
    rows.append([lab, f"{lim * 2 * RA[0]:.2f} to {lim * 2 * RA[1]:.2f} V", f"{lim * (2 * RA[0] + 2 * R_PACK_ASSUMED):.2f} to {lim * (2 * RA[1] + 2 * R_PACK_ASSUMED):.2f} V"])
table(["Current reached at", "Difference, option (i), zero-ohm packs", "With 50 mohm per pack (ASSUMED)"], rows)
pk = lambda dv, r: dv * dv / (4 * r)
P(f"- **On the bound, a difference of {I_MAXC * 2 * RA[0]:.2f} V already puts the receiving pack at its {I_MAXC} A maximum charge current.** With 50 mohm packs it takes about {I_MAXC * (2 * RA[0] + 2 * R_PACK_ASSUMED):.1f} V. "
  f"The pack's own range is {V_CUT:.0f} V (cut-off) to {V_MAX} V (on charge), {V_MAX - V_CUT:.1f} V. **What is missing: the pack's internal resistance, its voltage against state of charge, and whether its protection board limits charge current at all.** Without those the real figure cannot be given.")
P("- The dock ports already have this problem and a rule for it: firmware arms a port only when the pack is within 0.2 V of the bus (`port_switch.md` section 8 and concern 6). **Battery A has no such gate.** Its stage closes by itself "
  f"{STAGE_ON[0]} to {STAGE_ON[2]} s after the plug is in, whatever the difference. It also closes by itself onto a pack coming out of cut-off (`battery_input_stage.md` section 5 case 4): with a second pack in A that pack is now the source, not the charger.")
P("- Where the current is made: in (i) the plug mates with the stage off, and the stage's FET ramps the current up (gate network R304 + C303). The contacts do not arc. In (ii) and (iii) the plug contacts (or the splice) make the full current themselves, against the maker's note that the connector is not to be mated live (`battery_input_stage.md` section 6 item 9).")
P(f"- In (i) the FET of the arriving stage passes through its linear region with the difference across it. Peak dissipation is difference^2 / (4 x loop) [calc]: {pk(1.0, 2 * RA[0]):.0f} W at 1 V, {pk(2.0, 2 * RA[0]):.0f} W at 2 V, {pk(dvs[-1], 2 * RA[0]):.0f} W at {dvs[-1]:.1f} V on the zero-ohm bound "
  f"({pk(dvs[-1], 2 * RA[0] + 2 * R_PACK_ASSUMED):.0f} W with 50 mohm packs), for about a millisecond. The only SOA points in the repo are at 14.6 V and 30 V (BSC014N06NS: 16.2 A for 1 ms at 14.6 V = 237 W, `battery_side.py` line 115). "
  "A pulse at 1 to 7 V is not on those lines. **Not shown to be inside the SOA; bench item.**")
P("- Ways to deal with it, none designed here: (a) a procedure: both A packs charged to the same level before fitting, checked with a meter; (b) a comparator per stage that holds its enable low until the pack side and the bus are within a set difference (parts with datasheets in the repo: TLV7022; needs a design and a critic); "
  "(c) accept it and rely on the packs' own protection, once its figures are known.\n")

# 1.3 connector
P("### 1.3 Connector contact current (Molex Mini-Fit HCS, 18 AWG, wire-to-board, p.9)\n")
rows = [["(i) and (ii): two 4-circuit headers 39-30-1040", f"{I_PACK:.0f} A per power circuit", f"{HCS_18_4} A", f"{I_PACK / HCS_18_4 * 100:.0f} %", "inside the 80 % rule", "same part and same figure as J301 today (D-018 item 2)"],
        ["(iii): one 2-circuit header, 18 AWG", f"{2 * I_PACK:.0f} A", f"{HCS_18_2} A", f"{2 * I_PACK / HCS_18_2 * 100:.0f} %", "**OVER the rating**", "SPEC 1.3 bans lever nuts and screw-terminal splices inside the box (as quoted in `connectors.md` section 12); a crimped splice would need a ruling"],
        ["(iii): one 2-circuit header, 16 AWG tail after the splice", f"{2 * I_PACK:.0f} A", f"{HCS_16_2} A", f"{2 * I_PACK / HCS_16_2 * 100:.0f} %", "**OVER the rating**", ""],
        ["(iii): Mega-Fit 2 circuit, 16 AWG", f"{2 * I_PACK:.0f} A", f"{MEGA_16[0]:.0f} to {MEGA_16[1]:.0f} A", f"{2 * I_PACK / MEGA_16[1] * 100:.0f} to {2 * I_PACK / MEGA_16[0] * 100:.0f} %", "over 80 %", "mated height 16.78 mm, 1.18 mm over the lid limit (`connectors.md` 3.2)"],
        ["(iii) variant: one 6-circuit header, each pack on its own two circuits, loop on the last two", f"{I_PACK:.0f} A per circuit", f"{HCS_18_6} A", f"{I_PACK / HCS_18_6 * 100:.0f} %", "over 80 %", "39-30-1060 has no LCSC stock figure (`connectors.md` 1.5); electrically this is option (ii)"]]
table(["Arrangement", "Current", "Rating", "Used", "80 % rule", "Note"], rows)
P("- The rating is for a 30 C rise from room temperature with every circuit powered; no figure for 70 C air (NOT FOUND, `battery_side.md` section 8).")
P("- Two identical 4-circuit headers side by side can be swapped. With identical packs and identical stages a swap changes nothing electrically. The two NTC leads can also be swapped: section 4.\n")

# 1.4 fuse
P("### 1.4 Fuse per pack\n")
rows = []
for a in (7.5, 10, 15):
    for t in (T_AIR, T_BOARD):
        x = I_PACK / (a * rerate(t))
        rows.append([f"{a:g} A", f"{t:.0f} C", f"{a * rerate(t):.2f} A", f"{x * 100:.0f} %: {band(x)}", f"{I_MAXC / (a * rerate(t)) * 100:.0f} %"])
table(["0891 rating", "Air at the fuse", "Re-rated [curve]", f"Pack at {I_PACK:.0f} A", f"Charge at {I_MAXC} A"], rows)
feeds = [("the other A pack at 7 A", I_PACK), ("one wing port at its trip maximum", PORT_TRIP[1]), ("the other A pack + one wing at trip maximum", I_PACK + PORT_TRIP[1]),
         ("the other A pack + both wings at trip maximum", I_PACK + 2 * PORT_TRIP[1]), ("the same + charger at its 8 A state (8.44 A top)", I_PACK + 2 * PORT_TRIP[1] + 8.44)]
table(["Fed back from the bus into one pack's lead (short on the lead or in the plug)", "Current", f"Of the {HCS_18_4} A connector", "10 A fuse, 25 C", "15 A fuse, 25 C"],
      [[n, f"{i:.1f} A", f"{i / HCS_18_4 * 100:.0f} %", opens(i, 10), opens(i, 15)] for n, i in feeds])
P(f"- **10 A (0891010) per pack, as F301 today.** At the pack's {I_PACK:.0f} A it is at {I_PACK / (10 * rerate(T_AIR)) * 100:.0f} % (70 C) and {I_PACK / (10 * rerate(T_BOARD)) * 100:.0f} % (85 C) of its re-rated current: inside the 80 % rule.")
P(f"- 7.5 A exists in the series (LPM p.1) but {I_PACK:.0f} A is {I_PACK / (7.5 * rerate(T_AIR)) * 100:.0f} % of it at 70 C: too small. Its resistance is not in `fuses_lowprofile.md` (NOT FOUND).")
P(f"- 15 A leaves a band up to {1.35 * 15 * rerate(25.0):.1f} A in which it is not guaranteed to open; the 10 A part closes that band at {1.35 * 10 * rerate(25.0):.1f} A. With two packs in A there is one more source feeding a shorted lead (the other A pack), so the case for 10 A is stronger than before.")
P("- Ampacity of the pack's 18 AWG leads: NOT FOUND (`battery_side.md` section 8). The fuse is sized to the pack limit and the connector, as before.")
P(f"- One shared fuse for both packs (option iii) must carry {2 * I_PACK:.0f} A: a 15 A fuse is at {2 * I_PACK / (15 * rerate(T_AIR)) * 100:.0f} % at 70 C; a 20 A fuse at {2 * I_PACK / (20 * rerate(T_AIR)) * 100:.0f} %, and a 20 A fuse does not protect a single 18 AWG lead or a {HCS_18_4} A contact.")
P("- The fuse does not protect a pack against over-rate charging (8.44 A is under the fuse's hold level): the charger setting and firmware do. Section 3.\n")

# 1.5 parts and area
mods = ROOT / "state" / "placement" / "modules"
hub = json.loads((mods / "b03_hub.json").read_text())
cb = json.loads((mods / "conn_battery.json").read_text())
port = json.loads((mods / "b04_port.json").read_text())
shared = json.loads((mods / "b04_shared.json").read_text())
cy = lambda p: p["courtyard_w"] * p["courtyard_l"]
hp = {p["ref"]: p for p in hub["parts"]}
STAGE_REFS = ["F301", "U301", "Q301", "Q302", "Q303", "Q304", "R303", "R304", "R305", "R306", "R307", "R308", "R309", "R310", "R311", "R312", "R313",
              "C301", "C302", "C303", "C304", "C305", "D303", "D304", "D305", "JP301", "TP301", "TP303", "TP304", "TP306"]
missing = [r for r in STAGE_REFS if r not in hp]
stage_cy = sum(cy(hp[r]) for r in STAGE_REFS if r in hp)
fuse_cy = cy(hp["F301"])
hdr_cy = cb["bounding_box"]["area_mm2"]
hdr_board = cb.get("on_board_area_mm2", hdr_cy)
gh_cy = cy(hp["J101"])
pack_ratio = hub["bounding_box"]["area_mm2"] / hub["courtyard_area_sum_mm2"]
pp = {p["ref"]: p for p in port["parts"]}
sp = {p["ref"]: p for p in shared["parts"]}
ntc_net_cy = sum(cy(pp[r]) for r in ("R416", "R417", "R418", "R419", "R420", "D402") if r in pp)
cmp_cy = 5 * cy(hp["R304"]) + cy(hp["C302"]) + cy(sp["U463"]) + 2 * cy(pp["R417"]) + cy(pp["D402"])   # 3 string R + RT1' + RT2', bypass, SOT-23-size comparator stand-in, lead protection
add_i = stage_cy + hdr_board + gh_cy
add_ii = fuse_cy + hdr_board + gh_cy
P("### 1.5 Part count and board area\n")
P(f"Sizes are the courtyards in `state/placement/modules/b03_hub.json` and `conn_battery.json` (read at run time). \"Packed\" multiplies by {pack_ratio:.2f}, the hub module's own ratio of bounding box ({hub['bounding_box']['area_mm2']:.0f} mm2) to courtyard sum ({hub['courtyard_area_sum_mm2']:.0f} mm2). "
  "It is an estimate, not a layout." + (f" Refs not found in the module file: {missing}." if missing else "") + "\n")
table(["Option", "Added parts", "Added courtyard area", "Packed estimate", "Added plug-edge width"], [
    ["(i) second header + fuse + full stage", f"{len(STAGE_REFS)} stage parts (fuse holder, controller, 4 transistors, 11 resistors, 5 capacitors, 3 diodes, jumper, 4 test points) + 1 header + 1 NTC header = {len(STAGE_REFS) + 2}",
     f"{stage_cy:.0f} + {hdr_board:.0f} (header on the board) + {gh_cy:.0f} (NTC header) = **{add_i:.0f} mm2**", f"about {stage_cy * pack_ratio + hdr_board + gh_cy:.0f} mm2", f"{cb['parts'][0]['courtyard_w']:.1f} mm"],
    ["(ii) second header + fuse, shared stage", "1 fuse holder + 1 header + 1 NTC header = 3", f"{fuse_cy:.0f} + {hdr_board:.0f} + {gh_cy:.0f} = **{add_ii:.0f} mm2**", f"about {fuse_cy * pack_ratio + hdr_board + gh_cy:.0f} mm2", f"{cb['parts'][0]['courtyard_w']:.1f} mm"],
    ["(iii) joined in the harness", "1 NTC header; a larger header or a different family (1.3)", f"{gh_cy:.0f} mm2 + the connector change", "-", "0 to a few mm"]])
P(f"- The second fuse holder alone is {fuse_cy:.0f} mm2 and up to 15.0 mm tall (seated height is a bound, `fuses_lowprofile.md`): it needs its own place outside the lid pedestal, like the first.")
P(f"- Present hub module: {hub['bounding_box']['w']} x {hub['bounding_box']['h']} mm. Option (i) adds about {stage_cy * pack_ratio / hub['bounding_box']['area_mm2'] * 100:.0f} % to it, plus the header.")
P("- The battery TVS D301, the bus leakage diode D302, the shunt, the INA228 and the load disconnect are on the bus side and are NOT doubled.\n")

# 1.6 recommendation
P("### 1.6 Recommendation: option (i)\n")
table(["", "(i) own stage each", "(ii) shared stage", "(iii) joined in the harness"], [
    ["Reversed pack beside a good one", "blocked, except in the D-017 windows", "dead short through two fuses; over the interrupting rating on the bound", "dead short off the board, no fuse"],
    ["Packs at different charge", "joined by the FET ramp; no arc at the contacts; a gate can be added later at the enable node", "joined at the contacts", "joined at the splice"],
    ["Connector", "74 %, inside the rule", "74 %, inside the rule", "112 to 133 %, over the rating"],
    ["Fuse per pack protecting its lead", "yes, 10 A", "yes, 10 A", "no"],
    ["One pack removed, the other keeps running", "yes; the empty header is dead after 1.6 to 2.0 s", "the empty header's pin is live at bus voltage through its fuse, with no time limit", "n/a"],
    ["Added area", f"about {add_i:.0f} mm2 of courtyard", f"about {add_ii:.0f} mm2", "least"]])
P("**Option (i).** It is the only one in which a reversed pack does not short straight across a good one, and the only one that keeps PRT-009 where D-017 left it. (ii) saves about "
  f"{add_i - add_ii:.0f} mm2 and gives up the reverse protection the stage exists for. (iii) fails the connector rating and puts an unfused pack-to-pack loop in the harness. "
  "This matches what was already answered to the enclosure side in CAD_SYNC exchange 34.\n")

# ================================================================ 2. SHARING
P("## 2. Current sharing\n")
P("Model: every pack has the same open-circuit voltage and the same internal resistance; the current divides in inverse proportion to (path + pack resistance) [calc]. "
  "Worst case for one pack: its own path at the low corner, every other path at the high corner. Differences in state of charge or age are NOT in this model; they move the split further and cannot be bounded without pack data.\n")
P("### 2.1 Battery A alone (no wing docked): is R-009 closed?\n")
s0 = share(RA[0], [RA[1]], 0.0)
s0n = share(RA[0], [RA_NOCONT], 0.0)
s50 = share(RA[0], [RA[1]], R_PACK_ASSUMED)
rows = []
for lab, i in LOADS + [("two packs at their limit", 2 * I_PACK)]:
    c = lambda s: f"{i * s:.2f} A" + (" **OVER**" if i * s > I_PACK + 1e-9 else "")
    rows.append([lab, f"{i:.2f} A", c(0.5), c(s0n), c(s0), c(s50)])
table(["Starlink 66 W + Pi 5 A at a bus of", "Total", "Equal split", f"Worst pack, no contact spread ({s0n * 100:.0f} %)", f"Worst pack, full spread, zero-ohm packs ({s0 * 100:.0f} %)", f"Worst pack, full spread, 50 mohm packs ({s50 * 100:.0f} %)"], rows)
i_ref = 10.89
s_need = I_PACK / i_ref
x_need = (RA[1] - s_need * (RA[0] + RA[1])) / (2 * s_need - 1)
x_need_1139 = (RA[1] - (I_PACK / 11.39) * (RA[0] + RA[1])) / (2 * (I_PACK / 11.39) - 1)
P(f"- **Equal split: yes.** 10.9 A is 5.45 A per pack, {i_ref / 2 / I_PACK * 100:.0f} % of the 7 A limit. Even at the lowest voltage the Starlink switch allows (11.39 A) it is {11.39 / 2:.2f} A per pack, {11.39 / 2 / I_PACK * 100:.0f} %.")
P(f"- **Worst split on paper: no.** With one header's two contacts at the 10 mohm limit, the other's at zero, and zero-ohm packs, one pack takes {s0 * 100:.0f} %: {i_ref * s0:.2f} A at 10.9 A. "
  f"Without the contact spread (fuse, FET and lead tolerance only) it is {s0n * 100:.0f} %: {i_ref * s0n:.2f} A, inside.")
P(f"- The limit is a share of {s_need * 100:.0f} % at 10.9 A. It is met at full contact spread if each pack has at least {max(x_need, 0) * 1e3:.0f} mohm of its own resistance ({max(x_need_1139, 0) * 1e3:.0f} mohm for 11.39 A) [calc]. The pack figure is NOT FOUND.")
P(f"- The pair cannot be counted as 14 A. Before one pack reaches 7 A the pair delivers {I_PACK / s0:.1f} A (zero-ohm bound), {I_PACK / s50:.1f} A (50 mohm packs), {I_PACK / s0n:.1f} A (no contact spread).")
P(f"- Fuse: {i_ref * s0:.2f} A is {i_ref * s0 / (10 * rerate(T_BOARD)) * 100:.0f} % of a 10 A fuse at 85 C: over the 80 % rule, under the 110 % hold row. It holds.")
P("- **R-009 verdict: much reduced, not closed on paper.** With both packs in and sharing evenly, A alone carries Starlink + Pi with about 20 % in hand at any voltage the hardware allows. It stays open for three cases: (1) the resistance corner above, until the pack resistance or a measured split is known; "
  "(2) only one A pack present, or one whose protection or fuse has opened: that is the old R-009 exactly, and **the board has no way to tell** (no per-pack current sense, no spare input; section 3.3); (3) packs at unequal charge. "
  "What acts in each is the pack's protection and then its 10 A fuse, as before: a cut-out, not damage.\n")

P("### 2.2 With wings docked\n")
confs = [("A1 + A2", [RA], []), ("A1 + A2 + one wing", [RA], [RW]), ("A1 + A2 + two wings", [RA], [RW, RW])]
rows = []
for lab, _, wings in confs:
    n = 2 + len(wings)
    for x, xl in ((0.0, "zero-ohm packs"), (R_PACK_ASSUMED, "50 mohm packs")):
        sa = share(RA[0], [RA[1]] + [w[1] for w in wings], x)
        sw = share(RW[0], [RA[1], RA[1]] + [w[1] for w in wings[1:]], x) if wings else None
        nom = share(sum(RA) / 2, [sum(RA) / 2] + [sum(RW) / 2] * len(wings), x)
        f = lambda s, i: f"{i * s:.2f} A" + (" **OVER**" if i * s > I_PACK + 1e-9 else "")
        rows.append([lab, xl, f"{100 / n:.0f} %", f"{nom * 100:.0f} %", f"{sa * 100:.0f} %", f(sa, i_ref), f(sa, 2 * I_PACK), f"{I_PACK / sa:.1f} A",
                     (f"{sw * 100:.0f} %, {f(sw, i_ref)}" if sw else "-")])
table(["Packs on the bus", "Pack resistance", "Equal share", "An A pack, mid-point paths", "Worst A pack share", "Worst A pack at 10.9 A", "Worst A pack at 14 A", "Bank current at which the first pack reaches 7 A", "Worst wing share, and at 10.9 A"], rows)
sa4 = share(RA[0], [RA[1], RW[1], RW[1]], 0.0)
P(f"- The A packs have the shorter path ({RA[0] * 1e3:.0f} to {RA[1] * 1e3:.0f} mohm against {RW[0] * 1e3:.0f} to {RW[1] * 1e3:.0f} mohm for a wing), so they carry more than the wings. With all four packs and mid-point paths an A pack carries about "
  f"{share(sum(RA) / 2, [sum(RA) / 2, sum(RW) / 2, sum(RW) / 2], 0.0) * 100:.0f} % instead of 25 % (zero-ohm packs).")
P(f"- **Can a single pack exceed 7 A? Yes, on the zero-ohm bound, in every configuration, once the bank current passes the figure in the eighth column.** At the full system load of 10.9 A with all four packs the worst A pack is at {i_ref * sa4:.2f} A: inside. "
  f"With A alone it is {i_ref * s0:.2f} A, and with A and one wing {i_ref * share(RA[0], [RA[1], RW[1]], 0.0):.2f} A: over. With 50 mohm packs no pack exceeds 7 A at 10.9 A in any configuration.")
P("- 14 A cannot be drawn by the loads continuously (10.9 to 11.4 A is the most, section 0); it is shown because it is the nameplate figure for two packs. Short overloads (spare outputs in limit, 18.2 A for 202 ms, `battery_side.md` 1.2) are shared in the same proportions.")
P("- A wing with one dock pin open (50 mohm more in its path) takes less, never more. The worst wing share needs the wing path at its low corner, which rests on the ASSUMED 10 mohm per pin.")
P("- Firmware sees each wing's current (port shunts) and the bank total (INA228). It can work out the A pair's total. **It cannot see the split between A1 and A2.**\n")

# ================================================================ 3. CHARGE CURRENT
P("## 3. Charge current\n")
P("The ICHG pin sets the charger's OUTPUT current: charge current plus whatever the loads take (`charger_bq25756.md` section 7). With no firmware the loads and the dock ports are off, so all of it goes into battery A. "
  "**With two packs in A the no-firmware bank is two packs, or one if the other is unplugged, cut off or behind an open fuse. The charger cannot tell which.** So the default must be safe for one pack.\n")
P("### 3.1 No-firmware default (R114)\n")
cands = [16.5e3]
for tgt in (0.80 * I_MAXC, 2.2, I_STD):
    r = nearest(K_ICHG[2] / (tgt * 0.99) * 1e3, 96) if tgt != 2.2 else 22.6e3
    while tgt != 2.2 and K_ICHG[2] / (r * 0.99) * 1e3 > tgt:
        r = nearest(r * 1.012, 96)
    cands.append(r)
labs = ["16.5 k (in the intent file today)", "highest value-step inside 80 % of one pack's maximum", "22.6 k (recommended in charger_bq25756.md 7.4)", "highest value-step at or under one pack's standard rate"]
rows = []
for lab, r in zip(labs, cands):
    lo, ty, hi = K_ICHG[0] / (r * 1.01) * 1e3, K_ICHG[1] / r * 1e3, K_ICHG[2] / (r * 0.99) * 1e3
    r2 = nearest(1 / (1 / (K_ICHG[1] / I_CEILING * 1e3) - 1 / r), 96)
    rb = 1 / (1 / r + 1 / r2)
    rows.append([lab, fmt(r), f"{lo:.2f} / {ty:.2f} / {hi:.2f}", f"{hi / I_MAXC * 100:.0f} % of max, {hi / I_STD:.2f} x standard", f"{hi / 2:.2f} A, {hi / 2 / I_STD:.2f} x standard",
                 f"{hi * s0:.2f} A = {hi * s0 / I_MAXC * 100:.0f} % of max", f"{fmt(r2)}: {K_ICHG[0] / (rb * 1.01) * 1e3:.2f} / {K_ICHG[1] / rb * 1e3:.2f} / {K_ICHG[2] / (rb * 0.99) * 1e3:.2f}", f"{2 * PACK_AH / ty:.1f} h"])
table(["R114", "Value", "Ceiling min / typ / max (A)", "All into ONE pack (top of tolerance)", "Two packs, equal split", f"Two packs, worst split ({s0 * 100:.0f} %)", "R115 for the 8 A state: min / typ / max (A)", "Two A packs from empty at the typ ceiling, before taper"], rows)
P(f"- **16.5 k (about 3.0 A) is now inside a single pack's maximum by {(1 - (K_ICHG[2] / (16.5e3 * 0.99) * 1e3) / I_MAXC) * 100:.0f} %** (it was 4 % with the bar pack) but outside the 80 % yardstick used in `charger_bq25756.md` 7.2, and {K_ICHG[1] / 16.5 / I_STD:.2f} times the standard rate at the typical ceiling if one pack takes it all.")
P(f"- **22.6 k (about 2.2 A) follows, and for a better reason than before:** 2.10 / 2.21 / 2.32 A is one LF-H pack's standard rate ({I_STD} A) within the tolerance, {K_ICHG[2] / (22.6e3 * 0.99) * 1e3 / I_MAXC * 100:.0f} % of its maximum, whichever pack takes it. "
  "With both A packs sharing it is about half the standard rate each. R115 becomes 8.66 k to keep the 8 A state.")
P("- A default sized for two packs (about 4.5 A) would put a single pack at 139 % of its maximum whenever the other is absent. Not proposed.")
P("- The pin's accuracy at 2 to 3 A is not given by the datasheet (tested at 5, 10, 15 A only; `charger_bq25756.md` section 7). That caveat stands.")
P("- **ILIM_HIZ (R117, 2.87 k, about 7 A input limit): no change.** It is set by the PV string and the PV fuse (`charger_bq25756.md` section 3), not by the battery.\n")

P("### 3.2 Firmware ceiling for 2, 3 or 4 packs\n")
P("**Final fixes (3 Dec 2026, DECISIONS D-039):** V7 has no per-pack and no per-wing current reading (U103 and the port switches are cut), so the rule this section leads to is one pack's figure for the whole charger output: **3.00 A total** (top 3.18 A), whatever packs are connected. The table stays as the evidence; its 8 A column is not an allowed state.\n")
rows = []
for n, lab, others in ((2, "A1 + A2", [RA[1]]), (3, "A1 + A2 + one wing", [RA[1], RW[1]]), (4, "A1 + A2 + two wings", [RA[1], RW[1], RW[1]])):
    sb, s5 = share(RA[0], others, 0.0), share(RA[0], others, R_PACK_ASSUMED)
    top8 = 8.39
    rows.append([lab, f"{n * I_STD:.2f} A", f"{n * I_MAXC:.2f} A", f"{sb * 100:.0f} % / {s5 * 100:.0f} %", f"{I_STD / sb:.2f} / {I_STD / s5:.2f} A", f"{I_MAXC / sb:.2f} / {I_MAXC / s5:.2f} A",
                 f"{top8 / n:.2f} A equal ({top8 / n / I_MAXC * 100:.0f} % of max); {top8 * sb:.2f} A worst ({top8 * sb / I_MAXC * 100:.0f} %)" + (" **OVER**" if top8 * sb > I_MAXC else "")])
table(["Packs charging", "Sum of standard rates", "Sum of maxima", "Worst A-pack share: zero-ohm / 50 mohm packs", "Bank current that keeps the worst pack at standard", "Bank current that keeps the worst pack at maximum", "The 8 A state at its top (8.39 A, with R114 22.6 k)"], rows)
P("- Sharing by path resistance only holds while the packs are at the same state of charge. A pack that is emptier than the rest takes more, up to all of it. **The only ceiling that is safe without knowing the split is one pack's figure: 2.25 A standard, 3.45 A maximum, for the A pair as a whole.**")
P("- What firmware can measure: each wing's charge current (its port shunt) and the bank total (INA228), so the A pair's total = bank minus wings. Rule that follows: lower ICHG_REG until every wing is at or under its limit **and the A pair's total is at or under one pack's limit** "
  f"({I_MAXC} A hard, {I_STD} A for the standard rate). With that rule and four packs the bank ceiling is at most {I_MAXC:.2f} + 2 x {I_MAXC:.2f} = {3 * I_MAXC:.2f} A, not {4 * I_MAXC:.1f} A.")
P(f"- If the A pair is trusted to share on path resistance (not shown): pair total up to {I_MAXC / s0:.2f} A (zero-ohm bound) or {I_MAXC / s50:.2f} A (50 mohm packs) keeps the worse pack inside {I_MAXC} A.")
P("- The 8 A state stays what `charger_bq25756.md` 7.2 already says it is: for running loads from the charger. As a charge current it is inside every pack's maximum only with three or four packs sharing evenly. A watchdog reset puts ICHG_REG back to 20 A, so the pin is the only limit then: firmware must drop CHG_ICHG_HI before anything that can reset it, and its pull-down does so when the MCU resets.\n")

P("### 3.3 Can the charger or the firmware know how many packs are present?\n")
table(["Signal", "What it tells", "Available today?"], [
    ["Plug loop of each A header (enable node of each stage, TP303 and its twin)", "a plug is fitted and the loop is whole. Not that the pack accepts charge (protection open, fuse open, lead broken: window (c) of D-017)", "No. No MCU pin is free (`gpio_map.md`: spare 0); the nodes are at up to 4.9 V"],
    ["Voltage behind each A fuse (BATA1_F, BATA2_F)", "pack present and fuse whole", "No. Needs two dividers and two analogue inputs; the MCU has none and the ADS1115 has one"],
    ["Per-pack current of A1 and A2", "the split itself", "No. There is no sense resistor per A pack; adding one is a new amplifier and input per pack"],
    ["Port state and port current (PORTn_OC_N, PORTn_ISENSE, PORTn_VSENSE)", "each wing: docked, on, and its current, both directions", "Yes (`port_switch.md`)"],
    ["Bank total (INA228)", "sum of all packs", "Yes"],
    ["BQ25756 itself", "nothing about pack count; it regulates its own output current", "-"]])
P("- **Wings: yes, by port state and port current. A packs: no.** The hardware default and the firmware rule in 3.2 are both written so that they do not need to know.")
P("- If Adi wants the A count known: a second ADS1115 at 0x49 on bus A is the smallest addition (address free while the INA228 stays at 0x40, `i2c_map.md`; no MCU pin). It would read both fuse-side voltages and leave inputs for section 4. Not in the proposal table; an option.\n")

# ================================================================ 4. TEMPERATURE
P("## 4. Temperature sensing: four packs, four taped NTCs, one TS pin\n")


def r_ntc(t):
    return NTC_R25 * math.exp(NTC_B * (1 / (t + 273.15) - 1 / 298.15))


def t_ntc(r):
    return 1 / (math.log(r / NTC_R25) / NTC_B + 1 / 298.15) - 273.15


def ts_ratio(rn, rt1=RT1_FIT, rt2=RT2_FIT):
    rp = 1 / (1 / rt2 + 1 / rn)
    return rp / (rt1 + rp)


def r_at_ratio(v, rt1=RT1_FIT, rt2=RT2_FIT):
    rp = rt1 * v / (1 - v)
    return 1 / (1 / rp - 1 / rt2)


r_hot, r_cold = r_at_ratio(VT5), r_at_ratio(VT1)
t_hot, t_cold = t_ntc(r_hot), t_ntc(r_cold)
P("### 4.1 Inputs needed against inputs free\n")
table(["Input", "Count", "Used by", "Free", "Source"], [
    ["Charger TS pin", "1", "pack A NTC (J101)", "0", "`B01_charger.yaml` line 296"],
    ["MCU ADC inputs (GPIO40 to 47)", "8", "ports, Starlink, spares", "0", "`gpio_map.md` Counts"],
    ["MCU digital pins", "48", "all assigned", "0", "`gpio_map.md` Counts"],
    ["ADS1115 U465 inputs", "4", "AIN0, AIN1 = wing NTCs; AIN3 = 3.3 V rail (ratio reference); AIN2 = tied to GND", "**1 (AIN2)**", "`wing_ntc.md` section 2; `B04_ports.yaml` lines 259, 266"],
    ["I2C addresses for a second ADS1115", "0x49, 0x4A, 0x4B", "-", "free while the INA228 stays at 0x40", "`i2c_map.md`; `ads1115.md` section 7 (p.20)"]])
P("Needed: four NTC readings. Three places exist today (TS, AIN0, AIN1). **One more is needed; exactly one input is free (AIN2).** So TS + three ADS1115 inputs + the rail reference uses everything, with nothing spare.\n")

P("### 4.2 What can stop charging outside 0 to 45 C with no firmware\n")
P(f"With the fitted divider and the assumed B3380 curve the TS window is {t_cold:.1f} to {t_hot:.1f} C (`charger_bq25756.md` section 5).\n")
# series / parallel on TS
rt1s = (1 / (VT1 / (1 - VT1)) - 1 / (VT5 / (1 - VT5))) / (1 / (2 * r_ntc(0.0)) - 1 / (2 * r_ntc(45.0)))
rows = []
for t2 in (45.0, 40.0, 35.0, 30.0, 25.0):
    need = 2 * r_ntc(45.0) - r_ntc(t2)
    ser = f"{t_ntc(need):.0f} C" if need > 0 else "never"
    gp = 2 / r_ntc(45.0) - 1 / r_ntc(t2)
    par = f"{t_ntc(1 / gp):.0f} C" if gp > 0 else "never"
    rows.append([f"{t2:.0f} C", ser, par])
table(["Other A pack is at", "Two NTCs in SERIES on TS: this pack trips hot at", "Two NTCs in PARALLEL on TS: this pack trips hot at"], rows)
rows = []
for t2 in (0.0, 5.0, 10.0, 25.0):
    need = 2 * r_ntc(0.0) - r_ntc(t2)
    ser = f"{t_ntc(need):.0f} C" if need > 0 else "never"
    gp = 2 / r_ntc(0.0) - 1 / r_ntc(t2)
    par = f"{t_ntc(1 / gp):.0f} C" if gp > 0 else "never"
    rows.append([f"{t2:.0f} C", ser, par])
table(["Other A pack is at", "SERIES: this pack trips cold at", "PARALLEL: this pack trips cold at"], rows)
P(f"- Joining the two A NTCs on the one TS pin (divider re-solved for the pair, RT1 about {fmt(rt1s)} for series) reads a blend, not the worse pack. In series, a pack at 25 C hides any temperature of the other on the hot side. In parallel the same happens on the cold side. **Neither guarantees the window for each pack. Rejected.**\n")
# comparator option accuracy
dv = lambda t, v: (ts_ratio(r_ntc(t + 0.5)) - ts_ratio(r_ntc(t - 0.5))) * v
err = CMP_VOS + CMP_HYST / 2
rows = []
for t, lab in ((t_cold, "cold"), (t_hot, "hot")):
    s = abs(dv(t, REGN[0]))
    rows.append([lab, f"{t:.1f} C", f"{s * 1e3:.1f} mV per C", f"+/-{err * 1e3:.1f} mV", f"+/-{err / s:.1f} C", f"+/-{0.01 * 2 * ts_ratio(r_ntc(t)) * (1 - ts_ratio(r_ntc(t))) * REGN[0] / s:.1f} C"])
table(["Threshold", "At", "Slope at the node (REGN 4.8 V) [calc]", "Comparator offset + half hysteresis (tlv7022.md p.8)", "As temperature", "1 % string resistors, as temperature [calc, two-resistor bound]"], rows)
table(["Option", "Pack A1", "Pack A2", "Wings", "Parts", "No-firmware guarantee"], [
    ["H1. A1 on TS; A2 on the free ADS1115 input AIN2 (third copy of the `wing_ntc.md` section 2 network)", "hardware (TS)", "firmware only", "firmware; ports open with no firmware", "1 GH header, 5 resistors, 1 diode, 1 capacitor: 8", "**A1 only.** A2 is charged with nobody reading it when firmware is not running"],
    ["H2. Both A NTCs joined on TS", "blend", "blend", "as H1", "1 GH header, RT1 / RT2 re-solved", "none for either pack (tables above)"],
    ["**H3. A1 on TS; A2 on a window comparator that pulls TS low when A2 is outside the window**", "hardware (TS)", "**hardware** (comparator)", "as H1", "1 GH header, 1 TLV7022, 1 bypass, a second RT1 / RT2 pair, 3 string resistors, lead protection (2 resistors, 1 diode): about 11", "**both A packs**, the only packs that are charged with no firmware"],
    ["H4. H3 for the wings as well (a comparator per wing NTC, gated by the port latch so an empty dock does not stop charging)", "hardware", "hardware", "hardware", "about 12 more, and gating logic", "all four; **not designed**"]])
P("**H3, how it works (proposal, not designed in detail).** A TLV7022 (dual, open-drain, 1.6 to 6.5 V supply; `tlv7022.md` p.1, p.8) is powered from the charger's REGN (4.8 to 5.2 V, `bq25756.md` 5.9, p.11). A2's NTC gets its own RT1 / RT2 pair from REGN, the same values as R119 / R120. "
  "A three-resistor string from REGN gives the same two fractions the charger uses (73.25 % and 34.375 %, `bq25756.md` 5.7, p.10, p.11). One half trips when A2's node is above the cold fraction, the other when it is below the hot fraction. Both open-drain outputs go to CHG_TS. "
  f"A low output holds TS at {CMP_VOL} V or less (p.8, at 3 mA; here {REGN[2] / RT1_FIT * 1e3:.2f} mA), which is {CMP_VOL / REGN[0] * 100:.0f} % of REGN: under the 34.375 % hot threshold, so the charger suspends. Everything is a ratio of REGN. REGN is off without PV, so it costs nothing at night.")
P(f"- Accuracy of the comparator's thresholds: table above; about +/-{err / abs(dv(t_hot, REGN[0])):.1f} C at the hot end from offset and hysteresis, on top of the NTC's own tolerance (part NOT FOUND). Use 0.1 % string resistors.")
P("- The charger's datasheet says TS \"can be floated or connected to PGND\" only when EN_TS = 0 (`bq25756.md` 5.7, p.28), which implies that TS at ground with EN_TS = 1 reads as out of range. That TS held near 0 V suspends and does nothing else is NOT stated in so many words: **bench check.**")
P("- A1 and A2 leads can be swapped at the two NTC headers. With H3 both are guarded by hardware, so a swap does not matter. With H1 a swap is also harmless (one hardware, one firmware) but which pack is which must be in the harness sheet (SNS-007).")
P("- An NTC taped to the wrong pack or fallen off reads the air. No circuit sees that.")
P("- The open question of `wing_ntc.md` section 9 stands and now applies twice: the TS-side lead of each A NTC is unprotected against touching a pack terminal. The comparator input needs the same series resistor and clamp.\n")
P("### 4.3 What only firmware gives\n")
P("- Wing packs: firmware reads AIN0 / AIN1 and opens the port of a wing outside the window (`wing_ntc.md` section 7). With no firmware the ports are open, so a wing is never charged unread. **Gap that exists today and is not changed by this proposal: if the MCU resets or hangs while a port is on, the port stays on** (`port_switch.md` 4.3, \"deliberate\"), and that wing goes on charging with nobody reading its NTC. Only H4, or clearing the port latches on an MCU reset, closes it.")
P("- Reading A1's and A2's temperature as numbers (for logs, for derating before the cut-off): A1 through the charger's ADC if it reports TS (not confirmed in `bq25756.md`: NOT FOUND there), A2 through AIN2 if H1's network is fitted as well as H3.")
P("- Pack limits other than 0 to 45 C (the vendor publishes none for the LF-H, D-018 item 8): firmware only.\n")
P("**Recommendation: H3**, with H1's AIN2 network added only if the temperatures are wanted as readings. It keeps PWR-006 true for every pack that can be charged without firmware.\n")

# ================================================================ 5. ELSEWHERE
P("## 5. What changes elsewhere\n")
P("### 5.1 Bank shunt R501 and the INA228\n")
cases = [("two A packs at 7 A", 14.0), ("net class of BAT_BANK today", 15.0), ("two A + one wing at 7 A", 21.0), ("four packs at 7 A: worst continuous the packs allow", 28.0),
         ("two A at 7 A + two ports at the trip maximum (fault level)", 14.0 + 2 * PORT_TRIP[1]), ("two A fuses at their 135 % row + two ports at trip maximum", 2 * 13.5 + 2 * PORT_TRIP[1])]
table(["Case", "Current", "Shunt voltage", "Power", "Of 5 W", "Of 3.5 W (100 C terminal)", "Of the +/-40.96 mV range"],
      [[n, f"{i:.1f} A", f"{i * RSH * 1e3:.1f} mV", f"{i * i * RSH * 1e3:.0f} mW", f"{i * i * RSH / RSH_P70 * 100:.1f} %", f"{i * i * RSH / 3.5 * 100:.1f} %", f"{i * RSH / INA_FS1 * 100:.0f} %" + (" (clips)" if i * RSH > INA_FS1 else "")] for n, i in cases])
P("- **No part change.** 28 A is 0.78 W, 16 % of the shunt's rating (rule 50 %), and 68 % of the 40.96 A range. SNS-005 (at 15 A) is unchanged at 4.5 %.")
P("- The loads cannot draw 28 A (10.9 to 11.4 A continuous, section 0). The figure is what the packs allow, as in `battery_side.md` section 3, where the row was 21 A.")
P("- Above 41 A the reading clips at ADCRANGE = 1; no damage (differential limit 40 V, `ina228.md`).\n")

P("### 5.2 Hub copper\n")
table(["Segment", "Current", "Width, one outer 1 oz layer, 20 C rise (IPC-2221B as `trace_widths.md`)", "On two layers, each", "Today"],
      [[n, f"{i:g} A", f"{width_mm(i):.1f} mm", f"{width_mm(i / 2):.1f} mm", t] for n, i, t in (
          ("each A header to its fuse and stage", 7.0, "2.9 mm (one such path)"), ("bank bar where both A packs have joined", 14.0, "-"),
          ("bank bar, net class today", 15.0, "8.3 mm"), ("three packs at 7 A (pack limits, not a real current: see below)", 21.0, "-"), ("four packs at 7 A (pack limits, not a real current)", 28.0, "-"),
          ("the most the loads draw continuously", 11.4, "inside 15 A"))])
P("- Two 7 A entries instead of one: each needs its own 2.9 mm path and its own fuse and FET pair. Where they join, the bar must take 14 A, which the present 15 A class covers.")
P("- **The bar does not need a higher class.** Current on the bar ends in the loads (11.4 A continuous at most, section 0), comes from the charger (8.44 A at most), or runs from one pack to another (one pack's 7 A, or a port's 10.7 A trip level). "
  "No stretch can carry the sum of the pack limits, because nothing draws it. So the 21 A and 28 A rows are not needed and the 15 A class stays. The short overload of `battery_side.md` 1.2 (18.2 A for 202 ms) is as before.")
P("- For the placement worker: two battery entries on the bar instead of one, each 7 A; the second fuse holder (up to 15 mm) and stage beside the first; the shunt position is free.")
P("- Charge direction: 8.44 A at most, inside every segment.\n")

P("### 5.3 Low-voltage behaviour\n")
ra_sys = (RA[0] + RSH * 0.99, RA[1] + RSH * 1.01)
P(f"- Cut-off: the LF-H page says \"set at >= 8 V\" where the bar said 8 V (D-018). Same figure, weaker wording: the real value may be higher. Tolerance and delay NOT FOUND for either.")
P(f"- Pack terminals to VBAT_SYS for one A pack: {ra_sys[0] * 1e3:.1f} to {ra_sys[1] * 1e3:.1f} mohm (was 23.6 to 50.2 mohm with the bar's 305 mm leads, `battery_side.md` section 5). "
  f"With each A pack at 7 A the shunt carries 14 A: VBAT_SYS = 8.0 - 7 x path - 14 x 1 mohm = **{V_CUT - 7 * RA[1] - 14 * RSH * 1.01:.2f} to {V_CUT - 7 * RA[0] - 14 * RSH * 0.99:.2f} V** (was 7.65 to 7.83 V). "
  "That is with both packs at their limit; any real load is shared, so the sag per pack is about half of what one pack saw.")
P("- So the corner of `low_voltage.md` is no lower than before, and a little higher. Its block-by-block findings stand. One changes: finding 6 (\"from battery A alone the Starlink cannot run below 10.5 V\") no longer holds with both packs sharing; it holds again with one.")
P("- The INA228 reads BAT_BANK. With two packs sharing, the I x R error at a given load is about half what `low_voltage.md` section 4 gives, so the firmware thresholds act less early.")
P("- A pack that reaches its cut-off first drops out; the other then carries everything and is back at R-009. Two packs do not cut off together unless they are matched.\n")

P("### 5.4 Idle budget and autonomy\n")
add_typ, add_max = STAGE_IQ[0] * 1e6, STAGE_IQ[1] * 1e6 + 2 * DIODE_HOT
rows = []
for k, (ty, mx) in IDLE.items():
    rows.append([k, f"{ty} / {mx}", f"{ty + add_typ:.0f} / {mx + add_max:.0f}", "yes" if mx + add_max < 1000 else "**NO**", f"{mx + add_max + POLY:.0f}"])
table(["Case (`idle_budget.md`)", "Battery typ / worst today (uA)", "With a second stage (uA)", "Worst under 1 mA without the polymers?", "Worst + polymers at their limit (uA)"], rows)
P(f"- The second stage adds {add_typ:.1f} uA typical and {STAGE_IQ[1] * 1e6:.1f} uA maximum (`battery_input_stage.md` 4.8), plus two more reverse-biased diodes at the ASSUMED {DIODE_HOT:.0f} uA hot maximum each. The bus diode D302 is shared and not doubled.")
P(f"- **Case A (INA228 continuous, ports off) moves from 984 to over 1000 uA on the all-maximum column: PWR-010 gets worse by {add_max / 10:.0f} % of the line on that column ({add_typ / 10:.0f} % typical).** Typical figures stay under 1 mA. The verdict there was already \"not shown to pass\".")
P("- H3 (section 4) draws from REGN only, so nothing at night. H1's AIN2 network would add 56 uA on the 3.3 V rail with the NTC at 25 C (`wing_ntc.md` section 3), about 19 uA typical at the battery, always, because pack A2 is always there.")
a_ah, a_wh, kit_ah, kit_wh = 2 * PACK_AH, 2 * PACK_WH, 4 * PACK_AH, 4 * PACK_WH
old_kit_ah, old_kit_wh = OLD_A["ah"] + 2 * PACK_AH, OLD_A["wh"] + 2 * PACK_WH
P("")
table(["", "Bar pack (D-018)", "Two LF-H in A", "Change"], [
    ["Battery A", f"{OLD_A['wh']:.0f} Wh, {OLD_A['ah']} Ah", f"{a_wh:.1f} Wh, {a_ah:.1f} Ah", f"+{(a_wh / OLD_A['wh'] - 1) * 100:.0f} %"],
    ["Kit with both wings", f"{old_kit_wh:.1f} Wh, {old_kit_ah:.1f} Ah", f"{kit_wh:.1f} Wh, {kit_ah:.1f} Ah", f"+{(kit_wh / old_kit_wh - 1) * 100:.0f} %"],
    ["Discharge limit of A", "7 A", "14 A nameplate; 9.7 to 12 A before one pack reaches 7 A (section 2)", ""],
    ["Charge limit of A", "1.32 A standard, 3.3 A maximum", f"{I_STD} / {I_MAXC} A per pack", ""]])
days = lambda ua, ah: ah * 1e6 / ua / 24
rows = []
for lab, ka, kk in (("INA228 duty-cycled, typical", "C. INA228 duty-cycled, ports off", "D. INA228 duty-cycled, both ports on"), ("INA228 continuous, typical", "A. INA228 continuous, ports off", "B. INA228 continuous, both ports on")):
    rows.append([lab, f"{days(IDLE[ka][0] + add_typ, a_ah):.0f}", f"{days(IDLE[kk][0] + add_typ, kit_ah):.0f}"])
rows.append(["INA228 continuous, every maximum", f"{days(IDLE['A. INA228 continuous, ports off'][1] + add_max, a_ah):.0f}", f"{days(IDLE['B. INA228 continuous, both ports on'][1] + add_max, kit_ah):.0f}"])
rows.append(["the same with the polymers at their limit", f"{days(IDLE['A. INA228 continuous, ports off'][1] + add_max + POLY, a_ah):.0f}", f"{days(IDLE['B. INA228 continuous, both ports on'][1] + add_max + POLY, kit_ah):.0f}"])
rows.append(["at the 1 mA line", f"{days(1000, a_ah):.0f}", f"{days(1000, kit_ah):.0f}"])
table(["Board idle current", "Battery A alone: days from full to empty", "Kit: days from full to empty"], rows)
P("- Capacity taken as fully usable; pack self-discharge and protection drain NOT FOUND (now four protection boards). Same method as `idle_budget.md` item 8.")
P(f"- Running, for scale only (nominal Wh / load, no losses, loads as `idle_budget.md` item 9): Pi at 5 W: {a_wh / 5:.0f} h on A, {kit_wh / 5:.0f} h on the kit. Pi at 25 W: {a_wh / 25:.1f} h / {kit_wh / 25:.1f} h. Pi 25 W + Starlink 60 W: {a_wh / 85:.1f} h / {kit_wh / 85:.1f} h, and A alone can now supply that case when both packs share.\n")

P("### 5.5 Derating rows affected (`derating.md`; not re-run here)\n")
table(["Row today", "Becomes"], [
    ["F301, 7 A against 9.35 A at 70 C: 75 %, PASS", "the same row twice (F301, F321)"],
    ["F301, Starlink + Pi from A alone, 10.9 A: 117 %, FAIL", f"per fuse {i_ref / 2:.2f} A = {i_ref / 2 / (10 * rerate(T_AIR)) * 100:.0f} % at an equal split (PASS); {i_ref * s0:.2f} A = {i_ref * s0 / (10 * rerate(T_AIR)) * 100:.0f} % at the worst split (over 80 %, FAIL on the rule, holds); 117 % again with one pack absent"],
    ["J301, 7 A of 9.5 A: 74 %, PASS", "the same row twice (J301, J321)"],
    ["Q301, Q302 and every other row of the input stage (Q303, Q304, D303, D304, D305, R303, gate capacitors)", "each twice, same values"],
    ["R303, 181 mW = 73 % of an ASSUMED 0.25 W with a reversed pack on a live bus", "twice; now a standing condition whenever the other pack is in (1.1): choose the part and its rating"],
    ["R501, worst continuous 21.9 A: 0.48 W, 9.6 %", "28 A: 0.78 W, 15.7 % (P50, PASS)"],
    ["BAT_BANK / VBAT_SYS net class 15 A", "stays, as a load-limited figure (5.2)"],
    ["D302 leakage return: 1.1 uA of Q302 + Q303 leakage, bus at about -0.17 V", "two stages leak into it: 2.2 uA at 25 C if both packs are reversed on a dead bus; re-run `battery_input_stage.md` 4.3"],
    ["J101, GH 1 A", "twice (J101, J102)"],
    ["Charger rows at the ICHG default", "against 2.25 / 3.45 A per pack (section 3)"],
    ["New rows", "the TLV7022 and its resistors, if H3 is taken"]])

P("### 5.6 The PRT-009 exception windows of D-017 with two stages\n")
table(["Window (D-017)", "Per stage", "With two stages"], [
    ["(a) up to 2.0 s after a plug leaves a live bus (2.2 to 2.8 s at the clamp)", "unchanged; each stage has its own enable capacitor, so pulling pack 1 does not arm the window on header 2",
     "**worse in exposure.** Swapping one A pack while the other holds the bus is now the normal service action, and the bus is always live and stiff during it. Before, the bus was live at an A swap only with sun or with a wing port on"],
    ["(b) loop pins mate more than 0.14 to 0.19 s before the power pins", "unchanged", "two plugs, twice the chances"],
    ["(c) a power terminal open while the loop is closed, no time limit", "unchanged", "two harnesses, twice the chances"],
    ["Fault current inside a window", "29.2 V round the loop", f"the source is now the other A pack through its own stage and fuse: {ifault(loop_i):.0f} A bound. Two 10 A fuses and two pack protections are in the loop. There is no fast electronic trip on an A stage (a wing port trips in microseconds; an A stage has only the fuse)"],
    ["Reversed pack plugged onto a dead bus", "holds on typical data", "a dead bus now needs both A packs out and no sun: rare. Almost every A plug-in is the live-bus case, the harder one"],
    ["Eight single-part faults that remove the protection with no symptom", "eight", "sixteen. Bench tests B1, B2, B7 on both stages of every board"],
    ["Recovery of a cut-off pack through the bypass", "from the charger or a wing", "also from the other A pack, automatically, with no current limit but resistance (1.2)"]])
P("**Net: electrically each stage is what D-017 describes; the exception gets worse in how often its conditions arise, not in what happens.** The exception text for Adi needs one more sentence: \"with two packs in A, never fit or swap an A pack within 5 s of removing one, and fit each plug in one movement; the other A pack keeps the bus live\". "
  "Options (ii) and (iii) would make PRT-009 fail outright (1.1).\n")

# ================================================================ 6. PROPOSAL TABLE
P("## 6. Netlist changes that would follow for option (i) + H3 + 22.6 k: PROPOSAL, NOT APPLIED\n")
P("Second stage = the first with every reference + 20 (the way port 2 is port 1 + 30). Net names: the first stage's BATA_ / HUB_RB_ / HUB_PRES_ / HUB_BYP_ nets become BATA1_ / HUB1_ and the second BATA2_ / HUB2_. Values are those of `B03_hub.yaml` today unless stated.\n")
table(["Block", "Change", "Refs", "Value / part", "Nets"], [
    ["B3", "rename", "J301, F301 and the first stage", "unchanged", "BATA_P -> BATA1_P, BATA_F -> BATA1_F, HUB_PRES_A/B -> HUB1_PRES_A/B, HUB_RB_* -> HUB1_RB_*, HUB_BYP_* -> HUB1_BYP_*"],
    ["B3", "add header", "J321", "Molex 39-30-1040, HCS terminals, 18 AWG", "1 = GND, 3 = BATA2_P, 2 = HUB2_PRES_A, 4 = HUB2_PRES_B"],
    ["B3", "add fuse", "F321", "Littelfuse 0891010 in Keystone 3557-2", "BATA2_P to BATA2_F"],
    ["B3", "add controller", "U321, C321 (0.47 uF 50 V), C322 (0.1 uF 100 V)", "LM74502DDFR", "VS = BATA2_F, SRC = HUB2_RB_SRC, GATE = HUB2_RB_G, VCAP = HUB2_RB_VCAP, EN = HUB2_RB_EN"],
    ["B3", "add FETs", "Q321 (SQJA36EP), Q322 (BSC014N06NS)", "as Q301, Q302", "Q321 D = BATA2_F; common source HUB2_RB_SRC; Q322 D = **BAT_BANK**"],
    ["B3", "add bypass", "Q323 (BSS84L), R323 (4.7 k 1206), R326 (3.3 M), R327 (2.2 M)", "as Q303, R303, R306, R307", "BAT_BANK -> Q323 -> HUB2_BYP_D -> R323 -> BATA2_F; gate HUB2_BYP_G"],
    ["B3", "add enable network", "R325, R328, R329 (220 k), C324 (4.7 uF 25 V), D325 (PMEG10010ELR), R333 (10 k), JP321", "as R305, R308, R309, C304, D305, R313, JP301", "HUB2_PRES_A, HUB2_PRES_B, HUB2_RB_ENF, HUB2_RB_EN"],
    ["B3", "add gate network and clamp", "R324 (10 k), C323 (22 nF 100 V), Q324 (MMBT3904L), R330 (470 k), R331 (4.7 M), R332 (10 k), C325 (47 nF), D323, D324 (PMEG10010ELR)", "as R304, C303, Q304, R310 to R312, C305, D303, D304", "HUB2_RB_DVDT, HUB2_RB_CLB, HUB2_RB_CLK, HUB2_RB_CLC"],
    ["B3", "add test points", "TP321, TP323, TP324, TP326", "-", "BATA2_F, HUB2_RB_ENF, HUB2_RB_G, HUB2_RB_SRC"],
    ["B3", "shared, not doubled", "D301, D302, TP302, R501, U501, U601 and the load disconnect", "unchanged", "BAT_BANK gains Q322.D, Q323.S, R326.1"],
    ["B3", "text only", "J301 note, BATA nets", "18 AWG, 9.5 A, 7 A (the notes still say 20 AWG, 8 A, 7.3 A)", "-"],
    ["B1", "add NTC header", "J102", "BM02B-GHS-TBT", "1 = CHG_TS2_IN, 2 = GND"],
    ["B1", "add A2 divider (H3)", "R141 (9.09 k), R142 (226 k)", "as R119, R120", "CHG_REGN -> R141 -> CHG_TS2 -> R142 -> GND; NTC across R142 through the lead protection"],
    ["B1", "add threshold string (H3)", "R143, R144, R145, 0.1 %", "values to be solved for 73.25 % and 34.375 % of REGN", "CHG_REGN -> CHG_TS2_HI -> CHG_TS2_LO -> GND"],
    ["B1", "add comparator (H3)", "U102 (TLV7022DDFR), C139 (0.1 uF)", "VCC = CHG_REGN", "OUTA, OUTB -> CHG_TS; inputs CHG_TS2, CHG_TS2_HI, CHG_TS2_LO"],
    ["B1", "add lead protection, both A NTC leads", "per lead: 2 series resistors, 1 clamp diode", "to be designed with the NTC part (`wing_ntc.md` section 9)", "CHG_TS, CHG_TS2_IN"],
    ["B1", "change value", "R114", "16.5 k -> 22.6 k 1 %", "CHG_ICHG"],
    ["B1", "change value", "R115", "10 k -> 8.66 k 1 %", "CHG_ICHG_SW"],
    ["B1", "no change", "R117 (ILIM)", "2.87 k", "-"],
    ["B4", "optional (H1 as well as H3)", "third NTC network on U465 AIN2", "copy of R416 to R420, D402, C409", "AIN2 leaves GND"],
    ["B4 / B8", "no change", "ports, MCU pins, I2C addresses", "-", "-"],
    ["Shared", "note", "`_shared.yaml` BAT_BANK, VBAT_SYS", "15 A stays; say it is load-limited (5.2)", "-"]])
P("Reference numbers above are free in `B03_hub.yaml` and `B01_charger.yaml` as read today (highest used: R313, C305, D305, Q304, TP306; R140, C138, U101, J101). They are proposals; the block owner numbers them.\n")

# ================================================================ 7. OPEN
P("## 7. Open questions, missing figures, bench tests\n")
P("**Needs a datasheet figure (none of these is in the repo):**\n")
for s in ["LF-H pack: internal resistance; short-circuit current; discharge protection threshold, tolerance and delay; polyswitch trip time. Decides sections 1.1, 1.2, 2.",
          "LF-H pack: does the protection board limit CHARGE current, and at what level. Decides whether an over-rate from the other pack (1.2) or from the charger (3) is stopped by the pack.",
          "LF-H pack: real cut-off voltage (\"set at >= 8 V\"), its tolerance and delay; voltage against state of charge; charge and discharge temperature limits.",
          "A pack datasheet file in `state/datasheets/` at all: every pack figure here is a vendor-page record relayed through D-018 and CAD_SYNC.",
          "The taped NTC: part number, tolerance, beta (B3380 is assumed).",
          "Ampacity of the pack's 18 AWG leads; Mini-Fit HCS contact resistance and its rating in 70 C air.",
          "Mill-Max dock pin minimum contact resistance (10 mohm is assumed).",
          "BQ25756: behaviour with TS held near 0 V while EN_TS = 1 (implied suspend, p.28); whether its ADC reports TS.",
          "FET safe operating area at 1 to 7 V drain to source for millisecond pulses (only 14.6 V and 30 V points are in the repo).",
          "0891 fuse: resistance of the 7.5 A rating; the time-current chart between the table rows."]:
    P(f"- {s}")
P("\n**Needs a bench test:**\n")
for s in ["Split of a known load between two real packs through two real harnesses, new and after mating cycles: settles R-009 (section 2.1).",
          "Joining two packs at different charge through the stage: current against time, FET temperature; start at 0.2 V difference and go up (section 1.2).",
          "Bench tests B1, B2, B7 of `battery_input_stage.md` on BOTH stages of every board, and B2 with the other A pack as the live bus.",
          "A pack in cut-off recovered by the other A pack (not by the charger): current and the stage's start.",
          "H3: charger suspends and resumes when the comparator pulls TS; thresholds in degrees with the real NTC.",
          "Standing current with two stages (PWR-010)."]:
    P(f"- {s}")
P("\n**Needs a decision (Adi):**\n")
for s in ["Two packs in A at all: this is a working direction from the enclosure side, not yet said to this session.",
          "Option (i): a second fuse holder, header and stage, about " + f"{add_i:.0f}" + " mm2 of courtyard and one more 15 mm tall part.",
          "Mismatched packs: procedure only, or a voltage-match gate on each stage (1.2).",
          "ICHG default 22.6 k (about 2.2 A) and R115 8.66 k (section 3.1).",
          "NTC approach H3 (hardware for both A packs), or H1 (A2 by firmware only).",
          "Whether the A pack count must be known to firmware (second ADS1115, section 3.3). Without it R-009 stays a blind spot when one A pack is missing.",
          "PRT-009 exception text extended for two packs (5.6).",
          "Wing left charging after an MCU reset with nobody reading its NTC (4.3): accept, or clear the port latches on reset."]:
    P(f"- {s}")
P("\n**Not covered here:** `thermal.md` (pack heat and where two packs sit), `battery_input_stage.md` re-run at 8.0 V with two stages on one bus, hot-plug overshoot with a second stiff source on the bus, the SPEC text (still names the CU-K157), harness drawing.\n")

(pathlib.Path(__file__).with_suffix(".md")).write_text("\n".join(out) + "\n")
print("\n".join(out))
