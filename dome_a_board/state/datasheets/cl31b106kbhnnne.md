# CL31B106KBHNNNE (Samsung Electro-Mechanics, LCSC C89632) : block B10, buck input capacitors C1007, C1008, C1009 (10 uF 50 V X7R 1206)

Sources:
- `refs/datasheets/cl31b106kbhnnn_samsung_weblib.html`: Samsung component-library web datasheet for CL31B106KBHNNN (https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL31B106KBHNNN), fetched 2026-11-29, page stamp "Created 2026/11/30 01:51:26 KST", "Version 5.0". It is a web page, not a PDF: the characteristic curves are data arrays embedded in the page (`var datasheetData`). Extracted to `refs/datasheets/txt/cl31b106kbhnnn_samsung_weblib.txt` (one "page"). Cited as (W, table) for the property table and (W, <graph name>) for a curve.
- `refs/datasheets/cl31b106kbhnnne.pdf`: the file LCSC attaches to C89632. It is a 29-page excerpt of Samsung's general "Standard & High Capacitors" MLCC catalogue (printed page numbers 06 onwards), not a part datasheet (text: `refs/datasheets/txt/cl31b106kbhnnne.txt`). Cited as (C p.N) with N = the `=== PAGE N ===` number.
The web page did not serve under the full order code with the trailing "E"; it serves under CL31B106KBHNNN. The catalogue writes the code as CL31B106KBHNNN followed by a box for the packaging code (C p.27), so the final "E" is the packaging code.
Nothing here is from memory. [calc] marks my arithmetic. Curve values are linear interpolations between the page's own data points.
The web page states: "The data sheets include the typical data for design reference only." **All curve figures below are typical, not guaranteed.**

Stock (JLC assembly lookup, 2026-11-29): `C89632 | CL31B106KBHNNNE | Samsung Electro-Mechanics | 1206 | Extended | stock 455391 | 1+ $0.213`

## 1. Package and ordering
| Property | Value | Source |
|---|---|---|
| Nominal capacitance | 10.0 uF | (W, table) |
| Tolerance | +/-10 % | (W, table) |
| Rated voltage | **50.0 Vdc** | (W, table); 50 Vdc row (C p.27) |
| Temperature characteristic | X7R | (W, table) |
| Size | 1206 inch / 3216 mm | (W, table) |
| Length | 3.20 +/- 0.20 mm | (W, table); (C p.1, thickness code H row) |
| Width | 1.60 +/- 0.20 mm | (W, table); (C p.1) |
| **Thickness** | **1.60 +/- 0.20 mm, so 1.80 mm maximum** | (W, table); "1.80 mm" thickness-max column (C p.27) |
| Termination band BW | 0.50 +/- 0.30 mm | (C p.1) |
| Catalogue remark | "Ref." against this part (C p.27); the meaning of "Ref." is not explained in the excerpt | |

Structure: ceramic body, Ni or Cu electrode, Cu termination, Ni then Sn plating (C p.1).

## 2. Pin table
| Pin | Function | Planned connection on Dome A |
|---|---|---|
| 1 | Terminal (non-polarised) | VBAT-side input of the TPS56837 (pins 8 / 9 side per pi_rail.md) |
| 2 | Terminal (non-polarised) | PGND |

## 3. Absolute maximum ratings
Rated voltage 50 Vdc (W, table). Nothing else is given as a maximum rating in either source.

## 4. Recommended operating conditions
**Operating temperature range: not stated as a number in either source.** The web page labels the part X7R and its temperature curve is drawn from -55 C to +125 C (W, TCC); the catalogue excerpt has no temperature-range table. The X7R code definition itself is NOT FOUND in the files read.

## 5. Key electrical values we design with

**Capacitance against DC bias (W, DCBias; 25 C, 1 kHz, 1.0 V signal per the data's own labels), typical:**
| DC bias (V) | Change | Capacitance left of a nominal 10 uF [calc] |
|---|---|---|
| 0 | 0 % | 10.0 uF |
| 5 | -15.0 % | 8.5 uF |
| 9.2 | -42.1 % | 5.8 uF |
| 10.5 | -47.6 % | 5.2 uF |
| 12.0 | -53.5 % | 4.6 uF |
| 12.8 | **-56.5 %** | **4.4 uF** |
| 13.5 | -58.9 % | 4.1 uF |
| 14.2 | -61.2 % | 3.9 uF |
| 14.6 | **-62.4 %** | **3.8 uF** |
| 15.0 | -63.6 % | 3.6 uF |
| 20 | -73.6 % | 2.6 uF |
| 25 | -80.0 % | 2.0 uF |
| 40 | -88.7 % | 1.1 uF |
| 50 | -91.4 % | 0.86 uF |

**Capacitance against temperature, no bias (W, TCC; 1 kHz, 0.5 V signal), typical:** -13.6 % at -55 C; **-10.8 % at -40 C**; -4.8 % at -10 C; 0 at 25 C; +0.9 % at 45 C; +1.1 % at 60 C; +0.8 % at 85 C; +0.3 % at 125 C.

**Capacitance against temperature with 25 V DC bias (W, TCC "BiasTCC"), typical, relative to the unbiased 25 C value:** -82.0 % at -40 C; -80.4 % at 25 C; -78.7 % at 85 C. So under bias the temperature effect is small and the bias effect dominates. No such curve is given at 12 to 15 V bias.

**AC voltage dependence (W, ACVolt; 1 kHz):** relative to the 1.0 V measurement level, about -19 % at 0.1 V rms and -18 % at 0.01 V rms. A small ripple voltage therefore sees less capacitance than the nominal measurement.

**Impedance and ESR (W, |Z|_R; no bias, 25 C; frequency axis unit not labelled in the data, values consistent with MHz):** |Z| about 0.185 at x = 0.1, 0.034 at 0.5, 0.012 at 1, 0.0083 at 2, 0.035 at 10; R about 5.5 mohm at 0.1, 3.0 mohm at 0.5, 3.3 mohm at 1, 5.9 mohm at 2. The minimum of |Z| is near x = 2.

**Ripple current against temperature rise (W, RippleCurr; three curves labelled rippleFreq 80, 400, 800, unit not given in the data):**
| Ripple current (A rms) | Rise at "80" | Rise at "400" | Rise at "800" |
|---|---|---|---|
| 1.93 (lowest point of the data) | 4.9 C | | |
| 2.5 | 9.1 C | 5.0 C | |
| 3.0 | 13.4 C | 7.4 C | 6.6 C |
| 4.0 | | 13.7 C | 12.5 C |
| 4.9 | | | 19.1 C |

The data stops at a 20 C rise. No ripple-current "rating" is stated as a limit.

## 6 / 7. Default state, I2C
Not applicable.

## 8. Reference schematic
None.

## 9. Layout
No land pattern in the files read (the catalogue's land-pattern pages are not in the LCSC excerpt). NOT FOUND.

## 10. Thermal
In the input position each capacitor carries about 0.83 A rms (2.5 A shared by three, pi_rail.md line 87). That is below the lowest point of the ripple data (1.93 A for a 4.9 C rise), so the self-heating is under 5 C typical (W, RippleCurr). If the sharing is unequal and one part takes the whole 2.5 A, the rise is 5 to 9 C.

## 11. CONCERNS for Dome A
1. **The capacitance at battery voltage is about 40 % of nominal.** Typical -56.5 % at 12.8 V and -62.4 % at 14.6 V (W, DCBias). Three parts give about 13 uF at 12.8 V and about 11.3 uF at 14.6 V typical [calc], not 30 uF. With the -10 % tolerance it is about 10.2 uF at 14.6 V [calc: 3 x 10 x 0.9 x 0.376]; at -40 C the unbiased curve loses a further 10.8 % (W, TCC), and the small-signal level effect is on top (W, ACVolt).
2. **Against the TPS56837 requirement ("ceramic over 10 uF plus 0.1 uF", tps56837.md line 204):** three parts at 14.6 V with tolerance are right at 10 uF effective, with no margin, if TI's figure is read as effective capacitance. The input-ripple table in pi_rail.md (Equation 12) must be re-run with about 10 to 13 uF instead of 30 uF: the ripple is roughly 2.5 to 3 times the value calculated with nominal capacitance [calc].
3. This closes the open note in B10_pi.yaml ("DC-bias derating at 14.6 V and ripple-current rating NOT FOUND"), with typical data only. Samsung gives no guaranteed minimum under bias.
4. Ripple current: 0.83 A rms per part is below the data range; under 5 C rise typical (W, RippleCurr). The frequency unit of the three curves is not given, so which curve applies at 500 kHz is not certain; all three give under 5 C at this current.
5. Voltage: 50 V rated against 14.6 V maximum, 29 %. The 80 % rule is met by a wide margin; the voltage rating is not the constraint, the bias loss is.
6. **Operating temperature range is not stated as a number in either source file.** The curve data runs -55 to +125 C under the X7R label. A document that states the range in words has not been read.
7. Height 1.80 mm maximum (W, table; C p.27).
8. The LCSC "datasheet" for this order code is a catalogue excerpt with no characteristic data; the part-level data exists only on Samsung's web library, which may change ("subject to change... without notice", W footer). A copy of the page is saved in refs/.
9. Stock 455391 on 2026-11-29.
10. A 25 V X7R 1210 part (the GRM32ER71E226KE15L already used on the output, bulk_caps.md) may hold more capacitance at 14.6 V than this 50 V 1206 part; that comparison has not been made here.

## 12. NOT FOUND
- Operating temperature range in words / the X7R definition.
- Guaranteed (minimum) capacitance under DC bias.
- Insulation resistance, dissipation factor, withstanding voltage, ageing rate (the reliability pages are not in the excerpt).
- Land pattern.
- The unit of the ripple-frequency labels (80 / 400 / 800) and of the impedance frequency axis.
- Meaning of the "Ref." remark (C p.27).
- A DC-bias curve at temperatures other than 25 C, and a temperature curve at 12 to 15 V bias.
