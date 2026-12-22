# PCB issues for Adi (board side; nothing here was changed on the board)

Checked 13 Dec 2026: the routed board `~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb` (12 Dec) against what A is built to (board V19 files of 5 Dec).

**Nothing on the board blocks the enclosure.** Outline, all 8 mounting holes and all 14 connectors match V19 exactly (holes within 0.000 mm, connectors at their V19 pin-1 positions).

Small items:

1. **The board model the CAD reads is a week older than the board.** The routed board has six parts that are not in `board_model_V19.json`: D403, D404, D433, D434 (SOD-323) and R152, R153 (0603). All are under 1.2 mm tall and none sits under a lid heat block, so they change nothing in A. Ask the PCB session to re-export the board model from the routed board (outline, holes, connectors, parts with heights) so the CAD checks run against the board that gets ordered.
2. **Mounting-hole keep-out is 7.0 mm across** (MountingHole_M3_3.4_Pad6.0_KO7.0). The printed posts are 7.0 across for the 3.5 mm under the board and widen below that, so this is fine; just do not shrink the keep-out.
3. **AudioMoth strain-relief exception** (Xb 171..174, Yb 27.5..33.5, under the board) is still the one agreed exception to the 3 mm under-board rule, from the 5 Dec reply. No change.
