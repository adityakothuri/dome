# Negative common-mode surge on the PV input (D-071, critic 2026-12-04_D062_D067 H3)

Hand-written, 4 Dec 2026, linear bound models (no SPICE on this Mac). [calc] = arithmetic here; ASSUMED = not on file.
Case: the PV pair is driven BELOW board GND (the current returns out of the board on the Starlink or AudioMoth cable; no earth, D-062).

## 1. Paths from GND to PV_POS, and the forward models used
| Path | Model (V at current I, amps) | Source |
|---|---|---|
| D207 FSV12100V Schottky (new) | 0.36 + 0.026 I (gives the 0.670 V max at 12 A; slope from 0.485 V typ at 5 A to 0.670 V max at 12 A, kept beyond 12 A: conservative for a Schottky) | `fsv12100v.md` p.2 |
| D206 5.0SMDJ54A forward | 0.7 + 0.028 I (3.5 V at 100 A) | Brightking gives no VF; Littelfuse SMDJ: VF < 3.5 V at 100 A for single-die parts (`smdj_littelfuse.txt` lines 48, 71): used as a bound for the class, ASSUMED to cover the 5 kW part |
| Q102 + Q101 body diodes, then R101 reversed (2 mohm since D-069) | 2 x (0.65 + 0.011 I) + 0.002 I = 1.3 + 0.024 I | VSD 0.9 typ / 1.1 V max at 40 A (`bsc070n10ls5.txt` line 211) |
| D202 forward + D203 + R203 47 ohm | (V - 0.8 - 0.7) / 47 ohm | BZT52C12 / BAS21 forward drops (`bas21.txt`), R203 |
| VAC pins 32 / 33 behind R182 10 ohm | pin ESD structure: NOT IN THE DATASHEET | |

PV_NEG side: Q201 body diode (IS pulse 318 A) carries it; D205 is bidirectional since D-070 and stays off.

## 2. Sharing [calc]
Solving the three diode paths in parallel for a total current I_t (D207 / D206 / body-diode path):

| I_t | PV_POS (V) | D207 (A) | D206 (A) | body diodes via R101 (A) | ACP - ACN (mV, = -I x 2 mohm) | D203 leg (mA) | VAC pin injection bound (mA) |
|---|---|---|---|---|---|---|---|
| 20 A | -0.79 | 16.7 | 3.3 | 0 | 0 | 0 | 19 |
| 50 A | -1.20 | 32.2 | 17.8 | 0 | 0 | 0 | 60 |
| 100 A | -1.67 | 50.2 | 34.5 | 15.3 | -31 | 4 | 107 |
| 200 A | -2.53 | 83.4 | 65.3 | 51.2 | -102 | 22 | 193 |
| 500 A | -5.12 | 183 | 158 | 159 | -318 | 77 | 452 |

(Before D-071, with D206 alone and 5 mohm: at 100 A PV_POS -2.38 V, 40 A through R101, ACP - ACN -0.20 V; the D203 leg without R203 had about 0.9 V across BAS21 plus whatever its forward curve allows: hundreds of mA to amps.)

- **ACP - ACN:** inside -0.3 V up to about 480 A total with the 2 mohm shunt (the body-diode path reaches 150 A there).
- **D203 / D202:** tens of mA at most with R203; BAS21 is rated 200 mA DC, 1.7 A at 10 ms (`bas21.txt` lines 96 to 98). Without R203 the leg could reach
  amps above 150 A total (BAS21 forward curve beyond 200 mA not used here).
- **D207 itself:** 50 A at 100 A total, 83 A at 200 A, against IFSM 220 A (8.3 ms, p.1): a 10/1000 us pulse is much shorter than 8.3 ms.
- **VAC pins:** at -1.7 V (100 A) they sit about 1 V beyond the -0.3 V absolute minimum; R182 limits what the pin can draw to (|V| - 0.6 V) / 10 ohm, about
  0.1 A at 100 A total, ASSUMING a 0.6 V pin clamp. The pin's own tolerance is NOT IN THE DATASHEET. Residual, PLAN exception 19.

## 3. What this changes in exception 19
The negative case is no longer 'VAC near -1 V' as a bare claim: with D207 (VF on file to 12 A) PV_POS is about -0.8 V at 20 A, -1.2 V at 50 A and
-1.7 V at 100 A under a conservative linear extension; the charger's body diodes carry about 15 % of it at 100 A; R101 / ACP - ACN, D203 and D202 stay inside their
ratings; the VAC pins remain over their absolute minimum by up to about 1 V, current-limited by R182. A real VF curve for D207 and the 5 kW TVS above
12 A is NOT ON FILE: bench a negative pulse on the EVM's input if it is to be proven.
