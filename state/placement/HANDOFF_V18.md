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
