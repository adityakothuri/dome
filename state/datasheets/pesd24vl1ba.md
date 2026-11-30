# PESD24VL1BA,115 (Nexperia, LCSC C69324) : block B4, PROPOSED ESD diode for the two dock NTC lines (not yet in the netlist)

Source: `refs/datasheets/pesd24vl1ba.pdf`, Nexperia "PESD24VL1BA Low capacitance bidirectional ESD protection diode in SOD323", product data sheet, 11 April 2023, 11 pages (text: `refs/datasheets/txt/pesd24vl1ba.txt`). From the supplier link for C69324, 2026-11-30.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure. PROPOSED part (state/OPEN_PARTS.md), not yet approved by the owner.

Stock (JLC assembly lookup, 2026-11-30): `C69324 | PESD24VL1BA,115 | Nexperia | SOD-323 | Extended | stock 19770 | 1+ $0.0923` (AEC version PESD24VL1BA-QX, C7508751: 14,645, own sheet not read).

## 1. Package and ordering
SOD323 (SC-76), 2 leads, 1.3 mm pitch, body 1.7 x 1.25 x 0.95 mm (p.2). Marking AF (p.2). Outline is Fig. 8 (p.7, not rendered). **Reflow soldering footprint, Fig. 9 (p.8, confirmed on the rendered page p.8): two solder lands 0.6 x 0.6 mm on a 2.2 mm centre-to-centre pitch; solder paste 0.5 x 0.5 mm; occupied area 3.05 x 0.95 mm over the leads and 2.1 x 1.65 mm over the body.** (Wave footprint, Fig. 10: lands 1.5 x 1.2 mm on a 2.9 mm pitch; not used.) This is a smaller land than onsemi's SOD-323 footprint for the BAT54HT1G (0.63 x 0.83 mm pads, 2.22 mm pitch, `bat54ht1g.md`): one SOD-323 footprint can serve both only if it is checked against both drawings.

## 2. Pin table (p.2)
| Pin | Symbol | Description | Planned connection on Dome A (proposal) |
|---|---|---|---|
| 1 | K1 | cathode 1 | the NTC line at the connector (P1_NTC, P1_NTC_RTN, P2_NTC, P2_NTC_RTN: four parts) |
| 2 | K2 | cathode 2 | GND |
Bidirectional: either orientation is the same.

## 3. Limiting values (p.3)
| Parameter | Value |
|---|---|
| Rated peak pulse power, 8/20 us | 200 W |
| Rated peak pulse current, 8/20 us | 3 A |
| Junction temperature | 150 C |
| Ambient temperature | -55 to +150 C |
| Storage temperature | -65 to +150 C |
| ESD, IEC 61000-4-2 contact | 23 kV |
| ESD, HBM | 10 kV |

## 5. Characteristics (p.4, Tamb 25 C)
| Parameter | Min | Typ | Max |
|---|---|---|---|
| Reverse stand-off VRWM | | | 24 V |
| Breakdown VBR at 5 mA | 25.4 V | 27.8 V | 30.3 V |
| Reverse leakage IRM at 24 V | | 1 nA | 50 nA |
| Diode capacitance, 0 V, 1 MHz | | 11 pF | |
| Clamping voltage at IPP 1 A (8/20 us) | | | 40 V |
| Clamping voltage at IPP 3 A | | | 70 V |
| Differential resistance at 1 mA | | | 300 ohm |

## 6. Default state / 7. I2C / 8. Reference schematic
Not applicable to this part.

## 9. Layout
At the J402 / J432 pins, before R416 / R417 / R420, short return to ground.

## 11. CONCERNS for Dome A
1. **Stand-off 24 V against a 14.6 V lead (either sign): 61 %; it does not conduct** (VBR 25.4 V min). The 15 V version (PESD15VL1BA, C85378) would be at 97 % of its stand-off: not proposed.
2. **Leakage against the 30 to 300 mV signal.** 50 nA max at 24 V, 25 C (p.4). On the NTC node the source resistance is 47 k in parallel with the NTC: about 4 k at 70 C, about 25 k at -20 C [calc from the 0.28 V and 1.78 V node levels of `wing_ntc.md`]. 50 nA gives 0.2 mV to 1.3 mV at the node, 0.04 to 0.22 mV at the ADC pin after the 150 k / 33 k divider: under 0.1 % of the reading [calc]. **No leakage figure above 25 C is in the sheet**: if it rose a hundredfold when hot the hot-end error would be about 20 mV on 280 mV; the bench test of `wing_ntc.md` section 6 (fixed 4.99 k at 25 and 70 C) covers it and should be run with this part fitted. Real bias is under 2 V, not 24 V.
3. **Clamp 40 V at 1 A, 70 V at 3 A** (p.4): what stands behind it must take that for microseconds. R417 4.7 k then limits the current into D402 and the divider to 15 mA; the ADC pin sits behind 150 k with 100 nF (27 k x 100 nF = 2.7 ms), so it does not move in an ESD event [calc]. R416 / R417 are 0603 parts with a 75 V listing rating (`footprints.md` section 3).
4. Capacitance 11 pF: nothing against the 100 nF filter.
5. **Pack A's NTC line (J101, CHG_TS) is a different case**: the BQ25756 TS pin is limited to 6 V (`bq25756.md` p.6) and has nothing in series, so a 40 to 70 V clamp does not protect it. See `state/OPEN_PARTS.md` section 7.

## 12. NOT FOUND
Leakage above 25 C; leakage at low bias.
