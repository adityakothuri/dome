NOT FIT to close the D-082 dock critic items. Of the earlier findings, C1, H1 and H2 are only partly resolved and H3, M2 and M4 are not resolved. The netlist itself can go on to schematic capture: no topology change was made. Findings: 0 CRITICAL, 3 HIGH, 7 MEDIUM, 4 LOW.

# Critic round 2: dock-path calcs after D-082 (git diff 85a57c0..HEAD, HEAD 7673f93)

Reviewer: independent critic. I worked from the artifacts only and did not read PROGRESS.md. 6 Dec 2026. I fixed nothing. All runs were on a scratch copy (`git archive HEAD`) under out/tmp/critic, which is now deleted.

## Status of the previous report's findings (2026-12-06_D082_dock_pack.md)

| Prior | Status | Basis |
|---|---|---|
| C1 (nothing below 90 A on the wing side) | PARTLY | An in-wing 0251010 10 A fuse is chosen and its datasheet is on file. No calc row covers it. Opening is guaranteed only at 200 % or more. See M1. |
| H1 (110-135 % no-open band) | PARTLY | P1_PORT / P2_PORT are now typed at 12.6 A and a C2-band row exists. It FAILs and no owner has signed it. It is judged against the full rating, not the 80 % rule. See H1. |
| H2 (wing temperature gate software only, no NTC path) | PARTLY | NTC path defined: 2+ / 2- / 2 NTC (dock_carrier.json line 23), owner "yes" (DECISIONS D-082). The gate is still software only. Nothing on file shows the owner re-accepting that. See H3. |
| H3 (hung Pi 7.64 A into a wing) | NOT RESOLVED | The calcs now agree (C11-Pi FAIL at 7.64 A). There is no hardware bound and no signed exception. See H3. |
| H4 (thermal row over its own cross-check) | RESOLVED | The row is now the 135 % point (13.13 A). The verdict takes the RthJA cross-check. I seeded it and the seed was caught. |
| M1 (PCM figures missing) | MOSTLY | The PCM 5175 figures are transcribed and I checked them against refs/datasheets/batteryspace_pcm_5175.pdf. The wire option is still unrecorded (L4). The table's "16 A over-current" cell is still there (L1). |
| M2 (Maxnetic / carrier at 12.6 A) | NOT RESOLVED | The pin map went from 3 to 2 pins per pole. No one-pin-open check was done at 12.6 A. See H2. |
| M3 (F431 note not read) | RESOLVED | Agreement check added (protection_coordination.py lines 141-145). Seeds 1-3 are caught, and I re-ran them. |
| M4 (LF-H "7 A" record) | NOT RESOLVED | See M7. |
| L1 (stale calcs) | PARTLY | See M4. |
| L2 (RISKS band) | RESOLVED | RISKS 6 Dec now gives the dock band as 12.6 to 13.1 A. |
| L3 (labels) | NOT RESOLVED | thermal.py line 230 still has the "# 7 A" comment. The C2-n label still reads "(record)". |

## Findings

### H1. The dock header J401 / J431 carries the design current 12.59 A. That is 101 % of its full 12.5 A rating and 126 % of the 80 % rule. The C2-band row treats it as a fault, and no owner has signed the FAIL.
- Evidence: protection_coordination.md line 60, `C2-band ... 12.59 | 12.5 A full rating | FAIL`. trace_widths.md line 106 types P1_PORT at 12.59 A under the project's own V6f rule: "every net at what its sources and loads drive in operation, each load up to its own limiter". The copper therefore takes 12.59 A as a design current, while the connector row judges the same 12.59 A against 100 % instead of the 80 % rule of ground truth 16.1.
- The FAIL holds by only 0.09 A. If the Pi-buck limit estimate (5.84 A) drops by 0.1 A, the row flips to PASS, even though J401 would still be at 125 % of 10 A.
- DECISIONS D-082: the owner accepted "10 A, no selectivity" after being asked about the 7.4 A one-wing load. The only earlier acceptance of the C2-n band covered 10.3 to 10.7 A and is marked re-opened. Nothing on file accepts 12.59 A on J401.
- Why it matters: the dock header is a Mini-Fit HCS contact in a sealed box. Overloads cause contact heating and fretting in humid air.
- What would settle it: judge C2-band against the 80 % rule, as the copper rule does. Then either the owner signs the result, or the load sum gets capped in hardware for a dock (owner decision).

### H2. With 2 pins per pole, one open Maxnetic pin carries 175 % of its derated rating at 12.59 A. That is an estimated 59 K rise, against a +80 C connector body. Even the normal 7.4 A load is 103 %.
- Evidence: maxnetic_878_879.md computes 12.6 A only with both pins in contact (88 %). Here is the one-pin-open case. 12.59 / 7.2 = 175 %. 12.59 / 9 = 140 %. Rise scaled as I² from "9A @ 30˚ C Temp. Rise" gives (12.59/9)² x 30 = 59 K. In 45 to 60 C A-air (RISKS 6 Dec) that is 104 to 119 C, against "-55/+80° C" [calc].
- Mill-Max part table (https://www.mill-max.com/products/detail/list/878-XX-XXX-10-011101, read today): "Maximum Current = 9A @ 30˚ C Temp. Rise", "20% De-rated Maximum Current = 7.20A", "Current ratings are based on the pin tested in free air; the performance may be moderated when used in a connector." Four of the six pins carry current, so the single-pin free-air rise is optimistic.
- RISKS 6 Dec (dock connector) assesses one pin open at 7.4 A only. dock_carrier.json line 44 still has no current figure for the 12.6 A band.
- Why it matters: magnetic pogo contacts in dust and humidity are the likeliest part to lose a pin. With 2 pins per pole, one dirty pin pushes the other over its rating in normal dish operation.
- What would settle it: the enclosure re-checks at 12.6 A with one pin open, or the owner decides on a power-pin count, a dish cap when running on one wing alone, or both. The closed-box thermocouple test on the pod is already planned. Add the one-pin-open case to it.

### H3. A hung Pi charges one wing at up to 7.64 A, which is 116 % of the 6.6 A maximum. The only temperature gate for that wing runs on the same hung Pi.
- Evidence: protection_coordination.md line 104, C11-Pi: 7.64 vs 6.6 A, FAIL. ichg_hw_ceiling.md section 4: the bound is "until the 5 s kernel watchdog resets the Pi (... bench, R-020)". The wing NTC is read by U465 (ADS1115), which runs from PI_3V3, and the decision is made in Pi software (B04 nets P1_NTC_ADC). Product 266 charges only at 0 to 45 C (batteryspace_266.md).
- The calcs now agree: thermal, trace_widths and protection_coordination all read the 7.64 A maximum. The hazard is unchanged. The only bound is the Pi kernel watchdog, and that has not been bench-tested.
- What would settle it: bench R-020 (watchdog fires with the charge loop hung), or a hardware cap on the dock-line state, or an owner-signed exception that names the hung-Pi, no-temperature-gate case for product 266.

### M1. The in-wing 0251010 fuse closes C1 only in prose. No calc row covers it. Between 10 and 20 A its opening time is not guaranteed. The prospective short current is not on file.
- Evidence: refs/datasheets/littelfuse_251_253.pdf p.1 (pdftotext, checked today): 100 % "4 Hours, Min."; 200 % (10 A) "3 Seconds, Max."; no point in between. p.2: 125 V, "300 A @ 125VDC", 0.0072 ohm, 25.5 A²s. All match littelfuse_251_253.md.
- `grep 0251 state/calcs/*.py` finds no coordination or protection_coordination row.
- Fault power in the unguaranteed band, with source resistance 0.1 ohm ASSUMED: 15 A gives 15 x (13.2 - 1.5) = 175 W; 20 A gives 224 W [calc]. The board fuse F401 guarantees an opening from 13.1 A (in 120 s or less). The wing side is now guaranteed only from 20 A.
- The joint method is "a lap splice under heat-shrink", with the type unspecified (critic checklist 13d: "any splice"). Replacing the fuse needs a soldering iron (13d: "without tools beyond a screwdriver"). LCSC stock is 5 pcs (the note's own figure).
- What would settle it: a coordination row for the in-wing fuse. A bench short of a real pack through the fuse (peak current and opening time). A specified joint method. An owner decision on 13d.

### M2. The 110 % hold is still used as a cap in the rows the H1 fix did not touch. The bus residual-fault figure is understated by about 23 %.
- Evidence: trace_widths.py, `WING_SHARE = H25`, and the `BANK_NIGHT = 4 x FUSE_HOLD` rows. trace_widths.md line 46 gives the residual as "up to 44.1 A at night / 51.8 A in daylight". Under the premise the H1 fix adopted (no opening promised below 135 %), the night figure is 4 x 13.53 = 54.1 A, and 61.8 A with the charger at 7.64 A [calc].
- protection_coordination.md lines 53 and 54 (C2-45 / C2-70, "fault held at 110 %") still PASS at 10.70 / 10.29 A, so they contradict C2-band. PACK_NODE (b) for the docks still uses min(load, H25). It does not change the 12.6 A result, but the label is wrong.
- What would settle it: one basis, the 135 % point, applied to every "no opening promised" row, and the residual-risk text corrected before the owner signs it.

### M3. standing_v7 leaves out currents that the earlier budget counted. Its 1315 uA maximum is a lower bound, and PWR-010 fails at the maximum figures before these are added.
- Things it leaves out, with datasheet references:
  - (a) LM74700 CATHODE sink current: 1.7 typ / 2.0 to 2.2 µA max per controller (refs/datasheets/txt/lm74700-q1.txt lines 400-408). 8 controllers give 14 / 18 µA. The V6 budget had this row ("CATHODE pins", energy_v6.md, removed lines).
  - (b) The board's own buck U1001 is excluded in S1, even though it runs whenever the EN divider allows. Its IQ is 45 µA typ, non-switching (tps56837.txt line 292). No maximum is given.
  - (c) The FET IDSS uses the 25 C maximum, 10 µA. The same table gives 250 µA at TJ 125 C (ntmfs5c670nl.txt lines 79-81). The md says "Hot: NOT ON FILE"; in fact the 125 C endpoint is on file. With an 85 C board and 4 leak paths, the figure is tens to hundreds of µA [estimate, between endpoints].
  - (d) LM74700 I(Q) is specified at V(ANODE) = 12 V. At 14.6 V only the curve applies (Fig 7-2).
- In the "Charge-pair FETs" row, the leak path is the wrong FET. Q308 / Q408 have their body diodes forward from the pack into X_DC_MID. The blocking leak is Q307 / Q405 into the dead CHG_IN side. The count and magnitude come out the same.
- Seeded (scratch): a 100 k resistor plus a diode from VBAT_SYS to GND gives "state-dependent 1", but the headline stays at 827 / 1315 uA. energy_v6 reads only the headline. A current the script cannot classify is listed but not counted.
- PWR-010 ("whole board idle with Pi off < 1 mA") is at 1315 µA max before (a) to (d). RISKS 6 Dec records this honestly.
- What would settle it: add (a) to (c), state which definition of "Pi off" PWR-010 uses, and owner acceptance or a topology decision as RISKS lists.

### M4. Downstream artifacts are stale. The committed floorplan width table disagrees with its own generator, and the derating table still passes J401 at 7 A.
- `git diff HEAD -- state/calcs/bus_widths_v7.md`: the committed file says "Dock header to fuse: P1_PORT, P2_PORT | 11.1 | 2.7 mm". The regenerated file in the working tree says 12.6 A / 3.2 mm and adds the CHG_LINK and A*_DC_MID rows. The regenerated file is not committed.
- The floorplan layout_V19_D89.75.json lane PORT1 is typed `"amps": 12.0` (width 6.25 mm, so physically ample). It is below the 12.6 A figure, so a checker would flag it.
- derating.py line 228: J401 / J431 at an operating current of 7.0 A, against 12.5 A. derating.md is dated 2 Dec and was not re-run. Re-run on D-082 inputs, this row is 12.59 A, 126 % of the 80 % figure. This is the 20.4 derating deliverable.
- battery_side.py line 34 still has `I_CHG_STD, I_CHG_MAX = 1.32, 3.3` and the "7 A" PR-CU-R567 text. low_voltage.py reads its "Pack-to-bus drop at 7 A" line. That is valid for the A packs only.
- What would settle it: commit the regenerated bus_widths, then re-run derating.py and battery_side.py on the D-082 inputs.

### M5. The thermal cross-check models each FET alone on 650 mm². It also passes rows that the same file says break the 16.1 current rule.
- thermal.md line 49 (pack-node design case, 12.6 A): Dd 1.65 W, and in the same case Dc carries 7.64 A at 0.61 W (line 50). Both sit on P1_PK copper (netlist: Q403 / Q404 / Q408 sources on P1_PK). If they share one 650 mm² area: 70 + (1.65 + 0.61) x 41 = 163 C, against the 155 C limit [calc]. This depends on layout and is not modelled.
- Lines 47 and 49 show verdict "ok". Section 3 of the same file says 13.13 A is "109 % of the 12 A on one FET: over the 80 % rule" and 12.6 A is 105 %. The verdict column does not carry the 16.1 current rule.
- What would settle it: a cluster-level thermal row per pack node, or a layout thermal check, and a verdict that carries the current rule or an explicit exception.

### M6. The Maxnetic datasheet files in refs are not datasheets. The +80 C body rating that the H2 calculation and RISKS rely on is not on file.
- `ls -la refs/datasheets/ds_878* dss_87*`: five files of 49 bytes each, ASCII "Mill-Max website visitors may download datasheets". Only PR710 (7.2 A per pin) is real.
- maxnetic_878_879.md cites the +80 C to a Farnell URL. My fetch of it timed out. I confirmed 9 A / 7.2 A / 25 mohm on the Mill-Max part page. I did not confirm +80 C.
- Hard rule 1 requires a datasheet file with a page number.

### M7. The A-pack "7 A protection + 7 A polyswitch" record (prior M4) is unchanged and is still load-bearing.
- trace_widths.py keeps the 110 % hold for BATA1_P / BATA2_P "while their '7 A protection' record stands (critic M4: unverified)". protection_coordination C1-n, the C3 rows and section 4a rest on it. If the LF-H PCM is like the 5175, the H1 and C1 reasoning applies to the A packs, and BATA1_P at 11.1 A is under-typed against 12.59 A.
- What would settle it: the LF-H PCM sheet, or a bench trip test.

### L1. The notes contradict themselves in several places, and some labels are stale.
- F401 / F431 notes (intent_netlist.yaml lines 1958-1961 and 1975-1978): "the in-wing 0251010 10 A fuse protects the wing side", then "this fuse and the pack's own protection are the only over-current parts on the dock".
- batteryspace_266.md table: "Protection (PCM) ... **16 A** over-current" in the "Value used" column. The correction appears further down.
- protection_coordination.md line 55, C2-n: "wing pack protection (record)", case "normal: 16 A". A 16 A continuous rating is neither a protector nor a normal current.
- Line 58, C3-P1_PORT: protector column "the fuse hold for the pack share".
- trace_widths.md line 17: "V6f: as BATA1_P". P1_PORT is no longer typed as BATA1_P.
- energy_v6.py lines 23, 27, 333, 396 and 447: "PR-CU-R567".
- thermal.py line 230: comment "# 7 A".

### L2. Two tools give different values for the same dock-line charge ceiling.
- `intent_rules.py` (re-run): "R4 ICHG pin ceiling, any dock line high ... worst case 7.02 to 7.666 A".
- ichg_hw_ceiling.md, which every calc reads: 7.04 / 7.34 / 7.64 A.
- Both are under the 7.8 A window. C11-Pi uses the lower maximum.

### L3. The new seeds cover note consistency. They do not cover the C2-band row, the dock-lead rule, standing_v7, or the PCM trip level.
- Seed 5 ("40 A continuous", thermal) cannot fail as the code stands, because I_WING feeds no row, only f"{I_WING:g}" text.
- The 90 to 110 A trip is prose. No calc reads it. Changing it to "16 A" changes no output.

### L4. Which product-266 wire option is bought is still not recorded.
- batteryspace_266.md lists three options: 18 AWG / 14 AWG / 14 AWG with Anderson.
- The choice sets the reversed-wing peak current (reversed_pack_v6) and the fit at the carrier pads ("2 pads per pole for 16 AWG", dock_carrier.json line 43).

## What I verified and found correct
- Netlist edits: a structured YAML compare of HEAD against 85a57c0 (intent_netlist.yaml and B04_ports.yaml) shows exactly 6 changes per file: F401.note, F431.note, P1_PORT.i 11.1 to 12.6, P2_PORT.i 11.1 to 12.6, and the two net notes. No other block file, no rules.yaml and no KiCad file is in the diff. `intent_check.py --check`: "stored netlist: identical to a fresh build", PASS. intent_rules.py re-run: 33 failures, the same as the stored out/d082_fix/intent_rules2.txt. Raising `i` makes the check stricter, not looser, so it does not breach hard rule 3.
- Reproducibility: d062_calcs, standing_v7, energy_v6, charge_sense, low_voltage, trace_widths, protection_coordination and thermal, re-run on a clean HEAD copy, reproduce every committed .md byte for byte. The one exception is bus_widths_v7.md (M4). Totals: protection 59 rows, 30 / 18 / 11. Thermal 47 rows, only L1001 over. Standing 827.4 / 1314.7 uA.
- PCM 5175 transcription against the local PDF: OC 90 to 110 A; 3.90 ± 0.025 V; 2.3 ± 0.08 V; ≤ 50 mohm; 16 A continuous; S-8254; ≤ 20 µA per cell.
- Littelfuse 0251010 figures against the local PDF (see M1). 7.4 / 9.8 = 75.5 % and 7.4 / 7.35 = 101 % [recomputed].
- INA237 ZVBUS 0.8 / 1 / 1.2 Mohm and IB 2.5 nA max (ina237.txt line 251; ina237.md). LM74700 I(Q) 80 / 130 µA, I(EN) 3 / 5 µA, I(SHDN) 0.9 / 1.5 µA. LM7480 I(SHDN) 2.87 / 5 µA. BTG7016A IVS(SLEEP)_85 0.03 / 0.2 µA. SMDJ16A IR 2 µA at VR. TPS56837 IQ 45 µA. All checked against refs/datasheets/txt.
- standing_v7 resistor rows: R1023 into the 108.3 k divider gives 122.8 µA at 13.3 V. R142 with R159 (1.28 M) gives 10.39 µA [recomputed]. Every fitted part with a pin on a live net is classified (my independent listing matches). Every fitted resistor value parses, except R1701 / R1702 ("TBD"), which are not on live nets.
- Fuse points: 135 % = 13.53 A (25 C), 13.13 A (45 C), 12.62 A (70 C) [recomputed]. The thermal comment "the 45 C figure (the higher one)" is correct relative to 70 C.
- Dock-lead typing min(load sum 12.59, 13.53) = 12.59 A. The (a) term reads 7.64 A.

## What I could not verify
- Maxnetic connector body rating "+80° C" (Farnell copy timed out; local files are stubs).
- Pack internal resistance and prospective short current. S-8254 short-circuit threshold and delay.
- INA237 VBUS current when unpowered (only active and shutdown figures are given).
- FET IDSS between 25 and 125 C, LM74700 I(Q) above 12 V, and capacitor insulation resistance.
- Whether the Pi kernel watchdog fires in 5 s with the charge loop hung (R-020).
- Owner acceptance of the software-only wing temperature gate after the NTC decision.
- Whether the D-082 owner answers are in the owner's own words (still "relayed by dome-cad-bf").

## Checks of the checkers
- calc_seed_d082.py re-run on a scratch copy: 5 of 5 CAUGHT, and the clean tree is OK, matching out/d082_fix/calc_seed_d082.txt. Seed 3 ends on a clean STOP line, not a traceback. Seed 5 is weak (L3).
- My seed A: P1_PORT i set back to 11.1. trace_widths STOPs ("nets P1_PORT, P2_PORT carry one design current ... [11.1, 12.6]"). protection_coordination adds C3-P1_PORT FAIL. Caught.
- My seed B: thermal RthJA 41 changed to 60. The 13.13 A row becomes "cross-check OVER MAXIMUM (177 C on RthJA)" and the 12.6 A row "cross-check OVER LIMIT (169 C)". The new verdict path is live.
- standing_v7 seeds, 5 in total:
  - 100 k resistor bus to GND: +133 µA. Caught.
  - An unknown LDO on the bus: STOP. Caught.
  - 100 k resistor into the buck MODE pin: +121 µA. Counted.
  - A 100 k divider into the dead PI_3V3 rail: +42 µA. Counted, but the back-feed into PI_3V3 is not flagged.
  - 100 k resistor plus a diode to GND: listed as state-dependent, and the headline does not change (M3).

## Scores (out of 10)
- Electrical correctness: 6. The netlist is unchanged and consistent. The calcs reproduce. Dock-path FAILs are open: C2-band and C11-Pi.
- Protection and safety: 4. The in-wing fuse closes the gross C1 gap. The wing side has no guaranteed opening between 10 and 20 A, and the wing temperature gate dies with the Pi.
- Thermal: 5. The cross-check now gates the verdict. The Maxnetic one-pin-open case and FET clustering are not computed.
- Manufacturability: 6. No board change. The wing fuse splice and its 5 pcs of LCSC stock are open.
- Testability and bring-up: 5. The decisive items are bench-only and not yet planned as tests: PCM trip, wing fuse short, watchdog R-020, connector heat.
- Documentation and traceability: 5. Quotes are accurate. The Maxnetic refs are stub files, several notes contradict themselves, and bus_widths is committed stale.
- Schedule realism: 2. Gate 2 (5 Dec) has passed and the schematic file is 324 bytes (kicad/dome-a-core/dome-a-core.kicad_sch). DECISIONS line 283 projects Gate 3 for 14 to 16 Dec, against the 8 Dec order date.
