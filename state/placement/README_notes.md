## 9. Notes on this issue (30 Nov 2026)

- **Intent changed while this was written.** `state/intent/B04_ports.yaml` gained the wing-pack NTC inputs (J402 / J432, R416 to R420, D402, U465 ADS1115, C409 / C439, C469) during the session; they are placed (`b04_port`, `b04_shared`). `scripts/cluster_check.py` reads the intent files every run, so any later change shows up as "in no module".
- **Coordinator note 1 (CRITIC H7)**: the seven 12.0 mm input polymers are inside the charger module; C104 to C107 are in a strip directly beyond the buck ceramic row (variant a) or in the column directly beside the buck pair (variant b). There is no separate bulk-capacitor module.
- **Coordinator note 2 (CRITIC H1, C2)**: one module per connector group (`conn_*`). Mini-Fit footprints are 20.9 mm deep behind the mating face (pin rows at 13.9 and 19.4 mm), i.e. 24.4 mm from the board edge at 3.5 mm set-back; the Pi harness header uses 5.0 mm set-back (Molex maximum 5.56 mm). `board_edge_y` in each connector JSON gives the edge line; the plug-room keep-out lies off the board.
- **What "pin side" means in `decoupling`**: the side of the IC body (in the module frame, after rotation) that carries the pin. Pin order per side is from the pin tables in the datasheet files; the counter-clockwise convention and the pin-1 corner are confirmed in a repo file only for the RP2350B (rp2350b.md, DS p.1332). For every other IC the side is to be confirmed on the KiCad footprint; a wrong corner turns the IC by 90 or 180 degrees inside its ring of small parts and does not change the module's box.
- **Not done here** (needs the outline or KiCad): the 2.54 mm test-pad grid, thermal-via patterns, the ratsnest metrics of 19.3, hot-loop areas from real pad positions, and the comparison of each power stage with a rendered EVM figure for the critic package (19.2). No critic subagent has looked at these modules yet (mega prompt section 7).
- **Modules are not a placement.** Mega prompt 19.1: no placement before the floorplan is approved at Gate 1. These files are inputs for `state/placement_plan.json` once the outline is fixed.

## 10. How to use a module

1. Pick the variant (`_a` near-square or `_b` long) that fits the region.
2. Transform every part: mirror if needed (x -> w - x, rot -> (180 - rot) mod 360), then rotate by k x 90 degrees about the origin, then translate. Ports and keep-outs transform the same way.
3. Re-run the board-level overlap and keep-out check (`scripts/overlap_check.py`, to be written in Phase 4) on the merged plan.
