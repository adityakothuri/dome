# Audit: Dome B v11 on A v42 (CAD only)

Three packs in one row on A's lid, connector ends toward A's bottom edge. The hub (middle) drops onto the plug in A's lid (held in a plug carrier fitted from inside the cap); the leaves slide sideways onto the hub's side sockets and under the 45 deg tongues on the hub lid. Connector is the 8 x 20 placeholder.

| Check | Result | Detail |
|---|---|---|
| one valid solid: A cap v42 | pass | 73965 mm3 |
| one valid solid: A plug carrier | pass | 2020 mm3 |
| one valid solid: B hub_base | pass | 47377 mm3 |
| one valid solid: B leaf_R_base | pass | 47266 mm3 |
| one valid solid: B leaf_L_base | pass | 47266 mm3 |
| one valid solid: B hub_lid | pass | 23050 mm3 |
| one valid solid: B leaf_R_lid | pass | 22386 mm3 |
| one valid solid: B leaf_L_lid | pass | 22386 mm3 |
| leaf_L vs hub | pass | 0.0000 mm3 |
| leaf_L vs leaf_R | pass | 0.0000 mm3 |
| leaf_L: battery / connectors / fuse zone / lid vs shell | pass | 0.0000 mm3 |
| hub vs leaf_R | pass | 0.0000 mm3 |
| hub: battery / connectors / fuse zone / lid vs shell | pass | 0.0000 mm3 |
| leaf_R: battery / connectors / fuse zone / lid vs shell | pass | 0.0000 mm3 |
| packs vs A (cap, base, adapter, cover, tray, lid plug) | pass | worst 0.0000 mm3 |
| packs vs Starlink dish | pass | packs end at z -70.5, dish back reaches z -30.1: 40.4 mm air |
| cap v42 vs base v41 | pass | 0.0000 mm3 |
| cap v42 vs tray v40 | pass | 0.0000 mm3 |
| cap v42 vs A lid plug | pass | 0.0000 mm3 |
| cap v42 vs plug carrier | pass | 0.0000 mm3 |
| cap + lid plug vs zone battery | pass | 0.0000 mm3 (assumed 142 x 85 x 25, sharp box (part number open)) |
| cap + lid plug vs zone tray | pass | 0.0000 mm3 (v40 STEP reused) |
| cap + lid plug vs zone pi_stack | pass | 0.0000 mm3 (assumed) |
| cap + lid plug vs zone pi_plug_room | pass | 0.0000 mm3 (assumed) |
| cap + lid plug vs zone pcb | pass | 0.0000 mm3 (assumed (board not designed)) |
| cap + lid plug vs zone usb_wifi | pass | 0.0000 mm3 (assumed) |
| cap + lid plug vs zone harness_L | pass | 0.0000 mm3 (assumed) |
| cap + lid plug vs zone harness_R | pass | 0.0000 mm3 (assumed) |
| cap + lid plug vs zone gland_nuts | pass | 0.0000 mm3 (assumed) |
| cap + lid plug vs zone port_fuse | pass | 0.0000 mm3 (assumed: one 10 A blade fuse holder lying on the tray (was the 3-way block); 12 mm of wire room under the plug) |
| hub floor socket on A's plug | pass | offset x -0.000, y +0.000 mm |
| leaf_R plug on hub side socket | pass | offset y -0.000, z +0.000 mm |
| leaf_L plug on hub side socket | pass | offset y +0.000, z +0.000 mm |
| A plug face meets hub socket face | pass | face gap 0.00 mm with the hub flat on the lid |
| leaf_R plug face meets hub socket face | pass | face gap 0.00 mm with the packs face to face |
| leaf_L plug face meets hub socket face | pass | face gap 0.00 mm with the packs face to face |
| hub turned end-for-end: cannot mate | pass | its floor has no socket over A's plug; it stops 1.5 mm proud on the plug face |
| hub correctly placed: seats flush | pass | lift needed 0.0 mm |
| upside-down leaf: blocked before the pins reach the pads | pass | stops 1.50 mm out, so its plug face is 1.50 mm from the socket face (pins ~1 mm proud) and 3 mm off in height |
| correct leaf: seats face to face | pass | gap needed 0.00 mm |
| leaf_L held down by the hub lid tongue | pass | contact after 0.21 mm lift (45 deg faces, 0.4 mm clearance) |
| leaf_R held down by the hub lid tongue | pass | contact after 0.21 mm lift (45 deg faces, 0.4 mm clearance) |
| pinout | note | - + + - is symmetric, so even a mated flip could not reverse polarity (CLAUDE.md 7.3) |

## Envelope

| Metric | v11 | v10 |
|---|---|---|
| pack footprint outside A's outline | 44 % (19016 of 42880 mm2) | 47 % |
| row width / past the dish edge | 266.4 mm / 3.2 mm each side | 268.4 / 4.2 |
| row y | -147.5 .. 12.3 | -141 .. 15.8 |
| back of the stack | z -99.5: 106.1 mm behind the sky face, 69.4 beyond the dish back | 106 mm |
| A highest point on the lid | z -72.0 (plug face, under the hub) | rib to z -99.3 |
| leaf centre of mass vs A's diagonal edge | x 88.8 at y -60.6; A's edge at x 74.0: 14.8 mm outside | v10 also outside (x 89.8) |

The leaves' centres of mass lie outside A's diagonal walls (as in v10). The 45 deg tongues on the hub lid hold each leaf's inner edge down, so a leaf cannot tip off A on the bench or be levered off by the strap.

## Cap fasteners

| Check | Result | Detail |
|---|---|---|
| seat at (-51.5, -38) | pass | seat edge 5.92 mm in from the outer face (rule >= lid chamfer + 1 = 4.0) |
| seat at (+51.5, -38) | pass | seat edge 5.92 mm in from the outer face (rule >= lid chamfer + 1 = 4.0) |
| seat at (-77.0, -87) | pass | seat edge 5.92 mm in from the outer face (rule >= lid chamfer + 1 = 4.0) |
| seat at (+77.0, -87) | pass | seat edge 5.92 mm in from the outer face (rule >= lid chamfer + 1 = 4.0) |
| seat at (-102.5, -136) | pass | seat edge 5.92 mm in from the outer face (rule >= lid chamfer + 1 = 4.0) |
| seat at (+102.5, -136) | pass | seat edge 5.92 mm in from the outer face (rule >= lid chamfer + 1 = 4.0) |
| screw seats vs heat-spreader pocket | pass | thinnest wall 3.40 mm (v40-size pocket broke into the (-77, -87) seat) |
| M3 x 16 engagement | pass | head top h 60.65 (lid h 61.0), tip h 43.0: 5.0 mm into the 6 mm insert, 2.0 above the hole bottom |
| B lid screw M2.5 x 8 countersunk | pass | head flush in a 3.6 mm lid boss, 4.2 mm into a 6 mm pilot |
| cap-base cord seal | pass | 1.5 mm cord, tongue 1.0 x 0.6 in a 1.6 x 1.8 groove: 20 % squeeze, 78 % gland fill (v40 tongue 1.2: 105 %, would not close) |
| plug carrier bond land | pass | narrowest flange land round the lid window 1.85 mm |
| leaf_R_lid bond land on its +y wall | pass | 0.99 of the 1.6 mm wall top under the lid |
| hub_lid bond land on its +y wall | pass | 1.60 of the 1.6 mm wall top under the lid |
| wire room behind the hub floor socket | pass | 9.0 mm from its stop lip to the fuse zone |
| wire room under A's plug | pass | 11.5 mm from the carrier's stop lip to the port fuse zone |

## Print (orientation as printed; overhang = downward face steeper than 50 deg from vertical, bed face excluded)

| Part, orientation, size | Bed fit | Overhang faces (height above bed: span x length) |
|---|---|---|
| A cap v42: lid down, 227 x 147 x 14 | pass | 6 faces, widest unsupported span 7.2 mm. z 3.0: 7.2 x 7.2; z 3.0: 7.2 x 7.2; z 3.0: 7.2 x 7.2; z 3.0: 7.2 x 7.2; z 3.0: 7.2 x 7.2; z 3.0: 7.2 x 7.2 |
| A plug carrier: flange down, 30 x 18 x 9 | pass | 0 faces, widest unsupported span 0.0 mm. none |
| B hub_base: floor down, 160 x 89 x 27 | pass | 8 faces, widest unsupported span 10.8 mm. z 1.5: 10.8 x 22.8; z 6.5: 8.4 x 20.4; z 23.1: 5.0 x 8.4; z 23.1: 5.0 x 8.4; z 22.1: 1.0 x 6.4; z 22.1: 1.0 x 6.4; +2 more (largest span listed first) |
| B leaf_R_base: floor down, 160 x 90 x 27 | pass | 3 faces, widest unsupported span 7.5 mm. z 23.1: 7.5 x 8.4; z 1.7: 1.0 x 10.4; z 22.1: 1.0 x 6.4 |
| B leaf_L_base: floor down, 160 x 90 x 27 | pass | 3 faces, widest unsupported span 7.5 mm. z 23.1: 7.5 x 8.4; z 1.7: 1.0 x 10.4; z 22.1: 1.0 x 6.4 |
| B hub_lid: top down, 160 x 91 x 4 | pass | 0 faces, widest unsupported span 0.0 mm. none |
| B leaf_R_lid: top down, 160 x 88 x 4 | pass | 0 faces, widest unsupported span 0.0 mm. none |
| B leaf_L_lid: top down, 160 x 88 x 4 | pass | 0 faces, widest unsupported span 0.0 mm. none |

**All checks pass.**

Not verified (needs parts): the connector outline (placeholder), magnet pull holding a leaf, docking feel, battery size, fuse holder size.
