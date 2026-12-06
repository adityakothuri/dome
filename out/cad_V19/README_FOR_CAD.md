# Dome A core board V19: package for the Fusion model (from the PCB session, 5 Dec 2026)

**Round 39: the definitive description is `HANDOFF_TO_CAD.md` (hole spec D-081, connectors, keep-outs, height grid, heat, assembly). Where this file differs, the handoff wins.**

Model the board in Fusion from these files. Everything is in the **board frame** (Xb / Yb, mm). Use the numbers as given and **do not mirror**.

Board frame, as seen from the part (top) side:
- **Xb grows to the LEFT.** Xb 0 is the right end seen from behind the dish.
- **Yb 0 is the band's lower edge** (toward the packs), and Yb grows up.
- **Enclosure frame:** x = Xb - 87, y = Yb - 54.5.
- **Heights** are measured above the board's top face (board underside h -1.6).

## Files
| File | What |
|---|---|
| `board_model_V19.json` | Outline polygon (V10), 1.6 mm, 4 layers, D = 89.75. Screws (3.4 mm holes, 7 mm keep-out), rests, fiducials, lid steps, pedestals, connectors with plug directions, **cable keep-outs**, all 435 parts as body boxes (xb0, yb0, xb1, yb1, height_mm), `tallest`. |
| `board_outline_V19_boardframe.dxf` | Layers EDGE (outline), HOLES (3.4 mm hole + 7 mm keep-out circle per post), RESTS (4 mm), FIDUCIALS, CABLE_KEEPOUT (rectangles + the 6.1 mm circle round post S20). |
| `board_V19_partside.svg` | Picture of the part side. |
| `ENCLOSURE_NOTICE_V19.md` | What changed against V18 and what the enclosure must confirm. |

Source of truth: `state/placement/layout_V19_D89.75.json` (`enclosure` block) and `state/placement/outline_V10.json`. Generator `scripts/cad_package/make_cad_package.py`.

## Outline V10 (OWNER-APPROVED, Adi 5 Dec 2026; DECISIONS D-080)
Polygon, in order (D = 89.75): (-16,-60) (20,-60) (20,0) (147,0) (147,-60) (190,-60) (190,22) (174,22) (174,39.5) (190,39.5) (190,D-8) (138.6,D-8) (138.6,D) (35.4,D) (35.4,D-8) (-16,D-8) (-16,24) (2.6,24) (2.6,0.5) (-16,0.5).
- Pi pocket Xb 20..147 below Yb 0: the right leg stops 27 mm short of the Pi USB / Ethernet mouths (Xb 47); the Pi's plug room Xb 27.5..47 stays off the board.
- PV plug notch Xb -16..2.6, Yb 0.5..24 (J201's plug slides in from +Yb); AudioMoth lead notch Xb 174..190, Yb 22..39.5; lid / hinge notches: top edge at D-8 outside Xb 35.4..138.6.
- **It reaches beyond the V9 envelope strips** (right strip was Xb -10..0, left Xb 174..184): please confirm wall clearance (inner walls at about Xb -26.2 / 200.2 in kitV), the MC4 bulkheads (lower body Xb -16..-4, Yb 25.9..37.9 now over the board; MC4 pins at h 3.7..7.7 over Xb -10..-7.9 stay a 3 mm height limit), the side-cover, lid-side and wing-lock bosses (1.8 mm or more outside Xb -16 / 190 in kitV).

## Posts (8 x M3 into the enclosure's posts; 3.4 mm hole, 7 mm circle free of parts and outer copper)
Mirror pairs about Xb 87: S14 (-11.5, 77.25) / S15 (185.5, 77.25); S16 (-11.5, -55.5) / S17 (185.5, -55.5); S18 (15.5, -55.5) / S19 (158.5, -55.5); **S20 (49.8, 21) / S13 (124.2, 21)** (mid-body). V18's S3, S4, S8, S9 are gone.
- **Mid posts S20 / S13 run 8 to 10 K warmer than the edge posts** (`state/calcs/post_heat_V10.md`): about 68 to 70 C at 45 C box air, about 93 to 95 C at the board calc's 70 C design air, which is above ASA's HDT at 1.8 MPa (92 C, Bambu ASA TDS). **Please make these two carry the screw clamp on metal** (brass standoff, or a flanged insert seated against the board, the ASA post only locating it), or confirm that the box air stays well under 70 C. PETG is not acceptable for any post in the field.
- Both mid posts stand on the floor (about h -26): about 24.6 mm tall (derived from the kitV height field, not a CAD number). Neither is over the Starlink tunnel (4.1 mm clear of its walls).
- The kitV model's rest (128.34, 20.25) is a round-25 rest: it would overlap S13. Take the rest list below.

## Rests (4 mm, support only, from below)
R1 (70.55, 17.75) **moved** (was (70.55, 22.25)), R2 (141.6, 28.25), R3 (-4.71, -10.75), R4 (156.0, -16.34), R5 (20.4, 74.3), R6 (171.34, 77.7). The plate model finds none of them redundant with the 8 posts (`state/calcs/board_flex_v19.md`).

## Fiducials
FID1 (185, -6), FID2 (-12, -48) (moved), FID3 (95, 65). Top side, 1 mm copper, 2 mm mask, 3 mm keep-out.

## Cable keep-outs (owner: "ensure the pv in and the pi ethernet ports dont ... overlap"; `state/calcs/cable_clash_V10.md`)
1. **PV plug and leads** stay at Xb <= 2.6: plug box Xb -12.2..2.6, Yb 0.5..23.9, h 0.4..11.6; the two leads go +Yb from the plug to the MC4 bulkheads at Yb 31.9 / 56.9 on the right wall, over the board at h about 4.4..7.3. No other cable enters Xb -16..2.6, Yb 0.5..60.
2. **The Pi Ethernet cable never runs over the board for Xb < 20, Yb > 0.** From its plug (Xb 29.0..46.8, Yb -21.5..-7.0, h -4.7..8.3) it goes +Yb and dives UNDER the band (9.3 mm under the board's lower edge in kitV) to the grommet at Xb 56.9..60.5, Yb 28.5, h -21.2.
3. **Keep every cable centre line 6.1 mm or more from post S20's axis (49.8, 21)** below the board. The kitV Ethernet stand-in (38, 4.5, -19.7) -> (54, 28.5, -21.2) passes 0.7 mm from it: **re-route via (38, 28.5, -21.2) then +Xb to the grommet** (7.5 mm from the axis).
4. Pi plug room Xb 27.5..47, Yb -60..-4: no board, post or foreign cable. The PV plug and the Ethernet plug are 27.4 mm apart (26.4 in Xb, 7.5 in Yb); the PV leads are 40 mm or more from the Ethernet plug and cable.
5. The J1402 Pi-USB lead (over the Pi at h 13.6, kitV) clears the board by 4.3 mm and is 50 mm or more from the PV items.

## Unchanged from V18
Every part, connector, lid step and pedestal (L101, L1001); tallest parts: 15 mm fuse holders F301 / F321 / F401 / F431, 12 mm charger polymers, 10 mm Mini-Fit headers, 8.8 mm J1001 / JP1001 (full list `tallest`). J1201 is a JST VH B2PS-VH (plug VHR-2N). The `chgpin` block (Xb 36.4..44.28, Yb 81.25..88.75, 1.1 mm max) stays clear of the lid.

Please reply with acceptance or objections and update the board envelope file.
