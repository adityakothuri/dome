# R2 review: mechanical interfaces and documents, run 1 (18 Dec 2026)

Round-2 reviewer, read-only. Scope: five leads given by the audit lead (dock connector, polarised-part assembly orientation, sheet-note numbers, fab pack vs design, lid thermal blocks). No kicad-cli or Copper was run. The saved board was parsed read-only with kipython (pcbnew), one job at a time. I did not read state/CRITIC/, audit/critic/ or any other review.

Helper scripts and their stored output (all under `audit/tools/`):
- `r2_mech_dock.py` -> `r2_mech_dock_out.txt`: dock contact current and temperature (lead 1)
- `r2_mech_polarity.py` -> `r2_mech_polarity_out.txt`: pads, nets and silk polarity marks of 33 polarised parts (lead 2)
- `r2_mech_claims.py` -> `r2_mech_claims_out.txt`: 21 sheet-note claims against the datasheet text and ALL.txt (lead 3)
- `r2_mech_fabpack.py` -> `r2_mech_fabpack_out.txt`: fab BOM / CPL against the audited BOM, ALL.txt and the board (lead 4)
- `r2_mech_lidblocks.py` -> `r2_mech_lidblocks_out.txt`, `r2_mech_lidgaps.py` -> `r2_mech_lidgaps_out.txt`: User.2 lid-block areas, what sits under them, exposed-copper gaps (lead 5)

Enclosure-side sources (read-only): `~/dome/dome_cad/v2/` refine/BOM.md, refine/BOM_FLAT.md, refine/BUILD_GUIDE_FLAT.md, refine/ASSEMBLY.md, refine/CURRENT_STATE.md, layout/kit_refine.json, pcb_envelope/dock_carrier.json, pcb_envelope/heat_path.json, state/BOARD_V19_REPLY.md, state/RISKS.md, MANUFACTURING.md, refs/connectors/millmax_maxnetic/*.pdf.

## 1. Pin tables (board side of the dock; no IC in scope)

| Pin | Function | Net (audit/blocks/ALL.txt) | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| J401.1 | dock R power, - | GND | HARNESS cavity 1 = - | OK | ALL.txt line 808; out/HARNESS.md line 20 |
| J401.2 | dock R power, + | /13_dock_r/P1_PORT -> F401 -> P1_PK | cavity 2 = + | OK | ALL.txt lines 809, 1769; HARNESS line 20 |
| J402.1 / .2 | dock R wing NTC | P1_NTC / P1_NTC_RTN | not polarised | OK | ALL.txt lines 810-811; HARNESS line 41 |
| J431.1 | dock L power, - | GND | cavity 1 = - | OK | ALL.txt line 812 |
| J431.2 | dock L power, + | /14_dock_l/P2_PORT -> F431 -> P2_PK | cavity 2 = + | OK | ALL.txt lines 813, 1785 |
| J432.1 / .2 | dock L wing NTC | P2_NTC / P2_NTC_RTN | not polarised | OK | ALL.txt lines 814-815 |

Maxnetic cup map (enclosure side, both docks, spring half and target alike), counted from the lid end: 1 +, 2 +, 3 NTC, 4 NTC, 5 -, 6 - (layout/kit_refine.json `dock.pin_map`; refine/BUILD_GUIDE_FLAT.md section 6 table; refine/BOM.md line 47). Not palindromic: reversed end for end it reads - - NTC NTC + +, so a reversed mate puts the pack + on the board's GND lead and the pack - on P1_PORT / P2_PORT.

## 2. Findings

```
ID: R2M-001
Severity: MAJOR
Block / sheet / refs: B4 docks, sheets 13 / 14; J401 / J431 harness; Maxnetic 878-22-006-00-011101 (A) / 879-20-006-00-011000 (wing)
Fact: Two Maxnetic pins per pole carry the whole dock current (cup map 1 +, 2 +, 5 -, 6 -; kit_refine.json dock.pin_map). Maker figures: 7.2 A per pin, "a de-rated value based on an individual pin in free air" (pr710 PDF p.2); 9 A per pin at 30 C rise (878-22-006-00-011101.pdf p.3 note 6); 25 mohm max contact (p.2); operating range -55/+80 C (p.1; 879-20-006-00-011000.pdf p.1). The target half's current rating is "Application Specific" (879 PDF p.2). The spring half is potted in RTV in the pod (refine/ASSEMBLY.md line 22), not in free air. Board currents: one wing carrying the station's design load 7.4 A is "a normal operating state" (state/DECISIONS.md line 695); charge ceiling 7.64 A (DECISIONS line 603); dock leads typed at 12.59 A (PROGRESS line 311). Board design environment 70 C air (state/calcs/thermal.md line 11, header line 19).
Conclusion: One pin open (a bent, contaminated or under-stroked pin; nothing on the board can see it, because the per-pack monitor reads the total) puts 7.40 A on one pin at the design load = 102.8 % of the derated per-pin rating, and 7.64 A (106.1 %) at the charge ceiling. With the only published thermal point scaled by I^2 (ASSUMED), the pin runs about 20 K over its air: 90 C in 70 C box air, over the connector's 80 C limit. In the 12.59 A band even equal sharing gives 6.29 A per pin (87 % of 7.2 A), about 85 C in 70 C air (over 80 C) and about 4 W of contact loss inside an RTV-potted pod; one pin open there is 175 % of rating. Mill-Max also warns the magnets lose strength with heat (878 PDF p.1 note, p.3 note 2), which lowers contact force exactly when the pin is hot.
Unknown: the real air temperature at the pod (it sits on A's outer wall inside the wing pocket, not in A's 70 C air); RTV-potted rise vs free air; contact force at the home position (wing "0.2 mm short of it at home", D23 in enclosure state/DECISIONS.md line 27, vs the rated "@ Mid-Stroke"); end-of-life contact resistance (not on file).
Evidence: r2_mech_dock_out.txt lines 2-7; pr710_-_expanded_line_of_4mm_maxneticr_connectors_ms_1.pdf p.2; ~/dome/dome_cad/v2/refs/connectors/millmax_maxnetic/878-22-006-00-011101.pdf p.1-3, 879-20-006-00-011000.pdf p.1-2.
Fix: give each pole at least three pins with one open: add a second 6-position Maxnetic pair per dock wired 3 + / 3 - in parallel with the first (power on 5 pins per pole, NTC stays on cups 3 / 4), or move to a connector whose per-contact rating covers 12.6 A with one contact open. If the owner keeps two pins per pole, write the accepted temperature (pin at 7.4 A, one pin open, in the measured pod air) into RISKS with the number.
Bench test that proves the fix: in a 70 C chamber (or the closed-box sun test), run 7.4 A then 12.6 A through one mated dock with one + pin and one - pin lifted (kapton on the target pad); thermocouple on the remaining pins' solder cups; pass = under 80 C after 1 h, and contact drop under 2 x 25 mohm x I.
```

```
ID: R2M-002
Severity: MINOR
Block / sheet / refs: B4 docks, sheets 13 / 14; J401, J431 (Molex 39-30-1020, Mini-Fit Jr dual row, 2 circuits)
Fact: Molex PS-45750 p.9 (txt line 391), wire-to-board, dual row, 2 circuits, 16 AWG HCS: 12.5 A. The dock leads are typed at 12.59 A (PROGRESS line 311). The board's own record lists it as an owner decision (state/AUDITS.md line 71, "H1 J401 12.59 A on one circuit (101 % full, 126 % of the 80 % rule)").
Conclusion: 100.7 % of the full rating in the 12.59 A fault band (loads at their limiters); 59 % at the 7.4 A design load. Out of the project's 80 % derating rule only in the fault band.
Unknown: how long the fault band can last before a 10 A fuse opens (no opening promised below 135 %, DECISIONS line 695).
Evidence: r2_mech_dock_out.txt line 8; refs/datasheets/txt/molex_ps-45750-001-001_minifit_plus_hcs.txt lines 383-391 (PDF p.9); ALL.txt lines 173, 175.
Fix: none required if the owner's H1 acceptance stands; otherwise a 4-circuit header with two terminals per pole (11.5 A each, same table) for J401 / J431 and the dock leads doubled.
Bench test that proves the fix: 12.6 A through J401 for 1 h at 70 C ambient, thermocouple on the header pin: under the HCS terminal's rated temperature (NOT ON FILE here).
```

```
ID: R2M-003
Severity: MINOR
Block / sheet / refs: dock connector build procedure; J401 / J402 / J431 / J432 harness
Fact: (a) The cup map 1 +, 2 +, 3 NTC, 4 NTC, 5 -, 6 - is not palindromic. (b) Its only records are layout/kit_refine.json (dock.pin_map, "set by the enclosure session 16 Dec"), refine/BUILD_GUIDE_FLAT.md section 6 and refine/BOM.md line 47, and all three are untracked in git (`git status`: `??`). The board repo records only "2+ / 2- / 2 NTC" without an order (state/datasheets/maxnetic_878_879.md line 17; out/HARNESS.md line 26). (c) "Cup 1" is defined by a paint dot put on "the same end of both" halves of one mated pair (BUILD_GUIDE_FLAT.md line 129), not by the maker's magnet pole, although the Mill-Max drawing labels the two magnets (N) and (S) (878-22-006-00-011101.pdf p.1). (d) Wing bases and dock pods are L / R mirror prints (CURRENT_STATE.md line 14; ASSEMBLY.md line 38). (e) Sheet 13 note: a negative dock lead takes U407 to -7.3 V against its -0.3 V minimum, and "Q405 / Q408, U407 and U502 (sheet 15) may be damaged" (schematic.pdf p.13). D401 (SMDJ16A, K on P1_PK) then conducts forward through F401 and the wing fuse.
Conclusion: Polarity rests on the build steps (6b.3 meter "plus at the dot end", 6c.5 meter the loose Mini-Fit plug), which are good. But the dot convention is per pair, so whether a wing mates magnetically with the other side's (or a spare) spring half is a coin toss: if the two pairs were dotted on opposite poles, a swapped or replacement wing meets repelling dock magnets while electrically correct, and its pins sit at reduced or no stroke under 7 to 12 A (feeds R2M-001). A reversed wing (rotated end for end) is excluded only by the mechanical mount, which I could not check.
Unknown: whether a wing can physically hang in the other bay or rotated 180 degrees (enclosure CAD not opened); the pod-to-target compression at home.
Evidence: kit_refine.json dock.pin_map; BUILD_GUIDE_FLAT.md lines 121-155; refine/BOM.md line 47; 878-22-006-00-011101.pdf p.1 drawing; schematic.pdf p.13 (sheet 13 notes); ALL.txt lines 742-743 (D401).
Fix: define cup 1 by the magnet: on every spring half cup 1 is the (N) magnet end of the maker's drawing, on every target the (S) end (check with a compass), so all four parts are interchangeable; commit the pin map in the enclosure repo and copy the cup table into out/HARNESS.md "Dock pod leads".
Bench test that proves the fix: mate each wing on both bays (and each target on both spring halves on the bench): all four combinations must attract, and the loose Mini-Fit plug must read +13 V on cavity 2 in all four.
```

```
ID: R2M-004
Severity: MAJOR
Block / sheet / refs: assembly orientation of 33 polarised two-terminal parts: unidirectional TVS D206 (PV_POS), D301 (BAT_BANK), D306 (PK_A1), D326 (PK_A2), D401 (P1_PK), D431 (P2_PK), D1204 (SL_OUT); Schottky / zener D101, D102, D105, D106, D108-D112, D202, D1201, D1202, D1205; TO-277A D107, D207; polymer C101-C107, C160, C127, C128, C137, C138; tantalum-polymer C1403
Fact: The CPL adds no rotation offset to any of these (r2_mech_fabpack_out.txt: only SOT-23-6, TSSOP-10, VSSOP-8, PG-TSDSO-14, TO-277A, SOT-23, JST GH, Mini-Fit, 2-pin header carry one; 328 rows at offset 0). The rotation re-derivation (out/audit_fix/rotation_rederive.txt) matches pad geometry only, covers 22 parts, and no two-pad part; a two-pad match cannot tell a 180-degree turn anyway. ORDER_NOTES section 4 ("check every one of these") lists none of the 33 and points to a pin-1 table in state/CRITIC/ (E1), which this audit may not read. 25 of the 33 use KiCad-library footprints (D_SMC, D_SMA, D_SOD-123, SOD-123W, local SOD-323, CP_Elec_8x6.9, CP_EIA-7343); only C101-C107 / C160 use a JLC-derived (copper-lcsc) footprint. Netlist orientation is right: cathode / + is pad 1 on every one (r2_mech_polarity_out.txt), and every footprint carries a silk mark at pad 1 (3 to 11 F.SilkS items nearest pad 1). out/BRINGUP.md has no orientation check of these parts; its only TVS check is "not a short" for D205 / D206 (line 11).
Conclusion: A 180-degree placement of any unidirectional TVS forward-biases it across a pack, the bank, the PV input or the Starlink output: D306 / D326 / D401 / D431 / D301 crowbar a pack through its 10 A fuse at first plug-in; a reversed D206 carries the panel's 6 A Isc forward all day (F201 at 10 A does not open), a reversed polymer at PV_POS or CHG_OUT sees reverse voltage. The only gate is JLC's placement preview against a table outside the order notes, and the bring-up has no diode-mode step to catch an escape before power.
Unknown: JLC's library orientation for these LCSC numbers (not on file); whether table E1 covers all 33.
Evidence: r2_mech_fabpack_out.txt (rotation offsets); r2_mech_polarity_out.txt (pad nets, positions, silk marks); out/ORDER_NOTES.md lines 67-83; out/audit_fix/rotation_rederive.txt; out/BRINGUP.md line 11; ALL.txt lines 124-157 (parts), 694-765 (pins).
Fix: add to ORDER_NOTES section 4 one row per part above with its cathode / + pad coordinate (r2_mech_polarity_out.txt has them) and "confirm the bar / + mark on this pad in the preview"; add BRINGUP step 0 (incoming inspection, unpowered): photograph and check the cathode band of D206, D301, D306, D326, D401, D431, D1204 and the + mark of the 13 polymers against the silk mark at pad 1. A meter alone is not a clean test here, because other parts share these nets (D207 is a Schottky from GND to PV_POS, ICs hang ESD structures on the rails): record the diode-mode reading rail to GND (red on TP201, TP302, TP307, TP327, TP404, TP434, TP1205, black on GND) on board 1 after its visual check and require boards 2 to 5 to match it.
Bench test that proves the fix: the step above on all 5 boards before the first supply is connected; any board whose reading differs from board 1 by more than 0.1 V on one of those test points is inspected under a microscope before power.
```

```
ID: R2M-005
Severity: NIT
Block / sheet / refs: sheet notes 2, 6, 10, 11, 12-15 (U105 OV barrier); BOM value fields C118, C119, C135
Fact: Sheet 10 computes the barrier trip as 15.98 / 16.50 / 17.01 V (1.267 x 13.425 = 17.009, schematic.pdf p.10) and itself flags that D-046 and the R164 note print 17.02 V. Sheets 11 and 15 still print "15.98 to 17.02 V" (p.11, p.15); sheets 12-14 print "15.96 to 17.03 V" (the OV-pin-current case, labelled as such). C118 / C119 value "100 nF 10% 25 V", C135 "10 V", MPN CC0603KRX7R9BB104 for all three; the sheet 5 note says that part is a 50 V part and the value text is stale.
Conclusion: Cosmetic: a 0.01 V rounding mismatch and stale voltage text; JLC places by LCSC number, so nothing changes on the board.
Unknown: the 50 V rating of CC0603KRX7R9BB104 is not backed by a datasheet on file (taken from the sheet 5 note only).
Evidence: r2_mech_claims_out.txt C14 (V(OVR) 1.195 / 1.231 / 1.267 V, lm7480-q1.txt line 348, p.5); schematic.pdf p.10, p.11, p.15; ALL.txt C118, C119, C135.
Fix: print 17.01 V on sheets 11 and 15; set the value fields to 50 V.
Bench test that proves the fix: none (documentation).
```

```
ID: R2M-006
Severity: NIT
Block / sheet / refs: audit/raw/bom.csv (audit input, not the design)
Fact: audit/raw/COMMANDS.txt runs `--fields Reference,Value,Footprint,${QUANTITY},${DNP},MPN,...` unquoted; the shell expands the two variables to nothing, and bom.csv has no quantity or DNP column (header: Reference, Value, Footprint, MPN, Manufacturer, LCSC).
Conclusion: Any reviewer taking DNP status from bom.csv sees every part as fitted. I took DNP from ALL.txt (20 DNP, which matches ORDER_NOTES).
Unknown: none.
Evidence: audit/raw/COMMANDS.txt; head of audit/raw/bom.csv; r2_mech_fabpack_out.txt line "DNP list ORDER_NOTES vs ALL.txt".
Fix: single-quote the --fields argument and re-export.
Bench test that proves the fix: none.
```

```
ID: R2M-007
Severity: MINOR
Block / sheet / refs: out/COATING.md "Mask first" bullet 5; User.2 rectangles over Q101 / Q102, Q103 / Q104, L101, L1001
Fact: COATING.md says to mask "the pads under the lid's thermal blocks (the rectangles on the User.2 layer), so the gap pads touch copper". On the saved board the User.2 rectangles hold height limits H<1.2 / H<2.0 / H<2.1 over the FETs, H<6.5 / H<7.5 over L101, H<4.0 / H<5.0 over L1001 (r2_mech_lidgaps_out.txt). The enclosure's blocks touch "the tops of Q101 and Q102 (1.20 mm)", the FET pairs' tops, the inductor tops and the ceramics beside the FETs (state/placement/layout_V19_D89.75.json lid_steps; BOARD_V19_REPLY.md item 9). No mask opening or mask zone exists under any rectangle except the pads of the parts themselves, TP102 / TP103 and DNP pad D103.3 (r2_mech_lidblocks_out.txt). Inside the masked areas the exposed copper includes CHG_VIN (up to 52 V, and the surge clamp of sheet 3), CHG_SW1 / SW2, PV_POS and the gate nets; the smallest gaps are 0.521 mm gate-source on each FET and 0.945 mm from R132.1 (CHG_LODRV1) to Q101.8 (CHG_VIN). The same rule also catches four User.2 rectangles that are not lid blocks (H<4.7 x 3, H<5.6 at H16).
Conclusion: The gap pads never touch board copper (they bear on part tops 1.2 mm and more above the board), so the masking buys no heat path and leaves the 52 V charger FET pads uncoated in a condensing box, against the same note's "must be covered: the PV input and charger area".
Unknown: whether any spacing in these areas needs the coating to meet the project's creepage rule (the D-088 0.15 mm spots near U101 are outside the rectangles).
Evidence: out/COATING.md lines 19-23; r2_mech_lidblocks_out.txt (rect #1-#5 parts, mask openings); r2_mech_lidgaps_out.txt (texts, gaps).
Fix: delete the bullet; coat the block areas like the rest of the charger; mask only the two FET-top / inductor-top contact faces if the gap-pad maker requires a clean surface.
Bench test that proves the fix: after coating, UV-torch check that Q101-Q104 pins and R131 / R132 fluoresce; then a 1 mm pad pressed on a coated FET top in the lid fit-up shows no lift.
```

```
ID: R2M-008
Severity: MINOR
Block / sheet / refs: board thermal model (state/calcs/thermal.md) vs enclosure lid blocks (dome_cad v2)
Fact: thermal.md line 82: "No lid blocks are counted (the v2 enclosure's blocks are not on file for this board)"; every verdict uses a 70 C air / 85 C board environment (line 11, line 19). The enclosure does build four 6061 blocks with gap pads (MANUFACTURING.md line 13; BOM_FLAT.md line 22; out/cnc/*.step, 17 Dec), placed from layout V19, and the User.2 rectangles on the routed board sit where V19 put them (KiCad x = 210 - Xb, y = 110 - Yb, CURRENT_STATE.md section 5: Q101 / Q102 inner step Xb 17.11-29.87, Yb 54.59-60.69 -> x 180.13-192.89, y 49.31-55.41; User.2 rect #5 x 180.08-192.94, y 49.26-55.46). The enclosure's lid_steps cite "thermal.md 4.3 column B-step", which the current thermal.md does not contain (its sections are 1 to 4, section 4 being the script's checks). The 70 C / 85 C environment is derived on neither side: MANUFACTURING.md item 1 (line 97) quotes the board session's estimate and asks for a thermocouple test; enclosure RISKS R12 gives about 72 C air and 88 C on the board on a 45 C day. The gap-pad part differs between MANUFACTURING.md (Bergquist TGP 3000ULM, "dielectric rating CHECK") and BOM_FLAT.md line 101 (generic OLCANA 3 W/mK set from Amazon).
Conclusion: The blocks are real and in the right place, but the board's temperatures do not depend on them, and the environment the board does depend on (70 C air, 85 C board) is an unverified assumption that each side attributes to the other. At the site's 25 to 35 C it is probably conservative; at R12's 45 C it is exceeded by 3 K on the board.
Unknown: box air and board temperature in the closed kit with Starlink and Pi at full load (no test result on file); whether the SRP1265A top under the L101 pedestal exposes metal (pad dielectric then matters on CHG_SW1 / SW2).
Evidence: state/calcs/thermal.md lines 11, 19, 82; dome_cad v2 MANUFACTURING.md lines 13, 97; refine/BOM_FLAT.md lines 22, 101; state/RISKS.md line 17; state/placement/layout_V19_D89.75.json lid_steps; r2_mech_lidblocks_out.txt rect #5.
Fix: one closed-box run (2 h sun, Starlink 5 A, Pi 5 A, charger at 7.64 A) logging box air, board at U101 and the FET tops; write the measured environment into thermal.md and re-run it; pick one gap pad with a datasheet dielectric figure and put the same part in both enclosure BOMs.
Bench test that proves the fix: that closed-box run: pass = board under 85 C and air under 70 C at the site's 35 C (scaled from the test ambient).
```

## 3. The five leads, each closed

**Lead 1, dock connector.** Per-pin current vs dock currents: **R2M-001** (MAJOR) and **R2M-002** (MINOR, Mini-Fit). Mating cycles: **CLEAN**: "100,000 to 1,000,000 Cycles @ Mid-Stroke" (878-22-006-00-011101.pdf p.2), "cycle life of up to 1,000,000 cycles" (pr710 PDF p.2); wings mate a few times a year. Stroke at the home position: **BLIND** (enclosure CAD not opened; D23 says the target sits 0.2 mm short of home). Pin map: not palindromic; final only in untracked enclosure files; reversal excluded by the mount, cross-pair magnet keying not guaranteed: **R2M-003** (MINOR). Reversed wing in either bay or orientation: **BLIND** for the mechanical exclusion (mirror prints, CAD not checked); the electrical consequence is on sheet 13 (U407, Q405, Q408, U502 at risk, D401 forward through two fuses).

**Lead 2, polarised parts in assembly.** Netlist orientation of all 33 polarised two-terminal parts is right and every footprint has a pad-1 silk mark (r2_mech_polarity_out.txt). Rotation check missing from the order notes and bring-up: **R2M-004** (MAJOR). LEDs: **CLEAN**: none on the board; the button LED is off-board on J1701 (HARNESS line 45), and D1701-D1704 are bidirectional ESD parts (ALL.txt lines 159-162). Bidirectional TVS D201, D204, D205, D403, D404, D433, D434: orientation-free, **CLEAN**.

**Lead 3, sheet-note numbers.** 21 claims checked on 11 sheets (3, 4, 5, 6, 10, 11, 13, 15, 16, 17, 18), each against the datasheet text and ALL.txt (r2_mech_claims_out.txt C01-C21): 5.0SMDJ54(C)A VRWM / VBR / VC; BSC070N10LS5 VGS(th), RDS(on), Qg; FSV12100V VF and IFSM; 0451010 interrupting rating; BZT52C12 VZ; WSL2512 rating and TCR; 100SXV15M ESR / ripple; BQ25756 KILIM; SRP1265A-100M L / Isat / Irms / DCR; PMEG10010ELR; TCA9517A supplies; LM74800 V(OVR) and HGATE sink; NTMFS5C670NL Ciss / RDS(on); 0891010 rating; JST GH rating; INA237 ranges and LSBs; TPS56837 EN thresholds and currents; BTG7016A RDS(on)_150 and RthJA (pages 36 and 12 confirmed); TPS2553 thermal shutdown and UVLO. Two derived results recomputed: TPS56837 START 11.85 V / STOP 10.44 V from R1023 97.6 k / R1007 10.7 k, EN 1.18 / 1.07 V, Ip 1 uA, Ih 3 uA (tps56837.txt lines 305-310, p.5); OV trip 15.98 / 16.50 / 17.01 V. **Error rate 0 of 21 datasheet figures wrong (0 %)**; one cross-sheet rounding mismatch and stale value text: **R2M-005** (NIT). The ripple-current column's temperature condition for 100SXV15M was not re-read (UNVERIFIED), its value matches.

**Lead 4, fab pack vs design.** **CLEAN.** Gerber X2 CreationDate 2026-12-12T23:42:50 (every layer file), after the last design change (board file 12 Dec 19:17, last design commit 9362f6d 19:20; no design file differs from HEAD). BOM_JLC 357 refs = CPL 357 refs; 0 LCSC and 0 value mismatches against audit/raw/bom.csv; no DNP part in the BOM; the 20 DNP refs equal ORDER_NOTES line 60; the 72 fitted refs not in the BOM are TP / NT copper only and the six hand-fit parts of ORDER_NOTES section 5. CPL positions equal the board's footprint origins except the six documented offsets (D107, D207, J401, J431, J1201, JP1001); rotation offsets equal ORDER_NOTES section 4 exactly. out/fab, kicad/dome-a-core/copper-out/fab and out/handoff/fab are byte-identical. No record that the order was placed: state/PROGRESS.md ends "Next: Adi orders", DECISIONS line 708 "The ORDER itself is still placed by Adi". Limit: I did not re-export Gerbers (no kicad-cli), so "Gerbers equal the current copper" rests on the date order and PROGRESS session 14's byte-identical rebuild. Audit-input defect: **R2M-006** (NIT).

**Lead 5, lid gap pads.** The blocks bear on part tops (FETs, L101, L1001, ceramics), not on bare copper or mask; COATING's masking rule is wrong: **R2M-007** (MINOR). The thermal path the board calcs assume does not include the blocks, and the environment they do assume is not derived anywhere: **R2M-008** (MINOR).

## 4. Coverage against the error classes (my scope only)

| Class | Status | Reason |
|---|---|---|
| wrong pinout | COVERED | dock harness cavities vs netlist (table 1); polarised pads vs netlist (R2M-004) |
| wrong footprint / package | PARTIAL | polarised footprints read; JLC library orientation not on file |
| voltage domain mismatch | BLIND | not in scope |
| absolute-max violation | PARTIAL | reversed wing (sheet 13 note); connector 80 C (R2M-001) |
| missing pull-up / pull-down | BLIND | not in scope |
| wrong power-up default | BLIND | not in scope |
| sequencing | BLIND | not in scope |
| back-powering | BLIND | not in scope |
| current / thermal overload | COVERED | Maxnetic, Mini-Fit (R2M-001, -002); lid path (R2M-008) |
| missing protection | PARTIAL | reversed-part and reversed-wing cases; no new protection analysed |
| power budget overrun | BLIND | not in scope |
| I2C address collision | BLIND | not in scope |
| connector mirror | COVERED | dock cup map, cavities, mirror pods (R2M-003); mechanical cross-fit BLIND |
| mechanical mismatch | PARTIAL | lid-block areas vs User.2 checked; dock stroke and wing cross-fit not |
| missing test access | COVERED | TPs listed for the R2M-004 bring-up step |

## 5. Bench tests for the BLIND items
1. Wing cross-fit: try each wing on the other bay and each wing rotated 180 degrees; record whether it hangs and seats; meter the loose Mini-Fit (+13 V on cavity 2 only).
2. Dock stroke: with a wing home, measure the spring-pin compression through the pod (depth gauge on a dummy target) against the 2.29 mm full stroke; pass = near mid-stroke (1.14 mm).
3. Pod air: thermocouple in the wing pocket next to the pod during the closed-box sun test.
4. Gerbers vs copper: one kicad-cli Gerber export of the saved board, diffed against the zip (outside this run's limits).

Severity counts: BLOCKER 0, MAJOR 2, MINOR 4, NIT 2
