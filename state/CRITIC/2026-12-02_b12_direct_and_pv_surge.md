**Verdict: NOT FIT for Gate 1 sign-off of B12 as committed in 9f6831b, and NOT FIT to put the M5 proposal into B02 as written. Findings: 1 CRITICAL, 4 HIGH, 6 MEDIUM, 6 LOW.**

# B12 after D-022 (Starlink direct from the battery bus) and the negative PV surge calc, 2 Dec 2026

Scope: (1) `state/intent/B12_starlink.yaml`, `_shared.yaml`, `B08_mcu.yaml` as committed in 9f6831b against D-022 item 1 and `state/calcs/starlink_direct.md`; (2) `state/calcs/pv_negative_surge.md` / `.py` (5c4e44c) against `B02_pv_input.yaml` and `B01_charger.yaml` at HEAD. Artifacts only. Nothing outside this file was edited. The in-progress files (B01, B02, B07 working copies, `thermal.*`, `derating.*`) were not reviewed; B01 and B02 were read with `git show HEAD:`.

What is right, in one paragraph, so the findings are read in proportion: every U1201 pin in the block matches the datasheet pin table; the boost was removed cleanly from the block files (no dangling pin, no single-pin net); the switch is OFF with a blank MCU; the TVS, clamp and divider values are arithmetically correct for the node they now sit on. The block fails on what was left open on purpose (connector, breaker level, ladder) and on two things nobody computed (the short-circuit kick and the fuse coordination).

## Findings

### C1 (critical). The Starlink output's protection is set above everything it is supposed to protect: the header contact, the wire and the main fuse. Normal load is already over the derated contact figure.
Evidence:
- `B12_starlink.yaml` R1204 24.9 k, R1203 1 k, R1201 2 mohm, R1202 49.9R. Recomputed from the datasheet equations (LM74910-Q1 SNOSDE6C p.32 eq. 11, p.32 eq. 10; thresholds p.7, p.8): timed breaker 9.43 / 12.02 / 14.73 A, fast trip 13.46 / 15.25 / 17.67 A. The block's own figures agree.
- J1201 Molex 43045-0400, tin. Molex PS-43045-001 section 4.3 (p.8), wire-to-board, 6-circuit column: 20 AWG 5.5 A, 18 AWG 6.5 A per contact, "based on not exceeding 30 C temperature rise". Derated to 80 %: 4.4 A and 5.2 A.
- Design load 5.00 A (60 W at 12.0 V): 114 % of the derated 20 AWG figure, 96 % on 18 AWG. The block says so itself ("RATING OPEN", J1201 note). Ground truth 1.3 and 16.1 set 80 % as a rule, not a target.
- A fault that draws less than the breaker level is carried for ever. At the breaker minimum 9.43 A the 20 AWG contact is at 171 % of its full (not derated) figure; at the maximum 14.73 A, 268 %. Scaling the maker's 30 C rise by I squared: 88 C and 215 C of rise [calc]. Tin header limit is 105 C including the rise (PS-43045-001 section 4.5). Inside air is put at 63 to 66 C (`starlink_direct.md` 7.1).
- The breaker is not a limiter (the block and `starlink_direct.md` 3.2 say so). The dish plug is outdoors; a wet or corroded barrel plug is a resistive fault of exactly this kind.
- Main fuse F301 is 10 A (`B03_hub.yaml` line 13, HEAD). 0891010 opens at 135 % (13.5 A) in 0.75 to 120 s (`fuses_lowprofile.md` line 40). A part at the high end of the breaker window passes 13.5 to 14.7 A without tripping, so the main fuse opens first and the whole station is dead until someone replaces it. With the Pi at 2.1 to 2.6 A on the same bus, even a breaker at its minimum (9.4 A) puts 11.5 A or more through the 10 A fuse.
- The reason given for keeping 24.9 k is the external 30 V boost lead as a fallback (6.98 A at 10.5 V). That fallback is 127 % of the full 20 AWG contact figure and 107 % of the 18 AWG figure. The breaker was kept high for a load the connector cannot carry.
Why it matters: in normal use the connector runs over its rule. Under the most likely field fault (partial short at the outdoor plug) nothing in hardware acts, the header overheats inside a sealed box, or the main fuse takes the station down. With firmware hung and SL_SW_EN high there is no second line.
What settles it: an owner decision on the header before capture (options G or E of `starlink_direct.md` section 4, or two contacts per pole with the harness drawn that way and a maker statement on sharing), and the breaker set below the weakest of contact, wire and F301 for the connector that is chosen. Bench tests B1 and B3 on the real dish decide how low it can go. These two choices cannot be made separately.

### H1 (high). `state/intent_netlist.yaml` at HEAD is still the boost design.
Evidence: `git show HEAD:state/intent_netlist.yaml` loaded with PyYAML: 571 components, 292 nets; contains U1202 (LM5123QRGRRQ1), L1201, Q1203, nets SL_30V (33.7 V), SL_SW, SL_BOOST_EN, SL_PG; SL_OUT i = 2.2 A; D1204 = 5.0SMDJ36A/TR13; no SPARE_GPIO24, no TP805. The block files at HEAD build to 526 components and 273 nets (`intent_check.py --check`). Last commit touching the built file: 61be887.
Why it matters: this is the file the ground truth names for intent verification (section 6) and the file a schematic netlist diff runs against. Capture checked against it would be checked against a design the owner cancelled.
What settles it: rebuild it with the script from the committed blocks in the same commit as any block change; add a check that fails when the built file and the blocks disagree.

### H2 (high). The negative kick on the LM74910 OUT pin after a short at the end of the lead is under-estimated by about two orders of magnitude; the -1 V limit is not shown to hold.
Evidence:
- `B12_starlink.yaml` D1201 note and `starlink_direct.md` 6.2: energy 13 to 65 uJ "at an ASSUMED 20 A" (fast-trip maximum plus 5 A).
- The fast trip acts after 3 us typ / 5.5 us max (SNOSDE6C p.10, tSCP_DLY), plus gate discharge: 86 nC / 128 to 180 mA = 0.5 to 0.7 us (`sqja36ep.md` line 47; p.9 sink current). During that time the current is set by the loop, not by the threshold. With VLOAD held by 50 uF of ceramics (C1007 to C1016), 14.6 V, lead loop 0.2 to 0.35 uH (the calc's own range for 0.17 m) and 22 to 30 mohm of path: 130 to 320 A at turn-off, 3 to 10 mJ in the lead [calc, RL step]. That is 100 to 300 times the figure used.
- D1201 SS54: 1.00 V at 20 A is the end of its forward curve (`ss54.md` line 43) and already at the limit. From 10 to 20 A the curve rises 30 mohm; extended to 200 A that is several volts. D1204 conducts forward as well; its forward drop is not in its sheet. OUT absolute minimum is -1 V (SNOSDE6C p.5).
- TI lists this exact mechanism and the Schottky as one of four measures (p.38, section 9.4.1). The block has one of them, sized on the wrong current.
- With JP1201 out and a bench load on TP1202, pin OUT has no clamp, no TVS and 0.1 uF only. The bring-up configuration is the least protected one.
Why it matters: a short at the dish plug is the likeliest fault on this output. If it damages U1201 the dish path is dead and there is no fallback.
What settles it: redo 6.2 with the comparator delay and the loop L and R; pick the clamp from forward-surge data at 200 to 300 A, or add damping at J1201; capture B4 on an LM74910 evaluation board with the real lead before the order, not on the first article.

### H3 (high). The section 16.4 fallbacks for the Starlink path do not exist after the change.
Evidence: no force-on jumper on SL_SW_EN in `B12_starlink.yaml` (`git grep -i "force.on" HEAD -- state/intent`: B03 JP601 and B10 JP1001 only). Ground truth 16.4: "a jumper that forces the Pi 5 V and Starlink enables ON at power-up". `starlink_direct.md` 6.1 says "a jumper to SL_SW_EN would do. Owner's call"; it was not asked and not fitted. The other fallback (external boost on J1201) fails on the connector (C1). The dish's minimum voltage, start-up current and input capacitance are not measured (`starlink_direct.md` section 9); Starlink's own support page gives 12 to 48 V, 60 W and asks for a 100 W, 20 V / 5 A source on its USB-C accessory, which is a hint that 60 W is not the peak.
Why it matters: one spin. If firmware is late the dish cannot be forced on. If the dish does not hold on a 12.4 V bank there is no boost and no place to land one inside the rating. This was H4 of the 1 Dec review and is unchanged.
What settles it: the jumper and its resistor in the block (owner's yes or no recorded in DECISIONS.md); bench tests B1 to B3 this week; a header that can carry an external boost's input current if that stays the stated fallback.

### H4 (high). `pv_negative_surge.md` misses the larger hazard of the circuit as drawn: Q201 leaves the on state slowly, in linear mode, at the TVS clamp voltage. M5 of the 1 Dec review was rated too low.
Evidence:
- The path in section 1 is real. `B01_charger.yaml` (HEAD): Q102 D = CHG_SW1, S on GND; Q101 D = CHG_VIN, S = CHG_SW1; R101 between CHG_VIN and PV_POS. `B02_pv_input.yaml` (HEAD): Q201 D = PV_NEG, S = GND, gate from PV_POS through R201 100 k, R202 1 M and D202 to GND. Body diodes of Q102 and Q101 point from GND to CHG_VIN. Q104's body diode blocks the battery from feeding the input, so the battery does not hold the node up.
- Sections 2 and 3 recompute exactly: 125.0 uF, 4.50 mC, 83 mC, 3.1 A, 156 A, 78 us; tau 0.19 / 0.25 ms; 0.32 to 0.59 ms. I ran the generator in a scratch copy: output identical to the stored file.
- What the calc does not follow: while the gate decays through 90.9 k, the FET stops being able to carry the surge at VGS = Vth + I / gfs. From there to Vth it is in saturation, the excess goes to D201, and the FET stands 60 to 87 V while carrying a falling share of the surge. With gfs 36 min / 73 typ S (BSC070N10LS5 Rev 2.2 p.4) and the calc's own tau: at 57.5 A the dwell is 56 to 220 us at about 2.5 kW mean, 140 to 550 mJ [calc]. At 10 A: 11 to 29 us, 5 to 13 mJ.
- Safe operating area, Diagram 3, p.6 (read on the rendered page, TC 25 C): at 80 to 90 V about 4 A for 100 us, about 35 A for 10 us, about 0.4 A for 1 ms. Avalanche rating 55 mJ (p.3). The 57.5 A case is outside by a wide margin; the limit is somewhere near 10 to 15 A.
- This applies to long surges (10/1000 us class) only. An 8/20 us surge is over before the gate has moved; then the calc's section 4 result (pins at about -2 V for tens of microseconds) is the whole story.
- Also not in the calc: ACP to ACN absolute maximum is +/-0.3 V (BQ25756 section 5.1, p.6). 57.5 A backwards through R101 is 0.2875 V [calc]: 96 % of the limit at the calc's own surge level, over it above 60 A.
Why it matters: a FET that fails short removes reverse-polarity protection without any sign; one that fails open stops charging. Either ends the deployment.
What settles it: a fast gate turn-off on Q201 (option C does this, see M4 for its conditions), shown with numbers at 85 to 100 C; a defined surge level for the PV lead (it is "not defined" in every file); a bench shot (36 V capacitor bank discharged into the reversed input through 0.5 to 1 ohm) with PV_POS, the gate and VDS on the scope.

### M1 (medium). The automatic checks do not cover B12: 13 of 14 seeded faults pass.
Evidence: copy of the committed blocks under `out/tmp/critic/b12seed`, one fault at a time, `intent_check.py --dir` and `intent_rules.py --dir --rules`. Caught: SL_SW_EN pull-down marked DNP (R2). Missed: CS+ / CS- swapped; Q1201 source and drain swapped; Q1202 swapped; J1201 by row; J1201 polarity flipped; D1204 reversed; D1201 reversed; SLEEP moved to GND; RTN pad tied to GND; R1226 27 k to 2.7 k (8 V at the ADC node); R1204 24.9 k to 2.49 k (breaker 120 A); D1203 reversed; SW and UVLO swapped. `rules.yaml` has one B12 entry (`en_default_low`). The script also reports two standing R6 failures in this block (C1207, C1208: no rated voltage in the value).
Why it matters: "intent check PASS" is true and says nothing electrical about this block.
What settles it: entries in `rules.yaml` for the LM74910 sense pair, J1201 pins, the diode orientations by net, and set-point windows for breaker, fast trip, ladder and divider; seeds added to `intent_seed_faults.py`.

### M2 (medium). The undervoltage ladder protects nothing, and with firmware hung the hardware lets the dish pull the bank to the pack cut-off.
Evidence: R1207 100 k, R1208 6.34 k: opens 8.77 / 9.23 / 9.79 V (`starlink_direct.md` 3.4; my recomputation without resistor tolerance 8.94 / 9.23 / 9.61 V). Dish minimum 12.0 V (sheet). B-pack over-discharge cut-off 9.2 V (ground truth 1.1). The value is declared OPEN until bench test B1. At 8.77 V a 60 W constant-power load draws 6.8 to 7.0 A: 155 to 159 % of the derated 20 AWG contact figure.
Why it matters: the only hardware cut for the dish is below the level at which the packs disconnect themselves on a typical part.
What settles it: B1, then a value. It is one resistor; it should not go to capture as "open".

### M3 (medium). The net current fields are not a design basis.
Evidence: SL_CD, SL_SNS, SL_VIN, SL_OUT carry `i: 8.0`. 8.0 A is the removed boost's input current. It is not the load (5.00 A) and not what the protection passes (14.7 A).
The figures that follow from the block as committed:
- Load, for voltage drop and connector loading: 5.00 A (60 W at 12.0 V); 4.84 A at the proposed 12.4 V dish-off level; 1.95 to 3.12 A average at 12.8 V.
- Highest load the hardware allows with firmware absent: 6.8 to 7.0 A (60 W at the ladder's lowest opening voltage), if the dish is a constant-power load below 12 V, which is not known.
- Continuous current the copper, link and connector must survive, because nothing trips below it: 14.7 A with R1204 at 24.9 k; 10.4 A if the 36.5 k set were used.
- J1201 allowed: 4.4 A (20 AWG) or 5.2 A (18 AWG) per contact.
- VLOAD is declared 12 A; the Starlink branch alone can pass 14.7 A, and F301 is 10 A.
`calcs/trace_widths.md` has no row for these nets at any of these currents (the block says so at TP1202).
What settles it: two fields or two notes per net (load and protection let-through), and a trace-width row for each.

### M4 (medium). Proposal C (BAS21 across R201) does what is claimed in the surge cases, with less margin than stated, and leaves three things open.
State by state [my analysis from the HEAD block files; nothing simulated or measured]:
- Daylight, negative surge arriving with the gate at 12 V and PV+ at 36 V: the capacitors are discharged through the FET, which is fully on, down to about 2 to 3 V. The gate then follows PV_POS through the diode, the FET crosses its linear region in about 2 us at 0.46 V/us, the Miller charge (8 nC max, p.4) leaves through the diode in about 0.1 us, and the surge moves to D201. PV_POS stays positive. If the gate relaxes back toward threshold the FET discharges the capacitors a little more and shuts itself again: the loop is self-limiting, about 11 mJ at most [calc]. Holds.
- Hot FET: "0.6 V against 1.1 V minimum threshold" is a 25 C figure. Diagram 10 (p.8) shows the typical threshold falling from about 1.75 V at 25 C to about 1.25 V at 100 C; scaled, the minimum is about 0.8 V. The diode's drop also falls with heat and rises with current. Margin 0.1 to 0.4 V, not 0.5 V. "Yes by construction" should be a number at 85 to 100 C.
- Reversed string: unchanged. Gate near -0.3 to -0.6 V, FET off. The diode and D202 in series simply parallel the two body diodes. VAC then sits a few tenths of a volt below ground for as long as the string is reversed, against a -0.3 V limit. Still "not computed". C does nothing for it; the calc says so.
- Dawn, dusk, cloud edge, MPPT sweep: in steady state the gate is 0.909 x PV_POS with or without the diode, so nothing changes. On a fast dip the gate now follows at once instead of after 0.2 ms; the FET stays enhanced above about 5 V on PV_POS and the charger's input floor is 4.2 V (p.7 recommended range). Nothing breaks. The sentence "Q201 only needs to be on while PV+ is above about 13 V" has no basis in the file and is not needed.
- Positive surge with the gate at 12 V: the diode stands 87.1 - 12 = 75 V of its 200 V. Fine.
What it adds: a single-part failure that did not exist. A shorted BAS21 puts PV+ on the gate and on the 12 V zener with no series resistance.
What it does not change: 87 to 90 V across the 100 V FET at the D201 clamp in every negative surge (87 to 90 % against the 80 % rule); the reversed-string level of VAC; the positive-surge case.
What settles it: the hot numbers; a decision on the reversed-string clamp (the calc's option B, or a small-signal Schottky if only microamps flow there); the bench shot of H4.

### M5 (medium). Documents that still describe the removed boost and that later steps read.
Listed, not analysed: `calcs/gpio_map.md` (SL_BOOST_EN, "B12 30 V rail divider" on GPIO45; `B08_mcu.yaml` says "to be updated there"); `datasheets/connectors.md` slot 4 ("30 V, 2.2 A"); `calcs/layer_count.md` (boost, "66 W boost", 30 V pours); `calcs/idle_budget.md` (SL_BOOST_EN pull-down); `calcs/trace_widths.md` (no row at the new current); `calcs/derating.md`, `calcs/thermal.md` (in progress elsewhere); `calcs/battery_side.md`; `state/footprints.json` / `.md` (U1202, L1201, C1213...); `state/placement/modules/b12_boost_a.json`, `defs/b12_starlink.py`, the layout files; `requirements.json` PWR-008, PWR-019, PWR-020, REL-008 text; `SPEC.md` 1.5 (dish off at 12.0 V; the calc proposes 12.4 V at the bank node).
One of them matters now: the block's `sources` and status still give `calcs/boost_lm5123.md` sections 10, 12, 13 as the derivation of CTMR, RG / Cdvdt and the pad protection. That calc's inputs (7 to 8 A boost input, the boost's capacitors) no longer exist. C1206's role still reads "inrush 0.13 to 0.37 A on-board", which was the boost's input bank; on-board it is now about 8 mA into 4.7 uF, and the dish's share is unknown.
What settles it: move the three derivations into `starlink_direct.md` with today's inputs; update the two files that capture reads (gpio_map, connectors).

### M6 (medium). Design-for-test rule 16.3 is not met on this block.
Evidence (nets built from the committed blocks): SL_SW_EN = U801.23, U1201.6, U1201.7, R1211.1; SL_FLT_N = U801.27, U1201.12, R1210.1; SL_IMON = U801.55, R1206.2, C1208.1, D1202.A; SL_VOUT_SENSE = U801.56, R1226.2, R1227.1, D1203.A; SL_OUT has no test point. Only SL_VIN has one (TP1201) plus the load pads TP1202. Rule: "a labelled test point on every rail, every EN line ... and every analog sense line".
What settles it: five test points, or a recorded exception.

### L1 (low). Fast-trip minimum (13.46 A) is below the breaker maximum (14.73 A). On some parts the timed breaker never acts and every overload is an immediate trip with no 1 ms ride-through. `starlink_direct.md` 3.2 checked this only for the proposed set that was not applied.
### L2 (low). J1201 tin contacts against 16.1 ("gold-plated contacts"). At 5 A on 20 AWG the contact rise is about 25 C [calc]; in 63 to 66 C air the tin header is within about 15 C of its 105 C limit, with 30 mating cycles of durability (PS-43045-001 section 4.6). No DECISIONS entry waives the rule for this output.
### L3 (low). J1201 circuit numbering is "INFERRED ... CONFIRM ON THE FOOTPRINT" (block note). `connectors.md` slot 4 reads the drawing as 1 and 2 in the bottom row, which agrees with the by-column wiring. Not confirmed on a footprint.
### L4 (low). Small disagreements between the block and its basis: fast-trip maximum 17.6 A (block) against 17.67 A (calc and my figure); ladder maximum 9.82 V against 9.79 V; C1207 and C1208 without a voltage rating (rule R6 fails on both).
### L5 (low). Off-state check: with 30.3 k of divider a hot, unplugged output can read up to 1.5 V (block, R1227 note). The firmware threshold for "0 V when off" (PWR-021) has to allow for it or the divider has to be the 10 k + 1.2 k alternative.
### L6 (low). `pv_negative_surge.md` uses the TVS's rated pulse (57.5 A, 10/1000 us) as the surge although the TVS does not conduct in this case, uses the 40 A body-diode figure at every current, and applies no DC-bias loss to the ceramics. None changes the conclusion. No resistor in B12's sense, ladder or divider paths is called out as anti-sulfur (16.1).

## Item 1: pin walk of the remaining parts

U1201 against SNOSDE6C Table 5-1 (p.3, p.4), read from the PDF text:

| Pin | Datasheet | Block net | Result |
|---|---|---|---|
| 1 DGATE | gate of the diode FET | SL_DGATE, Q1201.G | match |
| 2 A | source of the diode FET | VLOAD, Q1201.S, C1201 | match; 0.1 uF minimum A to GND (p.6) fitted |
| 3 SW | top of the ladder; internal switch from A opens with EN or SLEEP low (p.24) | SL_LADDER, R1207.1 | match |
| 4 UVLO | ladder tap | SL_UVLO | match |
| 5 OV | unused | GND | match (p.24) |
| 6 EN, 7 SLEEP | "SLEEP pin should be tied to EN" when sleep mode is not used (p.25) | SL_SW_EN, R1211 4.7 k to GND | match |
| 8, 17, 21 NC | no connect | nc | match |
| 9 TMR | capacitor to GND | C1205 68 nF | match; 0.99 ms, retry 1.54 s [calc, eq. 12, eq. 5] |
| 10 IMON | resistor to GND | R1205 4.32 k | match; 156 mV per amp [calc, eq. 13] |
| 11 ILIM | resistor to GND | R1204 | match |
| 12 FLT | open drain | R1210 to +3V3_AON | match |
| 13 GND | ground | GND | match |
| 14 HGATE | gate of the disconnect FET | Q1202.G, R1209 | match |
| 15 OUT | source of the disconnect FET | SL_VIN, Q1202.S, C1204 | match |
| 16 SLEEP_OV | "When not used SLEEP_OV pin can be left floating" (p.25) | nc | match |
| 18 ISCP | through RISCP to the common-drain point (p.32) | R1203 to SL_CD | match |
| 19 CS- | Q2-drain end of the sense resistor | SL_SNS | match |
| 20 CS+ | 50 to 100 ohm to the sense resistor | R1202 49.9R to SL_CD | match |
| 22 VS | common-drain point, 100 nF to GND | SL_CD, C1202 | match |
| 23 CAP | capacitor to VS | C1203 0.47 uF to SL_CD | match; at least 10 x (2 x 6.6 nF) = 133 nF (p.31) |
| 24 C | drain of the diode FET | SL_CD | match |
| Pad RTN | "Leave exposed pad floating. Do not connect to GND plane" | nc, isolated island | match |

Absolute maxima checked against p.5: OUT to VS +5 V (a positive lead surge lifts VS through Q1202's body diode, so the difference stays at one diode drop); CAP to VS 15 V against 14.1 V; HGATE to OUT and DGATE to A 15 V against a +/-20 V FET gate (`sqja36ep.md` line 25); TMR and ILIM 5.5 V; IMON 5.5 V.
Q1201 / Q1202: pins by name [D, G, S]; Q1201 source on VLOAD, drain on SL_CD; Q1202 drain on SL_SNS, source on SL_VIN: as Figure 9-1 (p.26). D1201 anode GND, cathode SL_OUT; D1204 anode GND, cathode SL_OUT; D1202 and D1203 anode on the ADC node, cathode on +3V3_AON: orientations correct by net. Terminal numbers of the two-terminal parts are not in the block (names only).
Removed with the boost and still needed: nothing found in the block files. `intent_check.py --check` on the working tree: 13 blocks, 526 components, 273 nets, 1423 pins, PASS. `intent_rules.py`: FAIL, 44 failures (39 R6, 5 R8), two of them in B12 (C1207, C1208). Same counts on the HEAD copy.
Protective parts on their new node: D1204 SMDJ16A row confirmed in `refs/datasheets/txt/smdj_brightking.txt` line 124 (16.0 V, 17.80 to 19.70 V, 26.0 V, 115.4 A). 26.0 V is 65 % of the 40 V FETs and 37 % of the 70 V pins. Divider 27 k / 3.3 k: 1.59 V at 14.6 V, 2.83 V at 26.0 V [calc]; with R1227 open the clamp carries about 1 mA. Default state with a blank MCU: EN and SLEEP at 0 V through 4.7 k, both gate drivers off (p.17, p.18 conditions), body diodes opposed: OFF.

## Item 2: answers

- Is the path real: yes (H4, first bullet).
- Are the numbers right: yes for sections 2 and 3. Section 4 is a bound, not a calculation. The largest effect is missing (H4), and so is the ACP to ACN limit.
- Does the diode do what is claimed in every state: yes for the surge cases, with thin hot margin; no effect on the reversed-string level (M4).
- What does it break: nothing in operation. It adds one single-part failure and leaves the FET at 87 to 90 % of its voltage rating in each negative surge.
- A better-known way: the circuit as drawn is the textbook low-side N-FET of TI SLVA139 (Figure 2), which is a reverse-battery circuit, not a surge circuit. The usual answer in charger front ends is a series ideal-diode controller with a fast reverse comparator in the positive line (the ground truth's own starting choice for B2); `lm74700-q1.md` gives 0.45 us typ / 0.75 us max turn-off (p.7). D-011 rejected it because its 65 V rating sits under the 87 V clamp. No 100 V-class reverse-tolerant controller is on file. I could not confirm what TI's MPPT reference design (TIDA-010042, TIDUEJ8) uses on the panel side. Within the low-side scheme, a fast gate discharge path is the known cure, and option C is one form of it.

## Ratings asked for

| Aspect | Rating | Evidence |
|---|---|---|
| Readability | MINOR | Nets are named and every part has a role. The status field is one 1,900-character sentence; component notes mix rulings, history ("was", "NOT changed") and design facts; R1203 / R1204 / R1205 carry the same 70-word paragraph three times; the derivation of CTMR, RG and Cdvdt points to a calc for a removed stage (M5). |
| Correctness | SEVERE | Pin mapping correct (Table 5-1, p.3, p.4). Current budget and fusing wrong: J1201 114 % of derated at 5.00 A; breaker 9.4 to 14.7 A over a 5.5 A contact and a 10 A main fuse (C1); net `i` fields (M3). Reverse polarity and fusing on the PV input: H4, M4. Pi 5 power: not touched. GPIO: GPIO24 / 25 freed to TP805 / TP806, pads only, no limit touched; SL_SW_EN at 0.56 V under erratum E9 against a 0.41 V shut-down level is already recorded in `gpio_map.md` line 90. |
| Placement | MINOR | Nothing in the block forces a bad placement: the clamp, TVS and 4.7 uF are assigned to J1201, Kelvin taps are stated, RTN is an island. The open header choice does: option G is a different family and width (5.4 against 9.65 mm) on the top edge plan of D-014, and SL_OUT copper must be drawn for the let-through current (M3). |
| Layer count | PASS on the conclusion, document stale | The 4-layer case does not rest on the boost. What remains: the BQ25756 stage at 8 A and 250 kHz or more, which needs unbroken ground under its switch nodes; the 15 A bus, 8.3 mm on one 1 oz layer or 4.2 mm on each of two (`layer_count.md` point 1); three Kelvin pairs; a 90 ohm USB pair, about 1 mm per track on a 1.6 mm two-layer board (point 4, not calculated there). Two layers would put the bus and the ground return on the same bottom layer under the charger. Removing the boost removes one of two converters from point 1 and 1,648 mm2 of area (`starlink_direct.md` section 1); it removes none of the four reasons. D-022 item 4 fixes 4 layers anyway. The file still argues with the boost in it (M5). |
| Field survival | SEVERE | Tin Micro-Fit at 91 % of its full figure in 63 to 66 C air, about 15 C under its limit, 30 mating cycles (L2); a wet-plug fault below 9.4 to 14.7 A is carried indefinitely (C1); OUT pin not shown to survive a short at the plug (H2). Thermal margin of the silicon itself is large: about 0.15 to 0.19 W in the whole switch at 5 A, 5 C rise on Q1201 (`starlink_direct.md` 3.1, not re-derived beyond the arithmetic). |
| Reuse | MINOR | U1201 follows TI's typical application (Figure 9-1 p.26; 68 nF timer and 100 k ladder top are TI's example values, p.32, p.33) and TI's Schottky measure (p.38). No LM74910 evaluation-board guide is on file for the layout. The PV reverse FET follows SLVA139 Figure 2; its gate network and the proposed diode have no reference design behind them. |

## What I verified and found correct
- All 25 U1201 pads against Table 5-1 (p.3, p.4) and the tie-off statements on p.24 and p.25.
- Breaker, fast trip, timer, retry, monitor gain, ladder and divider arithmetic (figures above).
- SMDJ16A row; Micro-Fit current table (PS-43045-001 p.8) and temperature limits; BQ25756 absolute maxima for VAC, ACP, ACN and ACP to ACN (section 5.1, p.6); BSC070N10LS5 threshold, gfs, capacitance and avalanche figures (p.3, p.4), SOA and threshold-temperature curves (p.6, p.8, rendered pages).
- FET orientations in B01 and B02 at HEAD; the surge path of the calc.
- `pv_negative_surge.py` reproduces its stored output exactly.
- `_shared.yaml` and `B08_mcu.yaml`: SL_BOOST_EN and SL_PG removed, GPIO24 / 25 on SPARE nets with test pads; no reference to a removed net is left in any block file except as history text in B12.
- The KiCad schematic holds neither the LM5123 nor the LM74910: nothing is captured for this block, so "ERC 0, DRC 1" in the commit message says nothing about it.

## What I could not verify
- The dish: minimum voltage, start-up current, input capacitance, plug rating. Not on file; no bench result.
- Loop inductance and resistance for H2. My figures use the calc's own inductance range and estimated path resistance. The conclusion (hundreds of amps, millijoules) does not depend on the exact values; the pin voltage does.
- Forward drop of SS54 above 20 A and of SMDJ16A at any current.
- Q201 behaviour in H4 and M4 is hand analysis with a constant-current surge and datasheet typ / min gfs. No simulation. SOA read by eye from a log plot at 25 C case.
- What the BQ25756 does while its input collapses during a surge (Q104 is held on in buck mode).
- Polymer capacitor reverse-voltage rating; BAS21 drop at microamps and hot.
- J1201 circuit numbering on a real footprint; the 4-circuit Micro-Fit current row (the maker's table has 2, 6, 12 and 24 circuits only).
- Thermal and derating files (in progress, excluded by the brief).
- What TIDA-010042 uses for panel reverse protection.

## Checks of the checkers
- `intent_check.py --check`: PASS, counts as above. `intent_rules.py`: FAIL 44, against a stored run of 49 in `overnight/checks/intent_rules_loop1.txt` (R5 4, R6 40, R8 5); the difference is the four closed R5 items and one capacitor removed with the boost.
- 14 faults seeded into a copy of the committed B12: 1 caught, 13 missed (M1).
- `pv_negative_surge.py` re-run in a scratch copy: identical output.
- The built netlist compared with the blocks: not the same design (H1). No script reports this.

## Scores (out of 10)
- Electrical correctness: 5. Pins and arithmetic are right; the protection levels are not coordinated with anything downstream or upstream.
- Protection and safety: 3. One unprotected fault band on an outdoor lead, one unshown pin limit, PV FET outside its SOA on a long negative surge.
- Thermal: 7 for this block. About 0.2 W where 3 W stood; the connector is the hot part now.
- Manufacturability: 6. One IC, common parts; header family and its terminal tooling undecided.
- Testability and bring-up: 4. Five nets without test points; the link-out bench state is unprotected; no force-on.
- Documentation and traceability: 4. Built netlist stale, derivations in a dead calc, nine files still on the boost.
- Schedule realism: 3. Three owner decisions and three bench tests stand between this block and capture, and none needs a board.

Sources outside the repo:
- TI LM74900-Q1 / LM74910-Q1 datasheet SNOSDE6C (repo copy `refs/datasheets/lm74910-q1.pdf`), pages cited above.
- Molex Micro-Fit product specification PS-43045-001 (repo copy `refs/datasheets/molex_ps-43045-001_microfit.pdf`), sections 4.3, 4.5, 4.6.
- Infineon BSC070N10LS5 Rev. 2.2 (repo copy), p.3, p.4, p.6, p.8.
- TI SLVA139, "Reverse Current/Battery Protection Circuits", Figure 2: https://www.ti.com/lit/pdf/SLVA139
- Starlink support, Mini power input 12 to 48 V DC, 60 W; USB-C accessory needs 100 W, 20 V / 5 A: https://starlink.com/support/article/0b2d5227-1db6-0002-ecee-f49d3b516b49
- TI TIDA-010042 design guide TIDUEJ8 (searched, panel-side protection not confirmed): https://www.ti.com/lit/pdf/tiduej8
