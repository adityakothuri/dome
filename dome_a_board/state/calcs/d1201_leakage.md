# D1201 SS54 reverse leakage: thermal stability at 14.6 V, 85 to 100 C copper (sheet 17; RISKS sheet 17 item 7)

9 Dec 2026, close-out. Hand calc, nothing applied. [calc] = arithmetic here. Source: MDD 'SS52 thru SS5200' Rev 2024A4
(`refs/datasheets/ss54_mdd.pdf`, notes `state/datasheets/ss54.md`).

## Condition
D1201 (SS54, LCSC C22452, anode GND, cathode SL_VIN) is reverse-biased at VBAT_SYS, up to 14.6 V, whenever the dish is on.
It sits on the SL_VIN copper bonded to U1201 OUT (U1201 Tj 99 to 122 C, sheet 17 note 8): local copper 85 to 100 C.
Rth j-a 60 C/W (p.1 note 2: on 5 x 5 cm copper; the board has less, so the real figure is worse). Tj max 125 C (p.1).

## Leakage figures on file
- Typical, Fig. 2 p.2 (one curve for the whole series, against % of rated VR; 14.6 V = 36.5 % of 40 V): 0.23 mA at 75 C,
  3.0 mA at 100 C (ss54.md 5a). Slope k = ln(3.0 / 0.23) / 25 C = 0.103 /C (doubles every 6.8 C) [calc].
- Maximum, table p.1: 1.0 mA at 25 C, **50 mA at 100 C, at rated 40 V**. No maximum at 14.6 V. Bound used: 50 mA at 14.6 V.

## Stability (runaway when k x P x Rth >= 1) [calc]
| Case | Copper | P at copper temp | k P Rth | Result |
|---|---|---|---|---|
| typical | 85 C | 14.6 V x 0.64 mA = 9 mW | 0.06 | stable, Tj 86 C |
| typical | 100 C | 14.6 V x 3.0 mA = 44 mW | 0.27 | stable, Tj about 104 C (fixed point of Tj = 100 + 60 x 44 mW x e^(0.103 (Tj - 100))) |
| max bound | 85 C | 14.6 V x 10.7 mA = 157 mW | 0.97 | at the edge of runaway |
| max bound | 100 C | 14.6 V x 50 mA = 0.73 W | 4.5 | **runaway** |

(85 C values scaled from 100 C by e^(-0.103 x 15) = 0.21.)

## Verdict
**SHORT.** A typical part is stable (Tj about 104 C at 100 C copper, under 125 C but over the 105 C derating rule), but the
datasheet cannot exclude runaway for a worst part at 85 to 100 C copper; the SS54 leaves no margin.

## Same-footprint candidate (proposed, NOT applied)
**GOODWORK SS510, LCSC C908682**, SMA (DO-214AC) = the D1201 footprint; JLC assembly stock **137,845** (Extended, $0.044),
live 9 Dec 2026. Supplier data (LCSC parameters): 100 V, 5 A, IFSM 120 A, VF 850 mV at 5 A, **IR 20 uA at rated voltage
(vs 1 mA for the SS54)**, Tj -65 to +150 C. 14.6 V is 15 % of its rating instead of 36.5 %.
- Trade: VF 0.85 V vs 0.55 V at 5 A, so SL_VIN swings 0.3 V further negative during the dish turn-off clamp (the BTG7016A OUT
  abs max is NOT FOUND, sheet 17 note 10); surge 120 A same as the SS54.
- Its datasheet PDF could not be downloaded this session (LCSC returned an HTML page): read its 100 C / 125 C IR maximum before
  it goes in by D-entry. Same-maker fallback with the datasheet already on file: MDD SS510 (C65010, stock 308,557; p.1
  column SS510: Tj max 150 C; table IR maxima are the same 1 / 50 mA at rated V, so it buys 25 C of Tj headroom, not a
  proven lower leakage).
