# Checks: v5_k157_one_layer

**Result: PASS, 0 failures.** CAD only (B-rep booleans and distances in CadQuery/OCC). Nothing here is a print, a fit test or a measurement.

## 1. Validity (every printed part one valid solid)

| part | solids | valid | volume cm3 |
| --- | --- | --- | --- |
| a_shell | 1 | True | 243.72 |
| a_cover | 1 | True | 158.81 |
| heat_plate | 1 | True | 12.17 |
| b_side_r | 1 | True | 79.4 |
| b_side_r_lid | 1 | True | 34.98 |
| b_side_l | 1 | True | 79.4 |
| b_side_l_lid | 1 | True | 34.98 |
| stand_panel | 1 | True | 281.22 |
| stand_bar | 1 | True | 28.71 |
| adapter | 1 | True | 51.69 |
| well_cover | 1 | True | 4.45 |

Closure (the shell really reaches the cover; packs end on the common underside):

| what | h | want | ok |
| --- | --- | --- | --- |
| a_shell top floor at h 0 | -0.0 | 0.0 | True |
| a_shell cord tongue into the cover groove (h D - 3 + 0.6) | 46.6 | 46.6 | True |
| a_cover outer face at h D | 49.0 | 49.0 | True |
| b_side_r floor at h D | 49.0 | 49.0 | True |
| b_side_r_lid top at PACK_TOP_H | 12.7 | 12.7 | True |

## 2. Interference (common volume > 0.01 mm3)

| a | b | kinds | overlap mm3 | intended |
| --- | --- | --- | --- | --- |
| Powerpole A R | Powerpole B R | bought/bought | 995.4 | yes: mated Powerpole housings (7.5 mm engagement) |
| Powerpole A L | Powerpole B L | bought/bought | 995.4 | yes: mated Powerpole housings (7.5 mm engagement) |

Pairs checked: every printed part, bought part, battery item and reserved zone against every other (bounding boxes first); zone-vs-zone and a battery vs its own foam, leads and plug are skipped.

## 3. Battery clearance (least distance to anything that is not its own foam / leads / plug, >= 2.0 mm)

| battery | least mm | to | ok |
| --- | --- | --- | --- |
| A battery | 2.0 | ATO fuse holder A2 | True |
| R pack battery | 2.0 | b_side_r | True |
| L pack battery | 2.0 | b_side_l | True |

## 4. Containment (66 parts and zones inside A's or a pack's envelope)

All inside.

## 5. Housing vs the Starlink Mini (official STEP, right half)

| part | overlap mm3 | ok |
| --- | --- | --- |
| a_shell | 0.0 | True |
| adapter | 0.0 | True |
| well_cover | 0.0 | True |
| b_side_r | 0.0 | True |
| b_side_r_lid | 0.0 | True |
| stand_panel | 0.0 | True |
| stand_bar | 0.0 | True |
| a_cover | 0.0 | True |

Half-dish solid used: 721.1 cm3 (sanity check that the boolean kept it).
