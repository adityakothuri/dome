# Packing the modules onto the board, second round: arrangements P and Q (30 Nov 2026)

Checked by `scripts/floorplan_pack.py` (exit status 1 today). Layouts: `state/placement/layout_P.json`, `layout_Q.json`. Drawings: `out/floorplan_P.svg`, `out/floorplan_Q.svg` (seen from the part side, Xb 0 at the right). Modules: `state/placement/README.md`. [calc] = my arithmetic. Nothing here is a placement; Gate 1 is not signed. The first round's layouts A, B, C are kept as history and marked `superseded` (they were drawn with estimated courtyards and no longer check).

Enclosure answers of 30 Nov folded in: P is possible (battery leads and NTC pair at Xb 84 to 98); lid bosses may move if 100 to 130 mm apart; depth limit 92; no env sensor socket; no wall opening for the USB-C; the coin cell may not leave past the top edge; Pi post 17 x 17 at Xb 62.5, Yb -27.5.

## 1. Result

**No depth up to 92 passes every check, for either arrangement.** P at 174 x 92 holds every module and every bus and fails three checks: screws (reach), the service USB-C (through-hole pads at a short end) and the AudioMoth lead distance. Q was only carried far enough to compare; it is a partial packing.

| | P: battery in the middle | Q: battery, PV and dock R in bay R |
|---|---|---|
| Board | 174 x 92.0 | 174 x 92.0 |
| Modules placed | 26 of 26 | 19 of 26 (see 5) |
| Top boxes | 13,094 mm2 = 81.8 % | 11,495 mm2 = 71.8 % with seven modules missing |
| Top boxes + top buses | 85.0 % | 73.5 % |
| Under the board | `b08_mcu` 2.2 mm, `b07_aon` 4.5 mm, `b04_shared` 1.4 mm; 1,568 mm2 | not placed |
| Checks that pass | modules, depth, inside, overlap, stretch, screws (the two that exist), rests, pedestal, bosses, access, under, corridors | depth, inside, overlap, stretch, rests, pedestal, bosses, access |
| Checks that fail | **reach** (104.4 mm, limit 45: only 2 screw sites exist), **ends** (USB-C J1801), **leads** (AudioMoth J1401 94 mm, limit 40) | modules, reach, ends, corridors, leads |
| PV header to charger | 3.4 + 5.3 + 1.3 mm | same |
| Charger to hub (VBAT_SYS, 8 A) | 59.7 mm top, 67 mV, 0.54 W | 0.8 mm (the output link stands on the hub's charger node) |
| Hub to port 1 (bank, 12 A trip level) | 119.4 mm BOTTOM layer, 115 mV, 1.39 W (at 7 A: 67 mV, 0.47 W [calc]) | not routed; port 1 stands 105 mm from dock R |
| Hub to port 2 | 68.2 mm BOTTOM layer, 66 mV, 0.79 W | not routed |
| Hub to Starlink switch (7.5 A) | 26.6 mm, 31 mV, 0.23 W | 18.9 mm, 22 mV, 0.16 W |
| Switch to boost (7.5 A) | 40.1 mm, 46 mV, 0.35 W | 34.8 mm, 40 mV, 0.30 W |
| Hub to Pi regulator (2.7 A) | 164 mm inner layer 2, 100 mV, 0.27 W | 24.2 mm inner, 15 mV, 0.04 W |
| Pi regulator to Pi header (5 A) | 0.2 mm | 33.4 mm top, 46 mV, 0.23 W |
| One-sided possible | no: the three low modules add 1,568 mm2, top boxes alone would be 91.6 % [calc] | no, same sum |

Drops and losses are at the design currents of `calcs/trace_widths.md`, 1 oz, 20 C, as the checker prints them.

## 2. What changed in the modules (task items 1 and 2)

Rebuilt from `state/footprints.json` (KiCad courtyards) and today's parts. The courtyard sum of the circuit modules rose from 7,464 to 8,224 mm2 (+10 %) [calc]. `scripts/cluster_check.py` passes (26 modules, 571 parts, 0 overlaps).

| Module | Box mm | mm2 | Fill | Change |
|---|---|---|---|---|
| `b01_charger_a` | 67.5 x 52.5 | 3,544 | 67 % | through-flow variant kept: PV in on the W end, battery out at the E / S corner |
| `b01_charger_b` | 77.2 x 46.0 | 3,551 | 67 % | NEW: PV in and battery out both on the S side, at its two corners (also an E exit at the output link). Replaces the 97 x 34 line variant |
| `b02_pv` | 15.3 x 16.7 | 256 | 68 % | gaps opened to the budget; PV parts 0.5 mm or more apart |
| `b03_hub` | 62.6 x 19.0 | 1,190 | 61 % | straight line: battery in at the W end (or from below, a free 3.4 mm strip), VLOAD out at the E end (or N at the last FET). The bank node is electrically between Q302 and the shunt, so BAT_BANK leaves N at 58 % of the length and VBAT_SYS lands at 74 % |
| `b04_port` (x2) | 32.65 x 18.4 | 601 | 65 % | power row over the logic parts. 37 x 15 is not reachable: the row is 32.6 x 6.7 and the Kelvin gap + amplifier need 6.6 below it; shallowest about 40 x 15.2 |
| `b04_shared` | 26.4 x 8.6 | 227 | 64 % | two rows (underside) |
| `b07_aon` | 25.3 x 16.8 | 425 | 67 % | closed up (underside) |
| `b08_mcu` | 36.3 x 25.2 | 916 | 43 % | overlaps from the larger crystal and flash courtyards removed; left loose on purpose (fan-out) |
| `b10_pi_a` | 32.5 x 26.6 | 865 | 66 % | 5 V port in the middle of the long S side (at 14.4 of 32.5 mm) |
| `b10_pi_b` | 61.0 x 16.3 | 995 | 58 % | line; 5 V port on the S side at the output end |
| `b12_boost_a` | 56.0 x 29.4 | 1,648 | 66 % | folded. 40 x 30 would be 91 % full with real courtyards (courtyard sum 1,088 mm2); closes to about 54 x 27 (75 %) only with a 3 mm corridor along two sides |
| `b12_boost_b` | 83.4 x 20.5 | 1,713 | 64 % | narrow strip |
| `b12_switch` | 26.3 x 14.5 | 381 | 65 % | was 55 % |
| `b13_spares` | 34.8 x 12.9 | 448 | 65 % | two channels side by side (was stacked, 79 %) |
| `ui_audiomoth` | 30.5 x 12.9 | 393 | 66 % | was 52 % |
| `ui_button` | 12.0 x 14.3 | 171 | 67 % | was 77 % |
| `ui_coin` | 23.4 x 17.5 | 410 | one part | BAT-HLD-001 clip; a 20 x 20 mm bare path on its open side |
| `ui_env` | 9.6 x 23.2 | 223 | 66 % | column; NO LEAD in the enclosure |
| `ui_usb` | 19.2 x 17.6 | 339 | 64 % | mating face on the module's N edge |
| connector groups | PV 14.8, battery 10.3, dock 6.4 wide, 25.25 deep from the edge; Pi 26.2 x 18.17; Starlink 11.2 x 20.67; spare 8.2 x 13.67 | | | KiCad courtyards; mating face 0.5 mm inside the front line |

Sizes still estimated (flag in README section 7): PTS526 land, 10TPB150ML land (a KiCad 7343 footprint chosen), load pad pairs, JP1201 three-pad link, J1802 pads, F201 body. The clip's open side is taken as across the tab axis.

## 3. Arrangement P at 174 x 92 (layout_P.json)

Power order along the board, right to left: PV header, PV protection, charger above them, hub over the battery header, loads at the left.

### 3.1 Positions

| Item | Position (Xb, Yb) |
|---|---|
| PV header | Xb 4.30 to 19.11 (first pad at Xb 6.0); PV + pin Xb 7.5, PV - pin Xb 15.9 |
| Dock R header | Xb 24.22 to 30.62 |
| Spare 1 header | Xb 39.10 to 47.26 |
| Pi harness header | Xb 50.30 to 76.46; + 5 V pins at Xb 69.4, under the regulator's 5 V port |
| Spare 2 header | Xb 76.76 to 84.92 |
| Battery A header | Xb 87.71 to 97.97 (window 84 to 98); + pin Xb 90.7 |
| Starlink header | Xb 145.60 to 156.76 |
| Dock L header | Xb 163.30 to 169.70 (last pad at Xb 168.0) |
| PV protection | Xb 5.7 to 22.4, Yb 28.7 to 44.0, inputs down |
| Port 1 | Xb 22.5 to 55.1, Yb 25.5 to 43.9, power row along the connector strip, TVS exit on the dock R pin |
| Pi regulator (`b10_pi_a`) | Xb 55.2 to 87.7, Yb 18.4 to 45.1 |
| Hub | Xb 88.8 to 151.4, Yb 25.5 to 44.5; fuse end at the right over the battery + pin |
| Charger (`b01_charger_b`) | Xb 4.3 to 81.5, Yb 45.25 to 91.25; polymers C104 to C107 along the top edge, C101 to C103 in the right column |
| Boost (`b12_boost_a`) | Xb 81.7 to 137.7, Yb 61.85 to 91.25; input at the left, 12 mm capacitors at the right |
| AudioMoth port, spares | Xb 81.7 to 112.2 and 112.4 to 147.2, Yb 48.7 to 61.6 (strip under the boost) |
| Starlink switch | Xb 141.1 to 155.6, Yb 62.0 to 88.3, standing |
| Port 2 | Xb 151.45 to 169.85, Yb 25.5 to 58.15, standing over dock L |
| Panel button header | Xb 158.95 to 173.25, Yb 58.7 to 70.7 |
| Service USB-C | Xb 155.65 to 173.25, Yb 71.0 to 90.2, mating face on the left short edge |
| Env port (no lead) | Xb 98.3 to 107.9, Yb 0.75 to 23.95 |
| Coin cell clip | Xb 127.9 to 145.4, Yb 0.75 to 24.15; the cell slides along the lower edge toward Xb 108 over bare relay pads (Xb 107.9 to 127.9, Yb 2.45 to 22.45) |
| Humidity sensor | right short edge, Xb 0.8 to 2.8, Yb 87.6 to 91.2 |
| Under the board | MCU Xb 98.0 to 123.3, Yb 0.75 to 37.05; port references Xb 123.3 to 131.9, Yb 0.75 to 27.15; always-on 3.3 V Xb 62.4 to 87.7, Yb 24.5 to 41.3 |
| Screws (M3) that fit | H1 (35.16, 8.0), H2 (160.03, 8.0). No other free 6.5 mm circle exists |
| Rests (4 mm) | R1 (11.7, 27.6) PV; R2 (28.0, 27.6) dock R; R3 (43.2, 16.2) spare 1; R4 (58.0, 20.6) Pi harness; R5 (81.8, 16.2) spare 2; R6 (92.5, 27.6) battery; R7 (153.6, 25.4) Starlink; R8 (166.5, 27.6) dock L; R9 (48.5, 59.6) and R10 (121.9, 81.6) under the two pedestals |
| Pedestals (9.0 mm) | A: Xb 22.4 to 82.5, Yb 28.5 to 78.6 (charger FETs and inductor, Pi buck). B: Xb 110.3 to 133.6, Yb 77.9 to 91.25 (boost FETs and inductor) |
| Lid bosses, PROPOSED | Xb 8.05 to 17.05 and 138.0 to 147.0 (centres 129.95 mm apart). The enclosure's own 20.5 to 29.5 would stand on C104 / C105 (12 mm) |
| Parts over 9.0 mm | C103, C102, C101 at Xb 10.6, Yb 49.7 / 58.7 / 67.7; C104 to C107 at Yb 85.0, Xb 21.5 / 30.5 / 39.5 / 48.4; C1235, C1234 at Yb 85.0, Xb 86.2 / 95.1 (all 12.0 mm); fuse 15.0 mm at (98.9, 40.9); Mini-Fit headers 10.0 mm at Yb 14.1, Xb 11.7 / 27.4 / 92.8 / 166.5. None in a pedestal, none under a boss |

### 3.2 Buses

| Bus | Layer | Need mm | Length mm | Drop / loss | Where |
|---|---|---|---|---|---|
| PV + / PV - / PV_POS | top | 3.1 | 3.4 / 5.3 / 1.3 | 4 / 6 / 2 mV | pin to fuse straight; 2.2 mm jog for PV -; TVS node up into the charger's right column |
| VBAT_SYS | top | 3.5 | 59.7 | 67 mV, 0.54 W | charger's left corner, along the alley Yb 45.1 to 48.6 over the hub, down at Xb 133.6 to 137.1 |
| BATA | top | 2.9 | 0.2 | 0.3 mV | battery + pin under the hub's entry strip |
| BAT_BANK to port 1 | BOTTOM | 6.1 | 119.4 | 115 mV, 1.39 W | from the bank node (Xb 125.2, Yb 44.5), along Yb 48.6 to 54.7 under the strip and the charger's quiet side, down at Xb 49.0 to 55.1 under port 1's shunt end |
| BAT_BANK to port 2 | BOTTOM | 6.1 | 68.2 | 66 mV, 0.79 W | same lane to the left, up under port 2's shunt end |
| PORT1, PORT2 | top | 6.1 | 0.2 | | TVS exits on the dock pins |
| VLOAD to switch / spares | top | 3.2 / 2.9 | 26.6 / 17.2 | 31 / 20 mV | riser at the hub's load end (Xb 147.7 to 150.9), 3 mm jog over port 2 |
| SL_VIN | top | 3.2 | 40.1 | 46 mV, 0.35 W | over the top of the switch, down the 3.3 mm gap to the boost input |
| 5V_PI | top | 1.8 | 0.2 | | |
| VLOAD to Pi regulator | INNER 2 | 5.0 | 164 | 100 mV, 0.27 W | riser, Yb 75.2 to 80.2 under boost and charger, down at Xb 59.1 to 64.1 |
| SL_OUT | INNER 2 | 4.0 | 111.6 | 70 mV, 0.15 W | down at Xb 86 to 90, along Yb 22 to 26 to the Starlink header |
| SP2_OUT / SP1_OUT | INNER 2 | 6.0 | 103.8 / 183.5 | 67 / 118 mV | under boost and charger to the two parked headers |

Why the inner-layer runs are acceptable: `calcs/trace_widths.md` gives inner widths for exactly these four nets (5, 4, 6, 6 mm at 0.0152 mm copper) and says the 7 A and larger nets cannot go inside; `calcs/layer_count.md` assigns inner 2 to "low-current rails ... the load-bus feed to the Pi buck as a 5 mm shape". All four run over the unbroken inner-1 ground plane. They pass under the charger, the boost and the Pi buck; the ground plane lies between.

**The two bank-bus runs on the bottom layer are my reading, not a rule from a file.** `layer_count.md` gives the bottom layer "a second copy of the high-current shapes ... stitched to the top"; here the bottom carries the only copy, 6.1 mm wide (the 1 oz outer width), under SMT parts only. The first round listed this as a decision for the coordinator. Without it the bank bus has no path past the charger at 92 mm. The 10 mm stub at the bank node carries both ports on 6.1 mm (15 A needs 8.3).

### 3.3 Distances asked for

- Charger FET group centre (Xb 42.7, Yb 68.7): 98 mm from the Pi post. It is NOT in the Xb 90 to 118 the enclosure side asked for; the charger is at the PV end.
- MCU crystal (under the board): 32.7 mm from the nearest switch-node part, which is the always-on inductor L701, also under the board. MCU ADC supply pin 59: 20.8 mm. Port ADC U465: 43.3 mm. INA228: 40.9 mm.
- Humidity sensor: on the right short edge, 0.8 mm in; 24.9 mm from the nearest hot part (charger FET Q101); 42.8 mm from the nearest bus. The vent is at the other end of the box.
- 52 V: PV block courtyard to port 1's wing-NTC header J402: 0.1 mm. PV header courtyard to dock R header courtyard: 5.1 mm; PV - copper to dock R header: 3.9 mm. PV copper to the Pi header: 29.8 mm. The 0.5 mm copper clearance is met; "not next to a low-voltage connector" is NOT met at J402.
- Lead headers: button 27 mm from (195, 54); AudioMoth 94 mm from (195, 27); wing NTC R 15 mm and L 12 mm from their dock headers; pack-A NTC (J101, in the charger's corner) 40 mm from the battery header. Env header: no lead exists; it is parked in the pocket and costs 223 mm2.

### 3.4 The obstacles, exactly

1. **Screws.** With every module at courtyards x 1.5, only two 6.5 mm circles are free on the whole board: between dock R and spare 1, and between Starlink and dock L, both on the lower edge. Free area is not the problem (2,400 mm2 of the top is neither box nor bus [calc]); it is in slivers. Checked as a what-if, not as a pass: if screws may stand inside a module's box where no part courtyard is within 3.25 mm, ten screws fit (six of them in the charger, boost, hub and spares; 199 mm2 of routing room) and the furthest point is still 56.7 mm away, the top left corner, where USB-C, button and switch leave nothing.
2. **Service USB-C.** A right-angle receptacle needs an edge. The top edge is 1.4 mm from the wall, the lower edge is plug room for other things, so it stands on the left short edge, where through-hole pads are not wanted within 6 mm. The check fails on purpose: this is the part conflict the enclosure side named.
3. **AudioMoth header.** The left end has 21.8 mm between the hub's end and the edge; port 2 (over dock L), the button and the USB-C fill it. The AudioMoth block sits under the boost, 94 mm from the M8 entry.

Smallest changes that would clear them, none tested as a full packing:
- 7 mm more depth (99) for one screw lane across the board: over the limit.
- Dropping the env port and the spare outputs with their two headers: 223 + 448 + 224 mm2 [calc]; it opens the strip under the boost and two places on the lower edge. The right top corner would still need a screw inside the charger's box.
- Letting screw keep-outs use the modules' routing room, and one screw site at the top left (USB-C made vertical and moved inboard, which is a part change).
- Without the 6 mm short-end rule the PV header moves 3.5 mm to the right; that gives slack, not a pass.

### 3.5 Weak points of P as packed

1. The bank bus to port 1 is 119 mm long because the battery is in the middle and dock R at the right end: 0.47 W at 7 A, 1.39 W at the 12 A trip level.
2. Hot blocks are contiguous: the Pi buck stands directly under the charger's quiet side, the always-on buck is under the Pi buck on the other side of the board. Two pedestals are needed, 60 x 50 and 23 x 13 mm; the enclosure has one of 72 x 29.
3. No slack: 0.03 mm to the battery window, 0.02 mm between the port-reference module and the left rail band, 0.15 mm between the MCU and the fuse holder's tails, 0.05 mm gaps along the connector strip.
4. The MCU is under the pocket at Xb 98 to 123; the USB-C is at the top left, about 70 mm away, for a 90 ohm pair that should be short.
5. Spare outputs: 104 and 184 mm on the inner layer to headers that have no destination.
6. PV protection touches port 1's end where the wing-NTC header is (0.1 mm between courtyards).
7. The always-on module's two test pads are relayed 40 mm to the pad strip in the coin cell's path.
8. Fill 85 % with buses; the first round's arrangement style reached 79 %.

## 4. Recommendation

**P is the arrangement to keep**: one-way power flow (the first round's main defect is gone), every module and bus placed, the three low modules legally under the board. **It does not pass at 92 mm**, and 92 is the limit, so it cannot be frozen as it stands. The decision that unblocks it is not more depth but one of: screws inside the modules' routing room plus a vertical USB-C; or dropping the env port (no lead any more) and the spare outputs (no destination). Either needs the owner, not me.

Q is not better. It shortens charger to hub to nothing, but the hub then lies over the Pi stretch, so the Pi regulator stands 33 mm from its header and takes the pocket P uses for the coin cell and the MCU, and port 1 has no place behind dock R at all.

## 5. Arrangement Q (layout_Q.json): brief comparison, partial

Placed: PV header 4.30 to 19.11, dock R 19.61 to 26.01, battery A 30.11 to 40.37 (limit 42), spares 40.72 to 57.34, Pi header 57.64 to 83.80; PV protection and charger as in P; hub Xb 31.2 to 93.8, Yb 25.5 to 44.5 with its charger node under the charger's output link; Pi regulator Xb 94.1 to 126.6, Yb 20.3 to 46.9; switch in the strip under the boost; boost, port 2, button, USB-C as in P; port 1 parked at Xb 127 to 145, Yb 0.75 to 33.4. One screw site.

Not placed: AudioMoth port, spares, env port, coin cell (1,474 mm2 and the 350 mm2 cell path) and the three underside modules. Not routed: both bank runs, PORT1 (about 105 mm at 12 A under the hub, with the fuse holder and jumper tails in the way), VLOAD to the spares, SL_OUT, the spare outputs. The checker's FAIL lines for Q are for these reasons plus the same two screw-site and USB-C failures as P. I did not try to finish Q.

## 6. What to ask the enclosure side

1. Lid bosses at Xb 8.05 to 17.05 and 138.0 to 147.0 (P), instead of 20.5 to 29.5 and 144.5 to 153.5.
2. Two pedestals: Xb 22.4 to 82.5, Yb 28.5 to 78.6 and Xb 110.3 to 133.6, Yb 77.9 to 91.25; nothing taller than 9.0 mm is inside either.
3. Whether "no through-hole pad within 6 mm of a short end" still holds for the v3 shell. It comes from the earlier envelope (CAD_SYNC exchange 14).
4. Whether the board screws may be fewer or further apart than 45 mm, and where their posts can stand: today only (35.2, 8.0) and (160.0, 8.0).
5. The M8 AudioMoth lead reaching Xb 107, Yb 58 inside the box (94 mm), or the entry moved up the left wall.
6. A USB-C plug's room in bay L at Yb 71 to 90, or agreement to a vertical socket.
7. 20 x 20 mm at the lower edge, Xb 108 to 128, free at board level when the lid is off, for the coin cell.
8. Rest positions as listed in 3.1.
9. A few tenths on the battery window (0.03 mm of slack at Xb 98).

## 7. Checker limits that are my own figures, not rules from a file

- Rest within 12 mm of each edge connector and of each pedestal centre.
- Lead header within 40 mm of its lead's start. For the NTC pairs the "start" is taken as the dock or battery header they arrive with.
- Humidity sensor "at an edge" = courtyard within 1.75 mm of the outline.
- USB-C "at an edge" = courtyard within 0.75 mm of the outline; its shell legs counted as through-hole (from the first round).
- A bottom-layer bus may not pass under a power stage's contact zone, a through-hole footprint or a rest; that bottom-layer buses are allowed at all is my reading of `layer_count.md`.
- Coin cell path 20 mm long and 20 mm wide, bare pads allowed in it.
- Pad insets used for the short-end check (1.7 mm Mini-Fit, 3.3 mm Micro-Fit) are read from the KiCad library files, not from a repo file.
- More than one pedestal rectangle is accepted.
- A bus rectangle joins a port if the port is within 1.0 mm of it (first round).
- The what-if screw line is information only.

## 8. Open problems

- P fails reach, ends and leads at 92; no smaller depth was tried because 92 fails.
- Q is unfinished.
- Small parts poured into the modules by `Module.fill` and the new drawings have not been looked at by eye; no critic subagent has seen the modules or the layouts.
- The 15 A bank stub is 6.1 mm wide; the 6.8 A spares feed still has no row in `calcs/trace_widths.md` (2.9 mm used).
- Thermal effect of the charger over the Pi buck with the always-on buck underneath is not calculated.
- The generator scripts for the two layouts were throwaway files outside the repo; the layouts are the JSON files.
