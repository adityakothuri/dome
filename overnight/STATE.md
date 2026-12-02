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
| P1 | Checkers you can trust: `intent_check.py` must not write on failure; add the section 20.4 electrical rule script on the intent netlist; seeded faults must be caught | M2, L1 | REOPENED by critic: rebuild running |
| P2 | Independent critic on `state/calcs/pack_isolation_a1.md` (owed since iteration 10) | C1 | DONE: NOT FIT; follow-up in P8 |
| P3 | Apply D-022 to block B12 (Starlink direct from battery, boost removed) as a reviewed revision on this branch; fix the J401/J431 polarity note | H1, M6 | DONE (critic running) |
| P4 | Schedule re-plan with dates and a cut list in DECISIONS | H9 | DONE (D-025, needs Adi) |
| P5 | Fallbacks section 16.4 into the netlist as a proposal: external charger landing and disable jumper, Starlink force-on, 3V3 to MCU link; TS lead protection | H4, M8 | TODO |
| P6 | Re-run calcs that D-022 made stale: thermal, idle budget, derating, gpio map, layer count text | M3 | DONE |
| P7 | Negative PV surge in daylight: calc and clamp proposal | M5 | DONE as calc; netlist change with P5 |
| P8 | D-024 pack isolation: netlist change for B03/B04, only if P2 comes back fit | C1, H6 | TODO |
| P9 | Floorplan on envelope v5 (four signal lanes at D 96, then seeded faults) | C2 | TODO (module list changes with P8; do last) |
| P10 | Rewrite `state/GATE1_SUMMARY.md`; morning report; renders | H8 | TODO |

## Needs Adi
- Starlink output connector J1201: over its derated rating at 5 A. Options are in `state/calcs/starlink_direct.md` section 4; the ones inside the rule share a part with the dock or battery headers (mix-up risk).
- Schedule re-plan and cuts: `state/DECISIONS.md` D-025.
- Dish bench test at 12 to 14.6 V and a pack-to-pack current test: need no board, decide parts.

## Decisions log (mine, tonight)
- N-1: No schematic capture or placement tonight. Reason: Gate 1 is unsigned and the netlist to capture is stale; drawing it would be drawing a board that will not be built (critic's words). Alternative: draw the blocks no open decision touches (MCU, always-on) as a readability sample on this branch. Not taken because the ground truth makes Gate 1 a hard stop. Adi may disagree: say so and it is the first thing done.
- N-3: Starlink breaker values (R1203, R1204, R1205) and R1208 are NOT changed to the 5 A settings of `starlink_direct.md`. Reason: critic H4 / H5: the tighter breaker would trip an external boost lead (the only fallback) and the dish is not bench-tested; D-026 now also allows the boost back. Alternative: the calc's 36.5 k / 499R / 5.11 k. Adi may disagree after the dish bench test.
- N-4: J1201 (Starlink output header) left as it is although 5.00 A on one 20 AWG contact is 114 % of the derated figure. No option in `starlink_direct.md` section 4 meets the 80 % rule, has a datasheet entry and cannot be mixed up with another header. Needs Adi (see Needs Adi).
- N-2: Netlist block edits are made on this branch only, as proposals. `main` keeps the netlist as it was. Merging the branch is the approval. D-022 already lists the B12 change as a to-do from Adi's own decision.

## Rule changes for Adi to review
(none so far)

## UNVERIFIED values
- R1226 0603 voltage rating at the 26 V clamp (no file).
- Copper width for TP1202 at the new current (no row in `trace_widths.md`).
- C1207, C1208 rated voltage (not written in the block).
- Genasun GV-5: nothing on file (external charger fallback).
- Lead and pack inductance (reversed-pack event): the critic's estimate 0.05 to 0.6 uH, nothing on file.

## Loop log

### Loop 1 (commit time in `git log`) P1 checkers
- Scope: `intent_check.py` stops writing on failure; new rule script with expectations kept in a separate file; worked if my own seeded faults and the critic's three missed ones are caught.
- Changed: `scripts/intent_lib.py`, `intent_check.py` (`--check`, `--dir`, writes only on PASS), `intent_rules.py` (8 rules), `intent_seed_faults.py`, `state/intent/rules.yaml`.
- Checks: ERC 0 -> 0, DRC 1 -> 1. intent_check PASS. Seeded faults 14 of 14 caught (`overnight/checks/intent_seed_faults.txt`). Rule script on the real netlist: 49 failures (40 capacitor voltage, 4 connector note text, 5 TBD values): these are findings in the design, not bugs to hide.
- Critic: running (`state/CRITIC/2026-12-02_intent_rule_checks.md`).
- Commit a76593e.

### Loop 2 (commit times in `git log`) P4 schedule, P7 negative PV surge, M6 note
- Scope: dated re-plan with cuts in DECISIONS; a calc for the daylight negative surge; dock header notes agree with nets (worked if rule R5 goes to 0).
- Changed: `state/DECISIONS.md` D-025 (proposal); `state/calcs/pv_negative_surge.{py,md}` (new: VAC pin goes to about -2 V for 0.3 to 0.6 ms on any daylight negative surge over 4.5 mC; proposal: one BAS21 across R201 so the reverse FET opens before PV+ reaches ground); `state/intent/B04_ports.yaml` J401 / J431 note text.
- Checks: ERC 0 -> 0, DRC 1 -> 1. intent_check PASS. Rule failures 49 -> 45 (R5 4 -> 0).
- Critic: to be sent with the B12 revision.
- Commits: D-025, then "negative PV surge calc".
- Running in the background: B12 revision for D-022 (worker), thermal + derating re-run (worker), two critics.

### Loop 3 P3 Starlink block for D-022; P6 calcs
- Scope: B12 matches Adi's "no boost" decision; worked if intent_check passes, rule failures do not rise and seeded faults still all caught.
- Changed: `state/intent/B12_starlink.yaml`, `_shared.yaml`, `B08_mcu.yaml` (commit 9f6831b). Components 571 -> 526, nets 292 -> 273. Breaker values left as they were (decision N-3). Calcs re-run: thermal, derating (90a2005); idle budget, GPIO map, port switch, layer count text (e14c47f).
- Checks: ERC 0 -> 0, DRC 1 -> 1. intent_check PASS. Rule failures 45 -> 44. Seeded faults 14 of 14.
- Critic: running on B12 + the PV surge calc.
- Headlines: charger FET still marginal (95 / 134 C against 130). Idle current verdict unchanged (worst case over 1 mA). Layer count: 4 layers kept, but the honest case rests on the chip makers' ground-plane guidance; no EMI number is on file.

### Critic results in so far
- `state/CRITIC/2026-12-02_intent_rule_checks.md`: NOT FIT as a gate (0 critical, 6 high). Its 37 seeded faults: 7 caught. Acted on now: a worker is rebuilding the rule script to that review (loop 4).
- `state/CRITIC/2026-12-02_pack_isolation_a1.md`: NOT FIT to apply the A1 change list (0 critical, 7 high). Acted on now: a worker is writing `pack_isolation_a2` with a complete change list for 4 and 3 packs (loop 5). P8 (netlist change) waits for that and a second review.

### Adi, 1 Dec about 23:00 (D-026)
- Boost may come back if it fits. Packs must not be ABLE to charge each other: hardware guarantee, so the ideal-diode class.
