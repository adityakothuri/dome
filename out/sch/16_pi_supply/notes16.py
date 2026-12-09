"""Sheet 16 captions and numbered notes (SCHEMATIC_GUIDE 3.6, best practices B11-B16), read by make_table.py into the
table block `notes:` and turned into text ops LAST by notes_ops.py. Round 1, 9 Dec 2026; round 2 (critic 2026-12-08_sch_16_pi_supply_r1) same day; round 3 (critic r2: M1, M2, L1, L2, L3, H1 statement, cold read).
Sources: state/intent/B10_pi.yaml; TPS = tps56837.pdf (state/datasheets/tps56837.md); LM = lm74700-q1.pdf (lm74700-q1.md);
state/calcs/pi_rail.md, pi_uv_cut.md; rpi5.md; [calc] = arithmetic from the drawn values.
`at` is in GRID UNITS here (1 u = 1.27 mm) and converted below; a block's `at` is the baseline of its first line.
"""
U = 1.27


def m(x, y):
    return [round(x * U, 2), round(y * U, 2)]


NOTES = [
    {"at": m(20, 13), "lines": [
        "PI 5 V BUCK U1001 TPS56837 like TI Fig. 7-1 (TPS p.17), drawn turned 90 degrees: power pins on the top edge (MODE 10, PGND 9, VIN 8,",
        "BOOT 7, SW 6), control pins on the bottom edge (EN 1, FB 2, AGND 3, PG 4, SS 5) (Table 4-1, p.3). In: VBAT_SYS from sheet 15 (after R501).",
        "VBAT_SYS is protected upstream, not here: 26 V clamp D301 (sheet 15), pack fuses F301 / F321 (sheets 11 / 12), dock fuses F401 / F431 (13 / 14)."]},
    {"at": m(24, 23), "lines": [
        "C1007, C1008, C1009, C1015, C1016: 10 uF 50 V X7R 1206,",
        "Samsung CL31B106KBHNNNE, LCSC C89632. Five give 13.7 uF",
        "after DC bias at 14.6 V (calcs/pi_rail.md 5; TI: over 10 uF",
        "+ 0.1 uF, p.20). C1010: 0.1 uF 50 V X7R 0603 soft termination,",
        "Murata GCJ188R71H104KA12D, LCSC C161115, VIN 8 to PGND 9."]},
    {"at": m(152, 27), "lines": [
        "C1002, C1003, C1004: 22 uF 25 V X7R 1210,",
        "Murata GRM32ER71E226KE15L, LCSC C21397",
        "(TI C5 / C6 part, p.17, p.20)."]},
    {"at": m(222, 47), "lines": [
        "FB DIVIDER (TI Eq. 6, p.18): VOUT = VFB x",
        "(1 + R6 / R7). R6 = R1004 49.9 R + R1002",
        "75.0 k + R1020 909 R = 75.96 k, R7 = R1003",
        "10.0 k: 0.600 V x 8.596 = 5.158 V [calc].",
        "VFB 0.591 to 0.609 V (p.5): 5.071 to 5.245 V",
        "(calcs/pi_rail.md 3a, D-038). R1004 = TI R5",
        "(loop injection); R1005 0 R + C1001 150 pF",
        "= TI R8 / C10 feed-forward (Table 7-2 p.19).",
        "PI_FB goes back to pin 2 as a label (A1)."]},
    {"at": m(108, 84), "lines": [
        "SS: C1012 47 nF, tSS = 47 nF x 0.6 V / 6 uA = 4.7 ms (Eq. 1, p.13).",
        "PG: open drain, R1008 100 k to PI_5V_BUCK (TI R9, p.15), test pad only:",
        "no other block reads PI_5V_PG (intent: local net). PG sits ahead of Q1001."]},
    {"at": m(20, 89), "lines": [
        "UNDER-VOLTAGE CUT ON EN (TI Fig. 6-2, Eq. 2 to 4, p.14; calcs/pi_uv_cut.md 2): R1023 97.6 k from VBAT_SYS over R1007 10.7 k. EN 1.18 V rising",
        "(1.26 V max), 1.07 V falling (1.0 V min), Ip 1 uA + Ih 3 uA typ (p.5): START 11.85 V typ (11.59 to 12.94 V), STOP 10.44 V typ (9.36 to 10.83 V),",
        "hysteresis 1.41 V; EN 2.67 V at the 26.0 V bus clamp (5.5 V max, p.4). C1018 1.0 uF: tau = (97.6 k || 10.7 k) x 1.0 uF = 9.6 ms, so a 3.0 V,",
        "0.46 ms dish start-up dip reaches EN as 14 mV (0.14 V bus-equivalent, pi_uv_cut.md 5). JP1001 OPEN in use; FITTED (force-on, REL-009) R1022 86.6 k parallels R1023:",
        "EN 1.42 V at a 7.65 V bus, 5.05 V at 26.0 V, the rail runs down to the pack cut-off (pi_uv_cut.md 3)."]},
    {"at": m(160, 73), "lines": [
        "IDEAL DIODE U1002 LM74700-Q1 (SOT-23-6 DBV)",
        "+ Q1001 like TI Fig. 10-1 (LM p.16): source =",
        "ANODE (buck side), drain = CATHODE (Pi side),",
        "C1013 VCAP to ANODE, EN tied to ANODE.",
        "Q1001 glyph: 1 = S pins 1-3, 5 = D pins 5-8",
        "+ pad (stacked), 4 = G; body diode S to D."]},
    {"at": m(122, 100), "lines": [
        "from JP1002 (above): buck output after",
        "the isolation link; local PWR_FLAG (note 13)"]},
    {"at": m(250, 113), "lines": [
        "J1001 = Pi harness, board end (Molex 43045-2001, HAND-FIT:",
        "no JLC listing; gold terminals 43030-0002). Circuit k + 10 sits",
        "above circuit k: numbering checked in the footprint audit",
        "(state/footprints.md J1001, SD-43045-001 p.1, PASS).",
        "Harness: 22 AWG, 100 mm, one wire per terminal. Rating per",
        "circuit: board end 3.5 A at 22 AWG (UF3-PS p.8), Pi end",
        "C-Grid III 3 A. At 5 A: 2.5 A per +5 V circuit (71 % / 83 %,",
        "PLAN exception 12); GND 0.83 A per circuit (6 circuits).",
        "Pi end, 2 x 20 C-Grid III housing (rpi5.md 1). Circuit:",
        "signal, Pi GPIO, header pin. 1: P1_CHG_EN, GPIO17, pin 11.",
        "2: I2C_A_SDA, GPIO2, pin 3. 3: I2C_A_SCL, GPIO3, pin 5.",
        "6: P2_CHG_EN, GPIO27, pin 13. 7: SL_SW_EN, GPIO12, pin 32.",
        "12: CHG_VABS, GPIO24, pin 18. 13: AM_EN, GPIO23, pin 16.",
        "16: BTN_LED, GPIO13, pin 33. 17: ICHG_A_EN, GPIO22, pin 15.",
        "10 / 20: +5V_PI to pins 2 / 4. 11: PI_3V3 from pin 1 (or 17).",
        "4, 5, 8, 9, 18, 19: GND. 14 / 15: PWRBTN_A / B (panel",
        "button contacts) ARE on J1001.14 / .15 at the board end; at",
        "the Pi end these two wires leave the 2 x 20 housing as a",
        "2-wire tail to the Pi's J2 power-button pads (no header pin).",
        "Out: +5V_PI. In: PI_3V3 (the Pi's own 3.3 V, PWR_FLAG",
        "here), no series part: supplies the bus-A parts on sheets",
        "06 and 15 and the wing NTC bias R416 / R446 (13 / 14).",
        "No ESD / TVS parts on the harness lines (inside the box,",
        "intent J1001 note); no fuse on +5V_PI (note 4)."]},
    # ---------------- numbered notes ----------------
    {"at": m(20, 142), "wrap": 205,
     "title": "NOTES, sheet 16: Pi 5 V supply and Pi harness (block B10; D-016, D-029, D-030, D-038). Source: state/intent/B10_pi.yaml. TPS = tps56837.pdf (state/datasheets/tps56837.md), LM = lm74700-q1.pdf (lm74700-q1.md); calcs/pi_rail.md, calcs/pi_uv_cut.md; [calc] = arithmetic from the drawn values.",
     "paras": [
         "1. PURPOSE. U1001 bucks VBAT_SYS (9.2 to 14.6 V, 26.0 V clamp) to PI_5V_BUCK 5.158 V nominal for the Pi 5 (5 A design load). It turns itself on and off from the bus voltage alone (EN divider, no firmware). JP1002 links the buck to the ideal diode U1002 / Q1001, which feeds +5V_PI to the Pi's 5 V header pins over J1001 and blocks backfeed from the Pi's own USB-C (PRT-006). J1001 also carries bus A (I2C) and the Pi GPIO enables to sheets 06, 07, 13, 14, 15, 17, 18, and brings the Pi's 3.3 V in.",
         "2. REFERENCE CIRCUITS. U1001 = TPS Fig. 7-1 (p.17): CIN across VIN / PGND, BOOT 0.1 uF through R4 0 R (here R1006 / C1011), L1, COUT, R5 / R6 / R7 divider with R8 + C10 feed-forward, PG pull-up, CSS, RMODE; TI's EN divider R1 / R2 is our R1023 / R1007 (Fig. 6-2, p.14). Pins (Table 4-1, p.3): 1 EN, 2 FB, 3 AGND, 4 PG, 5 SS, 6 SW, 7 BOOT, 8 VIN, 9 PGND, 10 MODE; no exposed pad (p.3, p.31). Differences from the figure: RMODE R1001 10.0 k (TI 30.1 k): 500 kHz, ILIM-1 instead of ILIM (Table 6-1 p.13); the light-load mode is Eco, fixed by the part number TPS56837, not by MODE (p.1, p.16); 5 input capacitors (TI 2), 3 output capacitors (TI 2 + 3 DNP), R6 split in two (75.0 k + 909 R), PG pulled to the buck output. U1002 = LM Fig. 10-1 (p.16), DBV pins (Table 5-1, p.3): 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE. Q1001 BSC014N04LS: pins 1-3 S, 4 G, 5-8 D + the drain pad (bsc014n04ls.md).",
         "3. LOSS AND TEMPERATURE at 5 A, 45 C ambient (calcs/pi_rail.md 11). U1001 + L1001 together 0.80 / 1.08 / 1.36 W at 97 / 96 / 95 % (TPS Fig. 7-2 p.21, 12 V curve); L1001 copper alone 0.30 to 0.39 W (11.8 mohm max). U1001 junction 77 C on TI's EVM figure (30 C/W, p.5), 118 C on the JEDEC figure (68.1 C/W), 137 C (FAIL against 130 C) only on a via-less JEDEC board at 95 %: the PGND via array and wide pours on pins 8 / 9 are mandatory layout items (no thermal pad: heat leaves through VIN, PGND, SW). L1001 71 C on a 60 C board (ASSUMED 40 C rise at 9.5 A). Q1001 regulated drop 13 to 29 mV (LM p.6): 0.10 W typ, 0.145 W max, 52 C. JP1002 1 mohm: 25 mW. U1002 under 4 mW. Body-diode state (U1002 not enhancing): 0.72 to 0.85 V x 5 A = 3.6 to 4.25 W, above the FET's limit if continuous: the junction reaches 130 C after about 40 to 52 s (pi_rail.md 9, first-order on an ASSUMED 2.2 J/K of board copper; nothing on the board limits that time). Every start passes through it for 2.7 ms typ / 5.8 ms worst [calc, pi_rail.md 9: 75 us + C1013 0.1 uF x 6.6 V / 250 uA (pump current at a 5.1 V anode, LM Fig. 7-5 p.8); worst 7.7 V UVLO release / 135 uA (p.7)]. That state is NOT detected on the board (PG sits ahead of Q1001; the Pi sees only a 0.7 V lower rail): bring-up check in note 10; no bypass or external-5 V pads (owner item, RISKS sheet 16). Not in this figure: the PGND via count and pour area have no numbered layout requirement yet (RISKS sheet 16).",
         "4. CURRENT LIMIT. The only limit is U1001's valley limit, ILIM-1 6 / 7.2 / 8.5 A (R1001 10.0 k, Table 6-1 p.13, p.5): load limit 6.6 to 9.8 A [calc, pi_rail.md 10]. Between 5 A and 9.8 A nothing trips (PLAN exception 10): J1001's two +5 V circuits then carry up to 4.9 A each; at 5 A they carry 2.5 A each (PLAN exception 12). A hard short hiccups (65 % UVP, 256 us, retry after 49 ms, p.15). In that band L1001 can reach 134 C against its 125 C rating (PLAN exception 10, MWSA1004S p.1 -40 to +125 C) with no time limit; the owner accepted it. L1001 Isat 12.8 A max (MWSA1004S p.8): fault peak 11.6 to 11.9 A = 93 %. Alternative inductor IHLP4040DZER3R3M01: an open owner item (intent F-36, RISKS sheet 16); MWSA1004S-3R3MT is the drawn part. U1001 internal: output OVP at 125 % (32 us deglitch), thermal shutdown 165 C typ, 30 C hysteresis (TPS p.6). NO OVERVOLTAGE CUT ON +5V_PI: U1001 sees its output only through FB (no other sense pin, Table 4-1 p.3; OVP 'higher than 125 % of the target', p.15), so an open R1004, R1002 or R1020, a shorted R1003 or a shorted high-side FET drives +5V_PI toward VBAT_SYS (up to 14.6 V, 26.0 V clamp) without an OVP trip; U1002 has no overvoltage function (LM Table 5-1 p.3); the Pi 5's input maximum is NOT ON FILE (rpi5.md 2). Owner item (RISKS sheet 16). Bring-up T16 (out/BRINGUP.md) proves the buck at TP1001 with the Pi harness unplugged before a Pi is connected.",
         "5. OUTPUT WINDOW. Buck 5.071 / 5.158 / 5.245 V (note FB caption). At the Pi pins through the 100 mm harness (6 GND circuits): 4.880 V worst at 5 A (floor 4.86 V), 5.232 V max at no load (ceiling 5.25 V, CM5 figure) (calcs/pi_rail.md 3a). This is outside PWR-007's 5.1 V +/-2 % (requirement conflict D-038, put to the owner) and 4.880 V is under MEC-001c / SPEC 1.3 '>= 5.0 V at the header at 5 A' (no ruling yet, RISKS sheet 16). The 191 mV worst drop includes JP1002 (5.1 mV, pi_rail.md 3 'What is included'), so both margins are 18 mV. Not in the margins (no number read): load-step overshoot and dip, the Eco-mode light-load offset, line and load regulation (pi_rail.md 3); ripple 9.6 to 15 mV p-p fits (3a). Bench: Pi pins at 0 A and a 0 to 5 A step on board 1.",
         "6. IDEAL DIODE. Gate pump: LM p.7 guarantees 8 V min only at V(ANODE) = 3.2 V, and 10.8 to 13.9 V (turn-on / turn-off) at the 12 V test anode; no row covers our 5.1 V anode, so the pump voltage here is NOT characterised: bench item T16 (VCAP to ANODE at a 5.0 V anode, pi_rail.md CONCERNS 8). Q1001 VGS(th) 2.0 V max, +/-20 V rating (70 % of it at the 13.9 V maximum drive). Q1001 at 1.9 mohm max is below TI's 4 to 10 mohm window (rule 5, p.17): the controller holds 13 to 29 mV at every load (a judgement, pi_rail.md 9 concern 7). VCAP: C1013 0.1 uF nominal = the 0.1 uF minimum (LM p.5) with no margin: its -10 % tolerance and its DC bias at 10.8 to 13.9 V are not counted (no DC-bias curve on file for CC0603KRX7R9BB104; RISKS sheet 16); 10 x Ciss = 60 nF uses Ciss 6020 pF max at VDS 20 V (bsc014n04ls.md), and Ciss is higher near VDS 0 V, where the enhanced FET sits (p.17). ANODE >= 22 nF: C1017 0.1 uF at pin 6 (with JP1002 in, C1002 to C1004 too). CATHODE >= 0.1 uF: C1006 at pin 4 + C1005 22 uF at J1001 (p.5). Reverse: Pi on its own USB-C at 5.25 V with our rail off: about 3.2 uA at 25 C into U1002 / Q1001 (2.2 uA + 1 uA), turn-off 0.45 typ / 0.75 us max (p.6, p.7). Nothing else sits on +5V_PI. EN tied to ANODE: U1002 is never switched; EN low would leave the body diode conducting, so U1001's EN is the only off control.",
         "7. POWER-UP, NO PI. The rail comes up by itself once VBAT_SYS passes 11.85 V typ and goes off below 10.44 V typ (PLAN exception 2). Soft start 4.7 ms, then the LM74700 gate pump enables after 2.7 ms typ (body diode meanwhile, note 3). The Pi boots on power (WAIT_FOR_POWER_BUTTON = 0, rpi5.md 13). With the Pi off or halted (POWER_OFF_ON_HALT = 1) PI_3V3 is off and every GPIO line on J1001 reads low: each has its pull-down at the part it drives (sheets 07, 13, 14, 17, 18), so the charge enables, the Starlink switch and the AudioMoth switch are off. While the Pi BOOTS, PI_3V3 is ON before its software sets the lines: the GPIOs are inputs with their reset default pulls (per-pin default NOT ON FILE, rpi5.md 1), and only those pull-downs hold the enables low, each sized against the Pi's 37 k minimum pull-up (e.g. dock enables R429 / R459 2.7 k: 3.465 V ASSUMED x 2.7 / 39.7 = 0.24 V, under U407 / U437's 0.3 V, sheets 13 / 14). I2C_A_SDA / SCL idle high on the Pi's 1.8 k pull-ups.",
     ]},
    {"at": m(206, 152), "wrap": 125,   # round 2: 3 u lower; round 3: 7 u lower again, below the J1001 caption with signal names
     "paras": [
         "8. DECOUPLING AT THE PIN. C1010 VIN 8 / PGND 9; C1011 BOOT 7 to SW 6 (0.1 uF X7R >= 10 V, p.3, p.21; R1006 0 R = TI R4); C1012 SS 5; C1018 EN 1; C1013 VCAP 1 to ANODE 6; C1017 ANODE 6; C1006 CATHODE 4.",
         "9. RATINGS AT THE 26.0 V BUS CLAMP (D301, sheet 15). U1001 VIN 81 % of 32 V abs max (PLAN exception 22). Input capacitors 52 % of 50 V (29 % at 14.6 V): over the 50 % rule, no exception names the ratio yet (PLAN exception 9 covers their standard termination only; RISKS sheet 16). C1018 2.67 V (5.05 V with JP1001) = 20 % of 25 V. Output capacitors 5.25 V = 21 % of 25 V. R1023 sees up to 23.3 V and R1022 21 V: 0402 working-voltage rating NOT ON FILE (maker page owed; distributor listing 50 V; RISKS sheet 16).",
         "10. TEST POINTS (expected). TP1005 PI_5V_EN = 0.0988 x VBAT_SYS + 39 mV running: 1.30 V at 12.8 V, 1.48 V at 14.6 V; the buck stops below 1.07 V (it reads about 1.0 V there, not 0 V) [calc]. TP1004 PI_5V_PG = PI_5V_BUCK when good, 0 V off or in fault (p.15, p.16). TP1001 dummy-load pads (+ = PI_5V_BUCK, - = GND): 5.071 to 5.245 V; with JP1002 out, load the buck here. TP1002 +5V_PI = PI_5V_BUCK - 13 to 29 mV; bring-up: 0.7 V across JP1002.2 to TP1002 means the body diode (pi_rail.md 9). TP1003 PI_3V3 3.3 V with the Pi up. Bring-up T16 (out/BRINGUP.md): Pi harness unplugged, TP1001 5.071 to 5.245 V into a dummy load, VCAP to ANODE across C1013 recorded (gate drive needs it above the 7.7 V UVLO release max, LM p.7), then the Pi.",
         "11. FALLBACKS. JP1002 (1 mohm 2512, FITTED; a link only, not a current-sense part: nothing measures across it): remove to isolate the buck from the Pi side (REL-006); FB stays on the buck side. JP1001: force-on (REL-009), note EN caption.",
         "12. NO-CONNECTS, PADS. None on this sheet: every J1001 circuit is used. Q1001's drain pad is +5V_PI, not GND. U1001 / U1002 have no exposed pad.",
         "13. LABELS, RAILS, ERC. Global: P1 / P2_CHG_EN, ICHG_A_EN to 07 / 13 / 14; I2C_A_SDA / SCL to 06 / 15; CHG_VABS to 06; SL_SW_EN to 17; AM_EN, BTN_LED, PWRBTN_A / B to 18 (refs beside the labels). PWR_FLAGs: +5V_PI at Q1001 D / U1002 CATHODE, PI_3V3 at J1001.11, and a local one on PI_5V_ANODE (fed only through L1001 / JP1002, RISKS sheet 16). ERC pending, not waived: labels of sheets 17 / 18.",
         "14. GROUND. AGND 3 and PGND 9 are one net; the AGND parts (R1001, R1003, C1012, R1007, C1018) join PGND at one point by layout (p.3, p.23).",
     ]},
]
