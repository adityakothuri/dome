# Dome P1 battery fit tests: comparison

9 Nov 2026. Four builds of A + 2 B side packs on the back of the Starlink Mini, one per candidate battery, all with the same rules, the same rev10 parts and the same pipeline. **Everything here is CAD**: B-rep in CadQuery, checked by booleans and distances. Nothing has been printed, fitted or measured, and the views are flat-shaded CAD projections, not renders.

Pipeline (all in `tests/battery_fit/common/`, run with `.venv/bin/python`):

1. `make_layouts.py`: writes `<variant>/layout.json` (a copy of rev10's plus a `fit` block).
2. `build.py`: writes `step/*.step` and `build.json`.
3. `checks.py`: writes `checks.md`.
4. `metrics.py`: writes `metrics.json`.
5. `views.py`: writes `views/*.png` and `views/compare_*.png`.
6. `summary.py`: writes this file.

The rev10 sources were not changed. Neither was anything in rev11 to rev13.

## 0. Rules used (read this first)

- **Dish size.** The official STEP is **260 mm across** (x, where the packs sit) by **299 mm tall** (y, the way A slides). The brief's "298.5 wide, 259 tall" swaps the two. Every width below is compared with 260, and with 298.5 too.
- **Accepted envelope (Adi, 9 Nov).** The real outline is the target, and every overhang is measured. Rule (a) of the brief's priority list allows **rev10's own envelope**: packs out to x ±136.4, A's tail down to y -192.5 (43 mm below the dish's bottom edge), nothing above the halfway line.
- **Rev10 itself already breaks the strict outline.** It is 272.8 mm wide (6.4 mm past each side) and hangs 43 mm below the bottom edge.
- **Clearances from the brief.** Each battery has 2 mm all round, filled with 1.95 mm foam pads. Leads are swept B-rep wires with a bend radius of 3 x OD; 18 AWG needs 11.7 mm past the exit face. The boost is the 75 x 50 x 25 reserve box.
- **Same battery everywhere.** A and both packs use the same battery in every variant.
- **One common underside for A and the packs** (D = the larger of the two needs). The dovetail, the Powerpole block and the kickstand's resting edge are all referenced to it.
- **Reused unchanged from rev10.** A's tip, the v41 dish interface and the adapter and well cover (rev10 STEPs); the dovetail slide-on, the Powerpole block with its M4 screw, the screwed pack lids, the Southco E6-10-220-50 kickstand panel, the rear ports and the sensor chamber.
- **v0 is rebuilt to these rules for a fair comparison.** "rev10 as built" is the reference column: 0.3 mm round the brick, a 10.5 mm boost, and leads bent in a 3.3 mm gap.

## 1. Comparison

| metric | rev10 as built (ref.) | v0 rev10 brick | v1 R567 stick | v2 K157 plate | v3 TalentCell LF4011 |
| --- | --- | --- | --- | --- | --- |
| CAD checks (validity, interference, 2 mm clearance, containment, dish) | rev10 audit | PASS (0 failures) | PASS (0 failures) | PASS (0 failures) | PASS (0 failures) |
| battery in A (across x / along y / deep, mm) | 140 / 65 / 56 flat | 140 / 56 / 65 flat, over the boost; A widened to +-79 | 28 / 72 / 210 standing | 110 / 137 / 28 flat, under the Pi layer | 105 / 70 / 90 standing, over the boost |
| battery in each pack (across x / along y / deep, mm) | 56 / 140 / 65 upright | 56 / 140 / 65 upright | 28 / 72 / 210 standing | 28 / 137 / 110 on edge | 70 (+16 plug) / 105 / 90 |
| A outer: width x height up the dish x behind the dish back (mm) | 151 x 190 x 78 | 158 x 190 x 89 | 151 x 190 x 226 | 151 x 190 x 126 | 151 x 190 x 114 |
| each B pack: width x length x behind the dish back (mm) | 60 x 172 x 65 | 63 x 175 x 95 | 35 x 152 x 232 | 35 x 172 x 132 | 91 x 152 x 120 |
| A + 2B total width (mm); dish 260, brief 298.5 | 273 | 286 | 224 | 224 | 336 |
| past each side of the dish (mm) | 6.4 | 13.2 | 0.0 | 0.0 | 37.8 |
| fits inside the 260 mm dish | **no** | **no** | yes | yes | **no** |
| fits inside 298.5 (brief's number) | yes | yes | yes | yes | **no** |
| rule (a) within rev10's accepted envelope (x <= 136.4, tail >= -192.5, below y 0) | yes | **no** | yes | yes | **no** |
| reach up the dish back from its bottom edge (mm, % of 299) | 148 (49 %) | 148 (49 %) | 148 (49 %) | 148 (49 %) | 148 (49 %) |
| same, % of the brief's 259 | 57 % | 57 % | 57 % | 57 % | 57 % |
| stays below the halfway line | yes | yes | yes | yes | yes |
| hangs below the dish's bottom edge (mm) | 43.0 | 43.0 | 43.0 | 43.0 | 43.0 |
| **max protrusion behind the dish back (mm, stand folded, hinges incl.)** | **78** | **95** | **232** | **132** | **120** |
| common depth D of A and packs (mm) | 86 | 103 | 240 | 140 | 128 |
| printed volume (cm3) | 656 | 722 | 906 | 757 | 792 |
| filament, ASA (g) [PETG g] | 652 [773] | 720 [854] | 919 [1090] | 759 [901] | 797 [946] |
| battery mass each (g) | 816 | 816 | 726 | 880 | 730 |
| total kit mass, Mini + A + 2B (kg) | 4.44 (rev10 calc, 65 % fill model) | 5.05 | 4.98 | 5.32 | 4.90 |
| centre of gravity, dish frame x, y, z (mm) | - | 0, -78, -56 | 4, -88, -114 | -1, -84, -69 | -1, -82, -66 |
| stand at 20 deg, flat table: least margin (mm) | - | 90 stable | 54 stable | 77 stable | 81 stable |
| stand at 20 deg, 10 deg slope any way: least margin (mm) | - | 74 stable | 25 stable | 57 stable | 63 stable |
| stand at 35 deg, flat table: least margin (mm) | - | 63 stable | 9 stable | 45 stable | 51 stable |
| stand at 35 deg, 10 deg slope any way: least margin (mm) | - | 43 stable | -21 **TIPS** | 22 stable | 30 stable |
| stand at 40 deg, flat table: least margin (mm) | - | 53 stable | -6 **TIPS** | 33 stable | 40 stable |
| stand at 40 deg, 10 deg slope any way: least margin (mm) | - | 32 stable | -36 **TIPS** | 10 stable | 18 stable |
| hinge hold SF at 35 deg (2 x 2.3 N m) | 3.1 (rev10 audit) | 2.98 | 20.11 | 3.99 | 3.79 |
| energy, 3 batteries (Wh) | 253.5 | 253.5 | 253.5 | 253.5 | 230.4 |
| runtime at 214 Wh/day, no sun (days / h) | 1.18 / 28 | 1.18 / 28 | 1.18 / 28 | 1.18 / 28 | 1.08 / 26 |
| max discharge per pack (A); margin over 5.5 A | 16; +10.5 | 16; +10.5 | 7; +1.5 | 7; +1.5 | 10; +4.5 |
| limit when hot / via its connector (A); margin | 16; +10.5 | 16; +10.5 | 5.25; -0.2 | 5.25; -0.2 | 5; -0.5 |
| one pack runs the whole Dome alone (5.5 A, hot) | yes | yes | **no** | **no** | **no** |
| max charge (A); how it charges in the design | - | not stated; same pair as discharge | 3.3; same pair as discharge (one pair of 12 in 18 AWG) | 3.4; SEPARATE charge pair: needs its own sealed charge connector | 6.0; its own DC input jack (separate from the output) |
| UN38.3 | passed | passed (BatterySpace listing, as used for rev10) | passed (vendor title; no report linked) | passed (vendor title; no report linked) | UNKNOWN (no test summary found) |

Notes on the table:

- **Pack width** is the pack's own width (x out from A). The pack's Powerpole block reaches a further 19 mm into A's rear corner.
- **Masses.** Printed parts are ASA 1.07 g/cm3, 1.6 mm solid skin + 15 % infill (rev13 prints PETG: the bracketed figure).
- **Bought masses** come from `batteries.json` and the layout.
- **Estimates.** Harness 100 g and screws 60 g are estimates.
- **Runtime** is nameplate Wh / 214. Usable energy is lower.

## 2. The views, side by side (same camera, scale and light in every panel)

![back](views/compare_back.png)

![side](views/compare_side.png)

![top](views/compare_top.png)

![exploded](views/compare_exploded.png)

![section](views/compare_section.png)

Per-variant views: `<variant>/views/{back,side,top,exploded,section}.png`.

## 3. Each battery in plain words

### v0 rev10 brick

Looks like today's Dome, a little fatter. With the brief's 2 mm round the brick, the leads' bend room and the 25 mm boost box, A grows 17 mm deeper and 6.8 mm wider than rev10, and the packs 3.4 mm wider each. Blocky and wide: the packs stand 13 mm past each side of the dish.

- **Biggest strength:** Shallowest of the four and by far the most current headroom (16 A against the 5.5 A peak). It is the brick rev13 is already built round, and it has passed UN38.3.
- **Biggest problem:** Too wide: 286 mm against the 260 mm dish, and the 2 mm clearance plus bend room no longer fit in rev10's A without widening it.

### v1 R567 stick

A tower. The stick only fits the rules standing on end, so A and both packs become 240 mm deep. The packs are thin fins, 35 mm wide, and the whole thing sticks out 232 mm behind the dish, three times rev10. It is the narrowest kit, inside the dish's width, but it does not read as compact.

- **Biggest strength:** Thin cross-section: the only way, with v2, to keep A + 2B inside the dish's 260 mm width.
- **Biggest problem:** Depth: 232 mm behind the dish, and the high centre of gravity tips at 40 deg on a flat table and at 35 deg on a 10 deg slope. Also 7 A PCB plus a polyswitch that can trip under 5.5 A when the box is hot.

### v2 K157 plate

A deep, clean block. The plate stands on edge in each pack as a thin slab (35 mm wide, 140 deep), and lies flat in A under the Pi. The packs line up with A's depth, so the silhouette is one tidy box, inside the dish's width. It is 54 mm deeper than rev10.

- **Biggest strength:** Fits inside the dish's 260 mm width with a clean, even silhouette, and is stable at every stand setting, even on a 10 deg slope.
- **Biggest problem:** Depth, 132 mm behind the dish (worst-case wire exit; about 10 mm less if the wires leave a short edge), and electrics: 7 A PCB (+1.5 A over the peak, less when hot) and a separate charge pair, so every pack needs its own sealed charge port.

### v3 TalentCell LF4011

Wide and boxy. The packs are almost cubes, 91 mm wide, hanging 38 mm past each side of the dish (336 mm overall). It is fairly shallow (120 mm behind the dish) and stable, but it looks like two power banks bolted to the dish, which is what it is.

- **Biggest strength:** Self-contained bought pack (its own case, BMS and charger), the cheapest path, and moderate depth.
- **Biggest problem:** Width (336 mm, past even the brief's 298.5) and the 5.5 x 2.1 barrel plug: it limits the current to about 5 A (under the 5.5 A peak), can wiggle out, and parallel packs feed into each other's output ports. UN38.3 unknown.

## 4. Recommendation for the TEDx build (about 23 Nov)

**Keep v0, the rev10 brick (BatterySpace 266), and build rev13 as it is.**

- **Shallowest.** It is the shallowest option here, and rev13 (77.9 mm behind the dish) is shallower still.
- **Enough current.** It is the only battery with real headroom: 16 A against the 5.5 A peak. One pack can run the whole Dome when hot, which no other candidate can.
- **Flyable.** It has passed UN38.3.
- **Ready.** rev13's plates are already sliced. Changing the battery two weeks out would mean a new A, new packs and new wiring.

The only reason to switch is the look: v0 is wider than the dish. The brief's 2 mm clearance and bend room are not met by rev10/rev13 (0.3 mm, 3.3 mm lead gap). That is a field-build issue, not a TEDx one.

**Runner-up: v2, the K157 plate.**

- **Look.** It is the only new battery that keeps A + 2B inside the dish's width with a tidy, even silhouette, and it is stable on every stand setting.
- **Depth.** It costs 54 mm more depth than rev10. With the wires on a short edge (still unknown) the packs drop to D 130, about 122 mm behind the dish.
- **Current.** Its 7 A limit leaves +1.5 A over the peak, but in a 60 C box the polyswitch can trip below 5.5 A.
- **Charging.** It needs a second sealed connector per pack, and parallel packs back-feed through their discharge ports.
- **Hardware for the field.** It would need an ideal-diode or charge-bus design before the field.

**Rejected.**

- **v1:** a 232 mm tower that tips at 40 deg.
- **v3:** 336 mm wide, a barrel plug that caps the current near 5 A, and UN38.3 unknown.

## 5. Electrical notes

- **Run the whole Dome on one pack (5.5 A).**
  - v0 +10.5 A.
  - v1 and v2 +1.5 A on paper. Hot, their polyswitch (7 / 7.3 A, about 75 % hold at 60 C) is around 5.2 A, under the peak.
  - v3: the cells say 10 A, but the 5.5 x 2.1 plug is a 5 A part.
- **Parallel packs.** Buy each model in one batch, charge every pack full before connecting, fuse each pack (modelled: 10 A ATO in every pack).
  - **v2 riskier.** Separate charge and discharge ports: the discharge FET path is not meant to take charge current from a neighbour pack.
  - **v3 riskier.** Consumer output ports with unknown back-feed behaviour. For either, add an ideal-diode (or Schottky) per pack, or charge only through the charge ports.
- **Charging.**
  - **v0:** max not stated (rev10 charges off-board at 14.6 V).
  - **v1:** 3.3 A max, through the same pair, so through the A-B Powerpole.
  - **v2:** 3.4 A max, through a **separate sealed M12 charge port**, modelled on A's rear face and on each pack's rear face.
  - **v3:** 6 A max, through its **own DC input jack**. In this design that jack is inside a sealed pack, so the packs come off to charge (or add a port).
- **Flying.** v0, v1, v2: UN38.3 passed (vendor titles; ask BatterySpace for the test summaries). v3: **unknown**.
- **v1 polyswitch.** Its trip current falls as it heats. Inside A the air reaches about 60 C in the field (rev10 calc), so it will trip below 7 A.

## 6. Assumptions and unknowns to check

1. **Wire exits (not on the vendor pages).**
   - v1: one 72 x 28 end assumed (the pack works either way round).
   - v2: worst case modelled, all six wires out of a long 137 x 28 edge. A short-edge exit saves 12 mm of depth.
   - v0: the PCM end, as rev10.
   - Exit positions on the face are assumed central.
2. **TalentCell LF4011.** Output connector type, face and current rating unknown; modelled as a 5.5 x 2.1 right-angle plug with a printed clip, on a 105 x 90 face (worst case, costs pack width). Whether its output needs a **button press** after a cut-off is unknown. A button-access zone is reserved, but the battery is sealed inside A and the packs, so a silicone push-through boot would be needed. Dimensions are a retailer listing.
3. **Boost converter:** a 75 x 50 x 25 box, mass about 150 g, both assumed. Its real size moves A's depth in every variant, because the A battery sits on top of it in v0 and v3.
4. **Battery masses:** the vendor and the brief disagree. v1 is 726 (vendor) against 714 (brief), and v2 is 751 (vendor) against 880 (brief); the heavier is used.
5. **Envelopes.** The battery envelopes are vendor sizes, not measured. 18 AWG OD 2.2 mm and the 2 x 18 AWG DC cable OD 4.5 mm are assumed.
6. **Other part sizes.** WAGO 221-415 at 29.9 x 18.6 x 8.5 and ATO holders at 42 x 14 x 15 (estimates, as rev10). The Southco hinge leaf drawing is still unverified (rev10).
7. **Dropped from A (not in the brief's list):** the GV-5 MPPT reserve and the optional USB WiFi. The rev10 harness channels were replaced by modelled leads.
8. **Common underside.** A and the packs share one depth. A could be shallower than its packs (v1: 232 vs 240, v2: 108.5 vs 140) if the rail and connector are re-referenced.

## 7. Checks that could not be run

- **Physical fit.** Battery dimensions, wire exits, slide feel and the Powerpole mate need the real parts and prints. None have been ordered or printed for these tests.
- **Thermal.** Not recomputed per variant. The deeper boxes (v1, v2) hold more air and wall area, but in v0 and v3 the battery sits right over the boost.
- **Strength / FEA.** Not run. The deeper shells (up to 240 mm walls) are much less stiff than rev10, and the kickstand hinge SF uses the catalogue torque only.
- **Dish interference on the left half** is by symmetry. OCC booleans fail on the left half of Starlink's STEP, so only the right half is checked.
- **Wind, tree strap, water ingress.** Not modelled. Neither is the TalentCell's internal behaviour (button, back-feed): no datasheet found.
- **Printability.** Overhangs and bed fit of the new deep shells are not checked. v1's A shell (237 mm tall as printed) and pack bases (227 mm) are close to the P1P's 250 mm build height.

## 8. Orientation study (at least three orientations each, before any CAD)

### v0 rev10 brick

In A:

| option | D needed (mm, hand estimate) | verdict |
| --- | --- | --- |
| flat across x, 65 along y, 56 deep (rev10 orientation) | 94.0 | rejected: the front corners hit the tip taper (inner wall at x 72.1 where y -61.3) once there is 2 mm round the brick, and the PCM end has 3.6 mm to the wall where the leads need 11.7 to bend |
| flat across x, 56 along y, 65 deep, A widened to +-79 (CHOSEN) | 103.0 | fits behind the tip taper and leaves 11.7 mm at the PCM end; A 6.8 mm wider than rev10; the packs are over the rev10 envelope anyway (2 mm clearance) |
| standing (140 deep) | 161.0 | rejected: 58 mm deeper than the chosen layout |
| 140 along y | - | rejected: 140 + 2 + 2 + 11.7 lead room does not fit between the Pi stack (y -128.3) and the well |

In each pack (every axis order, sorted: rows that pass rule (a) first, by depth; when none passes, the least-wide option is used):

| across x | along slide | deep | pack reaches x | front y | D needed | rule (a) | why not |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 56 | 140 | 65 | 143.2 | -17.3 | 85.1 | **no** | too wide: packs reach x 143.2 (rev10 136.4, dish 130) |
| 56 | 65 | 140 | 143.2 | -92.3 | 169.8 | **no** | too wide: packs reach x 143.2 (rev10 136.4, dish 130) |
| 65 | 140 | 56 | 152.2 | -17.3 | 76.1 | **no** | too wide: packs reach x 152.2 (rev10 136.4, dish 130) |
| 65 | 56 | 140 | 152.2 | -101.3 | 169.8 | **no** | too wide: packs reach x 152.2 (rev10 136.4, dish 130) |
| 140 | 65 | 56 | 236.9 | -92.3 | 76.1 | **no** | too wide: packs reach x 236.9 (rev10 136.4, dish 130) |
| 140 | 56 | 65 | 236.9 | -101.3 | 85.1 | **no** | too wide: packs reach x 236.9 (rev10 136.4, dish 130) |

### v1 R567 stick

In A:

| option | D needed (mm, hand estimate) | verdict |
| --- | --- | --- |
| flat along y (210 along y) | - | rejected: A's inside is 186 mm long; the stick plus clearance and lead room is 226 |
| flat across x | - | rejected: A's inside is 147 mm wide |
| standing 210 deep on the plate's right strip (CHOSEN) | 231.7 | the packs need D 240 anyway, so A matches them |

In each pack (every axis order, sorted: rows that pass rule (a) first, by depth; when none passes, the least-wide option is used):

| across x | along slide | deep | pack reaches x | front y | D needed | rule (a) | why not |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28 | 72 | 210 | 111.8 | -85.3 | 239.8 | yes |  |
| 72 | 28 | 210 | 155.8 | -129.3 | 239.8 | **no** | too wide: packs reach x 155.8 (rev10 136.4, dish 130) |
| 28 | 210 | 72 | 111.8 | 52.7 | 92.1 | **no** | too long: pack front at y 52.7 crosses the dish's halfway line (y 0) (or the tail drops 53 mm below rev10's) |
| 72 | 210 | 28 | 155.8 | 52.7 | 48.1 | **no** | too wide: packs reach x 155.8 (rev10 136.4, dish 130); too long: pack front at y 52.7 crosses the dish's halfway line (y 0) (or the tail drops 53 mm below rev10's) |
| 210 | 72 | 28 | 303.5 | -85.3 | 48.1 | **no** | too wide: packs reach x 303.5 (rev10 136.4, dish 130) |
| 210 | 28 | 72 | 303.5 | -129.3 | 92.1 | **no** | too wide: packs reach x 303.5 (rev10 136.4, dish 130) |

### v2 K157 plate

In A:

| option | D needed (mm, hand estimate) | verdict |
| --- | --- | --- |
| flat 137 across x, 110 along y | - | rejected: 141 + 11.7 lead room is wider than A's 147 mm inside, and 110 along y hits the tip taper in front of the Pi |
| flat 110 across x, 137 along y, below the Pi layer (CHOSEN) | 108.5 | A could be 108.5 deep; it is 142 because the packs need it (one common underside) |
| on edge 137 across, 110 deep | 148.0 | rejected: stands on the boost; 40 mm deeper |

In each pack (every axis order, sorted: rows that pass rule (a) first, by depth; when none passes, the least-wide option is used):

| across x | along slide | deep | pack reaches x | front y | D needed | rule (a) | why not |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28 | 137 | 110 | 111.8 | -20.3 | 139.8 | yes |  |
| 28 | 110 | 137 | 111.8 | -47.3 | 166.8 | yes |  |
| 110 | 137 | 28 | 203.5 | -20.3 | 48.1 | **no** | too wide: packs reach x 203.5 (rev10 136.4, dish 130) |
| 110 | 28 | 137 | 203.5 | -129.3 | 157.1 | **no** | too wide: packs reach x 203.5 (rev10 136.4, dish 130) |
| 137 | 28 | 110 | 220.8 | -129.3 | 139.8 | **no** | too wide: packs reach x 220.8 (rev10 136.4, dish 130) |
| 137 | 110 | 28 | 230.5 | -47.3 | 48.1 | **no** | too wide: packs reach x 230.5 (rev10 136.4, dish 130) |

### v3 TalentCell LF4011

In A:

| option | D needed (mm, hand estimate) | verdict |
| --- | --- | --- |
| flat 70 deep (105 x 90 in plan) | 125.0 | rejected: its front reaches the well and the Starlink lead room unless it drops below them (t 46), which makes A 160+ deep; also the plug then points into the cover |
| standing 105 deep, 90 across | 143.0 | rejected: 15 mm deeper than the chosen |
| standing 90 deep, 105 across, 70 along y, plug toward the tip (CHOSEN) | 128.0 | plug room 16 mm ahead of it, short of the Starlink lead room |

In each pack (every axis order, sorted: rows that pass rule (a) first, by depth; when none passes, the least-wide option is used):

| across x | along slide | deep | pack reaches x | front y | D needed | rule (a) | why not |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 70 | 105 | 90 | 167.8 | -52.3 | 110.1 | **no** | too wide: packs reach x 167.8 (rev10 136.4, dish 130) |
| 70 | 90 | 105 | 167.8 | -67.3 | 125.1 | **no** | too wide: packs reach x 167.8 (rev10 136.4, dish 130) |
| 90 | 105 | 70 | 173.8 | -52.3 | 104.1 | **no** | too wide: packs reach x 173.8 (rev10 136.4, dish 130) |
| 90 | 70 | 105 | 173.8 | -87.3 | 125.1 | **no** | too wide: packs reach x 173.8 (rev10 136.4, dish 130) |
| 105 | 90 | 70 | 188.8 | -67.3 | 104.1 | **no** | too wide: packs reach x 188.8 (rev10 136.4, dish 130) |
| 105 | 70 | 90 | 188.8 | -87.3 | 110.1 | **no** | too wide: packs reach x 188.8 (rev10 136.4, dish 130) |

