# Response to the solar audit (`2026-12-04_solar_audit_pre_floorplan_handoff.md`), 4 Dec 2026

Author: the design agent (not independent). Decisions D-062 to D-067 in `state/DECISIONS.md`. Owner rulings used: 3 Dec 'i need these to just charge
properly' (D-044); 4 Dec (via the coordinator) **no earth at the site** and **netlist changes that affect placement first**.
Checks: `overnight/checks/intent_check_d062.txt` (PASS, 413 parts, 188 nets), `intent_rules_d062.txt` (32 findings, all on PLAN's exception list,
map in exception 18), `seed_faults_d062.txt`. Placement delta: `state/placement/NEW_PARTS_D061.md`. No critic has reviewed these fixes yet (owed).

| ID | Sev | What was done | Evidence | Open |
|---|---|---|---|---|
| C1 | BLOCKER | Owner: no earth. D205 (5.0SMDJ54A, K on PV_NEG) across Q201; D206 (same part, K on PV_POS) PV_POS to GND, because without it a night positive common-mode surge reaches VAC through D201 + D205 in series (120 to 174 V). VAC held under 85 V to about 52 A at night / 140 A by day; Q201 under 100 V. Earth terminal / GDT / bond analysed and withdrawn. Exception 19 rewritten for the floating box; bonding scheme for a floating box written. | D-062; `calcs/pv_common_mode.md`; `state/BONDING_FLOATING_BOX.md`; `datasheets/5.0smdj54a.md`; R29 rows; seeds C1a to C1e | Negative common mode puts VAC near -1 V (under -0.3 V): residual, exception 19. D205 / D206 stock 164 (under 500), R-023. Site surge level not on file |
| C2 | BLOCKER | C108 to C111 (4.7 uF X7S standard) -> 8 x GCJ32DR72A225KA01L soft (+C156 to C159); C116 / C117 -> GCJ soft; C1209 -> GCJ soft. CIN 80 uF met by the seven polymers alone (84 uF at -20 %). PV-side fault mode (resistive failure fed by up to 198 W, no fuse opens) in RISKS R-021 and exception 9; exception 18 now maps every finding. Firmware 'PV input heater check' alarm. | D-063; `calcs/pv_mlcc_d063.md`; R26 (4.7 uF group closed); seeds C2a, C2b | GCJ DC-bias curve not on file (proxy used), R-024. A heater on the PV side still cannot be switched off by the board |
| H1 | HIGH | R108 63.4 k -> 130 k, R109 + R161 -> 26.1 k (0.1 %): ACUV 8.10 to 8.21 V, floor 8.86 to 9.07 V, ACOV 52.34 to 53.52 V (margin over cold Voc 0.70 V, was 0.62). One bypassed panel, hot, 80 m: about 10.1 V at the box, above the floor. VAC_DPM 24 V -> 8.84 V. New R4 floor row. | D-064; `calcs/charger_bq25756.md` 4d; `pv_input.md` 8; `pv_config.md` 9; ARCHITECTURE_V7 init item 8; seeds H1a, H1b, PVA | Bypass diode drop and hot Vmp ASSUMED (no panel datasheet). Boost-mode operation at 9 V on the EVM: bench case added |
| H2 | HIGH | One shared ICHG leg R162 (9.76 k) to a node switched by Q110 (dock 1) OR Q111 (dock 2) OR R179 + Q112 (A1_CHG_EN) + Q113 (A2_CHG_EN) + Q114 (ICHG_A_EN, Pi GPIO22). A pair alone 5.65 / 5.92 / 6.18 A (<= 2 x 90 % x 3.45 A); one A alone stays 2.32 A max; any dock 7.66 A max; no combination above 7.66 A; Pi reset -> 2.32 A at once. GPIO22 freed by tying the BTG7016A DEN to IN. Energy re-run per state with the 80 m cable term; stale lines and exception 15 fixed. | D-065; `calcs/ichg_hw_ceiling.md`; `calcs/energy_v6.md` 0b; R4 rows; seeds H2a to H2f, D47a | Hung-Pi residual widened to one dock line (exception 11, R-020). DEN-tied-to-IN gives up off-state open-load diagnosis (never used) |
| H3 | HIGH | Not in this brief: placement (module-internal PV pad spacing, U106 / TP101 move, KiCad custom DRC rule) belongs to the floorplan session. | - | **Open for the floorplan agent** |
| H4 | HIGH | New rule R29 (pv_tvs): every TVS across PV_POS-PV_NEG, PV_POS-GND, PV_NEG-GND must have a rating row; VRWM >= cold Voc; VBR min at -10 C > ACOV max (and > cold Voc); VC <= 85 V / 100 V unless an accepted_vc row (exception 19) names it; unidirectional orientation; minimum count. Seed F (D201 -> 5.0SMDJ33CA) now CAUGHT by R29; seeds A to E made permanent. | D-067; `scripts/intent_rules.py` r29_pv_tvs; `rules.yaml` pv_tvs; seeds PVA to PVF4; overnight/STATE.md rule log | The 0.1 %/C breakdown tempco is ASSUMED |
| M1 | MED | J201 label 'PV SERIES STRING, 52 V MAX' (ACOV minimum). ACOV hysteresis recorded: release 50.13 to 51.31 V (4.2 % under the trip, IC-fixed); a tripped string restarts after about 12 C of warming. SPEC B2 1.1 x stand-off: not met (1.046 x), logged as exception 23 with the reason (a 58 V part clamps over 85 V). | D-064 item 5; `charger_bq25756.md` 4d | Panel datasheet still not on file (R-002) |
| M2 | MED | Firmware: every near-zero / threshold rule (dock-line drop, ICHG_A_EN drop, fault check) suspended while MPPT_STAT = 10b and 2 s after. Load through a pack node analysed: pack current = path - discharge, so the path-only limit is conservative and cannot be relaxed safely; cost stated. Bench cases added. | ARCHITECTURE_V7 loop; `charge_sense.md` 8; `dawn_start.md` 5 cases 6 to 8 | Charger response time to ICHG_REG writes not on file (bench) |
| M3 | MED | DC-rated 2-pole PV isolator at the bulkhead specified (60 V / 10 A DC, breaks under load, IP65); procedure in FIELD_SERVICE; alarm text 'switch the PV isolator OFF'. Not ordered. | D-066; `state/PV_ISOLATOR.md`; `out/FIELD_SERVICE.md`; PLAN buy list | Product not chosen (no datasheet on file) |
| M4 | MED | Lumped transient model (no ngspice on this Mac): as drawn, ACP - ACN reached 272 mV at 98 A 10/1000 us and 592 mV at 300 A 8/20 us while VAC was still at or under 85 V. Fix: C104 to C106 moved to the panel side of R101 (six polymers there, C107 + ceramics at the FETs): 93 / 202 mV. R12 rows + seed M4a. | D-066; `calcs/acp_acn_surge.py/.md` | Model, not SPICE or a measurement; input ripple at Q101 with the new split is a bench item |
| M5 | MED | Evidence paths added (PARTIAL, passes stays false: schematic review / netlist diff / critic still owed) for PWR-001, PWR-013, PWR-014, PWR-015, PRT-001, PRT-002, PRT-007; PWR-016 marked as failing as worded. Exceptions 9, 15, 19 corrected. thermal.py re-run with Q108 / Q109 and the A charge pairs (all ok; L1001 overload is the old exception 10); two stale checks in thermal.py repaired. | `requirements.json`; `calcs/thermal.md`; PLAN | idle_budget.py not re-run (exception 14 still says stale) |
| M6 | MED | Not in this brief (placement / post S4). | - | **Open for the floorplan agent** |
| M7 | MED | F201 kept (PRT-007), soldered. Its job written: a fault fed by a source above the string's Isc (bench supply or external charger on the PV side, a bank wired onto the PV side). Surge ageing 26 % of I2t per 98 A pulse; spare part in the kit. | D-066; `calcs/f201_justification.md` | Pulse-cycle derating chart not on file |
| L1 | LOW | Gate-drive note corrected: only the buck leg switches in buck mode (Table 6-1 p.21): about 0.54 W, not 1.08 to 1.12 W. | `datasheets/bsc070n10ls5.md` concern 1; RISKS R-016 | Bench REGN measurement stays |
| L2 | LOW | Not in this brief (routing). | - | Floorplan / routing |
| L3 | LOW | Cable loss term in energy_v6 (default 80 m: 20 Wh/day at 4 PSH; 20 m: 5 Wh). | `energy_v6.md` 0b | Cable geometry ASSUMED |
| L4 | LOW | Precharge gap recorded (packs leaving BMS cut-off get fast charge: 2.32 A max with no Pi). | D-066 item 6; RISKS R-022 | Pack vendor's precharge spec not on file |
| L5 | LOW | TP202 silkscreen 'PV-, NOT GND'; BRINGUP note. | D-066; B02 TP202; `out/BRINGUP.md` | - |

## Parts
- Added: D205, D206 (5.0SMDJ54A/TR13), C156 to C159 (GCJ32DR72A225KA01L), R179 (3.74 k 0.1 %), Q112 / Q113 / Q114 (NX138BKVL), R180 (2.7 k), TP117.
- Removed: R161, R163, R1203.
- Changed: C108 to C111, C1209 (-> GCJ 2.2 uF soft), C116 / C117 (-> GCJ 100 nF soft), R108 (130 k), R109 (26.1 k), R162 (9.76 k), R1202 (from SL_SW_EN), J1001.17 (ICHG_A_EN), C104 to C106 (to PV_POS).

## Energy per state (`energy_v6.md` 0b, Wh/day, 80 m cable)
| State | Ceiling | 3 PSH | 4 PSH |
|---|---|---|---|
| docks and A pair, or docks only | 7.34 A | 473 | 626 |
| A pair alone (docks absent / hot / full) | 5.92 A | 473 | 625 (was 317) |
| one A pack alone, or Pi halted | 2.21 A | 303 | 317 |
Load budget 589 Wh/day (SPEC schedule): margin +37 Wh at 4 PSH.

## Owner questions
1. Sign D-062 to D-067 and exceptions 9, 11, 15, 18, 19, 23 (PLAN).
2. Panel datasheet (Voc, its tempco, bypass diodes): the ACOV margin (0.70 V) and the shading floor rest on assumed figures.
3. PV isolator product (spec in `state/PV_ISOLATOR.md`).
4. Keep the dish mast unearthed and the PV, Starlink and AudioMoth cables bundled (`state/BONDING_FLOATING_BOX.md`)?
5. Drop the arrester from the buy list (it does nothing without an earth)?
6. Pack vendor's precharge requirement (R-022).
