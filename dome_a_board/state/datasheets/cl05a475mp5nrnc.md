# CL05A475MP5NRNC (Samsung Electro-Mechanics, LCSC C23733) : block B8, 4.7 uF 10 V X5R 0402 proposed for C801, C803 (and C802, C806)

Source: `refs/datasheets/cl05a475mp5nrn_samsung_weblib.html`, Samsung component-library web datasheet for CL05A475MP5NRN (https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05A475MP5NRN), fetched 2026-12-01, "Version 5.0". A web page, not a PDF: the curves are data arrays in the page (`var datasheetData`), extracted to `refs/datasheets/txt/cl05a475mp5nrn_samsung_weblib.txt`. Cited as (W, graph name). The page serves under the code without the trailing packaging letter "C" (same as `cl31b106kbhnnne.md`).
Nothing here is from memory. [calc] marks my arithmetic; curve values are linear interpolation between the page's own points. **All curve figures are typical, 25 C, not guaranteed.**
The PDF LCSC attaches to C23733 was not obtained (the link returns a viewer page, not the file).

Stock (JLC assembly lookup, 2026-12-01): `C23733 | CL05A475MP5NRNC | Samsung Electro-Mechanics | 0402 | Basic | stock 4,589,610 | 1+ $0.0095`; LCSC retail 3,376,900. Listing text: "10V 4.7uF X5R +/-20% 0402".

## 1. Package and ordering
0402 (1005 metric), 4.7 uF, 10 V, X5R, +/-20 % (supplier listing; the part code decodes the same way in `cl31b106kbhnnne.md`'s catalogue, not re-read here).

## 5. Key electrical values
**Capacitance against DC bias (W, DCBias; 25 C, 1 kHz, 1.0 V signal per the data's labels), typical:**
| DC bias | Change | Left of 4.7 uF nominal [calc] | With the -20 % tolerance as well [calc] |
|---|---|---|---|
| 1.10 V (DVDD) | -17.3 % | 3.89 uF | 3.11 uF |
| 1.16 V | -18.9 % | 3.81 uF | 3.05 uF |
| 3.135 V | -60.8 % | 1.84 uF | 1.47 uF |
| 3.30 V | -63.2 % | 1.73 uF | 1.38 uF |
| 3.47 V | -65.3 % | 1.63 uF | 1.30 uF |
| 5.0 V | -77.5 % | 1.06 uF | 0.85 uF |

**Capacitance against AC level (W, ACVolt; 0 V DC, 25 C, 1 kHz per the data's labels `vdc 0.0`, `degC 25.0`, `dsDcFre 1000`), typical:** -30.0 % at 0.01 V (the lowest level given), minimum -30.8 % at 0.0111 V, +0.08 % at 2 V (the curve's stated maximum). Source: `refs/datasheets/cl05a475mp5nrn_samsung_weblib.html` line 3047 (`"graphType" : "ACVolt"`); the text extract kept only this curve's header (txt lines 232, 233). Added 2 Dec 2026 (critic 2026-12-02 M5). The DC-bias table above is at a 1.0 V signal; in circuit the signal is millivolts. Rough combined figure at 3.30 V: 1.73 uF x 0.70 = 1.2 uF typical, about 1.0 uF with the -20 % tolerance; at 1.10 V: 3.89 x 0.70 = 2.7 uF typical [calc; multiplying the two curves is an approximation, the page gives no curve with both applied].

**Capacitance against temperature, no bias (W, TCC):** -0.8 % at -40 C, 0 at 25 C, -6.0 % at 60 C, -11.8 % at 85 C.
**With bias (W, BiasTCC; the bias voltage of this curve is not labelled in the data):** flat within 1 % from -55 to +85 C around -75 %.
**Impedance (W, |Z|_R; no bias, 25 C; frequency axis consistent with MHz):** |Z| minimum 6.3 mohm near x = 4.5; R about 4.9 mohm at 1, 5.1 mohm at 3, 13 mohm at 10.

## 11. CONCERNS for Dome A
1. **On 3.3 V this "4.7 uF" part is about 1.7 uF (typical), 1.3 to 1.4 uF with the tolerance.** The RP2350 datasheet asks "CIN should be at least 4.7 uF" with at most 50 mohm (DS p.413) and "A 4.7 uF capacitor ... close to the chip's VREG_VIN pin" (DS p.402). Neither document says whether 4.7 uF is nominal or effective. The reference boards use a 4.7 uF 0402 6.3 V X5R in the same place (HW p.8, p.21, p.23), for which no bias curve is on file (the guide names no manufacturer part). [inference, not sourced] A 6.3 V part in the same case is unlikely to lose less than this 10 V part, so the maker's own boards probably run with about this much. Following the reference is defensible; it is not 4.7 uF of real capacitance, and the owner should know that before accepting it.
2. Voltage rule: 3.47 V on a 10 V part = 34.7 % [calc], inside the 50 % ceramic rule (ground truth 16.1).
3. ESR about 5 mohm at 1 to 3 MHz (typical, W): inside the 50 mohm (CIN) and 250 mohm (COUT) limits (DS p.413). ESL not given: the COUT limit of 6 nH (DS p.413) is not shown by this page.
4. X5R ends at 85 C, the board's upper limit: no margin (same as `rp2350_minimal_design.md` concern 9).
5. On DVDD (C802, C806) the same part keeps about 3.9 uF at 1.1 V typical; COUT "must be 4.7 uF +/-20 %" (DS p.413): 3.76 uF is the bottom of that band, 3.11 uF with tolerance and bias together. Same remark as concern 1.

## 12. NOT FOUND
Guaranteed capacitance under bias; ESL; ripple-current rating; the bias voltage of the BiasTCC curve; the DC-bias curve of the 6.3 V 0402 part the reference design names (no manufacturer part is given in the guide).
