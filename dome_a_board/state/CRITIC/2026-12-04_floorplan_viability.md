Verdict: floorplan NOT FIT for approval or placement freeze. Schematic capture may start: no finding below needs a netlist change. Findings: 1 BLOCKER, 6 HIGH, 8 MEDIUM, 4 LOW.

# Floorplan viability review, Dome A core board (4 Dec 2026, independent critic)

## Scope and what was reviewed
- Committed floorplan: `state/placement/layout_V17_D89.75.json` (commit ec8c310), `HANDOFF_V17.md`, `out/V17_D89.75_check.txt`, `out/tmp/r30_check.txt`, `out/V17_floorplan.png`.
- Work in progress, not committed: the charger module `modules/b01_charger_a_v8.json` (re-read at its 14:13 and 19:12 versions), `b02_pv_v8.json` (14:01), `b01_ovp_v8.json`, `b12_switch_v8.json`, `outline_V9.json` (19:12), checker V10b (`scripts/floorplan_pack_v10b.py`, `pack_checks10b.py`).
- Last check before writing: `git log` HEAD is still 4dbf951. No V18 layout or new handoff exists. Outline V9 and the 19:12 charger module are newer than V17, so the placement findings are judged on those where they differ.
- Netlist: `state/intent_netlist.yaml` (435 parts, 411 fitted). Deltas: `NEW_PARTS_D061/D068/D073.md`.
- Every checker re-run below was done on a copy of `scripts/` and `state/` in `out/tmp/critic/sandbox`, so no repo output was overwritten.

## Findings (most severe first)

### B1 (BLOCKER): the committed floorplan does not hold the current netlist, and the modules that do hold it do not fit V17
- **Evidence (the checker run against today's netlist):**
  - Command: `.venv/bin/python scripts/floorplan_pack_v10b.py state/placement/layout_V17_D89.75.json`, run in the sandbox with today's netlist and the 14:13 modules. Result: 20 of the 39 rows FAIL.
  - `coverage` FAIL: 14 netlist parts are placed nowhere (C1212 D110 D111 D112 D1205 R1213 R183..R187 TP119..TP121), and R1203, a part the netlist removed, is still placed.
  - `inside` FAIL: "charger reaches 8.00 mm past the allowed area". The bodies of U101, C113, C114, C116 and C160 sit -1.0 mm from the outline.
  - `overlap` FAIL: charger and ts2 overlap by 31.6 x 6.8 mm.
  - `screws` FAIL: "U101 (charger) is 2.41 mm inside the keep-out of S4".
  - `bosses` FAIL: "C160 counts 12.0 mm under the boss at Xb 0.0..21.1 where 2.3 mm is allowed".
  - `metal` FAIL: the CHG_VACP pad of U101 is 2.43 mm from the head of S4.
  - `pedestal`, `lid blocks`, `lid steps` and `enclosure` FAIL: L101, Q101 and Q102 are no longer under their pedestal and steps.
  - `pads` FAIL: the V17 PV_POS corridor lies on the GND pads of D205, D206 and D207.
- **Evidence (the modules grew):** the charger module is 42.5 mm tall at HEAD and 50.5 mm in the working tree. The PV module is 23.07 mm at HEAD and 41.2 mm now (`bounding_box` in each file, `git show HEAD:`).
- **Evidence (the outline must change):** outline V8 is valid only for D 76 to 91.5 (`outline_V8.json` `D_range_note`). Outline V9 (19:12) cuts the band's lower-right edge 8 mm lower to make room. Its own status line says "The enclosure must follow". The enclosure's frozen envelope dates from round 25, and critic H2 is still open (`HANDOFF_V17.md` line 57).
- **Why it matters:** these are stale against the real board: the enclosure posts, rests, lid steps, pedestals, the plate-flex result (`board_flex_v17.md`), the lid-pad forces and the PASS rows of `r30_check.txt`. Nothing approved on V17 carries over.
- **What settles it:**
  - A V18 layout on outline V9.
  - A clean checker V10b run and a clean module-checker run on V18, both against the 435-part netlist.
  - The enclosure session's written acceptance of outline V9 and of the moved rests and steps.
  - Until then the floorplan is unapproved.

### H1 (HIGH): the ICHG network is spread across the whole quiet side of U101; R181 is 20 mm from pin 9
- **Evidence:** the 19:12 charger module puts U101 pin 9 at (39.15, 4.18). The rest of the network sits on both sides of the IC:

  | Part | Position | Note |
  |---|---|---|
  | R181 | (19.0, 4.5) | 20.1 mm from pin 9 |
  | TP118 (pin net) | (53.5, 11.9) | |
  | R114 | (52.6, 1.6) | |
  | R179 | (60.1, 8.5) | |
  | Q110, Q115, Q112, Q113 | x 57 to 61 | right of the IC |
  | Q111, Q116, Q114, Q117 | x 13.6 to 18.8 | left of the IC |

  - The pin net CHG_ICHG (pin 9, R181, TP118) spans about 34 mm. CHG_ICHG_N spans about 42 mm.
  - The delta asks for "R181 within 3 mm of U101 pin 9" (`NEW_PARTS_D068.md`, checks section).
  - TI Table 9-1 (bq25756.pdf p.72, read for this review): "Current limit resistors ... Ground noise on these could lead to inaccuracy. Minimize ground return from these resistors to the IC ground pin."
  - D-073 removed the RC from the pin (`NEW_PARTS_D073.md`), so the pin net now carries no capacitor at all.
- **Why it matters:** with no firmware, the ICHG pin is the only charge-current limit. An unfiltered 20 to 35 mm trace on the pin node runs beside the gate-drive and sense routing. Noise there becomes charge-current error and regulation jitter, and a layout fix after fabrication is a respin.
- **What settles it:**
  - R181 within 2 mm of pin 9, on the top layer.
  - TP118 beside R181.
  - R114, R179, Q110 to Q117 and R183 to R187 in one cluster on one side of U101, with one short GND return to the exposed pad.
  - A checker rule that fails when R181 is more than 3 mm from pin 9. None exists today: `grep R181` finds it in no checker, only in the generator.

### H2 (HIGH): the hot-loop capacitors are crossed or reversed against the FET pads, and the loop metric cannot see it
- **Evidence (19:12 module; C126 already sits this way at HEAD):**
  - **C126, the boost-loop 0603 high-frequency capacitor:** its CHG_OUT pad (51.89, 27.81) faces Q103's GND pins (48.98 to 51.52, y 26.38). Its GND pad (53.44, 27.81) faces Q104's CHG_OUT pins (53.80 to 57.62, y 26.18). Both connections must cross on one layer, so one goes through a via.
  - **C110:** its CHG_VIN pad (24.57) sits over Q102's GND side and its GND pad (21.62) over Q101's drain, which is the reverse of the loop.
  - **C108 and C111** (buck), **C122 to C125** (boost): the pad nearest the FETs is the wrong polarity for a same-side loop (GND for C108 / C111, CHG_OUT for C122 to C125). The return crosses the supply strip or goes around it, roughly 100 mm² per loop by pad geometry.
  - The module's `hot_loops` areas (16.5 and 13.6 mm²) are polygons through part centres ("method": "polygon through the part centres"). They score identically with either orientation.
  - TI p.71, priorities 1 and 2: "Place components on the same side of the board. Minimize loop area".
- **Why it matters:** more ringing on SW1 and SW2 and more EMI. The PV side reaches 52 V on 100 V FETs, so this is not a destruction risk. It is a field-noise and efficiency risk that cannot be fixed after fabrication.
- **What settles it:**
  - Rotate C126 and C110 by 180°.
  - Lay out the ceramic rows as the EVM does (`bq25756evm.md` Figure 3-2: a row directly above the FET pair). Each capacitor straddles VIN (over Q101's drain) and GND (over Q102's source), mirrored for the boost.
  - Compute the loop area from the pad-to-pad current path.
  - Give Q102 and Q103 their own GND via fields. Today they have none: `returns` FAIL, "Q102 ... has no GND via field of its own within 3 mm".

### H3 (HIGH): the D-054 1.0 mm PV clearance cannot be met at the BQ25756, and the auto-mover is breaking TI's layout priorities to chase it
- **Evidence (the rule cannot be met):**
  - The module checker on the 19:12 modules reports 30 `pv spacing` FAILs inside the charger. Examples: C113.1 (CHG_VACP) is 0.49 mm from U101 pins 34, 35 and 36 (the 0.5 mm QFN pitch); U101.27 (HIDRV1) is 0.50 mm from C120; R103.1 (PV_POS) is 0.50 mm from D111.2.
- **Evidence (the auto-mover):** the round-30 note in the 14:13 module records what the generator moved to satisfy the rule: "R103 21.50 mm", "C117 15.50 mm", "R182 16.25 mm", "R120 15.50 mm", "R109 13.00 mm", "C109 7.50 mm", "C157 10.00 mm".
  - R103 was moved away from R104 and the IC to above L101, which split the ACP / ACN filter pair by 20.1 mm.
  - The 19:12 version put R103 back (1.6 mm from R104). C109, C110 and C111 are still where the auto-mover left them.
- **Evidence (what the standards ask):**
  - Mega prompt 16.2 asks for "IPC-2221 for 60 V, coated, with margin".
  - IPC-2221B Table 6-1 (secondary sources, not the standard itself): 31 to 100 V, B2 external uncoated 0.6 mm, B4 / A5 coated 0.13 mm.
- **Why it matters:** a rule that cannot pass produces either a waiver (forbidden) or automatic moves that degrade the charger. Both are bad for a board with one spin.
- **What settles it:**
  - An owner decision that scopes D-054: 1.0 mm between PV nets and low-voltage nets, connectors and metal; a stated lower figure (for example 0.6 mm, IPC B2) inside the charger power stage, at U101's pins and between the VAC / ACP / ACN / BTST / HIDRV parts, with conformal coating.
  - Implement it as a KiCad rule area.
  - Remove the auto-move pass from `build_modules_v8.py`.

### H4 (HIGH): the charger QFN sits at a screw post under sustained lid preload, with no strain limit on file
- **Evidence (strain):** `board_flex_v17.md` lines 16 to 18 give the strain near U101:

  | Case | Strain at U101 |
  |---|---|
  | Nominal | 440 µε |
  | Worst | 1063 µε |
  | 85 N fixed force | 1622 µε |

  - Line 32: "U101's body is 5 mm from post S4's clamp". Line 38: "No citable sustained-strain limit is on file".
- **Evidence (stale inputs):**
  - In the working tree U101 moved 2.41 mm inside S4's keep-out (B1).
  - The round-30 layout `out/tmp/r29/layout_V17_D89.75.json` moves rest R5 from (21.9, 73.8) to (37.9, 82.8), so the flex result no longer matches any current layout.
  - The committed V17 fails the owner's screw rule under V10b: "J1701 (top entry) push 20 N: 1.19 mm at the plug, limit 0.5 mm" (sandbox run).
- **Why it matters:** this is a sustained bending load on a 5 x 6 mm QFN with an exposed pad, at 60 to 85 °C for months. Solder creep and thermal cycling act on top of it. The charger is a single point of failure.
- **What settles it:**
  - Keep U101 10 mm or more from S4's clamp (or move S4 with the enclosure session).
  - Re-run the plate model on V18.
  - Write a sustained-strain limit into SPEC (for example 500 µε, owner decision).
  - Do the bench dial-gauge test that BOARD_SHAPE_REQUIREMENTS section 7 already owes.

### H5 (HIGH): the floorplan checkers implement none of the proximity rules the three deltas ask for, and the Kelvin check cannot catch a split pair
- **Evidence (missing rules):**
  - `grep -n "R181\|D205\|D207" scripts/pack_checks10b.py scripts/cluster_check_v10.py` finds nothing.
  - Not checked: "D205 to Q201 drain / source pad distance <= 5 mm", "D206 to D201 / D204 <= 10 mm", "C156 to C159 in the buck input loop cluster", "R181 within 3 mm of U101 pin 9", the 4 / 4 split, and "D110 to D112 at the pins" (asked in `NEW_PARTS_D061.md` and `NEW_PARTS_D068.md`).
- **Evidence (the Kelvin check):**
  - `scripts/cluster_check.py` lines 304 to 313 accept a route that ends within 1.5 mm of any one pad on the shunt's nets.
  - In the 14:13 module, R103 was 20 mm from R104. The declared route `[[12.85,25.26],[9.86,25.26],[9.86,9.275],[28.79,9.275]]` still ended at R104 and the module checker reported no Kelvin failure.
- **Evidence (loop metric):** the hot-loop metric does not look at polarity (H2).
- **Why it matters:** any later "PASS" on these items has no check behind it.
- **What settles it:**
  - Implement each delta rule as a pad-to-pad distance check.
  - Make the Kelvin check require both sense nets to reach their own filter parts.
  - Seed each rule with a fault: move R181 to 10 mm, flip C126.

### H6 (HIGH): the charger control nets have no route in the floorplan
- **Evidence:**
  - `r30_check.txt` line 33, `shared nets` FAIL: "I2C_A_SCL ... does not reach charger". PI_3V3 is in 2 separate pieces.
  - Sandbox run, `channels` FAIL: "no free channel for P2_CHG_EN ... P1_CHG_EN (saved route ... does not join all 3 ends)".
  - The longest channel routes: P1_CHG_EN 208 mm, P2_CHG_EN 178 mm (`r30_check.txt` line 444).
- **Why it matters:** the charger's I2C clock and the dock charge enables (3 ends since D-068) have no proven path from J1001 (Xb about 150, Yb -50) across the pack-cell row to the charger quiet side (Xb 0 to 75, Yb 38 or more). The grid router does no rip-up.
- **What settles it:** declared lanes for I2C_A, CHG_INT_N, P1 / P2_CHG_EN, ICHG_A_EN and A1 / A2_CHG_EN, on inner 2 between the via fields, with `shared nets`, `channels` and `routes` clean on V18.

### M1 (MEDIUM): D205's anode is 8.1 mm from Q201's source pads; the delta asks for 5 mm or less
- **Evidence (pad positions, `b02_pv_v8.json` 14:01, pad-edge distances computed for this review):**
  - D205 pad 2 (GND) is at (3.35, 21.64). Q201 GND pins 1 to 3 are at x 6.74, y 31.3 to 33.8. Edge to edge: 8.12 mm.
  - The drain side meets the rule: 1.22 mm.
  - The GND copper between them must run down a channel about 3.3 mm wide (x 6.0 to 9.3 at 1.0 mm PV clearance), between D205.1 (PV_NEG) and D204's pads. The same channel also carries the 7.3 A PV return to the port at (15.28, 19.3).
- **What settles it:** turn D205 so that its anode faces Q201's source pins, or accept 8 mm in writing. Check the channel width against 1.6 mm (`trace_widths.md` 2 oz) after the move.

### M2 (MEDIUM): the pin clamps D110 to D112 are not at their pins, and D111 / D112 are not symmetric
- **Evidence (19:12 module, centre to pin):**

  | Clamp | Distance | Rotation |
  |---|---|---|
  | D110 to pins 32 / 33 | 8.5 mm | |
  | D111 to pin 30 | 7.3 mm | rot 0 |
  | D112 to pin 29 | 11.1 mm | rot 90 |

  - The delta asks for "at U101 pins 32 / 33" and "Keep D111 / D112 symmetric (same copper, same distance) so their leakage matches" (`NEW_PARTS_D073.md`).
- **What settles it:** put the diodes within 3 mm of their pins, mirror-symmetric, and accept the PV-clearance scoping of H3 that this needs.

### M3 (MEDIUM): the second row of input ceramics is about 5 mm further from the FETs than the first
- **Evidence:** C156 to C159 sit at y 35.44. C108 to C111 sit at y 30.84. Q101's drain pins top out at y 26.8.
- The delta: "as close to Q101 drain / Q102 source as C108 to C111" (`NEW_PARTS_D061.md`).
- **What settles it:** fold the fix into the H2 re-layout. Put the eight 1210s in a straddling row, plus a second straddling row on the bottom layer only if TI's same-side rule is waived in writing.

### M4 (MEDIUM): the gate-drive and sense paths are long
- **Evidence:**
  - Module checker, verbose: gate paths of 19.9, 24.0, 20.2 and 22.8 mm (pins 27, 25, 21, 19). Both low-side gates are on the far side of their FETs, so LODRV runs under the SW nodes on inner 2.
  - The Kelvin routes are 37.9 mm (ACP / ACN) and 40.9 mm (SRP / SRN), and they cross the ICHG cluster region.
  - TI p.71: "Minimize gate drive length"; p.72: sense pairs "away from switching nodes".
  - RAC_SNS is 2 mohm (D-068), so the full-scale input sense signal is 14.6 mV at 7.3 A.
- **What settles it:** after H1 and H2, re-measure. Target gate paths of 15 mm or less, run the Kelvin pairs outside the ICHG cluster, and show TI Figure 9-2 next to the routing.

### M5 (MEDIUM): power doubles back across the board; the Pi chains are over their loss budget
- **Evidence (from `r30_check.txt`):**
  - Lines 376 to 387, PV to pack: paths of 396 to 470 mm for 93 to 158 mm straight, 1.87 to 1.97 W at the bus currents.
  - "pack A1 to Starlink" runs 177 mm for 20 mm straight.
  - Line 27, `flow` FAIL: the Pi chains lose 0.86 to 1.05 W against budgets of 0.78 / 0.91 W.
- **Why:** the bank bar sits at the top of the band and every connector is on the bottom edge, so every load current climbs the board and comes back. The copper heat goes into a sealed box. The PV chains drop to about 0.25 W at the D-039 3 A ceiling ([calc] I² scaling); the Pi chains do not drop, since the Pi is a constant load.
- **What settles it:** an owner ruling on D-023 (doubling back), and the lower-edge outer-layer pour the handoff defers to routing, proven by the `flow` check before placement freezes.

### M6 (MEDIUM): MLCCs under the lid step
- **Evidence:** sandbox run, `lid steps` FAIL: "C108 (2.10 mm) under the 2.0 mm step leaves under 0.5 mm for the pad; C110 (2.10 mm) under the 2.0 ...".
- **Why it matters:** a compressed gap pad on 100 V 1210s means sustained mechanical load on parts prone to flex cracking.
- **What settles it:** the lid-step outline must exclude every MLCC. Re-issue the step rectangles to the enclosure after V18.

### M7 (MEDIUM): two different files carry the same layout name, and the check outputs do not say which one they checked
- **Evidence:**
  - `state/placement/layout_V17_D89.75.json` (committed, 5 rests, R5 at (21.9, 73.8)) and `out/tmp/r29/layout_V17_D89.75.json` (11:17, 6 rests, R5 at (37.9, 82.8)).
  - `r30_check.txt` line 9 names only "layout_V17_D89.75.json". It shows `screw rule` PASS with 6 rests.
  - The committed file fails that rule (J1701 1.19 mm).
- **What settles it:** a new layout gets a new name, and every check output records the path and the sha256 of its input.

### M8 (MEDIUM): no fiducials, no panel or edge-rail plan, and the body-to-edge rule is looser than JLC's assembly terms
- **Evidence:**
  - No fiducial exists in any layout or module file (`grep -i fiducial`).
  - The floorplan rule is 1.0 mm from part body to edge (mega prompt 19.3; checker `inside`).
  - JLCPCB's assembly help says edge rails and fiducials are required, rails at least 5 mm wide, and its terms list 2.5 mm from component to edge.
  - The board is an irregular 212 x 150 mm U with seven edge connectors whose mating faces sit on the outline.
- **What settles it:** reserve three 1 mm global fiducials on the top side now. Draw the rail and tab plan, with mouse-bites clear of the connector mating faces, and check it against JLC's DFM before Gate 2.

### L1 (LOW): Starlink current figure
- The brief says 8.7 A. The board types SL_VIN / VBAT_SYS to the switch at 6.7 A, the switch's I2t curve-3 ceiling (`trace_widths.md` section 1).
- The 3.0 mm corridor also carries 8.7 A: IPC-2221 external, 2 oz, 20 °C rise gives 1.9 mm [calc].
- Name one figure in SPEC.

### L2 (LOW): quiet lane next to a switch-node pad
- The R_CHG_REGN_ts2 lane (inner 2) passes 0.56 mm from D104.1, a CHG_SW2 pad of a DNP part (sandbox `quiet lanes` FAIL).
- Move the lane, or delete D104's footprint if it will never be fitted.

### L3 (LOW): thermal model and lid blocks
- The lid blocks are 78 and 70 mm² (module checker). The module checker reports that `thermal.md` section 5 assumes 15 x 20 = 300 mm². `thermal.md` counts no lid contact, so this is margin only.
- The FET spreading assumption (3 to 15 mm copper radius) is not checked against the floorplan. On Q102 and Q103 that copper is the switch node, which should stay small.

### L4 (LOW): stale module data
- R1203 (removed by D-061) is still placed in `b12_switch_v7`. The layout does not use `b12_switch_v8`, so D1205 / C1212 / R1213 are unplaced.
- In the 14:13 module, R137's pin 1 was still on CHG_ICHG (the netlist since D-073: CHG_ICHG_N).

## Routability: named choke points
1. **U101 west edge.** Pins 29 to 36 span 4 mm. C113 (1206), C114, C115, R103, R104, R182 and D110 to D112 all want to sit there, and 30 pv-spacing fails are concentrated here.
2. **U101 south edge.** The ICHG cluster (H1) straddles the edge where every charger signal leaves (ports S at x 32.8 and 52.6).
3. **Charger enables and I2C from J1001 to the charger.** 178 to 208 mm routes that thread between the 9- to 14-via fields of the cells and the bank bar on inner 2 (H6).
4. **Pi buck exit.** There is no place for an 11-via +5V_PI field at the 1.3 mm pitch (`HANDOFF_V17.md` line 79; sandbox `fields` FAIL).
5. **Q201 GND channel** in the PV module: about 3.3 mm wide at 1.0 mm PV clearance (M1).

The global channel capacity is not the problem: every 20 mm cut has 15 or more top tracks and 97 or more inner-2 tracks against 0 to 8 nets that must cross (`r30_check.txt` lines 418 to 442).

## What I verified and found correct
- **4 / 4 input split** in the charger module nets: C101 to C103 and C160 on PV_POS, C104 to C107 on CHG_VIN, R101 PV_POS / CHG_VIN.
- **PV module distances:** D205 to Q201 drain 1.22 mm; D206 to D204 1.10 mm and D207 to D206 1.10 mm (within 10 mm, and 1.0 mm or more between the PV and GND pads).
- **Bootstrap paths:** 1.6 to 1.9 mm resistor and capacitor (module checker).
- **Power corridor widths** against the `trace_widths.md` 2 oz figures:

  | Corridor | Drawn | Needed |
  |---|---|---|
  | VLOAD_PI | 2.0 mm | 1.1 mm |
  | VLOAD_SL / SL_VIN | 3.0 mm | 1.4 mm |
  | PK_P1 | 3.5 mm | 3.2 mm |
  | Bank corridors | 6.75 to 8.0 mm | 3.2 mm |
  | CHG_LINK / trunk | 6 to 12 mm | 1.9 mm |

- **Width formula:** IPC-2221 external 12.6 A, 20 °C, 2 oz gives 3.2 mm [calc]. This matches `trace_widths.md`.
- **TI layout guidance:** Table 9-1, p.71 to p.72 of bq25756.pdf (SLUSEN5A), read from the PDF. It matches `state/datasheets/bq25756.md` section 9.
- **JLCPCB capability page:** 4-layer boards with 2 oz outer and 1 oz inner are offered; 0.15 / 0.15 mm trace / space at 2 oz outer. This is consistent with the checker's 0.15 mm.

## What I could not verify
- The EVM hot-loop area (the figures have no scale), so the 1.2 x EVM metric of mega prompt 19.3 is not evaluated by anyone.
- IPC-2221B Table 6-1 and IPC/JEDEC-9704A values from the standards themselves (secondary sources only).
- The enclosure's acceptance of outline V9, rest R6 and the new R5.
- The thermal result against real copper; the box temperature model (`thermal.md` section 3 says it is not re-run).
- The final V18 layout (not on disk at the time of writing).
- MLCC flex limits for GCJ32DR72A225KA01L (no datasheet page checked).

## Checks of the checkers
- **Checker V10b re-run** on the committed V17 with today's netlist (sandbox): `coverage` correctly FAILs with the 14 unplaced parts and R1203. This is a true positive, so coverage is a live check. Under V10b the `screw rule` FAILs on the committed file (J1701 1.19 mm), where `r30_check.txt` shows PASS on another file of the same name (M7).
- **Module checker** `cluster_check_v10.py` re-run on the 14:13 and 19:12 modules: 17 and 40 FAILs, coverage 422 and then 431 of 435.
- **Kelvin check:** I read the code (`cluster_check.py` 304 to 313). It cannot fail on a split pair (H5). It did not fail with R103 20 mm from R104.
- **Hot-loop metric:** the polygon through part centres cannot fail on reversed capacitor polarity (H2).
- **Delta rules:** none is implemented, so there is nothing to seed (H5).
- **Not done:** I did not seed new faults into the repo checkers. I did not run `pack_seed_faults_v10b.py`.

## Scores (out of 10)
| Area | Score | Why |
|---|---|---|
| Electrical correctness | 5 | The nets are right (4 / 4 split, clamps present), but the charger placement contradicts TI priorities 1, 2, 8 and 9. |
| Protection and safety | 6 | The TVS set is complete and close on the drain side. The pin clamps and D205's anode are far from where the deltas put them. The PV clearance rule cannot pass as written. |
| Thermal | 5 | Losses are modest at the 3 A ceiling. The spreading and lid-contact assumptions are not tied to the floorplan geometry. |
| Manufacturability | 5 | One-sided and tall parts are handled. There are no fiducials and no rail plan, edge spacing is under JLC's assembly terms, and MLCCs sit under the lid step. |
| Testability and bring-up | 6 | Test pads exist on the new nets. TP118 sits on a long pin net, away from R181. |
| Documentation and traceability | 4 | Two layouts share one name, check outputs record no input path, and the deltas' check lists are not implemented. |
| Schedule realism | 3 | Gate 2 is Dec 5. The layout is not regenerated, outline V9 needs the enclosure to change, and H1 to H6 are placement work. |

**One-line verdict:** Schematic capture: yes, it can start now, since no finding changes the netlist. Floorplan: no, not viable as approved. First, V18 on outline V9 must pass checker V10b and the module checker against all 435 parts, with the enclosure's acceptance, the ICHG cluster at pin 9 (H1), the hot-loop capacitors re-oriented (H2), D-054 scoped by the owner (H3), U101 moved off S4 (H4) and the delta proximity rules implemented and seeded (H5).

Sources (outside facts):
- TI BQ25756 data sheet SLUSEN5A, Table 9-1, p.71 to p.72 (`refs/datasheets/bq25756.pdf`).
- [JLCPCB PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities).
- [JLCPCB: how to add edge rails / fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order).
- [JLCPCB assembly terms](https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service).
- IPC-2221B Table 6-1 via [Altium IPC-2221 calculator article](https://resources.altium.com/p/using-an-ipc-2221-calculator-for-high-voltage-design) and [PCB Sync IPC-2221 summary](https://pcbsync.com/ipc-2221/) (secondary).
