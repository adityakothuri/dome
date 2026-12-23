# MMBT3904L (onsemi) : block B3, NPN transistor Q304, gate-to-source clamp of the battery A input FETs when the pack is reversed

Source: `refs/datasheets/mmbt3904l.pdf`, onsemi MMBT3904LT1/D, September 2026, Rev. 15, 11 pages (text: `refs/datasheets/txt/mmbt3904l.txt`). Fetched from onsemi.com on 2026-11-29.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic. No page was rendered: the values used are single-column (min or max only) in the text.
Stock (JLC assembly lookup, 2026-11-29): `C81464 | MMBT3904LT1G | onsemi | SOT-23 | Extended | stock 1224287 | 1+ $0.0163`.

## 1. Package and ordering
SOT-23 (TO-236), case 318, style 6 (p.1). MMBT3904LT1G, 3000 per reel, marking "1AM"; SMMBT3904LT1G is the AEC-Q101 version (p.1, p.7).

## 2. Pin table (p.1 symbol; case 318 style 6, p.10)
| Pin | Name | Planned connection on Dome A |
|---|---|---|
| 1 | Base | HUB_RB_CLB (R310 470 k to the emitter; R311 4.7 M, and C305 47 nF in series with R312 10 k, to the cathode of D303) |
| 2 | Emitter | HUB_RB_SRC (common source of Q301 / Q302) |
| 3 | Collector | HUB_RB_G (gates of Q301 / Q302) |

## 3. Absolute maximum ratings (p.1)
| Parameter | Value |
|---|---|
| VCEO | 40 V |
| VCBO | 60 V |
| VEBO | 6.0 V |
| IC continuous | 200 mA |
| IC peak | 900 mA |
| PD (FR-5 board, TA 25 C) | 225 mW, derate 1.8 mW/C |
| TJ, Tstg | -55 to +150 C |

## 4. Recommended operating conditions
None given.

## 5. Key electrical values (TA 25 C, p.2)
| Parameter | Min | Max |
|---|---|---|
| V(BR)CEO at 1 mA | 40 V | |
| V(BR)EBO at 10 uA | 6.0 V | |
| Collector cutoff ICEX (VCE 30 V, VEB 3 V) | | 50 nA |
| Base cutoff IBL (VCE 30 V, VEB 3 V) | | 50 nA |
| hFE at 0.1 mA / 1 mA / 10 mA / 50 mA / 100 mA (VCE 1 V) | 40 / 70 / 100 / 60 / 30 | - / - / 300 / - / - |
| VCE(sat) at 10 mA, IB 1 mA | | 0.2 V |
| VCE(sat) at 50 mA, IB 5 mA | | 0.3 V |
| VBE(sat) at 10 mA, IB 1 mA | 0.65 V | 0.85 V |
| fT | 300 MHz | |
| Rise time / fall time (10 mA, 1 mA) | | 35 / 50 ns |

## 6. Default state
Off with no base current. R310 (470 k, base to emitter) holds it off in normal operation.

## 7. I2C
None.

## 8. Design numbers for Dome A (`state/calcs/battery_input_stage.md`)
- Normal operation: collector to emitter = the FET gate drive, at most 13.9 V (lm74502.md section 5) = 35 % of VCEO. Base is tied to the emitter through R310; the reverse base-emitter voltage is the leakage of D303 x 470 k, and cannot exceed 14.6 V x 470 k / (470 k + 4.7 M) = 1.3 V whatever the diode does, against VEBO 6 V [calc].
- Reversed pack: the common-source node goes to about -14.4 V; base current flows from GND through D303, then R311 (steady, about 3 uA) and R312 + C305 (pulse, about 1.3 mA falling with 470 us). Collector load: the 22 nF inrush capacitor discharging through R304 (10 k): 1.5 mA peak with the bus dead, 2.9 mA with the bus live, 1.5 % of 200 mA [calc].
- Off-state leakage on the gate node: 50 nA max (p.2) against the LM74502 gate source of 40 uA min (lm74502.md section 5): no effect on turn-on [calc].

## 9. Layout / 10. Thermal
Nothing specific. Dissipation is transient only (0.5 x 22 nF x 29.2 V^2 = 9.4 uJ per event at most [calc]).

## 11. CONCERNS for Dome A
1. Not a rated use in any reference design: this clamp is my addition, there because the LM74502 datasheet does not state what GATE does with VS negative and a capacitor from gate to GND fitted (CRITIC 2026-11-29 revision H2). To be proven on the bench with a reversed, current-limited supply.
2. hFE is given down to 0.1 mA only (40 min). The steady current through R311 here is about 3 uA (about 1 uA of it goes through R310); the clamp does not depend on gain in steady state (no DC load on the gate node), and the transient base current comes through R312 + C305.

## 12. NOT FOUND
- hFE below 0.1 mA.
- Leakage at 60 to 85 C.
