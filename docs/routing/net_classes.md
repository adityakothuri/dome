# Net classes (generated from design/routing.yaml)

Every net not listed is `Default`. The classes are already loaded in `kicad/dome_a.kicad_pro`;
KiCad's router uses the width and via below for each net automatically.

| Class | Worst-case A | Track width (mm) | DRC min (mm) | Clearance (mm) | Via dia/drill (mm) | Vias per layer change | Nets |
|---|---|---|---|---|---|---|---|
| Default |  | 0.2 | 0.2 | 0.2 | 0.6/0.3 |  | everything else |
| PWR_BAT | 15 | 4.2 | 0.25 | 0.25 | 0.8/0.4 | 12 | VBAT, VBUS, PWRIN_A_IN, PWRIN_B_IN, PWRIN_A_CONN, PWRIN_B_CONN |
| PWR_PV | 8.4 | 2.0 | 0.25 | 0.25 (tracks/pours 0.5) | 0.8/0.4 | 9 | PV_POS, PV_CONN_P, PV_CONN_N, MPPT_VIN1, MPPT_SW1 |
| PWR_MPPT | 8.4 | 2.0 | 0.25 | 0.25 | 0.8/0.4 | 9 | MPPT_SW2, MPPT_RSNS, MPPT_VOUT1 |
| PWR_SL | 8.6 | 2.0 | 0.25 | 0.25 | 0.8/0.4 | 8 | SL_SW1, SL_SW2, SL_RS, SL_VOUT, SL_VLOAD, SL_OUT |
| PWR_WP | 3 | 1.0 | 0.25 | 0.2 | 0.8/0.4 | 4 | WPOUT_SW, WPOUT_VOUT |
| HV_SIG | 0.6 | 0.5 | 0.2 | 0.25 (tracks/pours 0.5) | 0.6/0.3 |  | MPPT_TG1, MPPT_G1, MPPT_BST1, MPPT_SNB1, MPPT_CSNIN, MCU_AUX_OR, MCU_AUX_VIN, MCU_AUX_SW, MCU_AUX_BST |
| GATE | 0.5 | 0.4 | 0.25 | 0.2 | 0.6/0.3 |  | MPPT_TG2, MPPT_BG1, MPPT_BG2, MPPT_G2, MPPT_G3, MPPT_G4, MPPT_BST2, MPPT_INTVCC, MPPT_GVCCB, SL_HO1, SL_HO2, SL_LO1, SL_LO2, SL_GH1, SL_GH2, SL_GL1, SL_GL2, SL_BOOT1, SL_BOOT2, SL_VCC, PWRIN_A_GATE, PWRIN_B_GATE, WPOUT_GATE, MPPT_PVQ_G |
| SUPPLY | 0.5 | 0.4 | 0.2 | 0.2 | 0.6/0.3 |  | +3V3, MPPT_LDO33, MPPT_EXTVCC, PWRIN_V5, MCU_PI_3V3, SL_VIN, SL_VIN_D, MCU_LED_A, MCU_LED_K |
| SENSE |  | 0.2 | 0.2 | 0.2 | 0.6/0.3 |  | MPPT_CSP, MPPT_CSN, MPPT_CSNOUT, SL_CS, SL_CSG, SL_ISNSP, SL_ISNSN, SL_INA_P, SL_INA_N, PWRIN_SH_P, PWRIN_SH_N |

## Manufacturing limits (JLCPCB, with margin)

- min_track_outer_mm: 0.2
- min_track_inner_mm: 0.15
- min_clearance_outer_mm: 0.2
- min_clearance_inner_mm: 0.15
- min_via_drill_mm: 0.3
- min_annular_mm: 0.15
- hole_to_hole_mm: 0.5
- edge_clearance_mm: 0.4
- silk_to_pad_mm: 0.05
- annular_exempt: {'J502': 'JST PA S02B-PASK locating pegs: plated in the library with pad = hole, no electrical use (fab treats them as plain holes)'}
