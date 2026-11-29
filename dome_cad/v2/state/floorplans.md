# Floorplan study (prompt section 5)

28 Nov 2026. Quick parametric blocks, not shell CAD. Source: `layout/floorplans.json`, script `scripts/floorplan_study.py`, drawings `out/views/floorplan_*.png` (to scale, on the dish back, with a side section). Nothing here is printed or measured. Part sizes are datasheet or assumed figures (QUESTIONS.md).

## What the dish does to a box

Measured from Starlink's STEP (1 mm ray-cast, depths in mm behind the recess floor):

- The recess is a flat-floored trapezoid: about 94 mm wide at the port end (y -4), 260 at the bottom edge, 145 long. About 25,600 mm2.
- Beside it the dish back stands proud: 21 mm at the port end, 16 at y -40, 13 at y -60, falling to 2.7 at the side edges. Above the recess it is 22 to 24.
- The flank tops overhang the recess by about 6 mm from y -4 to -56 (the lips the adapter slides under).
- Below the bottom edge (y < -149.5) and past the side edges there is no dish.

Each block sits as low as the dish under its own footprint allows (stepped floor: 1 mm gap to the dish, 3 mm adapter level in the recess, 2.4 floor, 2.4 lid). The outer face is flat at the highest block top. **T is measured behind the recess floor**, so it includes any dish relief under A.

The two tall parts are the battery (28 + 2 = 30) and the Pi stack (31.2 + 0.5). To stay near 37 mm each needs the dish under it to be under about 1 mm proud: the recess floor, or free air. Battery 15,570 mm2 + Pi and its plug room 7,250 mm2 do not pack into the trapezoid (the battery's 139 mm width only clears the lips from y -57 down). So one of them leaves the recess: onto the flank (thicker) or below the dish (hang). The board (16.6 tall) is not the problem: it fits over any flank that is under 15 mm proud.

## Scores

| ID | position | A W x H x T (mm) | A volume (cm3) | kit W x H x T | B past each dish side | A hangs below dish | governs T | PCB mm2 | harness pi / bat / dockL / dockR / MC4 / right ports / Starlink (mm) | kit CoM x, y | moment about latch (N m) | A / kit mass (kg) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | as placed (dy 0) | 294 x 132 x 56.3 | 2184 | 542 x 132 x 56.3 | 145 / 137 | 0 | pi_plug (dish 18.8) | 7000 | 37 / 105 / 249 / 35 / 229 / 35 / 122 | -21, -86 | 1.21 | 1.59 / 2.87 |
| F1b | as placed (dy 0) | 295 x 132 x 53.8 | 2095 | 543 x 132 x 53.8 | 142 / 141 | 0 | bat (dish 18.0) | 7000 | 183 / 34 / 35 / 250 / 35 / 225 / 128 | 1, -86 | 1.21 | 1.59 / 2.87 |
| F2 | as placed (dy 0) | 149 x 247 x 61.1 | 2250 | 397 x 247 x 61.1 | 68 / 68 | 0 | pi (dish 23.6) | 7000 | 37 / 55 / 122 / 54 / 221 / 172 / 42 | -1, -41 | 0.05 | 1.56 / 2.84 |
| F3 | as placed (dy 0) | 294 x 132 x 56.3 | 2184 | 542 x 132 x 56.3 | 137 / 145 | 0 | pi_plug (dish 18.8) | 7000 | 37 / 105 / 35 / 249 / 35 / 224 / 122 | 21, -86 | 1.21 | 1.59 / 2.87 |
| F4 | as placed (dy 0) | 222 x 195 x 37.8 | 1640 | 470 x 195 x 37.8 | 142 / 68 | 90 | bat (dish 0.0) | 7000 | 54 / 34 / 35 / 178 / 98 / 216 / 155 | -26, -136 | 2.67 | 1.64 / 2.92 |
| F4s | as placed (dy 0) | 288 x 157 x 43.2 | 1953 | 536 x 157 x 43.2 | 142 / 134 | 52 | pi_plug (dish 10.7) | 7000 | 176 / 34 / 35 / 243 / 60 / 243 / 155 | -1, -122 | 2.28 | 1.67 / 2.95 |
| F5 | as placed (dy 0) | 288 x 185 x 41.4 | 2203 | 536 x 185 x 41.4 | 134 / 142 | 28 | pi_plug (dish 14.6) | 7000 | 176 / 34 / 243 / 35 / 223 / 35 / 155 | 1, -96 | 1.58 | 1.77 / 3.05 |
| F6 | as placed (dy 0) | 217 x 195 x 38.3 | 1621 | 465 x 195 x 38.3 | 139 / 66 | 82 | pcb_plug (dish 15.9) | 7000 | 51 / 33 / 35 / 172 / 98 / 210 / 143 | -30, -130 | 2.18 | 1.27 / 2.55 |

Thickness against hang, per floorplan (slide the whole arrangement down the dish):

- F1: hang 0 -> T 60.9, hang 0 -> T 58.6, hang 0 -> T 56.3, hang 15 -> T 51.5, hang 30 -> T 49.1, hang 45 -> T 46.8, hang 60 -> T 44.5, hang 75 -> T 42.1, hang 90 -> T 39.7
- F1b: hang 0 -> T 58.4, hang 0 -> T 56.1, hang 0 -> T 53.8, hang 15 -> T 51.5, hang 30 -> T 50.7, hang 45 -> T 49.3, hang 60 -> T 47.0, hang 75 -> T 44.6, hang 90 -> T 42.2
- F2: hang 0 -> T 61.1, hang 0 -> T 61.1, hang 0 -> T 61.1, hang 15 -> T 61.1, hang 30 -> T 61.1, hang 45 -> T 61.1, hang 60 -> T 61.1, hang 75 -> T 61.1, hang 90 -> T 60.1
- F3: hang 0 -> T 60.9, hang 0 -> T 58.6, hang 0 -> T 56.3, hang 15 -> T 51.5, hang 30 -> T 49.1, hang 45 -> T 46.8, hang 60 -> T 44.5, hang 75 -> T 42.1, hang 90 -> T 39.7
- F4: hang 60 -> T 54.6, hang 76 -> T 52.3, hang 90 -> T 37.8, hang 106 -> T 37.8, hang 120 -> T 37.8, hang 136 -> T 37.8, hang 150 -> T 37.8, hang 166 -> T 37.8, hang 180 -> T 37.8
- F4s: hang 22 -> T 54.6, hang 38 -> T 52.3, hang 52 -> T 43.2, hang 68 -> T 40.9, hang 82 -> T 38.5, hang 98 -> T 37.8, hang 112 -> T 37.8, hang 128 -> T 37.8, hang 142 -> T 37.8
- F5: hang 0 -> T 54.6, hang 12 -> T 52.3, hang 28 -> T 41.4, hang 42 -> T 39.1, hang 58 -> T 37.8, hang 72 -> T 37.8, hang 88 -> T 37.8, hang 102 -> T 37.8, hang 118 -> T 37.8
- F6: hang 52 -> T 46.8, hang 66 -> T 44.5, hang 82 -> T 38.3, hang 96 -> T 36.8, hang 112 -> T 34.5, hang 126 -> T 32.2, hang 142 -> T 31.5, hang 156 -> T 31.5, hang 172 -> T 31.5

Columns: "B past each dish side" assumes a B shell 124 mm out from A's wall and 139 along it (assumed until the pack is measured). Harness lengths are nearest-edge Manhattan distances plus 30 mm for the two ends. Masses are estimates (ASA shell by plan area, K157 880 g, B pack 640 g with shell).

Every port in section 3 fits in every floorplan on depth alone (32 mm bay behind the bottom wall, assumed until the vendor drawings are read). In F1 to F3 and F1b the bottom wall sits on the dish's bottom edge, so the downward plugs are level with the edge the kit stands on. In F4 / F6 the bays are either side of the Pi in the hanging row, 90 mm of free air round them.

Dish collision clearance is 1.0 mm by construction in this study (each block floats 1 mm over the highest dish point under it). The real minimum gap comes from the shell CAD against the STEP in Phase 3.

## Reading it

| Family | T behind the recess floor | Hang below the dish | A plan | Comment |
|---|---|---|---|---|
| On the dish, one row (F1, F1b, F3) | 54 to 56 | 0 | 294 x 132 | Kit 542 wide with both B packs. Twice the dish width |
| On the dish, two rows (F2) | 61 | 0 | 149 x 247 | Narrowest kit (397), but the top row sits where the dish is 22 to 24 proud |
| Keel + shelf + hang (F4) | **37.8** | 90 | 222 x 195 | Thinnest with the parts as owned. A is 37 mm off-centre (board shelf on one side) |
| F4s, single NVMe Base | 43 | 52 | 288 x 157 | Wide; the Pi's plug room rides up the flank |
| F5, SSD off the stack | 41 | 28 | 288 x 185 | Wide, and needs a PCIe FFC extension (prompt lever 5: only with Adi's approval) |
| F6, 19 mm pack inside A | 38.3 | 82 | 217 x 195 | Saves 0 mm (the Pi and the shelf set T), loses 26 Wh, saves about 370 g |

- **F3 against F1:** same size by symmetry. F3 puts the board next to the right dock and the right-corner ports (35 mm harnesses) and the MC4 pair 224 mm away; F1 is the reverse.
- **Prompt rule 2.3:** the Pi stack is not under 22 mm, so the K157 stays (D3). F6 confirms the thinner pack buys nothing.
- **Precedent:** battery-fit test v5 (9 Nov, K157 flat, one layer) came out 200 wide, 49 deep, hanging 160 mm. F4 is 11 mm thinner and hangs 70 mm less because the board rides the flank and the battery sits on the recess floor.

## Recommendation for Gate 1: F4

Battery on the recess floor (x +-69.5, y -170 to -58), board on the shelf over the left flank (70 x 100, portrait; left so the PV lead from the MC4 bay is about 100 mm, asked for by the PCB session), Pi + NVMe row below the battery with the MC4 bay on its left and the button / M8 / USB bay on its right, all facing down in free air.

Why: it is the only family that reaches the 37 mm target (37.8: 3 adapter + 2.4 floor + 30 battery + 2.4 lid) with the parts as owned, and it has the smallest volume (1,640 cm3 against 2,100 to 2,250). It also gives every downward port 90 mm of free air, which the on-dish plans cannot.

What it costs:
- A hangs 90 mm below the dish's bottom edge (TEDx hung 43). Kit height on the dish 299 + 90 = 389 mm.
- A's top edge is at y -53: only the top 97 mm of A is over the dish. The latch is in that zone (divots at y -43 and -73), so the adapter reaches 10 mm above A's top edge into the recess tip.
- A is off-centre (x -148 to +74.5) unless the right side gets a matching shelf (then 296 wide, with a free 70 x 112 bay for desiccant, the dock harness and the MC4 leads). Open at Gate 1.
- Centre of mass 93 mm below the latch: 2.7 N m on the latch and rails against 1.2 for the on-dish plans. The backup strap takes it on a tree.

Not solved by any floorplan: with B packs on A's side walls the kit is 465 to 545 mm wide on a 260 mm dish. That comes from the prompt's dock positions, not from A.
