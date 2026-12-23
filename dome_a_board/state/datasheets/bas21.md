# BAS21 (Nexperia) : block B4, negative clamp on the two wing-pack NTC inputs (D402, D432)

Source: `refs/datasheets/bas21.pdf`, Nexperia product data sheet BAS21, 1 July 2022 (text: `refs/datasheets/txt/bas21.txt`)
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. **[calc]** marks my arithmetic.
Page 4 (Table 7, Figs. 1 to 4) was read on a rendered image on 2026-11-30, and Figs. 1 and 2 from the curve paths of the page; the four table rows are confirmed on the rendered page p.4.

Job: anode to GND, cathode on the node behind the 4.7 k series resistor of each wing NTC input. If the NTC lead is driven negative (a reversed pack), it holds that node at one diode drop below ground so the divider behind it keeps the ADS1115 pin above -0.3 V. In normal use it is reverse biased by 0.1 to 2.4 V and only its leakage matters. `calcs/wing_ntc.md` section 5.

## 1. Package and ordering
SOT23, 3 terminals, 1.9 mm pitch, 2.9 x 1.3 x 1 mm body (p.2). Type number BAS21, marking JS% (p.2). JLCPCB assembly stock, live lookup 2026-11-29 (`scripts/stock_q.py`): **BAS21,215 Nexperia C8661, Extended, 64,795.**

## 2. Pin table (p.2)
| Pin | Symbol | Description | Planned connection on Dome A |
|---|---|---|---|
| 1 | A | anode | GND |
| 2 | n.c. | not connected | no net (the intent file uses the logical pins A, K) |
| 3 | K | cathode | NTC input node behind the series resistor |

## 3. Limiting values (p.3)
| Item | Max |
|---|---|
| Repetitive peak reverse voltage VRRM | 250 V |
| Reverse voltage VR | 200 V |
| Forward current IF, continuous | 200 mA |
| Non-repetitive peak forward current, 1 us / 100 us / 10 ms | 9 / 3 / 1.7 A |
| Repetitive peak forward current | 625 mA |
| Total power dissipation, Tamb <= 25 C, on FR4 | 250 mW |
| Junction temperature | 150 C |

## 4. Recommended operating conditions
Not given as a table. Ambient -55 to 150 C (p.3).

## 5. Key electrical values we design with (p.4, Table 7; same rows on p.1)
| Parameter | Conditions | Min | Typ | Max |
|---|---|---|---|---|
| Forward voltage VF | IF = 100 mA, Tj 25 C | | | 1 V |
| Forward voltage VF | IF = 200 mA, Tj 25 C | | | 1.25 V |
| Reverse current IR | VR = 200 V, Tj 25 C | | | 100 nA |
| Reverse current IR | VR = 200 V, Tj 150 C | | | 100 uA |

- Forward voltage at a few milliamps: only Fig. 1 (p.4), a linear-scale graph from 0 to 600 mA. Read from the curve paths (confirmed on the rendered page p.4) [curve; 3 mA is half a percent of the axis, so +/-0.05 V]: about 0.74 V typ and 0.75 V max at 3 mA and 25 C, 0.81 V at 10 mA, 0.41 V typ at 3 mA and 150 C; the same max curve gives 1.02 V at 100 mA and 1.20 V at 200 mA against the table's 1 V and 1.25 V. Bound used stays: below the 1 V maximum at 100 mA.
- Reverse current against temperature: Fig. 2 (p.4), at VR = VRmax only, maximum and typical lines on a log scale from 0.01 to 100 uA. **CORRECTED on the rendered page p.4 (curve paths): the maximum line is not straight on the log scale; it bows upward.** Maximum at VR = 200 V: 0.13 uA at 30 C, **0.34 uA at 45 C, 0.89 uA at 60 C, 1.7 uA at 70 C**, 4.2 uA at 85 C, 9.9 uA at 100 C, 36 uA at 125 C. Typical line: 0.06 uA at 45 C, 0.16 uA at 60 C, 0.30 uA at 70 C, 0.75 uA at 85 C. (The earlier straight-line derivation between the two table maxima gave 1.2 uA at 70 C: 40 % low. Its 0.35 uA at 45 C stands.) **No figure at a few volts of reverse voltage exists in the sheet.**

## 6. to 9.
Not applicable (a diode).

## 10. Thermal (p.3)
Rth(j-a) 500 K/W on FR4, Rth(j-sp) 330 K/W. In the reversed-lead fault: about 3 mA x 0.8 V = 2.4 mW [calc]: about 1 K.

## 11. CONCERNS for Dome A
1. **Leakage at low reverse voltage and 45 to 70 C is not specified.** The only figures are at 200 V. `calcs/wing_ntc.md` section 6 uses the 200 V maximum line as an upper bound (it took about 1.2 uA at 70 C from a straight line; the figure reads 1.7 uA, see section 5); the real value at under 3 V should be far lower, which is an expectation, not a datasheet fact. Bench check listed there.
2. Forward voltage at 3 mA is bounded by the 100 mA maximum (1 V), not read from a table.
3. A low-leakage diode (BAS116 / BAV199 class, in JLC stock) would give a specified nanoamp figure; not chosen because no datasheet for it is in the repo yet. Noted as the fallback.

## 12. NOT FOUND
- Reverse current at 1 to 5 V, at any temperature.
- Forward voltage at 1 to 10 mA as a table value; its temperature coefficient.
- ESD rating of the part itself.
