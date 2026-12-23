#!/usr/bin/env python3
"""B3 battery A input stage, redesign after CRITIC 2026-11-29 revision H1 / H2 and calcs/battery_side.md section 4.
Every constant cites a file in state/datasheets/ (which carries the datasheet page), a datasheet text file in
refs/datasheets/txt/ with its page, another calc in state/calcs/, or is marked ASSUMED / GIVEN / [curve].
Output: state/calcs/battery_input_stage.md

Everything here is a PROPOSAL, not an approved design. Requirements touched: PRT-009, PRT-003, PWR-010, INT-003, REL-002.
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


# ---------------------------------------------------------------- GIVEN (task brief, DECISIONS D-015, SPEC 1.1)
VB_MIN, VB_NOM, VB_MAX = 9.2, 13.3, 14.6     # 13.3 V = resting 4S LiFePO4, used for the typical standing current
I_DIS, I_CHG = 7.3, 5.625
C_BUS = 231e-6                               # calcs/battery_side.md section 6 (four 35SVPF39M + four 10 uF, with tolerance); was 337 uF
C_VLOAD = 57.4e-6                            # same place: behind U601, not charged by this stage; quoted for the record only
VB_BOARD_MIN = 8.8                           # calcs/battery_side.md section 5: VBAT_SYS 8.77 to 8.97 V with the pack at its 9.2 V cut-off and 7.3 A flowing
V_TVS_CLAMP = 26.0                           # _shared.yaml BAT_BANK note; tvs_bat_smdj16a.md
PIN_LIMIT = -0.3                             # INA228, INA186, BQ25756 pins on the bus (battery_side.md section 4.1)

# ---------------------------------------------------------------- LM74502 (state/datasheets/lm74502.md section 5, datasheet p.5, p.6)
IQ_TYP, IQ_MAX = 45e-6, 65e-6
I_REV_TYP, I_REV_MAX = 100e-6, 150e-6
POR_RISE_MAX, POR_FALL = (3.9, (2.2, 2.8, 3.1))
# EN thresholds: refs/datasheets/lm74502.pdf p.5, section 6.5 ENABLE INPUT, MIN / TYP / MAX columns read on the rendered page (2026-11-29)
EN_R = (1.16, 1.24, 1.32)                    # V(EN_UVLOR) rising, min typ max
EN_F = (1.027, 1.14, 1.235)                  # V(EN_UVLOF) falling
EN_SHDN = (0.32, 0.64, 0.94)
EN_SINK_TYP, EN_SINK_MAX = 3e-6, 5e-6        # at 12 V on the pin; no minimum given
IG = (40e-6, 60e-6, 77e-6)
ICP = (162e-6, 300e-6, 600e-6)               # charge pump source current
VCAP_UVLOR = 6.5
VCAP_UVLOR_RANGE = (5.7, 6.5, 7.5)           # p.6
EN_ABS_MIN_VS_POS = -0.3                     # V, EN/UVLO abs min when V(VS) > 0 V; V(VS) when V(VS) <= 0 V (lm74502.md section 3, p.4)
VGS_DRIVE_MAX = 13.9

# ---------------------------------------------------------------- FETs
# Q301 SQJA36EP (sqja36ep.md section 5, p.2): pack side, drain on BATA_F
Q1 = dict(v=40.0, r25=1.24e-3, r125=1.90e-3, ciss=6636e-12, vth=(2.5, 3.0, 3.5))
# Q302 BSC014N06NS (bsc014n06ns.md section 5, p.5; 125 C maximum 2.27 mohm from Diagram 9 p.9 [curve], confirmed on the rendered page 2026-11-30; was 2.25 by eye): bus side, drain on BAT_BANK
Q2 = dict(v=60.0, r25=1.45e-3, r125=2.27e-3, ciss=8125e-12, vth=(2.1, 2.8, 3.3), idss25=1e-6, idss125=100e-6, crss0=1300e-12)
# Q303 BSS84L (bss84l.md section 5, p.2 rendered)
Q3 = dict(v=50.0, vgs=20.0, vth=(0.9, 2.0), ron=10.0, idss25=0.1e-6, idss125=60e-6, i_max=0.130)
# Q304 MMBT3904L (mmbt3904l.md, p.1, p.2)
Q4 = dict(vceo=40.0, vebo=6.0, hfe_1ma=70, hfe_10ma=100, icex=50e-9)

# ---------------------------------------------------------------- chosen values (this calc)
R303, R303_W = 4.7e3, 0.25                   # bypass, 1206
R306, R307 = 3.3e6, 2.2e6                    # Q303 gate divider: gate-source, gate-GND
R305, R308, R309, C304 = 220e3, 220e3, 220e3, 4.7e-6
R313 = 10e3                                  # series resistor between the enable delay node (HUB_RB_ENF) and U301 pin 1 (B03_hub.yaml, after the battery-stage critic)
RTOL = 0.01                                  # all resistors 1 % (B03_hub.yaml)
C304_TOL = 0.10                              # '4.7 uF 10% 25 V X7R 0805' (B03_hub.yaml)
C304_TC = 0.15                               # X7R: +/-15 % from -55 to 125 C (refs/datasheets/txt/gcm32dc72a475ke02.txt line 493, temperature characteristic table, row R7 / X7R / EIA; that text file has no page breaks and no PDF is in refs, so no page number)
C301_TOL = 0.10
C303_V, C302_V, C304_V = 100.0, 50.0, 25.0   # rated voltages in B03_hub.yaml (C303 raised to 100 V after the critic)
R304, C303, C301 = 10e3, 22e-9, 0.47e-6      # C303 (now 100 V), C301 from battery_side.md section 6; R304 raised from 1 k (section 4.4)
R310, R311, R312, C305 = 470e3, 4.7e6, 10e3, 47e-9   # clamp: base-emitter, DC base feed, pulse feed (R312 in series with C305)


# PMEG10010ELR forward voltage, TYPICAL, Fig. 4 (p.6): volts at 0.1 mA and 1 mA. First read in battery_side.md section 4.2; re-read here on the
# page rendered at 400 dpi (2026-11-29): 0.16 / 0.24 V at 85 C, 0.28 / 0.35 V at 25 C, 0.41 / 0.47 V at -40 C. The earlier values are kept (within reading error).
# 0.1 mA is the bottom of the figure: anything below it is an extrapolation.
VF_PTS = {-40: (0.42, 0.47), 25: (0.29, 0.35), 85: (0.16, 0.23)}
# PMEG10010ELR reverse current, TYPICAL (pmeg10010elr.md section 5; Fig. 5 p.6 re-read on the rendered page at 1 to 10 V): A at the 3 to 9 V that D305 sees.
# 25 C: table typ at 10 V (the curve reads 3 to 4 nA at 2 to 5 V). 60 C: log interpolation between the 25 and 85 C curves, NOT a datasheet value.
# 85 C: 0.7 to 1 uA at 1 to 8 V [curve]. There is NO maximum at these voltages or temperatures.
D305_IR_TYP = {25: 4e-9, 60: 0.1e-6, 85: 1.0e-6}
IR_X = 7.0                                   # ASSUMED hot max / typ ratio: 500 uA / 70 uA at 125 C, 100 V (p.5); at 25 C the ratio is 150 / 40 = 3.75
# Bidirectional TVS candidate for BATA_F with a datasheet file: Littelfuse SMDJ15CA (state/datasheets/tvs_port_smdj15ca.md section 5, p.2, p.1)
TVS15 = dict(vr=15.0, vbr=(16.7, 18.5), vc=24.4, ipp=123.0, ir=2e-6, tc=0.001)
# Hot-plug loop, pack side (section 4.9)
L_LOOP_EST = 0.3e-6                          # H, the critic's [est] (CRITIC 2026-11-29 battery stage finding 3); NO harness or pack inductance in the repo
R_LOOP = (27.9e-3, 54.0e-3)                  # ohm: leads 20.32 / 24.31 + J301 contacts 0 / 20 + F301 7.59 / 9.70 mohm (battery_side.md section 5 table); pack NOT included
R_PACK_ASSUMED = 50e-3                       # ohm, ASSUMED pack resistance as in calcs/thermal.md (no pack datasheet)


def vf(i, t):
    """Straight line on the log axis through the two read points; BELOW 0.1 mA this is an extrapolation [curve, extrapolated]."""
    a, b = VF_PTS[t]
    return a + (b - a) * math.log10(i / 1e-4)


def ua(x):
    return f"{x * 1e6:.1f}" if x >= 0.95e-6 else f"{x * 1e6:.3f}"


def t_cross(i, lim=0.30):
    """Temperature below which the typical forward voltage at current i exceeds lim: straight line between the -40 C and 25 C curves [calc]."""
    a, b = vf(i, -40), vf(i, 25)
    return None if a <= lim else -40 + (a - lim) / (a - b) * 65


# enable network and standing current (used in the option table and in section 4)
RS = R305 + R308
RTH = RS * R309 / (RS + R309)


def v_en(vp, isink, ileak=0.0, rs=None, r9=None):
    """Settled voltage of the enable delay node HUB_RB_ENF: feed vp through rs, R309 to GND, the EN pin sink and the D305 leakage taken out of the node."""
    rs = RS if rs is None else rs
    r9 = R309 if r9 is None else r9
    return (vp / rs - isink - ileak) * rs * r9 / (rs + r9)


R_CORNERS = [(RS * (1 + a), R309 * (1 + b)) for a in (-RTOL, RTOL) for b in (-RTOL, RTOL)]
C_CASES = (("C304 nominal", 1.0, 1.0), ("C304 +/-10 %", 1 - C304_TOL, 1 + C304_TOL),
           ("C304 +/-10 % and X7R +/-15 %", (1 - C304_TOL) * (1 - C304_TC), (1 + C304_TOL) * (1 + C304_TC)))


def t_on(vp, isink, vth, ileak=0.0, c=None, rs=None, r9=None):
    """Loop closed to EN PIN at vth. The pin is behind R313, so the node must reach vth + isink x R313."""
    rs = RS if rs is None else rs
    r9 = R309 if r9 is None else r9
    c = C304 if c is None else c
    vf_ = v_en(vp, isink, ileak, rs, r9)
    tgt = vth + isink * R313
    return rs * r9 / (rs + r9) * c * math.log(vf_ / (vf_ - tgt)) if vf_ > tgt else float("inf")


def t_off(v0, isink, vth, ileak=0.0, c=None, r9=None):
    """Loop opened to EN PIN at vth: the node decays through R309, helped by the pin sink and the D305 leakage."""
    r9 = R309 if r9 is None else r9
    c = C304 if c is None else c
    i = isink + ileak
    tgt = vth + isink * R313
    return r9 * c * math.log((v0 + i * r9) / (tgt + i * r9))


def p_min(vth, isink, ileak=0.0, rs=None, r9=None):
    """Lowest BATA_F that puts the EN PIN at vth."""
    rs = RS if rs is None else rs
    r9 = R309 if r9 is None else r9
    return ((vth + isink * R313) * (rs + r9) / (rs * r9) + isink + ileak) * rs


def p_min_worst(vth, isink, ileak=0.0):
    return max(p_min(vth, isink, ileak, rs_, r9_) for rs_, r9_ in R_CORNERS)


# Delays used all over the document. Fast = soonest the FETs can be enabled after the loop closes; slow = latest.
T_ON_FAST = {n: t_on(VB_MAX, 0.0, EN_R[0], 0.0, C304 * lo) for n, lo, hi in C_CASES}
T_ON_FAST_R = min(t_on(VB_MAX, 0.0, EN_R[0], 0.0, C304 * C_CASES[2][1], rs_, r9_) for rs_, r9_ in R_CORNERS)
T_ON_SLOW = {n: t_on(VB_MIN, EN_SINK_MAX, EN_R[2], 0.0, C304 * hi) for n, lo, hi in C_CASES}
T_ON_SLOW_88 = {n: t_on(VB_BOARD_MIN, EN_SINK_MAX, EN_R[2], 0.0, C304 * hi) for n, lo, hi in C_CASES}
T_OFF_LONG = {n: t_off(v_en(VB_MAX, 0.0), 0.0, EN_F[0], 0.0, C304 * hi) for n, lo, hi in C_CASES}
T_OFF_LONG_R = max(t_off(v_en(VB_MAX, 0.0, 0.0, rs_, r9_), 0.0, EN_F[0], 0.0, C304 * C_CASES[2][2], r9_) for rs_, r9_ in R_CORNERS)
T_OFF_CLAMP = {n: t_off(v_en(V_TVS_CLAMP, 0.0), 0.0, EN_F[0], 0.0, C304 * hi) for n, lo, hi in C_CASES}
T_OFF_SHORT = {n: t_off(v_en(VB_BOARD_MIN, EN_SINK_MAX), EN_SINK_MAX, EN_F[2], 0.0, C304 * lo) for n, lo, hi in C_CASES}
TN, TT, TW = C_CASES[0][0], C_CASES[1][0], C_CASES[2][0]
T_DRV = (75e-6 + C301 * (1 - C301_TOL) * VCAP_UVLOR_RANGE[0] / ICP[2], 75e-6 + C301 * VCAP_UVLOR / ICP[1], 75e-6 + C301 * (1 + C301_TOL) * VCAP_UVLOR_RANGE[2] / ICP[0])


I_DIV_TYP = (VB_NOM - v_en(VB_NOM, EN_SINK_TYP)) / RS
I_DIV_MAX = (VB_MAX - v_en(VB_MAX, EN_SINK_MAX)) / RS
I_G_TYP, I_G_MAX = VB_NOM / (R306 + R307), VB_MAX / (R306 + R307)
TOT_TYP, TOT_MAX = IQ_TYP + I_DIV_TYP + I_G_TYP, IQ_MAX + I_DIV_MAX + I_G_MAX
R25, R125 = Q1["r25"] + Q2["r25"], Q1["r125"] + Q2["r125"]


# ================================================================ document
P("# Battery A input stage: redesign for PRT-009 (reversed pack), with pack recovery kept")
P("")
P("Generated by `state/calcs/battery_input_stage.py`. **A proposal: nothing here is measured.** Facts are cited to `state/datasheets/*.md` "
  "(each carries the datasheet page) or to `refs/datasheets/txt/*.txt` with the page. [calc] = my arithmetic, [curve] = read from a figure, "
  "ASSUMED = no datasheet value exists. Supersedes section 4 (reversed pack) and the U301 half of section 6 of `state/calcs/battery_side.md`; "
  "the fuse, TVS, shunt and U601 parts of that file stand.")
P("")
P("Reviews answered: `state/CRITIC/2026-11-29_intent_revision.md` H1, H2; `state/calcs/battery_side.md` section 4; "
  "`state/CRITIC/2026-11-29_intent_power_blocks.md` F-1; `state/CRITIC/2026-11-29_battery_input_stage.md` (findings 1 to 14). Decision record: `state/DECISIONS.md` D-017 as amended.")
P("")
CHANGES_AT = len(out)

# ---------------------------------------------------------------- 1. the constraint
P("## 1. The constraint that decides the design")
P("")
P("Two of the eight items cannot both be met by any circuit that only sees the two power pins of J301:")
P("")
P("- Item 4 says a pack whose protection has opened (terminal floating or near 0 V) must be brought back from the bus. Charge can only enter "
  "such a pack if the board raises the terminal above the cell voltage, so the board must put bus voltage on a terminal that shows no voltage of its own.")
P("- Item 2 says a reversed pack plugged onto a live bus must meet no closed switch. An EMPTY connector also shows no voltage of its own. "
  "Seen from the two power pins, an empty connector and a cut-off pack are the same thing until current flows; once the switch is closed, "
  "the terminal sits at bus voltage in both cases, and an empty connector cannot be told from a full pack at rest either.")
P("- So any two-pin circuit that recovers a cut-off pack also energises an empty connector through the same low-resistance path, and a reversed pack "
  "plugged in then lands on enhanced FETs (finding H1). The bus holds the pack-side node up through 2.7 mohm, so no polarity detector on that node can see the reversal. "
  "A level threshold cannot separate the cases either: the lift voltage needed for a cut-off pack (cell voltage plus a diode, 9 to 13 V) is above any threshold a live pack at 9.2 V must pass [calc].")
P("- Ways out: (a) a third piece of information that says a plug is present; (b) a current sense with a hold comparator per pack; (c) opening the switch periodically to re-test; "
  "(d) giving up automatic recovery; (e) accepting the reversed-plug-on-live-bus case as a procedure. (b) and (c) need a second controller, a sense amplifier and logic "
  "(no reference design, and (c) interrupts the pack while it carries load). **(a) is chosen: a presence loop in the battery plug.**")
P("")

# ---------------------------------------------------------------- 2. options
P("## 2. Options against the eight items")
P("")
P("Items: 1 reversed, bus dead. 2 reversed, bus live. 3 both directions at about 2.5 to 3.8 mohm. 4 cut-off pack recovered from the bus. "
  "5 standing current. 6 inrush about 1 A. 7 no firmware. 8 fits the CU-JAS351 (2 leads + NTC).")
P("")
table(["Option", "1", "2", "3", "4", "5", "6", "7", "8", "Evidence / why"],
      [["A. Present stage: LM74502 Figure 9-1, VS and EN on the pack side, R303 22 k bypass, gate capacitor, D302",
        "FAIL", "FAIL", "pass", "untested", "pass 45 / 65 uA", "untested", "pass", "pass",
        "1: R303 pulls the dead bus to -0.34 V typ at 25 C, -0.46 V at -40 C against -0.3 V (battery_side.md 4.2). 2: R303 powers U301 from the live bus, FETs on before the plug (CRITIC revision H1). "
        "6: gate state with VS negative and a capacitor to GND not stated (H2; lm74502.md section 12)"],
       ["B. Same without any bypass", "pass", "FAIL after a pack is removed with the bus live", "pass", "FAIL", "pass", "untested (H2)", "pass", "pass",
        "4: a floating terminal leaves VS at 0 V, POR needs 3.9 V (lm74502.md section 5, p.5): CRITIC power F-1. 2: once on, the FETs hold BATA_F at bus voltage, so U301 stays on after the pack is pulled"],
       ["C. Brief's example: present stage with the bypass gated by pack polarity", "pass", "FAIL", "pass", "untested", "pass", "untested (H2)", "pass", "pass",
        "An empty connector is not negative, so the bypass is on, U301 runs, FETs on: H1 unchanged (section 1)"],
       ["D. LM7480-Q1 (LM74800), common drain, pack on A", "pass", "pass", "FAIL", "FAIL", "FAIL 397 uA typ", "pass", "pass", "pass",
        "A rated -65 V (lm7480-q1.md section 3, p.4). Current from C to A is blocked when on (p.14): the pack can never be charged. IQ 397 uA typ at 12 V, 495 uA max at 24 V (p.5)"],
       ["E. LM74801-Q1 with pin C floating", "pass", "FAIL (same as C)", "pass on one table row", "untested", "FAIL 397 uA typ", "pass", "pass", "pass",
        "Bidirectional only by Table 9-1, one row (lm7480-q1.md, p.15): no schematic, no specifications. It is then a plain switch driver and inherits section 1. No LM74801 stock figure (lm7480-q1.md concern 16)"],
       ["F. LM74910-Q1 / LM74900-Q1", "pass", "pass", "FAIL", "FAIL", "FAIL 630 / 750 uA", "pass", "pass", "pass",
        "Ideal diode when on: A to OUT only (lm74910-q1.md section 6, p.18, p.27); no documented way to switch the reverse comparator off (section 12). OUT must stay above -1 V (p.5). IQ p.7"],
       ["G. LM74700-Q1, one FET", "pass", "pass", "FAIL", "FAIL", "80 / 130 uA", "FAIL", "pass", "pass",
        "ANODE -65 V (lm74700-q1.md section 3, p.5). Reverse current cut at -11 mV (p.6): no charging. Body diode conducts at once: no inrush control (p.15)"],
       ["H. LM5050-1", "FAIL", "FAIL", "FAIL", "FAIL", "pass", "FAIL", "pass", "pass",
        "IN, OUT, VS minimum -0.3 V (lm5050-1.md section 3, p.4): a reversed pack is 14.3 V outside the rating without the Figure 31 circuit; one-way"],
       ["I. LM74502 turned round (VS on the bus), diode + resistor from pack to bus to start", "untested", "FAIL (same as C)", "pass", "untested", "pass", "pass", "pass", "pass",
        "With the bus dead VS = 0 V and SRC = -14 V: the SRC minimum for VS <= 0 is blank in the table (lm74502.md section 3, p.4). Section 1 still applies"],
       ["J. Ideal diode for discharge (LM74800) + a third FET with its own LM74502 to permit charge, set by a comparator, held by a current sense or re-tested by a timer",
        "pass", "pass on paper", "pass", "untested", "FAIL about 450 uA", "pass", "pass", "pass",
        "Meets section 1 by way (b) or (c). Three power FETs, two controllers, a sense amplifier, a comparator and a latch or timer; no reference design; not drawn"],
       ["**K. CHOSEN: LM74502 Figure 9-1 unchanged in the power path, enable through a presence loop in the plug, bypass gated by the bus, discrete gate clamp, 60 V bus-side FET**",
        "pass (typ. curve) + bench", "**NOT fully covered: three windows remain (section 5)**", f"pass, {R25 * 1e3:.2f} to {R125 * 1e3:.2f} mohm", "on paper only, rests on an assumption (4.2) + bench", f"{ua(TOT_TYP)} / {ua(TOT_MAX)} uA", "pass (as before) + bench", "pass", "pass, needs a 2x2 plug",
        "Sections 3 to 6. Cost: J301 becomes a 4-circuit header with a wire loop in the plug (D-017)"]])
P("K is the only row with no outright FAIL, but item 2 is not closed: a reversed pack still meets closed FETs in the three windows of section 5 (D-017 as amended), so PRT-009 needs Adi's written exception for them or a different approach. "
  "The price of K is the connector change. If the 4-circuit plug is refused, the board still works with JP301 closed, "
  "and it is then option C: item 2 fails for any pack plugged onto a live bus (exception text in section 6 item 2).")
P("")

# ---------------------------------------------------------------- 3. circuit
P("## 3. The chosen circuit")
P("")
P("Power path, unchanged from TI's Figure 9-1 (lm74502.md section 8, p.14): J301 circuit 3 (pack +) -> F301 -> BATA_F -> Q301 drain; Q301 and Q302 sources joined at HUB_RB_SRC; "
  "Q302 drain -> BAT_BANK. U301 VS on BATA_F, so a reversed pack makes VS negative and the controller is off by its own rating (-65 V, lm74502.md section 3, p.4; section 6, p.1, p.10).")
P("")
P("Four additions:")
P("1. **Presence loop.** U301 EN/UVLO is no longer tied to VS. It is fed from BATA_F through R305 (220 k), out of J301 circuit 2, through a wire loop crimped in the battery plug, "
  "back in on circuit 4, through R308 (220 k) to the EN node, with R309 (220 k) and C304 (4.7 uF) to GND. No plug: EN is at 0 V and the FETs are off whatever the bus does. "
  "JP301 (normally open) closes the loop on the board for bench work or as the fallback.")
P("2. **Bypass that only works from a live bus.** R303 (4.7 k) in series with Q303 (BSS84L, P-channel): source on BAT_BANK, drain to R303, gate on a 3.3 M / 2.2 M divider between BAT_BANK and GND. "
  "Bus live: Q303 on, R303 lifts a floating pack terminal and powers U301. Bus dead: VGS = 0, Q303 off, and a reversed pack cannot draw the bus down through R303.")
P("3. **Gate clamp.** Q304 (MMBT3904L): collector on the gate node, emitter on the common-source node, base fed from the cathode of D303 (PMEG10010ELR, anode on GND) by R311 (4.7 M) in parallel with R312 (10 k) + C305 (47 nF) in series, "
  "R310 (470 k) base to emitter. When the common-source node goes below about -0.9 V the transistor shorts gate to source without any help from U301. "
  "This is what makes the inrush capacitor C303 safe with a reversed pack (H2). D304 (PMEG10010ELR) across Q301, anode on the source node, keeps SRC within the pin limit above VS.")
P("4. **60 V FET in the bus-side position** (Q302, BSC014N06NS): it is the one that holds off a reversed pack.")
P("")
P("Added after the independent critic (`state/CRITIC/2026-11-29_battery_input_stage.md` finding 1; `B03_hub.yaml` D305, R313):")
P("5. **Enable clamp.** D305 (PMEG10010ELR) with its anode on GND and its cathode on the enable delay node HUB_RB_ENF (R308, R309, C304), and R313 (10 k) between that node and U301 pin 1 (net HUB_RB_EN). "
  "With a reversed pack the node is held one Schottky drop below ground instead of at -4.9 V, so C304 can no longer hold the EN pin far below its limit after the pack is pulled. "
  "R313 limits the pin current when that drop is more than 0.3 V (section 4.1c). C303 is a 100 V part since the same review.")
P("")
P("### 3.1 Pin by pin")
P("")
table(["Part.pin", "Name (source)", "Net", "Why"],
      [["U301.1", "EN/UVLO (lm74502.md section 2, p.3)", "HUB_RB_EN", "through R313 (10 k) from the delay node HUB_RB_ENF, which is fed from BATA_F through R305, the plug loop and R308, with R309 + C304 + D305 to GND. Floating = off, 3 uA internal sink (p.12); external pull-down as lm74502.md concern 3 asks"],
       ["D305 A / K", "PMEG10010ELR 2 / 1 (pmeg10010elr.md section 2, p.1: pin 1 = cathode)", "GND / HUB_RB_ENF", "enable clamp: conducts only when the delay node is below ground"],
       ["R313 1 / 2", "10 k", "HUB_RB_ENF / HUB_RB_EN", "limits the EN pin current"],
       ["U301.2", "GND (p.3)", "GND", ""],
       ["U301.3", "N.C (p.3)", "not connected", "\"No connection\""],
       ["U301.4", "VCAP (p.3)", "HUB_RB_VCAP", "C301 0.47 uF to VS (p.11; >= 10 x gate load, p.15)"],
       ["U301.5", "VS (p.3)", "BATA_F", "pack side, as Figure 9-1 (p.14); C302 0.1 uF to GND (p.3)"],
       ["U301.6", "GATE (p.3)", "HUB_RB_G", "both gates; R304 10 k + C303 22 nF 100 V to GND (Figure 8-2, p.12); Q304 collector"],
       ["U301.7", "OV (p.3)", "GND", "\"Connect OV pin to ground when OV feature is not used\" (p.3, p.13)"],
       ["U301.8", "SRC (p.3)", "HUB_RB_SRC", "common source (p.3, Figure 9-1)"],
       ["Q301 D / G / S", "SQJA36EP tab / 4 / 1-3 (sqja36ep.md section 2, p.1)", "BATA_F / HUB_RB_G / HUB_RB_SRC", "Figure 9-1 Q1. Body diode conducts when the pack is reversed"],
       ["Q302 D / G / S", "BSC014N06NS 5-8 / 4 / 1-3 (bsc014n06ns.md section 2, p.1)", "BAT_BANK / HUB_RB_G / HUB_RB_SRC", "Figure 9-1 Q2. Blocks a reversed pack"],
       ["Q303 G / S / D", "BSS84L 1 / 2 / 3 (bss84l.md section 2, p.1, p.5)", "HUB_BYP_G / BAT_BANK / HUB_BYP_D", "bypass switch, on only with the bus above 1.5 to 3.3 V"],
       ["Q304 B / E / C", "MMBT3904L 1 / 2 / 3 (mmbt3904l.md section 2, p.1, p.10)", "HUB_RB_CLB / HUB_RB_SRC / HUB_RB_G", "gate clamp. Base network: R310 to the emitter; R311 to HUB_RB_CLK; C305 to HUB_RB_CLC, R312 from there to HUB_RB_CLK"],
       ["D303 A / K", "PMEG10010ELR 2 / 1 (pmeg10010elr.md section 2, p.1: pin 1 = cathode)", "GND / HUB_RB_CLK", "lets base current flow only when the source node is negative"],
       ["D304 A / K", "PMEG10010ELR 2 / 1", "HUB_RB_SRC / BATA_F", "in parallel with the Q301 body diode"],
       ["D302 A / K", "PMEG10010ELR 2 / 1", "GND / BAT_BANK", "stays: now only carries leakage (section 4.3)"],
       ["J301.1", "Mini-Fit Jr 39-30-1040 circuit 1, bottom row (connectors.md sections 1.2, 3.3; MF-RA p.1, p.2)", "GND", "pack -"],
       ["J301.3", "circuit 3, top row, above circuit 1", "BATA_P", "pack +, to F301"],
       ["J301.2", "circuit 2, bottom row", "HUB_PRES_A", "loop out (from BATA_F through R305)"],
       ["J301.4", "circuit 4, top row", "HUB_PRES_B", "loop back (to EN through R308)"]])
P("Circuit numbering of the 4-circuit header follows the scheme in connectors.md section 1.2 (bottom row 1..N/2 from the right, top row after it) and the statement in section 3.3 "
  "that circuits 1 and 3 form one column. To be confirmed on the footprint, as for the other Mini-Fit headers.")
P("")

# ---------------------------------------------------------------- 4. numbers
P("## 4. Numbers")
P("")
P("### 4.1 Enable network (R305 + R308 = 440 k from BATA_F through the plug loop; R309 220 k, C304 4.7 uF and D305 to GND; R313 10 k to the EN pin)")
P("")
rs, rth = RS, RTH
P(f"EN/UVLO thresholds (LM74502 datasheet p.5, section 6.5 ENABLE INPUT, min / typ / max, read on the rendered page): rising {EN_R[0]} / {EN_R[1]} / {EN_R[2]} V, falling {EN_F[0]} / {EN_F[1]} / {EN_F[2]} V, "
  f"low-IQ shutdown {EN_SHDN[0]} / {EN_SHDN[1]} / {EN_SHDN[2]} V; sink current {EN_SINK_TYP * 1e6:.0f} uA typ, {EN_SINK_MAX * 1e6:.0f} uA max at 12 V on the pin, **no minimum given**. "
  f"Thevenin source {rth / 1e3:.0f} k; time constant {rth * C304:.2f} s closing, {R309 * C304:.2f} s opening (R309 only) [calc]. "
  f"The pin sits behind R313: with the sink flowing it is up to {EN_SINK_MAX * R313 * 1e3:.0f} mV below the node, so the node has to reach the threshold plus that.")
P("")
rows = []
for vp in (VB_BOARD_MIN, VB_MIN, VB_NOM, VB_MAX):
    rows.append([f"{vp:.1f} V", f"{v_en(vp, EN_SINK_MAX):.2f} to {v_en(vp, 0):.2f} V", f"{v_en(vp, EN_SINK_MAX) - EN_SINK_MAX * R313:.2f} to {v_en(vp, 0):.2f} V",
                 f"{ua(((vp - v_en(vp, EN_SINK_TYP)) / rs))} uA"])
table(["BATA_F", "Delay node, settled (sink 5 uA .. 0), no D305 leakage", "EN pin, settled", "Current taken from the pack (sink 3 uA)"], rows)

P("#### 4.1a On and off delays (CRITIC battery stage finding 2)")
P("")
P("Fast corner for switching on: 14.6 V, **zero EN sink current** (the datasheet gives no minimum), lowest rising threshold. Slow corner: lowest voltage, 5 uA sink, highest rising threshold. "
  f"C304 is '4.7 uF 10 % X7R': +/-{C304_TOL * 100:.0f} % tolerance and +/-{C304_TC * 100:.0f} % over temperature (X7R: `refs/datasheets/txt/gcm32dc72a475ke02.txt` line 493, temperature characteristic table, row R7; the file has no page breaks, so no page number). "
  "Its loss of capacitance under DC bias (3 to 5 V on a 25 V 0805 part) is NOT FOUND, the part is not chosen: it shortens every figure below.")
P("")


def rc(fn):
    return [fn(rs_, r9_) for rs_, r9_ in R_CORNERS]


d_rows = [
    ["ON, soonest: 14.6 V, sink 0, 1.16 V"] + [f"{T_ON_FAST[n]:.3f} s" for n in (TN, TT, TW)] + [f"{T_ON_FAST_R:.3f} s"],
    ["ON, latest: 9.2 V (pack at its cut-off, no current flowing yet), sink 5 uA, 1.32 V"] + [f"{T_ON_SLOW[n]:.2f} s" for n in (TN, TT, TW)]
    + [f"{max(rc(lambda a, b: t_on(VB_MIN, EN_SINK_MAX, EN_R[2], 0.0, C304 * C_CASES[2][2], a, b))):.2f} s"],
    [f"ON, latest: {VB_BOARD_MIN} V at the board (`battery_side.md` section 5), sink 5 uA, 1.32 V"] + [f"{T_ON_SLOW_88[n]:.2f} s" for n in (TN, TT, TW)]
    + [f"{max(rc(lambda a, b: t_on(VB_BOARD_MIN, EN_SINK_MAX, EN_R[2], 0.0, C304 * C_CASES[2][2], a, b))):.2f} s"],
    ["OFF, longest: from 14.6 V, sink 0, 1.027 V"] + [f"{T_OFF_LONG[n]:.2f} s" for n in (TN, TT, TW)] + [f"{T_OFF_LONG_R:.2f} s"],
    [f"OFF, longest, bus at the {V_TVS_CLAMP:.0f} V clamp when the plug leaves"] + [f"{T_OFF_CLAMP[n]:.2f} s" for n in (TN, TT, TW)]
    + [f"{max(rc(lambda a, b: t_off(v_en(V_TVS_CLAMP, 0.0, 0.0, a, b), 0.0, EN_F[0], 0.0, C304 * C_CASES[2][2], b))):.2f} s"],
    [f"OFF, shortest: from {VB_BOARD_MIN} V, sink 5 uA, 1.235 V"] + [f"{T_OFF_SHORT[n]:.2f} s" for n in (TN, TT, TW)]
    + [f"{min(rc(lambda a, b: t_off(v_en(VB_BOARD_MIN, EN_SINK_MAX, 0.0, a, b), EN_SINK_MAX, EN_F[2], 0.0, C304 * C_CASES[2][1], b))):.2f} s"],
]
table(["Corner", "C304 nominal", "C304 +/-10 %", "C304 +/-10 % and X7R +/-15 %", "the same with all resistors 1 % the wrong way"], d_rows)
t_on_typ = t_on(VB_NOM, EN_SINK_TYP, EN_R[1])
t_off_typ = t_off(v_en(VB_NOM, EN_SINK_TYP), EN_SINK_TYP, EN_F[1])
t_off_worst = T_OFF_LONG[TW]
t_on_hot = t_on(VB_BOARD_MIN, EN_SINK_MAX, EN_R[2], D305_IR_TYP[85], C304 * C_CASES[2][2])
P(f"- **ON delay {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s** with tolerance and temperature coefficient ({T_ON_FAST[TN]:.2f} to {T_ON_SLOW[TN]:.2f} s at nominal C304); typical {t_on_typ:.2f} s. "
  f"**OFF delay up to {T_OFF_LONG[TW]:.1f} s** ({T_OFF_LONG[TN]:.2f} s nominal; {T_OFF_CLAMP[TN]:.1f} to {T_OFF_CLAMP[TW]:.1f} s if the bus was at the clamp), typical {t_off_typ:.1f} s, never under {T_OFF_SHORT[TW]:.2f} s.")
P(f"- Against the figures in D-017 as amended (on 0.14 to 0.73 s, off 1.6 to 2.0 s, 2.2 to 2.8 s from the clamp): the fast corner and the off times agree. "
  f"The slow ON corner is {T_ON_SLOW[TW]:.2f} s here, not 0.73 s: R313 was not in the critic's netlist, and the 5 uA sink drops {EN_SINK_MAX * R313 * 1e3:.0f} mV across it. "
  f"At {VB_BOARD_MIN} V it is {T_ON_SLOW_88[TW]:.2f} s; with D305 leaking 1 uA (85 C typical, 4.1b) {t_on_hot:.2f} s. A slow ON corner only delays the pack joining the bus.")
P(f"- The earlier issue of this script took the TYPICAL 3 uA sink for its fast corner ({t_on(VB_MAX, EN_SINK_TYP, EN_R[0]):.2f} s) and no capacitor tolerance: corrected. "
  f"What it called \"0.2 to 0.6 s\" and \"1.0 to 1.6 s\" is {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s and up to {T_OFF_LONG[TW]:.1f} s.")
P(f"- After EN is reached the gate driver starts {T_DRV[0] * 1e3:.1f} to {T_DRV[2] * 1e3:.0f} ms later (typical {T_DRV[1] * 1e3:.1f} ms): 75 us + C(VCAP) x V(VCAP UVLO) / I(pump), "
  f"with {VCAP_UVLOR_RANGE[0]} / {VCAP_UVLOR_RANGE[1]} / {VCAP_UVLOR_RANGE[2]} V (p.6), {ICP[0] * 1e6:.0f} / {ICP[1] * 1e6:.0f} / {ICP[2] * 1e6:.0f} uA (p.5) and C301 +/-{C301_TOL * 100:.0f} % (formula lm74502.md section 5, p.11) [calc].")
P("- The delay on closing is deliberate: the four pins of the plug do not mate at the same instant. If the loop pins touch first with the bus live, BATA_F is at bus voltage through R303 and U301 would start; "
  f"the FETs must not be enhanced before the power pins land. The guaranteed margin is only {T_ON_FAST[TW]:.2f} s (less with DC-bias loss), not the 0.2 s stated before: window (b) of section 5.")
P("- A shorter OFF time cannot be had from this RC without losing the ON delay: both scale with C304 (critic finding 2). It is a decision, not a value change.")
P("- C304 also rides through a momentary open of the loop contacts (vibration): the FETs do not drop for an interruption shorter than "
  f"{T_OFF_SHORT[TW]:.2f} s (lowest voltage, highest sink), about a second typically.")
P("")

P("#### 4.1b D305 reverse leakage on the enable divider: does the stage still enable at the lowest pack voltage?")
P("")
P(f"D305 is reverse biased by the delay-node voltage (2 to 5 V in use, {v_en(V_TVS_CLAMP, 0):.1f} V at the bus clamp, against 100 V). Its leakage leaves the node like extra sink current: "
  f"every microamp lowers the node by {rth / 1e3:.0f} k x 1 uA = {rth * 1e-6:.2f} V [calc]. Typical leakage from `pmeg10010elr.md` section 5 and Fig. 5 (p.6, re-read on the rendered page at 1 to 10 V) [curve]; "
  f"**no maximum exists at these voltages or at 60 / 85 C**. The last row uses {IR_X:.0f} x the 85 C typical (the max / typ ratio of the only hot row in the table, 125 C at 100 V; at 25 C the ratio is 3.75): ASSUMED.")
P("")


def leak_ok(vp):
    return min(vp / rs_ - (EN_R[2] + EN_SINK_MAX * R313) * (rs_ + r9_) / (rs_ * r9_) - EN_SINK_MAX for rs_, r9_ in R_CORNERS)


lk_rows = []
for label, il in (("25 C, typ (4 nA)", D305_IR_TYP[25]), ("60 C, typ (0.1 uA, interpolated, not a datasheet value)", D305_IR_TYP[60]), ("85 C, typ (1 uA) [curve]", D305_IR_TYP[85]),
                  (f"85 C, {IR_X:.0f} x typ ({D305_IR_TYP[85] * IR_X * 1e6:.0f} uA, ASSUMED maximum)", D305_IR_TYP[85] * IR_X)):
    node = min(v_en(VB_BOARD_MIN, EN_SINK_MAX, il, rs_, r9_) for rs_, r9_ in R_CORNERS)
    pin = node - EN_SINK_MAX * R313
    pm, ph = p_min_worst(EN_R[2], EN_SINK_MAX, il), p_min_worst(EN_F[2], EN_SINK_MAX, il)
    lk_rows.append([label, f"{il * rth:.3f} V", f"{pin:.2f} V", f"{pin - EN_R[2]:+.2f} V" + ("" if pin > EN_R[2] else " **(does not enable)**"), f"{pm:.2f} V", f"{VB_BOARD_MIN - pm:+.2f} V / {VB_MIN - pm:+.2f} V", f"{ph:.2f} V"])
table(["Temperature, leakage", "Node pulled down by", f"EN pin at {VB_BOARD_MIN} V (sink 5 uA, resistors 1 % wrong way)", f"Margin to {EN_R[2]} V rising max",
       "Lowest BATA_F that enables", f"Margin at {VB_BOARD_MIN} V / at {VB_MIN} V", f"Lowest BATA_F that stays on ({EN_F[2]} V falling max)"], lk_rows)
lk88, lk92 = leak_ok(VB_BOARD_MIN), leak_ok(VB_MIN)
pm0, pm85 = p_min_worst(EN_R[2], EN_SINK_MAX, 0.0), p_min_worst(EN_R[2], EN_SINK_MAX, D305_IR_TYP[85])
P(f"- **With typical leakage the stage enables at {VB_BOARD_MIN} V at every temperature**: lowest enabling voltage {pm0:.2f} V without leakage, {pm85:.2f} V at 85 C typical, "
  f"a margin of {VB_BOARD_MIN - pm85:.1f} V ({(VB_BOARD_MIN - pm85) / VB_BOARD_MIN * 100:.0f} %) under {VB_BOARD_MIN} V with the worst sink, threshold and resistors. At 60 C and below the diode changes nothing that matters.")
P(f"- **It is not guaranteed at 85 C, because the leakage has no maximum.** The divider tolerates {lk88 * 1e6:.1f} uA of D305 leakage at {VB_BOARD_MIN} V ({lk92 * 1e6:.1f} uA at {VB_MIN} V) [calc]: "
  f"{lk88 / D305_IR_TYP[85]:.1f} times the 85 C typical. The table's own max / typ ratios are 3.75 (25 C) and {IR_X:.0f} (125 C); at {IR_X:.0f} x the stage would not enable below "
  f"{p_min_worst(EN_R[2], EN_SINK_MAX, D305_IR_TYP[85] * IR_X):.1f} V. With the typical 3 uA sink the tolerance is {(leak_ok(VB_BOARD_MIN) + EN_SINK_MAX - EN_SINK_TYP) * 1e6:.1f} uA.")
P(f"- For switching ON the divider sees the pack at rest (the FETs are off, no current in the leads), so {VB_MIN} V is the real floor; {VB_BOARD_MIN} V is what BATA_F falls to with 7.3 A flowing, "
  f"and there the falling threshold counts (last column). A hot board with a diode at {IR_X:.0f} x typical could drop the pack off the bus at the very bottom of its discharge; firmware opens the loads at 11.0 V long before (SPEC 1.5).")
P(f"- The block-file note on D305 (\"about 1 uA typ at 85 C pulls the enable divider down by under 0.3 V\") holds: {D305_IR_TYP[85] * rth:.2f} V. What it leaves out is the missing maximum. "
  "Ways to buy margin, none evaluated to a part: a clamp diode with a stated hot leakage maximum, or a lower-value divider (more standing current, section 4.8). "
  "Bench test B11 measures the lowest enabling voltage at 85 C.")
P("- C304's own leakage (X7R insulation resistance) and board leakage act the same way: NOT FOUND.")
P("")

P("#### 4.1c D305 forward drop against the EN pin's -0.3 V limit (CRITIC battery stage finding 1)")
P("")
i_rev_en, i_mis_en = (VB_MAX - 0.3) / rs, VB_MAX / R308
P(f"EN/UVLO absolute minimum: -0.3 V when V(VS) > 0 V; V(VS) when V(VS) <= 0 V (lm74502.md section 3, p.4, rendered there). Currents through D305: {i_rev_en * 1e6:.0f} uA with a reversed pack in the normal positions "
  f"((14.6 V - drop) / 440 k), up to {i_mis_en * 1e6:.0f} uA when a pack lead sits on a loop pin and only one 220 k is in the path (mis-wire table, section 9). "
  "Forward voltage: typical curves of Fig. 4 (p.6), which stop at 0.1 mA; both currents are BELOW the figure, so every value here is a straight-line extrapolation on the log axis [curve, extrapolated]. No maximum exists.")
P("")
vf_rows = []
for i_ in (i_rev_en, i_mis_en):
    vf_rows.append([f"{i_ * 1e6:.0f} uA"] + [f"{vf(i_, t):.2f} V ({'inside by' if vf(i_, t) < 0.3 else '**over by**'} {abs(0.3 - vf(i_, t)) * 1e3:.0f} mV)" for t in (85, 25, -40)]
                   + [f"{t_cross(i_):.0f} C" if t_cross(i_) is not None else "never"])
table(["Current in D305", "85 C (typ)", "25 C (typ)", "-40 C (typ)", "Drop exceeds 0.30 V below about"], vf_rows)
vfc, vfc2 = vf(i_rev_en, -40), vf(i_mis_en, -40)
t_below = R309 * C304 * math.log(vfc / 0.3)
P(f"- **Hot and at room temperature the clamp keeps the node inside -0.3 V (by {(0.3 - vf(i_mis_en, 25)) * 1e3:.0f} to {(0.3 - vf(i_rev_en, 25)) * 1e3:.0f} mV at 25 C, typical). Cold it does not: "
  f"-{vfc:.2f} to -{vfc2:.2f} V at -40 C, {(vfc - 0.3) * 1e3:.0f} to {(vfc2 - 0.3) * 1e3:.0f} mV beyond the limit; the crossing is at about {t_cross(i_rev_en):.0f} to {t_cross(i_mis_en):.0f} C** on these curves. "
  "The site is 15 C or warmer; the parts' design range is -40 C. So R313 is needed, as the block file expected.")
P(f"- **EN pin current through R313 when the drop is exceeded:** if the pin's own protection holds it at -0.3 V, (V(D305) - 0.3 V) / 10 k = {(vfc - 0.3) / R313 * 1e6:.0f} to {(vfc2 - 0.3) / R313 * 1e6:.0f} uA at -40 C [calc]; "
  f"the upper bound, were the pin to conduct from 0 V, is V(D305) / 10 k = {vfc / R313 * 1e6:.0f} to {vfc2 / R313 * 1e6:.0f} uA. If the pin does not conduct it simply sits at the node voltage, "
  f"{(vfc - 0.3) * 1e3:.0f} to {(vfc2 - 0.3) * 1e3:.0f} mV outside the table. The datasheet gives a voltage limit and no current limit for this pin: NOT FOUND. Before D305 / R313 the pin was at -4.87 V with 4.7 uF behind it and no resistance (critic finding 1).")
P("- When the limit applies at all:")
P(f"  1. Reversed pack in place: V(VS) = -14.6 V, the limit is V(VS). The node at -{vf(i_rev_en, 25):.2f} V (25 C) to -{vfc:.2f} V (-40 C) is far inside. No issue at any temperature.")
P(f"  2. Reversed pack pulled, bus live: VS returns to +14.6 V through R303 in about a millisecond; the limit becomes -0.3 V. C304 holds the node at the drop D305 had and discharges through R309: "
  f"above -0.3 V at once at 25 C; at -40 C after {t_below:.2f} s ({t_below * C_CASES[2][2]:.2f} s with C304 at its maximum) [calc]. During that time the pin current is the R313 figure above. Before the fix it was 2.9 s at up to -4.87 V.")
P(f"  3. Reversed pack pulled, bus dead: VS returns to 0 V. Read strictly, the table's row for V(VS) <= 0 then gives a limit of V(VS) = 0 V, and the node is at -{vf(i_rev_en, 25):.2f} V (25 C) decaying with {R309 * C304:.1f} s, "
  f"behind 10 k ({vf(i_rev_en, 25) / R313 * 1e6:.0f} uA at most). The table steps from -0.3 V to 0 V at V(VS) = 0; which applies to an unpowered part is not stated. Recorded as a residual, bench B1 measures the pin.")
P(f"  4. Mis-wired plug with VS positive (section 9, the three arrangements the critic marked EN RATING): the node is now clamped at -{vf(i_mis_en, 25):.2f} V (25 C) instead of -4.87 to -7.3 V, continuously while the plug is in; "
  f"cold it is -{vfc2:.2f} V behind 10 k.")
P("- A lower-drop Schottky leaks more (the V1FM10 it replaced as bootstrap diode: 50 uA max against 150 nA, D-016 F13), which 4.1b cannot afford; none was evaluated. Raising R313 lowers the pin current in proportion and costs "
  f"{EN_SINK_MAX * 1e6:.0f} uA x R313 of enable threshold (now {EN_SINK_MAX * R313 * 1e3:.0f} mV). Bench B1 / B2 record the EN pin voltage after the reversed supply is removed, warm and cold.")
P("")

P("### 4.2 Bypass (Q303 + R303)")
P("")
k = R306 / (R306 + R307)
i_rev_live = 2 * VB_MAX / R303
p_r303 = (2 * VB_MAX) ** 2 / R303
table(["Quantity", "Value", "Limit", "Share", "Source"],
      [["Q303 VGS at bus 9.2 / 14.6 / 26.0 V (clamp)", f"-{k * 9.2:.1f} / -{k * 14.6:.1f} / -{k * V_TVS_CLAMP:.1f} V", "+/-20 V", f"{k * V_TVS_CLAMP / 20 * 100:.0f} % at the clamp", "bss84l.md section 3 (p.1)"],
       ["Bus voltage at which Q303 starts to conduct", f"{Q3['vth'][0] / k:.1f} to {Q3['vth'][1] / k:.1f} V", "", "", "VGS(th) -0.9 to -2.0 V, bss84l.md section 5 (p.2)"],
       ["R303 current, reversed pack on a live 14.6 V bus", f"{i_rev_live * 1e3:.1f} mA", "130 mA (Q303)", f"{i_rev_live / Q3['i_max'] * 100:.0f} %", "[calc]; bss84l.md p.1"],
       ["R303 dissipation in that case", f"{p_r303 * 1e3:.0f} mW", f"{R303_W * 1e3:.0f} mW (1206)", f"{p_r303 / R303_W * 100:.0f} %", "[calc]; rating is the size's usual figure, part not chosen: ASSUMED"],
       ["Current available at an empty or shorted J301 pin, bus live", f"{VB_MAX / R303 * 1e3:.1f} mA", "", "", "[calc]"],
       ["Q303 VDS, bus dead, pack reversed", f"-{VB_MAX:.1f} V", "-50 V", f"{VB_MAX / Q3['v'] * 100:.0f} %", "bss84l.md p.1"],
       ["Gate divider current at 13.3 / 14.6 V", f"{ua(VB_NOM / (R306 + R307))} / {ua(VB_MAX / (R306 + R307))} uA", "", "", "[calc]"]])
P("#### 4.2a Cut-off pack recovery: U301 starting through R303 (CRITIC battery stage finding 5)")
P("")
R303_HI = R303 * (1 + RTOL) + Q3["ron"]
I_FIX = IQ_MAX + VB_MAX / (rs + R309)
K_RANGE = (1, 2, 3, 4)
P("A cut-off pack takes no current and gives none, so BATA_F = bus - (R303 + Q303) x what U301 and the enable network draw. In shutdown that is microamps. While the charge pump fills C301 the controller draws more, "
  f"and **what the pump takes from VS is not in the datasheet** (only its output, {ICP[0] * 1e6:.0f} / {ICP[1] * 1e6:.0f} / {ICP[2] * 1e6:.0f} uA at VCAP - VS = 7 V, p.5). "
  f"**ASSUMED range: supply current through R303 = {I_FIX * 1e6:.0f} uA (operating current {IQ_MAX * 1e6:.0f} uA max + enable network) + k x pump output, k from 1 to 4.** "
  "k = 1 was the earlier issue's assumption (input = output). It cannot be right at low VS: the pump has to hold VCAP 8 V or more above a 3.2 V supply (p.5), so it multiplies and takes at least 2 to 3 times its output plus losses. "
  f"R303 taken at +1 % with Q303's 10 ohm ({R303_HI:.0f} ohm). VS must stay above the POR falling threshold, {POR_FALL[2]} V max, and has to reach {POR_RISE_MAX} V to start (p.5).")
P("")
rows = []
for vb in (VB_MIN, 12.0, 14.4):
    for icp in ICP:
        cells = []
        for k_ in K_RANGE:
            vs_ = vb - R303_HI * (I_FIX + k_ * icp)
            cells.append(f"{vs_:.1f} V" if vs_ >= POR_FALL[2] else f"**{max(vs_, 0):.2f} V: under POR**")
        kmax = ((vb - POR_FALL[2]) / R303_HI - I_FIX) / icp
        rows.append([f"{vb:.1f} V", f"{icp * 1e6:.0f} uA"] + cells + [f"{kmax:.1f}"])
table(["Bus", "Pump output (min / typ / max)"] + [f"VS with k = {k_}" for k_ in K_RANGE] + ["Largest k that keeps VS above 3.1 V"], rows)
k92 = ((VB_MIN - POR_FALL[2]) / R303_HI - I_FIX) / ICP[2]
P(f"- **At a {VB_MIN} V bus the start is only shown for k up to {k92:.1f} at the pump's maximum current ({((VB_MIN - POR_FALL[2]) / R303_HI - I_FIX) / ICP[1]:.1f} at typical).** "
  f"With k = 1 VS is {VB_MIN - R303_HI * (I_FIX + ICP[2]):.1f} V; with k = 3 it would fall through the POR. At 12 V and above there is room up to k = {((12.0 - POR_FALL[2]) / R303_HI - I_FIX) / ICP[2]:.1f}. "
  "The earlier \"met in every cell\" was the k = 1 column only.")
P(f"- What a failure would look like: VS dips under the POR, the pump stops, VS recovers through R303, the pump restarts: a hiccup with the FETs off, not damage. Whether C301 keeps its charge between attempts, so that the stage gets there in steps, is NOT FOUND. "
  f"The pump may start as soon as EN is above its low-IQ threshold ({EN_SHDN[0]} to {EN_SHDN[2]} V), before the gate driver is allowed; C304 holds EN through the dip (it lasts {T_DRV[0] * 1e3:.0f} to {T_DRV[2] * 1e3:.0f} ms against a {rth * C304:.1f} s time constant).")
P(f"- When this bus voltage occurs: the pack has cut off at {VB_MIN} V on its cells and something else holds the bus (a dock pack, or the charger at the start of the day). With the charger regulating at 13.5 V or more the 12 / 14.4 V rows apply. "
  f"The {VB_MIN} V row is the case of a dock pack that is itself nearly empty.")
P(f"- Fallback if the bench shows a hiccup at {VB_MIN} V: lower R303. 2.2 k gives k up to {((VB_MIN - POR_FALL[2]) / (2.2e3 * 1.01 + 10) - I_FIX) / ICP[2]:.1f} at {VB_MIN} V and costs {(2 * VB_MAX) ** 2 / 2.2e3 * 1e3:.0f} mW with a reversed pack on a live bus "
  f"(now {p_r303 * 1e3:.0f} mW): a 2512 part or two resistors (critic finding 5). **Bench test B4 now includes a {VB_MIN} V run with VS on a scope.**")
P(f"- The enable threshold on the pack side ({p_min_worst(EN_R[2], EN_SINK_MAX):.1f} V worst, 4.1b) has to be met by BATA_F once the pump has filled C301: running, U301 draws {I_FIX * 1e6:.0f} uA and BATA_F is "
  f"{VB_MIN - R303_HI * I_FIX:.1f} V at a {VB_MIN} V bus: met.")
P("- A pack that pulls its terminal down while cut off (for example a protection IC with a pull-down) needs more: R303 can hold "
  f"{p_min_worst(EN_R[2], EN_SINK_MAX):.1f} V against a load of {(14.4 - p_min_worst(EN_R[2], EN_SINK_MAX)) / R303_HI * 1e3 - I_FIX * 1e3:.1f} mA at a 14.4 V bus, {(VB_MIN - p_min_worst(EN_R[2], EN_SINK_MAX)) / R303_HI * 1e3 - I_FIX * 1e3:.2f} mA at {VB_MIN} V [calc]. "
  "What the CU-JAS351 does is NOT FOUND (no pack datasheet): bench item B4.")
P("")

P("### 4.3 Reversed pack on a dead bus: how far the bus can be pulled")
P("")
P("With Q303 off and both FET gates held to their sources, the only paths from the bus to the reversed pack are leakages: Q302 drain to source and Q303 source to drain. "
  "They flow out of the bus and are returned by D302 (and by every load on the bus, ignored here).")
P("")
rows = []
for t, i, src in ((25, Q2["idss25"] + Q3["idss25"], "25 C maxima: 1 uA at 60 V (bsc014n06ns.md p.5) + 0.1 uA at -25 V (bss84l.md p.2)"),
                  (85, Q2["idss125"] + Q3["idss125"], "125 C maxima used at 85 C: 100 uA at 60 V + 60 uA at -50 V (over-estimate: no 85 C figure, and both are at higher voltage)"),
                  (-40, Q2["idss25"] + Q3["idss25"], "25 C maxima used at -40 C (over-estimate: no cold figure)"),
                  (-40, (Q2["idss25"] + Q3["idss25"]) / 100, "25 C maxima / 100 (ASSUMED: leakage falls by at least that from 25 to -40 C)")):
    v = vf(i, t)
    rows.append([f"{t} C", f"{ua(i)} uA", f"-{v:.2f} V", f"{PIN_LIMIT} V", "inside" if -v > PIN_LIMIT else "OUTSIDE by %.2f V" % (v + PIN_LIMIT), src])
table(["Temperature", "Leakage drawn from the bus", "BAT_BANK with D302 alone (typ)", "Pin limit", "", "Basis"], rows)
P("- The forward voltage is the TYPICAL curve of the PMEG10010ELR (pmeg10010elr.md, Fig. 4 p.6, read at 0.1 and 1 mA in battery_side.md 4.2) carried down to microamps on a straight line on the log axis: "
  "[curve, extrapolated]. No maximum exists at these currents. So this is a paper pass on typical data, to be confirmed by bench item B1.")
P(f"- With the 25 C leakage maxima held constant, the typical curve crosses -0.30 V at about {t_cross(Q2['idss25'] + Q3['idss25']):.0f} C [calc]. Real leakage falls steeply with temperature, so the true cold figure is lower than the third row; no cold leakage value exists to prove it.")
P(f"- For comparison the present stage puts 0.66 mA through the same diode: -{vf(0.66e-3, 25):.2f} V at 25 C, -{vf(0.66e-3, -40):.2f} V at -40 C (battery_side.md 4.2). "
  "The redesign cuts the current by about 600 times at 25 C; that is where the margin comes from.")
P("- Not on this path: the pack NTC lead on J101 (battery_side.md section 4.1 last row, CONCERN 4). A reversed pack can still put -14.6 V behind the 10 k NTC onto the charger TS pin. That is in B1 and is NOT solved here.")
P("")

P("### 4.4 Gate clamp (Q304, D303, R310, R311, R312, C305) and SRC against VS")
P("")
cgs = Q1["ciss"] + Q2["ciss"]                    # maxima, 14.8 nF
CISS_TYP = 5309e-12 + 6500e-12                   # typical (sqja36ep.md p.2, bsc014n06ns.md p.5)
QGD = (16e-9, 21e-9)                             # Q302 gate-drain charge typ / max at 30 V (bsc014n06ns.md p.5)
v_noclamp = VB_MAX * C303 / (C303 + cgs)
v_noclamp_live = 2 * VB_MAX * C303 / (C303 + cgs)
i_pk, i_pk_live = VB_MAX / R304, 2 * VB_MAX / R304
q_need, q_need_live = C303 * VB_MAX, C303 * 2 * VB_MAX
q_have = C305 * (VB_MAX - 0.2 - 0.3 - 0.85)
i_b_dc = (VB_MAX - 0.2 - 0.3 - 0.6) / R311      # source node about 0.2 V above BATA_F, D303 0.3 V, VBE 0.6 V
i_b0 = (VB_MAX - 0.2 - 0.3 - 0.85) / R312
P(f"- Without the clamp and without help from U301: the source node falls to about -14 V with the pack, C303 (22 nF) holds the gate side through R304, and the gates settle at "
  f"14.6 x 22 / (22 + {cgs * 1e9:.1f}) = {v_noclamp:.1f} V above the sources [calc]: both FETs on. This is finding H2 (the review had 9 V with the old FET pair). "
  f"With the bus live it is worse: an empty connector sits at +14.6 V through R303, C303 can be charged to that, the step is 29.2 V and the figure is {v_noclamp_live:.1f} V [calc], near the 20 V gate rating.")
P("- With the clamp: Q304 conducts once the source node is below about -0.9 V (D303 about 0.3 V + VBE about 0.6 V; pmeg10010elr.md Fig. 4 [curve], mmbt3904l.md VBE(sat) 0.65 to 0.85 V at 10 mA, p.2) "
  "and shorts the gates to the sources.")
P(f"- R304 is raised from 1 k to 10 k on U301 only (U601 keeps 1 k). The datasheet gives no value for this resistor (lm74502.md section 12). With 10 k, C303 can move the gate node only with a time constant of "
  f"10 k x ({C303 * 1e9:.0f} nF in series with {cgs * 1e9:.1f} nF) = {R304 * (C303 * cgs / (C303 + cgs)) * 1e6:.0f} us [calc], so while the source node is still on its way down from +14.6 V to -0.9 V "
  "(before the clamp can act; the pack discharges 0.6 uF through its leads, well under 10 us, ASSUMED) the gate hardly lags. "
  f"In normal use 10 k drops 60 uA x 10 k = 0.6 V and R304 x C303 = {R304 * C303 * 1e3:.2f} ms against a ramp of about 5 ms: the inrush formula is not affected [calc].")
P(f"- What is left during the edge is the charge coupled through the gate-drain capacitance of Q302 (its drain is held by the bus): {QGD[0] * 1e9:.0f} nC typ, {QGD[1] * 1e9:.0f} nC max for a 30 V swing (bsc014n06ns.md p.5) "
  f"into {CISS_TYP * 1e9:.1f} nF typ / {cgs * 1e9:.1f} nF max of gate capacitance: a bump of {QGD[0] / cgs:.1f} to {QGD[1] / CISS_TYP:.1f} V on the gates [calc] against a threshold of 2.1 V min at 25 C "
  "(bsc014n06ns.md p.5; lower when hot, Diagram 10 p.9). It lasts until Q304 turns on (rise time 35 ns max, mmbt3904l.md p.2). The same bump exists in TI's unmodified circuit. Bench item B2 looks at it.")
P(f"- What the clamp must carry: C303 discharging through R304, {i_pk * 1e3:.1f} mA peak with the bus dead, {i_pk_live * 1e3:.1f} mA with the bus live, falling with R304 x C303 = {R304 * C303 * 1e6:.0f} us, "
  f"{q_need * 1e9:.0f} to {q_need_live * 1e9:.0f} nC in all [calc]. Base drive: R312 + C305 give {i_b0 * 1e3:.1f} mA at the start, falling with R312 x C305 = {R312 * C305 * 1e6:.0f} us, {q_have * 1e9:.0f} nC in all [calc]. "
  f"The base current starts at {i_b0 / i_pk_live * 100:.0f} % of the largest collector current and falls more slowly, so the transistor stays saturated (hFE 70 min at 1 mA, mmbt3904l.md p.2). "
  f"The pulse network is needed: the DC feed alone ({ua((VB_MAX - 1.1) / R311)} uA through R311) could not carry the capacitor current.")
P(f"- Steady state with a reversed pack: {ua(i_b_dc)} uA through R311, of which R310 (470 k) takes about {ua(0.5 / R310)} uA and the base the rest; there is no DC load on the gate node, so no gain is needed to hold it. "
  "Normal operation: D303 is reverse biased by the source-node voltage (14.6 V, 26 V at the clamp, against 100 V), the base sits at the emitter through R310, collector to emitter is the gate drive (13.9 V max against 40 V). "
  f"Even a leaky D303 cannot reverse the base-emitter junction by more than 14.6 V x 470 k / (470 k + 4.7 M) = {VB_MAX * R310 / (R310 + R311):.1f} V against 6 V (mmbt3904l.md p.1) [calc]. "
  "Added leakage on the gate node 50 nA max (mmbt3904l.md p.2) against 40 uA of gate drive.")
i_src = i_b_dc + Q2["idss25"]
P(f"- SRC pin: with VS <= 0 the SRC pin may be at most V(VS) + 0.3 V (lm74502.md section 3, p.4). The source node sits one diode above BATA_F. Through the FET body diode alone that drop is NOT FOUND at microamps "
  f"(battery_side.md 4.1: NOT PROVEN). D304 in parallel carries the {ua(i_src)} uA (clamp base current + Q302 leakage at 25 C): {vf(i_src, 25):.2f} V at 25 C, {vf(i_src, 85):.2f} V at 85 C, {vf(i_src, -40):.2f} V at -40 C "
  f"(typ, [curve, extrapolated]). Inside 0.3 V down to about {t_cross(i_src):.0f} C on the typical curves; below that it is outside (the site is 15 C or warmer; the design range of the parts is -40 C). "
  "What U301 itself draws through SRC with VS negative is NOT FOUND. Bench item B1 measures V(SRC) - V(VS).")
P("- This is still TI's Figure 9-1 for the controller itself; the clamp only adds a second, independent way of holding the gates at the sources.")
P("")

P("### 4.5 Resistance, drop and loss in the power path")
P("")
r25, r125 = R25, R125
table(["", "FET pair, 25 C max", "FET pair, 125 C max", "Before (2 x SQJA36EP)"],
      [["Resistance", f"{r25 * 1e3:.2f} mohm", f"{r125 * 1e3:.2f} mohm", "2.48 to 3.80 mohm"],
       [f"Drop at {I_DIS} A discharge", f"{r25 * I_DIS * 1e3:.1f} mV", f"{r125 * I_DIS * 1e3:.1f} mV", f"{2.48e-3 * I_DIS * 1e3:.1f} to {3.8e-3 * I_DIS * 1e3:.1f} mV"],
       [f"Loss at {I_DIS} A", f"{r25 * I_DIS ** 2 * 1e3:.0f} mW", f"{r125 * I_DIS ** 2 * 1e3:.0f} mW", f"{2.48e-3 * I_DIS ** 2 * 1e3:.0f} to {3.8e-3 * I_DIS ** 2 * 1e3:.0f} mW"],
       [f"Drop at {I_CHG} A charge", f"{r25 * I_CHG * 1e3:.1f} mV", f"{r125 * I_CHG * 1e3:.1f} mV", ""]])
P("- SQJA36EP 1.24 mohm max at 25 C, 1.90 at 125 C (sqja36ep.md p.2); BSC014N06NS 1.45 mohm max at 25 C (p.5), 2.27 at 125 C (Diagram 9, p.9 [curve], confirmed on the rendered page; was about 2.25). "
  f"The pair is {(r25 - 2.48e-3) * 1e3:.2f} mohm higher at 25 C and {(r125 - 3.8e-3) * 1e3:.2f} mohm higher hot than before: {(r25 - 2.48e-3) * I_DIS * 1e3:.1f} to {(r125 - 3.8e-3) * I_DIS * 1e3:.1f} mV more at 7.3 A [calc]. "
  "That is the price of the 60 V rating. The fuse, leads and shunt of battery_side.md section 5 are unchanged.")
P("")

P("### 4.6 Voltage ratings")
P("")
table(["Part", "Worst voltage", "Rating", "Share", "Rule"],
      [["Q302 BSC014N06NS, reversed pack, bus live 14.6 V", "29.2 V", "60 V", f"{29.2 / 60 * 100:.0f} %", "80 %: ok"],
       ["Q302, same with the bus at the 26.0 V TVS clamp", f"{V_TVS_CLAMP + VB_MAX:.1f} V", "60 V", f"{(V_TVS_CLAMP + VB_MAX) / 60 * 100:.0f} %", "80 %: ok (the 40 V part was 102 %)"],
       ["Q301 SQJA36EP: pack present, stage off, bus at 0 V", "14.6 V", "40 V", f"{14.6 / 40 * 100:.0f} %", "ok"],
       ["Q301 / Q302 gate drive", f"{VGS_DRIVE_MAX} V", "20 V", f"{VGS_DRIVE_MAX / 20 * 100:.0f} %", "ok (lm74502.md p.15)"],
       ["Q303 BSS84L drain-source", "14.6 V", "50 V", "29 %", "ok"],
       ["Q304 MMBT3904L collector-emitter", f"{VGS_DRIVE_MAX} V", "40 V", f"{VGS_DRIVE_MAX / 40 * 100:.0f} %", "ok"],
       ["D303, D304 PMEG10010ELR reverse", "26.0 V / 14.6 V", "100 V", "26 % / 15 %", "ok"],
       ["D305 PMEG10010ELR reverse (delay node)", f"{v_en(VB_MAX, 0):.1f} V ({v_en(V_TVS_CLAMP, 0):.1f} V at the clamp)", "100 V", f"{v_en(V_TVS_CLAMP, 0):.0f} %", "ok"],
       ["C303 22 nF (X7R, now 100 V): gate node", f"{VB_MAX + VGS_DRIVE_MAX:.1f} V ({V_TVS_CLAMP + VGS_DRIVE_MAX:.1f} V with the bus at the clamp)", f"{C303_V:.0f} V", f"{(VB_MAX + VGS_DRIVE_MAX) / C303_V * 100:.0f} % ({(V_TVS_CLAMP + VGS_DRIVE_MAX) / C303_V * 100:.0f} %)", "50 % ceramic rule: ok (was 57 % / 80 % of 50 V, critic finding 8)"],
       ["C302 0.1 uF (X7R, 50 V): BATA_F", f"{VB_MAX} V ({V_TVS_CLAMP:.0f} V with the bus at the clamp and the FETs on; hot-plug edge see 4.9)", f"{C302_V:.0f} V", f"{VB_MAX / C302_V * 100:.0f} % ({V_TVS_CLAMP / C302_V * 100:.0f} %)", "50 % rule: ok in normal use, 52 % at the clamp, up to 88 % on the edge of 4.9: raise to 100 V (critic finding 3)"],
       ["C304 4.7 uF (X7R, 25 V proposed)", f"{v_en(VB_MAX, 0):.1f} V ({v_en(V_TVS_CLAMP, 0):.1f} V at the clamp); about -0.3 to -0.4 V with a reversed pack (D305)", "25 V", f"{v_en(VB_MAX, 0) / 25 * 100:.0f} %", "50 % ceramic rule: ok"],
       ["C305 47 nF (50 V)", "14.6 V, only with a reversed pack; 0 V in normal use", "50 V", "29 %", "ok"],
       ["U301 pins, reversed pack", "VS -14.6 V; EN node about -0.3 V (D305; was -4.9 V); SRC about -14.4 V; OV 0 V", "-65 V; V(VS); V(VS) + 0.3 V; V(VS) .. 65 V + V(VS)", "", "lm74502.md section 3 (p.4); EN see 4.1c; SRC see 4.4"]])
P("Static values only. The plug-in edge on BATA_F is in section 4.9 and is not covered by this table.")
P("")

P("### 4.7 Inrush")
P("")
P(f"R304 (10 k, section 4.4) + C303 22 nF from the gate node to GND (LM74502 Figure 8-2, p.12), Cdvdt = IGATE x COUT / IINRUSH. "
  f"**The bus is {C_BUS * 1e6:.0f} uF since D-016 F3** (`battery_side.md` section 6: four 35SVPF39M + four 10 uF; it was 337 uF): {IG[0] * C_BUS / C303:.2f} / {IG[1] * C_BUS / C303:.2f} / {IG[2] * C_BUS / C303:.2f} A at IGATE 40 / 60 / 77 uA [calc], "
  f"ramp {C303 * VB_MAX / IG[1] * 1e3:.1f} ms typical at 14.6 V. Under the 1 A target, on the safe side; the formula value for 1 A would now be 15 nF, and 22 nF is kept so that the clamp timing of 4.4 (R304 x C303, R312 x C305) stands (`battery_side.md` section 6 and concern 5). "
  f"The {C_VLOAD * 1e6:.1f} uF behind the load disconnect is charged later by U601 with its own C603 (3.3 nF, about 1 A), not by this stage. "
  f"C301 0.47 uF against 10 x (22 nF + {cgs * 1e9:.1f} nF) = {10 * (C303 + cgs) * 1e6:.2f} uF [calc; counting C303 is the calc's reading, as before].")
P(f"- The FETs close {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s after the plug goes in (4.1a). During that time the pack pre-charges the dead bus through the body diode of Q303 and R303 "
  f"at up to {VB_MAX / R303 * 1e3:.1f} mA (body diode limit 130 mA, bss84l.md p.2): {VB_MAX / R303 * T_ON_FAST[TW] / C_BUS:.1f} to {min(VB_MAX, VB_MAX / R303 * T_ON_SLOW[TW] / C_BUS):.1f} V on an unloaded {C_BUS * 1e6:.0f} uF bus by the time EN trips [calc, initial slope, upper bound]. Harmless, and it shortens the ramp.")
P("- The FET that takes the ramp energy when a pack meets a dead bus is still Q301 (SQJA36EP, battery_side.md section 6: 25 mJ). When a low pack meets a live bus it is Q302: "
  f"only the bus capacitors discharge into the pack, 0.5 x {C_BUS * 1e6:.0f} uF x (14.6 - 9.2)^2 = {0.5 * C_BUS * (VB_MAX - VB_MIN) ** 2 * 1e3:.1f} mJ at most [calc], against 3.05 A for 10 ms and 16.2 A for 1 ms at 14.6 V, case at 25 C (bsc014n06ns.md SOA, Diagram 3 p.7 [curve], confirmed on the rendered page 2026-11-30; the earlier reading of about 4.5 A at 10 ms was too high). The current and length of that pulse are not calculated here, so this is a comparison of sizes, not a pass.")
P("- The single-FET figure and the missing RG value remain as H2 said: the ramp must be seen on the bench (B6).")
P("")

P("### 4.8 Standing current (pack present, stage on, nothing else changed)")
P("")
i_div_typ, i_div_max, i_g_typ, i_g_max, tot_typ, tot_max = I_DIV_TYP, I_DIV_MAX, I_G_TYP, I_G_MAX, TOT_TYP, TOT_MAX
table(["Item", "Typical (13.3 V)", "Maximum (14.6 V)", "Source"],
      [["U301 operating current", f"{ua(IQ_TYP)} uA", f"{ua(IQ_MAX)} uA", "lm74502.md section 5 (p.5), at 12 V"],
       ["Enable network R305 + R308 (includes the EN pin sink)", f"{ua(i_div_typ)} uA", f"{ua(i_div_max)} uA", "[calc]"],
       ["Q303 gate divider", f"{ua(i_g_typ)} uA", f"{ua(i_g_max)} uA", "[calc]"],
       ["D302, D303, D305 (reverse biased in normal use), D304, Q303, Q304, C304 leakage at 25 C", "under 0.1 uA", "about 3 uA at 85 C (three diodes at 1 uA typ; no maximum given)", "pmeg10010elr.md section 5; bss84l.md, mmbt3904l.md p.2. NOT in the total; `idle_budget.md` carries D302, D303 and D305 as their own rows"],
       ["**Total**", f"**{ua(tot_typ)} uA**", f"**{ua(tot_max)} uA**", f"before: 45 / 65 uA. Added: {ua(tot_typ - IQ_TYP)} / {ua(tot_max - IQ_MAX)} uA"]])
P(f"- {ua(tot_max - IQ_MAX)} uA more than the old stage at worst: {(tot_max - IQ_MAX) / 1e-3 * 100:.1f} % of the 1 mA line. `state/calcs/idle_budget.py` is not edited here: its U301 line (45 / 65 uA) becomes {ua(tot_typ)} / {ua(tot_max)} uA.")
P("- D305's leakage is drawn from the pack through the 440 k feed, so it adds to the standing current by its own value (1 uA typical at 85 C) and lowers the enable node (4.1b). R313 carries only the EN pin sink and adds nothing.")
P("- The enable divider cannot be made lighter without losing the plug-mating delay: the EN pin sinks up to 5 uA with no stated minimum, which limits the source resistance, and the delay needs the settled EN voltage to be only a few times the threshold.")
P(f"- Other states: no plug, bus live: U301 in shutdown (EN at 0 V, under the 0.32 V shutdown threshold): 0.9 / 1.5 uA (lm74502.md p.5) + {ua(i_g_max)} uA divider. "
  f"Reversed pack, bus dead: {ua(I_REV_TYP)} / {ua(I_REV_MAX)} uA into VS (p.5) + {ua(i_rev_en)} uA enable network (through D305 now, R309 carries almost nothing) + {ua(i_b_dc)} uA clamp = about {(I_REV_MAX + i_rev_en + i_b_dc) * 1e3:.2f} mA out of the reversed pack, none of it through the bus. "
  f"Reversed pack, bus live: the same plus {i_rev_live * 1e3:.1f} mA through R303, taken from the bus.")
P("")

# ---------------------------------------------------------------- 4.9 hot-plug overshoot
P("### 4.9 Hot-plug overshoot on the pack side (CRITIC battery stage finding 3): what is known, what must be scoped, TVS or snubber")
P("")
P("**Known.** BATA_F carries one capacitor to ground, C302 (0.1 uF, 50 V; C301 goes to VCAP, not to ground), and no clamp: the bus TVS D301 is on the other side of the FETs. "
  "A pack is a stiff source behind its leads. Plugging it in steps BATA_F by the difference between the pack and whatever BATA_F sat at, and a step into an under-damped L-C overshoots by up to the step again. "
  f"The loop resistance without the pack is {R_LOOP[0] * 1e3:.0f} to {R_LOOP[1] * 1e3:.0f} mohm (2 x 305 mm of 20 AWG, two J301 contacts, F301: `battery_side.md` section 5).")
P("")
P(f"**Not known (NOT FOUND in the repo).** The inductance of the pack leads and of the pack itself; the pack's internal resistance (thermal.md ASSUMES {R_PACK_ASSUMED * 1e3:.0f} mohm); contact bounce; C302's capacitance under bias. "
  f"The critic's estimate of {L_LOOP_EST * 1e6:.1f} uH is used below as an illustration only [est].")
P("")
z0 = math.sqrt(L_LOOP_EST / 0.1e-6)


def over(r):
    z = r / (2 * z0)
    return math.exp(-math.pi * z / math.sqrt(1 - z * z)) if z < 1 else 0.0


ov_lo, ov_hi = over(R_LOOP[1] + R_PACK_ASSUMED), over(R_LOOP[0])
hp = [("Normal pack, bus dead (BATA_F at 0 V)", 0.0, VB_MAX, "Q301 blocks BATA_F (bus side at 0 V)", Q1["v"], lambda v: abs(v)),
      ("Normal pack, bus live (BATA_F already at the bus through R303)", VB_MAX, VB_MIN, "nothing: step is the pack-to-bus difference, 5.4 V at most", None, None),
      ("Reversed pack, bus dead (case 1)", 0.0, -VB_MAX, "Q302 blocks BATA_F (bus at 0 V)", Q2["v"], lambda v: abs(v)),
      ("**Reversed pack onto a live 14.6 V bus (case 2)**", VB_MAX, -VB_MAX, "Q302 blocks bus + |BATA_F|", Q2["v"], lambda v: VB_MAX + abs(v)),
      (f"Reversed pack with the bus at the {V_TVS_CLAMP:.0f} V clamp (two events at once)", V_TVS_CLAMP, -VB_MAX, "Q302 blocks bus + |BATA_F|", Q2["v"], lambda v: V_TVS_CLAMP + abs(v))]
rows = []
HP_ST = {}
for name, v0, v1, what, vr, fn in hp:
    step = v1 - v0
    pk_b = v1 + step
    pk_e = (v1 + step * ov_lo, v1 + step * ov_hi)
    if fn is None:
        rows.append([name, f"{step:+.1f} V", f"{pk_b:+.1f} V", f"{pk_e[0]:+.1f} to {pk_e[1]:+.1f} V", f"{abs(pk_b) / C302_V * 100:.0f} %", what, ""])
        continue
    st_b, st_e0, st_e = fn(pk_b), fn(pk_e[0]), fn(pk_e[1])
    HP_ST[name] = (st_b, st_e0, st_e, vr)
    rows.append([name, f"{step:+.1f} V", f"{pk_b:+.1f} V", f"{pk_e[0]:+.1f} to {pk_e[1]:+.1f} V", f"{abs(pk_b) / C302_V * 100:.0f} %",
                 what, f"{st_b:.1f} V = {st_b / vr * 100:.0f} % of {vr:.0f} V (bound); {st_e0:.1f} to {st_e:.1f} V = {st_e0 / vr * 100:.0f} to {st_e / vr * 100:.0f} % [est]" + (" **over the 80 % rule**" if st_e / vr > 0.8 else "")])
table(["Event", "Step on BATA_F", "Peak, undamped bound (step doubled)", f"Peak with {L_LOOP_EST * 1e6:.1f} uH [est] and {R_LOOP[0] * 1e3:.0f} to {(R_LOOP[1] + R_PACK_ASSUMED) * 1e3:.0f} mohm", "C302 at the bound (of 50 V)", "FET that sees it", "FET stress"], rows)
P(f"- With {L_LOOP_EST * 1e6:.1f} uH and 0.1 uF the loop impedance is {z0:.1f} ohm, far above its resistance: the overshoot is {ov_lo * 100:.0f} to {ov_hi * 100:.0f} % of the step and the ring is near "
  f"{1 / (2 * math.pi * math.sqrt(L_LOOP_EST * 0.1e-6)) / 1e6:.1f} MHz [calc on the estimate]. A different inductance changes the frequency, hardly the overshoot: any plausible lead is under-damped against 0.1 uF.")
E2 = HP_ST["**Reversed pack onto a live 14.6 V bus (case 2)**"]
P(f"- **So the 49 % figure for Q302 (section 4.6) is the static value only. On the plug edge of case 2 Q302 may see about {E2[1]:.0f} to {E2[2]:.0f} V of its 60 V** ({E2[1] / 60 * 100:.0f} to {E2[2] / 60 * 100:.0f} % on the estimate; the critic's 92 % used 0.12 ohm of loop resistance; bound {E2[0] / 60 * 100:.0f} %), with V(BR)DSS given at 25 C only; C302 sees 41 to 44 V of 50 V; "
  f"the gate bump of 4.4 (stated for a 30 V swing) grows with the swing. The energy is small (0.5 x 0.1 uF x 29.2 V^2 = {0.5 * 0.1e-6 * 29.2 ** 2 * 1e6:.0f} uJ) and Q302 is 100 % avalanche tested (bsc014n06ns.md section 1, p.1), so damage is unlikely; the rating claim is what is not supported.")
P("- **What must be scoped (bench B10, with B1 / B2 / B6):** BATA_F at TP301 and Q302 drain to source (TP302 to TP306) with a real CU-JAS351 on its real 305 mm leads, 100 MHz or better, probe grounded at TP305. "
  "A current-limited bench supply (0.1 A, as B1 / B2 use for safety) will not show it: its output capacitor and limit hide the edge. So the first reversed plug-in with a real pack is itself the test; do it after B1 / B2 pass on the supply, with the bus dead first.")
P("")
tv = TVS15
vbr_cold = tv["vbr"][0] * (1 - tv["tc"] * (25 + 40))
i_ring = 2 * VB_MAX / z0
vc_ring = tv["vbr"][1] + (tv["vc"] - tv["vbr"][1]) * min(1.0, i_ring / tv["ipp"])
P("**Option 1: bidirectional TVS from BATA_F to GND.** A candidate with a datasheet file already in the repo fits: **Littelfuse SMDJ15CA** (`tvs_port_smdj15ca.md`, the part on the dock ports; C224065, stock 2,328 on 2026-11-29).")
P("")
table(["Check", "Value", "Result"],
      [["Stand-off, both polarities", f"{tv['vr']:.1f} V against +/-{VB_MAX} V (p.2)", f"{tv['vr'] - VB_MAX:.1f} V of margin: does not conduct with a normal or a reversed pack"],
       ["Breakdown, minimum, cold", f"{tv['vbr'][0]} V at 25 C; {vbr_cold:.1f} V at -40 C with 0.1 %/C (p.1) [calc]", f"above {VB_MAX} V by {vbr_cold - VB_MAX:.1f} V"],
       ["Leakage at stand-off", f"{tv['ir'] * 1e6:.0f} uA max (p.2)", f"adds up to {tv['ir'] * 1e6:.0f} uA to the stage's standing current (section 4.8), drawn from the pack"],
       ["Clamp level on the ring", f"{tv['vbr'][1]} V max breakdown at 1 mA, {tv['vc']} V at {tv['ipp']:.0f} A (p.2); ring current about {i_ring:.0f} A [est] gives about {vc_ring:.1f} V on a straight line between the two points [calc]", "BATA_F held to about +/-20 V"],
       ["Q302 on the edge of case 2", f"{VB_MAX} + {vc_ring:.1f} = {VB_MAX + vc_ring:.1f} V; with the full {tv['vc']} V: {VB_MAX + tv['vc']:.1f} V", f"{(VB_MAX + vc_ring) / Q2['v'] * 100:.0f} % of 60 V ({(VB_MAX + tv['vc']) / Q2['v'] * 100:.0f} % at the rated clamp): inside the 80 % rule"],
       ["C302 on the edge", f"{vc_ring:.1f} V", f"{vc_ring / C302_V * 100:.0f} % of 50 V"],
       ["Energy", f"under 0.1 mJ per plug-in against 3 J for the rated pulse (3000 W x 1 ms, p.1)", "trivial"],
       ["Bus surge with the FETs on", f"BATA_F follows the bus; this part breaks down at {tv['vbr'][0]} to {tv['vbr'][1]} V, D301 (SMDJ16A) at 17.8 to 19.7 V (tvs_bat_smdj16a.md)", "it shares the bus surge with D301 through the 2.7 mohm FET pair: both are 3 kW parts; the bus clamp level drops slightly. To be accepted knowingly"],
       ["Failure mode", "\"Typical failure mode is short\" (p.1)", "a shorted part puts the pack across F301: the fuse opens, visible"],
       ["Cut-off pack recovery, empty connector", "R303 feeds 3.1 mA at most; 2 uA of leakage drops 9 mV", "no effect"]])
P("- Not checked: the part's capacitance (not in the notes file; it adds to C302 and lowers the ring frequency), its clamp voltage for a pulse of microseconds (the 24.4 V is a 10/1000 us figure; same reservation as on the ports, `tvs_port_smdj15ca.md` concern 2), SMC height.")
P("- A unidirectional part (for example the SMDJ16A already on the bus) must NOT be used here: it would conduct forward with a reversed pack and make the pack blow F301, which is what the stage exists to avoid.")
P("")
P("**Option 2: R-C snubber from BATA_F to GND.** A capacitor several times C302 in series with a resistor near the loop impedance damps the ring instead of clipping it. "
  f"With {L_LOOP_EST * 1e6:.1f} uH [est] and 1 uF, critical damping needs about 2 x sqrt(L / C) = {2 * math.sqrt(L_LOOP_EST / 1e-6):.1f} ohm; the critic proposed 1 uF + 1 ohm. "
  f"The capacitor sees +/-{VB_MAX} V for ever and the plug edge on top: a 100 V X7R 1 uF 0805 like C113 / C1301 (its loss under bias is NOT FOUND). The resistor takes about 0.5 x 1 uF x 29.2 V^2 = {0.5e-6 * 29.2 ** 2 * 1e3:.2f} mJ per reversed plug-in "
  f"and a peak of about {2 * VB_MAX / 1.0:.0f} A for a microsecond; no pulse rating can be checked, no part is chosen. No leakage, no threshold, nothing to wear out. "
  "**But the values cannot be fixed from the repo: they depend on the inductance that is not known.** It also puts 1 uF behind 1 ohm on the plug pin (about 14 A for a microsecond at every normal mating).")
P("")
P(f"**Recommendation (a proposal for the block file, not made here):** (1) raise C302 to a 100 V part now; (2) add the SMDJ15CA footprint from BATA_F to GND at J301, fitted, since every number it needs is in a datasheet file; "
  "(3) add an unpopulated 0805 + 0805 series pair (snubber) beside it; (4) decide after the B10 capture whether the TVS alone is enough. If neither is added, the Q302 line of the derating table has to carry \"about {E2[1] / 60 * 100:.0f} to {E2[2] / 60 * 100:.0f} % on the plug edge, estimated\" as an exception.")
P("")

# ---------------------------------------------------------------- 5. verdicts and walk
P("## 5. Verdict table, then the cases node by node")
P("")
P("Verdicts are on paper; nothing is measured. \"Windows\" are those of D-017 as amended.")
P("")
i_rev_total = I_REV_MAX + i_rev_en + i_b_dc
table(["Case", "Verdict", "What it rests on / what is not covered", "Bench"],
      [["1. Reversed pack, bus dead, plug in indefinitely", "holds on typical diode data", f"BAT_BANK about -{vf(Q2['idss25'] + Q3['idss25'], 25):.2f} V typ at 25 C against -0.3 V (4.3); SRC - VS inside 0.3 V only above about {t_cross(i_src):.0f} C (4.4); "
        "gate behaviour of U301 with VS negative is not in the datasheet, the clamp Q304 covers it", "B1 (every board)"],
       ["1a. Reversed pack removed again", "EN pin inside its limit warm; **outside by about 0.1 V for up to 0.4 s when cold**, behind 10 k", "4.1c. Before D305 / R313: -4.9 V for 2.9 s. Strict reading of the table with VS at exactly 0 V: residual", "B1, B2: EN pin after removal"],
       ["**2. Reversed pack plugged onto a live bus**", "**NOT fully covered**",
        f"Covered: a reversed plug pushed home in one movement onto a connector that has been empty for more than {T_OFF_LONG[TW]:.1f} s; Q302 then holds 29.2 V static (49 %). "
        f"**Not covered, a reversed pack meets closed FETs and only F301 and the pack's own protection act: "
        f"(a) for up to {T_OFF_LONG[TW]:.1f} s after ANY plug has left a live bus ({T_OFF_CLAMP[TN]:.1f} to {T_OFF_CLAMP[TW]:.1f} s if the bus was at the clamp), i.e. a quick battery swap; "
        f"(b) if the loop pins mate more than {T_ON_FAST[TW]:.2f} to {T_ON_FAST[TN]:.2f} s before the power pins (plus {T_DRV[0] * 1e3:.0f} to {T_DRV[2] * 1e3:.0f} ms of driver start), i.e. a plug held half-mated; "
        "(c) if a power terminal is open while the loop stays closed (backed-out terminal, broken pack lead, half-pulled plug), with no time limit.** "
        f"Also not shown: the plug edge (4.9, Q302 about {E2[1] / 60 * 100:.0f} to {E2[2] / 60 * 100:.0f} % of rating, estimated)", "B2 (every board), B7, B10"],
       ["3. Normal pack, both directions", "holds", f"{R25 * 1e3:.2f} mohm max at 25 C, {R125 * 1e3:.2f} at 125 C; gate drive 10.3 to 13.9 V", "B3"],
       ["4. Cut-off pack recovered from the bus", "on paper only, on an assumption", f"12 V bus and above: start shown for a pump taking up to {((12.0 - POR_FALL[2]) / R303_HI - I_FIX) / ICP[2]:.1f} x its output. "
        f"**At a {VB_MIN} V bus only up to {k92:.1f} x (4.2a)**: a hiccup otherwise. What the CU-JAS351 does in cut-off is NOT FOUND", f"B4, now with a {VB_MIN} V run"],
       ["5. Standing current", f"{ua(TOT_TYP)} / {ua(TOT_MAX)} uA", "4.8; diode leakages not in the total", "B5"],
       ["6. Inrush, pack onto a dead bus", "holds on the formula", f"{IG[0] * C_BUS / C303:.2f} / {IG[1] * C_BUS / C303:.2f} / {IG[2] * C_BUS / C303:.2f} A into {C_BUS * 1e6:.0f} uF; RG has no datasheet value", "B6"],
       ["7. No firmware", "holds", "no MCU pin touches the stage", ""],
       ["8. Fits the CU-JAS351", "holds with the 4-circuit plug", "connector at 91 % of its table rating: INT-003 exception (section 6 item 1)", ""],
       ["9. Plug pulled under load or charge", "stage parts hold; the contacts do not", f"FETs stay on {t_off_typ:.1f} s typ, up to {T_OFF_LONG[TW]:.1f} s: the plug always breaks the full current itself, against the maker's note (section 6 item 9)", "procedure"],
       ["10. Enable at the lowest pack voltage", f"holds with typical D305 leakage ({VB_BOARD_MIN - pm85:.1f} V of margin at {VB_BOARD_MIN} V, 85 C)", f"not guaranteed hot: tolerates {lk88 * 1e6:.1f} uA, {lk88 / D305_IR_TYP[85]:.1f} x the 85 C typical; no maximum exists (4.1b)", "B11"],
       ["11. Single-part faults", "**FAILS: eight faults remove the protection with no symptom**", "section 9, by reference to the critic's table", "B1, B2 and B7 on every board"],
       ["12. Mis-wired plug", "no high-current fault in 11 arrangements", "the three EN-rating violations are now clamped by D305 (4.1c); three arrangements still put the bus on empty power pins (section 9)", "continuity check of every plug"]])

P("**1. Reversed pack, bus dead, plug in, indefinitely.** J301.3 = -14.6 V, BATA_F = -14.6 V. U301 VS = -14.6 V: off, rated to -65 V. "
  f"The enable delay node is held at about -{vf(i_rev_en, 25):.2f} V by D305 ({ua(i_rev_en)} uA; -{vf(i_rev_en, -40):.2f} V at -40 C), allowed while VS is negative (4.1c). "
  "Q301 body diode and D304 pull HUB_RB_SRC to about -14.4 V; Q304 holds the gates there; Q302 blocks 14.6 V. Q303: bus 0 V, VGS 0 V, off. "
  f"BAT_BANK: about -{vf(Q2['idss25'] + Q3['idss25'], 25):.2f} V at 25 C by the leakage calculation (4.3), limit -0.3 V. Fuse current about {i_rev_total * 1e3:.2f} mA. Nothing dissipates more than a milliwatt. "
  "Removal: 4.1c.")
P("")
P(f"**2. Reversed pack plugged with the bus live at 14.6 V.** Before the plug: no loop, EN 0 V, FETs off, BATA_F lifted to 14.6 V through R303, the pin can give {VB_MAX / R303 * 1e3:.1f} mA. "
  f"Plug lands: BATA_F goes to -14.6 V (and rings beyond it, 4.9), VS negative, U301 off, gates clamped. Q302 holds 29.2 V static (49 % of 60 V); R303 carries {i_rev_live * 1e3:.1f} mA, {p_r303 * 1e3:.0f} mW; "
  f"the bus does not move. That is the covered sequence. The three windows of the table are not: in each of them EN is above its threshold with VS positive when the reversed pack arrives, the FETs are enhanced, "
  "and the pack is across the bank through 2.7 mohm with 29.2 V driving the loop. VS stays positive, so neither U301 nor Q304 acts. **PRT-009 is not closed by this stage; it needs Adi's written exception for the three windows or a different approach.**")
P("")
P(f"**3. Normal pack.** EN settles at {v_en(VB_NOM, EN_SINK_TYP) - EN_SINK_TYP * R313:.1f} V, U301 on, gate 10.3 to 13.9 V above the source node. Both directions conduct through {r25 * 1e3:.2f} mohm max at 25 C: {r25 * I_DIS * 1e3:.1f} mV at 7.3 A out, "
  f"{r25 * I_CHG * 1e3:.1f} mV at 5.625 A in. Q303 is on with no voltage across R303.")
P("")
P("**4. Cut-off pack, plug in, charger brings the bus up.** Pack terminal near 0 V, U301 unpowered, bus dead. Sun returns: the charger raises BAT_BANK; above 1.5 to 3.3 V Q303 turns on; R303 lifts BATA_F to the bus, or to where the pack clamps it. "
  f"EN follows after {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s; U301 starts from R303 (4.2a), ramps the gates, and the pack is on the bus through the FETs: full charge current is available. Nobody touches the board. "
  f"At a bus of 12 V or more this has margin on paper; at {VB_MIN} V it depends on the pump's supply current (4.2a).")
P("")
P(f"**5. Standing current.** {ua(tot_typ)} uA typical, {ua(tot_max)} uA maximum (4.8), against 45 / 65 uA before the redesign.")
P("")
P(f"**6. Inrush, pack onto a dead bus.** Plug in; the bus creeps up through R303 for {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s; U301 starts; gate ramp set by C303: "
  f"{IG[0] * C_BUS / C303:.2f} / {IG[1] * C_BUS / C303:.2f} / {IG[2] * C_BUS / C303:.2f} A into {C_BUS * 1e6:.0f} uF, about {C303 * VB_MAX / IG[1] * 1e3:.0f} ms (4.7).")
P("")
P("**7. No firmware.** No MCU pin touches the stage. A blank MCU changes nothing. A firmware disconnect is NOT provided: it would be one small N-FET from the delay node to GND on an MCU pin, "
  "which needs a shared net and a pin in B8; left as an option, the node has a test point (TP303).")
P("")
P("**8. CU-JAS351.** Red and black go to circuits 3 and 1 of a 4-circuit plug; a short 20 to 24 AWG wire with a terminal on each end joins circuits 2 and 4 in the same plug; the white NTC lead goes to J101 as now.")
P("")

# ---------------------------------------------------------------- 6. open
P("## 6. What this does not cover (each needs a decision or a test)")
P("")
i20_4, i20_2 = 8.0, 9.0
P(f"1. **Connector change.** J301 is Molex 39-30-1040 (4 circuits) and the pack harness gains a loop (D-017). By the maker's table a 20 AWG HCS terminal in a dual-row 4-circuit housing is rated {i20_4:.0f} A "
  f"against {i20_2:.0f} A in the 2-circuit housing (`refs/datasheets/txt/molex_ps-45750-001-001_minifit_plus_hcs.txt` p.9, wire-to-board): 7.3 A is {I_DIS / i20_4 * 100:.0f} % (7.0 A: {7.0 / i20_4 * 100:.1f} %) instead of {I_DIS / i20_2 * 100:.0f} %. "
  "The table is for all circuits powered (same page, note); here two of the four carry microamps, so the heating is that of the 2-circuit case. That is an argument, not a table pass: INT-003 needs Adi's exception either way (it was already at 81 %).")
P("2. **JP301 closed = the old weakness.** With the loop bridged on the board the stage is option C: a pack plugged onto a live bus meets enhanced FETs. Exception text if the 4-circuit plug is refused: "
  "\"PRT-009 holds for a reversed pack fitted with the bus dead, and for one fitted with the bus live only if battery A is the first source connected; the harness polarity is checked with a meter before first fitting; JP301 is closed.\"")
P("3. **A reversed pack that is also cut off.** Its terminal floats, R303 lifts it, the stage closes onto it. No current flows while the pack's protection stays open (it then blocks the bus voltage plus its cell voltage, up to about 27 V, inside the pack). "
  "If the protection re-closes, the fault current is limited only by F301 and the pack. The board cannot tell the polarity of a terminal that shows no voltage.")
P("4. **Wrong positions in the 4-circuit plug.** Section 9 (the critic's 11 arrangements). No arrangement passes more than 66 uA through the pack or closes the FETs onto a reversed pack; three enable the FETs onto empty power pins; one drains the bus at 3.1 mA for ever.")
P("5. **The NTC lead** (4.3 last bullet): belongs to block B1 (charger), still open.")
P(f"6. **The three windows of case 2** (section 5): (a) up to {T_OFF_LONG[TW]:.1f} s after any plug leaves a live bus; (b) loop pins mated more than {T_ON_FAST[TW]:.2f} s before the power pins; (c) an open power terminal with the loop closed. "
  "Exception text for Adi, if the stage is kept: \"PRT-009 holds for a reversed battery A fitted with the bus dead, and with the bus live when the plug is pushed home in one movement onto a connector that has been empty for at least 3 s. "
  "It does not hold for a plug fitted within 3 s of another being removed, for a plug held part-mated, or with a broken power lead; in those cases only the fuse F301 and the pack's own protection act. Procedure: wait 5 s between removing and fitting battery A plugs; check each harness for continuity and polarity before first use.\"")
P("7. **Dry circuit.** The loop carries about 20 uA through two tin contacts. The loop works up to tens of kilohms of contact resistance (it is in series with 440 k) and has the pack voltage across it when open; no maker figure for tin at this current was looked up: NOT FOUND.")
P(f"8. **Leakage onto the loop return with no plug** (critic finding 9): anything at bus voltage reaching HUB_PRES_B through less than about {((VB_MAX - EN_R[0]) / (EN_R[0] / R309) - R308) / 1e6:.1f} Mohm (zero sink, 1.16 V) to "
  f"{((VB_MAX - EN_R[2] - EN_SINK_MAX * R313) / ((EN_R[2] + EN_SINK_MAX * R313) / R309 + EN_SINK_MAX) - R308) / 1e6:.2f} Mohm (5 uA sink, 1.32 V) enables the stage and puts the bus on the empty pin 3 "
  "[calc: (bus - node) / (node / R309 + sink) - R308; the critic has 2.1 and 0.77 Mohm, same order]. J301.3 is the neighbour of J301.4; JP301 and TP303 are on the same nets. "
  "Layout: keep these nets away from BATA_F / BAT_BANK copper, coat the area; note for RISKS.")
P("9. **The plug always breaks the full current** (critic finding 10): the FETs open 1 to 2 s after the loop opens, so circuits 1 and 3 break up to 7.3 A DC at every unplug, against the maker's note 9 "
  "(\"CONNECTORS ARE NOT TO BE MATED AND UNMATED WHILE CIRCUITS ARE LIVE\", SD-5569-002 sheet 1; connectors.md) on terminals at 91 % of rating. Procedure and silkscreen: loads off before unplugging battery A; record with the INT-003 exception.")
P("10. **Latent single-part faults** (section 9): only a per-board test finds them.")
P("11. **Hot-plug edge** (4.9): not shown on paper; TVS or snubber footprint proposed.")
P("")

# ---------------------------------------------------------------- 7. bench
P("## 7. Bench tests")
P("")
P("**B1, B2 and B7 are PER-BOARD tests: run them on every board built, before any pack is connected to it, and again after any rework of this stage** (critic finding 6: eight single-part faults remove the protection without any symptom in normal use, "
  "so a pass on one board says nothing about the next). The others are bring-up tests on the first board.")
P("")
table(["Test", "When", "Set-up", "Pass"],
      [["**B1 reversed, bus dead**", "**every board**", "Current-limited supply (0.1 A) at -14.6 V on J301 circuits 3 / 1, loop plug fitted, nothing else powered. Scope gate-to-source of Q302 (TP304 to TP306) at the moment of connection. "
        "Then remove the supply and record the EN pin (U301 pin 1) and TP303 for 5 s. First board only: repeat at about 60 C and as cold as the bench allows",
        f"BAT_BANK above -0.30 V (expected about -{vf(Q2['idss25'] + Q3['idss25'], 25):.2f} V or less); VGS never above 1.5 V; V(SRC) - V(VS) at U301 under 0.3 V, at rest and on the edge; supply current about {i_rev_total * 1e3:.1f} mA or less; "
        f"EN pin never below -0.3 V at room temperature (expected about -{vf(i_rev_en, 25):.2f} V; cold: record the value and the time below -0.3 V, 4.1c); nothing warm after 1 h (first board)"],
       ["**B2 reversed, bus live**", "**every board**", "Second supply holds BAT_BANK at 14.6 V (2 A limit). Hot-plug the reversed supply (0.1 A limit) 20 times at normal speed, then 10 times as slowly as possible (5 + 3 on later boards). "
        "Remove it and record the EN pin as in B1. Separately, with NO supply on the power pins, bridge the two loop pins and time the FETs turning on",
        f"Bus dip under 0.1 V; reversed supply current settles at about {(i_rev_live + I_REV_MAX) * 1e3:.1f} mA; VGS shows at most a bump under 2 V shorter than 1 us, otherwise 0; Q302 drain-source 29.2 V. "
        f"Loop bridged alone: FETs on no sooner than {T_ON_FAST[TW]:.2f} s and no later than {T_ON_SLOW[TW]:.2f} s (record the time: it is window (b))"],
       ["B3 conduction", "first board", "7.3 A out, then 5.6 A in, 10 min each", f"TP301 to TP302 under {r25 * I_DIS * 1e3:.0f} mV at room temperature; FET cases under 10 C rise"],
       ["B4 cut-off pack", "first board", f"A real CU-JAS351 discharged until its protection opens. Record its terminal voltage open and into 10 k. Then raise BAT_BANK from 0 to 14.4 V with a 3 A supply, again to 12.0 V, "
        f"**and again to {VB_MIN} V, with BATA_F (= VS, TP301) and the gate on a scope**. Repeat the {VB_MIN} V run with the pack replaced by an open connector plus loop plug",
        f"U301 on within about 1 s of the bus rising; charge current flows; pack protection releases; BATA_F never under 3.1 V while the pump starts (expected {VB_MIN - R303_HI * (I_FIX + ICP[2]):.1f} V at {VB_MIN} V if the pump takes what it delivers; "
        f"a pump taking more than {k92:.1f} x its output would show as a repeated dip: record it) and at least {p_min_worst(EN_R[2], EN_SINK_MAX):.1f} V once running. If it hiccups or the pack holds its terminal down, lower R303 and repeat"],
       ["B5 standing current", "first board", "Pack side at 13.3 V, bus otherwise unloaded, ammeter in the pack lead", f"{ua(tot_max)} uA or less for the stage (subtract the other bus loads measured with JP301 open and the bus fed separately)"],
       ["B6 inrush", "first board", "Pack (or 14.6 V, 10 A supply) onto a discharged bus, current probe in the lead", f"Peak {IG[2] * C_BUS / C303 * 1.2:.1f} A or less after a {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s wait; no second peak; repeat with the bus pre-charged to 5 V"],
       ["**B7 unplug timing**", "**every board**", "Bus live from a second supply, pull the battery plug (or open the loop at JP301 / the loop plug), scope BATA_F into a 100 ohm load switched on after 3 s; time from loop open to the FETs opening (TP304 to TP306)",
        f"FETs open between {T_OFF_SHORT[TW]:.2f} and {T_OFF_LONG_R:.1f} s after the loop opens (record the time: it is window (a); a board that takes longer has a C304 / R309 fault); the pin then collapses to under 0.3 V into 100 ohm (4.7 k source)"],
       ["B8 reversed and floating", "first board", "Reversed supply behind a series diode so that it cannot sink current, bus live", "Stage closes, no current flows: record as the known limit of section 6 item 3, no pass / fail"],
       ["B9 mis-wired plug", "first board", "The three arrangements of section 9 that took EN below its limit (loop on 1-3 with - on 2; loop on 1-2 with + on 3, bus dead; loop on 2-3 with - on 1, bus live), 0.1 A supply", "EN pin not below -0.3 V at room temperature; no current above 0.1 mA from the supply"],
       ["B10 hot-plug edge", "first board, after B1 / B2", "Real CU-JAS351 on its real leads: normal plug-in onto a dead bus, then reversed onto a dead bus, then reversed onto a live bus. Scope BATA_F (TP301) and Q302 drain to source, 100 MHz or better", "Q302 drain-source under 48 V (80 % of 60 V); BATA_F within +/-40 V (C302 at 80 %). If not: fit the TVS / snubber of 4.9 and repeat"],
       ["B11 enable threshold hot", "first board", "Board at 85 C, loop plug fitted, raise the pack-side supply slowly from 5 V; note where the FETs turn on, then lower it and note where they turn off", f"On at {VB_BOARD_MIN} V or less (expected about {p_min(EN_R[1], EN_SINK_TYP, D305_IR_TYP[85]):.1f} V); off below that. A value near {VB_BOARD_MIN} V means D305 leaks several microamps (4.1b)"]])

# ---------------------------------------------------------------- 8. not found
P("## 8. NOT FOUND in the datasheets (each is covered by a bench test above, not by a number)")
P("")
P("- LM74502: what GATE does with VS negative and a capacitor from gate to GND (lm74502.md section 12; H2). Covered by the clamp and B1.")
P("- LM74502: SRC minimum and SRC current with VS <= 0 (table cell blank, p.4). B1.")
P("- LM74502: minimum EN sink current; supply current between the shutdown and UVLO thresholds; **what the charge pump draws from VS** (ASSUMED 1 to 4 times its output, 4.2a). B4.")
P("- LM74502: any current rating for the EN/UVLO pin below its voltage limit; which limit applies with V(VS) at exactly 0 V. B1.")
P("- PMEG10010ELR: forward voltage below 0.1 mA and any maximum below 0.1 A; **reverse current maximum at 2 to 15 V and at 60 / 85 C** (pmeg10010elr.md section 12). B1, B11.")
P("- BSC014N06NS and BSS84L: leakage between 25 and 125 C and at 14.6 V; BSC014N06NS threshold at 85 C (Diagram 10 not read); SQJA36EP body-diode drop at milliamps.")
P("- CU-JAS351: behaviour of the terminal in cut-off, release condition, behaviour when reversed, **lead and pack inductance, internal resistance** (no pack datasheet in the repo; RISKS R-008). B4, B8, B10.")
P("- R303, R305 to R313, C302, C304, C305: parts not chosen; ratings are the usual ones for the size (ASSUMED). C304: capacitance under DC bias, insulation resistance.")
P("- A snubber resistor's pulse rating; the SMDJ15CA's capacitance and its clamp voltage for microsecond pulses.")
P("")

# ---------------------------------------------------------------- 9. faults and mis-wires
P("## 9. Single-part faults and mis-wired plugs (by reference to the critic's tables)")
P("")
P("The tables are in `state/CRITIC/2026-11-29_battery_input_stage.md`, finding 6 (single-part faults, 16 rows) and finding 7 (mis-wired plug, 11 arrangements). They are not copied here so that there is one copy; this section says what they conclude and what D305 / R313 change.")
P("")
P("**Single-part faults (critic finding 6).** Faults that remove the reverse protection or the interlock with no symptom in normal use (the critic counts eight):")
P("")
table(["Fault", "Effect (critic's wording, shortened)", "Found by"],
      [["Q303 drain-source short", "bypass no longer gated by the bus: a reversed pack on a dead bus pulls the bus below -0.3 V", "B1 (BAT_BANK level)"],
       ["Q304 open or base-emitter short, R310 short, D303 open", "no gate clamp: 8.7 to 17.5 V gate-source with a reversed pack unless U301 holds the gate (datasheet silent)", "B1, B2 (VGS)"],
       ["R312 open or C305 open", "clamp has only its DC base drive: FETs on for milliseconds on a reversed pack", "B1, B2 (VGS on the edge)"],
       ["C304 open", "no mating delay and no hold: U301 starts 4 to 24 ms after the loop pins touch", "B2 (loop bridged alone), B7"],
       ["R309 open", "off only by the internal sink: FETs stay on 20 s or more after unplugging", "B7"],
       ["R303 short (rare)", "Q303 alone between the bus and a reversed pack", "B2 (supply current)"]])
P("Degrading or unknown, also silent: R306 open / R307 short (Q303 gate at the full bus voltage, 130 % of its rating at the clamp), R311 open, D303 short, D304 open or short, D302 open, R305 or R308 short (on-delay about 0.09 s). "
  "Safe and visible: anything that stops the FETs closing or stops the recovery. The critic's fix, taken over here: B1 and B2 on every board, plus the unplug timing B7; R309 as two resistors in parallel (a block-file change, not made).")
P("")
P("New parts since that table (my addition, NOT seen by the critic):")
P("")
table(["Fault", "Effect", "Safe?"],
      [["D305 open", "back to the state of critic finding 1: EN pin at -4.9 V after a reversed pack is removed (R313 now limits the current to 0.46 mA)", "silent; found by the EN-pin record in B1 / B2"],
       ["D305 short", "EN held at 0 V: FETs never on", "safe, visible"],
       ["D305 leaky (several uA)", "stage does not enable at low pack voltage when hot (4.1b)", "visible as a pack that drops off; B11"],
       ["R313 open", "EN pin floats: internal sink pulls it low, FETs never on", "safe, visible"],
       ["R313 short", "clamp still works; pin current no longer limited when D305's drop exceeds 0.3 V (cold)", "silent"]])
P("**Mis-wired plug (critic finding 7).** Header as drawn: right column circuits 1 (GND) and 3 (BATA_P), left column 2 (HUB_PRES_A) and 4 (HUB_PRES_B). Of the 11 wrong arrangements of the loop wire and the two pack leads:")
P("- none passes more than 66 uA through the pack, and none closes the FETs onto a reversed pack;")
P(f"- three took EN below its absolute minimum (loop on 1-3 with pack - on 2; loop on 1-2 with pack + on 3 and the bus dead; loop on 2-3 with pack - on 1). **With D305 the node is now held at about -{vf(i_mis_en, 25):.2f} V at 25 C "
  f"(-{vf(i_mis_en, -40):.2f} V at -40 C, behind R313) instead of -4.87 to -7.3 V** (4.1c). Bench B9;")
P("- three enable the FETs onto empty power pins (bus voltage on pin 3 through 2.7 mohm with no pack there), with no damage; one (loop on 1-3) lets R303 feed 3.1 mA into the loop wire for ever (45 mW, 74 mAh a day);")
P("- a 2-circuit dock plug in the right column is correct polarity with no loop (stage stays off). Whether it can enter the left column turned over is NOT FOUND (needs real parts).")
P("Kept in the build procedure: continuity and polarity check of every battery plug before first use.")
P("")

t_on_old_fast = t_on(VB_MAX, EN_SINK_TYP, EN_R[0])
out[CHANGES_AT:CHANGES_AT] = [
    "## Changes in this revision (2026-11-29, after the battery-stage critic, D-017 as amended, F-40)",
    "",
    "1. **Brought in line with `B03_hub.yaml`:** enable clamp D305 (anode GND, cathode on the delay node) and R313 10 k in series with EN; C303 is a 100 V part; "
    f"bus capacitance {C_BUS * 1e6:.0f} uF (was 337), VLOAD {C_VLOAD * 1e6:.1f} uF (`battery_side.md` section 6). Inrush is now {IG[0] * C_BUS / C303:.2f} / {IG[1] * C_BUS / C303:.2f} / {IG[2] * C_BUS / C303:.2f} A (4.7).",
    f"2. **Delays recomputed (4.1a):** fast corner with zero EN sink current, C304 +/-10 % and X7R +/-15 %, EN thresholds read on the datasheet page. ON {T_ON_FAST[TW]:.2f} to {T_ON_SLOW[TW]:.2f} s (was stated 0.2 to 0.6 s; the old fast corner used the typical sink: {t_on_old_fast:.2f} s), "
    f"OFF up to {T_OFF_LONG[TW]:.1f} s (was 1.0 to 1.6 s). The slow ON corner is {T_ON_SLOW[TW]:.2f} s, not the 0.73 s of D-017, because of R313.",
    f"3. **D305 leakage on the enable divider (4.1b):** {D305_IR_TYP[85] * rth:.2f} V at the 85 C typical; the stage enables at {VB_BOARD_MIN} V with {VB_BOARD_MIN - pm85:.1f} V of margin on typical leakage, "
    f"but tolerates only {lk88 * 1e6:.1f} uA ({lk88 / D305_IR_TYP[85]:.1f} x typical) and the datasheet gives no maximum.",
    f"4. **D305 forward drop (4.1c):** inside -0.3 V at 25 C and hot (typical, extrapolated); over it below about {t_cross(i_rev_en):.0f} to {t_cross(i_mis_en):.0f} C, by {(vfc - 0.3) * 1e3:.0f} to {(vfc2 - 0.3) * 1e3:.0f} mV at -40 C; "
    f"EN pin current through R313 then {(vfc - 0.3) / R313 * 1e6:.0f} to {(vfc2 - 0.3) / R313 * 1e6:.0f} uA (upper bound {vfc2 / R313 * 1e6:.0f} uA).",
    "5. **Verdict table (section 5) rewritten:** the reversed-pack-on-live-bus case no longer says \"pass\"; it names the three windows of D-017 that are not covered. Option table row K and section 6 item 6 follow, with exception text.",
    f"6. **Cut-off pack recovery at a {VB_MIN} V bus added (4.2a)** with the controller's supply current through R303 as an assumption range (pump taking 1 to 4 times its output): shown only up to {k92:.1f} x at the pump's maximum. Bench B4 gains a {VB_MIN} V run.",
    "7. **Section 9 added:** the critic's single-fault and mis-wired-plug tables by reference, with what D305 / R313 change. **B1, B2 and B7 are marked as per-board tests.** B9 to B11 added.",
    "8. **Hot-plug overshoot on the pack side (4.9):** what is known and what must be scoped; SMDJ15CA (datasheet file in the repo) evaluated as a bidirectional TVS on BATA_F and fits; an R-C snubber cannot be sized without the lead inductance.",
    "9. Ratings table 4.6 gains C303, C302 and D305; the driver start delay is 4 to 24 ms (critic finding 12). Standing-current totals (4.8) are unchanged.",
    "",
]
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("wrote", pathlib.Path(__file__).with_suffix(".md"), len(out), "lines")
