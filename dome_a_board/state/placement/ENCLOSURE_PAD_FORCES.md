# Lid gap-pad forces on the board (from the enclosure session, 3 Dec 2026)

Input for the overnight placement audit: does the board, held on the 5 posts of V16b, deflect or strain parts under the lid pads?
Relayed by the enclosure session (dome-cad); not checked against the TDS by the board session.

Pad: Bergquist Gap Pad TGP 3000ULM (Henkel TDS Feb 2020): 3.0 W/m-K, Shore 00 20, Young's modulus 105 kPa,
sheets 1.0 / 1.5 / 2.0 / 2.5 / 3.18 / 4.0 mm. **No pressure-against-deflection curve in the TDS**: linear estimate
stress = 105 kPa x strain; real pads stiffen at large strain, so up to 2x is the bound.

| Contact (V16b frame) | Area (mm2) | Centre (Xb, Yb) | Gap -> pad (squeeze) | Nominal force (N) |
|---|---|---|---|---|
| lid step over Q101 / Q102 | 297 | ~(20, 55) | inner 0.8 -> 1.0 mm (20 %); outer 1.4 -> 2.0 mm (30 %) | ~8 |
| lid step over Q103 / Q104 | 296 | ~(56, 55) | same | ~8 |
| L101 pedestal | 207 | ~(38, 56) | 1.0 -> 1.5 mm (33 %) | ~5 |
| L1001 pedestal (optional) | 141 | ~(181, -28) | 0.75 -> 1.0 mm (25 %) | ~4 |

Total nominal about 25 N. Worst case (40 % squeeze, x2 stiffening): about 85 N in all, about 27 N on each FET block.

The board heat model (`calcs/thermal.md` V7) counts no lid contact: these pads are margin. If the deflection check fails
at the worst-case force, the enclosure session will thin the pedestals or drop the L1001 one.

Checks owed: board deflection between posts (1.6 mm FR-4, 4 layers) at 85 N; strain at the nearest MLCCs and BGA/QFN joints
(charger U101, C1xx ceramics beside the FETs), against the MLCC flex placement rules already in the netlist notes.
