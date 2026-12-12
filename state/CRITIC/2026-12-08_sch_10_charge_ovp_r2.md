NOT FIT for sheet sign-off (guide 4: "no open HIGH or CRITICAL"). CRITICAL 0, HIGH 2, MEDIUM 6, LOW 13 (21 findings: 14 carried from RISKS.md, 7 new). No wrong net or pin. Both HIGH items are carried design items, not drawing defects.

# Critic, schematic sheet 10_charge_ovp, round 2 (independent, artifacts only)

Scope: `kicad/dome-a-core/10_charge_ovp.kicad_sch` (commit d69c6aa) and `out/schematic/10_charge_ovp.pdf` (exported after the last save). Check outputs are in `out/sch/10_charge_ovp/`.

Checked against:
- `state/intent_netlist.yaml`, `state/intent/B01_charger.yaml`, `_shared.yaml`, `sheet_assignment.yaml`;
- `calcs/charge_ovp_barrier.md`; datasheet notes `lm7480.md` and `bsc070n10ls5.md`;
- the datasheet text files `lm7480-q1.txt`, `bsc070n10ls5.txt` and `yageo_rt_2004.txt`;
- SPEC, DECISIONS, RISKS and PLAN;
- mega prompt sections 7, 16 and 18; SCHEMATIC_GUIDE sections 3, 4 and 6; every rule in SCHEMATIC_BEST_PRACTICES.

## ERC and netlist diff (re-run by me, 9 Dec)

Commands:
- `kicad-cli sch erc --format json --severity-all --severity-exclusions` on the root;
- Copper `verify(erc)`;
- `kicad-cli sch export netlist --format kicadxml`;
- `scripts/netlist_diff.py state/intent <xml> --refs 10_charge_ovp`, with and without `--allow-unchecked-pads`;
- `out/sch/10_charge_ovp/fields_pads_check.py`.

kicad-cli and Copper agree: 3 errors and 3 warnings, identical to the stored `erc.json`. There are no exclusions in `dome-a-core.kicad_pro` and none in the sheet file.

| ERC item touching sheet 10 | Status |
|---|---|
| isolated_pin_label PK_A1 at (364.49, 83.82), sheet 10. kicad-cli files it under "/"; Copper files it under /10_charge_ovp/ | PENDING isolated_pin_label PK_A1 -> resolves on sheet 11 (`sheet_assignment.yaml` lines 444-445: `PK_A1: - 11_pack_a1`) |
| power_pin_not_driven GND. ERC reports it once per net, at #PWR101 on sheet 04; it covers U105.7 and the 10 GND symbols here | expected (single GND PWR_FLAG at J301.1, sheet 11: `sheet_assignment.yaml` lines 966-968) |
| power_pin_not_driven VBAT_SYS. Reported once per net, at #PWR629 on sheet 06; it covers the VBAT_SYS symbol at JP104.2 here | PENDING power_pin_not_driven VBAT_SYS -> resolves on sheet 15 (`sheet_assignment.yaml` lines 978-980: PWR_FLAG at R501.2) |
| PI_3V3 (sheet 06), I2C_A_SCL / SDA (sheet 06) | not this sheet |

Unexpected ERC items: **0**. The CHG_BUS flag sits where the plan puts it (lines 972-974). The CHG_OVP_MID flag is not in the plan (L2, carried).

Netlist diff:
- 20 parts and 50 pins on each side; 0 differences.
- Without the flag: "RESULT: INCOMPLETE" (D107, Q108 and Q109 pads not checked).
- The stored `netlist_diff.txt` says "IDENTICAL" because it was run with the flag (L8, carried).
- My own pin dump of the exported XML puts every pin of all 20 refs on its intent net.
- `fields_pads_check.py`: PASS.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | What settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | yes (RISKS sheet 10 r2 item 1) | U105 OUT (pin 9, CHG_BUS) is still exposed below its absolute minimum. The design declares that CHG_BUS goes to -1 to -2.2 V. D107 clamps at about 0.4 to 0.5 V. | `lm7480-q1.txt` lines 229-230 (p.4): OUT to GND is -0.3 V min while V(A) > 0, and V(A) min while V(A) ≤ 0 (that is 0 V at night). `_shared.yaml` line 9, CHG_BUS note: "-1 to -2.2 V for microseconds". Sheet note 7 marks it OPEN. | Re-derive the excursion for V7. If it remains, hold OUT at -0.3 V or above, or get TI's written allowance. |
| H2 | HIGH | design | yes (RISKS r2 item 10; PLAN exception 20) | In a shorted-Q101 fault the four 35 V output polymers sit at 126 to 149 % of rating behind a current source of up to 6 A until someone pulls the PV plug. | `charge_ovp_barrier.md` lines 42-48. PLAN line 65 says "[accept]", but DECISIONS line 477 and line 540 say D-046 is "agent's pick, not answered by Adi". | An owner ruling recorded in DECISIONS, or 63 V polymers. |
| M1 | MEDIUM | design | no (new) | In the most likely form of the shorted-Q101 fault, the barrier does not limit pack voltage below the LiFePO4 charge limit. It stops the string only at 15.98 to 17.01 V on CHG_LINK, which is 3.99 to 4.25 V per cell. Between the BMS and that point, nothing on the board stops overcharge. Sheet note 1 says "one part protects the four packs". PLAN says "a failed charger cannot put the panels on the packs". Both claims are false in this case. | (a) Calc lines 28-31 accept the case: "While the packs still accept current the fault does not raise CHG_BUS ... The barrier ends it when the packs are full". "Full" here means the trip voltage, not 14.6 V (SPEC line 15: 14.6 V; line 17: CV to 14.6 V). (b) Once the fault has happened, the barrier re-closes at dusk when the string falls past the 15.56 V release (OV↓ to HGATE↑ deglitch 2.95 us, `lm7480-q1.txt` line 461). U105 then restarts each dawn with EN tied to VS (R173): A POR is 2.6 V max (line 380). The charge pump gives 1.3 mA min into C147, so CAP UVLO (7.9 V max) is reached in about 0.6 ms [calc]. HGATE then closes Q109 while the string is still in the few-volt twilight range. From then on the packs clamp CHG_LINK, and the string pushes up to Isc into them all day with no voltage limit. Only a full-sun hot-plug (6 A into 138 uF, 0.043 V/us, 16 V in about 0.37 ms) trips the barrier before Q109 closes. (c) The A paths are enabled by REGN in hardware. Firmware can only spread the current. | Owner decision, recorded: either the pack BMS is the accepted overcharge layer for this fault (rewrite R-017, PLAN line 12, sheet note 1 and calc 2 to say so, and give the BMS OVP level from the pack datasheet), or the barrier must latch or the paths must open. Bench: emulate Q101 shorted with a slow-ramp, current-limited supply on CHG_LINK into an LFP pack. Record where Q109 closes, and the pack voltage at which the barrier or the BMS stops charging. |
| M2 | MEDIUM | design | yes (r2 item 2) | The CHG_BUS peak in the Q101 fault is not established. The calc gives 17.24 V. A hand estimate including the L101 current gives 18 to 19 V, above the 17.8 V minimum breakdown of the SMDJ16A. | Note 3; `charge_ovp_barrier.md` line 24. | SPICE run of the event, plus a pulse-energy check of the SMDJ16A. |
| M3 | MEDIUM | design | yes (r2 item 3) | Q108 / Q109 junction temperature at 7.64 A (0.67 W each) is not established. RthJA 50 K/W assumes 6 cm² of 70 um copper per device. The barrier is allotted about 140 mm² in total, in a 5.9 mm strip. | `bsc070n10ls5.md` line 75; calc line 39; DECISIONS line 546. Mega prompt 16.5 requires Tj ≥ 20 °C below max. | A thermal calc on the copper actually allotted, or reserve the copper. |
| M4 | MEDIUM | design | yes (r2 item 4) | R164 (OV ladder top) is not anti-sulfur. If it goes open, the barrier never trips, and no test pad on OV can show it. | Intent R164 sourcing: "anti-sulfur NOT claimed". | An anti-sulfur 0.1 % part, or an exception 21 entry, plus the bring-up trip test. |
| M5 | MEDIUM | design | yes (r2 item 5, extended) | R164 sees 48 V in the fault. Yageo RT0603 precision mode allows 25 V working and 50 V overload. **Extension:** precision mode is also rated only -10 to +85 °C, against the -40 °C minimum of mega prompt 16.1. The part number does not say which mode applies. | `yageo_rt_2004.txt` lines 170-186 (Table 3, p.4): "-10 °C to +85 °C for precision type", 25 V / 75 V working, 50 V / 150 V overload. 52 × 124/134 = 48.1 V [calc]. | Same fix as M4. A TNPW0603 0.1 % part settles voltage, temperature and sulfur together. |
| M6 | MEDIUM | design | yes (D-046 item 5; r1 M5) | A shorted Q109 removes the OV cut for all four packs. There is no second layer. | Note 7; calc 5. | Owner ruling. |
| L1 | LOW | design | yes (r2 item 6) | C148 / C149 run at 52 % of rating at 52 V, and C153 at 52 % at 26 V, against the 50 % rule. There is no DC-bias data, so the 0.1 uF and 54 nF minimums are met at nominal value only. | Note 5; mega prompt 16.1; best practice C20. | Put the GCJ DC-bias curves on file. |
| L2 | LOW | design | yes (r1 item 1) | The PWR_FLAG on the local net CHG_OVP_MID is not in `pwr_flag_needed`. Guide 3.3 says "pwr_flag nowhere else". Sheets 11 to 14 will hit the same case. | `sheet_assignment.yaml` lines 965-986; #FLG1002 at (190.5, 50.8). | Plan owner adds the LM74800 middle nodes. |
| L3 | LOW | design | yes (r1 item 6) | There is no test pad on CHG_OVP_MID, the gates or OV. Mega prompt 16.3 asks for one on every analog sense line. | Note 8. | Add pads, or record acceptance of the gap. |
| L4 | LOW | design | yes (r1 item 2) | Trip maximum: 17.01 V in the calc and on the sheet, but 17.02 V (release 15.57 V) in D-046 and the R164 intent note. | DECISIONS line 480; B01 line 347. | Align the texts. |
| L5 | LOW | design | yes (r1 item 9) | JP103 (level A) breaks D-026 in one direction, and TP112 is STOP. Neither has an owner ruling. | Note 10. | Owner ruling. |
| L6 | LOW | design | yes (r1 item 3) | The JP101 intent note still describes the U103 Kelvin shunt, but U103 has been removed. | B01 line 59. | Reword the note. |
| L7 | LOW | design | yes (sheet 05 r2 item 2) | The JP101 Value (netlist and BOM) still reads "8.44 A / 0.8". The D-068 ceiling is 7.64 A. | Netlist Value of JP101. | D-entry to correct the intent text. |
| L8 | LOW | design | yes (r2 item 8) | The stored `netlist_diff.txt` reads "IDENTICAL" only because it was run with `--allow-unchecked-pads`. No 20.2 audit is on file. | My re-run gives INCOMPLETE. | Reconcile guide 4 with the script. |
| L9 | LOW | design | yes (sheet 03 r4 M4) | TP111, TP112, TP113, TP115 and TP116 have `in_bom yes` and no LCSC number. | Netlist fields; sheet file `(in_bom yes)` on the TP instances. | Exclude them from the BOM, or rule. |
| L10 | LOW | design | no (new) | The TP112 Value, which goes to the BOM and netlist, quotes "3.03 A at the default ceiling, 8.44 A worst case with CHG_ICHG_HI high". The net CHG_ICHG_HI no longer exists; the only remaining occurrence is this text. The ceilings are now 2.30 / 6.17 / 7.64 A. | `grep -c CHG_ICHG_HI`: 1 in B01, 1 in intent_netlist, 0 elsewhere. Guide 6. | D-entry to correct the intent text. |
| L11 | LOW | design | no (new) | In fallback A or B (JP103 / JP104 fitted), CHG_BUS is live at night. Q109's body diode (S on CHG_BUS, D on MID) then powers VS, R173 holds EN high, and U105 runs all night. The draw is about 397 uA typ + 0.1 mA ladder + 0.6 mA R143, about 1.1 mA in total. The statement "R143 bleeds CHG_BUS to 0 V, dawn POR" is then false. Note 10 does not say this. | Netlist pins (Q109.1-3 CHG_BUS, 5-8 CHG_OVP_MID; R173 MID to EN). `lm7480.md` 5: Iq 397 uA at 12 V. 13 V / 22 k = 0.59 mA [calc]. | Add a line to note 10 and a fallback row to the idle budget. |
| L12 | LOW | drawing | no (new) | The FET glyphs show pin numbers only ("1", "5", "4"). The pin names S / D / G are hidden, and the body-diode arrow is too small to read at A3. Polarity can be read only from the caption. | Best practice A7. Render crop (150, 40)-(290, 80). | Show the S / D / G pin names, or put "S" / "D" text at the pins. |
| L13 | LOW | drawing | no (new) | The notes run to 2,415 words in 23 text items at 1.27 mm, across the whole lower half of the sheet. Guide 3.1 asks for a notes box at y 220-265. The six items of guide 3.6 are buried in risk narrative. The Reviewer field in the title block is blank (guide 3.7). The cold reader returned 14 "unclear" items, 12 of them open risks restated from the notes. | Text count from the sheet file; render. | Trim the notes to the guide 3.6 items plus OPEN-item IDs. Fill the Reviewer field at sign-off. |

## Cold-read grades (against SPEC, intent and DECISIONS)

| Q | Grade | Why; what on the drawing misled |
|---|---|---|
| q1 | correct | IN is CHG_BAT from sheet 06. OUT is CHG_BUS to R317 / R337 / R423 / R453 and U502 SENSE+ (`_shared.yaml` line 9). JP103 goes to PK_A1 and JP104 to VBAT_SYS, both DNP. TP111 and TP112 are right. |
| q2 | correct | Every pin and net matches my netlist dump. I recomputed the numbers: 7.64² × 7.0 mΩ × 1.65 = 0.67 W; 2 × 7.64 × 11.55 mΩ = 176 mV; JP101 58 mW; trip 16.50 V (15.98 to 17.01 V). The reader quoted the caption range and not the 15.96 to 17.03 V that includes the OV pin current (note 3). The caption is the prominent figure. |
| q3 | correct | It matches the intent and note 6. A fallback-mode night draw is not covered (L11); the drawing is silent on it. |
| q4 | correct | The list matches the intent. Misled by note 1, "protects the four packs": that is false in the dawn-clamped Q101 fault (M1). It took D107 as adequate. The OUT rating problem (H1) is visible only as "OPEN" in note 7. |
| q5 | correct | VSNS / VS / C on the middle node with the ladder on SW; EN tied to VS; the strip link; RTN floating. All right. |
| unclear (14 items) | unclear | Each is an honest open item, now visible on the sheet. CHG_BUS peak = M2; OUT -0.3 V = H1; Q109 single point = M6; polymers = H2; R164 rating = M5; derating = L1; Tj = M3; 17.01 vs 17.02 = L4; 8.44 A = L7; Isc / Voc ASSUMED = R-002; JP103 = L5; off-sheet parts = expected; D-017 event = H1; Reviewer blank = L13. Under guide 4, any "unclear" is a defect until the item closes. |

## What I verified and found correct
- U105 pin numbers and names 1 to 13 against Table 6-1 p.3. RTN (13) is a no-connect with a p.3 / p.32 note. The footprint pad 13 is SMD with no via.
- Every pin of the 20 refs is on its intent net (my own XML dump).
- Q108: S on CHG_LINK, D on MID. Q109: D on MID, S on CHG_BUS. This is TI's common drain. The body diodes oppose.
- D107: pads 1 and 2 are the anode (GND), pad 3 the cathode (CHG_BUS).
- JP103 and JP104 are DNP in both the sheet and the intent. Value, LCSC and MPN match the intent (fields_pads_check PASS).
- Trip and release from p.6: V(OVR) 1.195 / 1.231 / 1.267 V and V(OVF) 1.091 / 1.13 / 1.159 V, I(OV) 200 nA max (`lm7480-q1.txt` lines 348-364). The OV-to-HGATE delay is 3.98 / 5.4 us (line 455).
- U105 abs max at 52 V (lines 226-244): A and VS 70 V, EN 70 V, CAP to A 85 V, OUT to VS -65 V. All are inside rating in the fault.
- BSC070N10LS5 VGS ±20 V is on p.3 (txt line 94, page 3 block), as the Rating field says. Ciss 2700 pF max gives CCAP 54 nF min, and 0.1 uF meets that at nominal.
- ERC re-run: 0 unexpected items. Copper and kicad-cli agree.

## What I could not verify
- Pack BMS OVP level and response of the LF-H / BatterySpace packs (no datasheet note on file). M1 depends on it.
- U105 start-up time from VS rising to HGATE high. There is no table row; my 0.6 ms figure covers only the charge pump reaching CAP UVLO. Neither the HGATE source current into Q109's QG nor the REGN timing of the A paths at twilight is measured.
- PV twilight I-V of the actual string (ASSUMED figures, R-002).
- GCJ DC-bias capacitance; Q108 / Q109 Tj on the real copper; the D-017 excursion in V7.
- Which Yageo RT operating mode the RT0603BRD07124KL part number belongs to. The datasheet on file is the 2004 V.1 edition, and I have not checked whether it is current.

## Checks of the checkers
- Four faults seeded into copies of the exported XML:
  - (A) U105.9 moved to CHG_OVP_MID: netlist_diff DIFFERENT (MOVED U105.9); fields_pads FAIL.
  - (B) Q109 S and D swapped: netlist_diff DIFFERENT (2 MOVED); fields_pads FAIL (7).
  - (C) C153 LCSC changed: **netlist_diff IDENTICAL (missed)**; fields_pads FAIL (LCSC).
  - (D) D107 A and K swapped: netlist_diff DIFFERENT; fields_pads FAIL (3).
- Result: netlist_diff alone cannot see LCSC or MPN changes. The sheet-local fields_pads_check covers them, and it caught all four seeds.
- I re-ran ERC myself; the stored result agrees. The stored netlist_diff result differs from the strict run (L8).
- I did not seed the style checker this round. Round 1 seeded it, and the visibility rule was added since.

## Scores (out of 10)
- Electrical correctness 8: every net and pin is right. Ratings are open at OUT, R164 and the polymers.
- Protection and safety 4: OUT below its abs min; polymers over rating; single-layer OV; overcharge in the Q101 fault is left to the pack BMS (M1).
- Thermal 5: FET Tj rests on a copper area the board does not have.
- Manufacturability 7: parts are stocked and footprints are right. The floating EP island must survive layout. Bare TPs are in the BOM.
- Testability and bring-up 6: TP115 kill switch, TP113 and TP116, dummy-load pads. No pad on OV, MID or the gates.
- Documentation and traceability 6: notes and fields are traceable. Intent texts are stale (8.44 A, CHG_ICHG_HI, U103). The notes are too long.
- Schedule realism 2: Gate 2 (Dec 5) and Gate 3 plus order (Dec 8) have passed. Sheets 11 to 18 are not drawn, and 2 HIGH items on this sheet wait for owner rulings.
