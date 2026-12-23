NOT FIT to close sheet 16_pi_supply for Gate 2. Findings: 0 CRITICAL, 2 HIGH (1 new, 1 carried), 9 MEDIUM (3 new, 6 carried), 10 LOW (4 new, 6 carried). Interim ERC: 5 items PENDING on this sheet (expected), 0 unexpected from this sheet.

# Critic, schematic sheet 16_pi_supply, round 2 (9 Dec 2026)

Scope: `kicad/dome-a-core/16_pi_supply.kicad_sch` (commit 0d3a862), `out/schematic/16_pi_supply.pdf`, the checks in `out/sch/16_pi_supply/`. Compared against `state/intent/B10_pi.yaml`, `state/schematic/sheet_assignment.yaml`, SPEC, calcs, datasheet PDFs, DECISIONS, PLAN and RISKS. I used the artifacts only. I edited nothing outside `state/CRITIC/`. Side effect: one Copper `render` call overwrote `kicad/dome-a-core/copper-out/render/dome-a-core-16_pi_supply.png`, an untracked tool output file.

## Interim ERC (re-run with kicad-cli 10.0.7 on the whole hierarchy: 1 error / 7 warnings; Copper verify gives 1 / 7, no new items, and the two agree)

| Item | Status | Evidence |
|---|---|---|
| PENDING isolated_pin_label SL_SW_EN -> resolves on sheet 17 | expected | sheet_assignment.yaml lines 836-837 (`SL_SW_EN: - 17_starlink` under 16_pi_supply) |
| PENDING isolated_pin_label AM_EN -> resolves on sheet 18 | expected | lines 812-813 |
| PENDING isolated_pin_label BTN_LED -> resolves on sheet 18 | expected | lines 814-815 |
| PENDING isolated_pin_label PWRBTN_A -> resolves on sheet 18 | expected | lines 832-833 |
| PENDING isolated_pin_label PWRBTN_B -> resolves on sheet 18 | expected | lines 834-835 |
| isolated_pin_label SL_IMON; pin_not_driven U465.6 | sheet 15 items (pending sheet 17), not from this sheet | RISKS sheet 15 |
| pin_to_pin U502.15 / #FLG1101 | sheet 15 / 11 item, not from this sheet | RISKS sheet 15 r2 item 10 |

This sheet raises no power_pin_not_driven. +5V_PI and PI_3V3 carry flags at the points `pwr_flag_needed` names (lines 981-986). PI_5V_ANODE carries a third, local flag (carried L, RISKS s16 item 1).

## Findings

| ID | Sev | Scope | Carried | Finding | Evidence | Fix / what settles it |
|---|---|---|---|---|---|---|
| H1 | HIGH | design | no | Nothing protects +5V_PI against overvoltage. One single fault puts the battery bus on the Pi: a shorted U1001 high-side FET, an open R1004, R1002 or R1020 (three solder joints in the top leg, two of them 0402), or a shorted R1003. U1001's OVP and UVP sense only the FB pin. When FB is pulled to 0 V, OVP never trips and the buck drives toward VIN. The LM74700 has no overvoltage function, and nothing else sits on +5V_PI. | TPS56837 SLVSGM3B 6.3.5 / 6.3.6 p.15: OVP at 125 % "of the target voltage", UVP at 65 % via FB; OVP turns both drivers off (no crowbar). LM74700-Q1 Table 5-1 p.3: VCAP, GND, EN, CATHODE, GATE, ANODE; there is no OV pin. Note 6: "Nothing else sits on +5V_PI". `grep JP1002\|TP1001 out/BRINGUP.md` returns nothing, so no bring-up step proves the buck into TP1001 before JP1002 is fitted. The Pi's absolute input maximum is NOT ON FILE (r1 "could not verify"). VBAT_SYS is 9.2-14.6 V, with a 26.0 V clamp. | The only computer can be destroyed. An assembly tombstone on R1004 or R1020 does it at first power-up. A cracked joint or a failed high-side FET does it in the field. Owner decision: add an OV cut on +5V_PI, or accept it in DECISIONS with an FMEA row. Options are an ideal-diode or eFuse part with an OV input, or a TVS plus fuse crowbar. Minimum: a BRINGUP step that fits JP1002 only after TP1001 reads 5.071-5.245 V into a dummy load. |
| H2 | HIGH | design | yes (RISKS s16 item 8) | The Pi 5 V path still has no fallback, and nothing on the board detects the body-diode state. The drawing states this in note 3. | B10 has no bypass across Q1001 and no pads on PI_5V_ANODE or +5V_PI. pi_rail.md lines 262-263. | Owner: DNP bypass, external-module pads, or accept in DECISIONS. |
| M1 | MEDIUM | drawing | no | Note 6 misquotes the datasheet. It says "Gate pump at least 8 V at a 5.2 V anode (LM p.7)". The datasheet row is at V(ANODE) = 3.2 V. No row covers a 5 V anode. The wrong quote makes the open H2 bench item (VCAP at a 5 V anode) look closed. | LM74700-Q1 SNOSD17G p.7: "Charge pump voltage at V(ANODE) = 3.2 V, I(VCAP) <= 30 uA, 8 V min". Sheet text note 6 (PDF line "6. IDEAL DIODE"). | Quote 3.2 V and state that 5 V is not characterised: bench item. |
| M2 | MEDIUM | drawing | no | The sheet never states the switching frequency (500 kHz) or that Eco-mode is fixed by the part number. R1001 appears only as "10k" with ILIM-1 in note 4. This caused cold-read unclear item 3, and the reader could not check L1001 or COUT against fSW. | `grep "500 kHz"` on the PDF text: 0 hits. TPS56837 Table 6-1 p.13 (10 k = 500 kHz, ILIM-1). p.1: "TPS56837 operates at Eco-mode". | Add a caption at R1001: "MODE 10.0 k: 500 kHz, ILIM-1 (Table 6-1 p.13); light-load mode Eco, fixed by the part number (p.1)". |
| M3 | MEDIUM | design | no | C1013 (VCAP) is a nominal 0.1 uF X7R 0603 50 V part. The LM74700 recommended minimum is 0.1 uF from VCAP to ANODE. Tolerance alone (-10 %) puts C1013 at 90 nF, and it runs at 10.8-13.9 V of DC bias. Note 6's ">= 10 x Ciss" uses Ciss 6020 pF max, which BSC014N04LS specifies at VDS 20 V. Ciss is higher at VDS near 0 V, which is where an enhanced ideal-diode FET sits. No DC-bias curve for CC0603KRX7R9BB104 is on file. | LM74700 p.5 ROC "CATHODE, VCAP to ANODE 0.1 uF min"; p.7 charge pump on / off 10.8-13.9 V. BSC014N04LS Table 5 (Ciss 4300 / 6020 pF at VDS = 20 V). Best practice C20. | Calculate with the maker's DC-bias curve. If C1013 is under the minimum, choose a larger value and re-run the body-diode start time (note 7 scales with C). |
| M4 | MEDIUM | design | yes (RISKS s16 item 9) | PI_3V3 enters at J1001.11 with no series element. A short on any of its pins takes down the Pi. | sch_read nets PI_3V3 (r1 M1). | Owner: series part or accept. |
| M5 | MEDIUM | design | yes (RISKS s16 item 10) | The header voltage is 4.880 V worst case at 5 A, which fails MEC-001c / SPEC ">= 5.0 V at 5 A". No ruling is recorded. | Note 5; SPEC 1.3. | Owner ruling with D-038. |
| M6 | MEDIUM | design | yes (RISKS s16 item 11) | The 18 mV margin under 5.25 V leaves out the Eco-mode light-load offset, load steps and regulation. | pi_rail.md line 86; note 5. | Read Fig. 7-3 / 7-4 p.21 into the calc; bench test. |
| M7 | MEDIUM | design | yes (RISKS s16 item 12) | No calc shows U1001 Tj <= 130 C. The result rests on a layout item that has no requirement ID. | Note 3 (137 C FAIL on the JEDEC board). | Write the layout requirement and re-run the calc at layout. |
| M8 | MEDIUM | design | yes (RISKS s16 item 13; PLAN exception 10) | Between 5 A and 9.8 A nothing trips. L1001 can reach 134 C against its 125 C rating, and the harness runs at 163 %. | Note 4. | The owner accepted this; it stands. |
| M9 | MEDIUM | design | yes (RISKS s16 item 14) | The intent still marks the L1001 alternative as an OPEN decision. | B10_pi.yaml line 32; note 4. | D-entry. |
| L1 | LOW | drawing | no | Note 7 covers only the Pi off or halted. It does not cover the Pi booting: PI_3V3 is then up, the GPIOs sit at reset defaults (NOT ON FILE), and only the pull-downs hold the enables low. The cold reader concluded "until the Pi runs PI_3V3 is off", which is wrong (q3). | Note 7 text. B10_pi.yaml J1001 note ("4.7 k pull-down sized against a pull-UP of 37 k minimum"). rpi5.md 6. | Add the boot case to note 7: PI_3V3 on, GPIO defaults unknown, pull-down vs 37 k pull-up. |
| L2 | LOW | drawing | no | The J1001 caption says "14 / 15 = bare panel-button contacts to the Pi's J2 pads (separate 2-wire tail, not the header)". That reads as if they are not on J1001 at all. The GPIO map lists circuit numbers without signal names. | Cold-read unclear items 1 and 2. | Rewrite as "J1001.14 / .15 at the board end; at the Pi end they leave the 2x20 housing as a 2-wire tail to J2", and put the signal name beside each GPIO in the map. |
| L3 | LOW | drawing | no | C1010's value text reads "0.1 uF 50 V". Every other capacitor on the sheet shows dielectric and package. Its 0603 GCJ part is named only in the input-capacitor caption. | Render; cold-read unclear item 6. B10 C1010 value "0.1 uF 50 V X7R 0603". | Show "X7R 0603 soft-term" on the part. |
| L4 | LOW | design | no | The J1001 and Q1001 Value fields hold prose ("Micro-Fit 3.0 dual row ... 22 AWG)", "40 V, 1.9 mohm max at 4.5 V, TDSON-8"), not a part value. That prose lands in the BOM Value column. | Exported netlist `<value>` for J1001 and Q1001. The intent value strings drive netlist_diff. | Intent owner: a short value (MPN) plus a Description field. |
| L5 | LOW | design | yes (RISKS s16 item 1) | A local PWR_FLAG on PI_5V_ANODE is not in `pwr_flag_needed`. | sheet_assignment.yaml lines 965-986. | Owner. |
| L6 | LOW | design | yes (RISKS s16 item 2) | The intent wording for TP1005 says "0 V = buck held off". | B10 line 116. | D-entry. |
| L7 | LOW | design | yes (RISKS s16 item 4) | The working-voltage rating of R1023 and R1022 is NOT ON FILE. | Note 9. | File the maker page. |
| L8 | LOW | design | yes (RISKS s16 item 15) | Five 50 V MLCCs reach 52 % at the 26.0 V clamp, and no exception covers them. | Note 9. | Owner. |
| L9 | LOW | design | yes (RISKS s16 item 16) | TP1001-TP1005 are in the BOM with no LCSC number. TP1001 is not marked dnp. | Netlist fields. | Intent D-entry. |
| L10 | LOW | design | yes (RISKS s16 round-2 status) | The intent JP1002 note is stale ("becomes about 17 mV", "calc must be re-run"). | B10 line 87 vs pi_rail.md line 86. | D-entry. |

## Cold-read grades (the reader saw only the PDF)

| Q | Grade | Why |
|---|---|---|
| q1 | correct | I/O, sheet references, the six GND circuits, PI_3V3 users (06, 15, R416 / R446) and test pads all match the intent and the exported netlist. |
| q2 | correct | Path, values, set point 5.158 V (5.071-5.245 V), current limit, link, FET, per-circuit currents and the 4.880 / 5.232 V figures match B10 and pi_rail.md 3a. I recomputed them. |
| q3 | wrong | Thresholds (11.85 / 10.44 V), soft start, JP1001 and PG are right. "Until the Pi runs ... PI_3V3 is off and every GPIO line reads low" is wrong: during boot PI_3V3 is on, and the lines are held only by the pull-downs against unknown default pulls. Note 7 covers only off / halted (L1). |
| q4 | correct | Every protection the reader names exists, with the right numbers (14 mV at EN, OVP 125 %, TSD 165 C, hiccup 49 ms). It does not see that OVP is blind to an open FB top leg (H1); the drawing does not say so. |
| q5 | correct | The EN-to-ANODE tie, the JP1002 link, the split FB top leg, RMODE vs TI 30.1 k, FET RDS(on) below TI's window and the L1001 134 C figure match the intent. |
| unclear | unclear | 9 items. Drawing-fixable: 1 and 2 (L2), 3 (M2), 6 (L3). Design-open: 7 (H2), 8 (H1 / M8), 9 (M7). Cross-sheet, expected: 4 and 5. |

## What I verified and found correct
- Netlist: kicad-cli netlist export plus `netlist_diff.py --refs 16_pi_supply`: 40 parts, 107 pins, 0 differences. INCOMPLETE only for Q1001 pad order, which `fields_pads_check.py` covers (PASS on my export). `sch_style_check.py`: PASS, 0 findings. All three match the stored outputs.
- U1001 pins 1 EN, 2 FB, 3 AGND, 4 PG, 5 SS, 6 SW, 7 BOOT, 8 VIN, 9 PGND, 10 MODE match TPS56837 Table 4-1 p.3. U1002 pins 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE match LM74700-Q1 Table 5-1 p.3; EN to ANODE is TI's "always ON" option. Q1001 pins 1-3 S, 4 G, 5-8 D. Source is on the buck side and the body diode points toward the Pi (rendered glyph).
- J1001 per-pin nets match the intent table. The footprint Molex_Micro-Fit_3.0_43045-2000_2x10 has pads 1-10 in one row and 11-20 in the next (pad 1 at 0,0; pad 11 at 0,3), consistent with the drawn Top_Bottom symbol.
- Set point: 0.6 x (1 + 75958.9 / 10000) = 5.158 V; with VFB 0.591-0.609 V (p.5) the range is 5.07-5.25 V. EN: start 11.85 V, stop 10.44 V (Ip 1 uA, Ih 3 uA, VEN 1.18 / 1.07 V, p.5). TP1005 = 0.0988 x VBAT_SYS + 38.6 mV. SS 4.7 ms (47 nF x 0.6 V / 6 uA). Hiccup 10.5 x tSS = 49 ms (p.6). MODE 10 k = 500 kHz, ILIM-1, 6 / 7.2 / 8.5 A (Table 6-1 p.13, p.5).
- Q1001: VGS +/-20 V, VGS(th) 1.2-2.0 V, RDS(on) 1.9 mohm max at 4.5 V (BSC014N04LS Tables 2 and 4). LM74700 GATE-ANODE abs max 15 V, ANODE operating 4-60 V (p.5-6), so a 5.07 V anode is inside the range. ANODE (C1017) and CATHODE (C1006 + C1005) capacitance minimums are met.
- The round 1 drawing fixes are on the sheet: FET glyph, R1001 on its own GND, 14 mV at EN, R416 / R446 named, footprint-audit pointer, MEC-001c named, L1001 134 C stated.

## What I could not verify
- The Pi 5's absolute input maximum (decides how bad H1 is) and the J2 electrical levels.
- The LM74700 charge pump at a 5 V anode, and the C1013 DC-bias value (M3).
- Note 7's 2.7 ms typ / 5.8 ms worst body-diode time. My estimate, from the VCAP charge time to UV release, is 0.1 uF x 6.6 V / 300 uA = 2.2 ms typ and 0.11 uF x 7.7 V / 162 uA = 5.2 ms worst (p.7). The author's assumptions are not shown on the sheet.
- Whether the TPS56837 UVP is armed during soft start. The datasheet does not say, so how long the Pi sees the bus in an H1 fault is unbounded on paper.
- Physical row orientation of J1001 against the mating face. I relied on the footprints.md audit.

## Checks of the checkers
- I seeded faults into copies of my exported netlist (out/tmp/critic, deleted afterwards):
  - (a) U1002 EN / CATHODE swapped, (b) J1001 10 / 11 swapped (5 V onto the 3V3 circuit), (c) Q1001 S1 / D5 swapped: netlist_diff reported DIFFERENT and fields_pads reported FAIL for all three.
  - (d) R1003 value changed to 1 %: netlist_diff caught it; fields_pads passed it.
  - (e) C1013 LCSC changed: netlist_diff did not see it (INCOMPLETE, no difference); fields_pads FAIL. This is the known netlist_diff gap (sheet 03 H4), still covered only by the per-sheet script.
- ERC: kicad-cli and Copper verify both give 1 / 7, the same as the stored `out/sch/16_pi_supply/erc.json`.
- No checker covers single-fault overvoltage on an output (H1). Nothing in the gate set could have failed on it.

## Scores
- Electrical correctness 8/10: nets, pins and dividers are exact. The VCAP minimum is unproven, and one datasheet quote is wrong.
- Protection and safety 4/10: one open resistor or a shorted high-side FET puts 9-15 V on the only computer. No fallback. Nothing trips between 5 A and 9.8 A.
- Thermal 5/10: U1001 depends on an unspecified layout. The body-diode state is unbounded. L1001 is over its rating in the exception band.
- Manufacturability 6/10: J1001 is hand-fit, the MLCCs use standard termination, there are part-less BOM lines, and Value fields hold prose.
- Testability and bring-up 6/10: the pads and the link exist, but BRINGUP.md has no Pi-buck step that uses them.
- Documentation and traceability 7/10: dense and mostly right, but it misquotes LM74700 p.7, omits fSW, and leaves out the boot case.
- Schedule realism 3/10: the Dec 8 Gate 3 / order date has passed. Sheets 01, 02, 17 and 18 are not drawn, and Gate 2 is unsigned.
