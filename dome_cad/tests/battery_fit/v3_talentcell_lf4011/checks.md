# Checks: v3_talentcell_lf4011

**Result: PASS, 0 failures.** CAD only (B-rep booleans and distances in CadQuery/OCC). Nothing here is a print, a fit test or a measurement.

## 1. Validity (every printed part one valid solid)

| part | solids | valid | volume cm3 |
| --- | --- | --- | --- |
| a_shell | 1 | True | 257.0 |
| a_cover | 1 | True | 60.7 |
| heat_plate | 1 | True | 26.78 |
| b_side_r | 1 | True | 116.07 |
| b_side_r_lid | 1 | True | 20.47 |
| b_side_l | 1 | True | 116.07 |
| b_side_l_lid | 1 | True | 20.47 |
| stand_panel | 1 | True | 111.33 |
| stand_bar | 1 | True | 28.77 |
| adapter | 1 | True | 51.69 |
| well_cover | 1 | True | 4.45 |
| A_battery_barrel_clip_printed | 1 | True | 1.75 |
| R_pack_battery_barrel_clip_printed | 1 | True | 1.75 |
| L_pack_battery_barrel_clip_printed | 1 | True | 1.75 |

Closure (the shell really reaches the cover; packs end on the common underside):

| what | h | want | ok |
| --- | --- | --- | --- |
| a_shell top floor at h 0 | -0.0 | 0.0 | True |
| a_shell cord tongue into the cover groove (h D - 3 + 0.6) | 125.6 | 125.6 | True |
| a_cover outer face at h D | 128.0 | 128.0 | True |
| b_side_r floor at h D | 128.0 | 128.0 | True |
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
| A battery | 2.0 | a_shell | True |
| R pack battery | 2.0 | b_side_r | True |
| L pack battery | 2.0 | b_side_l | True |

## 4. Containment (51 parts and zones inside A's or a pack's envelope)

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
