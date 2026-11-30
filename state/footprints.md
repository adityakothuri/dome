# Footprint and symbol library audit (dome-a-core)

Written 2026-11-30 by the library preparation worker. Scope: every unique part of `state/intent/B*.yaml` (553 components).
Nothing was added to the schematic or the board. No part was bought or ordered.

- KiCad project: `kicad/dome-a-core/dome-a-core.kicad_pro` (created 28 Nov, 4-layer JLC template, untouched here).
- Project library (written by Copper `parts_import`, 60 LCSC numbers asked, 59 imported, 1 refused):
  symbols `kicad/dome-a-core/libs/copper-lcsc.kicad_sym`, footprints `kicad/dome-a-core/libs/copper-lcsc.pretty/` (38 footprints),
  3D models `kicad/dome-a-core/libs/copper-lcsc.3dshapes/`; tables `kicad/dome-a-core/sym-lib-table`, `fp-lib-table` (nickname `copper-lcsc`).
- "Source": **imported** = converted from the LCSC / EasyEDA drawing into the project library; **KiCad standard** = footprint from
  KiCad 10's own library (Copper chose it, or named here by hand); **to draw** = no usable footprint exists yet.
- How each footprint was checked: the `.kicad_mod` was parsed (pad number, position, size, drill, courtyard, fab outline) and compared
  with section 1 of the part's file in `state/datasheets/`, and with the rendered datasheet page where the land pattern is only a drawing.
  Page numbers are datasheet PDF pages in `refs/datasheets/`.
- Verdict: **PASS** = usable as it is (small deviations are listed in the reason); **FAIL** = change or replace before use (section 2 says how);
  **NOT CHECKED** = no datasheet drawing in the repo, or no part chosen.
- Symbol check: the pin numbers and names of every IC symbol were compared with the pin table of its datasheet file by script
  (number by number); differences are only spelling (`INT#` for "INT (active low)") unless the reason says otherwise.
- Courtyard = bounding box of F.CrtYd in the footprint, in the footprint's own orientation (x by y). Body = datasheet maximum unless stated.


Counts so far: 71 rows. Source: KiCad standard 31, imported 39, to draw 1. Verdict: FAIL 11, NOT CHECKED 2, PASS 58.


## 1. Parts table


### A. Power ICs and FETs

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| BQ25756RRVR | C19272232 | U101 | `copper-lcsc:BQ25756RRVR_C19272232` | `copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1` | imported | **PASS** | 37 pads, 10 + 8 + 10 + 8, pitch 0.5, pin 1 on a 10-pin side, counter-clockwise (ds p.3, p.80). Pads 0.30 x 0.70 (ds land 0.25 x 0.60, p.81), rows 5.0 / 6.0 centre to centre (ds 4.8 / 5.8): toe 0.15 longer. EP pad 37 = 4.5 x 3.5 (ds land 4.6 x 3.6; package pad 4.5 to 4.7 x 3.5 to 3.7): at the package minimum. No thermal vias in the footprint (ds p.81 shows 16). Symbol 37 pins, all match | 5.1 x 6.1 x 1.0 | 7.20 x 6.20 |
| LM5123QRGRRQ1 | C3188675 | U1202 | `copper-lcsc:LM5123QRGRRQ1_C3188675` | `copper-lcsc:VQFN-20_L3.5-W3.5-P0.50-BL-EP2.1` | imported | **PASS** | 21 pads, 5 per side, pitch 0.5, counter-clockwise. Pads 0.28 x 0.80 (ds 0.24 x 0.60, p.46), rows 3.5 centre to centre. EP pad 21 = 2.05 x 2.05 (ds 2.05, p.46). Symbol names pad 21 "GND" (ds: EP, to the analog ground plane, p.5). No thermal vias | 3.65 x 3.65 x 1.0 | 4.82 x 4.82 |
| LM74910QRGERQ1 | C22427891 | U1201 | `copper-lcsc:LM74910QRGERQ1_C22427891` | `copper-lcsc:VQFN-24_L4.0-W4.0-P0.50-BL-EP2.1` | imported | **PASS** | 25 pads, 6 per side, pitch 0.5. Pads 0.30 x 0.60 at 3.79 row spacing (ds 0.25 x 0.60 at 3.8, p.49). EP pad 25 = 2.1 x 2.1 (ds 2.1, p.49). Pad 25 is RTN: solder to an isolated island with NO net (ds p.4), symbol pin 25 "RTN" is there for that | 4.1 x 4.1 x 1.0 | 4.90 x 4.90 |
| TPS56837RPAR | C22428366 | U1001 | `copper-lcsc:TPS56837RPAR_C22428366` | `copper-lcsc:VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR` | imported | **PASS** | HotRod pattern, not a generic QFN-10: every pad compared with the rendered land pattern RPA0010A (p.32): pins 1 to 4 0.25 x 0.60 at 0.5 pitch 1.4 from centre; 5, 7, 10 at 0.93 / 0.87 off centre; pin 6 0.25 x 1.8 (ds 1.7); pin 9 0.4 x 2.1; pin 8 bar + 3 fingers. All within 0.1 mm. Anchor is 0.06 mm off the package centre. No exposed pad (ds p.3). Symbol 10 pins match | 3.1 x 3.1 x 1.0 | 4.00 x 4.01 |
| LM74502DDFR | C3236215 | U301 U401 U431 U601 | `copper-lcsc:LM74502DDFR_C3236215` | `copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BL` | imported | **PASS** | 8 pads, pitch 0.65, 4 + 4, counter-clockwise. Pads 0.45 x 0.90 at 2.52 row spacing (TI DDF0008A land 0.45 x 1.05 at 2.6, lm74700-q1.pdf p.31; lm74502.pdf p.28): 0.11 less toe. Symbol 8 pins match | 2.9 x 2.8 x 1.1 | 3.42 x 3.92 |
| LM5163DDAR | C2873264 | U701 | `copper-lcsc:LM5163DDAR_C2873264` | `copper-lcsc:ESOP-8_L4.9-W3.9-P1.27-LS6.0-BL-EP2.6` | imported | **FAIL** | Exposed pad land is smaller than the package pad. Use KiCad `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm` instead (see section 2). Lead pads and numbering are right. Symbol 9 pins match | 5.0 x 6.2 x 1.7 | 5.56 x 7.86 |
| LM74700QDBVRQ1 | C2941042 | U1002 | `Power_Management:LM74700` | `Package_TO_SOT_SMD:SOT-23-6` | KiCad standard | **PASS** | 6 pads, pitch 0.95, pads 1.325 x 0.6, outer span 3.6 (ds land 1.1 x 0.6 at 2.6 rows = 3.7, p.34). Symbol pins 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE = DBV table (p.3). The datasheet file recommends the 8-pin DDF for spacing; the intent uses the DBV | 3.05 x 3.0 x 1.45 | 4.10 x 3.40 |
| TPS16630PWPR | C1849461 | U1301 U1302 | `copper-lcsc:TPS16630PWPR_C1849461` | `copper-lcsc:HTSSOP-20_L6.5-W4.4-P0.65-LS6.4-TL-EP2.58` | imported | **FAIL** | Footprint carries four through-hole pads with NO pad number inside the exposed pad (would be net-less copper in the pad), its anchor is off centre, and the lead pads are 0.34 wide against 0.45. Use KiCad `Package_SO:HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm` (section 2). Symbol 21 pins match the PWP table | 6.6 x 6.6 x 1.2 | 8.00 x 7.16 |
| TPS2553DBVR | C55266 | U1401 U1601 | `copper-lcsc:TPS2553DBVR_C55266` | `copper-lcsc:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR` | imported | **PASS** | 6 pads 1.1 x 0.6, pitch 0.95, rows 2.7 (ds 1.1 x 0.6 at 2.6, p.37). Counter-clockwise; drawn rotated 180 deg against KiCad's own SOT-23-6 (pin 1 at lower right). Symbol 6 pins match | 3.05 x 3.0 x 1.45 | 4.30 x 3.61 |
| BSC070N10LS5ATMA1 | C3278731 | Q101 Q102 Q103 Q104 Q201 | `copper-lcsc:BSC070N10LS5ATMA1_C3278731` | `copper-lcsc:PG-TDSON-8_L5.0-W6.0-P1.27-BL-EP` | imported | **PASS** | Pads 1 to 3 source, 4 gate, 5 to 8 and the big pad (also numbered 8) drain = ds p.1. Pitch 1.27. Doubtful point: drain to source/gate copper gap 0.91 mm against 1.25 mm in Infineon's board-pad figure (p.11): section 2. Symbol S = 1, 2, 3; G = 4; D = 5 to 8 | 5.35 x 6.1 x 1.2 | 5.90 x 7.44 |
| BSC014N04LS | C2760081 | Q1001 | `copper-lcsc:BSC014N04LS_C2760081` | `copper-lcsc:TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-EP` | imported | **PASS** | TDSON-8 FL pattern with the merged source bar (second pad "1", 3.5 x 0.75, over pads 1 to 3) and the drain pad + four tabs (pad 8 twice) as in Infineon's figure (p.11). Pads 1 to 3 source, 4 gate, 5 to 8 drain = ds p.1. Drain to source gap 0.71 (ds 1.0): fine at 5 V. Symbol S = 1, 2, 3; G = 4; D = 5 to 8 | 5.35 x 6.42 x 1.2 | 5.71 x 8.00 |
| BSC014N06NS | C113391 | Q302 | `copper-lcsc:BSC014N06NS_C113391` | `copper-lcsc:POWERVDFN-8_L6.2-W5.2-P1.27-LS6.0-BL` | imported | **PASS** | Five pads only: 1 to 3 source, 4 gate, and ONE drain polygon numbered 5 (ds numbers the drain 5 to 8 + pad, p.1); the symbol has the same five pins, so it is consistent. Geometry against p.11 / p.12 in section 2 (drain land 0.45 shorter than the figure, anchor 0.88 mm off the body centre) | 5.35 x 6.1 x 1.2 | 5.59 x 6.91 |
| SQJA36EP-T1_GE3 | C2761031 | Q301 Q601 Q602 Q1201 Q1202 | `copper-lcsc:SQJA36EP-T1_GE3_C2761031` | `copper-lcsc:POWERPAK-SO-8_L4.9-W4.4-P1.27-BL` | imported | **PASS** | PowerPAK SO-8L pattern with the T-shaped drain land (pad 5): 5.39 wide (ds 5.3), 4.25 long (ds 0.71 + 3.48). Pads 1 to 4 0.65 x 1.1 (ds 0.68 x 1.1), pitch 1.27. Overall length 6.44 against 6.73 in the Vishay land pattern (p.8): 0.3 mm less toe on the gull-wing leads, section 2. Symbol S = 1, 2, 3; G = 4; D = 5 (ds p.1: drain = tab) | 5.0 x 6.25 x 1.1 | 5.90 x 6.95 |
| NTMFS5C670NLT1G | C179626 | Q1203 Q1204 | `copper-lcsc:NTMFS5C670NLT1G_C179626` | `copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL` | imported | **PASS** | Matches onsemi's soldering footprint (case 488AA, p.6) to 0.02 mm: pads 1 to 4 0.75 x 1.00 at 1.27 pitch, drain land 5.55 wide x 4.53 long, gap 0.985 (ds 0.965). Pins 1 to 3 source, 4 gate, 5 drain (style 1, p.6). Symbol the same five pins. Anchor is the pad-pattern centre | 5.3 x 6.3 x 1.1 | 6.06 x 7.02 |
| NX138BKVL | C551589 | Q105 Q106 Q1002 Q1701 | `Transistor_FET:Q_NMOS_GSD` | `copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR` | imported | **PASS** | SOT-23: pads 1 and 2 on one side 1.9 apart, pad 3 opposite; 1.4 x 0.6 pads, outer span 3.5 (Nexperia reflow footprint 3.3, p.12). Pin 1 gate, 2 source, 3 drain (ds p.2) = symbol Q_NMOS_GSD. Drawn rotated 180 deg against KiCad's SOT-23 | 3.0 x 2.5 x 1.1 | 4.00 x 3.40 |

### B. Connectors, fuses and holders

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| Molex 39-30-1040 | C293510 | J301 | `Connector_Generic:Conn_02x02_Top_Bottom` | `copper-lcsc:CONN-TH_39301040` | imported | **PASS** | Mini-Fit Jr 5569-04A2 hole layout (drawing p.1): 4 holes drill 1.80 (ds 1.80 +/-0.05) on 4.20 x 5.50, one peg hole 3.00 on the centre line 7.30 in front of the circuit 1 row (ds 7.30 +/-0.08, peg 2.10 from each column). Circuits 1, 2 in the row nearest the peg, circuit 1 at the right seen from the component side with the mating face down; 3 above 1. Pads 3.0 round. Body outline 9.65 x 12.85 (ds 9.6 x 12.8) | 9.6 x 12.8 x 9.6 | 10.26 x 21.39 |
| Molex 39-30-1060 | TBD | J201 | `Connector_Generic:Conn_02x03_Top_Bottom` | `Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against the drawing (p.1): 6 holes drill 1.80 on 4.20 pitch, rows 5.50 apart, two 3.00 peg holes 8.40 apart (dim B) 7.30 in front of the circuit 1 row; circuits 1 to 3 in the row nearest the pegs, 4 above 1. Pads 2.7 x 3.7 oval. Body 13.8 x 12.8 (ds A = 13.8) | 13.8 x 12.8 x 9.6 | 14.81 x 22.25 |
| Molex 43045-0200 | C122431 | J1301 J1302 | `Connector_Generic:Conn_01x02 (imported symbol `copper-lcsc:430450200_C122431` not needed)` | `copper-lcsc:CONN-TH_43045-0200` | imported | **FAIL** | Peg hole is 4.23 mm from the circuit 1 hole; Molex gives 4.32 +/-0.08. Holes drilled 1.05 (ds 1.02 +/-0.05). Use KiCad `Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal`, which has 4.32 and 1.02 (section 2). Numbering is right (circuit 1 nearer the peg) | 6.65 x 9.91 x 7.37 (8.77 over the latch ramp) | 7.26 x 13.60 |
| Molex 43045-0400 | C122413 | J1201 | `Connector_Generic:Conn_02x02_Top_Bottom` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0400_2x02_P3.00mm_Horizontal` | KiCad standard | **PASS** | 4 holes drill 1.02 on 3.00 x 3.00, one 3.00 peg hole 4.32 in front of the circuit 1 row and 1.50 off the column (ds "4 CKT HEADER": 4.32 +/-0.08, 1.50 +/-0.05). Circuits 1, 2 in the row nearest the peg, circuit 1 at the right seen from the component side with the mating face down, 3 above 1, 4 = last circuit | 9.65 x 9.91 x 7.37 (8.77 over the latch ramp) | 11.16 x 13.67 |
| Molex 43045-1401 | C587604 | J1001 | `Connector_Generic:Conn_02x07_Top_Bottom` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-1400_2x07_P3.00mm_Horizontal` | KiCad standard | **PASS** | Copper import refused (EASYEDA_UNAVAILABLE: LCSC has no drawing). 43045-1401 is the gold finish of 43045-1400 on the same drawing (finish table p.1), so the KiCad 43045-1400 footprint applies: 14 holes drill 1.02, 3.00 pitch, rows 3.00 apart, two 3.00 peg holes 13.70 apart (C), 2.15 from the last-circuit column, 4.32 in front of the circuit 1 row; circuits 1 to 7 in the row nearest the pegs, 8 above 1, 14 = last circuit. All as drawn | 24.65 x 9.91 x 7.37 (8.77 over the latch ramp) | 26.16 x 13.67 |
| BM02B-GHS-TBT | TBD | J101 | `Connector_Generic_MountingPin:Conn_01x02_MountingPin` | `Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 5.75 x 4.05 x 4.25 (7.3 mated) | 6.96 x 6.60 |
| BM04B-GHS-TBT | TBD | J1601 | `Connector_Generic_MountingPin:Conn_01x04_MountingPin` | `Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 8.25 x 4.05 x 4.25 (7.3 mated) | 9.46 x 6.60 |
| BM05B-GHS-TBT | TBD | J1401 | `Connector_Generic_MountingPin:Conn_01x05_MountingPin` | `Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 9.50 x 4.05 x 4.25 (7.3 mated) | 10.70 x 6.60 |
| BM06B-GHS-TBT | TBD | J1701 | `Connector_Generic_MountingPin:Conn_01x06_MountingPin` | `Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 10.75 x 4.05 x 4.25 (7.3 mated) | 11.96 x 6.60 |
| BM07B-GHS-TBT | TBD | J1402 | `Connector_Generic_MountingPin:Conn_01x07_MountingPin` | `Connector_JST:JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 12.00 x 4.05 x 4.25 (7.3 mated) | 13.20 x 6.60 |
| HRO TYPE-C-31-M-12 | C165948 | J1801 | `Connector:USB_C_Receptacle_USB2.0_16P` | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | KiCad standard | **PASS** | Pad order left to right A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12 = drawing. Pads 0.3 wide (8) and 0.6 wide (4) on a 0.5 grid, 1.45 long; two locating holes 0.65 at 5.78 apart (ds dia 0.60, 5.78); four shell slots at 8.64 x 4.18 (ds 8.65, 4.18). End pads sit at +/-3.25 and +/-2.45; the drawing reads 6.40 and 4.80 across (+/-3.20, +/-2.40) at the resolution rendered: 0.05 mm on 0.6 mm pads. Part sits at the board edge ("PCB EDGE" line). Symbol: 16 contacts + shield | 8.94 x 7.35 x 3.26 | 10.64 x 9.42 |
| 0451010.MRL | C44479 | F201 | `Device:Fuse` | `copper-lcsc:FUSE-SMD_L6.1-W2.7` | imported | **FAIL** | Pads do not follow Littelfuse's pad layout: 2.91 x 2.905 with a 1.75 gap, against 1.96 x 3.15 with a 2.95 gap (p.4). KiCad `Fuse:Fuse_Littelfuse-NANO2-451_453` has the Littelfuse numbers exactly: use it (section 2) | 6.3 x 2.94 x 2.94 | 8.64 x 4.06 |
| Keystone 3557-2 (holder for Littelfuse 0891010.NXS) | C3661987 is the fuse only; holder not at JLC | F301 | `Device:Fuse` | `` | to draw | **NOT CHECKED** | No footprint exists: KiCad only has the Keystone 3568 (holes 9.92 x 3.40), which is NOT this part. Draw from the "Mounting detail" of Cat. No. 3557-2: 4 holes dia 1.60 on 13.5 x 3.4, body 19.8 x 6.8, 7.4 tall, pins 2.8 below the board (keystone_3568.pdf = catalogue p.42). Both holes of one end are one terminal. Hand-fitted | 19.8 x 6.8 x 7.4 (fuse seated: 8.4 to 15.0, not on any drawing) |  |
| B-pack port header, 2 circuits (part TBD) | TBD | J401 J431 | `Connector_Generic:Conn_01x02` | `Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal (candidate)` | KiCad standard | **NOT CHECKED** | No part chosen in the intent (J401, J431). connectors.md slot 2 proposes Mini-Fit Jr 39-30-1020 (5569-02A2): the KiCad footprint for it was measured and agrees with the drawing (2 holes drill 1.80, 5.50 apart, peg 3.00 at 7.30 from circuit 1, circuit 1 nearer the peg). Ready if that part is chosen | 5.4 x 12.8 x 9.6 | (footprint file not found) |
| SWD header 1x4 pads (not populated) |  | J1802 | `Connector_Generic:Conn_01x04` | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | KiCad standard | **PASS** | Generic KiCad footprint, exists; no datasheet part. Pad order is the intent's own | 10.16 x 2.54 x 0 (empty) | 3.54 x 11.16 |

### C. Inductors, bulk capacitors and shunts

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| SRP1265A-100M | C840531 | L101 | `Device:L` | `copper-lcsc:IND-SMD_L13.5-W12.5` | imported | **PASS** | Pads 4.185 x 5.5, gap 6.6, overall 14.97; Bourns layout is 3.1 x 5.0, gap 8.0, overall 14.2 (p.1). The pads cover the terminals with room; they reach 0.7 mm further under the body than Bourns draws. The footprint Copper picked for the 6.8 uH part of the same series (next row) is closer: use that one for both. No polarity | 14.0 x 12.8 x 6.5 | 15.48 x 13.20 |
| SRP1265A-6R8M | C2041326 | L1201 | `Device:L` | `copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M` | imported | **PASS** | Pads 3.5 x 5.0, gap 8.0, overall 15.0 (ds 3.1 x 5.0, gap 8.0, overall 14.2, p.1): 0.4 mm more toe each end. No polarity | 14.0 x 12.8 x 6.5 | 15.52 x 13.15 |
| MWSA1004S-3R3MT | C408483 | L1001 | `Device:L` | `copper-lcsc:IND-SMD_L11.5-W10.0_FXL1040` | imported | **FAIL** | A footprint drawn for another part (FXL1040). Pads 3.0 x 3.5 with a 7.0 gap; Sunlord gives 4.1 x 4.1 with a 5.4 gap (p.2). With the longest terminal (2.5 mm) 0.5 mm of it is off the pad. Edit the pads to Sunlord's numbers (section 2) | 10.3 x 11.5 x 4.0 | 13.50 x 10.50 |
| SRN6045TA-470M | C5151734 | L701 | `Device:L` | `copper-lcsc:IND-SMD_L6.0-W6.0` | imported | **PASS** | Pads 2.2 x 5.72, gap 2.8, overall 7.2 (Bourns layout: 1.8 x 5.1, overall 6.5 so gap 2.9, p.1): 0.35 mm more toe each end. Part terminals 1.9 x 4.8. No polarity | 6.3 x 6.3 x 4.55 | 7.70 x 6.86 |
| AOTA-B201610S3R3-101-T | C42411119 | L801 | `Device:L` | `copper-lcsc:IND-SMD_L2.0-W1.6_AOTA-B201610S3R3-101-T` | imported | **FAIL** | Pad geometry is exact (two pads 1.0 x 1.6, gap 1.0 = p.4). The POLARITY MARK is the problem: the footprint puts the dot at pad 2 (silkscreen dot and the part-marking dot on Dwgs.User are both at the +x pad), while the intent wires pad 1 as the dot end to +1V1. Section 2 | 2.2 x 1.8 x 1.0 | 3.50 x 2.10 |
| 100SXV15M | C542593 | C101 C102 C103 C104 C105 C106 C107 ... (9) | `Device:C_Polarized (the imported symbol `copper-lcsc:100SXV15M_C542593` has two unnamed pins: do not use)` | `copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD` | imported | **PASS** | Panasonic gives no land pattern, only the terminals (p.1): span C 9.0, gap P 3.2, width R 0.8 to 1.1, base 8.3 x 8.3. Pads 4.6 x 1.6, gap 2.85, overall 12.05: cover the terminals. Pad 1 is at the chamfered end with the silkscreen "+", = positive end on the drawing (p.1). KiCad `Capacitor_SMD:CP_Elec_8x11.9` is an equal alternative. 12.0 mm tall | 8.5 x 8.5 x 12.0 | 12.56 x 8.96 |
| 35SVPF39M | C189474 | C127 C128 C137 C138 C1213 | `Device:C_Polarized` | `Capacitor_SMD:CP_Elec_8x6.9` | KiCad standard | **PASS** | Case E7: base 8.3 x 8.3 (p.1). Pads 4.15 x 1.9, gap 2.8, overall 11.1; pad 1 = "+" at the chamfered end (KiCad convention = Panasonic drawing). No Panasonic land pattern in the repo; terminal dimensions taken from the same E7 row of the SXV sheet (span 9.0, gap 3.2, width 0.6 to 0.8) | 8.5 x 8.5 x 7.0 | 11.60 x 8.80 |
| HMK325C7475KN-TE | C697607 | C108 C109 C110 C111 C1209 C1210 C1211 ... (16) | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210. Body 3.2 +/-0.3 x 2.5 +/-0.2, 2.1 max thick (p.1, p.2). Maker land pattern not in the repo | 3.5 x 2.7 x 2.1 | 4.60 x 3.20 |
| HMK325B7225KN-T | C92775 | C136 C701 C702 C703 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210. 2.1 max thick (p.1, p.2). Maker land pattern not in the repo | 3.5 x 2.7 x 2.1 | 4.60 x 3.20 |
| GRM32ER71E226KE15L | C21397 | C707 C708 C1002 C1003 C1004 C1005 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210. Body 3.2 +/-0.3 x 2.5 +/-0.2 x 2.5 +/-0.2 (p.1): 2.7 mm tall. Maker land pattern not in the repo | 3.5 x 2.7 x 2.7 | 4.60 x 3.20 |
| CL31B106KBHNNNE | C89632 | C122 C123 C124 C125 C1007 C1008 C1009 ... (9) | `Device:C` | `Capacitor_SMD:C_1206_3216Metric` | KiCad standard | **PASS** | Generic 1206. Body 3.2 +/-0.2 x 1.6 +/-0.2 x 1.6 +/-0.2. Land pattern NOT FOUND in the files read (cl31b106kbhnnne.md section 9) | 3.4 x 1.8 x 1.8 | 4.60 x 2.30 |
| CSS2H-2512R-1L00F | C4175647 | R501 | `Device:R (a 4-terminal symbol is better: the Kelvin taps are part of the pad drawing)` | `Resistor_SMD:R_2512_6332Metric` | KiCad standard | **FAIL** | Generic 2512 pads do not fit this shunt: 1.225 x 3.35 with a 4.70 gap against Bourns' 1.80 x 3.40 with a 3.40 gap and sense tracks from the inner pad edges (p.2). To draw (section 2) | 6.5 x 3.25 x 0.78 | 7.66 x 3.86 |
| WSL25122L000FEA | C844899 | R401 R431 | `Device:R (4-terminal symbol preferred)` | `Resistor_SMD:R_2512_6332Metric` | KiCad standard | **FAIL** | Generic 2512 pads do not fit the 2 mohm WSL2512: Vishay's pad table gives 3.05 x 3.68 pads with a 1.27 gap for 0.001 to 0.0049 ohm (terminals 2.21 long), the generic footprint has 1.225 x 3.35 with a 4.70 gap (wsl.pdf p.2). To draw (section 2) | 6.6 x 3.43 x 0.89 | 7.66 x 3.86 |
| WSL25125L000FEA | C844900 | R101 R102 | `Device:R (4-terminal symbol preferred)` | `Resistor_SMD:R_2512_6332Metric` | KiCad standard | **FAIL** | Generic 2512 pads do not fit the 5 mohm WSL2512: Vishay gives 2.11 x 3.68 pads with a 3.18 gap for 0.005 to 0.0069 ohm (terminals 1.19 long); the generic footprint has 1.225 x 3.35 with a 4.70 gap (wsl.pdf p.2). To draw (section 2) | 6.6 x 3.43 x 0.89 | 7.66 x 3.86 |

### D. Diodes and small semiconductors

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| PMEG10010ELR / PMEG10010ELRX | C179426 | D101 D102 D302 D303 D304 D305 D701 D702 | `Device:D_Schottky` | `copper-lcsc:SOD-123FL_L2.7-W1.8-LS3.8-RD` | imported | **PASS** | Trap checked: pad 1 = CATHODE (silkscreen bar at the pad 1 end; ds p.2 "marking bar indicates the cathode", pin 1 = K) and Device:D_Schottky pin 1 = K. Pads 1.2 x 1.2 = Nexperia land size, but 3.27 apart centre to centre against 2.9 in Fig. 17 (p.10): each pad is 0.19 mm further out. KiCad has the Nexperia pattern as `Diode_SMD:Nexperia_CFP3_SOD-123W` (pads 1.2 x 1.2, 2.8 apart, pad 1 = K): the better choice for the eight parts (section 2). The intent uses two spellings of one LCSC part | 2.8 x 1.9 x 1.1 (3.7 over the leads) | 4.98 x 2.36 |
| FSV12100V | C895434 | D103 D104 | `Device:D_Schottky_AAK (imported symbol `copper-lcsc:FSV12100V_C895434` has three unnamed pins: do not use)` | `copper-lcsc:TO-277_3P-L5.7-W4.2-LS6.5_SP1060L` | imported | **FAIL** | Trap checked: pads 1, 2 = anode (two small pads), pad 3 = cathode (large pad) = ds p.1: numbering right. Geometry is another part's (SP1060L): anode pads on 1.86 pitch against 2.10, large pad 3.8 wide against 4.15 minimum (p.4). KiCad `Package_TO_SOT_SMD:TO-277A` fits better (section 2). Both refs are DNP | 6.65 x 4.75 x 1.2 | 7.72 x 4.92 |
| 5.0SMDJ54CA/TR13 | C522701 | D201 | `Device:D_TVS` | `Diode_SMD:D_SMC` | KiCad standard | **PASS** | Bidirectional, no polarity. Brightking gives no land pattern (5.0smdj54ca.md section 1): pads checked against the body: 2.5 x 3.3, gap 4.3, span 9.3 for a part 7.75 to 8.13 over the leads, lead width 2.90 to 3.20 (p.2). The pulse rating assumes 8 x 8 mm of copper on each terminal (Note 2, p.1): a layout matter, not a footprint one | 7.11 x 6.22 x 2.8 (8.13 over the leads) | 9.80 x 6.70 |
| SMDJ15CA | C224065 | D401 D431 | `Device:D_TVS` | `Diode_SMD:D_SMC` | KiCad standard | **PASS** | Bidirectional, no polarity. Littelfuse SMDJ solder pads (smdj_littelfuse.pdf p.5, inch table): pad >= 2.39 long, >= 3.28 wide, gap <= 4.19. Footprint 2.5 x 3.3, gap 4.3: the gap is 0.11 over the maximum, the leads are still covered | 7.11 x 6.22 x 2.8 (8.13 over the leads) | 9.80 x 6.70 |
| SMDJ16A | C310106 | D301 | `Device:D_Zener (pin 1 = K)` | `Diode_SMD:D_SMC` | KiCad standard | **PASS** | Unidirectional: pad 1 = cathode = the banded end (KiCad convention; the datasheet does not number the terminals). Same body and pads as above. Brightking gives no land pattern | 7.11 x 6.22 x 2.8 (8.13 over the leads) | 9.80 x 6.70 |
| SMBJ58A-13-F | C135085 | D703 | `Device:D_Zener (pin 1 = K)` | `Diode_SMD:D_SMB` | KiCad standard | **PASS** | Pads 2.5 x 2.3 at 4.30 centres, gap 1.80, span 6.80 = Diodes Inc suggested pad layout exactly (p.6). Unidirectional: pad 1 = cathode = band (terminals are not numbered in the datasheet) | 4.57 x 3.94 x 2.5 (5.59 over the leads) | 7.30 x 4.50 |
| PESD5V0S1BL,315 | C84374 | D1701 D1702 D1703 | `Device:D_TVS` | `copper-lcsc:SOD-882_L1.0-W0.6-BI` | imported | **FAIL** | Trap checked: it IS a DFN1006-2 / SOD882 two-pad pattern. But the pads are the size of Nexperia's solder PASTE (0.3 x 0.6 at 0.65), not the solder LAND (0.4 x 0.7 at 0.7, Fig. 10 p.8). KiCad `Diode_SMD:D_SOD-882` has the Nexperia numbers: use it (section 2). Bidirectional, no polarity | 1.02 x 0.62 x 0.50 | 2.00 x 1.30 |
| USBLC6-2SC6 | C7519 | D1401 D1601 D1801 | `Power_Protection:USBLC6-2SC6` | `Package_TO_SOT_SMD:SOT-23-6` | KiCad standard | **PASS** | Pin order checked: symbol 1 I/O1, 2 GND, 3 I/O2, 4 I/O2, 5 VBUS, 6 I/O1 = pin table of the datasheet file. Pads 1.325 x 0.6 at 0.95 pitch, span 3.6 (ST Fig. 22 p.12: 0.60 wide, 0.95 pitch, span 3.50) | 3.05 x 3.0 x 1.45 | 4.10 x 3.40 |
| BZT52C12 | TBD (C43491 Changjing named in F-34) | D202 | `Device:D_Zener (pin 1 = K)` | `Diode_SMD:D_SOD-123` | KiCad standard | **PASS** | No LCSC number in the intent. Pads 0.9 x 1.2, span 4.2 (Diodes Inc layout: X 0.90, Y 0.95, X1 4.05, p.4). Pad 1 = cathode = band is the library convention; the datasheets do not number the terminals | 2.85 x 1.7 x 1.35 (3.85 over the leads) | 4.70 x 2.30 |
| BSS84LT1G | C82079 | Q303 | `Transistor_FET:BSS84` | `Package_TO_SOT_SMD:SOT-23` | KiCad standard | **PASS** | Symbol 1 G, 2 S, 3 D = datasheet file (1 gate, 2 source, 3 drain, p.1). Generic SOT-23: pads 1 and 2 on one side 1.9 apart, 3 opposite. onsemi case 318 land pattern was not extracted into the datasheet file: not compared number by number | SOT-23, case 318 (dimensions not in the datasheet file) | 3.86 x 3.40 |
| MMBT3904LT1G | C81464 | Q304 | `Transistor_BJT:MMBT3904 (imported symbol has unnamed pins: do not use)` | `copper-lcsc:SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR` | imported | **PASS** | SOT-23: pads 1.07 x 0.6, pads 1 and 2 on one side 1.9 apart, 3 opposite, rows 2.47 apart. 1 base, 2 emitter, 3 collector (ds p.1) = KiCad MMBT3904 (Q_NPN_BEC). KiCad `Package_TO_SOT_SMD:SOT-23` would do as well. onsemi land pattern not in the datasheet file | SOT-23, case 318 (dimensions not in the datasheet file) | 4.06 x 3.58 |

### E. MCU, memory, timing, sensing and logic ICs

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| RP2350B | C42415655 | U801 | `MCU_RaspberryPi:RP2350B` | `Package_DFN_QFN:QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm` | KiCad standard | **PASS** | 80 pads + EP 81. 20 per side, pitch 0.4, pin 1 top-left, 1 to 20 down the left, 21 to 40 bottom, 41 to 60 right, 61 to 80 top (DS p.1332). Pads 0.2 x 0.8, outer span 10.70, inner 9.10 (DS Fig. 150 p.1328: 0.78 long, 10.573 / 9.013): 0.05 further out. EP 3.4 x 3.4 (DS 3.40), paste in 9 squares. Symbol: all 80 pin numbers and names match the datasheet file; pad 81 = GND (the only ground) | 10.0 x 10.0 x 0.9 | 11.20 x 11.20 |
| W25Q128JVSIQ | C97521 | U802 | `Memory_Flash:W25Q128JVS` | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` | KiCad standard | **PASS** | SOIC-8 208 mil: body 5.28 x 5.28, 7.90 across the leads, pitch 1.27 (p.68). Pads 1.625 x 0.65, span 8.8, inner 5.55. Symbol 8 pins match (pin 7 = /HOLD or /RESET, IO3). JLC Basic part | 5.28 x 7.9 x 2.16 | 9.30 x 5.80 |
| ABM8-272-T3 | C20625731 | Y801 | `copper-lcsc:ABM8-272-T3_C20625731` | `copper-lcsc:CRYSTAL-SMD_4P-L3.2-W2.5-BL` | imported | **PASS** | Trap checked: crystal on DIAGONAL pads 1 and 3, pads 2 and 4 are the case pads (ds p.2). Footprint numbers the pads 1 bottom-left, 2 bottom-right, 3 top-right, 4 top-left, so 1 and 3 are diagonal; symbol pins 2 and 4 are named GND, 1 and 3 are the crystal. Pads 1.4 x 1.2 at 2.2 x 1.7 centres (ds land 1.4 x 1.1, 0.8 gap along = 2.2 centres, 1.6 across): 0.05 more each side across | 3.4 x 2.7 x 0.8 | 4.79 x 4.09 |
| RV-3028-C7 | C3019759 | U901 | `copper-lcsc:RV-3028-C7-32.768kHz-1ppm-TA-QC_C3019759` | `copper-lcsc:OSC-SMD_8P-L3.2-W1.5-P0.90-BL` | imported | **PASS** | 8 pads 0.5 x 0.8 on 0.9 pitch, 1 to 4 along one long side left to right, 8 to 5 along the other (ds p.9, p.107). Rows: gap 0.52, overall 2.12 (ds 0.4 and 2.0): each row 0.06 further out. No exposed pad. Symbol 8 pins match. The LCSC number is the TA-QC (1 ppm) ordering code | 3.3 x 1.6 x 0.8 | 4.06 x 2.62 |
| CAT24C32WI-GT3 | C81193 | U1101 | `copper-lcsc:CAT24C32WI-GT3_C81193` | `copper-lcsc:SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL` | imported | **PASS** | SOIC-8 150 mil (JEDEC MS-012, case 751BD p.16): pitch 1.27, pads 0.57 x 1.95, span 7.36 for a part 5.80 to 6.20 over the leads, inner 3.46 for a 3.80 to 4.00 body. Symbol 8 pins match. KiCad `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` is the equivalent | 5.0 x 6.2 x 1.75 | 5.50 x 7.88 |
| SHT40-AD1P-R2 | C45924513 | U1501 | `Sensor_Humidity:SHT4x` | `Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad` | KiCad standard | **PASS** | 4 pads 0.5 x 0.3, pitch 0.8, 1.4 across the pad centres, NO centre pad (Sensirion: no copper under the die pad, p.16, Fig. 17). Pin 1 top-left, 2 bottom-left, 3 bottom-right, 4 top-right = Fig. 18 (p.17). Symbol 1 SDA, 2 SCL, 3 VDD, 4 VSS matches | 1.6 x 1.6 x 0.73 (with the membrane) | 2.40 x 2.00 |
| INA228AIDGSR | TBD | U501 | `Sensor_Energy:INA228` | `Package_SO:TSSOP-10_3x3mm_P0.5mm` | KiCad standard | **PASS** | No LCSC number in the intent. VSSOP-10 (DGS): TI land 10 x 1.45 x 0.3 at 0.5 pitch, rows 4.4 (p.46); KiCad footprint 1.45 x 0.3, rows 4.3: 0.05 per side. KiCad symbol pins 1 A1, 2 A0, 3 Alert, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+ = datasheet file; this footprint is the symbol's default | 3.1 x 5.05 x 1.1 | 6.26 x 3.50 |
| INA186A2IDDFR | C2869854 | U402 U432 | `copper-lcsc:INA186A2IDDFR_C2869854` | `copper-lcsc:TSOT-23-8_L2.9-W1.6-P0.65-LS2.8-BL` | imported | **PASS** | TI DDF (SOT-23-THIN 8): pads 0.4 x 0.9, pitch 0.65, rows 2.52 (TI DDF0008A land 0.45 x 1.05 at 2.6). Symbol 8 pins match (1 VS, 2 ENABLE, 3 REF, 4 GND, 5 OUT, 6 NC, 7 IN+, 8 IN-) | 2.9 x 2.8 x 1.1 | 3.42 x 3.92 |
| TLV7022DDFR | C2862588 | U403 U433 | `copper-lcsc:TLV7022DDFR_C2862588` | `copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR` | imported | **PASS** | TI DDF again, a third drawing of the same package: pads 1.25 x 0.35 oval, pitch 0.65, rows 2.45, span 3.70 (TI land 1.05 x 0.45 at 2.6 = 3.65). Pads 0.35 wide for leads up to 0.38. Drawn rotated 90 deg against the other two DDF footprints. Symbol 8 pins match. One DDF footprint for U301 / U401 / U431 / U601, U402 / U432 and U403 / U433 would be tidier (KiCad `Package_TO_SOT_SMD:TSOT-23-8`) | 2.9 x 2.8 x 1.1 | 4.22 x 3.40 |
| SN74LVC1G74DCUR | C70285 | U404 U434 | `copper-lcsc:SN74LVC1G74DCUR_C70285` | `copper-lcsc:SSOP-8_L2.0-W2.3-P0.50-LS3.1-BR` | imported | **PASS** | DCU (VSSOP-8, 0.5 pitch), 8 pads counter-clockwise, symbol 8 pins match. Doubtful point: pads 0.70 x 0.26 on 2.7 row centres (span 3.4) against TI DCU0008A 0.85 x 0.3 on 3.1 (span 3.95): little toe beyond the lead tips. Section 2 | 2.3 x 3.2 x 0.9 | 3.91 x 2.70 |
| PCA9306DCTR | C123752 | U1003 U1602 | `Interface:PCA9306DC` | `copper-lcsc:SM8_L3.2-W2.9-P0.65-LS4.3-BL` | imported | **PASS** | DCT (SM8): pads 0.4 x 1.2, pitch 0.65, rows 3.65 (TI DCT0008A land 0.4 x 1.1 at 3.8 rows, as printed in the same drawing in sn74lvc1g74.pdf / pca9306.pdf p.29). Lead span 3.95 to 4.25 (p.28). Symbol 8 pins match the DCT numbering | 3.1 x 4.25 x 1.3 | 3.70 x 5.36 |
| TLV8802DGKR | C469854 | U464 U1303 | `copper-lcsc:TLV8802DGKR_C469854` | `copper-lcsc:VSSOP-8_L3.0-W3.0-P0.65-LS5.0-BL` | imported | **PASS** | DGK (VSSOP-8, 3 x 3, pitch 0.65): pads 0.36 x 1.66, rows 4.26, span 5.92. The datasheet file gives only the body size; the TI DGK land pattern page was not extracted, so compared with the outline name only (lead span 5.0 in the footprint name). Symbol 8 pins match (1 OUTA, 2 INA-, 3 INA+, 4 V-, 5 INB+, 6 INB-, 7 OUTB, 8 VCC) | 3.0 x 3.0 body (lead span and height not in the datasheet file) | 3.66 x 6.44 |
| REF3312AIDBZR | C183104 | U461 | `copper-lcsc:REF3312AIDBZR_C183104` | `copper-lcsc:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR` | imported | **PASS** | DBZ (SOT-23-3): pads 1.0 x 0.65, pads 1 and 2 1.9 apart, rows 2.0, span 3.0 (TI DBZ0003A land 3 x 1.3 x 0.6, rows 2.1, span 3.4; leads 2.10 to 2.64 across). Shorter than TI by 0.2 each side. Symbol 1 IN, 2 OUT, 3 GND matches. The two REF33 parts got two different drawings of one package: KiCad `Package_TO_SOT_SMD:SOT-23` (1.475 x 0.6, span 3.35) suits both | 3.04 x 2.64 x 1.12 | 3.50 x 3.56 |
| REF3325AIDBZR | C69039 | U462 | `copper-lcsc:REF3325AIDBZR_C69039` | `copper-lcsc:SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR` | imported | **PASS** | DBZ: pads 1.07 x 0.6, rows 2.47, span 3.54 (TI span 3.4, pads 1.3 long): 0.3 less heel than TI. Symbol 1 IN, 2 OUT, 3 GND matches. See the row above | 3.04 x 2.64 x 1.12 | 4.06 x 3.58 |
| TPS3840DL30DBVR | C2862542 | U1801 | `copper-lcsc:TPS3840DL30DBVR_C2862542` | `copper-lcsc:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR` | imported | **PASS** | DBV (SOT-23-5): pads 1.1 x 0.6, pitch 0.95, rows 2.6 = TI DBV land (1.1 x 0.6 at 2.6, as on tps2553.pdf p.37). Pins 1 to 3 on one side, 4 and 5 opposite, counter-clockwise. Symbol 1 RESET, 2 VDD, 3 GND, 4 MR / NC, 5 CT matches | 3.05 x 3.0 x 1.45 | 4.22 x 3.61 |
| TPS3840PL29DBVR | C1852117 | U463 | `copper-lcsc:TPS3840PL29DBVR_C1852117` | `copper-lcsc:SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL` | imported | **PASS** | Same DBV package, a different drawing: pads 0.6 x 1.0, rows 2.2, span 3.2 against TI 2.6 / 3.7. The pads end 0.1 to 0.3 mm beyond the lead tips (leads 2.6 to 3.0 across). Use the footprint of the row above for both (section 2). Symbol matches | 3.05 x 3.0 x 1.45 | 3.48 x 3.72 |

## 2. Measured against datasheet: every FAIL and every doubtful footprint

Footprint coordinates are KiCad footprint coordinates in mm (x right, y down, origin = footprint anchor). "ds" = datasheet.

### LM5163DDAR (FAIL)
| Feature | Footprint | Datasheet (DDA0008B, p.36, p.37) |
|---|---|---|
| Lead pads | 8 x 0.6 x 1.8, pitch 1.27, rows 5.54 centre to centre | 8 x 0.6 x 1.55, pitch 1.27, rows 5.4 |
| Exposed pad 9 (along the body x across) | **2.6 x 1.9** | package pad 2.8 to 3.4 x 2.11 to 2.71; land copper 4.9 x 2.95 with a 3.4 x 2.71 mask opening |
| Thermal vias | none | 0.2 mm vias on a 1.3 mm grid |

The land is 0.2 mm shorter and 0.2 mm narrower than the smallest package pad, about half the area of the recommended opening. It would solder,
but the pad is the heat path of the always-on buck. Change: use the KiCad standard footprint
`Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm` (name carries TI's numbers; a `_ThermalVias` variant exists). Pad 9 stays the EP,
so the symbol does not change.

### TPS16630PWPR (FAIL)
| Feature | Footprint | Datasheet (PWP0020T, p.40 to p.42) |
|---|---|---|
| Lead pads | 20 x 1.747 x 0.343 oval, pitch 0.65, rows 5.746 centre to centre | 20 x 1.5 x 0.45, pitch 0.65, rows 5.8 |
| Exposed pad 21 | 2.585 x 2.585 | package pad 2.16 to 2.96 x 2.21 to 2.96; land 2.96 x 2.96 opening in a 3.4 x 6.5 copper area |
| Extra pads | 4 through-hole pads, 0.61 pad / 0.305 drill, pad number empty, at (0.52, 0.893), (0.52, -0.307), (-0.68, -0.307), (-0.68, 0.893) | vias 0.2 mm on a 1.3 mm grid, part of the thermal pad net |
| Anchor | pad pattern centre is at (-0.08, +0.293) | - |

Un-numbered pads get no net: KiCad will flag them against pad 21 and the pour, and a centroid file built from this anchor is 0.3 mm off.
Change: use the KiCad standard footprint `Package_SO:HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm` (TI's numbers in the name; a
`_ThermalVias` variant exists). Pad 21 stays the PowerPAD, so the symbol does not change.

### BSC070N10LS5ATMA1 (PASS)
| Feature | Footprint | Datasheet figure 2 (p.11), outline (p.10) |
|---|---|---|
| Source / gate pads 1 to 4 | 0.749 x 1.30, pitch 1.27, y = 2.169 to 3.469 | 0.50 x 0.65, pitch 1.27 |
| Drain copper (pad 8 + lead pads 5 to 8) | 4.56 wide, y = -3.469 to +1.263 (4.73 long) | 4.41 wide, 4.55 long, with 0.80 deep slots between the four tabs |
| Gap drain to source row | **0.91** | 1.25 |
| Overall length | 6.94 | 6.45 |

The parts solder (leads are 0.45 to 0.65 long at the body edge and are fully covered). The difference is the bare-copper gap between drain and
source / gate on a FET that sees 52 V steady and 87 V in a surge (Q101 to Q104, Q201). 0.91 mm is still above what the board rules need, so this is
left as PASS, but shortening pads 1 to 4 to 0.9 mm (inner edge at y = 2.57) restores Infineon's 1.25 mm and costs nothing.

### BSC014N06NS (PASS)
| Feature | Footprint (y relative to the body centre, which is at y = -0.875 of the anchor) | Datasheet (outline p.11, board pads p.12) |
|---|---|---|
| Source / gate pads 1 to 4 | 0.50 x 1.00, pitch 1.27, y = 2.15 to 3.15, four separate pads | 0.50 wide, 1.10 long, pitch 1.27; sources fused by a 3.20 x 0.50 bar |
| Drain land (pad 5) | 4.40 wide, y = -3.25 to +0.85 (4.10 long) | 4.41 wide, 4.55 long |
| Package drain metal | - | from the body edge to 3.40 to 3.76 inside (E1), that is to y = +0.63 nominal, +0.91 worst case |
| Gap drain to source row | 1.30 | 1.00 |
| Numbering | drain = 5 | drain = 5, 6, 7, 8 and pad |

The land covers the nominal drain metal with 0.2 mm to spare; in the worst tolerance case 0.06 mm of the package pad overhangs the land. Usable.
If the footprint is edited anyway: lengthen pad 5 by 0.4 mm toward the sources. For placement: the anchor is the pad-pattern centre, not the body centre.

### SQJA36EP-T1_GE3 (PASS)
| Feature | Footprint | Datasheet land pattern (p.8), outline (p.7) |
|---|---|---|
| Lead pads 1 to 4 | 0.65 x 1.10, pitch 1.27 | 0.68 x 1.10, pitch 1.27 |
| Drain land | 5.39 wide ear, 4.25 long | 5.3 wide ear 0.71 long + 3.96 x 3.48 body = 4.19 long |
| Overall length (drain top edge to lead pad end) | **6.44** | 6.73 |
| Gap drain land to lead pads | 1.09 | 1.44 |
| Package overall length E | - | 6.05 to 6.25 |

The lead pad row sits 0.3 mm closer to the drain than Vishay draws it, so the gull-wing toes have about 0.15 mm of land beyond them instead of 0.3 mm.
It solders; the toe fillet is small. Change if wanted: move pads 1 to 4 outward by 0.3 mm. Five parts use it (Q301, Q601, Q602, Q1201, Q1202).

### Molex 43045-0200 (FAIL)
| Feature | Imported footprint | KiCad `Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal` | Molex SD-43045-001 p.1, "2 CKT HEADER" |
|---|---|---|---|
| Pin holes | 2, drill 1.05, 3.00 apart | 2, drill 1.02, 3.00 apart | dia 1.02 +/-0.05, 3.00 +/-0.10 |
| Peg hole | 3.00, **4.23** from circuit 1 | 3.00, 4.32 from circuit 1 | dia 3.00 +/-0.05, 4.32 +/-0.08 from the circuit 1 row |
| Circuit 1 | hole nearer the peg | hole nearer the peg | hole nearer the peg |
| Pads | 2.0 round | 1.5 (pin 1 rounded square) | not given |
| Courtyard | 7.26 x 13.60 | 8.16 x 13.67 | body 6.65 x 9.91, 12.24 over the tails |

The imported peg position is 0.09 mm off, 0.01 mm outside Molex's tolerance before any drill tolerance. Change: use the KiCad footprint (J1301, J1302).

### 0451010.MRL (FAIL)
| Feature | Imported footprint | KiCad `Fuse:Fuse_Littelfuse-NANO2-451_453` | Littelfuse 451/453 "Recommended pad layout" (p.4) |
|---|---|---|---|
| Pad size (along the fuse x across) | 2.91 x 2.905 | 1.96 x 3.15 | 1.96 x 3.15 |
| Gap between pads | **1.75** | 2.95 | 2.95 |
| Overall | 7.57 | 6.87 | 6.86 |
| Body | fab 6.15 x 2.73 | fab 6.10 x 2.68 | 6.10 +/-0.20 x 2.69 +/-0.25 x 2.69 +/-0.25, end caps 1.45 |

This is the PV fuse (F201): when it opens, the string voltage stands across the gap. Change: use the KiCad footprint.

### SRP1265A-100M (PASS)
| Feature | `IND-SMD_L13.5-W12.5` (given for the 10 uH) | `IND-SMD_L12.6-W12.5-SRP1265A-220M` (given for the 6.8 uH) | Bourns SRP1265A recommended layout (p.1) |
|---|---|---|---|
| Pad (along x across) | 4.185 x 5.5 | 3.5 x 5.0 | 3.1 x 5.0 |
| Gap between pads | 6.6 | 8.0 | 8.0 |
| Overall | 14.97 | 15.0 | 14.2 |

Both solder. The two parts are the same series and the same case, so one footprint should serve both: `IND-SMD_L12.6-W12.5-SRP1265A-220M`.

### MWSA1004S-3R3MT (FAIL)
| Feature | Footprint | Sunlord MWSA1004S (p.2) |
|---|---|---|
| Pad along the part (I) | 3.0 | 4.1 typ |
| Pad across the part (H) | 3.5 | 4.1 typ |
| Gap between pads (J) | **7.0** | 5.4 typ |
| Overall | 13.0 | 13.6 |
| Part terminals | - | length D 2.0 +/-0.5, width E 3.0 +/-0.5; body 11.0 +/-0.5 along the terminals |

The pad's inner edge is 3.5 mm from centre; a terminal 2.5 mm long on an 11.0 mm body reaches 3.0 mm from centre. This is the 5 A Pi buck inductor (L1001).
Change: set both pads to 4.1 x 4.1 centred at x = +/-4.75 (gap 5.4, overall 13.6) and keep the courtyard 0.25 mm outside them.

### AOTA-B201610S3R3-101-T (FAIL)
| Feature | Footprint | Datasheet (p.4) / intent |
|---|---|---|
| Pads | 1.0 x 1.6 at x = +/-1.0 (gap 1.0, overall 3.0) | 1.00 x 1.60, gap 1.00 |
| Pad 1 | at x = -1.0; only the F.Fab pin-1 circle is here | intent B08: pad 1 = dot end = MCU_DVDD (+1V1), from Raspberry Pi's hardware design guide |
| Polarity dot | F.SilkS dot at (0.90, -1.10) and Dwgs.User dot at (1.00, -0.50): both at **pad 2** | white ink dot marks the "+" end; terminals are not numbered by Abracon |
| Symbol | `Device:L`, no polarity | - |

If the schematic follows the intent and this footprint is used as it is, the board's dot is on the VREG_LX pad and the part is placed with its dot there: the
opposite of what Raspberry Pi asks. Change: swap the two pad numbers (so pad 1 is under the dot marks), or keep the footprint and make the dot end pad 2
in the intent through a DECISIONS entry. Either way the tape orientation (ds p.6) against the placement rotation has to be looked at in the fab's preview.

### CSS2H-2512R-1L00F (FAIL)
| Feature | KiCad `R_2512_6332Metric` | Bourns CSS2H-2512 "Recommended pad layout" (p.2) |
|---|---|---|
| Pad (along x across) | 1.225 x 3.35 | 1.80 x 3.40 |
| Gap between pads | **4.70** | 3.40 |
| Overall | 7.15 | 7.00 |
| Sense connection | none | two sense tracks leaving the INNER edge of each pad, side by side at mid width |
| Part | - | 6.35 +/-0.15 x 3.05 +/-0.20, resistive element 3.00 ref in the middle |

With the generic pads 0.65 mm of each copper terminal sits over bare board on the inside, and a Kelvin tap taken from the generic pad's inner edge is
0.65 mm away from where Bourns measures. On a 1 mohm battery shunt (R501, INA228) that is a gain error. Change: draw a footprint with two pads
1.80 x 3.40 centred at x = +/-2.60 and two small sense pads (numbered 3 and 4) joined to the inner pad edges as in the figure; use a 4-pin shunt symbol.

### WSL25122L000FEA (FAIL)
| Feature | KiCad `R_2512_6332Metric` | Vishay WSL2512, 0.001 to 0.0049 ohm row (wsl.pdf p.2) |
|---|---|---|
| Pad along the part (a) | 1.225 | 3.05 |
| Pad across (b) | 3.35 | 3.68 |
| Gap between pads (l) | **4.70** | 1.27 |
| Part terminal length (T) | - | 2.21 +/-0.254 each end of a 6.35 long part |

The table cells for a and l are merged across the two lowest resistance rows in the text extraction: confirm 3.05 / 1.27 on the rendered page when
the footprint is drawn. R401, R431 (port current sense into the INA186). "Typical sensing traces" are drawn from the inner pad edges (p.2).

### WSL25125L000FEA (FAIL)
| Feature | KiCad `R_2512_6332Metric` | Vishay WSL2512, 0.005 to 0.0069 ohm row (wsl.pdf p.2) |
|---|---|---|
| Pad along the part (a) | 1.225 | 2.11 |
| Pad across (b) | 3.35 | 3.68 |
| Gap between pads (l) | **4.70** | 3.18 |
| Part terminal length (T) | - | 1.19 +/-0.254 |

R101, R102 are the BQ25756 input and charge current sense resistors: the Kelvin taps set the current regulation accuracy.

### PMEG10010ELR / PMEG10010ELRX (PASS)
| Feature | Imported `SOD-123FL_L2.7-W1.8-LS3.8-RD` | KiCad `Diode_SMD:Nexperia_CFP3_SOD-123W` | Nexperia Fig. 17 (p.10) |
|---|---|---|---|
| Solder land | 1.2 x 1.2 | 1.2 x 1.2 | 1.2 x 1.2 (paste 1.1, resist 1.4) |
| Land centre spacing | 3.27 | 2.80 | 2.9 (a 2.8 dimension is drawn just below it) |
| Overall over the lands | 4.47 | 4.00 | 4.1; occupied area 4.4 x 2.1 |
| Pad 1 | cathode (bar) | cathode (bar) | pin 1 = cathode (p.2) |

Usable as imported (the leads are covered, with less heel and more toe than Nexperia draws). Swapping to the KiCad footprint costs nothing and matches the
maker; pad numbering is the same, so the symbol does not change. D101, D102, D303, D305, D701, D702 and the two other refs.

### FSV12100V (FAIL)
| Feature | Imported footprint | KiCad `Package_TO_SOT_SMD:TO-277A` | onsemi CASE 340BQ, recommended mounting footprint (p.4) |
|---|---|---|---|
| Anode pads 1, 2 (along x across the part) | 1.29 x 1.42 | 1.27 x 1.40 | 1.45 min x 1.15 |
| Anode pad pitch | **1.86** | 2.08 | 2.10 (lead pitch e 2.00 to 2.20, lead width 1.10 to 1.40) |
| Cathode pad 3 (along x across) | 5.0 x **3.8** | 4.72 x 4.80 (paste split in 9) | 4.65 min x 4.15 min (package pad 4.23 to 4.90 x 3.25 to 3.70) |
| Gap cathode pad to anode pads | 0.92 | 0.81 | 1.00 |
| Numbering | 1, 2 small; 3 large | 1, 2 small; 3 large | 1, 2 anode; 3 cathode |

With the imported footprint the outer edge of each anode lead can overhang its pad by up to 0.11 mm. Neither footprint has the full 1.00 mm gap;
on SW1 / the output node (up to 87 V in a surge) check the gap against the board rule when D103 / D104 are placed. They are DNP positions.

### PESD5V0S1BL,315 (FAIL)
| Feature | Imported footprint | KiCad `Diode_SMD:D_SOD-882` | Nexperia Fig. 10 (p.8) |
|---|---|---|---|
| Solder land | 0.3 x 0.6 | 0.4 x 0.7 | 0.4 x 0.7 |
| Paste | = land | 0.3 x 0.6 | 0.3 x 0.6 |
| Pitch | 0.65 | 0.70 | 0.7 |
| Part terminals | - | - | 0.22 to 0.30 long, 0.47 to 0.55 wide, 0.65 pitch (p.7) |

The imported lands are no larger than the terminals: no fillet on a 1.0 x 0.6 mm leadless part. D1701 to D1703.

### SN74LVC1G74DCUR (PASS)
| Feature | Footprint | TI DCU0008A example board layout |
|---|---|---|
| Pads | 8 x 0.70 x 0.26, pitch 0.5 | 8 x 0.85 x 0.3, pitch 0.5 |
| Row centre spacing | 2.70 | 3.1 |
| Span over the pads | 3.40 | 3.95 |
| Inner gap | 2.00 | 2.25 |

The footprint name itself gives a 3.1 mm lead span, so the pads end about 0.15 mm beyond the lead tips where TI allows about 0.4. It solders (heel fillet intact)
but leaves little to inspect. If edited: pads 0.85 x 0.30 at x = +/-1.55. KiCad's `VSSOP-8_2.3x2mm_P0.5mm` has 0.35 wide pads (0.15 gaps): not better. U404, U434.

### TPS3840PL29DBVR (PASS)
| Feature | `SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL` (U463) | `SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR` (U1801) | TI DBV land pattern |
|---|---|---|---|
| Pads | 0.6 x 1.0 | 0.6 x 1.1 | 0.6 x 1.1 |
| Row centre spacing | 2.2 | 2.6 | 2.6 |
| Span over the pads | **3.2** | 3.7 | 3.7 |
| Part, across the leads | - | - | 2.6 to 3.0 |

Usable, with a small toe fillet. Simplest: give U463 the same footprint as U1801 (same package, same pin numbering).


