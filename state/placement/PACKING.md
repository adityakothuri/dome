# Packing the modules onto the board, fourth round: arrangements R4 and R4_min (30 Nov 2026)

Layouts: `state/placement/layout_R4.json` (everything) and `layout_R4_min.json` (no environment port, no spare outputs), both **174 x 97**. Written by `scripts/floorplan_gen.py` (saved in the repo this time), checked by `scripts/floorplan_pack.py` (exit status 1 today) and `scripts/cluster_check.py` (exit status 0: PASS, 24 modules). Drawings: `out/floorplan_R4.svg`, `out/floorplan_R4_min.svg` (seen from the part side, Xb 0 at the right), `out/modules/*.svg`. Modules: `state/placement/README.md`. [calc] = my arithmetic. Nothing here is a placement; Gate 1 is not signed. R3 and R3_min are marked `superseded`. No critic subagent has seen this round and the drawings were generated, not looked at by eye.

Inputs: third-round `PACKING.md`, `state/CRITIC/2026-11-30_modules_and_layout_P.md`, CAD_SYNC exchanges 22 to 26, the coordinator's fixed inputs of this round and the enclosure answers that arrived during it: (1) the screw (60, 88.5) may stand at (80, 88.5) or be dropped; (2) a ninth post anywhere in Xb 90 to 106, Yb 40 to 50; (3) depth up to 97 costs height only, 92 preferred, and a passing 97 is wanted rather than a failing 92; (4) lid blocks over 2 mm ceramics with a thicker pad are acceptable.

## 1. Result

**Neither layout passes. 92 mm does not close; 97 mm holds R4_min with every module placed and every bus, return and lane drawn, and fails two checks on three counted items. R4 (everything) does not fit at 97 either: three modules have no place.**

| Check | R4_min (174 x 97) | R4 (174 x 97) |
|---|---|---|
| modules | PASS, 23 placed, none mirrored | **FAIL**: `b13_spares`, `ui_env`, `b07_aon` have no place |
| depth | PASS (5.0 mm over the preferred 92) | same |
| inside, overlap, stretch, screws, rests, pedestal, lid blocks (both rules), bosses, access, under, ground, zones, leads | PASS | PASS |
| reach | PASS, 44.6 mm with the ninth post; **65.0 mm at (97, 28) with the shell's eight alone** | same |
| corridors | PASS: 39 corridors, all required buses and lanes | **FAIL**: VLOAD_SP, SP1_OUT, SP2_OUT, AON_PV, AON_BAT, 3V3_AON missing (their modules are not placed) |
| returns | **FAIL**: battery return is 35 mm for a 5 mm bus (limit 1.3 x + 10 = 16.5) | FAIL: the same, plus the missing buses |
| flow | **FAIL**: PV to hub runs back 17 mm, battery to dock R 32 mm, hub to Starlink 60 mm (limit 15) | same |
| top fill, boxes / with top buses | 77.1 % / 80.3 % | 75.9 % / 79.1 % (three modules missing) |

What blocks a pass, exactly:

1. **Flow (structural).** The hub is one straight line (fuse, bank node, shunt, load exit) and can only stand with its fuse over the battery header and its load end toward bay L. The bank node is then 30 mm left of the battery pin, so the feed to dock R (bay R is a fixed input) comes back 32 mm before it starts. The boost is 56 mm long and has to lie to the right of the hub's load exit, so its 30 V output returns 60 mm to the Starlink header. PV: the charger's panel-side column is at the far right, the PV block left of it: 17 mm. None of this moves by re-packing; it needs a hub drawn in another shape (bank node above the battery pin) or the limit agreed. The 15 mm is the third round's figure.
2. **Battery return (structural).** The battery header's minus pin is in the front row; behind it stands the plus pin, beside it the two presence pins, above it the fuse's joints. The nearest hub ground pad that a 3 mm strip can reach is 35 mm away. It needs a ground pad of the hub at its battery corner AND a 3.0 mm passage (today 2.95 mm between the plus pin and the fuse joints), or the limit agreed.
3. **R4 only.** With both spare headers in the Pi stretch there is no place for the always-on supply (it must be 3 mm from the charger, the boost and the Pi regulator; under the board every free place is under joints or in a rail band), and no 34.8 x 12.9 mm for the spares module or 9.5 x 23.2 for the environment port.

## 2. Depth: why 92 does not close, and what each layout needs

The same generator at other depths (`scripts/floorplan_gen.py --try <depth>`, written to `out/tmp`, not kept):

| Depth | Result for R4_min |
|---|---|
| 97 | as section 1 |
| 96 | Pi regulator 2.7 mm from the charger (limit 3); top-edge row overlaps by 0.7 mm; two buses lose their strip |
| 95 / 94 | 1.7 / 0.7 mm; button and port 2 overlap |
| 92 | charger overlaps port 1 by 0.5 mm and the Pi regulator by 1.3 mm; switch and port 2 overlap |

The binding stack is on the right half: header strip 18.4 + Pi regulator 27.1 + 3.0 gap + charger 46.9 + 0.75 edge = **96.2 mm** [calc]. **R4_min needs 97 (96.2 exactly); it does not get shallower by dropping the environment port and the spares**, because neither stands in that stack. R4 would need more than 97 or a different place for three modules. Less than 174 wide is not possible: the right band (PV block, port 1, Pi regulator, Xb 7.0 to 86.5) has 1.0 mm of gaps in all before the battery header at 87.0, and the left end column is full.

What would bring it to 92: a Pi regulator 22.8 mm deep behind its header (it is 27.1 after this round's redraw; the buck core alone is 22.4, the link, ideal-diode FET and output capacitors make the rest), with the width that costs taken from port 1 (30.4 wide at 70 % fill instead of 32.6). I did not get both into the 79.5 mm band.

## 3. Modules (all 24 pass `cluster_check.py`)

| Module | Box mm | Change in this round |
|---|---|---|
| `b01_charger_a` | 74.3 x 47.0 (was 69.1 x 52.5) | 47 deep. What gives: panel-side polymers upright in the W column; battery-side polymers and exit link in a column on the E edge beside R102 (the SRP / SRN Kelvin lane keeps its run); PV in at the N / W corner, output out at the N / E corner; small parts spread W and E of the IC; dummy-load pads on the S edge; two screw places kept free on the S edge; J101 moved out. Loops, gate paths, bootstrap, Kelvin lanes, lid blocks unchanged and passing |
| `b10_pi_a` | 29.1 x 27.1 (was 29.5 x 34.9) | buck and ideal diode only; output chain folded W under the inductor; +5V_PI out S at the W end, 4 mm from the header's +5 V pins; input capacitors turned so VLOAD is on the N edge (input loop 5.6 mm2, was 3) |
| `b11_pi_sig` (new) | 24.0 x 9.9 | Pi harness signal cluster split from the Pi regulator (I2C isolator, HAT EEPROM, pull-ups, force-on jumper) |
| `b03_hub` | 62.6 x 21.1 | pack-A NTC header J101 at the fuse end; 7 x 7 mm kept free under the fuse end for the ninth post; JP601 beside it |
| `b12_boost_a` | 56.0 x 29.4 | QH gate resistor upright under the gate pad: detour 2.4 mm (was 4.4, limit 4.0) |
| `ui_usb` | 11.8 x 24.4 (was 19.2 x 17.6) | narrow, to stand beside the coin cell's path |
| `b02_pv`, `conn_spare`, `b03_hub` ports | | ports that have no power pad within 3 mm of the box edge stand AT the pad (ground: via field; others: a checked free lane) |
| `b04_port` | 32.6 x 18.4 | NOT reshaped to 13 deep: with the charger at 47 it stands behind dock R as it is |
| others | unchanged | |

Port rule and lane check are additions (`modlib.py`, `cluster_check.py`); nothing was loosened. Known weak point: `b13_spares` still states its second VLOAD entry at the same point as the first (critic M14).

Lid block area per FET pair:

| FET pair | 2.0 mm above the board, 1.0 mm pad, parts to 1.2 mm | 3.5 mm above the board, 1.5 mm pad, parts to 2.2 mm |
|---|---|---|
| charger buck Q101 + Q102 | 12.8 x 6.1 = 78 mm2 | 20.0 x 14.9 = 297 mm2 |
| charger boost Q103 + Q104 | 11.4 x 6.1 = 70 mm2 | 20.0 x 14.9 = 296 mm2 |
| boost Q1203 + Q1204 | 6.1 x 11.3 = 69 mm2 | 14.9 x 19.8 = 295 mm2 |

The second rule's blocks were grown from the first until a part over 2.2 mm, a boss, a screw post or 20 x 15 mm stopped them: all three reach the 300 mm2 that `state/calcs/thermal.md` section 5 assumes. `thermal.md` itself is not re-run (thicker pad, new positions): no heat requirement is met by this.

## 4. Arrangement (R4_min; R4 is the same plus two spare headers at Xb 39.0 and 48.18, minus the always-on supply)

Right half: PV header, dock R header, always-on supply, Pi header on the lower edge; PV block, port 1 and the Pi regulator behind them; the charger (turned 180, PV column at the right, output corner at its lower left) across the top. Left half: battery header, hub over it (turned 180, load end at the left), boost above the hub, Starlink switch upright above the hub's load end, port 2 on the top edge, AudioMoth and button ports down the left end; coin cell and vertical USB-C on the lower edge in the no-plug stretch; MCU under the board.

### 4.1 Positions for the enclosure side (Xb, Yb in mm)

- **Connector spans** (courtyard, Xb): PV 7.00 to 21.81; dock R 24.50 to 30.90; Pi harness 57.36 to 83.52; battery A 87.00 to 97.26; dock L 149.15 to 155.55; Starlink 162.09 to 173.25. R4 adds spare 1 at 39.00 to 47.16 and spare 2 at 48.18 to 56.34. Mini-Fit footprints reach Yb 25.25, the Pi header 18.17, Starlink 20.67.
- **Screws** (all nine used): H1 (34.2, 8.0) moved 1.0; H2 (158.82, 8.0) moved 1.2; H3 (3.5, 35.0) moved 5.0; H4 (170.5, 30.0) not moved; H5 (3.5, 93.5), H6 (170.5, 93.5), H7 (60.0, 93.5) each moved 5.0 (they follow the top edge: 3.5 mm from it at 97); H8 (107.2, 92.7) moved 5.0; **ninth post H9 (94.75, 40.25)**, on the tunnel roof. H5 and H7 stand in places kept free in the charger, H9 in one kept free in the hub.
  - Screw (60, 88.5) or (80, 88.5): **the original position is used.** With the alternative (tried earlier in this round, before the last screw moves) the charger's middle was 49.3 mm from a screw.
  - Ninth post: **needed.** Without it the board is 65.0 mm from a screw at (97, 28). It has to be at Yb 40.0 to 40.6 to cover the lower edge between H1 and H2 [calc]; (98, 45) does not.
- **Rests** (4 mm): (6.0, 17.75) PV header; (59.36, 10.67) Pi header; (98.0, 20.25) battery header. The other connectors have a screw within 12 mm.
- **Pedestals** (9.0 mm clear, the two inductors only): Xb 30.7 to 45.7, Yb 65.9 to 79.7 (L101); Xb 114.6 to 129.6, Yb 67.4 to 81.2 (L1201).
- **Lid blocks, first rule**: Xb 17.11 to 29.86, Yb 68.74 to 74.84; Xb 47.73 to 59.18, Yb 68.74 to 74.84; Xb 107.47 to 113.61, Yb 69.14 to 80.44. **Second rule**: Xb 11.11 to 31.11, Yb 64.24 to 79.09; Xb 45.23 to 65.18, Yb 64.24 to 79.09; Xb 100.22 to 115.11, Yb 64.89 to 84.69. The second-rule blocks reach into the 0.5 mm margin of the pedestal rectangles (not over the inductor bodies): one piece of lid metal with two levels.
- **Lid bosses**: Xb 8.25 to 17.25 and 137.75 to 146.75 (the enclosure's 8.05 and 138.0, shifted 0.2 on the generator's grid); five parts under them, all within the boss height.
- **Tall parts** (counting over 5 mm): 12.0 mm cans C101 to C103 at Xb 5.3, Yb 55.5 / 68.1 / 80.7; C104 to C107 at Yb 55.5, Xb 14.4 / 23.4 / 32.4 / 41.3; C1235 / C1234 at (82.7, 74.6) / (91.6, 74.6); fuse 15.0 at (96.9, 31.3); Mini-Fit 10.0 at Yb 14.1; Micro-Fit 8.8; jumper headers 8.6 at (105.2, 44.8) and (113.5, 88.1); 7.0 mm cans at (50.2, 56.0), (59.0, 56.0), (70.7, 62.6), (70.7, 74.2), (128.4, 58.5); USB-C 6.8 at (142.2, 20.5); inductors 6.5 at (38.2, 72.8) and (122.1, 74.3); top-entry GH headers (12.3 with plug and wire) at (28.2, 29.6), (111.7, 43.3), (163.7, 92.8), (165.4, 38.8), (165.4, 54.3), (169.9, 70.2).
- **Lead headers** (limit 40 mm from the lead's start; 80 mm for the two internal cables, my figure): AudioMoth J1401 (165.4, 38.8), 32 mm from (195, 27); button J1701 (169.9, 70.2), 30 mm from (195, 54); pack-A NTC J101 (111.7, 43.3), 27 mm from the back of the battery header; wing R NTC J402 (28.2, 29.6), 5 mm; wing L NTC J432 (163.7, 92.8), 69 mm inside the box from the back of dock L (port 2 is on the top edge); Pi-USB cable J1402 (165.4, 54.3), 78 mm.
- **Under the board**: MCU only, Xb 96.2 to 132.5, Yb 0.8 to 26.0, 2.2 mm tall, between the battery header's joints and the left rail band. Its test and SWD pads come up at Xb 84.0 to 100.5, Yb 90.15 to 96.15. The always-on supply and the port references are on top (no underside place is clear of the rail bands, the fuse's joints and the 3 mm from the Pi regulator).
- **Star ground**: (89.95, 17.57), the battery minus pin. MCU package 19.7 mm from it.
- **Coin cell**: clip Xb 118.9 to 136.4, Yb 0.75 to 24.15; the cell slides toward Xb 98.9 over bare board. **Humidity sensor** (172.0, 88.4), 25.2 mm from the nearest hot part.
- Charger FET group centre (38.5, 71.8), 102 mm from the Pi post.

### 4.2 Zones

Hot blocks 3 mm or more apart (charger to Pi regulator 3.7, boost to Pi regulator 6.0). Creepage is UNSET in `state/SPEC.md`; 3 mm is used as the working figure. Nearest gaps between pads above 30 V and low-voltage connector pads: PV fuse F201 to the wing R NTC header 3.8 mm and to dock R 5.3 mm (was 1.0 in R3); boost switch node to the Pi force-on jumper 6.6; boost 30 V to the hub's jumper 6.9; always-on input to the Pi header 7.2. Crystal and MCU ADC supply 47 mm or more from a switch node; port ADC U465 13.2 mm from the boost's low-side FET (limit 10).

## 5. Buses (R4_min; drop and loss at the design current, 1 oz, 20 C, [calc] by the checker)

Layer roles follow `state/calcs/layer_count.md` (top = power shapes, inner 1 = solid ground, inner 2 = small rails and the Pi feed, bottom = second copy and ground fill) with these **departures**, each because the top is closed by a block: the two bank feeds, both port outputs and the last 16 mm of the charger output are on the BOTTOM ONLY, not doubled. Each needs at least one 0.3 mm via per ampere at each end (`trace_widths.md` rule): 12 at each end of the 12 A runs, 8 for the charger output.

| Bus | Layer | Width mm | Length mm | A | mohm | mV | W | Return |
|---|---|---|---|---|---|---|---|---|
| PV_CONN_P / PV_NEG / PV_POS | top | 3.25 | 12.2 / 19.2 / 10.0 | 7.3 | 1.9 / 2.9 / 1.5 | 14 / 21 / 11 | 0.10 / 0.16 / 0.08 | bottom 3.25, 14.5 to 25.8 mm |
| BATA | top | 3.0 | 5.0 | 7.0 | 0.8 | 6 | 0.04 | bottom 3.0, **35.0 mm (FAIL)** |
| VBAT_SYS + VBAT_SYS_B | top + bottom | 3.5 | 57.2 + 16.2 | 8.0 | 10.3 | 83 | 0.66 | bottom 3.5, 64.8 mm |
| **BAT_BANK_P1** | bottom | 6.25 | **97.5** | 12.0 | 7.7 | 92 | **1.10** | inner 1, 36.5 wide, 60 mm |
| BAT_BANK_P2 | bottom | 6.25 | 54.2 | 12.0 | 4.3 | 51 | 0.61 | bottom 6.25, 48.5 mm |
| PORT1 | bottom | 6.25 | 17.0 | 12.0 | 1.3 | 16 | 0.19 | bottom 6.25, 17.2 mm |
| **PORT2** | bottom | 6.25 | **101.2** | 12.0 | 8.0 | 96 | **1.15** | bottom 6.25, 71.5 mm |
| VLOAD_SL | top | 3.25 | 15.2 | 7.5 | 2.3 | 17 | 0.13 | inner 1, 19.25 wide, 19.2 mm |
| SL_VIN | top | 3.25 | 27.0 | 7.5 | 4.1 | 31 | 0.23 | bottom 3.25, 5.2 mm |
| SL_OUT + SL_OUT_T | inner 2 (4.0) + top (0.75) | | 69.5 + 55.0 | 2.2 | 55.7 | 123 | 0.27 | bottom 0.75, 85.8 mm |
| VLOAD_PI | inner 2 | 5.0 | 107.0 | 2.7 | 24.2 | 65 | 0.18 | bottom 1.0, **131.2 mm**, 0.47 W |
| 5V_PI | top | 2.0 | 4.0 | 5.0 | 1.0 | 5 | 0.02 | bottom 2.0, 13.0 mm |

Shared copper: no two corridors of one net overlap, so each rectangle carries its own current; the three nodes that feed more than one bus (bank node, hub load exit, shunt system pad) have separate strips leaving them.

**Doubling-back runs** (mega prompt 19.1): BAT_BANK_P1 97.5 mm at 12 A (dock R is in bay R, the battery in the middle); SL_OUT 124.5 mm at 2.2 A / 30 V; VLOAD_PI 107 mm at 2.7 A (the Pi stretch is right of the battery, the hub's load exit at its left end); PORT2 101 mm at 12 A is not a doubling-back along Xb but is long: port 2 stands on the top edge, dock L on the lower edge.

Small-signal lanes, all on inner 2 except the USB pair: pack-A NTC line TS 106 mm (0.5 mm, from J101 under the strip between the Pi regulator and the charger, up under the charger; what it passes under there was NOT checked against the switch nodes); port 1 sense bundle 83 mm and port 2 sense bundle 128.5 mm (1.5 mm each) to the edge of the MCU's box; AON_PV 45 mm; +3V3_AON 101 mm; AON_BAT 128 mm; 5 V to the AudioMoth port 101 mm at 0.5 A, 114 mV. **USB pair: 31.5 mm on the BOTTOM** from vias at the socket's ESD array to the MCU's series resistors, reference inner 2; the checker confirms no inner-2 run lies over it. This departs from `layer_count.md` (top over inner 1) because the MCU is under the board. Kelvin pairs: none leaves its module.

Inner 2 is solid ground over the MCU's box: the lanes that go to the MCU end at points on the box edge and go down there. The bottom ground fill stays in one piece. Screw holes are kept out of inner-layer lanes by the generator (the checker does not test that).

## 6. Starlink switch and spare switches under the board (variant, NOT built, not in either layout)

- It would free 381 mm2 (switch) and 448 mm2 (spares) on top. **It would not help the depth**: 92 fails on the right half's stack (section 2), these stand on the left.
- It breaks the underside rule "more than 1 A stays on top" (7.5 A and 6.8 A).
- Vias: 8 in and 8 out for the switch, 7 in and 4 + 4 out for the spares, by the one-per-ampere rule; via current is not calculated (`trace_widths.md`: plating figure not on disk).
- Copper: inner 2 would have to be solid ground over them, and their 3.25 / 3.0 mm strips run on the bottom, cutting the ground fill beside the bank feeds.
- Heat: no lid contact underneath; 3.5 mm of air over the flat step, 12.7 mm in the tunnel. The switch FETs' and the two TPS16630s' dissipation under the board is NOT calculated in `thermal.md`.
- Place: the only underside area clear of the rail bands and the joints is the MCU's.

## 7. Against the critic, finding by finding

- **C1 mirroring**: cured (checker fails on it; nothing mirrored).
- **C2 shared trunk**: cured in R4_min: currents are summed on shared copper and no bus shares copper; the hub's load exit feeds the switch (top) and the Pi (inner 2) on separate strips.
- **H1 inner 2 under underside modules, through-hole pins**: cured: one underside module, no inner-2 run over it, no inner or bottom run through a joint.
- **H2 returns, star ground**: partly. Every bus has a sized return and the bottom fill is in one piece; star ground at the battery minus pin, MCU 19.7 mm away. NOT cured: the battery return is 35 mm (section 1); three returns are long (PORT2 71.5, VLOAD_PI 131, SL_OUT 86 mm).
- **H3 doubling back**: NOT cured, measured: section 5. The Pi regulator now stands behind its header (5 V run 4 mm) but its feed comes back 107 mm.
- **H4 headers under a pedestal**: cured.
- **H5 coin cell path**: cured (nothing of any net in it).
- **H6 thermal**: partly. Hot blocks apart, nothing under the Pi buck, second-rule blocks reach 300 mm2. `thermal.md` not re-run: OPEN.
- **H7, H8**: cured in the modules; the charger's and Pi regulator's redraws keep every check.
- **H9 screws**: cured with the ninth post; not without it.
- **M1, M3**: done (third round). **M2**: cured (QH gate resistor). **M4**: bank feeds are on the bottom only, under no PowerPAD, lid block or thermal-pad IC, 6.25 mm for 12 A; the departure from `layer_count.md` stands and needs a decision. **M5**: no inner run over 3.4 A. **M6**: Pi regulator 3.7 mm from the charger's N (capacitor) edge, not its quiet side. **M7**: humidity sensor at the vent end. **M8**: fuse and polymer life not looked at. **M9**: met. **M10**: J101 at the hub, 27 mm; Pi-USB cable 78 mm; Starlink lead under the board not looked at. **M11**: USB pair 31.5 mm, bottom, solid inner 2. **M12**: 3.8 mm and more; creepage figure still unset. **M13**: list in 4.1. **M14**: ports at power pads; spares' second entry still open. **M15**: JP101 is now in the charger's exit corner, free on two sides.
- Low: L2 tested (pass). L4 (dock R lead crossing the PV wires): unchanged, PV header is still the outer one. Others not touched.

## 8. Checker limits that are figures of the packing rounds, not of a repo file

Third round (unchanged): MCU to star ground 15 mm; hot blocks 3 mm; humidity sensor 30 mm from the vent end and 25 mm from hot parts; pad above 30 V to low-voltage connector pad 3 mm; plugs 1 mm apart; doubling back 15 mm; bus length 1.5 x port distance + 10; return 1.3 x bus + 10; ground island 25 mm2; quiet parts 10 mm from switch-node parts; lead headers 40 mm (80 for internal cables); rest or screw within 12 mm of each edge connector; 0.5 mm from an underside box to a joint; port to pad 3 mm; gate detour 4 mm; bootstrap hop 3 mm; Kelvin lane 0.8 mm and 2 mm from switch-node pads. Fourth round (mine): power pad for a port 1.5 mm2; 0.3 mm from a top corridor to a foreign through-hole pad; 1 mm margin round the USB pair for its reference layer; 80 mm for the wing L NTC pair inside the box. Changed on the coordinator's word: depth limit 97 (was 92), alternative screw position, ninth post, second lid-block rule. No check was loosened.

## 9. Open problems, most important first

1. **Depth.** 97, not 92. Fix lies in the Pi regulator's depth (section 2).
2. **R4 does not hold the spares, the environment port and the always-on supply together.** Dropping the spares and the environment port (R4_min) is what makes the always-on supply fit.
3. **Flow fails by construction** of the hub (section 1, item 1): needs a decision on the 15 mm or a hub redraw.
4. **Two 12 A runs of about 100 mm on the bottom only** (BAT_BANK_P1 1.10 W, PORT2 1.15 W at the trip current), against `layer_count.md`. PORT2 is long because port 2 is on the top edge; its strip and its return were drawn in the order that closes, not the shortest.
5. **Ninth post required**, at Yb 40.0 to 40.6, and the top-edge screws taken as following the top edge to Yb 93.5: both are questions to the enclosure side. Screw holes in inner layers are not checked.
6. **Battery return** 35 mm (section 1, item 2).
7. **Thermal not re-run** for the new block sizes, pad thickness and positions.
8. **Vertical USB-C**: still a part change against the netlist, pads a stand-in. **Creepage** still unset.
9. Long thin returns for VLOAD_PI (131 mm at 1.0 mm, 0.47 W) and SL_OUT: the real return is the inner-1 plane; the corridor only shows that a strip exists.
10. The router proves a strip exists; it is not a route. Way points for seven lanes are typed in `floorplan_gen.py` to fix their order under the hub. Rectangles of one corridor overlap at bends, so lengths are a few mm high.
