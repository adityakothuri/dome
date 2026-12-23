# BAT54HT1G (onsemi, LCSC C21107) : block B12, ADC pad clamps D1202 (SL_IMON) and D1203 (SL_VOUT_SENSE) to +3V3_AON

Source: `refs/datasheets/bat54ht1g.pdf`, ON Semiconductor "BAT54HT1 Schottky Barrier Diodes", BAT54HT1/D Rev. 3, October 2005, 4 pages (text: `refs/datasheets/txt/bat54ht1g.txt`). From the supplier link for C21107, 2026-11-30.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure. PROPOSED part (state/OPEN_PARTS.md), not yet approved by the owner.
Page 3 (Figures 2 and 3) was read on a rendered image on 2026-11-30; page 4 (outline, soldering footprint) on a rendered image in the second pass the same day.

Stock (JLC assembly lookup, 2026-11-30): `C21107 | BAT54HT1G | onsemi | SOD-323 | Extended | stock 141230 | 1+ $0.0324`

## 1. Package and ordering
- SOD-323, case 477-02 issue G (p.4): A 0.80 / 0.90 / 1.00 mm; D 1.60 / 1.70 / 1.80; E 1.15 / 1.25 / 1.35; HE 2.30 / 2.50 / 2.70; b 0.25 / 0.32 / 0.4. Height 1.00 mm max.
- Soldering footprint (p.4, confirmed on the rendered page p.4): two pads, each **0.63 mm along the part x 0.83 mm across it**, **1.60 mm between their inner edges**, **2.85 mm over the outer edges** (centre to centre 2.22 mm [calc]). Outline table and STYLE 1 (pin 1 cathode, pin 2 anode; the band is at pin 1) confirmed on the same page; lead length L 0.08 mm min, lead thickness C 0.089 to 0.177 mm.
- BAT54HT1G = Pb-free, 3000 per reel; marking JV (p.1).

## 2. Pin table (p.1 symbol, p.4 "STYLE 1")
| Pin | Name | Planned connection on Dome A |
|---|---|---|
| 1 | Cathode | +3V3_AON |
| 2 | Anode | D1202: SL_IMON (ADC side of R1206); D1203: SL_VOUT_SENSE |

## 3. Absolute maximum ratings (p.1, p.2)
| Parameter | Value |
|---|---|
| Reverse voltage | 30 V |
| Forward current, DC | 200 mA max (p.2) |
| Repetitive peak forward current | 300 mA |
| Non-repetitive peak forward current, t < 1 s | 600 mA |
| Total dissipation, FR-5 board, 25 C | 200 mW, derate 1.57 mW/C; RthJA 635 C/W |
| Junction and storage temperature | -55 to +150 C |

## 4. Recommended operating conditions
None given.

## 5. Key electrical values we design with (p.2, TA 25 C)
| Parameter | Typ | Max |
|---|---|---|
| VF at 0.1 mA | 0.22 V | 0.24 V |
| VF at 1 mA | 0.29 V | 0.32 V |
| VF at 10 mA | 0.35 V | 0.40 V |
| VF at 30 mA | 0.41 V | 0.5 V |
| VF at 100 mA | 0.52 V | 0.8 V |
| Reverse leakage at VR 25 V | 0.5 uA | 2.0 uA |
| Reverse breakdown at 10 uA | 30 V min | |
| Total capacitance, VR 1 V | 7.6 pF | 10 pF |
| trr | | 5 ns |

Figure 2 (p.3) [curve, typical]: at 3 mA about 0.31 V at 25 C, about 0.39 V at -40 C, about 0.41 V at -55 C. Figure 3 (p.3) [curve, typical]: leakage at 3.3 V about 2 nA at 25 C, about 0.25 uA at 85 C, about 25 uA at 125 C.

## 6. Default state / 7. I2C / 8. Reference schematic
Not applicable to this part.

## 9. Layout
Nothing in the sheet. Place each clamp at the ADC pin side of its series resistor.

## 10. Thermal
635 C/W (p.1). At the 2.7 mA fault current the loss is about 1 mW [calc].

## 11. CONCERNS for Dome A
1. **Clamp level under the pad limit, with little to spare when cold.** The pad allows IOVDD + 0.5 V (`gpio_map.md` rule 2). D1202: IMON at its 6 V clamp through R1206 1 k gives about 2.4 mA [calc]; D1203: 30 V through R1226 10 k with R1227 open gives 2.7 mA [calc]. VF there: under 0.40 V max at 25 C (the 10 mA row, p.2), about 0.39 V typ at -40 C [curve]. No maximum is given cold: the margin to 0.5 V at -40 C is about 0.1 V typical.
2. **Leakage error is small.** 0.25 uA typ at 85 C [curve] into the 5.3 k IMON source = 1.3 mV; into 909 ohm (10 k in parallel with 1 k) = 0.2 mV [calc]. The only guaranteed figure is 2 uA at 25 V and 25 C (p.2); no maximum at temperature.
3. Reverse voltage in use is at most 3.47 V against 30 V = 12 %. Pass.
4. The leakage is a permanent load on +3V3_AON only through the divider resistance to ground: under 1 uA at 85 C typ, nanoamps at 25 C [curve].
5. Sheet is from 2005; not AEC (the NSV prefix part, C179609, is the automotive one: not read).

## 12. NOT FOUND
Maximum VF below 25 C; maximum leakage above 25 C or below 25 V.
