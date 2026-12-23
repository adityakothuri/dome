# Round 22 handoff to the enclosure session (3 Dec 2026)

**Status: NOT A PASSING LAYOUT.** No band depth passes all 36 floorplan checks yet. This file gives the positions of the best layout so far,
`state/placement/layout_V10_D96.json` at **D 96** (32 of 36 on netlist V6d, 31 of 36 on the V6e working tree; failing: corridors, returns,
flow, shared nets, and balance on V6e). Placement checks (inside, overlap, stretch, screws, posts, rests, bosses, heights, leads, metal) all pass.
Positions may still move when the failing bus checks are solved. Details: `state/placement/PACKING.md` "Round 22".

Frame: Xb / Yb in mm as in `outline_V6.json` (Yb 0 = band lower edge, band top = D, notches at D - 8).

## Band depth

D = 96 (unchanged from round 21). D 94 is blocked at placement level by: the bank bar under the boss notch (Xb 138.6..149), the charger landing
on the dock R front end, post S5 over the bar's load-disconnect parts, and 1.3 mm of lower-edge stretch if the dock R column is moved to clear
the charger (PACKING.md R22.4). D 92 and below need a shorter column stack (header + front end + cell + bar = 86.9 mm).

## Headers (pin positions from the footprint files; mating direction = where the plug comes from)

| Ref | Part | Module box Xb x Yb | Pins (Xb, Yb) | Mating |
|---|---|---|---|---|
| J201 | PV, Mini-Fit Jr 2x3 RA | -12.21..2.60 x -24.75..0.50 (right leg top) | 1 PV_NEG (-0.6, -16.9); 3 PV_CONN_P (-9.0, -16.9) | face Yb 0.5, plug from +Yb (as rounds 17 to 21) |
| J401 | dock R, Mini-Fit Jr 2 RA | 71.55..77.95 x 0..25.25 | 1 GND (74.75, 17.40); 2 P1_PORT (74.75, 22.90) | plug from -Yb (lower edge) |
| J1201 | Starlink, **JST VH B2PS-VH** (new, V6b) | group 78.95..98.61 x 0..22.05; header courtyard 89.75..98.61 | 2 SL_OUT (92.20, 20.20); 1 GND (96.16, 20.20); pitch 3.96 | plug from -Yb; mated plug room NOT ON FILE (VH p.4 "(20.5)" unexplained): Mini-Fit keep-out kept (ASSUMED) |
| J301 | battery A1, Mini-Fit Jr 2x2 RA | 108.74..119.00 x 0..25.25 | 3 BATA1_P (111.69, 23.07); 1 GND (111.69, 17.57) | plug from -Yb |
| J321 | battery A2, Mini-Fit Jr 2x2 RA | 129.34..139.60 x 0..25.25 | 3 BATA2_P (132.29, 23.07); 1 GND (132.29, 17.57) | plug from -Yb |
| J431 | dock L, Mini-Fit Jr 2 RA | 140.60..147.00 x 0..25.25 | 1 GND (143.80, 17.40); 2 P2_PORT (143.80, 22.90) | plug from -Yb |
| J1001 | Pi harness, Micro-Fit 43045-2001 (20) | 147.00..165.17 x -51.50..-16.34 (left leg inner edge) | pin 1 at (160.92, -20.42), rows 3.00 mm | plug from -Xb (enclosure, 2 Dec) |
| J101 / J102 | pack NTC, GH 2 top entry | 99.74..106.70 x 1.0..7.6 / 120.59..127.55 x 1.0..7.6 | - | top entry |
| J402 / J432 | wing NTC inputs (b04_ntc) | 55.00..67.38 x 1.0..11.3 / 147.10..159.48 x 1.25..11.57 | - | top entry |
| J1701 | panel button (ui_button) | 155.00..166.96 x 71.50..85.80 | - | top entry, lead point (184, 64) |
| J1401 / J1402 | AudioMoth port | 147.75..178.25 x -11.90..1.00 | - | top entry |

Starlink header changed against round 21: JST VH instead of the Mini-Fit (7.86 wide, 10.9 deep, 8.5 high, holes 1.65 on 3.96 mm,
connectors.md section 12 row VH). The group is 19.66 wide (was 16.70) and 19.10 deep (was 22.25).

Humidity sensor U1501 moved: box 171.2..173.2 x 22.0..25.6 (was 181.2..183.2 x 17.6..21.3), 29 mm from the vent (184, 51).

## Screw posts (moves against the outline file / envelope)

| Post | Layout (Xb, Yb) | Outline file | Moved |
|---|---|---|---|
| S1 | (179.7, 44.5) | (179.0, 44.5) | 0.7 mm (dock L cell on the left strip; as round 21) |
| S11 | (66.3, 33.0) | (71.2, 33.0) | 4.9 mm (dock R front end over its header; as round 21) |
| S13 | (105.09, 29.5) | (105.5, 29.5) | 0.4 mm (gap between the dock R and A1 front ends; as round 21) |
| S2..S10, S12, S14 | as the outline file (S4 / S5 / S6 at Yb D - 3.5 = 92.5) | - | none |

Rests (under the board): R1 (128.34, 20.25) for J321, R2 (141.6, 28.25) for J431 (round 22: kept off the PORT2 bottom path), R3 (-4.71, -10.75) for J201.
