# Footprint and symbol library audit (dome-a-core)

## Changelog
**2026-12-05, V8 (schematic-capture Step 0).** Library map regenerated for all 435 refs (`state/LIBRARY_V8.md`, PIN MAP check 435 / 435). Eight findings fixed in the library (section 2 "V8 audits of 5 Dec"): two CRITICAL land errors (R101 2 mohm and the four WSLP charge shunts were on the generic 2512 land), D206 had no row, TLV7022 outputs typed push-pull, BQ25756 split into 3 units with REGN as power output, P / N named polarised-capacitor symbol, BAS21 without its n.c. pin, JST GH symbols without the MP pin. New ICs TCA9517A, INA237, PAC1954 audited pad by pad: PASS.

**2026-12-03, V6/V7 re-key and new parts (library worker; critic 2026-12-03_schematic_readiness H2).** Section 1 "Refs" re-keyed to the V7 intent as it stood on 3 Dec (363 refs; the netlist agent was still editing it): parts no longer in the intent read "not in V7 (V5 refs: ...)"; value-only passive rows point to `state/LIBRARY_V7.md`. New group H (V6/V7 parts) and new section 2 entries "V7 audits of 3 Dec": BTG7016A-1EPW (U1201) and LM74800 DRR (U407, U437) symbols and footprints DRAWN from the maker drawings (`scripts/gen_lib_v7.py`, symbol library `dome-a-local.kicad_sym` now in `sym-lib-table`); BAT54HT1G footprint drawn to onsemi's land (KiCad's SOD-323 lands are 0.45 wide against 0.83); J1001 43045-2001, J1201 B2PS-VH, D1201 SS54 / SMA, C1403 10TPB150ML / 7343, J201 / J301 / J321 / J401 / J431 Mini-Fit Jr and the Keystone 3557-2 holder audited: all PASS. Disagreements found: EasyEDA BTG7016A land 0.39 mm longer toward the EP and 100 % EP paste; KiCad WSON-12 3x3 EP 1.5 wide (TI DRR 1.3); KiCad SOD-323 lands narrower than onsemi's; Keystone clip-leg diagonal 1.62 mm against a 1.60 mm hole (bench check). Sections 3 and 4 below are unchanged and still carry V5 refs (history). The full V7 part-to-library map is `state/LIBRARY_V7.md`.

**2026-11-30, library fix (second worker).** Every dimension used was read from the rendered datasheet page named in section 2.
- All 11 FAIL rows fixed: 5 swapped to a KiCad standard footprint after checking it against the drawing (TPS16630PWPR, Molex 43045-0200, 0451010.MRL, FSV12100V, PESD5V0S1BL), 5 drawn new (MWSA1004S, AOTA with pad 1 at the dot, CSS2H-2512 with Kelvin stubs, WSL2512 2 mohm and 5 mohm), 1 an adjusted copy of the KiCad footprint (LM5163DDAR: the plain KiCad one leaves 0.20 mm between the VIN / SW pads and the grounded pad).
- Keystone 3557-2 holder drawn (was NOT CHECKED). Three of its figures are not from a drawing: section 2.
- The seven doubtful PASS footprints decided: 4 adjusted (BSC070N10LS5, BSC014N06NS, SQJA36EP, SN74LVC1G74DCUR), 3 moved to a better existing footprint (SRP1265A-100M, PMEG10010ELR, TPS3840PL29DBVR). None kept as it was.
- New library `kicad/dome-a-core/libs/dome-a-local.pretty` (11 footprints), registered in `fp-lib-table`. 15 superseded imports renamed `DO_NOT_USE_...`; 4 imported symbols with unnamed pins renamed `DO_NOT_USE_...`; 9 symbol footprint links updated.
- Correction of the first audit: the onsemi TO-277 figure was misread (anode pad 1.15 along x 1.45 across, copper gap 0.85, not 1.00). Also found: the SQJA36EP import could leave the lead tip off the pad, and its drain land is not Vishay's shape.
- Verdicts now: PASS 83, NOT CHECKED 15, FAIL 0. Read section 4.6 before schematic capture.

## Scope and method

Written 2026-11-30 by the library preparation worker. Scope: every unique part of `state/intent/B*.yaml` (571 components after the 30 Nov intent revision; 98 table rows).
Nothing was added to the schematic or the board. No part was bought or ordered.

- KiCad project: `kicad/dome-a-core/dome-a-core.kicad_pro` (created 28 Nov, 4-layer JLC template, untouched here).
- Project library (written by Copper `parts_import`: 62 LCSC numbers asked, 61 resolved, 1 refused (C587604); 38 footprints and 28 symbols were converted into the project library, the rest were mapped to KiCad's own):
  symbols `kicad/dome-a-core/libs/copper-lcsc.kicad_sym`, footprints `kicad/dome-a-core/libs/copper-lcsc.pretty/` (38 footprints),
  3D models `kicad/dome-a-core/libs/copper-lcsc.3dshapes/`; tables `kicad/dome-a-core/sym-lib-table`, `fp-lib-table` (nickname `copper-lcsc`).
- "Source": **imported** = converted from the LCSC / EasyEDA drawing into the project library; **KiCad standard** = footprint from
  KiCad 10's own library (Copper chose it, or named here by hand); **drawn** = drawn on 30 Nov from the maker's land pattern, in `dome-a-local`;
  **adjusted import** / **adjusted KiCad standard** = a copy in `dome-a-local` with the pads changed as section 2 says; **to draw** = no usable footprint exists yet.
- How each footprint was checked: the `.kicad_mod` was parsed (pad number, position, size, drill, courtyard, fab outline) and compared
  with section 1 of the part's file in `state/datasheets/`, and with the rendered datasheet page where the land pattern is only a drawing.
  Page numbers are datasheet PDF pages in `refs/datasheets/`.
- Verdict: **PASS** = usable as it is (small deviations are listed in the reason); **FAIL** = change or replace before use (section 2 says how);
  **NOT CHECKED** = no datasheet drawing in the repo, or no part chosen.
- Symbol check: the pin numbers and names of every IC symbol were compared with the pin table of its datasheet file by script
  (number by number); differences are only spelling (`INT#` for "INT (active low)") unless the reason says otherwise.
- Courtyard = bounding box of F.CrtYd in the footprint, in the footprint's own orientation (x by y). Body = datasheet maximum unless stated.


Counts: 98 rows. Source: KiCad standard 53, adjusted KiCad standard 1, adjusted import 4, drawn 6, imported 26, to draw 8. Verdict: NOT CHECKED 15, PASS 83.


## 1. Parts table


### A. Power ICs and FETs

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| BQ25756RRVR | C19272232 | U101 | `copper-lcsc:BQ25756RRVR_C19272232` | `copper-lcsc:TQFN-36_L6.0-W5.0-P0.50-BL-EP-1` | imported | **PASS** | 37 pads, 10 + 8 + 10 + 8, pitch 0.5, pin 1 on a 10-pin side, counter-clockwise (ds p.3, p.80). Pads 0.30 x 0.70 (ds land 0.25 x 0.60, p.81), rows 5.0 / 6.0 centre to centre (ds 4.8 / 5.8): toe 0.15 longer. EP pad 37 = 4.5 x 3.5 (ds land 4.6 x 3.6; package pad 4.5 to 4.7 x 3.5 to 3.7): at the package minimum. No thermal vias in the footprint (ds p.81 shows 16). Symbol 37 pins, all match | 5.1 x 6.1 x 1.0 | 7.20 x 6.20 |
| LM5123QRGRRQ1 | C3188675 | not in V7 (V5 refs: U1202) | `copper-lcsc:LM5123QRGRRQ1_C3188675` | `copper-lcsc:VQFN-20_L3.5-W3.5-P0.50-BL-EP2.1` | imported | **PASS** | 21 pads, 5 per side, pitch 0.5, counter-clockwise. Pads 0.28 x 0.80 (ds 0.24 x 0.60, p.46), rows 3.5 centre to centre. EP pad 21 = 2.05 x 2.05 (ds 2.05, p.46). Symbol names pad 21 "GND" (ds: EP, to the analog ground plane, p.5). No thermal vias | 3.65 x 3.65 x 1.0 | 4.82 x 4.82 |
| LM74910QRGERQ1 | C22427891 | not in V7 (V5 refs: U1201) | `copper-lcsc:LM74910QRGERQ1_C22427891` | `copper-lcsc:VQFN-24_L4.0-W4.0-P0.50-BL-EP2.1` | imported | **PASS** | 25 pads, 6 per side, pitch 0.5. Pads 0.30 x 0.60 at 3.79 row spacing (ds 0.25 x 0.60 at 3.8, p.49). EP pad 25 = 2.1 x 2.1 (ds 2.1, p.49). Pad 25 is RTN: solder to an isolated island with NO net (ds p.4), symbol pin 25 "RTN" is there for that | 4.1 x 4.1 x 1.0 | 4.90 x 4.90 |
| TPS56837RPAR | C22428366 | U1001 | `copper-lcsc:TPS56837RPAR_C22428366` | `copper-lcsc:VQFN-10_L3.0-W3.0-P0.50-TPS56838RPAR` | imported | **PASS** | HotRod pattern, not a generic QFN-10: every pad compared with the rendered land pattern RPA0010A (p.32): pins 1 to 4 0.25 x 0.60 at 0.5 pitch 1.4 from centre; 5, 7, 10 at 0.93 / 0.87 off centre; pin 6 0.25 x 1.8 (ds 1.7); pin 9 0.4 x 2.1; pin 8 bar + 3 fingers. All within 0.1 mm. Anchor is 0.06 mm off the package centre. No exposed pad (ds p.3). Symbol 10 pins match | 3.1 x 3.1 x 1.0 | 4.00 x 4.01 |
| LM74502DDFR | C3236215 | not in V7 (V5 refs: U301 U401 U431 U601) | `copper-lcsc:LM74502DDFR_C3236215` | `copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BL` | imported | **PASS** | 8 pads, pitch 0.65, 4 + 4, counter-clockwise. Pads 0.45 x 0.90 at 2.52 row spacing (TI DDF0008A land 0.45 x 1.05 at 2.6, lm74700-q1.pdf p.31; lm74502.pdf p.28): 0.11 less toe. Symbol 8 pins match | 2.9 x 2.8 x 1.1 | 3.42 x 3.92 |
| LM5163DDAR | C2873264 | not in V7 (V5 refs: U701) | `copper-lcsc:LM5163DDAR_C2873264` | `dome-a-local:TI_DDA0008B_HSOIC-8_3.9x4.9mm_P1.27mm_EP2.85x4.9mm_Mask2.71x3.4mm` | adjusted KiCad standard | **PASS** | FIXED 30 Nov. TI DDA0008B land pattern (lm5163.pdf p.37, rendered): 8 x 1.55 x 0.6, pitch 1.27, rows 5.4 centre to centre, thermal pad copper 2.95 x 4.9 with a 2.71 x 3.4 mask opening; package pad 2.11 to 2.71 x 2.8 to 3.4, pin 1 top left, counter-clockwise (p.36). KiCad `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm` was checked first: 9 pads, numbering, pitch 1.27, pad 9 copper 2.95 x 4.9, mask 2.71 x 3.4 all match, but its lead pads are 1.775 long on 5.125 centres, which leaves 0.20 mm between them and the pad 9 copper (TI: 0.45). Pin 2 is VIN (PV leg, up to 87 V) and PRT-016 asks 0.5 mm on PV nets. So the footprint used is a copy of the KiCad one with TI's lead pads (1.55 x 0.6 at +/-2.70) and pad 9 copper 2.85 x 4.9 (TI note 9 lets the metal vary for creepage): 0.50 mm to the lead pads. Mask opening 2.71 x 3.4 and paste (4 x 1.09 x 1.37) unchanged. No thermal vias in it: add at layout (0.2 mm on a 1.3 grid, p.37). Symbol 9 pins match; its footprint link was updated | 5.0 x 6.2 x 1.7 | 7.46 x 5.40 |
| LM74700QDBVRQ1 | C2941042 | U302 U303 U304 U322 U323 U324 U405 U406 U435 U436 U1002 | `Power_Management:LM74700` | `Package_TO_SOT_SMD:SOT-23-6` | KiCad standard | **PASS** | 6 pads, pitch 0.95, pads 1.325 x 0.6, outer span 3.6 (ds land 1.1 x 0.6 at 2.6 rows = 3.7, p.34). Symbol pins 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE = DBV table (p.3). The datasheet file recommends the 8-pin DDF for spacing; the intent uses the DBV | 3.05 x 3.0 x 1.45 | 4.10 x 3.40 |
| TPS16630PWPR | C1849461 | not in V7 (V5 refs: U1301 U1302) | `copper-lcsc:TPS16630PWPR_C1849461` | `Package_SO:HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm` | KiCad standard | **PASS** | FIXED 30 Nov, swapped to the KiCad footprint. TI PWP0020T land pattern (tps1663.pdf p.42, rendered): 20 x 1.5 x 0.45, pitch 0.65, rows 5.8 centre to centre, pad copper 3.4 x 6.5 with a 2.96 x 2.96 mask opening; package pad 2.16 to 2.96 x 2.21 to 2.96, leads 0.19 to 0.30 wide, 6.2 to 6.6 across (p.41). KiCad footprint: 20 x 1.575 x 0.40 on 5.725 centres (span over the pads 7.30 = TI 7.30, inner gap 4.15 against 4.30), pitch 0.65, pad 21 copper 3.4 x 6.5, mask 2.96 x 2.96, paste 2.39 x 2.39. Lead pads 0.05 narrower than TI draws, still wider than the widest lead. 0.375 mm between lead pads and the pad 21 copper. Pin 1 top left, counter-clockwise. No un-numbered pads, anchor at the centre. Symbol 21 pins match; its footprint link was updated. Thermal vias: `_ThermalVias` variant exists, or add at layout | 6.6 x 6.6 x 1.2 | 7.80 x 7.00 |
| TPS2553DBVR | C55266 | U1401 | `copper-lcsc:TPS2553DBVR_C55266` | `copper-lcsc:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR` | imported | **PASS** | 6 pads 1.1 x 0.6, pitch 0.95, rows 2.7 (ds 1.1 x 0.6 at 2.6, p.37). Counter-clockwise; drawn rotated 180 deg against KiCad's own SOT-23-6 (pin 1 at lower right). Symbol 6 pins match | 3.05 x 3.0 x 1.45 | 4.30 x 3.61 |
| BSC070N10LS5ATMA1 | C3278731 | Q101 Q102 Q103 Q104 Q201 | `copper-lcsc:BSC070N10LS5ATMA1_C3278731` | `dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm` | adjusted import | **PASS** | Doubtful point decided 30 Nov: ADJUSTED. Infineon "TDSON-8: Boardpads" (bsc070n10ls5.pdf p.11, rendered): drain copper 4.41 x 4.55 with 0.80 slots, source / gate pads 0.50 x 0.65, 1.25 between the drain copper and the pad row, overall 6.45 centred on the package (so Infineon's pad row starts 2.575 from the centre). Footprint: pads 1 to 4 shortened from 1.30 to 0.90 (now y 2.569 to 3.469, 0.749 wide); drain copper unchanged (4.56 wide, to y 1.263): gap 1.31 (was 0.91). Pads 5 to 8 and the big pad (numbered 8) untouched. Pads 1 to 3 source, 4 gate, 5 to 8 + pad drain = ds p.1; symbol S = 1, 2, 3; G = 4; D = 5 to 8; footprint link updated. These FETs see 52 V steady, 87 V in a surge | 5.35 x 6.1 x 1.2 | 5.90 x 7.44 |
| BSC014N04LS | C2760081 | Q1001 | `copper-lcsc:BSC014N04LS_C2760081` | `copper-lcsc:TDSON-8_L5.1-W5.9-LS6.2-P1.20-BL-EP` | imported | **PASS** | TDSON-8 FL pattern with the merged source bar (second pad "1", 3.5 x 0.75, over pads 1 to 3) and the drain pad + four tabs (pad 8 twice) as in Infineon's figure (p.11). Pads 1 to 3 source, 4 gate, 5 to 8 drain = ds p.1. Drain to source gap 0.71 (ds 1.0): fine at 5 V. Symbol S = 1, 2, 3; G = 4; D = 5 to 8 | 5.35 x 6.42 x 1.2 | 5.71 x 8.00 |
| BSC014N06NS | C113391 | not in V7 (V5 refs: Q302) | `copper-lcsc:BSC014N06NS_C113391` | `dome-a-local:Infineon_PG-TDSON-8-FL_BSC014N06NS_Drain4.4mm` | adjusted import | **PASS** | Doubtful point decided 30 Nov: ADJUSTED. Infineon "TDSON-8 Fused Leads: Boardpads" (bsc014n06ns.pdf p.12, rendered): drain copper 4.41 x 4.55, 1.00 to the source pads, source pads 1.10 long (0.50 wide, fused by a 3.20 x 0.50 bar); outline p.11: E1 3.40 to 3.76, D 4.80 to 5.35, E 5.70 to 6.10. Footprint: drain land (pad 5) lengthened 0.30 toward the sources: 4.40 x 4.40, gap 1.00 (was 4.40 x 4.10, gap 1.30). The land now passes the worst-case package drain metal by 0.24 mm instead of falling 0.06 short. Sources stay four separate pads 0.50 x 1.00; drain is ONE pad numbered 5 and the symbol has the same five pins (footprint link updated). Anchor is still the pad-pattern centre, 0.88 mm off the body centre | 5.35 x 6.1 x 1.2 | 5.59 x 6.91 |
| SQJA36EP-T1_GE3 | C2761031 | not in V7 (V5 refs: Q301 Q601 Q602 Q1201 Q1202) | `copper-lcsc:SQJA36EP-T1_GE3_C2761031` | `dome-a-local:Vishay_PowerPAK_SO-8L_SQJA36EP_L6.73mm` | adjusted import | **PASS** | Doubtful point decided 30 Nov: ADJUSTED. Vishay "Recommended Land Pattern PowerPAK SO-8L Single Short Ear" (sqja36ep.pdf p.8, rendered): 6.73 overall, ear 5.3 x 0.71, body 3.96 x 3.48, lead pads 0.68 x 1.1 on 1.27, so 1.44 from the drain land to the lead pads. Outline p.7: z2 0.99 to 1.19, L1 0.92 to 1.22, L 0.62 to 0.82: the lead foot ends up to 1.19 + 1.22 = 2.41 from the drain pad edge. The import had the lead pads 1.09 to 2.19 from the drain land (6.44 overall): in the worst case the foot tip was about 0.2 mm off the pad. Footprint now: pads 1 to 4 moved 0.29 outward (1.38 to 2.48 from the drain land, 6.73 overall); pin 1 silkscreen dot moved clear of pad 1; courtyard extended. Drain land (pad 5) is the import's shape, 4.25 long with a 5.09 wide bar at the far end and 5.39 wide ears at mid body rather than Vishay's single 5.3 x 0.71 ear: all drain copper, it covers the package pad (D2 4.06 max x E3 3.68 max). Pads 1 to 3 source, 4 gate, 5 drain; symbol the same; footprint link updated | 5.0 x 6.25 x 1.1 | 5.90 x 7.24 |
| NTMFS5C670NLT1G | C179626 | Q305 Q306 Q307 Q325 Q326 Q327 Q403 Q404 Q405 Q408 Q433 Q434 Q435 Q438 | `copper-lcsc:NTMFS5C670NLT1G_C179626` | `copper-lcsc:DFN-5_L6.1-W5.1-P1.27-BL` | imported | **PASS** | Matches onsemi's soldering footprint (case 488AA, p.6) to 0.02 mm: pads 1 to 4 0.75 x 1.00 at 1.27 pitch, drain land 5.55 wide x 4.53 long, gap 0.985 (ds 0.965). Pins 1 to 3 source, 4 gate, 5 drain (style 1, p.6). Symbol the same five pins. Anchor is the pad-pattern centre | 5.3 x 6.3 x 1.1 | 6.06 x 7.02 |
| NX138BKVL | C551589 | Q105 Q1701 | `Transistor_FET:Q_NMOS_GSD` | `copper-lcsc:TO-236AB_L2.9-W1.3-P0.95-LS2.3-BR` | imported | **PASS** | SOT-23: pads 1 and 2 on one side 1.9 apart, pad 3 opposite; 1.4 x 0.6 pads, outer span 3.5 (Nexperia reflow footprint 3.3, p.12). Pin 1 gate, 2 source, 3 drain (ds p.2) = symbol Q_NMOS_GSD. Drawn rotated 180 deg against KiCad's SOT-23 | 3.0 x 2.5 x 1.1 | 4.00 x 3.40 |

### B. Connectors, fuses and holders

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| Molex 39-30-1040 | C293510 | J301 J321 | `Connector_Generic:Conn_02x02_Top_Bottom` | `copper-lcsc:CONN-TH_39301040` | imported | **PASS** | Mini-Fit Jr 5569-04A2 hole layout (drawing p.1): 4 holes drill 1.80 (ds 1.80 +/-0.05) on 4.20 x 5.50, one peg hole 3.00 on the centre line 7.30 in front of the circuit 1 row (ds 7.30 +/-0.08, peg 2.10 from each column). Circuits 1, 2 in the row nearest the peg, circuit 1 at the right seen from the component side with the mating face down; 3 above 1. Pads 3.0 round. Body outline 9.65 x 12.85 (ds 9.6 x 12.8) | 9.6 x 12.8 x 9.6 | 10.26 x 21.39 |
| Molex 39-30-1060 | TBD | J201 | `Connector_Generic:Conn_02x03_Top_Bottom` | `Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against the drawing (p.1): 6 holes drill 1.80 on 4.20 pitch, rows 5.50 apart, two 3.00 peg holes 8.40 apart (dim B) 7.30 in front of the circuit 1 row; circuits 1 to 3 in the row nearest the pegs, 4 above 1. Pads 2.7 x 3.7 oval. Body 13.8 x 12.8 (ds A = 13.8) | 13.8 x 12.8 x 9.6 | 14.81 x 22.25 |
| Molex 43045-0200 | C122431 | not in V7 (V5 refs: J1301 J1302) | `Connector_Generic:Conn_01x02 (pins 1, 2 = pads 1, 2). Imported symbol renamed copper-lcsc:DO_NOT_USE_430450200_C122431` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal` | KiCad standard | **PASS** | FIXED 30 Nov, swapped to the KiCad footprint. Molex SD-43045-001 p.1, "PCB LAYOUT: 2 CKT HEADER" (rendered): 2 holes dia 1.02 +/-0.05, 3.00 +/-0.10 apart, one peg hole dia 3.00 +/-0.05 on the same line, 4.32 +/-0.08 from the circuit 1 hole; circuit 1 is the hole nearer the peg. KiCad footprint: pad 1 at (0, 0) and pad 2 at (0, 3.00), drill 1.02; un-plated hole 3.00 at (0, -4.32). Pads 1.5 dia (0.24 ring, Molex gives no pad size). Body outline 9.91 deep (drawing 9.91) | 6.65 x 9.91 x 7.37 (8.77 over the latch ramp) | 8.16 x 13.67 |
| Molex 43045-0400 | C122413 | not in V7 (V5 refs: J1201) | `Connector_Generic:Conn_02x02_Top_Bottom` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0400_2x02_P3.00mm_Horizontal` | KiCad standard | **PASS** | 4 holes drill 1.02 on 3.00 x 3.00, one 3.00 peg hole 4.32 in front of the circuit 1 row and 1.50 off the column (ds "4 CKT HEADER": 4.32 +/-0.08, 1.50 +/-0.05). Circuits 1, 2 in the row nearest the peg, circuit 1 at the right seen from the component side with the mating face down, 3 above 1, 4 = last circuit | 9.65 x 9.91 x 7.37 (8.77 over the latch ramp) | 11.16 x 13.67 |
| Molex 43045-1401 | C587604 | not in V7 (V5 refs: J1001) | `Connector_Generic:Conn_02x07_Top_Bottom` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-1400_2x07_P3.00mm_Horizontal` | KiCad standard | **PASS** | Copper import refused (EASYEDA_UNAVAILABLE: LCSC has no drawing). 43045-1401 is the gold finish of 43045-1400 on the same drawing (finish table p.1), so the KiCad 43045-1400 footprint applies: 14 holes drill 1.02, 3.00 pitch, rows 3.00 apart, two 3.00 peg holes 13.70 apart (C), 2.15 from the last-circuit column, 4.32 in front of the circuit 1 row; circuits 1 to 7 in the row nearest the pegs, 8 above 1, 14 = last circuit. All as drawn | 24.65 x 9.91 x 7.37 (8.77 over the latch ramp) | 26.16 x 13.67 |
| BM02B-GHS-TBT | TBD | J101 J102 J402 J432 | `Connector_Generic_MountingPin:Conn_01x02_MountingPin` | `Connector_JST:JST_GH_BM02B-GHS-TBT_1x02-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 5.75 x 4.05 x 4.25 (7.3 mated) | 6.96 x 6.60 |
| BM04B-GHS-TBT | TBD | not in V7 (V5 refs: J1601) | `Connector_Generic_MountingPin:Conn_01x04_MountingPin` | `Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 8.25 x 4.05 x 4.25 (7.3 mated) | 9.46 x 6.60 |
| BM05B-GHS-TBT | TBD | J1401 | `Connector_Generic_MountingPin:Conn_01x05_MountingPin` | `Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 9.50 x 4.05 x 4.25 (7.3 mated) | 10.70 x 6.60 |
| BM06B-GHS-TBT | TBD | J1701 | `Connector_Generic_MountingPin:Conn_01x06_MountingPin` | `Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 10.75 x 4.05 x 4.25 (7.3 mated) | 11.96 x 6.60 |
| BM07B-GHS-TBT | TBD | J1402 | `Connector_Generic_MountingPin:Conn_01x07_MountingPin` | `Connector_JST:JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical` | KiCad standard | **PASS** | No LCSC number in the intent. KiCad footprint against JST's top-entry board layout (jst_gh.pdf p.2): signal pads 0.6 x 1.7 on 1.25 pitch (ds 0.6 wide, 3.9 to 5.6 from the far edge of the side pads), two side pads 1.0 x 2.8 with the inner edge 1.35 from the end signal pad centre (ds 1.0, 2.8, 1.35). No. 1 circuit at the right with the signal pads at the top (top entry; the side-entry part is the other way round). Side pads are "MP": tie to GND or leave, a layout decision | 12.00 x 4.05 x 4.25 (7.3 mated) | 13.20 x 6.60 |
| HRO TYPE-C-31-M-12 | C165948 | not in V7 (V5 refs: J1801) | `Connector:USB_C_Receptacle_USB2.0_16P` | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | KiCad standard | **PASS** | Pad order left to right A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12 = drawing. Pads 0.3 wide (8) and 0.6 wide (4) on a 0.5 grid, 1.45 long; two locating holes 0.65 at 5.78 apart (ds dia 0.60, 5.78); four shell slots at 8.64 x 4.18 (ds 8.65, 4.18). End pads sit at +/-3.25 and +/-2.45; the drawing reads 6.40 and 4.80 across (+/-3.20, +/-2.40) at the resolution rendered: 0.05 mm on 0.6 mm pads. Part sits at the board edge ("PCB EDGE" line). Symbol: 16 contacts + shield | 8.94 x 7.35 x 3.26 | 10.64 x 9.42 |
| 0451010.MRL | C44479 | F201 | `Device:Fuse` | `Fuse:Fuse_Littelfuse-NANO2-451_453` | KiCad standard | **PASS** | FIXED 30 Nov, swapped to the KiCad footprint. Littelfuse 451/453 "Recommended pad layout" (p.4, rendered): pads 1.96 x 3.15, 2.95 between them, 6.86 overall; body 6.10 +/-0.20 x 2.69 +/-0.25 x 2.69 +/-0.25, caps 1.45. KiCad footprint: two pads 1.96 x 3.15 at +/-2.455: gap 2.95, overall 6.87. Fab outline 6.10 x 2.69. No polarity. `Device:Fuse` pins 1, 2 | 6.3 x 2.94 x 2.94 | 7.38 x 3.66 |
| Keystone 3557-2 (holder for Littelfuse 0891010.NXS) | C3661987 is the fuse only; holder not at JLC | F301 F321 F401 F431 | `Device:Fuse` | `dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini` | drawn | **PASS** | DRAWN 30 Nov from the Keystone catalogue page (keystone_3568.pdf p.1 = catalogue p.42, the 3557-2 block rendered at 400 dpi): mounting detail 4 holes dia .063 [1.60] on .530 [13.5] x .134 [3.4]; body .780 [19.8] x .265 [6.8], .290 [7.4] tall, pins .110 [2.8] below the board, pin .062 [1.57] wide. Footprint: 4 plated holes drill 1.60 at (+/-6.75, +/-1.70). The two holes 3.4 apart at one end are the two legs of ONE clip (clip drawing keystone_3557.pdf: legs 3.40 apart): pads 1, 1 at the left end, 2, 2 at the right. Fab outline 19.8 x 6.8; courtyard 0.25 outside it, which covers the fuse body (10.9 x 3.8, littelfuse_lpmini_0891.pdf p.2, drawn on Dwgs.User); silkscreen outline 0.45 mm clear of the pads. Cmts.User box and text: keep-out for fingers / the fuse puller. NOT from a drawing: (a) the hole pattern is taken as centred in the body (drawn so, not dimensioned; the pins scale to 3.1 mm from each end); (b) pad diameter 2.6 (0.5 mm ring) is a layout choice; (c) the 3 mm puller margin is advisory. Still open: Keystone names the "897 series", the fuse sheet says 0891 (fuses_lowprofile.md concern 2), and the seated height is on no drawing. `Device:Fuse` pins 1, 2. Hand-fitted, not at JLC | 19.8 x 6.8 x 7.4 (fuse seated: 8.4 to 15.0, not on any drawing) | 20.30 x 7.30 |
| Molex 39-30-1020 (was "B-pack port header, part TBD") | C240832 | J401 J431 | `Connector_Generic:Conn_01x02` | `Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal (candidate)` | KiCad standard | **PASS** | 3 Dec: part now named in B04 (J401, J431). KiCad footprint against Molex SD-5569-002 p.1 "recommended hole layout" for 5569-02A2: 2 holes 1.80 +/-0.05 on 5.50 +/-0.10, one 3.00 peg 7.30 +/-0.08 in front of circuit 1 on the same column; circuit 2 above 1. KiCad: pads 1 (0, 0), 2 (0, 5.5), drill 1.8, NPTH 3.0 at (0, -7.3). Pads 2.7 x 3.7 oval (Molex gives no pad). EasyEDA C240832 agrees (holes 1.80 on 5.50, peg 7.30 from circuit 1). Section 2 | 5.4 x 12.8 x 9.6 | 6.49 x 22.34 |
| SWD header 1x4 pads (not populated) |  | not in V7 (V5 refs: J1802) | `Connector_Generic:Conn_01x04` | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | KiCad standard | **PASS** | Generic KiCad footprint, exists; no datasheet part. Pad order is the intent's own | 10.16 x 2.54 x 0 (empty) | 3.54 x 11.16 |

### C. Inductors, bulk capacitors and shunts

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| SRP1265A-100M | C840531 | L101 | `Device:L` | `copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M` | imported | **PASS** | Doubtful point decided 30 Nov: use the footprint of the 6.8 uH part (same series, same case) for both. Bourns "Recommended Layout" (srp1265a.pdf p.1, rendered): 14.2 overall, 8.0 between the pads, 5.0 across, so pads 3.1 x 5.0; body 13.5 +/-0.5 x 12.5 +/-0.3. Footprint: pads 3.5 x 5.0 at +/-5.75: gap 8.0, overall 15.0 (0.4 mm more toe each end). The first import (4.185 x 5.5, gap 6.6: 0.7 mm further under the body) is renamed DO_NOT_USE. No polarity | 14.0 x 12.8 x 6.5 | 15.52 x 13.15 |
| SRP1265A-6R8M | C2041326 | not in V7 (V5 refs: L1201) | `Device:L` | `copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M` | imported | **PASS** | Pads 3.5 x 5.0, gap 8.0, overall 15.0 (ds 3.1 x 5.0, gap 8.0, overall 14.2, p.1): 0.4 mm more toe each end. No polarity | 14.0 x 12.8 x 6.5 | 15.52 x 13.15 |
| MWSA1004S-3R3MT | C408483 | L1001 | `Device:L` | `dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm` | drawn | **PASS** | FIXED 30 Nov, new footprint drawn. Sunlord table row MWSA1004S (mwsa1004s.pdf p.2, rendered): land I 4.1, H 4.1, J 5.4 (typ); A 10.0 +/-0.3, B 11.0 +/-0.5, C 3.8 +/-0.2, terminals D 2.0 +/-0.5, E 3.0 +/-0.5. Footprint: two pads 4.1 x 4.1 at +/-4.75 (gap 5.4, overall 13.6); a 2.5 mm terminal on an 11.5 mm body reaches 3.25 from centre, pad inner edge is at 2.70. Fab outline 11.0 x 10.0, courtyard 0.25 outside the pads (x) and the largest body (y), silkscreen clear of the pads by 0.29. No polarity. 3D model of the import kept. `Device:L` pins 1, 2 | 10.3 x 11.5 x 4.0 | 14.10 x 10.80 |
| SRN6045TA-470M | C5151734 | not in V7 (V5 refs: L701) | `Device:L` | `copper-lcsc:IND-SMD_L6.0-W6.0` | imported | **PASS** | Pads 2.2 x 5.72, gap 2.8, overall 7.2 (Bourns layout: 1.8 x 5.1, overall 6.5 so gap 2.9, p.1): 0.35 mm more toe each end. Part terminals 1.9 x 4.8. No polarity | 6.3 x 6.3 x 4.55 | 7.70 x 6.86 |
| AOTA-B201610S3R3-101-T | C42411119 | not in V7 (V5 refs: L801) | `Device:L` | `dome-a-local:L_Abracon_AOTA-B201610S_Pad1-Dot` | drawn | **PASS** | FIXED 30 Nov, new footprint drawn. Abracon p.4 (rendered): land pattern two pads 1.00 x 1.60 with 1.00 between them; body 2.00 +/-0.20 x 1.60 +/-0.20, 1.00 max, terminals 0.60 +/-0.20; white ink dot at the "+" end (top view: dot in the corner of that end). Footprint: pads 1.0 x 1.6 at +/-1.0, same geometry and same supplier orientation as the import, with the two numbers swapped: PAD 1 IS THE DOT END (+x), pad 2 the other. Silkscreen dot beside pad 1 (0.35 mm clear of it), fab-layer dot inside the body at the pad 1 end. Now agrees with intent B08 (L801 pad 1 = dot end = MCU_DVDD). `Device:L` pins 1, 2. Tape orientation (p.6) against the placement rotation still has to be looked at in the fab preview | 2.2 x 1.8 x 1.0 | 3.50 x 2.30 |
| 100SXV15M | C542593 | C101 C102 C103 C104 C105 C106 C107 | `Device:C_Polarized (pin 1 = "+" = pad 1, the chamfered end; pin 2 = pad 2). Imported symbol renamed copper-lcsc:DO_NOT_USE_100SXV15M_C542593` | `copper-lcsc:CAP-SMD_BD8.0-L8.3-W8.3-LS9.3-FD` | imported | **PASS** | Panasonic gives no land pattern, only the terminals (p.1): span C 9.0, gap P 3.2, width R 0.8 to 1.1, base 8.3 x 8.3. Pads 4.6 x 1.6, gap 2.85, overall 12.05: cover the terminals. Pad 1 is at the chamfered end with the silkscreen "+", = positive end on the drawing (p.1). KiCad `Capacitor_SMD:CP_Elec_8x11.9` is an equal alternative. 12.0 mm tall | 8.5 x 8.5 x 12.0 | 12.56 x 8.96 |
| 35SVPF39M | C189474 | C127 C137 C128 C138 | `Device:C_Polarized` | `Capacitor_SMD:CP_Elec_8x6.9` | KiCad standard | **PASS** | Case E7: base 8.3 x 8.3 (p.1). Pads 4.15 x 1.9, gap 2.8, overall 11.1; pad 1 = "+" at the chamfered end (KiCad convention = Panasonic drawing). No Panasonic land pattern in the repo; terminal dimensions taken from the same E7 row of the SXV sheet (span 9.0, gap 3.2, width 0.6 to 0.8) | 8.5 x 8.5 x 7.0 | 11.60 x 8.80 |
| HMK325C7475KN-TE | C697607 | C108 C109 C110 C111 C1209 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210. Body 3.2 +/-0.3 x 2.5 +/-0.2, 2.1 max thick (p.1, p.2). Maker land pattern not in the repo | 3.5 x 2.7 x 2.1 | 4.60 x 3.20 |
| HMK325B7225KN-T | C92775 | not in V7 (V5 refs: C136 C701 C702 C703) | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210. 2.1 max thick (p.1, p.2). Maker land pattern not in the repo | 3.5 x 2.7 x 2.1 | 4.60 x 3.20 |
| GRM32ER71E226KE15L | C21397 | C1002 C1003 C1004 C1005 | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210. Body 3.2 +/-0.3 x 2.5 +/-0.2 x 2.5 +/-0.2 (p.1): 2.7 mm tall. Maker land pattern not in the repo | 3.5 x 2.7 x 2.7 | 4.60 x 3.20 |
| CL31B106KBHNNNE | C89632 | C122 C123 C124 C125 C503 C504 C505 C506 C1007 C1008 C1009 C1015 C1016 | `Device:C` | `Capacitor_SMD:C_1206_3216Metric` | KiCad standard | **PASS** | Generic 1206. Body 3.2 +/-0.2 x 1.6 +/-0.2 x 1.6 +/-0.2. Land pattern NOT FOUND in the files read (cl31b106kbhnnne.md section 9) | 3.4 x 1.8 x 1.8 | 4.60 x 2.30 |
| CSS2H-2512R-1L00F | C4175647 | JP101 JP103* JP104* JP302* JP322* R501 JP401* JP431* JP1002 JP1201 | `Device:R (pins 1, 2, as the intent has it: the Kelvin stubs carry the same pad numbers 1 and 2, no 4-pin symbol needed)` | `dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin` | drawn | **PASS** | FIXED 30 Nov, new footprint drawn. Bourns "Recommended Pad Layout" (css2h-2512.pdf p.2, rendered, and the figure at 400 dpi): solder pads 1.80 x 3.40 with 3.40 between them; sense terminals leave the inner edge of each pad at mid height; part 6.35 +/-0.15 x 3.05 +/-0.20, element 3.00 ref. Footprint: pads 1.80 x 3.40 at +/-2.60 (gap 3.40, overall 7.00), plus two copper-only stubs 1.45 x 0.40 (no mask opening, no paste, numbered 1 and 2 like the pad they join) running from the inner pad edges at y = 0 to 0.30 from the centre, 0.60 apart. Stub width, length and spacing are scaled from the figure (98 px/mm), Bourns does not dimension them. The sense pair is routed from the stub ends. The intent keeps pins [1, 2] | 6.5 x 3.25 x 0.78 | 7.50 x 3.90 |
| WSL25122L000FEA | C844899 | not in V7 (V5 refs: R401 R431) | `Device:R (pins 1, 2)` | `dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049` | drawn | **PASS** | FIXED 30 Nov, new footprint drawn. Vishay "Solder pad dimensions" (wsl.pdf p.2), read on the RENDERED page: for WSL2512 the cells a = 0.120 (3.05) and l = 0.050 (1.27) are merged over the 0.0005 to 0.00099 and the 0.001 to 0.0049 ohm rows, b = 0.145 (3.68) over all four rows; T = 2.21 +/-0.254 for 0.001 to 0.0049 ohm; L 6.35, W 3.18, H 0.635 (each +/-0.254). So 3.05 / 3.68 / 1.27 is confirmed for the 2 mohm part. Footprint: pads 3.05 x 3.68 at +/-2.16 (gap 1.27, overall 7.37). No tap stubs (Vishay only sketches "typical sensing traces" from the inner pad edges): route the sense pair from the inner edges | 6.6 x 3.43 x 0.89 | 7.87 x 4.18 |
| WSL25125L000FEA | C844900 | R101 R102 | `Device:R (pins 1, 2)` | `dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069` | drawn | **PASS** | FIXED 30 Nov, new footprint drawn. Vishay "Solder pad dimensions" (wsl.pdf p.2, rendered page), WSL2512 row 0.005 to 0.0069 ohm: a = 0.083 (2.11), b = 0.145 (3.68), l = 0.125 (3.18); T = 1.19 +/-0.254; L 6.35, W 3.18, H 0.635 (each +/-0.254). Footprint: pads 2.11 x 3.68 at +/-2.645 (gap 3.18, overall 7.40). Route the sense pair from the inner pad edges (p.2 sketch) | 6.6 x 3.43 x 0.89 | 7.90 x 4.18 |

### D. Diodes and small semiconductors

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| PMEG10010ELR / PMEG10010ELRX | C179426 | D101 D102 | `Device:D_Schottky` | `Diode_SMD:Nexperia_CFP3_SOD-123W` | KiCad standard | **PASS** | Doubtful point decided 30 Nov: swapped to the KiCad footprint. Nexperia Fig. 17 (pmeg10010elr.pdf p.10, rendered): solder lands 1.2 x 1.2 on 2.8 centres (the 2.9 next to it is the step of the occupied area), paste 1.1, resist 1.4, occupied area 4.4 x 2.1. KiCad footprint: lands 1.2 x 1.2 at +/-1.4 (2.8 centres, 4.0 overall), courtyard 4.5 x 2.2. The import had the lands on 3.27 centres. Pad 1 = cathode (silkscreen bar at pad 1) = ds p.2 "pin 1 = K" = `Device:D_Schottky` pin 1 K. The intent uses two spellings of one LCSC part | 2.8 x 1.9 x 1.1 (3.7 over the leads) | 4.50 x 2.20 |
| FSV12100V | C895434 | D103* D104* D107 | `Device:D_Schottky_AAK (pins 1 A, 2 A, 3 K = pads 1, 2 small, 3 large). Imported symbol renamed copper-lcsc:DO_NOT_USE_FSV12100V_C895434` | `Package_TO_SOT_SMD:TO-277A` | KiCad standard | **PASS** | FIXED 30 Nov, swapped to the KiCad footprint. onsemi CASE 340BQ "Recommended mounting footprint" (fsv12100v.pdf p.4) re-read at 300 dpi; the first audit had two readings wrong. Anode pads are 1.15 ALONG the part x 1.45 min ACROSS it, on a 2.10 pitch; cathode pad 4.65 min along x 4.15 min across; "1.00" is the offset of the cathode pad centre from the package centre line and "2.75" the offset of the anode pad centres on the other side, so the copper gap is 2.75 - 0.575 - (4.65 / 2 - 1.00) = 0.85 (not 1.00). Package: D 6.35 to 6.65, E 4.75 max, lead width b 1.10 to 1.40, pitch e 2.00 to 2.20, pad D2 4.23 to 4.90 x E2 3.25 to 3.70. KiCad TO-277A: anode pads 1.27 along x 1.40 across on 2.08, cathode pad 4.72 along x 4.80 across, centres 1.04 and 2.765 from the anchor, gap 0.81. Every figure within 0.06 mm of onsemi; the anode pad is 0.05 under the 1.45 minimum width but equals the widest lead (1.40). Pads 1, 2 = anode, 3 = cathode = ds p.1. Both refs are DNP | 6.65 x 4.75 x 1.2 | 5.30 x 7.30 |
| 5.0SMDJ54CA/TR13 | C522701 | D201 | `Device:D_TVS` | `Diode_SMD:D_SMC` | KiCad standard | **PASS** | Bidirectional, no polarity. Brightking gives no land pattern (5.0smdj54ca.md section 1): pads checked against the body: 2.5 x 3.3, gap 4.3, span 9.3 for a part 7.75 to 8.13 over the leads, lead width 2.90 to 3.20 (p.2). The pulse rating assumes 8 x 8 mm of copper on each terminal (Note 2, p.1): a layout matter, not a footprint one | 7.11 x 6.22 x 2.8 (8.13 over the leads) | 9.80 x 6.70 |
| SMDJ15CA | C224065 | not in V7 (V5 refs: D401 D431) | `Device:D_TVS` | `Diode_SMD:D_SMC` | KiCad standard | **PASS** | Bidirectional, no polarity. Littelfuse SMDJ solder pads (smdj_littelfuse.pdf p.5, inch table): pad >= 2.39 long, >= 3.28 wide, gap <= 4.19. Footprint 2.5 x 3.3, gap 4.3: the gap is 0.11 over the maximum, the leads are still covered | 7.11 x 6.22 x 2.8 (8.13 over the leads) | 9.80 x 6.70 |
| SMDJ16A | C310106 | D306 D326 D301 D401 D431 D1204 | `Device:D_Zener (pin 1 = K)` | `Diode_SMD:D_SMC` | KiCad standard | **PASS** | Unidirectional: pad 1 = cathode = the banded end (KiCad convention; the datasheet does not number the terminals). Same body and pads as above. Brightking gives no land pattern | 7.11 x 6.22 x 2.8 (8.13 over the leads) | 9.80 x 6.70 |
| SMBJ58A-13-F | C135085 | not in V7 (V5 refs: D703) | `Device:D_Zener (pin 1 = K)` | `Diode_SMD:D_SMB` | KiCad standard | **PASS** | Pads 2.5 x 2.3 at 4.30 centres, gap 1.80, span 6.80 = Diodes Inc suggested pad layout exactly (p.6). Unidirectional: pad 1 = cathode = band (terminals are not numbered in the datasheet) | 4.57 x 3.94 x 2.5 (5.59 over the leads) | 7.30 x 4.50 |
| PESD5V0S1BL,315 | C84374 | D1701* D1702 D1703 D1704* | `Device:D_TVS` | `Diode_SMD:D_SOD-882` | KiCad standard | **PASS** | FIXED 30 Nov, swapped to the KiCad footprint. Nexperia Fig. 10 (pesd5v0s1bl.pdf p.8, rendered): solder lands 0.4 x 0.7 on a 0.7 pitch, paste 0.3 x 0.6, solder resist 0.5 x 0.8, occupied area 1.3 x 0.9. KiCad footprint: lands 0.4 x 0.7 at +/-0.35, separate paste apertures 0.3 x 0.6. Bidirectional, no polarity. `Device:D_TVS` pins 1, 2 | 1.02 x 0.62 x 0.50 | 1.60 x 1.20 |
| USBLC6-2SC6 | C7519 | D1401 | `Power_Protection:USBLC6-2SC6` | `Package_TO_SOT_SMD:SOT-23-6` | KiCad standard | **PASS** | Pin order checked: symbol 1 I/O1, 2 GND, 3 I/O2, 4 I/O2, 5 VBUS, 6 I/O1 = pin table of the datasheet file. Pads 1.325 x 0.6 at 0.95 pitch, span 3.6 (ST Fig. 22 p.12: 0.60 wide, 0.95 pitch, span 3.50) | 3.05 x 3.0 x 1.45 | 4.10 x 3.40 |
| BAS21,215 | C8661 | D203 D402 D432 | `Diode:BAS21` | `Package_TO_SOT_SMD:SOT-23` | KiCad standard | **PASS** | Added to the intent on 30 Nov (D402, D432). SOT23, 1.9 pitch, body 2.9 x 1.3 x 1.0 (p.2). Pin 1 anode, 2 not connected, 3 cathode (p.2) = KiCad symbol Diode:BAS21 (1 A, 2 NC, 3 K). Generic SOT-23 pads 1.475 x 0.6; Nexperia reflow footprint not extracted into the datasheet file | 3.0 x 2.5 x 1.1 (SOT23 outline as on nx138bk.pdf p.11) | 3.86 x 3.40 |
| BZT52C12 | TBD (C43491 Changjing named in F-34) | D202 | `Device:D_Zener (pin 1 = K)` | `Diode_SMD:D_SOD-123` | KiCad standard | **PASS** | No LCSC number in the intent. Pads 0.9 x 1.2, span 4.2 (Diodes Inc layout: X 0.90, Y 0.95, X1 4.05, p.4). Pad 1 = cathode = band is the library convention; the datasheets do not number the terminals | 2.85 x 1.7 x 1.35 (3.85 over the leads) | 4.70 x 2.30 |
| BSS84LT1G | C82079 | not in V7 (V5 refs: Q303) | `Transistor_FET:BSS84` | `Package_TO_SOT_SMD:SOT-23` | KiCad standard | **PASS** | Symbol 1 G, 2 S, 3 D = datasheet file (1 gate, 2 source, 3 drain, p.1). Generic SOT-23: pads 1 and 2 on one side 1.9 apart, 3 opposite. onsemi case 318 land pattern was not extracted into the datasheet file: not compared number by number | SOT-23, case 318 (dimensions not in the datasheet file) | 3.86 x 3.40 |
| MMBT3904LT1G | C81464 | not in V7 (V5 refs: Q304) | `Transistor_BJT:MMBT3904 (pins 1 B, 2 E, 3 C = pads 1, 2 on one side, 3 opposite). Imported symbol renamed copper-lcsc:DO_NOT_USE_MMBT3904LT1G_C81464` | `copper-lcsc:SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR` | imported | **PASS** | SOT-23: pads 1.07 x 0.6, pads 1 and 2 on one side 1.9 apart, 3 opposite, rows 2.47 apart. 1 base, 2 emitter, 3 collector (ds p.1) = KiCad MMBT3904 (Q_NPN_BEC). KiCad `Package_TO_SOT_SMD:SOT-23` would do as well. onsemi land pattern not in the datasheet file | SOT-23, case 318 (dimensions not in the datasheet file) | 4.06 x 3.58 |

### E. MCU, memory, timing, sensing and logic ICs

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| RP2350B | C42415655 | not in V7 (V5 refs: U801) | `MCU_RaspberryPi:RP2350B` | `Package_DFN_QFN:QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm` | KiCad standard | **PASS** | 80 pads + EP 81. 20 per side, pitch 0.4, pin 1 top-left, 1 to 20 down the left, 21 to 40 bottom, 41 to 60 right, 61 to 80 top (DS p.1332). Pads 0.2 x 0.8, outer span 10.70, inner 9.10 (DS Fig. 150 p.1328: 0.78 long, 10.573 / 9.013): 0.05 further out. EP 3.4 x 3.4 (DS 3.40), paste in 9 squares. Symbol: all 80 pin numbers and names match the datasheet file; pad 81 = GND (the only ground) | 10.0 x 10.0 x 0.9 | 11.20 x 11.20 |
| W25Q128JVSIQ | C97521 | not in V7 (V5 refs: U802) | `Memory_Flash:W25Q128JVS` | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` | KiCad standard | **PASS** | SOIC-8 208 mil: body 5.28 x 5.28, 7.90 across the leads, pitch 1.27 (p.68). Pads 1.625 x 0.65, span 8.8, inner 5.55. Symbol 8 pins match (pin 7 = /HOLD or /RESET, IO3). JLC Basic part | 5.28 x 7.9 x 2.16 | 9.30 x 5.80 |
| ABM8-272-T3 | C20625731 | not in V7 (V5 refs: Y801) | `copper-lcsc:ABM8-272-T3_C20625731` | `copper-lcsc:CRYSTAL-SMD_4P-L3.2-W2.5-BL` | imported | **PASS** | Trap checked: crystal on DIAGONAL pads 1 and 3, pads 2 and 4 are the case pads (ds p.2). Footprint numbers the pads 1 bottom-left, 2 bottom-right, 3 top-right, 4 top-left, so 1 and 3 are diagonal; symbol pins 2 and 4 are named GND, 1 and 3 are the crystal. Pads 1.4 x 1.2 at 2.2 x 1.7 centres (ds land 1.4 x 1.1, 0.8 gap along = 2.2 centres, 1.6 across): 0.05 more each side across | 3.4 x 2.7 x 0.8 | 4.79 x 4.09 |
| RV-3028-C7 | C3019759 | not in V7 (V5 refs: U901) | `copper-lcsc:RV-3028-C7-32.768kHz-1ppm-TA-QC_C3019759` | `copper-lcsc:OSC-SMD_8P-L3.2-W1.5-P0.90-BL` | imported | **PASS** | 8 pads 0.5 x 0.8 on 0.9 pitch, 1 to 4 along one long side left to right, 8 to 5 along the other (ds p.9, p.107). Rows: gap 0.52, overall 2.12 (ds 0.4 and 2.0): each row 0.06 further out. No exposed pad. Symbol 8 pins match. The LCSC number is the TA-QC (1 ppm) ordering code | 3.3 x 1.6 x 0.8 | 4.06 x 2.62 |
| CAT24C32WI-GT3 | C81193 | not in V7 (V5 refs: U1101) | `copper-lcsc:CAT24C32WI-GT3_C81193` | `copper-lcsc:SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL` | imported | **PASS** | SOIC-8 150 mil (JEDEC MS-012, case 751BD p.16): pitch 1.27, pads 0.57 x 1.95, span 7.36 for a part 5.80 to 6.20 over the leads, inner 3.46 for a 3.80 to 4.00 body. Symbol 8 pins match. KiCad `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` is the equivalent | 5.0 x 6.2 x 1.75 | 5.50 x 7.88 |
| SHT40-AD1P-R2 | C45924513 | not in V7 (V5 refs: U1501) | `Sensor_Humidity:SHT4x` | `Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad` | KiCad standard | **PASS** | 4 pads 0.5 x 0.3, pitch 0.8, 1.4 across the pad centres, NO centre pad (Sensirion: no copper under the die pad, p.16, Fig. 17). Pin 1 top-left, 2 bottom-left, 3 bottom-right, 4 top-right = Fig. 18 (p.17). Symbol 1 SDA, 2 SCL, 3 VDD, 4 VSS matches | 1.6 x 1.6 x 0.73 (with the membrane) | 2.40 x 2.00 |
| INA228AIDGSR | TBD | U501 | `Sensor_Energy:INA228` | `Package_SO:TSSOP-10_3x3mm_P0.5mm` | KiCad standard | **PASS** | No LCSC number in the intent. VSSOP-10 (DGS): TI land 10 x 1.45 x 0.3 at 0.5 pitch, rows 4.4 (p.46); KiCad footprint 1.45 x 0.3, rows 4.3: 0.05 per side. KiCad symbol pins 1 A1, 2 A0, 3 Alert, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+ = datasheet file; this footprint is the symbol's default | 3.1 x 5.05 x 1.1 | 6.26 x 3.50 |
| ADS1115IDGSR | C37593 | U465 | `Analog_ADC:ADS1115IDGS` | `Package_SO:TSSOP-10_3x3mm_P0.5mm` | KiCad standard | **PASS** | Added to the intent on 30 Nov (U465). VSSOP-10 (DGS): TI land 10 x 1.45 x 0.3, pitch 0.5, rows 4.4 (DGS0010A, ads1115.pdf land pattern page; txt line 3233); KiCad footprint 1.45 x 0.3, rows 4.3: 0.05 per side. Symbol 10 pins match the datasheet file (1 ADDR ... 10 SCL) | 3.1 x 5.05 x 1.1 | 6.26 x 3.50 |
| INA186A2IDDFR | C2869854 | not in V7 (V5 refs: U402 U432) | `copper-lcsc:INA186A2IDDFR_C2869854` | `copper-lcsc:TSOT-23-8_L2.9-W1.6-P0.65-LS2.8-BL` | imported | **PASS** | TI DDF (SOT-23-THIN 8): pads 0.4 x 0.9, pitch 0.65, rows 2.52 (TI DDF0008A land 0.45 x 1.05 at 2.6). Symbol 8 pins match (1 VS, 2 ENABLE, 3 REF, 4 GND, 5 OUT, 6 NC, 7 IN+, 8 IN-) | 2.9 x 2.8 x 1.1 | 3.42 x 3.92 |
| TLV7022DDFR | C2862588 | U102 | `copper-lcsc:TLV7022DDFR_C2862588` | `copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR` | imported | **PASS** | TI DDF again, a third drawing of the same package: pads 1.25 x 0.35 oval, pitch 0.65, rows 2.45, span 3.70 (TI land 1.05 x 0.45 at 2.6 = 3.65). Pads 0.35 wide for leads up to 0.38. Drawn rotated 90 deg against the other two DDF footprints. Symbol 8 pins match. One DDF footprint for U301 / U401 / U431 / U601, U402 / U432 and U403 / U433 would be tidier (KiCad `Package_TO_SOT_SMD:TSOT-23-8`) | 2.9 x 2.8 x 1.1 | 4.22 x 3.40 |
| SN74LVC1G74DCUR | C70285 | not in V7 (V5 refs: U404 U434) | `copper-lcsc:SN74LVC1G74DCUR_C70285` | `dome-a-local:TI_DCU0008A_VSSOP-8_2.0x2.3mm_P0.5mm` | adjusted import | **PASS** | Doubtful point decided 30 Nov: ADJUSTED. TI DCU0008A land pattern (sn74lvc1g74.pdf p.23, rendered): 8 x 0.85 x 0.3, pitch 0.5, rows 3.1 centre to centre; outline p.22: 3.0 to 3.2 across the leads, leads 0.17 to 0.25 wide, body 2.2 to 2.4 x 1.9 to 2.1. Footprint: pads now 0.85 x 0.30 at +/-1.55 (were 0.70 x 0.26 at +/-1.35): span 3.95, 0.2 mm between pads. Silkscreen lines shortened and the pin 1 dot moved clear of the longer pads; courtyard widened. 8 pads counter-clockwise, pin 1 at the lower right (supplier orientation). Symbol 8 pins match; footprint link updated | 2.3 x 3.2 x 0.9 | 4.46 x 2.70 |
| PCA9306DCTR | C123752 | not in V7 (V5 refs: U1003 U1602) | `Interface:PCA9306DC` | `copper-lcsc:SM8_L3.2-W2.9-P0.65-LS4.3-BL` | imported | **PASS** | DCT (SM8): pads 0.4 x 1.2, pitch 0.65, rows 3.65 (TI DCT0008A land 0.4 x 1.1 at 3.8 rows, as printed in the same drawing in sn74lvc1g74.pdf / pca9306.pdf p.29). Lead span 3.95 to 4.25 (p.28). Symbol 8 pins match the DCT numbering | 3.1 x 4.25 x 1.3 | 3.70 x 5.36 |
| TLV8802DGKR | C469854 | not in V7 (V5 refs: U464 U1303) | `copper-lcsc:TLV8802DGKR_C469854` | `copper-lcsc:VSSOP-8_L3.0-W3.0-P0.65-LS5.0-BL` | imported | **PASS** | DGK (VSSOP-8, 3 x 3, pitch 0.65): pads 0.36 x 1.66, rows 4.26, span 5.92. The datasheet file gives only the body size; the TI DGK land pattern page was not extracted, so compared with the outline name only (lead span 5.0 in the footprint name). Symbol 8 pins match (1 OUTA, 2 INA-, 3 INA+, 4 V-, 5 INB+, 6 INB-, 7 OUTB, 8 VCC) | 3.0 x 3.0 body (lead span and height not in the datasheet file) | 3.66 x 6.44 |
| REF3312AIDBZR | C183104 | not in V7 (V5 refs: U461) | `copper-lcsc:REF3312AIDBZR_C183104` | `copper-lcsc:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR` | imported | **PASS** | DBZ (SOT-23-3): pads 1.0 x 0.65, pads 1 and 2 1.9 apart, rows 2.0, span 3.0 (TI DBZ0003A land 3 x 1.3 x 0.6, rows 2.1, span 3.4; leads 2.10 to 2.64 across). Shorter than TI by 0.2 each side. Symbol 1 IN, 2 OUT, 3 GND matches. The two REF33 parts got two different drawings of one package: KiCad `Package_TO_SOT_SMD:SOT-23` (1.475 x 0.6, span 3.35) suits both | 3.04 x 2.64 x 1.12 | 3.50 x 3.56 |
| REF3325AIDBZR | C69039 | not in V7 (V5 refs: U462) | `copper-lcsc:REF3325AIDBZR_C69039` | `copper-lcsc:SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR` | imported | **PASS** | DBZ: pads 1.07 x 0.6, rows 2.47, span 3.54 (TI span 3.4, pads 1.3 long): 0.3 less heel than TI. Symbol 1 IN, 2 OUT, 3 GND matches. See the row above | 3.04 x 2.64 x 1.12 | 4.06 x 3.58 |
| TPS3840DL30DBVR | C2862542 | not in V7 (V5 refs: U1801) | `copper-lcsc:TPS3840DL30DBVR_C2862542` | `copper-lcsc:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR` | imported | **PASS** | DBV (SOT-23-5): pads 1.1 x 0.6, pitch 0.95, rows 2.6 = TI DBV land (1.1 x 0.6 at 2.6, as on tps2553.pdf p.37). Pins 1 to 3 on one side, 4 and 5 opposite, counter-clockwise. Symbol 1 RESET, 2 VDD, 3 GND, 4 MR / NC, 5 CT matches | 3.05 x 3.0 x 1.45 | 4.22 x 3.61 |
| TPS3840PL29DBVR | C1852117 | not in V7 (V5 refs: U463) | `copper-lcsc:TPS3840PL29DBVR_C1852117` | `copper-lcsc:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR` | imported | **PASS** | Doubtful point decided 30 Nov: same footprint as U1801 (TPS3840DL30DBVR), same package. TI DBV0005A land pattern (tps3840.pdf p.49, rendered): 5 x 1.1 x 0.6, pitch 0.95, rows 2.6 centre to centre. Footprint: pads 1.1 x 0.6 at +/-1.30, 0.95 pitch: TI's numbers exactly. Pins 1 to 3 on one side, 4 and 5 opposite, counter-clockwise. The other import (rows 2.2, span 3.2) is renamed DO_NOT_USE. Symbol 5 pins match; its footprint link was updated | 3.05 x 3.0 x 1.45 | 4.22 x 3.61 |

### F. Test points, jumpers, load pads and parts not yet chosen

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| Test points, 1 pad (53 less the jumpers) |  | TP101 TP102 TP103 TP104 TP105 TP106 TP107 TP108 TP109 TP110 TP113 TP114 TP201 TP202 TP308 TP309 TP310 TP307 TP328 TP329 TP330 TP327 TP302 TP305 TP501 TP401 TP405 TP406 TP407 TP404 TP431 TP435 TP436 TP437 TP434 TP1004 TP1002 TP1003 TP1005 TP1201 TP1203 TP1204 TP1205 TP1401 TP1402 TP1403 | `Connector:TestPoint` | `TestPoint:TestPoint_Pad_D1.5mm (probe pads) / TestPoint:TestPoint_Loop_D2.50mm_Drill1.0mm (ground posts TP110, TP305, TP1805 if a clip point is wanted)` | KiCad standard | **PASS** | Generic KiCad footprints, exist. No datasheet part; pad size is a layout choice (section 18 / 20 of the mega prompt decide which are loops) | 1.5 dia pad, 0 high | 2.50 x 2.50 (pad version) |
| Load pad pairs TP111, TP1001, TP1202 |  | TP111 TP112 TP203 TP1001 TP1202 | `Connector_Generic:Conn_01x02` | `TestPoint:TestPoint_2Pads_Pitch5.08mm_Drill1.3mm` | KiCad standard | **PASS** | 3 Dec: KiCad `TestPoint_2Pads_Pitch5.08mm_Drill1.3mm` (2 plated holes 1.3 mm on 5.08 mm), which is the "2-pin 5.08 mm header position" the intent names; no maker part, so nothing to audit. Copper for the load current (up to 8.5 A on TP111) is a layout item |  | (footprint file not found) |
| 2-pin 2.54 mm jumper header (JP601, JP1001) |  | JP1001 (JP601 not in V7) | `Jumper:Jumper_2_Open` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | KiCad standard | **PASS** | Generic KiCad footprint, exists. No part number in the intent, so no datasheet to compare | 5.08 x 2.54 x 8.5 typ (not from a datasheet: no part chosen) | 3.54 x 6.09 |
| Solder jumper, normally open (JP301) |  | not in V7 (V5 refs: JP301) | `Jumper:SolderJumper_2_Open` | `Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm` | KiCad standard | **PASS** | Generic KiCad footprint, exists. Copper only, no part | 2.3 x 1.5 x 0 | 3.30 x 2.50 |
| High-current links JP101, JP1002 (part TBD) | TBD | not in V7 (V5 refs: JP101 JP1002) | `Jumper:Jumper_2_Bridged` | `` | to draw | **NOT CHECKED** | No part chosen (intent: 0 ohm link or jumper with a datasheet current rating >= 10.6 A / >= 6.3 A, <= 2 mohm). Footprint follows the part |  |  |
| Starlink source selector JP1201, 3 pads (part TBD) | TBD | not in V7 (V5 refs: JP1201) | `Jumper:Jumper_3_Bridged12` | `` | to draw | **NOT CHECKED** | No part chosen: three pads in a row for one 2-terminal link, the two positions sharing the centre pad. Pad numbers are the intent's own (1 - 2 - 3). Footprint follows the link part |  |  |
| Port switch FETs Q401, Q402, Q431, Q432 (60 V N-FET, TBD) | TBD | not in V7 (V5 refs: Q401 Q402 Q431 Q432) | `` | `` | to draw | **NOT CHECKED** | No part chosen (decision at Gate 1, port_switch.md concern 1). No datasheet file |  |  |
| CR2032 holder BT901 (TBD) | TBD | not in V7 (V5 refs: BT901) | `Device:Battery_Cell` | `` | to draw | **NOT CHECKED** | No part in the intent. connectors.md slot 9 describes MYOUNG BS-08-B2AA002 (C964790): pads 4.3 x 2.8 (-) and 3.5 x 3.8 (+), 25.7 apart, body 24.1 x 15.7 x 5.3. KiCad has BS-07-A1BJ001 only, a different MYOUNG holder: not usable without checking. Could be imported from LCSC once chosen | 24.1 x 15.7 x 5.3 (candidate) |  |
| Buttons SW1801, SW1802 (TBD) | TBD | not in V7 (V5 refs: SW1801 SW1802) | `Switch:SW_Push` | `` | to draw | **NOT CHECKED** | No part chosen, no datasheet. A 4-pad tactile switch pairs its pads internally: pairing from the part's datasheet |  |  |
| Status LED D1802 (TBD) | TBD | not in V7 (V5 refs: D1802) | `Device:LED` | `LED_SMD:LED_0603_1608Metric (if an 0603 LED is chosen)` | KiCad standard | **NOT CHECKED** | No part chosen, no datasheet: package and polarity mark unknown |  | (footprint file not found) |
| Sense resistors R1201 (2 mohm) and R1212 (5 mohm), 2512, >= 2 W (TBD) | TBD | not in V7 (V5 refs: R1201 R1212) | `Device:R (4-terminal preferred)` | `` | to draw | **NOT CHECKED** | No part chosen. NOT the generic 2512 footprint: see the three shunt rows in group C, each maker has its own pad layout If WSL2512 parts are chosen: `dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049` (2 mohm) and `..._0R005-0R0069` (5 mohm) exist since 30 Nov |  |  |
| R701 47 ohm 1206 pulse-withstanding (TBD) | TBD | not in V7 (V5 refs: R701) | `Device:R` | `Resistor_SMD:R_1206_3216Metric` | KiCad standard | **NOT CHECKED** | Generic 1206 exists; the part and its pulse curve are not chosen |  | 4.56 x 2.26 |
| C704 2.2 nF 50 V 5% 0402 bootstrap (TBD, do not substitute) | TBD | not in V7 (V5 refs: C704) | `Device:C` | `Capacitor_SMD:C_0402_1005Metric` | KiCad standard | **NOT CHECKED** | Generic 0402 exists; the part is not chosen (absolute-maximum item of the LM5163) |  | 1.82 x 0.92 |
| C1403 150 uF 10 V polymer / electrolytic (TBD) | TBD | not in V7 (V5 refs: C1403) | `Device:C_Polarized` | `` | to draw | **NOT CHECKED** | No part chosen: case size unknown, so no footprint |  |  |
| Schottky / TVS D1201, D1202, D1203, D1204, D1301, D1302 (TBD) | TBD | not in V7 (V5 refs: D1201 D1202 D1203 D1204 D1301 D1302) | `Device:D_Schottky / Device:D_Zener` | `Diode_SMD:D_SOD-323 (D1202, D1203), Diode_SMD:D_SMA or D_SMB (D1201); others open` | KiCad standard | **NOT CHECKED** | No parts chosen, no datasheet files. The generic KiCad footprints named exist; polarity (pad 1 = cathode) has to be checked against each chosen part |  | (footprint file not found) |

### G. Chip resistors and capacitors given by value only (generic KiCad footprints)

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| Chip capacitors 0402, 44 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: C502 C705 C706 C801 C802 C803 C804 ... (44) | `Device:C` | `Capacitor_SMD:C_0402_1005Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 1.0 x 0.5 (nominal, from the package code) | 1.82 x 0.92 |
| Chip capacitors 0603, 48 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: C112 C114 C115 C116 C117 C118 C119 ... (48) | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 1.6 x 0.8 (nominal, from the package code) | 2.96 x 1.46 |
| Chip capacitors 0805, 13 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: C113 C120 C121 C304 C818 C1203 C1214 ... (13) | `Device:C` | `Capacitor_SMD:C_0805_2012Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 2.0 x 1.25 (nominal, from the package code) | 3.40 x 1.96 |
| Chip capacitors with NO package in the intent, 27 parts |  | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: C401 C402 C403 C404 C405 C406 C407 ... (27) | `Device:C` | `` | KiCad standard | **NOT CHECKED** | The intent gives a value but no package (block B4 and others): no footprint can be assigned until the package is written. 0603 was assumed only for the stock lookup in section 3 |  |  |
| Chip resistors 0402, 60 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: R504 R601 R602 R702 R709 R801 R803 ... (60) | `Device:R` | `Resistor_SMD:R_0402_1005Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 1.0 x 0.5 (nominal, from the package code) | 1.86 x 0.94 |
| Chip resistors 0603, 94 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: R103 R104 R105 R106 R108 R109 R111 ... (94) | `Device:R` | `Resistor_SMD:R_0603_1608Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 1.6 x 0.8 (nominal, from the package code) | 2.96 x 1.46 |
| Chip resistors 0805, 9 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: R110 R128 R412 R413 R442 R443 R705 ... (9) | `Device:R` | `Resistor_SMD:R_0805_2012Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 2.0 x 1.25 (nominal, from the package code) | 3.36 x 1.90 |
| Chip resistors 1206, 9 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: R107 R135 R136 R139 R201 R303 R420 ... (9) | `Device:R` | `Resistor_SMD:R_1206_3216Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 3.2 x 1.6 (nominal, from the package code) | 4.56 x 2.26 |
| Chip resistors 1210, 1 parts | per value, section 3 | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: R1225 | `Device:R` | `Resistor_SMD:R_1210_3225Metric` | KiCad standard | **PASS** | Generic KiCad footprint, checked that it exists in KiCad 10. Nominal body size from the metric code in the footprint name; heights depend on the part chosen | 3.2 x 2.5 (nominal, from the package code) | 4.56 x 3.16 |
| Chip resistors with NO package in the intent, 30 parts |  | see `state/LIBRARY_V7.md` (V7 refs by package); V5 refs: R402 R403 R404 R405 R406 R407 R408 ... (30) | `Device:R` | `` | KiCad standard | **NOT CHECKED** | The intent gives a value but no package (block B4 and others): no footprint can be assigned until the package is written. 0603 was assumed only for the stock lookup in section 3 |  |  |

### H. Parts new in V6 / V7 (audited 3 Dec 2026)

| Part | LCSC | Refs | Symbol | Footprint | Source | Verdict | Reason | Body W x L x H (mm) | Courtyard W x L (mm) |
|---|---|---|---|---|---|---|---|---|---|
| BTG7016A-1EPW | C22394341 | U1201 | `dome-a-local:BTG7016A-1EPW` | `dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias` | drawn | **PASS** | Infineon Fig. 56 p.80 lands + stencil, Fig. 55 p.79 outline, Fig. 7 p.13 via array (0.3 / 0.85, filled and capped, D-041); symbol from p.7, p.8. Section 2 | 3.9 x 4.9 x 1.15 (6.0 over the leads) | 7.61 x 5.69 |
| LM74800QDRRRQ1 / LM74800MDRRR | C3215600 / C7216630 | U407 U437 | `dome-a-local:LM74800_DRR` | `dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm` | drawn | **PASS** | TI DRR0012E land p.44, stencil p.45, outline p.43 (lm7480-q1.pdf; same drawing lm7480.pdf p.40 to p.42); symbol from Table 6-1 p.3 of both. Pad 13 RTN floating. Section 2 | 3.1 x 3.1 x 0.8 | 3.99 x 3.69 |
| Molex 43045-2001 | TBD | J1001 | `Connector_Generic:Conn_02x10_Top_Bottom` | `Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal` | KiCad standard | **PASS** | 43045-2001 = finish B of 43045-2000 on SD-43045-001 (finish table p.1). Holes, pitch, pegs, numbering as drawn. Section 2 | 33.65 x 9.91 x 7.37 | 35.25 x 13.76 |
| JST B2PS-VH | C158007 | J1201 | `Connector_Generic:Conn_01x02` | `Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal` | KiCad standard | **PASS** | jst_vh.pdf p.4 side-entry layout: holes 1.65 +0.1/0 on 3.96 +/-0.05, No. 1 at the left from the mounting side; body p.3 B 7.86, 8.5 high, 10.9 deep. Section 2 | 7.86 x 10.9 x 8.5 | 8.95 x 17.34 |
| SS54 | C22452 | D1201 | `Device:D_Schottky` | `Diode_SMD:D_SMA` | KiCad standard | **PASS** | No maker land pattern (ss54_mdd.pdf p.1 outline only); pads checked against the leads. Section 2 | 2.8 x 4.5 x 2.45 (5.3 over the leads) | 7.09 x 3.59 |
| 10TPB150ML | C347536 | C1403 | `Device:C_Polarized` | `Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D` | KiCad standard | **PASS** | No maker land pattern (10tpb150ml.pdf p.1: D3L 7.3 x 4.3 x 2.8, S 1.3, W1 2.4); pads checked against the terminals. Section 2 | 7.3 x 4.3 x 2.8 | 8.91 x 4.89 |
| BAT54HT1G | C21107 | D1202 D106* D109* | `Device:D_Schottky` | `dome-a-local:D_SOD-323_onsemi_477-02` | drawn | **PASS** | Drawn to onsemi's SOD-323 soldering footprint (bat54ht1g.pdf p.4). KiCad `Diode_SMD:D_SOD-323` NOT used: its lands are 0.45 wide against onsemi's 0.83. Section 2 | 1.35 x 2.7 x 1.0 | 3.45 x 1.95 |
| GCJ188R71H104KA12D, GCJ188R72A104KA01D, GCJ188R71H224KA01D, GCJ188R71H223KA01D | C161115, C161117, C354388, C161116 | see `state/LIBRARY_V7.md` | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | KiCad standard | **PASS** | Generic 0603 (soft-termination parts, V6g); maker land pattern not in the repo | 1.6 x 0.8 | - |
| GCJ32DR72A225KA01L | C388903 | C136* | `Device:C` | `Capacitor_SMD:C_1210_3225Metric` | KiCad standard | **PASS** | Generic 1210; maker land pattern not in the repo | 3.2 x 2.5 | - |
| BZT52C5V1 | TBD | D105* D108* | `Device:D_Zener` | `Diode_SMD:D_SOD-123` | KiCad standard | **NOT CHECKED** | Maker not chosen; no BZT52C5V1 sheet in refs/ (critic L3). Same SOD-123 as BZT52C12 (D202) | SOD-123 | - |

## 2. Measured against datasheet: every former FAIL, every doubtful footprint, and the fuse holder (after the 30 Nov fix)

Footprint coordinates are KiCad footprint coordinates in mm (x right, y down, origin = footprint anchor). "ds" = datasheet. "Rendered" = the single PDF page was rendered and read as a picture.
Every "footprint used now" column was read back from the `.kicad_mod` file by script (pad number, position, size, layers, courtyard).

### LM5163DDAR (was FAIL, fixed: PASS)
Now `dome-a-local:TI_DDA0008B_HSOIC-8_3.9x4.9mm_P1.27mm_EP2.85x4.9mm_Mask2.71x3.4mm`. Datasheet: TI DDA0008B, lm5163.pdf p.36 (outline), p.37 (land pattern), both rendered.

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Lead pads | 8 x 0.6 x 1.8, rows 5.54 | 8 x 1.55 x 0.6, pitch 1.27, rows 5.40 | 8 x 1.55 x 0.6, pitch 1.27, rows 5.4 |
| Exposed pad 9, copper | **2.6 x 1.9** | 2.85 x 4.9 | 2.95 x 4.9 ("size of metal pad may vary due to creepage requirement", note 9); package pad 2.11 to 2.71 x 2.8 to 3.4 |
| Mask opening on pad 9 | = copper | 2.71 x 3.4 | 2.71 x 3.4 |
| Lead pad to pad 9 copper | 0.92 | **0.50** | 0.45 |
| Numbering | pin 1 at a corner, counter-clockwise | pin 1 top left, counter-clockwise, EP = 9 | same (p.36) |
| Thermal vias | none | none (add at layout) | 0.2 mm on a 1.3 mm grid |

The plain KiCad `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm`, which the first audit named, was checked first: pad count, numbering, pitch, pad 9 copper (2.95 x 4.9), mask (2.71 x 3.4) and paste are right, but its lead pads are 1.775 long on 5.125 mm centres and end 0.20 mm from the pad 9 copper (TI: 0.45).
Pin 2 is VIN, fed from the PV leg (up to 87 V), pin 8 is SW, and the pad is ground; PRT-016 asks 0.5 mm on PV nets. So the footprint in use is a copy of the KiCad one with TI's lead pads and 0.1 mm less pad 9 copper.
This is a deviation from "swap to the KiCad standard footprint": if 0.20 mm is acceptable on this node, the plain KiCad footprint is also correct for the package. Symbol unchanged (pad 9 = EP), its footprint link points at the new name.

### TPS16630PWPR (was FAIL, fixed: PASS)
Now KiCad `Package_SO:HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm`. Datasheet: TI PWP0020T, tps1663.pdf p.41 (outline), p.42 (land pattern), both rendered.

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Lead pads | 20 x 1.747 x 0.343 oval, rows 5.746 | 20 x 1.575 x 0.40, pitch 0.65, rows 5.725 (span 7.30, inner 4.15) | 20 x 1.5 x 0.45, pitch 0.65, rows 5.8 (span 7.30, inner 4.30); leads 0.19 to 0.30 wide |
| Exposed pad 21, copper | 2.585 x 2.585 | 3.4 x 6.5 | 3.4 x 6.5 |
| Mask opening on pad 21 | = copper | 2.96 x 2.96 (paste 2.39 x 2.39) | 2.96 x 2.96; package pad 2.16 to 2.96 x 2.21 to 2.96 |
| Un-numbered pads | **4 through-hole pads with no number** | none | vias 0.2 mm on a 1.3 grid, on the pad net |
| Anchor | pattern centre at (-0.08, +0.293) | pattern centre at (0, 0) | - |
| Lead pad to pad 21 copper | - | 0.375 | 0.45 |

Lead pads are 0.05 narrower than TI draws and still wider than the widest lead. Pad 21 stays the PowerPAD; symbol unchanged, footprint link updated. U1301, U1302 are on the battery bus (26 V clamp), not a PV net.

### BSC070N10LS5ATMA1 (PASS, adjusted)
Now `dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm` (import with one change). Datasheet: Infineon "TDSON-8: Boardpads", bsc070n10ls5.pdf p.11 (rendered).

| Feature | Import | Footprint used now | Datasheet |
|---|---|---|---|
| Source / gate pads 1 to 4 | 0.749 x 1.30, y = 2.169 to 3.469 | 0.749 x **0.90**, y = 2.569 to 3.469 | 0.50 x 0.65, pitch 1.27; the row starts 2.575 from the pattern centre (6.45 / 2 - 0.65) |
| Drain copper (pad 8 + lead pads 5 to 8) | 4.56 wide, y = -3.469 to +1.263 | unchanged | 4.41 wide, 4.55 long, 0.80 slots |
| Gap drain to source row | **0.91** | 1.31 | 1.25 |
| Overall length | 6.94 | 6.94 | 6.45 |

Decision: adjust, because Q101 to Q104 and Q201 see 52 V steady and 87 V in a surge and the change costs nothing. The inner pad edge is now where Infineon puts it; the 0.24 mm of extra toe of the import is kept.

### BSC014N06NS (PASS, adjusted)
Now `dome-a-local:Infineon_PG-TDSON-8-FL_BSC014N06NS_Drain4.4mm` (import with one change). Datasheet: bsc014n06ns.pdf p.11 (outline), p.12 "TDSON-8 Fused Leads: Boardpads" (both rendered).

| Feature | Import | Footprint used now | Datasheet |
|---|---|---|---|
| Source / gate pads 1 to 4 | 0.50 x 1.00, four separate pads | unchanged | 0.50 wide, 1.10 long; sources fused by a 3.20 x 0.50 bar |
| Drain land (pad 5) | 4.40 wide x 4.10 long | 4.40 wide x **4.40** long (0.30 more toward the sources) | 4.41 x 4.55 |
| Gap drain to source row | 1.30 | 1.00 | 1.00 |
| Package drain metal, worst case | overhung the land by 0.06 | inside the land by 0.24 | E1 3.40 to 3.76 (p.11) |
| Numbering | drain = 5 | drain = 5 | drain = 5 to 8 and the pad |

Decision: adjust. The symbol has the same five pins. For placement: the anchor is still the pad-pattern centre, 0.88 mm off the body centre.

### SQJA36EP-T1_GE3 (PASS, adjusted)
Now `dome-a-local:Vishay_PowerPAK_SO-8L_SQJA36EP_L6.73mm` (import with the lead pads moved). Datasheet: sqja36ep.pdf p.7 (case outline 3), p.8 "Recommended Land Pattern PowerPAK SO-8L Single Short Ear" (both rendered).

| Feature | Import | Footprint used now | Datasheet |
|---|---|---|---|
| Lead pads 1 to 4 | 0.65 x 1.10, pitch 1.27 | 0.65 x 1.10, moved 0.29 outward | 0.68 x 1.1, pitch 1.27 |
| Overall length | **6.44** | 6.73 | 6.73 |
| Lead pads, measured from the drain land | 1.09 to 2.19 | 1.38 to 2.48 | 1.44 to 2.54 |
| End of the lead foot, from the drain pad edge | - | - | z2 + L1: nominal 2.16, up to 1.19 + 1.22 = 2.41 (p.7) |
| Drain land (pad 5) | 4.25 long; 5.09 wide bar at the far end, 5.39 wide ears at mid body | unchanged | body 3.96 x 3.48 with ONE ear 5.3 x 0.71 at the far end (4.19 long); package pad D2 4.06 max x E3 3.68 max |

Decision: adjust. With the import the foot tip could be about 0.2 mm off the pad in the worst tolerance case, not just "little toe". Not changed, and different from Vishay: the shape of the drain land (extra ears at mid body). It is all drain copper and covers the package pad. Pin 1 silkscreen dot moved clear of pad 1. Q301, Q601, Q602, Q1201, Q1202.

### Molex 43045-0200 (was FAIL, fixed: PASS)
Now KiCad `Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal`. Datasheet: Molex SD-43045-001 p.1, "PCB LAYOUT: 2 CKT HEADER" (molex_sd-43045_microfit_ra_header.pdf, rendered).

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pin holes | 2, drill 1.05, 3.00 apart | pad 1 at (0, 0), pad 2 at (0, 3.00), drill 1.02 | dia 1.02 +/-0.05, 3.00 +/-0.10 |
| Peg hole | 3.00, **4.23** from circuit 1 | un-plated 3.00 at (0, -4.32) | dia 3.00 +/-0.05, 4.32 +/-0.08 from circuit 1, on the same line |
| Circuit 1 | hole nearer the peg | hole nearer the peg | hole nearer the peg |
| Pads | 2.0 round | 1.5 (pad 1 rounded square) | not given |
| Courtyard | 7.26 x 13.60 | 8.16 x 13.67 | body 6.65 x 9.91, 12.24 over the tails |

Symbol `Connector_Generic:Conn_01x02`, pins 1, 2 = pads 1, 2. J1301, J1302.

### 0451010.MRL (was FAIL, fixed: PASS)
Now KiCad `Fuse:Fuse_Littelfuse-NANO2-451_453`. Datasheet: Littelfuse 451/453 "Recommended pad layout", littelfuse_451_453.pdf p.4 (rendered).

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pad (along the fuse x across) | 2.91 x 2.905 | 1.96 x 3.15 at +/-2.455 | 1.96 x 3.15 |
| Gap between pads | **1.75** | 2.95 | 2.95 |
| Overall | 7.57 | 6.87 | 6.86 |
| Body | fab 6.15 x 2.73 | fab 6.10 x 2.69 | 6.10 +/-0.20 x 2.69 +/-0.25 x 2.69 +/-0.25, caps 1.45 |

F201 is the PV fuse: when it opens the string voltage stands across the 2.95 mm gap. `Device:Fuse` pins 1, 2.

### Keystone 3557-2 fuse holder (was NOT CHECKED, drawn: PASS with open points)
Now `dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini` (drawn). Drawings: keystone_3568.pdf p.1 (= Keystone catalogue p.42; the 3557-2 block rendered at 400 dpi), keystone_3557.pdf p.1 (the clip), littelfuse_lpmini_0891.pdf p.2 (the fuse).

| Feature | Footprint | Drawing |
|---|---|---|
| Holes | 4 plated, drill 1.60, at (+/-6.75, +/-1.70) | mounting detail: dia .063 [1.60] (4) PLS on .530 [13.5] x .134 [3.4] |
| Terminals | pads 1, 1 at the left end, 2, 2 at the right end | one clip has two legs 3.40 apart (clip drawing); two clips 13.46 apart |
| Body | fab outline 19.8 x 6.8 | .780 [19.8] x .265 [6.8], .290 [7.4] tall, pins .110 [2.8] below the board, pin .062 [1.57] wide |
| Courtyard | 20.30 x 7.30 (body + 0.25) | - |
| Fuse | outline 10.9 x 3.8 on Dwgs.User, inside the courtyard | 10.9 x 3.8, 8.4 tall overall |
| Silkscreen | body outline, 0.45 clear of the pads; dot at the pad 1 end | - |
| Puller note | Cmts.User box 3 mm around the body + text | none |

From a drawing: hole diameter, hole pattern, body size, height, fuse size, which holes belong to one clip.
NOT from a drawing:
- Position of the hole pattern in the body. It is drawn centred and not dimensioned; the pins scale to about 3.1 mm from each end, which is (19.8 - 13.5) / 2 = 3.15. The footprint centres it.
- Pad diameter 2.6 mm (0.5 mm ring): a layout choice. The two pads of one clip are 0.8 mm apart, same net.
- The 3 mm finger / puller margin: advisory only. The fuse is pulled straight up.
- Position of the fuse between the clips (taken as centred).
Open, unchanged: Keystone says the holder takes the "Low Profile Mini 897 series", the Littelfuse sheet calls the fuse 0891 (fuses_lowprofile.md concern 2); the seated height is on no drawing (8.4 to 15.0 mm); the holder is hand-fitted and not at JLC. `Device:Fuse`, pins 1, 2. F301.

### SRP1265A-100M (PASS, footprint changed)
Now `copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M`, the same as L1201. Datasheet: Bourns "Recommended Layout", srp1265a.pdf p.1 (rendered).

| Feature | First import (`IND-SMD_L13.5-W12.5`) | Footprint used now | Datasheet |
|---|---|---|---|
| Pad (along x across) | 4.185 x 5.5 | 3.5 x 5.0 at +/-5.75 | 3.1 x 5.0 (14.2 overall, 8.0 gap, 5.0 across) |
| Gap between pads | 6.6 | 8.0 | 8.0 |
| Overall | 14.97 | 15.0 | 14.2 |

Decision: one footprint for both SRP1265A parts; not redrawn (0.4 mm more toe each end than Bourns). The first import is renamed DO_NOT_USE.

### MWSA1004S-3R3MT (was FAIL, fixed: PASS)
Now `dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm` (drawn). Datasheet: Sunlord table row MWSA1004S, mwsa1004s.pdf p.2 (rendered).

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pad along the part (I) | 3.0 | 4.1 | 4.1 typ |
| Pad across the part (H) | 3.5 | 4.1 | 4.1 typ |
| Gap between pads (J) | **7.0** | 5.4 (pads at +/-4.75) | 5.4 typ |
| Overall | 13.0 | 13.6 | 13.6 |
| Body | fab 11.5 x 10.0 | fab 11.0 x 10.0; courtyard 14.10 x 10.80 | B 11.0 +/-0.5 along the terminals, A 10.0 +/-0.3, C 3.8 +/-0.2; terminals D 2.0 +/-0.5, E 3.0 +/-0.5 |

A 2.5 mm terminal on an 11.5 mm body reaches 3.25 mm from the centre; the pad now starts at 2.70 (it started at 3.50). Courtyard is 0.25 outside the pads along x and outside the largest body along y. Silkscreen 0.29 clear of the pads. No polarity. The 3D model of the import is kept.

### AOTA-B201610S3R3-101-T (was FAIL, fixed: PASS)
Now `dome-a-local:L_Abracon_AOTA-B201610S_Pad1-Dot` (drawn). Datasheet: aota-b201610s3r3-101-t.pdf p.4 (rendered).

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pads | 1.0 x 1.6 at x = +/-1.0 | 1.0 x 1.6 at x = +/-1.0 (gap 1.0, overall 3.0) | 1.00 x 1.60, gap 1.00 |
| Pad 1 | at x = -1.0, the end WITHOUT the dot | **at x = +1.0, the dot end** | terminals not numbered; white ink dot = "+" end. Intent B08: pad 1 = dot end = MCU_DVDD |
| Polarity marks | silkscreen and Dwgs.User dots at pad 2 | silkscreen dot beside pad 1 (0.35 clear of it), fab-layer dot inside the body at the pad 1 end | top view: dot in the corner of the "+" end |
| Body / courtyard | 2.0 x 1.6 / 3.50 x 2.10 | 2.0 x 1.6 / 3.50 x 2.30 | 2.00 +/-0.20 x 1.60 +/-0.20, 1.00 max; terminals 0.60 +/-0.20 |

Geometry and the supplier orientation are those of the import (so the 3D model and a JLC rotation correction still apply); only the pad numbers are swapped. Tape orientation (p.6) against the placement rotation still has to be looked at in the fab preview.

### CSS2H-2512R-1L00F (was FAIL, fixed: PASS)
Now `dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin` (drawn). Datasheet: Bourns "Recommended Pad Layout", css2h-2512.pdf p.2 (rendered; the figure again at 400 dpi).

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pad (along x across) | 1.225 x 3.35 (generic 2512) | 1.80 x 3.40 at +/-2.60 | 1.80 x 3.40 |
| Gap between pads | **4.70** | 3.40 | 3.40 |
| Overall | 7.15 | 7.00 | 7.00 |
| Sense connection | none | two copper-only stubs 1.45 x 0.40 from the inner pad edges at mid height to 0.30 from the centre, 0.60 apart; no mask opening, no paste; numbered 1 and 2 like the pad they join | sense terminals drawn from the inner edge of each pad at mid height, NOT dimensioned |
| Part | - | fab 6.35 x 3.05; courtyard 7.50 x 3.90 | 6.35 +/-0.15 x 3.05 +/-0.20, element 3.00 ref |

From the drawing: pad size and gap. NOT from a dimension: stub width (0.40), length and spacing (0.60), scaled from the figure at 98 px/mm.
The stubs carry the pad numbers 1 and 2, so the part stays a 2-pin `Device:R` as the intent has it (R501 pins [1, 2]); no 4-pin symbol and no net tie. The sense pair to the INA228 is routed from the stub ends.

### WSL25122L000FEA (was FAIL, fixed: PASS)
Now `dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049` (drawn). Datasheet: Vishay "Solder pad dimensions", wsl.pdf p.2, read on the RENDERED page.

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pad along the part (a) | 1.225 (generic 2512) | 3.05 | 0.120 (3.05): one cell merged over the 0.0005 to 0.00099 and the 0.001 to 0.0049 ohm rows |
| Pad across (b) | 3.35 | 3.68 | 0.145 (3.68): one cell for all four WSL2512 rows |
| Gap between pads (l) | **4.70** | 1.27 (pads at +/-2.16, overall 7.37) | 0.050 (1.27): merged over the same two rows as a |
| Part | - | fab 6.35 x 3.18; courtyard 7.87 x 4.18 | L 6.35, W 3.18, H 0.635, each +/-0.254; terminal T 2.21 +/-0.254 for 0.001 to 0.0049 ohm |

The merged cells are confirmed: 3.05 / 3.68 / 1.27 is right for the 2 mohm part. No tap stubs here (Vishay only sketches "typical sensing traces" leaving the inner pad edges): the sense pair is routed from the inner edges at layout. R401, R431. `Device:R`, pins 1, 2.

### WSL25125L000FEA (was FAIL, fixed: PASS)
Now `dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069` (drawn). Datasheet: wsl.pdf p.2 (rendered page), WSL2512 row 0.005 to 0.0069 ohm.

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Pad along the part (a) | 1.225 (generic 2512) | 2.11 | 0.083 (2.11) |
| Pad across (b) | 3.35 | 3.68 | 0.145 (3.68) |
| Gap between pads (l) | **4.70** | 3.18 (pads at +/-2.645, overall 7.40) | 0.125 (3.18) |
| Part | - | fab 6.35 x 3.18; courtyard 7.90 x 4.18 | L 6.35, W 3.18, H 0.635, each +/-0.254; terminal T 1.19 +/-0.254 |

R101, R102 (BQ25756 current sense): sense pairs from the inner pad edges at layout. `Device:R`, pins 1, 2.

### PMEG10010ELR / PMEG10010ELRX (PASS, footprint changed)
Now KiCad `Diode_SMD:Nexperia_CFP3_SOD-123W`. Datasheet: Nexperia Fig. 17, pmeg10010elr.pdf p.10 (rendered).

| Feature | Import | Footprint used now | Datasheet |
|---|---|---|---|
| Solder land | 1.2 x 1.2 | 1.2 x 1.2 at +/-1.4 | 1.2 x 1.2 (paste 1.1, resist 1.4) |
| Land centre spacing | 3.27 | 2.80 | 2.8 (the 2.9 drawn above it is the step of the occupied area) |
| Overall / occupied | 4.47 | 4.00; courtyard 4.50 x 2.20 | occupied area 4.4 x 2.1 |
| Pad 1 | cathode (bar) | cathode (bar) | pin 1 = cathode (p.2) |

Decision: swap; the KiCad footprint is the maker's pattern. `Device:D_Schottky` pin 1 = K. All eight refs.

### FSV12100V (was FAIL, fixed: PASS)
Now KiCad `Package_TO_SOT_SMD:TO-277A`. Datasheet: onsemi CASE 340BQ "Recommended mounting footprint", fsv12100v.pdf p.4, re-read at 300 dpi.

**Correction of the first audit.** It read the anode pads as "1.45 min x 1.15 (along x across)" and the gap as 1.00. On the page the 1.45 MIN is ACROSS the part and the 1.15 is ALONG it; "1.00" is the distance from the package centre line to the centre of the cathode pad, and "2.75" from the package centre line to the centres of the anode pads on the other side. The copper gap follows: 2.75 - 1.15 / 2 - (4.65 / 2 - 1.00) = 0.85.

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Anode pads 1, 2 (along x across) | 1.29 x 1.42 | 1.27 x 1.40 | 1.15 x 1.45 min; lead width b 1.10 to 1.40 |
| Anode pad pitch | **1.86** | 2.08 | 2.10 (lead pitch e 2.00 to 2.20) |
| Cathode pad 3 (along x across) | 5.0 x **3.8** | 4.72 x 4.80 (paste in 9 squares) | 4.65 min x 4.15 min; package pad D2 4.23 to 4.90 x E2 3.25 to 3.70 |
| Cathode pad centre from the package centre | - | 1.04 | 1.00 |
| Anode pad centres from the package centre | - | 2.765 | 2.75 |
| Gap cathode pad to anode pads | 0.92 | 0.81 | 0.85 (calculated from the figure, not printed) |
| Numbering | 1, 2 small; 3 large | 1, 2 small; 3 large | 1, 2 anode; 3 cathode (p.1) |

Every KiCad figure is within 0.06 mm of onsemi. One is on the wrong side of a minimum: the anode pad is 1.40 across against 1.45 min; it equals the widest lead. 0.81 mm is above the 0.5 mm of PRT-016; D103 / D104 sit on a node that sees up to 87 V and are DNP positions.
Symbol `Device:D_Schottky_AAK` (1 A, 2 A, 3 K). The imported symbol is `copper-lcsc:DO_NOT_USE_FSV12100V_C895434`.

### PESD5V0S1BL,315 (was FAIL, fixed: PASS)
Now KiCad `Diode_SMD:D_SOD-882`. Datasheet: Nexperia Fig. 10, pesd5v0s1bl.pdf p.8 (rendered).

| Feature | Failed / old footprint | Footprint used now | Datasheet |
|---|---|---|---|
| Solder land | 0.3 x 0.6 | 0.4 x 0.7 at +/-0.35 | 0.4 x 0.7 |
| Paste | = land | 0.3 x 0.6 | 0.3 x 0.6 |
| Pitch | 0.65 | 0.70 | 0.7 |
| Resist / occupied area | - | courtyard 1.60 x 1.20 | resist 0.5 x 0.8, occupied 1.3 x 0.9 |

Bidirectional, no polarity. `Device:D_TVS` pins 1, 2. D1701 to D1703.

### SN74LVC1G74DCUR (PASS, adjusted)
Now `dome-a-local:TI_DCU0008A_VSSOP-8_2.0x2.3mm_P0.5mm` (import with TI's pads). Datasheet: TI DCU0008A, sn74lvc1g74.pdf p.22 (outline), p.23 (land pattern), both rendered.

| Feature | Import | Footprint used now | Datasheet |
|---|---|---|---|
| Pads | 8 x 0.70 x 0.26, pitch 0.5 | 8 x 0.85 x 0.30, pitch 0.5 | 8 x 0.85 x 0.3, pitch 0.5 |
| Row centre spacing | 2.70 | 3.10 | 3.1 |
| Span over the pads | 3.40 | 3.95 | 3.95; leads 3.0 to 3.2 across, 0.17 to 0.25 wide |

Decision: adjust. Silkscreen lines shortened and the pin 1 dot moved so they stay clear of the longer pads; courtyard 4.46 x 2.70. Pin 1 is at the lower right (supplier orientation). U404, U434.

### TPS3840PL29DBVR (PASS, footprint changed)
Now `copper-lcsc:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR`, the same as U1801. Datasheet: TI DBV0005A land pattern, tps3840.pdf p.49 (rendered).

| Feature | First import (`SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL`) | Footprint used now | Datasheet |
|---|---|---|---|
| Pads | 0.6 x 1.0 | 1.1 x 0.6 at +/-1.30 | 5 x 1.1 x 0.6 |
| Row centre spacing | 2.2 | 2.6 | 2.6 |
| Pitch | 0.95 | 0.95 | 0.95 |

Decision: one DBV-5 footprint for U463 and U1801. Pins 1 to 3 on one side, 4 and 5 opposite, counter-clockwise, as TI numbers them. The first import is renamed DO_NOT_USE.


### V7 audits of 3 Dec 2026 (critic 2026-12-03_schematic_readiness H2 and section 2)
Method as above: every footprint was loaded with pcbnew (kipython) and its pads listed; each figure is compared with the maker page named, read on the RENDERED page.
Where an EasyEDA / LCSC footprint exists it was fetched with easyeda2kicad (not written into the project) and compared too.
Generator for the three drawn footprints and the two drawn symbols: `scripts/gen_lib_v7.py` (every figure commented with its page).

### BTG7016A-1EPW, U1201 (new, drawn: PASS)
`dome-a-local:Infineon_PG-TSDSO-14_EP2.65x4mm_ThermalVias`, symbol `dome-a-local:BTG7016A-1EPW`. Datasheet: btg7016a-1epw.pdf Rev. 1.11: Fig. 56 "package pads and stencil" p.80, Fig. 55 outline p.79, Fig. 7 thermal vias p.13, pin table p.7, p.8 (all rendered).

| Feature | Footprint | Infineon drawing | KiCad `Package_SO:Infineon_PG-TSDSO-14-22` | EasyEDA C22394341 `TSSOP-14_L5.0-W4.0-P0.65-LS6.0-BL-EP4.0` |
|---|---|---|---|---|
| Lead lands | 14 x 1.31 x 0.45, pitch 0.65, centres +/-2.85 | 1.31 x 0.45, pitch 0.65, 2.85 from the centre line (p.80) | same, but pad 4 at x -2.845 (0.005 off) | 1.70 x 0.40 at +/-2.80: 0.39 longer toward the EP, 0.05 narrower |
| Exposed pad (copper, = VS) | pad 15, 2.65 x 4.0, no paste on the pad itself | 4 x 2.65 copper (p.80); package EP 4 +/-0.1 x 2.65 +/-0.1 (p.79) | 2.65 x 4.0 | 2.7 x 4.0, full paste |
| Lead land to EP copper | 0.87 (land inner edge 2.195 from the centre, EP edge 1.325) [calc] | the same 0.87 from 2.85, 1.31 and 2.65 (p.80) [calc] | 0.87 | 0.60 (lands reach 1.95, EP 1.35) |
| Stencil, EP | 2 windows 1.85 x 2.65 at +/-1.075 (92 % of the pad) | 2 apertures 1.85 x 2.65, 1.075 from the centre (p.80) | same | 1 window = the pad (100 %) |
| Stencil, leads | = land | = land (p.80) | = land | = land |
| Thermal vias | 6 x drill 0.30 / pad **0.85** in 2 x 3 at x +/-0.6, y 0, +/-1.3, plated, numbered 15, **filled and capped** (final fixes 3 Dec, D-041; was 0.30 / 0.60 open) | Fig. 7 p.13 shows 6 vias in 2 x 3 under the EP of the 2s2p test board; NOT dimensioned | none | none |
| Pin 1, numbering | top left, 1..7 down the left, 8..14 up the right (counter-clockwise from the top) | top view p.79: 1..7 along one side from the index mark, 14..8 back along the other | same | same (pin 1 drawn lower left) |
| Body | fab 3.9 x 4.9, courtyard 7.52 x 5.60 | 4.9 +/-0.1 x 3.9 +/-0.1, span 6 +/-0.2, 1.15 max (p.79) | - | - |

VS (exposed pad) to the OUT / GND / logic lands: 0.87 mm copper, fine at 26 V.
NOT from a drawing: via drill 0.30, pad 0.85 (was 0.60), the 1.2 x 1.3 spacing (only count and arrangement are from Fig. 7). The vias are inside the paste windows except the middle pair (in the 0.30 slot between the windows): plug or tent them at fab (as TI's note 5 for its DRR says) or accept some solder wicking.
**Final fixes, 3 Dec 2026 (CRITIC 2026-12-04_final_readiness M3, DECISIONS D-041):** pads 0.60 -> 0.85 mm, the project via at 2 oz (`calcs/layer_count.md` V6g rule 3: ring 0.275 mm against JLC's 0.254 mm 2 oz multilayer PTH ring, `datasheets/jlcpcb_capabilities.md` 'Traces'). Same 2 x 3 grid: 0.35 mm copper between pads across, 0.45 mm along, outermost pad edge 1.025 / 1.725 mm from the centre against the EP's 1.325 / 2.0 mm half-sizes [calc]: all inside the EP. They stay under the paste, so they are ordered **filled and capped (JLC via-in-pad, resin filled and plated over, POFV)**; the footprint carries it in its descr and as a Cmts.User note ("VIA-IN-PAD: 6x 0.3/0.85 FILLED+CAPPED (JLC POFV)"). JLC: "Vias are filled with epoxy resin or copper paste and then plated over", "the default for 6-layer and above", "compatible with via diameters from 0.15 to 0.55 mm" (capability page, read 3 Dec 2026): the 0.30 drill is inside. **Cost on a 4-layer board: NOT ON FILE** (the page gives no price; read it off the quote, no order placed). Fallback if Adi refuses via-in-pad: the same six vias tented from the bottom only (the Fig. 7 p.13 arrangement), accepting some wicking from the top. Load check: `kicad-cli fp export svg -o out/footprints kicad/dome-a-core/libs/dome-a-local.pretty`, 14 of 14 footprints plotted, exit 0 (3 Dec 2026).

**Exposed-pad sweep for the same issue (3 Dec 2026, every V7 part with an exposed or thermal pad, `state/LIBRARY_V7.md`):** only the BTG7016A footprint has vias inside a pad. LM74800 DRR (U407, U437): pad 13 is RTN, "Leave exposed pad floating" (SNOSD95C p.3), no vias (section 2 above): no issue. BQ25756 TQFN-36 (U101, EP = PGND): no vias in the footprint; the datasheet shows 16 (p.81), added at layout. TPS56837 (U1001): no exposed pad (p.3). The power FET drain pads (TDSON-8, DFN-5) have no vias in their footprints. **Layout rule from here (D-041):** any via placed inside a pasted pad (U101's EP, FET drain / source pads) is the 0.3 / 0.85 via, filled and capped, and goes on the same POFV order note; vias beside a pad (not under paste) stay plain and tented.
Symbol: 15 pins = p.7, p.8 one for one: 1 GND, 2 IN, 3 DEN, 4 IS, 5 I2t, 6 IDL, 7 OCT, 8 9 10 12 13 14 OUT (six separate pins, all "passive", to be joined on SL_VIN; p.8 note 1), 11 NC (no_connect), 15 = EP = VS. EasyEDA's symbol has the same numbers and names (EP as "EP"). The BTS7008-1EPP fallback fits the same footprint and symbol (pins 5 to 7 n.c. on that part, btg7016a-1epw.md section 0).
EasyEDA disagreement, stated: its leads are 0.39 mm longer toward the exposed pad than Infineon's land and its EP is printed with 100 % paste. Not used.

### LM74800 (LM74800QDRRRQ1 C3215600 / LM74800MDRRR C7216630), U407 U437 (new, drawn: PASS)
`dome-a-local:TI_DRR0012E_WSON-12_3x3mm_P0.5mm_EP1.3x2.5mm`, symbol `dome-a-local:LM74800_DRR`. Datasheets: lm7480-q1.pdf (SNOSD95C) p.43 outline, p.44 land, p.45 stencil, p.3 Table 6-1; lm7480.pdf (SNOSDD8) p.40 to p.42 are the same drawing 4224874/C (text compared line by line), Table 6-1 p.3 identical. LCSC lists C7216630 as LM74800MDRRR and C3215600 as LM74800QDRRRQ1 (Copper parts_get, 3 Dec).

| Feature | Footprint | TI DRR0012E | KiCad `WSON-12-1EP_3x3mm_P0.5mm_EP1.5x2.5mm` | EasyEDA C7216630 / C3215600 (identical) |
|---|---|---|---|---|
| Lead lands | 12 x 0.62 x 0.25, R0.05 corners, pitch 0.5, columns +/-1.39 | 12X (0.62) x 12X (0.25), 10X 0.5, 2X (2.78), R0.05 (p.44) | 0.875 x 0.25 at +/-1.438 | 0.622 x 0.25 at +/-1.41 |
| Thermal pad | pad 13, 1.3 x 2.5, no vias | (1.3) x (2.5); package pad 1.2 to 1.4 x 2.4 to 2.6 (p.43, p.44) | **1.5** x 2.5 | 1.3 x 2.5 |
| Stencil, pad 13 | 2 windows 1.21 x 1.1 at +/-0.65 (82 %) | 2X (1.21) x 2X (1.1), 2X (0.65), "82 % printed coverage" (p.45) | 4 windows 0.6 x 1.01 | 1 window = the pad (100 %) |
| Mask | board default expansion (NSMD) | non-solder-mask-defined preferred, 0.07 max all round (p.44) | - | - |
| Pin 1 | top left, 1..6 down the left, 7..12 up the right | p.43: pin 1 by the chamfered EP corner, 1..6 one side, 7..12 back up | same | same |
| Body | fab 3.0 x 3.0, courtyard 3.90 x 3.60 | 2.9 to 3.1 square, 0.8 max (p.43) | - | - |

Pad 13 (RTN): "Leave exposed pad floating. Do Not connect to GND plane" (SNOSD95C p.3, SNOSDD8 p.3) and "Connecting RTN to GND disables the Reverse Polarity protection feature" (lm7480.md section 2): so the footprint has NO thermal vias (TI's three 0.2 mm vias are optional, p.44 note 5), and the intent puts U407.13 / U437.13 in `nc`. In the schematic put a no-connect flag on pin 13; at layout keep the island off every net and pour.
KiCad's WSON-12 3 x 3 is not TI's DRR: its thermal pad is 1.5 wide (TI 1.3, package max 1.4) and its leads are 0.875 long. Not used.
Symbol: 13 pins = Table 6-1: 1 DGATE, 2 A, 3 VSNS, 4 SW, 5 OV, 6 EN/UVLO, 7 GND, 8 HGATE, 9 OUT, 10 VS, 11 CAP, 12 C, 13 RTN. EasyEDA's symbol has the same 13 numbers and names. One symbol for both orderable parts: Value / MPN / LCSC are set per placed instance.

### Molex 43045-2001, J1001 (V6: was the 14-circuit 43045-1401; PASS)
KiCad `Connector_Molex:Molex_Micro-Fit_3.0_43045-2000_2x10_P3.00mm_Horizontal`. Drawing: Molex SD-43045-001 rev H1, molex_sd-43045_microfit_ra_header.pdf p.1 (rendered). 43045-2001 is finish B of the 43045-2000 row of the finish table (p.1): one drawing, one footprint.

| Feature | KiCad footprint | Drawing (p.1) |
|---|---|---|
| Holes | 20, drill 1.02, pads 1.5 | dia 1.02 +/-0.05 typ (pad size not given) |
| Pitch / rows | 3.00 / 3.00 | 3.00 +/-0.10 non-accum. / 3.00 +/-0.10 |
| Pegs | 2 NPTH 3.00 at x 2.16 and 24.86, y -4.32: 22.70 apart, centred on the 27.0 row | dia 3.00 +/-0.05; C = 22.70 for 20 circuits; 2.15 +/-0.05 from the end column; 4.32 +/-0.08 in front of the circuit 1 row |
| Numbering | 1..10 in the row next to the pegs, 11 above 1, 20 = last | circuit 1 in the row next to the pegs, circuit 2 beside it, last circuit diagonally opposite (top) |
| Body | courtyard 35.25 x 13.76 | A 33.65, B 27.00 for 20 circuits; 9.91 deep, 7.37 high |

The KiCad drawing is the component-side layout turned 180 deg (rotation, not mirror). Note 7 (p.1): the header must sit within 10.16 mm of the board edge so the receptacle clears the board: a placement rule. `Connector_Generic:Conn_02x10_Top_Bottom` numbers 1..10 / 11..20 the same way.

### JST B2PS-VH, J1201 (V6b: was 43045-0400; PASS)
KiCad `Connector_JST:JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal`. Drawing: jst_vh.pdf p.3 (side-entry header table and figure), p.4 (PC board layout, side entry type), both rendered.

| Feature | KiCad footprint | Drawing |
|---|---|---|
| Holes | 2, drill 1.70, pad 2.7 | dia 1.65 +0.1 / 0 (p.4): 1.70 is inside the band |
| Pitch | 3.96 | 3.96 +/-0.05 (p.4) |
| No. 1 circuit | pad 1 (square) at the left, body toward +y | "No. 1 circuit" at the left, viewed from the mounting surface (p.4 note 1) |
| Body | 7.86 wide | B = 7.86 for 2 circuits (p.3); 8.5 high, 10.9 deep (p.3) |
| Board edge | - | hole row 7.2 min from the PC board edge, mated length (20.5) (p.4) |

EasyEDA C158007 (`CONN-TH_B2PS-VH-LF-SN`): pads 2.5 on 3.96 (drill not read). Agrees in pitch.

### SS54, D1201 (V6: new part; PASS)
KiCad `Diode_SMD:D_SMA`. Sheet: ss54_mdd.pdf p.1 (outline only; no land pattern: ss54.md section 1).

| Feature | KiCad D_SMA | Sheet p.1 | EasyEDA C22452 `SMA_L4.4-W2.8-LS5.4-R-RD` |
|---|---|---|---|
| Pads | 2.5 x 1.8 at +/-2.0: 0.75 to 3.25 from the centre | lead width 1.30 to 1.70; over the leads 4.70 to 5.30; foot 0.75 to 1.55: the feet lie between 0.80 and 2.65 from the centre | 2.06 x 1.54 at +/-2.5: 1.47 to 3.53 |
| Cover | every foot position covered, pad 0.1 wider than the widest lead | - | 1.54 is narrower than the 1.70 max lead |
| Polarity | pad 1 = cathode (KiCad) | "color band denotes cathode end" | pad 1 on the right |

`Device:D_Schottky` pin 1 = K = pad 1.

### 10TPB150ML, C1403 (V6: was TBD; PASS)
KiCad `Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D`. Sheet: 10tpb150ml.pdf p.1 (Panasonic POSCAP TPB, "Dimensions"; no land pattern). 10TPB150ML is size code D3L.

| Feature | KiCad footprint | Sheet p.1 (D3L) | EasyEDA C347536 `CAP-SMD_L7.3-W4.3-L-FD` |
|---|---|---|---|
| Pads | 2.07 x 2.59 at +/-3.12: 1.085 to 4.155 from the centre | L 7.3 +/-0.3, S 1.3 +/-0.2: terminal from 2.15 to 3.80 from the centre (worst case) | 2.3 x 3.0 at +/-3.35 |
| Pad width | 2.59 | W1 2.4 +/-0.1 (max 2.5) | 3.0 |
| Polarity | pad 1 = "+" | "+" polarity marking (p.1) | pad 1 = "+" |
| Height | footprint named for 3.1 mm | H 2.8 +/-0.2 | - |

`Device:C_Polarized` pin 1 = "+". The 3D model is 0.3 mm taller than the part; no effect on copper.

### BAT54HT1G, D1202 (D106, D109 DNP) (V6: new part; drawn: PASS)
`dome-a-local:D_SOD-323_onsemi_477-02` (new). Sheet: bat54ht1g.pdf p.4 "SOLDERING FOOTPRINT" and CASE 477-02 issue G (rendered).

| Feature | Drawn footprint | onsemi p.4 | KiCad `Diode_SMD:D_SOD-323` | EasyEDA C21107 `SOD-323_L1.8-W1.3-LS2.5-RD` |
|---|---|---|---|---|
| Land (along x across) | 0.63 x 0.83 | 0.63 x 0.83 | 0.60 x **0.45** | 1.00 x 0.70 |
| Gap / overall | 1.595 / 2.855 | 1.60 / 2.85 | 1.50 / 2.70 | 1.34 / 3.34 |
| Polarity | pad 1 = cathode, fab band at pad 1 | STYLE 1: pin 1 cathode | pad 1 = cathode | pad 1 left |
| Body | fab 1.8 x 1.35 | D 1.60 to 1.80, E 1.15 to 1.35, HE 2.30 to 2.70, A 1.00 max | - | - |

KiCad's SOD-323 lands are 0.45 across against onsemi's 0.83 (lead b 0.25 to 0.40, so they still cover the lead): the maker's pattern is drawn instead. `Device:D_Schottky` pin 1 = K.

### Molex 39-30-1060 (J201), 39-30-1040 (J301, J321), 39-30-1020 (J401, J431): re-check for the V6/V7 MPNs (PASS)
Drawing: Molex SD-5569-002 (55690002-SD rev A, "Mini-Fit Jr right angle header assemblies with mounting pegs"), molex_sd-5569-002_minifit_ra_header.pdf p.1, rendered (hole layouts zoomed at 200 dpi). The order table on the same sheet maps 39-30-1020 / -1040 / -1060 to 5569-02A2 / -04A2 / -06A2 ("2 = peg mount", note 6): the right drawing for the MPNs in B03 (J301, J321: 39-30-1040, 4 pins) and B04 (J401, J431: 39-30-1020, 2 pins; J201 in B02: 39-30-1060, 6 pins).

| Feature | Drawing p.1 | 5569-06A2 (J201) KiCad | 5569-04A2 (J301, J321) `copper-lcsc:CONN-TH_39301040` | 5569-02A2 (J401, J431) KiCad |
|---|---|---|---|---|
| Holes | 1.80 +/-0.05 | 6 x 1.8 | 4 x 1.8 | 2 x 1.8 |
| Pitch / rows | 4.20 +/-0.10 / 5.50 +/-0.10 | 4.2 / 5.5 | 4.2 / 5.5 | - / 5.5 |
| Pegs | 3.00 +/-0.05, 7.30 +/-0.08 in front of the circuit 1 row; 6-circuit "B" 8.40; 4-circuit 2.10 +/-0.08 off the circuit 1 column; 2-circuit on the circuit column | 2 at (0, -7.3), (8.4, -7.3) | 1 at (0, 10.05) = 7.30 in front of the row at y 2.75, midway between the columns | 1 at (0, -7.3) |
| Numbering | circuit 1 in the row by the pegs; the first circuit of the second row (n/2 + 1) above circuit 1 ("CKT #6" over "CKT #1" for 10, "CKT #3" over "CKT #1" for 4) | 4 above 1 | 3 above 1 | 2 above 1 |

All three agree with the drawing; the KiCad ones are drawn turned 180 deg from Molex's component-side view, the import in Molex's own orientation. Pads 2.7 x 3.7 (KiCad) or 3.0 round (import); Molex gives no pad size. EasyEDA C240832 (39-30-1020): holes 1.80 on 5.50, peg 3.00 at 7.30 from circuit 1: agrees.

### Keystone 3557-2 holder (F301, F321, F401, F431): re-check (PASS, open points unchanged)
Re-read keystone_3568.pdf p.1 (text layer of the 3557-2 block): "Mounting Detail" .530 [13.5] x .134 [3.4], ".063 [1.60] DIA. (4) PLS"; body .780 [19.8] x .265 [6.8], .290 [7.4] high, pins .110 [2.8] below; ".062 [1.57] (2) PLS"; contacts .016 (.41) brass. The footprint (4 x drill 1.60 at +/-6.75, +/-1.70) is still exactly that. New observation, not a disagreement with the drawing: a clip leg 1.57 wide and 0.41 thick has a 1.62 mm diagonal [calc], more than the 1.60 finished hole Keystone recommends. Fit a holder in a test hole (or ask JLC for 1.60 as the finished size, +0.1/-0) before the board is frozen; added to the open points (bench, with the fuse seated-height check).

### V8 audits of 5 Dec 2026 (schematic-capture Step 0; `scripts/library_v8.py`, `scripts/gen_lib_v8.py`)
Scope: every ref of the 435-part intent (V7 covered 404). Map: `state/LIBRARY_V8.md` / `.json`. `library_v8.py` now also checks the PIN MAP of every ref (intent pin -> symbol pin -> footprint pad); result 435 / 435 pass, 0 MISSING. Pad numbers below were read from the `.kicad_mod` files by `scripts/kicad_lib.py`; datasheet figures from the rendered or `pdftotext -layout` page named.

**Findings (library fixed, netlist untouched):**
| # | Ref(s) | Was (V7) | Problem | Now |
|---|---|---|---|---|
| L1 | R101 (WSL25122L000FEA, 2 mohm since D-069) | `Resistor_SMD:R_2512_6332Metric` (V7 keyed the row by value only) | KiCad generic land 1.225 x 3.35 with a 4.70 gap against Vishay 3.05 x 3.68 with a 1.27 gap (wsl.pdf p.2, 0.001 to 0.0049 ohm row): pads half off the terminals. CRITICAL | `dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049` (drawn and audited 30 Nov, section 2) |
| L2 | R317 R337 R423 R453 (WSLP25125L000FEA) | generic 2512 | Same: Vishay WSLP2512 5 mohm land a 2.11 / b 3.68 / l 3.18 (wslp.pdf p.2; wslp25125l000fea.md 9). CRITICAL | `dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069` (pads 2.11 x 3.68 at +/-2.645: gap 3.18, = the WSLP numbers) |
| L3 | D206 (5.0SMDJ54A/TR13) | no row (MISSING) | new unidirectional part | `Device:D_Zener` (1 K, 2 A) + `Diode_SMD:D_SMC` (pad 1 = K; band = cathode, 5.0smdj54a.md, Brightking p.1; same SMC body as D201, 5.0smdj_brightking.pdf p.2) |
| L4 | U102 U104 (TLV7022) | import types OUTA / OUTB `output` | ERC flags the intended wire-OR of pins 1 and 7 (A1_CHG_EN / A2_CHG_EN) as output-to-output (seen on the 5 Dec throwaway); TLV7022 is open-drain (tlv7022.md, p.1) | `dome-a-local:TLV7022_OD`: same pins, OUTA / OUTB `open_collector`, 2 units |
| L5 | U101 (BQ25756) | one 37-pin unit | cannot be drawn over the three charger sheets; REGN typed passive although it is the internal 5 V LDO output (bq25756.md row 24, p.4), so every IC on CHG_REGN raises "power pin not driven" | `dome-a-local:BQ25756_3U`: units A input sense / B power stage / C output sense + control; pins copied from the audited import and compared by script (37 = 37); REGN `power_out` |
| L6 | 13 polarised capacitors (C101 to C107, C160, C127, C128, C137, C138, C1403) | `Device:C_Polarized` (unnamed pins) | intent names the pins P / N; the netlist export carries no function name, so `netlist_diff.py` could not match them | `dome-a-local:C_Polarized_PN` (pin 1 P = pad 1 +, pin 2 N); footprints unchanged (pad 1 = + checked 30 Nov / 3 Dec) |
| L7 | D203 D402 D432 (BAS21) | `Diode:BAS21` | its pin 2 (type no_connect) is exported as a third function `NC`, so the part is not read by its A / K names | `dome-a-local:BAS21_AK`: pin 1 A, pin 3 K, no pin 2 (bas21.md: 2 = n.c.); pad 2 of SOT-23 stays unconnected |
| L8 | J101 J102 J402 J432 J1401 J1402 J1701 (JST GH) | `Conn_01x0N_MountingPin` | the MP pin is not in the intent: ERC "pin not connected" and an EXTRA pin in the diff | `Connector_Generic:Conn_01x0N`; the footprint's MP pads have no symbol pin and stay unconnected (as the intent) |

**New ICs, pad by pad:**
| Part | Refs | Symbol pins vs datasheet | Footprint vs maker land | Verdict |
|---|---|---|---|---|
| TCA9517ADGKR | U106 | `Logic_LevelTranslator:TCA9517ADGK` 1 VCCA, 2 SCLA, 3 SDAA, 4 GND, 5 EN, 6 SDAB, 7 SCLB, 8 VCCB = Table 4-1 (tca9517a.pdf p.4) | `Package_SO:VSSOP-8_3x3mm_P0.65mm`: 8 pads 1.625 x 0.50, pitch 0.65, centres +/-2.1125 (rows 4.225), pin 1 top-left, counter-clockwise. TI DGK0008A land (p.23): 8 x (1.4 x 0.45), pitch 0.65, rows (4.4). KiCad pads 0.05 wider (0.15 mm between pads) and reach 0.2 mm further under the body; outer edge 2.925 vs TI 2.9. No EP | PASS (IPC nominal; deviation listed) |
| INA237AIDGSR | U501 | `Sensor_Energy:INA237` 1 A1, 2 A0, 3 Alert, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 Vbus, 9 Vin-, 10 Vin+ = Fig 5-1 / Table 5-1 (ina237.pdf p.3; ina237.md 2) | `Package_SO:TSSOP-10_3x3mm_P0.5mm`: 10 x (1.45 x 0.30), pitch 0.5, rows 4.3. TI DGS0010A land (p.43): 10 x (1.45 x 0.3), pitch 0.5, rows (4.4): 0.05 per side inward, as the INA228 audit | PASS |
| PAC1954T-E/4MX | U502 | `Sensor_Energy:PAC1954x-x4MX` 1 SLOW, 2 VDD, 3 GND, 4 SCL, 5 SDA, 6 ADDRSEL, 7 SENSE3-, 8 SENSE3+, 9 SENSE4-, 10 SENSE4+, 11 SENSE1+, 12 SENSE1-, 13 SENSE2+, 14 SENSE2-, 15 GPIO, 16 PWRDN, 17 EP = Table 3-1 VQFN (pac195x.pdf p.17; pac1954.md 2) | `Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm`: 16 x (0.775 x 0.25) at +/-1.4625, pitch 0.5, EP 1.1 x 1.1, pin 1 top of the left column, counter-clockwise. Microchip C04-2508 land (p.86): X1 0.30 x Y1 0.80, C1 = C2 2.90 (centres +/-1.45), EP X2 / Y2 1.20 max. KiCad pads 0.05 narrower (lead 0.20 to 0.30, p.84), EP 1.1 (package EP 1.00 to 1.20) | PASS |
| TLV7022DDFR | U102 U104 | `TLV7022_OD` 1 OUTA, 2 INA-, 3 INA+, 4 VEE, 5 INB+, 6 INB-, 7 OUTB, 8 VCC = tlv7022.md pin table (p.4) | unchanged `copper-lcsc:SOT-23-8_L2.9-W1.6-P0.65-LS2.8-BR` (30 Nov audit, group E): read back 8 x (1.252 x 0.35) at +/-1.226, pitch 0.65 | PASS |
| LM74800QDRRRQ1 | U105 U304 U324 (new refs; U407 U437 before) | same `LM74800_DRR` symbol (3 Dec) | same DRR footprint (3 Dec) | PASS by reference |
| NX138BKVL | Q112 to Q117 (new) | `Q_NMOS_GSD` 1 G, 2 S, 3 D = nx138bk.md pin table | `TO-236AB`: pads 1 / 2 on one side 1.9 apart, 3 opposite (nx138bk.pdf p.12 Fig 19) | PASS by reference (Q105) |
| PMEG10010ELRX | D110 to D112 (new) | `D_Schottky` 1 K, 2 A = pmeg10010elr.md (bar = cathode = pin 1) | `Nexperia_CFP3_SOD-123W` (30 Nov, p.10) | PASS by reference |
| 5.0SMDJ54CA / FSV12100V | D205 / D207 (new refs) | `D_TVS` 1 / 2; `D_Schottky_AAK` 1 A, 2 A, 3 K | `D_SMC`; `TO-277A` pads 1, 2 anode, 3 cathode tab (fsv12100v.pdf p.4) | PASS by reference |
| New passives (R179 to R187, R181, R182, R203, C156 to C160, etc.) | | `Device:R` / `Device:C` | generic KiCad by the package in the intent value | PASS (generic) |

All project library files load in `kicad-cli sym export svg` / `fp export svg` (copper-lcsc 30 symbols, 38 footprints; dome-a-local 7 symbols / 9 units, 14 footprints), 5 Dec.

## 3. Passive values and candidate LCSC parts

One line per distinct value string in the intent (not merged: "100 nF" and "0.1 uF" are kept as written). Candidate = best row of
`scripts/stock_q.py` / Copper `parts_search` on 2026-11-30 (live JLC assembly stock), filtered to the same package, value, tolerance at least as tight,
voltage at least as high, same dielectric where one is given, stock >= 500; Basic before Preferred before Extended, then by stock.
**Nothing was written to the intent files.** Rows marked (!) need a decision before the number is used.

| Kind | Value as written | Package | Qty | Refs | Candidate LCSC | Maker part | Class | Stock | What the listing says | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| C | 0.1 uF 16 V X7R 0402 | 0402 | 2 | C502 C1321 | C1525 | CL05B104KO5NNNC | Basic | 26514997 | 100nF 16V X7R ±10% 0402 |  |
| C | 0.1 uF 50 V X7R 0402 | 0402 | 4 | C1006 C1010 C1011 C1017 | C307331 | CL05B104KB54PNC | Basic | 20333906 | 100nF 50V X7R ±10% 0402 |  |
| C | 0.33 uF 0402 X7R 10%, >= 10 V | 0402 | 1 | C1802 | C301942 | 0402B334K160NT | Extended | 21756 | 16V 330nF X7R ±10% 0402 | value text leaves a choice open: read it |
| C | 100 nF 0402 25 V X7R 10% | 0402 | 17 | C804 C805 C807 C808 C809 C810 C811 ... (17) | C307331 | CL05B104KB54PNC | Basic | 24005815 | 100nF 50V X7R ±10% 0402 |  |
| C | 100 nF 16 V X7R 0402 | 0402 | 6 | C1101 C1401 C1404 C1501 C1601 C1701 | C1525 | CL05B104KO5NNNC | Basic | 26514997 | 100nF 16V X7R ±10% 0402 |  |
| C | 100 pF 50 V C0G 0402 | 0402 | 3 | C706 C1014 C1604 | C1546 | 0402CG101J500NT | Basic | 2380260 | 100pF 50V C0G ±5% 0402 |  |
| C | 15 pF 0402 50 V C0G 5% | 0402 | 2 | C819 C820 | C1548 | 0402CG150J500NT | Basic | 1260033 | 15pF 50V C0G ±5% 0402 |  |
| C | 150 pF 50 V C0G 0402 | 0402 | 1 | C1001 | C106998 | CC0402JRNPO9BN151 | Extended | 495837 | 150pF 50V NP0 ±5% 0402 |  |
| C | 3.3 nF 50 V C0G or X7R 0402 / 0603 | 0402 | 1 | C705 | C1518207 | GRM1555C1H332JE01D | Extended | 89707 | 3.3nF 50V C0G ±5% 0402 | value text leaves a choice open: read it |
| C | 33 pF 5% 50 V C0G 0402 | 0402 | 2 | C1305 C1315 | C1562 | 0402CG330J500NT | Basic | 1562315 | 33pF 50V C0G ±5% 0402 |  |
| C | 4.7 uF 0402 6.3 V X5R 20% | 0402 | 4 | C801 C802 C803 C806 | C23733 | CL05A475MP5NRNC | Basic | 1858838 | 10V 4.7uF X5R ±20% 0402 |  |
| C | 47 nF X7R 0402 | 0402 | 1 | C1012 | C880605 | TCC0402X7R473K500AT | Extended | 1246481 | 47nF 50V X7R ±10% 0402 |  |
| C | 0.1 uF 10% 100 V X7R 0603 | 0603 | 6 | C1201 C1202 C1204 C1223 C1224 C1225 | C15725 | CL10B104KC8NNNC | Extended | 1440458 | 100V 100nF X7R ±10% 0603 |  |
| C | 0.1 uF 10% X7R 0603 | 0603 | 1 | C1207 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | 100nF 50V X7R ±10% 0603 |  |
| C | 0.1 uF 10% X7R 0603, >= 25 V | 0603 | 1 | C1217 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | 100nF 50V X7R ±10% 0603 | value text leaves a choice open: read it |
| C | 0.1 uF 100 V X7R 0603 | 0603 | 1 | C302 | C15725 | CL10B104KC8NNNC | Extended | 1440458 | 100V 100nF X7R ±10% 0603 |  |
| C | 0.1 uF 50 V X7R 0603 | 0603 | 3 | C501 C602 C1013 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | 100nF 50V X7R ±10% 0603 |  |
| C | 0.22 uF 50 V X7R 0603 | 0603 | 1 | C601 | C344195 | TCC0603X7R224K500CT | Extended | 480307 | 220nF 50V X7R ±10% 0603 |  |
| C | 0.47 uF 50 V X7R 0603 | 0603 | 1 | C301 | C513577 | CC0603KRX7R9BB474 | Extended | 1756610 | 470nF 50V X7R ±10% 0603 |  |
| C | 1 uF 10% X7R 0603, >= 16 V | 0603 | 1 | C1219 | C29936 | CL10B105KA8NNNC | Extended | 2681454 | 1uF 25V X7R ±10% 0603 | value text leaves a choice open: read it |
| C | 1 uF 16 V X7R 0603 | 0603 | 1 | C1603 | C93816 | 0603B105K160NT | Extended | 633386 | 16V 1uF X7R ±10% 0603 |  |
| C | 100 nF 10% 10 V X7R 0603 | 0603 | 2 | C134 C135 | C14663 | CC0603KRX7R9BB104 | Basic | 50349394 | 100nF 50V X7R ±10% 0603 |  |
| C | 100 nF 10% 100 V X7R 0603 | 0603 | 7 | C112 C114 C116 C117 C126 C130 C131 | C15725 | CL10B104KC8NNNC | Extended | 1440458 | 100V 100nF X7R ±10% 0603 |  |
| C | 100 nF 10% 25 V X7R 0603 | 0603 | 2 | C118 C119 | C14663 | CC0603KRX7R9BB104 | Basic | 50349394 | 100nF 50V X7R ±10% 0603 |  |
| C | 100 nF 10% X7R 0603 | 0603 | 3 | C1208 C1303 C1313 | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | 100nF 50V X7R ±10% 0603 |  |
| C | 100 pF 0603 | 0603 | 1 | C1218 | C14858 | CL10C101JB8NNNC | Basic | 5011436 | 100pF 50V C0G ±5% 0603 | dielectric not stated in the intent |
| C | 100 pF 5% 50 V C0G 0603 | 0603 | 1 | C1215 | C14858 | CL10C101JB8NNNC | Basic | 5011436 | 100pF 50V C0G ±5% 0603 |  |
| C | 120 pF 5% 50 V C0G 0603 | 0603 | 1 | C1222 | C107035 | CC0603JRNPO9BN121 | Extended | 991702 | 120pF 50V NP0 ±5% 0603 |  |
| C | 2.2 nF 100 V X7R 0603 | 0603 | 1 | C1236 | C113804 | CC0603KRX7R0BB222 | Extended | 125678 | 100V 2.2nF X7R ±10% 0603 | DNP: C1236 |
| C | 22 nF 10% 100 V X7R 0603 | 0603 | 1 | C303 | C313105 | CC0603KRX7R0BB223 | Extended | 72952 | 100V 22nF X7R ±10% 0603 |  |
| C | 22 nF 10% X7R 0603, >= 16 V | 0603 | 2 | C1304 C1314 | C21122 | CL10B223KB8NNNC | Basic | 945680 | 22nF 50V X7R ±10% 0603 | value text leaves a choice open: read it |
| C | 3.3 nF 10% 100 V X7R 0603 | 0603 | 1 | C603 | C113805 | CC0603KRX7R0BB332 | Extended | 21606 | 100V 3.3nF X7R ±10% 0603 |  |
| C | 33 nF 10% 100 V X7R 0603 | 0603 | 1 | C1206 | C576851 | CC0603KRX7R0BB333 | Extended | 9120 | 100V 33nF X7R ±10% 0603 |  |
| C | 33 pF 100 V C0G 0603, placeholder value | 0603 | 2 | C132 C133 | C576807 | CC0603JRNPO0BN330 | Extended | 22801 | 100V 33pF NP0 ±5% 0603 | value text leaves a choice open: read it; DNP: C132 C133 |
| C | 4.7 uF 10% X7R or X6S, >= 16 V, 0603 or 0805 | 0603 | 1 | C1216 | C389010 | GRM188Z71C475KE21D | Extended | 98216 | 16V 4.7uF X7R ±10% 0603 | value text leaves a choice open: read it |
| C | 47 nF 10% 50 V X7R 0603 | 0603 | 1 | C305 | C1622 | CL10B473KB8NNNC | Basic | 1436837 | 47nF 50V X7R ±10% 0603 |  |
| C | 470 nF 10% 16 V X7R 0603 | 0603 | 2 | C115 C129 | C1623 | CL10B474KA8NNNC | Basic | 817738 | 25V 470nF X7R ±10% 0603 |  |
| C | 470 pF 5% 50 V C0G 0603 | 0603 | 1 | C1220 | C106211 | CC0603JRNPO9BN471 | Extended | 169005 | 470pF 50V NP0 ±5% 0603 |  |
| C | 6.8 nF 10% 50 V C0G or X7R 0603 | 0603 | 1 | C1221 | C162241 | GRM1885C1H682JA01D | Extended | 42355 | 50V 6.8nF C0G ±5% 0603 | value text leaves a choice open: read it |
| C | 68 nF 10% X7R 0603, >= 16 V | 0603 | 1 | C1205 | C31658 | CL10B683KB8NNNC | Preferred | 101071 | 50V 68nF X7R ±10% 0603 | value text leaves a choice open: read it |
| C | 0.47 uF 10% 50 V X7R 0805 | 0805 | 1 | C1203 | C13967 | CL21B474KBFNNNE | Basic | 939227 | 470nF 50V X7R ±10% 0805 |  |
| C | 1 uF 10% 100 V X7R 0805 | 0805 | 6 | C113 C1214 C1301 C1302 C1311 C1312 | C5370002 | CC0805KKX7R0BB105 | Extended | 284307 | 100V 1uF X7R ±10% 0805 |  |
| C | 10 uF 0805 16 V X5R 10% | 0805 | 1 | C818 | C15850 | CL21A106KAYNNNE | Basic | 3710191 | 10uF 25V X5R ±10% 0805 |  |
| C | 10 uF 10 V X7R 0805 | 0805 | 1 | C1602 | C5189822 | CS2012X7R106M100NRE | Extended | 157941 | 10V 10uF X7R ±20% 0805 |  |
| C | 10 uF 16 V X7R 0805 | 0805 | 1 | C1402 | C95841 | CL21B106KOQNNNE | Extended | 248832 | 10uF 16V X7R ±10% 0805 |  |
| C | 4.7 uF 10% 25 V X7R 0805 | 0805 | 3 | C120 C121 C304 | C354262 | CC0805KKX7R8BB475 | Extended | 626597 | 25V 4.7uF X7R ±10% 0805 |  |
| C | 0.1 uF | - | 9 | C402 C404 C407 C432 C434 C437 C467 ... (9) | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | 100nF 50V X7R ±10% 0603 | (!) no package in the intent, 0603 assumed for the lookup; dielectric not stated in the intent |
| C | 0.22 uF | - | 2 | C401 C431 | C21120 | CL10B224KA8NNNC | Basic | 975898 | 220nF 25V X7R ±10% 0603 | (!) no package in the intent, 0603 assumed for the lookup; dielectric not stated in the intent |
| C | 1 uF | - | 4 | C461 C462 C463 C464 | C15849 | CL10A105KB8NNNC | Basic | 16457344 | 1uF 50V X5R ±10% 0603 | (!) no package in the intent, 0603 assumed for the lookup; dielectric not stated in the intent |
| C | 100 nF | - | 10 | C405 C406 C408 C409 C435 C436 C438 ... (10) | C14663 | CC0603KRX7R9BB104 | Basic | 46521773 | 100nF 50V X7R ±10% 0603 | (!) no package in the intent, 0603 assumed for the lookup; dielectric not stated in the intent |
| C | 22 nF | - | 2 | C403 C433 | C21122 | CL10B223KB8NNNC | Basic | 945680 | 22nF 50V X7R ±10% 0603 | (!) no package in the intent, 0603 assumed for the lookup; dielectric not stated in the intent |
| R | 0R 0402 | 0402 | 3 | R804 R1005 R1006 | C17168 | 0402WGF0000TCE | Basic | 11691449 | 0Ω 50V 62.5mW Thick Film Resistor ±1% ±800ppm/℃ 0402 |  |
| R | 1.00k 0.1% 0402 or 0603 | 0402 | 1 | R1020 | C852624 | RT0402BRD071KL | Extended | 470369 | 1kΩ 50V 62.5mW Thin Film Resistor ±0.1% ±25ppm/℃ 0402 | value text leaves a choice open: read it |
| R | 10.0k 0.1% 0402 or 0603 | 0402 | 1 | R1003 | C190095 | RT0402BRD0710KL | Extended | 1953429 | 10kΩ 50V 62.5mW Thin Film Resistor ±0.1% ±25ppm/℃ 0402 | value text leaves a choice open: read it |
| R | 100k 1% 0402 | 0402 | 5 | R709 R1008 R1014 R1018 R1804 | C25741 | 0402WGF1003TCE | Basic | 10695066 | 100kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | DNP: R1804 |
| R | 10k 1% 0402 | 0402 | 15 | R504 R805 R809 R810 R902 R903 R1001 ... (15) | C25744 | 0402WGF1002TCE | Basic | 30158992 | 10kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 | DNP: R805 |
| R | 1k 1% 0402 | 0402 | 10 | R602 R803 R806 R901 R1013 R1015 R1017 ... (10) | C11702 | 0402WGF1001TCE | Basic | 24720747 | 1kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 1k 1% 0402 (at most 3.47 mA even with Vf = 0; final value with the LED choice) | 0402 | 1 | R1805 | C11702 | 0402WGF1001TCE | Basic | 24720747 | 1kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 2.2k 1% 0402 | 0402 | 1 | R1022 | C25879 | 0402WGF2201TCE | Basic | 3857746 | 2.2kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 200k 1% 0402 | 0402 | 2 | R1009 R1604 | C25764 | 0402WGF2003TCE | Basic | 2984667 | 200kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 210k 1% 0402 | 0402 | 1 | R1601 | C2998176 | FRC0402F2103TS | Extended | 470229 | 210kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 27.4k 1% 0402 | 0402 | 1 | R702 | C5159682 | FRC0402F2742TS | Extended | 214203 | 27.4kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 27R 1% 0402 | 0402 | 2 | R807 R808 | C25100 | 0402WGF270JTCE | Extended | 549268 | 27Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 3.9k 1% 0402 | 0402 | 2 | R1101 R1102 | C51721 | 0402WGF3901TCE | Preferred | 361689 | 3.9kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 330R 1% 0402 | 0402 | 1 | R1021 | C25104 | 0402WGF3300TCE | Basic | 1900214 | 330Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 33R 1% 0402 | 0402 | 1 | R801 | C25105 | 0402WGF330JTCE | Basic | 3790737 | 33Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 4.7k 1% 0402 | 0402 | 8 | R601 R1007 R1019 R1402 R1602 R1606 R1609 R1703 | C25900 | 0402WGF4701TCE | Basic | 11559110 | 4.7kΩ 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 47 ohm 1% 0402 | 0402 | 2 | R1607 R1608 | C25118 | 0402WGF470JTCE | Preferred | 1224398 | 47Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 49.9R 1% 0402 | 0402 | 1 | R1004 | C25120 | 0402WGF499JTCE | Basic | 1008591 | 49.9Ω 50V 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 52.3k 1% 0402 | 0402 | 1 | R1401 | C26982 | 0402WGF5232TCE | Extended | 568573 | 50V 52.3kΩ 62.5mW Thick Film Resistor ±1% ±100ppm/℃ 0402 |  |
| R | 75.0k 0.1% 0402 or 0603 | 0402 | 1 | R1002 | C319479 | AR02BTC7502 | Extended | 22072 | 25V 62.5mW 75kΩ Thin Film Resistor ±0.1% ±25ppm/℃ 0402 | value text leaves a choice open: read it |
| R | 0R 0603 | 0603 | 9 | R129 R130 R131 R132 R133 R134 R1213 ... (9) | C21189 | 0603WAF0000T5E | Basic | 13877141 | 0Ω 100mW 75V Thick Film Resistor ±1% 0603 |  |
| R | 1.8k 5% 0603 | 0603 | 2 | R137 R138 | C4177 | 0603WAF1801T5E | Basic | 410785 | 1.8kΩ 100mW 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 10 ohm 1% 0603 | 0603 | 2 | R502 R503 | C22859 | 0603WAF100JT5E | Basic | 5264990 | 100mW 10Ω 75V Thick Film Resistor ±1% ±400ppm/℃ 0603 |  |
| R | 100R 1% 0603 | 0603 | 1 | R1214 | C22775 | 0603WAF1000T5E | Basic | 12447455 | 100mW 100Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 100k 1% 0603 | 0603 | 2 | R1207 R1222 | C25803 | 0603WAF1003T5E | Basic | 13442954 | 100kΩ 100mW 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 10R 1% 0603 | 0603 | 5 | R103 R104 R105 R106 R127 | C22859 | 0603WAF100JT5E | Basic | 5264990 | 100mW 10Ω 75V Thick Film Resistor ±1% ±400ppm/℃ 0603 |  |
| R | 10k 1% 0603 | 0603 | 15 | R115 R121 R123 R124 R125 R126 R140 ... (15) | C25804 | 0603WAF1002T5E | Basic | 38166052 | 100mW 10kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | DNP: R140 R121 |
| R | 133k 1% 0603 | 0603 | 1 | R118 | C2933141 | FRC0603F1333TS | Extended | 44948 | 100mW 133kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 14.3k 1% 0603 | 0603 | 1 | R1218 | C2933145 | FRC0603F1432TS | Extended | 182731 | 100mW 14.3kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 15.0k 0.1% 0603 | 0603 | 2 | R1216 R1217 | C326733 | RT0603BRD0715KL | Extended | 251151 | 100mW 15kΩ 75V Thin Film Resistor ±0.1% ±25ppm/℃ 0603 |  |
| R | 150k 1% 0603 | 0603 | 2 | R418 R448 | C22807 | 0603WAF1503T5E | Basic | 734117 | 100mW 150kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 16.5k 1% 0603 | 0603 | 1 | R114 | C2933155 | FRC0603F1652TS | Extended | 44387 | 100mW 16.5kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 18.2k 1% 0603 | 0603 | 2 | R1302 R1312 | C2933164 | FRC0603F1822TS | Extended | 217117 | 100mW 18.2kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 1M 1% 0603 | 0603 | 1 | R202 | C22935 | 0603WAF1004T5E | Basic | 5057367 | 100mW 1MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 1k 1% 0603 | 0603 | 7 | R603 R1203 R1206 R1209 R1227 R1305 R1315 | C21190 | 0603WAF1001T5E | Basic | 34910721 | 100mW 1kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 2.2M 1% 0603 | 0603 | 1 | R307 | C22938 | 0603WAF2204T5E | Preferred | 144859 | 100mW 2.2MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 2.87k 1% 0603 | 0603 | 1 | R117 | C2933189 | FRC0603F2871TS | Extended | 180556 | 100mW 2.87kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 204k 0.1% 0603 | 0603 | 1 | R704 | - | - | - | - | - | (!) no in-stock row met the filters |
| R | 220k 1% 0603 | 0603 | 3 | R305 R308 R309 | C22961 | 0603WAF2203T5E | Basic | 795797 | 100mW 220kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 226k 1% 0603 | 0603 | 1 | R120 | C103432 | RTT032263FTP | Extended | 43495 | 100mW 226kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 24.6k 0.1% 0603 | 0603 | 1 | R109 | - | - | - | - | - | (!) no in-stock row met the filters |
| R | 24.9k 1% 0603 | 0603 | 1 | R1204 | C137761 | RC0603FR-0724K9L | Extended | 1627724 | 100mW 24.9kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 249k 1% 0603 | 0603 | 1 | R708 | C2933177 | FRC0603F2493TS | Extended | 524297 | 100mW 249kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 3.3M 1% 0603 | 0603 | 1 | R306 | C2933199 | FRC0603F3304TS | Extended | 308203 | 100mW 3.3MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 32.0k 0.1% 0603 | 0603 | 1 | R111 | C304066 | AR03BTC3202 | Extended | 13233 | 32kΩ 50V 62.5mW Thin Film Resistor ±0.1% ±25ppm/℃ 0603 |  |
| R | 33k 1% 0603 | 0603 | 2 | R419 R449 | C4216 | 0603WAF3302T5E | Basic | 2548740 | 100mW 33kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 357k 0.1% 0603 | 0603 | 1 | R703 | - | - | - | - | - | (!) no in-stock row met the filters |
| R | 4.32k 1% 0603 | 0603 | 1 | R1205 | C2933221 | FRC0603F4321TS | Extended | 39150 | 100mW 4.32kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 4.7M 1% 0603 | 0603 | 1 | R311 | C23163 | 0603WAF4704T5E | Preferred | 157615 | 100mW 4.7MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 4.7k 1% 0603 | 0603 | 10 | R113 R116 R122 R417 R447 R1211 R1220 ... (10) | C23162 | 0603WAF4701T5E | Basic | 17358591 | 100mW 4.7kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 470k 1% 0603 | 0603 | 1 | R310 | C23178 | 0603WAF4703T5E | Basic | 786737 | 100mW 470kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 47k 1% 0603 | 0603 | 2 | R416 R446 | C25819 | 0603WAF4702T5E | Basic | 4427486 | 100mW 47kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 49.9R 1% 0603 | 0603 | 1 | R1202 | C23185 | 0603WAF499JT5E | Basic | 985869 | 100mW 49.9Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 49.9k 1% 0603 | 0603 | 1 | R1215 | C23184 | 0603WAF4992T5E | Basic | 1216422 | 100mW 49.9kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 5.36k 1% 0603 | 0603 | 2 | R1301 R1311 | C25973 | 0603WAF5361T5E | Extended | 24673 | 100mW 5.36kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 523k 1% 0603 | 0603 | 1 | R112 | C5126197 | FRC0603F5233TS | Extended | 113245 | 100mW 523kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 56k 1% 0603 | 0603 | 1 | R1221 | C23206 | 0603WAF5602T5E | Basic | 547135 | 100mW 56kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 6.34k 1% 0603 | 0603 | 1 | R1208 | C23087 | 0603WAF6341T5E | Extended | 34016 | 100mW 6.34kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | 63.4k 0.1% 0603 | 0603 | 1 | R108 | C2684568 | ARG03BTC6342 | Extended | 9680 | 100mW 63.4kΩ 75V Thin Film Resistor ±0.1% ±25ppm/℃ 0603 |  |
| R | 9.09k 1% 0603 | 0603 | 1 | R119 | C2930134 | FRC0603F9091TS | Extended | 35040 | 100mW 75V 9.09kΩ Thick Film Resistor ±1% ±100ppm/℃ 0603 |  |
| R | TBD pending the button's datasheet (may be 0 ohm), 0603 | 0603 | 1 | R1702 | - | - | - | - | - | value text leaves a choice open: read it |
| R | TBD pending the button's datasheet, 0603 | 0603 | 1 | R1701 | - | - | - | - | - | value text leaves a choice open: read it |
| R | 0R 0805 | 0805 | 1 | R128 | C17477 | 0805W8F0000T5E | Basic | 3420827 | 0Ω 125mW 150V Thick Film Resistor ±1% ±800ppm/℃ 0805 |  |
| R | 121k 1% 0805 | 0805 | 1 | R705 | C2933296 | FRC0805F1213TS | Extended | 11147 | 121kΩ 125mW 150V Thick Film Resistor ±1% ±100ppm/℃ 0805 |  |
| R | 215k 0.1% 0805 | 0805 | 4 | R412 R413 R442 R443 | C2441256 | ARG05BTC2153N | Extended | 4906 | 125mW 150V 215kΩ Thin Film Resistor ±0.1% ±25ppm/℃ 0805 |  |
| R | 249k 0.1% 0805 | 0805 | 1 | R110 | C7470230 | PTFR0805B249KN9 | Extended | 12351 | 130mW 150V 249kΩ Thin Film Resistor ±0.1% ±10ppm/℃ 0805 |  |
| R | 499k 1% 0805 | 0805 | 2 | R706 R707 | C17721 | 0805W8F4993T5E | Extended | 123740 | 125mW 150V 499kΩ Thick Film Resistor ±1% ±100ppm/℃ 0805 |  |
| R | 100k 1%, working voltage >= 100 V (1206, or 2 x 49.9k 0805) | 1206 | 1 | R201 | C17900 | 1206W4F1003T5E | Basic | 916459 | 100kΩ 200V 250mW Thick Film Resistor ±1% ±100ppm/℃ 1206 | value text leaves a choice open: read it |
| R | 10R 1% 1206 0.75 W | 1206 | 1 | R139 | C17903 | 1206W4F100JT5E | Basic | 1508472 | 10Ω 200V 250mW Thick Film Resistor ±1% ±400ppm/℃ 1206 | (!) listing is 0.25 W, the intent asks 0.75 W: not a match; DNP: R139 |
| R | 10k 1% 1206, 0.25 W, 200 V class | 1206 | 1 | R1226 | C17902 | 1206W4F1002T5E | Basic | 1930250 | 10kΩ 200V 250mW Thick Film Resistor ±1% ±100ppm/℃ 1206 |  |
| R | 1M 0.1%, working voltage >= 100 V (1206, or 2 x 499k 0.1% 0805) | 1206 | 1 | R107 | C309662 | RT1206BRD071ML | Extended | 43181 | 1MΩ 200V 250mW Thin Film Resistor ±0.1% ±25ppm/℃ 1206 | value text leaves a choice open: read it |
| R | 2.2k 1% 1206 | 1206 | 2 | R420 R450 | C2930413 | FRC1206F2201TS | Extended | 579109 | 2.2kΩ 200V 250mW Thick Film Resistor ±1% ±100ppm/℃ 1206 |  |
| R | 3.3R 0.75 W 1206, placeholder value | 1206 | 2 | R135 R136 | C2907471 | FRC1206J3R3 TS | Extended | 639264 | 200V 250mW 3.3Ω Thick Film Resistor ±200ppm/℃ ±5% 1206 | value text leaves a choice open: read it; (!) listing is 0.25 W, the intent asks 0.75 W: not a match; DNP: R135 R136 |
| R | 4.7k 1% 1206, 0.25 W | 1206 | 1 | R303 | C17936 | 1206W4F4701T5E | Basic | 1703511 | 200V 250mW 4.7kΩ Thick Film Resistor ±1% ±100ppm/℃ 1206 |  |
| R | 2R 0.5 W 1210 | 1210 | 1 | R1225 | C2999610 | FRC1210F2R00TS | Extended | 229719 | 200V 2Ω 500mW Thick Film Resistor ±1% ±200ppm/℃ 1210 | DNP: R1225 |
| R | 10 ohm | - | 4 | R402 R403 R432 R433 | C22859 | 0603WAF100JT5E | Basic | 5264990 | 100mW 10Ω 75V Thick Film Resistor ±1% ±400ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 100k 0.1% | - | 2 | R461 R463 | C122538 | RT0603BRD07100KL | Extended | 1222407 | 100kΩ 100mW 75V Thin Film Resistor ±0.1% ±25ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 100k 1% | - | 2 | R406 R436 | C25803 | 0603WAF1003T5E | Basic | 13442954 | 100kΩ 100mW 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 10k 1% | - | 2 | R405 R435 | C25804 | 0603WAF1002T5E | Basic | 38166052 | 100mW 10kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 1M 1% | - | 2 | R408 R438 | C22935 | 0603WAF1004T5E | Basic | 5057367 | 100mW 1MΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 1k 1% | - | 4 | R404 R415 R434 R445 | C21190 | 0603WAF1001T5E | Basic | 34910721 | 100mW 1kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 2.2k 1% | - | 2 | R411 R441 | C4190 | 0603WAF2201T5E | Basic | 3614120 | 100mW 2.2kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 200k 1% | - | 2 | R407 R437 | C25811 | 0603WAF2003T5E | Basic | 1462451 | 100mW 200kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 4.7k 1% | - | 4 | R409 R410 R439 R440 | C23162 | 0603WAF4701T5E | Basic | 17358591 | 100mW 4.7kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 66.5k 0.1% | - | 2 | R414 R444 | C2684569 | ARG03BTC6652 | Extended | 2593 | 100mW 66.5kΩ 75V Thin Film Resistor ±0.1% ±25ppm/℃ 0603 | (!) no package in the intent, 0603 assumed for the lookup |
| R | 806k 0.1% | - | 1 | R462 | - | - | - | - | - | (!) no package in the intent, 0603 assumed for the lookup; (!) no in-stock row met the filters |
| R | TBD (USB Type-C Rd; no source in the repo) | - | 2 | R1801 R1802 | - | - | - | - | - | (!) no package in the intent, 0603 assumed for the lookup; value text leaves a choice open: read it |
| R | TBD (no sourced value; 0R until calculated: ADC_AVDD must stay >= 2.97 V, DS p.1342) | - | 1 | R802 | - | - | - | - | - | (!) no package in the intent, 0603 assumed for the lookup; value text leaves a choice open: read it |

## 4. What is missing

### 4.1 Footprints drawn, adjusted or swapped on 30 Nov, and what is still missing
| Part | Refs | Footprint now | How | Drawing |
|---|---|---|---|---|
| Keystone 3557-2 fuse holder | F301 | `dome-a-local:Fuseholder_Keystone_3557-2_LowProfileMini` | drawn | keystone_3568.pdf p.1 |
| CSS2H-2512R-1L00F | R501 | `dome-a-local:R_Shunt_Bourns_CSS2H-2512_Kelvin` | drawn | css2h-2512.pdf p.2 |
| WSL25122L000FEA | R401, R431 | `dome-a-local:R_Shunt_Vishay_WSL2512_0R001-0R0049` | drawn | wsl.pdf p.2 |
| WSL25125L000FEA | R101, R102 | `dome-a-local:R_Shunt_Vishay_WSL2512_0R005-0R0069` | drawn | wsl.pdf p.2 |
| MWSA1004S-3R3MT | L1001 | `dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm` | drawn | mwsa1004s.pdf p.2 |
| AOTA-B201610S3R3-101-T | L801 | `dome-a-local:L_Abracon_AOTA-B201610S_Pad1-Dot` | drawn (pad 1 = dot end) | aota-b201610s3r3-101-t.pdf p.4 |
| LM5163DDAR | U701 | `dome-a-local:TI_DDA0008B_HSOIC-8_3.9x4.9mm_P1.27mm_EP2.85x4.9mm_Mask2.71x3.4mm` | KiCad footprint adjusted | lm5163.pdf p.37 |
| BSC070N10LS5ATMA1 | Q101 to Q104, Q201 | `dome-a-local:Infineon_PG-TDSON-8_BSC070N10LS5_Gap1.3mm` | import adjusted | bsc070n10ls5.pdf p.11 |
| BSC014N06NS | Q302 | `dome-a-local:Infineon_PG-TDSON-8-FL_BSC014N06NS_Drain4.4mm` | import adjusted | bsc014n06ns.pdf p.12 |
| SQJA36EP-T1_GE3 | Q301, Q601, Q602, Q1201, Q1202 | `dome-a-local:Vishay_PowerPAK_SO-8L_SQJA36EP_L6.73mm` | import adjusted | sqja36ep.pdf p.8 |
| SN74LVC1G74DCUR | U404, U434 | `dome-a-local:TI_DCU0008A_VSSOP-8_2.0x2.3mm_P0.5mm` | import adjusted | sn74lvc1g74.pdf p.23 |
| TPS16630PWPR | U1301, U1302 | `Package_SO:HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm` | KiCad standard | tps1663.pdf p.42 |
| Molex 43045-0200 | J1301, J1302 | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal` | KiCad standard | molex_sd-43045_microfit_ra_header.pdf p.1 |
| 0451010.MRL | F201 | `Fuse:Fuse_Littelfuse-NANO2-451_453` | KiCad standard | littelfuse_451_453.pdf p.4 |
| FSV12100V | D103, D104 | `Package_TO_SOT_SMD:TO-277A` | KiCad standard | fsv12100v.pdf p.4 |
| PESD5V0S1BL,315 | D1701 to D1703 | `Diode_SMD:D_SOD-882` | KiCad standard | pesd5v0s1bl.pdf p.8 |
| PMEG10010ELR / ELRX | D101, D102, D302 to D305, D701, D702 | `Diode_SMD:Nexperia_CFP3_SOD-123W` | KiCad standard | pmeg10010elr.pdf p.10 |
| SRP1265A-100M | L101 | `copper-lcsc:IND-SMD_L12.6-W12.5-SRP1265A-220M` | other import, shared with L1201 | srp1265a.pdf p.1 |
| TPS3840PL29DBVR | U463 | `copper-lcsc:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR` | other import, shared with U1801 | tps3840.pdf p.49 |

No row is FAIL any more. Still without a footprint (8 "to draw" rows, all NOT CHECKED because no part or no size is chosen): load pad pairs TP111, TP1001, TP1202; links JP101, JP1002; selector JP1201; port FETs Q401, Q402, Q431, Q432; CR2032 holder BT901; buttons SW1801, SW1802; sense resistors R1201, R1212 (the two WSL2512 footprints fit if WSL parts are chosen); C1403.

Renamed in `copper-lcsc.pretty` so they cannot be picked (15 files, prefix `DO_NOT_USE_`): CONN-TH_43045-0200, ESOP-8_L4.9-W3.9-P1.27-LS6.0-BL-EP2.6, FUSE-SMD_L6.1-W2.7, HTSSOP-20_L6.5-W4.4-P0.65-LS6.4-TL-EP2.58, IND-SMD_L11.5-W10.0_FXL1040, IND-SMD_L13.5-W12.5, IND-SMD_L2.0-W1.6_AOTA-B201610S3R3-101-T, PG-TDSON-8_L5.0-W6.0-P1.27-BL-EP, POWERPAK-SO-8_L4.9-W4.4-P1.27-BL, POWERVDFN-8_L6.2-W5.2-P1.27-LS6.0-BL, SOD-123FL_L2.7-W1.8-LS3.8-RD, SOD-882_L1.0-W0.6-BI, SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL, SSOP-8_L2.0-W2.3-P0.50-LS3.1-BR, TO-277_3P-L5.7-W4.2-LS6.5_SP1060L.

### 4.2 Parts with no LCSC number in the intent
Molex 39-30-1060 (J201), JST BM02B / BM04B / BM05B / BM06B / BM07B-GHS-TBT (J101, J402, J432, J1601, J1401, J1701, J1402), INA228AIDGSR (U501), BZT52C12 (D202),
the Keystone 3557-2 holder (not in the JLC lookup; C3661987 is the fuse), and every part marked TBD in group F: Q401, Q402, Q431, Q432, J401, J431, JP101, JP1002, JP1201, BT901,
SW1801, SW1802, D1802, R701, C704, R1201, R1212, C1403, D1201, D1202, D1203, D1204, D1301, D1302. R802, R1801, R1802, R1701, R1702 have no value yet.
Molex 43045-1401 has an LCSC number (C587604) but LCSC has no drawing for it: Copper refused the import, the KiCad 43045-1400 footprint is used.

### 4.3 Passive values with no candidate, or a candidate that does not meet the text
- 204k 0.1% 0603
- 24.6k 0.1% 0603
- 357k 0.1% 0603
- 806k 0.1%
- "3.3R 0.75 W 1206" and "10R 1% 1206 0.75 W": the lookup only returns 0.25 W parts in 1206. A 0.75 W part in 1206 has to be searched by series, or the package changed.
- Passives in block B4 and a few others carry no package at all (two NOT CHECKED rows in group G).

### 4.4 No datasheet drawing to check against
- Land pattern not in the repo: 5.0SMDJ54CA and SMDJ16A (Brightking sheets have none; Littelfuse's SMC pad table was used for SMDJ15CA), CL31B106KBHNNNE, HMK325 (both), GRM32ER71E226KE15L,
  both OS-CON capacitors (Panasonic gives terminals only), TLV8802 DGK and BAS21 / BSS84L / MMBT3904L (the outline pages were not extracted into the datasheet files).
- V1FM10 is named in F-34 as a footprint trap but is no longer in the intent: the bootstrap diodes D101 / D102 are PMEG10010ELRX. Its file `state/datasheets/v1fm10.md` is unused.

### 4.5 Things to know when the library is used
- **The intent changed while the first audit ran** (B01, B03, B04 at 00:21 to 00:23 on 30 Nov: 553 to 571 components; BAS21, ADS1115, two more BM02B headers, new 0603 / 1206 values). This file follows the newer intent.
- Two project footprint libraries: `copper-lcsc` (imports) and `dome-a-local` (11 footprints drawn or adjusted by hand, registered in `kicad/dome-a-core/fp-lib-table`).
- Imported symbols with unnamed pins are renamed and not to be used: `DO_NOT_USE_100SXV15M_C542593` (use `Device:C_Polarized`, pin 1 = "+" = pad 1), `DO_NOT_USE_FSV12100V_C895434` (use `Device:D_Schottky_AAK`, 1 A, 2 A, 3 K), `DO_NOT_USE_MMBT3904LT1G_C81464` (use `Transistor_BJT:MMBT3904`, 1 B, 2 E, 3 C), `DO_NOT_USE_430450200_C122431` (use `Connector_Generic:Conn_01x02`). Pin numbers of the four KiCad symbols were read from KiCad 10's library and compared with the pad numbers.
- The footprint link inside nine imported symbols was changed to the new footprint (LM5163DDAR, TPS16630PWPR, BSC070N10LS5, BSC014N06NS, SQJA36EP, SN74LVC1G74DCUR, TPS3840PL29DBVR and the two renamed symbols FSV12100V and 430450200).
- One package, several imported drawings, still: TI DDF (three), TI DBZ (two). DBV-5 and SRP1265A are now one footprint each.
- No footprint has thermal vias in its exposed pad (BQ25756, LM5123, LM74910, LM5163, TPS16630): add them at layout from the datasheet pages cited.
- Footprint anchor is the pad-pattern centre, not the body centre, on BSC014N06NS (0.88 mm), SQJA36EP and NTMFS5C670NL: use the courtyard, not the anchor, when planning positions. TPS16630 is now centred.
- Every imported or adjusted-import footprint is drawn in the supplier's orientation (pin 1 often at lower left or lower right, not KiCad's upper left). Rotation in the placement file must be checked in the fab's preview, most of all for L801, the polarised capacitors and the diodes. Parts moved to KiCad standard footprints (U1301, U1302, F201, D103, D104, D1701 to D1703, the eight PMEG diodes, J1301, J1302) are in KiCad's orientation: a JLC rotation correction tuned for the import no longer applies to them.
- The shunt Kelvin taps: R501 has copper stubs in the footprint; R101, R102, R401, R431 do not, their sense pairs leave the inner pad edges at layout.
- JLC class as returned by the lookup: every imported part is Extended except W25Q128JVSIQ (Basic).
- Seated height of F301 (fuse in its holder) is not on any drawing: 8.4 to 15.0 mm.

### 4.6 Before schematic capture
1. Use only names WITHOUT the `DO_NOT_USE_` prefix, for footprints and for symbols. The names to use are in the table of section 1 and in `state/footprints.json` (`footprint`, `symbol`; the failed name is in `superseded_footprint`).
2. Do not run the LCSC import again for the same part numbers: it would write the failed footprints and the unnamed-pin symbols back under their original names, next to the `DO_NOT_USE_` copies, and could put the old footprint links back into the symbols. If an import has to be repeated, check `git status` on `kicad/dome-a-core/libs/` afterwards.
3. `state/calcs/pi_rail.md` and `state/calcs/pi_rail.py` still name the FXL1040 footprint for L1001. The footprint is now `dome-a-local:L_Sunlord_MWSA1004S_11.0x10.0mm`; those two files were not edited here.
4. No footprint has thermal vias yet (see 4.5).
5. The eleven SVG exports in `out/footprints/` (one per `dome-a-local` footprint) were written by `kicad-cli fp export svg` and load, but the files themselves were not all looked at by eye. What was looked at: a second export of ten of them with the reference and value text hidden. `R_Shunt_Vishay_WSL2512_0R005-0R0069` was not looked at as a picture; it comes from the same script as the 2 mohm one and its pads were read back from the file. All eleven and the six KiCad standard footprints loaded through Copper's `library footprint_info`.
6. The LM5163 footprint is a deliberate deviation from the first audit's "swap to the KiCad standard footprint" (section 2): decide whether to keep it.
7. Nothing here has been placed on a board or checked by DRC: pad-to-pad clearances inside the footprints against the project rules (PRT-016) are only calculated.
