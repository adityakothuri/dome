# PROGRESS (append-only)

## Iteration 1  (2026-11-28)
Target: Phase 0 setup (section 5, Phase 0; section 11 first actions 1 to 4)
Changed:
- New repo `~/dome-a-pcb` (git, branch main). Folder layout per section 3.
- Copper KiCad MCP 1.1.1 installed (`copper@copper`, user scope). `copper doctor`: ready. KiCad 10.0.7.
- `scripts/copper_call.py`: talks to the Copper server over stdio, because the plugin was installed after this Claude Code session started and its tools were not loaded.
- `state/TOOLS.md` + `state/tools_raw.json`: 31 tools discovered, quirks recorded (tool names differ from the mega prompt; Copper cannot add hierarchical sheet pins).
- `state/SPEC.md`: frozen copy of section 1.
- `state/requirements.json`: 172 requirements (82 seeds from section 9 verbatim + 90 expansion), all failing. `scripts/seed_requirements.py`, `scripts/req_summary.py`.
- KiCad project `kicad/dome-a-core/` created with `project_create(template='jlc-4layer', fab='jlcpcb')`. KiCad check: 0 ERC, 1 DRC (`invalid_outline`: expected, there is no outline yet).
- `CLAUDE.md` for this repo, `.gitignore`.
Evidence: `state/tools_raw.json`, `state/requirements.json`, `kicad/dome-a-core/*`
Critic: not required: setup only, no design content
Requirements: 0/172  (CRITICAL open: 38, HIGH open: 102)
Next: Phase 1, BQ25756 datasheet file first (highest-risk block), then every other IC; LCSC stock check.

## Iteration 2  (2026-11-28)
Target: Phase 1, datasheets and reference designs for every IC in SPEC 1.2; LCSC stock check
Changed:
- `state/datasheets/`: 36 files. Original parts: bq25756, bq25756evm, lm74700-q1, lm74502, tps1hb08-q1, tps2hb16-q1, ina228, tps62933, rp2350a, rp2350_minimal_design, w25q128jv, rv-3028-c7, tps56637, tps25947, hat_plus, cat24c32, lm5123-q1, tps2553, sht40, tps22916. Candidates: bts7008-1epp, bts7008-2epa, lm5163, lm5050-1, tps56837, tps56a37, lm74900-q1, lm74910-q1, lm7480-q1, tps1663, tps2663, lm7310, tps1h100-q1. Written by subagents from page-marked text (`refs/datasheets/txt/`), every fact with a page number.
- `state/stock/ic_stock_2026-11-28.md` and `substitute_search_2026-11-28.txt` (live JLC assembly stock via Copper).
- `state/PHASE1_FINDINGS.md`: F-01 to F-18.
- `state/DECISIONS.md`: D-004 (inputs from the old repo), D-005, D-006, D-007 (rounded box, 2 B docks), D-008 (substitution proposals), D-009 (SPEC change proposals).
- `state/CAD_SYNC.md`: floorplan F4 exchange with the CAD session.
- `state/calcs/pv_cold_voc.*`: design cold Voc 52 V.
Evidence: the files above.
Critic: `state/CRITIC/2026-11-28_phase1_pin_tables.md` (independent re-check of the pin tables against the PDFs; see file for result)
Honest gaps: several orchestrating subagents said they did not re-check their own sub-workers' page citations; the critic pass covers pin tables only, and the full pin-by-pin audit (20.1) still runs after schematic capture. Missing datasheet files: analogue mux, reset supervisor, port current-sense part, B16 replacement, TVS parts, power FETs, inductors, connectors. LM5123 has no worked design example: TI calculator or EVM guide still to fetch.
Requirements: 0/172  (CRITICAL open: 38, HIGH open: 102)
Next: (1) read the critic report and fix any pin-table error; (2) Phase 2: `intent_netlist.yaml` block by block starting with B1, calcs in `state/calcs/` (PV input protection first, then charger FB/ICHG/ILIM/ACUV/ACOV), I2C and GPIO maps, floorplan in the 70 x 100 F4 outline, layer-count justification (must cost 6 layers: the EVM is 6); (3) fetch datasheets for the missing parts listed above.

Correction to iteration 2: the count is 33 datasheet files (20 original, 13 candidates), not 36.

## Iteration 3  (2026-11-29)
Target: Phase 2 start: PV input protection, maps, floorplan, layer count, intent-netlist tooling
Changed:
- Seven power-part datasheet files committed; finding F-21 (`state/PHASE1_FINDINGS.md`).
- `state/calcs/pv_input.{py,md}`: the SPEC's two TVS rules contradict each other with real parts; proposal 54 V bidirectional TVS + low-side 100 V reverse FET, no ideal-diode controller (D-011).
- `state/calcs/gpio_map.{py,md}`: all 48 RP2350B GPIOs assigned and script-checked against the datasheet function table (PASS). 8 of 8 ADC inputs used, 2 spare pins.
- `state/calcs/i2c_map.md`: env-sensor cable goes on bus A behind its own isolator (the RP2350 has only two I2C controllers).
- CAD envelope v1 received and copied to `refs/pcb_envelope/` (uniform 15.6 mm part height). `state/CAD_SYNC.md` exchanges 6 and 7.
- Battery A facts from the vendor page: separate charge and discharge lead pairs, 7 A limit, no NTC lead. RISKS R-008, R-009, R-010; DECISIONS D-012.
- `state/floorplan.md`, `out/floorplan.svg`, `scripts/floorplan.py` (region checks PASS).
- `state/calcs/trace_widths.{py,md}` (IPC-2221 formula; IPC-2152 charts not available: open item), `state/calcs/layer_count.md` (4 layers proposed, 6 not dismissed; price NOT QUOTED).
- Intent netlist tooling: `state/intent/README.md`, `_shared.yaml`, `scripts/intent_check.py`, block B2 written (PASS).
- `scripts/stock_q.py`, `.venv` with a YAML parser.
Evidence: the files above.
Critic: not yet run on this iteration's calcs; due before Gate 1 (independent re-check of pv_input, gpio_map and the intent netlist).
In progress (background workers): connectors.md; boost calc; Pi rail and always-on calcs; pack-port switch design; intent blocks B1 and B8.
Honest gaps: no thermal calc yet; idle budget not written (waits for the always-on calc); layer-count prices not quoted; trace widths use the older IPC formula; several small parts have no datasheet file (listed by `scripts/intent_check.py`).
Requirements: 0/172  (CRITICAL open: 38, HIGH open: 102)
Next: (1) read each worker's result, log findings F-22 onward, commit; (2) intent blocks B3 hub, B4 ports, B7, B10, B12, B13 to B17 as their calcs land; (3) `calcs/idle_budget.md`, `calcs/thermal.md`, `calcs/battery_side.md` (fuse, TVS, shunt, reversed battery); (4) datasheet files for the small parts the checker lists; (5) independent critic on the Phase 2 package; (6) Gate 1 summary with teach-back questions, then STOP for Adi.

## Iteration 4  (2026-11-29)
Target: Phase 2 package: block calcs, full intent netlist, critics, thermal, connectors
Changed:
- Calcs: `charger_bq25756`, `boost_lm5123`, `pi_rail`, `always_on`, `port_switch`, `idle_budget`, `thermal` (each `.py` + `.md` in `state/calcs/`).
- Intent netlist complete at first issue: 13 block files in `state/intent/`, built into `state/intent_netlist.yaml`; `scripts/intent_check.py` PASS.
- Additions proposed: reverse-battery block (D-013), PV protection (D-011), port sense / trip / latch design, hot-zone temperature sensor.
- Thermal estimate F-30, RISKS R-011: the sealed box sheds about 8 W; design-to 70 C air / 85 C board with firmware shedding proposed. CAD accepted four heat-path changes (CAD_SYNC exchanges 9, 10).
- Connector datasheet pass `state/datasheets/connectors.md`, F-31, connector plan D-014: all power connectors right-angle on the short edges; CON-001 cannot pass as worded.
- Battery A changed by Adi to the CU-JAS351 pack (D-015, from the enclosure session's D18): hub block revised, R-008 and R-010 closed.
- CAD has put the board envelope on hold while it re-studies a smaller A (CAD_SYNC exchange 12, RISKS R-012).
Evidence: the files above; `state/AUDITS.md`.
Critic: `state/CRITIC/2026-11-29_intent_power_blocks.md`, `state/CRITIC/2026-11-29_intent_mcu_load_blocks.md` (independent pin audit of 401 IC pins: no wrong pin or net; four design findings, all fixed). Not yet critic-checked: thermal, connectors, the D-015 hub revision.
In progress (background workers): small-part datasheet files (16 parts); `calcs/battery_side` + `datasheets/fuses_lowprofile.md`.
Honest gaps: floorplan is out of date and cannot be redrawn until CAD issues a new envelope; no N-version re-derivation (20.3) yet; layer-count price not quoted; IPC-2152 not checked; B13 spares calc missing; derating table and connector mix-up table not written as their own files; NTC beta of the new pack unknown.
Schedule: Gate 1 (Dec 2) is AT RISK because the envelope is open (R-012). Everything else for Gate 1 can be ready on time.
Requirements: 0/172  (CRITICAL open: 38, HIGH open: 102)
Next: (1) take in the two workers' results, log, commit; (2) B13 spares calc, derating table, mix-up table; (3) N-version re-derivation of the charger, port switch and boost blocks by fresh workers; (4) critic on thermal, connectors and the revised hub; (5) when CAD sends the new envelope: redraw the floorplan with the D-014 connector strips; (6) Gate 1 summary with teach-back questions, then STOP for Adi. No placement before sign-off.

## Iteration 5  (2026-11-29)
Target: close the Phase 2 package short of the floorplan; independent checks; Gate 1 draft
Changed:
- Small-part datasheet files (16) and `nx138bk`, `bsc014n06ns`, `bss84l`, `mmbt3904l`, `fuses_lowprofile`; findings F-34 to F-41.
- Calcs new or revised: `battery_side`, `battery_input_stage`, `spares`, `derating` (new); `pi_rail` (5.160 V), `idle_budget`, `thermal`, `gpio_map`, `port_switch`, `charger_bq25756`.
- N-version re-derivation of charger, Starlink and Pi blocks (`state/nversion/`), diff and disposition (D-016).
- Intent netlist revised three times: 551 components, 284 nets, check PASS. Battery A input stage redesigned (D-017).
- `state/GATE1_SUMMARY.md` draft.
Evidence: the files above.
Critic: `state/CRITIC/2026-11-29_nversion_diff.md`, `_intent_revision.md` (0 critical, 4 high: all acted on), `_battery_input_stage.md` (0 critical, 2 high: one fixed, one is a decision for Adi: PRT-009 not fully closed).
Honest gaps: no floorplan (board outline with CAD, R-012); PRT-009 open; PWR-010 worst case not met on paper; 15 derating fails; thirteen rating-deciding parts not chosen; port-voltage buffer settling not reworked; SMDJ15CA on the pack side proposed but not in the netlist; some block notes quote superseded values; no bench data for anything.
Schedule: Gate 1 (Dec 2) AT RISK, waiting on the enclosure outline.
Requirements: 0/172
Next: (1) when the CAD session sends the new envelope: copy it to `refs/pcb_envelope/`, redraw `scripts/floorplan.py` with the D-014 connector strips and the D-017 4-circuit battery header, send CAD the inductor and block positions; (2) put the floorplan into `state/GATE1_SUMMARY.md` and remove DRAFT; (3) STOP for Adi's sign-off in `state/DECISIONS.md`. Smaller items that can be done while waiting: choose the thirteen open parts with datasheet files, rework `port_switch.md` section 8, add the pack-side TVS to B03, clean stale notes. No placement before sign-off.

## Iteration 6  (2026-11-29, night)
Target: floorplan on the approved outline; Gate 1 package complete
Changed: enclosure ground truth taken in (D-018: board 174 x 66.5, battery A = PR-CU-R567 84 Wh, wings LF-H, six-pin docks); `scripts/floorplan.py`, `state/floorplan.md`, `out/floorplan.svg` (check PASS); charger calc text for the new pack limits; `state/GATE1_SUMMARY.md` now READY FOR REVIEW; CAD_SYNC exchanges 13 to 17; R-012 closed.
Evidence: the files above; `~/dome/dome_cad/v2/state/DECISIONS.md` D19.
Critic: floorplan not yet critic-checked.
Honest gaps: calcs still on the previous pack where the pack matters (`battery_side`, `battery_input_stage` low-voltage corner, `idle_budget` autonomy, `thermal`); two wing NTC inputs not designed; no envelope export from CAD yet; everything in the F-41 list.
Requirements: 0/172
Next: (1) re-run the pack-dependent calcs for PR-CU-R567 / LF-H and the 8 V cut-off; design the two extra temperature inputs; (2) critic on the floorplan; (3) fold results into `state/GATE1_SUMMARY.md`; (4) STOP at HUMAN GATE 1 for Adi's sign-off in `state/DECISIONS.md`. No placement before sign-off.

## Iteration 7  (2026-11-30, overnight, Adi asleep)
Target: everything ready for placement while the board shape is open; work with the enclosure session
Changed:
- Shape requirements sheet for the enclosure side; floorplan inputs in a data file; first floorplan failed its critic (F-42).
- Calcs for the bar pack and LF-H wings, low-voltage corner, wing temperature inputs (ADS1115), charger default comparison (F-43).
- 26 block clusters from datasheet sizes with checker and drawings (`state/placement/`, F-44); two packing rounds (F-46, F-49): working outline 174 x 92 with three low blocks under the board, not yet a full pass.
- Footprint and symbol library audited and fixed: 83 pass, 0 fail, 15 not checked (`state/footprints.md`, `kicad/dome-a-core/libs/`, F-45, F-47).
- Open parts chosen as proposals (`state/OPEN_PARTS.md`), passives given packages, dock header polarity made consistent; calcs refreshed (F-48).
- Enclosure exchanges 19 to 25 (`state/CAD_SYNC.md`); open items for Adi in DECISIONS D-019.
Evidence: the files above. Intent check PASS (571 components, 292 nets). `cluster_check` PASS. `floorplan_pack` FAIL on P (reach, ends, leads).
Critic: `state/CRITIC/2026-11-29_floorplan.md` (failed, acted on); modules and layout P under review now.
Honest gaps: no layout passes its checks yet; board depth and two-sided assembly need Adi; `derating.py` rows stale; several datasheet figures to confirm on rendered pages (disk was full for part of the night); nothing through KiCad DRC; no bench data.
Schedule: Gate 1 (Dec 2) at risk: the floorplan depends on Adi's depth and scope decisions.
Requirements: 0/172
Next: (1) take in the critic on modules and layout P; (2) get the screw pattern from the enclosure session and re-pack around it; (3) update `derating.py` and `state/GATE1_SUMMARY.md` with D-019; (4) when Adi rules on depth, two-sided assembly, environment port and spares: final floorplan, then Gate 1 sign-off. No schematic capture or placement before sign-off.

## Iteration 8  (2026-11-30, overnight continued, Adi asleep)
Target: a floorplan that passes its checks at the enclosure's working outline (PLC-001); heat calc for the new enclosure
Changed:
- Packing rounds 3 and 4 (F-52, F-53): checkers rewritten, blocks redrawn from pads; 174 x 92 does not fit; 174 x 97 places the reduced scope, fails two checks.
- Independent review of round 4 (F-54): 0 critical, 5 high. Round 5 started against that list.
- `calcs/thermal` re-run for the new enclosure, stale constants refreshed (F-55).
- DECISIONS D-020 (depth 97 working, scope, two-sided assembly); `state/GATE1_SUMMARY.md` brought up to date, still DRAFT.
- Enclosure exchanges 26 to 31: shell moving to 174 x 97 with the working screws, ninth post, rests and bosses.
Evidence: `state/placement/PACKING.md`, `layout_R4_min.json`, `state/CRITIC/2026-11-30_layout_R4.md`, `state/calcs/thermal.md`, `state/CAD_SYNC.md`.
Critic: `state/CRITIC/2026-11-30_layout_R4.md`: layout R4_min not fit to place from.
Honest gaps: no layout passes; 61 of 78 inter-block signal nets had no reserved path in round 4; heat path through lid blocks rests on assumed FET junction-to-top figures; SS54 clamp on the Starlink input probably insufficient; no pack A datasheet file; `BOARD_SHAPE_REQUIREMENTS.md` area and depth figures predate the packing rounds; nothing through KiCad DRC; no bench data.
Schedule: Gate 1 (Dec 2) at risk: needs Adi's answers on depth, scope and two-sided assembly (D-020), and a passing floorplan.
Requirements: 0/172
Next: (1) take in round 5 (`layout_R5_min.json`): re-run both checkers, independent critic, send positions to CAD; (2) put the passing floorplan into `state/GATE1_SUMMARY.md` section 4; (3) SS54 clamp: choose a part from the datasheets or list for the bench; (4) STOP at HUMAN GATE 1 for Adi's sign-off in `state/DECISIONS.md`. No schematic capture or placement before sign-off.

## Iteration 9  (2026-11-30 to 2026-12-01)
Target: a floorplan that passes its checks on the shape the enclosure can really give (PLC-001)
Changed:
- Adi's direct decisions recorded (D-022): Starlink from the battery, no boost; one-sided; 4 layers; two packs in A (one droppable); panels adjustable. D-021 (U shape round the Pi, relayed), D-023 (flow rule: doubling-back is a warning; needs Adi's ruling).
- Calcs: `two_pack_a`, `starlink_direct`, `pv_config`, `mixed_bank`, `shrink_options`, `thermal` re-run. Proposed netlist changes NOT applied.
- Packing rounds 5 to 14 (F-56 to F-72): polygon outlines, stricter checker (pads, lanes, balance, routes, stretch, leads), seeded faults. First strict PASS: plain rectangle 192 x 112 mm, 21,504 mm2, seeded faults 68 of 68 (F-72). Not reviewed by a critic.
- Enclosure exchanges 32 to 62: outline moved from a bar to a U round a turned Pi; envelope v4 (band 174 x 94 with notches, legs, side strips, 13 posts, 22,306 mm2) received 1 Dec. Round 15 (packing on v4) started.
Evidence: `state/placement/PACKING.md`, `out/G2_192x112_check.txt`, `out/seeded_faults_G2.txt`, `state/CRITIC/2026-11-30_layout_G1.md`, `state/CAD_SYNC.md`.
Critic: G1 reviewed (1 critical, 3 high; cured or partly cured in G2, PACKING.md R13.5). G2 and V4 not yet reviewed.
Honest gaps: no pass on the real outline yet; `state/GATE1_SUMMARY.md` sections 4 and 7 out of date; netlist still has the boost and one battery input; no bench data; machine short of disk and memory stopped work for part of 30 Nov.
Schedule: Gate 1 is due Dec 2. AT RISK: it needs the v4 packing result, a critic pass, the netlist changes Adi must approve, and his sign-off.
Requirements: 0/172
Next: (1) take in round 15 (layout_V4_*): re-run the checker myself, independent critic, send CAD the five answers of exchange 62; (2) rewrite GATE1_SUMMARY sections 4 and 7; (3) STOP at HUMAN GATE 1. No schematic capture or placement before sign-off in `state/DECISIONS.md`.

## Iteration 10  (2026-12-01)
Target: a passing floorplan on the frozen envelope (PLC-001); packs must not charge each other (D-024)
Changed:
- Envelope v4 then v5 (frozen, 22,010 mm2, 14 posts) received; packing rounds 15 to 18 (F-73 to F-75, F-80). Best: `layout_V6_D96.json`, 32 of 34.
- Reference designs studied; `state/refs/CAPTURE_CHECKLIST.md` (F-76). Four fixes proposed, not applied.
- Whole-design critic: NOT FIT for Gate 1 (F-77). D-024 recorded; pack isolation study, critic, follow-up (F-78, F-79, F-81).
- `pcb-critic` agent and `dome-kicad` skill written in `~/dome/dome_a_board/.claude/` (uncommitted there).
Evidence: `out/V6_D*_check.txt`, `state/placement/ROUND18_HANDOFF.md`, `state/calcs/pack_isolation_a1.md`, `state/CRITIC/2026-12-01_*.md`, `state/CAD_SYNC.md` (to exchange 73).
Critic: whole design NOT FIT; pack isolation as first drawn NOT FIT. Round 18 layout and the A1 follow-up not reviewed.
Honest gaps: no floorplan passes; netlist stale (boost, one battery input) and no change approved; `scripts/intent_check.py` misses seeded faults (swapped sense pins, flipped polarity, wrong value) and rewrites the netlist file when run; GATE1_SUMMARY sections 4 and 7 stale; thermal and rating calcs not re-run after D-022; no pack or panel datasheet; CAD has not been sent the phase-1 answers.
Schedule: Gate 1 (Dec 2) WILL SLIP; critic's estimate Dec 4 to 5, order not before Dec 8 to 9. Reported to Adi.
Requirements: 0/172
Next: (1) read `state/placement/ROUND18_HANDOFF.md`; finish the four signal lanes at D 96, then seeded faults, `out/V6_positions.txt`, PACKING.md Round 18, pcb-critic; send CAD the five phase-1 answers and the +1,544 to 1,765 mm2 from pack isolation; (2) pcb-critic on `pack_isolation_a1.md`; (3) fix `scripts/intent_check.py`; (4) owed calcs (VLOAD spike at Q1201, ADC_AVDD filter, thermal, ratings); (5) rewrite GATE1_SUMMARY, STOP at HUMAN GATE 1. Waiting on Adi: pack isolation scope, D-023, netlist change batch, spares and CON-007, dish bench test, pack and panel datasheets, scope or dates. No schematic capture or placement before sign-off.

## Iteration 11  (2026-12-01 night to 2026-12-02, overnight run on branch `overnight/2026-12-01`, NOT merged)
Target: everything on the whole-design critic's list that does not need Adi (H1, H4, H8, H9, M2 to M6, M8, L1); D-026 taken in.
Changed:
- Checks: `scripts/intent_lib.py`, `intent_check.py` (no write on failure, stale-netlist check, `--rev`), `intent_rules.py` (22 rules against `state/intent/rules.yaml`), `intent_seed_faults.py` (87 faults), `netlist_diff.py` (pin, value, fitted state, pads).
- Netlist (proposal on the branch): B12 for D-022 and D-027; fallbacks in B01, B02, B07; sourced values in B08; note and rating fixes in B04, B10, B13. 542 components, 278 nets. `state/intent_netlist.yaml` rebuilt.
- Calcs: thermal, derating, idle_budget, gpio_map, port_switch (check only), trace_widths, layer_count re-done without the boost; new pv_negative_surge, starlink_kick, ts_lead_protection, pack_isolation_a2, protection_coordination (if present).
- DECISIONS D-025 (schedule, proposal), D-026 (Adi: boost optional, packs must not be able to charge each other), D-027 (Starlink header and breaker, agent's choice, needs Adi). RISKS R-013. Six requirements added. `state/GATE1_SUMMARY.md` rewritten.
Evidence: `overnight/STATE.md`, `overnight/MORNING_REPORT.md`, `overnight/checks/`, `state/CRITIC/2026-12-02_*.md` (five reports).
Critic: five passes, every one NOT FIT for the gate. Acted on: everything that was a script, a note, a value or a calc. Not closed: pack isolation (bench + Adi), floorplan, heat, fuse coordination with the Pi running, the GV-5 fallback.
Honest gaps: no schematic, no board, no floorplan that passes; B03 and B04 still the old single-input, non-isolated circuit; 36 open rule findings; calcs battery_side, battery_input_stage, low_voltage, charger pack list stale; the sourced B08 values and the protection-coordination calc have not been seen by a critic; no bench data.
Schedule: Gate 1 slipped (D-025). Earliest Dec 4 to 5 if Adi rules on 2 Dec.
Requirements: 0/178  (CRITICAL open: 40, HIGH open: 106)
Next: (1) read `overnight/MORNING_REPORT.md` section 4 with Adi and record his rulings in DECISIONS; if he approves the branch, merge it; (2) with the pack count decided: apply `pack_isolation_a2.md` section 1 to B01 / B03 (and B04 after `port_switch.md` is re-run), critic, then re-run battery_side, battery_input_stage, low_voltage, idle_budget, thermal; (3) floorplan on envelope v5 with the new module list (start from `state/placement/ROUND18_HANDOFF.md` section 4), seeded faults, critic; (4) GATE1_SUMMARY sections 2 to 4, then STOP at HUMAN GATE 1. No schematic capture or placement before sign-off in `state/DECISIONS.md`.

## Iteration 12 (2 to 3 Dec 2026): owner's cuts, plan frozen
Netlist V6g frozen: 390 parts (was 699): D-029 (Pi is the only computer, fuse + crowbar per pack, BTG7016A Starlink switch), D-030 (button to Pi J2, HAT chip cut), D-031 (2 oz outer, agent's pick). Checks: intent_check PASS; 38 rule findings (all on the exceptions list); seeded faults 204/204. Floorplan frozen: `state/placement/layout_FINAL.json`, band depth 95, 32/36 (all placement checks pass; 4 routing items). Critic: `state/CRITIC/2026-12-03_plan_freeze.md` (freeze with fixes; fixes applied, 36 caps OPEN without stock).
Owner's page: `state/PLAN.md`. Deadline: board ready Dec 5.
Next: (1) Adi signs `state/PLAN.md` (Gate 1) and confirms D-029 / D-030 / D-031 in his words in DECISIONS.md; (2) schematic capture in KiCad from `state/intent_netlist.yaml` with Copper (dome-kicad skill), one sheet per block, netlist_diff after each; (3) placement from `layout_FINAL.json`; (4) routing, power first, plane rules from `state/calcs/layer_count.md`.

## Netlist V7 (3 Dec 2026)
- Done: critic 2026-12-03_schematic_readiness C1 (dock charge path LM74800 back-to-back, D-032), M5 cuts (D-033), M1 stale rules, M2 maps, M7 Pi set point (D-034), M4 parts (D-035). 390 -> 363 parts (364 -> 339 fitted). New rule R27 (off paths), seeds V7a-f. Outputs: overnight/checks/*_v7.txt. Rule changes logged in overnight/STATE.md.
- NEXT SESSION FIRST: update `state/calcs/trace_widths.py` (declared bus parts U601 / Q601 / Q602 gone, VLOAD -> VBAT_SYS), then re-run protection_coordination.py, thermal.py, energy_v6.py, idle_budget.py on V7; then shrink the floorplan boxes per `state/placement/BLOCK_SIZES_V7.md` (b15_sht40 empty; b11_pi_sig, b03_bar over 2x).

## Calcs V7 (3 Dec 2026, branch `overnight/2026-12-01`, not pushed)
Target: close the open calculation items of netlist V7 (trace widths, thermal, protection coordination; R109 stock; Pi 4.86 V flag; PLAN exceptions).
Changed:
- `state/calcs/trace_widths.py` (bus = BAT_BANK + VBAT_SYS, DC_MID rows, self-test re-targeted, writes `bus_widths_v7.md`), `thermal.py` (Q601 rows out, Q405 / Q408 rows in, L1001 search), `protection_coordination.py` (C4 on VBAT_SYS, new C12 rows), `charger_bq25756.py` (R3 pair, wing line restored), `pi_rail.py` (section 3a: harness read from the netlist, board-end contact at the Micro-Fit maximum).
- Netlist: R109 24.3 k + new R161 300 R 0.1 % (D-036); R1020 100 R -> 1.05 k (D-037); BAT_BANK, VBAT_SYS, GND, PK_A1 / PK_A2 / P1_PK / P2_PK i 12.6 -> 12.7 A. rules.yaml R4 legs (ACOV pair) and Pi divider expect; seeds S07c, V6p re-targeted to the new values.
- PLAN.md exceptions rewritten (20 kept, none untrue; 6, 7, 10, 16, 20 changed); ARCHITECTURE_V7 calcs section; DECISIONS D-036, D-037; `state/stock/v7_calcs_stock_2026-12-03.txt`.
Evidence: the five .md outputs above, `state/calcs/bus_widths_v7.md`.
Checks: intent_check PASS (364 parts, 340 fitted, 163 nets); intent_rules 32 findings (was 31: + the Pi divider over PWR-007, D-037); seeded faults: see the commit message.
Critic: none on this pass (no subagents, as instructed). Owed: pcb-critic on D-036, D-037 and the three calcs.
Honest gaps: Pi-end harness contact 20 mohm ASSUMED (the Pi margin, 9 mV, rests on it); L1001 verdict rests on an assumed thermal resistance; energy_v6.py and idle_budget.py not re-run on V7.
Next: (1) floorplan agent takes `state/calcs/bus_widths_v7.md` (bank 2.0 mm per side doubled; Pi 5 V buck-to-J1001 at most 2 mohm each way); (2) pcb-critic on D-036 / D-037 and the calcs; (3) re-run energy_v6.py, idle_budget.py on V7; (4) Adi signs PLAN.md (Gate 1).

### Calcs V7, follow-up (3 Dec 2026, coordinator)
- D-038: J1001 six GND (9, 19 GND; +5 V on 10, 20), R1020 909 R: Pi pins 4.880 V worst at 5 A, 5.232 V max (18 / 18 mV, centred). D-037's value and 12.7 A net retype undone (bank back to 12.6 A).
- PWR-007 recorded as a requirement conflict with proposed text (D-038), removed from the exceptions (now 19). Board-end contact VERIFIED (Micro-Fit p.12, 15 mohm); Pi end UNVERIFIED, bound 25 mohm.
- ARCHITECTURE_V7 J1001 table; seeds S05c, V6d7, V6e3, V6p re-targeted; rules.yaml R5 J1001 row.
Next first: floorplan agent: J1001 now has no empty circuit (harness: 20 wires); then pcb-critic on D-036 to D-038.

## Final fixes (3 Dec 2026, CRITIC 2026-12-04_final_readiness, one batch)
- H2: charge ceiling 3.00 A total (top 3.18 A, one pack taking all; LF-H 3.45 A / PR-CU-R567 3.3 A), replaces "never above 8 A"; 2.2 A pin ceiling safe alone; R114 16.5 k evaluated, rejected (D-039). PLAN, ARCHITECTURE_V7, charger_bq25756, two_pack_a, thermal, pack_isolation_v7 notes; energy_v6 re-run at 3.00 A (Pi-always-on + SPEC dish now -179 Wh/day at 4 PSH).
- M5: Pi watchdog + charger watchdog + EN_TS never cleared (D-040).
- M3: BTG7016A EP vias 0.3 / 0.85, filled and capped (POFV), cost NOT ON FILE; only footprint with in-pad vias; layout rule for U101 / FET pads (D-041); kicad-cli load 14 / 14.
- M2 / M7: floorplan V16b (rest R4 under J1001; Pi feed 5.9 A; fields at 0.96 A per via): 32 / 36 on checker V9, new honest FAILs flow and returns; seeds 12 / 12 (D-042, HANDOFF_V16b.md).
- M1 / M4 / L5: PLAN rewritten (bring-up notes, parts we supply, bench tests). FINAL_HANDOFF.md and layout_FINAL.json marked superseded.
Checks: intent_check PASS (364 / 163 / 894 / 28 nc); intent_rules 32 (all mapped); seeds 211 / 211, 12 blind spots.
Next first: (1) Adi signs PLAN.md Gate 1 (picks D-031 to D-042, PWR-007 and PWR-003 texts); (2) pcb-critic on D-039 to D-042 and V16b; (3) capture; at layout close V16b `flow` (Pi feed to about 10 mohm) and `returns` (F_BB_P2 in two rows or split).

## PV parallel (3 Dec 2026, owner instruction, DECISIONS D-043)
Target: re-rate B02 and the BQ25756 input side of B01 for two panels in PARALLEL (about 18 V Vmp, 22 to 23 V Voc, 12 A Isc: owner's figures, ASSUMED, no panel datasheet). PRT-001, PRT-002, PRT-007, PWR-001, PWR-013, PWR-014, PWR-015, PWR-016, INT-003, REL-002.
Changed: D201 5.0SMDJ54CA -> 5.0SMDJ33CA/TR13 (C112941, 10,612); R108 63.4 k -> 66.5 k, R109 24.3 k -> 45.3 k (0.1 %), R161 removed; PV-side nets typed at the 53.3 V clamp; J201, F201, Q201, R117, R101, L101, Q101-Q104, C101-C117 kept (checked). Calcs: pv_cold_voc, pv_input (rewritten), charger_bq25756 (3, 4c new, 6), trace_widths (+ fault-loop row; also picked up the D-039 3.00 A ceiling it had not been re-run on). rules.yaml PV rows and seeds S07c / S27 re-targeted. PLAN: PV line, exception 17 removed (new 19: 12 A fault / series-string hazard), checks. RISKS R-014.
Evidence: `overnight/checks/intent_check_pvpar.txt` (PASS, 363 / 162), `intent_rules_pvpar.txt` (14 findings, was 32), `seed_faults_pvpar.txt` (211 / 211, 12 blind spots).
Critic: none (no subagents, as instructed). Owed: pcb-critic on D-043.
Width: PV running width unchanged (7.4 A, 0.60 mm per side); NEW fault loop J201-F201-D201 at 12 A: 1.2 mm per side doubled / 3.0 mm one layer (`bus_widths_v7.md`). Floorplan not edited.
Next: (1) floorplan agent applies the PV fault-loop width; (2) pcb-critic on D-043; (3) Adi: panel datasheet, MC4 Y combiner + tree cable, bench test of the boost region (PLAN bench list) before deployment.

## Per-pack charge sense (3 Dec 2026, owner instruction "i need these to just charge properly", DECISIONS D-044)
Target: lift D-039's 3.00 A total cap without letting any pack exceed its maximum. Packs (owner): A1 / A2 LF-H 2.25 / 3.45 A; docks PR-CU-R567 1.32 / 3.3 A.
Changed: +R317, R337 (B03), R423, R453 (B04): 5 mohm WSLP2512 (C844913) between CHG_BUS and each charge FET; +U502 PAC1954T-E/4MX (C3687526, stock 500) at 0x10 + C507 (B03); nets A1_CHG_IN, A2_CHG_IN, P1_CHG_IN, P2_CHG_IN. 369 parts / 345 fitted / 166 nets. Pack names corrected in J301 / J321 / F401 / F431 / B01 notes.
Numbers (`calcs/charge_sense.md`): budget 2.44 % gain (PAC gain over temperature 1.0 % ASSUMED) + 20 mA; thresholds A 3.00 A, docks 2.85 A (worst true 89.7 % / 89.1 % of max); total ICHG_REG <= 7.50 A (top 7.80 A, inside the 8.03 A rows); safe total 2.80 A; pin fallback 2.32 A top. Harvest at 4 PSH 646 Wh/day (was 410). Area about 190 mm2, fits V16b boxes by area; floorplan not re-run.
Docs: DECISIONS D-044 (D-039 marked superseded), PLAN (Pi software, exceptions 5 / 11 / 15, PWR-003 / FWH-002 text, buy list, bench tests), ARCHITECTURE_V7, i2c_map, charger_bq25756 sections 2 / 7, energy_v6 re-run, bus_widths (new nets 8.5 A, no width change), HANDOFF_V16b, RISKS R-015, datasheets/pac1954.md.
Rules: new R28 (one listed shunt per pack charge path) + seeds D44a to D44h; rule-row changes logged in overnight/STATE.md (3 Dec, D-044).
Checks: intent_check PASS (369 / 166 / 919 / 28 nc); intent_rules 14 findings, the same 14 as before; seeds 219 / 219, 12 blind spots (`overnight/checks/*_d044.txt`).
Critic: none (no subagents in this run). Owed: pcb-critic on D-044 (artifacts: charge_sense.md, pac1954.md, B03 / B04 diffs, R28).
UNVERIFIED: PAC1954 gain over temperature; shunt pulse rating (reversed A pack); charger response time to an ICHG_REG write; pack pulse-charge ratings; KICHG at 22.6 k.
Next first: D-045 (owner: series panels), then pcb-critic on D-044 / D-045.

## Panels back in series (3 Dec 2026, owner decision, DECISIONS D-045; supersedes D-043)
Changed: D-043 reversed on B01 / B02 / _shared / rules / seeds / pv calcs / trace_widths (3-way, D-044 kept): D201 5.0SMDJ54CA, R108 63.4 k, R109 24.3 k + R161 300 R, PV nets at 87.1 V. Notes re-checked against 6 A Isc and the D-044 ceiling (F201 60 %, J201 60 %, R117 above Isc, L101 85 % of Isat at 1.25 x 8 A, gate-drive worst stack 1.12 W vs 1 W: back). Label "PV SERIES STRING, 60 V MAX" at J201 (flag: above the 57.9 V cold TVS breakdown).
New calc: `calcs/pv_cable.md` (10 AWG drop / loss at 20 to 80 m; hot-plug peak 59.1 V max; arrester requirements). charger_bq25756 sections 3 / 4b / 6 re-run; pv_input and pv_cold_voc are the netlist basis again.
Docs: DECISIONS D-045 (D-043 marked superseded), PLAN (block row, exception 19 = solar surge, buy list, bench test), ARCHITECTURE_V7, HANDOFF_V16b (PV loop width back to 7.4 A), RISKS R-014 closed, R-016.
Checks: intent_check PASS (370 / 167 / 921 / 28 nc); intent_rules 32 findings (18 solar rows back, all exception 19); seeds 219 / 219, 12 blind spots (`overnight/checks/seed_faults_d045.txt`).
Critic: none. Owed: pcb-critic on D-044 and D-045.
Next first: Adi picks the PV surge arrester and confirms the J201 label figure (60 V vs 55 V); then pcb-critic on D-044 / D-045; then capture.

## 4 Dec 2026: fixes after the five overnight audits (D-046 to D-060)
- Done: circuit, parts, firmware-rule and document findings of `state/CRITIC/2026-12-04_overnight_1..5` (placement geometry excluded). OV barrier U105 (D-046), ICHG ceiling on the dock lines (D-047), Dd EN from the pack node (D-048), charger init list + dawn analysis (D-049), per-A-pack temperature gates and fixed TS (D-050), charger I2C buffer (D-051), pull-downs 2.2 k (D-052), battery-net ceramics (D-053), J201 55 V label + 1.0 mm PV clearance rule (D-054), second PV TVS (D-055), IMON divider (D-056), button ESD fitted (D-057), box-temperature energy statement (D-058), part numbers (D-059), INA237 (D-060).
- Checks: intent_check PASS (404 / 187 / 1030); intent_rules 29 (all exceptions); seeds in `overnight/checks/seed_faults_d057.txt`; library loads.
- **Next session does first:** the placement session takes `state/placement/NEW_PARTS_D046.md` and the critic overnight_5 findings into floorplan V17 (the A charge cells now need a second FET each; U502 above the bar; the OV barrier after JP101; the 1.0 mm PV net class). Then: Gate 1 sign-off by Adi, the EVM bench afternoon (`calcs/dawn_start.md` 5), the one-day A-pack sun test (R-011), and only then capture.

## 4 Dec 2026: solar audit fixes (D-062 to D-067, `CRITIC/2026-12-04_solar_audit_pre_floorplan_handoff.md`)
Target: C1, C2, H1, H2, H4, M1 to M5, M7, L1, L3 to L5 of the solar audit (H3, M6, L2 are placement / routing: the floorplan session's). Owner rulings: no earth at the site; placement-affecting netlist changes first.
- Netlist (413 parts, 391 fitted, 188 nets): D205 across Q201, D206 PV+ to GND (D-062); eight soft 2.2 uF GCJ at the buck input, C116 / C117 / C1209 soft (D-063); R108 130 k, R109 26.1 k, R161 out: ACUV 8.1 V, floor 9 V, ACOV 52.34 to 53.52 V (D-064); one shared ICHG leg R162 9.76 k switched by either dock line or the A-pair chain R179 / Q112 / Q113 / Q114 on ICHG_A_EN (GPIO22, freed by tying the Starlink DEN to IN), R163 / R1203 out (D-065); C104 to C106 to the panel side of R101 (D-066).
- Rules: new R29 (PV TVS), R4 floor and A-pair rows, R12 / R16 / R23 / R2 rows re-pointed (logged in overnight/STATE.md). Seeds: the audit's A to F permanent + 23 new.
- Calcs: `pv_common_mode.md`, `ichg_hw_ceiling.md` (d062_calcs.py), `pv_mlcc_d063.md`, `acp_acn_surge.py/.md`, `f201_justification.md`, `charger_bq25756.md` 4d, `pv_input.md` 8, `charge_sense.md` 8, `energy_v6.md` 0b (per state + 80 m cable), `thermal.md` (Q108 / Q109 / A pairs; two stale checks repaired).
- Docs: DECISIONS D-062 to D-067; PLAN (block row, counts, checks, software, exceptions 9 / 11 / 15 / 18 / 19 / 22, new 23, buy list, bring-up, bench); ARCHITECTURE_V7 (VAC_DPM 8.84 V, ICHG_A_EN, sweep suspension, load-through-node, PV heater check, alarm text, DEN = IN, J1001.17); RISKS R-016 / R-020 updated, R-021 to R-024 new; `state/BONDING_FLOATING_BOX.md`, `state/PV_ISOLATOR.md`, `out/BRINGUP.md`, `out/FIELD_SERVICE.md` started; requirements evidence (PARTIAL, passes still false); placement delta `state/placement/NEW_PARTS_D061.md`; response `state/CRITIC/2026-12-04_solar_fixes_response.md`.
- Checks: intent_check PASS (413 / 188 / 1050 / 31 nc); intent_rules 32 findings, all mapped in PLAN exception 18; seeds `overnight/checks/seed_faults_d062.txt`.
- Critic: none on these fixes (owed: pcb-critic on D-062 to D-067, artifacts only).
- Honest gaps: GCJ 2.2 uF DC-bias curve (proxy used); D205 / D206 stock 164; M4 is a lumped model, not SPICE; bypass-diode drop, hot Vmp and the breakdown tempco ASSUMED; idle_budget.py not re-run.
- **Next session does first:** the floorplan session takes `state/placement/NEW_PARTS_D061.md` (D205 within 5 mm of Q201, D206 beside D201 / D204, C156 to C159 in the buck input loop, the ICHG cluster at U101 pin 9, C104 to C106 on the panel side of R101, J1001.17 lane to the ICHG cluster) and audit H3 / M6 / L2; then pcb-critic on D-062 to D-067; then Gate 1 sign-off by Adi.

## 4 Dec 2026: fixes after the review of D-062 to D-067 (D-068 to D-072, `CRITIC/2026-12-04_critic_D062_D067.md`)
- Netlist 424 parts / 402 fitted / 194 nets: DEN peak hold D1205 / C1212 / R1213 (H1); R181 at the ICHG pin, R114 15.8 k behind it, switch pairs Q115 to Q117, R162 out, TP118 (M2); D205 -> 5.0SMDJ54CA (M3); RAC_SNS 2 mohm, R117 7.15 k, polymers 4 / 4 with new C160 (M4); D207 FSV12100V, R182 at the VAC pins, R203 in the D203 leg (H3).
- Rules: R29 by LCSC on every diode on a net of 40 V or more (H2); no-firmware ICHG row walks the pin network; TCR in set points (L1); logged in overnight/STATE.md. Seeds: the critic's K1 / K3 / K10 / K12 + 19 more; 277 / 277 (`seed_faults_d068.txt`), clean re-run `seed_faults_d068b.txt`.
- Calcs: `starlink_den_hold.md`, `pv_negative_cm.md`, `long_cable_stability.py/.md`, `no_firmware_floor.py/.md`, `ichg_hw_ceiling.md`, `acp_acn_surge.md`, `energy_v6.md` 0b (docks-only clipped), `thermal.md` (boost rows), `gpio_map.md`, `charger_bq25756.md` 4d (bypass diodes).
- Docs: DECISIONS D-068 to D-072; PLAN (counts, checks, exceptions 11 / 15 / 18 / 19, PWR-003 text, buy list, bench list); ARCHITECTURE_V7 (CLS 30 kHz / 50 %, IAC on 2 mohm); RISKS R-016 / R-020 / R-023 updated, R-025 to R-028 new; BONDING_FLOATING_BOX owner checks; `out/BRINGUP.md` ICHG resistance and DEN checks; response `CRITIC/2026-12-04_critic_D062_D067_response.md`; placement delta `state/placement/NEW_PARTS_D068.md`.
- **Next session does first:** the floorplan session takes `NEW_PARTS_D068.md` (C160 on the panel side, R181 at pin 9, D207 beside D206, Q115 to Q117 beside their partners, D1205 / C1212 / R1213 at U1201) on top of `NEW_PARTS_D061.md`; then an independent critic on D-068 to D-072; then Gate 1 sign-off.

## 4 Dec 2026: fixes after the review of D-068 to D-072 (D-073 to D-078, `CRITIC/2026-12-04_critic_D068_D072.md`)
- Netlist 435 parts / 411 fitted / 199 nets: EVM ICHG RC not fitted, footprints behind R181 (H1, owner: no added parts); 1 M gate resistors R183 to R187 (M1); pin clamps D110 to D112 (M2); midpoint pads TP119 to TP121 (L2). Placement delta `state/placement/NEW_PARTS_D073.md`.
- Rules: single-fault scan on the no-firmware ICHG row; value rows for R182 / R203; proposed-exception tags on every FAIL (33 of 33 tagged, none accepted). Seeds `overnight/checks/seed_faults_d073.txt`.
- Calcs / docs: `long_cable_stability.md` reading corrected + damping sizing (R139 / C136 stay DNP: reason in D-077), `pv_cable.md` hot-plug re-run (58.6 V), ARCHITECTURE_V7 hard-coded start constants, BRINGUP per-FET checks, PLAN exception 19 (three pins), D-078 owner text for the hung-Pi case.
- **Next session does first:** floorplan session takes NEW_PARTS_D073.md; D-078 owner-accepted (exception 11); independent critic on D-073 to D-077.

## 4 Dec 2026: floorplan V18 (round 32, critic `2026-12-04_floorplan_viability.md`)
- V18 on outline V9 (`layout_V18_D89.75.json`, own name + sha256), checker V11 39 / 45, module checker V11 8 FAILs, coverage 435 / 435. ICHG cluster at pin 9 (R181 0.67 mm), hot-loop ceramics turned by rule with a pad-based loop test, Q102 / Q103 own GND fields, S4 moved off U101, MLCCs out from under the lid steps, 3 fiducials + panel plan, delta proximity rules and two-sided Kelvin checked and seeded (S20 to S31, K1 / K2). Auto-mover retired. D-079 proposed.
- Open: scoped D-054 signature; D205 8.1 mm; clamps D110 to D112; PI_3V3 / CHG_VABS / P1_NTC_ADC lanes; Pi flow budget; Kelvin lane over Q105; R139 / TP104 0.76 mm; enclosure acceptance of outline V9.
- **Next session does first:** read `state/placement/HANDOFF_V18.md` "Next session does first"; fix the Kelvin / Q105 crossing and R139 / TP104 in the charger build; then an independent pcb-critic on V18.
- Round 32b (same day, coordinator fix round): seed script fixed; seeds 43 / 43 on commit 51422a9 (`out/V18_seeded_faults.txt`); Kelvin / Q105, R139 / TP104, D103 / Q105 closed; clamps under the 6 mm coordinator ruling; checker V11 40 / 45, module checker 1 FAIL (D205). Pi-feed split tried and switched off (checker cannot follow split pieces). Next: split the PV block for D205, ADC move for the lanes.
- Round 34 (5 Dec): PV split adopted (D205 2.57 mm), C158 / C159 and the boost loop fixed, Q103 field back, J1001 rebuilt from the netlist with a pad-net parity check, tabs off copper, screw 3.4 / 7.0 mm; F3 partly (R111, R117 under 3 mm). Checker V11 39 / 46 with new routing regressions (CHG trunk end, PV_CONN_P field, a floating fill region, D203 0.05 mm, I2C_A to J1001). Next: fix those routing items, then F3 for R110 / R118, M1, M2.
- Round 36 (5 Dec): CHG trunk restored (TP111 / ICHG test pad off CHG_LINK's path), F3 resistors at their pins, J1201 on its JST VH kind with a part-kind check; checker V11 42 / 47, seeds 48 / 48. Stopped: routing items (I2C_A / CHG_VABS / P1_NTC_ADC / PI_3V3 lanes, two detours, Pi flow budget), TP108 / TP109 / R112 over 6 mm, M1, M2 go to KiCad.
- Round 37 (5 Dec): placement-reasonableness audit (B1, H1 to H4, M1 to M8, short audit M1 / L1) by explicit tables (scripts/build_modules_v8.py), new pin-side block b01_pin_v8; checker V11 40 / 48 with new rows `part links` and a `ratsnest` log (6583 -> 5897 mm, 1316 -> 923 crossings), different-PV-net clearance, letter-pin pad nets, alias dropped. Regression: PK_P1 unrouted (via field F03 across P1's entry). **Next session does first:** the P1 fix in HANDOFF_V18 round 37 and one generator run.
- Round 37b (5 Dec, coordinator-approved third run): TP407 back on the dock R cell strip; PK_P1 routes, F03 back; checker V11 41 / 48. Open: floating 48 mm2 fill at (133, 63) / far stitch fields, CHG_TS2_LEAD lane, REGN detour to chgpin (route order; HANDOFF_V18 round 37b).

## Round 38 (5 Dec 2026): owner-approved solid-U outline V10 adopted, posts audited (D-080)
Target: owner's 5 Dec approval of the shape + his two questions (mid-body posts and heat; PV vs Ethernet cables). PLC-001, PLC-005, MEC-001, MEC-003, MEC-004, THM-001.
Changed: `state/placement/outline_V10.json` (`scripts/make_outline_v10.py`), `scripts/floorplan_gen_v19.py` -> `state/placement/layout_V19_D89.75.json` (run 2; run 1 hit its own 25 min cap) + `scripts/patch_v19_pvret.py` (PV_POS_G / G_Q201 back to 37b: the V10 leg let the router put PV_POS_G through Q201's return field), seeds S16 / S17 / S18 / S26 made post-set independent. No part moved; netlist untouched.
Evidence: checker `out/V19_D89.75_check.txt` 43 PASS / 5 FAIL of 48 (37b 41 / 7; all 5 FAILs pre-existing), module checker 3 FAILs (F3, as 37b), seeds `out/V19_seeded_faults.txt` 55 / 55; flex `state/calcs/board_flex_v19.md` (pushes 0.29 mm max, lid worst 0.21, 85 N 0.41, U101 485 ue, MLCC 947 ue C132; no rest redundant); heat `state/calcs/post_heat_V10.md` (mid posts 68 / 70 C at 45 C air, 93 / 95 C at 70 C air: over ASA HDT 1.8 MPa there -> metal-bearing mid posts asked); cables `state/calcs/cable_clash_V10.md` (PV / Ethernet 27.4 mm apart, no clash; post S20 on the kitV Ethernet stand-in: re-route given); CAD package `out/cad_V19/`, render `out/V19_floorplan.png`.
Critic: none in this round (owed: independent pcb-critic on V19 and on the heat / cable calcs, artifacts only).
Next: enclosure acceptance of V10 + 8 posts (metal at S20 / S13) + Ethernet re-route; then the 37b routing items + L_conn_pi_bar detour in one generator run; then pcb-critic on V19.

## Round 39 (5 Dec 2026): posts refined, mounting holes specified, CAD handoff (D-081)
Target: the owner's two asks of 5 Dec ("refine" the screw posts; a handoff with every floorplan detail for the CAD agent). MEC-001, MEC-003, MEC-004, MEC-005, MEC-007, MEC-008, MEC-012, THM-001, PLC-001.
Changed: new calc `state/calcs/post_options_V19.py` -> `post_options_V19.md` (search + sets A / B / C on the heat, plate and cable models; flex runs `board_flex_v19_{A,B,C}.*`); `scripts/cad_package/make_cad_package.py` (hole spec, connector geometry, plug rooms, height grid, panel tabs; parts from the layout); `out/cad_V19/HANDOFF_TO_CAD.md`, `board_model_V19.json`, DXF, `height_grid_V19.txt`; DECISIONS D-081. Layout and outline untouched; no requirement marked passing.
Evidence: set A kept (push 0.287 mm; B 0.498, C 0.501); checker `out/V19_D89.75_check_r39.txt` 43 / 48 identical; seeds `out/V19_seeded_faults_r39.txt` 55 / 55.
Critic: none this round (owed: pcb-critic on D-081 and the handoff, artifacts only).
Next: see HANDOFF_V18 "Next session does first (after 39)".

## 5 Dec 2026: schematic-capture handoff, Step 0 done (AUD-002, AUD-007, RDB-001, RDB-002)
Target: SCHEMATIC_GUIDE Step 0 for real, sheet plan check, the generator and the style checker, tested on throwaway copies (deleted).
- Library V8 (`scripts/library_v8.py` -> `state/LIBRARY_V8.md` / `.json`): 435 / 435 refs, 0 MISSING, PIN MAP check (intent pin -> symbol pin -> pad) 435 / 435. Eight library findings fixed (`state/footprints.md` "V8 audits"): R101 2 mohm and R317 / R337 / R423 / R453 WSLP were on the generic 2512 land (CRITICAL, now the drawn Vishay lands); D206 had no row; TLV7022 outputs typed push-pull (ERC output-output on the wire-OR); BQ25756 split in 3 units with REGN power_out; P / N polarised-cap symbol; BAS21 without its n.c. pin; JST GH without MP pin. TCA9517A / INA237 / PAC1954 pad by pad PASS. Library files load in kicad-cli.
- Sheet plan (`scripts/sheet_assign.py` -> `state/schematic/sheet_assignment.yaml`, `sheets.yaml`): 17 sub-sheets + root block diagram (was 15): charger 7 sheets (B1 is 190 parts), max 40 symbols, twins checked, PWR_FLAG source per rail.
- Tools: `sch_sheets.py` (sub-sheets, A3, title blocks), `sch_gen.py` (ops), `sch_post.py` (unit rename, long values), `sch_style_check.py`, `kicad_lib.py`; `netlist_diff.py --refs` and empty-value rule. Throwaway: sheet 03 ERC 0 (Copper and kicad-cli), netlist diff IDENTICAL for its 16 refs; U101 split over 04 / 05 joins as one part. Evidence `out/sch_test_20261205/`.
- Not done: the real placement tables (03 is a draft), drawing any sheet on the real project, sheets 01 / 02 graphics.
- **Next session does first:** `checkpoint` + `scripts/sch_sheets.py kicad/dome-a-core` on the real project, then sheet 03 per SCHEMATIC_GUIDE 2 with its table reworked to the zones of 3.1.

## 6 Dec 2026: wing pack = BatterySpace product 266 (D-082); enclosure audit logged (PRT-020, AUD-001)
Target: the enclosure session's board audit (logged in AUDITS as E-1 to E-9) and its finding E-1: the dock pack ratings. The owner (relayed) says the wings take the 84 Wh product-266 brick.
Grounded: vendor page read 6 Dec -> `state/datasheets/batteryspace_266.md` (16 A PCM, 6.6 A max charge, 9.2 V cut-off, charge 0 to 45 C, no NTC). The board's old "PR-CU-R567" figures (7 A, 3.3 A, 8 V) belonged to a different BatterySpace part.
Changed: F401 / F431 notes in `state/intent/B04_ports.yaml` (role text only; netlist rebuilt, diff is the two notes); note parsers in protection_coordination.py / thermal.py / trace_widths.py; WING_CHG_MAX read from the datasheet file; DECISIONS D-082; RISKS 6 Dec.
Evidence (`out/d082/`): intent_check PASS (435 / 199 / 1093, stored = fresh build); seeds 285 / 285; intent_rules 33 / 33 on the unsigned exception list (unchanged); protection_coordination 58 rows: PASS 30, FAIL 17, UNVERIFIED 11; new FAIL C2-n (16 A PCM vs J401 10 A derated: the fuse is the only limiter, holds 10.3 to 10.7 A); C11-Pi 7.34 A vs 6.6 A (firmware rule); thermal: dock ideal-diode FET 116 C worst at 16 A (ok). trace_widths still stops on U501 INA228 (E-7).
Critic: pcb-critic on D-082 + protection_coordination C2 / C11 + the datasheet file (artifacts only), started this session; report goes to state/CRITIC/.
Next session does first: read the D-082 critic report. Then put two owner questions to Adi: dock fuse 7.5 A or accept the 10 to 10.7 A band, and wing NTC or firmware temperature gate. Then the E-7 re-runs (trace_widths INA237, idle_budget) and charge_sense / low_voltage on the 266 figures.
- 6 Dec (later): critic `state/CRITIC/2026-12-06_D082_dock_pack.md`: NOT FIT on the dock path. C1 confirmed from the PCM spec sheet (90 to 110 A trip). Owner's fuse answer re-opened. **Next session does first:** the owner's answers on (a) an in-wing fuse at the pack, (b) the dock fuse with the true band, (c) the wing NTC. Get the dock pin map settled with the enclosure (D8 says 3+ / 3-). Then H3 / H4 (ichg_hw_ceiling on 6.6 A; thermal verdict logic) and M3 (check F431's note too).
- 6 Dec (later): owner (relayed): wing NTC yes; in-wing fuse yes; dock fuses back to 10 A. Sourced from datasheets: Maxnetic 7.2 A per pin, +80 C (`state/datasheets/maxnetic_878_879.md`); in-wing fuse Littelfuse 0251010.MXL (`state/datasheets/littelfuse_251_253.md`). **Next session does first:** the critic's open items H3 (ichg_hw_ceiling on 6.6 A, 7.34 vs 7.64 A), H4 (thermal verdict logic, 16 A row premise), M3 (check F431's note too, plus a seed), re-type the dock copper / J401 checks to the 12.6 A no-open point; then the E-7 re-runs (trace_widths INA237, idle_budget, charge_sense, low_voltage on the 266 figures).

## 6 Dec 2026 (later): dock-path critic items closed in the calcs; stale calcs re-run (PRT-020, PWR-010, AUD-001)
Owner asked: "do everything up to the schematic".
- H3: d062_calcs on product 266 (hung Pi 7.64 A = 116 % of 6.6 A; was 232 % on the old record). protection_coordination, thermal and trace_widths all take the pin ceilings at their max from ichg_hw_ceiling.md (2.30 / 7.64 A). The stale R114-only figure (3.32 A) is gone.
- H4: thermal verdict now takes the RthJA cross-check; the dock row is at the fuse 135 % point, 13.13 A: 106 C board-cooled / 143 C cross-check, under the 155 C limit.
- M3: F401 / F431 notes must agree (script check). New `scripts/calc_seed_d082.py`: 5 / 5 seeds caught.
- Dock note: "16 A continuous rating; PCM over-current trip 90 to 110 A".
- H1: dock leads typed at min(load sum, fuse 135 % point) = 12.59 A. P1_PORT / P2_PORT i 11.1 -> 12.6 A (netlist value field, D-082, agent's pick). New row C2-band: J401 12.59 vs 12.5 A full rating, FAIL in the limiter-fault band (owner).
- E-7: trace_widths runs again (INA237 figures p.5; rows for CHG_LINK, CHG_OVP_MID, A1 / A2_DC_MID, CHG_VACP; the bank row takes the docks at their fuse hold). charge_sense on product 266, dock threshold held at 2.85 A (90 % of 6.6 A would be 5.9 A: owner question). low_voltage: 8 V is the A packs' figure, docks 8.88 to 9.52 V. New `state/calcs/standing_v7.py` (827 / 1315 uA) replaces the V4 idle_budget (history); energy_v6 reads it (dormant 1.3 Wh/day).
Evidence: `out/d082_fix/` (intent_check PASS, seeds 285 / 285, rules 33 / 33 on the unsigned list, calc seeds 5 / 5, protection_coordination 59 rows: PASS 30 / FAIL 18 / UNVERIFIED 11).
Owner questions: J401 C2-band (accept or 3 circuits per pole); PWR-010 (1315 uA max vs 1 mA); dock charge rate 2.85 A or higher.
Critic: pcb-critic on this round, artifacts only (started).
**Next session does first:** read the critic report for this round. Then start schematic capture: `checkpoint` + `scripts/sch_sheets.py kicad/dome-a-core` on the real project, then sheet 03 (SCHEMATIC_GUIDE 2, table reworked to the 3.1 zones).
- 6 Dec (end): critic round 2 (`state/CRITIC/2026-12-06_dock_calcs_round2.md`): netlist fit for schematic capture. One fix round (bus residual 54.1 A, standing 837 / 1332 uA, derating J401 101 %), then owner rulings D-083 (J401 accepted, watchdog only, Maxnetic accepted, PWR-010 on typical). Remaining owner items: in-wing fuse band, dock charge rate, A-pack 7 A record. Model item: thermal shared copper (M5).
**Next session does first:** schematic capture: `checkpoint` + `scripts/sch_sheets.py kicad/dome-a-core` on the real project, then sheet 03 (SCHEMATIC_GUIDE 2, table reworked to the 3.1 zones), with the dome-kicad skill.

## Iteration: schematic sheet 03_pv_input, round 1 (8 Dec 2026)
Target: sheet 03_pv_input (block B2, 16 parts), RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed: `state/schematic/03_pv_input.yaml` rewritten from scratch to the SCHEMATIC_GUIDE 3.1 zones (J201 / F201 / D201 / D204 left; PV_NEG line into Q201 drain, D205 drain-source clamp, gate network R202 / D202 / R201 / D203 + R203 centre; D206 / D207 clamps; TP201 / TP203 right; 14 numbered notes + 6 inline captions). `kicad/dome-a-core/03_pv_input.kicad_sch` drawn in one sch_apply (layout keep, explicit at / rot, 104 ops incl. 59 note lines). Script fixes (real bugs, found on this sheet): `sch_gen.py` gave a fully wired local net no name (netlist_diff RENAMED x4) -> one label per wired net (`net_labels`), and stacked multi-pad pins got stacked symbols -> `join_pads`; `sch_post.py` left LCSC / Rating hidden and put the MPN over neighbours -> table-driven field stacks (`fields`); `sch_style_check.py` ignored the symbol rotation for field text (false overlaps), and its 0.6 x size character width plus baseline note boxes missed real overlaps (now 0.9 x size, centred boxes; it then caught the 10 overlaps the render showed, fixed).
Evidence: `out/sch/03_pv_input/erc.json` (kicad-cli: 1 violation, power_pin_not_driven GND; Copper verify agrees: 1 error, same item; cause: GND flag due on sheet 11, not drawn yet, RISKS 8 Dec), `out/sch/03_pv_input/netlist_diff.txt` (IDENTICAL, 16 refs; pad order of Q201 / D202 / D206 / D207 owned by the footprint audit), `out/sch/03_pv_input/style.txt` (PASS, 0 findings), `out/sch/03_pv_input/pins.txt` (Q201, D203, D207 match their datasheet pin tables), `out/schematic/03_pv_input.pdf` (page 3 only, checked: title, sheet 3, Id 3/18). Render read at full size, left and right halves.
Critic: none in this round (power sheet: pcb-critic and 18.4 cold read owed before the sheet is closed).
Requirements: none marked passing in this round (RDB-001..004 evidence added only).
Next: independent cold read (18.4) and pcb-critic on `out/schematic/03_pv_input.pdf`, artifacts only; then fix round 2 from their findings.

## Iteration: schematic sheet 03_pv_input, round 2 (8 Dec 2026)
Target: sheet 03_pv_input round 2, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_03_pv_input_r1.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed:
- Drawing (`state/schematic/03_pv_input.yaml`, `kicad/dome-a-core/03_pv_input.kicad_sch`, rebuilt from the empty sheet by `out/sch/03_pv_input/apply.sh`): H1 notes 4 / 10 rewritten (gate = 0.91 x PV below the clamp, Q201 past VGS(th) max at about 2.5 V, enhanced from about 5 V, D202 clamps above about 13 V; pv_negative_surge.md 5.5, D-064). H2 R201 Rating 200 V (crcw1206-hp.md 3, p.1), visible "100k 1% 1206", fields beside the body. M2 note 6: margin 0.35 V at 25 C, 0.11 to 0.26 V at 100 C (calc 5.2, hot threshold an estimate). M3 note 8: D206 52 A night ceiling, D207 -0.8 / -1.2 / -1.7 V at 20 / 50 / 100 A, D-075 pin clamps, exception 19; H3 ceiling 93 A / 82 A stated. M4 Q201 on a discrete N-MOSFET glyph with body diode (D top, S down to a downward GND, G right; D / G / S lettered), TP203 rails by short wires so its GND points down. M6 SLVAE57B citation dropped (not on file); note 3 cites only the calcs on file. L1 note at the PV_Q_D label and in note 13. L2 / L3 short visible 'Spec' value on J201, F201, D201-D207, R201, Q201, TP201-TP203 (Value still = intent, hidden when a sentence); D203 A / K lettered. L4 note 5: reversed-string leakage path and the uncomputed VAC level (bench item). L5 "about 11 to 12.7 V" with VZ at 0.4 to 0.75 mA NOT ON FILE. L6 title block dated 2026-12-08 (this sheet only). Cold-read unclear items: note 7 now says 87.1 V is ONE part at its full pulse and the 98 A is line to line only; note 9 says which J201 rating governs (8 A used of the HCS 10 A).
- Script bugs fixed: `scripts/sch_gen.py` read a requirement bound as the Rating ("working voltage >= 100 V" -> '100 V' on a 200 V part; also R107 on B01 (same text) and the "(requirement: >= ...)" link values): bounds and requirement parentheses are now dropped before ratings are read. `scripts/sch_style_check.py` counted a symbol's stacked pins as separate connections (false FOURWAY on the discrete FET glyph): pins now de-duplicated per symbol; a seeded real 4-way still FAILs (`out/sch/03_pv_input/style_seed_fourway.txt`).
- New out/ helpers: `out/sch/03_pv_input/patch_ops.py` (display-only patch of the generated ops: glyph swap with pin-number and pin-name check against LIBRARY_V8, Spec / Rating fields, TP203 rail wires), `out/sch/03_pv_input/fields_pads_check.py` (interim H4 check: footprint, LCSC, MPN, pad-by-pad nets).
Evidence: `out/sch/03_pv_input/erc.json` (kicad-cli 1 violation: power_pin_not_driven GND #PWR201; Copper verify the same 1 error; cause: GND flag due on sheet 11, critic M1, owner/plan item); `out/sch/03_pv_input/netlist_diff.txt` (IDENTICAL, 16 parts, 35 pins; pad order of Q201 / D202 / D206 / D207 not checked by the script); `out/sch/03_pv_input/fields_pads_check.txt` (PASS) + `fields_pads_seeds.txt` (critic seeds a to d all FAIL as they must); `out/sch/03_pv_input/style.txt` (PASS, 0 findings); `out/sch/03_pv_input/pins.txt` (Q201 / D203 / D207 match their datasheet pin tables); `out/schematic/03_pv_input.pdf` (page 3 only via `--pages 3`; checked: A3, 1 page, "Sheet 3: 03_pv_input", date 2026-12-08). Render read at 2400 px, full sheet and crops.
Not fixed here (design scope, logged in RISKS "Schematic capture findings (2026-12-08)"): H3 Q201 / D207 at 87 % (owner ruling), H4 netlist_diff.py LCSC / MPN / pad order (tool owner), M1 GND interim ERC error, M5 TP203 dnp in the intent, L1 PV_Q_D rename + intent note, L5 VZ figure; plus calcs/pv_input.md line 49 (stale 13 V sentence) and the LIBRARY_V8 record for Q201's glyph.
Critic: round 1 report above. Round 2 needs a fresh critic and a fresh cold reader on `out/schematic/03_pv_input.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only).
Next: independent pcb-critic round 2 and a new 18.4 cold read on `out/schematic/03_pv_input.pdf`; owner rulings on H3 / M1 / M5 / L1; tool owner folds fields_pads_check into netlist_diff.py (H4) before the next sheet is gated on it.

## Iteration: schematic sheet 03_pv_input, round 3 (8 Dec 2026)
Target: sheet 03_pv_input round 3, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_03_pv_input_r2.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed:
- Drawing (`state/schematic/03_pv_input.yaml`, `kicad/dome-a-core/03_pv_input.kicad_sch`, rebuilt from the empty sheet by `out/sch/03_pv_input/apply.sh`; checkpoint 20261208-032828-pre-03_pv_input-r3 first):
  - M5: F201 stack directly above the fuse (anchor 53.34, 83.82; 3.6 mm above the body), D205 stack right beside its body (142.24, 104.14), Q201 stack moved to 2.9 mm from the glyph.
  - L9: D206 / D207 moved from the output column to the left zone, under the PV_NEG line beside D201 / D204 (83.82 / 109.22, 115.57); TP202 / D205 shifted 2.54 mm left to make room. PWR_FLAG of PV_POS now hangs on the F201.2 node by a stub wire (patch.flag replaces Copper's free-standing flag + PV_POS symbol).
  - L10: Rating of D201 / D204 / D205 / D206 = "VRWM 54 V, VC 87.1 V at 57.5 A" (5.0smdj54ca.md 5 p.3; 5.0smdj54a.md p.2).
  - L1: one figure everywhere: "7.32 A charger input limit, 7.4 A design" (notes 2, 9, 12; TP203 Rating "7.4 A design, 87.1 V").
  - L2: note 4 adds Q201 at 7.32 A: 0.38 W at 25 C, 0.62 W at Tj 125 C.
  - L3: note 7 gives the worst-spread basis (60.0 V part at its 57.5 A rating at 80.8 V, 66.3 V part 40.1 A; calcs/pv_surge_board.md 2).
  - L4: note 1 points to the input capacitance (84 to 125 uF): bulk C101 to C107 / C160 on sheet 04, ceramics on sheet 05.
  - L5: note 9: switch the 2-pole PV isolator OFF first (D-066, state/PV_ISOLATOR.md).
  - M1 / M6 wording (design items, text only): note 8 no longer claims Q201 stays off through a night surge (turn-on in about 4 to 10 us, NOT ANALYSED); note 9 states the shorted-D206 / D207 body-diode heating (4.5 to 5.4 W, Q201 fails; owner acceptance open). L11 workaround: note 12 names TP110 (sheet 05) as the probe ground.
  - Notes 8 and 9 moved to the right notes column so the left block ends at y about 235 (was at the frame).
- Script: `scripts/sch_style_check.py` new rule FIELDDIST (critic r2 M5): field stack within 5.08 mm of its own body; Reference within 15.24 mm of its body and not nearer to another part's body. Seeded on the round-2 sheet (git c670c5e): catches F201 (3 findings), D205 (2) and Q201 (1) (`out/sch/03_pv_input/style_seed_fielddist.txt`). Not a bug fix: a new check the critic asked for.
- out/ helpers: `patch_ops.py` (patch.flag), `notes_ops.py` (flag move dropped), `extra_ops.json` regenerated.
Evidence: `out/sch/03_pv_input/erc.json` (kicad-cli 1 violation: power_pin_not_driven GND #PWR201; Copper verify the same 1 error, no change; cause: GND flag due on sheet 11, RISKS M3); `out/sch/03_pv_input/netlist_diff.txt` (IDENTICAL, 16 parts, 35 pins; pad order of Q201 / D202 / D206 / D207 not checked by the script); `out/sch/03_pv_input/fields_pads_check.txt` (PASS, footprint / LCSC / MPN / pad-by-pad, 16 refs); `out/sch/03_pv_input/style.txt` (PASS, 0 findings incl. FIELDDIST); `out/sch/03_pv_input/pins.txt` (Q201, D207, D203, D206 match their datasheet notes); `out/schematic/03_pv_input.pdf` (`--pages 3`, 1 page A3, "Sheet 3: 03_pv_input", 2026-12-08, new note text found by pdftotext). Render read at 2400 px, full sheet plus crops of the left and centre zones.
Not fixed here (design scope or outside the author's edit scope; logged in RISKS "Schematic capture findings (2026-12-08), round 3"): H1 Q201 / D207 at 87 % (owner ruling), M1 SOA of the night turn-on (calc), M2 netlist_diff.py LCSC / MPN / pad order (tool owner), M3 interim GND ERC error (plan), M4 TP BOM / DNP (D-entry), M6 shorted-clamp body-diode heat (owner; calc 3c), L8 stale intent / calc text (D-entry), L11 GND pad (D-entry; note workaround done), L6 / L7 library glyph and BAS21 Sim.Pins (library owner).
Critic: round 2 report above. Round 3 needs a fresh critic and a fresh cold reader on `out/schematic/03_pv_input.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 1 (H1, owner).
Next: owner ruling on H1 (and M3 / M4 / M6) in DECISIONS.md; independent pcb-critic round 3 and a new 18.4 cold read on `out/schematic/03_pv_input.pdf`; tool owner folds fields_pads_check into netlist_diff.py (M2) before sheet 04.

## Iteration: schematic sheet 03_pv_input, round 4 (8 Dec 2026)
Target: sheet 03_pv_input round 4, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_03_pv_input_r3.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed:
- Drawing (`state/schematic/03_pv_input.yaml`, `kicad/dome-a-core/03_pv_input.kicad_sch`, rebuilt from the empty sheet by `out/sch/03_pv_input/apply.sh`; checkpoint 20261208-034532-pre-03_pv_input-r4 first):
  - L7: PV_POS is now a drawn rail: F201.2 -> riser at x 76.2 -> top band y 58.42 (GUIDE 3.1) -> right column, with drops to D201.1, D204.1, R201.1, R203.2, TP201.1, TP203.1 and a rail-end PV_POS arrow at x 383.54 with the text "PV_POS rail goes on to sheet 04: R101 RAC_SNS, then charger VAC / ACP". PWR_FLAG sits on the rail (still the F201.2 node). D206 / D207 below the PV_NEG line keep PV_POS arrows. Rail segments meet only at end points (longest 114 mm, LONGWIRE 0).
  - L1: Q201 pin groups lettered at the glyph: "D 5-8", "G 4", "S 1-3"; Q201 field stack moved up one row to make room.
  - L8: D207 pad 1 (A) now runs to its own GND symbol; the pin-1-to-pin-2 jumper that closed a box round the "1" is gone. D206: kept on Device:D_Zener, evidence: KiCad has no separate unidirectional TVS glyph; its unidirectional TVS parts (Diode:1.5KExxA, the SMAJxxA family) use the same one-bend bar as D_Zener (and carry pins A1 / A2, which would break the K / A pin-name check). Note 7 now says so and the Spec field reads "TVS 54 V, unidir.". The critic's wording on D206 is answered with this evidence and not followed literally.
  - L2: note 4 loss on the guaranteed VGS 4.5 V figure: 8.5 mohm at 25 C, about 14 mohm at Tj 125 C (x 1.65, bsc070n10ls5.md 5, Diagram 9 p.8): 0.31 / 0.50 W at 6 A, 0.46 / 0.75 W at 7.32 A, about 38 C rise at 50 C/W.
  - L3: note 9 body-diode fault heat up to 1.1 V x 6 A = 6.6 W (VSD max, bsc070n10ls5.md 5, p.5).
  - Note 3 cites the glyph pin-map evidence; note 13 says the rail is drawn and that ERC flags GND here until sheet 11 exists (cold-read unclear item on where GND originates).
- L5 (real generator bug): `scripts/gen_lib_v8.py` now writes BAS21_AK Sim.Pins "1=A 3=K" (Device:D's "1=K 2=A" named a pin 2 that does not exist) and asserts it; regenerated `libs/dome-a-local.kicad_sym` differs from the old one in that single line.
- L4: `out/sch/03_pv_input/q201_glyph_pinmap.py` -> `q201_glyph_pinmap.txt`: the drawn glyph's 8 pins vs LIBRARY_V8 pinmap vs the footprint's pads: PASS. LIBRARY_V8 record unchanged (library owner).
- out/ helper `patch_ops.py`: new display-only blocks `patch.rail` (pins leave the generated power op, wires + rail-end symbol added) and `patch.rewire` (drop a generated chain wire, add runs + symbols); `patch.flag` points optional.
Evidence: `out/sch/03_pv_input/erc.json` (kicad-cli 1 violation: power_pin_not_driven GND #PWR201; Copper verify the same 1 error, no change; cause: GND flag due on sheet 11, RISKS M3); `out/sch/03_pv_input/netlist_diff.txt` (IDENTICAL, 16 parts, 35 pins; pad order of 4 parts not checked by the script); `out/sch/03_pv_input/fields_pads_check.txt` (PASS); `out/sch/03_pv_input/style.txt` (PASS, 0 findings over all 10 rules); `out/sch/03_pv_input/pins.txt` (Q201, D207, D203, D206, D202 match their datasheet notes); `out/sch/03_pv_input/q201_glyph_pinmap.txt` (PASS); `out/schematic/03_pv_input.pdf` (`--pages 3`, 1 page A3, "Sheet 3: 03_pv_input", new note text found by pdftotext). Render read at 2400 px, full sheet plus crops of the left, centre (Q201) and right zones.
Not fixed here (design scope; logged in RISKS "Schematic capture findings (2026-12-08), round 4 of sheet 03_pv_input"): H1 Q201 / D207 at 87 % (owner ruling), M1 SOA of the night turn-on (calc), M2 netlist_diff.py fields / pad order (tool owner), M3 interim GND ERC error (plan), M4 TP BOM / DNP (D-entry), M5 shorted-clamp body-diode heat 6.6 W (owner), L6 stale intent / calc text (D-entry); L4 LIBRARY_V8 record (library owner, evidence on file).
Critic: round 3 report above. Round 4 needs a fresh critic and a fresh cold reader on `out/schematic/03_pv_input.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 1 (H1, owner).
Next: owner ruling on H1 (and M3 / M4 / M5) in DECISIONS.md; independent pcb-critic round 4 and a new 18.4 cold read on `out/schematic/03_pv_input.pdf`; tool owner folds fields_pads_check into netlist_diff.py (M2) before sheet 04 is gated.

## Iteration: schematic sheet 04_charger_input, round 1 (8 Dec 2026)
Target: sheet 04_charger_input (block B1 input side, U101 unit A, 27 parts), RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed:
- `state/schematic/04_charger_input.yaml` written from scratch to the SCHEMATIC_GUIDE 3.1 zones and TI Figure 7-1 (bq25756.pdf p.59): PV_POS rail along the top band (panel-side bulk C101 / C102 / C103 / C160, DNP damping R139 + C136) -> R101 Kelvin shunt -> CHG_VIN rail (C104 to C107, TP101) -> global label to sheet 05; R103 / R104 taps at the shunt with C115 across, C116 / D111 on ACP, C117 / D112 on ACN; VAC block PV_POS -> R182 -> D110 / C113 / C114 -> pins 32 / 33; ACUV / ACOV divider R107 / R108 / R109 right of U101. U101 unit A drawn mirrored (mirror x) so its left pins read ACN, ACP, VAC from the top as in Figure 7-1: the Kelvin pair and the VAC line reach the pins with no crossing. 13 numbered notes + 8 captions.
- `kicad/dome-a-core/04_charger_input.kicad_sch` drawn in one sch_apply (layout keep, explicit at / rot; checkpoint 20261208-040454-pre-04_charger_input first), rebuilt from the empty sheet by `out/sch/04_charger_input/apply.sh` (sch_gen -> patch_ops -> notes_ops -> sch_apply -> sch_post). Title block of this sheet dated 2026-12-08 and shortened (RISKS 8 Dec sheet 04 item 7).
- New out/ helpers: `out/sch/04_charger_input/patch_ops.py` (display-only: Spec fields; nets drawn by explicit wire runs with pin-resolved points, checked: every drawn-net pin ends a wire, no wire end on another net's pin, orthogonal + on grid, each label on its own net's wire), `notes_ops.py`, `fields_pads_check.py` (sheet-04 copy of the 03 interim check, U101 unit A pads only).
- Script bug fixed: `scripts/sch_style_check.py` merged the body boxes of ALL units of a multi-unit symbol, so U101 unit A got unit C's height and a caption above it was a false OVERLAP; it now uses only the placed unit (+ common unit 0). Seed: the caption moved onto the unit A body is still caught (`out/sch/04_charger_input/style_seed_unitbody.txt`); sheet 03 still PASS.
Evidence: `out/sch/04_charger_input/erc.json` (kicad-cli 3: missing_power_pin U101 unit B and missing_unit U101 B / C, both EXPECTED until sheets 05 / 06; power_pin_not_driven GND #PWR101, the GND flag due on sheet 11 (same item as sheet 03, which no longer reports it separately). Copper verify agrees: 2 errors, 1 warning, same items); `out/sch/04_charger_input/netlist_diff.txt` (27 refs: only differences the 31 U101 pins of units B / C not yet drawn; every pin of the 27 parts on its intent net, values and fitted state match); sheet 03 diff re-run: IDENTICAL; `out/sch/04_charger_input/fields_pads_check.txt` (PASS: footprint, LCSC, MPN, pad-by-pad); `out/sch/04_charger_input/style.txt` (PASS, 0 findings); `out/sch/04_charger_input/pins.txt` (U101 29 / 30 / 32 / 33 / 34 / 35 and D110 to D112 match their datasheet notes); `out/schematic/04_charger_input.pdf` (`--pages 4`, 1 page A3, 'Sheet 4: 04_charger_input', new title and notes found by pdftotext). Render read at 2400 px plus crops of the left, centre and right zones.
Not fixed here (design or owner scope; RISKS "Schematic capture findings (2026-12-08), sheet 04_charger_input round 1"): R107 working voltage not on file; C113 DC-bias vs CVAC 1 uF; D110 to D112 at 87 % (not in exception 19's text); CHG_VACP note 0.5 % claim; stale 7.32 A figure on sheet 03 / intent; R101-open fault on C115; sheets.yaml title length; library glyph items; netlist_diff.py fields (M2).
Critic: none in this round (power sheet: pcb-critic and 18.4 cold read owed on `out/schematic/04_charger_input.pdf`, artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only).
Next: independent pcb-critic round 1 and a fresh 18.4 cold read on `out/schematic/04_charger_input.pdf` (artifacts only); fix round 2 from their findings; owner rulings on RISKS sheet 04 items 1 to 3.

## Iteration: schematic sheet 04_charger_input, round 2 (8 Dec 2026)
Target: sheet 04_charger_input round 2, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_04_charger_input_r1.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed:
- Drawing (`state/schematic/04_charger_input.yaml`, `kicad/dome-a-core/04_charger_input.kicad_sch`, rebuilt from the empty sheet by `out/sch/04_charger_input/apply.sh`; checkpoint 20261208-043253-pre-04_charger_input-r2 first):
  - M1: R103's field stack right-justified directly left of its body (mirrors R104); FIELDDIST 0.
  - M5: pin 32 takes the R182 / C113 / C114 feed by its own wire; pin 33 has its own stub labelled CHG_VACP and R107 starts from a CHG_VACP label (one net, joined at the pads; sch_read nets: C113.1, C114.1, D110.1, R107.1, R182.2, U101.32, U101.33). Caption beside the VAC block: 'Pin 33: divider top only. R107 is routed from the pin 33 pad (TI p.5)'. No net-tie part added (that would change the netlist).
  - M2: note 2 + caption + note 13: TI PGND = net GND; U101 PGND 17 / 22 / EP 37 are in unit B on sheet 05 (gen_lib_v8.py UNITS; the critic's '05 / 06' corrected to 05).
  - M3: one statement of currents: input limit 6.71 / 6.99 / 7.27 A (ILIM), charge ceiling 7.64 A (ichg_hw_ceiling.md); R101 0.106 W / 14.5 mV at 7.27 A; ripple 3.82 A rms at 7.64 A.
  - M4: note 10 gives the no-Pi start conditions with sheets: CE low by R122 through JP102 (06), A1 NTC TS divider (08), 2.12 / 2.21 / 2.30 A by R181 + R114 (07, D-068), 13.5 V hold with Q105 off (06), EN_CHG = 1 POR (p.44).
  - H2: note 9 rewritten per D-077 / long_cable_stability.md / dawn_start.md 5 case 9: the panel resistance damps the 1.4 kHz mode, C136 does nothing there (106.5 ohm peak), R139 = sqrt(L / C) of the measured ring, parts stay DNP.
  - L1: note 7: the 10 ohm bounds the node current at about 0.11 A, mostly in the Schottky; pin share NOT IN THE DATASHEET. M10 wording: 0.5 A per mV of ACP - ACN, 'under 1 mV' is an estimate, hot-soak bench item. M9: note says OPEN, owner ruling.
  - L2: note 8 cites floorplan zone CHGI (state/floorplan.md). H1: note 8 says per-polymer surge current vs 23.5 A NOT ANALYSED. M6: note 5 quotes the on-file Yageo RT Table 3 (50 V precision / 200 V standard) and says OPEN. M7: note 12 says no sense-line test pads yet, OPEN.
  - Notes columns start at y 149.86 so the right column ends above the title block.
- L3 (real generator bug): `scripts/gen_lib_v8.py`: C_Polarized_PN pin names hidden (they printed P / N inside all 8 polymers; the code comment always said hidden); BQ25756_3U unit name moved into a new 1.27 mm band on the body's top side (it sat 0.1 mm from the first row's pin names), pins unchanged. Regenerated `kicad/dome-a-core/libs/dome-a-local.kicad_sym`: diff = 3 rectangles, 3 text positions, 1 hide line; kicad-cli sym export svg loads all symbols.
- `scripts/sch_style_check.py` new rule SYMTEXT (critic L3: library text within 0.25 mm of a visible pin name; visible pin names on a 2-pin symbol). Seeded on the round-1 sheet: 10 findings (8 polymers + 2 on U101) in `out/sch/04_charger_input/style_seed_symtext.txt`; sheet 03 still PASS.
- `scripts/sch_post.py`: optional table key `justify: right` for a field stack (feature, not a bug fix; default unchanged, sheet 03 unaffected).
Evidence: `out/sch/04_charger_input/erc.json` (kicad-cli 3: missing_power_pin U101 unit B + missing_unit U101 B / C, EXPECTED until 05 / 06; power_pin_not_driven GND #PWR101, the GND PWR_FLAG due on sheet 11 (plan item, not a U101 item, not waived). Copper verify agrees: 2 errors, 1 warning, same items); `out/sch/04_charger_input/netlist_diff.txt` (27 refs, 57 pins on their intent nets; the only 31 differences are MISSING U101 unit B / C pins; values and fitted state match); sheet 03 diff re-run IDENTICAL; `out/sch/04_charger_input/fields_pads_check.txt` (PASS); `out/sch/04_charger_input/style.txt` (PASS, 0 findings over 11 rules incl. SYMTEXT); `out/sch/04_charger_input/pins.txt` (U101 29 / 30 / 32 / 33 / 34 / 35 match bq25756.md Table 4-1 p.5); `out/schematic/04_charger_input.pdf` (`--pages 4`, 1 page A3, 'Sheet 4: 04_charger_input', new notes found by pdftotext). Render read at 2400 px plus crops of the U101 / divider and the panel-side zones.
Not fixed here (design scope; RISKS "Schematic capture findings (2026-12-08), sheet 04_charger_input round 2"): H1 polymer rush current (calc + owner), M6 R107 rating mode, M7 sense test pads, M8 C113 DC bias, M9 D110-D112 at 87 %, M10 leakage offset bench, L4 R139 part / FIELDS rule, L5 stale CHG_VIN intent note.
Critic: round 1 report above. Round 2 needs a fresh critic and a fresh 18.4 cold reader on `out/schematic/04_charger_input.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 1 (H1, design / owner).
Next: independent pcb-critic round 2 and a new cold read on `out/schematic/04_charger_input.pdf`; owner rulings on H1, M6 to M9 in DECISIONS.md.

## Iteration: schematic sheet 04_charger_input, round 3 (8 Dec 2026)
Target: sheet 04_charger_input round 3, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_04_charger_input_r2.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed:
- Drawing (`state/schematic/04_charger_input.yaml`, `kicad/dome-a-core/04_charger_input.kicad_sch`, rebuilt from the empty sheet by `out/sch/04_charger_input/apply.sh`; checkpoint 20261208-045216-pre-04_charger_input-r3 first). Placement, wires, labels and fields unchanged; notes and captions only:
  - M5 / cold-read q2, q5: note 1 states the string as ASSUMED (SPEC line 19, R-002): 2 x 100 W '12 V' in series, Vmp about 36 V = the operating point, Voc about 44 V at 25 C, design cold Voc 51.64 V at -10 C (calcs/pv_cold_voc.md, -0.35 %/C ASSUMED), '52 V is the worst-case open-circuit voltage, not the working voltage'. Note 5: 'WHY ACUV IS SO LOW (D-064)': one shaded, bypassed panel through 80 m gives about 10.1 V at the box (calcs/pv_input.md 8), above the 9.07 V floor; 'WHY THIS ACOV WINDOW': PLAN exception 23; the 0.70 V margin rests on assumed panel data; cold-dawn ACOV trip holds the charger off until the string falls under the release band (D-064 item 5, also answers L9 on the sheet).
  - M6: note 8 now 'INPUT BULK AND CAPACITOR DERATING': C113 / C114 / C116 / C117 / DNP C136 at 52 % of 100 V (48 % at Salonga) against the 50 % ceramic rule: PLAN exception 18 (R6, 'PV-side ceramics at 52 %') and 19; polymers 87 % in a surge: exceptions 18 and 19; C115 16 V sees only ACP - ACN.
  - L4: note 3 'KILIM at 7.15 k is extrapolated beyond the datasheet's 5 / 2.5 / 1.67 k test points (D-077 item 3): bench item'; note 10 the same for KICHG at 22.61 k (10 / 5 / 3.33 k).
  - L6: note 1 'a 4-switch buck-boost charge controller (Q101 to Q104, sheet 05); here it runs as a buck ... boosts only when one panel is shaded (D-064)'; OUT caption 'input half-bridge Q101 / Q102 of the 4-switch buck-boost'; U101 caption 'buck-boost charger'.
  - Cold-read q5 / unclear item 1: note 3 gives why 2 mohm (TI specifies KILIM / IAC_DPM / IAC ADC at 2 mohm, p.9; 'a 2mohm sense resistor is preferred' for power-path use, p.62); note 10 names the packs (4S LiFePO4, 12.8 V nominal, SPEC).
  - L5: every numbered note and the 4-line VAC caption is now ONE multi-line text object (21 text ops, was about 80); `pdftotext` (non-layout) returns each note whole and in order. Notes columns start at y 152.4 (the first apply put note 7's first line against R109's GND text at y 147.4; moved 2.54 mm down). The notes still span y 150 to 246 (two columns): the guide's y 220-265 box cannot hold 13 cited notes at 1.27 mm; moving notes 10-13 to another sheet was not done (they are this sheet's power-up / NC / TP / rail notes that 3.6 asks for on the sheet).
- `out/sch/04_charger_input/notes_ops.py`: one object per note; anchor = last baseline (KiCad `justify left bottom`), rounded up to the 1.27 mm grid (Copper snaps text anchors to it).
- Real checker bug fixed, `scripts/sch_style_check.py`: a multi-line note was not split (the file stores '\n' as two characters, which `kicad_lib.sexp` keeps), so every note read as one 1000 mm line (21 false OFFPAGE); the note box is now justify-aware (bottom block = last baseline on the anchor; was centred). Seed: note 7 moved up onto the divider, `out/sch/04_charger_input/style_seed_multiline.txt`: 22 OVERLAP findings incl. note 7 vs R107 body, D110 MPN, C114 LCSC: caught. Sheet 03 still PASS.
Evidence: `out/sch/04_charger_input/erc.json` (kicad-cli 3: missing_power_pin U101 unit B, missing_unit U101 B / C: EXPECTED until 05 / 06; power_pin_not_driven GND #PWR101: GND PWR_FLAG due at J301.1 on sheet 11, plan item, not waived. Copper verify agrees: 2 errors, 1 warning, same items); `out/sch/04_charger_input/netlist_diff.txt` (27 refs, 57 pins on intent nets, values / fitted match; the only 31 differences are MISSING U101 unit B / C pins); sheet 03 diff re-run IDENTICAL; `out/sch/04_charger_input/fields_pads_check.txt` (PASS); `out/sch/04_charger_input/style.txt` (PASS, 0 findings, 11 rules); `out/sch/04_charger_input/pins.txt` (U101 29 / 30 / 32 / 33 / 34 / 35 match bq25756.md Table 4-1 p.5); `out/schematic/04_charger_input.pdf` (`--pages 4`, 1 page A3, 'Sheet 4: 04_charger_input', new note text found by pdftotext). Render read at 2400 px plus crops of the notes and the divider / R109 zone.
Not applied, with reason: L3 (type VAC power_in): it makes CHG_VACP need a PWR_FLAG the plan does not list (sch_gen refuses unplanned flags) and the flag would mask the fault the critic wants caught; library / plan owner (RISKS).
Not fixed here (design scope; RISKS "Schematic capture findings (2026-12-08), sheet 04_charger_input round 3"): H1 polymer surge current, H2 R107 / R109 Yageo RT vs 16.1 (TNPW on file), M1 Kelvin not enforced by the 2-pad shunt footprint, M2 C113 DC bias, M3 D110-D112 at 87 %, M4 sense test pads, L1 TNPW tolerance field, L2 R107 value text, L7 R139 part, L8 stale intent text, L9 ACOV cold latch bench item.
Critic: round 2 report above. Round 3 needs a fresh critic and a fresh 18.4 cold reader on `out/schematic/04_charger_input.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 2 (H1, H2; design / owner).
Next: independent pcb-critic round 3 and a new cold read on `out/schematic/04_charger_input.pdf`; owner rulings on H1, H2, M1 to M4 in DECISIONS.md.

## Iteration: schematic sheet 04_charger_input, round 4 (8 Dec 2026)
Target: sheet 04_charger_input round 4, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_04_charger_input_r3.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed (checkpoint 20261208-050828-pre-04_charger_input-r4 first; sheet rebuilt from the empty sheet by `out/sch/04_charger_input/apply.sh`; placement and wires unchanged):
- M4 / cold-read q4 (wrong): note 5 'SURGE: ACOV is NOT surge protection': 100 us enter deglitch, 12 ms exit (tACOV_DGL, bq25756.md line 184, p.14), it stops the converter and limits no pin voltage; the surge limit is the 85 V absolute maximum of VAC / ACP / ACN (p.6), held by D201 + D204 up to about 98 A (25 C) / 77 A (85 C) (PLAN exception 19), 87.1 V = 102 % at the full pulse (calcs/derating.md row 6), R-013. Note 8: 'the bulk does not clamp a surge: the TVS on sheet 03 does'.
- M5 / cold-read q4: IN note names F201, the PV TVS / clamps and the reverse-polarity FET Q201 in the PV return, 'PV- is not GND' (intent B02 Q201 role).
- L3 (partly): `scripts/gen_lib_v8.py` TYPE_FIX types U101 pins 29 ACN, 30 ACP, 34 ACUV, 35 ACOV as input (type I, bq25756.md rows 29/30/34/35, p.5); library diff = 4 pin type lines; ERC unchanged. VAC 32 / 33 stay passive: power_in needs a PWR_FLAG on CHG_VACP the plan does not list (RISKS round 4, plan owner).
- L6: note 5 gives 9.07 V at the pins, 9.31 V at PV_POS with R182's 0.24 V, margin about 0.8 V. L7: note 6 cites CVAC 1 uF (p.7, no 'after derating' unlike CIN / COUT) and the EVM's single 1 uF 100 V C16; DC-bias stays a RISKS item. L8: release 'about 50.1 to 51.3 V; 50 mV hysteresis typical only, p.8'. L9: note 3 input limit with R101 1 % and TCR 275 ppm/C over a 60 C rise: 6.54 to 7.47 A [calc], R101 at most 0.112 W; note 10 uses the same span and states the no-Pi output (2.30 A x 13.5 V = 31 W, about 0.86 A from 36 V plus losses; cold-read unclear item 5).
- L10: C115, C116, C117, D111, D112 show a Spec2 line 'at U101 pin 30 (ACP)' / 'pin 29 (ACN)' / 'pins 30 / 29' (moving the group would re-route the Kelvin pair; the critic's second option taken).
- L11: `out/BRINGUP.md` new section 'Charger input (sheet 04)': bench supply current-limited and ramped (polymer rush not analysed, H1); input ring check with R139 / C136 DNP (PLAN 'Bench tests owed' long cable line, long_cable_stability.md, dawn_start.md 5 case 9). Notes 8 and 9 cite that section and PLAN.
- L12 not done, accepted with reason: the 13 cited notes cannot fit the y 220-265 box (RISKS round 4).
Evidence: `out/sch/04_charger_input/erc.json` (kicad-cli 3: missing_power_pin U101 unit B, missing_unit U101 B / C: EXPECTED until 05 / 06; power_pin_not_driven GND #PWR101: GND PWR_FLAG due at J301.1 on sheet 11, plan item, not waived. Copper verify agrees: 2 errors, 1 warning, same items); `out/sch/04_charger_input/netlist_diff.txt` (27 refs; the only 31 differences are MISSING U101 unit B / C pins); sheet 03 diff re-run IDENTICAL; `out/sch/04_charger_input/fields_pads_check.txt` (PASS); `out/sch/04_charger_input/style.txt` (PASS, 0 findings, 11 rules; sheet 03 still PASS); `out/sch/04_charger_input/pins.txt` (U101 29 / 30 / 32 / 33 / 34 / 35 match bq25756.md Table 4-1 p.5, types now input for the four analog pins); `out/schematic/04_charger_input.pdf` (`--pages 4`, 1 page A3, 'Sheet 4: 04_charger_input', new note text found by pdftotext). Render read at 2400 px plus a crop of the filter / VAC zone (first apply: C115's Spec2 ran into the ACN wire; shortened and re-rendered).
Not fixed here (design scope; RISKS "Schematic capture findings (2026-12-08), sheet 04_charger_input round 4"): H1 polymer surge current, H2 R107 / R109 Yageo RT vs 16.1, M1 Kelvin not enforced, M2 D110-D112 at 87 %, M3 sense test pads, L1 TNPW tolerance text, L2 R107 value text, L4 R139 part, L5 stale intent text (new: CHG_VACP '0.5 %' claim), L3 remainder (VAC power_in, plan owner).
Critic: round 3 report above. Round 4 needs a fresh critic and a fresh 18.4 cold reader on `out/schematic/04_charger_input.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 2 (H1, H2; design / owner).
Next: independent pcb-critic round 4 and a new cold read on `out/schematic/04_charger_input.pdf`; owner rulings on H1, H2, M1 to M3 in DECISIONS.md.

## Iteration: schematic sheet 05_charger_bridge, round 1 (8 Dec 2026)
Target: sheet 05_charger_bridge round 1 (build): B1 power stage, U101 unit B. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed (checkpoint 20261208-053549-pre-05_charger_bridge first; sheet built from its empty state of aa36c65 by `out/sch/05_charger_bridge/apply.sh`, one sch_apply, layout keep, dry run first):
- `state/schematic/05_charger_bridge.yaml` written from scratch to the 3.1 zones and TI Figure 7-1 (bq25756.pdf p.59): CHG_VIN rail along the top from the sheet-04 global label into Q101 drain; 3 x 3 input ceramic bank on three CHG_VIN rows (C112 100 nF last on the top row, at Q101); buck leg Q101 / Q102 and boost leg Q104 / Q103 drawn with the KiCad generic SO-8 N-MOSFET glyph (pins 1-3 S, 4 G, 5-8 D, as BSC070N10LS5 p.1), gates outside the legs as in the figure, 0 ohm gate resistors and labels; SW1 line - L101 - SW2 line across the middle with TP102 / TP103 on the legs, DNP D103 / D104 across Q102 / Q104 and DNP snubbers between the legs; CHG_OUT rail top right to the sheet-06 global label; U101 unit B under L101 (TI figure 9-1, p.72) with the bootstrap (R129 C118 D101 / R130 C119 D102), the bias (R127 R128 C120 C121 TP105 TP107) and PGND pins 17 / 22 / 37 joined to one GND with TP110. Gate, bootstrap and switch nets meet the IC by name labels (one caption says so). Every net drawn by explicit wires (patch.draw), each GND symbol on a 2.54 mm stub (Copper refuses a power symbol on a pin: PIN_OVERLAP).
- 13 numbered notes + 5 captions (3.6): purpose and buck / buck-boost / boost FET states (Table 6-1 p.21-22, D-066), reference circuit and EVM additions with every difference and its decision, FET / inductor / ceramic / bootstrap / gate-drive / bias numbers with pages and calc files, DNP footprints, power-up with no Pi, no NCs, test points, rails and labels.
- New per-sheet scripts: `out/sch/05_charger_bridge/patch_ops.py` (sheet 04's draw patch + sheet 03's glyph swap with pin number / name check; drawn symbols may reach a pin), `notes_ops.py`, `apply.sh`, `fields_pads_check.py` (unit B), `post_labels.py` (Copper bug: global-label Intersheetrefs plotted on the label text; RISKS round 1 item 1, sheet 04 affected on re-export).
Evidence: `out/sch/05_charger_bridge/erc.json` (kicad-cli 2: power_pin_not_driven GND #PWR101 = the GND PWR_FLAG due at J301.1 on sheet 11, plan item, not waived; missing_unit U101 C, EXPECTED until 06. Unit B's missing_power_pin is gone. Copper verify agrees: 1 error, 1 warning, same items); `out/sch/05_charger_bridge/netlist_diff.txt` (40 refs; the only 18 differences are MISSING U101 unit C pins; values / fitted state match); `netlist_diff_03_pv_input.txt` IDENTICAL, `netlist_diff_04_charger_input.txt` now 18 MISSING unit-C pins only (was 31), `netlist_diff_all.txt` 371 MISSING (undrawn sheets) and no other kind; `fields_pads_check.txt` PASS (footprint, LCSC, MPN, pad-by-pad nets, 40 refs); `style.txt` PASS (0 findings, 11 rules; 03 / 04 still PASS); `pins.txt` (U101 unit B, Q101-Q104, D101-D104, L101 against their datasheet notes: all MATCH); render at 2400 px read in full and in crops; PDF `out/schematic/05_charger_bridge.pdf` (kicad-cli `--pages 5`, one A3 page, title 'Sheet 5: 05_charger_bridge').
Not fixed here (design / owner / tool scope; RISKS "Schematic capture findings (2026-12-08), sheet 05_charger_bridge round 1"): Copper intersheet-ref bug on sheet 04, C118 / C119 value text 25 V vs 50 V part, stale C108 note, L101 81 % Irms at 8 A, switch-node semiconductors at 87 % outside exception 19, snubber values / bring-up section, bootstrap-diode question (concern 16).
Critic: none yet. Round 2 needs an independent pcb-critic and a fresh 18.4 cold reader on `out/schematic/05_charger_bridge.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 0 found by the author (no critic yet).
Next: independent pcb-critic round 1 and a cold read on `out/schematic/05_charger_bridge.pdf`; then round 2 fixes.

## Iteration: schematic sheet 05_charger_bridge, round 2 (8 Dec 2026)
Target: sheet 05_charger_bridge round 2, fixes from critic + cold read `state/CRITIC/2026-12-08_sch_05_charger_bridge_r1.md`. RDB-001, RDB-002, RDB-003, RDB-004; AUD-002 (style checker), AUD-007 (pin check).
Changed (checkpoint 20261208-150513-pre-05_charger_bridge-r2 first; sheet rebuilt from its empty state by `out/sch/05_charger_bridge/apply.sh`, one sch_apply, layout keep; nets unchanged):
- H2: notes 3 and 6 now say Q101 / Q102 and D101 / D102 (and DNP D103) at 87.1 V = 87 % are OVER the 80 % rule and NOT inside any accepted exception (PLAN exception 19 names capacitors only): OPEN, RISKS sheet 05 item 5 / R-016; added U101 SW1 / SW2 85 V absolute maximum (p.6, SW1 = CHG_VIN with Q101 on) and the 100 us ACOV enter deglitch (p.14), ringing unbounded until the snubbers are sized. Exception 19 kept only for the ceramics (note 5).
- M1: new library symbol `dome-a-local:BSC070N10LS5` (`scripts/gen_lib_v8.py`: KiCad's IRF8721PBF-1 glyph with the part's own properties, pins asserted 1-3 S, 4 G, 5-8 D = bsc070n10ls5.md 2 p.1; library diff additions only; kicad-cli sym export loads it). Q101 to Q104 re-placed with it: netlist libsource now 'Infineon BSC070N10LS5 ... 100 V'. `fields_pads_check.py` checks the FET symbol (seeded on the round-1 netlist: 4 FAIL caught, `fields_pads_seed_irf.txt`). Q201 on sheet 03 still uses the IRF glyph: RISKS round 2 item 6 (not this sheet).
- M2 / cold-read q2 + unclear 3: note 1 states the DESIGN MAXIMUM 7.64 A (ICHG hardware ceiling top, D-068, ichg_hw_ceiling.md), 8 A = capability row for L101 only, 2.12 / 2.21 / 2.30 A no-Pi; peaks agree (10.5 A at 10 uH in notes 4 and 13, was 10.6 in 13); stale intent 8.44 A to RISKS. Cold-read unclear 6: note 1 'U101 chooses the mode by itself (Table 6-1)'.
- M3 (drawing part): note 4 adds the L -20 % case (6.26 A p-p, peak 11.1 / 10.8 A, x 1.25 = 13.9 / 13.5 A, about 10 % under a typical 25 C Isat) [calc, checked], margin OPEN. Best practice B11: notes 3 and 4 give loss and temperature of Q101 / Q102 / Q104 and L101 at 7.64 A from calcs/thermal.md 1.
- M4 (drawing part): note 5 says the ripple split and per-ceramic rating are NOT CALCULATED; C-V bench item.
- L1 / cold-read q3: note 10 'charging ENABLED by default: R122 4.7 k holds CE (pin 7) low through JP102 (sheet 06), EN_CHG = 1 at POR (p.44); JP102 out = off'.
- L2: the 'join by name' text removed; the U101 caption (now right of C120) says gate nets and CHG_SW1 / SW2 reach the FET legs by label, BTST / DRV_SUP / REGN / PGND are wired at the IC, EP 37 = PGND = GND (B13).
- L3: C120 moved to the corner of the pin-24 REGN wire (x 241.3, was 198.12, 45 mm away); TP105 moved to x 198.12.
- L4 / cold-read unclear 4: D103 / D104 Spec2 'DNP; cathode K up, to SW1 / to CHG_OUT'; note 9 gives K / A nets.
- L5: C118 / C119 show '100 nF 50 V X7R' (fitted part's rating); note 6 says the intent text still says 25 V (RISKS, D-entry).
- L6 / cold-read unclear 5: IN note names F201, PV TVS D201 / D204, Q201 in the PV return (sheet 03) and R101 (sheet 04).
- L9: note 3 gate-drive power about 0.6 W (0.54 W + 0.06 W off-sheet REGN load), QG at 4.5 V stated.
- L7, L11 (drawing part): notes 7 and 12 point to the new `out/BRINGUP.md` section 'Charger power stage (sheet 05)' (U101 gate-joint AOI / X-ray, REGN / DRV_SUP values, SW ring with spring to Q102 / Q103 source pads, L101 hot current, MLCC C-V). Note 12 gives expected TP values (B14).
- Notes wrap 158 (was 150); note 7 moved to column 2; column 1 ends at y 271.8, column 2 at y 233.7 (above the title block).
Evidence: `out/sch/05_charger_bridge/erc.json` (kicad-cli 2: power_pin_not_driven GND #PWR101 = GND PWR_FLAG due at J301.1 on sheet 11, plan item, not waived; missing_unit U101 C, EXPECTED until 06. Copper verify agrees: 1 error, 1 warning, same items); `netlist_diff.txt` (40 refs; only 18 MISSING U101 unit-C pins; values / fitted match); `netlist_diff_03_pv_input.txt` IDENTICAL; `netlist_diff_04_charger_input.txt` 18 MISSING unit-C pins only (as round 1); `fields_pads_check.txt` PASS (footprint, LCSC, MPN, FET symbol, pad-by-pad, 40 refs); `style.txt` PASS (0 findings, 11 rules); `pins.txt` (U101 unit B 17-28, 37 = bq25756.md Table 4-1 p.4-p.5; Q101-Q104 dome-a-local:BSC070N10LS5 1-3 S, 4 G, 5-8 D; D101-D104, L101: nets identical to round 1, all MATCH); `out/schematic/05_charger_bridge.pdf` (`--pages 5`, 1 page A3, 'Sheet 5: 05_charger_bridge', new note text found by pdftotext). Render read at 2400 px plus crops of the U101 / C120 / caption zone and the D103 / L101 / D104 zone.
Not fixed here (design / owner / tool scope; RISKS "Schematic capture findings (2026-12-08), sheet 05_charger_bridge round 2"): H1 surge vs SW1 85 V and 87 % semiconductors (owner ruling), M2 stale 8.44 A intent text, M3 L101 margin at L min, M4 MLCC DC bias / ripple split, M5 netlist_diff LCSC / MPN, Q201 glyph on sheet 03, L5 C118 / C119 value text, L7 Rgs, L8 calc line 217, L10 L101 footprint name, L11 GND pad near switch-node TPs.
Shared script changed: `scripts/gen_lib_v8.py` (library feature for critic M1, not a bug fix); `kicad/dome-a-core/libs/dome-a-local.kicad_sym` regenerated (additions only).
Critic: round 1 report above. Round 3 needs a fresh critic and a fresh 18.4 cold reader on `out/schematic/05_charger_bridge.pdf` (artifacts only).
Requirements: none marked passing (RDB-001..004, AUD-002, AUD-007 evidence added only). CRITICAL open 0, HIGH open 1 (H1, design / owner); H2 fixed in the drawing.
Next: independent pcb-critic round 2 and a new cold read on `out/schematic/05_charger_bridge.pdf`; owner ruling on H1 (exception 19 scope or parts / clamp) in DECISIONS.md.
