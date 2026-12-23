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
- 3 Dec 2026, round 26 (floorplan V14): screw-post reach. SCREW_REACH = 45 mm (scripts/floorplan_pack.py, BOARD_SHAPE_REQUIREMENTS.md section 5) was the board side's own over-strict rule. Owner relaxed it: 4 to 6 posts (one per leg foot, top corners, one beside the plug row), no posts added to meet 45 mm. The checker constant is NOT edited, so `reach` FAILS by design: V14 D89 with 5 posts reaches 71.8 mm (furthest point Xb 184, Yb 7, lower left strip). Justification: 1.6 mm FR4 carried by the posts plus the 3 rests, posts kept beside the plug row (S13) and at each leg foot within 25 mm of J201 / J1001 to take plug insertion force.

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

## Rule changes for Adi to review (2 Dec, V4)

Not committed by the worker; nothing here is approved. Every row of `state/intent/rules.yaml` that was added, renamed or removed on 2 Dec after the V4 netlist commit (a3eab89), one line each. The list is generated from the two versions of the file (a3eab89 against the working tree), so it is complete by construction. Rows added that day carry "V4" in their source text in the file.

Counts: 23 rows removed, 14 renamed or changed, 185 added. Rule failures 80 -> 42 (design 54 -> 37, data 4 -> 5, entry 22 -> 0). Seeded faults 87 of 87 -> 126 of 126 (39 new lines for 32 new faults on the V4 circuit; 10 blind spots, 1 new). Outputs: `overnight/checks/intent_rules_v4b.txt`, `overnight/checks/intent_seed_faults_v4b.txt`.

Read these first:

1. **Two existing rows changed in what they check, not only in a name** (`rail_sources`, R15): "battery bus from the battery A header" and "bank node from the battery A header" had `via: [Q301, Q302]` and now have `via: [Q301, Q302, Q305, Q306]`. Reason: the change list re-nets Q302.D to PK_A1 and puts the discharge diodes between PK_A1 and BAT_BANK (`pack_isolation_a2.md` 1.1, 1.3). The row still fails without the fuse, the stage FETs or both diodes. Revert the two `via` lists if you read this as widening; the rows then fail again (2 lines).
2. **Left failing on purpose, no exception written** (5 lines): R15 "battery bus from the charger output" (the charger is no longer on VBAT_SYS; PWR-004 / PWR-005 wording, critic H3); R12 Q401.D = U401.5 and Q431.D = U431.5 (dock controller supply moved to the port side: critic M3, H4, `port_switch.md` not re-derived); R11 D403, D433 (Schottky across the port-side FET; typed levels 26.0 against 24.4 V). Each needs your ruling, not a table edit.
3. **Anchors renamed** (same check, other pin names): R1 INA228 (bank end named by Q305.D, system end by Q601.D; were Q302.D, JP101.2); R17 TP112 (now TP112.1 = JP101.2 = D107.K = CHG_BUS; was = R501.2 on VBAT_SYS); R4 node HUB_RB_ENF -> HUB1_RB_ENF; R5 J301 net names.
4. **New rule R23 (pack isolation, D-026 item 2)** in `scripts/intent_rules.py`, table `pack_isolation`: from each pack's + terminal the walk follows every fitted conducting part (links, fuses, inductors, resistors of any value, every FET and transistor both ways, diodes forward); a listed ideal diode conducts source to drain only, and only if its LM74700 is wired to it as its pin table says. Reaching another pack's + terminal is a FAIL. As built: 12 ordered pack pairs, no path, 12 of 12 ideal diodes confirmed. It does not model a failed part (critic H1) or leakage.
5. **Two small extensions of existing rules in the script**, used only by the new rows: R9 `caps` + `min_uF` (the capacitor the change list names at each controller pin must be there and reach the datasheet minimum), R12 `min_uF` on a `between` capacitor (VCAP, 0.1 uF) and `max_ohm` on the EN feeds (10 k).
6. **Removed rows** are only rows of parts that left the netlist with B13 (spare outputs, D-028 item 3d: my pick, not your answer) and B16 (env port, D-028 item 2).

### REMOVED (23 rows)

- `mcu_enable_nets` SP1_EN (net: SP1_EN, off_below: 0.8, pin_source_uA: 10). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `mcu_enable_nets` SP2_EN (net: SP2_EN, off_below: 0.8, pin_source_uA: 10). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `mcu_enable_nets` ENV_EN (net: ENV_EN, off_below: 0.66). Why: part / net no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `enable_pins` U1301.13 (pin: U1301.13, mode: off_low, off_below: 0.8, pin_source_uA: 10). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `enable_pins` U1302.13 (pin: U1302.13, mode: off_low, off_below: 0.8, pin_source_uA: 10). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `enable_pins` U1601.3 (pin: U1601.3, mode: off_low, off_below: 0.66). Why: part / net no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `i2c.bus_A.devices` U1602 (sda: 5, scl: 6, role: isolator). Why: part no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `i2c` bus env_cable (whole bus: lines ['ENV_SDA', 'ENV_SDA_SW'] / ['ENV_SCL', 'ENV_SCL_SW'], devices ['U1602'], others ['J1601', 'D1601']). Why: part / net no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `setpoints` 'spare output 1 current limit (TPS16630 ILIM), nominal' (unit: A, legs: {"rilim": {"r": ["R1301"], "from": "U1301.11", "to": "GND"}}, expr: 18 / (rilim / 1000), exp...). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `setpoints` 'spare output 2 current limit (TPS16630 ILIM), nominal' (unit: A, legs: {"rilim": {"r": ["R1311"], "from": "U1302.11", "to": "GND"}}, expr: 18 / (rilim / 1000), exp...). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `setpoints` 'env port current limit (TPS2553), nominal' (unit: A, legs: {"rilim": {"r": ["R1601"], "from": "U1601.5", "to": "GND"}}, expr: 23950 / (rilim / 1000) **...). Why: part / net no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `connectors` J1301 (pins: {"1": "GND", "2": "SP1_OUT"}). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `connectors` J1302 (pins: {"1": "GND", "2": "SP2_OUT"}). Why: part / net no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `connectors` J1601 (pins: {"1": "GND", "2": "ENV_3V3", "3": "ENV_SDA", "4": "ENV_SCL"}). Why: part / net no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `supply_pins` U1301 (pins: [1, 2, 3, 6]). Why: part no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `supply_pins` U1302 (pins: [1, 2, 3, 6]). Why: part no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `supply_pins` U1303 (pins: [8]). Why: part no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `supply_pins` U1601 (pins: [1]). Why: part no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `no_supply_pin` U1602 (). Why: part no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `connector_ratings` J1301 (part: 43045-0200, amps: 7.0). Why: part no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `connector_ratings` J1302 (part: 43045-0200, amps: 7.0). Why: part no longer in the netlist: B13 spare outputs cut (D-028 item 3d, agent's pick per D-025, flagged for Adi)
- `connector_ratings` J1601 (part: BM04B-GHS-TBT, amps: 1.0). Why: part no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)
- `not_covered` text line 'I2C addresses of the off-board env sensors (BME688, SHTC3: NOT VERIFIED in calcs/i2c_map.md, no d...'. Why: part / net no longer in the netlist: B16 outside sensor port cut (D-028 item 2, Adi)

### RENAMED / CHANGED (14 rows)

- `sense_pairs` INA228 bank shunt: neg_end_has: JP101.2 -> Q601.D; pos_end_has: Q302.D -> Q305.D. Why: V4, 2 Dec 2026, anchors renamed only: the bank end was named by Q302.D and the system end by JP101.2; the change list moves both pins off these nets (Q302.D to PK_A1, JP101.2 to CHG_BUS) and leaves R501 where it is, BAT_BANK to VBAT_SYS (calcs/pack_isolation_a2.md 1.1 third bullet, 1.3). Bank end now named by Q305.D (drain of...
- `setpoints` 'battery A stage: pack voltage needed to enable (LM74502 EN/UVLO rising, through the plug loop)': legs: {"ra": {"r": ["R305"], "from": "U301.5", "to": "J301.2"}, "rb": {"r": ["R308"], "from": "J301.4", "to": "HUB_RB_ENF"}, "rc": {"r": ["R309"], "from": "HUB_RB_ENF", "to": "GND"}} -> {"ra": {"r": ["R305"], "from": "U301.5", "to": "J301.2"}, "rb": {"r": ["R308"], "from": "J301.4", "to": "HUB1_RB_ENF"}, "rc": {"r": ["R309"], "from": "HUB1_RB_ENF", "to": "GND"}}. Why: V4, 2 Dec 2026: node renamed HUB_RB_ENF -> HUB1_RB_ENF (calcs/pack_isolation_a2.md 1.3: rename of two_pack_a.md section 6)
- `connectors` J301: pins: {"1": "GND", "2": "HUB_PRES_A", "3": "BATA_P", "4": "HUB_PRES_B"} -> {"1": "GND", "2": "HUB1_PRES_A", "3": "BATA1_P", "4": "HUB1_PRES_B"}. Why: V4, 2 Dec 2026: net names only, HUB_PRES_ -> HUB1_PRES_, BATA_P -> BATA1_P (calcs/pack_isolation_a2.md 1.3: rename of two_pack_a.md section 6)
- `intended_links` JP101: text: 'charger output isolation link, CHG_BAT to VBAT_SYS (REL-006; DECISIONS D-016 F7)' -> 'charger output isolation link, CHG_BAT to CHG_BUS (REL-006; DECISIONS D-016 F7). V4, 2 ...'. Why: V4, 2 Dec 2026: text only, was 'CHG_BAT to VBAT_SYS' (calcs/pack_isolation_a2.md 1.3: JP101.2 VBAT_SYS -> CHG_BUS)
- `intended_links` R401: text: 'port 1 current shunt, BAT_BANK to P1_SH (calcs/port_switch.md)' -> 'port 1 current shunt, P1_PK to P1_SH (calcs/port_switch.md). V4, 2 Dec 2026: text only,...'. Why: V4, 2 Dec 2026: text only, was 'BAT_BANK to P1_SH' (calcs/pack_isolation_a2.md 1.3: R401.1 BAT_BANK -> P1_PK)
- `intended_links` R431: text: 'port 2 current shunt, BAT_BANK to P2_SH (calcs/port_switch.md)' -> 'port 2 current shunt, P2_PK to P2_SH (calcs/port_switch.md). V4, 2 Dec 2026: text only,...'. Why: V4, 2 Dec 2026: text only, was 'BAT_BANK to P2_SH' (calcs/pack_isolation_a2.md 1.3: R431.1 BAT_BANK -> P2_PK)
- `intended_links` F301: text: 'battery fuse, BATA_P to BATA_F (calcs/battery_input_stage.md)' -> 'battery fuse, BATA1_P to BATA1_F (calcs/battery_input_stage.md). V4, 2 Dec 2026: text o...'. Why: V4, 2 Dec 2026: text only, nets renamed BATA_ -> BATA1_
- `rail_sources` 'battery bus from the battery A header': via: ["Q301", "Q302"] -> ["Q301", "Q302", "Q305", "Q306"]. Why: calcs/battery_input_stage.md line 50: J301 circuit 3 -> F301 -> BATA_F -> Q301 -> HUB_RB_SRC -> Q302; then PK_A1 -> discharge diodes Q305 / Q306 -> BAT_BANK; then the bank shunt R501 (ina228.md; intended_links). V4, 2 Dec 2026, via CHANGED from [Q301, Q302]: the change list re-nets Q302.D from BAT_BANK to PK_A1 and puts the d...
- `rail_sources` 'bank node from the battery A header': via: ["Q301", "Q302"] -> ["Q301", "Q302", "Q305", "Q306"]. Why: V4, 2 Dec 2026, via CHANGED from [Q301, Q302]: the change list re-nets Q302.D from BAT_BANK to PK_A1 and puts the discharge diodes Q305 / Q306 (source PK_A1, drain BAT_BANK) between the pack node and the bank (calcs/pack_isolation_a2.md 1.3 B03 'Re-netted: Q302.D BAT_BANK -> PK_A1'; 1.1 diagram), so the path of this row now r...
- `fallback_wiring` 'external-charger battery pads TP112 on the bus side of JP101 (STOP note, critic C1)' -> 'external-charger battery pads TP112 on the charger rail CHG_BUS, battery side of JP101 (STOP note, critic C1)': same: ["TP112.1", "JP101.2", "R501.2"] -> ["TP112.1", "JP101.2", "D107.K", "CHG_BUS"]. Why: V4, 2 Dec 2026, renamed: was 'on the bus side of JP101', same: [TP112.1, JP101.2, R501.2] with the role text 'pad 1 = VBAT_SYS'. calcs/pack_isolation_a2.md 1.3 (TP112.1 VBAT_SYS -> CHG_BUS) and 4.3 (under V4 a pad on VBAT_SYS would not charge anything; on CHG_BUS a reversed source is caught by D107, hence D107.K in the row). The pad must NOT be on VBAT_SYS any more
- `not_covered` text line 'Connector current for J201 (PV, 39-30-1060: no line for HCS 16 AWG in a 6-circuit housing was fou...' -> 'Connector current for J201 (PV, 39-30-1060: no line for HCS 16 AWG in a 6-circuit housing was fou...'. Why: words about parts that are gone (TPS16630, env cable) dropped, or J321 added beside J301; nothing was moved into the checked set or out of it
- `not_covered` text line 'Timing parts other than C1205: LM74910 Cdvdt C1206, TPS56837 soft start, LM5163 RON R702, TPS1663...' -> 'Timing parts other than C1205: LM74910 Cdvdt C1206, TPS56837 soft start, LM5163 RON R702'. Why: words about parts that are gone (TPS16630, env cable) dropped, or J321 added beside J301; nothing was moved into the checked set or out of it
- `not_covered` text line 'I2C pull-up value range on the env cable segment and on the Pi link (no sourced limit read; only ...' -> 'I2C pull-up value range on the Pi link (no sourced limit read; only bus A and the ID bus have one)'. Why: words about parts that are gone (TPS16630, env cable) dropped, or J321 added beside J301; nothing was moved into the checked set or out of it
- `not_covered` text line 'TPS56837 MODE resistor R1001 and soft-start capacitor; LM5163 RON resistor R702; LM74910 CTMR, IM...' -> 'TPS56837 MODE resistor R1001 and soft-start capacitor; LM5163 RON resistor R702; LM74910 CTMR, IM...'. Why: words about parts that are gone (TPS16630, env cable) dropped, or J321 added beside J301; nothing was moved into the checked set or out of it

### ADDED (185 rows)

- `rails` CHG_BUS (v: 26.0). Why: V4, 2 Dec 2026: calcs/pack_isolation_a2.md 1.3 (B01 fragment, CHG_BUS net line); state/intent/_shared.yaml CHG_BUS
- `rails` PK_A1 (v: 26.0). Why: V4, 2 Dec 2026: calcs/pack_isolation_a2.md 1.3; state/intent/_shared.yaml PK_A1
- `rails` PK_A2 (v: 26.0). Why: V4, 2 Dec 2026: calcs/pack_isolation_a2.md 1.3 (stage 2 = stage 1 with PK_A2); B03_hub.yaml PK_A2
- `rails` P1_PK (v: 26.0). Why: V4, 2 Dec 2026: calcs/pack_isolation_a2.md 1.3 (B04 fragment); B04_ports.yaml P1_PK
- `rails` P2_PK (v: 26.0). Why: V4, 2 Dec 2026: calcs/pack_isolation_a2.md 1.3 (B04 fragment); B04_ports.yaml P2_PK
- `enable_pins` U321.1 (pin: U321.1, mode: off_low, off_below: 1.027). Why: V4, 2 Dec 2026: copy of the U301.1 row for the second A stage (calcs/pack_isolation_a2.md 1.3 stage-2 table: U321 = copy of U301). lm74502.md row 1 (p.3), p.5; DECISIONS D-017
- `setpoints` 'battery A2 stage: pack voltage needed to enable (LM74502 EN/UVLO rising, through the plug loop)' (unit: V, legs: {"ra": {"r": ["R325"], "from": "U321.5", "to": "J321.2"}, "rb": {"r": ["R328"], "from": "J321.4", "to": "HUB2_RB_ENF"}, "rc": {"r": ...). Why: V4, 2 Dec 2026: copy of the battery A stage entry for the second A stage (calcs/pack_isolation_a2.md 1.3 stage-2 table: R325, R328, R329 = copies of R305, R308, R309, 220 k each; nets HUB2_). lm74502.md: EN/UVLO rising 1.16 / 1.24 / 1.32 V (p.5), UVLO by di...
- `connectors` J321 (pins: {"1": "GND", "2": "HUB2_PRES_A", "3": "BATA2_P", "4": "HUB2_PRES_B"}). Why: V4, 2 Dec 2026: second A header = J301 with reference + 20 and nets BATA2_ / HUB2_ (calcs/pack_isolation_a2.md 1.3 stage-2 table: J321 copy of J301, Molex 39-30-1040). Circuit order as J301: calcs/battery_input_stage.md pin table lines 82 to 85; DECISIONS D...
- `supply_pins` U321 (pins: [5]). Why: V4, 2 Dec 2026: copy of U301 (calcs/pack_isolation_a2.md 1.3 stage-2 table). lm74502.md pin table row 5 VS (p.3)
- `supply_pins` U302 (pins: [6, 4], caps: {"6": ["C309"], "4": ["C310"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: lm74700-q1.md section 2b (DBV, Table 5-1 p.3) rows 6 ANODE ('input power'; >= 22 nF external capacitance, p.5, p.17) and 4 CATHODE (>= 0.1 uF, p.5, p.17); calcs/pack_isolation_a2.md 1.2 pin table; the capacitor named per pin is the one whose...
- `supply_pins` U303 (pins: [6, 4], caps: {"6": ["C309"], "4": ["C310"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C309 on ANODE, C310 on CATHODE
- `supply_pins` U304 (pins: [6, 4], caps: {"6": ["C311"], "4": ["C309"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C311 on ANODE, C309 on CATHODE
- `supply_pins` U322 (pins: [6, 4], caps: {"6": ["C329"], "4": ["C330"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C329 on ANODE, C330 on CATHODE
- `supply_pins` U323 (pins: [6, 4], caps: {"6": ["C329"], "4": ["C330"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C329 on ANODE, C330 on CATHODE
- `supply_pins` U324 (pins: [6, 4], caps: {"6": ["C331"], "4": ["C329"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C331 on ANODE, C329 on CATHODE
- `supply_pins` U405 (pins: [6, 4], caps: {"6": ["C413"], "4": ["C414"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C413 on ANODE, C414 on CATHODE
- `supply_pins` U406 (pins: [6, 4], caps: {"6": ["C413"], "4": ["C414"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C413 on ANODE, C414 on CATHODE
- `supply_pins` U407 (pins: [6, 4], caps: {"6": ["C415"], "4": ["C413"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C415 on ANODE, C413 on CATHODE
- `supply_pins` U435 (pins: [6, 4], caps: {"6": ["C443"], "4": ["C444"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C443 on ANODE, C444 on CATHODE
- `supply_pins` U436 (pins: [6, 4], caps: {"6": ["C443"], "4": ["C444"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C443 on ANODE, C444 on CATHODE
- `supply_pins` U437 (pins: [6, 4], caps: {"6": ["C445"], "4": ["C443"]}, min_uF: {"6": 0.022, "4": 0.1}). Why: V4, 2 Dec 2026: as U302; C445 on ANODE, C443 on CATHODE
- `intended_links` F321. Why: V4, 2 Dec 2026: battery A2 fuse, BATA2_P to BATA2_F: copy of F301 for the second A stage (calcs/pack_isolation_a2.md 1.3 stage-2 table)
- `intended_links` JP103. Why: V4, 2 Dec 2026: fallback level A link, CHG_BUS to PK_A1, across the charge diode of A1, NOT FITTED (calcs/pack_isolation_a2.md 1.3 B01 fragment, 4.2 level A). Fitted, it lets pack A1 charge the others: D-026 broken in one direction
- `intended_links` JP104. Why: V4, 2 Dec 2026: fallback level B link, CHG_BUS to VBAT_SYS, NOT FITTED (calcs/pack_isolation_a2.md 1.3 B01 fragment, 4.2 level B)
- `intended_links` JP302. Why: V4, 2 Dec 2026: fallback level B link across the discharge pair of A1, PK_A1 to BAT_BANK, NOT FITTED (calcs/pack_isolation_a2.md 1.3 B03 fragment, 4.2 level B)
- `intended_links` JP322. Why: V4, 2 Dec 2026: as JP302 for A2, PK_A2 to BAT_BANK, NOT FITTED
- `intended_links` JP401. Why: V4, 2 Dec 2026: as JP302 for dock 1, P1_PK to BAT_BANK, NOT FITTED (calcs/pack_isolation_a2.md 1.3 B04 fragment, 4.2 level B)
- `intended_links` JP431. Why: V4, 2 Dec 2026: as JP401 for dock 2, P2_PK to BAT_BANK, NOT FITTED
- `relations` same ["Q321.D", "U321.5"] (same: ["Q321.D", "U321.5"]). Why: V4, 2 Dec 2026: copy of the Q301.D row. lm74502.md line 149 (Figure 9-1 p.14): VIN to Q1 drain and to VS
- `relations` same ["Q321.S", "Q322.S", "U321.8"] (same: ["Q321.S", "Q322.S", "U321.8"]). Why: V4, 2 Dec 2026: copy of the Q301.S row. lm74502.md line 149: Q1 and Q2 sources joined at the SRC pin
- `relations` same ["Q321.G", "Q322.G", "U321.6"] (same: ["Q321.G", "Q322.G", "U321.6"]). Why: V4, 2 Dec 2026: copy of the Q301.G row. lm74502.md line 149: GATE to both gates
- `relations` same ["Q305.S", "U302.6", "PK_A1"] (same: ["Q305.S", "U302.6", "PK_A1"]). Why: V4, 2 Dec 2026: A1 discharge a diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = PK_A1
- `relations` same ["Q305.D", "U302.4", "BAT_BANK"] (same: ["Q305.D", "U302.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: A1 discharge a diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q305.G", "U302.5"] (same: ["Q305.G", "U302.5"]). Why: V4, 2 Dec 2026: A1 discharge a diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C306 a U302.1 b U302.6 (between: C306, a: U302.1, b: U302.6, min_uF: 0.1). Why: V4, 2 Dec 2026: A1 discharge a diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U302.3", "VLOAD"] (via_r: ["U302.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: A1 discharge a diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R314; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q306.S", "U303.6", "PK_A1"] (same: ["Q306.S", "U303.6", "PK_A1"]). Why: V4, 2 Dec 2026: A1 discharge b diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = PK_A1
- `relations` same ["Q306.D", "U303.4", "BAT_BANK"] (same: ["Q306.D", "U303.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: A1 discharge b diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q306.G", "U303.5"] (same: ["Q306.G", "U303.5"]). Why: V4, 2 Dec 2026: A1 discharge b diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C307 a U303.1 b U303.6 (between: C307, a: U303.1, b: U303.6, min_uF: 0.1). Why: V4, 2 Dec 2026: A1 discharge b diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U303.3", "VLOAD"] (via_r: ["U303.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: A1 discharge b diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R315; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q307.S", "U304.6", "CHG_BUS"] (same: ["Q307.S", "U304.6", "CHG_BUS"]). Why: V4, 2 Dec 2026: A1 charge diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = CHG_BUS
- `relations` same ["Q307.D", "U304.4", "PK_A1"] (same: ["Q307.D", "U304.4", "PK_A1"]). Why: V4, 2 Dec 2026: A1 charge diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = PK_A1
- `relations` same ["Q307.G", "U304.5"] (same: ["Q307.G", "U304.5"]). Why: V4, 2 Dec 2026: A1 charge diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C308 a U304.1 b U304.6 (between: C308, a: U304.1, b: U304.6, min_uF: 0.1). Why: V4, 2 Dec 2026: A1 charge diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U304.3", "CHG_BUS"] (via_r: ["U304.3", "CHG_BUS"], max_ohm: 10000). Why: V4, 2 Dec 2026: A1 charge diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from CHG_BUS through its own 10 k (R316; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q325.S", "U322.6", "PK_A2"] (same: ["Q325.S", "U322.6", "PK_A2"]). Why: V4, 2 Dec 2026: A2 discharge a diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = PK_A2
- `relations` same ["Q325.D", "U322.4", "BAT_BANK"] (same: ["Q325.D", "U322.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: A2 discharge a diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q325.G", "U322.5"] (same: ["Q325.G", "U322.5"]). Why: V4, 2 Dec 2026: A2 discharge a diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C326 a U322.1 b U322.6 (between: C326, a: U322.1, b: U322.6, min_uF: 0.1). Why: V4, 2 Dec 2026: A2 discharge a diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U322.3", "VLOAD"] (via_r: ["U322.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: A2 discharge a diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R334; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q326.S", "U323.6", "PK_A2"] (same: ["Q326.S", "U323.6", "PK_A2"]). Why: V4, 2 Dec 2026: A2 discharge b diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = PK_A2
- `relations` same ["Q326.D", "U323.4", "BAT_BANK"] (same: ["Q326.D", "U323.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: A2 discharge b diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q326.G", "U323.5"] (same: ["Q326.G", "U323.5"]). Why: V4, 2 Dec 2026: A2 discharge b diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C327 a U323.1 b U323.6 (between: C327, a: U323.1, b: U323.6, min_uF: 0.1). Why: V4, 2 Dec 2026: A2 discharge b diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U323.3", "VLOAD"] (via_r: ["U323.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: A2 discharge b diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R335; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q327.S", "U324.6", "CHG_BUS"] (same: ["Q327.S", "U324.6", "CHG_BUS"]). Why: V4, 2 Dec 2026: A2 charge diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = CHG_BUS
- `relations` same ["Q327.D", "U324.4", "PK_A2"] (same: ["Q327.D", "U324.4", "PK_A2"]). Why: V4, 2 Dec 2026: A2 charge diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = PK_A2
- `relations` same ["Q327.G", "U324.5"] (same: ["Q327.G", "U324.5"]). Why: V4, 2 Dec 2026: A2 charge diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C328 a U324.1 b U324.6 (between: C328, a: U324.1, b: U324.6, min_uF: 0.1). Why: V4, 2 Dec 2026: A2 charge diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U324.3", "CHG_BUS"] (via_r: ["U324.3", "CHG_BUS"], max_ohm: 10000). Why: V4, 2 Dec 2026: A2 charge diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from CHG_BUS through its own 10 k (R336; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q403.S", "U405.6", "P1_PK"] (same: ["Q403.S", "U405.6", "P1_PK"]). Why: V4, 2 Dec 2026: dock 1 discharge a diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = P1_PK
- `relations` same ["Q403.D", "U405.4", "BAT_BANK"] (same: ["Q403.D", "U405.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: dock 1 discharge a diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q403.G", "U405.5"] (same: ["Q403.G", "U405.5"]). Why: V4, 2 Dec 2026: dock 1 discharge a diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C410 a U405.1 b U405.6 (between: C410, a: U405.1, b: U405.6, min_uF: 0.1). Why: V4, 2 Dec 2026: dock 1 discharge a diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U405.3", "VLOAD"] (via_r: ["U405.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: dock 1 discharge a diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R421; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q404.S", "U406.6", "P1_PK"] (same: ["Q404.S", "U406.6", "P1_PK"]). Why: V4, 2 Dec 2026: dock 1 discharge b diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = P1_PK
- `relations` same ["Q404.D", "U406.4", "BAT_BANK"] (same: ["Q404.D", "U406.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: dock 1 discharge b diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q404.G", "U406.5"] (same: ["Q404.G", "U406.5"]). Why: V4, 2 Dec 2026: dock 1 discharge b diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C411 a U406.1 b U406.6 (between: C411, a: U406.1, b: U406.6, min_uF: 0.1). Why: V4, 2 Dec 2026: dock 1 discharge b diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U406.3", "VLOAD"] (via_r: ["U406.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: dock 1 discharge b diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R422; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q405.S", "U407.6", "CHG_BUS"] (same: ["Q405.S", "U407.6", "CHG_BUS"]). Why: V4, 2 Dec 2026: dock 1 charge diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = CHG_BUS
- `relations` same ["Q405.D", "U407.4", "P1_PK"] (same: ["Q405.D", "U407.4", "P1_PK"]). Why: V4, 2 Dec 2026: dock 1 charge diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = P1_PK
- `relations` same ["Q405.G", "U407.5"] (same: ["Q405.G", "U407.5"]). Why: V4, 2 Dec 2026: dock 1 charge diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C412 a U407.1 b U407.6 (between: C412, a: U407.1, b: U407.6, min_uF: 0.1). Why: V4, 2 Dec 2026: dock 1 charge diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U407.3", "CHG_BUS"] (via_r: ["U407.3", "CHG_BUS"], max_ohm: 10000). Why: V4, 2 Dec 2026: dock 1 charge diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from CHG_BUS through its own 10 k (R423; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q433.S", "U435.6", "P2_PK"] (same: ["Q433.S", "U435.6", "P2_PK"]). Why: V4, 2 Dec 2026: dock 2 discharge a diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = P2_PK
- `relations` same ["Q433.D", "U435.4", "BAT_BANK"] (same: ["Q433.D", "U435.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: dock 2 discharge a diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q433.G", "U435.5"] (same: ["Q433.G", "U435.5"]). Why: V4, 2 Dec 2026: dock 2 discharge a diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C440 a U435.1 b U435.6 (between: C440, a: U435.1, b: U435.6, min_uF: 0.1). Why: V4, 2 Dec 2026: dock 2 discharge a diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U435.3", "VLOAD"] (via_r: ["U435.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: dock 2 discharge a diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R451; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q434.S", "U436.6", "P2_PK"] (same: ["Q434.S", "U436.6", "P2_PK"]). Why: V4, 2 Dec 2026: dock 2 discharge b diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = P2_PK
- `relations` same ["Q434.D", "U436.4", "BAT_BANK"] (same: ["Q434.D", "U436.4", "BAT_BANK"]). Why: V4, 2 Dec 2026: dock 2 discharge b diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = BAT_BANK
- `relations` same ["Q434.G", "U436.5"] (same: ["Q434.G", "U436.5"]). Why: V4, 2 Dec 2026: dock 2 discharge b diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C441 a U436.1 b U436.6 (between: C441, a: U436.1, b: U436.6, min_uF: 0.1). Why: V4, 2 Dec 2026: dock 2 discharge b diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U436.3", "VLOAD"] (via_r: ["U436.3", "VLOAD"], max_ohm: 10000). Why: V4, 2 Dec 2026: dock 2 discharge b diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from VLOAD through its own 10 k (R452; calcs/pack_isolation_a2.md 1.2 first bullet)
- `relations` same ["Q435.S", "U437.6", "CHG_BUS"] (same: ["Q435.S", "U437.6", "CHG_BUS"]). Why: V4, 2 Dec 2026: dock 2 charge diode: lm74700-q1.md 2b row 6 ANODE (p.3): source of the external FET; calcs/pack_isolation_a2.md 1.2: ANODE = CHG_BUS
- `relations` same ["Q435.D", "U437.4", "P2_PK"] (same: ["Q435.D", "U437.4", "P2_PK"]). Why: V4, 2 Dec 2026: dock 2 charge diode: lm74700-q1.md 2b row 4 CATHODE (p.3): drain of the external FET; calcs/pack_isolation_a2.md 1.2: CATHODE = P2_PK
- `relations` same ["Q435.G", "U437.5"] (same: ["Q435.G", "U437.5"]). Why: V4, 2 Dec 2026: dock 2 charge diode: lm74700-q1.md 2b row 5 GATE (p.3); no part in the gate line (calcs/pack_isolation_a2.md 1.2 second bullet, p.23)
- `relations` between C442 a U437.1 b U437.6 (between: C442, a: U437.1, b: U437.6, min_uF: 0.1). Why: V4, 2 Dec 2026: dock 2 charge diode: lm74700-q1.md 2b row 1 VCAP (p.3): capacitor VCAP to ANODE, 0.1 uF minimum (section 4, p.5; p.17)
- `relations` via_r ["U437.3", "CHG_BUS"] (via_r: ["U437.3", "CHG_BUS"], max_ohm: 10000). Why: V4, 2 Dec 2026: dock 2 charge diode: EN (lm74700-q1.md 2b row 3, p.3; floating = off, p.15) from CHG_BUS through its own 10 k (R453; calcs/pack_isolation_a2.md 1.2 first bullet)
- `rail_sources` 'bank node from the battery A2 header' (rail: BAT_BANK, via: ["Q321", "Q322", "Q325", "Q326"]). Why: V4, 2 Dec 2026: second A stage, copy of the battery A row (calcs/pack_isolation_a2.md 1.3 stage-2 table; discharge diodes Q325 / Q326: source PK_A2, drain BAT_BANK)
- `rail_sources` 'bank node from the dock 1 header' (rail: BAT_BANK, via: ["Q402", "Q401", "Q403", "Q404"]). Why: V4, 2 Dec 2026: J401 circuit 2 (PORT+, connectors.md slot 2 lines 163, 164) -> port switch Q402 / Q401 -> shunt R401 -> P1_PK -> discharge diodes Q403 / Q404 -> BAT_BANK (calcs/pack_isolation_a2.md 1.1, 1.3 B04)
- `rail_sources` 'bank node from the dock 2 header' (rail: BAT_BANK, via: ["Q432", "Q431", "Q433", "Q434"]). Why: V4, 2 Dec 2026: as dock 1 (Q432 / Q431, R431, P2_PK, Q433 / Q434)
- `rail_sources` 'charger rail from the charger output' (rail: CHG_BUS). Why: V4, 2 Dec 2026: B01_charger.yaml JP101 role ('CHG_BAT to CHG_BUS ... FITTED by default', REL-006); calcs/pack_isolation_a2.md 1.3 B01 (JP101.2 VBAT_SYS -> CHG_BUS); bq25756.md Fig 7-1 (p.59): battery side of RBAT_SNS
- `rail_sources` 'pack node A1 from the charger output' (rail: PK_A1, via: ["Q307"]). Why: V4, 2 Dec 2026: D-028 item 1 (the panels must charge ALL packs); calcs/pack_isolation_a2.md 1.1: CHG_BUS -> charge diode (Q307: source CHG_BUS, drain PK_A1) -> pack node
- `rail_sources` 'pack node A2 from the charger output' (rail: PK_A2, via: ["Q327"]). Why: V4, 2 Dec 2026: as pack node A1 (Q327: source CHG_BUS, drain PK_A2)
- `rail_sources` 'pack node dock 1 from the charger output' (rail: P1_PK, via: ["Q405"]). Why: V4, 2 Dec 2026: as pack node A1 (Q405: source CHG_BUS, drain P1_PK)
- `rail_sources` 'pack node dock 2 from the charger output' (rail: P2_PK, via: ["Q435"]). Why: V4, 2 Dec 2026: as pack node A1 (Q435: source CHG_BUS, drain P2_PK)
- `default_build` JP103 (ref: JP103, state: not_fitted). Why: V4, 2 Dec 2026: B01_charger.yaml JP103 role: 'fallback level A link ... NOT FITTED'; calcs/pack_isolation_a2.md 4.2 level 0
- `default_build` JP104 (ref: JP104, state: not_fitted). Why: V4, 2 Dec 2026: B01_charger.yaml JP104 role: 'fallback level B link ... NOT FITTED'; calcs/pack_isolation_a2.md 4.2 level 0
- `default_build` JP302 (ref: JP302, state: not_fitted). Why: V4, 2 Dec 2026: B03_hub.yaml JP302 role: 'fallback level B link across the Dd pair of A1 ... NOT FITTED'; calcs/pack_isolation_a2.md 4.2 level 0
- `default_build` JP322 (ref: JP322, state: not_fitted). Why: V4, 2 Dec 2026: B03_hub.yaml JP322 role: as JP302 for A2; calcs/pack_isolation_a2.md 4.2 level 0
- `default_build` JP401 (ref: JP401, state: not_fitted). Why: V4, 2 Dec 2026: B04_ports.yaml JP401 role: 'fallback level B link across the Dd pair of P1 ... NOT FITTED'; calcs/pack_isolation_a2.md 4.2 level 0
- `default_build` JP431 (ref: JP431, state: not_fitted). Why: V4, 2 Dec 2026: B04_ports.yaml JP431 role: as JP401 for P2; calcs/pack_isolation_a2.md 4.2 level 0
- `default_build` JP321 (ref: JP321, state: open). Why: V4, 2 Dec 2026: copy of the JP301 row for the second A stage. B03_hub.yaml JP321 role: 'loop bridge on the board, solder jumper, NORMALLY OPEN'
- `default_build` D107 (ref: D107, state: fitted). Why: V4, 2 Dec 2026: B01_charger.yaml D107 role: 'CHG_BUS negative clamp'; calcs/pack_isolation_a2.md 1.3 B01, 4.3 (catches a reversed external source)
- `default_build` R143 (ref: R143, state: fitted). Why: V4, 2 Dec 2026: B01_charger.yaml R143 role: 'CHG_BUS bleed to GND'; calcs/pack_isolation_a2.md 1.3 B01 (removed only for fallback level A / B, 4.2)
- `default_build` D306 (ref: D306, state: fitted). Why: V4, 2 Dec 2026: B03_hub.yaml D306 role: 'pack-side clamp, bidirectional, BATA1_F to GND at J301'; calcs/pack_isolation_a2.md 1.3 B03, section 3
- `default_build` D326 (ref: D326, state: fitted). Why: V4, 2 Dec 2026: B03_hub.yaml D326 role: 'pack-side clamp of stage 2'; calcs/pack_isolation_a2.md 1.3 B03
- `default_build` D302 (ref: D302, state: fitted). Why: V4, 2 Dec 2026: B03_hub.yaml D302 role: 'leakage return on the pack node PK_A1 with a reversed pack'; calcs/pack_isolation_a2.md 1.3 ('D302 moves with them')
- `default_build` D322 (ref: D322, state: fitted). Why: V4, 2 Dec 2026: B03_hub.yaml D322 role: as D302 for PK_A2; calcs/pack_isolation_a2.md 1.3 stage-2 table
- `default_build` D403 (ref: D403, state: fitted). Why: V4, 2 Dec 2026: B04_ports.yaml D403 role: 'Schottky across the body diode of Q402'; calcs/pack_isolation_a2.md 1.4 (chosen row)
- `default_build` D433 (ref: D433, state: fitted). Why: V4, 2 Dec 2026: B04_ports.yaml D433 role: as D403 for dock 2; calcs/pack_isolation_a2.md 1.4
- `default_build` D404 (ref: D404, state: fitted). Why: V4, 2 Dec 2026: B04_ports.yaml D404 role: 'leakage return of P1_PK'; calcs/pack_isolation_a2.md 1.4 (INA186 inputs, -0.3 V limit)
- `default_build` D434 (ref: D434, state: fitted). Why: V4, 2 Dec 2026: B04_ports.yaml D434 role: as D404 for dock 2; calcs/pack_isolation_a2.md 1.4
- `fallback_wiring` 'charger rail clamp D107 at the battery side of JP101' (same: ["D107.K", "JP101.2"]). Why: V4, 2 Dec 2026: B01_charger.yaml D107 role ('anode GND, cathode CHG_BUS, at the battery side of JP101')
- `fallback_wiring` 'charger rail clamp D107 return' (same: ["D107.A", "GND"]). Why: V4, 2 Dec 2026: B01_charger.yaml D107 role
- `fallback_wiring` 'charger rail bleed R143' (same: ["R143.1", "JP101.2"]). Why: V4, 2 Dec 2026: B01_charger.yaml R143 role ('CHG_BUS bleed to GND')
- `fallback_wiring` 'charger rail bleed R143 return' (same: ["R143.2", "GND"]). Why: V4, 2 Dec 2026: B01_charger.yaml R143 role
- `fallback_wiring` 'fallback level A link JP103 across the charge diode of A1: rail end' (same: ["JP103.1", "Q307.S", "JP101.2"]). Why: V4, 2 Dec 2026: B01_charger.yaml JP103 role ('CHG_BUS to PK_A1 (across the charge diode of A1)'); calcs/pack_isolation_a2.md 4.2 level A
- `fallback_wiring` 'fallback level A link JP103 across the charge diode of A1: pack end' (same: ["JP103.2", "Q307.D"]). Why: V4, 2 Dec 2026: as the rail end
- `fallback_wiring` 'fallback level B link JP104: charger rail end' (same: ["JP104.1", "JP101.2"]). Why: V4, 2 Dec 2026: B01_charger.yaml JP104 role ('CHG_BUS to VBAT_SYS'); calcs/pack_isolation_a2.md 4.2 level B
- `fallback_wiring` 'fallback level B link JP104: system end of the bank shunt' (same: ["JP104.2", "R501.2"]). Why: V4, 2 Dec 2026: as the rail end
- `fallback_wiring` 'fallback level B link JP302 across the discharge pair of A1: pack end' (same: ["JP302.1", "Q305.S"]). Why: V4, 2 Dec 2026: B03_hub.yaml JP302 role (pack node to BAT_BANK, across the Dd pair); calcs/pack_isolation_a2.md 4.2 level B
- `fallback_wiring` 'fallback level B link JP302 across the discharge pair of A1: bank end' (same: ["JP302.2", "Q305.D", "R501.1"]). Why: V4, 2 Dec 2026: as the pack end
- `fallback_wiring` 'fallback level B link JP322 across the discharge pair of A2: pack end' (same: ["JP322.1", "Q325.S"]). Why: V4, 2 Dec 2026: B03_hub.yaml JP322 role (pack node to BAT_BANK, across the Dd pair); calcs/pack_isolation_a2.md 4.2 level B
- `fallback_wiring` 'fallback level B link JP322 across the discharge pair of A2: bank end' (same: ["JP322.2", "Q325.D", "R501.1"]). Why: V4, 2 Dec 2026: as the pack end
- `fallback_wiring` 'fallback level B link JP401 across the discharge pair of dock 1: pack end' (same: ["JP401.1", "Q403.S"]). Why: V4, 2 Dec 2026: B04_ports.yaml JP401 role (pack node to BAT_BANK, across the Dd pair); calcs/pack_isolation_a2.md 4.2 level B
- `fallback_wiring` 'fallback level B link JP401 across the discharge pair of dock 1: bank end' (same: ["JP401.2", "Q403.D", "R501.1"]). Why: V4, 2 Dec 2026: as the pack end
- `fallback_wiring` 'fallback level B link JP431 across the discharge pair of dock 2: pack end' (same: ["JP431.1", "Q433.S"]). Why: V4, 2 Dec 2026: B04_ports.yaml JP431 role (pack node to BAT_BANK, across the Dd pair); calcs/pack_isolation_a2.md 4.2 level B
- `fallback_wiring` 'fallback level B link JP431 across the discharge pair of dock 2: bank end' (same: ["JP431.2", "Q433.D", "R501.1"]). Why: V4, 2 Dec 2026: as the pack end
- `fallback_wiring` 'enable test pad TP308 on the EN pin of U302' (same: ["TP308.1", "U302.3"]). Why: V4, 2 Dec 2026: block role of TP308 ('test pad on U302 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP309 on the EN pin of U303' (same: ["TP309.1", "U303.3"]). Why: V4, 2 Dec 2026: block role of TP309 ('test pad on U303 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP310 on the EN pin of U304' (same: ["TP310.1", "U304.3"]). Why: V4, 2 Dec 2026: block role of TP310 ('test pad on U304 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP328 on the EN pin of U322' (same: ["TP328.1", "U322.3"]). Why: V4, 2 Dec 2026: block role of TP328 ('test pad on U322 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP329 on the EN pin of U323' (same: ["TP329.1", "U323.3"]). Why: V4, 2 Dec 2026: block role of TP329 ('test pad on U323 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP330 on the EN pin of U324' (same: ["TP330.1", "U324.3"]). Why: V4, 2 Dec 2026: block role of TP330 ('test pad on U324 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP405 on the EN pin of U405' (same: ["TP405.1", "U405.3"]). Why: V4, 2 Dec 2026: block role of TP405 ('test pad on U405 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP406 on the EN pin of U406' (same: ["TP406.1", "U406.3"]). Why: V4, 2 Dec 2026: block role of TP406 ('test pad on U406 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP407 on the EN pin of U407' (same: ["TP407.1", "U407.3"]). Why: V4, 2 Dec 2026: block role of TP407 ('test pad on U407 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP435 on the EN pin of U435' (same: ["TP435.1", "U435.3"]). Why: V4, 2 Dec 2026: block role of TP435 ('test pad on U435 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP436 on the EN pin of U436' (same: ["TP436.1", "U436.3"]). Why: V4, 2 Dec 2026: block role of TP436 ('test pad on U436 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'enable test pad TP437 on the EN pin of U437' (same: ["TP437.1", "U437.3"]). Why: V4, 2 Dec 2026: block role of TP437 ('test pad on U437 EN'; bring-up, test T13); calcs/pack_isolation_a2.md 1.2 first bullet
- `fallback_wiring` 'leak return D302 on the pack node PK_A1' (same: ["D302.K", "Q302.D", "PK_A1"]). Why: V4, 2 Dec 2026: block role of D302 ('anode GND, cathode PK_A1'); calcs/pack_isolation_a2.md 1.3 / 1.4
- `fallback_wiring` 'leak return D302 return' (same: ["D302.A", "GND"]). Why: V4, 2 Dec 2026: block role of D302
- `fallback_wiring` 'leak return D322 on the pack node PK_A2' (same: ["D322.K", "Q322.D", "PK_A2"]). Why: V4, 2 Dec 2026: block role of D322 ('anode GND, cathode PK_A2'); calcs/pack_isolation_a2.md 1.3 / 1.4
- `fallback_wiring` 'leak return D322 return' (same: ["D322.A", "GND"]). Why: V4, 2 Dec 2026: block role of D322
- `fallback_wiring` 'leak return D404 on the pack node P1_PK' (same: ["D404.K", "R401.1", "P1_PK"]). Why: V4, 2 Dec 2026: block role of D404 ('anode GND, cathode P1_PK'); calcs/pack_isolation_a2.md 1.3 / 1.4
- `fallback_wiring` 'leak return D404 return' (same: ["D404.A", "GND"]). Why: V4, 2 Dec 2026: block role of D404
- `fallback_wiring` 'leak return D434 on the pack node P2_PK' (same: ["D434.K", "R431.1", "P2_PK"]). Why: V4, 2 Dec 2026: block role of D434 ('anode GND, cathode P2_PK'); calcs/pack_isolation_a2.md 1.3 / 1.4
- `fallback_wiring` 'leak return D434 return' (same: ["D434.A", "GND"]). Why: V4, 2 Dec 2026: block role of D434
- `fallback_wiring` 'pack-side clamp D306 after the fuse at J301' (same: ["D306.1", "F301.2"]). Why: V4, 2 Dec 2026: B03_hub.yaml D306 role (pack-side clamp, fused pack + to GND); calcs/pack_isolation_a2.md 1.3 B03
- `fallback_wiring` 'pack-side clamp D306 return' (same: ["D306.2", "GND"]). Why: V4, 2 Dec 2026: B03_hub.yaml D306 role
- `fallback_wiring` 'pack-side clamp D326 after the fuse at J321' (same: ["D326.1", "F321.2"]). Why: V4, 2 Dec 2026: B03_hub.yaml D326 role (pack-side clamp, fused pack + to GND); calcs/pack_isolation_a2.md 1.3 B03
- `fallback_wiring` 'pack-side clamp D326 return' (same: ["D326.2", "GND"]). Why: V4, 2 Dec 2026: B03_hub.yaml D326 role
- `fallback_wiring` 'Schottky D304 across the pack-side FET Q301 of the A1 stage: anode on the common source' (same: ["D304.A", "Q301.S"]). Why: V4, 2 Dec 2026: block role of D304 (in parallel with the body diode of Q301; lm74502.md section 3, p.4: SRC within 0.3 V of VS)
- `fallback_wiring` 'Schottky D304 across the pack-side FET Q301 of the A1 stage: cathode on the pack side' (same: ["D304.K", "Q301.D"]). Why: V4, 2 Dec 2026: as the anode row
- `fallback_wiring` 'Schottky D324 across the pack-side FET Q321 of the A2 stage: anode on the common source' (same: ["D324.A", "Q321.S"]). Why: V4, 2 Dec 2026: block role of D324 (in parallel with the body diode of Q321; lm74502.md section 3, p.4: SRC within 0.3 V of VS)
- `fallback_wiring` 'Schottky D324 across the pack-side FET Q321 of the A2 stage: cathode on the pack side' (same: ["D324.K", "Q321.D"]). Why: V4, 2 Dec 2026: as the anode row
- `fallback_wiring` 'Schottky D403 across the pack-side FET Q402 of dock 1: anode on the common source' (same: ["D403.A", "Q402.S"]). Why: V4, 2 Dec 2026: block role of D403 (in parallel with the body diode of Q402; lm74502.md section 3, p.4: SRC within 0.3 V of VS)
- `fallback_wiring` 'Schottky D403 across the pack-side FET Q402 of dock 1: cathode on the pack side' (same: ["D403.K", "Q402.D"]). Why: V4, 2 Dec 2026: as the anode row
- `fallback_wiring` 'Schottky D433 across the pack-side FET Q432 of dock 2: anode on the common source' (same: ["D433.A", "Q432.S"]). Why: V4, 2 Dec 2026: block role of D433 (in parallel with the body diode of Q432; lm74502.md section 3, p.4: SRC within 0.3 V of VS)
- `fallback_wiring` 'Schottky D433 across the pack-side FET Q432 of dock 2: cathode on the pack side' (same: ["D433.K", "Q432.D"]). Why: V4, 2 Dec 2026: as the anode row
- `fuses` F321 (amps: 10, part: 0891010). Why: V4, 2 Dec 2026: copy of F301 for the second A pack (calcs/pack_isolation_a2.md 1.3 stage-2 table: F321 = Littelfuse 0891010.NXS, 10 A); calcs/starlink_direct.md line 154 ('Each A pack has its own 10 A fuse 0891010'); datasheets/fuses_lowprofile.md lines 132...
- `not_covered` text line 'Pack isolation with one failed part (a shorted diode FET or a gate stuck high: critic 2026-12-02 pack_isolation_a2 H1), leakage between packs (no figure: D-026 has no requirement id, critic M10), the dock LM74502 with VS on the...'. Why: states what the new rows still do not check (no check is removed by it)
- `not_covered` text line 'Ideal-diode capacitors per controller: R9 holds the named capacitor on the right net with its minimum value, not its distance from the controller (placement); FET ratings and the EN resistor value below 10 k'. Why: states what the new rows still do not check (no check is removed by it)
- `not_covered` text line 'The NTC input of the second A pack: not in the netlist at all (B01 / B03 status lines)'. Why: states what the new rows still do not check (no check is removed by it)
- `pack_isolation` table header for the new rule R23 (stop_nets ['GND'], buses ['BAT_BANK', 'CHG_BUS', 'VBAT_SYS']). Why: DECISIONS.md D-026 item 2 and D-028 item 1; calcs/pack_isolation_a2.md 1.1 (circuit), 1.2 (controller pin table), 4.2 (level 0 = as built: 'no pack can charge another'); lm74700-q1.md section 2b (Table 5-1, p.3) and the gate-driver modes (p.14: reverse current protection, FET off, body diode blocks)
- `pack_isolation.packs` A1 (terminal J301.3, node PK_A1). Why: where the walk for this pack starts; calcs/battery_input_stage.md pin table lines 82 to 85 (J301 circuit 3 = pack +)
- `pack_isolation.packs` A2 (terminal J321.3, node PK_A2). Why: where the walk for this pack starts; calcs/pack_isolation_a2.md 1.3 stage-2 table (J321 = copy of J301)
- `pack_isolation.packs` P1 (terminal J401.2, node P1_PK). Why: where the walk for this pack starts; connectors.md slot 2 lines 163, 164 (circuit 2 = PORT+)
- `pack_isolation.packs` P2 (terminal J431.2, node P2_PK). Why: where the walk for this pack starts; as P1
- `pack_isolation.ideal_diodes` Q305 with U302 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts PK_A1 -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U302; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q306 with U303 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts PK_A1 -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U303; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q307 with U304 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts CHG_BUS -> PK_A1). Why: calcs/pack_isolation_a2.md 1.2 table row of U304; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q325 with U322 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts PK_A2 -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U322; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q326 with U323 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts PK_A2 -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U323; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q327 with U324 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts CHG_BUS -> PK_A2). Why: calcs/pack_isolation_a2.md 1.2 table row of U324; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q403 with U405 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts P1_PK -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U405; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q404 with U406 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts P1_PK -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U406; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q405 with U407 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts CHG_BUS -> P1_PK). Why: calcs/pack_isolation_a2.md 1.2 table row of U407; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q433 with U435 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts P2_PK -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U435; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q434 with U436 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts P2_PK -> BAT_BANK). Why: calcs/pack_isolation_a2.md 1.2 table row of U436; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways
- `pack_isolation.ideal_diodes` Q435 with U437 (ANODE pin 6, CATHODE pin 4, GATE pin 5; conducts CHG_BUS -> P2_PK). Why: calcs/pack_isolation_a2.md 1.2 table row of U437; lm74700-q1.md 2b (Table 5-1, p.3). Any FET between pack nodes and buses that is not listed here is walked as conducting both ways

### H9 of the V4 review (2 Dec, later): R23 made closed-world. Rows of `pack_isolation` added or changed

Not committed; nothing here is approved. Finding H9 of `state/CRITIC/2026-12-02_v4_netlist_and_rules.md`: the old R23 walked only parts named R, JP, F, L and diodes with A / K pins, and two table edits silenced it. R23 in `scripts/intent_rules.py` is rewritten; no block file and no `_shared.yaml` was touched. Outputs: `overnight/checks/intent_rules_v4c.txt`, `overnight/checks/intent_seed_faults_v4c.txt`.

Counts: rule failures 42 -> 42, the same 42 lines (R2 6, R4 4, R6 21, R8 5, R11 2, R12 2, R15 1, R18 1); R23 has no FAIL on the real netlist. Seeded faults 126 of 126 -> 155 of 155 (29 new: W01 to W14 = the reviewer's, Y01 to Y15 = added), on the block files and on the synthetic KiCad netlist; 10 blind spots as before; 12 self-tests pass. `intent_check.py --check` PASS.

What the rule does now, in the script (not rows): every fitted part with two or more pins conducts between its pins unless its pin names make it a FET, diode or transistor, or it is a confirmed ideal diode, or it has a row below. The walk stops at GND only (fixed in the script). The packs are found in the netlist (power circuits of every connector whose role starts with battery / pack / B-pack) and `packs` must name exactly those. On every run each row of the table is deleted or edited in turn (77 edits today) and an edit that gives no FAIL is itself a FAIL.

Read these first:

1. **The BQ25756 row (U101) rests on pin types, not on a datasheet sentence.** `bq25756.md` has nothing on whether the logic pins (1 SCL, 2 SDA, 3 INT, 4 STAT1, 5 STAT2, 6 PG, 7 CE) conduct to the power pins. The row takes them as not conducting. If they are taken as conducting, R23 reports all 12 pack pairs: bank, INA228 (walked worst case) or any other part on +3V3_AON, the MCU, CHG_CE_N, the charger, CHG_BUS, the next pack's charge diode. That path is topology only (a 3.3 V rail does not charge a 12 V pack), but the rule has no voltage in it. Every run prints this as a NOTE. Needs a look at the datasheet's functional block diagram or a bench check with the rail down.
2. **Three more rows carry a real claim** (with the part walked worst case instead, R23 reports 3 to 6 pack pairs, all through +3V3_AON): U401 / U431 (LM74502: EN/UVLO and OV do not conduct to VS / SRC), U402 / U432 (INA186: inputs do not conduct to VS / OUT / REF), U464 (TLV8802: inputs conduct into V+ only, never out of it). Each cites the page. The other rows (U301, U321, U601, U501, J301, J321, J201) make no claim: the part is walked as conducting between all its pins and there is still no path.
3. **No exemption for capacitors or TVS parts.** They are walked as conductors, and the board still shows no pack-to-pack path. `non_conducting` exists as a form and is empty.
4. **Packs are recognised by the role text of the connector.** A KiCad netlist without the Description field fails every pack as "not a battery connector" (stated limit).

Changed (13 rows):

- `stop_nets: [GND]`: text unchanged, meaning changed. The script no longer reads it as where to stop; it must equal `[GND]` or R23 fails. Reason: adding BAT_BANK here silenced the rule (H9).
- `ideal_diodes` Q305 / U302: added `vcap: 1, gnd: 2, en: 3, cvcap: C306, ren: R314, en_from: VLOAD, en_tp: TP308`. Pins: `lm74700-q1.md` 2b (Table 5-1, p.3); parts and feed: `pack_isolation_a2.md` 1.2 bullets, 1.3 B03 lines. So the gate, pump and EN nets and the GND pin are checked.
- `ideal_diodes` Q306 / U303: same fields, C307, R315, VLOAD, TP309. Same sources.
- `ideal_diodes` Q307 / U304: same fields, C308, R316, CHG_BUS, TP310. Same sources.
- `ideal_diodes` Q325 / U322: same fields, C326, R334, VLOAD, TP328. Same sources (stage 2 = copy).
- `ideal_diodes` Q326 / U323: same fields, C327, R335, VLOAD, TP329. Same sources.
- `ideal_diodes` Q327 / U324: same fields, C328, R336, CHG_BUS, TP330. Same sources.
- `ideal_diodes` Q403 / U405: same fields, C410, R421, VLOAD, TP405. `pack_isolation_a2.md` 1.3 B04 lines.
- `ideal_diodes` Q404 / U406: same fields, C411, R422, VLOAD, TP406. Same.
- `ideal_diodes` Q405 / U407: same fields, C412, R423, CHG_BUS, TP407. Same.
- `ideal_diodes` Q433 / U435: same fields, C440, R451, VLOAD, TP435. Same.
- `ideal_diodes` Q434 / U436: same fields, C441, R452, VLOAD, TP436. Same.
- `ideal_diodes` Q435 / U437: same fields, C442, R453, CHG_BUS, TP437. Same.

Added (17 rows and one empty table):

- `controller: {part: LM74700QDBV, pins: 6, joined: [[1, 5, 6]]}`: inside of every LM74700. VCAP, GATE and ANODE are one node (pump from ANODE p.13, GATE to VCAP or ANODE p.14, p.15). CATHODE and EN are not joined: 2.2 uA and 3 uA (p.7, p.15), counted as leakage.
- `other_sources` J201.1: PV return, PV_NEG. A source, not a pack (`connectors.md` 3.3, D-014). Needed because every connector power circuit in reach of a pack must be a pack or be named.
- `other_sources` J201.3: PV +, PV_CONN_P. Same reason, same source.
- `other_sources` J1201.2: Starlink output, SL_OUT (D-022, D-027). A load. A source plugged into that header is not covered.
- `non_conducting: {classes: [], parts: {}}`: empty on purpose (item 3 above).
- `classified` U101 (BQ25756): power, sense, gate-drive and analog pins joined as one node; pins 1 to 7 not joined. Marked `inferred` (item 1 above).
- `classified` U301 (LM74502, A1 stage): all pins joined, worst case. No claim.
- `classified` U321 (LM74502, A2 stage): same row as U301.
- `classified` U601 (LM74502, load disconnect): same row as U301.
- `classified` U401 (LM74502, dock 1): pins 4, 5, 6, 8 joined (VCAP to VS p.11, GATE from the pump p.13, GATE to SRC when off p.11, p.12); 1 EN/UVLO and 7 OV not joined (3 uA sink p.12, 110 nA p.6).
- `classified` U431 (LM74502, dock 2): same row as U401.
- `classified` U402 (INA186, dock 1): pins 7, 8 joined (one shunt); the rest not joined (bias current 3 nA maximum, p.5).
- `classified` U432 (INA186, dock 2): same row as U402.
- `classified` U464 (TLV8802): inputs 2, 3, 5, 6 conduct one way into V+ (pin 8); outputs 1, 7 joined to V+. "Input terminals are diode-clamped to the power-supply rails" (p.4). Its two inputs sit on the dividers of both docks, so this row is what keeps dock 1 and dock 2 apart in the walk.
- `classified` U501 (INA228): all pins joined, worst case. No claim.
- `classified` J301 (battery A header): all four circuits joined, worst case. No claim.
- `classified` J321 (battery A2 header): same row as J301.
- `classified` J201 (PV header): all circuits joined, worst case. No claim.

Removed: none. The header comment of the table is rewritten to describe the closed world.

### A3R2 (2 Dec, later): revision 2 of `state/calcs/pack_isolation_a3.md` applied to B01 / B03 / B04 / B08. Rows of `state/intent/rules.yaml` added or changed

Every row below carries `A3R2` in its `source`. Rows were added for the NEW parts and nets only. No existing row was removed and no limit or window of an existing row was changed. Four existing rows were changed and are listed first: two made stricter (R9), one narrowed (R23, U301 / U321), one text entry (not_covered). 109 rows added, 4 changed (2 of the 4 made stricter, 1 narrowed, 1 text).

**CHANGED (4): read these first**

- `R9 supply_pins`: CHANGED U101 (BQ25756) and U501 (INA228 bank monitor), made STRICTER: `caps` now names the pin's own capacitor (U101 pin 24: C120; U501 pin 6: C502). Reason: the bypass capacitors of the new parts (C139 on CHG_REGN in B01, C352 on +3V3_AON in B03) sit on the same net in the same block and would have stood in for a missing C120 / C502; old seed S15 (C502 deleted) was MISSED until this was added. No pin and no source removed
- `not_covered`: CHANGED the last entry: was 'The NTC input of the second A pack: not in the netlist at all (B01 / B03 status lines)'; the input is now in the netlist (J102 / U102), and the entry lists what of the new circuits no rule computes
- `R23 pack_isolation classified`: CHANGED U301 and U321 (LM74502 of the two A stages): were 'joined: all'; now joined [[1, 2, 3, 4, 5, 6, 8]]: pin 7 (OV) is taken out of the joined set and nothing else. Reason: the OV pins are now driven from the MCU lines A1_OFF / A2_OFF through 100 k, and the worst-case row joined those lines to the pack; lm74502.md p.6 gives 110 nA maximum leakage for the pin (an input), the claim the U401 / U431 row already makes for the same part. U601 keeps 'joined: all'. THIS NARROWS A WORST-CASE ROW: for the owner to approve. Without it R23 reports a path between every pair of packs through the MCU

**Existing rows that now FAIL and were left as they are (2, both R4, both encode PWR-003 as written; your ruling on the 8 A state and FWH-002 decides them):**

- `setpoints` "charge current ceiling, default (Q106 off)": expects 3.03 A; R114 is 22.6 k, 2.21 A by KICHG (NOT VERIFIED at that value). New FAIL line.
- `setpoints` "charge current ceiling, Q106 on": it failed before (8.03 A nominal over the 8.0 A window); it now fails at "R115 is not fitted". Same row, different line.

**ADDED (109)**

- `R1 sense_pairs`
  - ADDED 'INA228 charge monitor on the charger output link': U103.10 / U103.9 across JP101, IN+ on the charger side (anchor R102.2), IN- on the rail side (anchor Q307.S), filter 100 ohm or less
- `R2 mcu_enable_nets`
  - ADDED A1_OFF: MCU line, default off, pull-down 8.2 k or less directly to GND, off level 0.5 V (NX138BK gate), E9 bound
  - ADDED A2_OFF: MCU line, default off, pull-down 8.2 k or less directly to GND, off level 0.5 V (NX138BK gate), E9 bound
  - ADDED P1_WAKE: MCU line, default off, pull-down 8.2 k or less directly to GND, off level 0.5 V (NX138BK gate), E9 bound
  - ADDED P2_WAKE: MCU line, default off, pull-down 8.2 k or less directly to GND, off level 0.5 V (NX138BK gate), E9 bound
- `R2 enable_pins`
  - ADDED Q351.G (A1 test load FET gate): off_low, 0.5 V
  - ADDED Q361.G (A2 test load FET gate): off_low, 0.5 V
  - ADDED Q407.G (dock 1 recovery bypass gate switch): off_low, 0.5 V
  - ADDED Q437.G (dock 2 recovery bypass gate switch): off_low, 0.5 V
  - ADDED U301.7 (battery A1 stage LM74502 OV (stage-off input: low = stage enabled)): off_low, 1.165 V, 0.11 uA pin current
  - ADDED U321.7 (battery A2 stage LM74502 OV (stage-off input: low = stage enabled)): off_low, 1.165 V, 0.11 uA pin current
- `R3 i2c bus_A devices`
  - ADDED U103 (INA228 charge monitor): SDA pin 4, SCL pin 5, address 0x41 resolved from its strap pins 1 (A1) and 2 (A0) through the 16-row table of ina228.md Table 7-2; a collision with any other device on bus A is a FAIL as for the others
- `R4 setpoints`
  - ADDED 'charge current ceiling, no firmware, revision 2 (R114 22.6 k; Q106 not fitted)': k * 1000 / r1, window [null, 3.3], expect 2.212
  - ADDED 'A1 stage-off: LM74502 OV pin level with the MCU line at its VOH minimum': voh * rp / (rs + rp), window [1.333, null], expect 2.533
  - ADDED 'A2 stage-off: LM74502 OV pin level with the MCU line at its VOH minimum': voh * rp / (rs + rp), window [1.333, null], expect 2.533
  - ADDED 'A1 pack node sense: divider ratio into the follower': (t + b) / b, window [7.07, null], expect 7.472
  - ADDED 'A2 pack node sense: divider ratio into the follower': (t + b) / b, window [7.07, null], expect 7.472
  - ADDED 'dock 1 recovery bypass: P-FET gate-source at the 26 V clamp while pulsed': v * gs / (gs + gd), window [5.0, 16.0], expect 15.275
  - ADDED 'dock 2 recovery bypass: P-FET gate-source at the 26 V clamp while pulsed': v * gs / (gs + gd), window [5.0, 16.0], expect 15.275
  - ADDED 'A2 NTC divider: cold cut-off of the charger's own fraction on the A2 copy (NTC B3380 ASSUMED)': 1 / (1 / 298.15 + log((1 / (1 / (k * rt1 / (1 - k)) - 1 / rt2) - rs) / 10000) / b) - 273.15, expect 0.2
  - ADDED 'A2 NTC divider: hot cut-off of the charger's own fraction on the A2 copy (NTC B3380 ASSUMED)': 1 / (1 / 298.15 + log((1 / (1 / (k * rt1 / (1 - k)) - 1 / rt2) - rs) / 10000) / b) - 273.15, expect 45.2
  - ADDED 'A2 NTC comparator: cold tap of the threshold string': (mid + bot) / (top + mid + bot) * 100, window [72.25, 74.25], expect 73.0
  - ADDED 'A2 NTC comparator: hot tap of the threshold string': bot / (top + mid + bot) * 100, window [34.375, 36.2], expect 35.19
- `R5 connectors`
  - ADDED J102 (A2 NTC header): pin 1 must reach the A2 NTC node (R144.2), pin 2 GND
- `R9 supply_pins`
  - ADDED U102 pin 8 (VCC), U103 pin 6 (VS), U351 pin 8 (V+): a fitted capacitor to GND on the pin's net in the same block, and it must be the part's own named capacitor (C139, C141, C352)
- `R12 relations`
  - ADDED same: [Q406.S, Q405.D, R401.1]
  - ADDED between: R424, a: Q406.D, b: J401.2
  - ADDED between: R425, a: Q406.G, b: Q406.S
  - ADDED between: R426, a: Q406.G, b: Q407.D
  - ADDED same: [Q407.S, GND]
  - ADDED between: R428, a: U801.37, b: Q407.G
  - ADDED between: R427, a: U801.37, b: GND
  - ADDED same: [Q436.S, Q435.D, R431.1]
  - ADDED between: R454, a: Q436.D, b: J431.2
  - ADDED between: R455, a: Q436.G, b: Q436.S
  - ADDED between: R456, a: Q436.G, b: Q437.D
  - ADDED same: [Q437.S, GND]
  - ADDED between: R458, a: U801.40, b: Q437.G
  - ADDED between: R457, a: U801.40, b: GND
  - ADDED same: [R351.1, R355.1, Q302.D]
  - ADDED same: [U301.6, Q302.G]
  - ADDED between: R352, a: R351.2, b: U351.3
  - ADDED between: R353, a: U351.3, b: GND
  - ADDED same: [U351.1, U351.2]
  - ADDED between: R354, a: U351.1, b: U801.57
  - ADDED between: R355, a: Q302.D, b: Q351.D
  - ADDED same: [Q351.S, Q352.S, GND]
  - ADDED between: R359, a: U801.28, b: Q351.G
  - ADDED same: [Q352.D, Q351.G]
  - ADDED between: R360, a: U801.28, b: Q352.G
  - ADDED between: C353, a: Q352.G, b: GND
  - ADDED between: R357, a: U801.28, b: U301.7
  - ADDED between: R358, a: U301.7, b: GND
  - ADDED between: R356, a: U801.28, b: GND
  - ADDED same: [R361.1, R365.1, Q322.D]
  - ADDED same: [U321.6, Q322.G]
  - ADDED between: R362, a: R361.2, b: U351.5
  - ADDED between: R363, a: U351.5, b: GND
  - ADDED same: [U351.7, U351.6]
  - ADDED between: R364, a: U351.7, b: U801.58
  - ADDED between: R365, a: Q322.D, b: Q361.D
  - ADDED same: [Q361.S, Q362.S, GND]
  - ADDED between: R369, a: U801.36, b: Q361.G
  - ADDED same: [Q362.D, Q361.G]
  - ADDED between: R370, a: U801.36, b: Q362.G
  - ADDED between: C363, a: Q362.G, b: GND
  - ADDED between: R367, a: U801.36, b: U321.7
  - ADDED between: R368, a: U321.7, b: GND
  - ADDED between: R366, a: U801.36, b: GND
  - ADDED same: [U351.8, "+3V3_AON"]
  - ADDED same: [U351.4, GND]
  - ADDED same: [U102.1, U102.7, U101.8]
  - ADDED same: [U102.8, U101.24]
  - ADDED same: [U102.4, GND]
  - ADDED between: R144, a: U101.24, b: R149.2
  - ADDED between: R145, a: R149.2, b: U465.6
  - ADDED between: R154, a: U465.6, b: GND
  - ADDED between: R149, a: J102.1, b: R144.2
  - ADDED between: R150, a: R149.2, b: U102.2
  - ADDED between: R155, a: R149.2, b: U102.5
  - ADDED between: R158, a: R146.2, b: U102.3
  - ADDED same: [U102.6, R147.2, R148.1]
  - ADDED between: R156, a: U101.8, b: U102.3
  - ADDED between: R157, a: U101.8, b: U102.5
  - ADDED between: C142, a: U102.2, b: GND
  - ADDED between: C143, a: U102.5, b: GND
  - ADDED same: [JP101.1, R102.2]
  - ADDED same: [U103.8, JP101.2]
  - ADDED between: R152, a: JP101.1, b: U103.10
  - ADDED between: R153, a: JP101.2, b: U103.9
  - ADDED between: C140, a: U103.10, b: U103.9
  - ADDED same: [U103.6, U103.2, "+3V3_AON"]
  - ADDED same: [U103.1, U103.7, GND]
- `R15 rail_sources`
  - ADDED 'dock 1 port from its own pack node through the recovery bypass': P1_PORT must be reached from Q405.D through Q406 and R424
  - ADDED 'dock 2 port from its own pack node through the recovery bypass': P2_PORT must be reached from Q435.D through Q436 and R454
- `R16 default_build`
  - ADDED R149: fitted
  - ADDED D108: not_fitted
  - ADDED D109: not_fitted
  - ADDED R151: not_fitted
  - ADDED Q106: not_fitted
  - ADDED R115: not_fitted
  - ADDED R116: fitted
- `R20 timing_caps`
  - ADDED 'A1 test load one-shot: time constant': C353 between Q352.G and GND, 2.2 M x C = 10.34 s
  - ADDED 'A2 test load one-shot: time constant': C363 between Q362.G and GND, 2.2 M x C = 10.34 s
- `R22 zener_clamps`
  - ADDED D108 (BZT52C5V1, 4.8 / 5.1 / 5.4 V) on the A2 NTC node, against 6.0 V (the REGN limit, lower than the comparator's 7 V)
- `R23 pack_isolation classified`
  - ADDED U351 (TLV8802): joined [[1, 7, 8]], one way [[3, 8], [5, 8], [2, 8], [6, 8]]
  - ADDED U102 (TLV7022): joined all (worst case)
  - ADDED U103 (INA228): joined [[8, 9, 10]] [INFERRED row: printed as a NOTE on every run]
  - ADDED U465 (ADS1115): joined [[1, 2, 7, 8, 9, 10]], one way [[4, 8], [5, 8], [6, 8]]

**Seeded faults (`scripts/intent_seed_faults.py`):** 25 added (Z01 to Z25: the reviewer's seven of `state/CRITIC/2026-12-02_pack_isolation_a3.md` section 5, and 18 on the new parts and rows; Z22 / Z23 put the U103 and U301 rows back to "joined: all" and must give an R23 path). Three old seeds touched because R114 changed and R115 / Q106 became footprints: S07d and S24 re-targeted to R114 at 22.6 k (same faults: a decade error, a 0 ohm set-point resistor); A07 (R115 10 k to 1 k) is now a KNOWN BLIND SPOT, because the 8 A row fails at "not fitted" before it reads the value. Results: `overnight/checks/intent_seed_faults_v5.txt`; rules: `overnight/checks/intent_rules_v5.txt`.

## Rule changes for Adi to review (2 Dec, V6)

Not committed by the worker; nothing here is approved. Netlist V6 implements D-029 (relayed; to be confirmed by Adi): supervisor MCU and always-on rail removed, dock port switches removed, A-pack LM74502 stages removed, LM74910 replaced by the BTG7016A-1EPW. Every rules.yaml row added in V6 carries 'V6' in its source. Rule failures 43 -> 30 (by rule before: R2 6, R4 5, R6 21, R8 5, R11 2, R12 2, R15 1, R18 1; after: R4 5, R6 18, R8 5, R15 1, R18 1). No window was widened; no failing row was deleted while its part still exists.

**Removed (rows whose parts or nets are gone): 225 rows by a script, listed one per line with the reason (the removed refs / nets the row names) in `overnight/checks/rules_v6_removed_rows.txt`** (relations 67, fallback_wiring 31, setpoints 23, supply_pins 21, default_build 19, enable_pins 17, mcu_enable_nets 10, rail_sources 9, not_covered 6, intended_links 6, connectors 5, timing_caps 3, logic_domains 3, i2c 2, rails 1, exactly_one_fitted 1, diode_exceptions 1). Removed by hand, parts still present but the row's premise gone (for Adi to check):
- mcu_enable_nets PI_5V_EN, CHG_CE_N, CHG_ICHG_HI: no Pi pin on these nets any more (the buck EN is a divider; CE is a strap; Q106 is not fitted).
- enable_pins U601.1 (load disconnect now tied always-on, replaced by relation U601.1 = U601.5) and U1001.1 (Pi buck EN is no longer off by default: replaced by four R4 set-point rows).
- relations via_r [U407.3, CHG_BUS] and [U437.3, CHG_BUS] (dock charge-diode EN from CHG_BUS through 10 k): D-029 item 2 puts that EN under the Pi; replaced by same [U407.3, J1001.1] / [U437.3, J1001.6] and R429 / R459 to GND.
- pack_isolation classified rows U301, U321, U401, U431, U402, U432, U464, U351 (parts gone) and U465 (the ADS1115 is no longer on a net that can feed a pack: its row would silence the self-test); other_sources J1201.2 (SL_OUT is no longer reachable from a pack in the walk: the BTG7016A has no row and sits on VLOAD only).
- exactly_one_fitted [R121, R122] emptied (R121 removed).

**Changed:**
- `mcu: U801 -> J1001` (the enable driver is the Pi through the harness). max_pulldown_ohm 8200 -> 5340, e9_leak_uA 120 -> 93.6, new key pad_leak_label: the bound is now the Pi pad's default pull-up (37 k minimum to 3.3 V + 5 % ASSUMED, rpi5.md), sources and clear text rewritten. Stricter than before for every remaining line.
- mcu_enable_nets SL_SW_EN: off level 0.41 V (LM74910) -> 0.8 V (BTG7016A VDI(TH) min) with pin_source_uA 25 (IN latch current); CHG_VABS, AM_EN, BTN_LED source text only.
- i2c bus_A: pull-up rail +3V3_AON -> PI_3V3; master U801 -> isolator U1003 (pins 5, 6); RTC U901 out. Same pull-up range. pi_link_mcu_side removed (it is bus A now).
- connectors J301 / J321 (loop circuits 2, 4 -> NC); J1001 rewritten for the 20-circuit table (block file only, no DECISIONS entry).
- logic_domains ADS1115 and SHT40 rail +3V3_AON -> PI_3V3; Pi GPIO domain pins rewritten for the V6 table.
- relations R145 / R154 'between' re-pointed from U465.6 to the mid node (the A2 tap no longer goes to the ADS1115); U103 VS / A0 relation to PI_3V3.
- fallback_wiring D306 / D326 rows: pin names 1 / 2 -> K / A (unidirectional part); CE pull-up rows rewritten (R142 now from VBAT_SYS with R159).
- rail_sources PI_3V3 source J1001.8 -> J1001.11; the four pack -> bank rows re-made without the removed stage / port FETs as pass parts; SL_OUT from U1201.8.
- connector_ratings J1001 part 43045-1401 -> 43045-2001 (same 4.5 A figure: the 24-circuit column, connectors.md slot 6).
- pack_isolation ideal_diodes Q405 / Q435: ren R423 / R453 -> R429 / R459, en_from CHG_BUS -> GND, new field en_extra [J1001.1] / [J1001.6].

**Added:** enable rows P1_CHG_EN, P2_CHG_EN, SL_DEN; enable_pins U407.3, U437.3, U1201.2, U1201.3; R4 set-points: Pi buck start / stop / EN at clamp, force-on at the lowest bus and at the clamp, CE with JP102 fitted / removed / at clamp, Starlink force-on level, ROCT / RI2t / RSENSE drift guards; supply_pins U1201 (pad 15, C1202); intended_links F301 / F321 (re-worded), F401, F431, JP1001; relations for U601 EN, the Pi EN divider, the dock EN wiring, every BTG7016A pin with its resistor; rail_sources as above; default_build D401, D431, R142, R159; fallback_wiring for the CE divider, JP1001 at VLOAD, JP1203 at PI_3V3, R1228, JP1201 / D1201 at the BTG7016A OUT, D401 / D431 behind their fuses; fuses F401, F431; other_sources J1001.11 (the Pi 3.3 V is reached from the packs only through U501's 'joined: all' row).

**Script changes (scripts/intent_rules.py):** R2 prints the pad-leak label from rules.yaml (text only); R23 accepts an optional `en_extra` list per ideal-diode row: those exact pins must be on the EN net and nothing else (stricter than leaving the row unmatched), and deleting it is one of the table self-test edits. R23 self-test: 74 of 74 edits give a new FAIL line.

**Seeded faults (scripts/intent_seed_faults.py):** re-targeted at the V6 circuit (marked 'V6 re-target'): S01c, S02, S04a, S04b, S05c, S06a, S06b, S07b, S08, S09, S18, S25, A08, A09, A10, A11, A13, N01, N03, N05, N06, N07 (now caught by R4: the EN is a divider, not an off-by-default enable), N08 (now R16), N16, N17, X04, X07, X08, X16, X18, V05, V16, V20, V23, W13, W14, Y06, Y09, Y12, Z09, Z12, B03 (still blind). N14 becomes a known blind spot (PG is a test pad only). Retired (their circuits are gone): Z01, Z05, Z06, Z08, Z10, Z13, Z14, Z17, Z18, Z20, Z23, Z24, Z25, Y15. Added V6a to V6i (crowbar reversed, fuse missing, fuse bridged, dock enables crossed at the harness, BTG7016A IN / DEN swapped, dock EN tied to CHG_BUS again, Pi EN divider from the wrong rail, en_extra deleted, U601 EN to GND); the required ones are also S01c (A crowbar reversed), V16 (dock EN default not off), S07b / N03 (Pi buck EN divider wrong), S18 (HSS EN pulled up). Self-test K3 re-pointed to R1204 30.1 k; the MOVED-pin and stale-netlist self-tests re-pointed from R601.1 (LOAD_EN gone) to R429.1. S21 re-targeted (button pull-up R1705 to +5V_PI, R7: the charger INT line no longer reaches a logic pin); S26 now expected on R16 (with R121 gone, R122 open leaves CE held high by the bus divider: defined, charger off). Result: 179 of 179 (V5) -> 173 of 173 caught, 12 known blind spots (was 11: + N14), self-tests 0 failed (`overnight/checks/intent_seed_faults_v6.txt`).

### V6b (2 Dec 2026, late): acting on critic `state/CRITIC/2026-12-02_v6_netlist.md`. Not committed; nothing approved. Rows of `state/intent/rules.yaml` and checker code changed

**Added (rows):**
- pack_isolation classified **U1201** (BTG7016A: VS pin 15 and OUT pins 8, 9, 10, 12, 13, 14 joined both ways, worst case; btg7016a-1epw.md 7.3.1 p.32) and other_sources **J1201.2** (the dish lead): the walk reaches J1201 again (H2). Restores the V5 row the critic found removed.
- relations: R160 between U103.8 and JP101.2 (REPLACES same [U103.8, JP101.2]: VBUS now behind its series resistor); C1201 between U1201.15 and U1201.1 with min 22 nF (CVSGND to the device GND, M5); D1202 between U465.6 and PI_3V3 (M5); R430 between U407.3 and J1001.1, R460 between U437.3 and J1001.6 (REPLACE same [U407.3, J1001.1] / [U437.3, J1001.6]); R429 between J1001.1 and GND, R459 between J1001.6 and GND (REPLACE between R429 / R459 and U407.3 / U437.3: the pull-downs stay on the Pi line, before the series resistor); R1025 between U1004.6 and U1001.1; same [U1004.4, U1003.6]; same [U1004.1, U1005.5]; same [U1005.1, VLOAD].
- R4 set-points: R160 window 1.31 to 2.4 k (reversed-pack pin current, reading error); RGND R1206 window <= 105 ohm, expect 47 (M5); RIS_PROT R1208 window >= 1.41 k, expect 4.7 k (M5, closes blind spot B03); dock 1 / dock 2 charge-diode EN high level through R430 / R460 >= 2.6 V and the Pi line with EN shorted to ANODE at 26 V <= 3.3 V (M4); recovery-timer interval R1024 1.81 to 2.0 h (H4).
- R20 timing_caps: C1018, the Pi buck EN filter, tau 9.6 ms (M1).
- R16 default_build: D1202 fitted (RESTORED, M5); R1025 fitted (the timer acts only through it).
- R9 supply_pins U1004 (C1019), U1005 (C1020, C1021 >= 2.2 uF). R7 logic domain 'Recovery timer TPL5010 pins' on PI_TMR_3V3. R3 bus_A others [U1004] (the timer's DONE listens to SCL). rails PI_TMR_3V3 3.33 V; rail_sources 'recovery timer 3.3 V from VLOAD'.

**Changed:**
- connectors J1201 source (now JST VH B2PS-VH, D-027 line V6b; pins unchanged). connector_ratings J1201: part 39-30-1020 / 10.5 A -> B2PS-VH / 10.0 A (VH p.1, AWG 16 standard header). SL_VIN / SL_OUT `i` 10.4 -> 8.3 A in B12 (I2t curve-1 ceiling, starlink_hss.md 3): R18 on J1201 still FAILS (104 % of 8.0 A).
- pack_isolation ideal_diodes Q405 / Q435: ren R429 / R459 -> R430 / R460, en_from GND -> P1_CHG_EN / P2_CHG_EN, en_extra REMOVED (no harness pin on the EN net any more).
- enable_pins U407.3 / U437.3 names text only. default_build D1201 and D306 source texts (stale LM74910 / bidirectional wording, critic M8).
- not_covered: the INT-004 line rewritten to what R23 now covers.

**Removed (parts gone, item 5 of the review):** R4 'Starlink force-on level at the switch line, jumper JP1203 fitted'; default_build JP1203 open; fallback_wiring 'Starlink force-on jumper JP1203 to the Pi 3.3 V', 'Starlink force-on resistor R1228 on the switch line', 'Starlink force-on series resistor R1228 behind the jumper'. Their guard (nothing may pull the dish IN up) is held by R2 (seed X07 re-targeted and caught).

**Script changes (`scripts/intent_rules.py`, R23 only, stricter):** (1) an other_sources circuit whose connector is the SAME PART as any battery / pack connector of the netlist FAILS ('a pack plug mates with it fully'); same connector series with another circuit count is printed as a NOTE (J201 PV, connectors.md note A); (2) an other_sources row whose net no pack can reach and that cannot feed a pack FAILS (stale row; this is what makes 'classified row U1201 deleted' visible to the self-test). Self-test: 76 of 76 single table edits give a new FAIL.

**Seeded faults (`scripts/intent_seed_faults.py`):** added V6j (J1201 back to the dock part, R23), V6k (U1201 row deleted, R23), V6l (C1201 low side to board GND, R12: critic's missed seed), V6m (R1206 47R -> 4.7k, R4: critic's missed seed), V6n (D1202 not fitted, R16), V6o (R1025 to GND, R12), V6p (R1024 165k -> 300k, R4); B03 (R1208 4.7k -> 47R) no longer a blind spot (R4); V6h re-targeted (Q405 row en_from GND, R23); X07 re-targeted (2.2 k from PI_3V3 to SL_SW_EN, R2); X11 retired (R1228 removed). New helper rules_row_set.

### V6c (2 Dec 2026, night): DECISIONS D-030 applied (HAT EEPROM cut, panel button to the Pi's J2 pads, dedicated timer pet). Not committed; nothing approved. Rows of `state/intent/rules.yaml` and checker code changed

Netlist 398 parts / 183 nets / 374 fitted -> 392 / 182 / 366. Rule failures 30 -> 30 (the same 30 lines; `overnight/checks/intent_rules_v6c.txt`).

**Removed (rows):**
- R3 bus `pi_id` whole (nets PI_ID_SD / PI_ID_SC, 3.9 k pull-ups to PI_3V3, device U1101 at 0x50 with its A2/A1/A0 strap table, others J1001): the bus and the EEPROM are gone.
- R3 bus_A `others: [U1004]`: the timer's DONE left SCL. STRICTER: U1004 back on SCL is now an R3 FAIL (seed N04).
- R9 supply_pins U1101 (cat24c32 row 8 VCC).
- R12 relation `same: [U1004.4, U1003.6]` (DONE on the bus-A clock): REPLACED by the two pet rows below.
- R7 'Pi GPIO on the harness': pins J1001.14 and J1001.15 taken out (they are the J2 button lines, not Pi GPIOs any more; typed 5.3 V ASSUMED, so they would fail a 3.3 V domain). Their guard moves to the new R24 (stricter: nothing at all may sit on them). J1001.13 stays (now GPIO26, the pet).

**Changed (rows):**
- R5 connectors J1001: 13 PI_ID_SD -> PI_TMR_PET, 14 PI_ID_SC -> PWRBTN_A, 15 BTN_N -> PWRBTN_B. J1701: 3 UI_BTN -> PWRBTN_A, 4 GND -> PWRBTN_B (neither button contact on board GND).
- R7 TPL5010 domain: source text only (DONE now from GPIO26 through R1026).

**Added (rows):**
- R2 mcu_enable_nets PI_TMR_PET, off_below 0.98 V (DONE VIL 0.3 x VDD at 3.267 V; tpl5010.md p.6, tps709.md p.5).
- R12 relations: R1026 between J1001.13 and U1004.4; R1027 between J1001.13 and GND; same [J1701.3, J1001.14]; same [J1701.4, J1001.15].
- R16 default_build: D1701 not_fitted, D1704 not_fitted (ESD on the J2 lines OPEN until bench B-J2); R1701 fitted (LED anode resistor); R1703 fitted (LED gate pull-down); R1027 fitted (pet pull-down).
- R24 isolated_nets (NEW RULE, two rows): the net of J1701.3 holds exactly J1701.3 + J1001.14, the net of J1701.4 exactly J1701.4 + J1001.15, plus D1701.1 / D1704.1 only while not fitted; any other pin (fitted part, rail, GND, GPIO) or a member off the net FAILS. Source: power-button docs line 30 (a NO switch bridging the two pads), J2 details NOT FOUND.
- not_covered: the J2 lines (pad levels, press timing, the harness tail, ESD against J2) are a bench item, not a rule.

**Script changes:** `scripts/intent_rules.py` new function `r24_isolated` (R24), added to RULES; nothing else touched. `state/calcs/wake_timer.py` (+ .md): pet on GPIO26 through R1026 / R1027; three new checks (DONE low against the pad pull-up bound 0.44 < 0.98 V; Pi high within VDD + 0.3 V 3.465 <= 3.567 V; DONE clamp current with the timer unpowered 3.17 <= 4.0 mA), all PASS.

**Seeded faults:** re-targeted S05c (text only: circuit 14 is now PWRBTN_A), S21 (R1705 gone: pet pull-down R1027 to +5V_PI, R7), N04 (U1101 gone: U1004 DONE back on I2C_A_SCL, R3). Added V6c1 (J1001.14 and .16 swapped: button onto the LED GPIO, R24), V6c2 (J1701.4 to GND, R24), V6c3 (R1701 not fitted, R16), V6c4 (D1701 fitted before the bench check, R24), V6c5 (R1027 not fitted, R2), V6c6 (10 k from PI_3V3 on PWRBTN_A, a sense put back on J2, R24). Result: 186 of 186 caught by the intended rule (was 180 of 180), 11 known blind spots unchanged, self-tests failed 0 (`overnight/checks/intent_seed_faults_v6c.txt`).

### V6d (2 Dec 2026, night, last netlist batch before the freeze): recovery timer removed, test pads, rule R25. Not committed; nothing approved

Netlist 392 parts / 182 nets / 366 fitted -> 390 / 177 / 364. Rule failures 30 -> 30 (the same 30 lines; `overnight/checks/intent_rules_v6d.txt`). Decision line: `state/DECISIONS.md` D-030 V6d line (wake timer removed, agent's call for simplicity, critic v6b H2 / M1; owner exception).

**Removed (rows; 23 lines, each listed with what it held in `overnight/checks/rules_v6d_removed_rows.txt`):** R2 mcu_enable_nets PI_TMR_PET; R4 set-point 'Pi recovery timer interval (TPL5010 REXT R1024)'; R7 logic domain 'Recovery timer TPL5010 pins'; R9 supply_pins U1004, U1005; R12 relations R1025 (RSTn to EN), R1026 and R1027 (pet line), same [U1004.1, U1005.5], same [U1005.1, VLOAD] (and one comment line); R15 rail_sources 'recovery timer 3.3 V from VLOAD'; R16 default_build R1027 fitted, R1025 fitted. Every removed row names only removed parts or nets.

**Changed (rows):** R5 connectors J1001 circuit 13 PI_TMR_PET -> NC (an empty circuit carrying any net now FAILS, seed V6d7); R7 'Pi GPIO on the harness' pin J1001.13 taken out (no longer a GPIO); comment on bus_A text only.

**Added (rows):** **R25 test_pads (NEW RULE; ground truth 16.3, critic v6b M9):** a fitted TP pin on every rail (the `rails` table and every `rail` of `rail_sources`, read by the script) and on the net of every IC enable pin listed in `test_pads.en_pins` (20 rows: TPS56837 EN, PCA9306 EN, BQ25756 CE, TPS2553 EN, BTG7016A IN and DEN, LM74502 EN/UVLO, the 13 LM74700 EN pins, each with its datasheet pin row). Safety net that a table edit cannot switch off: any net NAMED like an enable (_EN, _ENP, _CE_PIN, _DEN, _DENP) needs a pad on itself or across ONE fitted resistor on a listed enable net (never across a resistor to a rail: that hole was found by seed V6d4 and closed before saving). One exemption with its reason: PI_5V_ANODE (U1002 EN tied to its own ANODE, not a control line; metered at TP1001 through the 1 mohm link); a stale exemption FAILS. Not covered: 16.3's 'every I2C bus and every analog sense line'.

**Script changes:** `scripts/intent_rules.py` new function `r25_test_pads`, added to RULES, docstring rows for R24 / R25; nothing else touched. `scripts/intent_seed_faults.py`: helper `move_new` (puts a pin that is in `nc` onto a net).

**Seeded faults:** re-targeted because the timer is gone: S21 (LED-gate pull-down R1703 to +5V_PI, R7), N04 (TPS2553 EN U1401.3 on the bus-A clock, R3), V6o (BTG7016A IN pin straight on SL_SW_EN, bypassing R1201, R12), V6p (Pi FB R1020 1.00k -> 10.0k, R4), V6c5 (R1703 not fitted, R2). Added V6d1 to V6d7: TP1005 deleted (R25), TP1205 deleted (R25), TP1403 moved to GND (R25), table edit deleting the U1001.1 row plus TP1005 deleted (R25, name check), stale exemption added (R25), TP407 not fitted (R25), empty J1001.13 put on PI_3V3 (R5). Result: `overnight/checks/intent_seed_faults_v6d.txt`.

**Netlist additions (block files):** TP1005 PI_5V_EN, TP1006 PI_ISO_EN (B10); TP114 CHG_CE_PIN (B01); TP1403 AM_EN (B14); TP1203 SL_IN, TP1204 SL_DENP, TP1205 SL_OUT (B12). Same pad as every TP on the board (`TestPoint_Pad_D1.5mm`, `state/footprints.md` test-point row; no BOM part).

## Floorplan checker changes for Adi to review (2 Dec, V4)

Checker version **V7c**: `scripts/floorplan_pack_v7.py` (wrapper) + `scripts/pack_checks7.py` (new checks) + `state/placement/underside_V6.json` (underside limits) + `scripts/pack_seed_faults_v7.py`. The older checker files (`floorplan_pack.py`, `pack_checks5.py`, `pack_checks6.py`, `outline.py`, every `pack_seed_faults*.py`) are byte-identical (`git diff` empty); V7c loads them and installs its own functions over two of theirs at run time. Not committed. Not reviewed by a critic. `.venv/bin/python scripts/floorplan_pack_v7.py --tables` prints every table below from the code.

**No limit was relaxed.** One older rule is NOT APPLIED on outline V6 and is listed as item U0; one group of older chains is replaced because the power flow they describe no longer exists (item C0). Everything else is added or stricter. The other 32 checks print the same text, character for character, under the older checker and under V7c on all three layouts below.

Why (PACKING.md R19.4): the older `flow` and `balance` start at net `BATA_P`, renamed `BATA1_P` on 2 Dec, so they failed on any layout. A plain rename would have been worse than the failure: the older derivation follows not-fitted links, so it would have walked each pack to the bank through the fallback links JP302 / JP322 / JP401 / JP431 and never looked at a cell (seen in a trial run: `J301 > F301 > Q301 > Q302 > JP302`).

### Chains (check `flow`, replaced)
- C0 REMOVED: 'battery A to dock R', 'battery A to dock L' (and the A2 pair) of `pack_checks5.CHAINS`. Source: D-026 item 2, D-028 item 1: a dock is a pack; that current would be one pack charging another. The docks are covered by C1 and C2.
- C1 ADDED, 4 charge chains: 'PV to pack A1 / pack A2 / dock R pack / dock L pack' = J201 (PV_CONN_P) to J301 (BATA1_P), J321 (BATA2_P), J401 (P1_PORT), J431 (P2_PORT). Each must pass JP101 and the pack's own charge FET (Q307, Q327, Q405, Q435) and may not touch BAT_BANK or another pack's node. Source: `pack_isolation_a2.md` 1.1 drawing; nets and pins `B02_pv_input.yaml`, `B03_hub.yaml`, `B04_ports.yaml`; the FETs are found from the netlist at run time (source on CHG_BUS, drain on the pack node).
- C2 RENAMED / RE-DERIVED, 8 discharge chains: 'pack A1 / pack A2 / dock R pack / dock L pack to Starlink / to the Pi' (were 'battery A / A2 to Starlink / the Pi'; the two dock packs are new sources). Each must pass one of the pack's own discharge FETs (Q305 / Q306, Q325 / Q326, Q403 / Q404, Q433 / Q434) and R501, and may not touch CHG_BUS or another pack's node. Same sources.
- C3 ADDED: every chain is derived through FITTED parts only (`dnp` in the netlist or the module file is no path). Source: `B01_charger.yaml` JP103 / JP104, `B03_hub.yaml` JP302 / JP322, `B04_ports.yaml` JP401 / JP431 "NOT FITTED".
- C4 ADDED: on CHG_BUS, BAT_BANK and the four pack nodes the bus between two modules is the run of strips that really joins them (ends the layout enters, strips that touch, junctions), not the nearest strips of the net within 12 mm (`pack_checks5.CHAIN_GAP`, which stays for every older net). Source: the rule `pack_checks6.check_rails` already uses for supply rails.
- C5 UNCHANGED, carried over: bus not drawn, doubled copies joined, per-bus plan target, chain drop / loss / return budget, Starlink bank node to header and back 15 mohm (`starlink_direct.md` line 217), +5V_PI 2.0 mohm each way (`pi_rail.md` line 45), doubling-back as a WARNING (D-023). One tightening: a bus gets its plan target once per chain (the older code gave one per corridor of the bus).

### Design currents and widths of the new buses (check `flow`, also applied in `balance`; added)
- I1 CHG_BUS: 8.5 A, 3.8 mm. Source: `_shared.yaml` CHG_BUS i = 8.5; `trace_widths.md` row "Charger output: CHG_OUT, CHG_BAT 8.5 A". Every branch at the full figure: all of ICHG can enter one pack (`pack_isolation.md` section 3, table row "Charging, 2 to 4 packs"). The old bus in this place (VBAT_SYS) was 8.0 A, 3.5 mm.
- I2 PK_A1, PK_A2 and the BAT_BANK branch of each A cell: 10 A, 4.7 mm. Source: `_shared.yaml` PK_A1 i = 10, `B03_hub.yaml` PK_A2 i = 10; `trace_widths.md` row "Battery A after the fuse 10 A". STRICTER than the copper it replaces (BANK_A1 / BANK_A2: 7 A, 2.9 mm). **OPEN for Adi / the netlist owner:** if 7.3 A (the pack limit) is meant, the netlist `i` must say so; the checker reads it at run time.
- I3 P1_PK, P2_PK and the BAT_BANK branch of each dock cell: 12 A, 6.1 mm. The netlist says i = 7.0; the older checker tested this copper (BAT_BANK_P1 / P2) at 12 A, and the higher figure is KEPT (`pack_checks7.OLD_FLOOR`).
- I4 each such bus must be entered at that current or more and be that wide at its narrowest (0.05 mm tolerance, as the older width tests). The older width test follows the ENTERED current, so a bus entered low passed it.

### Resistance budgets (check `flow`; method unchanged: plan length target of PACKING.md R10.1 at the `trace_widths.md` width, 1 oz outer, 20 C)
- B1 ADDED, charger rail to each pack (all CHG_BUS bus copper from JP101 to that pack's charge FET): 30 mm at 3.8 mm = 3.88 mohm (33 mV, 0.28 W at 8.5 A). Source: R10.1 row "Charger to shunt (VBAT_SYS) under 30 mm", INHERITED because CHG_BUS took that bus's job. **OPEN: R10.1 has no V4 row; a dock cell more than 30 mm of copper from JP101 fails until the plan's owner writes one.**
- B2 ADDED, A pack: pack-node bus + BAT_BANK branch TOGETHER: 30 mm at 4.7 mm = 3.14 mohm (31 mV, 0.31 W at 10 A). Source: R10.1 row "Stage to bank bar (BANK_A1, BANK_A2) under 30 mm": one old bus is now two in series and they share the one target. The old figure was 5.08 mohm (30 mm at 2.9 mm, 7 A).
- B3 ADDED, dock pack: pack-node bus + BAT_BANK branch TOGETHER: 40 mm at 6.1 mm = 3.22 mohm (39 mV, 0.46 W at 12 A). Source: R10.1 row "Bank bar to port 1, to port 2: 40 mm". Same figure as the old BAT_BANK_P1 / P2 target, now covering both buses.
- B4 UNCHANGED per-bus targets: PV_CONN_P 2.38, PV_POS 4.76, BATA / BATA2 3.39, PORT1 / PORT2 1.21, VLOAD_SL 8.19, SL_VIN 3.07 (15 + 30 mm, D-022), VLOAD_PI 36.86 mohm.
- B5 ADDED: VBAT_SYS (4.21 mohm) is tested directly, because no V4 chain passes it any more (outside the bar it is only the fallback path of JP104, not fitted).

### Required buses (check `corridors`): NOT changed
- R1 `floorplan_pack.REQUIRED` is as it was: PV_CONN_P, PV_NEG, PV_POS, VBAT_SYS, BATA, BATA2, BAT_BANK_P1, BAT_BANK_P2, PORT1, PORT2, VLOAD_PI, VLOAD_SL, SL_VIN, 5V_PI at their old widths and currents. The V4 buses are required by NET through C1 / C2 / C4 (a chain whose bus is missing fails `flow` by name), not by corridor id, so a layout cannot satisfy them with a name.
- R2 **OPEN, not changed:** VBAT_SYS is still required as an 8 A, 3.5 mm bus although in V4 it only serves the not-fitted fallback link JP104; BATA / BATA2 are still 7.0 A, 2.9 mm although the netlist says 7.3 A (3.1 mm); PORT1 / PORT2 are still 12 A although the netlist says 7.0. Each is an older figure I was told to leave; the owner decides.

### Pack balance (check `balance`, replaced)
- P1 UNCHANGED model and limit for the two A packs alone: paths 16.2 / 21.5 mohm, limit 64 % (`two_pack_a.md` lines 40, 182), now on the V4 path header > stage > pack node > own discharge FETs > R501.
- P2 ADDED, four sources: for each pack, its own path at the low corner and the other three at the high corner, plus the drawn copper; limit 64 % for every pack. Sources: model `mixed_bank.md` section 1, path tables its section 0 (A 16.2 / 41.5 mohm, wing 23.1 / 107.2 mohm); limit `two_pack_a.md` line 182 (7 A at 10.9 A), applied to the wings because their continuous limit is the same 7 A (`mixed_bank.md` section 7 table). Without board copper the code gives 59.1 % (LF-H) and 42.9 % (wing), the calc file's 59 % and 43 %.
- P3 ADDED: a pack whose header is in the netlist and not on the board fails (the older check passed "one battery input"); every path must pass its own discharge FETs; the buses on it must meet I1 to I4.
- P4 **OPEN:** the path tables were written before V4 (no discharge-FET pair in them; an equal resistance added to every path only lowers the worst share); the LM74700's 20 mV regulation at light load is not modelled (bench T12). The four-source limit is far from binding: it took three buses narrowed to 0.05 mm to reach it in the seeded run.

### Isolation (check `isolation`, added)
- S1 the pack table of `pack_checks7.py` must equal the netlist: four pack nodes found from the FET pins, each header pin on its net, JP101 fitted on CHG_BUS. A renamed net now fails by name. Source: `state/intent/*.yaml` at run time.
- S2 every diode FET of every cell placed and not marked `dnp`.
- S3 per pack, a charge walk and a discharge walk through fitted parts (the rules of C1 / C2).
- S4 no copper joins two of PK_A1, PK_A2, P1_PK, P2_PK, CHG_BUS, BAT_BANK, VBAT_SYS: a strip touching a pad, lane, via field or strip of another of them, a junction shared by two of them, an end entered on another of them. Source: D-026 item 2, `pack_isolation_a2.md` 1.1. The walk between packs at netlist level stays with `scripts/intent_rules.py` rule R23.

### Underside (check `underside`, added; table `state/placement/underside_V6.json`, every figure from CAD_SYNC exchange 75)
- U0 **THE ONE OLDER RULE NOT APPLIED:** `floorplan_pack.UNDER_YB_MAX` ("no underside box above Yb 43.9, flat step") on outline V6 only. Why: it is a feature of envelope v3; `outline_V6.json` says `envelope: none` and exchange 75 says the 3.5 mm is clear over the whole outline. No layout on V6 has ever had an underside box, so no earlier result changes. Every other `under` rule stays (layout `one_sided` flag, 5.0 mm module height, 1 A, no connector, relay strip for test pads, 0.5 mm from solder joints, solid inner 2, Pi buck copper), and so do `posts` (box 0.5 mm clear of a post) and `under parts`.
- U1 part height 1.5 mm or less, from the part's `h` in its module file.
- U2 5.0 mm or more from every post centre, measured to the courtyard (older rule: 3.5 mm).
- U3 1.0 mm clear of Xb 170.8..174 / Yb 27.5..33.5 and Xb -22..-20.8 / Yb -10..-5.
- U4 nothing in Yb 0..3. **ASSUMED:** over every Xb (exchange 75 gives no span). OPEN for CAD.
- U5 below Yb 0 (both legs, PV overhang) only R, C, L, FB references. **ASSUMED:** diodes, links, test pads are not "passives". OPEN for CAD.
- U6 no part on a bottom-layer bus or lane of a net it has no pad on, nor on the bottom copy of a module's power lane.
- U7 no part on a bottom ground-return strip; the bottom ground fill of the `returns` check (same 1 mm grid, same obstacles, same 25 mm2) must not fall into more pieces when the underside courtyards are cut out of it. **MY reading:** the whole courtyard is taken as a cut-out (strict).
- U8 a module file that marks single parts for the other side fails (the checker places whole modules on one side).
- U9 not checked, printed in the table: coat both sides; board sag; the lead stand-in at Xb 30.7..35.3 (inside the Yb 0..3 strip).
- U10 **OPEN, nothing added:** no rule keeps underside parts out from under the thermal-via fields of top-side FETs (the cell's small parts under its FET row, R19.5); exchange 75 does not speak of it and the older `under bus` rule covers buses only. `outline_V6.json` still says `one_sided: true` and "nothing fitted under the board" in its typed `rules` text (not read by any check; not edited). R19.4 items 3 and 4 (spare buses skipped through `dropped`; HOT_PARTS and lid blocks do not know the twelve cell FETs) are untouched.

### Results with V7c (files `out/V7c_*`)
- Three layouts, older checker run today against V7c, per check: `out/V7c_old_vs_new.txt`. The 32 untouched checks have the same result and the same text on all three. **Nothing that failed under the older checker passes under V7c.** `flow` and `balance` still fail on all three, now for reasons in the layout:

| Layout | Older checker today | V7c | `flow` / `balance` under V7c fail on |
|---|---|---|---|
| V6_D96 (round-18 modules) | 30 pass / 4 fail (corridors, flow, shared nets, balance) | 31 / 5 of 36 (+ `isolation` FAIL, `underside` PASS) | a layout from before V4: no cells on the board, every pack reaches the bank and the charger without one (`out/V7c_V6_D96_check.txt`) |
| V7_D96 | 21 / 13 | 23 / 13 of 36 (`isolation` PASS, `underside` PASS) | flow: 4 buses not drawn, 12 entered under their design current, 8 too narrow, 10 over a V4 target, 4 Starlink round trips over 15 mohm, 9 chain budgets; balance: 18 findings of the same two kinds (`out/V7c_V7_D96_check.txt`) |
| V7_D112 | 24 / 10 | 26 / 10 of 36 (`isolation` PASS, `underside` PASS) | flow: 4 not drawn, 9 under current, 7 too narrow, 9 over a V4 target, 4 Starlink, 1 older bus over its plan target, 8 chain budgets; balance: 12 findings (`out/V7c_V7_D112_check.txt`) |

- What the V7 layouts' findings mean: PV_POS is not drawn; the charger rail reaches A2 and dock L only as 0.5 mm supply-rail strips; dock R's pack node and dock L's bank branch likewise; the A pack-node strips are 3.0 mm at 7 A against the netlist's 10 A (item I2); the charger rail to A1 is 4.48 mohm against 3.88. The two-A-pack share is 58 % and the four-source worst share 53 % at D 112 (both inside 64 %), but `balance` fails because the copper those figures stand on is not bus copper.
- Seeded faults (`out/V7c_seeded_faults.txt`, `scripts/pack_seed_faults_v7.py`): **34 of 34** faults for the new and replaced checks caught on `layout_V7_D112.json` (a pack node sent straight to the bank in three forms, cell removed, cell not fitted, netlist net renamed, CHG_BUS missing to A1 and to dock R, CHG_BUS starved by width and by entered current, CHG_BUS and node + bank over budget, balance of two and of four sources, a pack header missing; underside: control passes, then 2.0 mm part, 3.0 and 4.5 mm from a post, IC on a leg, part in Yb 0..3, on a bottom bus, on a ground-return strip, ground fill cut, 0.5 mm from a 2.1 mm zone, part marked for the other side, and three older rules shown still alive). The older lists of rounds 5 to 14, older checker against V7c: on `layout_G2_192x112.json` (round-18 modules) the older checker catches 64, V7c catches the same 64 (one under its V4 chain name), 0 lost; on `layout_V7_D112.json` 29 and 29, 0 lost, V7c catches 1 more.
- Limits of this evidence: there is no passing V4 layout, so "caught" means the check fails with words its unseeded line did not hold (the rule of the older seed scripts); the control for the underside rules is a test module, not a design module; the older lists could only be re-run against today's netlist, on which the older `flow` / `balance` already fail for A1.

## Floorplan checker changes for Adi to review (2 Dec, V6)

Checker version **V8** (round 21): `scripts/pack_checks8.py` + wrapper `scripts/floorplan_pack_v8.py`; seeded faults `scripts/pack_seed_faults_v8.py` (output `out/seeded_faults_V8.txt`). V7c (`pack_checks7.py`, `floorplan_pack_v7.py`, `underside_V6.json`) and every older checker / seed file are untouched; V8 installs V7c unchanged and changes ONE thing. `.venv/bin/python scripts/floorplan_pack_v8.py --tables` prints the table below from the code.

- L1 (check `corridors`, required small lanes of `floorplan_pack.SMALL_LANES`): a lane is NOT ASKED when none of its defining parts is in `state/intent/B*.yaml` at run time (so it comes back by itself if the part returns):
  AON_PV, AON_BAT (U701, always-on buck, B07 removed by D-029); 3V3_AON (U701 / U801); USB (J1801 / U801, B08 removed); P1_SENSE (U402 / U401), P2_SENSE (U432 / U431) (dock port switches removed, D-029 item 2). TS and 5V_AM are still asked.
- Not changed: every limit, budget, chain, bus, width and current. V7c already derives the pack table, the diode FETs and the V4 chains from the netlist at run time; it ran on netlist V6 without a change (`isolation` PASS on layout_V9_D96 with the four V6 packs). `floorplan_pack.REQUIRED` is unchanged: in V6 PORT1 / PORT2 = header to fuse (P1_PORT / P2_PORT), BATA / BATA2 = header to fuse, BAT_BANK_P1 / P2 = dock cell drains to the bank lane, VBAT_SYS = the NOT FITTED fallback path JP104 -> R501 (R2 of the V4 list still OPEN).
- Seeded faults: 5 of 5 caught on `layout_V9_D96.json` (TS lane deleted; 5V_AM lane deleted; U701, U402, J1801 put back into the netlist in memory: the dropped lanes are asked again). Limit of this evidence: no V6 layout passes, so "caught" means the `corridors` line gains the named words.
- OPEN, not changed: the humidity-sensor rules (`metal`: 25 mm from a power part, 30 mm from the vent) cannot both be met on outline V6 while a dock cell's FETs stand at the band's left end (PACKING.md R21.5); HOT_PARTS / lid blocks still know nothing of the twelve cell FETs (R19.4 item 4).

## Rule changes for Adi to review (3 Dec, V6e)

Netlist V6e = V6d + four value / assignment / typing changes, no new circuit: J1001 +5 V on four circuits, BTG7016A I2t curve 3 (R1205 21.5 k), power nets re-typed at what their sources deliver, energy budget without the recovery timer. Nothing approved; every change carries 'V6e' in its source text.

### rules.yaml (state/intent/rules.yaml)
- R4 setpoints, "Starlink switch I2t curve resistor RI2t": expect 9.76 -> **21.5** k (curve 3, window 20.74 to 22.46 k, IDC 5.5 / 6.1 / 6.7 A, btg7016a-1epw.md p.55; calcs/starlink_hss.md section 3). Drift guard only, as before.
- R5 connectors, J1001: circuit 8 AM_EN -> **GND**, 9 NC -> **+5V_PI**, 10 NC -> **+5V_PI**, 13 NC -> **AM_EN**. Why: the Pi buck's valley limit (9.8 A max, pi_rail.md) over two +5 V circuits was 4.9 A each against 4.5 A (UF3-PS p.8, 20 AWG, 24-circuit column); over four it is 2.45 A (54 %, 68 % of the derated 3.6 A). GND on 8 keeps "the only row neighbour of +5 V is GND" (8 beside 9, as 18 beside 19). J1001 has no empty circuit left.
- R7 logic_domains, "Pi GPIO on the harness": pin J1001.8 -> **J1001.13** (AM_EN moved).
- R18 connector_ratings J1201 and J1001: source text only (the J1201 net figure 8.3 -> 6.7 A; J1001 "four circuits"). Every `amps` and `current_derating` unchanged.
- Nothing removed, no limit, window, derating or exemption changed. No accepted_open entry added.

### Calc checks (state/calcs/*.py), extended, none weakened
- trace_widths.py: the charger share in a bus fault (BAT_BANK, VBAT_SYS, GND, VLOAD, HUB_LD_SRC, PK_*, P*_PK) is now max(no-firmware pin ceiling 2.32 A, Pi register ceiling 8.03 A) (was the pin ceiling only); the dock group split into header nets and pack nodes; R1205 check reads the chosen curve from starlink_hss.md; new section 2.5 (fuse I2t against the copper, adiabatic, typical melting I2t 102 A2s, LPM p.1).
- protection_coordination.py: C3 / C4 use the 25 C holding current (the highest) + the Pi-ceiling charger share (were 45 C + pin ceiling); C4 status is computed (was a fixed FAIL); J1001 count check 4 / 4 (was 2 / 3); C7 compares the Pi design load 5 A and the typed copper separately; the A-pack limit is read from the BATA1_P note (LF-H 7 A, D-018) instead of the net's `i`; new section 4a (7.5 A fuse option, rejected).
- thermal.py: pack limits read from the notes (the nets' `i` is now the fuse-held figure); R1205 check reads the chosen curve.
- starlink_hss.py: J1201 = 10 A (JST VH, was 10.5 A, the withdrawn Mini-Fit figure); the curve is picked by rule (IDC min >= 5.00 A, IDC max <= 0.8 x 10 A, Tj at IDC max <= 130 C in 70 C air) over all six curves; start-up section 3.1 added.
- energy_v6.py: timer row and forced wakes removed.

### Seeded faults (scripts/intent_seed_faults.py)
- X08 re-targeted (R1205 21.5k -> 97.6k); V6d7 re-targeted (J1001.13 is no longer empty: +5 V circuit 9 dropped back to nc).
- Added V6e1 (R1205 back to 9.76k, R4), V6e2 (AM_EN / GND exchanged back, R5), V6e3 (back to two +5 V circuits, R5), V6e4 (SL_OUT typed 8.3 A, R18).
- Added blind spot V6e5: a net typed below what its sources deliver is not seen by intent_rules.py; trace_widths.py 2.4 and protection_coordination.py C3 / C4 / C7-cu own it.

## Rule changes for Adi to review (3 Dec, V6f)

Netlist V6f = V6e with item 4 (net current typing) revised; items 1, 2, 3, 5 of V6e kept. No new circuit, no value change. Nothing approved.

### The typing rule (new, written at the top of state/calcs/trace_widths.md section 2.0)
- Continuous design current of a net = the largest current its sources and loads drive in operation, each LOAD overload up to its own limiter (BTG7016A curve 3, 6.7 A; Pi buck limit 9.8 A referred to the bus at the UV-cut minimum 9.36 V and 94 % efficiency; TPS2553 inside the Pi rail; charger at the Pi ceiling 8.03 A where charge flows). Pack node: max of charge in, the pack alone, pack + charger together; the pack share capped at its fuse hold.
- Bolted shorts on the copper: fuse I2t (trace_widths.md 2.5). The fuse-held resistive bus fault (V6e's typing, 44.1 / 52.1 A) is a residual risk, owner exception (2.6).

### rules.yaml
- No change. R18 sees the same figures on its connectors (P1_PORT / P2_PORT stay 11.1 A: the R18 J401 / J431 failures stay).

### Net `i` (block files; the netlist is rebuilt)
- BAT_BANK, VBAT_SYS, VLOAD, HUB_LD_SRC, GND: 52.2 -> **12.6 A** (V6d 15 / 15 / 12 / 12 / 15).
- PK_A1, PK_A2, P1_PK, P2_PK: 19.1 -> **12.6 A** (V6d 10 / 10 / 7 / 7).
- BATA1_P, BATA2_P, P1_PORT, P2_PORT: **11.1 A kept**, basis now min(load sum, fuse hold) (V6d 7.3 / 7.3 / 7 / 7).
- Not changed: PV 7.4, SL 6.7, Pi rail and switch node 9.8, CHG 8.5 (the 20 A firmware-defect flag stays).

### Calc checks (state/calcs/*.py), extended, none weakened
- trace_widths.py: reads the Pi buck output band (pi_rail.md), the EN stop spread (pi_uv_cut.md) and the efficiency figures (tps56837.md section 8); computes the load sum and the pack figures; STOPS if the bank / GND / pack nets are not typed at those figures rounded up to 0.1 A; section 2.5 adds the doubled-layer rise and the I2t width per layer; section 2.6 holds the residual-risk table. Pi branch row 2.7 -> 5.9 A.
- protection_coordination.py: C3 / C4 compare the copper with the trace_widths.md 2.2 figures (read from it, with a consistency check), not the fuse-held fault; the residual risk is a short-answer line. Row count and status counts unchanged (54: 29 / 13 / 12).
- thermal.py: Q601 / Q602 at 12.6 A; new row Dd at the pack node design current 12.6 A (one FET of the pair: 105 % of the 12 A rating, over the 80 % rule if the pair does not share; sharing NOT ON FILE).

### Seeded faults
- No seed added or re-targeted (no seed read the bank figures). V6e5 blind spot unchanged: typing below the sources is owned by trace_widths.py (now a STOP check) and protection_coordination.py C3 / C4.

## Rule changes for Adi to review (3 Dec, V6g)

Netlist V6g = V6f + the netlist side of the plan-freeze review (`state/CRITIC/2026-12-03_plan_freeze.md` fixes 1 to 4 and M2). No new circuit; no net `i` changed. Nothing approved; every change carries 'V6g' in its text.

### rules.yaml (state/intent/rules.yaml)
- **New table `flex_caps` and new rule R26** (fix 2, H2): every ceramic capacitor with a pin on a battery-connected net (BAT_BANK, VBAT_SYS, VLOAD, HUB_LD_SRC, the four pack nodes, the four pack / dock leads, CHG_BUS, CHG_OUT, CHG_BAT, CHG_VIN, CHG_VIN_DAMP, PV_CONN_P, PV_POS, SL_VIN, SL_OUT) is a listed soft-termination part (`soft_parts`: Murata GCJ, LCSC number, capacitance / voltage / size must equal the value text) or is in an `open` group. Each OPEN group is one FAIL line every run (6 today, 36 fitted capacitors); not accepted. A `placement` note is required on each in-scope capacitor (block files only).
- R5 connectors J1001: circuits 9, 10 `+5V_PI` -> `NC` (two +5 V circuits, M2).
- R18 connector_ratings J1001: amps 4.5 -> **3.5** (22 AWG, 24-circuit column, UF3-PS p.8: the Pi-end C-Grid III terminal takes 22 AWG at most). J1001 now FAILS R18 (4.9 A per circuit at the buck limit, 175 % of the derated 2.8 A): the owner exception of ARCHITECTURE_V6.md.
- Nothing removed; no limit, window, derating or exemption relaxed. accepted_open still empty.

### intent_rules.py
- R26 added (see above). No other rule changed.

### Calc checks (state/calcs/*.py), extended, none weakened
- trace_widths.py (fix 4, M3): the bus load list is READ from the netlist (`classify_bus`): every fitted part on BAT_BANK / VBAT_SYS / HUB_LD_SRC / VLOAD must be a capacitor or test pad, a resistor of 1 k or more (counted against the 50 mA small-load allowance), a discharge ideal diode or its controller (read from rules.yaml pack_isolation), a declared bus part (R501, Q601, Q602, U601), a declared small load (U501, R502, R503, D301, JP1001) or a load with a declared limiter (U1201 BTG7016A, U1001 TPS56837); anything else STOPS the script; a declared part missing or with another part number STOPS it. The load sum is the sum of the found limiters (12.59 A, unchanged). `--self-test`: 6 seeds (critic S4 switch, 100 ohm resistor, FET load switch, Pi buck part changed, dish switch removed, resistor loads over the allowance) all STOP, a capacitor control passes (`overnight/checks/trace_widths_selftest_v6g.txt`).
- trace_widths.py (fix 1): widths at 2 oz outer (D-031); 1 oz and 1 oz inner kept as columns; I2t table and bank copper rule at 2 oz (2.0 mm per side doubled).
- protection_coordination.py: J1001 count check 4 / 4 -> 2 / 4 (V6g design). C7-lim now FAILS (4.9 A per circuit against 3.5 A): 54 rows 28 PASS / 14 FAIL / 12 UNVERIFIED (was 29 / 13 / 12).

### Seeded faults (scripts/intent_seed_faults.py)
- Added V6g1 to V6g7 (R26: standard part back on a bank capacitor, wrong LCSC number, value against part, a new unlisted ceramic on VLOAD, a capacitor dropped from the OPEN list, placement note removed, BAT_BANK dropped from the rule's nets) and blind spot V6g8 (critic S4: owned by trace_widths.py, seeded there).
- Re-targeted V6e3 (J1001.9 given +5 V again) and V6d7 (J1001.19 left without a terminal): two +5 V circuits is now the design.

## Rule changes for Adi to review (3 Dec, V7)

Netlist V7 = V6g + critic `state/CRITIC/2026-12-03_schematic_readiness.md` C1 (D-032), M5 cuts (D-033), M7 (D-034), M4 parts (D-035). Nothing approved.

### rules.yaml: expectations corrected because the design changed on purpose (none relaxed for a part that stayed)
- **R15 "battery bus from the charger output" (VBAT_SYS from R102.2) removed** (critic M1): the charger moved to CHG_BUS on purpose in V4 (D-028); the "charger rail" and "pack node ... from the charger output" rows check the real design. Dock rows now pass via both FETs of the LM74800 pair.
- **R4 "charge current ceiling, default (Q106 off)" (expect 3.03 A) removed**; it duplicated the "no firmware" row (expect 2.212 A, kept, window unchanged); `calcs/charger_bq25756.md` section 2 now states R114 = 22.6 k / 2.212 A (critic M1).
- **R4 "charge current ceiling, Q106 on" removed** with Q106 / R115 / R116 (D-033); PWR-003's 8 A hardware ceiling is now a not_covered line and an owner exception.
- R4 "charge monitor U103 VBUS series resistor R160" removed with U103.
- R4 Pi 5 V row: expect 5.160 -> 5.106 V (D-034); window (PWR-007) unchanged; the row now passes.
- R4 dock EN rows rewritten for the LM74800: high level against V(UVLOR) max 1.267 V with 200 nA (lm7480.md p.5; was LM74700 2.6 V / 5 uA); fault rows with the 2.7 k pull-down (1.955 V, window 3.3 V unchanged).
- R2: P1_CHG_EN / P2_CHG_EN off level 0.5 -> **0.3 V** (LM74800 V(ENF) min: stricter); enable pins U407.3 / U437.3 -> U407.6 / U437.6; Q106.G row removed. max_pulldown_ohm 5340 kept (its source text says the 0.3 V rows are held by their own pad-bound line).
- R3 bus A: pullups 1 -> **0** on the board (the Pi's fixed 1.8 k is the one set; one set per bus); devices U1003, U103, U1501 removed; J1001 named as the master; bus pi_link_pi_side removed (it is bus A now).
- R5 J1001 circuits 2 / 3: PI_SDA / PI_SCL -> I2C_A_SDA / I2C_A_SCL.
- R1: bank shunt neg end anchor Q601.D -> U1001.8 (same net, VBAT_SYS); charge-monitor pair removed.
- R7 SHT40 row, R9 rows U601 / U1501 / U103, no_supply_pin U1003, R25 pads U1003.8 / U601.1, R16 Q106 / R115 / R116: removed with their parts. R9 U407 / U437 rows rewritten for the LM74800 (VS, A, OUT caps, 0.1 uF each).
- R12: LM74700 rows of U407 / U437 replaced by 8 LM74800 rows each (A, common drain = C = VS = VSNS = SW, OUT, DGATE, HGATE, OV + GND, CAP cap, VS cap); U601 / Q601 / Q602 / U103 rows removed; VLOAD -> VBAT_SYS everywhere (rails row VLOAD removed).
- R26 flex_caps nets: VLOAD, HUB_LD_SRC removed (gone), **P1_DC_MID, P2_DC_MID added** (stricter); C412 / C442 left the OPEN group (now soft GCJ parts).
- R23 pack_isolation: U407 / U437 rows moved from ideal_diodes to the new table ideal_diode_switches (all twelve pins checked, q1 one-way, q2 a switch); classified U601 / U103 removed; **classified U1001 added** (worst case, joined all) and other_sources J1001.19 / .20 (+5V_PI) added: VLOAD merging put the Pi buck on a bus.

### intent_rules.py
- R23 extended for back-to-back ideal-diode switches (+ self-test edits for the new rows).
- **New rule R27 "off paths"**: every Pi-switched charge path is walked with every gate off (body diodes only); a path under 100 ohm is a FAIL; any IC a Pi enable reaches that sits on a pack node needs a row (coverage). A single LM74700-style path FAILS (seed V7a).

### Seeds
- Added V7a to V7f (R27 x3, R2, R9, R23), all caught. Re-targeted (parts removed or renamed): S09, S25, A07, A10, N10, Y04, Y05, Y06, Z03, Z04, Z11, Z16, Z22, V6h, V6i, V6g3, V6g4, W10, N14 (text). Retired: none.

### Calc checks
- New: `calcs/pack_isolation_v7.py`, `calcs/load_inrush_v7.py`; `gpio_map.py` rewritten for the Pi (fails on a double-booked GPIO, a wrong header pin or an enable over its off level). `reversed_pack_v6.py` V7 section 3b (docks: crowbar carries everything; LM74800 OUT pin at risk). `charger_bq25756.py` section 2 (22.6 k). `pi_rail.py` V7 bullet. trace_widths.py / protection_coordination.py / thermal.py still name U601 / Q601 / Q602 and VLOAD: NOT re-run in V7 (next session).

## Rule changes for Adi to review (3 Dec, round 28: floorplan checker V9)

Checker V9 = `scripts/floorplan_pack_v9.py` + `scripts/pack_checks9.py`, installed over V8 at run time. **V8 and every older checker file are untouched**
(V8 still gives 30 / 36 on V15). Every change is a model correction so that the checker describes the board as designed (netlist V7, stack-up D-031);
no limit, budget, figure or threshold of V8 is raised. Nothing approved. Tables: `.venv/bin/python scripts/floorplan_pack_v9.py --tables`.

### 1. Back-to-back charge pair (isolation, flow)
- **What V8 did:** a pack's charge FET was "source on CHG_BUS, drain on the pack node". Netlist V7 (D-032, B04_ports.yaml) charges each dock through
  an LM74800 common-drain pair (Q405 + Q408, Q435 + Q438), so V8 saw two phantom pack nodes (P1_DC_MID, P2_DC_MID) and no charge FET: `isolation`
  and `flow` failed on ANY layout.
- **V9:** the charge element is read from the netlist as one FET, or two FETs in series through a middle net that no third FET channel touches
  (common drain or common source). The element counts as ONE blocking part: a charge walk must pass ALL its FETs. Its behaviour is read from the
  netlist plus the controller's datasheet row (table CTRL): LM74800QDRRRQ1 EN pin 6, DGATE pin 1, HGATE pin 8, EN low = both gates off
  (`state/datasheets/lm7480.md` section 2, Table 6-1 p.3; section 3, p.16 / p.17); LM74700QDBVRQ1 EN pin 3, GATE pin 5, shutdown conducts through
  the body diode (`state/datasheets/lm74700-q1.md` 2b, Table 5-1 p.3; LM74700-Q1 p.15 as quoted in lm7480.md). EN on: the ideal-diode FET conducts
  anode to cathode only, the other FETs both ways; EN off: body diodes only (S -> D).
- **Required now:** every pack: EN on -> forward conducts, reverse blocked. Dock packs (kind W; PRT-004, D-032): EN pin pulled down (a resistor to GND
  on the EN net or one series resistor away, no resistor to a power rail) AND with EN off no conduction either way. **Stricter:** the middle nets
  join the set of nets that layout copper may not join.
- Result on netlist V7: dock R / L EN off blocks both ways (R429 / R459 pull-downs); A1 / A2 single LM74700 diodes conduct forward only. Seeds N1
  (single-FET dock) and N2 (pull-down removed) are caught.

### 2. Copper weight from the stack-up (flow, corridors, lanes, routes, balance)
- **What V8 did:** every resistance and every required width at 1 oz outer (0.035 mm) / 0.5 oz inner (0.0152 mm).
- **V9:** the layout names its stack-up (`stackup`: outer_oz, inner_oz, source); V16 says 2 oz / 1 oz (D-031, `state/calcs/layer_count.md` V6g).
  Thicknesses: 2 oz outer 0.070 mm (`state/calcs/trace_widths.py` line 48, D-031), 1 oz inner 0.0304 mm ASSUMED (layer_count.md V6g). Widths: the
  same formula V8's 1 oz table comes from (`trace_widths.py` width_mm, IPC-2221B, I = k dT^0.44 A^0.725, k 0.048 / 0.024, 20 K), rounded UP to
  0.1 mm. **Source / page: the IPC-2221B document is not on disk, so no IPC page can be cited; IPC-2152 is not on disk either (trace_widths.md says
  the IPC-2152 check is OWED).** Cross-check at every run: trace_widths.md section 1 column "Outer 2 oz (D-031)" (8.5 A 1.9, 12.6 A 3.2, 9.8 A 2.3,
  7.4 A 1.6, 6.7 A 1.4, 11.1 A 2.7 mm) must agree within +0.1 mm (rounding up) or the checker stops.
- Budgets: the plan targets keep their lengths; at the formula the 2 oz width carries the same cross-section, so every resistance budget is
  unchanged (3.88 mohm charger rail stays 3.88). Drawn copper is half the 1 oz resistance.
- A layout without `stackup` is checked at V8's 1 oz / 0.5 oz exactly. Seed N3 (V16 at 1 oz) fails `flow` with V8's findings (charger rail to
  pack A1, bus PV_POS).

### 3. Ground-plane returns (`returns`, and the return resistance in `flow`)
- **What V8 did:** every bus of 1 A or more needed its own GND return strip on bottom / inner 1; no plane mode (23 strips missing on V15).
- **V9, when the layout declares `gnd_plane`** (V16: inner 1, GND, layer_count.md V6g rule 1), the strip test is replaced by:
  a. no copper of another net on the plane layer; the plane is not cut under any bus: every 0.5 mm along the bus, within a window reaching the needed
     width beyond each bus edge, at least the needed width of uncut plane. Needed width = inner width for the bus current at the plane thickness
     (same formula; layer_count.md rule 5: 12.6 A needs 19.5 mm of 1 oz inner). Cuts: declared plane cuts, other-net copper on the layer, other-net
     through-hole pads + 0.3 mm and via fields + 0.2 mm (JLC inner clearances, `datasheets/jlcpcb_capabilities.md`), screw holes, 0.5 mm edge band.
  b. every power-return part (read from the netlist: the low-side switch of each switch net, every FET with source on GND and drain on a net of
     1 A or more, every connector with a GND pin and a power pin) has a GND via field within 3 mm (V8's FIELD_NEAR) of its GND pads; each block's
     fields hold ceil(I / 0.96 A) vias for the sum of its parts' currents. **0.96 A per 0.3 mm via: layer_count.md V6g plane rule 3** (18 um
     plating, jlcpcb_capabilities.md "Average Hole Plating Thickness: 18um", IPC-2221 internal formula), recomputed by the checker (0.9596 A, used
     unrounded). Through-hole GND pins count as tied solid (layer_count.md rule 4).
  c. no return crosses a split: the plane flood-filled on 0.5 mm; more than one region of 25 mm2 (V8's GND_ISLAND) fails, and so does every bus whose
     band touches two regions or a region other than the largest.
  d. the switching stages (charger CHG_SW1 / CHG_SW2, Pi buck PI_SW) each have their OWN GND field within 3 mm of their switch's GND pads.
  e. **V8's bottom ground-fill test "one piece" becomes "every bottom fill region of 25 mm2 or more is tied to the plane by a GND via field or a
     through-hole GND pin".** V8 needed one piece because the fill was its return conductor; with the plane it only has to be grounded. Same raster,
     same obstacles, same 25 mm2 figure. **This is the one place where a V8 requirement is replaced rather than kept: Adi to accept or reject.**
  - A bus leaving a connector with NO GND pin (PV pair J201) returns on the connector's other pin: its return is that partner bus (must be drawn),
    not the plane.
  - `flow`: each bus's return resistance is the plane band under it (0.5 mm slices, each as wide as the uncut plane in the verified window, 0.0304 mm);
    V8 took it from the strips. The Pi 2 mohm return limit and the Starlink 15 mohm round trip are tested on it unchanged.
  Seeds N4 (2 mm slot across BAT_BANK_P1), N5 (Pi buck field removed), N6 (PV FET field removed), N7 (signal lane on inner 1) are caught.

### Not changed, flagged
- `fields` still sizes layer-change fields at V8's 1.0 A per via (an ASSUMPTION until the plating figure was on file); layer_count.md now gives
  0.96 A. Not changed in V9 (not asked); a 12.7 A field needs 13 vias at 1.0 A and 14 at 0.96 A. Owner to rule.
- Generator: round 27's small-rail router (`floorplan_gen_g2.rail`) could join a module's branch to its own top stub; V15 passed `routes` partly on such
  self-joins (e.g. the Pi signal cluster's VBAT_SYS was never connected). V16 uses a fixed copy (`rail16`); g2 is untouched.

## Rule changes for Adi to review (3 Dec, D-044: per-pack charge sense)

Netlist V7 + D-044: shunts R317, R337 (B03), R423, R453 (B04) between CHG_BUS and the four charge FETs; monitor U502 PAC1954 + C507 (B03). New nets A1_CHG_IN, A2_CHG_IN, P1_CHG_IN, P2_CHG_IN (the last two shared). Nothing approved.

### rules.yaml: rows added (stricter) or re-pointed because the topology changed on purpose; none relaxed
- **New table `charge_sense`** (bus CHG_BUS, max_shunt_ohm 0.01) for the new rule R28.
- R1 `sense_pairs`: +4 rows (U502 ch1..ch4 on R317 / R337 / R423 / R453, SENSE+ on the CHG_BUS end, max_series_ohm 0).
- R3 `bus_A`: +U502 (SDA 5, SCL 4, strap ADDRSEL pin 6: GND 0x10 / VDD 0x1F, expect 0x10).
- R9 `supply_pins`: +U502 pin 2 with its own capacitor C507 named.
- R10 `intended_links`: +R317, R337, R423, R453 (charge-path shunts).
- R12 `relations`: the four rows `same: [Q307.S, U304.6, CHG_BUS]` (and Q327 / U324, Q405 / U407.2, Q435 / U437.2) re-pointed to the new nets (A1_CHG_IN ...); +4 `between` rows holding each shunt between CHG_BUS and its charge FET source.
- R17 `fallback_wiring` "fallback level A link JP103 ... rail end": `same: [JP103.1, Q307.S, JP101.2]` -> `[JP103.1, JP101.2]`. Q307.S is no longer on CHG_BUS by design; the link end stays on CHG_BUS. Consequence stated in D-044 item 6 (a fitted JP103 also bypasses R317).
- R26 `flex_caps.nets`: +A1_CHG_IN, A2_CHG_IN, P1_CHG_IN, P2_CHG_IN (stricter: C308 / C328 stay OPEN-listed, C311 / C331 / C415 / C445 are soft GCJ parts).
- R23 `pack_isolation`: the four charge rows' `from` re-pointed to the new nets (the shunts are walked as conductors from CHG_BUS); **new classified row U502**: each channel's SENSE+ / SENSE- pair joined, channels not joined to each other or to VDD / logic, marked `inferred` (datasheet: floating ESD rail with ~40 V breakdown, SENSE pins up to 32 V with VDD at 0, 6 uA input current; no sentence on mux isolation). A wrong row here would hide a pack-to-pack path through U502: review item.
- The four new nets are NOT added to the rail table (they are inner path nodes like P1_DC_MID; adding them would demand four extra test pads).

### intent_rules.py
- **New rule R28 `chgsense`**: for every pack of pack_isolation.packs, its charge row's FET source net (read from the netlist) must reach CHG_BUS through exactly one fitted shunt of 0.01 ohm or less, with no other fitted part beside it, and that shunt must be a sense_pairs entry. Docstring and LIMITS line added. Nothing else touched.

### Seeds (scripts/intent_seed_faults.py)
- Added D44a to D44h: charge FET back on CHG_BUS (R28), dock shunt not fitted (R28), 0 ohm link beside a shunt (R28), SENSE3 pair swapped (R1), ADDRSEL to VDD (R3), table edit deleting the R317 sense pair (R28), shunt drawn 500 mohm (R28), C507 not fitted (R9). All 8 caught on the intent netlist and the synthetic KiCad netlist.

### Calc scripts
- `state/calcs/trace_widths.py`: the dock pack-protection regex now reads the F401 note's new wording (dock pack PR-CU-R567, 7 A, same figure); width rows added for A1_CHG_IN / A2_CHG_IN / P1_CHG_IN / P2_CHG_IN (8.5 A, as CHG_BUS). Result unchanged for every old net.
- `state/calcs/energy_v6.py`: ceiling 7.50 A (6.00 A A-pair only), kit 2 x LF-H + 2 x PR-CU-R567; the 'Charge ceiling' row keeps the words trace_widths.py parses.
- New `state/calcs/charge_sense.py` (.md).

## Rule changes for Adi to review (3 Dec, D-045: panels back in series)

D-043's rule-row edits are reversed (git apply -R of 2a9a822 on these files; D-044 rows untouched):
- rules.yaml rails PV_POS 53.3 -> **87.1 V** (5.0SMDJ54CA clamp); operating point level 87.1 / steady 52.0 (series cold Voc); R4 ACUV row expect 10.94 -> **13.60 V** and the r3 leg back to [R109, R161]; ACOV row window back to [51.64, 54.0]; ILIM window back to **[6.0, 8.0]** (above the string's 6 A Isc). These are the rows as they stood before D-043 (commit 2a9a822^), sources unchanged.
- Seeds S07c (R109 24.3k -> 2.43k) and S27 (PV_POS declared 48 V) back to their series targets.
- Result: 32 rule findings (the 18 solar-side capacitor rows R6a / R6f return: 100 V ceramics at 52 % steady, polymers at 87 % of rating at the clamp). Not hidden: PLAN exception 19.

## Rule changes for Adi to review (4 Dec, D-046 to D-060: fixes after the five overnight audits)

Netlist changes: OV barrier U105 / Q108 / Q109 (B01); ICHG legs Q110 / Q111 / R162 / R163; A1 / A2 charge paths LM74800 pairs (U304 / U324, Q308 / Q328) gated
by U104 / U102 on A1_CHG_EN / A2_CHG_EN; TS fixed divider R171 / R172; charger I2C buffer U106 (bus_CHG); Dd EN feeds from pack nodes; C503..C506 removed; soft caps;
D204; R1212; D1701 / D1704 fitted; U501 INA237. Nothing approved. No row was relaxed to pass; every re-point keeps or tightens what it checks.

### scripts/intent_rules.py (one change)
- R23 switch rows (LM74800): accept `en_extra` = an exact list of extra pins allowed on the EN net (the ideal_diodes rows already had it). The EN net must still hold
  EXACTLY {EN pin, one pin of ren, en_tp} plus the listed pins. A new table self-test deletes `en_extra` and must see a FAIL. Needed because the A-path enables carry the
  comparator outputs and their feedback resistors.

- R27 coverage (stricter): every switch row of pack_isolation.ideal_diode_switches must have an off_paths row (the A paths are switched by comparators, not Pi lines, so the old Pi-line coverage could not see a deleted A1 row). Seeds V7c (now deletes the dock 1 row by name) / V7c2 (A1 row) / V6g7 (VBAT_SYS, since BAT_BANK has only soft parts) re-targeted.

### rules.yaml: re-pointed (topology changed on purpose)
- sense_pairs U502 ch1..ch4: CHG_BUS anchor `pos_end_has` R316.1 / R336.1 / JP101.2 -> D107.K (R316 / R336 removed; JP101.2 moved ahead of the barrier). Same net.
- i2c: U101 moved from bus_A to a new bus `bus_CHG` (CHG_SDA / CHG_SCL, one pull-up pair to CHG_REGN, 4.7 k to 10 k); bus_A `others` += U106.
- R4: the two A1 TS rows (cold / hot cut-off) now anchor the A1 node (R120.1) instead of the TS pin (U101.8), same equation and expectations as the A2 twins.
- R5 J101 pin 1 reaches R120.1 (the A1 node), was U101.8.
- R9 supply pins: U304 / U324 now LM74800 rows (VS, A, OUT capacitors, as U407).
- R12: Dd EN `via_r` rows to the pack node instead of VBAT_SYS (8 rows); the A1 / A2 LM74700 charge rows replaced by LM74800 rows copied from the dock rows; U102 outputs / R156 / R157 on U324.6
  (A2 enable) instead of U101.8 (TS).
- R15: charger-to-rail and charger-to-pack walks name Q108 / Q109 (and Q308 / Q328) as pass parts.
- R16: D1701 / D1704 default state not_fitted -> fitted (D-057).
- R17: TP112 / D107 / R143 / JP103 / JP104 anchors JP101.2 -> TP113.1 (CHG_BUS); JP103 pack end Q307.D -> Q308.S; D106 on R120.1; TP310 / TP330 on U304.6 / U324.6 (LM74800 EN).
- R22: D105 protects R120.1 (A1 node), limit kept at 6 V.
- R24: D1701.1 / D1704.1 moved from dnp_ok to members (fitted by default).
- R25: en_pins U304.3 / U324.3 -> U304.6 / U324.6; + U105.6.
- R26: C503..C506, C308, C328, C113, C1010 out of the OPEN groups (removed or now soft); the 1 uF 50 V and 0.1 uF 0402 groups deleted (empty).
- R23 pack_isolation: Dd rows en_from -> their pack node; Q307 / Q327 rows moved to ideal_diode_switches (U304 / U324, ren R177 / R178, en_from CHG_REGN, en_extra the comparator pins);
  off_paths + A1 / A2; classified U501 part INA228 -> INA237.

### rules.yaml: added (stricter)
- R4: TS pin fixed divider in the normal band [46.55, 66.45] %; ICHG pin ceiling one dock / both docks <= 7.80 A; OV barrier trip in [14.31, 17.8] V; OV barrier RELEASE >= 14.31 V.
- R9: U104, U105, U106 supply rows.
- R12: U104 rows (copy of U102), U105 rows (barrier), Q110 / Q111 / R162 / R163 rows, U106 rows; **critic overnight_4 M1: PAC1954 PWRDN on VDD, PAC1954 GND / strap pins on GND, ADS1115 AIN0 / AIN1 on the dock 1 / dock 2 NTC nodes.**
- R23 classified: U104 (joined all), U105 (LM74800 model), U106 (no joins; inferred from 'VCCA is only used to provide the reference', tca9517a.txt p.2: review item).
- R26 nets + A1_DC_MID, A2_DC_MID, CHG_LINK, CHG_OVP_MID; soft part GCJ31CR72A105KA01L.

### Seeds (scripts/intent_seed_faults.py)
- Added D46a..D46c, D47a, D47b, D48a, D50a..D50c, D51a, D51b, D53a, D57a, M1a, M1b (the two pin moves critic overnight_4 M1 found unseen): all caught.
- Re-targeted (parts changed): V10 (U324.2), V11 (now expects R12), W07 (U304.7), Y05 (R178), Y14 (Q325 row), V6c4 (a resistor on the J2 line), V6g5 (C1007), D44a (U304.2).

### Layout rule added (for the DRC net classes, D-054)
- PV-net clearance 1.0 mm on outer layers (was mega prompt 5.6's 0.5 mm for ~50 V), from IPC-9592 0.1 + 0.01 x V as quoted by critic overnight_5 M4. `state/placement/NEW_PARTS_D046.md`.

## Rule changes for Adi to review (4 Dec, round 29: floorplan checker V10, floorplan V17)

Checker V10 = `scripts/floorplan_pack_v10.py` + `scripts/pack_checks10.py`, installed over V9 at run time. **V9 and every older checker file are
untouched.** Driven by `state/CRITIC/2026-12-04_overnight_5_placement.md` (C1, H1, M1, M3, M4, M6). No limit, budget, figure or threshold was raised;
every item below is either a new FAIL condition or a model correction to describe the board as designed. Nothing approved.

### Added checks (each can only add FAILs)
- `coverage`: every netlist component (fitted and not fitted) placed exactly once (instances = refs + ref_offset) or named in the layout's
  `off_board` {ref: reason}; every placed ref is in the netlist. V9 only checked module files, which is how six parts left V16b unseen (H1).
- `parts`: no two part courtyards on the same side overlap anywhere (inside a module or across modules), board frame. Catches the audit's S7 / S8.
- `enclosure`: every pedestal names its part (`ref`) and covers that part's body; every lid step's 2.0 mm step covers its named FETs; the layout's
  `enclosure` block repeats screws / rests / pedestals / lid steps exactly (M3: the enclosure reader's mirrored L1001 pedestal).
- `scripts/cluster_check_v10.py`: the module tests of `cluster_check.py` (imported, untouched) run on exactly the modules a layout places, with the
  coverage pass on that set. Fixes the full-run crash (`cluster_check.py` line 401 sorted a None variant of superseded files; H1).
### Model corrections (the board as designed)
1. **Series charge shunts (D-044).** V9's charge element started at a FET on CHG_BUS; with R317 / R337 / R423 / R453 the FET source is on
   A1_CHG_IN etc., so V9 saw no charge element and failed every layout. V10 reads a fitted two-pin R with one pin on CHG_BUS and the other on a net
   that carries exactly one FET channel as PART of the element: walks must pass it too (stricter), its net joins the no-copper-join set (stricter),
   and it must be placed and fitted (new line). Behaviour: the shunt conducts both ways; the FETs as V9's CTRL table.
2. **Charger link (D-046).** JP101 now joins CHG_BAT to CHG_LINK; CHG_LINK reaches CHG_BUS only through the OV barrier Q108 / Q109 (U105 LM74800).
   V9's table line "JP101 is a fitted part on CHG_BUS" is replaced by: JP101 fitted, on the barrier's far net, the barrier one two-FET element with
   all gates on one controller that has a CTRL row. Every charge walk must pass JP101 AND both barrier FETs (stricter). CHG_LINK and CHG_OVP_MID
   join the no-copper-join set (stricter). Without this V9 reads CHG_LINK as a fifth pack node.
3. **Project via (M6).** 0.3 / 0.85 mm on a 1.3 mm pitch, 0.9596 A per via (`calcs/layer_count.md` V6g rules 2, 3), for every field, GND included
   (no GND pitch is on file; 1.3 is the only figure, so it is used for all: stricter). V9 had 0.6 mm / 1.0 mm / 1.0 A. Fields are ~1.7x larger.
4. **PV clearance 1.0 mm (M4, D-054).** `pack_checks6.PV_CLR` / `floorplan_pack.PV_CLR` 0.5 -> 1.0 mm (stricter). The V17 generator's router keeps
   1.05 mm (it recompiles `floorplan_gen.Gen.raster` with the one figure replaced; the file is untouched).
### Seeds
`scripts/pack_seed_faults_v10.py`: V8's F1..F5 and V9's N1..N7 kept (N3 re-targeted to the V17 flow text), plus the audit's S1, S5 (C507: C503 is no
longer in the netlist), S6, S7, S8 and V10's S9..S15 (unplaced part, shunt left out of the module, shunt missing from the netlist, stale part placed,
OV barrier bypassed, pedestal moved, PV strip at 0.75 mm). Result in `out/V17_seeded_faults.txt`. Re-targets (layout names, not
rules): N3 expects the 1 oz width line of the charger branches (V17's flow line already holds V9's text "drawn bus copper loses" unseeded); N6
removes G_Q102 (V9's G_Q201 does not exist on V17: the Q201 field is itself an open FAIL). The first V10 run MISSED N1: `chains()` dropped a
single charge FET whose node also carries the discharge FETs; fixed to V9's rule (a checker bug, found by the old seed: kept as evidence that the
old seeds still bite). Same catch rule as V9 (every expected text in the
FAIL line and none of them in the unseeded line).
### Generator / modules (not checker rules, listed because they decide what the checker sees)
- `scripts/build_modules_v8.py` writes *_v8 module files (v7 untouched). It fixes the modlib quirk for C0603 that build_modules_v7 fixed for R0603
  (every 0603 capacitor was poured at the 0402 courtyard); it accepts a cell height only if the built module passes `cluster_check.check_module`.

## Rule changes for Adi to review (4 Dec, round 30: checker V10b)

Checker V10b = `scripts/floorplan_pack_v10b.py` + `scripts/pack_checks10b.py`, installed over V10 (V10 and older files untouched).

### 1. OWNER-DIRECTED: `reach` retired, replaced by `screw rule`
Adi, 4 Dec 2026, relayed by the coordinator: **"we dont need a 45mm limit for screws. this pcb needs only like 6-8 screws max, dont overdo it
(unless completely necessary). fix everything that is failing or missing so I can begin schematic."**
- **Retired:** V8's `reach` (every board point within 45 mm of a screw). Its figure is still printed inside the new row, for information.
- **New `screw rule`** FAILS unless all of the following hold:
  - **(a) Post count.** 5 to 8 posts. 5 is the outline file's count; the owner's "6-8 max, don't overdo it" sets the top.
  - **(b) Lid load.** The plate model (`state/calcs/board_flex_v17.py suff`; the critic's overnight_5 M2 model) runs on the layout's own outline, posts and rests with the lid pads of `placement/ENCLOSURE_PAD_FORCES.md`:
    - every lid contact keeps contact in the nominal and worst cases;
    - the largest deflection is 0.5 mm or less in the worst case and with 85 N as a fixed force.
  - **(c) Connector push.** A 20 N push down at every edge header's mating face and at every top-entry header deflects the board 0.5 mm or less at that point, with the rests carrying the push. The in-plane mate forces of BOARD_SHAPE_REQUIREMENTS section 7 load the posts in shear and do not bend the board.
- **Pull cases are reported, not judged.** No unmate force is on file for the GH headers. The bench dial-gauge test of BOARD_SHAPE_REQUIREMENTS section 7 is the evidence owed.
- **Figures that are mine:**
  - **0.5 mm** limit: no board-flex limit is on file. Adi to accept it or set one.
  - **20 N**: critic overnight_5 M8's figure.
- The model runs in KiCad's Python, as a subprocess, with results cached by input hash.
- Seeds S16 (4 posts), S17 (9 posts) and S18 (the button rest removed) are caught.

### 2. Model correction: the plane under a via field at the 1.3 mm pitch (`returns`)
- **What V9 did:** it cut a non-GND via field out of the GND plane as a solid hole. That was right at V8's 1.0 mm pitch, where the web between antipads fell under `calcs/layer_count.md` V6g rule 2.
- **What changed:** V10 enforces the 1.3 mm pitch. At that pitch rule 2 itself gives a 0.6 mm web between 0.7 mm antipads, so the plane is perforated, not cut.
- **V10b:** such a field no longer splits plane regions. In each `returns` slice, its cells count only for the web fraction 0.6 / 1.3.
- Fields at a smaller pitch are still cut whole.
- Seed N4 (a declared slot) is still caught.

### Generator changes (no checker rule involved), listed because the coordinator asked for justification
- **Stitching ties.** `returns` e (V9) asks every bottom fill region of 25 mm2 or more to be tied to the plane, and nothing more. V16's generator put the one-via tie only within 3 mm of a GND pad, and in a 1.0 mm square cell that holds 0 vias at V10's 1.3 mm pitch. So since round 29 no stitch could be placed anywhere: a generator bug, not a rule. V17 round 30:
  - uses a 1.3 mm cell;
  - tries cells near GND pads first;
  - only then anywhere in the region.

  The 3 mm proximity is V8 `fields`' rule for current-carrying layer changes. A stitching via carries no pad's current, and the checker still tests every field (`fields`, `returns`).
- The other generator changes are layout changes, not rules:
  - the Pi feed (bottom run first and widest; top feed in two pieces);
  - the trunk junction record;
  - the +5V_PI field under the buck exit, after moving the Pi signal cluster;
  - the Q201 GND field square in the PV module;
  - rest R6 under the button.

## Rule changes for Adi to review (4 Dec, D-062 to D-067: solar audit fixes, `CRITIC/2026-12-04_solar_audit_pre_floorplan_handoff.md`)
All stricter or re-pointed; none relaxed, none deleted. Seeds in `overnight/checks/seed_faults_d062.txt`.
- **NEW rule R29 (pv_tvs, D-067, audit H4):** every fitted diode across PV_POS-PV_NEG, PV_POS-GND or PV_NEG-GND needs a rating row for its part number (no row = FAIL); VRWM >= cold Voc 51.64 V; VBR min at -10 C (0.1 %/C ASSUMED) > the R4 ACOV worst-case maximum (line-to-line and PV_POS-GND) and > the cold Voc; VC under 85 V (charger) / 100 V (Q201) unless an accepted_vc row names that clamp (the 87.1 V line-to-line and PV_POS-GND rows point at PLAN exception 19, not signed); unidirectional parts with the cathode on the named net; at least 2 line-to-line, 1 PV_POS-GND, 1 across Q201. `intent_rules.py`: R4 now stores each set-point's worst case for R29 (`sp_results`).
- **R4 new rows:** 'charger input-regulation floor' (window max 10.1 V, the shaded-panel-at-80 m case, D-064); 'ICHG pin ceiling, A pair alone' (window max 6.21 A = 2 x 90 % of the LF-H maximum, D-065). Re-pointed: ACUV / ACOV legs R109 alone (R161 removed), expects 8.15 / 53.15 V; the one-dock and both-dock rows replaced by 'any dock line high' (same 7.80 A window, plus same_net Q110.D = Q111.D).
- **R2 (mcu_enable_nets):** SL_DEN row replaced by ICHG_A_EN (off below 0.33 V, NX138BK at 85 C); SL_SW_EN pin_source 25 -> 50 uA (DEN now on that line, its latch current ASSUMED equal to IN's).
- **R5:** J1001 circuit 17 = ICHG_A_EN (was SL_DEN).
- **R12 relations:** R163 row replaced by Q111.D on the shared node; new rows for R179, Q112 / Q113 / Q114 gates and chain, R1202 from the IN line (DEN = IN), and the capacitor split at R101 (C101 to C106 panel side, C107 converter side, D-066).
- **R16 default_build:** D204, D205, D206 must be fitted.
- **R23 en_extra:** Q112.G on A1_CHG_EN, Q113.G on A2_CHG_EN (the A-pair ICHG chain gates).
- **R26 flex_caps:** the 4.7 uF 100 V X7S OPEN group (C108 to C111, C1209) closed: those positions carry GCJ soft parts now (D-063).
- Seeds re-targeted (their parts changed): S02 (R1203 removed -> R1211 behind R1201), A09 (-> R180 removed), D47a (R162 9.76 k), S07c (R109 26.1 k).

## Rule changes for Adi to review (4 Dec, D-068 to D-072: critic `2026-12-04_critic_D062_D067.md`)
All stricter or re-pointed; none relaxed, none deleted. Seeds in `overnight/checks/seed_faults_d068.txt`.
- **R29 widened (D-072, critic H2):** rows carry the LCSC numbers they were read for (a part whose lcsc is not listed FAILs); every fitted D-part with a pin on a net of declared v >= 40 V is checked (not only three exact pairs); rectifier rows (FSV12100V, BAS21,215, PMEG10010ELRX) checked by VRRM; a TVS on any PV net not listed as a position is held to 85 V with no accepted row. New accepted row: none.
- **R4 walk (D-068, critic M2):** the no-firmware ICHG row computes the resistance from pin 9 to GND through every fitted resistor / link / fuse with every FET and diode open; a 0 ohm bridge anywhere on the pin network FAILs. Its window moved 3.3 A -> 2.41 A (0.7 x 3.45 A, PWR-003 proposed text): stricter.
- **R4 TCR (D-072, critic L1):** ACUV, ACOV, the floor and the three ICHG rows add +/-50 ppm/C over 60 C to each resistor tolerance (maker TCR rows not on file: conservative bound).
- **R4 re-pointed:** ILIM row to the 2 mohm RAC_SNS (KILIM 48 / 50 / 52 at 2 mohm, no scaling; D-069); ICHG rows to R181 / R114 / R179 (D-068).
- **R1:** the input sense pair is anchored on R182.1 (the VAC pins moved behind R182, D-069).
- **R12:** rows for R181, R114, the switch pairs (Q115 / Q116 / Q117), the DEN peak hold (D1205, C1212 >= 22 nF, R1213), R182, D207 orientation, TP108 behind R181, the 4 / 4 polymer split; the D-065 DEN-to-IN row removed with the tie.
- **R16:** D207 must be fitted. **R17:** D203 cathode to PV+ through R203. **R21:** D1205 listed in clamp_return_exceptions (a peak-hold diode, not a clamp).
- Seeds re-targeted: S07d, S24, A07, Z07, D47a, PVC, C1b, M4a, H2a, H2e. New: K1, K3, K10, K12 (the critic's misses), M2a to M2d, DEN1 to DEN3, H3a to H3d, M3a, M4b.

## Rule changes for Adi to review (4 Dec, D-073 to D-076: critic `2026-12-04_critic_D068_D072.md`)
All stricter; none relaxed. Seeds in `overnight/checks/seed_faults_d073.txt`.
- **R4 single-fault scan (D-073, D-074):** the no-firmware ICHG row shorts, one at a time, every capacitor on the pin network and every FET with a pin on it (drain-source and drain-gate); every case must stay in the 2.41 A window. Worst today: a Q110 drain-gate short, 2.33 A.
- **R4 value rows (D-076, critic M4):** R182 4.7 to 22 ohm; R203 33 to 470 ohm.
- **R12:** gate resistors R183 to R187 between each upper FET and its line; D110 / D111 / D112 between GND and pins 33 / 30 / 29. R16: R137 / C134 (the EVM ICHG RC) not fitted (D-073, owner: no added parts). R23 en_extra re-pointed to R185.1 / R186.1.
- **Output (D-076, critic L6):** each FAIL line carries the PLAN exception it is proposed under, '[PROPOSED: ..., NOT SIGNED]', or '[NOT ON THE EXCEPTION LIST]'; a summary line counts them. The result stays FAIL; accepted_open is untouched (owner only).
- New seeds: CR1, CR4, CR9, CR10, CR11, CR12, M2e, M2f.
- **R4 scan, Q112 / Q113 ON (D-076):** the hardware-gated A-chain FETs (gates on the A-path enables, high with no Pi when both A packs are in window) are taken as ON in every fault case (stricter; seed CR12 then caught by R4).

## Rule changes for Adi to review (4 Dec, round 32: checker V11, module checker V11, floorplan V18)
Source: `state/CRITIC/2026-12-04_floorplan_viability.md` (independent critic). Checker V11 = `scripts/floorplan_pack_v11.py` + `scripts/pack_checks11.py`
over V10b; module checker V11 = `scripts/cluster_check_v11.py` over V10; the shared PV rule lives in `scripts/pv_rule18.py`. V10b / V10 / older files untouched.

### 1. PENDING OWNER SIGNATURE: D-054 PV clearance SCOPED (critic H3, reviewer ruling relayed by the coordinator)
- **Was (V10b):** 1.0 mm from every PV pad (intent v over 50 V) to every pad of another part on a net of 50 V or less. It cannot pass at the BQ25756
  (0.5 mm pitch; 30 module-internal FAILs) and drove an auto-mover that broke TI's layout priorities (R103 moved 21.5 mm, the ACP / ACN pair split).
- **Now:**
  - **1.0 mm (D-054)** from a PV pad to a pad on a low-voltage SIGNAL net (intent class signal / analog-sense), and to ANY pad of a connector (J*) or test pad (TP*).
  - **0.6 mm (IPC-2221B Table 6-1 B2, 31 to 100 V, external uncoated)** from a PV pad to a pad on a power-stage net: intent class power* (includes GND),
    the charger's gate-drive / bootstrap / snubber nets, REGN / DRV_SUP, and the PV-referenced VAC divider taps CHG_ACUV / CHG_ACOV (`STAGE` in
    `scripts/pv_rule18.py`; the critic's "between the VAC / ACP / ACN / BTST / HIDRV parts").
  - **Exempt:** pads of one footprint (as before) and any pair with a pad of U101 (the reviewer: "U101's own pins exempt").
  - Screws and metal keep `metal`'s 3 mm.
- **Signature needed:** Adi to sign the scope; a qualified engineer to confirm 0.6 mm (IPC B2 figures are from secondary sources, the critic could not read
  the standard). Seeds S19 (1.0 mm signal / TP) and S30 (0.6 mm power) are caught.
- **The auto-mover is RETIRED** (`build_modules_v8.py`: `pv_fix` runs only with V8_AUTOMOVE=1). In its place a bounded pass (`nudge_pass`): a pair short by
  0.5 mm or less is opened by moving the smaller part straight apart; a part still short may be re-seated within 3 mm; FETs, IC, inductor, shunts, hot-loop
  capacitors, Kelvin filter parts, pin clamps, bootstrap and gate parts never move. Every move is written into the module notes.

### 2. Added checks (each can only add FAILs)
- `delta rules` (H5, M1, M2, M3; floorplan checker and module checker, same code `cluster_check_v11.rules`): R181 <= 2.0 mm from U101 pin 9 (critic H1;
  the delta asked 3 mm); D205 <= 5.0 mm from Q201 on BOTH pads; D206 <= 10 mm from D201 / D204; D110 / D111 / D112 <= 3.0 mm from pins 32-33 / 30 / 29,
  D111 / D112 same turn and pin distances within 0.5 mm; C156 to C159 <= 8.0 mm (my figure) from a Q101 drain / Q102 source pad, same side.
- Pad-based hot loop (H2): the loop polygon cap(+) -> high-side FET pad -> low-side GND pad -> cap(GND) must not fold over itself (a crossed loop needs a via);
  every first-row ceramic (C108 to C112, C122 to C126) faces the FET pair with the pad of the net of the FET pad nearest to it; areas are printed.
  The V10 metric (polygon through part centres) is kept in the module files for information only.
- Kelvin (H5, module checker): the declared route must end within 2.5 mm of BOTH filter resistors (R103 + R104, R105 + R106). V10 accepted any one pad.
- `qfn post` (H4): U101's body 10 mm or more from every post clamp (3.5 mm radius).
- `lid mlcc` (M6): no MLCC body under a 2.0 or 3.5 mm lid step.
- `fiducials` (M8): 3 global fiducials on top, 3 mm keep-out clear, inside the outline, not on one line.
- `panel` (M8): rails 5 mm or more; 4 tabs or more; every tab 2.5 mm or more from every part body and connector.
- M7: every check output starts with the layout path and its sha256.

### 3. Seeds
S20 to S31 (floorplan checker) and K1 / K2 (module checker) in `scripts/pack_seed_faults_v11.py`; all V10b seeds kept unchanged.

### 4. Outline / generator (not checker rules; listed because they decide what the checker sees)
- Outline V9 (`scripts/make_outline_v9.py`, board session's PROPOSAL, the enclosure must accept): post S4 from (40, D-3.5) to (80.8, D-3.5) (critic H4);
  the round-30 generator-side move to 44.9 is cleared.
- `floorplan_gen_v18.py`: V17's arrangement imported; TS strip TSX 44.5 (S4's new place), PV module PVX 3.4 (`inside`); lid 3.5 mm steps cut back off
  every MLCC; three fiducials; panel plan (5 mm rails, tabs only where no body / connector is within 2.5 mm).
- Charger module (`build_modules_v8.py`): R181 placed first by an explicit pin rule, the ICHG network poured east of pin 9; D110 / D111 / D112 by the
  same pin rule (D111 / D112 one turn); the I2C pull-ups R174 / R175 at pins 1 / 2; hot-loop ceramics turned by rule (`orient_loop_caps`) and the
  facing pads of opposite polarity in a row kept 0.65 mm apart; 0.5 / 0.3 mm courtyard gaps on the W-side and S-side quiet-part pours.

## Rule changes for Adi to review (4 Dec, round 32b: V18 fix round, coordinator rulings)
- **COORDINATOR RULING, PENDING OWNER SIGNATURE: pin clamps D110 / D111 / D112 within 6.0 mm of their pins (was 3.0 mm, critic M2), D111 / D112 still
  the same turn with pin distances within 0.5 mm.** Tried first for 3 mm: the W side of pins 29 to 33 is held by C113 / C114 / C115 / R103 / R104
  (TI layout priorities 9 and 11); the nearest feasible places are 3.2 to 5.8 mm. Reason given: the clamps act on 10 / 1000 us surges, and a few mm
  of trace adds negligible inductance at that time scale. `scripts/cluster_check_v11.py` CLAMP_MAX 6.0; seed S24 (symmetry) kept.
- Charger build (not a checker rule): test pads may be re-seated up to 20 mm and Q105 up to 6 mm to clear the scoped PV rule (R139, the DNP damping
  resistor beside TP104, stays, coordinator); nudges and re-seats must keep the Kelvin routes 0.2 mm clear (the module checker's PAD_CLR) and are undone
  if the module checker then finds a port lane blocked; the D111 / D112 pair is searched jointly (12 places of the first clamp x the second's nearest
  place within 0.45 mm of its pin distance, 10 min budget).
- Generator (not a checker rule): the Pi load bus's bottom run is split at J_VPK (156, -5) in the left leg, so that the leg stretch is drawn as wide as
  it fits (the lower-edge pour the coordinator asked for) instead of at the edge band's pinch width; the flow budget is unchanged. RESULT: switched OFF
  (`G.T["VPK"] = None`): at both junction places tried the pieces overlapped (`corridors` counted 11.8 A in the shared rect) or the chain walk lost the bus. Three new route
  orders put CHG_VABS, P1_NTC_ADC and PI_3V3 first (order cap 14 -> 17).

## Rule changes for Adi to review (4 Dec, round 32c)
- **MODEL CORRECTION in `flow` (coordinator-directed):** chain walks on nets outside the V4 set (pack_checks5.corridor_path) chose the run of up to
  three corridors with the shortest total jump and tested only the two END jumps against the module boxes, so a hole in the MIDDLE of a bus was jumped:
  with 24 mm cut out of VLOAD_PI_B `flow` PASSED (reproduced). `scripts/pack_checks11.py` now refuses a run whose consecutive corridors do not touch
  (copper gap over 1.0 mm, the generator's junction tolerance); the chain then reports the bus as not drawn. Stricter only. Seed S32.
- PV block split (coordinator-approved): built (`b02_pv_v9`, `b02_pvret_v9`, D205 2.57 mm from Q201 on both pads) and run once; the layout lost the
  header-to-TVS PV_NEG strip and went 38 / 45, so it is NOT adopted (owner: no further rounds). The run is kept in `out/tmp/r32c/`.

## Rule changes for Adi to review (4 Dec, rounds 33 / 34: critic `2026-12-04_floorplan_V18_review.md`)
- ADDED (round 33, F4): hot-loop pad path including the switch-node leg, limit 1.2 x a reference path (mega prompt 19.3's 1.2 x rule; the EVM's
  area cannot be scaled). Round 34 MODEL CORRECTION of the reference: the capacitor at its REAL size directly over the FET pin row (leg + bridge +
  2 x its courtyard depth), not a zero-size capacitor on the pads, which no 1206 / 1210 behind the 0603 HF part could ever meet. The C126-moved-7 mm
  fault is still caught (seed S33).
- ADDED (round 33, F3; limits round 34 per coordinator): FB divider R110 / R111, ILIM R117 and FSW R118 within 3.0 mm of their U101 pins; R112,
  Q105, TP109, R114, TP108 within 6.0 mm; all 2.0 mm or more from switch-node pads.
- RETIRED (round 33): the per-capacitor facing rule (ROW1) with the turning rule it checked (critic F2: it passed a polarity checkerboard).
- Round 34 seeds re-targeted (layout changes, not rule changes): S20 expects only "R181 (CHG_ICHG pad) is" (the F3 rule also prints "from U101 pin 9");
  S22 now flips C109 (the facing rule it tested is retired) and expects a crossed 4.7 uF loop; S23 moves D205 inside `b02_pvret_v9`; S25 moves C156
  12 mm along y. New: S33 (C126 moved 7 mm, module checker), S34 (stale J1001 pin 17), S35 (tab on bus copper). N3 is MISSED on this layout because
  CHG_TRUNK_1 is unrouted (the chain it measures is not drawn); it is caught again once the trunk routes.
- Round 34: `pad nets` honours D-022's SL_OUT -> SL_VIN alias (floorplan_pack.NET_ALIAS) like every other check.

## Rule changes for Adi to review (5 Dec, round 36)
- ADDED `part kinds`: a placed connector whose netlist part belongs to a known family (JST VH, Mini-Fit, Micro-Fit, GH) must carry that family's kind.
  Seed S36. J1201 is now kind JSTVH_2 (JST B2PS-VH body 7.86 x 10.9 x 8.5, jst_vh.pdf p.3; land read from KiCad's VH footprint as before).
- Checker files `floorplan_pack.py` / `pack_checks5.py` (older V-series files, edited for the first time since V8): the connector-family tuples gain
  "JSTVH" so every through-hole / connector / pedestal / zone rule that applied to J1201 under its old MINIFIT_2 label still applies (nothing dropped);
  the VH tail length is NOT ON FILE, the Mini-Fit figure is kept (ASSUMED, as before).
- Plug room for the JST VH (`stretch`): 26.0 mm = the VHR-2N housing 13.3 mm long (jst_vh.pdf p.2, N type), counted wholly ahead of the face, + the
  12.7 mm wire allowance of the Mini-Fit row (connectors.md section 13). A sourced, conservative figure; the VH sheet's own '(20.5)' (p.4) is unexplained.
- Generator: a single-net signal lane with no room at the 0.5 mm grid width is retried once as one 0.2 mm track (the router keeps the spacing).

## Rule changes for Adi to review (5 Dec, round 37: placement-reasonableness audit `state/CRITIC/2026-12-05_placement_reasonableness.md`)
- ADDED `part links` (audit H5, mega prompt 19.2): every part's nearest same-net pad in its own module, judged by class from the intent role
  (scripts/placement_links.py): decoupling capacitors (role says bypass / VCAP / charge pump / CAP) 2.0 mm to their IC pin; SRP / SRN / ACP / ACN pin
  capacitors 3.0 mm; programming / strap / gate / enable parts 6.0 mm; power gate-drive paths (driver pin -> gate resistor -> FET gate) 15 mm in total;
  every other part max(5 mm, 3 x its module's median link). Exempt (printed): U502 only (the audit's accepted central Kelvin monitor). It FAILS today;
  the list is the work left (HANDOFF_V18 round 37). Seeds S37 (Q113 split from Q112), S38 (C155 off U106 pin 8), S43 (R131 off the driver).
- ADDED `ratsnest` LOG line (mega prompt 19.3): total minimum-spanning-tree length per net (GND excluded) and crossings between nets, with the previous
  layout's figures from `state/placement/ratsnest_log.json`. Logged, not judged.
- CHANGED `pv spacing` (scripts/pv_rule18.py, audit M6): two DIFFERENT PV nets were exempt. Now 1.0 mm (D-054) unless both nets are in one
  low-differential group (input group PV_CONN_P / PV_POS / CHG_VIN / CHG_ACP / CHG_ACN / CHG_VACP / CHG_VIN_DAMP: fuse, 2 mohm shunt and 10 ohm filter
  resistors between them; SW1 group SW1 / BTST1 / BTST1_C / HIDRV1 / Q101_G / SNB1: the bootstrap rides SW1), or 0.6 mm (IPC-2221B B2, as PV to a
  power-stage net) when both are charger power-stage nets. Seed S39 (D201 turned back).
- CHANGED `pad nets` (short audit M1): letter-named pins of discretes (D / G / S, A / K, P / N) are mapped to pad numbers by footprint kind from the
  datasheet pin tables (pack_checks11.LETTER_PADS); 267 more pads compared. Seeds S40 (Q305 gate / source swapped), S41 (D201 reversed).
- REMOVED the D-022 alias SL_OUT -> SL_VIN (short audit L1) in checker V11 and generator V18: JP1201 joins the two nets as a part. Seed S42.
  Found with it: on round 36 the SL_VIN bus ended on JP1201's SL_OUT pad (the alias hid it); round 37's generator routes to the SL_VIN pad.
- Generator V18: isoA1 / isoA2 / isoP1 X places PINNED to round 36 (109.19 / 129.79 / 81.05); they were computed from each cell's widest free gap,
  which the H4 tables change. New placement `chgpin` (b01_pin_v8) at (36.4, 81.25), turned 180.

## Rule changes for Adi to review (5 Dec, round 38: owner-approved outline V10, layout V19)
- No checker row changed. Seeds S16 / S17 / S18 / S26 (`scripts/pack_seed_faults_v11.py`) re-targeted to be independent of the post set: they were written for V18's
  5 posts with S4 (V19 has 8, no S4), so removing S13 left 7 posts (in range) and S26 moved nothing. Now: S16 keeps 4 posts (S13 dropped first), S17 adds posts up
  to 9, S18 drops rest R6 AND any post within 25 mm of J1701 (V19's S15 now carries that header), S26 moves the post nearest U101 to (44.9, D-3.5). Same fault kinds.
- Generator V19 (`scripts/floorplan_gen_v19.py`): outline V10, fiducials pinned to the owner-approved set, G_Q201 reserved before routing (not yet run). Layout repair
  `scripts/patch_v19_pvret.py` (PV_POS_G + G_Q201 back to V18 37b) after run 2; reason in HANDOFF_V18 round 38.

## Rule changes for Adi to review (5 Dec, round 39: posts refined, mounting holes specified, D-081)
- No checker row, seed or rule changed. Layout V19 untouched (checker re-run identical: 43 / 48, seeds 55 / 55).
- New calc (read only on the layout): `state/calcs/post_options_V19.py` scores post sets on the post_heat_V10 heat method, the board_flex_v19 plate model and the cable_clash_V10 cable paths, unchanged. Its own screen rules are stricter than checker `screws` (7 mm circle for parts and outer copper, 6.5 mm from fiducials and lid blocks, tunnel walls), for the search only.
- CAD package generator `scripts/cad_package/make_cad_package.py`: reads parts from the layout directly (no checker run), adds the mounting-hole spec, connector geometry and plug rooms, 5 mm height grid, panel tabs; DXF layers PADS and PLUG_ROOM added.
