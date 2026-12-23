# B3 packs and docks, run 1 (harsh audit, 18 Dec 2026)

Reviewer: independent block reviewer, no access to other review reports or `state/CRITIC/`. `state/RISKS.md` was read only after the findings below were flagged, to quote the designer's stated reason.

## 1. Scope and what was checked

Sheets 11_pack_a1, 12_pack_a2, 13_dock_r, 14_dock_l, 15_bank_monitor and the CHG_BUS distribution on 10_charge_ovp. Source of truth: `audit/blocks/B3_packs_docks.txt` (kicad-cli 10.0.7 netlist, 168 parts, 104 nets), `audit/raw/bom.csv`, `audit/raw/i2c_map.csv`, `audit/raw/erc.json` / `drc.json`. Layout facts come from a read-only text parse of `kicad/dome-a-core/dome-a-core.kicad_pcb` (pad and segment coordinates; no KiCad tool run).

All arithmetic is in `audit/tools/calcs_B3_packs_docks_run1.py`; output lines are cited as `[Cn]`. Datasheets were read from `refs/datasheets/` (PDF pages, or `txt/` line numbers with the PDF page).

What was checked:
- Pin by pin, all 15 ICs named in the brief, plus U105 (CHG_BUS source on sheet 10).
- Reverse polarity on every pack and dock port: fuse, crowbar TVS, Dd pairs (LM74700 + NTMFS5C670NL), Dc charge pairs (LM74800 + 2 x NTMFS5C670NL), and what each pin sees.
- Fuses F301 / F321 / F401 / F431 (Littelfuse 0891010.NXS in Keystone 3557-2): rating, temperature rerating, time-current, I2t, breaking capacity, holder compatibility, connector and wire ratings (`out/HARNESS.md`).
- Hot plug of a full wing on a dead bank and on a live bank (R-L-C with body-diode model).
- Pack-to-pack backfeed in every state; load sharing between diode-ORed packs.
- Charge-path EN defaults (Pi off, booting, halted) and the A-path hardware enables.
- R501 / U501 (INA237) and U502 (PAC1954): pins, supply, address, common mode with supply off, Kelvin routing in the layout.
- U465 (ADS1115) inputs with the supply off.
- SMDJ16A TVS standoff and clamp against every part on BAT_BANK / VBAT_SYS.

## 2. Pin tables

Notation: "req" = what the datasheet requires. Verdicts OK / WRONG / SUSPECT / UNVERIFIABLE.

### 2.1 LM74700-Q1 (DBV, SOT-23-6): U302, U303 (A1), U322, U323 (A2), U405, U406 (dock R), U435, U436 (dock L)
Datasheet: `refs/datasheets/lm74700-q1.pdf` p.3 Table 5-1 (txt 167-177), abs max p.5 (txt 240-250), rec op p.5 (txt 272-287). Footprint `Package_TO_SOT_SMD:SOT-23-6` matches the DBV pin order 1-2-3 / 4-5-6 (p.3 Figure 5-1).

| Pin | DS name / function | Net (U302 / U303 / U322 / U323 / U405 / U406 / U435 / U436) | Req | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | VCAP, charge-pump cap | A1_DDA_VCAP / A1_DDB_VCAP / A2_DDA_VCAP / A2_DDB_VCAP / P1_DDA_VCAP / P1_DDB_VCAP / P2_DDA_VCAP / P2_DDB_VCAP; each 0.47 uF 50 V to its own PK node (C306, C307, C326, C327, C410, C411, C440, C441) | cap VCAP to ANODE >= 0.1 uF; VCAP-ANODE <= 15 V | OK | p.3; p.5 txt 248, 283 |
| 2 | GND | GND | ground | OK | p.3 |
| 3 | EN | xx_DDA/DDB_EN, 10 k (R314, R315, R334, R335, R421, R422, R451, R452) to own PK node; TP to GND | "Can be connected to ANODE for always ON"; EN -0.3..65 V (ANODE > 0), V(ANODE)..65+V(ANODE) (ANODE <= 0) | OK (always on; no off control by design) | p.3; p.5 txt 244-245 |
| 4 | CATHODE, to FET drain | BAT_BANK (all eight) | drain of the external FET; CATHODE-ANODE -5..75 V | OK: Q305/306/325/326/403/404/433/434 pin 5 (D) = BAT_BANK | p.3; p.5 txt 250 |
| 5 | GATE | A1_DDA_G (Q305.4) / A1_DDB_G (Q306.4) / A2_DDA_G (Q325.4) / A2_DDB_G (Q326.4) / P1_DDA_G (Q403.4) / P1_DDB_G (Q404.4) / P2_DDA_G (Q433.4) / P2_DDB_G (Q434.4) | FET gate; GATE-ANODE <= 15 V; FET VGS >= 15 V (NTMFS +/-20 V) | OK | p.3; p.5 txt 246, 285; ntmfs p.1 |
| 6 | ANODE, input power, FET source | PK_A1 / PK_A1 / PK_A2 / PK_A2 / P1_PK / P1_PK / P2_PK / P2_PK (= FET S pins 1-3) | -65..65 V | OK, including the reversed-pack case (-2 to -3.5 V, [C4]) | p.5 txt 243 |

### 2.2 LM74800-Q1 (DRR, WSON-12 + pad): U304 (A1), U324 (A2), U407 (dock R), U437 (dock L)
Datasheet `refs/datasheets/lm7480-q1.pdf` p.3 Table 6-1 (txt 175-205), abs max p.4 (txt 227-252), EC p.5-6.

| Pin | DS name / function | U304 | U324 | U407 | U437 | Req | Verdict | Citation |
|---|---|---|---|---|---|---|---|---|
| 1 | DGATE, ideal-diode FET gate | A1_DC_G (Q307.4) | A2_DC_G (Q327.4) | P1_DC_G (Q405.4) | P2_DC_G (Q435.4) | gate of the FET whose source is A | OK (Q307/327/405/435 S = A net) | p.3 |
| 2 | A, anode, FET source | A1_CHG_IN | A2_CHG_IN | P1_CHG_IN | P2_CHG_IN | >= 0.1 uF A to GND (C311 / C331 / C415 / C445 0.1 uF) | OK | p.3; p.4 rec op |
| 3 | VSNS | A1_DC_MID | A2_DC_MID | P1_DC_MID | P2_DC_MID | if switch unused short VSNS + SW to VS | OK | p.3 SW row |
| 4 | SW | DC_MID | DC_MID | DC_MID | DC_MID | as above | OK | p.3 |
| 5 | OV | GND | GND | GND | GND | ladder SW-OV; tied low = OV never trips (no requirement against it on p.3) | OK (OVP disabled by design; reviewer reading) | p.3 |
| 6 | EN/UVLO | A1_CHG_EN (R177 100 k to CHG_REGN, U104 open-drain outputs to GND) | A2_CHG_EN (R178, U102) | P1_CHG_ENP: R430 33.2 k from P1_CHG_EN (Pi GPIO17), R429 2.7 k to GND | P2_CHG_ENP: R460 / R459 | V(ENF) 0.3 min, V(UVLOR) 1.267 V max | OK (defaults in F-B3-011, [C12]) | p.5 |
| 7 | GND | GND | GND | GND | GND | | OK | p.3 |
| 8 | HGATE | A1_DC_HG (Q308.4) | A2_DC_HG (Q328.4) | P1_DC_HG (Q408.4) | P2_DC_HG (Q438.4) | gate of FET whose source is OUT | OK | p.3 |
| 9 | OUT, FET source / output rail | PK_A1 | PK_A2 | P1_PK | P2_PK | OUT to GND -0.3 V min (V(A) > 0) or >= V(A) (V(A) <= 0) | **WRONG under a reversed pack** (pin is wired straight to the crowbarred port node, -2 to -3.5 V): F-B3-001 | p.4 txt 232-233 |
| 10 | VS, supply, mid of back-to-back pair | DC_MID | DC_MID | DC_MID | DC_MID | 100 nF VS-GND (C312 / C332 / C416 / C446) | OK | p.3 |
| 11 | CAP | A1_DC_CAP | A2_DC_CAP | P1_DC_CAP | P2_DC_CAP | 100 nF CAP-VS (C308 / C328 / C412 / C442) | OK | p.3 |
| 12 | C, cathode, FET drain | DC_MID | DC_MID | DC_MID | DC_MID | drain of DGATE FET | OK (Q307/308 D = DC_MID) | p.3 |
| 13 | RTN, exposed pad | NC | NC | NC | NC | "Leave exposed pad floating. Do Not connect to GND plane" | OK: layout parse shows pad 13 has no net, no via or F.Cu track on it (nearest GND via 1.04 mm from centre, outside the 0.65 mm half-width) | p.3 |

Same table holds for U105 (sheet 10, CHG_BUS source): 1 CHG_OVP_DG (Q108), 2 CHG_LINK, 3 MID, 4 CHG_OVP_SW (R164 top), 5 CHG_OVP_OV (124 k / 10 k), 6 R173 100 k from MID, 7 GND, 8 CHG_OVP_HG (Q109), 9 CHG_BUS, 10 MID (C148), 11 C147 to MID, 12 MID, 13 NC. OK except pin 9 under the reversed-pack event (designer's own RISKS line 342, H1).

### 2.3 ADS1115 U465 (DGS VSSOP-10 on `TSSOP-10_3x3mm_P0.5mm`)
Datasheet `refs/datasheets/ads1115.pdf` p.3 Table 4-1 (txt 152-168), abs max p.4 (txt 182-188), address Table 7-2 (txt 1286-1294), unused pins 9.1.4 (txt 1909-1913).

| Pin | Name | Net | Req | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | ADDR | GND | GND -> 1001000b = 0x48 | OK, no collision on bus A (0x10, 0x40, 0x48; 0x6B is behind U106) | Table 7-2; i2c_map.csv |
| 2 | ALERT/RDY | NC | unused: leave unconnected or weak pull-up | OK | txt 1913 |
| 3 | GND | GND | | OK | |
| 4 | AIN0 | P1_NTC_ADC (R418 150 k / R419 33 k divider, C409 100 nF) | GND-0.3..VDD+0.3; or current-limit to 10 mA | OK; supply-off overdrive 83 uA [C10] | p.4 txt 186-188, txt 914-917 |
| 5 | AIN1 | P2_NTC_ADC | same | OK | same |
| 6 | AIN2 | SL_IMON (R1208 4.7 k from BTG IS, R1212 1.30 k, D1202 BAT54 to PI_3V3) | same | SUSPECT only with JP1001 fitted and the Pi off (D1202 then feeds PI_3V3); not B3's part, flagged to B5 | p.4 |
| 7 | AIN3 | PI_3V3 (= VDD) | <= VDD + 0.3 | OK | p.4 |
| 8 | VDD | PI_3V3, C469 0.1 uF | 0.1 uF decoupling | OK | Table 4-1 |
| 9 | SDA | I2C_A_SDA | pull-up (Pi 1.8 k) | OK | |
| 10 | SCL | I2C_A_SCL | pull-up | OK | |

### 2.4 INA237 U501 (DGS VSSOP-10)
Datasheet `refs/datasheets/ina237.pdf` p.3 Table 5-1 (txt 136-152), abs max p.3 (txt 158-170), address Table 7-2 (txt 980-990).

| Pin | Name | Net | Req | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | A1 | GND | address pin | OK | txt 140 |
| 2 | A0 | GND | A1 = A0 = GND -> 1000000b = 0x40 | OK | txt 982 |
| 3 | ALERT | NC | open-drain output | OK (unused) | txt 142 |
| 4 | SDA | I2C_A_SDA | | OK | |
| 5 | SCL | I2C_A_SCL | | OK | |
| 6 | VS | PI_3V3 (C502 / C507 on the net) | 2.7..5.5 V | OK | txt 145 |
| 7 | GND | GND | | OK | |
| 8 | VBUS | BAT_BANK | -0.3..85 V, independent of VS | OK (clamp 26 V) | txt 165 |
| 9 | IN- | HUB_INN = R503 10 ohm from VBAT_SYS (load side of R501) | load side of the shunt | OK electrically; R503 trace lands on R501's Kelvin pad 2 (layout parse) | txt 149 |
| 10 | IN+ | HUB_INP = R502 10 ohm from BAT_BANK | supply side of the shunt; common mode -0.3..85 V with VS off | OK electrically; **SUSPECT Kelvin**: R502 lands on the BAT_BANK pour 7.2 mm from R501's sense pad, F-B3-006 | txt 152, 164 |
C501 0.1 uF across HUB_INP / HUB_INN (differential filter, 10 ohm + 0.1 uF; IB 2.5 nA max, txt 250: error negligible). OK.

### 2.5 PAC1954 U502 (PAC1954T-E/4MX, 3 x 3 VQFN-16, `VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm`)
Datasheet `refs/datasheets/pac195x.pdf` DS20006539D p.17 Table 3-1 (txt 1077-1112), abs max p.5 (txt 237-279), address Table 6-1 p.33-34 (txt 2111-2140), package p. (txt 4631-4821: 3.00 BSC, EP 1.10 nom, pitch 0.50). PAC1954T-E/4MX is the -1 variant (txt 4642).

| Pin | Name | Net | Req | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | SLOW/ALERT1 | GND | default SLOW input; low = normal rate | OK | txt 1080 |
| 2 | VDD | PI_3V3 | 2.7..5.5 V | OK | txt 1083 |
| 3 | GND | GND | | OK | |
| 4 | SCL | I2C_A_SCL | | OK | |
| 5 | SDA | I2C_A_SDA | pull-up to host VDD | OK (Pi 1.8 k) | txt 1087 |
| 6 | ADDRSEL | GND | 0 ohm to GND -> 0010000b = 0x10 | OK | Table 6-1 |
| 7 | SENSE3- | P1_SNS_N (NT402 from P1_CHG_IN, R423 load side) | load side | OK | txt 1089 |
| 8 | SENSE3+ | P1_SNS_P (NT401 from CHG_BUS) | supply side | OK | |
| 9 | SENSE4- | P2_SNS_N (NT432, R453 load side) | | OK | |
| 10 | SENSE4+ | P2_SNS_P (NT431, CHG_BUS) | | OK | |
| 11 | SENSE1+ | A1_SNS_P (NT301, CHG_BUS) | | OK | |
| 12 | SENSE1- | A1_SNS_N (NT302, A1_CHG_IN) | | OK | |
| 13 | SENSE2+ | A2_SNS_P (NT321) | | OK | |
| 14 | SENSE2- | A2_SNS_N (NT322) | | OK | |
| 15 | GPIO/ALERT2 | GND | default GPIO input; any output mode is open-drain, so a GND tie cannot fight it | OK (ERC warning pin_to_pin with #FLG1101 is a flag artefact) | txt 1101-1103 |
| 16 | PWRDN | PI_3V3 | active low | OK | txt 1104 |
| 17 | EP | GND | "not electrically connected" | OK | txt 1106 |
SENSE pins: 0..32 V operating, 40 V abs max "when VDD is at zero" (txt 279): OK with the Pi off. Differential 500 mV abs max and -0.3 V minimum: F-B3-001 and F-B3-007. Net-tie Kelvin taps: NT301 / NT302 sit at the inner edges of R317 pads 1 / 2 (layout: pad 1 spans y 56.34-58.45, NT301 at y 56.09; pad 2 spans 51.05-53.16, NT302 at 53.41); same pattern on R337 / R423 / R453. OK.

## 3. Findings

```
ID: B3-001
Severity: BLOCKER
Block / sheet / refs: sheets 11, 12, 13, 14 (and 10, 15): U304.9, U324.9, U407.9, U437.9 (LM74800 OUT); D306, D326, D401, D431 (SMDJ16A crowbar); also U105.9 and U502 SENSE pins when that port's charge path is on
Fact: Each port node (PK_A1, PK_A2, P1_PK, P2_PK) carries a unidirectional SMDJ16A, K to the node, A to GND, as a reverse-polarity crowbar behind the 10 A fuse. The LM74800 OUT pin 9 of the port's charge pair is wired directly to the same node (netlist: U304.9 -> PK_A1, U407.9 -> P1_PK, no series part). A reversed pack (A pack on a mis-crimped plug: the packs arrive with bare leads and a shop fits the plug, HARNESS.md line 11; or a mis-wired wing lead / dock pod) pulls the node to -VF of the TVS while it crowbars: VF is 3.5 V max at 100 A (single die), smdj_littelfuse.txt line 48 p.1. The crowbar current is 49 to 188 A [C4]. LM74800 abs max OUT to GND is -0.3 V while V(A) > 0 and >= V(A) when V(A) <= 0 (lm7480-q1.pdf p.4, txt 232-233); at night CHG_BUS is bled to 0 V by R143, so the floor is 0 V; in daylight it is -0.3 V.
Conclusion: Every reversed pack, in every state (Pi on or off, charger on or off, EN high or low), drives OUT 1.7 to 3.2 V beyond its absolute minimum [C4] for as long as the crowbar lasts (until the pack PCM trips or the fuse opens: ms to 0.1 s), with nothing limiting the pin current. Expected result: the port's LM74800 is damaged and that pack or dock never charges again (no field repair: WSON-12). With the A-path enabled in daylight (A1_CHG_EN is hardware, not Pi-gated) the same event also takes CHG_BUS negative, putting U105.9 and all eight U502 SENSE pins below -0.3 V and up to 1.26 V across a SENSE pair (designer's own numbers, see quote), i.e. the whole charge-sense block and the OVP controller. The owner states a pack WILL be plugged wrong; the TVS-plus-fuse scheme protects the copper but not the controller on the same node.
Unknown: The current the LM74800 OUT ESD structure takes at -3.5 V and whether it survives (not in the datasheet). The actual pack-loop resistance (pack IR not on file).
Evidence: audit/blocks/B3_packs_docks.txt U304.9 / U324.9 / U407.9 / U437.9 nets; lm7480-q1.pdf p.4 Abs Max; smdj_littelfuse.pdf p.1 VF row; calcs_B3_packs_docks_run1.py [C4] lines "Port node ... -2.0 .. -3.5 V" and "Excess over abs min: 1.7 .. 3.2 V". Designer's stated position (RISKS.md line 342, H1, U105 only): "U105 OUT (pin 9, CHG_BUS) below its absolute minimum ... The fix below is proposed, NOT applied"; R-015 item 3: "U502 sees 1.26 V differential and a negative common mode, both over its absolute maximum ... Inside PLAN exception 5"; line 399 (U407, hot unplug only): "Not analysed ... OPEN". None of these covers the direct reversed-pack case on U304/U324/U407/U437 pin 9.
Fix: Stop the port node going negative instead of crowbarring it. Preferred: a low-side reverse-polarity N-FET in each port's return (J301.1, J321.1, J401.1, J431.1 to GND): NTMFS5C670NLT1G (already on the BOM), drain to the connector minus pin, source to GND, gate from the port's + pin through 10 k with a 12 V zener (BZT52C12, already in state/datasheets) gate-source and 1 M gate-source. A reversed pack then sees an OFF FET; no crowbar, no fuse loss, no negative node. Keep D306/D326/D401/D431 for ESD/overvoltage. Fallback if no layout room: 1 k 0603 in series into each LM74800 OUT pin plus a BAT54HT1G (A = GND, K = pin 9), as the designer proposed for U105, with TI's written OK on a resistor in OUT (it carries HGATE discharge); and 10 ohm + anti-parallel BAT54 pairs on the U502 SENSE pairs.
Bench test that proves the fix: Lab supply set to 13.3 V / 120 A-capable (or a real pack through a 10 A fuse), connected reversed to J401 for 50 ms with the charge path enabled and with it disabled; scope U407.9, P1_PK and CHG_BUS (differential probes, 1 us/div and 10 ms/div). Pass: no pin below -0.3 V, U407 still enables and charges at 3 A afterwards, F401 intact (with the FET fix).
```

```
ID: B3-002
Severity: MAJOR
Block / sheet / refs: sheets 11 to 14 Dd pairs (Q305/306, Q325/326, Q403/404, Q433/434 with U302..U436); F301, F321, F401, F431; J301, J321, J401, J431; Maxnetic dock pins
Fact: The four packs join BAT_BANK only through ideal diodes (LM74700 regulate 20 mV forward, block at -11 mV, lm74700-q1.pdf p.6 V(AK REG), V(AK REV)). Nothing limits or measures discharge current per pack (U502 reads the charge shunts only; INA237 reads the bank total). With ideal-diode ORing the highest-voltage pack carries the load until its IR drop equals the voltage difference. Loads on file: 8.27 A continuous with the dish (mixed_bank.md 1.1) and 12.6 A design worst case (ARCHITECTURE_V7, FACTS F9). LF-H protection 7 A (two_pack_a.md line 13, no datasheet). Fuse 0891010: 9.71 A at 45 C after rerating, 7.77 A under the 80 % rule [C1] (lpmini p.1 table, p.2 curve). Maxnetic 7.2 A per pin de-rated (PR710 p.1). The designer's sharing calc carries the banner "STALE since 2 Dec ... per-pack discharge / charge diodes (V4) change who carries the load ... re-run pending" (state/calcs/mixed_bank.md line 3) and models plain resistive sharing.
Conclusion: (a) Two A packs with 0.3 V OCV difference (normal right after one finished charging) at the 8.27 A dish load: the high pack carries 7.40 to 8.27 A (R 46 mohm) [C2], over the LF-H 7 A protection; at 12.6 A it carries up to 11.7 A [C2]. When it trips, the other pack takes 100 % and trips too: a cascade that drops the Pi and the dish. With one A pack absent or tripped and no wing, the survivor carries 8.27 / 12.6 A, over 7 A [C2]. (b) A freshly charged wing swapped onto a partly empty bank carries the whole 8.27 A load [C3]: F401 at 85 % of its rerated rating (over the 80 % rule), and at the 12.6 A design figure 130 %, which the fuse opens in 0.75 to 120 s (lpmini p.1, 135 % row) [C1]. (c) The dock pole's two Maxnetic pins share only if both touch: a 0.5 vs 25 mohm pair puts 8.11 of 8.27 A on one pin [C3]; one pin alone at 8.27 A is 115 % of 7.2 A, at 12.6 A 175 % [C3]. (d) Pack Mini-Fit at 20 AWG (HARNESS.md line 18 allows "18-20 AWG"): 7 A = 88 %, 8.27 A = 103 % of 8 A [C11].
Unknown: Pack internal resistance and OCV curve (not on file; 30 to 100 mohm ASSUMED); LF-H PCM trip delay and recovery behaviour behind an ideal diode.
Evidence: B3_packs_docks.txt BAT_BANK net (eight Dd FET drains, no shunt per pack); calcs [C1], [C2] lines 25-44 and 49, [C3], [C11]; mixed_bank.md line 3 banner.
Fix: Make per-pack discharge current visible and act on it. Move each 5 mohm shunt (R317, R337, R423, R453) from the charge branch to the pack lead, between the fuse (F301.2 / F321.2 / F401.2 / F431.2) and the port node, keep the net-tie Kelvin taps, set U502 to bidirectional (FSR +/-100 mV, pac195x p.5) so each channel reads charge AND discharge and VBUS reads the real pack voltage; firmware sheds the dish when any pack exceeds 6.0 A for 1 s and never starts it on fewer than two healthy packs. Re-run mixed_bank.py with the diode-OR model. Specify 18 AWG minimum (not 20) for A-pack leads in HARNESS.md.
Bench test that proves the fix: Two real LF-H packs, one rested at 13.2 V and one just off charge (13.5 V+), 8.3 A electronic load on VBAT_SYS for 30 min; log each pack's current (clamp meter and U502). Pass: no pack above 7 A after firmware action; load shed logged; no PCM trip.
```

```
ID: B3-003
Severity: MINOR
Block / sheet / refs: sheet 13 / 14, D401 / D431 (and D306 / D326), F401 / F431, wing PCM
Fact: The wing pack is product 266 with PCM-LFP12.8V16A, "Overcurrent detection protection: 90~110A" (refs/datasheets/batteryspace_pcm_5175.pdf p.1). A reversed wing crowbar current is 49 to 188 A depending on loop resistance [C4]; below 90 A the PCM does not act and F401 (or the in-wing fuse) must clear it. SMDJ16A IFSM 300 A, 8.3 ms half sine (smdj_littelfuse p.1) = 374 A2s equivalent; the fuse at 600 % opens in 0.03 to 0.1 s (lpmini p.1), so 60 A held 0.1 s is 360 A2s [C4].
Conclusion: In the band where the PCM does not trip, the TVS forward surge reaches up to 96 % of its rating (waveform comparison is approximate). A TVS that fails short becomes a permanent crowbar on that port (fuse blows on every later, correctly wired pack; D401 is an SMC soldered part).
Unknown: Pack and in-wing-fuse resistance and I2t (0251010.MXL datasheet not on file); S-8254 short-circuit threshold and delay set on the PCM.
Evidence: calcs [C4] lines 69-77; pcm_5175 p.1; smdj_littelfuse p.1.
Fix: Closed by the B3-001 preferred fix (no crowbar). If the crowbar stays: SMDJ16A -> a 5 kW part with higher IFSM in the same SMC footprint is not available; use 7.5 A fuses (0891007.5, I2t 53 A2s) only if B3-002 shows the dock never needs > 6 A.
Bench test that proves the fix: Reverse a 13.3 V source through 150 mohm onto J401 ten times; D401 leakage at 16 V before / after within datasheet IR; no short.
```

```
ID: B3-004
Severity: MINOR
Block / sheet / refs: FACTS.md F2 vs state/datasheets/batteryspace_266.md; sheets 13 / 14
Fact: FACTS F2 gives the wing as "PR-CU-R567 84 Wh 6.6 Ah, 7 A protection, charge 1.32 A standard / 3.3 A max". The repo (batteryspace_266.md, 6 Dec, D-082) says the wing is BatterySpace product 266: 16 A rate, PCM over-current trip 90 to 110 A, maximum charge 6.6 A, no NTC inside, and states it supersedes the PR-CU-R567 figures.
Conclusion: The audit facts are out of date for the wing; with the real PCM, the board fuse F401 / F431 and the in-wing fuse are the only overcurrent devices below 90 A on the dock path (relevant to B3-002 and B3-003).
Unknown: Owner confirmation of the wing part.
Evidence: audit/FACTS.md F2; state/datasheets/batteryspace_266.md "Correction to the table above".
Fix: Owner to confirm product 266; update FACTS F2.
Bench test that proves the fix: n/a (documentation).
```

```
ID: B3-005
Severity: MINOR
Block / sheet / refs: sheet 15, U502 VBUS; ARCHITECTURE_V7 "Charge-current loop"
Fact: All four U502 channels take VBUS from SENSE+ (-1 variant), and every SENSE+ is CHG_BUS (NT301, NT321, NT401, NT431). No pack-node voltage reaches any ADC (U465 inputs: two NTCs, SL_IMON, PI_3V3). ARCHITECTURE_V7 rule ICHG_A_EN: "both A paths read open (each A shunt reading at least 0.05 A, or the A pack voltages show a charging pack)".
Conclusion: The Pi cannot read any individual pack voltage: a pack whose PCM has tripped, a missing / reversed wing, or a flat pack is invisible except through charge current in daylight. The software rule's second branch refers to a signal the hardware does not have.
Unknown: None.
Evidence: B3_packs_docks.txt U502.8/10/11/13 nets; pac195x txt 1350 ("PAC1954-1 devices share a pin for the VBUS measure"); ARCHITECTURE_V7 line under "ICHG_A_EN".
Fix: Closed by the B3-002 shunt move (SENSE+ on the pack side makes VBUS = pack voltage). Otherwise delete the "A pack voltages" branch from ARCHITECTURE_V7.
Bench test that proves the fix: With one pack unplugged, read U502 VBUS per channel: the empty channel reads 0 V.
```

```
ID: B3-006
Severity: MINOR
Block / sheet / refs: sheet 15, R501 / R502 / U501.10 (layout)
Fact: R501's footprint has Kelvin sense pads (pad 1 at 100.45, 33.58; pad 2 at 102.5, 33.58). R503 (IN-) is routed to R501's sense pad 2 (layout parse). R502 pad 1 (IN+) has a 0.4 mm F.Cu track that ends at (101.95, 26.56) on the BAT_BANK pour, next to the BAT_BANK via at (100.925, 26.3), 7.2 mm from R501's sense pad 1; it does not reach that pad. The bank current reaches R501 from the Dd FETs at y 39 to 42.
Conclusion: IN+ is not Kelvin. If any bank current crosses the pour between the tap and the pad (for example through the via at 100.925, 26.3 from the B.Cu BAT_BANK zone), 2 oz copper adds 0.18 to 0.59 mohm to a 1 mohm shunt: 18 to 59 % reading error that changes with which pack supplies [C7]. That is the only bank coulomb-count signal (ARCHITECTURE_V7 "integrate charge in software").
Unknown: Whether current crosses that copper (needs a field solve or a bench check).
Evidence: kicad/dome-a-core/dome-a-core.kicad_pcb segments on BAT_BANK from R502.1; R_Shunt_Bourns_CSS2H-2512_Kelvin.kicad_mod pads 1/2 at +/-1.025 mm; calcs [C7].
Fix: Route R502.1 with a 0.25 mm track directly to R501's inner sense pad 1 (100.45, 33.58), mirroring R503; no other BAT_BANK copper on that track.
Bench test that proves the fix: 10.00 A through VBAT_SYS from a reference supply, one pack at a time (A1 only, then dock R only): INA237 current within 1 % of a reference shunt in both cases.
```

```
ID: B3-007
Severity: MINOR
Block / sheet / refs: sheet 15, U502 SENSE pairs, R317 / R337 / R423 / R453 (5 mohm)
Fact: SENSE pins connect straight to the shunt pads through net ties (no series R, no clamp). Abs max |SENSE+ - SENSE-| 500 mV (pac195x p.5, txt 241) = 100 A in 5 mohm [C8]. A dock whose EN is already high when an empty wing (10 V) is put on CHG_BUS at 14.2 V draws up to 105 A through R423 at 40 mohm loop: 525 mV [C8]. PAC195x allows up to 1 k trace resistance (txt 319).
Conclusion: The four-channel monitor can be killed by one hot-plug in an unlikely state (firmware drops the line within one 100 ms poll of a near-zero reading), and certainly by the reversed-pack event (B3-001).
Unknown: Charger output capacitance and loop inductance (ring).
Evidence: calcs [C8]; designer RISKS line 425 ("No series resistance on any SENSE pin ... can kill all four channels").
Fix: 10 ohm 0402 in series with each of the 8 SENSE pins (ISENSE 6 uA max -> 60 uV, 12 mA error) and a BAT54S-class anti-parallel pair across each pair at the IC side.
Bench test that proves the fix: Hot-plug a 10 V wing onto an enabled dock 20 times; U502 channel 3 offset and gain unchanged against a reference meter.
```

```
ID: B3-008
Severity: MINOR
Block / sheet / refs: sheets 13 / 14, Maxnetic dock contacts, Dd pairs
Fact: Dead-bank hot plug of a full wing (13.4 V) into 19 to 51 uF through 40 to 160 mohm and 0.1 to 0.6 uH: 40 to 155 A peak for microseconds, I2t <= 0.09 % of the fuse, bank ring <= 20.8 V [C5]; with the bank held by the A packs (dV 0.5 to 1.5 V) <= 20 A [C5]. Body-diode current per FET <= 155 A vs IDM 440 A at 10 us (ntmfs p.1). Mill-Max gives no make or break current rating for Maxnetic contacts (PR710 p.1 gives only 7.2 A continuous). The Dd EN pins are tied to their own anodes; there is no way to make a wing stop carrying load before it is pulled (body diodes conduct anyway).
Conclusion: FETs, fuse and bank parts survive any hot plug on file. Contact erosion of the gold-plated Maxnetic pins from make arcs at up to 155 A and break arcs at up to 8 to 12 A (B3-002) is UNKNOWN and unbounded by any rating. Designer's load_inrush_v7.md counts C503..C506 (4 x 10 uF on BAT_BANK) that are not in the netlist; my numbers use the netlist caps.
Unknown: Contact erosion vs cycle count; harness inductance.
Evidence: calcs [C5]; PR710 p.1; load_inrush_v7.md table 1 vs B3_packs_docks.txt BAT_BANK net.
Fix: Bench-qualify, or document "swap wings only with the dish off" in FIELD_SERVICE.md (cuts the break current to Pi load only); correct load_inrush_v7 inputs.
Bench test that proves the fix: 200 make/break cycles of a full wing on a dock carrying 8 A; contact resistance per pin before / after (4-wire, 1 A), visual under a loupe. Pass: < 25 mohm per pin after.
```

```
ID: B3-009
Severity: MINOR
Block / sheet / refs: sheets 11 to 14, J301 / J321 (39-30-1040), J401 / J431 (39-30-1020), J402 / J432 and J101 / J102 (GH 2-pin)
Fact: The two A-pack headers are identical, the two dock power headers are identical, and the four NTC headers are identical GH 2-pin parts.
Conclusion: A dock R / dock L NTC swap gates one dock's charge on the other wing's temperature (and can enable an empty, live dock); an A1 / A2 NTC swap does the same on the hardware A gates. Connector mirror / swap class.
Unknown: Harness lengths that might prevent the swap (enclosure not final).
Evidence: B3_packs_docks.txt J-part MPNs; designer RISKS line 401 (M5) "a swapped NTC lead gates dock 1 on wing 2's temperature".
Fix: Use 3-pin GH (BM03B-GHS-TBT) for dock L NTC with pin 3 NC, or key by harness length and colour tags in HARNESS.md; firmware cross-check: a dock's NTC must change when its path current changes.
Bench test that proves the fix: Try to mate each harness into every other header of its family; only the right one mates.
```

```
ID: B3-010
Severity: MINOR
Block / sheet / refs: sheet 13 / 14, R429 / R459, U407.6 / U437.6
Fact: The dock EN default rests on one 2.7 k pull-down per dock. With a Pi pad pull-up of 37 to 100 k (ASSUMED; not in a Pi datasheet on file) EN is 91 to 236 mV, below V(ENF) min 0.30 V (lm7480-q1 p.5) [C12]. If R429 opens, EN follows the pad pull-up while the Pi boots or halts, above V(UVLOR) 1.267 V: the dock path turns on with no firmware and no NTC check [C12].
Conclusion: Defaults are correct for Pi off (3.3 V absent), booting and halted with R429 intact; a single open resistor defeats them.
Unknown: Pi 5 RP1 pad pull values and pad state during halt (no Pi pad datasheet on file).
Evidence: calcs [C12]; designer RISKS line 405 (C2 restated).
Fix: Second pull-down at the LM74800 side: 100 k from P1_CHG_ENP / P2_CHG_ENP to GND (with R430 33.2 k the on-level from a 3.3 V GPIO is 2.48 V, still above 1.267 V).
Bench test that proves the fix: Lift R429, boot and halt the Pi, measure U407.6 < 0.3 V throughout.
```

```
ID: B3-011
Severity: NIT
Block / sheet / refs: D301, D306, D326, D401, D431 (SMDJ16A)
Fact: 14.6 V / VRWM 16.0 V = 91 % [C9]; the U105 OV trip lets CHG_BUS reach 15.98 to 17.01 V, under VBR min 17.8 V [C9]. Clamp 26.0 V at 115.4 A vs BTG7016A VS 28 V (93 %), TPS56837 VIN 32 V (81 %), LM74700 CATHODE 75 V, INA237 VBUS 85 V, NTMFS VDS 60 V, MLCC 50 V [C9].
Conclusion: No part on BAT_BANK / VBAT_SYS is above its absolute maximum at the clamp; standoff margin is thin but the TVS never conducts in normal charging. Above the 80 % rule only by the nature of a TVS.
Unknown: Leakage at 16 to 17 V and 60 C (IR given only at VRWM, 25 C).
Evidence: smdj_littelfuse.txt line 130 (p.1); tps56837.txt 213; btg7016a-1epw.txt 436; calcs [C9].
Fix: None required; record as a PLAN exception.
Bench test that proves the fix: Hold PK_A1 at 17.0 V, 60 C, 1 h: D306 leakage < 1 mA.
```

## 4. Items proven (checked and clean)

- **Pack-to-pack backfeed is blocked in every state.** Discharge path: each pack reaches BAT_BANK only through its Dd pair, FET source on the pack, drain on the bank, so body diodes conduct pack -> bank only; the LM74700 gate is pulled off below V(AK REV) -2..-17 mV (lm74700 p.6) and when unpowered or EN low the body diode still blocks bank -> pack. Charge path: Q307 (S = CHG_IN) and Q308 (S = PK) are back-to-back; with EN low both are off and the body diodes face each other; with EN high the DGATE ideal diode turns off at V(AC_REV) -4.5 mV in 0.875 us max (lm7480-q1 p.6), so a pack cannot feed CHG_BUS. True with Pi off, on, halted and charger on or off. Exceptions: fitting the DNP links JP103 / JP104 / JP302 / JP322 / JP401 / JP431, or a shorted Dd FET (single-fault, not analysed further).
- **Fuse breaking capacity:** 1000 A at 58 V DC (lpmini p.1) vs a prospective pack short of roughly 240 A (pack IR ASSUMED); holder Keystone 3557-2 is specified "for ... Littelfuse Low Profile Mini 897 series or equivalents" (keystone_3557-2.pdf p.1), 30 A UL, -50 to +145 C; 0891 is the 58 V LP-MINI in the same body. Fuse I2t 102 A2s is never approached by hot plug ([C5] <= 0.09 %).
- **R501:** 0.159 W at 12.6 A, 1.6 W at 40 A (all four fuses) vs 5 W [C6]; 12.6 mV vs INA237 163.84 / 40.96 mV FS [C6].
- **INA237 / PAC1954 / ADS1115 supply-off:** INA237 inputs and VBUS -0.3..85 V independent of VS (txt 164-165); PAC1954 SENSE may sit at 32 V with VDD = 0 (txt 279); ADS1115 AIN0 overdrive with 14.6 V on the NTC pin and VDD = 0 is 83 uA vs 10 mA [C10]; back-feed into PI_3V3 0.31 mA [C10].
- **I2C:** bus A holds 0x10 (U502), 0x40 (U501), 0x48 (U465); 0x6B BQ25756 is behind U106. No collision.
- **LM74800 RTN pads** float in the layout (no net, no via, no F.Cu track).
- **A-path enables** are hardware (R177 / R178 pull-up to CHG_REGN, open-drain TLV7022 temperature comparators): off whenever the charger is off; on at dawn with the NTC in window, with or without the Pi (by design, D-050).

## 5. Coverage against the error classes

| Class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | All 15 ICs + U105 pin by pin against the datasheet tables (section 2) |
| Wrong footprint / package | PARTIAL | Package codes and pin order checked (SOT-23-6, VSSOP-10 on the 3 x 3 TSSOP-10 pattern, PAC 3 x 3 VQFN EP 1.1); land-pattern dimensions of the custom DRR and DFN5 footprints not measured against the drawings |
| Voltage domain mismatch | COVERED | 3.3 V I2C devices on PI_3V3 with Pi pull-ups; sense inputs on the 14.6 V domain within ratings |
| Absolute-max violation | COVERED | B3-001 (LM74800 OUT, U502), B3-007, B3-011 |
| Missing pull-up / pull-down | COVERED | EN pulls on all 12 controllers; B3-010 |
| Wrong power-up default | COVERED | Docks off (Pi off / boot / halt), A paths hardware-gated; Pi halt pad state UNKNOWN (B3-010) |
| Sequencing | PARTIAL | LM74700 VCAP start (0.47 uF / 162 uA min, p.7, about 22 ms on body diodes) noted; LM74800 EN-to-gate vs A1_CHG_EN release window left to B2 |
| Back-powering | COVERED | ADS1115, PI_3V3 via R416 / R446 [C10]; SL_IMON via D1202 flagged to B5 |
| Current / thermal overload | PARTIAL | B3-002 (sharing, fuses, Maxnetic, Mini-Fit); copper widths of the pack paths in the layout and FET heating not computed |
| Missing protection | COVERED | B3-001, B3-003, B3-007 |
| Power budget overrun | PARTIAL | Standing drain of 8 always-on LM74700 (80..130 uA each, lm74700 p.6) noted, not budgeted here |
| I2C address collision | COVERED | none |
| Connector mirror / swap | COVERED | B3-009; pin 1 / pin 3 assignment matches HARNESS.md lines 18-21 |
| Mechanical mismatch | PARTIAL | Fuse in holder checked; Maxnetic pin map NOT ON FILE (designer M6) |
| Missing test access | COVERED | TPs on every PK node, EN, CHG_BUS, BAT_BANK, VBAT_SYS; no TP on P1_NTC / NTC_ADC / CHG_IN (designer M4, agreed) |

## 6. Bench tests for the BLIND / PARTIAL items

1. **LM74800 OUT survival (settles B3-001's unknown):** on a spare board, 13.3 V reversed onto J401 through 100 mohm for 20 ms; then check U407 still enables (HGATE - OUT > 10 V with EN high, lm7480 p.6).
2. **Diode-OR sharing (B3-002):** two packs at different SOC, 8.3 A load, per-pack clamp-meter log for 1 h.
3. **Maxnetic contact (B3-008):** 200 hot make/break cycles at 8 A, 4-wire pin resistance before / after.
4. **Kelvin (B3-006):** 10 A one pack at a time, INA237 vs reference.
5. **Footprints:** X-ray / cross-section of U304 (DRR) and Q305 (DFN5) solder joints on the first PCBA; compare land patterns to lm7480-q1 p.33+ and ntmfs p.5+ drawings.
6. **Copper and FET heat:** 10 A for 1 h through each port (A1, dock R) in a 45 C chamber; thermocouple on F301 holder, Q305, J301. Pass: holder < 85 C, FET < 105 C.
7. **Pi halt pad state:** halt the Pi with GPIO17 driven high, measure J1001.1 after halt.
