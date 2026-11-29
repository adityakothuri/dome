# BSS84L (onsemi) : block B3, P-channel FET Q303 that gates the pack-recovery bypass resistor R303

Source: `refs/datasheets/bss84l.pdf`, onsemi BSS84LT1/D, April 2024, Rev. 14, 6 pages (text: `refs/datasheets/txt/bss84l.txt`). Fetched from onsemi.com on 2026-11-29.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic.
Page rendered and checked by eye: p.2 (electrical table). The text file prints "mAdc" where the page prints "uAdc" for IDSS and for the VGS(th) test current: the values below are from the rendered page.
Stock (JLC assembly lookup, 2026-11-29): `C82079 | BSS84LT1G | onsemi | SOT-23 | Extended | stock 89639 | 1+ $0.0424`.

## 1. Package and ordering
SOT-23, case 318, style 21 (p.1). BSS84LT1G, 3000 per reel; BVSS84LT1G / SBSS84LT1G are the AEC-Q101 versions (p.1). Marking "PD" (p.1).

## 2. Pin table (p.1 pin assignment drawing; case 318 style 21, p.5)
| Pin | Name | Function | Planned connection on Dome A |
|---|---|---|---|
| 1 | Gate | Gate | HUB_BYP_G (divider R306 / R307 between BAT_BANK and GND) |
| 2 | Source | Source | BAT_BANK |
| 3 | Drain | Drain | HUB_BYP_D (to R303, then BATA_F) |
P-channel: the body diode has its anode on the drain and its cathode on the source (symbol, p.1).

## 3. Absolute maximum ratings (TJ 25 C, p.1)
| Parameter | Value |
|---|---|
| VDSS | -50 V |
| VGS continuous | +/-20 V |
| ID continuous at TA 25 C | -130 mA |
| IDM pulsed (tp <= 10, unit printed as 'ms' in the text file; p.1 not rendered) | -520 mA |
| PD at TA 25 C | 225 mW |
| TJ, Tstg | -55 to 150 C |
| RthJA | 556 C/W (377.2 C/W under note 1) |

## 4. Recommended operating conditions
None given.

## 5. Key electrical values (TA 25 C, p.2, rendered)
| Parameter | Min | Typ | Max |
|---|---|---|---|
| V(BR)DSS at -250 uA | -50 V | | |
| IDSS, VDS -25 V | | | -0.1 uA |
| IDSS, VDS -50 V | | | -15 uA |
| IDSS, VDS -50 V, TJ 125 C | | | -60 uA |
| IGSS at +/-20 V | | | +/-10 nA |
| VGS(th) at -250 uA | -0.9 V | | -2.0 V |
| RDS(on), VGS -5 V, -100 mA | | 4.7 ohm | 10 ohm |
| Ciss / Coss / Crss at 5 V | | 36 / 17 / 6.5 pF | |
| Body diode current, continuous | | | -0.130 A |
| Body diode VSD at -130 mA | | | -2.2 V |

## 6. Default state
Enhancement mode: off with VGS = 0. With the gate at GND through R307 and the source on a dead (0 V) bus, VGS = 0: off.

## 7. I2C
None.

## 8. Design numbers for Dome A (`state/calcs/battery_input_stage.md`)
- Gate divider R306 3.3 M (gate to source) / R307 2.2 M (gate to GND): VGS = -0.6 x bus = -5.5 V at 9.2 V, -8.8 V at 14.6 V, -15.6 V at the 26.0 V TVS clamp (78 % of 20 V) [calc].
- Current when on: at most 29.2 V / 4.7 k = 6.2 mA (reversed pack, live bus) = 5 % of 130 mA; drop 6.2 mA x 10 ohm = 62 mV [calc].
- Off-state stress: bus dead, pack reversed: VDS = -14.6 V = 29 % of 50 V [calc].
- Body diode (pack higher than the bus, FET not yet on): at most 14.6 V / 4.7 k = 3.1 mA against 130 mA [calc].

## 9. Layout / 10. Thermal
No layout section. Dissipation when on: (6.2 mA)^2 x 10 ohm = 0.4 mW [calc].

## 11. CONCERNS for Dome A
1. Off-state leakage is the path by which a reversed pack can pull a dead bus negative: 0.1 uA max at -25 V and 25 C (p.2). No value between 25 and 125 C; -60 uA is given only at -50 V and 125 C.
2. The gate threshold (-0.9 to -2.0 V) with the 0.6 divider means the bypass switches on when the bus is between 1.5 and 3.3 V [calc]: below that the bypass is off, which is the intent.
3. VGS reaches 78 % of its rating only during a bus surge clamped by D301; 44 % at 14.6 V.

## 12. NOT FOUND
- IDSS at 60 to 85 C; a typical IDSS.
- A typical gate threshold.
