# AUDITS (section 20). One row per audit run: date, version (git hash), result, evidence path.

| Date | Audit | Version | Result | Evidence |
|---|---|---|---|---|
| 2026-11-28 | Critic: Phase 1 pin tables, 15 parts, 283 pins vs PDFs | ba7e680+ | 0 CRITICAL, 3 HIGH (min/typ/max column slips in lm5163, tps56837), 3 LOW. HIGH fixed same day. Not covered: electrical rows of bq25756 p.9-14 and lm5123 p.9-11 column positions | state/CRITIC/2026-11-28_phase1_pin_tables.md |

## 2026-11-29  Independent review of the intent netlist (two reviewers, artifacts only)
Reports: `state/CRITIC/2026-11-29_intent_power_blocks.md` (155 IC pins: B1, B2, B3, B4, B7) and `state/CRITIC/2026-11-29_intent_mcu_load_blocks.md` (246 IC pins: B8, B10 to B17). Reviewers checked against the manufacturers' datasheets, not the project's summaries.
Result: **401 of 401 IC pins: no wrong pin number, name or net.** Polarity, FET and diode orientation, I2C order, and default-OFF with the MCU absent all pass, with one exception (the charger, by design, see below). Findings: 1 CRITICAL, 4 HIGH, 14 MEDIUM, 14 LOW, all at circuit level.

| Finding | Severity | What | Action |
|---|---|---|---|
| power F-1 | CRITICAL | Reverse-battery block is powered from the pack side, so a pack whose protection has cut off could never be recharged | FIXED in `B03_hub.yaml`: 22 k bypass R303 across the block lifts a floating pack terminal so the controller starts; a reversed pack still holds it off. Rests on the pack presenting a floating terminal when cut off: bench test with a real pack. New residual risk: hot-plugging a REVERSED pack while the block is on connects it to the bus for the controller's turn-off time (about 2 us typical) |
| power F-2 | HIGH | PV clamp 87.1 V against 85 V absolute maximum on five charger pins | OPEN, known: D-011, needs Adi's ruling and a defined surge level |
| power F-3 | HIGH | Charger enabled with the MCU absent | OPEN by design, Gate 1 decision (D-009 item 1); the no-firmware defaults are 13.5 V and about 3 A |
| mcu/load F1 | HIGH | Pi shutdown-request line sat at 0.9 to 1.8 V with the MCU in reset | FIXED in `B10_pi.yaml`: N-FET open-drain stage, gate pull-down, 10 k pull-up to the Pi's rail; MCU signal is now active-high PI_SHDN_REQ (gpio_map, B08 and _shared updated) |
| mcu/load F2 | HIGH | Spare-output current monitors reached ADC pads with no clamp | FIXED in `B13_spares.yaml`: clamp diodes D1303, D1313 as on the Starlink monitor |
| power F-4, F-7 | MEDIUM | Port trip time rests on typical figures; latch clear edge slower than the flip-flop's input rule | OPEN: bench items already in `calcs/port_switch.md` |
| power F-5 | MEDIUM | PV_POS can go below ground; charger pins rated -0.3 V | OPEN: to analyse in `calcs/pv_input.md` (negative surge with the low-side FET) |
| power F-6 | MEDIUM | Charge derates above about 32 C by default; one open or short on the NTC lead stops charging | OPEN: firmware clears the warm band; NTC lead fault behaviour to decide |
| power F-8, mcu/load (not checked list) | MEDIUM | Parts whose rating decides survival have no datasheet file | OPEN: list from `scripts/intent_check.py` |
| power F-9, F-14 | LOW | 25 V capacitors on nets that clamp at 26.0 V; port capacitors without ratings | OPEN: fix at part selection (35 V / 50 V parts) |
| power F-11 | LOW | Declared voltage on the FB nets is wrong when the charger input is absent | OPEN: correct the net voltages in B01 |
| power F-12 | LOW | Reversed pack plus bus at clamp puts 40.6 V on a 40 V FET | OPEN: goes away if 60 V FETs are adopted (F-26) |
| power F-13 | LOW | Force-on jumper only works with the MCU pin high-impedance | FIXED (role text) |
| power F-16 | LOW | Charge voltage is regulated at the system node, not the pack terminals | NOTED |
| mcu/load F3 | MEDIUM | Pull-downs above 8.2 k against erratum E9 | NOTED: applies only with the pad input buffer enabled (F-19); firmware rule |
| mcu/load F4, F7 | MEDIUM | Pi set point above 5.1 V; supervisor gap | OPEN, known (F-24, F-23) |
| mcu/load F5 | MEDIUM | Env-port limit (152 mA max) equals the whole 3.3 V allowance: a cable short can reset the MCU | OPEN: lower the limit or feed the port from its own small regulator |
| mcu/load F6 | MEDIUM | Harness pins put 5 V beside the Pi's 3.3 V and ID line | OPEN: re-assign with the real header numbering |
| mcu/load F8 | MEDIUM | Any MCU reset cuts the Pi and every load | OPEN: consequence of default-OFF (MCU-008); to state at Gate 1 |
| mcu/load F9 | MEDIUM | Spare IMON source 27.7 k against 100 k ADC input: reads up to 22 % low | OPEN: needs a calc for B13 or a buffer |
| mcu/load F10 | MEDIUM | Switch on + boost off puts battery voltage on the Starlink output | NOTED: the Starlink accepts 12 to 48 V (SPEC 1.1); firmware sequencing |
| mcu/load F11 | MEDIUM | Heartbeat pull-down weaker than the Pi's pad pull | OPEN: choose a Pi GPIO whose default pull is down |
Not covered by either review: every part marked `ds: MISSING`, connectors, discrete FET package pin numbers, the calc arithmetic.

## 2026-12-06  Audit + system simulation by the enclosure session (partial independent critic)
Report: `~/dome/dome_cad/v2/state/BOARD_AUDIT_2026-12-06.md` (dome_cad commit 9551039); sim `dome_cad/v2/scripts/board_sim.py`, results `dome_cad/v2/out/board_sim/`. Version audited: 1ddf02e (git-archive copy, nothing in this repo written).
Independence: PARTIAL. Worked from artifacts and datasheets and did not read PROGRESS, but used DECISIONS for pack figures (lines 391, 445, 645). Does not count as a full section-7 critic.
Re-run of own checks: intent_check PASS; seeds 285 / 285 (12 known blind spots); intent_rules FAIL 33 rows, all on the unsigned PLAN exception list; floorplan V11 on V19: 4 FAIL rows (known); calcs 39 / 49 run.
Spot-checked by the board session: wing pack mismatch (DECISIONS line 446 names PR-CU-R567 for the docks) and trace_widths still on INA228 (line 183): both CONFIRMED. Other findings logged as reported, not yet re-derived.

| Finding | Severity | What | Action |
|---|---|---|---|
| E-1 | HIGH | Wing pack identity: board assumes PR-CU-R567 (7 A protection, 3.3 A max charge); enclosure built since 30 Nov (D21) around BatterySpace product 266 (16 A PCM). Charge limit, fuse coordination and NTC depend on it | CLOSED in D-082 (owner, relayed 6 Dec): product 266, 16 A PCM; datasheet `state/datasheets/batteryspace_266.md`; protection_coordination re-run (`out/d082/`); new risks in RISKS 6 Dec |
| E-2 | HIGH | Charging heat-limited: at the board's 0.32 W/K box figure (RISKS R-011) the air in A passes the 44.8 C gate about 9 daylight h/day; cloudy week ends at 49 % instead of 73 %, dish-all-day loses 96 Wh/day. At 0.5 W/K it nearly vanishes | OPEN: closed-box thermocouple test decides (R-011, critic F3) |
| E-3 | HIGH | Hung Pi, no host: 2.21 A on A paths only, docks off, heat-gated; 78 Wh/day, bank flat in about 4 days | OPEN: Pi hardware watchdog in the field image (firmware item) |
| E-4 | HIGH | pi_rail: TPS56837 junction 137 C at 45 C ambient (limit 130) | OPEN: heat path or bigger buck before layout; re-derive in calcs/pi_rail |
| E-5 | HIGH | J1001 Pi harness 175 % of derated rating (R18, 9.8 A limit through two circuits); 109 % in derating.py | OPEN: on the exception list; look at first |
| E-6 | HIGH | D201 PV TVS stand-off 106 % of 1.1 x cold Voc (54 V part, 57.2 V needed); clamp 102 % of BQ25756 abs max at full pulse | OPEN: ties to D-011 / power F-2 |
| E-7 | MEDIUM | Stale calcs: trace_widths (INA228 vs INA237, D-060), protection_coordination (F401 note), idle_budget (U302 EN from PK_A1); port_switch obsolete (D-029) | OPEN: board session re-runs |
| E-8 | MEDIUM | derating.py 17 FAIL / 12 NOT FOUND / 20 NO RULE of 120 (also D1204, L101 81 % RMS, L1001 93 % sat in fault, F301 101 %, dock power pins 97 % one pin open) | OPEN |
| E-9 | LOW | Dish all day (SPEC 1.5) not sustainable at 4 PSH (bank to 15 %); rev10 4.65 h schedule sustainable | NOTED: agrees with energy_v6 |
Sim limits: system energy/heat model only (no transients, surge, loop stability); panel derate, climate and box conductance assumed.

## 2026-12-06  Critic on D-082 (dock pack change), artifacts only
Report: `state/CRITIC/2026-12-06_D082_dock_pack.md`. Version 9826bc7. Verdict: NOT FIT for order on the dock path. 1 CRITICAL, 4 HIGH, 4 MEDIUM, 3 LOW.
Verified by the board session: C1 (PCM 5175 spec sheet: over-current 90 to 110 A, 16 A is the continuous rating; copy in refs/datasheets) CONFIRMED. H2: enclosure D8 and dock_carrier.json say 3+ / 3- (no NTC pins); the enclosure PROGRESS says 2 + 2 + NTC pair. The records conflict, so the NTC path is UNSETTLED.
| Finding | Severity | Action |
|---|---|---|
| C1 no over-current protection between wing cells and F401 / F431 below 90 A (pack leads, Maxnetic halves, live target pads on an undocked wing) | CRITICAL | OPEN: fuse inside the wing at the pack (enclosure + owner) |
| H1 dock band: fuse guaranteed open only at 12.6 to 13.1 A, not 10.7 A; loads at their limiters 12.59 A; P1_PORT 11.1 A, J401 12.5 A, discharge FET 12 A | HIGH | OPEN: the owner's 10 A acceptance was given on the understated 10.3 to 10.7 A band; re-ask |
| H2 wing charge temperature gate is firmware only; dock NTC pins not settled | HIGH | OPEN: enclosure to settle the pin map; owner's NTC answer pending |
| H3 hung Pi up to 7.64 A into one 6.6 A wing; ichg_hw_ceiling.md on the old pack | HIGH | OPEN |
| H4 thermal.md 16 A ideal-diode row marked ok against a 179 C cross-check (175 C max) and 167 % of the current rule | HIGH | OPEN: script verdict logic |
| M1 to M4, L1 to L3 | MEDIUM / LOW | OPEN, see report |

## 2026-12-06  Critic round 2 on the dock-path calc fixes (artifacts only)
Report: `state/CRITIC/2026-12-06_dock_calcs_round2.md`. 0 CRITICAL, 3 HIGH, 7 MEDIUM, 4 LOW. The netlist can go to schematic capture. Earlier findings: H4, M3, L2 fixed; C1, H1, H2 partly; H3, M2, M4, L3 not.
Fixed in the same session (one round, then stopped): M2 (the bus residual fault at the 135 % point: 54.1 A night, was 44.1), M3 (standing_v7 adds the CATHODE current and states the hot IDSS bound: 837 / 1332 uA), M4 (derating J401 reads the dock lead, 101 % FAIL; bus_widths_v7.md committed), M6 (the +80 C Maxnetic rating marked UNVERIFIED; the 49-byte PDFs deleted).
Owner decisions (not fixed by the agent): H1 J401 12.59 A on one circuit (101 % full, 126 % of the 80 % rule); H2 Maxnetic 2 pins per pole, one pin open; H3 hung Pi up to 7.64 A into a 6.6 A wing with a software-only temperature gate; M1 in-wing fuse, no guaranteed open 10 to 20 A; PWR-010 1332 uA max; M5 thermal shared-copper case 163 C (model item); M7 / old M4 the A-pack "7 A" record unverified.
