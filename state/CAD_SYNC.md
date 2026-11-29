# CAD sync log (messages with the CAD session, dome-cad-c1)

Nothing here is frozen until Adi picks a floorplan at the CAD Gate 1 (Nov 29 to 30) and `dome_cad/v2/pcb_envelope/` arrives (Dec 1).
CAD-side files to read: `~/dome/dome_cad/v2/state/DECISIONS.md` (D4, D5), `v2/state/floorplans_table.md`, `v2/out/views/floorplan_F4_as_placed.png`.

## 2026-11-28, exchange 1: my rough constraints (see DECISIONS D-007)

## 2026-11-28, exchange 2: CAD's recommended floorplan F4
- Board portrait 70 across x 100 along the dish, on a shelf over the dish's low flank, beside the battery (3 mm gap along one long edge). Pi in a row below the battery; bulkhead bays either side of the Pi. Near B dock on the outer long edge. Starlink exit past the top short edge.
- Height above the shelf is NOT uniform: about 17 mm total (standoff + board + parts) at the battery-side long edge, rising about 0.27 mm per mm toward the outer edge, 30 mm or more over the outer 20 mm. So parts over about 12 mm go in the outer third.
- Lid plate over the whole board; CAD sets the pad gap, holds about +/- 0.3 mm.
- CAD asked: fuse 50 mm from the battery connector OK? Could the board be 62 x 113?

My answers (all estimates, to be firmed by courtyard sums):
- Fuse: acceptable either way; first choice a low-profile holder (<= 12 mm) right behind the connector, else blade holder in the outer third, <= 50 mm away on a wide plane. TODO: find a low-profile field-replaceable fuse holder in stock.
- 62 mm is too narrow in F4 (connectors on both long edges leave about 36 mm, charger stage needs about 45). Keep 70 x 100.
- Heat: asked for a plate 9.0 mm above the board top (inductor tops <= 8.0 mm) plus aluminium pedestals down to 2.0 mm over the FET groups. Open: whether pedestals are possible.
- Edge map I proposed: inner long = battery A + NTC; outer long = near B port; top short = Starlink out; bottom short = Pi harness + PV + GH signals + USB-A. Open: board left or right of the battery; route and exit edge for the far B dock harness (not over the battery); whether the 70 mm bottom edge holds all those connectors.
- Pi-to-dish Ethernet cable is back in the box; no board change.
