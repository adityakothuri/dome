NOT FIT for sign-off of sheet 07 and the move to sheet 08: 0 CRITICAL, 0 HIGH, 6 MEDIUM, 8 LOW. The cold read has one wrong answer (q4) and 11 "unclear" items. Guide 4 and mega prompt 18.4 need a notes revision and a new cold read.

# Critic, sheet 07_charger_ichg, round 1 (2026-12-08)

Inputs: `out/schematic/07_charger_ichg.pdf` (19:53, same timestamp as the .kicad_sch), `kicad/dome-a-core/07_charger_ichg.kicad_sch`, `out/sch/07_charger_ichg/`, intent, `calcs/ichg_hw_ceiling.md`, `datasheets/bq25756.md`, `datasheets/nx138bk.md`, `refs/datasheets/txt/bq25756.txt`, `refs/datasheets/txt/yageo_rt_2004.txt`, `intent/rules.yaml`, `out/BRINGUP.md`, RISKS, DECISIONS, PLAN.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| M1 | MEDIUM | design | no | The "off" test for the Pi-driven FETs is wrong. It compares the gate (0.236 to 0.25 V) with VGS(th) min 0.33 V at 85 C, but VGS(th) is defined at ID = 250 uA. A minimum-threshold NX138BK 80 mV below that point still conducts in subthreshold. | Note 6; `nx138bk.md` 5: VGS(th) at 250 uA (p.7), Fig. 12 min line 0.33 V at 85 C, Fig. 7 slope about 0.14 V/decade. Gate level from `rules.yaml` e9: the Pi default pull-up is ASSUMED on every line, "which pull each GPIO gets after reset is NOT ON FILE". My estimate (Python; stacked pair, 3 legs, KICHG max): 85 C gives 20 to 33 uA per pair, R at pin 15.3 to 12.7 k, ceiling **3.4 to 4.1 A** instead of 2.30 A. 70 C gives 2.7 to 3.2 A. 25 C gives 2.33 to 2.41 A. This is an extrapolation from typical-shape figures, not a datasheet limit. | The no-firmware ceiling is the hardware protection for the A packs (3.45 A max) when the Pi is stuck in its bootloader in a hot box. The claimed 2.30 A max is not shown at the corner the sheet itself picks. Settle with any one of: a bench test of an NX138BK pair at 85 C with VGS 0.25 V and VDS 1.4 V; a smaller pull-down (93.6 uA x 1 k = 0.09 V); or the Pi 5 reset pull states put on file (if pull-down, the gate sits near 0 V and the issue is gone). |
| M2 | MEDIUM | design | no | One open pull-down defeats the no-firmware ceiling: R180 here, or R429 / R459 on sheets 13 / 14. With the pull-up the design assumes during Pi boot, the line rises to about 3.3 V. The A chain turns on (8.44 k, 6.17 A for the pair, with no firmware to split it) or a dock leg turns on (6.81 k, 7.64 A). The single-fault scan covers capacitors and FETs only. The only drawn check of R180 cannot fail. | RISKS line 90 ("one failure of any capacitor or FET"). Note 10: "TP117 ICHG_A_EN: 0.25 V max with the Pi off". With the Pi off its pads are unpowered (`rules.yaml` e9_source), so TP117 reads 0 V with or without R180. `out/BRINGUP.md` lines 36 to 58 have no pull-down presence check. A missing or tombstoned 0402 is a common assembly defect. | Add a resistance check: TP117 to GND = 2.70 k, Pi unplugged (and J1001.1 / J1001.6 for R429 / R459), in note 10 and BRINGUP. Owner ruling on whether a pull-down open plus a Pi stuck in boot is an accepted exposure. |
| M3 | MEDIUM | drawing | no | Note 3 says "One A path open only: ... 2.30 A max = 67 % of the 3.45 A A-pack maximum" without "and no dock line high". The sheet never says what a dock is or what its pack can take, so the 7.64 A dock ceiling cannot be judged from the page. | `calcs/ichg_hw_ceiling.md` 2 table: that row is "no dock line". Same file, section 4: an A pack can see 7.64 A (222 %) on a dock-line state. The cold reader wrote "Without all three, A charging stays at the 2.30 A ceiling" (q4 item 4, wrong) and listed the dock as unclear item 1. | Note 3: add "and no dock line". Note 7: state that with a dock line high the A packs share the 7.64 A ceiling and only firmware splits it. One line saying dock = wing pack (D-082, 6.6 A max, 7.64 A = 116 %). |
| M4 | MEDIUM | design | yes | Q112 / Q113 (A-window enables) are single FETs. One short makes the A-pair state reachable with one pack out of its window (up to 6.17 A into one pack with a hung Pi). | RISKS sheet 07 item 1; sheet note 5; intent nets CHG_ICHG_A1..A3 have no TP. | Owner: accept under exception 11, or double them or add pads (D-entry). See L1: the bring-up part of this item is contested. |
| M5 | MEDIUM | design | yes | R181 / R114 / R179 (Yageo RT 0.1 %) set every ceiling and are not anti-sulfur (mega prompt 16.1). The RT datasheet on file gives the precision mode as -10 to +85 C, not the required -40 C. | RISKS sheet 07 item 2 and sheet 06 M5. `yageo_rt_2004.txt` Table 3 (p.4): "-10 C to +85 C for precision type; -55 C to +125 C for standard". RT0603: precision 1/32 W, standard 1/10 W. At 0.59 mW the dissipation is not the limit, but tolerance below -10 C is not covered. | Owner / D-entry: an anti-sulfur 0.1 % part (for example the Vishay TNPW family named in RISKS sheet 04 H2; stock not checked by me) or an exception naming these three. |
| M6 | MEDIUM | design | yes | `scripts/netlist_diff.py`, the GUIDE 4 gate, still does not compare LCSC / MPN / footprint. | Seed b (R181 LCSC changed to C999999): netlist_diff "differences: 0, RESULT: IDENTICAL". The interim `fields_pads_check.py` FAILs it. Carried from sheet 03 H4 / M2. | Tool owner: fold the fields check into netlist_diff.py. |
| L1 | LOW | drawing | no | Note 5 ("Q112 / Q113 ... not found at bring-up") and RISKS sheet 07 item 1 contradict `out/BRINGUP.md` line 57. That line drives TP310 or TP330 alone with TP117 at 3.3 V and requires TP118 to stay 22.61 k, which finds either short. | BRINGUP.md lines 43, 57; sheet note 5; cold-reader unclear item 8. | Reconcile. Either the BRINGUP step works (then delete "not found at bring-up" from note 5 and RISKS), or it does not (an unpowered U104 / U304 may clamp the 5 V-via-100 k drive), and then BRINGUP must say so. |
| L2 | LOW | drawing | no | Note 9 says "maker datasheet NOT ON FILE for R181 / R114". `refs/datasheets/yageo_rt_2004.pdf` covers RT0603, code B = 0.1 %, D = 25 ppm/C, 07 = 7-inch reel. | `yageo_rt_2004.txt` ordering code lines 40 to 75, Table 3. Same wording in intent sourcing (D-entry needed for the intent text). | Cite the file and its -10 to +85 C precision range in note 9. |
| L3 | LOW | drawing | no | Note 6 quotes a "93.6 uA Pi pad bound" without its source or the fact that it is ASSUMED. Note 5's "0.3 uA x 1 M = 0.3 V" uses the 25 C IGSS; hot IGSS is not on file, and `nx138bk.md` concern 4 warns about megohm gate resistors. | `rules.yaml` e9 (37 k min pull-up, rail +5 % ASSUMED); `nx138bk.md` 5 and 11.4; cold-reader unclear item 11. A weaker on-drive is fail-safe (the leg resistance rises, so the ceiling falls). | Cite rules.yaml e9 and "ASSUMED default pull-up" in note 6. Mark the 0.3 V as "25 C". |
| L4 | LOW | drawing | no | The A-path enables (A1_CHG_EN, A2_CHG_EN, ICHG_A_EN) enter from the right edge (x 289 to 302 mm), against 18.2 / GUIDE 3.1 (inputs on the left). All six global labels use the bidirectional shape, although five are inputs to this sheet. | Label coordinates and `(shape bidirectional)`, `07_charger_ichg.kicad_sch` lines 1829 to 1975. Note 2 explains the ladder, not this. | Use input-shaped labels, and either move the A enables to the left or add a BP A1 note that this is deliberate. |
| L5 | LOW | drawing | no | The sheet does not state the hung-Pi exposure time (about 5 s kernel watchdog, D-078) or the ICHG_REG POR value (20 A, so with no firmware the pin alone limits). The cold reader could not find either. | DECISIONS D-078; `bq25756.md` 5.2 (POR 20000 mA, p.39); cold-reader unclear items 5 and 9. | Add one clause each to notes 6 and 7. |
| L6 | LOW | design | yes | ERC: isolated_pin_label on A1_CHG_EN and A2_CHG_EN (sheet 07). This is not in the brief's expected list. It is interim: the partners are on sheets 08 / 09, not drawn yet. | kicad-cli ERC re-run: 3 errors / 4 warnings. Copper verify gives the same. RISKS sheet 07 item 4. Not waived. | Clears when 08 / 09 are drawn; re-check then. The PI_3V3 / VBAT_SYS errors belong to sheet 06 (carried there). |
| L7 | LOW | design | yes | KICHG is specified only at 10 k / 5 k / 3.33 k; the no-firmware 22.61 k is outside that range. | `bq25756.txt` line 494 to 498; D-077 item 3. | Bench item, open. |
| L8 | LOW | design | yes | Hung Pi with lines latched high: up to 7.64 A until the watchdog. Owner-accepted (exception 11). The PLAN text is stale (232 % of 3.3 A against 116 % of 6.6 A). | PLAN line 56; `ichg_hw_ceiling.md` 4; RISKS sheet 07 item 3. | Owner: align the PLAN text. |

## Cold-read grades

| Q | Grade | Why / what on the drawing misled |
|---|---|---|
| q1 | correct | Function, equation, every input, all local nets and test points match intent (U101.9 / R181 / TP118 on CHG_ICHG; enables and pull-downs as in intent nets). |
| q2 | correct | Leg topology, values and ceilings (2.12 / 2.21 / 2.30, 5.68 / 5.92 / 6.17, 7.04 / 7.34 / 7.64 A) match intent and my recompute. 0.59 mW in R181 is correct. |
| q3 | correct | Reproduces intent and note 6 faithfully. The claim itself is challenged by M1 (subthreshold) and M2 (open pull-down); the reader cannot be faulted. |
| q4 | wrong | Item 4: "Without all three, A charging stays at the 2.30 A ceiling". False whenever a dock line is high (7.64 A ceiling, shared by any pack taking charge). Caused by note 3 dropping "no dock line" (M3). Item 5 ("1 M on every FET whose drain is on ... the A chain") is loosely right: Q117's drain is on A4 and has none; note 5's wording invites this. The rest is correct. |
| q5 | correct | Dock legs without a resistor, the doubled-FET / 1 M asymmetry, the DNP RC behind R181, KICHG outside its range, the thin gate margin: all real and correctly explained. |
| unclear 1 (dock / 7.64 A) | defect | M3. |
| unclear 2 (R429 / R459) | acceptable | Named with sheet numbers in note 4; values are on sheets 13 / 14. |
| unclear 3 (comparator logic) | acceptable | Belongs to sheets 08 / 09; note 4 gives the window. |
| unclear 4 (REGN at power-up) | defect, minor | Intent says "REGN off = low" for A1_CHG_EN; add it to note 4. |
| unclear 5 (U101 enable / ICHG_REG POR) | defect | L5. |
| unclear 6 (R181 / R114 datasheet, sulfur) | defect | L2, M5. |
| unclear 7 (KICHG at 22.61 k) | carried | L7. |
| unclear 8 (Q112 / Q113 detection) | defect | L1. |
| unclear 9 (watchdog time) | defect | L5. |
| unclear 10 (ground return, layout) | acceptable | Layout item, out of schematic scope. |
| unclear 11 (93.6 uA source) | defect | L3, and see M1. |

## What I verified and found correct
- Netlist: fresh `kicad-cli sch export netlist`, then `netlist_diff.py --refs 07_charger_ichg`: 25 parts, 52 pins, IDENTICAL. Every net of the 25 refs matches intent (CHG_ICHG, CHG_ICHG_N, _A1.._A4, _D1/_D2, _G1.._G5, _RC, enables).
- `fields_pads_check.py` on my netlist: PASS (footprint, LCSC, MPN, pad-by-pad nets).
- NX138BKVL pins 1 G, 2 S, 3 D (`nx138bk.md` 2, p.2) against `sch_read` Q112 (`Q_NMOS_GSD`: 1 G, 2 S, 3 D, drain at the top). All 8 FETs are drawn drain up and source down.
- BQ25756 pin 9 = ICHG; KICHG 48 / 50 / 52; VREF_ICHG 2.0 V; "RICHG pulled to GND disables the hardware limit"; lower-of-pin-and-register (`bq25756.txt` lines 220 to 230, 407, 494 to 502, 1566 to 1590). R102 = 5 mohm, as KICHG requires.
- Ceilings recomputed with 0.1 % tolerance: 22.61 k gives 2.12 / 2.21 / 2.30 A; 8.442 k gives 5.68 / 5.92 / 6.17 A; 6.81 k gives 7.04 / 7.34 / 7.64 A. The intent R179 note (5.66 / 6.18) is stale text, not a drawing error. D-G short case 22.37 k gives 2.33 A.
- RT ordering code B = 0.1 %, D = 25 ppm/C (`yageo_rt_2004.txt`). DNP R137 / C134 crossed and explained. 1 M parts are AF anti-sulfur.
- ERC: kicad-cli and Copper agree (3 errors, 4 warnings). Sheet 07 contributes only the two isolated-label warnings (L6). The GND power_pin_not_driven is the expected item.
- The PDF matches the current .kicad_sch (same timestamp, same text).

## What I could not verify
- NX138BK subthreshold leakage at 70 to 85 C. M1 is an extrapolation from typical-shape figures; no datasheet row exists.
- Raspberry Pi 5 GPIO17 / 22 / 27 pull state after reset (NOT ON FILE in the project as well).
- Hot IGSS of the NX138BK.
- Whether BRINGUP line 57's drive of A1_CHG_EN / A2_CHG_EN works on an unpowered board.
- KICHG at 22.61 k. Layout and the ground return.
- `sch_style_check.py`: not seeded by me; its PASS is the author's output.

## Checks of the checkers
- Seed a (Q110 pins 2 and 3 swapped in the netlist): netlist_diff DIFFERENT (8); fields_pads_check FAIL (2). Caught.
- Seed b (R181 LCSC changed): netlist_diff IDENTICAL (missed, M6); fields_pads_check FAIL. Caught only by the interim script.
- Note 10's TP117 "0.25 V max with the Pi off" check cannot fail (M2).
- Re-ran ERC and the diff; the stored outputs in `out/sch/07_charger_ichg/` match mine.

## Scores
- Electrical correctness 8/10: every pin on its intent net. The no-firmware ceiling claim is not proven at its own worst corner (M1).
- Protection and safety 6/10: R181 floor is sound. Single open pull-down and subthreshold leakage are both uncovered (M1, M2), plus the single Q112 / Q113 (M4).
- Thermal 9/10: microwatt parts. The only thermal effect is the FET leakage of M1.
- Manufacturability 7/10: Extended FETs (stock 9,980), RT parts not anti-sulfur, and a 0402 pull-down whose absence is not tested.
- Testability and bring-up 6/10: good midpoint pads. Pull-down presence is not tested, and the sheet and BRINGUP disagree on Q112 / Q113.
- Documentation and traceability 7/10: dense, cited notes, but one misleading omission (M3) and a false "NOT ON FILE".
- Schedule realism 6/10: the fixes are notes plus a bring-up line, about an hour, but M1 / M2 need an owner ruling on a day that is already past Gate 3 planning (Dec 8).
