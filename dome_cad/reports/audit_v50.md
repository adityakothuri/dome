# Audit: Dome v50 hinged battery base (CAD only)

Flat sealed base on the ground holds every battery and the electronics; the Starlink Mini latches onto a tilt frame hinged at its bottom edge; a prop clamped in a toothed rack sets 0..40 deg; three B cassettes slide into the base's left side. Connector, batteries, Pi stack and PCB are assumed sizes.

| Check | Result | Detail |
|---|---|---|
| one valid solid: tilt_frame | pass | 139742 mm3 |
| one valid solid: base_tray | pass | 422850 mm3 |
| one valid solid: base_lid | pass | 267701 mm3 |
| one valid solid: cassette | pass | 54271 mm3 |
| one valid solid: cassette_lid | pass | 22678 mm3 |
| one valid solid: cam_handle | pass | 457 mm3 |
| one valid solid: cam_blade | pass | 131 mm3 |
| one valid solid: prop | pass | 11352 mm3 |
| one valid solid: adapter v41 | pass | 64060 mm3 |
| one valid solid: release key v41 | pass | 6723 mm3 |
| tilt  0 deg | **FAIL** | prop slider at dish y -50.8; overlaps {'frame/lid': 1824.789, 'prop/frame': 1033.037}; frame/dish to lid min gap 0.00 mm |
| tilt  5 deg | **FAIL** | prop slider at dish y -52.2; overlaps {'frame/lid': 1824.789, 'prop/frame': 634.012}; frame/dish to lid min gap 0.00 mm |
| tilt 10 deg | **FAIL** | prop slider at dish y -54.6; overlaps {'frame/lid': 1824.789, 'prop/frame': 391.995}; frame/dish to lid min gap 0.00 mm |
| tilt 15 deg | **FAIL** | prop slider at dish y -58.0; overlaps {'frame/lid': 1824.789, 'prop/frame': 243.007}; frame/dish to lid min gap 0.00 mm |
| tilt 20 deg | **FAIL** | prop slider at dish y -62.6; overlaps {'frame/lid': 1824.789, 'prop/frame': 118.894}; frame/dish to lid min gap 0.00 mm |
| tilt 25 deg | **FAIL** | prop slider at dish y -68.3; overlaps {'frame/lid': 1824.789, 'prop/frame': 39.43}; frame/dish to lid min gap 0.00 mm |
| tilt 30 deg | **FAIL** | prop slider at dish y -75.5; overlaps {'frame/lid': 1824.789}; frame/dish to lid min gap 0.00 mm |
| tilt 35 deg | **FAIL** | prop slider at dish y -84.5; overlaps {'frame/lid': 1824.789}; frame/dish to lid min gap 0.00 mm |
| tilt 40 deg | **FAIL** | prop slider at dish y -97.4; overlaps {'frame/lid': 1824.789}; frame/dish to lid min gap 0.00 mm |
| slider stays on the rack | pass | y -97.4..-50.8 inside rack -104.0..-44.0 (4 mm margin) |
| rack scale | note | 5 deg at y -52.2, 10 deg at y -54.6, 15 deg at y -58.0, 20 deg at y -62.6, 25 deg at y -68.3, 30 deg at y -75.5, 35 deg at y -84.5, 40 deg at y -97.4 (engrave on the rack rail) |
| folded envelope | pass | 274 x 304 base; dish top at Z 40.6, base bottom Z -40: total 80.6 mm; dish Y 0.5..299.5 vs base 0..304 |
| zone A_battery clear of tray and lid | **FAIL** | 2563.540 mm3 (assumed 142 x 85 x 25) |
| zone wire_channel clear of tray and lid | **FAIL** | 4411.540 mm3 (B bus, battery leads) |
| zone pi_stack clear of tray and lid | **FAIL** | 1545.664 mm3 (assumed: Pi 5 on NVMe Base + Witty Pi 5 HAT+, 85 x 56 x 32) |
| zone pi_plug_room clear of tray and lid | **FAIL** | 1730.304 mm3 (right-angle RJ45 / USB-A, 17 mm) |
| zone fuse_block clear of tray and lid | **FAIL** | 197.280 mm3 (assumed 3-way blade block, 10 A per B port) |
| zone pcb clear of tray and lid | **FAIL** | 1725.860 mm3 (PCB envelope sent to the PCB project (one piece, top-side parts <= 14, more height free)) |
| zone front_ports clear of tray and lid | **FAIL** | 3166.139 mm3 (bulkheads, <= 18 mm behind the wall) |
| zones wire_channel / pi_plug_room | **FAIL** | 25424.0 mm3 |
| zones wire_channel / fuse_block | **FAIL** | 9936.0 mm3 |
| cassette B1 in its bay | **FAIL** | 5493.6396 mm3 against tray and lid |
| cassette B2 in its bay | **FAIL** | 5493.6396 mm3 against tray and lid |
| cassette B3 in its bay | **FAIL** | 5493.6396 mm3 against tray and lid |
| cam lock engages the lid groove | **FAIL** | blade top Z -1.9 (lid underside -3.0), no interference |
| cassette plug face meets the bay socket | **FAIL** | plug face X 26.30, socket face X 22.80 (cassette end clearance 0.5 closes on push-in) |
| base lid cord seal | pass | 1.5 cord: 20 % squeeze, 78 % fill |

## Stability (masses partly assumed)

| Item | Mass g |
|---|---|
| dish (Starlink Mini spec) | 1100 |
| 4 bricks (assumed 700 g each) | 2800 |
| printed base + cassettes | 931 |
| frame + adapter + prop | 217 |
| Pi stack, PCB, wiring (assumed) | 450 |
| total | 5498 |

| Tilt | CG height mm | Dish centre height mm | Tip angle (least) | Overturning wind (dish face-on, Cd 1.2) |
|---|---|---|---|---|
| 0 deg | 31 | 70 | 77 deg | 45 m/s (164 km/h) |
| 20 deg | 43 | 124 | 72 deg | 35 m/s (125 km/h) |
| 40 deg | 53 | 169 | 69 deg | 32 m/s (116 km/h) |

Tip angle is how far the whole unit can be tilted before it falls over. Overturning wind ignores ground friction limits and gusts; peg or strap the base in exposed sites.

## PCB envelope (sent to the PCB project)

| Check | Result | Detail |
|---|---|---|
| usable area >= 5,700 mm2 (target 6,200) | pass | 107.7 x 63.5 = 6839 mm2, 6643 after 4 M3 keep-outs |
| smallest dimension >= 45 | pass | 63.5 mm |
| height above the board top >= 14 everywhere | pass | 28.4 mm to the lid underside (whole board) |
| heat edge >= 50 mm against a wall | pass | front edge 107.7 mm at the front wall (shaded by the dish) |
| >= 4 M3 standoffs >= 4 mm from the edges | pass | (30.8, 241.0), (30.8, 294.5), (128.5, 241.0), (128.5, 294.5) |

## Print

| Part, orientation | Result | Detail |
|---|---|---|
| base tray: MJF one piece | pass | 274 x 304 x 37 in a 380 x 284 x 380 bed (FDM: split, see CLAUDE.md) |
| base lid: MJF one piece | pass | 274 x 315 x 21 in a 380 x 284 x 380 bed (FDM: split, see CLAUDE.md) |
| tilt frame (dish side down): FDM | pass | 227 x 173 x 26; 33 overhang faces, widest span 23.1 mm |
| cassette (floor down): FDM | pass | 163 x 89 x 34; 3 overhang faces, widest span 7.5 mm |
| cassette lid (top down): FDM | pass | 160 x 89 x 4; 0 overhang faces, widest span 0.0 mm |
| prop (flat): FDM | pass | 8 x 58 x 36; 1 overhang faces, widest span 8.0 mm |
| cam handle: FDM | pass | 14 x 14 x 4; 1 overhang faces, widest span 14.0 mm |
| cam blade: FDM | pass | 10 x 7 x 3; 0 overhang faces, widest span 0.0 mm |

**FAILED: tilt  0 deg, tilt  5 deg, tilt 10 deg, tilt 15 deg, tilt 20 deg, tilt 25 deg, tilt 30 deg, tilt 35 deg, tilt 40 deg, zone A_battery clear of tray and lid, zone wire_channel clear of tray and lid, zone pi_stack clear of tray and lid, zone pi_plug_room clear of tray and lid, zone fuse_block clear of tray and lid, zone pcb clear of tray and lid, zone front_ports clear of tray and lid, zones wire_channel / pi_plug_room, zones wire_channel / fuse_block, cassette B1 in its bay, cassette B2 in its bay, cassette B3 in its bay, cam lock engages the lid groove, cassette plug face meets the bay socket**
