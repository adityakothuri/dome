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
| P1 | Checkers you can trust: `intent_check.py` must not write on failure; add the section 20.4 electrical rule script on the intent netlist; seeded faults must be caught | M2, L1 | DONE twice over; third round running (loop 7) |
| P2 | Independent critic on `state/calcs/pack_isolation_a1.md` (owed since iteration 10) | C1 | DONE: NOT FIT; follow-up in P8 |
| P3 | Apply D-022 to block B12 (Starlink direct from battery, boost removed) as a reviewed revision on this branch; fix the J401/J431 polarity note | H1, M6 | DONE on branch (D-027); open: fuse coordination, bench |
| P4 | Schedule re-plan with dates and a cut list in DECISIONS | H9 | DONE (D-025, needs Adi) |
| P5 | Fallbacks section 16.4 into the netlist as a proposal: external charger landing and disable jumper, Starlink force-on, 3V3 to MCU link; TS lead protection | H4, M8 | DONE (b3d0287); Starlink force-on in loop 5 |
| P6 | Re-run calcs that D-022 made stale: thermal, idle budget, derating, gpio map, layer count text | M3 | DONE |
| P7 | Negative PV surge in daylight: calc and clamp proposal | M5 | DONE (calc rev 2; D203 in B02) |
| P8 | D-024 pack isolation: netlist change for B03/B04, only if P2 comes back fit | C1, H6 | BLOCKED: bench + Adi (see loop 6 notes) |
| P9 | Floorplan on envelope v5 (four signal lanes at D 96, then seeded faults) | C2 | BLOCKED behind P8 |
| P10 | Rewrite `state/GATE1_SUMMARY.md`; morning report; renders | H8 | DOING |

## Needs Adi
- Starlink output connector J1201: over its derated rating at 5 A. Options are in `state/calcs/starlink_direct.md` section 4; the ones inside the rule share a part with the dock or battery headers (mix-up risk).
- TS lead protection: fit it (cold cut-off -4.9 C) or leave the lead unprotected (N-6; `state/calcs/ts_lead_protection.md`).
- Starlink header shares its part with the dock ports (N-5): accept with labels, or ask for a keyed part.
- External charger fallback: only a charger with common PV- and battery- can be landed; the Genasun GV-5's arrangement is not on file.
- Pack isolation: 3 or 4 packs; must the guarantee survive one failed FET; reversed-pack exception; one bench afternoon on a BQ25756EVM (`state/calcs/pack_isolation_a2.md` section 8, `state/CRITIC/2026-12-02_pack_isolation_a2.md`).
- Main fuse: Starlink breaker maximum (10.4 A) plus the Pi exceeds the 10 A fuse's hot rating; 10 A or 15 A (D-012) and the dish bench test settle it.
- Solar-charger fallback: the GV-5 cannot take the series string (RISKS R-013).
- PV surge level: none is defined anywhere; with D203 the parts support about 30 A (10/1000 us).
- Schedule re-plan and cuts: `state/DECISIONS.md` D-025.
- Dish bench test at 12 to 14.6 V and a pack-to-pack current test: need no board, decide parts.

## Decisions log (mine, tonight)
- N-1: No schematic capture or placement tonight. Reason: Gate 1 is unsigned and the netlist to capture is stale; drawing it would be drawing a board that will not be built (critic's words). Alternative: draw the blocks no open decision touches (MCU, always-on) as a readability sample on this branch. Not taken because the ground truth makes Gate 1 a hard stop. Adi may disagree: say so and it is the first thing done.
- N-3: Starlink breaker values (R1203, R1204, R1205) and R1208 are NOT changed to the 5 A settings of `starlink_direct.md`. Reason: critic H4 / H5: the tighter breaker would trip an external boost lead (the only fallback) and the dish is not bench-tested; D-026 now also allows the boost back. Alternative: the calc's 36.5 k / 499R / 5.11 k. Adi may disagree after the dish bench test.
- N-4: J1201 (Starlink output header) left as it is although 5.00 A on one 20 AWG contact is 114 % of the derated figure. No option in `starlink_direct.md` section 4 meets the 80 % rule, has a datasheet entry and cannot be mixed up with another header. Needs Adi (see Needs Adi).
- N-5 (replaces N-3 and N-4 after critic C1): Starlink header J1201 becomes Mini-Fit Jr 2-circuit with HCS terminals on 18 AWG (option G of `starlink_direct.md` section 4), breaker set to the calc's 5 A values (36.5 k / 499R / 5.11 k). Given up: an external 30 V boost lead on this header would trip. Open for Adi: the header is the same part as the dock ports, so INT-004 (mix-up mechanically impossible) is not met; on paper a wrong plug does no harm either way.
- N-6: TS lead protection is netlisted but not fitted (R141 = 0R, D105 / D106 DNP). Fitting it needs a different TS divider and moves the cold charge cut-off to -4.9 C (hot stays 44.6 C). Alternative: fit it now. Not taken: it changes a safety threshold (PWR-006) and makes the warm-band under-charge 4 C worse. Needs Adi.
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

### Loop 4 P5 fallbacks (commit b3d0287) and critic on B12 + PV surge
- Scope: section 16.4 fallbacks into B01 / B02 / B07; worked if structural check passes and no new rule failure.
- Changed: JP701 + TP703 (3.3 V regulator isolation and bench feed); JP102 + R142 + TP112 + TP203 (charger disable link, external-charger pads); D203 (BAS21 so the PV reverse FET opens fast); TS lead protection R141 / D105 / D106 netlisted as an UNFITTED option (decision N-6). New calc `state/calcs/ts_lead_protection.md`.
- Checks: ERC 0 -> 0, DRC 1 -> 1. No structural error. Rule failures 44 -> 44. intent_check now also reports that the stored `state/intent_netlist.yaml` is stale against the blocks (new check; true since loop 3; rebuilt at the end of the night's block changes).
- Critic (`state/CRITIC/2026-12-02_b12_direct_and_pv_surge.md`): NOT FIT, 1 critical, 4 high.
  - C1: my decision N-3 was wrong. Keeping the old breaker left the Starlink output protected above its header, wire and the main fuse. Fixed in loop 5: header to Mini-Fit Jr HCS (option G), breaker 6.1 / 8.2 / 10.4 A (decision N-5).
  - H1: stale stored netlist (see above). H2: negative kick at the LM74910 output under-estimated about 100 times: calc being redone. H3: Starlink force-on jumper missing: being added. H4: PV reverse FET turns off slowly in linear mode at the clamp voltage: calc being extended (the D203 diode added tonight is the proposed cure; margin when hot is thin).
- Running: B12 round 2 (worker), kick and PV calcs (worker), rule-script rebuild (worker), pack isolation a2 (worker).

### Loop 5 checks rebuilt (aaecae7), Starlink round 2 (8ba288c), stored netlist rebuilt
- Scope: close the rule-check review; close critic C1 / H3 on the Starlink block. Worked if the reviewer's 37 seeds are caught and the breaker sits under header, wire and fuse.
- Changed: 13 rules, 25 set-points, 17 connectors, KiCad netlist loader, `scripts/netlist_diff.py`; B12: Mini-Fit HCS header, 5 A breaker set, force-on jumper JP1203 + R1228 (D-027). Ratings written on C1012, C1303, C1313.
- Checks: ERC 0 -> 0, DRC 1 -> 1. intent_check PASS (538 components). Seeded faults 69 of 69. Rule failures 30 -> 27 (20 design, 7 data), none hidden.

### Loop 6 surge calcs (starlink_kick new, pv_negative_surge rev 2), Starlink clamp moved (7946c57), pack isolation a2 (7ab88cb), GATE1_SUMMARY rewritten
- Checks: ERC 0 -> 0, DRC 1 -> 1. intent_check PASS (543 components, 278 nets). Rule failures 27 -> 27.
- Neither surge case is shown to hold on paper to the full level; both have a bench test written.

### Critic results, second round
- `2026-12-02_fallbacks_b12r2_checks.md`: NOT FIT, 1 critical, 4 high.
  - C1: the external-charger pads would put the PV string across the battery with a Genasun GV-5 (common positive, 27 V max). Acted on: STOP note on TP203 / TP112, RISKS R-013 (8cdbcbe). The fallback itself needs Adi.
  - H1: Starlink breaker maximum plus the Pi can exceed the 10 A main fuse when hot. NOT fixed: needs the dish bench test and the fuse ruling (10 A or 15 A). Logged in Needs Adi.
  - H2: three identical Mini-Fit 2-circuit headers (INT-004). Needs Adi (D-027).
  - H3, H4: the diff ignores DNP by default; rules do not cover the new fallback parts (13 of 18 new seeds missed). Being fixed now (loop 7).
- `2026-12-02_pack_isolation_a2.md`: NOT FIT for capture, 0 critical, 8 high. Agrees with a2's own status. New: the guarantee does not survive one shorted diode FET; a wing in cut-off cannot be recovered by the board; charge-diode open joint reaches 176 to 216 C on the datasheet maximum.
- P8 is BLOCKED: tried a1 (critic: 7 high), a2 (critic: 8 high). What it needs is not paper: one bench afternoon on a BQ25756EVM, Adi's rulings (3 or 4 packs, single-fault question, reversed-pack exception), and a packed layout.
- P9 (floorplan) is BLOCKED behind P8: the module list and area change with it (plus 1,774 to 4,100 mm2).

### Disagreements with the critic
- None on substance. One on process: the rule-check review called the first script's 14 of 14 "not the 20.5 test"; agreed, and the 20.5 ten-fault test on the schematic is still owed after capture. The rebuilt script is a Phase 2 gate only.
- Capacitor rule: the critic says holding the 26 V clamp level against the 50 % rule was an artefact for 13 bus ceramics. I kept both readings visible instead of choosing; Adi or the reviewing engineer decides which reading of section 16.1 applies.

### Loop 7 checks round 3 (diff, fallback rules), loop 8 sourced values into B08 + trace widths + six requirements, loop 9 protection coordination calc
- Checks at the end: ERC 0, DRC 1 (unchanged all night; the KiCad project is still the empty Phase 0 project). intent_check PASS (542 components, 278 nets). Seeded faults 87 of 87. Rule failures 36 (32 design, 4 data), all listed in `overnight/checks/intent_rules_final.txt`.
- `state/calcs/protection_coordination.md` (new): 30 of 62 coordination rows fail. Not reviewed by a critic. Loop 8's B08 values not reviewed by a critic either.

## STOPPED (00:15, 2 Dec): every remaining item is BLOCKED or needs Adi
- BLOCKED: P8 pack isolation into the netlist (bench + rulings), P9 floorplan (behind P8).
- NEEDS ADI: list above and `overnight/MORNING_REPORT.md` section 4.
- Not attempted on purpose: schematic capture and placement (Gate 1 unsigned).
- First thing next session: `state/PROGRESS.md` iteration 11, "Next".

## After the stop (2 Dec, morning): message from the enclosure session
Recorded as `state/CAD_SYNC.md` exchange 74. Outline v5 unchanged (re-generated and compared); lid is 0.6 mm higher (part room 17.1 mm); new wall bosses are outside the outline. One stale input found: `thermal.py` uses 15.5 mm for the lid height; to be re-run from the envelope file with the heat work. No design file changed.
