# Packing the modules onto the board: options A, B, C (30 Nov 2026)

Checked by `scripts/floorplan_pack.py` (exit status 1 today). Layouts: `state/placement/layout_A.json`, `layout_B.json`, `layout_C.json`. Drawings: `out/floorplan_A.svg`, `_B.svg`, `_C.svg` (seen from the part side, Xb 0 at the right). [calc] = my arithmetic. Nothing here is a placement; Gate 1 is not signed.

## 1. Result in one paragraph

**No option passes with the modules as they are drawn today.** B (174 x 66.5, two-sided) is ruled out by area alone. C and A do not pass at the enclosure's hard limit of Yb 90: at 174 x 90 the best arrangement I found places and routes everything except the 30 V boost and the AudioMoth port, and six buses have no corridor. The obstacle is not total area at 90 mm (boxes fill 68 %), it is the shape of five modules and the fact that the PV lead and the battery lead both arrive in bay R. Section 6 lists what would change that.

| Option | Board | Top boxes | Top boxes + buses | Check | Under the board | Not placed | Buses without a corridor | Longest bus that is routed |
|---|---|---|---|---|---|---|---|---|
| A one-sided | 174 x 90 | 67.9 % | 79.0 % | FAIL (modules, pedestal, corridors, leads) | nothing | boost, AudioMoth port, MCU, port references, always-on 3.3 V | 6 | PV_POS 211 mm |
| B two-sided | 174 x 66.5 | n/a | n/a | FAIL (not a packing, see 3) | MCU, port references, always-on 3.3 V | hub, charger, port 1, switch, boost and five small groups in arrangement C | most | n/a |
| C two-sided | 174 x 90 | 68.4 % | 79.4 % | FAIL (modules, pedestal, corridors, leads) | `b08_mcu` (2.2 mm), `b04_shared` (1.4 mm), `b07_aon` (4.5 mm), 1,599 mm2 | boost (1,748 mm2), AudioMoth port (445 mm2) | BAT_BANK to port 2, VLOAD to the spares, SL_VIN, SL_OUT, SP1_OUT, SP2_OUT | PV_POS 211 mm |

Checks that pass in A and C for what is placed: depth, inside, overlap, connector stretches, screws, 45 mm reach (44.8 mm), rests, lid bosses, underside rules, and every routed bus (free of boxes, wide enough, joined to its ports). "pedestal" fails only because the boost stage it must cover is not placed; "leads" fails only because the AudioMoth header is not placed.

## 2. What was changed in the modules

- `ui_small` (45.6 x 38.9, 1,772 mm2) is split into `ui_coin`, `ui_usb`, `ui_audiomoth`, `ui_env`, `ui_button` (1,507 mm2 together). Its own note marked the groups as separable; part positions inside each group are unchanged. `scripts/cluster_check.py` still passes (26 modules, 571 parts).
- No other module was edited. The modules were NOT rebuilt after today's intent changes (port FETs now BSC014N06NS, parts marked "PROPOSED 2026-11-30", footprint fixes). `cluster_check.py` passes against the new intent files, but part sizes inside `b04_port` (FETs were an assumed 5 x 6 mm class, now TDSON-8: 0.2 mm narrower, 0.35 mm longer courtyard) and the parts that were TBD are still the earlier estimates. This does not change any conclusion below (the changes are tenths of a millimetre against a shortfall of thousands of mm2), but the modules need one rebuild before a real packing.
- Stale text: `defs/b08_mcu.py` still says "in ui_small" in one note.

## 3. Option B (174 x 66.5, two-sided): cannot pass, by area

Rules used for the underside (coordinator, 30 Nov): whole modules only, 5.0 mm or lower, no connector, 1 A or less, nothing that needs a heatsink; Yb 0 to 43.9; outside the two rail bands; not under through-hole tails, screw posts, rests or within 6 mm of the short ends. The only modules that qualify are `b08_mcu`, `b04_shared` and `b07_aon` (1,599 mm2). Their 13 test / SWD pads need a top-side relay strip (76 mm2 reserved).

| | mm2 |
|---|---|
| Board 174 x 66.5 | 11,571 |
| Top-side module boxes after the UI split, less the three underside modules | 10,887 |
| Edge connectors with their set-back strips | 1,562 |
| Top-side relay pads | 76 |
| **Top side needed before any bus, screw or edge margin** | **12,525 = 108 %** |
| Same sum with every box shrunk to courtyards x 1.5 (the 19.1 budget) | 11,627 = 100.5 % |

So B fails even with every top module redrawn to the tightest box rule 19.1 allows and with no bus corridors at all. With the measured bus area of arrangement C (1,734 mm2 routed + about 1,300 mm2 not routed) and 8 screws, B is short by about 4,300 mm2 [calc]. To make B work about 4,300 mm2 more would have to go under the board, i.e. parts that carry more than 1 A or need the pedestal. `layout_B.json` is arrangement C cut at Yb 66.5, kept only so the drawing shows what hangs over; it is not a packing.

## 4. Options C and A at 174 x 90

### 4.1 Arrangement (layout_C.json; A has the same top side)

| Item | Position (Xb, Yb) |
|---|---|
| PV header | Xb 0.80 to 16.10 (bay R), PV+ pin at Xb 4.25 |
| Dock R header | Xb 16.80 to 23.70 (bay R) |
| Battery A header | Xb 27.90 to 39.00 (bay R / Pi SD-end stretch), + pin at Xb 31.35 |
| Pi harness header | Xb 46.05 to 71.25 (wanted 72 to 97: see weak points) |
| Spare 2, spare 1 headers | Xb 71.60 to 78.80, 79.10 to 86.30 (over the Pi stretch) |
| Starlink header | Xb 150.20 to 160.40 (bay L) |
| Dock L header | Xb 165.40 to 172.30 (bay L) |
| PV protection | Xb 0.8 to 15.2, Yb 28.4 to 43.2, inputs facing the PV header |
| Port 1 | Xb 5.1 to 27.7, Yb 50.0 to 79.4, output down a 6.6 mm corridor (Xb 17.5 to 24.1) to dock R |
| Hub | Xb 27.7 to 58.3, Yb 25.2 to 67.1, turned so the fuse column (F301, Xb 31.4, Yb 35.3) is 0.55 mm behind the battery + pin |
| Pi buck (`b10_pi_b`) | Xb 64.8 to 124.6, Yb 17.6 to 38.0, 5 V end over the header's +5 V pin |
| Charger (`b01_charger_a`) | Xb 62.9 to 128.5, Yb 42.0 to 86.0, output end at the hub |
| Port 2 | Xb 150.6 to 173.2, Yb 25.2 to 54.6, directly behind dock L |
| Starlink switch, spare switches | Xb 132.4 to 149.2 / 149.9, Yb 42.3 to 69.1 / 17.4 to 38.4 |
| Coin cell | Xb 98.9 to 129.0, Yb 0.75 to 17.0; slides out toward Xb 129 to 149 (pads only there) |
| Button header, env header, service USB-C, humidity sensor | left end: Xb 150.6 to 173.3, Yb 55 to 86; sensor on the left edge at Yb 83.5 |
| Under the board | MCU Xb 98.0 to 132.6, Yb 0.75 to 25.3; always-on 3.3 V Xb 47.0 to 85.6, Yb 22.0 to 34.1; port references Xb 86.0 to 124.3, Yb 29.0 to 36.4 |
| Screws (M3) | H1 (42.78, 8.0), H2 (92.6, 9.0), H3 (146.5, 12.0), H4 (12.0, 82.9), H5 (55.4, 70.6), H6 (134.9, 78.0), H7 (160.0, 85.9), H8 (12.0, 46.7); furthest board point 44.8 mm |
| Rests (4 mm) | R1 (8.4, 26.7) PV; R2 (22.0, 27.0) dock R + battery; R3 (58.0, 19.8) Pi harness; R4 (79.0, 15.3) spares; R5 (162.9, 22.5) Starlink + dock L; R6 (93.5, 45.5) pedestal middle |
| Pedestal (9.0 mm) | Xb 72.0 to 115.0, Yb 21.5 to 76.1: charger contact zone and Pi buck; the boost stage is missing from it |
| Parts over 9.0 mm | PV / dock R / battery / dock L headers 10.0 mm at Yb 13.9 (Xb 8.5, 20.3, 33.5, 168.9); fuse 15.0 mm (31.4, 35.3); charger polymers 12.0 mm: C104 to C107 at Yb 81.0 (Xb 113.9, 104.9, 95.9, 86.9), C101 to C103 at Xb 123.5 (Yb 71.5, 62.5, 53.5). None under a lid boss, none in the pedestal |

### 4.2 Bus corridors that exist (all on the top layer, 1 oz, widths from `calcs/trace_widths.md`)

| Bus | Need mm | Narrowest mm | Length mm | Drop / loss at design current [calc] | Rectangles (Xb, Yb) |
|---|---|---|---|---|---|
| PV header to PV protection, + | 3.1 | 4.6 | 3.8 | 4 mV | 0.8..5.4, 24.65..28.4 |
| PV header to PV protection, - | 3.1 | 3.1 | 8.3 | 10 mV | 5.9..14.2, 24.65..27.75 |
| PV_POS, protection to charger | 3.1 | 3.1 | 211 | 245 mV, 1.8 W | up the right edge 0.8..3.9, along the top edge Yb 86.4..89.5, down at Xb 128.5..131.6 |
| VBAT_SYS, charger to hub | 3.5 | 4.6 | 15 | 17 mV | 58.3..62.9, 44.4..59.6 |
| Battery header to fuse | 2.9 | 2.9 | 0.6 | 1 mV | 29.9..32.8, 24.65..25.2 |
| BAT_BANK, hub to port 1 | 6.1 | 6.1 | 31 | 30 mV | 28.3..34.4, 67.1..85.9 then 22.0..34.4, 79.8..85.9 |
| Port 1 to dock R | 6.1 | 6.6 | 25 | 25 mV | 17.5..24.1, 24.65..50.0 |
| Port 2 to dock L | 6.1 | 6.1 | 0.6 | 1 mV | 165.8..171.9, 24.65..25.2 |
| VLOAD, hub to Starlink switch | 3.2 | 3.2 | 136 | 156 mV, 1.2 W | trunk 44.4..51.3, 18.0..25.2 (6.9 wide, shared), Yb 21.6..24.8, up at Xb 58.8..62.0, band Yb 38.8..42.0 to Xb 149.2 |
| VLOAD, hub to Pi buck | 0.8 | 0.8 | 87 | 145 mV, 0.4 W | same trunk, Yb 20.7..21.5, up at Xb 62.0..62.8, band Yb 37.95..38.75 |
| +5V_PI, buck to Pi header | 1.8 | 1.8 | 14 | 20 mV | 62.95..64.75, 17.55..32.0 |

Ground returns are assumed in the layer-2 plane and top pours; no rectangle is reserved for them. No bus is on an inner layer.

### 4.3 Distances asked for

- MCU crystal Y801 (under the board) to the nearest switch-node part (L1001, top side): 25.0 mm in plan. MCU ADC supply pin 59: 23.5 mm (U1001). Port ADC U465: 11.3 mm. INA228: 15.9 mm from charger FET Q104 (it must stay in the hub).
- Humidity sensor: on the left short edge, 57.8 mm from the charger FETs, 36.3 mm from the nearest hot part (Starlink switch FET Q1202), 38.1 mm from the nearest routed bus.
- 52 V: PV header courtyard to dock R header courtyard 0.7 mm (pins 7.6 mm apart: PV_NEG to PORT+); PV+ pin to the nearest battery pin 27 mm; PV riser to port 1's wing-NTC header J402 1.2 mm; PV copper to the Pi header 29.9 mm. The 0.5 mm PV clearance rule is met everywhere; "not next to low-voltage connectors" is NOT met at dock R and at J402.
- Charger FET group centre (Xb 93.7, Yb 67.0): 100 mm from the Pi processor post at (62.5, -27.5). The FETs span Xb 74 to 113 (wanted 90 to 118).
- Panel button header J1701: 40 mm from where its lead starts (195, 54). Env sensor lead entry is still not stated (CRITIC H6).

### 4.4 Why 90 mm is not enough [calc]

- Free area at 174 x 90 after what is placed and routed: 3,226 mm2, in pockets no larger than about 23 x 18 mm.
- Still to place: boost 1,748 + AudioMoth port 445 = 2,193 mm2. Still to route: BAT_BANK to port 2 (about 140 mm x 6.1), VLOAD to the spares (about 90 x 2.9), SL_VIN, SL_OUT, two spare outputs: about 1,300 mm2. Together about 3,500 mm2: more than the free area even if it were one piece. A adds the three underside modules, 1,599 mm2.
- Depth at 100 % use of the board: C about 92 mm, A about 101 mm. This arrangement style reaches about 80 %, which would mean roughly 105 mm for C and 115 mm for A. I did not find a complete packing at any depth I would defend, so these are estimates, not results.
- The middle column alone uses the full 90 mm with nothing spare: Pi header 17.55 + Pi buck 20.35 + two VLOAD bands 0.8 + 3.2 + charger 43.95 + PV band 3.1 + edge 0.5 = 89.45, plus 0.55 of gaps. The spares feed (2.9) and the port-2 bank bus (6.1) would need 9 mm more there.

### 4.5 Weak points of the arrangement, as packed

1. Power does not flow one way (CRITIC H3 not closed). PV and battery both enter in bay R, the hub must sit at the battery header (fuse first), and the charger module has its input and output 65 mm apart. Result: PV_POS runs 211 mm round the board edge to the charger's far end (1.8 W at 7.3 A) and the loads are fed back past the charger.
2. Boost not placed; Starlink switch and spare switches are placed but their feeds / outputs are not routed (spares sit 55 mm from their headers).
3. Pi header at Xb 46 to 71, not 72 to 97, so its +5 V pin sits under the buck's 5 V end.
4. Hot blocks are contiguous (charger over the Pi buck); the always-on buck and port references are under that zone on the other side of the board.
5. Service USB-C faces Xb 132 to 150 with about 17 mm of clear board in front of it; the plug length is not in any repo file (CRITIC M1 open).
6. Coin cell slides out over the relay pads and screw H3 (heights 0 and a screw head); the room at holder height is not proven.
7. Screw H8 at (12.0, 46.7) sits 3.5 mm from the PV block (52 V) and 5.3 mm from PV_POS.
8. Zero spare in the middle column: any courtyard growth after the module rebuild breaks it.

## 5. Recommendation

Do not freeze a depth yet. Of the three, **C is the direction to keep** (two-sided, MCU / references / always-on 3.3 V under the board): it removes 1,599 mm2 from the top for no electrical cost, and the checker confirms those three modules fit the underside rules. But C does not pass at 76, nor at 90, until the five modules in section 6 are reshaped; A is always about 9 mm deeper than C; B is not reachable without putting power parts under the board.

## 6. What would make each option work

Reshape (edit the defs, rules unchanged):

| Module | Today | Problem | Target |
|---|---|---|---|
| `b03_hub` | 41.9 x 30.6, battery in and VLOAD out on the same side | it can only sit turned (41.9 deep), and the load bus leaves toward the battery | the straight-line form its own note mentions (about 57 long): battery in at one end, bank bus and VLOAD out at the other; 18 to 22 deep |
| `b01_charger` | 65.5 x 44.0 (a), 97 x 34 (b), input and output at opposite ends | forces a 65 mm return for PV or for the charger output | a variant with input and output at the same end (polymers and output link side by side), about 60 x 48 |
| `b12_boost` | 38.0 x 48.4 or 68.2 x 25.6 | fits neither the 41.5 mm bay L column beside a port block nor under the charger | about 40 x 30 by filling the empty corner (fill 51 % today, 78 % then: above the 67 % budget, so it needs a 3 mm corridor beside it) or a 19 x 75 strip |
| `b04_port` (x2) | 29.4 x 22.6 | too wide to stand beside the PV block behind bay R, too tall to lie under the charger | about 37 x 15 (power row over one logic row) |
| `b10_pi` | 59.8 x 20.4 (b) | fine as is; the 5 V port at one end fixes the Pi header position | 5 V port in the middle of the long side |

Savings if every top module is brought to courtyards x 1.5: 1,160 mm2 = 6.7 mm of depth [calc].

Ask the enclosure side:

1. The root cause: bring the PV wires and the battery leads into different bays (PV into bay L, or battery A into the Pi stretch at Xb 60 to 98). Then PV header, protection, charger, hub, loads can run one way and the 211 mm PV run and the turned hub disappear.
2. Bay R is 29.5 mm (39 with the SD-end stretch) for 33.3 mm of headers; 6 mm more would give a corner screw and room to keep 52 V away from dock R.
3. Move or drop the lid boss at Xb 44.5 to 53.5: it is the reason the charger cannot sit at the top edge above bay R.
4. State the env sensor lead entry, the USB-C plug room, and the clear height over the coin cell's slide-out path.

Rule changes that would help, for the coordinator to decide: allow the Starlink switch and the spare switches under the board (2.5 mm tall, but 7.5 A and 6.8 A): 819 mm2; allow buses on the bottom layer under top-side modules: about 1,700 mm2 of top area at 90 mm.

## 7. Open problems

- No complete packing exists yet for any option; C at 90 is 2 modules and 6 buses short.
- Modules need one rebuild against today's intent files and `state/footprints.json` before sizes are trusted to 0.5 mm.
- The 6.8 A feed to the spare switches has no row in `calcs/trace_widths.md` (the module says 1.1 mm, which is the 3.4 A row); 2.9 mm (the 7 A row) is used here.
- Limits in the checker that are mine, not from a file: rest within 12 mm of each connector and of the pedestal centre, lead header within 40 mm of its lead start, USB-C shell legs counted as through-hole.
- No critic subagent has looked at these layouts.
