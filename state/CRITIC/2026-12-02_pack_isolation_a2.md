# Critic report: pack isolation, class A1, second pass (`state/calcs/pack_isolation_a2.md` and `.py`), 2 Dec 2026

**Verdict: NOT FIT for netlist capture. NOT FIT to apply the B04 fragment or the V4 (four-pack) list to the block files. FIT as a review-branch proposal for B01 + B03 in the V3 form only, and as the basis for the owner's decisions after the question list is corrected (finding M1). Findings: 0 critical, 8 high, 10 medium, 6 low.**

The file is honest: its own status table closes nothing, and I agree with every status it gives H1 to H7. The pin-level list is correct against both datasheets and against the block files as they stand. With every part healthy I found no pack-to-pack path in any firmware state. Three things the file does not say: the guarantee does not survive one shorted FET and the file's own mitigation doubles that exposure; a wing whose protection has cut off can no longer be recovered by the board; the Dc body-diode temperatures are on the typical diode curve and are over the maximum on the datasheet's maximum. The area claim has no layout behind it and the board it lands on fails its floorplan inside the frozen envelope.

Scope read: `pack_isolation_a2.md` and `.py` in full (run, compared, seeded); `CRITIC/2026-12-02_pack_isolation_a1.md`; `pack_isolation_a1.md` section 5 and the rows cited; `pack_isolation.md` sections 2, 3.3, 3.5, 3.6; `DECISIONS.md` D-017, D-022, D-024, D-026; `B01_charger.yaml` (battery side), `B03_hub.yaml` and `B04_ports.yaml` in full, `B07_always_on.yaml` nets, the VLOAD / VBAT_SYS / BAT_BANK pins of every block; `state/refs/VENDOR_REFERENCE_DESIGNS.md` sections 0 and 10; `requirements.json` PWR-010; `out/V6_D94_check.txt`, `out/V6_D96_check.txt`; `board_envelope_v5.json`; ground truth sections 16.1 to 16.6. Datasheet text at the page (`pdftotext -layout`): LM74700-Q1 SNOSD17G p.3, 5, 6, 7, 14, 15, 22; LM74502 SNOSDE5A p.1, 3, 4; BQ25756 SLUSEN5A (text file: deglitch table, charge cycle); NTMFS5C670NL p.1, 2; FSV12100V p.1, 2. `PROGRESS.md` not used.

## Findings

### HIGH

### H1. The guarantee does not survive one shorted diode FET or one gate stuck high, the fault is silent on the A packs, and the second Dd per pack doubles the number of FETs that can cause it. Not put to the owner. (New.)
Evidence, as node lists (merged netlist built from the three block files plus the section 1.3 fragments; only these parts bridge a pack node to a rail):
- Q305 or Q306 shorted drain to source: `PK_A2 -> Q325/Q326 (channel, forward) -> BAT_BANK -> Q305 (short) -> PK_A1 -> Q302 -> Q301 -> F301 -> pack A1`. Any higher pack charges A1. Limit: F301 10 A and the pack's 7 A protection. LF-H maximum charge is 3.45 A (file constant `I_CHG_LFH`).
- Q307 shorted: `pack A1 -> PK_A1 -> Q307 (short) -> CHG_BUS -> Q327 / Q405 / Q435 (forward, EN is fed from CHG_BUS so they are enabled) -> PK_A2 / P1_PK / P2_PK`. A1 charges every lower pack. CHG_BUS is then alive all night: R143 takes 0.65 mA, the four polymers and the charger pins return to the battery (up to 1092 + 34 uA, file 4.1), and the D-017 windows exist again at night.
- The file, 2.2 row M2: "a SHORTED FET (packs joined) is twice as likely and as silent as before". Section 8 "What the owner has to decide" has five items; none is this.
- V4: 12 diode FETs, 8 of them Dd. V3: 9 and 6. A MOSFET that has overheated fails short; H2 below is a route to that.
- Detection on file: none for A1 / A2 ("A1, A2: nothing", `pack_isolation_a1.md` 4.2, unchanged). Not used by the file: a shorted Dc shows as CHG_BUS above zero at night, which the charger's battery ADC could report; a shorted Dd on a dock shows as port charge current with the charger off.
- Production: T13 switches each controller off and looks for a body-diode drop. It finds opens. The per-position reverse-block test (drive BAT_BANK or CHG_BUS, read TP307 / TP327 / TP404 / TP434) is only implied by "T1: pack-to-pack leakage".
Why it matters: D-026 says "not be ABLE". On this list that is true for a fault-free board. One silent part failure turns it into "able, unlimited, unnoticed" for the rest of the deployment.
What settles it: an owner decision in plain words: must the guarantee hold with one failed part, yes or no. If yes: series redundancy or a detection path, costed. If no: a reverse-block test of every position on every board, and the night CHG_BUS reading in firmware.

### H2. A single open in a Dc gate drive: the file's temperatures use the typical body-diode curve. On the datasheet maximum every Dc row is over 175 C, including the row the file calls "inside". The end state is a shorted FET (H1). (Earlier H2: status NARROWED, agreed; Dd closed on paper for one open, Dc open.)
Evidence:
- Recomputed with the file's formula, T = (Ta + Rth I (Vf25 + 25 k)) / (1 + Rth I k), 60 K/W, 70 C: 7 A 236 / 286 C; 3.45 A 171 / 191 C; 2.32 A 143 / 154 C. Matches section 2.1.
- NTMFS5C670NL p.2: VSD 0.9 V typical, 1.2 V maximum at 25 C. The file uses the typical Figure 10 curve only ("no maximum except 1.2 V at 35 A", header list). With +0.3 V on the same formula, 1.8 mV/K: 2.32 A gives 176 C, 3.45 A gives 216 C [calc]. The "Dc, no firmware, R114 22.6 k: inside" row does not hold on the maximum.
- Surviving FET of a Dd pair: 7 A x 6.1 mohm x 1.42 = 60.6 mV, 424 mW, 95 C; 10 A: 132 C. Reproduced. Rests on 60 K/W, ASSUMED. Seeded 100 K/W: the script stops at 195 C.
- Datasheet 41 K/W needs 650 mm2 of 2 oz copper per FET (p.1 note 2). Twelve FETs would need 7800 mm2: 35 % of the envelope.
Why it matters: a 5 x 6 mm part at 176 to 216 C on FR-4 in a sealed box beside lithium packs, with the station still charging. Ground truth 16.5.
What settles it: owner question 3 restated with the maximum-Vf numbers; bench step 8 of 5.3 with a thermocouple; one more row in 2.2 for a Schottky across each Dc (the FSV12100V is on file: 0.485 V typical at 5 A, p.2; about 1.6 W at 3.45 A in a TO-277 against 2.6 to 3.6 W in the FET), with its hot leakage counted as a pack-to-rail path. Not evaluated by me beyond that arithmetic.

### H3. The charger on a rail with no battery: OPEN, agreed. Daily condition, no vendor document, no bench result. (Earlier H3.)
Evidence:
- BQ25756 text: tRECHG_DGL 200 ms (deglitch table); recharge at 97.6 % of the FB target; termination current 10 % of the ICHG pin. No trickle current value anywhere. Confirmed.
- Restart period recomputed: 0.323 V window; rail load 0.98 to 2.5 mA from the file's own items (R143 0.61 mA, FB divider 48 uA, four enabled Dc controllers 0.32 to 0.52 mA, leakage); 18 to 76 ms to the threshold; plus 200 + 220 + 40 ms: 0.48 to 0.54 s. Matches 5.1.
- Not in the file: the rail keeps falling during the 200 ms recharge deglitch, 0.85 to 3.6 V more at 4.2 to 18 V/s [calc]. Each restart is a current step of up to the pin default into 138 to 231 uF, 13 to 23 V/ms at 3.18 A [calc], caught by the packs through Dc. With firmware down and the packs full that is 80,000 to 90,000 restarts in a 12 h day [calc].
- BQ25756 Figure 7-1 has the battery on SRN and FB. Here it is not. No TI document on file covers it; `VENDOR_REFERENCE_DESIGNS.md` "Not found": no BQ25756 solar reference beyond the EVM.
What settles it: 5.3 steps 1 to 7 on the EVM. Nothing on paper can.

### H4. A wing whose protection has cut off cannot be recovered by this board. (New. Part of earlier H5.)
Evidence:
- 1.3 / 1.4: U401.5 (VS, SNOSDE5A p.3) moves to P1_PORT. A pack in cut-off cannot source current; `port_switch.md` line 370: "A pack in BMS cut-off reads 0 V". U401 then has no supply and cannot enhance Q401 / Q402 whatever firmware does.
- Path that would be needed: `CHG_BUS -> Q405 -> P1_PK -> R401 -> P1_SH -> Q401 (off, body diode blocks) -> P1_SRC`. No bypass exists. `pack_isolation.md` section 6 listed "copy of Q303 / R303 / R306 / R307 per port ... lets the charger wake a wing in cut-off" as optional. It is not in the a2 list and not mentioned.
- The 1.4 option table says of the chosen option "Alive whenever a wing is on the port". True only for a wing that is not in cut-off.
- The A packs keep their bypass: `CHG_BUS -> Q307 -> PK_A1 -> Q303 -> R303 -> BATA_F`. Checked in the merged netlist.
- Today the same wing is refused by a firmware rule; the hardware could do it. After the change the hardware cannot.
Why it matters: after a dark week every pack is at cut-off. The A packs come back with the sun (if H3 passes). Both wings, half the bank in V4 and two thirds in V3, stay dead until a person swaps them. Ground truth 16.6 "flat-battery recovery works".
What settles it: a decision: a bypass per port (costed, with its own reversed-wing analysis), or a written limit in `FIELD_SERVICE.md` and the acceptance test. `port_switch.md` re-run either way.

### H5. Reversed A pack in a D-017 window: NARROWED, agreed. Two numbers in the new analysis are not supported and one limit is missing. (Earlier H1.)
Evidence:
- I re-implemented the event (series R-L, 231 uF, floor, Q304 base current computed, 211 nC). All nine rows reproduce: 861 / 565 / 469, 418 / 329 / 284, 257 / 224 / 203 A peak; 624 to 128 A at opening; 10.9 to 33.7 us; 0.4 to 66 mJ; 5.3 A2s largest.
- Sensitivity not in the file: L 1.0 to 2.0 uH, zero-ohm pack: 396 to 304 A at opening, 78 to 92 mJ, clamp 37.5 to 33 V. hFE 15: opens after 81 us, I2t 1.7 A2s. Both still inside the D306 and fuse checks.
- **CHG_BUS floor.** The file assumes -1.0 V. FSV12100V: 0.485 V typical at 5 A (p.2); the file's own 12 A figures are 0.598 / 0.670 V: about 15 mohm of slope. Extended to the event currents [my estimate] the rail is at -2.2 V (50 mohm pack) to -7.6 V (bound), not -1 V. Above two body-diode drops the charger's Q103 / Q104 and R102 share the current. "D107 takes the current off the charger's FETs and R102" (3.3) is not shown. Polymer reverse voltage is then volts, not 1 V; rating still NOT ON FILE.
- **Missing limit.** LM74700-Q1 CATHODE to ANODE minimum is -5 V (p.5 absolute maximum). Across U304 that is the Dc drop: 861 A x 6.1 mohm = 5.3 V at 25 C maximum, 7.5 V hot; 565 A: 3.4 / 4.9 V [calc]. Exceeded in the bound row. The first pass had this row at an assumed 2.0 V; a2 section 3.2 and the exception text 3.4 do not have it. U304 / U324 are not named among the parts that can die.
- Agreed as written: Q302 and U301 VS held by D306 on an extrapolated clamp line (seeded slope x 2: script stops); U301 SRC, Dc and Q301 pulse current not held under about 82 mohm of pack; BQ25756 sense pins not protectable.
- The exception is a field procedure ("unplug the PV connector and wait 30 s") on a station serviced by non-engineers. 8.8 s decay reproduced with R143 22 k; seeded 220 k: script stops at 53 s.
What settles it: bench T8 on a real pack and leads with sacrificial parts; the LF-H resistance and protection timing; the exception text with U304 / U324 added; the owner's signature or refusal.

### H6. Area and placement: OPEN, agreed, and worse than the first pass. No module packed; the base board does not pass inside the frozen envelope. (Earlier H6.)
Evidence:
- Courtyard sum recomputed by hand: 12 x 68.8 (FET, controller, capacitor, resistor, pad) + 52 + 25 + 175.5 (six links) + 131 (two SMC) + 39.6 + 38.7 + 4.3 + 42.3 = 1333 mm2. Matches 1334 (V4). V3 = V4 minus 21 parts: 73 placements, confirmed.
- `board_envelope_v5.json`: area 22010 mm2, band Yb 0 to 94. `out/V6_D94_check.txt` (the envelope depth): "RESULT V6_D94: FAIL (overlap, access, corridors, shared nets, metal)", fill 59.7 % boxes, 67.7 % with corridors, with b12_boost_a, b13_spares, conn_spare and ui_env already dropped. `out/V6_D96_check.txt`: "FAIL (corridors, shared nets)" at a depth 2 mm outside the frozen band.
- The file's claim: 2335 to 2668 mm2 placed (V4, 10.6 to 12.1 %), 1774 to 2027 mm2 (V3). Added to 59.7 % that is 70 to 72 % boxes before any new corridor [calc].
- No layout has a CHG_BUS corridor. The charger sits at Xb 5 to 60, dock L at Xb 141 to 147 (check file, connector spans): about 140 mm of 8.5 A bus past four pack positions, beside BAT_BANK at 15 A. `corridors` already fails on a 300 mm lane.
What settles it: one packed connection from the layout owner and a floorplan round with three of them that passes at Yb 94. Until then "fits" is not shown for V3 and is unlikely for V4.

### H7. Fallback levels: NARROWED, agreed. Level A is stated to the owner without its number, and the external-charger fallback of ground truth 16.4 leads to it. (Earlier H4.)
Evidence:
- Level A path in V4: `pack A1 -> PK_A1 -> JP103 -> CHG_BUS -> Q327 -> PK_A2 -> Q322 -> Q321 -> pack A2`. No port, no trip, no firmware control (A stages have none). Limit: A1's 7 A protection against A2's 3.45 A maximum charge. The 4.2 table says "limited by nothing but the pack protections"; owner question 4 says only "pack A1 can then charge the others".
- 4.3: an external charger that must see a battery first "will see none on CHG_BUS: for such a charger fit JP103 first (level A)". Ground truth 16.4 names a Genasun GV-5. Whether it needs a battery to start: not verified by me. If it does, REL-007 as built breaks D-026 in one direction.
- Level A has no bench result (file says so). Two firmware builds "stated, not designed".
- The three review numbers of 4.1 reproduce (0.323 V window against 0.44 V; 13 mV / 2 mohm = 6.5 A).
What settles it: 5.3 step 7; the level A row with "up to 7 A into a 3.45 A pack, V4" in the owner question; the external charger's start condition from its manual.

### H8. Schedule: OPEN, agreed. (Earlier H7.)
Gate 1 is today. Before a netlist: an EVM afternoon, T8, a packed module, a floorplan round, `port_switch.md`, `battery_side.md` 6, `low_voltage.md` 3.3, `layer_count.md`, `_shared.yaml`, `derating.md`, the B01 side of stage 2. D-025 is a proposal, not a ruling.

### MEDIUM

**M1. The owner's question list is incomplete and one item is understated.** Missing: (a) single-fault tolerance of the guarantee (H1); (b) wing recovery (H4); (c) the three-FET A-pack form, `pack_isolation_a1.md` section 5 row (ii): Dd from BATA_F straight to BAT_BANK, which removes the stage pair's 132 to 204 mW from the discharge path and the D-017 window on that side. Its stated cost was the BATA_F TVS. That TVS (D306) is now in the list anyway. The form is not carried into a2 and not costed again; (d) question 5 offers "accept the idle current" without saying PWR-010 fails today as well and by how much each variant moves it (+38 to +64 uA: the file has the number, the question does not); (e) question 4 lacks the level A current (H7). Fair as written: questions 1, 2, 3 apart from the numbers in H2 and H5.

**M2. Checker gaps.** The ANODE / CATHODE check compares two fields written by the same `diode()` call. It catches a swap of pins 4 and 6 in the pin map, not a wrong datasheet reading. Seeded and NOT caught: pins 1 and 3 swapped (VCAP / EN); VCAP capacitor to GND instead of ANODE; a Dd EN resistor fed from PK_A2. There is no path search on the merged netlist; "no pack-to-pack path" is asserted on the generator's own model. I built the merged netlist separately (below).

**M3. LM74502 SRC above VS with VS positive.** p.4: "SRC to GND, V(VS) > 0 V: maximum V(VS)". With VS on P1_PORT and current flowing board to wing, SRC is above VS by 10 mV at 7 A (file 1.4). By day on an OFF port with no wing: `P1_PK (rail level) -> Q401 leakage -> P1_SRC -> D403 -> P1_PORT -> R412 / R413 / R414 (496.5 k)`: SRC above VS by a Schottky drop at microamps. Both are formally outside the table. The A stage has the same condition today. Needs TI's word or a bench soak, not an assumption.

**M4. Idle: OPEN, agreed.** PWR-010 fails on the worst column in all four rows. `extra_stage2_d322 = 0.0` is hard-coded: D322's leakage (1 to 7 uA on the file's own figures) is left out of V4. Hot leakage (250 uA per FET at 125 C, p.2) has nothing between 25 and 125 C; twelve FETs.

**M5. Charge current per pack has no hardware limit.** The lowest pack clamps the rail and takes the whole charger current: 8.44 A in the 8 A state against 3.45 A. With a blank MCU the pin default (3.18 A with R114 16.5 k) is under it. With firmware it is a firmware rule on an ADC whose accuracy is not on file (earlier M4, open).

**M6. Two controllers on one position.** On paper they do not fight: both see the same V(AK); the one with the lower regulation threshold (13 to 29 mV, p.6) drives its FET fully on and the other stays off until I x RDS(on) reaches its own threshold, about 2 to 5 A [calc]. "Each FET carries half" (2.2) is wrong below that; the total loss bound (7 A x 29 mV = 203 mW) holds. Reverse turn-off is independent in each (0.45 / 0.75 us, p.7). No TI figure for this arrangement: bench T12 stays.

**M7. Bank reads a body diode low with the loads off: OPEN, agreed.** Dd is in shutdown whenever VLOAD is off. `low_voltage.md` 3.3 not re-run.

**M8. V4 cannot be captured from this list.** Stage 2's NTC input and comparator are in B01 and are not in the list; the references that study proposed are taken. C305 / C325 100 V: in prose only; the stage-2 table prints C325 as "47 nF 10% 50 V"; no part chosen.

**M9. Layer count: OPEN, agreed.** BAT_BANK (15 A), CHG_BUS (8.5 A) and three or four PK nodes on one strip. No width, crossing or via count. `layer_count.md` not re-run.

**M10. D-026 still has no requirement ID or acceptance figure** (`requirements.json` searched: no hit). Without a microamp figure the leakage tests have no pass line.

### LOW

- L1. C309 / C329 / C413 / C443 are "1 uF 50 V X5R 0603" on a 14.6 V node beside FETs: X5R ends at 85 C, the file's own hot-air column. Bias-derated value not given.
- L2. CHG_BUS has no TVS of its own; its upward clamp is D301 through a Dc and a Dd. Not stated. Class says 26.0 V.
- L3. Gate hold-off: p.15 says GATE is internally connected to ANODE when EN, VCAP or POR conditions are not met. Nothing is said for ANODE below POR (an off dock node at night with BAT_BANK on the drain). No pack is on that node; cost is idle current at most. Not on file.
- L4. SSZT272, SLYT803B, TIDUEB2A (TI material on two batteries through LM74700) are listed in `VENDOR_REFERENCE_DESIGNS.md` as "found but not read". The Dd half of this circuit is that material. Still unread.
- L5. `B01_charger.yaml` TP112 note still says VBAT_SYS; the list moves the pin, not the note text.
- L6. D403 / D433 put a Schottky's reverse leakage (hot: tens of microamps and more) across an OFF port in place of Q402's leakage. Wing to loads only; not a pack-to-pack path.

## Answers to the brief

**1. Status of H1 to H7.** Agreed in every case.

| Earlier | File | Mine | Deciding numbers recomputed |
|---|---|---|---|
| H1 reversed pack | NARROWED | NARROWED | nine rows reproduce; floor -1 V unsupported; -5 V CATHODE to ANODE missing (H5) |
| H2 body diode | NARROWED | NARROWED; Dc worse than stated | 236 / 286 C at 7 A, 171 / 191 C at 3.45 A reproduce; 176 and 216 C on maximum Vf (H2) |
| H3 empty rail | OPEN | OPEN | 0.48 to 0.54 s reproduces; sag in the deglitch and restart count added (H3) |
| H4 fallback | NARROWED | NARROWED | 0.323 V, 6.5 A reproduce; level A current in V4 (H7) |
| H5 change list | NARROWED | NARROWED | pin-correct; holes H4, M8 |
| H6 area | OPEN | OPEN | 1334 / 1014 mm2 reproduce; V6 fails at Yb 94 (H6) |
| H7 schedule | OPEN | OPEN | H8 |

Two LM74700 on one position: M6. Idle: table reproduces from the generator; D322 omitted (M4).

**2. Change list, pin by pin.** LM74700-Q1 DBV, Table 5-1, SNOSD17G p.3: 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE; "CATHODE ... Connect to the drain", "ANODE ... Connect to the source". Section 1.2 and all twelve fragments match: source = pin 6 net, drain = pin 4 net, VCAP capacitor pin 1 to the pin 6 net, pin 2 GND, pin 3 behind 10 k. Capacitors against p.5: ANODE 22 nF, CATHODE 0.1 uF, VCAP to ANODE 0.1 uF minimum: met. LM74502 DDF, Table 5-1, SNOSDE5A p.3: 1 EN/UVLO, 2 GND, 4 VCAP, 5 VS, 6 GATE, 7 OV, 8 SRC: U401.5, C401.2, C402.1 to P1_PORT is VS, the VCAP capacitor's VS end and the VS bypass: correct. VS on the input side is TI's reverse-polarity arrangement (p.1). Every re-netted pin is on its old net in the block files (16 of 16, script check; I confirmed JP101.2, TP112.1, Q302.D, Q303.S, R306.1, D302.K, R401.1, R402.1, U401.5, C401.2, C402.1 by reading).

Paths tested (healthy parts):
- Load bus: `PK_A1 -> Q305 / Q306 -> BAT_BANK -> Q325 / Q326 / Q403 / Q404 / Q433 / Q434 (drain to source: body diode reversed, gate tied to ANODE at -11 mV typical, p.15) -> other pack node`: blocked.
- Charger rail: `PK_A1 -> Q307 (drain to source) -> CHG_BUS`: blocked. `CHG_BUS -> Q327 -> PK_A2` conducts only with the rail above PK_A2, and the rail is fed only by `CHG_BAT -> JP101`.
- Controller pins: ANODE / CATHODE sink to GND (0.9 to 130 uA, 1.7 / 2.2 uA): no pin-to-pin path. EN: `VLOAD -> R314 -> U302.3`, 3 uA sink: VLOAD is downstream of every Dd.
- TVS and Schottkys: D301, D306, D326, D401, D431, D107, D302, D322, D404, D434 all end on GND.
- Body diodes: Q301 / Q302 and Q401 / Q402 are common source, both diodes point away from the source node: blocked both ways when off. D304, D403 parallel the pack-side diode only.
- Bypass: `PK_A1 -> Q303 -> R303 -> BATA_F`: same pack.
- Sense: U402 inputs on P1_PK and P1_SH (one pack); port divider on P1_PORT to GND; U501 on BAT_BANK / VBAT_SYS, downstream of every Dd.
- Bank shunt: `BAT_BANK -> R501 -> VBAT_SYS -> D701 / U601`: loads only.
- Fallback links JP103, JP104, JP302, JP322, JP401, JP431: each is a direct bridge; all DNP. One strip fitted by mistake at assembly is a silent H1 fault. The DNP state must be an inspection item.
Residual: FET leakage (10 uA at 25 C, 250 uA at 125 C per blocking FET, p.2), a reverse pulse of under 0.75 us at turn-off.

**3. Is the guarantee real in every state.** MCU blank: yes; no firmware line reaches a diode gate; EN only chooses between FET and body diode, same direction. Pack at cut-off beside a full pack: yes, leakage only. Charger running or off, loads on or off: yes. One controller dead with gate low: yes for isolation, body-diode heat (H2). **One FET shorted or one gate stuck high: no** (H1). Fallback level A or B fitted: no, by design.

**4. The owner's questions.** The five asked are real and mostly fair. Missing: single-fault tolerance; wing recovery; the three-FET A-pack form of `pack_isolation_a1.md` 5 (ii), now that its TVS is in the list anyway. Understated: level A in V4 (7 A into a 3.45 A pack, no control); the Dc temperature (maximum Vf). Simpler classes the file should have put a row to: a Schottky as, or across, each Dc (FSV12100V on file; `pack_isolation.md` 3.6 dismissed it in one line without numbers); form (ii) above. No TI reference design for a charger behind per-pack ideal diodes is on file; the TI dual-battery LM74700 documents are listed and unread (L4). I opened none of them: SSZT272's page returned the title only.

**5. Bench before a netlist, and what can be decided today.**
Bench, minimum: (1) EVM afternoon, 5.3 steps 1 to 7; (2) step 8, Dc on its body diode at 2.3 and 3.45 A with a thermocouple; (3) T12, two controllers on one position, 1 mA to 7 A; (4) T8 on sacrificial parts with a real LF-H and its leads; (5) LF-H resistance, protection thresholds and timing measured; (6) a dock with VS on the port: short on an ON port, reversed wing, arming a low wing.
Today, on paper: three packs or four (V4 is not capturable anyway, M8; area, H6); whether the guarantee must survive one fault (H1); double Dc, Schottky, or accept (H2); wing recovery (H4); the reversed-pack exception with U304 added (H5); whether level A may ship (H7); a requirement ID and a leakage figure for D-026 (M10); the Gate 1 date (H8).

## Ratings

- **Readability: MINOR.** Section 1.1 now has a drawing; every part has a role; nets are named. The stage-2 table carries a value the prose contradicts (C325). Dd-a / Dd-b / Dc aliases are consistent.
- **Correctness: SEVERE.** Pin mappings correct (SNOSD17G p.3, SNOSDE5A p.3). Voltages: LM74700 -5 V CATHODE to ANODE missed in the event (H5); LM74502 SRC above VS (M3, p.4). Currents: no hardware per-pack charge limit (M5). BQ25756 Figure 7-1 not followed (battery off the sense node), deviation not justified by any vendor document (H3). Reverse polarity on the A inputs needs an owner exception and a field rule (H5); fusing unchanged (F301 / F321 10 A; docks rely on the port trip and the pack). Wing recovery lost (H4).
- **Placement: SEVERE.** The area claim is a courtyard sum times 1.75 or 2.0. V6 fails five checks at the envelope depth and two at 96 mm; no CHG_BUS corridor exists (H6).
- **Layer count: MINOR.** Four layers still plausible; two buses and three or four pack nodes on one strip are not drawn or sized (M9). D-022 rules out six.
- **Field survival: SEVERE.** One shorted FET silently ends the guarantee (H1); one open Dc joint runs a FET at 176 to 216 C (H2); wings in cut-off stay dead (H4); 80,000 to 90,000 charger restarts a day with firmware down, unproven (H3). Megohm nodes: none new on a gate (hold-off is a switch to ANODE, p.15); hot and wet leakage and the coating are still not specified.
- **Reuse: MINOR.** Each diode is LM74700-Q1 Figure 10-1 with the p.5 capacitors; the dock supply is LM74502 Figure 9-1. Not from any reference: the charger behind per-pack diodes, two controllers on one position, the Q304 clamp. TI's own dual-battery documents unread.

## What I verified and found correct
- LM74700-Q1: pin table (p.3); absolute maxima incl. CATHODE to ANODE -5 / 75 V, EN with ANODE negative (p.5); recommended capacitors (p.5); V(AK) 13 / 20 / 29 mV, 34 / 50 / 57 mV, -17 / -11 / -2 mV, IQ 80 / 130 uA, shutdown 0.9 / 1.5 uA, EN thresholds, EN sink 3 / 5 uA (p.6); pump 162 / 300 / 600 uA (p.7); GATE tied to ANODE when not enabled (p.15); body-diode conduction in shutdown (p.15); ORing text (p.22).
- LM74502: pin table (p.3); VS -65 / 65 V; SRC limits for VS above and below zero; EN / OV with VS negative (p.4); reverse polarity from the input side, no reverse current blocking (p.1).
- NTMFS5C670NL: 60 V, 5.1 / 6.1 mohm, Vth 1.2 to 2.0 V, IDSS 10 uA, IGSS 100 nA, VSD 0.9 / 1.2 V, 440 A pulse, 41 K/W on 650 mm2 (p.1, 2). FSV12100V: IFSM 220 A, 0.485 V at 5 A (p.1, 2).
- The generator reproduces the stored file byte for byte (38 checks) on the block files as they stood when I ran it.
- Event table, body-diode table, survivor temperatures, restart period, wait time, courtyard sums: reproduced independently.
- Merged netlist (blocks B01, B03, B04, B07, B10, B12, B13 plus the fragments, both variants): the only fitted parts with pins on two power nodes are the diode FETs and controllers, the stage and port FET pairs with D304 / D324 / D403 / D433, JP101, R401, R431, R501. No fitted part joins two pack nodes.
- V3 drop list: 21 parts, 73 placements.

## What I could not verify
- BQ25756 behaviour on a capacitor-only rail; trickle current.
- LM74700 light-load stability; two on one position; GATE with ANODE below POR.
- LM74502 GATE with VS negative or collapsing; SRC a few millivolts above a positive VS.
- FSV12100V forward drop above 12 A (my -2 to -8 V is two points extended); SMDJ15CA clamp above 123 A; polymer reverse rating.
- LF-H internal resistance, protection thresholds and timing, behaviour in cut-off; lead inductance.
- Leakage of any FET or Schottky between 25 and 125 C, or wet.
- Whether a connection packs; no layout file opened beyond the two check outputs.
- JLC stock on the day for 12 + 12 parts.
- The external charger's start condition (H7). TI SSZT272 body text (page gave the title only).
- `port_switch.md`, `battery_side.md` 6, `low_voltage.md` 3.3, `layer_count.md` under the new nets: not re-run by anyone.

## Checks of the checker
- Re-ran a scratch copy of `pack_isolation_a2.py` (root path patched only): output identical to the stored `.md`.
- Seeded one at a time. **Caught (script stops):** Dd reversed (bank to pack); Dc reversed (pack to rail); a Dd link fitted; LM74700 pins 4 and 6 swapped; board thermal resistance 100 K/W (195 C); TVS clamp slope doubled (Q302 over 60 V); bleed 220 k (53 s against the 30 s rule).
- **Not caught (script passes):** LM74700 pins 1 and 3 swapped (36 lines change); VCAP capacitor to GND (8 lines); a Dd EN resistor fed from PK_A2 (7 lines); air 85 C (42 lines; Dc 3.45 A row becomes 182 / 203 C); CHG_BUS floor -4 V (33 lines); lead inductance 1.5 uH (13 lines); hFE 15 (27 lines). The last four are reported by the file as verdicts, not assertions; the first three are real gaps (M2).
- Status strings are hand-written in the script; the file says so.
- Scratch files deleted. Nothing outside this report was edited.

## Scores (out of 10)
- Electrical correctness: 6. Pins and topology check; one missed absolute maximum, optimistic diode curve, unsupported rail floor.
- Protection and safety: 4. Guarantee is single-fault fragile and silent; reversed pack rests on a field rule.
- Thermal: 5. Normal operation fine on an assumed 60 K/W; the Dc fault case is over the maximum on maximum data.
- Manufacturability: 3. 73 to 94 more placements, six DNP bridges that must stay empty, on a board that fails its floorplan.
- Testability and bring-up: 7. EN pads, PK test points, links and a written bench procedure; no reverse-block production test written; A-pack faults invisible in service.
- Documentation and traceability: 8. Pages cited and they check; unknowns listed up front; owner questions incomplete.
- Schedule realism: 2. Gate 1 is today; bench, packing and five re-runs precede a netlist.

Outside sources: TI SNOSD17G (LM74700-Q1), SNOSDE5A (LM74502), SLUSEN5A (BQ25756), onsemi NTMFS5C670NL/D, onsemi FSV12100V, all from `refs/datasheets/`. TI SSZT272 "Meet Airline Restrictions with Power-path Control for Dual Batteries", June 2023, https://www.ti.com/document-viewer/lit/html/SSZT272 (title only; body not read).
