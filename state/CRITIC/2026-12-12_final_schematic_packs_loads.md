NOT FIT to order as the fab pack stands: 1 BLOCKER, 1 MAJOR, 4 MINOR. The schematic of sheets 11 to 18 itself has no electrical BLOCKER or MAJOR; both come from the JLC BOM / CPL build, found while checking that the fitted parts of these sheets are really ordered.

# Final audit, schematic / electrical, sheets 11 to 18 (packs, docks, bank monitor, Pi supply, Starlink, AudioMoth / UI)

Auditor: independent, 12 Dec 2026. Inputs: `out/audit/netlist.xml` (as `audit_data/netlist.json`), `audit_data/footprints.json`, `out/schematic/*.pdf`, `refs/datasheets/*.pdf`, `out/fab/*`, `scripts/jlc_bom_cpl.py`, `scripts/fab_pack_cli.sh`, `state/intent/*`, `state/calcs/gpio_map.md`. Nothing in `kicad/`, `state/` (except this file) or `out/fab/` was changed. No DRC, no Copper tool was run.

Page numbers are PDF pages of the file named.

## 1. Findings

### B1 (BLOCKER, order pack): 15 fitted SMD parts are missing from `out/fab/BOM_JLC.csv` and `out/fab/CPL_JLC.csv`; three of them are on sheets 16 / 17

Refs, nets and what each does:

| Dropped ref | Sheet | Nets | Effect if not fitted |
|---|---|---|---|
| JP1002 (1 mohm 2512 link, Spec "FITTED") | 16 | PI_5V_BUCK to PI_5V_ANODE | The buck output never reaches Q1001 / +5V_PI. The Pi gets no 5 V. The Pi is the only computer: the board does nothing. |
| JP1201 (1 mohm 2512 link, Spec "FITTED") | 17 | SL_VIN to SL_OUT | U1201 output never reaches J1201. No Starlink power. |
| C1209 (2.2 uF 100 V 1210) | 17 | SL_OUT to GND | No bulk capacitor at J1201; only C1203 100 nF on the switch side. |
| JP101 (1 mohm 2512 link, Spec "FITTED") | 10 | CHG_BAT to CHG_LINK | The only path from the charger output to U105 / CHG_BUS. No pack is ever charged. |
| JP102 (0R 0603) | 06 | CHG_CE_N to CHG_CE_PIN | The BQ25756 CE# pin loses its R122 leg. |
| C108, C109, C110, C111, C156, C157, C158, C159 (2.2 uF 100 V 1210) | 05 | CHG_VIN to GND | All eight ceramic input capacitors of the buck-boost bridge. CHG_VIN is left with four 15 uF polymers and one 100 nF: no low-ESL hot-loop capacitance at Q101 / Q102. |
| D107 (12 A 100 V Schottky) | 10 | GND to CHG_BUS | The negative clamp on CHG_BUS (U105 OUT below -0.3 V case). |
| R138 (1.8 k) | 06 | CHG_ILIM to CHG_ILIM_RC | The ILIM pin RC leg is open. |

Evidence:
- `scripts/jlc_bom_cpl.py:7`: `handfit = lambda ref: ref.startswith(("J", "TP", "NT")) or ...`. Every `JP*` ref starts with "J", so JP101, JP102, JP1001, JP1002, JP1201 are thrown out with the connectors. `out/fab/bom_raw.csv:64,65,68,69` list them with LCSC numbers and an empty DNP column; `BOM_JLC.csv` has no JP ref at all (the C4175647 line holds R501 only, `BOM_JLC.csv:106`).
- `scripts/fab_pack_cli.sh:13-14` groups the raw BOM by `Value,Footprint,LCSC`, and `scripts/jlc_bom_cpl.py:13` skips a whole group when its DNP cell is not empty. kicad-cli writes "DNP" on the group as soon as one member is DNP. `bom_raw.csv:3` = "C108,C109,C110,C111,C136,C156,C157,C158,C159,C1209 ... DNP" (only C136 is DNP); `bom_raw.csv:35` = "D103,D104,D107 ... DNP" (D103 / D104 DNP, D107 fitted); `bom_raw.csv:97` = "R137,R138 ... DNP" (R137 DNP, R138 fitted).
- The schematic says fitted: `(dnp no)` on C108, C1209, D107, R138 in the `.kicad_sch` files; `audit_data/footprints.json` has `dnp False`, `exclude_from_bom False`, `exclude_from_pos False` for all 15; `out/fab/pos.csv` has rows for them (e.g. lines 9, 114, 127, 188, 256).
- My own cross-check (netlist.json + footprints.json against BOM_JLC.csv / CPL_JLC.csv): 449 components, 329 in the BOM, 329 in the CPL; every fitted part that is not a J / TP / NT / fuse holder and is absent is one of the 15 above. No LCSC mismatch on the parts that are present.
- `out/BRINGUP.md:121` expects "JP1002 as assembled (fitted)". `out/ORDER_NOTES.md` hand-fit table does not list any of the 15.

What fails in practice: the boards come back from JLC with no Pi supply path, no Starlink path, no charge path and no ceramic input capacitors on the charger bridge. The three links can be hand-soldered (2512 strips on 2 oz pours), but nobody is told to, and a charger first run with JP101 bridged by hand and C108-C159 still missing would switch 40 V PV into a hot loop with no ceramic.

Why the pack's own check did not see it: the script only compares the BOM it wrote with the CPL it wrote ("BOM refs without CPL"), so 329 = 329 passes. It never compares with the schematic's fitted parts.

Suggested fix (no board change): in `jlc_bom_cpl.py` treat only real hand-fit refs as hand-fit (match `^J\d` not `JP`), and decide DNP per ref, not per group (export the raw BOM ungrouped or with `${DNP}` in the group key); re-run; require "fitted schematic parts minus named hand-fit list = BOM refs" before upload. Expected result: 344 assembled refs (329 + 15) if the JST headers stay hand-fit.

Domain note: this is 10.3 (BOM / CPL). I report it because JP1002, JP1201 and C1209 are parts of my sheets.

### M1 (MAJOR, order pack): nine fitted connectors of sheets 08 to 18 are in neither the JLC BOM nor the hand-fit buy table

Refs: J101, J102, J402, J432 (BM02B-GHS-TBT, LCSC C161690, SMT), J1401 (BM05B-GHS-TBT, C189891, SMT), J1402 (BM07B-GHS-TBT, C5305068, SMT), J1701 (BM06B-GHS-TBT, C189892, SMT), J1201 (JST B2PS-VH, C158007, TH), JP1001 (PZ254V-11-02P, C492401, TH).

Evidence: `bom_raw.csv:55,60-63,67` (all with LCSC numbers, DNP empty); none in `BOM_JLC.csv` / `CPL_JLC.csv` (same `startswith("J")` filter). `out/ORDER_NOTES.md` buy table has one connector row: "J201, J301, J321, J401, J431, J1001". The text line "and the other J headers: hand-fit (D-014)" names no part, quantity or source, and D-014 point 7 (`state/DECISIONS.md:126`) leaves open only "who fits the through-hole Molex headers".

What fails in practice: the boards arrive with no NTC headers (A packs never pass the temperature gate, docks have no temperature reading), no AudioMoth / USB headers, no button header and no Starlink header, and nothing in the order buys them. Seven of the nine are 1.25 mm pitch SMT parts that JLC can place.

Suggested fix: put the seven JST GH parts on the JLC BOM / CPL (they have LCSC numbers; check stock), and add J1201 and JP1001 either to the BOM or to the hand-fit table with quantity and source.

### m1 (MINOR): U1201 DEN high level has 0.11 V worst-case margin, and goes under the threshold during the start burst

Ref / pin / net: U1201.3 DEN, SL_DENP, through D1205 (BAT54) + R1202 4.7 k from SL_SW_EN (Pi GPIO12). Sheet 17 note 5.
Calculation (author's, re-checked): 2.9 V (Pi VOH min) - 0.32 V (D1205) - 0.12 V (25 uA in R1202) - 0.35 V (GND-pin lift, 7.4 mA x R1206 47 ohm) = 2.11 V against VDI(TH) max 2.0 V (`btg7016a-1epw.pdf` p.19). In the 22 kHz / 30 % start burst the hold node droops to 1.91 V.
What fails: if DEN reads low while IN is high and the dish draws less than IL(IDLE) 0.9 to 1.7 A, the part enters idle mode with overcurrent, I2t and temperature protection off (p.25, 6.1.7). Typical parts (threshold 1.3 V) have 0.8 V of margin.
Suggested: bench-measure TP1204 against TP on SL_DGND with the dish idle; if cheap before order, a lower-drop path for DEN (smaller R1202 is not in Infineon's table; a second GPIO is not available), so this stays a bring-up check.

### m2 (MINOR): I2t curve 3 can trip under the design's own 6.00 A dish bound

Ref: R1205 21.5 k (U1201.5). `btg7016a-1epw.pdf` p.55: curve 3 window 20.74 to 22.46 k, IDC 5.5 / 6.1 / 6.7 A. `state/intent_netlist.yaml:2105` gives the dish bound as 6.00 A (60 W at 10 V). A minimum part latches off a dish that holds more than 5.5 A for tens of seconds. Recorded choice (V6e). Settled by a bench run at low bus voltage, or R1205 = 14.7 k (curve 2, 6.1 A min) / 9.76 k (curve 1, 6.8 A min) if the J1201 lead rating allows.

### m3 (MINOR, recorded exception): a reversed pack exceeds the LM74800 OUT rating

Ref / pin / net: U304.9, U324.9, U407.9, U437.9 (OUT) on PK_A1 / PK_A2 / P1_PK / P2_PK. `lm7480-q1.pdf` p.4: OUT to GND -0.3 V min with V(A) > 0. A reversed pack is clamped at about -1 V by the unidirectional TVS (D306 / D326 / D401 / D431) until the 10 A fuse or the pack PCM opens. The LM74700 discharge side is safe (ANODE -65 V, `lm74700-q1.pdf` p.5). Sheet 11 note 7 says the same. Needs a mis-built harness (keyed plugs); `out/BRINGUP.md:139` has the harness polarity check. No change asked; this is why S-25 and S-41 below are FAIL.

### m4 (MINOR, documentation): `out/HARNESS.md` does not exist; the far ends of four harnesses are not on file

`out/ORDER_NOTES.md:29,82` point to `out/HARNESS.md`; no such file in the repo (`find . -iname "*harness*"` gives only `scripts/harness_tags.py` and `refs/pcb_envelope/harness_routes.json`). The Pi harness map exists only in sheet 16's note and `state/calcs/gpio_map.md`. Not on file: the dock carrier / Maxnetic pin numbers (sheet 13 note: "Maxnetic pin number per function NOT ON FILE"), the USB pin order at the Pi end of J1402 and at the bulkhead end of J1401, the button's LED polarity on J1701 pins 1 / 2, the dish-lead polarity beyond the sheet 17 note. Does not block the PCB order; blocks building harnesses from the repo.

## 2. Coverage checklist

Twin sheets: a normalised diff of sheet 11 against 12 and of 13 against 14 (refs and A1/A2, P1/P2 names folded) shows no difference in parts, values, footprints or connectivity, so each twin line below was checked on both.

| Item | Result | Evidence |
|---|---|---|
| U302, U303, U322, U323, U405, U406, U435, U436 LM74700QDBVRQ1 (discharge ideal diodes) | PASS | `lm74700-q1.pdf` p.3 Table 5-1: 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE = netlist. ANODE = pack node = FET source, CATHODE = BAT_BANK = FET drain, VCAP cap 0.47 uF to ANODE, EN to ANODE through 10 k (p.3 "can be connected to ANODE"), EN 65 V max (p.5). |
| U1002 LM74700QDBVRQ1 (Pi OR-ing) | PASS | Same pin table. ANODE / EN = PI_5V_ANODE 5.16 V (operating 4 V min, POR rising 3.9 V max, p.6), CATHODE = +5V_PI, C1013 VCAP to ANODE, GATE to Q1001.4. Pump 8 V min at 3.2 V anode (p.7); Q1001 VGS +/-20 V. |
| U304, U324, U407, U437 LM74800QDRRRQ1 (charge paths) | PASS | `lm7480-q1.pdf` p.3 Table 6-1: 1 DGATE, 2 A, 3 VSNS, 4 SW, 5 OV, 6 EN/UVLO, 7 GND, 8 HGATE, 9 OUT, 10 VS, 11 CAP, 12 C, pad RTN = netlist. A = x_CHG_IN (source of the DGATE FET), C / VS / VSNS / SW = x_DC_MID ("short them together and connect to VS", p.3), CAP to VS 0.1 uF, VS to GND 0.1 uF, A to GND 0.1 uF, OUT = pack node, OV to GND (no OV cut here; U105 does it), RTN pad unconnected ("Leave exposed pad floating", p.3). |
| Q305, Q306, Q325, Q326, Q403, Q404, Q433, Q434 NTMFS5C670NL (discharge) | PASS | `ntmfs5c670nl.pdf` p.1: S 1-3, G 4, D 5. S = pack node, D = BAT_BANK: body diode pack to bank. |
| Q307 / Q308, Q327 / Q328, Q405 / Q408, Q435 / Q438 (charge pairs) | PASS | DGATE FET S = x_CHG_IN, D = x_DC_MID; HGATE FET S = pack node, D = x_DC_MID. Common drain, body diodes cathode to cathode: blocks both ways when off. Matches the common-drain circuit of `lm7480-q1.pdf` (VS at the mid point, p.3). |
| U465 ADS1115IDGSR | PASS | `ads1115.pdf` p.3 Table 4-1 (DGS): 1 ADDR, 2 ALERT/RDY, 3 GND, 4 AIN0, 5 AIN1, 6 AIN2, 7 AIN3, 8 VDD, 9 SDA, 10 SCL = netlist. ADDR to GND = 1001000b = 0x48 (p.20). ALERT/RDY unconnected (allowed, p.29). |
| U501 INA237AIDGSR | PASS | `ina237.pdf` p.3 Table 5-1: 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+ = netlist. A1 = A0 = GND = 0x40 (p.18). IN+ on BAT_BANK (supply side), IN- on VBAT_SYS (load side), VBUS on BAT_BANK. Inputs may be live with VS off (p.12). |
| U502 PAC1954T-E/4MX | PASS | `pac195x.pdf` p.17 Table 3-1 (VQFN): 1 SLOW, 2 VDD, 3 GND, 4 SCL, 5 SDA, 6 ADDRSEL, 7 SENSE3-, 8 SENSE3+, 9 SENSE4-, 10 SENSE4+, 11 SENSE1+, 12 SENSE1-, 13 SENSE2+, 14 SENSE2-, 15 GPIO, 16 PWRDN, EP = netlist. ADDRSEL 0 ohm = 0x10 (p.34 Table 6-1). SLOW low = 1024 sps, PWRDN high = active, EP to GND (p.19). Sense pins 40 V abs max, may be live before VDD (p.5, p.17 note 3). |
| U502 channel polarity (R317, R337, R423, R453; NT301 / 302, NT321 / 322, NT401 / 402, NT431 / 432) | PASS | Each SENSEn+ goes through its net tie to the CHG_BUS pad of the shunt (supply side), each SENSEn- to the x_CHG_IN pad (load side): ch1 A1, ch2 A2, ch3 P1, ch4 P2. Charge current reads positive. 7.64 A x 5 mohm = 38 mV of 100 mV. |
| R501, R502, R503, C501 (bank shunt and filter) | PASS | 1 mohm between BAT_BANK and VBAT_SYS, 10 ohm + 10 ohm + 0.1 uF differential into U501. |
| U1001 TPS56837RPAR | PASS | `tps56837.pdf` p.3 Table 4-1: 1 EN, 2 FB, 3 AGND, 4 PG, 5 SS, 6 SW, 7 BOOT, 8 VIN, 9 PGND, 10 MODE = netlist. No exposed pad. |
| R1002, R1003, R1004, R1020 (FB divider) | PASS | VFB 0.600 V (0.591 to 0.609, p.5). 0.6 x (1 + (49.9 + 75 000 + 909) / 10 000) = 5.158 V; corners 5.08 to 5.24 V. Eq. 6 p.18. |
| R1007, R1022, R1023, C1018, JP1001 (EN / UVLO) | PASS | EN on 1.18 V typ / 1.26 max, off 1.07 typ, Ip 1 uA, Ih 3 uA (p.5), Eq. 2 to 4 p.14. Start 1.18 x 10.12 - 0.10 = 11.85 V, stop 1.07 x 10.12 - 0.39 = 10.44 V. EN at the 26 V clamp 2.67 V (6 V abs max, p.4). JP1001 fitted with a jumper: start 6.2 V. Default: buck on whenever the bus is above the cut, by design (no MCU). |
| R1001, C1012, C1011, R1006, C1001, R1005, L1001, C1002 to C1004 (mode, soft start, boot, feed-forward, LC) | PASS | MODE 10 k = 500 kHz, ILIM-1 7.2 A typ (p.13 Table 6-1). SS 47 nF x 0.6 V / 6 uA = 4.7 ms (p.13 Eq. 1). BOOT 0.1 uF to SW (p.3). 3.3 uH, 3 x 22 uF GRM32ER71E226KE15L, 150 pF feed-forward = the 5 V / 500 kHz row of Table 7-2 (p.19). |
| R1008, TP1004 (PG) | PASS | Open drain, 100 k to PI_5V_BUCK 5.16 V (6 V abs max, p.4). Test pad only. |
| C1007 to C1009, C1015, C1016, C1010 (buck input) | PASS | 5 x 10 uF 50 V + 0.1 uF on VBAT_SYS at VIN / PGND. Ripple estimate in S-32. |
| Q1001 BSC014N04LS, C1013, C1017, C1005, C1006 | PASS | `bsc014n04ls.pdf` p.1: S 1-3, G 4, D 5-8. S = PI_5V_ANODE, D = +5V_PI: body diode buck to Pi; blocks a Pi on USB-C from feeding the buck. |
| JP1002 (fitted link) | FAIL | Electrically right; not in the JLC BOM / CPL. B1. |
| U1201 BTG7016A-1EPW | PASS | `btg7016a-1epw.pdf` p.7-8: 1 GND, 2 IN, 3 DEN, 4 IS, 5 I2t, 6 IDL, 7 OCT, 8-10 and 12-14 OUT, 11 NC, EP VS = netlist. All six OUT pins joined. IDL open (p.7 "left open"). |
| R1206, C1201, C1202, C1203 (GND network, VS, COUT) | PASS | RGND 47 ohm, CVSGND 22 nF, CVS1 100 nF, COUT 100 nF for CLS (p.77-78). |
| R1201, R1211 (IN) | PASS | RIN 4.7 k (p.77). Off level with the IN latch pull-up 25 uA: 9.4 k x 25 uA = 0.24 V under VDI(TH) min 0.8 V (p.19). Default off with the Pi off / booting. |
| D1205, C1212, R1213, R1202 (DEN peak hold) | PASS | IN high + DEN high = I2t with diagnosis mode, all protections on (p.24, 6.1.6). Margin thin: m1. |
| R1204 30.1 k (OCT), R1205 21.5 k (I2t) | PASS | IOCT = 0.5 V / 30.1 k = 16.6 uA, inside 6.5 to 55.6 uA and under 30 uA (no VDS reduction, p.40). 21.5 k inside curve 3 (p.55). Floor against the dish bound: m2. |
| R1207, R1208, R1212, C1204, D1202 (IS to ADC) | PASS | RSENSE seen by IS = 1 k parallel 6 k = 857 ohm, above 820 ohm (p.57). Fault / saturation 15 mA x 857 = 12.9 V at IS, x 1.3 / 6.0 = 2.79 V at AIN2, under 3.3 V + 0.3 V; D1202 K on PI_3V3. |
| D1201 SS54, D1204 SMDJ16A | PASS | D1201 K = SL_VIN, A = GND (freewheel). D1204 K = SL_OUT, A = GND. `ss54_mdd.pdf` p.1 band = cathode. |
| JP1201 (fitted link) | FAIL | Electrically right; not in the JLC BOM / CPL. B1. |
| C1209 | FAIL | Fitted in the schematic; dropped from the JLC BOM / CPL with the C136 group. B1. |
| C1211, R1229 (DNP damper) | PASS | `(dnp yes)`, absent from BOM / CPL, in parallel with nothing needed. |
| U1401 TPS2553DBVR, R1401, R1402, R1404, C1401, C1402, C1404 | PASS | `tps2553.pdf` p.3: 1 IN, 2 GND, 3 EN (active high for TPS2553), 4 FAULT, 5 ILIM, 6 OUT = netlist. RILIM 52.3 k: 453 / 502 / 557 mA (Eq. 1 to 3, p.16-17; range 15 to 232 k). EN VIH 1.1 V (p.5), 4.7 k pull-down. FAULT open (open drain, unused). |
| C1403 10TPB150ML | PASS | + on AM_VBUS, - on GND; 10 V part on 5.2 V. |
| D1401 USBLC6-2SC6 | PASS | `usblc6-2.pdf` p.1: 1 and 6 I/O1, 3 and 4 I/O2, 2 GND, 5 VBUS = AM_DP, AM_DM, GND, AM_VBUS. |
| Q1701 NX138BK, R1701, R1702, R1703 | PASS | `nx138bk.pdf` p.2: 1 G, 2 S, 3 D. Low-side switch, gate pull-down 2.2 k, LED feed 100 ohm from PI_3V3. |
| D1701 to D1704 PESD5V0S1BL | PASS | Bidirectional, line to GND on PWRBTN_A / B, UI_LED_A / K. |
| D306, D326, D401, D431, D301 SMDJ16A | PASS | K on the pack node / BAT_BANK, A on GND; unidirectional (`smdj_brightking.pdf`, `state/datasheets/tvs_bat_smdj16a.md` p.2). |
| D402, D432 BAS21 | PASS | `bas21.pdf` p.2 Table 2: 1 A, 2 n.c., 3 K. A = GND, K = Px_NTC_M (negative clamp). |
| D403, D404, D433, D434 PESD24VL1BA | PASS | Bidirectional, on the two NTC wires at J402 / J432. |
| F301, F321, F401, F431 | PASS | In series between the header + pin and the pack node, TVS behind the fuse. Holder / fuse fit is another auditor's. |
| JP302, JP322, JP401, JP431 (DNP bypass strips) | PASS | Pack node to BAT_BANK across the discharge pair; `(dnp yes)`; absent from BOM / CPL. The board works without them. |
| R314, R315, R334, R335, R421, R422, R451, R452 and the VCAP / CAP / node capacitors of sheets 11 to 14 | PASS | 10 k EN feeds from each pack node; C306 etc. 0.47 uF VCAP to ANODE; C308 etc. 0.1 uF CAP to VS; C309 to C312 and twins at OUT / CATHODE / A / VS. |
| R416 to R420, R446 to R450, C409, C439 (wing NTC front ends) | PASS | PI_3V3 - 47 k - NTC - 2.2 k - GND; tap through 4.7 k + 150 k / 33 k (x 0.1758) + 100 nF to AIN0 / AIN1. |
| R429, R430, R459, R460 (dock EN) | PASS | 2.7 k pull-down at the line, 33.2 k in series to EN/UVLO. EN high 3.3 V above V(UVLOR) max 1.267 V; off 0.24 V under V(ENF) min 0.3 V (`lm7480-q1.pdf` p.5, p.16). |
| C469, C502, C507 | PASS | 0.1 uF on PI_3V3 for U465, U501, U502. |
| J301, J321 Molex 39-30-1040 | PASS | `molex_sd-5569-002_minifit_ra_header.pdf` p.1 hole layout (component side): circuit 1 front row right, circuit 3 behind it. Board pads (footprints.json): pad 1 (98.31, 92.43) front right = GND, pad 3 (98.31, 86.93) back right = pack +, pads 2 / 4 unconnected. Matches the drawing and the sheet note. |
| J401, J431 Molex 39-30-1020 | PASS | Same drawing, 5569-02A2: circuit 1 = front hole. Pad 1 front = GND, pad 2 back = Px_PORT. |
| J402, J432 BM02B-GHS-TBT | UNVERIFIED | Board side: 1 = NTC, 2 = NTC return. Which harness wire lands on pin 1 is not on file (m4). An NTC is not polarised, so a swap changes only which wire carries the 2.2 k return. |
| J1001 Molex 43045-2001 | PASS | `molex_sd-43045_microfit_ra_header.pdf` p.1 PCB layout: circuits 1 to N/2 in the front row from the right, N/2+1 to N in the back row. Board: pads 1 to 10 at x 49.08 (front, body side), 11 to 20 at x 46.08, pad 1 at the right seen into the mating face. +5V_PI on 10 / 20 (one column), GND on 4, 5, 8, 9, 18, 19. Pi end per `state/calcs/gpio_map.md` and `state/datasheets/rpi5.md` section 1.2: GPIO17 pin 11, GPIO27 pin 13, GPIO12 pin 32, GPIO24 pin 18, GPIO23 pin 16, GPIO13 pin 33, GPIO22 pin 15, SDA pin 3, SCL pin 5, 5 V pins 2 / 4, 3V3 pin 1 or 17. |
| J1201 JST B2PS-VH | PASS | 1 = GND, 2 = SL_OUT, as the sheet note (2 = barrel centre). Dish-lead polarity is a build check (m4). |
| J1401, J1402 (USB) | UNVERIFIED | Board side consistent: 1 VBUS, 2 D-, 3 D+, 4 GND on both; J1402.1 (the Pi's VBUS) goes to TP1402 only. Far-end pin order not on file (m4). |
| J1701 (button + LED) | UNVERIFIED | 1 LED +, 2 LED -, 3 / 4 button, 5 / 6 open. The button's own lead order is not on file (m4). |
| JP1001 | PASS | VBAT_SYS to PI_FORCE (R1022). Open by default. Not on a buy list: M1. |
| Test points of sheets 11 to 18 | PASS | Each on the net its label names (netlist). TP1001 / TP1202 pad 2 = GND. |
| Control pins, default state with no firmware and with the Pi off | PASS | Dock charge EN low (R429 / R459), Starlink IN / DEN low (R1211), AudioMoth EN low (R1402), LED off (R1703). Worst case with a Pi pad pull-up (37 k from 3.465 V): 0.24 V / 0.39 V / 0.39 V / 0.20 V, all under the off levels. A-pack charge EN (U304.6 / U324.6) is pulled to CHG_REGN by 100 k and held low by U104 / U102: low when the charger has no REGN. Discharge diodes and the Pi buck are on by design. |
| Active-high / active-low polarity | PASS | LM74800 EN/UVLO, BTG IN / DEN, TPS2553 EN (not TPS2552), TPS56837 EN: all active high, all driven high = on. PAC1954 PWRDN active low, tied high. |
| Logic levels, nothing above 3.3 V on a Pi GPIO | PASS | Every J1001 GPIO net ends on a gate, an EN input, a diode anode or a pull-down to GND. No pull-up to another rail on any of them. I2C_A has no pull-up on this board; U106 B side is on PI_3V3. PWRBTN_A / B go to the Pi's J2 pads, not to GPIO. |
| I2C bus A: devices and addresses | PASS | 0x10 U502, 0x40 U501, 0x48 U465, 0x6B U101 behind U106 (`bq25756.pdf`: "address 0x6B"). No collision. |
| I2C pull-ups | PASS | Bus A: only the Pi's fixed 1.8 k on GPIO2 / GPIO3 (`rpi5.md` line 107); rail = the Pi's 3.3 V, present whenever the bus master is. Charger side: R174 / R175 10 k to CHG_REGN. U106 keeps its drivers off until VCCB > 2.5 V and VCCA > 0.8 V (`tca9517a.pdf` p.16), so a dark charger does not hold bus A. |
| ADC / monitor pins against abs max in every power state | PASS | AIN0 / AIN1: NTC wire shorted to 14.6 V gives 14.6 x 0.1758 = 2.57 V; with PI_3V3 off the pin current is under 0.1 mA through 154.7 k (10 mA allowed, `ads1115.pdf` p.4). AIN2: 2.79 V max, clamped to PI_3V3. AIN3 = VDD. INA237 and PAC1954 inputs rated 85 V / 40 V independent of supply. |
| ADC input filters | PASS | AIN0 / AIN1 27 k x 100 nF; AIN2 4.7 k / 1.3 k x 10 nF; INA237 10 ohm x 2 + 0.1 uF. PAC1954: none, and none required ("No input filters are required", `pac195x.pdf` p.1). |
| ERC warning U502.15 (GPIO on a PWR_FLAG net) | PASS | Pin 15 is tied to GND. Default "GPIO, Input mode"; as an output it is open drain (`pac195x.pdf` p.17, p.19). It can never fight GND. The warning is only the pin type (bidirectional) meeting the PWR_FLAG on GND. Harmless. |
| Polarity of every TVS, diode, LED | PASS | Rows above. The only LED is off-board (button ring): polarity at J1701 is a harness item (m4). |
| Reverse-plugged pack | FAIL | m3 (recorded exception). |
| Fitted parts of sheets 11 to 18 present in the JLC BOM / CPL | FAIL | B1, M1. |
| Hand-fit list complete | FAIL | M1. |
| Harness documents | UNVERIFIED | m4. |

## Online checklist items

| ID | Result | Evidence |
|---|---|---|
| S-07 | PASS | Sheets 11-18: ADDR / A0 / A1 / ADDRSEL / SLOW to GND, PWRDN to VDD, MODE 10 k, OV to GND, I2t / OCT resistors, every EN with a pull; sheets 04-10: CE#, FSW, ILIM, ACUV / ACOV, U105 EN / OV all on resistors (netlist). |
| S-08 | PASS | Logic FET gates have pull-downs (R1703, R113, R429 / R459, R180; Q110-Q114 through 1 M to a pulled line; Q201 R202 + D202); power FET gates are held by their LM74700 / LM74800 / BQ25756 drivers as in TI's circuits (no external G-S resistor). |
| S-09 | PASS | Bus A pull-ups on the Pi's 3.3 V (rail of the master); CHG_SCL / SDA and U104 / U102 outputs to CHG_REGN (off = safe low); U1001 PG to PI_5V_BUCK; unused open-drain pins left open. |
| S-10 | PASS | All Pi lines are 3.3 V into gates / EN pins with thresholds under 2.0 V; U106 translates to the 5 V REGN side; enable polarities checked at each datasheet (coverage table). |
| S-11 | PASS | 0x10, 0x40, 0x48, 0x6B: unique. Recovery: the Pi is the only master and can clock SCL on GPIO3; no reset line or switchable segment on the board. |
| S-25 | FAIL | PV: F201, Q201, D201 / D204-D207, ACUV / ACOV. Packs: fuse + TVS + U105 OV + buck EN cut, but a reversed pack is only crowbarred and takes U304 / U324 / U407 / U437 OUT below -0.3 V (m3, recorded exception). |
| S-27 | PASS | SL_OUT: U1201 OCT + I2t; AM_VBUS: U1401 0.5 A; +5V_PI: U1001 valley limit + hiccup; pack / dock ports: 10 A fuses, dock charge path off by default; LED feed 100 ohm; NTC feeds 47 k. |
| S-28 | PASS | Charge paths Q307 / Q308, Q327 / Q328, Q405 / Q408, Q435 / Q438 and Q108 / Q109 are common-drain pairs; discharge and Pi paths need one-way blocking only and use one FET each. |
| S-29 | PASS | LM74700 reverse turn-off 0.45 / 0.75 us (`lm74700-q1.pdf` p.7), LM74800 DGATE 0.5 / 0.875 us (`lm7480-q1.pdf` p.6); used in `state/calcs/pack_isolation.md:22`, `pack_isolation_a1.md:123`. FET pulse rating 440 A. |
| S-30 | N/A | No hot-swap controller with an external sense resistor. Shunts R317 etc. sit upstream of the charge ideal diodes on purpose (charge-only reading, D-044); R501 sits after the OR node. |
| S-32 | UNVERIFIED | Pi buck: 5 x 10 uF + 0.1 uF, my estimate about 0.19 V p-p at 5.3 A with 13.7 uF effective, cable ripple small; charger input: C108-C159 are the filter and are missing from the BOM (B1); no conducted-noise calculation on file for either. |
| S-34 | PASS | INA237 (`ina237.pdf` p.12) and PAC1954 (`pac195x.pdf` p.17 note 3) allow inputs before supply; ADS1115 inputs are fed from PI_3V3 or current-limited; TCA9517A any order (p.16); LM74800 VS from the FET mid point; BTG IN / DEN behind 4.7 k with VS off. BQ25756 sequencing not re-checked here. |
| S-35 | PASS | ADS1115 AIN0-2 RC filtered and under VDD + 0.3 V or current-limited in every state; INA237 10 ohm / 0.1 uF; PAC1954 needs none (p.1); AIN3 = VDD. |
| S-36 | PASS | Every pin that leaves the enclosure has a clamp: pack / dock / PV / dish TVS, NTC PESD24 + BAS21 or zener, USB USBLC6, button / LED PESD5V0. The internal Pi harness J1001 has none, by intent. Clamp placement is a layout check, not done here. |
| S-37 | PASS | NTC leads 4.7 k + 150 k (docks), 2.2 k (A packs); SL_SW_EN 4.7 k; dock EN 33.2 k; IS 4.7 k. Direct by design: I2C, USB data, and Pi lines that end on a FET gate or TPS2553 EN. |
| S-38 | PASS | One LED (button ring, off-board): R1701 100 ohm from 3.3 V, sized on the E-Switch PV0 2.8 V / 1.8 V figures (`state/intent/B17_ui.yaml:40`). No LED on the board. |
| S-41 | FAIL | Losses of the ideal-diode paths are in the sheet notes and `state/calcs/pack_isolation*.md`; reverse-battery protection is the TVS crowbar + fuse only and exceeds the LM74800 OUT rating (m3, recorded exception). |
| S-42 | UNVERIFIED | Board ends checked against the Molex drawings and the Pi pin table (J301, J401, J1001 rows above); `out/HARNESS.md` is missing and the dock, USB and button far ends are not on file (m4). |

## 3. What I could not verify

- The far ends of the harnesses (m4): dock carrier / Maxnetic pin numbers, USB pin order, button LED polarity, dish lead.
- The Pi 5 default pull direction per GPIO and the voltage on the J2 button pads: not published (the design worst-cases a pull-up; D1701 / D1704 are 5 V parts).
- The BTG7016A behaviour into the real dish (input capacitance, CLS start): bench only.
- JST GH / VH footprint pin-1 position against the JST drawings: left to the footprint auditor.
- Live LCSC stock of the nine connectors of M1 and of C4175647 at the higher quantity B1 needs (4 more per board): `audit_data/lcsc_live.tsv` covers only the lines already in the BOM.
- Whether JLC's parser would have flagged anything: not applicable, the parts are simply absent from both files.
- Passive voltage / power ratings, MOSFET SOA, the net-by-net intent diff and sheets 03 to 10 pin tables: other auditors. I read sheets 03 to 10 only for the online checklist rows and B1.

## 4. Checks of the checkers

- Re-derived the assembled-part list from `netlist.json` + `footprints.json` and compared it with `BOM_JLC.csv` / `CPL_JLC.csv`: this is what found B1 and M1. The pack's own check (`jlc_bom_cpl.py` last line) compares its BOM with its CPL only and cannot fail on a part it dropped itself.
- Re-computed the buck set point, the EN cut levels, the TPS2553 limit, the NTC divider and the IS scaling by hand from the datasheet equations: all agree with the values on the sheets.
- Normalised diff of the twin sheets (11 / 12, 13 / 14): identical.
- No fault was seeded into any script. ERC / DRC were not re-run (coordinator's re-run files read instead).

## 5. Scores (sheets 11 to 18 and their part of the order pack)

- Electrical correctness: 9 / 10. Every pin table and reference circuit checked matches the datasheet.
- Protection and safety: 7 / 10. Reverse pack is a crowbar; DEN margin is thin.
- Thermal: not scored (other auditors).
- Manufacturability: 3 / 10. The BOM / CPL drop 15 fitted parts and 9 connectors.
- Testability and bring-up: 8 / 10. Test pads on every EN and rail; dummy-load pads.
- Documentation and traceability: 7 / 10. Sheets are fully annotated; HARNESS.md is missing.
- Schedule realism: 6 / 10. The BOM fix is an hour; ordering without it costs a hand-rework round on every board.
