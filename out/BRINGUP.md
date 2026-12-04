# Bring-up notes (started 4 Dec 2026; the full block-by-block procedure is a Phase 7 deliverable, mega prompt 16.6)

These are the notes on file so far; `state/PLAN.md` 'Bring-up notes (day one)' and 'Bench tests owed' are the fuller lists.

## PV input (B02)
- **TP202 is PV- (PV_NEG, the drain of Q201), NOT ground.** Silkscreen beside it: 'PV-, NOT GND' (D-066). A scope or meter ground clipped to TP202
  shorts Q201 and removes the reverse-polarity protection; with a supply on J201 it can also take the supply's current through the scope ground. Clip
  probe grounds to a GND test point only. Measure PV- with a differential probe or a floating meter.
- TP201 = PV+ after F201. TP201 to GND reads the string voltage only while Q201 is on (string above about 2 V).
- Plug J201 only with the supply off or the PV isolator OFF (`state/PV_ISOLATOR.md`).
- D205 / D206 check (new, D-062): with the board unpowered, TP202 to GND and TP201 to GND must not read as a short (a failed D205 / D206 does).
