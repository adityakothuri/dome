NOT FIT to close sheet 08 (round 1). The connectivity is right, but the drawing needs fixes and design items are open. Findings: CRITICAL 0, HIGH 2 (both carried), MEDIUM 4 (2 new, 2 carried), LOW 7 (5 new, 2 carried).

# Critic, schematic sheet 08_charger_ts_a1, round 1 (2026-12-08)

Scope: `kicad/dome-a-core/08_charger_ts_a1.kicad_sch`, `out/schematic/08_charger_ts_a1.pdf`, `out/sch/08_charger_ts_a1/`. Truth: `state/intent_netlist.yaml`, `state/intent/B01_charger.yaml`, `state/schematic/sheet_assignment.yaml` lines 322-367, SPEC / requirements.json PWR-006, datasheet notes and PDFs text. Standard: mega prompt 7, 16, 18; SCHEMATIC_GUIDE 3, 4, 6; SCHEMATIC_BEST_PRACTICES 1-24.

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | yes (RISKS sheet 08 item 2) | R141 is a 0R link and D105 / D106 are not fitted. If the NTC lead touches pack + (14.6 V), U104 pins 2 / 5 see the pack voltage through 47 k (abs max 7 V, inputs clamped to VEE only), and about 1 mA is pushed into REGN through R119 9.09 k (REGN abs max 6 V). With REGN off it back-powers the REGN rail. The intent also contradicts itself: the R141 note says "do not replace it with a link", the role says "FITTED AS 0R". | intent R141 note / role; tlv7022.txt p.5 (abs max 7 V, clamped to VEE); bq25756.md 3 (REGN 6 V, p.6); sheet note 4 | Owner ruling N-6. Re-issue `calcs/ts_lead_protection.md` for the CHG_TS1 node (it predates D-050). |
| H2 | HIGH | design | yes (RISKS sheet 08 item 7, intent J101 QUESTION (b)) | J101 pin 2 goes straight to GND. If the NTC return wire touches pack +, a GH 26 AWG wire rated 1.0 A and the J101 pin-2 trace carry pack fault current until F301 or the pack's 7 A protection opens. The wire becomes the fuse, inside a sealed box. | jst_gh.txt line 9 ("Current rating: 1.0 A AC/DC (AWG #26)"); intent J101 note; B03_hub.yaml F301 / 7 A pack protection (D-018) | Owner decision: a series element in the return (PTC or resistor, with the trip moved to match), or a documented acceptance with routing / sleeving rules for the NTC lead on the enclosure side. |
| M1 | MEDIUM | design | no | The 0 to 45 C window (PWR-006, severity CRITICAL) is met only at nominal values. With board tolerances alone (R119 / R120 1 %, string 0.1 %, comparator offset +/-8 mV, A2's enable state), my recompute gives a cold trip down to -0.41 C and a hot trip up to 45.36 C (B3380), and -0.03 / 45.01 C (B3435). An NTC R25 tolerance of +/-1 % adds another +/-0.3 C. The calc's "Window inside 0 to 45 C at both betas" is a nominal-only claim. | `state/calcs/d046_calcs.py` lines 206-226 (nominal values only, no tolerance corners); my script, scratch `out/tmp/critic/trip.py` (deleted): "worst ... b=3380: cold trip min -0.41 C, hot trip max 45.36 C". Offset +/-8 mV: tlv7022.txt p.8 | Owner decision: accept about +/-0.5 C, or move the nominal trips inward (for example 1.0 / 44.0 C), or fit 0.1 % parts for R119 / R120. Re-issue `a_pack_temp_gate.md` section 2 with a worst-case table. Bench chamber check (R-018). |
| M2 | MEDIUM | design | yes (RISKS sheet 08 item 1; sheet 03 r3 M3) | Power-up release of A1_CHG_EN: the 4.7 ms input filters lag the 2 ms tap filters, and the TLV7022 POR holds its outputs high-Z. A cold or open pack's enable is released for 5 to 17 ms at each REGN start. New evidence: REGN restarts are not once a day. Every MPPT full sweep "momentarily enters HIZ" and HIZ turns REGN off. Sweeps run every 3 to 20 min (FULL_SWEEP_TMR POR 3 min), so on a cold morning the release can repeat hundreds of times. | `out/sch/08_charger_ts_a1/powerup_sim.txt` (T=-2: off only at 16.68 ms); bq25756.md lines 195, 499 (c), 552 (FULL_SWEEP_TMR 00b = 3 min, p.45); tlv7022.txt line 1075 (p.15) | Scope REGN through FORCE_SWEEP on the EVM. Owner: an RC on A1_CHG_EN, or tap filters slower than the input filters (intent change). |
| M3 | MEDIUM | design | yes (RISKS sheet 08 item 3) | The threshold string is shared by both A windows. Open R147, shorted R146, or shorted R148 / C145 removes the cold and/or hot cut of BOTH A packs, and nothing detects it. | sheet note 9; intent nets CHG_TS_COLD / CHG_TS_HOT (R158.1, U102.6 on sheet 09) | Owner: accept with a bring-up tap check, or one string per window. |
| M4 | MEDIUM | drawing | no | Sheet note 6 says REGN is up "only while the charger runs" and is down at "night, no PV, CE high", and calls that the fail-safe. It leaves out two datasheet facts. (a) HIZ turns REGN off, and every MPPT sweep enters HIZ, so A1_CHG_EN drops and comes back during the day. (b) "Enabling the ADC automatically powers up REGN" from the battery (p.31), and V7 relies on the charger's IBAT ADC (B01 status). The cold reader repeated the incomplete claim (q3). | sheet note 6; bq25756.md lines 240, 250 (p.21, p.22, p.31); B01_charger.yaml status V7 ("the BQ25756 IBAT ADC replaces it") | Rewrite note 6 to list every REGN on / off cause and what A1_CHG_EN does in each, with pointers to RISKS sheet 03 M3 and sheet 08 item 1. Check on sheets 10 / 11 whether an ADC-powered REGN at night can enable the A1 path from a live CHG_BUS. |
| L1 | LOW | design | no | The calc treats the cold tap as an ideal source loaded only by its own channel's feedback. In fact R168 (A1, via R176) and R156 (A2, via R158) both load the same tap, so A2's enable state moves A1's cold trip by 0.35 C: 0.12 C with A2 enabled, 0.47 C with A2 tripped (B3380). The stated 0.2 C does not match either case. | d046_calcs.py lines 211-213 (z = z_cold_tap + R_IN, one feedback); my nodal recompute: "nominal, A2 EN hi 3380 0.12 ... A2 EN lo 0.47" | Add the second feedback to the model and state the trip as a range. No chatter risk: the shift is below the 1.2 C hysteresis. |
| L2 | LOW | drawing | no | The OUT note and note 7 say A1_CHG_EN goes to the "Q112 gate (sheet 07)". On the net it goes to R185.1 (a 1 M series resistor), not to the gate. The cold reader copied this (q1). | net A1_CHG_EN = R168.1 R169.1 R177.2 R185.1 U104.1 U104.7 (+ U304.6, TP310.1 in intent) | Change the text to "R185 1 M to the Q112 gate (sheet 07)". |
| L3 | LOW | drawing | no | Global labels: A1_CHG_EN shows only "7" (sheet 11 is not drawn yet) and the cold reader could not tell what the "7" means. CHG_TS_COLD / CHG_TS_HOT show no destination at all. Both are outputs placed in the centre-left pointing left, against guide 3.1 (outputs in the right column) and best practice A3. | render of sheet 08; cold-read 'unclear' item 6; SCHEMATIC_GUIDE 3.1; BEST_PRACTICES A3 | Add "to sheets 07, 11" / "to sheet 09" text next to each label, or wait for the intersheet references and say so in note 12. Keep the string where it is but explain the placement in a note (A1). |
| L4 | LOW | drawing (library) | no | In `dome-a-local:TLV7022_OD`, INA- / INA+ / INB+ / INB- are typed passive. The datasheet types them "I", so ERC cannot flag a floating comparator input. | symbol pins in the sheet file: "(pin passive line (name INA-)" etc.; tlv7022.txt lines 264-267 (p.4) | Set the four inputs to input type in the library symbol and re-run ERC. |
| L5 | LOW | drawing | partly (pin-1 confirm in RISKS item 7) | The J101 harness map is incomplete (best practice A6). The mating housing part number and what is at the other end (NTC body, where it is taped, wire gauge) are missing, and the pin-1 position on the top-entry footprint is still unconfirmed. | sheet note 12; intent J101 note | Add the mating part and lead spec to note 12 once the enclosure side gives them. Footprint audit for pin 1. |
| L6 | LOW | design | yes (RISKS sheet 08 item 4) | There are no test points on CHG_TS1, CHG_TS_COLD or CHG_TS_HOT, and no GND test point near them. Bring-up has to probe resistor pads. | sheet note 11; BEST_PRACTICES B14 | Intent change (owner). |
| L7 | LOW | design / doc | partly (RISKS sheet 08 items 5, 6) | Stale or conflicting text. PWR-006 still reads "Pack NTC wired to TS pin", while D-050 (an agent's pick, not an owner decision) moved the NTC off the TS pin. The shared sheet title is stale. The D105 note says "LCSC NOT chosen" but the part has C19077401. R140 has no MPN / LCSC. | requirements.json PWR-006; DECISIONS.md line 501 (D-050 "agent's pick"); RISKS sheet 08 items 5, 6 | Owner restates PWR-006 to match D-050 (or rejects D-050). Doc fixes. |

### ERC and diff items (re-run 2026-12-09, kicad-cli and Copper verify agree: 3 errors, 3 warnings, 0 on sheet 08)
- PENDING power_pin_not_driven GND (#PWR101, sheet 04) -> resolves on sheet 11: sheet_assignment.yaml line 966-968 `GND: sheet: 11_pack_a1, at: J301.1`.
- PENDING power_pin_not_driven PI_3V3 (#PWR627, sheet 06) -> resolves on sheet 16: sheet_assignment.yaml `PI_3V3: sheet: 16_pi_supply, at: J1001.11`.
- PENDING power_pin_not_driven VBAT_SYS (#PWR629, sheet 06) -> resolves on sheet 15: sheet_assignment.yaml line 978-980 `VBAT_SYS: sheet: 15_bank_monitor`.
- PENDING isolated_pin_label A2_CHG_EN (sheet 07) -> resolves on sheet 09: sheet_assignment.yaml lines 295-297 (A2_CHG_EN: 09_charger_ts_a2, 12_pack_a2).
- PENDING isolated_pin_label I2C_A_SCL / I2C_A_SDA (sheet 06) -> resolves on sheet 15 / 16: sheet_assignment.yaml lines 238-243.
- PENDING global-label-without-partner CHG_TS_COLD / CHG_TS_HOT -> resolves on sheet 09 (lines 357-360). ERC does not report it because the project ignores `single_global_label` (TOOLS.md line 30), so no ERC check covers it. Only the netlist diff does.
- Unexpected items: 0. Note that kicad-cli reports the three isolated labels at sheet path "/", while Copper places them on sheets 06 / 07.
- netlist_diff (--refs 08_charger_ts_a1): 22 parts, 50 pins, 0 differences. D105 pad order is UNCHECKED by the diff (it is checked by footprint inspection below).

## What I verified and found correct
- Every pin is on its intent net. I checked this from my own kicadxml export: CHG_TS_LEAD, CHG_TS1, _INA, _INB, _COLDF, CHG_TS_COLD, CHG_TS_HOT, A1_CHG_EN, CHG_REGN (U101.24 power_out drives U104.8), GND.
- The TLV7022 pin numbers and names match tlv7022.txt lines 242-268 (p.4): 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC. OUTA / OUTB are open_collector in the symbol.
- Window sense. Cold: node on IN- against the tap on IN+, so the output goes low when the node is above the tap (cold). Hot: node on IN+ against the tap on IN-, so the output goes low when the node is below the tap (hot). The feedback polarity is positive on both channels: an EN low lowers pin 3 / pin 5, which widens the trip.
- Ratios: cold tap 73.00 % (NTC 27.58 k), hot tap 35.19 % (NTC 5.045 k), open lead 96.13 %, string current 50.6 uA at 5 V. Nominal trips match the calc to within 0.1 C, with A2 enabled.
- EN high level: 4.88 V, including the 200 nA U304 EN pin current (lm7480.md p.5) and 0.3 uA NX138BK gate leakage. That is above UVLOR max 1.267 V.
- D105 on KiCad D_SOD-123: pad 1 is on the silkscreen-bar side (cathode) and the symbol has pin 1 = K. D106 pad map was confirmed by fields_pads_check. DNP flags are set on R140, D105 and D106.
- Values, LCSC and MPN of all 22 refs match the intent (fields_pads_check PASS, re-run). Cap voltage 16 V on nets of 5.2 V max.
- C152 is the 100 nF bypass at pin 8 (tlv7022 p.24). The DDF package has no exposed pad (p.4), and no pin is left unconnected.

## What I could not verify
- NTC part, beta and tolerance (R-018). TLV7022 VOL at 52 uA. REGN rise time and whether REGN actually collapses during an MPPT sweep. LM74800 turn-on time compared with the 5 to 17 ms release.
- Sheet 10 / 11 topology: whether CHG_BUS is live at night, which decides the consequence of M4(b).
- Maker datasheets and TCR of R146 / R147 / R148, and the RT vs AT family mismatch.
- The J101 top-entry pin-1 position. The SOT-23-8 copper-lcsc footprint pad geometry (I relied on the footprints.md audit).

## Checks of the checkers
- ERC re-run (kicad-cli 10, --severity-all): 6 violations, identical to the stored `erc.json`. Copper verify agrees.
- netlist_diff.py re-run: 0 differences. The stored `netlist_diff.txt` says "RESULT: IDENTICAL", while my run without `--allow-unchecked-pads` says "INCOMPLETE". The guide 4 command uses that flag, so this is consistent, but the stored file does not record which flag was used.
- Faults I seeded into a copy of the netlist: U104 pins 2 and 3 swapped (caught: MOVED x2, DIFFERENT); R168 changed to 3.3 M (caught: VALUE); D105 DNP removed (caught: DNP); D106 pads swapped plus R177 LCSC changed (fields_pads_check caught all 3, FAIL). netlist_diff does not compare LCSC or MPN. Only the sheet-local fields_pads_check does.
- sch_style_check re-run: PASS, 0 findings. I did not seed a fault into it this round. The guide claims it was seeded on 5 Dec.
- No checker covers trip-point tolerance (M1) or the shared-tap cross-coupling (L1). The calc is the only gate, and it is nominal-only.

## Cold-read grades
| Q | Grade | Why / what on the drawing misled the reader |
|---|---|---|
| q1 | correct | Nets, parts and I/O match the intent. The only slip, "Q112 gate", comes from note 7 / the OUT note: the net goes to R185 (L2). |
| q2 | correct | The divider, taps, filters, hysteresis and wire-OR all match. The trip table is the calc's nominal one; worst case is wider (M1). |
| q3 | correct | It matches the intent and note 6. Note 6 itself is incomplete (MPPT-sweep HIZ and ADC-powered REGN), so the reader inherited the gap (M4). |
| q4 | correct | The protection list matches the intent, including the fact that the lead protection is not fitted and J101 pin 2 is unprotected. |
| q5 | correct | All three items are real. The guess that "1206 probably gives room for the fault voltage" is the reader's own (the intent sizes 1206 for 95 mW dissipation). |
| unclear | unclear | Two items are drawing defects: what the "7" next to A1_CHG_EN means (L3), and the R176 / CHG_TS1_COLDF wiring at PDF zoom. The rest are genuine design unknowns (NTC, REGN rise, VOL, sheets 07 / 11 not drawn). Under guide 4, each unclear is a defect. |

## Scores
- Electrical correctness 7/10: every pin and net is right, but the window is not guaranteed inside 0 to 45 C at worst case.
- Protection and safety 4/10: the lead and return wire are unprotected against pack +, a single string fault removes both packs' cuts, and the enable is released at each REGN start.
- Thermal 9/10: under 1 mW everywhere (recomputed for the string, divider and pull-up).
- Manufacturability 7/10: standard SOT-23-8, 0603 and 0402 parts; 6.8 M and 9.09 k / 226 k are not anti-sulfur (exception 21).
- Testability and bring-up 4/10: no test pads on the three analog nodes; bring-up depends on resistor pads and TP310 on an undrawn sheet.
- Documentation and traceability 6/10: dense, sourced notes, but note 6 is incomplete, PWR-006 wording is stale, and the A1_CHG_EN reader is misnamed.
- Schedule realism 2/10: per mega prompt 15, Gate 3 and the order were due on 8 Dec. On 9 Dec, sheets 09 to 18 and 01 / 02 are still undrawn.
