# Floorplan handoff, round 32, V18 (4 Dec 2026): netlist D-073 (435 parts) on outline V9 at D 89.75

**Status: DRAFT, NOT FROZEN until the independent review.** It answers `state/CRITIC/2026-12-04_floorplan_viability.md` (1 blocker, 6 high, 8 medium, 4 low).
Supersedes `HANDOFF_V17.md`.

- Plan: `state/placement/layout_V18_D89.75.json` (own name, critic M7). sha256 `9cfd8971804a3ad515b1e5b5fbdd60b2ccba080e64da2a325fd3299035c6d09b`.
- Generator: `scripts/floorplan_gen_v18.py 89.75` (imports V17's arrangement). Modules: `scripts/build_modules_v8.py` (auto-mover retired).
- Outline: `state/placement/outline_V9.json` (`scripts/make_outline_v9.py 8`): V8 with the lower-right cut 8 mm lower and post S4 at (80.8, D-3.5). **The enclosure must accept it.**
- Checks: `out/V18_D89.75_check.txt` (checker V11, `scripts/floorplan_pack_v11.py`), `out/V18_D89.75_modules.txt` (module checker V11,
  `scripts/cluster_check_v11.py`), seeds `out/V18_seeded_faults.txt` (`scripts/pack_seed_faults_v11.py`). Drawing `out/V18_floorplan.png`.
- Rule changes (scoped D-054, PENDING OWNER SIGNATURE) and every new check: `overnight/STATE.md` "round 32".

## Result
Checker V11: **39 PASS, 6 FAIL** (corridors, flow, shared nets, routes, pv spacing, delta rules). Coverage 435 / 435, parts, enclosure, screw rule,
returns, balance, qfn post, lid mlcc, fiducials, panel PASS. Module checker V11: 8 FAILs (listed below).

## Enclosure: what changes against V17 (do not send before review; the coordinator relays)
| Item | V17 | V18 | Why |
|---|---|---|---|
| Outline | V8 | **V9**: Yb D-52 / D-62.32 cut edges at D-60 / D-70.32 (Xb 20..68.5) | charger 50.5 mm deep (D-063 second ceramic row) |
| Post S4 | (40, 86.25), round 30 proposed (44.9, 86.25) | **(80.8, 86.25)** | critic H4: U101 37 mm from the clamp (was 1.7 / 6.6 mm). The lid notch (Xb 0..35.4) leaves no room left of U101 |
| Posts S3, S13, S8, S9 | as V17 | unchanged | 5 posts (owner: 5 to 8) |
| Rest R5 | (21.9, 73.8) | (22.4, 72.3) | plate-model target, filters |
| Rest R6 | none committed | (171.34, 77.7) under the panel-button header | J1701 push 1.19 mm without it |
| Lid steps (3.5 mm) | covered the ceramics | **cut back off every MLCC**: buck Xb 10.11..30.11 / Yb 53.84..61.99, boost Xb 46.23..66.19 / Yb 53.84..61.99 | critic M6 |
| TS comparator strip | Xb 48.4 | Xb 44.5 | room for S4 |

Plate model (`screw rule`): lid worst 0.19 mm, 85 N fixed 0.34 mm, largest connector push J401 0.46 mm (limit 0.5 mm, MY figure).

## Finding by finding
| Finding | Status | Evidence |
|---|---|---|
| B1 V18 on V9, own name, hash, clean runs on 435 | done except the named FAILs below; enclosure acceptance owed | check files above |
| H1 ICHG cluster | **closed**: R181 0.67 mm from pin 9, placed first by rule; TP118 beside it; the network poured east of pin 9 | module check `R181 to U101 pin 9` |
| H2 hot loops | **closed for polarity**: ceramics turned by rule (`orient_loop_caps`), C110 / C111 / C122 / C123 / C126 turned; pad-based metric: buck 5.0 mm2 (C112) / 14.5 mm2 (C109), boost 3.0 / 6.9 mm2, none crossed; Q102 / Q103 own GND fields (`returns` PASS) | `delta rules` hot-loop lines |
| H3 PV clearance | **scoped rule implemented, PENDING OWNER SIGNATURE**; auto-mover retired; R103 back at C115 (Kelvin end 0.84 / 0.85 mm to R103 / R104) | `pv_rule18.py`, STATE.md |
| H4 QFN at a post | **closed on the board side**: S4 moved (enclosure to accept); no SPEC strain limit written (owner decision) | `qfn post` |
| H5 delta rules + Kelvin | **implemented and seeded** (S20 to S31, K1 / K2) | seeds file |
| H6 control lanes | I2C_A_SCL now has its lane; P1 / P2_CHG_EN channel-routed (166 / 192 mm, `channels` PASS); **open**: PI_3V3 still 2 pieces, CHG_VABS and P1_NTC_ADC without a lane | `shared nets` |
| M1 D205 | **open**: GND pad 8.12 mm from Q201's source (PV_NEG 1.22 mm). The 15.2 mm PV column cannot hold D205 across both; owner: accept 8 mm in writing or allow a wider PV block | `delta rules` |
| M2 pin clamps | **open**: D110 3.21 mm, D111 5.76 mm, D112 5.16 mm (3.0 asked); C113 / C114 / C115 / R103 / R104 (TI priorities 9 / 11) hold the space at pins 29 to 33 | `delta rules` |
| M3 second ceramic row | 6.56 mm from the FET pads, within the 8 mm rule (my figure); same-net facing pads row to row | module check |
| M4 gate / Kelvin length | not re-measured to the 15 mm target; for the routing round | - |
| M5 flow | **open**: Pi chains 0.86 to 1.05 W against 0.78 / 0.91 W budgets (owner ruling on D-023) | `flow` |
| M6 MLCC under steps | **closed** | `lid mlcc` |
| M7 names / hashes | **closed** | first line of every check output |
| M8 fiducials / rails | **closed on paper**: 3 fiducials (-12, -34), (174, 63), (161, -56); 5 mm rail frame, 20 tabs 2.5 mm from every body; JLC DFM check owed before Gate 2 | `fiducials`, `panel` |
| L1 Starlink figure, L3 thermal | not touched (SPEC / calcs owner) | - |
| L2 quiet lane by D104 | `quiet lanes` PASS on V18 | check |
| L4 stale modules | closed: b12_switch_v8 placed, R1203 gone, coverage 435 / 435 | `coverage` |

## Named FAILs (nothing waived)
1. `corridors`: L_switch_adc 269 mm for 95 mm; R_PI_3V3_conn_pi 122 mm for 36 mm (detours).
2. `flow`: Pi chains over budget (M5).
3. `shared nets` / `routes`: PI_3V3 in 2 pieces; CHG_VABS and P1_NTC_ADC without a lane.
4. `pv spacing`: R139.1 (PV_POS, DNP damping resistor) 0.76 mm from TP104 (CHG_OUT test pad), 1.0 needed.
5. `delta rules`: D205 (M1), D110 / D111 / D112 and their symmetry (M2).
6. Module checker only: the ACP / ACN Kelvin lane crosses Q105's pads (the S-side quiet pour with its new 0.3 mm gap put Q105 on the lane).

## Next session does first
Fix the Kelvin / Q105 crossing and the R139 / TP104 pair in the charger build; get owner rulings on the scoped D-054 rule, D205 at 8 mm and the clamp
distances; route PI_3V3, CHG_VABS, P1_NTC_ADC; then an independent pcb-critic on V18 (artifacts only) and the enclosure's written acceptance of outline V9.
