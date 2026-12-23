# Parts added, removed and changed by the solar-audit fixes (D-062 to D-066, 4 Dec 2026), for the floorplan session

The file name follows the brief (D-061 is the floorplan V17 entry; these fixes are D-062 to D-065 in `state/DECISIONS.md`).
Source: `state/CRITIC/2026-12-04_solar_audit_pre_floorplan_handoff.md` findings C1, C2, H1, H2. Netlist: `state/intent_netlist.yaml`
after this commit (413 parts). Sizes are package bodies from the maker's drawing or the footprint already used for the same part;
areas are courtyard estimates, not checked by the floorplan tools. **Nothing in `state/placement/` was edited.**

Owner, 4 Dec 2026: **no earth at the site.** There is no earth terminal, no GDT and no bond footprint on the board.

## Removed (free their space)
| Ref | Was | Block / module | Why |
|---|---|---|---|
| R161 | 300 R 0.1 % 0603, second half of the ACOV bottom resistor | B01 charger (ACUV / ACOV divider at U101 pins 33 to 35) | D-064: R109 is one 26.1 k part now |
| R163 | 19.6 k 0.1 % 0603, dock 2 ICHG leg | B01 charger, at U101 pin 9 | D-065: one shared leg resistor R162 serves both dock switches |
| R1203 | 4.7 k 0603, SL_DEN pull-down | B12 Starlink, by U1201 | D-065: DEN is tied to IN on the board; its Pi line is reused |

## Changed part, same footprint (no size change)
| Ref | Now | Footprint | Note |
|---|---|---|---|
| C108, C109, C110, C111 | GCJ32DR72A225KA01L, 2.2 uF 100 V X7R, soft termination | 1210 (unchanged) | buck input loop ceramics at Q101 / Q102. Keep the H2 flex placement rule (>= 5 mm from post pads and board edge, >= 3 mm from Mini-Fit / VH / fuse-holder bodies, long side parallel to the nearest edge) |
| C116, C117 | GCJ188R72A104KA01D, 100 nF 100 V soft | 0603 (unchanged) | ACP / ACN filter, unchanged position |
| C1209 | GCJ32DR72A225KA01L, 2.2 uF 100 V soft | 1210 (unchanged) | SL_OUT at J1201, unchanged position |
| **C104, C105, C106** | same polymers (100SXV15M, 8 x 12 mm) | unchanged | **MOVED ELECTRICALLY to the PANEL side of R101** (net PV_POS, with C101 to C103), D-066 (audit M4, `calcs/acp_acn_surge.md`). Six polymers now sit between F201 / D201 and R101.1; only C107 plus the eight 2.2 uF ceramics and C112 stay on CHG_VIN at Q101 / Q102. R101 therefore sits between the polymer bank and the FET loop; the ceramics stay hard at the FETs |
| R108 | 130 k 0.1 % TNPW (was 63.4 k) | 0603 | ACUV / ACOV divider, unchanged position |
| R109 | 26.1 k 0.1 % (was 24.3 k + R161) | 0603 | ACOV to PGND, now one part: the CHG_ACOV_MID node is gone |
| R162 | 9.76 k 0.1 % TNPW (was 19.6 k) | 0603 | the shared ICHG leg, at U101 pin 9 (see below) |
| J201 silkscreen | 'PV SERIES STRING, 52 V MAX' (was 55 V) | - | label text only (D-064) |
| TP202 silkscreen | add 'PV-, NOT GND' beside the pad | - | D-066 (audit L5). TP202 is PV_NEG = Q201 drain |

## Added
| Ref | Part | Footprint, body | Nets | Where it must sit electrically | Area (mm2) |
|---|---|---|---|---|---|
| D205 | 5.0SMDJ54A/TR13 (Brightking, unidirectional 5 kW TVS) | SMC / DO-214AB, body 7.1 x 6.2 mm, as D201 / D204 (same land pattern); cathode band on PV_NEG | K = PV_NEG, A = GND | **directly across Q201 drain and source: within 5 mm of Q201's drain pads and its source pads**, short wide copper both ends (it carries Q201's surge current, up to 57.5 A for 1 ms); PV clearance 1.0 mm rule applies (D-054) | 60 |
| D206 | 5.0SMDJ54A/TR13 (same part) | SMC / DO-214AB, 7.1 x 6.2 mm; cathode band on PV_POS | K = PV_POS (after F201), A = GND | **from PV_POS to the GND of the charger input capacitors**: beside D201 / D204 (within 10 mm), on the PV_POS copper after F201, with its anode on the same GND copper as the PV-side input polymers C101 to C103 and Q201's source; short wide copper (surge path). 1.0 mm PV clearance | 60 |
| C156, C157, C158, C159 | GCJ32DR72A225KA01L, 2.2 uF 100 V X7R soft | 1210, 3.2 x 2.5 mm, 1.9 mm tall class | CHG_VIN to GND | with C108 to C111 in the buck input loop: **as close to Q101 drain / Q102 source as C108 to C111** (the eight form the high-frequency input loop that four larger parts formed before). Same H2 flex rule | 4 x 12 |
| R179 | 3.74 k 0.1 % 0603 (RT0603BRE073K74L) | 0603 | CHG_ICHG_P to CHG_ICHG_A1 | at U101 pin 9 with R114 / R162 (ICHG node quiet, ground return short to the IC ground, layout priority 8, p.71) | 3 |
| Q112, Q113, Q114 | NX138BKVL | SOT-23 (TO-236AB), 2.9 x 2.4 mm | chain: R179 -> Q112 (G A1_CHG_EN) -> Q113 (G A2_CHG_EN) -> Q114 (G ICHG_A_EN) -> GND | in a row beside Q110 / Q111 at the ICHG node. The gates need three lanes: A1_CHG_EN (from U104 / R177, TS strip), A2_CHG_EN (from U102 / R178), ICHG_A_EN (from J1001.17) | 3 x 9 |
| R180 | 2.7 k 0402 (AF0402FR-072K7L, as R429) | 0402 | ICHG_A_EN to GND | at Q114's gate | 2 |
| TP117 | test pad 1.0 mm | pad | ICHG_A_EN | beside Q114 | 2 |

Total added about 210 mm2 (two SMC TVS 120, four 1210 48, the ICHG chain about 40), freed about 12 mm2.

## Net changes that affect lanes (no new part)
- **J1001 circuit 17 is now ICHG_A_EN** (was SL_DEN): its lane goes from J1001 to the charger ICHG cluster (Q114 / R180 / TP117), not to the Starlink switch.
- **SL_DEN is gone:** R1202 (DEN 4.7 k) now starts on SL_SW_EN, the same net as R1201 (IN 4.7 k) and R1211: keep R1201 / R1202 / R1211 together at U1201 pins 2 / 3.
- **Q111's drain moves to the shared node CHG_ICHG_P** (R162.2, Q110.D, Q111.D, R179.1): Q110 and Q111 drains are one net.
- **A1_CHG_EN and A2_CHG_EN** each gain a gate (Q112 / Q113) at the charger ICHG cluster: the two enable nets now run from the TS strip (U104 / U102) to the A cells (U304 / U324 EN) AND to the ICHG cluster.
- **CHG_ACOV_MID is gone** (R109 straight to PGND).
- PV_POS gains D206.K and C104.P / C105.P / C106.P (from CHG_VIN); PV_NEG gains D205.K; GND gains D205.A, D206.A.

## Checks the floorplan checker should carry for these parts
- D205 to Q201 drain / source pad distance <= 5 mm; D206 to D201 / D204 <= 10 mm; both on the PV clearance class (1.0 mm).
- C156 to C159 in the buck input loop cluster, same distance class as C108 to C111.
- U101 pin 9 cluster: R114, R137, C134, R162, R179, Q110 to Q114, R180, TP108, TP117.
