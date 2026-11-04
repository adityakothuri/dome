# Audit: Dome v52 adjustable wedge (CAD only)

A latches into the Mini's kickstand recess (v41 rails, nose blocks and latch in its tip; a rim hook at the dish's bottom edge); B1/B2 side packs and B3 tail strip dock to A; a kick-leg with a toothed hinge sets the tilt. Cells, Pi, PCB, connector and bulkheads are assumed sizes.

| Check | Result | Detail |
|---|---|---|
| one valid solid: a_shell | pass | 195020 mm3 |
| one valid solid: a_cover | pass | 82290 mm3 |
| one valid solid: adapter | pass | 41195 mm3 |
| one valid solid: b_side_r | pass | 90837 mm3 |
| one valid solid: b_side_r_lid | pass | 16083 mm3 |
| one valid solid: b_side_l | pass | 90828 mm3 |
| one valid solid: b_side_l_lid | pass | 16083 mm3 |
| one valid solid: b3 | pass | 89822 mm3 |
| one valid solid: b3_lid | pass | 10566 mm3 |
| one valid solid: leg_plate | pass | 33889 mm3 |
| one valid solid: leg_foot | pass | 4367 mm3 |
| one valid solid: rim_hook_r | pass | 705 mm3 |
| one valid solid: rim_hook_l | pass | 705 mm3 |
| one valid solid: heat_insert | pass | 15804 mm3 |
| one valid solid: hinge_knuckle | pass | 5020 mm3 |
| one valid solid: hinge_barrel_l | pass | 10173 mm3 |
| one valid solid: hinge_barrel_r | pass | 8851 mm3 |
| one valid solid: hinge_wheel | pass | 5498 mm3 |
| one valid solid: hinge_screw | pass | 2069 mm3 |
| a_shell vs Starlink dish | pass | 0.0000 mm3; min gap 0.25 mm |
| a_cover vs Starlink dish | pass | 0.0000 mm3; min gap 12.49 mm |
| adapter vs Starlink dish | pass | 0.0000 mm3; min gap 0.04 mm |
| b_side_r vs Starlink dish | **FAIL** | 22555.1679 mm3; min gap 0.00 mm |
| b_side_r_lid vs Starlink dish | pass | 0.0000 mm3; min gap 27.70 mm |
| b_side_l vs Starlink dish | **FAIL** | 22560.4359 mm3; min gap 0.00 mm |
| b_side_l_lid vs Starlink dish | pass | 0.0000 mm3; min gap 27.70 mm |
| b3 vs Starlink dish | pass | 0.0000 mm3; min gap 27.30 mm |
| b3_lid vs Starlink dish | pass | 0.0000 mm3; min gap 94.80 mm |
| leg_plate vs Starlink dish | pass | 0.0000 mm3; min gap 44.63 mm |
| leg_foot vs Starlink dish | pass | 0.0000 mm3; min gap 79.49 mm |
| rim_hook_r vs Starlink dish | pass | 0.0000 mm3; min gap 0.29 mm |
| rim_hook_l vs Starlink dish | pass | 0.0000 mm3; min gap 0.29 mm |
| heat_insert vs Starlink dish | pass | 0.0000 mm3; min gap 59.05 mm |
| hinge_knuckle vs Starlink dish | pass | 0.0000 mm3; min gap 32.40 mm |
| hinge_barrel_l vs Starlink dish | pass | 0.0000 mm3; min gap 32.40 mm |
| hinge_barrel_r vs Starlink dish | pass | 0.0000 mm3; min gap 32.40 mm |
| hinge_wheel vs Starlink dish | pass | 0.0000 mm3; min gap 28.74 mm |
| hinge_screw vs Starlink dish | pass | 0.0000 mm3; min gap 38.29 mm |
| A slide-in sweep, 25 mm to seated (1 mm steps) | pass | worst overlap 0.000 mm3 (latch teeth excluded: they ride over the floor) |
| rim hook laps the dish face edge | pass | lip reaches y -146.5 (edge at -149.5), lip underside clears the face by 0.29 mm |
| a_shell vs a_cover | pass | 0.000 mm3 |
| a_shell vs heat_insert | pass | 0.000 mm3 |
| a_cover vs heat_insert | pass | 0.000 mm3 |
| a_shell vs adapter | pass | 0.000 mm3 |
| a_cover vs hinge_knuckle | pass | 0.000 mm3 |
| a_cover vs hinge_wheel | pass | 0.000 mm3 |
| a_cover vs hinge_barrel_l | pass | 0.000 mm3 |
| a_cover vs hinge_barrel_r | pass | 0.000 mm3 |
| a_cover vs leg_plate | pass | 0.000 mm3 |
| a_cover vs leg_foot | pass | 0.000 mm3 |
| hinge_knuckle vs hinge_barrel_l | pass | 0.000 mm3 |
| hinge_knuckle vs hinge_barrel_r | pass | 0.000 mm3 |
| hinge_barrel_l vs hinge_wheel | pass | 0.000 mm3 |
| hinge_barrel_l vs hinge_screw | pass | 0.000 mm3 |
| hinge_barrel_r vs hinge_screw | pass | 0.000 mm3 |
| leg_plate vs hinge_barrel_l | pass | 0.000 mm3 |
| leg_plate vs hinge_barrel_r | pass | 0.000 mm3 |
| leg_plate vs leg_foot | pass | 0.000 mm3 |
| hinge_knuckle vs leg_plate | pass | 0.000 mm3 |
| side pack docking path at offset (2.0, 0, -4.0) | pass | 0.000 mm3 against the dish and A |
| side pack docking path at offset (2.0, 0, -2.0) | **FAIL** | 5466.122 mm3 against the dish and A |
| side pack docking path at offset (2.0, 0, 0) | pass | 0.000 mm3 against the dish and A |
| side pack docking path at offset (1.0, 0, 0) | **FAIL** | 21299.930 mm3 against the dish and A |
| side pack docking path at offset (0, 0, 0) | **FAIL** | 22555.174 mm3 against the dish and A |
| B3 docking at -10 mm | pass | 0.000 mm3 against A |
| B3 docking at -5 mm | pass | 0.000 mm3 against A |
| B3 docking at 0 mm | pass | 0.000 mm3 against A |
| b_side_r vs b_side_l | pass | 0.0000 mm3 |
| b_side_r vs b3 | pass | 0.0000 mm3 |
| b_side_l vs b3 | pass | 0.0000 mm3 |
| connector faces | note | plug faces stand 1.5 mm proud of a 1 mm pad that bridges the docking gap; socket faces sit 1.5 mm deep in A's walls: docked faces meet (by construction, layout_v52 + build_v52) |
| A: 8 cells inside the pack | pass | 8 cells; 0.000 mm3 against shell/dish, 0.000 mm3 between cells |
| B3: 8 cells inside the pack | pass | 8 cells; 0.000 mm3 against shell/dish, 0.000 mm3 between cells |
| B_side_r: 8 cells inside the pack | pass | 8 cells; 0.000 mm3 against shell/dish, 0.000 mm3 between cells |
| PCB zone clear of A's shell and cover | pass | 0.00 mm3 |
| Pi stack zone clear of A's shell and cover | pass | 0.00 mm3 |
| Pi plug room zone clear of A's shell and cover | pass | 0.00 mm3 |
| PCB and Pi stack clear of each other (>= 3 mm) | pass | 0.000 mm3; gap 4.6 mm between the PCB's 14 mm parts envelope and the Pi stack's 36 mm envelope |
| room above the PCB | note | board top to the Pi stack's bottom face: 31.6 at board y 2.5, 29.9 at board y 10, 26.2 at board y 26, 23.0 at board y 40, 18.7 at board y 58.5 mm. A vertical J101 (27 mm mated + cable bend) does not fit under the Pi anywhere: use a right-angle header |
| interior space | note | Pi stack 88 x 56 x 36 + 14 mm plug room; PCB 94 x 66 x 14; A's 8 cells and fuse block in the tail strip; wedge 52 mm deep at the dish centre, 86 at the bottom edge |
| A underside closed (cover + heat insert) | **FAIL** | 483 plan points sampled; 1 open, e.g. [(1, -22)] |

## Kick-leg sweep, all three B packs

Mass about 4.51 kg (dish 1.1, cells 70 g each, printed parts solid ASA, machined parts 6061, electronics 0.45; assumed). Centre of mass dish frame y -91, z -41. Locked: the dog teeth engage at every 10 deg of leg.

| Leg | Dish tilt | Rests on | CoM margin | Foot load | Hinge moment | Tipping wind | Clash |
|---|---|---|---|---|---|---|---|
| 0 deg | 8.8 deg | underside y -202 + hinge knuckle | 55 mm | 0 N | 0.00 N m | 73 m/s | 0.0 mm3 |
| 10 deg | 17.9 deg | leg foot + hinge knuckle | 47 mm | 19 N | 2.17 N m | 40 m/s | 0.0 mm3 |
| 20 deg | 24.1 deg | leg foot + dish rim | 68 mm | 34 N | 3.94 N m | 38 m/s | 0.0 mm3 |
| 30 deg | 27.9 deg | leg foot + dish rim | 68 mm | 34 N | 3.81 N m | 34 m/s | 0.0 mm3 |
| 40 deg | 31.7 deg | leg foot + dish rim | 67 mm | 34 N | 3.66 N m | 30 m/s | 0.0 mm3 |
| 50 deg | 35.3 deg | leg foot + dish rim | 64 mm | 34 N | 3.47 N m | 27 m/s | 0.0 mm3 |
| 60 deg | 38.9 deg | leg foot + dish rim | 61 mm | 34 N | 3.24 N m | 25 m/s | 0.0 mm3 |
| 70 deg | 42.3 deg | leg foot + dish rim | 56 mm | 35 N | 2.98 N m | 22 m/s | 0.0 mm3 |
| 80 deg | 45.6 deg | leg foot + dish rim | 49 mm | 35 N | 2.69 N m | 20 m/s | 0.0 mm3 |
| 90 deg | 48.6 deg | leg foot + dish rim | 41 mm | 36 N | 2.35 N m | 17 m/s | 0.0 mm3 |
| 100 deg | 51.3 deg | leg foot + dish rim | 31 mm | 38 N | 1.96 N m | 15 m/s | 0.0 mm3 |
| every leg position rests stably (with B3) | pass | tilt 8.8..51.3 deg; least centre-of-mass margin 31 mm |

## Kick-leg sweep, B3 off (side packs only)

Mass about 3.85 kg (dish 1.1, cells 70 g each, printed parts solid ASA, machined parts 6061, electronics 0.45; assumed). Centre of mass dish frame y -75, z -37. Locked: the dog teeth engage at every 10 deg of leg.

| Leg | Dish tilt | Rests on | CoM margin | Foot load | Hinge moment | Tipping wind | Clash |
|---|---|---|---|---|---|---|---|
| 0 deg | 8.0 deg | underside y -176 + hinge knuckle | 38 mm | 0 N | 0.00 N m | 60 m/s | 0.0 mm3 |
| 10 deg | 17.9 deg | leg foot + hinge knuckle | 30 mm | 10 N | 1.17 N m | 29 m/s | 0.0 mm3 |
| 20 deg | 24.1 deg | leg foot + dish rim | 85 mm | 27 N | 3.11 N m | 39 m/s | 0.0 mm3 |
| 30 deg | 27.9 deg | leg foot + dish rim | 85 mm | 27 N | 3.02 N m | 35 m/s | 0.0 mm3 |
| 40 deg | 31.7 deg | leg foot + dish rim | 83 mm | 27 N | 2.89 N m | 31 m/s | 0.0 mm3 |
| 50 deg | 35.3 deg | leg foot + dish rim | 80 mm | 27 N | 2.74 N m | 28 m/s | 0.0 mm3 |
| 60 deg | 38.9 deg | leg foot + dish rim | 76 mm | 27 N | 2.56 N m | 26 m/s | 0.0 mm3 |
| 70 deg | 42.3 deg | leg foot + dish rim | 71 mm | 27 N | 2.35 N m | 23 m/s | 0.0 mm3 |
| 80 deg | 45.6 deg | leg foot + dish rim | 64 mm | 28 N | 2.12 N m | 21 m/s | 0.0 mm3 |
| 90 deg | 48.6 deg | leg foot + dish rim | 55 mm | 29 N | 1.85 N m | 19 m/s | 0.0 mm3 |
| 100 deg | 51.3 deg | leg foot + dish rim | 45 mm | 30 N | 1.54 N m | 16 m/s | 0.0 mm3 |
| every leg position rests stably (without B3) | pass | tilt 8.0..51.3 deg; least centre-of-mass margin 30 mm |
| leg clears the dish, A and the packs, locked and unlocked | pass | locked (10 deg steps) worst 0.00 mm3; unlocked swing (5 deg steps, leg 1.5 mm left, wheel 2 mm out) worst 0.00 mm3 |
| thumbwheel can back off 2 mm in its bay | pass | 0.000 mm3 |

## Structure (design load 3 x static: knocks, a hand on the dish, wind)

| Check | Result | Detail |
|---|---|---|
| dog clutch (6061-T6, square teeth: positive, no slip) | pass | worst static hinge moment 3.94 N m, design 11.8 N m: tooth root shear 6.5 MPa (limit 140), flank bearing 6.8 MPa (limit 240); the thumbwheel only has to keep the teeth engaged |
| knuckle anchorage (2 x M4 A4 into brass inserts in the blister) | **FAIL** | design 738 N per screw at r 8: insert bearing 16.5 MPa in ASA (limit 50 / 4), M4 A4-70 shear limit 3.7 kN |
| leg tongues at the barrel (6061-T6, 2 x 15.5 x 4) | pass | bending 143 MPa at the design moment (yield 240) |
| leg plate (6061-T6, 90 x 4) | pass | bending 49 MPa at the design moment (yield 240) |
| tipping in wind | note | free-standing it tips in a frontal gust of about 15 m/s at the worst setting (Cd 1.2, no stakes). Stake the foot (two 6.5 mm holes) and tie the dish rim down for unattended use |
| foot | note | worst static foot load 38 N (design 113 N) on a 90 x 15 TPU foot |

## Seal, print, PCB envelope

| Check | Result | Detail |
|---|---|---|
| A cover cord seal | pass | 1.5 cord: 20 % squeeze, 78 % fill |
| a_shell (dish side down): 256 mm bed, flat face down | pass | 254 x 188 x 86; bed contact 21472 mm2; 65 overhang faces, widest span 23.1 mm |
| a_cover (outer face down): 256 mm bed, flat face down | pass | 254 x 179 x 30; bed contact 11865 mm2; 3 overhang faces, widest span 93.0 mm |
| adapter: 256 mm bed, flat face down | pass | 147 x 147 x 4; bed contact 14748 mm2; 0 overhang faces, widest span 0.0 mm |
| b_side_r (open rim down): 256 mm bed, flat face down | pass | 83 x 161 x 82; bed contact 762 mm2; 14 overhang faces, widest span 87.5 mm |
| b_side_r_lid (flat): 256 mm bed, flat face down | pass | 83 x 150 x 2; bed contact 10315 mm2; 0 overhang faces, widest span 0.0 mm |
| b3 (top down): 256 mm bed, flat face down | pass | 254 x 28 x 94; bed contact 6525 mm2; 5 overhang faces, widest span 7.5 mm |
| b3_lid (flat): 256 mm bed, flat face down | pass | 254 x 27 x 2; bed contact 6777 mm2; 0 overhang faces, widest span 0.0 mm |
| leg_foot (TPU, outer lip down): 256 mm bed, flat face down | pass | 90 x 16 x 6; bed contact 1317 mm2; 0 overhang faces, widest span 0.0 mm |
| rim_hook_r: 256 mm bed, flat face down | pass | 19 x 12 x 10; bed contact 75 mm2; 0 overhang faces, widest span 0.0 mm |
| PCB envelope | pass | 94 x 66 = 6204 mm2, 6008 usable; 14 mm parts height; converters on a 1.5 mm gap pad to the aluminium heat insert, which bears on the folded leg (heat path) |
| envelope | note | folded: 260 wide x 352 long (dish 260 x 299), 114 mm from the dish face to the underside at the tail; the system weighs about 4.5 kg (3.8 kg without B3) |

**FAILED: b_side_r vs Starlink dish, b_side_l vs Starlink dish, side pack docking path at offset (2.0, 0, -2.0), side pack docking path at offset (1.0, 0, 0), side pack docking path at offset (0, 0, 0), A underside closed (cover + heat insert), knuckle anchorage (2 x M4 A4 into brass inserts in the blister)**
