# 5.0SMDJ58A (Wayon) : block B2, PV input TVS (slot 5), with the other 58 V and 60 V candidates

Source for the recommended part: `refs/datasheets/5.0smdj_wayon.pdf`, Wayon "5.0SMDJxx(C)A", Document W03020011, Rev E, (c) 2019 (text: `refs/datasheets/txt/5.0smdj_wayon.txt`). Downloaded from the LCSC copy for C5247938.
Comparison sources: `smcj_littelfuse.pdf` (SMCJ series, revised 11/20/15), `smdj_littelfuse.pdf` (SMDJ series, revised 11/20/15), `tpsmc_littelfuse.pdf` (TPSMC series, revised 05/11/21), `5.0smdj_brightking.pdf` (TVS-5.0SMDJ SERIES-001(A1)).
Every fact carries its page as (p.N), with the file named when it is not the Wayon sheet. Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure.
Stock and price are from the JLCPCB assembly lookup on 2026-11-28.

## 1. Package and ordering
- SMC, JEDEC DO-214AB, two terminals, moulded, UL 94V-0 compound, MSL 1 (p.1).
- Dimensions in mm (p.4): **A (height) 2.06 to 2.70**; B (lead width) 2.90 to 3.20; D (body width) 5.59 to 6.22; E (body length) 6.60 to 7.40. The letter-to-feature mapping is from the drawing; height is 2.70 mm max on any reading.
- 5.0SMDJ58A = unidirectional. 5.0SMDJ58CA = bidirectional (p.2).
- LCSC C5247938, JLC Extended, **assembly stock 2633**, about $0.33.
- AEC qualification: none stated. "RoHS & UL497B Compliant" (p.1).

## 2. Pin table
| Pin | Name | Function (p.1, p.4) | Planned connection on Dome A |
|---|---|---|---|
| Cathode (band) | K | Breaks down in reverse at VBR | PV+ after the fuse, as close to the connector as possible |
| Anode | A | | PV- / PGND |

## 3. Absolute maximum ratings (p.1)
| Parameter | Value |
|---|---|
| Peak pulse power, 10/1000 us | 5000 W |
| Peak forward surge current, 8.3 ms half sine, unidirectional only | 300 A |
| Power dissipation on infinite heat sink, TL = 50 C | 6.5 W |
| Operating junction temperature | -65 to +150 C |
| Storage temperature | -65 to +150 C |

Ratings are for the part "mounted on 5.0 x 5.0 mm2 copper pad to each terminal" (Note 3, p.1).

## 4. Recommended operating conditions
None given beyond the stand-off voltage.

## 5. Key electrical values we design with (p.2)
| Parameter | 5.0SMDJ58A |
|---|---|
| Reverse stand-off voltage VRWM | 58 V |
| Breakdown voltage VBR at IT = 1 mA | **64.4 V min, 71.2 V max** |
| Maximum clamping voltage VC at IPP | **93.6 V** |
| Peak pulse current IPP, 10/1000 us | **53.5 A** |
| Maximum reverse leakage at VRWM | 5 uA |
| 8/20 us current rating | NOT FOUND (only the power-versus-pulse-width curve, Figure 1, p.3) |

Figures (p.3) [curve]:
- **Figure 2, pulse derating:** straight line from 100 % at 25 C ambient to 0 % at 150 C. So about 84 % at 45 C, 52 % at 85 C. (The Littelfuse sheets draw a different line: 100 % at 25 C to 50 % at 150 C junction, smdj_littelfuse p.4.)
- Figure 4, junction capacitance: for a breakdown voltage near 65 V, a few thousand pF at zero bias, unidirectional. Not read more closely than that.
- Figure 5: steady-state power 6.5 W up to 50 C lead temperature, falling to 0 at 150 C.
- Figure 6: forward surge 300 A for 1 cycle falling to about 75 A at 100 cycles (unidirectional only).

## 6. Default state / 7. I2C
Not applicable.

## 8. What each candidate clamps at
All 58 V parts from every maker read here share the same table values: VBR 64.4 to 71.2 V at 1 mA and VC 93.6 V at IPP. All 60 V parts: 66.7 to 73.7 V and 96.8 V. They differ only in IPP, so the higher-power part gives a lower clamp at any given surge current.

Dynamic resistance [calc] = (VC - VBR) / IPP. Two values are given: with VBR at its maximum (the worst-case device that still meets the VC limit) and with VBR at its minimum.

| Part | Maker | Type | LCSC | Stock | VRWM | VBR min / max | VC at IPP (10/1000 us) | Rdyn (VBR max / VBR min) | Leakage at VRWM | Page |
|---|---|---|---|---|---|---|---|---|---|---|
| **5.0SMDJ58A** | Wayon | uni, 5 kW | C5247938 | 2633 | 58 V | 64.4 / 71.2 V | **93.6 V at 53.5 A** | **0.42 / 0.55 ohm** | 5 uA | p.2 |
| SMDJ58CA | Littelfuse | bi, 3 kW | C192416 | 1662 | 58 V | 64.4 / 71.2 V | 93.6 V at 32.1 A | 0.70 / 0.91 ohm | 2 uA | smdj_littelfuse p.2 |
| SMCJ58A | Littelfuse | uni, 1.5 kW | C409417 | 1264 | 58 V | 64.4 / 71.2 V | 93.6 V at 16.1 A | 1.39 / 1.81 ohm | 1 uA | smcj_littelfuse p.2 |
| TPSMC68A | Littelfuse | uni, 1.5 kW, AEC-Q101 | C1975364 | 3000 | 58.1 V | 64.6 / 71.4 V | 92.0 V at 16.5 A | 1.25 / 1.66 ohm | 1 uA | tpsmc_littelfuse p.1, p.2 |
| 5.0SMDJ60A/TR13 | Brightking | uni, 5 kW | C522704 | 28798 | 60 V | 66.7 / 73.7 V | 96.8 V at 51.7 A | 0.45 / 0.58 ohm | 2 uA | 5.0smdj_brightking p.2 |
| SMDJ60CA | Littelfuse | bi, 3 kW | C2649874 | 3019 | 60 V | 66.7 / 73.7 V | 96.8 V at 31.0 A | 0.75 / 0.97 ohm | 2 uA | smdj_littelfuse p.2 |
| SMCJ60A | Littelfuse | uni, 1.5 kW | C224057 | 818 | 60 V | 66.7 / 73.7 V | 96.8 V at 15.5 A | 1.49 / 1.94 ohm | 1 uA | smcj_littelfuse p.2 |

Estimated clamp at lower surge currents, worst-case device, 25 C [calc: V = VBR max + Rdyn x I; a straight-line model between two datasheet points, not a datasheet curve]:

| Surge current (10/1000 us) | 5.0SMDJ58A | SMDJ58CA | SMCJ58A | 5.0SMDJ60A |
|---|---|---|---|---|
| 1 mA (breakdown) | 71.2 V | 71.2 V | 71.2 V | 73.7 V |
| 5 A | 73.3 V | 74.7 V | 78.2 V | 75.9 V |
| 10 A | 75.4 V | 78.2 V | 85.1 V | 78.2 V |
| 16 A | 77.9 V | 82.4 V | 93.5 V | 80.9 V |
| 20 A | 79.6 V | 85.2 V | over rating | 82.6 V |
| 30 A | 83.8 V | 92.1 V | over rating | 87.1 V |
| at its own IPP | 93.6 V (53.5 A) | 93.6 V (32.1 A) | 93.6 V (16.1 A) | 96.8 V (51.7 A) |
| **Current at which the clamp reaches 80 V** | **21 A** | 12.6 A | 6.3 A | 14.1 A |
| Current at which the clamp reaches 85 V (BQ25756 VAC abs max) | 33 A | 19.8 A | 9.9 A | 25.3 A |

Temperature: the Littelfuse sheets give VBR at TJ = VBR at 25 C x (1 + alphaT x (TJ - 25)) with alphaT typically 0.1 %/C (smdj_littelfuse p.1). The Wayon sheet gives no coefficient. If the same 0.1 %/C applies [assumption], VBR max is about 75.5 V at 85 C and the 80 V point of the 5.0SMDJ58A falls from 21 A to about 11 A [calc]; VBR min is about 62.1 V at -10 C, still above the 58 V ACOV ceiling and the 51.6 V cold Voc.

## 9. Layout
Ratings assume 5 x 5 mm copper on each terminal (p.1). Place across PV+ / PV- at the connector, ahead of everything else.

## 10. Thermal
6.5 W steady state at 50 C lead (p.1). No junction-to-lead figure on the Wayon sheet. Littelfuse SMDJ: 15 C/W junction to lead, 75 C/W junction to ambient (smdj_littelfuse p.1).

## 11. CONCERNS for Dome A
1. **No 58 V or 60 V TVS can hold the PV node under the 80 % line of an 80 V FET (64 V).** The breakdown voltage alone is 64.4 to 71.2 V at 1 mA (p.2): the part is not even conducting at 64 V. With a stand-off of at least 57.2 V this is unavoidable. Stated plainly: an 80 V FET behind this TVS sees 71 to 80 V in any real surge, 89 to 100 % of its rating.
2. **An 80 V FET stays under its absolute maximum only for surges up to about 21 A (10/1000 us, worst-case device, 25 C) with the 5 kW part,** about 12.6 A with the 3 kW part and about 6.3 A with the 1.5 kW part [calc]. Hot, the 5 kW figure falls to roughly 11 A [calc, assumed coefficient]. Above that current the clamp runs up to 93.6 V. The surge current that Dome A must survive is not defined in the notes I was given; until it is, 80 V FETs on the PV side are not shown to be safe. **100 V FETs hold the full 93.6 V clamp (94 % of rating, absolute maximum respected, 80 % rule not).**
3. **A 65 V ideal-diode controller cannot sit behind this TVS.** The LM74700-Q1's ANODE to GND absolute maximum is 65 V (`lm74700-q1.md` section 3). The TVS only starts to conduct between 64.4 and 71.2 V, and clamps at 73 to 94 V under surge. The controller would be over its absolute maximum in every surge. The LM74910-Q1's input absolute maximum of 70 V (74 V for one variant, `lm74910-q1.md` section on variants) is also below the worst-case breakdown of 71.2 V.
4. **The BQ25756's own VAC pin (85 V abs max, `bq25756.md` concern 4) is exceeded above about 33 A** with the 5 kW part [calc], and the 68 V derating line there cannot be met by any of these parts.
5. **Unidirectional versus bidirectional is a system choice, not a part detail.** A unidirectional part conducts forward at about 1 V if the PV string is connected backwards, shorting the string through the TVS: 6 A of short-circuit current continuously, about 6 W in an SMC package rated 6.5 W on an infinite heat sink (p.1) [calc], with a 10 A fuse that will not blow. A bidirectional part (5.0SMDJ58CA, SMDJ58CA) blocks instead and lets the full reverse voltage, up to -52 V, reach whatever comes next, which then needs its own reverse blocking. Decide which with the reverse-polarity plan. In-stock bidirectional options: Littelfuse SMDJ58CA (C192416, 1662), Littelfuse SMDJ60CA (C2649874, 3019), Yangjie 5.0SMDJ58CA (C20599596, 1948, datasheet could not be downloaded, not verified).
6. **Wayon is not a first-tier maker and the sheet is thin:** no temperature coefficient, no 8/20 us rating, no thermal resistance, no AEC claim. The Littelfuse parts with full datasheets are only in stock at 1.5 kW (uni) or 3 kW (bi). If maker pedigree outweighs clamp voltage, the choice is Littelfuse SMDJ58CA (bi) and concern 2's current limit drops to 12.6 A.
7. **Pulse rating falls with temperature:** 84 % at 45 C, 52 % at 85 C ambient on the Wayon curve (p.3) [curve].
8. **Stand-off margin:** 58 V against the 57.2 V requirement (1.1 x 52 V): 0.8 V over. ACOV maximum is 58.0 V (`calcs/charger_bq25756.md`), equal to the stand-off; leakage at stand-off is 5 uA max (p.2), harmless on the PV side.

## 12. NOT FOUND
- 8/20 us peak current as a number (any of the sheets read).
- Temperature coefficient of VBR on the Wayon sheet.
- Capacitance as a number (figure only).
- A clamp-voltage-versus-current curve. The table in section 8 is a two-point straight-line estimate.
- The surge level Dome A must survive (not a datasheet item; needed to close concern 2).

## Alternatives considered
Listed with their numbers in section 8. Also seen, not usable today: Littelfuse SMDJ58A (C1976309, stock 95); Littelfuse 5.0SMDJ58CA (C3720029, stock 174); Bourns 5.0SMDJ58CA (C1973351, stock 99); Vishay SMC5K58A-M3/H (C1973465, stock 46); Littelfuse 5.0SMDJ60A (C2649881, stock 19); Yangjie SMDJ58AQ (C20604975, stock 2635) and Yangjie 5.0SMDJ60A (C20599602, stock 2913), whose datasheets could not be downloaded (the LCSC link returned a web page), so they are not verified.
