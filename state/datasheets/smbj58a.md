# SMBJ58A-13-F (Diodes Incorporated, LCSC C135085) : block B7, OR-node TVS D703, unidirectional 600 W

Source: `refs/datasheets/smbj_diodes.pdf`, Diodes Incorporated "SMBJ5.0(C)A - SMBJ200A 600W Surface Mount Transient Voltage Suppressor", DS19002 Rev. 20-2, May 2017, 6 pages (text: `refs/datasheets/txt/smbj_diodes.txt`). Already in the repo.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure on the rendered page. The table header (units, min / max columns) was confirmed on a rendered image of p.3.

Stock (JLC assembly lookup, 2026-11-29): `C135085 | SMBJ58A-13-F | Diodes Incorporated | SMB | Extended | stock 31195 | 1+ $0.2789`

## 1. Package and ordering
- Case SMB, moulded plastic, UL 94V-0, MSL 1, matte tin, weight about 0.1 g (p.1).
- Ordering: SMBJXXX(C)A-13-F, commercial, 3000 per tape and reel (p.1). Suffix C = bidirectional (Note 8, p.3). SMBJ58A (no C) is unidirectional.
- Marking code for SMBJ58(C)A: "DG" in the BI- column, "NG" in the UNI- column (p.3). So the part for D703 is marked NG.
- Outline, mm (p.5, letters checked against the rendered drawing): A (body width, the side the band runs along) 3.30 to 3.94; B (body length) 4.06 to 4.57; C (lead width) 1.96 to 2.21; D (lead thickness) 0.15 to 0.31; E (overall length over leads) 5.00 to 5.59; G 0.05 to 0.20; H (lead foot length) 0.76 to 1.52; **J (height) 2.00 to 2.50**.
- Suggested pad layout, mm (p.6): C 4.30; G 1.80; X 2.50; X1 6.80; Y 2.30. From the drawing labels in the text: X1 is the overall span, G the gap between pads, C the pad centre spacing, X and Y the pad size (page not rendered; consistent with X1 = G + 2 x X = 6.80 [calc]).

## 2. Pin table
| Pin | Name | Datasheet function | Planned connection on Dome A |
|---|---|---|---|
| Cathode (band end) | K | "Cathode Band for Uni-Directional Device" (p.1); "The bar in the upper drawing is polarity indicator for Cathode Band. It is for Uni-directional devices only" (Note 11, p.5) | AON OR node (LM5163 input side, after R701) |
| Anode | A | | GND |

The datasheet does not number the terminals. The footprint pad that carries the band must be the cathode pad.

## 3. Absolute maximum ratings (p.2, TA = 25 C)
| Parameter | Value |
|---|---|
| Peak pulse power, non-repetitive, derated above 25 C (Note 5) | 600 W |
| Peak power derating above 25 C | 4.8 W/C |
| Peak forward surge current, 8.3 ms half sine (Notes 5, 6, 7: unidirectional only) | 100 A |
| Steady-state power at lead temperature 75 C | 5.0 W |
| Instantaneous forward voltage at 35 A, VBR < 100 V (unidirectional only) | 3.5 V |
| Operating temperature range TJ | -55 to +150 C |
| Storage temperature | -55 to +175 C |

Note 5 (p.2): "Valid provided that terminals are kept at ambient temperature."

## 4. Recommended operating conditions
None beyond the stand-off voltage.

## 5. Key electrical values we design with (p.3, TA = 25 C)
| Parameter | SMBJ58A |
|---|---|
| Reverse stand-off voltage VRWM | **58.0 V** |
| Breakdown voltage VBR at IT (Note 9: IT pulse 10 to 15 ms) | **64.40 V min, 74.60 V max** |
| Test current IT | 1.0 mA |
| Max reverse leakage IR at VRWM | **5.0 uA** |
| Max clamping voltage VC at Ipp | **93.6 V** |
| Max peak pulse current Ipp | **6.4 A** |

Note: this maker's VBR maximum (74.60 V) is wider than the 71.2 V of the 5 %-tolerance 58 V parts from other makers read in tvs_pv_5.0smdj58a.md. A different maker's SMBJ58A is not a drop-in for the clamp calculation.

Pulse waveform (Fig. 4, p.4): 10 x 1000 us "as defined by R.E.A.", tr = 10 us, half value at 1 ms.

Figures (p.4, p.5) [curve]:
- **Fig. 1, pulse derating:** flat at 100 % to 25 C ambient, then a straight line to 0 % at 150 C. About 84 % at 45 C, 72 % at 60 C, 52 % at 85 C [calc on the line; matches 4.8 W/C on 600 W].
- Fig. 2, capacitance at zero bias, 1 MHz: unidirectional, near 58 V stand-off, roughly 200 to 300 pF.
- Fig. 3, pulse power against pulse width (TJ = 25 C): about 40 kW at 0.1 us, about 0.6 kW at 1000 us, about 0.2 kW at 10,000 us.
- Fig. 6, steady-state power: 5.0 W flat to 75 C lead temperature, straight line to 0 at 150 C.

Derived [calc]: dynamic resistance (VC - VBR) / Ipp = (93.6 - 74.6) / 6.4 = 3.0 ohm for a maximum-VBR part; (93.6 - 64.4) / 6.4 = 4.6 ohm for a minimum-VBR part. Two-point line, not a datasheet curve.

## 6 / 7. Default state, I2C
Not applicable.

## 8. Reference schematic
None.

## 9. Layout
None beyond the pad layout (p.6).

## 10. Thermal
Standing: leakage only. 5 uA x 51.7 V = about 0.26 mW [calc] with the PV string up; this current comes through D702 and R701 from the PV side, and through D701 from the battery (at 14.6 V the leakage is not specified, see concern 3).

## 11. CONCERNS for Dome A
1. **The clamp margin at the OR node rests on an assumed temperature coefficient.** VBR max is 74.60 V at 25 C (p.3). The datasheet gives **no temperature coefficient of VBR** and no VC at any current other than 6.4 A. calcs/always_on.md gets 77.9 V at 60 C and 79.8 V at 85 C against the 80 V limit by assuming 0.1 %/C; that assumption cannot be confirmed from this document. NOT FOUND.
2. **VBR spread is wide: 64.40 to 74.60 V (p.3).** The calc uses these numbers (always_on.md line 20), so it is consistent with the datasheet. A substitute maker's SMBJ58A may have a different maximum.
3. **Leakage is 5.0 uA max at 58 V, 25 C only (p.3).** The OR node sits at battery voltage (9.2 to 14.6 V) at night; leakage at that voltage is not given, nor at 60 to 85 C. Against the whole-board budget of under 1 mA, 5 uA is 0.5 %; at 85 C it will be higher by an unknown factor. NOT FOUND.
4. **Polarity matters: unidirectional, band = cathode = OR node.** Fitted backwards (anode to the OR node) it is a forward-biased diode from the OR node to ground: it would short the always-on supply through R701 / D701 as soon as power is applied. The terminals are not numbered in the datasheet, so the footprint must be checked against the band.
5. Pulse rating: 600 W, 6.4 A at 10/1000 us (p.3), falling to about 72 % at 60 C and 52 % at 85 C (p.4) [curve]. The calc's surge current into this part is 0.24 A through R701 (always_on.md line 45), far under the rating at any temperature.
6. Note 5 (p.2): the pulse ratings are valid "provided that terminals are kept at ambient temperature". No copper area is specified for the 600 W rating.
7. Stand-off 58 V against the steady 51.7 V at the node (always_on.md line 239): 89 %.
8. Temperature range TJ -55 to +150 C (p.2): covers -40 to +85 C.
9. Height 2.50 mm max (p.5). Stock 31195 on 2026-11-29.

## 12. NOT FOUND
- Temperature coefficient of VBR; VC at currents below Ipp; 8/20 us rating.
- Leakage at voltages below VRWM and at elevated temperature.
- Terminal numbering.
- Copper area for the pulse rating; thermal resistance.
- AEC qualification (ordering table says "Commercial", p.1).
