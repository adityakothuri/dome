# BZT52C5V1 (SOD-123 zener) : block B1, D105 / D108 (DNP, TS-lead protection option)

Sources: `refs/datasheets/bzt52c_diodes.pdf` (Diodes Inc. BZT52C series) and `refs/datasheets/bzt52c_jscj.pdf` (JSCJ), text with page markers in `refs/datasheets/txt/`.
Written 3 Dec 2026 (critic 2026-12-03 L3: D105 / D108 cited the 12 V part's note `bzt52c12.md`). Nothing from memory.

## Row BZT52C5V1, both makers' tables (p.2 of each)

| Item | Value | Page |
|---|---|---|
| Marking | W8 | Diodes p.2, JSCJ p.2 |
| VZ at IZT | 5.1 V nom, 4.8 min, 5.4 max | Diodes p.2, JSCJ p.2 |
| IZT | 5 mA | p.2 |
| ZZT at IZT | 60 ohm max | p.2 |
| ZZK at IZK 1.0 mA | 480 ohm max | p.2 |
| IR at VR 2.0 V | 2.0 uA max | p.2 |
| Temperature coefficient | -2.7 to +1.2 mV/C | p.2 |

The two tables agree line for line (same row values on p.2).

## Part chosen (V7, M4)

- **LCSC C19077401, BZT52C5V1, maker hongjiacheng, SOD-123, JLC "Preferred", stock 2,050,173** (live JLC lookup, 3 Dec 2026).
- The chosen maker's own datasheet is NOT ON FILE: the row above is the industry BZT52 table of two other makers. UNVERIFIED that the hongjiacheng part matches it; both parts are DNP (fitted only if the owner picks the protected TS option), so the check is owed before they are ever fitted.
- Package and pins: SOD-123, cathode band; pin order in the footprint audit (state/footprints.md), not here.
