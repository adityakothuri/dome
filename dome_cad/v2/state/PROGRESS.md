# Progress (enclosure v2)

## Iteration 1 (28 Nov 2026)
Requirement: P0-1, P0-2, P1-1, P2-1, P2-2 (inventory, state files, dish sections, floorplan study, stack-up)
Changed: new `v2/` tree; `layout/floorplans.json`; `scripts/floorplan_study.py`
Checks: validity n/a (blocks only), interference n/a, dish fit 1.0 mm by construction, walls n/a, symmetry n/a. Baseline TEDx build re-run in a scratch copy: 96 checks, 0 failures (REPO_MAP.md)
Dims now (F4, recommended, not approved): A 222 x 195 x 37.8, kit 470 x 195 x 37.8, B past the dish sides 142 / 68, A hangs 90 below the dish, mass A / B / kit about 1.64 / 0.64 / 2.92 kg (estimates)
Coordination: PCB session (dome-a-board-78, repo ~/dome-a-pcb) gave board constraints and asked for F4 mirrored (board left, next to the MC4 bay). Agreed items are in DECISIONS.md D4, D5 and the message log summary below
- board 70 x 100 portrait, 2.5 mm standoff, 12.9 mm parts at the battery edge rising outward, tall parts in the outer third
- lid plate 9.0 mm above the board top with 2 or 3 screwed blocks down to 2.0 mm over the FETs
- battery connector on the inner long edge, near dock on the outer long edge, far dock + Starlink out on the top short edge, Pi harness + PV + signals on the bottom short edge
- 5 M3 bosses from above; 2 board-side B ports
Open risks: R1 to R6
Schedule: on time (prompt: Gate 1 on 29 to 30 Nov)
Next: P0-3 vendor drawings (running), then P2-3 connector usability audit in poses P1 to P4 on F4 and on the on-dish plan, then out/GATE_1_SUMMARY.md and stop for Adi

## Iteration 2 (28 Nov 2026)
Requirement: P0-3 vendor drawings, P2-3 connector usability audit, Gate 1 summary
Changed: `layout/ports.json`, `scripts/connector_audit.py`, `refs/connectors/`
Checks: block level only. Audit: O0 (prompt positions) fails all five connectors in P1 and the MC4 pair in P2; O4 passes all five in P1, P2a, P2b (two P3 hand-zone misses, 4 mm)
Dims now: unchanged (F4: A 222 x 195 x 37.8, kit 470 wide, hang 90)
Found: the right B pack laps the dish by 55 mm and needs up to 3.4 mm of underside relief (A is off-centre)
Open risks: R1 to R6
Schedule: Gate 1 material ready 28 Nov, one to two days ahead of the prompt
Next: STOP at HUMAN GATE 1 (`out/GATE_1_SUMMARY.md`). After approval: `pcb_envelope/` v1 to the PCB session (due 1 Dec), then Phase 3 shell CAD against the Starlink STEP
