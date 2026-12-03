# Floorplan handoff to the enclosure session, round 24 (3 Dec 2026)

**Status: NOT A PASSING LAYOUT.** No band depth passes all 36 checks of checker V8. Delivered plan: `state/placement/layout_V12_D96.json`
(generator `scripts/floorplan_gen_v12.py 96`, netlist V6f, 390 parts). Check: `out/V12_D96_check.txt` = **30 of 36**. Every placement check passes
(inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, zones, metal, posts, heights, isolation, underside...).
Failing: `corridors`, `returns`, `flow`, `shared nets`, `balance`, `routes` (bus and lane checks; see "Routing items" below and `state/placement/PACKING.md`
"Round 24"). Drawing for the owner: `out/FINAL_floorplan.svg` / `.png` (round 23's V11 drawing: `out/FINAL_floorplan_V11_D96.*`).
Seeded faults of checker V8 on this layout: 5 of 5 caught (`out/seeded_faults_V12_D96.txt`).
Change against round 23 (V11): the A2 cell moved 0.25 mm toward dock L (Xb 133.09..153.09) so that the charger feed to the A1 and A2 charge diodes is
drawn at full width (two 3.75 mm top stubs touching on a 9-via field at (131.125, 63.5); was 0.5 mm: freeze review H1). Nothing else moved.

Frame: Xb / Yb in mm as in `outline_V6.json` (Yb 0 = band lower edge, band top = D, boss / hinge notches at D - 8). Mating = where the plug comes from.

## Band depth

**D = 96 delivered.** D 94 does NOT reach this standard; **D 95 does** (candidate, not adopted: owner's call).
- D 94 blocker: post S5 must stay within 5 mm of (118, D - 3.5), and every place in that circle is 0.42 mm too close to the bank bar (PV-voltage pads
  R603 / C603 under 3 mm creepage; head over the bar's load exit lane). The bar cannot come lower: it sits on the A2 cell, which sits on the A2 front
  end at Yb 26.25, the lowest place where the 6.25 mm PORT2 strip still passes under fuse holder F321. Needs a module change (bar load-exit / R603 group
  or the A2 cell / front end 0.5 mm shorter).
- D 95 candidate: `state/placement/layout_V12_D95.json` (`scripts/floorplan_gen_v12.py 95 --P1F 75.15 --P1H 71.55 --S5X 122.75 --S5Y 91.75`),
  `out/V12_D95_check.txt` 30 of 36 (same six failing, every placement check passes), seeded faults 5 / 5 (`out/seeded_faults_V12_D95.txt`), drawing
  `out/FINAL_floorplan_D95.svg` / `.png`. Differences from D 96: dock R front end and cell 3.8 mm toward A1 (front end Xb 75.15..95.45, cell
  81.05..101.05; the dock R header J401 stays at 71.55..77.95, PORT1 jogs 3.8 mm), post S5 moved 4.77 mm to (122.75, 91.75).
Stack at D 96 (A columns): header 0..25.25, front end 25.5..39.7, cell 40.45..66.97 (A2 40.75..67.27), bank bar 67.27..88.08.

## Connectors

| Ref | What | Courtyard Xb x Yb | Power pins (Xb, Yb) | Mating |
|---|---|---|---|---|
| J201 | PV in, Mini-Fit Jr 2x3 RA | -12.21..2.60 x -24.75..0.50 (module box; right leg top) | 1 PV_NEG (-0.60, -16.90); 3 PV_CONN_P (-9.00, -16.90) | face Yb 0.5, plug from +Yb (unchanged) |
| J401 | dock R, Mini-Fit Jr 2 RA | 71.55..77.95 x 3.00..25.25 | 1 GND (74.75, 17.40); 2 P1_PORT (74.75, 22.90) | plug from -Yb (lower edge) |
| J1201 | Starlink out, JST VH B2PS-VH | 89.75..98.61 x 4.80..22.05 (group 78.95..98.61 x 0..22.05) | 1 GND (96.16, 20.20); 2 SL_OUT (92.20, 20.20) | plug from -Yb; mated plug room ASSUMED = Mini-Fit keep-out (not on file) |
| J301 | battery A1, Mini-Fit Jr 2x2 RA | 108.74..119.00 x 3.00..25.25 | 1 GND (111.69, 17.57); 3 BATA1_P (111.69, 23.07) | plug from -Yb |
| J321 | battery A2, Mini-Fit Jr 2x2 RA | 129.34..139.60 x 3.00..25.25 | 1 GND (132.29, 17.57); 3 BATA2_P (132.29, 23.07) | plug from -Yb |
| J431 | dock L, Mini-Fit Jr 2 RA | 140.60..147.00 x 3.00..25.25 | 1 GND (143.80, 17.40); 2 P2_PORT (143.80, 22.90) | plug from -Yb |
| J1001 | Pi harness, Micro-Fit 43045-2001 (20) | 151.50..165.17 x -51.50..-16.34 (box 147.00..165.17) | pin 1 (160.92, -20.42), rows 3.00 mm; +5 V circuits 9, 10, 19, 20; GND 4, 5, 8, 18; AM_EN 13 (V6f) | plug from -Xb (left leg inner edge) |
| J101 | pack A1 NTC, GH 2 top entry | 99.74..106.70 x 1.00..7.60 | - | top entry |
| J102 | pack A2 NTC, GH 2 top entry | 120.59..127.55 x 1.00..7.60 | - | top entry |
| J402 | dock R wing NTC, GH | 60.42..67.38 x 4.72..11.32 | - | top entry |
| J432 | dock L wing NTC, GH | 152.52..159.48 x 4.97..11.57 | - | top entry |
| J1701 | panel button / LED | 155.00..166.96 x 79.20..85.80 | - | top entry |
| J1401 / J1402 | AudioMoth port | 167.55..178.25 / 150.75..163.95 x -5.60..1.00 | - | top entry |

All lower-edge headers are where round 22 had them (same Xb); none moved.

## Screw posts (moves against the outline file / envelope)

| Post | Layout (Xb, Yb) | Outline file | Moved | Why |
|---|---|---|---|---|
| S1 | (179.70, 44.50) | (179.0, 44.5) | 0.7 mm | dock L cell reaches the left strip (as rounds 21, 22) |
| S11 | (66.30, 33.00) | (71.2, 33.0) | 4.9 mm | dock R front end over its header (as rounds 21, 22) |
| S13 | (105.09, 29.50) | (105.5, 29.5) | 0.4 mm | gap between the dock R and A1 front ends (as rounds 21, 22) |
| S2..S10, S12, S14 | as the outline file | - | none | S5 stays at (118.0, 92.5): the bar was lowered onto the A2 cell so that the PV-voltage pads under it keep 3 mm (a 5 mm S5 move to Xb 123 was tried in T1..T2 and put the post over the bar's load exit) |

No change against round 22. Rests (under the board): R1 (128.34, 20.25) for J321, R2 (141.6, 28.25) for J431, R3 (-4.71, -10.75) for J201.

## Underside

None. Nothing is placed under the board (`underside` PASS: 0 parts). Bottom copper only (buses, returns, ground fill).

## Blocks that moved against round 22 (for the enclosure's height map)

Switch b12_switch: Xb 75.20..95.31, Yb 68.27..79.86 (was 74.0..85.6). Charger-rail parts b01_rail: Xb 93.10..104.60, Yb 80.11..93.21 (was 95.4..108.5 x 73.7..85.2;
parts up to 1.2 mm). Bank bar: Xb 104.85..137.85, Yb 67.27..88.08 (was 108.5..141.5 x 64.3..86.9). Cells: P1 77.25..97.25, A1 109.14..129.14,
A2 133.09..153.09 (round 24; was 132.84), P2 156.44..176.44 (Yb 40.45..67.97 / 66.97 / 67.27). Dock L front end 150.54..170.84 x 25.5..39.7. Every part above 5 mm is still
the four fuse holders (15.0 mm), the charger polymers (12 mm) and the headers.


## Copper weight

Outer copper is 2 oz (decided, freeze review). The checker's width and resistance tables are 1 oz only (no copper-weight input), so the drawn widths
are kept at the 1 oz figures: at 2 oz they are about twice what is needed.

## Routing items (not floorplan blocks; inner 1 is solid ground)

- `returns`: the checker's strip-return model (a ground strip and via field within 7 mm of each bus end). With a solid inner-1 plane the returns are
  the plane; the review asks for plane rules in its place (freeze review M5).
- `balance`, `routes`: BAT_BANK_P1 (dock R drains to the bar), VBAT_SYS and VLOAD_SL not drawn, so BAT_BANK / VBAT_SYS / VLOAD are in two pieces.
- `shared nets`: I2C_A to the Pi cluster, SL_IMON, BAT_BANK pieces (signal lanes; `channels` passes).
- `corridors` / `flow` (Starlink chain, +5V_PI 3.14 mohm, VLOAD_PI 289 mm, dock L charger 4.03 mohm against 3.88: V11 had 3.89; the 0.25 mm narrower A2 / dock L gap left CHG_BUS_P2 5 mm instead of 6): SL_VIN, BAT_BANK_P1, VLOAD_SL
  not drawn through the dock R / A1 gap (Xb 97.25..109.14). Per the freeze review the four gap buses (SL_VIN, BAT_BANK_P1, VLOAD_SL, CHG_BUS_R) should be
  reserved corridors, and since they do not all fit as drawn, the Starlink switch should move beside J1201. NOT done in round 24 (time box): open.
