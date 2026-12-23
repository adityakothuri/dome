NOT FIT as the placement basis for Phase 4 (floorplan V16b + D-044/D-045). Schematic capture can go ahead in parallel, but a re-run floorplan (V17) has to pass before any part is placed. Findings: 1 CRITICAL, 2 HIGH, 10 MEDIUM, 5 LOW.

# Independent placement audit, area 5 of 5: floorplan and placement (V16b_D84, netlist at 34a55e6)

Reviewer: independent critic subagent, 4 Dec 2026. Artifacts only. I read no author reasoning as evidence. Nothing in the design was edited.
Scratch work was done under `out/tmp/critic/a5/` and deleted at the end. Every number marked [mine] is my own arithmetic or model output. The commands are described in each finding.

Frame used throughout: board frame Xb / Yb (mm) of `state/placement/outline_V8.json`. Part positions are computed with the checker's own `floorplan_pack.Placed` transform, which mirrors top-side modules (board Xb = module x0 + W - local x).

---

## Findings

### C1 (CRITICAL): D-044's A1 and A2 charge shunts cannot be placed in V16b. The "fits by area" claim is false where the parts must actually go.
- **Statement.** For pack A1 (R317) and pack A2 (R337), no 2512 shunt courtyard fits on the top side within 8 mm of the CHG_BUS source pads of the charge FET (Q307 / Q327) without overlapping another part, lane, corridor, via field or module box. The single slot between the two cells holds one shunt at most, and two are needed.
- **Evidence.**
  - Board-frame geometry [mine]:
    - Q307 courtyard spans Xb 122.15..129.17 and is flush with the A1 cell edge.
    - Q327 spans Xb 133.09..140.11 and is flush with the A2 cell edge.
    - The gap between the cells is 3.92 mm (Xb 129.17..133.09).
    - That gap already holds via field F03 (Xb 129.5..132.5, Yb 60.5..63.5) and the two top CHG_BUS stubs CHG_BUS_A1 and CHG_BUS_A2.
  - Above the cells is the bank lane (BAT_BANK, 6.6 mm, Yb 67.12..73.72). Below the FETs are the pack-node lanes PK_A1 and PK_A2.
  - A raster search with 0.25 mm steps found 0 free 7.5 x 3.9 mm placements, in either orientation, within 8 mm of the Q307 or Q327 CHG_BUS pads.
  - A single vertical shunt fits only at exactly Xb 129.18..133.08 (0.01 mm per side), below F03 (Yb 41 to 60), which leaves no place for the second shunt.
  - Docks are tight but possible: a free spot exists at Xb 77.05..80.95, Yb 52.05..59.55 for Q405, and at Xb 153.5..157.4, Yb 51.85..59.35 for Q435. In both cases the CHG_BUS via field (F02 / F04) has to move, because it sits where the series connection must run.
  - The area table in `state/calcs/charge_sense.md` section 6 (lines 84 to 92) uses box/courtyard-sum ratios only. Line 92 says the in-line geometry was "Not checked".
  - Independent netlist-vs-placement comparison [mine]: 370 netlist components, 365 placed. The unplaced parts are exactly R317, R337, R423, R453, U502 and C507.
- **Why it matters.** The cell row has no X slack. Dock L's cell ends at Xb 177.49 against a board strip edge at 178.25. The dock R / A1 gap (8.1 mm) carries VLOAD_PI, VLOAD_SL and both bar lanes. Fitting the A shunts therefore means moving cells or lanes. That changes the corridors, the pack-balance copper (the `balance` check) and the returns, so it is a floorplan change, not a placement detail.
- **What would settle it.** Re-run the floorplan with all four shunts and U502/C507 drawn as real parts inside their modules, then re-check it with a checker that models the shunts (see H1). Options:
  - move the A2 and dock L cells about 4 mm left by taking width from the dock R / A1 gap;
  - put each shunt on the drawing where its CHG_BUS stub leaves the bottom feed, with the via field moved below the shunt;
  - (owner's call) go back to the rejected pack-side shunt position, if C309/C329 can stay at the controller pins.

### H1 (HIGH): the stored V16b check is stale against the current netlist. Re-run today, the isolation and flow checks FAIL. The checkers also cannot see netlist parts that are not placed.
- **Evidence.**
  - I re-ran checker V9 on `layout_V16b_D84.json` against the netlist at 34a55e6, writing to scratch. Result: `RESULT V16b_D84: FAIL (reach, flow, shared nets, isolation, returns)`, which is 31 of 36. The stored `out/V16b_D84_check.txt` (19:59, before D-044) has 4 FAILs (32 of 36).
  - New `isolation` FAIL: "node PK_A1 of pack A1 has 2 discharge FET(s) and 0 charge element(s) in the netlist" (same for all four packs). New `flow` FAIL: "chain 'PV to pack A1' ... does not pass the charge element of the pack".
  - Cause: the checker's charge element must join CHG_BUS to the pack node. With D-044 the FET source sits on A1_CHG_IN and the shunt joins CHG_BUS, so the walk fails.
  - Seeded faults against checker V9, in memory, no files written [mine]:
    - S5: bank ceramic C503 deleted from `b03_bar_v7`. **MISSED.**
    - S7: C112 moved on top of Q101. **MISSED.**
    - S8: C309 moved on top of U302. **MISSED.**
    - S1 and S6: R501 or U501 deleted. CAUGHT, but only through corridors/balance because they are corridor nodes.
  - The `modules` check confirms only that each module file is placed once. It never compares the parts against the netlist.
  - The module-level checker `scripts/cluster_check.py` (overlap, decoupling, loops, Kelvin, coverage) crashes on a full run today: `TypeError: '<' not supported between instances of 'NoneType' and 'str'` at line 401. Its coverage pass has therefore not run on the V7 module set. Its last stored output is `out/cluster_check_round7.txt` from 30 Nov.
  - Run with a filter on the eight V7 modules V16b uses, it PASSes: 0 overlaps, worst decoupling 1.18 mm.
- **Why it matters.** The owner's stated priority is that packs cannot charge each other (DECISIONS line 295). The only placement-level guard for that property now fails on the real netlist. The tool that should flag "netlist part with no place on the board" either cannot (V9) or does not run (cluster_check). That is how six parts left the floorplan without any check noticing.
- **What would settle it.**
  - Teach V9's pack table that a series two-terminal shunt is part of the charge element.
  - Add a netlist-coverage check to V9.
  - Fix the cluster_check crash and run it without a filter.
  - Seed S5, S7 and S8 again and show them caught.
  - Regenerate the V16b (or V17) check output and replace the stale file.

### H2 (HIGH): the enclosure has not taken outline V8. Three of the five V16b posts and all of V8's trims are missing from the enclosure's frozen envelope.
- **Evidence.**
  - `dome_cad/v2/pcb_envelope/board_envelope_v5.json` `status`: "FINAL 3 Dec 2026: rebuilt to the PCB session's FINAL_HANDOFF (round 25, band depth 95, posts S1..S14, rests R1..R3)". Board area there is 22,184 mm².
  - Its post list includes (40, 91.5), which is S4 under the D-3.5 rule, and (150.5, -56.5), which is S9. It does not include V16b's S3 (135, 80.5), S13 (124.2, 21.0) or S8 (16, -33).
  - V8's own `status` and `trims` say "the enclosure must follow the trims and the S3 move".
  - The enclosure's reader `dome_cad/v2/scripts/board_layout.py` reads V16b's posts and rests, but the commit that added it (866dd1c) says "--layout=, off by default".
  - R4 is also new in V16b.
- **Why it matters.** If the enclosure is printed from its defaults, the board will not land on its posts and rests. The charger wing then has no S4 load path (see M2) and the board will not fit the shell.
- **What would settle it.** The enclosure session confirms V8 (outline at D 84, the five posts, R1 to R4, the trims) in a new envelope file. Then run a board-in-shell interference check on the STEP before Gate 2.

### M1: U502 PAC1954 does not fit in the bar module box. The area ratio in charge_sense.md used the wrong box.
- `charge_sense.md` line 90 uses "b03_bar 687 mm2" (`BLOCK_SIZES_V7.md` line 9, the round-26 `b03_bar` 33 x 20.81 mm). V16b places `b03_bar_v7`, which is 33 x 10.25 = 338 mm² (`modules/b03_bar_v7.json` bounding_box). The true ratio is 338/223 = 1.52, not 3.08 [mine].
- Raster search [mine]: 0 places for a 4 x 4 mm courtyard inside the bar box. The free strip above the bank lane is 3.65 mm tall. Free board does exist directly above the box (Xb 101.85..106, Yb 77.37..83.6) before the top edge at Yb 84.
- Settle: place U502 + C507 above the bar in V17 and route the four SENSE pairs on inner 2 under the bank lane.

### M2: lid pads on a charger wing held by one post. The board deflects 0.25 to 0.5 mm, the FET pads lose most of their contact, and sustained strain is 400 to 560 µε at the PV-bus MLCCs and 0.9 to 1.3 thousand µε at U101 next to post S4.
- **Model [mine].** Kirchhoff plate solved by finite-difference energy on the V8 polygon at D 84, 2.0 mm grid, checked at 1.5 mm (within 10 %).
- **Assumptions.**
  - Board: 1.6 mm FR-4 with E = 20 GPa and ν = 0.15 (copper stiffening ignored, which is conservative for deflection).
  - Posts: clamped over a 3.5 mm radius.
  - Rests: one-sided, 2 mm radius, released if they would pull.
  - Pads: springs at E = 105 kPa (TDS figure quoted in ENCLOSURE_PAD_FORCES.md, not checked by me), with the squeezes in that file: FET inner 0.2 mm, FET outer 0.6 mm, L101 0.5 mm, L1001 0.25 mm. Worst case = 2x modulus and 40 % squeeze.
- **Results.**

| Case | Pad force actually delivered | Max deflection | Under Q101 | C108 / C112 / C126 (1210 / 0603 on CHG_VIN side) | U101 QFN | S4 reaction |
|---|---|---|---|---|---|---|
| Nominal, coupled | 19 N (25 N asked) | 0.25 mm at (1, 53) | 0.19 mm | 200 to 240 µε | 350 µε (630 µε within 5 mm) | 11 N |
| Worst, coupled | 44 to 47 N (85 N asked) | 0.50 mm | 0.36 to 0.38 mm | 410 to 560 µε | 710 to 870 µε (1,270 to 1,300 µε within 4 to 5 mm) | 25 to 28 N |
| 85 N as a fixed force (upper bound) | 85 N | 1.22 mm | 0.88 mm | 920 to 1,050 µε | 1,700 µε | 47 N |

- **Two consequences.**
  - (a) At nominal, the board under Q101/Q102 moves 0.19 mm against a 0.2 mm inner-pad squeeze. The FET pad at the far end carries almost nothing, so the "lid step" thermal contact the enclosure is building is not real at Q101/Q102. `thermal.md` does not count it, so this is lost margin, not a failure.
  - (b) U101's body is 6.0 mm from the S4 post centre [mine: `posts.py`], and C145 is 4.7 mm from it. S4 carries most of the charger-wing reaction plus the screw torque.
- **Why it matters.** A flex crack in a 1210 on the 87 V PV input bus is a resistive short behind the PV fuse. I found no strain limit I could cite for sustained load. IPC/JEDEC-9704A is a measurement method; per secondary sources the 2012 revision dropped the pass/fail targets. So the numbers above are reported, not judged.
- **Settle.**
  - Add one under-board rest beneath the charger lid zone, about (38, 45) to (38, 50), clear of PTH tails. That carries the pad force straight through.
  - Move U101 or the S4 post so the QFN is 10 mm or more from the post edge.
  - Use soft-termination MLCCs on CHG_VIN.
  - Have the enclosure session confirm the pad squeezes against the coupled deflection.

### M3: the enclosure's L1001 pedestal is mirrored. It sits at Xb ~181, but the inductor is at Xb 173.3.
- `dome_cad/v2/scripts/board_layout.py` `part_rect()` computes `m["xb"] + p["x"]` and ignores the top-side mirror that the checker applies (`floorplan_pack.Placed.pt`: x0 + W - x).
  - L1001 local x is 15.05 in the module of width 22.38 placed at xb 166, so the board centre is Xb 173.33.
  - The enclosure computes 181.05. Its output pedestal is Xb 174.8..187.3, while the inductor body is Xb 167.6..179.1.
  - ENCLOSURE_PAD_FORCES.md lists "~(181, -28)".
- The overlap is 4.3 of 11.5 mm. The pad sits over U1002 / C1005 instead (no contact, because the pedestal is 4.75 mm up). The only place the reader is used is this optional pedestal, but the same function would misplace anything else it is asked for.
- Settle: the enclosure session fixes `part_rect` to use the board's transform, or the board session exports part board coordinates.

### M4: 0.5 mm PV clearance is held against nets now typed at 87 to 92 V.
- The intent nets PV_POS, CHG_VIN, CHG_SW1, PV_CONN_P and PV_NEG are 87.1 V. CHG_HIDRV1 and CHG_BTST1 are 92.3 V [mine: `pack_checks5.intent()` dump].
- The checker uses `PV_CLR = 0.5` (`scripts/pack_checks6.py` line 23). That is mega prompt 5.6 "PV nets (up to ~50 V) ≥ 0.5 mm".
- IPC-9592 spacing for uncoated conductors at 30 V ≤ V < 100 V is 0.1 + 0.01·V mm (as reproduced at https://smps.us/pcbtracespacing.html), which gives 0.97 mm at 87 V and 1.02 mm at 92 V [mine]. I could not verify the IPC-2221B Table 6-1 values for 51 to 100 V from a primary source.
- Bring-up boards are uncoated, and mega prompt 16.2 asks for "IPC-2221 for 60 V, coated, with margin".
- Settle: owner decision on the PV-net clearance at the D-045 clamp, then set the DRC net class. It affects the charger module's internal spacing, which the floorplan cannot see.

### M5: the Pi buck feed (5.9 A) runs 165 mm around the lower edge, and the flow check FAILs.
- VLOAD_PI is 2.0 mm x 66 mm top plus VLOAD_PI_B 2.5 mm x 99 mm bottom. That is 17.8 mΩ, 0.62 W and about 105 mV, and the four pack-to-Pi chains run 0.92 to 1.12 W against 0.78 to 0.91 W targets (V16b check lines 24 and 96 to 97).
- Width is not the problem: 1.14 mm is needed at 5.9 A, 2 oz, 20 K by IPC-2221 [mine].
- The path is long because the Pi buck sits in the far leg from the bank node.
- Settle: in V17, pour it on both outer layers along the lower edge, or accept the loss in writing.

### M6: via fields are modelled at 0.6 mm pads on a 1.0 mm pitch. The project rule is 0.3/0.85 mm vias on a 1.3 mm pitch for non-GND fields.
- Source: `layer_count.md` line 30 rule 2 and line 44. Real non-GND fields are about 1.7 times the reserved area [mine].
- F_BB_P2 (14 vias in one row) needs 13 x 1.3 + 0.85 = 17.75 mm, against 14 mm reserved, and the `returns` check already FAILs on it with 14 mm. F01 needs 11.25 mm against 9 mm, and F_5V_PI needs 13.85 mm against 11 mm.
- I recomputed the via current: barrel π·0.3·0.018 = 0.0170 mm² gives 0.96 A per via at 20 K (IPC-2221 internal formula) [mine], which matches.
- Settle: set the checker's via-field geometry to the project via and re-run returns/fields.

### M7: three inter-block signal nets have no lane.
- The nets are CHG_VABS (178 mm, Pi GPIO to the charger's hold-voltage FET), CHG_TS2_LEAD (the A2 NTC) and P2_NTC_ADC ("shared nets" FAIL; layout `unrouted`).
- `channels` reports capacity in every cut, so this is not proven unroutable. But an NTC lead and a charger control line without a lane will be routed late, through the charger or bank area.
- Settle: give each a lane in V17 that keeps 2 mm from CHG_SW1, CHG_SW2 and PI_SW.

### M8: the Pi-leg corner is 68.9 mm from the nearest screw (`reach` FAIL, rule relaxed by the owner). A 20 N unplug pull at J1401/J1402 lifts the corner 1.6 mm.
- Plate model as in M2, with the rests released in uplift [mine]: 1.58 mm at (189, -1). Strain near the Pi buck parts is up to about 230 µε. A 20 N push gives 0.56 mm.
- Lowest bending modes on the five posts with typical part masses are 179 Hz (charger corner) and 213 Hz (Pi-leg corner) [mine]. Transport vibration is not a concern.
- Settle: accept, or add a post or a preloaded clip near (185, -5).

### M9: the four SENSE+ lines all sit on the CHG_BUS net, so a DRC cannot enforce Kelvin pickup.
- Source: `HANDOFF_V16b.md` line 50. In the A1/A2 case the shunts share via field F03 and its stubs. A SENSE+ taken from shared copper reads the other pack's current as well.
- That error is in the safe direction (reads high), but it moves the charge limits.
- Settle: use net-tie footprints per shunt, or per-shunt sense nets in the netlist, so that a DRC can enforce Kelvin pickup.

### M10: the thermal spacing check counts only the charger and the Pi buck as hot. D-044 makes the charger's 7.5 A ceiling a daily state.
- `HOT_MODS = ("b01_charger", "b10_pi", "b12_boost", "b07_aon")` (`scripts/floorplan_pack.py` line 157). The ten ideal-diode FETs in one row (up to 1.3 to 1.65 W each at 12.6 A, `thermal.md`), the four 10 A fuse holders side by side and the BTG7016A (up to 1.48 W) are not in it.
- `thermal.md` assumes an 85 °C board everywhere. No calc derives board temperature from the floorplan's heat density.
- The charger block is 5.85 / 8.86 W at 8.03 A (`thermal.md` section 2). Until D-044 that was a fault bound. It is now the normal high-sun point, and the lid FET contact is weak (M2).
- Settle: a board-level heat map from the floorplan, or a bench soak at 7.5 A charge plus full load before Gate 3.

### L1: `ui_audiomoth` still places R1403, which is not in the netlist [mine: coverage comparison].

### L2: no fiducials and no edge rails are planned for a 212 x 144 mm irregular outline. JLCPCB's help says rails and fiducials are required for Standard PCBA and that it adds them by default (https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order). Plan the rails around the plug edges and legs.

### L3: heights are tight against the lid.
- The fuse holders (Keystone 3557-2 with fuse) are 15.0 mm against 15.5 mm room (`outline_V8.json` rules `clear_above_mm`). The envelope v5 says 17.1 mm, so there is a source conflict.
- The 12 mm 100SXV15M polymers are SMD at JLC. I did not verify the maximum component height JLC can place.

### L4: J201 and J1001 (and probably the Mini-Fit Jr headers) are hand-fit through-hole on 2 oz outer copper, tied solid to the inner-1 plane and to wide pours (`DECISIONS.md` line 321 calls it "a bench item"). Specify thermal-relief spokes on the plane for hand-fit pins, or a preheater in the build note.

### L5: the layout `notes` still say "NO via-field place for 9 vias of GND within 3.0 mm of (52.3, 52.3): plane return of Q103", while the check reports G_Q103 present and passing. Clear the stale note.

---

## What I verified and found correct
- No part-courtyard overlaps among the 365 placed parts, across all modules in board frame [mine, independent of the checkers].
- Module checks on the eight V7 modules V16b uses (cluster_check, filtered run): PASS. That covers 0 overlaps, worst decoupling 1.18 mm, hot loops traced, gate paths, bootstrap and Kelvin routes in the charger module. Charger hot-loop estimates are 13.6 to 16.5 mm² (module file). The EVM area is not on file, so the 1.2x EVM rule cannot be judged.
- Checker V9 reproduces the stored V16b output line for line, except the two lines changed by the D-044 netlist (H1).
- Copper widths by the IPC-2221 external formula at 2 oz and 20 K [mine]:

| Current | Needed width | Drawn |
|---|---|---|
| 5.9 A | 1.14 mm | 2.0 to 2.5 mm |
| 6.7 A | 1.36 mm | 3.0 mm |
| 12.7 A | 3.28 mm | 6.6 to 6.75 mm |
| 8.5 A (CHG_BUS) | 1.9 mm | 4.5 to 12 mm |

  All drawn widths are above the requirement. Via current is 0.96 A per 0.3 mm via [mine].
- The lid-pad force figures in ENCLOSURE_PAD_FORCES.md are consistent with the pad modulus and squeezes: inner FET pad 8.2 N/mm x 0.2 mm plus outer 11.5 N/mm x 0.6 mm gives about 8.5 N [mine].
- Lowest bending modes are 179 Hz and above.

## What I could not verify
- IPC-2221B Table 6-1 values for 51 to 100 V (no primary copy). JLC's maximum SMT component height. Any MLCC or QFN sustained-strain limit with a citable source.
- The pad modulus (TGP 3000ULM TDS not opened by me), FR-4 flexural modulus for this stack (assumed 20 GPa), and the post clamp stiffness.
- Plug room and latch access in front of each connector. I relied on the checker's `stretch`/`metal` checks and did not re-derive them from connectors.md.
- Whether the fuse holders and the iso-cell FET row run hot together. There is no fuse dissipation figure on file that I checked.
- That the enclosure's current CAD, if rebuilt with `--layout`, matches V8's polygon (I compared post lists only).

## Checks of the checkers
- Re-ran `floorplan_pack_v9.py` on V16b (output to scratch): 5 FAILs today against 4 stored. Cause in H1.
- Seeded faults against V9 (in memory): S1 R501 removed CAUGHT; S6 U501 removed CAUGHT; S5 C503 removed **MISSED**; S7 C112 on Q101 **MISSED**; S8 C309 on U302 **MISSED**; plus a no-op control. My S3 and S4 seeds landed outside the outline and only exercised `inside`/`screws`, so they say nothing about post proximity or PV spacing.
- `cluster_check.py`: the full run crashes (line 401). The filtered run passes. Its coverage check has not run on the V7 set.
- The author's 12 of 12 seeded faults (`out/V16b_seeded_faults.txt`) cover lanes, isolation, stack-up and returns. None of them seeds a missing part, a courtyard overlap inside a module, a part next to a post, or a PV-clearance breach.

## Scores (out of 10)
- **Electrical correctness (placement view): 5.** The power copper is sized correctly with margin, but the four charge paths as drawn no longer match the netlist (C1, H1).
- **Protection and safety: 5.** PV spacing is held at a 50 V rule against 87 to 92 V nets (M4). MLCC flex at the PV bus is not addressed (M2).
- **Thermal: 5.** The charger now runs at its old fault bound by design, the lid FET contact is mostly lost to board flex, and there is no board-level heat map.
- **Manufacturability: 6.** One-sided SMT, 0 overlaps, decoupling within 2 mm. Rails and fiducials are not planned, hand-fit THT goes onto 2 oz planes, and heights are tight.
- **Testability and bring-up: 6.** Test points are present in every module. Probing with the lid fitted is not possible. I did not audit DFT further.
- **Documentation and traceability: 5.** The handoffs are explicit, but the D-044 fit claim used the wrong box, the stored check is stale, and the enclosure envelope is a round behind (H2).
- **Schedule realism: 3.** C1, H1 and H2 each need a floorplan or enclosure round before Phase 4. The Dec 5 / Dec 8 gates leave no room for that.

Sources: https://smps.us/pcbtracespacing.html (IPC-9592 spacing formula); https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order (rails and fiducials); https://iconnect007.com//article/66378/ipc-sets-standards-on-strain-gauge-tests/66381/smt (IPC/JEDEC-9704A is a method, not a limit table); https://resources.altium.com/p/using-an-ipc-2221-calculator-for-high-voltage-design (IPC-2221 column meanings).
