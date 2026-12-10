"""Sheet 18 captions and numbered notes (SCHEMATIC_GUIDE 3.6, best practices B9-B16), read by make_table.py into the
table block `notes:` and turned into text ops LAST by notes_ops.py. Round 1, 9 Dec 2026; round 2 (critic 2026-12-08_sch_18_audiomoth_ui_r1: M1, M4, L1, L8 drawing; design items stated).
Sources: state/intent/B14_audiomoth.yaml, B17_ui.yaml; tps2553.md (TI SLVS841G, tps2553.pdf), usblc6-2sc6.md (ST usblc6-2.pdf),
10tpb150ml.md, nx138bk.md, pesd5v0s1bl.md, connectors.md, rpi5.md (RP1 GPIO table), refs/web/rpi/docs_raspberry-pi_power-button.txt;
DECISIONS D-014, D-030, D-052, D-057, D-059; [calc] = arithmetic from the drawn values, [curve] = read from a figure.
`at` is in GRID UNITS here (1 u = 1.27 mm) and converted below; a block's `at` is the baseline of its first line.
"""
U = 1.27


def m(x, y):
    return [round(x * U, 2), round(y * U, 2)]


TOP = 112          # both notes columns start here (under J1402), so note 1 is the first note read
NOTES = [
    # ---- header caption, top left
    {"at": m(20, 20), "lines": [
        "AUDIOMOTH USB PORT (B14) AND PANEL BUTTON / LED RING (B17).",
        "B14: U1401 TPS2553DBVR (TI, SOT-23-6) switches +5V_PI (sheet 16) onto AM_VBUS with a 448 to 562 mA current limit, drawn like TI",
        "Figure 9-6 (tps2553.pdf p.23): IN with 0.1 uF at the pin on the left, EN from the control line, RILIM from ILIM to GND, OUT to the right",
        "with the USB bulk capacitor and the port. USB 2.0 data pass straight through from a Pi USB port (J1402, inside cable) to the IP67",
        "bulkhead (J1401, outside), with the ESD array D1401 at J1401 like ST Figure 14 (usblc6-2.pdf p.8). AM_DP / AM_DM are drawn with labels:",
        "both headers carry D- above D+, the array I/O1 (D+) above I/O2 (D-).",
        "B17: J1701 to the panel button (E-Switch PV0, 12 mm, lit ring). The two bare button contacts go straight to the Pi 5 J2 power-button",
        "pads (PWRBTN_A / PWRBTN_B, J1001.14 / .15 on sheet 16, D-030); the LED ring is fed from PI_3V3 through R1701 and switched low side",
        "by Q1701 from BTN_LED (Pi GPIO13). One ESD diode per J1701 line. READ: this header, AT A GLANCE and PROTECTIONS (top right),",
        "then NOTES 1 to 16 below, down each column, left to right (the third column sits under the button block)."]},
    # ---- key numbers, top right
    {"at": m(170, 20), "lines": [
        "AT A GLANCE (details in the notes):",
        "- In: +5V_PI and PI_3V3 (sheet 16); AM_EN = Pi GPIO23 (header pin 16, J1001.13); BTN_LED = GPIO13 (pin 33, J1001.16).",
        "- AM_VBUS current limit 448 / 502 / 562 mA (min / typ / max, 1 % R1401 included), constant current, auto-retry (note 2).",
        "- NO PI: port OFF (R1402, AM_EN 0.39 V or less), LED OFF (R1703, gate 0.19 V or less). The button needs no firmware (J2) (notes 3, 12).",
        "- PI HALTED: port and LED OFF ONLY with Pi EEPROM POWER_OFF_ON_HALT=1 (STANDBY). Default 0 = WARM_STANDBY keeps 5 V and 3.3 V up,",
        "  GPIO23 / GPIO13 state there NOT ON FILE (raspberry_pi_5_power.md l.29-41): Pi image checklist item, OPEN (notes 3, 11).",
        "- U1401: 43 mW, +8 C at 562 mA; Tj 78 C in 70 C box air (note 7). No hot part on this sheet.",
        "- No exposed / thermal pad on this sheet (U1401 SOT-23-6, D1401 SOT-23-6, Q1701 SOT-23).",
        "- OPEN: AudioMoth peak current (NOT MEASURED); PV0 button datasheet (R1701 / R1702 TBD, momentary NO);",
        "  J2 pad voltages and pull-up (D1701 / D1704 fitted, D-057: day-one bench check, note 14, out/BRINGUP.md T18).",
        "",
        "PROTECTIONS: U1401 current limit, constant current, auto-retry (note 2, p.18); U1401 thermal shutdown 135 C min in current limit,",
        "155 C min otherwise (p.7); U1401 reverse-voltage turn-off when VOUT exceeds VIN by 95 to 190 mV for 3 to 7 ms (p.7, p.15: slow,",
        "not an ideal diode); U1401 UVLO 2.35 V typ (p.7, p.15); D1401 USB ESD at J1401 (note 8); D1701 to D1704 ESD at J1701 (note 14).",
        "NOT PROTECTED: a sustained short on AM_VBUS is never ended by the board (FAULT is not read, note 7)."]},
    # ---- column A (bottom left): notes 1 to 8
    {"at": m(20, TOP), "wrap": 82, "title": "NOTES (read down each column, left to right)", "paras": [
        "1. U1401 PINS (tps2553.md 2; Table 5-1 p.4, SOT-23 DBV; the WSON pinout is different): 1 IN +5V_PI, 2 GND, 3 EN AM_EN (active HIGH: TPS2553, not TPS2552; marking '2553', p.29), 4 /FAULT not connected (note 9), 5 ILIM AM_ILIM, 6 OUT AM_VBUS. SOT-23 has no exposed pad (p.36).",
        "2. CURRENT LIMIT, R1401 52.3 k 1 % (tps2553.md 8; p.16, p.17; R in k, I in mA): IOSmin = 25230 / R^1.016 = 452.8, IOSnom = 23950 / R^0.977 = 501.6, IOSmax = 22980 / R^0.94 = 557.1 mA; with the 1 % tolerance 448.3 / 501.6 / 562.4 mA (TI table p.20, p.21). IOSmin 448 mA must stay above the AudioMoth's peak current: NOT MEASURED (OPEN, tps2553.md concern 5). ILIM is never driven (p.19); R1401 at the pin, short traces (p.25).",
        "3. POWER-UP WITH NO PI: EN has no internal pull (p.6), so R1402 4.7 k holds the port OFF with the Pi off, booting or unplugged, and when halted ONLY with Pi EEPROM POWER_OFF_ON_HALT=1 (default WARM_STANDBY keeps PI_3V3 up, GPIO23 state NOT ON FILE: raspberry_pi_5_power.md l.29-41; OPEN). Bounding case, Pi booting with its pad pull-up (37 k min to 3.465 V, rpi5.md RP1 table): 3.465 x 4.7 / (37 + 4.7) = 0.39 V, under VIL 0.66 V (p.5) [calc]. Pi high: VOH 2.9 V min > VIH 1.1 V; 3.3 V / 4.7 k = 0.7 mA from the Pi pin.",
        "4. OUTPUT CAPACITORS: C1403 150 uF 20 % 10 V tantalum-polymer (10tpb150ml.md p.1; drawn + = pin P = AM_VBUS): USB 'at least 120 uF' (p.23) = 150 uF - 20 %; 5.3 V = 53 % of 10 V. C1404 100 nF at OUT (layout rule 2, p.25). Inrush: U1401 charges C1403 in current limit, 150 uF x 5.3 V / 0.448 A = 1.8 ms at IOSmin [calc]: normal start-up, not a fault (FAULT is not read, note 9). C1403 leakage 150 uA max flows only while U1401 is on. C1403 life calc (2000 h at 105 C, p.1) NOT DONE: OPEN; keep C1403 off U1401's copper (layout).",
        "5. INPUT: C1401 100 nF at U1401 pin 1 IN ('as close to the IC as possible', p.4; layout rule 1, p.25). C1402 10 uF local bulk for input transients (p.21; my addition, DC-bias curve NOT ON FILE). C1401 alone (90 nF at -10 %) is under TI's 0.1 uF minimum (p.5): C1401 AND C1402 both at pin 1 (layout requirement). +5V_PI 5.16 V set point (sheet 16) = 74 % of the 7 V abs max and under the 6.5 V recommended max (p.5).",
        "6. BLEED R1404 4.7 k: the TPS2553 has no output discharge (p.3, p.16): tau = 150 uF x 4.7 k = 0.71 s; to power-cycle the AudioMoth, firmware holds AM_EN low 3.5 s or more (5 tau). Costs 5.3 V / 4.7 k = 1.1 mA, 6 mW, only while on [calc].",
        "7. LOSS AND TEMPERATURE, U1401: PD = rDS(on) x I^2 (p.25) = 0.135 ohm (max, -40 to 125 C, p.6) x 0.562^2 A = 43 mW; RthJA 182.6 C/W (p.6) -> +7.8 C, Tj 78 C in 70 C box air [calc]. A dead short on AM_VBUS: 5.16 V x 0.562 A = 2.9 W, the part cycles on its 135 C in-limit thermal shutdown (p.7, p.15, p.18) until the short goes or AM_EN drops. Nothing on the board ends a SUSTAINED short (water in the port): FAULT is not read, so U1401 keeps cycling, about (135 - 70) / 182.6 = 0.36 W average with 2.9 W peaks, in the sealed box [calc]. Firmware to drop AM_EN when the AudioMoth is absent from USB, bounded retry: OPEN (RISKS).",
        "8. USB ESD AND DATA: D1401 USBLC6-2SC6 (usblc6-2sc6.md 2; Figure 1 p.1): 1 / 6 = I/O1 = AM_DP, 3 / 4 = I/O2 = AM_DM (each pair is ONE node inside: route the line through both pins, no stub), 5 VBUS = AM_VBUS, 2 GND. Clamp 12 V at 1 A, 17 V at 5 A (8/20 us), 3.5 pF max per line (p.2); at J1401, as close as possible (p.6). BOM must carry C7519 (ST), not a same-named clone. AM_DP / AM_DM: 90 ohm differential pair, short (SPEC B14).",
    ]},
    # ---- column B (bottom middle): notes 9 to 14
    {"at": m(100, TOP), "wrap": 82, "paras": [
        "9. NO-CONNECTS: U1401.4 /FAULT, open-drain fault output, read by nobody (critic 2026-12-03 M5, R1403 removed); an open-drain output only sinks (p.4) and leaks 1 uA max when off (p.7), so left open it drives nothing; TI gives no do-not-float rule (and no explicit 'may be left open'). J1401.5: fifth circuit, unused, gives the header its own count (D-014); the IP67 bulkhead shell has no termination (J1401.5 could carry it to GND): OPEN. J1402.5, J1402.6, J1402.7: unused, no terminal in the plug, header count only (critic 2026-11-29 M6). J1701.5, J1701.6: unused (D-014), free for a second LED line.",
        "10. CONNECTORS, JST GH 1.25 mm top entry SMT (connectors.md slot 7; GH p.3): J1401 BM05B-GHS-TBT to the IP67 USB bulkhead: 1 VBUS, 2 D-, 3 D+, 4 GND, 5 n.c. J1402 BM07B-GHS-TBT from a Pi USB port: 1 Pi VBUS (TP1402 only, deliberately unused), 2 D-, 3 D+, 4 GND, 5 to 7 n.c. J1701 BM06B-GHS-TBT to the button: 1 LED anode feed, 2 LED cathode, 3 / 4 button contacts, 5 / 6 n.c. Counts 5 / 6 / 7 so no plug mates a wrong header (D-014; CON-008 / CON-009 say 4-pin: WAITS FOR APPROVAL). 1 A per circuit at AWG 26, 0.8 A derated: 562 mA = 70 %. Pin 1: footprint audit PASS for BM05B / 06B / 07B-GHS-TBT (state/footprints.md l.75-77: No. 1 at the right, signal pads at the top). PV0 terminal names per circuit: NOT ON FILE (no PV0 datasheet), harness-end map OPEN. J1701.2 (PWM LED cathode) sits beside J1701.3 (PWRBTN_A) in one cable: crosstalk into J2 not assessed (RISKS).",
        "11. LED RING (D-030): PI_3V3 -> R1701 -> J1701.1 (UI_LED_A) -> ring -> J1701.2 (UI_LED_K) -> R1702 -> Q1701 drain (UI_LED_D). R1701 sits between the rail and the header so a harness short of pin 1 to GND cannot pull PI_3V3 down. I_LED = (3.3 V - VF - VDS) / (R1701 + R1702): values TBD, the PV0 datasheet (LED VF / current) is NOT ON FILE (OPEN; R1702 may be 0 ohm). If VF max is near 3.2 V, 3.3 V is not enough: anode from +5V_PI instead (RISKS). Lit while the Pi runs; OFF when halted ONLY with POWER_OFF_ON_HALT=1 (note 3). BTN_LED PWM frequency / duty: firmware settings, not fixed here. ONE colour on one GPIO: SPEC B17 says RGB, no D-entry yet (RISKS).",
        "12. Q1701 NX138BKVL (nx138bk.md 2, p.2): 1 G BTN_LED, 2 S GND, 3 D UI_LED_D. R1703 2.2 k gate pull-down (D-052): Pi booting 3.465 V x 2.2 / (37 + 2.2) = 0.19 V, under VGSth min 0.33 V at 85 C (Fig. 12 p.9 [curve]): LED OFF with no Pi. On: VOH 2.9 V vs VGSth 1.5 V max (p.7); RDSon 5 ohm max at VGS 2.5 V (p.7): 0.1 V at 20 mA. 1.5 mA from the Pi pin at 100 % PWM.",
        "13. BUTTON (D-030): J1701.3 / .4 are the two bare contacts of a momentary NO switch, on PWRBTN_A / PWRBTN_B to J1001.14 / .15 (sheet 16) and by the harness to the Pi 5 J2 pads. A press wakes a halted Pi or starts a clean shutdown; press and hold = hard shutdown (power-button.txt l.12-23). Neither contact touches board GND, a rail or a GPIO: J2's pad voltage, pull-up and ground pad are NOT PUBLISHED. The PV0 must be a MOMENTARY NO variant (latching = J2 held closed = hard shutdown): OPEN. Dry circuit on TIN GH contacts (jst_gh.txt l.106) and the PV0's default silver contacts: ground truth 16.1 asks gold, NOT MET (RISKS).",
        "14. ESD AT J1701: D1701 to D1704 PESD5V0S1BL (pesd5v0s1bl.md 2, Table 2 p.2: pin 1 K1 on the line, pin 2 K2 to GND; two diodes back to back, no polarity). VRWM 5 V, VBR 5.5 V min, IRM 100 nA max at 5 V, Cd 45 pF max, VCL 14 V at 12 A (Table 6 p.4). D1701 / D1704 on the J2 lines are FITTED (D-057). Keep them ONLY if both day-one tests pass (out/BRINGUP.md T18; bench marks, not datasheet values): (a) VOLTAGE: each J2 pad to Pi GND, open circuit, 5.0 V or less (VBR 5.5 V min); (b) STIFFNESS: each pad's short-circuit current to Pi GND 100 uA or more (pull-up 50 k or less at 5 V), so 100 nA IRM at 25 C is 0.1 % of it, AND the pad reads within 2 % of its open value with D1701 / D1704 fitted and the board at 70 C (hot IRM NOT ON FILE, p.5 curve not read). 45 pF x 50 k = 2.3 us, far below a press [calc]. Either fails -> remove D1701 / D1704.",
    ]},
    # ---- column C (bottom right, under the button block): notes 15 and 16 (round 2: column B ran too long)
    {"at": m(180, 160), "wrap": 60, "paras": [
        "15. TEST POINTS, expected: TP1401 AM_VBUS 0 V off (R1404 bleeds it in about 3.5 s), about 5.1 V on (5.16 V - 0.135 ohm x I). TP1403 AM_EN 0 V off, 2.9 to 3.3 V on. TP1402 Pi port VBUS: about 5 V while the Pi powers its USB port, connected to nothing else. No ground pad on this sheet: probe ground at a GND pad of C1403 / C1404. No pad on PWRBTN_A / B, UI_LED_K, BTN_LED: probe J1701.3 / .4 (or D1701 / D1704 pin 1), R1702 pin 1, R1703 pin 1.",
        "16. LABELS: AM_EN, BTN_LED, PWRBTN_A, PWRBTN_B to / from sheet 16 (J1001.13 / .16 / .14 / .15; the J1001 header map is on sheet 16). +5V_PI (5 V buck and its ideal-diode FET) and PI_3V3 (the Pi's own 3.3 V, J1001.11) are made / brought in and flagged on sheet 16, GND on sheet 11. BTN_LED and PWRBTN_A / B sit beside their parts, not in the left column, so no wire crosses the sheet (best practices A1). Sourcing: C1403 and J1401 / J1402 / J1701 LCSC numbers PROPOSED (OPEN_PARTS 6, 8); R1401 / R1402 / R1404 standard thick film, anti-sulfur not stocked (D-059). SPEC B14 still names a USB-A receptacle; this block uses GH headers (intent status).",
    ]},
]
