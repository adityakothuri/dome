# Floorplan handoff to the enclosure session, round 23 (3 Dec 2026)

**Status: NOT A PASSING LAYOUT.** No band depth passes all 36 checks of checker V8. This is the best layout of round 23, the plan frozen for the
owner's morning review: `state/placement/layout_V11_D96.json` (generator `scripts/floorplan_gen_v11.py`, netlist V6f at 9fe0dae, 390 parts).
Check: `out/V11_D96_check.txt` = **30 of 36**. Every placement check passes (inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses,
access, metal, posts, heights, isolation, underside...). Failing: `corridors`, `returns`, `flow`, `shared nets`, `balance`, `routes` (bus and lane checks:
exact lines in the check file and in `state/placement/PACKING.md` "Round 23"). Positions below may still move when those are solved. Drawing for the owner:
`out/FINAL_floorplan.svg` / `out/FINAL_floorplan.png`. Seeded faults of checker V8 on this layout: 5 of 5 caught (`out/seeded_faults_V11_D96.txt`).

Frame: Xb / Yb in mm as in `outline_V6.json` (Yb 0 = band lower edge, band top = D, boss / hinge notches at D - 8). Mating = where the plug comes from.

## Band depth

**D = 96** (unchanged from rounds 21 and 22). Smaller D was NOT tried: the task allows a smaller D only after a passing one, and none passes.
What the stack is now at D 96 (A columns): header 0..25.25, front end 25.5..39.7, cell 40.45..66.97 (A2 40.75..67.27), bank bar 67.27..88.08.
The cells grew for V6f (pack nodes 12.6 A: 6.5 mm strips and 7.8 mm entry lanes; A cell 23.7 -> 26.5 mm deep, dock 26.9 -> 27.5); the bar shrank
22.6 -> 20.8 mm (bank lane 8.3 -> 6.5 mm for BAT_BANK 12.6 A). The bar now stands at Xb 104.85..137.85, clear of the boss notch (Xb 138.6..149),
so its top (88.1) may exceed D - 8. For D 94 the bar top must come under 89.25 - 2 = 87.25 near post S5 (keep-out) and the stack must lose about 1 mm;
for D 92 and below about 3 mm or more (bar beside the bank lane or cell small parts on the underside: not tried this round).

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
A2 132.84..152.84, P2 156.44..176.44 (Yb 40.45..67.97 / 66.97 / 67.27). Dock L front end 150.54..170.84 x 25.5..39.7. Every part above 5 mm is still
the four fuse holders (15.0 mm), the charger polymers (12 mm) and the headers.
