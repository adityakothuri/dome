# Notice to the enclosure session: board V18 outline, posts and rests (4 Dec 2026)

Status: **for acceptance now**. The outline, posts and rests are final for routing unless the enclosure objects. The lid steps and pedestals are **PROVISIONAL**: the charger power stage is being re-placed after review (`state/CRITIC/2026-12-04_floorplan_V18_review.md` F1/F2). Updated positions will follow in `layout_V18*.json` → `enclosure` block.

Source of truth: `state/placement/layout_V18_D89.75.json` (`enclosure` block: screws, rests, pedestals, lid_steps, outline_file, D) and `state/placement/HANDOFF_V18.md`. Frame: Xb / Yb mm, Yb 0 = band lower edge, band top = D.

What changed against V16b / V17:
1. **D = 89.75 mm** (was 84). Width, U shape and legs unchanged.
2. **Outline file `outline_V9.json`**: V8 with the lower-right cut 8 mm lower (Yb D-52 / D-62.32 edges move to D-60 / D-70.32, Xb 20..68.5).
3. **Post S4 moved to (80.8, D-3.5) = (80.8, 86.25)** (was (40, 86.25)): keeps the charger IC clear of the post clamp. S3, S8, S9, S13 unchanged. 5 posts in all.
4. **Rests**: R1 (70.55, 22.25), R2 (141.6, 28.25), R3 (-4.71, -10.75), R4 (156.0, -16.34), **R5 (20.4, 74.3) new**, **R6 (171.34, 77.7) new** under the panel-button header. Exact values: the layout file wins.
5. Lid steps cut back so no ceramic sits under them (PROVISIONAL, see above). L101 and L1001 pedestals listed with `ref` in the file, in board frame: use the file, never mirror.
6. Screw holes: please confirm the hole diameter and keep-out you want (board checker now assumes 3.4 mm hole, 7 mm keep-out).
7. **Round 37 (5 Dec): new block `chgpin`** at Xb 36.4..44.28, Yb 81.25..88.75 (box), 9 SMD parts, tallest 1.1 mm (U106), 1.0 mm from the top edge. Keep the lid clear of it (no rib or boss there). Outline, posts, rests, connectors, lid steps and pedestals are unchanged in round 37.

Please reply with acceptance or objections, and update the envelope file (the one on file is still round 25, D 95, 14 posts).
