# Bring-up notes (started 4 Dec 2026; the full block-by-block procedure is a Phase 7 deliverable, mega prompt 16.6)

These are the notes on file so far; `state/PLAN.md` 'Bring-up notes (day one)' and 'Bench tests owed' are the fuller lists.

## PV input (B02)
- **TP202 is PV- (PV_NEG, the drain of Q201), NOT ground.** Silkscreen beside it: 'PV-, NOT GND' (D-066). A scope or meter ground clipped to TP202
  shorts Q201 and removes the reverse-polarity protection; with a supply on J201 it can also take the supply's current through the scope ground. Clip
  probe grounds to a GND test point only. Measure PV- with a differential probe or a floating meter.
- TP201 = PV+ after F201. TP201 to GND reads the string voltage only while Q201 is on (string above about 2 V).
- Plug J201 only with the supply off or the PV isolator OFF (`state/PV_ISOLATOR.md`).
- D205 / D206 check (new, D-062): with the board unpowered, TP202 to GND and TP201 to GND must not read as a short (a failed D205 / D206 does).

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
