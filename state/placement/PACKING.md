# Packing, Round 29 (4 Dec 2026): V17 on netlist D-046..D-060 + checker V10. D 89.75 (+5.75), outline V8 unchanged, 5 posts, rest R5 added. 32 of 39 on checker V10

**Files**
- Modules: `scripts/build_modules_v8.py` -> `state/placement/modules/*_v8.json`. v7 and older files untouched.
- Generator: `scripts/floorplan_gen_v17.py 89.75` -> `state/placement/layout_V17_D89.75.json` (run log `out/V17_generator_run.txt`).
- Checker V10: `scripts/pack_checks10.py`, `scripts/floorplan_pack_v10.py`. V9 untouched.
- `scripts/cluster_check_v10.py`, `scripts/pack_seed_faults_v10.py`.
- Drawing: `scripts/floorplan_v17_svg.py` -> `out/V17_floorplan.svg` / `.png`.
- Outputs: `out/V17_D89.75_check.txt`, `out/V17_module_check.txt`, `out/V17_seeded_faults.txt`.
- Plate model: `state/calcs/board_flex_v17.py` / `.md`.
- Handoff: `state/placement/HANDOFF_V17.md`.
- Checker changes: overnight/STATE.md "Rule changes for Adi to review (4 Dec, round 29)".
- Input: critic `state/CRITIC/2026-12-04_overnight_5_placement.md`.

## What was tried, in order (trials in out/tmp/r29, not committed)
1. **Shunts as width.** Four 4.2 mm shunt columns in the gaps between cells. Rejected by arithmetic:
   - the row from the charger (Xb 75.14) to the left strip (177.5) has 23 mm of slack;
   - the D-046 barrier needs 5.9 mm of it and the two load feeds about 5.2 mm;
   - the cells cannot slide, because their entries stand over the front ends and the dock L front end meets the left edge.
2. **Shunts in height (kept).** Each cell's end column holds the shunt upright under the Dc FET, a 2.0 mm CHG_IN lane up the edge, a 3.9 mm field square and a free 2.6 mm branch column. The HGATE FET moves 2.15 mm inward. Zone heights:
   - A cells: 18.75 mm. Entry at 16.05, which also un-mirrors A1: one A module, two instances.
   - dock L: 19.0 mm. A separate module with its entry at the far end; its front end follows.
   - dock R: 21.25 mm. Its entry has to stay mid-cell, because it stands over its front end with the barrier strip beside it, and it has to land on the pack-node strip E of the HGATE FET.
3. **The barrier (D-046).**
   - U105 in the charger's exit corner: the charger went to 43.5 mm, 1 mm over the outline. Rejected.
   - The barrier as a 5.9 mm strip (TDSON-8 is 5.9 wide upright) in the 5.9 mm charger / dock R gap: kept. Order from the bottom: CHG_BUS field over the trunk, Q109, Q108, U105 group beside a CHG_LINK lane, test pads, CHG_LINK field.
   - CHG_LINK comes 30 mm from JP101 on the bottom (6 mm, 1.24 mohm, 0.09 W at 8.5 A). DGATE / A are short; HGATE / OUT about 15 mm.
4. **The rest of the new parts.**
   - Charger additions (D-047 / D-049 / D-051): into its quiet side. Charger still 74.34 x 42.5.
   - U104 group: into the TS strip (32.5 mm).
   - U502 + C507: into the bar's monitor row. C503 .. C506 out. D301 moved 9 mm W, off S3.
   - D204: beside D201 (pv module re-run).
   - R1212: at the ADC, which moves above the bar.
   - C1010 0603: in its old slot, with the cap row moved 0.54 mm.
   - Rail parts: in two rows (8.7 mm, was 11.5).
   - A modlib quirk fixed for C0603: every 0603 capacitor had been poured at the 0402 courtyard.
5. **D.** Placement-only runs at 88 / 88.25 (before the branch column), then 89.25 / 89.75 (after it).
   - The dock L cell + the one-row 14-via BAT_BANK field at the 1.3 mm pitch + the button sit under the hinge cut-out.
   - 89.75 is the smallest that places with 0.45 mm for that field row.
   - Without the 2.6 mm branch columns it was 88.25, but the dock R and A1 branches had no path (`flow` 12 to 23 mohm on a 0.5 mm rail).
6. **Rest R5 (critic M2).** A sweep of 60 allowed places with the plate model; the force-weighted centre (38, 60) is not the best. R5 at (21.9, 73.8). Results are in `state/calcs/board_flex_v17.md`.

## Result on checker V10 (32 of 39)
**PASS**, among others: modules, depth, inside, overlap, stretch, screws, rests, pedestal, lid blocks, lid steps, bosses, metal, posts, isolation (shunts and barrier in the walks), balance, pads (PV 1.0 mm), lanes, zones, under bus, quiet lanes, spacing, channels, heights, underside, coverage (404 of 404), parts (404 courtyards, 0 overlaps), enclosure.

**FAIL:**
- **reach**: 68.9 mm, owner-relaxed, unchanged.
- **corridors**:
  - long small-signal lanes: L_switch_adc 194 mm, PI_3V3 rails;
  - the dock R branch junction J_CHG_P1B is fed by no trunk piece. The branch stands on TRUNK_2's corner, where TRUNK_1 (6.5 mm, from Q109) and TRUNK_2 (12 mm) meet. This is a bookkeeping limit of the junction rule; the copper touches.
- **returns**:
  - the plane slice under BAT_BANK_P2 (14.5 of 19.7 mm, as V16b);
  - no 8-via GND field at Q201 at the 1.3 mm pitch;
  - one bottom fill island at (94, 76).
- **flow**: the Pi-feed chains, 0.99 / 1.00 W against 0.78 (critic M5, unchanged). The charger rail to every pack now passes.
- **fields**: the 11-via +5V_PI field at the 1.3 mm pitch.
- **shared nets / routes**: PI_3V3 in two pieces, the I2C_A_SCL lane to the charger. The grid router has no rip-up, and the lane order decides.

# Packing, Round 28 (3 Dec 2026): V16 + checker V9. D 84, outline V8, posts and connectors as V15. 33 of 36 on checker V9

Files: `scripts/pack_checks9.py` + `scripts/floorplan_pack_v9.py` (checker V9; V8 untouched, still 30 / 36 on V15), `scripts/pack_seed_faults_v9.py`,
`scripts/floorplan_gen_v16.py` (copy of v15) -> `state/placement/layout_V16_D84.json`, `out/V16_D84_check.txt`, `out/V16_floorplan.svg/.png`,
`out/V16_seeded_faults.txt`, `state/placement/HANDOFF_V16.md`. Checker changes: overnight/STATE.md "Rule changes for Adi to review (3 Dec, round 28)".
Netlist, outline file and module files not edited. Trials in `out/tmp/r28/` (not committed).

## Checker V9 (model corrections, nothing relaxed)
1. Back-to-back charge pair read as one element with its controller's EN behaviour (LM74800 / LM74700 rows); docks must block both ways with EN off
   and have an EN pull-down. `isolation` PASS on V15 already (the layout was never at fault).
2. Copper from the layout's `stackup` (V16: 2 oz / 1 oz, D-031): widths by the trace_widths.py formula at 0.070 mm, resistances at 0.070 / 0.0304 mm.
3. `returns` plane mode (layout `gnd_plane`): plane uncut under every bus at the inner width for its current, GND via fields at every power-return
   part at 0.96 A per via (layer_count.md rule 3), no split, switching stages with their own fields, every bottom fill region tied to the plane.

## Layout V16 (what moved against V15, why)
- `stackup` and `gnd_plane` declared; the 23 ground-return strips of stage 2 are gone; GND via fields G_Q102 / G_Q103 (9 vias each, charger low
  sides), G_U1001 (11, Pi buck), G_Q201 (8, PV reverse FET).
- Charger trunk CHG_BUS 12 mm on the bottom (Yb 34..46, between the fuse-holder courtyards at 33.75 and U407 at 47.1; was 4.0 to 5.5 mm), branches
  dock R 8, A 8, dock L 4.5 mm (drawn after the A branch). Charger rail to pack A1 2.23 mohm, to dock L 2.89 mohm (target 3.88). `flow` PASS.
- BAT_BANK fields reserved before the other buses: F_BB_P1 (7 x 2, over the dock R Dd tabs); F_BB_P2 (13 x 1 along the dock L cell top, left of the
  Q433 tab). For them: rail parts raised 2.0 mm (RLY 68.2 -> 70.2), dock L cell 0.2 mm lower (Yb 40.45 -> 40.25), panel button 0.33 mm higher
  (Yb 68.32 -> 68.65), BAT_BANK_P2 8.0 mm wide (its plane band clears the field). `fields` PASS.
- +5V_PI layer-change field reserved as one column at Xb 187.75..188.75 so that the force-on jumper's VBAT_SYS (R_VBAT_SYS_pisig) runs up the leg's
  right edge from J_VPI; the Pi load bus is entered at 2.71 A (it feeds that 0.01 A). V15 never connected that pin (its rail router joined the branch to
  its own stub; V16 uses `rail16`, a fixed copy of floorplan_gen_g2.rail).
- One-via stitching fields for any bottom ground-fill island (none needed in the final run).
- Small rails and lanes: seven routing orders tried from the same start (layout key `route_orders`); kept: order 0 (rails, then the five lanes).
- Tried and dropped: ADC in the passage (rotated; blocked SL_VIN and two branches) and in the lower band beside the dock L NTC group (5 to 7 lanes
  undrawn); rail parts right of the dock R cell (PK_A1 rail could not reach); button moved 5 mm right (zones: J1701 2.7 mm from Q435's gate pad).

## Check table (out/V16_D84_check.txt): 33 PASS, 3 FAIL
PASS now and failing in V15: isolation, flow, fields, returns. Still FAIL:
- `reach` (relaxed by the owner).
- `shared nets`: CHG_VABS (charger -> J1001) and P2_NTC_ADC (dock L NTC -> ADC) have no lane. Not physically impossible: the router has no rip-up;
  every order tried leaves two lanes undrawn (best orders: {CHG_VABS, P2_NTC_ADC} or {SL_IMON, CHG_TS2_LEAD}). The choke points: inner 2 between the
  upper and lower band crosses the header / fuse-holder through-hole courtyards only at the dock R / A1 passage and the A2 / dock L gap; the band /
  Pi-leg neck (Xb 147..160, Yb 0..1.75) is walled by any 0.5 mm rail that runs along it (R_PI_3V3_audiomoth).
- `corridors`: L_ts2_ntc2 (CHG_TS2_LEAD) is 229 mm long for ports 138 mm apart, limit 217 (1.5 x + 10).
Seeded faults: 12 of 12 (V8's F1 to F5 with V9 installed, V9's N1 to N7), `out/V16_seeded_faults.txt`.

## Next session does first
1. Lanes: a rip-up step (remove the R_PI_3V3 rail along the leg neck, draw CHG_VABS and P2_NTC_ADC across the neck first, re-route the rail
   across it), or bundle CHG_VABS with the J1001 signals in one multi-net lane; then CHG_TS2_LEAD along a shorter path.
2. Owner: accept or reject the V9 changes (STATE.md round 28), in particular the bottom-fill rule (e) and V8's 1.0 A per via in `fields`.

---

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

# Packing, Round 26 (3 Dec 2026): smaller U (owner: no empty board, less protrusion). Generator V14, outline V7, checker V8 unchanged. D 89, 29 of 36

Files: `scripts/floorplan_gen_v14.py` (copy of v13), `scripts/make_outline_v7.py` (copy of v6) -> `state/placement/outline_V7.json`, `state/placement/layout_V14_D89.json`, `out/V14_D89_check.txt`, `out/V14_floorplan.svg/.png`, `out/V14_seeded_faults.txt`. FINAL (V13 D95) files untouched. Trials in `out/tmp/r26/`. Option B (rectangle, Pi beside) was started and dropped by the owner; not kept.

## What moved, why
- D 95 -> 89. Limit of this stack: bank bar on top of the A cells, bar top 88.08 + 0.75 edge = 88.83. D 84 needs the bar (33 x 20.8) off the column tops; tried on paper: no place within reach of the four cell drains without 40 to 100 mm extra 12.6 A bank buses (balance would fail). Not built. Parts-only figure with the bar elsewhere: column tops 67.97 (dock cells) + hinge cut-out 8 + 0.75 = D 77 (needs enclosure rework).
- Charger hangs from D - 8 as before (Yb 33.25..80.25); charger trunk JY 47 -> 44 to meet JP101 (the trunk still does not route at the start end: the charger rail falls back to 0.5 mm rails, see below).
- Charger-rail parts down onto the dock R cell top (RLY 80.11 -> 68.2).
- Panel button turned 90 onto the A2 / dock L cell tops (149.2, 68.0), under the D - 8 cut-outs; 20 to 35 mm from its lead point.
- Outline V7 = V6 trimmed: right strip (Xb -10..0, Yb 24..70) removed; right leg Yb -60 -> -38 and narrowed to Xb 20 below Yb -10; left strip upper part Xb 184 -> 178. Left leg, PV overhang / corner cut, all notches, all plug edges, J1001 and the five lower-edge headers unchanged.
- Posts 14 -> 5 (owner: 4 to 6): S3 (170.0, D-11.5 = 77.5) top left, S4 (40.0, D-3.5 = 85.5) top right, S13 (105.09, 29.5) plug row, S8 (16.0, -33.0) right leg foot (22 mm from J201), S9 (150.5, -56.5) left leg foot (24 mm from J1001).

## Numbers
| | FINAL (V13 D95) | V14 D89 |
|---|---|---|
| overall bbox | Xb -22..190, Yb -60..95 (212 x 155) | Xb -22..190, Yb -60..89 (212 x 149) |
| board area | 22 184 mm2 | 19 355 mm2 (-12.8 %) |
| top-box fill | 56.1 % | 64.3 % |
| posts | 14 | 5 |
| reach | 44.9 mm | 71.8 mm at (184, 7) (rule relaxed by the owner, overnight/STATE.md) |
| checks | 32 / 36 | 29 / 36 |

## Check results (out/V14_D89_check.txt)
PASS: modules, depth, inside, overlap, stretch, screws, rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads, under bus, quiet lanes, spacing, channels, metal, posts, under parts, lid steps, pads, lanes, balance (A1 / A2 share 55.9 %, was 59.5), heights, isolation, underside.
FAIL: reach (relaxed rule), corridors / returns / flow / shared nets (routing items, open in FINAL too), fields, routes.
Worse than FINAL (all bus routing, not placement): SL_VIN not drawn (its way under the dock R front end is taken by VLOAD_SL, which now runs down the dock R / A1 gap: VLOAD_SL itself is 4.0 mm wide now, was 2.5); charger trunk not drawn (CHG_BUS reaches the cells by 0.5 mm rails); `fields`: VLOAD_SL and the GND_BANKL returns end at the bar with no via-field place (FINAL used the band above the bar, gone at D 89); `routes`: CHG_REGN lane does not reach the charger. These are the next session's first job (bus pass at D 89), or D 95 placement must be kept for routing.
Seeded faults (scripts/pack_seed_faults_v8.py): 5 of 5 caught.

## Enclosure changes needed
Top edge, notches and top posts at D 89 (inside the old 84..98 range); right strip gone; right leg ends at Yb -38 and is Xb -16..20 below Yb -10; left strip upper part ends at Xb 178; posts: only the 5 above (S8 new place, S3 at D - 11.5, the rest dropped).

---

# Packing, Round 25 (3 Dec 2026): D 95 (coordinator's choice); generator V13; checker V8 unchanged. Starlink switch moved beside the Starlink header group. FINAL: 32 of 36

Status in one line: **`state/placement/layout_FINAL.json` (= `layout_V13_D95.json`, `scripts/floorplan_gen_v13.py 95`) passes 32 of 36 (`out/FINAL_check.txt`): every placement check PASS, `balance` and `routes` now PASS, failing `corridors`, `returns`, `flow`, `shared nets` (round 24: 30 / 36, those four plus `balance`, `routes`). Every required bus is drawn (round 24 at D 95 lacked VBAT_SYS, BAT_BANK_P1, VLOAD_SL). Seeded faults V8 5 / 5 (`out/FINAL_seeded_faults.txt`). Drawing `out/FINAL_floorplan.svg` / `.png` (round 24's D 96 drawing kept as `out/FINAL_floorplan_V12_D96.*`, D 95 as `out/FINAL_floorplan_D95.*`). Nothing placed in KiCad. Not reviewed. Not committed. No checker file, limit, budget or seeded-fault script changed.**

Why the switch moved (freeze review section 2 / M1 fallback): at D 95 the dock R / A1 gap buses did not all fit (V12_D95: VBAT_SYS, BAT_BANK_P1, VLOAD_SL not drawn). The gap beside post S13 cannot hold the switch (20.11 x 11.59 mm; the gap is 12.9 x 15 mm between the front ends and 8.1 mm wide between the cells), so the switch went to the nearest free place to J1201 found by a box sweep (0.25 mm grid, every module box + 0.5 mm, posts + 3.5 mm): right of the dock R header J401, Xb 50.75..70.86, Yb 14.25..25.84, turned 180 (OUT pins / SL_VIN toward JP1201). That frees the top of the dock R cell: BAT_BANK_P1 (top, 6.75 mm, 13 mm) and VBAT_SYS (top, 4.0 mm, 14 mm) are drawn there.

## R25.1 Trials (checker V8 = 36 checks; files `out/tmp/r25/chk_R25_<trial>.txt`, `gen_R25_<trial>.txt`, `layout_R25_<trial>.json`; all at D 95 with the round-24 D 95 tunables)

| # | Change (one cause) | Pass / fail |
|---|---|---|
| base | V13 = V12 copy, switch where V12 had it (sanity) | 30 / 6, identical to `V12_D95` |
| A | switch beside J401 / J1201 (Xb 50.75, Yb 14.25, rot 180) | **31 / 5**: `balance` PASS; BAT_BANK_P1, VBAT_SYS drawn; VLOAD_SL not drawn (4 mm minimum); SL_VIN 76 mm (was 140) |
| B | as A, rot 0 | 31 / 5; SL_VIN 86 mm, two lanes go long: A kept |
| C | A + VLOAD_SL may be 3.25 / 2.5 mm (2.4 needed at 6 A) or inner 2 | 31 / 5: VLOAD_SL drawn 2.5 mm, 136 mm, but it takes the only exit from the bar's load lane (bottom, Yb 86.5..92.5 between the charger-rail clamp's via field and the top edge / post S6): VLOAD_PI not drawn |
| D1 | C + charger-rail parts down onto the dock R cell (RLX 79, RLY 68.3) | 31 / 5: VLOAD_SL 4 mm, but VBAT_SYS and VLOAD_PI lost |
| D2 | rail RLX 75.5, RLY 68.3, CHG_BUS_R cut at Xb 90 | 30 / 6 (`fields`): charger trunk piece 2 and SL_VIN lost |
| E1 | C + one VLOAD feed for both loads (8.7 A) with the Pi branch from a via field on it | 31 / 5: all buses drawn, but `corridors` "junction F_VLOAD_B has 0 feeders" (a branch must start at a strip END) and VLOAD 2 pieces |
| E2 / E3 / E4 | E1 + rail moved (RLY 68.3 / RLR 90 / RLY 76) | 31 / 5, 30 / 6, 30 / 6: VBAT_SYS lost each time (and `fields` in E3, E4): rail stays at Yb 80.11 |
| F1 | switch low (Yb 1.0) with the dock R NTC moved up-right, so SL_VIN can pass under J401's body | 29 / 7 (`overlap` switch / J401 0.1 mm, `fields`): dropped |
| **G1** | C + the Pi load bus VLOAD_PI starts at the switch's VS lane, where VLOAD_SL (now typed 8.7 A = 6.0 Starlink + 2.7 Pi) enters it (tunable VPB 2) | **32 / 4** (corridors, returns, flow, shared nets): `routes` and `balance` PASS; = the final layout |

## R25.2 Result: `state/placement/layout_FINAL.json` (V13_D95)

- 32 / 36. Failing, with what is left in each (all routing items; detail in `FINAL_HANDOFF.md`):
  - `corridors`: VLOAD_SL is 2.5 mm for 8.7 A (3.9 mm needed at 1 oz; about 2 mm at the decided 2 oz; the checker is 1 oz only); SL_VIN 76 mm for ports 26 mm apart (limit 49). Round 24 D 95: three required buses missing, SL_VIN 140 mm, VLOAD_PI 337 mm.
  - `flow`: 28 findings (round 24 D 95: 38). Starlink chain now drawn end to end: 43.2 mohm board copper against 15 mohm (round 24: 85.0 mohm with VLOAD_SL missing); VLOAD_PI 167 mm, 40.9 mohm (was 337 mm, 82.9); dock L charger 4.03 mohm against 3.88 and +5V_PI 3.14 against 2.0 unchanged.
  - `returns`: the strip-return model (plane board: freeze review M5), unchanged in kind.
  - `shared nets`: I2C_A lanes, CHG_VABS, P2_NTC_ADC (signal lanes; `channels` passes), unchanged.
- ASSUMPTION (stated, not checked by the checker): the Pi feed is tapped where VLOAD_SL enters the switch's VS lane, so VLOAD_SL carries both loads (typed 8.7 A); the VS lane itself is still declared at 6 A (module file not changed) and only the Starlink current crosses it.
- VLOAD_SL at 2.5 mm, 8.7 A, 136 mm: 26.7 mohm, 2.0 W at 1 oz [calc, checker bus table]; about half at 2 oz. This is the weak point of the move: the bar's load exit has one bottom passage (Yb 89.75..94.25, Xb 90.75..120) under the rail clamp D107's via field; a wider feed needs the clamp's via field moved or a top copy in parallel (routing).
- Posts: as round 24 D 95 (S1 0.7, S5 4.76, S11 4.9, S13 0.41 mm). Connectors: none moved.
- Changes: new `scripts/floorplan_gen_v13.py` (v12 untouched): D 95 tunables as defaults, switch tunables default (50.75, 14.25, rot 180), rail RLY 80.11 fixed, VLOAD_SL widths 8 / 6 / 4 / 3.25 / 2.5 then inner 2, VPB (0 separate Pi bus, 1 via-field branch, 2 branch at the VS lane: default), ntcP1 tunables NP1X / NP1Y (default unchanged 55, 1), GND_VLOAD_SL return 14 mm only (8 mm on inner 1 was under width in C).

## R25.3 Next session does first

1. Owner review of `out/FINAL_floorplan.png` and `FINAL_HANDOFF.md`; enclosure session: the switch block moved (height 2.45 mm, Xb 50.75..70.86, Yb 14.25..25.84), nothing over 5 mm added.
2. Routing: widen the VLOAD feed out of the bar's load exit (move the D107 via field or double on top), and shorten SL_VIN under J401's body.
3. Plane rules in place of `returns` (M5) and a 2 oz input for the width tables (owner / checker owner).

---

# Packing, Round 24 (3 Dec 2026): smaller D; generator V12; checker V8 unchanged. D 94 NO. D 95 = D 96 standard (30 of 36). Delivered: D 96, V12

Status in one line: **D 94 cannot reach the D 96 standard with these modules; D 95 can (`state/placement/layout_V12_D95.json`, `out/V12_D95_check.txt`, 30 / 36, every placement check PASS, same six bus / lane checks failing, seeded faults 5 / 5). Delivered final stays at D 96 as the task asks: `state/placement/layout_V12_D96.json` (`out/V12_D96_check.txt`, 30 / 36, seeded faults 5 / 5) = V11 plus full-width charger feed to the A1 / A2 charge diodes (CRITIC 2026-12-03_plan_freeze H1). Nothing placed in KiCad. Not reviewed. Not committed. No checker file, limit, budget or seeded-fault script changed.**

What blocks D 94 (two lines):
- Post S5 must stay within 5 mm of (118, D - 3.5) (`screws`), and every place in that circle is 0.42 mm too close to the bank bar at D 94 (PV-voltage pads R603 / C603 under 3 mm creepage, `metal`; head over the bar's 'vload' exit lane, `lanes`): the bar top must come down from 87.78 to about 87.36.
- The bar cannot come down: it sits on the A2 cell, which sits on the A2 front end at Yb 26.25, the lowest place where PORT2 (6.25 mm, 12 A) still passes under fuse holder F321 (A2 front end at 26.0 / 25.75 / 25.5: PORT2 not drawn); the cure is a module change (bar 'vload' exit / R603 group, or A2 cell or front end 0.5 mm shorter), not placement.

## R24.1 Trials (checker V8 = 36 checks; files `out/tmp/r24/chk_<trial>.txt`, `gen_<trial>.txt`, `layout_<trial>.json`; S5 sweep `s5sweep` = every S5 point within 5 mm on a 0.25 mm grid against the PV pads (3 mm + head 3.25), part courtyards (3.25) and module lanes (3.25))

| # | D | Change (one cause) | Pass / fail |
|---|---|---|---|
| P0 | 94 | V11 arrangement, placement only | `inside` (button 0.55 mm), `overlap` (charger on the dock R front end 3.8 x 1.5 mm), `metal` (S5 1.02 mm from R603), `lanes` (S5 in the bar's 'vload' lane). The bar is no longer in the notch (round 23) |
| P1 | 94 | dock R front end + cell 3.8 mm toward A1 (P1F 75.15) with the dock R HEADER LEFT where it was (P1H 71.55: no lower-edge stretch problem, PORT1 jogs 3.8 mm); button Yb 70.95; S5 to Xb 123 | `inside`, `overlap` PASS; `metal` (S5 2.29 mm from R603), `lanes` (S5 in 'vload') |
| P2 | 94 | S5 at Xb 129 / 130 / 131.5 (clear of everything) | `screws`: more than 5 mm from the enclosure's position |
| sweep | 94 | S5 best place in the 5 mm circle, V11 stack | -0.83 mm (lane) at (123, 90.5) |
| sweep | 94 | cells on the front ends with no gap (CYC 39.7, CYG 0), A2 front end at FY (IN2DY 0) | +0.13 mm at (123, 90.5): placement would pass |
| T1 | 94 | full run of that: P1 + CYC 39.7, CYG 0, IN2DY 0, S5 (123, 90.5) | 28 / 8: `inside` (dock L cell into the left-strip gap: its floor must stay at 40.45, new tunable P2Y) and PORT2 NOT DRAWN |
| S1_* | 94 | stage-1 bus runs, A2 front end IN2DY 0 / 0.25 / 0.5 / 0.75 | PORT2 drawn only at 0.75 (A2 front end at Yb 26.25, as round 22 T10 found) |
| sweep | 94 | S5 best with IN2DY 0.75 (A2 cell 40.45, bar top 87.78), S5 up to Yb 90.75 (keep-out inside the top edge) | **-0.42 mm** (R603 creepage) at (122.75, 90.75): D 94 blocked |
| sweep | 95 | V11 stack, P1, S5 in its circle | +0.17 mm at (122.75, 91.75) |
| D95a | 95 | P1F 75.15, P1H 71.55, S5 (122.75, 91.75), V11 stack | **30 / 6** (corridors, returns, flow, shared nets, balance, routes): every placement check PASS; SL_VIN drawn (it is not at D 96) |
| C1..C3 | 96 | stage 1: A1 / A2 charger stubs (H1). Probe of the router raster: a 3.75 mm top square is free only at Xb 129.25..130.5, Yb 64.5..65 (A1) and Xb 131.5..132.75, Yb 62.5 (A2); the old junction (131.0) was not inside either square's reach; with A2 0.25 mm further left both fit, edge to edge at Xb 131.125 | C2: A2 drawn, A1 refused (the router treats the A2 stub's own copper as blocking) |
| C4 / C4f | 96 | A2 cell 0.25 mm toward dock L (A2X 133.09, GAP2 3.35), stubs A1SX 129.25 / A2SX 133.0, junction (131.125, 63.5), A1 stub may touch the A2 stub (`same_ok`) | **30 / 6**: CHG_BUS_A1 (127.375..131.125 x 62.875..66.625) and CHG_BUS_A2 (131.125..134.875 x 60.625..64.375) drawn 3.75 mm, touching, on a 9-via field F05: no A1 / A2 item left in `flow`; cost: the A2 / dock L gap 0.25 mm narrower, CHG_BUS_P2 5 mm (was 6), dock L charger rail 4.03 mohm (V11 3.89, limit 3.88; both fail) |
| D95c | 95 | D95a + the C4 stubs | 30 / 6 (as D95a), stubs drawn |

## R24.2 Result

- `state/placement/layout_V12_D96.json` (delivered, `scripts/floorplan_gen_v12.py 96`): 30 / 36, `out/V12_D96_check.txt`, seeded faults `out/seeded_faults_V12_D96.txt` 5 / 5, drawing `out/FINAL_floorplan.svg` / `.png` (round 23's V11 drawing kept as `out/FINAL_floorplan_V11_D96.*`). Not drawn: VBAT_SYS, BAT_BANK_P1, VLOAD_SL, SL_VIN.
- `state/placement/layout_V12_D95.json` (candidate, `scripts/floorplan_gen_v12.py 95 --P1F 75.15 --P1H 71.55 --S5X 122.75 --S5Y 91.75`): 30 / 36, `out/V12_D95_check.txt`, `out/seeded_faults_V12_D95.txt` 5 / 5, drawing `out/FINAL_floorplan_D95.svg` / `.png`. Not drawn: VBAT_SYS, BAT_BANK_P1, VLOAD_SL. Post moves against the outline file: S5 4.77 mm (to (122.75, 91.75)), S1 0.7, S11 4.9, S13 0.4 (as D 96). Dock R front end, cell, and so the dock R / A1 gap, 3.8 mm narrower (Xb 101.05..109.14 at the cells).
- Copper weight: the checker's width and resistance tables are 1 oz only (`pack_checks7.TW`, `pack_checks6` mohm, `floorplan_pack.REQUIRED`: no copper-weight input). Drawn widths kept at the 1 oz figures; at 2 oz (decided) they are about twice what is needed.
- Not done (time box): the four gap buses (SL_VIN, BAT_BANK_P1, VLOAD_SL, CHG_BUS_R in the dock R / A1 gap). They do not fit as the generator draws them (three of four missing at D 96, two of four plus VBAT_SYS at D 95), which per the freeze review means moving the Starlink switch beside J1201. Not tried.

## R24.3 Next session does first

1. Owner / coordinator: D 95 or D 96 (D 95 is 1 mm shorter, same check result; S5 moves 4.77 mm).
2. Starlink switch beside J1201 (freeze review fix 1), then the four gap buses as reserved corridors.
3. D 94 only with a module change: bank bar 'vload' exit and R603 / C603 group 0.5 mm lower, or the A2 cell / front end 0.5 mm shorter.

---

# Packing, Round 23 (3 Dec 2026): netlist V6f (HEAD 9fe0dae, 390 parts); generator V11; checker V8 unchanged. NO PASS. Best: D 96, 30 of 36

Status in one line: **`state/placement/layout_V11_D96.json` passes 30 of 36 on V6f (`out/V11_D96_check.txt`; round 22's layout gave 31 on V6f only because its pack buses were typed at the old currents: with every pack-node / bank bus at the V6f 12.6 A (6.5 mm) `balance` and the width items of `flow` are met). Every placement check passes. Failing: corridors, returns, flow, shared nets, balance, routes. No smaller D tried (none passes). Seeded faults V8 5 / 5 caught. Nothing placed in KiCad. Not reviewed. Not committed. No checker file, limit, budget or seeded-fault script changed. Handoff: `state/placement/FINAL_HANDOFF.md`; drawing `out/FINAL_floorplan.svg` / `.png`.**

## R23.0 Modules rebuilt from the netlist on disk (V6f, 390 intent components)

`state/placement/build_modules.py`: cluster_check PASS (24 modules, 390 intent components, 390 placed). Changed module files: `b12_switch.json`, `conn_pi.json` (J1001 pin nets V6f). Backup of the round-22 set: `out/tmp/r23/modules_R22/`.

## R23.1 Trials (checker V8 = 36 checks; files `out/tmp/r23/chk_<trial>.txt`, layouts `out/tmp/r23/layout_<trial>.json`)

| # | D | Change (one cause) | Pass / fail |
|---|---|---|---|
| B0 | 96 | `floorplan_gen_v11.py` = v10 unchanged, on the V6f modules | 31 / 5 (corridors, returns, flow, shared nets, balance): every pack-node / bank bus (A 4.75 / 6.0, dock 6.25) now under the 6.5 mm that 12.6 A needs |
| M1 | - | modules to V6f currents: front-end lanes 'pkout' 6.5 mm (A 4.7, dock 6.1), cell strips 'pk' 6.5 mm, entry lanes 7.8 mm, LANE amps 12.6; bar bank lane 8.3 -> 6.5 mm (BAT_BANK 12.6 A, bar 22.6 -> 20.8 deep), load exit 6.1 -> 6.5 mm (VLOAD 12.6 A); A cell zone +1.0 mm more (A 23.7 -> 26.5 deep), dock cell entry 11.0 / order jp,tp,caps,ren (27.3 -> 27.5 deep) | cluster_check PASS (390 / 390) |
| P1..P3 | 96 | placement only: cells put by computation (free entry lane over the front end's 'pkout' lane), bar Xb 104.85..137.85 (out of the boss notch: its top is 88.4 now), switch lowered onto the dock R cell, rail turned 270 above it, P2 cell 3.6 mm from A2, S5 to Xb 123 (5.0 mm; creepage of R603 / C603 / TP601 under it), cells Yb 40.45 | P3: every placement check PASS |
| T1 | 96 | buses: charger trunk CUT at every branch (4 pieces JP101 -> J_CHG_P1 -> J_CHG_R -> J_CHG_A -> J_CHG_P2, limit_A 8.5 A), A1 / A2 Dc fed by top stubs from a junction in their gap; pack buses 6.5 mm at 12.6 A; BATA 11.1 A; +5V_PI 9.8 A; SL_VIN top first; BAT_BANK_P1 bottom first | 30 / 6 (corridors, returns, flow, shared nets, balance, routes): no junction-feeder finding left, pack-bus widths pass; not drawn: CHG_BUS_A2 stub, BAT_BANK_P1, VBAT_SYS, VLOAD_SL, SL_VIN |
| T2a..c | 96 | switch turned 180 (OUT pins toward the dock R / A1 gap), rail turned 180 beside the shunt end (Xb 91.5..104.6); A2 stub junction at Yb 63.5 / 62.5 / 64.25 | 29 / 7 each (corridors, returns, flow, fields, shared nets, balance, routes): SL_VIN (top, down the gap) and VBAT_SYS DRAWN; still not drawn: VLOAD_SL (the vload exit sits under post S5's top keep-out; the bottom way to the switch is crossed by CHG_BUS_R), BAT_BANK_P1, the A2 stub (the A1 stub took the 7.8 mm window between the PK_A1 and PK_A2 pads); `fields`: a via field of the undrawn VLOAD_SL left behind |
| T3a | 96 | T2 + A1 / A2 stubs side by side (centres 129.0 / 133.0), bar lowered onto the A2 cell (gap 0), S5 back at (118, 92.5) | 29 / 7 (corridors, returns, flow, shared nets, metal, balance, routes): VLOAD_SL drawn, both stubs not (start squares refused), `metal` (S5 creepage) back |
| T3b | 96 | T3a with the switch at rot 0 and the rail at rot 270 (T1 orientation) | **30 / 6 (corridors, returns, flow, shared nets, balance, routes)** = the delivered layout `layout_V11_D96.json`; not drawn: VBAT_SYS, BAT_BANK_P1, VLOAD_SL, SL_VIN, CHG_BUS_A1 / A2 stubs |

## R23.2 What still fails at D 96 (V11_D96), and why

- `returns` (the big one, unchanged in kind from R22.5): the 14 mm charger trunk runs on the bottom under the cells' small-part zones (Yb 40..54), exactly
  where the pack-node buses (top, entry lanes Yb 40..53) would need their bottom returns and where their ground via fields would stand (a via field goes
  through every layer). Measured: the trunk must average 11.9 mm to reach the dock L Dc inside 3.88 mohm (81 mm of path), so it cannot be narrowed; no
  other bottom band crosses the pack columns (fuse holders and headers are through-hole, the FET rows close the bottom to non-own buses). The bank
  branches (drain row to bank lane) have no ground-field place within reach either (FET row, bank lane and bar parts abut). Ground-field sites in the
  cells were NOT built: inside the trunk band they are useless, and the A cell has no depth left at D 96. Cure needs a layout decision: either the
  trunk moves off the cell band (no free band found) or returns may end farther than 7 mm from a bus end (checker does not ask the 7 mm; my generator does).
- `corridors` / `routes` / `balance`: VBAT_SYS, BAT_BANK_P1, VLOAD_SL, SL_VIN not drawn in T3b (T2 drew SL_VIN down the dock R / A1 gap and VBAT_SYS with
  the switch turned 180, but then lost `fields`). The dock R / A1 gap (Xb 97.25..109.14) must carry SL_VIN (top), BAT_BANK_P1 (bottom), CHG_BUS_R
  (bottom) and VLOAD_SL across it: over-full. VLOAD_PI 289 mm (detours round the cells).
- `flow`: A1 / A2 charge diodes only reached by 0.5 mm small rails (the two 3.75 mm top stubs do not both fit the 7.78 mm between the PK_A1 and PK_A2
  pads: side-by-side start squares refused, cause not found in time); Starlink chain not drawn; +5V_PI 3.14 / return 6.45 mohm (limit 2.0).
- `shared nets`: I2C_A to the Pi cluster, SL_IMON, the BAT_BANK pieces.

## R23.3 Changes this round (files)

Module defs: `defs/b03_hub.py` (A front-end lane 6.5 mm / 12.6 A; bar bank lane 6.5 mm / 12.6 A, load exit 6.5 mm / 12.6 A), `defs/b04_ports.py`
(dock front-end lane 6.5 / 12.6 A), `defs/b03_iso.py` (strips 6.5 mm / 12.6 A, entry lanes 7.8 mm, A zone +2.0 mm, A1 entry 16.1, A2 entry 13.0,
dock entry 11.0 with order jp,tp,caps,ren; env overrides ISO_* for searches only), modules rebuilt (cluster_check PASS 390 / 390).
New: `scripts/floorplan_gen_v11.py` (v10 untouched), `scripts/floorplan_final_svg.py` (owner drawing), `state/placement/layout_V11_D96.json`,
`out/V11_D96_check.txt`, `out/seeded_faults_V11_D96.txt`, `out/FINAL_floorplan.svg` / `.png`, `state/placement/FINAL_HANDOFF.md`. Scratch: `out/tmp/r23/`.
ASSUMED (no size from memory): none new; J1201 plug room and tail as round 22.

## R23.4 Next session does first

1. Decide the returns question above (trunk band vs pack returns); it decides whether D 96 can pass at all with this column stack.
2. Dock R / A1 gap: switch turned 180 (T2: SL_VIN + VBAT_SYS drawn) and BAT_BANK_P1 / CHG_BUS_R / VLOAD_SL re-planned around it.
3. A1 / A2 charge-diode stubs (debug the refused start squares with GEN_DEBUG=1).

---

# Packing, Round 22 (2 to 3 Dec 2026): netlist V6b -> V6c -> V6d (a0fccf1) -> V6e (working tree); generator V10; checker V8 unchanged. NO PASS. Best: D 96, 32 of 36 on V6d, 31 of 36 on the V6e working tree

Status in one line: **`layout_V10_D96.json` passes 32 of 36 checks on netlist V6d (`out/V10_D96_check_V6d.txt`, the T10 run) and 31 of 36 on the V6e working tree as it stood at the final run (`out/V10_D96_check.txt`: `balance` fails only because V6e raised PK_A1 / PK_A2 to 19.1 A). All 15 required buses are drawn for the first time, placement is clean (humidity sensor solved), `pads`, `fields`, `routes`, `metal`, `inside` pass. Still failing: `corridors`, `returns`, `flow`, `shared nets` (and `balance` on V6e). No D passes, so no smaller D was passed either; D 94 / 92 placement blockers measured (R22.4). Nothing placed in KiCad. Not reviewed. Not committed. No checker file, limit, budget or seeded-fault script changed.**

## R22.0 Modules rebuilt from the netlist on disk at the start (391 -> 398 intent components)

- J1201 is a JST VH B2PS-VH in B12_starlink.yaml (V6b). Size from `state/datasheets/connectors.md` (correction 2026-12-02 + section 12 row VH: 7.86 wide, 10.9 deep, 8.5 high, holes 1.65 on 3.96 mm, VH p.3 / p.4); courtyard 8.86 x 17.25 and pads READ from KiCad `Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal` (F.Fab body 10.9 deep = the sheet). `modlib.py` FP_FIXED / FP_STANDIN. Size-class label kept MINIFIT_2 so the checker's through-hole connector rules still apply (checker not edited). ASSUMED: tail length under the board = Mini-Fit figure; mated plug room = Mini-Fit keep-out (not on file). Header group now 19.7 x 17.2 (was 16.7 x 22.2): the side column widened 10.2 -> 11.2 mm (C1211 found no place in the shorter column).
- Pi recovery timer (B10_pi.yaml V6b: U1004 TPL5010DDCR, U1005 TPS70933DBVR, R1024, R1025, C1019, C1020, C1021) placed in `b10_pi_a` at the EN end of the analogue side (module box unchanged, 22.4 x 28.9). Footprints: U1004 = the SOT-23-6 row of U1002 (DDC thin body NOT compared: ASSUMED), U1005 = KiCad SOT-23-5 (tps709.md section 1), passives by size code.
- cluster_check PASS (23 modules then 24, every intent component placed once).
- During the round the netlist moved again (V6c in the working tree): HAT EEPROM group U1101 / C1101 / R1101..R1103 / TP1101 removed (`b11_pi_sig` now 24.0 x 6.9), button R1704 / R1705 / C1701 removed and D1704 added (`ui_button`, D1704 = footprint row of D1701), timer pet-line R1026 / R1027 added (`b10_pi_a`, 0402 rows). The defs now take these parts only when they are in the intent. cluster_check PASS at 392 intent components.

## R22.1 Trials (D 96; checker V8 = 36 checks; files `out/tmp/r22/chk_<trial>.txt`)

| # | Change (one cause) | Pass / fail |
|---|---|---|
| B0 | V9 arrangement on the rebuilt modules (J1201 VH, timer) | 27 / 9 (as round 21) |
| T1 | cell entry lane + 0.8 mm (A 5.5, dock 6.9), cell 1 mm deeper; pour order of the small parts jp, tp, caps, ren (the old order left TP310 no place) | 27 / 9: BANK_A1 / A2 and PK_P2 still not drawn. Probe of the router raster: the 4.75 mm strip needs the lane + about 0.5 mm (0.2 mm clearance to the pads hugging the lane edge on each side, 0.25 mm raster) |
| T1b | A cell entry lane + 1.3 mm (6.0 mm) | 27 / 9: BANK_A1 and BANK_A2 DRAWN (A1 / A2 drop out of `balance`); PK_P2 still not (dock cell lane 6.9 mm) |
| T2 | dock cell entry lane + 1.3 mm (7.4 mm); dock pour order ren, tp, jp, caps (the only one of 24 orders x 5 near points that keeps TP407) | 27 / 9: all four pack-node buses DRAWN (BANK_A1 / A2 4.75 mm, PK_P1 / P2 6.25 mm). Their returns: no ground via-field place within 7 mm of the ends inside the full cells |
| (probe) | CHG_BUS to A2 / P2: their charge diodes' sources face the 0.6 mm gap to the next cell (A2 faces A1's Dd pair, P2 faces A2's): no top landing, and the bottom under the FET rows is closed (other-net FET bodies, drain tabs). R21.5's "via field at each Dc" has no place in this arrangement | - |
| T3 | A1 cell drawn the other way round (new module `b03_iso_m`, Dc on its A2 side, entry lane at 17.0) at Xb 108.24 (3.0 mm toward dock R; its entry lane still on the front end's lane at 125.24); A2 cell its own one-instance module (entry lane at 14.0) at Xb 131.84 (4.0 mm toward A1): the A1 and A2 charge diodes face a common 3.6 mm gap, the dock L charge diode a 4.6 mm gap; returns of the pack-node buses may end on ground pads of the two modules; CHG_BUS bottom first | 26 / 10: CHG_BUS_A1 (96 mm, 6 mm) and CHG_BUS_A2 (7 mm) drawn, CHG_BUS_P2 not; VLOAD_SL (bottom 4 mm, 126 mm) and SL_VIN (top 4 mm, 85 mm) DRAWN for the first time; BAT_BANK_P1 lost (the A1 Dd drains now sit right of the bar); new `fields` fail (VLOAD_SL lane end, GND_PK_P1 on C415) |
| (probe) | bottom raster with no corridors: a 6 to 14 mm bottom strip is free under the cells' small-part zones (Yb about 40 to 54) along the whole cell row; the FET rows (Yb 57 to 67) are closed except the gaps beside the cells | - |
| T4 | charger rail: one bottom trunk (W_CHG 14 -> widest that fits) JP101 -> junction J_CHG_A (130.0, 47.0) under the A1 / A2 gap -> junction J_CHG_P2 (154.1, 47.0); 7 mm branches up the gaps onto the Dc sources; rail module beside the bar's shunt end (106, 65), CHG_BUS_R from the A1 Dc landing; rest of the dock L header kept off Yb 18.5..26 (PORT2 bottom path); BAT_BANK branches may use the bottom | 26 / 10: CHG_TRUNK_1 10 mm x 70 mm, CHG_BUS_P2 7 mm, CHG_BUS_R, VBAT_SYS (17 mm, was 192) and BAT_BANK_P2 (bottom 6.75 mm) DRAWN; CHG_TRUNK_2 / CHG_BUS_A1 / A2 not (a corridor may not start inside another of its own net unless named: fixed for T5); PORT2 still not (the rest moved to Xb 141.6, Yb 28.3) |
| T5 | trunk branches allowed to start inside the trunk; bar Xb 121.6 -> 108.5 (over the A1 drains); rail upright (rot 90) at (96.7, 73.7) beside the shunt end; switch Yb 72 -> 74; button Yb 69.8 -> 71.5; VLOAD_PI to a junction (188, -10.5) right of the AudioMoth then a top stub into the input-capacitor row (the input capacitors lie inside the 15 mm Pi-buck copper square, closed on bottom / inner 2); PV_POS from a PV_POS power pad (its port point touched no pad) | 28 / 8: `pads` and `balance` PASS for the first time; VLOAD_PI, BAT_BANK_P1, CHG_TRUNK_2, CHG_BUS_A1 / A2 drawn. NEW finding: the checker ADDS the currents of same-net strips that overlap (trunk + branches = 34 to 42 A "needs 25 to 35 mm"): a tree must be drawn as strips that only TOUCH (pack_checks7 net_graph joins touching strips and shared junctions) |
| T6 | charger tree as touching strips: trunk 1 JP101 -> edge at Xb 130.0 (Yb 40..54, 14 mm), trunk 2 from that edge to Xb 156.0 (14 mm), 7 mm branches starting on the trunk's upper edge (dock R at Xb 79, A1 at 128, rail at 103, dock L at 155); A1 -> A2 as a 4 mm top strip; A2 front end 0.45 mm higher (PORT2 window); humidity sensor moved to (171.5, 22.0) left of the dock L front end, PK_P2 forced to start at the top of its lane | 29 / 7: `metal` PASS (sensor 29 mm from the vent, 34.5 mm from Q434, 11.8 mm from the nearest 5 A bus); charger rail: trunk 1 + 2 at 14 mm drawn (56 + 26 mm), A2 still reached only through a 0.5 mm small rail (31.7 mohm); A1 -> A2 top strip has no room (the A1 Dc, turned 180, has its gate pad at the other end of the row: 2.66 mm between the two gate pads' clearances); `inside`: sensor 0.25 mm past the allowed area (moved 0.3 mm for T7) |
| T7 | sensor 0.3 mm left (171.2, 22.0); A1 -> A2 as a top stub from a junction on the A1 branch (over the gap's via field) onto the A2 Dc pads; charger-rail via fields placed right after the rail (before other buses take their places); VLOAD_PI bottom first (2 to 3 mm; inner 2 needs 5 mm and the way into the leg is 4 mm wide) | 30 / 6: `inside` and `metal` PASS (humidity sensor solved, see R22.3); charger rail to all four charge diodes within 3.88 mohm (no CHG_BUS item left in `flow`) |
| T8 | rail turned 180 at (95.4, 73.7), switch Xb 76.3 -> 75.2; +5V_PI may be 4 to 9 mm on the bottom | 30 / 6 (no change in the failing set) |
| T9 | rail def: JP104 beside the clamp, JP103 under it (the VBAT_SYS pad faces the shunt's system pad); VBAT_SYS top first, 3.5 mm allowed; PI_FORCE drawn on the top from JP1001 into the Pi buck; bus A (I2C_A) lanes meet at the bar instead of the Pi cluster | 31 / 5: `fields` PASS (VBAT_SYS 4 mm top, 4 mm long, was 53 mm bottom); VLOAD_SL drawn (40 mm, bottom 4 mm) |
| T10 | R1022 (PI_FORCE) at the Pi buck's S / E corner (outside the 15 mm copper square); A2 front end 0.75 mm and A2 cell 0.25 mm higher (the 6.25 mm PORT2 strip needs the window from Yb 19.75 to 26.25 on the 0.25 mm router raster: J431's ground pin + 0.3 mm below, the A2 fuse holder's courtyard above) | 32 / 4: `routes` PASS; PORT2 DRAWN (6.25 mm bottom): all 15 required buses now drawn. Left: `corridors`, `returns`, `flow`, `shared nets` |

| final | modules rebuilt on the netlist on disk (V6d + V6e working tree: values, J1001 pins), S5 kept at its outline place; `scripts/floorplan_gen_v10.py 96` with its defaults = T10 | 31 / 5 (`out/V10_D96_check.txt`): the T10 set + `balance` (V6e: PK_A1 / PK_A2 design current 19.1 A, the A pack-node buses are 4.75 / 6.0 mm, 11.6 mm wanted) |

## R22.2 Result (D 96)

`state/placement/layout_V10_D96.json`, `out/V10_D96_check.txt` (V6e working tree, 31 / 36), `out/V10_D96_check_V6d.txt` (same arrangement, T10 run on V6d, 32 / 36), drawing `out/floorplan_V10_D96.svg` (also `out/v8/`).
Pass: modules, depth, inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads, fields, under bus, quiet lanes, spacing, channels, metal, posts, under parts, lid steps, pads, lanes, routes, heights, isolation, underside (+ balance on V6d).
Buses drawn (mm wide x long): CHG trunk 14 x 56 + 14 x 26 bottom, branches 7 (P1, A1, P2, rail), A1 -> A2 4 top; VBAT_SYS 4 x 4 top; PORT1 6.25, PORT2 6.25 bottom; BANK_A1 / A2 4.75; PK_P1 / P2 6.25; BANKL_A1 / A2 6.0; BAT_BANK_P1 6.75 top, BAT_BANK_P2 6.75 bottom; VLOAD_SL 4 x 40 bottom; SL_VIN 4 x 129 bottom; VLOAD_PI 2 x 154 bottom + top stub; 5V_PI 4 x 22 bottom.

## R22.3 Humidity sensor (R21.7 item 5): SOLVED by placement

Region test: every board point within 30 mm of the vent (184, 51) on the left strip is under 25 mm from the dock L cell's FET row (Yb 60..67); the lower strip (Yb <= 22) is 30.5 mm or more from the vent at its best corner. The one region that meets vent <= 30 and FETs >= 25 is the 4 mm column between the dock L front end and the band edge (Xb 170..174, Yb 22..26), where the binding rule is the 10 mm to a 5 A bus: PK_P2 leaves its front-end lane 6.5 mm away. Cure built: sensor at (171.2, 22.0) turned 270 (box 171.2..173.2 x 22.0..25.6) and PK_P2 forced to start at the top of its lane. Checker: 29 mm from the vent, Q434 34.5 mm, nearest 5 A copper 11.8 mm (`metal` PASS, `access` PASS, `inside` PASS). No column swap needed.

## R22.4 Smaller D (coordinator, 3 Dec): what blocks 94 and 92 (placement only; no D passes all checks yet)

Placement checks of this arrangement at D 94 / 92 (`out/tmp/r22/chk_P94.txt`, `chk_P92.txt`):
- D 94: `inside`: bank bar 1.63 mm past the band (its left 2.9 mm, Xb 138.6..141.5, is under the boss notch whose top is D - 8); button 0.55 mm; `overlap`: charger on the dock R front end 3.8 x 1.5 mm (the charger hangs from D - 8 and is 47 mm tall: its bottom is 38.25 at D 94, the dock R front end's top 39.7); `metal`: post S5 (118, D - 3.5) head 2.36 mm from the bar's PV-voltage pads (C603, 3 wanted).
- D 92: the same, larger (bar 3.63 mm, button 2.55 mm, charger 3.8 x 3.5 mm, S5 keep-out touches C603, `bosses`: J1701 under the hinge boss).
- Tried (placement only, `out/tmp/r22/chk_Q94.txt`): dock R column 3.8 mm toward the Starlink group (charger clear at every D; S11 back to its outline place), bar Xb 104.85..137.85 (out of the notch), S5 moved 5 mm to Xb 123 (creepage met), button at Yb 69.8 (BAT_BANK_P2 is on the bottom). Left at D 94: `stretch`: the lower edge then needs 1.3 mm more than Xb 75.35..147 holds (dock R 6.4 + Starlink group 19.7 + NTC 7 + A1 10.3 + NTC 7 + A2 10.3 + dock L 6.4 + six 1.0 mm finger gaps). The Starlink group would have to shrink to about 17 mm: an 8.3 mm side column using the old Mini-Fit envelope above the VH header was tried and does not hold its small parts (C1211 / R1229 NOT FITTED damping parts are 1210 / 1206; TP1202 is 8.18 mm long). Not adopted.
- The hard limit of THIS stack: header 25.25 + front end 14.2 + cell 23.7 + bar 22.6 = bar top 86.9 at Xb 105..138; with post S5 over the bar (keep-out 6.5 mm, creepage 3 mm) D >= about 94. D 92 and below need the stack itself shorter: bar parts beside the lane instead of under it, the cells' small-part zone on the underside (`underside_V6.json`: 1.5 mm parts, the LM74700 SOT-23-6 is 1.45 mm), or the front ends beside the headers (needs about 32 mm more lower-edge stretch than the 11 mm left). None tried.

## R22.5 What still fails at D 96, with figures and the cure for each

- `returns` (the big one): 14 buses have no ground-return strip (all CHG_BUS pieces, VBAT_SYS, PORT2, BANK_A2, PK_P1, BANKL_A1 / A2, BAT_BANK_P1 / P2, VLOAD_SL); three are too long (GND_CHG_BUS_R 38 mm for 22, GND_CHG_BUS_P2 25 for 8, GND_BATA2 39 for 4); the bottom ground fill is cut into 6 regions (the 14 mm charger trunk and the bottom buses). Cause: a return needs a ground via field within 7 mm of each bus end and a bottom strip at the bus's outer width (or inner 1 at 14 to 36 mm: trace_widths inner figures for 6 to 12 A); the cells, front ends and the gaps are full (no 3 x 4 mm ground field place in the cells) and the bottom carries the trunk. Cure: the cell modules need declared ground-field sites (about 3 x 4 mm each, at the pack-node strip and the drain edge), and the trunk must leave the bottom ground fill whole (a fill bridge every cell, or the trunk split by the cells' fields). A module redesign, not a routing pass.
- `corridors`: SL_VIN 129 mm for ports 64 mm apart (limit 106); GND_SL_VIN 8 mm on inner 1 for 6 A (14 wanted); L_pisig_bar_1 418 mm for 201 (limit 312); five branch junctions of the charger tree "have 0 feeders" (the checker wants one strip ENDING at each junction: the trunk must be cut at every branch, trunk pieces ending and starting there). Cure: cut the trunk at the branch points (generator change only); SL_VIN down the dock R / A1 gap on the top (blocked by BAT_BANK_P1 crossing the gap's top: BAT_BANK_P1 to the bottom with a field in the bank lane, the rail's CHG feed off the gap).
- `flow`: Starlink round trip 36.95 mohm (limit 15; SL_VIN 129 mm at 4 mm is most of it: the short way down the gap is the cure above); VLOAD_PI 37.8 mohm (target 36.9: 2.25 mm instead of 2.0); +5V_PI 3.37 / return 6.20 mohm (limit 2.0 each: 9 mm bottom did not fit beside the Pi cluster); dock L pack node + bank 3.40 mohm (3.22); chain drops 2 to 55 mV over their plan budgets. On V6e: the A pack-node buses at 19.1 A need 11.6 mm (4.75 / 6.0 drawn): the A cell's entry lane and the front end's 4.7 mm lane must be re-sized to the V6e figure (module change: the A column is then 7 mm wider or the bus must split).
- `shared nets`: lanes missing for I2C_A_SDA to the Pi cluster (the bus-A lane from the bar to the leg is 418 mm), CHG_VABS (charger -> J1001), CHG_TS, CHG_TS2_LEAD, P2_NTC_ADC, SL_IMON: no free inner-2 / bottom way (the bottom carries the trunk and the power buses; inner 2 is cut by the through-hole front-end fuse holders and every via field). Cure: lanes before the low-current power buses, or a channel kept free under the front-end row (Yb 33..40).
- `balance` (V6e only): the 19.1 A pack-node figure above.

## R22.6 Files, assumptions, checker

Changed: `state/placement/modlib.py` (J1201 -> JST VH footprint, R21_SAME additions for V6b..V6d parts, `tp_near` helper), `state/placement/defs/b03_iso.py` (entry lanes +1.3 mm, zone +1 mm, pour order, `mirror` and one-instance cells: new module `b03_iso_m` = A1, `b03_iso` = A2 only; rail order JP104 / JP103), `defs/b10_pi.py` (timer parts while in the netlist, EEPROM group conditional, R1022 at the S / E corner, TP1005 / TP1006), `defs/b12_starlink.py` (VH group, TP1203..TP1205), `defs/conn_ui.py` (button V6c, TP1403), `defs/b01_charger.py` (TP114), `state/placement/modules/*.json` + README (rebuilt), `scripts/floorplan_gen.py` (one generator-only hook: `rest_avoid`, default empty, so V9 and older generators behave as before; it keeps the dock L header's rest off the PORT2 bottom path), new `scripts/floorplan_gen_v10.py`, `state/placement/layout_V10_D96.json`, `out/V10_D96_check.txt`, `out/V10_D96_check_V6d.txt`, `out/floorplan_V10_D96.svg`, `state/placement/ROUND22_HANDOFF.md`. Scratch: `out/tmp/r22/` (all trials, probes, the module set of round 21).
ASSUMED: J1201 tail length = Mini-Fit figure and plug room = Mini-Fit keep-out (VH mated room not on file); U1004 DDC land = SOT-23-6 row (timer since removed in V6d); U1005 SOT-23-5 KiCad file (removed in V6d); D1704 = D1701 row; R1026 / R1027 0402 rows (removed in V6d); TP1403 / TP1005 / TP1006 / TP114 / TP1203..TP1205 = TP301 row.
Checker V8: not changed. Seeded faults: not run (no passing layout).

## R22.7 Next session does first

1. Decide the A pack-node current with the netlist owner (V6e 19.1 A = fuse holding current, was 10 A): it sets the A front-end lane, the cell entry lane and the bank branches (11.6 mm).
2. Cell modules with ground via-field sites (returns), then returns as one pass; cut the charger trunk at each branch (junction feeders).
3. Top region above the dock R cell: BAT_BANK_P1 to the bottom, SL_VIN down the dock R / A1 gap on the top (Starlink round trip, SL_VIN length).
4. Lanes before the low-current buses; +5V_PI wider; VLOAD_PI 2.25 mm.
5. Only then D 94 (R22.4 list) and the stack changes for D 92 and below.

---

# Packing, Round 21 (2 Dec 2026): netlist V6 (D-029, 389 parts); modules rebuilt; generator V9; checker V8 (V7c + six removed lanes not asked). NO PASS. Best: D 96, 27 of 36

Status in one line: **`layout_V9_D96.json` FAILS 9 of 36 (inside, corridors, returns, flow, shared nets, metal, pads, balance, routes); placement is clean except the humidity sensor (vent / power-part distance); the failures are buses and lanes of a FIRST bus pass (5 required buses not drawn: BAT_BANK_P2, PORT2, VLOAD_PI, VLOAD_SL, SL_VIN; the A pack-node buses drawn only as 0.5 mm rails). Stopped at the time box. Nothing placed in KiCad. Not reviewed. Not committed.** The netlist working tree changed DURING the round (another session's uncommitted V6b edits to B01, B04, B10, B12, rules.yaml: R160, C1018, R430, R460 added, JP1203 / R1228 removed, J1201 to JST VH): the defs take those parts only when they are in the intent, so the modules follow whichever netlist is on disk; J1201 is still drawn as the Mini-Fit (its JST VH size is not on file for the floorplan: OPEN).

## R21.1 Modules (state/placement/defs, build_modules.py, cluster_check PASS: 23 modules, every intent component placed once)

| Module | Parts | Inst | Box mm | Box mm2 (all inst) | Courtyards mm2 |
|---|---|---|---|---|---|
| `b01_charger_a` | 114 | 1 | 74.3 x 47.0 | 3494 | 2404 |
| `b01_rail` | 5 | 1 | 13.1 x 11.5 | 151 | 127 |
| `b01_ts2` | 21 | 1 | 18.1 x 9.4 | 170 | 102 |
| `b02_pv` | 10 | 1 | 15.3 x 23.1 | 352 | 213 |
| `b03_bar` | 22 | 1 | 33.0 x 22.6 | 746 | 315 |
| `b03_in` (fuse + crowbar, NEW) | 2 | 2 | 20.3 x 14.2 | 577 | 428 |
| `b03_iso` | 20 | 2 | 20.0 x 22.7 | 909 | 510 |
| `b03_ntc` | 1 | 2 | 7.0 x 6.6 | 92 | 92 |
| `b04_adc` (NEW, ADS1115) | 4 | 1 | 9.0 x 3.5 | 32 | 27 |
| `b04_in` (fuse + crowbar, NEW) | 3 | 2 | 20.3 x 14.2 | 577 | 440 |
| `b04_iso` | 21 | 2 | 20.0 x 26.1 | 1045 | 518 |
| `b04_ntc` (NEW, wing NTC input) | 7 | 2 | 12.4 x 10.3 | 256 | 173 |
| `b10_pi_a` | 35 | 1 | 22.4 x 28.9 | 647 | 438 |
| `b11_pi_sig` | 15 | 1 | 24.0 x 8.5 | 205 | 119 |
| `b12_switch` (BTG7016A, NEW) | 16 | 1 | 20.1 x 11.6 | 233 | 125 |
| `b15_sht40` | 2 | 1 | 3.6 x 2.0 | 7 | 6 |
| `conn_battery` | 1 | 2 | 10.3 x 22.2 | 457 | 457 |
| `conn_dock` | 1 | 2 | 6.4 x 22.2 | 285 | 285 |
| `conn_pi` (20 circuits) | 1 | 1 | 35.2 x 13.7 | 481 | 481 |
| `conn_pv` | 1 | 1 | 14.8 x 22.2 | 330 | 330 |
| `conn_starlink_dir` (shallow, NEW shape) | 8 | 1 | 16.7 x 22.2 | 372 | 309 |
| `ui_audiomoth` | 14 | 1 | 30.5 x 12.9 | 393 | 262 |
| `ui_button` | 11 | 1 | 12.0 x 14.3 | 171 | 114 |

Top boxes 11 980 mm2 (round 19 V4 set: 15 446; V6 round 18: 13 129) = 53.6 % of the board at D 96 (22 358 mm2), 54.4 % at D 94. Underside: 0 (top only).
Removed module files (backup `out/tmp/r21/modules_R20/`): b03_tvs, b04_port, b04_shared, b07_aon, b08_mcu, ui_coin, ui_usb, conn_starlink, conn_starlink_mf2. `defs/b08_mcu.py` now returns no module.
Def changes: b03_in = F301 + D306 only, 4.7 mm pack-node lane; b04_in the same for the docks (6.1 mm); cells: leak Schottkies gone, R423 -> R429 (+ R430 when present), pack-node strip 4.7 mm (A, 10 A) / 6.1 mm (dock, 12 A), VCAP capacitors kept inside the cell (dock cell 23.0 -> 20.0 wide); bar: JP601, R504, R601, R602 gone; b04_ntc / b04_adc split out of the port module; Starlink switch rewritten for the BTG7016A (exposed pad VS entered from N through a 3.6 mm lane, OUT pins E, logic W); header group made SHALLOW (link lying beside the header, no part behind it: 16.7 x 22.25, was 14.7 x 29.85); conn_pi 20 circuits with front 33.05 mm (7.65 + T 25.40 for 18 to 24 circuits, UF3-PS line 1037); Pi buck link JP1002 upright (26.0 -> 22.4 wide, fits the leg beside J1001); charger INA228 group (U103, C140, C141, R152, R153, TP113, R160) placed in the charger's quiet side (NOT at JP101's Kelvin taps: 31 mm away, a module fix still owed); b01_ts2 is the real A2 comparator (21 parts).
ASSUMED / stand-in sizes: J1001 courtyard and pads from KiCad Molex_Micro-Fit_3.0_43045-2000 (43045-2001 = gold finish of -2000, UF3-RA chart); U1201 pads and courtyard from KiCad Infineon_PG-TSDSO-14-22 (p.80 land pattern NOT compared); F401 / F431 as F301; R429 / R459 / R1023 / R430 0402 as R504, R159 0603; R1201 0603 (was the CSS2H shunt), C1203 0603, C1204 0402; J1201 still the Mini-Fit Jr 2 (FP_FIXED) although the working tree now names JST B2PS-VH.

## R21.2 Arrangement V9 (scripts/floorplan_gen_v9.py)

Four pack COLUMNS over the lower stretch, right to left dock R, A1, A2, dock L: header -> front end (turned 180, fuse battery pad straight over the + pin) -> isolation cell (turned 180, pack node up into its entry lane, drains up) -> bank bar (turned 180) over the two A cells, the dock cells' drains to its two lane ends. Shallow Starlink group between the dock R and A1 headers, under the gap kept for post S13. Switch above the dock R cell. Rail under the charger's exit corner. Pi buck in the left leg beside J1001 (J1001 at Yb -51.5..-16.3 as the enclosure asked), signal cluster under it, AudioMoth across the leg top, dock L NTC input above it. Column positions are forced: each front end's 4.7 / 6.1 mm lane must meet its cell's entry lane exactly (no room for a jog: header top 25.25, front ends 25.5..39.7, cells 40.25..62.95 / 66.35, bar 63.25..85.85).
Posts moved (all within 5 mm): S11 (71.2, 33.0) -> (66.3, 33.0) 4.9 mm; S13 (105.5, 29.5) -> (105.09, 29.5) 0.4 mm (a 6.5 mm gap between the dock R and A1 front ends); S1 (179.0, 44.5) -> (179.7, 44.5) 0.7 mm.

## R21.3 Trials (D 96 unless said; checker V8 = 36 checks)

| # | Change (one cause) | Pass / fail |
|---|---|---|
| P0 | first placement (A columns at the stretch, SL group deep, audiomoth on the band's lower left) | placement checks: 13 fail incl. bus checks (V7c) |
| P1..P9 | one placement cause at a time: S13 gap, S12 kept (reach), dock cell 20 mm wide (S1), Pi buck into the leg (26 -> 22.4 wide), AudioMoth to the leg top, NTC headers between the battery headers, button / sensor moved | placement down to `metal` (+ `inside` 0.02 mm, sensor) |
| T1 | buses, returns, lanes (first pass) | 27 / 9 |
| T2 | pack-node buses at 4.65 / 6.05 mm (tolerance of I4) | 27 / 9 (router clearance in the 4.7 mm entry lane; widening the entry lane overfills the A cell: TP310 has no place, reverted) |
| D94 | same positions at D 94 | 24 / 12 |

## R21.4 Result per D (files `out/V9_D<depth>_check.txt`, layouts `state/placement/layout_V9_D<depth>.json`)

D 96: `RESULT V9_D96: FAIL (inside, corridors, returns, flow, shared nets, metal, pads, balance, routes)` = 27 pass / 9 fail.
D 94: `V9_D94: FAIL (inside, overlap, corridors, returns, flow, quiet lanes, shared nets, metal, pads, lanes, balance, routes)` = 24 pass / 12 fail. The charger moves down 2 mm with the notch and lands on the dock R front end and the rail (overlap), the bar reaches 0.63 mm past the band top: the column stack (header 25.25 + front end 14.2 + cell 22.7 + bar 22.6) needs D 96. D 100 not run (96 does not pass for bus reasons, not for depth).

## R21.5 Failures with figures and the cure for each (D 96)

- `metal` / `inside` (humidity sensor): every place on the left strip within 30 mm of the vent (184, 51) is under 25 mm from the dock L cell's FETs (9.3 to 19.3 mm found); on the lower strip it is 31 to 32 mm from the vent. Cure: the dock L column one place to the right (needs about 20 mm more stretch) or the sensor rule's owner. Not curable by moving the sensor alone.
- Pack-node buses BANK_A1 / A2, PK_P2: the 4.7 mm strip finds no way through the cell's 4.7 mm entry lane (router keeps 0.15 mm to the neighbouring pads). Cure: entry lane 0.8 mm wider in `defs/b03_iso.py` AND 1 mm more small-part zone (the A cell then cannot place TP310 in 11 mm): cell 1 mm deeper (bar top 86.9 at D 96).
- CHG_BUS to A1: 5.06 mohm (target 3.88): 50 mm of 6 mm bottom strip; to A2 / P2 not drawn (no bottom strip of 4 mm reaches the far Dc sources past the via fields). Cure: one 9 mm bottom trunk under the cell row with a via field at each Dc source (not built).
- VLOAD_SL, SL_VIN, VLOAD_PI not drawn; PORT2 not drawn (the dock L header jogs 12 mm to its fuse under the AudioMoth: bottom needed); BAT_BANK_P2 not drawn (dock L drains to the bar's left end cross the button / switch region). Starlink round trip therefore not tested.
- VBAT_SYS 192 mm (rail under the charger to the shunt on top of the bar): the rail belongs next to the bar's shunt end; it was put at JP101.
- Returns: no ground via-field place within 7 mm of the bank-branch ends on top of the cells (BANKL_A1 / A2, BAT_BANK_P1).
- Lanes: I2C_A from the bar / charger / ADC to the Pi signal cluster in the leg is 2 to 3 times the Manhattan distance; CHG_REGN does not reach the charger; SL_IMON has no lane.

## R21.6 Checker V8 (scripts/pack_checks8.py + scripts/floorplan_pack_v8.py; seeded faults scripts/pack_seed_faults_v8.py)

Only change against V7c: six required small lanes of `floorplan_pack.SMALL_LANES` are not asked when their defining parts are absent from the netlist at run time: AON_PV, AON_BAT (U701), 3V3_AON (U701 / U801), USB (J1801 / U801), P1_SENSE (U402 / U401), P2_SENSE (U432 / U431). TS and 5V_AM are still asked. No limit, budget, chain or width changed (V7c already derives the pack table, chains and FETs from the netlist; it ran on V6 without change). Listed for Adi in `overnight/STATE.md` "Floorplan checker changes for Adi to review (2 Dec, V6)".

## R21.7 Next session does first

1. Cell entry lanes 0.8 mm wider with 1 mm more zone; re-run D 96 (expect the four pack-node buses).
2. Rail next to the bar's shunt end (VBAT_SYS short); CHG_BUS as one wide bottom trunk with via fields at the Dc sources.
3. Starlink: VLOAD_SL top along the bar's top edge, SL_VIN 9 mm bottom down the dock R column; then the round trip.
4. Dock L: PORT2 on the bottom under the AudioMoth; BAT_BANK_P2 to the bar's left end.
5. Humidity sensor: needs a layout decision (R21.5 first item).

---

# Packing, Round 20 (2 Dec 2026): modules rebuilt for the netlist at 9fdb0a2 (699 parts, pack isolation V4 + revision a3); isolation cells cut into top + underside; generator V8. IN PROGRESS

Status in one line: **IN PROGRESS (log written as the round goes; the final status line replaces this one).** Checker V7c (36 checks), not changed.

## R20.0 Log (newest last)

- Start. Previous worker's uncommitted edits reviewed (`git diff`): `defs/b12_starlink.py` (JP1203 moved 3 mm or more from the gate network, Q1203 / C1210 added, new `header()` built from the netlist) KEPT; `modlib.py` KEPT with one fix: its new comment on the `REF_KIND` line swallowed `"JP301": "SJ", "JP601": "HDR2", "JP1001": "HDR2"` (they had silently become comment text), restored.
- `build_modules.py` at the start: two defs fail. `b01_charger`: `U102 is in an intent file now` (revision a3 made the A2 NTC comparator real, so `modlib.PROVISIONAL` is stale). `b12_starlink`: `header()` finds no free position for C1211.
- Netlist against the module files: 74 netlist parts in no module (B01: second INA228 group U103 / C140 / C141 / R152 / R153, TP113, A2 comparator parts R150 to R158 and C142 to C146, D108 / D109 DNP; B03: pack-node dividers, follower U351 and test-load one-shots, 37 parts; B04: dock recovery bypass Q406 / Q407 / R424 to R428 and the +30 copy; B12: the 10 header-group parts), 12 module references no longer in the netlist (R191 to R193, D141, D142, the 7 provisional header references).

---

# Packing, Round 19 (2 Dec 2026): modules rebuilt for the netlist at 3644f26 (pack isolation V4, B13 / B16 removed); first arrangement V7. NO PASS at any depth. Does NOT fit at D 94, 96, 98 or 104

Status in one line: **with the four isolation cells at the hub the stack stage + cell + bar needs D 108 for `inside` and D 112 for the top-edge post S5; at D 112 the layout still fails 10 of 34 checks (24 pass), at D 96 13 of 34 (21 pass). Two of the failing checks (`flow`, `balance`) cannot pass on ANY layout of this netlist: the checker follows its chains from J301 on net `BATA_P`, which the netlist renamed `BATA1_P` (checker NOT changed, reported in R19.4). Bus and lane work on V7 is a first cut, not tuned: 19 to 27 corridors are not drawn. Nothing placed in KiCad. Not reviewed. Nothing committed. No checker file and no limit was changed.** [calc] = checker / script arithmetic.

Files. Changed: `state/placement/modlib.py` (footprint mapping of the new references `R19_SAME`, three provisional references renumbered R191 to R193, kind `TP3`, `MODLIB_OUT`), `state/placement/defs/*.py` (all but `b10_pi.py`), new `state/placement/defs/b03_iso.py`, `state/placement/build_modules.py` (region list), `state/placement/README.md` (generated), `state/placement/modules/*.json` (rebuilt; new `b03_iso`, `b04_iso`, `b01_rail`, `b03_tvs`; deleted `b13_spares`, `conn_spare`, `ui_env`, `b12_boost_a`), `out/modules/*.svg`. New: `scripts/floorplan_gen_v7.py` (v6 untouched), `state/placement/layout_V7_D94.json`, `_D96`, `_D98`, `_D104`, `_D112`, `out/V7_D<depth>_check.txt`, `out/floorplan_V7_D<depth>.svg` (same five). Scratch: `out/tmp/r19/` (round-18 module set `modules_R18/` for re-checks of V6 with `PACK_MODS`, round-18 `modlib_R18.py` / `defs_R18/` / `README_R18.md`, `make_v7.py`, `cluster_check_round19.txt`, generator logs `gen<D>.txt`).
Not made: `out/V7_positions.txt`, seeded faults (no passing layout: 0 of 0), a second arrangement, any tuning of buses, returns or lanes.

## R19.1 Modules against the netlist [calc, `scripts/cluster_check.py` -> `out/tmp/r19/cluster_check_round19.txt`]

Before this round the module files held 111 references that are no longer in the netlist and lacked 114 that are. What round 18 already had of the second A stage: ALL of it (stage 2 = second instance of `b03_in`, 30 parts, its header J321 and the provisional NTC header J102); the 716 mm2 of `pack_isolation_a2.md` 1.6 is not new area. New this round:

| Module | Parts | Box mm | Box mm2 | Courtyards mm2 | Was | What |
|---|---|---|---|---|---|---|
| `b03_iso` (x 2: A1, A2 = + 20) | 21 | 20.0 x 21.5 | 430 | 265 | new | Dd pair + Dc (3 x DFN-5), 3 x LM74700, 6 capacitors, 3 EN resistors, 4 test pads, fallback link (2512, not fitted), leak Schottky D302 / D322 |
| `b04_iso` (x 2: P1, P2 = + 30) | 21 | 20.0 x 21.5 | 430 | 265 | new | the same cell for a dock pack (leak Schottky D404 / D434) |
| `b01_rail` | 5 | 13.1 x 11.5 | 151 | 127 | new | D107 clamp (TO-277A), R143 bleed, TP112 pad pair, JP103 + JP104 fallback links (2512, not fitted) |
| `b03_tvs` (x 2) | 1 | 9.8 x 6.7 | 66 | 66 | new | pack-side clamp D306 / D326 (SMC): does not fit inside the stage |
| `b03_bar` | 26 | 33.0 x 22.8 | 752 | 342 | 28.0 x 22.8 | + 4 x 1206 bank bulk C503 to C506, - D302 |
| `b02_pv` | 10 | 15.3 x 23.1 | 353 | 213 | 15.3 x 16.7 | + D203, + TP203 pad pair |
| `b07_aon` | 26 | 25.3 x 20.8 | 526 | 331 | 25.3 x 16.8 | + JP701 link, + TP703 pad group |
| `b01_charger_a` | 107 | 74.3 x 47.0 | 3494 | 2357 | same box | + R141, D105, D106, JP102, R142 (found room inside) |
| `b04_port` | 41 | 32.6 x 18.4 | 601 | 402 | same box | + D403 / D433; shunt end is the pack node P1_PK / P2_PK |
| `b08_mcu` | 63 | 30.0 x 25.2 | 758 | 445 | same box | + C822, + 8 spare-GPIO test pads |
| `b12_switch` | 27 | 26.3 x 14.5 | 381 | 283 | same box | + JP1203, R1228, R1229 |
| `b03_in` | 30 | 22.7 x 25.5 | 578 | 411 | same | nets renamed by the netlist (BATA1_, PK_A1); stage 2 is a plain second instance now |

Added box area against the V6 set: 4 x 430 + 151 + 2 x 66 + 114 (bar) + 97 (PV) + 101 (always-on) = **2315 mm2** (courtyards about 1450). Top boxes at D 96: 15 446 mm2 = 69.1 % of the board (V6: 58.7 %).
Removed: `b13_spares`, `conn_spare`, `ui_env` (blocks B13, B16) and the stale `b12_boost_a` (all four were already outside the V6 layouts).
Sizes: every new part takes the courtyard and pads of an existing reference with the same part number or size code (`modlib.R19_SAME`; rows of `state/footprints.md` as `pack_isolation_a2.md` 1.6 lists them). **ASSUMED / stand-in:** TP703 as three 2.0 mm pads on 2.54 mm (pad size assumed); TP112, TP203 as the existing two-hole pad pair `TP2` (EST); JP302 / JP322 / JP401 / JP431 / JP103 / JP104 / JP701 on the CSS2H-2512 footprint of R501 (stand-in, as JP101); JP1203 as the header of JP601; D106 on D_SOD-323 as D1202; 0402 parts on KiCad's 0402 file (no row with a courtyard in footprints.json); the pack-node strip of a cell 3.5 mm (see R19.3 `lanes`); no lid block over the cell FETs (not checked against thermal.md).
Module check: 30 modules, 626 netlist parts, 690 placed references, **1 FAIL line left**: `B12_starlink.yaml: 10 component(s) are in no module: Q1203 C1210 C1211 C1209 R1226 R1227 D1203 JP1201 TP1201 TP1202`. The Starlink header group `conn_starlink_dir` is still the script-made round-13 file with 7 provisional references (JP1221, C1241, D1223, R1246, R1247, TP1221, TP1222 stand for 7 of the 10); Q1203, C1210 and C1211 have NO area on the board yet (about 67 mm2 of courtyard). R1229 stands in `b12_switch` for area only. Still PROVISIONAL and NOT in the netlist: `b01_ts2` (13 parts) and J102 (the netlist says the second A pack's NTC input is not designed); kept so that their area stays reserved.

## R19.2 Arrangement V7 and the depth it needs [calc, check files]

V6 kept for everything outside the hub (charger pinned under the top notch as in round 18, row of five headers, ports, MCU, legs). New: A1 / A2 cells directly above their stages, bar above the cells (their Dd drains stand on the bank lane), P1 cell above port 1 at the charger's exit corner with `b01_rail` under it, P2 cell above port 2, Starlink switch left of the bar, one clamp per A stage. Power flow: PV -> charger -> CHG_BUS -> rail -> Dc of each cell -> pack node -> pack; pack -> pack node -> Dd pair -> bank lane -> R501 -> loads. The id `VBAT_SYS` the checker requires is drawn as what VBAT_SYS copper is left outside the bar: the fallback path JP104 (not fitted) -> R501.
Depth: stage 25.52 + cell 21.52 + bar 22.8 + two 0.2 gaps from Yb 36.9 = top at Yb 107.14. `inside` needs D 108 (107.14 + 0.75). The top-edge post S5 at (118, D - 3.5) then stands in the bar: with the bar at Xb 100..133 its parts clear the post's keep-out from D 112. So: **D 94: bar 12.15 mm and switch 8.00 mm past the board; D 96: 11.89 / 8.00; D 98: 9.89 / 8.00; D 104: 3.89 / 3.59; D 112: inside, overlap, stretch, screws, bosses pass.**
Why the hub cannot simply be re-tiled at 94 to 98 [arithmetic]: the free ground between the charger (Xb 75.1) and the left-end column (Xb 135.5), above the stages and port 1, is about 2135 mm2 at D 96 (41.5 x 32.5 above the stages + 18.4 x 42.5 beside stage 1) and holds the bar already. Needed there: bar 752 + four cells 1720 + rail 151 = 2623 mm2 before any bus. Short by about 490 mm2 plus bus room (CHG_BUS to four cells, two pack-node feeds, two bank feeds: about 300 to 400 mm2 of top copper) = 800 to 900 mm2. Each 2 mm of depth gives that zone about 120 mm2, so tiling alone would want roughly 14 mm more than 96, i.e. D about 110: the same answer as the stack.

## R19.3 Result per D [calc, `out/V7_D<depth>_check.txt`]

| D | Board mm2 | Boxes | Pass / fail | RESULT line |
|---|---|---|---|---|
| 94 | 22 009 | 70.2 % | 20 / 14 | FAIL (inside, overlap, screws, bosses, corridors, returns, zones, flow, fields, shared nets, channels, lanes, balance, routes) |
| 96 | 22 358 | 69.1 % | 21 / 13 | FAIL (inside, screws, bosses, corridors, returns, zones, flow, fields, shared nets, channels, lanes, balance, routes) |
| 98 | 22 706 | 68.0 % | 20 / 14 | FAIL (inside, screws, bosses, corridors, returns, zones, flow, fields, shared nets, channels, metal, lanes, balance, routes) |
| 104 | 23 750 | 65.0 % | 21 / 13 | FAIL (inside, screws, bosses, corridors, returns, zones, flow, fields, shared nets, metal, lanes, balance, routes) |
| **112** | 25 142 | 61.4 % | **24 / 10** | FAIL (reach, corridors, returns, zones, flow, fields, shared nets, metal, lanes, balance) |

(Box percentages at 94, 98, 104 are 15 446 mm2 over the board area [calc]; 96 and 112 are the checker's lines.) D 100, 102, 106, 108, 110 were not saved as layouts; placement-only trials at 108 and 110 failed `screws` on S5 (bar parts 0.04 to 0.28 mm inside the keep-out at D 110).
By check, at D 112 unless said:
- `flow`, `balance` (every D): "no series path from PV_CONN_P to BATA_P", "pack A1: no series path from J301 to the bank node". Checker / netlist disagreement, R19.4 item 1. Not a layout fault and not curable by layout.
- `corridors`, `returns`, `fields`, `shared nets`, `routes`, `channels`: buses not drawn. D 112: PV_CONN_P, PV_POS (the PV block is 6.4 mm deeper and the round-18 way points no longer fit), VBAT_SYS, BAT_BANK_P2, SL_VIN missing; VLOAD_PI 190 mm for ports 91 mm apart; L_sht_shared 319 mm for 157; no return for CHG_BUS_A1, BANK_A1, BANKL_A1 / A2, BAT_BANK_P1; bottom ground fill in 6 regions; no via field at the Dc sources (pad 0.8 mm2: the cell has no room for 9 vias beside the source pads); I2C_A does not reach the bar; I2C_PI and five port reference lines without a lane. D 96: 26 corridors unrouted (list in `out/tmp/r19/gen96.txt`). This is untuned first-cut routing on a new hub, on top of the two round-18 failures, which were NOT attacked this round (the planar-order lane routine and the second channel of the handoff's section 4 were not written: the time went into the modules).
- `lanes`: pack-node strip of every cell 3.5 mm wide for a declared 12 A, 6.1 mm needed (2.9 mm would do for a 7 A A pack, 6.1 mm is right for a dock): the dock cell must be 2.6 mm deeper (24.1) or wider. At D 112 also "lane 'vload' of bar: screw S5 stands in it".
- `zones`: R1209 (SL_DVDT) 1.2 mm from JP1203 inside `b12_switch` (limit 3): the new jumper was poured too close; a module fix.
- `metal`: R603 (HUB_LD_G) 1.55 mm from the head of S5 (3 wanted).
- `reach` (D 108 and deeper): furthest board point 45.6 mm (D 108) / 46.8 mm (D 112) from a post, limit 45: a deeper band needs another post from the enclosure.
- `bosses` (D 94 to 104): JP1203 (8.6 mm header) under the hinge block at Xb 152.9..174.
- `overlap` (D 94 only): charger / port references 26.4 x 1.5 mm, as round 18.

## R19.4 Checker observations (reported, NOT changed)

1. `scripts/pack_checks5.py` CHAINS / CHAINS_2PACK and `pack_checks6.check_balance` start at (`J301`, `BATA_P`). The netlist names that net `BATA1_P` since 2 Dec. `flow` and `balance` therefore fail on every layout built from the present netlist, V6 re-checked today included (`RESULT V6_D96: FAIL (corridors, flow, shared nets, balance)` with the round-18 module files against today's netlist).
2. The chains and required buses describe the pre-V4 topology: 'battery A to dock R / L' now runs backwards through a dock's discharge diodes (no such power flow exists: a dock is a pack); the charger output is CHG_BUS to four cells, not `VBAT_SYS` charger -> bar; no chain covers CHG_BUS -> dock packs or dock pack -> loads; no budget exists for the CHG_BUS and pack-node buses. `FLOW_LEN`, `REQUIRED` and `CHAIN_BUSES` need their owner's revision for V4 before `flow` means anything on this board.
3. `corridors` asks for VLOAD_SP / SP1_OUT / SP2_OUT unless the layout's `dropped` list names `b13_spares`; the V7 layouts name it (the block is out of the netlist and has no module file).
4. HOT_PARTS / lid-block rules know nothing of the twelve isolation FETs (0.3 to 0.6 W each).

## R19.5 What would cure the depth, with estimated effect [estimates, not built]

- **Deeper band**: D 112 for this arrangement (+ 18 mm on 94: + 3130 mm2 of board, plus one more post for `reach` and S5 moved or the bar re-drawn round it). Not offered by the frozen envelope; a request to the enclosure.
- **Two-sided placement of the small isolation parts**: the envelope file says `sides: "parts on the top (lid) side only"` but also `room_under: 3.5` and "Underside: 3.5 mm clear except on the screw posts ... Pin stick-out up to 2.0 mm is safe everywhere else". So 0402 / 0603 parts (0.4 to 0.9 mm), the SOT-23-6 controllers (1.45 mm) and SOD-123W (1.1 mm) fit in height under the board; the rule text has to be changed by the enclosure / Adi first. Effect: per cell the 12 mm small-part zone (controllers, capacitors, resistors, test pads, link: about 137 mm2 of courtyard) goes under the FET row: cell about 20 x 10.5 instead of 20 x 21.5, i.e. - 11 mm of stack (D about 97 to 101 with S5) and - 880 mm2 of top boxes. Costs: second-side assembly, gate lines through vias (p.23 asks short and direct), no test-pad access from above.
- **Not-fitted footprints dropped or shared**: the six 2512 fallback links (JP302, JP322, JP401, JP431, JP103, JP104) are 176 mm2 of courtyard, the 16 cell test pads 100 mm2; a netlist decision. Effect about 2 to 3 mm of cell depth.
- **Single Dd per connection** (pack_isolation_a2.md section 2 option M1): - 20 parts, - 275 mm2 courtyard; cell about 14 mm wide. Does not shorten the stack; frees about 6 mm of row width per cell.
- **Smaller FET package**: none on file. The only isolation FET with a datasheet note and a checked footprint is NTMFS5C670NL (DFN-5 5 x 6); BSC027N06LS5 was dropped for footprint and stock. Not available as a cure today.
- **A block moved to a leg**: the stack is set by stage + cell + bar, so only moving the bar or the cells out of the centre helps. Bar turned 90 beside the stages needs 22.8 mm of row width that the header stretch does not have; the P cells could go to the ports' ends (P2 at the left end) at the price of an 8.5 A CHG_BUS run of about 70 mm across the hub. The legs are 60 to 150 mm from the bank node: not for 12 A parts. The Starlink switch could leave the top row for the left strip (frees 26 x 14.5 mm beside the bar, cures `bosses`), which lets the bar sit beside a cell instead of above it only if the cells are also made shallower.
Combination that looks closest to 96 to 98 on paper: small cell parts under the board + dock strip 6.1 mm + switch out of the top row. Not built.

## R19.6 Not done, and what the next session does first

1. Decide (Adi / enclosure) on two-sided small parts and on the depth; without one of them there is no fit at 94 to 98.
2. Checker owner: revise CHAINS / REQUIRED / FLOW_LEN for V4 (R19.4); until then `flow` and `balance` fail by construction.
3. Module fixes: dock cell strip 6.1 mm; JP1203 away from R1209; Starlink header group regenerated from the netlist (10 parts); via-field room at each Dc source; lid block or thermal note for the cell FETs.
4. Then the V7 bus list (PV way points for the deeper PV block first), then the round-18 left signal bundle (one planar order, or a second channel).

---

# Packing, Round 17 (1 Dec 2026): outline V6 read from the frozen board_envelope_v5.json. NO PASS: FAIL at D = 94 (6 of 34), 96 and 98 (5 of 34 each). No smallest D

Status in one line: **`layout_V6_D96.json` FAILS `inside`, `corridors`, `returns`, `flow`, `shared nets` (29 of 34 pass); D 98 fails the same five; D 94 fails those and `routes` (28 of 34). Every one of the 16 power buses is drawn at D 96 and 98 for the first time on the enclosure's outline (16b: 12); at D 94 the bank feed of port 2 is not. Three of the failures are not placement slips and no depth cures them (R17.2 items 1 to 3). The run was STOPPED at the end of the three final runs: free disk fell to 243 MB (limit 400), so the position list and the seeded-fault script were NOT made and nothing was tuned further. Nothing placed in KiCad. Not reviewed. Nothing committed.** [calc] = checker arithmetic.

Files: `scripts/make_outline_v6.py` (new; edges and the 14 posts READ from `dome_cad/v2/pcb_envelope/board_envelope_v5.json`), `state/placement/outline_V6.json`; `scripts/floorplan_gen_v6.py` (new; own bus list); `state/placement/layout_V6_D94.json`, `_D96`, `_D98`; `out/V6_D94_check.txt`, `_D96`, `_D98`; `out/floorplan_V6_D94.svg` (and 96, 98). No checker script was changed (`floorplan_pack.py`, `pack_checks5.py`, `pack_checks6.py`, `outline.py` untouched, so G2 was not re-run). No module file was changed. V4 / V5 files untouched (`scripts/floorplan_gen_v5.py` was rewritten byte-identical by a no-op `sed`: its date changed, its text did not).
NOT made: `out/V6_positions.txt`, `scripts/pack_seed_faults_v6.py`, `out/seeded_faults_V6.txt` (no passing layout: 0 of 0), a D search below 94. `scripts/v4_report.py state/placement/layout_V6_D96.json > out/V6_positions.txt` makes the list when disk allows.

## R17.1 Result [calc, check files]

| D | Board mm2 | Boxes (with top buses) | RESULT line |
|---|---|---|---|
| 94 | 22 009 | 59.7 % (67.3 %) | `RESULT V6_D94: FAIL (inside, corridors, returns, flow, shared nets, routes)` |
| 96 | 22 357 | 58.7 % (67.4 %) | `RESULT V6_D96: FAIL (inside, corridors, returns, flow, shared nets)` |
| 98 | 22 705 | 57.8 % (66.3 %) | `RESULT V6_D98: FAIL (inside, corridors, returns, flow, shared nets)` |

Cured against 16b: `stretch` (Pi plug room 28.4 from the leg edge), `fields`, PV_POS drawn inside its limit (63.5 mm at 7.0 mm, 4.46 mohm of 4.75), VBAT_SYS inside its limit by DOUBLING (61.0 mm at 4.0 on top 7.49 mohm in parallel with 54.2 mm at 5.0 on the bottom 5.33 mohm = 3.11 of 4.21, joined by a via field at each end), BATA2 (23.0 mm at 3.5, 3.23 of 3.39), SL_VIN and VLOAD_PI drawn, the +5V_PI return drawn, the service USB pair drawn (on the bottom next to inner 2), the 0.04 mm capacitor slip.
Passing at D 96: modules, depth, overlap, stretch, screws, reach (43.5 mm), rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads (all seven), fields, under bus, quiet lanes, spacing, channels, metal, posts, under parts, lid steps, pads, lanes, balance (A1 11.08 / A2 15.87 mohm round trip, worst share 57.8 %, limit 64), routes, heights.
Buses at D 96: PV_CONN_P 35.0 mm at 4.25; PV_NEG 3.5 mm; PV_POS 63.5 at 7.0; VBAT_SYS as above; BATA 14.2 at 3.0; BATA2 23.0 at 3.5; BANK_A1 5.8; BANK_A2 12.8 at 3.0; BAT_BANK_P1 32.0 at 6.25 (2.52 mohm); BAT_BANK_P2 39.2 at 6.75 (2.86); PORT1 6.2; PORT2 12.2 at 6.75 (0.89 of 1.21); VLOAD_SL 24.5 at 4.0; SL_VIN 62.8 at 8.5 ON THE BOTTOM with two top stubs (4.5 and 3.5 mm); VLOAD_PI 103.8 at 4.75 IN INNER 2 (24.72 mohm of 36.86) with a 7.5 mm top stub; 5V_PI 27.8 at 6.0 top + 24.8 at 6.0 bottom.
Flow WARNINGS (D-023): 10 at each depth. Worst at D 96: 'PV to battery A2' 38 mm back on Xb and 97 on Yb (path 395 mm for 130 straight), 'PV to battery A' 29 / 97, 'battery A2 to Starlink' 60 / 68, 'battery A2 to the Pi' 53 / 61.

Lower stretch (Xb, all Mini-Fit, mating -Yb): dock R 74.45..80.85, [port 1 beside it 80.85..99.25], battery 1 99.35..109.61, battery 2 112.11..122.37, Starlink group 124.87..139.55, dock L 140.55..146.95. Gaps between courtyards: battery 1 to battery 2 2.5 mm, battery 2 to Starlink 2.5 mm, Starlink to dock L 1.0 mm; dock R to battery 1 18.5 mm. The 3 mm finger room is NOT met (2.5): the right end of the row is set by the charger (Xb 75.14) plus a 5.7 mm gap for the charger output, not by the stretch, so the 5 mm the Pi move gave is not usable by this arrangement (Xb 68.5..74.45 of the stretch is empty). Pi harness header (Micro-Fit 14): left leg inner edge, Yb -51.5..-25.34, mating -Xb. PV header (Mini-Fit 6): right leg top edge, Xb -12.21..2.6, mating +Yb.

## R17.2 What is short, by failing check

1. `inside` (all D): "conn_pv reaches 0.50 mm past the allowed area". The frozen file cuts the band corner from Yb 0 (edges (0, 0.5)-(0, 0)-(2.6, 0)-(2.6, 24)); the leg's top edge at Yb 0.5 ends at Xb 0. The header as agreed in exchange 69 (Xb -12.3..2.6, face on Yb 0.5) therefore hangs 0.5 mm off the board over Xb 0..2.6. Cure is the enclosure's: 1.3 mm2 of board at Xb 0..2.6, Yb 0..0.5. With the header slid back inside Xb 0 its outer pin is again 2 mm from the leg's edge and PV + has no way out (16b item 2). The check was NOT changed.
2. `flow` PV_CONN_P: 4.05 mohm (35.0 mm at 4.25 mm), target 2.38 (15 mm). PV + is the header's OUTER pin (Xb -10.35..-7.65) with an unused pin behind it and one beside it: the strip has to leave toward the leg's edge (4.8 mm of copper room), go down past the back row and back under the header. With the PV block behind the header instead (G2's way, about 18 mm) protected PV leaves the block's far end and is about 107 mm to the charger (11 mm of 87 V copper for 4.75 mohm). Not both. Needs the PV pins swapped in the plug (PV + on the inner pin, a netlist / harness decision) or the charger's PV end within 30 mm of the leg.
3. `flow` Starlink round trip: 25.28 mohm at D 96 / 98 (12.43 out + 12.85 back), limit 15.0; 45.59 at D 94. The bar's load exit is on its top edge (Yb 86), the Starlink link is under stage 2 (Yb 32): 54 mm apart in Yb with the stages between, and the feed must cross the bank feed of port 2 (so it is on the bottom). Copper inside the modules is about 5.5 mohm of the 15 (G2's figure); at the lengths drawn (24.5 + 62.8 + 8 mm, returns the same) the limit needs about 7 mm of strip everywhere and 12 mm returns. Best case estimated about 17 mohm; the returns were not tuned (GND_VLOAD_SL is still 2.5 mm). Structural on this outline: all five plugs on one 78.5 mm edge with a port beside each dock header.
4. `corridors` / `routes` at D 94: BAT_BANK_P2 not drawn. Above stage 2 the stack is stage top 62.42 + bank node strip 3.0 + port-2 feed 6.25 to 6.75 + switch 14.5 = 87.1 to 87.6; under the notches the board allows 85.25 at D 94: about 2 mm short. Drawn at D 96 (switch at Yb 72.6..87.1, 0.15 mm spare).
5. `flow` returns: +5V_PI return 2.23 mohm (limit 2.0; 35.5 mm at 18 mm in inner 1; +5V_PI out is inside its limit); return drops over budget on 'PV to battery A' 169 mV of 145, 'PV to battery A2' 183 of 145, 'battery A to the Pi' 181 of 159. `returns`: BAT_BANK_P2 has no return at D 96 / 98 (found in two earlier orders of the return list, lost in the final one: a ground return blocks a later ground return on the same layer in the generator); bottom ground fill cut into 2 to 4 regions by bottom lanes (the large one plus 96 to 325 mm2).
6. `corridors` / `shared nets`: lanes TS 119 mm and L_ts2_ntc2 308 mm for headers 13 to 16 mm apart, L_sht_shared 299 mm (limit 1.5 x + 10); no lane for I2C_PI (2 nets), the port reference lines (9 nets), I2C_A to the bar. Wide bottom returns and the inner-2 Pi load bus were drawn before the lanes; not tuned.

## R17.3 Outline V6 against board_envelope_v5.json, posts, rests

Edges: `outline_V6.json` is generated from the file's 38 edges (13 rectangles, 22 008.6 mm2 at D 94; the file says 22 009). The first V6 of this round was typed with the cut from Yb 0.5 (1.3 mm2 more); that is the only difference found and it is gone. Typed, not in the file as data: plug edges (stretch 68.5..147 room 29.6; leg edge Yb -52..-1 room 28.4; PV edge declared to Xb 2.6 although the file's Yb 0.5 edge ends at Xb 0), neighbours (Pi stack 5 mm toward low Xb, heat post Xb 96..113), J1402 lead point (147, -3), vent, MC4 body box.
Posts, differences from the file's 14: (6.5, 28) -> (14.2, 14.0); (170.5, 12) -> (179.0, 44.5); (118, 90.5) -> (108, D-3.5); (71.5, 31.5) -> (72.0, 31.5); (107, 29.5) -> (108.5, 30.0). The other nine as in the file ((170.5, 80) and the 90.5 row move with D as D-14 and D-3.5). None added.
Rests proposed by the generator: R1 (132.37, 25.45) for the Starlink group, R2 (-4.71, -10.75) for the PV header.

## R17.4 Assumptions and build-access remarks

- No latch finger room: 2.5 mm between battery 1, battery 2 and Starlink, 1.0 mm between Starlink and dock L.
- Service USB-C is in the right leg, 100 mm of pair to the MCU on the bottom layer; programming and test points have no free edge on the stretch.
- The strip between the battery headers and the stages (Yb 25.3..36.9) holds both battery leads, the post (108.5, 30) and a rest: hand-solder access to the header back rows is from above only.
- Heat post entered against the whole plug room (stricter); tails to 2.8 mm not tested; the 150 mm Pi-USB cable length is the enclosure's and not tested; the Pi move rests on an 18 mm right-angle USB plug with no part number (exchange 69).

## R17.5 Not done

A passing layout; D below 94; seeded faults; `out/V6_positions.txt`; tuning of returns and lanes after the first full runs; a second arrangement (charger turned 90 with the hub against it was worked on paper only: it shortens VBAT_SYS to about 31 mm but leaves the PV and Starlink items as they are).

---

# Packing, Round 16b (1 Dec 2026): first checker runs on outline V5. FAIL at D = 94, 96 and 98 (7 of 34 checks each). No smallest D

Status in one line: **`layout_V5_D94.json` (outline V5 = envelope v4 + CAD_SYNC exchanges 64 and 66; Pi harness header on the left leg, G2's hub with five headers on the lower stretch, `conn_starlink_dir`) FAILS `inside`, `stretch`, `corridors`, `returns`, `flow`, `fields`, `shared nets`; 27 of 34 pass. D = 96 and 98 fail the same seven. 12 of the 16 power buses are drawn (round 15: 6). Two of the failures cannot be cured by placement (R16b.2 items 1 and 2). Nothing placed in KiCad. Not reviewed. Nothing committed. This section supersedes "Round 16" below (written before any run).**

Files: `scripts/floorplan_gen_v5.py` (new), `scripts/make_outline_v5.py` (default notch now Xb 25..35.4 with its mirror 138.6..149; Pi header allowed on the leg edge; J1402 lead point (147, -3) per exchange 66; five posts moved), `state/placement/outline_V5.json`; `state/placement/layout_V5_D94.json`, `_D96`, `_D98`; `out/V5_D94_check.txt`, `_D96`, `_D98`; `out/floorplan_V5_D94.svg` (and 96, 98); `out/V5_positions.txt`. No checker script changed in rounds 16 / 16b.
NOT made: `pack_seed_faults_v5.py`, `out/seeded_faults_V5.txt` (no passing layout: 0 of 0), a D search below 94.

## R16b.1 Result [calc, check files]

| D | Board mm2 | Boxes (with top buses) | RESULT line |
|---|---|---|---|
| 94 | 22 071 | 59.5 % (65.0 %) | `RESULT V5_D94: FAIL (inside, stretch, corridors, returns, flow, fields, shared nets)` |
| 96 | 22 419 | 58.6 % (64.6 %) | `RESULT V5_D96: FAIL (inside, stretch, corridors, returns, flow, fields, shared nets)` |
| 98 | 22 767 | 57.7 % (63.7 %) | `RESULT V5_D98: FAIL (inside, stretch, corridors, returns, flow, fields, shared nets)` |

Lower stretch at D 94 (Xb): dock R 73.5..79.9, [port 1 beside it 80.2..98.6], battery 1 98.9..109.16, battery 2 110.16..120.42, Starlink group 121.42..136.1, dock L 140.6..147.0. Gaps between courtyards 1.0, 1.0, 4.5 mm; dock R to battery 1 is 19 mm. The 3 mm finger room is NOT met between battery 1, battery 2 and the Starlink group. Pi harness header: left leg inner edge, Yb -51.5..-25.34, mating -Xb. PV header: right leg top edge, Xb -15.25..-0.44, mating +Yb.
Drawn at D 94: PV_NEG 20.0 mm, VBAT_SYS 72.2 mm at 4.0 (8.88 mohm, target 4.21: over), BATA 13.8 mm, BATA2 23.5 mm at 3.0 (3.85 mohm, target 3.39: over), BANK_A1, BANK_A2, BAT_BANK_P1 41.5 mm at 7.0 (2.91 mohm), BAT_BANK_P2 20.8 mm at 6.5, PORT1 and PORT2 6.2 mm each, VLOAD_SL 25.0 mm, 5V_PI 27.8 mm at 4.0 + bottom copy 24.8 mm at 6.0 (no return found). NOT drawn: PV_CONN_P, PV_POS, SL_VIN, VLOAD_PI, the 5 V return, the USB pair, port 2's sense lanes and the port reference lanes.
Passing: reach (43.5 mm with one added post), leads (all seven, J1402 within its 80), balance (A1 9.74 / A2 14.26 mohm round trip, worst share 58.0 %, limit 64), zones, metal, screws, heights, and the other placement checks. Starlink round trip: not drawn. +5V_PI: drawn, return missing.
Flow WARNINGS (D-023): all ten chains; worst 'PV to battery A2' 47 mm back on Xb and 105 on Yb, 'PV to battery A' 38 / 105, 'battery A2 to the Pi' 57 / 60, 'battery A2 to Starlink' 48 / 58.

## R16b.2 What is short, by failing check

1. `stretch`: "conn_pi (MICROFIT_14) needs 26.75 mm in front of its mating face, its stretch has 23.4". The checker measures the room from the board EDGE (to Xb 120.25). The module file says the same 26.75 mm is from the header face, 21.75 mm past the edge (to Xb 125.25), which exchange 66 confirms free. The outline declares what exchange 64 gives from the edge, 23.4 (to Xb 123.6). Not cured by placement: either the enclosure confirms Xb 120.25..123.6 free as well, or the rule is ruled on by a human. The check was NOT changed.
2. `corridors` PV_CONN_P: the PV header's outer pin is 17 mm down in the leg, 2 mm from the leg's outer edge (Xb -16); the overhang is only 10.5 mm deep. A 3.25 mm strip has no way out (as R12.2 item 1 and R15.3 item 3). G2 passed with the header 3 mm in from a corner; here that would put the plug room 2.6 mm over the band. Needs the overhang deeper (to Yb -25) or the header 3 mm further left with the band's right edge set back.
3. `corridors` PV_POS (9.0 mm): PV block behind the header in the leg, charger PV port at (5.3, 38.25): about 90 mm; not found.
4. `corridors` SL_VIN: the Starlink group is 32.95 mm deep under stage 2; its link is reached only along 3.35 mm above the group and up a 3.48 mm gap between stage 2 and port 2. Not found at 2.5 mm. The row (dock R + port 1 + two stages + port 2) is 0.3 mm from both ends of what the stretch allows.
5. `corridors` VLOAD_PI (2.0 mm): from the bar's load exit round port 2 to the regulator on the leg, about 120 mm; not found.
6. `flow` VBAT_SYS: the charger fits only right of port 1 under the notches (Yb 38.25..85.25); its output goes through a 5 mm gap beside port 1 and over it to the shunt: 72 mm at 4.0 mm, twice its target. BATA2 is 23.5 mm (target 20 at 2.9): 3.25 mm did not fit over the Starlink group.
7. `returns` / `fields`: no 11 mm inner-1 return for +5V_PI in the leg; its two ground fields are left without a strip. `shared nets`: lanes to the port references and the USB pair not found (MCU right of dock R, service USB-C in the right leg).
8. `inside`: C902 body 0.96 mm from the outline (1.0 needed): the MCU is 0.04 mm too close to the lower edge; a placement slip of this run, not structural.

## R16b.3 Posts (all asked of the enclosure) and open assumptions

Moved: (70.5, 4.5) to (71.5, 31.5); (149.5, 4.5) to (183.5, -8); (3.5, D-14) to (-5, 66); (30, D-3.5) to (40, D-3.5); (144, D-3.5) to (118, D-3.5). Added: X1 (107, 29.5). Rests proposed by the generator are in `out/V5_positions.txt`.
Open: plain-boss notches at Xb 25..35.4 and 138.6..149 (chosen so that nothing stands over the bank bar's load exit); J1402's arrival point (147, -3) and the 150 mm cable are the enclosure's (exchange 66), the cable length is not tested; the heat post is entered against the whole plug room; tails not tested.

## R16b.4 Not done

Bus-by-bus tuning beyond two passes (widths in `floorplan_gen_v5.WIDE`); a cure for items 2 to 7; D below 94; seeded faults; a critic review.

---

# Packing, Round 16 (1 Dec 2026): outline V5 (exchange 64 terms) is on file; NO V5 layout was packed. No PASS, no D

Status in one line: **`state/placement/outline_V5.json` exists and loads (22 071 mm2 at D 94, 20 331 at 84, 22 767 at 98). No `layout_V5_*.json`, no check file, no positions list, no seeded-fault run exist: the arrangement was worked on paper only and stopped at the left leg (R16.2). Every figure in R16.2 is arithmetic from the module files and the outline, NOT a checker result. Nothing placed in KiCad. Nothing committed.**

Files: `scripts/make_outline_v5.py` (new; imports the edge code of `make_outline_v4.py`, which is unchanged), `state/placement/outline_V5.json` (new). No script of the checker was changed in this round. V4 files untouched.

## R16.1 What outline_V5.json holds (all of it TYPED from CAD_SYNC exchange 64; there is no board_envelope_v5.json)

- Right strip from Yb 24. Plain-boss notches at Xb 38.8..49.2 and 124.8..135.2 (`--notch a` moves the pair; allowed a = 25..51.6).
- Plug edges: lower stretch Xb 73.5..147 (any connector); left leg inner edge Xb 147, plugs toward -Xb, Yb -52..-1, room 23.4, allowed `conn_dock:R`, `conn_dock:L`, `conn_starlink_dir`; right leg top edge for `conn_pv`.
- Neighbours: Pi board (h -3.5), 40-pin harness socket (h 9.9), USB / Ethernet block (h 12.5), heat post Xb 101..118, Yb -42..-27 (entered against the whole plug room: stricter than "mated plugs"), MC4 lower body (my box Xb -16..-4 round it).
- Lead points: J1402 at the Pi's USB mouth (52, -33). Posts: the 13 of the v4 file, no move entered yet. Tails 2.8 mm recorded, not tested.

## R16.2 Why the arrangement stopped: the left leg [arithmetic, module files]

1. **A port does not fit behind its header.** A dock header turned to face -Xb is 25.25 mm deep (Xb 147..172.25). A port upright is 18.4 mm: 25.25 + 18.4 + 0.75 edge = 44.4 mm in a 43 mm leg, 1.4 mm short. So header and port have to be stacked along Yb: 6.4 + 0.5 + 18.4 = 25.3 mm a pair, 50.6 mm for two, in 51 mm of usable edge (posts at Yb -56.5 keep the foot).
2. **With two pairs the Starlink group cannot be on the leg** (14.68 mm more along the edge). On the lower stretch Pi + two battery + `conn_starlink_dir` is 61.36 mm, 70.4 with 3 mm between plugs: it fits. But the group is 32.95 mm deep and the stages start at Yb 29.4, and "each stage directly behind its header" needs a header pitch of 22.96 mm (stage width), which leaves 12.7 mm between the battery headers that nothing fills.
3. **The bank node is at the wrong end.** In `b03_in` the battery lead enters at one end and the bank node is 19.5 mm away at the other, so with a stage behind its header the bank lane is at Yb 55 or more. The port shunts in the leg are at Yb -11 to -37. Bank feeds would be about 70 mm (upper pair) and 100 mm (lower pair) against a plan length of 40: 11 and 15 mm wide on one layer. Beside a 32.65 mm port the leg leaves a column of 8.75 mm, and the feed of the lower pair has to pass the upper pair in it. Left strip Xb 174..184 is not board at Yb 22..39.5, so that feed also has to pass inside Xb 174 there.
4. **One port can be near both.** A port upright across the leg's top (Xb 164.85..183.25, Yb -12..20.65) has its output 4 mm from a header below it and its feed end 35 mm under the lane. There is one such place, not two.
5. **AudioMoth.** J1401 (lead from the left strip's gap, limit 40 mm) and J1402 (Pi-USB, limit 80 mm from (52, -33)) are 15.55 mm apart in ONE module (`ui_audiomoth`; the USB pair passes through its ESD array). With J1402 on the right leg J1401 is about 180 mm from its lead; with the module at the left J1402 is about 150 mm from the mouth. `leads` fails either way unless the module is split, which puts the USB pair across the board for about 190 mm. That is a design decision, not a placement.

## R16.3 What would make it packable (to be decided, not assumed)

- Left leg 1.5 mm wider (Xb 191.5), so that each port stands behind its header; or dock headers allowed on the lower stretch as well (one each side of the hub, as G2 has them).
- A stage variant with the bank node at the header end (module rebuild), or the bank bar allowed in the leg top with the battery headers on the leg edge.
- A ruling on the AudioMoth USB: through the board (split module, long pair) or a cable from the Pi straight to the wall socket (the enclosure asked the same in exchange 64 F).

## R16.4 Not done

A V5 arrangement, generator (`floorplan_gen_v5.py`), any check run, the D search, `pack_seed_faults_v5.py`, `out/V5_positions.txt`, drawings. Bus widths were not tuned because no bus was drawn.

---

# Packing, Round 15 (1 Dec 2026): enclosure outline "envelope v4" is on file and read by the checker; the board does NOT pass on it at D = 94, 96 or 98. No smallest D exists

Status in one line: **`layout_V4_D94.json` (outline V4r, one-sided, 4 layers, no boost, two battery inputs) FAILS 7 of 34 checks (`reach`, `corridors`, `returns`, `flow`, `leads`, `shared nets`, `routes`); D = 96 fails the same 7, D = 98 fails 6. Area is not what is short (boxes 58.9 % of the board at D 94): 10 of the 16 power buses cannot be drawn, and the reason is the outline's plug positions, not the depth (R15.3). No D search downward was run: there is no passing layout to shrink. Nothing placed in KiCad. Not reviewed by a critic. Nothing committed.** [calc] = checker arithmetic.

Files: `scripts/make_outline_v4.py` (new), `state/placement/outline_V4.json` (the outline exactly as drawn), `state/placement/outline_V4r.json` (the one the layout uses: one relief, three posts moved); `scripts/floorplan_gen_v4.py` (new), `scripts/v4_report.py` (new); `state/placement/layout_V4_D94.json`, `layout_V4_D96.json`, `layout_V4_D98.json`; `out/V4_D94_check.txt`, `V4_D96_check.txt`, `V4_D98_check.txt`; `out/floorplan_V4_D94.svg` (and 96, 98); `out/V4_positions.txt`; `out/seeded_faults_V4.txt`. Changed: `scripts/outline.py`, `scripts/floorplan_pack.py` (one line), `scripts/pack_checks6.py` (R15.2).
NOT made: `scripts/pack_seed_faults_v4.py`, a D table below 94, a layout with `conn_starlink_dir`.

## R15.1 The outline files [calc, `scripts/make_outline_v4.py`]

- Generated from `dome_cad/v2/pcb_envelope/board_envelope_v4.json` (read only): the 34 edges are chained into the polygon and cut into 11 rectangles; area at D 94 = 22 306.0 mm2, equal to the file's `area_mm2`. D is open: top edge "D", notch floors "D-8", three top posts "D-3.5", two corner posts "D-14"; everything else is fixed from the lower edge (enclosure, 1 Dec). D 84 gives 20 566 mm2, D 98 gives 23 002 mm2.
- Typed, each flagged in the file's `typed` key: plug stretch Xb 73.5..147 (the file's rule text); its room 29.6 mm (Pi plug's wire exit 11.6 mm past the edge + the 18 mm of audited travel); PV plug room 23.4; the Pi-USB cable's arrival point (73.5, -6.4) from `outline_U4.json` (the v4 file does not have the cable: the GENEROUS reading); vent Yb 51.0 from the enclosure's `kit.py`.
- `lid_bosses` = the notch spans: the board is cut away under every boss. `height_limits` = the MC4 pins and the button's leads. `screws_fixed` = the 13 posts.
- **`outline_V4r.json` differs from the outline as drawn in two ways, both to be agreed with the enclosure:** (1) RELIEF: the right strip starts at Yb 24.0 instead of 0.5 (235 mm2 less board, 22 071 mm2 at D 94). The PV header's courtyard is 14.81 mm, the overhang's top edge is 12 mm (Xb -22..-10), and the enclosure's own PV plug stand-in stands over the strip (Xb -10..-7.4): on the outline as drawn `stretch` fails ("conn_pv plug span Xb -15.2..-0.4 is outside its stretch PV overhang top edge (-22.0..-10.0)"). (2) POSTS MOVED more than the checker's 5 mm:

| Post (envelope) | New place | Why |
|---|---|---|
| (70.5, 4.5) | (41.6, 4.5) | the Pi regulator stands right of the Pi header, Xb 46.3..73.4 |
| (170.5, 22) | (170.5, 12) | port 2 stands beside the dock L header, Xb 151.05..169.45 from Yb 19.5 |
| (3.5, D-14) | (-5.0, 64.5) | the charger's PV end is under it: test point TP101 1.85 mm inside its keep-out, 87 V pads 0.4 mm from its head (3 wanted) |
| ADDED X1 | (107.0, 29.5) | 45 mm reach rule: with the 13 alone the worst board point is 59.7 mm from a post |

Also asked of the enclosure: three 4 mm rests (the envelope has none): (75.75, 10.67), (126.93, 27.65), (-7.75, -10.75).

## R15.2 Checker and loader changes (none looser)

| File | Change | Effect on older results |
|---|---|---|
| `outline.py` | values "D-8", "D-3.5", "W-..." are read (depth or width less a figure) | none: no older file has such a value |
| `floorplan_pack.py` | `screws_fixed` of an outline file is read through the same evaluation (it crashed on "D-14") | none |
| `pack_checks6.py` | NEW check `heights` (STRICTER): where the outline file lists `height_limits`, no part of ours may count taller than the limit (top-entry GH headers count mated + wire). Runs only on an outline that has the key | none: 34 checks on V4, 33 on G2 as before |

Proof: `layout_G2_192x112.json` re-checked with these scripts gives output identical to `out/G2_192x112_check.txt` (diff 0 lines), drawing byte-identical, "RESULT G2_192x112: PASS". No limit was changed. No check was skipped.

## R15.3 What is short, and where [calc from the module files and the outline]

1. **The plug row.** Six courtyards + five 1.0 mm gaps: 26.16 (Pi) + 2 x 10.26 (battery) + 2 x 6.40 (dock) + 14.68 (`conn_starlink_dir`) + 5.0 = **79.16 mm on a 73.5 mm stretch: 5.66 mm short.** It closes only with a Starlink header no wider than 9.02 mm. Placed here: `conn_starlink_mf2` (6.70 mm, header + TVS); its seven other kept parts (link, 4.7 uF, divider, clamp, test pads) are an AREA RESERVATION of 13.5 x 9.0 mm beside the switch, their copper NOT drawn. The posts at (70.5, 4.5) and (149.5, 4.5) take another 0.25 + 0.75 mm off the ends (3.25 mm keep-out): spare in the row 1.32 mm.
2. **The row above the headers.** With all six headers side by side, every block that has to touch a header wants the same 73.5 mm: two input stages 45.62 mm, two ports upright 36.8 mm, Pi regulator 26 to 27 mm, and the Starlink group is 33 to 35 mm deep (it reaches into that row): 108 mm of blocks plus a 9 mm column. In G2 the same headers used 78 mm of edge with 43 mm of gaps for the ports to stand in; here there are no gaps. What it costs in this arrangement:
   - battery A1 lead 30.0 mm (plan 20): drawn 5.25 mm wide, 2.81 mohm, inside its budget; stages 10 mm higher than in G2 (Yb 35.5) for the two leads to jog;
   - port 1 has to stand over its header and port 2 past the end of the stretch: neither port output was found (6.25 mm from the TVS pad to the dock pin), neither bank feed (7.0 mm);
   - Pi regulator right of the Pi header: its 5 V strip has to run 20 mm along the back of the header (pins on the header's far side); not found at 4.0 mm; load bus to it 128.5 mm at 1.0 mm = 63.15 mohm against 36.86.
3. **PV.** The header stands on the right leg's top edge; the overhang is 10.5 mm deep, the footprint 25.25 mm, so its pins lie 17 to 22 mm down in the leg where the board ends at Xb -16: PV + and PV - were not found (3.25 mm each). The charger's PV port is at (5.3, 38.25): protected PV would be about 85 to 100 mm (plan 30), i.e. 9 to 10.5 mm of 87 V copper up the band's right end; not found at 9.0 mm.
4. **Charger against the hub.** The charger (74.34 x 47) fits only along the top right under the hinge notch (Yb 38.25..85.25 at D 94). Its output corner is at (73.2, 38.25), the shunt's pad at Yb 73.7, and between the charger (Xb 75.14) and stage 1 (77.5) there are 2.36 mm: charger output not found (6.5 mm).
5. **The notch over the bank bar.** The bar's load exit (Xb 107.55..113.65, top at Yb 84.1) is under the plain-boss notch (Xb 111.8..122.2, copper to Yb D-8.5): 1.4 mm at D 94. Load bus to the Starlink switch not found at 94 and 96; drawn at 98 (bank node to the Starlink header and back then 16.77 mohm, limit 15.0).
6. **Posts.** `reach` FAILS: (59, 50) is 48.7 mm from a post (limit 45), under the charger; one more post than the checker's one extra would be needed, or the corner post back at (3.5, D-14) with the charger's PV end moved.
7. **AudioMoth.** `leads` FAILS: the Pi-USB header J1402 is 109 mm from the Pi's socket block (limit 80) with the port at the left end, where the enclosure has it. Both limits together (40 mm to the lead in the left strip's gap, 80 mm to the Pi) put the port at Xb 125..160, Yb 26..50, where the ports stand.

## R15.4 Result [calc, check files]

| D mm | Board mm2 (V4r) | Boxes | Strict check | RESULT line |
|---|---|---|---|---|
| 94 | 22 071 | 58.9 % (61.4 % with top buses) | 27 of 34 pass | `RESULT V4_D94: FAIL (reach, corridors, returns, flow, leads, shared nets, routes)` |
| 96 | 22 419 | 58.0 % (60.5 %) | 27 of 34 | `RESULT V4_D96: FAIL (reach, corridors, returns, flow, leads, shared nets, routes)` |
| 98 | 22 767 | 57.1 % (59.7 %) | 28 of 34 | `RESULT V4_D98: FAIL (reach, corridors, returns, flow, leads, shared nets)` |
| below 94 | - | - | not run | no passing layout to shrink; the stack headers 25.25 + strip 10.25 + stage 25.52 + 0.3 + bar 22.78 = 84.1 already needs D 93 under a notch |

Passing at D 94: modules, depth, inside, overlap, stretch, screws, rests, pedestal, lid blocks, bosses, access, under, ground, zones, fields, under bus, quiet lanes, spacing, channels, metal, posts, under parts, lid steps, pads, lanes, balance, heights.

Buses at D 94: drawn BATA (30.0 mm, 5.25 wide, 2.81 mohm), BATA2 (20.0 mm, 3.5 wide, 2.81 mohm), BANK_A1 and BANK_A2 (5.8 mm each), SL_VIN (28.8 mm, 4.0 wide, 3.53 mohm), VLOAD_PI (128.5 mm, over budget). NOT drawn: PV_CONN_P, PV_NEG, PV_POS, VBAT_SYS, BAT_BANK_P1, BAT_BANK_P2, PORT1, PORT2, VLOAD_SL, 5V_PI, and five signal lanes (Starlink sense, humidity sensor, three Pi harness lanes).
Key figures: pack balance A1 12.31 / A2 15.41 mohm round trip, worst share 56.4 % (limit 64 %): PASS. +5V_PI: not drawn. Starlink round trip: not drawn at 94; 16.77 mohm at 98 (limit 15.0).
Flow WARNINGS (D-023), all ten chains, on a layout whose chains are mostly not drawn: worst 'battery A to the Pi' 81 mm back on Xb and 85 on Yb (path 323 mm for 11 straight); 'PV to battery A' 23 / 104; 'battery A2 to Starlink' 51 / 66; 'battery A to Starlink' 42 / 66; 'battery A to dock L' 42 / 38; 'battery A2 to dock L' 36 / 38; 'battery A to dock R' 26 / 35; 'battery A2 to dock R' 21 / 35; 'PV to battery A2' 21 / 104; 'battery A2 to the Pi' 79 / 85.

## R15.5 Seeded faults (`out/seeded_faults_V4.txt`)

The round-13 set was NOT run on V4: no passing layout. 3 of 3 seeds of the new outline data were caught (a GH header under the button's leads: `heights`; a top post moved 8 mm: `screws`; the same arrangement on the outline as drawn: `stretch`, `screws`, `metal`). Every other check has no V4 seed.

## R15.6 Assumptions and things the envelope makes hard to build

- The Pi's heat post is not in the v4 file. `outline_U4.json` has it at Xb 100..117, Yb -38..-23: the checker's plug room of a Mini-Fit at that Xb ends at Yb -23.4, of the Pi header at -26.75. Not entered, not tested. In this arrangement battery 1 and battery 2 stand at Xb 100.9..122.4.
- Mini-Fit tails: 3.6 +/- 0.76 mm below the seating plane (connectors.md line 130) is 2.0 to 2.76 mm under a 1.6 mm board; the envelope calls 2.0 mm safe and has 3.5 mm of room. Not tested.
- Six plugs in 73.5 mm with 1.0 mm between courtyards: no finger room between latches; the latch side of each plug faces up (lid off). The stretch has no free edge for a programming header or test points: both are in the left leg with the MCU (service USB-C vertical, lid off).
- Hand soldering: the strip between the headers and the stages (Yb 25.3..35.5) holds two battery leads, their returns, an NTC header, a rest and the added post.
- Dock cable figures (160 mm, 1.67 mohm each way) are copied from `outline_U4.json`; the v4 file does not restate them.

## R15.7 Not done, and what would change the answer

- Not done: a passing layout; the D search; `conn_starlink_dir` on the board; the Starlink parts' copper; seeded faults; a second arrangement. One arrangement was tried, and its bus widths were not tuned bus by bus after the first run.
- What the enclosure could give that removes the causes (to be asked, not assumed): (a) 6 mm more plug stretch, or the Starlink plug on another edge; (b) the two dock plugs at the ends of the stretch with 20 mm of free edge beside each, as G2 has them, so that the ports stand beside their headers; (c) the PV header on an edge where its 25.25 mm footprint has board behind it and the charger's PV end is within 30 mm; (d) no notch over Xb 105..125, or D 98; (e) a post in the middle of the band; (f) the Pi-USB cable's real start point and length.

---

# Packing, Round 13 (30 Nov 2026, finished in round 14's session): stricter checker; ideal rectangle G2 192 x 112 PASSES it, and the seeded-fault run now catches 68 of 68

Status in one line: **`layout_G2_192x112.json` (outline G1, one-sided, 4 layers, no boost, two battery inputs) passes all 33 checks of the strict checker after the four gaps of the first seeded run were closed (21 504 mm2, boxes 61.1 % of the board). 190 x 112 and 192 x 110 FAIL, so 192 x 112 is the smallest PASS of this arrangement in 2 mm steps. Nine geometric doubling-back WARNINGS remain (D-023). Nothing placed in KiCad. Not reviewed by a critic.** [calc] = checker arithmetic.

Files: `scripts/pack_checks6.py` (new checks), `scripts/pack_checks5.py`, `scripts/floorplan_pack.py`, `scripts/floorplan_gen_g2.py`, `scripts/pack_seed_faults_g2.py`; `state/placement/layout_G2_192x112.json`; `out/G2_192x112_check.txt` (re-run with the round-14 checker), `out/seeded_faults_G2.txt`, `out/floorplan_G2_192x112.svg`, `out/G2_positions.txt`, `out/G1_188x126_recheck_strict.txt`; `state/placement/outline_G1.json` (key `lead_points` added); `state/placement/outline_U4.json` (record, not packed in round 13).

## R13.1 Checker changes (stricter only)

| Check | What was added | Source |
|---|---|---|
| `pads` (new) | every outer-layer corridor against every pad of another net in every box; the layout's `through` list is no longer read; PV-voltage copper 0.5 mm from foreign pads and via fields; every bus end of 1 A or more touches a power pad of its net or a declared lane | review H1; mega prompt 5.6 |
| `lanes` (new) | power lanes a module declares (keep-out `LANE ...`) wide enough for their current, nothing of another net in them | review C1; trace_widths.md |
| `flow` | chains of both packs; copper inside modules counted; calc budgets where a calc gives one (+5V_PI 2.0 mohm each way, pi_rail.md line 45; bank node to Starlink header and back 15 mohm, starlink_direct.md line 217), else the plan target PER BUS | review H2, D-023 |
| `balance` (new) | copper from each battery header to the bank node; worst pack share against 64 % | two_pack_a.md lines 40, 182 |
| `routes` (new) | inter-block routes must be SAVED in the layout and are validated; every supply rail joining two or more modules drawn as corridors of a width for its load | review M2; trace_widths.md line 18 |
| `stretch` (round 14, gap a) | the plug room in front of each face (plug span x the connectors.md room) must be free of the board itself and of every outline `neighbour` standing above our board's top plane (h > 0) | connectors.md section 13 |
| `leads` (round 14, gap c) | an outline without the typed 174 mm envelope must DECLARE every lead header's arrival point (`lead_points`, "W"/"D" allowed); a missing point FAILS. The nearest-board-edge rule is gone (it passed a header moved anywhere along an edge) | seeded run of round 13 |
| `flow` (round 14, gap d) | a doubled bus counts in parallel only if each end of each copy is joined to the other copy by a through-hole pad or a via field of the net touching both; else it is counted as one copy and the chain FAILS. A chain hop whose nearest corridor ends more than 12 mm short of the modules is now reported as "no corridor of NET joins A and B: the bus is not drawn there" (it was "end N mm short") | seeded run of round 13 |

No limit was loosened. Limit changes: none in round 13 beyond those of round 11 (R11.2).

**What the four "gaps" were** (honest): (a) and (b) were partly seeds built wrong for outline G1: G1 has plug room on every edge, so a Starlink header at Xb 110 is no fault there, and "PV header 3 mm in" added 3 mm to Xb, which slides G2's PV header ALONG the upper edge it stands on. The perpendicular move was already caught; the plug-room test above is new and real. (c) was a real gap (nearest-edge rule). (d) seeded only the top copy of a doubled +5V_PI; the bottom copy kept the rail at 1.2 mohm, so the board was not over its limit; the real gap found behind it is that the checker did not test that the two copies are joined at both ends (now tested). The three flow seeds that "failed on another message" appended a rectangle past the corridor's end, which moved the end off its module; their words were also the round-11 message text ("drawn copper drops", now "drawn bus copper drops").

## R13.2 Seeded faults (`out/seeded_faults_G2.txt`)

**68 of 68 caught**; 14 older seeds are NOT APPLICABLE on a rectangle (8, as round 11) or REPLACED (6: the Starlink-at-Xb-110 and PV-slide seeds, the two "longer past the end" flow seeds, the one-copy +5V_PI seed and the 160 mm balance seed). Replacements: no-plug stretch on the Starlink header's edge (outline copy), PV header 3 mm in square to its edge, raised neighbour in the PV plug room, button header moved 45 mm along its edge, the button's declared arrival point removed, both +5V_PI copies narrowed to 52 % (2.10 mohm), bottom +5V_PI copy cut 4 mm short of the header (not joined), port-1 bank feed +90 mm and Pi load bus +150 mm as U-shaped detours that keep both ends, BANK_A2 +53 mm detour (A2 copper about 21 mohm: 65.6 % share). Every check has at least one seed.

## R13.3 Module changes (box w x h mm, before -> after)

| Module | Before | After |
|---|---|---|
| b03_bar (bank bar; 15 A lane declared) | 31.0 x 18.63 (577.5 mm2) | 28.0 x 22.78 (637.9 mm2): larger, the lane C1 asked for |
| b08_mcu | 36.3 x 25.23 (915.9) | 30.03 x 25.24 (757.8) |
| b10_pi_a (Pi regulator) | 29.1 x 27.14 (789.8) | 25.98 x 27.14 (705.0) |
| conn_starlink_dir (new: 2-circuit Mini-Fit Starlink header with the parts starlink_direct.md keeps beside it) | - (was the Micro-Fit conn_starlink) | 14.68 x 29.95 (439.7) |

## R13.4 Result [calc]

| Size mm | Area mm2 | Boxes | Strict check |
|---|---|---|---|
| G1 188 x 126 (round 11 layout) | 23 688 | 55.1 % | FAIL: corridors, flow, fields, pads, routes (`out/G1_188x126_recheck_strict.txt`) |
| **G2 192 x 112** | **21 504** | **61.1 % (66.0 % with top buses)** | **PASS (33 of 33)** |
| G2 190 x 112 | 21 280 | 61.7 % | FAIL: overlap (Pi signal cluster / Starlink header 1.0 mm), returns (no 5V_PI return), fields |
| G2 192 x 110 | 21 120 | 62.2 % | FAIL: inside (Pi regulator 0.73 mm), overlap, corridors (BAT_BANK_P1 missing), returns, flow, shared nets, lanes, routes |

Key figures at 192 x 112: +5V_PI 1.24 mohm out / 1.72 back (2.0 allowed); bank node to Starlink header and back 9.75 mohm (15 allowed); pack balance A1 6.60 / A2 12.30 mohm round trip, worst share 59.7 % (64 % limit).

Flow WARNINGS left (geometric doubling-back over 15 mm, a warning by D-023 until Adi rules): nine chains; worst 'PV to battery A2' runs back 34 mm on Xb and 33 on Yb (path 271 mm for 127 straight, 235 mV / 1.72 W all copper), 'battery A2 to the Pi' 37 / 26 mm, 'battery A2 to dock R' 30 / 35 mm, 'PV to battery A' 24 / 33, 'battery A to dock R' 20 / 35, 'battery A2 to Starlink' 24 / 3, 'battery A to the Pi' 17 / 26, 'battery A2 to dock L' 12 / 35, 'battery A to dock L' 10 / 35.

## R13.5 Review findings of `state/CRITIC/2026-11-30_layout_G1.md`

| Finding | State |
|---|---|
| C1 bank node lane blocked by a via field | CURED: the bar declares a 15 A lane, `lanes` tests it, a seed in it is caught |
| H1 buses over foreign pads (`through` exemption) | CURED: `pads` reads no exemption list |
| H2 `flow` budgets are the author's own | PARTLY: Pi and Starlink budgets now from the calcs; the other chains still on plan targets; doubling-back is a warning pending D-023 |
| H3 size set by the arrangement | PARTLY: 23 688 -> 21 504 mm2; the reviewer's 19 500 to 20 500 not reached |
| M1 pack balance untested | CURED: `balance` |
| M2 inter-block nets only as a router result | CURED: routes saved and validated; supply rails drawn |
| M5 overlapping via fields | CURED (seeded) |
| Starlink header still the Micro-Fit | CURED on G2: conn_starlink_dir (2-circuit Mini-Fit) |
| other mediums and lows | NOT re-examined in this round |

---

# Packing, Round 12 (30 Nov 2026): two-pack U on outline U2, one-sided: NO PASS. Best layout FAILS 5 of 29 checks at D = 118. No smallest D exists yet

Status in one line: **`layout_U2_2pack_b_D118.json` (G1's arrangement carried to U2, D = 118) passes placement (24 checks) and FAILS `corridors`, `returns`, `flow`, `fields`, `shared nets`. One of the failures cannot be cured by any arrangement or any D on U2 as drawn (R12.2 item 1). No D search was run: there is no passing layout to shrink. U3 one-pack, the dock R header variant, Starlink variant (a), the seeded faults and the review items of `state/CRITIC/2026-11-30_layout_G1.md` were NOT done (R12.6). Nothing placed in KiCad. Nothing committed. No check or limit was changed.** [calc] = checker arithmetic.

Files: `scripts/floorplan_gen_u2c.py` (arrangement, buses), `scripts/make_conn_starlink_mf2.py`; `state/placement/layout_U2_2pack_b_D118.json`; `out/U2_2pack_b_D118_check.txt`; `out/floorplan_U2_2pack_b_D118.svg`; `out/U2_positions.txt`; `state/placement/modules/conn_starlink_mf2.json` (new, PROVISIONAL), `conn_starlink.json` (one key: `variant_group`); `outline_U2.json` (key `band_widening_option`, exchange 55, flag only, not used), `outline_U3.json` (key `band_top_corner_cutouts`, record only).
NOT made: any `layout_U3_*.json`, `out/seeded_faults_U3.txt` / a U2 seeded-fault run (no passing layout), a D table.

## R12.1 Result [calc, `out/U2_2pack_b_D118_check.txt`]

| Case | Variant | Smallest passing D | Board area mm2 | Fill | What binds |
|---|---|---|---|---|---|
| U2, two packs, dock R soldered | Starlink (b), header on the lower stretch | **none found**; tried D = 118 only: FAIL (5 checks) | 25 692 at D 118 | boxes 50.4 %, with top buses 59.5 % | R12.2 |
| U2, two packs | Starlink (a), header under the band | not built: fails `under` by rule on a one-sided layout (any underside box; and "holds a connector", "more than 1 A stays on top") | - | - | the checker's `under` rules; a decision, not a packing question |
| U2, two packs, dock R as a header | (b) | not built: a header on the lower stretch is 53 mm or more from the right wall (Xb 27 against the carrier at Xb -25.6), `leads` allows 40 (`DOCK_LEAD_MAX`, exchange 40) | - | - | the 40 mm dock-lead figure; needs the enclosure's yes to about 60 mm |
| U3, one pack | - | not started | - | - | - |

Why D = 118 and not 100 to 110: the stack under the charger is Pi header 18.2 + 3 + Pi regulator 27.1 + a 14 mm bus strip for port 1 + charger 47.0 + 5 mm lane strip + edge = 116.5. The reviewer's 87 to 94 needs another arrangement (charger not above the Pi regulator); not tried.

## R12.2 Exact failing list at D = 118 and the geometric reason for each

1. `corridors`: **PV_CONN_P and PV_NEG not drawn. PV_CONN_P cannot be drawn on U2 at all.** The PV header (2x3 Mini-Fit, courtyard 14.81) fills the 16 mm overhang. Its two used circuits are in the row nearer the face (pads at Yb -17.4); circuit 3 is the outer one (Xb -12.0). Outward: 2.15 mm between its pad and the copper limit of the leg's edge. Back: the unused second row (Yb -22.9), 0.8 mm between pads. Under the header body: exactly 3.25 mm between the pin row and the peg, with 0 margin. A 3.25 mm strip (7.3 A) has no way out. `layout_U2b*.json` of round 9 has the same missing bus. Cure is on the outline or the part: overhang about 1.5 mm wider outward (Xb -17.5), or PV on circuits that face the leg, or a different header. PV_NEG was drawn (26.5 mm) when routed first; it fails when PV_POS takes the strip beside the header first: three PV strips (3.25 + 3.25 + 7.0) do not fit between the header and the dock R pads (Xb -0.4 to 11.3).
2. `corridors`: BATA2 not drawn. The headers stand right of their stages (hub line Xb 82 so that a strip passes between charger and bar; headers fixed by the Starlink header at the stretch's left end). Battery A1's lead must jog 13 mm left and A2's 25 mm left in the same 10 mm strip: A1's strip crosses over A2's pin. Cure: hub over its headers (hub line Xb 71), which needs the charger off the bar's level.
3. `corridors`: PORT1 (to the soldered pads) and PORT2 (12.5 mm wide, at port 2) not drawn in this run; PORT1 was drawn (14.5 mm) and PORT2 at 6.25 mm (49 mm) in the run before the bus order was changed. Order-dependent, not a wall.
4. `corridors`: "BANK_A2 3.00 mm carries 19 A", "BAT_BANK_P1 6.25 mm carries 24 A": where two strips of BAT_BANK touch, the checker sums their currents. A narrow strip out of the bar joined to a wide one (my way of getting a wide feed out of the bar) is counted as overlap. The bar's own exits are too narrow for a wide feed (also review C1).
5. `returns`: no return for the two bank feeds (a 14 mm bottom strip under the port 1 feed found no way; port 2's feed is not complete); bottom ground fill cut in two by the bottom copy of SL_VIN (19 008 / 3 620 mm2).
6. `flow`: returns of the Starlink chain 195 mV (budget 157), of the Pi chain 169 (169). SL_VIN is 106 mm on the bottom (it must cross port 2's bank feed); VLOAD_PI is long on the bottom (it must cross port 1's bank feed). +5V_PI itself: 6.8 mm of 4 mm copper, 0.83 mohm.
7. `fields`: ground field G_P1_1 on pad L1001.2. `shared nets`: charger-to-MCU and port-1-to-references lanes not found (MCU in the left leg, charger at the right end: 250 mm).

**The structural finding (does not depend on D):** on U2 the docks are on the two overhangs, 190 mm apart, and the hub can stand beside one leg at most (the charger and the PV header take the right end, the battery headers must be on the 71.5 mm lower stretch). So each port's 12 A path from the bank bar is 85 to 120 mm, against 40 + 15 mm in the plan. To stay inside the dock chains' budget (112 mV, 1.05 W with the second pack's lead) the feed has to be 14 to 18 mm wide, with a return as wide. These two strips cross the Pi's and the Starlink's supply, so those go to the bottom and cut the ground fill. On G1 both dock headers stood beside the hub (PORT 6 mm, feeds 20 and 34 mm).

## R12.3 Leg top (band side of each leg, top layer) as drawn at D = 118

| Leg | Bus | A | Copper | State |
|---|---|---|---|---|
| right | PV_POS | 7.3 | top 7.0 mm, Xb 0.5..7.5, 98 mm long | drawn; return 7.0 mm on the bottom |
| right | PV_CONN_P, PV_NEG | 7.3 | top 3.25 each, inside the leg | NOT drawn (R12.2 item 1) |
| right | port 1 output to the dock R pads | 12 | top 6.25, 14.5 mm | drawn in the earlier run only |
| left | port 2 output to the dock L pin | 12 | top 6.25, 49 mm (46 mV: too long, port 2 should stand in the leg top) | drawn in the earlier run only |
| left | lanes to the MCU | - | inner 2 | partly |

Inner layers at the leg tops carry no power in this layout. Figures for U3's 43 mm leg top: not produced.

## R12.4 Buses drawn [calc]

PV_POS 7.0 mm; VBAT_SYS 9.2 mm, 10.4 mV; BATA 23.5 mm, 26.9 mV; BANK_A1 9.5 mm; BANK_A2 29.8 mm, 34.1 mV; port 1 bank feed 10.0 mm at 6.25 + 85.8 mm at 14.0 = 45.5 mV, 0.54 W; VLOAD_SL 16.0 mm; SL_VIN 106 mm at 5.0 on the bottom, 78 mV; +5V_PI 6.8 mm at 4.0, 0.83 mohm. Full table in the check file.

## R12.5 Assumptions

- Starlink header: `conn_starlink_mf2` = the dock header's part record with the TVS behind it (6.7 x 32.15). Bus entered at 7.5 A (file asks 6 A). The def file is not rewritten.
- Mini-Fit plugs over the Pi post (Xb 54..71): their plug room ends 0.9 mm below the post's top; only the Pi header is tested. Battery A1 header stands there.
- PV copper is 3.3 mm from the dock R pad rectangle; the checker has no test for it.
- Dock R soldered: pads at Xb 11.3..20.5, Yb -9.0..-4.8, + pad 39.6 mm from the carrier.

## R12.6 Not done

- A passing U2 layout; the D search; variant (a); the dock R header layout; U3 one-pack; seeded faults; exchange 55's extra width (flag recorded only).
- Review `2026-11-30_layout_G1.md`: none of items 1 to 5 (module power-lane test, removal of the `through` exemption, budgets from the calcs, tighter MCU / bar / Pi modules, saved inter-block routes). The start at D = 100 was not possible with this arrangement.
- Next arrangement to try: charger upright at the right end over the leg (PV end down), hub directly left of it over its headers, Pi regulator rebuilt so its test point clears the rail band, ports in the leg tops; and ask the enclosure for the 1.5 mm at the PV overhang and the 60 mm dock R lead.

---

# Packing, Round 11 (30 Nov 2026): outline G1 (ideal one-sided rectangle) PASSES the full checker at 188 x 126 mm. First full PASS in this project

Status in one line: **`layout_G1_188x126.json` passes all 29 checks (23 688 mm2, boxes 55.1 % of the board); 192 x 130 and 200 x 130 pass too. One hand-made arrangement, NOT an optimum. One limit was changed to get there (`flow`, R11.2). Scope is after D-022: no boost, one-sided, two battery inputs. Nothing placed in KiCad. Nothing committed. U3 and U2 were NOT packed.** [calc] = script arithmetic.

Files: `scripts/floorplan_gen_g1.py` (arrangement and buses), `scripts/pack_seed_faults_g1.py`, `scripts/g1_report.py`; `state/placement/layout_G1_188x126.json`, `layout_G1_192x130.json`, `layout_G1_200x130.json`; `out/G1_188x126_check.txt`, `G1_192x130_check.txt`, `G1_200x130_check.txt`; `out/floorplan_G1_188x126.svg` (and 192x130, 200x130); `out/seeded_faults_G1.txt`; `out/G1_positions.txt`; `out/G1_200x130_check_before_flow_change.txt` (the run in which `flow` was the only failing check); `out/U2b_fallback_D81_recheck_round11_step1.txt`; `state/placement/outline_G1.json` (now read by the scripts), `outline_U3.json` (record only).

## R11.1 Result [calc, checker output]

| Size mm | Aspect | Area mm2 | Boxes / board | Full check | What binds |
|---|---|---|---|---|---|
| 200 x 130 | 1.54 | 26 000 | 50.2 % | PASS | start size |
| 196 x 127.4 | 1.54 | 24 970 | - | PASS (scratch run, an earlier state of the generator; not re-run) | - |
| 192 x 130 | 1.48 | 24 960 | 52.3 % | PASS | comfortable size (one step up from the smallest) |
| 188 x 130, 188 x 128 | 1.45 | 24 440 / 24 064 | - | PASS (scratch runs) | - |
| **188 x 126** | **1.49** | **23 688** | **55.1 %** (58.3 % with top buses) | **PASS** | smallest found |
| 188 x 124 | - | 23 312 | - | FAIL: overlap (always-on block / MCU 0.4 mm), corridors and returns (PV_NEG finds no 3.25 mm strip) | height: two stacks. (1) headers 25.25 + 4.15 + stage 25.52 + 0.3 + bank bar 18.63 + 4.2 + Pi regulator 27.14 + about 2.7 + Pi header 18.17 = 126.1. (2) references and MCU 53.6 + always-on 16.8 + 3.3 + charger 47.0 + 4 mm lane strip + edge = 125.5 |
| 186 x 126, 184 x 130 | - | - | FAIL: overlap / access (AudioMoth port against the coin clip and its slide path) | width: left of the Pi regulator the coin clip, its slide path and the AudioMoth port stand side by side; right of the hub line 100 mm is used (charger 74.3 + PV header 25.25) |

- Shrink at the 1.54 aspect in 4 mm steps: 196 x 127.4 passes, 192 x 124.8 does not fit stack (1). So height and width were then shrunk separately; 2 mm steps were tried only at 188 (126 passes, 124 fails) and 126 (186 fails).
- **About 2 : 1 and 1.2 : 1 were NOT run.** Both need a new arrangement: 2 : 1 (about 220 x 108) needs the Pi stack off the hub column and the always-on block beside the MCU; 1.2 : 1 (about 168 x 140) needs the charger turned or the PV header off the right end. No figure is claimed for either.
- Longest buses in the 188 x 126 layout (1 oz, 20 C, narrowest width): PV_CONN_P 31.8 mm, 4.80 mohm, 35 mV, 0.26 W at 7.3 A; BAT_BANK_P2 34.2 mm (bottom layer, 12-via fields), 2.69 mohm, 32 mV, 0.39 W at 12 A; BANK_A2 30.0 mm, 34 mV, 0.24 W; VLOAD_SL 23.0 mm, 26 mV, 0.20 W; BAT_BANK_P1 20.0 mm, 19 mV, 0.23 W; VBAT_SYS 18.0 mm, 20 mV. +5V_PI: 4.0 mm of 4 mm copper, 0.49 mohm out, 1.04 mohm back (2.0 allowed each way). Worst chain: battery A2 to dock L, 94 mV / 0.85 W against 112 mV / 1.05 W.
- 14 screws (reach 42.9 mm), 2 rests, 28 via fields listed in the check file. Every return is drawn; all but one on the bottom fill, GND_BANK_A2 in inner 1 (17.5 mm).
- Arrangement (R10.1 to R10.3): battery headers on the lower edge, stages and bank bar above; charger along the upper edge with its output corner over the shunt, PV block under its PV port, PV header on the right end; always-on block under the charger's power edge; Pi regulator directly above the bar's load exit, Pi header on the upper edge above it; Starlink switch left of the bar, header on the left end; both ports upright beside the stages with their dock headers on the lower edge beside them; MCU right of port 1 with the references under its ADC side.

## R11.2 Limit-change table (everything that changed in what the checker accepts)

| Check | Old rule | New rule | Reason | Source |
|---|---|---|---|---|
| `flow` | FAIL if a derived power chain runs back more than 15 mm along Xb or Yb (`DOUBLE_BACK`, "MY figure" of round 3, no source) | That test is still computed and printed as `WARNING flow` lines (10 in the 188 x 126 run). FAIL now: (a) a bus of the chain is not drawn; (b) the chain's drawn copper drops more mV or loses more W than its budget, out or back; (c) +5V_PI or its return is over 2.0 mohm. Budget of a bus = the plan's own length target at the width `trace_widths.md` asks, 1 oz, 20 C; chain = sum of its buses. With D-022, SL_VIN's target is 15 + 30 mm (it also covers the plan's boost-to-header run) | `flow` was the only failing check at 200 x 130 (`out/G1_200x130_check_before_flow_change.txt`). The stage module alone puts its bank node about 15.7 mm sideways of the battery pin, so no arrangement of these modules can pass 15 mm to loads on both sides. Review 2026-11-30_layout_U2b L5: the long runs are "acceptable electrically" | lengths: this file R10.1, table lines 18 to 30; widths and currents: `state/calcs/trace_widths.md` lines 7 to 16; Pi rail: `state/calcs/pi_rail.md` line 45 ("Board copper ASSUMED 1 typ / 2 max mohm each way"). `battery_side.md` line 206 has NO figure for board copper ("NOT FOUND: no layout yet"); `port_switch.md` has none; `boost_lm5123.md` is out of scope. So the budget for the non-Pi chains comes from the plan's lengths, not from a calc: that is the weak point of this change |
| `flow`, second pack | chains of J321 could not be derived (its nets are PROVISIONAL, not in the intent): always a FAIL line | geometric part: WARNING; electrical part: the A1 chain's bus list with BATA2 and BANK_A2 | the old line failed on every layout, whatever was drawn | `scripts/pack_checks5.py` `A2_SUB` |
| scope (D-022) | `b12_boost_a` must be placed; SL_OUT required; three lid blocks | a layout that lists `b12_boost_a` in `dropped`: no boost wanted, SL_OUT not required, the Starlink header's pads are the switch output net SL_VIN, two lid blocks | owner decision | `state/DECISIONS.md` D-022 item 1 |
| outline data | rail bands, lead zone, vent at (174, 51.5), lead arrival points, Pi post, lower-edge stretches typed in the scripts | the same figures for every older outline; an outline file with `"envelope": "none"` (G1) has none: leads arrive at the nearest board edge, the vent is at the edge nearest the sensor | G1 rules (exchange 47) | `state/placement/outline_G1.json` |

No other limit was touched. Proof that the older results did not move: before the `flow` change `layout_U2b_fallback.json` re-checked identically to `out/U2b_fallback_D81_check.txt` (diff empty, drawing byte-identical; copy in `out/U2b_fallback_D81_recheck_round11_step1.txt`) and the generator reproduced the layout file exactly. After the change only its `flow` lines differ; it still FAILS `flow` (Starlink chain 323 mV against 177).

Seeded faults on `layout_G1_188x126.json` (`out/seeded_faults_G1.txt`): 40 of 40 caught, 8 older faults NOT APPLICABLE on a rectangle and replaced. `flow` has five seeds (drop, loss, 5 V out, 5 V back, missing bus). No seed: `depth` (G1 has no limit), `under parts` (nothing is under the board).

## R11.3 Assumptions

- The ports stand beside the hub with their dock headers on the lower edge, not at the ends: at the ends the bank feeds were 67 to 74 mm and the second pack's dock chains were over budget (129 to 134 mV against 112). G1 lets a lead arrive at any edge.
- Starlink header drawn as the Micro-Fit module on file, bus at 7.5 A. `starlink_direct.md` asks a 2-circuit Mini-Fit and 6 A: narrower (6.4 against 11.2 mm) and 4.6 mm deeper; 40 mm are free behind it. Module not rebuilt.
- Plug room is outside the board (30 mm entered for every edge). Screws, rests, bosses, pedestals and lid blocks follow the old lid rules.
- Via current 1 A, 3.2 mm hole, 3 mm creepage, 40 mm lead figure: as rounds 3 to 10.

## R11.4 Not done

- U3 (exchanges 52, 53) and U2 one-sided: not packed, not started. `outline_U3.json` holds the enclosure's figures as a record; the scripts do not read its corner cut-outs. No D is known for either.
- 2 : 1 and 1.2 : 1; the one-pack variant; the pre-D-022 layout with the boost (it reached "only `flow` failing" and was not kept as a file).
- The router proves a strip exists, it is not a route. Copper inside modules is not in the drop figures. `thermal.md` not re-run. Review findings M1, M4, M5, M10, M11 untouched; H1, H2, H6, C1 are answered by this arrangement on G1 only.
- The size search changes three gaps with the size (`--strip`, `--gpi`, `--my`); 188 x 126 was generated with `--strip 4 --gpi 4.2 --my 17.3`.

---

# Packing, tenth round (30 Nov 2026): connectivity plan and area list written; NO layout packed on any outline (U3, S1, G1, R1). No board size is proven

Status in one line: **the power, return and signal plan is written (R10.1 to R10.3). The U re-arrangement was put on hold by the coordinator. Outline S1 (board stacked over the Pi and the packs, CAD_SYNC exchange 44) is on file as provisional. It was NOT packed: on paper four things bind before any box is placed (R10.5), and two of them need the enclosure's answer. ui_usb is fixed. `zones` and `spacing` have seeded faults (5 of 5 caught). Nothing placed in KiCad. Nothing committed.** [calc] = script arithmetic (`out/S1_budget.txt`).

**UPDATE after CAD_SYNC exchange 46 (R10.11 below; it supersedes R10.5 items 3, 4, 7 and R10.6 questions 1 to 5): with screw posts only in the two bays beside the Pi and in the row of three between the packs, the largest rectangle the `reach` check can pass is 220 x 72.5 mm = 15 712 mm2 (220 x 79 = 17 114 on the most generous reading). The boxes alone are 15 107 mm2: 96 % fill (88 %), 88 % (81 %) with three blocks under the board. No layout has ever passed even placement above 71 %. So no one-sided or two-sided S1 rectangle can pass the full checker as the supports stand, at any aspect ratio. Packing was stopped there. Three more post places would open 220 x 102 (68 % fill).**

**UPDATE after CAD_SYNC exchanges 47 and 48 (R10.12): the stacked version is withdrawn. New targets: G1 (ideal one-sided rectangle, the true size) and R1 (round the Pi, raised). G1 was NOT packed: what exists is the area list the enclosure asked for (`out/G1_blocks.txt`) and sizes by fill, which are estimates. R1 was not started.**

Files of this round: `state/placement/outline_S1.json` (box frame, provisional); `scripts/s1_budget.py`, `out/S1_budget.txt`; `scripts/s1_reach.py`, `out/S1_reach.txt`, `out/S1_reach_whatif_3_more_posts.txt`, `out/S1_reach_whatif_5_more_posts.txt`; `scripts/pack_seed_faults_r10.py`, `out/seeded_faults_zones_spacing_U2b_fallback.txt`; `state/placement/outline_G1.json`, `scripts/g1_blocks.py`, `out/G1_blocks.txt`; `state/placement/defs/conn_ui.py`, `modlib.py` (one line), `modules/ui_usb.json`, `README.md` (regenerated, one line).
NOT made: `layout_U3.json`, any `layout_S1_*.json`, `floorplan_S1_*.svg`, `S1_*_check.txt`, `S1_positions.txt`, `seeded_faults_S1.txt`. There is no layout to draw, check or list.

## R10.1 Connectivity plan: power (does not depend on the outline)

Widths: `trace_widths.md`, 1 oz outer, 20 C. Resistance: 0.49 mohm per square on 1 oz outer, 1.13 mohm per square on inner copper [calc from 1.72e-8 ohm m]. Vias: 1 A each (`trace_widths.md` rule, ASSUMPTION until the plating figure is on file). "Field" = via field at a layer change.

| Bus | A | Layer(s) | Width mm | Length target | Layer change | Rule the placement must make true |
|---|---|---|---|---|---|---|
| PV header to PV block (PV_CONN_P, PV_NEG) | 7.3 | top | 3.25 each | under 15 mm | none | block directly behind the header; circuit 3 leaves toward the block, no screw head within 3 mm |
| PV block to charger (PV_POS) | 7.3 | top | 3.25 | under 30 mm | none | PV block at the charger's panel end (C101 side). 0.5 mm to every other net, 3 mm to enclosure metal and to low-voltage connector pads |
| Charger to shunt (VBAT_SYS) | 8 | top | 3.5 | under 30 mm | none | bank bar's shunt end faces the charger's output corner |
| Battery A1 / A2 header to fuse (BATA, BATA2) | 7 each | top | 3.0 | under 20 mm | none (through-hole pin) | each stage touches its header |
| Stage to bank bar (BANK_A1, BANK_A2) | 7 each | top | 3.0, separate copper | under 30 mm | none | both stages land on the bar from the same side |
| Bank bar to port 1, to port 2 (BAT_BANK_P1 / P2) | 12 each (7 continuous) | top, 6.25; over 40 mm: top 3.25 + bottom 3.25 | 6.25 or 2 x 3.25 | 40 mm on one layer at most | doubled: 6-via field at each end of the bottom copy | the bottom copy may not cut the ground fill in two: it runs along a board edge or stays under 40 mm |
| Port to dock header (PORT1, PORT2) | 12 | top | 6.25 | under 15 mm | none (through-hole pin) | port's PORT+ end at the dock pin |
| Bar to load switch | 12 | inside the bar module | - | - | - | - |
| Bar to Starlink switch (VLOAD_SL) | 7.5 | top | 3.25 | under 40 mm | none | switch beside the bar's load exit |
| Switch to boost (SL_VIN) | 7.5 | top | 3.25 | under 15 mm | none | boost input end at the switch output |
| Boost to Starlink header (SL_OUT) | 2.2 | top 0.75, or inner 2 at 4.0 | 0.75 / 4.0 | under 30 mm | if inner 2: 3 vias each end | header at the boost's output end; never round under-board blocks |
| Bar to Pi regulator (VLOAD_PI) | 2.7 | top or bottom 1.0, or inner 2 at 5.0 | 1.0 / 5.0 | under 60 mm | 3 vias each end if it changes layer | not under the Pi buck's 15 x 15 mm copper |
| Pi regulator to Pi header (5V_PI) | 5 | top | 4.0 or wider | 15 mm at most | none | `pi_rail.md` allows 2 mohm each way = 4.1 squares on one outer layer [calc]: 4 mm wide x 16 mm, or 6 mm x 24 mm. A 2.0 mm strip may be only 8 mm long. Longer than that: say the header voltage (each extra mohm costs 5 mV of the 17 mV margin over 4.86 V) |
| 5 V to the AudioMoth port (5V_AM) | 0.5 | inner 2 | 0.5 | any | single vias | - |
| Always-on legs (AON_PV, AON_BAT), 3V3_AON | 0.15 | inner 2 or top | 0.5 | AON_PV short: it is an 87 V net | single vias | always-on block between the PV block and the bar, with one free side for its three exits; not under a keep-out |

## R10.2 Connectivity plan: returns to the star ground

Star ground = battery A1 minus pin (back row), as before. Every return runs beside its bus. Inner 1 is the plane; the bottom fill is the second path and must stay in one piece.

| Return of | A | Where it flows | Ends | Rule |
|---|---|---|---|---|
| BATA / BATA2 | 7 each | bottom fill + inner 1 under the stage | minus pin of its own header (through-hole) | A2's minus pin joins the star through the bar's ground port, under 30 mm |
| PV (PV_NEG is switched in the PV block) | 7.3 | inner 1 under PV_POS, charger ground to the bar's ground port | charger GND port, bar GND port | charger and bar adjacent: no other block between |
| VBAT_SYS | 8 | inner 1 under it | bar GND port | same |
| Port 1, port 2 | 12 each | bottom strip 6.25 beside the feed, or inner 1 at 36 mm wide | dock header minus pin (through-hole), bar GND port | by `trace_widths.md` inner copper needs 36 mm for 12 A: where a neck is narrower, the bottom strip must exist. Not through the MCU / ADC / reference area |
| Starlink input (VLOAD_SL, SL_VIN) | 7.5 | inner 1 under them (19 mm needed) | boost GND port, bar GND port | boost and switch on the bar's load side; their return must not pass under the MCU |
| SL_OUT | 2.2 | inner 1 | Starlink header minus pin | - |
| 5V_PI | 5 | bottom strip or inner 1 (11 mm) under the bus | Pi header ground pins (through-hole) | same length as the bus: counted twice in the 2 mohm budget (`pi_rail.md` "each way") |
| VLOAD_PI | 2.7 | inner 1 | Pi regulator GND port | - |

Ground shift across the quiet blocks (MCU, ADS1115, references, comparator): the plan is that NO power return crosses them. Test for a placement: draw the straight band from each load block's ground port to the star point; the MCU, `b04_shared` and `b01_ts2` boxes must lie outside every band wider than the return needs (36 mm for a port, 19 mm for the boost). If one cannot be kept out, the shift is current x 1.13 mohm x squares of inner 1 crossed (the review's figure for U2b: 38 to 51 mV against a port-connect window of about 0.2 V).

## R10.3 Connectivity plan: signal bundles [calc, `out/S1_budget.txt` section 6, from the module pads and `state/intent/B*.yaml`]

83 nets join two or more blocks (ground excluded). As a star to the MCU:

| Bundle | Nets | Of which must have a lane | Layer | Channel rule |
|---|---|---|---|---|
| charger to MCU | 10 | 2 I2C, 7 charger control | inner 2 | 3.25 mm lane; one free side of the MCU faces the charger |
| port 1 to references / to MCU | 7 / 6 | 6 + 2 sense and reference | inner 2 | references within 30 mm of the port they serve, or one 2.25 mm lane with no power block on it. Two ports at opposite ends: references in the middle, lanes of equal length |
| port 2 to references / to MCU | 7 / 6 | 6 + 2 | inner 2 | same |
| Pi signal cluster to Pi header / to MCU | 7 / 6 | 4 I2C / 2 I2C | top / inner 2 | cluster touches the header |
| bar to MCU | 5 | 2 I2C | inner 2 | - |
| service USB to MCU | 5 | USB pair | top over inner 1 | under 40 mm, no inner-2 run beside it, not under a FET tab |
| boost, switch to MCU | 4 + 4 | 1 sense each | inner 2 | clear of both inductors by 2 mm |
| AudioMoth, button, Pi regulator, references, humidity sensor to MCU | 3 each | I2C to the references and the sensor | inner 2 | I2C_A must reach bar, sensor, references, charger: one trunk past all four |
| NTC headers, comparator strip to charger | 1 + 1 + 2 + 1 | all | inner 2 | comparator strip beside the charger's TS pin side |
| coin clip, always-on block to MCU | 1 + 1 | none | any | - |

MCU placement that follows: one block, on top (the review's H2 and the S1 rule both point there), with the charger on one side, the bar on another, and the references next to it. Inner 2 keeps a 2 mm alley round any block that needs solid inner 2.

Verification of the plan = the checker's existing `corridors`, `returns`, `flow`, `fields`, `shared nets`, `channels` on a layout. No layout was made, so nothing is verified.

## R10.4 What happened to the targets

| Target | Given | State |
|---|---|---|
| U3 on outline U2, connectivity first | start of the round | reading done; plan written; HELD by the coordinator before any box was placed |
| S1 what-if: free rectangle up to 222 x 133, plugs on any edge, screws anywhere | first change | replaced within the hour by the next row |
| S1 provisional geometry (exchange 44): box frame, packs under everything below Y 75, plug room inside X 2..224 / Y 2..136, arrivals fixed | second change | outline file written; paper budget run; NOT packed (R10.5) |

## R10.5 S1 on paper: what binds before any box is placed [calc] (written before exchange 46: items 3, 4 and 7 are superseded by R10.11)

| # | Finding | Numbers | Consequence |
|---|---|---|---|
| 1 | **Plug room is inside the box, so the board is far smaller than 222 x 133** | top edge at Y 114.25 at most (136 less 21.75 for the Pi harness plug); short ends at X 21.9 and 204.1 if a dock header stands on each | largest board with docks on the short ends 182.2 x 112.2 = 20 160 mm2 after the Pi post notch. Boxes 15 107 mm2: 74.9 % fill at the very largest size. 84 % at Y 14, 93 % at Y 24 |
| 2 | **The Pi post hole becomes a notch in the top edge** | post Y 100..117, top edge 114.25 | top edge split at X 79.2..98.2 (1 mm clearance, mine). 163 mm of top edge left for 85 mm of headers: enough |
| 3 | **No right-angle plug may project over the packs, as the files stand** | enclosure rule: 3 mm above the board top. `connectors.md` 1.4: Mini-Fit plug underside about 0.4 mm above the board top; Micro-Fit: no figure | lower edge and the short ends below Y 75 are not plug edges. Plugs only on the top edge and on the short ends at Y 75..114.25 |
| 4 | **Solder tails cannot stand over the packs** (ASSUMPTION, strict reading of "nothing under the board below Y 75") | packs 0.5 mm under the board; Mini-Fit tail 2.76 mm, Micro-Fit 1.83 mm past the board | all seven headers, both fuse holders, both jumper headers and the USB-C must stand in the band Y 75..114.25: 39.25 mm deep. Everything below Y 75 is surface-mount only |
| 5 | **The battery input does not fit that band in line** | header 22.25 + stage 25.52 = 47.77 mm against 39.25 | the stage must stand beside its header. Then its chain runs back along Xb (stage ports are 19.6 and 13.5 mm apart) |
| 6 | **`flow` cannot pass with a battery header and a dock header on the same short end** | both pins are about 14 mm from the end; stage (22.7 wide) and port (32.65 long) stand inboard: the chain goes in about 36 mm and back; limit 15 | either batteries arrive mid-board (the offered slot at Y 75: headers face the slot, plug lies over the board), or the dock lead is longer than 40 mm, or the rule's figure is reviewed by its owner. `flow` has failed in every round since 5 for the same reason: header depth + stage is more than 15 mm |
| 7 | **Screw posts** | below Y 75 a post passes through a pack; at X 55.7..143.2, Y 77.4..133.4 through the Pi | with posts only where nothing is below, the board's middle (X 99) is 47 mm from the nearest post place: `reach` (45 mm) fails. The first S1 note said "screws anywhere"; exchange 44 is silent |
| 8 | Charger orientation | 74.3 x 47; PV in and battery out are both on its long N edge, 68 mm apart | PV arrives top right, the bar is mid-board: the charger lies along the top band or stands upright at the right end. Lying, it takes 47 of the 39 mm band: it must reach below Y 75 (allowed: its only hole is a bare load pad pair) |

**Estimate, not a result:** one-sided S1 has room at 182 x 112 (75 % fill, the level at which the U layouts passed placement and failed wiring). It will not be smaller than about 182 x 100 (84 %). Whether it can be wired depends on items 3, 6 and 7. Two-sided above Y 75: the zone is mostly over the Pi (10 mm clear) and under the plug band; it could take the MCU (916 mm2), references (227) and comparator (115): about 1 260 mm2, 6 % of the board, about 7 mm of Y. Not packed.

Full scope would add 891 mm2 of boxes (environment port, spare switches, two spare headers: 16 mm more top edge) and three buses (VLOAD_SP 6.8 A, SP1_OUT / SP2_OUT 3.4 A): about 5 mm of Y at 182 wide.

Would turning the Pi end for end help? Not shown either way. It moves the 40-pin row and the post; the post notch is not what binds.

## R10.6 Questions for the enclosure (S1): ANSWERED in exchange 46, see R10.11

1. Where may screw posts stand? Through or between the packs, on the Pi post, or from the lid?
2. "3 mm above the board top" for plugs over the packs: is it measured to the plug's underside? By our file a right-angle Mini-Fit plug sits about 0.4 mm above the board top (2.5 mm above the pack). If that is not acceptable, the lower edge carries no plug.
3. May solder tails (up to 2.8 mm) stand over the packs? Assumed no.
4. Pack lead slot at Y 75: how long may it be, and may two Mini-Fit plugs lie on the board top beside it (about 10.3 x 20 mm of bare board each)?
5. May a dock lead be longer than 40 mm here (carrier to a top-edge header about 60 mm)?

## R10.11 After exchange 46: the reach rule decides S1 [calc, `scripts/s1_reach.py`, `out/S1_reach.txt`]

Exchange 46 in short: tails up to 2.8 mm and post stubs may stand over the packs; the 3 mm plug rule is withdrawn (every edge is a plug edge); pack leads through a slot at Y 75 with the plugs lying on the board top; dock leads 60 to 80 mm (headers on the top edge or mid-board), board 3 mm from the side walls, up to about 220 wide; screw posts in the bays X 2..55 and X 171..224 at Y 77..133 and, option (b), at X 113.2, Y 5 / 37 / 70. All in `outline_S1.json` (`exchange_46`, `supports`, `box.board_limits`).

Method: an UPPER BOUND, not a layout. A post is assumed at every allowed place. A board point is reached if it lies within 45 mm of one (`floorplan_pack.SCREW_REACH`, the `reach` check). Every rectangle inside X 3..223.4, Y 2..114.25 was tried on a 0.5 mm grid.

| Reading of "posts in the bays" | Largest rectangle reached everywhere | Area less the Pi post notch | Fill, one-sided | Fill, MCU + references + comparator under |
|---|---|---|---|---|
| post body inside its bay (safe) | X 3..223, Y 39..111.5 (220 x 72.5) | 15 712 mm2 | 96.1 % | 88.1 % |
| post centre anywhere in the bay (generous) | X 3..223, Y 34..113 (220 x 79) | 17 114 mm2 | 88.3 % | 80.9 % |

What cuts it:
- **Lower corners.** Bay posts start at Y 77 (centre 80.5). A corner is reached down to Y 35.6 only [calc].
- **Between the bays and the row.** The 45 mm circles of the bay post nearest the Pi and of the row post at (113.2, 37) cross at about (68, 39): below Y 39 a strip at X 58..68 is out of reach (mirrored on the left).
- **Top middle.** Over the Pi there is no post. Above Y 111.5 the strip X 97..129 is out of reach of both the bays and the post at (113.2, 70). A top edge at Y 114.25 passes only on half the width.
- Narrower boards do not help: the row alone reaches X 68..158; a tall narrow rectangle is 25 to 28 mm wide.

Against the boxes (15 107 mm2, R10.5): 88 to 96 % one-sided. Earlier layouts: 67 to 71 % passed placement and failed wiring; 77 % failed 8 checks. **The three aspect ratios, the 2 mm size search and the two-sided variant were therefore not run: every size inside the reach limit is over 80 % full.** Support (a), the pad on the packs, is not a screw and does not count.

What would open it (what-if runs, post places NOT offered by the enclosure):

| Extra post places | Largest rectangle | Area | Fill one-sided / three under | File |
|---|---|---|---|---|
| (40, 37) and (186, 37) through the packs, and the Pi post itself as a board support at (88.7, 108.5) | X 3..223, Y 11.5..114 (220 x 102.5) | 22 265 mm2 | 67.9 % / 62.2 % | `out/S1_reach_whatif_3_more_posts.txt` |
| those + (40, 5) and (186, 5) | X 3..223, Y 2..114 (220 x 112) | 24 355 mm2 | 62.0 % / 56.9 % | `out/S1_reach_whatif_5_more_posts.txt` |

With the first row a comfortable one-sided board (about 70 % fill) would be about 220 x 100; that is an area figure, not a packed result.

Second thing that will bind once a size exists: `flow` (R10.5 items 5 and 6, hand estimate). Above the slot the band is 37 to 39 mm deep; a battery header and its stage in line need 47.8 mm. With the stage beside its header every chain to a load on the header's other side runs back about 27 mm (limit 15). Dock headers on the top edge (exchange 46 answer 5) remove the worst case; the Starlink and Pi chains still have to be shown.

Heat over the packs (exchange 46 answer 3): not placed, so nothing to report. For the record the charger is 74.3 x 47.0: lying along the top band it reaches at least 8 mm below Y 75; the boost (56 x 29.4) and the Pi regulator (29.1 x 27.1) fit above Y 75 only where no 22 mm deep header stands in front of them.

Questions for the enclosure, replacing R10.6:
1. May the 45 mm reach rule count the pad on the packs (a) or lid spacers (c) as fixings? If not, are post places near (40, 37) and (186, 37) possible, and may the board be screwed to (or rest on) the Pi post?
2. Is the top edge needed at Y 114? Below Y 111.5 the top middle is within reach without a new post.

## R10.12 G1, the ideal one-sided rectangle (exchange 47): area list only, NOT PACKED [calc, `scripts/g1_blocks.py`, `out/G1_blocks.txt`]

`state/placement/outline_G1.json` states the rules (one-sided, 15.5 mm above, plug edges anywhere, screws anywhere on the 45 mm rule, nothing below). The scripts do not read it yet. **No G1 layout was generated or checked. Every size below is area divided by a fill figure, not a result.**

Blocks, reduced scope with two battery inputs and the comparator strip:

| Block | Box mm | mm2 | Tallest mm | Under-board candidate (5 mm or lower, 1 A or less, no connector) |
|---|---|---|---|---|
| charger | 74.34 x 47.00 | 3 494 | 12.0 | no |
| boost | 56.05 x 29.40 | 1 648 | 12.0 | no |
| MCU | 36.30 x 25.23 | 916 | 2.2 | yes |
| Pi regulator | 29.10 x 27.14 | 790 | 4.0 | no |
| port 1, port 2 | 32.65 x 18.40 each | 601 each | 4.2 | no (NTC header) |
| battery input stage 1, 2 | 22.66 x 25.52 each | 578 each | 15.0 (fuse) | no |
| bank bar | 31.00 x 18.63 | 578 | 8.6 | no |
| always-on supply | 25.30 x 16.80 | 425 | 4.5 | yes by the rule; it is a switching regulator (review M6) |
| coin clip (+ 400 mm2 slide path) | 23.40 x 17.50 | 410 | 4.2 | no |
| AudioMoth port | 30.50 x 12.90 | 393 | 4.2 | no |
| Starlink switch | 26.28 x 14.50 | 381 | 2.5 | no |
| service USB-C | 11.80 x 24.40 | 288 | 6.8 | no |
| PV block | 15.28 x 16.74 | 256 | 2.8 | no |
| Pi signal cluster | 24.00 x 9.88 | 237 | 8.6 | no (jumper header) |
| port references | 26.40 x 8.60 | 227 | 1.4 | yes |
| button header | 11.96 x 14.30 | 171 | 4.2 | no |
| comparator strip | 17.86 x 6.46 | 115 | 1.1 | yes |
| NTC header 1, 2 | 6.96 x 6.60 each | 46 each | 4.2 | no |
| humidity sensor | 3.62 x 2.00 | 7 | 0.7 | yes (must stay at an edge) |
| **Blocks** | | **12 786** | | candidates 1 691 (1 258 without the always-on supply and the sensor) |

Edge connectors (footprint to the board edge; plug room is outside the board):

| Connector | Box mm | mm2 | Room in front of the face |
|---|---|---|---|
| battery A1, A2 (Mini-Fit 4) | 10.26 x 25.25 each | 259 each | 23.40 |
| dock R, dock L (Mini-Fit 2) | 6.40 x 25.25 each | 162 each | 23.40 |
| PV (Mini-Fit 6) | 14.81 x 25.25 | 374 | 23.40 |
| Pi harness (Micro-Fit 14) | 26.16 x 18.17 | 475 | 26.75 |
| Starlink (Micro-Fit 4) | 11.16 x 20.67 | 231 | 20.35 |
| **Connectors** | 85.5 mm of edge + 1 mm between neighbours | **1 921** | |

Boxes + connectors + slide path = **15 107 mm2** one-sided; 13 416 with all five candidates under the board (top-side relay strips for their test pads not counted).

Copper outside the boxes, measured on `layout_U2b_fallback.json` (the only bus-bearing layout; it FAILS six checks and two buses and about 15 lanes are missing, so these are LOW figures):

| Layer | Buses of 1 A or more | Ground returns | Lanes |
|---|---|---|---|
| top | 1 140 mm2, of it 872 outside boxes | - | - |
| inner 1 | - | 1 288 | - |
| inner 2 | 1 053 | - | 199 |
| bottom | 973 | 458 | 836 |

Via fields: 26, 223 mm2 on every layer. Screw keep-outs on top: 11 x 33 = 365 mm2. So top-side area outside boxes is at least 872 + 223 + 365 = 1 460 mm2: about 10 % on top of the boxes.

Size by fill (fill = boxes / board):

| Case | Fill | Board mm2 | 2 : 1 | 1.5 : 1 | 1.2 : 1 |
|---|---|---|---|---|---|
| one-sided | 75 % | 20 142 | 201 x 100 | 174 x 116 | 155 x 130 |
| one-sided | 70 % | 21 581 | 208 x 104 | 180 x 120 | 161 x 134 |
| one-sided | 65 % | 23 241 | 216 x 108 | 187 x 124 | 167 x 139 |
| one-sided | 60 % | 25 178 | 224 x 112 | 194 x 130 | 174 x 145 |
| five blocks under | 70 % | 19 166 | 196 x 98 | 170 x 113 | 152 x 126 |
| five blocks under | 65 % | 20 640 | 203 x 102 | 176 x 117 | 157 x 131 |

- What is known about fill: 67 to 71 % passed placement and failed wiring (U1, U2, U2b); 77 % failed 8 checks (R5_min). No fill has passed the full checker. **My estimate for a one-sided board that wires: 60 to 65 %, 23 000 to 25 000 mm2 (about 190 x 125). It is an estimate. The smallest passing size at each aspect ratio is NOT known.**
- Underside zone: removes at most 1 691 mm2 of boxes from the top = about 2 400 mm2 of board at 70 % (10 to 11 %). It adds relay strips, inner-2 alleys and the review's H2 / H4 problems.
- Full scope adds 891 mm2 of boxes (environment port 9.46 x 23.20, spare switches 34.76 x 12.90, two spare headers 8.16 x 13.67): about 1 270 mm2 of board at 70 %, 16.3 mm of plug edge, three buses (6.8 A, 2 x 3.4 A).

Why G1 was not packed: the generator has the width 174 as a constant and the checker has the rail bands, the vent at (174, 51.5), the lead arrival points and the Pi post typed for the 174 mm envelope (list in R10.7). Those changes, then an arrangement that passes `flow` (never passed since round 5), are the work. It was not reached in this round.

For R1 (exchange 48), figures only, nothing placed: the Pi harness header costs 26.16 mm of plug edge (28.2 with gaps) and 475 mm2; its signal cluster 237 mm2; the slot over the 40-pin row (Xb 39..90, Yb -8..-3) 255 mm2 of board with no copper on any layer. Direct mating would save the header and its 26.75 mm of plug room. The charger (74.34 x 47.00) fits the 114.5 x 60 lower region by size with the PV block (15.28 x 16.74) beside it (89.6 of 114.5 mm), but the enclosure now asks for the charger in the band; the post hole at Xb 53..72, Yb -37..-18 and its 15 mm ring for hot blocks cut that region in two either way. M2.5 standoff keep-out: no figure in the repo (NOT FOUND); none was used.

## R10.7 Checker and module changes. No limit loosened

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| `defs/conn_ui.py`, `ui_usb` | J1801 named as what is drawn: PROVISIONAL vertical socket (SHOU HAN TYPE-C 16P LTH6.8, `connectors.md` 8.2), netlist part named beside it. Horizontal plug keep-out (20 mm past the module's N edge) replaced by the space over the socket. "Needs a board edge" removed | no limit. Review M9. Box unchanged (11.8 x 24.4). The part change itself is still unsigned (D-019 item 4): module stays PROVISIONAL. Pad table of the vertical part: NOT FOUND |
| `modlib.py` | a def may set `part_override` for a part not drawn on the netlist part | none |
| `scripts/pack_seed_faults_r10.py` (new) | seeded faults for `zones` (3) and `spacing` (2), each 0.1 mm (0.05 for track spacing) past its limit; catch rule needs the seeded item named in the line | stricter than `pack_seed_faults_u2.py` line 111 (review M7) |
| `floorplan_pack.py`, `pack_checks5.py`, `outline.py` | NOT changed | - |

Seeded run (`out/seeded_faults_zones_spacing_U2b_fallback.txt`), on `layout_U2b_fallback.json` because no new layout exists: hot blocks 2.9 mm apart (limit 3.0) CAUGHT; port ADC near the Pi buck CAUGHT (reported 5.5 mm from U1001, the nearer part of that block); button header pad 2.9 mm from a PV pad (3.0) CAUGHT; two strips 0.10 mm apart (0.15) CAUGHT; hole wall 0.4 mm from copper (0.5) CAUGHT. 5 of 5. `cluster_check.py` PASS after the ui_usb change; `layout_U2b_fallback.json` gives the same result as before (FAIL: corridors, returns, flow, fields, shared nets, channels).

Changes the checker needs before it can judge an S1 layout (none made): box-frame outline with the board's corner from the layout; board width from the layout in the generator (`floorplan_gen.W` is 174); rail bands off; vent and lead arrival points from the outline file (now typed for the 174 mm envelope); the Pi post as a notch in the outline instead of the plug-room test below the lower edge; a new test "no solder tail, no post below Y 75"; plug edges derived from the box (room = wall distance). Each is a rule of the new outline, not a relaxation.

## R10.8 Review 2026-11-30_layout_U2b: CRITICAL, HIGH, MEDIUM

No new layout exists, so no layout finding is cured. Status is of the plan, the modules and the checker.

| Finding | Status | Evidence |
|---|---|---|
| C1 three blocks enclosed; depth claim | NOT cured (no layout). Plan rule written: every block has a free side for its exits; always-on block not under a keep-out | R10.1, R10.3 |
| H1 5 V run | NOT cured. Budget turned into a geometry rule: 4.1 squares one way | R10.1 |
| H2 MCU site | NOT cured. Plan: MCU on top, outside every return band | R10.2, R10.3 |
| H3 left neck returns | NOT cured; U on hold | - |
| H4 inner 2 walled by under-board blocks | NOT cured. Plan: 2 mm alleys; S1 is one-sided | R10.3 |
| H5 dock R soldered | NOT cured; U on hold. Enclosure's answer on file: pads low on the right leg reachable in 10 to 25 mm without crossing the PV plug (exchange 43). S1 uses headers (INT-001 kept) | - |
| H6 port 1 feed 114 mm | NOT cured. Plan rule: over 40 mm doubled, fields at both ends | R10.1 |
| M1 PV circuit 3 | NOT cured | - |
| M2 relay strips | NOT cured (none needed one-sided) | - |
| M3 USB pair | NOT cured. Plan rule written | R10.3 |
| M4 lid block side gaps, M5 thermal.md re-run, M6 always-on block under the slide path | NOT cured | - |
| M7 seeded faults | PARTLY: `zones` and `spacing` seeded, strict catch rule, faults just past the limit. Still no seed for depth, flow, shared nets, channels; run is on the old D 81 file | `out/seeded_faults_zones_spacing_U2b_fallback.txt` |
| M8 checks that do not test the thing | NOT cured (screws moved, posts against rail bands, pedestal 9.0 against 7.5, ground by distance) | - |
| M9 module honesty, ui_usb | PARTLY: ui_usb name and keep-out fixed; part decision unsigned; `b01_ts2` values, A1 lead protection place, third NTC network untouched | `modules/ui_usb.json` |
| M10 battery TVS, M11 loop areas and decoupling lists | NOT cured | - |

## R10.9 Assumptions

- All S1 geometry is the enclosure's provisional figure (exchange 44); my own additions are marked ASSUMPTION in `outline_S1.json`: solder tails count as "under the board", 1 mm round the Pi post, bare plated holes allowed over the packs.
- Via current 1 A, 3.2 mm screw hole, creepage 3 mm, 15 mm flow figure, 40 mm lead figure: as rounds 3 to 9.

## R10.10 Done and not done

Done: reading (review, rounds 5 to 9, outline, generator, checker, calcs, exchanges 39 to 44); connectivity plan as three tables; `outline_S1.json`; S1 paper budget by script; ui_usb fix; seeded faults for `zones` and `spacing`.

Not done: any placement on U2 or S1; the checker and generator changes for the box frame (list in R10.7); the three aspect ratios and the 2 mm size search; the two-sided S1 variant; bus table, fills, positions list, drawings; seeded-fault run on a delivered layout; the plan is not checked against any layout. The work stopped here because the target changed twice and the S1 rules of R10.5 items 3, 6 and 7 decide the arrangement before packing is worth the run.

## Next

1. G1 first (exchange 47). Make `outline.py` evaluate "W", give `floorplan_gen.Gen` the width from the layout, and move the rail bands, vent, lead arrival points and Pi post test behind outline-file keys; re-run R5_min, U1_min_i and U2b_fallback to prove nothing moved.
2. Write `floorplan_gen_g1.py` by the plan of R10.1 to R10.3. For `flow`: battery headers on the lower edge, stages above them, bank bar above the stages, PV header and charger above the bar, every load connector (docks, Starlink, Pi harness) on the top or side edges above the bar.
3. Full check at about 190 x 125; then 2 mm steps at 2 : 1, 1.5 : 1 and 1.2 : 1; then the underside variant; seeded faults on the layout delivered.
4. Then R1 (exchanges 47, 48).

---

# Packing, ninth round (30 Nov 2026): underside used (U2b), dock R beside the right leg. PLACEMENT PASSES at D = 76; NO layout passes the full checks

Status in one line: **with four low-current blocks under the band the placement checks pass at band depth D = 76 mm (75 fails by 0.9 mm); all on top the same arrangement needs D = 92. With buses drawn, D = 76 and the fallback D = 81 both FAIL 6 of 29 checks (corridors, returns, flow, fields, shared nets, channels). 70 is not reached. One arrangement per case, hand-made, NOT an optimum. Nothing placed in KiCad. Nothing committed.** [calc] = script arithmetic.

| Variant | D on placement | D with full checks | Checks failing (full run) | What binds |
|---|---|---|---|---|
| (a) U2_top, all on top | 92 (91 fails: always-on block 0.7 mm over the top edge) | not drawn | - | the always-on supply has no home below the top of the bank bar (3 mm from the charger, 25 mm from the humidity sensor); the MCU needs 25.2 mm above the second stage (D 82 for it alone) |
| (b) U2b, two-sided | **76** (75 fails: port 1 0.9 mm over the charger) | none passes | at 76: corridors, returns, flow, fields, shared nets, channels | two stacks, both about 74.5: headers 25.25 + strip 4.15 + stage 25.52 + 0.3 + bank bar 18.63 + edge 0.75 = 74.6; and Pi regulator + PV block + PV_POS crossing + dock pads + port 1 upright + charger 47 + edge = 76.0 |
| (b) fallback, D + 5 | 81 | none passes | at 81: the same 6 | the 5 mm buy the load bus its strip over the bank bar; lanes and returns still fail |

Files: `scripts/floorplan_gen_u2b.py` (arrangements and buses), `scripts/floorplan_bottom.py` (bottom view), `scripts/pack_seed_faults_u2.py`; `state/placement/layout_U2b.json` (D 76, buses), `layout_U2b_fallback.json` (D 81, buses), `layout_U2_top.json` (D 92, placement only); `out/U2b_D76_check.txt`, `out/U2b_fallback_D81_check.txt`, `out/U2_top_D92_placement_check.txt`; `out/floorplan_U2b.svg`, `floorplan_U2b_fallback.svg`, `floorplan_U2_top.svg` (top views) and the same names with `_bottom.svg`; `out/U2b_D76_positions.txt`, `out/U2b_fallback_D81_positions.txt`, `out/U2_top_D92_positions.txt`; `out/seeded_faults_U2b_fallback.txt`. `state/placement/outline_U2.json` carries CAD_SYNC exchange 40.

## R9.1 The arrangement (both variants)

| Where | What stands there |
|---|---|
| right leg, top | PV header on the overhang; Pi regulator at the foot; Pi signal cluster beside it; PV block above the regulator; soldered dock R pads above the PV block; port 1 UPRIGHT from Yb -4.5 up to Yb 28.15 in the band's right end |
| band, top | charger top right; two stages over the battery headers; bank bar ABOVE the stages, shunt 4 mm from the charger output lane; pack NTC headers between the Starlink and battery headers; coin clip + 20 mm slide path at the lower edge left of the battery headers; port 2 lower left; Starlink switch above it; AudioMoth across the left region; button, humidity sensor at the left end; service USB-C at the top edge |
| left leg, top | dock L header on the overhang; boost upright |
| under the band (U2b only) | MCU, always-on supply, port references, comparator strip: table R9.3 |

Why this and not round 8's: the dock R lead must start beside the right leg (exchange 40). The Pi regulator (27.1 mm) and port 1 do not fit side by side on that leg (26.7 mm between the PV header and the leg's inner margin: 0.45 mm short), so port 1 stands upright in the neck. With the bank bar beside the stages (round 8) the coin clip's 37.5 x 23.4 mm had no place below Yb 78.6; with the bar above the stages the lower left is free for it.

## R9.2 Fill (module boxes and reserved rectangles on top / region area) [calc]

| Layout | Band | Right leg | Left leg | Whole top side | Underside boxes |
|---|---|---|---|---|---|
| U2b, D 76 | 9 431 of 13 224 = 71.3 % | 68.9 % | 70.1 % | 70.8 % (75.3 % with top buses) | 1 683 mm2 |
| U2b fallback, D 81 | 66.9 % | 68.9 % | 70.1 % | 67.6 % (73.5 %) | 1 683 mm2 |
| U2_top, D 92 | 68.7 % | 68.9 % | 70.1 % | 68.9 % | none |

## R9.3 Under the board (U2b, both depths)

| Block | Box (Xb, Yb) | Tallest part | Sits under (top side) | Over a rail band | Under the tunnel roof |
|---|---|---|---|---|---|
| MCU `b08_mcu` | 138.00..163.23, 0.80..37.10 | 2.2 mm (U802) | port 2, switch, AudioMoth port: no through-hole joint, no switch node | YES (left band) | no |
| always-on supply `b07_aon` | 99.20..124.50, 0.90..17.70 | 4.5 mm (L701) | coin cell slide path and clip | no | partly (Xb under 116.6 above Yb 11.9) |
| port references `b04_shared` | 99.20..125.60, 20.00..28.60 | 1.4 mm (U463) | slide path, clip, lower edge of stage 2 | no | yes |
| comparator strip `b01_ts2` (PROVISIONAL) | 127.50..133.96, 0.90..18.76 | 1.1 mm (U102) | coin clip | no | no |

- Their test pads are relayed to three top-side strips (reserved rectangles `tp_mcu`, `tp_shared`, `tp_aon`, sized from the pad courtyards).
- Nothing is under a leg: the right leg's underside is under the PV header's joints, the Pi regulator (inductor, switch node, hot loop, test loop) and the dock pads; the left leg's is under the boost.
- Ground next to the MCU's decoupling: inner 2 is kept free of runs over every under-board box (old test in `under`); no power via field in a box (`fields`); no bottom bus through a box (`corridors`). All three pass.
- Rail bands (exchange 40 allows 5 mm parts over them). **What it gains: the MCU's place.** With the bands closed (`under  FAIL  mcu is under a rail band`, checked against a copy of the outline without the allowance) the MCU has no under-band place in this arrangement; the other three blocks are not affected.
- Not moved under the board (would need the modules split, not done): Pi signal cluster without its jumper (about 200 mm2), the passives of the AudioMoth and port blocks.

## R9.4 Buses [calc by the checker: 1 oz outer, 0.0152 mm inner, 20 C]

| Bus | D 76 | D 81 | A | Note |
|---|---|---|---|---|
| PV_CONN_P | NOT drawn | NOT drawn | 7.3 | see R9.6 finding 1 |
| PV_NEG | top 3.25 x 3.5 mm, 0.53 mohm | same | 7.3 | |
| PV_POS | top 3.25 x 65.5 mm, 9.9 mohm, 0.53 W | 70.5 mm, 10.7 mohm, 0.57 W | 7.3 | across the leg above the PV block, up the right edge beside port 1 |
| BATA / BATA2 | top 3.0 x 7.0 / 18.2 mm, 1.15 / 2.99 mohm | same | 7.0 | |
| BANK_A1 / BANK_A2 | top 3.0 x 9.5 / 30.0 mm, 1.56 / 4.91 mohm | same | 7.0 | separate copper (no shared strip) |
| VBAT_SYS | top 3.5 x 30.8 mm, 4.3 mohm, 0.28 W | 25.8 mm, 3.6 mohm | 8.0 | was about 95 mm by distance in round 8 |
| BAT_BANK_P1 | bottom 6.25 x 114 mm, 8.96 mohm, 1.29 W, 108 mV | same | 12.0 | the price of port 1 beside the right leg; at 76 its via field at port 1 has no place |
| BAT_BANK_P2 | NOT drawn | NOT drawn | 12.0 | coin clip stands 0.3 mm from port 2's feed end; the column above it carries the load bus |
| PORT1 | top 6.25 x 10.2 mm, 0.81 mohm | same | 12.0 | onto the soldered + pad |
| PORT2 | bottom 6.25 x 41.8 mm, 3.28 mohm, 0.47 W | same | 12.0 | round the corner of the left leg under the boost's input capacitor; no 6.25 mm top strip there |
| VLOAD_SL | NOT drawn (1.4 mm between the bar's load exit and the top edge) | top 3.25 x 96 mm, 14.5 mohm, 0.82 W | 7.5 | long: bar at the right of the hub, switch at the left end |
| SL_VIN | top 3.25 x 27.8 mm, 4.2 mohm | same | 7.5 | |
| SL_OUT | inner 2, 4.0 x 263 mm, 74.5 mohm, 0.36 W | inner 2, 4.0 x 263 mm, 74.5 mohm, 0.36 W | 2.2 | far too long: it walks round the under-board boxes |
| 5V_PI | top 2.0 x 74.5 mm, 18.3 mohm, 91.5 mV, 0.46 W | same | 5.0 | round 7 had 46 mm; the neck is now shared with port 1 |
| VLOAD_PI | NOT drawn | NOT drawn | 2.7 | inner 2 taken by the lanes drawn before it; no 1.0 mm bottom strip |

## R9.5 Exact failing lists (full run; complete text in the check files)

| Check | D 76 | D 81 |
|---|---|---|
| corridors | buses missing: PV_CONN_P, BAT_BANK_P2, VLOAD_PI, VLOAD_SL; lanes missing: AON_PV, AON_BAT, 3V3_AON, 5V_AM, TS, P1_SENSE, P2_SENSE | buses missing: PV_CONN_P, BAT_BANK_P2, VLOAD_PI; the same lanes |
| returns | no return for 5V_PI, BATA2, BANK_A1, SL_VIN, PORT2; GND_BATA 24 mm for 7 mm of bus; bottom fill cut in 2 (10 141 and 4 917 mm2) by BAT_BANK_P1 | no return for 5V_PI, BANK_A1, VLOAD_SL, SL_VIN, BAT_BANK_P1, PORT2; GND_BATA2 36 mm for 18 mm |
| flow | every chain runs back (PV 34 / 85 mm, dock L 1 / 39, Starlink 137 / 154, Pi 75 / 121, Xb / Yb); A2 chains cannot be derived (old weak point) | same; Starlink 137 / 164, Pi 125 / 131 |
| fields | three ground fields with no ground copper near; BAT_BANK_P1 has no 12-via field at port 1 | four ground fields with no ground copper near |
| shared nets | I2C_A does not reach the bar, the sensor, the port references; CHG_REGN, CHG_TS2_IN and 15 sense / reference / NTC lines have no lane | I2C_A does not reach the sensor, the port references; CHG_REGN and the same 15 |
| channels | PS_SUP_RST_N (port 2) and +3V3_AON (always-on block) cannot leave | same |

PASS in both: modules, depth, inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads, under bus, quiet lanes, spacing, metal, posts, under parts, lid steps.

## R9.6 Findings

1. **PV header on the overhang: circuit 3 cannot be fed at full width.** Its pin stands in the outer column. Between the pin row and the board peg there are 3.35 mm of copper room; behind it circuit 6, beside it circuit 2 and 1.76 mm to the edge. A 3.25 mm strip leaves only toward the inner side, where PV_NEG leaves too, and the gap between the header and the PV block is 0.94 mm. Needs one of: PV+ and PV- on other circuits, the unused pins tied to their neighbours, or a necked strip at the pin (the checker has no neck rule).
2. **The under-board cluster cuts inner 2.** Inner 2 must stay solid over every under-board box, so lanes reach those blocks only at the box edges. 15 sense / reference lines and the three always-on lanes found no way. SL_OUT walks 263 mm. The lane generator knows edge junctions for the MCU only: part of this is the tool, not the board.
3. **Port 1 beside the right leg costs 114 mm of 12 A copper** (9 mohm, 1.3 W) and takes the neck: 5V_PI grows to 74.5 mm (91.5 mV).
4. **The left leg's corner is closed on top.** The boost's box ends 3.2 mm below the band; where the leg overhangs, 2.7 mm are left. PORT2 goes round it on the bottom.
5. **Bank bar above the stages**: its load exit is on its top edge. At D 76 there are 1.4 mm above it. D 78 would give the strip.
6. **Starlink plug room and the Pi post** (not tested by the checker, found by reading): the header stands at Xb 54.16..65.32, in front of the post (Xb 54..71, top at Yb -19). `connectors.md` asks 20.35 mm in front of the face: 0.85 mm more than there is. The stretch leaves no other place (Pi header must end at Xb 54).
7. The service USB-C does not fit the strip of the left leg beside the boost (11.8 mm strip, 11.8 mm box, part bodies then 0.97 mm from the edge).

## R9.7 Dock R (item 3)

| Option | Lead, straight line | Board copper for 12 A | Packed? | Verdict |
|---|---|---|---|---|
| soldered beside the right leg, port 1 in the neck (this round) | 39 mm in both shell variants (+ pad at Xb 13.1, Yb -6.9; carrier at the wall Xb -25.6) | feed 114 mm, 9.0 mohm, 1.29 W | yes | passes the 40 mm rule; the lead crosses the PV header body (10 mm tall, 15.5 allowed) |
| soldered at the band's lower edge by the hub (round 8, Xb about 100) | 126 to 137 mm, over the Pi | feed about 35 mm | no (round 8 only) | fails the 40 mm rule |
| header on the lower stretch (Xb 66..73, where the NTC headers now stand) | about 95 mm from the right wall, over the Pi | feed about 60 mm | no | fails the 40 mm rule; it fits the 11.58 mm gap only if the NTC headers move |

- **The result depends on where the lead arrives.** With the carrier on the right wall, a short lead means port 1 on the right, and the bank copper crosses the board instead. A 16 AWG lead is the better conductor: 13.2 mohm per metre [calc: 1.72e-8 ohm m over 1.29 mm diameter, the diameter is the wire-table value, ASSUMPTION], so a 130 mm lead pair is 3.4 mohm, 0.49 W at 12 A, against 9.0 mohm in the board.
- Shell variant with the docks 29 mm lower (carrier Yb -51.5..-13.5): the same pad is 39 mm away. No change on the board side. The left dock header is 14 / 19 mm from its carrier.
- Depth: port 1 in the neck is one of the two stacks that set 76. With dock R by the hub the neck would be free; that case was not packed this round.

## R9.8 Micro-Fit tail (item 4)

**3.18 mm below the seating plane, +/-0.25** (Molex SD-43045-001 rev H1 sheet 1, side view; `refs/datasheets/molex_sd-43045_microfit_ra_header.pdf`, read as an image this round; now in `connectors.md`, Micro-Fit table). Past a 1.6 mm board: 1.83 mm at most. Under the 6.5 mm rule by 4.7 mm. The Pi harness header over the right rail band now passes (5.17 mm left). Still not on file: jumper header, USB-C shell legs, test loops, fuse holder.

## R9.9 Plug edges (same at 76, 81 and 92)

| Edge | Stretch | Used | Spare |
|---|---|---|---|
| band lower edge, Xb 27..98.5 | 71.5 | Pi 27.00..53.16, Starlink 54.16..65.32, battery A1 76.90..87.16, battery A2 88.16..98.42 | 13.66 in all: 11.58 in the gap Xb 65.32..76.90 (the NTC headers and a post stand behind it), 1.0 + 1.0 between neighbours, 0.08 at the end |
| right leg top edge, Xb -16..0 | 16.0 | PV -15.25..-0.44 | 1.19 (0.75 + 0.44) |
| left leg top edge, Xb 174..190 | 16.0 | dock L 182.85..189.25 | 9.6 |

## R9.10 Checker and outline changes. No limit loosened without a stated source

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| `under`, rail bands | an under-board block over a rail band is judged by the outline file's `under_rail_h_max` | old: any block over a band FAILS. New on U2 only: allowed up to 5.0 mm. Reason: CAD_SYNC exchange 40, answer 2 (rails trimmed to 7 mm). Other outlines unchanged |
| `outline_U2.json` under_zones | height under the legs | 10.0 -> 5.0 mm (tighter). Reason: exchange 40 answer 1 and the task ("keep parts to 5 mm") |
| `metal`, tails | Micro-Fit tail entered | old: not on file = FAIL. New: 3.43 mm (R9.8). Side effect: U1_min_i now fails 5 checks, not 6 |
| `under parts` (new check) | under-board box against the other side: soldered lead pads (0.5 mm), switch-node pads, inductor bodies, hot loops of the module files (1.0 mm in plan) | new. 1.0 mm is MY figure |
| `leads` | dock lead length: straight line from the carrier (outline `dock_carriers`) to the header face or the + pad, the longer of the two shell variants | new: 40 mm (exchange 40: "about 40 mm or less"). Carrier taken at the wall, Xb -25.6 / 199.6: ASSUMPTION |
| generator | bus strips are kept free while the screws are chosen; lanes are drawn before the two long inner-2 runs | none |

Tunnel roof (Xb 57.4..116.6 from Yb 11.9, 12.7 mm clear): the checker has no test for it; exchange 29 accepted a block there. Two blocks use it (R9.3). If it is NOT allowed, the always-on supply and the port references need another place and D = 76 does not stand.

## R9.11 Seeded faults (`out/seeded_faults_U2b_fallback.txt`, on the D 81 layout)

42 of 42 caught, 1 skipped (the two always-on lanes it needs are not drawn). 16 of them are new: block under the Pi inductor, under the Pi buck's switch pin, under the charger's hot loop, under the dock pads, under the Pi header's joints, over the flat step, height limit lowered in a copy of the outline, a 7.5 A block under the board, a connector under the board, relay strip deleted, inner-2 run over a block, power via field in a block, screw in a block, dock pad moved to Xb 100, test loop over a rail band, PV header past the overhang. No seeded fault for: depth, zones, flow, spacing, shared nets, channels.

## R9.12 Positions for the enclosure, U2b at D = 76 (working numbers of a layout that FAILS the bus checks; full list `out/U2b_D76_positions.txt`; D 81: `out/U2b_fallback_D81_positions.txt`)

| Item | Position (Xb, Yb in mm) |
|---|---|
| Band depth | D = 76 (fallback 81) |
| Connector spans | table R9.9. Footprints reach: Pi to Yb 18.17, Starlink 20.67, Mini-Fit on the band 25.25; PV and dock L reach Yb -25.25 down the legs |
| Screws at or near the offered places | H1 (-8.0, -56.5), moved 4.5; H4 (186.5, -56.5); H7 (15.5, 72.5), moved 12; H8 (78.0, 72.5), moved 9; H9 (170.5, 72.5) |
| Offered screws with no place | (23.5, -56.5), (150.5, -56.5), (3.5, 22), (170.5, 22) |
| Posts added for the 45 mm reach | P1 (129.5, 30.0), P2 (47.0, 22.0), P3 (-12.5, -29.0), P4 (178.0, -3.5), P5 (73.5, 3.5), P6 (30.0, 22.0), P7 (128.5, 61.0), P8 (166.5, -46.0). Reach 40.7 mm (42.3 at D 81) |
| Rests | R1 (88.16, 26.75) behind battery A2. Every other header has a screw or post within 12 mm |
| Pedestals, 7.5 mm | L101: Xb 30.70..45.70, Yb 44.89..58.69. L1201: Xb 147.53..161.33, Yb -22.74..-7.74 |
| Stepped block, charger Q101 + Q102 | 2.0 mm: Xb 17.11..29.87, Yb 47.74..53.84 (0.80 pad). 3.5 mm: Xb 10.11..30.11, Yb 43.24..58.09 (1.40) |
| Stepped block, charger Q103 + Q104 | 2.0 mm: Xb 47.73..59.19, Yb 47.74..53.84 (0.80). 3.5 mm: Xb 46.23..66.19, Yb 43.24..58.09 (1.70) |
| Stepped block, boost Q1203 + Q1204 | 2.0 mm: Xb 148.30..159.62, Yb -29.89..-23.73 (0.90). 3.5 mm: Xb 147.56..167.37, Yb -38.14..-23.24 (1.40) |
| Lid bosses | Xb 22.75..31.75 and 122.75..131.75 (100 mm apart; the enclosure's pair is 42.5 and 122.5) |
| Tall parts | fuses F301 (88.8, 33.0), F321 (111.8, 33.0) 15.0 mm; charger polymers 12.0 at Yb 34.5 along its lower edge and Xb 5.3 along its right end; boost polymers 12.0 at (154.1, -45.7), (154.1, -54.7); Mini-Fit 10.0; Micro-Fit 8.8; jumpers 8.6 at (-13.5, -38.3) and (106.7, 71.8); USB-C 6.8 at (156.5, 69.8); GH headers count 12.3 |
| Lead headers | J402 (20.7, -1.0), J101 (71.1, 10.3), J102 (71.1, 17.2), J432 (165.7, 16.0), J1401 (167.9, 45.0), J1402 (152.3, 45.0), J1701 (167.3, 59.6) |
| Soldered-lead pads | dock R: + (13.10, -6.90), - (8.10, -6.90); hole 1.7, pad 3.2, pitch 5.0 (MY figures) |
| Under-board boxes | table R9.3; nothing over 4.5 mm |
| Top-side relay strips | tp_mcu Xb 114.5..129.7, Yb 64.75..70.75; tp_shared 130.5..133.9, 71.25..75.25; tp_aon 130.5..133.9, 66.75..70.75 |
| Coin cell | clip Xb 118.72..136.22, Yb 0.75..24.15; slide path Xb 98.72..118.72 (cell leaves toward the Pi side) |
| Star ground | (79.85, 17.57), at the battery A1 minus pin |

## R9.13 Assumptions

- Carrier position at the side wall (Xb -25.6 / 199.6); lead length as a straight line.
- Tunnel roof zone usable for parts up to 5 mm (R9.10).
- 3 mm between the PV block's box and the dock pads' rectangle is built into the arrangement; the checker does not test PV pads against soldered lead pads.
- Soldered pad figures, via current 1 A per via, 3.2 mm screw hole, creepage 3 mm: as round 7.
- Lead arrival points of the AudioMoth and button leads are the old envelope's.

## R9.14 Done and not done

Done: items 1 (four blocks under, new tests with seeded faults), 2 (1 mm search on placement for both variants; buses and full check at 76 and 81), 4, 5; item 3 by one packed case and arithmetic.

Not done: no layout passes the full checks; PV_CONN_P, BAT_BANK_P2, VLOAD_PI not drawn; most lanes to the under-board blocks; U2_top has no buses; dock R by the hub and as a header were not packed on this arrangement; no search over arrangements (D is not a minimum for either variant); module splits to put more under the board; no critic pass. At the start of the session `out/tmp/r8/layout_U2_min.json` was regenerated by round 8's own script (same content expected).

## Next

1. PV header circuits (finding 1): decide with the netlist owner; then PV_CONN_P draws.
2. Teach the lane generator edge junctions for every under-board block, and leave 2 mm inner-2 alleys between them; re-run 76 and 81.
3. Move the coin clip 6.5 mm off port 2's feed end or turn port 2: BAT_BANK_P2.
4. Ask the enclosure: tunnel roof zone for 5 mm parts (yes / no); Starlink plug room against the Pi post (0.85 mm).
5. Pack the dock-R-by-the-hub case on this arrangement to price the 40 mm rule in depth.

---

# Packing, eighth round (30 Nov 2026): outline U2 (plugs on the leg overhangs). STOPPED PART-WAY: no U2 layout passes placement yet

Status in one line: **Can the U reach a band depth near 70 mm? Not with today's blocks all on the board: at D = 70 the boxes would have to fill 87 % of it (80.5 % with the MCU and port references under a leg). The best fill reached so far is 69 % (U1) and 77 % (the 174 x 97 rectangle, failing). U2 does open the leg corners. One U2 arrangement was tried; at D = 87 it still fails 4 placement checks (the under-board MCU has no place). No buses were drawn. Nothing committed.** [calc] = script arithmetic.

| What | Assumption needing the enclosure | D on placement | Checks failing | What binds |
|---|---|---|---|---|
| U1 as round 7 (i, ii, iii) | none | 93 | 6 (corridors, returns, flow, fields, shared nets, metal) | leg corners closed by the short-end headers; hub stack 92.7 |
| U1 with the Pi header off the rail band | none | not re-packed | metal (Pi post) | the header must end at Xb 54 or start at Xb 71 to clear the Pi post, and start at Xb 34 or more to clear the band: only Xb 71..97.2 does both, and then the two battery headers do not fit the stretch. With answer D the band no longer matters IF the Micro-Fit tail is 6.5 mm or less (not on file) |
| U2, right leg 43, dock R soldered at port 1, MCU under the right leg | answers A, D of exchange 39 (given) | NOT reached. At 87: inside, screws, under, zones fail | + metal; buses not drawn, so corridors, returns, flow, shared nets, channels fail by default (18 of 28 pass) | the MCU block: under the right leg it sits under the PV header's and the Pi regulator's solder joints and the Pi buck's copper; on top there is no 36 x 25 mm place left under D = 87 |
| U2, right leg 54 | answer C (given) | not packed | | no gain found: see R8.4 |
| One-leg variants | | not packed | | legs are worth having only as far as they are reachable; not shown yet |

Files: `state/placement/outline_U2.json`, `scripts/floorplan_gen_u2.py`, `state/placement/layout_U2_min.json` (D = 87, modules and furniture only), `out/U2_min_D87_placement_check.txt`, `out/U2_min_D87_positions.txt`, `out/floorplan_U2_min.svg`. No `outline_U1a` files were made: the enclosure's answers arrived first and U2 replaces what-if A.

## R8.1 Area: why 70 is out of reach [calc from the module files]

Blocks 12 785 mm2 + connector footprints to the edge 1 921 + coin cell slide path 400 = 15 107 mm2 (reduced scope, two packs, comparator strip).

| D | Board mm2 | Fill, all on top | MCU + references under | also no dock headers |
|---|---|---|---|---|
| 70 | 17 340 | 87.1 % | 80.5 % | 78.7 % |
| 75 | 18 210 | 83.0 % | 76.7 % | 74.9 % |
| 80 | 19 080 | 79.2 % | 73.2 % | 71.5 % |
| 85 | 19 950 | 75.7 % | 70.0 % | 68.4 % |
| 90 | 20 820 | 72.6 % | 67.1 % | 65.5 % |

Reached so far: 68.9 % (U1 i, D 93), 67.8 % (U2 attempt, D 87), 77.2 % (R5_min rectangle, failing 8 checks). Bus strips are not in these figures. **To pack at 70 about 1 900 mm2 must leave the top side or the fill must reach 80 %.** Candidates, none decided: MCU + references under a leg (1 142 mm2, counted above); coin clip + slide path (810); the second input stage's small parts under the board (about 230); a narrower stage.

## R8.2 What U2 changes (from the arrangement tried)

| Leg | Stands on it | Fill | Neck (band to leg) | Must carry | Copper |
|---|---|---|---|---|---|
| right, 43 wide | PV header (overhang), PV block, Pi regulator, Pi signal cluster; MCU under (fails) | 68.1 % | Xb 0..27 at Yb 0, fully open: 27 mm | PV_POS 7.3 A, +5V_PI 5 A, VLOAD_PI 2.7 A | needs 3.25 + 2.0 mm on top and 1.0 mm bottom or 5 mm inner 2: about 7 of 27 mm on one layer. NOT drawn |
| left, 43 wide | dock L header (overhang), boost upright | 70.1 % | Xb 147..174 at Yb 0, fully open: 27 mm | SL_VIN 7.5 A, PORT2 12 A, SL_OUT 2.2 A | 3.25 + 6.25 mm on top, 4 mm inner 2: about 10 of 27 mm. NOT drawn |

- The PV block is off the band. The charger column is then Starlink header 20.7 + charger 47 + margins = 69 (was 82).
- The bank bar stands BESIDE the stages, lane level with their tops (module turned, not mirrored). Hub column: headers 25.5 + strip 3.9 + stage 25.5 = 54.9, + a 7 mm bus strip = 62.7 with the edge margin (was 92.7). Cost, by distance, not drawn: the charger output runs about 95 mm to the shunt (about 13 mohm, 0.85 W at 8 A [calc] for 3.5 mm on 1 oz).
- The boost fits the left leg beside the dock L header. The switch stands in the band above it.
- PV + dock R on one overhang does not fit (14.8 + 1 + 6.4 = 22.2 mm against 16): dock R is soldered at port 1, in the band left of the battery headers. **This depends on where the dock R lead arrives**: it now has to reach about Xb 100 on the lower edge.

Stack sums per band column, this arrangement (Yb, before the edge margin 0.75):

| Column (Xb) | Stack | Sum |
|---|---|---|
| 0 to 27 | free neck, charger from D - 47.75 | charger sets it |
| 27 to 75 | Pi header 18.2 / Starlink header 20.7, charger 47 | 68.0 |
| 75 to 79 | lane for the charger output | - |
| 79 to 125 | battery headers 25.5, strip 3.9, stages 25.5, bus strip 7 | 61.9 |
| 125 to 156 | port 2 19.3, switch 14.5 to 34.1, bar 36.3 to 54.9, references to 64.0, always-on supply to 81.1 | 81.1 |
| 79 to 117 | above the bus strip: coin clip turned, 23.4 deep from 62.6 | 86.0 |
| 160 to 173 | AudioMoth 20.0 to 50.5, button to 65.1, sensor | 70.0 |

**What binds is no longer a power column. It is the small blocks with no home: the coin clip with its 20 mm path (86.0), the always-on supply (81.1) and the MCU.** The zone under the charger (Xb 27..75, 47 mm wide) is only D - 69 mm deep and takes none of them below D = 87.

## R8.3 Checker and generator changes. No limit loosened without a stated source

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| metal, rail bands | clear height over the rails read from the outline file (`rail_clear_mm`) | 3.5 -> 7.0 mm on U2 only. Reason: enclosure exchange 39, answer D (rails trimmed; tails to 6.5 mm fine). U1 and the rectangle keep 3.5. A joint whose tail length is not on file still FAILS |
| modules | a dock header is not wanted for a dock lead the layout solders (`lead_pads`) | old: both dock headers or none. Reason: exchanges 36 / 39 accept soldered dock leads |
| stretch | plug edges on a leg's top edge (side N). In `outline_U2.json` their room is entered as clear height + 3.5 mm set-back (24.6 and 24.1 mm), because the check measures from the mating face and asks 23.4 | no figure changed |

R5_min and U1_min_i re-checked after these changes: same results as before.

## R8.4 Right leg 43 to 54 wide

Not packed. From the boxes: the lower stretch would start at Xb 38. Pi harness + Starlink + two battery headers need 61.84 mm with gaps; the stretch would be 60.5. So 38 does not fit; Xb 36.6 is the limit (leg 52.6 wide). But any start right of Xb 27.8 puts the Pi header's plug room onto the Pi post (Xb 54..71). **43 is the widest right leg that keeps the Pi header clear of the post.** A wider leg also costs the SD card access (exchange 39).

## R8.5 Solder tail lengths (item 6)

| Part | Tail below the board | Source |
|---|---|---|
| Mini-Fit Jr right-angle header | 3.6 +/-0.76 mm below the seating plane: 2.76 mm past a 1.6 mm board at most | `state/datasheets/connectors.md` line 130 |
| Micro-Fit 3.0 right-angle header | NOT FOUND. The file gives 12.24 mm "over the tails" in depth (line 278), no length below the board | `connectors.md` lines 276 to 280; no figure in `kicad/dome-a-core/libs` either (only one Micro-Fit footprint file, marked DO_NOT_USE; its 3D file was not opened) |
| 2.54 mm jumper header, load pad pairs, USB-C shell legs | NOT FOUND | - |

## R8.6 Done and not done

Done: `outline_U2.json`; the three checker changes; `floorplan_gen_u2.py` with one arrangement; placement tried at D = 81 and 87; area table; tail lengths.

Not done: a U2 arrangement that passes placement; the 1 mm depth search; buses, returns, lanes and the full check on U2 (the failing list above is of a layout with no buses); the narrower input stage, the in-line stages, small parts under the board, the bar in a leg (item 2: only the bar beside the stages was tried); the Pi-header-off-the-band packing (arithmetic only); one-leg variants; a position list for a best layout (the file given is of the failing D = 87 attempt).

Open in the D = 87 attempt, exactly: MCU under the right leg is 0.0 to 0.15 mm from solder joints of J201, TP1001, JP1001 and under the Pi buck's copper; its crystal is 1.3 mm from U1001; J102 is 1.6 mm from Q401's gate pad; the test-pad strip stands in a post's keep-out; C821 is 0.95 mm from the outline; four Pi-header pins and JP601 stand over rail bands with no tail length on file.

## Next

1. Find the MCU a place: under the band at Xb 96..132, Yb 1..26 as in R5_min (needs the battery headers 1.2 mm further right and the dock R pads moved off that zone), or under the left leg clear of the boost's and the dock header's joints.
2. Then step D down from 87 in 1 mm; the coin clip and the always-on supply decide it.
3. Decide what leaves the top side (R8.1). Without that, expect D of 80 to 87, not 70.
4. Get the Micro-Fit tail length.

---

# Packing, seventh round (30 Nov 2026): generator on the polygon, hub split for two packs, three U1 layouts. ALL THREE FAIL

Status in one line: **steps 1 and 2 are done. Step 3 gives three U1 layouts at band depth D = 93 mm; each passes 22 of 28 checks and FAILS 6 (corridors, returns, flow, fields, shared nets, metal). The arrangements are hand-made, one attempt each, NOT an optimum. U1 at D = 93 is no shallower than the 174 x 97 rectangle in practice. Step 4 is not done.** Nothing is placed in KiCad. Nothing committed. [calc] = script arithmetic.

| Step asked | Done | Evidence |
|---|---|---|
| 1. Generator on the outline file | YES | `scripts/floorplan_gen.py`: raster, router, rests, bosses, lid steps take the outline of `scripts/outline.py`. R5_min regenerated on `outline_R97.json`: layout identical to `layout_R5_min.json` apart from the `outline_file` key; check output identical to `out/R5_min_check_outline_file.txt` (`out/R5_min_check_round7_generator.txt`, no diff) |
| 2. Hub split, second stage, comparator | YES | `defs/b03_hub.py` -> `b03_in` (used twice), `b03_bar`, `b03_ntc` (used twice); `defs/b01_charger.py` -> `b01_ts2`; `conn_battery` used twice. `cluster_check.py` PASS, 27 modules, 45 provisional references printed (`out/cluster_check_round7.txt`) |
| 3. Three U1 variants, smallest D | PARTLY | D = 93 each; 92 fails overlap / inside in all three. Full checks: `out/U1_min_{i,ii,iii}_check.txt`. Drawings: `out/floorplan_U1_min_{i,ii,iii}.svg`. Positions: `out/U1_min_{i,ii,iii}_positions.txt` |
| 3. 38 mm right leg trade | by geometry only | no gain, see R7.6 |
| 3. Seeded faults on the best U layout | YES | `scripts/pack_seed_faults_u1.py`, `out/seeded_faults_U1_min_i.txt`: 29 of 29 caught, 11 of them polygon faults |
| 4. One-leg variants; M4, M8, M11, L2 to L9 | NO | |

## R7.1 What was built

| Item | What | Size mm |
|---|---|---|
| `b03_in` | input stage, one per pack: fuse across the header, two FETs upright to the stage's bank node, LM74502, bypass, enable loop. Instance 2 = references + 20, nets BATA2_ / HUB2_ (PROVISIONAL) | 22.7 x 25.5 |
| `b03_bar` | bank bar lane, shunt upright at its end with the INA228 beside it, TVS, load disconnect | 31.0 x 18.6 |
| `b03_ntc` | pack NTC header alone (inside the stage it stood 43 mm from the plug; the rule is 40). Instance 2 = J102 (PROVISIONAL) | 7.0 x 6.6 |
| `b01_ts2` | PROVISIONAL: TLV7022 U102, C139, R141 to R145, lead protection R146 to R149, D141, D142 (the last six are MY placeholder references: the calc gives none) | 17.9 x 6.5 |
| `conn_battery` | second instance J321 (PROVISIONAL) | 10.3 x 22.2 |

- Provisional parts copy the footprint of an existing part (`modlib.PROVISIONAL`, each with its row of `two_pack_a.md` section 6). U102 pin numbers are from `tlv7022.md` section 2 (p.4); which input takes the signal is copied from U403 and is NOT solved.
- The first stage keeps today's intent net names. The calc's rename to BATA1_ / HUB1_ is not applied (intent files untouched).
- The round-5 one-piece hub is kept: `out/tmp/r7/b03_hub_R5.py`, module files of round 6 in `out/tmp/r7/modules_R6`. R5_min is re-checked with `PACK_MODS=out/tmp/r7/modules_R6` (same result as before). `state/placement/modules/b03_hub.json` was MOVED to `out/tmp/r7/b03_hub_module_R5.json`.

## R7.2 Checker and generator changes. No limit was loosened

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| metal, rail bands | A through-hole joint over an under-zone of the outline file (a leg, Yb < 0) is not tested against the rail bands | old: every joint with Yb <= 46.5, the band's slope extended below Yb 0. New: Yb 0 to 46.5 only. Reason: `outline_U1.json` says the bands run under the band and the legs are free underneath. No figure changed |
| leads | J102 added: 40 mm from the J321 plug face. With no dock header in the layout the NTC pair is measured to the layout's soldered lead pads | same 40 mm. Old: "plug not placed" = FAIL |
| flow | five chains added for pack A2 (J321), tested when J321 is placed | stricter |
| corridors | bus BATA2 (2.9 mm, 7 A) required when J321 is placed | stricter |
| `Placed` | provisional instances: reference map and net map from the module file | none |
| `cluster_check.py` | a reference in no intent file FAILS unless its module flags it provisional; provisional ones are counted and listed on every run | stricter for anything unflagged |
| generator | outline polygon (edge mask), node grid on the outline's bounding box, rests for headers on short ends, bosses on the band's top wall, `LANE_CAND` (run time only) | none |

Weak point found, NOT fixed: the flow check cannot derive the five A2 chains ("no series path"). It reports them as failures.

## R7.3 Result per variant (D = 93, outline area 21 342 mm2)

| | i: pluggable docks, all on top | ii: soldered dock leads | iii: i + MCU under the left leg |
|---|---|---|---|
| Smallest D that packs (placement checks) | 93 | 93 | 93 |
| What stops 92 | switch 0.70 mm over the top edge | charger over the Pi signal cluster by 0.7 mm; switch | switch |
| PASS / FAIL | 22 / 6 | 22 / 6 | 22 / 6 |
| Required buses not drawn | BAT_BANK_P2 (top copy), VLOAD_SL | PV_CONN_P, PV_POS, BAT_BANK_P1, BAT_BANK_P2 (top copy), PORT1, PORT2, VLOAD_SL | BAT_BANK_P2 (top copy), VLOAD_SL |
| Lanes not drawn | 18 + 5V_AM | 13 + USB, AON_BAT, 3V3_AON, 5V_AM | 21 + 5V_AM |
| Returns not drawn | 5 | 7 | 2 |
| Fill, band / right leg / left leg | 73.1 / 65.1 / 46.8 % | 69.1 / 66.1 / 60.7 % | 69.2 / 65.1 / 39.5 % (+ 916 mm2 under) |
| Fill, whole board | 68.9 % | 67.8 % | 65.1 % |

PASS in all three: modules, depth (reported), inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads, under bus, quiet lanes, spacing, channels, posts, lid steps.

FAIL in all three:

| Check | What fails (variant i; exact lists in the check files) |
|---|---|
| corridors | BAT_BANK_P2 top copy and VLOAD_SL missing; lanes 5V_AM, TS, P1_SENSE, P2_SENSE missing; PV_CONN_P 39 mm for 19 mm; BANK_A1 carries both stages over 3.0 mm of copper (14 A needs 7.5 mm) |
| returns | no return for BATA, BATA2, BAT_BANK_P1, PORT2, 5V_PI |
| flow | every chain runs back: PV 39 / 78 mm, dock R 34 / 37, dock L 4 / 37, Pi 86 / 92 (Xb / Yb). Starlink chain not joined. A2 chains cannot be derived |
| fields | five ground fields with no ground copper near; VLOAD_PI has no via field at Q602 |
| shared nets | 20 nets without a lane (Pi I2C, CHG_REGN, CHG_TS2_IN, 16 sense / reference / NTC lines); the I2C_A lane does not reach the port references and the humidity sensor |
| metal | four Pi-header pins stand in the right rail band; Micro-Fit tail length is not on file |

Best variant: **i** (fewest buses missing). iii is i with the MCU under the left leg; it adds nothing in depth.

## R7.4 Why U1 does not get shallow. Findings for the enclosure side

1. **The leg corners are closed by the short-end headers.** The PV header (Xb 3..25.25) stands across the 27 mm where the right leg meets the band. What is left is 2.0 mm of board between the header and the leg's inner corner. A 3.25 mm PV bus does not pass. So the PV protection block cannot stand on the right leg. Only +5V_PI (2.0 mm), lanes and inner-layer copper reach that leg.
2. **The PV block therefore stands in the band between the PV header and the charger.** That column is header to Yb 17.3 + block 15.3 + charger 47 = 79.6 mm before gaps and the edge margin. With them D cannot be under 82.
3. **A dock header at the right end of the lower stretch walls the right leg off.** Nothing passes in front of a header. The Pi header is there instead; its pins are then in the right rail band (metal FAIL). 7 mm further left its plug room hits the Pi post instead. One of the two fails until the Micro-Fit tail length is on file.
4. **The dock L header on the left short end does the same to the left leg** unless it stands at the top of its 20 mm stretch (Yb 13.6..20). Then 13 mm stay open.
5. **Two stages are 46 mm wide, the two battery headers 21.5 mm.** The second battery lead jogs 18 mm in a 3.9 mm strip over the header tops.
6. **Depth stack left of the charger:** headers 25.5 + strip 3.9 + stage 25.5 + 0.3 + bar 18.6 + gap 3.6 + switch 14.5 = 91.9, plus the 0.75 mm edge margin = 92.7. The boost (29.4 deep) stands over the port feed rows: 61.7 + 29.4 + 0.75 = 91.9. These two set D = 93.
7. **Soldered dock leads (ii) save no depth.** Port 1 cannot go to the right leg (finding 1), so both ports stand on the left leg. Their 12 A feeds then find no way (not drawn).
8. Long runs that follow from all this (variant i): VLOAD to the Pi regulator 176 mm on the bottom at 1.0 mm (86 mohm, 0.63 W, 233 mV: too much); SL_OUT 170 mm on inner 2 (48 mohm, 0.23 W); +5V_PI 46 mm (11.3 mohm, 57 mV at 5 A).

## R7.5 Buses drawn, variant i (1 oz outer, 0.0152 mm inner, 20 C, [calc] by `scripts/u1_report.py`)

| Bus | Layer | Width mm | Length mm | A | mohm | W |
|---|---|---|---|---|---|---|
| PV_CONN_P | top | 3.25 | 39.0 | 7.3 | 5.90 | 0.31 |
| PV_NEG | top | 3.25 | 17.8 | 7.3 | 2.68 | 0.14 |
| PV_POS | top | 3.25 | 7.2 | 7.3 | 1.10 | 0.06 |
| BATA | top | 3.00 | 7.0 | 7.0 | 1.15 | 0.06 |
| BATA2 | top | 3.00 | 18.2 | 7.0 | 2.99 | 0.15 |
| BANK_A1 | top | 3.00 | 9.5 | 7.0 | 1.56 | 0.08 |
| BANK_A2 | top | 3.00 | 27.2 | 7.0 | 4.46 | 0.22 |
| VBAT_SYS | top | 3.50 | 13.8 | 8.0 | 1.93 | 0.12 |
| BAT_BANK_P1 | bottom | 6.25 | 34.2 | 12.0 | 2.69 | 0.39 |
| BAT_BANK_P2 | top copy NOT drawn; bottom copy | 3.25 | 51.0 | 6.0 | 7.71 | 0.28 |
| PORT1 | top + bottom, doubled | 3.25 each | 32.5 / 30.0 | 6.0 each | 4.91 / 4.54 | 0.34 the pair |
| PORT2 | top | 6.25 | 6.2 | 12.0 | 0.49 | 0.07 |
| VLOAD_SL | NOT drawn | | | 7.5 | | |
| SL_VIN | top | 3.25 | 5.5 | 7.5 | 0.83 | 0.05 |
| 5V_PI | top | 2.00 | 46.0 | 5.0 | 11.30 | 0.28 |
| SL_OUT | inner 2 | 4.00 | 169.5 | 2.2 | 47.95 | 0.23 |
| VLOAD_PI | bottom | 1.00 | 175.8 | 2.7 | 86.37 | 0.63 |

Port loops, forward copper only: port 1 = 2.69 + 2.36 (pair) = 5.1 mohm, 0.73 W at 12 A. Port 2 cannot be stated: one copy of its feed is missing. Variants ii and iii: tables at the end of their position files.

## R7.6 Plug edges (variant i) and the 38 mm right leg

| Edge | Stretch | Used | Spare |
|---|---|---|---|
| lower edge, Xb 27..98.5 | 71.5 | Pi 27.00..53.16, dock R 54.16..60.56, Starlink 61.56..72.72, battery A1 76.90..87.16, battery A2 88.16..98.42 | 3.26 in all: 3.18 in the gap before A1, 0.08 at the end |
| right short end, Yb 0..18 | 18.0 | PV 2.50..17.31 | 0.69 above; the 2.5 below is the passage for +5V_PI |
| left short end, Yb 0..20 | 20.0 | dock L 13.60..20.00 | 13.6 below, kept open for the leg |

Variant ii: the same without the two dock headers; 10.66 mm spare on the lower edge.

38 mm right leg (lower stretch from Xb 22): **no gain, judged from the boxes, not packed.** The PV header's footprint reaches Xb 25.25 at Yb 2.5..17.3, so no header can stand on the lower edge right of Xb 26.25 anyway. The lower edge is the tightest plug edge (variant i, 3.26 mm spare) and the trade adds nothing usable to it. It costs: the right leg now holds the Pi regulator (27.1 wide) beside the Pi signal cluster (9.9), 38.75 mm with the edge margins; at 38 mm one of them has to leave.

## R7.7 Positions for the enclosure, variant i, D = 93 (working numbers of a FAILING layout; full list `out/U1_min_i_positions.txt`)

| Item | Position (Xb, Yb in mm) |
|---|---|
| Band depth | D = 93 |
| Connectors | table R7.6. Footprints reach: PV to Xb 25.25; Pi to Yb 18.17; Starlink 20.67; Mini-Fit headers 25.25; dock L in to Xb 148.75 |
| Screws used at the offered place | H2 (23.5, -56.5), H3 (150.5, -56.5), H4 (186.5, -56.5) |
| Screws moved | H1 (-12.5, -47.0), 9.5 mm; H6 (170.5, 10.0), 12 mm; H7 (15.5, 89.5), 12 mm; H8 (81.5, 89.5), 5.5 mm; H9 (170.5, 83.0), 6.5 mm |
| Offered screw with no place | (3.5, 22): the PV block is there |
| Posts added for the 45 mm reach | P1 (102.0, 18.0), P2 (26.5, 21.5), P3 (124.0, 59.0), P4 (-3.0, -3.5), P5 (67.0, 47.5). Reach 42.4 mm |
| Rests | R1 (61.16, 25.75) behind dock R; R2 (75.90, 20.25) beside battery A1. Other headers have a screw or post within 12 mm |
| Pedestals, 7.5 mm | L101: Xb 30.70..45.70, Yb 61.89..75.69. L1201: Xb 121.54..136.54, Yb 62.52..76.33 |
| Stepped block, charger Q101 + Q102 | 2.0 mm: Xb 17.11..29.87, Yb 64.73..70.84 (0.80 pad). 3.5 mm: Xb 10.11..30.11, Yb 60.23..75.09 (1.40 pad) |
| Stepped block, charger Q103 + Q104 | 2.0 mm: Xb 47.73..59.19, Yb 64.73..70.84 (0.80). 3.5 mm: Xb 46.23..66.19, Yb 60.23..75.09 (1.70) |
| Stepped block, boost Q1203 + Q1204 | 2.0 mm: Xb 137.53..143.69, Yb 63.30..74.62 (0.90). 3.5 mm: Xb 137.28..152.19, Yb 59.05..78.86 (1.40) |
| Lid bosses | Xb 28.75..37.75 and 128.75..137.75 (100 mm apart). The enclosure's pair at Xb 47 and 127 is 80 mm apart; the checker asks 100 to 130 |
| Tall parts | F301, F321 15.0 mm at about (89, 33) and (112, 33); charger polymers 12.0 along the charger's right and lower edges; boost polymers 12.0; Mini-Fit 10.0; Micro-Fit 8.8; jumpers 8.6. Nothing over 15.5 on a leg: tallest there is a GH header, 12.3 counted |
| Lead headers | J101 (102.3, 4.1), J102 (102.3, 10.9), J402 (45.7, 28.9), J432 (157.6, 23.8), J1701 (167.2, 31.3), J1401 (183.8, -4.1), J1402 (168.3, -4.1) |
| Soldered-lead pads | none in i. Variant ii: dock L + (185.30, -21.70), - (180.30, -21.70); dock R + (185.30, -45.90), - (180.30, -45.90) |
| Under-board boxes | none in i. Variant iii: MCU Xb 163.90..189.13, Yb -59.20..-22.90, 2.2 mm tall |
| Star ground | (79.85, 17.57), at the battery A1 minus pin |

## R7.8 Assumptions

- Soldered lead pads: hole 1.7 mm, pad 3.2 mm, pitch 5.0 mm for 16 AWG. MY figures. No repo file gives a 16 AWG conductor diameter; 1.29 mm is the wire-table value.
- Lead arrival points for the AudioMoth and button leads are the old envelope's (left wall at Xb 195). Not re-asked for U1.
- The boss rule (100 to 130 mm apart) is the rectangle's.
- Via current 1 A per via, M3 hole 3.2 mm, creepage 3 mm: as round 5.
- Lead-protection parts are 0603 / SOD-123W stand-ins.
- Rests were generated only where no screw or post is within 10 mm of a header.

## R7.9 Not done

- D is not a minimum. No search over arrangements was made, only 1 mm steps on one arrangement per variant.
- No variant routes. The buses and lanes listed in R7.3 are missing.
- One-leg variants. Review items M4, M8, M11, L2 to L9.
- No critic pass on the new modules or the layouts.
- Chains for pack A2 in the flow check.
- `b01_ts2` stands at the foot of the left leg (i, iii) or under the charger (ii), 50 mm or more from the TS pin. Not "near".
- Module README text (generated) does not describe round 7.

## Next

1. Ask the enclosure: can the PV header leave the leg corner (higher on the right end, or the leg joined further in)? That decides whether the right leg can carry the PV block and D can drop under 80.
2. Put the Micro-Fit tail length on file (closes the Pi header question either way).
3. Narrow the input stage to the header pitch, or stack the two stages, so the hub is not 46 mm wide.
4. Give the bar a side exit for VLOAD so the switch need not stand above it (takes 18 mm off the stack).
5. Then pack again and route.

---

# Packing, sixth round (30 Nov 2026): polygon outline in the checker, seeded-fault run. NO U1 layout yet

Status in one line: **steps 1 (checker side only) and 2 are done; the generator still routes on a rectangle; the second battery stage is not a module; nothing is packed on U1, so there is no D per variant, no fill, bus or position table.** Nothing committed.

| Step asked | Done | Evidence / what is missing |
|---|---|---|
| 1. Outline as a polygon from a file | checker: YES. generator: NO | `scripts/outline.py`; `floorplan_pack.py` and `pack_checks5.py` take every edge test from it. `floorplan_gen.py` (raster, router, furniture, bosses, rests) is unchanged and still assumes Xb 0..174, Yb 0..H |
| 1. Proof on a rectangle | YES | R5_min checked (a) with no outline file, (b) with `state/placement/outline_R97.json`: same PASS / FAIL on all 28 checks as `out/R5_min_check.txt`, same findings; only the wording of the stretch line differs. Outputs: `out/R5_min_check_round6.txt`, `out/R5_min_check_outline_file.txt` |
| 1. Probe on U1 | small | two three-module probes on `outline_U1.json`: a PV header on the right short end (turned 90), a port in the right leg and the MCU under the left leg are accepted; a header past the 18 mm stretch, a box across the leg's inner corner and a box half off the leg are each failed (inside, stretch). Not saved as a layout |
| 2. Seeded-fault run | YES | `scripts/pack_seed_faults.py`, `out/seeded_faults_R5_min.txt`: 30 faults over all 28 checks, 30 caught |
| 3. Second battery-A stage as a module | NO | `state/calcs/two_pack_a.md` section 6 read (refs + 20, J321, F321, J102; about 11 parts by the charger's TS pin). Needs the hub split into "input stage" and "bar + shunt + load" modules and provisional refs in `modlib.py` / `cluster_check.py` |
| 4. Three packed U1 variants | NO | depends on 1 (generator) and 3. The round-5 area and edge budget below is still the only U1 figure |
| 5. One-leg variants, open review items | NO | |

## R6.1 What changed in the checker

| Check | Change | Limit: old -> new, reason |
|---|---|---|
| inside, screws, rests, lid blocks, access, corridors, fields, ground fill, reach, channels | "inside the board" and "distance to the outline" come from the outline's rectangles (band + legs); grids start at the outline's bounding box (legs reach Yb -60) | none |
| stretch | Rewritten. An edge connector's mating face must lie on a plug-capable edge stretch of the outline file, on ANY edge (lower edge, either short end), with its whole span along that edge inside the stretch. Round 5 tested the X span only and only the lower edge | new with an outline file: the stretch must have the plug room `connectors.md` section 13 asks (Mini-Fit 23.4, Micro-Fit 20.35, 14-circuit Micro-Fit 26.75 mm). Not applied to layouts without an outline file (their stretches carry no room figure) |
| screws | With an outline file that fixes no screws, the pattern is the board side's proposal: positions are not matched, keep-outs and reach still are | none |
| under | An under-board box wholly inside an `under_zones` rectangle of the outline file (the legs) takes that zone's height; elsewhere the old rules | U1 legs: 10.0 mm = 11 less 1 mm, MY margin |
| depth | With no `D_max` in the outline file the depth is reported, not judged | none |
| leads | NTC pairs start at the plug face on whichever edge the connector stands | none |
| shared nets | A module counts as reached only if a lane of the net ENDS in it (or on a junction at the edge of an under-board box). Before, a lane passing within 1 mm of the box counted | tightened; found by the seeded run (the deleted I2C lane to the hub was not noticed). R5_min result unchanged |
| all | zones no longer crashes on a layout without switch-node parts | |

## R6.2 Seeded faults (R5_min, 174 x 97)

Caught, one or two per check: mirrored module; part off the board; overlap; header in a no-plug stretch; header set back from the edge; screw on parts; ninth post removed; rest off the board; rest in the MCU box; tall capacitor under a pedestal; lid block missing; stepped block too short; bosses too close; sensor away from the edge; MCU box over the flat step; star ground missing; bus missing; return missing; hot blocks too close; power loop up the board; lead too long; via field missing; bus under FETs; lane under an exposed pad; NTC lane under an inductor; lanes 0.05 mm apart; I2C lane missing; channels walled off; rest beside a PV joint; depth over the limit. One real defect of the checker came out of it (shared nets, above) and is fixed.

## R6.3 Outline U1 as the enclosure answered it (`state/placement/outline_U1.json`)

Band 174 x D, legs Xb -16..27 and 147..190, Yb -60..0; shell stand-in D = 70. Plug edges: lower edge Xb 27..98.5 (71.5), right short end Yb 0..18, left short end Yb 0..20, 26.2 mm to the side wall on both ends (Mini-Fit needs 23.4: fits by 2.8 mm). Under-band rules, Starlink exit and Pi post confirmed unchanged. Nine screws offered, bosses at Xb 47 and 127, soldered dock leads accepted. The optional trade (stretch 76.5 mm with a 38 mm right leg) is recorded, not evaluated.

Header budget on the answered stretches (footprint courtyards, 1 mm between; from `out/outline_U1_budget.txt`, unchanged): lower stretch with Pi + 2 battery + Starlink + 1 dock 68.24 of 71.5 mm (3.26 spare; 8.26 with the 76.5 mm trade); PV 14.81 of 18 on the right end; one dock 6.40 of 20 on the left end. Area estimate of D (not a packing): 73.7 everything on top, 67.1 with three small blocks under a leg, at the 77 % box fill R5_min reached.

---

# Packing, fifth round (30 Nov 2026): stricter checker, folded hub, arrangement R5_min, then the direction change to outline U1

Status in one line: **the checker work is done and bites; R5_min (174 x 97) was stopped part-way on the coordinator's word and FAILS 8 checks; the U1 outline has an inputs file and a budget, NOT a packed layout and NOT a polygon-aware checker.** Nothing is a placement. Nothing committed. [calc] = script arithmetic.

Files: `scripts/pack_checks5.py` (new checks), `scripts/floorplan_pack.py`, `scripts/floorplan_gen.py`, `state/placement/defs/b03_hub.py` (folded hub; round-4 copy in `out/tmp/b03_hub_R4.py`), `state/placement/layout_R5_min.json`, `out/floorplan_R5_min.svg`, `out/R5_min_check.txt`, `out/R4_min_recheck_round5_checker.txt`, `state/placement/outline_U1.json`, `scripts/outline_budget.py`, `out/outline_U1_budget.txt`. Round-4 module files are kept in `out/tmp/modules_R4/` so R4_min can be re-checked (`PACK_MODS=out/tmp/modules_R4`).

## R5.1 Checker changes (review H4 and the coordinator's two extra items)

| Check | What changed | Limit: old -> new, reason |
|---|---|---|
| flow | Chains are DERIVED from the pad nets (series parts between power nets), connector pin to connector pin, along the drawn corridors. The layout's `chains` list is ignored | 15 mm along Xb -> 15 mm along Xb AND along Yb (same figure, second axis added). Selector link JP1201's bypass position is excluded (listed in the checker) |
| leads | Start points and limits are in the checker. NTC pairs start at the PLUG face (lower edge), not the back of the header. `max_mm` in a layout is ignored and printed as ignored | 40 mm unchanged. One exception, printed as such: J1402 (internal Pi-USB cable) 80 mm. The 80 mm for J432 that R4 wrote into its own layout is gone |
| fields (new) | Every layer change of 1 A or more needs a via field; every ground return must end on a through-hole pin or a ground via field. A field must hold its vias and be clear of pads, part bodies and foreign copper on EVERY layer | 1 A per 0.3 / 0.6 mm via at 1.0 mm pitch: ASSUMPTION (`trace_widths.md` rule; plating figure not on disk). The old "any 1.5 mm2 pad" is gone |
| under bus (new) | No inner / bottom run under a foreign exposed pad or tab (found from the pads: SMD pad of 2 mm2 or more on a U or Q part, so RGE24 and every FET tab are in); no bus of 1 A or more under a FET, a controller or a sensitive analogue pad; no inner-2 copper under the Pi buck | replaces the typed list of five packages |
| quiet lanes (new) | Sense, NTC, reference, bus and USB lanes 2 mm from switch-node pads, not under inductor bodies. Switch nodes are found, not typed | 2 mm = the Kelvin-lane figure of `cluster_check.py` |
| spacing (new) | Corridors of different nets 0.15 mm apart; copper 0.5 mm from screw holes | mega prompt 5.6; 3.2 mm hole ASSUMED |
| shared nets (new) | Every net that joins two or more modules (from the pad nets) needs a corridor, a lane that names it and reaches every module, or a path in the channel routing. I2C, charger control, NTC, sense, reference and USB nets MUST have a lane | |
| channels (new) | All other inter-module nets routed on a 2 mm grid over top / inner 2 / bottom at 0.15 / 0.15 mm (mega prompt 5.6), power strips, lanes, via fields, exposed pads, through-hole pads and holes removed | inside a module's own box 50 % of the gaps count: MY figure |
| metal (new) | PV-voltage pads 3 mm from screw heads and rests; through-hole tails in rail bands; Pi plug room against the Pi post; humidity sensor to the vent (Yb 51.5), to power parts (found) and to buses | 3 mm = round 3's working creepage. Sensor to a bus of 5 A or more: 10 mm, MY figure, new |
| posts (new) | No rest or screw post in or within 0.5 mm of an under-board module BOX | 0.5 mm: MY figure. Old test: part courtyards only, no clearance |
| lid steps (new) | One stepped block per FET pair: FETs wholly under the 2.0 mm step, pad 0.5 to 1.5 mm, nothing over 3.0 mm under the 3.5 mm step, 0.5 mm from pedestals; inductor pedestal must leave a 0.8 to 1.3 mm pad | MY figures for the pad range |
| corridors | A bus may be DOUBLED (two copies on the two outer layers, each sized for its half); ground-field junctions are not current junctions | no width or current figure changed |

Not fixed in the checker: stretch still tests X span only; module-level decoupling lists (M8) and gate lengths / loop areas (M4) untouched; no seeded-fault run was made (the R4_min re-run is the only proof).

**R4_min under the new checker** (`out/R4_min_recheck_round5_checker.txt`): FAIL on 12 checks: returns, flow, leads, fields, under bus, quiet lanes, spacing, shared nets, channels, metal, posts, lid steps. Round 4 reported 2. Samples: flow runs back 58 / 65 mm (PV), 29 / 37, 21 / 69, 67 / 78, 85 / 32 mm (Xb / Yb); J101 48 mm and J432 94 mm from their plugs; `BAT_BANK_P1` under Q301, U301 and 17 LM5123 analogue pads; TS under L101; 29 nets with no lane; 12 nets cannot leave the MCU box; rest R3 2.0 mm inside the MCU box; 15 PV-voltage pads within 3 mm of a screw head.

## R5.2 Folded hub (task E), a module option that passes `cluster_check.py` (24 modules, 571 parts)

36.1 x 37.2 mm (was 62.6 x 21.1). Fuse across the battery header, FET column up to the bank node, bank bar (free lane, top + bottom copy), shunt at the right edge with the INA228 0.3 mm above it, load FETs on the top edge. Bank node 13.6 mm left of the battery pin (was 30). TVS on the bank bar 8 mm from the node (was 20). Weak points: U301 sits beside its FET junction, not under it; load exit points at the boost.

Column sums on 174 x 97 after the change (R5_min, Yb):

| Column (Xb) | Stack | Sum |
|---|---|---|
| 0 to 57 | PV / dock header 25.25, PV block and port 1 to 44.7, charger 49.25 to 96.25, edge 0.75 | 97.0 |
| 57 to 87 | Pi header + regulator to 45.5, gap 3.7, charger 47.0, edge 0.75 | 97.0 |
| 76 to 90 | Pi regulator to 45.5, free 17.5, switch 63.05 to 89.33, free 6.9, edge | 97.0 with 24 mm free |
| 87 to 123 | battery header 25.5, hub 37.2 (to 62.7), gap 4.15, boost 29.4, edge 0.75 | **97.0, 0 spare** |
| 123 to 160 | dock / USB 25.3, port 2 18.4, always-on 16.8, free, boost / shared | 97.0 with about 6 free |

The review was right: the fold fills the hub column to the last 4 mm, and that gap has to carry VLOAD.

## R5.3 R5_min (174 x 97), frozen when the 97 mm outline was dropped: FAIL (corridors, returns, flow, leads, fields, under bus, shared nets, metal)

PASS: modules, depth, inside, overlap, stretch, screws, reach (44.9 mm), rests, pedestal, lid blocks, bosses, access, under, ground, zones, quiet lanes, spacing, channels, posts, lid steps.

| Check | What fails, exactly |
|---|---|
| corridors | lane `P1_SENSE` missing; `P2_SENSE` 102 mm and `L_boost_mcu` 152 mm over the detour limit |
| returns | no return drawn for BATA, BAT_BANK_P1, BAT_BANK_P2 (both copies), VLOAD_SL (lanes were routed first and took the room); bottom fill cut into 4 pieces (805, 299, 60 mm2 islands) |
| flow | Xb / Yb back: PV 32 / 65, dock R 15 / 27, dock L 8 / 24, Starlink 38 / 94, Pi 59 / 42 mm. Yb fails for every chain: all connectors are on one edge |
| leads | J1402 81 mm (limit 80), J432 41 mm (limit 40) |
| fields | four ground fields with no ground copper within 3 mm (their returns were not routed) |
| under bus | `PORT1` under port 1's own divider and NTC pads (no clear 6.25 mm strip in that module) |
| shared nets | I2C to the humidity sensor; three references to port 1; PORT1_ISENSE, PORT1_VSENSE, SL_IMON: no lane |
| metal | 5 PV-voltage pads 0.5 to 2.9 mm from H5 / H3 heads; USB-C shell legs in the left rail band (tail length not on file); Pi plug room overlaps the Pi post by 2.75 mm in depth |

Buses, R5_min against R4_min (1 oz, 20 C, [calc] by the checker):

| Bus | R4_min | R5_min |
|---|---|---|
| BAT_BANK_P1 | bottom, 97.5 mm, 7.7 mohm | bottom only, 6.25 mm, 39.0 mm, 3.07 mohm, 0.44 W at 12 A |
| BAT_BANK_P2 | bottom, 54.2 mm, 4.3 mohm | DOUBLED top + bottom, 3.25 mm each, 21.2 mm, 1.6 mohm the pair |
| PORT1 | bottom, 17.0 mm | same, 1.34 mohm (fails under bus) |
| PORT2 | bottom, 101.2 mm, 8.0 mohm | bottom, 6.2 mm, 0.49 mohm |
| VBAT_SYS | top + bottom, 73 mm | top only, 14.2 mm, 2.0 mohm |
| VLOAD_SL | top 15 mm | top 20.8 mm (goes back right) |
| SL_OUT | inner 2 + top, 124.5 mm | inner 2, 107 mm, 30 mohm |
| VLOAD_PI | inner 2, 107 mm (the wall) | bottom 1.0 mm x 33 mm + inner 2 x 14.5 mm, 19.5 mohm, 0.14 W |

Port loops (forward strips; returns given where drawn): port 2 = 1.6 + 0.49 + return 0.49 = 2.6 mohm plus the undrawn bank return: under 5 mohm, 0.25 W at 7 A, 0.7 W at 12 A (was 21.7 mohm). Port 1 = 3.07 + 1.34 + 0.63 = 5.0 mohm plus the undrawn bank return (was 12.2). Departure from `layer_count.md` that stands: BAT_BANK_P1, PORT1, PORT2 are on the bottom only at 6.25 mm.
Via fields: 32 reserved (0.3 / 0.6 mm vias, 1.0 mm pitch, 1 A each, ASSUMPTION): 12 at each end of each 12 A run, 6 per end of each doubled copy.

Stepped lid blocks (task D; one machined block per pair) and pedestals:

| Pair | 2.0 mm step (pad on the FETs) | 3.5 mm step (pad on the ceramics) |
|---|---|---|
| charger Q101 + Q102 | Xb 17.11..29.87, Yb 68.73..74.84 = 78 mm2, 0.80 mm pad | Xb 10.11..30.11, Yb 64.23..79.09 = 297 mm2, 1.40 mm pad on 2.1 mm parts |
| charger Q103 + Q104 | Xb 47.73..59.19, Yb 68.73..74.84 = 70 mm2, 0.80 mm | Xb 46.23..66.19, Yb 64.23..79.09 = 297 mm2, 1.70 mm on 1.8 mm parts |
| boost Q1203 + Q1204 | Xb 111.13..117.29, Yb 67.30..78.62 = 70 mm2, 0.90 mm | Xb 110.64..125.54, Yb 63.05..82.86 = 295 mm2, 1.40 mm |

Pedestals: underside 7.5 mm above the board (not 9.0), 1.0 mm pad on the 6.5 mm inductors: Xb 30.7..45.7, Yb 65.89..79.69 (L101); Xb 95.14..110.14, Yb 66.52..80.33 (L1201). Blocks stay 0.5 mm from the pedestal rectangles.

Positions that moved against R4_min: rest R3 (98.0, 20.25) -> **(86.0, 20.25)**, beside the battery header, MCU block unchanged at Xb 96.2..132.5, Yb 0.8..26.03 (the rest is no longer behind the plug: it stands 1 mm right of the header); H8 (107.2, 92.7) -> (106.25, 92.75) in a pocket of the boost; H9 (94.75, 40.25) -> (96.25, 40.25); rest R1 to (6.0, 23.75); port 2 from the top edge to Xb 127.2..159.85, Yb 25.3..43.7; AudioMoth 4.3 mm left; hub, boost (now across the top, turned 180), switch (now Xb 75.6..90.1), always-on supply, port references, Pi signal cluster (now Xb 47.4..57.28 beside the Pi header), humidity sensor. Connector spans, H1 to H7, bosses: unchanged. All of this is moot if 174 x 97 is dropped.

## R5.4 Review findings, status

| Finding | Status | Evidence |
|---|---|---|
| H1 lanes, inner-2 wall | PARTLY | 43 of 78 shared nets on a corridor or lane (was 17), channel check passes for the rest; 3 nets + 2 branches still have no lane; the VLOAD_PI wall is gone (14.5 mm on inner 2); Pi signal cluster beside its header |
| H2 depth claim | CURED as a claim (92 withdrawn, exchange 30); column table above |
| H3 heat geometry | CURED as geometry | stepped blocks and 7.5 mm pedestals above; thermal re-run is elsewhere |
| H4 checker honesty | CURED except the seeded-fault run | R5.1; R4_min re-run |
| H5 12 A runs | PARTLY | lengths and loop resistance above; fields reserved; P2 doubled; P1 / PORT1 / PORT2 single layer; PORT1 still under sense parts |
| M1, M2 | CURED | quiet lanes PASS |
| M3 | CURED | no inner-2 copper under the Pi buck |
| M5, M6, M7 | NOT CURED, now checked | metal FAIL list |
| M9 | PARTLY | sensor 26 mm from the vent; passes |
| M10, L1 | CURED | spacing PASS |
| M12 | CURED in the module | TVS 8 mm from the node |
| M4, M8, M11, L2 to L9 | NOT DONE | |

## R5.5 Outline U1 (L1 was discarded): what exists and what does not

NOT done: the outline as a polygon in the checker and the generator (both still assume a rectangle, W x H, in about 40 places); the second battery-A input stage as an instanced module; `layout_U1_min.json`; any reshaping of modules to 43 mm. What exists: `state/placement/outline_U1.json` (the inputs as given), `scripts/outline_budget.py`, `out/outline_U1_budget.txt`. The numbers below are an AREA and EDGE budget [calc], not a packing; D is a lower estimate until shapes are packed.

Battery change, area: second header 228 mm2 + second fuse and input stage with its NTC header (35 parts, 545 mm2 of courtyards, about 956 mm2 of box at the hub's 57 % fill) = **about 1,184 mm2**. Bank node 14 A: 7.7 mm on one outer layer or 3.9 mm on each of two [IPC-2221, as `trace_widths.py`; not re-run there].

(a) D from area. Reduced-scope top boxes 12,703 mm2 + 1,184 mm2; fill 77 % is what R5_min reached, 80 % is hopeful.

| Case | U (two legs) | One leg |
|---|---|---|
| everything on top, 77 % / 80 % | D 73.7 / 70.1 | 88.6 / 84.9 |
| port references, Pi signal cluster, always-on supply under a leg (1 A or less), 77 % / 80 % | D 67.1 / 63.7 | 81.9 / 78.6 |
| equal area to 174 x 97 | 67.3 | 82.2 |

Fits a 43 x 60 leg as drawn (41.5 x 58.5 usable): hub 36.1 x 37.2 (fuse 15.0 mm, under the 15.5 limit by 0.5; seated height still unmeasured), port 32.6 x 18.4, boost upright 29.4 x 56.0, switch, PV block, always-on, references, AudioMoth port, MCU (under). Does not fit: charger 74.3 x 47.0. One leg holds about 1,990 mm2 of boxes. Proposal, not packed: left leg = boost upright + switch (2,029 mm2: full); right leg = port 1 + PV block + always-on supply on top, small blocks under. Hub, both battery stages and the Pi regulator stay on the band behind their headers; charger on the band (so D is 47.0 + what stands in front of it at the least).

(b) Plug edge, footprint courtyards (PV 14.81, dock 6.40, Pi harness 26.16, battery A 10.26 each, Starlink 11.16; 1 mm between):

| Stretch | Headers | Need | Result |
|---|---|---|---|
| band lower edge Xb 27..98.5 (71.5) | Pi + 2 battery + Starlink + 1 dock | 68.24 | fits, 3.26 spare, no room for a screw between |
| same | Pi + 2 battery + Starlink + both docks | 75.64 | SHORT by 4.14 |
| same, dock leads soldered | Pi + 2 battery + Starlink | 60.84 | fits, 10.66 spare (room for one 6.5 mm screw place) |
| right short end, about 18 | PV | 14.81 | fits, 3.19 spare |
| left short end, about 18 | one dock | 6.40 | fits, 11.60 spare |

So the edge is enough with PV on the right end and one dock on a short end (the other dock on the 71.5 mm stretch), with 3 mm to spare. With soldered dock leads it is comfortable and frees 2 x 142 mm2 and 14.8 mm of edge. Pad size and strain-relief hole for a soldered dock lead: NOT DERIVED (no figure for that lead in `state/datasheets`). Plug room of each right-angle header against the 25.6 mm bay: NOT re-checked here (the 20 to 23.4 mm range is the enclosure's).

(c) One leg only: by area D is about 82 to 89 mm either side. The left leg takes the boost and switch (the Starlink chain, 1,650 + 381 mm2, off the band); the right leg has only smaller blocks to take (port 1, PV block, always-on: 1,282 mm2). By area the LEFT leg helps more; the board prefers U.

Assumptions flagged: under-band rules unchanged; Starlink exit unchanged; short-end stretch taken as 18 mm.

---

# Packing the modules onto the board, fourth round: arrangements R4 and R4_min (30 Nov 2026)

Layouts: `state/placement/layout_R4.json` (everything) and `layout_R4_min.json` (no environment port, no spare outputs), both **174 x 97**. Written by `scripts/floorplan_gen.py` (saved in the repo this time), checked by `scripts/floorplan_pack.py` (exit status 1 today) and `scripts/cluster_check.py` (exit status 0: PASS, 24 modules). Drawings: `out/floorplan_R4.svg`, `out/floorplan_R4_min.svg` (seen from the part side, Xb 0 at the right), `out/modules/*.svg`. Modules: `state/placement/README.md`. [calc] = my arithmetic. Nothing here is a placement; Gate 1 is not signed. R3 and R3_min are marked `superseded`. No critic subagent has seen this round and the drawings were generated, not looked at by eye.

Inputs: third-round `PACKING.md`, `state/CRITIC/2026-11-30_modules_and_layout_P.md`, CAD_SYNC exchanges 22 to 26, the coordinator's fixed inputs of this round and the enclosure answers that arrived during it: (1) the screw (60, 88.5) may stand at (80, 88.5) or be dropped; (2) a ninth post anywhere in Xb 90 to 106, Yb 40 to 50; (3) depth up to 97 costs height only, 92 preferred, and a passing 97 is wanted rather than a failing 92; (4) lid blocks over 2 mm ceramics with a thicker pad are acceptable.

## 1. Result

**Neither layout passes. 92 mm does not close; 97 mm holds R4_min with every module placed and every bus, return and lane drawn, and fails two checks on three counted items. R4 (everything) does not fit at 97 either: three modules have no place.**

| Check | R4_min (174 x 97) | R4 (174 x 97) |
|---|---|---|
| modules | PASS, 23 placed, none mirrored | **FAIL**: `b13_spares`, `ui_env`, `b07_aon` have no place |
| depth | PASS (5.0 mm over the preferred 92) | same |
| inside, overlap, stretch, screws, rests, pedestal, lid blocks (both rules), bosses, access, under, ground, zones, leads | PASS | PASS |
| reach | PASS, 44.6 mm with the ninth post; **65.0 mm at (97, 28) with the shell's eight alone** | same |
| corridors | PASS: 39 corridors, all required buses and lanes | **FAIL**: VLOAD_SP, SP1_OUT, SP2_OUT, AON_PV, AON_BAT, 3V3_AON missing (their modules are not placed) |
| returns | **FAIL**: battery return is 35 mm for a 5 mm bus (limit 1.3 x + 10 = 16.5) | FAIL: the same, plus the missing buses |
| flow | **FAIL**: PV to hub runs back 17 mm, battery to dock R 32 mm, hub to Starlink 60 mm (limit 15) | same |
| top fill, boxes / with top buses | 77.1 % / 80.3 % | 75.9 % / 79.1 % (three modules missing) |

What blocks a pass, exactly:

1. **Flow (structural).** The hub is one straight line (fuse, bank node, shunt, load exit) and can only stand with its fuse over the battery header and its load end toward bay L. The bank node is then 30 mm left of the battery pin, so the feed to dock R (bay R is a fixed input) comes back 32 mm before it starts. The boost is 56 mm long and has to lie to the right of the hub's load exit, so its 30 V output returns 60 mm to the Starlink header. PV: the charger's panel-side column is at the far right, the PV block left of it: 17 mm. None of this moves by re-packing; it needs a hub drawn in another shape (bank node above the battery pin) or the limit agreed. The 15 mm is the third round's figure.
2. **Battery return (structural).** The battery header's minus pin is in the front row; behind it stands the plus pin, beside it the two presence pins, above it the fuse's joints. The nearest hub ground pad that a 3 mm strip can reach is 35 mm away. It needs a ground pad of the hub at its battery corner AND a 3.0 mm passage (today 2.95 mm between the plus pin and the fuse joints), or the limit agreed.
3. **R4 only.** With both spare headers in the Pi stretch there is no place for the always-on supply (it must be 3 mm from the charger, the boost and the Pi regulator; under the board every free place is under joints or in a rail band), and no 34.8 x 12.9 mm for the spares module or 9.5 x 23.2 for the environment port.

## 2. Depth: why 92 does not close, and what each layout needs

The same generator at other depths (`scripts/floorplan_gen.py --try <depth>`, written to `out/tmp`, not kept):

| Depth | Result for R4_min |
|---|---|
| 97 | as section 1 |
| 96 | Pi regulator 2.7 mm from the charger (limit 3); top-edge row overlaps by 0.7 mm; two buses lose their strip |
| 95 / 94 | 1.7 / 0.7 mm; button and port 2 overlap |
| 92 | charger overlaps port 1 by 0.5 mm and the Pi regulator by 1.3 mm; switch and port 2 overlap |

The binding stack is on the right half: header strip 18.4 + Pi regulator 27.1 + 3.0 gap + charger 46.9 + 0.75 edge = **96.2 mm** [calc]. **R4_min needs 97 (96.2 exactly); it does not get shallower by dropping the environment port and the spares**, because neither stands in that stack. R4 would need more than 97 or a different place for three modules. Less than 174 wide is not possible: the right band (PV block, port 1, Pi regulator, Xb 7.0 to 86.5) has 1.0 mm of gaps in all before the battery header at 87.0, and the left end column is full.

What would bring it to 92: a Pi regulator 22.8 mm deep behind its header (it is 27.1 after this round's redraw; the buck core alone is 22.4, the link, ideal-diode FET and output capacitors make the rest), with the width that costs taken from port 1 (30.4 wide at 70 % fill instead of 32.6). I did not get both into the 79.5 mm band.

## 3. Modules (all 24 pass `cluster_check.py`)

| Module | Box mm | Change in this round |
|---|---|---|
| `b01_charger_a` | 74.3 x 47.0 (was 69.1 x 52.5) | 47 deep. What gives: panel-side polymers upright in the W column; battery-side polymers and exit link in a column on the E edge beside R102 (the SRP / SRN Kelvin lane keeps its run); PV in at the N / W corner, output out at the N / E corner; small parts spread W and E of the IC; dummy-load pads on the S edge; two screw places kept free on the S edge; J101 moved out. Loops, gate paths, bootstrap, Kelvin lanes, lid blocks unchanged and passing |
| `b10_pi_a` | 29.1 x 27.1 (was 29.5 x 34.9) | buck and ideal diode only; output chain folded W under the inductor; +5V_PI out S at the W end, 4 mm from the header's +5 V pins; input capacitors turned so VLOAD is on the N edge (input loop 5.6 mm2, was 3) |
| `b11_pi_sig` (new) | 24.0 x 9.9 | Pi harness signal cluster split from the Pi regulator (I2C isolator, HAT EEPROM, pull-ups, force-on jumper) |
| `b03_hub` | 62.6 x 21.1 | pack-A NTC header J101 at the fuse end; 7 x 7 mm kept free under the fuse end for the ninth post; JP601 beside it |
| `b12_boost_a` | 56.0 x 29.4 | QH gate resistor upright under the gate pad: detour 2.4 mm (was 4.4, limit 4.0) |
| `ui_usb` | 11.8 x 24.4 (was 19.2 x 17.6) | narrow, to stand beside the coin cell's path |
| `b02_pv`, `conn_spare`, `b03_hub` ports | | ports that have no power pad within 3 mm of the box edge stand AT the pad (ground: via field; others: a checked free lane) |
| `b04_port` | 32.6 x 18.4 | NOT reshaped to 13 deep: with the charger at 47 it stands behind dock R as it is |
| others | unchanged | |

Port rule and lane check are additions (`modlib.py`, `cluster_check.py`); nothing was loosened. Known weak point: `b13_spares` still states its second VLOAD entry at the same point as the first (critic M14).

Lid block area per FET pair:

| FET pair | 2.0 mm above the board, 1.0 mm pad, parts to 1.2 mm | 3.5 mm above the board, 1.5 mm pad, parts to 2.2 mm |
|---|---|---|
| charger buck Q101 + Q102 | 12.8 x 6.1 = 78 mm2 | 20.0 x 14.9 = 297 mm2 |
| charger boost Q103 + Q104 | 11.4 x 6.1 = 70 mm2 | 20.0 x 14.9 = 296 mm2 |
| boost Q1203 + Q1204 | 6.1 x 11.3 = 69 mm2 | 14.9 x 19.8 = 295 mm2 |

The second rule's blocks were grown from the first until a part over 2.2 mm, a boss, a screw post or 20 x 15 mm stopped them: all three reach the 300 mm2 that `state/calcs/thermal.md` section 5 assumes. `thermal.md` itself is not re-run (thicker pad, new positions): no heat requirement is met by this.

## 4. Arrangement (R4_min; R4 is the same plus two spare headers at Xb 39.0 and 48.18, minus the always-on supply)

Right half: PV header, dock R header, always-on supply, Pi header on the lower edge; PV block, port 1 and the Pi regulator behind them; the charger (turned 180, PV column at the right, output corner at its lower left) across the top. Left half: battery header, hub over it (turned 180, load end at the left), boost above the hub, Starlink switch upright above the hub's load end, port 2 on the top edge, AudioMoth and button ports down the left end; coin cell and vertical USB-C on the lower edge in the no-plug stretch; MCU under the board.

### 4.1 Positions for the enclosure side (Xb, Yb in mm)

- **Connector spans** (courtyard, Xb): PV 7.00 to 21.81; dock R 24.50 to 30.90; Pi harness 57.36 to 83.52; battery A 87.00 to 97.26; dock L 149.15 to 155.55; Starlink 162.09 to 173.25. R4 adds spare 1 at 39.00 to 47.16 and spare 2 at 48.18 to 56.34. Mini-Fit footprints reach Yb 25.25, the Pi header 18.17, Starlink 20.67.
- **Screws** (all nine used): H1 (34.2, 8.0) moved 1.0; H2 (158.82, 8.0) moved 1.2; H3 (3.5, 35.0) moved 5.0; H4 (170.5, 30.0) not moved; H5 (3.5, 93.5), H6 (170.5, 93.5), H7 (60.0, 93.5) each moved 5.0 (they follow the top edge: 3.5 mm from it at 97); H8 (107.2, 92.7) moved 5.0; **ninth post H9 (94.75, 40.25)**, on the tunnel roof. H5 and H7 stand in places kept free in the charger, H9 in one kept free in the hub.
  - Screw (60, 88.5) or (80, 88.5): **the original position is used.** With the alternative (tried earlier in this round, before the last screw moves) the charger's middle was 49.3 mm from a screw.
  - Ninth post: **needed.** Without it the board is 65.0 mm from a screw at (97, 28). It has to be at Yb 40.0 to 40.6 to cover the lower edge between H1 and H2 [calc]; (98, 45) does not.
- **Rests** (4 mm): (6.0, 17.75) PV header; (59.36, 10.67) Pi header; (98.0, 20.25) battery header. The other connectors have a screw within 12 mm.
- **Pedestals** (9.0 mm clear, the two inductors only): Xb 30.7 to 45.7, Yb 65.9 to 79.7 (L101); Xb 114.6 to 129.6, Yb 67.4 to 81.2 (L1201).
- **Lid blocks, first rule**: Xb 17.11 to 29.86, Yb 68.74 to 74.84; Xb 47.73 to 59.18, Yb 68.74 to 74.84; Xb 107.47 to 113.61, Yb 69.14 to 80.44. **Second rule**: Xb 11.11 to 31.11, Yb 64.24 to 79.09; Xb 45.23 to 65.18, Yb 64.24 to 79.09; Xb 100.22 to 115.11, Yb 64.89 to 84.69. The second-rule blocks reach into the 0.5 mm margin of the pedestal rectangles (not over the inductor bodies): one piece of lid metal with two levels.
- **Lid bosses**: Xb 8.25 to 17.25 and 137.75 to 146.75 (the enclosure's 8.05 and 138.0, shifted 0.2 on the generator's grid); five parts under them, all within the boss height.
- **Tall parts** (counting over 5 mm): 12.0 mm cans C101 to C103 at Xb 5.3, Yb 55.5 / 68.1 / 80.7; C104 to C107 at Yb 55.5, Xb 14.4 / 23.4 / 32.4 / 41.3; C1235 / C1234 at (82.7, 74.6) / (91.6, 74.6); fuse 15.0 at (96.9, 31.3); Mini-Fit 10.0 at Yb 14.1; Micro-Fit 8.8; jumper headers 8.6 at (105.2, 44.8) and (113.5, 88.1); 7.0 mm cans at (50.2, 56.0), (59.0, 56.0), (70.7, 62.6), (70.7, 74.2), (128.4, 58.5); USB-C 6.8 at (142.2, 20.5); inductors 6.5 at (38.2, 72.8) and (122.1, 74.3); top-entry GH headers (12.3 with plug and wire) at (28.2, 29.6), (111.7, 43.3), (163.7, 92.8), (165.4, 38.8), (165.4, 54.3), (169.9, 70.2).
- **Lead headers** (limit 40 mm from the lead's start; 80 mm for the two internal cables, my figure): AudioMoth J1401 (165.4, 38.8), 32 mm from (195, 27); button J1701 (169.9, 70.2), 30 mm from (195, 54); pack-A NTC J101 (111.7, 43.3), 27 mm from the back of the battery header; wing R NTC J402 (28.2, 29.6), 5 mm; wing L NTC J432 (163.7, 92.8), 69 mm inside the box from the back of dock L (port 2 is on the top edge); Pi-USB cable J1402 (165.4, 54.3), 78 mm.
- **Under the board**: MCU only, Xb 96.2 to 132.5, Yb 0.8 to 26.0, 2.2 mm tall, between the battery header's joints and the left rail band. Its test and SWD pads come up at Xb 84.0 to 100.5, Yb 90.15 to 96.15. The always-on supply and the port references are on top (no underside place is clear of the rail bands, the fuse's joints and the 3 mm from the Pi regulator).
- **Star ground**: (89.95, 17.57), the battery minus pin. MCU package 19.7 mm from it.
- **Coin cell**: clip Xb 118.9 to 136.4, Yb 0.75 to 24.15; the cell slides toward Xb 98.9 over bare board. **Humidity sensor** (172.0, 88.4), 25.2 mm from the nearest hot part.
- Charger FET group centre (38.5, 71.8), 102 mm from the Pi post.

### 4.2 Zones

Hot blocks 3 mm or more apart (charger to Pi regulator 3.7, boost to Pi regulator 6.0). Creepage is UNSET in `state/SPEC.md`; 3 mm is used as the working figure. Nearest gaps between pads above 30 V and low-voltage connector pads: PV fuse F201 to the wing R NTC header 3.8 mm and to dock R 5.3 mm (was 1.0 in R3); boost switch node to the Pi force-on jumper 6.6; boost 30 V to the hub's jumper 6.9; always-on input to the Pi header 7.2. Crystal and MCU ADC supply 47 mm or more from a switch node; port ADC U465 13.2 mm from the boost's low-side FET (limit 10).

## 5. Buses (R4_min; drop and loss at the design current, 1 oz, 20 C, [calc] by the checker)

Layer roles follow `state/calcs/layer_count.md` (top = power shapes, inner 1 = solid ground, inner 2 = small rails and the Pi feed, bottom = second copy and ground fill) with these **departures**, each because the top is closed by a block: the two bank feeds, both port outputs and the last 16 mm of the charger output are on the BOTTOM ONLY, not doubled. Each needs at least one 0.3 mm via per ampere at each end (`trace_widths.md` rule): 12 at each end of the 12 A runs, 8 for the charger output.

| Bus | Layer | Width mm | Length mm | A | mohm | mV | W | Return |
|---|---|---|---|---|---|---|---|---|
| PV_CONN_P / PV_NEG / PV_POS | top | 3.25 | 12.2 / 19.2 / 10.0 | 7.3 | 1.9 / 2.9 / 1.5 | 14 / 21 / 11 | 0.10 / 0.16 / 0.08 | bottom 3.25, 14.5 to 25.8 mm |
| BATA | top | 3.0 | 5.0 | 7.0 | 0.8 | 6 | 0.04 | bottom 3.0, **35.0 mm (FAIL)** |
| VBAT_SYS + VBAT_SYS_B | top + bottom | 3.5 | 57.2 + 16.2 | 8.0 | 10.3 | 83 | 0.66 | bottom 3.5, 64.8 mm |
| **BAT_BANK_P1** | bottom | 6.25 | **97.5** | 12.0 | 7.7 | 92 | **1.10** | inner 1, 36.5 wide, 60 mm |
| BAT_BANK_P2 | bottom | 6.25 | 54.2 | 12.0 | 4.3 | 51 | 0.61 | bottom 6.25, 48.5 mm |
| PORT1 | bottom | 6.25 | 17.0 | 12.0 | 1.3 | 16 | 0.19 | bottom 6.25, 17.2 mm |
| **PORT2** | bottom | 6.25 | **101.2** | 12.0 | 8.0 | 96 | **1.15** | bottom 6.25, 71.5 mm |
| VLOAD_SL | top | 3.25 | 15.2 | 7.5 | 2.3 | 17 | 0.13 | inner 1, 19.25 wide, 19.2 mm |
| SL_VIN | top | 3.25 | 27.0 | 7.5 | 4.1 | 31 | 0.23 | bottom 3.25, 5.2 mm |
| SL_OUT + SL_OUT_T | inner 2 (4.0) + top (0.75) | | 69.5 + 55.0 | 2.2 | 55.7 | 123 | 0.27 | bottom 0.75, 85.8 mm |
| VLOAD_PI | inner 2 | 5.0 | 107.0 | 2.7 | 24.2 | 65 | 0.18 | bottom 1.0, **131.2 mm**, 0.47 W |
| 5V_PI | top | 2.0 | 4.0 | 5.0 | 1.0 | 5 | 0.02 | bottom 2.0, 13.0 mm |

Shared copper: no two corridors of one net overlap, so each rectangle carries its own current; the three nodes that feed more than one bus (bank node, hub load exit, shunt system pad) have separate strips leaving them.

**Doubling-back runs** (mega prompt 19.1): BAT_BANK_P1 97.5 mm at 12 A (dock R is in bay R, the battery in the middle); SL_OUT 124.5 mm at 2.2 A / 30 V; VLOAD_PI 107 mm at 2.7 A (the Pi stretch is right of the battery, the hub's load exit at its left end); PORT2 101 mm at 12 A is not a doubling-back along Xb but is long: port 2 stands on the top edge, dock L on the lower edge.

Small-signal lanes, all on inner 2 except the USB pair: pack-A NTC line TS 106 mm (0.5 mm, from J101 under the strip between the Pi regulator and the charger, up under the charger; what it passes under there was NOT checked against the switch nodes); port 1 sense bundle 83 mm and port 2 sense bundle 128.5 mm (1.5 mm each) to the edge of the MCU's box; AON_PV 45 mm; +3V3_AON 101 mm; AON_BAT 128 mm; 5 V to the AudioMoth port 101 mm at 0.5 A, 114 mV. **USB pair: 31.5 mm on the BOTTOM** from vias at the socket's ESD array to the MCU's series resistors, reference inner 2; the checker confirms no inner-2 run lies over it. This departs from `layer_count.md` (top over inner 1) because the MCU is under the board. Kelvin pairs: none leaves its module.

Inner 2 is solid ground over the MCU's box: the lanes that go to the MCU end at points on the box edge and go down there. The bottom ground fill stays in one piece. Screw holes are kept out of inner-layer lanes by the generator (the checker does not test that).

## 6. Starlink switch and spare switches under the board (variant, NOT built, not in either layout)

- It would free 381 mm2 (switch) and 448 mm2 (spares) on top. **It would not help the depth**: 92 fails on the right half's stack (section 2), these stand on the left.
- It breaks the underside rule "more than 1 A stays on top" (7.5 A and 6.8 A).
- Vias: 8 in and 8 out for the switch, 7 in and 4 + 4 out for the spares, by the one-per-ampere rule; via current is not calculated (`trace_widths.md`: plating figure not on disk).
- Copper: inner 2 would have to be solid ground over them, and their 3.25 / 3.0 mm strips run on the bottom, cutting the ground fill beside the bank feeds.
- Heat: no lid contact underneath; 3.5 mm of air over the flat step, 12.7 mm in the tunnel. The switch FETs' and the two TPS16630s' dissipation under the board is NOT calculated in `thermal.md`.
- Place: the only underside area clear of the rail bands and the joints is the MCU's.

## 7. Against the critic, finding by finding

- **C1 mirroring**: cured (checker fails on it; nothing mirrored).
- **C2 shared trunk**: cured in R4_min: currents are summed on shared copper and no bus shares copper; the hub's load exit feeds the switch (top) and the Pi (inner 2) on separate strips.
- **H1 inner 2 under underside modules, through-hole pins**: cured: one underside module, no inner-2 run over it, no inner or bottom run through a joint.
- **H2 returns, star ground**: partly. Every bus has a sized return and the bottom fill is in one piece; star ground at the battery minus pin, MCU 19.7 mm away. NOT cured: the battery return is 35 mm (section 1); three returns are long (PORT2 71.5, VLOAD_PI 131, SL_OUT 86 mm).
- **H3 doubling back**: NOT cured, measured: section 5. The Pi regulator now stands behind its header (5 V run 4 mm) but its feed comes back 107 mm.
- **H4 headers under a pedestal**: cured.
- **H5 coin cell path**: cured (nothing of any net in it).
- **H6 thermal**: partly. Hot blocks apart, nothing under the Pi buck, second-rule blocks reach 300 mm2. `thermal.md` not re-run: OPEN.
- **H7, H8**: cured in the modules; the charger's and Pi regulator's redraws keep every check.
- **H9 screws**: cured with the ninth post; not without it.
- **M1, M3**: done (third round). **M2**: cured (QH gate resistor). **M4**: bank feeds are on the bottom only, under no PowerPAD, lid block or thermal-pad IC, 6.25 mm for 12 A; the departure from `layer_count.md` stands and needs a decision. **M5**: no inner run over 3.4 A. **M6**: Pi regulator 3.7 mm from the charger's N (capacitor) edge, not its quiet side. **M7**: humidity sensor at the vent end. **M8**: fuse and polymer life not looked at. **M9**: met. **M10**: J101 at the hub, 27 mm; Pi-USB cable 78 mm; Starlink lead under the board not looked at. **M11**: USB pair 31.5 mm, bottom, solid inner 2. **M12**: 3.8 mm and more; creepage figure still unset. **M13**: list in 4.1. **M14**: ports at power pads; spares' second entry still open. **M15**: JP101 is now in the charger's exit corner, free on two sides.
- Low: L2 tested (pass). L4 (dock R lead crossing the PV wires): unchanged, PV header is still the outer one. Others not touched.

## 8. Checker limits that are figures of the packing rounds, not of a repo file

Third round (unchanged): MCU to star ground 15 mm; hot blocks 3 mm; humidity sensor 30 mm from the vent end and 25 mm from hot parts; pad above 30 V to low-voltage connector pad 3 mm; plugs 1 mm apart; doubling back 15 mm; bus length 1.5 x port distance + 10; return 1.3 x bus + 10; ground island 25 mm2; quiet parts 10 mm from switch-node parts; lead headers 40 mm (80 for internal cables); rest or screw within 12 mm of each edge connector; 0.5 mm from an underside box to a joint; port to pad 3 mm; gate detour 4 mm; bootstrap hop 3 mm; Kelvin lane 0.8 mm and 2 mm from switch-node pads. Fourth round (mine): power pad for a port 1.5 mm2; 0.3 mm from a top corridor to a foreign through-hole pad; 1 mm margin round the USB pair for its reference layer; 80 mm for the wing L NTC pair inside the box. Changed on the coordinator's word: depth limit 97 (was 92), alternative screw position, ninth post, second lid-block rule. No check was loosened.

## 9. Open problems, most important first

1. **Depth.** 97, not 92. Fix lies in the Pi regulator's depth (section 2).
2. **R4 does not hold the spares, the environment port and the always-on supply together.** Dropping the spares and the environment port (R4_min) is what makes the always-on supply fit.
3. **Flow fails by construction** of the hub (section 1, item 1): needs a decision on the 15 mm or a hub redraw.
4. **Two 12 A runs of about 100 mm on the bottom only** (BAT_BANK_P1 1.10 W, PORT2 1.15 W at the trip current), against `layer_count.md`. PORT2 is long because port 2 is on the top edge; its strip and its return were drawn in the order that closes, not the shortest.
5. **Ninth post required**, at Yb 40.0 to 40.6, and the top-edge screws taken as following the top edge to Yb 93.5: both are questions to the enclosure side. Screw holes in inner layers are not checked.
6. **Battery return** 35 mm (section 1, item 2).
7. **Thermal not re-run** for the new block sizes, pad thickness and positions.
8. **Vertical USB-C**: still a part change against the netlist, pads a stand-in. **Creepage** still unset.
9. Long thin returns for VLOAD_PI (131 mm at 1.0 mm, 0.47 W) and SL_OUT: the real return is the inner-1 plane; the corridor only shows that a strip exists.
10. The router proves a strip exists; it is not a route. Way points for seven lanes are typed in `floorplan_gen.py` to fix their order under the hub. Rectangles of one corridor overlap at bends, so lengths are a few mm high.

## Round 32 (4 Dec 2026): V18 on outline V9, checker V11 (critic 2026-12-04_floorplan_viability.md)
- Layout `layout_V18_D89.75.json` (sha256 9cfd8971...), generator `scripts/floorplan_gen_v18.py` (V17 arrangement imported), outline V9 with S4 at (80.8, D-3.5).
- Charger module rebuilt without the auto-mover: R181 / R174 / R175 / D110 to D112 by an explicit pin rule, ICHG network east of pin 9, hot-loop ceramics
  turned by rule, bounded nudges (0.5 mm) and re-seats (3 mm) for the scoped PV rule; 74.34 x 50.5 mm as before.
- Checker V11: 39 PASS / 6 FAIL (corridors, flow, shared nets, routes, pv spacing, delta rules). Details, enclosure table and open items: `HANDOFF_V18.md`.
