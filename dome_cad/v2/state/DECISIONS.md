# Decisions (enclosure v2)

| # | Date | Decision | Alternatives | Numbers | Approved by |
|---|---|---|---|---|---|
| D1 | 28 Nov | Work in `dome_cad/v2/`, branch `enclosure-v2-box-magnetic`; commit only `dome_cad/v2/` | Switching away from the TEDx tree | TEDx files untouched | prompt section 1 |
| D2 | 28 Nov | Reuse `reports/dish_heightfield.npz` (1 mm ray-cast of Starlink's STEP) to measure the dish back for the floorplan study. Shell CAD is still checked against the STEP itself | Re-sectioning the STEP for every candidate (minutes each on this Mac) | grid 1 mm, values match CLAUDE.md section 5 (flank 21 mm at the port end, 0 at the bottom corners) | me |
| D3 | 28 Nov | Internal battery default stays CU-K157: the Pi stack (31.2 assumed, 26.2 with the single Base) is not under 22 mm, so prompt rule 2.3 picks the K157 | 19 mm B-type pack inside A (F6): saves nothing in thickness because the Pi sets it; loses 26 Wh | 199 Wh kit against 173 Wh | pending Gate 1 |
| D4 | 28 Nov | PCB envelope target: plain rectangle 70 x 100 (7,000 mm2), 3 mm under the board, 12 mm above it, local 18 mm fuse pocket, M3 bosses | L-shape of 5,800 mm2 (prompt) | from the PCB session's reply, 28 Nov (estimates until its Gate 1, 2 Dec) | PCB session; pending Gate 1 |
| D5 | 28 Nov | Board-side B ports: 2 (the box has 2 docks). The PCB session agrees and logs it as a spec change pending Adi | 3 ports with a chaining dock | saves board area | pending Gate 1 |
| D6 | 28 Nov | Recommend floorplan F4 (battery on the recess floor, board on the left flank shelf, Pi row below the dish) | F1 / F1b / F3 (56 mm thick, 294 wide), F2 (61 mm), F5, F6 | 222 x 195 x 37.8, hang 90; `floorplans.md` | pending Gate 1 |
| D7 | 28 Nov | Recommend ports option O4: bay beside the Pi row, PV on glands with MC4 pigtails, button / M8 / USB in the bay roof | O0 prompt baseline (fails P1 for all five), O1 45 degree corners, O2 alcove with panel MC4, O3 pigtails facing down | `connector_audit.md` | pending Gate 1 |
| D8 | 28 Nov | Dock connector: Mill-Max Maxnetic 6 position, 3+ / 3-. B carries the shrouded target 879-20-006-00-011000 (pads recessed 3.53), A the spring half 878-22-006-00-011101 | DuraSwap AU10171110 / 11 (backup; body size not in its datasheet); PCB-tail Maxnetic (-10) on a carrier board to avoid soldering | 9 A max, 7.2 A de-rated per pin; pull 6.2 N average; not sealed | pending Gate 1 |
