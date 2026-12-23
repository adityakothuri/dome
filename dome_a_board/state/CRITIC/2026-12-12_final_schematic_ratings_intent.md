**Verdict: NOT FIT to order as the fab pack stands. 2 BLOCKER, 0 MAJOR, 8 MINOR.** Both blockers are in the JLC BOM / CPL files, not in the schematic. The schematic equals the intent netlist pin for pin, and no part rating fails in normal operation.

Auditor domain: netlist against intent, passive ratings, MOSFET ratings and SOA, inductors, fuses, connectors, rail budgets, gate drive (AUDIT_PACK 10.1, board-wide part). Date 12 Dec 2026. Read-only on the design. Design file hashes after the audit equal `audit_data/md5_before.txt` (intent, BOM, CPL, .kicad_pcb, .kicad_sch checked).

Scratch (kept for re-runs): `/private/tmp/claude-501/-Users-sandhyakothuri-dome-a-board/fa51d829-b619-4cbe-b953-f02c4852bd4d/scratchpad/work/ratings_intent/diff_intent.py`, `diff_values.py`, `diff_out.txt`.

---

## 1. Findings

### B1 (BLOCKER) Eleven fitted parts are missing from the JLC BOM and CPL, including all eight hot-loop ceramics of the charger

- Refs: C108, C109, C110, C111, C156, C157, C158, C159 (2.2 uF 100 V X7R 1210, GCJ32DR72A225KA01L, LCSC C388903, net CHG_VIN to GND), C1209 (same part, SL_OUT), D107 (FSV12100V, C895434, CHG_BUS negative clamp), R138 (1.8 k, C4177, ILIM_HIZ RC).
- Evidence:
  - `scripts/fab_pack_cli.sh:13-14` exports the raw BOM grouped by `Value,Footprint,LCSC` with a `${DNP}` column. A group that holds one DNP part is marked "DNP" as a whole: `out/fab/bom_raw.csv:3` (`C108,C109,C110,C111,C136,C156,C157,C158,C159,C1209 ... "DNP"`), `:35` (`D103,D104,D107 ... "DNP"`), `:97` (`R137,R138 ... "DNP"`).
  - `scripts/jlc_bom_cpl.py:13` drops every row whose DNP column is not empty. So the fitted members go with the DNP one.
  - In the schematic only C136, D103, D104 and R137 are DNP. `05_charger_bridge.kicad_sch`: C108 to C111, C156 to C159 `(dnp no)`; `10_charge_ovp.kicad_sch`: D107 `(dnp no)`; `06_charger_output.kicad_sch`: R138 `(dnp no)`; `17_starlink.kicad_sch`: C1209 `(dnp no)`. The board footprints are not DNP either (`audit_data/footprints.json`). The intent has no `dnp` on them (`state/intent_netlist.yaml:276`, `:497`, `:1521`, `:3530`).
  - `out/fab/BOM_JLC.csv` has no C388903 line at all, no D107 and no R138; `out/fab/CPL_JLC.csv` has none of the eleven refs (grep count 0 for each).
- What fails: the buck half bridge Q101 / Q102 would switch 36 to 52 V with only the eight polymer cans (8 x 11.9 mm, 40 mohm each) as input capacitors. The high-frequency loop then runs through centimetres of copper. Drain overshoot rises toward the 100 V FET rating and the 85 V SW1 pin limit (bq25756.pdf p.6) at a cold-morning Voc. Expect ringing, EMI, false current-sense readings, and possible FET or U101 damage. D107 is the clamp that `state/calcs/u105_out_negative.md` relies on. C1209 damps the dish lead.
- Fix: make the BOM builder decide DNP per reference, not per group. Either add `${DNP}` to `--group-by` in `fab_pack_cli.sh`, or pass `--exclude-dnp` to kicad-cli and drop the DNP test in the script. Rebuild BOM and CPL. Expect 345 assembled refs (see coverage 2a). Check JLC stock for C388903 (9 per board; 792 on 4 Dec per `calcs/pv_mlcc_d063.md`, not checked today) and C4177.

### B2 (BLOCKER) Five fitted "JP" parts are dropped from the BOM and CPL because their reference starts with "J"; four of them are in series with a power or control path

- Refs: JP101 (1 mohm 2512 strip, CHG_BAT to CHG_LINK, the only charger output path), JP1002 (1 mohm strip, PI_5V_BUCK to PI_5V_ANODE, the only path to the Pi), JP1201 (1 mohm strip, SL_VIN to SL_OUT, "the only path to J1201" per `intent_netlist.yaml:2351`), JP102 (0R 0603, CE strap to U101 pin 7), JP1001 (2-pin header, normally open).
- Evidence: `scripts/jlc_bom_cpl.py:7`: `handfit = lambda ref: ref.startswith(("J", "TP", "NT")) or ...`. "JP101" starts with "J". `out/fab/bom_raw.csv:64, 65, 67, 68, 69` list these parts as fitted with LCSC numbers (C4175647, C21189, C492401). `out/fab/BOM_JLC.csv:49` (0R 0603) has R129 to R134 and R1702 but not JP102; `:106` (C4175647) has R501 only. None of the five is in `CPL_JLC.csv`. The intent marks all five as fitted (`intent_netlist.yaml:2267-2351`, "FITTED by default"). `out/ORDER_NOTES.md:41-48` (hand-fit table) does not list them. `state/DECISIONS.md:908` (D-101e) records only "all J*" connectors as hand-fit.
- What fails on the assembled board:
  - JP101 open: the charger output never reaches CHG_BUS. No pack charges.
  - JP102 open: CE pin sits on R142 / R159 (1 M / 280 k from VBAT_SYS) = 3.2 V at 14.6 V, i.e. high. Charging is disabled (bq25756.pdf p.3: charge needs CE low).
  - JP1002 open: no 5 V at the Pi.
  - JP1201 open: no power at the dish connector.
- Fix: match connectors with a regular expression (`^J\d`), not a prefix. Rebuild. If JP1001 (through-hole header) is meant to be hand-fitted, add it to the hand-fit table.
- Why the checks did not catch it: the script prints only its own counts ("136 lines, 329 refs, CPL matches BOM"). It never compares the result with the schematic's fitted set. A count against the netlist gives 345 expected, 329 present (coverage 2a).

### Minor findings

| No. | Ref / net | Statement | Evidence | Fix |
|---|---|---|---|---|
| N1 | J101, J102, J402, J432, J1401, J1402, J1701 (JST GH, SMT), J1201 (JST VH) | Needed connectors are in neither the JLC BOM nor the hand-fit table with a buy source. Only the sentence "and the other J headers" covers them. J101 / J102 carry the A-pack NTCs; without them no A pack charges. | `out/ORDER_NOTES.md:25`, `:47`; schematic LCSC fields C161690, C189891, C5305068, C189892, C158007 | Put the SMT GH headers on the JLC BOM, or add one table line each with LCSC number and quantity. |
| N2 | F201, F301, F321, F401, F431 | Fuse rating is not on the silkscreen. | `dome-a-core.kicad_pcb`: no `gr_text` with a fuse value; the only fuse texts are `fp_text user` notes | Add "10 A" beside each holder if silk is touched again. |
| N3 | BOM | Same LCSC part on several BOM lines (C14663 x3, C1525 x2, C161115 x2, C161117 x2, C89632 x2, C844675 x2, C144090 x2, C3278731 x3, C310106 x3, C522701 x2, C19077401 x2, C21107 x2), because Value strings differ. Several MPNs for one value (10.0 k 0603: three; 4.7 k 0603: two; 1 M 0603: two; 100 nF 100 V 0603: two). | `out/fab/BOM_JLC.csv`; `audit_data/lcsc_live.tsv` | None needed to order. Costs extended-part fees. |
| N4 | R152, R153 (22R 0603, NTC return) | Used as a fusible link: 9.7 W in a 0.1 W part if the return wire lands on pack + (14.6 V squared / 22). A thick-film chip has no rated fusing behaviour. | `intent_netlist.yaml:3720`; `DECISIONS.md:762` (D-089c, recorded) | Accepted by decision. Bench test once: short J101.2 to 14.6 V and watch how the part opens. |
| N5 | R1701 (100R 0603) | 0.109 W in a 0.1 W part if harness pin 1 (LED anode) shorts to GND. Normal load 17 mW. | 3.3 V squared / 100 R; `intent_netlist.yaml:3872` | Accept, or fit a 0805. |
| N6 | D105, D108; C118, C119, C135 | Value text differs from the ordered part's rating. D105 / D108 say 500 mW, C19077401 is listed as 350 mW (load at most 48 mW). C118 / C119 say 25 V and C135 says 10 V; C14663 is a 50 V part. | `audit_data/lcsc_live.tsv` | Harmless. Correct the text when convenient. |
| N7 | calcs | Two calc notes are stale on the safe side. `thermal.md` uses a 3.32 A no-firmware ceiling (R114 alone); with R181 in series it is 2.21 A. `charger_bq25756.md:217` counts four switching FETs for the REGN loss and reports "over by up to 12 %"; in buck mode only two FETs switch (bq25756.pdf Table 6-1, p.21-22), so the loss at 52 V, 288 kHz, 20 nC is 0.6 W, inside the 1 W SOA (Figure 6-2: about 21 mA allowed at 52 V, need 12.7 mA). | files named | Documentation only. |
| N8 | J301, J321 | The 9.5 A contact figure used in `protection_coordination.md` is for 18 AWG. With 20 AWG pack leads the Mini-Fit HCS wire-to-board figure for 4 circuits is 8.0 A (molex_ps-45750 section 4.3). A 7 A pack limit is then 87.5 %. Only reached when one A pack carries all loads. | SPEC 1.1 ("20 AWG leads"); HCS table | Confirm the harness gauge. |

---

## 2. Coverage

### 2a. Net-by-net diff, intent against schematic

Own script `diff_intent.py` on `audit_data/netlist.json` and `state/intent_netlist.yaml`. Function-named intent pins (D / G / S, P / N, A / K) are resolved through the symbol's pin names.

| Check | Result |
|---|---|
| Components | intent 449, schematic 449; only in intent: none; only in schematic: none |
| Intent pins that do not exist on the symbol | 0 of 1121 |
| Nets | intent 209; schematic 209 named + 31 `unconnected-` |
| Intent nets split over several schematic nets | 0 |
| Schematic nets holding several intent nets | 0 |
| Renamed nets (last path segment differs) | 0 |
| Pins on a different net | 0 |
| Schematic pins in no intent net and not in the intent NC list | 0 |
| NC list | 31 intent NC pins; the same 31 pins are the 31 unconnected schematic pins |
| Single-pin nets | 0 in the intent, 0 named in the schematic |
| DNP state | 20 in the intent, the same 20 in the schematic |
| Value, MPN, LCSC strings, intent against schematic | 0 differences |
| Schematic against board pad nets (own check on `footprints.json`) | 0 mismatches over 1121 pins; values, DNP flags and footprints equal |
| Project script `scripts/netlist_diff.py` (run afterwards) | agrees: "differences: 0"; it reports 56 function-named parts whose pad order it cannot check |

Differences found: none between intent and schematic. Every difference is between the schematic and the fitted BOM:

| Refs | Difference | Recorded in DECISIONS? | Electrically harmless? |
|---|---|---|---|
| C108-C111, C156-C159, C1209, D107, R138 | fitted in intent and schematic, absent from BOM / CPL | no | no (B1) |
| JP101, JP102, JP1002, JP1201 | fitted in intent and schematic, absent from BOM / CPL | no (D-101e names only connectors) | no (B2) |
| JP1001 | as above | no | yes if hand-fitted later (normally open header) |
| 14 J connectors, F301 / F321 / F401 / F431 | absent from BOM / CPL | yes (D-014, D-101e) | yes, if bought and fitted (N1) |
| 58 TP, 8 NT | absent from BOM / CPL | yes (copper only) | yes |

Count: expected assembled refs under the recorded policy = 449 - 20 DNP - 58 TP - 8 NT - 14 J - 4 fuse holders = 345. BOM and CPL hold 329. The 16 missing are the ones above.

BOM values against the part actually ordered (`audit_data/lcsc_live.tsv`, 136 lines): capacitance, resistance, voltage and package of every R and C line match the LCSC description (0 flagged); the schematic MPN equals the LCSC MPN on every line. C388903 and C4177 looked up on jlcpcb.com/partdetail: GCJ32DR72A225KA01L 2.2 uF 100 V 1210, and 0603WAF1801T5E 1.8 k 1 % 0603. Stock not shown on the page.

### 2b. Capacitors, every BOM line

Worst-case voltage used: PV nets 52 V (design cold Voc, `calcs/pv_cold_voc.md`; ACOV trips at 52.3 to 53.5 V, TVS stand-off 54 V). Battery, bus and charger-output nets 17.0 V (U105 OV trip maximum: 1.267 V x 134 k / 10 k, lm7480-q1.pdf p.5; normal charge 14.6 V). The 26.0 V battery-TVS clamp and the 87.1 V PV clamp are surge levels and are not judged here. Charge-pump capacitors: 14.1 V (LM74800 CAP to VS, p.6) and 13.9 V (LM74700 VCAP to ANODE, p.7). REGN 5.2 V (bq25756.pdf p.11). Pi rail 5.25 V.

| LCSC, MPN | Refs | Rated V | Worst V (where) | Ratio | Verdict |
|---|---|---|---|---|---|
| C542593 100SXV15M polymer | C101-C107, C160 | 100 | 52 (PV_POS, CHG_VIN) | 0.52 | PASS |
| C388903 GCJ32DR72A225KA01L | C108-C111, C156-C159; C1209 | 100 | 52 (CHG_VIN); 17 (SL_OUT) | 0.52; 0.17 | PASS on rating; NOT IN BOM (B1) |
| C161117 GCJ188R72A104KA01D | C112, C114, C116, C117, C126 | 100 | 52 | 0.52 | PASS |
| C354362 GCJ31CR72A105KA01L | C113 | 100 | 52 (VAC) | 0.52 | PASS |
| C105526 CL10B474KO8NNNC | C115, C129 | 16 | 0.04 (across the sense pins) | under 0.01 | PASS |
| C14663 CC0603KRX7R9BB104 (50 V part) | C118, C119 | 50 | 5.2 (BTST to SW) | 0.10 | PASS |
| C98195 CL21B475KAFNNNE | C120, C121 | 25 | 5.2 (REGN, DRV_SUP) | 0.21 | PASS |
| C89632 CL31B106KBHNNNE | C122-C125 | 50 | 17 (CHG_OUT) | 0.34 | PASS |
| C189474 35SVPF39M polymer | C127, C128, C137, C138 | 35 | 17 (CHG_OUT, CHG_BAT) | 0.49 | PASS |
| C15725 CL10B104KC8NNNC | C130, C131 | 100 | 17 | 0.17 | PASS |
| C14663 | C135 | 50 | 2.0 | 0.04 | PASS |
| C1525 CL05B104KO5NNNC | C139, C142-C145, C150-C152, C154, C155, C409, C439, C1401, C1404 | 16 | 5.36 (TS nodes at the zener maximum; REGN 5.2; 5 V rail 5.25) | 0.34 | PASS |
| C161115 GCJ188R71H104KA12D | C147, C153, C308, C310-C312, C328, C330-C332, C412, C414-C416, C442, C444-C446, C1010 | 50 | 17 (bus nets); 14.1 (CAP to VS) | 0.34 | PASS |
| C161117 | C148, C149 | 100 | 17 | 0.17 | PASS |
| C77572 0603B474K500NT | C306, C307, C326, C327, C410, C411, C440, C441 | 50 | 13.9 (VCAP to ANODE) | 0.28 | PASS |
| C354388 GCJ188R71H224KA01D | C309, C329, C413, C443 | 50 | 17 (pack nodes) | 0.34 | PASS |
| C1525 | C469, C502, C507 | 16 | 3.3 | 0.21 | PASS |
| C14663 | C501, C1013 | 50 | 0.02 (C501, across the shunt); 13.9 (C1013) | 0.28 | PASS |
| C86286 CL05C151JB5NNNC | C1001 | 50 | 4.6 | 0.09 | PASS |
| C21397 GRM32ER71E226KE15L | C1002-C1005 | 25 | 5.25 | 0.21 | PASS |
| C307331 CL05B104KB54PNC | C1006, C1011, C1017 | 50 | 5.5 (BOOT to SW) | 0.11 | PASS |
| C89632 | C1007-C1009, C1015, C1016 | 50 | 17 (VBAT_SYS) | 0.34 | PASS |
| C107020 CC0402KRX7R8BB473 | C1012 | 25 | 5.5 | 0.22 | PASS |
| C29936 CL10B105KA8NNNC | C1018 | 25 | 4.9 (EN at 26 V with JP1001 fitted) | 0.20 | PASS |
| C161116 GCJ188R71H223KA01D | C1201, C1212 | 50 | 17 | 0.34 | PASS |
| C161115 | C1202, C1203 | 50 | 17 | 0.34 | PASS |
| C15195 CL05B103KB5NNNC | C1204 | 50 | 3.3 | 0.07 | PASS |
| C95841 CL21B106KOQNNNE | C1402 | 16 | 5.25 | 0.33 | PASS |
| C347536 10TPB150ML tantalum-polymer | C1403 | 10 | 5.25 | 0.53 | PASS (47 % margin) |

Capacitance that sets converter behaviour:

| Requirement | Source | Fitted, after derating | Verdict |
|---|---|---|---|
| BQ25756 CIN at least 80 uF after derating | bq25756.pdf p.7 | 8 x 15 uF polymer, 96 uF at -20 %, no DC-bias loss | PASS (four of the eight sit on the panel side of the 2 mohm R101) |
| BQ25756 COUT at least 80 uF after derating | p.7 | 4 x 39 uF polymer, 125 uF at -20 %, plus 4 x 3.8 uF ceramic at 14.6 V | PASS (two polymers sit behind the 5 mohm R102) |
| REGN and DRV_SUP 4.7 uF nominal | p.7 | C120, C121 4.7 uF 25 V | PASS |
| VAC 1 uF | p.5, p.7 | C113 1 uF 100 V + C114 100 nF, as on the EVM (C16, C19) | PASS |
| Bootstrap | EVM 100 nF 25 V | 100 nF 50 V; charge per cycle 20 nC max gives 0.2 V droop | PASS |
| Loop ceramics at Q101 / Q102 | EVM 4 x 1210 100 V | 8 x 2.2 uF 100 V; about 8 uF at 52 V by a proxy curve (`pv_mlcc_d063.md`) | UNVERIFIED curve; no datasheet minimum; NOT IN BOM (B1) |
| TPS56837 CIN over 10 uF ceramic + 0.1 uF | tps56837.pdf p.20 | 5 x 10 uF 50 V 1206 = 18.8 uF typ at 14.6 V (-62.4 %, Samsung curve in `datasheets/cl31b106kbhnnne.md`), about 14 uF with tolerance and cold; C1010 0.1 uF | PASS |
| TPS56837 COUT, 5 V at 500 kHz: 22 uF x1 min, x2 typ, x10 max | Table 7-2, p.19 | 3 x GRM32ER71E226KE15L (the part TI names) + C1005 behind the ideal diode | PASS |
| TPS56837 BOOT 0.1 uF, at least 10 V | p.21 | 0.1 uF 50 V | PASS |
| LM74800 CAP to VS 100 nF, VS to GND 100 nF, A to GND 0.1 uF | lm7480-q1.pdf p.3, p.4 | C147 / C148 / C149 and the same set on each pack path | PASS |
| LM74700 ANODE at least 22 nF, CATHODE 0.1 uF, VCAP 0.1 uF | lm74700-q1.pdf p.5 | 0.22 uF, 0.1 uF, 0.47 uF (about 0.3 uF at 13 V bias) | PASS |

Ripple current:

| Capacitors | Current (calc) | Rating | Verdict |
|---|---|---|---|
| Input polymers 100SXV15M | Buck input RMS = Iout x sqrt(D(1-D)) = 7.64 x 0.49 = 3.7 A at 36 V in. If the four on CHG_VIN took all of it: 0.93 A each | 2.35 A at 100 kHz up to 105 C; 0.73 A above 105 C (oscon_sxv p.2) | PASS up to 105 C |
| Output polymers 35SVPF39M | Buck: 5.0 A p-p / sqrt(12) = 1.45 A total. Boost at 9 V in, 7 A input limit: 4.05 A x sqrt(0.36 / 0.64) = 3.0 A total over two to four cans | 2.8 A each (oscon_svpf p.1) | PASS |
| Pi buck input MLCCs | 5.5 A x 0.5 = 2.75 A over five 1206 | not limiting at 0.55 A each | PASS |
| Pi buck output MLCCs | 0.6 A (TI equation 11) | 4 A each (TI p.20) | PASS |

### 2c. Resistors above 20 % of rated power or 50 % of rated voltage

| Ref | Case | Dissipation or voltage | Rating | Share | Verdict |
|---|---|---|---|---|---|
| R102 (5 mohm 2512, WSL) | 7.64 A (highest pin ceiling: R181 alone, KICHG max) | 0.29 W | 1 W at 70 C | 29 % | PASS |
| R1701 (100R 0603) | LED pin shorted in the harness | 0.109 W | 0.1 W | 109 %, fault only | N5 |
| R152, R153 (22R 0603) | NTC return wire on pack + | 9.7 W | 0.1 W | sacrificial by decision | N4 |
| R182 (10R 0603, VAC feed) | REGN at its 70 mA limit | 49 mW | 0.1 W | 49 %, fault only; 6 mW at 25 mA | PASS |

Everything else is below 20 %: R101 0.107 W of 1 W at 7.32 A; R317 / R337 / R423 / R453 0.29 W of 3 W; R501 0.16 W of 5 W at 12.6 A; JP101 0.058 W; JP1002 0.025 W; JP1201 0.045 W; R143 12 mW; R127 6 mW; R201 16 mW of 0.75 W. PV dividers: R107 (1 M, 1206 thin film) sees 45 V at 52 V in; R201 (100 k, 1206) sees 40 V with the 12 V zener; no 0402 or 0603 part sits across more than 6 V on the PV side. No resistor is above 50 % of its voltage rating.

### 2d. MOSFETs

| Type, refs | Vds rating / worst | Vgs rating / drive | Conduction and SOA | Verdict |
|---|---|---|---|---|
| BSC070N10LS5, Q101 / Q102 (buck leg) | 100 V / 52 V plus switching overshoot | +/-20 V / 4.2 to 5.2 V (REGN 4.8 to 5.2 V, less R127 and the bootstrap diode on the high side). RDS(on) 8.5 mohm max at 4.5 V (p.4) | Own estimate at 36 V, 7.64 A: Q101 about 1.3 W, Q102 about 0.65 W. `thermal.md` has 1.66 / 0.73 W typ: on the safe side | PASS, given the loop ceramics are fitted (B1) |
| BSC070N10LS5, Q103 / Q104 (boost leg) | 100 V / 17 V | +/-20 V / 5.2 V | Q104 always on in buck: 7.64 squared x 8.5 mohm x 1.6 = 0.79 W (thermal.md 0.75 / 0.83) | PASS |
| BSC070N10LS5, Q108 / Q109 (OV barrier, U105) | 100 V / 17 V | +/-20 V / DGATE 10 to 13 V, HGATE 10 to 14.5 V, abs max 15 V (lm7480-q1.pdf p.4, p.6). TI asks for a FET rated at least 15 V | Re-close after an OV trip: under 1 mJ. SOA at 3 V, 100 us is above 100 A (bsc070n10ls5.pdf diagram 3) | PASS |
| BSC070N10LS5, Q201 (PV negative lead) | 100 V / 52 V reversed | +/-20 V / clamped by D202 at 11.4 to 12.7 V | Source limited to about 6 A. Body diode carries it until the gate rises (91 k x 2.7 nF = 0.25 ms). No linear-mode stress | PASS |
| NTMFS5C670NL, 16 pieces (pack and dock paths) | 60 V / 17 V | +/-20 V / LM74700 up to 13.9 V (abs 15 V), LM74800 up to 13 / 14.5 V | 7.64 A: 0.57 W hot (thermal.md 0.48 / 0.61). Pack hot-plug: bus capacitors (5 x 10 uF + small) charge through body diodes, microseconds, 261 A peak in `load_inrush_v7.md` against IDM 440 A. Charge-path turn-on (HGATE 39 to 75 uA, Qgd 2 nC): at most 0.5 x 196 uF x 6.6 V squared = 4.3 mJ from the charger output bank. SOA at 5 V, 500 us is above 150 A (ntmfs5c670nl.pdf Figure 11); at an 85 C case about half of that | PASS |
| BSC014N04LS, Q1001 (Pi rail) | 40 V / 5.25 V | +/-20 V / up to 13.9 V; LM74700 runs from 4 V (p.6) | 5 A: regulated 20 mV, 0.10 W | PASS |
| NX138BK, Q105, Q110-Q117, Q1701 | 60 V / 3.3 V or less | +/-20 V / 3.3 V (Pi GPIO) or 5.2 V (A1 / A2_CHG_EN from REGN); VGSth 1.5 V max | signal level | PASS |

No HGATE has a dV/dt capacitor. That is acceptable here: each event is bounded by the energy in the charger output bank, not by a load capacitor.

### 2e. Inductors, fuses, connectors

| Part | Rating (source) | Load | Verdict |
|---|---|---|---|
| L101 SRP1265A-100M | 10 uH, Isat 15.5 A, Irms 10 A, DCR 16.5 mohm max (srp1265a.pdf p.1) | peak 10.5 A at 53.5 V in, 8 A out, 212 kHz; RMS 7.8 A | PASS (68 % of Isat) |
| L1001 MWSA1004S-3R3MT | 3.3 uH, Isat 12.8 A (note) / 16 A (LCSC listing), Irms 11 A | Pi 5.5 A: ripple 1.6 A p-p at 10.4 V in, peak 6.3 A. At the valley limit, about 10.5 A peak | PASS at the Pi load. Overload row in thermal.md (134 C against 125 C) is a recorded owner exception |
| F201 0451010.MRL | 10 A, 125 V, 50 A at 125 VDC, 400 A at 32 VDC (littelfuse_451 p.2) | string Isc about 6 A (record); input limit 7.32 A max | PASS at 6 A (60 %) |
| F301 / F321 / F401 / F431, 0891010 | 10 A, 58 VDC, 1000 A (lpmini p.1); holder 30 A | two A packs sharing 9.6 A: 4.8 A each. One pack alone: 9.6 A | PASS in normal use. One pack alone at full load is over the 75 % rule; the pack's own 7 A limit acts first |
| J201 Mini-Fit Jr 2x3, HCS 16 AWG | 10 A (HCS W-B, 6 circuits) | 6 to 7.3 A | PASS |
| J301 / J321 Mini-Fit Jr 2x2 | 9.5 A at 18 AWG, 8.0 A at 20 AWG | 7 A pack limit | PASS at 18 AWG; N8 |
| J401 / J431 Mini-Fit Jr 2x1, HCS 16 AWG | 12.5 A | 9.6 A worst | PASS |
| J1201 JST VH | 10 A at 16 AWG (jst_vh p.1) | 6.7 A switch ceiling | PASS |
| J1001 Micro-Fit 2x10 | 4.5 A at 20 AWG, 3.5 A at 22 AWG, 24 circuits W-B (ps-43045 section 4.3) | 2.5 A on each of two +5 V circuits, six GND circuits | PASS |
| J1401 JST GH | 1 A | 0.56 A limit of U1401 | PASS |
| Shunts | R101 1 W, R102 1 W, R317 group 3 W, R501 / JP strips 5 W | see 2c | PASS |

### Rail budgets and regulator inputs

| Rail / part | Capability | Load | Input range in all states | Verdict |
|---|---|---|---|---|
| +5 V, TPS56837, ILIM-1 | valley limit 6 A min (p.5) | Pi 5 A + AudioMoth 0.56 A; valley at that load 4.8 A | VIN 4.5 to 28 V rec., 32 V abs (p.4). Bus 9.2 to 17 V, 26 V at the TVS clamp. EN divider: start 11.85 V, stop 10.44 V (recomputed with IEN 1 uA and 3 uA hysteresis) | PASS |
| REGN (U101) | 70 mA min limit (p.11) | gate drive 9 to 13 mA in buck, 25 mA in buck-boost; dividers, pull-ups and U102 / U104 / U106 about 3 mA | VAC 8.1 V (ACUV) to 53.5 V (ACOV); rec. 4.2 to 70 V | PASS |
| VBAT_SYS to dish, BTG7016A | 6.8 A nominal at 85 C, VS 5 to 20 V normal, to 28 V extended | 5 to 6 A, 6.7 A I2t ceiling | PASS |
| AM_VBUS, TPS2553 | set to about 0.5 A | AudioMoth | 5.2 V in | PASS |
| PI_3V3 (from the Pi) | Pi 3V3 pin | about 20 mA | | PASS |
| LM74700 x9, LM74800 x5 | | | anode 4 to 60 V; VS 3 to 65 V. Bus 8 to 17 V, Pi rail 5.1 V | PASS |

States checked: PV only (path exists through an A charge pair if its NTC reads in window), battery only (REGN off, A charge paths off, charger isolated by U105), battery empty (buck off below 10.44 V), Pi off (all EN lines pulled down; U106 unpowered on side B). The I2C link to the charger depends on REGN. That is recorded (D-051, `ARCHITECTURE_V7.md:51`, D-089l for the MPPT sweep) and left as a firmware rule and a bench item.

### Gate drive (BQ25756 with BSC070N10LS5)

- QG 16 nC typ, 20 nC max at 4.5 V (bsc070n10ls5.pdf p.4); about 22 nC at 5 V.
- Buck mode: two FETs switch (Table 6-1). 2 x 22 nC x 288 kHz = 12.7 mA. Figure 6-2 allows about 21 mA at 52 V and 31 mA at 36 V. Loss (52 - 5) V x 12.7 mA = 0.6 W.
- Buck-boost: four FETs, interleaved, only near VAC = VBAT (about 15 V): 25 mA, allowed about 70 mA.
- Bootstrap: 100 nF; 22 nC per cycle gives 0.22 V droop. Refresh threshold 2.7 to 3.9 V (p.20); worst supply to the bootstrap 4.8 V - 0.25 V (R127) - 0.35 V (D101) = 4.2 V.
- R127 is 10 ohm where the EVM has 0 ohm: 0.13 to 0.25 V average drop. DRV_SUP stays above the 3.7 V threshold.

---

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| S-01 | PASS | `audit_data/erc_rerun.json`: 0 errors, 1 warning (U502.15 on GND). PAC1954 GPIO defaults to input, open-drain if set as output (pac195x.pdf Table 3-1): tie to GND is harmless |
| S-02 | UNVERIFIED | Pin names of 11 symbol types match their datasheets (BQ25756 37 pins, LM74800, LM74700, TCA9517A, TPS56837, BTG7016A, PAC1954, NX138BK, BSC070N10LS5, NTMFS5C670NL, BSC014N04LS); the rest is with the pin auditors |
| S-03 | PASS | Every IC supply and ground pin is on a named net in the netlist, including all 3 units of U101; each has a local capacitor |
| S-04 | PASS | U101 pad 37 on GND (p.5); five LM74800 RTN pads unconnected (p.3); BTG7016A pad 15 = VS on VBAT_SYS (section 3.2); PAC1954 pad 17 on GND (not connected inside); FET tabs are drain |
| S-05 | PASS | Net names are specific (PV_POS, CHG_VIN, CHG_BUS, BAT_BANK, VBAT_SYS, PK_A1); 0 renamed nets against the intent |
| S-06 | PASS | `dome-a-core.kicad_pro`: classes PV / Power / Stage, 146 patterns; every intent `power-high` net and every net above 50 V has a class |
| S-26 | PASS | Pack plug-in charges about 50 uF nominal through body diodes; charge-path turn-on bounded at 4.3 mJ; PV source limited to Isc (section 2d) |
| S-31 | PASS | SMDJ16A on every pack node, BAT_BANK and SL_OUT; 5.0SMDJ54 on PV; D1201 on the dish switch output. D107 is in the schematic but not in the BOM (B1) |
| S-33 | PASS | Rail budget table above: every rail inside its source, every input inside min / max in four power states |
| S-43 | UNVERIFIED | No errata documents are on file in `refs/datasheets/`; not searched |
| S-44 | UNVERIFIED | `state/requirements.json` has 178 entries, none marked passing; tracing to blocks was not audited here |
| S-45 | PASS | All 18 sheets carry a title block with title, rev A and date (the Reviewer line is empty) |
| C-03 | PASS | MPN and LCSC on every fitted part except the hand-fit F / J201 / J1001; a Manufacturer field is absent on 372 of 383 symbols |
| C-04 | PASS | Section 2b: required capacitance met after bias loss for both converters; one proxy curve (GCJ 2.2 uF), not load-bearing |
| C-05 | PASS | Section 2b ripple table: all below ratings |
| C-06 | PASS | Section 2b: highest ratio 0.53; tantalum-polymer C1403 has 47 % margin |
| C-07 | PASS | Polymer bulk on charger input and output (40 and 30 mohm); TPS56837 is specified for ceramic output |
| C-08 | PASS | Section 2c: no resistor above 29 % in normal operation; two fault-only cases (N4, N5) |
| C-09 | PASS | PV dividers use 1206 parts for the high-voltage legs; nothing above 23 % of working voltage |
| C-10 | PASS | Section 2d: every inrush event checked against the datasheet SOA at its Vds |
| C-11 | PASS | Events are 5 mJ or less; SOA margin stays above 5 times after derating to an 85 C case |
| C-12 | N/A | No FET is held in linear mode by design; the events are energy-bounded and last under 100 us |
| C-13 | PASS | Each discharge FET has its own LM74700; `thermal.md` rates one FET for the whole pack current |
| C-14 | PASS | Own estimates for Q101, Q102, Q104 and the NTMFS parts agree with or sit below `thermal.md` |
| C-15 | PASS | Section 2e; fault-held fuse rows in `protection_coordination.md` are recorded owner exceptions |
| C-16 | PASS | L101 peak 10.5 A against 15.5 A; L1001 peak 6.3 A against 12.8 A |
| C-17 | PASS | R102 5 mohm as required (p.7); R101 2 mohm inside 0 to 10 mohm; 1 % parts; loads under 30 % |
| C-18 | FAIL | No fuse rating text on the silkscreen (N2) |
| C-19 | PASS | Schematic MPN equals the LCSC MPN on all 136 BOM lines; R and C values, voltages and packages match |
| C-20 | FAIL | 12 LCSC parts appear on more than one BOM line; several MPNs per value (N3) |
| C-23 | PASS | Gate-drive section: 12.7 mA against 21 mA allowed at 52 V; bootstrap droop 0.22 V |
| C-24 | PASS | `state/calcs/thermal.md` has a row for every power part and matches the fitted parts; one recorded exception (L1001 at overload) |

---

## Coverage checklist (every item checked)

| Item | Result |
|---|---|
| A1 component sets equal (449 / 449) | PASS |
| A2 every intent pin exists on its symbol (1121) | PASS |
| A3 nets one to one, none split, merged or renamed (209) | PASS |
| A4 NC pins (31 = 31) | PASS |
| A5 single-pin nets (0) | PASS |
| A6 DNP state (20 = 20) | PASS |
| A7 value, MPN, LCSC strings, intent = schematic | PASS |
| A8 schematic pins = board pad nets | PASS |
| A9 every fitted part is in the BOM and CPL | FAIL (B1, B2) |
| A10 BOM values = parts ordered (136 lines) | PASS |
| A11 project netlist_diff.py agrees | PASS |
| B1 capacitor voltage, 28 BOM lines + C388903 | PASS |
| B2 BQ25756 CIN after derating | PASS |
| B3 BQ25756 COUT after derating | PASS |
| B4 REGN / DRV_SUP capacitors | PASS |
| B5 bootstrap capacitors against QG | PASS |
| B6 VAC capacitor | PASS |
| B7 TPS56837 CIN / COUT / BOOT / L / FB | PASS |
| B8 LM74700 / LM74800 required capacitors | PASS |
| B9 polymer ripple current | PASS |
| B10 MLCC ripple current | PASS |
| B11 GCJ32DR72A225 DC-bias curve | UNVERIFIED |
| B12 resistor power, all current-carrying parts | PASS |
| B13 PV divider voltage ratings | PASS |
| B14 R152 / R153 fusing behaviour | UNVERIFIED |
| B15 R1701 in a harness short | FAIL (minor, N5) |
| C1 BSC070N10LS5 Vds / Vgs | PASS |
| C2 NTMFS5C670NL Vds / Vgs | PASS |
| C3 BSC014N04LS Vds / Vgs | PASS |
| C4 NX138BK Vds / Vgs / threshold | PASS |
| C5 Q201 gate clamp | PASS |
| C6 SOA, pack hot-plug | PASS |
| C7 SOA, charge-path turn-on | PASS |
| C8 SOA, OV barrier | PASS |
| C9 SOA, PV FET | PASS |
| C10 conduction losses against thermal.md | PASS |
| C11 thermal.md parts = fitted parts | PASS |
| C12 L101 saturation and RMS | PASS |
| C13 L1001 at the Pi load | PASS |
| C14 L1001 Isat in the maker's PDF (no text layer) | UNVERIFIED |
| C15 F201 | PASS |
| C16 pack fuses, continuous | PASS |
| C17 connectors | PASS |
| C18 J301 / J321 with the real wire gauge | UNVERIFIED |
| D1 5 V rail budget | PASS |
| D2 REGN budget | PASS |
| D3 dish switch | PASS |
| D4 AudioMoth switch | PASS |
| D5 inputs, PV only | PASS |
| D6 inputs, battery only | PASS |
| D7 inputs, battery empty | PASS |
| D8 inputs, Pi off | PASS |
| D9 REGN-fed I2C side (recorded rule) | PASS |
| E1 gate charge against REGN limit | PASS |
| E2 REGN LDO SOA at 52 V | PASS |
| E3 high-side gate voltage against the refresh threshold | PASS |
| K1 own diff script, six seeded faults | PASS |
| K2 `jlc_bom_cpl.py` as a gate | FAIL (B1, B2) |

58 items here: 51 PASS, 3 FAIL, 4 UNVERIFIED. With the 32 checklist rows: 90 items, 77 PASS, 5 FAIL, 7 UNVERIFIED, 1 N/A.

---

## Checks of the checkers

- Own diff script: six faults seeded into a copy of the netlist (two pins swapped, one pin dropped to unconnected, one net renamed, two nets merged, one component removed, one NC pin tied to GND). All six were reported.
- `scripts/netlist_diff.py` re-run on `out/audit/netlist.xml`: "differences: 0", RESULT INCOMPLETE for 56 unchecked pad orders. Agrees with my result. It was not seeded.
- `scripts/jlc_bom_cpl.py`: cannot fail. It reports its own counts and has no reference set. A count against the netlist exposes 16 missing parts.
- `state/calcs/thermal.py`, `protection_coordination.py`: not re-run. Six loss rows were recomputed by hand and agree.

## What I could not verify

- JLC stock of C388903 (9 per board once B1 is fixed), C4177 and C492401: the JLC page gave no stock figure.
- The DC-bias curve of GCJ32DR72A225KA01L (Murata); the calc uses a Taiyo Yuden proxy.
- L1001 saturation current in the Sunlord PDF (no text layer); the note says 12.8 A, the LCSC listing 16 A.
- Pack and harness wire gauge at J301 / J321.
- Pin numbering of TLV7022, ADS1115, INA237, TPS2553, USBLC6 and all diode packages (left to the pin auditors).
- Errata for the ICs; requirement tracing.
- Panel data. Cold Voc 52 V is an assumption (`pv_cold_voc.md`); the ACOV minimum is 0.70 V above it.
- Switching overshoot on Q101 / Q102 on the real layout (bench).
- How R152 / R153 open under 9.7 W.
- KICHG accuracy at 22.6 k (outside TI's tested points, already noted in the calc).

## Scores

- Electrical correctness: 8. Netlist equals intent; ratings hold; several calcs are stale but on the safe side.
- Protection and safety: 7. Layered and coherent; some recorded fault-case exceptions.
- Thermal: 7. Estimates are conservative; nothing measured.
- Manufacturability: 3. The assembly files omit 16 fitted parts.
- Testability and bring-up: 7. Test pads on every rail; links allow staged power-up (once fitted).
- Documentation and traceability: 7. Dense and traceable; the fab-pack claim "329 parts" was never checked against the schematic.
- Schedule realism: 5. The fix is a two-line script change and a rebuild, then stock for one more BOM line.
