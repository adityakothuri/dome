# PCB prompt sync: edits for `DOME_A_PCB_MEGA_PROMPT.md`

From the enclosure session, 29 Nov 2026, envelope v1. Source: `dome_cad/v2/layout/layout.json`, exported to `dome_cad/v2/pcb_envelope/` by `v2/scripts/envelope_export.py`.

Status: block level. No shell is modelled yet, nothing is printed or measured. Adi said "continue" and "work recursively" on 29 Nov without picking options one by one; I took that as go-ahead on the Gate 1 recommendations. Anything marked **Adi** below still needs his explicit word.

## Two corrections to what I told the PCB session on 28 Nov

1. **Height above the board is uniform, not rising.** The board is flat and parallel to the lid, so every point has the same 16.1 mm to the lid's inner face (15.6 usable). What grows is the room *under* the board: 2.5 mm under the top corner next to the battery, 7 to 15 mm under most of the rest (10 mm grid in `height_limits.json`). Tall parts can go anywhere on the top side, and the underside can take parts if you want them.
2. **"Left" was the wrong word.** My drawings plot dish x to the right, which is the view through the dish from the sky side. Standing behind the dish the board is on your right. Nothing moves. Use the board frame below and ignore left / right.

## Board frame (use this in KiCad)

Looking at the part side from the lid: Xb 0 is the long edge next to the battery, Xb 70 the long edge next to A's wall and the near B dock; Yb 0 is the short edge by the Pi row and the port bay, Yb 100 the short edge toward the Starlink exit. `envelope_board_frame.step` and `envelope_plan.dxf` are in this frame (Y up; flip for KiCad's Y down). `envelope.step` is in the dish frame.

## Edits, by section of the PCB prompt

| Section | Now says | Change to |
|---|---|---|
| 1 one-line summary, 1.4, 19.1 | L-shaped side carrier in a trapezoid shell, about 5,800 mm2 | Plain rectangle 70 x 100 x 1.6 (7,000 mm2) on a shelf beside the battery in a rounded box 227 x 195 x 37.8. No notches needed. Top parts up to 15.6 mm everywhere; underside 2.0 mm guaranteed, more by the table |
| 1.4 reference form factor | PeakDo-style trapezoid, 260 base, 150 tall, 38 thick | Rounded rectangle 227 x 195 x 37.8 with an open port bay at one bottom corner. The battery lies on the recess floor, the board beside it over the dish's low flank, the Pi in a row below the dish's bottom edge |
| 1.4 port zoning | ports on the slanted side walls and bottom corners; battery bar shortened to 160 mm | B docks on A's two straight side walls. All other ports in one bay under the board's Yb 0 edge. PV comes in on two M12 glands with 14 AWG leads (MC4s are outside on 200 mm pigtails). The battery is one bought pack, 137 x 110 x 28 |
| 1.1 A pack | CU-K157 | unchanged. Its connector is on the Xb 0 long edge, Yb 40 to 60; vertical or along the edge, because the battery is 3 mm away |
| 1.3 B ports | 3 x Mini-Fit Jr for B-port harnesses | **2** board-side B ports. The box has 2 docks; a third port has no dock to go to. Chaining is not planned. **Adi** to confirm (enclosure Gate 1 decision 6) |
| 1.3 side connector | Mill-Max Maxnetic or DuraSwap, OPEN | Mill-Max Maxnetic 6 position, 4 mm pitch, 3+ / 3-. On A (dead until switched): spring half 878-22-006-10-011101 (PCB tail) on a carrier board, or 878-22-006-00-011101 (solder cup) without one. On B (always live): shrouded target 879-20-006-10-011000 / -00-. DuraSwap stays the backup. Rated -55 to +80 C: needs **Adi's** written exception to the +85 C rule |
| 1.3 AudioMoth | USB-A + JST GH data | USB-C receptacle for the tail of the Multicomp MP002445 bulkhead (USB-C plug on 100 +/- 25 mm). The tail is clipped so it only reaches this socket |
| 1.4 heat | (plate over the board) | Aluminium spreader in the lid, underside 9.0 mm above the board top over the hot zone, plus up to 3 screwed blocks (15 x 20) down to 2.0 mm. Suggested hot zone Xb 18 to 66, Yb 34 to 94; send me the real zone and block positions after placement. Hot parts at least 10 mm from the Xb 0 edge |
| 1.4 mounting | (bosses from the CAD agent) | 5 x M3 from the part side into inserts: H1 (4, 24), H2 (66, 24), H3 (4, 96), H4 (66, 96), H5 (4, 60). Two plain rests under the bottom edge at (22, 3) and (48, 3), underside keep-out 5 mm. `bosses.json` |
| 19.1 connectors first | PV toward the bottom-left, etc. | Edge map in `openings.json` and `harness_routes.json`: Xb 0 = battery; Xb 70 = near dock (Yb 40 to 60); Yb 100 = far dock (Xb 2 to 14) and Starlink out (Xb 16 to 30); Yb 0 = PV (Xb 0 to 20), Pi harness, USB-C, button, M8 |
| Appendix A | prompt for the CAD agent | Replaced by `dome_cad/v2/pcb_envelope/` |

## New scope waiting on Adi

- **Dock carrier board** (`dock_carrier.json`): 45 x 15 x 1.6, Maxnetic PCB-tail half in the middle, two M2.5 holes 38 mm apart, wires soldered flat to pads. It is also what keeps A narrow: with solder cups each dock needs about 15 mm behind the wall, with the carrier 4.1 mm. The enclosure is drawn for the carrier. Not approved yet, so do not order on my word.
- A header on the carrier only fits if it is 2.5 mm high or less. Your Mini-Fit Jr right-angle header does not fit behind the wall; plain pads do.

## What I need back

1. Misfits against `height_limits.json` and `bosses.json`.
2. Whether you want the board higher. It can rise by up to 7 mm (top room drops to 8.6, underside room grows by the same amount, and the spreader gets thinner). Default is as exported.
3. The hot zone and block positions after placement.
4. The Maxnetic footprint check for the carrier's two mounting holes.
