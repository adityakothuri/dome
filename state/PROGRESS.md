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
