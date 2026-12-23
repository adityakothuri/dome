# SMDJ16A (Brightking) : battery-bus TVS (slot 6), with the other 16 V, 17 V and 18 V candidates

Source for the recommended part: `refs/datasheets/smdj_brightking.pdf`, Brightking "TVS-SMDJ SERIES-001(A1)" (text: `refs/datasheets/txt/smdj_brightking.txt`). Downloaded from the LCSC copy for C310106.
Comparison sources: `smbj_littelfuse.pdf` (SMBJ series, revised 07/04/25 v4), `smdj_littelfuse.pdf` (SMDJ series, revised 11/20/15), `smcj_brightking.pdf` (SMCJ series, 21-Jul-14), `smcj_vishay.pdf` (Vishay document 88394, 20-Jul-2020), `5.0smdj_brightking.pdf` (TVS-5.0SMDJ SERIES-001(A1)).
Every fact carries its page as (p.N), with the file named when it is not the Brightking SMDJ sheet. Nothing here is from memory. [calc] marks my arithmetic.
Stock and price are from the JLCPCB assembly lookup on 2026-11-28.

## 1. Package and ordering
- SMC (DO-214AB), two terminals. SMDJ16A = unidirectional, marking PEP. SMDJ16CA = bidirectional, marking DEP (p.2).
- Dimensions in mm (p.2): **H (height) 2.20 to 2.80**; H1 2.06 to 2.62; L 6.60 to 7.11; D 5.59 to 6.22; D1 2.90 to 3.20; T 7.75 to 8.13; T1 0.76 to 1.52.
- LCSC C310106, JLC Extended, **assembly stock 2688**, about $0.16.
- UL file E244458 (p.1). No AEC claim on this sheet. (LCSC also lists SMDJ16A-AT/TR7, C523467, stock 500; its datasheet was not read.)

## 2. Pin table
| Pin | Name | Planned connection on Dome A |
|---|---|---|
| Cathode (band) | K | Battery bus (VBAT), at the point where surges enter (pack connectors) |
| Anode | A | PGND |

## 3. Absolute maximum ratings (p.1)
| Parameter | Value |
|---|---|
| Peak pulse power, 10/1000 us | minimum 3000 W |
| Steady-state power at TA = 50 C | 6.5 W |
| Peak forward surge, 8.3 ms half sine | 300 A |
| Operating junction and storage temperature | -55 to +150 C |
| Thermal resistance junction to lead / to ambient (typical) | 15 / 75 C/W |

Pulse current is "derated above TA = 25 C per Fig. 2" (p.1, Note 1; figure on p.4, not read).

## 4. Recommended operating conditions
None beyond the stand-off voltage.

## 5. Key electrical values we design with (p.2)
| Parameter | SMDJ16A |
|---|---|
| Reverse stand-off voltage VRWM | 16.0 V |
| Breakdown voltage VBR at IT = 1 mA | **17.80 to 19.70 V** |
| Maximum clamping voltage VC at IPP | **26.0 V** |
| Peak pulse current IPP, 10/1000 us | **115.4 A** |
| Maximum reverse leakage at VRWM | 2 uA |
| Typical leakage | "less than 1 uA above 10 V" (p.1) |
| 8/20 us rating | NOT FOUND |

## 6. Default state / 7. I2C
Not applicable.

## 8. What each candidate clamps at
Every "16A" part read here has the same table values: VBR 17.8 to 19.7 V and VC 26.0 V at IPP. They differ in IPP only.

Dynamic resistance [calc] = (VC - VBR) / IPP, with VBR at max and at min. "Clamp under 22.4 V up to" is the surge current at which a worst-case device (VBR at max) reaches 22.4 V (0.8 x 28 V) on a straight line between the two datasheet points, at 25 C [calc].

| Part | Maker | LCSC | Stock | VRWM | VBR min / max | VC at IPP (10/1000 us) | Rdyn (VBR max / VBR min) | **Clamp under 22.4 V up to** | Leakage at VRWM | Page |
|---|---|---|---|---|---|---|---|---|---|---|
| SMBJ16A (600 W) | Littelfuse | C151254 | 2037 | 16 V | 17.8 / 19.7 V | 26.0 V at 23.1 A | 0.273 / 0.355 ohm | **9.9 A** | 1 uA | smbj_littelfuse p.2 |
| SMCJ16A (1.5 kW) | Brightking | C310019 | 2511 | 16 V | 17.8 / 19.7 V | 26.0 V at 57.7 A | 0.109 / 0.142 ohm | **24.7 A** | 1 uA | smcj_brightking p.2 |
| SMCJ16A-E3/57T (1.5 kW) | Vishay | C1976569 | 767 | 16 V | 17.8 / 19.7 V | 26.0 V at 57.7 A | 0.109 / 0.142 ohm | **24.7 A** | 1.0 uA | smcj_vishay p.2 |
| **SMDJ16A (3 kW)** | Brightking | C310106 | 2688 | 16 V | 17.8 / 19.7 V | **26.0 V at 115.4 A** | **0.055 / 0.071 ohm** | **49.5 A** | 2 uA | p.2 |
| 5.0SMDJ16A/TR13 (5 kW) | Brightking | C522671 | 2436 | 16 V | 17.8 / 19.7 V | 26.0 V at 193 A | 0.033 / 0.042 ohm | **82.7 A** | **50 uA** | 5.0smdj_brightking p.2 |
| SMBJ17A (600 W) | Littelfuse | C157523 | 1344 | 17 V | 18.9 / 20.9 V | 27.6 V at 21.8 A | 0.307 / 0.399 ohm | 4.9 A | 1 uA | smbj_littelfuse p.2 |
| SMBJ18A (600 W) | Littelfuse | C151256 | 10538 | 18 V | 20.0 / 22.1 V | **29.2 V** at 20.6 A | 0.345 / 0.447 ohm | 0.9 A | 1 uA | smbj_littelfuse p.2 |

Reading the table plainly:
- **None of them keeps the clamp under 22.4 V at its full rated surge current.** All the 16 V parts reach 26.0 V at IPP. 26.0 V is under 28 V (93 %) and under 32 V (81 %).
- **Each of them keeps the clamp under 22.4 V up to a limited surge current:** 9.9 A (SMBJ16A), 24.7 A (SMCJ16A), 49.5 A (SMDJ16A), 82.7 A (5.0SMDJ16A).
- The 17 V parts clamp at 27.6 V (99 % of 28 V). **The 18 V parts clamp at 29.2 V, over 28 V**, and are ruled out if a 28 V part shares the bus.
- With the 0.1 %/C coefficient that Littelfuse states for its parts (smdj_littelfuse p.1; Brightking gives none, so this is an assumption), VBR max is about 20.9 V at 85 C and the SMDJ16A's 22.4 V point falls from 49.5 A to about 28 A [calc].

## 9. Layout
Place at the pack connectors, between the connector and the first switch FET. No layout text in the datasheet.

## 10. Thermal
15 C/W junction to lead, 75 C/W junction to ambient, typical (p.1). 6.5 W steady state at 50 C ambient (p.1).

## 11. CONCERNS for Dome A
1. **Stand-off is 16.0 V, the requirement is 1.1 x 14.6 V = 16.06 V.** Short by 0.06 V (0.4 %). The next step up (17 V) clamps at 27.6 V, the one after (18 V) at 29.2 V. I recommend accepting 16 V and logging the exception. At 14.6 V the part is 1.4 V under stand-off and 3.2 V under minimum breakdown.
2. **Minimum breakdown at cold:** 17.8 V at 25 C. With the assumed 0.1 %/C it is about 16.9 V at -25 C [calc], still above the 14.6 V bus maximum and above the charger's highest commandable 14.57 V (`calcs/charger_bq25756.md`). A charger overshoot or a battery-absent output above about 17 V would make the TVS conduct continuously; it is not rated for that (6.5 W steady state, p.1).
3. **The 22.4 V target holds only up to about 49.5 A of 10/1000 us surge at 25 C, about 28 A hot** [calc]. The surge level on the battery bus is not defined in the notes I was given. If it must hold at higher currents, use the 5.0SMDJ16A (82.7 A) and accept concern 4.
4. **Leakage decides between the 3 kW and 5 kW part.** SMDJ16A: 2 uA max at 16 V (p.2). 5.0SMDJ16A: 50 uA max at 16 V (5.0smdj_brightking p.2), which is 5 % of the whole 1 mA idle budget from one part, sitting on the always-live battery bus. That is why the 3 kW part is the recommendation.
5. **Which parts on the bus have a 28 V limit must be confirmed.** `tps56837.md` section 11 item 12 records the TPS56837 as 32 V absolute maximum and 28 V recommended maximum. Against 32 V the 26.0 V clamp is 81 %, one point over the 80 % rule at full IPP and inside it below about 107 A [calc: (25.6 - 19.7) / 0.0546]. If some other part is 28 V absolute maximum, 26.0 V is 93 % of it.
6. **Unidirectional part on a battery bus:** a reversed pack forward-biases it at about 1 V. Reverse-battery protection has to be upstream of, or instead of, this path. The bidirectional SMDJ16CA is in stock from Brightking (C310107, stock 3929; C52676292, stock 2785) with the same table values (p.2).
7. Brightking (Pulse Electronics) sheet: no temperature coefficient, no 8/20 us figure, no AEC claim.

## 12. NOT FOUND
- 8/20 us current rating.
- Temperature coefficient of VBR (Brightking).
- Capacitance as a number.
- Clamp voltage versus current curve; section 8 is a two-point estimate.
- The surge level the battery bus must survive.

## Alternatives considered
All listed with numbers in section 8. Also seen and not usable: Littelfuse SMDJ16CA (C224066, stock 476); Littelfuse SMCJ16A (C5342212, stock 2); Bourns SMCJ16A (C3720930, stock 9); Littelfuse 5.0SMDJ16A (C1977618, stock 2); Yangjie SMDJ16AQ (C7462806, stock 297); Littelfuse SM8S16A (C42220187, stock 469, datasheet not read); Brightking SMDJ17A (C310108, stock 2997; 18.9 to 20.9 V, 27.6 V at 108.7 A, p.2).
