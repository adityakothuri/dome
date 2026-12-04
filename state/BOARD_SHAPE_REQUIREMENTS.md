# What the core board needs from any enclosure shape

Written 30 Nov 2026 for the enclosure session. Adi said on 30 Nov that the board shape is not confirmed, so this lists what the board needs whatever the outline becomes. The current working outline (174 x 66.5 mm, `state/floorplan.md`) is one shape that meets it. Sources are named per line; nothing here is placed.

## 1. Area and proportions

| Need | Number | Why / source |
|---|---|---|
| Circuit area | about 9,100 mm2 of blocks, +/-25 % (courtyards x 1.5 for routing) | independent check `state/CRITIC/2026-11-29_floorplan.md` C3; replaces the 4,420 mm2 first written here, which was about half the real need. Firm figure follows from the block cluster drawings in `state/placement/` |
| Connector strip | 25 mm deep along the connector edge | Mini-Fit rear pin row and pads reach 24.4 mm from the edge at 3.5 mm set-back (critic H1) |
| Board area | about 11,000 mm2; floor about 9,500 mm2 | 174 x 66.5 = 11,571 mm2 is about right, not generous |
| Depth behind the connector edge | 60 mm total or more (25 mm strip + 35 mm or more for the power stages) | below that the charger cannot keep its input capacitors beside its FETs |
| One contiguous hot zone | about 70 x 30 mm | charger, Pi regulator and boost side by side under one lid pedestal |
| Outline | rectangle preferred; an L or a notch is fine if each arm is 44 mm deep or more | long thin arms force the power stages into a line |

## 2. Connector edge

All power connectors are right-angle through-hole parts on a board edge (`state/datasheets/connectors.md`, DECISIONS D-014, D-017). No vertical power connector fits under 15.5 mm.

| Connector | Width along the edge | Header set back | Room needed past the header face | Mated height |
|---|---|---|---|---|
| PV (Mini-Fit Jr 2x3) | 13.8 mm | 3.5 mm | 23.4 mm | about 11.6 mm |
| Battery A (Mini-Fit Jr 2x2, with plug loop) | 9.6 mm | 3.5 mm | 23.4 mm | about 11.6 mm |
| Dock R, Dock L (Mini-Fit Jr 2 circuit) | 5.4 mm each | 3.5 mm | 23.4 mm | about 11.6 mm |
| Pi harness (Micro-Fit 14 circuit) | 24.7 mm | 5.0 mm (Molex maximum 5.56 mm) | 26.75 mm, so 21.75 mm past the board edge | 10.81 mm |
| Starlink (Micro-Fit 2x2) | 9.7 mm | 0.5 mm | 20.35 mm | 10.81 mm |
| Spare 1, Spare 2 (Micro-Fit 2 circuit) | 6.7 mm each | 0.5 mm | 20.35 mm | 10.81 mm |

- Total edge length with plug room: about 82 mm of headers plus 2 mm between bodies and room for screws: **100 mm or more, in runs of at least 16 mm**. It can be split over two edges.
- "Plug room" means 20 mm clear past the board edge (21.75 mm for the Pi harness) (with the set-backs above), from 3 mm to 12 mm above the board top, plus finger access from above with the lid off.
- Through-hole tails come 2.8 mm below the board: 3.5 mm clear under the connector strip.
- A rest (plain post under the board) behind each plug group, so pushing a plug in does not bend the board.
- Wanted next to each other: battery header beside the hub and charger; Pi header beside the Pi regulator; PV header at the charger end; each dock header at the end nearest its dock.
- Small signal leads (button, AudioMoth, sensors, NTCs) use top-entry headers 7.3 mm tall when mated and can land anywhere inboard.

## 3. Height

| Item | Height above the board top |
|---|---|
| Fuse in its holder | 8.4 to 15.0 mm (not on a drawing; must be measured) |
| Charger input capacitors and the boost's two output capacitors | 12.0 mm (+0.1), outside the pedestal |
| Mated power plugs | 10.8 to 11.6 mm |
| Everything else | 7.3 mm or less; inductors 6.5 mm |
| Lid pedestal over the hot zone | down to 9.0 mm above the board, 7.5 mm over the two inductors, blocks to 2.0 mm over the FET groups |

So: 15.5 mm over the board works; 13 mm works only if the fuse seats below it. Underside: 3.5 mm, bare of parts.

## 4. Heat

- The hot zone must sit under a lid pedestal and away from any battery (10 mm or more from an edge that faces a pack) (`state/calcs/thermal.md`, RISKS R-011).
- The box sheds about 8 W at 70 C inside and 45 C outside; a typical day puts 9 to 12 W in it. Anything that adds lid area or light colour helps; anything that puts the Pi or a pack beside the hot zone hurts.
- The humidity sensor needs a spot far from the hot zone, behind slots.

## 5. Mounting

- A screw within about 45 mm of every point; one at each corner if the corner is not needed for a header; seven on the current outline.
- Screw keep-out on top 6.5 mm diameter; rests under the board 4 mm posts.

## 6. What a shape change costs on this side

| Change | Cost |
|---|---|
| Same outline, different surroundings (what is beside each edge) | re-order connectors along the edge; an hour; the floorplan script re-checks |
| Different length or depth, still a rectangle of 44 mm or more depth | regions move, nothing is redesigned |
| Depth under 60 mm, or area under about 9,500 mm2 | power stages have to be reshaped or parts go on the underside: avoid |
| Plug room under 100 mm of edge | connectors go inboard facing along the edge, each costing about 36 x 14 mm of board: avoid |
| After placement has started | every change moves real parts; after routing, a new outline means re-routing |

The circuit itself (netlist, part choices, calculations) does not depend on the shape, apart from battery lead length and gauge, where each lead lands, and the pack type.

## 7. Mated plug forces (final fixes 3 Dec 2026, CRITIC 2026-12-04_final_readiness M2)

| Header | Circuits | Mate force, maximum | Source |
|---|---|---|---|
| J1001 Pi harness, Micro-Fit 3.0 43045-2001 | 20 | 8.0 N per circuit x 20 = **160 N**; unmate at least 2.4 N per circuit = 48 N (no maximum given) | Molex PS-43045-001 section 6.2 item 7 (`refs/datasheets/txt/molex_ps-43045-001_microfit.txt` line 554) |
| J301 / J321 batteries, Mini-Fit Jr 2x2 | 4 | 14.7 N per circuit x 4 = **59 N** | Molex PS-5556-001-001 6.2.1 (line 515) |

- Plugs mate in the board's plane, so the push goes into the posts as shear. Unmating can lift the edge; a rest under the board does not resist lift.
- Floorplan V16b: rest **R4** under the far end of J1001 (Xb 156.0, Yb -16.34), with post S9 at the near end. J301 / J321 sit either side of post S13; rests R1 / R2 sit under the dock headers J401 / J431.
- Bench (PLAN): mate and unmate J1001 ten times on a printed stand-in with a dial gauge on the board edge. If the edge lifts, add a post in the left leg near J1001's far end.
