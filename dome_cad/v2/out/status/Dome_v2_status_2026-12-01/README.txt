Dome v2 kit: status pack, 1 December 2026
==========================================

What this is
A power and compute pack that latches into the back of a Starlink Mini dish.
- "A": the main unit. Two LiFePO4 packs, a Raspberry Pi 5 on an NVMe base, and one custom power board.
- Two "wings": extra battery packs that dock magnetically onto A's sides.
- A fold-out kickstand on A's back.
Kit energy 284 Wh. Kit size 388 x 236 mm, 50 mm behind the dish at A (wings 59.5 mm). A alone is 232 x 236 x 50 mm.

Status in one line
The enclosure is modelled and passes its CAD checks. Nothing has been printed, built or tested. The custom board is still at the layout study stage and does not yet fit its outline.

What is in this folder
- Dome_v2_kit_assembly.step     the whole kit as one STEP file, 107 named parts, in the dish's coordinate frame.
                                The Starlink dish itself is not included (use Starlink's own Mini model).
- step_parts/                   every part as its own STEP file. Parts we make: A_base, A_lid, A_gasket, latch_plate,
                                wing_L/R_base, wing_L/R_lid, stand, cover_L/R (side covers for A used alone).
                                Files starting "ref_" are bought parts and leads drawn at datasheet sizes.
- images/                       1 labelled inside view, 2 closed kit, 3 A on its own, 4 open, 5 exploded, 6 leads,
                                7 standing on the kickstand. These are renders of the CAD, not photos.
- How_to_make_it.md             materials, colour, seals, port caps, hardware, assembly order, open risks.
- board_envelope_v5.json,
  board_outline_v5.step         the frozen space for the custom board (22,010 mm2, U-shaped round the Pi).

Checked in CAD (53 of 53 checks, plus 3 board-fit checks)
- No part overlaps another; packs fit at their worst-case size and drop straight in.
- The board lowers straight in and every screw is reachable; plugs have room to slide in.
- Kickstand: swings clear; kit and A alone stand without tipping (estimated masses, hand calculation).
- Every printed part fits a 256 mm print bed.

Not done yet
- No print, no fit test on a real dish for this version, no water test, no heat test.
- The custom board: 29 of 34 layout checks pass at the latest round; its depth may grow 2 mm (A would be 238 mm tall).
- Lead routes and plug positions in the model are placeholders until the board layout is final.
- Two parts have no confirmed part number: the sealed USB-C socket for the AudioMoth and the Pi's short USB plug.
- Heat inside the sealed box and running Starlink plus the Pi from A's two packs alone at low battery are open risks.
