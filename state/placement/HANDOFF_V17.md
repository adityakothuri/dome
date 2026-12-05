**SUPERSEDED by `HANDOFF_V18.md` (round 32, 4 Dec 2026).**

# Floorplan handoff, round 29, V17 (4 Dec 2026): netlist D-046..D-060 on outline V8 at D 89.75

**Status: DRAFT, not reviewed, not placed in KiCad.** Supersedes V16b (`HANDOFF_V16b.md`).
- Plan: `state/placement/layout_V17_D89.75.json`. Generator: `scripts/floorplan_gen_v17.py 89.75`. Modules: `scripts/build_modules_v8.py` (*_v8 files; v7 files untouched).
- **Outline file: `state/placement/outline_V8.json` (unchanged file), evaluated at D = 89.75** (the file is valid for D 76 to 91.5).
- Check: `out/V17_D89.75_check.txt`, checker V10 (`scripts/floorplan_pack_v10.py`; changes in overnight/STATE.md "Rule changes ... round 29"). Seeded faults: `out/V17_seeded_faults.txt`.
- Module check: `out/V17_module_check.txt` (`scripts/cluster_check_v10.py`). Drawing: `out/V17_floorplan.png` / `.svg`. Plate model: `state/calcs/board_flex_v17.md`.
- Frame: Xb / Yb in mm. Yb 0 is the band's lower edge, the band top is at D, and the boss and hinge notches are at D - 8. Every position below is in this board frame.

## Why D grows from 84 to 89.75 (+5.75 mm)
The cell row has no width left. Four shunt columns of 4.2 mm each do not fit into the row's slack (the charger / dock R gap now holds the 5.9 mm OV barrier, and the dock R / A1 gap carries the two load feeds). So each cell takes its parts in height:
- the shunt (7.9 x 4.2, standing upright);
- its 9-via CHG_BUS field square (3.9 mm at the project's 1.3 mm via pitch, critic M6);
- a free 2.6 mm column under that square for the bottom branch from the trunk;
- the HGATE FET moved 2.15 mm inward to leave room for the 1.9 mm CHG_IN lane.

The cell zones grow from 13 / 14 mm to 18.75 (A), 19 (dock L) and 21.25 (dock R). Cell heights become A 32.37, dock L 32.62 and dock R 34.87 (were 26.6 / 27.6).

D is set by the **dock L stack under the hinge cut-out**: the dock L cell (top at 72.87), then the one-row 14-via BAT_BANK field at the 1.3 mm pitch, then the panel button (6.6 mm), which must end 0.75 mm under D - 8.
- 89.25 fails `inside`. That was tried at 88 and 88.25: the button sat 0.05 to 0.30 mm over.
- 89.75 keeps 0.45 mm extra for the field row.
- Nothing else needs more than D 88: the rail stack over dock R needs 87.1, the bar plus ADC needs 87.9.

## What changed against V16b (for the enclosure)
| Item | V16b (D 84) | V17 (D 89.75) | Why |
|---|---|---|---|
| D, band | 84 | **89.75** | the section above |
| Overall size | Xb -22..190, Yb -60..84 = 212 x 144 mm | Xb -22..190, Yb -60..89.75 = **212 x 149.75 mm** | D |
| Board area | 16 453 mm2 | **17 174 mm2** (+721) | D (outline V8 polygon, same file) |
| A width, U shape, legs, every trim | as V8 | **unchanged** | owner: same A width |
| Outline file | outline_V8.json | **outline_V8.json** (no new file) | the top edge, notches, D-52 / D-62.32 cut edges and the top posts move with D, as the file defines |
| Post S3 | (135.0, 80.5) | **(135.0, 86.25)** | D - 3.5 (moves with D) |
| Post S4 | (40.0, 80.5) | **(40.0, 86.25)** | D - 3.5 |
| Posts S13, S8, S9 | (124.2, 21.0), (16.0, -33.0), (150.5, -56.5) | unchanged | - |
| Post count | 5 | **5** (none added) | the plate model keeps deflection under 0.4 mm with a rest |
| Rest R1 (dock R plug) | (70.55, 24.25) | **(70.55, 22.75)** | the dock R NTC group moved up with D |
| Rests R2, R3, R4 | (141.6, 28.25), (-4.71, -10.75), (156.0, -16.34) | unchanged | - |
| **Rest R5 (new)** | none | **(21.9, 73.8)**, 4 mm, under the board | critic M2: carries the charger lid-pad load. The place has the lowest strain the plate model found among the places the rest filters allow (3 mm from every PV-voltage pad) |
| Connectors J201, J401, J1201, J301, J321, J431, J1001, J101, J102, J432, J1401 / J1402 | positions of V16b | **unchanged** (every one on its edge) | - |
| J402 (dock R NTC) | module 58.40..70.78 x 22.43..32.75 | **58.40..70.78 x 28.18..38.50** | under the charger corner, which moves with D |
| J1701 / panel button | module 154.50..172.82 x 68.65..75.25 | **154.50..172.82 x 74.40..81.00** | on the taller dock L cell |
| Lid step Q101 / Q102 (2.0 mm inner / 3.5 mm outer) | inner 17.11..29.87 x 52.24..58.34 | inner **17.11..29.87 x 57.99..64.09**, outer 10.11..30.11 x 53.49..68.34 | charger moves with D (+5.75) |
| Lid step Q103 / Q104 | inner 47.73..59.19 x 52.24..58.34 | inner **47.73..59.19 x 57.99..64.09**, outer 46.23..66.19 x 53.49..68.34 | same |
| Pedestal L101 | 30.7..45.7 x 49.39..63.19 | **30.7..45.7 x 55.14..68.94**, underside 7.5 mm, ref L101 | same |
| **Pedestal L1001** (optional) | enclosure had it mirrored at ~(181, -28) (critic M3) | **167.08..179.58 x -34.19..-22.89** (body + 0.5 mm), underside 5.0 mm, ref L1001 | board frame from the checker's own transform |
| Pi buck block | 166.0..188.38 x -41.0..-12.07 | **166.0..188.38 x -41.54..-12.07** | C1010 0603 (D-055) needed 0.54 mm |
| Tallest parts | fuse holders 15.0, polymers 12.0 | unchanged (no new part over 2.8 mm) | - |

The `enclosure` block in the layout file holds all of this, in board frame, for the enclosure reader. It lists `screws`, `rests`, `pedestals` (each with `ref`), `lid_steps` and `outline_file` / `D`. Checker V10's `enclosure` check makes sure every pedestal and lid step lies over its named part.

**The enclosure must:**
1. Take D 89.75 from outline V8. That moves the top edge, the notches, the D-52 / D-62.32 edges and posts S3 / S4.
2. Add rest R5.
3. Move R1.
4. Move the lid steps and the L101 pedestal up 5.75 mm.
5. Place the optional L1001 pedestal from this file, not from its own mirrored reader (critic M3).
6. Confirm the envelope (critic H2, still open: its frozen envelope is round 25).

## New and changed parts: where they went
| Parts | Where | Note |
|---|---|---|
| R317 / R337 / R423 / R453 (shunts) | In each cell's end column, upright under the Dc FET. A 2.0 mm CHG_IN lane runs up the cell edge to the Dc source pads. The CHG_BUS field square sits under the shunt, with a free 2.6 mm column down to the trunk. | Kelvin pickup from the inner pad edges. SENSE pairs go on inner 2 to U502 (routing). |
| Q308 / Q328, U304 / U324 (WSON), C312 / C332 | A cells, now drawn like the dock cells (back-to-back pair). A1 is no longer mirrored: one module, two instances. | U304 / U324 RTN pad floats: no via under it. |
| U105, Q108, Q109, C147..C149, C153, R164, R165, R173, TP115, TP116 | **OV barrier strip** `b01_ovp_v8` (5.9 x 40 mm) in the gap between the charger exit corner (JP101) and the dock R cell, at Xb 75.15..81.05, Yb 39.7..79.7. | CHG_LINK runs from JP101 pin 2 on the bottom (6 mm wide, about 32 mm) into the strip's top field. CHG_BUS leaves through its bottom field onto the trunk. HGATE / OUT run about 15 mm down the strip to Q109 (DGATE / A are short). |
| Q110, Q111, R162, R163, R171, R172, U106, C154, C155, R174, R175 | charger quiet side, with R114 and the IC's logic pins | charger stays 74.34 x 42.5 |
| U104 + C150..C152, R166..R169, R176..R178 | TS strip `b01_ts_v8`, beside the shared threshold string | strip 32.5 x 6.8 mm |
| U502 + C507 | bank bar monitor row (bar 11.05 mm deep, was 10.25); C503..C506 removed | critic M1 |
| D204 | PV block, beside D201, same turn, pads in line | TP201 moved beside the fuse |
| R1212 | ADC module at AIN2. The ADC now sits above the bank bar (112..124, 85.4..88.9). | - |
| C1010 (0603) | its old place across U1001 pins 8 / 9; the input-capacitor row moved 0.54 mm | - |
| R1403 | removed from the AudioMoth module (not in the netlist) | critic L1 |
| charger rail parts (D107, R143, TP112, JP103, JP104) | two rows (8.7 mm, was 11.5) over the dock R cell | - |

## Checks (checker V10)
See `out/V17_D89.75_check.txt`. What fails, and why, is in PACKING.md "Round 29" and the reply summary. The charger rail is complete: JP101 -> barrier -> trunk -> four branches into the cells. `isolation`, `balance`, `pads` (PV at 1.0 mm), `coverage`, `parts` and `enclosure` all pass.

## Left to routing (Phase 4)
- The Pi feed loss: the four pack-to-Pi chains run 0.99 / 1.00 W against 0.78 / 0.91 W. This is critic M5, as in V16b. Fix: a pour on both outer layers along the lower edge.
- The 11-via +5V_PI field at the Pi buck exit: no 11-via place at the 1.3 mm pitch within 3 mm of the 'p5' lane. Fix: split it into two fields, or use filled vias in the land.
- The GND field next to Q201 (8 vias at 1.3 mm), and the plane slice under BAT_BANK_P2 at (164, 72.8): 14.5 of 19.7 mm uncut, beside the one-row field.
- Long small-signal lanes (L_switch_adc, PI_3V3 rails), the unconnected PI_3V3 pieces, and the I2C_A_SCL lane to the charger. The grid router does no rip-up.
- SENSE1..4 Kelvin pairs from each shunt to U502 on inner 2. All four SENSE+ pins sit on CHG_BUS in the netlist, so a DRC cannot enforce the pickup (critic M9: review item).
- PV-net clearance 1.0 mm inside the charger and PV modules. The floorplan holds it for corridors (`pads` PASS), not for module-internal copper.
