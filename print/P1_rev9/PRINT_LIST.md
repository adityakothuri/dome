# Print list: Dome P1 simple prototype (A + two slide-on side packs + kickstand)

STLs in `stl/print/` are already in print orientation (bed face at z 0). ASA: 0.2 mm layers, 4 walls, 5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10). Overhangs are faces steeper than 50° from vertical (bridges over insert holes, windows and pockets).

Print the adapter and a short tip section of the A shell first and click them into a real Mini before the full shell; then one side pack and check the slide and the Powerpole mate.

| File | Qty | Orientation | Supports | Size mm | Bed contact mm² | Overhang faces | Solid mass g |
|---|---|---|---|---|---|---|---|
| `dome_p1_a_shell.stl` | 1 | dish side down | in the two rear-corner connector pockets, under the pocket housings and the Powerpole sleeves (open underside, easy to remove), and the v41 flank-rail steps | 151 x 191 x 84 | 24368 | 49 | 218 |
| `dome_p1_a_cover.stl` | 1 | outer face down | none | 151 x 190 x 3 | 20643 | 0 | 65 |
| `dome_p1_adapter.stl` | 1 | base-side face down, latch teeth up | none | 151 x 147 x 4 | 18240 | 0 | 55 |
| `dome_A_v41_release_key.stl` | 1 | flat, channel side up | none | 86 x 123 x 3 | 3118 | 0 | 7 |
| `dome_p1_well_cover.stl` | 1 | plate down, lip up | none | 57 x 35 x 4 | 1661 | 0 | 5 |
| `dome_p1_b_side_r.stl` | 1 | floor down | under the connector block only (5 mm, build plate only) | 79 x 172 x 72 | 10248 | 4 | 87 |
| `dome_p1_b_side_l.stl` | 1 | floor down | under the connector block only (5 mm, build plate only) | 79 x 172 x 72 | 10248 | 4 | 87 |
| `dome_p1_b_side_r_lid.stl` | 1 | dish side down (flat face, countersinks on the bed) | none | 60 x 172 x 3 | 10104 | 0 | 18 |
| `dome_p1_b_side_l_lid.stl` | 1 | dish side down (flat face, countersinks on the bed) | none | 60 x 172 x 3 | 10104 | 0 | 18 |
| `dome_p1_stand_panel.stl` | 1 | kickstand back panel: outer face down | none | 149 x 126 x 6 | 18178 | 4 | 119 |
| `dome_p1_stand_bar.stl` | 1 | kickstand hinge bar: outer face down | none | 139 x 42 x 6 | 4768 | 4 | 33 |

Solid mass is the solid volume at ASA density; at 4 walls / 5 shells / 15 % infill the printed parts weigh roughly 50 to 80 % of it.

Not printed (cut): heat plate, 100 x 72 x 3 aluminium sheet (6061 or similar) from step/dome_p1_heat_plate.step, four M3 tapped holes, bonded on the cover's inner face with MS polymer; 3.0-3.3 mm insulating gap pad 89 x 46; four M3 x 3 nylon spacers + M3 x 8 nylon screws for the PCB. Bought: 3 x LiFePO4 4S2P 26650 bricks 140 x 56 x 65 (field: 97 Wh custom, 8 x 3.8 Ah; prototype: BatterySpace product 266, 84 Wh, UN38.3 passed); 8 x Anderson Powerpole PP15/45 housings (4 red, 4 black as 2 pairs on A + 2 on the packs, plus spares) with 30 A or 45 A contacts (not 15 A); 2 x M4 x 30 ISO 4762 socket head screws (stainless, 3 mm hex key); M3 x 5.7 and M4 x 6 brass heat-set inserts; M3 x 10 ISO 10642 countersunk (cover, 4: the (+-69, -135) and (+-52.7, -187.5) holes), 4 x M3 x 12 ISO 7380 button heads (the four front cover holes, through the kickstand hinge bar); kickstand: 2 x Southco E6-10-220-50 friction hinges, 8 x M4 x 8 button heads + washers, 8 x M4 x 4 short heat-set inserts; M3 x 8 countersunk (adapter, 4; pack lids, 8), M12 + M16 glands (well cover, Starlink DC + Ethernet); 1.5 mm silicone cord; inline ATO fuse holders (15 A in A, 10 A in each pack) and a 2-way blade block; 14 AWG silicone wire; a drop of CA to hold each Powerpole pair in its window (TEDx: reversible; pot with epoxy for the field); 8 more M3 x 5.7 inserts for the pack-lid bosses; foam pads to take up brick slack; ports as v53 (M12 vent, M12 gland, 12 mm switch, 12 mm USB-C, RP-SMA).
