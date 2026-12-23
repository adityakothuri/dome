# BSC014N06NS (Infineon) : block B3, bus-side FET Q302 of the battery A input stage (the FET that holds off a reversed pack)

Source: `refs/datasheets/bsc014n06ns.pdf`, Infineon "BSC014N06NS Final datasheet", Revision 2.6, 2024-05-11, 14 pages (text: `refs/datasheets/txt/bsc014n06ns.txt`). Fetched from infineon.com on 2026-11-29.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure on a rendered page.
Pages rendered and checked by eye: p.5 (static and dynamic tables: min / typ / max columns), p.7 (Diagram 3, safe operating area), p.9 (Diagram 9, on-resistance against temperature).
Rendered-page pass of 2026-11-30 (after the disk-full period): p.7 Diagram 3, p.8 Diagrams 7 and 8, p.9 Diagram 9 and p.10 Diagram 15 were read from the curve paths of the page itself (`pdftocairo -svg`, the curves are vector lines), not by eye; each axis was checked against a printed value (Diagram 3 flat top = 1028 A = ID,pulse of p.3; Diagram 9 = 1.19 / 1.45 mohm at 25 C against the 1.2 / 1.45 of p.5; Diagram 8 = 152 S at 49 A against 150 S typ at 50 A; Diagram 15 = 60.0 V at 25 C). p.12 was looked at as an image.
Stock (JLC assembly lookup, 2026-11-29): `C113391 | BSC014N06NS | Infineon Technologies | TDSON-8-FL | Extended | stock 29816 | 1+ $1.5157`.

## 1. Package and ordering
- PG-TDSON-8, 5 x 6 mm class with bottom drain pad; type / ordering code BSC014N06NS, marking 014N06NS (p.1).
- Outline PG-TDSON-8-U04 (p.11): A (height) 0.90 to 1.20 mm; D 4.80 to 5.35; E 5.70 to 6.10; D1 3.70 to 4.40; E1 3.40 to 3.76; pitch e 1.27; b 0.26 to 0.54; L 0.45 to 0.72. **Height 1.20 mm max.**
- Footprint: Figures 2 and 3 (p.12, p.13) are drawings only, no numbers in the text. "TDSON-8 Fused Leads: Boardpads & Apertures" (confirmed on the rendered page p.12): drain copper 4.41 x 4.55 mm with four 0.60 mm fingers (0.80 deep, 0.67 slots); 1.00 mm from the drain copper to the source-side pads; source pad 3.20 mm wide in all (three fingers 0.50 wide on a 0.77 + 0.50 pitch, 1.10 long, joined by a 0.50 bar), gate pad 0.50 x 1.10 mm, 0.77 mm from the source pad. These are the numbers `footprints.md` already uses for `Infineon_PG-TDSON-8-FL_BSC014N06NS_Drain4.4mm`. Not the BSC070N10LS5 footprint (D1 / E1 differ).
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
| RDS(on) at VGS 10 V, ID 50 A against Tj (Diagram 9) [curve] | | 1.78 mohm at 125 C; 1.52 at 85 C; 1.61 at 100 C | 2.27 mohm at 125 C; 1.90 at 85 C; 2.03 at 100 C | p.9, confirmed on the rendered page p.9 (was about 1.75 / 2.25 by eye) |
| gfs, VDS > 2 x ID x RDS(on)max, ID 50 A | 75 S | 150 S | | p.5 |
| gfs against ID, Tj 25 C (Diagram 8, typical) [curve] | | 54 S at 7 A; 65 S at 10 A; 68 S at 10.7 A; 79 S at 14 A; 85 S at 16 A; 100 S at 21 A; 130 S at 35 A; 152 S at 49 A | | p.8, confirmed on the rendered page p.8 |
| Transfer characteristic ID(VGS), typical (Diagram 7, plotted points every 0.2 V on a 0 to 1200 A axis) [curve] | | 25 C: 0.1 A at 3.4 V, 0.7 A at 3.6 V, 3.9 A at 3.8 V, 15.8 A at 4.0 V, 37 A at 4.2 V. 175 C: 1.4 A at 3.0 V, 3.4 A at 3.2 V, 7.9 A at 3.4 V, 17.6 A at 3.6 V, 33 A at 3.8 V | | p.8, confirmed on the rendered page p.8 |
| V(BR)DSS against Tj, ID 1 mA (Diagram 15; the line passes through the 60 V minimum at 25 C) [curve] | 57.6 V at -55 C; **58.0 V at -40 C**; 60.0 V at 25 C; 64.5 V at 175 C | | | p.10, confirmed on the rendered page p.10 |
| RG | | 2 ohm | 3 ohm | p.5 |
| Ciss / Coss / Crss at VDS 30 V | | 6500 / 1500 / 59 pF | 8125 / 1875 / 118 pF | p.5 |
| Crss at VDS near 0 V (Diagram 11) [curve] | | about 1300 pF | | p.9 |
| Qg, 0 to 10 V | | 89 nC | 104 nC | p.6 |
| Qgs / Qgd | | 28 / 16 nC | - / 21 nC | p.5 |
| Gate plateau | | 4.3 V | | p.6 |
| Body diode VSD at 50 A | | 0.84 V | 1.2 V | p.6 |
| Body diode continuous current | | | 156 A (TC 25 C) | p.6 |

Safe operating area (Diagram 3, p.7, TC 25 C, single pulse, D = 0) [curve], **confirmed on the rendered page p.7 on 2026-11-30, CORRECTED**: read from the curve paths, not by eye. The earlier 110 dpi reading (25 A / 4.5 A / under 1 A at 14.6 V; 5 A / 1 A at 30 V) was 30 to 55 % too high at 1 ms and 10 ms.

| VDS | 1 us | 10 us | 100 us | 1 ms | 10 ms | DC |
|---|---|---|---|---|---|---|
| 10 V | 1028 A | 872 A | 249 A | 34.6 A | 6.5 A | 2.5 A |
| **14.6 V** | 1028 A | 598 A | **170 A** | **16.2 A** | **3.05 A** | 1.18 A |
| 20 V | 1028 A | 436 A | 105 A | 8.6 A | 1.63 A | 0.63 A |
| 29.2 V | 1028 A | 299 A | 49.3 A | 4.05 A | 0.76 A | 0.30 A |
| **30 V** | 1028 A | 291 A | **46.7 A** | **3.84 A** | **0.72 A** | 0.28 A |
| 40 V | 990 A | 218 A | 26.3 A | 2.16 A | 0.41 A | 0.16 A |

Between 100 us and 1 ms the allowed current at 14.6 V falls as t^-1.02; between 10 and 100 us as t^-0.55; between 1 and 10 ms as t^-0.73 [calc].

## 6. Default state / 7. I2C
Not applicable. Enhancement mode: off with VGS = 0.

## 8. Design numbers for Dome A (battery A input stage, `state/calcs/battery_input_stage.md`)
- Voltage: a reversed 14.6 V pack with the bus live at 14.6 V puts 29.2 V across this FET = 49 % of 60 V; with the bus at the 26.0 V TVS clamp, 40.6 V = 68 %. Inside the 80 % rule (48 V) in both cases [calc].
- Gate: the LM74502 drives up to 13.9 V (lm74502.md section 5): 70 % of the 20 V rating. On-resistance is specified at 10 V (p.5).
- Conduction at 7.3 A: 1.45 mohm max gives 10.6 mV and 77 mW; at 125 C 2.27 mohm, 121 mW [calc].
- Thermal: 77 to 121 mW x 50 K/W (p.3 note 2 board) = 4 to 6 C rise [calc].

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
- A numeric land pattern in the text (the numbers are on the drawing of p.12, see section 1).
- A minimum gfs at any current below 50 A; a maximum gfs.
- The SOA at a case temperature other than 25 C.
- AEC qualification.
