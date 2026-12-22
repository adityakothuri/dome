# Connector and fastener hole audit, Dome P1 rev11

`scripts/audit_holes.py rev11` on `step/rev11/`. Registry built from the layout tables; every connector named there must have an entry and every entry a hole. Ligament: least distance from the hole's faces to any unrelated face of the part, minimum 1.2 mm (three 0.4 mm lines).

**91 checks, 20 failures.**

| Check | Part | Bought part | Result | |
|---|---|---|---|---|
| port: breather vent M12 | a_shell | breather vent M12 | dia 12.00 (spec 12.2-12.7); DIAMETER OUT OF SPEC; through; ligament 5.00 to cylinder at (-20.0, -192.5, -62.5) | **FAIL** |
| port: PV gland M12 | a_shell | PV gland M12 | dia 12.00 (spec 12.2-12.7); DIAMETER OUT OF SPEC; through; ligament 4.70 to cylinder at (-3.3, -192.5, -62.5) | **FAIL** |
| port: RP-SMA bulkhead (camera WiFi) | a_shell | RP-SMA bulkhead (camera WiFi) | dia 6.60 (spec 6.5-7.0); through; ligament 4.70 to cylinder at (8.0, -192.5, -62.5) | PASS |
| port: power switch 12 mm IP67 LED | a_shell | power switch 12 mm IP67 LED | dia 12.00 (spec 12.1-12.7); DIAMETER OUT OF SPEC; through; ligament 4.70 to cylinder at (3.3, -192.5, -62.5) | **FAIL** |
| port: AudioMoth USB-C 12 mm | a_shell | AudioMoth USB-C 12 mm | dia 12.00 (spec 12.1-12.7); DIAMETER OUT OF SPEC; through; ligament 5.00 to cylinder at (20.0, -192.5, -62.5) | **FAIL** |
| sensor vent M12 (cover) | a_cover | Amphenol LTW VENT-PS1YBK-N8001 (M12 x 1.5, ePTFE, IP69K, with nut), same as the rear breather | dia 12.20 (spec 12.2-12.7); through; ligament 2.60 to cylinder at (14.09, -21.71, -92.5) | PASS |
| sensor vent cap (stand bar) | stand_bar | vent cap clearance | dia 22.00 (spec 21.0-30.0); through; ligament 4.00 to plane at (21.0, -12.0, -95.5) | PASS |
| well cover: M16 split, Ethernet (blank it) | well_cover | M16 x 1.5 sealing plug | dia 16.20 (spec 16.2-16.7); through; ligament 5.70 to plane at (24.6, -22.0, -20.0) | PASS |
| cover screw (47.40, -20.00): stand bar | stand_bar | M3 x 16 ISO 7380 button head | dia 3.40 (spec 3.3-3.6); through; ligament 1.92 to plane at (50.6, -18.31, -95.5) | PASS |
| cover screw (47.40, -20.00): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 0.33 to plane at (49.66, -18.82, -94.3); LIGAMENT < 1.2; countersink dia 6.58 | **FAIL** |
| cover screw (47.40, -20.00): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 0.85 to plane at (49.93, -18.68, -92.5); LIGAMENT < 1.2 | **FAIL** |
| cover screw (-47.40, -20.00): stand bar | stand_bar | M3 x 16 ISO 7380 button head | dia 3.40 (spec 3.3-3.6); through; ligament 1.92 to plane at (-50.6, -18.31, -95.5) | PASS |
| cover screw (-47.40, -20.00): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 0.33 to plane at (-49.66, -18.82, -94.3); LIGAMENT < 1.2; countersink dia 6.58 | **FAIL** |
| cover screw (-47.40, -20.00): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 0.85 to plane at (-49.93, -18.68, -92.5); LIGAMENT < 1.2 | **FAIL** |
| cover screw (61.90, -48.00): stand bar | stand_bar | M3 x 16 ISO 7380 button head | dia 3.40 (spec 3.3-3.6); through; ligament 2.19 to plane at (65.34, -46.18, -95.5) | PASS |
| cover screw (61.90, -48.00): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 0.37 to plane at (64.22, -46.79, -94.3); LIGAMENT < 1.2; countersink dia 6.58 | **FAIL** |
| cover screw (61.90, -48.00): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 0.91 to plane at (64.48, -46.66, -92.5); LIGAMENT < 1.2 | **FAIL** |
| cover screw (-61.90, -48.00): stand bar | stand_bar | M3 x 16 ISO 7380 button head | dia 3.40 (spec 3.3-3.6); through; ligament 2.19 to plane at (-65.34, -46.18, -95.5) | PASS |
| cover screw (-61.90, -48.00): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 0.37 to plane at (-64.22, -46.79, -94.3); LIGAMENT < 1.2; countersink dia 6.58 | **FAIL** |
| cover screw (-61.90, -48.00): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 0.91 to plane at (-64.48, -46.66, -92.5); LIGAMENT < 1.2 | **FAIL** |
| cover screw (69.00, -135.00): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 1.56 to plane at (73.3, -135.0, -94.3); countersink dia 6.58 | PASS |
| cover screw (69.00, -135.00): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 1.50 to plane at (70.6, -138.11, -92.5) | PASS |
| cover screw (-69.00, -135.00): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 1.56 to plane at (-73.3, -135.0, -94.3); countersink dia 6.58 | PASS |
| cover screw (-69.00, -135.00): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 1.50 to plane at (-70.6, -138.11, -92.5) | PASS |
| cover screw (52.70, -187.50): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 0.43 to plane at (52.7, -190.2, -94.3); LIGAMENT < 1.2; countersink dia 6.58 | **FAIL** |
| cover screw (52.70, -187.50): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 1.00 to plane at (52.7, -190.5, -92.5); LIGAMENT < 1.2 | **FAIL** |
| cover screw (-52.70, -187.50): cover | a_cover | M3 x 16 button (front) / M3 x 10 ISO 10642 csk (rear) | dia 3.40 (spec 3.3-3.6); through; ligament 0.43 to plane at (-52.7, -190.2, -94.3); LIGAMENT < 1.2; countersink dia 6.58 | **FAIL** |
| cover screw (-52.70, -187.50): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 8.0 (>= 6.7); ligament 1.00 to plane at (-52.7, -190.5, -92.5); LIGAMENT < 1.2 | **FAIL** |
| adapter screw (60.0, -140.0): adapter | adapter | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament inf; countersink dia 6.30 | PASS |
| adapter screw (60.0, -140.0): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.0 (>= 6.7); ligament 2.00 to cylinder at (64.0, -140.0, -16.5) | PASS |
| adapter screw (-60.0, -140.0): adapter | adapter | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament inf; countersink dia 6.30 | PASS |
| adapter screw (-60.0, -140.0): shell insert | a_shell | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.0 (>= 6.7); ligament 2.00 to cylinder at (-56.0, -140.0, -16.5) | PASS |
| Pi post (-42.5, -183.8) | a_shell | M2.5 x 6 into an M2.5 x 4 heat-set insert | dia 2.50 (spec 3.5-3.7); DIAMETER OUT OF SPEC; depth 2.0 (>= 5.0); TOO SHALLOW; ligament 1.75 to cylinder at (-39.5, -183.8, -11.5) | **FAIL** |
| Pi post (-42.5, -134.8) | a_shell | M2.5 x 6 into an M2.5 x 4 heat-set insert | dia 2.50 (spec 3.5-3.7); DIAMETER OUT OF SPEC; depth 2.0 (>= 5.0); TOO SHALLOW; ligament 1.75 to cylinder at (-39.5, -134.8, -11.5) | **FAIL** |
| Pi post (15.5, -183.8) | a_shell | M2.5 x 6 into an M2.5 x 4 heat-set insert | dia 2.50 (spec 3.5-3.7); DIAMETER OUT OF SPEC; depth 2.0 (>= 5.0); TOO SHALLOW; ligament 1.75 to cylinder at (18.5, -183.8, -11.5) | **FAIL** |
| Pi post (15.5, -134.8) | a_shell | M2.5 x 6 into an M2.5 x 4 heat-set insert | dia 2.50 (spec 3.5-3.7); DIAMETER OUT OF SPEC; depth 2.0 (>= 5.0); TOO SHALLOW; ligament 1.75 to cylinder at (18.5, -134.8, -11.5) | **FAIL** |
| pack screw R: pack block | b_side_r | M4 x 30 ISO 4762 | dia 4.50 (spec 4.4-4.8); through; ligament 1.71 to cylinder at (76.61, -189.74, -65.5) | PASS |
| pack screw R: A insert | a_shell | M4 x 8.1 heat-set insert | dia 5.60 (spec 5.5-5.7); depth 10.0 (>= 9.1); ligament 1.80 to plane at (75.6, -166.5, -65.5) | PASS |
| pack screw L: pack block | b_side_l | M4 x 30 ISO 4762 | dia 4.50 (spec 4.4-4.8); through; ligament 1.71 to cylinder at (-76.61, -189.74, -65.5) | PASS |
| pack screw L: A insert | a_shell | M4 x 8.1 heat-set insert | dia 5.60 (spec 5.5-5.7); depth 10.0 (>= 9.1); ligament 1.80 to plane at (-75.6, -166.5, -65.5) | PASS |
| pack lid R (82.0, -187.1): lid | b_side_r_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (85.5, -187.1, -23.8); countersink dia 6.78 | PASS |
| pack lid R (82.0, -187.1): base insert | b_side_r | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (78.2, -187.1, -25.4) | PASS |
| pack lid R (82.0, -26.4): lid | b_side_r_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (85.5, -26.4, -23.8); countersink dia 6.78 | PASS |
| pack lid R (82.0, -26.4): base insert | b_side_r | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (78.2, -26.4, -25.4) | PASS |
| pack lid R (131.0, -187.1): lid | b_side_r_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (134.5, -187.1, -23.8); countersink dia 6.78 | PASS |
| pack lid R (131.0, -187.1): base insert | b_side_r | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (131.0, -190.9, -25.4) | PASS |
| pack lid R (131.0, -26.4): lid | b_side_r_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (134.5, -26.4, -23.8); countersink dia 6.78 | PASS |
| pack lid R (131.0, -26.4): base insert | b_side_r | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (131.0, -22.6, -25.4) | PASS |
| pack lid L (-82.0, -187.1): lid | b_side_l_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (-85.5, -187.1, -23.8); countersink dia 6.78 | PASS |
| pack lid L (-82.0, -187.1): base insert | b_side_l | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (-78.2, -187.1, -25.4) | PASS |
| pack lid L (-82.0, -26.4): lid | b_side_l_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (-85.5, -26.4, -23.8); countersink dia 6.78 | PASS |
| pack lid L (-82.0, -26.4): base insert | b_side_l | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (-78.2, -26.4, -25.4) | PASS |
| pack lid L (-131.0, -187.1): lid | b_side_l_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (-134.5, -187.1, -23.8); countersink dia 6.78 | PASS |
| pack lid L (-131.0, -187.1): base insert | b_side_l | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (-131.0, -190.9, -25.4) | PASS |
| pack lid L (-131.0, -26.4): lid | b_side_l_lid | M3 x 8 ISO 10642 csk | dia 3.40 (spec 3.3-3.6); through; ligament 1.21 to plane at (-134.5, -26.4, -23.8); countersink dia 6.78 | PASS |
| pack lid L (-131.0, -26.4): base insert | b_side_l | M3 x 5.7 heat-set insert | dia 4.00 (spec 3.9-4.1); depth 7.5 (>= 6.7); ligament 1.80 to plane at (-131.0, -22.6, -25.4) | PASS |
| hinge screw bar (29.1) | stand_bar | M4 x 8 ISO 7380 into captured M4 nut | dia 4.50 (spec 4.4-4.8); through; ligament 1.35 to plane at (32.22, -44.2, -98.9) | PASS |
| hinge screw bar (46.9) | stand_bar | M4 x 8 ISO 7380 into captured M4 nut | dia 4.50 (spec 4.4-4.8); through; ligament 1.35 to plane at (50.02, -44.2, -98.9) | PASS |
| hinge screw bar (-46.9) | stand_bar | M4 x 8 ISO 7380 into captured M4 nut | dia 4.50 (spec 4.4-4.8); through; ligament 1.35 to plane at (-50.02, -47.8, -98.9) | PASS |
| hinge screw bar (-29.1) | stand_bar | M4 x 8 ISO 7380 into captured M4 nut | dia 4.50 (spec 4.4-4.8); through; ligament 1.35 to plane at (-32.22, -47.8, -98.9) | PASS |
| hinge screws panel (4, Southco 17.8 x 28 pattern) | stand_panel | M4 x 8 into captured M4 nuts | 4 through holes in range, least ligament 1.35 | PASS |
| Powerpole A R: housing in its window | a_shell | Anderson PP15/45 pair (housing) | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole A R: wire hole through the back lip | a_shell | 2 x 14 AWG leads | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole B R: housing in its window | b_side_r | Anderson PP15/45 pair (housing) | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole B R: wire hole through the back lip | b_side_r | 2 x 14 AWG leads | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole A L: housing in its window | a_shell | Anderson PP15/45 pair (housing) | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole A L: wire hole through the back lip | a_shell | 2 x 14 AWG leads | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole B L: housing in its window | b_side_l | Anderson PP15/45 pair (housing) | opening clear (overlap 0.000 mm3) | PASS |
| Powerpole B L: wire hole through the back lip | b_side_l | 2 x 14 AWG leads | opening clear (overlap 0.000 mm3) | PASS |
| sensor STEMMA QT cable slot (chamber +x wall) | a_cover | STEMMA QT / Qwiic cable, plug body passes before fitting (cable 1.0 x 4 flat; checked 5 x 2.5) | opening clear (overlap 0.000 mm3) | PASS |
| Starlink DC pigtail slot (well cover) | well_cover | Starlink Mini DC lead, butyl-sealed (6.5 x 10.5 section checked) | opening clear (overlap 0.000 mm3) | PASS |
| cover screw (47.40, -20.00): coaxial | stand_bar -> a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (-47.40, -20.00): coaxial | stand_bar -> a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (61.90, -48.00): coaxial | stand_bar -> a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (-61.90, -48.00): coaxial | stand_bar -> a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (69.00, -135.00): coaxial | a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (-69.00, -135.00): coaxial | a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (52.70, -187.50): coaxial | a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| cover screw (-52.70, -187.50): coaxial | a_cover -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| adapter screw (60.0, -140.0): coaxial | adapter -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| adapter screw (-60.0, -140.0): coaxial | adapter -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| pack screw R: coaxial | b_side_r -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| pack screw L: coaxial | b_side_l -> a_shell | fastener axis | axes within 0.000 mm | PASS |
| pack lid R (82.0, -187.1): coaxial | b_side_r_lid -> b_side_r | fastener axis | axes within 0.000 mm | PASS |
| pack lid R (82.0, -26.4): coaxial | b_side_r_lid -> b_side_r | fastener axis | axes within 0.000 mm | PASS |
| pack lid R (131.0, -187.1): coaxial | b_side_r_lid -> b_side_r | fastener axis | axes within 0.000 mm | PASS |
| pack lid R (131.0, -26.4): coaxial | b_side_r_lid -> b_side_r | fastener axis | axes within 0.000 mm | PASS |
| pack lid L (-82.0, -187.1): coaxial | b_side_l_lid -> b_side_l | fastener axis | axes within 0.000 mm | PASS |
| pack lid L (-82.0, -26.4): coaxial | b_side_l_lid -> b_side_l | fastener axis | axes within 0.000 mm | PASS |
| pack lid L (-131.0, -187.1): coaxial | b_side_l_lid -> b_side_l | fastener axis | axes within 0.000 mm | PASS |
| pack lid L (-131.0, -26.4): coaxial | b_side_l_lid -> b_side_l | fastener axis | axes within 0.000 mm | PASS |

Hole specs: M12 x 1.5 (vent / gland): 12.2-12.7 (M12 x 1.5 thread: panel hole >= 12.2 (Amphenol LTW VENT-PS1 drawing: 12.2 +0.2)); 12 mm bulkhead (switch / USB-C): 12.1-12.7 (12 mm panel cutout (E-Switch PV series 12 mm; USB-C panel extension '12 mm cutout' listing)); RP-SMA bulkhead: 6.5-7.0 (1/4-36 UNS (6.35) thread: 6.5-6.6 typ.); M16 x 1.5 (blank plug): 16.2-16.7 (M16 x 1.5 thread: panel hole >= 16.2); M3 clearance: 3.3-3.6 (ISO 273 medium 3.4); M4 clearance: 4.4-4.8 (ISO 273 medium 4.5); M3 x 5.7 insert: 3.9-4.1 (CNC Kitchen M3 x 5.7 standard: 4.0 hole, >= 6.7 deep); M4 x 8.1 insert: 5.5-5.7 (CNC Kitchen M4 x 8.1 standard: 5.6 hole, >= 9.1 deep); M2.5 x 4 insert: 3.5-3.7 (CNC Kitchen M2.5 x 4 standard: 3.6 hole, >= 5.0 deep); M12 vent cap clearance: 21.0-30.0 (vent cap about 19-20 dia (measure on arrival))
