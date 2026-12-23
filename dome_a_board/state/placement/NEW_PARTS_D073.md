# Parts added and changed by the critic fixes D-073 to D-076 (4 Dec 2026), for the floorplan session

Source: `state/CRITIC/2026-12-04_critic_D068_D072.md` (H1, M1, M2, L2). Netlist after this commit: 435 parts (411 fitted), 199 nets. On top of
`NEW_PARTS_D061.md` and `NEW_PARTS_D068.md`. **Nothing in `state/placement/` other than this file was edited.** All new parts are small.

## Changed: the EVM ICHG RC leaves pin 9 (D-073, owner 4 Dec: no added parts for this)
| Ref | Now | Note |
|---|---|---|
| R137, C134 | **NOT FITTED** footprints, moved electrically to CHG_ICHG_N (behind R181): R137 from CHG_ICHG_N, C134 to GND | the pin net is now only pin 9, R181 and TP118. Keep the two footprints next to R181 / R114 for an EVM-bench option |

## Added
| Ref | Part | Footprint | Nets | Where it must sit electrically | Area (mm2) |
|---|---|---|---|---|---|
| R183, R184 | 1 M 0603 (AF0603FR-071ML) | 0603 | P1_CHG_EN -> Q110 gate; P2_CHG_EN -> Q111 gate | **at the gate pin** of Q110 / Q111 (the gate net between resistor and FET must be short), in the ICHG cluster | 2 x 3 |
| R185, R186 | 1 M 0603 | 0603 | A1_CHG_EN -> Q112 gate; A2_CHG_EN -> Q113 gate | at the gate pin of Q112 / Q113 | 2 x 3 |
| R187 | 1 M 0603 | 0603 | ICHG_A_EN -> Q114 gate | at the gate pin of Q114 | 3 |
| D110 | PMEG10010ELRX (as D101) | SOD-123W, pin 1 = cathode | A = GND, K = CHG_VACP | **at U101 pins 32 / 33**, on the pin side of R182, anode to the IC ground | 6 |
| D111 | PMEG10010ELRX | SOD-123W | A = GND, K = CHG_ACP | at U101 pin 30, pin side of R103, next to C116 | 6 |
| D112 | PMEG10010ELRX | SOD-123W | A = GND, K = CHG_ACN | at U101 pin 29, pin side of R104, next to C117. Keep D111 / D112 symmetric (same copper, same distance) so their leakage matches | 6 |
| TP119, TP120, TP121 | test pads 1.0 mm | pad | CHG_ICHG_D1, CHG_ICHG_D2, CHG_ICHG_A4 (switch-pair midpoints) | beside Q110 / Q115, Q111 / Q116, Q114 / Q117 | 3 x 2 |

About 40 mm2 in the U101 pin 9 / pins 29 to 33 area and the ICHG cluster.

## Not changed by D-077
R139 / C136 stay DNP footprints (`calcs/long_cable_stability.md`: no practical passive leg damps the 1.4 kHz cable mode; a fitted C136 is one
more PV-side ceramic).
