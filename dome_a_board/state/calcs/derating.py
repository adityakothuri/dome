#!/usr/bin/env python3
"""Derating table for the power-path parts that have a datasheet file (REL-002, INT-003). Writes derating.md.

Scope: FETs, diodes, TVS parts, inductors, sense resistors, fuses, connectors and bulk capacitors named in
state/intent/B01, B02, B03, B04, B07, B10, B12, B13 (read-only; `part:` and `ds:` fields as they stood on 2026-11-30,
after D-018 and the parts PROPOSED that day in state/OPEN_PARTS.md), plus C1403 of B14.
B12 since D-022 (2026-11-30, no 30 V converter): the rows follow calcs/starlink_direct.md sections 1 and 7.3 (what stays, goes
and changes), not the block file, which was being revised when this issue was written (2026-12-02) and was not read.

Nothing is typed from memory and nothing is estimated here:
- every RATING names a file in state/datasheets/ and the page that file cites;
- every OPERATING VALUE is copied from an existing calc (file and section). [calc] marks arithmetic done here on
  two numbers that are both in a calc (for example I^2 x R, or a ratio);
- where no calc gives the operating value the row says NOT FOUND (with a pointer if a datasheet-notes file mentions one).
This file marks no requirement as passing.
"""
import math
import pathlib

# ------------------------------------------------------------------ rules
RULES = {
    "CONN80": (0.80, "SPEC.md 1.3, connector rules: \"Size every circuit to <= 80% of the terminal's rated current at 45 C for the wire gauge used, using the manufacturer's derating table.\""),
    "I80": (0.80, "mega prompt 16.1 (not in SPEC.md): \"Current derating: connectors, fuses, inductors and FETs at <= 80% of rated current at 45 C ambient inside the box.\""),
    "V80": (0.80, "mega prompt 16.1 (not in SPEC.md): \"all other parts <= 80% of their voltage rating at worst case.\""),
    "C50": (0.50, "mega prompt 16.1 (not in SPEC.md): \"ceramic caps used at <= 50% of rated voltage after DC-bias derating\". Judged on the highest CONTINUOUS voltage; the TVS-clamp figure is in the note"),
    "P50": (0.50, "requirements.json SNS-005 (\"shunt dissipation at 15 A is <= 50% of its power rating\"), applied to every sense resistor as calcs/charger_bq25756.md section 2 does. Not in SPEC.md"),
    "B2a": (1.00, "SPEC.md 1.2, row B2: \"TVS standoff >= 1.1 x worst-case cold string Voc\". Ratio = required stand-off / actual stand-off"),
    "B2b": (1.00, "SPEC.md 1.2, row B2: \"clamp voltage <= BQ25756 VAC abs max\". Ratio = clamp / abs max"),
    "NONE": (None, "no derating rule in SPEC.md or 16.1 fits this quantity; ratio shown for information"),
}

BS = "calcs/battery_side.md"
PV = "calcs/pv_input.md"
CH = "calcs/charger_bq25756.md"
SL = "calcs/starlink_direct.md"
AO = "calcs/always_on.md"
PI = "calcs/pi_rail.md"
PS = "calcs/port_switch.md"
SP = "calcs/spares.md"
BI = "calcs/battery_input_stage.md"

# values copied from calcs, used more than once
CLAMP_PV = 87.1          # V, PV TVS at full pulse current: calcs/pv_input.md section 2
ACOV_MAX = 53.45         # V, highest steady PV voltage at which the charger still runs: calcs/charger_bq25756.md section 4b (0.1 % resistors)
CLAMP_BAT = (26.0, 27.6)  # V, battery TVS at IPP, 25 C / 85 C: calcs/battery_side.md section 2
VBUS = 14.6              # V, bus maximum: calcs/battery_side.md section 2 ("Steady state ... 14.6 V")
I_DISH = 5.00            # A, design current of the dish, 60 W at 12.0 V: calcs/starlink_direct.md section 2
I_DISH_9V2 = 6.52        # A, 60 W at 9.2 V (a bound: the dish is outside its sheet below 12 V): calcs/starlink_direct.md section 2 (9.2 V row)
P_PI_BUS = 26.9          # W, Pi input at the bus with the Pi at 5 A: calcs/starlink_direct.md section 7.4
I_LOAD_9V2 = I_DISH_9V2 + P_PI_BUS / 9.2   # A [calc], dish + Pi at 9.2 V. Was 10.9 A with the 30 V converter (calcs/battery_side.md section 1.2, not re-run)
ICHG_MAX = 8.44          # A, highest charge-current ceiling: calcs/charger_bq25756.md section 2
ILIM_MAX = 7.32          # A, highest input current limit: calcs/charger_bq25756.md section 3
RIPPLE_CHG = 5.15        # A p-p at 58 V in, 14.6 V out, slowest switching: calcs/charger_bq25756.md section 6
IPK_CHG = 10.58          # A, same row
IRMS_CHG = math.sqrt(8.0 ** 2 + RIPPLE_CHG ** 2 / 12)   # [calc] from the same row (8.00 A DC)

# ------------------------------------------------------------------ rows
# (group, refs, part, quantity, rating value, unit, rating source, operating value or None, operating source, rule, note)
R = []
A = R.append

# ---- FETs
A(("FET", "Q101, Q102 (B1 buck leg)", "BSC070N10LS5", "VDS, PV TVS at full pulse", 100, "V", "bsc070n10ls5.md section 3 (p.3, p.4)", CLAMP_PV, f"{PV} section 2", "V80",
   f"inside 80 % up to 38 A of surge ({PV} section 2: exception asked for). Steady: {ACOV_MAX} V ACOV maximum = {ACOV_MAX:.0f} % ({CH} section 4b)"))
A(("FET", "Q103, Q104 (B1 boost leg)", "BSC070N10LS5", "VDS, battery TVS clamp, hot", 100, "V", "bsc070n10ls5.md section 3 (p.3, p.4)", CLAMP_BAT[1], f"{BS} section 2 (table row Q103, Q104)", "V80", "26.0 V at 25 C = 26 %"))
A(("FET", "Q101 to Q104", "BSC070N10LS5", "drain current, highest charge ceiling", 14, "A", "bsc070n10ls5.md section 3 (p.3): 14 A at TA 25 C, RthJA 50 C/W. No 45 C figure (NOT FOUND)", ICHG_MAX, f"{CH} section 2", "I80",
   "ambient-rated figure used; junction temperatures are in calcs/thermal.md section 4.2"))
A(("FET", "Q201 (B2 reverse-polarity)", "BSC070N10LS5", "VDS, negative surge at the PV TVS clamp", 100, "V", "bsc070n10ls5.md section 3 (p.3, p.4)", CLAMP_PV, f"{PV} section 3", "V80",
   f"reversed string, steady: 52 V = 52 % ({PV} section 3)"))
A(("FET", "Q201", "BSC070N10LS5", "drain current, input limit maximum", 14, "A", "bsc070n10ls5.md section 3 (p.3)", ILIM_MAX, f"{CH} section 3", "I80", ""))
A(("FET", "Q105 (B1 FB leg)", "NX138BKVL", "VDS, FB node at the highest register code", 60, "V", "nx138bk.md section 3 (p.3)", 1.566, f"{CH} section 1", "V80", "small-signal part, listed because it is a FET in B01"))
A(("FET", "Q106 (B1 ICHG leg)", "NX138BKVL", "VDS", 60, "V", "nx138bk.md section 3 (p.3)", None, "NOT FOUND in a calc (nx138bk.md section 11 item 5, a datasheet-notes file, says <= 3.47 V on any drain)", "V80", ""))
A(("FET", "Q1002 (B10 Pi shutdown stage)", "NX138BKVL", "VDS", 60, "V", "nx138bk.md section 3 (p.3)", None, "NOT FOUND in a calc (same pointer: <= 3.47 V)", "V80", ""))
A(("FET", "Q301 (B3 input stage, battery side)", "SQJA36EP", "VDS, battery TVS clamp, hot", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{BS} section 2 (row Q301)", "V80",
   f"65 % at 25 C. With the stage off and the bus at 0 V it holds the pack voltage, 14.6 V = 36 % ({BI} section 4.6)"))
A(("FET", "Q302 (B3 input stage, bus side; D-017)", "BSC014N06NS", "VDS, reversed pack with the bank live", 60, "V", "bsc014n06ns.md section 5 (p.5): V(BR)DSS minimum", 29.2, f"{BI} section 4.6", "V80",
   "was SQJA36EP, 40 V: 73 %"))
A(("FET", "Q302", "BSC014N06NS", "VDS, reversed pack AND the bus at the full TVS clamp", 60, "V", "bsc014n06ns.md section 5 (p.5)", 40.6, f"{BI} section 4.6", "V80",
   "double event. Was 102 % of the 40 V part: this row was a FAIL in the previous issue"))
A(("FET", "Q301", "SQJA36EP", "drain current, battery A limit (7 A, D-018)", 234, "A", "sqja36ep.md section 3 (p.1): 234 A at TC 125 C (no ambient-rated figure in the file)", 7.0, f"{BS} section 5", "I80", "case-rated figure"))
A(("FET", "Q302", "BSC014N06NS", "drain current, battery A limit (7 A, D-018)", 31, "A", "bsc014n06ns.md section 3 (Table 2, p.3): 31 A at TA 25 C, RthJA 50 K/W. No 45 C figure (NOT FOUND)", 7.0, f"{BS} section 5", "I80",
   f"ambient-rated figure. Loss for the pair 143 mW at 25 C max, 221 mW at 125 C ({BI} section 4.5)"))
A(("FET", "Q301, Q302", "SQJA36EP / BSC014N06NS", "gate to source, highest gate drive", 20, "V", "sqja36ep.md section 3 (p.1): VGS +/-20 V; bsc014n06ns.md section 3 (Table 2, p.3): -20 to +20 V", 13.9, f"{BI} section 4.6", "V80",
   f"with a reversed pack the clamp Q304 holds it near 0 V; without the clamp it would be 8.7 V (bus dead) or 17.5 V (bus live) ({BI} section 4.4)"))
A(("FET", "Q303 (B3 bypass switch; D-017)", "BSS84L", "VDS, bus dead, pack reversed", 50, "V", "bss84l.md section 3 (p.1)", 14.6, f"{BI} section 4.2, section 4.6", "V80", ""))
A(("FET", "Q303", "BSS84L", "gate to source at the 26.0 V bus clamp (0.6 x bus)", 20, "V", "bss84l.md section 3 (p.1): VGS +/-20 V", 15.6, f"{BI} section 4.2", "V80",
   "2 points inside the rule, in a clamped surge only; 8.8 V = 44 % at 14.6 V. At the hot clamp (27.6 V) 0.6 x bus is 16.6 V = 83 % [calc]: not in that calc, which uses 26.0 V"))
A(("FET", "Q303", "BSS84L", "drain current, reversed pack on a live 14.6 V bus (through R303)", 0.130, "A", "bss84l.md section 3 (p.1): 130 mA at TA 25 C", 6.2e-3, f"{BI} section 4.2", "I80", "body diode 3.1 mA while a pack pre-charges a dead bus"))
A(("FET", "Q304 (B3 gate clamp; D-017)", "MMBT3904L", "collector to emitter = the FET gate drive", 40, "V", "mmbt3904l.md section 3 (p.1): VCEO", 13.9, f"{BI} section 4.4, section 4.6", "V80", "bipolar transistor, listed with the FETs of the stage"))
A(("FET", "Q304", "MMBT3904L", "reverse base-emitter voltage if D303 leaked", 6.0, "V", "mmbt3904l.md section 3 (p.1): VEBO", 1.3, f"{BI} section 4.4", "V80", ""))
A(("FET", "Q304", "MMBT3904L", "collector current, C303 discharging with the bus live (peak)", 0.200, "A", "mmbt3904l.md section 3 (p.1): IC continuous", 2.9e-3, f"{BI} section 4.4", "I80", "a pulse of about 220 us"))
A(("FET", "Q601, Q602 (B6 load disconnect)", "SQJA36EP", "VDS, battery TVS clamp, hot", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{BS} section 2 (row Q601, Q602, Q1201)", "V80", "65 % at 25 C"))
A(("FET", "Q601, Q602", "SQJA36EP", "drain current, Starlink 60 W + Pi 5 A at 9.2 V", 234, "A", "sqja36ep.md section 3 (p.1): 234 A at TC 125 C", I_LOAD_9V2, f"{SL} section 2 (9.2 V row: {I_DISH_9V2} A) + section 7.4 (Pi {P_PI_BUS} W at the bus) [calc]", "I80",
   f"PWR-023. Was 10.9 A with the 30 V converter ({BS} section 1.2, not re-run since D-022). 8.27 A at 10.5 V, 7.24 A at 12.0 V ({SL} section 7.4). Both spares at their limit would add 2 x 3.66 A (calcs/spares.md section 1)"))
A(("FET", "Q1201, Q1202 (B12 input switch)", "SQJA36EP", "VDS, battery TVS clamp", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{SL} section 3.1 and 7.3 (26.0 V = 65 %); hot figure {BS} section 2", "V80",
   "unchanged by D-022. On the output side the clamp is the output TVS D1204 (rows in the TVS table)"))
A(("FET", "Q1201, Q1202", "SQJA36EP", "drain current, dish design current (60 W at 12.0 V)", 234, "A", "sqja36ep.md section 3 (p.1): 234 A at TC 125 C", I_DISH, f"{SL} section 2, section 3.1", "I80",
   f"PWR-033. Was 7.97 A (30 V converter input at 9.2 V). {I_DISH_9V2} A = {I_DISH_9V2 / 234 * 100:.1f} % if the dish drew 60 W at 9.2 V (a bound, same section). Q1201 53 / 67 mW, Q1202 26 / 48 mW at 5.00 A ({SL} section 3.1)"))
A(("FET", "Q1001 (B10 ideal diode)", "BSC014N04LS", "VDS, highest buck output", 40, "V", "bsc014n04ls.md section 3 (Table 2, p.3)", 5.247, f"{PI} section 3 (option D)", "V80",
   f"a shorted buck high-side FET would put the bus on this rail ({PI} concern 5): that is across the Pi, not across this FET"))
A(("FET", "Q1001", "BSC014N04LS", "drain current, overcurrent limiting ends at", 32, "A", "bsc014n04ls.md section 3 (p.3): 32 A at TA 25 C, RthJA 50 K/W", 9.8, f"{PI} concern 6", "I80",
   f"5 A normal = 16 %. In body-diode conduction it dissipates 3.6 to 4.25 W ({PI} section 9): a fault state, not a rating check"))
# port FETs: BSC014N06NS, PROPOSED 2026-11-30 (state/OPEN_PARTS.md section 1, B04_ports.yaml); calcs/port_switch.md as regenerated 2026-11-30
PF = "Q401, Q402, Q431, Q432 (B4 port switches; PROPOSED 2026-11-30)"
A(("FET", PF, "BSC014N06NS", "VDS, turn-off kick on a dead short, worst loop of the table (0.25 uH, ASSUMED)", 60, "V", "bsc014n06ns.md section 5 (p.5): V(BR)DSS minimum, 25 C", 42.8, f"{PS} section 5", "V80",
   "working row (0.5 uH) 39.2 V = 65 %; TVS at 85 C 44.4 V = 74 %; against the 58.0 V of -40 C (Diagram 15, p.10, rendered) 74 %. Loop inductance is ASSUMED: bench test 1. Was 98 to 107 % of the 40 V SQJA36EP"))
A(("FET", "Q401, Q431 (bus side)", "BSC014N06NS", "VDS, reversed pack on an OFF port", 60, "V", "bsc014n06ns.md section 5 (p.5)", 29.2, f"{PS} section 7", "V80", ""))
A(("FET", "Q401, Q402, Q431, Q432", "BSC014N06NS", "drain current, port continuous", 31, "A", "bsc014n06ns.md section 3 (Table 2, p.3): 31 A at TA 25 C, RthJA 50 K/W. No 45 C figure (NOT FOUND)", 7.0, f"{PS} section 5a", "I80",
   "10.72 A at the highest hardware trip = 35 %. 111 mW per FET and 90.6 C junction on an 85 C board (same section)"))
A(("FET", "Q401, Q402, Q431, Q432", "BSC014N06NS", "gate to source, LM74502 charge pump maximum", 20, "V", "bsc014n06ns.md section 3 (Table 2, p.3): -20 to +20 V", 13.9, f"{PS} section 6a", "V80", ""))
A(("FET", "Q401, Q431", "BSC014N06NS", "pulse current in linear mode, turn-on into a shorted port (fastest corner peak, 18 us)", 170, "A", "bsc014n06ns.md section 5 (Diagram 3, p.7, confirmed on the rendered page): 100 us line at VDS 14.6 V, TC 25 C, single pulse", 16.2, f"{PS} section 6", "NONE",
   "against the line derated x 0.36 and taken at each corner's pulse length the worst corner is 25 % (11.2 A for 134 us against 45 A). Reversed pack and armed (double fault, 29.2 V): 92 % of the derated 30 V line (section 7)"))

# ---- diodes
A(("Diode", "D101 (B1 bootstrap, SW1 side)", "PMEG10010ELR", "reverse voltage, PV TVS at full pulse", 100, "V", "pmeg10010elr.md section 3 (Table 5, p.2)", CLAMP_PV, f"{PV} section 2 (\"100 V parts ... Schottkys\")", "V80",
   "same exception as the 100 V FETs: inside 80 % up to 38 A of surge"))
A(("Diode", "D102 (B1 bootstrap, SW2 side)", "PMEG10010ELR", "reverse voltage", 100, "V", "pmeg10010elr.md section 3 (p.2)", None, "NOT FOUND in a calc (the node is CHG_OUT, 26.0 / 27.6 V at the clamp in calcs/battery_side.md section 2, but D102 is not in that table)", "V80", ""))
A(("Diode", "D101, D102", "PMEG10010ELR", "average forward current (bootstrap refresh)", 1, "A", "pmeg10010elr.md section 3 (p.2): IF(AV) 1 A", None, "NOT FOUND in a calc", "NONE", ""))
A(("Diode", "D103 (DNP, across Q102)", "FSV12100V", "reverse voltage, PV TVS at full pulse", 100, "V", "fsv12100v.md section 3 (p.1)", CLAMP_PV, f"{PV} section 2", "V80", "footprint only, not fitted"))
A(("Diode", "D104 (DNP, across Q104)", "FSV12100V", "reverse voltage, battery TVS clamp, hot", 100, "V", "fsv12100v.md section 3 (p.1)", CLAMP_BAT[1], f"{BS} section 2 (row Q103, Q104: the same two nodes)", "V80", "footprint only, not fitted"))
A(("Diode", "D202 (B2 gate clamp)", "BZT52C12", "dissipation at 0.75 mA (87 V surge) x 12.7 V max", 0.370, "W", "bzt52c12.md section 3 (D p.2): 370 mW at 25 C ambient", 0.75e-3 * 12.7, f"{PV} section 3 (0.75 mA) x VZ max [calc]", "NONE",
   "runs at 0.40 to 0.75 mA, below its 5 mA test current (F-34)"))
A(("Diode", "D302 (B3 leakage return on BAT_BANK)", "PMEG10010ELR", "reverse voltage, battery TVS clamp, hot", 100, "V", "pmeg10010elr.md section 3 (p.2)", CLAMP_BAT[1], f"{BS} section 2 (row D302, D303)", "V80",
   f"forward duty with a reversed pack on a dead bus is now leakage only, 1.1 uA at 25 C ({BI} section 4.3); it was 0.66 mA with the 22 k bypass"))
A(("Diode", "D303 (B3 gate-clamp feed; D-017)", "PMEG10010ELR", "reverse voltage, source node at the bus clamp", 100, "V", "pmeg10010elr.md section 3 (p.2)", 26.0, f"{BI} section 4.6", "V80", "14.6 V in normal use"))
A(("Diode", "D305 (B3 enable clamp; added after the battery-stage critic)", "PMEG10010ELR", "reverse voltage, enable delay node at the bus clamp", 100, "V", "pmeg10010elr.md section 3 (p.2)", 8.7, f"{BI} section 4.6 (C304 row: the same node; D305 itself is not in that calc yet)", "V80",
   "4.9 V in normal use. Conducts only after a reversed pack is unplugged (B03_hub.yaml D305 note)"))
A(("Diode", "D304 (B3, across Q301; D-017)", "PMEG10010ELR", "reverse voltage, stage off with a pack fitted", 100, "V", "pmeg10010elr.md section 3 (p.2)", 14.6, f"{BI} section 4.6", "V80",
   "no reverse voltage while the stage conducts"))
A(("Diode", "D304", "PMEG10010ELR", "forward current with a reversed pack (clamp base current + Q302 leakage)", 1, "A", "pmeg10010elr.md section 3 (p.2): IF(AV) 1 A", 3.9e-6, f"{BI} section 4.4", "NONE",
   "carries no sustained current in normal use (the FET channel is in parallel). Its forward VOLTAGE is the open point: 0.21 V typ at 25 C against the 0.3 V SRC pin limit, bench test B1"))
A(("Diode", "D701 (B7 battery leg)", "PMEG10010ELR", "reverse voltage in a PV surge", 100, "V", "pmeg10010elr.md section 3 (p.2)", 71, f"{AO} section 1, section 12", "V80", "43 V steady"))
A(("Diode", "D701", "PMEG10010ELR", "forward current", 1, "A", "pmeg10010elr.md section 3 (p.2): IF(AV) 1 A", 0.067, f"{AO} section 12 (67 mA)", "NONE", ""))
A(("Diode", "D702 (B7 solar leg)", "PMEG10010ELR", "reverse voltage, battery TVS clamp", 100, "V", "pmeg10010elr.md section 3 (p.2)", 26, f"{AO} section 1", "V80", "14.6 V steady = 15 %. Surge current 0.43 A against IFSM 50 A"))
A(("Diode", "D1201 (B12 negative clamp at the dish output; PROPOSED 2026-11-30)", "SS54", "reverse voltage, TVS clamp", 40, "V", "ss54.md section 3 (p.1): VRRM", 26.0, f"{SL} section 6.2, section 7.3", "V80", f"14.6 V = 36 % in normal use; {CLAMP_BAT[1]} V hot clamp ({BS} section 2) = {CLAMP_BAT[1] / 40 * 100:.0f} % [calc]"))
A(("Diode", "D1201", "SS54", "surge current, lead kick when Q1202 opens on a short (microseconds; level ASSUMED in that calc)", 120, "A", "ss54.md section 3 (p.1): IFSM, 8.3 ms single half sine", 20, f"{SL} section 6.2 (fast-trip maximum + 5 A of overshoot, ASSUMED there)", "NONE",
   f"was 36 A for about 169 us from the 6.8 uH inductor, which is gone. No rating against pulse width in the sheet (Fig. 5, p.2, is against 60 Hz cycles). Open point is now the forward drop against the LM74910 output's -1 V: 0.55 V at 5 A, about 1.0 V typ at 20 A ({SL} section 6.2; ss54.md section 5a, rendered p.2). Bench capture B4"))
A(("Diode", "D1301, D1302 (B13 spare-output freewheel; PROPOSED 2026-11-30)", "SS54", "reverse voltage, battery TVS clamp", 40, "V", "ss54.md section 3 (p.1): VRRM", 26.0, f"{SP} section 6.1", "V80", "14.6 V = 37 % in normal use"))
A(("Diode", "D1301, D1302", "SS54", "forward current at turn-off of an inductive load (decays over up to 42 ms)", 5.0, "A", "ss54.md section 3 (p.1): average forward current; 5 A to a 75 C case, linear to zero at 150 C (Fig. 1, p.2)", 3.66, f"{SP} section 6.1", "NONE",
   "a pulse, not a continuous current. Forward drop 0.48 V typ / 0.55 V max against the TPS16630 OUT pin's -0.3 V: not met (same section). Leakage at 14.6 V: typ 3.0 mA at 100 C, no maximum"))
A(("Diode", "D1202, D1203 (B12 ADC pad clamps; PROPOSED 2026-11-30)", "BAT54HT1G", "reverse voltage in use", 30, "V", "bat54ht1g.md section 3 (p.1)", 3.46, "calcs/boost_lm5123.md section 13a (the switch part of that calc; both clamps stay, starlink_direct.md section 1)", "V80", ""))
A(("Diode", "D1202, D1203", "BAT54HT1G", "forward current in the single fault each is there for", 0.200, "A", "bat54ht1g.md section 3 (p.2): DC forward current", 2.6e-3, "calcs/boost_lm5123.md section 13a (10 k divider top)", "NONE",
   f"the limit that matters is the pad's IOVDD + 0.5 V: about 0.1 V in hand at 25 C, typical only at -40 C (same section). With the divider proposed in {SL} section 1 (27 k from SL_OUT) D1203's fault current is 1 mA (section 7.3)"))

# ---- TVS
A(("TVS", "D201 (B2 PV)", "5.0SMDJ54CA", "stand-off against 1.1 x cold Voc (57.2 V needed)", 54.0, "V", "5.0smdj54ca.md section 5 (p.3)", 57.2, f"{PV} section 2; calcs/pv_cold_voc.md", "B2a",
   "margin 1.05 at -10 C, 1.13 at Salonga: D-011 asks for the exception"))
A(("TVS", "D201 -> U101 VAC", "5.0SMDJ54CA", "clamp at full pulse against the BQ25756 abs max", 85, "V", "bq25756.md section 3 (p.6)", CLAMP_PV, f"{PV} section 2", "B2b",
   "under 85 V up to 52 A of surge at 25 C, 41 A at 85 C"))
A(("TVS", "D201", "5.0SMDJ54CA", "peak pulse current", 57.5, "A", "5.0smdj54ca.md section 5 (p.3): IPP 10/1000 us; about 52 % of that at 85 C (F-34)", None, f"NOT FOUND: the surge the board must survive is not defined ({PV} section 7 item 1)", "NONE", ""))
A(("TVS", "D301 (B3 battery bus)", "SMDJ16A", "stand-off against the bus maximum", 16.0, "V", "tvs_bat_smdj16a.md section 5 (p.2)", VBUS, f"{BS} section 2", "NONE", "1.1 x 14.6 = 16.06 V: short by 0.06 V (same section)"))
A(("TVS", "D301 -> U1001 VIN", "SMDJ16A", "clamp at IPP, hot, against the lowest IC limit on the bus (TPS56837 VIN)", 32, "V", "tps56837.md section 3 (p.4), as cited in calcs/battery_side.md section 2", CLAMP_BAT[1], f"{BS} section 2", "V80",
   "81 % at 25 C. Inside 80 % below about 82 A (hot) to 108 A of surge"))
A(("TVS", "D301", "SMDJ16A", "peak pulse current", 115.4, "A", "tvs_bat_smdj16a.md section 5 (p.2)", None, f"NOT FOUND: surge level not defined ({BS} section 8; 20 A and 50 A there are ASSUMED)", "NONE", ""))
A(("TVS", "D401, D431 (B4 ports)", "SMDJ15CA", "stand-off against the port maximum", 15.0, "V", "tvs_port_smdj15ca.md section 5 (p.2)", VBUS, f"{PS} section 5.1", "NONE", "must not conduct at -14.6 V with a reversed pack"))
A(("TVS", "D401, D431", "SMDJ15CA", "peak current when the port FETs open on a short (0.5 uH ASSUMED there)", 123.0, "A", "tvs_port_smdj15ca.md section 5 (p.2): IPP 10/1000 us", 128, f"{PS} section 5", "NONE",
   "microseconds long, so the 10/1000 us rating is not the right yardstick; 201 A with 0.25 uH. The FETs it protects are now BSC014N06NS (FET table)"))
A(("TVS", "D703 (B7 OR node)", "SMBJ58A", "stand-off against the steady OR node maximum", 58.0, "V", "smbj58a.md section 5 (p.3)", 51.7, f"{AO} section 1, section 12", "NONE", ""))
A(("TVS", "D703 -> U701 VIN", "SMBJ58A", "OR node clamp at 85 C against the LM5163 VIN rating", 100, "V", "lm5163.md section 3 (p.4), as cited in calcs/pv_input.md section 1", 79.8, f"{AO} section 1", "V80",
   "0.2 V inside the line; F-34 says the 79.8 V figure cannot be confirmed against the datasheet file's breakdown band"))
A(("TVS", "D703", "SMBJ58A", "pulse power", 600, "W", "smbj58a.md section 3 (p.2)", 32, f"{AO} section 1, section 12", "NONE", ""))
# D1204 since D-022: the output is bus voltage. calcs/starlink_direct.md sections 1 and 6.2 PROPOSE SMDJ16A (the D301 part) in place of the 36 V part.
D1204P = "D1204 (B12 dish output; PROPOSED in calcs/starlink_direct.md: SMDJ16A, not approved)"
A(("TVS", D1204P, "SMDJ16A", "stand-off against the bus maximum", 16.0, "V", "tvs_bat_smdj16a.md section 5 (p.2)", VBUS, f"{SL} section 6.2, section 7.3", "NONE",
   "same margin as D301: 1.1 x 14.6 = 16.06 V, short by 0.06 V. Was 33.7 V of the 36 V part's stand-off (94 %)"))
A(("TVS", "D1204 -> Q1201, Q1202 (as proposed)", "SMDJ16A", "clamp at IPP, hot, against the switch FETs", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{SL} section 6.2 (26.0 V = 65 %); hot figure of the same part {BS} section 2", "V80",
   f"26 % of the 100 V ceramic on SL_OUT, 37 % of the LM74910 pins' 70 V, inside the dish's 48 V input maximum ({SL} section 6.2). The two FAIL rows of the last issue (58.1 V on the 60 V boost FETs and SW pin, 97 %; on the 65 V VOUT pin, 89 %) are gone with those parts"))
A(("TVS", "D1204 -> Q1201, Q1202 (if the 36 V part of 2026-11-30 stayed)", "5.0SMDJ36A/TR13", "clamp at the rated pulse (86.1 A) against the switch FETs, now that the output is the switched bus", 40, "V", "sqja36ep.md section 3 (p.1)", 58.1, "5.0smdj36a.md section 5 (p.3) for the clamp; the case is the block file's own D1204 note of 2026-11-30 (\"reaches ... Q1201 / Q1202 (40 V) unclamped\") [calc]. Not a row of starlink_direct.md 7.3", "V80",
   f"why {SL} section 1 changes the part. Lowest breakdown 40.0 V is already 100 % of the FET rating. The row goes when the SMDJ16A is in the netlist"))
A(("TVS", D1204P, "SMDJ16A", "peak pulse current", 115.4, "A", "tvs_bat_smdj16a.md section 5 (p.2)", None, f"NOT FOUND: the surge level the dish lead must survive is not defined ({SL} section 6.2, section 9)", "NONE", ""))

# ---- inductors
A(("Inductor", "L101 (B1)", "SRP1265A-100M", "RMS current, 8.00 A DC with 5.15 A p-p ripple", 10.0, "A", "srp1265a.md section 5 (Bourns p.1): Irms, 40 C rise", IRMS_CHG, f"{CH} section 6 (58 V row) [calc: sqrt(8.00^2 + 5.15^2 / 12)]", "I80",
   f"D-016 F5 keeps the part as a Gate 1 exception. At the {ICHG_MAX} A ceiling maximum ({CH} section 2) it is {math.sqrt(ICHG_MAX**2 + RIPPLE_CHG**2/12):.2f} A [calc]"))
A(("Inductor", "L101", "SRP1265A-100M", "peak current against Isat", 15.5, "A", "srp1265a.md section 5 (p.1): Isat, 20 % drop", IPK_CHG, f"{CH} section 6", "I80", "PWR-015 asks 1.25 x: 13.2 A needed"))
A(("Inductor", "L1001 (B10)", "MWSA1004S-3R3MT", "normal worst peak against Isat", 12.8, "A", "mwsa1004s-3r3mt.md section 5 (catalogue p.8, \"Max.\" column)", 6.4, f"{PI} section 4", "I80", ""))
A(("Inductor", "L1001", "MWSA1004S-3R3MT", "FAULT peak (valley limit maximum, worst part) against Isat", 12.8, "A", "mwsa1004s-3r3mt.md section 5 (p.8)", 11.9, f"{PI} section 4, concern 10", "I80",
   "fault only. IHLP4040DZER3R3M01 passes at 63 % (same section)"))
A(("Inductor", "L1001", "MWSA1004S-3R3MT", "RMS current against the heat rating", 9.5, "A", "mwsa1004s-3r3mt.md section 5 (p.8)", 5.05, f"{PI} section 4", "I80", ""))
A(("Inductor", "L701 (B7)", "SRN6045TA-470M", "peak-limit maximum against Isat (typ)", 2.0, "A", "srn6045ta-470m.md section 5 (p.1): typical, not a minimum", 0.87, f"{AO} section 3, section 12", "I80", ""))
A(("Inductor", "L701", "SRN6045TA-470M", "RMS current against Irms (typ)", 1.6, "A", "srn6045ta-470m.md section 5 (p.1)", 0.15, f"{AO} section 3, section 12", "I80", ""))

# ---- sense resistors
A(("Sense resistor", "R501 (B5 bank shunt)", "CSS2H-2512R-1L00F", "dissipation, worst continuous 21.9 A", 5.0, "W", "css2h-2512r-1l00f.md section 3 (p.1): 5 W at a 70 C terminal", 0.480, f"{BS} section 3", "P50",
   "13.7 % of the 3.5 W left at a 100 C terminal. SNS-005 point (15 A): 225 mW = 4.5 %"))
A(("Sense resistor", "R401, R431 (B4 port shunts)", "WSL25122L000FEA", "dissipation at the highest trip, 10.7 A", 1.0, "W", "shunt_wsl2512.md section 3 (p.1): 1 W at 70 C", 0.23, f"{PS} section 3", "P50",
   "27 % / 38 % of the rating derated to an 85 / 110 C board (calcs/thermal.md section 4.2, derating curve ASSUMED there)"))
A(("Sense resistor", "R101 (B1 RAC_SNS)", "WSL25125L000FEA", "dissipation at the 7.3 A input limit", 1.0, "W", "shunt_wsl2512.md section 3 (p.1): WSL2512 family, 1 W at 70 C", 0.27, f"{CH} section 3", "P50",
   "shunt_wsl2512.md covers the WSL2512 family and is written for the 2 mohm value (B01_charger.yaml R101 note)"))
A(("Sense resistor", "R102 (B1 RBAT_SNS)", "WSL25125L000FEA", "dissipation at the ceiling maximum", 1.0, "W", "shunt_wsl2512.md section 3 (p.1)", ICHG_MAX ** 2 * 5e-3, f"{CH} section 2 [calc: {ICHG_MAX}^2 x 5 mohm]", "P50",
   "0.32 W at 8 A. Against the rating derated to a 110 C board it is 53 % at 8 A (calcs/thermal.md section 4.2: MARGINAL)"))
A(("Sense resistor", "R1201 (B12 LM74910 RSENSE; PROPOSED 2026-11-30)", "CSS2H-2512K-2L00F", "dissipation at the breaker maximum with RILIM as netlisted (24.9 k), 14.74 A", 5.0, "W", "css2h-2512k-2l00f.md section 3 (p.1, confirmed on the rendered page): 5 W at a 70 C terminal", 14.74 ** 2 * 2e-3, f"{SL} section 3.2 (24.9 k row) [calc: 14.74^2 x 2 mohm]", "P50",
   f"continuous at the dish's 5.00 A: 50 mW = 1.0 % ({SL} section 3.1). With the proposed RILIM 36.5 k / RISCP 499R: breaker maximum 10.39 A, 0.216 W = 4.3 %; fast trip 14.6 A = 8.5 % (section 7.3). Fast trip as netlisted 17.67 A: 0.62 W = 12 % [calc]"))

# ---- links and the series pulse resistor (parts PROPOSED 2026-11-30)
LINK = "css2h-2512r-1l00f.md section 3 (p.1): 5 W at a 70 C terminal"
A(("Link or series resistor", "JP101 (B1 charger output isolation link)", "CSS2H-2512R-1L00F (1 mohm strip used as a link)", "dissipation at the highest charge ceiling", 5.0, "W", LINK, ICHG_MAX ** 2 * 1e-3, f"{CH} section 2 [calc: {ICHG_MAX}^2 x 1 mohm]", "NONE", "8.4 mV"))
A(("Link or series resistor", "JP1002 (B10 Pi buck output isolation link)", "CSS2H-2512R-1L00F", "dissipation at 5 A", 5.0, "W", LINK, 0.025, f"{PI} section 2", "NONE", "5.0 to 5.1 mV in the drop budget of that section"))
A(("Link or series resistor", "JP1201 (B12 dish output isolation link; one position since D-022)", "CSS2H-2512R-1L00F", "dissipation at the dish design current, 5.00 A", 5.0, "W", LINK, I_DISH ** 2 * 1e-3, f"{SL} section 3.1 (link column), section 7.3", "NONE",
   f"was 63.5 mW at 7.97 A in the bypass position of the three-position selector; {SL} section 1 proposes a two-pad link"))
A(("Link or series resistor", "JP101, JP1002, JP1201", "CSS2H-2512R-1L00F", "current against a datasheet current rating", None, "A",
   "RATING NOT FOUND: the Bourns sheet rates this part in watts only; sqrt(5 W / 1 mohm) = 70.7 A is arithmetic, not a datasheet line (`state/OPEN_PARTS.md` section 4). The series' zero-ohm part CSS2H-2512C-000 is rated 100 A on p.1 but is not stocked", ICHG_MAX, f"{CH} section 2 (JP101, the highest of the three)", "I80",
   f"the intent asks for a datasheet current rating: 10.6 A for JP101, 6.3 A for JP1002, 10 A for JP1201 (block file of 2026-11-30, written for the bypass position; the dish current is now {I_DISH:.2f} A)"))
A(("Link or series resistor", "R701 (B7 R_PV, 47 ohm)", "CRCW120647R0FKEAHP", "single pulse, PV surge, about 1 ms", 80, "W", "crcw1206-hp.md section 5 (p.5 [curve, +/-40 %]): single pulse at 1 ms", 9, f"{AO} section 1", "NONE",
   "19 % at the low end of the reading error. Peak 20.6 V against a pulse-voltage limit of about 650 V at 1 ms (p.6, confirmed on the rendered page)"))
A(("Link or series resistor", "R701", "CRCW120647R0FKEAHP", "continuous dissipation at 20 mA", 0.75, "W", "crcw1206-hp.md section 3 (p.1): P70; 0.62 W at 85 C on the p.6 derating line", 0.019, f"{AO} section 1", "NONE", ""))

# ---- fuses
A(("Fuse", "F301 (B3 main)", "Littelfuse 0891010", "battery A limit (7 A, D-018) against the fuse re-rated at 70 C", 9.35, "A", "fuses_lowprofile.md section 2 (LPM p.1, p.2 [curve]): 10 A x 93.5 %", 7.0, f"{BS} section 1.1", "I80",
   "77 % if the fuse sits in 85 C air. Was 78 % / 80 % with the 7.3 A pack"))
A(("Fuse", "F301", "Littelfuse 0891010", "Starlink 60 W + Pi 5 A from ONE battery A pack alone at 9.2 V, same re-rating", 9.35, "A", "fuses_lowprofile.md section 2 (LPM p.1, p.2)", I_LOAD_9V2, f"{SL} section 2 (9.2 V row: {I_DISH_9V2} A) + section 7.4 (Pi {P_PI_BUS} W at the bus) [calc]", "I80",
   f"was 10.9 A = 117 % with the 30 V converter ({BS} section 1.2, not re-run). Still over the pack's own 7 A limit (D-018): the pack's protection should act first (delay NOT FOUND); R-009 stands for one pack ({SL} section 7.4). "
   f"The 9.2 V point needs a dish that still draws 60 W there (outside its sheet) and firmware that has not cut it at 12.0 V (SPEC 1.5): the hardware ladder as netlisted opens only at 8.77 to 9.82 V ({SL} section 3.4). "
   f"Same section: 8.27 A at 10.5 V = 88 %, 7.90 A at 11.0 V = 84 %, 7.24 A at 12.0 V = 77 %. With two A packs sharing, each on its own fuse, the worst split is 5.96 A at 10.5 V ({SL} section 7.4); the second input stage is not decided and has no row"))
A(("Fuse", "F301", "Littelfuse 0891010", "voltage, battery TVS clamp", 58, "V", "fuses_lowprofile.md section 2 (LPM p.1)", CLAMP_BAT[0], f"{BS} section 2", "V80", ""))
A(("Fuse", "F201 (B2 PV)", "0451010.MRL", "input current limit maximum", 10, "A", "connectors.md section 10.3 (F451 p.1, p.2). Temperature re-rating of the 451 series \"not read\" there", ILIM_MAX, f"{CH} section 3", "I80", "soldered, not field replaceable"))
A(("Fuse", "F201", "0451010.MRL", "voltage, PV TVS at full pulse", 125, "V", "connectors.md section 10.3 (F451 p.1)", CLAMP_PV, f"{PV} section 2", "V80", "52 V cold Voc = 42 %. Interrupts only 50 A at 125 V DC"))

# ---- connectors
A(("Connector", "J301 (B3 battery A; 4 circuits since D-017)", "Molex 39-30-1040, HCS 45750, 18 AWG (D-018)", "current per power circuit (two of four carry it)", 9.5, "A",
   "refs/datasheets/txt/molex_ps-45750-001-001_minifit_plus_hcs.txt p.9 (wire-to-board, 18 AWG row, dual row 4 circuits: 9.5 A, re-read for D-018), as cited in calcs/battery_side.md section 1.1. No derating for 70 C air is given", 7.0, f"{BS} section 1.1", "CONN80",
   "Was a FAIL at 91 % of 8 A with the 20 AWG leads of the previous pack. Closes D-017 point 2 (D-018 item 2). The table is for all circuits powered; here two carry microamps"))
A(("Connector", "Dock connectors, power pins (2 per pole)", "Mill-Max Maxnetic, six-pin (D-018)", "current in the better pin, worst split on the ASSUMED 10 to 25 mohm spread", 7.2, "A",
   "DECISIONS.md D-018: 7.2 A de-rated per pin (9 A at a 30 C rise). Enclosure session's figure, NOT a datasheet in this repo; no maker statement on paralleling", 5.0, f"{PS} section 3a", "CONN80",
   "pass rests on an assumed minimum pin resistance; sharing between parallel contacts needs an exception (D-018 item 7)"))
A(("Connector", "Dock connectors, power pins", "Mill-Max Maxnetic, six-pin (D-018)", "current in the remaining pin with one pin of a pole open", 7.2, "A",
   "DECISIONS.md D-018 (as the row above)", 7.0, f"{PS} section 3a", "CONN80", "97 % of the de-rated figure, 78 % of the 30 C-rise figure; not visible to the board"))
# 6 Dec 2026 (critic round 2 M4): J401 / J431 carry the dock lead current READ from trace_widths.md 2.2 (one circuit per pole;
# was the 7 A wing-protection record, which product 266 does not have: its PCM trips at 90 to 110 A, D-082)
import re as _re_dl
_mdl = _re_dl.search(r"^\| P1_PORT, P2_PORT \(dock \+ to the fuse\) \|.*\| ([0-9.]+) \| ([0-9.]+) \|$", (pathlib.Path(__file__).resolve().parent / "trace_widths.md").read_text(), _re_dl.M)
if not _mdl:
    raise SystemExit("STOP: trace_widths.md 2.2 has no dock lead row")
DOCK_LEAD_I = float(_mdl.group(1))
A(("Connector", "J401, J431 (B4 port headers)", "Molex 39-30-1020, HCS 45750, 16 AWG", "current per circuit, port continuous", 12.5, "A", "connectors.md slot 2 (HCS-PS p.9): HCS wire-to-board, 16 AWG, dual row 2 circuit", DOCK_LEAD_I, "calcs/trace_widths.md section 2.2 (dock lead)", "CONN80",
   "one circuit per pole carries the whole dock lead current (trace_widths.md 2.2: load sum up to the fuse 135 % point; D-082, critic round 2 H1). Pin order and JLC assembly of this header are open in `state/OPEN_PARTS.md`"))
A(("Diode", "D402, D432 (wing NTC input clamp)", "BAS21", "reverse voltage, NTC lead on pack + (14.6 V)", 200, "V", "bas21.md section 3 (p.3): VR", 14.6, "calcs/wing_ntc.md section 5", "V80", "fault case only; 0.3 V in normal use"))
A(("Diode", "D402, D432", "BAS21", "forward current, NTC lead at -14.6 V (reversed pack) through R417 / R447", 0.200, "A", "bas21.md section 3 (p.3): IF continuous", 3.0e-3, "calcs/wing_ntc.md section 5", "NONE",
   "leakage, not current, is this part's question: maximum at 70 C reads 1.7 uA on the rendered Fig. 2 (bas21.md section 5), wing_ntc.md section 6 used 1.2 uA"))
A(("IC pin", "U465 ADS1115 AIN0, AIN1", "ADS1115IDGSR", "analog input voltage, NTC lead on pack + (14.6 V), rail at its 3.24 V minimum", 3.54, "V", "ads1115.md section 3 (p.4): VDD + 0.3 V", 2.57, "calcs/wing_ntc.md section 5", "V80",
   "fault case only; set by a resistor divider, no diode involved. Negative fault: -0.18 V against -0.3 V (60 %). With the 3.3 V rail off the limit is 0.3 V and is exceeded at under 0.1 mA (10 mA allowed): wing_ntc.md section 5"))
A(("IC pin", "U465 ADS1115 AIN0, AIN1", "ADS1115IDGSR", "input current, NTC lead on pack + with the 3.3 V rail off (through the pin's own diode)", 10e-3, "A", "ads1115.md section 3 (p.4, confirmed on the rendered page): continuous input current, any pin except the supply pins", 91e-6, "calcs/wing_ntc.md section 5", "NONE",
   "the voltage row of the same table (0.3 V with the rail off) is exceeded in this case: stated in wing_ntc.md, a fault on top of a fault"))
A(("Connector", "J201 (B2 PV)", "Molex 39-30-1060, HCS 16 AWG, 2 of 6 circuits", "current per circuit", None, "A",
   "RATING PAGE NOT FOUND: intent B02 and D-014 say 10 A for a 2x3 housing; connectors.md has HCS rows for 16 AWG 2-circuit (12.5 A) and 4-circuit (11.5 A, HCS-PS p.9), none for 6 circuits at 16 AWG", ILIM_MAX, f"{CH} section 3", "CONN80",
   "73 % if the 10 A figure holds"))
A(("Connector", "J1001 (B10 Pi harness), +5 V circuits", "Molex 43045-1401", "current per circuit, two circuits sharing 5 A", 4.5, "A", "connectors.md slot 6 (UF3-PS p.8): 20 AWG, 24-circuit column", 2.5, f"{PI} section 2", "CONN80",
   f"{PI} section 2.1: +5 V on circuits 13, 14, GND on 4, 5, 12 (D-016 F1 rev 3), 20 AWG as D-014 (the calc had 22 AWG, 71 % of 3.5 A). GND circuits 1.67 A = 37 %. Pi-end socket rating NOT FOUND"))
A(("Connector", "J1001, +5 V circuits", "Molex 43045-1401", "current per circuit, partial short just under the buck's limit (9.8 A on two circuits)", 4.5, "A", "connectors.md slot 6 (UF3-PS p.8)", 4.9, f"{PI} section 10, section 2.1", "CONN80",
   "fault state with no time limit: nothing limits between 5 A and the valley limit. One open +5 V circuit at 5 A is 111 % (same section)"))
A(("Connector", "J1201 (B12 dish output), as netlisted on 2026-11-30: one contact per pole (option A of starlink_direct.md section 4)", "Molex 43045-0400, 20 AWG", "current per circuit, dish design current", 5.5, "A", "connectors.md slot 4 (UF3-PS p.8): 20 AWG, 6-circuit column (the 4-circuit row is not on file)", I_DISH, f"{SL} section 4 (option A), section 7.3", "CONN80",
   f"114 % of the derated 4.4 A. Was 2.2 A at 30 V = 40 %, PASS. The old bypass-position row (NOT FOUND) is gone: bus voltage on the header is now the only state. Same header on 18 AWG (option B, 6.5 A): 77 % of the maker figure, passes with 0.2 A in hand. Two contacts per pole are not counted: no Micro-Fit sharing statement on file. The dish's barrel socket, plug and cable have no current rating on file ({SL} section 9)"))
A(("Connector", "J1201, as RECOMMENDED in calcs/starlink_direct.md section 4 (option G; not approved, owner question Q1)", "Molex 39-30-1020, HCS 45750, 18 AWG", "current per circuit, dish design current", 10.5, "A", "connectors.md slot 2 (HCS-PS p.9): HCS wire-to-board, 18 AWG, dual row 2 circuit", I_DISH, f"{SL} section 4 (option G), section 7.3", "CONN80",
   f"60 % of the derated 8.4 A; 6.00 A (60 W at 10 V) = 57 %. Same part as a dock port header: the mix-up check is in {SL} section 4. Second choice E (Micro-Fit 2-circuit, 18 AWG, 8.5 A): 59 %"))
A(("Connector", "J1301, J1302 (B13 spares)", "Molex 43045-0200", "highest current limit", 7.0, "A", "connectors.md slot 5 (UF3-PS p.8): 20 AWG, 2 circuit", 3.66, f"{SP} section 1", "CONN80", "with 4.75 k: 4.13 A = 59 %"))

# ---- bulk capacitors
A(("Bulk capacitor", "C101 to C107 (B1 input)", "100SXV15M (polymer)", "voltage, PV TVS at full pulse", 100, "V", "bulk_caps.md section A1 (sxv p.2). Surge rating NOT FOUND", CLAMP_PV, f"{PV} section 2 (\"100 V parts ... capacitors\")", "V80",
   f"steady {ACOV_MAX} V = {ACOV_MAX:.0f} %"))
A(("Bulk capacitor", "C101 to C107", "100SXV15M", "ripple current", 2.35, "A", "bulk_caps.md section A1 (sxv p.2): 2350 mA rms each at or below 105 C", None, "NOT FOUND in a calc (bulk_caps.md concern 9 calls it comfortable without a number)", "NONE", ""))
A(("Bulk capacitor", "C108 to C111 (B1 input loop), C136 (DNP)", "HMK325C7475KN-TE / HMK325B7225KN-T (ceramic)", "continuous voltage, cold Voc", 100, "V", "bulk_caps.md section A2 (p.1)", 52, "calcs/pv_cold_voc.md", "C50",
   f"exception already logged there. At the ACOV maximum {ACOV_MAX} V: {ACOV_MAX:.0f} %. 87 % at the TVS clamp"))
A(("Bulk capacitor", "C122 to C125 (B1 output loop)", "CL31B106KBHNNNE (ceramic)", "continuous voltage, bus maximum", 50, "V", "cl31b106kbhnnne.md (W table; C p.27)", VBUS, f"{BS} section 2 (steady state)", "C50",
   "52 % / 55 % at the 26.0 / 27.6 V clamp"))
A(("Bulk capacitor", "C127, C137, C128, C138 (B1 output)", "35SVPF39M (polymer)", "voltage, battery TVS clamp, hot", 35, "V", "bulk_caps.md section B1 (svpf p.2). Surge rating NOT FOUND", CLAMP_BAT[1], f"{BS} section 2 (35SVPF39M row)", "V80",
   "74 % at 25 C, 42 % at 14.6 V"))
A(("Bulk capacitor", "C127, C137, C128, C138", "35SVPF39M", "ripple current", 2.8, "A", "bulk_caps.md section B1 (svpf p.2): 2800 mA rms at 100 kHz, 105 C", None, "NOT FOUND in a calc", "NONE", ""))
A(("Bulk capacitor", "one of C1209 to C1212 (B12; stays on SL_OUT at J1201, the other three go)", "HMK325C7475KN-TE (ceramic)", "continuous voltage, bus maximum", 100, "V", "bulk_caps.md section A2 (p.1)", VBUS, f"{SL} section 1, section 7.3", "C50",
   f"26 % at the 26.0 V clamp ({SL} section 6.2)"))
A(("Bulk capacitor", "C701 to C703 (B7 input)", "HMK325B7225KN-T (ceramic)", "continuous voltage, cold string on the OR node", 100, "V", "bulk_caps.md section A2 (p.1)", 52, f"{AO} section 8, section 12", "C50",
   "exception already logged there. 80 % at the OR-node clamp"))
A(("Bulk capacitor", "C707 (B7 output)", "GRM32ER71E226KE15L (ceramic)", "continuous voltage", 25, "V", "bulk_caps.md section B2 (p.1)", 3.39, f"{AO} section 12", "C50", ""))
A(("Bulk capacitor", "C1002 to C1005 (B10 output, Pi side)", "GRM32ER71E226KE15L (ceramic)", "continuous voltage, highest buck output", 25, "V", "bulk_caps.md section B2 (p.1)", 5.247, f"{PI} section 3", "C50", ""))
A(("Bulk capacitor", "C1007 to C1009, C1015, C1016 (B10 input)", "CL31B106KBHNNNE (ceramic)", "continuous voltage, bus maximum", 50, "V", "cl31b106kbhnnne.md (W table; C p.27)", VBUS, f"{BS} section 2 (steady state)", "C50",
   "52 % / 55 % at the clamp (calcs/battery_side.md section 2, buck input row)"))
A(("Bulk capacitor", "C1403 (B14 AudioMoth VBUS; PROPOSED 2026-11-30)", "10TPB150ML (tantalum-polymer)", "voltage on AM_VBUS", 10, "V", "10tpb150ml.md section 3 (p.1, confirmed on the rendered page): rated and category voltage 10 V at 105 C", None,
   "NOT FOUND in a calc (10tpb150ml.md section 11 item 1, a datasheet-notes file, says 5.3 V = 53 %; B14 has no calc file)", "V80", "not a wet electrolytic (REL-003). Damp-heat row of the sheet: leakage up to 3 x after 500 h at 60 C, 90 to 95 % RH"))

# ---- ceramics raised to 100 V after CRITIC revision M2 (generic parts: the rating is the block-file value, there is no datasheet file)
RAISED = "block-file value (generic X7R part, no file in state/datasheets/): 100 V since CRITIC 2026-11-29 revision M2, was 50 V"
A(("Small ceramic raised to 100 V", "C126, C130, C131 (B1: CHG_OUT, SRP, SRN)", "100 nF X7R 0603", "continuous voltage, bus maximum", 100, "V", RAISED + " (B01_charger.yaml)", VBUS, f"{BS} section 2 (100 V ceramics)", "C50",
   f"was 29 % of 50 V. At the clamp {CLAMP_BAT[0]:.0f} % / {CLAMP_BAT[1]:.0f} % hot (was 52 % / 55 %)"))
A(("Small ceramic raised to 100 V", "C1201 (VLOAD), C1202 (SL_CD), C1204 (SL_VIN) (B12)", "0.1 uF / 1 uF X7R", "continuous voltage, bus maximum", 100, "V", RAISED + " (B12_starlink.yaml)", VBUS, f"{BS} section 2 (100 V ceramics)", "C50",
   f"was 29 % of 50 V. At the clamp {CLAMP_BAT[0]:.0f} % / {CLAMP_BAT[1]:.0f} % hot. C1203 (charge pump, CAP to VS) went from 25 V to 50 V in the same pass: 14.1 V = 28 % by the block file's own figure, not in a calc. C1214 (the LM5123 BIAS capacitor) left this row with the converter"))
A(("Small ceramic raised to 100 V", "C1206 (U1201 gate slew capacitor) (B12)", "33 nF X7R", "continuous voltage, gate node = bus maximum + gate drive", 100, "V", RAISED + " (B12_starlink.yaml, as its 2026-11-29 status line records)", VBUS + 14.5, f"{SL} section 7.3 [calc: 14.6 V + 14.5 V]", "C50",
   "listed in that section's table; it had no row before"))
A(("Small ceramic raised to 100 V", "C1301, C1311 (VLOAD), C1302, C1312 (SP1_OUT, SP2_OUT) (B13)", "1 uF X7R 0805", "continuous voltage, bus maximum", 100, "V", RAISED + " (B13_spares.yaml)", VBUS, f"{BS} section 2 (100 V ceramics)", "C50",
   f"was 29 % of 50 V. At the clamp {CLAMP_BAT[0]:.0f} % / {CLAMP_BAT[1]:.0f} % hot"))

A(("Small ceramic raised to 100 V", "C303 (U301 Cdvdt), C603 (U601 Cdvdt) (B3 gate capacitors)", "22 nF / 2.2 nF X7R 0603", "continuous voltage, gate node = bus maximum + gate drive", 100, "V",
   "block-file value (generic X7R part, no file in state/datasheets/): 100 V since the battery-stage critic (DECISIONS D-017 as amended), was 50 V (B03_hub.yaml)", VBUS + 13.9, f"{BI} section 4.6 [calc: 14.6 V + 13.9 V gate drive]", "C50",
   f"was 57 % of 50 V: over the ceramic rule. With the bus at the clamp {CLAMP_BAT[0] + 13.9:.1f} V = {CLAMP_BAT[0] + 13.9:.0f} % (C603; 80 % of 50 V before)"))

# ------------------------------------------------------------------ parts in the eight blocks left out, and why
EXCLUDED = [
    ("PESD24VL1BA (ESD diodes proposed for the dock NTC lines)", "PROPOSED in `state/OPEN_PARTS.md` section 7 but NOT in `B04_ports.yaml` (searched 2026-11-30): no row until it is in the netlist. `pesd24vl1ba.md` has its figures"),
    ("R303 (B3 bypass resistor, 4.7 k 1206)", "part not chosen; 181 mW with a reversed pack on a live bus is 73 % of a 0.25 W rating that calcs/battery_input_stage.md section 4.2 marks ASSUMED"),
    ("C303, C304, C305, C301, C302 (B3 input-stage ceramics)", "generic parts, no datasheet file. calcs/battery_input_stage.md section 4.6: C304 4.9 V of 25 V = 19 % (8.7 V at the clamp), C305 14.6 V of 50 V = 29 %. C303 and C603 are in the 100 V group above"),
    ("JP301 (B3 plug-loop solder jumper), R305 to R312", "signal parts, microamps"),
    ("C704 (LM5163 bootstrap, GRM1555C1H222JA01D, 2.2 nF 50 V C0G)", "part chosen (`grm1555c1h222ja01.md`); its operating voltage is not in a calc (that notes file points to the LM5163 VCC level), so no row"),
    ("J101 (NTC header)", "signal connector, not in the power path"),
]

# ------------------------------------------------------------------ output


def fmt(v, unit):
    if v is None:
        return "NOT FOUND"
    if unit == "W" and v < 0.1:
        return f"{v*1e3:.1f} mW"
    return f"{v:.3g} {unit}" if v < 100 else f"{v:.0f} {unit}"


L = ["# Derating table: power-path parts with a datasheet file (REL-002, INT-003)\n",
     "Generated by `state/calcs/derating.py`. Do not edit by hand. Status: PROPOSED for Gate 1; no requirement is marked passing here.\n",
     "Scope: FETs, diodes, TVS parts, inductors, sense resistors, links, fuses, connectors and bulk capacitors named in `state/intent/B01`, `B02`, `B03`, `B04`, `B07`, `B10`, `B12`, `B13`, and C1403 of `B14` "
     "(read-only, as they stood on 2026-11-30) whose part has a file in `state/datasheets/`. **B12 is the exception since D-022:** its rows follow `calcs/starlink_direct.md` sections 1 and 7.3, "
     "because the block file was being revised when this issue was written and was not read. Ratings name the datasheet-notes file and the datasheet page it cites. "
     "Operating values are copied from the calc named beside them; [calc] marks arithmetic done here on numbers that are both in that calc. "
     "**Nothing is estimated: where no calc gives the operating value the row says NOT FOUND.**\n",
     "@@CHANGES@@",
     "## Rules used\n",
     "`state/SPEC.md` was searched for \"derat\", \"80 %\" and \"80%\". **It states one derating rule, for connectors (section 1.3), and the two TVS conditions in row B2 of section 1.2.** "
     "The voltage, current and ceramic rules that REL-002 points to (\"per 16.1\") are in `design/DOME_A_PCB_MEGA_PROMPT.md` section 16.1 and are repeated in `state/datasheets/_BRIEF.md`; "
     "SPEC.md is a frozen copy of section 1 only and does not contain them. They are quoted here from 16.1 and marked as such.\n",
     "| Code | Limit | Rule, quoted, and where it is written |", "|---|---|---|"]
for k, (thr, txt) in RULES.items():
    L.append(f"| {k} | {'-' if thr is None else f'{thr*100:.0f} %'} | {txt} |")
L += ["",
      "Conventions: the 80 % voltage rule is applied \"at worst case\" as written, so it includes the TVS clamp at full pulse current. The ceramic 50 % rule is applied to the highest continuous voltage. "
      "FET current ratings are the ambient-rated figure where the datasheet file has one, otherwise the case-rated one (said in the row); junction temperatures are in `calcs/thermal.md` section 4.2, not here. "
      "Verdicts: PASS, FAIL, NOT FOUND (rating page or operating value missing), NO RULE (ratio for information).\n"]

fails, missing, norule = [], [], 0
for grp in ("FET", "Diode", "TVS", "Inductor", "Sense resistor", "Link or series resistor", "Fuse", "Connector", "IC pin", "Bulk capacitor", "Small ceramic raised to 100 V"):
    L += [f"## {grp}s\n" if not grp.startswith("Small") else "## Small ceramics raised to 100 V (CRITIC revision M2)\n", "| Ref | Part | Quantity | Rating (file, page) | Worst-case operating value (calc, section) | Ratio | Rule | Verdict | Note |", "|---|---|---|---|---|---|---|---|---|"]
    for g, refs, part, qty, rate, unit, rsrc, op, osrc, rule, note in R:
        if g != grp:
            continue
        thr = RULES[rule][0]
        if rate is None or op is None:
            ratio, verdict = "-", "NOT FOUND"
            missing.append((refs, part, qty, rsrc if rate is None else osrc))
        else:
            x = op / rate
            ratio = f"{x*100:.1f} %" if x < 0.1 else f"{x*100:.0f} %"
            if thr is None:
                verdict = "NO RULE"
                norule += 1
            elif x > thr:
                verdict = "**FAIL**"
                fails.append((refs, part, qty, fmt(op, unit), fmt(rate, unit), ratio, rule, osrc, note))
            else:
                verdict = "PASS"
        rtxt = (fmt(rate, unit) + ". " if rate is not None else "") + rsrc
        otxt = (fmt(op, unit) + ". " if op is not None else "") + osrc
        L.append(f"| {refs} | {part} | {qty} | {rtxt} | {otxt} | {ratio} | {rule} | {verdict} | {note} |")
    L.append("")

L += ["## Parts in these blocks that are not in the table\n", "| Parts | Why |", "|---|---|"]
for a, b in EXCLUDED:
    L.append(f"| {a} | {b} |")
L += ["",
      "`ds:` fields: no `ds: MISSING` and no `part: TBD` is left in the blocks read (B01, B02, B03, B04, B07, B10, B12, B13, B14; searched 2026-11-30). "
      "The parts added in this revision are PROPOSED (`state/OPEN_PARTS.md`), not approved.\n",
      f"## FAIL rows ({len(fails)})\n"]
L += ["| # | Ref | Part | Quantity | Operating value | Rating | Ratio | Rule, limit | Source of the operating value | Note |", "|---|---|---|---|---|---|---|---|---|---|"]
for i, (refs, part, qty, op, rate, ratio, rule, osrc, note) in enumerate(fails, 1):
    L.append(f"| {i} | {refs} | {part} | {qty} | {op} | {rate} | **{ratio}** | {rule}, {RULES[rule][0]*100:.0f} % | {osrc} | {note[0].upper() + note[1:] if note else ''} |")
L += ["", f"## NOT FOUND rows ({len(missing)})\n"]
for i, (refs, part, qty, src) in enumerate(missing, 1):
    L.append(f"{i}. **{refs}, {part}:** {qty}. {src}.")
n_rows = len(R)
n_pass = n_rows - len(fails) - len(missing) - norule
PREV = dict(rows=130, p=78, f=17, nf=13, nr=22)    # previous issue of derating.md (2026-11-30, parts PROPOSED that day), its "Counts" section
L[L.index("@@CHANGES@@")] = "\n".join([
    "## Changes in this revision (2026-12-02: D-022, the Starlink Mini runs from the battery bus, no 30 V converter)\n",
    "Source for every B12 change: `calcs/starlink_direct.md` sections 1 (what stays, goes, changes) and 7.3 (the derating rows). That file is a calculation and a PROPOSAL; where a row depends on a part or value it proposes, the row says so. "
    "No row is added for the second battery A input stage or for a pack-isolation circuit (D-021 item 4, D-024: not decided).\n",
    "1. **Rows removed, 14, all for parts that leave the board:** Q1203 / Q1204 (3 rows), L1201 (2), R1212 (1), C1213 (2), C1226 to C1233 (1), C1234 / C1235 (2); "
    "the two D1204 clamp rows against the boost FETs, the LM5123 SW pin (97 %, FAIL) and its VOUT pin (89 %, FAIL), which compared the TVS with parts that no longer exist; "
    "the J1201 bypass-position row (NOT FOUND): bus voltage on the header is now the only state.",
    f"2. **Rows re-stated at the dish current:** Q1201 / Q1202 drain current {I_DISH:.2f} A (was 7.97 A); JP1201 one position, {I_DISH**2*1e-3*1e3:.0f} mW (was 63.5 mW in bypass); "
    "R1201 kept at the breaker maximum of the netlisted RILIM (14.74 A, 8.7 %), with the proposed setting in the note; D1201 surge 20 A (ASSUMED in the source calc; was 36 A from the inductor); "
    "C1209 to C1212 becomes the one ceramic that stays; C1214 leaves the 100 V ceramics row.",
    f"3. **Load rows that included the converter's loss:** Q601 / Q602 and F301 used 10.9 A (66 W through the converter + Pi at 9.2 V, `battery_side.md` 1.2, which is not re-run). They now use {I_LOAD_9V2:.2f} A = 60 W + Pi at the same 9.2 V "
    f"[calc from `starlink_direct.md` sections 2 and 7.4]. **F301 is still a FAIL: {I_LOAD_9V2 / 9.35 * 100:.0f} % (was 117 %).** The voltage point was not moved up to make it pass; the row's note gives the figures at 10.5, 11.0 and 12.0 V.",
    "4. **J1201 is now a FAIL as netlisted:** 5.00 A on one 20 AWG Micro-Fit contact is 91 % of the maker's 5.5 A (114 % of the derated figure; was 2.2 A, 40 %). A second row shows the header that `starlink_direct.md` section 4 recommends (Mini-Fit Jr 2-circuit, HCS, 18 AWG: 48 %, PASS). The choice is the owner's (its question Q1).",
    "5. **D1204:** rows for the SMDJ16A that `starlink_direct.md` proposes (stand-off, no rule; clamp against the 40 V switch FETs, 69 % hot, PASS; peak pulse current, NOT FOUND as before). "
    "One more row shows the 36 V part of 2026-11-30 if it were left on an output that is now the switched bus: 58.1 V against the 40 V FETs, 145 %, FAIL. That row is not in `starlink_direct.md` 7.3; it is there so the part change is not lost.",
    "6. **C1206** (gate slew capacitor, 100 V) gets a row: 29.1 V = 29 %, as `starlink_direct.md` 7.3 lists it. "
    "**Rows added, 4 in all:** this one, the D1204 clamp row for the proposed part, the D1204 row for the 36 V part, and the second J1201 row. 130 - 14 + 4 = 120.",
    "7. D1202 / D1203 keep their rows and their source (`boost_lm5123.md` section 13a, the switch part of that calc). **`boost_lm5123.md` is otherwise no longer a source of this table.**",
    "8. The FAIL list at the end is now one table with the ratio of every failing row.",
    f"9. **Counts: {n_rows} rows (was {PREV['rows']}): PASS {n_pass} (was {PREV['p']}), FAIL {len(fails)} (was {PREV['f']}), NOT FOUND {len(missing)} (was {PREV['nf']}), NO RULE {norule} (was {PREV['nr']}).**\n",
    "## Changes in the revision of 2026-11-30 (parts PROPOSED in `state/OPEN_PARTS.md` and in the intent notes of that date)\n",
    "1. **Port FETs Q401, Q402, Q431, Q432 = BSC014N06NS** (was: not in the table, part TBD): five rows from `port_switch.md` as regenerated today with the safe-operating-area lines read on the rendered page (`bsc014n06ns.md` section 5, p.7).",
    "2. **SS54 at D1201, D1301, D1302; BAT54HT1G at D1202, D1203; 5.0SMDJ36A at D1204** (were TBD): voltage, surge and current rows from `boost_lm5123.md` section 13a and `spares.md` section 6.1. "
    "D1204 at its rated pulse puts 58.1 V on the 60 V boost FETs and SW pin (97 %) and on the 65 V VOUT pin (89 %): two FAIL rows, in the same convention as the PV rows (80 % is held up to 23.5 A of surge).",
    "3. **R1201 = CSS2H-2512K-2L00F, R1212 = WSLP25125L000FEA** (were TBD): P50 rows. L1201's limit row follows the R1212 tolerance term (13.39 A, was 13.33).",
    "4. **Links JP101, JP1002, JP1201 = CSS2H-2512R-1L00F** (were TBD): a power row each (no rule), and one NOT FOUND row because the sheet gives the part no current rating.",
    "5. **J401, J431 = Molex 39-30-1020** (now named in `B04_ports.yaml`): connector row. **C1403 = 10TPB150ML** (B14, added to the scope): its operating voltage is in no calc, so NOT FOUND. **R701 = CRCW120647R0FKEAHP**: pulse and continuous rows (no rule).",
    "6. **ADS1115 and BAS21 (wing NTC inputs):** the BAS21 rating page is p.3, not p.2; a current row is added for each; the ADS1115 group is now printed (it was counted in the last issue without appearing). PESD24VL1BA is NOT in `B04_ports.yaml`: no row.",
    "7. The D401 / D431 TVS row follows `port_switch.md` as regenerated (128 A, was 126). The \"not in the table\" list loses every TBD entry; no part in the blocks read is TBD and no `ds:` field says MISSING any more.",
    "8. Counts then: 130 rows (was 103): PASS 78 (was 68), FAIL 17 (was 15), NOT FOUND 13 (was 10), NO RULE 22 (was 10).\n",
    "## Changes in the revision before that (2026-11-30, D-018: battery A = PR-CU-R567, wing packs, dock connectors, wing NTC inputs)\n",
    "1. **Battery A rows at 7 A** (was 7.3 A): Q301, Q302, F301 (75 % at 70 C; was 78 %).",
    "2. **J301: 9.5 A at 18 AWG** (HCS specification p.9, row re-read), 7 A = 74 %: **PASS** (was FAIL at 91 % of 8 A).",
    "3. **New rows:** dock connector power pins (worst split on an assumed spread: 69 %, pass on an assumption; one pin open: 97 %, FAIL); BAS21 clamp and ADS1115 input pin of the wing NTC inputs (`wing_ntc.md`).",
    "4. Counts then: 103 rows: PASS 68, FAIL 15, NOT FOUND 10, NO RULE 10 (99 rows: 64 / 15 / 10 / 10 before that).\n",
    "## Changes in the revision of 2026-11-29 (after D-017 and F-39)\n",
    "1. **Battery A input stage as `B03_hub.yaml` now has it (D-017).** Q302 is BSC014N06NS, 60 V: 29.2 V = 49 % and 40.6 V = 68 % (the 40.6 V row was a FAIL at 102 % of 40 V). "
    "New rows with operating values from `battery_input_stage.md`: Q303 BSS84L (3 rows), Q304 MMBT3904L (3 rows), D303 and D304 PMEG10010ELR (3 rows), the gate-to-source row for Q301 / Q302. "
    "D302 is kept, re-described as the leakage return. Q301 and Q302 have separate current rows (different parts).",
    "2. J301 became the 4-circuit Molex 39-30-1040 (then 8 A at 20 AWG, 91 %; superseded since).",
    "3. **Starlink: one 3-position selector JP1201; JP1202 is gone.** The J1201 row is split into the normal position (2.2 A) and the bypass position (no calc gives its current: NOT FOUND, block-file figures in the row).",
    "4. **Ceramics raised to 100 V** (C126, C130, C131; C1201, C1202, C1204, C1214; C1301, C1311, C1302, C1312): new group, 15 % continuous (was 29 % of 50 V). "
    "The two gate capacitors C303 and C603, raised to 100 V after the battery-stage critic, are in it at 29 % (were 57 % of 50 V). D305 (enable clamp, same critic) has a row. "
    "These are generic parts with no datasheet file; the rating is the block-file value and the group says so.",
    "5. J1001: 20 AWG in `pi_rail.md` now agrees with D-014 (2.5 A = 56 % of 4.5 A); a row is added for the partial-short case (4.9 A per circuit, 109 %).",
    "6. Rows whose source section moved in `battery_side.md` (reversed-pack section is now a pointer) cite `battery_input_stage.md` instead. Stale `ds: MISSING` remarks removed (the block files were corrected).",
    "7. Counts then: 99 rows: PASS 64, FAIL 15, NOT FOUND 10, NO RULE 10.\n"])
L += ["",
      "## Counts\n",
      f"- Rows: {n_rows}. PASS {n_pass}, FAIL {len(fails)}, NOT FOUND {len(missing)}, NO RULE {norule}.",
      "- Not in any datasheet file read for this table: a current rating at 45 C ambient for any FET (ratings are at TA 25 C, TA 100 C or case temperature); "
      "surge-voltage ratings of the polymer capacitors; the Mini-Fit HCS rating at 70 C air; the 451 fuse's temperature re-rating.",
      ]
(pathlib.Path(__file__).parent / "derating.md").write_text("\n".join(L) + "\n")
print(f"rows {n_rows}: FAIL {len(fails)}, NOT FOUND {len(missing)}, NO RULE {norule}")
for f in fails:
    print("FAIL", f[0], "|", f[2], "|", f[5])
for m in missing:
    print("NOT FOUND", m[0], "|", m[2])
