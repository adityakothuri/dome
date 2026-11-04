# Print list: Dome v53 adjustable wedge (A + two slide-on side packs)

STLs in `stl/print/` are already in print orientation (bed face at z 0). ASA: 0.2 mm layers, 4 walls, 5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10). Overhangs here are faces steeper than 50° from vertical: bridges up to 11 mm (pocket roofs, connector windows, screw-seat rings), detail in `reports/audit_B_v11.md`.

Print the adapter and A shell first and trial-fit them on the dish (slide-in, latch) before the packs.

| File | Qty | Orientation | Supports | Size mm | Bed contact mm² | Overhang faces | Solid mass g |
|---|---|---|---|---|---|---|---|
| `dome_v53_a_shell.stl` | 1 | dish side down | flank steps only (build plate only) | 141 x 191 x 103 | 5977 | 63 | 192 |
| `dome_v53_a_cover.stl` | 1 | outer face down | in the leg pocket and barrel relief (flat 4.5 mm recess, inside A's footprint only) | 141 x 196 x 30 | 13994 | 3 | 96 |
| `dome_v53_adapter.stl` | 1 | base-side face down, latch teeth up | none | 141 x 147 x 4 | 17302 | 0 | 52 |
| `dome_A_v41_release_key.stl` | 1 | flat, channel side up | none | 86 x 123 x 3 | 3118 | 0 | 7 |
| `dome_v53_b_side_r.stl` | 1 | open rim down | inside, under the dish-shaped top skin | 78 x 166 x 101 | 661 | 16 | 79 |
| `dome_v53_b_side_l.stl` | 1 | open rim down | inside, under the dish-shaped top skin | 78 x 166 x 101 | 661 | 16 | 79 |
| `dome_v53_b_side_r_lid.stl` | 1 | outer face down | none | 58 x 151 x 2 | 8744 | 0 | 15 |
| `dome_v53_b_side_l_lid.stl` | 1 | outer face down | none | 58 x 151 x 2 | 8744 | 0 | 15 |
| `dome_v53_leg_foot.stl` | 1 | outer lip down (TPU 95A) | none | 90 x 16 x 6 | 1317 | 0 | 5 |

Solid mass is the solid volume at ASA density; at 4 walls / 5 shells / 15 % infill the printed parts weigh roughly 50 to 80 % of it.

Not printed: leg plate (4 mm 6061, laser cut from step/dome_v53_leg_plate.step); heat insert (6061-T6, machined from step/dome_v53_heat_insert.step, black anodised, 4 x M3 tapped blind, bonded in the cover with MS polymer); hinge knuckle and the two barrel halves (6061-T6, machined, hard anodised, from step/dome_v53_hinge_*.step: 36 square dog teeth on the knuckle's left face and the left half's right face); bought: M6 x 60 A4 socket cap screw, 30 mm knurled M6 thumbwheel (stainless), M6 wave spring, 2 x M4 x 30 A4 cap screws + M4 brass inserts (knuckle), 2 x M4 x 30 A4 (tongue cross bolts), 24 LiFePO4 26650 4.0 Ah cells + 3 printed holders + 3 4S BMS, connectors (2 plugs + 2 sockets, potted in epoxy), fuses, inserts, screws, 1.5 mm insulating gap pad, 1.5 mm silicone cord, MS polymer for the pack lids and the insert.
