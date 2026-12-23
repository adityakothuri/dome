READY WITH LISTED FIXES at plan level. NOT FIT to start schematic capture until Gate 1 is signed (owner item). Findings: 0 critical, 2 high, 7 medium, 6 low.

# Critic: final plan-level readiness, netlist V7 + floorplan V16_D84 (review date 3 Dec 2026, file dated 4 Dec as briefed)

Scope: `state/intent/*.yaml`, `state/intent_netlist.yaml`, the three intent checkers, PLAN.md, ARCHITECTURE_V7.md, DECISIONS D-031 to D-038, calcs named in the brief, `lm7480.md`, LIBRARY_V7.md, footprints.md, `kicad/dome-a-core/libs/`, `layout_V16_D84.json` (newest; no V17 existed at 19:23), checker V9 and its seeds, `overnight/STATE.md` round 28 rule changes. Datasheet pages opened as PDF images: LM7480-Q1 SNOSD95C p.3, p.4, p.44, p.45; BTG7016A-1EPW Rev 1.11 p.7, p.8, p.80. Nothing outside this file was edited.

## Findings (most severe first)

### H1. Gate 1 is still not signed; eight of the V7 choices are the agent's, not the owner's. (Carried from 2026-12-03 H1.)
- Evidence: `state/DECISIONS.md` line 245 "HUMAN GATE 1 Status: NOT REACHED". D-031 to D-038 all read "agent's pick, not answered by Adi". D-033 reverses the relayed D-029 item 5 (isolator kept). PWR-007 is a requirement conflict (D-038) that only the owner can resolve. Ground truth: capture is Phase 3, after Gate 1.
- Why it matters: capture started now builds on unapproved scope and an unresolved requirement.
- Settles it: owner signature in DECISIONS.md, with the PWR-007 text of D-038 approved or replaced, and exception 11 rewritten per H2 first.

### H2. The "8 A by register" charging mode overloads a single pack by the author's own calc. PLAN and ARCHITECTURE tell the firmware 8 A is the limit.
- Evidence:
  - `state/calcs/two_pack_a.md` section 3.2 table: at the 8 A state (8.39 A top), worst pack share is 175 % (A1 + A2), 158 % (A pair + one wing), 144 % (all four) of the pack's maximum charge current (3.45 A per LF-H pack, line 371). Every row is marked **OVER**.
  - `state/PLAN.md` line 24: "write the charger settings each wake (8 A only by register, never more)". Exception 11 (line 38): "Rule: never set ICHG above 8 A". `ARCHITECTURE_V7.md` line 43: "never above 8 A".
  - `two_pack_a.md` line 242: no per-pack current sense exists. V7 also removed U103 (D-033), so the Pi cannot measure any pack's share.
  - The dock path makes it worse: `thermal.md` lines 42 and 43 and `pack_isolation_v7.md` section 3 analyse "charger at the Pi ceiling into one dock, 8.03 A". That is the FET's case; the dock pack would be at about 2.3 times its 3.45 A maximum.
- Why it matters: the charge diodes share current by pack voltage, so the emptiest pack takes most of it. A firmware that follows the written rule overcharges a pack's current in the field. The only guard is the pack's own BMS, and its charge-overcurrent behaviour is not on file.
- Settles it (documentation, no board change): replace the 8 A rule in PLAN, ARCHITECTURE and exception 11 with the section 3.2 per-configuration ceilings, for example 3.1 A (A1 + A2, worst pack at standard) and at most 4.8 A (A pair, worst pack at maximum). With a dock enabled, cap at that dock's own limit. Then decide whether the 2.2 A hardware ceiling (EN_ICHG_PIN = 1) should simply stay on. If the owner wants a hardware guard, that is a new block, and only he can ask for it.

### M1. The Pi 5 V margins are 18 mV each side, and they leave out load-step undershoot, load-release overshoot and the Eco-mode light-load offset.
- Evidence: `calcs/pi_rail.md` 3a: 4.880 V at 5 A worst (floor 4.86 V) and 5.232 V at no load (ceiling 5.25 V). Line 309: "Not included ... output ripple, load-step overshoot and undershoot, the Eco-mode light-load offset". Ripple alone is 9.6 to 15 mV p-p (section 5), which is most of the 18 mV. The 5.25 V ceiling is the CM5 figure; the Pi 5 publishes none (`rpi5.md` line 128).
- My recomputation: R6 = 75.0 k + 49.9 R + 909 R = 75.96 k over 10.0 k. VFB 0.591 to 0.609 V gives 5.071 to 5.245 V. 5.071 - 0.191 = 4.880 V. This matches.
- Why it matters: the 4.86 V corner is the worst end of the Pi's ±5 % detector, and the 5 A corner is an extreme load, so throttling in the field is unlikely. On the no-load side there is no Pi 5 rating to fail, and nothing on paper stops an overshoot passing 5.25 V. The joint is closed on paper, but only for DC.
- Settles it: bench on the first board: Pi pins under a 0 to 5 A step and at idle in Eco-mode. Record the overshoot. Accept or move R1020 one E96 step.

### M2. Plug forces: J1001 needs up to 160 N to mate, with one post nearby and no rest; overall post reach is 68.9 mm.
- Evidence: Molex PS-43045 item 7: "8.0 N per circuit MAXIMUM mate force". 20 circuits give 160 N. Mini-Fit Jr PS-5556 6.2.1: 14.7 N per circuit, so 59 N for J301 / J321. `out/V16_D84_check.txt` `reach` FAIL 68.9 mm, and rests only for J401, J431 and J201. J1001 (Xb 151.5 to 165.2, Yb -51.5 to -16.3) is carried by S9 alone at (150.5, -56.5); its far end is about 40 mm from it.
- Judgement: the in-plane mating force goes into the screws as shear and is fine. Unmating lifts the board edge, and a rest cannot resist lift. The bottom-row headers are acceptable: S13 sits between J301 and J321, and rests sit under J401 and J431. The left leg with J1001 and the far corner (190, 0) are the weak spots. The owner relaxed the reach rule; that is a decision, not an analysis.
- Settles it: a rest or post under J1001's far end, or a bench pull on a printed stand-in (insert and remove J1001 ten times with a dial gauge on the board edge). Put the "mated plug force" numbers into BOARD_SHAPE_REQUIREMENTS.

### M3. The BTG7016A footprint uses 0.3 / 0.6 mm open vias inside the exposed pad, which conflicts with the 2 oz via rule and wicks solder.
- Evidence: `libs/dome-a-local.pretty/Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias.kicad_mod`: six pad-15 through-holes, drill 0.3, diameter 0.6. D-031 item 4 and `layer_count.md` line 44 say "0.3 mm drill with a 0.85 mm pad" (JLC 2 oz PTH ring 0.254 mm, `jlcpcb_capabilities.md` line 16). JLC via-in-pad is "the default for 6-layer and above" (line 23), so on 4 layers the vias are open under paste. TI's own note (lm7480-q1 p.44 note 5) recommends filled or tented vias under paste.
- Why it matters: the 8 A switch's exposed pad is its only heat path (149 C case, D-027). Paste wicking leaves voids and raises Tj.
- Settles it: order the JLC filled and capped via-in-pad option, or tent the vias from the bottom, and resize to the D-031 via. Re-audit.

### M4. "Production ready at JLC" still needs a consignment plan for about 12 hand-fitted or short-stock parts.
- Evidence: PLAN "Buy now" / "Hand-fit": J1001, J201, the Mini-Fit battery and dock headers (`B04_ports.yaml` line 12: "the JLC assembly lookup returns nothing"), and four Keystone 3557-2 holders. BTG7016A stock is 70. Hand-fitting through-hole headers onto 2 oz outer copper with a solid inner GND tie is a bench item (D-031 item 4).
- Settles it: an owner decision on JLC global sourcing or consignment, a thermal-relief rule for the THT GND pins at capture, and the pre-buy.

### M5. Firmware duties that carry safety are not written down: watchdog, EN_TS recovery, and dock temperature gating.
- Evidence: exception 4 depends on the Pi line going low when the Pi hangs; that happens only through a watchdog reset. PLAN line 24 does not list the watchdog. Exception 13: an open A1 NTC stops all charging. BQ25756 p.(text line 1828) "The NTC monitoring window can be disabled by clearing the EN_TS register bit", so firmware can recover, but clearing it also defeats U102's A2 hardware cold gate. Neither consequence is written.
- Settles it: add to PLAN "What the Pi software must do": enable the hardware watchdog; the rule for EN_TS = 0 (only with both A NTCs read in software); and the per-configuration ICHG table from H2.

### M6. Carried open items from 2026-12-03 that sit inside exceptions: M3 (NTC B3380 ASSUMED, KICHG 22.6 k not verified), M6 (PV clamp 87.1 V over the 85 V absolute maximum; external arrester not chosen), M8 (no-host charging unproven).
- Evidence: `intent_rules.py` run today: TS rows "NTC B3380 ASSUMED", not_covered "KICHG at 22.6 k is NOT VERIFIED", R6f C101 to C107 at 87 %. PLAN exception 17 and "Bench tests owed".
- Settles it: the pack NTC part or two measurements, the EVM afternoon before the order, and an owner choice of the external surge arrester.

### M7. The layout types the Pi-buck branch at 2.71 A where the calc says 5.9 A, and the via fields are sized at 1.0 A per via where the file says 0.96 A.
- Evidence: in `layout_V16_D84.json` the corridors VLOAD_PI, VLOAD_PI_B and VLOAD_PI_T are typed 2.7 A, and fields F05 / F06 have 3 vias. `bus_widths_v7.md`: "System bus to Pi buck (branch of VBAT_SYS to U1001) 5.9 A, 1.1 mm". Recount at 0.9596 A per via (`layer_count.md` rule 3): F_BB_P1 / F_BB_P2 need 14, have 13. F_5V_PI needs 11, has 10. F05 / F06 at 5.9 A need 7, have 3. The widths drawn (2.0 to 2.5 mm) still exceed 1.1 mm.
- Why it matters: the checker passes `fields` and `flow` on currents the layout author chose, not on the netlist currents. The width margin hides it today; the next shrink will not.
- Settles it: type the branch at the calc current and switch `fields` to 0.96 A (the V9 log asks the owner for this). Both are layout-time edits.

### L1. With the Pi off, an empty dock header is not "dead" to a high-impedance meter. It floats through FET leakage.
- P1_PK is fed by Q408's IDSS from the middle node and by Q403 / Q404's IDSS from BAT_BANK (10 uA at 25 C, `ntmfs5c670nl.md` p.2). The B04 note says "fed only by leakage". The bench criterion in `pack_isolation_v7.md` section 7 (10 k load, under 50 mV) is the right one. PRT-004 wording should say "under load".

### L2. Some floorplan checks pass on parts that no longer exist, and stale names remain.
- `access` tests the coin cell, humidity sensor and USB-C; `ground` tests the MCU; `metal` tests the humidity sensor. None of these parts exist in V7, so the checks cannot fail. 33 / 36 counts them as passes.
- The drawing labels the bank bar "shunt, monitor, load switch" (the load switch was cut). Corridors are still named VLOAD_*.

### L3. The LM74800 OV pin is tied to GND (TI states no tie-off). Six open-drain pins are left floating with no "may float" sentence.
- The six pins are BQ25756 INT / STAT1 / STAT2 / PG and TPS2553 FAULT; BTG7016A IDL does have a sentence (p.7).
- This is standard practice and I see no failure path. Cost: with no firmware, the charger state cannot be seen at all on the bench (no STAT test pad).

### L4. 21 % of the board is uncommitted.
- Fill is 69.9 % in boxes and 78.8 % with corridors (`V16_D84_check.txt`). About 3,500 mm2 is free, mostly in the lower legs and around the AudioMoth port. D = 84 is the envelope minimum ("Valid D 84 to 98", `outline_V8.json` D_note), so the empty space costs board area, not D. "No empty space" is not met; it cannot shrink D further.

### L5. Two items from the 3 Dec review are still not on the owner page.
- 3 Dec L1: the day-one note "fit 10 k on J101 / J102 or charging never starts".
- 3 Dec L4: the Pi restart threshold, worst case 12.94 V (R4 row).

### L6. R27 walks only the charge direction (CHG_BUS to dock).
- My seed A (Q405 drain and source swapped) passes R27. R12 x2 and R23 x4 catch it, so there is no gap today. R27 by itself proves only half of "blocked both ways".

## Previous review (2026-12-03_schematic_readiness): disposition

| ID | Status | Evidence |
|---|---|---|
| C1 dock body diode | **Closed on paper; bench owed** | U407 pins against Table 6-1 p.3: 1 DGATE to Q405.G, 2 A to CHG_BUS and Q405.S, 3 / 4 VSNS / SW to VS, 10 VS = 12 C = common drain, 11 CAP to VS, 8 HGATE to Q408.G, 9 OUT to P1_PK and Q408.S, pad RTN floating ("Leave exposed pad floating", p.3). That is TI's common-drain topology. With both gates off, Q405's body diode points CHG_BUS to the middle node and Q408's points P1_PK to the middle node, so nothing passes either way. EN with the Pi off: 3.465 x 2.7 / 39.7 = 0.236 V, under V(ENF) min 0.3 V. FETs at 8 A: 8^2 x 6.1 mohm x 1.7 = 0.66 W, 70 + 0.66 x 60 = 110 C (recomputed). The 60 K/W figure is assumed, and it does not count the Dd FETs heating the same cell. Seeds V7a to V7f caught, and my four seeds caught (below). Residual: L1, L3, and Q408 shorted is undetectable (`pack_isolation_v7.md` 6). |
| H1 Gate 1 | Carried | H1 above |
| H2 library | **Closed** | BTG7016A and LM74800 footprints match the maker drawings (below). J1001 / J1201 / SS54 / 7343 / SOD-323 audited in footprints.md section 2, re-keyed to V7. New issue M3. |
| M1 stale rules | Closed | 32 FAIL = 31 mapped exceptions + PWR-007 (R4 3, R6 18, R8 2, R18 3, R26 6); the R15 / R4 stale rows are gone |
| M2 maps | Closed | `i2c_map.md` and `gpio_map.md` regenerated for V7 |
| M3 assumptions | Carried | M6 |
| M4 MPN / LCSC | Mostly closed | D-035 / D-036. Still open: the R107 working voltage (UNVERIFIED), R1701 / R1702 TBD, and the dc-bias of C1402 |
| M5 extras | Closed (cuts done; owner must confirm the isolator reversal) | D-033 |
| M6 PV clamp | Carried as exception 17 | M6 |
| M7 Pi set point | Converted to a requirement conflict; owner | D-038; M1 |
| M8 no-host charge | Carried; bench | M6 |
| L1 NTC stand-ins | Open | L5 |
| L2 dock headers in exc. 7 | Closed | PLAN line 34 |
| L3 BZT52C5V1 | Closed for capture (DNP; LCSC C19077401, note `bzt52c5v1.md`); footprint not audited (LIBRARY_V7 row) | |
| L4 12.94 V restart | Open | L5 |

## Cuts in V7: what broke

- **I2C without the isolator:** the board has no pull-ups, and the Pi's fixed 1.8 k gives 1.83 mA, under 3 mA. Addresses 0x40, 0x48, 0x6B (`i2c_map.md`). Not verified: BQ25756 SDA / SCL loading while it is unpowered at night. CHG_BUS is about 0 V then, so the chip is dead. If those pins clamp, the Pi loses the INA228 bank reading at night. This is bench work and was equally untested in V6.
- **VLOAD without U601:** `load_inrush_v7.md`: worst 261 A peak against 440 A / 10 us; fuse I2t 0.24 %. The loop L and the pack R are swept (NOT ON FILE). Reverse: the Dd ideal diodes still block bank-to-pack flow, and R23 walks 12 pairs clean.
- **Open-drain NC:** acceptable (L3).
- **Dangling nets:** none. My script over `intent_netlist.yaml` found 0 unconnected pins, 0 single-pin nets and 0 pins on two nets. The four nets with fewer than 2 fitted pins are all DNP pairs (CHG_SNB1/2, CHG_VIN_DAMP, SL_DAMP).

## Pi 5 V chain

- Set point 5.158 V nominal (recomputed).
- J1001 pin-out, read from `B10_pi.yaml` / ARCHITECTURE: +5 V on 10 and 20, GND on 4, 5, 8, 9, 18 and 19, which is six. KiCad `Molex_Micro-Fit_3.0_43045-2000_2x10` puts pads 1 to 10 in one row and 11 to 20 in the other, so 10 and 20 share a column and their row neighbours 9 and 19 are GND. That matches the D-016 F1 claim. Seed S05c catches a swap.
- Worst case at the Pi: 4.880 V at 5 A, inside the 4.86 V floor by DC only (M1).
- Pi maximum: none published; the 5.25 V CM5 figure is used.
- PWR-007: handled as a conflict, with R4 left failing honestly rather than widened. Correct handling; the owner must rule.

## Library spot-checks (PDF images opened)

- **LM74800 DRR:** 12 pads 0.62 x 0.25 mm at x ±1.39, pitch 0.5. EP 1.3 x 2.5 mm. Pin 1 top-left, 6 bottom-left, 7 bottom-right, 12 top-right. Paste 2 x 1.21 x 1.1 mm at y ±0.65. No vias in the EP. This equals TI DRR0012E p.44 / p.45. Symbol pins 1 to 13 = Table 6-1 p.3.
- **BTG7016A PG-TSDSO-14:** 14 pads 1.31 x 0.45 mm, pitch 0.65, rows at ±2.85. EP 4 x 2.65 mm. Paste 2 x 2.65 x 1.85 mm at ±1.075. Pin 1 top-left, counter-clockwise. This equals Infineon Fig. 56 p.80 (rotated 90 degrees). Symbol: 1 GND, 2 IN, 3 DEN, 4 IS, 5 I2t, 6 IDL, 7 OCT, 8 to 10 and 12 to 14 OUT, 11 NC, 15 = EP = VS. This equals p.7. Issue: via size and tenting (M3).

## Exceptions in PLAN.md: should a production board carry them?

- **Should not carry as written:**
  - 11: the 8 A rule is itself unsafe (H2).
  - 18: TBD LED resistors must have values before the Gate 3 BOM.
  - 6: the dish start-up current is needed, then lower ROCT if it allows.
  - 17: acceptable only once the external surge arrester is chosen.
- **Real but should be checked before signature:**
  - 8: the 44 A partial-short figure assumes the packs' own 7 A protection works. Get the LF-H BMS behaviour on file.
  - 13: safe-side failure, but the firmware recovery must be written (M5).
- **Real, unavoidable inside the owner's scope, acceptable:** 1 (owner), 2, 3, 4 (with the watchdog), 5, 7, 9, 10, 12, 14, 15, 16.

## What I verified and found correct

- `intent_check.py` PASS (364 components, 163 nets, 894 pins, 28 nc).
- `intent_rules.py`: 32 FAIL, all mapped. R23: 12 pairs walked, self-test 77 of 77. R27 clean on both docks.
- `intent_seed_faults.py`: 211 of 211, 12 blind spots. This equals the commit message.
- LM74800 wiring, EN default, both-way blocking, and the 8 A FET arithmetic (C1 row).
- Both footprints and symbols against the PDFs.
- Pi divider arithmetic.
- IPC-2221 width at 12.6 A, 2 oz external, 20 K: 352 mil2, 3.24 mm, which matches `bus_widths_v7.md`.
- Floorplan checker V9 output on V16 reproduced byte-for-byte apart from the header. Seeds 12 of 12 reproduced.
- V9 legitimacy: the three changes (the back-to-back pair as one blocking element, copper weight from the stack-up, plane-mode returns) are model corrections that match the V7 netlist and D-031, not loosening. The only replaced requirement (bottom fill "one piece" becomes "tied to the plane") is correct for a board with a solid inner-1 plane. Its seeds N1 to N7 bite. Caveats: L2 and M7.
- D = 84 is the envelope minimum (outline_V8 D_note "Valid D 84 to 98").

## What I could not verify

- Bench behaviour: LM74800 off-state leakage, no-host charging, the BQ25756 bus while unpowered, the J2 button levels, and the Pi load-step response.
- The 60 K/W board figure for the dock FET pair, and coupling with the Dd FETs in the same cell.
- The LF-H / A pack BMS charge-overcurrent and cold-charge behaviour.
- Pi-end contact resistance (assumed 20 mohm). JLC 2 oz / 1 oz stack-up availability and price.
- The enclosure's acceptance of the five-post plan for plug forces (no mechanical calc on file).

## Checks of the checkers

- Re-ran all three intent scripts and both floorplan scripts; the numbers equal the stored outputs.
- Own seeds on a copy of `state/intent` (`--dir`):
  - A: Q405 drain and source swapped. Caught by R12 x2 and R23 x4; R27 silent (L6).
  - B: EN moved to the middle node (always on). Caught by R2, R12, R23 and R25.
  - C: DGATE and HGATE gate nets swapped. Caught by R12 x2 and R23 x4.
  - D: R429 taken to PI_3V3 (a pull-up). Caught by R2 x3 and R12.
- Own seeds on a copy of the layout:
  - X1: PK_P1 narrowed to 2.0 mm. Caught by corridors, flow and balance.
  - X2: post S13 removed. Caught by screws, reach and rests.
- Not seedable: H2 is a firmware or documentation fault, and no rule models the per-pack current share.

## Shortest must-fix list before capture

- **Owner only:**
  1. Sign Gate 1. Include the D-031 to D-038 picks, the D-033 isolator reversal and the PWR-007 text.
  2. Order the BQ25756EVM and BTG7016A (at least 15), and decide consignment or hand-fit for J1001, J201, the Mini-Fit headers and the fuse holders.
  3. Bench tests before Gate 3: EVM no-host start; dock header under 50 mV into 10 k with EN low; Pi pins at a 0 to 5 A step.
- **Engineering (documents and footprint, no topology change):**
  1. Rewrite exception 11, PLAN line 24 and ARCHITECTURE line 43 with the per-configuration ICHG ceilings of `two_pack_a.md` 3.2 (H2).
  2. Add the watchdog and EN_TS rules to the firmware list (M5).
  3. Change the BTG7016A EP vias to filled or tented at the D-031 size (M3).
  4. Put the L5 bring-up notes on the owner page.
- **At layout (Phase 4, not capture blockers):** M2 rest under J1001; M7 branch current and via counts; L2 checker clean-up.

## Scores

- Electrical correctness: 8/10. C1 is fixed cleanly and matches TI pin for pin; there are no dangling nets. The charge-current rule is wrong on paper.
- Protection and safety: 6/10. The per-pack overcurrent is firmware-only, the PV clamp is over the absolute maximum, and safety duties are not written into the firmware list.
- Thermal: 6/10. The dock pair is fine on an assumed 60 K/W, the switch EP vias are not process-safe, and L1001 stays an exception.
- Manufacturability: 5/10. Footprints are correct, but about 12 parts are hand-fit or short-stock and there is no consignment plan.
- Testability and bring-up: 7/10. Pads are on every rail and EN. The charger state cannot be seen without firmware.
- Documentation and traceability: 7/10. Maps and rules are current. PLAN still carries an unsafe rule and two missing notes.
- Schedule realism: 2/10. Gate 1 is unsigned on 3 Dec. Capture, place, route and fab by Dec 5 leaves no margin for anything to go wrong.
