# Packing the modules onto the board, third round: arrangements R3 and R3_min (30 Nov 2026)

Checked by `scripts/floorplan_pack.py` (exit status 1 today) and `scripts/cluster_check.py` (exit status 1 today). Layouts: `state/placement/layout_R3.json`, `layout_R3_min.json`. Drawings: `out/floorplan_R3.svg`, `out/floorplan_R3_min.svg` (seen from the part side, Xb 0 at the right), `out/modules/*.svg`. Modules: `state/placement/README.md`. [calc] = my arithmetic. Nothing here is a placement; Gate 1 is not signed. Layouts A, B, C, P, Q are marked `superseded` and kept as history.

Input: `state/CRITIC/2026-11-30_modules_and_layout_P.md` (2 critical, 9 high, 15 medium), CAD_SYNC exchanges 22 to 26, the coordinator's fixed inputs for this round (board 174 x 92, eight screws, vertical USB-C, 6 mm short-end rule withdrawn) and the enclosure side's note on lid blocks (any rectangle of 6 x 6 mm or more, 2.0 mm above the board, 1.0 mm pad, 3 mm from bosses and screw posts).

## 1. Result in one paragraph

**174 x 92 does not hold the modules once they are drawn from the real pads and not mirrored. Neither layout passes, and neither is complete.** The charger in its only possible handedness is 69.1 x 52.5 mm and the Pi regulator 29.5 x 34.9 mm; arrangement P only closed because both were mirrored and 6.5 and 8.3 mm shallower. R3 places 23 of 26 modules (port 1, the button header and the service USB-C have no place) with one overlap of 2.0 mm; R3_min (environment port and both spares dropped) places every remaining module with two overlaps (2.0 and 5.1 mm). **No bus corridor, return path or power chain is drawn in either layout**: with the boxes not closing, widths, lengths and losses would be invented. The corridors, returns and flow checks therefore FAIL as "missing", not as measured. Less than 174 x 92 is not possible; section 6 says what each failure needs.

## 2. The new checkers run on layout P and the second-round modules (before anything was changed)

This is the proof that the checks test what the critic said they did not. Output kept in the session scratchpad only (not in the repo); the lines below are copied from it.

`floorplan_pack.py` on `layout_P.json`: FAIL on modules (six MIRRORED: pv, port1, pi, hub, charger, port2 = critic C1), inside (L1201 body 0.92 mm, C1801 0.96 mm from the outline = L2), stretch (conn_pi / conn_spare2 0.30 mm apart), screws (six of the eight positions have no screw = H9), reach (104.4 mm), rests (R2, R7 in a rail band = L5), pedestal (J402 and J101 count 12.3 mm, JP1001 a jumper inside = H4), lid blocks (none), access (three relay strips in the coin cell's path = H5; humidity sensor 172 mm from the vent end = M7), under (inner-2 runs SL_OUT, SP1_OUT, SP2_OUT over the MCU and the always-on module = H1; TP1001 joint 0.42 mm from the always-on box = M9), ground (no star point; MCU 13.8 mm from the battery minus pin = H2), corridors (BAT_BANK rects carry 24.0 A on 6.1 mm, VLOAD riser shared = C2 / M4; bottom bus under U1302's pad = M4; five small lanes missing), returns (17 buses without a return = H2), flow (no chains), zones (pi / charger 0.2 mm, pi / aon through the board, charger / boost 0.2 mm = H6; PV-voltage pads 1.0 to 2.6 mm from low-voltage connectors = M12), leads (J1401 94 mm; J1402 has no entry = M10).

`cluster_check.py` on the second-round modules: 56 FAIL lines, among them C502 3.84 mm from INA228 pin 6 (4.84 centre to centre), C114 2.54 mm with the 1 uF nearer (H7), C1011 2.11 mm (H8), C1215 2.59 mm (M2), C1604 2.12 mm, C464 2.98, C468 4.67, "input loop CIN - RS - L is not a loop" and "core regulator loop is not a loop" (M1, M3), ports 4 to 16 mm from any pad of their net (M14). Of the critic's six decoupling examples C701 (3.06 centre to centre) passes the copper-to-copper measure at under 2.0 mm; the other five fail.

## 3. Checker changes

See the docstrings of both scripts for the full lists. Limits that are MY figures (no repo file gives them) are grouped in `floorplan_pack.py` under "MY figures" and printed in the check lines: MCU to star ground and battery minus 15 mm, hot blocks 3 mm apart, humidity sensor within 30 mm of the vent end and 25 mm from hot parts, PV-voltage pad to low-voltage connector pad 3 mm, plugs 1 mm apart, doubling back 15 mm, bus length 1.5 x port distance + 10, return 1.3 x bus + 10, ground island 25 mm2, quiet parts 10 mm from switch-node parts, lead headers 40 mm from the lead start (80 mm for the internal Pi-USB cable), rest or screw within 12 mm of each edge connector, 0.5 mm from an underside box to a solder joint; in `cluster_check.py` port to pad 3.0 mm, gate-path detour 4.0 mm, bootstrap hop 3.0 mm, Kelvin lane 0.8 mm wide and 2.0 mm from switch-node pads, test-pad distances 4 to 5 mm.

**Decoupling measure.** Capacitor pad to pin pad, copper to copper, 2.0 mm. Centre to centre is printed with `-v` but cannot be the limit: an 0402 whose courtyard touches the RP2350's is 2.04 mm centre to centre. That reading is mine and needs the coordinator's agreement.

**Creepage.** `state/SPEC.md` has no figure; `requirements.json` asks for "IPC-2221 creepage for 60 V coated" without a number. It is UNSET. The 3 mm in the zones check is my working figure for "not beside".

## 4. Modules (all redrawn or rebuilt with pads; none mirrored)

| Module | Box mm | Change against the second round | Checker |
|---|---|---|---|
| `b01_charger_a` | 69.1 x 52.5 | Redrawn from pads (C1, H7). Gate resistors at the gate pads (detours 1.4 / 2.9 / 0.7 / 1.6 mm against 7 to 11 before); R129 / R130 at pins 26 / 20, 1.6 to 1.9 mm, capacitors 1.8 mm beyond; VAC 100 nF 0.52 mm, 1 uF 0.59 mm; C115 and C129 at their pins; TP102 / TP103 and the snubbers on the S side of the FET pairs; Kelvin lanes 37.9 and 40.9 mm round the outside, no foreign pad in them, 2 mm or more from SW pads; lid blocks 12.8 x 6.1 (Q101 + Q102) and 11.5 x 6.1 (Q103 + Q104). Loops through the pads: buck 100 nF 44 mm2, through one 4.7 uF 58; boost 28 / 35. ONE handedness: buck half W of the inductor with the IC S of it | PASS |
| `b10_pi_a` | 29.5 x 34.9 | Redrawn from the TPS56837 footprint (H8): C1010 across VIN / PGND on the N edge (0.41 mm), bootstrap resistor at the BOOT pin on the S edge (1.3 mm) and its capacitor 0.9 mm on, inductor S with pad 1 under the SW pin, analogue island W only; VCAP capacitor moved to pin 1. ONE handedness: VLOAD in N, 5 V out S | FAIL: VLOAD port 3.2 mm from a VLOAD pad (my 3.0) |
| `b12_boost_a` | 56.0 x 29.4 | CSP / CSN capacitor and CVOUT re-seated at pins 1 to 3; QL gate resistor at the gate (detour 2.1 mm); lid block 6.2 x 11.3; input loop now a real loop, 93 mm2; switching loop 30 mm2 | FAIL: QH gate resistor is 5.3 mm from the gate (detour 4.4, limit 4.0): no free place at the gate |
| `b08_mcu` | 36.3 x 25.2 | Core regulator as Figure 4 of the hardware guide (M3): C801 against the chip at pin 64, C802 beyond it, L801 along the edge with pad 2 over pin 63, R801 / C803 in the column to the right. Loop 1.8 mm2 | PASS |
| `b03_hub` | 62.6 x 21.1 | C502 at INA228 pin 6; TP304 / TP306 at Q301's gate and source pads (M14). Box 2.1 mm deeper | FAIL: VBAT_SYS port 4.1 mm from a pad |
| `b13_spares` | 34.8 x 12.9 | Second VLOAD entry stated for channel 2 (M14); nothing moved | PASS |
| `b04_shared`, `ui_env` | 26.4 x 8.6, 9.5 x 23.2 | C464, C468, C1604 re-seated pad to pin | PASS |
| `ui_usb` | 19.2 x 17.6 | J1801 = vertical USB-C, 9 x 7.5 mm, 6.8 tall (`connectors.md` slot 8.2). **PART CHANGE against the netlist** (the intent has the right-angle HRO part); its pad table is NOT FOUND, pads are a stand-in | PASS |
| `b02_pv`, `conn_spare` | unchanged | | FAIL: GND port 5.0 / 3.3 mm from a ground pad |
| all others | unchanged boxes | pads added, power ports set on the box edge at the nearest pad of their net | PASS |
| `b01_charger_b`, `b10_pi_b`, `b12_boost_b` | WITHDRAWN | | |

No module needed a second handedness: for the charger and the Pi buck the other handedness would be a mirror image, which does not exist; the same module turned 180 degrees is what the board uses. Modules mirrored in P and now used unmirrored: pv, port, pi, hub, charger.

The lid blocks are far smaller than the 15 x 20 mm (300 mm2) that `state/calcs/thermal.md` section 5 assumes: 78, 70 and 70 mm2. Its junction figures need a re-run before any heat requirement is called met.

## 5. Arrangements R3 and R3_min

Power order right to left as in P: PV header and protection, charger above (turned 180: PV half toward Xb 0, IC side on the top edge, polymers toward the lower edge), hub over the battery header with its load end at the left, loads toward bay L.

### 5.1 Check results

| Check | R3 (everything) | R3_min (no env port, no spares) |
|---|---|---|
| modules | FAIL: port 1, button header, USB-C unplaced | PASS, 22 modules |
| depth, inside, stretch, bosses, access, under, ground, pedestal, lid blocks | PASS | PASS |
| overlap | FAIL: charger / pv 16.7 x 2.0 mm | FAIL: charger / pv 2.0 mm; charger / port1 32.6 x 5.1 mm |
| screws | FAIL: H7 (60, 88.5) lands on J101, TP111, C128 of the charger, 2.4 mm inside | same |
| reach | FAIL: (Xb 98, Yb 24) is 64.3 mm from a screw, limit 45 | same |
| rests | PASS, 8 | PASS, 6 |
| corridors, returns, flow | FAIL: nothing drawn | FAIL: nothing drawn |
| zones | FAIL: always-on C703 (AON_VIN) 0.8 mm in plan from the Pi header's joints; PV fuse F201 1.0 mm from dock R | same, plus always-on R707 0.1 mm from the button header |
| leads | FAIL: J1401 40.06 mm (limit 40); J101 73 mm | same, plus J1701 128 mm |
| top fill (boxes, no buses) | 77.2 % with three modules missing; 84.2 % with them [calc] | 78.6 % |

### 5.2 Positions for the enclosure side (both layouts unless noted)

- Connector spans (Xb): PV 4.30 to 19.11; dock R 21.00 to 27.40; battery A 87.71 to 97.97; Starlink 145.60 to 156.76; dock L 163.50 to 169.90. R3: spare 1 39.10 to 47.26, Pi harness 48.30 to 74.46, spare 2 75.50 to 83.66. R3_min: Pi harness 57.30 to 83.46.
- Screws (moved ones): H2 (160.25, 8.0) moved 0.25; H4 (170.5, 28.5) moved 1.5; H6 (170.75, 88.5) moved 0.25; H7 (59.0, 88.25) moved 1.0 and STILL on parts. Unmoved: (35.2, 8.0), (3.5, 30), (3.5, 88.5), (104.5, 88.5).
- Rests (4 mm): (11.7, 27.6), (15.2, 27.6), (98.8, 27.6), (160.2, 23.0), (163.7, 27.6), (73.4, 20.5); R3 also (43.2, 16.0), (79.6, 16.0).- Pedestals (9.0 mm clear, inductors only): Xb 40.1 to 55.1, Yb 55.4 to 69.2 (L101); Xb 115.9 to 130.9, Yb 61.5 to 75.3 (L1201). No header, jumper or part over 9 mm in either.
- Lid blocks (2.0 mm above the board, nothing over 1.2 mm under them): Xb 26.51 to 39.26, Yb 58.24 to 64.34; Xb 57.13 to 68.58, Yb 58.24 to 64.34; Xb 131.94 to 138.09, Yb 62.30 to 73.61.
- Lid bosses: the enclosure's pair fits (Xb 8.0 to 17.0 and 138.0 to 147.0 on the generator's 0.5 mm grid; 8.05 to 17.05 was not re-tested to the last 0.05).
- Star ground: (90.7, 21.1), at the battery minus pin. MCU package 15.8 mm from the pin, 17.3 mm from the star point.
- Parts counting over 5 mm: 12.0 mm cans C101 to C103 at Xb 12.9, Yb 43.2 / 52.2 / 61.1; C104 to C107 at Yb 45.0, Xb 23.8 / 32.8 / 41.8 / 50.7; C1234 / C1235 at (153.9, 68.1) / (162.9, 68.1); fuse 15.0 at (86.6, 31.3); Mini-Fit 10.0 at Yb 14.1; Micro-Fit 8.8; jumper headers 8.6 at (101.8, 70.7) and (135.7, 44.8); 7.0 mm cans C127 / C137 at (59.6 / 68.4, 45.5), C128 / C138 at (62.5 / 71.3, 81.5), C1213 at (117.1, 84.2); inductors 6.5 at (47.6, 62.3) and (123.4, 68.4); top-entry GH headers (count 12.3 with plug and wire): J101 (54.7, 88.0), J432 (142.9, 28.8), J1401 (167.8, 56.5), J1402 (152.3, 56.5), R3: J1601 (102.9, 20.6), R3_min: J402 (28.0, 28.8), J1701 (69.0, 31.5).
- Lead headers: AudioMoth J1401 at (167.8, 56.5), 40 mm from (195, 27); wing L NTC 24 mm; pack-A NTC J101 73 mm from the battery header; button (R3_min only) 128 mm from (195, 54).
- Under the board: MCU Xb 100.0 to 125.2, Yb 0.8 to 37.1 (2.2 mm); always-on 3.3 V Xb 48.0 to 73.3, Yb 18.2 to 35.0 (4.5 mm); port references Xb 73.4 to 99.8, Yb 35.0 to 43.6 (1.4 mm). Relay pad strips on top at Xb 79.5 to 96, Yb 82.2 to 91.2.
- Coin cell: clip Xb 128.0 to 145.5, path Xb 108 to 128, Yb 2.5 to 22.5, nothing of any net in it. Humidity sensor at (172.0, 45.4) on the left edge, 33.6 mm from the nearest hot part.
- Charger FET group centre (47.9, 61.3), 90 mm from the Pi post.

### 5.3 Buses

NOT DRAWN. The table of layer, width, length, current, loss and return asked for does not exist for R3. What is already known without drawing: the Pi regulator stands over the hub, so +5V_PI (5 A) has to cross the hub to reach its header and VLOAD comes back about 40 mm from the hub's load end: critic H3 is NOT cured for the Pi rail. Port 1's bank feed would again be about 100 mm.

## 6. What still fails and the smallest change that would clear it

1. **Port 1 and the PV block under the charger.** The strip between the connector row (Yb 25.25) and the charger (Yb 38.75) is 13.25 mm; the PV block needs 15.3, port 1 18.4. Smallest: charger 47.2 mm deep or less (now 52.5), or port 1 redrawn 13 mm deep (the second round found about 40 x 15.2 the shallowest), or 5.2 mm more depth (97.2: over the limit). Dropping the env port and the spares frees the strip but not the depth.
2. **Button header and USB-C (R3).** No free place at the left end. Dropping the spares and the env port gives the USB-C a place on the lower edge; the button header then stands 128 mm from its lead.
3. **Pi regulator.** 34.9 mm deep; over its header it would need the charger 38.6 mm deep [calc: 91.25 - 18.17 - 34.9 - 0.2]. A wide, shallow redraw (about 40 x 25, chain beside the inductor) was not done.
4. **Screw H7 (60, 88.5).** Stands in the charger's quiet side. No free 6.5 mm circle within 5 mm. Needs the charger def to reserve it, or the screw moved about 12 mm.
5. **Screw reach.** With the shell's eight screws the lower middle (Xb 98, Yb 24) is 64 mm from a screw, whatever the packing. Needs a ninth screw near Xb 98 or a decision on the 45 mm rule.
6. **Pack-A NTC header J101** is in the charger module and ends on the top edge, 73 mm from the battery header. Smallest: move J101 into the hub module (module change only).
7. **PV voltage beside low-voltage connectors.** PV fuse 1.0 mm from dock R's pads; always-on input parts under the Pi header's joints. Needs the creepage figure set, then 2 mm of spacing.
8. **Module FAIL lines** in section 4 (three ports, one gate resistor).
9. **Buses, returns, chains, small lanes**: all still to draw once the boxes close.

## 7. Against layout P, finding by finding (critic's numbering)

- C1 mirroring: checker fails on it; charger, Pi buck, hub, ports, pv used unmirrored. CURED in the files; the cost is items 1 to 3 above.
- C2 shared trunk: checker sums currents on shared copper and balances junctions. Not exercised in R3 (no buses).
- H1 inner layer under underside modules, through-hole pins: checked. Not exercised.
- H2 returns, star ground: return corridors required, bottom fill connectivity on a 1 mm grid, star point stated and MCU 15.8 / 17.3 mm from it. Returns not drawn.
- H3 doubling back: flow check exists. NOT CURED for the Pi rail; spares stand at their headers in R3.
- H4 headers under the pedestal: pedestals are the two inductors only. CURED.
- H5 coin cell path: nothing of any net in it. CURED.
- H6 thermal: lid blocks listed and checked; hot blocks 3 mm or more apart; nothing under the Pi buck. `thermal.md` not re-run: OPEN.
- H7, H8: CURED in the modules (section 4).
- H9 screws: the eight are in; H7 fails, reach fails.
- M1 loops from pads: done. M2: partly (QH gate resistor). M3: done. M4, M5: checks exist, not exercised. M6: Pi buck is 3 mm beside the charger, not under its quiet side. M7: humidity sensor at the vent end. M8: fuse and polymer life not looked at. M9: 0.5 mm margin to solder joints checked and met. M10: J1402 has a lead entry (71 mm, internal cable); Starlink lead under the MCU not looked at. M11: USB pair not drawn. M12: item 7 above. M13: list in 5.2. M14: done. M15: JP101 not looked at.
- Low: L2 body-to-edge now tested (passes); L5 rests tested against the bands; L7 stale constants removed from use. L1, L3, L4, L6 not touched.

## 8. Notes

- The layout generator is a throwaway script in the session scratchpad, not in the repo; the layouts are the JSON files.
- Sizes still on stand-ins or typed pads are flagged in each module JSON (`pad_flag`) and counted in `cluster_check.py`'s `est` column.
- No critic subagent has seen this round. The new drawings were generated, not looked at by eye.
