# Critic report: intent netlist after V4 pack isolation, B13 / B16 removal, B08 values, rule tables and R23 (HEAD 3644f26, branch overnight/2026-12-01), 2 Dec 2026

**Verdict: NOT FIT to be drawn as a schematic. Findings: 0 critical, 9 high, 7 medium, 6 low.**

The pin-level wiring of the twelve ideal diodes is correct against both datasheets and I found no pack-to-pack path with every part healthy, in any firmware state. That is the only part of the owner requirement the netlist meets. "The charger charges all four packs" is not met in five named states (section 2). Nothing downstream of the netlist was re-derived for the new circuit. The new rule R23 misses 7 of my 11 isolation faults.

Scope read: `git diff 369e7c0..HEAD` for every file in the brief; `B03_hub.yaml` in full; `B04_ports.yaml` port 1 half and nets; `B01_charger.yaml`, `B08_mcu.yaml`, `B14_audiomoth.yaml`, `_shared.yaml` diffs; `pack_isolation_a2.md` sections 1 to 5; `DECISIONS.md` D-025 to D-028; `requirements.json` (22 rows); `rules.yaml` pack_isolation table and both versions of the file; `intent_rules.py` R1, R23, main; both stored check outputs; `overnight/STATE.md` rule list; `CRITIC/2026-12-02_pack_isolation_a2.md` H1 to H7; ground truth sections 6 to 9 and 12. Datasheet text at the page: LM74700-Q1 SNOSD17G p.3, p.5; LM74502 SNOSDE5A p.3, p.4; NTMFS5C670NL p.1, p.2; SMDJ tables; BQ25756 SLUSEN5A text search; Pico 2 datasheet text line 599.

## 1. Grades

| Criterion | Grade | Evidence |
|---|---|---|
| Readability | MINOR | Three identical cells per pack, one FET and one controller part number in 12 positions. Against it: block `status` fields are single strings of 2,000+ characters (B03 line 9, B01 line 9); TP112 `role` opens with a STOP paragraph; stale notes (L1); node names PK_A1 / PK_A2 against P1_PK / P2_PK |
| Correctness | SEVERE | Wiring correct (section 4). Function not: H1, H2, H4, H5, H6. No calc re-derived (H7) |
| Placement | SEVERE | 94 new placements (a2 1.6), 12 DFN-5 that each need copper for heat, 7 strip-link footprints, a second header and fuse holder, three long buses. No module packed. The base floorplan already fails inside the frozen envelope (`out/V6_D94_check.txt`, earlier critic H6). `state/floorplan.md` has no mention of CHG_BUS (H8) |
| Layer count | SEVERE | `state/calcs/layer_count.md`: 0 mentions of CHG_BUS, PK_A1, LM74700 (grep). BAT_BANK 15 A, CHG_BUS 8.5 A, four pack nodes 7 to 10 A and twelve heat-spreading pours now compete on a 4-layer stack. Not shown either way; PLC-005 cannot be approved on the file as it is |
| Field survival | SEVERE | H1 (dead wing stays dead), H2 (charger on an empty rail, unproven), H3 (one silent FET fault ends the guarantee), H4 (no per-pack current limit), H5 (one NTC for four packs), H6 (176 to 216 C body diode) |
| Reuse | MINOR | The cell is repeatable as one sheet used four times. Against it: stage 2 is a text copy with stage-1 figures "NOT re-derived" (B03 line 98); PK_A1 is in `_shared.yaml`, the other three pack nodes are local; reference numbering differs per block (Q305-307, Q403-405, U405-407) |

## 2. Is the owner requirement (D-026 item 2, D-028 item 1) met by the netlist as written?

**"No pack can charge another pack": met only for a fault-free default build.** Independent check: every exit from a pack node is a discharge diode to BAT_BANK or the charge diode's cathode; nothing fitted leads from BAT_BANK or CHG_BUS back into a pack node except against a diode (`out` of my walk and R23 agree: 12 ordered pairs, no path). Not met in these states:

1. One diode FET shorted drain to source, or one gate held high (12 FETs, 8 of them discharge diodes). Silent on both A packs: no per-pack sense exists (H3).
2. Fallback level A (JP103) or level B (JP104 + JP302 / JP322 / JP401 / JP431) fitted. Level A is also where the external-charger fallback leads if that charger must see a battery (TP112 note, B01).
3. For up to 0.75 us at a fast reversal: the LM74700 turns off at -17 to -2 mV (p.6). Across a pair of 6.1 mohm FETs that is up to 5.6 A of reverse current until the comparator acts [calc: 17 mV / 3.05 mohm]. Microcoulombs. PWR-035's pass line ("below the FET leakage figure") does not allow for it (L3).
4. Leakage: IDSS 10 uA at 25 C, 250 uA at 125 C maximum per FET at 60 V (NTMFS5C670NL p.2). No acceptance figure exists.

**"The solar charger charges all four packs": NOT met as written.** States in which it fails:

1. A dock pack whose protection has cut off: never recharged (H1).
2. No firmware: the dock ports stay off (latch default, by design), so only A1 and A2 are charged (M6).
3. The charger does not start or does not hold a rail with no battery on it: unproven, daily condition (H2).
4. NTC of pack A1 open, or A1 outside 0 to 45 C: charging stops for all four. A2 and both docks have no hardware temperature gate (H5).
5. One charge-diode gate drive open: that pack charges through a body diode at 176 to 216 C on the datasheet maximum (H6).

**"A nearly flat pack and a fresh pack work on the bus together": met for discharge** (the fresh pack carries the load, the flat pack's diodes block). **For charge it is met only while firmware holds the charge current at one pack's limit** (H4): the lowest pack takes the whole charger current.

## 3. Findings

### HIGH

**H1. A dock pack in protection cut-off cannot be recharged. PWR-036 fails for two of four packs.**
Evidence: `intent_netlist.yaml` P1_PORT = [Q402.D, D401.1, J401.2, R412.1, TP401.1, D403.K, U401.5, C401.2, C402.1]: the LM74502 supply pin (5, VS: SNOSDE5A Table 5-1 p.3, checked) is on the wing side. No part bridges P1_SH to P1_PORT except Q401 / Q402. The A stages have a bypass (Q303 / R303, Q323 / R323); the docks have none. `port_switch.md` line 370 (cited by the earlier critic): a pack in cut-off reads 0 V. PWR-036 text: "including recovery of a pack from its protection cut-off". Earlier critic H4 raised this on the proposal; the netlist was applied unchanged.
Why it matters: this is the owner's own case ("a battery close to death"). After a dark week both wings stay dead until someone swaps them.
Settles it: a costed bypass per port with its reversed-wing analysis, or a written field limit signed by the owner; `port_switch.md` re-run either way (R12 Q401.D = U401.5 is failing on purpose until then).

**H2. The whole circuit depends on the BQ25756 running on a rail with no battery. No datasheet statement, no bench result, and the rail has 138 to 231 uF where TI's own no-battery recipe uses 2000 uF.**
Evidence: CHG_BAT / CHG_BUS carry SRN and FB (B01 nets); every pack is behind a charge diode. BQ25756 text search: no "no battery" behaviour, no trickle current value (`refs/datasheets/txt/bq25756.txt` lines 1531 to 1660). EVM guide SLUUCT7D p.9 (`bq25756evm.md`): 2000 uF when testing without a battery. Web search, 2 Dec (pages return HTTP 403, so NOT VERIFIED at source, search summary only): TI E2E threads "bq25756 operation without a connected battery" (1494285), "bq25756 startup without battery" (1451199), FAQ 1357460: charge / recharge oscillation with no battery, EN_TERM = 0 and EN_PFM = 0 advised, one report of no start. Both register bits need firmware; the default has termination on (a2 5.1). Earlier critic H3: 80,000 to 90,000 restarts in a 12 h day with firmware down.
Why it matters: if the charger will not start at dawn with every pack below the rail, nothing recovers. The fallback is JP103, which breaks D-026.
Settles it: a2 5.3 steps 1 to 7 on a BQ25756EVM before any capture. The EVM is a purchase: owner's decision.

**H3. The guarantee ends at one silent part fault, there is no detection for the A packs, and the reason given for not adding any ("no MCU pin is free") is no longer true.**
Evidence: a2 1.2: "No firmware line: no MCU pin is free (`two_pack_a.md` 3.3)". HEAD B08: SPARE_GPIO27, 28, 29, 32 and SPARE_GPIO46 / ADC6, SPARE_GPIO47 / ADC7 are test pads (TP807 to TP812; pin numbers 28, 36, 37, 40, 57, 58 checked against `rp2350b.md` lines 66 to 96). PK_A1 and PK_A2 have no voltage sense (a2 1.1 last sentence). D-028 item 3a ("not doubled, detection by firmware") is the agent's pick, not the owner's answer, and firmware has nothing to detect with on the A packs. Earlier critic H1 unchanged.
Why it matters: "not ABLE" becomes "able, unlimited, unnoticed" for the rest of a deployment after one FET fails short; an overheated FET fails short (H6).
Settles it: the owner's answer to "must it hold with one failed part"; if detection is wanted, the two freed ADC pins are the obvious input to evaluate. Production test: a reverse-block test of every position, not only T13.

**H4. No hardware limit on charge current per pack. The lowest pack takes all of it; the 8 A state is 2.4 times the per-pack figure the calc uses; that state's default-off already fails R2.**
Evidence: CHG_BUS feeds four charge diodes in OR; the one on the lowest pack conducts alone until the others are within I x R. `intent_rules_v4b.txt`: "charge current ceiling, Q106 on: nominal 8.03 A, worst case 7.633 to 8.436 A"; "FAIL R2 enable net CHG_ICHG_HI: 0.56 V with the RP2350 E9 pad leak ... over the 0.5 V off level". a2 2.1 row "Dc, 8 A state into one pack: 8.44 A (firmware error or one pack left)"; a2 constant 3.45 A = LF-H maximum charge (pack datasheet NOT ON FILE, D-025). Before V4 the 8 A was shared by packs in parallel. FWH-002 ("charge current writable per number of connected packs") no longer describes a safe rule: the number of packs does not set the share.
Why it matters: one GPIO high, or a blank A2-stepping MCU with the pad leak, puts up to 8.4 A into one 3.45 A pack and 8.4 A through one charge diode (0.43 W on, 256 to 318 C on its body diode, a2 2.1).
Settles it: owner decision on whether the 8 A state survives V4; the pack's charge over-current protection figure from its datasheet; a firmware rule written against the two voltages firmware can read (charger ADC = lowest pack, INA228 = highest, loads on).

**H5. One NTC gates four packs. PWR-006 (severity CRITICAL in requirements.json) is not met for A2 and holds for the docks in firmware only.**
Evidence: CHG_TS_LEAD = [J101.1, R141.1, R140.1]; J101 is pack A1's lead. B01 and B03 status lines: "SECOND A PACK NTC INPUT NOT DESIGNED". Dock NTCs go to the ADS1115 (B04 lines 70 to 79, 215 to 219), not to TS. Sensor-open corner: TS open reads as a cold fault, so a broken A1 lead stops charging of all four packs.
Settles it: design of the second input (or an owner ruling that one sensor stands for both A packs in one box), and a decision on whether dock charging may rest on firmware for temperature.

**H6. A single open in a charge-diode gate drive puts the FET's body diode over 175 C at the board's own default current. Not doubled; agent's pick.**
Evidence: default ceiling 3.03 A nominal, 3.183 A worst (R4 note in `intent_rules_v4b.txt`). a2 2.1: 3.18 A gives 164 to 182 C on the typical curve; earlier critic H2 on VSD maximum 1.2 V (NTMFS5C670NL p.2, checked: 0.9 typ, 1.2 max): 176 C at 2.32 A, 216 C at 3.45 A. All on an ASSUMED 60 K/W. D-028 item 3a.
Settles it: owner's choice between a second charge diode per pack (20 parts) and acceptance with a per-board test; bench step 8 of a2 5.3 with a thermocouple.

**H7. Nothing behind the netlist was re-derived for V4. The bus is now fed by four sources and still typed and sized as the old shared bus.**
Evidence (grep count of CHG_BUS / PK_A1 / LM74700 in each file, all 0): `layer_count.md`, `idle_budget.md`, `derating.md`, `trace_widths.md`, `thermal.md`, `port_switch.md`, `battery_side.md`, `protection_coordination.md`, `charger_bq25756.md`, `low_voltage.md`, `floorplan.md`, `RISKS.md`. `_shared.yaml` line 9: "BAT_BANK and VBAT_SYS i = 15 A is the figure of the old shared bus ... NOT re-derived". Commit 41507eb message: "describes netlist at 369e7c0, V4 re-derivation owed". Sources into BAT_BANK now: F301 10 A + F321 10 A + two ports tripping at 10.72 A maximum (P1_SH note): about 41 A before any protection acts, against copper, R501, Q601 / Q602 and VLOAD typed 12 to 15 A. INT-005 ("one field-replaceable fuse on the main battery path") no longer describes the board. B03 C303 note still sizes inrush "into the 337 uF bus"; the stage now sees 1 uF plus about 40 uF behind a diode.
Settles it: re-run of each calc named, then PRT-020, REL-002, PWR-010 rows.

**H8. Placement and layer count are not shown and are unlikely as drawn.** Carried from the earlier critic H6; nothing new on file. The netlist adds 94 placements (88 fitted), a second Mini-Fit header and a through-hole fuse holder 8.4 to 15.0 mm tall (F321 note) to a floorplan that fails. `state/placement/defs/*.py` were being modified in the working tree by another worker during this review; I did not read them.
Settles it: one packed cell, one floorplan pass at Yb 94 with four of them and a CHG_BUS corridor, `layer_count.md` re-run.

**H9. R23, the check that gates the owner's core requirement, misses 7 of 11 seeded isolation faults, and two table edits switch it off without a FAIL.**
Evidence: section 5. Missed: a 0 ohm part from a diode gate to its charge pump (FET permanently on); 10 k from a charge-diode gate to BAT_BANK; a Schottky declared with pins [1, 2] between two pack nodes; a ferrite bead FB301 and a switch SW301 between two pack nodes; an IC with pins on two pack nodes; a controller GND pin on a pack node. No other rule fired on any of them except R9 "entry" on the IC. Cause in code: `intent_rules.py` line 1190 walks two-pin parts only if the reference matches `(R|JP|F|L)\d+`; line 1184 walks a diode only if its pins are named A / K; lines 1147 to 1157 require gate = GATE net but not that the net holds only those two pins; no rule names pin 2 of an LM74700. Table side: deleting pack P2 from `packs` leaves R23 silent on a 0 ohm P2_PK to PK_A1 link (R10 fired, R23 did not); adding BAT_BANK to `stop_nets` leaves R23 silent with Q302.D back on BAT_BANK.
Why it matters: "126 of 126 caught" and "12 ordered pairs, no path" will be read as proof of D-026. The 126 are the author's own seeds.
Settles it: walk every fitted two-pin part regardless of reference and pin naming; assert each gate, VCAP and EN net holds exactly its listed pins; a row for pin 2 = GND; the pack list tied to the battery connectors in `connectors`; `stop_nets` fixed in code.

### MEDIUM

**M1. The INA228 no longer sees charge current; SNS-001 and INT-002 cannot pass.** R501 is BAT_BANK to VBAT_SYS; charge reaches the packs through CHG_BUS (B01 TP112 note says so). The R15 row "battery bus from the charger output" is left failing, which is right. No state-of-charge count is possible for A1 / A2. With the loads off the INA228 bus voltage is the highest pack minus a body diode (a2 1.1). Needs an owner ruling on the two requirements, not a table edit.

**M2. B13 was cut on the agent's pick.** D-025 status: "Nothing is cut until Adi says so". D-028 item 3d: "agent's picks, NOT answered by Adi". 31 parts left with B13 (42 with B16; netlist 668 to 626) and 23 rule rows left with the two blocks. Files are kept in `state/intent/removed/`, so it is reversible. SNS-003, INT-006 and the "spare" in PRT-005 now have no hardware; `state/CAD_SYNC.md` has no D-028 line (grep), so the enclosure side still has an M8 bulkhead and spare-output openings with nothing behind them.

**M3. Left behind by the two removals.** `gpio_map.md` (6 hits), `idle_budget.md` (2), `i2c_map.md` (1) still carry SP1_EN / ENV_EN / U1602. Six pads (TP807 to TP812) float: their pull-downs R1304, R1314, R1602 and pull-up R1320 left with the blocks (B08 comment). On an A2-stepping RP2350 a floating pad with its input buffer on is the E9 leak case; firmware must disable the inputs. Not in any bring-up note.

**M4. No calc for the charge voltage at the pack.** FB senses CHG_BAT. The pack is behind JP101, a charge diode regulating at 13 to 29 mV (LM74700 p.6), the stage (2.69 mohm) and the fuse (7.59 mohm). R4 "charger absorb voltage" already fails its window at 14.10 V worst case and its expression has none of these.

**M5. B08 values: arithmetic correct, three items open.** Checked: Pico 2 text line 599 "R-C filter (201 ohm into 2.2 uF)"; corner 1 / (2 pi x 200 x 2.3 uF) = 346 Hz; 142 uA x 200 = 28 mV. Open: C822 has no part (R8 FAIL in the stored output); R802 REL-004 unanswered; C801 / C803 keep about 1.2 uF of the datasheet's "at least 4.7 uF" and the make-up by C818 is a placement rule that exists only in a note, not in any floorplan constraint file.

**M6. With no firmware only the A packs are charged.** Port latches default off (PRT-004, by design). D-028 says "the panels must charge ALL packs" without a firmware condition. State it to the owner.

**M7. Reversed A pack exception is still the agent's pick (D-028 item 3b), and its text omits U304 / U324.** LM74700 CATHODE to ANODE minimum -5 V (p.5, checked at line 250 of the text). Earlier critic H5: 5.3 to 7.5 V across the charge diode in the bound row. "Unplug the panel, wait 30 s" is a field procedure for non-engineers.

### LOW

**L1. Stale text in the blocks.** B03 C303 note: "57 % of 50 V" on a part valued 100 V, and "337 uF bus". Q302 / R303 roles say "bus side" / "from the bus" for what is now PK_A1. B04 lines 37, 231: "bus end" of the shunt. B14 line 66: "wire-ORed with U1601"; B14 lines 17, 48 to 50 and B17 lines 23, 55 justify connector circuit counts by the removed env header J1601.
**L2. Shared-net asymmetry.** PK_A1 is in `_shared.yaml`; PK_A2, P1_PK, P2_PK are block-local.
**L3. PWR-035 has no numeric pass line** for leakage or for the sub-microsecond reverse pulse (section 2).
**L4. C305 / C325: 47 nF 100 V 0603, no part on file.** C309 and the other 50 V parts on 26 V nets are at 52 % (counted, not failed, in R6).
**L5. No probe point on CHG_BUS** other than the unpopulated landing holes TP112; no pad on any diode gate (by design). REL-012.
**L6. A flat pack that is doing nothing still feeds two enabled controllers** (80 / 130 uA each, p.6) whenever the loads are on. Not in `idle_budget.md`.

## 4. What I verified and found correct

- LM74700QDBVRQ1 pins 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE (SNOSD17G Table 5-1, text lines 167 to 178). All 12 controllers in `intent_netlist.yaml`: pin 6 and FET source on the listed anode net, pin 4 and drain on the cathode net, pin 5 and gate alone on one net, 0.47 uF from pin 1 to pin 6, pin 2 on GND, pin 3 through one 10 k to VLOAD (discharge) or CHG_BUS (charge), nothing DNP (my script, 12 of 12).
- EN above a 0 V anode is inside the rating: "EN to GND, V(ANODE) <= 0 V: V(ANODE) to 65 + V(ANODE)" (p.5, text line 245).
- NTMFS5C670NL: 60 V, VGS +/-20 V, 6.1 mohm max at 10 V, CISS 1400 pF (0.47 uF is over 10 x), IDM 440 A (p.1, p.2). SMDJ15CA: 15.0 V stand-off, 16.70 to 18.50 V, 24.4 V at 123 A, 2 uA (both makers' tables).
- LM74502 pins 1 EN/UVLO, 2 GND, 3 N.C, 4 VCAP, 5 VS, 6 GATE (Table 5-1); SRC limit "V(VS)" for VS > 0 (p.4, text line 181).
- Stage 2 is an exact reference + 20 copy of stage 1 in pins, parts and values (script; D301, TP302, TP305 have no copy, by intent).
- Built `intent_netlist.yaml` equals the block files (0 nets, 0 parts differ). `intent_check.py`: PASS.
- `overnight/checks/intent_rules_v4b.txt` and `intent_seed_faults_v4b.txt` reproduce byte for byte (0.9 s and 5 min 17 s).
- STATE.md "Rule changes for Adi to review (2 Dec, V4)": complete against my own flattening diff of `rules.yaml` at 369e7c0 and HEAD. Every removed row names only B13 / B16 parts. No changed row lowers a limit. The `sense_pairs` INA228 change is a polarity anchor only (R1 code lines 362 to 370). The two `rail_sources` `via` lists were widened because the path changed; the rows still need the fuse and stage FETs. `accepted_open` is unchanged and empty. The five rows left failing are left failing. `intent_rules.py` diff: additions only.
- B13 / B16: no pin of a removed part remains on any net; AUX_FLT_N keeps its one pull-up R1403; bus A pull-ups are untouched.

## 5. Checks of the checkers (scratch copy, repo untouched)

20 runs of `intent_rules.py --dir <copy>`; a fault counts as caught only if a new FAIL line addresses it.

| Seed | Result |
|---|---|
| 0R from Q305 gate to its VCAP net | MISSED (no new line) |
| 10 k from Q307 gate to BAT_BANK | MISSED |
| Schottky with pins [1, 2] PK_A2 to PK_A1 | MISSED |
| Ferrite bead FB301 PK_A1 to PK_A2 | MISSED |
| Switch SW301 PK_A1 to PK_A2 | MISSED |
| IC U390 with pins on PK_A1 and PK_A2 | MISSED by R23 (R9 "no supply pins listed" only; a stated limit) |
| U304 pin 2 (GND) on PK_A1 | MISSED |
| Extra 10 k from a discharge-diode EN to +3V3_AON | MISSED (not an isolation fault; night current) |
| R314.1 on +3V3_AON instead of VLOAD | caught, R12 |
| 0R across Q305 | caught, R23 x 3 + R10 |
| 100 k PK_A1 to PK_A2 | caught, R23 x 2 |
| 0R VLOAD to PK_A1 | caught, R23 x 3 + R10 |
| 0R P2_PK to PK_A1 | caught, R23 x 2 + R10 |
| same, pack P2 deleted from rules `packs` | R23 silent (R10 only) |
| Q302.D back on BAT_BANK | caught, R23 x 3 + R17 |
| same, BAT_BANK added to rules `stop_nets` | R23 silent (R17 only) |
| Q307 row deleted from `ideal_diodes` | caught, R23 |
| `pack_isolation` table deleted | caught, R23 entry |
| U303 GATE moved to the other FET's gate net | caught, R12 + R23 + single-pin error |
| J321.3 on BATA1_P | caught, R5 + R15 + R23 |

## 6. What I could not verify

- BQ25756 behaviour with no battery on the rail (E2E pages: HTTP 403).
- LF-H and PR-CU-R567 pack data: charge limit, protection thresholds and timing, internal resistance, terminal voltage in cut-off. Not on file.
- Any thermal figure: all rest on an ASSUMED 60 K/W.
- Two LM74700 regulating one node in parallel: no vendor figure.
- B04 port 2 half was checked by script (isomorphic nets), not read line by line.
- The a2 reversed-pack time-step model: not re-run by me (the earlier critic did).
- Placement files: changing under another worker during the review.
- JLC stock of any part: not queried today.

## 7. What must change before this can be drawn, in priority order

1. Bench: BQ25756EVM, a2 5.3 steps 1 to 7 (H2). Nothing else matters if this fails.
2. Owner rulings, in his words: single-fault tolerance (H3); second charge diode (H6); 8 A state (H4); dock recovery (H1); B13 (M2); the reversed-pack procedure (M7); charging with no firmware (M6).
3. Dock recovery path or a signed limit; `port_switch.md` re-run for VS on the port (H1).
4. Second NTC input, and the rule for dock temperature (H5).
5. Per-pack current rule and what firmware reads to apply it; pack datasheets on file (H4).
6. Re-run: protection coordination, trace widths, derating, thermal, idle budget, battery_side, low_voltage, layer count (H7).
7. One packed isolation cell and a floorplan that passes with four (H8).
8. R23 and table guards extended, seeds added (H9).
9. Requirements SNS-001, INT-002, INT-005, FWH-002, SNS-003, INT-006 put to the owner (M1, M2).
10. Text clean-up and the open parts C822, C305 / C325 (L1, L4, M5).

## 8. Scores

| Item | Score | One line |
|---|---|---|
| Electrical correctness | 5 | Pins and values right; function gaps in charging and nothing re-derived |
| Protection and safety | 3 | One silent fault ends isolation; no per-pack current or temperature limit; 41 A of sources on a 15 A bus |
| Thermal | 2 | Every figure rests on an assumed 60 K/W; one open gate drive is over 175 C |
| Manufacturability | 4 | One FET, one controller, all with LCSC numbers; 94 placements with no layout and two unchosen parts |
| Testability and bring-up | 5 | EN pads and pack-node pads present; no CHG_BUS probe pad, no reverse-block test defined |
| Documentation and traceability | 6 | Honest status lines and a complete rule-change list; stale notes, unreadable status strings |
| Schedule realism | 2 | Gate 1 was today; a bench afternoon, seven rulings, eight calcs and a floorplan stand before capture |

Sources for outside facts: TI SNOSD17G (LM74700-Q1), SNOSDE5A (LM74502), SLUSEN5A (BQ25756), SLUUCT7D (BQ25756EVM), onsemi NTMFS5C670NL, all on file under `refs/datasheets/`. Web search results, not opened (403): https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1494285/bq25756-operation-without-a-connected-battery ; https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1451199/bq25756-startup-without-battery ; https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1357460/faq-bq2575x-faq-page
