NOT FIT to close sheet 16_pi_supply (round 2 needed before Gate 2). Findings: 0 CRITICAL, 1 HIGH, 7 MEDIUM, 10 LOW. Interim ERC items: 5 PENDING on this sheet (expected), 0 unexpected from this sheet.

# Critic, schematic sheet 16_pi_supply, round 1 (9 Dec 2026)

Scope: `kicad/dome-a-core/16_pi_supply.kicad_sch`, `out/schematic/16_pi_supply.pdf`, the checks in `out/sch/16_pi_supply/`, against `state/intent/B10_pi.yaml`, `state/schematic/sheet_assignment.yaml`, SPEC, calcs, datasheets, DECISIONS, PLAN exceptions. Artifacts only. Nothing edited outside `state/CRITIC/`.

## Interim ERC (kicad-cli 10.0.7 re-run, whole hierarchy: 1 error / 7 warnings; Copper verify 1 / 7, the two agree)

| Item | Status | Evidence |
|---|---|---|
| PENDING isolated_pin_label SL_SW_EN -> resolves on sheet 17 | expected | sheet_assignment.yaml lines 836-837 (`SL_SW_EN: - 17_starlink` under 16_pi_supply) |
| PENDING isolated_pin_label AM_EN -> resolves on sheet 18 | expected | sheet_assignment.yaml lines 812-813 |
| PENDING isolated_pin_label BTN_LED -> resolves on sheet 18 | expected | lines 814-815 |
| PENDING isolated_pin_label PWRBTN_A -> resolves on sheet 18 | expected | lines 832-833 |
| PENDING isolated_pin_label PWRBTN_B -> resolves on sheet 18 | expected | lines 834-835 |
| isolated_pin_label SL_IMON, pin_not_driven U465.6 (SL_IMON) | sheet-15 items, pending sheet 17 | lines 755-756 |
| pin_to_pin U502.15 / #FLG1101 | sheet-15 item, carried there | not this sheet |

No power_pin_not_driven on this sheet. The power_pin_not_driven on U1002.6 was suppressed by a PWR_FLAG on PI_5V_ANODE that `pwr_flag_needed` does not list (L7).

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | no | The Pi 5 V path has no fallback. If U1001, U1002 or Q1001 is dead on arrival or fails, the station loses its only computer. If U1002 does not enhance Q1001, Q1001 carries 5 A through its body diode. Nothing detects that state: PG sits on the buck side, ahead of Q1001. | Mega prompt 7 item 13c ("if no, flag it HIGH"), 16.4. B10 intent has no bypass part across Q1001 and no landing pads on PI_5V_ANODE or +5V_PI for an external 5 V module. TP1001 is on PI_5V_BUCK, so with JP1002 out it cannot reach the Pi. Body-diode state: pi_rail.md lines 262-263 (183-258 C steady state; 130 C after 40-52 s). LM74700 p.6: VCAP-ANODE UV release is 7.7 V max. The pump is guaranteed >= 8 V only at a 3.2 V anode, with no row at 5 V (pi_rail.md concern 8). | Owner decision. Option A: a DNP 2512 bypass from PI_5V_ANODE to +5V_PI (gives up backfeed blocking only). Option B: 5 A pads on PI_5V_ANODE for an external 5 V module. Option C: accept the single point of failure in DECISIONS. Bench: measure VCAP-ANODE at a 5.0 V anode on board 1. |
| M1 | MEDIUM | design | no | PI_3V3 comes onto the board at J1001.11 with no series element. A short on any of its 15 pins takes down the Pi's 3.3 V rail, and so the Pi. | `sch_read nets PI_3V3`: C155, C469, C502, C507, J1001.11, R416, R446, TP1003, U106.5/.8, U465.7/.8, U501.6, U502.16/.2. Four of these are MLCCs; R416 / R446 bias off-board wing NTC lines. Mega prompt 7 item 8: "Short on any output does not take down the MCU" (the Pi is now the MCU). | Owner ruling: a series PTC, resistor or ferrite at J1001.11 (check the drop at the bus-A load), or accept it in DECISIONS. |
| M2 | MEDIUM | design | no | The worst-case Pi header voltage is 4.880 V at 5 A. That fails SPEC "stays >= 5.0 V at 5 A" (MEC-001c, mega prompt 13d). No ruling is recorded. Note 5 and D-038 name only PWR-007. | SPEC.md line 83; requirements.json MEC-001c (passes false). `grep MEC-001c DECISIONS.md PLAN.md RISKS.md` returns nothing. pi_rail.md 3a pick: 4.880 V worst, 5.058 V typical. | Owner rules MEC-001c alongside the D-038 PWR-007 text. Note 5 names MEC-001c. |
| M3 | MEDIUM | design | no | The 18 mV margin under the 5.25 V ceiling leaves out ripple, load-step overshoot, the Eco-mode light-load offset and load/line regulation. Note 5 states "5.232 V max at no load" without saying so. | pi_rail.md line 86 ("Not included ... output ripple, load-step overshoot and undershoot, the Eco-mode light-load offset, line and load regulation"). TPS56837 6.4.2 (Eco-mode keeps the on-time at light load). Table 7-1 p.17: TI's own target is +/-5 % for an 8 A step. 3a says ripple is 9.6-15 mV p-p. | Read Fig. 7-3 / 7-4 (p.21) into the calc. Bench: Pi pins at 0 A in Eco-mode and a 0-5 A step on board 1. Add the exclusion to note 5. |
| M4 | MEDIUM | design | no | U1001 meeting the 16.5 limit (Tj <= 130 C) is not shown. The bounds are 77 C (TI EVM, 30 C/W) to 137 C FAIL (JEDEC, 95 %). The result depends on PGND vias and pours, which no numbered layout requirement covers yet. | pi_rail.md table lines 301-310. TPS56837 5.4 p.5 (RθJA 68.1 C/W without vias; 30 C/W EVM). Layout guidelines p.23 items 1-3, 12-14. | Give the "PGND via array, VIN / PGND pours, 4 layers" its own layout requirement ID with numbers. Re-run the thermal calc at layout. |
| M5 | MEDIUM | drawing | no | Q1001 is drawn as a box with S/D/G pin names: no MOSFET glyph and no body diode. In an ideal-diode stage the body-diode direction is the point of the circuit. Sheets 03, 11 and 12 use real FET glyphs. | Render crop at x 230-400; `sch_read pins Q1001` (lib `copper-lcsc:BSC014N04LS_C2760081`, all pins passive). Best practice A7. Mega prompt 18.2 ("drawn the way its datasheet reference schematic draws it"; LM74700 Fig. 10-1 p.16 shows the FET glyph). | Use an N-MOSFET glyph with body diode, pins 1-3 S, 4 G, 5-8 D, as on sheet 03. Keep footprint, MPN and LCSC. |
| M6 | MEDIUM | drawing | no | The cold read returned 11 "unclear" items. Section 18.4 counts each one as a readability defect. Several can be fixed on this sheet. (a) J1001's per-circuit rating (3.5 A Micro-Fit, 22 AWG) and the Pi-end C-Grid 3 A are not visible; the Rating field is hidden. (b) Nothing says where VBAT_SYS is protected (D301 on sheet 15, pack fuses on sheets 11-14). (c) Nothing says that no other block watches PI_5V_PG. (d) The Q1001 body-diode state has no stated detection or limit. (e) The L1001 alternative is still marked "OPEN" on a Gate 2 drawing. | Cold-read "unclear" list, items 1, 2, 7, 8, 10, 11. Intent L1001 note: "OPEN decision (F-36)". | Edit the notes and J1001's visible text. Close or log the L1001 decision. Re-run the cold read with a new reader. |
| M7 | MEDIUM | design | no | Owner-accepted exception 10 leaves nothing to trip between 5 A and 9.8 A. In that band a damaged harness runs at up to 163 % of the C-Grid rating, and L1001 runs at 134 C against its 125 C rating, with no time limit. The owner's decision stands; this states the risk plainly. Notes 3 and 4 give L1001 as 71 C and do not show the 134 C overload figure. | PLAN.md exception 10 (accepted at Gate 1). mwsa1004s-3r3mt.md line 26: -40 to +125 C including self-heating. Sheet notes 3 and 4. | Add the 134 C figure to note 4. Nothing else unless the owner reopens it. |
| L1 | LOW | drawing | no | The UV-cut note says the 3.0 V dish dip "reaches EN as only 0.14 V". 0.14 V is the bus-equivalent figure. At the pin it is about 14 mV. The cold reader repeated the error. | pi_uv_cut.md line 68 ("in volts of bus"). Recompute: 3.0 V x 0.0988 x (1 - exp(-0.46 / 9.6)) = 13.9 mV at EN. | Reword: "0.14 V bus-equivalent (14 mV at EN)". |
| L2 | LOW | drawing | yes (RISKS s16 item 3) | Note 5 and RISKS item 3 say JP1002's 5 mV is not in calc 3a. pi_rail.md line 86 says the worst drop includes JP1002 (5.1 mV). My recompute reaches 3a's 191 mV only with the link included. So the margin may be 18 mV, not 13 mV. The documents contradict each other. | Recompute: 22 AWG 0.1 m at 60 C = 6.13 mΩ. Plus 15 + 20 mΩ contacts = 41.1 mΩ per circuit. Two +5 V circuits = 20.6 mΩ, six GND = 6.9 mΩ, board copper 4 mΩ: loop 31.4 mΩ, 157 mV at 5 A. Plus FET 29 mV = 186 mV; plus link 5.1 mV = 191 mV. The 3a script is not in pi_rail.py, so not verified at source. | The calc owner states in 3a whether the link is included. Correct note 5 and RISKS item 3. |
| L3 | LOW | drawing | no | The J1001 note says PI_3V3 supplies "the bus-A parts on sheets 06 and 15". It also feeds R416 (sheet 13) and R446 (sheet 14), the wing NTC bias. | `sch_read nets PI_3V3`; sheet_assignment.yaml rails for 13_dock_r and 14_dock_l list PI_3V3. | Name sheets 06, 13, 14, 15. |
| L4 | LOW | design | no | Note 9 cites "PLAN exception 9" for C1007-C1009, C1015 and C1016 at 52 % of 50 V at the 26.0 V clamp. Exception 9 covers standard termination only. Exception 18's R6 list names PV-side ceramics, not these five. The intent comment says "Needs a decision". | PLAN.md exceptions 9 and 18. B10_pi.yaml lines 41-44. Mega prompt 16.1 (ceramics <= 50 %). | Owner adds them to an exception, or the note's citation is corrected. |
| L5 | LOW | drawing | no | R1001 (MODE) is drawn returning onto the input-capacitor PGND return line at C1010. That contradicts note 14 (AGND island, single point) and TI Fig. 7-1 (MODE resistor to AGND). Whoever lays it out will read it as PGND. | Render crop at x 20-250, y 25-110. TPS56837 Table 4-1 p.3 (AGND "Connect to PGND plane at a single point"), p.23 item 13. | Draw R1001 to its own GND symbol next to AGND pin 3, as R1003, R1007 and C1012 are drawn. |
| L6 | LOW | design | no | TP1001-TP1005 are in_bom=yes with no LCSC or MPN. TP1001 is "NOT POPULATED" in the intent but not marked dnp. The BOM will carry part-less lines. This is the same class of finding as sheet 03 M5 (TP203). | `.kicad_sch` symbol flags (in_bom yes, dnp no). Netlist fields (LCSC None). B10_pi.yaml TP1001 note. | Mark TP1001 dnp in the intent (D-entry). Exclude the copper-only pads from the BOM. |
| L7 | LOW | design | yes (RISKS s16 item 1) | A local PWR_FLAG on PI_5V_ANODE is not in `pwr_flag_needed`. That breaks guide 3.3 ("pwr_flag nowhere else") and best practice A8. Still open. | sheet_assignment.yaml `pwr_flag_needed` lists only +5V_PI and PI_3V3 for this sheet. U1002.6 ANODE is typed power_in (KiCad `Power_Management:LM74700`). | Owner adds PI_5V_ANODE to `pwr_flag_needed`, or a local symbol types ANODE as passive. |
| L8 | LOW | design | yes (RISKS s16 item 2) | The intent still says TP1005 "0 V = buck held off". Just below the stop level EN reads about 1.0 V. | B10_pi.yaml line 116. Recompute: 0.0988 x 10.4 V + 39 mV = 1.07 V. | Correct the intent text by D-entry. |
| L9 | LOW | design | yes (RISKS s16 item 4) | The working-voltage rating of the R1023 (23.3 V across it) and R1022 (21 V) 0402 parts is not on file. The distributor listings for the 0402WGF series show 50 V: 47 % if confirmed. | LCSC listing, e.g. https://www.lcsc.com/product-detail/C25775.html. Not a maker datasheet. | File the UNI-ROYAL datasheet page. |
| L10 | LOW | drawing | yes (RISKS s16 item 5) | The J1001 note still says "CONFIRM ON FOOTPRINT". The footprint audit already passes the numbering: circuit 1 in the row next to the pegs, k + 10 above k. The stale text made the cold reader report the pinout as unconfirmed. | footprints.md line 183 and the J1001 section at line 493 (SD-43045-001 p.1). | Replace with "numbering checked, footprints.md J1001". Close RISKS item 5. |

## Cold-read grades (reader saw only the PDF)

| Q | Grade | Why |
|---|---|---|
| q1 | correct | I/O, sheet refs, GND circuits, J2 tail and test points all match the intent. One wrong detail: "PI_3V3 supplies bus-A parts on 06 and 15" omits sheets 13 / 14. The reader copied it from the J1001 note (L3). |
| q2 | correct | Path, parts, set point 5.158 V (5.071-5.245 V), losses and currents match B10_pi.yaml and pi_rail.md 3a. "4.880 V worst" follows note 5, whose link statement is in doubt (L2). |
| q3 | correct | EN divider thresholds recomputed (11.85 / 10.44 V). SS 4.7 ms, gate-pump delay, EN tied to ANODE, GPIO pull-downs, PG to TP only and JP1001 all match the intent. |
| q4 | correct | The listed protections match the intent. One error from the drawing: "dip reaches EN as only 0.14 V" (actually 14 mV at EN, L1). TPS56837 internal OVP (125 %) and thermal shutdown are not on the sheet, so the reader could not name them. |
| q5 | correct | JP1002 link, loop-injection R1004 / R1005 and the raised set point are read correctly. "May also serve as a current-sense point" is a guess: the drawing does not say the 1 mΩ part is a link only. |
| unclear list | unclear | 11 items. Per 18.4 each is a defect. Drawing-fixable: J1001 "CONFIRM ON FOOTPRINT" (L10), connector rating and gauge not visible, VBAT_SYS protection location, PG use (M6). Design-open: R1023 / R1022 ratings (L9), D-038 / MEC-001c (M2), U1001 137 C (M4), body-diode state (H1), L1001 alternative (M6). Expected: ERC pending for sheets 17 / 18. |

## What I verified and found correct
- Netlist: kicad-cli netlist exported and `netlist_diff.py --refs 16_pi_supply`: IDENTICAL, 40 parts, 107 pins. `fields_pads_check.py`: PASS. Style checker: PASS, 0 findings. Same as the stored outputs.
- U1001 pins 1 EN, 2 FB, 3 AGND, 4 PG, 5 SS, 6 SW, 7 BOOT, 8 VIN, 9 PGND, 10 MODE match TPS56837 Table 4-1 p.3. U1002 DBV pins 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE match LM74700-Q1 Table 5-1 p.3. Q1001 pins 1-3 S, 4 G, 5-8 D; the footprint's EP is numbered 8 (drain), so the drain tab is not orphaned.
- Q1001 orientation is correct: source on the buck side, drain on the Pi side, so the body diode points toward the Pi. VCAP capacitor goes to ANODE (p.5 ROC). ANODE 0.1 uF (>= 22 nF) and CATHODE 0.1 uF (>= 0.1 uF) are present.
- Set point: 0.6 x (1 + 75958.9 / 10000) = 5.158 V. Worst case with 0.1 % / 1 % parts and VFB 0.591-0.609 V (p.5): 5.071-5.245 V. Matches note 5.
- EN divider: start 11.85 V, stop 10.44 V (Ip 1 uA, Ih 3 uA, VEN 1.18 / 1.07 V, p.5). EN 5.05 V at 26 V with JP1001 fitted and 1 % worst case, under the 5.5 V recommended maximum (p.4). TP1005 formula 0.0988 x VBAT_SYS + 38.6 mV.
- SS: 47 nF x 0.6 V / 6 uA = 4.7 ms (Eq. 1 p.13, ISS p.5). Hiccup 10.5 x tSS = 49 ms (p.6). MODE 10 k = 500 kHz, ILIM-1, valley 6 / 7.2 / 8.5 A (Table 6-1, p.5). The L / C / R7 / C10 choices sit inside Table 7-2 (p.19) for 5 V at 500 kHz.
- VIN 26 V clamp = 81 % of 32 V abs max (p.4), covered by PLAN exception 22. BSC014N04LS VGS ±20 V against at most 13.9 V gate drive (LM74700 p.6); LM74700 asks for a VGS rating >= 15 V (p.5).
- Q1001, U1001, J1001 and JP1002 footprints are rows in the 20.2 audit (footprints.md lines 51, 54, 58, 99, 183).

## What I could not verify
- Pi 5 behaviour at the header: its absolute input maximum, J2 electrical levels, and USB-C backfeed into the Pi's own supply when both sources are on.
- The LM74700 charge-pump voltage at a 5 V anode (not in the datasheet).
- The Micro-Fit numbering on the drawing itself: the text extraction is ambiguous, so I relied on the author's rendered audit.
- Where the 3a script lives, so L2 rests on my recompute.
- R1023 / R1022 maker rating (distributor figure only).
- Sneak paths into an unpowered Pi through the bus-A parts on sheets 06, 13, 14 and 15 (PRT-014), and BTG7016A IN latch current on SL_SW_EN (sheet 17 is not drawn).
- Firmware halt threshold relative to the 10.44 V hard cut.

## Checks of the checkers
- Seeded into copies of the exported netlist (out/tmp/critic, deleted afterwards):
  - (a) U1001 EN / FB swapped, (b) Q1001 G / D swapped, (c) J1001 10 / 9 swapped: both `netlist_diff.py` (DIFFERENT) and `fields_pads_check.py` (FAIL) caught all three.
  - (d) R1023 value changed: netlist_diff caught it, fields_pads passed it.
  - (e) C1002 LCSC changed and (f) Q1001 footprint changed: netlist_diff said IDENTICAL; only fields_pads caught them. The netlist_diff gap is the one already carried as sheet 03 H4.
- Style checker on a copy with one wire end moved 0.4 mm off grid and R1003's MPN field renamed: FAIL, both caught.
- ERC re-run with kicad-cli and Copper: 1 / 7 on both, matching the stored figures.

## Scores
- Electrical correctness 8/10: netlist and pins are exact and the dividers recompute; the voltage window is unproven against ripple and transients.
- Protection and safety 5/10: no fallback on the only computer's supply, nothing trips between 5 A and 9.8 A (owner exception), PI_3V3 unprotected.
- Thermal 5/10: U1001 depends on layout not yet specified; the body-diode state is unbounded; L1001 is over rating in the exception band.
- Manufacturability 6/10: J1001 is hand-fit, the input MLCCs are standard termination, and the BOM carries part-less test-pad lines.
- Testability and bring-up 8/10: test points on the rail, EN, PG and the Pi side, a dummy-load pair and a removable link; no dedicated GND probe pad.
- Documentation and traceability 7/10: dense and mostly right notes; a few stale or wrong statements (L1, L2, L3, L10) and the MEC-001c conflict is not named.
- Schedule realism 3/10: the Gate 3 / order date (Dec 8) has passed; sheets 01, 02, 17 and 18 are not drawn and Gate 2 is unsigned.
