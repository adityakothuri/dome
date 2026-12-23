# Parts added, removed and changed by the critic fixes D-068 to D-071 (4 Dec 2026), for the floorplan session

Source: `state/CRITIC/2026-12-04_critic_D062_D067.md` (H1, H3, M2, M3, M4). Netlist after this commit: 424 parts (402 fitted), 194 nets. This delta comes on top of
`NEW_PARTS_D061.md`. Sizes are package bodies of parts already on the BOM. **Nothing in `state/placement/` other than this file was edited.**

## Removed
| Ref | Was | Where |
|---|---|---|
| R162 | 9.76 k 0603, shared ICHG leg | U101 pin 9 cluster (its job is now done by R181 at the pin) |

## Changed part or value, same footprint
| Ref | Now | Note |
|---|---|---|
| R101 | WSL25122L000FEA, **2 mohm** 2512 (was 5 mohm) | same 2512 land, Kelvin taps as before |
| R117 | 7.15 k 0.1 % 0603 (was 2.87 k) | unchanged position |
| R114 | 15.8 k 0.1 % 0603 (was 22.6 k 1 %) | now on CHG_ICHG_N (behind R181), not on the pin |
| R179 | 1.82 k 0.1 % 0603 (was 3.74 k) | unchanged position |
| D205 | **5.0SMDJ54CA/TR13** (bidirectional, as D201 / D204; was 5.0SMDJ54A) | same SMC land; no cathode band orientation any more |
| C1212 (new value class) | see Added | - |

## Moved electrically (no size change)
- **Input polymers, 4 / 4 split (D-069, TI p.61):** panel side of R101 = C101, C102, C103 and new C160; converter side = C104, C105, C106, C107 (C104 to C106 come BACK to the converter side, reversing D-066), plus the eight 2.2 uF ceramics and C112 at Q101 / Q102.
- **VAC pins behind R182:** U101 pins 32 / 33, C113, C114 and R107 (divider top) are on the new net CHG_VACP; R182 joins it to PV_POS. Keep C113 / C114 at the pins as before; R182 sits between the PV_POS copper and the pins.
- **J1001.17 (ICHG_A_EN)** now also drives Q117.

## Added
| Ref | Part | Footprint | Nets | Where it must sit electrically | Area (mm2) |
|---|---|---|---|---|---|
| C160 | 100SXV15M 15 uF 100 V polymer (as C101) | 8 x 12 mm can, 12 mm tall | PV_POS / GND | with C101 to C103 on the PANEL side of R101 | 80 |
| R181 | 6.81 k 0.1 % (RT0603BRD076K81L) | 0603 | U101 pin 9 / CHG_ICHG_N | **AT U101 pin 9** (the pin net is only pin 9, R181, R137 / C134 and TP118): ground return of the network short to the IC ground (layout priority 8, p.71) | 3 |
| Q115, Q116, Q117 | NX138BKVL | SOT-23 | in series with Q110, Q111, Q114 (same gates P1_CHG_EN, P2_CHG_EN, ICHG_A_EN) | each next to its partner in the ICHG cluster | 3 x 9 |
| TP118 | test pad 1.0 mm | pad | ICHG pin net | beside R181 (bring-up resistance check, unpowered only) | 2 |
| R182 | 10 R 0603 (TNPW, as R103) | 0603 | PV_POS / CHG_VACP | between the PV_POS copper and the VAC pins 32 / 33 | 3 |
| D207 | FSV12100V Schottky (as the DNP D103 / D104) | TO-277, 6.5 x 4.4 mm; anode = pads 1 and 2, cathode = tab | A = GND, K = PV_POS | **beside D206 (within 10 mm), on the same PV_POS and GND copper as D206 and Q201's source**, short and wide (negative surge current up to about 100 A); PV clearance 1.0 mm | 30 |
| R203 | 47 R 0603 | 0603 | PV_Q_D / PV_POS | in series with D203's cathode, next to D203 | 3 |
| D1205 | BAT54HT1G | SOD-323 | A = SL_SW_EN, K = SL_DEN_HOLD | at U1201, between the IN line (R1201 / R1211) and R1202 | 4 |
| C1212 | GCJ188R71H223KA01D 22 nF | 0603 | SL_DEN_HOLD / GND | next to D1205 | 3 |
| R1213 | 22 k 0603 | 0603 | SL_DEN_HOLD / GND | next to C1212 | 3 |

About 165 mm2 added (C160 80, D207 30, the rest small).

## Checks the floorplan checker should carry
- D207 within 10 mm of D206, same nets; D205 still within 5 mm of Q201.
- C101 to C103 and C160 on the panel side of R101; C104 to C107 at the FET loop.
- R181 within 3 mm of U101 pin 9; TP118 on the pin net, TP108 on CHG_ICHG_N.
