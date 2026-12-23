# B2_charger review, run 2

Reviewer: independent block reviewer, run 2. Date: 18 Dec 2026.
Rules followed: audit/REVIEWER_BRIEF.md, audit/FACTS.md. No run-1 review, no state/CRITIC, no AUDIT_REPORT read. No KiCad tool or kicad-cli run.

## 1. Scope

- Block: U101 BQ25756RRVR and everything on schematic sheets 04 to 10: input filter and sensing (04), the four-switch bridge Q101 to Q104 and L101 (05), the output, FB, CE, ILIM, TS and FSW straps (06), the ICHG ceiling ladder Q110 to Q117 (07), the A1 / A2 NTC window comparators U104 / U102 (08, 09), the OV barrier U105 + Q108 / Q109 (10), and the charger I2C repeater U106.
- Sources: audit/blocks/B2_charger.txt (192 parts, 100 nets), schematic.pdf pages 4 to 10 (text extract for the notes), refs/datasheets/txt: bq25756.txt (SLUSEN5A), bq25756evm_ug.txt, tlv7022.txt, lm7480.txt, tca9517a.txt, bsc070n10ls5.txt, srp1265a.txt, oscon_sxv_100sxv15m.txt, oscon_svpf_35svpf39m.txt, nx138bk.txt, ina237.txt, pac195x.txt, ads1115.txt, rpi5_cm5_datasheet.txt.
- Calcs: audit/tools/calcs_B2_charger_run2.py (python3, run under `timeout 300`). Cited below as [C1] to [C14] = the numbered output blocks of that script.
- Method: the design was first re-derived from the BQ25756 datasheet section 7 design procedure and diffed against the sub-netlist (sections 3, 4). Only after that was state/calcs/charger_bq25756.md (plus dawn_start.md, no_firmware_floor.md, charge_ovp_barrier.md, thermal.md rows) read; disagreements are in section 7. DECISIONS / RISKS were opened only for parts already flagged, to quote the stated reason.
- Not in scope / BLIND: layout and copper (no PCB file read), the pack-side paths U304 / U324 and dock paths (B3), sheet 03 PV input protection (other block) except where its clamp lands on U101 pins.

## 2. Expected design from the datasheet vs the netlist (value by value)

| Item | Datasheet rule (page) | Expected for this system | Netlist | Verdict |
|---|---|---|---|---|
| RAC_SNS | 0 to 10 mohm, KILIM referenced to 2 mohm (p.7, p.29) | 2 mohm | R101 2 mohm 1 % 2512 1 W | OK |
| RBAT_SNS | 5 mohm fixed (p.7, p.62) | 5 mohm | R102 5 mohm 1 % 2512 1 W | OK |
| ICHG pin | ICHG = KICHG / RICHG, KICHG 48/50/52 A.kohm, RICHG <= 100 k (p.7, p.8, p.24) | about 8 A max for the system brief, lower no-firmware default | ladder: 22.61 k / 8.44 k / 6.81 k = 2.21 / 5.92 / 7.34 A typ [C3] | OK by value; per-pack concern = finding 001 |
| ILIM_HIZ | ILIM = KILIM / RILIM, RILIM <= 50 k; > 3.7 V = HIZ (p.7, p.10, p.29) | at or above string Isc (6 A ASSUMED) | R117 7.15 k = 6.71 / 6.99 / 7.27 A [C10]; R138 1.8 k + C135 100 nF to GND (DC-open filter) | OK |
| FB divider | eq.10, RTOP 249 k suggested, RFBG 33 ohm (p.8, p.60) | 4S LiFePO4: 13.5 to 14.4 V | R110 249 k / R111 32.0 k to FBG = 13.48 V hold; + R112 523 k via Q105 = 14.21 V absorb [C4] | OK |
| ACUV / ACOV | eq.1/2 (p.20), VREF 1.1 / 1.2 V (p.8) | ACOV above cold Voc 52 V and under 70 V VAC ROC (p.7); ACUV below shaded Vmp | 1 M / 130 k / 26.1 k: ACUV 8.11 to 8.19 V, floor 8.87 to 9.05 V, ACOV 52.45 to 53.42 V [C1] | OK, margin = finding 006 |
| CVAC | 1 uF min (p.7) | 1 uF 100 V | C113 1 uF 100 V X7R 1206 + C114 100 nF | OK at nominal; DC bias = finding 016 |
| CIN | >= 80 uF after derating (p.7); TI Fig 7-1 splits it across RAC | >= 80 uF | 4 x 15 uF polymer each side of R101 = 96 uF min total, 48 uF on the converter side, + 8 x 2.2 uF X7R [C8] | OK on total; converter-side split SUSPECT (TI does not say which side counts) |
| COUT | >= 80 uF after derating (p.7) | >= 80 uF | 4 x 39 uF polymer + 4 x 10 uF X7R = 138 uF [C8] | OK |
| L | 2.2 to 15 uH, L/DCR 0.05 to 1.26 uH/mohm, ripple 20 to 40 % (p.7, p.61) | 10 uH class, Isat > peak | SRP1265A-100M: L/DCR 0.61; ripple 45 to 81 % of 7.64 A; peak 10.7 A < Isat 15.5 A [C6] | OK except ripple ratio = finding 010 |
| RFSW | Table 6-2, 133 k = 250 kHz; ROC 200 to 600 kHz (p.7, p.12, p.22) | 250 kHz | R118 133 k = 212 / 250 / 288 kHz | OK |
| Switch-node C | < 160 / VIN nF (p.63) | | 2 x Coss max 0.88 nF vs 3.08 nF at 52 V [C7] | OK |
| REGN / DRV_SUP caps | 4.7 uF nominal each (p.7) | 4.7 uF | C120, C121 4.7 uF 25 V X7R 0805 | OK |
| REGN load | IREGN 70 mA min limit, 1 W LDO SOA (p.11, p.21) | | 14.6 mA buck, 26.2 mA buck-boost; LDO loss 0.36 W (36 V) / 0.54 W (52 V) [C11, C7] | OK |
| TS | VT1 to VT5 window (p.10, p.11) | either a pack NTC or a fixed mid-band divider | fixed 10.0 k / 12.7 k = 55.95 % of REGN, between VT3_RISE max 46.55 % and VT2_FALL min 66.45 % [C9] | OK (TS protection deliberately moved to U102 / U104) |
| CE | active low, VIL 0.4 / VIH 1.3 V, 6 V abs max (p.6, p.13) | charge enabled without a host | R142 1 M from VBAT_SYS, R159 280 k, JP102 0R to R122 4.7 k: 0.05 to 0.07 V (enabled); JP102 out: 2.2 to 3.2 V (disabled) [C10] | OK |
| SCL / SDA | pull-ups to a rail, VIH 1.3 V (p.13) | | R174 / R175 10 k to CHG_REGN, through U106 | OK electrically; supply choice = finding 002 |
| SRP / SRN, ACP / ACN filters | 10 ohm + 470 nF diff + 2 x 100 nF (Fig 7-1 p.59) | same | R105 / R106 10R, C129 470 nF, C130 / C131; R103 / R104 10R, C115 470 nF, C116 / C117 | OK |
| INT, STAT1, STAT2, PG | open drain, optional | at least a fault indication for the no-Pi case | all four unconnected | finding 015 |
| NC 15, 16, 31 | "leave floating, do not tie to PGND" (p.4, p.5) | floating | no_connect in the netlist | OK in netlist; copper BLIND |

## 3. Pin tables

### 3.1 U101 BQ25756RRVR (pin table bq25756.txt lines 179 to 322, p.3 to p.5; abs max p.6)

| Pin | Datasheet name / function | Net | What the datasheet requires | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | SCL, I2C clock, open drain | CHG_SCL (R174 10 k to CHG_REGN, U106.2) | pull-up to a logic rail, 6 V abs max | OK (supply = finding 002) | p.3, p.6, p.13 |
| 2 | SDA, I2C data | CHG_SDA (R175 10 k to CHG_REGN, U106.3) | as pin 1 | OK (finding 002) | p.3 |
| 3 | INT, open-drain interrupt | unconnected | may float if unused | OK (finding 015) | p.3 |
| 4 | STAT1 | unconnected | may float | OK (finding 015) | p.3 |
| 5 | STAT2 | unconnected | may float | OK (finding 015) | p.3 |
| 6 | PG, open drain | unconnected | may float | OK (finding 015) | p.3 |
| 7 | CE, active low | CHG_CE_PIN: R142 1 M from VBAT_SYS, R159 280 k to GND, JP102 0R to R122 4.7 k to GND, TP114 | low = charge enabled, VIL 0.4 V, abs max 6 V | OK: 0.046 to 0.067 V fitted, 3.19 V max with JP102 out [C10] | p.3, p.6, p.13 |
| 8 | TS | CHG_TS: R171 10.0 k to REGN, R172 12.7 k to GND, TP106 | inside VT1..VT5 to charge; do not float | OK: 55.95 % [C9] | p.3, p.10, p.11 |
| 9 | ICHG | CHG_ICHG: R181 6.81 k to the ladder (sheet 07), TP118 | RICHG to PGND, <= 100 k, not floating | OK by value [C3]; finding 001 / 009 | p.3, p.7, p.24 |
| 10 | ILIM_HIZ | CHG_ILIM: R117 7.15 k to GND, R138 1.8 k + C135 100 nF to GND, TP109 | RILIM to PGND, <= 50 k; > 3.7 V forces HIZ | OK: 6.99 A typ [C10] | p.3, p.7, p.10, p.29 |
| 11 | FBG | CHG_FBG: bottom of R111 32.0 k | connect to the bottom of the FB divider | OK | p.3 |
| 12 | FB | CHG_FB: R110 249 k from CHG_BAT, R111 to FBG, R112 523 k to Q105 drain | divider per eq.10 | OK: 13.48 / 14.21 V [C4] | p.3, p.60 |
| 13 | SRN | via R106 10R from CHG_BAT side of R102 | 10R + 470 nF diff filter (Fig 7-1) | OK | p.4, p.59 |
| 14 | SRP | via R105 10R from CHG_OUT side of R102 | as 13 | OK | p.4, p.59 |
| 15 | NC | unconnected | float, do not tie to PGND | OK (copper BLIND) | p.4 |
| 16 | NC | unconnected | float, do not tie to PGND | OK (copper BLIND) | p.4 |
| 17 | PGND | GND | tie to PGND | OK | p.4 |
| 18 | SW2 | CHG_SW2 | boost HS source / LS drain, C to BTST2 | OK | p.4 |
| 19 | HIDRV2 | R134 0R to Q104 gate | boost HS gate | OK | p.4 |
| 20 | BTST2 | R130 0R to C119 100 nF to SW2; D102 from BST_A | bootstrap cap to SW2 | OK (value-field NIT 014) | p.4 |
| 21 | LODRV2 | R133 to Q103 gate | boost LS gate | OK | p.4 |
| 22 | PGND | GND | tie to PGND | OK | p.4 |
| 23 | DRV_SUP | C121 4.7 uF, R127 10R from REGN, R128 0R to BST_A, TP107 | 4.0 to 12 V, 4.7 uF (p.7) | OK | p.4, p.7 |
| 24 | REGN | CHG_REGN: C120 4.7 uF, C139 / C152 / C154 100 nF, TP105; feeds TS, U102, U104, U106 VCCA, R174 / R175, the threshold string | 4.7 uF; 70 mA limit | OK electrically [C11]; dependency = finding 002 | p.4, p.7, p.11 |
| 25 | LODRV1 | R132 to Q102 gate | buck LS gate | OK | p.4 |
| 26 | BTST1 | R129 to C118 100 nF to SW1; D101 from BST_A | bootstrap cap to SW1 | OK (NIT 014) | p.4 |
| 27 | HIDRV1 | R131 0R to Q101 gate | buck HS gate | OK | p.4 |
| 28 | SW1 | CHG_SW1 | buck HS source / LS drain | OK; surge abs max = finding 007 | p.4, p.6 |
| 29 | ACN | R104 10R from CHG_VIN (load side of R101) | 10R + 470 nF diff filter | OK; surge = finding 007 | p.4, p.59 |
| 30 | ACP | R103 10R from PV_POS (source side of R101) | as 29 | OK | p.4 |
| 31 | NC | unconnected | float | OK | p.5 |
| 32 | VAC | CHG_VACP (R182 10R from PV_POS, C113 1 uF, C114 100 nF) | 1 uF to PGND; pin 32 regulated only in reverse mode (EN_REV = 0 POR) | OK | p.5, p.7 |
| 33 | VAC | CHG_VACP | bias input; ACUV / ACOV divider relative to pin 33 | OK: R107 from CHG_VACP | p.5 |
| 34 | ACUV | R107 1 M from VACP, R108 130 k to ACOV node | divider; floor = VACUV_DPM | OK [C1] | p.5, p.20 |
| 35 | ACOV | R108 / R109 26.1 k to GND | divider | OK [C1]; margin = finding 006 | p.5, p.20 |
| 36 | FSW_SYNC | R118 133 k to GND | RFSW to PGND | OK: 250 kHz | p.5, p.22 |
| 37 (EP) | PGND thermal pad | GND | to PGND | OK | p.3 Fig 4-1 |

### 3.2 U104 (A1) and U102 (A2) TLV7022DDFR (tlv7022.txt p.4 pinout, p.5 abs max, p.6 ROC, p.8 EC)

| Pin | Datasheet name / function | U104 net | U102 net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|---|
| 1 | OUTA, open drain | A1_CHG_EN | A2_CHG_EN | pull-up <= 7 V, may exceed VCC | OK: R177 / R178 100 k to CHG_REGN (<= 5.2 V) | p.4, p.5 |
| 2 | INA- | CHG_TS1_INA (R166 47 k / C150 from CHG_TS1) | CHG_TS2_INA (R150 / C142) | VEE-0.1 to VCC+0.2 operating, 7 V abs | OK: node <= 5.0 V open lead, <= 5.4 V lead on pack + [C9, C13] | p.5, p.6 |
| 3 | INA+ | CHG_TS1_COLDF (cold tap via R176 47 k, R168 6.8 M from A1_CHG_EN) | CHG_TS_COLDF (R158 47 k, R156 6.8 M) | as 2 | OK; cold trip 2.8 C (B3435 ASSUMED) [C9] | p.5 |
| 4 | VEE | GND | GND | ground | OK | p.4 |
| 5 | INB+ | CHG_TS1_INB (R167 47 k / C151 + R169 6.8 M) | CHG_TS2_INB (R155 / C143 + R157) | as 2 | OK; hot trip 42.1 C [C9] | p.5 |
| 6 | INB- | CHG_TS_HOT | CHG_TS_HOT | as 2 | OK | p.5 |
| 7 | OUTB, open drain | A1_CHG_EN (wire-OR with OUTA) | A2_CHG_EN | as 1 | OK | p.4 |
| 8 | VCC | CHG_REGN (C152 / C139 100 nF) | CHG_REGN | 1.6 to 6.5 V | OK: 4.8 to 5.2 V while REGN is on; 0 V when REGN is off = finding 002 / 011 | p.6, BQ p.11 |

Hysteresis: internal 2 / 7.2 / 15 mV (p.8) plus 34.3 mV external from 6.8 M into 47 k = 1.2 C hot, 0.9 C cold [C9]. VIO +/-8 mV (p.8) is about 0.27 C at the hot trip slope of 29.2 mV/C [C9]. Open lead 96.1 % and shorted lead 19.5 % both fail to "off" [C9].

### 3.3 U105 LM74800QDRRRQ1 (lm7480.txt p.3 pin table, p.4 abs max, p.5 to p.6 EC)

| Pin | Datasheet name / function | Net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | DGATE | CHG_OVP_DG to Q108 gate | ideal-diode FET gate, DGATE-A 15 V abs | OK | p.3, p.4 |
| 2 | A, anode | CHG_LINK (Q108 source, JP101 from CHG_BAT, C149) | anode of the ideal diode | OK | p.3 |
| 3 | VSNS | CHG_OVP_MID | voltage sense for OV / UVLO via SW | OK | p.3 |
| 4 | SW | CHG_OVP_SW to R164 124 k | top of the OV / UVLO ladder | OK | p.3 |
| 5 | OV | R164 / R165 10.0 k | OV rising 1.195 / 1.231 / 1.267 V | OK: 16.01 / 16.50 / 16.98 V trip, 14.62 V min release [C5] | p.3, p.5 |
| 6 | EN/UVLO | CHG_OVP_EN, R173 100 k from MID, TP115 | 0 to 65 V; > 1.267 V = on | OK: 20 mV drop at 200 nA [C5] | p.3, p.5 |
| 7 | GND | GND | ground | OK | p.3 |
| 8 | HGATE | CHG_OVP_HG to Q109 gate | HGATE-OUT 15 V abs | OK | p.3, p.4 |
| 9 | OUT | CHG_BUS (Q109 source) | load-side sense | OK | p.3 |
| 10 | VS | CHG_OVP_MID, C148 100 nF to GND | supply, 100 nF to GND | OK | p.3 |
| 11 | CAP | C147 100 nF to MID | charge-pump cap between CAP and VS | OK (DC-bias not on file, nominal only) | p.3 |
| 12 | C, cathode | CHG_OVP_MID (common drain node) | cathode of the ideal diode | OK | p.3 |
| 13 (EP) | RTN | unconnected (no_connect) | "leave floating, do not connect to GND" | OK in netlist; copper (no GND pour on the pad) BLIND | p.3 |

Q108 / Q109 BSC070N10LS5 (S pins 1 to 3, G 4, D 5 to 8, bsc070n10ls5.txt p.1): Q108 S = CHG_LINK, D = MID; Q109 D = MID, S = CHG_BUS: common drain, as lm7480 Figure 10-1. OK. Conduction at 7.64 A: 0.82 W the pair at 25 C RDS max, about 1.47 W hot [C5].

### 3.4 U106 TCA9517ADGKR (tca9517a.txt p.4 pin table, p.5 ROC, p.7 EC, p.16 power-up)

| Pin | Datasheet name / function | Net | Requirement | Verdict | Citation |
|---|---|---|---|---|---|
| 1 | VCCA, A-side reference supply, 0.9 to 5.5 V | CHG_REGN | 0.9 to 5.5 V; drivers off at power-up until VCCA > 0.8 V | SUSPECT: 0 V whenever REGN is off (finding 002) | p.4, p.5, p.16 |
| 2 | SCLA | CHG_SCL | pull-up to VCCA side | OK (R174) | p.4 |
| 3 | SDAA | CHG_SDA | as 2 | OK (R175) | p.4 |
| 4 | GND | GND | ground | OK | p.4 |
| 5 | EN, internal pull-up to VCCB | PI_3V3 | high = enabled; change only with the bus idle | OK electrically; see finding 002 fix | p.4, p.12 |
| 6 | SDAB | I2C_A_SDA | pull-up to VCCB side, every B-side device VOL < 0.45 V | OK for VOL; buffered low vs INA237 VIL = finding 004 | p.4, p.14 |
| 7 | SCLB | I2C_A_SCL | as 6 | OK | p.4 |
| 8 | VCCB, 2.7 to 5.5 V | PI_3V3 | 2.7 to 5.5 V | OK | p.4, p.5 |

Address: BQ25756 0x6B (bq25756.txt p.35); bus A also has 0x10 PAC1954, 0x40 INA237, 0x48 ADS1115 (audit/raw/i2c_map.csv): no collision. OK.

### 3.5 Sheet 07 ladder parts NX138BKVL (nx138bk.txt p.2: pin 1 G, 2 S, 3 D)

All eight FETs (Q110 to Q117) and Q105 match G / S / D as drawn; gate pull-downs present on every gate path with the Pi off (P1 / P2_CHG_EN R429 / R459 2.7 k, ICHG_A_EN R180 2.7 k, CHG_VABS R113 2.2 k; A1 / A2_CHG_EN are driven by U104 / U102). VGS(th) 0.5 / 1.0 / 1.5 V, IDSS 1 uA (p.7): off-state leakage 1 uA into the ICHG node is 0.0 % of the 88 uA ICHG pin current (2.0 V / 22.61 k): OK.

## 4. Hunts

### 4.1 Dawn with no Pi (Pi dead or blank)
- POR every dawn: CHG_BAT decays at night (138 uF, leakage up to 1.1 mA, about 1.4 s worst case; real leakage likely far lower but the FB divider alone bleeds it) [C12]; POR when one supply rises with the other below VOK (p.20). All registers at POR: EN_CHG 1, EN_HIZ 0, EN_MPPT 0, EN_ICHG_PIN 1, EN_ILIM_HIZ_PIN 1, WATCHDOG 40 s, CHG_TMR 12 h (p.39 to p.47).
- CE: 0.046 to 0.067 V with JP102 fitted = enabled [C10]. ILIM_HIZ: resistor only, pin < 3.7 V, no HIZ. TS: fixed 55.95 %, inside VT3..VT2, no JEITA band [C9]. Default mode (no host): watchdog expiry has nothing to reset; the 12 h safety timer is reset by the daily POR (p.26, p.36).
- Gates with the Pi off: P1 / P2_CHG_EN and ICHG_A_EN pulled low, so the ladder sits at 22.61 k = 2.12 / 2.21 / 2.30 A [C3]; CHG_VABS pulled low, so 13.48 V hold [C4]; the dock paths are off; A1 / A2 paths follow U104 / U102 (0 to 45 C window, 2.8 / 42.1 C nominal with B3435 ASSUMED [C9]).
- Result: charging with the Pi dead or blank is safe on hardware alone: at most 2.30 A into one A pack (67 % of 3.45 A), 13.48 V hold, temperature gated. PROVEN on paper, subject to finding 009 (KICHG at 22.61 k is outside the tested points).
- Harvest with the Pi dead: MPPT is off, so the input is held at the 8.96 V floor whenever demand exceeds supply; see finding 005.

### 4.2 Battery disconnected with PV present
- No pack accepting (A packs out of window or absent, docks off): the charger regulates CHG_BAT on its own FB divider, 13.48 / 14.21 V. The only load is 138 uF + FB divider + LM74800 IQ: terminate / restart cycle at ITERM 0.23 A with EN_TERM = 1 (p.23, p.42). The EVM guide asks for 2000 uF when testing without a real battery (bq25756evm_ug.txt line 405, p.9): finding 008.
- Load dump (pack opens at full current): 0.58 mJ from L101 into 138 uF: 14.50 V peak from 14.21 V, under the LM74800 OV trip minimum 16.01 V [C8, C5]. BAT_OVP (102.5 to 105.5 %, p.11) at the top VFB code with absorb is 15.28 V, under 16.01 V: the charger stops first [C5]. OK.
- Shorted Q101 (single fault): the barrier holds CHG_BUS above 16.01 to 16.98 V, but below that the string charges the packs with no current limit: finding 003.

### 4.3 ICHG ladder (sheet 07), Pi off
- R181 6.81 k always in series; R114 15.8 k to GND shorted by Q110 / Q115 (P1_CHG_EN) or Q111 / Q116 (P2_CHG_EN); R179 1.82 k in parallel only when Q112 (A1_CHG_EN) AND Q113 (A2_CHG_EN) AND Q114 / Q117 (ICHG_A_EN) all conduct.
- Pi off: P1 / P2 / ICHG_A_EN low through 2.7 k, so only 22.61 k: 2.21 A typ, 2.30 A max [C3]. The source-follower pairs (Q110 gate via R183 1 M, Q115 gate direct) pull the ladder node only when the line is high. OK.
- Pi on, any dock line high: 6.81 k = 7.05 / 7.34 / 7.64 A, regardless of how many packs accept. Finding 001.

### 4.4 TS / NTC window comparators U102, U104
- Supply CHG_REGN, 1.6 to 6.5 V ROC (tlv7022 p.6): OK while REGN is up; REGN off = outputs low (path off) except the POR release window (finding 011).
- Inputs: VEE-0.1 to VCC+0.2 operating, 7 V abs max (p.5, p.6): worst node 5.4 V with the lead on pack + (D105 / D108 clamp) [C13]. With REGN off and a lead on pack +, inputs are at up to 5.4 V with VCC near 0 V: inside the 7 V abs max (independent of VCC, p.5), outside the operating range, outputs then irrelevant (pull-up also 0 V). OK.
- Output: open drain, wire-OR, 100 k pull-up to REGN, VOL 350 mV max at 3 mA (p.8); sink is 52 uA. OK.
- Hysteresis: 34.3 mV external + 2 to 15 mV internal = about 1 C [C9]. OK.

### 4.5 I2C via U106
- VCCA = CHG_REGN, VCCB = EN = PI_3V3. B side unpowered (Pi off): I/O high impedance, 5.5 V tolerant (tca9517a p.1); no effect on the charger. A side unpowered (REGN off, Pi on): finding 002.
- Address 0x6B, no collision (section 3.4). B-side buffered low vs bus-A VIL: finding 004.

### 4.6 Power-stage stresses (buck, 7.64 A ceiling, worst-case L 8 uH, f 288 kHz for losses / 212 kHz for ripple)
- Inductor: ripple up to 6.17 A p-p at 52 V, peak 10.72 A, rms 7.84 A vs Isat 15.5 A, Irms 10 A; copper loss 1.0 W at max DCR [C6].
- Q101 (HS): 1.68 W at 36 V, 2.14 W at 52 V (conduction + V.I overlap + Qoss); Q102 (LS): 0.91 / 1.13 W; Q104 held on: 0.82 W [C7]. Vds 52 V on a 100 V part in normal service. RthJA 50 C/W on the minimum pad (bsc070n10ls5 p.4) would put Q101 at +107 C over ambient: copper spreading is required; layout BLIND. The designer's board-cooled model (thermal.md line 26: 1.66 / 2.55 W, 97 / 113 C) is in the same range as mine.
- Gate drive through REGN: 0.36 W (36 V) / 0.54 W (52 V) LDO loss, under the 1 W SOA (p.21) [C7].
- Input ripple: 3.73 to 3.82 A rms over 4 polymers on CHG_VIN (2.35 A each at 100 kHz) plus 8 x 2.2 uF X7R: OK on paper [C8]. Output boost ripple 2.95 A rms at the 9 V floor across 2 polymers + 4 X7R on CHG_OUT: OK [C8].

### 4.7 Switching frequency
- R118 133 k = 250 kHz typ, 212 to 288 kHz (Table 6-2 p.22, EC p.12), inside the 200 to 600 kHz ROC (p.7). Eq.3 as extracted from the PDF text is garbled; Table 6-2 used. OK.

## 5. Findings

**B2_charger-001**
Severity: MAJOR
Block/sheet/refs: B2 / sheet 07 / R181, R114, R179, Q110, Q111, Q115, Q116; U101.9
Fact: With either dock line (P1_CHG_EN or P2_CHG_EN) high, the ICHG pin sees 6.81 k: 7.05 / 7.34 / 7.64 A (KICHG 48/50/52, bq25756.txt p.8, eq.4 p.24) [C3]. The ceiling is the charger's total output, not per pack. Wing pack (BatterySpace 266, 6.6 A max charge, state/datasheets/batteryspace_266.md, page-finding only) and LF-H (3.45 A max, FACTS F1). 7.64 A = 116 % of one wing and 221 % of one LF-H [C3]. A charger watchdog expiry (40 s) returns ICHG_REG to 20 A and EN_ICHG_PIN to 1 (p.39, p.44), so a hung Pi with a dock line latched high falls back to the same 7.64 A pin ceiling.
Conclusion: No hardware bounds the current into an individual pack once a dock line is high. One dock with both A packs closed (temperature, full) takes the whole ceiling: over the wing's maximum. An A pack whose path is open in parallel with a dock is bounded only by the PAC1954 loop. The designer states (charger_bq25756.md section 2, D-044) that the Pi holds each path by measurement; a stated reason is not proof, and the hung-Pi window lasts until the Pi's own watchdog drops the GPIO.
Unknown: The pack PCMs' charge over-current trip (wing PCM trips at 90 to 110 A per the vendor page, far above 6.6 A); Pi watchdog timeout (out of block).
Evidence: audit/blocks/B2_charger.txt nets CHG_ICHG / CHG_ICHG_N; calcs C3.
Fix: Size the dock-line leg so the ceiling with one dock line is at or under 80 % of 6.6 A (RICHG >= 52 / 5.28 = 9.85 k total, e.g. R181 and the dock leg re-cut so the dock state is about 10 k), and use the A-pair state only with R179 sized for 2 x 3.45 A shared; or accept explicitly in DECISIONS that per-pack limits are firmware-only.
Bench test: EVM or board, Pi holding P1_CHG_EN high, kill the Pi process (no GPIO release), all A paths off, electronic load as the dock at 13.4 V: measure the steady current after 40 s; expect up to 7.64 A.

**B2_charger-002**
Severity: MAJOR
Block/sheet/refs: B2 / sheets 06, 08, 09 / U106.1 VCCA, R174, R175, U104.8, U102.8, R177, R178 on CHG_REGN
Fact: U106 VCCA and the A-side pull-ups are on CHG_REGN. REGN is off when VAC is absent (night), in HIZ (p.22 line 1477: "disables switching and disables the REGN LDO"), and "before running a full panel sweep, the device momentarily enters HIZ mode" (p.30 line 1936). The TCA9517A datasheet only says the power-up circuit "keeps the output drivers turned off until VCCB is above 2.5V and the VCCA is above 0.8V" (p.16); behaviour when VCCA collapses after power-up with VCCB still up is not stated. "VCCA is only used to provide the 0.3 x VCCA reference to the A-side input comparators and for the power-good-detect circuit" (p.2). U104 / U102 VCC and their output pull-ups are also on REGN.
Conclusion: (a) Certain: the charger is unreachable whenever REGN is off, including during each MPPT sweep; an I2C transaction in flight when REGN drops is corrupted. (b) Certain: A1_CHG_EN / A2_CHG_EN fall with REGN, so both A charge paths and the A-pair ICHG leg drop at every sweep (harmless for charge, but every path reading goes to zero, as the designer notes). (c) UNKNOWN and potentially worse: if the power-good detect does not turn the drivers off on a VCCA collapse, the A side (pulled to a dead REGN, 0 V) reads as low and the B-side driver holds I2C_A_SDA / SCL at the buffered low: bus A, the Pi's bus to PAC1954, INA237 and ADS1115, would hang every dusk and every sweep. The designer's file lists the sweep case as OPEN (RISKS.md line 535, D-089l: "not settled by the datasheet", ADC_EN = 1 rule because "enabling the ADC automatically powers up REGN" in HIZ, p.31 line 2017). That firmware rule covers the sweep only, not dusk.
Unknown: TCA9517A behaviour with VCCB = 3.3 V and VCCA ramping 5 V to 0 V.
Evidence: B2_charger.txt U106 pins 1, 5, 8; bq25756.txt lines 1476 to 1478, 1936, 2017; tca9517a.txt lines 64 to 67, 873 to 880.
Fix: Drive U106 EN from REGN (e.g. a divider CHG_REGN to about 3 V; EN VIH NOT VERIFIED here, read tca9517a p.6 first) instead of PI_3V3, so the repeater is disabled and its B side released whenever REGN is absent; keep ADC_EN = 1 while EN_MPPT = 1.
Bench test: Pi on bus A at 3.3 V, U106 with VCCA on a bench supply: ramp VCCA 5 V to 0 V in 1 ms and 1 s while scoping I2C_A_SDA / SCL; then FORCE_SWEEP on the board with ADC_EN 0 and 1 while scoping CHG_REGN, U106.1 and TP310.

**B2_charger-003**
Severity: MAJOR
Block/sheet/refs: B2 / sheets 05, 06, 10 / Q101, C127, C128, C137, C138, U105, Q109
Fact: A shorted Q101 connects the string (Voc up to 52 V design, Isc 6 A ASSUMED, FACTS F4) to CHG_OUT / CHG_BAT through L101. The four output polymers are 35SVPF39M, 35 V. The barrier opens only above 16.01 to 16.98 V [C5]. The designer accepts this as PLAN exception 20: "the four 35 V output polymers are over their rating until the PV plug is pulled" and RISKS R-017: "the string's Isc (ASSUMED 6 A) flows into the lowest packs (one LF-H up to 174 %)".
Conclusion: One component failure (the most common failure of a buck high side) produces an uncontrolled charge at up to Isc into whichever packs accept, then, when they stop accepting, 52 V on 35 V capacitors with nothing able to cut the string. No hardware on this block stops it; firmware can only alarm.
Unknown: LF-H PCM charge over-current trip; 35SVPF39M failure mode at 150 % voltage.
Evidence: B2_charger.txt C127 / C128 rows (35 V); calcs C5; state/PLAN.md line 65.
Fix: 50 V (or higher) output polymers in the same footprint; and a PV-side disconnect the barrier's OV flag (or a separate comparator) can open.
Bench test: none on a real board (destructive); EVM with Q1 gate tied on through a resistor, PV simulator current-limited to 2 A: confirm U105 opens at 16.0 to 17.0 V and log CHG_OUT.

**B2_charger-004**
Severity: MINOR
Block/sheet/refs: B2 / sheet 06 / U106.6, U106.7; bus-A readers U501 INA237
Fact: The B-side low driven by U106 is 0.45 / 0.52 / 0.60 V (tca9517a.txt line 298, p.7). INA237 VIL max is 0.4 V (ina237.txt EC table line 310). PAC1954 0.8 V, ADS1115 0.3 VDD, Pi 0.8 V: those are fine [C14].
Conclusion: When the charger drives SDA low (ACK, read data), INA237 sees a level above its guaranteed low. INA237 is not the addressed target, so it normally does not need the bit; the risk is a misread START / STOP or data bit inside INA237's state machine while SDA sits in its undefined band.
Unknown: INA237 actual threshold; whether it can false-ACK.
Evidence: calcs C14.
Fix: none required if the bench test passes; otherwise put the charger on its own Pi bus or use a buffer without static offset.
Bench test: 10^5 interleaved BQ read / INA237 read transactions, count NACKs and data errors; scope SDA during BQ read bytes.

**B2_charger-005**
Severity: MINOR
Block/sheet/refs: B2 / sheet 04 / R107, R108, R109; U101 EN_MPPT POR
Fact: With no Pi, EN_MPPT = 0 at POR (p.45) and VAC_DPM POR 4.2 V (p.40), so the input-regulation floor is the ACUV pin at VACUV_DPM: 8.87 / 8.96 / 9.05 V [C1]. The demand at the no-Pi ceiling is about 32.4 W [C2].
Conclusion: The charger is a constant-power load on a current-source panel. Once the string is pulled to the floor (any start with weak light, any cloud), it stays there until the floor power Vfloor x Isc(G) exceeds the demand, i.e. about G > 0.60 with Isc 6 A ASSUMED [C2]. In between it delivers 32 to 83 % of what the string could give (G 0.1 to 0.5). The designer's no_firmware_floor.md model assumes the full available power whenever it exceeds 30 W; it does not model this latch.
Unknown: panel IV curve (no datasheet, FACTS F4).
Evidence: calcs C2; state/calcs/no_firmware_floor.md table.
Fix: accept (no-Pi is a recovery mode) or add the designer's own rejected option (a floor that rises with no Pi).
Bench test: PV simulator (Isc 6 A, Voc 44 V curve) at 30 % irradiance, no host: start, log VAC and IBAT; step irradiance 30 -> 50 -> 70 %.

**B2_charger-006**
Severity: MINOR
Block/sheet/refs: B2 / sheet 04 / R107, R108, R109
Fact: ACOV trip 52.45 V minimum on the reference spread alone, 52.34 V with 0.1 % resistors (designer 4d table); cold Voc design 52 V (FACTS F4): 0.34 to 0.45 V margin [C1]. ACOV release is 50 mV under 1.2 V on the pin (p.8), about 4 % lower.
Conclusion: On the coldest mornings, the string can sit above ACOV and the charger does not start until the cells warm by about 12 C (designer's figure). No damage; a lost cold morning.
Unknown: real panel Voc temperature coefficient.
Evidence: calcs C1.
Fix: accept, or ACOV at about 55 V if the TVS stand-off allows.
Bench test: VAC ramp 50 -> 54 -> 49 V at the board, log PG / charge start.

**B2_charger-007**
Severity: MINOR
Block/sheet/refs: B2 / sheets 04, 05 / U101 pins 18, 28, 29, 30, 32, 33
Fact: VAC, ACP, ACN, SW1, SW2 abs max 85 V (bq25756.txt p.6). The PV clamp on sheet 03 is 87.1 V at its rated pulse current. The designer records U101 at 102.5 % of abs max there and "inside its rating only below about 98 A (25 C) / 77 A (85 C)" of surge (RISKS.md line 534, D-089j), owner acceptance pending.
Conclusion: An abs-max excursion in a large line surge. Rare; designer-tracked.
Unknown: site surge level.
Evidence: RISKS.md line 534.
Fix: accept in DECISIONS, or a lower-clamp TVS (which collides with ACOV, finding 006).
Bench test: none (surge generator).

**B2_charger-008**
Severity: MINOR
Block/sheet/refs: B2 / sheets 06, 10 / C122 to C128, C137, C138
Fact: "When testing without a real battery, connect 2000 uF of capacitance across the input" of the load (bq25756evm_ug.txt line 405, p.9). This board has 138 uF on CHG_BAT [C8] and sits with no accepting pack at every dawn (before U105 and the pack paths close) and whenever every A pack is out of window with the docks off.
Conclusion: The battery-less state is a normal operating state here, and loop stability / terminate-restart behaviour with 138 uF is not shown by the datasheet. The designer lists it as a bench case (dawn_start.md section 5 item 2).
Unknown: loop behaviour into 138 uF.
Evidence: calcs C8.
Fix: none until the bench test; if it rings, add bulk on CHG_BAT.
Bench test: EVM output with 138 uF only and the LM74800 + FET pair, PV ramp at dawn rate, log CHG_BAT for 10 min with EN_TERM 1 and 0.

**B2_charger-009**
Severity: MINOR
Block/sheet/refs: B2 / sheets 06, 07 / R181, R114, R179, R117
Fact: KICHG is specified at RICHG 10 k, 5 k, 3.33 k; KILIM at 5 k, 2.5 k, 1.67 k (bq25756.txt p.8, p.9). Netlist: RICHG 22.61 k / 8.44 k / 6.81 k, RILIM 7.15 k.
Conclusion: The no-Pi ceiling (2.30 A max) that makes the dawn case safe is an extrapolation. Designer acknowledges (D-077).
Unknown: KICHG at 22.61 k.
Evidence: calcs C3, C10.
Fix: bench verify.
Bench test: designer's dawn_start.md section 5 item 8 (each ladder state, measured ICHG, precharge and ITERM).

**B2_charger-010**
Severity: MINOR
Block/sheet/refs: B2 / sheet 05 / L101
Fact: Ripple 3.46 A p-p (45 %) at 36 V typical, up to 6.17 A p-p (81 %) at 52 V with L -20 % and 212 kHz, against TI's 20 to 40 % (p.61) [C6].
Conclusion: Peak 10.72 A stays under Isat 15.5 A; the cost is higher core loss (core loss NOT ON FILE) and more ripple current in the output capacitors. Not a failure on paper.
Unknown: SRP1265A core loss at 250 kHz, 6 A p-p.
Evidence: calcs C6.
Fix: accept or 15 uH in the same body if one exists.
Bench test: thermocouple on L101 at 52 V in, 7.6 A out, 30 min.

**B2_charger-011**
Severity: MINOR
Block/sheet/refs: B2 / sheets 08, 09 / U104, U102, A1_CHG_EN, A2_CHG_EN
Fact: TLV7022 outputs are released (high impedance) by the POR until VCC has been above 1.6 V for 20 us, and while VCC ramps down (p.8, p.15, as quoted on sheet 09 note 6). With the 4.7 ms input filters the designer computes a 5 to 17 ms release at every REGN start.
Conclusion: A cold, hot or unplugged-NTC A pack gets its charge path enabled for milliseconds at every REGN start and stop, which (finding 002) includes every MPPT sweep, up to several times an hour. Energy per event is small; it defeats the "never charge outside 0 to 45 C" claim in a literal sense.
Unknown: REGN decay time.
Evidence: tlv7022.txt lines 1072 to 1075, p.15 ("For the TLV702x, the POR circuit will keep the output high impedance (logical high) while activated", ramping up or down); line 440, p.8 (tON 20 us); sheet 09 note 6 for the 5 to 17 ms figure (designer's, not re-derived).
Fix: hold A1 / A2_CHG_EN low with a REGN-delayed open-drain (or RC on the U304 / U324 EN) so the paths cannot close before the comparators settle.
Bench test: 33 k in J101, scope A1_CHG_EN and U304 gate through 20 REGN cycles.

**B2_charger-012**
Severity: MINOR
Block/sheet/refs: B2 / sheets 08, 09 / J101, J102 (and J402 / J432 in B3)
Fact: Four identical 2-pin JST GH headers on one edge take each other's leads (sheet 09 note 12, "RISKS sheet 09 round 2 item 3, owner").
Conclusion: A swapped NTC lead gates A2 on another pack's temperature with no electrical way to detect it (connector mismatch class).
Unknown: none.
Evidence: sheet 09 note 12.
Fix: keyed or different-pitch headers per pack, or colour-coded and length-limited leads (designer uses tags).
Bench test: plug a 33 k into J101 and 10 k into J102: confirm TP310 low, TP330 high (catches a board-side swap only).

**B2_charger-013**
Severity: NIT
Block/sheet/refs: state/calcs/charger_bq25756.md
Fact: The designer's charger calc of record describes a different circuit from the netlist: section 2 R114 22.6 k alone (netlist 15.8 k + 6.81 k + R179 ladder); section 3 RILIM 2.87 k with 5 mohm (netlist 7.15 k, 2 mohm); section 5 TS on the A1 NTC (netlist fixed 10.0 k / 12.7 k); section 6 window from a 13.54 V ACUV and an IHLP candidate (netlist ACUV 8.1 V, SRP1265A). dawn_start.md step 2 still quotes a 13.54 to 13.67 V floor.
Conclusion: The values in the netlist are right (section 2 of this review), but the file a reviewer is pointed to does not prove them.
Fix: regenerate the calc file from the netlist.
Bench test: none.

**B2_charger-014**
Severity: NIT
Block/sheet/refs: C118, C119, C135, L101, JP101, TP111, sheet 04 note
Fact: C118 / C119 value field "25 V", C135 "10 V", spec field "50 V", MPN CC0603KRX7R9BB104 the same for all; L101 footprint name "SRP1265A-220M" on an -100M part; JP101 note "8.44 A / 0.8" and TP111 "3.03 A / 8.44 A" are old ceilings; sheet 04 note says TS reads the A1 NTC divider, the netlist has a fixed divider.
Conclusion: Text only; the parts are adequate (bootstrap and filter nodes see about 5 V).
Fix: correct the fields.
Bench test: none.

**B2_charger-015**
Severity: NIT
Block/sheet/refs: U101 pins 3 to 6
Fact: INT, STAT1, STAT2, PG unconnected.
Conclusion: With the Pi dead there is no indication of charger state or fault on the board (no LED, no test point on STAT). Bring-up and field diagnosis rely on the Pi.
Fix: TP or LED on STAT1 / PG.
Bench test: none.

**B2_charger-016**
Severity: NIT
Block/sheet/refs: C113 (CVAC), C147 / C148 / C149 / C153
Fact: CVAC minimum 1 uF (p.7); C113 is 1 uF nominal 100 V X7R 1206 at up to 52 V; LM74800 caps 0.1 uF nominal. DC-bias curves not on file (designer RISKS line 334 says the same for the LM74800 caps).
Conclusion: Effective capacitance at 52 V is below nominal by an amount not on file.
Fix: 2.2 uF 100 V for C113.
Bench test: C-V measurement of one C113 at 52 V.

## 6. Coverage

| Error class | Status | Reason |
|---|---|---|
| Wrong pinout | COVERED | U101, U102, U104, U105, U106, Q101 to Q109, Q110 to Q117 checked pin by pin against datasheets (section 3) |
| Wrong footprint / package | PARTIAL | package names match (RRV VQFN-36, DDF, DRR, DGK, PG-TDSON-8, SRP1265A body); land patterns and the U105 RTN pad not inspected (no PCB read) |
| Voltage domain mismatch | COVERED | REGN domain (TS, comparators, I2C A side), PI_3V3 B side, CE from VBAT_SYS; finding 004 |
| Abs-max violation | COVERED | U101 pins in normal service and surge (finding 007), TLV inputs (C13), LM74800 pins, FET Vds; Q101-short case (finding 003) |
| Missing pull-up / down | COVERED | every ladder gate, CHG_VABS, CE, I2C both sides, comparator outputs |
| Wrong power-up default | COVERED | POR register defaults, CE, TS, ILIM, ladder, VABS (section 4.1) |
| Sequencing | PARTIAL | dawn POR and REGN-dependent parts analysed; TCA9517A on VCCA collapse UNKNOWN (finding 002); TLV POR release (finding 011) |
| Back-powering | COVERED | NTC lead on pack + into REGN (C13, 0.59 mA max), I2C B side unpowered (TCA p.1), FBG returns the divider at night |
| Current / thermal overload | PARTIAL | FET, inductor, LDO, barrier FET losses computed [C5 to C7]; junction temperatures need copper (BLIND) |
| Missing protection | COVERED | OV barrier, BAT_OVP ordering, ACOV, NTC fail-safe, Q101 short (finding 003) |
| Power budget overrun | COVERED | REGN 26 mA of 70 mA, LDO 0.54 W of 1 W |
| I2C address collision | COVERED | 0x6B vs 0x10 / 0x40 / 0x48 |
| Connector mirror | PARTIAL | J101 / J102 pin function checked in netlist; pin-1 on the top-entry footprint not inspected (BLIND); cross-plug finding 012 |
| Mechanical mismatch | BLIND | no 3D / height check done (L101 12.5 x 12.5 x 6.5 mm class; designer's 8 mm limit not re-checked) |
| Missing test access | COVERED | TP105 to TP118, TP115, TP310 / TP330; STAT / PG not brought out (finding 015) |

Bench tests for BLIND / PARTIAL items:
1. Footprints: overlay U101 RRV, U105 DRR (RTN pad isolated from GND copper), Q101 to Q104 on the Gerbers against the datasheet land patterns; ohm-meter U105 pad 13 to GND on a bare board: must be open.
2. Thermal: board at 45 C ambient in the closed box, 52 V in, 7.6 A out, 30 min: thermocouples on Q101, Q102, L101, Q108 / Q109, U101.
3. Connector: J101 pin 1 to R141 continuity on the bare board; mate a GHR-02V lead and check orientation.
4. Sequencing: finding 002 and 011 bench tests.

## 7. Where I disagree with the designer's calcs (read after section 2 to 6 were drafted)

1. no_firmware_floor.md assumes the charger takes all the available power whenever it exceeds the 30 W demand. With MPPT off the input-voltage loop latches at the 8.96 V floor until floor power exceeds demand (about 60 % sun) [C2]. Finding 005.
2. charger_bq25756.md section 2 and 7 judge pack safety on a single 22.6 k resistor. The netlist adds a 6.81 k dock state whose ceiling (7.64 A) is above one wing pack's 6.6 A maximum. The file's "bound: all into one pack" method, applied to the dock state, fails. Finding 001.
3. charger_bq25756.md sections 3, 5, 6 and dawn_start.md step 2 are stale against the netlist (finding 013). Numerically I agree with the netlist values: ILIM 6.99 A, ACUV 8.15 V, floor 8.96 V, ACOV 53.15 V, hold 13.476 V, absorb 14.205 V, LM74800 trip 16.01 to 16.98 V (designer 15.98 to 17.01 V with resistor tolerance), release minimum 14.62 V (designer 14.59 V).
4. Q101 losses: designer 1.66 / 2.55 W at 36 V (thermal.md line 26); mine 1.68 W at 36 V, 2.14 W at 52 V. No disagreement on magnitude; the designer's table has no 52 V row for the high side at the Pi ceiling.
5. Inductor peak: designer 10.30 A (53.45 V, 212 kHz); mine 10.72 A (52 V, L -20 %, 212 kHz). Mine includes the -20 % L tolerance; both are under Isat 15.5 A.
6. dawn_start.md: agree that every dawn is a POR and that the no-Pi charge is pin-bounded. Disagree that the terminate / restart cycle is "benign on paper": no datasheet statement covers the converter into 138 uF with no battery, and TI's own EVM guide asks for 2000 uF (finding 008).
7. The designer's REGN / MPPT-sweep item (RISKS line 535) covers the sweep with an ADC_EN rule; it does not cover the TCA9517A on a VCCA collapse at dusk (finding 002).

## 8. Counts

BLOCKER 0, MAJOR 3, MINOR 9, NIT 4.
