#!/usr/bin/env python3
"""B3 / B5 battery side: main fuse F301, battery TVS D301, bank shunt R501, drop to VBAT_SYS, inrush capacitors.
The reversed-pack analysis moved to state/calcs/battery_input_stage.py (D-017); section 4 here is a pointer.
Every constant cites a file in state/datasheets/ (which carries the datasheet page), a datasheet text file in
refs/datasheets/txt/ with its page, another calc in state/calcs/, or is marked ASSUMED / PHYSICAL CONSTANT / GIVEN.
Output: state/calcs/battery_side.md

Everything here is a PROPOSAL for Gate 1, not an approved design. Requirements touched: PRT-003, PRT-008, PRT-009,
PRT-015, PWR-024, SNS-005, INT-005, CON-014, REL-002.
"""
import math
import pathlib

out = []
P = out.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


# ---------------------------------------------------------------- GIVEN (state/DECISIONS.md D-018, 29 Nov; vendor-page figures, not measured)
# Battery A = BatterySpace PR-CU-R567, 84 Wh "bar" pack, since D-018. The two dock packs are BatterySpace LF-H1P6S4R2WRH-V1 (57.6 Wh, 7 A).
V_CUTOFF = 8.0               # pack A over-discharge cut-off (D-018); the wing packs' is "set at >= 8 V"
VB_MIN, VB_NOM, VB_MAX = V_CUTOFF, 12.8, 14.6
I_PACK = 7.0                 # pack A protection limit = maximum discharge (D-018: "7 A protection + 7 A polyswitch")
I_POLY = 7.0                 # pack polyswitch
I_PROT = 7.0                 # pack protection board limit (was 12 A on the CU-JAS351)
I_BPACK = 7.0                # each dock pack (LF-H1P6S4R2WRH-V1, 7 A), D-018
I_CHG_STD, I_CHG_MAX = 1.32, 3.3
LEAD_AWG, LEAD_LEN = 18, 0.305   # two 18 AWG leads, 12 in each (D-018)
OLD = dict(pack="CU-JAS351", i=7.3, prot=12.0, cut=9.2, awg=20, conn=8.0, lo=31.1, hi=59.2)   # previous issue of this file (D-015), for the change list only
T_AIR, T_BOARD = 70.0, 85.0  # PHASE1_FINDINGS F-30 design-to environment
H_LIMIT = 15.6

# ---------------------------------------------------------------- PHYSICAL CONSTANTS (not datasheet values)
RHO_CU, ALPHA_CU = 1.7241e-8, 0.00393            # IACS annealed copper at 20 C, ohm m; 1/C
d_awg = 0.127e-3 * 92 ** ((36 - LEAD_AWG) / 39)  # AWG definition
R_PER_M = RHO_CU / (math.pi * d_awg ** 2 / 4)
R_LEADS_20 = 2 * LEAD_LEN * R_PER_M              # out and back
R_LEADS_HOT = R_LEADS_20 * (1 + ALPHA_CU * (T_AIR - 20))

# ---------------------------------------------------------------- datasheet constants
# Fuse: Littelfuse Low Profile MINI 0891 (fuses_lowprofile.md section 2; littelfuse_lpmini_0891.txt p.1, curve p.2)
FUSE = {10: dict(r=7.59e-3, vdrop=0.097, i2t=102.0), 15: dict(r=4.70e-3, vdrop=0.075, i2t=198.0)}
FUSE_V, FUSE_IR = 58.0, 1000.0
OPEN = [(1.10, 360000, None), (1.35, 0.75, 120), (2.00, 0.15, 5), (3.50, 0.08, 0.25), (6.00, 0.03, 0.1)]  # x rating, min s, max s
rerate = lambda t: (110.0 - 0.15 * (t + 40.0)) / 100.0   # [curve] straight line 110 % at -40 C, 95 % at 60 C, 85.5 % at 123 C
# alternative: OMNI-BLOK 0154010.DR with a 453/451 10 A fuse (fuses_lowprofile.md section 4; littelfuse_451_453.txt p.2, p.3)
NANO = dict(r=5.6e-3, i2t=26.46, ir32=400.0, cont=0.75, rr70=0.96, rr85=0.945)
# holder Keystone 3557-2 (fuses_lowprofile.md section 2; keystone_3568.pdf catalog p.42)
HOLDER_A, HOLDER_T, HOLDER_H = 30.0, 145.0, 7.4
# J301 Mini-Fit Jr 39-30-1040 (4 circuits, B03_hub.yaml, D-017) with HCS terminals 45750, 18 AWG since D-018.
# refs/datasheets/txt/molex_ps-45750-001-001_minifit_plus_hcs.txt p.9, section 4.3 "MAXIMUM CURRENT RATING", block WIRE-TO-BOARD, row "18 AWG"
# (re-read 2026-11-29 for D-018, text line 392; nine figures for nine columns): single row 3 / 4 / 5 circuits 10.5 A / 10 A / 9.5 A; dual row
# 2 circuits 10.5 A, 4 circuits 9.5 A, 6 and 8 circuits 8.5 A, 10 and 12: 8 A, 14 to 18: 7.5 A, 20 to 24: 7 A. (The 20 AWG row, used until D-018:
# dual row 2 circuits 9 A, 4 circuits 8 A.) Note on the same page: "fully loaded connector with all circuits powered ... 30 C maximum
# temperature rise limit over ambient (room temperature) ... Appropriate de-rating is required" for higher ambient.
# Contact 10 mohm initial (molex_ps-5556-001-001_minifit.txt p.10; HCS figure NOT FOUND)
CONN_A, CONN_A_2CKT, R_CONTACT = 9.5, 10.5, 10e-3
# SQJA36EP (sqja36ep.md, p.1, p.2): Q301, Q601, Q602
FET_RON, FET_RON_125, FET_VDS, FET_VSD_15A = 1.24e-3, 1.90e-3, 40.0, 1.1
FET_RON_TYP = 1.03e-3
# BSC014N06NS (bsc014n06ns.md section 5: p.5 table; 125 C maximum 2.27 mohm from Diagram 9, p.9 [curve], confirmed on the rendered page 2026-11-30; was 2.25 by eye): Q302 since D-017
Q2_RON_TYP, Q2_RON, Q2_RON_125, Q2_VDS, Q2_CISS_MAX = 1.2e-3, 1.45e-3, 2.27e-3, 60.0, 8125e-12
FET_IDSS_25, FET_IDSS_125 = 1e-6, 50e-6
FET_EAS, FET_IAS = 0.115, 48.0
# LM74502 (lm74502.md, p.4, p.5)
VS_ABS = (-65.0, 65.0)
IREV = (100e-6, 150e-6)          # VS leakage with reversed input, typ / max
IQ_ON = (45e-6, 65e-6)
IG = (40e-6, 60e-6, 77e-6)
T_DRV_EN = 75e-6 + 0.22e-6 * 6.5 / 300e-6
# shunt Bourns CSS2H-2512R-1L00F (css2h-2512r-1l00f.md: p.1 1.0 mohm / 5 W at 70 C terminal temperature, TCR +/-75 ppm/C, < 2 nH, -55..170 C;
# p.3 derating curve: 100 % to 70 C terminal, straight line to 0 at 170 C)
RSH, RSH_P70, RSH_TOL, RSH_TCR, RSH_TMAX = 1e-3, 5.0, 0.01, 75e-6, 170.0
# INA228 (ina228.md section 3, 5; datasheet p.3, p.5)
INA_FS = {0: 163.84e-3, 1: 40.96e-3}
INA_LSB = {0: 312.5e-9, 1: 78.125e-9}
INA_VOS, INA_DIFF_ABS, INA_CM_MIN, INA_RDIFF, INA_IPIN = 1e-6, 40.0, -0.3, 92e3, 5e-3
R_FILT = 10.0                   # R502, R503 (B03_hub.yaml)
# battery TVS SMDJ16A Brightking (tvs_bat_smdj16a.md, p.1, p.2)
TVS_VRWM, TVS_VBR, TVS_VC, TVS_IPP = 16.0, (17.8, 19.7), 26.0, 115.4
TVS_TC = 0.001                  # ASSUMED 0.1 %/C (Littelfuse figure; Brightking gives none, tvs_bat_smdj16a.md section 8)
# Fitted gate network values (B03_hub.yaml, read-only): C303 22 nF + R304 10 k on U301; C603 3.3 nF + R603 1 k on U601 (was 2.2 nF until F-40); C301 0.47 uF, C601 0.22 uF
C303_FIT, C603_FIT, C301_FIT, C601_FIT = 22e-9, 3.3e-9, 0.47e-6, 0.22e-6
C603_OLD = 2.2e-9
# loads on the battery path (other calcs)
SL_BRK = (9.5, 12.0, 14.7)      # boost_lm5123.md section 12: timed breaker min / typ / max
SL_FAST = (13.5, 15.2, 17.6)    # fast trip
SL_T = (0.69e-3, 0.99e-3, 1.61e-3)
SL_IN_92 = 7.97                 # boost input current at 9.2 V, 66 W
PI_IN = (2.95, 4.0)             # pi_rail.md: 5 A load at 9.2 V; edge of current limit at 9.2 V
SP_LIM, SP_T = 3.66, 0.202      # B13_spares.yaml SP1_OUT note: highest limit, held up to 202 ms
PORT_TRIP = (9.35, 10.72)       # port_switch.md: hardware trip window
PORT_FAULT_PK = (54.0, 199.0)   # port_switch.md: peak fault current for 0.5 / 0.25 uH (ASSUMED there)
CHG_CEIL = 8.0                  # SPEC 1.5 hard ceiling set by the ICHG resistor
# bus capacitance that is charged when U301 first closes (B01_charger.yaml after D-016 F3; bulk_caps.md B1; cl31b106kbhnnne.md):
# C127, C137, C128, C138 = 4 x 35SVPF39M 39 uF +20 %; C122..C125 = 4 x CL31B106KBHNNNE 10 uF +10 %, taken at 0 V bias (the worst case
# for the first instant). The 100 nF parts (C126, C130, C131, C501) add 0.4 uF and are left out. JP101 fitted.
C_BUS = 4 * 39e-6 * 1.2 + 4 * 10e-6 * 1.1
C_BUS_OLD = 2 * 100e-6 * 1.2 + 4 * 22e-6 * 1.1          # previous issue: 2 x 25SVPF100M + 4 x GRM32ER71E226KE15L
# VLOAD capacitance behind U601 with the Starlink switch and spare outputs off: C1007..C1009, C1015, C1016 5 x 10 uF (B10_pi.yaml, five
# since F-36), C1010 0.1 uF, C1201 0.1 uF (B12_starlink.yaml), C1301 + C1311 1 uF each (B13_spares.yaml), all +10 %
C_VLOAD = (5 * 10e-6 + 0.1e-6 + 0.1e-6 + 2 * 1e-6) * 1.1
C_VLOAD_OLD = (3 * 10e-6 + 0.1e-6 + 0.1e-6 + 2 * 1e-6) * 1.1
# LM74502 more (lm74502.md s.5, p.5): POR rising max, EN/UVLO sink max, charge pump source current min / typ / max
VS_POR_R, EN_SINK_MAX, ICP = 3.9, 5e-6, (162e-6, 300e-6, 600e-6)
FET_CRSS = (138e-12, 175e-12)   # sqja36ep.md s.5 (p.2), at 25 V
FET_CISS_MAX = 6636e-12
SOA_146 = {1e-3: 30.0, 10e-3: 15.0}   # sqja36ep.md SOA at VDS 14.6 V, TC 25 C [curve, +/-40 %]. This is Q301 / Q601 (SQJA36EP), the FET that takes the ramp. The BSC014N06NS (Q302) line is lower: 16.2 A at 1 ms, 3.05 A at 10 ms (bsc014n06ns.md Diagram 3 p.7, rendered page); it is not used in this file's inrush table
# battery_input_stage.md values quoted in section 4 (not recalculated here)
BIS = "state/calcs/battery_input_stage.md"

P("# Battery side: fuse F301, TVS D301, bank shunt R501, drop to VBAT_SYS, inrush (B3, B5)\n")
P("Generated by `state/calcs/battery_side.py`. Constants come from the files named in the script comments and in each section. "
  "GIVEN = from the task brief / CAD_SYNC exchange 7. ASSUMED = not from a datasheet. [curve] = read by eye from a rendered graph. "
  "Everything is a PROPOSAL for Gate 1. Requirements: PRT-003, PRT-008, PRT-009, PRT-015, PWR-024, SNS-005, INT-005, CON-014.\n")
P("**Design input (D-018, 29 Nov): battery A is the BatterySpace PR-CU-R567, 84 Wh, 12.8 V 6.6 Ah** (vendor-page figures as recorded in D-018, not measured; no datasheet file in this repo): "
  f"two {LEAD_AWG} AWG leads, {LEAD_LEN * 1e3:.0f} mm each; {I_PROT:.0f} A protection and a {I_POLY:.0f} A polyswitch; charge {I_CHG_STD} A standard, {I_CHG_MAX} A maximum; cut-off {V_CUTOFF:.0f} V; "
  "no NTC lead (a 10 k NTC is taped to the pack and has its own 2-wire lead to J101). "
  f"J301 is the 4-circuit Mini-Fit Jr 39-30-1040 with HCS terminals (D-017): {CONN_A} A at {LEAD_AWG} AWG in a dual-row 4-circuit housing, wire-to-board "
  f"(`refs/datasheets/txt/molex_ps-45750-001-001_minifit_plus_hcs.txt` p.9; the 2-circuit column of the same row is {CONN_A_2CKT} A).\n")
CHANGES_AT = len(out)
P("```")
P(" pack + (red)  --J301.3-- BATA_P --[F301]-- BATA_F --+--D Q301 S--+--S Q302 D--+-- BAT_BANK --[R501 1 mohm]-- VBAT_SYS --> charger out, U601, D701")
P(" pack - (black)--J301.1-- GND                       |   SQJA36EP |  BSC014N06NS  |")
P(" plug loop     --J301.2 / J301.4 (enable)      U301 VS      U301 SRC          D301 SMDJ16A, D302 to GND, INA228 IN+/VBUS, both port shunts")
P(" NTC taped to the pack, own 2-wire lead --J101 (B1)  +--[R303 4.7k]--Q303 (on only with the bus live)--+")
P("```")
P("Input stage as `state/intent/B03_hub.yaml` after D-017; its analysis is `state/calcs/battery_input_stage.md`.\n")

# ================================================================ 1. fuse
P("## 1. Main battery fuse F301\n")
P("Fuse and holder: Littelfuse Low Profile MINI 0891 in a Keystone 3557-2 holder, the recommendation of `state/datasheets/fuses_lowprofile.md` "
  f"(58 V DC, {FUSE_IR:.0f} A interrupting, seated height bound 8.4 to 15.0 mm against {H_LIMIT} mm, holder {HOLDER_A:.0f} A, {HOLDER_T:.0f} C).\n")

P("### 1.1 Rating: 10 A or 15 A\n")


def band(x):
    if x <= 0.80:
        return "inside the 80 % rule"
    if x < 1.10:
        return "over 80 %, holds (below the 110 % row)"
    if x < 1.35:
        return "MAY OPEN (between the 110 % and 135 % rows)"
    return "opens"


rows = []
for a in (10, 15):
    for t in (25.0, T_AIR, T_BOARD):
        cap = a * rerate(t)
        rows.append([f"{a} A", f"{t:.0f} C", f"{rerate(t) * 100:.1f} % [curve]", f"{cap:.2f} A", f"{I_PACK / cap * 100:.0f} %: {band(I_PACK / cap)}"])
table(["Fuse", "Air at the fuse", "Re-rating", "Re-rated current", f"{I_PACK:.0f} A (pack A's protection limit and polyswitch rating)"], rows)
x70, x85 = I_PACK / (10 * rerate(T_AIR)), I_PACK / (10 * rerate(T_BOARD))
P(f"- **Verdict: 10 A (0891010). At the pack's {I_PACK:.0f} A it runs at {x70 * 100:.0f} % of its re-rated current at {T_AIR:.0f} C and {x85 * 100:.0f} % at {T_BOARD:.0f} C: "
  f"inside the 80 % rule in both** (with the {OLD['i']} A pack it was {OLD['i'] / (10 * rerate(T_AIR)) * 100:.0f} / {OLD['i'] / (10 * rerate(T_BOARD)) * 100:.0f} %, on the line).")
P(f"- **The nuisance-opening band of the previous issue is gone as far as the vendor figures go.** The {OLD['pack']} allowed {OLD['prot']:.0f} A through its protection board, which is "
  f"{OLD['prot'] / (10 * rerate(T_BOARD)) * 100:.0f} % of a hot 10 A fuse. This pack's protection is {I_PROT:.0f} A, {I_PROT / (10 * rerate(T_BOARD)) * 100:.0f} % of the hot fuse, "
  f"below the 110 % row ({11 * rerate(T_BOARD):.1f} A at {T_BOARD:.0f} C) that the fuse must hold for 100 h. Caveat: \"{I_PROT:.0f} A protection\" is the vendor's one-line figure; "
  "the real trip threshold, its tolerance and its delay are NOT FOUND, so how far above 7 A the pack delivers for how long is not known. The polyswitch trip time is NOT FOUND as well.")
P(f"- A 15 A fuse ({I_PACK / (15 * rerate(T_BOARD)) * 100:.0f} % at {I_PACK:.0f} A) buys nothing with this pack and protects the lead and connector less (table below).")
P(f"- Connector: {I_PACK:.0f} A is **{I_PACK / CONN_A * 100:.0f} % of the {CONN_A} A rating** ({LEAD_AWG} AWG, dual-row 4-circuit, wire-to-board, HCS spec p.9): inside the 80 % rule "
  f"({0.8 * CONN_A:.1f} A). With 20 AWG leads it was {OLD['i'] / OLD['conn'] * 100:.0f} % of {OLD['conn']:.0f} A. This closes point 2 of D-017 (D-018 item 2). "
  "The table is for every circuit powered; here two of the four carry the enable loop's microamps. "
  "The rating is for a 30 C rise from room temperature; the page asks for de-rating at higher ambient and gives no figure for 70 C air (NOT FOUND).")
P(f"- The fuse sheet gives no continuous-derating rule beyond the curve; its 110 % row means a 10 A fuse must hold 11 A cold, {11 * rerate(T_AIR):.1f} A at {T_AIR:.0f} C [calc].")
P(f"- Charge direction: {I_CHG_MAX} A maximum is {I_CHG_MAX / (10 * rerate(T_AIR)) * 100:.0f} % of the 10 A fuse at {T_AIR:.0f} C; the standard {I_CHG_STD} A is "
  f"{I_CHG_STD / (10 * rerate(T_AIR)) * 100:.0f} %. The charger's hardware ceiling of {CHG_CEIL:.0f} A (SPEC 1.5) into battery A alone would be "
  f"{CHG_CEIL / (10 * rerate(T_AIR)) * 100:.0f} % of the fuse, **{CHG_CEIL / I_CHG_MAX * 100:.0f} % of the pack's maximum charge current** and over its {I_PROT:.0f} A protection figure: "
  "the fuse does not protect the pack against over-rate charging; the ICHG default and firmware do (`charger_bq25756.md` section 7).\n")

P("What each rating does for a fault on the pack lead or connector fed from the BUS side (ports and charger pushing current back toward a shorted lead; "
  f"the pack's own polyswitch is not in that loop). Connector {CONN_A} A; ampacity of the pack's {LEAD_AWG} AWG lead NOT FOUND.\n")
src = [(f"one port at {I_BPACK:.0f} A", I_BPACK), ("one port at its trip maximum", PORT_TRIP[1]), ("one port at trip max + charger ceiling", PORT_TRIP[1] + CHG_CEIL),
       ("two ports at trip max", 2 * PORT_TRIP[1]), ("two ports at trip max + charger ceiling", 2 * PORT_TRIP[1] + CHG_CEIL)]


def opens(i, a, t):
    x = i / (a * rerate(t))
    if x < 1.10:
        return f"{x * 100:.0f} %: never (below the 110 % row)"
    if x < 1.35:
        return f"{x * 100:.0f} %: NOT GUARANTEED to open (between the 110 % and 135 % rows)"
    for k in range(len(OPEN) - 1, 0, -1):
        if x >= OPEN[k][0]:
            return f"{x * 100:.0f} %: opens within {OPEN[k][2]:g} s"
    return f"{x * 100:.0f} %"


rows = [[n, f"{i:.1f} A", f"{i / CONN_A * 100:.0f} %", opens(i, 10, 25.0), opens(i, 15, 25.0)] for n, i in src]
table(["Bus-side source", "Current into the fault", "Of the connector rating", "10 A fuse at 25 C (worst case for opening)", "15 A fuse at 25 C"], rows)
i_18 = PORT_TRIP[1] + CHG_CEIL
P(f"- A 15 A fuse leaves a band up to 20 A in which it is not guaranteed to open at all: one port plus the charger can push {i_18:.1f} A "
  f"({i_18 / CONN_A * 100:.0f} % of the connector rating) through an {LEAD_AWG} AWG lead indefinitely. A 10 A fuse closes that band at 13.5 A.")
P(f"- **Proposal stays 10 A (0891010)**: it carries the pack's {I_PACK:.0f} A inside the 80 % rule and is the rating that protects the {LEAD_AWG} AWG lead and the {CONN_A} A connector "
  "against current fed back from the bus. "
  "SPEC B3 and PRT-003 say 15 A, so this stays Adi's decision (D-012 item 2). The 15 A part (0891015) fits the same holder; "
  "the 0891 series has no rating between 10 and 15 A (`fuses_lowprofile.md` section 2).\n")

P("### 1.2 I2t and overloads against legitimate events\n")
P(f"All events are taken as drawn from battery A ALONE (no dock pack attached), the worst case for F301. Every event above {I_PROT:.0f} A is also above the pack's own "
  "protection figure; its trip threshold and time are NOT FOUND, so it is ignored here (the fuse is checked as if the pack delivered whatever is asked). "
  "The base-load figures are the other calcs' 9.2 V values; what they become below 9.2 V is in `low_voltage.md`.\n")
ev = []
i1 = SL_FAST[2]
ev.append(("Starlink switch: fast-trip maximum held for the longest breaker time (boost_lm5123.md section 12)", i1, SL_T[2]))
i2 = SL_FAST[2] + PI_IN[1] + 2 * SP_LIM
ev.append(("Same, with the Pi buck at its current-limit edge and both spare outputs in limit at the same instant", i2, SL_T[2]))
i3 = SL_IN_92 + PI_IN[0] + 2 * SP_LIM
ev.append(("Both spare outputs in current limit for their full hold time, on top of Starlink 66 W and Pi 5 A at 9.2 V", i3, SP_T))
i4 = SL_IN_92 + PI_IN[0] + SP_LIM
ev.append(("One spare output in limit, same base load", i4, SP_T))
i5 = SL_IN_92 + PI_IN[0]
rows = []
for n, i, t in ev:
    q = i * i * t
    rows.append([n, f"{i:.1f} A", f"{t * 1e3:.2f} ms", f"{q:.2f} A2s", f"{q / FUSE[10]['i2t'] * 100:.1f} %", f"{q / FUSE[15]['i2t'] * 100:.1f} %",
                 f"{i / (10 * rerate(T_BOARD)) * 100:.0f} %", f"{i / (15 * rerate(T_BOARD)) * 100:.0f} %"])
rows.append(["Base load with no fault: Starlink 66 W + Pi 5 A at 9.2 V", f"{i5:.1f} A", "continuous", "n/a", "n/a", "n/a",
             f"{i5 / (10 * rerate(T_BOARD)) * 100:.0f} %", f"{i5 / (15 * rerate(T_BOARD)) * 100:.0f} %"])
r_in = R_LEADS_20 + FUSE[10]["r"] + FET_RON + Q2_RON
q_c = C_BUS * VB_MAX ** 2 / (2 * r_in)
rows.append([f"Bus capacitors charged at first turn-on, upper bound C x V^2 / (2 R): {C_BUS * 1e6:.0f} uF, {r_in * 1e3:.1f} mohm loop, pack resistance taken as zero",
             f"<= {VB_MAX / r_in:.0f} A peak", "tens of us", f"{q_c:.2f} A2s", f"{q_c / FUSE[10]['i2t'] * 100:.1f} %", f"{q_c / FUSE[15]['i2t'] * 100:.1f} %", "n/a", "n/a"])
table(["Event", "Current", "Duration", "I2t", "Of 10 A fuse I2t (102 A2s typ)", "Of 15 A fuse I2t (198 A2s typ)", f"x 10 A re-rated at {T_BOARD:.0f} C", "x 15 A re-rated"], rows)
P("- **Millisecond events are no threat to either rating:** the worst Starlink breaker let-through is "
  f"{ev[1][1] ** 2 * ev[1][2]:.2f} A2s, {ev[1][1] ** 2 * ev[1][2] / FUSE[10]['i2t'] * 100:.1f} % of the 10 A fuse's typical melting I2t. "
  "This closes the open point in boost_lm5123.md section 12 (\"the fuse does not blow first is unproven\"), with the caveat that 102 A2s is a TYPICAL value "
  "and Littelfuse's pulse-cycle derating chart is not in the repo (NOT FOUND); a factor of 50 or more is in hand.")
P(f"- **The base load cannot be carried by battery A alone, and now the pack says so before the fuse does.** {i5:.1f} A is {i5 / I_PACK * 100:.0f} % of the pack's "
  f"{I_PROT:.0f} A protection figure; it is also {i5 / (10 * rerate(T_AIR)) * 100:.0f} to "
  f"{i5 / (10 * rerate(T_BOARD)) * 100:.0f} % of the hot fuse (the may-open band). Which acts first depends on the pack's trip delay (NOT FOUND). "
  "R-009 already says firmware must not run Starlink and a busy Pi from A alone; it must hold with the MCU in any state the force-on jumper allows. "
  f"Starlink alone at 9.2 V ({SL_IN_92:.2f} A) is already {SL_IN_92 / I_PACK * 100:.0f} % of the pack's limit: see `low_voltage.md` for the current against voltage.")
x3 = i3 / (10 * rerate(T_BOARD))
P(f"- **202 ms spare-output overload:** {i3:.1f} A is {x3 * 100:.0f} % of the fuse re-rated at {T_BOARD:.0f} C ({i3 / 10 * 100:.0f} % cold). The sheet's 200 % row opens in "
  f"0.15 s minimum; so with both spare outputs in limit for 202 ms on top of the base load, a hot 10 A fuse is at the edge of its earliest opening time. "
  f"{i3:.1f} A is {i3 / I_PROT:.1f} times the pack's {I_PROT:.0f} A protection figure, so from A alone the pack should cut first if its protection is faster than 0.15 s (NOT FOUND). "
  f"With one spare in limit ({i4:.1f} A, {i4 / (10 * rerate(T_BOARD)) * 100:.0f} %) the earliest opening lies "
  "between 0.15 and 0.75 s. Not provable either way from the table; the time-current chart on p.1 of the sheet was not read. A 15 A fuse does not open on either "
  f"({i3 / (15 * rerate(T_BOARD)) * 100:.0f} %).")
P(f"- Capacitor inrush: at most {q_c:.2f} A2s even with a zero-ohm pack. No fuse issue. The peak current is dealt with in section 6.\n")

P("### 1.3 Interrupting rating against the pack's short-circuit current\n")
P(f"**Pack short-circuit current and internal resistance: NOT FOUND** (D-018 gives only the {I_PROT:.0f} A protection figure and the {I_POLY:.0f} A polyswitch). "
  f"Bound from what is known: the two {LEAD_AWG} AWG leads, {LEAD_LEN * 1e3:.0f} mm each, are {R_LEADS_20 * 1e3:.1f} mohm at 20 C "
  f"(PHYSICAL CONSTANT, FLAGGED as computed, not a vendor figure: IACS copper, AWG diameter {d_awg * 1e3:.3f} mm, {R_PER_M * 1e3:.1f} mohm/m; solid-wire figure, stranding and crimps add to it).\n")
rows = []
for name, rf, ir in (("LP MINI 0891010 (10 A)", FUSE[10]["r"], FUSE_IR), ("LP MINI 0891015 (15 A)", FUSE[15]["r"], FUSE_IR),
                     ("MINI 0297010 (10 A), connectors.md 10.1", 7.42e-3, 1000.0), ("NANO2 453 10 A in OMNI-BLOK", NANO["r"], NANO["ir32"])):
    r0 = R_LEADS_20 + rf
    isc = VB_MAX / r0
    need = max(0.0, VB_MAX / ir - r0)
    rows.append([name, f"{ir:.0f} A", f"{r0 * 1e3:.1f} mohm", f"{isc:.0f} A", "yes" if isc <= ir else "NO",
                 "none" if need == 0 else f"{need * 1e3:.1f} mohm"])
table(["Fuse", "Interrupting rating (DC, >= 32 V)", "Leads + fuse", "Short at the fuse outlet with a ZERO-ohm pack", "Within rating", "Pack + contact resistance needed to be within rating"], rows)
P("- Every blade fuse (10 A and 15 A) is inside its 1000 A rating on lead and fuse resistance alone, whatever the pack is "
  f"(the {LEAD_AWG} AWG leads are {R_LEADS_20 * 1e3:.1f} mohm where the 20 AWG pair was 20.3 mohm, so the bound is higher than in the previous issue but still under 1000 A).")
P("- The NANO2 fuse in the OMNI-BLOK still needs the pack and contacts to add resistance before 400 A is enough (two contacts at the 10 mohm specification limit "
  "would do it, but that is a maximum, not a guaranteed minimum).")
P("- A fault fed from the BUS side (two other packs and the charger) is limited by the port trips to the currents of section 1.1; the pack-side figure above is the larger one.\n")

# ================================================================ 2. TVS
P("## 2. Battery TVS D301 (SMDJ16A, Brightking, LCSC C310106; `state/datasheets/tvs_bat_smdj16a.md`)\n")
P(f"Named in `B03_hub.yaml`, cathode on BAT_BANK. VRWM {TVS_VRWM} V, VBR {TVS_VBR[0]} to {TVS_VBR[1]} V at 1 mA, VC {TVS_VC} V at IPP {TVS_IPP} A (10/1000 us). "
  "JLC lookup 2026-11-29: C310106 stock 2,688.\n")
rd = (TVS_VC - TVS_VBR[1]) / TVS_IPP
k_hot = 1 + TVS_TC * (T_BOARD - 25)
vc = lambda i, k=1.0: (TVS_VBR[1] + rd * i) * k
i_at = lambda v, k=1.0: (v / k - TVS_VBR[1]) / rd
P(f"Clamp model [calc]: worst-case device (VBR at maximum), straight line between the two datasheet points: V = {TVS_VBR[1]} + {rd * 1e3:.1f} mohm x I at 25 C. "
  f"Hot ({T_BOARD:.0f} C): both points x {k_hot:.3f} (ASSUMED 0.1 %/C, the Littelfuse figure; Brightking gives none). Beyond IPP the line is an extrapolation.\n")
surge = [("ASSUMED realistic: 20 A (about twice a 10 A trip level, inductive kick of the pack lead)", 20.0),
         ("ASSUMED realistic upper: 50 A", 50.0), ("rated IPP", TVS_IPP),
         ("port fault peak, low end (port_switch.md, 0.5 uH ASSUMED there), if all of it returned through D301", PORT_FAULT_PK[0]),
         ("port fault peak, high end (0.25 uH), same; beyond IPP, microseconds long", PORT_FAULT_PK[1])]
table(["Surge current through D301", "Clamp at 25 C", f"Clamp at {T_BOARD:.0f} C"],
      [[n, f"{vc(i):.1f} V", f"{vc(i, k_hot):.1f} V"] for n, i in surge])

pins = [
    ("U301 LM74502 (reverse block)", "VS (5) on BATA_F; EN/UVLO (1) at one third of it", 65.0, "abs max", "lm74502.md s.3 (p.4)"),
    ("Q301 SQJA36EP (battery side)", "drain to source", FET_VDS, "abs max VDS", "sqja36ep.md s.3 (p.1)"),
    ("Q302 BSC014N06NS (bus side, D-017)", "drain to source", Q2_VDS, "V(BR)DSS min", "bsc014n06ns.md s.3 (p.5)"),
    ("Q303 BSS84L (bypass switch, source on BAT_BANK)", "drain to source; gate to source at 0.6 x bus", 50.0, "abs max VDS (VGS 15.6 V of 20 V at the clamp)", "bss84l.md s.3 (p.1); battery_input_stage.md 4.2"),
    ("D302, D303 PMEG10010ELR (B3)", "reverse voltage", 100.0, "reverse voltage", "pmeg10010elr.md s.3 (p.2); battery_input_stage.md 4.6"),
    ("U501 INA228", "IN+ (10), IN- (9), VBUS (8)", 85.0, "abs max", "ina228.md s.3 (p.3)"),
    ("U401, U431 LM74502 (ports)", "VS on the port shunt node", 65.0, "abs max", "lm74502.md s.3 (p.4)"),
    ("U402, U432 INA186A2", "IN+, IN-", 42.0, "abs max", "ina186.md s.3 (p.4)"),
    ("Q401.., port FETs", "drain to source", 60.0, "abs max VDS of the PROPOSED 60 V class (part TBD)", "B04_ports.yaml; port_switch.md concern 1"),
    ("U101 BQ25756", "SRP (14), SRN (13) through 10 ohm; FB through 249 k", 85.0, "abs max", "bq25756.md s.3 (p.6)"),
    ("Q103, Q104 BSC070N10LS5 (charger output side)", "drain to source", 100.0, "abs max VDS", "B01_charger.yaml; bsc070n10ls5.md"),
    ("C127, C137 (CHG_OUT), C128, C138 (CHG_BAT) 35SVPF39M polymer", "rated voltage", 35.0, "RATED voltage; surge rating NOT FOUND", "B01_charger.yaml (D-016 F3); bulk_caps.md B1, NOT FOUND list"),
    ("C122..C125 CL31B106KBHNNNE ceramic (CHG_OUT, 5 mohm from VBAT_SYS)", "rated voltage", 50.0, "RATED voltage", "B01_charger.yaml (D-016 F3); cl31b106kbhnnne.md"),
    ("C126, C130, C131 100 nF ceramic (CHG_OUT, SRP, SRN)", "rated voltage", 100.0, "RATED voltage (value from B01_charger.yaml; generic part, no datasheet file)", "B01_charger.yaml (CRITIC revision M2)"),
    ("C1201 (VLOAD), C1202, C1204, C1214 (Starlink switch pins), C1301, C1311, C1302, C1312 (spares)", "rated voltage", 100.0, "RATED voltage (values from the block files; generic parts)", "B12_starlink.yaml, B13_spares.yaml (CRITIC revision M2)"),
    ("D701 PMEG10010ELR (anode on VBAT_SYS)", "forward; reverse rating", 100.0, "reverse voltage", "pmeg10010elr.md s.3 (p.2)"),
    ("U701 LM5163 (behind D701)", "VIN (2), EN", 100.0, "abs max", "lm5163.md s.3 (p.4)"),
    ("U601 LM74502 (load disconnect)", "VS (5) on VBAT_SYS", 65.0, "abs max", "lm74502.md s.3 (p.4)"),
    ("Q601, Q602, Q1201 SQJA36EP", "drain to source", FET_VDS, "abs max VDS", "sqja36ep.md s.3 (p.1)"),
    ("U1001 TPS56837 (Pi buck, on VLOAD)", "VIN (8)", 32.0, "abs max; recommended max 28 V", "tps56837.md s.3, s.4 (p.4)"),
    ("C1007..C1009, C1015, C1016 CL31B106KBHNNNE, C1010 (buck input, VLOAD)", "rated voltage", 50.0, "RATED voltage", "B10_pi.yaml"),
    ("U1201 LM74910-Q1 (Starlink switch, on VLOAD)", "A (2)", 70.0, "abs max", "lm74910-q1.md s.3 (p.5)"),
    ("U1202 LM5123-Q1 (behind the Starlink switch)", "BIAS, CSP", 50.0, "abs max", "lm5123-q1.md s.3 (p.6)"),
    ("C1213 (Starlink input bulk, behind the switch)", "rated voltage", 35.0, "RATED voltage", "B12_starlink.yaml note"),
    ("U1301, U1302 TPS16630 (spares, on VLOAD)", "IN, P_IN", 67.0, "abs max (75 V for 10 ms)", "tps1663.md s.3 (p.7)"),
]
P("Every part on BATA_F, BAT_BANK, VBAT_SYS, VLOAD, and the nodes one sense resistor or one closed switch away:\n")
rows = []
for n, pin, lim, kind, srcf in sorted(pins, key=lambda r: r[2]):
    ia80, ia100 = i_at(0.8 * lim), i_at(lim)
    f80 = "yes at IPP" if ia80 >= TVS_IPP else f"only below {max(ia80, 0):.0f} A"
    rows.append([n, pin, f"{lim:g} V ({kind})", srcf, f"{TVS_VC / lim * 100:.0f} %", f80,
                 f"{vc(TVS_IPP, k_hot) / lim * 100:.0f} %"])
table(["Part", "Pin(s)", "Limit", "Source", f"{TVS_VC} V clamp / limit", "Within 80 % of the limit (25 C)", f"Hot clamp {vc(TVS_IPP, k_hot):.1f} V / limit"], rows)
P(f"- **Lowest IC absolute maximum: TPS56837 VIN, 32 V.** At rated IPP the clamp is {TVS_VC} V = {TVS_VC / 32 * 100:.0f} % (25 C) and "
  f"{vc(TVS_IPP, k_hot):.1f} V = {vc(TVS_IPP, k_hot) / 32 * 100:.0f} % ({T_BOARD:.0f} C): **protected, but over the 80 % rule** above {i_at(25.6):.0f} A (25 C) / "
  f"{i_at(25.6, k_hot):.0f} A (hot). At the ASSUMED realistic 20 A and 50 A the clamp is {vc(20):.1f} / {vc(50):.1f} V "
  f"({vc(20, k_hot):.1f} / {vc(50, k_hot):.1f} V hot): {vc(50, k_hot) / 32 * 100:.0f} % of 32 V at worst, and under the 28 V recommended maximum. PRT-008 is met for the IC limits.")
P(f"- The extrapolated {PORT_FAULT_PK[1]:.0f} A point ({vc(PORT_FAULT_PK[1]):.1f} V, {vc(PORT_FAULT_PK[1], k_hot):.1f} V hot) would touch the 32 V limit, but it is "
  "beyond the TVS's rated current on a model that is only a two-point line, and it assumes the whole port fault current commutates into D301; "
  "in the port-trip case the bus-side current that is interrupted is each source's own share. Covered by the port short-circuit bench test already listed in port_switch.md.")
v_hot = vc(TVS_IPP, k_hot)
i28, i28h = i_at(0.8 * 35.0), i_at(0.8 * 35.0, k_hot)
P(f"- **Capacitors against the clamp (no 25 V part is left on the bus, D-016 F3).** The lowest-rated capacitors are now the four 35 V polymers "
  f"(C127, C137, C128, C138, and C1213 behind the Starlink switch): the clamp is {TVS_VC} V = {TVS_VC / 35 * 100:.0f} % of 35 V at 25 C and "
  f"{v_hot:.1f} V = {v_hot / 35 * 100:.0f} % at {T_BOARD:.0f} C, at full rated IPP: **inside the 80 % rule ({0.8 * 35:.0f} V) in both cases**, by "
  f"{0.8 * 35 - v_hot:.1f} V when hot (the clamp model reaches 28 V only at {i28h:.0f} A hot / {i28:.0f} A at 25 C, beyond IPP). "
  f"Steady state {VB_MAX} V is {VB_MAX / 35 * 100:.0f} %. The polymer's surge-voltage rating is still NOT FOUND (bulk_caps.md), so the pass rests on the rated voltage. "
  f"The previous issue had 25 V parts here at {TVS_VC / 25 * 100:.0f} to {v_hot / 25 * 100:.0f} % of rating.")
P(f"- 50 V ceramics (C122..C125 on CHG_OUT; C1007..C1009, C1015, C1016, C1010 on VLOAD): {VB_MAX} V continuous is {VB_MAX / 50 * 100:.0f} % (ceramic rule: 50 % of the continuous voltage, met); "
  f"the clamp is {TVS_VC / 50 * 100:.0f} % at 25 C and {v_hot / 50 * 100:.0f} % hot, in a surge only. These two groups are the parts the block files list as "
  "\"not changed\" under CRITIC revision M2: decision stays open there (no 100 V 10 uF part has a datasheet file).")
P(f"- 100 V ceramics (C126, C130, C131 in B1; C1201, C1202, C1204, C1214 in B12; C1301, C1311, C1302, C1312 in B13; all 50 V before CRITIC revision M2): "
  f"{VB_MAX} V is {VB_MAX / 100 * 100:.0f} %, the clamp {TVS_VC / 100 * 100:.0f} % / {v_hot / 100 * 100:.0f} % hot (was {TVS_VC / 50 * 100:.0f} % / {v_hot / 50 * 100:.0f} % of 50 V). "
  f"The gate capacitors C303 and C603 are 100 V as well since the battery-stage critic (B03_hub.yaml): the gate node is up to {VB_MAX + 13.9:.1f} V in normal use ({(VB_MAX + 13.9):.0f} %), "
  f"{TVS_VC + 13.9:.1f} V with the bus at the clamp (gate drive 13.9 V, `battery_input_stage.md` 4.6).")
P(f"- Stand-off: {TVS_VRWM} V against 1.1 x {VB_MAX} = {1.1 * VB_MAX:.2f} V: short by {1.1 * VB_MAX - TVS_VRWM:.2f} V (already logged, tvs_bat_smdj16a.md concern 1).")
P("- D301 is the unidirectional part and must stay unidirectional. With a reversed pack the bus is no longer pulled down through a bypass resistor (Q303 is off with the bus dead); "
  "the leakage that remains returns through D302 (`battery_input_stage.md` 4.3).\n")

# ================================================================ 3. shunt
P("## 3. Bank shunt R501 (Bourns CSS2H-2512R-1L00F, 1 mohm 1 %, LCSC C4175647; `state/datasheets/css2h-2512r-1l00f.md`)\n")
P(f"1.0 mohm, power rating {RSH_P70:.0f} W at 70 C TERMINAL temperature (p.1), derating in a straight line to zero at {RSH_TMAX:.0f} C (p.3 [curve]), "
  f"TCR +/-{RSH_TCR * 1e6:.0f} ppm/C including the copper terminals, inductance under 2 nH, body height 0.78 mm max (p.2). JLC lookup 2026-11-29: stock 2,296.\n")
derate = lambda t: max(0.0, min(1.0, (RSH_TMAX - t) / (RSH_TMAX - 70.0)))
i_bank = I_PACK + 2 * I_BPACK
i_trip = I_PROT + 2 * PORT_TRIP[1]
cases = [("battery A at its limit", I_PACK), (f"two ports at {I_BPACK:.0f} A", 2 * I_BPACK),
         ("net class of BAT_BANK / VBAT_SYS (_shared.yaml)", 15.0),
         (f"A + two ports, all at {I_BPACK:.0f} A: worst continuous the packs allow", i_bank),
         (f"A at its {I_PROT:.0f} A protection figure + two ports at the port trip maximum (fault level, not continuous)", i_trip)]
p_hot = RSH_P70 * derate(T_BOARD + 15)
rows = []
for n, i in cases:
    p = i * i * RSH
    rows.append([n, f"{i:.1f} A", f"{i * RSH * 1e3:.1f} mV", f"{p * 1e3:.0f} mW", f"{p / RSH_P70 * 100:.1f} %", f"{p / p_hot * 100:.1f} %",
                 f"{i * RSH / INA_FS[1] * 100:.0f} %", f"{i * RSH / INA_FS[0] * 100:.0f} %"])
table(["Case", "Current", "Shunt voltage", "Power", "Of 5 W rating", f"Of the rating at a {T_BOARD + 15:.0f} C terminal ({p_hot:.1f} W)",
       "Of +/-40.96 mV range", "Of +/-163.84 mV range"], rows)
P(f"- SNS-005 (dissipation at 15 A <= 50 % of rating): {15 ** 2 * RSH * 1e3:.0f} mW is {15 ** 2 * RSH / RSH_P70 * 100:.1f} % of 5 W. Pass with a wide margin, "
  "also against the \"2 W\" figure in the intent file and at any derating.")
P(f"- Self-heating: the datasheet gives no thermal resistance (NOT FOUND), so no temperature rise is quoted. At {i_bank ** 2 * RSH:.2f} W worst continuous the part runs at a tenth of "
  f"its rating; the terminal temperature is set by the board ({T_BOARD:.0f} C) and the copper around it, not by the shunt.")
P(f"- Resistance drift: +/-{RSH_TCR * 1e6:.0f} ppm/C x 60 C = +/-{RSH_TCR * 60 * 100:.2f} %, plus 1 % tolerance: +/-{(RSH_TOL + RSH_TCR * 60) * 100:.2f} % on the current reading "
  "before calibration (the INA228 adds 0.05 % gain error, ina228.md section 5).")
P("")
table(["INA228 setting", "Shunt full scale", "Current full scale on 1 mohm", "Resolution", f"Worst continuous {i_bank:.1f} A uses", f"Fault level {i_trip:.1f} A"],
      [[f"ADCRANGE = {k}" + (" (reset default)" if k == 0 else " (firmware must set it at every boot)"), f"+/-{INA_FS[k] * 1e3:.2f} mV", f"+/-{INA_FS[k] / RSH:.2f} A",
        f"{INA_LSB[k] / RSH * 1e3:.4f} mA per LSB", f"{i_bank * RSH / INA_FS[k] * 100:.0f} %", f"{i_trip * RSH / INA_FS[k] * 100:.0f} %"] for k in (1, 0)])
P(f"- Inputs: {i_trip * RSH * 1e3:.1f} mV differential at the fault level against +/-{INA_DIFF_ABS:.0f} V absolute maximum; common mode {VB_MIN} to {VB_MAX} V "
  f"(26 V at the TVS clamp) against {INA_CM_MIN} to 85 V. A hard short of several hundred amps stays inside the differential rating by a factor of 100 "
  f"but over-ranges the 40.96 mV range above {INA_FS[1] / RSH:.1f} A (reading clips, no damage).")
P(f"- Resolution is not the limit: {INA_LSB[1] / RSH * 1e3:.3f} mA per LSB against an offset of +/-{INA_VOS / RSH * 1e3:.0f} mA maximum (1 uV, ina228.md concern 2).")
P(f"- Filter resistors R502 / R503 ({R_FILT:.0f} ohm each) against the {INA_RDIFF / 1e3:.0f} kohm typical differential input impedance: "
  f"gain error -{2 * R_FILT / (INA_RDIFF + 2 * R_FILT) * 100:.3f} % [calc], smaller than the shunt tolerance; to be folded into SHUNT_CAL.\n")

# ================================================================ 4. reversed battery: pointer
P("## 4. Reversed pack on J301: moved to `state/calcs/battery_input_stage.md`\n")
P("The walk through the old D-013 stage (22 k bypass straight across the block, enable tied to VS), its Schottky-clamp fix and the R303 study that stood here are withdrawn: "
  "that stage does not exist any more. The battery A input is the D-017 circuit (`state/intent/B03_hub.yaml`; DECISIONS.md D-017), and its reversed-pack analysis is "
  f"`{BIS}`: section 3 (circuit), 4.3 (reversed pack on a dead bus), 4.4 (gate clamp and the SRC pin), 4.6 (voltage ratings), 5 (the eight cases), 7 (bench tests B1 to B8). "
  "Nothing is recalculated here. **DECISIONS.md D-017 as amended after the independent critic (`state/CRITIC/2026-11-29_battery_input_stage.md`) says the stage does NOT fully close PRT-009**: "
  "three windows remain in which a reversed pack meets closed FETs, and the block file has since gained an enable clamp (D305 + R313) that the calc file does not yet contain. "
  "The figures below are those of the calc file as it stands; they are quoted because other sections or other calcs use them:\n")
table(["Quantity", "Value in battery_input_stage.md", "Section there", "Was, with the D-013 stage (previous issue of this file)"], [
    ["BAT_BANK with a reversed pack on a dead bus", "about -0.17 V typ at 25 C (leakage only, 1.1 uA); -0.3 V limit; paper pass on a typical curve, bench B1", "4.3", "-0.34 V at 25 C, -0.46 V at -40 C, at 0.66 mA through the 22 k"],
    ["Q302 drain to source, reversed pack, bus live", f"{2 * VB_MAX:.1f} V = {2 * VB_MAX / Q2_VDS * 100:.0f} % of {Q2_VDS:.0f} V; {TVS_VC + VB_MAX:.1f} V = {(TVS_VC + VB_MAX) / Q2_VDS * 100:.0f} % at the TVS clamp", "4.6",
     f"{2 * VB_MAX / FET_VDS * 100:.0f} % and {(TVS_VC + VB_MAX) / FET_VDS * 100:.0f} % of {FET_VDS:.0f} V (SQJA36EP)"],
    ["R303 (4.7 k, behind Q303), reversed pack on a live bus", "6.2 mA, 181 mW = 73 % of 0.25 W (rating ASSUMED there)", "4.2", "22 k: 1.33 mA, 39 mW"],
    ["U301 start through the bypass at a 9.2 V bus", "VS 6.0 V worst against 3.9 V needed", "4.2", "22 k: marginal (failed at the pump's typical current)"],
    ["FET pair resistance (SQJA36EP + BSC014N06NS)", "2.69 mohm max at 25 C, 4.17 mohm at 125 C", "4.5", "2.48 / 3.80 mohm (2 x SQJA36EP)"],
    ["Standing current of the stage", "68.6 uA typ / 91.4 uA max", "4.8", "45 / 65 uA"],
    ["U301 SRC pin against V(VS) + 0.3 V, reversed pack", "0.21 V typ at 25 C through D304; outside below about -18 C on typical curves; bench B1", "4.4", "NOT PROVEN"],
])
P("**The pack NTC lead on J101 is a different question since D-018.** The PR-CU-R567 has no NTC lead; a 10 k NTC is taped to the pack and comes to J101 on its own "
  "2-wire lead, both wires returning to the board. A reversed J301 therefore no longer puts the pack voltage behind the NTC. What remains is a damaged NTC lead touching a pack "
  f"terminal ({VB_MAX} V on the BQ25756 TS pin, abs max 6 V / -0.3 V): analysed in `wing_ntc.md` section 9, with a QUESTION left in B1.\n")

# ================================================================ 5. drop
P(f"## 5. Drop and loss from the pack to VBAT_SYS at {I_PACK} A\n")
r_fuse_hot = FUSE[10]["vdrop"] / 10.0
el = [
    (f"Pack leads, 2 x {LEAD_LEN * 1e3:.0f} mm {LEAD_AWG} AWG (off board; PHYSICAL CONSTANT)", R_LEADS_20, R_LEADS_HOT, "20 C / 70 C copper"),
    ("J301 contacts, + and - (4-circuit header, still one contact per pole; Molex PS-5556 p.10: 10 mohm initial; HCS figure NOT FOUND)", 0.0, 2 * R_CONTACT, "0 / specification limit, two contacts"),
    ("F301 0891010 (cold typ 7.59 mohm; 97 mV at 10 A = 9.7 mohm at rated current)", FUSE[10]["r"], r_fuse_hot, "cold typ / at rated current"),
    (f"Q301 SQJA36EP ({FET_RON_TYP * 1e3:.2f} typ 25 C / {FET_RON_125 * 1e3:.2f} max 125 C) + Q302 BSC014N06NS ({Q2_RON_TYP * 1e3:.1f} typ 25 C, p.5 / about {Q2_RON_125 * 1e3:.2f} at 125 C, Diagram 9 p.9 [curve])",
     FET_RON_TYP + Q2_RON_TYP, FET_RON_125 + Q2_RON_125, "typ 25 C / max 125 C; pair maximum at 25 C is 2.69 mohm (battery_input_stage.md 4.5)"),
    ("R501 shunt (1 mohm +/-1 %, +/-75 ppm/C)", RSH * 0.99, RSH * (1 + RSH_TOL + RSH_TCR * 60), "min / max"),
    ("Board copper J301 to R501, both poles", None, None, "NOT FOUND: no layout yet (calcs/trace_widths.md gives widths, not lengths)"),
]
rows, lo, hi, lo_b, hi_b = [], 0.0, 0.0, 0.0, 0.0
for k, (n, a, b, note) in enumerate(el):
    if a is None:
        rows.append([n, "?", "?", "?", "?", note])
        continue
    lo += a
    hi += b
    if k > 0:
        lo_b += a
        hi_b += b
    rows.append([n, f"{a * 1e3:.2f}", f"{b * 1e3:.2f}", f"{a * I_PACK * 1e3:.0f} / {b * I_PACK * 1e3:.0f}", f"{a * I_PACK ** 2 * 1e3:.0f} / {b * I_PACK ** 2 * 1e3:.0f}", note])
rows.append(["**Total, pack terminals to VBAT_SYS**", f"**{lo * 1e3:.1f}**", f"**{hi * 1e3:.1f}**", f"**{lo * I_PACK * 1e3:.0f} / {hi * I_PACK * 1e3:.0f}**",
             f"**{lo * I_PACK ** 2 * 1e3:.0f} / {hi * I_PACK ** 2 * 1e3:.0f}**", "without board copper"])
rows.append(["of which on the board (J301 pins to VBAT_SYS)", f"{lo_b * 1e3:.1f}", f"{hi_b * 1e3:.1f}", f"{lo_b * I_PACK * 1e3:.0f} / {hi_b * I_PACK * 1e3:.0f}",
             f"{lo_b * I_PACK ** 2 * 1e3:.0f} / {hi_b * I_PACK ** 2 * 1e3:.0f}", ""])
table(["Element", "Low (mohm)", "High (mohm)", f"Drop at {I_PACK} A, low / high (mV)", "Loss, low / high (mW)", "Basis"], rows)
v_lo, v_hi = V_CUTOFF - hi * I_PACK, V_CUTOFF - lo * I_PACK
r_bank = hi - RSH * (1 + RSH_TOL + RSH_TCR * 60)
r_bank_lo = lo - RSH * 0.99
P(f"- **Leads:** {R_LEADS_20 * 1e3:.1f} to {R_LEADS_HOT * 1e3:.1f} mohm for 2 x {LEAD_LEN * 1e3:.0f} mm of {LEAD_AWG} AWG (computed from copper resistivity, FLAGGED: not a vendor figure; "
  f"the 20 AWG pair of the previous pack was 20.3 to 24.3 mohm): "
  f"{R_LEADS_20 * I_PACK * 1e3:.0f} to {R_LEADS_HOT * I_PACK * 1e3:.0f} mV and {R_LEADS_20 * I_PACK ** 2:.2f} to {R_LEADS_HOT * I_PACK ** 2:.2f} W at {I_PACK:.0f} A, lost in the harness, inside the box.")
P(f"- **Pack-to-bus drop at {I_PACK:.0f} A: {lo * I_PACK * 1e3:.0f} to {hi * I_PACK * 1e3:.0f} mV** ({lo * 1e3:.1f} to {hi * 1e3:.1f} mohm; was {OLD['lo']} to {OLD['hi']} mohm). "
  "The high figure carries 20 mohm of contact resistance at the specification limit; the low figure has none.")
P(f"- **Lowest board input at full current: with the pack at its {V_CUTOFF:.0f} V cut-off and {I_PACK:.0f} A flowing, VBAT_SYS is {v_lo:.2f} to {v_hi:.2f} V** "
  f"({lo * I_PACK / V_CUTOFF * 100:.1f} to {hi * I_PACK / V_CUTOFF * 100:.1f} % below the pack), before board copper (NOT FOUND, no layout). "
  f"The previous issue had 8.77 to 8.97 V (9.2 V cut-off, 7.3 A). The block calcs were written for a 9.2 V minimum (the boost for 10.5 V with 9.2 V as a survival case): "
  "what each does between its own minimum and this figure is in **`low_voltage.md`**. In practice firmware opens the loads at 11.0 V (SPEC 1.5) long before this; "
  "the corner matters when firmware is not in charge (hung MCU, force-on jumpers) or a pack sags under a pulse. "
  f"Note the cut-off is on the pack's cell-side voltage and \"{V_CUTOFF:.0f} V\" is the vendor's figure with no tolerance or delay (NOT FOUND).")
P(f"- **The INA228 VBUS pin is on BAT_BANK**, so at {I_PACK:.0f} A it reads {r_bank_lo * I_PACK * 1e3:.0f} to {r_bank * I_PACK * 1e3:.0f} mV below the pack. The firmware thresholds of SPEC 1.5 "
  f"(12.0 V warn, 11.0 V disconnect) act early by that much at full load and correctly at light load: at {I_PACK:.0f} A the 11.0 V rule fires with the pack still at about "
  f"{11.0 + r_bank_lo * I_PACK:.2f} to {11.0 + r_bank * I_PACK:.2f} V. Firmware can add I x R back (it knows the current); the rebound when the load drops is the same size, "
  f"so the recovery hysteresis must exceed about {r_bank * I_PACK:.2f} V or the station will cycle.")
P(f"- Fuse loss at {I_PACK:.0f} A: {FUSE[10]['r'] * I_PACK ** 2 * 1e3:.0f} to {r_fuse_hot * I_PACK ** 2 * 1e3:.0f} mW, the largest single loss on the board side of this path, "
  f"inside an insulated holder in {T_AIR:.0f} C air. A 15 A fuse would lose {FUSE[15]['r'] * I_PACK ** 2 * 1e3:.0f} mW.")
P(f"- Reverse-block FET pair (SQJA36EP + BSC014N06NS): {(FET_RON_TYP + Q2_RON_TYP) * I_PACK ** 2 * 1e3:.0f} to {(FET_RON_125 + Q2_RON_125) * I_PACK ** 2 * 1e3:.0f} mW at {I_PACK:.0f} A; "
  f"{(FET_RON_125 + Q2_RON_125) * I_PACK * 1e3:.0f} mV worst.")
P("- NTC reference: the pack A NTC is taped on and returns on its own wire to J101 pin 2 (board GND), so the drop in the black power lead no longer shifts the TS reading "
  "(it did when the NTC was assumed to return inside the pack). The lead carries no power current.\n")

# ================================================================ 6. inrush
P("## 6. Gate capacitors for inrush control on U301 and U601\n")
P("Formula from `state/datasheets/lm74502.md` s.8, datasheet p.12 and Figure 8-2 (LM74502 only, not the H version): a capacitor Cdvdt from the GATE node to GND through an "
  f"isolation resistor RG slows the gate ramp; **Cdvdt = IGATE x COUT / IINRUSH**, IGATE = {IG[1] * 1e6:.0f} uA typical ({IG[0] * 1e6:.0f} to {IG[2] * 1e6:.0f} uA, p.5). "
  "Ramp time = COUT x VIN / IINRUSH [calc]. The figure shows a single FET; here GATE drives two, in the same way as the reference circuit of Figure 9-1 (p.14).\n")
P(f"- U301 charges the bus: C127, C137, C128, C138 (4 x 39 uF 35SVPF39M, +20 %) and C122..C125 (4 x 10 uF CL31B106KBHNNNE, +10 %, at 0 V bias) = **{C_BUS * 1e6:.0f} uF** "
  f"(B01_charger.yaml after D-016 F3, bulk_caps.md B1). The previous issue had {C_BUS_OLD * 1e6:.0f} uF (2 x 100 uF + 4 x 22 uF, parts that no longer exist).")
P(f"- U601 charges VLOAD with the Starlink switch and the spare outputs still off: C1007..C1009, C1015, C1016 (five 10 uF since F-36), C1010, C1201, C1301, C1311 = **{C_VLOAD * 1e6:.1f} uF** (+10 %) "
  f"(B10_pi.yaml, B12_starlink.yaml, B13_spares.yaml). The previous issue had {C_VLOAD_OLD * 1e6:.1f} uF (three 10 uF).\n")
E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]


def e12(c):
    best = min((m * 10 ** d for d in range(-12, -5) for m in E24[::2]), key=lambda v: abs(math.log(v / c)))
    return best


rows = []
for name, c in (("U301 (bus)", C_BUS), ("U601 (VLOAD)", C_VLOAD)):
    for tgt in (1.0, 3.0):
        cd = IG[1] * c / tgt
        cs = e12(cd)
        ir = [k * c / cs for k in IG]
        t = c * VB_MAX / ir[1]
        e = 0.5 * c * VB_MAX ** 2
        soa = SOA_146[10e-3] if t > 1e-3 else SOA_146[1e-3]
        rows.append([name, f"{c * 1e6:.0f} uF", f"{tgt:.0f} A", f"{cd * 1e9:.2f} nF", f"{cs * 1e9:.3g} nF", f"{ir[0]:.2f} / {ir[1]:.2f} / {ir[2]:.2f} A",
                     f"{t * 1e3:.2f} ms", f"{e * 1e3:.0f} mJ", f"{soa:.0f} A x 0.6 x 0.6 = {soa * 0.36:.1f} A; inrush max is {ir[2] / (soa * 0.36) * 100:.0f} % of it"])
fit = {}
for name, c, cs in (("U301 (bus), **as fitted: C303**", C_BUS, C303_FIT), ("U601 (VLOAD), **as fitted: C603**", C_VLOAD, C603_FIT)):
    ir = [k * c / cs for k in IG]
    t = c * VB_MAX / ir[1]
    e = 0.5 * c * VB_MAX ** 2
    soa = SOA_146[10e-3] if t > 1e-3 else SOA_146[1e-3]
    fit[name[:4]] = (ir, t)
    rows.append([name, f"{c * 1e6:.0f} uF", "-", "-", f"{cs * 1e9:.3g} nF (B03_hub.yaml)", f"{ir[0]:.2f} / {ir[1]:.2f} / {ir[2]:.2f} A",
                 f"{t * 1e3:.2f} ms", f"{e * 1e3:.0f} mJ", f"{soa:.0f} A x 0.6 x 0.6 = {soa * 0.36:.1f} A; inrush max is {ir[2] / (soa * 0.36) * 100:.0f} % of it"])
table(["Controller", "COUT", "Target", "Cdvdt by the formula", "Nearest E12 value", "Inrush with that value at IGATE min / typ / max", "Ramp time at 14.6 V (typ)",
       "Energy in the pass FET (0.5 C V^2)", "SOA of the SQJA36EP at 14.6 V for the next longer pulse [curve], x 0.6 hot x 0.6 reading error"], rows)
slew0 = IG[1] / FET_CRSS[0]
c303_1a, c603_1a = e12(IG[1] * C_BUS / 1.0), e12(IG[1] * C_VLOAD / 1.0)
f3, f6 = fit["U301"][0], fit["U601"][0]
P(f"- **U301 as fitted (C303 {C303_FIT * 1e9:.0f} nF, chosen for the old {C_BUS_OLD * 1e6:.0f} uF): {f3[0]:.2f} / {f3[1]:.2f} / {f3[2]:.2f} A into the {C_BUS * 1e6:.0f} uF now on the bus**, "
  f"ramp {fit['U301'][1] * 1e3:.1f} ms typ. Lower than the 1 A target, on the safe side; `battery_input_stage.md` 4.7 uses the same figures, the C303 role text in `B03_hub.yaml` still quotes 0.61 / 0.92 / 1.18 A into 337 uF (stale wording). "
  f"The formula value for 1 A is now {c303_1a * 1e9:.0f} nF. Keeping {C303_FIT * 1e9:.0f} nF needs no change to the clamp timing of `battery_input_stage.md` 4.4 (R304 x C303, R312 x C305); "
  f"changing it to {c303_1a * 1e9:.0f} nF would need that section re-run. Decision, not made here.")
f6_old = tuple(g * C_VLOAD / C603_OLD for g in IG)
P(f"- **U601 as fitted (C603 {C603_FIT * 1e9:.1f} nF in `B03_hub.yaml` since F-40; was {C603_OLD * 1e9:.1f} nF, chosen for {C_VLOAD_OLD * 1e6:.1f} uF): "
  f"{f6[0]:.2f} / {f6[1]:.2f} / {f6[2]:.2f} A into the {C_VLOAD * 1e6:.1f} uF now on VLOAD** (five buck input capacitors, not three), ramp {fit['U601'][1] * 1e3:.2f} ms typ at 14.6 V. "
  f"With {C603_OLD * 1e9:.1f} nF it was {f6_old[0]:.2f} / {f6_old[1]:.2f} / {f6_old[2]:.2f} A. The formula value for 1 A is {c603_1a * 1e9:.1f} nF"
  f"{': the fitted part is that value' if c603_1a == C603_FIT else ': NOT the fitted value'}. At the highest gate current (77 uA) the inrush is {f6[2]:.2f} A, "
  f"{f6[2] / I_PACK * 100:.0f} % of the pack's {I_PACK} A, far inside the FET's safe area (table). The gate node sees up to {VB_MAX + 13.9:.1f} V in normal use on the 100 V part.")
P(f"- For 3 A the formula gives {e12(IG[1] * C_BUS / 3.0) * 1e9:.1f} nF and {e12(IG[1] * C_VLOAD / 3.0) * 1e9:.2f} nF. 1 A is the better target: it is well under the pack's {I_PACK} A, "
  "the ramp is still only a few milliseconds, and the FET stays far inside its safe area. The U601 values are small enough that the FET's own gate-drain "
  f"capacitance ({FET_CRSS[0] * 1e12:.0f} pF typ at 25 V, more at low voltage) adds noticeably to them: the real inrush will be below the formula figure.")
P(f"- Why it is needed: with no capacitor the only thing slowing the source-follower ramp is that gate-drain capacitance: {IG[1] * 1e6:.0f} uA / {FET_CRSS[0] * 1e12:.0f} pF = "
  f"{slew0 / 1e6:.2f} V/us [calc], which into {C_BUS * 1e6:.0f} uF would ask for {slew0 * C_BUS:.0f} A and into {C_VLOAD * 1e6:.0f} uF for {slew0 * C_VLOAD:.0f} A. "
  "Order of magnitude only (Crss is given at 25 V, for the SQJA36EP), but it means the inrush would be set by the lead and pack resistance, not by the controller.")
P("- RG: the datasheet gives NO value (lm74502.md NOT FOUND list). Fitted: R304 10 k on U301 (raised from 1 k for the gate clamp, `battery_input_stage.md` 4.4: 0.22 ms against the ramp), "
  "R603 1 k on U601 (as B12 uses on the LM74910, B12_starlink.yaml R1209). Both to be confirmed on the bench.")
cg3 = C303_FIT + FET_CISS_MAX + Q2_CISS_MAX
cg6 = C603_FIT + 2 * FET_CISS_MAX
P(f"- Charge pump capacitor: the datasheet asks for C(VCAP) >= 10 x Ciss of the FETs (lm74502.md s.8, p.15). If Cdvdt is counted with the gate load (my reading, not a datasheet statement): "
  f"U301 has {C303_FIT * 1e9:.0f} nF + {FET_CISS_MAX * 1e9:.1f} nF (SQJA36EP) + {Q2_CISS_MAX * 1e9:.1f} nF (BSC014N06NS, bsc014n06ns.md p.5) = {cg3 * 1e9:.1f} nF, x 10 = {cg3 * 10 * 1e6:.2f} uF "
  f"against C301 {C301_FIT * 1e6:.2f} uF: {'met' if C301_FIT >= 10 * cg3 else 'NOT met'} ({C301_FIT / cg3:.1f} x). "
  f"U601 has {C603_FIT * 1e9:.1f} nF + 2 x {FET_CISS_MAX * 1e9:.1f} nF = {cg6 * 1e9:.1f} nF, x 10 = {cg6 * 10 * 1e6:.3f} uF against C601 {C601_FIT * 1e6:.2f} uF: {'met' if C601_FIT >= 10 * cg6 else 'NOT met'}"
  f"{'' if c603_1a == C603_FIT else f'; with {c603_1a * 1e9:.1f} nF it would be {(c603_1a + 2 * FET_CISS_MAX) * 10 * 1e6:.3f} uF, still met' if C601_FIT >= 10 * (c603_1a + 2 * FET_CISS_MAX) else '; NOT met with the larger Cdvdt'}. "
  f"Driver start delay with C301 0.47 uF: {(75e-6 + C301_FIT * 6.5 / 300e-6) * 1e3:.1f} ms typ (formula p.11).")
P("- Turn-off is not slowed in the same proportion: the controller pulls GATE to SRC through 0.4 to 2 ohm (p.5) and RG isolates the capacitor (p.12). U301 never needs to turn "
  "off quickly; for U601 the turn-off time with RG and Cdvdt fitted should be measured, since B6 is the master cut.")
P("- A second closure after a brown-out with the bus partly charged, and U601 closing onto a VLOAD that a load is already drawing from, are not covered by the formula: bench items.\n")

# ================================================================ 7. concerns
P("## 7. CONCERNS (each needs a design change or a decision)\n")
cc = [
    f"**Fuse rating (decision, D-012 item 2).** 10 A stays the proposal and now has margin: {I_PACK / (10 * rerate(T_AIR)) * 100:.0f} % (70 C) to "
    f"{I_PACK / (10 * rerate(T_BOARD)) * 100:.0f} % (85 C) of its re-rated current at the pack's {I_PACK:.0f} A, and it protects the {LEAD_AWG} AWG lead and the {CONN_A} A connector against "
    "current fed back from the bus (a 15 A fuse is not guaranteed to open below 20 A). SPEC / PRT-003 say 15 A: a SPEC change for Adi.",
    f"**Battery A alone cannot carry the full load: its limit is {I_PROT:.0f} A.** Starlink + Pi at 9.2 V is {SL_IN_92 + PI_IN[0]:.1f} A, and Starlink alone at 9.2 V is {SL_IN_92:.2f} A. "
    "The pack's protection (threshold tolerance and delay NOT FOUND) and then the fuse are what stand behind firmware rule R-009; with a hung MCU or a force-on jumper the result is a pack "
    "cut-off or an open fuse, not damage. Section 1.2; `low_voltage.md`.",
    "**NTC lead of pack A.** No longer tied to the reversed-plug case (the NTC is taped on, with its own 2-wire lead). The TS pin is still unprotected against the lead touching a pack "
    "terminal: `wing_ntc.md` section 9, QUESTION in `B01_charger.yaml`.",
    f"**Connector: closed.** {I_PACK:.0f} A is {I_PACK / CONN_A * 100:.0f} % of the {CONN_A} A rating of the 4-circuit HCS housing at {LEAD_AWG} AWG (HCS spec p.9): inside the 80 % rule. "
    "No derating figure for 70 C air (NOT FOUND) remains the caveat. The block file `B03_hub.yaml` still quotes the 20 AWG figure (8 A) in J301's note: stale wording, not edited here.",
    f"**Inrush on U301 is below the 1 A target; U601 is on it since F-40** (section 6). C303 {C303_FIT * 1e9:.0f} nF gives {f3[0]:.2f} / {f3[1]:.2f} / {f3[2]:.2f} A into {C_BUS * 1e6:.0f} uF "
    f"(it was chosen for {C_BUS_OLD * 1e6:.0f} uF): lower, acceptable, kept so that the clamp timing of `battery_input_stage.md` 4.4 stands. "
    f"C603 is now {C603_FIT * 1e9:.1f} nF in `B03_hub.yaml`: {f6[0]:.2f} / {f6[1]:.2f} / {f6[2]:.2f} A into {C_VLOAD * 1e6:.1f} uF (with {C603_OLD * 1e9:.1f} nF it was up to {IG[2] * C_VLOAD / C603_OLD:.2f} A). "
    f"The C603 role text in `B03_hub.yaml` still says \"into the 35 uF on VLOAD ... 0.64 / 0.97 / 1.24 A\": stale wording, the value is right (not edited here).",
    f"**Voltage at the board is {lo * I_PACK * 1e3:.0f} to {hi * I_PACK * 1e3:.0f} mV below the pack at {I_PACK:.0f} A, and the pack now runs down to {V_CUTOFF:.0f} V.** The board's lowest input "
    f"at full current is {v_lo:.2f} to {v_hi:.2f} V (was about 8.8 V). `low_voltage.md` walks every block through it. The INA228 bus reading needs I x R compensation or a recovery "
    f"hysteresis above about {r_bank * I_PACK:.2f} V. Section 5.",
    "**Fuse holder is hand-fitted and its seated height is a bound, not a figure** (8.4 to 15.0 mm); Keystone names the fuse \"897 series\" where Littelfuse says 0891 "
    "(`fuses_lowprofile.md` concerns 1 to 3). Buy and measure before the footprint is frozen.",
    f"**TPS56837 at the clamp:** {TVS_VC} V is {TVS_VC / 32 * 100:.0f} % of 32 V ({v_hot / 32 * 100:.0f} % hot) at full IPP: one to six points over the 80 % rule, inside it below about "
    f"{i_at(25.6, k_hot):.0f} to {i_at(25.6):.0f} A. Already logged in tvs_bat_smdj16a.md concern 5; needs the surge level agreed.",
    "**50 V ceramics on the 26 V-clamp nets** (C122..C125, the five buck input capacitors, C1010): 29 % continuous, 52 to 55 % in a surge. Listed as not changed in the block files "
    "(no 100 V 10 uF part has a datasheet file). Section 2.",
    "`battery_input_stage.md` 4.7 and section 5 case 6 use 337 uF for the bus (the old capacitors), and the whole file uses a 9.2 V pack floor and 8.8 V board floor (now 8.0 V and about 7.6 V): "
    "that calc is not edited here; `low_voltage.md` section 4 re-checks its low-voltage rows.",
]
for n, c in enumerate(cc, 1):
    P(f"{n}. {c}")
P("")
P("Closed since the previous issue: 25 V capacitors on the clamped bus (D-016 F3: 35 V / 50 V / 100 V parts); Q302 at 40 V (D-017: 60 V part); "
  "R303 pulling a dead bus negative and the unproven SRC pin (D-017, now in `battery_input_stage.md` with bench tests B1, B2); missing inrush parts (now in `B03_hub.yaml`); "
  "thermal.md housekeeping (done in that file).\n")

P("## 8. NOT FOUND\n")
nf = [
    "Battery A (PR-CU-R567) short-circuit current, internal resistance, the real threshold, tolerance and delay of its 7 A protection, the trip time of its 7 A polyswitch, "
    "and the tolerance and delay of its 8 V cut-off (sections 1.1 to 1.3, 5). No datasheet for the pack is in this repo: every pack figure is D-018's record of the vendor page.",
    "Ampacity of the pack's 18 AWG leads; a derating of the Mini-Fit HCS current rating for 70 C air.",
    "Resistance of the pack leads as built (the figure here is computed from copper resistivity and the AWG diameter).",
    "Reversed-pack items (diode forward voltages at microamps, LM74502 behaviour with VS negative): see the NOT FOUND list of `battery_input_stage.md` section 8.",
    "A value for RG in the LM74502 inrush circuit; turn-on time of the non-H LM74502.",
    "Surge-voltage and reverse-voltage ratings of the 35SVPF39M (bulk_caps.md).",
    "Littelfuse pulse-cycle derating for blade fuses; the 0891 time-current chart between the table rows (p.1 graph not read).",
    "Thermal resistance of the CSS2H shunt.",
    "Contact resistance of the Mini-Fit HCS terminal (the standard Mini-Fit figure was used); board copper resistance (no layout).",
    "A derating of the Mini-Fit HCS table for a housing in which only some circuits carry current (the table is for all circuits powered).",
    "The surge level the battery bus must survive (also open in tvs_bat_smdj16a.md): 20 A and 50 A here are ASSUMED.",
    "Temperature coefficient of the Brightking TVS (0.1 %/C ASSUMED from Littelfuse).",
]
for n in nf:
    P(f"- {n}")

out[CHANGES_AT:CHANGES_AT] = [
    "## Changes in this revision (2026-11-29, D-018: battery A = PR-CU-R567, 84 Wh)\n",
    f"1. **Pack figures:** {I_PROT:.0f} A protection / {I_POLY:.0f} A polyswitch (was {OLD['i']} A discharge, {OLD['prot']:.0f} A protection), charge {I_CHG_STD} / {I_CHG_MAX} A (was 4.5 / 5.625 A), "
    f"cut-off {V_CUTOFF:.0f} V (was {OLD['cut']} V), leads 2 x {LEAD_LEN * 1e3:.0f} mm of {LEAD_AWG} AWG (was 20 AWG), no NTC lead. Dock packs {I_BPACK:.0f} A (was {OLD['i']} A).",
    f"2. **Leads: {R_LEADS_20 * 1e3:.1f} mohm at 20 C, {R_LEADS_HOT * 1e3:.1f} mohm at {T_AIR:.0f} C** (computed from copper resistivity, flagged; was 20.3 / 24.3 mohm).",
    f"3. **J301 connector: {CONN_A} A** (HCS spec p.9, wire-to-board, 18 AWG row, dual-row 4-circuit column, re-read), so {I_PACK:.0f} A is {I_PACK / CONN_A * 100:.0f} % "
    f"(was {OLD['i'] / OLD['conn'] * 100:.0f} % of {OLD['conn']:.0f} A): inside the 80 % rule.",
    f"4. **Fuse verdict: 10 A, at {I_PACK / (10 * rerate(T_AIR)) * 100:.0f} % ({T_AIR:.0f} C) / {I_PACK / (10 * rerate(T_BOARD)) * 100:.0f} % ({T_BOARD:.0f} C) of its re-rated current** "
    f"(was {OLD['i'] / (10 * rerate(T_AIR)) * 100:.0f} / {OLD['i'] / (10 * rerate(T_BOARD)) * 100:.0f} %). The {OLD['prot']:.0f} A nuisance-opening band of the previous pack is gone on the vendor figures.",
    f"5. **Pack-to-bus drop at {I_PACK:.0f} A: {lo * I_PACK * 1e3:.0f} to {hi * I_PACK * 1e3:.0f} mV** ({lo * 1e3:.1f} to {hi * 1e3:.1f} mohm; was {OLD['lo']} to {OLD['hi']} mohm, 227 to 432 mV at {OLD['i']} A).",
    f"6. **Lowest board input at full current with the pack at its cut-off: {v_lo:.2f} to {v_hi:.2f} V** (was 8.77 to 8.97 V). Followed through every block in `low_voltage.md` (new).",
    "7. NTC text rewritten: the pack has no NTC lead; the taped-on NTC has its own 2-wire lead, so the reversed-plug and ground-shift points of the previous issue no longer apply (sections 4, 5; concern 3).",
    f"8. Section 3 (shunt) cases recomputed for {I_BPACK:.0f} A ports and a {I_PROT:.0f} A pack. Sections 2 and 6 are unchanged.\n",
    "## Changes in the previous revision (2026-11-29, after D-016 F3, D-017, F-36 to F-40)\n",
    f"1. **Charger output capacitors are the parts now in `B01_charger.yaml`:** four 35SVPF39M (35 V) and four CL31B106KBHNNNE (50 V), with 100 V 100 nF parts; no 25 V part is left. "
    f"Section 2 redone: the lowest-rated capacitors are at {TVS_VC / 35 * 100:.0f} % (25 C) / {v_hot / 35 * 100:.0f} % (hot) of rating at the TVS clamp, where the 25 V parts were at "
    f"{TVS_VC / 25 * 100:.0f} / {v_hot / 25 * 100:.0f} %.",
    f"2. **Bus capacitance for inrush: {C_BUS * 1e6:.0f} uF** (was {C_BUS_OLD * 1e6:.0f} uF); VLOAD {C_VLOAD * 1e6:.1f} uF (was {C_VLOAD_OLD * 1e6:.1f} uF: five buck input capacitors since F-36). "
    f"Section 6 shows the fitted C303 / C603 against these: {f3[1]:.2f} A typ on U301, {f6[1]:.2f} A typ on U601.",
    f"2a. **C603 is {C603_FIT * 1e9:.1f} nF (F-40; was {C603_OLD * 1e9:.1f} nF).** U601 inrush line in section 6 updated: {f6[0]:.2f} / {f6[1]:.2f} / {f6[2]:.2f} A (was {IG[0] * C_VLOAD / C603_OLD:.2f} / {IG[1] * C_VLOAD / C603_OLD:.2f} / {IG[2] * C_VLOAD / C603_OLD:.2f} A), "
    f"ramp {fit['U601'][1] * 1e3:.2f} ms; charge-pump capacitor check redone with {C603_FIT * 1e9:.1f} nF; concern 5 reworded.",
    f"3. **Section 4 (reversed pack) replaced by a pointer to `battery_input_stage.md`** (D-017). The 22 k bypass, the Schottky-clamp study and the R303 table are gone with the circuit they described.",
    f"4. **Q302 is BSC014N06NS (60 V):** pair resistance {(FET_RON_TYP + Q2_RON_TYP) * 1e3:.2f} mohm typ at 25 C to {(FET_RON_125 + Q2_RON_125) * 1e3:.2f} mohm at 125 C in section 5 "
    f"(was {2 * FET_RON_TYP * 1e3:.2f} to {2 * FET_RON_125 * 1e3:.2f}); path total {lo * 1e3:.1f} to {hi * 1e3:.1f} mohm, {lo * I_PACK * 1e3:.0f} to {hi * I_PACK * 1e3:.0f} mV at {I_PACK} A.",
    "5. J301 became the 4-circuit header (rating then 8 A at 20 AWG; superseded by item 3 of the list above).",
    "6. Concerns renumbered: four closed (see the line under the list), two new (inrush capacitors against the new capacitance; 50 V ceramics listed as not changed).\n",
]
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("wrote", pathlib.Path(__file__).with_suffix(".md"))
