NOT FIT to hand to a professional layout engineer as "reasonably placed". Findings: 1 BLOCKER, 5 HIGH, 8 MEDIUM, 4 LOW.

# Placement reasonableness audit, floorplan V18 (commit d9b572a)

Independent critic, 5 Dec 2026. Artifacts only. Read-only on the design.

The question: would a professional layout engineer say every part is placed for a reason (grouped by function, next to what it serves, signal flow logical, routable in order), or would he say it looks random anywhere?

The answer: at block level, no randomness. Connectors are on their edges, power flows PV → protection → charger → OV barrier → CHG_BUS → pack paths → bank bar → loads, and the four pack/dock paths are tidy copies. **Inside the charger's control area, there is randomness.** About 20 small parts from the ICHG switch legs, the CE strap, the I2C buffer and the input damping network are scattered over a 60 mm strip. Two corners hold groups of unrelated parts that connect to nothing within 6 mm. An engineer who looks at U101's surroundings first, as anyone will, sees the same thing the last reviewer saw. A second, smaller problem repeats in every pack path: the LM74800 controllers sit 21 to 27 mm from the FET gates they drive.

## Inputs and method

- Layout `state/placement/layout_V18_D89.75.json`, sha256 `09be4bf7…1179`, which matches the hash in `out/V18_D89.75_check.txt` line 1 and in HANDOFF_V18 round 36.
- I re-ran the supplied `dump_parts.py` (checker V11 in-process) on this layout into my own scratch file. Its 435 parts are identical to the supplied `parts.json`: `a['parts']==b['parts']` → True. The run wrote nothing into the repo (git status unchanged).
- My scripts (session scratch, deleted after this report) did the following:
  1. **Connection length.** For every pad of every part, on every net except GND: the edge-to-edge gap to the nearest pad of another part on the same net. A part's "worst" value is the largest of those per-net minima. A part is flagged when its worst value exceeds max(5 mm, 3 × its module's median).
  2. **Decoupling.** For every capacitor with one pad on GND: the gap from its other pad to the pin of the IC it serves. That IC is the one named in the intent `role`, or else the nearest IC pad on the net.
  3. **Orientation.** Each 2-terminal part with two non-GND nets is flagged if turning it 180° would shorten the sum of its two nearest-neighbour links by more than 1.5 mm.
  4. **Test points.** The gap from each test point to the nearest copper on its net.
  5. **PV pairs.** Every pair of PV-class pads on different nets, checked against 1.0 mm.
- Netlist roles and blocks come from `state/intent_netlist.yaml` (built from `state/intent/*.yaml`).
- All distances are pad edge to pad edge, straight line. Routed lengths will be longer.
- Not re-reported, because they are already known: R112, TP108 and TP109 at U101 pins 9 to 12; the I2C_A, CHG_VABS, P1_NTC_ADC and PI_3V3 lanes; the L_switch_adc and R_PI_3V3_conn_pi corridors; the Pi-feed loss; R132 between Q101 and Q102.

Coordinates below are in the board frame Xb / Yb (mm), as in `out/V18_floorplan.png`. Xb grows to the left in that drawing. U101 sits at Xb 35 to 41, Yb 72 to 77; its pins 1 and 2 (SCL, SDA), 7 (CE), 8 (TS) and 9 (ICHG) are on its upper row at Yb 76.5 to 77.2.

---

## Findings

### B1 (BLOCKER): the ICHG switch legs of the charger are scattered across the whole control strip, and two corners of the charger hold groups of unrelated parts

**Statement.** The three ICHG legs are series FET pairs with 1 MΩ gate resistors. The two FETs of a pair, the leg resistor and the gate resistors sit up to 34 mm apart, at opposite ends of the charger's control area. Two 1 MΩ gate nodes sit within 1 mm of the SW2 switch node.

**Evidence** (connection-length script; positions are part centres):

| Part | Function | At (Xb, Yb) | Its partner | Gap |
|---|---|---|---|---|
| Q112 | A-pair chain switch 1 | (23.4, 74.8) | Q113 (57.4, 78.3), same chain, net CHG_ICHG_A2 | **33.13 mm** |
| Q115 | dock-1 series FET | (20.9, 78.8) | Q110 (53.4, 78.3), net CHG_ICHG_D1 | **31.10 mm** |
| Q116 | dock-2 series FET | (41.4, 47.8), between L101 and the bulk-cap row | Q111 / TP120, net CHG_ICHG_D2 | **23.87 mm**, and 27.72 mm to R184 (P2_CHG_EN) |
| R179 | RICHG3 leg resistor | (51.9, 72.3) | Q112, net CHG_ICHG_A1 | **28.63 mm** |
| R183 | 1 M gate resistor of Q110 | (51.9, 68.8) | Q115, net P1_CHG_EN | **30.28 mm** |
| R185 | 1 M gate resistor of Q112 | (19.9, 76.3) | R177, net A1_CHG_EN | **27.88 mm** |
| R186 | 1 M gate resistor of Q113 | (43.9, 67.3) | Q113 gate | **15.19 mm**; its pad is **0.58 mm** from C119's SW2 pad |
| R187 | 1 M gate resistor of Q114 | (45.4, 67.3) | Q114 gate | **11.84 mm**; its pad is **0.90 mm** from D104's SW2 pad |
| R137 / C134 | the one series RC on CHG_ICHG_N (DNP) | R137 (61.4, 79.4), C134 (15.2, 74.8) | each other, net CHG_ICHG_RC | **45.23 mm** |

- **East corner** (Xb 11 to 24, Yb 69 to 80). These parts sit together but belong to four different functions: R122 (CE strap), R159 (CE divider), C134 (ICHG RC), Q112 and R185 (A-pair leg), Q115 (dock-1 leg), R140 / R141 / D105 / D106 (A1 NTC lead). None of them has a same-net neighbour within 6 mm except the NTC parts with each other.
- **West corner** (Xb 61 to 73, Yb 63 to 80). It holds U106, R139, C136, TP101, JP102, R142 and R137 (findings H1 to H3).
- Why the ICHG network matters: ICHG (U101 pin 9) is both the hardware charge-current limit and the analog current monitor. `state/datasheets/bq25756.md` §5.2: IBAT = KICHG × VICHG / (RICHG × VREF_ICHG), datasheet p.24. Every leg is part of RICHG.

**Why it matters.**
- This is the "close to randomly" pattern of mega prompt §0.0, in the block a reviewer opens first. Nobody can route this in order: each leg doubles back across the control strip.
- Electrically, the 1 MΩ-fed gates of Q113 and Q114 have 12 to 15 mm traces that start next to SW2. At that impedance the gate discharge time constant is tens of microseconds, longer than a switching period. Edge-coupled charge can build up and switch a leg, which moves RICHG, so it moves the charge-current limit and the IBAT reading. Not measured; plausible enough that it should not be built this way.

**Concrete move.** Build the ICHG network as one strip west of R181. R181 stays at pin 9, where it is good at 0.68 mm. Use Xb 42 to 60, Yb 76 to 82, one leg per column: leg resistor → FET 1 → FET 2 in a straight line on the leg net, with each 1 MΩ gate resistor touching its gate pad.
- Columns: R114 (fixed) | R179 → Q112 → Q113 → Q114 → Q117 | Rleg-D1 → Q110 → Q115 | Rleg-D2 → Q111 → Q116.
- Put R137 + C134 together beside R181 on CHG_ICHG_N.
- Keep the strip at least 5 mm from any CHG_SW1 / CHG_SW2 copper.
- Bring the four enable lines (A1_CHG_EN, A2_CHG_EN, P1_CHG_EN, P2_CHG_EN, ICHG_A_EN) in from one side as a bundle.

**What settles it.** A re-placement, then this metric: every ICHG-network part's worst link ≤ 3 mm, and no 1 MΩ gate pad within 3 mm of a SW pad.

### H1 (HIGH): U106 (TCA9517A, the charger's I2C buffer) is far from both buses, and both of its bypass capacitors sit beside a different IC

**Evidence.**
- U106 is at (66.8, 77.8).
- Charger side: CHG_SCL is 29.55 mm and CHG_SDA 28.20 mm to the pull-ups R174 / R175. Those sit at U101 pins 1 and 2 (36 to 37, 77).
- Bus side: I2C_A_SCL is 35.84 mm and I2C_A_SDA 35.11 mm to U501.
- **C154** ("U106 VCCA bypass (pin 1, REGN)") sits at (34.0, 69.1), **32.65 mm** from U106 pin 1 and 2.19 mm from C120 at U101's REGN pin.
- **C155** ("U106 VCCB bypass (pin 8, PI_3V3)") sits at (45.2, 72.4), **20.15 mm** from U106 pin 8.

**Why it matters.** A buffer with no local bypass, on two 30 mm stubs, does not isolate anything. It also adds 60 mm of I2C trace inside the charger. Mega prompt §19.2 asks for decoupling within 2 mm. These caps are 10× and 16× that. I did not read the TCA9517 datasheet's layout section; the 2 mm figure is the project's own rule.

**Move.**
- U106 to Xb 28 to 33, Yb 79 to 83, just east of U101 pins 1 and 2.
- C154 within 1 mm of U106 pin 1, C155 within 1 mm of pin 8.
- Its A side goes straight to R174 / R175; its B side becomes the single I2C_A stub to the bus lane.

### H2 (HIGH): the input damping network and the CHG_VIN test point are in the charger's far west corner, 38 to 40 mm from the input

**Evidence.**
- R139 (10 Ω, "input damping resistor (EVM R10)") is at (69.7, 77.4). Its PV_POS link to the nearest PV_POS pad (R103) is **38.04 mm**. Its CHG_VIN_DAMP link to C136 at (71.8, 64.7) is 9.39 mm.
- TP101 ("test point CHG_VIN") is at (72.1, 76.2), **40.36 mm** from any CHG_VIN pad.
- The input itself (R101 RAC_SNS at Xb 12 to 15, Yb 52 to 58; C103 at Xb 1 to 9.5, Yb 58 to 66) is on the opposite side of the charger.

**Why it matters.**
- A PV_POS trace (an 87 V clamp-class net) has to cross the whole control area to reach R139, past I2C, ICHG and CE.
- The damping branch is meant to sit across the input it damps.
- A bring-up engineer probing TP101 measures a point 40 mm from the node he wants.

**Move.** R139 + C136 to the input side beside C103 / R101 (Xb 0 to 16, Yb 50 to 66), and TP101 onto CHG_VIN copper at R101 / C158. That also frees the west corner for U106's neighbours or the CE parts.

### H3 (HIGH): the CE strap network is split between the two ends of the charger

**Evidence.**
- U101 pin 7 (CE) is at (38.8 to 39.1, 76.5).
- JP102 (the disable link) is at (61.9, 72.3) and R142 (upper leg, from VBAT_SYS) at (63.9, 74.8). They are 0.85 mm from each other.
- R159 (lower leg) is at (13.8, 79.4), **24.72 mm** from pin 7.
- R122 (the CE pull-down that keeps charging on with no host) is at (13.8, 76.4), **46.62 mm** from JP102. It is the only part on CHG_CE_N besides JP102.

**Why it matters.**
- The net that decides whether the charger runs with no host makes three high-impedance runs (1 M and 280 k divider; 4.7 k strap) across the charger, near switch copper.
- The fallback link JP102 should be where the CE pin is, so the person who removes it (§16.4) can see what it does.

**Move.** JP102, R122, R142 and R159 together within 5 mm of pin 7, for example Xb 38 to 44, Yb 79 to 83. Then only one VBAT_SYS line leaves the cluster.

### H4 (HIGH): in all four pack/dock charge paths the LM74800 sits 21 to 27 mm from the gate of the FET it drives (the maker's layout says "close" and "short")

**Evidence** (connection-length script):
- DGATE to FET gate: U304→Q307 **21.17 mm**, U324→Q327 **21.17 mm**, U437→Q435 **21.17 mm**, U407→Q405 **26.81 mm**.
- HGATE: 8.13 mm (A1 and A2) and **14.08 mm** (U407→Q408).
- The discharge-diode controllers are also far from their FETs: U303→Q306 11.15 mm, U302→Q305 8.26 mm, U406→Q404 **14.79 mm**, U405→Q403 11.96 mm.
- The OV barrier U105→Q109 (HGATE) is **16.86 mm**.
- Maker's rule (`state/datasheets/lm7480.md` §7, citing the datasheet p.35): "1. A, DGATE and C close to Q405's source, gate and drain. … 4. DGATE to the gate with a short trace."
- The block layout is: FETs in the top row (Yb 69 to 72), controllers in the middle (Yb 48 to 60), test points and links below. The A pin is 8.2 mm from the FET source.

**Why it matters.** DGATE is the reverse-current turn-off path. That is what stops one pack, or the CHG_BUS bulk, back-feeding another. A 21 to 27 mm gate loop adds inductance and delay to the fast pull-down. The rest of each block is tidy and repeated, so a reviewer will accept the copies but ask why the controller is not at its FETs.

**Move.** In each iso module, turn the controller so pins 1 (DGATE) and 2 (A) face Q307's gate and source. Put it in the gap between the top FET row and the next row (Yb 62 to 67), with C308 / C312 moved with it. Do the same for U302 / U303 (and U405 / U406 / U407 in isoP1) next to their FET pairs, and U105 beside Q109. Target: DGATE and HGATE links ≤ 5 mm.

### H5 (HIGH): the placement checks cannot see any of the above (checks of the checkers, stated as a finding because the gate trusts them)

**Evidence.**
- The module checker's decoupling test (`out/V18_D89.75_modules.txt` lines 30 to 49 and 96 to 105) only measures the capacitor–pin pairs on each module's hand-written list. The charger has 6 pairs listed, the Starlink switch 0. U106's C154 / C155, U1201's C1201 to C1203, U105's C149 / C153 and the Pi buck's 10 µF input caps are not on any list.
- Line 32 says those values are "measured (not judged unless a FAIL line says so)".
- My count over all 60 IC-serving capacitors: **35 are over 2 mm, 28 are over 3 mm** from the pin they serve. Some are deliberate filter caps, but the bypass ones listed in H1 and M4 are not.
- No metric anywhere flags a part whose links are much longer than its block's spacing. The `delta rules` row covers only named pins.
- Mega prompt §19.3 asks for "ratsnest crossing count and total ratsnest length logged after every placement step". `grep -i "ratsnest|crossing|airwire"` over both check files finds only the corridor-cut table (check line 427). No ratsnest length or crossing count is logged.

**Why it matters.** "Checker V11: 42 PASS" is being read as "placement is reasonable". The checker has no test that B1 to H4 could fail.

**What settles it.**
- Add a per-part connection-length outlier row.
- Build the decoupling list from the intent `role` text (any capacitor whose role says "bypass" or "decoupl" or names a U-pin), not by hand.
- Log total ratsnest length and crossings.
- Seed B1 (move Q113 back next to Q112) and confirm it FAILs.

### M1 (MEDIUM): charger gate-drive straight-line lengths exceed the 15 mm target (R132 excluded as known)

**Evidence.**
- HIDRV2 to R134 (at Q104's gate): **18.82 mm**.
- LODRV2 to R133 (at Q103's gate): **15.67 mm**.
- HIDRV1 path: U101 pin 27 → R131 6.63 mm, then R131 → Q101 gate 11.28 mm, 17.9 mm in total. The orientation script says turning R131 would make it 15.34 mm.
- HANDOFF_V18 row M4: "not re-measured to the 15 mm target".

**Move.** Turn R131. Then accept the lengths in writing, or move U101 about 3 mm toward the FET row.

### M2 (MEDIUM): the SRP / SRN and ACP / ACN pin capacitors are not at the pins

**Evidence.**
- C130 (SRP to PGND) is 13.09 mm from R105, its filter node, and 15.94 mm from U101.14.
- C131 (SRN) is 15.63 mm from R106 and 18.24 mm from U101.13.
- C116 (ACP) is 9.81 mm from U101.30 and C117 (ACN) 8.26 mm from U101.29.
- The differential cap C129 is correctly at the pins (0.50 mm).
- Intent roles say "fitted in Fig 7-1"; the EVM puts them at the IC.

**Move.** C130 / C131 immediately beside C129, sharing its SRP / SRN pads. C116 / C117 beside C115.

### M3 (MEDIUM): the TS divider bottom leg and both NTC-lead protection sets are far from what they protect

**Evidence.**
- R172 (TS to PGND) is **24.13 mm** from U101.8.
- J101 (A1 NTC header, at the battery headers near Xb 120) is **128.75 mm** from its series / stand-in parts R140 / R141 and clamps D105 / D106, which are at Xb 11 to 16, Yb 69 to 80 (the east corner of B1).
- J102 is **94.64 mm** from R149 / D108 / D109 at Xb 72 to 76.
- The B01 netlist header records the fault this protection exists for: "the TS-side wire touching pack + puts 14.6 V straight on CHG_TS".

**Why it matters.** As placed, the unprotected lead crosses the whole board before its clamp. Any ESD or fault on the lead goes everywhere first. D105 / D106 / D108 / D109 are DNP pending the owner, but their footprints should still be in the right place.

**Move.**
- R141 / R149 and the clamp footprints at J101 / J102. There is room in the A1 / A2 NTC slots between J321 and J301, about Xb 118 to 126, Yb 3 to 18.
- R140 stays where the bench stand-in is useful.
- R172 next to TP106 at pin 8.

### M4 (MEDIUM): the Pi 5 V buck's 10 µF input capacitors are 4.9 to 6.7 mm from VIN

**Evidence.**
- U1001 is a TPS56837 (8 A).
- VIN-pad gaps: C1009 / C1015 4.92 mm, C1016 5.24 mm, C1008 5.41 mm, C1007 6.70 mm.
- Only the 0.1 µF C1010 is close (0.73 mm VIN / 1.01 mm GND).
- `state/datasheets/tps56837.md` §9 (datasheet p.23) item 4: "Input and output capacitors as close to the device as possible". The TI example shows CIN directly across pins 8 and 9.
- The module checker logs the loop "[C1010 U1001 C1008]: 3.3 mm²". With C1008's VIN pad 5.4 mm from the pin, that figure looks too small. **Not verified.**

**Move.** Two of the 10 µF caps against pins 8 / 9 on the same side, the rest behind them.

### M5 (MEDIUM): the Starlink switch's programming resistors are at the far end of its strip

**Evidence.**
- U1201 (BTG7016A-1EPW) is at (102.4, 22.6).
- R1204 (OCT, sets the 8.6 to 20 A trip) is **13.03 mm** from pin 7.
- R1205 (I2t) is **15.06 mm** from pin 5.
- The IS path to R1207 / R1208 is **17.16 mm** from pin 4.
- R1202 (DEN) is 10.93 mm away, R1201 (IN) 8.48 mm.
- The caps C1201 to C1203 are correctly at the pins.

**Why it matters.** The over-current and I2t settings are this load's only short-circuit protection. Their nodes become 13 to 17 mm traces beside the 10 A output.

**Move.** R1204 / R1205 / R1207 / R1208 in the slot directly below U1201 (Yb 13 to 19), within 3 mm of pins 4, 5 and 7. Move TP1203 / TP1204 / D1205 down into the freed space.

### M6 (MEDIUM): the PV TVS pair is stacked with alternating polarity, so PV_POS faces PV_NEG at 0.70 mm, and the PV clearance rule cannot see PV-to-PV pairs

**Evidence.**
- D201 pads: PV_POS at Yb −16.3 to −13.8, PV_NEG at −23.1 to −20.6.
- D204 pads: PV_POS at −6.3 to −3.8, PV_NEG at −13.1 to −10.6.
- So D204's PV_NEG pad faces D201's PV_POS pad: **0.70 mm** gap.
- R201.PV_POS to R203.PV_Q_D is **0.66 mm**.
- Orientation script: D201 as placed 12.32 mm, turned 3.85 mm. The two "parallel" TVS diodes have to cross each other to be connected in parallel.
- D-054: PV-net clearance 1.0 mm.
- `scripts/pv_rule18.py` line 45: `if ha == hb: return None`. Seeded: `need('D201','PV_POS','D204','PV_NEG')` → None.

**Why it matters.**
- The highest-voltage pair on the board (up to the 87.1 V clamp) gets the smallest gap.
- The surge path through D204 has to cross over D201.
- 0.70 mm is above the 0.6 mm IPC-2221B B2 figure quoted in the script's docstring. I did not check that against the standard.

**Move.**
- Turn D201 180° so the two PV_NEG pads face each other on one shared land, with PV_POS at both ends of the column. Re-check D204's PV_POS pad against the next part.
- Give pv_rule18 a row for different PV nets (PV_POS against PV_NEG / PV_Q_D at least).

### M7 (MEDIUM): the force-on network of the Pi buck runs a high-impedance enable 24 mm

**Evidence.**
- R1022 (86.6 k, JP1001 to EN) is at (166.5, −40.6), **23.99 mm** from C1018 at EN pin 1.
- JP1001 is 23.15 mm from the nearest VBAT_SYS pad.

**Move.** Keep JP1001 at the edge for access, but put R1022 at the EN pin. The long run then carries VBAT_SYS (PI_FORCE), a low-impedance net, not the EN node.

### M8 (MEDIUM): isoP1 is not a copy of the other three pack paths

**Evidence.**
- isoP1 median link is 9.73 mm; isoA1 / isoA2 / isoP2 are 4.02 / 4.02 / 2.77 mm.
- In isoP1 only: R429 to R430 (P1_CHG_EN) 12.79 mm, U405 to R421 12.65 mm, C414 (BAT_BANK at the Dd cathodes) 10.90 mm from U405.4, R423 turned (12.74 mm as placed, 6.40 mm turned).

**Move.** Re-derive isoP1 from the isoP2 arrangement (mirrored) so all four paths read the same.

### L1 (LOW): the SW2 snubber R136 is turned the wrong way

As placed 4.33 mm; turned 1.43 mm.

### L2 (LOW): AudioMoth USB ESD D1401 is 4.4 to 5.6 mm from J1401's data pins, and TP1401 / TP1402 are 9.4 / 9.8 mm from their nets

Move D1401 to touch J1401.

### L3 (LOW): the SL_IMON filter capacitor C1204 is at the switch end, 72.55 mm from the ADC pin it filters (U465.6)

The long corridor is known; the capacitor's end is not. With the capacitor at the source, the 270 mm trace reaches the ADC unfiltered. Consider a second capacitor at U465.

### L4 (LOW): stale and missing documentation

- The `out/V18_floorplan.png` caption says "check: scripts/floorplan_pack_v10.py"; the check is V11.
- Several test points sit far from their net: TP107 DRV_SUP 17.39 mm, TP104 CHG_OUT 15.12 mm, TP119 / TP120 14.5 / 14.6 mm, TP105 REGN 10.26 mm. This follows from B1 and H2; it fixes itself when those clusters move.

---

## The 15 worst-placed parts (measured worst link; known items excluded)

| # | Ref | Net | Worst link | To | Block |
|---|---|---|---|---|---|
| 1 | R122 | CHG_CE_N | 46.62 mm | JP102.1 | charger CE |
| 2 | JP102 | CHG_CE_N | 46.62 mm | R122.1 | charger CE |
| 3 | C134 | CHG_ICHG_RC | 45.23 mm | R137.2 | ICHG |
| 4 | R137 | CHG_ICHG_RC | 45.23 mm | C134.1 | ICHG |
| 5 | TP101 | CHG_VIN | 40.36 mm | R104.1 | charger input |
| 6 | R139 | PV_POS | 38.04 mm | R103.1 | charger input |
| 7 | U106 | I2C_A_SCL | 35.84 mm (CHG_SCL 29.55) | U501.5 | charger I2C |
| 8 | Q112 | CHG_ICHG_A2 | 33.13 mm | Q113.3 | ICHG |
| 9 | Q113 | CHG_ICHG_A2 | 33.13 mm | Q112.2 | ICHG |
| 10 | C154 | CHG_REGN (U106 bypass) | 32.65 mm to U106.1 | U106.1 | charger I2C |
| 11 | Q115 | CHG_ICHG_D1 | 31.10 mm | Q110.2 | ICHG |
| 12 | R183 | P1_CHG_EN | 30.28 mm | Q115.1 | ICHG |
| 13 | R179 | CHG_ICHG_A1 | 28.63 mm | Q112.3 | ICHG |
| 14 | R185 | A1_CHG_EN | 27.88 mm | R177.2 | ICHG |
| 15 | Q116 | P2_CHG_EN / CHG_ICHG_D2 | 27.72 / 23.87 mm | R184.1 / TP120.1 | ICHG |

Next after these: U407 / Q405 26.81 mm (DGATE), R159 24.72, R172 24.13, R1022 23.99, U304 / U324 / U437 21.17 (DGATE), C155 20.15 mm to U106.8.

Excluded from this list as known or inherent to the topology: J1001 CHG_VABS 149 mm (lane known), D1202 / R416 / R446 / R1701 / TP1003 (PI_3V3 lane known), U502's four Kelvin pairs (14 to 39 mm to four distributed shunts, central placement acceptable), R112 / TP108 / TP109 / R132.

## Per-block score ("would a pro accept this placement", 1 to 10)

| Block | Score | One line |
|---|---|---|
| Block floorplan (inter-block flow) | 7 | Connector edges, PV → charger → barrier → bus → packs → loads in one direction; the Pi feed corridor is the only long power detour (known) |
| PV input (pv, pvret, J201) | 6 | Clear column. The TVS pair alternates polarity at 0.70 mm (M6) |
| Charger power stage | 7 | EVM-like: FET pairs, HF caps across the pairs, polymer rows. Gate-drive lengths over target (M1), snubber turned (L1) |
| Charger control (ICHG, CE, I2C, input RC) | **2** | The random part of the board: B1, H1, H2, H3, M2, M3 |
| TS comparators (ts2) | 7 | Compact strip, links ≤ 7.4 mm, caps at pins |
| OV barrier | 5 | U105 16.9 mm from its HGATE FET, R164 9.3 mm (H4) |
| Pack / dock charge paths (×4) | 5 | Tidy repeated copies, but controllers 21 to 27 mm from their gates (H4); isoP1 differs from the others (M8) |
| Bank bar + ADC | 7 | Monitors central, bypass at pins; ADC location drives a known corridor |
| Starlink switch + J1201 | 6 | Caps at pins; programming resistors 13 to 17 mm away (M5) |
| Pi 5 V buck + harness | 6 | Compact. Bulk input caps 5 to 6.7 mm (M4); force-on EN run 24 mm (M7) |
| AudioMoth port | 7 | Small issues only (L2) |
| Panel button / LED | 7 | Local apart from PI_3V3 (known) |
| NTC inputs | 4 | Dock NTCs local and good; A1 / A2 lead protection 95 to 129 mm from the headers (M3) |

## What I verified and found correct

- The layout hash matches the check files and HANDOFF round 36. The part dump is identical when re-run.
- The power-stage capacitors listed in the module checker are where it says they are: C120 / C121 at REGN / DRV_SUP 0.50 mm, C129 at SRP / SRN 0.50 mm, C113 / C114 / C115 at VAC / ACP / ACN 0.52 to 1.14 mm.
- The iso-block VCAP caps are 0.51 to 1.08 mm from their pins. U501 / U502 / U465 bypass caps are 0.40 to 0.41 mm. U1201's C1201 / C1202 are at VS.
- R181 is 0.68 mm from U101 pin 9. C129 straddles pins 13 / 14.
- The dock NTC inputs (ntcP1 / ntcP2) are local: worst links 4.64 mm apart from the PI_3V3 pull-up.
- The Starlink output cluster (J1201, D1204, JP1201, C1209, TP1201 / TP1205) is tight: worst link 4.13 mm.
- The four pack/dock path modules are the same arrangement apart from isoP1, with identical link distances in A1 / A2 / P2.

## What I could not verify

- Routed lengths. Every figure here is a straight-line pad gap.
- Whether SW2 coupling into the 1 MΩ gate nodes (B1) is large enough to switch a leg. That needs a field solve or a bench scope on the EVM-equivalent.
- The TCA9517 and BTG7016A datasheet layout sections. I relied on the project's 2 mm rule and the intent roles.
- The Infineon recommendation for where the IS filter capacitor goes (L3).
- IPC-2221B Table 6-1 values. I quoted them only as the script's docstring states them.
- The 3.3 mm² Pi input-loop figure (M4).
- The enclosure side. Outline V9 acceptance is outside this review.

## Checks of the checkers

- **pv_rule18 seeded.** `need('D201','PV_POS','D204','PV_NEG')` and `need('F201','PV_POS','X','PV_CONN_P')` both return None. Any two different PV nets are exempt (line 45), so a PV_POS / PV_NEG gap of 0.1 mm would PASS `pv spacing`. A scan of all PV-net pairs under 1.0 mm found 16 pairs. Most are mV-differential sense pairs (ACP / ACN, VIN / PV_POS across R103 / R104). D201 / D204 (0.70 mm) and R201 / R203 (0.66 mm) carry the full PV voltage.
- **Module decoupling test.** It cannot fail on a capacitor that is not on its hand-written list (C154 / C155 / C1007 to C1016 / C149 / C153 are absent), and its values are "measured, not judged". It did not catch H1 or M4. **Not seeded:** I did not edit any module to prove this. It follows from the list in the output file.
- **Placement metrics of §19.3.** Ratsnest length and crossing count are not in either check file. No per-part outlier metric exists. B1 has no check that could fail.
- **Re-run.** `dump_parts.py` on the committed layout reproduced the supplied dump exactly. I did not re-run the full checker or the seed file.

## Scores (placement scope of this review)

| Area | Score | One line |
|---|---|---|
| Electrical correctness | 6/10 | Block topology sound; local placement puts hi-Z gate and ICHG nodes beside SW2 and LM74800 gates 21 to 27 mm long |
| Protection and safety | 6/10 | PV_POS / PV_NEG 0.70 mm with an unchecked rule; NTC-lead protection 95 to 129 mm from the leads |
| Thermal | 7/10 | Hot stages spread and on the heat side per the floorplan; not re-checked here |
| Manufacturability | 6/10 | One-sided, fiducials and panel defined; the charger control area will be hard to route as placed |
| Testability and bring-up | 5/10 | Test points exist, but TP101 / TP104 / TP107 / TP119 / TP120 are 10 to 40 mm from their nets; CE link JP102 not at the pin |
| Documentation and traceability | 7/10 | Hashes, handoff and per-row evidence good; caption stale; "42 PASS" overstates what is checked |
| Schedule realism | 4/10 | Gate 2 target Dec 5 is today; B1 to H4 need a re-placement round of the charger control area and four module edits before a reviewer sees it |

## Verdict

**No.** The block floorplan would pass that engineer's review. The charger control area (B1, H1 to H3) and the LM74800-to-FET distances (H4) would not. He would call the U101 surroundings random, which is exactly the rejection of §0.0. The fix is local: about 20 charger parts, plus a controller turn in five modules.
