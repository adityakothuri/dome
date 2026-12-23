# PV isolator at the bulkhead (D-066, audit M3): specification for the owner's buy list (NOT ordered)

Why: J201 (Mini-Fit) must never be mated or unmated live (MF-RA p.1 note 9), and MC4 connectors must not be disconnected under load (Staubli
PV_MA231). The fault alarm asks a non-engineer to disconnect the string. A DC arc at 36 V / 3.4 A in a sealed box damages the contacts.

## What to buy (requirements, no product chosen: no datasheet on file)
| Requirement | Value | Why |
|---|---|---|
| Type | DC PV isolator / disconnect switch, **2-pole** (breaks PV+ and PV- together), rated for PV (IEC 60947-3 DC-PV2 or UL 508i / UL 98B class) | a floating string: both poles |
| Rated voltage | at least 60 V DC per pole (string cold Voc 51.64 V, label 52 V; hot-plug ring 59.1 V, `calcs/pv_cable.md` 2) | |
| Rated current | at least 10 A DC at the utilisation category (string Isc about 6 A, ASSUMED; 1.25 x 1.25 x Isc = 9.4 A) | |
| Breaking under load | rated to break its rated current at its rated DC voltage | the whole point |
| Mounting | panel / bulkhead mount on the box, outside or in a sealed enclosure, IP65 or better, UV-stable | tropical, outdoors |
| Terminals | 10 AWG (6 mm2) PV cable in, short 16 AWG pair on to J201 | |
| Lockable OFF position | preferred | service |

Wiring: PV cable -> isolator (both poles) -> J201. The isolator replaces nothing on the board.

## Procedure (also in `out/FIELD_SERVICE.md`)
1. Switch the PV isolator OFF. Wait 10 s.
2. Only then unplug or plug J201 or the MC4s.
3. To reconnect: plug everything first, then switch the isolator ON.
4. If there is no isolator yet: unplug only at dusk / night, or with both panels fully covered, never in sun.
