# TEDx build: checks

96 checks, 0 failures. CAD only.

| group | item | result | detail |
| --- | --- | --- | --- |
| chamfers | sizes | PASS | back edges 1.5 mm everywhere; A corners [0.0, 3.0]; wing corners [1.7, 29.2] |
| valid single solid | A_base | PASS | 1 solid(s), 259.9 cm3 |
| valid single solid | A_lid | PASS | 1 solid(s), 71.7 cm3 |
| valid single solid | adapter | PASS | 1 solid(s), 63.2 cm3 |
| valid single solid | well_cover | PASS | 1 solid(s), 5.9 cm3 |
| valid single solid | release_key | PASS | 1 solid(s), 7.5 cm3 |
| valid single solid | wing_base | PASS | 1 solid(s), 178.5 cm3 |
| valid single solid | wing_L_base | PASS | 1 solid(s), 178.5 cm3 |
| valid single solid | wing_lid | PASS | 1 solid(s), 21.2 cm3 |
| valid single solid | stand | PASS | 1 solid(s), 147.5 cm3 |
| print bed 256 | A_base | PASS | 230 x 193 x 69 |
| print bed 256 | A_lid | PASS | 150 x 180 x 9 |
| print bed 256 | adapter | PASS | 150 x 180 x 4 |
| print bed 256 | well_cover | PASS | 58 x 36 x 12 |
| print bed 256 | release_key | PASS | 86 x 155 x 3 |
| print bed 256 | wing_base | PASS | 77 x 180 x 51 |
| print bed 256 | wing_L_base | PASS | 77 x 180 x 51 |
| print bed 256 | wing_lid | PASS | 77 x 180 x 6 |
| print bed 256 | stand | PASS | 228 x 150 x 20 |
| A: part vs part / zone | 50 items | PASS | no overlaps |
| A: part vs shell | every part and zone vs base, lid, adapter, well cover | PASS | clear |
| well cap vs A base and adapter | the cap stands on A's floor round the well | PASS | 0.000 mm3 |
| Starlink plug path | a 13.5 dia x 34.5 plug from either dish port through A's top wall into the well, under the cap | PASS | 0.000 mm3 |
| Ethernet plug path | an RJ45 plug + boot 12.4 x 9.6 x 34.5 from the dish's Ethernet port through A's top wall into the well, under the cap | PASS | 0.000 mm3 |
| Ethernet plug through the cap | the cap's slot passes an RJ45 plug turned on its side (11.7 along the slot, 9.6 across) | PASS | slot 11.5 x 28.0 |
| wing: part vs part / zone | 9 items | PASS | no overlaps |
| wing: part vs shell | pack, fuse, leads, desiccant, access | PASS | clear |
| above the dish | pi_witty | PASS | bottom 40.0, dish 0.0 |
| above the dish | pi_stack | PASS | bottom 7.5, dish 0.0 |
| above the dish | pack_AR | PASS | bottom 5.0, dish 0.0 |
| above the dish | pack_AL | PASS | bottom 5.0, dish 0.0 |
| above the dish | fuse_F2 | PASS | bottom 48.0, dish 19.9 |
| above the dish | fuse_F5 | PASS | bottom 48.0, dish 21.1 |
| above the dish | fuse_F1 | PASS | bottom 48.0, dish 0.0 |
| above the dish | fuse_F6 | PASS | bottom 48.0, dish 0.0 |
| above the dish | wago_bus | PASS | bottom 51.0, dish 0.0 |
| above the dish | relay_3click | PASS | bottom 49.3, dish 22.0 |
| above the dish | bme688 | PASS | bottom 29.5, dish 0.0 |
| above the dish | pack_B | PASS | bottom 14.8, dish 12.4 |
| above the dish | pp_B | PASS | bottom 21.1, dish 13.8 |
| above the dish | fuse_B | PASS | bottom 14.8, dish 9.8 |
| walls | A floor next to the dish >= 2.0 | PASS | 2.10 mm |
| walls | wing floor next to the dish >= 1.2 | PASS | 1.28 mm |
| lid seal | A: 1.5 mm Shore 40-50A cord | PASS | squeeze 20 %, groove fill 92 %; groove side walls 0.90 mm (min 0.85) |
| lid seal | A: cord length | PASS | 656 mm + 5 % vs 1000 mm bought |
| lid seal | wings: EVA gasket | PASS | 3.0 mm EVA strip on a 3.0 mm land, lid 2.0 mm above it: 33 % compression |
| screws | A lid M3 x 16 button | PASS | through 6.0 mm, 5.7 mm of thread in the M3 x 5.7 insert; tip inside the hole: True |
| screws | wing lid M3 x 10 CSK | PASS | through 6.0 mm, 4.0 mm of thread in the M3 x 5.7 insert; tip inside the hole: True |
| screws | wing lock M3 x 10 CSK | PASS | through 5.6 mm, 4.4 mm of thread in the M3 x 5.7 insert; tip inside the hole: True |
| mounting | adapter teeth while sliding (info) | PASS | 19.8 mm3 overlap 5 mm short of home = the teeth riding the dish before they drop into the divots |
| mounting | A 1 mm short of home | PASS | 0.00 mm3 into the dish |
| mounting | A 5 mm short of home | PASS | 0.00 mm3 into the dish |
| mounting | A 12 mm short of home | PASS | 0.00 mm3 into the dish |
| mounting | A 25 mm short of home | PASS | 0.00 mm3 into the dish |
| mounting | wing dropping on, 60 off | PASS | dish 0.00, A 0.00 mm3 |
| mounting | wing dropping on, 5 off | PASS | dish 0.00, A 0.00 mm3 |
| mounting | wing 12 mm low | PASS | dish 0.00, A 0.00 mm3 |
| mounting | wing 6 mm low | PASS | dish 0.00, A 0.00 mm3 |
| mounting | wing 1 mm low | PASS | dish 0.00, A 0.00 mm3 |
| mounting | wing home | PASS | dish 0.00, A 0.00 mm3 |
| mounting | Powerpoles line up | PASS | same x and height; faces 0.6 mm apart at home, engage 7.9 of the 12.0 mm slide |
| lids | base vs lid | PASS | A base / A lid 0.00 mm3; wing base / wing lid 0.00 mm3 (must be 0: the lid has to sit down on its seal) |
| mounting | A vs the WHOLE dish (both halves, port bosses included) | PASS | 0.00 mm3 (the adapter's latch teeth are reported apart) |
| kickstand | folded | PASS | legs, leaves, knuckle vs A, wing, dish: 0.000 mm3; leg top f 79.93 (back 80.0) |
| kickstand | open 90 deg | PASS | dish 41 deg to the ground; CoM 37 mm inside (209 support); hinge load 0.44 N m per leg (rated 1.6, est.); clear 0.00 mm3 |
| kickstand | open 105 deg | PASS | dish 34 deg to the ground; CoM 50 mm inside (238 support); hinge load 0.45 N m per leg (rated 1.6, est.); clear 0.00 mm3 |
| kickstand | open 115 deg | PASS | dish 29 deg to the ground; CoM 58 mm inside (255 support); hinge load 0.44 N m per leg (rated 1.6, est.); clear 0.00 mm3 |
| kickstand | open 120 deg | PASS | dish 26 deg to the ground; CoM 62 mm inside (263 support); hinge load 0.43 N m per leg (rated 1.6, est.); clear 0.00 mm3 |
| kickstand | leg bending (PETG ~50 MPa) | PASS | 5.2 MPa worst case (full half-weight at the tip) |
| ports | pv_plug | PASS | MOCAP SPM1215 M12 x 1.5 plug in a plain 12.2 hole, held from inside by the SPARE vent's M12 x 1.5 nut (no printed thread): keep-out 20 mm out, 0.00 mm3 touched |
| ports | vent_1 | PASS | Amphenol VENT-PS1YBK-N8001 (cap 17, 5.8 out, nut inside): keep-out 12 mm out, 0.00 mm3 touched |
| ports | pushbutton | PASS | E-Switch PV0H240SS 12 mm (M12 x 0.75 nut; 18 behind the panel + solder lugs and wires): keep-out 25 mm out, 0.00 mm3 touched |
| ports | usbc | PASS | IP67 USB-C panel-mount extension (12 mm cutout, 0.3 m cable, OD 4.8) + dust plug: keep-out 35 mm out, 0.00 mm3 touched |
| ports | vent_2 | PASS | Amphenol VENT-PS1YBK-N8001: keep-out 12 mm out, 0.00 mm3 touched |
| ports | all at once | PASS | every plug and cap fits at the same time |
| assembly | pi_stack | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | pack_AR | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | pack_AL | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | relay_3click | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | wago_bus | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | bme688 | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | fuse_F1 | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | fuse_F2 | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | fuse_F5 | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | fuse_F6 | PASS | drops straight in with the lid off (0.00 mm3) |
| assembly | wing pack | PASS | drops straight in (0.00 mm3) |
| battery worst case | pack_AR | PASS | 111.6 x 39.6 x 72.5 on its VHB: base 0.00 mm3, lid 0.00 mm3 |
| battery worst case | pack_AL | PASS | 111.6 x 39.6 x 72.5 on its VHB: base 0.00 mm3, lid 0.00 mm3 |
| battery worst case | wing pack | PASS | 111.6 x 72.5 x 39.6 on its VHB: base 0.00 mm3, lid 0.00 mm3; 0.4 to the fuse holder |
| battery worst case | pack_AR, print 0.2 tight per side | PASS | 111.6 x 39.6 x 72.5 passes the mouth and the lid closes, pack 0.1 mm off its 1.1 VHB (press the tape; file the band corners if it binds) |
| battery worst case | pack_AL, print 0.2 tight per side | PASS | 111.6 x 39.6 x 72.5 passes the mouth and the lid closes, pack 0.1 mm off its 1.1 VHB (press the tape; file the band corners if it binds) |
| battery worst case | wing pack, print 0.2 tight per side | PASS | centred, no VHB: base 0.00 mm3, lid 0.00 mm3; fuse holder +0.00 mm (it is on VHB: slide it up if negative) |
| battery worst case | A lid skin over the packs | PASS | 1.8 mm, 1.2 under the 0.6 panel line |
| branding | wing side logo | PASS | 88 mm long, 0.4 deep in the 1.6 wall (1.2 left); f 23.3..39.5 (floor 14.83, seal land 47.9); y -149..-61 |
| branding | A back plate logo | PASS | 100 mm, 0.6 deep in the 3.0 mm stand plate (2.4 left) |
| mounting | clearance to the dish in 13 directions | PASS | 0.4 mm cut every way; the dish moved 0.3 mm in each direction touches nothing; retried 1 cuts that OCC had skipped |
