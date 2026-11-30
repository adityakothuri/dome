# Packing, sixth round (30 Nov 2026): polygon outline in the checker, seeded-fault run. NO U1 layout yet

Status in one line: **steps 1 (checker side only) and 2 are done; the generator still routes on a rectangle; the second battery stage is not a module; nothing is packed on U1, so there is no D per variant, no fill, bus or position table.** Nothing committed.

| Step asked | Done | Evidence / what is missing |
|---|---|---|
| 1. Outline as a polygon from a file | checker: YES. generator: NO | `scripts/outline.py`; `floorplan_pack.py` and `pack_checks5.py` take every edge test from it. `floorplan_gen.py` (raster, router, furniture, bosses, rests) is unchanged and still assumes Xb 0..174, Yb 0..H |
| 1. Proof on a rectangle | YES | R5_min checked (a) with no outline file, (b) with `state/placement/outline_R97.json`: same PASS / FAIL on all 28 checks as `out/R5_min_check.txt`, same findings; only the wording of the stretch line differs. Outputs: `out/R5_min_check_round6.txt`, `out/R5_min_check_outline_file.txt` |
| 1. Probe on U1 | small | two three-module probes on `outline_U1.json`: a PV header on the right short end (turned 90), a port in the right leg and the MCU under the left leg are accepted; a header past the 18 mm stretch, a box across the leg's inner corner and a box half off the leg are each failed (inside, stretch). Not saved as a layout |
| 2. Seeded-fault run | YES | `scripts/pack_seed_faults.py`, `out/seeded_faults_R5_min.txt`: 30 faults over all 28 checks, 30 caught |
| 3. Second battery-A stage as a module | NO | `state/calcs/two_pack_a.md` section 6 read (refs + 20, J321, F321, J102; about 11 parts by the charger's TS pin). Needs the hub split into "input stage" and "bar + shunt + load" modules and provisional refs in `modlib.py` / `cluster_check.py` |
| 4. Three packed U1 variants | NO | depends on 1 (generator) and 3. The round-5 area and edge budget below is still the only U1 figure |
| 5. One-leg variants, open review items | NO | |

## R6.1 What changed in the checker

| Check | Change | Limit: old -> new, reason |
|---|---|---|
| inside, screws, rests, lid blocks, access, corridors, fields, ground fill, reach, channels | "inside the board" and "distance to the outline" come from the outline's rectangles (band + legs); grids start at the outline's bounding box (legs reach Yb -60) | none |
| stretch | Rewritten. An edge connector's mating face must lie on a plug-capable edge stretch of the outline file, on ANY edge (lower edge, either short end), with its whole span along that edge inside the stretch. Round 5 tested the X span only and only the lower edge | new with an outline file: the stretch must have the plug room `connectors.md` section 13 asks (Mini-Fit 23.4, Micro-Fit 20.35, 14-circuit Micro-Fit 26.75 mm). Not applied to layouts without an outline file (their stretches carry no room figure) |
| screws | With an outline file that fixes no screws, the pattern is the board side's proposal: positions are not matched, keep-outs and reach still are | none |
| under | An under-board box wholly inside an `under_zones` rectangle of the outline file (the legs) takes that zone's height; elsewhere the old rules | U1 legs: 10.0 mm = 11 less 1 mm, MY margin |
| depth | With no `D_max` in the outline file the depth is reported, not judged | none |
| leads | NTC pairs start at the plug face on whichever edge the connector stands | none |
| shared nets | A module counts as reached only if a lane of the net ENDS in it (or on a junction at the edge of an under-board box). Before, a lane passing within 1 mm of the box counted | tightened; found by the seeded run (the deleted I2C lane to the hub was not noticed). R5_min result unchanged |
| all | zones no longer crashes on a layout without switch-node parts | |

## R6.2 Seeded faults (R5_min, 174 x 97)

Caught, one or two per check: mirrored module; part off the board; overlap; header in a no-plug stretch; header set back from the edge; screw on parts; ninth post removed; rest off the board; rest in the MCU box; tall capacitor under a pedestal; lid block missing; stepped block too short; bosses too close; sensor away from the edge; MCU box over the flat step; star ground missing; bus missing; return missing; hot blocks too close; power loop up the board; lead too long; via field missing; bus under FETs; lane under an exposed pad; NTC lane under an inductor; lanes 0.05 mm apart; I2C lane missing; channels walled off; rest beside a PV joint; depth over the limit. One real defect of the checker came out of it (shared nets, above) and is fixed.

## R6.3 Outline U1 as the enclosure answered it (`state/placement/outline_U1.json`)

Band 174 x D, legs Xb -16..27 and 147..190, Yb -60..0; shell stand-in D = 70. Plug edges: lower edge Xb 27..98.5 (71.5), right short end Yb 0..18, left short end Yb 0..20, 26.2 mm to the side wall on both ends (Mini-Fit needs 23.4: fits by 2.8 mm). Under-band rules, Starlink exit and Pi post confirmed unchanged. Nine screws offered, bosses at Xb 47 and 127, soldered dock leads accepted. The optional trade (stretch 76.5 mm with a 38 mm right leg) is recorded, not evaluated.

Header budget on the answered stretches (footprint courtyards, 1 mm between; from `out/outline_U1_budget.txt`, unchanged): lower stretch with Pi + 2 battery + Starlink + 1 dock 68.24 of 71.5 mm (3.26 spare; 8.26 with the 76.5 mm trade); PV 14.81 of 18 on the right end; one dock 6.40 of 20 on the left end. Area estimate of D (not a packing): 73.7 everything on top, 67.1 with three small blocks under a leg, at the 77 % box fill R5_min reached.

---

