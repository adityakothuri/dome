# Bring-up notes (started 4 Dec 2026; the full block-by-block procedure is a Phase 7 deliverable, mega prompt 16.6)

These are the notes on file so far; `state/PLAN.md` 'Bring-up notes (day one)' and 'Bench tests owed' are the fuller lists.

## PV input (B02)
- **TP202 is PV- (PV_NEG, the drain of Q201), NOT ground.** Silkscreen beside it: 'PV-, NOT GND' (D-066). A scope or meter ground clipped to TP202
  shorts Q201 and removes the reverse-polarity protection; with a supply on J201 it can also take the supply's current through the scope ground. Clip
  probe grounds to a GND test point only. Measure PV- with a differential probe or a floating meter.
- TP201 = PV+ after F201. TP201 to GND reads the string voltage only while Q201 is on (string above about 2 V).
- Plug J201 only with the supply off or the PV isolator OFF (`state/PV_ISOLATOR.md`).
- D205 / D206 check (new, D-062): with the board unpowered, TP202 to GND and TP201 to GND must not read as a short (a failed D205 / D206 does).

## Charger input (sheet 04, B1; added 8 Dec 2026, critic 2026-12-08_sch_04_charger_input_r3 L11)
- **Bench supply up current-limited and ramped, never hot-plugged at full voltage.** The rush / surge current in each of the eight
  100SXV15M input polymers (C101 to C107, C160) against the maker's rapid-charge limit (10 x 2.35 A = 23.5 A) is not analysed yet
  (RISKS, critic 2026-12-08_sch_04_charger_input_r3 H1). Until it is, set the supply current limit low and raise the voltage from 0 V.
- **Input ring check (R139 / C136 stay DNP, D-077):** one panel stand-in (22 V, 2.5 ohm) through 117 uH, VAC ramped 9 to 15 V at 4 A out
  (`state/PLAN.md` 'Bench tests owed', long cable; `calcs/long_cable_stability.md`; `calcs/dawn_start.md` 5 case 9). Watch PV_POS
  (TP201) and CHG_VIN (TP101) against GND (TP110, never TP202). Fit R139 / C136 only if a ring shows: C136 2.2 uF and
  R139 = sqrt(L / C) of the MEASURED ring.

## ICHG pin resistance check (D-068, critic 2026-12-04_D062_D067 M2): board UNPOWERED, before any battery or PV
| Measure | Lines | Expect | If not |
|---|---|---|---|
| TP118 (pin 9) to GND | all Pi lines low (no Pi) | 22.61 k +/- 0.2 % (R181 6.81 k + R114 15.8 k) | a short at the pin or R181 open: the hardware charge limit is not there. Do not power |
| TP108 (CHG_ICHG_N) to GND | all lines low | 15.8 k | a bridge on CHG_ICHG_N or a shorted switch PAIR |
| TP118 to GND | 3.3 V through 1 k on P1_CHG_EN (dock 1 line, J1001.1), then P2_CHG_EN | 6.81 k each | a dock pair open |
| TP118 to GND | 3.3 V on ICHG_A_EN (TP117) and 5 V through 100 k on TP310 and TP330 (A1 / A2 enables) | 8.44 k | the A chain open |
| TP118 to GND | 3.3 V on ICHG_A_EN only | 22.61 k | Q112 or Q113 shorted |
| Each switch pair alone | gate one FET of a pair at a time is not possible (shared gate): instead, with the line low, any reading under 22.6 k at TP118 means a pair is fully shorted | | |

## Starlink DEN hold (D-068)
With the Pi driving the dish start (CLS PWM 30 kHz, 50 %): scope TP1204 (DEN): one rising edge, never under 2.0 V until SL_SW_EN goes low; under 0.8 V
within 1 ms after it does. Then read IS at a known load: it must read load current (address #1).

## Each FET of each ICHG switch pair (D-076, midpoint pads TP119 / TP120 / TP121), board unpowered, all lines low
| Measure | Expect | A short means |
|---|---|---|
| TP119 to GND | open (> 1 M) | Q115 (lower, dock 1) shorted |
| TP108 to TP119 | open (> 1 M) | Q110 (upper, dock 1) shorted |
| TP120 to GND / TP108 to TP120 | open / open | Q116 / Q111 shorted |
| TP121 to GND | open | Q117 (lower, A pair) shorted |
| TP121 to the Q113 source side: drive TP310 alone (5 V via 100 k) with TP117 at 3.3 V, then TP330 alone | TP118 stays 22.61 k in both | Q113 or Q112 shorted (one A enable alone must not lower the pin) |
Note: midpoint readings include the FET's off leakage (nA): any reading under 1 M is a fault.
