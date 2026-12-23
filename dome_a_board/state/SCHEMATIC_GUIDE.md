# Schematic capture guide, Dome A core board (Phase 3)

Written 5 Dec 2026, right after HUMAN GATE 1 was signed (`state/DECISIONS.md`); Step 0 done and sections 0 to 2 rewritten the same day after the library, sheet and tool tests. This guide is the working manual for capturing the schematic fast and to the standard.

**The bar:** a senior hardware engineer opens the PDF, understands the whole circuit without asking a question, and finds nothing to send back. The last attempt failed review on exactly this ("unreadable, a big mess").

**Order of authority:**
1. Mega prompt (`~/dome/dome_a_board/design/DOME_A_PCB_MEGA_PROMPT.md`), sections 18, 20 and 8.
2. This guide.
3. The `dome-kicad` skill and `state/TOOLS.md`.

Where they conflict, the higher one wins.

---

## 0. Ground truth and inputs

| What | Where | Rule |
|---|---|---|
| Circuit | `state/intent/B*.yaml` (built into `state/intent_netlist.yaml`), 435 parts, 199 nets | Capture transcribes it. Never invent a connection. Never edit the intent to make a check pass; any change needs a D-entry in DECISIONS.md. |
| Pin names and numbers | `state/datasheets/<part>.md` (with page numbers) | `state/LIBRARY_V8.json` holds the checked map intent pin -> symbol pin -> pad for every ref. Confirm ICs with `sch_read(query='pins', ref=...)` after placing. A disagreement is a finding: fix the library, never the netlist. |
| Symbol + footprint per part | `state/LIBRARY_V8.md` / `.json` (`scripts/library_v8.py`; V7 is history) | 435 / 435 refs pass the PIN MAP check, 0 MISSING. Placed by exact `lib_id` + `footprint` from it, never by `spec`. |
| Sheet of every ref | `state/schematic/sheet_assignment.yaml` (`scripts/sheet_assign.py`) | Every ref on exactly one sheet; per sheet: refs, unit placements, rails, global nets (with the sheets they reach), local nets, `pwr_flag_needed`. |
| Values, ratings, LCSC, MPN | the intent component entry | `sch_gen.py` writes them (Value, MPN, LCSC or Sourcing, Rating, Tolerance, DNP). |
| Why each value | `state/calcs/*.md` | Quoted in the sheet notes (3.6). |
| Reference schematics | datasheet application figures; TI EVM for the BQ25756 | Draw each IC like its datasheet figure (3.2). |
| Project | `/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core` | Pass `project=` on every Copper call. KiCad must NOT have it open. |

### Step 0 status (done 5 Dec, evidence in the files named)
1. **Library** (`state/footprints.md` "V8 audits of 5 Dec"): 8 findings fixed in the library, among them two CRITICAL land errors (R101 2 mohm and R317 / R337 / R423 / R453 WSLP were on the generic 2512 land). New symbols in `dome-a-local` (`scripts/gen_lib_v8.py`): `BQ25756_3U` (U101 in 3 units, REGN power_out), `TLV7022_OD` (open-drain outputs), `C_Polarized_PN` (pins P / N), `BAS21_AK` (1 A / 3 K). TCA9517A, INA237, PAC1954 audited pad by pad: PASS. All project library files load in kicad-cli.
2. **Sheet mechanics** (`state/TOOLS.md` "Hierarchical sheets, units and labels"): tested on throwaway copies; procedure in section 2 below.
3. **Title block + A3:** `scripts/sch_sheets.py` writes paper A3 and the title block on the root and every sub-sheet: title "Dome A core board: <sheet title>", rev A, date, company "Geologic Dome", comment 1 "Designer: Adi / Geologic Dome", comment 2 "Reviewer: " (blank), comment 3 source of truth, comment 4 "Sheet N: <file>". KiCad prints sheet name, file, size and page itself. `--titles-only --date YYYY-MM-DD` re-dates all sheets.

---

## 1. Sheet plan (signal-flow order; at most 40 symbols per sheet; script-checked)

The plan lives in `scripts/sheet_assign.py` (table `SHEETS`) and its output `state/schematic/sheet_assignment.yaml`; the ref lists are there, not here. Re-run it after any intent change; it fails on an unassigned or doubly assigned ref, a sheet over 40 symbols, a split symbol with a unit missing, or a twin whose parts differ.

The 5 Dec check corrected the first plan: B1 is 190 parts, not ~135, so the charger takes 7 sheets (04 to 10) instead of 4; the BQ25756 is split into 3 units so each charger sheet carries the part of TI's Fig 7-1 it draws; the ADS1115 moved to the bank monitor sheet so the two dock sheets stay exact twins; the root sheet IS the block diagram (its sheet symbols are the blocks), so the first sub-sheet is the power tree.

| Page | Sheet file | Content | Symbols | Global labels (power rails are power symbols) |
|---|---|---|---|---|
| 1 | root `dome-a-core.kicad_sch` | Block diagram: one sheet symbol per sheet below, arrows with V / A, text only | 0 | - |
| 2 | `02_power_tree` | Every rail source to load: V, max A, maker, enable, default with no Pi (graphics + text) | 0 | - |
| 3 | `03_pv_input` | B2 PV input and protection | 16 | - |
| 4 | `04_charger_input` | U101 unit A: R101 RAC_SNS + ACP / ACN filters, VAC pins, ACUV / ACOV divider, D110 to D112, input bulk C101 to C107 / C160, R139 / C136 | 27 | CHG_VIN |
| 5 | `05_charger_bridge` | U101 unit B: Q101 to Q104, L101, input ceramics, gate resistors, bootstrap, DRV_SUP / REGN, snubbers, D103 / D104 | 40 | CHG_OUT, CHG_VIN |
| 6 | `06_charger_output` | U101 unit C: R102 RBAT_SNS + SRP / SRN filters, output caps, FB divider + Q105, ILIM, FSW, CE strap / JP102, TS pin divider, U106 I2C buffer | 40 | CHG_BAT, CHG_ICHG, CHG_OUT, CHG_VABS, I2C_A_SCL, I2C_A_SDA |
| 7 | `07_charger_ichg` | ICHG ladder: R181 / R114 / R137 / C134, dock legs Q110 / Q115, Q111 / Q116, A-pair chain R179 Q112 Q113 Q114 Q117, 1 M gate resistors, TP117 to TP121 | 25 | A1_CHG_EN, A2_CHG_EN, CHG_ICHG, ICHG_A_EN, P1_CHG_EN, P2_CHG_EN |
| 8 | `08_charger_ts_a1` | J101 A1 NTC, charger TS node, threshold string R146 to R148, U104 window | 23 | A1_CHG_EN, CHG_TS_COLD, CHG_TS_HOT |
| 9 | `09_charger_ts_a2` | J102 A2 NTC, U102 window (twin of 8 minus the shared string) | 19 | A2_CHG_EN, CHG_TS_COLD, CHG_TS_HOT |
| 10 | `10_charge_ovp` | JP101 / TP111, U105 + Q108 / Q109 barrier, CHG_BUS clamp / bleed, JP103 / JP104, TP112 | 20 | CHG_BAT, PK_A1 |
| 11 | `11_pack_a1` | J301, F301, D306, Dd pair U302 / U303, Dc U304 + Q307 / Q308, R317, JP302 | 25 | A1_CHG_EN, A1_CHG_IN, PK_A1 |
| 12 | `12_pack_a2` | twin of 11 | 25 | A2_CHG_EN, A2_CHG_IN |
| 13 | `13_dock_r` | J401, F401, D401, Dd pair, Dc U407, R423, JP401, wing NTC J402 front end | 36 | P1_CHG_EN, P1_CHG_IN, P1_NTC_ADC |
| 14 | `14_dock_l` | twin of 13 | 36 | P2_CHG_EN, P2_CHG_IN, P2_NTC_ADC |
| 15 | `15_bank_monitor` | BAT_BANK bus D301, R501 shunt, U501 INA237, U502 PAC1954, U465 ADS1115 | 14 | A1/A2/P1/P2_CHG_IN, I2C_A_SCL / SDA, P1/P2_NTC_ADC, SL_IMON |
| 16 | `16_pi_supply` | B10: U1001 buck + UV cut, U1002 / Q1001 ideal diode, J1001 harness, JP1001 / JP1002 | 40 | AM_EN, BTN_LED, CHG_VABS, I2C_A_SCL / SDA, ICHG_A_EN, P1/P2_CHG_EN, PWRBTN_A / B, SL_SW_EN |
| 17 | `17_starlink` | B12: U1201 BTG7016A + Fig 54 parts, DEN peak hold, output clamp / TVS, JP1201, J1201 | 30 | SL_IMON, SL_SW_EN |
| 18 | `18_audiomoth_ui` | B14 U1401 + J1401 / J1402; B17 J1701 button and LED ring | 23 | AM_EN, BTN_LED, PWRBTN_A / B |

Rails drawn with power symbols: GND, PV_POS, CHG_REGN, CHG_BUS, BAT_BANK, VBAT_SYS, +5V_PI, PI_3V3. One PWR_FLAG each at its source (`pwr_flag_needed`): GND at J301.1 (sheet 11), PV_POS at F201 (03), CHG_BUS at the barrier output (10), BAT_BANK and VBAT_SYS at R501 (15), +5V_PI at the ideal diode (16), PI_3V3 at J1001.11 (16). CHG_REGN needs none (U101 REGN is power_out).

**Twins** (same relative placement; copy the placement table and offset refs): 11 / 12 (+20), 13 / 14 (+30). Intent asymmetries to draw visibly, not to "fix": PK_A1 leaves sheet 11 for JP103 on sheet 10 (fallback level A exists for A1 only); sheet 08 carries the shared threshold string and the charger TS input, sheet 09 does not.

---

## 2. How to draw fast (data-driven, one call per sheet; tested 5 Dec on a throwaway)

Once, on the real project (KiCad closed): `checkpoint(action='create', label='pre-schematic')`, then
`.venv/bin/python scripts/sch_sheets.py kicad/dome-a-core` (17 sub-sheets + root sheet symbols + A3 + title blocks), then `kicad-cli sch erc ... ` = 0 violations.

Per sheet:
1. **Placement table** `state/schematic/<sheet>.yaml`: `parts:` one line per ref (split units keyed `U101:2`): `{at: [x, y], rot: 0|90|180|270, mirror: x|y}`, x and y on the 1.27 mm grid, zones of 3.1; optional `wires:` (pairs of intent pins on one LOCAL net, drawn as wires instead of labels); `pwr_flags:` the rails `pwr_flag_needed` puts on this sheet, with the reason. Writing this table is the only design step. `state/schematic/03_pv_input.yaml` is a DRAFT used to test the tools: rework it to 3.1 before the real apply.
2. **Generate:** `.venv/bin/python scripts/sch_gen.py <sheet> -o out/tmp/ops_<sheet>.json`. It refuses (exit 1) a missing or extra ref, an off-grid `at`, a wire across nets, a missing or misplaced PWR_FLAG. Output: `place` (ref, lib_id, footprint, at, rot, value, fields MPN / LCSC or Sourcing / Rating / Tolerance, dnp; units under placeholder refs), `power` per rail, `connect kind:'global'` per inter-sheet net, `connect` (local label) per local net, `wire` per table wire, `no_connect` only on intent `nc` pins, `pwr_flag`. Pins are addressed by symbol pin NUMBER.
3. **Apply in one call:** `sch_apply(project=..., sheet='<sheet>.kicad_sch', ops=<ops>, layout='keep', preview=false)` (`dry_run=true` first if unsure). Read `connectivity` (must be all ok) and `verify.erc`. Expected only while U101's three sheets are not all drawn: `missing_unit` / `missing_power_pin` on U101.
4. **Post:** `.venv/bin/python scripts/sch_post.py kicad/dome-a-core <sheet> --rename-json out/tmp/ops_<sheet>.json` (renames placeholder units to U101, hides sentence-long Values and shows the MPN there).
5. **Checks** (section 4): `kicad-cli sch erc --format json --severity-all --exit-code-violations -o out/erc_<sheet>.json kicad/dome-a-core/dome-a-core.kicad_sch 2>/dev/null`; `kicad-cli sch export netlist --format kicadxml -o out/net.xml kicad/dome-a-core/dome-a-core.kicad_sch 2>/dev/null` then `.venv/bin/python scripts/netlist_diff.py state/intent out/net.xml --refs <sheet> --allow-unchecked-pads` (footprint audit is on file) = IDENTICAL; `.venv/bin/python scripts/sch_style_check.py kicad/dome-a-core/<sheet>.kicad_sch` = PASS; `render(target='schematic', sheet=..., width=2400)` and read it.
6. **Adjust** by editing the table and re-applying (delete the sheet's parts first, or use `move` ops for small moves), never by hand-typing connections.
7. **Text notes last** (a `text` op freezes re-layout), 3.6; every NC gets a note naming `REF.PIN` (the style checker looks for it).
8. Commit, naming the sheet and requirement IDs.

Test results on the throwaway (5 Dec): sheet 03 with the draft table: 28 ops, `sch_apply` connectivity 37 / 37, Copper ERC 0 / 0, kicad-cli ERC 0, netlist diff IDENTICAL for its 16 refs; style check found 2 text overlaps and 4 NCs without notes (to fix in the real drawing). Sheets 04 + 05 on a plain grid with U101 split: one U101 in the netlist, every pin of 82 parts on its intent net, the only difference the 18 unit-C pins not yet drawn.

Speed rules:
- One sheet per batch. Twins: copy the placement table and offset refs.
- Never `sch_tidy` output as final; never `spec` places; never auto-layout (`layout='keep'`, explicit `at`).
- `preview=false` on `sch_apply`; look with `render` once per sheet at full size.
- 2-pin symbols: `rot: 90` puts pin 1 at the bottom, `rot: 270` at the top (diodes: pin 1 = K; a cathode-up clamp is `rot: 270`).

---

## 3. Drawing rules (mega prompt 18.2, made concrete)

### 3.1 Sheet zones (A3, 420 x 297 mm, 1.27 mm grid)
- **Left column (x 25 to 90):**
  - inputs: connectors and the nets coming in from other sheets (global labels pointing right);
  - protection right after them.
- **Centre (x 110 to 300):** the IC, drawn as in its datasheet figure, with its support parts around it.
- **Right column (x 320 to 395):** outputs (outgoing global labels pointing right, output connectors).
- **Top band (y 25 to 60):** higher-voltage rails. Ground is at the bottom: GND symbols point down.
- **Notes box:** bottom-left, above the title block (y 220 to 265).

### 3.2 Each IC like its datasheet figure
- The BQ25756 sheet follows TI's typical-application figure: VAC / ACP / ACN on the left, buck leg, inductor, boost leg, then SRP / SRN / battery on the right. Control pins go on the lower edge, as TI draws them.
- LM74800 / LM74700, TPS56837, BTG7016A (Fig 54), TCA9517A, INA237, PAC1954, ADS1115, TPS2553 follow their own application figures. Cite the figure and page in the sheet note.

### 3.3 Nets and labels
- **Net names exactly as in the intent**, everywhere: GND, PV_POS, CHG_BUS, BAT_BANK, VBAT_SYS, PK_A1, +5V_PI, PI_3V3, I2C_A_SDA / SCL, and so on.
  - The mega prompt's example names (VBAT, VPV, …) are examples only. One name per net.
  - The 24 shared nets are listed in `state/intent/_shared.yaml`.
- **Power symbols** for rails: GND, PV_POS, CHG_REGN, CHG_BUS, BAT_BANK, VBAT_SYS, +5V_PI, PI_3V3 (`power` op; Copper draws a named generic symbol). Each needs one PWR_FLAG at its source (section 1); `pwr_flag` nowhere else.
- **Global labels** for every net that crosses sheets, and only those.
- **Local labels** for long intra-sheet nets instead of long wires.
- **No wire:**
  - longer than ~1/3 of the sheet;
  - crossing more than 2 others;
  - with a 4-way junction;
  - running through a symbol;
  - off the grid.
- Kelvin sense nets (SENSE+ / SENSE−, ACP / ACN, SRP / SRN): draw them as a visible pair from the shunt to the IC, each net labelled. Mark the shunt "Kelvin".

### 3.4 What each symbol shows
- Reference and Value.
- Capacitors: voltage rating and dielectric ("4.7 µF 100 V X7R 1210").
- Resistors: power rating if over 0.1 W, and tolerance where it sets a threshold ("63.4 k 0.1 %").
- Fields LCSC and MPN on every part. Rating and Tolerance where they matter.
- DNP parts marked DNP on the drawing, with the reason in the notes.

### 3.5 Decoupling, jumpers, test points
- Decoupling caps drawn beside the pin they serve, with the pin number in their note ("C1xx: U101 pin 22 REGN").
- Jumpers, test points and fallbacks drawn and labelled with their purpose, for example: "JP101: open to isolate the charger from CHG_BUS (bring-up)"; "TP118: ICHG pin, bring-up resistance check, out/BRINGUP.md".

### 3.6 Notes on every sheet (text box)
1. What the block does, in one sentence.
2. The key equations with numbers and calc file. Example: "R107 / R108 / R109: ACUV 8.1 V, ACOV 52.0 to 53.8 V (calcs/charger_bq25756.md 4)".
3. The datasheet figure or section copied (part, figure, page).
4. Any non-obvious choice and its decision ID. Examples: "D205 bidirectional, D-070"; "R137 / C134 DNP, D-073"; "ICHG network, single-fault ceiling 2.33 A, D-074".
5. Default state at power-up with no Pi.
6. Every no-connect with its datasheet citation.

### 3.7 Cleanliness
- No overlapping text.
- No label touching a wire it does not belong to.
- Every NC flag has a note.
- Title block filled.
- References readable, all in one direction.

---

## 4. Checks per sheet (all must pass before the next sheet)

| Check | How | Pass |
|---|---|---|
| ERC | `verify(what=['erc'])` and `kicad-cli sch erc --format json --severity-all --exit-code-violations -o out/erc_<sheet>.json <sch>` | 0 errors. The two tools agree. No waivers, no exclusions. |
| Netlist diff (block) | `kicad-cli sch export netlist --format kicadxml` then `scripts/netlist_diff.py state/intent <xml> --refs <sheet> --allow-unchecked-pads` | Empty diff (pins, nets, values, LCSC). |
| Pins vs datasheet | the `sch_read` pins script (step 2.4) | Every pin matches its datasheet note. |
| Style | `scripts/sch_style_check.py` (5 Dec; seeded off-grid, long wire, crossing and missing-MPN faults all caught) | Off-grid 0, long wires 0, wire crossing > 2: 0, 4-way junctions 0, text overlaps 0, missing Value / LCSC / MPN / rating 0, NC without note 0. |
| Engineering | `design_review` (one more input, not the critic) | No new unexplained items. |
| Look | `render(..., width=2400)`, read at full size | Readable, flows left to right, matches the datasheet figure. |
| Cold read (18.4) | A fresh subagent gets ONLY the sheet PDF (`export kind=pdf_schematic`) and answers the 5 questions | Every answer correct when graded against SPEC + intent. Any "unclear" is a defect: fix the drawing or notes, then re-run with a new subagent. |
| Critic | `pcb-critic`, artifacts only, for power sheets (03 to 07, 13, 14) | No open HIGH or CRITICAL. |

Log each sheet's numbers in `state/PROGRESS.md`. Commit after each sheet.

---

## 5. After all sheets (exit of Phase 3)
1. Whole-design ERC 0 (Copper and kicad-cli agree). Whole netlist diff empty: 435 refs, 199 nets.
2. Pin-by-pin audit (20.1): every IC, 100 % of pins, by a subagent that did not draw it. Output `state/audits/pins_<ref>.md`.
3. Footprint audit (20.2) for every part not yet audited.
4. N-version check (20.3) for the charger, the Pi 5 V supply and the Starlink switch.
5. Seeded faults on the schematic suite (20.5). The 10 listed faults plus ours:
   - swapped BQ25756 pins;
   - a removed decap;
   - shorted sense nets;
   - flipped connector polarity;
   - a wrong FB value;
   - a floating EN;
   - an I2C address collision;
   - a wrong-pitch footprint;
   - an under-rated part;
   - a wrong TVS.

   All must be caught.
6. Whole-design cold read.
7. Multi-persona review (20.7).
8. Gate 2 package in `out/review/`:
   - schematic PDF, block diagram, power tree;
   - audit summary, cold-read results;
   - BOM with stock and cost;
   - open risks, and questions for the human engineer.

Adi AND a qualified human hardware engineer sign Gate 2.

---

## 6. Things specific to this board that are easy to get wrong
- **U101 BQ25756:**
  - 36 pins plus the EP (numbered 37 in the intent).
  - Its symbol is `dome-a-local:BQ25756_3U` (3 units; pins copied by script from the audited `copper-lcsc:BQ25756RRVR_C19272232`). Unit A on sheet 04, B on 05, C on 06. Check every pin name against `datasheets/bq25756.md` section 2 with `sch_read` after drawing.
  - R101 is now 2 mΩ (D-069), R117 is 7.15 k, R114 is 15.8 k 0.1 %, R181 is 6.81 k at pin 9. R137 / C134 are DNP and sit behind R181.
- **ICHG network:** draw it as a ladder, each leg R + series FET pair (Q110 / Q115 etc.) with its 1 M gate resistor, enable source labelled per leg (P1_CHG_EN, P2_CHG_EN, ICHG_A_EN plus the A-path enables). The note states each ceiling: 2.30 / 6.17 / 7.64 A.
- **The four pack paths** are twins in structure, but A packs use comparator-switched LM74800 pairs (D-049) and docks use EN-pulled-down switches. Do not copy a dock page onto an A page without checking.
- **J1001:** circuits 9 / 19 are GND, 17 is ICHG_A_EN, 2 / 3 are I2C_A_SDA / SCL. Label all 20 circuits and quote the Pi-side harness map.
- **J1201** is a JST VH B2PS-VH, not a Mini-Fit.
- **TP202 is PV−, NOT GND.** The note says so, and the silkscreen will too.
- **Starlink DEN:** driven through the D1205 / C1212 / R1213 peak-hold from IN (D-068). It is not a Pi GPIO.
- **DNP parts** stay in the schematic as DNP: R139, C136, R137, C134, D103, D104, the JPxx options, and the others marked `dnp` in the intent.
- **Diode and FET pin maps** (short audit 5 Dec, M1: the floorplan pad-net check skips letter-named pins):
  - Map A/K, D/G/S and P/N to pad numbers explicitly, from the datasheet, for every diode, FET and polarised capacitor.
  - TO-277 diodes D103, D104, D107, D207: pads 1, 2 A, pad 3 K (`D_Schottky_AAK`, fsv12100v.md). SOT-23 BAS21 D203, D402, D432: `BAS21_AK`, pin 1 A, pin 3 K, pad 2 n.c. (no pin). All checked by `library_v8.py` PIN MAP.
  - SMC TVS parts have pad 1 = K.
  - TDSON FETs: 1–3 S, 4 G, 5–8 D.
- **Exceptions:** anything on the PLAN exceptions list gets its exception number in the sheet note, for example "exception 19: negative common-mode surge, VAC / ACP / ACN to −0.57 V at 100 A".

---

## 7. Hard rules (mega prompt 8; never break)
- No pin number, address or rating from memory. If it is not in the datasheet note, stop and report.
- Never edit `intent_netlist.yaml`, `state/intent/*` or SPEC.md to make a check pass.
- Never waive ERC or DRC, and never add exclusions.
- No auto-layout accepted, no `spec` placement for rating parts, no silent part swaps.
- Independent critics get artifacts only.
- Commit after each sheet.
- Do not order anything.
- Gate 2 is required before placement in KiCad.
