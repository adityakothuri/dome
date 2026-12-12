FIT (drawing scope) to close sheet 09_charger_ts_a2 and move to sheet 10: the netlist equals the intent, sheet 09 adds no ERC item, and all five cold-read answers are correct. NOT FIT for Gate 2 sign-off of this block: three HIGH design items are still open with the owner. Findings: 0 CRITICAL, 3 HIGH, 5 MEDIUM, 12 LOW. 2 LOW are new drawing items, 1 MEDIUM and 1 LOW are new design items, and 16 are carried design items that are still open.

# Critic: schematic sheet 09_charger_ts_a2, round 2 (independent, artifacts only)

Date: 9 Dec 2026. The file name follows the 8 Dec capture series.

Scope:
- `out/schematic/09_charger_ts_a2.pdf` (01:00:02, newer than the .kicad_sch at 00:59:09)
- `kicad/dome-a-core/09_charger_ts_a2.kicad_sch` (last commit 5307dfd)
- `out/sch/09_charger_ts_a2/*`

Truth:
- `state/intent/B01_charger.yaml` (lines 296-318, 476, 500-507) and `B03_hub.yaml` (lines 69, 73, 132)
- `state/schematic/sheet_assignment.yaml` (lines 368-410, 961-986)
- `state/requirements.json` (PWR-006)
- `state/RISKS.md` (lines 200-216 and 311-327)
- Datasheet text in `refs/datasheets/txt/`: tlv7022, bq25756, lm7480, jst_gh

## ERC and diff status (I re-ran these myself)
- **ERC.** `kicad-cli sch erc --format json --severity-all` on the root gives 5 violations (3 errors, 2 warnings), item for item the same as the stored `out/sch/09_charger_ts_a2/erc.json`. Copper `verify(erc)` agrees (3 / 2, new 0). The project ignores only KiCad's defaults (single_global_label, four_way_junction, simulation_model_issue, footprint_filter), and there are no exclusions.
- **Unexpected ERC items: 0.** Sheet 09 contributes no item. Its globals already have drawn partners: CHG_TS_COLD and CHG_TS_HOT on sheet 08, A2_CHG_EN (R186) on sheet 07.
- **PENDING items.** All five are expected, and none is from this sheet:
  - PENDING power_pin_not_driven GND (#PWR101, sheet 04) -> resolves on sheet 11. Evidence: `sheet_assignment.yaml` lines 966-968, `GND: sheet: 11_pack_a1, at: 'J301.1 ...'`.
  - PENDING power_pin_not_driven PI_3V3 (#PWR627, sheet 06) -> resolves on sheet 16. Evidence: lines 984-986.
  - PENDING power_pin_not_driven VBAT_SYS (#PWR629, sheet 06) -> resolves on sheet 15. Evidence: lines 978-980.
  - PENDING isolated_pin_label I2C_A_SCL (sheet 06) -> resolves on sheets 15 / 16. Evidence: lines 238-240.
  - PENDING isolated_pin_label I2C_A_SDA (sheet 06) -> resolves on sheets 15 / 16. Evidence: lines 241-243.
- **Netlist diff.** On my own export, `netlist_diff.py state/intent_netlist.yaml` and `state/intent` with `--refs 09_charger_ts_a2` both give 18 parts / 42 pins, 0 differences, and "INCOMPLETE". The only open item is the D108 / D109 pad order, which the script marks UNCHECKED and exits 1. The stored `netlist_diff.txt` reads "IDENTICAL" because it was run with `--allow-unchecked-pads`. Same content.
- **Other checkers.** `fields_pads_check.py` on my export: PASS. `sch_style_check.py`: PASS (0 in every class).

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | yes (RISKS sheet 09 r2 item 1; sheet 08 r1 item 2; N-6 open) | Rev A fits R149 as a 0R link and leaves D108 / D109 out. An A2 NTC lead touching pack + puts 14.6 V (26 V in a surge) on CHG_TS2. That voltage reaches U102 pins 2 / 5 through 47 k: the abs max is 7 V and the inputs are clamped to VEE only. With REGN off, R144 also back-feeds the whole CHG_REGN net to about 7.0 / 12.6 V, which over-stresses U101, U102, U104 and U106 at once. C142 / C143 (16 V) would see 91 % / 163 %. DECISIONS.md has no ruling on N-6 after D-083. | tlv7022.txt lines 306-316 (p.5, dual table: VS 7 V, inputs 7 V, "diode-clamped to VEE"); bq25756.txt lines 345-347 (REGN abs max 6 V, p.6); sheet notes 4, 10; intent R149 / U102 / CHG_TS2 notes | Owner ruling N-6. Re-issue `calcs/ts_lead_protection.md` with the REGN-off case. Get U101's back-driven REGN behaviour from TI or the bench. |
| H2 | HIGH | design | yes (RISKS sheet 08 r2 item 5; sheet 09 r2 item 7) | J102 pin 2 (the NTC return) goes straight to GND. If the return wire touches pack +, the GH contact (1.0 A at AWG 26) and the trace carry the fault current until a fuse or the pack PCM opens. | jst_gh.txt line 9; sheet note 12 says so | Owner: a series element in the return, or accept with lead-routing and sleeving rules. |
| H3 | HIGH | design | yes (RISKS sheet 08 r2 items 1, 2; round 1 M4 / L14), raised from MEDIUM on new numbers | PWR-006 says "charge blocked < 0 C and > 45 C" and is CRITICAL. The window meets it only at nominal values. My worst-case corner sweep on B3380 (R144 / R145 / R154 at ±1 %, R146-R148 at ±0.1 %, both A1 states) moves the cold trip to -0.18 to +0.82 C and the hot trip to 44.31 to 45.23 C. Adding the TLV7022 VIO ±8 mV and half of VHYS max (15 mV / 2), at a node slope of 40 mV/C (0 C) and 37 mV/C (45 C), takes it to about -0.6 C and +45.6 C. NTC tolerance (R-018, not on file) is still to be added on top. The nominal cold trip (0.15 C, B3380, A1 enabled) has 0.15 C of margin. PLAN exception 13 puts the A packs at 40 to 68 C, so the hot trip acts daily. | requirements.json PWR-006; my script `out/tmp/critic/trip.py` (nodal solve, see Checks 3; deleted after the run); tlv7022.txt lines 457-458 (dual: VIO ±8 mV, VHYS 2-15 mV); sheet U102 caption "NOMINAL ... No tolerance stack yet" | Re-issue AG 2 with a worst-case table including the NTC tolerance. Then the owner chooses: move the nominal trips inward (for example 1.0 C / 44.0 C), use 0.1 % parts for R144 / R145 / R154, or accept a PWR-006 tolerance band in DECISIONS. |
| M1 | MEDIUM | design | no (new) | Mega prompt 16.1 requires gold-plated contacts. J102 is a JST GH whose contacts are tin-plated, both the header and the SSHL-002T-P0.2 crimp; gold is available only on request from JST. The contact carries a dry-circuit signal of 0.27 mA in a hot, humid, cycling box, which is the textbook case for tin fretting corrosion. Unlike the Mini-Fit headers (DECISIONS line 125), the GH series has no PLAN exception and no DECISIONS line. The failure is fail-safe: an intermittent open reads cold and A2_CHG_EN drops, so A2 charging becomes intermittent rather than unsafe. The same applies to J101, J402 and J432. | jst_gh.txt lines 106, 108, 190, 198 ("Copper alloy, tin-plated"; "contact JST regarding gold-plated contacts"); mega prompt 16.1 "Connectors: gold-plated contacts"; `grep -i gold/tin` on PLAN.md / RISKS.md finds nothing for the GH series | Owner: a PLAN exception with a field-life basis (as DECISIONS line 125 gives the Mini-Fit), gold contacts from JST (part number and stock NOT VERIFIED), or contact grease and strain relief in FIELD_SERVICE. |
| M2 | MEDIUM | design | yes (RISKS sheet 09 r2 item 3) | J101, J102, J402 and J432 are identical 2-pin GH headers on one edge and accept each other's leads. Since D-050, a swapped lead gates a pack on another pack's temperature. `out/FIELD_SERVICE.md` has no NTC or J10x line yet (grep finds nothing). | sheet note 12; `grep -n -i "NTC\|J102" out/FIELD_SERVICE.md` gives no hits | Owner: key the headers differently, or label the harness and silkscreen and add a FIELD_SERVICE step. |
| M3 | MEDIUM | design | yes (RISKS sheet 09 r2 item 2) | Single faults remove a cut silently: a shorted C142 or an open R158 removes the cold and open-lead cuts, and an open R155 removes the hot cut. The new BRINGUP window check (rows 76-84) catches these. It lives only in BRINGUP.md: `out/ACCEPTANCE_TEST.md` still does not exist (mega prompt 16.6), and nothing in service reads A2_CHG_EN. | `ls out/ACCEPTANCE_TEST.md`: No such file; BRINGUP.md lines 73-84 | Owner: make the window check an acceptance step and decide on Pi telemetry of A1_CHG_EN / A2_CHG_EN. |
| M4 | MEDIUM | design | yes (RISKS sheet 08 r1 item 1, r2 item 3) | A2_CHG_EN is released for 5 to 17 ms at every REGN start (and at every MPPT sweep) with a cold pack or an open lead, because the 4.7 ms input filters lag the tap filters. The calc uses nominal 100 nF, and the DC-bias derating of CL05B104KO5NNNC is not on file (best practice C20). | sheet note 6; tlv7022.txt line 1075 | Owner: an RC on A2_CHG_EN, or slower tap filters. Redo the calc with derated C. Bench on board 1. |
| M5 | MEDIUM | design | yes (RISKS sheet 08 r1 item 3) | The sheet 08 string is shared. An open R147, a shorted R146, or a shorted R148 / C145 removes a cut on both A packs. | sheet note 9(a) | Owner: accept with a tap check, or give each window its own string. |
| L1 | LOW | design | no (new) | The BRINGUP window check cannot see the hysteresis or the trip accuracy. Its out-of-window rows (33 k, 4.3 k) sit about 3 C outside each trip, so an open or wrong R156 / R157, or a trip shifted by 2 C, still passes. Release is tested on the cold side only (33 k back to 10 k). An open R156 leaves only the internal 2-15 mV hysteresis, about 0.05-0.4 C at 40 mV/C, so U324 can chatter at the cold edge. | BRINGUP.md lines 76-84; tlv7022.txt line 458 | Add rows just inside and just outside each trip (for example 1 C inside / 1 C outside), plus a hot-side release row, with tolerance-stack limits from the re-issued AG 2. |
| L2 | LOW | drawing | no (new) | Note 8 writes the step as "dV = (V_EN - V_x) x Rs / (Rs + 6.8 M)" and quotes V_x = cold tap 3.65 V. With those numbers the formula gives (4.9 - 3.65) x 66.5 k / 6866.5 k = 12.1 mV, which is the released-state offset, not the printed 46.9 mV. The printed number is the step, ΔV_EN x Rs / (Rs + Rf) = 4.85 x 66.5 / 6866.5 = 47.0 mV. A reviewer recomputing from the sheet (best practice B12) gets a different number. Separately, note 12 says the cross-reference page numbers sit "in brackets", but the drawing prints a bare "8" / "7". | sheet notes 8, 12; render of the label area | Write the step formula with ΔV_EN = 4.85 V, or give both state offsets (+12.1 / -34.9 mV). Drop "in brackets". |
| L3 | LOW | drawing | no (new) | The caption gives the "full nodal solve" hot trip as 44.4 to 44.8 C. `hyst_calc.txt` gives 44.77 C (B3380) whatever the A1 state, so it ignores the effect of the cold-tap feedback currents on the hot tap through the shared string. My solve and round 1's both give 44.68 / 44.86 C (B3380) and 44.34 / 44.52 C (B3435), so the range is 44.3 to 44.9 C. `hyst_calc.txt` also prints the cold shift as "-0.35 C" where its own numbers and the sheet say +0.35 C. | out/sch/09_charger_ts_a2/hyst_calc.txt lines 7-12; Checks 3 | Load the string with both feedbacks in hyst_calc.py (the solve is linear), fix the sign, and update the caption. |
| L4 | LOW | design | yes (RISKS sheet 09 r2 item 4) | Falling-edge POR release: as REGN collapses, A2_CHG_EN follows REGN through R178 from about 1.6 V down to UVLOF 1.091-1.159 V. The REGN decay time is not on file. | tlv7022.txt lines 1072-1075; lm7480.txt line 300 | Add the falling edge and the REGN decay time to the release calc. |
| L5 | LOW | design (doc) | yes (RISKS sheet 09 r2 item 5) | The trip figures still disagree between files. `B03_hub.yaml` line 69 and `out/BRINGUP.md` line 61 both still say "0.9 to 44.6 C"; the sheet says 0.15-0.85 / 44.4-44.8 C. | grep output | One figure everywhere, from the re-issued AG 2 (H3). |
| L6 | LOW | design (intent) | yes (RISKS sheet 09 r2 item 6) | The local net CHG_TS_COLDF is one letter from the global CHG_TS_COLD, while the A1 twin is named CHG_TS1_COLDF. | intent line 507; sheet_assignment line 409 | Rename it CHG_TS2_COLDF by a D-entry. |
| L7 | LOW | design | yes (RISKS sheet 08 r1 item 4) | There is no test point on CHG_TS2, CHG_TS_COLD or CHG_TS_HOT and no GND pad nearby. Mega prompt 16.3 asks for one on every analog sense line. | note 11 | Intent change (owner). |
| L8 | LOW | design | yes (RISKS sheet 09 r1 item 1) | RT2 is two parts (R145 + R154) with an unread mid node. | note 9(b) | Owner: merge or keep. |
| L9 | LOW | design (doc) | yes (RISKS sheet 09 r1 item 2) | The title block differs from sheets.yaml, and `sch_sheets.py --titles-only` would revert it. | title block | Shorten the shared title. |
| L10 | LOW | design | yes (R-018) | The NTC part, beta and lead length are not on file. TLV7022 VOL at 52 uA is not tabled (only 350 mV max at 3 mA). | tlv7022.txt line 465 | Chamber test and a VOL bench measurement. |
| L11 | LOW | design (spec) | yes (RISKS sheet 08 r2 item 6) | PWR-006 still reads "Pack NTC wired to TS pin". Since D-050 the TS pin sits on a fixed divider and the NTC gates the path. | requirements.json PWR-006; intent CHG_TS line 470 | Owner restates PWR-006 or rules on D-050. |
| L12 | LOW | design (doc) | yes (RISKS sheet 08 r1 item 6) | R151 (DNP) has no MPN / LCSC. The maker sheet for BZT52C5V1 C19077401 is not on file. The netlist_diff pad order for D108 / D109 is UNCHECKED. | my netlist; netlist_diff output | Get the maker sheet before D108 is ever fitted. |

## Cold-read grades (reader saw only the PDF)
| Q | Grade | Why / what on the drawing misled |
|---|---|---|
| q1 | correct | Correct throughout: the purpose, the J102 pin map, the REGN source (U101 pin 24), the taps (73.00 / 35.19 %; I recomputed NTC 27.57 k / 5.05 k), the readers of A2_CHG_EN (U324 / TP330 on sheet 12, R186 / Q113 on sheet 07; intent B03 lines 69, 73, 132; B01 lines 112, 125) and every local net. Round 1's error (q1) is fixed by note 1. |
| q2 | correct | 51.3 / 96.1 / 0 %, 0.27 / 0.57 mA, MID 19.5 %, 4.7 ms, the comparator senses, the 52 uA sink, the 46.9 / 35.5 mV steps, and the ICHG-ceiling effect all match the intent and my arithmetic. The reader took the stated nodal hot range at face value; the true range is 44.3 to 44.9 C (L3). |
| q3 | correct | REGN off gives EN at 0 V, no NTC reads cold, R151 is DNP, and both POR releases are described. The last line ("A1, the docks ... untouched by this sheet") is loose, because A2_CHG_EN low lowers their shared ICHG ceiling. The reader said this correctly in q2, and note 1 now states it. Not a drawing defect. |
| q4 | correct | Every fitted and unfitted protection is named, along with the as-built lead-on-pack+ consequences (H1), the unprotected pin 2 (H2) and the ESD path. |
| q5 | correct | The unfitted lead protection, the split RT2 and the 6.8 M feedback taken from the wire-OR node are each explained the way the intent explains them. The extra items (release glitch, R151, cross-plug, no TP) are all real and logged. |
| unclear | unclear | 10 unclears. None of them is a drawing defect fixable on this sheet. Each is NOT ON FILE or off-sheet: sheet 12 not drawn, R-018, the REGN decay time, VOL at 52 uA, U101's REGN load, the tolerance stack (H3), owner ruling N-6, and the footprint audit. The "AG / B1 / D- / R- codes" item is inherent to a cross-referenced set. |

## What I verified and found correct
- **Connectivity.** My own export, pin by pin: every pin of the 18 refs is on its intent net (`sch_read nets` and netlist_diff). U102 pins: 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC, which matches tlv7022.txt lines 236-275 (p.4, DDF). Symbol types: open_collector outputs, power_in VCC / VEE.
- **Label shapes.** CHG_TS_COLD / CHG_TS_HOT are input-shaped here and output-shaped on sheet 08. A2_CHG_EN is output-shaped here and input-shaped on sheet 07.
- **Datasheet citations:**
  - TLV7022 dual abs max: VS 7 V, inputs 7 V, output 7 V (lines 306-316).
  - VCM VEE to VCC + 0.1 V (line 459), so the open-lead node at 96.1 % of REGN is in range.
  - Inputs fault-tolerant to 5.5 V (p.16, line 1096).
  - tON 20 us (line 493). POR high-Z on both ramps (lines 1072-1075).
  - VS 1.6 to 5.5 / 6.5 V and a 100 nF bypass (p.24, lines 1546, 1557).
  - REGN 4.8 / 5.0 / 5.2 V and a 6 V abs max (bq25756.txt lines 345-347, 771-773).
  - LM74800 UVLOR 1.195-1.267 V, UVLOF 1.091-1.159 V, V(ENF) 0.3 V min (lm7480.txt lines 299-303).
  - GH -40 to +105 C (jst_gh.txt line 11), which meets the 16.1 temperature rule.
- **Numbers on the sheet.** String Thevenin 19.49 k. Cold step 47.0 mV, hot step 35.5 mV. Divider current 0.268 mA. Nominal trips 0.15 / 0.49 / 0.51 / 0.85 C (cold) match my independent solve.
- **Hysteresis sign.** A low output lowers pin 3 (cold) and pin 5 (hot), and each moves its trip outward, so the hysteresis has the right sign on both channels.
- **Round 1 drawing fixes are on the sheet:** note 1 (the ICHG leg), note 10 (91 / 163 %), note 4 (REGN-off back-feed and the ESD path), note 6 (falling edge), the D108 / D109 K / A caption, note 8 (the equation, but see L2), the nodal range in the caption (but see L3), the note 11 window check, and the note 12 cross-plug warning.

## What I could not verify
- U101's REGN pin when it is back-driven with the LDO off (H1).
- The DC-bias curve of CL05B104KO5NNNC (M4).
- Whether JST supplies a gold GH contact and header, and their LCSC stock (M1).
- The NTC tolerance and beta, so the full H3 stack. My figures exclude them.
- J102 pin 1 on the physical top-entry part, and the D108 / D109 pad order (footprint audit, 20.2). I did not re-open the footprint files; round 1 did.
- The REGN decay time and U324's response inside the release windows (sheet 12 is not drawn).

## Checks of the checkers
1. Re-ran kicad-cli ERC, Copper verify, netlist_diff (both intent forms), fields_pads_check and sch_style_check. The results match the stored outputs, apart from the RESULT wording explained above.
2. Seeded faults on copies of my netlist XML:
   - U102 pins 5 / 6 swapped: netlist_diff MOVED x2, DIFFERENT; fields_pads FAIL (2). Caught by both.
   - R157 set to 2.2 M: netlist_diff VALUE. fields_pads PASS: it does not compare values.
   - C142 footprint set to 0201: netlist_diff IDENTICAL, so it misses it; fields_pads FAIL. Caught.
   - D108 K / A swapped: MOVED x2, and fields_pads FAIL (2). Caught.
   - R178 MPN changed: netlist_diff IDENTICAL (the known gap, RISKS sheet 03 H4); fields_pads FAIL. Caught.
   - R151 made fitted: netlist_diff DNP. fields_pads PASS: it does not compare DNP.
   - Conclusion: the two scripts together catch every seed. Neither catches them all alone, so both must stay in the gate.
3. My nodal solve (pure Python):
   - The model: the string loaded by R158 / R156 and R176 / R168, the node divider loaded by R155 / R157, EN at 4.9 V released and 0.05 V low.
   - Nominal: B3380 cold 0.15 / 0.49 C, hot 44.68 / 44.86 C; B3435 cold 0.51 / 0.85 C, hot 44.34 / 44.52 C (A1 enabled / tripped).
   - Corner sweep (64 corners x 2 A1 states): cold -0.18 to 0.82 C, hot 44.31 to 45.23 C (B3380).
   - The checked-in hyst_calc.py gives the same cold numbers. It holds the hot trip constant (L3).
4. design_review (decoupling, single-pin nets, net names, enables, footprints, sourcing): nothing on sheet 09. "CHG_REGN 0 small decoupling caps" is the known false positive: C139 / C152 / C154 are 100 nF, and the value string is not parsed.
5. Side effect: Copper `render` writes its PNG to `kicad/dome-a-core/copper-out/render/`, an untracked folder that already existed. No design file was touched. My scratch files under `out/tmp/critic/` were deleted.

## Scores
- **Electrical correctness: 8/10.** The netlist, pins and values equal the intent. The window meets PWR-006 at nominal only (H3).
- **Protection and safety: 4/10.** Lead-on-pack+ and the return fault are unprotected as built, with a REGN back-feed. Single faults are caught only by a bench check.
- **Thermal: 9/10.** Milliwatt levels only.
- **Manufacturability: 7/10.** Every fitted part has an MPN and LCSC. The GH contacts are tin against the gold rule. R151 has no part number and the D108 maker sheet is missing (both DNP).
- **Testability and bring-up: 4/10.** The window check now exists, but there are no pads on the node or taps, no acceptance document, and the check is blind to hysteresis and trip accuracy.
- **Documentation and traceability: 7/10.** The notes are complete and the cold read is 5/5. Note 8's formula, the caption's hot range and the files outside this sheet still disagree.
- **Schedule realism: 3/10.** Gate 3 was due 8 Dec. On 9 Dec, capture is at sheet 9 of 18, with three HIGH owner items open on this block alone.
