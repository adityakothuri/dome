#!/usr/bin/env python3
"""Derating table for the power-path parts that have a datasheet file (REL-002, INT-003). Writes derating.md.

Scope: FETs, diodes, TVS parts, inductors, sense resistors, fuses, connectors and bulk capacitors named in
state/intent/B01, B02, B03, B04, B07, B10, B12, B13 (read-only; `part:` and `ds:` fields as they stood on 2026-11-29).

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
BO = "calcs/boost_lm5123.md"
AO = "calcs/always_on.md"
PI = "calcs/pi_rail.md"
PS = "calcs/port_switch.md"
SP = "calcs/spares.md"

# values copied from calcs, used more than once
CLAMP_PV = 87.1          # V, PV TVS at full pulse current: calcs/pv_input.md section 2
ACOV_MAX = 53.45         # V, highest steady PV voltage at which the charger still runs: calcs/charger_bq25756.md section 4b (0.1 % resistors)
CLAMP_BAT = (26.0, 27.6)  # V, battery TVS at IPP, 25 C / 85 C: calcs/battery_side.md section 2
VBUS = 14.6              # V, bus maximum: calcs/battery_side.md section 2 ("Steady state ... 14.6 V")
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
A(("FET", "Q301 (B3 reverse-battery, battery side)", "SQJA36EP", "VDS, battery TVS clamp, hot", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{BS} section 2 (row Q301, Q302)", "V80", "65 % at 25 C"))
A(("FET", "Q302 (B3 reverse-battery, bus side)", "SQJA36EP", "VDS, reversed pack with the bank live", 40, "V", "sqja36ep.md section 3 (p.1)", 29.2, f"{BS} section 4.1", "V80", ""))
A(("FET", "Q302", "SQJA36EP", "VDS, reversed pack AND the bus at the full TVS clamp", 40, "V", "sqja36ep.md section 3 (p.1)", 40.6, f"{BS} section 4.1, concern 9", "V80",
   "double event; a 60 V FET is proposed there"))
A(("FET", "Q301, Q302", "SQJA36EP", "drain current, battery A maximum", 234, "A", "sqja36ep.md section 3 (p.1): 234 A at TC 125 C (no ambient-rated figure in the file)", 7.3, f"{BS} section 5", "I80", "case-rated figure; loss 110 to 203 mW for the pair"))
A(("FET", "Q601, Q602 (B6 load disconnect)", "SQJA36EP", "VDS, battery TVS clamp, hot", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{BS} section 2 (row Q601, Q602, Q1201)", "V80", "65 % at 25 C"))
A(("FET", "Q601, Q602", "SQJA36EP", "drain current, Starlink 66 W + Pi 5 A at 9.2 V", 234, "A", "sqja36ep.md section 3 (p.1): 234 A at TC 125 C", 10.9, f"{BS} section 1.2 (base load row)", "I80", "PWR-023. Both spares at their limit would add 2 x 3.66 A (calcs/spares.md section 1)"))
A(("FET", "Q1201, Q1202 (B12 input switch)", "SQJA36EP", "VDS, battery TVS clamp", 40, "V", "sqja36ep.md section 3 (p.1)", CLAMP_BAT[1], f"{BO} section 12 (26.0 V = 65 %); hot figure {BS} section 2", "V80", ""))
A(("FET", "Q1201, Q1202", "SQJA36EP", "drain current at a 9.2 V bus", 234, "A", "sqja36ep.md section 3 (p.1): 234 A at TC 125 C", 7.97, f"{BO} section 12", "I80", "PWR-033"))
A(("FET", "Q1001 (B10 ideal diode)", "BSC014N04LS", "VDS, highest buck output", 40, "V", "bsc014n04ls.md section 3 (Table 2, p.3)", 5.247, f"{PI} section 3 (option D)", "V80",
   f"a shorted buck high-side FET would put the bus on this rail ({PI} concern 5): that is across the Pi, not across this FET"))
A(("FET", "Q1001", "BSC014N04LS", "drain current, overcurrent limiting ends at", 32, "A", "bsc014n04ls.md section 3 (p.3): 32 A at TA 25 C, RthJA 50 K/W", 9.8, f"{PI} concern 6", "I80",
   f"5 A normal = 16 %. In body-diode conduction it dissipates 3.6 to 4.25 W ({PI} section 9): a fault state, not a rating check"))
A(("FET", "Q1203 QL, Q1204 QH (B12 boost)", "NTMFS5C670NL", "VDS, highest overvoltage threshold", 60, "V", "ntmfs5c670nl.md section 3 (p.1)", 33.7, f"{BO} section 6", "V80", "30 V = 50 %; 14.3 V left for switch-node ringing"))
A(("FET", "Q1203 QL", "NTMFS5C670NL", "RMS drain current at 9.2 V", 12, "A", "ntmfs5c670nl.md section 3 (p.1): 12 A at TA 100 C", 6.66, f"{BO} section 6", "I80", ""))
A(("FET", "Q1204 QH", "NTMFS5C670NL", "RMS drain current at 9.2 V", 12, "A", "ntmfs5c670nl.md section 3 (p.1): 12 A at TA 100 C", 4.43, f"{BO} section 6 (table)", "I80", ""))

# ---- diodes
A(("Diode", "D101 (B1 bootstrap, SW1 side)", "PMEG10010ELR", "reverse voltage, PV TVS at full pulse", 100, "V", "pmeg10010elr.md section 3 (Table 5, p.2)", CLAMP_PV, f"{PV} section 2 (\"100 V parts ... Schottkys\")", "V80",
   "same exception as the 100 V FETs: inside 80 % up to 38 A of surge"))
A(("Diode", "D102 (B1 bootstrap, SW2 side)", "PMEG10010ELR", "reverse voltage", 100, "V", "pmeg10010elr.md section 3 (p.2)", None, "NOT FOUND in a calc (the node is CHG_OUT, 26.0 / 27.6 V at the clamp in calcs/battery_side.md section 2, but D102 is not in that table)", "V80", ""))
A(("Diode", "D101, D102", "PMEG10010ELR", "average forward current (bootstrap refresh)", 1, "A", "pmeg10010elr.md section 3 (p.2): IF(AV) 1 A", None, "NOT FOUND in a calc", "NONE", ""))
A(("Diode", "D103 (DNP, across Q102)", "FSV12100V", "reverse voltage, PV TVS at full pulse", 100, "V", "fsv12100v.md section 3 (p.1)", CLAMP_PV, f"{PV} section 2", "V80", "footprint only, not fitted"))
A(("Diode", "D104 (DNP, across Q104)", "FSV12100V", "reverse voltage, battery TVS clamp, hot", 100, "V", "fsv12100v.md section 3 (p.1)", CLAMP_BAT[1], f"{BS} section 2 (row Q103, Q104: the same two nodes)", "V80", "footprint only, not fitted"))
A(("Diode", "D202 (B2 gate clamp)", "BZT52C12", "dissipation at 0.75 mA (87 V surge) x 12.7 V max", 0.370, "W", "bzt52c12.md section 3 (D p.2): 370 mW at 25 C ambient", 0.75e-3 * 12.7, f"{PV} section 3 (0.75 mA) x VZ max [calc]", "NONE",
   "runs at 0.40 to 0.75 mA, below its 5 mA test current (F-34). Intent says ds: MISSING; the file exists"))
A(("Diode", "D302 (B3 reversed-pack clamp)", "PMEG10010ELR", "reverse voltage, battery TVS clamp, hot", 100, "V", "pmeg10010elr.md section 3 (p.2)", CLAMP_BAT[1], f"{BS} section 4.2", "V80", "forward duty: 0.66 mA with a reversed pack"))
A(("Diode", "D701 (B7 battery leg)", "PMEG10010ELR", "reverse voltage in a PV surge", 100, "V", "pmeg10010elr.md section 3 (p.2)", 71, f"{AO} section 1, section 12", "V80", "43 V steady. Intent says ds: MISSING; the file exists"))
A(("Diode", "D701", "PMEG10010ELR", "forward current", 1, "A", "pmeg10010elr.md section 3 (p.2): IF(AV) 1 A", 0.067, f"{AO} section 12 (67 mA)", "NONE", ""))
A(("Diode", "D702 (B7 solar leg)", "PMEG10010ELR", "reverse voltage, battery TVS clamp", 100, "V", "pmeg10010elr.md section 3 (p.2)", 26, f"{AO} section 1", "V80", "14.6 V steady = 15 %. Surge current 0.43 A against IFSM 50 A"))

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
A(("TVS", "D401, D431", "SMDJ15CA", "peak current when the port FETs open on a short (0.5 uH ASSUMED there)", 123.0, "A", "tvs_port_smdj15ca.md section 5 (p.2): IPP 10/1000 us", 126, f"{PS} section 5", "NONE",
   "microseconds long, so the 10/1000 us rating is not the right yardstick; 199 A with 0.25 uH. The port FET it protects is not chosen (no datasheet file)"))
A(("TVS", "D703 (B7 OR node)", "SMBJ58A", "stand-off against the steady OR node maximum", 58.0, "V", "smbj58a.md section 5 (p.3)", 51.7, f"{AO} section 1, section 12", "NONE", "Intent says ds: MISSING; the file exists"))
A(("TVS", "D703 -> U701 VIN", "SMBJ58A", "OR node clamp at 85 C against the LM5163 VIN rating", 100, "V", "lm5163.md section 3 (p.4), as cited in calcs/pv_input.md section 1", 79.8, f"{AO} section 1", "V80",
   "0.2 V inside the line; F-34 says the 79.8 V figure cannot be confirmed against the datasheet file's breakdown band"))
A(("TVS", "D703", "SMBJ58A", "pulse power", 600, "W", "smbj58a.md section 3 (p.2)", 32, f"{AO} section 1, section 12", "NONE", ""))

# ---- inductors
A(("Inductor", "L101 (B1)", "SRP1265A-100M", "RMS current, 8.00 A DC with 5.15 A p-p ripple", 10.0, "A", "srp1265a.md section 5 (Bourns p.1): Irms, 40 C rise", IRMS_CHG, f"{CH} section 6 (58 V row) [calc: sqrt(8.00^2 + 5.15^2 / 12)]", "I80",
   f"D-016 F5 keeps the part as a Gate 1 exception. At the {ICHG_MAX} A ceiling maximum ({CH} section 2) it is {math.sqrt(ICHG_MAX**2 + RIPPLE_CHG**2/12):.2f} A [calc]"))
A(("Inductor", "L101", "SRP1265A-100M", "peak current against Isat", 15.5, "A", "srp1265a.md section 5 (p.1): Isat, 20 % drop", IPK_CHG, f"{CH} section 6", "I80", "PWR-015 asks 1.25 x: 13.2 A needed"))
A(("Inductor", "L1201 (B12)", "SRP1265A-6R8M", "RMS current at 9.2 V", 11.5, "A", "srp1265a.md section 5 (p.1)", 8.03, f"{BO} section 4", "I80", ""))
A(("Inductor", "L1201", "SRP1265A-6R8M", "cycle-by-cycle limit maximum against Isat (table)", 18.0, "A", "srp1265a.md section 5 (p.1)", 13.33, f"{BO} section 5", "I80",
   "the typical curve reaches the 20 % drop at 14.7 A [curve]: 13.33 A is 91 % of that. Normal worst peak 9.66 A"))
A(("Inductor", "L1001 (B10)", "MWSA1004S-3R3MT", "normal worst peak against Isat", 12.8, "A", "mwsa1004s-3r3mt.md section 5 (catalogue p.8, \"Max.\" column)", 6.4, f"{PI} section 4", "I80", ""))
A(("Inductor", "L1001", "MWSA1004S-3R3MT", "FAULT peak (valley limit maximum, worst part) against Isat", 12.8, "A", "mwsa1004s-3r3mt.md section 5 (p.8)", 11.9, f"{PI} section 4, concern 10", "I80",
   "fault only. IHLP4040DZER3R3M01 passes at 63 % (same section)"))
A(("Inductor", "L1001", "MWSA1004S-3R3MT", "RMS current against the heat rating", 9.5, "A", "mwsa1004s-3r3mt.md section 5 (p.8)", 5.05, f"{PI} section 4", "I80", ""))
A(("Inductor", "L701 (B7)", "SRN6045TA-470M", "peak-limit maximum against Isat (typ)", 2.0, "A", "srn6045ta-470m.md section 5 (p.1): typical, not a minimum", 0.87, f"{AO} section 3, section 12", "I80", "Intent says ds: MISSING; the file exists"))
A(("Inductor", "L701", "SRN6045TA-470M", "RMS current against Irms (typ)", 1.6, "A", "srn6045ta-470m.md section 5 (p.1)", 0.15, f"{AO} section 3, section 12", "I80", ""))

# ---- sense resistors
A(("Sense resistor", "R501 (B5 bank shunt)", "CSS2H-2512R-1L00F", "dissipation, worst continuous 21.9 A", 5.0, "W", "css2h-2512r-1l00f.md section 3 (p.1): 5 W at a 70 C terminal", 0.480, f"{BS} section 3", "P50",
   "13.7 % of the 3.5 W left at a 100 C terminal. SNS-005 point (15 A): 225 mW = 4.5 %"))
A(("Sense resistor", "R401, R431 (B4 port shunts)", "WSL25122L000FEA", "dissipation at the highest trip, 10.7 A", 1.0, "W", "shunt_wsl2512.md section 3 (p.1): 1 W at 70 C", 0.23, f"{PS} section 3", "P50",
   "27 % / 38 % of the rating derated to an 85 / 110 C board (calcs/thermal.md section 4.2, derating curve ASSUMED there)"))
A(("Sense resistor", "R101 (B1 RAC_SNS)", "WSL25125L000FEA", "dissipation at the 7.3 A input limit", 1.0, "W", "shunt_wsl2512.md section 3 (p.1): WSL2512 family, 1 W at 70 C", 0.27, f"{CH} section 3", "P50",
   "Intent says ds: MISSING; shunt_wsl2512.md covers the WSL2512 family, written for the 2 mohm value"))
A(("Sense resistor", "R102 (B1 RBAT_SNS)", "WSL25125L000FEA", "dissipation at the ceiling maximum", 1.0, "W", "shunt_wsl2512.md section 3 (p.1)", ICHG_MAX ** 2 * 5e-3, f"{CH} section 2 [calc: {ICHG_MAX}^2 x 5 mohm]", "P50",
   "0.32 W at 8 A. Against the rating derated to a 110 C board it is 53 % at 8 A (calcs/thermal.md section 4.2: MARGINAL)"))

# ---- fuses
A(("Fuse", "F301 (B3 main)", "Littelfuse 0891010", "battery A maximum discharge against the fuse re-rated at 70 C", 9.35, "A", "fuses_lowprofile.md section 2 (LPM p.1, p.2 [curve]): 10 A x 93.5 %", 7.3, f"{BS} section 1.1", "I80",
   "80.0 % if the fuse sits in 85 C air: on the line"))
A(("Fuse", "F301", "Littelfuse 0891010", "Starlink 66 W + Pi 5 A from battery A alone, same re-rating", 9.35, "A", "fuses_lowprofile.md section 2 (LPM p.1, p.2)", 10.9, f"{BS} section 1.2", "I80",
   "in the band where a hot 10 A fuse may open; needs the cap on battery A's current (R-009) in every MCU state"))
A(("Fuse", "F301", "Littelfuse 0891010", "voltage, battery TVS clamp", 58, "V", "fuses_lowprofile.md section 2 (LPM p.1)", CLAMP_BAT[0], f"{BS} section 2", "V80", ""))
A(("Fuse", "F201 (B2 PV)", "0451010.MRL", "input current limit maximum", 10, "A", "connectors.md section 10.3 (F451 p.1, p.2). Temperature re-rating of the 451 series \"not read\" there", ILIM_MAX, f"{CH} section 3", "I80", "soldered, not field replaceable"))
A(("Fuse", "F201", "0451010.MRL", "voltage, PV TVS at full pulse", 125, "V", "connectors.md section 10.3 (F451 p.1)", CLAMP_PV, f"{PV} section 2", "V80", "52 V cold Voc = 42 %. Interrupts only 50 A at 125 V DC"))

# ---- connectors
A(("Connector", "J301 (B3 battery A)", "Molex 39-30-1020, HCS 45750, 20 AWG", "current per circuit", 9.0, "A", "HCS spec p.9 as cited in calcs/battery_side.md section 1.1 and DECISIONS.md D-015. No derating for 70 C air is given", 7.3, f"{BS} section 1.1", "CONN80",
   "78 % at the 7 A polyswitch level. Open point in D-015"))
A(("Connector", "J201 (B2 PV)", "Molex 39-30-1060, HCS 16 AWG, 2 of 6 circuits", "current per circuit", None, "A",
   "RATING PAGE NOT FOUND: intent B02 and D-014 say 10 A for a 2x3 housing; connectors.md has HCS rows for 16 AWG 2-circuit (12.5 A) and 4-circuit (11.5 A, HCS-PS p.9), none for 6 circuits at 16 AWG", ILIM_MAX, f"{CH} section 3", "CONN80",
   "73 % if the 10 A figure holds"))
A(("Connector", "J1001 (B10 Pi harness), +5 V circuits", "Molex 43045-1401", "current per circuit, two circuits sharing 5 A", 4.5, "A", "connectors.md slot 6 (UF3-PS p.8): 20 AWG, 24-circuit column", 2.5, f"{PI} section 2", "CONN80",
   f"{PI} section 2 assumes 22 AWG (3.5 A, 71 %), D-014 says 20 AWG: to be made one. A single pin carrying 5 A would be 111 %. Pi-end socket rating NOT FOUND"))
A(("Connector", "J1201 (B12 Starlink)", "Molex 43045-0400", "current, all 2.2 A on one of the two +30 V circuits", 5.5, "A", "connectors.md slot 4 (UF3-PS p.8): 20 AWG, 6-circuit column", 2.2, f"{BO} section 1", "CONN80", "two circuits per pole fitted (by column)"))
A(("Connector", "J1301, J1302 (B13 spares)", "Molex 43045-0200", "highest current limit", 7.0, "A", "connectors.md slot 5 (UF3-PS p.8): 20 AWG, 2 circuit", 3.66, f"{SP} section 1", "CONN80", "with 4.75 k: 4.13 A = 59 %"))

# ---- bulk capacitors
A(("Bulk capacitor", "C101 to C107 (B1 input)", "100SXV15M (polymer)", "voltage, PV TVS at full pulse", 100, "V", "bulk_caps.md section A1 (sxv p.2). Surge rating NOT FOUND", CLAMP_PV, f"{PV} section 2 (\"100 V parts ... capacitors\")", "V80",
   f"steady {ACOV_MAX} V = {ACOV_MAX:.0f} %"))
A(("Bulk capacitor", "C101 to C107", "100SXV15M", "ripple current", 2.35, "A", "bulk_caps.md section A1 (sxv p.2): 2350 mA rms each at or below 105 C", None, "NOT FOUND in a calc (bulk_caps.md concern 9 calls it comfortable without a number)", "NONE", ""))
A(("Bulk capacitor", "C108 to C111 (B1 input loop), C136 (DNP)", "HMK325C7475KN-TE / HMK325B7225KN-T (ceramic)", "continuous voltage, cold Voc", 100, "V", "bulk_caps.md section A2 (p.1)", 52, "calcs/pv_cold_voc.md", "C50",
   f"exception already logged there. At the ACOV maximum {ACOV_MAX} V: {ACOV_MAX:.0f} %. 87 % at the TVS clamp"))
A(("Bulk capacitor", "C122 to C125 (B1 output loop)", "CL31B106KBHNNNE (ceramic)", "continuous voltage, bus maximum", 50, "V", "cl31b106kbhnnne.md (W table; C p.27)", VBUS, f"{BS} section 2 (steady state)", "C50",
   "52 % / 55 % at the 26.0 / 27.6 V clamp"))
A(("Bulk capacitor", "C127, C137, C128, C138 (B1 output)", "35SVPF39M (polymer)", "voltage, battery TVS clamp, hot", 35, "V", "bulk_caps.md section B1 (svpf p.2). Surge rating NOT FOUND", CLAMP_BAT[1], f"{BS} section 2 (35 V row, C1213: same part, same bus clamp)", "V80",
   f"{BS} section 2 still lists C127 / C128 as the old 25 V parts: stale. 42 % at 14.6 V"))
A(("Bulk capacitor", "C127, C137, C128, C138", "35SVPF39M", "ripple current", 2.8, "A", "bulk_caps.md section B1 (svpf p.2): 2800 mA rms at 100 kHz, 105 C", None, "NOT FOUND in a calc", "NONE", ""))
A(("Bulk capacitor", "C1213 (B12 input)", "35SVPF39M", "voltage, battery TVS clamp, hot", 35, "V", "bulk_caps.md section B1 (svpf p.2)", CLAMP_BAT[1], f"{BS} section 2; {BO} section 8", "V80", "74 % at 25 C"))
A(("Bulk capacitor", "C1213", "35SVPF39M", "ripple current, worst", 2.8, "A", "bulk_caps.md section B1 (svpf p.2)", 0.60, f"{BO} section 8", "NONE", ""))
A(("Bulk capacitor", "C1209 to C1212 (B12 input)", "HMK325C7475KN-TE (ceramic)", "continuous voltage, bus maximum", 100, "V", "bulk_caps.md section A2 (p.1)", VBUS, f"{BO} section 8", "C50", ""))
A(("Bulk capacitor", "C1226 to C1233 (B12 output)", "HMK325C7475KN-TE (ceramic)", "continuous voltage, highest overvoltage threshold", 100, "V", "bulk_caps.md section A2 (p.1)", 33.7, f"{BO} section 7", "C50", "PWR-020; 30 % at 30 V"))
A(("Bulk capacitor", "C1234, C1235 (B12 output)", "100SXV15M (polymer)", "voltage, highest overvoltage threshold", 100, "V", "bulk_caps.md section A1 (sxv p.2)", 33.7, f"{BO} section 6, section 7", "V80", ""))
A(("Bulk capacitor", "C1234, C1235", "100SXV15M", "ripple current each, 9.2 V", 2.35, "A", "bulk_caps.md section A1 (sxv p.2)", 0.75, f"{BO} section 7", "NONE", "71 % if the ceramics were absent (same section)"))
A(("Bulk capacitor", "C701 to C703 (B7 input)", "HMK325B7225KN-T (ceramic)", "continuous voltage, cold string on the OR node", 100, "V", "bulk_caps.md section A2 (p.1)", 52, f"{AO} section 8, section 12", "C50",
   "exception already logged there. 80 % at the OR-node clamp"))
A(("Bulk capacitor", "C707 (B7 output)", "GRM32ER71E226KE15L (ceramic)", "continuous voltage", 25, "V", "bulk_caps.md section B2 (p.1)", 3.39, f"{AO} section 12", "C50", ""))
A(("Bulk capacitor", "C1002 to C1005 (B10 output, Pi side)", "GRM32ER71E226KE15L (ceramic)", "continuous voltage, highest buck output", 25, "V", "bulk_caps.md section B2 (p.1)", 5.247, f"{PI} section 3", "C50", ""))
A(("Bulk capacitor", "C1007 to C1009, C1015, C1016 (B10 input)", "CL31B106KBHNNNE (ceramic)", "continuous voltage, bus maximum", 50, "V", "cl31b106kbhnnne.md (W table; C p.27)", VBUS, f"{BS} section 2 (steady state)", "C50",
   "52 % / 55 % at the clamp (calcs/battery_side.md section 2, buck input row)"))

# ------------------------------------------------------------------ parts in the eight blocks left out, and why
EXCLUDED = [
    ("Q401, Q402, Q431, Q432 (port FETs)", "part TBD, ds MISSING (60 V class proposed; calcs/port_switch.md section 5 shows 98 to 107 % of 40 V with the SQJA36EP)"),
    ("J401, J431 (port headers)", "part TBD, ds MISSING in B04_ports.yaml (connectors.md slot 2 names 39-30-1020 with HCS 16 AWG, 12.5 A; 7.3 A would be 58 %, the 10.7 A trip 86 %)"),
    ("R1201 (2 mohm), R1212 (5 mohm) boost sense resistors", "part TBD, ds MISSING"),
    ("D1201, D1202, D1203, D1204 (B12 clamps and output TVS)", "part TBD, ds MISSING"),
    ("D1301, D1302 (B13 freewheel diodes)", "part TBD, ds MISSING (calcs/spares.md section 6 sets the requirement)"),
    ("JP101, JP1002, JP1201, JP1202 (isolation and bypass links)", "part TBD, ds MISSING"),
    ("R701 (47 ohm pulse resistor), C704", "part TBD, ds MISSING"),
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
     "Scope: FETs, diodes, TVS parts, inductors, sense resistors, fuses, connectors and bulk capacitors named in `state/intent/B01`, `B02`, `B03`, `B04`, `B07`, `B10`, `B12`, `B13` "
     "(read-only, as they stood on 2026-11-29) whose part has a file in `state/datasheets/`. Ratings name that file and the datasheet page it cites. "
     "Operating values are copied from the calc named beside them; [calc] marks arithmetic done here on numbers that are both in that calc. "
     "**Nothing is estimated: where no calc gives the operating value the row says NOT FOUND.**\n",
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
for grp in ("FET", "Diode", "TVS", "Inductor", "Sense resistor", "Fuse", "Connector", "Bulk capacitor"):
    L += [f"## {grp}s\n", "| Ref | Part | Quantity | Rating (file, page) | Worst-case operating value (calc, section) | Ratio | Rule | Verdict | Note |", "|---|---|---|---|---|---|---|---|---|"]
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
      "Stale `ds:` fields seen while reading the intent (the datasheet file exists, the block file still says MISSING): D701, D702 (`pmeg10010elr.md`), D703 (`smbj58a.md`), "
      "L701 (`srn6045ta-470m.md`), D202 (`bzt52c12.md`), R101 / R102 (`shunt_wsl2512.md`, family file). Not edited here.\n",
      f"## FAIL rows ({len(fails)})\n"]
for i, (refs, part, qty, op, rate, ratio, rule, osrc, note) in enumerate(fails, 1):
    L.append(f"{i}. **{refs}, {part}:** {qty}: {op} against {rate} = {ratio} (rule {rule}, limit {RULES[rule][0]*100:.0f} %). Source {osrc}." + (f" {note[0].upper() + note[1:]}." if note else ""))
L += ["", f"## NOT FOUND rows ({len(missing)})\n"]
for i, (refs, part, qty, src) in enumerate(missing, 1):
    L.append(f"{i}. **{refs}, {part}:** {qty}. {src}.")
n_rows = len(R)
L += ["",
      "## Counts\n",
      f"- Rows: {n_rows}. PASS {n_rows - len(fails) - len(missing) - norule}, FAIL {len(fails)}, NOT FOUND {len(missing)}, NO RULE {norule}.",
      "- Not in any datasheet file read for this table: a current rating at 45 C ambient for any FET (ratings are at TA 25 C, TA 100 C or case temperature); "
      "surge-voltage ratings of the polymer capacitors; the Mini-Fit HCS rating at 70 C air; the 451 fuse's temperature re-rating.",
      ]
(pathlib.Path(__file__).parent / "derating.md").write_text("\n".join(L) + "\n")
print(f"rows {n_rows}: FAIL {len(fails)}, NOT FOUND {len(missing)}, NO RULE {norule}")
for f in fails:
    print("FAIL", f[0], "|", f[2], "|", f[5])
for m in missing:
    print("NOT FOUND", m[0], "|", m[2])
