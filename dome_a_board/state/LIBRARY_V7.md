# Library V7: every part of `state/intent/` -> symbol, footprint, audit status

Generated 2026-12-03 by `scripts/library_v7.py` from `state/intent/B*.yaml` (read only; the netlist agent owns them).
Every symbol and footprint in the table was checked by the script to EXIST in the project tables or in KiCad 10's
standard libraries; `kicad-cli fp export svg` / `sym export svg` load every project library file without error (3 Dec).
Audit detail (pad by pad against the maker drawing, with document and page) is in `state/footprints.md` sections 1 and 2.
`*` = DNP. Refs the netlist agent cuts in V7 (U601, Q601, Q602, U103, PCA9306 U1003, SHT40 U1501, Q106, R115, R116) are marked "cut in V7" and not audited; refs already removed from the intent when this ran do not appear at all.

**LM74800** (LCSC C7216630 LM74800MDRRR or C3215600 LM74800QDRRRQ1; the netlist agent is adding it, the table shows the refs present when this ran):
symbol `dome-a-local:LM74800_DRR`, footprint `dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm`, drawn + audited 3 Dec
(lm7480-q1.pdf p.3, p.43 to p.45; lm7480.pdf p.3, p.40 to p.42, same drawing). Set Value / MPN / LCSC per instance. Pad 13 RTN floating.

404 intent refs, 65 rows. Rows with a MISSING symbol or footprint: 0 (plus any row whose status starts with MISSING).

| Ref(s) | MPN | LCSC | Symbol | Footprint | Audit status |
|---|---|---|---|---|---|
| U101 | BQ25756RRVR | C19272232 | `copper-lcsc:BQ25756RRVR_C19272232` | `copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1` | audited 30 Nov, state/footprints.md A (bq25756.pdf p.80, p.81) |
| Q101 Q102 Q103 Q104 Q108 Q109 Q201 | BSC070N10LS5ATMA1 | C3278731 | `copper-lcsc:BSC070N10LS5ATMA1_C3278731` | `dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm` | audited 30 Nov, state/footprints.md 2 (bsc070n10ls5.pdf p.11) |
| L101 | SRP1265A-100M | C840531 | `Device:L` | `copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M` | audited 30 Nov, state/footprints.md 2 (srp1265a.pdf p.1) |
| Q105 Q110 Q111 Q1701 | NX138BKVL | C551589 | `Transistor_FET:Q_NMOS_GSD` | `copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR` | audited 30 Nov, state/footprints.md A (nx138bk ds p.12) |
| D101 D102 | PMEG10010ELRX | C179426 | `Device:D_Schottky` | `Diode_SMD:Nexperia_CFP3_SOD-123W` | audited 30 Nov, state/footprints.md 2 (pmeg10010elr.pdf p.10) |
| D103* D104* D107 | FSV12100V | C895434 | `Device:D_Schottky_AAK` | `Package_TO_SOT_SMD:TO-277A` | audited 30 Nov, state/footprints.md 2 (fsv12100v.pdf p.4) |
| J101 J102 J402 J432 | BM02B-GHS-TBT | C161690 | `Connector_Generic_MountingPin:Conn_01x02_MountingPin` | `Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical` | audited 30 Nov, state/footprints.md B (jst_gh.pdf p.2) |
| JP101 JP103* JP104* JP302* JP322* R501 JP401* JP431* JP1002 JP1201 | CSS2H-2512R-1L00F | C4175647 | `Device:R` | `dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin` | audited 30 Nov, state/footprints.md 2 (css2h-2512.pdf p.2) |
| R101 R102 | WSL25125L000FEA | C844900 | `Device:R` | `dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069` | audited 30 Nov, state/footprints.md 2 (wsl.pdf p.2) |
| R103 R104 R105 R106 R108 R109 R161 R111 R112 R113 R114 R162 R163 R117 R118 R119 R120 R171 R172 R140* JP102 R142 R159 R122 R127 R129 R130 R131 R132 R133 R134 R137 R138 R143 R144 R145 R154 R146 R147 R148 R150 R155 R158 R156 R157 R151* R178 R166 R167 R176 R168 R169 R177 R164 R165 R173 R202 R502 R503 R430 R416 R417 R418 R419 R460 R446 R447 R448 R449 R1002 R1003 R1204 R1205 R1206 R1207 R1208 R1212 R1211 R1201 R1202 R1203 R1404 R1701 R1702 | TNPW060310R0BEEA | C136968 C144081 C144085 C144087 C144090 C144107 C144108 C183030 C1870059 C2075328 C2079053 C2100515 C21189 C22767 C22859 C22866 C22870 C22894 C22911 C22935 C22959 C22970 C23000 C23056 C23076 C23125 C23162 C23182 C23213 C31850 C326723 C326727 C33619 C4177 C5581611 C705763 C723587 C728587 C844675 C844890 C855814 C861097 C861325 C95204 | `Device:R` | `Resistor_SMD:R_0603_1608Metric` | standard KiCad (value only, generic 0603) |
| R107 R141 R135* R136* R139* R149 R201 R420 R450 R1229* | RT1206BRD071ML | C309662 C3960492 C705049 C855138 | `Device:R` | `Resistor_SMD:R_1206_3216Metric` | standard KiCad (value only, generic 1206) |
| R110 R128 | ARG05BTC2493 | C17477 C515724 | `Device:R` | `Resistor_SMD:R_0805_2012Metric` | standard KiCad (value only, generic 0805) |
| D105* D108* | BZT52C5V1 | C19077401 | `Device:D_Zener` | `Diode_SMD:D_SOD-123` | standard KiCad; NOT audited for this part: no BZT52C5V1 datasheet in refs/ (bzt52c_*.pdf cover the series; maker not chosen, critic L3) |
| D106* D109* D1202 | BAT54HT1G | C21107 | `Device:D_Schottky` | `dome-a-local:D_SOD-323_onsemi_477-02` | audited 3 Dec, drawn, state/footprints.md 2 (bat54ht1g.pdf p.4) |
| C101 C102 C103 C104 C105 C106 C107 | 100SXV15M | C542593 | `Device:C_Polarized` | `copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD` | audited 30 Nov, state/footprints.md C (100SXV sheet p.1) |
| C108 C109 C110 C111 C1209 | HMK325C7475KN-TE | C697607 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | standard KiCad, body checked 30 Nov, state/footprints.md C (hmk325c7475kn.pdf p.1, p.2) |
| C112 C114 C126 C148 C149 | GCJ188R72A104KA01D | C161117 | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | standard KiCad (generic 0603) |
| C113 | GCJ31CR72A105KA01L | C354362 | `Device:C` | `Capacitor_SMD:C_1206_3216Metric` | standard KiCad (value only, generic 1206) |
| C115 C116 C117 C118 C119 C129 C130 C131 C132* C133* C134 C135 C306 C307 C326 C327 C501 C410 C411 C440 C441 C1018 C1013 | CL10B474KO8NNNC | C105526 C14663 C15725 C29936 C77572 | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | standard KiCad (value only, generic 0603) |
| C120 C121 C1402 | CL21B475KAFNNNE | C95841 C98195 | `Device:C` | `Capacitor_SMD:C_0805_2012Metric` | standard KiCad (value only, generic 0805) |
| C122 C123 C124 C125 C1007 C1008 C1009 C1015 C1016 | CL31B106KBHNNNE | C89632 | `Device:C` | `Capacitor_SMD:C_1206_3216Metric` | standard KiCad, body checked 30 Nov, state/footprints.md C |
| C127 C137 C128 C138 | 35SVPF39M | C189474 | `Device:C_Polarized` | `Capacitor_SMD:CP_Elec_8x6.9` | audited 30 Nov, state/footprints.md C (E7 terminals, SXV sheet p.1) |
| C136* | GCJ32DR72A225KA01L | C388903 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | standard KiCad (generic 1210) |
| TP101 TP102 TP103 TP104 TP105 TP106 TP107 TP108 TP109 TP110 TP113 TP114 TP115 TP116 TP201 TP202 TP308 TP309 TP310 TP307 TP328 TP329 TP330 TP327 TP302 TP305 TP501 TP401 TP405 TP406 TP407 TP404 TP431 TP435 TP436 TP437 TP434 TP1004 TP1002 TP1003 TP1005 TP1201 TP1203 TP1204 TP1205 TP1401 TP1402 TP1403 |  |  | `Connector:TestPoint` | `TestPoint:TestPoint_Pad_D1.5mm` | standard KiCad (no maker part) |
| TP111 TP112 TP203 TP1001 TP1202 |  |  | `Connector_Generic:Conn_01x02` | `TestPoint:TestPoint_2Pads_Pitch5.08mm_Drill1.3mm` | standard KiCad (no maker part; load-pad copper sized at layout) |
| C144 C145 C142 C143 C139 C152 C150 C151 C154 C155 C502 C507 C409 C439 C469 C1001 C1011 C1012 C1017 C1006 C1204 C1401 C1404 | CL05B104KO5NNNC | C107020 C15195 C1525 C307331 C86286 | `Device:C` | `Capacitor_SMD:C_0402_1005Metric` | standard KiCad (value only, generic 0402) |
| U102 U104 | TLV7022DDFR | C2862588 | `copper-lcsc:TLV7022DDFR_C2862588` | `copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR` | audited 30 Nov, state/footprints.md E |
| U105 U304 U324 U407 U437 | LM74800QDRRRQ1 | C3215600 | `dome-a-local:LM74800_DRR` | `dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm` | drawn + audited 3 Dec, state/footprints.md 2 (lm7480-q1.pdf p.3, p.43 to p.45) |
| C147 C153 C308 C312 C310 C311 C328 C332 C330 C331 C412 C416 C414 C415 C442 C446 C444 C445 C1010 C1202 C1203 | GCJ188R71H104KA12D | C161115 | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | standard KiCad (generic 0603) |
| U106 | TCA9517ADGKR | C201698 | `Logic_LevelTranslator:TCA9517ADGK` | `Package_SO:VSSOP-8_3x3mm_P0.65mm` | D-051: tca9517a.txt Table 4-1 p.4 (DGK VSSOP-8); footprint audit owed |
| R174 R175 R314 R315 R334 R335 R421 R422 R429 R451 R452 R459 R1001 R1020 R1004 R1005 R1006 R1007 R1023 R1022 R1008 R1401 R1402 R1703 | 0402WGF1002TCE | C11550 C144043 C17168 C19709 C2077241 C25741 C25744 C25879 C25900 C2599068 C26982 C270654 C62742 C6463123 | `Device:R` | `Resistor_SMD:R_0402_1005Metric` | standard KiCad (value only, generic 0402) |
| J201 | Molex 39-30-1060 | HAND-FIT: no JLC listing (43045-2001 / 43045-2000 / 39-30-1060 searched, live JLC lookup 3 Dec 2026); hand-fitted or consigned, as J301 / J401 | `Connector_Generic:Conn_02x03_Top_Bottom` | `Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal` | audited 3 Dec, state/footprints.md 2 (molex_sd-5569-002 p.1) |
| F201 | 0451010.MRL | C44479 | `Device:Fuse` | `Fuse:Fuse_Littelfuse-NANO2-451_453` | audited 30 Nov, state/footprints.md 2 (littelfuse_451_453.pdf p.4) |
| D201 D204 | 5.0SMDJ54CA/TR13 | C522701 | `Device:D_TVS` | `Diode_SMD:D_SMC` | audited 30 Nov, state/footprints.md D (5.0smdj_brightking.pdf p.2, body only) |
| D202 | BZT52C12 | C43491 | `Device:D_Zener` | `Diode_SMD:D_SOD-123` | audited 30 Nov, state/footprints.md D |
| D203 D402 D432 | BAS21,215 | C8661 | `Diode:BAS21` | `Package_TO_SOT_SMD:SOT-23` | audited 30 Nov, state/footprints.md D |
| J301 J321 | Molex 39-30-1040 | C293510 | `Connector_Generic:Conn_02x02_Top_Bottom` | `copper-lcsc:CONN-TH_39301040` | audited 30 Nov + re-checked 3 Dec, state/footprints.md 2 (molex_sd-5569-002 p.1) |
| F301 F321 F401 F431 | Littelfuse 0891010.NXS in Keystone 3557-2 holder | C3661987 | `Device:Fuse` | `dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini` | audited 30 Nov + re-checked 3 Dec, state/footprints.md 2 (keystone_3568.pdf p.1); open points |
| D306 D326 D301 D401 D431 D1204 | SMDJ16A | C310106 | `Device:D_Zener` | `Diode_SMD:D_SMC` | audited 30 Nov, state/footprints.md D (body; no maker land pattern) |
| Q305 Q306 Q307 Q308 Q325 Q326 Q327 Q328 Q403 Q404 Q405 Q408 Q433 Q434 Q435 Q438 | NTMFS5C670NLT1G | C179626 | `copper-lcsc:NTMFS5C670NLT1G_C179626` | `copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL` | audited 30 Nov, state/footprints.md A (onsemi 488AA p.6) |
| U302 U303 U322 U323 U405 U406 U435 U436 U1002 | LM74700QDBVRQ1 | C2941042 | `Power_Management:LM74700` | `Package_TO_SOT_SMD:SOT-23-6` | audited 30 Nov, state/footprints.md A (lm74700-q1.pdf p.3, p.34) |
| C309 C329 C413 C443 | GCJ188R71H224KA01D | C354388 | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | standard KiCad (generic 0603) |
| U501 | INA237AIDGSR | C2864837 | `Sensor_Energy:INA237` | `Package_SO:TSSOP-10_3x3mm_P0.5mm` | D-060: pin-for-pin INA228 (ina237.md section 2, p.3): same land as U501 before; footprint audit owed |
| R317 R337 R423 R453 | WSLP25125L000FEA | C844913 | `Device:R` | `Resistor_SMD:R_2512_6332Metric` | standard KiCad (value only, generic 2512) |
| U502 | PAC1954T-E/4MX | C3687526 | `Sensor_Energy:PAC1954x-x4MX` | `Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm` | D-044 (critic overnight_4 M2): symbol pins 1..17 = Table 3-1 p.17; VQFN 3x3, 0.5 mm, EP 1.10 (pac195x p.84) |
| J401 J431 | Molex 39-30-1020 | C240832 | `Connector_Generic:Conn_01x02` | `Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal` | audited 3 Dec, state/footprints.md 2 (molex_sd-5569-002 p.1) |
| U465 | ADS1115IDGSR | C37593 | `Analog_ADC:ADS1115IDGS` | `Package_SO:TSSOP-10_3x3mm_P0.5mm` | audited 30 Nov, state/footprints.md E |
| U1001 | TPS56837RPAR | C22428366 | `copper-lcsc:TPS56837RPAR_C22428366` | `copper-lcsc:VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR` | audited 30 Nov, state/footprints.md A (tps56837 p.32) |
| L1001 | MWSA1004S-3R3MT | C408483 | `Device:L` | `dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm` | audited 30 Nov, state/footprints.md 2 (mwsa1004s.pdf p.2) |
| C1002 C1003 C1004 C1005 | GRM32ER71E226KE15L | C21397 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | standard KiCad, body checked 30 Nov, state/footprints.md C |
| JP1001 | PZ254V-11-02P | C492401 | `Jumper:Jumper_2_Open` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | standard KiCad (generic 2.54 header; MPN not chosen) |
| Q1001 | BSC014N04LS | C2760081 | `copper-lcsc:BSC014N04LS_C2760081` | `copper-lcsc:TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-EP` | audited 30 Nov, state/footprints.md A (bsc014n04ls.pdf p.11) |
| J1001 | Molex 43045-2001 | HAND-FIT: no JLC listing (43045-2001 / 43045-2000 / 39-30-1060 searched, live JLC lookup 3 Dec 2026); hand-fitted or consigned, as J301 / J401 | `Connector_Generic:Conn_02x10_Top_Bottom` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal` | audited 3 Dec, state/footprints.md 2 (molex_sd-43045_microfit_ra_header.pdf p.1) |
| U1201 | BTG7016A-1EPW | C22394341 | `dome-a-local:BTG7016A-1EPW` | `dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias` | drawn + audited 3 Dec, state/footprints.md 2 (btg7016a-1epw.pdf p.7, p.8, p.79, p.80, p.13) |
| C1201 | GCJ188R71H223KA01D | C161116 | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | standard KiCad (generic 0603) |
| D1201 | SS54 | C22452 | `Device:D_Schottky` | `Diode_SMD:D_SMA` | audited 3 Dec, state/footprints.md 2 (ss54_mdd.pdf p.1, body; no maker land pattern) |
| C1211* | value-only 1210 capacitor |  | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | standard KiCad (value only, generic 1210) |
| J1201 | JST B2PS-VH | C158007 | `Connector_Generic:Conn_01x02` | `Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal` | audited 3 Dec, state/footprints.md 2 (jst_vh.pdf p.3, p.4) |
| U1401 | TPS2553DBVR | C55266 | `copper-lcsc:TPS2553DBVR_C55266` | `copper-lcsc:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR` | audited 30 Nov, state/footprints.md A (tps2553 p.37) |
| C1403 | 10TPB150ML | C347536 | `Device:C_Polarized` | `Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D` | audited 3 Dec, state/footprints.md 2 (10tpb150ml.pdf p.1, terminals; no maker land pattern) |
| D1401 | USBLC6-2SC6 | C7519 | `Power_Protection:USBLC6-2SC6` | `Package_TO_SOT_SMD:SOT-23-6` | audited 30 Nov, state/footprints.md D |
| J1401 | BM05B-GHS-TBT | C189891 | `Connector_Generic_MountingPin:Conn_01x05_MountingPin` | `Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical` | audited 30 Nov, state/footprints.md B (jst_gh.pdf p.2) |
| J1402 | BM07B-GHS-TBT | C5305068 | `Connector_Generic_MountingPin:Conn_01x07_MountingPin` | `Connector_JST:JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical` | audited 30 Nov, state/footprints.md B (jst_gh.pdf p.2) |
| J1701 | BM06B-GHS-TBT | C189892 | `Connector_Generic_MountingPin:Conn_01x06_MountingPin` | `Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical` | audited 30 Nov, state/footprints.md B (jst_gh.pdf p.2) |
| D1701 D1702 D1703 D1704 | PESD5V0S1BL,315 | C84374 | `Device:D_TVS` | `Diode_SMD:D_SOD-882` | audited 30 Nov, state/footprints.md 2 (pesd5v0s1bl.pdf p.8) |
