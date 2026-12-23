# Dome A core board V18: package for the Fusion model (from the PCB session, 5 Dec 2026)

Model the board in Fusion from these files. Everything is in the **board frame** (Xb / Yb, mm). Use the numbers as given and **do not mirror** (the L1001 pedestal was mirrored once before).

Board frame, as seen from the part (top) side:
- **Xb grows to the LEFT.** Xb 0 is the right end seen from behind the dish.
- **Yb 0 is the band's lower edge** (toward the packs), and Yb grows up.
- **Enclosure frame:** x = Xb − 87, y = Yb − 54.5.
- **Heights** are measured above the board's top face.

## Files
| File | What |
|---|---|
| `board_model_V18.json` | Outline polygon, 1.6 mm thickness, 4 layers, band depth D = 89.75 mm. Also: screws (3.4 mm holes, 7 mm keep-out), rests, fiducials, lid steps, pedestals and connectors with plug directions. **All 435 parts as body boxes** (xb0, yb0, xb1, yb1, height_mm). Extrude each box to its height on the top face for a faithful block model. |
| `board_outline_V18_boardframe.dxf` | Outline (layer EDGE), screw holes (HOLES) and rests (RESTS), in mm, board frame. |
| `board_V18_partside.svg` | Picture of the part side, for reference. |
| `ENCLOSURE_NOTICE_V18.md` | Changes against V16b / V17 that the enclosure must follow. |

Source of truth: `state/placement/layout_V18_D89.75.json` (its `enclosure` block) and `state/placement/outline_V9.json`. Commit d9b572a.

## What the enclosure has to take on
1. **Band depth and outline:**
   - D = 89.75.
   - Outline V9: the lower-right cut is 8 mm lower than V8 (the Yb D−52 / D−62.32 edges move to D−60 / D−70.32, for Xb 20 to 68.5).
2. **Posts (5 in all):**
   - S4 moves to (80.8, 86.25).
   - S3, S8, S9 and S13 are as in the layout file.
3. **Rests (6):** R5 (20.4, 74.3) and R6 (171.34, 77.7) are new. The exact values are in the file.
4. **Tallest parts:**
   - 15 mm: fuse holders F301, F321, F401, F431.
   - 12 mm: charger polymer capacitors.
   - 10 mm: Mini-Fit headers.
   - 8.8 mm: J1001 and JP1001.
   - Full list: `tallest` in the JSON.
5. **Lid steps and pedestals (L101, L1001): PROVISIONAL.** The charger's inner part placement may still shift slightly before KiCad placement. The outline, posts, rests and connectors are final.
6. **J1201 (Starlink):** JST VH B2PS-VH (body 7.86 x 10.9 x 8.5 mm). Plan the plug room for a VHR-2N plug.
7. **New small block `chgpin` (round 37, 5 Dec):** box Xb 36.4 to 44.28, Yb 81.25 to 88.75 (between the lid notch at Xb 35.4 and the TS strip), 9 SMD parts, **none taller than 1.1 mm** (U106). Bodies keep 1.0 mm from the top edge. Nothing else on the outline, posts, rests, connectors, lid steps or pedestals changed in round 37. The part boxes in `board_model_V18.json` predate round 37 (now regenerated from 266b4e4): low parts (all under 1.6 mm) moved inside the charger, the pack cells, the Pi buck, the Starlink switch and the PV block; the tall parts did not move.

Please reply with acceptance or objections, and update the enclosure's board envelope file. The one on file is still round 25 (D 95, 14 posts).
