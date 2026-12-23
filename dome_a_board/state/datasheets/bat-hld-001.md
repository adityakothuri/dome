# BAT-HLD-001 (TE Connectivity / Linx, LCSC C7501066) : block B9, CR2032 retainer BT901

Source: `refs/datasheets/bat-hld-001.pdf`, TE Connectivity customer drawing "BATTERY HOLDER 2032 SURFACE MOUNT", drawing no. BAT-HLD-001-XXX, rev E1 (11/15/23), sheet 1 of 1 (text: `refs/datasheets/txt/bat-hld-001.txt`, scrambled: it is a drawing). From the supplier link for C7501066, 2026-11-30.
Every fact below carries its datasheet page as (p.N). Nothing here is from memory. [calc] marks my arithmetic; [curve] marks a value read by eye from a figure. PROPOSED part (state/OPEN_PARTS.md), not yet approved by the owner.
The drawing was read on a rendered image on 2026-11-30; every dimension below is from that image. Read again in the second pass the same day: every figure in sections 1 and 2 confirmed on the rendered page p.1.

Stock (JLC assembly lookup, 2026-11-30): `C7501066 | BAT-HLD-001 | TE Connectivity | SMD | Extended | stock 661 | 1+ $0.9647` (BAT-HLD-001-TR, C20607187: 1). The drawing's table: BAT-HLD-001 = bulk, -TR = tape and reel.

## 1. Package
- One stamped clip: phosphor bronze C-5191, 0.25 mm thick, bright nickel finish (title block, note 7). No plastic part.
- Outline 22.9 mm over the tabs x 15.3 mm; 21.1 mm body width; side walls 11.9 mm long; height 4.2 mm; strip 0.25 mm; weight 0.761 g. Solder tabs: four, 3.1 mm wide, in two pairs 5.1 mm over each pair with a 2.0 mm tab length (side view, "NS&FS"). General tolerance +/-0.2 mm on one-decimal figures.
- Recommended footprint: two tab pads 1.8 x 5.2 mm, 21.0 mm centre to centre (10.5 mm each side of the cell centre), and a **dia 17.0 mm round pad under the cell**. **No holes: surface mount only, nothing to locate the part but its two pads.** Revision E1 (11/15/23) is "updated PCB layout for better product fit and placement": a footprint drawn from an older revision of this drawing would differ.

## 2. Pin table
| Terminal | Function | Planned connection on Dome A |
|---|---|---|
| clip, two solder tabs | touches the cell can = cell + | BT901.P: MCU_RTC_CELL |
| dia 17.0 mm PCB pad | the board itself is the - contact | BT901.N: GND |
The drawing marks "+" on the clip. The pad is not a part terminal: it must be bare, flat, gold (ENIG) copper with no vias under the cell.

## 3. Ratings
None on the drawing: no current, no voltage, no temperature. The title block names product spec 108-1691 and application spec 501-372; neither is in the repo.

## 6. Default state / 7. I2C / 8. Reference schematic
Not applicable to this part.

## 9. Layout
**How the cell is held and removed (read from the views; the drawing has no note on it):** two spring tongues cut in the top of the clip (the "+" is stamped beside one) press the cell down onto the 17 mm pad; the side walls and the two converging end walls stop it sideways. One long edge is open, with a 0.9 mm flared lip at each corner as a lead-in: the cell slides in there, flat on the board. The opposite edge has a scalloped cut-out through which the cell is pushed back out. No tool and no lifting of the clip. Keep the open edge clear for the 20 mm cell plus fingers, and the scalloped edge reachable. Conformal-coat keep-out over the 17 mm pad, the tabs and the cell path (mega prompt 16.2).

## 11. CONCERNS for Dome A
1. **Operating temperature is NOT stated on the drawing.** The part is all metal, so there is no polymer limit, but "-40 C" is not a datasheet fact here. The MYOUNG BS-08-B2AA002 (`connectors.md` slot 9) states -25 to +85 C and has plastic; the Q&J CR2032-BS-6-1 has no downloadable sheet. This is the best of the three on paper, not a proven -40 C part.
2. **Retention:** the clip is the retention; revision E changed two dimensions "to increase battery retention". No retention force is given. CON-012's separate clip is not needed if this is accepted.
3. **Nickel, not gold** (16.1 asks for gold-plated contacts on connectors). The negative contact is the ENIG pad.
4. **The exposed + clip is 15 x 23 mm of bare metal at cell potential**: nothing conductive may sit within reach above it; a tool across clip and pad shorts the cell (R901 1 k does not limit that).
5. Stock 661: above 500, thin; bulk packaging, so JLC may hand-place it.

## 12. NOT FOUND
Temperature range; contact resistance; retention force; current rating; the two TE specifications.
