# Critic report: pack isolation proposal a3 (`state/calcs/pack_isolation_a3.py` / `.md`, HEAD 4a54eb5, branch overnight/2026-12-01), 2 Dec 2026

**Verdict: NOT FIT to be applied to the intent netlist as written, and the battery circuit is NOT FIT to be drawn. Findings: 0 critical, 6 high, 8 medium, 6 low.**

Every pin number, address and register bit in the seven change lists is correct against its datasheet. The faults are elsewhere: one change breaks a CRITICAL requirement without naming it, one new function is not guaranteed on datasheet limits, the "isolated again" claim is false at the milliamp level, two detection tests fail the proposal's own error budget, and the script's isolation check missed every self-consistent fault I seeded.

Scope read: `pack_isolation_a3.md` in full; `pack_isolation_a3.py` lines 1 to 404 and the check calls; `B03_hub.yaml` in full; `B04_ports.yaml` port 1 parts and nets; `B01_charger.yaml` charger, TS, ICHG, link and rail parts and nets; `B08_mcu.yaml` spare and ADC nets; `_shared.yaml`; `DECISIONS.md` D-026 to D-028; `requirements.json` rows PWR-006, PWR-010, PWR-035, PWR-036, PRT-004, SNS-001, INT-002, FWH-002, REL-006, REL-012, MCU-008; ground truth sections 8 and 16; the previous review; `refs/web/ti_e2e/1451199.txt`, `1494285.txt`; `out/V7_D94_check.txt`, `out/V7_D112_check.txt`. Datasheet text at the line: BQ25756 SLUSEN5A p.4, p.6, p.8, p.9, p.21, p.23, p.24, p.42 to p.47; LM74502 SNOSDE5A p.3 to p.6; TLV7022 SLVSDM5F p.4, p.5, p.7, p.8; TLV8802 p.3, p.4; INA228 p.3, p.6, p.19; BSS84L p.1, p.2; NX138BK p.2, p.6.

## 1. Grades

| Criterion | Grade | Evidence |
|---|---|---|
| Readability | MINOR | Change lists are pin level, one fragment per finding, each new net named after its stage. Against it: one MCU line does two jobs (stage off AND test load on, section 3.1), which a reader of the schematic will not expect; the A stage bypass and the dock bypass are the same cell under two reference schemes; 546 generated lines for 46 fitted parts |
| Correctness | SEVERE | Pins, addresses, register bits all correct (section 4). Function not: H-1 (PRT-004 broken, not named), H-2 (stage-off level 1.22 to 1.32 V against a 1.333 V maximum threshold), H-3 (remedy state is not isolated and drains the pack), H-4 (termination and KICHG outside the datasheet's stated ranges) |
| Placement | SEVERE | 49 more placements (46 fitted, 356 mm2 of courtyard, a3 8.1) on top of 94. No module packed. `out/V7_D94_check.txt` line 384: "RESULT V7_D94: FAIL (inside, overlap, screws, bosses, corridors, ...)"; `out/V7_D112_check.txt` line 400: FAIL at 112 mm depth as well |
| Layer count | SEVERE (not shown) | `state/calcs/layer_count.md` and `state/floorplan.md`: 0 mentions of CHG_BUS, PK_A1, LM74700 (grep, unchanged since the last review). a3 adds no power net, but adds four megohm sense nodes (A1_VDIV, A2_VDIV and their MID nodes) and one Kelvin pair that need guarded routing next to 10 A pours |
| Field survival | SEVERE | H-1 (live bare dock pins in a humid box, 13.3 V DC behind 4.7 k every daylight hour), H-3 (an A pack taken offline is discharged at 2.1 mA until its own cut-off), H-4 and H-5 (no-firmware charging still unproven; detection tests thin or failing), M-1 (silent loss of the A2 temperature gate), M-5 (megohm thin-film dividers) |
| Reuse | MINOR | Dock bypass is a part-for-part copy of Q303 / R303 / R306 / R307; sense divider and follower copy U464; A1 / A2 are generated from one template. Against it: the copy carries the A stage figures without a re-derivation for the dock (`port_switch.md` not re-run, a3 section 9) |

## 2. Does any added part create a pack-to-pack path, defeat a protection, or add a silent single fault?

**Pack to pack, every part healthy:** no DC path below megohms. U351 joins the two A nodes only through 2 x 2.0 Mohm and its own input pins (1.6 uA with its inputs shorted together, a3 3.5, recomputed: 6.6 V / 4.0 Mohm = 1.65 uA). Two points the proposal does not state:
- The dock bypass passes the leakage of that dock's two discharge FETs (IDSS 10 uA each at 25 C, 250 uA each at 125 C, NTMFS5C670NL p.2) on to the wing with the port OFF. Before, an OFF port stopped it. That is current from the other packs into a lower wing, at the leakage figure.
- Both A NTC leads now end on REGN through 9.09 k each (R119, R144; R141 and R149 are 0R links). Two lead faults to pack + make an 18 k path between A1 and A2 (0.36 mA at 6.6 V). Double fault.

**Pack to pack, one part failed:** see H-3. With one shorted discharge diode and the stage or port opened by firmware, a 4.7 k path remains between the bank and that pack: up to 1.4 mA in either direction.

**Protection defeated:** PRT-004 "contacts dead when unmated" (H-1). The pack-present rule of `port_switch.md` section 8 item 2 in daylight (a3 says so). Nothing else found: the bypass is limited to 6.2 mA with a reversed wing; the OV input stays inside its rating with a reversed pack (LM74502 p.4: "EN/UVLO, OV, V(VS) <= 0 V: V(VS) to 65 + V(VS)").

**New silent single faults:** Q351 / Q361 drain to source short (6.6 mA from the pack for good, a3 lists it); R147 open or U102 dead with outputs open (A2 temperature gate gone, no indication, M-1); U351 output stuck low (test T-a reads "healthy" for ever, M-8); Q351 / Q361 drain to gate short (pack node into an MCU pin, M-4).

## 3. Findings

### HIGH

**H-1. The dock recovery bypass breaks PRT-004 (severity CRITICAL in `requirements.json`: "Each B port current-limited and reverse-protected; contacts dead when unmated") and the proposal never names the requirement. The reason given for rejecting the gated alternative contradicts the proposal's own pin table.**
Evidence: a3 1.3: "An empty dock is live in daylight: about 13.3 V behind 4.7 k". `grep -c PRT-004 pack_isolation_a3.md pack_isolation_a3.py` = 0 and 0. `port_switch.md` line 414 already lists dead contacts as resting on FET leakage. a3 1.4 rejects the firmware-pulsed bypass because "it spends two of the four freed digital pins that H3 needs"; a3 3.1 and 8.1: H3 takes GPIO27 and GPIO28, "GPIO29 and GPIO32 stay spare". Four digital pins are free, H3 needs two, the pulsed bypass needs two.
Why it matters: the dock contacts are outside the sealed box on the wing interface. 13.3 V DC across bare, unmated contacts in tropical humidity is the condition for electrolytic corrosion, every daylight hour, on the contacts that later carry 7 A. It is also the hook a later reviewer will hang a "requirement silently dropped" finding on (hard rule 2).
Settles it: the owner's ruling on PRT-004 in his words, or the gated bypass drawn at pin level on GPIO29 / GPIO32 with the same reversed-wing table. Either way `port_switch.md` sections 7 to 9 re-run. The gated version also removes the 1.4 mA path of H-3 for the docks.

**H-2. The new stage-off line does not reach the LM74502 OV threshold on the MCU's guaranteed output level.**
Evidence: `pack_isolation_a3.py` line 657: `OV_HI = 3.135 * R_OVP / (R_OVP + R_OVS) - ...` = 1.56 V. It uses the rail, not the pin. `state/datasheets/rp2350a.md` line 184: VOH minimum 2.62 V (at IOVDD 3.3 V, at the rated drive current). LM74502 p.5 (text line 321): V(OVR) 1.165 / 1.25 / 1.333 V. With 100 k / 100 k at 1 %: 2.62 V gives 1.297 to 1.323 V; the same 0.68 V drop from a 3.135 V rail gives 1.215 to 1.240 V. Both are under the 1.333 V maximum and around the 1.25 V typical. The pin load here is 1.5 mA (R356 2.2 k), under the 4 mA rating, so the real level is higher; a linear estimate gives 2.88 V and 1.43 V at the pin of U301, 7 % over the maximum threshold. No datasheet line guarantees that.
Why it matters: if OV does not trip, the stage stays closed while the test load is on. T-a then reads node = bank and reports a short on a healthy pack, and the "remedy" (hold An_OFF high) does not disconnect anything. The check in section 10 ("OV pin is above its rising maximum ... 1.56 V") passes on an input the pin does not see.
Settles it: divider ratio re-derived from VOH minimum, resistor tolerance and the OV maximum, with the blank-MCU case (0.26 V on the net) re-checked against the 1.165 V minimum; the check in the script changed to use the pin level.

**H-3. After a detected fault the board is not "three packs, isolated again" (a3 3.3), and the hold-off state itself discharges packs.**
Evidence, from the netlist: A stage bypass Q303.S = PK_A1, Q303.D - R303 (4.7 k) - BATA1_F (`B03_hub.yaml` lines 23 to 28, nets PK_A1, HUB1_BYP_D, BATA1_F). With Dd of A1 shorted, PK_A1 = BAT_BANK. With U301 held off, Q303 is on (gate at 0.4 x node) and R303 joins the bank to the pack: (14.6 - 8.0) V / 4.7 k = 1.4 mA into the lower pack, for as long as the fault lasts. The dock bypass of H1 (Q406 / R424) creates the same path where today an opened port is an open circuit. Second: the test load is on whenever the stage is held off (one line, a3 3.1). A healthy A pack held offline (false alarm, T-d, T-e or a Dc fault) feeds R303 + R355 = 6.9 k: 14.6 V / 6.9 k = 2.1 mA = 51 mAh a day, a 4.5 Ah pack to its cut-off in under 90 days with nobody on site. With a shorted Dd the 2.2 k hangs on the bank: 6.6 mA, 159 mAh a day, 6 times the whole-board idle requirement (PWR-010, 1 mA).
Why it matters: the owner's words are "not able to charge each other". The remedy the proposal offers leaves a permanent milliamp path and a permanent drain, and a3 3.5 lists the 2.1 mA only under "An_OFF stuck high", not as the normal state after any alarm.
Settles it: the test load on its own control (or bounded in time by hardware) so that "pack offline" draws microamps; the 3.3 sentence corrected to state the residual 4.7 k path and its current; the owner told that an A pack taken offline needs a site visit within a stated number of days.

**H-4. With R114 = 22.6 k the charger's no-firmware operation moves outside two ranges the datasheet states. The no-battery start is still unproven (previous review H2, unchanged).**
Evidence: BQ25756 p.8 (text lines 496 to 500): KICHG 48 / 50 / 52 A kohm is specified with "RICHG = 10 kohm, 5 kohm and 3.33 kohm" (5, 10, 15 A). 22.6 k is 2.2 A: the +/-4 % used for "2.10 / 2.21 / 2.32 A" is not stated for that value (the I2C setting is +/-5 % at 2 A, p.8). p.9 (text line 534): "ITERM_RANGE Termination current range 0.25 A" minimum; accuracy at 0.25 A is +/-50 %. The pin termination is 10 % of the pin value (p.24, text line 1512): 0.21 to 0.23 A at 22.6 k, 0.16 to 0.17 A at 30.1 k. Both are under the range minimum. a3 2.2 uses "0.21 to 0.23 A" as a figure. With 16.5 k today it is 0.29 to 0.32 A, inside.
Why it matters: every no-firmware number in a3 (2.32 A maximum into one pack, 143 to 154 C body diode, the restart period, "holding the charger out of termination needs 3.1 W") rests on those two figures. Whether the charger terminates at all at 0.2 A, or clamps to 0.25 A, is not on file.
Settles it: bench steps added to the EVM afternoon: charge current into a load at RICHG = 22.6 k (and 30.1 k), and the termination point with POR defaults. Until then 2.32 A is "not verified".

**H-5. The detection that H3 and H6 lean on is not there on the proposal's own numbers, and nothing detects anything with firmware down.**
Evidence: a3 3.2: T-d "THIN on the worst-case sum: error 175 mV, margins +46 / +5 mV", two terms ASSUMED (RP2350 ADC drift, divider tracking); T-e "NOT MET on the worst-case sum: margins -28 / +5 mV". a3 6.2 item 2 closes H6 with T-d. a3 6.1: at 22.6 k the body diode is 176 to 191 C on the bound column against a 175 C maximum; ground truth 16.5 asks for 20 C below maximum (155 C). Recomputed with a3's model (60 K/W ASSUMED, 70 C air, 0.733 V at 2.32 A, 1.0 to 1.8 mV/K): 142.6 to 154.1 C typical, agrees. The 2.92 A the limiter allows an A pack before T-d acts gives 158 to 174 C typical (a3 6.1), over the rule.
Why it matters: an overheated charge FET fails short, and a shorted charge FET is the T-c case, found only at night. H6 is not narrowed by a3; it is moved onto a test with 5 mV of margin and an unmeasured thermal resistance.
Settles it: Rth of the DFN-5 cell measured on the bench (step 8 of a2 5.3); RP2350 ADC drift measured or a second INA-class reading used; the owner's choice between 22.6 k, 30.1 k and a second charge FET made with those two numbers in hand, not before.

**H-6. 49 more placements with no module packed, on a floorplan that fails at every depth tried.**
Evidence: a3 8.1 ("Sums and multipliers, not a layout: no module was packed"); `out/V7_D94_check.txt` line 384 and `out/V7_D112_check.txt` line 400 (both RESULT FAIL; D112 fails "lanes": PK_A1 lane 3.50 mm against 6.1 mm needed). The H3 parts (22) must sit inside the two A isolation cells, next to the PK nodes; the H5 parts (13) next to the charger's TS pin and REGN; J102 is a second off-board header.
Settles it: the A cell re-packed with U351, the dividers, the test load and the OV parts in it; one floorplan pass.

### MEDIUM

**M-1. H5 comparator: the 10 k series part does not protect the inputs, there is no filter and almost no hysteresis, and two single parts remove the A2 temperature gate without any sign.**
Evidence: TLV7022 p.5 note 2: "Input terminals are diode-clamped to VEE" (no clamp to VCC); inputs absolute maximum 7 V. R150's role text says it "limits the input clamp current": with the lead on pack + there is no clamp to conduct, and pins 2 and 5 see 14.6 V. D108 is not fitted. Hysteresis 2 / 7.2 / 15 mV (p.8, dual) = 0.04 to 0.3 % of REGN against the charger's own 1.25 % (VT1 73.25 rise, 72.0 fall, BQ25756 text lines 660 to 665). No capacitor on CHG_TS2_IN or on the two taps; REGN also feeds the gate drivers through R127 (B01 line 132), and the NTC lead leaves the board. R147 open puts the cold tap at REGN and the hot tap at 0 V: neither output ever goes low. U102 failed open does the same.
Why it matters: chatter at a pack sitting on 45 C restarts the charger at the comparator's speed; a lead fault kills U102, and a dead U102 either blocks all charging or silently removes PWR-006 for A2.
Settles it: a capacitor at the comparator input node and hysteresis sized to the charger's own; the lead-protection ruling made before this is drawn (it now covers two inputs); a production test of both thresholds through J102 with a decade box; A2's node also read by firmware (the spare ADS1115 input a3 names) so that the hardware gate can be cross-checked.

**M-2. The five dawn register writes remove the precharge stage for the pack the owner cares about.**
Evidence: a3 2.2: EN_PRECHG = 0 "after every power-good edge". BQ25756 p.23 (text line 1541): that bit disables trickle and precharge. EN_PRECHG, EN_TERM and EN_PFM are "Reset by: REG_RESET" only (text lines 2723 to 2735, 2925), so they hold after an MCU hang until the next dawn. A pack back from cut-off ("cut-off set at >= 8 V", 2.0 V per cell, `port_switch.md` line 22) then gets the full pin current at once.
Settles it: the firmware rule conditioned on the lowest pack-node reading; the LF-H datasheet's precharge requirement.

**M-3. The script's isolation check cannot see a two-part path, and five other wiring faults pass all 48 checks.** Section 5. The sentence in a3 1.3, "checked by the script for every added part of this file", is true only per part and by net-name prefix.

**M-4. New path from a pack node into an MCU pin.** Q351 gate is on A1_OFF with U801.28 directly; its drain is on PK_A1 through R355 2.2 k. A drain-gate short puts 14.6 V x 2.2 k / 4.4 k = 7.3 V on GPIO27 (13 V at the 26 V clamp); FT pad limit 5.5 V (`rp2350b.md` line 31). The existing GPIO-driven FETs (Q105, Q106) have drains on 2 V nodes. One failed SOT-23 takes out the supervisor that runs every test in section 3.
Settles it: a series part between the MCU net and each test-FET gate, or the risk written in RISKS.md.

**M-5. Megohm 0.1 % dividers on pack nodes in a tropical box.** R351 / R352 / R361 / R362 are 1.00 M 0.1 % (thin film at that tolerance), node impedance 268 k. Ground truth 16.1 asks for anti-sulfur parts in every divider path. 100 Mohm of surface leakage across one 1 M part moves the reading by 0.4 % = 60 mV at the pack, 12 times the T-d margin. a3 marks the tracking TCR as ASSUMED and has no humidity term.
Settles it: part number with moisture and sulfur data; guard and coating note for the layout; the term added to the error table.

**M-6. H1 consequences not carried through.** Pack-present detection fails in daylight (a3 says so; `port_switch.md` not re-run); the LF-H release on 13.3 V behind 4.7 k is unverified (no pack datasheet; my search for the part number found none); discharge-FET leakage now reaches an OFF wing (section 2).

**M-7. M1 with the link out.** JP101 is the REL-006 isolation link. With it removed and an external charger on TP112, U103 has IN+ on a dead CHG_BAT and IN- on a live CHG_BUS: -14.6 V differential, -26 V at the clamp (inside the +/-40 V rating, INA228 p.6, text line 174), and C140 (50 V) sits at 52 % at the clamp, over the 50 % ceramic rule of 16.1. JP101's note says "sense tabs not used": the footprint has to change to Kelvin taps, as R501's.

**M-8. Firmware can now take both A packs off the loads; before a3 no MCU line could.** Both lines high with no dock: brown-out, reset, release (a3 3.5). In daylight the PV leg (D702) keeps the MCU up, so a hung MCU with both lines high holds both A packs off all day. "Never test the last pack" is a firmware rule with no hardware interlock. U351 stuck low makes T-a blind; stuck high takes a healthy pack offline. Owner question 2 of a3 section 9 covers the first half only.

### LOW

**L-1.** "Test load stays off" with a blank A2-stepping MCU is 0.26 V on a gate whose minimum threshold is 0.33 V at 85 C (250 uA point): sub-threshold current of tens of microamps, not zero. The 120 uA pad leak is "typically" (`rp2350b.md` line 342), not a maximum.
**L-2.** A2 gets a cold / hot window only; A1 keeps the charger's JEITA bands (cool under 6 C, warm from 32 C at 97.6 % voltage, `charger_bq25756.md` lines 119 to 122). Two A packs in one box are then treated differently with no firmware.
**L-3.** A single NTC lead on pack + back-feeds REGN (6 V absolute maximum, BQ25756 p.6) through 9.09 k; a3 doubles the number of such leads. Covered by the same open ruling.
**L-4.** With Q106 and R116 not fitted GPIO14 ends on an empty pad; harmless, but `gpio_map.md` and the E9 note list need it.
**L-5.** U351 drives an ADC pad through 1 k with no reservoir capacitor (copy of U464 / R415). Settling of a 320 nA amplifier into the sampling capacitor is not on file for either.
**L-6.** The saved forum text is the only evidence for 80 uF, 150 mA and "normal operation". Staff posts, one author, not datasheet. The failed-start thread (1451199) is a 1-cell, 4.1 V design that showed "no signal in SW1 or SW2": the cause is unknown, so the "5 to 67 % of the failing load" comparison in a3 2.2 is not a margin of any kind (a3 says "not a pass"; agreed).

## 4. The seven changes

| # | Change | Verdict | Exactly what |
|---|---|---|---|
| 1 | H1 dock recovery bypass (Q406 / R424 to R426, Q436 / R454 to R456) | **DO NOT APPLY as written** | Breaks PRT-004 with no ruling (H-1); leaves a 1.4 mA path after a dock fault (H-3). Apply only after (a) the owner's ruling on PRT-004, or (b) the gated version on GPIO29 / GPIO32 at pin level with its reversed-wing table. `port_switch.md` 7 to 9 re-run in both cases |
| 2 | H2: TP113 on CHG_BUS, no bulk, no pre-load, five register writes | **APPLY AS WRITTEN** (the pad) | Firmware list: EN_PRECHG = 0 only above a stated lowest-pack voltage (M-2). H2 itself stays open until the EVM bench |
| 3 | H3: U351, dividers, Q351 / Q361, OV lines, four MCU pins | **APPLY WITH THESE CHANGES** | (1) OV divider re-derived from VOH minimum 2.62 V and 1 % parts against 1.333 V (H-2). (2) Test load not on the hold-off line, or time-bounded in hardware (H-3). (3) Series part in each test-FET gate (M-4). (4) Divider part with moisture / sulfur data, guard note (M-5). (5) a3 3.3 text corrected for the 4.7 k residual path. (6) T-d and T-e not cited as closing anything until the error budget passes (H-5) |
| 4 | H4: R114 22.6 k; Q106, R115, R116 not fitted | **APPLY WITH THESE CHANGES** | (1) "2.32 A maximum" marked not verified: KICHG is stated for 10 k, 5 k, 3.33 k only. (2) Termination below the 0.25 A range minimum stated in the block note; bench step added (H-4). (3) FWH-002 to the owner. Removing the GPIO-switched 8 A state is right and is supported by the register table (EN_ICHG_PIN and ICHG_REG are "Reset by: WATCHDOG", text lines 2551, 2863 to 2867; WATCHDOG default 40 s, line 2751) |
| 5 | H5: J102, U102, R144 to R151, C139, D108, D109 | **APPLY WITH THESE CHANGES** | (1) Input filter capacitor and hysteresis (M-1). (2) R150 role text corrected; D108 / D109 decision made with the R141 ruling before capture. (3) Production test of both thresholds. (4) A2 node to the spare ADS1115 input. (5) B01 CHG_REGN note ("Not for any other load") reworded by the block's author. Bench: TS at 0.35 V suspends and REGN stays up |
| 6 | H6: no part; 22.6 k default, T-d, production test T13 | **APPLY (it is change 4); H6 stays OPEN** | Not closed on paper at 22.6 k or 30.1 k on the bound column; T-d has 5 mV of margin (H-5). Needs measured Rth, then the owner's choice |
| 7 | M1: U103 across JP101, 0x41 | **APPLY WITH THESE CHANGES** | (1) JP101 footprint with Kelvin taps. (2) C140 100 V, or the link-out case stated (M-7). (3) SNS-001 / INT-002 wording to the owner. Pins and address correct |

## 5. Checks of the checkers

Script re-run in a scratch mirror (symlinks to the repo, output redirected): `pack_isolation_a3.md` reproduces byte for byte, 48 checks, 0.4 s.

Seeds, each a self-consistent edit of the change list in a scratch copy of the script (part line and net list changed together). "Caught" = the script stops.

| Seed | Result |
|---|---|
| R424.2 on P2_PORT (dock 1 pack node to dock 2 port) | caught, chain check |
| Bypass source on BAT_BANK instead of P1_PK | caught, chain check |
| R_PD 4.7 k instead of 2.2 k | caught, gate-threshold check |
| Both test loads R355.2 and R365.2 on one new net TST_COM (4.4 k between PK_A1 and PK_A2, 1.5 mA) | **MISSED: 48 of 48 pass, file written** |
| U102 inputs swapped on channel A (cold comparator inverted) | **MISSED** |
| U103 IN+ / IN- swapped (charge reads negative) | **MISSED** |
| U103 A0 to GND (address 0x40, collides with U501) | **MISSED** (the 0x41 check reads the datasheet table and the map, not the pins) |
| Q406 source and drain swapped | **MISSED** |
| A1_OV on U321.7 and A2_OV on U301.7 (each line opens the other stage) | **MISSED** |
| R114 new value text "2.26k" (22 A) | **MISSED** (the emitted value is a string; the arithmetic uses another constant) |

Cause: the chain check (lines 384 to 400) tests each added part alone and recognises a pack chain by net-name prefix; a neutral net name hides a path. The "every pin on the net its part line names" check compares the list with itself. There is no functional check of comparator sense, shunt polarity, address strap or FET orientation. R23 in `intent_rules.py` will have to carry all of that when the fragments are applied; I did not run R23 on them.

## 6. What I verified and found correct

- BQ25756: EN_TERM = REG0x14 bit 3, EN_PRECHG = bit 0, both reset by REG_RESET only; EN_CHG_TMR = REG0x15 bit 3, reset by WATCHDOG; WATCHDOG bits 5:4 default 01b = 40 s; EN_ICHG_PIN = REG0x18 bit 7, reset by WATCHDOG; EN_PFM = REG0x19 bit 5; ICHG_REG = REG0x02 bits 10:2, 50 mA step, POR 20 A, reset by WATCHDOG, "Actual charge current is the lower of ICHG_REG and ICHG pin". T1 73.25 %, T5 34.375 % of REGN; TS absolute maximum 6 V; REGN 70 mA limit; RBAT_SNS R102 = 5 mohm.
- 50 / 22.6 k = 2.212 A; 48 / 22.83 = 2.103 A; 52 / 22.37 = 2.324 A (arithmetic only, see H-4).
- String 20 k / 28.7 k / 25.5 k: 73.05 % and 34.37 %. R119 / R120 = 9.09 k / 226 k with a 103AT curve: cold near -0.5 C, hot near 45.3 C. Channel A low when node > cold tap, channel B low when node < hot tap: correct for pins 2 / 3 and 5 / 6. TLV7022 is the open-drain part; VOL 350 mV maximum at 3 mA (p.8).
- TLV7022DDF pins 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC. TLV8802 DGK pins 1 OUT A, 2 -IN A, 3 +IN A, 4 V-, 5 +IN B, 6 -IN B, 7 OUT B, 8 V+. INA228 pins 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+; A1 = GND, A0 = VS is 1000001 = 0x41; 0x41 is free in `i2c_map.md`. LM74502 pin 7 = OV, "GATE is pulled low" above 1.165 / 1.25 / 1.333 V, charge pump stays on. BSS84L pin 1 gate, 2 source, 3 drain, VGS +/-20 V. NX138BK pins 1 G, 2 S, 3 D, VGSth 0.5 / 1 / 1.5 V.
- MCU pins 28 (GPIO27), 36 (GPIO28), 57 (GPIO46 / ADC6), 58 (GPIO47 / ADC7) against `rp2350b.md` lines 66 to 96 (the note, not the PDF) and `B08_mcu.yaml` lines 327 to 332.
- Divider 2.309 M / 309 k = 7.472; 1.954 V and 6.3 uA at 14.6 V; tap time constant 26.8 ms. Healthy T-a node 14.6 x 2.2 / 6.9 = 4.66 V (4.72 V with 1 % parts). T-c falls of 18 % (22 k against 4.7 k) and 70 %. Bypass: 13.46 / 4.7 k = 2.86 mA; reversed wing 6.2 mA, 178 to 181 mW; gate 15.6 V at the 26 V clamp. Rail decay 138 uF x 0.32 V at 2546 / 994 uA = 17 / 44 ms.
- Body diode at 2.32 A: 142.6 to 154.1 C with a3's assumptions.
- The five forum files exist and carry the quoted sentences (two read by me in full).

## 7. What I could not verify

- BQ25756 on a rail with no battery; trickle current; behaviour of TS held at 0.35 V; REGN during a TS suspend; termination below 0.25 A; KICHG at 22.6 k. Bench only.
- The E2E pages at source: HTTP 403 again today. Saved text only.
- LF-H pack: charge limit, charge over-current protection, cut-off release, precharge requirement. No datasheet on file; a web search on the part number returned nothing for this model.
- 60 K/W under every junction temperature.
- RP2350 VOH at 1.5 mA (only the rated-current minimum is on file); RP2350 ADC drift; pins against the RP2350 PDF itself (8 GB machine, note used).
- NTMFS5C670NL leakage between 25 and 125 C; LM74502 OV pin current with VS negative.
- a3 idle table rows other than the divider current; the H4 limiter figures 2.41 / 2.92 A (plausibility only).
- R23 and the other rule tables against the fragments: not applied, not run.

## 8. What must still change before the battery circuit can be drawn, in priority order

1. EVM bench afternoon (a2 5.3), with four steps added: start on POR defaults at RICHG 22.6 k; charge current and termination point at 22.6 k; TS pulled to 0.35 V; Rth of one DFN-5 cell with its copper.
2. Owner rulings, in his words: PRT-004 against the always-on bypass; single-fault tolerance; firmware allowed to open an A stage; 22.6 k or 30.1 k; two INA228 as "the shunt"; FWH-002; TS lead protection (now two inputs).
3. LF-H datasheet on file: release from cut-off, charge over-current, precharge.
4. H3 corrected: OV divider on VOH minimum, test load off the hold-off line, gate series parts, residual-path text (H-2, H-3, M-4).
5. Dock recovery decided and re-drawn (H-1); `port_switch.md` re-run.
6. H5 corrected: filter, hysteresis, input protection, production test (M-1).
7. Error budget for T-d / T-e closed or the tests dropped from the H6 argument (H-5); divider part chosen (M-5).
8. Isolation walk that follows paths through new nets, with the seven missed seeds added (M-3); R2, R12, R15, R23 rows for the new nets.
9. Re-runs owed since the last review plus this set: idle budget, derating, gpio_map, i2c_map, charger TS load, protection coordination, trace widths, thermal, layer count.
10. One packed A cell with the H3 parts, one dock cell, and a floorplan that passes (H-6).

## 9. Scores

| Item | Score | One line |
|---|---|---|
| Electrical correctness | 6 | Every pin, strap and register bit right; one threshold computed on the wrong voltage, two charger figures outside stated ranges |
| Protection and safety | 4 | Guarantee still one part deep; remedy leaves 1.4 mA and a drain; a CRITICAL requirement dropped without a ruling |
| Thermal | 2 | Unchanged: 60 K/W assumed; bound column over 175 C at the proposed default |
| Manufacturability | 5 | No new BOM line, all parts stocked numbers already in use; 49 placements with no layout; megohm thin-film in the tropics |
| Testability and bring-up | 6 | CHG_BUS pad, rail voltage and charge current become readable; no production test defined for the A2 window; calibration step undefined |
| Documentation and traceability | 6 | Sources quoted and machine-checked, open items listed honestly; PRT-004 missing, one rejection reason wrong, "isolated again" wrong |
| Schedule realism | 2 | Gate 1 was today; a bench afternoon, seven rulings, a pack datasheet and a passing floorplan still stand before capture |

Sources for outside facts, all on file under `refs/datasheets/`: TI SLUSEN5A (BQ25756), SNOSDE5A (LM74502), SNOSD17G (LM74700-Q1), SLVSDM5F (TLV7022), TLV8802 datasheet, INA228 datasheet, onsemi BSS84L and NTMFS5C670NL, Nexperia NX138BK, RP2350 datasheet as recorded in `state/datasheets/rp2350a.md` / `rp2350b.md`. Not opened (HTTP 403): https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1357460/faq-bq2575x-faq-page
