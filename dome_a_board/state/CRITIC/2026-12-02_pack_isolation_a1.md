# Critic report: pack isolation, class A1 follow-up (`state/calcs/pack_isolation_a1.md` and `.py`), 2 Dec 2026

**Verdict: NOT FIT for "apply the section 8.2 change list to B01, B03, B04 as a proposal". FIT only as the basis for the owner's three questions (after the corrections below) and for the bench run of section 3.4. Findings: 0 critical, 7 high, 12 medium, 7 low.**

The topology still meets D-024 on paper: I found no DC path between packs other than FET leakage. The file is honest about what it does not know. It is not yet a netlist proposal: the reversed-pack event is computed without lead inductance and without the stage's own parts, a single open joint in any of eight gate drives puts 5 to 8 W in one FET with no symptom on the A packs, the fallback links do not do what section 3.4 says, the change list has holes at the dock controller and at the pin level, and the board it has to fit on still has no passing layout.

Scope read: `pack_isolation_a1.md` and `.py` (run and seeded); `pack_isolation.md` (bench list); `CRITIC/2026-12-01_pack_isolation.md`; `DECISIONS.md` D-017 to D-024; `B01_charger.yaml`, `B03_hub.yaml`, `B04_ports.yaml`, `B07_always_on.yaml` in full; `battery_input_stage.md` 4.3 to 5; `port_switch.md` sections 0, 7, 8 (searched); `layer_count.md`; `CAD_SYNC.md` exchanges 71 to 73; `requirements.json` REL-006, REL-007. Datasheet text at the page: LM74700-Q1 SNOSD17G p.3, 5, 6, 7, 13, 14, 15, 17, 18; LM74502 SNOSDE5A p.4; BQ25756 SLUSEN5A p.6, 7, 9, 23, 24, 25, 33; NTMFS5C670NL/D Rev. 1 p.1, 2; BSC027N06LS5 Rev. 2.2 p.3, 4, 5 (`pdftotext`, pages 1 to 5 only); fuse, FSV12100V, PMEG10010ELR, BSC014N06NS text files. `PROGRESS.md` not used.

## Findings

### HIGH

### H1. The reversed-pack event of section 2 is computed with no inductance and without the stage's own parts. With real leads the stage has to break 130 to 670 A itself, and the file's "6 to 19 us, fuse intact, LM74700 inside ratings" does not cover what is stressed. (Earlier H2: still open, narrowed less than the file says.)
Evidence:
- `pack_isolation_a1.py` lines 487 to 501: `event()` is a pure R-C discharge. Line 524 and the file's section 2.2: "no inductance".
- My re-run with a series inductance on the pack side (`out/tmp/critic/rlc.py`, same resistances, 231 uF, CHG_BUS clamped at -1 V, deleted after use). L = 0.05 / 0.3 / 0.6 uH [est: two 305 mm 18 AWG leads 3 mm apart are about 0.2 uH by (mu0/pi) ln(d/r), plus the pack; the earlier battery-stage critic used 0.3 uH, `battery_input_stage.md` 4.9]:

| Case | L, uH | Peak, A | Source node below -0.9 V after | Current when the gates are off (4.3 us / 12 us later) | Energy in the lead, mJ | U301 SRC above VS at that current |
|---|---|---|---|---|---|---|
| zero-ohm pack, short leads | 0.05 / 0.3 / 0.6 | 863 / 575 / 475 | 3.4 / 8.5 / 12.2 us | 615 to 672 / 546 to 575 / 429 to 475 A | 9 to 11 / 45 to 50 / 55 to 68 | 0.53 to 0.83 V |
| 30 mohm pack, short leads | 0.05 / 0.3 / 0.6 | 418 / 329 / 284 | 6.4 / 9.5 / 12.9 us | 223 to 286 A | 1.2 to 22 | 0.28 to 0.36 V |
| 50 mohm pack, long leads | 0.05 / 0.3 / 0.6 | 257 / 224 / 203 | 14.4 / 15.3 / 17.3 us | 128 to 161 A | 0.4 to 7.8 | 0.16 to 0.20 V |

- That current is in the pack leads when Q301 / Q302 open. Nothing clamps BATA_F (`battery_input_stage.md` 4.9: "no clamp: the bus TVS D301 is on the other side of the FETs"; the BATA_F TVS recommended there is not in `B03_hub.yaml` and not in section 8.2). Q302 (BSC014N06NS) avalanches: BATA_F and U301 VS go to PK_A1 minus V(BR)DSS minus a diode, about -62 V at the 60 V minimum and lower on a typical part. LM74502 VS absolute minimum is -65 V (SNOSDE5A p.4). Q302 avalanche rating on file: 580 mJ at ID = 50 A (`bsc014n06ns.txt` line 104); nothing at 130 to 670 A.
- LM74502 SRC limit with V(VS) <= 0: V(VS) + 0.3 V (p.4). During the pulse SRC sits above VS by I x RDS(on) of Q301 (1.24 mohm max, `battery_input_stage.md` 4.5) or by its body diode once the gates are off: 0.16 to 0.83 V on the table above, more than a volt through the body diode at hundreds of amps. D304 is a 1 A Schottky. Section 2.4 "pin by pin" has no row for U301, Q301, Q302, Q304, C305 or C302. C305 (47 nF, 50 V) and C302 (0.1 uF, 50 V) see the avalanche voltage.
- Clamp drive: `IC_Q304 = 50.0` mA rests on "1.3 mA base pulse" (line 481). That 1.3 mA is for a source node at -14.4 V (`battery_input_stage.md` 4.4). In this event the node is at -3.1 to -6.1 V (my table), so the base gets (3.1 - 0.9) / 10 k = 0.2 mA to 0.5 mA through R312: collector 20 to 50 mA at hFE 100. Seeded: with `IC_Q304 = 20.0` the script stops on its own check "CHG_BUS clamp FSV12100V outlasts the self-clearing event by 10 x".
- The file itself: Dc (NTMFS5C670NL) pulse rating 440 A for 10 us (datasheet p.1, confirmed) is exceeded in the bound and in the 30 mohm case (section 2.2 last bullet). This is prose only; no check fails (seeded `is_pulse=100.0`: script passes).
- PV-unplug rule: section 2.1 computes 0.23 s for PK_A1 to fall with the charger rail already dead. It does not compute how long the rail stays alive after the PV plug is pulled. The rail is 138 to 231 uF with 0.44 to 2.0 mA of load (section 3.2): 1.2 to 5.3 s to reach the Dc controllers' 3.9 V POR [my calc], then a tail through the Dc body diodes; the file's own figure for 0 V is 152 s (section 3.5). The exception text ("unplug the PV connector ... and there is no window") has no wait time.
- BQ25756 SRN / SRP below -0.3 V and SRP to SRN above 0.3 V (p.6, confirmed): the file states this itself as EXCEEDED.
Why it matters: the owner is asked (8.3 question 2) to accept "can damage the charger and the charge diode of that pack". On these numbers the list is longer: Q302 and U301 of the stage (after which that connector has no reverse protection, silently), Dc, the polymers, D141. A stage that fails to open leaves CHG_BUS near -1 V until the fuse melts (0.14 to 4.6 ms, file section 2.5) with D141 at 51 to 102 % of its I2t.
What settles it: the event re-run with 0.1 to 1 uH, with U301 (VS, SRC), Q301, Q302 (avalanche current and energy), Q304 base drive, C302, C305 in the table; the BATA_F clamp of `battery_input_stage.md` 4.9 decided; a wait time in the procedure; bench T8 with a real pack on its real leads (a bench supply hides the edge, as 4.9 already says). Then the owner's exception text names every part that can die.

### H2. Any single open in a diode gate drive leaves the FET's body diode carrying the full current: 5.4 W at 7 A, 7.9 W at 10 A, in a 5 x 6 mm part, with no symptom on the A packs. Not analysed.
Evidence:
- LM74700-Q1 p.15: in shutdown, or when EN / VCAP / POR conditions are not met, "forward current flow ... is conducted through the MOSFET's body diode"; EN left floating is pulled low by the 3 uA sink.
- File section 1.7 table: "7 A, only if EN gating failed, 0.78 V, 5.43 W"; "10 A ... 7.90 W". No junction temperature is given for these rows and no check covers them.
- My calc on the file's own 60 K/W and 70 C air, with the body-diode drop falling 2 mV/K: NTMFS5C670NL at 7 A settles near 227 C (196 C on the datasheet's 41 K/W) against 175 C maximum (p.1). Dc at 3.45 A: about 167 C, 8 C under the maximum, not the 20 C of ground-truth section 16.5. BSC027N06LS5 at 10 A (150 C maximum, Rev. 2.2 p.3): far over.
- Single parts that cause it, per position: R314 (EN 10 k) open, R315 / R316 (the new 0 ohm in the gate line) open or tombstoned, C306 / C308 (VCAP) shorted or cracked, any open pin of U302 / U303. Eight positions. There is no gate-to-source resistor, so an open R315 / R316 leaves the gate floating.
- Detection: none on A1 / A2 (file section 4.2: "A1, A2: nothing"). On the docks the port voltage sense against the INA228 bus voltage would show 0.7 V instead of 0.03 V; the file does not use it.
- Today's stage fails the other way: an LM74502 with no gate drive leaves back-to-back FETs off and the pack offline.
Why it matters: a part at 200 C on FR-4 in a sealed box beside lithium packs, unattended for months, with the board still "working". Ground truth 7 item 13c and 16.5.
What settles it: a thermal row for body-diode conduction at 3.45, 7 and 10 A; a way to see it (per-connection voltage drop or per-pack sense, already costed at 143 mm2 in 4.2), or a written acceptance by the owner; a decision on whether the 0 ohm gate positions are worth their own failure mode; production test T13 on every board.

### H3. The charger on a rail with no battery is still unproven, and now a daily condition. (Earlier H1: narrowed, still open. The file says the same.)
Evidence:
- BQ25756 p.9: VBAT_SHORT 2.8 / 3.0 / 3.2 V rising. p.23: "001 Trickle Charge (VFB < VBAT_SHORT)". p.25: Figure 6-3 labels IBAT_SHORT; I searched the text for a value: none. The file's "trickle current has no datasheet value" is correct.
- p.7: COUT 80 uF minimum after derating (confirmed). p.23 to 24: capacitor-only load documented for supercapacitor charging with EN_PRECHG = 0, EN_TERM = 0, EN_CHG_TMR = 0. Note the file's option (b) in 3.3 does not write EN_PRECHG = 0; TI's list does.
- p.33 BAT_OVP text confirmed. Restart arithmetic recomputed: 444 to 1977 uA out of 231 to 138 uF is 1.9 to 14.3 V/s; 0.32 V in 22 to 168 ms; with 200 + 40 + 220 ms the cycle is 0.48 to 0.63 s. Matches section 3.2.
- TI E2E has threads titled "bq25756 startup without battery", "bq25756e device operating mode without battery" and "BQ25756E: Can't reliably wake up a battery whose BMS has disabled its output due to overdischarge" (search result titles, 2 Dec). Pages return HTTP 403. Not verified.
- Flat-bank recovery (ground truth 7 item 9, 16.6): with every pack in BMS cut-off the only way back is the charger starting on the empty rail, then Dc, PKn, Q303, R303. Under A1 this also holds for one cut-off A pack at night with good packs present: the bypass feed moved from BAT_BANK to PK_A1 (8.2), so recovery waits for the sun and for the unproven start.
Why it matters: if the start or the regulation fails, the station does not charge. One spin.
What settles it: the bench run of 3.4 items 1 to 5 on the EVM before any order; add "start with every pack in cut-off" and "EN_PRECHG = 0" to it.

### H4. The fallback links of section 3.4 do not do what the table says. Level 1 does not stop the no-firmware restart cycle; Level 2 is not "today's netlist".
Evidence:
- Level 1 (JP102): Dd is gated by VLOAD (8.2: U302 EN through R314 to VLOAD). With no firmware the loads are off (R601 pull-down, `B03_hub.yaml`), so Dd is in shutdown and the pack reaches the rail through a body diode: 0.44 to 0.62 V at idle currents (file section 1.7). The recharge threshold is 2.4 % = 0.32 V under target (p.23). After each termination the rail falls to pack minus 0.44 to 0.62 V, below the recharge level: the same restart cycle as section 3.2. The file's statement "The charger always has a battery on its rail (the fullest pack, through Dd and R501)" is true only with the loads on.
- Level 1 and 2: Dc has EN tied to ANODE = CHG_BUS (8.2, U303 / U406), with no link. With JP102 fitted CHG_BUS is alive all night: four controllers at 80 / 130 uA (p.6) = 320 / 520 uA, R141 60 to 66 uA, D141 leakage 8 to 250 uA (file 3.2), the four polymers back on the battery (up to 1092 uA), charger pins 17 / 34 uA. The file gives no idle figure for either level. On its own numbers the fallback board is about 0.4 to 0.9 mA above today's on a 1 mA requirement (PWR-010).
- Level 2: Dc (source CHG_BUS = VBAT_SYS, drain PKn = BAT_BANK) then sits across R501 + JP102 + JP3x2. It regulates V(AK) to 13 to 29 mV (p.6). Above 13 mV / (R501 1 mohm + link 1 mohm + copper), about 6.5 A of net charge at the low edge [calc], the Dc FETs start to carry current round the bank shunt and the INA228 under-reads charge. "The diode parts idle (their gates regulate to off)" is not true for Dc in the charge direction.
- Two LM74700 stages anti-parallel on every pack (Level 1) is a configuration with no reference and no bench item.
- REL-007 (`requirements.json` line 545, CRITICAL): external charger landing pads. Not in any block file and not mentioned in 3.4. Under A1 an external charger landed on CHG_BUS sees no battery voltage; landed on BAT_BANK it cannot charge (Dd blocks).
- Level 2 with D-024: the fallback board does not meet D-024. The file says so for Level 1; the owner question 8.3-3 does not.
Why it matters: ground truth 16.4. The fallback is the only reason an untested charger arrangement may be ordered.
What settles it: per level, a written rework list (which links, which parts removed: R141, D141, Dc controllers or an EN link for them, Dd EN strapped on), the idle figure, the INA228 behaviour; where REL-007 lands; a bench item for Level 1 on the EVM rig.

### H5. The change list of section 8.2 is not complete and not safe to apply as it stands.
By reference designator and net:
- **U401.5 / U431.5, C401.2, C402.1 (and port 2):** "to the port side" names no net. If it is P1_PORT, a reversed wing on an OFF port puts VS at -14.6 V and P1_SRC one Q402 body-diode drop above it: over the LM74502 limit SRC <= V(VS) + 0.3 V (p.4). The A stage needed D304 for exactly this (`B03_hub.yaml` D304 role). No such diode is in the list. `port_switch.md` sections 5 to 9 are written for "VS = bus" (line 33, 324, 422) and are listed as not re-run.
- **Stage 2 (Q322.D, Q323.S, R326.1 and all +20 parts):** these references do not exist in `B03_hub.yaml`; the second A stage is still only in `two_pack_a.md`. The list cannot be applied before that stage is in the block.
- **U302, U303, U322, U323, U405, U406, U435, U436:** no GND pin in the list and no pin numbers. The orderable is the DBV: 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE (SNOSD17G p.3). p.3 is not among the pages the file says it read. Hard rule 8.1.
- **U303 / U323 / U406 / U436 EN:** tied straight to ANODE. No way to hold a Dc off for bring-up, for Level 2, or for test T13.
- **R315, R316 (and copies):** 0 ohm in the gate line with no gate-to-source resistor (H2).
- **D302 (anode GND, cathode BAT_BANK):** left where it is. Its job was the leakage return for a reversed pack on a dead bus (`battery_input_stage.md` 4.3). The node now pulled is PK_A1; its only return is Dc's body diode into CHG_BUS and then D141 / R141. That is not stated, and 4.3 is not re-run. Hot leakage of Q302 (100 uA at 125 C) through that path was not calculated.
- **BATA_F:** still no clamp and C302 still 50 V (4.9 asked for both); with H1 this is now on the fault path.
- **D141:** at the fuse-clearing fault it is at 51 to 102 % of its surge I2t (file 2.5). If it fails short, CHG_BUS is shorted and nothing charges.
- **Dc on the docks (Q404, Q434):** sized for "product 266, 6.6 A". D-018 / D-021 say the wings are LF-H. Pack type is still unconfirmed (earlier M9).
- **Firmware row:** "the 0.1 V port arm window is no longer a safety rule"; `port_switch.md` section 8 has 0.2 V against the bus. With Level 1 or 2 fitted it is a safety rule again. Two firmware builds are implied and not written down.
- **Not in the list and needed before capture:** `_shared.yaml` classes; negative excursion declared on CHG_BUS (-2.2 V) and PKn; `derating.md` rows; BSC027N06LS5 footprint (file: "NOT checked" against the fused-lead TDSON-8 FL pattern).
What I checked and found right in 8.2: FET orientation (source = ANODE, drain = CATHODE, p.3) for Dd and Dc; free reference numbers in B1, B3, B4, B5; JP101.2 move; capacitor minimums at ANODE, CATHODE, VCAP (p.5, p.17); D-024 itself (no path found between packs through BAT_BANK, CHG_BUS, VLOAD / EN, the PS_ nets or the TS network).
What settles it: the list redone with pin numbers, the dock controller net named and its calc re-run, the second stage in the block first, D302 / PKn return decided, EN links on Dc.

### H6. Area: the claim is a multiplier, and the board it is added to does not pack. (Earlier H4: still open. The file says the same.)
Evidence: section 6: 882 mm2 of courtyard, x 1.75 or x 2.0, "Neither is a layout". `CAD_SYNC.md` exchange 72: round 17 on frozen envelope v5 "28 of 34 at D 94, 29 of 34 at D 96 and 98, no pass". Envelope 22,010 mm2 confirmed (exchange 73). The script's own gate is "under 10 % of the envelope", a limit with no source; seeded factor 2.6 fails it.
Why it matters: 1544 to 1765 mm2 goes into the battery strip, the part of the board that already fails.
What settles it: one packed connection (stage + Dd + Dc + links + test pads) from the layout owner, and a layout round that passes with four of them, or the owner's choice of three connections or wings-only from section 5.

### H7. Schedule. (Earlier H5: not addressed.)
Evidence: file 8.1 "not addressed"; Gate 1 is today, 2 Dec; the file's own "Next" list is owner answers, critic, bench on an EVM, layout packing. Five calcs are listed as not re-run.
What settles it: a dated statement to the owner: Gate 1 on the present netlist with D-024 open and blocking Gate 2, or a new Gate 1 date.

### MEDIUM

**M1. Every junction temperature rests on 60 K/W and 70 C air, both assumed.** Recomputed and reproduced (7 A: 424 mW, 95 C; 10 A: 1026 mW, 132 C). Seeded 100 K/W: the script fails at 195 C. `DECISIONS.md` D-020 item 5: the box sheds about 11 W at 70 C inside and Starlink + Pi put 34 to 40 W in. Seeded 85 C air: the script passes, 14 lines change. Dc at 8.44 A (the 8 A state into one pack, file 4.1) is not in the table: 51 mV at 25 C, full conduction, about 0.7 W hot [calc]. Settles: copper area per FET from the packed module; a row at 8.44 A.

**M2. Idle: PWR-010 is not met and the checks are written so that they pass.** Gated worst case 1094 / 1362 uA against 1000 uA (file section 7, "OVER"). The asserted checks are "typical under 1 mA" and "worst not more than 5 % of the line above today's": limits chosen by the author. Fallback levels not computed (H4).

**M3. With the loads off the bank reads a body-diode drop low.** 0.44 to 0.62 V at 1 to 50 mA, falling about 0.18 V hot (file 1.7). The INA228 on BAT_BANK then does not read pack voltage; on LiFePO4 that is most of the usable curve. Reconnect thresholds and the port presence rule (`port_switch.md` section 8, "within 0.2 V of the bus") use that reading. `low_voltage.md` 3.3 not re-run; the file admits the always-on rail can drop out 0.45 V before the pack does.

**M4. Earlier M2 (current sensing): narrowed, not closed.** The rule "A-pair = IBAT - ports, held to 2.82 A" reproduces (3.45 - 2 x 0.104 - 0.05 x 8.44). It rests on a 5 % IBAT ADC accuracy that is ASSUMED, on an ADC "only valid for DC states", sampled while MPPT runs. Firmware only. Cost stated: about 44 W ceiling with both A packs fitted.

**M5. Earlier M3 (BAT_BANK bulk): narrowed.** Four 10 uF 50 V ceramics, about 15 uF at bus voltage, no polymer. `battery_side.md` section 6 not re-run. An all-ceramic bus on 0.3 to 0.6 uH leads has no damping part.

**M6. Earlier M4 and M6: bench only, unchanged.** Hand-over repetition needs pack data that is still NOT ON FILE. A shorted Dd or Dc on an A pack is still silent; test points are added, visibility in service is not.

**M7. Earlier M8 (residual current): narrowed at 25 C only.** 10 uA maximum at 60 V, 25 C and 250 uA at 125 C confirmed (NTMFS5C670NL p.2). Bleed check 3 x 10 uA x 220 k = 6.6 V reproduces; at 250 uA it does not hold. Nothing for 45 to 70 C. Humidity is not in T1: on the DBV, GATE (pin 5) is beside CATHODE (pin 4) at 0.95 mm, and with a diode blocking that pair carries the pack-to-pack difference.

**M8. Earlier M9: open.** D-024 has no requirement ID or acceptance figure in `requirements.json` (searched: no hit). Pack types unconfirmed. The file notes that a 10 uA acceptance figure would change the A-pack Dd part.

**M9. Earlier H3: closed for part selection, with two reservations.** Confirmed at the datasheets: NTMFS5C670NL 5.1 / 6.1 mohm at 10 V, 7.0 / 8.8 at 4.5 V, Vth 1.2 to 2.0 V, +/-20 V, Ciss 1400 pF typ (p.1, 2); BSC027N06LS5 2.3 / 2.7 mohm, Vth 1.1 / 1.7 / 2.3 V, Ciss 3300 / 4400 pF, 536 A pulse, 150 C (p.3, 4, 5); rules on p.17. Reservations: (a) "inside" is by the 25 C maximum reaching into the window; hot, the A-pack Dd at 7 A is at 60.6 mV, above the 57 mV full-conduction maximum (p.6), so it is not a regulating diode at its nominal current; (b) light-load stability is still bench T12, as the file says. Gate-charge maxima and the VCAP bias factor are assumed.

**M10. Layer count.** The change does not force more than 4 layers, but it removes the argument `layer_count.md` uses: "Bottom: second copy of the high-current shapes". There are now two buses along the battery strip (BAT_BANK at up to 15 A, CHG_BUS at 8.5 A) and four PKn nodes between them; one bus must cross the other's branches, so each gets one layer. `layer_count.md` says inner copper (0.0152 mm) carries about 3 A at most and 15 A needs 8.3 mm on one 1 oz layer. No width, via count or crossing is given for the five new nets. `layer_count.md` itself still describes a 70 x 100 mm board with a boost. Two layers: no, more clearly than before.

**M11. Sourcing.** BSC027N06LS5ATMA1 stock 1,519 (file, live lookup 1 Dec; not re-checked by me): above the 500 rule, thin. Three new Extended part numbers. Eight LM74700QDBVRQ1 at 2.62 USD. Footprint for the BSC027N06LS5 unchecked.

**M12. Earlier M7 (dawn defaults): closed as a requirement, not as hardware.** Table in 3.5 agrees with the pages I read (p.23 Table 6-3). Harvest and correct termination now depend on a write that must succeed every morning.

### LOW

- L1. No drawing. The circuit is one sentence in section 2 and a table in 8.2; Dd / Dc are not tied to Q305 / Q306 until 8.2.
- L2. Status wording differs between the top table ("OPEN (narrowed)") and 8.1 ("NARROWED"); same meaning. Both are fixed strings in the generator (lines 1010 on), not computed.
- L3. Dd EN is VLOAD behind 10 k. EN minimum is -0.3 V with ANODE positive (p.5). A negative kick on VLOAD at load turn-off is current-limited to under 1 mA by R314; not analysed.
- L4. 0.1 V arm window (file) against 0.2 V (`port_switch.md` section 8).
- L5. Window (a) decay of 0.23 s reproduces ((1.1 + 0.11) uF x 12.4 V / 66.2 uA). It ignores U302's own 80 / 130 uA when the loads are on, which only shortens it.
- L6. Option (b) omits EN_PRECHG = 0 (p.24).
- L7. Wake-up 10.4 / 24.7 ms reproduces (p.13 equation 1, p.7). The "30 ms after LOAD_EN" rule cannot hold with the force-on jumper JP601 and no firmware; cost is a body diode at up to 6.5 W for 25 ms: harmless, unstated.

## Status of the earlier findings

| Earlier | File says | My reading of the evidence |
|---|---|---|
| H1 charger on isolated rail | open, narrowed | **Narrowed, open** (H3). Fallback defined but faulty (H4) |
| H2 reversed pack | open, narrowed | **Open.** Night case closed at 25 C on maxima. Daylight case not supported as written (H1); procedure lacks a wait time |
| H3 diode FET | closed on paper, T12 left | **Closed for selection**, two reservations (M9) |
| H4 area | open, narrowed | **Open** (H6) |
| H5 schedule | not addressed | **Open** (H7) |
| M1 load while charging | closed | **Closed.** Two-regime table reproduces (8.27 A x 28.9 mohm + 3.45 A x 28.9 mohm = 0.34 V) |
| M2 sensing | closed as a rule | **Narrowed** (M4) |
| M3 bank bulk | narrowed | **Narrowed** (M5) |
| M4 hand-over | bench only | **Open, bench** |
| M5 EN gating | narrowed | **Narrowed**; creates M3 and part of H4 |
| M6 silent shorted FET | bench / production | **Open** |
| M7 dawn defaults | closed as requirement | **Closed as a requirement** (M12) |
| M8 residual current | narrowed | **Narrowed at 25 C** (M7) |
| M9 requirement, packs | owner | **Open** (M8) |

## Answers to the brief

**2. Numbers.** Reproduce: R5 windows, loss and Tj table, VCAP 0.137 uF, wake-up times, window (a) decay, R-C event table, today's-circuit table, clamp I2t (220 A: 201 A2s; 50 A: 10 A2s; fuse 102 A2s typical melting, `littelfuse_lpmini_0891.txt` line 43), restart cycle, bleed, no-firmware charge current, idle table (spot), area sums. Do not hold: the event duration and what it stresses (H1); the body-diode rows have no temperature (H2).

**3. Change list.** Not complete, not safe to apply: H5.

**4. Fallback.** Not enough as written: H4. Level 2 with the Dc controllers disabled and R141 / D141 dealt with would be today's circuit; that rework is not specified and today's circuit does not meet D-024.

**5. Bench before order:** 3.4 items 1 to 5 plus all-packs-cut-off start and EN_PRECHG = 0; Level 1 on the same rig, loads off, no firmware; T12 at 1 mA to 1 A with both FETs; T8 with a real pack and real leads on sacrificial parts, scope on BATA_F, HUB_RB_SRC, CHG_BUS, SRN; body-diode conduction at 3.45 and 7 A with a thermocouple; T1 at 70 C and after humidity soak; T7 with real packs. **On paper now:** owner picks four connections / three / wings-only (section 5); owner accepts or refuses the PV-unplug rule with a wait time; per-A-pack sense yes or no (it answers H2 detection, M4 and M6 at 143 mm2); BATA_F clamp; dock controller supply net; pin-numbered change list; Gate 1 date.

## Ratings

- **Readability: MINOR.** Nets are named (CHG_BUS, PK_A1, PK_A2, P1_PK, P2_PK) and every part has a role in 8.2. No drawing; the dock controller move names no net; Dd / Dc aliases.
- **Correctness: SEVERE.** No pin numbers for eight new ICs (DBV table is p.3, not cited). BQ25756 SRN / SRP taken outside p.6 limits by the file's own table; LM74502 SRC / VS (p.4) not examined. The BQ25756 is used away from Figure 7-1 (battery not on the sense node) with no vendor document behind it. Reverse polarity on the battery inputs still needs an owner exception. Idle budget over 1 mA. PV input and Pi rail not touched.
- **Placement: SEVERE.** Area is courtyard x 1.75 to 2.0; no module packed; base board fails 5 to 6 of 34 checks on envelope v5. Path order is sensible on paper (stage, PKn, Dd to bank, Dc from charger rail); nothing is placed.
- **Layer count: MINOR.** Still 4 layers, but the "second copy on the bottom" argument no longer holds for two buses (M10). Two layers would not work.
- **Field survival: SEVERE.** H2 (5 to 8 W silent single fault in a sealed box). Pack-to-pack leakage hot and wet not shown; DBV pin spacing; coating is assumed, not stated. Normal-operation thermal margin is adequate on the assumed 60 K/W.
- **Reuse: MINOR.** Each diode is TI's Figure 10-1 with the p.17 rules, source noted. No reference exists on file for a charger behind per-pack ideal diodes, for anti-parallel LM74700 pairs (Level 1), or for the Q304 clamp the event relies on.

## What I verified and found correct
- LM74700-Q1: absolute maxima (p.5), V(AK) 13 / 20 / 29 mV, full conduction 34 / 50 / 57 mV, reverse -17 / -11 / -2 mV, IQ 80 / 130 uA, shutdown 0.9 / 1.5 uA, EN thresholds, gate currents (p.6); pump 162 / 300 / 600 uA, UVLO release 5.8 / 6.6 / 7.7 V, CATHODE sink rows, 0.45 / 0.75 us and 1.4 / 2.6 us (p.7); equation 1 (p.13); body-diode conduction in shutdown (p.15); selection rules and TI's DMT6007LFG example (p.17).
- BQ25756: -0.3 V on SRP, SRN, FB, FBG; 0.3 V SRP to SRN; SW -2 V (p.6); 80 uF (p.7); VBAT_SHORT (p.9); charge cycle, defaults, supercapacitor settings (p.23, 24); BAT_OVP text (p.33). No trickle current value anywhere in the text.
- NTMFS5C670NL and BSC027N06LS5 figures listed in M9; NTMFS5C670NL 440 A / 10 us, 17 A at TA 25 C, 41 K/W, 175 C; IDSS 10 / 250 uA.
- FSV12100V IFSM 220 A; PMEG10010ELR IFSM 50 A; fuse typical I2t 102 A2s.
- The generator reproduces the stored file byte for byte (43 checks).
- No DC path between packs in B01, B03, B04, B07 under the proposed nets other than FET leakage and controller pin currents.

## What I could not verify
- BQ25756 start and regulation on a capacitor-only rail; E2E pages (HTTP 403).
- LM74700 light-load stability; anti-parallel operation.
- Lead and pack inductance, pack internal resistance, pack protection timing: none on file. My inductance figures are estimates.
- Q302 avalanche capability above 50 A; body-diode drop of any FET above 30 to 50 A; polymer reverse rating.
- LM74502 behaviour with VS negative (D-017's own open item).
- FET leakage at 45 to 70 C and under humidity.
- JLC stock and prices on the day; BSC027N06LS5 footprint.
- Whether one connection packs. No layout file was opened.
- `port_switch.md` with the controller on the port side; `battery_side.md` 6; `low_voltage.md` 3.3: not re-run by anyone.

## Checks of the checkers
- Re-ran a copy of `pack_isolation_a1.py` under `out/tmp/critic/`: output identical to the stored `.md`.
- Seeded faults in the copy (one at a time). **Caught:** Vth max 2.8 V; Rth 100 and 150 K/W; NTMFS5C670NL IDSS 60 uA; U301 IQ 8 uA; placement factor 2.6; Q304 collector current 20 mA and 10 mA. **Not caught:** air 85 C (passes, 14 lines change); Dc pulse rating 100 A (passes: the pulse rating is never asserted); polymer ESR 5 mohm (passes); charger body-diode drop 0.1 V (passes: SRN / SRP verdict is reported, not asserted, as the file says).
- The script is a real improvement on its predecessor: it can fail. Its limits are partly the author's own (10 % of the envelope, +5 % on idle, 10 x on the clamp). The status table and every "CLOSED" are fixed strings.
- Scratch files deleted.

## Scores (out of 10)
- Electrical correctness: 6. Topology and part figures check; the fault event and the fallback do not.
- Protection and safety: 4. One new silent thermal fault class, one fault event that ends in the stage's own parts, an exception text that is incomplete.
- Thermal: 6. Normal operation fine on assumptions; body-diode case not done.
- Manufacturability: 4. 72 placements with no packed module on a board that does not pack; unchecked footprint; three new extended parts.
- Testability and bring-up: 6. Test points and links are in; Dc cannot be disabled; A-pack faults invisible.
- Documentation and traceability: 8. Sources by page and line and they check; assumptions listed up front; no drawing, no pin numbers.
- Schedule realism: 2. Gate 1 is today; bench, re-runs and packing all precede a netlist.

Outside sources: TI SNOSD17G (LM74700-Q1), SNOSDE5A (LM74502), SLUSEN5A (BQ25756), onsemi NTMFS5C670NL/D Rev. 1, Infineon BSC027N06LS5 Rev. 2.2, all from `refs/datasheets/`. TI E2E thread titles from a web search, pages not opened: e2e.ti.com threads 1451199, 1446134, 1449786, 1357460.
