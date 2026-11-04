# Print set: Dome P1 rev 9

Every STL here is already in its print orientation (bed face at z 0). Quantities, orientation and supports are in [PRINT_LIST.md](PRINT_LIST.md). Settings, print order and assembly are in the guide, [`dome_cad/reports/Dome_P1_prototype.pdf`](../../dome_cad/reports/Dome_P1_prototype.pdf), sections 3 (print list) and 5 (assembly).

**Print in this order:**
1. `dome_p1_adapter.stl` + `dome_A_v41_release_key.stl`. Click the adapter onto the real Starlink Mini: it must latch, release with the key, and not rattle.
2. `dome_p1_b_side_r.stl`. Check that it slides onto A and that the Powerpole connectors mate.
3. `dome_p1_a_shell.stl`, `dome_p1_a_cover.stl`, `dome_p1_well_cover.stl`.
4. `dome_p1_b_side_l.stl`, both lids.
5. `dome_p1_stand_bar.stl`, `dome_p1_stand_panel.stl`, **after** measuring the real Southco E6-10-220-50 hinges (see the main README).

**Material:** ASA (enclosed printer), 0.2 mm layers, 4 walls, 5 top and bottom layers, 15 % infill, 260 / 100 °C, filament dried.

`dome_p1_full_assembly_on_stand.step` is the whole unit, Starlink Mini included, standing on its kickstand at 35°. Open it in any CAD program to see how everything goes together.
