# B3 packs / docks, run 2 (battery bank side): harsh block review

Reviewer: independent block reviewer, run 2. Date 18 Dec 2026.
Inputs: `audit/blocks/B3_packs_docks.txt` (sub-netlist, kicad-cli 10.0.7), `audit/raw/schematic.pdf` pages 10 to 15, `kicad/dome-a-core/dome-a-core.kicad_pcb` (read-only, footprint positions and pads only), datasheets in `refs/datasheets/` (cited by file and PDF page; txt line numbers where given).
Calcs: `audit/tools/calcs_B3_packs_docks_run2.py`; its output is saved as `audit/tools/calcs_B3_packs_docks_run2.out.txt` and cited as `out:L<n>` (line number in that file).
Not read before writing: `state/CRITIC/`, `audit/AUDIT_REPORT.md`, any other review. Designer reasons are quoted only from the schematic sheet notes (pages 11 to 15), and only after a finding was formed.

## 1. Scope and what was checked

- Sheets 11 (pack A1), 12 (pack A2), 13 (dock R), 14 (dock L), 15 (bank bus and monitors) and the CHG_BUS distribution on sheet 10 (U105 OV barrier, D107, R143, JP103/JP104).
- Every IC pin of U105, U302/U303/U304, U322/U323/U324, U405/U406/U407, U435/U436/U437, U465, U501, U502 against the datasheet pin table, abs max and recommended conditions (section 2).
- Twin identity, pin by pin and part by part (value, MPN, footprint, DNP): A1 vs A2 (refs +20) and dock R vs dock L (refs +30) by script. Result: **0 net, value, MPN, footprint or DNP differences** in 27 A pairs and 40 dock pairs (out:L8, out:L13). The PAC1954 channel order (SENSE1 = A1, 2 = A2, 3 = P1, 4 = P2) and the shunt polarity (+ tap on CHG_BUS, - tap on the pack side, all four) are consistent with pac195x.pdf Table 3-1 p.17 (out:L18 to L29). The only twin difference found is in field text, not in the netlist (B3-012).
- Current paths per channel with element ratings and worst-case stress (section 1.1), and the eight fault cases asked for (section 1.2).
- Footprint spot checks from the board file: U502 VQFN-16 3x3 EP 1.1 matches pac195x.pdf p.84-85 (DS20006539D) 4MX drawing (E 3.00, D2/E2 1.10); LM74800 RTN pads are on their own no-connect nets (floating, as lm7480-q1 p.3, p.32 demand); J301/J321 pad 1/3 share a column 7.30 mm / 12.8 mm from the peg, same 7.30 mm peg offset as the KiCad 5569-02A2 footprint used for J401/J431; net ties NT301/302 etc. sit at the two ends of each 5 mohm shunt (Kelvin plausible).

### 1.0 Facts used and contradictions found

- Wing pack: `audit/FACTS.md` F2 still lists "PR-CU-R567 ... 7 A protection, charge 1.32 A standard / 3.3 A max". The repo superseded that on 6 Dec: `state/datasheets/batteryspace_266.md` says the wing is BatterySpace product 266, 16 A continuous, PCM over-current trip 90 to 110 A (PCM 5175 sheet), maximum charge 6.6 A, and that the 7 A / 1.32 A / 3.3 A figures "came from a different BatterySpace 2X4S flat 7A rate part". This review uses the product 266 figures; the FACTS row should be corrected (open question for the owner).
- LF-H (A) pack: 7 A protection + 7 A polyswitch, 3.45 A maximum charge are records only (state/calcs/mixed_bank.md line 14; "record, no pack datasheet", protection_coordination.md line 43). Every LF-H limit below is UNVERIFIED.

### 1.1 Current paths (all four channels identical, refs for A1 / A2 / dock R / dock L)

Charge path: CHG_BUS -> shunt (R317 / R337 / R423 / R453) -> Dc FET 1 Q307 / Q327 / Q405 / Q435 (DGATE ideal diode, source on CHG_IN) -> middle node -> Dc FET 2 Q308 / Q328 / Q408 / Q438 (HGATE switch, source on pack node) -> pack node -> fuse F301 / F321 / F401 / F431 -> J301 / J321 / J401 / J431.
Discharge path: pack node -> Dd-a and Dd-b in parallel (Q305+Q306 / Q325+Q326 / Q403+Q404 / Q433+Q434, each with its own LM74700) -> BAT_BANK -> R501 -> VBAT_SYS.

| Element | Part | Rating (datasheet) | Worst-case stress | Verdict |
|---|---|---|---|---|
| CHG_BUS shunt | WSLP2512 5 mohm 3 W | 3 W at 70 C (wslp.pdf p.1, per sub-netlist rating) | 8.44 A (hardware ceiling, sheet 10/11 notes): 0.36 W (out:L109-111) | OK |
| Dc FETs | NTMFS5C670NL | VDS 60 V, VGS +/-20 V, ID 17 A at TA 25 C / 12 A at TA 100 C on 650 mm2 2 oz (ntmfs5c670nl.pdf p.1) | VDS <= 26.0 V (pack TVS clamp); 8.44 A through both FETs in series: 8.44^2 x 6.1 mohm x 1.7 = 0.74 W per FET, +30 K at 41 K/W [calc, out:L45 method] | OK (copper area BLIND) |
| Pack-node TVS | SMDJ16A | VRWM 16.0, VBR 17.80 to 19.70 V, VC 26.0 V at 115.4 A (smdj_littelfuse.pdf p.2 line 130); VF 3.5 V at 100 A (p.1 line 48) | CHG_BUS up to 17.01 V before U105 opens (out:L39): below VBR min 17.8 V | OK |
| Fuse | Littelfuse 0891010 LP-MINI in Keystone 3557-2 | 10 A, 58 V DC, 1000 A interrupting, 7.59 mohm cold (littelfuse_lpmini_0891.pdf p.1) | A: 7 A pack limit (record); dock: up to 12.6 A one-dock worst case (B3-005) | A OK; dock SUSPECT |
| A header | Molex 39-30-1040 Mini-Fit Jr 4 ckt, 1 circuit per pole | wire-to-board, dual row 4 ckt, 18 AWG: 9.5 A per circuit (molex_ps-45750-001-001 p.9, 4.3) | 7 A pack limit (record) | OK at the record limit; record has no datasheet (UNVERIFIED) |
| Dock header | Molex 39-30-1020 Mini-Fit Jr 2 ckt, HCS 16 AWG | wire-to-board, dual row 2 ckt, 16 AWG: 12.5 A (molex_ps-45750-001-001 p.9, 4.3) | 12.59 A (B3-005) | SUSPECT |
| Dd FETs | NTMFS5C670NL x2 | as above | A 7 A: 0.13 W/FET both on, 0.51 W one FET (out:L45-46); dock 16 A (wing PCM continuous): 0.66 W both, 2.65 W one FET, +109 K (out:L47-49) | A OK; dock one-FET case FAIL (B3-005) |
| LM74700 | LM74700QDBVRQ1 | ANODE -65..65 V, CATHODE-ANODE -5..75 V (lm74700-q1.pdf p.5) | anode -3.5 V (reversed pack, TVS VF), cathode 14.6 V: C-A 18 V | OK |
| LM74800 | LM74800QDRRRQ1 | OUT >= -0.3 V when V(A) > 0; VS >= -1 V; C-A >= -5 V (lm7480-q1.pdf p.4) | OUT at -3.5 V or below on a reversed pack (B3-002) | FAIL on reversal |
| Bank shunt | CSS2H-2512 1 mohm 5 W | 5 W at 70 C (css2h-2512.pdf p.1); short-time overload 5x rated power for 5 s (p.1 line 73) | 12.6 A: 0.16 W (out:L106-107); VBAT_SYS short: several hundred A for ms (B3-010) | OK in service; fault UNKNOWN |
| PAC1954 | PAC1954T-E/4MX | SENSE pins -0.3..40 V, 32 V with VDD = 0; abs(SENSE+ - SENSE-) <= 500 mV (pac195x.pdf p.5) | CHG_BUS <= 17.01 V; differential up to ~1.1 V for ~5 us on a hard port short (out:L173-174) | FAIL on port short (B3-001) |
| INA237 | INA237AIDGSR | IN+/IN-/VBUS -0.3..85 V regardless of VS (ina237.pdf section 6.1 p.3) | 26 V clamp max | OK |

### 1.2 Fault cases (what the hardware does)

1. **Reversed pack or wing.** The reversed pack drives its pack node negative through the fuse; the unidirectional SMDJ16A (cathode on the pack node) conducts forward and clamps the node at its forward drop, up to 3.5 V at 100 A (smdj_littelfuse.pdf p.1 line 48), until the 10 A fuse or the pack PCM (wing: 90 to 110 A trip, batteryspace_266.md) opens. The Dd FETs see VDS = BAT_BANK + VF <= 18 V (60 V part), their body diodes are reverse-biased and each LM74700 sees ANODE negative, which it tolerates to -65 V and which sets V(AK) far below V(AK REV) -11 mV, so the gate is off (lm74700-q1.pdf p.5, p.6). BAT_BANK is therefore not dragged down. **But** the charge controller's OUT pin (U304.9 / U324.9 / U407.9 / U437.9) is on the pack node and sees the full negative clamp voltage against a -0.3 V absolute minimum (lm7480-q1.pdf p.4). If that path's EN is high, Q308 is on, so the middle node (VS, C) follows the pack node negative too: VS -1 V min and C-A -5 V min are also exceeded (p.4), and the CHG_BAT polymer capacitors dump into the TVS through R423 (differential over the PAC1954's 500 mV abs max, out:L173-174). See B3-002.
2. **Dock contact shorted to GND / enclosure while live.** (a) With a wing mated: the wing's current goes into the short on the wing side of F401; the board side loses its source, and U405/U406 see BAT_BANK > P1_PK and turn off within 0.45 us typ, 0.75 us max (lm74700-q1.pdf p.7). Reverse current from the bank during that time: about 100 to 110 A peak with an ASSUMED 100 nH loop, within the FET's 440 A IDM (out:L100-101; ntmfs p.1). The wing's own 0251010 fuse and PCM must clear the wing side. (b) With no wing and P1_CHG_EN high: the Maxnetic spring pins in A's wall are live from CHG_BUS. A hard short collapses the middle node, so U407's VS drops below V(VS_PORF) 1.9 to 2.3 V (lm7480-q1.pdf p.5) and both gates fall; VS then recovers from CHG_BUS through Q405's body diode and U407 restarts after 0.42 to 0.68 ms (out:L166-167): a hiccup. Each restart dumps the two 39 uF CHG_BAT polymers into the short, about 200 A for about 5 us with zero inductance (out:L173-174; inductance lowers this, UNKNOWN). A soft (wet) short above about 2.3 V keeps the path on and the charger delivers its regulated current into the leak indefinitely; nothing but firmware stops it. See B3-001.
3. **Hot-plug of a full wing onto an empty bank.** The wing's Dd pair conducts on its body diodes at once; the LM74700 gate comes up after 75 us + C(VCAP) x 6.6 V / I(VCAP) = up to 19.2 ms with 0.47 uF and the 162 uA minimum pump current (out:L88; lm74700-q1.pdf p.7). Inrush into the bank-side capacitance (about 30 uF ASSUMED) is about 55 A peak for a 4.4 V step and up to about 180 A for a 0 to 14.6 V step, tau about 2.4 us, 0.3 to 3.3 mJ (out:L85-86): within NTMFS IS / IDM (p.1). CATHODE-ANODE stays above -5 V while VSD < 5 V (lm74700-q1.pdf p.5). The A packs' Dd turn off (their anodes are now below the bank): no pack-to-pack current. Verdict: OK on the electrical side; contact erosion of the Maxnetic pins per mating is UNKNOWN (no arc rating on file).
4. **Pack whose BMS has opened (0 V) rejoining.** While the pack node is below the bank, its Dd pair is reverse-biased and off (VDS = bank - pack <= 14.6 V). On the charge side the LM74800 is supplied from CHG_BUS through Q307's body diode, turns both FETs on and the charger charges the pack through the PCM's discharge-FET body diode (S-8254 PCM, batteryspace_266.md; release behaviour NOT ON FILE). The bank only uses the pack once its voltage is the highest. Verdict: benign, with two caveats: the A packs cannot be held off by the Pi (A1_CHG_EN is the hardware TS window only), and a pack that presents a true short instead of an open terminal makes its LM74800 hiccup as in case 2b, dragging CHG_BUS down for every other pack.
5. **One pack at 14.4 V and one at 10 V on the same bank.** Discharge: the 14.4 V pack carries the whole load; the 10 V pack's LM74700 holds its FETs off (V(AK) = -4.4 V << -11 mV, p.6), VDS 4.4 V (out:L93). Charge: the 10 V pack's path pulls CHG_BUS down to about 10 V plus drops; the 14.4 V pack's LM74800 sees A < C and keeps Q1 off (V(AC_REV) -4.5 mV, 0.5 us, lm7480-q1.pdf p.5, p.6). No pack charges another while no FET is shorted (D-026 holds). The current into the 10 V pack is limited only by the charger's ICHG: see B3-003. The discharge split when the gap is smaller is in B3-004.
6. **Load short on VBAT_SYS.** There is no current limit or disconnect between BAT_BANK and VBAT_SYS: R501 (1 mohm) and every enabled Dd pair are in the loop. All four packs dump into the short at once, limited by their PCMs (wing 90 to 110 A trip; LF-H thresholds NOT ON FILE) and the four 10 A fuses. Whichever opens, all four packs leave the bus and the station is dark until the short is removed and (if fuses blew) the fuses are replaced. The Dd FETs (440 A IDM, ntmfs p.1) survive; R501's ms-scale pulse rating could not be read (css2h-2512.pdf p.4 pulse chart is a graph, text mangled): UNKNOWN. See B3-010.
7. **Charger at its OV limit with all packs disconnected.** CHG_BUS can rise to 15.98 to 17.01 V before U105 opens Q109 (out:L34-39; lm7480-q1.pdf p.5 V(OVR), OV deglitch 3.98 to 5.4 us p.7). With no pack, every charge path either is off (docks: P1/P2_CHG_EN low by default; A: NTC absent reads cold) or, for an A path whose pack is unplugged but whose NTC (J101, sheet 08) is still plugged, feeds the pack node and through the Dd pair the bank and the loads. All B3 parts are rated above 17 V (Dc/Dd FETs 60 V, SMDJ16A VBR min 17.8 V, PAC1954 40 V, INA237 85 V, ceramics 50 V). CHG_BUS is clamped against negative excursions by D107 (FSV12100V, the Schottky method of lm7480-q1.pdf p.33). Between 14.6 V and 17 V the cells are protected only by the pack PCMs (wing overcharge 15.6 V, batteryspace_266.md; LF-H NOT ON FILE). Verdict: board OK; cell protection in that band depends on records without datasheets.
8. **Pi off / booting / halted, every enable at default.** Discharge: all eight LM74700 are enabled by 10 k to their own anode (EN high threshold 2.6 V max, sink 5 uA max, lm74700-q1.pdf p.6), so every pack can always feed the bank. A charge paths: A1/A2_CHG_EN are pulled up to CHG_REGN by 100 k (sheet 08/09) and pulled low by the TLV7022 TS window; with REGN up and the pack in window they charge with no Pi; the ceiling is 2.30 A for all packs together (sheet 11 note 4). Dock charge paths: R429 / R459 2.7 k hold P1/P2_CHG_EN low; EN reaches V(UVLOR) 1.195 V min only if the Pi drives it (out:L75-80): the docks are never charged without firmware. Monitors U465/U501/U502 are on PI_3V3 and are unpowered when the Pi is off or halted with POWER_OFF_ON_HALT=1; their inputs tolerate that (PAC1954 SENSE 32 V with VDD = 0, pac195x.pdf p.5; INA237 85 V, ina237 section 6.1 p.3). A booting Pi: the line sits at 3.465 x 2.7 / 39.7 = 0.236 V against the ASSUMED pad pull-up (sheet 13 note 4); the relevant threshold is V(UVLOR) 1.195 V min, not V(ENF), so margin is large. Single fault R429 open: see B3-011.

## 2. Pin tables

Twin identity was proven by script (out:L8, out:L13): every LM74700 and LM74800 below connects pin for pin to the same function in its channel. All rows were generated from the sub-netlist.

### 2.1 LM74700QDBVRQ1 (Dd controllers), lm74700-q1.pdf Table 5-1 p.3 (DBV: 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE), abs max p.5, ROC p.5
**U302** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | A1_DDA_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | A1_DDA_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | A1_DDA_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | PK_A1 | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U303** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | A1_DDB_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | A1_DDB_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | A1_DDB_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | PK_A1 | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U322** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | A2_DDA_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | A2_DDA_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | A2_DDA_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | PK_A2 | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U323** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | A2_DDB_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | A2_DDB_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | A2_DDB_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | PK_A2 | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U405** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | P1_DDA_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | P1_DDA_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | P1_DDA_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | P1_PK | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U406** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | P1_DDB_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | P1_DDB_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | P1_DDB_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | P1_PK | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U435** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | P2_DDA_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | P2_DDA_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | P2_DDA_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | P2_PK | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |

**U436** (lm74700-q1.pdf Table 5-1 p.3, DBV)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | VCAP | P2_DDB_VCAP | charge-pump cap to ANODE, >=0.1 uF (p.5 ROC) | OK | lm74700-q1 p.3, p.5 |
| 2 | GND | GND | ground | OK | lm74700-q1 p.3, p.5 |
| 3 | EN | P2_DDB_EN | enable; may tie to ANODE for always-on (p.3); abs max -0.3..65 V, >=V(ANODE) when ANODE<=0 (p.5) | OK | lm74700-q1 p.3, p.5 |
| 4 | CATHODE | BAT_BANK | to FET drain; CATHODE-ANODE -5..75 V (p.5); COUT>=0.1 uF (p.5) | OK (COUT see B3-007) | lm74700-q1 p.3, p.5 |
| 5 | GATE | P2_DDB_G | to FET gate; GATE-ANODE <=15 V, FET VGS >=15 V (p.5) | OK | lm74700-q1 p.3, p.5 |
| 6 | ANODE | P2_PK | to FET source; -65..65 V (p.5); CIN >=22 nF (p.5) | OK | lm74700-q1 p.3, p.5 |


### 2.2 LM74800QDRRRQ1 (U105 OV barrier on sheet 10; Dc controllers on sheets 11 to 14), lm7480-q1.pdf Table 6-1 p.3, abs max p.4, ROC p.4, EC p.5-6
**U105** (lm7480-q1.pdf Table 6-1 p.3, DRR WSON-12)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | DGATE | CHG_OVP_DG | gate of FET Q1 (source on A) (p.3) | OK | lm7480-q1 p.3-5 |
| 2 | A | CHG_LINK | anode, Q1 source (p.3); -65..70 V (p.4); A-GND cap >=0.1 uF (p.4 ROC) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 3 | VSNS | CHG_OVP_MID | sense input; if SW unused short VSNS+SW to VS (p.3) | OK | lm7480-q1 p.3-5 |
| 4 | SW | CHG_OVP_SW | divider top / tie to VSNS+VS if unused (p.3) | OK (SW = ladder top, Fig. 9-4 p.16) | lm7480-q1 p.3-5 |
| 5 | OV | CHG_OVP_OV | OV threshold input, 1.195..1.267 V rising (p.5) | OK (trip 15.98..17.01 V, calc 1) | lm7480-q1 p.3-5 |
| 6 | EN/UVLO | CHG_OVP_EN | >1.267 V on, <0.3 V shutdown, 0..65 V (p.4, p.5) | OK | lm7480-q1 p.3-5 |
| 7 | GND | GND | ground | OK | lm7480-q1 p.3-5 |
| 8 | HGATE | CHG_OVP_HG | gate of Q2 (source on OUT); HGATE-OUT <=15 V (p.4) | OK | lm7480-q1 p.3-5 |
| 9 | OUT | CHG_BUS | Q2 source / output rail (p.3); OUT >= -0.3 V when V(A)>0, OUT-VS <=16.5 V (p.4) | OK (D107 FSV12100V Schottky K on CHG_BUS, the p.33 method) | lm7480-q1 p.3-5 |
| 10 | VS | CHG_OVP_MID | supply, to common-drain midpoint, 100 nF to GND (p.3); -1..70 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 11 | CAP | CHG_OVP_CAP | charge pump, 100 nF to VS (p.3); CAP-VS <=15 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 12 | C | CHG_OVP_MID | cathode, Q1 drain (p.3); C-A -5..85 V (p.4) | OK | lm7480-q1 p.3-5 |
| 13 | RTN (EP) | unconnected-(U105-RTN-Pad13) | leave floating, NOT GND (p.3, p.32) | OK | lm7480-q1 p.3-5 |

**U304** (lm7480-q1.pdf Table 6-1 p.3, DRR WSON-12)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | DGATE | A1_DC_G | gate of FET Q1 (source on A) (p.3) | OK | lm7480-q1 p.3-5 |
| 2 | A | A1_CHG_IN | anode, Q1 source (p.3); -65..70 V (p.4); A-GND cap >=0.1 uF (p.4 ROC) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 3 | VSNS | A1_DC_MID | sense input; if SW unused short VSNS+SW to VS (p.3) | OK | lm7480-q1 p.3-5 |
| 4 | SW | A1_DC_MID | divider top / tie to VSNS+VS if unused (p.3) | OK | lm7480-q1 p.3-5 |
| 5 | OV | GND | OV threshold input, 1.195..1.267 V rising (p.5) | OK (OV disabled by intent; the cut is U105) | lm7480-q1 p.3-5 |
| 6 | EN/UVLO | A1_CHG_EN | >1.267 V on, <0.3 V shutdown, 0..65 V (p.4, p.5) | OK | lm7480-q1 p.3-5 |
| 7 | GND | GND | ground | OK | lm7480-q1 p.3-5 |
| 8 | HGATE | A1_DC_HG | gate of Q2 (source on OUT); HGATE-OUT <=15 V (p.4) | OK | lm7480-q1 p.3-5 |
| 9 | OUT | PK_A1 | Q2 source / output rail (p.3); OUT >= -0.3 V when V(A)>0, OUT-VS <=16.5 V (p.4) | SUSPECT (B3-002: negative excursion on reversed pack) | lm7480-q1 p.3-5 |
| 10 | VS | A1_DC_MID | supply, to common-drain midpoint, 100 nF to GND (p.3); -1..70 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 11 | CAP | A1_DC_CAP | charge pump, 100 nF to VS (p.3); CAP-VS <=15 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 12 | C | A1_DC_MID | cathode, Q1 drain (p.3); C-A -5..85 V (p.4) | OK | lm7480-q1 p.3-5 |
| 13 | RTN (EP) | unconnected-(U304-RTN-Pad13) | leave floating, NOT GND (p.3, p.32) | OK | lm7480-q1 p.3-5 |

**U324** (lm7480-q1.pdf Table 6-1 p.3, DRR WSON-12)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | DGATE | A2_DC_G | gate of FET Q1 (source on A) (p.3) | OK | lm7480-q1 p.3-5 |
| 2 | A | A2_CHG_IN | anode, Q1 source (p.3); -65..70 V (p.4); A-GND cap >=0.1 uF (p.4 ROC) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 3 | VSNS | A2_DC_MID | sense input; if SW unused short VSNS+SW to VS (p.3) | OK | lm7480-q1 p.3-5 |
| 4 | SW | A2_DC_MID | divider top / tie to VSNS+VS if unused (p.3) | OK | lm7480-q1 p.3-5 |
| 5 | OV | GND | OV threshold input, 1.195..1.267 V rising (p.5) | OK (OV disabled by intent; the cut is U105) | lm7480-q1 p.3-5 |
| 6 | EN/UVLO | A2_CHG_EN | >1.267 V on, <0.3 V shutdown, 0..65 V (p.4, p.5) | OK | lm7480-q1 p.3-5 |
| 7 | GND | GND | ground | OK | lm7480-q1 p.3-5 |
| 8 | HGATE | A2_DC_HG | gate of Q2 (source on OUT); HGATE-OUT <=15 V (p.4) | OK | lm7480-q1 p.3-5 |
| 9 | OUT | PK_A2 | Q2 source / output rail (p.3); OUT >= -0.3 V when V(A)>0, OUT-VS <=16.5 V (p.4) | SUSPECT (B3-002: negative excursion on reversed pack) | lm7480-q1 p.3-5 |
| 10 | VS | A2_DC_MID | supply, to common-drain midpoint, 100 nF to GND (p.3); -1..70 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 11 | CAP | A2_DC_CAP | charge pump, 100 nF to VS (p.3); CAP-VS <=15 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 12 | C | A2_DC_MID | cathode, Q1 drain (p.3); C-A -5..85 V (p.4) | OK | lm7480-q1 p.3-5 |
| 13 | RTN (EP) | unconnected-(U324-RTN-Pad13) | leave floating, NOT GND (p.3, p.32) | OK | lm7480-q1 p.3-5 |

**U407** (lm7480-q1.pdf Table 6-1 p.3, DRR WSON-12)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | DGATE | P1_DC_G | gate of FET Q1 (source on A) (p.3) | OK | lm7480-q1 p.3-5 |
| 2 | A | P1_CHG_IN | anode, Q1 source (p.3); -65..70 V (p.4); A-GND cap >=0.1 uF (p.4 ROC) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 3 | VSNS | P1_DC_MID | sense input; if SW unused short VSNS+SW to VS (p.3) | OK | lm7480-q1 p.3-5 |
| 4 | SW | P1_DC_MID | divider top / tie to VSNS+VS if unused (p.3) | OK | lm7480-q1 p.3-5 |
| 5 | OV | GND | OV threshold input, 1.195..1.267 V rising (p.5) | OK (OV disabled by intent; the cut is U105) | lm7480-q1 p.3-5 |
| 6 | EN/UVLO | P1_CHG_ENP | >1.267 V on, <0.3 V shutdown, 0..65 V (p.4, p.5) | OK | lm7480-q1 p.3-5 |
| 7 | GND | GND | ground | OK | lm7480-q1 p.3-5 |
| 8 | HGATE | P1_DC_HG | gate of Q2 (source on OUT); HGATE-OUT <=15 V (p.4) | OK | lm7480-q1 p.3-5 |
| 9 | OUT | P1_PK | Q2 source / output rail (p.3); OUT >= -0.3 V when V(A)>0, OUT-VS <=16.5 V (p.4) | SUSPECT (B3-002: negative excursion on reversed pack) | lm7480-q1 p.3-5 |
| 10 | VS | P1_DC_MID | supply, to common-drain midpoint, 100 nF to GND (p.3); -1..70 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 11 | CAP | P1_DC_CAP | charge pump, 100 nF to VS (p.3); CAP-VS <=15 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 12 | C | P1_DC_MID | cathode, Q1 drain (p.3); C-A -5..85 V (p.4) | OK | lm7480-q1 p.3-5 |
| 13 | RTN (EP) | unconnected-(U407-RTN-Pad13) | leave floating, NOT GND (p.3, p.32) | OK | lm7480-q1 p.3-5 |

**U437** (lm7480-q1.pdf Table 6-1 p.3, DRR WSON-12)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | DGATE | P2_DC_G | gate of FET Q1 (source on A) (p.3) | OK | lm7480-q1 p.3-5 |
| 2 | A | P2_CHG_IN | anode, Q1 source (p.3); -65..70 V (p.4); A-GND cap >=0.1 uF (p.4 ROC) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 3 | VSNS | P2_DC_MID | sense input; if SW unused short VSNS+SW to VS (p.3) | OK | lm7480-q1 p.3-5 |
| 4 | SW | P2_DC_MID | divider top / tie to VSNS+VS if unused (p.3) | OK | lm7480-q1 p.3-5 |
| 5 | OV | GND | OV threshold input, 1.195..1.267 V rising (p.5) | OK (OV disabled by intent; the cut is U105) | lm7480-q1 p.3-5 |
| 6 | EN/UVLO | P2_CHG_ENP | >1.267 V on, <0.3 V shutdown, 0..65 V (p.4, p.5) | OK | lm7480-q1 p.3-5 |
| 7 | GND | GND | ground | OK | lm7480-q1 p.3-5 |
| 8 | HGATE | P2_DC_HG | gate of Q2 (source on OUT); HGATE-OUT <=15 V (p.4) | OK | lm7480-q1 p.3-5 |
| 9 | OUT | P2_PK | Q2 source / output rail (p.3); OUT >= -0.3 V when V(A)>0, OUT-VS <=16.5 V (p.4) | SUSPECT (B3-002: negative excursion on reversed pack) | lm7480-q1 p.3-5 |
| 10 | VS | P2_DC_MID | supply, to common-drain midpoint, 100 nF to GND (p.3); -1..70 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 11 | CAP | P2_DC_CAP | charge pump, 100 nF to VS (p.3); CAP-VS <=15 V (p.4) | OK (cap see B3-007) | lm7480-q1 p.3-5 |
| 12 | C | P2_DC_MID | cathode, Q1 drain (p.3); C-A -5..85 V (p.4) | OK | lm7480-q1 p.3-5 |
| 13 | RTN (EP) | unconnected-(U437-RTN-Pad13) | leave floating, NOT GND (p.3, p.32) | OK | lm7480-q1 p.3-5 |

### 2.3 PAC1954T-E/4MX U502 (sheet 15), pac195x.pdf Table 3-1 p.17 (PAC195X-1 pinout), abs max p.5, pins p.18-19, address Table 6-1 p.33

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | SLOW/ALERT1 (default SLOW input) | GND | low = 1024 SPS default | OK | p.17, p.19 |
| 2 | VDD | PI_3V3 (C507 0.1 uF) | 2.7 to 5.5 V, 100 nF near the IC | OK | p.5-6, p.18 |
| 3 | GND | GND | ground | OK | p.17 |
| 4 | SCL | I2C_A_SCL | pull-up to host VDD (on B7) | OK (pull-ups outside B3) | p.17 |
| 5 | SDA | I2C_A_SDA | open drain, pull-up | OK (pull-ups outside B3) | p.17 |
| 6 | ADDRSEL | GND | 0 ohm = 0010 000 (0x10) | OK, no clash with 0x40 / 0x48 (audit/raw/i2c_map.csv) | p.33 Table 6-1 |
| 7 | SENSE3- | P1_SNS_N (NT402 to P1_CHG_IN, R423 load side) | load side of shunt; 0 to 32 V; abs -0.3 to 40 V | OK | p.5, p.17 |
| 8 | SENSE3+ | P1_SNS_P (NT401 to CHG_BUS) | supply side; also the VBUS input (p.18) | OK; differential SUSPECT on a port short (B3-001) | p.5, p.17, p.18 |
| 9 | SENSE4- | P2_SNS_N | load side | OK | p.17 |
| 10 | SENSE4+ | P2_SNS_P | supply side | OK (B3-001) | p.17 |
| 11 | SENSE1+ | A1_SNS_P | supply side | OK | p.17 |
| 12 | SENSE1- | A1_SNS_N | load side | OK | p.17 |
| 13 | SENSE2+ | A2_SNS_P | supply side | OK | p.17 |
| 14 | SENSE2- | A2_SNS_N | load side | OK | p.17 |
| 15 | GPIO/ALERT2 (default GPIO input, open drain) | GND | input by default; open-drain only, cannot drive high | OK (ERC PWR_FLAG warning is cosmetic) | p.17, p.19 |
| 16 | PWRDN (active low) | PI_3V3 | high = run | OK | p.17, p.19 |
| 17 | EP | GND | not connected inside; GND recommended | OK | p.17, p.19 |

Note: every VBUS reading (SENSEn+) equals CHG_BUS, so U502 gives no per-pack voltage (B3-006).

### 2.4 INA237AIDGSR U501 (sheet 15), ina237.pdf Table 5-1 and section 6.1 (p.3), EC section 6.5 (p.5), address Table 7-2 (p.18)

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | A1 | GND | address pin | OK | Table 5-1 |
| 2 | A0 | GND | A1 = A0 = GND: 1000000 (0x40) | OK | Table 7-2 |
| 3 | ALERT (open drain) | NC | may be left floating if unused | OK | Fig. 10-1 note 2 |
| 4 | SDA | I2C_A_SDA | -0.3 to 6 V | OK | 6.1 |
| 5 | SCL | I2C_A_SCL | -0.3 to 6 V | OK | 6.1 |
| 6 | VS | PI_3V3 (C502 0.1 uF) | 2.7 to 5.5 V | OK | Table 5-1 |
| 7 | GND | GND | ground | OK | Table 5-1 |
| 8 | VBUS | BAT_BANK | 0 to 85 V; abs -0.3 to 85 V | OK (pack side of R501, so it reads BAT_BANK, not VBAT_SYS) | 6.1, 6.5 |
| 9 | IN- | HUB_INN (R503 10 ohm from VBAT_SYS) | high side: load side of shunt | OK | Table 5-1 |
| 10 | IN+ | HUB_INP (R502 10 ohm from BAT_BANK) | high side: supply side of shunt | OK; 2 x 10 ohm vs RDIFF 92 k = 0.02 % gain error, IB 2.5 nA max negligible (6.5) | Table 5-1, 6.5 |

### 2.5 ADS1115IDGSR U465 (sheet 15), ads1115.pdf Table 4-1 p.3, abs max 5.1 p.4, unused pins 9.1.4 p.29, address p.20

| pin | datasheet name / function | net | datasheet requires | verdict | citation |
|---|---|---|---|---|---|
| 1 | ADDR | GND | GND = 1001000b (0x48) | OK | p.20 |
| 2 | ALERT/RDY | NC | leave unconnected if unused | OK | p.29 |
| 3 | GND | GND | ground | OK | p.3 |
| 4 | AIN0 | P1_NTC_ADC (R418 150 k / R419 33 k / C409) | GND-0.3 to VDD+0.3 | OK in service (49 to 464 mV, out:L61-67); SUSPECT with Pi off and a lead on pack + (B3-013) | p.4, p.13 eq.3 |
| 5 | AIN1 | P2_NTC_ADC | same | same as AIN0 | p.4 |
| 6 | AIN2 | SL_IMON (B5) | same | UNVERIFIABLE here (B5 owns the IS clamp D1202) | p.4 |
| 7 | AIN3 | PI_3V3 (= VDD) | <= VDD+0.3 | OK (needs FSR >= 4.096 V in firmware) | p.4 |
| 8 | VDD | PI_3V3 (C469 0.1 uF) | 2.0 to 5.5 V, 0.1 uF | OK | p.3, p.4 |
| 9 | SDA | I2C_A_SDA | <= 5.5 V | OK | p.4 |
| 10 | SCL | I2C_A_SCL | <= 5.5 V | OK | p.4 |

## 3. Findings

```
ID: B3-001
Severity: MAJOR
Block / sheet / refs: B3 / sheets 13, 14, 15, 10 / U407, U437, Q405, Q408, Q435, Q438, R423, R453, J401, J431, U502, R429, R430, R459, R460
Fact: P1_CHG_EN (J1001.1, a Pi GPIO) alone drives U407 EN/UVLO through R430; no net links the wing-presence signal (P1_NTC / P1_NTC_ADC) to P1_CHG_ENP (sub-netlist NETS). Same for dock L. The sheet 13 J401 note says: "With P1_CHG_EN high and no wing, J401.2 is live from CHG_BUS: firmware enables a dock only with its wing seen on J402 (no hardware interlock)", and "a swapped harness gates dock 1 on wing 2's NTC (OPEN, RISKS)". The A-side half of the dock is the Maxnetic spring half on A's outer wall (~/dome/dome_cad/v2/state/DECISIONS.md D23), so its pins are exposed whenever a wing is off. U407 VS is on the middle node, so a hard short at the port pulls VS below V(VS_PORF) 1.9 to 2.3 V and both gates fall (lm7480-q1.pdf p.5, p.14-15 enable conditions); VS then recovers from CHG_BUS through Q405's body diode and the device re-enables after TDRV_EN 0.42 to 0.68 ms (out:L166-167). Each re-enable discharges the CHG_BAT polymers C128 / C138 (2 x 39 uF, 30 mohm) into the short: about 210 to 220 A peak, tau about 5 us, with zero inductance (out:L173-174), i.e. about 1.05 to 1.1 V across R423 against the PAC1954's 500 mV differential absolute maximum (pac195x.pdf p.5). A wet (resistive) short that keeps P1_PK above about 2.3 V leaves the path on and the charger delivers its regulated current into it continuously.
Conclusion: The dock's exposed live state is controlled only by firmware. A firmware fault, a swapped NTC harness or a Pi that latches P1_CHG_EN high with the wing removed leaves bare spring pins at 13.5 to 14.6 V in a near-100 % humidity box exterior: a hard short gives a repetitive capacitor-dump hiccup that overstresses U502 and the charge FETs; a wet film gives continuous electrolysis of the dock pins (the - pins are GND) for as long as the charger runs.
Unknown: loop inductance (lowers the peak); whether the PAC1954 survives repeated microsecond over-range; whether the A-side spring pins are recessed or sealed; BQ25756 behaviour during the hiccup (B2).
Evidence: audit/blocks/B3_packs_docks.txt NETS P1_CHG_EN, /13_dock_r/P1_CHG_ENP, /13_dock_r/P1_NTC; schematic.pdf p.13 J401 note; lm7480-q1.pdf p.5 (V(VS_PORF)), p.13 eq.1, p.6 I(CAP); pac195x.pdf p.5; calcs_B3_packs_docks_run2.py out:L166-167, L173-174.
Fix: Add a hardware wing-presence interlock per dock: an NX138BKVL (already on the BOM as Q115) with drain on P1_CHG_ENP, source on GND, gate fed from P1_NTC through a divider sized so that it conducts at P1_NTC >= ~2.2 V (no NTC reads 2.64 V, -20 C reads 1.78 V, 0 C 1.18 V: out:L61-67), with a 1 M gate pull-down. Same on P2 (P2_CHG_ENP / P2_NTC). The interlock is powered by PI_3V3, which is also the enable's source, so it fails safe. Size the divider against the NX138BK VGS(th) range from its datasheet (not checked here).
Bench test that proves the fix: no wing, NTC open, drive P1_CHG_EN high from a 3.3 V supply: TP407 must stay < 0.3 V and TP401 at 0 V. Then plug a 10 k resistor into J402 and repeat: TP407 > 2.5 V, TP401 = CHG_BUS. Separately, with the interlock bypassed, short TP401 to GND through a current probe while charging is enabled and record I(R423) and the hiccup, to size the PAC exposure.
```

```
ID: B3-002
Severity: MAJOR
Block / sheet / refs: B3 / sheets 11 to 14 / U304.9, U324.9, U407.9, U437.9 (OUT), D306, D326, D401, D431, J301, J321, J401, J431, wing Maxnetic carriers
Fact: Each charge controller's OUT pin is on its pack node (PK_A1, PK_A2, P1_PK, P2_PK). On a reversed pack the unidirectional SMDJ16A on that node conducts forward; its maximum forward voltage is 3.5 V at 100 A (smdj_littelfuse.pdf p.1, line 48). LM74800 OUT absolute minimum is -0.3 V while V(A) > 0 and V(A) while V(A) <= 0 (lm7480-q1.pdf p.4). If the path is enabled, Q308 / Q408 conduct and VS and C follow the node: VS min -1 V and C-A min -5 V (p.4) are exceeded as well. The designer accepts the damage (sheet 13 note 7: "PLAN exception 5 ... U407, the charge FETs and U502 may be damaged"; -7.3 V computed). What would prevent the reversal is not on file: "Maxnetic pin number per function NOT ON FILE" (sheet 13 J401 note); ~/dome/dome_cad/v2/pcb_envelope/dock_carrier.json gives only "2+ / 2- / 2 wing NTC"; the two wing bases are mirror-image parts ("Wing base | 2 (L, R mirror)", ~/dome/dome_cad/v2/MANUFACTURING.md line 16); the A packs' 4-circuit housings are hand-crimped on circuits 1 and 3 only (sheet 11 J301 note "HAND-FIT").
Conclusion: A single wiring or carrier-orientation error in any of the four pack harnesses or the two wing carriers drives an LM74800 pin beyond its absolute maximum on every plug-in; with charging enabled (A paths need only REGN and an in-window NTC) it takes out U304 / U407 and possibly Q307 / Q308 and U502. The LM74700s (ANODE to -65 V, p.5) and BAT_BANK are protected; the charge side is not. Nothing in the mechanical records rules out a mirrored wing carrier.
Unknown: the real fault current and forward drop of the SMDJ16A; the OUT pin's internal structure (whether a few volts at limited current survive); the wing carrier's pin order. My analysis of a hot unplug (designer OPEN item) is that the bank holds the node up through the still-on Dd FET until the LM74700 turns it off, and the trapped inductor current then drives the node positive, so an unplug is not expected to go below -0.3 V: not proven.
Evidence: B3_packs_docks.txt U304.9 -> PK_A1, U407.9 -> /13_dock_r/P1_PK, D306.1/D401.1 K on the pack nodes; smdj_littelfuse.pdf p.1 (VF), p.2 line 130; lm7480-q1.pdf p.4; schematic.pdf p.13 notes 7 and J401; dock_carrier.json "pins"; MANUFACTURING.md line 16.
Fix: (1) Make the six-position Maxnetic pin map palindromic, positions 1 to 6 = +, -, NTC, NTC, -, + (or -, +, NTC, NTC, +, -), so a carrier rotated 180 degrees or built as the mirror still mates + to + (an NTC pair swap is harmless, the thermistor is non-polar). Write the map into dock_carrier.json and the wing build guide. (2) Add a polarity continuity check of every pack and wing harness to out/BRINGUP.md before first mating. (3) Keep the TVS on the node side of the fuse (it is), so the fuse clears.
Bench test that proves the fix: with a lab supply limited to 1 A, apply -12 V to J401.2 / P1_PORT with charging disabled and then enabled: record P1_PK and U407.9 with a scope; confirm F401 opens with a real reversed wing harness at the pack-PCM current only after the palindromic map makes the reversal mechanically impossible (mate both wings in both bays and measure TP401 polarity).
```

```
ID: B3-003
Severity: MAJOR
Block / sheet / refs: B3 / sheets 11 to 14 (+ sheet 07 ceiling, B2) / U304, U324, U407, U437, R317, R337, R423, R453
Fact: The LM74800 has no current-limit function: its pins and features are ideal diode (A, C, DGATE), load switch (HGATE, OUT) and OV cut (lm7480-q1.pdf p.1, Table 6-1 p.3). All four charge paths hang on one CHG_BUS, so the charger's single ICHG divides by pack voltage, and the lowest enabled pack takes almost all of it (case 5 above). The hardware ceiling is 2.30 A with no Pi, 7.64 A with a dock line high, 8.44 A worst case (sheet 11 note 6, sheet 13 note 5, TP111 field text). Pack limits on file: LF-H maximum charge 3.45 A (record, no datasheet: state/calcs/mixed_bank.md line 14), wing 6.6 A (batteryspace_266.md). The A paths are switched by the TS window only; the Pi cannot turn them off. Sheet 13 note 5: "HUNG PI with P1_CHG_EN latched high: up to 7.64 A for at most about 5 s (5 s = the Pi hardware watchdog, D-083.2, NOT yet bench-tested ...)". The BQ25756 I2C watchdog (40 s, ARCHITECTURE_V7 line 52) returns ICHG to its pin-set ceiling, which the latched lines hold high.
Conclusion: With one A pack low, the other full or out of its window and a dock line high, the low LF-H pack receives up to 7.64 A, 2.2x its recorded maximum, and nothing in hardware stops it. The only bound is firmware plus a Pi watchdog that has never been shown to fire.
Unknown: the LF-H pack's real charge limit and whether its PCM has a charge over-current trip (no datasheet); the exact ceiling network (B2).
Evidence: lm7480-q1.pdf p.1, p.3; schematic.pdf p.11 notes 4 and 6, p.13 note 5; B3_packs_docks.txt A1_CHG_EN nodes (R168, R169, R177, R185, U104 only, no Pi pin); mixed_bank.md line 14; batteryspace_266.md table.
Fix: Make the hardware ceiling with every enable line latched high <= the smallest maximum charge current of any path that can be on at the same time (3.45 A while an A path can be on), i.e. remove the dock-line contribution to the ICHG pin ceiling (Q115 / Q116 legs, B2) and raise charge current only by I2C register, which the BQ25756 watchdog resets. Failing that, bench-prove the Pi watchdog and document the worst-case duration.
Bench test that proves the fix: two packs (or electronic loads in CV mode) at 10.0 V and 14.0 V on A1 / A2, dock R enabled with no wing, Pi halted mid-session with P1_CHG_EN forced high: measure I(R317) for 120 s; it must stay <= 3.45 A.
```

```
ID: B3-004
Severity: MAJOR
Block / sheet / refs: B3 / sheets 11 to 15 / Dd pairs Q305+Q306, Q325+Q326, Q403+Q404, Q433+Q434 with U302 to U436
Fact: The discharge paths are ideal-diode ORed: each LM74700 regulates V(AK) at 13 to 29 mV and blocks below -11 mV (lm74700-q1.pdf p.6), so the pack with the highest voltage carries the load alone until its own IR drop closes the gap to the next. The designer's sharing calc carries a STALE banner since 2 Dec ("per-pack discharge / charge diodes (V4) change who carries the load ... re-run pending", state/calcs/mixed_bank.md line 3) and even its pre-V4 table showed the LF-H pack over 7 A (lines 121 to 135). With the V4 topology: fuller A pack carries 7.35 to 9.75 A of a 12.6 A load for an OCV gap of 0.3 to 0.5 V, and 7.58 A of an 8.27 A load for a 0.5 V gap with 30 mohm pack IR (out:L140, out:L151-160).
Conclusion: In normal service, e.g. after one A pack charged while the other sat outside its TS window, the fuller LF-H pack runs above its recorded 7 A protection / 7 A polyswitch; if that trips, the load moves to the other packs and can cascade. Not an edge case: ideal-diode ORing guarantees unequal sharing whenever pack voltages differ.
Unknown: LF-H internal resistance, PCM and polyswitch thresholds (no datasheet; the 7 A is a record); real OCV spread in the field.
Evidence: lm74700-q1.pdf p.6; mixed_bank.md lines 3, 14, 121-135; calcs_B3_packs_docks_run2.py CALC 11 (out:L122-161).
Fix: Re-run mixed_bank.py on the V4 netlist (Dd ORing, per-pack charge) and get the LF-H datasheet. If 7 A is a hard limit: bound the bank's worst case when only A packs are present (Starlink duty limit in firmware), or add per-pack current sensing of discharge (see B3-006) so firmware can shed load before a trip.
Bench test that proves the fix: two LF-H packs, one rested at 13.3 V and one freshly charged to 14.2 V, 8.3 A and 12.6 A electronic load on VBAT_SYS for 10 min; log each pack's current with a clamp meter and note any polyswitch / PCM trip.
```

```
ID: B3-005
Severity: MAJOR
Block / sheet / refs: B3 / sheets 13, 14 / J401, J431, F401, F431, Q403, Q404, Q433, Q434
Fact: Sheet 13 note 7: "One dock feeding every load at its limiter = 12.59 A = 101 % of J401's 12.5 A: ACCEPTED by the owner (D-083.1)"; "F401 holds 10.29 to 10.70 A indefinitely and is sure to open only above 12.6 to 13.1 A"; "Dd FET at 13.13 A = 109 % of 12 A: OPEN". 12.5 A is the 2-circuit 16 AWG HCS rating (molex_ps-45750 p.9 line 391); 12 A is the NTMFS ID at TA = 100 C on 650 mm2 2 oz (ntmfs5c670nl.pdf p.1). My calc: with one Dd gate drive lost, one FET at 13.13 A dissipates 1.79 W (+73 K), at the wing PCM's 16 A continuous 2.65 W (+109 K, i.e. about 179 C in 70 C air, over the 175 C maximum) (out:L48-49). By B3-004, "one dock carries every load" is the normal state whenever that wing is the fullest pack.
Conclusion: At the worst-case load the dock path runs at the header's limit and inside the band where F401 may or may not open; a nuisance opening removes the fullest pack and needs a technician. A single lost gate drive (one LM74700 or its EN resistor) makes the surviving FET exceed Tj max at the wing's rated current.
Unknown: real copper area and RthJA under Q403 / Q404 (layout); the duration of 12.6 A loads.
Evidence: schematic.pdf p.13 notes 5, 7; molex_ps-45750 p.9; ntmfs5c670nl.pdf p.1; out:L47-49.
Fix: Use two circuits per pole for the dock header (4-circuit Mini-Fit Jr, the 39-30-1040 already used for J301, 2+ / 2-, 16 AWG HCS): 11.5 A per circuit for a 4-circuit dual row at 16 AWG (molex_ps-45750-001-001 p.9), so 12.59 A splits to about 6.3 A per contact (55 %); give each Dd FET a measured copper pad of at least the 650 mm2 2 oz of the rating. Keep F401 at 10 A only if the firmware caps one-dock operation below 10.3 A.
Bench test that proves the fix: one wing only, 12.6 A load for 1 h at 45 C ambient, thermocouples on J401 and Q403 / Q404; repeat with U406 EN clipped to GND (one drive lost) and stop if Q403 case exceeds 125 C.
```

```
ID: B3-006
Severity: MAJOR
Block / sheet / refs: B3 / sheets 11 to 15 / U502, U501, U465, F301, F321, F401, F431, all Dd pairs
Fact: U502's four SENSEn+ pins, which are also its VBUS inputs (pac195x.pdf p.18, section 3.1), all sit on CHG_BUS (NT301 / NT321 / NT401 / NT431), so all four VBUS readings equal CHG_BUS. U501 VBUS is BAT_BANK. No ADC input sees PK_A1, PK_A2, P1_PK or P2_PK (U465: AIN0 / AIN1 NTCs, AIN2 SL_IMON, AIN3 PI_3V3). Discharge current is measured only in total (R501). While a pack is being charged its node sits at CHG_BUS level, above the bank, so its Dd pair also conducts: the "charge current" U502 reads is pack current plus the load share it feeds.
Conclusion: The Pi cannot see (a) a blown pack fuse or an open pack PCM (with charging enabled, the path then feeds the loads through the Dd pair and U502 shows a "charge" that never tapers), (b) a shorted Dd FET, the commonest MOSFET failure, which ties that pack to the bank so other packs charge it with no limit and D-026 is silently lost (designer: RISKS sheet 12 r2 item 1), (c) a lost Dd gate drive (load on body diodes, 0.8 to 1.2 V x I of heat), (d) which pack is actually supplying the load. In an unattended station these faults accumulate unseen; (d) also blocks the firmware mitigation of B3-004.
Unknown: whether firmware can infer some of these from CHG_BUS vs BAT_BANK patterns (not specified in ARCHITECTURE_V7).
Evidence: B3_packs_docks.txt U502.8/10/11/13 nets, NT301.1/NT321.1/NT401.1/NT431.1 -> CHG_BUS, U501.8 -> BAT_BANK, U465.4-7 nets; pac195x.pdf p.18.
Fix: Add pack-node voltage sensing: a second ADS1115 at 0x49 (ADDR to VDD, ads1115.pdf p.20) on I2C bus A with four dividers 100 k / 15 k 0.1 % from PK_A1, PK_A2, P1_PK, P2_PK (26 V clamp -> 3.39 V, under VDD + 0.3 V; 14.6 V -> 1.90 V), 100 nF at each input. Divider drain 14.6 V / 115 k = 127 uA per pack, continuous (about 2 % of an LF-H pack per month); with the Pi off each input sits above VDD + 0.3 V at about 15 uA through 100 k, the same class as B3-013. Firmware then compares each node with BAT_BANK and CHG_BUS to flag a blown fuse (node at 0 V with charge off), a shorted Dd (node = BAT_BANK while lower OCV) and the supplying pack.
Bench test that proves the fix: pull F301 with the bank live and charge off: the new channel must read < 0.5 V; short Q305 D-S with a link and float A1 0.3 V below the bank: the channel must equal BAT_BANK within 20 mV.
```

```
ID: B3-007
Severity: MINOR
Block / sheet / refs: B3 / sheets 10 to 14 / C147, C148, C149, C153, C308, C310, C311, C312 and twins C328/C330/C331/C332, C412/C414/C415/C416, C442/C444/C445/C446
Fact: LM74800 recommended minimum 0.1 uF for CAP to A, VS to GND and A to GND (lm7480-q1.pdf p.4) and 100 nF CAP to VS and VS to GND (p.3); LM74700 0.1 uF minimum for CATHODE and VCAP to ANODE (lm74700-q1.pdf p.5). These positions use 0.1 uF +/-10 % X7R 0603 (GCJ188R71H104KA12D 50 V; GCJ188R72A104KA01D 100 V for C148/C149) biased at up to 14.6 V (17 V for U105). The designer marks this OPEN (sheet 11 note 3: "a 0.1 uF +/-10 % part can be 0.09 uF before temperature and DC bias").
Conclusion: The datasheet minimum is met only at nominal; with tolerance and DC bias the delivered capacitance is below 0.1 uF.
Unknown: DC-bias derating of the GCJ parts (not on file).
Evidence: lm7480-q1.pdf p.3, p.4; lm74700-q1.pdf p.5; sub-netlist PARTS.
Fix: Replace the 50 V positions with 0.22 uF 50 V X7R 0603 GCJ188R71H224KA01D (C354388, already on the BOM as C309). Larger CAP slows turn-on only to 0.71 to 1.29 ms by lm7480 p.13 eq.1. For C148 / C149 choose a 0.22 uF 100 V 0603 and verify its MPN.
Bench test that proves the fix: LCR meter at 14.6 V bias, 70 C, on a sample of the fitted part: >= 0.1 uF.
```

```
ID: B3-008
Severity: MINOR
Block / sheet / refs: B3 / sheets 11, 12 (with B2 sheets 08, 09) / U304.6, U324.6, A1_CHG_EN, A2_CHG_EN
Fact: Sheet 11 note 4 (OPEN): "A1_CHG_EN is released for 5 to 17 ms at each REGN start before U104 pulls it low; the LM74800 EN-to-gate time is not on file". It is on file: tEN(dly)_DGATE 98 / 175 / 270 us (lm7480-q1.pdf p.6) and TDRV_EN = 175 us + C(CAP) x 6.6 V / I(CAP) = 0.42 to 0.68 ms with 0.1 uF and I(CAP) 2.7 / 1.3 mA (p.13 eq.1, p.6; out:L166-167).
Conclusion: U304 / U324 DO switch on inside the release window, so a pack outside its temperature window can be charged for up to about 17 ms at each REGN start, if CHG_BUS already exceeds the pack node then.
Unknown: whether the charger is already switching within 17 ms of REGN (B2).
Evidence: lm7480-q1.pdf p.6, p.13; out:L166-167; schematic.pdf p.11 note 4.
Fix: Add 1 uF 16 V X7R 0603 from A1_CHG_EN and from A2_CHG_EN to GND: with R177 / R178 100 k the line needs about 0.27 x 100 ms = 27 ms to reach 1.267 V from a 5 V REGN (REGN value ASSUMED, B2); the open-drain comparator still pulls it low at once.
Bench test that proves the fix: A1 NTC replaced by a resistor that reads 50 C, scope A1_CHG_EN, A1_DC_HG and I(R317) through 20 PV connect / disconnect cycles: HGATE must not rise.
```

```
ID: B3-010
Severity: MINOR
Block / sheet / refs: B3 / B4 cross-block / R501, VBAT_SYS, C1007, C1008, C1009, C1015, C1016, F301, F321, F401, F431
Fact: Nothing limits current between BAT_BANK and VBAT_SYS (R501 1 mohm only). VBAT_SYS carries five 10 uF 50 V X7R 1206 standard-termination MLCCs CL31B106KBHNNNE (ALL.txt), while 0603 positions on the same rail use soft-termination GCJ parts (C1010 "soft-term"). A VBAT_SYS short is fed by all four packs at once and is cleared only by their PCMs (wing 90 to 110 A trip, batteryspace_266.md; LF-H NOT ON FILE) or their 10 A fuses. R501's ms pulse rating is a graph whose text did not extract (css2h-2512.pdf p.4).
Conclusion: One flex-cracked 1206 capacitor on VBAT_SYS disconnects every pack and darkens the station until a visit.
Unknown: crack failure probability on this board (board_flex calcs not reviewed here); R501's survival.
Evidence: B3_packs_docks.txt NETS VBAT_SYS; ALL.txt C1007-C1016; css2h-2512.pdf p.1, p.4.
Fix: Use soft-termination 10 uF 50 V 1206 parts on VBAT_SYS (select and verify an MPN; B4 owns the parts).
Bench test that proves the fix: not a bench item; board-flex test per B4.
```

```
ID: B3-011
Severity: MINOR
Block / sheet / refs: B3 / sheets 13, 14 / R429, R459
Fact: Sheet 13 note 4: "SINGLE FAULT: R429 open lets that pull-up lift EN over V(UVLOR) while the Pi boots: the dock charges (up to 7.64 A) with no firmware and no NTC check". With the designer's 37 k / 3.465 V pad pull-up bound the line rises to 3.465 V with R429 open (out:L183).
Conclusion: One open 0603 resistor turns a dock on during every Pi boot with no temperature check.
Unknown: the RP1 pad's real default pull (ASSUMED bound).
Evidence: out:L180-184; lm7480-q1.pdf p.5 V(UVLOR).
Fix: Replace R429 (and R459) by two 5.6 k 0603 in parallel: 0.244 V with both, 0.455 V with one open, both under V(UVLOR) 1.195 V min (out:L181-182); Pi load 1.18 mA. B3-001's interlock also covers this fault.
Bench test that proves the fix: lift one 5.6 k, power-cycle the Pi 10 times, scope TP407: < 0.6 V throughout.
```

```
ID: B3-012
Severity: NIT
Block / sheet / refs: B3 / sheet 11 vs 12, 13, 14 / TP308, TP309
Fact: Field text of TP308 "U302 EN: to GND = Q305 gate off" and TP309 "U303 EN: to GND = Q306 gate off" (sub-netlist PARTS), while the twins TP328 / TP329 / TP405 / TP406 / TP435 / TP436 read "gate drive off ONLY", with "body diode still conducts: NOT a shutoff" on sheets 12 to 14. This is the only twin difference found (netlist twins are identical, out:L8, L13).
Conclusion: The A1 wording lets a field technician believe that clipping TP308 + TP309 isolates pack A1; it does not (body diodes, sheet 11 note 9 itself warns never to clip both above 2 A).
Evidence: B3_packs_docks.txt PARTS TP308/TP309 vs TP328/TP329; schematic.pdf p.11 vs p.12.
Fix: Copy the A2 field text and caption to TP308 / TP309.
Bench test that proves the fix: none (documentation).
```

```
ID: B3-013
Severity: MINOR
Block / sheet / refs: B3 / sheets 13, 14, 15 / R416, R446, U465.4, U465.5, PI_3V3
Fact: A wing NTC lead touching pack + (14.6 V) feeds 240 uA (Pi on) to 311 uA (Pi off) into PI_3V3 through R416 (out:L71-72) and, with the Pi off, drives AIN0 to about 2.57 V (designer, sheet 13 note 9) against ADS1115's VDD + 0.3 V absolute maximum (ads1115.pdf p.4); the current is limited by R418 150 k, under the 10 mA input-current maximum (p.4). TI asks for Schottky clamps where overdrive is possible (p.13).
Conclusion: A single wing-harness fault back-powers the Pi's 3.3 V rail and the three monitors with the Pi off; voltage abs max on AIN0 / AIN1 is exceeded at a few uA.
Unknown: what a partly powered monitor set does to I2C bus A at Pi boot.
Evidence: out:L71-72; ads1115.pdf p.4, p.13.
Fix: Accept and document (low priority). If fixed: feed R416 / R446 from PI_3V3 through a series Schottky (anode on PI_3V3) so the rail cannot be back-fed, and re-run the NTC divider calc with the diode drop (firmware can use AIN3 for the reference); this needs a datasheet check of the chosen diode.
Bench test that proves the fix: Pi off, 14.6 V on J402.1 through 1 k: measure PI_3V3 and AIN0.
```

(B3-009 is not used: merged into B3-006 (d).)

## 4. Coverage

| Error class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | All 16 ICs pin by pin against the datasheet pin tables (section 2); twins compared by script. |
| Wrong footprint / package | PARTIAL | U502 4MX 3x3 EP 1.1 checked; LM74800 RTN pad floating; J301 / J401 peg-to-row offsets consistent. Column order of the LCSC J301 footprint vs the Molex 5569-04A2 drawing not checked (a mirror would land the pack on the NC circuits 2 / 4: dead, not reversed). NTMFS / WSON land patterns not measured. |
| Voltage domain mismatch | COVERED | Monitors on PI_3V3, inputs tolerate VDD = 0 (PAC p.5, INA 6.1); dock EN from 3.3 V GPIO vs LM74800 thresholds (out:L75-80). |
| Absolute-max violation | COVERED | B3-001 (PAC differential), B3-002 (LM74800 OUT / VS / C), B3-013 (ADS AIN). |
| Missing pull-up / pull-down | COVERED | Dd EN 10 k to anode, dock EN 2.7 k, A EN 100 k to REGN (B2), PAC PWRDN, address pins. B3-011. |
| Wrong power-up default | COVERED | Case 8; B3-008. |
| Sequencing | PARTIAL | REGN-start window (B3-008); charger start-up order is B2. |
| Back-powering | COVERED | Dd one-way (D-026 holds without FET shorts); charge paths back-to-back; NTC back-feed B3-013. |
| Current / thermal overload | PARTIAL | Element table and calcs; copper area and RthJA from layout not measured (BLIND part). B3-004, B3-005. |
| Missing protection | COVERED | B3-001, B3-002, B3-003, B3-010. |
| Power budget overrun | PARTIAL | Bank worst case taken from ARCHITECTURE_V7 (12.6 A), not re-derived (B4/B5). |
| I2C address collision | COVERED | 0x10 / 0x40 / 0x48 on bus A (i2c_map.csv). |
| Connector mirror | PARTIAL | Board headers consistent; the Maxnetic wing carriers' pin order is NOT ON FILE (B3-002). |
| Mechanical mismatch | BLIND | Header heights, fuse holder access, dock carrier fit not in this block's files. |
| Missing test access | COVERED | TP on every pack node, port, EN, CHG_BUS, BAT_BANK, VBAT_SYS; no TP on middle nodes or gates (designer notes it). |

## 5. Bench tests for the BLIND / PARTIAL items

1. J301 / J321 column order: with no pack, put an ohmmeter between J301 pin 3 (by the Molex housing number on the mating 5557 receptacle) and F301 clip: < 0.1 ohm; pin 1 to GND < 0.1 ohm.
2. Dd thermal: 7 A (A) and 12.6 A (dock) through each Dd pair for 30 min at 45 C ambient, thermocouple on each FET tab; repeat with one EN clipped.
3. Maxnetic orientation: mate each wing in each bay and read TP401 / TP431 polarity with a 1 A-limited supply in place of the pack before any real pack is fitted.
4. Sequencing at REGN start: B3-008 test.
5. Hot-plug: scope P1_PK and P1_DC_MID while mating and unmating a charged wing under a 10 A load, 20 times each: confirm P1_PK stays above -0.3 V and below 26 V.
