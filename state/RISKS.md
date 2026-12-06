# RISKS (open risks, severity, owner)

| ID | Severity | Risk | Safest assumption taken (ASSUMED) | Owner | Status |
|---|---|---|---|---|---|
| R-001 | HIGH | PCB envelope not available yet. The CAD session (dome-cad-c1) is building a new rounded-box Dome A and promises `dome_cad/v2/pcb_envelope/` by Dec 1 (D-007). Gate 1 is Dec 2, so the floorplan has one day. | Draft the floorplan as a rectangle of about 70 x 100 mm now and refit when the envelope lands. | CAD session | OPEN |
| R-002 | MEDIUM | Panel is "two 100 W 12 V-class in series" with an approved 46 V Voc limit (D-004), but no exact model number or temperature coefficient is recorded, so cold Voc is calculated from a typical coefficient. | Keep PV parts >= 100 V as already approved; use a conservative coefficient in the calc. | Agent | OPEN |
| R-003 | MEDIUM | Copper cannot add hierarchical sheet pins (nor create sub-sheets), but section 18.1 wants sheet pins named like their nets. | 5 Dec: sub-sheets and root sheet symbols are made by `scripts/sch_sheets.py`; inter-sheet nets are global labels named exactly like the net, rails are power symbols (tested: global labels join across sheets, `state/TOOLS.md`). Sheet pins still absent: a deviation from 18.1 to show the Gate 2 reviewer; add them by script if asked. | Agent | OPEN (mitigated) |
| R-004 | LOW | Section 17 (boss's X post) is empty. | Sections 0 to 12 win on any conflict anyway. | Adi | OPEN |
| R-005 | HIGH | Schedule: Phases 0 and 1 are due Nov 30, Gate 1 Dec 2. Phase 0 finished Nov 28; Phase 1 datasheets in progress the same day. | On track. Flag at once on any slip. | Agent | OPEN |
| R-007 | MEDIUM | pdftotext loses min/typ/max column position on single-value rows (critic C-01..C-03). bq25756 (p.9 to 14) and lm5123-q1 (p.9 to 11) electrical tables have not had a rendered-page column check. | Before any calc uses a bq25756 or lm5123 limit as a min or max, check that row on the rendered page. The charger calc's constants (VFB, KICHG, KILIM, VREF_ACUV/ACOV) are three-column rows, so position is unambiguous. | Agent | OPEN |

## R-008  CRITICAL  A pack has separate charge and discharge lead pairs; how its protection board treats them is unknown
The CU-K157 page lists a charge pair and a discharge pair (source: CAD_SYNC exchange 7). The SPEC assumes one two-way battery port (2+/2- paralleled). If the pack's protection board is a separate-port type, joining the pairs on the board could let charge current enter through the discharge lead and bypass the pack's over-charge cut-off, or block charging altogether. The BQ25756 still limits voltage to the set point, but cell-level protection would be lost.
Mitigation in the design: battery connector with six circuits (D+, D-, C+, C-, gauge x2) and the four power pins brought to separate nets joined by fitted links, so either wiring can be built without a respin. Needed from Adi or BatterySpace: the protection board's datasheet or a meter check on a real pack (continuity C- to D-, C+ to D+). Until then B3 is drawn with links and the question is on the Gate 1 list.

## R-009  HIGH  A pack alone cannot carry the worst-case load
The A pack's protection limits discharge to 7 A (7.3 A polyswitch). SPEC 1.1 gives about 9 A worst case at 10.5 V (Starlink 60 W peak is already about 6.5 to 7 A). With no B pack attached the pack will cut out when the Pi and Starlink peak together. This is a system fact, not a board fault; firmware must not run Starlink and a busy Pi from A alone at low battery, or a B pack must be present. For Adi at Gate 1.

## R-010  HIGH  Charge temperature cut-off has no sensor to read
PWR-006 wants the pack NTC on the charger's TS pin. The A pack has no NTC lead. The B pack's NTC cannot reach the board through a 3+/3- dock connector. Proposal: a 10 k NTC on a two-wire lead (JST GH) taped to the A pack, read by the BQ25756 TS pin; part and curve to be chosen so `calcs/charger_bq25756.md` section on TS can use real B-values. Needs a harness entry and Adi's yes.

## R-011  CRITICAL  The sealed box cannot shed the heat (F-30)
About 8 W can leave the box at 70 C inside and 45 C outside; the typical load puts in 9 to 12 W and the worst case 35 to 40 W. Consequences: inside air about 72 C on a typical 45 C day, battery A above its 45 C charge limit most of the time, and a Pi at 25 W cannot be sustained. This is a system and enclosure problem, not something the board can fix: the board can only measure temperature and shed load. Needs Adi and the CAD session before placement: lid finish and shading, a cap on Pi power, where the battery sits relative to the heat, and whether the deployment's real ambient (forest shade, about 25 to 35 C) is the design case instead of 45 C. All numbers are estimates on assumed coefficients; a heated mock-up box would settle it in a day.

## Update 2026-11-29 (battery A changed to CU-JAS351, DECISIONS D-015)
- R-008: CLOSED. The new pack has one + and one - lead.
- R-010: CLOSED in principle. The new pack has a 10 k NTC lead; its beta value is still unknown.
- R-009: OPEN, figures changed: pack limit 7.3 A (7 A polyswitch) against about 9 A worst-case load.

## R-012  HIGH  Enclosure envelope is under re-study; the floorplan has no fixed board outline
CAD is re-drawing A around the 19 mm pack (board may turn, move or change outline, height limit may drop to 13 mm). The connector plan (D-014) and the area ask (7,500 to 7,900 mm2) are with CAD. Until a new envelope arrives the floorplan in `state/floorplan.md` is out of date and cannot be redrawn. This puts the Gate 1 date (Dec 2) at risk: Gate 1 needs a floorplan.

## Update 2026-11-29 night (DECISIONS D-018)
- R-012: CLOSED. Outline 174 x 66.5 approved through the enclosure's D19; floorplan redrawn. Remaining exposure: no envelope export files yet (dimensions from messages), and the fuse holder may stand within 0.5 mm of the height limit.
- R-010: REOPENED in a new form. No pack has an NTC lead; sensors are taped on by the enclosure side. The two wing sensors have no input on the board yet.
- R-009: OPEN. One pack (7 A) cannot carry Starlink + Pi.

## R-013  CRITICAL  The solar-charger fallback named in the ground truth (Genasun GV-5) cannot be used with this PV string (critic 2026-12-02, fallbacks review C1)
The GV-5 joins battery + to panel + internally and takes 27 V maximum input (maker manual rev 4.1, p.5 and p.7; read by the reviewer from the maker's site, no copy in `refs/`). The string is 36 V at its working point and 52 V cold, and the board's PV reverse FET sits in the negative lead. Landing a GV-5 on the pads added on 2 Dec (TP203, TP112) would put the string across the battery bus. The pads now carry a STOP note. Requirement REL-007 has no working answer. Options for Adi: panels in parallel (about 22 V, inside the GV-5's range) with pads drawn for a common-positive charger; a different fallback charger rated for the string, manual on file; or accept no external-charger fallback. Owner: Adi. Status: OPEN.

## R-014  HIGH  Panels in parallel (D-043): new and changed PV-side hazards
**CLOSED by D-045 (3 Dec 2026): the panels are in series again; these hazards no longer apply. Kept as history.**
1. **A series string on this board destroys D201.** 44 to 52 V is over the 33 V TVS's breakdown (36.7 to 40.6 V); it conducts the string's 6 A at about 40 V (240 W against 6.5 W) and fails short; the 10 A fuse does not open. Mitigation: silkscreen "PV 30 V MAX, PANELS IN PARALLEL" at J201 and at the MC4 bulkheads; HARNESS.md and install notes. Owner: Agent (silkscreen), Adi (install).
2. **Shorted D201 or shorted charger input: 12 A until sundown.** F201 at 120 % (opening time not on file), J201 at 120 % of its 10 A guideline (73 to 88 C at 45 C, under 105 C), fault-loop copper sized for 12 A (`bus_widths_v7.md`). A short DOWNSTREAM of D201 returns the Isc through Q201's body diode: about 13 W, Q201 likely fails (6.6 W with the series string: pre-existing). The PV input is lost in either case; the risk is local heat. Owner: Adi to accept, or add a part that opens at 12 A without opening on a 6.4 A2s surge (none found).
3. **The charger runs in its boost region on hot days.** No efficiency, loss or stability figure for a 12.8 V battery is on file. Bench test T1 (`calcs/pv_config.md` section 14) on the EVM or the first board before deployment; if it fails, wire the panels in series and refit the 54 V TVS and the 4b divider. Owner: Adi (bench).
4. **Panel datasheet still not on file** (R-002): every PV figure is the owner's round number. If the real cold Voc exceeds 30 V the 33 V TVS breaks the 1.1 rule. Owner: Adi.
5. **Tree cable and combiner** are outside the board and not on file: 11 A over 10 m of 14 AWG drops 2 V (11 %); 10 AWG for long runs (`pv_config.md` section 7). Owner: Adi.

## R-015  MEDIUM  Per-pack charge sense (D-044): stock, accuracy and the parts a reversed pack can hurt
1. **PAC1954T-E/4MX JLC stock is exactly 500** (C3687526, live lookup 3 Dec 2026). Five boards need five, but the pool can empty before the order. Fallback with a datasheet on file: four INA228 (0x41 to 0x44; +3 ICs, +3 bypass caps; C2887910 stock 679, also thin). Check stock again on the order day. Owner: Adi (order).
2. **The 2.44 % gain budget rests on an ASSUMED 1.0 % PAC1954 gain error over temperature** (datasheet: 0.5 % max at 25 C, 0.3 % typical over temperature, no maximum). If the real figure is larger the per-pack margin under 90 % shrinks by the difference. Bench: four paths against a reference meter at 3 A, cold and hot.
3. **Reversed A pack:** the A shunts carry the alternate fault branch (up to 251 A, 0.8 ms); U502 sees 1.26 V differential and a negative common mode, both over its absolute maximum, and the shunt's pulse rating is not on file. Firmware fails safe to 2.80 A on a dead monitor. Inside PLAN exception 5.
4. **Load-trip excursion and hung loop** (PLAN exception 11): bounded to about 0.25 s after a dish trip and 40 s after a hung loop; pack pulse-charge ratings not on file.

## R-016  HIGH  Series string on a long tree cable (D-045)
1. **No surge arrester is chosen.** The long cable through trees invites induced surge; the board TVS holds the charger under 85 V only to about 41 to 52 A. Requirements in `calcs/pv_cable.md` section 3 (PLAN exception 19). Owner: Adi.
2. **Label vs design:** "PV SERIES STRING, 60 V MAX" is above D201's lowest cold breakdown (57.9 V) and the ACOV maximum (53.45 V). A 60 V string would stop charging and might make D201 conduct at dawn.
3. **Charger gate-drive budget over on the worst stack** at 52 to 53.5 V (1.08 to 1.12 W against 1 W; typical inside): `bsc070n10ls5.md` concern 1. Bench: REGN current and BQ25756 temperature at a cold-dawn 52 V input.
4. Panel datasheet still not on file (R-002); cable geometry and length unknown (hot-plug bound uses 0.54 to 1.46 uH/m, ASSUMED).


## Updates 4 Dec 2026 (D-046 to D-060, after the five overnight audits)
- **R-011 (CRITICAL, OPEN):** now quantified in `calcs/pack_temp_energy.md` (D-058): with the box as modelled the A packs sit at about 40 to 68 C and may charge 1.5 to 2.8 h a day. D-050 stops this from blocking the docks. The fix is mechanical (A packs in their own shaded, vented space); the one-day sun test with a thermocouple on an A pack decides it. Owner: Adi / CAD session.
- **R-013 (CRITICAL, OPEN):** what exists: TP112 (CHG_BUS) + JP102 (charger off) + TP203 (PV) pads, STOP notes. No 60 V-string, common-negative charger with its manual on file. With D-050 a charger on TP112 reaches the A packs only through JP103 (DNP). Unchanged: owner to choose or to accept no fallback.
- **R-015 (MEDIUM):** U501 is INA237 (D-060, 10,688 in stock); PAC1954 still exactly 500, no drop-in in stock: check on the order day, consign if short.
- **R-016 (HIGH):** surge now two TVS (D-055) + arrester for common mode; line-to-line beyond about 77 A (85 C) can still exceed the charger's 85 V. An earth at the box for the arrester is not on file.
- **R-017 (HIGH, new):** shorted Q101 / stuck HIDRV1: the barrier (D-046) holds the packs and CHG_BUS, but the 35 V output polymers sit at the string voltage until the PV plug is pulled; while packs still accept, the string's Isc (ASSUMED 6 A) flows into the lowest packs (one LF-H up to 174 %). Firmware spreads it over the docks and alarms. PLAN exception 20.
- **R-018 (MEDIUM, new):** A-pack temperature gates (D-050) rest on an ASSUMED 10 k NTC beta (3380 / 3435, part not on file) and on a comparator VOL at 52 uA that is not tabled (assumed far under 0.3 V). Bench: trip points in a chamber, enable level with the comparator low.
- **R-019 (LOW, new):** TCA9517A (D-051): the unpowered off state is a feature bullet, no leakage figure at VCC = 0; VCCA-to-VCCB current with one side off not specified. Bench case 5 of `calcs/dawn_start.md`. TCA9617B is the drop-in with explicit wording.
- **R-020 (MEDIUM, new):** the Pi-hang case of PLAN exception 11 (one A pack up to 7.68 A for at most the 5 s watchdog) and the 5 s watchdog itself are unverified on a Pi 5.

## Updates 4 Dec 2026 (D-062 to D-067, solar audit `CRITIC/2026-12-04_solar_audit_pre_floorplan_handoff.md`)
- **R-016 (HIGH, reworded; owner: no earth):** common mode is now clamped on the board (D205 across Q201, D206 PV+ to GND; `calcs/pv_common_mode.md`). VAC to PGND under 85 V up to about 52 A at night / 140 A by day (25 C); line to line 98 A / 77 A (25 / 85 C). A negative common-mode surge puts VAC near -1 V, under its -0.3 V absolute minimum: residual. The arrester has no earth and no role towards the charger: optional. L1: the gate-drive budget is about 0.54 W (only the buck leg switches in buck mode, Table 6-1 p.21), not 1.08 to 1.12 W; the bench REGN measurement stays. The site surge level is NOT ON FILE.
- **R-020 (MEDIUM, widened by D-065):** the Pi-hang residual now also applies with ONE dock line high (7.66 A top, was 5.00 A) and with the A pair (6.18 A top into one A pack if the other A pack stops taking charge), until the 5 s watchdog.
- **R-021 (HIGH, new, audit C2):** a part on PV_POS / CHG_VIN that fails as a resistance (cracked capacitor, TVS failed partly short, polymer failed resistive, D206 after an over-rated surge) is fed by the string: up to about 198 W at the maximum-power point, 6 A into a dead short. F201 never opens on a 6 A source; nothing on the board switches the string off. Mitigations: soft-termination ceramics everywhere on the PV side (D-063); the PV isolator at the bulkhead (D-066); the firmware 'PV input heater check' alarm (ARCHITECTURE_V7). Not closed: no thermal fuse or PTC is usable at 6 A continuous without a calc and a part on file.
- **R-022 (LOW, new, audit L4):** a pack recovering from BMS cut-off (8 to 9.2 V) is above VBAT_LOWV (55 % x 13.5 V = 7.4 V) and gets fast charge at once (2.32 A max with no Pi; the per-path limit with it). The LF-H and PR-CU-R567 precharge requirements are NOT ON FILE: ask the pack vendor.
- **R-023 (MEDIUM, new, D-062):** D205 / D206 (Brightking 5.0SMDJ54A/TR13, C522700) have 164 at JLC, under the 500 of 16.1; two per board. Second sources by listing only (Liown C2990374, SETsafe C5279851), datasheets NOT ON FILE.
- **R-024 (MEDIUM, new, D-063):** the GCJ32DR72A225KA01L DC-bias curve is NOT ON FILE (a Taiyo 2.2 uF 100 V X7R curve is used as a proxy); JLC stock 792 against 45 needed for 5 boards.

## Updates 4 Dec 2026 (D-068 to D-072, critic `2026-12-04_critic_D062_D067.md`)
- **R-016 (HIGH):** negative common mode now clamped by D207 (bound model `calcs/pv_negative_cm.md`); the VAC pins still go beyond -0.3 V by up to about 1 V at 100 A, current-limited by R182. VF curves above 12 A (D207) and at all (5 kW TVS) NOT ON FILE.
- **R-020 (MEDIUM):** restated per pack in PLAN exception 11 (dock pack 232 % / 580 % of standard; A pack 222 % / 179 %); the 5 s watchdog needs the charge-loop process to be the kicker: bench.
- **R-023 (MEDIUM, narrowed):** only D206 uses the 164-stock 5.0SMDJ54A (D205 moved to the 2,936-stock bidirectional part, D-070); one per board.
- **R-025 (MEDIUM, new, D-068):** the BTG7016A DEN peak hold rests on the Pi pad charging 22 nF within the first CLS high pulse (drive strength NOT ON FILE: firmware sets the strongest drive and 50 % duty); bench scope of DEN through a start.
- **R-026 (LOW, new, D-068):** a short at U101 pin 9 itself still disables the hardware charge limit (bq25756.txt p.7 note 2); everything after R181 cannot. Bring-up resistance check on every board.
- **R-027 (LOW, new, D-069):** the 4 / 4 split and 2 mohm RAC_SNS put about a third of the input ripple through R101 (estimate); IAC accuracy and ACP - ACN ripple at 7.5 A: bench against the EVM.
- **R-028 (MEDIUM, new, critic M7):** the floating scheme needs the dish's DC minus isolated from its mount, or the mount isolated from earth: not on file; owner check (`state/BONDING_FLOATING_BOX.md`).

## Updates 4 Dec 2026 (D-073 to D-078, critic `2026-12-04_critic_D068_D072.md`)
- **R-026 (LOW, narrowed):** the no-firmware ceiling now survives one failure of any capacitor or FET on the ICHG network (rule scan); only a short at pin 9 itself or of R181 remains (bring-up check).
- **R-016 (HIGH):** VAC, ACP and ACN pins clamped at about -0.57 V at 100 A negative common mode (D-075): up to 0.27 V past their -0.3 V limit, small pin current; tolerance not in the datasheet.
- **R-029 (LOW, new):** the long-cable operating point relies on the charger's input-voltage loop (bandwidth not on file); passive damping is not practical (D-077); bench case 9.
- **R-020 (MEDIUM):** owner decision text D-078 written; not signed.

## Updates 6 Dec 2026 (D-082: wing pack = BatterySpace product 266, 16 A PCM)
- **Dock over-current band 10 to 10.7 A (HIGH, new).** The wing PCM trips above 16 A, not 7 A, so on each dock the 10 A fuse F401 / F431 is the only limiter. It holds 10.70 A at 45 C and 10.29 A at 70 C for ever. J401 / J431 is 12.5 A full and 10.0 A at the 80 % rule (`state/calcs/protection_coordination.md` C2-n FAIL, C2-45 / C2-70 PASS on full rating). A load a single dock can feed when the A packs are low (dish up to 6.7 A plus Pi / board 2.4 A = 9.1 A) is now held by nothing but the fuse. Options for the owner: a 7.5 A fuse on the docks only, or accept the band. No part changed (hard rule 6).
- **Wing pack NTC must be fitted by hand (MEDIUM; corrected 6 Dec, first written wrongly as "no temperature sensing").** The board already has a wing NTC input per dock: J402 / J432, a 47 k pull-up from PI_3V3, a 4.7 k series resistor, a BAS21 clamp and the ADC (`state/calcs/wing_ntc.md`). The NTC comes in through the dock's 2 NTC pins. Product 266 has no NTC of its own, so a 10 k bead is taped to each pack's top end face (enclosure: fits in the 9 mm lead room, 2-core lead in the dock-lead channel, no enclosure change). Open: the bead's part number and B value against wing_ntc.md, and a wing assembly step in the enclosure MANUFACTURING.md. Firmware stops charging outside 0 to 45 C.
- **Charge ceiling vs 6.6 A (MEDIUM, was vs 3.45 A).** The Pi register ceiling is 7.34 A into one dock (C11-Pi FAIL). This remains a firmware rule: set ICHG from the packs detected. The no-firmware ceiling of 3.32 A is under 6.6 A.
- **Calcs still on the old dock figures (LOW).** charge_sense.py (1.32 / 3.3 A), d062_calcs.py, low_voltage.py (8 V cut-off; the real 9.2 V is less severe), battery_side.py history. trace_widths.py still stops on U501 INA228 vs INA237 (audit E-7).
- **Product 266 data gaps (LOW).** PCM trip delay and tolerance, short-circuit threshold, internal resistance: NOT ON FILE (`state/datasheets/batteryspace_266.md`).
- **6 Dec update:** dock band 10 to 10.7 A ACCEPTED by the owner (D-082, relayed): keep the 10 A fuse. Wing NTC bead: on hold until Adi answers the corrected question.
- **6 Dec, after critic D-082 (supersedes the dock-band line above):** the wing PCM trips at 90 to 110 A (16 A is its continuous rating). CRITICAL C1: below 90 A nothing protects the wing side of the dock (leads, connector, the live target pads of an undocked wing). The dock band runs to 12.6 to 13.1 A before the fuse is guaranteed to open, not 10.7 A. The owner's "keep 10 A" was answered on the understated band and is re-asked. Fix candidates: an inline fuse at the pack inside each wing; a smaller dock fuse that still carries the 7.4 A design load. See AUDITS 6 Dec critic table.
