"""Sheet 17 captions and numbered notes (SCHEMATIC_GUIDE 3.6, best practices B11-B16), read by make_table.py into the
table block `notes:` and turned into text ops LAST by notes_ops.py. Round 1, 9 Dec 2026; round 3 (critic r2 M2 / L1 / L2 / L3 / L4 / M1 drawing side, cold-read unclear): off state, Pi-off bound, CLS limits; round 2 (critic r1 H2 / L4 / L5 /
L7 / M4 and the cold read): notes rewritten in reading order (header, AT A GLANCE, PROTECTIONS at the top; notes 1 to 17
in three columns that all start at the same height, read down each column, left to right), SL_IMON scale per amp, the
exposed pad named, note 3 split by case, protections list with thermal shutdown / RGND / loss of ground, J1201 harness map.
Sources: state/intent/B12_starlink.yaml; BTG = btg7016a-1epw.pdf (state/datasheets/btg7016a-1epw.md, text
refs/datasheets/txt/btg7016a-1epw.txt); calcs starlink_hss.md, starlink_den_hold.md (D-068), starlink_imon_v7.md (D-056),
starlink_direct.md, starlink_kick.md; bat54ht1g.md, ss54.md, tvs_bat_smdj16a.md, css2h-2512r-1l00f.md, connectors.md,
ads1115.md, bts7008-1epp.md; intent/rules.yaml R2; [calc] = arithmetic from the drawn values, [curve] = read from a figure.
`at` is in GRID UNITS here (1 u = 1.27 mm) and converted below; a block's `at` is the baseline of its first line.
"""
U = 1.27


def m(x, y):
    return [round(x * U, 2), round(y * U, 2)]


TOP = 146          # every notes column starts here (under R1206's GND symbol), so note 1 is the first note read
NOTES = [
    # ---- header caption, top left
    {"at": m(20, 20), "lines": [
        "STARLINK OUTPUT SWITCH U1201 BTG7016A-1EPW (Infineon PROFET Wire Guard, PG-TSDSO-14), drawn like Infineon Figure 54 (BTG p.77):",
        "VBAT_SYS on top into VS; IN / DEN from the controller through RIN / RDEN on the left; RI2t / ROCT / RGND / CVSGND on the device GND pin;",
        "OUT to the right with COUT and the load; IS -> RSENSE / RIS_PROT / CSENSE to the ADC. Here the controller is the Pi (GPIO12, header pin 32,",
        "SL_SW_EN via J1001.7, sheet 16), DEN is a peak hold of that one line (D-068), the ADC is U465 ADS1115 AIN2 (pin 6, sheet 15).",
        "POWER PATH: VBAT_SYS (sheet 15; 9.2 to 14.6 V, 26.0 V at the bus TVS D301) -> U1201 VS (exposed pad) -> OUT pins 8 / 9 / 10 / 12 / 13 / 14 ->",
        "SL_VIN -> JP1201 (1.0 milliohm link) -> SL_OUT -> J1201 -> dish lead -> Starlink Mini. READ: this header, AT A GLANCE, PROTECTIONS (top right),",
        "then NOTES 1 to 17 below, down each column, left to right."]},
    # ---- key numbers, under the header
    {"at": m(20, 36), "lines": [
        "AT A GLANCE (details in the notes):",
        "- Load: Starlink Mini, 5.00 A design (60 W at 12 V), 6.00 A bound (60 W at 10 V) (starlink_direct.md 2).",
        "- U1201 pin 15 = the EXPOSED PAD = VS (no other pin 15). Thermal pad net = VBAT_SYS, not GND (note 2).",
        "- JP1201 = 1.0 MILLIOHM (0.001 ohm) link, 5 W part, 45 mW at 6.7 A (note 11).",
        "- SL_IMON = 26.9 mV PER AMP: 0.135 V at 5.0 A, 0.180 V at 6.7 A; above 0.70 V = U1201 fault (note 9).",
        "- Fast trip 8.6 to 20.0 A, latched (note 6). I2t curve: 5.5 to 6.7 A for ever, more trips (note 7).",
        "- No Pi: dish OFF (IN 0.24 V Pi off, 0.61 V Pi booting, both < 0.8 V); off: SL_VIN = SL_OUT = 0 V (note 3). Start = Pi PWM burst (note 4).",
        "- U1201 Tj 99 C at 5.0 A, 122 C at 6.7 A, in 70 C air (note 8)."]},
    # ---- protections list, top right
    {"at": m(172, 20), "wrap": 128, "title": "PROTECTIONS (inside U1201 unless named; what happens; BTG page):", "paras": [
        "- FAST TRIP (OCT) 8.6 to 20.0 A: channel off and LATCHED; reset = SL_SW_EN low for more than 40 to 100 ms, then a new start (note 6; p.42, p.47).",
        "- I2t WIRE CURVE 3: 5.5 to 6.7 A for ever; above that it trips (tau 7 to 13 s) and latches as above (note 7; p.55).",
        "- THERMAL SHUTDOWN: Tj 150 / 175 / 200 C (min / typ / max, hysteresis 30 K) or a fast rise of 80 K (30 K in CLS mode): off and latched until cool and reset as above (p.38, p.46).",
        "- CLS START: limit raised to IL(HOCT) 31 to 50 A with auto-restart for up to 100 ms. A short reads like no load: firmware must see a normal SL_IMON reading before it goes steady high (note 4; p.31, p.32).",
        "- NOT protected: in sleep (off, p.24) and for current flowing back from SL_OUT to VBAT_SYS through the body diode (inverse current, p.32).",
        "- RGND R1206 47 ohm: 'protection in case of overvoltage and loss of battery while driving inductive loads' (p.78); keeps the GND-pin current under its +/-50 mA abs max (p.9). Not a reverse-battery part (not required, btg7016a-1epw.md).",
        "- LOSS OF DEVICE GROUND: RIN R1201 / RDEN R1202 4.7 k are what switch the output off (p.46, p.78). A pulled-down input can give a parasitic ground path that keeps it on (p.46 note): R1211 / R1213 are such pull-downs (RISKS sheet 17).",
        "- OUTPUT: D1201 negative clamp, D1204 TVS (26.0 V clamp) at J1201, C1209 (note 10). UPSTREAM, not on this sheet: bus TVS D301 26.0 V (sheet 15), pack fuses F301 / F321 (sheets 11 / 12), dock fuses F401 / F431 (sheets 13 / 14).",
    ]},
    # ---- capacitor part numbers (caption under the IS chain)
    {"at": m(148, 116), "lines": [
        "CAPACITOR PART NUMBERS (MPN, LCSC): C1201, C1212 Murata GCJ188R71H223KA01D, C161116; C1202, C1203",
        "GCJ188R71H104KA12D, C161115 (GCJ = soft termination, mlcc_soft_termination.md); C1204 Samsung",
        "CL05B103KB5NNNC, C15195; C1209 Murata GCJ32DR72A225KA01L, C388903. DNP, no part: R1229, C1211."]},
    # ---- J1201 pole marks and dish-lead map (critic M4)
    {"at": m(300, 79), "lines": ["+"]},
    {"at": m(300, 81), "lines": ["-"]},
    {"at": m(279, 96), "lines": [
        "DISH LEAD (made in-house, 16 AWG):",
        "J1201 circuit 2 (+, SL_OUT) -> barrel CENTRE",
        "J1201 circuit 1 (-, GND) -> barrel SLEEVE",
        "barrel 5.5 / 2.5 mm, centre positive",
        "(starlink_direct.md); red +, black -",
        "(colours PROPOSED). Meter the barrel",
        "polarity before the first plug-in.",
        "Dish OFF (SL_SW_EN low) before plugging",
        "or unplugging J1201 (PROPOSED, RISKS)."]},
]

COLS = [
    # ---- column A (bottom left): notes 1 to 5
    {"at": m(20, TOP), "wrap": 104, "title": "NOTES (read down each column, left to right)", "paras": [
        "1. PURPOSE: switch VBAT_SYS to the Starlink dish under Pi control (SL_SW_EN), with a latched fast trip, an I2t wire-protection curve and a current reading on SL_IMON; the dish is OFF whenever the Pi is off, booting or unplugged, and halted ONLY with Pi EEPROM POWER_OFF_ON_HALT=1 (default WARM_STANDBY keeps PI_3V3 up, GPIO12 state NOT ON FILE: raspberry_pi_5_power.md l.29-41, RISKS) (PWR-009).",
        "2. U1201 PINS (btg7016a-1epw.md 2; BTG p.7, p.8): 1 GND (device logic ground, sits on SL_DGND above RGND R1206), 2 IN, 3 DEN, 4 IS, 5 I2t, 6 IDL, 7 OCT, 8 / 9 / 10 / 12 / 13 / 14 OUT (all six joined, p.8 note 1), 11 NC. The package has 14 pins plus an exposed pad; the symbol numbers the pad '15' and names it VS: there is no other pin 15. THERMAL PAD NET = VBAT_SYS (NOT GND): its thermal vias go into VBAT_SYS copper (RthJA 34.8 K/W assumes vias under the pad, p.12, p.13).",
        "3. POWER-UP WITH NO PI. IN and DEN switch at VDI(TH) 0.8 / 1.3 / 2.0 V (p.19), measured to U1201 pin 1, which sits at board GND while off (0.2 uA sleep current, p.36). OFF STATE: SL_VIN = SL_OUT = 0 V; D1201, C1203, D1204, C1209 see NO voltage; only the VS side (C1201, C1202) sits at VBAT_SYS.",
        "    (a) Pi OFF or harness unplugged: the Pi pads are unpowered and source nothing (rules.yaml e9_source); only the IN latch pull-up, 25 uA max (p.20), flows through R1201 + R1211: IN = 25 uA x 9.4 k = 0.24 V or less. DEN: R1213 22 k holds the hold node down: (22 k + 4.7 k) x 25 uA = 0.67 V or less (25 uA OUT of DEN is an ASSUMED bound; the datasheet lists it INTO the pin).",
        "    (b) Pi BOOTING, the BOUNDING case (PI_3V3 on, GPIO12 reset pull NOT ON FILE, taken as the 37 k minimum RP1 pull-up to 3.465 V, rules.yaml e9_source): Thevenin 0.39 V / 4.17 k with R1211, + 25 uA x 8.87 k -> IN 0.61 V. Every case is under 0.8 V: U1201 stays in sleep, OUT off (0.2 uA max, p.36), dish OFF. Pi high: 3.3 V / 4.7 k = 0.7 mA into R1211 [calc].",
        "4. START-UP NEEDS FIRMWARE (CLS mode, p.31, p.32, p.35). (1) SL_SW_EN low for 5 ms or more before any start. (2) A 30 kHz (22 to 38 kHz), 30 to 70 % duty burst on SL_SW_EN: U1201 charges the dish input slowly (0.007 to 0.032 V/us; limit 31 to 50 A, auto-restart). (3) BEFORE going steady high, read SL_IMON: a normal load reading -> SL_SW_EN steady high, within tCLS 100 ms of the burst start; IS stays Z in CLS until OUT has risen (Table 15 p.59), so about 0 A can be an open load, a short (p.32) OR a lightly loaded healthy dish; the board has no SL_OUT voltage reading. Threshold, timing and retry count: a firmware requirement, OPEN (RISKS sheet 17). Any retry stays inside tCLS 100 ms per start and nCLS_ACT 50 k CLS activations for the part's life, both specified at VS 14 V, TJ(0) 85 C (p.35, PRQ-872 / PRQ-873). A plain turn-on trips for more than about 22 uF of dish capacitance (starlink_hss.md 5; dish capacitance NOT ON FILE, bench B3). No force-on (removed in V6b; REL-009 for the dish accepted at Gate 1).",
        "5. DEN PEAK HOLD (D-068, starlink_den_hold.md): D1205 BAT54HT1G + C1212 22 nF + R1213 22 k (tau 0.484 ms) keep DEN high through the CLS low pulses (7.9 to 31.8 us), which would step the diagnosis address at random (p.59, p.60), and keep the protections on while the dish runs (idle mode turns them off, p.25, p.38). DEN level to U1201 pin 1 (Fig. 10, p.15) [calc]: 2.9 V (Pi VOH min) - 0.32 V (BAT54 VF max at 1 mA, p.2) - 0.12 V (25 uA in R1202) - 0.35 V (GND-pin lift, note 8) = 2.11 V steady on; 2.02 V in the firmware's 30 kHz / 50 % burst (droop 0.09 V); 1.91 V at the 22 kHz / 30 % datasheet corner (droop 0.20 V), 0.09 V under VDI(TH) max 2.0 V unless the 0.2 V hysteresis (p.20) applies to a high already reached: OPEN (RISKS sheet 17); bench: scope DEN to U1201 pin 1 through a start. Off: the node falls under 0.8 V 0.55 ms after the line; the address resets 150 us later.",
    ]},
    # ---- column B (bottom middle): notes 6 to 10
    {"at": m(116, TOP), "wrap": 104, "paras": [
        "6. FAST TRIP (OCT), ROCT R1204 30.1 k: IOCT = VOCT / ROCT = 0.46 / 0.50 / 0.54 V / 30.1 k = 15.1 / 16.6 / 18.1 uA (p.21); IL(OCT) by eq. 2, 3 (p.40, p.48): 8.6 A (hot die, worst part) to 20.0 A (cold, worst part), 14.3 A typical at 25 C; 8.6 A / 6.00 A = 1.43 [calc, starlink_hss.md 2]. IOCT under 30 uA keeps the level free of the VDS / VS reductions (p.40, p.41). A trip LATCHES the channel off; reset = SL_SW_EN low longer than tDELAY(LR) 40 to 100 ms (p.42, p.47), then a new start (note 4). ROCT open or short -> IL(HOCT) 31 to 50 A (p.18).",
        "7. I2t CURVE, RI2t R1205 21.5 k 1 % (21.29 to 21.72 k, inside the curve-3 window 20.74 to 22.46 k, p.55): carries 5.5 / 6.1 / 6.7 A (min / typ / max) for ever and trips above with tau 7 to 13 s; 6.7 A = 84 % of the J1201 derated 8.0 A (starlink_hss.md 3, V6e). RI2t open or short -> curve 1 (6.8 to 8.3 A, p.17), visible at diagnosis address #2: curve 3 reads 1.43 to 1.74 mA, curve 1 2.57 to 3.09 mA (p.74).",
        "8. LOSS AND TEMPERATURE. U1201 (starlink_hss.md 7; RDS(on) 33 mohm max at 150 C, p.36; RthJA 34.8 K/W, p.12; 70 C box air): 5.0 A 0.83 W, Tj 99 C; 6.0 A 1.19 W, 111 C; 6.7 A (I2t ceiling) 1.48 W, 122 C; all under 130 C (150 C max less 20). D1201 SS54 is reverse-biased at VBAT_SYS whenever the dish is on: typical leakage at 14.6 V and Tj 100 C is 3.0 mA = 44 mW [curve, Fig. 2 p.2]; a worst part at 14.6 V is NOT ON FILE (table: 50 mA max at 40 V and 100 C, p.1; 50 mA at 14.6 V would be 0.73 W on 60 K/W). Tj max 125 C, rule 105 C: leakage runaway on the hot SL_VIN copper is OPEN (RISKS sheet 17; bench: IR at 14.6 V, 85 to 100 C). JP1201 at 6.7 A: 45 mW. R1206: GND-pin current 7.4 mA max (p.28) -> 0.35 V lift of pin 1, 2.6 mW [calc].",
        "9. IS SENSE: SL_IMON = 26.9 mV PER AMP of dish current (D-056, starlink_imon_v7.md; BTG Fig. 54). IS = IL / kILIS (6900 +/-7 % at 3 to 5 A, p.73) into RSENSE R1207 1.00 k || (R1208 4.7 k + R1212 1.30 k) = 857 ohm (848 ohm worst; over the 820 ohm min, p.57); SL_IMON = V(IS) x 1.30 / (4.7 + 1.30) = 0.2167 x V(IS). Readings [calc]: 1.0 A -> 26.9 mV; 5.0 A -> 0.135 V; 6.7 A -> 0.180 V; U1201 fault (IIS(FAULT) 4.4 mA min, p.69) -> 0.817 V or more. Firmware: ADS1115 AIN2 at +/-1.024 V; above 0.70 V = FAULT: SL_SW_EN low for 100 ms or more (latch reset, note 6). IS stuck at VS 14.6 V -> 3.16 V, under PI_3V3; D1202 (SL_IMON to PI_3V3, on the ADC side of R1208; in place of Infineon's 7 V Zener DZ1) conducts only in a surge: 26.0 V -> (26 - 3.7) V / 4.7 k = 4.7 mA. C1204 10 nF on the 1.02 k Thevenin: 10 us > 1 us min (p.78).",
        "10. OUTPUT PROTECTION (both diodes drawn bar = cathode up: D1201 K = SL_VIN, A = GND; D1204 K = SL_OUT, A = GND): D1201 SS54 (band = K, ss54.md p.1) holds the OUT pins near ground when the lead inductance kicks negative at turn-off or a trip; VR 40 V vs 26.0 V = 65 %, IFSM 120 A; on the switch side of JP1201, so it stays with the link out. The OUT-pin abs max is NOT FOUND in the datasheet: bench B4 decides. D1204 SMDJ16A unidirectional TVS at J1201 (drawn with the Zener glyph; REL-005: the lead leaves the enclosure): stand-off 16.0 V vs 14.6 V, breakdown 17.80 to 19.70 V, clamp 26.0 V at 115.4 A (10 / 1000 us) = 93 % of the VS abs max 28 V (p.9), over the 80 % rule in a surge only. C1203 COUT 100 nF (p.78 note 1, CLS); C1209 2.2 uF 100 V at J1201: 15 % of rating at 14.6 V. R1229 / C1211 DNP: damping footprint, placeholder values, fitted only if bench B4 shows ringing (starlink_kick.md change 5); SL_DAMP is only the node between them.",
    ]},
    # ---- column C (bottom right, above the title block): notes 11 to 17
    {"at": m(212, TOP), "wrap": 118, "paras": [
        "11. JP1201 (REL-006, D-022) = 1.0 MILLIOHM (0.001 ohm) Bourns CSS2H-2512R-1L00F metal strip, 5 W power rating, FITTED, the only path to J1201: 6.7 mV, 45 mW at 6.7 A. Link out: the switch runs into a resistive bench load on TP1202 (pad 1 SL_VIN, pad 2 GND; 5.08 mm pitch, 1.3 mm holes, not populated) with J1201 dead; short leads (no TVS on that side).",
        "12. J1201 JST B2PS-VH (connectors.md; JST VH p.1 to p.4): circuit 2 = SL_OUT (+), circuit 1 = GND (-), drawn 2 above 1; dish lead map beside it. Mates VHR-2N + SVH-41T-P1.1, 16 AWG: 10 A, derated 8.0 A; 5.00 A = 63 %, 6.00 A = 75 %, 6.7 A = 84 %. Posts are TIN (p.3, no gold option): ground truth 16.1 gold contacts NOT met (owner, RISKS). The old 25 cm 18 AWG DC5521 dish cable does not fit this header. No pack plug (Mini-Fit) can mate it (D-027 V6b; bench B7). HAND-FIT: no JLC assembly listing.",
        "13. DECOUPLING PER PIN: C1202 CVS1 100 nF at VS (pad 15) to GND; C1201 CVSGND 22 nF from VS to the device GND pin 1 (Figure 54 table p.78, 'optional'); C1203 COUT 100 nF at OUT; R1206 RGND 47 ohm, pin 1 to GND. Soft-termination GCJ parts: 5 mm or more from screw posts and the board edge (intent placement H2).",
        "14. TEST POINTS, expected: TP1203 SL_IN 0 V off, about 3.2 V on (3.3 V - 25 uA x 4.7 k), 30 kHz in a start. TP1204 SL_DENP 0 V off, 2.4 to 3.0 V on (to board GND). TP1201 SL_VIN / TP1205 SL_OUT: 0 V off, VBAT_SYS less IL x RDS(on) on (0.22 V or less at 6.7 A). SL_IMON 26.9 mV per A: no pad, probe R1212 pin 1 (RISKS). Ground: TP1202 pad 2.",
        "15. NO-CONNECTS: U1201.6 IDL, idle-mode open-drain output, 'If not used: left open' (BTG p.7; idle mode is never used: DEN is high while on). U1201.11 NC, 'Not connected, internally not bonded' (p.8).",
        "16. LABELS / FLAGS: SL_SW_EN from sheet 16 (J1001.7), SL_IMON to sheet 15 (U465.6). VBAT_SYS, GND, PI_3V3 are flagged at their sources (sheets 15, 11, 16). Local PWR_FLAG #FLG1701 on SL_DGND: pin 1 GND is typed power input and is fed only through R1206 (RISKS sheet 17 item 1).",
        "17. SOURCING AND FALLBACK: U1201 JLC stock 70 (2 Dec 2026), under REL-011's 500. The BTS7008-1EPP on the same footprint is NOT a proven dish switch: no CLS mode, no low trip or I2t, trip 57 A min; with only its 0.16 to 0.39 V/us slew it starts trip-free into about 146 uF or less (bts7008-1epp.md 8 [calc]); dish capacitance NOT ON FILE (B3). Owner decision (RISKS sheet 17). R1201, R1202, R1204, R1205, R1206, R1211: standard thick film, anti-sulfur not stocked (D-059).",
    ]},
]
NOTES += COLS
