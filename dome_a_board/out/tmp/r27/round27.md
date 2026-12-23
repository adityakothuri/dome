# Packing, Round 27 (3 Dec 2026): V15 on netlist V7, modules shrunk to V7, outline V8. D 84 (enclosure minimum), 30 of 36

Files: `scripts/build_modules_v7.py` -> `state/placement/modules/*_v7.json` (10 new module files; round-26 files untouched and listed in the layout's `dropped`),
`scripts/make_outline_v8.py` -> `state/placement/outline_V8.json`, `scripts/floorplan_gen_v15.py` (copy of v14) -> `state/placement/layout_V15_D84.json`,
`out/V15_D84_check.txt`, `out/V15_floorplan.svg/.png`, `out/V15_seeded_faults.txt`, handoff draft `state/placement/HANDOFF_V15.md`. Checker V8 and its
constants unchanged; netlist not edited. Trials in `out/tmp/r27/` (not committed). Note: the new `*_v7` module files are required by `modules` for every
layout, so an older layout (V14) is re-checked with `PACK_MODS` pointing at the round-26 module set (copy in `out/tmp/r27/modules_V14`: V14 `modules` PASS).

## Modules re-derived for V7 (modlib, pads and nets read from the footprints and the V7 netlist)
| Module | Was (V6 file) | V7 file | Courtyards | What changed |
|---|---|---|---|---|
| b03_bar | 33 x 20.81 = 687 | 33 x 10.25 = 338 | 192 | U601 / Q601 / Q602 / C601-C603 / R603 / TP601 cut. Shunt R501 lies across the W end: bank pad in the 6.6 mm bank lane, system pad on a 6.6 mm VBAT_SYS exit lane at the W end (V7: VLOAD = VBAT_SYS); TVS and four bank ceramics stand across the lane edge. The rest of the box is the 6.6 mm lane copper (BAT_BANK / VBAT_SYS i = 12.7 A in V7 calcs). 315 mm2 not reached: SMC TVS 9.8 mm courtyard + 6.6 mm lane set the depth |
| b11_pi_sig | 24 x 6.91 = 166 | 11.09 x 3.54 = 39 | 34 | PCA9306 cluster cut: JP1001 + TP1003 + TP1002 |
| b15_sht40 | 3.6 x 2 | dropped | - | empty in V7 |
| b01_charger_a | 74.34 x 47.0 = 3494 | 74.34 x 42.5 = 3160 | 2334 | 13 V7 cuts, R161 (V7 calcs b03b4e1) added beside R109, the two round-4 enclosure-screw places dropped (no post over the charger on outline V8); depth searched down to the smallest that the quiet-side pour fills |
| b03_iso / b03_iso_m | 20 x 26.52 = 530 each | 20 x 26.37 / 26.62 | 255 | V7 nets; pk strip 6.6 mm (12.7 A). The 2.08x ratio is the 7.9 mm entry lane + 6.6 mm strip (copper, not courtyards): a 24-order x 13-position x 20-depth search found no smaller zone that keeps every part |
| b04_iso | 20 x 27.52 = 550 | 20 x 27.62 = 552 | 306 | V7 back-to-back charge pair: Q408 lies at the strip's W end with its drain tab over Q405's (P1_DC_MID one short column), sources on the strip; LM74800 U407 (WSON-12 courtyard 3.9 x 3.6 from the library file), C416 on the middle node; same box despite two more parts |
| b12_switch | 20.11 x 11.59 = 233 | 7.63 x 21.18 = 162 | 137 | re-packed narrow for the pocket beside J1201 (VS lane from the N edge, OUT pins E toward JP1201) |
| b01_ts2 | 18.07 x 9.42 = 170 | 23.03 x 6.81 = 157 | 102 | flat strip for the band over the charger |
| ui_button | 11.96 x 14.3 = 171 | 18.32 x 6.6 = 121 | 111 | one row beside J1701, for the band over the dock L cell under the hinge cut-out |
| b10_pi_a | 22.38 x 28.93 | same geometry | 445 | pad nets re-read from V7 (VLOAD -> VBAT_SYS, 8 pads) |
All ten pass `scripts/cluster_check.py`. modlib quirk handled in the builder (not in modlib): under V7 the base kind R0603 picks up an 0402 courtyard from R1002's footprint row; the builder restores the R_0603_1608Metric courtyard for 0603 resistors without a row (R430, R460).

## Arrangement (what moved, why)
- D 89 -> 84 (the enclosure's minimum). Stack: front ends 25.5..39.7, A cells 40.45..67.07 / 40.75..67.12, bank bar 67.12..77.37: the bar no longer sets D (77.37 + 0.75 = 78.1). What sets D now: the panel button over the dock L cell under the hinge cut-out (68.07 + 0.25 + 6.6 + 0.75 + 8 = 83.7) and the charger hanging from D - 8.
- Starlink switch moved into the pocket between the Starlink header group and J301 (Xb 98.61..106.24, Yb 4.07..25.25), under the passage between the dock R and A1 front ends: VBAT_SYS runs straight down the dock R / A1 gap and the passage onto its VS lane (top, 6.7 A, 3.0 mm, 41 mm), SL_VIN goes over the header group under the dock R front end onto JP1201 (top, 3.0 mm, 16 mm). SL_VIN is drawn for the first time since round 24. Post S13 moved from the passage to (124.2, 21.0) between J301 and J321.
- Pi load bus: second VBAT_SYS strip down the gap / passage, the pocket's free left column, a via field at its foot, then the bottom along the lower edge under the header courtyards (which start 3 mm in) to the leg. 2.0 mm drawn in the 2.1 mm column, entered at the checker's 2.7 A (bus_widths_v7.md gives 5.9 A = 1.1 mm at the decided 2 oz; 2.29 mm at the checker's 1 oz would not fit).
- Charger-rail trunk drawn (bottom, Yb 33.5..40 under the four front ends, between the fuse holders' through-hole courtyards and the cells), cut at three branches: dock R (up the charger / dock R cell gap onto Q405), A1 / A2 (up their gap to the junction of the two top stubs), dock L (up the A2 / dock L gap, widened 3.35 -> 4.4 mm). The rail clamp D107 is reached by the 0.5 mm CHG_BUS rail.
- Lower right of the band cut to the charger's lower edge (D-52 = 32.0) from Xb 20 to 57.65, to D-62.32 = 21.68 from 57.65 to 68.5 (dock R NTC group under the charger's corner); PV overhang ends at Xb 20; A2 NTC comparator and its flat strip and the ADC moved into the band over the charger / dock R cell; ntc1 moved over ntc2.
- Lower left corner (Xb 160.25..184, Yb 1.75..24.75) and the lower left strip cut (humidity sensor gone); upper left strip 178.25 x 39.5..68.9.
- Panel button over the dock L cell (J1701 18.7 mm from its lead point); post S3 moved to (135, D-3.5), the last top-edge place before the boss notch.
- Rail parts turned 180 (JP104's VBAT_SYS pad faces the bar's load-exit lane).

## Numbers
| | V14 D89 | V15 D84 |
|---|---|---|
| band depth D | 89 | **84** (-5) |
| overall bbox | Xb -22..190, Yb -60..89 (212 x 149) | Xb -22..190, Yb -60..84 (**212 x 144**) |
| board area | 19 355 mm2 | **16 453 mm2 (-15.0 %)** |
| top-box fill | 64.3 % | **69.9 %** (78.7 % with top corridors) |
| posts | 5 | 5: S3 (135, 80.5), S4 (40, 80.5), S13 (124.2, 21.0), S8 (16, -33), S9 (150.5, -56.5) |
| reach (rule relaxed) | 71.8 mm | 68.9 mm at (190, 0) |
| checks | 29 / 36 (checker on netlist V6) | **30 / 36** (netlist V7) |
Parts-only depth (no enclosure limit): the button needs D >= 83.7 where it stands; with the button elsewhere the bank bar stack gives 78.1.

## Check table (out/V15_D84_check.txt)
PASS (30): modules, depth, inside, overlap, stretch, screws, rests, pedestal, lid blocks, bosses, access, under, ground, corridors, zones, leads, under bus,
quiet lanes, spacing, channels, metal, posts, under parts, lid steps, pads, lanes, balance, routes, heights, underside.
FAIL (6):
- `reach` 68.9 mm (relaxed by the owner, overnight/STATE.md; constant unchanged).
- `isolation`: NOT a layout fault. pack_checks7.netlist_packs() finds a pack's charge FET as "drain on the node, source on CHG_BUS"; V7 (D-032) puts the
  dock charge path through Q405 (source CHG_BUS, drain P1_DC_MID) and Q408 (drain P1_DC_MID, source P1_PK), so the checker sees two extra nodes
  (P1_DC_MID, P2_DC_MID) and 0 charge FETs on P1_PK / P2_PK. No placement can change a netlist walk; it needs a checker V9 that knows back-to-back pairs.
- `flow`: the same V7 mismatch (chains 'PV to dock R / L pack' "do not pass the charge diode FET", none in the table) plus plan-target budgets that a
  100 mm board cannot meet at 1 oz: CHG_BUS JP101 -> each Dc 9.5 mohm against 3.88 (30 mm at 3.8 mm); PV_POS 6.7 against 4.76 mohm. At the decided 2 oz the copper halves; the checker is 1 oz only.
- `fields`: BAT_BANK_P1 (bottom) has no 13-via field at Q403's tab nor at the bank lane, BAT_BANK_P2 none at Q433: the band over the dock R cell is the rail parts / VLOAD exit, the band over the dock L cell is the button; vias may not be in pads (mega prompt 5.6). Next: bar monitor cluster off the W end so BAT_BANK_P1 can run on the top over the load-exit lane.
- `shared nets`: CHG_VABS (charger - J1001), CHG_TS2_LEAD (ts2 - J102), P1_NTC_ADC, P2_NTC_ADC, SL_IMON (to the ADC) have no lane: inner 2 is crossed by the
  header and fuse-holder through-hole courtyards (Yb 3..32.8) except at the passage and two 2 mm slots, and the single lanes drawn first wall it off
  (planar order; trial with the lanes first gave 28 / 36).
- `returns`: 23 buses without a ground-return strip of their own (the checker models every return as a strip on bottom / inner 1; it has no plane-return
  mode or option, so none was used). Inner 1 is a solid GND plane (D-031, layer_count.md); the checker cannot credit it.
Seeded faults (scripts/pack_seed_faults_v8.py): 5 of 5 caught (`out/V15_seeded_faults.txt`).

## Enclosure changes needed (outline V8 against V7)
Top edge, notches and top posts at D 84; lower right of the band cut (board edge Yb 32.0 for Xb 20..57.65, Yb 21.68 for 57.65..68.5, Xb 20 from Yb 32 down to the right leg; PV overhang ends at Xb 20); lower left corner cut (edge Xb 160.25 from Yb 1.75 to 24.75, Yb 1.75 out to Xb 179, then 0.5); left strip Xb 174..178.25, Yb 39.5..68.9; posts S3 -> (135, 80.5), S13 -> (124.2, 21.0), S4 / S8 / S9 unchanged. Starlink switch block now Xb 98.61..106.24, Yb 4.07..25.25 (2.45 mm), button 154.5..172.82 x 68.32..74.92.

## Next session does first
1. Owner / coordinator: checker V9 for the V7 back-to-back charge pair (isolation, flow), or a ruling that these two are netlist-model items.
2. Bar: monitor cluster off the W end (BAT_BANK_P1 on the top), via fields for BAT_BANK_P1 / P2.
3. Signal lanes: route inner 2 in a planned order (bus A, NTC lines, SL_IMON, CHG_VABS bundled through the passage).
4. Returns: ask the checker owner for a plane-return mode (inner 1 GND per D-031) before drawing 23 strips.

---

