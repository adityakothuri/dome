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
