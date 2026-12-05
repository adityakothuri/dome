# Floorplan V18 (d9b572a): short second audit, 5 Dec 2026 (pcb-critic, artifacts only)

The critic returned its report as a message, not a file. This file is that report, saved by the coordinator without changes to the findings.

**Verdict: FIT to start schematic capture now. FIT for KiCad placement on this floorplan once the enclosure accepts outline V9 in writing and M2 is ruled on.** Findings: 0 critical, 0 high, 3 medium, 4 low.

## Medium
- **M1. The `pad nets` check skips 267 of 1231 pads.** It ignores pads whose netlist pins are letter-named (A/K, D/G/S, P/N): all diodes, FETs and polarised capacitors.
  - Seeded swaps on D306 and Q305 were not caught. A J1201 swap was caught.
  - The critic's own pin-map check: DFN5/TDSON FETs are 1–3 S, 4 G, 5–8 D. SMC pad 1 is K. TO-277 (D103, D104, D107, D207) and SOT-23 (D203, D402, D432) use pad 3 = K; not checked against their datasheets.
  - Fix: map letter pins to pad numbers in the check, add a polarity seed, and verify those diode maps at capture.
- **M2. Gate-drive straight-line lengths are 18.5 / 23.3 / 19.5 / 22.1 mm** (Q101 to Q104) against a 15 mm target. TI p.71 Table 9-1: minimise HIDRV/LODRV and route each next to its SW return. This is a move inside the charger block (U101 about 8 mm toward the FET row); the lid steps, still PROVISIONAL, would move with it. Needs an owner ruling or the move before the lid steps are frozen.
- **M3. The enclosure has not accepted outline V9, S4, R5 or R6.** It is the only possible trigger for a re-floorplan. Needs written acceptance before KiCad placement.

## Low
- **L1.** The stale `NET_ALIAS {SL_OUT: SL_VIN}` makes the checks see JP1201 as a short. Drop it.
- **L2.** Stale documents:
  - HANDOFF R5 and fiducial values (fixed by the coordinator 5 Dec);
  - the `screws` row text says 6.5 mm against 7.0 mm;
  - the PNG footer still names checker v10;
  - `out/cad_V18` was untracked with no generator (now committed with `scripts/cad_package/`).
- **L3.** Outline V9 is valid only for D 84 to 95.07 mm. Its `D_range_note` still states V8's limits.
- **L4.** The fuse holders are 15.0 mm against the 15.5 mm limit, and 15.0 is a bound, not a measurement. Measure one with a fuse fitted.

## Answers
1. **Re-floorplan risk:** none from the board side. The only possible trigger is an enclosure objection (M3).
2. **Regressions since 40a0aea:** none hidden. The 6 mm limit for R112 and the test pads is not signed.
3. **The 5 FAIL rows** are KiCad- or owner-stage items. Routability at 0.15 / 0.15 mm is plausible, not proven. The flow overrun is 0.08 to 0.14 W.
4. **CAD package:** matches the layout exactly (435 boxes, outline, screws, rests, fiducials, D, J1201, tallest list), apart from the stale handoff values.

## Spot checks
screws, parts, inside, qfn post, lid steps / pedestals and rests agree with the critic's own measurement. `pad nets` is narrower than it claims (M1).

## Scores (out of 10)
| Area | Score |
|---|---|
| Electrical | 7 |
| Protection | 7 |
| Thermal | 6 |
| Manufacturability | 7 |
| Test | 7 |
| Documentation | 5 |
| Schedule | 5 |
