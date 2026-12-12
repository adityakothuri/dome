FIT for sheet 17 drawing sign-off (go on to sheet 18). NOT FIT for the Gate 2 package while the 2 carried HIGH stay open. Counts: 0 CRITICAL, 2 HIGH, 4 MEDIUM, 18 LOW. New this round: 0 H, 0 M, 7 L (4 design, 3 drawing). Carried from RISKS sheet 17: 2 H, 4 M, 11 L. Drawing-scope items: 3, all LOW.

# Critic: schematic sheet 17_starlink (B12), round 3

Date of review: 9 Dec 2026. The file name keeps the 2026-12-08 series. Independent critic; I worked from the artifacts only. Inputs: `out/schematic/17_starlink.pdf` (07:50, 9 Dec), `kicad/dome-a-core/17_starlink.kicad_sch` (07:49), `out/sch/17_starlink/*`, `state/intent/B12_starlink.yaml`, `_shared.yaml`, `B04_ports.yaml`, `B10_pi.yaml`, `rules.yaml`, `state/schematic/sheet_assignment.yaml`, `state/calcs/starlink_den_hold.md`, `starlink_direct.md`, `state/datasheets/btg7016a-1epw.md`, `bat54ht1g.md`, `ss54.md`, `connectors.md`, `rpi5.md`, `refs/datasheets/txt/btg7016a-1epw.txt` (pin table p.7 / p.8, logic table p.19 / p.20, latched input 5.1, CLS 6.1.9 / 7.2.3 p.31 / p.32, IIS(FAULT) / IIS(SAT) tables), `state/stock/parts_d046.md`, `overnight/checks/intent_rules_d073.txt`, `state/RISKS.md` (sheet 17 items 1 to 20), `state/PLAN.md` exceptions 1 to 23, `state/DECISIONS.md` (through D-083), `state/SPEC.md`, the round 2 report, mega prompt sections 7, 16, 18, `SCHEMATIC_GUIDE.md` sections 3, 4, 6, and `SCHEMATIC_BEST_PRACTICES.md`.

## Re-run results
- **ERC.** I ran kicad-cli 10.0.7 (`sch erc --format json --severity-all`, whole design). Result: 0 errors, 5 warnings. This set is the same as the stored `out/sch/17_starlink/erc.json`. Copper `verify(erc)` gives 0 / 5, 0 new, so the two tools agree. None of the 5 warnings is on sheet 17.
  - PENDING isolated_pin_label AM_EN -> resolves on sheet 18. Evidence: `sheet_assignment.yaml` 812-813 (16_pi_supply global `AM_EN: - 18_audiomoth_ui`). The label is in `16_pi_supply.kicad_sch` line 5287. kicad-cli prints its path as "/", but Copper places it on /16_pi_supply/.
  - PENDING isolated_pin_label BTN_LED -> resolves on sheet 18 (lines 814-815).
  - PENDING isolated_pin_label PWRBTN_A -> resolves on sheet 18 (lines 832-833).
  - PENDING isolated_pin_label PWRBTN_B -> resolves on sheet 18 (lines 834-835).
  - UNEXPECTED (1), not caused by this sheet: pin_to_pin U502.15 / #FLG1101 on /15_bank_monitor/. No undrawn sheet resolves it. It is RISKS sheet 15 round 2 item 10 and is not counted against sheet 17.
  - Sheet 17 itself adds 0 ERC items and has no exclusions.
- **Netlist diff.** I exported my own netlist, then ran `netlist_diff.py state/intent <xml> --refs 17_starlink --allow-unchecked-pads`. Result: IDENTICAL, 30 parts, 69 pins, 0 differences. This matches the stored `netlist_diff.txt`. The script does not check the pad order of D1201, D1204 or D1205. `fields_pads_check.py` covers that.
- **fields_pads_check.py** on my export: PASS, 30 refs.
- **sch_style_check.py**: PASS, 0 findings. This matches `style.txt`.
- **Pins checked against the datasheet text.** U1201 pins 1 GND, 2 IN, 3 DEN, 4 IS, 5 I2t, 6 IDL, 7 OCT, 8-10 / 12-14 OUT, 11 NC and EP VS all match txt lines 368-408 (p.7, p.8). In the export, EP = pin 15 = VBAT_SYS. Diode nets:
  - D1201: K = SL_VIN, A = GND.
  - D1204: K = SL_OUT, A = GND.
  - D1205: A = SL_SW_EN, K = SL_DEN_HOLD.
  - D1202: A = SL_IMON, K = PI_3V3.
  - Pad 1 is the cathode on all four:
    - BAT54HT1G STYLE 1, `bat54ht1g.md` line 11. In `D_SOD-323_onsemi_477-02`, pad 1 is at x -1.11.
    - KiCad `D_SMA` and `D_SMC`: pad 1 is the cathode (ss54.md line 19).
  - J1201: pin 1 = GND, pin 2 = SL_OUT. TP1202: pad 1 = SL_VIN, pad 2 = GND. Every pin matches the intent.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | What settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | yes | D1201 (SS54) leakage thermal runaway is still not excluded. The diode is reverse-biased at VBAT_SYS whenever the dish is on, and it sits on the SL_VIN copper bonded to U1201 OUT (Tj 99 to 122 C). | RISKS.md line 486 (item 7). Sheet note 8 still says "OPEN". No calc in `state/calcs/`. No D-entry after D-083. | A calc with the maker's IR curve at 14.6 V and the placed copper temperature, or a lower-leakage clamp by D-entry. Bench IR at 14.6 V, 85 to 100 C. |
| H2 | HIGH | design | yes | U1201 is a single point of failure. JLC stock is 70 against REL-011's 500. The fallback, BTS7008-1EPP, is not proven to start the dish: it has no CLS and is trip-free only into about 146 uF. The board has no bypass and no force-on. | RISKS line 487 (item 8). Sheet note 17. PLAN buy list "BTG7016A-1EPW, at least 15" is a proposal, not an order or a D-entry. | Owner D-entry: consign at least 15 BTG7016A, or prove the BTS7008 start on a real dish in bench B3. |
| M1 | MEDIUM | design | yes | The CLS exit check cannot tell a lightly loaded healthy dish from a short. IS is Z in CLS until OUT has risen, and the board has no SL_OUT voltage reading. | RISKS line 498 (item 17). Datasheet txt 1744-1750 (p.32): "a short circuit condition can be excluded by an external voltage measurement at the output". Sheet note 4 says this. | Bench B3 log of SL_IMON from 0 to 100 ms. A FW requirement with a numeric threshold. If needed, an owner D-entry. |
| M2 | MEDIUM | design | yes | The DEN high level, measured to U1201 pin 1, is not proven above VDI(TH) max 2.0 V: it is 1.91 V at the 22 kHz / 30 % corner. | RISKS line 488 (item 9). Note 5: 2.9 - 0.32 - 0.12 - 0.35 = 2.11 V; I recomputed this. VDEN(HYS) 0.20 V min (txt 1072, p.20). | Revised calc including the RGND lift. Bench: scope DEN against U1201 pin 1. |
| M3 | MEDIUM | design | yes | No FW requirement holds the IS check before CLS exit, and there is no retry count. CLS into a short runs at IL(HOCT) 31 to 50 A with auto-restart (txt 1696-1700, p.31). That is not coordinated with the pack fuses. | RISKS line 489 (item 10). PLAN exception 6 covers steady 12 to 17 A faults only. | A FW requirement, and a fuse I2t calc for HOCT pulses x the retry limit. |
| M4 | MEDIUM | design | yes | There is no test pad on SL_IS or SL_IMON (mega prompt 16.3; best practice B14). | RISKS line 490 (item 11). Note 14: "no pad, probe R1212 pin 1". | Intent change by D-entry, or an owner ruling. |
| L1 | LOW | design | no | R1212 (1.30 k, the bottom of the SL_IMON sense divider) is standard thick film (0603WAF1301T5E). Nobody searched for an anti-sulfur part, and R1212 is not on PLAN exception 21's list of 16 positions. Separately, R1204's intent Value string says "anti-sulfur thick film (REL-004)", but its MPN 0603WAF3012T5E is the standard part (D-059). That Value goes into the BOM. | Mega prompt 16.1 (anti-sulfur in any sense / divider path); REL-004. B12 R1212 sourcing: "no anti-sulfur searched at 1.30 k: bench-tune value". `parts_d046.md` line 95: the 16-position list has R1204 / R1205 but not R1212. Export: R1204 `<value>` = "30.1k 1% 0603, anti-sulfur thick film (REL-004)". If R1212 opens, IS sees R1207 alone: 5 A gives 5 / 6900 x 1.00 k = 0.725 V on SL_IMON, which is above the 0.70 V fault line. Firmware then switches the dish off as a "fault" at normal load, and remote access is lost. | Search LCSC for an anti-sulfur 1.30 k (or the nearest value, then re-run `starlink_imon_v7.md`), or add R1212 to exception 21 by D-entry. Correct the R1204 Value string in the intent (owner). |
| L2 | LOW | design | no | C1201, C1202 and C1203 (50 V X7R 0603) run at 52 % of rating at the 26.0 V clamp, against 16.1's "<= 50 %". No PLAN exception covers these three: exception 18's R6 list is the PV-side ceramics and polymers. The sheet does not state the ratio, though it does for C1209 (15 %). `intent_rules` R6 counts C1202 / C1203 but misses C1201 (VS to SL_DGND). | `intent_rules_d073.txt` line 7 lists C1202 52 %, C1203 52 %, and no C1201. PLAN exceptions 9 / 18 / 22 do not name them. Sheet 16's identical VBAT_SYS case is logged as RISKS sheet 16 item 15. | Owner adds the ratio to an exception, or picks 100 V parts. Make R6 read capacitors whose second net is not a rail. |
| L3 | LOW | design | no | The R1207 (RSENSE, 0603, 0.1 W class) dissipation is not computed for the fault states. In a latched fault with IN and DEN high, IIS(FAULT) is up to 10 mA. Into 857 ohm that is 8.6 V, and R1207 takes 74 mW. That state lasts as long as the Pi stays hung high. In the "IS stuck at VS" case that note 9 itself uses, R1207 takes 14.6^2 / 1.00 k = 213 mW, about twice its rating. | Datasheet txt 3950: IIS(FAULT) 4.4 / 5.5 / 10 mA (PRQ-287). txt 4077: IIS(SAT) up to 15 mA. Note 9: "IS stuck at VS 14.6 V -> 3.16 V". R1207 Rating field is empty. If R1207 opens afterwards, D1202 limits SL_IMON, so the consequence stays bounded. | A one-line calc in `starlink_imon_v7.md` with the resistor's power derating at the local board temperature. Or a 0805 / 1206 part. Owner accepts. |
| L4 | LOW | drawing | no | The sheet does not say that the DEN peak hold depends on GPIO12 being set to its strongest pad drive. The calc needs 3.3 mA average from the pin at 30 kHz / 50 % and 7 mA at the datasheet's 38 kHz / 30 % corner to charge C1212 in the first pulse. RP1 drive strength is NOT ON FILE. Notes 4 and 5 give the burst but not this firmware setting. | `starlink_den_hold.md` lines 22-24. Notes 4 / 5 on the PDF. `rpi5.md` line 111 gives VOH min 2.9 V with no IOH. | Add "GPIO12 at the strongest RP1 drive; first-pulse charge 3.3 mA avg (den_hold 2); drive NOT ON FILE" to note 5, and to the FW requirement of M3. |
| L5 | LOW | design | no | `starlink_den_hold.md`, the calc note 5 cites, still gives the Pi-off bound as "SL_SW_EN at 0.44 V max (R1211 against the 93.6 uA pad bound)". The round 2 fix to sheet note 3(a) replaced that with 0.24 V, because unpowered pads source nothing (`rules.yaml` e9_source). The sheet and its calc now disagree. Further stale prose: `_shared.yaml` line 31 (SL_IMON) and `B04_ports.yaml` line 174 describe the sense chain without R1212 (pre-D-056), in addition to RISKS item 2. | `starlink_den_hold.md` line 34. `_shared.yaml` line 31. `B04_ports.yaml` line 174. | Calc owner updates line 34. The intent owner rewords lines 31 / 174 with item 2. No net change. |
| L6 | LOW | drawing | no | Two note figures are wrong. (a) Note 17 lists R1201, R1202, R1204, R1205, R1206 and R1211 as "standard thick film". R1212 (0603WAF1301T5E) and R1213 (0603WAF2202T5E) are standard thick film too and are missing from the list. (b) Note 9 gives "C1204 10 nF on the 1.02 k Thevenin: 10 us". The source resistance at SL_IMON, with IS a current source, is R1212 parallel (R1208 + R1207) = 1.30 parallel 5.70 = 1.06 k, so 10.6 us. 1.02 k is R1212 parallel R1208, which leaves out R1207. The 1 us limit is still met. | Export MPNs. Arithmetic: 1.3 x 5.7 / 7.0 = 1.059 k. | Correct both lines on the sheet. |
| L7 | LOW | drawing | no | The sheet never says that the dish is specified for 12 to 48 V DC, while VBAT_SYS runs 9.2 to 14.6 V and the "6.00 A bound" is defined at 10 V. It also does not say that firmware switches the dish off below 12.0 V on load (SPEC 1.5). A reviewer reading "VBAT_SYS 9.2 to 14.6 V -> dish" will ask why a 12 V minimum load is fed down to 9.2 V. | `starlink_direct.md` lines 11, 20, 86 ("Below 12.0 V the dish is outside its sheet"). SPEC.md line 22. The header and AT A GLANCE on the PDF are silent. | One line in the header or note 1: "dish rated 12 to 48 V; firmware cuts it below 12.0 V on load (SPEC 1.5); 10 V row is a bound (starlink_direct.md 2)". |
| L8 | LOW | design | yes | A local PWR_FLAG #FLG1701 sits on SL_DGND. It is not in `pwr_flag_needed`. | RISKS line 479 (item 1). | Owner accepts, or retype the symbol pin. |
| L9 | LOW | design | yes | Stale intent prose: B12 `status` ("IN and DEN are Pi GPIOs ... each with a 4.7 k pull-down"), the D1202 note's 2.4 mA, and `_shared.yaml` line 29 ("D-065: DEN tied to IN"). | RISKS line 480 (item 2). Re-read B12 lines 4 and 33, `_shared.yaml` line 29. All still unchanged. | The intent owner rewords them. |
| L10 | LOW | design | yes | Bench-dependent items are still open: the 25 uA out of DEN (ASSUMED), D1201 adequacy, the R1229 / C1211 values, the OUT-pin abs max (NOT FOUND), and the dish capacitance. | RISKS line 482 (item 4). Notes 3, 7, 10. | Bench B3 / B4. |
| L11 | LOW | design | yes | The pull-downs R1211 and R1213 give a parasitic ground path that can keep U1201 on after loss of device ground. | RISKS line 491 (item 12). | Owner accepts. |
| L12 | LOW | design | yes | The Value fields of D1201, D1204, JP1201, J1201 and TP1202 are prose and land in the BOM. | RISKS line 492 (item 13). Re-checked in my export. | D-entry, design-wide. |
| L13 | LOW | design | yes | The J1201 VH posts are tin, so 16.1's gold contacts are not met. | RISKS line 493 (item 14). | Owner accepts, or picks another header. |
| L14 | LOW | design | yes | There is no Starlink force-on (REL-009 not met for the dish). | RISKS line 494 (item 15). | Acceptance test: dish cold start after a Pi power cycle. |
| L15 | LOW | design | yes | D1204 is drawn with the Zener glyph. | RISKS line 495 (item 16). | Library change, if wanted. |
| L16 | LOW | design | yes | Halt state: the dish is OFF only with POWER_OFF_ON_HALT=1. GPIO12's state in WARM_STANDBY is NOT ON FILE. | RISKS line 499 (item 18). `grep POWER_OFF_ON_HALT` finds no Pi image checklist file. | The setting in a Pi image checklist, or measure GPIO12 in WARM_STANDBY. |
| L17 | LOW | design | yes | The CLS limits (tCLS 100 ms, nCLS_ACT 50 k at VS 14 V, TJ(0) 85 C) are not yet in a FW requirement. | RISKS line 500 (item 19). Note 4. | Carry into the M3 FW requirement. |
| L18 | LOW | design | yes | The hot-plug rule for J1201 is only PROPOSED on the sheet. No FIELD_SERVICE file exists in `state/`. | RISKS line 501 (item 20). | Owner adopts the field rule. |

Closed since round 2. I checked each on the PDF.
- r2 M2: note 3 now says "OFF STATE: SL_VIN = SL_OUT = 0 V; D1201, C1203, D1204, C1209 see NO voltage", and the cold read q3 is now correct.
- r2 L1: note 3(a) and AT A GLANCE give IN 0.24 V with the Pi off. 25 uA x 9.4 k = 0.235 V.
- r2 L3: note 4 carries tCLS / nCLS_ACT at VS 14 V, TJ(0) 85 C, p.35.

## Cold-read grades

| Q | Grade | Why / what on the drawing misled the reader |
|---|---|---|
| q1 what and I/O | correct | Every point matches the intent: the function, VBAT_SYS from sheet 15, SL_SW_EN = GPIO12 via J1001.7 (`B10_pi.yaml` line 153), and the DEN path D1205 / C1212 / R1213 / R1202. The same holds for SL_IMON to U465.6 / AIN2 (`B04_ports.yaml` lines 119, 174), PI_3V3 only at D1202, and J1201 pin 2 = SL_OUT, pin 1 = GND. TP list and TP1202 role are right too. |
| q2 power path | correct | VS on the EP numbered 15, C1202 / C1201 placement, 33 mohm, OUT pins and the JP1201 1.0 mohm link are right. Recomputed: Tj 98.7 / 111.3 / 121.5 C (33 mohm, 34.8 K/W, 70 C), JP1201 44.9 mW, 857 ohm, 0.2167, 26.9 mV/A, fault 0.817 V. The I2t and OCT bands are right. |
| q3 power-up, no firmware | correct | Off state SL_VIN = SL_OUT = 0 V, Pi-off 0.24 V and DEN 0.67 V, booting 0.61 V, the CLS steps and the latch reset are all right. The latch-reset hold is 40 to 100 ms; the reader wrote "more than 40 to 100 ms". POWER_OFF_ON_HALT matches note 1. The round 2 misreading is gone. |
| q4 protections | correct | OCT and its fallback, I2t curve 3 and its fallback, thermal shutdown, CLS, the fault reading, loss of ground, the RGND role, D1201 / D1204 / C1209 / C1203, D1202 + R1208, and the upstream parts all match the sheet and the datasheet. The reader's "soft-termination GCJ MLCCs" fits every cap except C1204 (Samsung CL05, standard termination), which the reader did not claim. |
| q5 three unusual things | correct | All of these match the intent and D-068: the EP on VBAT_SYS, the one-GPIO DEN peak hold with its margin risk, the JP1201 link with the dummy-load pads, the DNP snubber, SL_DGND with its local flag, the BAT54 in place of DZ1, and the VH header. |
| "unclear" list | not a drawing defect | All 14 items are open design items that the sheet itself marks OPEN / NOT ON FILE / PROPOSED. They are carried above as H1, H2, M1-M3, L10, L11, L13, L16 and L18, or the reader names them as documents absent from a PDF-only read. None comes from the drawing being ambiguous. |

## What I verified and found correct
- All 69 pins of the 30 refs are on their intent nets (own export, IDENTICAL). U1201 pin numbers and names match the datasheet text, p.7 / p.8. The diode pad-1 = cathode maps are right on all four diodes. J1201 and TP1202 pad nets are right. NC U1201.6 / .11 have notes that cite p.7 / p.8.
- Datasheet text read directly:
  - VDI(TH) 0.8 / 1.3 / 2.0 V and VDEN(HYS) 0.20 V min (p.19 / p.20).
  - IIN(H) -25 to -1 uA with DEN low, which is the latch pull-up (5.1 "Latched input"). R1211 + R1201 overrides it to 0.235 V, as the sheet says.
  - CLS entry by PWM and the auto transition at VDS < VDS(OLOFF) (p.31 / p.32).
  - IIS(FAULT) 4.4 to 10 mA, IIS(SAT) 4.4 to 15 mA.
- Recomputed:
  - IOCT 15.1 / 16.6 / 18.1 uA (with 1 % tolerance).
  - RI2t window 21.29 to 21.72 k.
  - IN booting 0.61 V (Thevenin 0.39 V / 4.17 k).
  - DEN 2.11 V.
  - Worst fault reading 4.4 mA x 848.6 ohm x 0.2133 = 0.796 V, still above 0.70 V.
  - C1209 14.6 %, D1201 VR 65 %, VH 63 / 75 / 84 % of 8.0 A.
  - R1206 0.35 V lift and 2.6 mW.
  - U1201 VS at 93 % of 28 V is PLAN exception 22.
- `TestPoint_2Pads_Pitch5.08mm_Drill1.3mm` exists in the KiCad 10 library. JP1201's footprint main pads are 1.8 x 3.4 mm with a 3.40 mm gap, as note 11 says.
- Drawing: SL_SW_EN enters at left with page ref 16, and SL_IMON leaves at right with ref 15. VBAT_SYS is at the top and GND symbols point down. U1201 is laid out like Fig. 54. The EP is labelled VS. DNP parts are crossed out and explained. The J1201 +/- marks and the lead map are present. In my 2000 px renders I found no overlapping text, no label on a foreign wire and no wire crossings.

## What I could not verify
- LCSC numbers and stock against live LCSC. I checked them against the intent only.
- Whether an anti-sulfur 1.30 k exists at LCSC (L1).
- RP1 GPIO drive strength, and VOH under load. GPIO12's state in WARM_STANDBY.
- The dish's input capacitance, its first-100 ms current, lead inductance and its behaviour below 12 V.
- The local copper temperature at D1201, R1207 and U1201. No placement exists yet.
- Resistor power derating curves for the UniOhm WAF and Yageo AF 0603 parts. Neither file is in `refs/datasheets`.
- OCT detection-to-off time. The datasheet gives no number.

## Checks of the checkers
- `netlist_diff.py` on seeded copies of my export:
  - D1201 pins 1 / 2 swapped: caught (MISSING 2, EXTRA 2, DIFFERENT).
  - J1201 pins swapped: caught (MOVED 2).
  - D1205 pins swapped: caught.
  - R1212 value changed to 1.50k: caught (VALUE 1).
- `fields_pads_check.py` on the same seeds:
  - D1201: caught ("pad 1 (K): on GND, intent SL_VIN").
  - J1201: caught.
  - D1205: caught.
  - The R1212 value change: PASS. The script does not compare values; netlist_diff covers that. Together the two scripts catch all four seeds.
- ERC: kicad-cli and Copper agree (0 / 5). My kicad-cli result set is identical to the stored `erc.json`.
- `intent_rules` R6 still does not count C1201 (L2). That is a hole in a checker: a capacitor whose second net is not a rail escapes the clamp-level count. I did not seed it.
- Side effect: Copper `render` rewrote PNGs in `kicad/dome-a-core/copper-out/render/`. No design file was touched. Scratch files under `out/tmp/critic/` were deleted.

## Scores
- Electrical correctness 8/10: every net, pin and diode map is right. The DEN margin (M2) and the CLS exit discrimination (M1) are unproven.
- Protection and safety 6/10: the trip, I2t, TVS and clamp are good. CLS-into-short coordination, the fallback, loss of ground, and three caps at 52 % of rating at the clamp are open.
- Thermal 5/10: U1201 is calculated. D1201 runaway is not excluded (H1). R1207 fault dissipation is not computed.
- Manufacturability 6/10: U1201 stock is 70, J1201 is hand-fit with tin posts, BOM Values are prose, and R1204's Value claims anti-sulfur.
- Testability and bring-up 6/10: there are TPs on IN, DEN, VIN, OUT and dummy-load pads. There is no pad on the sense line.
- Documentation and traceability 8/10: all five cold-read answers are correct. Two note figures are wrong, and one cited calc is stale.
- Schedule realism 2/10: Gate 3 / order (8 Dec) has passed, and schematic capture is still on sheet 17 of 18 on 9 Dec.
