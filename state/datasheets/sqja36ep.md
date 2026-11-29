# SQJA36EP (Vishay) : back-to-back battery-bus switch FETs for the LM74502 load disconnect, the two pack ports and the LM74910 Starlink input (slot 4)

Source: `refs/datasheets/sqja36ep.pdf`, Vishay document 76588, S19-0980-Rev. E, 18-Nov-2019 (text: `refs/datasheets/txt/sqja36ep.txt`). Downloaded from the LCSC copy for C2761031.
Every fact carries its page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure.
Stock and price are from the JLCPCB assembly lookup on 2026-11-28.

## 1. Package and ordering
- PowerPAK SO-8L, single, 6.15 mm x 4.9 mm drawing on p.1. This is the gull-wing "L" version: source and gate leads extend past the body.
- Case outline (p.7): **A (height) 1.00 / 1.05 / 1.10 mm min / nom / max**; A1 0 to 0.127; D1 4.80 to 5.00; E (overall, with leads) 6.05 to 6.25; E1 4.27 to 4.47; lead pitch e 1.27; drain pad b2 4.00 to 4.20 by D2 3.86 to 4.06.
- Recommended land pattern "PowerPAK SO-8L Single Short Ear" is on p.8 (figure).
- LCSC C2761031 = SQJA36EP-T1_GE3, JLC Extended, **assembly stock 2461**, about $1.28.
- **AEC-Q101 qualified**, TrenchFET Gen IV, 100 % Rg and UIS tested, rated to 175 C (p.1).

## 2. Pin table (p.1)
| Pin | Name | Function | Planned connection on Dome A |
|---|---|---|---|
| 1, 2, 3 | S | Source | Common-source node of each back-to-back pair (controller SRC pin) |
| 4 | G | Gate | Controller GATE pin, both gates of a pair together |
| D (tab) | D | Drain | One FET to the battery bus side, the other to the load / port side |

## 3. Absolute maximum ratings (TC 25 C, p.1)
| Parameter | Value |
|---|---|
| VDS | 40 V |
| **VGS** | **+/-20 V** |
| ID continuous | 350 A at TC 25 C; 234 A at TC 125 C |
| Source (diode) current | 324 A |
| IDM pulsed | 600 A |
| Avalanche current / energy (L = 0.1 mH) | 48 A / 115 mJ |
| PD | 500 W at TC 25 C; 166 W at TC 125 C |
| TJ, Tstg | -55 to +175 C |

## 4. Recommended operating conditions
No separate table.

## 5. Key electrical values we design with (TC 25 C, p.2)
| Parameter | Min | Typ | Max |
|---|---|---|---|
| VDS breakdown at 250 uA | 40 V | | |
| **VGS(th) at 250 uA** | **2.5 V** | **3.0 V** | **3.5 V** |
| IGSS at +/-20 V | | | +/-100 nA |
| IDSS at 40 V | | | 1 uA (25 C); 50 uA (125 C); 250 uA (175 C) |
| **RDS(on), VGS 10 V, 15 A** | | **1.03 mohm** | **1.24 mohm** |
| RDS(on), VGS 10 V, TJ 125 C | | | 1.90 mohm |
| RDS(on), VGS 10 V, TJ 175 C | | | 2.23 mohm |
| Ciss / Coss / Crss at 25 V | | 5309 / 1521 / 138 pF | 6636 / 1902 / 175 pF |
| Qg at VGS 10 V (20 V, 40 A) | | 86 nC | 107 nC |
| Qgs / Qgd | | 23.6 / 6 nC | |
| Rg | 1 ohm | 1.65 ohm | 2.64 ohm |
| Body diode VSD at 15 A | | | 1.1 V |
| Body diode trr / Qrr | | 52 ns / 36 nC | 68 ns / 47 nC |

RDS(on) is specified **only at VGS = 10 V**. The "On-Resistance vs. Gate-to-Source Voltage" figure (p.5) [curve] shows it rising steeply below about 6 V at 50 A.

### Safe operating area (figure on p.5: TC = 25 C, single pulse) [curve]
The curves are dashed lines on a log-log plot and were read by eye from a 260 dpi crop. Treat every number as +/-40 %.
| Pulse | Current allowed at VDS = 40 V | At VDS = 14.6 V (full battery bus across the FET) | At VDS = 10 V |
|---|---|---|---|
| 100 us | about 7 A | (above the 1 ms line) | |
| **1 ms** | about 2.5 A | **about 30 A** | about 75 A |
| **10 ms** | about 1.3 A | **about 15 A** | about 40 A |
| 100 ms | about 0.25 A | about 3 A | |
| 1 s, 10 s, DC | about 0.1 A | about 1 A | |

The lines fall at a slope of about -2.4 to -2.5 on the log-log axes (steeper than constant power), so the area shrinks quickly with voltage. All of it is at a 25 C case; the datasheet gives no derating rule for a hot case. A linear derating to zero at 175 C would give 60 % at an 85 C case [calc, assumption stated].

## 6. Default state / 7. I2C
Not applicable. Enhancement mode: off with VGS = 0. With both gates tied to the controller GATE pin and GATE pulled to SRC, both FETs are off and the two body diodes oppose each other.

## 8. Design numbers for Dome A
- Voltage: bus 14.6 V is 37 % of 40 V. Battery TVS clamp 26.0 V (see `tvs_bat_smdj16a.md`) is 65 %. Inside the 80 % rule (32 V).
- Gate: controller drive is about 12 to 13.9 V (`lm74700-q1.md` section 5; `lm74502.md` records a required FET VGS rating of 15 V minimum). +/-20 V rating: 70 % at 13.9 V.
- Conduction loss per FET [calc]: at 15 A, 0.28 W (1.24 mohm) to 0.43 W (1.90 mohm, 125 C). At 8 A, 0.08 to 0.12 W. At 7.3 A, 0.07 to 0.10 W. A back-to-back pair is twice that.
- Drop across a pair at 15 A [calc]: 37 mV at 25 C max, 57 mV at 125 C.
- Charge pump capacitor: the controllers ask for C(VCAP) >= 10 x Ciss of the FETs (`lm74502.md` pin 4). Two FETs are 13.3 nF max, so >= 0.133 uF; use 0.22 uF or more [calc].
- One part can be used in all four positions: 8 FETs per board.

## 9. Layout
Land pattern figure p.8. Heat leaves through the drain tab.

## 10. Thermal (p.1)
- RthJA 68 C/W "PCB mount", on a 1 inch square FR4 PCB (note b). RthJC 0.3 C/W.
- At 15 A: 0.28 to 0.43 W x 68 = 19 to 29 C rise [calc]. At 45 C ambient the junction is about 64 to 74 C.

## 11. CONCERNS for Dome A
1. **This is a standard-threshold FET, not logic level: VGS(th) 2.5 to 3.5 V, RDS(on) given only at 10 V** (p.2). That is fine on the LM74502 (plain on/off switch, about 12 to 13 V of gate drive). It is against TI's guidance for the ideal-diode stages: `lm74700-q1.md` records "Gate threshold Vth 2 V to 2.5 V maximum; operate close to 4.5 V VGS at light load for stable regulation" (p.17 of that datasheet). On the LM74910 ideal-diode FET (and on the LM74700 if this part were used there) the controller regulates the gate near threshold at light load; with a 1 mohm FET and a 3 V threshold that regulation point must be checked against the LM74910 datasheet before this part is committed there. If it does not fit, the ideal-diode position needs a logic-level part and the "one part everywhere" goal is not met.
2. **SOA numbers are eyeball readings of dashed curves, +/-40 %, at a 25 C case** (p.5). They are good enough to rank parts, not to sign off an inrush design. Before layout, compute the turn-on stress (bus voltage, load capacitance, gate ramp from the LM74502's 60 uA source) and compare with about 15 A for 10 ms and about 30 A for 1 ms at 14.6 V, with a derating for case temperature that the datasheet does not provide.
3. **Large gate capacitance.** Ciss up to 6.6 nF per FET, Qg up to 107 nC (p.2). With the LM74502's 60 uA gate source, two FETs take roughly 2 x 86 nC / 60 uA = about 2.9 ms just to charge the gates to 10 V [calc], and the FETs spend part of that time in linear mode. This is what makes concern 2 matter. Turn-off speed depends on the controller's pull-down strength.
4. **PowerPAK SO-8L is not the same land pattern as a plain 5 x 6 mm DFN / PowerPAK SO-8** (p.7, p.8): it has gull-wing leads and is 6.15 mm long overall. Alternatives below are not drop-in without a footprint that accepts both.
5. **Leakage through an off switch:** IDSS up to 1 uA at 25 C and 50 uA at 125 C at 40 V (p.2). At 14.6 V and box temperatures it will be far lower, but the datasheet gives no value there. It counts against the 1 mA idle budget only for switches that are off with the bus live.
6. **Body diode forward drop** is 1.1 V max at 15 A (p.2). Any moment a pair conducts through a body diode at high current (for example one FET on, one off) dissipates about 16 W [calc]; the controllers drive both gates together, so this should not persist.

Checked and fine: RDS(on) 1.24 mohm max against the 5 mohm limit (p.2); VGS +/-20 V (p.1); 40 V rating (p.1); AEC-Q101 and 175 C (p.1); height 1.10 mm (p.7); stock 2461.

## 12. NOT FOUND
- RDS(on) at any gate voltage other than 10 V, as a number.
- SOA derating with case temperature.
- SOA for a board-mounted part (the figure is for TC = 25 C).
- Qg at 4.5 V.

## Alternatives considered
| Part | LCSC | Stock | Key datasheet values | Verdict |
|---|---|---|---|---|
| Infineon BSC014N04LS (`refs/datasheets/bsc014n04ls.pdf`, Rev. 2.7, 2020-05-15) | C2760081 | 9554 | 40 V, VGS +/-20 V, Tj 150 C, RthJC 0.8 typ / 1.3 max, RthJA 50 K/W on 6 cm2 (p.3). VGS(th) 1.2 to 2 V; RDS(on) 1.1 typ / 1.4 max mohm at 10 V; Qg 61 typ / 85 max nC at 10 V, 31 / 44 nC at 4.5 V (p.4). **SOA (Diagram 3, p.6, TC 25 C) [curve]: about 3 A for 1 ms and about 0.8 A for 10 ms at VDS 14.6 V; the 1 ms line ends near 0.45 A at 40 V.** JEDEC qualified, not AEC (p.1) | Logic level, cheap (about $0.31), deep stock, and it fits TI's Vth guidance for ideal-diode stages. **Its linear-mode SOA is roughly ten times smaller than the SQJA36EP's** at bus voltage. Use it only where turn-on is fast or the load capacitance is small; it is the fallback for the ideal-diode position if concern 1 rules the SQJA36EP out there |
| Infineon BSC010N04LS (`refs/datasheets/bsc010n04ls.pdf`, Rev. 2.4, 2020-03-13) | C501508 | 4182 | 40 V, VGS +/-20 V, RDS(on),max 1.0 mohm, RthJC 0.5 typ / 0.9 max, EAS 330 mJ, VGS(th) 1.2 to 2 V (p.1, p.3, p.4). SOA not read | Same family as above, larger die; expect the same SOA shape. Not read further |
| TI CSD18511Q5A (`refs/datasheets/csd18511q5a.pdf`, Chinese-language copy) | C701747 | 992 | 40 V; Qg 63 typ / 82 max nC at 10 V, 31 / 41 nC at 4.5 V; Qgd 11.2 nC; VGS(th) 1.5 / 1.8 / 2.4 V; RthJC 1.2, RthJA 50 C/W (p.3). SOA is Figure 10 (not read) | Not taken further: stock under 1000 and the copy on LCSC is not the English datasheet |
| Infineon IPC100N04S5L-2R6 | C536698 | 1340 | **VGS rating +/-16 V** (datasheet p.1; text kept at `refs/datasheets/txt/ipc100n04s5l-2r6.txt`) | Rejected: fails the +/-20 V requirement |
| TI CSD18510Q5B, onsemi NVMFS5C404NL / 410NL / 426NL, Nexperia BUK7S1R0-40H, PSMN2R8-40YSD | C2876544, C604588, C900423, C900425, C6423720, C553266 | 76, 10, 23, 15, 4, 16 | | All below the 500 stock floor |

No 3 x 3 mm part was found that meets 5 mohm at 10 V with stock: BSZ028N04LS and BSZ040N04LS returned no stock rows.
