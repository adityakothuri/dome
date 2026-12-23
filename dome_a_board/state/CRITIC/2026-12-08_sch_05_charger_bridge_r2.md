NOT FIT for sheet sign-off (SCHEMATIC_GUIDE 4: "no open HIGH or CRITICAL"; carried H1 is still open with no DECISIONS ruling). Findings: CRITICAL 0, HIGH 1 (carried), MEDIUM 6 (3 new, 3 carried), LOW 13 (5 new, 8 carried). The drawing itself has no wrong pin, net, pad or value. The new drawing-scope items are MEDIUM and LOW.

# Critic, sheet 05_charger_bridge, round 2 (8 Dec 2026)

Scope: `kicad/dome-a-core/05_charger_bridge.kicad_sch` (saved 15:09:31), `out/schematic/05_charger_bridge.pdf` (exported 15:10:51, after the save, so it is the current drawing), the 40 refs of `state/schematic/sheet_assignment.yaml` for this sheet. Checked against `state/intent/B01_charger.yaml`, `state/datasheets/*.md`, `refs/datasheets/bq25756.pdf` / `txt`, `state/calcs/`, `state/PLAN.md`, `state/DECISIONS.md` (up to D-083), mega prompt sections 7, 8, 16 and 18, SCHEMATIC_GUIDE sections 3, 4 and 6, and SCHEMATIC_BEST_PRACTICES rules 1 to 24. I worked from artifacts only. I did not read PROGRESS narrative or the author's reasoning.

Expected interim items, counted as expected: the U101 `missing_unit` warning (unit C), `power_pin_not_driven` on GND (flag due at J301.1, sheet 11), and the 18 netlist-diff MISSING lines for U101 unit-C pins. I found no unexpected ERC or diff item.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | yes (RISKS sheet 05 r2 item 1, r1 item 5, R-016) | During a PV surge the switch-node semiconductors are over the project's derating rule, and U101 SW1 has no margin. Q101 / Q102 / D101 / D102 / DNP D103 see 87.1 V at the clamp, which is 87 % of 100 V (rule 80 %, 1.25 x). U101 SW1 / SW2 are 85 V absolute maximum. ACOV stops switching only after its 100 us enter deglitch. No DECISIONS entry since round 1: D-083 does not touch it, and PLAN exception 19 still names capacitors and the VAC pins only. | bq25756.txt lines 336-338 (p.6: SW1, SW2 85 V); line 919 (tACOV_DGL 100 us); PLAN.md exception 19 ("D201 + D204 hold the charger under 85 V up to about 98 A (25 C) / 77 A (85 C)"); sheet note 3 now states the gap correctly. | Owner ruling in DECISIONS: extend exception 19 to name these parts with a current ceiling and a ringing allowance, or change the parts or the clamp. Bench item (BRINGUP line 28) measures ringing only. It cannot settle the surge case. |
| M1 | MEDIUM | drawing (+ tooling) | no | The part text the reader sees is not checked by any gate. The visible lines ("2.2 uF 100 V X7R", "1210, soft term.") are the free-text fields `Spec` / `Spec2`. The checked `Value` field is hidden. I seeded all eight input caps to "4.7 uF 25 V X7R" and nothing flagged it. C118 / C119 already show "50 V" while their own Value and Rating fields say 25 V, so a BOM exported from KiCad prints 25 V and the drawing prints 50 V. | My seed a (net.xml copy): netlist_diff 18 differences (unchanged), fields_pads_check PASS. My seed on a .kicad_sch copy: sch_style_check PASS (FIELDS 0). Seed b (C108 Rating 100 V -> 10 V): both PASS. Netlist C118: `value 100 nF 10% 25 V`, `Rating 25 V`, `Spec 100 nF 50 V X7R`. | Generate Spec / Spec2 from the intent in sch_gen and fail on any difference, or show Value and Rating instead of a free-text field. Settle C118 / C119 with the owed D-entry (carried L5), so Value, Rating and the displayed text agree. |
| M2 | MEDIUM | design | no | With REGN off (night), nobody has analysed whether a positive PV surge on CHG_VIN lifts the Q101 gate through Cgd. If Q101 conducts, surge current runs CHG_VIN -> SW1 -> L101 -> SW2 -> Q104 body diode -> CHG_OUT, into the battery TVS. Q101 would then be in linear mode with no SOA check. The datasheet does not say whether the unpowered HIDRV1 driver holds the gate. No gate-source resistor is fitted, and even 100 k would not hold the gate at these dV/dt. This is the same class as RISKS sheet 03 M1 (Q201). | bsc070n10ls5.md lines 39, 46, 49: VGS(th) 1.1 V min, Ciss 2.1 / 2.7 nF, Qgd 6 / 8 nC. My estimate: about 6 nC / 2.1 nF = 2.9 V with the source held. With SW1 floating on Q102 Coss 340 pF, about half of that, 1.5 V, still over 1.1 V. bq25756.md line 250: REGN is enabled only with VAC valid and charging enabled. | A transient simulation, or a bench surge on an unpowered board with a probe on Q101 VGS. Ask TI (E2E) about the HIDRV state when unpowered. Then an owner decision: accept, add a low-value gate clamp, or rely on the TVS. |
| M3 | MEDIUM | drawing | no | The notes are 2,150 words of 1.27 mm text over about 45 % of the A3 sheet. They mix circuit facts with project-process state ("D-entry owed, RISKS item 2", "OPEN, owner ruling", "D-066 L1; bench REGN check, R-016") that will be stale on the issued PDF. The cold reader listed the text size, and wiring read "partly from the notes rather than from the graphics", as unclear. Mega prompt 18.4 makes that a defect. | `pdftotext` word count 2150; 680 text items at 1.27 mm, 3 at 1.016 mm; cold-read unclear item 8. | Cut each note to purpose, equation with numbers, datasheet page and decision ID. Replace the open-item narrative with one line per item ("open: RISKS sheet 05 item n"). Re-run the cold read with a new subagent. |
| M4 | MEDIUM | design | yes (RISKS sheet 05 r2 item 3, r1 item 4) | The L101 saturation margin at L -20 % is about 10 % against a typical, 25 C Isat with no temperature curve on file. Irms is 81 % at the 8 A row (78 % at 7.64 A). | Note 4 arithmetic re-checked: 14.6 x (1 - 14.6/53.45) / (212e3 x 8e-6) = 6.26 A p-p; peak 10.77 A at 7.64 A; x 1.25 = 13.5 A against 15.5 A. | Re-run calc 6 with L min and a hot Isat, or owner acceptance. Bench item at BRINGUP line 32. |
| M5 | MEDIUM | design | yes (RISKS sheet 05 r2 item 4) | The GCJ32DR72A225KA01L DC-bias curve is not on file (a Taiyo proxy is used). The split of the 3.82 A rms input ripple between the ceramics and the polymers, and the per-part ripple rating, are not calculated. | Sheet note 5; C111 intent note. | Murata curve plus a ripple-split calc in calcs/pv_mlcc_d063.md. The bench C-V item is at BRINGUP line 34. |
| M6 | MEDIUM | design (tooling) | yes (RISKS sheet 05 r2 item 5; sheet 03 M2 / H4) | `scripts/netlist_diff.py`, the GUIDE 4 gate, still does not compare LCSC, MPN or footprint. It skips pad order for Q101 to Q104 and D104 ("5 NOT CHECKED"). It prints "RESULT: DIFFERENT" in the normal interim state, so a real fault shows only as a changed count (18 -> 19). Only the per-sheet `fields_pads_check.py` covers the gap. | My re-run equals the stored `netlist_diff.txt`. Seeds e (D104 DNP removed) and f (C118 value) are caught only as "differences: 19" under the same DIFFERENT result. | Fold fields_pads_check into netlist_diff with an expected-missing-unit option, or correct the guide's claim. |
| L1 | LOW | drawing | no | Note 6 says "BTST - SW is about 5 V running". The worst case is about 4.3 V. RDS(on) 8.5 mohm (and the thermal rows built on it) is specified at VGS 4.5 V, and the driver on-resistance at 5 V. | REGN 4.8 V min (bq25756.md line 246); R127 drop 2 x 20 nC x 288 kHz x 10 ohm = 0.115 V; PMEG VF about 0.42 V at 10 mA (pmeg10010elr.md line 64): 4.8 - 0.115 - 0.42 = 4.27 V. bsc070n10ls5.md line 41 (4.5 V); bq25756.txt line 812 (RHIDRV1_ON at VBTST1 - VSW1 = 5 V); bsc070n10ls5.md concern 4. | State "about 4.3 to 4.6 V" in note 6. Add a margin line for Q101 RDS(on) below 4.5 V (Diagram 8 read, or bench). |
| L2 | LOW | drawing | no | Best practice 11: the sheet gives no loss or temperature for Q103, the switching FET in boost mode (D-072). thermal.md uses EVM numbering (its "Q3" is the boost high side and "Q4" the boost low side), which is the opposite of the sheet and the intent. A reader who follows the note 3 citation finds the wrong Q. | thermal.md section 1, boost rows ("Q4 ... boost low side, switching 0.60 / 1.12 W, 89 / 97 C"); intent header lines 13-19 (datasheet names). | Add a Q103 boost row to note 3. Add a naming key to thermal.md, or rename its rows. |
| L3 | LOW | drawing | no | Best practice 9: two part numbers for a 0 ohm link (R128 0805 C17477; R129 to R134 0603 C21189) with no stated reason. | Netlist fields. | One line in note 2 saying why R128 is 0805, or merge the two. |
| L4 | LOW | drawing (tooling) | no | `out/sch/05_charger_bridge/fields_pads_check.py` says "U101: unit A pads only" in its docstring and names the set `UNIT_A`, but it filters `unit == 2` (unit B). The code is right and the text is wrong, which misleads anyone reusing it for sheet 06. | Script lines 3 and 21. | Correct the text. |
| L5 | LOW | design (test doc) | no | BRINGUP line 26 ("unpowered ohmmeter check: each FET gate to source through its 0 ohm R131 to R134 and the driver") gives no expected reading. The unpowered driver impedance is not specified, so the step cannot tell an open joint from a good one. | out/BRINGUP.md line 26. | Give a pass band measured on a known-good board or the EVM, or rely on AOI / X-ray only. |
| L6 | LOW | design | yes (RISKS sheet 05 r2 item 2) | The intent CHG_OUT note and the JP101 value text still say "8.44 A worst-case ICHG ceiling". The hardware ceiling is 7.64 A (ichg_hw_ceiling.md 2). The sheet states 7.64 A correctly. | B01_charger.yaml lines 58, 417. | D-entry to correct the intent text. |
| L7 | LOW | design | yes (RISKS sheet 05 r1 item 2, r2 item 7) | The C118 / C119 value string says 25 V, but the part (Yageo "9" code) is 50 V. This is the root of M1's C118 mismatch. | B01_charger.yaml lines 218-219. | D-entry. |
| L8 | LOW | design | yes (RISKS sheet 05 r2 item 8) | Q101 to Q104 have no gate-source resistor, so an open QFN gate joint floats a gate. Best practice 19 also asks for gate protection on a FET exposed to line transients (see M2). | B01_charger.yaml (no Rgs parts). | Owner choice: DNP Rgs footprints, or AOI / X-ray (BRINGUP line 24). |
| L9 | LOW | design | yes (RISKS sheet 05 r2 item 9) | charger_bq25756.md line 217 still says Q101 conduction is "0.07 W ... from the 3.40 A input current". | grep, line 217. | Strike or correct the line. |
| L10 | LOW | design | yes (RISKS sheet 05 r2 item 11) | There is no GND pad within ground-spring reach of TP102 / TP103. The probe method (Q102 / Q103 source pads) is written down. | Note 12; BRINGUP line 29. | Owner: accept the method, or add a pad with a D-entry. |
| L11 | LOW | design | yes (RISKS sheet 05 r1 item 6) | Snubbers R135 / C132 and R136 / C133 have placeholder values and no MPN or LCSC. | Intent lines 181-182, 260-261. | Size them from the bench ring measurement. |
| L12 | LOW | design | yes (RISKS sheet 05 r1 item 7) | TI does not say whether the bootstrap diode is internal. The external D101 / D102 follow the EVM. | bq25756.md concern 16; Fig 7-1 p.59 (rendered: diodes drawn from DRV_SUP, no part number). | TI E2E question, or keep the parts as fitted. |
| L13 | LOW | design | yes (RISKS sheet 05 r1 item 3) | The C111 intent note still says "seven polymers C101 to C107 alone (84 uF)". Since D-069 there are eight (96 uF). | B01_charger.yaml line 202. | D-entry. |

Not carried, because it is closed by an artifact: r1 L10 (the L101 footprint named for the -220M part). state/footprints.md lines 88 and 311 record the 20.2 audit PASS for SRP1265A-100M on that footprint, decided 30 Nov. I did not re-measure the pads.

## Cold-read grades

| Q | Grade | Why |
|---|---|---|
| q1 what and IO | correct | Refs, CHG_VIN from 04 (converter side of R101, upstream F201 / D201 / D204 / Q201 all exist in B02 under those refs), CHG_OUT to 06, the CHG_REGN loads (they match the intent CHG_REGN pin list), and PGND = pins 17 / 22 / 37 all match the intent and bq25756.txt p.4-5. |
| q2 main power path | correct | Voltages, fSW 212-288 kHz, 7.64 A design maximum, 2.12 / 2.21 / 2.30 A no-Pi ceiling, ripple, RMS, peak and losses match the intent, thermal.md and my arithmetic. One misattribution: it calls 3.82 A the "input ceramic ripple". The 3.82 A is the total ICIN, and its split is not calculated (M5). The note 5 wording invites that reading. |
| q3 power-up no firmware | correct | Night: REGN off (bq25756.md line 250), gates low, Q104 body diode blocks. Day: CE low through R122 4.7 k and the fitted JP102, and R142 / R159 pull CE high when JP102 is removed (intent lines 160-165). The reader rightly says it took this from the notes, because the parts are on sheet 06. |
| q4 protections | correct | It lists the protections on the sheet, correctly as placeholders where DNP, and says the surge margin is open. The off-sheet list (F201, D201 / D204, Q201, ACOV 100 us, 26.0 V battery TVS D306 / D326, ICHG ceiling) matches the intent. |
| q5 three unusual | correct | 100 V FETs against the figure's 60 V, the EVM 0 ohm / DNP placeholders, external bootstrap diodes, R127 10 ohm (confirmed on Fig 7-1 p.59), the 50 V vs 25 V text, and Q104 held on are all real. |
| unclear list (9 items) | 1 defect, 8 not drawing defects | Item 8 (small text; D103 / D104 wiring read from the notes) is a drawing defect: M3. Items 1, 2 and 9 are off-sheet by design, and the notes point to the right sheets. Items 3 to 7 are open design items that the notes flag honestly (H1, M4, M5, L11). Fixing them is a design matter, not a redraw. |

## What I verified and found correct
- U101 unit B pins 17 to 28 and 37: numbers and names against bq25756.txt lines 254-297 (Table 4-1, p.4-5), each on its intent net (`out/sch/05_charger_bridge/pins.txt` and my own netlist).
- My own kicad-cli netlist export and netlist_diff run equal the stored output. The only differences are the 18 unit-C pins. fields_pads_check passes on my export (40 refs: footprint, LCSC, MPN, FET symbol, pad by pad).
- Q101 to Q104 are now on `dome-a-local:BSC070N10LS5` (r1 M1 closed). D101 / D102 pad 1 = K on the BTST cap node. D103 / D104 pads 1 and 2 = A, pad 3 = K, in the body-diode direction. D101 / D102 glyph directions on the drawing are correct (zoomed render).
- ERC: kicad-cli and Copper agree on 1 error (GND not driven) and 1 warning (unit C), both expected. The stored erc.json matches.
- sch_style_check passes (all eleven rules 0).
- Fig 7-1 p.59 (rendered): 10 ohm REGN to DRV_SUP, 4.7 uF on each, 100 nF bootstrap caps, diodes from DRV_SUP, Q1 / Q2 buck and Q4 / Q3 boost placement. The sheet follows it.
- Note arithmetic: ripple 5.01 / 6.26 A, peak 10.77 / 11.13 A, RMS 7.78 A, PREGN 0.54 W, ICIN 3.82 A, ceiling 52 / 6.81 = 7.64 A.
- Values, LCSC and MPN of all 40 refs against the intent (fields dump), and DNP set on D103, D104, R135, R136, C132, C133.
- r1 drawing items closed: H2 (notes 3 / 6 now say "NOT inside an accepted exception"), M2 (design maximum stated), L1 (CE default), L2 (caption), L3 (C120 beside pin 24), L4 (K marked in text), L6 (upstream protection named), L9 (about 0.6 W).

## What I could not verify
- SW1 / SW2 ringing amplitude and the real Q101 / Q102 Vds peak (H1). This needs a bench measurement.
- Behaviour of the BQ25756 gate drivers when unpowered (M2). The datasheet does not state it.
- The GCJ32DR72A225KA01L DC-bias curve and ripple rating (M5).
- SRP1265A Isat against temperature (M4).
- BSC070N10LS5 RDS(on) at VGS 4.3 V. I did not read Diagram 8.
- That UniOhm 0603WAF100JT5E (C22859) is the 1 % part the Value says. I did not check the LCSC page.
- L101 footprint pad dimensions. I relied on the footprints.md audit entry.
- thermal.md inputs. I read only its result rows.

## Checks of the checkers
- netlist_diff.py:
  - seed c (D101 K / A swapped) caught;
  - seed d (Q102 pad 3 <-> 4) caught as MISSING / EXTRA;
  - seed e (D104 DNP removed) caught (DNP 1);
  - seed f (C118 value) caught (VALUE 1);
  - seed a (displayed Spec text) and seed b (Rating field) NOT caught.
  - Every run, including the clean one, ends "RESULT: DIFFERENT".
- fields_pads_check.py:
  - seeds c and d caught pad by pad;
  - seeds a and b NOT caught (it does not read Spec or Rating).
  - The round-2 FET-symbol rule is evidenced by the stored seed (`fields_pads_seed_irf.txt`, 4 FAIL on the r1 netlist).
- sch_style_check.py: a .kicad_sch copy with the eight caps' Spec changed to "4.7 uF 25 V X7R" PASSES (M1).
- ERC re-run with kicad-cli and with Copper `verify`: identical to the stored result.
- Seeds ran on copies under out/tmp/critic, which are deleted. Copper `render` / `verify` wrote their usual cache files into the project's already-untracked `copper-out/` and `.copper/`. No design file was touched.

## Scores
- Electrical correctness: 8/10. Every pin, net, pad, value and LCSC is right. The open points are ratings, margins and the unanalysed night surge (M2).
- Protection and safety: 5/10. H1 has had no ruling since round 1. The Q101 gate at night in a surge is unanalysed.
- Thermal: 6/10. Losses are on the sheet for the buck case. Q103 boost loss is missing. L101 reaches 131 C at the worst stack. RDS(on) is taken at 4.5 V while the drive can be 4.3 V.
- Manufacturability: 7/10. Parts are stocked and the MLCCs are soft-termination. A QFN gate open is caught only by AOI. The GCJ part had 792 in stock on 4 Dec, close to the 500 floor.
- Testability and bring-up: 7/10. SW1, SW2, REGN, DRV_SUP and GND pads exist and the BRINGUP section is written. One step has no pass criterion (L5). The ground-spring reach is a workaround.
- Documentation and traceability: 6/10. The notes cite pages and decisions, but they are too long to review (M3). The text the reader sees is unverified free text (M1). thermal.md uses the opposite Q numbering.
- Schedule realism: 3/10. Today, 8 Dec, is the Gate 3 + order date of mega prompt 15. The schematic is at sheet 5 of 18, Gate 2 is not passed, and H1 needs an owner ruling that has been pending since round 1.
