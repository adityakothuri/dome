NOT FIT for sheet sign-off into the Gate 2 package: 0 CRITICAL, 2 HIGH, 5 MEDIUM, 12 LOW (new: 0 H, 2 M, 4 L; carried from RISKS sheet 17: 2 H, 3 M, 8 L).

# Critic: schematic sheet 17_starlink (B12), round 2

Date of review: 9 Dec 2026. The file name keeps the 2026-12-08 series. Independent critic, artifacts only. Inputs: `out/schematic/17_starlink.pdf` (07:36, 9 Dec), `kicad/dome-a-core/17_starlink.kicad_sch`, `state/intent/B12_starlink.yaml`, `_shared.yaml`, `B04_ports.yaml`, `B10_pi.yaml`, `rules.yaml`, `state/schematic/sheet_assignment.yaml`, `state/calcs/starlink_hss.md`, `starlink_den_hold.md`, `starlink_imon_v7.md`, `derating.md`, `state/datasheets/btg7016a-1epw.md`, `raspberry_pi_5_power.md`, `refs/datasheets/btg7016a-1epw.pdf` (pp.15, 19, 20, 22-24, 31, 32, 35, 42, 46, 57, 59 read directly), `ss54_mdd.pdf`, `smdj_brightking.pdf`, `state/RISKS.md` (sheet 17 items 1-16), `state/PLAN.md` exceptions, `state/DECISIONS.md`, `state/CRITIC/2026-12-08_sch_17_starlink_r1.md`, mega prompt sections 7, 8, 16, 18, `state/SCHEMATIC_GUIDE.md`, `state/SCHEMATIC_BEST_PRACTICES.md`.

## Re-run results
- **ERC** (kicad-cli 10.0.7, `sch erc --format json --severity-all`, whole design): 0 errors, 5 warnings. Copper `verify(erc)` gives the same 0 / 5, with 0 new. None of the warnings is on sheet 17.
  - PENDING isolated_pin_label AM_EN -> resolves on sheet 18 (`sheet_assignment.yaml` lines 812-813: `AM_EN: - 18_audiomoth_ui`).
  - PENDING isolated_pin_label BTN_LED -> resolves on sheet 18 (lines 814-815).
  - PENDING isolated_pin_label PWRBTN_A -> resolves on sheet 18 (lines 832-833).
  - PENDING isolated_pin_label PWRBTN_B -> resolves on sheet 18 (lines 834-835).
  - UNEXPECTED (1), not from this sheet: pin_to_pin U502.15 / #FLG1101 on `/15_bank_monitor/`. No undrawn sheet resolves it. It is carried as RISKS sheet 15 round 2 item 10. It is not counted against sheet 17.
  - Sheet 17 adds no ERC item. SL_SW_EN (sheet 16) and SL_IMON / U465.6 (sheet 15) now resolve. No exclusions.
- **Netlist diff** (own export, then `scripts/netlist_diff.py state/intent <xml> --refs 17_starlink --allow-unchecked-pads`): IDENTICAL, 30 parts, 69 pins, exit 0. This matches the stored `out/sch/17_starlink/netlist_diff.txt`. The pad order of D1201, D1204 and D1205 is "NOT CHECKED" by this script.
- **fields_pads_check.py** on my export: PASS, 30 refs (lib_id, footprint, LCSC, MPN, pad-by-pad nets). The stored run passes `net.xml` as argv[1]; run without an argument, the script crashes (IndexError).
- **Style** (`scripts/sch_style_check.py`): PASS, 0 findings. This matches `style.txt`.
- **Pins**: U1201 pins 1-15 in the export match `btg7016a-1epw.md` section 2 (p.7, p.8). The diode nets come from the XML: D1201 K = SL_VIN, A = GND; D1204 K = SL_OUT, A = GND; D1205 A = SL_SW_EN, K = SL_DEN_HOLD; D1202 A = SL_IMON, K = PI_3V3. J1201 pin 2 = SL_OUT, pin 1 = GND. Every pin matches the intent.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | What settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | yes | D1201 (SS54) may go into leakage thermal runaway. It is reverse-biased at VBAT_SYS whenever the dish is on, and it sits on the SL_VIN copper bonded to U1201's OUT pins (Tj 99 to 122 C). Still open. | RISKS sheet 17 item 7. ss54_mdd.pdf p.1 (re-read): IR 1 mA at 25 C / 50 mA at 100 C at 40 V, RθJA 60 C/W, TJ max 125 C for SS52-SS54. Sheet note 8 says "OPEN". No calc file. | A calc using the maker's curve at 14.6 V and the placed copper temperature, or a lower-leakage clamp by D-entry. Bench IR at 14.6 V, 85 to 100 C. |
| H2 | HIGH | design | yes | Single point of failure. The BTG7016A (JLC stock 70) has no proven fallback: the BTS7008-1EPP has no CLS mode and is trip-free only into about 146 uF. There is no bypass and no force-on. No D-entry closes this. | RISKS sheet 17 item 8. Sheet note 17. `grep BTS7008 DECISIONS.md`: no ruling after r1. | Owner D-entry: accept, consign at least 15 BTG7016A, or prove the BTS7008 start on the dish in bench B3. |
| M1 | MEDIUM | design | no | The CLS exit check the board allows cannot tell a lightly loaded healthy dish from a short. Sheet note 4 makes firmware turn the dish off, with no retry, on "about 0 A". The board has no SL_OUT voltage measurement, which is the alternative the datasheet offers. All four ADS1115 inputs are already used, so there is no spare channel for one. | btg7016a-1epw.pdf p.59, Table 15, CLS row (IN pwm, DEN high, VOUT < VS - VDS(OLOFF)): "#1: Z". So IS reads nothing until the output has risen. p.23, Table 7, `clswd_i2twd`: the device leaves CLS by itself when VDS < VDS(OLOFF). p.32: "If the current measurement delivers an open load value ... either an open load or a short circuit ... Additionally, a short circuit condition can be excluded by an external voltage measurement at the output." kILIS is ±60 % at 30 mA (btg note 5, p.73). B04: U465 AIN0 / AIN1 are the wing NTCs, AIN2 is SL_IMON, AIN3 is PI_3V3. The dish current in the first 100 ms is NOT ON FILE (B3). | Bench B3: log SL_IMON from the CLS start to 100 ms on a real dish. Write a FW requirement with a numeric "normal load" threshold and timing. If the dish's early current can be under the sense floor, an owner decision: an SL_OUT divider into an ADC (a second ADC, or give up AIN3) by D-entry, or a retry policy that is bounded by L3. |
| M2 | MEDIUM | drawing | no | The cold read still fails mega prompt 18.4: q3 is wrong (graded below). The sheet cannot exit Phase 3 until a fresh reader answers every question correctly. The misleading inputs are note 3(a)'s mislabelled bound (L1), and the fact that no note says D1201 sees 0 V while the switch is off. | Cold-read q3: "Always on: VBAT_SYS on VS ... and therefore the SS54 leakage path from VBAT". D1201 is on SL_VIN, which is 0 V when off (note 14: "TP1201 SL_VIN ... 0 V off"). Note 8 says "reverse-biased at VBAT_SYS whenever the dish is on", but it is in the loss paragraph, not in the power-up note 3. | Add one line to note 3: "off: SL_VIN = SL_OUT = 0 V; D1201, D1204 and C1209 see no voltage". Fix L1. Re-run the cold read with a new reader. |
| M3 | MEDIUM | design | yes | The DEN high level against the RGND lift is not proven. Worst case is 1.91 V at the datasheet corner against VDI(TH) max 2.0 V. This holds only if VDEN(HYS) >= 0.20 V applies. Still open. | RISKS sheet 17 item 9. Sheet note 5. Re-checked: 2.9 - 0.32 - 0.12 - 0.35 = 2.11 V; 2.02 V at 30 kHz / 50 %; 1.91 V at 22 kHz / 30 %. VDEN(HYS) 0.20 V min (p.20). `starlink_den_hold.md` 2 still leaves out the lift. | Revise the calc. Bench: scope DEN against U1201 pin 1 through a CLS start and at full load. |
| M4 | MEDIUM | design | yes | The IS-before-CLS-exit rule is on the sheet but not in any FW requirement. There is no retry count. CLS into a short (31 to 50 A with auto-restart, up to 100 ms per attempt) is not coordinated with the 10 A pack fuses. | RISKS sheet 17 item 10. p.31: "the device is set to auto-restart", IL(HOCT) enabled. PLAN exception 6 covers steady 12 to 17 A faults only. | A FW requirement, and a fuse I2t calc for HOCT pulses x the retry limit. |
| M5 | MEDIUM | design | yes | There is no test pad on SL_IS or SL_IMON (mega prompt 16.3 "every analog sense line"; best practice B14). | RISKS sheet 17 item 11. Note 14: "no pad, probe R1212 pin 1". | Intent change by D-entry, or an owner ruling. |
| L1 | LOW | drawing | no | Note 3(a) and AT A GLANCE ("IN 0.56 V Pi off") use the wrong bound. The 93.6 uA figure is the pull-up current of a powered Pi pad, which is zero with the Pi off. Applied anyway, it also leaves out the 25 uA IN latch current returning through R1211. | `rules.yaml` line 86, e9_source: "3.465 V / 37 k = 93.6 uA ... With the Pi halted or off the pads are unpowered ... this current is zero". Pi off, true bound: 25 uA x 9.4 k = 0.24 V. The sheet's own bound done consistently: (93.6 + 25) uA x 4.7 k + 25 uA x 4.7 k = 0.67 V, not 0.56 V. Case (b) (0.61 V booting) is right: Thevenin 0.39 V / 4.17 k + 25 uA x 8.87 k. All cases are under 0.8 V. | State Pi off = 0.24 V max (latch current only). Keep (b) as the bounding case. |
| L2 | LOW | design | no | Note 1 ("dish OFF whenever the Pi is ... halted") holds only if the Pi EEPROM has POWER_OFF_ON_HALT=1. In the default WARM_STANDBY the 3.3 V rail stays up. The GPIO12 state in that mode is NOT ON FILE. The sheet does not state the condition. A stuck-on dish is still ended by the Pi buck UV cut, which drops PI_3V3. | `raspberry_pi_5_power.md` lines 29, 31, 41: the default halt is WARM_STANDBY, "both the 5V and 3.3V rails still powered". `_shared.yaml` PI_3V3: "OFF whenever the Pi is halted or off". | State the EEPROM setting as a condition on the sheet and in the Pi image checklist, or measure GPIO12 in WARM_STANDBY. |
| L3 | LOW | drawing | no | Note 4 leaves out the CLS lifetime limit nCLS_ACT 50 kcycles. It also leaves out that tCLS 100 ms and that limit are specified at VS 14 V, TJ(0) 85 C. The retry policy (M1, M4) has to stay inside both. | btg7016a-1epw.pdf p.35, PRQ-872 / PRQ-873. | Add one line to note 4. Carry it into the FW requirement. |
| L4 | LOW | design | no | There is no rule against mating or unmating the dish lead while SL_OUT is live. Plugging into an on output charges the dish input capacitance through tin VH contacts until the OCT trips, and the OCT response time is NOT ON FILE. Unplugging at 5 A breaks DC on the contacts. | `btg7016a-1epw.md` 11.7 (OCT response time not given). Note 12: tin posts. No plug order on the sheet or in FIELD_SERVICE. | A field rule: dish off (SL_SW_EN low) before plugging or unplugging J1201. Put it in the J1201 note and FIELD_SERVICE. |
| L5 | LOW | design | yes | The pull-downs R1211 / R1213 give a parasitic ground path that can keep U1201 on after loss of device ground. | RISKS sheet 17 item 12. p.46 note (re-read). | Owner accepts it. |
| L6 | LOW | design | yes | The Value fields of D1201, D1204, JP1201, J1201 and TP1202 are prose and land in the BOM. | RISKS sheet 17 item 13. Export `<value>` strings. | D-entry, design-wide. |
| L7 | LOW | design | yes | J1201 posts are tin, so 16.1's gold contacts are not met. | RISKS sheet 17 item 14. Note 12. | Owner accepts it, or picks another header. |
| L8 | LOW | design | yes | There is no Starlink force-on (REL-009 not met for the dish). | RISKS sheet 17 item 15. Note 4. | Acceptance test: dish cold start after a Pi power cycle. |
| L9 | LOW | design | yes | D1204 is drawn with the D_Zener glyph. | RISKS sheet 17 item 16. | Library change, if wanted. |
| L10 | LOW | design | yes | A local PWR_FLAG #FLG1701 sits on SL_DGND. It is not in `pwr_flag_needed`. | RISKS sheet 17 item 1. | Owner accepts it, or retype the symbol pin. |
| L11 | LOW | design | yes | Stale intent prose. One more place not named in item 2: `_shared.yaml` line 29 SL_SW_EN still says "DEN through R1202 4.7 k (D-065: DEN tied to IN)", which D-068 superseded. | RISKS sheet 17 item 2. `_shared.yaml` line 29. | The intent owner rewords it. No net change. |
| L12 | LOW | design | yes | Bench-dependent items are open: the 25 uA out of DEN (ASSUMED), D1201 adequacy, the R1229 / C1211 values, the OUT abs max (NOT FOUND), and the dish capacitance. | RISKS sheet 17 item 4. Notes 3, 10. | Bench B3 / B4. |

## Cold-read grades

| Q | Grade | Why / what on the drawing misled the reader |
|---|---|---|
| q1 what and I/O | correct | The function, VBAT_SYS in, SL_SW_EN from sheet 16 (GPIO12, J1001.7; `_shared.yaml` line 29, `B10_pi.yaml` line 153), SL_IMON to U465.6 (`B04_ports.yaml` line 174), PI_3V3 for D1202, and the J1201 pinout all match the intent. |
| q2 power path | correct | VS = EP numbered 15, C1201 / C1202 placement, RDS(on) 33 mohm, OUT pins, JP1201 at 1.0 mohm (6.7 mV, 45 mW), I2t 5.5 / 6.1 / 6.7 A, OCT 8.6 to 20 A, losses and the sense chain (857 ohm, 0.2167, 26.9 mV/A) are all right. One slip: "D1202 clamps the IS line". It clamps the ADC node SL_IMON, behind R1208. The reader's own q4 has this right. |
| q3 power-up, no firmware | wrong | The reader lists "the SS54 leakage path from VBAT" as always on. D1201 is on SL_VIN, which is 0 V with the switch off. Note 3 does not say what SL_VIN / SL_OUT are when off (M2). The reader also repeats the sheet's Pi-off bound of 0.44 V / 0.56 V, which the sheet mislabels (L1). The OFF state, sleep, the CLS sequence and the absence of a force-on are correct. |
| q4 protections | correct | OCT with latch and reset, ROCT fallback, I2t curve 3 and curve-1 fallback, thermal shutdown with the CLS 30 K figure, the RGND role (not reverse battery), loss of ground, D1201 / D1204 / C1209 / C1203, the IS-chain protection and the upstream parts all match the sheet and the datasheet. |
| q5 three unusual things | correct | The DEN peak hold (D-068), the JP1201 link with the dummy-load pads, and SL_DGND with its local flag match the intent and DECISIONS. "Unclear" items: the D1201 / D1204 orientation can be read from the glyph bars (cathode up on both). The rest are open items the sheet itself states. |

## What I verified and found correct
- All 69 pins are on their intent nets (own export, netlist_diff IDENTICAL). U1201 pins against the datasheet pin table. The diode A/K nets from the XML. The footprint and LCSC of all 30 refs (fields_pads_check PASS).
- Datasheet pages read directly: VDI(TH) 0.8 / 1.3 / 2.0 V and VDEN(HYS) 0.20 V min (p.19, p.20). IN latch current -25 / -8 / -1 uA with DEN low (p.20). CLS auto-restart and the IL(HOCT) limit (p.31). IS check before CLS exit (p.32). tCLS 100 ms and nCLS_ACT 50 k at 14 V / 85 C (p.35). Latch reset by IN or DEN (p.42). Loss-of-ground note and TJ(ABS) 150 / 175 / 200 C (p.46). RSENSE > 820 ohm (p.57). Table 15 CLS row #1 = Z (p.59).
- Recomputed: Tj 98.7 C at 5 A and 121.5 C at 6.7 A (33 mohm, 34.8 K/W, 70 C air). JP1201 44.9 mW. Sense scale 26.9 mV/A. Fault reading 0.817 V > 0.70 V. DEN 2.11 / 2.02 / 1.91 V. IN booting 0.61 V. Pi-on IN to device GND 2.43 V min > 2.0 V.
- SMDJ16A VBR 17.80 to 19.70 V and VC 26.0 V at 115.4 A (smdj_brightking.pdf table row). SS54 VRRM 40 V, IR, RθJA 60 C/W, TJ to 125 C (ss54_mdd.pdf p.1).
- The drawing: SL_SW_EN enters at left, SL_IMON leaves at right with page refs "16" / "15". VBAT_SYS is at the top. DNP parts are crossed and noted. NCs U1201.6 / .11 are justified in note 15. The EP is labelled VS. The dish-lead map and +/- marks are present.

## What I could not verify
- LCSC numbers and stock against live LCSC. I checked them only against the intent.
- GPIO12's state in WARM_STANDBY, the RP1 drive strength, and VOH under the C1212 charge pulses.
- The dish current in the first 100 ms, its input capacitance, and the lead inductance (B3 / B4).
- The local copper temperature at D1201 / U1201. No placement thermal data exists. RθJA 34.8 K/W assumes a JEDEC 2s2p board with an inner plane under the VS pad. Whether VBAT_SYS inner copper of that size exists is a layout question.
- The OCT detection-to-off time (not given as a number in the datasheet).
- The pack fuse I2t against CLS HOCT pulses.

## Checks of the checkers
- `netlist_diff.py` on seeded copies of my export:
  - C1201.2 moved from SL_DGND to GND (a Fig. 54 topology fault): caught, MOVED 1, exit 1.
  - R1213.1 moved to SL_SW_EN: caught, MOVED 1.
  - R1207 value changed to 1.20 k: caught, VALUE 1.
  - D1204 marked DNP: caught, DNP 1.
- `fields_pads_check.py`: a D1201 footprint changed to D_SMB and a D1204 LCSC changed to C310107 were both caught (FAIL 2). The script has no argument guard; run bare, it crashes instead of failing.
- `sch_style_check.py`: an emptied R1213 Value on a copy of the sheet was caught (FIELDS 1, FAIL).
- ERC: kicad-cli and Copper agree (0 / 5).
- Observation on `intent_rules` R6: its list of ceramics at 52 % of rating at the 26.0 V clamp names C1202 / C1203 but not C1201. C1201 runs from VS to SL_DGND and sees the same 26 V. That rule ignores a capacitor whose second net is not a rail. I did not seed this one.
- Side effect: Copper `render` wrote PNGs into the existing `kicad/dome-a-core/copper-out/render/`. No design file was touched. Scratch files under `out/tmp/critic/` were deleted.

## Scores
- Electrical correctness 8/10: every net and pin is right. The DEN margin (M3) and the CLS exit discrimination (M1) are unproven.
- Protection and safety 6/10: the trip, I2t, TVS and clamp are good. CLS-into-short coordination, the fallback and loss of ground are open.
- Thermal 5/10: U1201 is calculated. D1201 runaway is not excluded (H1).
- Manufacturability 6/10: U1201 stock is 70, J1201 is hand-fit, the posts are tin, and the BOM Value fields are prose.
- Testability and bring-up 6/10: there are TPs on IN, DEN, VIN, OUT and dummy-load pads. There is no pad on the sense line.
- Documentation and traceability 7/10: notes are in order and cite pages. One cold-read answer is wrong, and one note uses the wrong bound.
- Schedule realism 2/10: the Gate 3 / order date (8 Dec) has passed, and schematic capture is still sheet by sheet on 9 Dec.
