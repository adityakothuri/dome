NOT READY for schematic capture (netlist V6g, 390 parts / 364 fitted, 177 nets). Findings: 1 critical, 2 high, 8 medium, 4 low.

# Critic: schematic-capture readiness of the frozen netlist, 3 Dec 2026

Scope of this pass: `state/intent/*.yaml`, `state/intent_netlist.yaml` (generated, matches blocks), the two checkers and the seeded-fault script, PLAN.md, ARCHITECTURE_V6.md, DECISIONS.md, footprints.md and `kicad/dome-a-core/libs/`, and the datasheet notes and calcs a question needed. Datasheet PDFs were opened for the pin and limit facts marked "verified at source". Nothing was edited outside this file.

## Findings (most severe first)

### C1. The dock "charge diode OFF" does not stop dock charging. Docks charge with the Pi off, and the software temperature limit cannot stop it.
- Statement: U407 and U437 (LM74700) with EN low turn the gate off, but the FET body diode of Q405 and Q435 (source CHG_BUS, drain P1_PK / P2_PK) still conducts forward from the charger rail into the dock.
- Evidence:
  - LM74700-Q1 datasheet p.15, section 9.4.1, verified at source (`refs/datasheets/lm74700-q1.pdf`): "In shutdown mode, forward current flow through the external MOSFET is not interrupted but is conducted through the MOSFET's body diode." The note `state/datasheets/lm74700-q1.md` line 145 says the same, and so does `calcs/pack_isolation.md` line 22.
  - The netlist wires Q405.S and U407.6 to CHG_BUS, and Q405.D and U407.4 to P1_PK (`B04_ports.yaml` lines 114 and 150). Q435 / U437 are wired the same way.
  - `B04_ports.yaml` line 36 (R429) and the B04 status line 7 claim "the charge diode U407 is OFF ... so an empty dock carries no charger voltage (PRT-004)". The circuit does not do that.
- What happens in practice:
  - Whenever CHG_BUS sits more than about 0.6 V above a dock, the dock charges through the body diode. With the Pi halted, that happens every sunny day that a dock is about 0.15 V per cell below the A packs, which is common because docks are only charged deliberately while the Pi is awake.
  - (a) A dock below 0 C is charged with no temperature gate. PLAN exception 4 ("their temperature limit is in software") rests on a premise that is false. Charging LiFePO4 below 0 C plates lithium, which is a field fire risk unless the wing pack's own BMS blocks cold charge (not on file).
  - (b) An empty dock header J401 / J431 is live at CHG_BUS minus one diode drop (PRT-004 not met).
  - (c) The body diode carries the charger's whole output. At the 2.2 A no-host ceiling that is about 1.6 W in one SO-8FL. The author's own `calcs/pack_isolation_a2.md` section 2.1 (line 381) puts the 155 C limit at 2.3 to 2.8 A on 60 K/W. With the Pi awake and the ICHG pin disabled for the 8 A ceiling (PLAN exception 11), a dock the firmware has "disabled" for safety can carry several amps on its body diode, beyond 175 C.
- Why the checks pass: the R2 rule only proves the EN pin voltage is low. The DC solve treats FETs as open ("KNOWN LIMITS": "diodes, FETs and IC outputs are open"). No rule or seeded fault models a body diode in shutdown. This was not raised in the V6, V6b or plan-freeze critic reports.
- Owner decision D-029 item 2 ("charge diode's EN under Pi control, default off") assumed blocking. This decision creates the risk.
- What would settle it: an owner ruling before B04 is captured. Either:
  - (a) restore a blocking element in each dock charge path (back-to-back FETs, the class that was cut), or
  - (b) accept that docks charge whenever the charger runs, and add hardware cold/hot gating per wing (as U102 does for A2), with a body-diode thermal calc at the ceiling the firmware may set.
  
  Then re-freeze B04 and add a rule or seed that models body-diode conduction in shutdown.

### H1. Gate 1 is not signed. Capture is Phase 3 and needs it.
- Evidence: `state/DECISIONS.md` line 245 "HUMAN GATE 1 Status: NOT REACHED". Ground truth `DOME_A_PCB_MEGA_PROMPT.md` lines 328 and 379: the intent netlist is "approved at Gate 1" and work waits for Adi in DECISIONS.md.
- The scope rests on relayed decisions: D-029 is "to be confirmed by Adi in this session" (line 301), D-030 is relayed, and D-031 (2 oz stack-up) is "agent's pick, needs Adi". PLAN.md has 16 exceptions to sign, and C1 voids the basis of exception 4.
- What would settle it: Adi's signature in DECISIONS.md with C1 included in the package.

### H2. The project library is not ready for the V6 parts. The footprint audit predates V6.
- Evidence:
  - `state/footprints.md` changelog is 30 Nov. Its refs are the V5 board (U1201 = LM74910, J1001 = 43045-1401 14-circuit, U1202 LM5123).
  - Running `grep -c` for V6 MPNs in footprints.md gives 0 rows for BTG7016A, 43045-2001, B2PS-VH, SS54, 10TPB150ML and BAT54HT1G.
  - `libs/copper-lcsc.kicad_sym` and both `.pretty` folders contain no BTG7016A symbol or PG-TSDSO-14 footprint.
- Why it matters:
  - U1201 is an 8 A exposed-pad switch. A wrong pad or exposed-pad pattern is a respin.
  - J1001 grew from 14 to 20 circuits and its footprint was never checked against the Molex drawing.
  - BTG7016A stock is 70 at JLC (PLAN "Buy now"), under the 500-unit rule (`OPEN_PARTS.md` line 7). No stock figure is on file for C22394341.
- What would settle it: draw the BTG7016A symbol and footprint and audit them against the Infineon package page. Audit the KiCad Micro-Fit 43045-2000 2x10, JST VH B2PS-VH, SMA (SS54), 7343 (10TPB150ML) and SOD-323 (BAT54HT1G) footprints the same way as section 2 of footprints.md. Re-key footprints.md to V6 refs. Pre-buy the BTG7016A.

### M1. The 38 rule FAILs include stale expectations, so the FAIL list no longer works as a signal.
- Evidence (`scripts/intent_rules.py`, run today, rc=1, 38 FAIL):
  - R15 "VBAT_SYS has no fitted path from R102.2". The charger was moved to CHG_BUS on purpose in D-028 / V4; the rule expects V3 topology.
  - R4 "calc states 3.03 A". `calcs/charger_bq25756.md` (30 Nov) section 2 still has R114 = 16.5 k; the netlist has 22.6 k. I recomputed 50 / 22.6 = 2.212 A, which matches the netlist.
  - R4 "Q106 on: R115 is not fitted" is a deliberate DNP.
- Why it matters: PLAN item 16 asks the owner to accept "38 findings stay open". A new real failure during capture will be lost among them.
- What would settle it: correct those rules.yaml rows and the calc so the remaining FAILs are only real exceptions.

### M2. The Gate-1 maps are stale.
- Evidence:
  - `calcs/i2c_map.md` is the V5 bus: RP2350 master, RV-3028 0x52, CAT24C32, ADS1115 AIN2 = A2 tap.
  - `calcs/gpio_map.md` is the RP2350B map.
  - The Pi GPIO assignment exists only in the ARCHITECTURE_V6 J1001 table.
- I checked the V6 addresses by hand: 0x40 (U501, A1 = A0 = GND), 0x41 (U103, A0 = VS), 0x44 SHT40, 0x48 ADS1115 (ADDR = GND), 0x6B BQ25756. There are no collisions. The J1001 GPIO-to-header pins match `datasheets/rpi5.md` lines 57 to 87.
- What would settle it: regenerate both maps for V6 before capture. Capture reads from them.

### M3. Several values rest on assumptions, not on a calc input.
- Evidence (intent_rules output):
  - TS cold / hot cut-offs and the A2 comparator taps use "NTC B3380 ASSUMED".
  - "KICHG at 22.6 k is NOT VERIFIED": TI tests KICHG at 3.33 to 10 k only (`bq25756.md` 5.2, p.8).
  - R1701 / R1702 are "TBD" (no PV0 button datasheet).
  - F201 is "STILL OPEN FOR DECISION" (R8).
- Why it matters: if the pack NTC is not a 10 k part, the 0 C and 45 C charge limits of both A packs move. 10 k at another beta moves them by a few degrees; a different R25 makes them meaningless.
- What would settle it: the A pack's NTC part or two resistance measurements, the PV0 datasheet, and an F201 choice. R1701 / R1702 can be captured as footprints with a TBD value.

### M4. 167 resistors and capacitors have a value only, with no MPN or LCSC number.
- Evidence: a script over `intent_netlist.yaml` found 236 parts without LCSC: R 111, C 56, TP 53, J 2, JP 2 (12 of them DNP).
- Most will take a JLC basic part at capture. Some cannot be picked "by spec" without checking:
  - the 0.1 % resistors R107 to R111, R146 to R148, R1002, R1003 and R1020
  - R107 and R201, which have a working-voltage requirement
  - the 22 uF / 10 uF parts, whose DC-bias derating is a seeded blind spot (B01 MISSED)
- No stock figure is on file for any of them.
- What would settle it: a parts pass that names MPN, LCSC and stock for every fitted passive, done first for the 0.1 % and high-voltage rows.

### M5. 35 parts (27 fitted) are EXTRA under D-029 item 6 ("nothing he did not ask for").
See the scope table: U601 load disconnect (always on), U103 charge monitor (the BQ25756 has its own IBAT ADC, `bq25756.md` line 201), PCA9306 isolator, 5 open-drain pull-ups on nets with no reader, SHT40, and the fallback pads and links. U601 and the isolator are "kept until he rules" or were relayed as kept (D-029 item 5). This is an owner decision, not a defect.

### M6. The PV TVS clamp exceeds the BQ25756 absolute maximum at full pulse.
- Evidence: `bq25756.pdf` p.6, verified at source: VAC, ACP, ACN, SW1, SW2 -0.3 V to 85 V. `calcs/pv_input.md` line 27: 5.0SMDJ54CA clamps at 87.1 V at 57.5 A and holds 85 V up to 52 A (25 C) or 41 A (85 C).
- This is known and awaits owner acceptance (pv_input.md line 35). It is not a capture blocker. The external surge arrester is not chosen (pv_input.md line 82).

### M7. Pi 5 V set-point is outside PWR-007 worst case.
- R4: 5.163 V nominal, 5.077 to 5.250 V worst case, against 4.998 to 5.202 V. This is a requirement-versus-calc conflict for the owner. It is a value change only.

### M8. No-host charging is unproven: the charger regulates a rail with no battery on it.
- Evidence: CHG_BUS has only polymers, a 22 k bleed (R143) and Dc diodes. `bq25756.md` line 162: ITERM POR 2000 mA, and "actual is the lower of ITERM and the ICHG pin value", against a 2.2 A pin ceiling. `pack_isolation_a2.md` line 468: "the restart cycle stays. Confirmed."
- Why it matters: with no firmware, the charger may terminate almost at CV entry and cycle. This is the "safe with no software" claim on the owner page.
- What would settle it: the BQ25756EVM bench test already on the list, before the order, not after.

### L1. A1 and A2 NTCs must both be present for any charging.
- A1 open puts TS at about 96 % of REGN (cold fault). A2 open makes U102 pull TS low.
- R140 / R151 bench stand-ins are DNP. The day-one bring-up note should say: fit 10 k on J101 / J102.

### L2. J401 / J431 fail R18 (11.1 A typed against 10.0 A derated) and are not named in PLAN exception 7.
- Exception 7 names only the A plugs.

### L3. D105 / D108 (BZT52C5V1, DNP) have no LCSC and cite `bzt52c12.md`, the 12 V part's note.

### L4. Pi buck turn-on worst case is 12.94 V (R4).
- After a hardware cut, the Pi restarts only once the bank rises to about 13 V, which happens under charge. Owner should know.

## 1. Scope: every sub-circuit (counts from a script that assigns all 390 refs exactly once)

| Block | Sub-circuit | Parts | Fitted | Class |
|---|---|---|---|---|
| B01 | Charger power stage + set-point resistors | 67 | 67 | REQUIRED |
| B01 | No-host CE strap + disable link (JP102, R122, R142, R159) | 4 | 4 | SUPPORT |
| B01 | Absorb / hold FB switch (Q105, R112, R113) | 3 | 3 | SUPPORT |
| B01 | 8 A ICHG switch (Q106, R115 DNP; R116 fitted) | 3 | 1 | EXTRA |
| B01 | A1 NTC on TS (J101, R119, R120, R141; 3 DNP) | 7 | 4 | SUPPORT |
| B01 | A2 NTC window comparator U102 + string | 22 | 19 | SUPPORT |
| B01 | Charge monitor INA228 U103 | 6 | 6 | EXTRA |
| B01 | STAT1 / STAT2 / INT / PG pull-ups (nets end at the pull-up) | 4 | 4 | EXTRA |
| B01 | Output link JP101, D107 clamp, R143 bleed | 3 | 3 | SUPPORT |
| B01 | Fallback links JP103 / JP104 (DNP), load pads TP111, ext-charger pads TP112 | 4 | 2 | EXTRA |
| B01 | Snubber / damping / Schottky footprints (DNP) | 8 | 0 | SUPPORT |
| B01 | Test pads | 12 | 12 | SUPPORT |
| B02 | PV header, fuse, TVS, reverse FET + gate parts | 8 | 8 | REQUIRED |
| B02 | Test pads + TP203 | 3 | 3 | SUPPORT |
| B03 | A-pack header, fuse, crowbar TVS (x2) | 6 | 6 | REQUIRED |
| B03 | A-pack isolation cells Dd-a + Dc and caps (x2) | 22 | 22 | REQUIRED |
| B03 | Second discharge diode Dd-b (x2) | 8 | 8 | SUPPORT (owner-kept, D-029 item 5) |
| B03 | Bank TVS D301 + BAT_BANK bulk | 5 | 5 | SUPPORT |
| B03 | Bank monitor U501 + shunt R501 | 6 | 6 | SUPPORT (Pi needs bank V for dish-start and shutdown rules) |
| B03 | Load disconnect U601 / Q601 / Q602, always on | 7 | 7 | EXTRA |
| B03 | Fallback links JP302 / JP322 (DNP) | 2 | 0 | EXTRA |
| B03 | Test pads | 12 | 12 | SUPPORT |
| B04 | Dock header, fuse, crowbar TVS (x2) | 6 | 6 | REQUIRED |
| B04 | Dock isolation cells Dd-a + Dc, Dc EN pull-down + series R (x2) | 24 | 24 | REQUIRED (see C1) |
| B04 | Second discharge diode Dd-b (x2) | 8 | 8 | SUPPORT (owner-kept) |
| B04 | Wing NTC inputs + ADS1115 (also reads Starlink IS) | 18 | 18 | SUPPORT |
| B04 | Fallback links JP401 / JP431 (DNP) | 2 | 0 | EXTRA |
| B04 | Test pads | 10 | 10 | SUPPORT |
| B10 | TPS56837 buck, L, caps, FB, EN UV divider + filter | 25 | 25 | REQUIRED |
| B10 | 5 V ideal diode U1002 / Q1001 (back-feed block) | 6 | 6 | SUPPORT |
| B10 | JP1002 link, TP1001 load pads, JP1001 + R1022 force-on | 4 | 4 | SUPPORT |
| B10 | J1001 harness + bus-A pull-ups | 3 | 3 | REQUIRED |
| B10 | PCA9306 isolator (every bus device is on PI_3V3) | 4 | 4 | EXTRA (relayed kept) |
| B10 | Test pads | 5 | 5 | SUPPORT |
| B12 | BTG7016A + Fig 54 parts, pull-downs, TVS, cap, VH header, link | 20 | 20 | REQUIRED |
| B12 | Damping footprint C1211 / R1229 (DNP) | 2 | 0 | SUPPORT |
| B12 | Test pads + load pads | 5 | 5 | SUPPORT |
| B14 | TPS2553, ILIM, caps, ESD, J1401, J1402, pull-down, bleed | 11 | 11 | REQUIRED |
| B14 | FAULT pull-up R1403 (net ends at the pull-up) | 1 | 1 | EXTRA |
| B14 | Test pads | 3 | 3 | SUPPORT |
| B15 | SHT40 inside sensor | 2 | 2 | EXTRA |
| B17 | Button + LED ring: J1701, Q1701, R1701 to R1703, ESD (2 DNP) | 9 | 7 | REQUIRED |
| | **Totals** | **390** | **364** | REQUIRED 201, SUPPORT 154, EXTRA 35 |

What cutting each EXTRA saves (area from part classes, not from the floorplan, so these are estimates), and what is lost:
- **U601 + Q601 + Q602 + C601 to C603 + R603 (7, plus TP601):** two PowerPAK SO-8L and a SOT-23-8, about 80 mm2 of courtyard plus power copper. Lost: inrush limiting into about 35 uF on VLOAD. VLOAD becomes VBAT_SYS.
- **U103 + 5 parts:** about 25 mm2. Lost: a charge-current reading independent of the charger's own IBAT ADC, and the CHG_BUS voltage while the charger is off (CHG_BUS is about 0 then anyway).
- **PCA9306 + 3 parts:** about 15 mm2. Lost: nothing electrical found. With PI_3V3 off, every pull-up and powered device on bus A is off, and the BQ25756 I2C pins are open drain.
- **R123 to R126, R1403 (5):** about 10 mm2. Lost: nothing. No reader and no test pad. Leave the open-drain pins floating, or give them test pads.
- **SHT40 + cap (2):** about 6 mm2, plus its keep-out. Lost: inside humidity reading. The owner moved environment sensing off-board.
- **Q106 / R115 footprints + R116 (3):** about 8 mm2. Lost: a hardware 8 A ceiling option. Today 8 A needs EN_ICHG_PIN = 0 in software (PLAN exception 11).
- **JP103 / JP104 / JP302 / JP322 / JP401 / JP431 (DNP 2512 footprints), TP112 / TP203 landing pads:** about 6 x 20 mm2 + pads. Lost: fallback levels A and B, which D-029 item 5 asked to keep.

## 2. Schematic readiness per part: gaps only

| Ref(s) | Missing | Fix |
|---|---|---|
| U1201 BTG7016A-1EPW | symbol, footprint (none in project, none audited); stock 70 < 500 | draw and audit PG-TSDSO-14 + EP against the Infineon package page; pre-buy |
| J1001 Molex 43045-2001 | LCSC (TBD); 20-circuit footprint never audited (audit covers 43045-1400) | audit KiCad 43045-2000 2x10 against Molex SD-43045; decide hand-fit or consign |
| J201 Molex 39-30-1060 | LCSC (TBD) | hand-fit, or name the LCSC part |
| J1201 JST B2PS-VH | footprint audit; no stock figure on file | audit KiCad JST_VH B2PS-VH against VH p.3 |
| D1201 SS54 | footprint audit | audit SMA land |
| C1403 10TPB150ML | footprint audit | audit 7343 land against the sheet |
| D1202 (D106, D109 DNP) BAT54HT1G | footprint audit | audit SOD-323 |
| F201 0451010.MRL | part "STILL OPEN"; no stock figure on file | owner / agent decision, then stock check |
| F301 / F321 / F401 / F431 holder Keystone 3557-2 | not at JLC (hand fit) | consign or hand-fit plan; footprint is drawn and audited |
| R1701, R1702 | value TBD | PV0 datasheet (LED Vf / If); capture as TBD footprints |
| R119, R120, R144 to R148, R154 | rest on NTC B3380 ASSUMED | pack NTC part or two measurements |
| R114 | KICHG at 22.6 k not verified | EVM bench or accept with the wider band |
| D105, D108 BZT52C5V1 (DNP) | LCSC; ds cites the 12 V part's note | correct note; LCSC |
| 111 R, 56 C (value only) | MPN, LCSC, stock | parts pass at capture; 0.1 % and voltage-rated rows first |
| JP1001 (2.54 header), JP102 (0R) | MPN / LCSC | basic part at capture |
| C108 to C111, C1209, + 31 more (R26) | soft termination OPEN (owner exception 9) | none before capture |
| C132, C133, R135, R136, C1211, R1229 (DNP) | placeholder values | fine as DNP footprints |
| TP x53 | no MPN needed | none |

Every fitted IC has a `ds:` note with page references. I checked these pin tables at the PDF page: LM74700-Q1 p.3, TPS2553 DBV p.4 (EN active high on the TPS2553), BTG7016A pins 1 to 6 on p.7, TPS56837 MODE table on p.13 (10 k = 500 kHz, ILIM-1), and BQ25756 absolute maximum on p.6. All match the netlist.

## 3. Electrical sanity on the netlist

- **Unconnected / single-pin nets:** 0 unconnected pins and 0 single-pin nets (script over `intent_netlist.yaml`; 25 deliberate `nc` entries, each with a datasheet reason). Six nets have one fitted part because their partner is DNP: CHG_ICHG_HI, CHG_ICHG_SW, CHG_SNB1, CHG_SNB2, CHG_VIN_DAMP, SL_DAMP. All are intentional.
- **Decoupling:** every IC supply pin has a capacitor in its block. I checked U101 REGN / DRV_SUP / VAC, U102, U103, U501, U465, U1501, U1401, U1201, U601, U1001, and every LM74700 VCAP / anode / cathode. PCA9306 has no supply pin. Distance is a placement item that R9 cannot check.
- **Pi-off defaults:**
  - CE low: charging on. Q105 off: 13.5 V hold.
  - Starlink IN and DEN pulled down: off. AudioMoth EN pulled down: off. LED pulled down: off.
  - Isolator off. A-pack Dc on with the charger rail. Dd on with VLOAD. Pi buck on above 11.85 V.
  - **Dock Dc "off" is not off (C1).**
- **Pack-to-pack isolation:**
  - R23 walks 12 ordered pack pairs over 86 nets and finds no path. Its table self-test turns 74 of 74 single edits into a new FAIL.
  - My seed A reversed Q405: R23 reported 4 new FAILs (P1 to A1, A2 and P2).
  - I checked by hand that every body diode points away from the packs: Dd source on PKn, drain on BAT_BANK; Dc source on CHG_BUS, drain on PKn. No path leads from BAT_BANK or any PKn back to CHG_BUS (JP104 is DNP).
  - The guarantee holds for healthy parts in the default build. It is not single-fault tolerant (seed V33, "not injectable"; D-028 item 3a).
- **Fuses and connectors:**
  - Fuses: 10 A, 58 V DC, 1000 A interrupting (`B04_ports.yaml` line 18, from `fuses_lowprofile.md`) against a 26 V clamp. Pass on voltage; interrupting rating against pack short current is not on file.
  - R18 FAILs: J1001 175 % (exception 12), J401 / J431 111 % (L2). J1201 at 104 % is in D-027.
  - Not checked by any rule: J201, J301, J321.
- **Power-up blockers found:**
  - None in the topology. The first pack bootstraps through the Dd body diodes, then U601 (EN tied to VS), then VLOAD, then Dd EN.
  - Charging additionally needs both A NTCs (L1) and PV above ACUV, 13.6 V.
  - No-host charge behaviour is unproven (M8).

**Checker numbers (run today):**
- `intent_check.py`: 9 blocks, 390 components, 177 nets, 953 pins, 25 nc. RESULT: PASS. Notes: no LCSC on D105, D108, J201, J1001.
- `intent_rules.py`: structural errors 0. Rule failures 38: R4 5, R6 18, R8 5, R15 1, R18 3, R26 6. Classes: data 5, design 33. Accepted open 0. RESULT: FAIL.
- `intent_seed_faults.py`: "204 of 204 seeded faults caught"; 13 known blind spots, of which B01 (DC bias), B02 (silent FET substitution) and B04 (MODE resistor) are MISSED; self-tests failed 0. Baseline 38 on the block files, 37 on the synthetic KiCad netlist.

## Verdict and the shortest must-fix list before capture

**NOT READY.** Blocks B01, B02, B10, B14, B15 and B17 could be drawn tomorrow once items 2 and 3 are done. B03 needs only item 4. B04 waits for item 1. B12 waits for item 3.

1. Owner ruling on C1 (dock charge path blocking or hardware temperature gating), then re-freeze B04 and add a check that models a body diode in shutdown.
2. Gate 1 signed in DECISIONS.md, with D-029, D-030 and D-031 confirmed in Adi's own words and exception 4 rewritten.
3. BTG7016A symbol and footprint drawn and audited. J1001 (2x10), J1201 (VH), SS54, 10TPB150ML and BAT54HT1G footprints audited. footprints.md re-keyed to V6 refs.
4. Stale rule expectations (R15, R4 ICHG, R4 Q106) and charger_bq25756.md, i2c_map.md and gpio_map.md brought to V6, so the FAIL list means something during capture.
5. MPN and LCSC chosen for the 0.1 % and voltage-rated resistors and for F201. J1001 sourcing decided.

## What I verified and found correct
- The stored netlist equals the blocks (intent_check PASS). There are no unconnected pins or single-pin nets.
- Pin maps of LM74700 (p.3), TPS2553 DBV (p.4), BTG7016A pins 1 to 6 (p.7) and TPS56837 MODE (p.13) against the PDFs. BQ25756 absolute maximum 85 V (p.6).
- I2C addresses 0x40, 0x41, 0x44, 0x48 and 0x6B: no collision. J1001 GPIO-to-header pins match rpi5.md.
- No-host ICHG ceiling 50 / 22.6 = 2.212 A, which matches the rule output and not the calc text.
- Body-diode orientation of all 12 isolation FETs. No pack-to-pack path in the default build.
- Every Pi-driven enable has a pull-down to its off state.

## What I could not verify
- Whether the LF-H / A packs' BMS block charge below 0 C (this decides how bad C1 is).
- BQ25756 EN_TERM POR state and no-battery-rail behaviour (M8). The BQ25756 I2C pins' behaviour when unpowered, with the Pi bus pulled up.
- LCSC stock today for any part. All figures are from notes dated 28 Nov to 2 Dec. None is on file for BTG7016A C22394341, JST VH C158007, F201 C44479 or BAS21 C8661.
- Footprint geometry of any part (not opened). Thermal figures (BTG 149 C, inductor 134 C) were not recomputed.
- Fuse interrupting rating against pack short-circuit current. PV0 button data. J2 pad levels.
- KiCad standard-library availability of a BTG7016A footprint.

## Checks of the checkers
- I re-ran all three scripts. My numbers equal the PLAN / commit message (38 FAIL, 204 of 204).
- I seeded three faults of my own in a copy of `state/intent` (run with `--dir`):
  - (A) Q405 drain and source swapped: caught by R12 x2 and R23 x4.
  - (B) C1501 removed from VDD: caught by R9.
  - (C) F401 changed to 20 A: caught by R19.
- Not catchable by design: C1. The DC model treats FETs as open, and R2 checks only the EN voltage. No seed covers "disabled ideal diode still conducts". A checker that passes R2 here proves nothing about the dock being off.
- Stale rules (M1) fail permanently, so the gate cannot tell a new failure from an old one.

## Scores
- Electrical correctness: 5/10. Topology and pins are clean; the dock disable is wrong in principle.
- Protection and safety: 4/10. Cold-charge path on the docks, PV clamp above absolute maximum, no limiter between fuses and loads (owner exceptions).
- Thermal: 5/10. Body-diode charging is unbudgeted; the other hot spots are accepted exceptions, not fixed.
- Manufacturability: 5/10. 167 passives without MPN, an unaudited 8 A switch footprint, a sole-source switch with 70 in stock, hand-fit holders.
- Testability and bring-up: 7/10. Test pads on every rail and enable, plus load pads. The NTC stand-ins are DNP.
- Documentation and traceability: 4/10. Footprint audit, I2C, GPIO and charger calcs predate V6, and stale rules sit inside the FAIL count.
- Schedule realism: 3/10. Gate 1 is unsigned on Dec 3. Capture, place, route and fab files by Dec 5 leaves no room for item 1 or 3.
