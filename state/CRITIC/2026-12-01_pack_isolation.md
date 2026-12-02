# Critic report: pack-isolation study for D-024 (`state/calcs/pack_isolation.md`), 1 Dec 2026

**Verdict: NOT FIT for "the owner chooses class A1 and B01, B03, B04 are revised to it" as the study stands. Findings: 0 critical, 5 high, 9 medium, 6 low.**
A1 is the right class for D-024 read as "never". The study is not yet a basis for a netlist change: the charger on an isolated rail is unproven and has no fallback, the reversed-plug windows now end in the charger, the diode FET is a placeholder that breaks the controller's own selection rules, the board has no room shown, and one statement about load current while charging is wrong. The owner can be asked to choose the class today. The netlist should not be revised until H1 to H4 are closed on paper.

Scope read: `pack_isolation.md` and `.py`; `DECISIONS.md` D-017, D-021, D-022, D-024; `B01_charger.yaml`, `B03_hub.yaml`, `B04_ports.yaml`, `B07_always_on.yaml` (nets only); `two_pack_a.md` 3.x; `mixed_bank.md` 4; `idle_budget.md` totals; notes and datasheet text for LM74700-Q1 (SNOSD17G), BQ25756 (SLUSEN5A), BQ25756EVM guide, LM7480-Q1, LM74502, BSC014N06NS; predecessor report C1 and answer B. `PROGRESS.md` not used.

## Findings

### H1. The BQ25756 is moved onto a rail that has no battery on it for part of every day, with about a tenth of the capacitance TI asks for in that condition, and the proposal has no way back.
Evidence:
- Study section 3.1 "Charger side effects" and section 8 call this "the largest unknown of this class" and leave it to bench tests T3, T4. No bench exists.
- CHG_BUS capacitance: C127, C137, C128, C138 = 4 x 39 uF polymer, C122 to C125 = 4 x 10 uF ceramic (`B01_charger.yaml` lines 179 to 185, 267, 272): 196 uF nominal, 231 uF at +20 %.
- BQ25756EVM user's guide, p.9 (`refs/datasheets/txt/bq25756evm_ug.txt` line 405): "When testing without a real battery, connect 2000 uF of capacitance". The study does not cite this line.
- BQ25756 datasheet p.33: BAT_OVP "occurs when the load is removed or the battery is disconnected"; p.23: termination when current is under ITERM and voltage above recharge; p.14: tTERM_DGL 220 ms, tRECHG_DGL 200 ms; p.21 (note 5.10): about 40 ms of switch-node toggling at each start. `bq25756.md` section 12: "Behaviour with the battery absent. No battery-detection feature is described."
- My arithmetic: with every Dc blocked (all packs above the rail, or no pack), the rail is loaded by four LM74700 with EN = ANODE (4 x 80 / 130 uA, p.6), the FB divider (14.2 V / 249 k = 57 uA) and polymer leakage (up to 1092 uA, `idle_budget.md` line 68). 0.4 to 1.7 mA out of 231 uF is 1.7 to 7.4 V/s. The recharge threshold is 97.6 % (0.34 V under target): reached in 46 to 200 ms, plus 200 ms deglitch. So after every termination the charger restarts about 2 to 4 times a second, each time with an INT pulse and a 40 ms compensation run. Today the same cycle takes minutes (the pack holds the node).
- TI E2E threads on "BQ25756 operation without battery" report charge / recharge oscillation and a recommendation to clear EN_PFM and EN_TERM; one reports failure to start with a load and no battery. I could not open the pages (HTTP 403); search summaries only. Not verified.
- POR: datasheet p.20, "A POR occurs when one of these supplies rises above its VOK level, while the other supply is below": with CHG_BUS dead at night this is every dawn. Defaults then: EN_MPPT = 0, EN_TERM = 1, ITERM = 10 % of the pin value = 0.22 A (+/-50 % at this level, p.9), VBAT_LOWV 71.4 % or 66.7 % (the datasheet disagrees with itself, `bq25756.md` concern 5), watchdog 40 s, EN_PFM = 1.
Why it matters: if the charger does not start or does not hold regulation in this arrangement, the station does not charge. There is one spin. Section 16.4 of the ground truth requires a fallback; section 6 of the study adds none (JP101 is simply moved to CHG_BUS).
What settles it: (a) a bench run of T3, T4, T5 on a BQ25756EVM with two LM74700 stages and two packs before the netlist is frozen, or (b) if no bench is possible before order, a fitted-by-option return to today's topology in the netlist (a link CHG_BUS to BAT_BANK and a link across each Dd), plus firmware rules written down: EN_TERM = 0, EN_PFM = 0, INT masked, settings re-written on every PG edge. Owner decision on which.

### H2. A reversed pack inside the D-017 windows now pulls the charger rail and the BQ25756 battery pins below ground, with nothing else holding the node. Argued in the study, not calculated.
Evidence:
- Study 3.1 "Reversed plug": "Dc's body diode still lets the charger rail follow a negative PKn inside those windows: the charger output needs the leakage-return diode and a re-run". Section 8 repeats it as open.
- Dc orientation (study 3.1): source and ANODE on CHG_BUS, drain on PKn. Body diode conducts CHG_BUS to PKn. With PKn at about -14 V the path is GND, Q103 body diode, Q104 body diode, CHG_OUT, R102, CHG_BAT, Dc body diode, PKn, stage, reversed pack.
- BQ25756 absolute minimum on SRP, SRN, FB, FBG: -0.3 V (datasheet p.6). SW2: -2 V DC. Two FET body diodes at fault current put CHG_OUT at about -1.5 to -2 V. The four polymers on that rail are polar.
- The proposed clamp is "PMEG10010ELR class" (study section 6): a 1 A Schottky. The fault current is the pack's short-circuit current through a 10 A fuse (prospective 100 A and more from 14 V over 46 to 141 mohm; the study's own figure for the present circuit is 221 to 902 A, `two_pack_a.md` 1.1). Fuse clearing I2t and the diode's surge rating are not compared anywhere.
- D-017 already records three windows in which the stage is closed on a reversed pack and asks for an owner exception. Under A1 the good packs can no longer feed the fault (true gain), but they can no longer hold the node up either, so the charger rail going negative becomes the certain result of a window event, in daylight and at night.
Why it matters: the consequence of a window event changes from "two fuses blow" to "one fuse blows and the charger IC and its output capacitors have been taken below their limits". The charger is the one part that cannot be reworked easily (VQFN-36) and the board has no second charge path.
What settles it: re-run of `battery_input_stage.md` 4.3 and section 5 with Dc and the charger power stage in the loop: peak current, time to clear, voltage on SRN / FB / SW2 and on the polymers, rating of the clamp. Then the owner's PRT-009 exception text must say what dies.

### H3. The diode FET is not chosen, and the placeholder used for every number breaks three of the LM74700's selection rules. Loss, area, cost and stability claims all rest on it.
Evidence:
- LM74700-Q1 datasheet p.17: "choose (20 mV / ILoad) <= RDS(ON) <= (50 mV / ILoad)"; "recommended to choose MOSFET gate threshold voltage Vth of 2-V to 2.5-V maximum"; "For stable regulation at light load conditions, it is recommended to operate the MOSFET close to 4.5-V VGS"; VCAP capacitor >= 10 x Ciss.
- BSC014N06NS (`bsc014n06ns.md` lines 40 to 52, p.5): RDS(on) 1.2 typ / 1.45 max mohm (rule gives 2.9 to 7.1 mohm at 7 A, 5.8 to 14.5 mohm at 3.45 A: the part is 2 to 10 times too low); VGS(th) 2.1 / 2.8 / 3.3 V (over the 2.5 V maximum); Ciss 6.5 / 8.1 nF, so 10 x Ciss = 65 to 81 nF against a 0.1 uF 50 V X7R that loses capacitance at 13 V bias.
- The study says of this part "it works (always in regulation)". That sentence is fixed text in the generator: I changed the FET to 5 mohm in a scratch copy and the sentence did not change (see "Checks of the checkers").
- TI E2E FAQ "ideal diode controller gate voltage oscillates at light load or no load" and two LM74700-Q1 threads (low-RDS(on) FETs oscillating below about 1 mA to 1 A, cured with a gate resistor or output capacitance with ESR). Pages not opened (HTTP 403); search summaries only. Not verified.
- Where light load occurs here: every Dd at night (0.3 to 1.3 mA total, split over the packs) unless gated; every Dc during taper and after it (termination at 0.22 A total over up to four packs); every Dd on a pack that is giving a small share.
Why it matters: if the gate hunts, BAT_BANK moves by up to a body-diode drop (about 0.5 V) at light load on a bus that has just lost its 196 uF (M3). The always-on buck, the INA228 voltage reading and the charger's taper current measurement all see it. Not destructive, but it is the kind of thing found on the bench after the board is built. Choosing a 3 to 7 mohm FET changes the loss (245 mW at 7 A, 500 mW at 10 A by the study's own figure), the part number, stock and price.
What settles it: a named FET that meets p.17 (RDS(on) window at 3.45 and 7 A, Vth <= 2.5 V, VGS rating >= 15 V, VDS 60 V), its note in `state/datasheets/`, the VCAP value from 10 x Ciss after bias derating, and bench T12 before order or an accepted risk.

### H4. No area is shown for 32 more parts and five new power nets on a board that has no passing floorplan.
Evidence:
- Study section 3.1 area: 118 mm2 of courtyard per connection, 824 mm2 placed for four, "not packed" (section 8). Arithmetic checks (2 x 38.6 + 2 x 11.2 + 4 x 4.5 = 117.6; x 1.75 x 4 = 824).
- The 22306 mm2 it is compared with is "envelope v4" from `PROGRESS.md`; the enclosure session has since frozen envelope v5 (`dome_cad/v2/pcb_envelope/board_envelope_v5.json`). I did not recompute the area of v5.
- Not in the count: the clamp on CHG_BUS, negative clamps on four PKn nodes, five test points, whatever bulk capacitance BAT_BANK needs back (M3), the optional wing bypass, and copper for PK_A1, PK_A2, P1_PK, P2_PK and CHG_BUS at 8.5 to 15 A on a 4-layer, one-sided board (D-022).
- Predecessor report C2: no floorplan passes on the frozen outline; the battery strip is the most crowded part of the board.
Why it matters: A1 can be right electrically and still not fit. D-022 allows dropping one A pack; the study does not say what A1 costs with three connections, or with the Q301-less stage it mentions in 3.6.
What settles it: a packed module for one pack connection (stage + Dd + Dc) checked by the layout owner, and the count for 3 and 4 connections, before the owner is told "about 4 % of the outline".

### H5. Schedule: this is a re-design of three blocks and six calcs the day before Gate 1.
Evidence: study section 8 last line ("Gate 1 is at risk"); its own list of re-runs (`battery_input_stage.md` 4.3, 4.9, 5; `port_switch.md` 5.1, 6, 7, 9; `battery_side.md` 6; `idle_budget.md`; plus `low_voltage.md` 3.3 and `derating.md`, which it does not list); `DECISIONS.md` gate dates 2, 5, 8 Dec; predecessor H9.
Why it matters: Gate 1 on 2 Dec cannot include an A1 netlist that has been calculated and reviewed. Capturing it uncalculated repeats the failure mode in section 12 of the ground truth.
What settles it: a new Gate 1 date given to the owner with the A1 work in it, or Gate 1 held on the present netlist with D-024 recorded as open and blocking Gate 2.

### M1. The study's statement about load current while charging is wrong in general.
Evidence: section 3.1 row "Loads while charging": "taken from the highest pack node, which the charger is feeding." The charger feeds the LOWEST pack node (the Dc with the lowest cathode conducts; same table, row "Charging"). My derivation: let Pc = CHG_BUS - 20 mV and Pb = BAT_BANK + 20 mV; every pack node sits between them. Either all conducting nodes meet at one voltage (then the result equals a hard-parallel bank and the charger does carry the load), or the packs differ by more than I_load x R_hi + I_chg x R_lo and the fullest pack carries the whole load while the whole charger current goes into the emptiest. With 0.1 ohm per branch, 8.27 A of load and 3.45 A of charge that boundary is 1.17 V; with the 28.8 mohm bound it is 0.34 V.
Why it matters: in the split regime a lone LF-H carries 8.27 A (over its 7 A) in full sun, and in the 8 A state the emptiest pack takes up to 8.44 A (245 % of an LF-H's 3.45 A). Neither is worse than today's circuit in amps (I checked: the hard-parallel solution gives the same or more), but the sentence tells the owner the opposite of what happens.
What settles it: correct the row; add the two-regime result to the sharing table.

### M2. "The firmware rule of `mixed_bank.md` section 4 applies unchanged" is not true: the measurement it uses is gone.
Evidence: `mixed_bank.md` section 4 and `two_pack_a.md` 3.2: A-pair charge current = INA228 bank total minus the port shunts. Study 3.1 "Bank current measurement": under A1 the INA228 reads discharge only. The A-pair figure becomes BQ25756 IBAT_ADC minus INA228 minus two INA186 readings (three sensor types; INA186 zero error +/-40 mA each; the charger ADC is "only valid for DC states", datasheet p.30, and is not host-controlled while MPPT runs, p.45). It still cannot see the split between A1 and A2 (M1 split regime gives net zero with 8 A in and 8 A out).
Why it matters: the only hardware-safe ceiling with two A packs fitted is one LF-H's figure (3.45 A, about 49 W) whatever the loads are doing, or per-pack sensing on A. The owner should know which. State of charge by coulomb counting also now needs two instruments.
What settles it: a decision: per-A-pack current sense (parts, area), or ICHG capped at one pack's limit while both A packs are in, with the energy consequence calculated.

### M3. BAT_BANK loses all its bulk capacitance and the study does not say what replaces it; the "largest idle line removed" claim depends on the answer.
Evidence: all eight output capacitors are on CHG_OUT / CHG_BAT (`B01_charger.yaml` 267, 272); study section 8 "what is left for load steps is not counted here". LM74700 needs >= 0.1 uF on CATHODE (p.5); TI's examples use 47 uF (p.18). Study 3.1 credits A1 with removing 1092 uA of polymer leakage from the night budget.
Why it matters: diode hand-over (2.6 us forward recovery, p.7, plus gate charge), a pack protection trip under 8 A, and dish load steps all land on a bus with only the loads' own input capacitors. If polymers go back on BAT_BANK the leakage credit goes with them.
What settles it: `battery_side.md` section 6 re-run for BAT_BANK; the idle table redone with the chosen capacitors.

### M4. Hand-over when a lone LF-H trips can repeat, and the pack data to say how is not on file.
Evidence: study table "Fuller pack carries all of it above 239 mV (bound) / 652 mV (50 mohm)"; I recomputed both (8.27 A x 28.8 mohm = 238 mV; x 78.8 = 652 mV) and the 7 A lines (165 / 452 mV). LF-H protection delay and release: NOT ON FILE (study section 0). With diode-OR the tripped pack is unloaded the moment the others take over, so a protection that releases on load removal re-closes, takes the whole load again (it is still the highest), and trips again.
Why it matters: no brown-out (the next pack takes over through a body diode at once; dip = the voltage difference plus about 0.8 V for microseconds), but a repeating 0.2 to 0.7 V step on a bus that feeds the dish directly (D-022) until the high pack has come down. Worst right after a full wing or a freshly charged A pack is fitted. With one LF-H alone nothing takes over: that is R-009 unchanged.
What settles it: bench T7 with real packs; a firmware load ceiling tied to the number of packs seen conducting (wings: port shunts; A: not observable).

### M5. Gating Dd with EN = VLOAD is needed to stay near the idle budget, is unproven, and still misses 1 mA on the worst column.
Evidence: study idle table, recomputed from its inputs: always-enabled +160 / +260 uA (two A packs) gives case A 691 / 1324 uA; gated 533 / 1067 uA. 1067 > 1000 (PWR-010). Wake-up from shutdown: charge pump is off in shutdown (p.15), so turn-on is 75 us + C x V / I = 0.1 uF x 6.6 V / 300 uA (162 uA minimum, p.7): 2.3 ms typical, 4.2 ms worst; the body diode carries the load meanwhile (8.27 A x about 0.8 V = 6.6 W for a few ms: harmless thermally; 0.8 V dip). At idle the always-on supply sits a body-diode drop lower (value at 1 mA NOT ON FILE), which `low_voltage.md` 3.3 says already touches the pack cut-off.
What settles it: bench T11; `low_voltage.md` 3.3 re-run with the extra drop.

### M6. A shorted Dd or Dc on an A pack is silent, and it restores exactly the fault D-024 forbids.
Evidence: study 3.1 fault rows ("Not visible on A"); FETs fail short more often than open. A shorted Dd makes that pack two-way on BAT_BANK with no current limit and no port trip.
Why it matters: the hardware guarantee holds only while eight FETs are healthy; on A nothing tells firmware when one is not.
What settles it: T13 on every board (production test), and a decision on whether a periodic self-test is wanted (needs per-pack sense on A).

### M7. Daily power-on defaults of the charger are now the normal case, not the fault case.
Evidence: H1 POR lines. EN_MPPT = 0 at POR (p.45): until firmware writes, the array runs at the ACUV-pin DPM point. The 12 h safety timer and EN_TERM = 1 return every dawn. The charger's VBAT reading is the rail, not a pack, and reads nothing at night.
Why it matters: harvest and charge termination depend on a write that must succeed every morning; the present design needs it once. Firmware loses night-time access to the charger.
What settles it: firmware requirement added (write on every PG falling edge and verify); ACUV divider confirmed as an acceptable no-firmware operating point.

### M8. Residual current: the headline figure is the right order, but the path count and one pin are not pinned down.
Evidence: IDSS 0.5 / 1 uA at 25 C, 10 / 100 uA at 125 C, at 60 V (`bsc014n06ns.md` lines 41, 42, p.5): confirmed. Paths into a lower pack Y: (1) BAT_BANK through Y's blocking Dd; (2) each higher pack's blocking Dc into CHG_BUS, then forward through Y's Dc body diode (CHG_BUS is dead at night and its loads are small: FBG is high-impedance outside the VAC window, datasheet p.4). So up to one Dd plus three Dc leakages reach one pack: 4 x the per-FET figure. At 6.6 V and 45 to 70 C the real value is far under the 60 V limits but is not on file. LM74700 CATHODE sink 1.2 to 2.2 uA (p.7): the datasheet does not say where that current goes; if any of it leaves by ANODE it is pack to pack. Bounded at 2.2 uA per controller.
What settles it: T1 as written, at 70 C, reading microamps on each pack lead.

### M9. D-024 is still not a requirement, the pack types are still not confirmed, and the study's bank (2 LF-H + 2 x product 266) contradicts D-018 (wings LF-H).
Evidence: `DECISIONS.md` D-024 status; study section 0 "relayed, not confirmed by Adi to this session"; D-018 title; predecessor M4, H7.
What settles it: owner confirms the packs; D-024 gets an ID and an acceptance figure (for example "under 10 uA at 25 C between any two packs, 0.1 to 6.6 V apart, MCU blank").

### L1. The generator cannot fail: no assertion, no limit check, conclusions as fixed strings (see "Checks of the checkers").
### L2. FET price NOT ON FILE; "low to medium" cost is unsupported. LM74700QDBVRQ1 at $2.6181, stock 6295 confirmed in `state/stock/ic_stock_2026-11-28.md` line 9 (Extended part: assembly fee class applies). Eight controllers: $20.94.
### L3. Package: the repo's own LM74700 note recommends the 8-pin DDF for spacing in a humid box; the study proposes the 6-pin DBV (VCAP beside GND, GATE beside CATHODE at 0.95 mm) and leaves it "to the block owner". At 14.6 V either works; say which.
### L4. Class C's "up to 4.8 Ah a day unseen" is a bound that needs a sustained difference the study cannot show (no voltage curve). It is not wrong, but it is the least favourable way to state the runner-up.
### L5. Study 3.1 says termination and charge voltage are affected only by "13 to 29 mV: 0.20 %". Correct for the drop; it omits that the pack's own protection (cell over-voltage) now opens that pack alone and the rail jumps to the next pack. Bench T5 should record it.
### L6. EN pin current (3 / 5 uA at 12 V, p.6) per always-enabled controller is not in the idle table. Under 20 uA in total.

## Answers to the brief's questions

**1. Is A1 electrically sound?** In principle yes. Checked at the datasheet:
- Range: POR 3.9 V rising maximum, runs to 3.2 V, charge pump >= 8 V at 3.2 V (p.6, p.7). LF-H cut-off 8 V and 266 cut-off 9.2 V are inside it.
- Reverse: regulated mode "ensures zero DC reverse current" (p.15); comparator -17 / -11 / -2 mV, off in 0.45 / 0.75 us (p.6, p.7). With 1.45 mohm fully on, -17 mV is 11.7 A: the study's "12 A for 0.75 us = 9 uC" is right and is a bound (the FET is never fully on below 14 A).
- Forward regulation: 13 / 20 / 29 mV (p.6). With the placeholder FET the device is always in regulation (7 A x 1.45 mohm = 10 mV). Whether it regulates or hunts at light load is not shown: see H3.
- EN low: forward current "is conducted through the MOSFET's body diode", reverse still blocked (p.15). Loss at idle currents is under 1 mW; the cost is the voltage drop and the wake-up time (M5).
- Hot-plug: Dd and Dc sit behind the D-017 stage or the port pair, which close 0.14 to 0.77 s (stage) after mating, so they do not see contact bounce. A positive spike on PKn goes through Dd's body diode to the 26 V clamp on BAT_BANK: 26 V + 1 V against 65 V (ANODE) and 60 V (FET).
- Reversed plug, stage off: PKn is not reached. Stage on (D-017 windows): Dd sees ANODE -14.6 V (limit -65 V), CATHODE to ANODE 29.2 V (limit 75 V), FET 29.2 V of 60 V; EN tied to VLOAD stays inside "V(ANODE) to 65 V + V(ANODE)" (p.5). Dd is fine. Dc is the problem: H2.
- CATHODE to ANODE minimum is -5 V (p.5): the FET body diode clamps this to under 1.2 V in every case I could construct.

**2. Charger through a charger-only rail.** FB, SRN and the ADC see CHG_BUS, which equals the LOWEST conducting pack plus 13 to 29 mV plus that pack's path drop. Consequences: precharge is decided by the lowest pack (below 71.4 % or 66.7 % of target, 10.1 or 9.5 V, the whole charger drops to 20 % of the pin value, 0.44 A, until that pack is up; the others get nothing meanwhile; this is kinder to the low pack than today). Current goes to the lowest pack first and spreads as its voltage rises; any one pack can take all of ICHG. No-firmware default 2.10 / 2.21 / 2.32 A is inside the LF-H's 3.45 A whatever the split: confirmed. The 8 A state is not (M1, M2). The 266 is never charged without firmware (port open), as today. Termination: each pack ends 13 to 29 mV under the target; then the rail floats and the charger cycles (H1). No pack connected: the charger regulates its own capacitors and feeds the loads through an empty pack node (Dc then Dd); undocumented mode, about a tenth of TI's bench capacitance (H1). Dawn: POR, defaults, start from 0 V through trickle (current not in the datasheet) and precharge into the capacitors, then into the lowest pack once the rail passes it. No firmware: it charges the A packs at the pin default with MPPT off. TS still stops the charger, and under A1 that now stops all charging of every pack (a real gain); there is still one TS pin for four packs.

**3. Discharge through diode-OR.** In the flat part of the LiFePO4 curve packs differ by about 0.1 V and one pack's sag at a few amps is larger than that, so they share by resistance as today. They do not share when one pack is freshly charged or one is near empty: then the high one carries everything. A lone LF-H at 8.27 A is over its 7 A; when it trips the others take over within microseconds through a body diode, so the Pi and dish do not brown out unless no other pack is there, but the step can repeat (M4). Never more current in the fullest pack than today's circuit (checked algebraically: today I1 = L/2 + dV/2R; A1 is the same up to dV = L x R, then L, which is less).

**4. Residual current.** Zero DC through the controllers is right. Leakage is right in order, up to four FET leakages into one pack (M8). Nothing else joins packs: I searched the three block files and `_shared.yaml` for every pin on BAT_BANK, VBAT_SYS, CHG_BAT, CHG_OUT. Found only R501 and U501 (shunt, INA228), D301 / D302 (clamps to GND), D701 (always-on leg, a load), the port shunts, and the charger output parts. The port references and thresholds shared by both ports (PS_ nets) are on the 3.3 V rail, not on a pack. The TS network is on REGN. The 231 uF on CHG_BUS can only be charged by the charger. The D-017 bypass (Q303, R303) joins PKn to its own pack only.

**5. Comparison.** Fair on the rejected classes: I confirmed LM74502 has no reverse blocking (p.1), LM74801 is comparator-only at -6.4 / -4.5 / -1.3 mV (p.6) and "Allows bi-directional current flow" is one table row. Class C is fairly described as "small, by firmware" (L4 aside). Gaps: (a) the three-FET form (drop Q301, keep the reverse-blocking FET, Dd, Dc) is named in 3.6 and not costed, though it saves four power FETs in the most crowded strip; note that Q302 and Dd are two FETs of the same orientation in series; (b) the predecessor's form (the LM74700 itself as the reverse-battery block on the discharge side, replacing the home-made D-017 stage there) is not evaluated; predecessor H6 asked for exactly that re-examination; (c) "A1 on the two wing docks, A1 + A2 fitted as a matched pair" appears only as a question, with no numbers; (d) three connections (one A pack dropped, D-022) not shown. I found no simpler class that meets "never" without firmware.

**6. Recomputed.** Loop resistances and currents (spot checks), loss table (7 A: 132 / 204 mW pair, 140 / 203 mW diode; 10 A: 200 / 290 mW), sharing table, idle table, area, class D brown-out (35.8 V/ms, 40 mF), class B thresholds (0.68 to 5.2 A), class C floor: all reproduce. Heat is not an issue: 0.2 to 0.3 W per FET at 50 K/W is 10 to 15 C. Parts: 32 as counted, more with H4's list. Cost: controllers $20.94; FETs unknown.

**7. What the owner should be told.**
- Gain: no pack can ever push current into another, with the software dead, at any temperature, when a wing is swapped at any charge level, when a pack's own protection re-closes. Good packs can no longer feed a reversed one. The temperature stop on charging finally applies to every pack.
- Give up: two more power transistors and two more small chips at each battery connection (32 parts, board space not yet shown to exist); packs take turns (fullest runs the loads first, emptiest is charged first) instead of evening out; the charger goes dark every night and must be set up by software every morning; the board can no longer measure battery current in one place; a failed transistor on an A pack is silent; one small pack alone still cannot run the dish and the Pi together.
- Not yet known: whether the charger behaves on a rail with no battery tied to it. If it does not, there must be a way to link the board back to today's wiring. That link is not in the proposal.
- Date: this does not fit Gate 1 on 2 Dec.

## What I verified and found correct
- Every LM74700-Q1 figure the study quotes, at the datasheet text pages 5, 6, 7, 15, 17, 22 (document SNOSD17G).
- BQ25756 POR rule (p.20), termination and recharge rules (p.23, p.25), deglitch times (p.14), BAT_OVP text (p.33), IQ_BAT 17 uA typical (p.8).
- LM7480-Q1 comparator thresholds and the bidirectional row; LM74502 "does not have reverse current blocking" (p.1).
- BSC014N06NS RDS(on), IDSS, Vth, Ciss, VSD from the repo note (pages cited there; PDF not re-rendered).
- The generator reproduces the stored `.md` byte for byte.
- The arithmetic of every table I list under answer 6.
- No shared net in B01, B03, B04, B07 joins two packs other than BAT_BANK itself.

## What I could not verify
- BQ25756 behaviour on a floating 196 to 231 uF rail: start, stability, cycling. No bench, no datasheet text. TI E2E pages returned HTTP 403.
- LM74700 light-load stability with any FET. TI E2E FAQ not opened.
- Fuse clearing time and clamp diode survival in H2.
- Pack data: internal resistance, voltage curve, protection thresholds, delay and release. None on file.
- FET leakage at 6.6 V and 45 to 70 C.
- Where the LM74700 CATHODE sink current flows.
- Area of envelope v5 and whether one pack-connection module packs.
- FET price and stock on the day; JLC assembly class of the final FET.
- BQ25756 IBAT_ADC accuracy (needed for M2).
- `port_switch.md` with the controller supplied from the port side; `battery_input_stage.md` windows with the diodes behind the stage. Not re-run by anyone.
- The predecessor's C2 (floorplan) state today: taken from its report, not re-checked. No script under `scripts/` was run.

## Checks of the checkers
- Re-ran a copy of `pack_isolation.py` under `out/tmp/critic/`: output identical to the stored `pack_isolation.md` (`diff -q`: no difference).
- Seeded fault: in the scratch copy set `BSC014 = (5.0, 7.0)`. Ten lines changed; the loss table followed (7 A: 245 / 343 mW). The sentence "The BSC014N06NS is below that range: it works (always in regulation)" stayed, although a 5 mohm FET is inside the range and at 7 A is not in regulation. Conclusions in this file are prose, not computed.
- The script has no `assert`, no exit code other than 0, and no comparison against a limit. It is a report generator, not a check. Nothing gates on it, which is correct, but "meets D-024" in its output is a statement, not a test.
- Scratch files deleted after use.

## Scores (out of 10)
- Electrical correctness: 6. The topology is right and the controller figures are right; one wrong statement (M1), one unproven core assumption (H1).
- Protection and safety: 5. Removes the worst hazard on the board (pack-to-pack current); moves the reversed-plug fault into the charger without a calculation.
- Thermal: 8. Added loss is 0.14 to 0.3 W per FET; checked.
- Manufacturability: 4. Placeholder FET, 32 parts with no packed module, extended-class parts, no production test defined beyond a list.
- Testability and bring-up: 6. Fourteen bench tests listed and test points proposed; no fallback link; faults on A are silent.
- Documentation and traceability: 8. Sources given line by line and they check; unknowns are labelled; hard-coded conclusions cost a point.
- Schedule realism: 2. Three blocks and six calcs to redo, a bench question that decides the class, Gate 1 tomorrow.
