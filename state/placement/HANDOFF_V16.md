# Floorplan handoff to the owner and the enclosure session, round 28, V16 DRAFT (3 Dec 2026)

**Status: DRAFT, not reviewed, not placed in KiCad.** Plan: `state/placement/layout_V16_D84.json` (generator `scripts/floorplan_gen_v16.py 84`,
netlist V7, outline `state/placement/outline_V8.json`, unchanged). Check: `out/V16_D84_check.txt`, **33 of 36** checks of checker V9
(`scripts/floorplan_pack_v9.py`; its changes against V8 are in overnight/STATE.md round 28, for the owner to accept). Seeded faults 12 of 12
(`out/V16_seeded_faults.txt`). Drawing `out/V16_floorplan.svg` / `.png`. Trials: `state/placement/PACKING.md` "Round 28".
**Against V15 for the enclosure: outline, D, posts, rests and every connector unchanged.** Moved: charger-rail parts 2.0 mm up, ADC unchanged, dock L
cell 0.2 mm down, panel button (J1701) 0.33 mm up (rows marked below).

Frame: Xb / Yb in mm (Yb 0 = band lower edge, band top = D, boss / hinge notches at D - 8). Mating = where the plug comes from.

## Band depth and outline

**D = 84 mm** (the enclosure envelope's minimum; was 89 in V14, 95 in FINAL). Overall Xb -22..190, Yb -60..84 = **212 x 144 mm**, **16 453 mm2**
(V14: 212 x 149, 19 355 mm2). Top-box fill 69.9 %.
Stack (A columns): header 0..25.25, front end 25.5..39.7 (A2 26.25..40.45), cell 40.45..67.07 (A2 40.75..67.12), bank bar 67.12..77.37.
Outline V8 = V7 trimmed (every trim smaller than V7; polygon in the file, valid for D 76 to 91.5):
- lower right of the band: edge at Yb D-52 (32.0) for Xb 20..57.65, at Yb D-62.32 (21.68) for Xb 57.65..68.5, at Xb 68.5 down to Yb 0; at Xb 20 from Yb 32 down to the right leg (PV overhang ends at Xb 20);
- lower left: edge at Xb 160.25 from Yb 1.75 to 24.75, at Yb 1.75 from Xb 160.25 to 179, at Xb 179 down to Yb 0.5 (the lower left strip and the corner are gone);
- upper left strip: Xb 174..178.25, Yb 39.5..68.9 (was 174..178, 39.5..70);
- unchanged: legs, right strip removal of V7, notches and hinge cut-outs (move with D), plug edges, the AudioMoth lead gap (lead still arrives at (174, 30.5)).

## Connectors (none of the lower-edge headers moved since V14)

| Ref | What | Courtyard Xb x Yb | Power pins (Xb, Yb) | Mating |
|---|---|---|---|---|
| J201 | PV in, Mini-Fit Jr 2x3 RA | -12.21..2.60 x -24.75..0.50 (right leg top) | 1 PV_NEG (-0.60, -16.90); 3 PV_CONN_P (-9.00, -16.90) | face Yb 0.5, plug from +Yb |
| J401 | dock R, Mini-Fit Jr 2 RA | 71.55..77.95 x 3.00..25.25 | 1 GND (74.75, 17.40); 2 P1_PORT (74.75, 22.90) | plug from -Yb |
| J1201 | Starlink out, JST VH B2PS-VH | 89.75..98.61 x 4.80..22.05 (group 78.95..98.61 x 0..22.05) | 1 GND (96.16, 20.20); 2 SL_OUT (92.20, 20.20) | plug from -Yb |
| J301 | battery A1, Mini-Fit Jr 2x2 RA | 108.74..119.00 x 3.00..25.25 | 1 GND (111.69, 17.57); 3 BATA1_P (111.69, 23.07) | plug from -Yb |
| J321 | battery A2, Mini-Fit Jr 2x2 RA | 129.34..139.60 x 3.00..25.25 | 1 GND (132.29, 17.57); 3 BATA2_P (132.29, 23.07) | plug from -Yb |
| J431 | dock L, Mini-Fit Jr 2 RA | 140.60..147.00 x 3.00..25.25 | 1 GND (143.80, 17.40); 2 P2_PORT (143.80, 22.90) | plug from -Yb |
| J1001 | Pi harness, Micro-Fit 43045-2001 (20) | 151.50..165.17 x -51.50..-16.34 (box 147.00..165.17) | pin 1 (160.92, -20.42), rows 3.00 mm (pin assignment may change for more GND circuits; footprint and position do not) | plug from -Xb (left leg inner edge) |
| J101 | pack A1 NTC, GH 2 top entry | 120.59..127.55 x 8.25..14.85 (**moved**, was 99.74..106.70 x 1..7.6) | - | top entry |
| J102 | pack A2 NTC, GH 2 top entry | 120.59..127.55 x 1.00..7.60 | - | top entry |
| J402 | dock R wing NTC, GH | 63.82..70.78 x 26.15..32.75 (**moved**, module 58.40..70.78 x 22.43..32.75) | - | top entry |
| J432 | dock L wing NTC, GH | 152.52..159.48 x 4.97..11.57 | - | top entry |
| J1701 | panel button / LED, GH 6 | 160.86..172.82 x 68.65..75.25 (**V16: 0.33 mm up**, module 154.50..172.82 x 68.65..75.25) | - | top entry |
| J1401 / J1402 | AudioMoth port | 167.55..178.25 / 150.75..163.95 x -5.60..1.00 | - | top entry |

## Screw posts (5; owner: 4 to 6; reach rule relaxed)

| Post | (Xb, Yb) at D 84 | Outline token | Change against V7 |
|---|---|---|---|
| S3 | (135.0, 80.5) | (135, D-3.5) | **moved** from (170, D-11.5): the band over the dock L cell holds the button and the dock L bank feed; last top-edge place before the boss notch at 138.6 |
| S4 | (40.0, 80.5) | (40, D-3.5) | none |
| S13 | (124.2, 21.0) | fixed | **moved** from (105.09, 29.5): the passage between the dock R and A1 front ends carries the load buses; now between J301 and J321 over their NTC headers |
| S8 | (16.0, -33.0) | fixed | none |
| S9 | (150.5, -56.5) | fixed | none |

Reach: furthest board point (190, 0) is 68.9 mm from a post (checker limit 45 relaxed by the owner, overnight/STATE.md).
Rests (under the board): R1 (70.55, 24.25) for J401, R2 (141.6, 28.25) for J431, R3 (-4.71, -10.75) for J201. Nothing under the board.

## Blocks for the enclosure's height map (moved or new against V14)

| Block | Xb | Yb | Tallest |
|---|---|---|---|
| Starlink switch (b12_switch_v7) | 98.61..106.24 | 4.07..25.25 | 2.45 (D1201) |
| bank bar (b03_bar_v7) | 101.85..134.85 | 67.12..77.37 | 2.8 (D301) |
| charger-rail parts (turned 180) | 88.75..101.85 | **70.20..81.70 (V16: 2.0 mm up)** | 1.2 |
| charger (b01_charger_a_v7, 42.5 deep) | 0.80..75.14 | 32.75..75.25 | 12.0 (polymers) |
| A2 NTC comparator strip | 43.50..66.53 | 75.25..82.06 | 1.4 |
| ADC | 77.00..86.02 | 69.00..72.50 | 1.1 |
| panel button group | 154.50..172.82 | **68.65..75.25 (V16)** | 4.2 (J1701, counts 12.3 with mated plug and wire) |
| dock L cell / front end | 157.49..177.49 / 151.59..171.89 | **40.25..67.87 (V16)** / 25.50..39.70 | 15.0 (fuse holder) |
| Pi signal cluster | 176.50..187.59 | -45.60..-42.06 | 8.6 (JP1001) |
Parts over 5 mm are as before: four fuse holders 15.0, charger polymers 12 / 7, headers, JP1001 8.6, L101 6.5.

## Copper (V16: drawn for the decided stack-up, 2 oz outer / 1 oz inner, D-031; checker V9 reads it from the layout's `stackup`)
Inner 1 is one solid GND plane (layout `gnd_plane`): no ground-return strips; GND via fields at the charger low sides (Q102, Q103: 9 vias each), the
Pi buck (U1001: 11), the PV reverse FET (Q201: 8). Charger rail CHG_BUS: 12 mm bottom trunk Yb 34..46 under the front ends / cell bottoms, branches 8 /
8 / 4.5 mm; charger rail to A1 2.23 mohm, to dock L 2.89 mohm (target 3.88). BAT_BANK 13-via fields over both dock cells' Dd tabs. No power net on an
inner layer. Every bus is at least the 2 oz width of `state/calcs/bus_widths_v7.md`.

## Open (checks failing; detail in PACKING.md Round 28)
- `shared nets`: lanes for CHG_VABS (charger to J1001) and P2_NTC_ADC (dock L NTC to the ADC) not drawn (router order; no physical limit shown).
- `corridors`: lane CHG_TS2_LEAD 229 mm against 217 mm allowed.
- `reach`: relaxed.
