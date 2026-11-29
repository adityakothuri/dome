# BSC014N06NS (Infineon) : block B3, bus-side FET Q302 of the battery A input stage (the FET that holds off a reversed pack)

Source: `refs/datasheets/bsc014n06ns.pdf`, Infineon "BSC014N06NS Final datasheet", Revision 2.6, 2024-05-11, 14 pages (text: `refs/datasheets/txt/bsc014n06ns.txt`). Fetched from infineon.com on 2026-11-29.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure on a rendered page.
Pages rendered and checked by eye: p.5 (static and dynamic tables: min / typ / max columns), p.7 (Diagram 3, safe operating area), p.9 (Diagram 9, on-resistance against temperature).
Stock (JLC assembly lookup, 2026-11-29): `C113391 | BSC014N06NS | Infineon Technologies | TDSON-8-FL | Extended | stock 29816 | 1+ $1.5157`.

## 1. Package and ordering
- PG-TDSON-8, 5 x 6 mm class with bottom drain pad; type / ordering code BSC014N06NS, marking 014N06NS (p.1).
- Outline PG-TDSON-8-U04 (p.11): A (height) 0.90 to 1.20 mm; D 4.80 to 5.35; E 5.70 to 6.10; D1 3.70 to 4.40; E1 3.40 to 3.76; pitch e 1.27; b 0.26 to 0.54; L 0.45 to 0.72. **Height 1.20 mm max.**
- Footprint: Figures 2 and 3 (p.12, p.13) are drawings only, no numbers in the text. Take the land pattern from the rendered figure, not from the BSC070N10LS5 footprint (D1 / E1 differ).
- "Fully qualified according to JEDEC for Industrial Applications" (p.1). Not AEC-Q101. 175 C rated, 100 % avalanche tested (p.1).

## 2. Pin table (p.1)
| Pin | Name | Function | Planned connection on Dome A |
|---|---|---|---|
| 1, 2, 3 | Source | Source | HUB_RB_SRC (common source with Q301, U301 SRC pin) |
| 4 | Gate | Gate | HUB_RB_G (U301 GATE) |
| 5, 6, 7, 8 (and bottom pad) | Drain | Drain | BAT_BANK |
Internal body diode: anode source, cathode drain (p.1 symbol).

## 3. Absolute maximum ratings (Table 2, p.3)
| Parameter | Value |
|---|---|
| VDS (V(BR)DSS min, VGS 0, 1 mA) | 60 V (p.5) |
| VGS | -20 to +20 V |
| ID continuous, VGS 10 V | 257 A at TC 25 C; 182 A at TC 100 C; 31 A at TA 25 C with RthJA 50 K/W |
| ID pulsed | 1028 A |
| Avalanche energy, single pulse | 580 mJ at 50 A, RGS 25 ohm |
| Ptot | 188 W at TC 25 C; 3.0 W at TA 25 C, RthJA 50 K/W |
| Tj, Tstg | -55 to 175 C |

## 4. Recommended operating conditions
Not given as a separate table.

## 5. Key electrical values we design with (Tj 25 C unless noted)
| Parameter | Min | Typ | Max | Page |
|---|---|---|---|---|
| VGS(th), VDS = VGS, 120 uA | 2.1 V | 2.8 V | 3.3 V | p.5 |
| IDSS at 60 V, 25 C | | 0.5 uA | 1 uA | p.5 |
| IDSS at 60 V, 125 C | | 10 uA | 100 uA | p.5 |
| IGSS at 20 V | | 10 nA | 100 nA | p.5 |
| **RDS(on), VGS 10 V, 50 A** | | **1.2 mohm** | **1.45 mohm** | p.5 |
| RDS(on), VGS 6 V, 12.5 A | | 1.6 mohm | 2.2 mohm | p.5 |
| RDS(on) at VGS 10 V against Tj (Diagram 9) [curve] | | about 1.75 mohm at 125 C | about 2.25 mohm at 125 C | p.9 |
| RG | | 2 ohm | 3 ohm | p.5 |
| Ciss / Coss / Crss at VDS 30 V | | 6500 / 1500 / 59 pF | 8125 / 1875 / 118 pF | p.5 |
| Crss at VDS near 0 V (Diagram 11) [curve] | | about 1300 pF | | p.9 |
| Qg, 0 to 10 V | | 89 nC | 104 nC | p.6 |
| Qgs / Qgd | | 28 / 16 nC | - / 21 nC | p.5 |
| Gate plateau | | 4.3 V | | p.6 |
| Body diode VSD at 50 A | | 0.84 V | 1.2 V | p.6 |
| Body diode continuous current | | | 156 A (TC 25 C) | p.6 |

Safe operating area (Diagram 3, p.7, TC 25 C, single pulse) [curve, read from a 110 dpi render of a log-log plot, treat as +/-40 %]: at VDS 14.6 V about 25 A for 1 ms, about 4.5 A for 10 ms, under 1 A DC. At VDS 30 V about 5 A for 1 ms, about 1 A for 10 ms.

## 6. Default state / 7. I2C
Not applicable. Enhancement mode: off with VGS = 0.

## 8. Design numbers for Dome A (battery A input stage, `state/calcs/battery_input_stage.md`)
- Voltage: a reversed 14.6 V pack with the bus live at 14.6 V puts 29.2 V across this FET = 49 % of 60 V; with the bus at the 26.0 V TVS clamp, 40.6 V = 68 %. Inside the 80 % rule (48 V) in both cases [calc].
- Gate: the LM74502 drives up to 13.9 V (lm74502.md section 5): 70 % of the 20 V rating. On-resistance is specified at 10 V (p.5).
- Conduction at 7.3 A: 1.45 mohm max gives 10.6 mV and 77 mW; at 125 C about 2.25 mohm, 120 mW [calc].
- Thermal: 77 to 120 mW x 50 K/W (p.3 note 2 board) = 4 to 6 C rise [calc].

## 9. Layout
No layout section in the datasheet. Bottom drain pad carries the current and the heat; RthJC 0.5 typ / 0.8 max K/W, RthJA 50 K/W on 6 cm2 of 70 um copper (p.4).

## 10. Thermal (p.4)
RthJC 0.5 / 0.8 K/W (typ / max); RthJC top 20 K/W max; RthJA 50 K/W max on the note 2 board.

## 11. CONCERNS for Dome A
1. On-resistance is 0.21 mohm higher than the SQJA36EP it replaces in the bus-side position (1.45 against 1.24 mohm max at 25 C). The pair is 2.69 mohm max at 25 C against 2.48 mohm before [calc].
2. Not automotive qualified (p.1); the SQJA36EP in the other position is.
3. The footprint is not the same as the BSC070N10LS5 or the SQJA36EP: own land pattern needed (p.12, p.13).
4. Leakage 1 uA max at 25 C, 100 uA max at 125 C at 60 V (p.5): this is the current a reversed pack pulls out of a dead bus through this FET; see the clamp calculation in `state/calcs/battery_input_stage.md`. No value at 14.6 V or at 60 to 85 C is given.

## 12. NOT FOUND
- IDSS at any voltage other than 60 V or any temperature between 25 and 125 C.
- A numeric land pattern (drawings only).
- AEC qualification.
