# Packing, seventh round (30 Nov 2026): generator on the polygon, hub split for two packs, three U1 layouts. ALL THREE FAIL

Status in one line: **steps 1 and 2 are done. Step 3 gives three U1 layouts at band depth D = 93 mm; each passes 22 of 28 checks and FAILS 6 (corridors, returns, flow, fields, shared nets, metal). The arrangements are hand-made, one attempt each, NOT an optimum. U1 at D = 93 is no shallower than the 174 x 97 rectangle in practice. Step 4 is not done.** Nothing is placed in KiCad. Nothing committed. [calc] = script arithmetic.

| Step asked | Done | Evidence |
|---|---|---|
| 1. Generator on the outline file | YES | `scripts/floorplan_gen.py`: raster, router, rests, bosses, lid steps take the outline of `scripts/outline.py`. R5_min regenerated on `outline_R97.json`: layout identical to `layout_R5_min.json` apart from the `outline_file` key; check output identical to `out/R5_min_check_outline_file.txt` (`out/R5_min_check_round7_generator.txt`, no diff) |
| 2. Hub split, second stage, comparator | YES | `defs/b03_hub.py` -> `b03_in` (used twice), `b03_bar`, `b03_ntc` (used twice); `defs/b01_charger.py` -> `b01_ts2`; `conn_battery` used twice. `cluster_check.py` PASS, 27 modules, 45 provisional references printed (`out/cluster_check_round7.txt`) |
| 3. Three U1 variants, smallest D | PARTLY | D = 93 each; 92 fails overlap / inside in all three. Full checks: `out/U1_min_{i,ii,iii}_check.txt`. Drawings: `out/floorplan_U1_min_{i,ii,iii}.svg`. Positions: `out/U1_min_{i,ii,iii}_positions.txt` |
| 3. 38 mm right leg trade | by geometry only | no gain, see R7.6 |
| 3. Seeded faults on the best U layout | YES | `scripts/pack_seed_faults_u1.py`, `out/seeded_faults_U1_min_i.txt`: 29 of 29 caught, 11 of them polygon faults |
| 4. One-leg variants; M4, M8, M11, L2 to L9 | NO | |

## R7.1 What was built

| Item | What | Size mm |
|---|---|---|
| `b03_in` | input stage, one per pack: fuse across the header, two FETs upright to the stage's bank node, LM74502, bypass, enable loop. Instance 2 = references + 20, nets BATA2_ / HUB2_ (PROVISIONAL) | 22.7 x 25.5 |
| `b03_bar` | bank bar lane, shunt upright at its end with the INA228 beside it, TVS, load disconnect | 31.0 x 18.6 |
| `b03_ntc` | pack NTC header alone (inside the stage it stood 43 mm from the plug; the rule is 40). Instance 2 = J102 (PROVISIONAL) | 7.0 x 6.6 |
| `b01_ts2` | PROVISIONAL: TLV7022 U102, C139, R141 to R145, lead protection R146 to R149, D141, D142 (the last six are MY placeholder references: the calc gives none) | 17.9 x 6.5 |
| `conn_battery` | second instance J321 (PROVISIONAL) | 10.3 x 22.2 |

- Provisional parts copy the footprint of an existing part (`modlib.PROVISIONAL`, each with its row of `two_pack_a.md` section 6). U102 pin numbers are from `tlv7022.md` section 2 (p.4); which input takes the signal is copied from U403 and is NOT solved.
- The first stage keeps today's intent net names. The calc's rename to BATA1_ / HUB1_ is not applied (intent files untouched).
- The round-5 one-piece hub is kept: `out/tmp/r7/b03_hub_R5.py`, module files of round 6 in `out/tmp/r7/modules_R6`. R5_min is re-checked with `PACK_MODS=out/tmp/r7/modules_R6` (same result as before). `state/placement/modules/b03_hub.json` was MOVED to `out/tmp/r7/b03_hub_module_R5.json`.

## R7.2 Checker and generator changes. No limit was loosened

| Where | Change | Limit: old -> new, reason |
|---|---|---|
| metal, rail bands | A through-hole joint over an under-zone of the outline file (a leg, Yb < 0) is not tested against the rail bands | old: every joint with Yb <= 46.5, the band's slope extended below Yb 0. New: Yb 0 to 46.5 only. Reason: `outline_U1.json` says the bands run under the band and the legs are free underneath. No figure changed |
| leads | J102 added: 40 mm from the J321 plug face. With no dock header in the layout the NTC pair is measured to the layout's soldered lead pads | same 40 mm. Old: "plug not placed" = FAIL |
| flow | five chains added for pack A2 (J321), tested when J321 is placed | stricter |
| corridors | bus BATA2 (2.9 mm, 7 A) required when J321 is placed | stricter |
| `Placed` | provisional instances: reference map and net map from the module file | none |
| `cluster_check.py` | a reference in no intent file FAILS unless its module flags it provisional; provisional ones are counted and listed on every run | stricter for anything unflagged |
| generator | outline polygon (edge mask), node grid on the outline's bounding box, rests for headers on short ends, bosses on the band's top wall, `LANE_CAND` (run time only) | none |

Weak point found, NOT fixed: the flow check cannot derive the five A2 chains ("no series path"). It reports them as failures.

## R7.3 Result per variant (D = 93, outline area 21 342 mm2)

| | i: pluggable docks, all on top | ii: soldered dock leads | iii: i + MCU under the left leg |
|---|---|---|---|
| Smallest D that packs (placement checks) | 93 | 93 | 93 |
| What stops 92 | switch 0.70 mm over the top edge | charger over the Pi signal cluster by 0.7 mm; switch | switch |
| PASS / FAIL | 22 / 6 | 22 / 6 | 22 / 6 |
| Required buses not drawn | BAT_BANK_P2 (top copy), VLOAD_SL | PV_CONN_P, PV_POS, BAT_BANK_P1, BAT_BANK_P2 (top copy), PORT1, PORT2, VLOAD_SL | BAT_BANK_P2 (top copy), VLOAD_SL |
| Lanes not drawn | 18 + 5V_AM | 13 + USB, AON_BAT, 3V3_AON, 5V_AM | 21 + 5V_AM |
| Returns not drawn | 5 | 7 | 2 |
| Fill, band / right leg / left leg | 73.1 / 65.1 / 46.8 % | 69.1 / 66.1 / 60.7 % | 69.2 / 65.1 / 39.5 % (+ 916 mm2 under) |
| Fill, whole board | 68.9 % | 67.8 % | 65.1 % |

PASS in all three: modules, depth (reported), inside, overlap, stretch, screws, reach, rests, pedestal, lid blocks, bosses, access, under, ground, zones, leads, under bus, quiet lanes, spacing, channels, posts, lid steps.

FAIL in all three:

| Check | What fails (variant i; exact lists in the check files) |
|---|---|
| corridors | BAT_BANK_P2 top copy and VLOAD_SL missing; lanes 5V_AM, TS, P1_SENSE, P2_SENSE missing; PV_CONN_P 39 mm for 19 mm; BANK_A1 carries both stages over 3.0 mm of copper (14 A needs 7.5 mm) |
| returns | no return for BATA, BATA2, BAT_BANK_P1, PORT2, 5V_PI |
| flow | every chain runs back: PV 39 / 78 mm, dock R 34 / 37, dock L 4 / 37, Pi 86 / 92 (Xb / Yb). Starlink chain not joined. A2 chains cannot be derived |
| fields | five ground fields with no ground copper near; VLOAD_PI has no via field at Q602 |
| shared nets | 22 nets without a lane (I2C to the sensor and references, charger control, port sense, references, CHG_TS) |
| metal | four Pi-header pins stand in the right rail band; Micro-Fit tail length is not on file |

Best variant: **i** (fewest buses missing). iii is i with the MCU under the left leg; it adds nothing in depth.

## R7.4 Why U1 does not get shallow. Findings for the enclosure side

1. **The leg corners are closed by the short-end headers.** The PV header (Xb 3..25.25) stands across the 27 mm where the right leg meets the band. What is left is 2.0 mm of board between the header and the leg's inner corner. A 3.25 mm PV bus does not pass. So the PV protection block cannot stand on the right leg. Only +5V_PI (2.0 mm), lanes and inner-layer copper reach that leg.
2. **The PV block therefore stands in the band between the PV header and the charger.** That column is header 17.3 + block 15.3 + charger 47 = 82 mm. This alone puts D over 80.
3. **A dock header at the right end of the lower stretch walls the right leg off.** Nothing passes in front of a header. The Pi header is there instead; its pins are then in the right rail band (metal FAIL). 7 mm further left its plug room hits the Pi post instead. One of the two fails until the Micro-Fit tail length is on file.
4. **The dock L header on the left short end does the same to the left leg** unless it stands at the top of its 20 mm stretch (Yb 13.6..20). Then 13 mm stay open.
5. **Two stages are 46 mm wide, the two battery headers 21.5 mm.** The second battery lead jogs 18 mm in a 3.9 mm strip over the header tops.
6. **Depth stack left of the charger:** headers 25.3 + strip 3.9 + stage 25.5 + bar 18.6 + gap 3.6 + switch 14.5 = 92.3. The boost (29.4 deep) stands over the port feed rows: 61.7 + 29.4 = 91.9. These two set D = 93.
7. **Soldered dock leads (ii) save no depth.** Port 1 cannot go to the right leg (finding 1), so both ports stand on the left leg. Their 12 A feeds then find no way (not drawn).
8. Long runs that follow from all this (variant i): VLOAD to the Pi regulator 176 mm on the bottom at 1.0 mm (86 mohm, 0.63 W, 233 mV: too much); SL_OUT 170 mm on inner 2 (48 mohm, 0.23 W); +5V_PI 46 mm (11.3 mohm, 57 mV at 5 A).

## R7.5 Buses drawn, variant i (1 oz outer, 0.0152 mm inner, 20 C, [calc] by `scripts/u1_report.py`)

| Bus | Layer | Width mm | Length mm | A | mohm | W |
|---|---|---|---|---|---|---|
| PV_CONN_P | top | 3.25 | 39.0 | 7.3 | 5.90 | 0.31 |
| PV_NEG | top | 3.25 | 17.8 | 7.3 | 2.68 | 0.14 |
| PV_POS | top | 3.25 | 7.2 | 7.3 | 1.10 | 0.06 |
| BATA | top | 3.00 | 7.0 | 7.0 | 1.15 | 0.06 |
| BATA2 | top | 3.00 | 18.2 | 7.0 | 2.99 | 0.15 |
| BANK_A1 | top | 3.00 | 9.5 | 7.0 | 1.56 | 0.08 |
| BANK_A2 | top | 3.00 | 27.2 | 7.0 | 4.46 | 0.22 |
| VBAT_SYS | top | 3.50 | 13.8 | 8.0 | 1.93 | 0.12 |
| BAT_BANK_P1 | bottom | 6.25 | 34.2 | 12.0 | 2.69 | 0.39 |
| BAT_BANK_P2 | top copy NOT drawn; bottom copy | 3.25 | 51.0 | 6.0 | 7.71 | 0.28 |
| PORT1 | top + bottom, doubled | 3.25 each | 32.5 / 30.0 | 6.0 each | 4.91 / 4.54 | 0.34 the pair |
| PORT2 | top | 6.25 | 6.2 | 12.0 | 0.49 | 0.07 |
| VLOAD_SL | NOT drawn | | | 7.5 | | |
| SL_VIN | top | 3.25 | 5.5 | 7.5 | 0.83 | 0.05 |
| 5V_PI | top | 2.00 | 46.0 | 5.0 | 11.30 | 0.28 |
| SL_OUT | inner 2 | 4.00 | 169.5 | 2.2 | 47.95 | 0.23 |
| VLOAD_PI | bottom | 1.00 | 175.8 | 2.7 | 86.37 | 0.63 |

Port loops, forward copper only: port 1 = 2.69 + 2.36 (pair) = 5.1 mohm, 0.73 W at 12 A. Port 2 cannot be stated: one copy of its feed is missing. Variants ii and iii: tables at the end of their position files.

## R7.6 Plug edges (variant i) and the 38 mm right leg

| Edge | Stretch | Used | Spare |
|---|---|---|---|
| lower edge, Xb 27..98.5 | 71.5 | Pi 27.00..53.16, dock R 54.16..60.56, Starlink 61.56..72.72, battery A1 76.90..87.16, battery A2 88.16..98.42 | 3.26 in all: 3.18 in the gap before A1, 0.08 at the end |
| right short end, Yb 0..18 | 18.0 | PV 2.50..17.31 | 0.69 above; the 2.5 below is the passage for +5V_PI |
| left short end, Yb 0..20 | 20.0 | dock L 13.60..20.00 | 13.6 below, kept open for the leg |

Variant ii: the same without the two dock headers; 10.66 mm spare on the lower edge.

38 mm right leg (lower stretch from Xb 22): **no gain, judged from the boxes, not packed.** The PV header's footprint reaches Xb 25.25 at Yb 2.5..17.3, so no header can stand on the lower edge right of Xb 26.25 anyway. The lower edge is the tightest plug edge (variant i, 3.26 mm spare) and the trade adds nothing usable to it. It costs: the right leg now holds the Pi regulator (27.1 wide) beside the Pi signal cluster (9.9), 38.75 mm with the edge margins; at 38 mm one of them has to leave.

## R7.7 Positions for the enclosure, variant i, D = 93 (working numbers of a FAILING layout; full list `out/U1_min_i_positions.txt`)

| Item | Position (Xb, Yb in mm) |
|---|---|
| Band depth | D = 93 |
| Connectors | table R7.6. Footprints reach: PV to Xb 25.25; Pi to Yb 18.17; Starlink 20.67; Mini-Fit headers 25.25; dock L in to Xb 148.75 |
| Screws used at the offered place | H2 (23.5, -56.5), H3 (150.5, -56.5), H4 (186.5, -56.5) |
| Screws moved | H1 (-12.5, -47.0), 9.5 mm; H6 (170.5, 10.0), 12 mm; H7 (15.5, 89.5), 12 mm; H8 (81.5, 89.5), 5.5 mm; H9 (170.5, 83.0), 6.5 mm |
| Offered screw with no place | (3.5, 22): the PV block is there |
| Posts added for the 45 mm reach | P1 (102.0, 18.0), P2 (26.5, 21.5), P3 (124.0, 59.0), P4 (-3.0, -3.5), P5 (67.0, 47.5). Reach 42.4 mm |
| Rests | R1 (61.16, 25.75) behind dock R; R2 (75.90, 20.25) beside battery A1. Other headers have a screw or post within 12 mm |
| Pedestals, 7.5 mm | L101: Xb 30.70..45.70, Yb 61.89..75.69. L1201: Xb 121.54..136.54, Yb 62.52..76.33 |
| Stepped block, charger Q101 + Q102 | 2.0 mm: Xb 17.11..29.87, Yb 64.73..70.84 (0.80 pad). 3.5 mm: Xb 10.11..30.11, Yb 60.23..75.09 (1.40 pad) |
| Stepped block, charger Q103 + Q104 | 2.0 mm: Xb 47.73..59.19, Yb 64.73..70.84 (0.80). 3.5 mm: Xb 46.23..66.19, Yb 60.23..75.09 (1.70) |
| Stepped block, boost Q1203 + Q1204 | 2.0 mm: Xb 137.53..143.69, Yb 63.30..74.62 (0.90). 3.5 mm: Xb 137.28..152.19, Yb 59.05..78.86 (1.40) |
| Lid bosses | Xb 28.75..37.75 and 128.75..137.75 (100 mm apart). The enclosure's pair at Xb 47 and 127 is 80 mm apart; the checker asks 100 to 130 |
| Tall parts | F301, F321 15.0 mm at about (89, 33) and (112, 33); charger polymers 12.0 along the charger's right and lower edges; boost polymers 12.0; Mini-Fit 10.0; Micro-Fit 8.8; jumpers 8.6. Nothing over 15.5 on a leg: tallest there is a GH header, 12.3 counted |
| Lead headers | J101 (102.3, 4.1), J102 (102.3, 10.9), J402 (45.7, 28.9), J432 (157.6, 23.8), J1701 (167.2, 31.3), J1401 (183.8, -4.1), J1402 (168.3, -4.1) |
| Soldered-lead pads | none in i. Variant ii: dock L + (185.30, -21.70), - (180.30, -21.70); dock R + (185.30, -45.90), - (180.30, -45.90) |
| Under-board boxes | none in i. Variant iii: MCU Xb 163.90..189.13, Yb -59.20..-22.90, 2.2 mm tall |
| Star ground | (79.85, 17.57), at the battery A1 minus pin |

## R7.8 Assumptions

- Soldered lead pads: hole 1.7 mm, pad 3.2 mm, pitch 5.0 mm for 16 AWG. MY figures. No repo file gives a 16 AWG conductor diameter; 1.29 mm is the wire-table value.
- Lead arrival points for the AudioMoth and button leads are the old envelope's (left wall at Xb 195). Not re-asked for U1.
- The boss rule (100 to 130 mm apart) is the rectangle's.
- Via current 1 A per via, M3 hole 3.2 mm, creepage 3 mm: as round 5.
- Lead-protection parts are 0603 / SOD-123W stand-ins.
- Rests were generated only where no screw or post is within 10 mm of a header.

## R7.9 Not done

- D is not a minimum. No search over arrangements was made, only 1 mm steps on one arrangement per variant.
- No variant routes. The buses and lanes listed in R7.3 are missing.
- One-leg variants. Review items M4, M8, M11, L2 to L9.
- No critic pass on the new modules or the layouts.
- Chains for pack A2 in the flow check.
- `b01_ts2` stands at the foot of the left leg (i, iii) or under the charger (ii), 50 mm or more from the TS pin. Not "near".
- Module README text (generated) does not describe round 7.

## Next

1. Ask the enclosure: can the PV header leave the leg corner (higher on the right end, or the leg joined further in)? That decides whether the right leg can carry the PV block and D can drop under 80.
2. Put the Micro-Fit tail length on file (closes the Pi header question either way).
3. Narrow the input stage to the header pitch, or stack the two stages, so the hub is not 46 mm wide.
4. Give the bar a side exit for VLOAD so the switch need not stand above it (takes 18 mm off the stack).
5. Then pack again and route.

---

