# Critic report, Dome v2 enclosure (kitV)

Verdict: **PASS (with the open items below for Adi)**. Failing rows: none. Open items that are the owner's to accept: F2, F3.

CAD, FEA and slicer results only. Nothing has been printed, assembled, soaked, heated or load-tested. FEA is linear, one part at a time, with ASA taken at 32 MPa across layers.

| id | Test | Number | Source | Result |
| --- | --- | --- | --- | --- |
| S1 | Lid seal | SF 8.968, peak 20.2805 MPa, deflection 0.084 mm; need lift < 0.15 mm, SF 3 | out/fea/S1/ | PASS |
| S2 | Kickstand rail at hinge slip torque | SF 2.415, peak 12.7829 MPa, deflection 2.038 mm; need SF 2.0. Leaf joint modelled as preloaded (holes held, seat held along its normal). With the two 3.4 mm holes held alone: SF 1.498, which the solver flags as a peak at the fixture that keeps rising with a finer mesh | out/fea/S2/ | PASS |
| S3 | Hinge boss insert pull-out (wall held, see CRITIC.md) | SF 2.668, peak 12.3435 MPa, deflection 0.021 mm; need SF 2.0. Wall held: the hinge moment as a whole is assumed to go into the aluminium lid; lid and base are not modelled as an assembly | out/fea/S3/ | PASS |
| S4 | Tether ear, 500 N | SF 3.681, peak 47.2438 MPa, deflection 0.008 mm; need SF 1.5 | out/fea/S4/ | PASS |
| S5 | Wing tongues, 50 N toward the tree | SF 2.331, peak 15.8185 MPa, deflection 0.457 mm; need SF 1.5 | out/fea/S5/ | PASS |
| S5b | Wing tongues, 50 N away from the tree | SF 2.331, peak 15.8185 MPa, deflection 0.457 mm; need SF 1.5 | out/fea/S5b/ | PASS |
| S6 | Kickstand side knock, 20 N | SF 28.591, peak 1.0427 MPa, deflection 0.027 mm; need SF 1.5 | out/fea/S6/ | PASS |
| S7 | Wing strap bar, 200 N | SF 1.97, peak 17.2984 MPa, deflection 1.335 mm; need SF 1.5 | out/fea/S7/ | PASS |
| S7b | Side cover strap bar, 200 N | SF 2.261, peak 18.5861 MPa, deflection 0.099 mm; need SF 1.5 | out/fea/S7b/ | PASS |
| G1 | kit.py --V checks | 56 of 56 | state/kitV_checks.json | PASS |
| G2 | Board audit | 3 pass, 0 fail | scripts/board_audit.py | PASS |
| G3 | Gasket clamping: farthest rim point from a screw or the lip | 57.0 mm at (-0.2, 43.5); 10 screws + the bottom lip; limit 60 | this script, from A_lid.step | PASS |
| G4 | Tool path for every screw | board: 14 of 14 by a straight driver (board_audit); lid, hinge, wing and cover screws are driven from outside faces; port nuts: thin open spanners, vent after button (1 mm between nuts) | board_audit.py; MANUFACTURING.md step 2 | PASS |
| G5 | Wall thickness under 1.2 mm | A_base: thinnest 0.49 (1.3 % of walls); wing_L_base: thinnest 1.52 (0.0 % of walls); wing_R_base: thinnest 1.52 (0.0 % of walls); wing_L_lid: thinnest 1.2 (0.0 % of walls); wing_R_lid: thinnest 1.2 (0.0 % of walls); stand: thinnest 1.51 (0.0 % of walls); latch_plate: thinnest 1.0 (0.1 % of walls); cover_L: thinnest 1.6 (0.0 % of walls); cover_R: thinnest 1.6 (0.0 % of walls). Named: button seat (1.1, clamped by its nut), click-groove roof in the upper tongue pocket (1.0), v41 nose-block edges (0.5 to 1.1, cut from Starlink's STEP, the v41 part printed and latched), latch plate key channel (1.0, v41) | state/print_audit.json | PASS |
| G6 | Each printed part is one valid solid | A_base 1; wing_L_base 1; wing_R_base 1; wing_L_lid 1; wing_R_lid 1; stand 1; latch_plate 1; cover_L 1; cover_R 1 | this script | PASS |
| G7 | Wing dock leads have an open path | five air probes | kit.py | PASS |
| G8 | No closed voids | A_base 1 shell; wing_L_base 1 shell; wing_R_base 1 shell; wing_L_lid 1 shell; wing_R_lid 1 shell; stand 1 shell; latch_plate 1 shell; cover_L 1 shell; cover_R 1 shell | this script | PASS |
| G9 | Positive lock on wings and covers | wing: one M3 through its tab into A; cover: two M3 x 8 into A's wall | kit.py (side cover screws check); manifest ref_screw_tab* | PASS |
| G10 | Cables can be fitted | Ethernet and DC: threaded through 7.8 mm grommet holes first, inside plugs fitted after (stated in MANUFACTURING.md); all other plugs mate inside A | MANUFACTURING.md section 4 | PASS |
| P1 | Bed fit | A_base 231.6x237.6x49.8; wing_L_base 91.4x154.0x70.3; wing_R_base 91.4x154.0x70.3; wing_L_lid 73.3x147.6x1.6; wing_R_lid 73.3x147.6x1.6; stand 230.4x204.5x10.0; latch_plate 227.0x160.1x4.2; cover_L 17.0x126.1x38.3; cover_R 17.0x126.1x38.3 | state/print_audit.json | PASS |
| P2 | Overhangs listed with supports | A_base: 58629 mm2, under the dish-shaped underside, the rails and nose blocks; inside, the bosses stand on 45 degree gussets; wing_L_base: 4171 mm2, under the dish-shaped underside, the two tongues and the lock tab, and the 27 mm bridge under the strap bar; wing_R_base: 4171 mm2, as the left wing; wing_L_lid: 746 mm2, none; wing_R_lid: 746 mm2, none; stand: 36 mm2, none; latch_plate: 0 mm2, none; cover_L: 587 mm2, under the tongues, the lock tab and the strap bar; cover_R: 587 mm2, as the left cover | state/print_audit.json | PASS |
| P3 | Sliced once (OrcaSlicer, generic PETG, P1P) | A_base: 19h 44m 13s, 405.6 g; wing_L_base: 6h 4m 48s, 144.53 g; wing_R_base: 6h 4m 19s, 145.53 g; wing_L_lid: 38m 16s, 20.52 g; wing_R_lid: 38m 17s, 20.52 g; stand: 3h 21m 46s, 131.69 g; latch_plate: 3h 19m 6s, 65.49 g; cover_L: 59m 43s, 18.3 g; cover_R: 59m 43s, 18.3 g | out/slice_kitV/ | PASS |
| F1 | Seal and cap for every opening | lid: sponge gasket + lip + 6 screws; wing lids: sealant + 2 screws; dock: foam ring, flange in RTV, potted back; cables: flanged grommets + RTV; vent: Gore; MC4, USB-C: sealing caps; button: IP67 | MANUFACTURING.md 4, 5 | PASS |
| F2 | Part number and datasheet size for every bought part | open: AudioMoth USB-C (bare MP002443 or pre-wired MP002445/6), Pi USB plug, cable grommets, MC4 cap numbers to confirm, product 266 has no published tolerance | MANUFACTURING.md 5, 8 | OPEN (owner's call) |
| F3 | Heat: a path and a number for every source over 1 W | hand estimate: the box sheds about 11 to 14 W at 25 K rise (lid part-covered by the stand, 3 mm air gap); Pi 5 to 10 W through its post to the lid, board about 4 to 6 W with no path to the lid; so a hot day can exceed it. No thermal model, no test | board session's thermal.md; this estimate | OPEN (owner's call) |
| F4 | Tether, strap, stand-alone use | tether ears S4; strap bars S7, S7b; A alone: kit.py stand check and side covers | kit_fea.py, kit.py | PASS |
