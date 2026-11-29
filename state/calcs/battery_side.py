#!/usr/bin/env python3
"""B3 / B5 battery side: main fuse F301, battery TVS D301, bank shunt R501, reversed-battery walk, drop to VBAT_SYS.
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


# ---------------------------------------------------------------- GIVEN (task brief; CAD_SYNC exchange 7; SPEC 1.1)
VB_MIN, VB_NOM, VB_MAX = 9.2, 12.8, 14.6
# Battery A = BatterySpace CU-JAS351 since 29 Nov (state/DECISIONS.md D-015; vendor-page figures, not measured)
I_PACK = 7.3                 # maximum discharge
I_POLY = 7.0                 # pack polyswitch
I_PROT = 12.0                # pack protection board limit
I_BPACK = 7.3                # each B pack (same pack type), SPEC 1.1
I_CHG_STD, I_CHG_MAX = 4.5, 5.625
V_CUTOFF = 9.2               # pack over-discharge cut-off
LEAD_AWG, LEAD_LEN = 20, 0.305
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
# J301 Mini-Fit Jr 39-30-1020 with HCS terminals: wire-to-board, dual row 2 circuit, 20 AWG = 9 A, 30 C rise, all circuits powered
# (molex_ps-45750-001-001_minifit_plus_hcs.txt p.9, checked in the text table); contact 10 mohm initial (molex_ps-5556-001-001_minifit.txt p.10)
CONN_A, R_CONTACT = 9.0, 10e-3
# SQJA36EP (sqja36ep.md, p.1, p.2)
FET_RON, FET_RON_125, FET_VDS, FET_VSD_15A = 1.24e-3, 1.90e-3, 40.0, 1.1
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
# R303 bypass (B03_hub.yaml)
R303, R303_P = 22e3, 0.125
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
# bus capacitance that is charged when U301 first closes (B01_charger.yaml C122..C128; bulk_caps.md)
C_BUS = 2 * 100e-6 * 1.2 + 4 * 22e-6 * 1.1
# VLOAD capacitance behind U601 with the Starlink switch and spare outputs off: C1007..C1009 3 x 10 uF, C1010 0.1 uF (B10_pi.yaml),
# C1201 0.1 uF (B12_starlink.yaml), C1301 + C1311 1 uF each (B13_spares.yaml), all +10 %
C_VLOAD = (3 * 10e-6 + 0.1e-6 + 0.1e-6 + 2 * 1e-6) * 1.1
# LM74502 more (lm74502.md s.5, p.5): POR rising max, EN/UVLO sink max, charge pump source current min / typ / max
VS_POR_R, EN_SINK_MAX, ICP = 3.9, 5e-6, (162e-6, 300e-6, 600e-6)
FET_CRSS = (138e-12, 175e-12)   # sqja36ep.md s.5 (p.2), at 25 V
FET_CISS_MAX = 6636e-12
SOA_146 = {1e-3: 30.0, 10e-3: 15.0}   # sqja36ep.md SOA at VDS 14.6 V, TC 25 C [curve, +/-40 %]
# clamp candidate PMEG10010ELR (pmeg10010elr.md; forward curve Fig. 4 p.6 read on a rendered page, typical values, +/-0.03 V)
PMEG_VF = {-40: (0.417, 0.465), 25: (0.288, 0.348), 85: (0.163, 0.235)}   # V at 0.1 mA, 1 mA [curve]
PMEG_IR = {25: 4e-9, 60: 0.1e-6, 85: 1e-6}   # typ at 10 to 15 V: 25 C table p.5; 85 C Fig. 5 [curve]; 60 C interpolated in pmeg10010elr.md
PMEG_IR_MAXF = 7.0             # ASSUMED max/typ ratio (the ratio at 125 C, 100 V, pmeg10010elr.md s.5); no maximum is given at 60 or 85 C

P("# Battery side: fuse F301, TVS D301, bank shunt R501, reversed pack, drop to VBAT_SYS (B3, B5)\n")
P("Generated by `state/calcs/battery_side.py`. Constants come from the files named in the script comments and in each section. "
  "GIVEN = from the task brief / CAD_SYNC exchange 7. ASSUMED = not from a datasheet. [curve] = read by eye from a rendered graph. "
  "Everything is a PROPOSAL for Gate 1. Requirements: PRT-003, PRT-008, PRT-009, PRT-015, PWR-024, SNS-005, INT-005, CON-014.\n")
P("**Design input (D-015, 29 Nov): battery A is the BatterySpace CU-JAS351, 57.6 Wh** (vendor-page figures, not measured): leads 20 AWG, 305 mm; "
  f"maximum discharge {I_PACK} A, polyswitch {I_POLY:.0f} A, protection limit {I_PROT:.0f} A; charge {I_CHG_STD} A standard, {I_CHG_MAX} A maximum; cut-off {V_CUTOFF} V. "
  f"J301 is a 2-circuit Mini-Fit Jr with HCS terminals, {CONN_A:.0f} A at 20 AWG (HCS spec p.9). This file replaces the CU-K157 version of the same day.\n")
P("```")
P(" pack + (red)  --J301.2-- BATA_P --[F301]-- BATA_F --+--D Q301 S--+--S Q302 D--+-- BAT_BANK --[R501 1 mohm]-- VBAT_SYS --> charger out, U601, D701")
P(" pack - (black)--J301.1-- GND                       |        SRC |            |      |")
P(" NTC (white)   --J101 (B1)                    U301 VS, EN        U301 SRC     |     D301 SMDJ16A to GND, INA228 IN+/VBUS, both port shunts")
P("                                                     +------[R303 22k]---------+")
P("```\n")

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
        rows.append([f"{a} A", f"{t:.0f} C", f"{rerate(t) * 100:.1f} % [curve]", f"{cap:.2f} A", f"{I_PACK / cap * 100:.0f} %", f"{I_POLY / cap * 100:.0f} %",
                     f"{I_PROT / cap * 100:.0f} %: {band(I_PROT / cap)}"])
table(["Fuse", "Air at the fuse", "Re-rating", "Re-rated current", f"{I_PACK} A max discharge", f"{I_POLY:.0f} A polyswitch", f"{I_PROT:.0f} A pack protection limit"], rows)
x70, x85 = I_PACK / (10 * rerate(T_AIR)), I_PACK / (10 * rerate(T_BOARD))
P(f"- **10 A at the pack's {I_PACK} A maximum discharge: {x70 * 100:.0f} % at {T_AIR:.0f} C, {x85 * 100:.1f} % at {T_BOARD:.0f} C.** Inside the 80 % rule at 70 C air; "
  f"exactly on it if the fuse itself sits in 85 C air. At the {I_POLY:.0f} A polyswitch level {I_POLY / (10 * rerate(T_BOARD)) * 100:.0f} %.")
P(f"- **The pack's protection board now allows {I_PROT:.0f} A** (the CU-K157 stopped at 7 A). Between {I_PACK} and {I_PROT:.0f} A only the pack's {I_POLY:.0f} A polyswitch "
  f"stands between an overload and the fuse, and its trip time is NOT FOUND. {I_PROT:.0f} A is {I_PROT / (10 * rerate(T_AIR)) * 100:.0f} to "
  f"{I_PROT / (10 * rerate(T_BOARD)) * 100:.0f} % of a hot 10 A fuse: in the band where the fuse may open (110 % holds for 100 h minimum, 135 % opens in 0.75 to 120 s). "
  "So a sustained overload from battery A alone can cost a fuse (a site visit) where the polyswitch would have reset by itself. "
  f"A 15 A fuse holds {I_PROT:.0f} A ({I_PROT / (15 * rerate(T_BOARD)) * 100:.0f} % hot).")
P(f"- Connector: {I_PACK} A is {I_PACK / CONN_A * 100:.0f} % of the {CONN_A:.0f} A rating (20 AWG, 2-circuit, HCS spec p.9), {I_POLY / CONN_A * 100:.0f} % at the polyswitch level: "
  "one point over the 80 % rule at the maximum, as D-015 already notes. That rating is for a 30 C rise from room temperature; no derating for 70 C air is given.")
P(f"- The fuse sheet gives no continuous-derating rule beyond the curve; its 110 % row means a 10 A fuse must hold 11 A cold, {11 * rerate(T_AIR):.1f} A at {T_AIR:.0f} C [calc].")
P(f"- Charge direction: {I_CHG_MAX} A maximum is {I_CHG_MAX / (10 * rerate(T_AIR)) * 100:.0f} % of the 10 A fuse at {T_AIR:.0f} C; the standard {I_CHG_STD} A is "
  f"{I_CHG_STD / (10 * rerate(T_AIR)) * 100:.0f} %. The charger's hardware ceiling of {CHG_CEIL:.0f} A (SPEC 1.5) into battery A alone would be "
  f"{CHG_CEIL / (10 * rerate(T_AIR)) * 100:.0f} % of the fuse and {CHG_CEIL / I_CHG_MAX * 100:.0f} % of the pack's maximum charge current: firmware must scale the charge "
  "current with the number of packs (SPEC 1.5 already says about 2 A per pack).\n")

P("What each rating does for a fault on the pack lead or connector fed from the BUS side (ports and charger pushing current back toward a shorted lead; "
  f"the pack's own polyswitch is not in that loop). Connector {CONN_A:.0f} A; ampacity of the pack's 20 AWG lead NOT FOUND.\n")
src = [("one port at 7.3 A", I_BPACK), ("one port at its trip maximum", PORT_TRIP[1]), ("one port at trip max + charger ceiling", PORT_TRIP[1] + CHG_CEIL),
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
  f"({i_18 / CONN_A * 100:.0f} % of the connector rating) through a 20 AWG lead indefinitely. A 10 A fuse closes that band at 13.5 A.")
P("- **Proposal stays 10 A (0891010)**, because it is the only rating that protects the 20 AWG lead and the 9 A connector, together with a firmware limit that keeps "
  f"battery A's own current at or under {I_PACK} A (section 1.2). The price is the nuisance-opening band above about {11 * rerate(T_BOARD):.0f} A. "
  "SPEC B3 and PRT-003 say 15 A, so this stays Adi's decision (D-012 item 2, D-015 item 4). The 15 A part (0891015) fits the same holder; "
  "the 0891 series has no rating between 10 and 15 A (`fuses_lowprofile.md` section 2).\n")

P("### 1.2 I2t and overloads against legitimate events\n")
P(f"All events are taken as drawn from battery A ALONE (no B pack attached), the worst case for F301. The pack protection ({I_PROT:.0f} A) and polyswitch ({I_POLY:.0f} A) "
  "would act on several of these; their trip times are NOT FOUND, so they are ignored here.\n")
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
r_in = R_LEADS_20 + FUSE[10]["r"] + 2 * FET_RON
q_c = C_BUS * VB_MAX ** 2 / (2 * r_in)
rows.append([f"Bus capacitors charged at first turn-on, upper bound C x V^2 / (2 R): {C_BUS * 1e6:.0f} uF, {r_in * 1e3:.1f} mohm loop, pack resistance taken as zero",
             f"<= {VB_MAX / r_in:.0f} A peak", "tens of us", f"{q_c:.2f} A2s", f"{q_c / FUSE[10]['i2t'] * 100:.1f} %", f"{q_c / FUSE[15]['i2t'] * 100:.1f} %", "n/a", "n/a"])
table(["Event", "Current", "Duration", "I2t", "Of 10 A fuse I2t (102 A2s typ)", "Of 15 A fuse I2t (198 A2s typ)", f"x 10 A re-rated at {T_BOARD:.0f} C", "x 15 A re-rated"], rows)
P("- **Millisecond events are no threat to either rating:** the worst Starlink breaker let-through is "
  f"{ev[1][1] ** 2 * ev[1][2]:.2f} A2s, {ev[1][1] ** 2 * ev[1][2] / FUSE[10]['i2t'] * 100:.1f} % of the 10 A fuse's typical melting I2t. "
  "This closes the open point in boost_lm5123.md section 12 (\"the fuse does not blow first is unproven\"), with the caveat that 102 A2s is a TYPICAL value "
  "and Littelfuse's pulse-cycle derating chart is not in the repo (NOT FOUND); a factor of 50 or more is in hand.")
P(f"- **The base load is now the first problem for a 10 A fuse.** {i5:.1f} A from battery A alone is {i5 / I_PACK * 100:.0f} % of the pack's maximum discharge but inside its "
  f"{I_PROT:.0f} A protection limit, so the pack will try to deliver it until its polyswitch acts. It is {i5 / (10 * rerate(T_AIR)) * 100:.0f} to "
  f"{i5 / (10 * rerate(T_BOARD)) * 100:.0f} % of the hot fuse: in the may-open band. R-009 already says firmware must not run Starlink and a busy Pi from A alone; "
  "with this pack that rule also protects the fuse, and it must hold with the MCU in any state the force-on jumper allows.")
x3 = i3 / (10 * rerate(T_BOARD))
P(f"- **202 ms spare-output overload:** {i3:.1f} A is {x3 * 100:.0f} % of the fuse re-rated at {T_BOARD:.0f} C ({i3 / 10 * 100:.0f} % cold). The sheet's 200 % row opens in "
  f"0.15 s minimum; so with both spare outputs in limit for 202 ms on top of the base load, a hot 10 A fuse is at the edge of its earliest opening time. "
  f"{i3:.1f} A is also over the pack's {I_PROT:.0f} A protection limit. With one spare in limit ({i4:.1f} A, {i4 / (10 * rerate(T_BOARD)) * 100:.0f} %) the earliest opening lies "
  "between 0.15 and 0.75 s. Not provable either way from the table; the time-current chart on p.1 of the sheet was not read. A 15 A fuse does not open on either "
  f"({i3 / (15 * rerate(T_BOARD)) * 100:.0f} %).")
P(f"- Capacitor inrush: at most {q_c:.2f} A2s even with a zero-ohm pack. No fuse issue. The peak current is dealt with in section 6.\n")

P("### 1.3 Interrupting rating against the pack's short-circuit current\n")
P("**Pack short-circuit current and internal resistance: NOT FOUND** (D-015 gives only the 12 A protection limit and the 7 A polyswitch). "
  f"Bound from what is known: the two {LEAD_AWG} AWG leads, {LEAD_LEN * 1e3:.0f} mm each, are {R_LEADS_20 * 1e3:.1f} mohm at 20 C "
  f"(PHYSICAL CONSTANT: IACS copper, AWG diameter {d_awg * 1e3:.3f} mm, {R_PER_M * 1e3:.1f} mohm/m; solid-wire figure, stranding and crimps add to it).\n")
rows = []
for name, rf, ir in (("LP MINI 0891010 (10 A)", FUSE[10]["r"], FUSE_IR), ("LP MINI 0891015 (15 A)", FUSE[15]["r"], FUSE_IR),
                     ("MINI 0297010 (10 A), connectors.md 10.1", 7.42e-3, 1000.0), ("NANO2 453 10 A in OMNI-BLOK", NANO["r"], NANO["ir32"])):
    r0 = R_LEADS_20 + rf
    isc = VB_MAX / r0
    need = max(0.0, VB_MAX / ir - r0)
    rows.append([name, f"{ir:.0f} A", f"{r0 * 1e3:.1f} mohm", f"{isc:.0f} A", "yes" if isc <= ir else "NO",
                 "none" if need == 0 else f"{need * 1e3:.1f} mohm"])
table(["Fuse", "Interrupting rating (DC, >= 32 V)", "Leads + fuse", "Short at the fuse outlet with a ZERO-ohm pack", "Within rating", "Pack + contact resistance needed to be within rating"], rows)
P("- With the longer, thinner leads every blade fuse (10 A and 15 A) is inside its 1000 A rating on lead and fuse resistance alone, whatever the pack is.")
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
    ("U301 LM74502 (reverse block)", "VS (5), EN/UVLO (1) on BATA_F", 65.0, "abs max", "lm74502.md s.3 (p.4)"),
    ("Q301, Q302 SQJA36EP", "drain to source", FET_VDS, "abs max VDS", "sqja36ep.md s.3 (p.1)"),
    ("U501 INA228", "IN+ (10), IN- (9), VBUS (8)", 85.0, "abs max", "ina228.md s.3 (p.3)"),
    ("U401, U431 LM74502 (ports)", "VS on the port shunt node", 65.0, "abs max", "lm74502.md s.3 (p.4)"),
    ("U402, U432 INA186A2", "IN+, IN-", 42.0, "abs max", "ina186.md s.3 (p.4)"),
    ("Q401.., port FETs", "drain to source", 60.0, "abs max VDS of the PROPOSED 60 V class (part TBD)", "B04_ports.yaml; port_switch.md concern 1"),
    ("U101 BQ25756", "SRP (14), SRN (13) through 10 ohm; FB through 249 k", 85.0, "abs max", "bq25756.md s.3 (p.6)"),
    ("Q103, Q104 BSC070N10LS5 (charger output side)", "drain to source", 100.0, "abs max VDS", "B01_charger.yaml; bsc070n10ls5.md"),
    ("C127, C128 25SVPF100M polymer (CHG_OUT / VBAT_SYS)", "rated voltage", 25.0, "RATED voltage; surge rating NOT FOUND", "bulk_caps.md B1, NOT FOUND list"),
    ("C122..C125 GRM32ER71E226KE15L (CHG_OUT, 5 mohm from VBAT_SYS)", "rated voltage", 25.0, "RATED voltage", "bulk_caps.md B2"),
    ("D701 PMEG10010ELR (anode on VBAT_SYS)", "forward; reverse rating", 100.0, "reverse voltage (value from B07_always_on.yaml; no datasheet file)", "B07_always_on.yaml"),
    ("U701 LM5163 (behind D701)", "VIN (2), EN", 100.0, "abs max", "lm5163.md s.3 (p.4)"),
    ("U601 LM74502 (load disconnect)", "VS (5) on VBAT_SYS", 65.0, "abs max", "lm74502.md s.3 (p.4)"),
    ("Q601, Q602, Q1201 SQJA36EP", "drain to source", FET_VDS, "abs max VDS", "sqja36ep.md s.3 (p.1)"),
    ("U1001 TPS56837 (Pi buck, on VLOAD)", "VIN (8)", 32.0, "abs max; recommended max 28 V", "tps56837.md s.3, s.4 (p.4)"),
    ("C1007..C1010 (buck input)", "rated voltage", 50.0, "RATED voltage", "B10_pi.yaml"),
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
i25, i25h = i_at(25.0), i_at(25.0, k_hot)
P(f"- **The 25 V capacitors are the lowest-rated parts on the bus.** C128 (VBAT_SYS), C127 and C122..C125 (CHG_OUT, 5 mohm away) are rated 25 V; "
  f"the clamp exceeds 25 V above {i25:.0f} A at 25 C and above {i25h:.0f} A at {T_BOARD:.0f} C, reaching {TVS_VC} to {vc(TVS_IPP, k_hot):.1f} V at IPP "
  f"({TVS_VC / 25 * 100:.0f} to {vc(TVS_IPP, k_hot) / 25 * 100:.0f} % of rating). The polymer part's surge-voltage rating is NOT FOUND (bulk_caps.md). "
  f"Steady state is fine: {VB_MAX} V is {VB_MAX / 25 * 100:.0f} % of 25 V. Below the ASSUMED 50 A the clamp stays at or under {vc(50, k_hot):.1f} V. "
  "Either accept on that basis (decision), or use 35 V parts here as B12 already does for the same reason (B12_starlink.yaml C1213 note).")
P(f"- Stand-off: {TVS_VRWM} V against 1.1 x {VB_MAX} = {1.1 * VB_MAX:.2f} V: short by {1.1 * VB_MAX - TVS_VRWM:.2f} V (already logged, tvs_bat_smdj16a.md concern 1).")
P("- D301 is the unidirectional part and must stay unidirectional: with a reversed pack its forward junction is what bounds the bus if the clamp of section 4.2 is not fitted.\n")

# ================================================================ 3. shunt
P("## 3. Bank shunt R501 (Bourns CSS2H-2512R-1L00F, 1 mohm 1 %, LCSC C4175647; `state/datasheets/css2h-2512r-1l00f.md`)\n")
P(f"1.0 mohm, power rating {RSH_P70:.0f} W at 70 C TERMINAL temperature (p.1), derating in a straight line to zero at {RSH_TMAX:.0f} C (p.3 [curve]), "
  f"TCR +/-{RSH_TCR * 1e6:.0f} ppm/C including the copper terminals, inductance under 2 nH, body height 0.78 mm max (p.2). JLC lookup 2026-11-29: stock 2,296.\n")
derate = lambda t: max(0.0, min(1.0, (RSH_TMAX - t) / (RSH_TMAX - 70.0)))
i_bank = I_PACK + 2 * I_BPACK
i_trip = I_PROT + 2 * PORT_TRIP[1]
cases = [("battery A at its maximum discharge", I_PACK), ("battery A at its protection limit", I_PROT), ("two ports at 7.3 A", 2 * I_BPACK),
         ("net class of BAT_BANK / VBAT_SYS (_shared.yaml)", 15.0),
         ("A + two ports, all at 7.3 A: worst continuous the packs allow", i_bank),
         ("A at its 12 A protection limit + two ports at the port trip maximum (fault level, not continuous)", i_trip)]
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

# ================================================================ 4. reversed battery
P("## 4. Reversed pack on J301 (pack + on the GND pin, pack - on the fuse pin: BATA_F = -14.6 V)\n")
P("### 4.1 Walk from the connector inward\n")
P("Two bus conditions: (a) nothing else powers the bus (no B pack, no sun); (b) the bank is live at +14.6 V from a B pack or the charger. "
  "J301 is keyed, so this needs a mis-crimped harness.\n")
i_a = VB_MAX / R303
i_b = 2 * VB_MAX / R303
rows = [
    ["J301, pack leads, F301", "carry only the leakage below", f"{(IREV[1] + i_a) * 1e3:.2f} mA (a) to {(IREV[1] + i_b) * 1e3:.2f} mA (b)", "fuse never opens; pack drains at about 1 mA", "ok"],
    ["C302 (VS to GND), C301 (VCAP to VS)", "ceramic, 50 V", f"-{VB_MAX} V across C302", "non-polar", "ok"],
    ["U301 VS (pin 5)", f"abs max {VS_ABS[0]:.0f} V", f"-{VB_MAX} V; leakage {IREV[0] * 1e6:.0f} uA typ / {IREV[1] * 1e6:.0f} uA max", f"{VB_MAX / 65 * 100:.0f} % of -65 V", "ok"],
    ["U301 EN/UVLO (pin 1), tied to VS", "abs min = V(VS) when VS <= 0 (lm74502.md s.3)", f"-{VB_MAX} V = V(VS)", "exactly on the limit by construction (same node as VS)", "ok"],
    ["U301 OV (pin 7), tied to GND", "range V(VS) .. 65 V + V(VS) when VS <= 0", f"0 V against -{VB_MAX} .. +{65 - VB_MAX:.1f} V", "", "ok"],
    ["U301 GATE", "connected to SRC inside the IC while VS is below POR (lm74502.md s.6)", "VGS = 0", "both FETs off", "ok"],
    ["Q301 (drain on BATA_F)", "body diode: anode SRC, cathode BATA_F", "FORWARD biased: it pulls SRC down to BATA_F plus its drop at the leakage current",
     f"carries only Q302's leakage ({FET_IDSS_25 * 1e6:.0f} uA max 25 C, {FET_IDSS_125 * 1e6:.0f} uA max 125 C at 40 V)", "ok"],
    ["U301 SRC (pin 8)", "abs max V(VS) + 0.3 V when VS <= 0; minimum blank in the table", "about BATA_F + (Q301 body-diode drop at microamps)",
     "the drop at microamps is NOT FOUND (VSD is given only at 15 A: 1.1 V max). Cannot be shown under 0.3 V from the tables; this is TI's Figure 9-1 circuit unchanged", "NOT PROVEN"],
    ["Q302 (drain on BAT_BANK)", f"body diode REVERSE biased; VDS abs max {FET_VDS:.0f} V",
     f"(a) about {VB_MAX:.1f} V; (b) {2 * VB_MAX:.1f} V; (b) with the bus at the {TVS_VC} V clamp: {TVS_VC + VB_MAX:.1f} V",
     f"(b) {2 * VB_MAX / FET_VDS * 100:.0f} % of 40 V; at the clamp {(TVS_VC + VB_MAX) / FET_VDS * 100:.0f} % (avalanche rated {FET_IAS:.0f} A / {FET_EAS * 1e3:.0f} mJ)",
     "ok steady; OVER 40 V by 0.6 V only if a full-IPP surge coincides with a reversed pack"],
    ["R303 (22 k bypass)", f"{R303_P} W (B03_hub.yaml); voltage rating NOT FOUND (part not chosen)",
     f"(a) {i_a * 1e3:.2f} mA, {VB_MAX ** 2 / R303 * 1e3:.1f} mW; (b) {i_b * 1e3:.2f} mA, {(2 * VB_MAX) ** 2 / R303 * 1e3:.1f} mW at {2 * VB_MAX:.1f} V",
     f"{(2 * VB_MAX) ** 2 / R303 / R303_P * 100:.0f} % of 0.125 W", "ok"],
    ["D301 SMDJ16A (anode GND, cathode BAT_BANK)", "forward surge 300 A (8.3 ms); forward drop at 1 mA NOT FOUND",
     f"(a) FORWARD biased by R303: carries up to {i_a * 1e3:.2f} mA and holds BAT_BANK one junction drop below GND; (b) reverse, {VB_MAX} V, idle", "", "ok for the TVS"],
    ["Pack NTC lead on J101 (B01_charger.yaml: J101.1 = CHG_TS, U101 pin 8)", "BQ25756 TS abs max -0.3 to 6 V (bq25756.md s.3, p.6)",
     f"a 3-lead pack can only return its NTC to pack - inside the pack (D-015: not confirmed). If so, a reversed J301 puts -{VB_MAX} V behind the 10 k NTC on the TS node: up to "
     f"{VB_MAX / 10e3 * 1e3:.2f} mA pulling TS negative", "not on the battery bus, outside R303's path; belongs to B1", "NOT COVERED: new item (CONCERN 4)"],
]
table(["Element", "Rating / state", "What it sees", "Note", "Verdict"], rows)

P("**Condition (a) is the problem: R303 pulls the dead bus negative.** With nothing else holding BAT_BANK up, R303 sources up to "
  f"{i_a * 1e3:.2f} mA out of the bus into the reversed pack. The first path to ground that conducts is D301's forward junction (the charger's two FET body diodes "
  "in series and the IC protection diodes are in parallel with it). BAT_BANK and VBAT_SYS therefore sit at about minus one silicon junction drop. "
  "That number is not in any datasheet here (NOT FOUND); about -0.6 V is ASSUMED below as a typical junction drop at under 1 mA.\n")
neg = [
    ("U501 INA228", "IN+ (via 10 ohm), VBUS, IN- (via R501 + 10 ohm)", "-0.3 V", f"input current into any pin {INA_IPIN * 1e3:.0f} mA max", "ina228.md s.3 (p.3)"),
    ("U402, U432 INA186A2", "IN+ (BAT_BANK via 10 ohm), IN- (via the port shunt)", "GND - 0.3 V", "note 3: voltage may exceed the limit if the pin current is limited to 5 mA", "ina186.md s.3 (p.4)"),
    ("U101 BQ25756", "SRP, SRN (via 10 ohm), FB (via 249 k)", "-0.3 V", "no current-limited exception recorded", "bq25756.md s.3 (p.6)"),
    ("U601, U401, U431 LM74502", "VS; EN low", "-65 V", "", "lm74502.md s.3 (p.4)"),
    ("C127, C128 polymer", "reverse voltage", "NOT FOUND", "polarised part", "bulk_caps.md"),
    ("D701 PMEG10010ELR", "anode on the negative bus, cathode at the OR node", "100 V reverse (pmeg10010elr.md s.3, p.2)", "blocks; LM5163 not involved", "pmeg10010elr.md"),
    ("U1001 TPS56837, U1201, U1301/2 on VLOAD", "behind U601, which is off", "-0.3 V / -65 V (A pin) / -0.3 V", "VLOAD is not driven; U601's FETs block", "tps56837.md, lm74910-q1.md, tps1663.md"),
]
table(["Part", "Pins on the negative bus", "Negative abs max", "Relief", "Source"], [list(r) for r in neg])
P(f"- **Over the limit on paper as drawn: INA228 (3 pins), INA186 x2 (4 pins) and BQ25756 (SRP, SRN)** see about -0.6 V (ASSUMED) against -0.3 V, with the total current "
  f"limited to {i_a * 1e3:.2f} mA by R303. PRT-009 cannot be marked passing on these numbers.")
P(f"- Condition (b), bank live: the bus stays positive, nothing on it sees a negative voltage, R303 dissipates {(2 * VB_MAX) ** 2 / R303 * 1e3:.0f} mW and the B packs "
  f"discharge into the reversed pack at {i_b * 1e3:.2f} mA. Q302 holds {2 * VB_MAX:.1f} V ({2 * VB_MAX / FET_VDS * 100:.0f} % of 40 V: inside the 80 % rule). "
  "A 60 V FET here (the class already proposed for the ports) would also cover the clamp case.")
P("- U301 itself: every pin inside its table except SRC, which cannot be shown either way (row above).\n")


def vf(t, i):
    a, b = PMEG_VF[t]
    return a + (b - a) * math.log10(i / 1e-4)


P("### 4.2 Fix A: Schottky clamp, PMEG10010ELR, anode GND, cathode BAT_BANK (`state/datasheets/pmeg10010elr.md`)\n")
P("Forward voltage is TYPICAL, read from Fig. 4 (p.6) on a rendered page [curve, +/-0.03 V]: at 0.1 mA / 1 mA it is "
  + "; ".join(f"{PMEG_VF[t][0]:.2f} / {PMEG_VF[t][1]:.2f} V at {t} C" for t in (-40, 25, 85))
  + ". The table (p.5) starts at 0.1 A; there is NO maximum at these currents. Values between the two points are a straight line on the log axis [calc].\n")
rows = []
for t in (-40, 25, 85):
    v = vf(t, i_a)
    rows.append([f"{t} C", f"{i_a * 1e3:.2f} mA", f"-{v:.2f} V", "-0.30 V", "inside" if v <= 0.30 else f"OUTSIDE by {v - 0.30:.2f} V"])
t_x = 25 + (vf(25, i_a) - 0.30) / (vf(25, i_a) - vf(85, i_a)) * 60
table(["Junction temperature", "Clamp current (R303 = 22 k)", "BAT_BANK with the clamp (typ)", "Limit of the INA228, INA186, BQ25756 pins", "Verdict"], rows)
P(f"- **The clamp brings the bus from about -0.6 V (ASSUMED, TVS junction) to -{vf(25, i_a):.2f} V at 25 C and -{vf(-40, i_a):.2f} V at -40 C: better, but still outside -0.3 V "
  f"below about {t_x:.0f} C** (straight line between the 25 C and 85 C curves [calc]). It is inside only when hot (-{vf(85, i_a):.2f} V at 85 C). "
  "This is a 100 V low-leakage Schottky; its barrier is what keeps the leakage low and the forward drop high.")
P("- What it does achieve: all of R303's current goes through one defined part at 0.34 to 0.46 V, a level at which silicon protection junctions pass "
  "next to nothing, so the 5 mA pin-current basis of the INA228 and INA186 is met with a very large margin. That is an engineering argument, not a datasheet pass.")
P("- Other duties of the part in this position: reverse voltage 14.6 V steady, 26.0 to 27.6 V at the TVS clamp, against 100 V (p.2); it sits in parallel with D301 and "
  "takes no part in a positive surge.\n")
P("Leakage added to the idle budget (the clamp is reverse biased by the bus all the time). `state/calcs/idle_budget.md` totals at the battery: 226 to 582 uA typical, "
  "465 to 1114 uA with every maximum taken at once.\n")
rows = []
for t in (25, 60, 85):
    ir = PMEG_IR[t]
    rows.append([f"{t} C", f"{ir * 1e6:.3f} uA" + (" (table, p.5)" if t == 25 else " [curve]" if t == 85 else " (interpolated in pmeg10010elr.md)"),
                 f"{ir * PMEG_IR_MAXF * 1e6:.2f} uA", f"{ir / 226e-6 * 100:.2f} %", f"{ir * PMEG_IR_MAXF / 1114e-6 * 100:.2f} % of 1114 uA; {ir * PMEG_IR_MAXF / 1000e-6 * 100:.2f} % of the 1 mA line"])
table(["Temperature", "Typical leakage at 10 to 15 V", f"x {PMEG_IR_MAXF:.0f} (ASSUMED maximum; none is given)", "Typical, as a share of the lowest idle total (226 uA)", "ASSUMED maximum, as a share of the worst case"], rows)
P("- At most about 1 uA typical (7 uA ASSUMED maximum) at 85 C, 0.1 uA at 60 C: it does not move any line of the idle budget. To be added to `idle_budget.py` "
  "under \"straight from the battery\" as \"reverse-battery clamp Schottky, 0.1 / 7 uA\" if the part is adopted (not edited here).\n")

P("### 4.3 Fix B: raising R303\n")
P("What R303 has to do (B03_hub.yaml): with the pack's protection open and the bus held up by the charger or a B pack, feed BATA_F so that U301 starts. "
  f"From `state/datasheets/lm74502.md` s.5 (p.5): VS must reach the POR rising threshold, {VS_POR_R} V maximum; in operation VS draws {IQ_ON[1] * 1e6:.0f} uA maximum and the "
  f"EN/UVLO pin (tied to VS) sinks {EN_SINK_MAX * 1e6:.0f} uA maximum. While the charge pump is filling C301 it delivers {ICP[0] * 1e6:.0f} / {ICP[1] * 1e6:.0f} / {ICP[2] * 1e6:.0f} uA "
  "(min / typ / max at VCAP - VS = 7 V); what the pump takes from VS to do that is NOT FOUND and is ASSUMED here to be at least its output current. "
  "The pack is assumed truly open (if its protection passes charge current, the pack itself holds BATA_F up and R303 hardly matters).\n")
i_run = IQ_ON[1] + EN_SINK_MAX
rows = []
for r in (10e3, 22e3, 33e3, 47e3, 75e3, 100e3):
    ic = VB_MAX / r
    vs_run = [vb - r * i_run for vb in (VB_MIN, VB_NOM)]
    vs_pump = [VB_MIN - r * (i_run + k) for k in (ICP[0], ICP[1])]
    ok = lambda v: f"{v:.1f} V" + ("" if v >= VS_POR_R else " FAILS")
    rows.append([f"{r / 1e3:.0f} k", f"{ic * 1e3:.2f} mA", f"-{vf(-40, ic):.2f} / -{vf(25, ic):.2f} / -{vf(85, ic):.2f} V",
                 ok(vs_run[0]), ok(vs_run[1]), ok(vs_pump[0]), ok(vs_pump[1]) if vs_pump[1] > 0 else "below 0 V FAILS"])
table(["R303", "Reversed-pack current", "Clamp voltage with the PMEG10010ELR at -40 / 25 / 85 C (typ)", f"VS running, bus {VB_MIN} V (needs >= {VS_POR_R} V)",
       f"VS running, bus {VB_NOM} V", f"VS while the pump charges, pump at its minimum current, bus {VB_MIN} V (ASSUMED)", "Same, pump at its typical current"], rows)
r_run = (VB_MIN - VS_POR_R) / i_run
r_pump = (VB_MIN - VS_POR_R) / (i_run + ICP[2])
P(f"- **Raising R303 buys almost nothing on the clamp voltage:** the Schottky line is only about 60 to 70 mV per decade of current [curve], so 22 k to 75 k moves the 25 C figure "
  f"from -{vf(25, VB_MAX / 22e3):.2f} to -{vf(25, VB_MAX / 75e3):.2f} V and the -40 C figure from -{vf(-40, VB_MAX / 22e3):.2f} to -{vf(-40, VB_MAX / 75e3):.2f} V. "
  "Without the Schottky the clamp is the TVS junction, whose curve is NOT FOUND; the same slope argument applies.")
P(f"- **It works against the restart.** In steady running the largest value that still holds VS at {VS_POR_R} V on a {VB_MIN} V bus is {r_run / 1e3:.0f} k [calc: "
  f"({VB_MIN} - {VS_POR_R}) / {i_run * 1e6:.0f} uA]; with the pump's maximum current ASSUMED drawn from VS it is only {r_pump / 1e3:.1f} k. "
  "By the pump-charging column the present 22 k is itself marginal at a 9.2 V bus (passes at the pump's minimum current, fails at its typical). C302 (0.1 uF) and the "
  "POR hysteresis (0.44 to 0.67 V) may let it start in steps; that is what the bench test with a real cut-off pack, already demanded in B03_hub.yaml, has to show. "
  "If that test is marginal the cure is a SMALLER R303, which the clamp tolerates (10 k: 1.46 mA, about 20 mV more drop).\n")

P("### 4.4 Recommendation\n")
P("1. **Do not raise R303.** Keep 22 k until the cut-off-pack bench test; be ready to lower it.")
P(f"2. **Fit the PMEG10010ELR clamp** (already on the BOM as D701 / D702, JLC stock 29,525 per pmeg10010elr.md). It takes the bus from about -0.6 V to -{vf(25, i_a):.2f} V typical "
  f"at 25 C, costs at most about 7 uA hot, and puts the whole {i_a * 1e3:.2f} mA in a part rated for it. Mind the pinout: pin 1 is the CATHODE (pmeg10010elr.md s.2).")
P(f"3. **Say plainly that this is not a paper pass:** below about {t_x:.0f} C the typical clamp voltage is still beyond -0.3 V (up to -{vf(-40, i_a):.2f} V at -40 C), and the "
  "curve has no maximum. PRT-009 then needs either a logged exception (\"-0.46 V worst typical at under 1 mA total, all of it in the clamp\") plus a bench record of "
  "BAT_BANK with a reversed pack at -20, 25 and 60 C, or a different circuit.")
P("4. Circuits that could pass on paper, NOT evaluated here (each needs a part read first): a lower-barrier Schottky as the clamp (forward drop under 0.3 V at 1 mA and "
  "-40 C; its hot leakage will be far higher and must go through the idle budget); or a series diode between BAT_BANK and R303 with the Schottky clamp on the "
  "R303 side of it, so the bus itself is no longer the clamped node (needs the low-current forward curves of both diodes and the restart margin re-checked with the extra drop).\n")

# ================================================================ 5. drop
P(f"## 5. Drop and loss from the pack to VBAT_SYS at {I_PACK} A\n")
r_fuse_hot = FUSE[10]["vdrop"] / 10.0
el = [
    (f"Pack leads, 2 x {LEAD_LEN * 1e3:.0f} mm {LEAD_AWG} AWG (off board; PHYSICAL CONSTANT)", R_LEADS_20, R_LEADS_HOT, "20 C / 70 C copper"),
    ("J301 contacts, + and - (Molex PS-5556 p.10: 10 mohm initial; HCS figure NOT FOUND)", 0.0, 2 * R_CONTACT, "0 / specification limit, two contacts"),
    ("F301 0891010 (cold typ 7.59 mohm; 97 mV at 10 A = 9.7 mohm at rated current)", FUSE[10]["r"], r_fuse_hot, "cold typ / at rated current"),
    ("Q301 + Q302 SQJA36EP (1.03 mohm typ 25 C; 1.90 mohm max 125 C, each)", 2 * 1.03e-3, 2 * FET_RON_125, "typ 25 C / max 125 C"),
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
P(f"- **The leads are now the largest term:** {R_LEADS_20 * 1e3:.1f} to {R_LEADS_HOT * 1e3:.1f} mohm for 2 x 305 mm of 20 AWG, against 8.5 mohm for the CU-K157's 18 AWG leads: "
  f"{R_LEADS_20 * I_PACK * 1e3:.0f} to {R_LEADS_HOT * I_PACK * 1e3:.0f} mV and {R_LEADS_20 * I_PACK ** 2:.1f} to {R_LEADS_HOT * I_PACK ** 2:.1f} W at {I_PACK} A, lost in the harness, inside the box.")
P(f"- **Effect on the {V_CUTOFF} V cut-off:** the pack cuts off on its own cell-side voltage. With {I_PACK} A flowing, VBAT_SYS is then {v_lo:.2f} to {v_hi:.2f} V, "
  f"{lo * I_PACK * 1e3:.0f} to {hi * I_PACK * 1e3:.0f} mV ({lo * I_PACK / V_CUTOFF * 100:.1f} to {hi * I_PACK / V_CUTOFF * 100:.1f} %) below the pack. "
  f"So the board's real minimum input at full current is about {v_lo:.1f} V, not 9.2 V. The boost and Pi-buck calcs use 9.2 V as their minimum; their input currents rise by the same "
  f"{hi * I_PACK / V_CUTOFF * 100:.0f} % at the bottom end. Every part still has headroom (LM74502 operating minimum 4 V, lm74502.md s.5). In practice firmware opens the loads at 11.0 V (SPEC 1.5) long before this.")
P(f"- **The INA228 VBUS pin is on BAT_BANK**, so at {I_PACK} A it reads {r_bank_lo * I_PACK * 1e3:.0f} to {r_bank * I_PACK * 1e3:.0f} mV below the pack. The firmware thresholds of SPEC 1.5 "
  f"(12.0 V warn, 11.0 V disconnect) act early by that much at full load and correctly at light load: at {I_PACK} A the 11.0 V rule fires with the pack still at about "
  f"{11.0 + r_bank_lo * I_PACK:.2f} to {11.0 + r_bank * I_PACK:.2f} V. Firmware can add I x R back (it knows the current); the rebound when the load drops is the same size, "
  f"so the recovery hysteresis must exceed about {r_bank * I_PACK:.2f} V or the station will cycle.")
P(f"- Fuse loss at {I_PACK} A: {FUSE[10]['r'] * I_PACK ** 2 * 1e3:.0f} to {r_fuse_hot * I_PACK ** 2 * 1e3:.0f} mW, the largest single loss on the board side of this path, "
  f"inside an insulated holder in {T_AIR:.0f} C air. A 15 A fuse would lose {FUSE[15]['r'] * I_PACK ** 2 * 1e3:.0f} mW. `calcs/thermal.md` ASSUMED 3 / 6 mohm for the fuse and "
  "21 mohm/m of 18 AWG (its concern 14): it should take 7.6 / 9.7 mohm and the 20 AWG leads.")
P(f"- Reverse-block FET pair: {2 * 1.03e-3 * I_PACK ** 2 * 1e3:.0f} to {2 * FET_RON_125 * I_PACK ** 2 * 1e3:.0f} mW at {I_PACK} A; {2 * FET_RON_125 * I_PACK * 1e3:.0f} mV worst.")
P(f"- NTC side effect (B1, noted here because it comes from the same lead): if the pack's NTC returns to pack - inside the pack, the TS divider's ground reference is the far end "
  f"of the black lead. At {I_PACK} A that end sits {R_LEADS_20 / 2 * I_PACK * 1e3:.0f} to {(R_LEADS_HOT / 2 + R_CONTACT) * I_PACK * 1e3:.0f} mV away from board ground "
  "(one lead plus one contact), negative while discharging and positive while charging. To be put through the TS threshold calc in `calcs/charger_bq25756.md`.\n")

# ================================================================ 6. inrush
P("## 6. Gate capacitors for inrush control on U301 and U601\n")
P("Formula from `state/datasheets/lm74502.md` s.8, datasheet p.12 and Figure 8-2 (LM74502 only, not the H version): a capacitor Cdvdt from the GATE node to GND through an "
  f"isolation resistor RG slows the gate ramp; **Cdvdt = IGATE x COUT / IINRUSH**, IGATE = {IG[1] * 1e6:.0f} uA typical ({IG[0] * 1e6:.0f} to {IG[2] * 1e6:.0f} uA, p.5). "
  "Ramp time = COUT x VIN / IINRUSH [calc]. The figure shows a single FET; here GATE drives two, in the same way as the reference circuit of Figure 9-1 (p.14).\n")
P(f"- U301 charges the bus: C127 + C128 (2 x 100 uF, +20 %) and C122..C125 (4 x 22 uF, +10 %) = **{C_BUS * 1e6:.0f} uF** at 0 V bias (B01_charger.yaml, bulk_caps.md).")
P(f"- U601 charges VLOAD with the Starlink switch and the spare outputs still off: C1007..C1009, C1010, C1201, C1301, C1311 = **{C_VLOAD * 1e6:.1f} uF** (+10 %) "
  "(B10_pi.yaml, B12_starlink.yaml, B13_spares.yaml).\n")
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
table(["Controller", "COUT", "Target", "Cdvdt by the formula", "Nearest E12 value", "Inrush with that value at IGATE min / typ / max", "Ramp time at 14.6 V (typ)",
       "Energy in the pass FET (0.5 C V^2)", "SOA of the SQJA36EP at 14.6 V for the next longer pulse [curve], x 0.6 hot x 0.6 reading error"], rows)
slew0 = IG[1] / FET_CRSS[0]
P(f"- **Proposed: U301 {e12(IG[1] * C_BUS / 1.0) * 1e9:.0f} nF (about 1 A) and U601 {e12(IG[1] * C_VLOAD / 1.0) * 1e9:.1f} nF (about 1 A)**, 50 V X7R, each with a series RG. "
  f"For 3 A: {e12(IG[1] * C_BUS / 3.0) * 1e9:.1f} nF and {e12(IG[1] * C_VLOAD / 3.0) * 1e9:.2f} nF. 1 A is the better target: it is well under the pack's {I_PACK} A, "
  "the ramp is still only a few milliseconds, and the FET stays far inside its safe area. The U601 values are small enough that the FET's own gate-drain "
  f"capacitance ({FET_CRSS[0] * 1e12:.0f} pF typ at 25 V, more at low voltage) adds noticeably to them: the real inrush will be below the formula figure.")
P(f"- Why it is needed: with no capacitor the only thing slowing the source-follower ramp is that gate-drain capacitance: {IG[1] * 1e6:.0f} uA / {FET_CRSS[0] * 1e12:.0f} pF = "
  f"{slew0 / 1e6:.2f} V/us [calc], which into {C_BUS * 1e6:.0f} uF would ask for {slew0 * C_BUS:.0f} A and into {C_VLOAD * 1e6:.0f} uF for {slew0 * C_VLOAD:.0f} A. "
  "Order of magnitude only (Crss is given at 25 V), but it means the inrush would be set by the lead and pack resistance, not by the controller.")
P("- RG: the datasheet gives NO value (lm74502.md NOT FOUND list). B12 uses 1 k for the same job on the LM74910 by choice (B12_starlink.yaml R1209); the same value is proposed here, "
  "to be confirmed on the bench.")
cg = e12(IG[1] * C_BUS / 1.0) + 2 * FET_CISS_MAX
P(f"- Charge pump capacitor: the datasheet asks for C(VCAP) >= 10 x Ciss of the FETs (lm74502.md s.8, p.15). If Cdvdt is counted with the gate load, U301 has "
  f"{e12(IG[1] * C_BUS / 1.0) * 1e9:.0f} nF + 2 x {FET_CISS_MAX * 1e9:.1f} nF = {cg * 1e9:.0f} nF, and ten times that is {cg * 10 * 1e6:.2f} uF: more than the 0.22 uF of C301. "
  "Counting Cdvdt this way is my reading, not a datasheet statement; raising C301 to 0.47 uF covers it and lengthens the driver start delay "
  f"from {T_DRV_EN * 1e3:.1f} to {(75e-6 + 0.47e-6 * 6.5 / 300e-6) * 1e3:.1f} ms (formula p.11).")
P("- Turn-off is not slowed in the same proportion: the controller pulls GATE to SRC through 0.4 to 2 ohm (p.5) and RG isolates the capacitor (p.12). U301 never needs to turn "
  "off quickly; for U601 the turn-off time with RG and Cdvdt fitted should be measured, since B6 is the master cut.")
P("- A second closure after a brown-out with the bus partly charged, and U601 closing onto a VLOAD that a load is already drawing from, are not covered by the formula: bench items.\n")

# ================================================================ 7. concerns
P("## 7. CONCERNS (each needs a design change or a decision)\n")
cc = [
    f"**Fuse rating (decision, D-012 item 2 / D-015 item 4).** 10 A stays the proposal: it is the only rating that protects the 20 AWG lead and the {CONN_A:.0f} A connector against "
    f"current fed back from the bus (a 15 A fuse is not guaranteed to open below 20 A). At the pack's {I_PACK} A it is at {I_PACK / (10 * rerate(T_AIR)) * 100:.0f} % (70 C) to "
    f"{I_PACK / (10 * rerate(T_BOARD)) * 100:.0f} % (85 C) of its re-rated current: on the 80 % line, no margin. SPEC / PRT-003 say 15 A.",
    f"**The new pack can deliver up to {I_PROT:.0f} A, and a hot 10 A fuse may open anywhere above about {11 * rerate(T_BOARD):.0f} A.** The full Starlink + Pi load from battery A alone "
    f"({SL_IN_92 + PI_IN[0]:.1f} A) is already in that band, and two spare outputs in limit ({SL_IN_92 + PI_IN[0] + 2 * SP_LIM:.1f} A for 202 ms) is at the fuse's earliest opening time. "
    f"Needs a firmware cap on battery A's own current at {I_PACK} A (R-009), valid in every MCU state, or the 15 A fuse with its weaker lead protection. Section 1.1, 1.2.",
    f"**R303 pulls the dead bus about one junction drop below ground with a reversed pack** (about -0.6 V ASSUMED; INA228, both INA186 and the BQ25756 sense pins are rated -0.3 V). "
    f"Evaluated fixes (section 4.2 to 4.4): a PMEG10010ELR clamp from GND to BAT_BANK gives -{vf(-40, i_a):.2f} / -{vf(25, i_a):.2f} / -{vf(85, i_a):.2f} V typical at -40 / 25 / 85 C "
    f"for at most about 7 uA of extra idle current: recommended, but it is inside -0.3 V only above about {t_x:.0f} C, so PRT-009 still needs a logged exception and a bench record, "
    "or a different circuit. Raising R303 is NOT recommended: it moves the clamp by tens of millivolts and works against restarting U301 (22 k is already marginal on paper).",
    f"**Pack NTC lead with a reversed J301 (new with this pack).** If the white lead returns to pack - inside the pack, a reversed battery plug puts -{VB_MAX} V behind the 10 k NTC "
    "on the BQ25756 TS pin (abs max -0.3 V); the reverse-battery block does not cover J101. In normal use the same connection shifts the TS reference by the drop in the "
    "black lead (section 5). Needs the pack's NTC wiring confirmed and a look in B1 (series resistor and clamp on the TS node).",
    "**25 V capacitors on a bus clamped at 26.0 V** (27.6 V hot): C128, C127, C122..C125 exceed their rated voltage above about "
    f"{i25h:.0f} to {i25:.0f} A of surge. No surge rating found for the polymer part. Decide: accept below an agreed surge level, or 35 V parts. Section 2.",
    f"**Inrush control is missing on U301 and U601; values now proposed** (section 6): Cdvdt {e12(IG[1] * C_BUS / 1.0) * 1e9:.0f} nF on U301 and "
    f"{e12(IG[1] * C_VLOAD / 1.0) * 1e9:.1f} nF on U601 for about 1 A, each with a series resistor (1 k proposed, no datasheet value), and C301 raised to 0.47 uF. "
    "These are new parts for B03_hub.yaml (not edited here).",
    f"**Voltage at the board is {lo * I_PACK * 1e3:.0f} to {hi * I_PACK * 1e3:.0f} mV below the pack at {I_PACK} A** (20 AWG leads are the largest term). The board's real minimum input "
    f"at full current is about {v_lo:.1f} V, and the INA228 bus reading needs I x R compensation or a recovery hysteresis above about {r_bank * I_PACK:.2f} V. Section 5.",
    f"**Connector at 81 %:** {I_PACK} A on the {CONN_A:.0f} A 2-circuit HCS / 20 AWG rating, with no derating figure for 70 C air (already an open point in D-015).",
    "**Q302 at 40 V:** a reversed pack with the bank live puts 29.2 V across it (73 %), and 40.6 V if the bus is at the full TVS clamp at that moment. "
    "A 60 V FET (as proposed for the ports) in the Q302 position removes the exception.",
    "**U301 SRC pin with a reversed pack cannot be shown inside its limit** (V(VS) + 0.3 V) from datasheet numbers; it is TI's own circuit. Bench item: measure SRC to VS with a reversed pack, hot.",
    "**Fuse holder is hand-fitted and its seated height is a bound, not a figure** (8.4 to 15.0 mm); Keystone names the fuse \"897 series\" where Littelfuse says 0891 "
    "(`fuses_lowprofile.md` concerns 1 to 3). Buy and measure before the footprint is frozen.",
    "**TPS56837 at the clamp:** 26.0 V is 81 % of 32 V (86 % hot) at full IPP: one to six points over the 80 % rule, inside it below about 82 to 108 A. Already logged in tvs_bat_smdj16a.md concern 5; needs the surge level agreed.",
    "Housekeeping for other files (not edited here): `calcs/thermal.md` should take the fuse at 7.6 / 9.7 mohm and the 20 AWG leads; `B03_hub.yaml` still shows F301 as TBD and "
    "R501 as \">= 2 W, ds MISSING\" although `css2h-2512r-1l00f.md` now exists; `idle_budget.py` gets one line if the clamp is adopted.",
]
for n, c in enumerate(cc, 1):
    P(f"{n}. {c}")
P("")
P("Dropped since the CU-K157 version: the finding about link R301 sitting upstream of the fuse (R301 and R302 no longer exist, D-015).\n")

P("## 8. NOT FOUND\n")
nf = [
    "Battery A (CU-JAS351) short-circuit current, internal resistance, and the trip times of its 12 A protection and 7 A polyswitch (sections 1.1 to 1.3).",
    "Ampacity of the pack's 20 AWG leads; a derating of the Mini-Fit HCS current rating for 70 C air.",
    "Whether the pack's NTC returns to pack - inside the pack (D-015 open point).",
    "Forward voltage of the SMDJ16A at about 1 mA, and of the SQJA36EP body diode at microamps (section 4).",
    "Maximum forward voltage of the PMEG10010ELR below 0.1 A, and maximum leakage at 60 or 85 C (typical curves only).",
    "What the LM74502 draws from VS while its charge pump is charging, and its supply current below the POR threshold (section 4.3).",
    "A value for RG in the LM74502 inrush circuit; turn-on time of the non-H LM74502.",
    "Surge-voltage and reverse-voltage ratings of the 25SVPF100M (bulk_caps.md).",
    "Littelfuse pulse-cycle derating for blade fuses; the 0891 time-current chart between the table rows (p.1 graph not read).",
    "Thermal resistance of the CSS2H shunt.",
    "Contact resistance of the Mini-Fit HCS terminal (the standard Mini-Fit figure was used); board copper resistance (no layout).",
    "Datasheet and voltage rating for R303 (part not chosen).",
    "The surge level the battery bus must survive (also open in tvs_bat_smdj16a.md): 20 A and 50 A here are ASSUMED.",
    "Temperature coefficient of the Brightking TVS (0.1 %/C ASSUMED from Littelfuse).",
]
for n in nf:
    P(f"- {n}")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("wrote", pathlib.Path(__file__).with_suffix(".md"))
