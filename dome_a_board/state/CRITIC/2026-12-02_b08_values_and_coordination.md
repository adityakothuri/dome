# CRITIC 2026-12-02: B08 sourced values and protection coordination calc

**Verdict: NOT FIT for Gate 1 sign-off as they stand. 0 critical, 2 high, 7 medium, 7 low.**
- Artifact 1 (B08 values): FIT for schematic capture once M4, M5 and L1, L2 are dealt with. Every value matches its cited source.
- Artifact 2 (coordination calc): FIT as a record that PRT-020 fails. NOT FIT as PRT-020 evidence or as a gate check: four PASS rows are not proven, the headline count is inflated, and the script misses 5 of 9 seeded faults.

Branch `overnight/2026-12-01`, commits 8e4ff3c (B08) and 752d7a4 (calc). Paper stage, no schematic, no board. Nothing outside `state/CRITIC/` was edited. Scratch copies under `out/tmp/critic/` were deleted.

## Grades

| Criterion | 1. B08 values | 2. Coordination calc |
|---|---|---|
| Readability | MINOR: values are right, comments above them still say TBD (L1) | MINOR: short answer is clear; "30 of 62" hides 6 real problems under duplicates (M1, M2) |
| Correctness | MINOR: all cited numbers verified; ADC filter is half of its source circuit (M4); AC-level capacitance loss left out (M5) | MINOR for arithmetic (reproduced bit for bit); four PASS rows should be FAIL or "not verified" (H2) |
| Placement | MINOR: C818 must sit at VREG_VIN pin 64 to make up C801 (M5); not recorded | MINOR: let-through widths (VLOAD 6.7 mm, port 5.2 mm, +5V_PI 4.6 mm outer 1 oz) are larger than the net `i` rows the floorplan was sized on |
| Layer count | n/a | n/a (widths are for 1 oz outer; SPEC 1.4 asks 2 oz, which halves them) |
| Field survival | MINOR: ADC reference shift eats PWR-028 margin (M4); non-sulfur-resistant 200 R in the reference path (L4) | SEVERE: the design it describes loses the station to a blown fuse on one held dish fault (H1); the calc says so honestly |
| Reuse | MINOR: one 4.7 uF part on four positions but two descriptions (L2) | MINOR: limits hard-coded, not wired to `intent_rules.py`, guards miss 5 of 9 seeds (M3) |

## Findings

### H1. PRT-020 fails for real, and the breaker maximum it rests on is not the worst case
- Reproduced: breaker maximum 10.39 A (`B12_starlink.yaml` R1201 2 mohm, R1202 49.9 R, R1204 36.5 k; LM74910-Q1 SNOSDE6C p.7: V(SNS_TH) 1.08 / 1.22 / 1.32 V, V(OFFSET) +/-2.1 mV; p.19 eq. 3). Plus Pi 2.24 A, AudioMoth 0.25 A, always-on 0.07 A at 12.0 V = 12.95 A. Fuse re-rating 94.4 % at 64 C (LPM p.2 curve, read on the rendered page: 110 % at -40 C, 95 % at 60 C, 85.5 % at 123 C). 12.95 / 9.44 = 137 %. LPM p.1: 135 % opens in 0.75 to 120 s. The breaker never acts. Real, not an artefact.
- Understated: `breaker()` (py line 120 to 125) stacks threshold, offset and resistor tolerance only. The same datasheet gives the sense-to-output scaling as 82 / 90 / 97 (V(GE_SET), p.7) and IMON accuracy +/-12.5 % at 20 mV (p.8). The calc lists this as item 17 "NOT ON FILE" and then uses 10.39 A as a hard maximum. If the 90 / 82 scaling spread applies to the ILIM path, the maximum is 11.30 A [my calc: (16.405 mV x 1.1 x 1.0202 x 1.0976 + 2.1 mV) / 1.974 mohm]. Then: J1201 is over its 10.5 A full figure, the SL_OUT 10.4 A row is short, and check A8 (fast-trip minimum 11.13 A above the breaker maximum) fails.
- Why it matters: one resistive fault at the dish plug with one pack on the bus ends in a blown F301. Station dead until a visit. Blank-MCU fallback (N3) already runs at 107 % of the hot fuse with no fault.
- Settles it: owner ruling on D-012 item 2 and on the calc's section 7 before Gate 1; TI answer (or bench sweep of 5 parts) on the breaker's total tolerance; bench tests B1, B3 and the pack-into-electronic-load test the calc names.

### H2. Four PASS rows are not proven
| Row | Stored | Problem | Evidence |
|---|---|---|---|
| C-J1201-LET-FULL | 10.39 <= 10.50 PASS | 0.11 A (1 %) margin on a maximum that leaves out a datasheet tolerance term (H1). | py line 821; md line 558 |
| C-J301-NORMAL-45 | 7.00 <= 7.60 PASS | "Normal" is the pack's nominal 7 A, not the loads. The calc's own N1 is 7.56 A (99.5 % of the rule), N3 is 10.09 A (106 % of the 9.5 A full figure), charge ceiling is 8.44 A (111 % of the rule). | py line 814 uses `PACK_LIMIT`; md lines 132, 135, 189 |
| C-F301-F3-110 | 9.75 <= 9.99 PASS | Rests on Pi buck efficiency 0.90 ASSUMED at 9.8 A. The calc's own range is 9.46 to 10.03 A; at 0.85 it fails. | md line 154; py line 143 |
| C-F201-ISC-CONT | 6.00 <= 7.07 PASS | 6 A is "about 6 A" from D-004, no panel datasheet on file, no irradiance or temperature allowance. A x1.25 allowance (usual PV practice; not checked at source by me) gives 7.5 A: fail. | `pv_input.md` line 11; py line 181 |
- Also: J301 has ONE contact per pole (`B03_hub.yaml` line 94, 127: J301.3 and J301.1; circuits 2 and 4 are the interlock loop). SPEC 1.3 asks two terminals per polarity on the main battery entry. The block note says "needs a DECISIONS entry". The calc's 9.5 A is therefore the whole battery path.
- Settles it: mark the four rows "not verified" or recompute with the worst documented input; panel datasheet; DECISIONS entry for the single-contact J301.

### M1. "30 of 62 fail" overstates and mis-sorts; about 6 distinct problems
- 12 failing rows rest on 88 C box air plus an ASSUMED I^2 contact model. `thermal.md` section 7 (line 432) proposes Starlink off and Pi shut down at 68 C air, and section 3.3 (line 286) designs to 70 C. At 70 C the model's derating factor for a 105 C contact is 1.0 [sqrt(35 / 30) > 1], so every "-HOT" row on Mini-Fit, Micro-Fit and GH equals its "-45" or "-FULL" twin. The 88 C rows only apply with a blank MCU.
- 5 dock-pin rows have limit 0.00 A because the air (88 C) is above the pin's 80 C record. That is a thermal statement counted five times as coordination failures. Source is a DECISIONS record, no datasheet.
- C-F301-N1-80 (7.56 vs 7.26 A) fails only at 88 C. At the ground truth's 45 C (section 16.1) the 80 % point is 7.78 A [1.10 - 0.0015 x 85 = 0.9725]: pass.
- C-F301-F8-100 / -110 show 18.28 A. Case F8 in section 2.2 is 10.79 A ("no other load"). The row adds the full N1 load to a port at trip from one 7 A pack. Verdict is the same at 10.79 A; the number and the ID do not match.
- C-F201-ILIM-CONT fails against a current the string cannot deliver (the calc says so).
- Distinct real problems: (1) Starlink breaker above F301; (2) F301 above J301 and the 18 AWG pack leads; (3) Pi buck limit above J1001 +5 V contacts; (4) spare limit plus loads above F301, if spares stay; (5) port trip above one dock pin and above the 7 A port copper row; (6) net `i` fields (VLOAD, BATA_F, +5V_PI, ports) below let-through.
- Settles it: split the table into PRT-020 rows proper (8 fail: F1-100, F3-100, F4-100, F8-100, J301-LET-FULL, DOCK-PIN-1-LET-FULL, J1001-5V-LET-FULL, J1001-5V-1-LET-FULL), 80 % rule rows, hot-box rows, single-open-contact rows.

### M2. Basis labels wrong on 4 rows; the "18 on file" count is not 18 maker figures
- C-VLOAD-COPPER, C-BATAF-COPPER, C-5VPI-COPPER, C-PORT-COPPER print "maker figure on file" (md lines 280 to 283). Their limit is a `trace_widths.md` row, a project choice. `finding()` defaults the basis string; py line 900 counts on that string.
- 2 more of the 18 are "twin contact open" rows (J1001-5V-1). Maker-figure failures: 12.

### M3. The script's guards miss 5 of 9 seeded faults; nothing reads its output
- Run in a scratch copy (see "Checks of the checkers"). Missed: port shunt part changed to 1 mohm (trip doubles; `PORT_TRIP_CHG` is hard-coded, py line 156); pack lead gauge text changed; BATA_P `i` 7.3 -> 3; +5V_PI `i` 5 -> 2; P1_PORT `i` 7 -> 3. The script reads six more net currents into `NET_I` (py line 285 to 289) and checks four (A6).
- md line 518: "Nothing reads it yet". No rule in `scripts/intent_rules.py` consumes the YAML block.
- A raised breaker (R1204 24.9 k) stops the script on the EXPECT list. Good as a tripwire, but a deliberate value change then needs a script edit before any number comes out.

### M4. R802 = 200 R with C817 = 100 nF is half of the circuit it cites
- Source verified: Pico 2 datasheet PDF p.15: "R-C filter (201 ohm into 2.2 uF)". `B08_mcu.yaml` line 50 to 51 and net line 258: 200 R into 100 nF only. Corner 7.96 kHz [checked]. The proposal's section 2 recommends the second capacitor; it was not applied and no decision records why.
- Cost: ADC reference sits 28 mV (142 uA, DS p.1345) to 36 mV (+40 uA, DS p.970) under the rail = 0.85 to 1.1 %. Moves 4 mV with sampling (+20 uA, Pico 2 p.15) and 8 mV with the temperature sensor: up to 0.24 %, which is 36 mV on a 14.6 V port reading.
- `port_switch.md` line 364 budgets +/-53 mV after calibration with 0.2 % rail drift, for the 0.2 V match of PWR-028. That budget predates R802 and has no line for it.
- Gain: none below 8 kHz. Burst-mode ripple of a light-load buck sits below that.
- Settles it: fit the 2.2 uF (or the block's 4.7 uF) on MCU_ADC_AVDD, or fit 0 R; add an R802 line to the PWR-028 budget; measure +3V3_AON ripple spectrum at bring-up.

### M5. C801 / C803 effective capacitance is lower than the note says; the make-up capacitor is a placement rule nobody wrote down
- DC-bias figures verified in the saved Samsung data: -63.2 % at 3.30 V, -65.3 % at 3.47 V, -77.5 % at 5 V.
- Left out: the same page carries an AC-level curve (`"graphType" : "ACVolt"`, minimum -30.8 % at 0.01 V, about -30 % at 10 mV). The text extract kept only its header (`txt` line 232 to 233), so the note has no line for it. In circuit the AC level is millivolts. Rough combined figure: 1.73 uF x 0.70 = 1.2 uF typical, about 0.95 uF with -20 % tolerance [my calc; multiplying the two curves is an approximation].
- DS p.413: "CIN should be at least 4.7 uF"; "COUT must be 4.7 uF +/-20 %". C802 at 1.1 V: 3.89 uF x 0.70 = 2.7 uF by the same rough method.
- C818 (10 uF 0805 16 V) is on the same net as C801. It only counts as CIN if it sits at pin 64 with the same ground return. No placement note says so. DS p.413 also wants CFILT (C803) on its own ground vias.
- The maker's reference boards use the same class of part (HW p.8, p.21, p.23). Copying them is defensible. It is not verified margin.
- Settles it: placement constraint on C818 (or a second 4.7 uF at pin 64); scope the 1.1 V rail ripple and start-up at bring-up; add the AC curve to `cl05a475mp5nrnc.md`.

### M6. Branches with no limiter are not in a calc titled "every power path"
- `B07_always_on.yaml` line 9: D701, a 1 A Schottky (PMEG10010ELR), runs from VBAT_SYS straight to the OR node. The PV leg has R701 47 ohm; the battery leg has nothing. Line 15: D703 TVS on the OR node. A TVS or input capacitor failing short puts the pack through a 1 A diode and 0.07 A copper behind a 10 A fuse.
- The calc carries this branch only as a 0.07 A load. Other bus taps (INA228 VBUS, port dividers, D301 TVS) not checked by me.
- Settles it: a row per unprotected tap: fault current, what opens, what burns first.

### M7. The wire half of PRT-020 cannot be closed from the repo
- md line 223: every ampacity "NOT ON FILE". Pack leads are 18 AWG with a let-through of 13.5 A; the dish lead 18 AWG at 10.4 A; dish plug rating unknown.
- Settles it: insulation type and temperature for each lead, one ampacity table saved to `refs/` with page numbers.

### L1. B08 text contradicts its own values
`B08_mcu.yaml` line 11 to 12 (status: "CC pull-down value (no source in the repo), ADC_AVDD filter resistor value" still open), line 49 ("so R802 is TBD"), line 105 to 106 and 110 to 113 ("R1801 / R1802 stay TBD", "No value is written from memory. Until it is sourced the port is not usable"), line 258 ("i is an allowance, not a datasheet figure"). `sources:` (line 8 to 10) lacks `usb_type_c_rd.md` and `cl05a475mp5nrnc.md`. The proposal asked for these updates; they were not made.

### L2. C802 and C806 still read "6.3 V", no part
Lines 25 and 33. `OPEN_PARTS.md` line 272 maps C801, C802, C803, C806 to C23733 under the description "4.7 uF 0402 6.3 V". Two descriptions, one BOM line.

### L3. CC pins have no ESD part and the port has no VBUS sense
Stated by the author (`usb_type_c_rd.md` concerns 2, 4). Lid-off service port: acceptable if written down as a decision. REL-005 is worded for lines that leave the enclosure; this one does not.

### L4. R802 is a general-purpose thick film in the ADC reference path
C25087 = UNI-ROYAL 0402WGF2000TCE (verified). REL-004 asks anti-sulfur parts in sense paths "or logged reason why not". Sulfur growth raises R802 and lowers every ADC reading. No log entry.

### L5. Evidence for the capacitor note is not in git
`git status`: `refs/datasheets/cl05a475mp5nrn_samsung_weblib.html` and four `refs/datasheets/txt/` files untracked. `cl05a475mp5nrnc.md` cites them.

### L6. X5R ends at 85 C; `thermal.md` designs the board to 85 C
Zero margin. Author's concern 4. No change proposed.

### L7. J301 record is inconsistent across files
`B03_hub.yaml` line 11 names pack PR-CU-R567 with 18 AWG leads; line 94 says 20 AWG, 7.3 A (D-015); the calc uses LF-H, 7 A, 18 AWG. On 20 AWG the HCS figure is 8 A, not 9.5 A (HCS-PS p.9). Reported by the calc (md line 46), not resolved.

## What I verified and found correct
- R1801 / R1802 5.1 k: USB Type-C R2.0 p.236 Table 4-25 (5.1 k, +/-10 % row, 2.04 V), p.170 ("independently terminated to ground through Rd"), p.156, Table 4-27 zOPEN 126 k; AN1953 p.10 Table 7. 0.8 mW recomputed. One resistor per CC pin in the netlist (lines 289, 290, 239, 240).
- R802 sources: Pico 2 p.15 (201 ohm into 2.2 uF, R7, R9, 150 uA, ~30 mV, +20 uA); RP2350 DS p.402 (100 nF, 2.97 V), p.970 (40 uA), p.1345 (142 uA), p.1341 to 1342. Arithmetic 28 mV, 36 mV, 3.099 V, 825 uA, 7.96 kHz, 360 Hz all recomputed.
- C801 / C803: DS p.402, p.413; HW p.8. Samsung DC-bias points. 34.7 % of 10 V. C803 corner 2.8 kHz.
- LCSC numbers: C25905 = 0402WGF5101TCE 5.1 k 1 % Basic; C25087 = 0402WGF2000TCE 200 R 1 % Basic; C23733 = CL05A475MP5NRNC 10 V 4.7 uF X5R Basic (jlcsearch). Stock figures not verified.
- Calc inputs at source: LPM p.1 opening table, I2t 102 / 198 A2s, 7.59 / 4.70 mohm, 58 V, 1000 A; LPM p.2 and F451 p.3 curves on rendered pages; F451 p.1 (100 % 4 h, 200 % 5 s), p.3 note 1; LM74910-Q1 p.7, p.8, eq. 3; HCS-PS p.9 table (all nine values used); UF3-PS p.8 (7 A, 4.5 A); JST GH 1 A at AWG 26, 105 C; TPS56837 valley 6 / 7.2 / 8.5 A; BQ25756 KICHG 48 / 50 / 52; TPS2553 constants.
- Script re-run in a scratch copy: output identical to the stored `.md`; 86 checks ok, 62 rows, 30 failing.

## What I could not verify
- Whether the HCS current table and the 105 C limit hold with the standard 5569 right-angle header. A Molex brochure found by search says standard right-angle headers (5569, 42404, 43810, 46991) are solid-pin and HCS compatible; the file returned HTTP 403, so I did not read it at source. If true it closes the calc's item 9.
- LM74910 breaker total tolerance (H1).
- The PV x1.25 allowance at its source.
- Stock quantities; Keystone 3557-2 figures (text copy of the PDF is 19 bytes; taken from `fuses_lowprofile.md`).
- Pack protection thresholds, dish start-up current, dock-pin ratings: no datasheet on file.
- TPS1663 +/-8 % between rows (datasheet states +/-7 % at 6 A; the calc's 8 % is ASSUMED).
- AON rail ripple spectrum; RP2350 regulator stability with about 1 to 3 uF effective.

## Checks of the checkers
Scratch copy of `protection_coordination.py`, `state/intent/*.yaml`, `trace_widths.md`, `scripts/eseries.py`; one seed at a time; restored and re-diffed identical at the end.

| Seed | Result |
|---|---|
| R1204 36.5 k -> 24.9 k | caught (stops: EXPECT, A3, A8, A6) |
| F301 0891010 -> 0891015 | caught (A5) |
| J1201 part -> 43045-0200 | caught (A5) |
| VLOAD `i` 12 -> 20, 12 -> 8 | caught (A6) |
| Port shunts R401 / R431 part -> 1 mohm | MISSED: 62 rows, 30 failing, 10.72 A unchanged |
| J301 lead text 18 AWG -> 22 AWG | MISSED |
| BATA_P `i` 7.3 -> 3 | MISSED |
| +5V_PI `i` 5 -> 2 | MISSED |
| P1_PORT `i` 7 -> 3 | MISSED |
`scripts/intent_rules.py` and `intent_seed_faults.py` were not re-run: out of scope and reviewed separately today.

## Scores
- Electrical correctness: 6. Values and arithmetic hold; one tolerance term and four PASS rows do not.
- Protection and safety: 3. Fuse opens before the breaker; fuse above its contact; unprotected 1 A tap under a 10 A fuse.
- Thermal: 4. Coordination rows mix 45, 64, 70 and 88 C; no single agreed box temperature.
- Manufacturability: 7. Basic parts, one 0402 4.7 uF line once L2 is fixed.
- Testability and bring-up: 6. Bench tests named; ADC calibration dependence not carried into the budget.
- Documentation and traceability: 6. Page citations are accurate; stale comments, wrong basis labels, untracked evidence.
- Schedule realism: 3. Gate 1 is today; PRT-020 needs an owner ruling and two bench tests that have not started.

## Outside sources
- Raspberry Pi Pico 2 datasheet, RP2350 datasheet, "Hardware design with RP2350": local PDFs, pages as cited.
- USB Type-C Cable and Connector Specification R2.0 (Aug 2019); Microchip AN1953 DS00001953A: local PDFs.
- TI LM74910-Q1 SNOSDE6C p.7, p.8, p.19; Littelfuse 0891 REV07272021 p.1, p.2; Littelfuse 451/453 (06/15/17) p.1, p.3; Molex PS-45750-001 D2 p.6, p.7, p.9; PS-43045 R p.8; PS-5556-001 Table 3.
- jlcsearch.tscircuit.com/api/search?q=C25905, C25087, C23733 (2026-12-02).
- Molex Mini-Fit Plus HCS brochure, https://www.ttiinc.com/content/dam/ttiinc/manufacturers/molex/pdf/Molex-Mini-Fit-Plus-HCS.pdf (search snippet only, fetch refused).
