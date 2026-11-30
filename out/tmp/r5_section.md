# Packing, fifth round (30 Nov 2026): stricter checker, folded hub, arrangement R5_min, then the direction change to outline L1

Status in one line: **the checker work is done and bites; R5_min (174 x 97) was stopped part-way on the coordinator's word and FAILS 8 checks; the L1 outline has an inputs file and a budget, NOT a packed layout and NOT a polygon-aware checker.** Nothing is a placement. Nothing committed. [calc] = script arithmetic.

Files: `scripts/pack_checks5.py` (new checks), `scripts/floorplan_pack.py`, `scripts/floorplan_gen.py`, `state/placement/defs/b03_hub.py` (folded hub; round-4 copy in `out/tmp/b03_hub_R4.py`), `state/placement/layout_R5_min.json`, `out/floorplan_R5_min.svg`, `out/R5_min_check.txt`, `out/R4_min_recheck_round5_checker.txt`, `state/placement/outline_L1.json`, `scripts/outline_budget.py`, `out/outline_L1_budget.txt`. Round-4 module files are kept in `out/tmp/modules_R4/` so R4_min can be re-checked (`PACK_MODS=out/tmp/modules_R4`).

## R5.1 Checker changes (review H4 and the coordinator's two extra items)

| Check | What changed | Limit: old -> new, reason |
|---|---|---|
| flow | Chains are DERIVED from the pad nets (series parts between power nets), connector pin to connector pin, along the drawn corridors. The layout's `chains` list is ignored | 15 mm along Xb -> 15 mm along Xb AND along Yb (same figure, second axis added). Selector link JP1201's bypass position is excluded (listed in the checker) |
| leads | Start points and limits are in the checker. NTC pairs start at the PLUG face (lower edge), not the back of the header. `max_mm` in a layout is ignored and printed as ignored | 40 mm unchanged. One exception, printed as such: J1402 (internal Pi-USB cable) 80 mm. The 80 mm for J432 that R4 wrote into its own layout is gone |
| fields (new) | Every layer change of 1 A or more needs a via field; every ground return must end on a through-hole pin or a ground via field. A field must hold its vias and be clear of pads, part bodies and foreign copper on EVERY layer | 1 A per 0.3 / 0.6 mm via at 1.0 mm pitch: ASSUMPTION (`trace_widths.md` rule; plating figure not on disk). The old "any 1.5 mm2 pad" is gone |
| under bus (new) | No inner / bottom run under a foreign exposed pad or tab (found from the pads: SMD pad of 2 mm2 or more on a U or Q part, so RGE24 and every FET tab are in); no bus of 1 A or more under a FET, a controller or a sensitive analogue pad; no inner-2 copper under the Pi buck | replaces the typed list of five packages |
| quiet lanes (new) | Sense, NTC, reference, bus and USB lanes 2 mm from switch-node pads, not under inductor bodies. Switch nodes are found, not typed | 2 mm = the Kelvin-lane figure of `cluster_check.py` |
| spacing (new) | Corridors of different nets 0.15 mm apart; copper 0.5 mm from screw holes | mega prompt 5.6; 3.2 mm hole ASSUMED |
| shared nets (new) | Every net that joins two or more modules (from the pad nets) needs a corridor, a lane that names it and reaches every module, or a path in the channel routing. I2C, charger control, NTC, sense, reference and USB nets MUST have a lane | |
| channels (new) | All other inter-module nets routed on a 2 mm grid over top / inner 2 / bottom at 0.15 / 0.15 mm (mega prompt 5.6), power strips, lanes, via fields, exposed pads, through-hole pads and holes removed | inside a module's own box 50 % of the gaps count: MY figure |
| metal (new) | PV-voltage pads 3 mm from screw heads and rests; through-hole tails in rail bands; Pi plug room against the Pi post; humidity sensor to the vent (Yb 51.5), to power parts (found) and to buses | 3 mm = round 3's working creepage. Sensor to a bus of 5 A or more: 10 mm, MY figure, new |
| posts (new) | No rest or screw post in or within 0.5 mm of an under-board module BOX | 0.5 mm: MY figure. Old test: part courtyards only, no clearance |
| lid steps (new) | One stepped block per FET pair: FETs wholly under the 2.0 mm step, pad 0.5 to 1.5 mm, nothing over 3.0 mm under the 3.5 mm step, 0.5 mm from pedestals; inductor pedestal must leave a 0.8 to 1.3 mm pad | MY figures for the pad range |
| corridors | A bus may be DOUBLED (two copies on the two outer layers, each sized for its half); ground-field junctions are not current junctions | no width or current figure changed |

Not fixed in the checker: stretch still tests X span only; module-level decoupling lists (M8) and gate lengths / loop areas (M4) untouched; no seeded-fault run was made (the R4_min re-run is the only proof).

**R4_min under the new checker** (`out/R4_min_recheck_round5_checker.txt`): FAIL on 12 checks: returns, flow, leads, fields, under bus, quiet lanes, spacing, shared nets, channels, metal, posts, lid steps. Round 4 reported 2. Samples: flow runs back 58 / 65 mm (PV), 29 / 37, 21 / 69, 67 / 78, 85 / 32 mm (Xb / Yb); J101 48 mm and J432 94 mm from their plugs; `BAT_BANK_P1` under Q301, U301 and 17 LM5123 analogue pads; TS under L101; 29 nets with no lane; 12 nets cannot leave the MCU box; rest R3 2.0 mm inside the MCU box; 15 PV-voltage pads within 3 mm of a screw head.

## R5.2 Folded hub (task E), a module option that passes `cluster_check.py` (24 modules, 571 parts)

36.1 x 37.2 mm (was 62.6 x 21.1). Fuse across the battery header, FET column up to the bank node, bank bar (free lane, top + bottom copy), shunt at the right edge with the INA228 0.3 mm above it, load FETs on the top edge. Bank node 13.6 mm left of the battery pin (was 30). TVS on the bank bar 8 mm from the node (was 20). Weak points: U301 sits beside its FET junction, not under it; load exit points at the boost.

Column sums on 174 x 97 after the change (R5_min, Yb):

| Column (Xb) | Stack | Sum |
|---|---|---|
| 0 to 57 | PV / dock header 25.25, PV block and port 1 to 44.7, charger 49.25 to 96.25, edge 0.75 | 97.0 |
| 57 to 87 | Pi header + regulator to 45.5, gap 3.7, charger 47.0, edge 0.75 | 97.0 |
| 76 to 90 | Pi regulator to 45.5, free 17.5, switch 63.05 to 89.33, free 6.9, edge | 97.0 with 24 mm free |
| 87 to 123 | battery header 25.5, hub 37.2 (to 62.7), gap 4.15, boost 29.4, edge 0.75 | **97.0, 0 spare** |
| 123 to 160 | dock / USB 25.3, port 2 18.4, always-on 16.8, free, boost / shared | 97.0 with about 6 free |

The review was right: the fold fills the hub column to the last 4 mm, and that gap has to carry VLOAD.

## R5.3 R5_min (174 x 97), frozen when the 97 mm outline was dropped: FAIL (corridors, returns, flow, leads, fields, under bus, shared nets, metal)

PASS: modules, depth, inside, overlap, stretch, screws, reach (44.9 mm), rests, pedestal, lid blocks, bosses, access, under, ground, zones, quiet lanes, spacing, channels, posts, lid steps.

| Check | What fails, exactly |
|---|---|
| corridors | lane `P1_SENSE` missing; `P2_SENSE` 102 mm and `L_boost_mcu` 152 mm over the detour limit |
| returns | no return drawn for BATA, BAT_BANK_P1, BAT_BANK_P2 (both copies), VLOAD_SL (lanes were routed first and took the room); bottom fill cut into 4 pieces (805, 299, 60 mm2 islands) |
| flow | Xb / Yb back: PV 32 / 65, dock R 15 / 27, dock L 8 / 24, Starlink 38 / 94, Pi 59 / 42 mm. Yb fails for every chain: all connectors are on one edge |
| leads | J1402 81 mm (limit 80), J432 41 mm (limit 40) |
| fields | four ground fields with no ground copper within 3 mm (their returns were not routed) |
| under bus | `PORT1` under port 1's own divider and NTC pads (no clear 6.25 mm strip in that module) |
| shared nets | I2C to the humidity sensor; three references to port 1; PORT1_ISENSE, PORT1_VSENSE, SL_IMON: no lane |
| metal | 5 PV-voltage pads 0.5 to 2.9 mm from H5 / H3 heads; USB-C shell legs in the left rail band (tail length not on file); Pi plug room overlaps the Pi post by 2.75 mm in depth |

Buses, R5_min against R4_min (1 oz, 20 C, [calc] by the checker):

| Bus | R4_min | R5_min |
|---|---|---|
| BAT_BANK_P1 | bottom, 97.5 mm, 7.7 mohm | bottom only, 6.25 mm, 39.0 mm, 3.07 mohm, 0.44 W at 12 A |
| BAT_BANK_P2 | bottom, 54.2 mm, 4.3 mohm | DOUBLED top + bottom, 3.25 mm each, 21.2 mm, 1.6 mohm the pair |
| PORT1 | bottom, 17.0 mm | same, 1.34 mohm (fails under bus) |
| PORT2 | bottom, 101.2 mm, 8.0 mohm | bottom, 6.2 mm, 0.49 mohm |
| VBAT_SYS | top + bottom, 73 mm | top only, 14.2 mm, 2.0 mohm |
| VLOAD_SL | top 15 mm | top 20.8 mm (goes back right) |
| SL_OUT | inner 2 + top, 124.5 mm | inner 2, 107 mm, 30 mohm |
| VLOAD_PI | inner 2, 107 mm (the wall) | bottom 1.0 mm x 33 mm + inner 2 x 14.5 mm, 19.5 mohm, 0.14 W |

Port loops (forward strips; returns given where drawn): port 2 = 1.6 + 0.49 + return 0.49 = 2.6 mohm plus the undrawn bank return: under 5 mohm, 0.25 W at 7 A, 0.7 W at 12 A (was 21.7 mohm). Port 1 = 3.07 + 1.34 + 0.63 = 5.0 mohm plus the undrawn bank return (was 12.2). Departure from `layer_count.md` that stands: BAT_BANK_P1, PORT1, PORT2 are on the bottom only at 6.25 mm.
Via fields: 32 reserved (0.3 / 0.6 mm vias, 1.0 mm pitch, 1 A each, ASSUMPTION): 12 at each end of each 12 A run, 6 per end of each doubled copy.

Stepped lid blocks (task D; one machined block per pair) and pedestals:

| Pair | 2.0 mm step (pad on the FETs) | 3.5 mm step (pad on the ceramics) |
|---|---|---|
| charger Q101 + Q102 | Xb 17.11..29.87, Yb 68.73..74.84 = 78 mm2, 0.80 mm pad | Xb 10.11..30.11, Yb 64.23..79.09 = 297 mm2, 1.40 mm pad on 2.1 mm parts |
| charger Q103 + Q104 | Xb 47.73..59.19, Yb 68.73..74.84 = 70 mm2, 0.80 mm | Xb 46.23..66.19, Yb 64.23..79.09 = 297 mm2, 1.70 mm on 1.8 mm parts |
| boost Q1203 + Q1204 | Xb 111.13..117.29, Yb 67.30..78.62 = 70 mm2, 0.90 mm | Xb 110.64..125.54, Yb 63.05..82.86 = 295 mm2, 1.40 mm |

Pedestals: underside 7.5 mm above the board (not 9.0), 1.0 mm pad on the 6.5 mm inductors: Xb 30.7..45.7, Yb 65.89..79.69 (L101); Xb 95.14..110.14, Yb 66.52..80.33 (L1201). Blocks stay 0.5 mm from the pedestal rectangles.

Positions that moved against R4_min: rest R3 (98.0, 20.25) -> **(86.0, 20.25)**, beside the battery header, MCU block unchanged at Xb 96.2..132.5, Yb 0.8..26.03 (the rest is no longer behind the plug: it stands 1 mm right of the header); H8 (107.2, 92.7) -> (106.25, 92.75) in a pocket of the boost; H9 (94.75, 40.25) -> (96.25, 40.25); rest R1 to (6.0, 23.75); port 2 from the top edge to Xb 127.2..159.85, Yb 25.3..43.7; AudioMoth 4.3 mm left; hub, boost (now across the top, turned 180), switch (now Xb 75.6..90.1), always-on supply, port references, Pi signal cluster (now Xb 47.4..57.28 beside the Pi header), humidity sensor. Connector spans, H1 to H7, bosses: unchanged. All of this is moot if 174 x 97 is dropped.

## R5.4 Review findings, status

| Finding | Status | Evidence |
|---|---|---|
| H1 lanes, inner-2 wall | PARTLY | 43 of 78 shared nets on a corridor or lane (was 17), channel check passes for the rest; 3 nets + 2 branches still have no lane; the VLOAD_PI wall is gone (14.5 mm on inner 2); Pi signal cluster beside its header |
| H2 depth claim | CURED as a claim (92 withdrawn, exchange 30); column table above |
| H3 heat geometry | CURED as geometry | stepped blocks and 7.5 mm pedestals above; thermal re-run is elsewhere |
| H4 checker honesty | CURED except the seeded-fault run | R5.1; R4_min re-run |
| H5 12 A runs | PARTLY | lengths and loop resistance above; fields reserved; P2 doubled; P1 / PORT1 / PORT2 single layer; PORT1 still under sense parts |
| M1, M2 | CURED | quiet lanes PASS |
| M3 | CURED | no inner-2 copper under the Pi buck |
| M5, M6, M7 | NOT CURED, now checked | metal FAIL list |
| M9 | PARTLY | sensor 26 mm from the vent; passes |
| M10, L1 | CURED | spacing PASS |
| M12 | CURED in the module | TVS 8 mm from the node |
| M4, M8, M11, L2 to L9 | NOT DONE | |

## R5.5 Outline L1 (direction change): what exists and what does not

NOT done: outline as a polygon in the checker and the generator; the second battery-A stage as an instanced module; `layout_L1_min.json`. The checker still assumes a rectangle (W x H) in about 40 places. What follows is a budget from `scripts/outline_budget.py`, not a packing.

(a) Does L pack, at what D [calc, area only]: reduced-scope top boxes 12,703 mm2; second battery header + fuse + input stage + NTC header about 1,184 mm2 (35 parts, 545 mm2 of courtyards at the hub's 57 % fill + 228 mm2 header). At the 77 % box fill R5_min reached: **D about 77 mm with everything on top; about 70 mm if the port references, Pi signal cluster and always-on supply (each 1 A or less) go under the leg with the MCU.** At 80 % fill: 73 and 67 mm. The equal-area D of 70.4 mm is therefore only reachable with the underside of the leg used. Not shown: that the shapes fit (the charger is 74.3 x 47.0; it fits the 77 x 60 leg or needs D of 69.3 mm or more behind a Mini-Fit header on the band).

(b) Plug edge: header courtyard widths PV 14.81, dock R 6.40, dock L 6.40, Pi harness 26.16, battery A 2 x 10.26, Starlink 11.16 = 85.45 mm, plus 1 mm between neighbours.

| Stretch | Headers | Need | Result |
|---|---|---|---|
| band lower edge Xb 0..50 | Pi harness + dock R + PV | 49.37 | fits with 0.63 mm, no room for a screw between |
| leg left edge Yb -60..-22.5 | battery A1 + A2 + dock L + Starlink | 41.08 | SHORT by 3.58 mm |
| leg left edge | battery A1 + A2 + dock L | 28.92 | fits, 8.58 spare |
| band lower edge, PV on the right short end | Pi harness + dock R + Starlink | 45.72 | fits, 4.28 spare; needs the "perhaps 15 mm" short end for PV (14.81) |

So 87.5 mm is NOT enough as two stretches; it closes only with the 15 mm on the band's right end, or with 4 mm more on the leg's left edge (to Yb -18.5), or the Starlink header on the band over the Pi.

(c) Blocks for the leg (proposal, not packed): both battery headers on its left edge with both fuses and input stages and the hub behind them, dock L header and port 2, MCU and the three small blocks under it. Band: PV, dock R, Pi harness headers, PV block, port 1, Pi regulator, charger, boost, switch.

Open inputs flagged: dock R and PV lead arrival (assumed right end of the band); under-band rules assumed unchanged.

---

