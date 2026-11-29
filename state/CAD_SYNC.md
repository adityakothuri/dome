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

## 2026-11-28, exchange 3: CAD's answers (still pending Adi's floorplan pick)
- 70 x 100 kept; 62 x 113 dropped.
- Standoff 2.5 mm, so 12.9 mm of part height at the inner (battery) edge, rising outward; exact per-region limits will be in `height_limits.json`.
- Plate parallel to the board, underside 9.0 mm above the board top over the hot zone; 2 or 3 screwed aluminium blocks about 15 x 20 down to 2.0 mm above the board are fine. I owe CAD the block x, y after placement. So: inductor tops <= 8.0 mm, FET tops about 1.0 mm.
- Edge map confirmed: inner long = battery A + NTC; outer long = near B dock (harness about 35 mm); top short = Starlink 30 V out (exit about 75 mm away) AND the far B dock harness (inner corner, about 230 mm, in an 8 mm channel past the battery's end, not over it); bottom short = Pi harness + PV + signals, with overflow allowed onto the first 20 mm of either long edge.
- 5 M3 bosses with inserts, screws from above: 4 corners inset + 1 mid inner edge by the Mini-Fit.
- SHT40 at the top outer corner.
- CAD placed the board on the RIGHT of the battery (PV lead about 220 mm, signals about 100 mm). I asked for the mirror (board LEFT, PV about 100 mm, signals about 220 mm): highest-current and surge-carrying lead shortest. Awaiting confirmation.

## 2026-11-28, exchange 4: CAD Gate 1 package (waiting on Adi; nothing approved)
CAD files: `~/dome/dome_cad/v2/out/GATE_1_SUMMARY.md`, `v2/state/connector_audit.md`, `v2/state/floorplans.md`, Maxnetic datasheets in `v2/refs/connectors/millmax_maxnetic/`.
- F4 is mirrored as requested: board on the LEFT, dish-frame x -143..-73, y -172..-72.
- Ports recommendation O4: all external ports move to one open bay at A's bottom-left corner, directly below the board's bottom edge. PV = two M12 cable glands with MC4 pigtails, about 60 mm from the bottom edge. Button, M8, USB in the bay roof 20 to 40 mm below the bottom edge. So PV, button/LED, env sensor, USB and the Pi harness all leave the bottom short edge or the bottom 20 mm of the long edges.
- Dock connector: Mill-Max Maxnetic 6 position, 4 mm pitch, 3+/3-. Datasheet facts I read (878-22-006-xx, mm_pr706/710): 9 A max per pin at 30 C rise; 7.2 A derated per pin in free air; 25 mOhm max contact resistance per pin; rated voltage 150 VDC; operating temperature -55 to +80 C (below the project's +85 C rule: needs a logged exception); 100,000 to 1,000,000 cycles.
- CAD asked for a small dock carrier PCB (Maxnetic PCB-tail half + one right-angle header, about 45 x 15 mm, 4 pieces). My answer: doable for the Dec 8 order if inputs arrive by Dec 3, header = Mini-Fit Jr 2-circuit right-angle (pending derating check); it is NEW SCOPE, logged as D-010 for Adi.
- Open with CAD: PV pigtail wire gauge; what the internal end of the IP67 USB bulkhead is; who solders the Maxnetic parts.

## 2026-11-28, exchange 5
- PV pigtail is 14 AWG minimum (Staubli MC4 contacts start at 2.5 mm2; `~/dome/dome_cad/v2/refs/connectors/staubli_mc4/`). Micro-Fit is out for PV. Connector agent re-tasked to find a 14 AWG-capable right-angle latching header.
- AudioMoth bulkhead candidate Multicomp MP002445: USB-C outside, 100 +/- 25 mm internal tail ending in a USB-C plug. So the board's AudioMoth socket becomes a USB-C receptacle (second USB-C besides the service port). Not frozen until Adi answers the port question. SPEC's "USB-A" for B14 changes if this goes ahead: add to D-009 at Gate 1.
- Carrier board, who solders it, the +80 C exception and the B fuse are questions 6 to 9 for Adi in `~/dome/dome_cad/v2/state/QUESTIONS.md`. CAD keeps an inline sealed fuse inside B.
