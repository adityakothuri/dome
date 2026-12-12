NOT FIT to send to the mentor as packaged today: 0 BLOCKER, 5 MAJOR, 10 MINOR, 4 PRESENTATION. The circuit on sheets 08 to 14 has no pin, polarity or threshold error that stops it working. The netlist/ERC pack handed over is stale for sheets 08/09, several sheet notes are stale, and five MAJOR safety/sourcing items have no owner ruling.

# Schematic audit B: sheets 08 to 14 (A-pack TS windows, charge OV barrier, A1/A2 pack ports, dock R/L)

Date 2026-12-10. Read-only. Scope: 08_charger_ts_a1, 09_charger_ts_a2, 10_charge_ovp, 11_pack_a1, 12_pack_a2, 13_dock_r, 14_dock_l, plus every net that leaves them.
Inputs used: `out/sch/d085/net.xml` (23:33, current; see P1), `out/sch/d085/erc.json`, `out/schematic/dome-a-core.pdf` (23:32:54, current), the `.kicad_sch` files, the board file (pads only, via Copper `pcb_read`), `state/datasheets/*.md`, `state/calcs/*.md`, DECISIONS through D-088, RISKS, requirements.json.

## Findings

### MAJOR

**M1. An empty dock is live whenever its enable line is high. PRT-004 (CRITICAL, "contacts dead when unmated") is met only by firmware.**
- Evidence:
  - Net P1_CHG_EN = J1001.1, Q115.G, R183, R429, R430.
  - The net P1_CHG_ENP holds only R430, U407.6 and TP407.
  - Nothing in hardware ties the enable to a wing being present. With EN high, U407 drives Q405 and Q408 on (lm7480-q1.md section 5 "Does it block both ways", p.16, p.17). J401.2 then sits at CHG_BUS (13.5 to 14.4 V) through F401.
  - Twin: J431 / P2_CHG_EN.
  - Sheet 13 and 14 note 4 says "empty dock not live (PRT-004)". That is true only with the line low.
  - Logged as RISKS.md line 390, MEDIUM, owner item open.
  - D-029 item 2 (owner) removed the port switches. It did not waive the dead-contact clause.
- Why it matters: J401 lands on the Maxnetic contacts on A's outer side wall. With no wing docked, a firmware bug or a stuck-high GPIO leaves bare pins at 14 V, limited only by the charger current and the 10 A fuse. In rain that means electrolytic corrosion of the contacts. A metal object across them is a short on the charger output.
- What would settle it: an owner ruling that accepts PRT-004 as firmware-only, recorded in DECISIONS. Or a hardware interlock, for example EN gated by the wing NTC being present. The sheet 13/14 wording should be corrected either way.

**M2. The wing NTC lines reach exposed external contacts with no ESD protection. PRT-013 (HIGH) and mega prompt 16.2 are not met.**
- Evidence:
  - P1_NTC = R416.2, R417.1, J402.1 only.
  - P1_NTC_RTN = R420.1, J402.2 only.
  - D402 (BAS21, K on P1_NTC_M) clamps only negative excursions, and only behind 4.7 k.
  - The NTC pair is carried on the dock's Maxnetic contacts: D-082 owner answer 1 gives the pin map 2+ / 2- / 2 NTC. Those contacts are bare on A's side wall when no wing is docked.
  - The sheet 13/14 notes themselves say "OPEN: ESD on J402 (PRT-013)".
- Why it matters: a hand or tool touching the bare dock discharges into P1_NTC. That node has no clamp to a rail and no capacitor at the connector: only 47 k to PI_3V3 and 4.7 k / 150 k on to U465 AIN0. A failed ADS1115 loses both wing temperature readings. Those readings are the only charge-temperature protection the wings have (calcs/wing_ntc.md 7, sheet 13 note 1).
- What would settle it: owner ruling, or a TVS on J402.1 / J402.2 and J432.1 / J432.2 sized for the Maxnetic exposure.

**M3. The A-pack NTC return (J101.2, J102.2) goes straight to GND. If that wire touches pack +, the pack is shorted through a 26 AWG wire and a 1 A GH contact, and F301 is not in the path.**
- Evidence:
  - Netlist: J101.2 = GND and J102.2 = GND.
  - By contrast, the wing input returns through R420 / R450, 2.2 k 1206 (sheet 13 note 9: "return on pack +: why a 1206").
  - The fault path is pack + → NTC return wire → J101.2 → board GND → J301.1 → pack −. F301 sits in the pack + lead (J301.3 → F301 → PK_A1), not in this loop.
  - RISKS.md line 305 says the return "carries fault current until F301 or the pack's 7 A protection opens". That is wrong: only the LF-H pack's own protection acts. Its record is a 7 A PCM / 7 A polyswitch (protection_coordination.md C1-n) and its thresholds are NOT ON FILE.
  - The J101 rating is 1 A at AWG 26 (sheet 08 note 12, jst_gh.txt line 6).
  - Owner ruling D-084 a: "return wire sleeved (harness rule)". That ruling was made on the RISKS wording.
- Why it matters: a 7 A polyswitch can hold about 7 A indefinitely. 26 AWG at 7 A inside a sealed box is an overheated, smoking wire next to the pack.
- What would settle it: put the corrected fault path back to the owner. Then either reconfirm sleeving, or add a series element in the return as on J402, with the window re-centred.

**M4. The NTC and pack headers can be cross-plugged. INT-004 (HIGH) and SPEC 1.3 ("plugging any harness into the wrong socket must be mechanically impossible") are not met.**
- Evidence:
  - J101, J102, J402 and J432 are all BM02B-GHS-TBT (C161690). J301 and J321 are both Molex 39-30-1040. J401 and J431 are both 39-30-1020 (netlist values).
  - Swapping a J101 and J102 lead, or a J301 and J321 power harness without its NTC lead, gates one pack's charge path on the other pack's temperature. Nothing detects it in hardware.
  - Logged as RISKS.md lines 323 and 401, MEDIUM, owner. No DECISIONS entry.
- Why it matters: the temperature cut is the only hardware charge-temperature protection for the A packs (PWR-006, CRITICAL). A harness swap defeats it silently.
- What would settle it: owner ruling: keyed or different-pin-count headers, or labelled harnesses that cannot reach the wrong socket plus a field-service rule.

**M5. The four fuse holders are not on the BOM. Each fuse line puts the blade fuse's LCSC number on a through-hole holder footprint.**
- Evidence:
  - F301, F321, F401 and F431: footprint `dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini` (4 THT pads, pcb_read). LCSC field C3661987, which is the 0891010.NXS fuse (fuses_lowprofile.md line 10). MPN field "Littelfuse 0891010.NXS in Keystone 3557-2 holder".
  - Holder: "Keystone 3557-2: NOT FOUND in the JLC lookup (hand-fitted ...; distributor stock not checked)" (fuses_lowprofile.md line 60).
  - Fit not established: "Keystone says the 3557-2 fits Littelfuse ... 897 series; the Littelfuse sheet ... names the part 0891 ... Fit must be checked with real parts" (fuses_lowprofile.md line 137).
  - RISKS lists "F431 holder no BOM line".
- Why it matters: order day is Sat 12 Dec (D-084). With no holder line, nobody buys the four holders. A JLC BOM/CPL export with C3661987 on a THT holder footprint is either wrong or gets rejected. Without holders there is no fuse, so no pack path can be closed.
- What would settle it: a separate BOM line for the holder (MPN, supplier, quantity 4 plus spares, hand-fit), confirmation that the holder fits the 0891 fuse, and the fuse kept as a loose item.

### MINOR

**m1. The PWR-006 cold-side worst case (0.10 C) is unproven. It assumes 4 µA of clamp leakage, taken from rows at 2 V and 25 C, but the zener sits at 3.5 to 3.8 V at the cold trip.**
- Evidence:
  - a_pack_temp_gate.md section 3: "clamp leakage 0 to 4 uA (... 25 C rows)", and "NOT ON FILE: zener leakage at 3.5 to 3.8 V".
  - The only IR row is 2.0 µA max at VR 2.0 V (bzt52c5v1.md, Diodes / JSCJ p.2). The fitted part's maker (hongjiacheng, C19077401) datasheet is NOT ON FILE.
  - Cold tap = 72.91 % × REGN 4.8 to 5.2 V = 3.50 to 3.79 V.
- My nodal recompute (both windows, both feedbacks, REGN 5 V, B3380), cold trip vs leakage at CHG_TS1:

| Leakage | Cold trip | Hot trip |
|---|---|---|
| 0 µA | 2.15 C | 42.87 C |
| 4 µA | 1.40 C | 42.30 C |
| 10 µA | 0.25 C | 41.45 C |
| 20 µA | -1.78 C | 40.01 C |

  These are nominal, before the other tolerance terms.
- Why it matters: lithium plating risk below 0 C. Low practical risk at a tropical site. Leakage moves the hot trip the safe way.
- What would settle it: a bench I-V of three loose D105 parts from the JLC lot at 3.5 to 3.8 V, at 0 C and 25 C.

**m2. Sheet 11/12 note 4 says whether U304 / U324 turn on in the 5 to 17 ms power-up release window "is not shown (EN-to-gate time not on file)". It is on file, and the answer is yes.**
- Evidence: lm7480-q1.md section 5 Switching, p.6: DGATE turn-on delay from EN/UVLO rising 98 / 175 / 270 µs. 270 µs is well under 5 ms.
- Consequence: a cold, hot or NTC-unplugged A pack takes a charge pulse of up to about 17 ms at every REGN start, up to 6 per hour (sheet 08 note 6). The energy is small.
- The same note 4 quotes the old D-050 window "0.9 to 44.6 C". D-085 makes it 2.2 / 42.9 C nominal, 0.1 / 44.8 C worst.

**m3. Reversed pack or wing: these parts are taken outside their ratings.**
- U304, U324, U407 and U437 have pin 9 (OUT) directly on the pack node. A reversed pack holds that node at minus the forward drop of D306 / D326 / D401 / D431 against the -0.3 V abs min (lm7480-q1.md section 3; reversed_pack_v6.md line 81, "UNVERIFIED whether the pin survives").
- U502 sees 1255 mV differential against a 500 mV abs max (charge_sense.md row "reversed A pack").
- The owner accepted "a reversed pack blows its fuse" (D-029 items 2 and 3) and PLAN exception 5 lists the damage. The mentor will ask why OUT, not A, faces the pack: lm7480-q1.md section 3 "Orientation Y ... does not survive".
- No action asked. It is listed so the reviewer is not surprised.

**m4. The LM74800 0.1 µF minimums are met at nominal value only.**
- Parts: C308 / C311 / C312, C328 / C331 / C332, C412 / C415 / C416, C442 / C445 / C446 and C153 (0603 50 V X7R at about 14.6 V).
- Minimum: lm7480-q1.md section 4, p.4, 0.1 µF minimum.
- A 10 % part is 0.09 µF before DC bias. GCJ DC-bias data NOT ON FILE.
- Logged OPEN on sheets 11 to 14.

**m5. Kelvin sensing is not enforced by the netlist.**
- All four PAC1954 SENSE+ pins (U502.8, .10, .11, .13) are on the single net CHG_BUS (netlist).
- Nothing stops the router from taking SENSE1+ off CHG_BUS at a point other than R317's pad.
- 1 mΩ of shared copper at 7.6 A is 7.6 mV, about 20 % of the 38 mV signal (charge_sense.md row 7.80 A, 39 mV).
- Settle: check on the routed board that each SENSE pair leaves its own shunt pads. Net-ties would make this enforceable.

**m6. J301 / J321 are rated below the fuse's holding current, and no owner ruling was found.**
- Contact: 9.5 A (HCS 18 AWG, 4 circuits).
- F301 / F321 hold 10.70 A at 45 C and 10.29 A at 70 C.
- protection_coordination.md C1-45 / C1-70 is a FAIL "for the owner". D-083 rules on J401 / J431 only.

**m7. One part in the shared threshold string can remove both A packs' temperature cuts.**
- An open R147 removes both cuts of both A packs. A shorted R146 removes both cold cuts. A shorted R148 or C145 removes both hot cuts.
- Nothing detects it except the bring-up window check (sheet 08 note 9, RISKS sheet 08 item 3).
- This is a single point of failure on a CRITICAL requirement (mega prompt 7 item 13c).

**m8. On the board, the TS lead clamps sit far from their connector.**
- D105 is at (192.25, 31.45) mm and D106 at (195.57, 40.69) mm. J101 is at (85.93, 98.45) mm (pcb_read).
- D-088 mentions a 70 mm CHG_TS_LEAD run on In2.
- An ESD hit at J101 travels the whole unclamped run first. This is a layout item, outside the schematic scope; flagged for the layout reviewer.

**m9. Dd FETs Q403 / Q404 (and twins) reach 109 % of their 12 A rating at F401's 135 % point (13.13 A) with one drive open.**
- Sheet 13 note 7: "OPEN, no owner ruling (D-083 does not cover it)".
- Fault band only.

**m10. A wing NTC lead shorted to wing + while the Pi is off back-feeds the Pi's rail and an unpowered ADC.**
- PI_3V3 takes 0.24 mA through R416 / R446.
- U465 AIN0 / AIN1 sees 2.57 V with VDD = 0, against VDD + 0.3 V abs max (ads1115.md p.4). The current is limited by about 27 k.
- Logged OPEN on sheets 13 / 14.

### PRESENTATION

**P1. The netlist and ERC named in the brief (`out/sch/whole/`, 23:13) are stale for sheets 08 / 09.**
- They predate the D-085 value edits saved at 23:32.
- whole/net.xml has R141 / R149 = 0R and R146 / R147 / R148 = 26.7 k / 37.4 k / 34.8 k. The schematic, the board and d085/net.xml have 2.2 k and 16.2 k / 16.9 k / 26.7 k.
- Connectivity is identical: a node-by-node diff of the two netlists is empty.
- A mentor given `out/sch/whole/` would review the old TS window. Send `out/sch/d085/` or re-export.

**P2. Stale text on the sheets.**
- Sheet 08 note 12: "sheet 11 is not drawn yet".
- Sheet 09 note 12: "sheet 12 is not drawn yet".
- Sheet 10: "PK_A1 to sheet 11 (not drawn yet)".
- Sheet 11 / 12 note 4: window "0.9 to 44.6 C" (see m2).
- Sheet 13 / 14 note 4: "empty dock not live (PRT-004)" (see M1).
- Sheet 08 title block is dated 2026-12-08, although the sheet changed on 9 Dec (D-085).

**P3. Note density and internal references.**
- Each sheet carries 2,100 to 3,300 words of notes.
- The notes lean on private shorthand: "AG 2", "LM8 p.5", "RISKS sheet 08 round 2 item 5", "critic r1 H2", "PLAN exception 21".
- Printed OPEN items: sheet 10: 1, 11: 4, 12: 5, 13: 11, 14: 11. "NOT ON FILE" appears 6 times on sheet 08.
- A mentor without `state/` cannot resolve these. Ship a one-page open-items list with the PDF.

**P4. PWR_FLAG symbols sit on FET middle nodes and pack nodes, which suppresses the ERC check on the LM74800 VS pin.**
- Examples: A1_DC_MID at the Q307 drain, P2_PK at F431.2, P2_DC_MID (RISKS C4).
- A reviewer will read these flags as hiding an ERC error. Each one needs a one-line reason on the sheet.

## What I verified and found correct
- **LM74800, U105 / U304 / U324 / U407 / U437:** every pin net against lm7480-q1.md Table 6-1 (p.3).
  - DGATE to the Q1 gate (source on A); HGATE to the Q2 gate (source on OUT).
  - C, VS, VSNS and SW on the middle node for the pack paths (p.3 rule). U105 SW is the OV ladder top.
  - OV to GND on the pack paths. Pad 13 (RTN) unconnected in the netlist and on the board (p.3, p.32).
  - CAP capacitor CAP to VS: 0.1 µF, at least 10 × Ciss of both FETs.
- **LM74700 DBV, U302 / U303 / U322 / U323 / U405 / U406 / U435 / U436:** pins 1 to 6 against lm74700-q1.md 2b (p.3).
  - VCAP 0.47 µF to ANODE, at least 10 × Ciss (14 nF).
  - ANODE 0.22 µF (≥ 22 nF required); CATHODE 0.1 µF.
  - EN to ANODE through 10 k (floating EN = off, p.15).
- **TLV7022, U102 / U104:** pins 1 to 8 against tlv7022.md 2 (p.4), on the netlist and on the U104 board pads. Open-drain wire-OR. Abs max 7 V on inputs, outputs and VCC, against REGN 5.2 V max (bq25756.md 5.9).
- **Window polarity:** cold = OUTA low when INA- (node) > INA+; hot = OUTB low when INB+ (node) < INB-. Hysteresis to the non-inverting inputs. An open lead reads cold and a shorted lead reads hot, both fail-safe.
- **TS trips recomputed** with my own nodal model (both windows, shared string, both 6.8 M feedbacks, both pull-ups):
  - B3380: 2.15 / 3.20 / 42.87 / 41.76 C.
  - B3435: 2.49 / 3.52 / 42.57 / 41.48 C.
  - Taps 72.99 % / 44.70 % loaded. This matches a_pack_temp_gate.md section 2 to 0.01 C.
  - With 4 µA leakage my model shifts the cold trip by 0.75 C; the calc lists 0.78 C.
- **OV barrier recomputed:**
  - R164 124 k / R165 10.0 k at 0.1 % gives a trip of 15.98 / 16.50 / 17.01 V and a release of 14.59 to 15.53 V (VOVR / VOVF from lm7480-q1.md p.5). Matches D-046.
  - Release minimum 14.59 V is above the 14.31 V absorb maximum. Trip maximum 17.01 V is under the SMDJ16A VBR minimum of 17.8 V (tvs_bat_smdj16a.md).
- **FET orientation, all 22 power FETs in scope:**
  - Pack and dock discharge pairs: source on the pack node, drain on BAT_BANK (body diode from pack to bank).
  - Charge pairs: common drain, Q1 source on CHG_IN, Q2 source on the pack node.
  - OV barrier: Q108 source on CHG_LINK, Q109 source on CHG_BUS.
  - NTMFS pin 5 and BSC070 pins 5 to 8 are the drain pads on the board footprints.
- **Diode polarity:**
  - D306 / D326 / D401 / D431: K on the pack node.
  - D105 / D108: K on TS node (SOD-123 pad 1).
  - D106 / D109 BAT54HT1G: pad 1 = K (bat54ht1g.md STYLE 1).
  - D402 / D432 BAS21: 1 = A on GND, 3 = K (bas21.md p.2).
  - D107 FSV12100V: pads 1 and 2 = A on GND, large pad 3 = K on CHG_BUS (fsv12100v.md p.1, board pads).
- **Cross-sheet landings:**
  - U502 SENSE1± to A1 (pins 11 / 12), 2± to A2 (13 / 14), 3± to P1 (8 / 7), 4± to P2 (10 / 9), per pac1954.md.
  - U465 AIN0 (pin 4) = P1_NTC_ADC and AIN1 (pin 5) = P2_NTC_ADC, per ads1115.md.
  - J1001.1 / .6 = P1 / P2_CHG_EN = GPIO17 / GPIO27 (gpio_map.md).
  - A1 / A2_CHG_EN go to R185 / R186 (1 M to the Q112 / Q113 gates).
  - CHG_REGN = U101.24 (bq25756.md pin 24).
  - CHG_BAT = the sheet 06 charger output.
- **Twins:**
  - 11 vs 12 and 13 vs 14 are identical part for part, value, MPN, LCSC and pin net (scripted comparison); only net names differ.
  - 08 vs 09: the only differences are the shared string (R146 / R147 / R148, C144 / C145 on 08) and R120 = R145 + R154 (226 k vs 226.2 k). Both are explained in sheet 09 note 9.
- **Defined states:**
  - Dock EN is held low by 2.7 k: 0.236 V against V(ENF) 0.3 V minimum.
  - A-path EN is 0 V with REGN off.
  - LM74700 EN tied to ANODE.
  - An unplugged J101 / J102 reads cold.
  - An unplugged J402 reads 464 mV, the "no NTC" level.
  - An empty A header is dead.
- **ERC:** d085/erc.json shows 0 errors and 1 warning (U502.15 on sheet 15, outside this scope, D-085 item 4).
- **Resistor value vs MPN code:** every resistor on these sheets agrees. R430 / R460 are marked "1 %" but the TNPW...BEEA part is 0.1 %; this is harmless.

## What I could not verify
- LCSC numbers against the live LCSC/JLC pages: not opened today. The MPN to value consistency was checked from the codes only.
- The hongjiacheng BZT52C5V1 (C19077401) datasheet, pin order and leakage (m1).
- The real Ciss-based CAP sizing at temperature, and the DC-bias capacitance of the GCJ 0.1 µF parts at 14.6 V (m4).
- Q108 / Q109 / Q305 to Q308 junction temperatures on the routed copper (sheet 10 note: "Tj NOT ESTABLISHED").
- The LF-H pack PCM thresholds, which M3 and m6 depend on (NOT ON FILE).
- Whether the Keystone 3557-2 holder accepts the 0891 fuse (M5).
- Kelvin routing of the four shunts on the board (m5). The board was not reviewed beyond pad nets and positions.
- Inrush when a discharged wing is docked onto a live dock path: peak current through R423 against the PAC1954 500 mV differential limit. Not computed. It depends on the pack's internal resistance, which is not on file.

## Checks of the checkers
- **Seeded faults:** I built five faulted copies of the current netlist and ran `scripts/netlist_diff.py state/intent <copy> --brief` on each:
  1. U304 pins 2 and 9 swapped (A and OUT).
  2. Q307 gate and drain swapped.
  3. D105 reversed.
  4. U104 INA- and INA+ swapped.
  5. R146 value changed from 16.2 k to 16.9 k.

  All five were reported as RESULT: DIFFERENT, as MOVED, EXTRA/MISSING or VALUE entries. The checker can fail.
- **What the checker cannot catch:** it compares against the intent only. An error written into the intent passes. It checks pad order for 18 of 74 function-named parts; 56 are "NOT CHECKED". For the parts in this scope I checked pad nets on the board myself (U105, U304, U302, U104, Q307, Q108, D105, D106, D107, D402, J301, J101, F301).
- **Re-run calculations:** I re-ran the TS window and the OV ladder by hand and script, independent of `ts_lead_protection.py` and `d046_calcs.py`. Results match (see above).
- **Shared scratch folder:** another session was writing to `out/tmp/critic/` (`parse.py` and `n.pkl` were overwritten under me). I moved my work to `out/tmp/critic/auditB/` and re-parsed. The findings use only my own parse of d085/net.xml.

## Scores
- **Electrical correctness: 8/10.** Pins, polarities, FET orientation and both threshold sets check out; m1 and m4 are open margins.
- **Protection and safety: 5/10.** The empty dock is live (M1), the exposed NTC pins have no ESD (M2), the return wire has no protection (M3), there is no keying (M4), and reversed-pack overstress is accepted (m3).
- **Thermal: 6/10.** The figures on the sheets are plausible; the FET Tj on real copper is not established, and the Dd FETs are at 109 % in the fault band.
- **Manufacturability: 5/10.** No holder BOM line (M5), the Mini-Fit headers are hand-fit, and the fuse/holder fit is unresolved.
- **Testability and bring-up: 7/10.** Every enable has a pad and the expected values are written down; there is no GND, middle-node or gate pad, and the bench window check is the only check on the string.
- **Documentation and traceability: 5/10.** The netlist pack is stale (P1), sheet text is stale (P2), the sheets are dense with private references (P3), and requirements.json marks no requirement as passing.
- **Schedule realism: 4/10.** The order is two days away. M1 to M5 need owner rulings or a sourcing action, and the board still showed 158 unrouted connections at the time of reading.
