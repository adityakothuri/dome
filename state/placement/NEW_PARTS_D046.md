# New, changed and removed parts of D-046 to D-060 (4 Dec 2026), for the placement / floorplan session

Netlist: `state/intent_netlist.yaml` as of the D-046..D-060 commits. Sizes are package bodies + courtyard from the KiCad footprint named in
`state/LIBRARY_V7.md` (or the BOM part already in use); areas are courtyard estimates, not checked by the floorplan tools. Nothing here was
placed: the floorplan (V17) and its checker are the next session's job.

## Removed (free their space)
| Ref | Was | Block / module |
|---|---|---|
| C503, C504, C505, C506 | 10 uF 1206 bank bulk | B03 bar (`b03_bar_v7`) |
| R316, R336 | A charge-diode EN feeds from CHG_BUS, 0402 | B03 A iso cells |

## Changed footprint or part (same ref)
| Ref | Now | Footprint change | Note |
|---|---|---|---|
| U304, U324 | LM74800QDRRRQ1 (was LM74700 SOT-23-6) | `dome-a-local:TI_DRR0012E_WSON-12_3x3mm...` (as U407), exposed pad FLOATING, no vias, no GND pour under it | A1 / A2 charge path controller; must sit at Q307 / Q308 (Q327 / Q328) like U407 at Q405 / Q408 (lm7480.md section 7 layout order) |
| C308, C328 | 0.1 uF GCJ 0603 soft, CAP to VS | same 0603 | close to U304 / U324 pin 11 / 10, away from the FETs' heat (p.35) |
| C309, C329, C413, C443 | 0.22 uF GCJ 0603 soft | same 0603 | pack nodes, unchanged position |
| C113 | GCJ31CR72A105KA01L 1 uF 100 V | 0805 -> **1206** | PV_POS at U101 pins 32 / 33 |
| C1010 | GCJ188R71H104KA12D | 0402 -> **0603** | directly across TPS56837 pins 8 / 9 |
| U501 | INA237AIDGSR | same TSSOP-10 / VSSOP-10 land | pin-for-pin |
| R162, R163 values | 19.6 k 0.1 % | 0603 | see below |

## Added
| Ref | Part | Footprint, body | Net / block | Place next to | Area (mm2) |
|---|---|---|---|---|---|
| U105 | LM74800QDRRRQ1 (OV barrier) | WSON-12 3 x 3, pad FLOATING | B01, between CHG_LINK and CHG_BUS | between JP101 and the CHG_BUS feed; DGATE / A / C close to Q108, HGATE / OUT close to Q109 | 16 |
| Q108, Q109 | BSC070N10LS5ATMA1 | PG-TDSON-8 5.15 x 6.1 (as Q101) | Q108: S CHG_LINK, D CHG_OVP_MID; Q109: D CHG_OVP_MID, S CHG_BUS | in line in the charger output path after JP101; 8.5 A copper; 0.68 W each worst case (thermal spacing, lid pad if possible) | 2 x 40 |
| C147 | 0.1 uF 50 V GCJ 0603 | 0603 | U105 CAP - VS | U105 pins 11 / 10 | 4 |
| C148, C149 | 0.1 uF 100 V GCJ 0603 | 0603 | VS - GND, CHG_LINK - GND | U105 pin 10 / pin 2 | 2 x 4 |
| C153 | 0.1 uF 50 V GCJ 0603 | 0603 | CHG_BUS - GND | U105 pin 9 / Q109 source | 4 |
| R164, R165, R173 | 124 k 0.1 %, 10.0 k 0.1 %, 100 k | 0603 | OV ladder SW-OV-GND; EN from VS | U105 pins 4 / 5 / 6; keep the OV node short and away from CHG_SW1 | 3 x 3 |
| TP115, TP116 | test pads | 1.0 mm pad | U105 EN; CHG_LINK | beside U105 | 2 x 2 |
| Q110, Q111 | NX138BKVL | SOT-23 (TO-236AB) | gate P1_CHG_EN / P2_CHG_EN, drain via R162 / R163 to the ICHG node | at U101 pin 9 (ICHG), with R114: ICHG ground return short to the IC ground (layout priority 8, p.71). The two dock lines must reach the charger: give them a lane from the B04 / J1001 side | 2 x 9 |
| R162, R163 | 19.6 k 0.1 % TNPW | 0603 | ICHG legs | at U101 pin 9 | 2 x 3 |
| U104 | TLV7022DDFR (A1 window comparator) | SOT-23-8 (TSOT) | B01 TS circuit, REGN-supplied | next to U102 and the threshold string R146..R148 (shared taps) | 10 |
| C150, C151, C152 | 100 nF 0402 | 0402 | U104 inputs / VCC | U104 pins 2, 5, 8 | 3 x 2 |
| R166, R167, R176 | 47 k | 0603 | U104 inputs | U104 | 3 x 3 |
| R168, R169 (and R156, R157 now 6.8 M) | 6.8 M | 0603 | feedback from the A1 / A2 enable nodes | U104 / U102 | 2 x 3 |
| R177, R178 | 100 k AF | 0603 | REGN to A1_CHG_EN / A2_CHG_EN | at U104 / U102 outputs | 2 x 3 |
| R171, R172 | 10.0 k / 12.7 k | 0603 | TS pin fixed divider | at U101 pin 8 | 2 x 3 |
| U106 | TCA9517ADGKR (charger I2C buffer) | VSSOP-8 3 x 3 (`Package_SO:VSSOP-8_3x3mm_P0.65mm`) | A side CHG_SCL / CHG_SDA, B side bus A | at U101 pins 1 / 2, on the bus-A lane toward J1001 | 12 |
| C154, C155 | 100 nF 0402 | 0402 | U106 VCCA (REGN), VCCB (PI_3V3) | U106 pins 1, 8 | 2 x 2 |
| R174, R175 | 10 k 0402 | 0402 | CHG_SCL / CHG_SDA pull-ups to REGN | U106 A side | 2 x 2 |
| Q308, Q328 | NTMFS5C670NLT1G (A-path HGATE FETs) | DFN5 5 x 6 (as Q307) | drain A1_DC_MID / A2_DC_MID, source PK_A1 / PK_A2 | **in series after Q307 / Q327 in the A iso cells**: this changes the A cell row (critic overnight_5 C1 already says the row has no slack) | 2 x 40 |
| C312, C332 | 0.1 uF GCJ 0603 | 0603 | A1_DC_MID / A2_DC_MID to GND | U304 / U324 pin 10 | 2 x 4 |
| D204 | 5.0SMDJ54CA (second PV TVS) | SMC (as D201) | PV_POS - PV_NEG | beside D201 at J201, equal copper to both | 45 |
| R1212 | 1.30 k | 0603 | SL_IMON to GND | at ADS1115 AIN2 / C1204 | 3 |

New nets that leave a block (need lanes): A1_CHG_EN, A2_CHG_EN (B01 comparators -> B03 U304 / U324 pin 6, low current); P1_CHG_EN, P2_CHG_EN now
also go to Q110 / Q111 in B01 (dock lines, from J1001); CHG_SCL / CHG_SDA stay inside B01; bus A reaches U106 instead of U101.
Total added courtyard about 430 mm2; removed about 60 mm2 (C503..C506, R316, R336).

## Layout rules added by these decisions (for the DRC net classes)
- **PV clearance (critic overnight_5 M4, D-054):** PV_POS, CHG_VIN, CHG_SW1, PV_CONN_P, PV_NEG, CHG_ACP, CHG_ACN, CHG_VIN_DAMP, CHG_SNB1, CHG_HIDRV1,
  CHG_BTST1, CHG_BTST1_C, CHG_Q101_G: **1.0 mm** to any other net on outer layers (IPC-9592 0.1 + 0.01 x V mm = 0.97 mm at 87.1 V and 1.02 mm at
  92.3 V, as quoted by the critic from smps.us; IPC-2221B table not on file). This is stricter than mega prompt 5.6's 0.5 mm, which assumed ~50 V.
  Logged in overnight/STATE.md as a rule addition for Adi.
- CHG_LINK / CHG_OVP_MID: in a shorted-Q101 fault they sit at the string voltage (52 V cold): 0.6 mm to other nets.
- U105 / U304 / U324 / U407 / U437 RTN pads: no copper of any net under them except their own island, no vias.
