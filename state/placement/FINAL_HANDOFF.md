> **SUPERSEDED 3 Dec 2026 by `state/placement/HANDOFF_V16b.md` (layout `layout_V16b_D84.json`). History only; do not place from this file.**

# Floorplan handoff to the owner and the enclosure session, round 25, FINAL (3 Dec 2026)

**Status: FROZEN 3 Dec 2026 for Gate 1. 32 of 36 checks of checker V8 (all placement checks pass; 4 routing items listed at the end).** Final plan: `state/placement/layout_FINAL.json`
(= `layout_V13_D95.json`, generator `scripts/floorplan_gen_v13.py 95`, netlist V6g, 390 parts). Check: `out/FINAL_check.txt`.
Every placement check passes (inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, zones, metal, posts, heights,
isolation, underside...), and `balance` and `routes` pass now. Four checks remain, all routing items (list at the end).
Seeded faults of checker V8 on this layout: 5 of 5 caught (`out/FINAL_seeded_faults.txt`). Drawing: `out/FINAL_floorplan.svg` / `.png`
(older drawings kept: `out/FINAL_floorplan_V12_D96.*` = round 24 D 96, `out/FINAL_floorplan_D95.*` = round 24 D 95, `out/FINAL_floorplan_V11_D96.*`).
Trials: `state/placement/PACKING.md` "Round 25". Not reviewed, not placed in KiCad, not committed.

Change against round 24 (V12, D 95): the Starlink switch moved DOWN beside the Starlink header group (freeze review M1 fallback), from the top of the
dock R cell (Xb 75.20..95.31, Yb 68.27..79.86) to the right of the dock R header J401: **Xb 50.75..70.86, Yb 14.25..25.84, turned 180** (tallest part
D1201, 2.45 mm). The top of the dock R cell is now taken by BAT_BANK_P1 and VBAT_SYS (top copper). No other block, connector or post moved.

Frame: Xb / Yb in mm as in `outline_V6.json` (Yb 0 = band lower edge, band top = D, boss / hinge notches at D - 8). Mating = where the plug comes from.

## Band depth

**D = 95 mm** (coordinator's decision for the owner's minimum-protrusion priority). D 94 is blocked by post S5 against the bank bar (PACKING R24).
Stack (A columns): header 0..25.25, front end 25.5..39.7 (A2 26.25..40.45), cell 40.45..66.97 (A2 40.75..67.27), bank bar 67.27..88.08.
D 95 against round 24's D 96: the dock R front end and cell sit 3.8 mm toward A1 (front end Xb 75.15..95.45, cell 81.05..101.05); J401 stays.

## Connectors

| Ref | What | Courtyard Xb x Yb | Power pins (Xb, Yb) | Mating |
|---|---|---|---|---|
| J201 | PV in, Mini-Fit Jr 2x3 RA | -12.21..2.60 x -24.75..0.50 (right leg top) | 1 PV_NEG (-0.60, -16.90); 3 PV_CONN_P (-9.00, -16.90) | face Yb 0.5, plug from +Yb |
| J401 | dock R, Mini-Fit Jr 2 RA | 71.55..77.95 x 3.00..25.25 | 1 GND (74.75, 17.40); 2 P1_PORT (74.75, 22.90) | plug from -Yb (lower edge); PORT1 jogs 3.8 mm to its fuse |
| J1201 | Starlink out, JST VH B2PS-VH | 89.75..98.61 x 4.80..22.05 (group 78.95..98.61 x 0..22.05) | 1 GND (96.16, 20.20); 2 SL_OUT (92.20, 20.20) | plug from -Yb; mated plug room ASSUMED = Mini-Fit keep-out (not on file) |
| J301 | battery A1, Mini-Fit Jr 2x2 RA | 108.74..119.00 x 3.00..25.25 | 1 GND (111.69, 17.57); 3 BATA1_P (111.69, 23.07) | plug from -Yb |
| J321 | battery A2, Mini-Fit Jr 2x2 RA | 129.34..139.60 x 3.00..25.25 | 1 GND (132.29, 17.57); 3 BATA2_P (132.29, 23.07) | plug from -Yb |
| J431 | dock L, Mini-Fit Jr 2 RA | 140.60..147.00 x 3.00..25.25 | 1 GND (143.80, 17.40); 2 P2_PORT (143.80, 22.90) | plug from -Yb |
| J1001 | Pi harness, Micro-Fit 43045-2001 (20) | 151.50..165.17 x -51.50..-16.34 (box 147.00..165.17) | pin 1 (160.92, -20.42), rows 3.00 mm; +5 V circuits 19, 20 (V6g: 9, 10 empty again); GND 4, 5, 8, 18; AM_EN 13 | plug from -Xb (left leg inner edge) |
| J101 | pack A1 NTC, GH 2 top entry | 99.74..106.70 x 1.00..7.60 | - | top entry |
| J102 | pack A2 NTC, GH 2 top entry | 120.59..127.55 x 1.00..7.60 | - | top entry |
| J402 | dock R wing NTC, GH | 60.42..67.38 x 4.72..11.32 (module 55.00..67.38 x 1.00..11.32) | - | top entry |
| J432 | dock L wing NTC, GH | 152.52..159.48 x 4.97..11.57 | - | top entry |
| J1701 | panel button / LED | 155.00..166.96 x 79.20..85.80 | - | top entry |
| J1401 / J1402 | AudioMoth port | 167.55..178.25 / 150.75..163.95 x -5.60..1.00 | - | top entry |

All lower-edge headers stand where rounds 22 to 24 had them; none moved in round 25.

## Screw posts (moves against the outline file / envelope at D 95)

| Post | Layout (Xb, Yb) | Envelope | Moved | Why |
|---|---|---|---|---|
| S1 | (179.70, 44.50) | (179.0, 44.5) | 0.70 mm | dock L cell reaches the left strip |
| S5 | (122.75, 91.75) | (118.0, 91.5) | 4.76 mm | D 95: clear of the bank bar's PV-voltage pads (R603 / C603, 3 mm creepage) and its load-exit lane |
| S11 | (66.30, 33.00) | (71.2, 33.0) | 4.90 mm | dock R front end over its header |
| S13 | (105.09, 29.50) | (105.5, 29.5) | 0.41 mm | gap between the dock R and A1 front ends |
| S2, S3, S4, S6..S10, S12, S14 | as the envelope | - | none | - |

Rests (under the board): R1 (128.34, 20.25) for J321, R2 (141.6, 28.25) for J431, R3 (-4.71, -10.75) for J201. Nothing under the board (`underside` PASS).

## Blocks for the enclosure's height map (changed in round 25 only)

Starlink switch b12_switch: Xb 50.75..70.86, Yb 14.25..25.84 (was 75.20..95.31 x 68.27..79.86), parts up to 2.45 mm. Every part above 5 mm is still
the four fuse holders (15.0 mm), the charger polymers (12 mm) and the headers.

## Copper weight

Outer copper is 2 oz (decided). The checker's width and resistance tables are 1 oz only, so drawn widths are judged at 1 oz.

## Remaining checks (each a routing item; inner 1 is solid ground)

- `corridors` - routing item: VLOAD_SL (bar load exit to the switch, also feeding the Pi tap) is 2.5 mm for 8.7 A (3.9 mm at 1 oz, about 2 mm at 2 oz; 2.0 W at 1 oz) through the one bottom passage under the rail clamp's via field; and SL_VIN takes 76 mm round J401 for ports 26 mm apart (limit 49).
- `flow` - routing item: Starlink chain 43.2 mohm against 15 mohm (VLOAD_SL width and length); dock L charger 4.03 against 3.88 mohm; +5V_PI 3.14 against 2.0 mohm; VLOAD_PI 167 mm against its 60 mm plan target.
- `returns` - routing item: the checker's strip-return model; with a solid inner-1 plane the returns are the plane (freeze review M5 asks for plane rules in its place).
- `shared nets` - routing item: I2C_A lanes to the Pi cluster, CHG_VABS, P2_NTC_ADC have no drawn lane (signal nets; `channels` passes on every cut).
