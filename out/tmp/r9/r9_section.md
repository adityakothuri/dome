# Packing, ninth round (30 Nov 2026): underside used (U2b), dock R beside the right leg. PLACEMENT PASSES at D = 76; NO layout passes the full checks

Status in one line: **with four low-current blocks under the band the placement checks pass at band depth D = 76 mm (75 fails by 0.9 mm); all on top the same arrangement needs D = 92. With buses drawn, D = 76 and the fallback D = 81 both FAIL 6 of 29 checks (corridors, returns, flow, fields, shared nets, channels). 70 is not reached. One arrangement per case, hand-made, NOT an optimum. Nothing placed in KiCad. Nothing committed.** [calc] = script arithmetic.

| Variant | D on placement | D with full checks | Checks failing (full run) | What binds |
|---|---|---|---|---|
| (a) U2_top, all on top | 92 (91 fails: always-on block 0.7 mm over the top edge) | not drawn | - | the always-on supply has no home below the top of the bank bar (3 mm from the charger, 25 mm from the humidity sensor); the MCU needs 25.2 mm above the second stage (D 82 for it alone) |
| (b) U2b, two-sided | **76** (75 fails: port 1 0.9 mm over the charger) | none passes | at 76: corridors, returns, flow, fields, shared nets, channels | two stacks, both about 74.5: headers 25.25 + strip 4.15 + stage 25.52 + 0.3 + bank bar 18.63 + edge 0.75 = 74.6; and Pi regulator + PV block + PV_POS crossing + dock pads + port 1 upright + charger 47 + edge = 76.0 |
| (b) fallback, D + 5 | 81 | none passes | at 81: the same 6 | the 5 mm buy the load bus its strip over the bank bar; lanes and returns still fail |

Files: `scripts/floorplan_gen_u2b.py` (arrangements and buses), `scripts/floorplan_bottom.py` (bottom view), `scripts/pack_seed_faults_u2.py`; `state/placement/layout_U2b.json` (D 76, buses), `layout_U2b_fallback.json` (D 81, buses), `layout_U2_top.json` (D 92, placement only); `out/U2b_D76_check.txt`, `out/U2b_fallback_D81_check.txt`, `out/U2_top_D92_placement_check.txt`; `out/floorplan_U2b.svg`, `floorplan_U2b_fallback.svg`, `floorplan_U2_top.svg` (top views) and the same names with `_bottom.svg`; `out/U2b_D76_positions.txt`, `out/U2b_fallback_D81_positions.txt`, `out/U2_top_D92_positions.txt`; `out/seeded_faults_U2b_fallback.txt`. `state/placement/outline_U2.json` carries CAD_SYNC exchange 40.

## R9.1 The arrangement (both variants)

| Where | What stands there |
|---|---|
| right leg, top | PV header on the overhang; Pi regulator at the foot; Pi signal cluster beside it; PV block above the regulator; soldered dock R pads above the PV block; port 1 UPRIGHT from Yb -4.5 up to Yb 28.15 in the band's right end |
| band, top | charger top right; two stages over the battery headers; bank bar ABOVE the stages, shunt 4 mm from the charger output lane; pack NTC headers between the Starlink and battery headers; coin clip + 20 mm slide path at the lower edge left of the battery headers; port 2 lower left; Starlink switch above it; AudioMoth across the left region; button, humidity sensor at the left end; service USB-C at the top edge |
| left leg, top | dock L header on the overhang; boost upright |
| under the band (U2b only) | MCU, always-on supply, port references, comparator strip: table R9.3 |

Why this and not round 8's: the dock R lead must start beside the right leg (exchange 40). The Pi regulator (27.1 mm) and port 1 do not fit side by side on that leg (26.7 mm between the PV header and the leg's inner margin: 0.45 mm short), so port 1 stands upright in the neck. With the bank bar beside the stages (round 8) the coin clip's 37.5 x 23.4 mm had no place below Yb 78.6; with the bar above the stages the lower left is free for it.

## R9.2 Fill (module boxes and reserved rectangles on top / region area) [calc]

| Layout | Band | Right leg | Left leg | Whole top side | Underside boxes |
|---|---|---|---|---|---|
| U2b, D 76 | 9 431 of 13 224 = 71.3 % | 68.9 % | 70.1 % | 70.8 % (75.3 % with top buses) | 1 683 mm2 |
| U2b fallback, D 81 | 66.9 % | 68.9 % | 70.1 % | 67.6 % (73.5 %) | 1 683 mm2 |
| U2_top, D 92 | 68.7 % | 68.9 % | 70.1 % | 68.9 % | none |

## R9.3 Under the board (U2b, both depths)

| Block | Box (Xb, Yb) | Tallest part | Sits under (top side) | Over a rail band | Under the tunnel roof |
|---|---|---|---|---|---|
| MCU `b08_mcu` | 138.00..163.23, 0.80..37.10 | 2.2 mm (U802) | port 2, switch, AudioMoth port: no through-hole joint, no switch node | YES (left band) | no |
| always-on supply `b07_aon` | 99.20..124.50, 0.90..17.70 | 4.5 mm (L701) | coin cell slide path and clip | no | partly (Xb under 116.6 above Yb 11.9) |
| port references `b04_shared` | 99.20..125.60, 20.00..28.60 | 1.4 mm (U463) | slide path, clip, lower edge of stage 2 | no | yes |
| comparator strip `b01_ts2` (PROVISIONAL) | 127.50..133.96, 0.90..18.76 | 1.1 mm (U102) | coin clip | no | no |

- Their test pads are relayed to three top-side strips (reserved rectangles `tp_mcu`, `tp_shared`, `tp_aon`, sized from the pad courtyards).
- Nothing is under a leg: the right leg's underside is under the PV header's joints, the Pi regulator (inductor, switch node, hot loop, test loop) and the dock pads; the left leg's is under the boost.
- Ground next to the MCU's decoupling: inner 2 is kept free of runs over every under-board box (old test in `under`); no power via field in a box (`fields`); no bottom bus through a box (`corridors`). All three pass.
- Rail bands (exchange 40 allows 5 mm parts over them). **What it gains: the MCU's place.** With the bands closed (`under  FAIL  mcu is under a rail band`, checked against a copy of the outline without the allowance) the MCU has no under-band place in this arrangement; the other three blocks are not affected.
- Not moved under the board (would need the modules split, not done): Pi signal cluster without its jumper (about 200 mm2), the passives of the AudioMoth and port blocks.

## R9.4 Buses [calc by the checker: 1 oz outer, 0.0152 mm inner, 20 C]

| Bus | D 76 | D 81 | A | Note |
|---|---|---|---|---|
| PV_CONN_P | NOT drawn | NOT drawn | 7.3 | see R9.6 finding 1 |
| PV_NEG | top 3.25 x 3.5 mm, 0.53 mohm | same | 7.3 | |
| PV_POS | top 3.25 x 65.5 mm, 9.9 mohm, 0.53 W | 70.5 mm, 10.7 mohm, 0.57 W | 7.3 | across the leg above the PV block, up the right edge beside port 1 |
| BATA / BATA2 | top 3.0 x 7.0 / 18.2 mm, 1.15 / 2.99 mohm | same | 7.0 | |
| BANK_A1 / BANK_A2 | top 3.0 x 9.5 / 30.0 mm, 1.56 / 4.91 mohm | same | 7.0 | separate copper (no shared strip) |
| VBAT_SYS | top 3.5 x 30.8 mm, 4.3 mohm, 0.28 W | 25.8 mm, 3.6 mohm | 8.0 | was about 95 mm by distance in round 8 |
| BAT_BANK_P1 | bottom 6.25 x 114 mm, 8.96 mohm, 1.29 W, 108 mV | same | 12.0 | the price of port 1 beside the right leg; at 76 its via field at port 1 has no place |
| BAT_BANK_P2 | NOT drawn | NOT drawn | 12.0 | coin clip stands 0.3 mm from port 2's feed end; the column above it carries the load bus |
| PORT1 | top 6.25 x 10.2 mm, 0.81 mohm | same | 12.0 | onto the soldered + pad |
| PORT2 | bottom 6.25 x 41.8 mm, 3.28 mohm, 0.47 W | same | 12.0 | round the corner of the left leg under the boost's input capacitor; no 6.25 mm top strip there |
| VLOAD_SL | NOT drawn (1.4 mm between the bar's load exit and the top edge) | top 3.25 x 96 mm, 14.5 mohm, 0.82 W | 7.5 | long: bar at the right of the hub, switch at the left end |
| SL_VIN | top 3.25 x 27.8 mm, 4.2 mohm | same | 7.5 | |
| SL_OUT | inner 2, 4.0 mm (length in the check file) | inner 2, 4.0 x 263 mm, 74.5 mohm, 0.36 W | 2.2 | far too long: it walks round the under-board boxes |
| 5V_PI | top 2.0 x 74.5 mm, 18.3 mohm, 91.5 mV, 0.46 W | same | 5.0 | round 7 had 46 mm; the neck is now shared with port 1 |
| VLOAD_PI | NOT drawn | NOT drawn | 2.7 | inner 2 taken by the lanes drawn before it; no 1.0 mm bottom strip |

## R9.5 Exact failing lists (full run; complete text in the check files)

| Check | D 76 | D 81 |
|---|---|---|
| corridors | buses missing: PV_CONN_P, BAT_BANK_P2, VLOAD_PI, VLOAD_SL; lanes missing: AON_PV, AON_BAT, 3V3_AON, 5V_AM, TS, P1_SENSE, P2_SENSE and one more | buses missing: PV_CONN_P, BAT_BANK_P2, VLOAD_PI; the same lanes |
| returns | no return for 5V_PI, BATA2, BANK_A1, SL_VIN, PORT2; GND_BATA 24 mm for 7 mm of bus; bottom fill cut in 2 (10 141 and 4 917 mm2) by BAT_BANK_P1 | no return for 5V_PI, BANK_A1, VLOAD_SL, SL_VIN, BAT_BANK_P1, PORT2; GND_BATA2 36 mm for 18 mm |
| flow | every chain runs back (PV 34 / 85 mm, dock L 1 / 39, Starlink 137 / 154, Pi 75 / 121, Xb / Yb); A2 chains cannot be derived (old weak point) | same; Starlink 137 / 164, Pi 125 / 131 |
| fields | three ground fields with no ground copper near; BAT_BANK_P1 has no 12-via field at port 1 | four ground fields with no ground copper near |
| shared nets | I2C_A does not reach the bar, the sensor, the port references; CHG_REGN, CHG_TS2_IN and 15 sense / reference / NTC lines have no lane | I2C_A does not reach the sensor, the port references; CHG_REGN and the same 15 |
| channels | PS_SUP_RST_N (port 2) and +3V3_AON (always-on block) cannot leave | same |

PASS in both: modules, depth, inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads, under bus, quiet lanes, spacing, metal, posts, under parts, lid steps.

## R9.6 Findings

1. **PV header on the overhang: circuit 3 cannot be fed at full width.** Its pin stands in the outer column. Between the pin row and the board peg there are 3.35 mm of copper room; behind it circuit 6, beside it circuit 2 and 1.76 mm to the edge. A 3.25 mm strip leaves only toward the inner side, where PV_NEG leaves too, and the gap between the header and the PV block is 0.94 mm. Needs one of: PV+ and PV- on other circuits, the unused pins tied to their neighbours, or a necked strip at the pin (the checker has no neck rule).
2. **The under-board cluster cuts inner 2.** Inner 2 must stay solid over every under-board box, so lanes reach those blocks only at the box edges. 15 sense / reference lines and the three always-on lanes found no way. SL_OUT walks 263 mm. The lane generator knows edge junctions for the MCU only: part of this is the tool, not the board.
3. **Port 1 beside the right leg costs 114 mm of 12 A copper** (9 mohm, 1.3 W) and takes the neck: 5V_PI grows to 74.5 mm (91.5 mV).
4. **The left leg's corner is closed on top.** The boost's box ends 3.2 mm below the band; where the leg overhangs, 2.7 mm are left. PORT2 goes round it on the bottom.
5. **Bank bar above the stages**: its load exit is on its top edge. At D 76 there are 1.4 mm above it. D 78 would give the strip.
6. **Starlink plug room and the Pi post** (not tested by the checker, found by reading): the header stands at Xb 54.16..65.32, in front of the post (Xb 54..71, top at Yb -19). `connectors.md` asks 20.35 mm in front of the face: 0.85 mm more than there is. The stretch leaves no other place (Pi header must end at Xb 54).
7. The service USB-C does not fit the strip of the left leg beside the boost (11.8 mm strip, 11.8 mm box, part bodies then 0.97 mm from the edge).

## R9.7 Dock R (item 3)

| Option | Lead, straight line | Board copper for 12 A | Packed? | Verdict |
|---|---|---|---|---|
| soldered beside the right leg, port 1 in the neck (this round) | 39 mm in both shell variants (+ pad at Xb 13.1, Yb -6.9; carrier at the wall Xb -25.6) | feed 114 mm, 9.0 mohm, 1.29 W | yes | passes the 40 mm rule; the lead crosses the PV header body (10 mm tall, 15.5 allowed) |
| soldered at the band's lower edge by the hub (round 8, Xb about 100) | 126 to 137 mm, over the Pi | feed about 35 mm | no (round 8 only) | fails the 40 mm rule |
| header on the lower stretch (Xb 66..73, where the NTC headers now stand) | about 95 mm from the right wall, over the Pi | feed about 60 mm | no | fails the 40 mm rule; 10.7 mm of spare stretch, so it fits only if the NTC headers move |

- **The result depends on where the lead arrives.** With the carrier on the right wall, a short lead means port 1 on the right, and the bank copper crosses the board instead. A 16 AWG lead is the better conductor: 13.2 mohm per metre [calc: 1.72e-8 ohm m over 1.29 mm diameter, the diameter is the wire-table value, ASSUMPTION], so a 130 mm lead pair is 3.4 mohm, 0.49 W at 12 A, against 9.0 mohm in the board.
- Shell variant with the docks 29 mm lower (carrier Yb -51.5..-13.5): the same pad is 39 mm away. No change on the board side. The left dock header is 14 / 19 mm from its carrier.
- Depth: port 1 in the neck is one of the two stacks that set 76. With dock R by the hub the neck would be free; that case was not packed this round.

## R9.8 Micro-Fit tail (item 4)

**3.18 mm below the seating plane, +/-0.25** (Molex SD-43045-001 rev H1 sheet 1, side view; `refs/datasheets/molex_sd-43045_microfit_ra_header.pdf`, read as an image this round; now in `connectors.md`, Micro-Fit table). Past a 1.6 mm board: 1.83 mm at most. Under the 6.5 mm rule by 4.7 mm. The Pi harness header over the right rail band now passes (5.17 mm left). Still not on file: jumper header, USB-C shell legs, test loops, fuse holder.

## R9.9 Plug edges (same at 76, 81 and 92)

| Edge | Stretch | Used | Spare |
|---|---|---|---|
| band lower edge, Xb 27..98.5 | 71.5 | Pi 27.00..53.16, Starlink 54.16..65.32, battery A1 76.90..87.16, battery A2 88.16..98.42 | 10.66 in all, 11.58 of it in the gap Xb 65.32..76.90 (NTC headers and a post stand behind it) |
| right leg top edge, Xb -16..0 | 16.0 | PV -15.25..-0.44 | 0.31 |
| left leg top edge, Xb 174..190 | 16.0 | dock L 182.85..189.25 | 8.85 |

## R9.10 Checker and outline changes. No limit loosened without a stated source

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| `under`, rail bands | an under-board block over a rail band is judged by the outline file's `under_rail_h_max` | old: any block over a band FAILS. New on U2 only: allowed up to 5.0 mm. Reason: CAD_SYNC exchange 40, answer 2 (rails trimmed to 7 mm). Other outlines unchanged |
| `outline_U2.json` under_zones | height under the legs | 10.0 -> 5.0 mm (tighter). Reason: exchange 40 answer 1 and the task ("keep parts to 5 mm") |
| `metal`, tails | Micro-Fit tail entered | old: not on file = FAIL. New: 3.43 mm (R9.8). Side effect: U1_min_i now fails 5 checks, not 6 |
| `under parts` (new check) | under-board box against the other side: soldered lead pads (0.5 mm), switch-node pads, inductor bodies, hot loops of the module files (1.0 mm in plan) | new. 1.0 mm is MY figure |
| `leads` | dock lead length: straight line from the carrier (outline `dock_carriers`) to the header face or the + pad, the longer of the two shell variants | new: 40 mm (exchange 40: "about 40 mm or less"). Carrier taken at the wall, Xb -25.6 / 199.6: ASSUMPTION |
| generator | bus strips are kept free while the screws are chosen; lanes are drawn before the two long inner-2 runs | none |

Tunnel roof (Xb 57.4..116.6 from Yb 11.9, 12.7 mm clear): the checker has no test for it; exchange 29 accepted a block there. Two blocks use it (R9.3). If it is NOT allowed, the always-on supply and the port references need another place and D = 76 does not stand.

## R9.11 Seeded faults (`out/seeded_faults_U2b_fallback.txt`, on the D 81 layout)

42 of 42 caught, 1 skipped (the two always-on lanes it needs are not drawn). 16 of them are new: block under the Pi inductor, under the Pi buck's switch pin, under the charger's hot loop, under the dock pads, under the Pi header's joints, over the flat step, height limit lowered in a copy of the outline, a 7.5 A block under the board, a connector under the board, relay strip deleted, inner-2 run over a block, power via field in a block, screw in a block, dock pad moved to Xb 100, test loop over a rail band, PV header past the overhang. No seeded fault for: depth, zones, flow, spacing, shared nets, channels.

## R9.12 Positions for the enclosure, U2b at D = 76 (working numbers of a layout that FAILS the bus checks; full list `out/U2b_D76_positions.txt`; D 81: `out/U2b_fallback_D81_positions.txt`)

| Item | Position (Xb, Yb in mm) |
|---|---|
| Band depth | D = 76 (fallback 81) |
| Connector spans | table R9.9. Footprints reach: Pi to Yb 18.17, Starlink 20.67, Mini-Fit on the band 25.25; PV and dock L reach Yb -25.25 down the legs |
| Screws at or near the offered places | H1 (-8.0, -56.5), moved 4.5; H4 (186.5, -56.5); H7 (15.5, 72.5), moved 12; H8 (78.0, 72.5), moved 9; H9 (170.5, 72.5) |
| Offered screws with no place | (23.5, -56.5), (150.5, -56.5), (3.5, 22), (170.5, 22) |
| Posts added for the 45 mm reach | P1 (129.5, 30.0), P2 (47.0, 22.0), P3 (-12.5, -29.0), P4 (178.0, -3.5), P5 (73.5, 3.5), P6 (30.0, 22.0), P7 (128.5, 61.0), P8 (166.5, -46.0). Reach 42.3 mm at D 81 |
| Rests | R1 (88.16, 26.75) behind battery A2. Every other header has a screw or post within 12 mm |
| Pedestals, 7.5 mm | L101: Xb 30.70..45.70, Yb 44.89..58.69. L1201: Xb 147.53..161.33, Yb -22.74..-7.74 |
| Stepped block, charger Q101 + Q102 | 2.0 mm: Xb 17.11..29.87, Yb 47.74..53.84 (0.80 pad). 3.5 mm: Xb 10.11..30.11, Yb 43.24..58.09 (1.40) |
| Stepped block, charger Q103 + Q104 | 2.0 mm: Xb 47.73..59.19, Yb 47.74..53.84 (0.80). 3.5 mm: Xb 46.23..66.19, Yb 43.24..58.09 (1.70) |
| Stepped block, boost Q1203 + Q1204 | 2.0 mm: Xb 148.30..159.62, Yb -29.89..-23.73 (0.90). 3.5 mm: Xb 147.56..167.37, Yb -38.14..-23.24 (1.40) |
| Lid bosses | Xb 22.75..31.75 and 122.75..131.75 (100 mm apart; the enclosure's pair is 42.5 and 122.5) |
| Tall parts | fuses F301 (88.8, 33.0), F321 (111.8, 33.0) 15.0 mm; charger polymers 12.0 at Yb 34.5 along its lower edge and Xb 5.3 along its right end; boost polymers 12.0 at (154.1, -45.7), (154.1, -54.7); Mini-Fit 10.0; Micro-Fit 8.8; jumpers 8.6 at (-13.5, -38.3) and (106.7, 71.8); USB-C 6.8 at (156.5, 69.8); GH headers count 12.3 |
| Lead headers | J402 (20.7, -1.0), J101 (71.1, 10.3), J102 (71.1, 17.2), J432 (165.7, 16.0), J1401 (167.9, 45.0), J1402 (152.3, 45.0), J1701 (167.3, 59.6) |
| Soldered-lead pads | dock R: + (13.10, -6.90), - (8.10, -6.90); hole 1.7, pad 3.2, pitch 5.0 (MY figures) |
| Under-board boxes | table R9.3; nothing over 4.5 mm |
| Top-side relay strips | tp_mcu Xb 114.5..129.7, Yb 64.75..70.75; tp_shared 130.5..133.9, 71.25..75.25; tp_aon 130.5..133.9, 66.75..70.75 |
| Coin cell | clip Xb 118.72..136.22, Yb 0.75..24.15; slide path Xb 98.72..118.72 (cell leaves toward the Pi side) |
| Star ground | (79.85, 17.57), at the battery A1 minus pin |

## R9.13 Assumptions

- Carrier position at the side wall (Xb -25.6 / 199.6); lead length as a straight line.
- Tunnel roof zone usable for parts up to 5 mm (R9.10).
- 3 mm between the PV block's box and the dock pads' rectangle is built into the arrangement; the checker does not test PV pads against soldered lead pads.
- Soldered pad figures, via current 1 A per via, 3.2 mm screw hole, creepage 3 mm: as round 7.
- Lead arrival points of the AudioMoth and button leads are the old envelope's.

## R9.14 Done and not done

Done: items 1 (four blocks under, new tests with seeded faults), 2 (1 mm search on placement for both variants; buses and full check at 76 and 81), 4, 5; item 3 by one packed case and arithmetic.

Not done: no layout passes the full checks; PV_CONN_P, BAT_BANK_P2, VLOAD_PI not drawn; most lanes to the under-board blocks; U2_top has no buses; dock R by the hub and as a header were not packed on this arrangement; no search over arrangements (D is not a minimum for either variant); module splits to put more under the board; no critic pass. At the start of the session `out/tmp/r8/layout_U2_min.json` was regenerated by round 8's own script (same content expected).

## Next

1. PV header circuits (finding 1): decide with the netlist owner; then PV_CONN_P draws.
2. Teach the lane generator edge junctions for every under-board block, and leave 2 mm inner-2 alleys between them; re-run 76 and 81.
3. Move the coin clip 6.5 mm off port 2's feed end or turn port 2: BAT_BANK_P2.
4. Ask the enclosure: tunnel roof zone for 5 mm parts (yes / no); Starlink plug room against the Pi post (0.85 mm).
5. Pack the dock-R-by-the-hub case on this arrangement to price the 40 mm rule in depth.

---

