# Audit: Dome v53 adjustable wedge (CAD only)

A (141 wide, its own 8 x 26650 block across the tail) latches into the Mini's kickstand recess with the v41 interface; two side packs (58.2 wide, 8 x 26650 each) slide on from behind on dovetail rails and mate head-on with A through a 4-pin magnetic connector in A's rear corners; a kick-leg with a toothed hinge sets the tilt. Cell, BMS, Pi stack, PCB and connector sizes are from datasheets or vendor pages where the layout says so, otherwise assumed. The connector is the 8 x 20 placeholder.

| Check | Result | Detail |
|---|---|---|
| one valid solid: a_shell | pass | 179728 mm3 |
| one valid solid: a_cover | pass | 89541 mm3 |
| one valid solid: adapter | pass | 48846 mm3 |
| one valid solid: b_side_r | pass | 74185 mm3 |
| one valid solid: b_side_r_lid | pass | 13633 mm3 |
| one valid solid: b_side_l | pass | 74215 mm3 |
| one valid solid: b_side_l_lid | pass | 13633 mm3 |
| one valid solid: leg_plate | pass | 33889 mm3 |
| one valid solid: leg_foot | pass | 4367 mm3 |
| one valid solid: heat_insert | pass | 15764 mm3 |
| one valid solid: hinge_knuckle | pass | 4837 mm3 |
| one valid solid: hinge_barrel_l | pass | 10173 mm3 |
| one valid solid: hinge_barrel_r | pass | 8851 mm3 |
| one valid solid: hinge_wheel | pass | 4423 mm3 |
| one valid solid: hinge_screw | pass | 2069 mm3 |
| side pack shell is whole | pass | base 78 x 146 x 104, base + lid 87818 mm3 |
| a_shell vs Starlink dish | pass | 0.0000 mm3; min gap 0.31 mm |
| a_cover vs Starlink dish | pass | 0.0000 mm3; min gap 21.20 mm |
| adapter vs Starlink dish | pass | 0.0000 mm3; min gap 0.04 mm |
| b_side_r vs Starlink dish | pass | 0.0000 mm3; min gap 0.03 mm |
| b_side_r_lid vs Starlink dish | pass | 0.0000 mm3; min gap 54.62 mm |
| b_side_l vs Starlink dish | pass | 0.0000 mm3; min gap 0.03 mm |
| b_side_l_lid vs Starlink dish | pass | 0.0000 mm3; min gap 54.62 mm |
| leg_plate vs Starlink dish | pass | 0.0000 mm3; min gap 53.80 mm |
| leg_foot vs Starlink dish | pass | 0.0000 mm3; min gap 89.49 mm |
| heat_insert vs Starlink dish | pass | 0.0000 mm3; min gap 65.27 mm |
| hinge_knuckle vs Starlink dish | pass | 0.0000 mm3; min gap 40.03 mm |
| hinge_barrel_l vs Starlink dish | pass | 0.0000 mm3; min gap 40.03 mm |
| hinge_barrel_r vs Starlink dish | pass | 0.0000 mm3; min gap 40.03 mm |
| hinge_wheel vs Starlink dish | pass | 0.0000 mm3; min gap 38.28 mm |
| hinge_screw vs Starlink dish | pass | 0.0000 mm3; min gap 46.75 mm |
| A slide-in sweep, 25 mm to seated (1 mm steps) | pass | worst overlap 0.000 mm3 (latch teeth excluded: they ride over the floor) |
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
| right pack seated: clear of A | pass | 0.000 mm3 (latch tooth in its notch, block on its stop) |
| right pack slide-on path along the underside, home to 145 mm back (37 positions) | pass | worst 0.000 mm3 at 0.0 mm against the dish and A (latch tooth excluded: it flexes) |
| left pack seated: clear of A | pass | 0.000 mm3 (latch tooth in its notch, block on its stop) |
| left pack slide-on path along the underside, home to 145 mm back (37 positions) | pass | worst 0.000 mm3 at 0.0 mm against the dish and A (latch tooth excluded: it flexes) |
| seated pack is held by A in every direction but its slide | pass | away from the dish (0.5 mm): 139.9 mm3 overlap; outward (+x, 0.5 mm): 160.5 mm3 overlap; back along the slide (0.5 mm): 0.6 mm3 overlap; further in along the slide (0.2 mm): 29.8 mm3 overlap (dovetail lip, latch tooth in its notch, block on the pocket's end face; toward the dish: the dish) |
| latch arm strain (ASA, yield about 3 %) | pass | 0.9 % (1.4 thick, 13.4 long, deflects 0.8); release: press the arm's end in the block's rear face |
| b_side_r vs b_side_l | pass | 0 mm3 |
| connector faces meet head-on when docked | pass | plug face 1.5 proud of the block face, socket face 1.5 deep in the pocket's end face: gap 0.00 mm (bodies touch, 0.000 mm3 overlap); centred at x +-59.5, 20 above the underside; faces square to the slide, so the pins meet without wiping |
| side pack: 8 x 26650, BMS and plug body inside the shell | pass | 8 cells; 0.000 mm3 against shell/dish, 0.000 between cells, 0.000 BMS/plug vs cells; min gap cells to the dish 6.4 mm |
| side pack energy | note | 8 x LiFePO4 26650 4.0 Ah in 4S2P: 102 Wh per pack, 307 Wh with A's own block |
| A's 8 cells inside its block zone | pass | 8 cells, 282503 of 282503 mm3 inside |
| A 8-cell block: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| A BMS: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| Pi stack: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| Pi plug room: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| PCB + 14 mm parts: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| PCB tab (option A): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| J101 plug room (battery A + B-bus): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| J301 plug room (PV): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| front plug room (J401, J504, J501, J502): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| B-bus fuse block (2 x 10 A): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| inline 15 A battery fuse: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| sensor breakout (BME688 + SHTC3): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| port body: breather vent M12: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| port body: PV gland M12: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| port body: power switch 12 mm IP67 LED: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| port body: AudioMoth USB-C 12 mm: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| port body: RP-SMA bulkhead (camera WiFi): inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| socket body R: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| socket body L: inside A, clear of shell, cover, insert, adapter, dish | pass | 0.00 mm3 |
| A's zones clear of each other | pass | 19 zones; 0 mm3 everywhere |
| PCB parts envelope to the Pi stack >= 3 mm | pass | 8.1 mm (front plug room to the Pi stack 2.8) |
| room above the PCB parts | note | to the Pi stack or the cell block: 8.9 at board y 0 (under the cell block), 15.7 at board y 33, 8.1 at board y 66 mm |
| A underside closed (cover + heat insert) | pass | 575 plan points sampled; 0 open, e.g. [] |

## Kick-leg sweep, both side packs on

Mass about 4.67 kg (dish 1.1, 26650 cells 95 g each, BMS + holder 90 g per pack, Pi stack 200, PCB 90, harness 160, printed parts solid ASA, machined parts 6061; assumed). Centre of mass dish frame y -95, z -43. Locked: the dog teeth engage at every 10 deg of leg.

| Leg | Dish tilt | Rests on | CoM margin | Foot load | Hinge moment | Tipping wind | Clash |
|---|---|---|---|---|---|---|---|
| 0 deg | 8.9 deg | underside y -192 + leg barrel | 61 mm | 0 N | 0.00 N m | 78 m/s | 0.0 mm3 |
| 10 deg | 18.0 deg | leg foot + leg barrel | 51 mm | 20 N | 2.37 N m | 42 m/s | 0.0 mm3 |
| 20 deg | 25.9 deg | leg foot + dish rim | 70 mm | 35 N | 4.08 N m | 37 m/s | 0.0 mm3 |
| 30 deg | 29.6 deg | leg foot + dish rim | 71 mm | 35 N | 3.95 N m | 34 m/s | 0.0 mm3 |
| 40 deg | 33.3 deg | leg foot + dish rim | 71 mm | 35 N | 3.78 N m | 31 m/s | 0.0 mm3 |
| 50 deg | 37.0 deg | leg foot + dish rim | 70 mm | 35 N | 3.59 N m | 28 m/s | 0.0 mm3 |
| 60 deg | 40.5 deg | leg foot + dish rim | 67 mm | 35 N | 3.35 N m | 26 m/s | 0.0 mm3 |
| 70 deg | 43.9 deg | leg foot + dish rim | 62 mm | 35 N | 3.09 N m | 23 m/s | 0.0 mm3 |
| 80 deg | 47.2 deg | leg foot + dish rim | 57 mm | 35 N | 2.79 N m | 21 m/s | 0.0 mm3 |
| 90 deg | 50.2 deg | leg foot + dish rim | 49 mm | 36 N | 2.45 N m | 19 m/s | 0.0 mm3 |
| 100 deg | 53.0 deg | leg foot + dish rim | 40 mm | 37 N | 2.06 N m | 17 m/s | 0.0 mm3 |
| every leg position rests stably (packs on) | pass | tilt 8.9..53.0 deg; least centre-of-mass margin 40 mm |

## Kick-leg sweep, side packs off (A alone)

Mass about 2.79 kg (dish 1.1, 26650 cells 95 g each, BMS + holder 90 g per pack, Pi stack 200, PCB 90, harness 160, printed parts solid ASA, machined parts 6061; assumed). Centre of mass dish frame y -75, z -30. Locked: the dog teeth engage at every 10 deg of leg.

| Leg | Dish tilt | Rests on | CoM margin | Foot load | Hinge moment | Tipping wind | Clash |
|---|---|---|---|---|---|---|---|
| 0 deg | 8.9 deg | underside y -192 + leg barrel | 39 mm | 0 N | 0.00 N m | 48 m/s | 0.0 mm3 |
| 10 deg | 18.0 deg | leg foot + leg barrel | 29 mm | 7 N | 0.79 N m | 24 m/s | 0.0 mm3 |
| 20 deg | 25.9 deg | leg foot + dish rim | 94 mm | 19 N | 2.20 N m | 33 m/s | 0.0 mm3 |
| 30 deg | 29.6 deg | leg foot + dish rim | 95 mm | 19 N | 2.12 N m | 30 m/s | 0.0 mm3 |
| 40 deg | 33.3 deg | leg foot + dish rim | 95 mm | 19 N | 2.02 N m | 27 m/s | 0.0 mm3 |
| 50 deg | 37.0 deg | leg foot + dish rim | 93 mm | 19 N | 1.91 N m | 25 m/s | 0.0 mm3 |
| 60 deg | 40.5 deg | leg foot + dish rim | 90 mm | 18 N | 1.78 N m | 23 m/s | 0.0 mm3 |
| 70 deg | 43.9 deg | leg foot + dish rim | 86 mm | 19 N | 1.63 N m | 21 m/s | 0.0 mm3 |
| 80 deg | 47.2 deg | leg foot + dish rim | 80 mm | 19 N | 1.47 N m | 20 m/s | 0.0 mm3 |
| 90 deg | 50.2 deg | leg foot + dish rim | 72 mm | 19 N | 1.28 N m | 18 m/s | 0.0 mm3 |
| 100 deg | 53.0 deg | leg foot + dish rim | 62 mm | 20 N | 1.07 N m | 16 m/s | 0.0 mm3 |
| every leg position rests stably (A alone) | pass | tilt 8.9..53.0 deg; least centre-of-mass margin 29 mm |
| leg clears the dish, A and the packs, locked and unlocked | pass | locked (10 deg steps) worst 0.00 mm3; unlocked swing (5 deg steps, leg 1.5 mm left, wheel 2 mm out) worst 0.00 mm3 |
| thumbwheel can back off 2 mm in its bay | pass |  |

## Structure (design load 3 x static: knocks, a hand on the dish, wind)

| Check | Result | Detail |
|---|---|---|
| dog clutch (6061-T6, square teeth: positive, no slip) | pass | worst static hinge moment 4.08 N m, design 12.2 N m: tooth root shear 6.8 MPa (limit 140), flank bearing 7.1 MPa (limit 240) |
| knuckle anchorage (2 x M5 A4 into brass inserts in the blister) | pass | design 556 N per screw: insert bearing 7.9 MPa in ASA (limit 50 / 4) |
| leg tongues at the barrel (6061-T6, 2 x 15.5 x 4) | pass | bending 148 MPa at the design moment (yield 240) |
| leg plate (6061-T6, 90 x 4) | pass | bending 51 MPa at the design moment (yield 240) |
| side-pack latch tooth (ASA) with the dish vertical on a tree | pass | pack 939 g; design 28 N on 6.4 mm2 of lock face: 4.3 MPa bearing (ASA about 30 MPa); the strap across the packs is the primary hold on a tree |
| tipping in wind | note | free-standing it tips in a frontal gust of about 16 m/s at the worst setting (Cd 1.2, no stakes). Stake the foot (two 6.5 mm holes) for unattended use |
| foot | note | worst static foot load 37 N (design 112 N) on a 90 x 15 TPU foot |

## Seal, print, envelope

| Check | Result | Detail |
|---|---|---|
| A cover cord seal | pass | 1.5 cord: 20 % squeeze, 78 % fill |
| a_shell (dish side down): 256 mm bed, flat face down | pass | 141 x 191 x 103; bed contact 5977 mm2; 63 overhang faces, widest span 141.0 mm |
| a_cover (outer face down): 256 mm bed, flat face down | pass | 141 x 196 x 30; bed contact 13994 mm2; 3 overhang faces, widest span 93.0 mm |
| adapter: 256 mm bed, flat face down | pass | 141 x 147 x 4; bed contact 17302 mm2; 0 overhang faces, widest span 0.0 mm |
| b_side_r (open rim down): 256 mm bed, flat face down | pass | 78 x 166 x 101; bed contact 661 mm2; 16 overhang faces, widest span 58.0 mm |
| b_side_r_lid (flat): 256 mm bed, flat face down | pass | 58 x 151 x 2; bed contact 8744 mm2; 0 overhang faces, widest span 0.0 mm |
| leg_foot (TPU, outer lip down): 256 mm bed, flat face down | pass | 90 x 16 x 6; bed contact 1317 mm2; 0 overhang faces, widest span 0.0 mm |
| envelope | note | folded: 260 wide x 342 long (dish 260 x 299), 119 mm from the dish face to the underside at the tail; about 4.7 kg with both packs (2.8 kg A alone) |

**All checks pass.**
