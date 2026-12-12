Verdict: NOT FIT for KiCad placement as committed (40a0aea); FIT for schematic capture. Findings outside the known list: 0 BLOCKER, 1 HIGH, 4 MEDIUM, 5 LOW.

# Floorplan V18 final soundness audit, Dome A core board (5 Dec 2026, independent critic)

## Scope
- Commit 40a0aea, which is still HEAD. No newer commit has landed, so none of the known items has a fix I can check. The working tree has uncommitted edits to `build_modules_v8.py`, `cluster_check_v11.py`, `pack_checks11.py`, `floorplan_gen_v17.py` and `overnight/STATE.md`. I did not review them.
- Layout `state/placement/layout_V18_D89.75.json`, sha256 63e2b5cc...ec43. I recomputed the hash and it matches the check files.
- All re-runs used a `git archive 40a0aea` copy in `out/tmp/critic/fa`, deleted afterwards.
- My scripts use only the checker's module-to-board transform (`floorplan_pack.Placed`).
- The known items in the brief are not re-reported: the F3 network, Q103's GND field, C158 / C159, the boost 10 µF loop, D205, and the routing-stage FAILs.

## Findings

### H1 HIGH: the J1001 module is stale against the netlist (D-038, D-065, V7), and no check compares pad nets with the netlist
**Evidence.** I compared every module pad's net with `state/intent/*.yaml`, pin by pin and per reference. J1001 is the only part that disagrees (`state/placement/modules/conn_pi.json`, last changed 3 Dec in round 23):

| J1001 circuit | Module | Netlist (B10_pi.yaml l.144 to 157, B01 l.460) |
|---|---|---|
| 9, 19 | +5V_PI | GND (D-038: six GND circuits) |
| 17 | SL_DEN | ICHG_A_EN (D-065: Pi GPIO22 to Q117.G, R180, TP117, R187 in the charger) |
| 2, 3 | PI_SDA / PI_SCL | I2C_A_SDA / I2C_A_SCL |

**Consequences on the floorplan.**
- ICHG_A_EN has no lane, no channel route and no "shared nets" entry. On the board it is a net local to the charger.
- The real net runs from J1001 (Xb about 158, Yb -34) to the ICHG cluster at U101 pin 9 (Xb about 38, Yb 77). That is about 150 mm, the same class as P1 / P2_CHG_EN (168 / 188 mm).
- The channel table already reports 47 grid edges used to capacity (`V18_D89.75_check.txt` l.447).
- The `returns` row counts 4 J1001 GND pins. The netlist has 6.
- The +5V_PI fan-out (F_5V_PI, lane `p5`) is drawn to four pins. The netlist has two, 10 and 20, in one column.
- `coverage` and `parts` PASS because they compare references only.

**Why it matters.**
- KiCad placement from the netlist will show a route the floorplan never reserved.
- The route crosses the most congested cut of the board.
- It ends at the ICHG node. That node sets the no-firmware charge ceiling, and its high-impedance side must stay quiet (critic H1 / F3).

**What settles it.**
- Re-issue `conn_pi.json` from the B10 J1001 table.
- Add ICHG_A_EN to the channel nets and re-run `channels` / `shared nets`.
- Add a pad-net parity row to the checker: every (ref, pin) net equals the netlist. Seed it with this J1001.

### M1 MEDIUM: HIDRV1 and LODRV1 both have to enter the same 2.84 mm gap between Q101 and Q102, against TI priority 7
**Evidence (module frame, `b01_charger_a_v8.json`).**
- The gap between Q101's VIN tab (x ≤ 21.27) and Q102's SW1 tab (x ≥ 24.11) holds R132, the LODRV1 gate resistor (pad 1 at 22.69, 24.13).
- Q101's gate exit runs through the same gap: pin 4 at (20.89, 20.34), then up into the gap and down through one via (HANDOFF round 33).
- R132 pad 1 is boxed in by the two tabs, by its own pad 2 and by C112 above it. LODRV1 can only reach it by a via from below, in the same 2.6 mm of height as Q101's gate via.
- Two vias about 0.5 mm apart, then both traces run on the signal layer under SW1 to U101 pins 25 and 27. U101 pins 25 and 27 are themselves 1 mm apart (pins 25 / 26 / 27 at x 36.65 / 36.15 / 35.65).

**The rule.**
- TI SLUSEN5A Table 9-1, p.71: "Do not route the HIDRV1/HIDRV2 trace next to the LODRV1/LODRV2 trace", "Minimize gate drive length".
- Measured gate paths are 21.6 / 24.0 / 20.2 / 22.8 mm (module checker, verbose). Earlier M4 asked for 15 mm, and nothing re-judges it.

**Why it matters.** HIDRV1 rides on SW1 with a 100 V FET pair. Coupling into LODRV1 in a shared via gap can cause shoot-through or false turn-on.

**What settles it.** Either of these:
- Move R132 out of the gap to Q102's far side, so LODRV1 arrives from the east and the gap carries HIDRV1 only.
- Or draw both gate routes now, as polygons, with a stated spacing (about 1 mm or more) and length.

### M2 MEDIUM: connector pull loads are reported but never judged; the board lifts up to 1.79 mm at 20 N
**Evidence.** `V18_D89.75_check.txt` l.603 to 630, "pull: reported, not judged (no unmate force on file)":

| Connector | Lift at 20 N pull |
|---|---|
| J401 (dock R, 12 A Mini-Fit) | 1.79 mm |
| J1401 | 1.50 mm |
| J201 (PV) | 1.35 mm |
| J1701 | 1.33 mm |
| J1201 | 1.01 mm |

- The push limit is 0.5 mm.
- Rests only resist push. The plate model (`board_flex_v17.py`) releases rests in tension.
- With 5 posts (owner: 5 to 8), every plug face lies far from a post.
- `board_flex_v17_result.txt` is still the V17 run, with no pull strain.

**Why it matters.**
- Field service unplugs these leads.
- A 1 to 1.8 mm lift beside a Mini-Fit's solder joints and nearby 1206 / 1210 MLCCs means flex cracking. Those MLCCs are on PK / PORT nets of 12 A packs, where a crack is a short.
- No MLCC strain limit is on file.

**What settles it.**
- Run the plate model's strain for the pull cases on V18.
- Set a strain limit for the MLCC parts. Use the part makers' figure; I did not look it up.
- Then do one of these: add a post near J401 / J201 / J1201, use the connectors' panel-lock or latch-release practice, or have the owner accept the risk in writing.

### M3 MEDIUM (open since the V18 review, F6): breakaway tabs still sit on bus copper
**Evidence.** I measured layout `panel.tabs` against `corridors` and `via_fields`. Within 1.5 mm of a tab:

| Copper | Layer | Current | Distance | Tab |
|---|---|---|---|---|
| VLOAD_PI_B | bottom | 5.9 A | 0.5 mm | (114.79, 0) and (142.97, 0) |
| PV_CONN_P | bottom | 7.3 A, PV potential | 0.95 mm | (-16, -32) |
| F_5V_PI | via field | 9.8 A | 1.42 mm | (190, -45.88) |
| R_PI_3V3_* | inner 2 | | 0.75 mm | (132.53, 89.75) and (142.97, 0) |

- The `panel` check still reads part bodies only.

**Why it matters.**
- The JLCPCB mouse-bite guide asks for 1.5 mm from traces to a tab (cited in the V18 review).
- Breaking a tab off over a PV bus or a 6 A bus can lift or crack copper at the edge.

**What settles it.**
- Move the 8 affected tabs off copper.
- Extend `panel` to corridors and via fields, and seed it.

### M4 MEDIUM (open since F7): the enclosure has not accepted outline V9, S4, R5, R6 or the lid steps
**Evidence.**
- `dome_cad/v2/pcb_envelope/board_envelope_v5.json`: status "FINAL 3 Dec 2026 ... round 25, band depth 95, posts S1..S14", not updated since 3 Dec.
- No V9 or V18 reference in `dome_cad/v2/state`.
- The checker still assumes a 3.2 mm hole and a 6.5 mm top keep-out (check l.17, l.34). The enclosure asks for 3.4 mm and 7 mm on both sides.

**What settles it.**
- The enclosure session's written acceptance.
- Checker constants set to 3.4 / 7.0 and re-run.

### L1 LOW: there is no clearance rule at all for nets between 30 and 50 V
- `pv_rule18.py` applies only above 50 V.
- 129 pad pairs of PV-class or 30 to 50 V nets sit under 1.0 mm from other nets. Examples:
  - U302.1 (A1_DDA_VCAP, 40 V) to C310 GND: 0.51 mm;
  - C147 (CHG_OVP_CAP) to C148: 0.51 mm.
- My own IPC-2221B Table 6-1 B2 reading (0.6 mm for 31 to 50 V, uncoated) is not verified from the standard.
- **Settle:** owner decision on conformal coating (it also covers the U101 exemption, V18 F10), or a 30 to 50 V row in the rule.

### L2 LOW: the hot-loop limit moves with the capacitor
- Seed: C126 moved 7 mm in -x. The loop FAIL fired (path 28.8 mm), which is good.
- But the allowed value rose from 23.4 to 26.1 mm, because the "ideal" is recomputed from the moved capacitor.
- **Settle:** fix the ideal per loop from the unmoved geometry or from a written figure.

### L3 LOW: under 85 N the boost lid step loses contact, and the screw rule still PASSes
- Check l.602: "3 + Q104 (2.0 mm step) NO".
- `thermal.md` counts no lid contact, so nothing breaks today. But the lid blocks are 78 / 70 mm². The module note says `thermal.md` assumes 300.
- The thermal calc still rests on a board temperature of 85 °C (assumed) and 15 mm spreading copper (assumed) around Q101, whose surroundings are now ceramics.
- **Settle:** tie the thermal calc to the V18 copper, or state that lid contact is not credited.

### L4 LOW: stale labels (open since F12)
- The layout `title` reads "outline V8 ... netlist D-046..D-060 ... round 29".
- `V18_floorplan.png` names `floorplan_pack_v10.py`.
- The layout `notes` still list "NO via-field place" for Q201, though G_Q201 exists.
- `board_flex_v17_result.txt` is the V17 run.

### L5 LOW: the seeded-fault suite was not re-run on the round-33 layout
- `out/V18_seeded_faults.txt` is dated 22:44. The layout is dated 23:10.
- I ran one seed (L2). The rest are not re-run.

## Carried items checked on the layout
| Item | Status | How |
|---|---|---|
| V18 F1, buck switch node on top | **Closed for pads.** In module frame x 16.6 to 33.5, y 15.9 to 19.7 the only pad is D103's SW1 tab. Courtyards there: Q101, Q102, L101, D103 only. A SW1 pour from Q101 pins 1 to 3 to Q102 pins 5 to 8 and L101 pad 1 is drawable on top, 0.29 mm under Q101's gate pad. Gate routing is open (M1). | My scan of `b01_charger_a_v8.json` |
| V18 F2, ceramics across the pairs | **Closed by geometry.** C112: VIN pad 0.5 mm above Q101 pin 5, GND pad 1.5 mm from Q102 pin 3 (over Q102's gate pad 4, clear by 0.5 mm). C109 / C108 VIN pads above Q101's drain row, GND pads above Q102's source side. C110 to C159: GND pads all at y 32.12, VIN all at 35.08, no checkerboard. Boost C126 / C123 / C122 / C124 / C125: GND x 51.19 to 51.88, OUT x 53.44 to 54.13, one polarity. | Pad tables |
| V18 F4, loop size limit | **Closed.** It can fail (L2 seed). | Seed |
| V18 F6, tabs | Open (M3) | |
| V18 F7, enclosure | Open (M4) | |
| V18 F13, PK_P1 width | Open: 3.50 mm against 3.3 mm needed | Check l.131 |
| Coverage | 435 / 435 placed, 0 missing, 0 extra, all unique | Own script |

## What I verified and found correct
- Checker V11 re-run on the 40a0aea copy matches the stored output line for line: 39 PASS, the same 6 FAIL rows. The module checker's FAIL list is identical (13).
- Coverage is 435 / 435, independently checked.
- 0 foreign-net pad pairs under 0.25 mm board-wide, across modules.
- Pad nets match the netlist for every part but J1001 (H1).
- The SW1 band is clear (above).
- The ceramic polarity and position across both pairs are correct (above).
- High-current widths:
  - The IPC-2221 "need" values match a 2 oz outer layer. For 7.4 A, I get 169 mil² / 2.76 mil = 1.56 mm, against the stated 1.6 mm.
  - The narrowest power buses: CHG_BUS_x 2.5 mm against 1.9 mm, chgin lanes 2.0 against 1.9, PK_P1 3.5 against 3.3. All pass, with 5 to 30 % margin.
- Tallest parts: fuse holders at 15.0 mm, under the 17.1 mm part room (envelope v5).
- TI Table 9-1, p.71 to 72, read from `refs/datasheets/bq25756.pdf`.

## What I could not verify
- The uncommitted working-tree changes (the parallel fixes).
- MLCC flex strain limits, and the pull-case strain (M2).
- IPC-2221B Table 6-1 values from the standard itself.
- JLCPCB's 2 oz minimum spacing and edge-clearance figures. I did not fetch them; the closest foreign pad pair is 0.25 mm or more, but that does not prove copper-to-copper spacing.
- Whether the channel grid can absorb ICHG_A_EN (H1).
- Enclosure acceptance.

## Checks of the checkers
| Seed or run | Result |
|---|---|
| Checker V11 re-run, HEAD copy | Identical to the stored file |
| Module checker re-run | Identical FAIL list |
| Stale J1001 pin table, a real fault already present | **Not caught.** `coverage` and `parts` PASS. No net-parity row exists. |
| C126 moved 7 mm in -x | Caught: hot-loop path 28.8 against 26.1, plus overlaps. The limit moved with the fault (L2). |
| Panel tabs against copper | Not checked by the checker (M3) |

## Scores (out of 10)
| Area | Score | Reason |
|---|---|---|
| Electrical correctness | 6 | Power-stage geometry is now right. The gate-drive gap and the J1001 desync remain. |
| Protection and safety | 6 | PV rule holds above 50 V. The 30 to 50 V gap and the coating decision are open. |
| Thermal | 5 | Calc not tied to V18 copper or to the lid. |
| Manufacturability | 6 | 0 overlaps and fiducials are in place. Tabs sit on copper. |
| Testability and bring-up | 6 | Test pads are present. Nothing new found. |
| Documentation and traceability | 5 | Hashes are good. Stale module, titles, flex run and seeds. |
| Schedule realism | 4 | H1 plus the known F3 / D205 work against the Dec 5 Gate 2. |

**One line:** No. Even with the known items closed, the floorplan is not sound for KiCad placement until H1 (J1001 re-synced and the ICHG_A_EN route reserved, with a net-parity check) is closed and M1 is decided. With those two done, yes. Schematic capture can start now, from the netlist.

Sources: TI BQ25756 SLUSEN5A Table 9-1, p.71 to 72 (`refs/datasheets/bq25756.pdf`). The JLCPCB mouse-bite guide (https://jlcpcb.com/blog/mouse-bite-panelization-guide), as cited in `2026-12-04_floorplan_V18_review.md` F6; I did not re-fetch it.
