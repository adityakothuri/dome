# TEDx kit: final audit

**58 audit checks, 0 failures.** Build checks: 93 checks, 0 failures. CAD only. CAD, slicer and FEA only; nothing is printed or measured yet.

| group | item | result | detail |
| --- | --- | --- | --- |
| geometry | A_base | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.01 %, 259.9 cm3, 1068 faces |
| walls | A_base | PASS | 0.02 % of sampled surface is thinner than 0.85 mm (1st percentile 0.90 mm, median 2.50); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | A_lid | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 71.7 cm3, 140 faces |
| walls | A_lid | PASS | 0.00 % of sampled surface is thinner than 0.85 mm (1st percentile 1.00 mm, median 2.50); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | adapter | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 63.2 cm3, 153 faces |
| walls | adapter | PASS | 0.05 % of sampled surface is thinner than 0.85 mm (1st percentile 0.90 mm, median 2.96); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | well_cover | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 6.3 cm3, 29 faces |
| walls | well_cover | PASS | 0.00 % of sampled surface is thinner than 0.85 mm (1st percentile 2.00 mm, median 2.00); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | wing_base | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.02 %, 179.2 cm3, 259 faces |
| walls | wing_base | PASS | 0.00 % of sampled surface is thinner than 0.85 mm (1st percentile 1.20 mm, median 1.60); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | wing_L_base | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.02 %, 179.2 cm3, 259 faces |
| walls | wing_L_base | PASS | 0.02 % of sampled surface is thinner than 0.85 mm (1st percentile 1.20 mm, median 1.60); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | wing_lid | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 21.2 cm3, 145 faces |
| walls | wing_lid | PASS | 0.00 % of sampled surface is thinner than 0.85 mm (1st percentile 1.00 mm, median 1.60); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | stand | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 137.2 cm3, 162 faces |
| walls | stand | PASS | 0.08 % of sampled surface is thinner than 0.85 mm (1st percentile 3.01 mm, median 3.01); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | release_key | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 7.5 cm3, 17 faces |
| walls | release_key | PASS | 0.36 % of sampled surface is thinner than 0.85 mm (1st percentile 1.50 mm, median 1.50); thin spots are edges of chamfers, logo and panel-line floors and the seal tongue |
| geometry | coupon_ports | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.01 %, 7.3 cm3, 30 faces |
| geometry | coupon_seal_base | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 1.5 cm3, 40 faces |
| geometry | coupon_seal_lid | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 1.4 cm3, 36 faces |
| geometry | coupon_ear | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 34.8 cm3, 127 faces |
| geometry | coupon_wing_notch | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.02 %, 18.1 cm3, 60 faces |
| geometry | coupon_wing_lid | PASS | valid True, 1 solid, STL watertight True, STL vs STEP volume 0.00 %, 3.5 cm3, 40 faces |
| holes | 34 fastener and port holes from the layout | PASS | all present at the bought part's diameter: ports 12.1-12.2, M3 inserts 4.0, M2.5 inserts 4.0, M4 inserts 5.6, M3 clearance 3.4, M4 clearance 4.5 |
| ligaments | between port holes | PASS | least wall between two holes 7.3 mm (vent_1 / vent_2) |
| ligaments | between caps / flanges outside | PASS | least gap between two caps 2.5 mm (vent_1 / vent_2) |
| print | 00a coupon_ports | PASS | 68.0 x 7.7 x 46.0 mm on the 256 bed; supports none; bed contact 524 mm2; 57m 12s; 8.35 g |
| print | 00b coupon_seal_base | PASS | 26.0 x 10.0 x 16.0 mm on the 256 bed; supports none; bed contact 78 mm2; 23m 49s; 1.78 g |
| print | 00c coupon_seal_lid | PASS | 26.0 x 15.0 x 8.6 mm on the 256 bed; supports none; bed contact 302 mm2; 16m 20s; 1.7 g |
| print | 00d coupon_ear | PASS | 44.0 x 49.4 x 58.5 mm on the 256 bed; supports tree; bed contact 0 mm2; 2h 8m 47s; 37.72 g |
| print | 00e coupon_wing_notch | PASS | 54.0 x 34.5 x 50.4 mm on the 256 bed; supports tree; bed contact 74 mm2; 1h 36m 23s; 20.32 g |
| print | 00f coupon_wing_lid | PASS | 54.0 x 34.5 x 5.6 mm on the 256 bed; supports none; bed contact 1656 mm2; 16m 43s; 4.17 g |
| print | 01 A_base | PASS | 230.2 x 193.5 x 69.0 mm on the 256 bed; supports tree; bed contact 23517 mm2; 10h 55m 47s; 284.72 g |
| print | 02 wing_R_base | PASS | 77.2 x 179.6 x 50.5 mm on the 256 bed; supports tree; bed contact 5460 mm2; 4h 24m 33s; 114.2 g |
| print | 03 wing_L_base | PASS | 77.2 x 179.6 x 50.5 mm on the 256 bed; supports tree; bed contact 5460 mm2; 4h 21m 15s; 113.66 g |
| print | 04 A_lid | PASS | 150.2 x 179.6 x 8.6 mm on the 256 bed; supports none; bed contact 25518 mm2; 1h 59m 2s; 79.02 g |
| print | 05 wing_R_lid | PASS | 77.2 x 179.6 x 5.6 mm on the 256 bed; supports none; bed contact 10660 mm2; 48m 54s; 25.01 g |
| print | 06 wing_L_lid | PASS | 77.2 x 179.6 x 5.6 mm on the 256 bed; supports none; bed contact 10660 mm2; 48m 58s; 25.01 g |
| print | 07 adapter | PASS | 150.2 x 179.6 x 4.2 mm on the 256 bed; supports none; bed contact 23358 mm2; 1h 29m 50s; 61.76 g |
| print | 08 well_cover | PASS | 52.6 x 34.6 x 2.5 mm on the 256 bed; supports none; bed contact 1660 mm2; 13m 57s; 4.46 g |
| print | 09 stand | PASS | 228.2 x 150.0 x 19.9 mm on the 256 bed; supports none; bed contact 20806 mm2; 2h 29m 17s; 97.7 g |
| print | 10 release_key | PASS | 86.0 x 154.9 x 3.0 mm on the 256 bed; supports none; bed contact 1383 mm2; 21m 46s; 7.86 g |
| print | material | PASS | 887 g of the 2000 g bought, 33 h 23 min in total (coupons included) |
| structure (FEA) | leg_bend | PASS | peak 11.0625 MPa, SF 3.038 (need 2.0), deflection 2.45 mm |
| structure (FEA) | leg_side | PASS | peak 1.2012 MPa, SF 26.674 (need 1.5), deflection 0.16 mm |
| structure (FEA) | leg_bend_rev | PASS | peak 11.0625 MPa, SF 3.038 (need 2.0), deflection 2.45 mm |
| structure (FEA) | ear_pry | PASS | peak 16.9397 MPa, SF 1.654 (need 1.5), deflection 0.09 mm |
| structure (FEA) | ear_lift | PASS | peak 9.403 MPa, SF 3.017 (need 1.5), deflection 0.05 mm |
| structure (FEA) | ear_pry_abuse (info) | PASS | peak 28.5857 MPa, SF 0.98: only if a hinge is mounted the wrong way round and forced |
| structure | leg buckling | PASS | buckles at 604 N, worst axial 46.0 N: SF 13.1 |
| structure | M4 inserts / nuts at hinge slip | PASS | 346 N each at 2.7 N m (abuse); heat-set M4 inserts and M4 nuts are normally stronger than this in PETG; not tested here |
| function | bus current | PASS | worst 4.2 A (Starlink 40 W + Pi 8 W at 11.5 V); F5 5 A, relay 6 A, each pack's PCM 7 A (4 in parallel) |
| function | run time (estimate) | PASS | 230 Wh x 0.88 usable / (30 W Starlink + 6 W Pi) = 5.6 h with Starlink on all the time |
| function | charging | PASS | 14.6 V 5 A charger over 4 packs = 1.25 A each (max 3.45); over A's 2 packs alone 2.5 A; never one wing pack alone |
| function | heat inside A (estimate) | PASS | 6.5 W inside, 587 cm2 facing air: walls about 16 K over the room, air inside about 48 C in a 24 C hall (PETG softens near 70 C, packs discharge to 60 C). The Mini's own back runs warm: do not charge the packs while it is running closed |
| function | mass (estimate) | PASS | about 4.4 kg: 4 packs 2.0, Mini 1.1, prints 0.71 (supports removed), Pi stack 0.2, wiring and hardware 0.35 |
| function | on / off | PASS | button (PV0H240SS on the Witty Pi P2): short press boots, press again shuts down cleanly. Starlink follows relay 1 NC: on whenever a pack is connected unless the Pi holds GPIO 8 HIGH. Fully off: lid off, pull F1 + F2, unplug both wings |
