"""Sheet 17 captions and numbered notes (SCHEMATIC_GUIDE 3.6, best practices B11-B16), read by make_table.py into the
table block `notes:` and turned into text ops LAST by notes_ops.py. Round 1, 9 Dec 2026.
Sources: state/intent/B12_starlink.yaml; BTG = btg7016a-1epw.pdf (state/datasheets/btg7016a-1epw.md); calcs starlink_hss.md,
starlink_den_hold.md (D-068), starlink_imon_v7.md (D-056), starlink_direct.md, starlink_kick.md; bat54ht1g.md, ss54.md,
tvs_bat_smdj16a.md, css2h-2512r-1l00f.md, connectors.md, ads1115.md; [calc] = arithmetic from the drawn values.
`at` is in GRID UNITS here (1 u = 1.27 mm) and converted below; a block's `at` is the baseline of its first line.
"""
U = 1.27


def m(x, y):
    return [round(x * U, 2), round(y * U, 2)]


NOTES = [
    # ---- header caption, top left
    {"at": m(20, 20), "lines": [
        "STARLINK OUTPUT SWITCH U1201 BTG7016A-1EPW (Infineon PROFET Wire Guard, PG-TSDSO-14) drawn like Infineon Figure 54 (BTG p.77): VBAT_SYS on top into VS,",
        "IN / DEN from the controller through RIN / RDEN on the left, RI2t / ROCT / RGND / CVSGND on the device GND pin, OUT to the right with COUT and the load,",
        "IS -> RSENSE / RIS_PROT / CSENSE to the ADC. Here: controller = Pi GPIO12 (header pin 32) on SL_SW_EN via J1001.7 (sheet 16), DEN from a peak hold of",
        "that line (D-068), ADC = U465 ADS1115 pin 6 AIN2 on sheet 15 (ads1115.md p.3). Power path: VBAT_SYS (sheet 15, after the bank shunt R501; 9.2 to 14.6 V,",
        "26.0 V at the bus TVS D301) -> U1201 VS = exposed pad -> OUT pins 8 / 9 / 10 / 12 / 13 / 14 joined (BTG p.8 note 1) -> SL_VIN -> link JP1201 -> SL_OUT -> J1201",
        "-> Starlink Mini lead (5.00 A design load, 60 W at 12 V; 6.00 A bound; starlink_direct.md 2). One part does on / off, fast trip, I2t wire protection, sensing (D-029 item 4)."]},
    {"at": m(20, 34), "lines": [
        "VBAT_SYS is protected upstream, not here: 26 V clamp D301 (sheet 15), pack fuses F301 / F321 (sheets 11 / 12), dock fuses F401 / F431 (sheets 13 / 14).",
        "U1201 itself limits what leaves the board (notes 3, 4): every output current is limited (best practice 21)."]},
    # ---- capacitor part numbers (caption under the IS chain)
    {"at": m(148, 116), "lines": [
        "CAPACITOR PART NUMBERS (MPN, LCSC): C1201, C1212 Murata GCJ188R71H223KA01D, C161116; C1202, C1203",
        "GCJ188R71H104KA12D, C161115 (GCJ = soft termination, mlcc_soft_termination.md); C1204 Samsung",
        "CL05B103KB5NNNC, C15195; C1209 Murata GCJ32DR72A225KA01L, C388903. DNP, no part: R1229, C1211."]},
    # ---- numbered notes, column 1 (bottom left)
    {"at": m(20, 146), "wrap": 140, "title": "NOTES", "paras": [
        "1. Purpose: switch the battery bus to the Starlink dish under Pi control, with a hard current trip, an I2t wire-protection curve and a current reading, and keep the dish OFF whenever the Pi is off, halted, booting or unplugged (PWR-009).",
        "2. U1201 pins (btg7016a-1epw.md 2, BTG p.7, p.8): 1 GND (device logic ground), 2 IN, 3 DEN, 4 IS, 5 I2t, 6 IDL, 7 OCT, 8 / 9 / 10 / 12 / 13 / 14 OUT, 11 NC, exposed pad = VS, numbered 15 in the symbol. THERMAL PAD NET = VBAT_SYS (not GND): thermal vias go into VBAT_SYS copper (RthJA 34.8 K/W assumes vias under the pad, p.12, p.13).",
        "3. Fast trip ROCT R1204 30.1 k: IOCT = VOCT / ROCT = 0.46 / 0.50 / 0.54 V / 30.1 k = 15.1 / 16.6 / 18.1 uA (p.21); IL(OCT) eq. 2, 3 (p.40, p.48): trips 8.6 A (hot die, worst part) to 20.0 A (cold, worst), 14.3 A typ at 25 C; 8.6 A / 6.00 A = 1.43 [calc, starlink_hss.md 2]. IOCT under 30 uA keeps the threshold free of the VDS / VS reductions (p.40, p.41). The trip LATCHES off; reset by IN low 40 to 100 ms (p.42, p.47). ROCT open or short -> IL(HOCT) 31 to 50 A (p.18).",
        "4. I2t curve RI2t R1205 21.5 k 1 % = 21.29 to 21.72 k, inside the curve-3 window 20.74 to 22.46 k (p.55): IDC 5.5 / 6.1 / 6.7 A for ever, tau 7 to 13 s; 6.7 A = 84 % of the J1201 derated 8.0 A (starlink_hss.md 3, V6e). RI2t open or short -> curve 1, 6.8 to 8.3 A (p.17), readable at diagnosis address #2: curve 3 reads 1.43 to 1.74 mA, curve 1 2.57 to 3.09 mA (p.74).",
        "5. LOSS AND TEMPERATURE (starlink_hss.md 7, RDS(on) 33 mohm max at 150 C, p.36; RthJA 34.8 K/W, p.12): 5.0 A 0.83 W, Tj 99 C in 70 C air; 6.0 A 1.19 W, 111 C; 6.7 A (I2t ceiling) 1.48 W, 122 C; all under 130 C (150 C max less 20). JP1201 at 6.7 A: 45 mW [calc]. R1206: GND pin current 7.4 mA max (p.28) -> 0.35 V lift, 2.6 mW [calc].",
        "6. POWER-UP WITH NO PI: SL_SW_EN held low by R1211 4.7 k. Pi off: IN latch pull-up 25 uA max (p.20) x (4.7 k + 4.7 k) = 0.24 V; Pi booting with a 37 k pad pull-up: 0.61 V; both under VDI(TH) min 0.8 V (p.19). DEN: hold node pulled down by R1213 22 k: (22 k + 4.7 k) x 25 uA = 0.67 V < 0.8 V (25 uA OUT of DEN is an ASSUMED bound, the sheet lists it INTO the pin). Result: U1201 in sleep, OUT off (0.2 uA max, p.36), dish OFF. Pi high: 3.3 V / 4.7 k = 0.7 mA into R1211 [calc].",
        "7. DEN PEAK HOLD (D-068, calcs/starlink_den_hold.md): D1205 BAT54HT1G + C1212 22 nF + R1213 22 k, tau = 22 k x 22 nF = 0.484 ms. High: 2.9 V (Pi VOH min) - 0.40 V (VF, bat54ht1g.md p.2) = 2.50 V; droop in the longest CLS low pulse (31.8 us) 0.16 + 0.04 V = 0.20 V -> DEN >= 2.18 V > VDI(TH) max 2.0 V. Off: under 0.8 V 0.55 ms after the line falls, diagnosis address resets after 150 us more (p.59, p.60). Why: CLS low pulses of 7.9 to 31.8 us would step the sequential diagnosis at random, and DEN high while on keeps the protections active (idle mode turns them off, p.25, p.38).",
        "8. START-UP needs firmware: a 30 kHz (22 to 38 kHz), 30 to 70 % duty PWM burst on SL_SW_EN enters CLS mode, then steady high within tCLS 100 ms (p.35). A plain turn-on trips for any dish input capacitance above about 22 uF (starlink_hss.md 5; dish capacitance NOT ON FILE, bench B3). Firmware holds SL_SW_EN low >= 5 ms before any new start. There is no force-on jumper on this sheet (JP1203 / R1228 removed in V6b: it could not start the dish; REL-009 for the dish is an owner item).",
    ]},
    # ---- numbered notes, column 2 (bottom middle)
    {"at": m(170, 126), "wrap": 112, "paras": [
        "9. IS SENSE (D-056, calcs/starlink_imon_v7.md; BTG Fig. 54): IS sees RSENSE R1207 1.00 k || (R1208 4.7 k + R1212 1.30 k) = 857 ohm (848 ohm worst, 1 % parts) > 820 ohm min (p.57). AIN2 = V(IS) x 1.30 / (4.7 + 1.30) = 0.2167 x V(IS); IS = IL / kILIS, kILIS 6900 +/-7 % at 3 to 5 A (p.73): 5.0 A -> 0.135 V, 6.7 A -> 0.180 V, IS fault 4.4 mA min (p.69) -> 0.817 V [calc]. IS at VS 14.6 V -> 3.16 V, under PI_3V3: the clamp D1202 (in place of Infineon's 7 V Zener DZ1) conducts only in a surge, 26.0 V -> (26 - 3.7) V / 4.7 k = 4.7 mA. C1204 10 nF with the 1.02 k Thevenin: 10 us > 1 us min (p.78). Firmware: AIN2 range +/-1.024 V, FAULT above 0.70 V.",
        "10. OUTPUT PROTECTION: D1201 SS54 (band = K, ss54.md p.1) holds the OUT pins near ground when the lead inductance kicks negative at turn-off or a trip; VR 40 V vs 26.0 V = 65 %, IFSM 120 A; on the switch side of JP1201, so it stays with the link out. The OUT pin abs max is NOT FOUND in the datasheet; bench B4 decides. D1204 SMDJ16A TVS at J1201 (REL-005: the lead leaves the enclosure): stand-off 16.0 V vs 14.6 V full bank, breakdown 17.80 to 19.70 V, clamp 26.0 V at 115.4 A (10 / 1000 us) = 93 % of the VS abs max 28 V (p.9), over the 80 % rule in a surge only. C1203 COUT 100 nF (p.78 note 1, CLS); C1209 2.2 uF 100 V at J1201: 15 % of rating at 14.6 V. R1229 / C1211 DNP: damping footprint, placeholder values, fitted only if bench B4 shows ringing (starlink_kick.md change 5).",
        "11. JP1201 (REL-006, D-022): Bourns CSS2H-2512R-1L00F 1.0 mohm 5 W metal strip, FITTED, the only path to J1201. Link out: the switch runs into a resistive bench load on TP1202 (pad 1 SL_VIN, pad 2 GND; 5.08 mm pitch, 1.3 mm holes, not populated) with J1201 dead; short leads only (no TVS on that side).",
        "12. J1201 JST B2PS-VH (connectors.md, JST VH p.1 to p.4): circuit 1 = GND (minus), circuit 2 = SL_OUT (plus); drawn 2 above 1. Mates VHR-2N + SVH-41T-P1.1, 16 AWG: 10 A, derated 8.0 A; 5.00 A design = 63 %, 6.00 A = 75 %, 6.7 A = 84 %. No pack plug (Mini-Fit) can mate it (D-027 V6b); bench B7 with real plugs. HAND-FIT: no JLC assembly listing.",
    ]},
    {"at": m(20, 8), "lines": []},
]
NOTES = [n for n in NOTES if n.get("lines") or n.get("paras")]

NOTES += [
    {"at": m(170, 168), "wrap": 112, "paras": [
        "13. DECOUPLING PER PIN: C1202 CVS1 100 nF at VS (pad 15) to GND; C1201 CVSGND 22 nF from VS to the device GND pin 1 (Figure 54 table p.78, 'optional'); C1203 COUT 100 nF at OUT; R1206 RGND 47 ohm, pin 1 to GND (abs max +/-50 mA, p.9). Soft-termination GCJ parts: >= 5 mm from screw posts and the board edge (intent placement H2).",
        "14. TEST POINTS, expected: TP1203 SL_IN 0 V off, about 3.2 V on (3.3 V - 25 uA x 4.7 k), 30 kHz during a start. TP1204 SL_DENP 0 V off, >= 2.18 V on. TP1201 SL_VIN / TP1205 SL_OUT: 0 V off, VBAT_SYS - IL x RDS(on) on (<= 0.22 V drop at 6.7 A). SL_IMON (U465 AIN2): 0.135 V at 5.0 A. Ground: TP1202 pad 2.",
        "15. NO-CONNECTS: U1201.6 IDL, idle-mode open-drain output, 'If not used: left open' (BTG p.7; idle mode is never used: DEN is high while on). U1201.11 NC, 'Not connected, internally not bonded' (p.8).",
        "16. LABELS / FLAGS: SL_SW_EN from sheet 16 (J1001.7), SL_IMON to sheet 15 (U465.6). VBAT_SYS, GND, PI_3V3 are flagged at their sources (sheets 15, 11, 16). Local PWR_FLAG #FLG1701 on SL_DGND: pin 1 GND is typed power input and is fed only through R1206 (RISKS sheet 17 item 1).",
        "17. SOURCING: U1201 JLC stock 70 (2 Dec 2026) < REL-011's 500; fallback BTS7008-1EPP on the same footprint (loses the low trip and I2t). R1204, R1205, R1206, R1201, R1202, R1211 are standard (not anti-sulfur) thick film: none stocked (D-059).",
    ]},
]
