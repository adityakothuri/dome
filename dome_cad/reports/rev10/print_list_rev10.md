# Print list: Dome P1 rev10 (A + two slide-on side packs + kickstand)

STLs in `stl/print/rev10/` are already in print orientation (bed face at z 0). ASA: 0.2 mm layers, 4 walls, 5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10). Overhangs are faces steeper than 50° from vertical (bridges over insert holes, windows and pockets).

Changed from rev9: a_cover, stand_bar, and the new sensor_box. Every other part is identical to rev9: if you already printed those, keep them.

| File | Qty | Orientation | Supports | Size mm | Bed contact mm² | Overhang faces | Solid mass g |
|---|---|---|---|---|---|---|---|
| `dome_p1r10_a_shell.stl` | 1 | dish side down | in the two rear-corner connector pockets, under the pocket housings and the Powerpole sleeves, and the v41 flank-rail steps (as rev9) | 151 x 191 x 84 | 24368 | 49 | 218 |
| `dome_p1r10_a_cover.stl` | 1 | outer face down | none | 151 x 190 x 3 | 18990 | 0 | 60 |
| `dome_p1r10_adapter.stl` | 1 | base-side face down, latch teeth up | none | 151 x 147 x 4 | 18240 | 0 | 55 |
| `dome_A_v41_release_key.stl` | 1 | flat, channel side up | none | 86 x 123 x 3 | 3118 | 0 | 7 |
| `dome_p1r10_well_cover.stl` | 1 | plate down, lip up | none | 57 x 35 x 4 | 1661 | 0 | 5 |
| `dome_p1r10_sensor_box.stl` | 1 | roof down, open rim and flange up (NEW) | none | 35 x 35 x 20 | 900 | 1 | 6 |
| `dome_p1r10_b_side_r.stl` | 1 | floor down | under the connector block only (5 mm, build plate only) | 79 x 172 x 72 | 10248 | 4 | 87 |
| `dome_p1r10_b_side_l.stl` | 1 | floor down | under the connector block only (5 mm, build plate only) | 79 x 172 x 72 | 10248 | 4 | 87 |
| `dome_p1r10_b_side_r_lid.stl` | 1 | dish side down | none | 60 x 172 x 3 | 10104 | 0 | 18 |
| `dome_p1r10_b_side_l_lid.stl` | 1 | dish side down | none | 60 x 172 x 3 | 10104 | 0 | 18 |
| `dome_p1r10_stand_panel.stl` | 1 | kickstand back panel: outer face down | none | 149 x 126 x 6 | 18178 | 4 | 119 |
| `dome_p1r10_stand_bar.stl` | 1 | hinge bar: outer face down | none | 139 x 42 x 6 | 4388 | 4 | 31 |

Solid mass is the solid volume at ASA density; at 4 walls / 5 shells / 15 % infill the printed parts weigh roughly 50 to 80 % of it.

Not printed (cut): heat plate, 124 x 72 x 3 aluminium sheet from step/rev10/dome_p1r10_heat_plate.step, deburred, no holes for TEDx, bonded on the cover's inner face with MS polymer. Everything bought is in reports/rev10/BOM.md.
