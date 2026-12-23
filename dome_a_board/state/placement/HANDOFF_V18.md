# Floorplan handoff, round 32, V18 (4 Dec 2026): netlist D-073 (435 parts) on outline V9 at D 89.75

**Status: DRAFT, NOT FROZEN until the independent review.** It answers `state/CRITIC/2026-12-04_floorplan_viability.md` (1 blocker, 6 high, 8 medium, 4 low).
Supersedes `HANDOFF_V17.md`.

- Plan: `state/placement/layout_V18_D89.75.json` (own name, critic M7). sha256 `a1e5ac700b4f3dfbec3cad84f8e0c2a3f97f3a8f39889097342127ef89384e03` (round 32b).
- Generator: `scripts/floorplan_gen_v18.py 89.75` (imports V17's arrangement). Modules: `scripts/build_modules_v8.py` (auto-mover retired).
- Outline: `state/placement/outline_V9.json` (`scripts/make_outline_v9.py 8`): V8 with the lower-right cut 8 mm lower and post S4 at (80.8, D-3.5). **The enclosure must accept it.**
- Checks: `out/V18_D89.75_check.txt` (checker V11, `scripts/floorplan_pack_v11.py`), `out/V18_D89.75_modules.txt` (module checker V11,
  `scripts/cluster_check_v11.py`), seeds `out/V18_seeded_faults.txt` (`scripts/pack_seed_faults_v11.py`). Drawing `out/V18_floorplan.png`.
- Rule changes (scoped D-054, PENDING OWNER SIGNATURE) and every new check: `overnight/STATE.md` "round 32".

## Result
Checker V11 (round 32b): **40 PASS, 5 FAIL** (corridors, flow, shared nets, routes, delta rules). Coverage 435 / 435, parts, enclosure, screw rule,
returns, balance, pv spacing, qfn post, lid mlcc, fiducials, panel PASS. Module checker V11: 1 FAIL (D205). Round 32 (commit 980ec85) was 39 / 6 with 8 module FAILs.

## Enclosure: what changes against V17 (do not send before review; the coordinator relays)
| Item | V17 | V18 | Why |
|---|---|---|---|
| Outline | V8 | **V9**: Yb D-52 / D-62.32 cut edges at D-60 / D-70.32 (Xb 20..68.5) | charger 50.5 mm deep (D-063 second ceramic row) |
| Post S4 | (40, 86.25), round 30 proposed (44.9, 86.25) | **(80.8, 86.25)** | critic H4: U101 37 mm from the clamp (was 1.7 / 6.6 mm). The lid notch (Xb 0..35.4) leaves no room left of U101 |
| Posts S3, S13, S8, S9 | as V17 | unchanged | 5 posts (owner: 5 to 8) |
| Rest R5 | (21.9, 73.8) | (20.4, 74.3) (d9b572a) | plate-model target, filters |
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
| M8 fiducials / rails | **closed on paper**: 3 fiducials (-18, -6), (186, -3), (93, 65) (d9b572a); 5 mm rail frame, 20 tabs 2.5 mm from every body; JLC DFM check owed before Gate 2 | `fiducials`, `panel` |
| L1 Starlink figure, L3 thermal | not touched (SPEC / calcs owner) | - |
| L2 quiet lane by D104 | `quiet lanes` PASS on V18 | check |
| L4 stale modules | closed: b12_switch_v8 placed, R1203 gone, coverage 435 / 435 | `coverage` |

## Named FAILs (nothing waived), round 32b
1. `delta rules` (and module checker): D205's GND pad 8.12 mm from Q201's source (5.0 mm). **Exact blocker:** D205 (SMC, 9.8 mm courtyard) must lie
   along Q201's drain-to-source axis to meet both pads; the PV block's left column is 8.6 mm wide, and the TVS column beside it (6.7 mm, D201 / D204 in
   line, D-055) cannot move because the leg is Xb 2.6..20 at Yb >= 0.5 (15.9 mm usable with the 0.75 mm box margin; the block is 15.28 mm). The room
   exists at Q201's own height (Yb -18..-5, where the leg reaches Xb -16 beside J201) but the floorplan places each module as one rectangle, so the
   fix is to split the PV block into two placements (Q201 + D205 + gate parts; fuse + TVS column) with D205 horizontal under Q201 (both pads <= 2 mm).
   One generator round; not done in this bounded round.
2. `flow`: Pi chains 0.86 / 0.87 / 1.05 / 1.02 W against 0.78 / 0.78 / 0.91 / 0.91 W. The loss sits in VLOAD_PI_B (bottom, 99 mm at 2.5 mm, 9.73 mohm):
   it is pinched to 2.5 mm along Yb 0.5..3 by the battery headers' through-hole pads. Tried: split at J_VPK in the left leg so the leg stretch is
   drawn wide (3.5 mm fitted). Both junction places failed the checker (the pieces overlap and `corridors` counts 11.8 A in the shared rect, or the
   chain walk loses the bus), so the split is OFF (`G.T["VPK"] = None`). Needed: a split piece model in the checker, or the Pi feed on another path.
3. `shared nets` / `routes`: PI_3V3 in 2 pieces (R_PI_3V3_switch: no 0.30 mm strip from the Starlink switch); CHG_VABS (charger to J1001) and
   P1_NTC_ADC without a lane. Three new route orders putting them first did not change the result (the grid router has no rip-up).
4. `corridors`: L_switch_adc 269 mm for 95 mm, R_PI_3V3_conn_pi 122 mm for 36 mm (same router limit; relocating the ADC is the next step).

Closed in round 32b: Kelvin lane over Q105 (the build's module check shifted the Kelvin routes in place; fixed), R139 / TP104 (TP104 re-seated),
D103 / Q105 0.6 mm (split nudge), clamps D110 3.21 / D111 5.76 / D112 5.41 mm, D111 / D112 one turn (coordinator ruling: 6 mm, pending owner signature).

## Round 32c (coordinator): PV block split tried, flow-check hole closed
- Split built: `b02_pv_v9` (fuse + TVS column, D201 / D204 in line as before) and `b02_pvret_v9` (Q201 axis vertical, D205 beside it: 2.57 mm from
  Q201 on BOTH pads). Placed below the PV header at (-12.5, -37.25). One generator run: D205 passes, but PV_NEG from the header to the TVS column
  found no 3.25 mm top strip, PV_NEG_Q came 0.5 mm from the header box, PV_CONN_P grew to 44 mm, one fill region floated: 38 / 45. **Not adopted**
  (owner: no more rounds); the committed layout stays. To finish it: route PV_NEG header -> TVS on the bottom under the vacated Q201 slot, list
  b02_pv_v8 as dropped, and tie the fill region. Run kept in `out/tmp/r32c/`.
- `flow` now FAILs a bus with a hole in the middle (see STATE.md round 32c); seed S32.

## Round 33 (critic `2026-12-04_floorplan_V18_review.md`, coordinator: explicit placement, one run)
Layout sha256 63e2b5cc...ec43. Checker V11: **39 PASS / 6 FAIL** (corridors, returns, flow, shared nets, delta rules, routes); module checker 13 FAILs.
Charger table (module frame, `CHARGER_TABLE` in `scripts/build_modules_v8.py`; the per-capacitor turning rule is retired):

| ref | x | y | rot | reason |
|---|---|---|---|---|
| C112 | 22.69 | 27.81 | 0 | F2: buck HF 0603 across the pair: CHG_VIN pad over Q101's drain side, GND pad over Q102's source side (TI Fig 9-1, EVM C80) |
| C109 | 22.70 | 30.15 | 0 | F2: buck input 1210 across the pair (column A, first; the declared 'through one 4.7 uF' loop): CHG_VIN pad on the VIN strip over Q101, GND pad on the GND strip over Q102 |
| C108 | 22.70 | 33.35 | 0 | F2: buck input 1210 across the pair (column A, second) |
| C110 | 26.85 | 33.60 | 270 | F2: buck input 1210 in the row between the GND bar (y 29.0..31.3, from Q102's source) and the VIN bar under the polymers: GND pad down, VIN pad up |
| C111 | 30.05 | 33.60 | 270 | F2: as C110, second in the row |
| C156 | 33.25 | 33.60 | 270 | F2: as C110 (D-063 second four), third in the row |
| C157 | 36.45 | 33.60 | 270 | F2: as C110, fourth in the row |
| C158 | 39.65 | 33.60 | 270 | F2: as C110, fifth in the row |
| C159 | 42.85 | 33.60 | 270 | F2: as C110, sixth in the row |
| C126 | 52.66 | 27.81 | 180 | F2: boost HF 0603 across the pair: GND pad over Q103's source, CHG_OUT pad over Q104's drain (EVM C17) |
| C123 | 52.66 | 29.70 | 180 | F2: boost output 1206 across the pair, column (first; the declared 'through one 10 uF' loop): GND pad left over Q103, CHG_OUT pad right over Q104 |
| C122 | 52.66 | 32.00 | 180 | F2: as C123, second |
| C124 | 52.66 | 34.30 | 180 | F2: as C122, third |
| C125 | 52.66 | 36.60 | 180 | F2: as C122, fourth; under the CHG_OUT polymers' pads |
| D103 | 25.10 | 15.98 | 90 | F1: DNP Schottky across Q102 turned so its SW1 tab is part of the SW1 pour in the band and its GND pins sit below the band |
| R131 | 30.95 | 14.40 | 0 | F1: Q101 gate resistor out of the SW1 band, by U101's gate-drive pins; the gate leaves Q101 pin 4 into the inter-FET gap and drops through one via (critic F1) |
| R135 | 15.00 | 14.85 | 0 | F1: SW1 snubber resistor out of the band, left of the SW1 pour's end at Q101 pin 1 |
| C132 | 18.90 | 14.60 | 0 | F1: SW1 snubber capacitor (DNP) beside R135, under the band |

- **F1 (switch node):** the band y 16.0..19.6 under both buck pin rows holds only SW1 copper now (D103's tab, TP102); R131 sits by the driver, the gate leaves pin 4 into the inter-FET gap and drops through one via. Q105 / R111 / R113 / TP105 moved off the new D103 / C132 places.
- **F2 (ceramics):** C112 + C109 + C108 across the buck pair; C110, C111, C156 to C159 in a row between a GND bar over L101 and the VIN bar under the polymers (all on top, no vias); C126 + C123, C122, C124, C125 in one column across the boost pair.
- **F4:** hot-loop path limit including the switch-node leg, 1.2 x the ideal path (capacitor pads on the FET pads). HF loops pass (buck 24.5 / 29.7 mm, boost 20.4 / 23.4 mm); the boost 10 uF loop is 24.1 against 23.4 (FAIL), the buck 4.7 uF loop passes.
- **Not closed:** F3 (FB / ILIM / FSW / ICHG_N network 8 to 25 mm from its pins: no free place near pins 9 to 12 and 36 without re-placing the ICHG cluster); C158 / C159 now 10.7 / 13.7 mm from the FET pads (the 8 mm delta rule); `returns`: the boost column took G_Q103's place (Q103 has no GND field of its own); D205 (split built, not adopted). Seeds were not re-run on this layout (owner: one run).

## Round 34 (5 Dec, coordinator + final audit `2026-12-05_floorplan_final_audit.md`), one round
Layout sha256 a0d2860e...0606. Checker V11: **39 PASS / 7 FAIL** of 46 rows (new row `pad nets`); module checker 7 FAILs (all F3).
- **Closed:** D205 (PV block split adopted: `b02_pv_v9` + `b02_pvret_v9` below the header, D205 2.57 mm from Q201 on both pads); C158 / C159 moved
  left of Q101's VIN strip (within 8 mm); boost 10 uF loop within its limit (reference corrected to the capacitor's real size, logged); Q103 has its own
  GND field (`returns` no longer names it); J1001 rebuilt from the netlist (H1) and a pin-by-pin `pad nets` row added (all 1231-odd pads match);
  tabs keep 1.5 mm from copper and `panel` checks copper; screw hole 3.4 mm / keep-out 7.0 mm.
- **F3 partly:** R111 2.72 mm, R117 2.19 mm (under 3 mm); R110 3.33 mm, R118 8.27 mm, R112 / Q105 / TP108 / TP109 / R114 6.1 to 8.1 mm (FAIL).
  The SE corner holds R181 / TP118 / R114 / R111 / R117 / R110 and nothing more within 3 mm; R118 (pin 36) loses to the VAC / ACP parts.
- **Regressions this run (routing):** CHG_TRUNK_1 found no 4 mm bottom strip at its far end (so `flow` sees the OV-barrier link unfed); PV_CONN_P
  now ends on F201 without its 8-via field (`fields`); a 384 mm2 bottom fill region near (104, 37) is untied (`returns`); D203 is 0.95 mm from the
  edge (`inside`, the return block sits 0.05 mm too low); I2C_A now has a lane to the charger and the bar but not to J1001 (a real gap the stale
  J1001 hid).
- **Not done:** M1 (R132 to Q102's far side: no room without moving the buck pair), M2 (connector pull: posts near J401 / J1201 / J1401 not added,
  pull not judged).

## Round 35 (5 Dec, last round: regressions only)
Layout sha256 2923ddd0...e095. Checker V11: **41 PASS / 5 FAIL** of 46 (corridors, returns, flow, shared nets, delta rules); module checker 7 FAILs (F3).
- **Fixed:** D203 1.0 mm from the leg edge (the return block 0.1 mm in: it is drawn turned, gate parts on the W side); PV_CONN_P's 9-via field F_PVCP
  at F201.1, reserved before routing so PV_POS_G keeps out (`fields`, `pads` PASS).
- **Not fixed:** CHG_TRUNK_1 still finds no 4 mm bottom strip at its START (the ovp Q109 end): CHG_LINK now ends at the barrier's lower field square
  (F02 at Xb 81.2..83.8, Yb 47..54) and its run crosses the trunk band; waypoints up the charger's E edge did not move its end. So `flow` sees the
  barrier's CHG_BUS unfed, the 384 mm2 fill under the missing trunk is untied (`returns`), and seed N3 cannot see its chain. I2C_A (now on J1001's
  circuits 2 / 3 from the netlist) has no lane from J1001 to the bar. Cause not found within the round; next step is to compare the ovp `link` lane
  target with round 33 (40a0aea, where the trunk routed).

## Round 36 (5 Dec, owner: all checks before schematic)
Layout sha256 09be4bf7...1179. Checker V11: **42 PASS / 5 FAIL** of 47 rows (corridors, flow, shared nets, delta rules, routes); module checker 3 FAILs; seeds 48 of 48 caught (N3 again, S36 new). STOPPED here (coordinator): the items below go to KiCad placement / routing.
- **Step 1 done (commit 4d48807):** the CHG trunk routes again. Cause: TP111's plated holes (re-seated in round 34) and a re-poured ICHG test pad
  stood on CHG_LINK's bottom run up the charger's E edge, so CHG_LINK took the trunk's band. TP111 is now nudge-only and a strip over the link is kept
  free of re-poured parts. `returns`, `fields`, `inside`, `pads`, `pv spacing` PASS.
- **F3:** R110 1.16, R111 2.47, R117 1.76, R118 1.63 mm (all under 3); R114 5.62, Q105 5.90 mm (under 6). Still over 6: R112 6.38, TP108 8.02, TP109
  8.66 mm. Why: within 6 mm of pins 9 to 12 stand R181 (pin 9, 2 mm rule), R110 / R111 / R117 / R114 / Q105, the SRP / SRN filter C129 / R105 / R106
  (TI priority 9) and the I2C pull-ups; the two 2.5 mm test pads do not fit as well. Moving them further out (the coordinator's suggestion) breaks
  the 6 mm figure the checker holds them to; the test pads would need the 6 mm limit lifted for test pads, or the bottom side.
- **J1201:** JST VH kind and plug room (above); `part kinds` row and seed.
- **Not done (routing, the generator's grid router has no rip-up):** I2C_A J1001 -> bar, CHG_VABS charger -> J1001, P1_NTC_ADC, PI_3V3 from the
  switch, the L_switch_adc / R_PI_3V3_conn_pi detours (critic F8 found paths at 0.1 mm for CHG_VABS, PI_3V3 and P1_NTC_ADC on the bottom: these are
  router limits, not board limits). `flow`: the Pi chains 0.86 to 1.05 W against 0.78 / 0.91 W: the bottom feed is pinched to 2.5 mm by the battery
  headers' through-hole pins along the lower edge; meeting the budget needs a wider or second feed path (a routing / layer decision), the budget
  is not loosened. M1 and M2 not started (they were to follow 1 to 3).

## Next session does first
Split the PV block (D205); a checker model for split bus pieces, then the Pi feed split; route PI_3V3, CHG_VABS, P1_NTC_ADC (move the ADC);
owner signatures on the scoped D-054 rule and the 6 mm clamp distance; then an independent pcb-critic on V18 (artifacts only) and the enclosure's written acceptance of outline V9.

## Round 37 (5 Dec, placement-reasonableness audit `state/CRITIC/2026-12-05_placement_reasonableness.md`; explicit tables, two generator runs)
Layout sha256 a5bc68e3...a795. Checker V11: **40 PASS / 8 FAIL of 48 rows** (new row `part links`); module checker 3 FAILs (the same F3 three);
seeds 55 of 55 caught in `out/V18_seeded_faults.txt` (S37 to S43 new; S30 re-targeted to C131, C154 left the charger). Tables: `CHG_R37`, `PIN_R37`, `ISO_A` / `ISO_P1` / `ISO_P2`, `PI_R37`, `SW_R37`, `PV_R37`,
`PVRET_R37` in `scripts/build_modules_v8.py` (a reason per part); applied by each builder and by `build_modules_v8.py r37` on the round-36 module
files (no search re-run). Every touched module box is frozen; cells' X pinned in `floorplan_gen_v18.py`. **Outline, posts, rests, connectors, block
places, lid steps and pedestals are unchanged** (compared field by field with round 36), so the CAD package was not regenerated; its part-box
list is now stale only for low parts (all under 1.6 mm) inside the charger, the cells, the Pi buck, the switch, the PV block, and the new block below.
- **New block `chgpin` (b01_pin_v8, 7.88 x 7.5 mm) at (36.4, 81.25)**, turned 180: the free board between the lid notch (Xb 35.4) and the TS strip
  (Xb 44.5), directly beyond U101 pins 1 to 10. It holds U106 + C154 / C155, the CE strap / divider / link, the TS fixed divider. **The enclosure
  should know**: 9 parts, tallest 1.1 mm (U106), 1.0 mm from the top edge.

| Finding | Round 36 -> round 37 (straight-line pad edge to pad edge) | Status |
|---|---|---|
| B1 ICHG network | series pairs Q112-Q113 33.1 -> 0.5, Q110-Q115 31.1 -> 0.5, Q111-Q116 28.6 -> 0.5, Q114-Q117 6.4 -> 0.5, Q113-Q114 3.9 -> 1.9; gate resistors to their gate R183 8.7 / R184 2.4 / R185 1.0 / R186 15.2 / R187 11.8 -> 0.7 each; nearest switch-node pad R186 0.58 -> 7.7, R187 0.90 -> 9.8 (all >= 7.7); Q116 out of the power stage (16.7 mm from SW pads); R137-C134 45.2 -> 0.5; every FET / gate resistor worst link <= 3.5 mm, R179 5.8 | done; R179's CHG_ICHG_N link and the test pads TP117 10.2 / TP120 11.7 / TP119 5.8 / TP121 3.8 mm are over 3 (pad room is in the row over the SRP / SRN Kelvin run only) |
| H1 U106 | A side to R174 / R175 29.6 / 28.2 -> 6.7 / 7.2, to U101 pin 1 30.2 -> 9.5; C154 32.7 -> 0.67, C155 20.2 -> 0.67 | done (B side now the long run to the bus lane) |
| H2 damping / TP101 | R139 PV_POS link 38.0 -> 4.4 (C160's PV_POS, the end of the input bank; not the ACP sense tap), C136-R139 9.4 -> 0.65, TP101 40.4 -> 1.0 (C158) | done; the pocket at R101 was tried first (run 1) and cut the buck lid step back 3.4 mm over C136: moved |
| H3 CE strap | JP102 to pin 7 23.5 -> 4.3, R159 24.7 -> 6.1, R122-JP102 46.6 -> 0.5, R142-R159 49.5 -> 1.8 | done; TP114 (CE pin pad) has no room in chgpin: 22.8 mm, in the test-pad row |
| H4 LM74800 | HGATE A1 / A2 / P2 8.1 -> 1.8, P1 14.1 -> 1.8; A pin to the shunt 7.2 / 13.0 -> 1.05 in all four; CAP cap 0.6-1.1 -> 1.1; DGATE 21.2 / 26.8 -> 14.9 in all four; Dd-a U302 8.3 -> 7.2, Dd-b U303 11.2 -> 13.3; OV barrier unchanged (DGATE 1.1, HGATE 16.9) | **partial**: DGATE <= 5 mm is not reachable in the cell: the DGATE FET's gate is the corner pad of its source column on the cell's W edge under the CHG_IN lane (pins 1-3 S, 4 G); the Dd gates are across the 6.6 mm pack-node strip; the barrier is a 5.9 mm strip with the pair drain to drain (HGATE runs past Q108). The controller group is identical in all four cells now; the Dd controllers differ (P1's entry lane is in the middle) |
| M1 gate drive | R131 turned: 17.9 -> 15.3 total; R132 20.4, R133 16.6, R134 19.4 unchanged | **not fixed**: U101 has 1 mm of room toward the FETs (C120 / C121 / C118 / R108 / C119 between it and L101); `part links` lists all four |
| M2 pin caps | C130 15.9 -> 2.5 | C131 18.2 -> 13.6, C116 9.8, C117 8.3 **not fixed**: the 3 mm round pins 13 / 29 / 30 is held by R110 / R111 / C129 / R105 / R106 and C113 / C114 / C115 / R103 / R104 (TI priorities 9 / 11) |
| M3 TS / NTC lead | R172 24.1 -> 4.6, R171 27.3 -> 5.2 | **R141 / D105 / D106 / R149 / D108 / D109 not moved to J101 / J102**: free board at J101 is 7.8 x 2.6 mm (J301, J321, post S13), at J102 none; connectors and posts are fixed |
| M4 Pi CIN | 4.9 mm (unchanged) | **not fixed**: the square E of VIN pin 8 is U1001's 11-via GND return field G_U1001; run 1 put C1009 / C1015 there and `returns` failed |
| M5 Starlink | R1204 13.0 -> 3.8, R1205 15.1 -> 6.5, R1207 17.6 -> 8.6 | partial: VS caps C1201 / C1202 keep the band under the pins, D1201 / the SL_VIN exit hold the E half of the 7.6 mm module |
| M6 PV pair | D201 turned: PV_POS-PV_NEG 0.70 -> 7.5 (PV_NEG pads face each other); R203 turned: R201 PV_POS-R203 PV_Q_D 0.66 -> 1.14 | done; `pv spacing` now tests different PV nets |
| M7 Pi EN | R1022 at C1018's EN pad 24.0 -> 0.5 (the run to JP1001 is PI_FORCE) | done |
| M8 isoP1 | R429-R430 12.8 -> 0.4; U407 group as the other three | done for the controller group |
| L1 (short audit) | SL_OUT alias dropped | done (S42) |

Checkers: `part links` (FAILS: 76 lines, the work left: gate drive x 4, LM74800 VCAP capacitors 2.2 to 2.9 mm on their anode side, test pads far from nets, pin caps, LM74800 DGATE x 4, Dd gates, U105 HGATE,
R127 26.7 (REGN -> DRV_SUP, no room at pins 23 / 24), polymer PV links); `ratsnest` LOG 6583 mm / 1316 crossings (round 36) -> 5897 mm / 923
crossings; `pv spacing` different PV nets; `pad nets` letter pins (267 more pads); SL_OUT alias removed.

**Regressions this round (routing, NOT fixed; two generator runs used):**
1. **PK_P1 (dock R pack node, 12.7 A) unrouted** -> `flow` / `balance` FAIL on P1_PK. Cause (found with a debug run of the router): moving U407's group
   to the HGATE FET emptied the top-left of the P1 cell; the CHG_TRUNK_1 via field F03 now lies as a 9 x 1 strip across P1's pack-node entry
   (Xb 80.65..92.35, Yb 43.35..44.65; round 36: 2 x 5 at Xb 80.7..83.3). **Fix for the next run:** put a pad back on that strip inside P1
   (TP407 at cell (5.80, 31.0), where C412 / C416 stood) or give the field search the round-36 square; then re-run the generator.
2. `fields`: ground-fill tie fields G_ST1 / G_ST2 with no GND within 3 mm; `returns`: a 48 mm2 bottom fill region at (133, 63) untied. Bottom
   routes moved with the new sensitive-pad positions; not traced within the run limit.
3. `shared nets`: CHG_TS2_LEAD no longer finds a lane (routed in round 36); `corridors`: R_CHG_REGN_chgpin 21 mm for 6 mm (new rail detour).
   Gains: `routes` PASS (PI_3V3 rails in one piece), R_PI_3V3_switch / R_PK_A1_rail now drawn (long).

## Next session does first
See round 37b below; then the `part links` list (M1 gate drive needs an owner ruling or a power-stage move; M2 / M3 / M4 need space decisions); then an independent pcb-critic.

## Round 37b (5 Dec, coordinator: third generator run, regressions only)
Layout sha256 d520f5e5...512b. Checker V11: **41 PASS / 7 FAIL of 48 rows** (corridors, returns, flow, fields, shared nets, delta rules, part links);
module checker 3 FAILs (the F3 three); seeds 55 of 55 caught. One table line changed: TP407 in the dock R cell to (5.80, 30.98), where
C412 / C416 stood in round 36.
- **Fixed: PK_P1 routes again** (top, as round 36); the CHG_TRUNK_1 field F03 is back at its round-36 square (Xb 80.7..83.3, Yb 39.75..46.25);
  `balance` PASS; `flow` is back to round 36's four Pi-chain budget lines only.
- **Not fixed (no one-line placement move found; router order effects of the new chgpin nets):**
  1. `returns` / `fields`: the bottom ground-fill region of 48 mm2 round (133, 63) (A2 cell, under the pack-node strip / Q328) is boxed in by
     the bottom rails R_PI_3V3_ntcP2 (Yb 56..56.5) and R_P2_CHG_I_isoP2 (Yb 66.25..66.75); R_P2_CHG_I went to the bottom because the I2C_A lane
     J1001 -> bar (L_conn_pi_bar, unrouted in round 36) now takes its inner-2 path. No GND pad lies within 3 mm of that region, so the stitcher has
     no near place and falls back to far one-via ties (G_ST1 / G_ST2 at (149.85, 69.85) / (170.85, 73.85): `fields` FAIL). Fix: a GND pad
     inside the region or the P2 enable rail kept on inner 2 (route order), not a part move.
  2. `shared nets`: CHG_TS2_LEAD finds no lane: its round-36 inner-2 run along Yb 82 is taken by the chgpin lanes I2C_A (L_chgpin_bar, Yb
     82.9..83.6) and PI_3V3 (R_PI_3V3_switch, Yb 80.75..81.25). Needs a route-order change (lanes(CHG_TS2_LEAD) before the chgpin lanes).
  3. `corridors`: R_CHG_REGN_chgpin 21 mm for 6 mm: the rail ends on the charger's REGN test pad TP105 (the router takes the large REGN pads;
     TP105 moved to the A1 NTC corner in round 37) and goes round the bottom lane L_chgpin_charger (Yb 79.75..81.25). Putting TP105 back near
     Xb 49 needs R138 / C135 moved too (two lines, not one), so it was left.
- Enclosure: outline, posts, rests, connectors, block places, lid steps and pedestals unchanged (compared with round 36); `chgpin` block added to
  `out/cad_V18/README_FOR_CAD.md` and `ENCLOSURE_NOTICE_V18.md`.

## Next session does first (after 37b)
The three routing items above (route order for CHG_TS2_LEAD and the P2 enable rail, TP105 back by the TS strip with R138 / C135), one generator run;
then the `part links` list; then an independent pcb-critic.

## Round 38 (5 Dec, owner-approved solid-U outline V10, 8 posts; layout V19)
Owner (Adi, 5 Dec 2026, verbatim): "im happy with the shape, ensure the pv in and the pi ethernet ports dont like overlap as theyre both big cables. can i put screws in the middle of the body like you proposed when they may get hot and stuff? just audit that. otherwise shape is great". DECISIONS D-080.
- **Outline V10** `state/placement/outline_V10.json` (`scripts/make_outline_v10.py`, from V9: same frame, rules, neighbours, plug edges, lead points, height limits; `owner_approval`, `envelope_extension`): 21,689 mm2 at D 89.75 (V9 17,562). **It reaches beyond the V9 envelope strips: the enclosure must confirm.**
- **Layout** `state/placement/layout_V19_D89.75.json` = `scripts/floorplan_gen_v19.py 89.75` (V18 37b imported unchanged, OUTLINE V10, pinned fiducials) **run 2** + `scripts/patch_v19_pvret.py`. Run 1 was killed by its own 25 min time cap before writing anything (`out/V19_generator_run1_timeout.txt`); run 2 took 36 min (13 route orders on the larger raster). Unpatched run-2 file and its check: `out/tmp/r38/`.
- **No part or block moved.** Posts S14 (-11.5, 77.25), S15 (185.5, 77.25), S16 (-11.5, -55.5), S17 (185.5, -55.5), S18 (15.5, -55.5), S19 (158.5, -55.5), S20 (49.8, 21), S13 (124.2, 21). Rests re-found by the same functions: R1 moved (70.55, 22.25) -> (70.55, 17.75) (the dock R rest search now finds board below the old cut); R2 to R6 unchanged. Fiducials FID1 (185, -6), FID2 (-12, -48) (was (-18, -3), on the V9 PV overhang), FID3 (95, 65). Panel tabs 20 (17).
- **Regression caused by the outline, fixed:** run 2 drew PV_POS_G on the top layer round the lower end of the PV return block (the leg now reaches Yb -60), through G_Q201's place, so `returns` FAILED (Q201 7.4 A with 0 vias). `patch_v19_pvret.py` restores PV_POS_G (inner 2) and G_Q201 exactly as V18 37b; the checker re-ran on the patched file. The generator now reserves G_Q201 before routing (`reserve_q201_field`), NOT yet run.
- **Checker V11** `out/V19_D89.75_check.txt` (sha256 08ad3c96...3e38): **43 PASS / 5 FAIL of 48** (37b: 41 / 7). Now PASS: `returns` (the 48 mm2 floating fill is gone), `fields` (G_ST1 / G_ST2 gone). Still FAIL, all present in 37b: `corridors` (R_PI_3V3_switch 154 mm (was 244), L_conn_pi_bar 255 mm NEW detour (I2C_A now drawn J1001 -> bar), L_switch_adc 198 mm (was unrouted), R_CHG_REGN_chgpin 21 mm; R_PK_A1_rail gone from the list), `flow` (Pi chains 0.88 / 0.90 / 1.08 / 1.05 W, 37b 0.85 / 0.87 / 1.05 / 1.02: +0.03 W from the re-routed rails), `shared nets` (CHG_VABS, CHG_TS2_LEAD; P1_NTC_ADC and SL_IMON now have lanes), `delta rules` (F3 three), `part links` (unchanged). `screws`, `screw rule`, `rests`, `inside`, `stretch`, `metal`, `spacing`, `panel`, `fiducials`, `qfn post` (U101 43.2 mm from S14) PASS. Module checker `out/V19_D89.75_modules.txt`: 3 FAILs (the F3 three, as 37b).
- **Seeds** `out/V19_seeded_faults.txt`: first run 51 / 55 (`out/tmp/r38/V19_seeded_faults_before_retarget.txt`): S16 / S17 / S18 / S26 were written for V18's 5-post set (S4 does not exist in V19; removing S13 leaves 7 posts, in range). Re-targeted in `scripts/pack_seed_faults_v11.py` to be independent of the post set (S16 down to 4 posts, S17 up to 9, S18 drops R6 and any post within 25 mm of J1701, S26 moves the post nearest U101 to (44.9, D-3.5)); faults unchanged in kind. Result of the re-run: see PROGRESS round 38.
- **Flex** `state/calcs/board_flex_v19.md` (`state/calcs/board_flex_v19.py`, the critic's plate model, compared with 37b): lid worst 0.206 mm (0.191), 85 N fixed 0.407 mm (0.342); every connector push 0.29 mm or less at the plug (37b 0.456, J401); pulls (reported, not judged): J201 0.956 mm (1.350), J1401 0.536 (1.499), J401 0.420 (1.788), J1201 0.470 (1.014), J1701 0.183 (1.331). U101 worst 485 ue (551). Worst MLCC 947 ue at C132 under 85 N (901 in 37b, +5 %: the top-edge post S4 is gone; the J1401 / J1201 / J401 connector MLCC peaks fall from 1145 / 831 / 1067 to 699 / 621 / 580 ue). Rests: each removed in turn, **none is redundant** (R5 carries the lid: without it 85 N gives 1.40 mm and U101 1118 ue).
- **Heat at the posts** `state/calcs/post_heat_V10.md` (`state/calcs/post_heat_V10.py`): edge posts S14 to S19 at the board temperature (60 C at 45 C air; 85 C at the 70 C design air), no source of 0.1 W within 13 mm. **Mid posts: S20 68.1 C, S13 69.7 C at 45 C air** (fin cross-check; the thermal.py spreading model gives 60.0 / 65.2 C: S13 is 4.8 mm from fuse holder F301); **93.1 / 94.7 C at 70 C air**. ASA (field material, enclosure MANUFACTURING.md:22-29) HDT 92 C at 1.8 MPa / 100 C at 0.45 MPa (Bambu ASA TDS V2.0): margin 24 / 22 K at the ground truth's 45 C point, **1 to 3 K OVER the 1.8 MPa HDT at 70 C air** (edge posts 6 to 7 K under). PETG (fit prototype only) HDT 65 C: not for the field at any post. 7 mm circles: no outer copper, no pads, no via fields at any post; PV-voltage pads 12.7 mm or more from every screw head (3.0 asked); inner 1 GND plane under all. **No cooler symmetric pair exists**: a search over the free symmetric places (`state/calcs/post_heat_V10_search.txt`) gives 68 to 70 C everywhere near; S13's side is pinned between J301 / J321 / F301. **Verdict: keep the positions; the enclosure must make the two mid posts carry the clamp on metal (brass standoff or flanged insert seated on the board, ASA only locating it), or confirm the box stays under 70 C air.**
- **PV vs Ethernet** `state/calcs/cable_clash_V10.md` (`state/calcs/cable_clash_V10.py`, enclosure kitV geometry read only): PV plug body (Xb -12.2..2.6, Yb 0.5..23.9, h 0.4..11.6) to the Ethernet plug body (Xb 29.0..46.8, Yb -21.5..-7.0, h -4.7..8.3) **27.4 mm** (26.4 in Xb, 7.5 in Yb); PV leads (6 mm OD assumed for 10 AWG) to the Ethernet plug 40.8 mm, to its cable 40.4 mm; Ethernet cable to the PV plug 27.7 mm. **They cannot overlap or press on each other.** The Ethernet cable passes 9.3 mm under the board's lower edge (it dives under the band). **Real clash found: post S20 sits on the kitV Ethernet stand-in path** (centre line 0.7 mm from the post axis, 2.6 mm overlap; the post is about 24.6 mm tall there, floor at about h -26). Smallest fix (enclosure side, no board change): route the cable (38, 4.5, -19.7) -> (38, 28.5, -21.2) -> grommet (62, 28.5): 7.5 mm from S20's axis (1.4 mm clear). Routes the enclosure must respect: `out/cad_V19/README_FOR_CAD.md` cable keep-outs.
- Note: the kitV model still carries the round-25 posts and rests; its rest (128.34, 20.25) would overlap S13 (4.2 mm, 5.5 needed): the enclosure must take the V19 lists.

## Next session does first (after 38)
Enclosure: accept outline V10, the 8 posts (S20 / S13 metal-bearing), rests (R1 moved), the Ethernet re-route; then the three routing items of 37b (CHG_VABS, CHG_TS2_LEAD, REGN detour) and the new L_conn_pi_bar detour in one generator run (it will also exercise reserve_q201_field); then an independent pcb-critic on V19.

## Round 39 (5 Dec, owner: "only concern is just screw posts and stuff (refine those) ... and create a handoff for the cad agent"; D-081)
- Posts: every symmetric alternative scored (`state/calcs/post_options_V19.md`). Only two free symmetric regions exist (the committed mid-body spot and the side edges at Yb 43.5..53.5); nothing on the top edge or the axis. Side-edge pair: push 0.498 mm, J1201 pull 1.83 mm, under the PV+ lead; six posts: push 0.501 mm. **Kept the D-080 set**; S20 / S13 get brass standoffs, the Ethernet cable takes the re-route. C132 (worst by the model) is DNP; worst fitted C116 829 ue.
- Mounting holes: M3, 3.4 mm plated, no net, 6.0 mm pad, 7.0 mm keep-out, M3 x 6 (D-081).
- Layout untouched (sha256 08ad3c96...3e38); checker re-run identical (43 / 48), seeds 55 / 55; no generator run.
- `out/cad_V19/HANDOFF_TO_CAD.md` + refreshed `board_model_V19.json`, DXF, `height_grid_V19.txt` (`scripts/cad_package/make_cad_package.py`).

## Next session does first (after 39)
Enclosure acceptance of HANDOFF_TO_CAD.md section 12; owner: post set + hole spec (D-081), 16 AWG PV inner leads, a strain limit for C116; then the 37b routing items + L_conn_pi_bar detour in one generator run; then an independent pcb-critic on V19 and on the post / hole decision (artifacts only).
