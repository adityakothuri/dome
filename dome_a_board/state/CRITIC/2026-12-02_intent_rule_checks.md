# Critic report: automated checks on the intent netlist (`intent_lib.py`, `intent_check.py`, `intent_rules.py`, `intent_seed_faults.py`, `state/intent/rules.yaml`), 2 Dec 2026

**Verdict: NOT FIT as a gate a reviewer can trust on the intent netlist, and not usable on a schematic netlist as written. Findings: 0 critical, 6 high, 7 medium, 5 low.**
The change closes the three faults the last review seeded and stops the write-on-failure. It does not make a gate. Of 37 faults I seeded, 7 were caught (one by a crash, one by coincidence) and 30 passed, among them a reversed battery header, a reversed PV header, 5 V on a Pi GPIO, a 22 V always-on rail and a 46 V Pi rail set-point. The checks never read `state/intent_netlist.yaml`, and at HEAD that file is a different design from the block files.

Scope read: the five files of the change; `git diff main -- scripts/intent_check.py`; `overnight/checks/intent_rules_loop1.txt`, `intent_seed_faults.txt`; ground truth sections 6, 7, 8, 12, 16.1, 18, 20; `state/CRITIC/2026-12-01_whole_design.md` M2, M6, M11, L1; `B01`, `B02`, `B03` in full, the other blocks by query; `_shared.yaml`; `calcs/i2c_map.md`, `calcs/charger_bq25756.md` (set-point tables); datasheet notes and PDF pages listed under "verified". Not read: `PROGRESS.md`. Not touched: `state/calcs/pack_isolation_a1.md`.

Review base: scripts and `rules.yaml` at commit a76593e (unchanged since). The tree moved under the review: commits 5c4e44c (B04 notes) and 9f6831b (B12 rewritten, boost removed) landed while I worked. My seeded faults ran on a snapshot of the block files at 5c4e44c. Seeds S02 and S05d use B12 parts that 9f6831b has since removed or renumbered.

## Findings

### H1. The connector rule covers 2 of 17 connectors. Reversed battery, PV, Pi and Starlink headers all pass.
Evidence: `state/intent/rules.yaml` lines 36 to 38 list J401 and J431 only. Seeds on a scratch copy:
- S05a J301 circuits 1 and 3 swapped (battery A reversed at the header): no new line, `intent_check` PASS.
- S05b J201 circuits 1 and 3 swapped (PV reversed): missed.
- S05c J1001 circuit 13 (+5V_PI) swapped with circuit 11 (PI_ID_SC): missed. That is 5 V on Pi GPIO1.
- S05d J1201 circuits 1 and 2 swapped: missed.
The note-text half of R5 (`intent_rules.py` lines 157 to 162) only matches the words "pin N = " followed by "gnd" or "port +". J301 and J201 write "circuit 1 = PV-", "Circuit 1 (board side) = pack -"; the regular expression never fires on them.
Why it matters: every harness is built from these pin tables. Critic checklist items 8 and 12 (reverse polarity, no 5 V on a 3.3 V GPIO) rest on them. The two connectors that are covered are the two the last review happened to seed.
What settles it: one expected net per pin for every connector in `rules.yaml`, sourced from `connectors.md` and the harness table, not from the block file; a rule that fails any connector that is not listed.

### H2. The set-point rule covers 3 set-points of the charger and checks values only, not where the resistors are connected.
Evidence: `rules.yaml` lines 27 to 33: charge voltage hold, absorb, and the 8 A current ceiling. Seeds:
- S07a Pi buck FB bottom R1003 10.0 k to 1.00 k: missed. 0.6 V x (1 + 76 k / 1 k) = 46 V asked of a 5 V rail [calc from the block's own divider and its 5.160 V set-point].
- S07b always-on buck FB bottom R704 204 k to 20.4 k: missed. 3.3 V x (1 + 357/20.4) / (1 + 357/204) = 22 V asked of the 3.3 V rail [calc].
- S07c charger ACOV bottom R109 24.6 k to 2.46 k: missed. Input over-voltage trip leaves the 53 V region by a factor of about 10.
- S11 battery sense shunt R102 5 mohm to 50 mohm: missed. KICHG = 50 A x kohm holds only for 5 mohm (bq25756.pdf p.24 line "use a 5-mΩ RBAT_SNS", p.62 "fixed at 5mΩ").
- S17 absorb leg R112 wired to FBG instead of FB, values untouched: missed. R4 computes from values (`intent_rules.py` lines 130 to 146) and never asks which nets the resistors sit on.
- S23 U101 FB and FBG pins swapped: missed.
Not covered at all: ILIM (R117), FSW (R118), TS divider (R119, R120), ACUV / ACOV (R107 to R109), LM5163 FB and UVLO, TPS56837 FB, LM74910 UVLO and ILIM, TPS1663 ILIM, TPS2553 ILIM, port trip thresholds.
Why it matters: "wrong FB divider value" is one of the ten faults ground truth 20.5 names. It is caught on one divider of at least four. The two uncovered regulators feed the MCU and the Pi.
What settles it: one entry per programmed threshold on the board with the equation and page; each entry also names the nets its resistors must join.

### H3. The checks do not read the artifact that is approved and later diffed. At HEAD it is a different design from the block files, and nothing reports that.
Evidence:
- `intent_rules.py` line 37 and `intent_check.py` line 27 call `load()`, which reads `state/intent/B*.yaml` only. No script opens `state/intent_netlist.yaml` except to overwrite it (`intent_check.py` line 35).
- At HEAD 9f6831b I rebuilt in memory and compared: block files give 526 components and 273 nets; stored `state/intent_netlist.yaml` has 571 components and 292 nets; 47 references exist only in the stored file (U1202, the removed boost, is one), 2 only in the blocks. `intent_check.py --check` on the same tree: `RESULT: PASS`. The divergence began at 5c4e44c (two J401 / J431 notes).
- `GATE1_SUMMARY.md` line 13 offers `state/intent_netlist.yaml` for sign-off with "Check: `scripts/intent_check.py` PASS".
- No loader for a KiCad netlist exists; `scripts/netlist_diff.py` (ground truth section 6 item 2) does not exist. R2, R3, R6, R7 and R8 depend on `dnp`, free-text `value`, `role`, `note` and the per-net `v` field, which exist only in the block YAML.
- The default run of `intent_check.py` still writes the stored netlist when the check passes. That half of L1 is open. After Gate 1 this run would rewrite an approved file with no DECISIONS entry (hard rule 3).
Why it matters: the brief for this change is a gate "on the intent netlist now and on the schematic netlist later". Now, the gate passes while the netlist on disk is stale. Later, it has no input path.
What settles it: a mode that fails when the stored netlist differs from a rebuild; the build moved out of the checker into a separate, deliberate command; the rules written against one neutral netlist structure with two loaders (block files, `kicad-cli` netlist export) and the seeded faults run through both.

### H4. The logic-level rule and the capacitor rule take the voltage from a number the author typed on the net. Neither follows a resistor or a pin to the rail it is tied to.
Evidence: `intent_rules.py` line 192 `vmax = nets[R["logic_rail"]]["v"]`, line 194 `d["v"] > vmax`; line 178 `v = nets[other[0]].get("v")`. Seeds:
- S21 CHG_INT_N pull-up R123 returned to +5V_PI instead of +3V3_AON: missed. 5.3 V on RP2350 pad U801 through 10 k.
- S04b a second pull-up from I2C_A_SDA to +5V_PI: missed by R3 (it counts pull-ups to the named rail only, line 104) and by R7.
- S05c 5 V on a Pi GPIO: missed. R7 looks at nets holding a U801 pin only; the Pi's pins on J1001 and every other 3.3 V part are outside it.
- S27 PV_POS declared 48 V instead of 87.1 V in `_shared.yaml`: no line; five R6 failures disappear.
The script's own seed 13 edits the `v` field of LOAD_EN to 5.3. That proves the rule can read the field. It does not prove the rule can find 5 V on a 3.3 V pad.
Why it matters: ground truth 20.4 asks "no 3.3 V GPIO on a 5 V net". As built, the check finds only a contradiction between two numbers in the same file set.
What settles it: per-rail voltages in `rules.yaml` with a source; R7 walks from every 3.3 V pad (MCU, Pi header circuits, I2C devices) through resistors, links and switches to the rails it can reach; R6 takes operating points from a table sourced in the calcs.

### H5. The enable rule checks a net name and the presence of any resistor to GND. It does not check enable pins, values, or a pull-up that defeats the pull-down.
Evidence: `intent_rules.py` lines 86 to 99: nets ending `_EN` or `_ARM` that hold a U801 pin, plus three listed; pass = one fitted resistor with its other pin on GND. Seeds:
- S18 force-on resistor R602 (1 k) wired from LOAD_EN straight to +3V3_AON, R601 still fitted: missed. LOAD_EN sits at 3.47 x 4.7 / 5.7 = 2.86 V [calc], above the LM74502 1.32 V maximum rising threshold (`lm74502.md` line 95, p.5): every load ON with a blank MCU.
- S09 R601 4.7 k to 470 k: missed. The block's own limit is 8.2 k (R601 note, RP2350 erratum E9).
- S06a battery-stage EN/UVLO pull-down R309 not fitted: missed (HUB_RB_ENF carries no MCU pin).
- S06b port 1 EN/UVLO bottom resistor R407 not fitted: missed.
- S26 BQ25756 CE strap R122 not fitted with R121 already DNP: missed. bq25756.pdf pin 7: must be pulled high or low, not left floating.
- S02 pull-down moved to the IC side of a series resistor: caught.
The rule also cannot tell an active-low enable from an active-high one, and for PORT1_EN / PORT2_EN it checks the D input of a flip-flop, not the state of the switch.
Why it matters: "every load OFF until the MCU acts" is ground truth 1.5 and critic item 4. The rule passes a board whose loads are on by default.
What settles it: list every enable pin (IC reference and pin) in `rules.yaml` with its active level, datasheet threshold and page; compute the DC level on the pin with the MCU pad high-impedance from all fitted resistors on the net and require it below the falling threshold; cap the pull-down value.

### H6. "14 of 14 caught" is not the seeded-fault test of ground truth 20.5, and the result does not generalise.
Evidence:
- `intent_seed_faults.py` lines 49 to 64: each of the 14 faults is the mirror of one entry in `rules.yaml` or one rule in the script. Seed 11 changes the word "0x52" in a role string; no address strap is touched. Seed 9 is caught by a structural error, not by R2.
- My run: 37 faults, 7 caught, 30 missed (table below). Of the ten faults 20.5 names, on the intent netlist: swap two BQ25756 pins is caught for the two sense pairs only (S12 SCL/SDA, S13 HIDRV1/LODRV1, S23 FB/FBG missed); remove a decoupling cap is missed (S15); I2C address collision by strap is missed (S08: INA228 A1 to VS gives 0x44, the SHT40's address, ina228.pdf p.19); flip a connector is caught on 2 of 17; wrong FB value on 1 divider; part below its voltage on grounded capacitors only.
- 20.5: "If any fault is missed, fix the audit suite and re-run all 10."
- The script counts a fault as caught when any new FAIL or ERROR line appears. It does not check which rule fired. S01 (Q101 drain/source swap) shows why that matters: caught, with the message "ACN reaches the CHG_VIN end ... expected the end that holds Q101.D", because the swapped pin is the rule's own anchor. The same swap on Q102 (S01b) and Q301 (S01c) passes.
Why it matters: `overnight/STATE.md` line 26 marks the item DONE on this number.
What settles it: seeds written by someone other than the rule author, drawn from the 20.5 list and from this table; each seed states the rule expected to fire; the suite re-run in full after every rule change.

### M1. I2C rule: one bus of four, pull-ups counted to one rail only, addresses checked against prose.
Evidence: `rules.yaml` lines 41 to 47 define `bus_A`. Not defined: PI_ID_SD / PI_ID_SC (R1101, R1102), I2C_PI_SDA / SCL (R1011, R1012), PI_SDA / PI_SCL (no pull-up on board by intent), ENV_SDA / ENV_SCL (R1606, R1609). The collision test (lines 113 to 118) compares entries of `rules.yaml` with each other; the netlist side is a search for "0x.." in `role` and `note`. Address pins are not decoded: S08 missed. Pull-up value not checked: S25 (R809 10 k to 100 R, 34.7 mA into a 3 mA output) missed. SDA / SCL swapped at a device: S12 missed (line 111 asks only that the device touches both lines). Devices are recognised by a reference starting with "U" (line 107); a sensor on a connector is invisible.
What settles it: every bus listed; strap pins and their address table per device; allowed pull-up range; SDA and SCL pin numbers per device.

### M2. The derating rule is a capacitor-voltage rule with holes; ground truth 20.4 asks for every part.
Evidence: `intent_rules.py` lines 164 to 189.
- Capacitors with neither pin on GND are skipped: 21 on the real tree (bootstrap, charge-pump, differential filter, feed-forward). S20 (C118 25 V to 4 V on a 5.2 V bootstrap) missed.
- The 50 % limit applies only if the value string contains X7R, X5R, X7S, X6S, C0G or NP0 (line 183). S19: C502 written "0.1 uF 6.3 V 0402" on 3.47 V (55 %) passes at the 80 % limit. C1218 "100 pF 0603" is in that class today.
- DNP capacitors are skipped (C132, C133, C136 are 100 V parts on 87.1 V nets).
- No polarity check on polymer parts: S10 (C127 reversed) missed.
- No DC-bias derating (16.1 "after DC-bias derating"). No FETs, diodes, TVS, resistors, inductors, fuses, connectors, no current, no temperature. Example the rule cannot report: Q101 to Q104 are 100 V parts on nets declared 87.1 V and 92.3 V; D101's own note says "87 %".
What settles it: the derating script of 20.4 as its own tool, driven by a part-rating table with datasheet pages and an operating-point table from the calcs.

### M3. The gate is red on the real tree and has no way to hold a baseline, so its exit code carries no information.
Evidence: `intent_rules.py` exits 1 with 49 failures at a76593e, 45 at 5c4e44c, 44 at 9f6831b. A new failure changes the count, not the exit code. No baseline or accepted-findings file exists. `overnight/checks/intent_rules_loop1.txt` (49) is already stale.
Why it matters: a check that always fails gets ignored, and a new R1 failure hides among 39 R6 lines.
What settles it: an accepted-open-findings file where each entry names a DECISIONS or RISKS ID and an owner; exit 1 on anything not in it and on any entry that no longer fires. Not a waiver of the findings: they stay open and listed.

### M4. Two R4 windows pass values that the cited requirement does not allow once tolerance is counted.
Evidence:
- Absorb: `rules.yaml` line 30, window 14.2 to 14.4, source PWR-002. `requirements.json` PWR-002: "14.2 to 14.4 V ±0.5%". Rule output: 14.205, "ok". `calcs/charger_bq25756.md` line 28: worst case 14.109 to 14.316 V. I recomputed the nominal: 1.536 x (1 + 249 k / (32.0 k || 523 k + 33)) = 14.205 V. With RFBG at its 55 ohm maximum (bq25756.pdf p.8) the nominal is 14.196 V [calc].
- Current ceiling: `rules.yaml` line 32, window 7.5 to 8.5 A, source "PWR-003 (8 A hard ceiling)". Rule output 8.030, "ok". KICHG is 48 / 50 / 52 (p.8); the calc's own row gives 7.63 / 8.03 / 8.44 A (line 45).
Why it matters: the rule prints "ok" on a number 5 mV inside a limit whose tolerance band is 200 mV wide, and on a ceiling that is above the figure the requirement states. A reader takes "ok" as PWR-002 and PWR-003 met.
What settles it: R4 computes min and max from the datasheet spread and the resistor tolerance in the value string and tests those; the owner states whether "8 A hard ceiling" means nominal or worst case.

### M5. No rule looks at the orientation of any FET, diode, TVS or polarised part.
Evidence: S01b (Q102 D/S), S01c (Q301 D/S), S14 (battery TVS D301 reversed: a forward diode across the bank behind a 10 A fuse), S10 (polymer reversed), S13 (HIDRV1 / LODRV1 swapped) all missed. R1 names six anchor pins and nothing else.
What settles it: per power path, the expected net on each of D, G, S and A, K, in `rules.yaml`, from the reference figure (bq25756.pdf Fig 7-1 p.59, LM74502 Fig 9-1).

### M6. A reference or net defined twice in one block file silently replaces the first definition.
Evidence: `intent_lib.py` lines 18 and 23 use `yaml.safe_load`, which keeps the last of two identical keys. The "duplicate reference" test (line 27) can only fire across files. S16: a second `R113` line with 470 k added to B01: `intent_check` PASS, no rule line; the netlist then carries 470 k.
What settles it: a YAML loader that rejects duplicate keys; a seed for it.

### M7. Rules of ground truth section 6 item 4 and 20.4 still not covered.
- Decoupling: "every IC supply pin has a decoupling cap on the same net" needs no placement; only the 2 mm part does. Not checked (S15: C502 deleted, missed). The script header calls the whole rule "needs placement".
- "No two power rails shorted": no rule. A zero-ohm part or closed link between two rails passes.
- "Every EN pin has a defined default": partly (H5).
- "Every I2C bus has exactly one pull-up set" and "no address collisions": bus A only, by prose (M1).
- "No 3.3 V GPIO on a 5 V net": declared numbers only, MCU only (H4).
- "No net with one pin": covered in `intent_lib.py` line 78, with an exemption for any connector pin, wider than section 6's "unless intended test point".
- "Every connector pin on a named net": covered structurally (a pin on no net is an error).
- Derating: capacitor voltage only (M2).
- Not started, later phases: ERC / DRC agreement between Copper and `kicad-cli`, netlist diff, style checker, copper capacity, placement metrics.

### L1. R4 crashes on a 0 ohm resistor.
Evidence: S24, R115 "0R": `ZeroDivisionError` at `par()`, no FAIL line. The author's seed script would log that as MISSED because it reads FAIL / ERROR lines only.

### L2. Two expectations cite the block file as their source.
Evidence: `rules.yaml` line 37 "B04_ports.yaml RESOLVED 2026-11-30"; line 24 "B03 intent". The file's header says a slip in a block must disagree with this file. An independent source exists and agrees for the docks: `connectors.md` lines 163 to 164 (circuit 1 bottom = PORT-, circuit 2 top = PORT+). For the INA228 the cited `ina228.md` section 8 still describes a low-side shunt; the netlist has R501 high-side between BAT_BANK and VBAT_SYS.

### L3. R8 finds the literal "TBD" in `value` only.
Evidence: `intent_rules.py` line 199. Not reported: `lcsc: TBD` (J201, a NOTE in `intent_check`), "placeholder value" (R135, R136, C132, C133), "STILL OPEN FOR DECISION" (F201), parts with no `value` key.

### L4. R1 accepts any fitted resistor between the sense pin and the shunt, of any value, and does not check the filter capacitors.
Evidence: lines 69 to 75. The 10 ohm / 470 nF / 100 nF network of Fig 7-1 (p.59) and the INA228 limit of 100 ohm (`ina228.md` line 155) are not tested.

### L5. `rules.yaml` line 2 is dated "2 Dec 2026"; the commit that added it is a76593e, 1 Dec 2026 22:33 -0600.

## Seeded faults (mine; scratch copy of the block files at 5c4e44c, `--dir`, expectations from the committed `rules.yaml`; baseline 45 failure lines)

| # | Fault | Result | Line that fired, or why it passed |
|---|---|---|---|
| S01 | Q101 (buck high side) drain and source swapped | CAUGHT, by coincidence | R1 input sense: Q101.D is the rule's anchor pin; message blames ACN |
| S01b | Q102 (buck low side) drain and source swapped | MISSED | no orientation rule |
| S01c | Q301 (reverse-battery FET) drain and source swapped | MISSED | same |
| S02 | Pull-down R1220 moved to the IC side of series R1219 | CAUGHT | R2 SL_BOOST_EN has no fitted resistor to GND |
| S03 | SRP filter R105 taken from the battery end of R102 | CAUGHT | R1 battery sense |
| S04a | Second pull-up on I2C_A_SDA to +3V3_AON | CAUGHT | R3: 2 fitted pull-ups |
| S04b | Second pull-up on I2C_A_SDA to +5V_PI | MISSED | R3 counts one rail only; R7 reads the declared `v` |
| S05a | J301 battery header circuits 1 and 3 swapped | MISSED | J301 not in `rules.yaml` |
| S05b | J201 PV header circuits 1 and 3 swapped | MISSED | not in `rules.yaml` |
| S05c | J1001 +5 V circuit 13 swapped with ID_SC circuit 11 | MISSED | not in `rules.yaml`; R7 is MCU only |
| S05d | J1201 circuits 1 and 2 swapped | MISSED | not in `rules.yaml` |
| S06a | R309 (U301 EN/UVLO pull-down) not fitted | MISSED | net has no MCU pin |
| S06b | R407 (U401 EN/UVLO bottom) not fitted | MISSED | same |
| S07a | Pi buck FB bottom R1003 10.0 k to 1.00 k | MISSED | divider not in `rules.yaml` |
| S07b | Always-on buck FB bottom R704 204 k to 20.4 k | MISSED | same |
| S07c | Charger ACOV bottom R109 24.6 k to 2.46 k | MISSED | same |
| S07d | Charger RICHG1 R114 16.5 k to 1.65 k | CAUGHT | R4 current ceiling 35.3 A |
| S08 | INA228 A1 (U501.1) from GND to +3V3_AON: 0x44 = SHT40 | MISSED | addresses come from `rules.yaml`, not from pins |
| S09 | LOAD_EN pull-down R601 4.7 k to 470 k | MISSED | R2 has no value test |
| S10 | Polymer C127 reversed | MISSED | no polarity rule |
| S11 | RBAT_SNS R102 5 mohm to 50 mohm | MISSED | shunt value not in any rule |
| S12 | U101 SCL and SDA swapped | MISSED | R3 asks only that the device touches both lines |
| S13 | U101 HIDRV1 and LODRV1 swapped | MISSED | no rule |
| S14 | Battery TVS D301 reversed | MISSED | no rule |
| S15 | INA228 decoupling C502 deleted | MISSED | no decoupling rule |
| S16 | Second R113 line (470 k) in the same file | MISSED | YAML duplicate key accepted |
| S17 | FB absorb leg R112 wired to FBG, not FB | MISSED | R4 uses values, not nets |
| S18 | R602 (1 k) from LOAD_EN to +3V3_AON | MISSED | R2 satisfied by R601 |
| S19 | C502 written "0.1 uF 6.3 V 0402" (no dielectric) | MISSED | treated as non-ceramic, 80 % limit |
| S20 | Bootstrap C118 25 V to 4 V | MISSED | neither pin on GND: not checked |
| S21 | INT pull-up R123 to +5V_PI | MISSED | R7 reads the declared `v` |
| S22 | U101 SRP pin put on the CHG_SRN net | CAUGHT | R1 battery sense |
| S23 | U101 FB and FBG swapped | MISSED | no rule |
| S24 | R115 10 k to 0R | CAUGHT, by crash | ZeroDivisionError, exit 1, no FAIL line |
| S25 | Bus A pull-up R809 10 k to 100 R | MISSED | no value test |
| S26 | CE strap R122 not fitted (R121 DNP) | MISSED | CHG_CE_N is not an `_EN` net |
| S27 | PV_POS declared 48 V, not 87.1 V | MISSED | rule trusts the field; failures drop |

7 caught, 30 missed.

## The 49 failures at a76593e (45 at 5c4e44c, 44 at 9f6831b)

| Group | Count | Class | Reason |
|---|---|---|---|
| R5 J401 / J431 note text | 4 | Real, closed | Last review's M6. Notes corrected in 5c4e44c; I read the diff. The stored netlist still has the old text (H3). |
| R6 PV side 100 V parts on 87.1 V nets: C101 to C107 (polymer, 87 % against 80 %), C108 to C114, C116, C117 (ceramic, 87 % against 50 %) | 16 | Real | Critic item 3 says the PV side uses cold Voc plus the surge clamp: 87.1 x 1.25 = 109 V against 100 V. The ceramics are also at 52 % in steady state on the block's own 52 V cold Voc (B01 lines 159 to 160). Open with the owner under D-011. |
| R6 50 V ceramics on 26.0 V nets (52 %): C122 to C125, C602, C402, C432, C1007 to C1009, C1015, C1016, C1010 | 13 | Artefact | 26.0 V is the battery TVS clamp, a transient. Steady state is 14.6 V = 29 %. 26.0 x 1.25 = 32.5 V against 50 V passes critic item 3. The rule holds a surge figure against the steady-state limit. What is not checked on these parts is the thing 16.1 does ask: DC bias. |
| R6 C701 to C703, 100 V X7R on AON_VIN at 79.8 V (80 %) | 3 | Real, marginal | Same as the PV group: 79.8 x 1.25 = 99.8 V against 100 V, and above 50 % in steady state if the node sees the 52 V cold Voc. Steady-state figure on AON_VIN not verified by me. |
| R6 C801, C803, 4.7 uF 6.3 V X5R 0402 on 3.47 V (55 %) | 2 | Real | Steady state. 52 % even at 3.30 V. DC-bias loss of a 4.7 uF 0402 at 3.3 V not in any file. |
| R6 no rated voltage in the value: C1012, C1207, C1208, C1218, C1303, C1313 | 6 | Real (data missing) | Section 18.2 requires the rating. C1218 went with the boost in 9f6831b. |
| R8 TBD: R802, R1801, R1802, R1701, R1702 | 5 | Real | Open values, as M11 of the last review. |

Real: 36 (4 now closed). Artefact of the rule: 13. The count understates the derating picture: non-capacitor parts and 21 ungrounded capacitors are not examined (M2).

## Is anything weakened against the old checker?
No. I compared `git show main:scripts/intent_check.py` with `intent_lib.py` line by line: every test of the old script is present unchanged. Changes are additive: `--check`, `--dir`, write only on PASS. Two things are not weakened but are still open: the default run still writes the artifact (H3), and with reviewers now using `--check` the stored netlist goes stale with no detection, which the old always-write behaviour hid.

## Ratings asked for
- Readability: not applicable to this change (no schematic sheet). For the tool output: MINOR. R1 messages name the wrong part when the anchor pin moves (S01).
- Correctness: SEVERE as a gate. The entries that exist in `rules.yaml` are right against the datasheets (see "verified"). The gate passes reversed J301 and J201 (S05a, S05b), 5 V on Pi GPIO1 at J1001.11 (S05c), a 46 V set-point on PI_FB (S07a), 22 V on +3V3_AON (S07b), loads ON by default on LOAD_EN (S18). BQ25756 reference design: R1 follows Fig 7-1 p.59 for ACP / ACN / SRP / SRN; the filter values, bootstrap, gate-drive and FB-to-battery-node connections of that figure are not checked. Reverse polarity and fusing on PV and battery: no rule. Pi 5 power and GPIO limits: no rule.
- Placement: not applicable to this change (no placement data; the 2 mm decoupling rule is deferred).
- Layer count: not applicable to this change.
- Field survival: MINOR for the change, with real open items it exposes: C801, C803 at 55 % steady state; 16 PV-side and 3 AON_VIN capacitors over the 16.1 limits pending D-011. No temperature, humidity or ESD-per-external-line rule exists (ground truth 16.1, REL-005).
- Reuse of audited reference designs: MINOR. `rules.yaml` encodes three facts from the BQ25756 datasheet figure and none from the EVM, the LM74502, LM5163, TPS56837 or LM74910 reference circuits (last review's M9 untouched).

## What I verified and found correct
- All three scripts run. At a76593e: `intent_check.py --check` PASS (571 components, 292 nets, 1535 pins, 41 nc); `intent_rules.py` 49 failures, output identical to `overnight/checks/intent_rules_loop1.txt`; `intent_seed_faults.py` 14 of 14, output identical to the stored file. Checksums of `state/intent_netlist.yaml` and all block files unchanged by my runs; the later change to B04 and B12 is other sessions' commits (5c4e44c, 9f6831b).
- bq25756.pdf Table 4-1 (p.3 to p.5, read with `pdftotext -layout`): SRN 13, SRP 14, ACN 29, ACP 30, FBG 11, FB 12, SCL 1, SDA 2, HIDRV1 27, LODRV1 25. Fig 7-1 (p.59, rendered and cropped at 300 dpi): the 10 ohm on the panel side of RAC_SNS runs to ACP, the converter side to ACN; the 10 ohm on the converter side of RBAT_SNS runs to SRP, the battery side to SRN. `rules.yaml` sense pairs agree.
- bq25756.pdf p.8: VVFB_NOM 1.536 V; RFBG 33 ohm typ, 55 max; KICHG 48 / 50 / 52. p.60 equation 10 and p.61 "RFBG ... (33 Ω)". p.24 equation 4 and the 5 mohm condition. R4 arithmetic recomputed: 13.476 V, 14.205 V, 8.030 A.
- ina228.pdf p.3: A1 1, A0 2, IN- 9, IN+ 10, VS 6. p.19: GND/GND 1000000 (0x40), VS/GND 1000100 (0x44).
- Bus A addresses against the PDFs: BQ25756 0x6B (section 6.3.10.5), ADS1115 ADDR = GND 1001000b (Table 7-2), RV-3028-C7 1010010b (0x52), SHT40-AD1P 0x44.
- `connectors.md` lines 163 to 164 agree with `rules.yaml` for J401 / J431.
- Enable pins as the notes give them: LM74502 pin 1 EN/UVLO (`lm74502.md` line 39), TPS56837 pin 1 EN floats ON (`tps56837.md` line 30), LM74910 pin 6 EN and pin 7 SLEEP tied to EN (`lm74910-q1.md` lines 91, 92), TPS2553 pin 3 EN (`tps2553.md` line 43). Read in the notes, not re-opened in the PDFs.

## What I could not verify
- TPS1663 pin 13 = SHDN for the PWP package used at U1301 / U1302 (`tps1663.md` has two pin tables; not resolved).
- RP2350 erratum E9 figures (120 uA, 8.2 k) behind S09; taken from the block's note, PDF not opened.
- Steady-state voltage on AON_VIN.
- Whether the datasheet withstand of the 50 V X7R parts makes the 26.0 V transient harmless; I classify the 13 lines as a rule artefact on the ground truth's own 1.25 x test only.
- The J301, J201, J1001 pin plans themselves against Molex drawings and the harness; I tested the checker, not the plans.
- Behaviour of any of this on a KiCad netlist: no loader exists.
- Seeds S02 and S05d on the B12 of 9f6831b.

## Checks of the checkers
- Re-ran the three scripts and compared with stored output (identical at a76593e).
- 37 seeded faults of my own, table above. Scratch copy under `out/tmp/critic/`, deleted. Nothing in `state/`, `scripts/` or the KiCad project edited.
- Old against new `intent_check.py` logic compared line by line (no test lost).
- In-memory rebuild of the netlist compared with the stored file at 5c4e44c (2 notes differ) and at 9f6831b (571 against 526 components).
- Not done: running the author's seed script against a deliberately broken rule to see that it reports MISSED; I read the code path instead (lines 79 to 84).

## Scores (out of 10)
- Electrical correctness: 6. Every expectation that is written checks out at the datasheet page; there are 11 of them for a 526-part board.
- Protection and safety: 2. No rule on polarity, fusing, TVS direction or 5 V on 3.3 V pads that follows connectivity.
- Thermal: not scored; no thermal content in this change.
- Manufacturability: 3. R8 and the missing-rating lines are useful; LCSC and footprint fields are outside the rules.
- Testability and bring-up: 4. `--dir` and `--check` make the scripts easy to seed; the seed harness accepts any new line as a catch.
- Documentation and traceability: 5. `rules.yaml` carries a source per entry; two sources are the file under test; stored outputs are stale two commits later.
- Schedule realism: 3. The item is marked DONE; closing H1 to H6 is a rewrite of R2, R4, R5, R7 plus a second loader, before the netlist they guard is itself current.
