# PESD5V0S1BL (Nexperia, LCSC C84374 as "PESD5V0S1BL,315") : block B17, single-line ESD diodes D1701, D1702, D1703 at the UI connector

Source: `refs/datasheets/pesd5v0s1bl.pdf`, Nexperia "PESD5V0S1BL Bidirectional ESD protection diode", product data sheet, 29 April 2024, 11 pages (text: `refs/datasheets/txt/pesd5v0s1bl.txt`). Downloaded 2026-11-29 from the LCSC datasheet link for C84374 (assets.nexperia.com answered "Access Denied").
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic. The tables extract cleanly as text; no page was rendered.

Stock (JLC assembly lookup, 2026-11-29): `C84374 | PESD5V0S1BL,315 | Nexperia | DFN1006-2 | Extended | stock 69621 | 1+ $0.0333`. Same-named parts from other makers (UMW, TECH PUBLIC, FUXINSEMI, DOWO, BORN) are in the same lookup and are not covered by this datasheet.

## 1. Package and ordering
- **Package DFN1006-2, version SOD882: "plastic, leadless ultra small package; 2 terminals; 0.65 mm pitch; 1 mm x 0.6 mm x 0.48 mm body"** (p.2). This is a leadless part the size of an 0402 chip, not SOD-323 or SOD-523.
- Type number PESD5V0S1BL; marking code "F1" (p.2). The ",315" in the LCSC order code is not explained in this datasheet: NOT FOUND.
- Outline, mm (Fig. 9, p.7): **A (height, including plating) 0.46 to 0.50**; A1 0.03 max; b 0.47 to 0.55; D 0.55 to 0.62; E 0.95 to 1.02; e1 0.65 nominal; L 0.22 to 0.30.
- Reflow footprint (Fig. 10, p.8), dimensions printed in mm: 1.3, 0.7, 0.9; 0.3 / 0.4 / 0.5 (2x each); 0.6 / 0.7 / 0.8 (2x each); R0.05 (8x). The three-value groups are the solder paste / solder land / solder resist sizes of the two pads; which value is which layer is on the drawing. Take the footprint from the figure.

## 2. Pin table (Table 2, p.2)
| Pin | Symbol | Description (p.2) | Planned connection on Dome A |
|---|---|---|---|
| 1 | K1 | cathode (diode 1) | Protected line: UI_BTN (D1701), UI_LED_K (D1702), UI_LED_A (D1703) |
| 2 | K2 | cathode (diode 2) | GND |

Two diodes back to back (graphic symbol, p.2): **bidirectional, no polarity**. Either pin may be the line; the intent's "2 = GND" is a free choice. Outline note 2 (p.7): "The marking bar indicates the cathode (if applicable)": not applicable to a bidirectional part.

## 3. Limiting values (Table 5, p.3)
| Parameter | Conditions | Min | Max |
|---|---|---|---|
| Rated peak pulse power PPPM | 8/20 us, pin 1 to pin 2 | | 130 W |
| Rated peak pulse current IPPM | 8/20 us | | 12 A |
| Junction temperature | | | 150 C |
| Ambient temperature | | -65 C | 150 C |
| Storage temperature | | -65 C | 150 C |
| ESD, IEC 61000-4-2 contact discharge | ten pulses | | 30 kV |
| ESD, MIL-STD-883 human body model | | | 10 kV |

## 4. Recommended operating conditions
Reverse stand-off voltage 5 V (see section 5).

## 5. Key electrical values we design with (Table 6, p.4, Tamb = 25 C)
| Parameter | Conditions | Min | Typ | Max |
|---|---|---|---|---|
| **Reverse stand-off voltage VRWM** | | | | **5 V** |
| Breakdown voltage VBR | IR = 1 mA | 5.5 V | | 9.5 V |
| Reverse leakage IRM | VRWM = 5 V | | 5 nA | **100 nA** |
| **Diode capacitance Cd** | 1 MHz, VR = 0 V | | 35 pF | **45 pF** |
| **Clamping voltage VCL** | IPP = 1 A, 8/20 us | | | **10 V** |
| Clamping voltage VCL | IPPM = 12 A, 8/20 us | | | **14 V** |
| Differential resistance | IR = 1 mA | | | 50 ohm |

Figures (p.4, p.5): peak pulse power against pulse duration; relative peak pulse power against junction temperature; capacitance against reverse voltage (about 26 to 38 pF scale); leakage relative to its 85 C value against junction temperature. Not read from the images.

## 6. Default state at power-up
Passive; high impedance below 5 V in either polarity.

## 7. I2C
Not applicable.

## 8. Reference schematic
Fig. 8 (p.6): application diagram, device from the protected line to ground.

## 9. Layout (p.6, numbered as in the datasheet; only the items extracted are listed)
1. Place the device as close to the input terminal or connector as possible.
5. Minimise all PCB conductive loops including power and ground loops.
6. Minimise the length of the transient return path to ground.
7. Avoid using shared transient return paths to a common ground point.
8. Use ground planes whenever possible; for multilayer PCBs use ground vias.
(Items 2 to 4 exist in the datasheet but were not extracted here.)

## 10. Thermal
Not given.

## 11. CONCERNS for Dome A
1. **Package is DFN1006-2 / SOD882: 1.0 x 0.6 x 0.48 mm, leadless, 0.65 mm pad pitch (p.2).** The footprint must be the SOD882 one (Fig. 10, p.8). If a leaded SOD-323 / SOD-523 footprint was assumed, it is wrong. JLC assembles this size, but it cannot be hand-reworked easily.
2. **Clamp level: 10 V at 1 A and 14 V at 12 A (8/20 us), breakdown 5.5 to 9.5 V (p.4).** On a 3.3 V line the diode does not conduct until at least 5.5 V, and the protected MCU pin can see up to 9.5 V before 1 mA flows. The 1 k series resistor on UI_BTN (R1704) limits the current into the MCU pin's own clamp; UI_LED_K goes to a 2N7002 drain (60 V rated, 2n7002.md) and is not at risk; UI_LED_A is the always-on rail itself, where a 10 to 14 V clamp is far above what the 3.3 V rail parts tolerate, so that line relies on the rail's bulk capacitance, not on this diode's clamp level.
3. Working voltage 5 V max (p.4) against 3.3 to 3.47 V on these lines: 69 % at most [calc]. Passes the 80 % rule.
4. Capacitance 45 pF max (p.4): no issue for a button input or a PWM-dimmed LED line.
5. Leakage 100 nA max at 5 V, 25 C (p.4). D1703 sits on the always-on rail and D1701 on the button pull-up, so up to about 0.2 uA at 25 C from the always-on budget [calc: 2 x 100 nA]; at 85 C the figure (p.5) was not read, so the hot value is NOT FOUND here.
6. Bidirectional: no orientation to get wrong (p.2).
7. Temperature range: ambient -65 to +150 C (p.3). Covers -40 to +85 C.
8. Height 0.50 mm max (p.7).
9. Stock 69621 on 2026-11-29. Clone parts with the same name exist in the JLC catalogue: the BOM must carry C84374.
10. The LCSC order-code suffix ",315" is not defined in the datasheet. NOT FOUND.

## 12. NOT FOUND
- Leakage at 85 C as a number (figure not read).
- Clamp voltage under IEC 61000-4-2 as a table value (only waveforms, p.5 / p.6).
- Thermal resistance.
- Meaning of the ",315" suffix; reel quantity.
- Layout guideline items 2 to 4 (present in the PDF, not extracted).
