FIT TO FREEZE WITH FIXES: the plan (netlist V6f + floorplan V11_D96) can be frozen for schematic capture and placement once fixes 1 to 3 below are applied. It is NOT FIT to order. Findings: 0 critical, 4 high, 7 medium, 5 low.

# Critic: Dome A core board, plan freeze (netlist V6f, floorplan V11_D96), 3 Dec 2026

Scope: `overnight/2026-12-01` at HEAD 1c38a71. I read the mega prompt sections 1, 5.6, 7, 8, 12, 15, 16, 19 and 20. I read `state/intent/*.yaml`, `state/intent_netlist.yaml`, `ARCHITECTURE_V6.md`, `overnight/checks/V6F_SUMMARY.txt`, `intent_rules_v6f.txt`, the calcs named in the brief, `layout_V11_D96.json`, `out/V11_D96_check.txt`, `out/FINAL_floorplan.png`, `FINAL_HANDOFF.md`, `PACKING.md` rounds 22 and 23, `DECISIONS.md` D-024 to D-030, `RISKS.md`, and the two previous V6 critic reports. I read datasheet text at the source for the BTG7016A (p.55), TPS56837 (p.5, p.15), LP-MINI 0891 (p.1) and INA228 (p.4 to p.6).

Nothing in the repo was changed except this file. Every re-run and every seeded fault ran on a `git archive HEAD` copy outside the repo. That copy has been deleted.

## Answers

### 1. Netlist: does anything make the board fail or become unsafe on first power-up? Is the V6f current-typing method sound?

**First power-up with no firmware.** I found nothing in the netlist that burns at first power-up.
- Every load except the Pi rail defaults OFF:
  - SL_SW_EN and SL_DEN each have a 4.7 k pull-down.
  - AM_EN has R1402.
  - The dock charge-diode EN lines have R429 and R459.
- The Pi rail defaults ON. The owner accepted this (ARCHITECTURE_V6 item 2).
- The charger starts at the 2.32 A pin ceiling and holds 13.5 V.

Two things can still fail at first power-up or soon after:
- H1: as the floorplan draws it, the charge feed to the A packs burns once firmware raises the charge current.
- H3: the no-firmware start from a flat bank is unproven.

**The V6f typing method is sound practice.** It types each net at the largest current its loads can draw up to their own limiters, and it checks bolted shorts by the fuses' I2t on the copper. This is the same structure as low-voltage installation practice:
- overload protection may be omitted where the load cannot overload the conductor (IEC 60364-4-43, clause 433.3);
- short circuits are checked against conductor heating (the same standard's k-factor table 43A).

I read only the clause titles of that standard, not its text. The limiters used are real and pin-set:
- BTG7016A curve 3: 20.74 to 22.46 k, IDC 5.5 / 6.1 / 6.7 A (btg7016a-1epw.pdf p.55, verified).
- TPS56837 ILIM-1 valley limit: 6 / 7.2 / 8.5 A (tps56837.pdf p.5, verified).

I recomputed the numbers by hand and they match:
- Load sum 12.59 A.
- Pi buck input at its limit: 9.8 x 5.247 / (0.94 x 9.36) = 5.84 A.
- Four-fuse let-through on a 6.5 mm 1 oz strip: 157 K on one layer, 39 K doubled (102 A2s x 16; fuse figure verified on LP-MINI p.1).

The method has three weaknesses:
- **The gate is blind.** The load list is hard-coded. A new load on VLOAD with no limiter passes every checker (my seed S4).
- **The residual risk is real but misdescribed.** Section 2.6 frames it as a copper-sizing question. A sustained 28 to 52 A resistive fault is 400 to 700 W at the fault site, a fire whatever the copper width. On this board the likeliest cause is a cracked battery-direct MLCC (H2). The cheap fix is a part-number choice, not a new circuit.
- **The 94 % buck efficiency at 9.8 A is not on file.** At 90 % the bus figure is 6.10 A and the load sum is 12.85 A, 2 % over the typed 12.6 A (L3). The copper margin covers that gap.

### 2. Floorplan: are the six failing checks blocking with the 4-layer stack (inner 1 solid ground)?

None of the six forces a block to move by more than a few millimetres. This holds only if two things are settled before freeze: 2 oz outer copper (SPEC 1.4 already asks for it), and plane rules that replace the strip-return model (fix 3).

Evidence that the arrangement is close: round 22 drew all 15 required buses on the same column stack (PACKING.md R22.1 T10). Round 23 lost four of them only because the V6f widths grew to 6.5 mm (R23.2).

| Check | What fails | Verdict |
|---|---|---|
| `returns` | Every bus segment is given its own ground-return strip and a 9 to 13 via ground field "within 7 mm of the bus end" (layout `unrouted` and `notes`). | **Not blocking. This is a model artefact.** On a board with a solid inner-1 plane, DC return current enters and leaves ground only at:<br>• the pack-minus, J1201 and J1001 through-hole pins, which land on inner 1 directly;<br>• the charger and Pi-buck PGND.<br>There is no return at the midpoint of PK_A1 or BANKL_A1. Plane capacity: a 60 mm wide band of the 0.0152 mm inner copper carries 12.6 A at about 10 K rise (IPC-2221 internal formula, [calc]). The split bottom fill (6 regions) does not matter once it is stitched to inner 1. The check must be replaced by plane rules (M5), not satisfied. |
| `balance` | BAT_BANK_P1 (dock R drains to the bank bar) is not drawn. | Not blocking. The gap from the dock R cell's top corner (Xb 97.25, Yb 68) to the bar (Xb 104.85) is about 8 mm. Needed: 4.1 mm per side doubled at 1 oz (trace_widths 2.5), or 2.0 mm at 2 oz. |
| `routes` | BAT_BANK, VBAT_SYS and VLOAD are each in 2 pieces. | Not blocking. These are the undrawn segments BAT_BANK_P1, VBAT_SYS and VLOAD_SL. Round 22 T9 drew VBAT_SYS 4 x 4 mm (top) and VLOAD_SL 4 x 40 mm (bottom). |
| `corridors` | SL_VIN, VLOAD_SL, VBAT_SYS and BAT_BANK_P1 missing; VLOAD_PI 289 mm. | **Conditionally blocking. See M1.** The dock R / A1 gap (Xb 97.25 to 109.14, 11.9 mm) must take SL_VIN (2.7 mm at 1 oz), BAT_BANK_P1 (4.1 mm per side) and CHG_BUS_R (3.8 mm). Below the cells, beside post S13, about 11.3 mm is free (Xb 91.65 to 103.0) for SL_VIN. My arithmetic, with 0.5 mm clearances:<br>• top layer: 2.7 + 4.1 + 1.5 = 8.3 mm;<br>• bottom layer: 4.1 + 3.8 + 1.5 = 9.4 mm.<br>So it fits at 1 oz with doubling and easily at 2 oz. If it does not fit in routing, the Starlink switch moves down beside J1201; that is the only block move I can see. VLOAD_PI at 289 mm costs 0.31 W at the 2.1 A typical draw. This is efficiency only: the 1.41 V UV-cut hysteresis is far above its 0.15 V drop. |
| `flow` | CHG_BUS to the A1 / A2 charge diodes is drawn at **0.5 mm** (42.8 / 53.0 mohm against 3.88 mohm). The Starlink chain is not drawn. +5V_PI is 3.14 mohm against 2.0 mohm. | **Must be fixed before freeze. See H1.** At 2 oz each stub is 1.9 mm, and two fit in the 7.78 mm window between the PK_A1 and PK_A2 pads (PACKING R23.2). At 1 oz the two 3.75 mm stubs plus clearance need 8.0 mm, so either feed one diode from the bottom through a 9-via field, or move the A cells apart by about 0.3 mm. +5V_PI: the buck and J1001 are adjacent, so this is a width problem in routing. |
| `shared nets` | The I2C_A lanes and SL_IMON have no lane. | Not blocking. These are signal nets. The `channels` check passes on every cut. |

### 3. Exceptions the owner must sign (one line each)

1. D-029 and D-030 confirmed in his own words. Today both are still "relayed" (DECISIONS lines 301 and 311).
2. The Pi 5 V rail is ON by default; only the hardware UV cut (stop 9.36 to 10.83 V) turns it off.
3. No recovery timer: a Pi that halts without an RTC alarm, or hangs, stays dark until someone presses the button or cycles power.
4. The Starlink force-on jumper is dropped. REL-009 / 16.4 is not met for the dish.
5. Docks charge only while the Pi is awake. The wing temperature limit lives in Pi software only.
6. Reversed pack: its charge FET body diode, U103, the U101 SRP / SRN pins and the charger polymers go outside their ratings for about 1 ms (reversed_pack_v6.md section 6 text).
7. J1201 is a JST VH: tin contacts, a 16 AWG lead, and "no pack plug mates" is untested (bench B7).
8. BTG7016A stock is 70 at JLC, under REL-011's 500. Pre-buy, or accept the fallback, which loses the I2t curve.
9. The bus has no limiter of its own. A resistive fault between a fuse and a load limiter can draw 44.1 A at night or 52.1 A by day (trace_widths 2.6), and only fix 2 lowers the odds of one.
10. J301 / J321 are rated 9.5 A, under the 10 A fuse's 10.70 A hold at 45 C (protection_coordination C1).
11. J401 / J431 at 11.1 A typed are 111 % of their derated 10.0 A (R18).
12. Dish overload between about 11 A and 21 A: the A-pack fuse may open before the switch's slow I2t corner (C6, 8 FAIL rows).
13. Charger firmware rules: set ICHG from the packs actually present, and never leave ICHG_REG high with the pin disabled (C10: 20 A defect case; C11: 8.03 A into one 3.45 A wing).
14. PV input limit of 7.32 A against F201's hot allowance of 7.20 A at 70 C (C9-lim-70), until the panel datasheet arrives.
15. L1001 reaches 134 C against its 125 C maximum when the Pi rail sits at the buck limit (M4).
16. One A pack outside 0 to 45 C, or its NTC unplugged, stops charging for every pack (B01 owner ruling (b)).
17. Pi header voltage is 4.874 V worst case at 5 A, under SPEC's 5.0 V. The PWR-007 +/-2 % window is exceeded (pi_rail option D).
18. Pi end of the harness: four +5 V circuits merge onto header pins 2 and 4 (M2).
19. The dish runs straight from the bus. The firmware start rule (bank at 11.0 V or more) is below the dish's 12.0 V sheet minimum.
20. 18 capacitor-derating FAILs, the R6 rows of intent_rules_v6f (100 V parts at 52 % on PV, polymers at 87 % of rating at the clamp), and 5 R4 window FAILs.
21. INT-005 (one main fuse) and INT-004 (no wrong-socket mating) as now built. Plus the disposition of the 34 MCU-era requirements.

### 4. Verdict

**Yes, with these fixes (ranked).**
1. **Decide 2 oz outer copper now and reserve the four tight copper paths as keep-out corridors in the frozen floorplan** (H1, M1):
   - the CHG_BUS feed to the A1 and A2 charge diodes, at ≥ 3.8 mm at 1 oz or ≥ 1.9 mm at 2 oz, never 0.5 mm;
   - SL_VIN down the dock R / A1 gap;
   - BAT_BANK_P1;
   - VLOAD_SL.

   If any of them does not fit, move the Starlink switch beside J1201 now, not during routing.
2. **Specify soft-termination or open-mode MLCCs** (or series pairs) for every capacitor directly on BAT_BANK, VBAT_SYS, VLOAD, the four pack nodes and CHG_BUS. Add a placement rule that keeps them away from screw posts, board edges and the Mini-Fit / fuse-holder bodies (H2). BOM-only.
3. **Replace the floorplan `returns` model with plane rules, and re-issue `layer_count.md` for V6f** (M5, M6). The plane rules:
   - inner 1 carries GND only, as an explicit check;
   - via fields with unused inner pads removed, or a pitch of 1.3 mm or more, so a ground web survives;
   - a stated number of vias per power-ground pad;
   - solid or current-rated pad connections for high-current through-hole ground pins.

   `layer_count.md` still carries its "STALE since 2 Dec" banner.
4. **Close the typing gate's blind spot** (M3): derive the VLOAD / BAT_BANK consumer list from the netlist, and STOP on any consumer without a declared limiter. Add seed S4 to the seeded set.
5. **Owner signs the exceptions list above.** Book the flat-bank no-firmware start on a BQ25756EVM (H3) and bench B-J2 / B7 before Gate 3. These are not freeze blockers; they are order blockers.

## Findings (most severe first)

### H1. As the floorplan draws it, the charger rail reaches the A1 and A2 charge diodes through 0.5 mm copper. That copper burns once firmware raises the charge current.
- **Evidence:**
  - `out/V11_D96_check.txt` line 22: "R_CHG_BUS_isoA1 (CHG_BUS) is 0.50 mm wide at its narrowest: 8.5 A needs 3.8 mm"; 42.80 / 52.98 mohm against 3.88.
  - Layout `unrouted`: "CHG_BUS_A1 / A2: no free top strip of 3.75 mm at the start end".
  - Charger ceiling with Pi firmware: 8.03 A (trace_widths 2.3).
  - IPC-2221 external, 0.5 mm x 0.035 mm = 27 mil2 [calc]: about 29 K rise at the 2.32 A no-firmware ceiling, and about 490 K at 8.03 A. The second figure is far outside the formula's range; in practice the track fuses or lifts.
- **Why it matters:** the board passes no-firmware bring-up, then destroys its own charge path the first time firmware sets a field charge current.
- **What settles it:** fix 1 (2 oz, or a bottom feed through a 9-via field, or the A cells moved apart by about 0.3 mm), shown by a floorplan check with `flow` clean for CHG_BUS.

### H2. Standard-termination 1206 MLCCs sit directly on battery nets that have no current limiter below 44 to 52 A. A flex crack becomes a resistive short that no fuse clears.
- **Evidence:**
  - BAT_BANK bulk C503 to C506 are 10 uF 50 V X7R 1206, CL31B106KBHNNNE, a standard-termination part.
  - The VLOAD input caps C1007 to C1009, C1015 and C1016 are the same part (net listing from `intent_netlist.yaml`).
  - trace_widths 2.6 states there is no limiter between the fuses and the load limiters (44.1 A at night, 52.1 A by day).
  - The board has 14 screw posts and right-angle Mini-Fit headers with plug forces near the bank.
  - TDK says flexure cracks can lead to short circuits, "heating or ignition", and that humidity speeds the progression from an open crack to a short. Its countermeasures for battery lines are soft termination and serial or open-mode designs (TDK Flex Crack Countermeasures, linked below). KEMET says the same in its flex-mitigation overview.
- **Why it matters:** this is the most likely real-world cause of the residual risk the owner is being asked to sign. The station is tropical, humid and unattended.
- **What settles it:** fix 2. A part-number change and a placement rule; no new circuit.

### H3. Recovery from a flat bank with no firmware (every pack in BMS cut-off, PV rising at dawn) is unproven. On this board the Pi is the only computer.
- **Evidence:**
  - `pack_isolation_a3.md` line 32: "no-firmware start from 0 V is **bench only**".
  - The only repair is JP103 (level A link), which "breaks D-026" (pack_isolation_a2.md line 517).
  - The EVM purchase is still an open owner item (pack_isolation_a3.md line 694).
- **Why it matters:** the mega prompt's acceptance test needs a forced flat-battery recovery (16.6). If the charger does not start into an empty rail, the first deep discharge ends the deployment.
- **What settles it:** a bench afternoon on a BQ25756EVM with the no-firmware pin setup into an empty rail, before Gate 3. The footprint fallback already exists; no plan change.

### H4. The whole V6 plan still rests on rulings marked "relayed, to be confirmed" (carried from critic v6b H1).
- **Evidence:** the DECISIONS.md D-029 heading (line 301) and D-030 (line 311) are unchanged. HUMAN GATE 1 is "NOT REACHED" (line 245).
- **What settles it:** the owner's confirmation in DECISIONS.md, item by item.

### M1. The dock R / A1 gap is the one place where routing could force a block to move.
- **Evidence:**
  - PACKING R23.2: the gap "must carry SL_VIN (top), BAT_BANK_P1 (bottom), CHG_BUS_R (bottom) and VLOAD_SL across it: over-full".
  - Gap from the tunables: Xb 97.25 to 109.14 at the cells, and 91.65 to 103.0 beside post S13 (S13X 105.09).
  - My width sums: 8.3 mm top and 9.4 mm bottom at 1 oz with doubling. That fits in 11.9 mm, with little margin once the FET-pad clearances are counted.
  - Round 22 T3 drew SL_VIN at 129 mm only by going round. The Starlink chain limit is 15 mohm (starlink_direct line 217).
- **What settles it:** fix 1, the corridors reserved now. Fallback: put the switch beside J1201.

### M2. The Pi end of the harness cannot be built as the rules require: four board +5 V circuits must land on two header pins.
- **Evidence:**
  - `B10_pi.yaml` line 154: +5V_PI on J1001.9, .10, .19, .20.
  - `rpi5.md` line 98: "5V: pins 2 and 4 (two pins only)"; line 164: header contact rating NOT FOUND.
  - Distributors list the C-Grid III 90119 crimp at 3 A, 22 AWG maximum (RS 90119-2111). So 5 A over two pins is 2.5 A each, 83 % of 3 A, over the 80 % rule (16.1). At the 9.8 A buck limit it is 4.9 A per pin.
  - Two wires into one 22 AWG terminal is outside the terminal's range; a Y-splice is forbidden by 1.3.
- **Why it matters:** the V6e change fixed the board-side contact rating and moved the overload to the Pi end, which nobody rated.
- **What settles it:** an owner decision on the Pi-end method, plus a measured header temperature at 5 A on the bench. This is a harness item; the board is unaffected.

### M3. The typing method's gate cannot detect a new, unlimited load.
- **Evidence:** seed S4 (below). A part on VLOAD whose output net has no `i` field passes `trace_widths.py`, `thermal.py` and `protection_coordination.py` (rc 0 each) and `intent_rules.py` (31 failures, unchanged). The load sum 6.7 + 5.84 + 0.05 is fixed in the script (trace_widths 2.1).
- **Why it matters:** the method is only as sound as the completeness of its limiter list, and schematic capture will add parts.
- **What settles it:** fix 4.

### M4. L1001 runs over its maximum rating in a sustained soft overload of the Pi rail.
- **Evidence:**
  - thermal.md row "L1001 ... 10.2 A DC: 134 C worst against 125 C".
  - The TPS56837 hiccups only when the output falls below 65 % (p.15, section 6.3.5). A harness or Pi fault that holds the output above about 3.3 V therefore stays in valley limit indefinitely (6 to 8.5 A valley, p.5).
- **What settles it:** owner exception, or a larger inductor of the same footprint class (a part change, not a circuit change).

### M5. The floorplan checker models returns wrongly for a plane board, and the inner-1 ground-only premise is enforced only by accident.
- **Evidence:**
  - Layout `notes`: "NO via-field place for 13 vias of GND within 3.0 mm of (125.5, 53.8): ground end of the return of BANK_A1". No return current exists at that point.
  - My seeds S10 to S12 moved non-GND lanes onto inner 1. All three were caught only as "overlap" with the drawn 39 mm GND_BANK_A1 / GND_VLOAD_PI strips. There is no rule that inner 1 is GND-only, so retiring the strip model removes the only guard.
  - Via fields are drawn at 1.0 mm pitch (every field in the layout). JLCPCB's inner-layer rule is via hole to copper 0.2 mm (capabilities page below). A 0.3 mm via therefore leaves at most a 0.3 mm web if unused inner pads are removed, and none if 0.6 mm pads are kept. A row of 9 vias becomes a 9 mm slot in the plane.
  - JLCPCB's default inner copper is 0.5 oz (same page). The through-hole ground pins of the pack and load connectors carry up to 12.6 A into that plane. Default thermal-relief spokes on an 0.0152 mm plane are a bottleneck. Solid connections make hand-fitting the through-hole headers hard.
- **What settles it:** fix 3.

### M6. The layer-count justification is not current.
- **Evidence:** `layer_count.md` line 3 banner: "STALE since 2 Dec ... re-run pending". Its R-sections argue from V6_D96 and the removed RP2350, and the 2 oz price is NOT ON FILE (R5 table). Mega prompt 19.5 makes this Gate 1 content.
- **What settles it:** a re-issue on V11_D96 / V6f that names the 2 oz decision (fix 3).

### M7. One A pack's temperature input stops charging for all four packs.
- **Evidence:** `B01_charger.yaml` line 9, owner ruling (b): "one A pack outside 0 to 45 C stops charging for all". The TS node reads open when the NTC is unplugged (CHG_TS note: "5.2 V ... NTC unplugged").
- **Why it matters:** RISKS R-011 (CRITICAL, open) puts box air near 72 C on a typical 45 C day. A hot A pack, or one unplugged for service, halts all solar charging.
- **What settles it:** owner exception (item 16), plus the enclosure thermal result on file.

### L1. R15 fails permanently because its rule table predates the V4 topology.
"VBAT_SYS has no fitted path from ... CHG_BAT" (intent_rules_v6f line 96). The Dc / Dd FETs are not listed as pass parts. A check that cannot pass is not a check: update the rail table.

### L2. The ARCHITECTURE_V6 J1001 table is pre-V6e.
It shows AM_EN on circuit 8 and circuits 9 / 10 empty; the netlist has +5 V on 9 / 10 and AM_EN on 13 (`B10_pi.yaml` line 154; V6e notes).

### L3. The bus-side Pi buck figure rests on an efficiency that is not on file.
It uses 94 % at 9.8 A, which is NOT ON FILE. At 90 % the load sum is 12.85 A, 2 % over the typed 12.6 A [calc].

### L4. The Dd single-FET row is pessimistic.
"105 % of 12 A on one FET" assumes no sharing. At 12.6 A both LM74700 channels are beyond their 20 mV regulation, so the two FETs share by RDS(on). This is reasonable physics, but it is not on file.

### L5. VLOAD_PI routes a 289 mm detour.
It costs 0.31 W at the typical draw and 2.4 W at the limit [calc: 71 mohm]. Routing should take the short path.

## What I verified and found correct
- `intent_check.py --check`: stored netlist identical to a fresh build (PASS). `intent_rules.py` output identical to `overnight/checks/intent_rules_v6f.txt` (31 FAIL, same rows).
- `trace_widths.py`, `thermal.py` and `protection_coordination.py` re-run on HEAD give byte-identical .md files.
- `floorplan_pack_v8.py layout_V11_D96.json` gives the same 30 / 36 and the same six failures (stored text untruncated; content identical).
- BTG7016A curve 3: window 20.74 to 22.46 k, IDC 5.5 / 6.1 / 6.7 A, tau 7 to 13 s (p.55, read). R1205 21.5 k is inside.
- TPS56837 ILIM-1 valley limit 6 / 7.2 / 8.5 A (p.5); hiccup below 65 % (p.15); OVP at 125 % (p.5).
- LP-MINI 0891: 110 % for 360,000 s minimum, 135 % opens in 0.75 to 120 s, 200 % in 0.15 to 5 s; 0891010 typical I2t 102 A2s (p.1).
- Load sum, Pi bus figure, adiabatic 157 K / 39 K: recomputed by hand, match.
- Default-off pull-downs on SL_SW_EN (R1211), SL_DEN (R1203), AM_EN (R1402) and P1_CHG_EN (R429), from the netlist.
- Inner 1 in the layout carries GND corridors only (3 of 76 corridors, all GND).

## What I could not verify
- Whether the BQ25756 starts and regulates into an empty CHG_BUS with no firmware (H3).
- MWSA1004S temperature rating: its PDF text did not extract. The 125 C figure in thermal.md is taken as written.
- Pi 5 header pin current rating and the Pi's input protection on the header path (rpi5.md: NOT FOUND).
- The Molex C-Grid III rating from Molex itself: distributor figure only.
- LM74700 current sharing in parallel at 6 A each.
- The text of IEC 60364-4-43 clauses 433.3 and 434 (table of contents only).
- Clearing I2t of the 0891010 at 14 V DC (only the melting I2t is published).
- JLCPCB price for 2 oz outer on this outline.
- BTG7016A and J1001 stock today.
- Box thermal model for V6f (thermal.md section 3: not re-run).

## Checks of the checkers
All seeds ran on a scratch copy. Calc outputs were restored after each seed.

| Seed | Target | Result |
|---|---|---|
| S1: BAT_BANK / VBAT_SYS `i` 12.6 -> 10.0 | trace_widths.py | CAUGHT (STOP: "typed at the section 2.2 figure 12.59 A") |
| S2: R1205 21.5 k -> 9.76 k | trace_widths.py | CAUGHT (STOP: curve-3 resistor check) |
| S3: new switch on VLOAD with a typed 5 A output net | trace_widths.py | CAUGHT (STOP: "missing: ['SPX_OUT']") |
| S4: the same switch with an untyped output net | all three calcs + intent_rules | **MISSED** (rc 0, rule failures 31 unchanged): M3 |
| F2: CHG_TRUNK_1 geometry narrowed to 1.0 mm | floorplan checker | CAUGHT (`corridors` and `flow`: "1.00 mm wide ... needs 3.8 mm") |
| F3: +5V_PI via field shrunk to 1 via | floorplan checker | CAUGHT (`fields` FAIL: "10 needed for 9.8 A") |
| S10 to S12: a non-GND inner-2 lane moved to inner 1 | floorplan checker | Caught only as overlap with a drawn GND return strip; no inner-1 GND-only rule exists (M5) |

My first versions of seeds F2 and F3 edited label fields (`width_mm`, `vias`) that the checker does not read. They are not counted. The check reads geometry, which is correct.

## Scores
- Electrical correctness: 7/10. Limiters and values check at the source; the typing method is sound. Two derived figures are not on file (buck efficiency, Pi header rating).
- Protection and safety: 5/10. No bus limiter, standard MLCCs on battery-direct nets, and a list of signed exceptions. Each risk is stated, but the fire path is the cheapest one to remove and is still open.
- Thermal: 5/10. L1001 is over its maximum at the limit, and R-011 (box air about 72 C) is open. The FET rows are inside their limits.
- Manufacturability: 5/10. 2 oz is undecided; the 1 mm via-field pitch perforates the plane; J1001 and J201 have no LCSC number; BTG7016A stock is 70; the Pi-end harness has no buildable method.
- Testability and bring-up: 6/10. A test pad on every rail and EN line (R25); the no-firmware first power-up is safe. The flat-bank recovery path is unproven.
- Documentation and traceability: 6/10. Every number reproduces from its script. layer_count.md is stale; ARCHITECTURE_V6 J1001 table is stale; D-029 / D-030 are still relayed.
- Schedule realism: 2/10. Gate 1 was due 2 Dec and is not reached. "Board ready by Dec 5" needs capture, placement, routing and the Gate 2 review in two days; D-025 already projects the order for 14 to 16 Dec.

## Sources (outside the repo)
- [TDK, MLCC flex-crack countermeasures (solution guide)](https://product.tdk.com/en/products/solutionguide/mlcc_flex-crack.html)
- [TDK, Flex Crack Countermeasures (PDF)](https://www.mouser.com/pdfdocs/TDK-FlexCrack-Countermeasures.pdf)
- [KEMET, Technical Overview of Flex Mitigation Solutions](https://www.mouser.com/pdfdocs/TechnicalOverviewofFlexMitigationSolutions.pdf)
- [JLCPCB PCB capabilities (inner copper 0.5 oz default; via hole to inner copper 0.2 mm; 2 oz multilayer 0.15 / 0.15 mm; plating 18 um)](https://jlcpcb.com/capabilities/pcb-capabilities)
- [RS, Molex C-Grid III 90119-2111 (3 A, 22 to 24 AWG)](https://uk.rs-online.com/web/p/crimp-contacts/6704929)
- [IEC 60364-4-43:2008 contents (433.3 omission of overload devices; Table 43A k values)](https://cdn.standards.iteh.ai/samples/12974/f60aed57106343c38c677919978afb15/IEC-60364-4-43-2008.pdf)
