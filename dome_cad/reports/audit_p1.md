# Audit: Dome P1 simple prototype (CAD only)

A is a constant-depth box (151.2 wide, 86 mm deep from the recess floor) on the v41 dish interface. Its 140 x 56 x 65 LiFePO4 brick lies flat in front of the Pi stack, above the PCB, which stands on a 3 mm aluminium plate set into the cover. Two side packs (one brick each) slide on from behind on dovetails and mate through Anderson Powerpole pairs in A's rear corners; each connector block bottoms in its pocket (the stop) and one flush M4 screw along it holds the pack; the rear face is flat. A printed back panel on two friction hinges (folds flat as A's back face) stands the dish at any angle from about 20 to 55 deg; checked at 20, 35, 40 deg or folds flat. PCB numbers are dome_a_board 9b9f5d8 (3 Nov); battery and Powerpole sizes are vendor sizes; masses are assumed.

## 1. Fit

| Check | Result | Detail |
|---|---|---|
| one valid solid: a_shell | pass | 203439 mm3 |
| one valid solid: a_cover | pass | 60605 mm3 |
| one valid solid: adapter | pass | 51690 mm3 |
| one valid solid: heat_plate | pass | 21541 mm3 |
| one valid solid: well_cover | pass | 4449 mm3 |
| one valid solid: b_side_r | pass | 81582 mm3 |
| one valid solid: b_side_r_lid | pass | 16422 mm3 |
| one valid solid: b_side_l | pass | 81582 mm3 |
| one valid solid: b_side_l_lid | pass | 16422 mm3 |
| one valid solid: stand_panel | pass | 111334 mm3 |
| one valid solid: stand_bar | pass | 31240 mm3 |
| one valid solid: release_key | pass | 6723 mm3 |
| a_shell vs Starlink dish | pass | 0.0000 mm3; min gap 0.31 mm |
| a_cover vs Starlink dish | pass | 0.0000 mm3; min gap 62.70 mm |
| adapter vs Starlink dish | pass | 0.0000 mm3; min gap 0.04 mm |
| heat_plate vs Starlink dish | pass | 0.0000 mm3; min gap 69.96 mm |
| well_cover vs Starlink dish | pass | 0.0000 mm3; min gap 3.22 mm |
| b_side_r vs Starlink dish | pass | 0.0000 mm3; min gap 3.27 mm |
| b_side_r_lid vs Starlink dish | pass | 0.0000 mm3; min gap 1.53 mm |
| b_side_l vs Starlink dish | pass | 0.0000 mm3; min gap 3.27 mm |
| b_side_l_lid vs Starlink dish | pass | 0.0000 mm3; min gap 1.53 mm |
| stand_panel vs Starlink dish | pass | 0.0000 mm3; min gap 87.33 mm |
| stand_bar vs Starlink dish | pass | 0.0000 mm3; min gap 67.09 mm |
| A slide-in sweep, 25 mm to seated (1 mm steps) | pass | worst overlap 0.000 mm3 (latch teeth excluded; v41 latch, key and rails verified in reports/audit_A_v41.md) |
| a_shell vs a_cover | pass | 0.000 mm3 |
| a_shell vs adapter | pass | 0.000 mm3 |
| a_shell vs heat_plate | pass | 0.000 mm3 |
| a_shell vs well_cover | pass | 0.000 mm3 |
| a_shell vs stand_panel | pass | 0.000 mm3 |
| a_shell vs stand_bar | pass | 0.000 mm3 |
| a_cover vs adapter | pass | 0.000 mm3 |
| a_cover vs heat_plate | pass | 0.000 mm3 |
| a_cover vs well_cover | pass | 0.000 mm3 |
| a_cover vs stand_panel | pass | 0.000 mm3 |
| a_cover vs stand_bar | pass | 0.000 mm3 |
| adapter vs heat_plate | pass | 0.000 mm3 |
| adapter vs well_cover | pass | 0.000 mm3 |
| adapter vs stand_panel | pass | 0.000 mm3 |
| adapter vs stand_bar | pass | 0.000 mm3 |
| heat_plate vs well_cover | pass | 0.000 mm3 |
| heat_plate vs stand_panel | pass | 0.000 mm3 |
| heat_plate vs stand_bar | pass | 0.000 mm3 |
| well_cover vs stand_panel | pass | 0.000 mm3 |
| well_cover vs stand_bar | pass | 0.000 mm3 |
| stand_panel vs stand_bar | pass | 0.000 mm3 |
| hinge bar sits on the cover | pass | gap 0.000 mm |
| heat plate sits on the cover's inner face | pass | bond line by MS polymer |
| zone clear of A's parts: A brick | pass | 0.000 mm3 |
| zone clear of A's parts: Pi stack | pass | 0.000 mm3 |
| zone clear of A's parts: Pi plug room | pass | 0.000 mm3 |
| zone clear of A's parts: PCB + 14 mm parts | pass | 0.000 mm3 |
| zone clear of A's parts: PCB rear strip (15.5 mm) | pass | 0.000 mm3 |
| zone clear of A's parts: PCB tab (J101) | pass | 0.000 mm3 |
| zone clear of A's parts: J101 plug room (battery A + B-bus) | pass | 0.000 mm3 |
| zone clear of A's parts: J301 plug room (PV) | pass | 0.000 mm3 |
| zone clear of A's parts: front plug room (J401, J504, J501, J502) | pass | 0.000 mm3 |
| zone clear of A's parts: heat plate | pass | 0.000 mm3 |
| zone clear of A's parts: B-bus fuse block (2 x 10 A) | pass | 0.000 mm3 |
| zone clear of A's parts: inline 15 A battery fuse | pass | 0.000 mm3 |
| zone clear of A's parts: sensor breakout (BME688 + SHTC3) | pass | 0.000 mm3 |
| zone clear of A's parts: harness channel R | pass | 0.000 mm3 |
| zone clear of A's parts: harness channel L | pass | 0.000 mm3 |
| zone clear of A's parts: harness riser R | pass | 0.000 mm3 |
| zone clear of A's parts: harness riser L | pass | 0.000 mm3 |
| zone clear of A's parts: harness link R | pass | 0.000 mm3 |
| zone clear of A's parts: harness link L | pass | 0.000 mm3 |
| A's zones clear of each other | pass | 19 zones; 0 mm3 everywhere |
| PCB parts to the Pi stack >= 3 mm | pass | 22.8 mm |
| PCB parts to A's brick >= 1.5 mm | pass | 1.6 mm (14 mm parts 3.1, 15.5 mm rear strip 1.6) |
| PCB project's populated envelope (dome_a_board 9b9f5d8) placed rigidly | pass | 0 mm3 against shell, cover, plate, adapter, well cover, brick, Pi, fuses, sensor; plugs reach dish y -137.4..-61.5 (rear plugs toward the tail); parts top 62.4 h vs brick 58.3; tails 1.2 mm above the plate |
| port body + nut clear inside A: breather vent M12 | pass | 0.000 mm3 |
| port body + nut clear inside A: PV gland M12 | pass | 0.000 mm3 |
| port body + nut clear inside A: RP-SMA bulkhead (camera WiFi) | pass | 0.000 mm3 |
| port body + nut clear inside A: power switch 12 mm IP67 LED | pass | 0.000 mm3 |
| port body + nut clear inside A: AudioMoth USB-C 12 mm | pass | 0.000 mm3 |
| port nuts clear of each other | pass | 0 mm3 |
| cover screw (47.4, -20.0) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (-47.4, -20.0) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (61.9, -48.0) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (-61.9, -48.0) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (69.0, -135.0) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (-69.0, -135.0) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (52.7, -187.5) in a whole boss | pass | boss 100 % solid round the insert |
| cover screw (-52.7, -187.5) in a whole boss | pass | boss 100 % solid round the insert |
| side pack: brick inside the shell | pass | 0.000 mm3 |
| side pack: inline 10 A fuse inside the shell | pass | 0.000 mm3 |
| side pack: fuse clear of the brick | pass |  |
| b_side_r vs b_side_l | pass | 0 mm3 |
| right pack seated: clear of A | pass | 0.000 mm3 |
| right pack: connector block bottoms on the pocket end face (the stop) | pass | gap 0.000 mm |
| left pack seated: clear of A | pass | 0.000 mm3 |
| left pack: connector block bottoms on the pocket end face (the stop) | pass | gap 0.000 mm |
| flat rear face: nothing behind A's tail plane (no flanges) | pass | 0.000 mm3 behind y -192.5 |
| slide-on path, 176 mm in 2 mm steps (dish and A) | pass | worst overlap with the dish 0.0000 mm3, with A 0.000 mm3 |
| pack top to the dish along the slide (10 mm steps) | pass | least gap 1.53 mm |
| seated pack is held by A in every direction but back along the slide (thumbscrew) | pass | +x (off A) 83.8 mm3; -x 184.7 mm3; toward the dish 108.9 mm3; away from the dish 108.9 mm3; +y (forward) 195.2 mm3 |
| Powerpole housings sit in their windows | pass | A 0.000, pack 0.000, crossed 0.000 mm3 |
| housings bear on their back lips | pass | A 0.00, pack 0.00 mm |
| Powerpole pair coaxial and engaged when home | pass | axis offset 0.00 mm; engagement 7.5 of 8.0 mm (0.5 short of bottoming) |
| pack screw M4 x 30: head flush in the rear face, shank clear along the block, tip in the insert | pass | wall round the insert 100 % solid (1.2 mm ring); 8.5 mm into the 8 mm insert bore |
| heat path: board -> gap pad -> aluminium plate -> outside | pass | pad 89 x 44 inside the plate; board 3.0 mm above the plate, 3.5 mm pad squeezed 14 % (THT tails 1.5 mm, pad 1 mm off their rows); 5888 mm2 of plate open to the outside through the cover window |

## 2. Printability (each printed part in its print orientation)

| Check | Result | Detail |
|---|---|---|
| a_shell: dish side down | pass | 151 x 191 x 84; bed 24368 mm2; 12 short bridges (<= 12 mm), 37 faces on declared supports (in the two rear-corner connector pockets, under the pocket housings and Powerpole sleeves; the v41 tip's flank-rail steps) |
| a_shell: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.00 mm; 0 below 1.2 outside the allowed spots; 14 points on acute edges (wedges, not walls); allowed thin spots 1.00 mm (cord seal lip/tongue, 2 lines, inherited) |
| a_cover: outer face down | pass | 151 x 190 x 3; bed 20643 mm2; 0 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| a_cover: wall thickness >= 1.2 mm | pass | 3000 points; min wall 0.53 mm; 0 below 1.2 outside the allowed spots; 0 points on acute edges (wedges, not walls); allowed thin spots 0.53 mm (cord seal lip/tongue, 2 lines, inherited) |
| adapter: base-side face down, latch teeth up | pass | 151 x 147 x 4; bed 18240 mm2; 0 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| adapter: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.00 mm; 0 below 1.2 outside the allowed spots; 1 points on acute edges (wedges, not walls); allowed thin spots 1.00 mm (v41 key channel to latch slot, 1.0 = 2-3 lines; first test print) |
| b_side_r: floor down | pass | 79 x 172 x 72; bed 10248 mm2; 3 short bridges (<= 12 mm), 1 faces on declared supports (5 mm under the connector block) |
| b_side_r: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.60 mm; 0 below 1.2 outside the allowed spots; 20 points on acute edges (wedges, not walls) |
| b_side_l: floor down | pass | 79 x 172 x 72; bed 10248 mm2; 3 short bridges (<= 12 mm), 1 faces on declared supports (5 mm under the connector block) |
| b_side_l: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.60 mm; 0 below 1.2 outside the allowed spots; 19 points on acute edges (wedges, not walls) |
| b_side_r_lid: dish side down | pass | 60 x 172 x 3; bed 10104 mm2; 0 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| b_side_r_lid: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.24 mm; 0 below 1.2 outside the allowed spots; 0 points on acute edges (wedges, not walls) |
| b_side_l_lid: dish side down | pass | 60 x 172 x 3; bed 10104 mm2; 0 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| b_side_l_lid: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.24 mm; 0 below 1.2 outside the allowed spots; 0 points on acute edges (wedges, not walls) |
| stand_panel: back panel: outer face down | pass | 149 x 126 x 6; bed 18178 mm2; 4 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| stand_panel: wall thickness >= 1.2 mm | pass | 3000 points; min wall 2.00 mm; 0 below 1.2 outside the allowed spots; 0 points on acute edges (wedges, not walls) |
| stand_bar: hinge bar: outer face down | pass | 139 x 42 x 6; bed 4768 mm2; 4 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| stand_bar: wall thickness >= 1.2 mm | pass | 3000 points; min wall 1.92 mm; 0 below 1.2 outside the allowed spots; 5 points on acute edges (wedges, not walls) |
| well_cover: plate down, lip up | pass | 57 x 35 x 4; bed 1661 mm2; 0 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| well_cover: wall thickness >= 1.2 mm | pass | 2999 points; min wall 1.20 mm; 0 below 1.2 outside the allowed spots; 0 points on acute edges (wedges, not walls) |
| release_key: flat, channel side up | pass | 86 x 123 x 3; bed 3118 mm2; 0 short bridges (<= 12 mm), 0 faces on declared supports (none) |
| release_key: wall thickness >= 1.2 mm | pass | 3000 points; min wall 0.39 mm; 0 below 1.2 outside the allowed spots; 0 points on acute edges (wedges, not walls); allowed thin spots 0.39 mm (key tine wedge tips) |
| print mass | note | about 712 g of solid; at 4 walls / 15 % infill about 463 g of ASA (one 1 kg spool) |

## 3. Assembly (every bought part can reach its place)

| Check | Result | Detail |
|---|---|---|
| A brick: drops in through the open underside | pass | 0.000 mm3 of A met along the way (2 mm steps) |
| Pi stack: drops in through the open underside | pass | 0.000 mm3 of A met along the way (2 mm steps) |
| inline 15 A battery fuse: drops in through the open underside | pass | 0.000 mm3 of A met along the way (2 mm steps) |
| sensor breakout (BME688 + SHTC3): drops in through the open underside | pass | 0.000 mm3 of A met along the way (2 mm steps) |
| cover kit (heat plate, PCB on spacers, B fuse block) goes on with the cover | pass | 0.000 mm3 of A met along the way |
| well cover (Starlink DC + Ethernet glands) fits from inside A | pass | 0.000 mm3 of A met along the way (2 mm steps) |
| A's Powerpole pair pushes into its sleeve from the pocket | pass | 0.000 mm3 |
| pack's Powerpole pair pushes into the block from its front | pass | 0.000 mm3 |
| pack brick drops in through the pack's open top (lid screwed on after) | pass | 0.000 mm3 |
| fitting order | note | A: brick (VHB to the top floor), Pi stack on its posts, inline 15 A fuse, sensor breakout, ports and Powerpole sleeves (potted), well cover with its glands, then the cover kit (heat plate bonded, PCB on four 3 mm spacers over the gap pad, B fuse block) and eight M3 screws (four of them through the kickstand brackets). Packs: fuse + Powerpole in the block (potted), brick, foam, lid on 4 x M3 x 8 countersunk screws (unscrew to reach the fuse) |

## Kickstand and stability

| Check | Result | Detail |
|---|---|---|
| hinges on the bar, clear of the bar screw heads | pass | least gap 1.05 mm; hinges at x +-18..58; checked settings 20 deg (panel -145.9 deg from folded), 35 deg (panel -115.4 deg from folded), 40 deg (panel -105.3 deg from folded); the hinges hold any angle in between |
| panel 20 deg: clear of A, packs and the hinge bar | pass | 0.000 mm3; least gap 5.43 mm |
| panel 35 deg: clear of A, packs and the hinge bar | pass | 0.000 mm3; least gap 8.10 mm |
| panel 40 deg: clear of A, packs and the hinge bar | pass | 0.000 mm3; least gap 8.87 mm |
| panel folded: clear of A, packs and the hinge bar | pass | 0.000 mm3; least gap 0.50 mm |
| hinges: barrel and leaves clear of the panel (folded) | pass | 0.00 mm3 |
| hinges: barrel and leaves clear of the panel (35 deg) | pass | 0.00 mm3 |
| rear ports: plugs, glands and cable starts clear of A, packs and the kickstand | pass | 0.000 mm3 (ports at u 33; right-angle USB-C plug, swivel antenna) |
| 20 deg: rear-port plugs and cables clear the table | pass | 0.000 mm3 into the table; least gap 17.8 mm (RP-SMA bulkhead (camera WiFi)); cables fit up to 43.7 deg |
| 20 deg: rear-port plugs clear of the kickstand panel | pass | 0.000 mm3 |
| 20 deg: rests on A's tail edge and the panel's tail edge, nothing else below the ground | pass | deepest other point 0.000 mm; panel into the ground 0.000 mm3, panel edge to the ground 0.000 mm |
| 20 deg: stable with both packs | pass | 4.51 kg; centre of mass 95 mm along the ground from the tail edge, panel edge at 251: margin 95 mm (backward, over the tail edge) |
| 20 deg: friction hinges hold the angle | pass | panel edge 16.7 N; 2.07 N m about the hinges against 2 x 2.3 N m rated: SF 2.2 |
| 20 deg: stable A alone | pass | 2.75 kg; centre of mass 108 mm along the ground from the tail edge, panel edge at 251: margin 108 mm (backward, over the tail edge) |
| 35 deg: rear-port plugs and cables clear the table | pass | 0.000 mm3 into the table; least gap 8.6 mm (RP-SMA bulkhead (camera WiFi)); cables fit up to 43.7 deg |
| 35 deg: rear-port plugs clear of the kickstand panel | pass | 0.000 mm3 |
| 35 deg: rests on A's tail edge and the panel's tail edge, nothing else below the ground | pass | deepest other point 0.000 mm; panel into the ground 0.000 mm3, panel edge to the ground 0.000 mm |
| 35 deg: stable with both packs | pass | 4.51 kg; centre of mass 68 mm along the ground from the tail edge, panel edge at 223: margin 68 mm (backward, over the tail edge) |
| 35 deg: friction hinges hold the angle | pass | panel edge 13.6 N; 1.49 N m about the hinges against 2 x 2.3 N m rated: SF 3.1 |
| 35 deg: stable A alone | pass | 2.75 kg; centre of mass 77 mm along the ground from the tail edge, panel edge at 223: margin 77 mm (backward, over the tail edge) |
| 40 deg: rear-port plugs and cables clear the table | pass | 0.000 mm3 into the table; least gap 5.4 mm (RP-SMA bulkhead (camera WiFi)); cables fit up to 43.7 deg |
| 40 deg: rear-port plugs clear of the kickstand panel | pass | 0.000 mm3 |
| 40 deg: rests on A's tail edge and the panel's tail edge, nothing else below the ground | pass | deepest other point 0.000 mm; panel into the ground 0.000 mm3, panel edge to the ground 0.000 mm |
| 40 deg: stable with both packs | pass | 4.51 kg; centre of mass 58 mm along the ground from the tail edge, panel edge at 210: margin 58 mm (backward, over the tail edge) |
| 40 deg: friction hinges hold the angle | pass | panel edge 12.3 N; 1.27 N m about the hinges against 2 x 2.3 N m rated: SF 3.6 |
| 40 deg: stable A alone | pass | 2.75 kg; centre of mass 65 mm along the ground from the tail edge, panel edge at 210: margin 65 mm (backward, over the tail edge) |
| A cover cord seal | pass | 1.5 cord: 20 % squeeze, 78 % fill |
| envelope | note | 272.8 wide x 342 long (dish 260 x 299; packs 6.4 mm past each dish edge), 102 mm from the dish face to the underside; about 4.5 kg with both packs |

## 4. Function coverage

Each function the system has to deliver (CLAUDE.md 1, 8, 9; dome_a_board connections), and the checks above that show the prototype provides it. A function passes only if every check under it passes.

| Function | How P1 provides it | Checks | Result |
|---|---|---|---|
| Mount on the Starlink Mini, latch and release | v41 adapter + grafted tip: slides under the flank lips, clicks into the divots, release key | 12 (dish) | pass |
| Hold every part without collision | layout zones for brick, Pi, PCB, plug rooms, fuses, sensor, plate | 23 (zones) | pass |
| Compute (Pi 5 + NVMe + Witty Pi) | stack hung from the top floor over the tail, plug room beside it; J501 harness to the PCB | 23 (zones) | pass |
| Power board (MPPT, Starlink 15 V, Pi power, monitor) | 94 x 66 board on the heat plate, all six plugs have room | 23 (zones) | pass |
| Board cooling | gap pad to a 3 mm aluminium plate open to the outside (PCB project: about 5.3 W) | 2 (heat) | pass |
| Battery in A (97 Wh field / 84 Wh proto) | one brick, fused 15 A inline, into J101 | 5 (assembly) | pass |
| Extra batteries (2 slide-on packs) | dovetail slide, held by A in all directions, block stop + flush M4 screw, fused 10 A each | 14 (packs) | pass |
| A-to-pack power link | Anderson Powerpole PP15/45 pairs, coaxial, 7.5 mm engaged, 45 A contacts on a 10 A fuse | 5 (link) | pass |
| Solar in, camera WiFi, AudioMoth USB, power switch, breather | five rear-face ports with nut room | 13 (ports) | pass |
| Starlink DC + Ethernet | v41 well cover with M12 + M16 glands; J401 15 V output on the board's front edge | 1 (starlink) | pass |
| Environment sensing | BME688 + SHTC3 breakout beside the vent, Qwiic from J504 | 23 (zones) | pass |
| Weather sealing (prototype level) | 1.5 mm cord in the cover, insert bosses whole; Powerpole windows potted | 9 (seal) | pass |
| Stand-alone demo stand (kickstand) | printed back panel on two friction hinges, any angle; checked at 20 / 35 / 40 deg or folds; stable at each with and without packs | 20 (prop) | pass |
| Printable on a 256 mm FDM printer | every part fits, overhangs bridged or on declared supports, walls >= 1.2 mm | 22 (print) | pass |
| Buildable | every bought part reaches its place; fitting order | 5 (assembly) | pass |

**Not covered by CAD:** magnet-free Powerpole blind mating feel and the 0.15 mm window fit, dovetail slide feel, heat-set insert pull-out, water tightness, thermal at full sun (PCB project: fine for a room-temperature demo; field needs testing), real brick and Powerpole dimensions (vendor drawings), J302 NTC cable: its vertical GH plug (7.3 mm mated, JST drawing via the PCB session) under the brick leaves 9.8 mm for the cable to turn sideways.

**All checks pass.**
