# SMDJ15CA (Littelfuse) : block B4, bidirectional TVS on each pack port node

Source: `refs/datasheets/smdj_littelfuse.pdf`, Littelfuse SMDJ series, revised 11/20/15 (text: `refs/datasheets/txt/smdj_littelfuse.txt`). Already in the repo for the battery-bus TVS study (`tvs_bat_smdj16a.md`).
Comparison source: `refs/datasheets/5.0smdj_brightking.pdf` (Brightking 5.0SMDJ series).
Every fact carries its page as (p.N). Nothing here is from memory. **[calc]** marks my arithmetic.

Job: clamp the port node in both polarities when the port FETs open on a fault (harness inductance), and take ESD and surge arriving on the exposed dock contacts. It must NOT conduct with a pack plugged in reversed (-14.6 V). Analysis: `state/calcs/port_switch.md` section 5.

## 1. Package and ordering
- DO-214AB (SMC J-bend), two terminals (p.5). Bidirectional type has the "CA" suffix and no cathode band (p.2, p.5).
- SMDJ15CA marking DEM (p.2). Reel: 3000 on 13 inch, "-T7" 500 on 7 inch (p.6).
- JLCPCB assembly stock, live lookup 2026-11-29: **SMDJ15CA Littelfuse C224065, 2,328.** Same part number from other makers (hongjiacheng C42371725 23,449, Leiditech C2836935 5,945, and others): their datasheets were not read and are not assumed equal. Brightking 5.0SMDJ15CA/TR13 C522670, 2,665.

## 2. Pin table
| Pin | Planned connection on Dome A |
|---|---|
| 1 | Port positive node, at the port connector, before the voltage divider |
| 2 | Power ground, shortest possible return to the connector's ground pins |

Bidirectional: orientation does not matter.

## 3. Absolute maximum ratings (p.1)
| Parameter | Value |
|---|---|
| Peak pulse power, 10/1000 us | 3000 W |
| Power on infinite heat sink at TL = 50 C | 6.5 W |
| Peak forward surge 8.3 ms (unidirectional only, note 3) | 300 A |
| Operating junction | -65 to 150 C |
| Thermal resistance junction to lead / ambient (typical) | 15 / 75 C/W |

IEC 61000-4-2 ESD 30 kV air, 30 kV contact (p.1). "Typical failure mode is short from over-specified voltage or current" (p.1). Response "typically less than 1.0 ps from 0 V to BV min" (p.1).

## 4. Recommended operating conditions
None beyond the stand-off voltage.

## 5. Key electrical values we design with (p.2, row and columns checked on the rendered page)
| Parameter | SMDJ15CA | SMDJ14CA | SMDJ16CA |
|---|---|---|---|
| Reverse stand-off VR | **15.0 V** | 14.0 V | 16.0 V |
| Breakdown VBR at 1 mA, min / max | **16.70 / 18.50 V** | 15.60 / 17.20 V | 17.80 / 19.70 V |
| Max clamping voltage VC at IPP | **24.4 V** | 23.2 V | 26.0 V |
| Peak pulse current IPP (10/1000 us) | **123.0 A** | 129.3 A | 115.4 A |
| Max reverse leakage at VR | **2 uA** | 2 uA | 2 uA |

"For bidirectional type having VR of 10 volts and less, the IR limit is double" (p.2): does not apply at 15 V. "Typical IR less than 2 uA when VBR min > 12 V" (p.1). VBR rises with temperature, coefficient typically 0.1 %/C (p.1).

Alternative, Brightking **5.0SMDJ15CA** (5 kW), from its table (p.2 of that sheet): VRWM 15.0 V, VBR 16.70 to 18.50 V at 1 mA, VC 24.4 V at IPP 205 A, **IR 100 uA**, and "For bidirectional type having VRWM of 18V and less, the IR limit is double" (p.3 of that sheet): 200 uA.

## 6. Default state / 7. I2C
Not applicable.

## 8. Design numbers for Dome A **[calc]**
- Normal pack, 14.6 V: 0.4 V under the stand-off; leakage limit 2 uA.
- Reversed pack, -14.6 V: same, no conduction (VBR min 16.7 V).
- Cold: VBR min at -10 C is about 16.7 x (1 - 0.001 x 35) = 16.1 V, still above 14.6 V.
- Negative kick on a port short: clamp between 18.5 V (VBR max) and 24.4 V at 123 A; a straight line between those two points gives 24.5 V at 126 A and 28.1 V at 199 A (the second is beyond the tested current).
- Bus-side FET then sees 14.6 V + clamp: 39.1 V at 126 A, which is 98 % of a 40 V FET.
- Energy per event 2 to 5 mJ against 3 J for the rated pulse (3000 W x 1 ms): thermally trivial.

## 9. Layout
At the connector, on the port side of the FETs, with a wide short ground return. Place the divider and the LM74502 SRC node inboard of it.

## 10. Thermal
Standing dissipation: 14.6 V x 2 uA = 29 uW. No issue.

## 11. CONCERNS for Dome A
1. **Stand-off must be 15 V and bidirectional, and that fixes the clamp too high for a 40 V FET.** 14.6 V bus + 24.4 V clamp = 39.0 V at the rated 123 A. There is no TVS voltage that both ignores a reversed 14.6 V pack and clamps under 32 V - 14.6 V = 17.4 V (the 80 % rule for a 40 V FET). A 14 V part (SMDJ14CA) gains 1.2 V and gives up the margin over a full pack (14.6 V is above its 14.0 V stand-off). This is `calcs/port_switch.md` CONCERN 1.
2. **Clamp voltage is only specified at one current and for a 10/1000 us pulse.** Our pulse is a few microseconds; the voltage at 126 A in that time is not in the datasheet. The straight-line model is conservative on heating and unverified on slope.
3. **Fault currents above 123 A are outside the datasheet.** With a 0.25 uH loop the estimate is 199 A.
4. **The 5 kW alternative carries the current (205 A at 24.4 V) but allows 200 uA of leakage**, a fifth of the board's idle budget per port on paper. Chosen against it for that reason; if leakage were measured and screened it would be the stronger clamp.
5. **Failure mode is a short** (p.1). A failed TVS shorts the port: with the port OFF nothing happens until the MCU arms it into the short (trip, section 6 of the calc); a pack plugged onto a shorted port is protected only by its own polyswitch.
6. **Same part number from other makers is stocked far deeper** but those datasheets were not read. The BOM must name Littelfuse C224065 or the alternates must be extracted first.
7. Checked, no issue: 2 uA leakage limit; 30 kV ESD; -65 to 150 C; SMC package height not extracted here (see `tvs_bat_smdj16a.md` for the same package from Brightking: 2.2 to 2.8 mm).

## 12. NOT FOUND
- Clamp voltage against current as a curve or at any current other than IPP.
- Pulse rating for pulses shorter than 10/1000 us as a number (Figure 2, "Peak Pulse Power Rating", p.3, not read).
- Capacitance at 0 V (Figure 5, p.4, not read). It adds to the port node capacitance assumed as 1 uF or less in the calc.
- Leakage at 14.6 V and 60 C.
