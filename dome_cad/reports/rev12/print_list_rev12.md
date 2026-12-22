# Print list: Dome P1 rev12 (A + two slide-on side packs + kickstand)

STLs in `stl/print/` are already in print orientation (bed face at z 0). ASA: 0.2 mm layers, 4 walls, 5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10). Overhangs are faces steeper than 50° from vertical (bridges over insert holes, windows and pockets).

Changed from rev11: a_shell (Pi posts 5 mm with M2.5 inserts, cover screws moved off the seal groove, a ninth tail-centre cover-screw boss, port holes 12.4 / 6.8), a_cover (no countersinks under the hinge bar, screws moved, tail-centre screw, two 2.4 x 17 side ribs on the inner face, sensor vent 12.4), stand_bar (screw holes follow the cover screws), well_cover (M16 hole 16.5), b_side_r / b_side_l (rear corner squared at the connector block). Unchanged: adapter, release key, pack lids, stand panel. Every STL is one watertight body.

| File | Qty | Orientation | Supports | Size mm | Bed contact mm² | Overhang faces | Solid mass g |
|---|---|---|---|---|---|---|---|
| `dome_p1r12_a_shell.stl` | 1 | dish side down | in the two rear-corner connector pockets, under the pocket housings and the Powerpole sleeves, and the v41 flank-rail steps (as rev9) | 151 x 191 x 84 | 24368 | 52 | 218 |
| `dome_p1r12_a_cover.stl` | 1 | outer face down (sensor chamber stands up from it) | none | 151 x 190 x 34 | 19052 | 2 | 71 |
| `dome_p1r12_adapter.stl` | 1 | base-side face down, latch teeth up | none | 151 x 147 x 4 | 18240 | 0 | 55 |
| `dome_A_v41_release_key.stl` | 1 | flat, channel side up | none | 86 x 123 x 3 | 3118 | 0 | 7 |
| `dome_p1r12_well_cover.stl` | 1 | plate down, lip up | none | 57 x 35 x 4 | 1674 | 0 | 5 |
| `dome_p1r12_b_side_r.stl` | 1 | floor down | under the connector block only (5 mm, build plate only) | 79 x 172 x 72 | 10248 | 4 | 87 |
| `dome_p1r12_b_side_l.stl` | 1 | floor down | under the connector block only (5 mm, build plate only) | 79 x 172 x 72 | 10248 | 4 | 87 |
| `dome_p1r12_b_side_r_lid.stl` | 1 | dish side down | none | 60 x 172 x 3 | 10104 | 0 | 18 |
| `dome_p1r12_b_side_l_lid.stl` | 1 | dish side down | none | 60 x 172 x 3 | 10104 | 0 | 18 |
| `dome_p1r12_stand_panel.stl` | 1 | kickstand back panel: outer face down | none | 149 x 126 x 6 | 18213 | 0 | 119 |
| `dome_p1r12_stand_bar.stl` | 1 | hinge bar: outer face down | none | 139 x 42 x 6 | 4423 | 0 | 30 |

Solid mass is the solid volume at ASA density; at 4 walls / 5 shells / 15 % infill the printed parts weigh roughly 50 to 80 % of it.

Not printed (cut): heat plate, 124 x 72 x 3 aluminium sheet from step/rev12/dome_p1r12_heat_plate.step, deburred, no holes for TEDx, bonded on the cover's inner face with MS polymer. Everything bought is in bom/Dome_P1_BOM.pdf.
