# Overnight run state, night of 1 to 2 Dec 2026

Branch: `overnight/2026-12-01` (from `main` at bd4deaa). Nothing is pushed or merged.
Re-read this file and the plan below at the start of every loop.

## Where things really are (read first)
- Repo: `~/dome-a-pcb`. Ground truth: `design/DOME_A_PCB_MEGA_PROMPT.md`. Enclosure repo `~/dome/dome_cad` is read-only for this run.
- **There is no schematic and no board yet.** `kicad/dome-a-core/` is the empty project made in Phase 0. The design is in Phase 2 (intent netlist, calcs, floorplan), before HUMAN GATE 1.
- HUMAN GATE 1 is not signed (`state/DECISIONS.md`). The ground truth forbids schematic capture and placement before that sign-off, so none is done tonight. This is the main thing Adi should know in the morning.
- Last whole-design critic (`state/CRITIC/2026-12-01_whole_design.md`): NOT FIT for Gate 1, 2 critical, 9 high. Tonight's work is closing what on that list does not need Adi.
- The overnight brief's ERC/DRC loop is kept as the regression guard on the empty project, and the real mechanical checks for this phase are `scripts/intent_check.py`, the new rule scripts and their seeded faults.
- Stop: 06:30 CST, or 12 loops, or everything left needs Adi.
- Mac has 8 GB: one heavy job at a time. Send kicad-cli stderr to /dev/null (fontconfig noise).

## Baseline (22:30, 1 Dec)
| Check | Count | File |
|---|---|---|
| kicad-cli ERC | 0 | `overnight/checks/erc_start.json` |
| kicad-cli DRC | 1 (`invalid_outline`: empty board, no outline; expected since Phase 0) | `overnight/checks/drc_start.json` |
| intent_check | PASS, 571 components, 292 nets (netlist stale against D-021, D-022, D-024) | |
| Requirements passing | 0 / 172 | `scripts/req_summary.py` |

## Plan (status: TODO / DOING / DONE / BLOCKED / NEEDS ADI)
| # | Item | Critic ref | Status |
|---|---|---|---|
| P1 | Checkers you can trust: `intent_check.py` must not write on failure; add the section 20.4 electrical rule script on the intent netlist; seeded faults must be caught | M2, L1 | TODO |
| P2 | Independent critic on `state/calcs/pack_isolation_a1.md` (owed since iteration 10) | C1 | TODO |
| P3 | Apply D-022 to block B12 (Starlink direct from battery, boost removed) as a reviewed revision on this branch; fix the J401/J431 polarity note | H1, M6 | TODO |
| P4 | Schedule re-plan with dates and a cut list in DECISIONS | H9 | TODO |
| P5 | Fallbacks section 16.4 into the netlist as a proposal: external charger landing and disable jumper, Starlink force-on, 3V3 to MCU link; TS lead protection | H4, M8 | TODO |
| P6 | Re-run calcs that D-022 made stale: thermal, idle budget, derating, gpio map, layer count text | M3 | TODO |
| P7 | Negative PV surge in daylight: calc and clamp proposal | M5 | TODO |
| P8 | D-024 pack isolation: netlist change for B03/B04, only if P2 comes back fit | C1, H6 | TODO |
| P9 | Floorplan on envelope v5 (four signal lanes at D 96, then seeded faults) | C2 | TODO (module list changes with P8; do last) |
| P10 | Rewrite `state/GATE1_SUMMARY.md`; morning report; renders | H8 | TODO |

## Needs Adi
(filled as the night goes)

## Decisions log (mine, tonight)
- N-1: No schematic capture or placement tonight. Reason: Gate 1 is unsigned and the netlist to capture is stale; drawing it would be drawing a board that will not be built (critic's words). Alternative: draw the blocks no open decision touches (MCU, always-on) as a readability sample on this branch. Not taken because the ground truth makes Gate 1 a hard stop. Adi may disagree: say so and it is the first thing done.
- N-2: Netlist block edits are made on this branch only, as proposals. `main` keeps the netlist as it was. Merging the branch is the approval. D-022 already lists the B12 change as a to-do from Adi's own decision.

## Rule changes for Adi to review
(none so far)

## UNVERIFIED values
(filled as the night goes)

## Loop log
