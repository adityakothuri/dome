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

## 2026-11-29, exchange 6: envelope v1 received
Files copied to `refs/pcb_envelope/` (from `~/dome/dome_cad/v2/pcb_envelope/` and `PCB_PROMPT_SYNC.md`). CAD says Adi has not picked the enclosure Gate 1 options one by one; it is going ahead on its own recommendations, open to change until its Gate 2. So the envelope is a working input, not frozen.
- **Correction from CAD: height above the board is uniform,** 15.6 mm usable everywhere (16.1 to the lid), not 12.9 mm rising outward. Under the board: 2.0 mm guaranteed, up to 14.8 mm by the 10 mm grid in `height_limits.json`.
- Board frame: looking at the part side, Xb 0 = long edge by the battery, Xb 70 = long edge by A's wall and near dock, Yb 0 = short edge by the Pi row and port bay, Yb 100 = short edge toward the Starlink exit.
- Bosses: M3 at (4,24), (66,24), (4,96), (66,96), (4,60); rests under the board at (22,3) and (48,3) with a 5 mm underside keep-out.
- Heat: spreader 9.0 mm above the board over Xb 18..66, Yb 34..94 (suggested), blocks to 2.0 mm, hot parts at least 10 mm from the Xb 0 edge.
- Edges: Xb 0 battery (Yb 40..60, vertical or along the edge: 3 mm to the battery); Xb 70 near dock (Yb 40..60, 2.4 mm to the wall); Yb 100 far dock (Xb 2..14) and Starlink (Xb 16..30); Yb 0 PV (Xb 0..20), Pi harness (Xb 20..50), USB-C (Xb 35..50), button, M8. Plugs may reach 22 mm past either short edge.
- One AudioMoth USB port, not two (GPIO map corrected).

My reply (misfits only):
1. `harness_routes.json` gives the battery lead as 18 AWG. The battery path is fused at 15 A; asked what the CU-K157's own leads and connector are, since the board connector and its terminals are sized from that.
2. Near dock on Xb 70 with 2.4 mm to the wall: a connector on that edge has to be vertical (plug comes off toward the lid) or sit inboard facing along the edge. Same on Xb 0. Noted, no change asked.
3. Carrier: no latching wire-to-board header for 7.3 A exists at 2.5 mm height, so behind a 4.1 mm gap it is solder pads only, which is against the no-soldered-pigtail rule (INT-001). That is Adi's call with the carrier itself (D-010).
4. Maxnetic footprint check not possible from the product sheet: its drawing is a broken view with no overall length and no hole pattern, and it carries a "DISCONTINUED VERSION" stamp while note 1 says the part is active. Asked CAD to get Mill-Max's footprint drawing and confirm the part status before anything is designed around it.
5. Board height: keep the default (top room is worth more for connectors than underside room).

## 2026-11-29, exchange 7: CAD's answers
- **CU-K157 leads** (archived vendor page, `~/dome/dome_cad/v2/refs/connectors/PARTS.md` section 8; not measured): six open-ended wires, 203 mm: discharge pair 18 AWG, charge pair 18 AWG, fuel-gauge pair 26 AWG. PCB limit 7 A discharge + 7.3 A polyswitch; charge standard 1.32 A, max 3.4 A; cut-off 8 V; charge 0 to 45 C. **No NTC lead on the A pack.** The B pack (CU-JAS351) has three 20 AWG wires, the white one a 10 k NTC.
- Maxnetic: sheets say Active on page 1 and in note 1; overall length and hole pattern are not in them (38 mm is CAD's sum). CAD asked Adi to download the footprint or order a pair. Dock wall not frozen.
- Solder-pad carrier goes to Adi with the alternative (12 mm behind each wall for a real header, A about 243 mm wide).
- Envelope re-exported (bay side wall, gland and vent positions, battery 2 mm down). Board, bosses and edge map unchanged.
What this changes on the board: see RISKS R-008 to R-010 and DECISIONS D-012.

## 2026-11-29, exchange 8: envelope re-export after the shell got its seal, screws and ports
Files re-copied to `refs/pcb_envelope/`. Board, bosses and frame unchanged.
- Room past the edges: bottom 19.0 mm and only for Xb 0..50 (Xb 50..70 has the USB bulkhead body below: vertical connectors only there); top 22.2 mm; battery edge 3.5 mm; wall edge 8.8 mm. Lid screw posts just off the board at (73.4, 12), (73.4, 82) and both top corners.
- **Mated heights (CAD's numbers from its PARTS.md section 9, to be checked against `datasheets/connectors.md`):** vertical Mini-Fit Jr does not fit under 15.6 mm (header 12.8 + plug + wire); right-angle Mini-Fit Jr needs about 32 mm past the edge, which no edge has. Vertical Micro-Fit mates at 17.6 mm: does not fit. Right-angle Micro-Fit (10.3 high, 14.0 receptacle) fits the top edge and just fits the bottom edge.
- CAD offers: board can move 3 mm toward the top wall, or one edge can get more room by growing A.
- AudioMoth: bulkhead changed to MP002443 with a wire header inside, so the board side is a JST GH 4-pin (VBUS, D-, D+, GND) on the bottom edge at Xb 35..50. No second USB-C. (CAD's D14, for Adi.)
- PV glands about 75 mm of 14 AWG from the bottom edge at Xb 0..20. A is now 235.9 x 201 x 37.8.
Effect here: every power connector choice (battery, ports, PV, spares) has to be re-made around right-angle parts on the top and bottom edges, or low vertical parts. The floorplan's vertical headers on the Xb 0 and Xb 70 edges are no longer valid as drawn. To settle when `connectors.md` lands, before the floorplan goes to Gate 1.

## 2026-11-29, exchange 9: lid becomes the radiator
- Lid is now a 1.5 mm aluminium sheet (CAD decision D15, for Adi at CAD's Gate 2). Interface unchanged: pedestal to 9.0 mm above the board over the hot zone, blocks to 2.0 mm over the FETs, 15.6 mm usable elsewhere. `heat_path.json` re-copied.
- CAD's rough figure for `calcs/thermal.md`: about 0.047 m2 of lid in still air, roughly 35 C over ambient at 13 W if all heat leaves through the lid. Unverified estimate; at 45 C ambient that is a lid at about 80 C and the box interior hotter still, so the thermal calc must use it as the starting air/board temperature, not 45 C.
- CAD waits for my connector table and will not grow A before it. The bottom edge at Xb 0..20 can get more than 19 mm for PV if I say how much and at what height.

## 2026-11-29, exchange 10: heat requests accepted by CAD
- Hot zone now Xb 16..54, Yb 22..100, pedestal 9.0 mm above the board; steps down to 7.5 mm over the two inductors (positions owed after placement).
- Fourth small block over the Pi 5 V regulator (about Xb 25..40, Yb 8..20): accepted.
- Lid finish: light-coloured coating, never bare. CAD adds an insulating rib between battery and board and takes the Pi's SoC to the lid. The Pi row is 3 mm from the battery's end, so Pi heat reaches the pack.
- FET blocks: CAD can hold about +/-0.3 mm on the stack. My answer: stay at 2.0 mm above the board with a 1.0 mm soft gap pad. At 1.5 mm the nominal gap over a 1.0 to 1.2 mm part is 0.3 to 0.5 mm, the same size as the tolerance, so a block could bear on a FET or miss the pad entirely. `calcs/thermal.md` already uses the 2.0 mm figure.
- Envelope files re-copied to `refs/pcb_envelope/`.

## 2026-11-29, exchange 11: connector table sent to CAD
Sent the table in DECISIONS D-014 with set-backs (Mini-Fit 1.5 mm top / 4.5 mm bottom, Pi Micro-Fit 8.0 mm), mated heights (Mini-Fit about 11.6, Micro-Fit 10.81, GH top entry 7.3) and room needed past the header face (23.4 / 20.35 / 26.75 mm).
Changes for CAD: PV lead 16 AWG; near dock harness leaves the top edge (about 100 mm longer); battery leads to the top edge; nothing on the battery edge; only the service USB-C on the wall edge; rests can stay; fourth block moves to about Xb 25..40, Yb 22..33.
Asks: (1) pedestal ends at Yb 84, full 15.6 mm over Yb 84..100; (2) can the board grow to Xb 76 with notches round the lid screw posts, H2/H4 moved to about Xb 72. Fallback is two-sided assembly.
Corrections to CAD's numbers: right-angle Micro-Fit is 8.77 / 10.81 mm (not 10.3); Mini-Fit needs 23.4 mm from the mating face (their 32 mm is from the back of the header).
Waiting for CAD's answer before the floorplan is redrawn.

## 2026-11-29, exchange 12: battery A changed, envelope on hold
From CAD: Adi changed A's pack to the BatterySpace CU-JAS351 (same as B): 132 x 109 x 19 mm, 3 leads 305 mm 20 AWG incl. 10 k NTC, 7.3 A max discharge, charge 4.5 A standard / 5.625 A max (their D18). A's thickness is now set by the Pi stack and the board; Adi wants A smaller; the board may turn, move beside the Pi or change outline. CAD asked me to hold placement, will size the new envelope for 7,500 to 7,900 mm2, and asked for the tallest parts and whether 13 mm height would work.
My answer: hold acknowledged. 13 mm works if the fuse is solved: tallest parts are the 12.0 mm input polymer caps (0.9 mm margin, must sit outside the pedestal), then mated Mini-Fit about 11.6 and Micro-Fit 10.81 (11.0 to unlatch). Do not go below 13. Area figure is right. Need two straight edges with 20 to 24 mm past them (about 54 mm and 45 mm of edge), hot zone away from the battery, and the clear height under the Pi if it sits over the board. Battery connector becomes 2 power + NTC.
Logged as DECISIONS D-015, RISKS R-012.

## 2026-11-29, exchange 13: candidate new envelope (NOT approved by Adi; placement hold stays)
From CAD: Adi dropped the trapezoid box and the bar battery. A is a rectangular centre unit 176 x 173 x 49. All three packs are now BatterySpace LF-H1P6S4R2WRH-V1 (110 x 71 x 39, 57.6 Wh, 18 AWG leads 152 mm, 7 A protection + 7 A PTC, charge 2.25 A standard / 3.45 A max, per the TEDx notes). B packs dock through a 4-pin Mill-Max Maxnetic, 2 pins per pole (not from a drawing).
Candidate board space: one rectangle 170 x 45.5 mm (7,735 mm2) at the top of A; underside 2 mm above its floor; parts to 13 mm, lid 19 mm above the board. Top long edge and both ends have no plug room. Lower long edge: about 56 mm looks out over the Pi (Pi parts up to 3 mm above board-top level, its pin header 8.5 mm over a 5 x 51 strip), 71 mm faces the battery (top 17 mm above the board, 3 mm away: no plugs), about 20 mm at each end looks into a port channel about 20 mm deep.
My answer:
- Outline workable on paper: connector strip about 96 x 17 mm, about 6,000 mm2 left for about 4,300 mm2 of circuits. Hot zone at the Pi end against the top edge; pedestal now about 10 mm tall. At least 6 screws and a rest behind each plug group. Mini-Fit tails reach about 2.8 mm below the board: need 3.5 mm clear under the connector strip (2 mm offered).
- Connectors: right-angle only. Over-the-Pi run: Pi harness + Starlink + 2 spares (53.6 of 56 mm). End A: dock + battery (17 of 20). End B: dock + PV needs 21.2 mm: asked for a 24 mm channel. Set-backs 3.5 mm (Pi header 7 mm).
- Asked for: order of the stretches along the edge; distance of the Pi's header strip from the board edge; where the Starlink tunnel is; clear height under the strip; whether the new pack has an NTC lead and its charge temperature range; Maxnetic per-pin rating and whether paralleling pins is allowed.
- Pack change effects (candidate only): battery header 74 % of rating (inside the rule); charger default 3.0 A is above the 2.25 A standard rate and the 8 A ceiling needs all three packs; ports 7 A continuous; one pack still cannot run Starlink + Pi.
Not applied to any design file: this is the third battery A definition today (CU-K157, CU-JAS351, now LF-H1P6S4R2WRH-V1) and none of the last two was told to this session by Adi directly.

## 2026-11-29, exchange 14: candidate envelope details and candidate floorplan (NOT approved by Adi)
From CAD: A 180 wide; board 174 x 45.5 (7,917 mm2); 3.5 mm clear under the whole board; parts to 13 mm, lid 17.5 mm above the board; pedestal about 8.5 mm tall. Frame: seen from behind the dish, Xb 0 = right end, Yb 0 = lower long edge. Lower edge: channel R Xb 0..23.6 (dock + PV), over the Pi 23.6..79.6, gap 79.6..82.6 (kept clear for the Starlink wires), battery 82.6..153.6 (no plugs), channel L 153.6..174 (dock + battery; AudioMoth and button at its bottom). Pi board top is 7 mm below ours; its 40-pin strip at Xb 24.5..29.5 from 14 mm off the edge, top level with our board top. Starlink tunnel under the board at Xb 60..114. New pack LF-H1P6S4R2WRH-V1: two 18 AWG leads only, no NTC, no temperature range stated, cut-off "set at >= 8 V", 7 A. Maxnetic: 9 A per pin at 30 C rise, 7.2 A de-rated, 25 mohm max; nothing on paralleling. CAD then changed the dock to the 6-pin Maxnetic (2 + 2 power, 2 NTC), underside bare within 6 mm of each short end, and will tape a 10 k NTC to each pack.
My side: `scripts/floorplan_candidate.py` -> `state/floorplan_candidate.md`, `out/floorplan_candidate.svg`, check PASS (regions 5,081 mm2 for 4,420 mm2 of need; connectors 1,330 mm2). Sent CAD the connector spans, six screw positions, seven rests, pedestal zone Xb 24..102, Yb 21..45.5 and the tall-part locations.
Open on my side from this: two more temperature readings (wing NTCs) with no free ADC input; two paralleled dock pins per pole with no maker statement (worst split about 5 A on one pin = 69 % of the de-rated figure; one pin open = 97 %): exception for Adi; board must run down to about 7.6 V if the pack cut-off is 8 V; charge temperature limit is an assumption (45 C).

## 2026-11-29, exchange 15: battery A may change again; floorplan work paused
From CAD: Adi called the smaller A pack "an immense problem" for energy (kit 173 Wh) and wants a long bar battery back in A: BatterySpace PR-CU-R567 (12.8 V 6.6 Ah, 84 Wh, 210 x 72 x 28, 18 AWG 12 in leads, 7 A protection + 7 A polyswitch, charge 1.32 A standard / 3.3 A max, cut-off 8 V); wings stay LF-H. Not decided: CAD is waiting for Adi's answer on the size cost. If yes, the bar lies across the bottom of A, the Pi across above it, the board stays a band across the top with plug room along its whole lower edge and no battery beside it. CAD asked whether to keep 174 x 45.5 or go to about 216 x 36.
My answer: keep 174 x 45.5; 36 mm deep leaves only a 16 mm band behind the connector strip, too shallow for the charger and boost power stages. Minimum workable depth 44 mm; if it must change, deeper and shorter. With no battery beside the board the hub can move next to the charger. For this pack the no-firmware charge default should drop to about 1.3 A (3.18 A worst case is within 4 % of the 3.3 A maximum). Asked whether the pack has an NTC lead. Screw (81.1, 16.5) -> (90, 3.5) agreed.
State: battery A has had four definitions today (CU-K157, CU-JAS351, LF-H1P6S4R2WRH-V1, PR-CU-R567 pending). The netlist stays on CU-JAS351 (D-015) until Adi confirms one. `state/floorplan_candidate.md` is for the LF-H layout and may be superseded.

## 2026-11-29, exchange 16: bar-battery layout built by CAD (preliminary, NOT approved by Adi); stay paused
From CAD (model `~/dome/dome_cad/v2/scripts/prelim_tedx3.py`, their commit c5d08a6): board grows to 174 x 66.5 mm (11,571 mm2) at Adi's request, same length and lower edge, the extra 21 mm at the top edge. 3.5 mm under the board, 15.5 mm over the board top. No battery beside the board. The Pi lies across below the lower edge (sockets at Xb about 120 to 145), open bays about 45 mm wide either side. Bar battery PR-CU-R567 (84 Wh) across the bottom of A, leads assumed to reach anywhere on the lower edge, no NTC lead. Button and solar gland at the Xb 0 end, M8 socket for the AudioMoth and the vent at the Xb 174 end: their leads land at the board's short ends. Starlink leads leave at Xb 87, 12 mm below the lower edge. Six-pin docks 23 to 61 mm below the lower edge on each side wall.
No reply needed. Effect when approved: floorplan redrawn on 174 x 66.5 (area is no longer tight: 11,571 mm2 for about 4,400 mm2 of circuits plus 1,330 mm2 of connectors, so the hub can sit beside the charger and corridors can be generous); 15.5 mm over the board allows the fuse holder anywhere; pedestal height to be re-agreed.

## 2026-11-29, exchange 17: enclosure approved by Adi (their D19); floorplan redrawn on 174 x 66.5
From CAD: Adi approved the bar-battery arrangement ("looks good, lets make this our ground truth reference"), recorded as D19 in `~/dome/dome_cad/v2/state/DECISIONS.md`, model `prelim_tedx3.py` at c5d08a6 (verified there by me). Board 174 x 66.5, 3.5 under, 15.5 over; bar battery PR-CU-R567 in A, LF-H in each wing; six-pin docks; ports at the board's short ends; Starlink grommet at Xb 87. CAD's provisional screws: four corners 3.5 mm in, lower edge Xb 58 and 116. Adi did not rule on the charge default, the 45 C limit or Starlink + Pi from one pack.
The old files in `refs/pcb_envelope/` describe the rejected rounded box and are superseded; no new envelope export exists yet (only the checks file, copied). Dimensions used here come from CAD's messages.
My side: DECISIONS D-018; `scripts/floorplan.py` -> `state/floorplan.md`, `out/floorplan.svg`, check PASS. Sent CAD connector spans, seven screws (Xb 116 -> 122 on the lower edge, one added at (87, 63)), eight rests, pedestal zone Xb 46..118, Yb 20..49, tall-part locations, and the question of where the button lead lands.

## 2026-11-29, exchange 18: socket band corrected; floorplan reworked
From CAD: the Pi's USB / Ethernet socket block is at Xb 98.5 to 120 (starts 5.4 mm past the lower edge, top 5.9 mm above the board top) and the plugs that go into it need Xb 120 to 145: no plug from this board between Xb 98.5 and 145 (was given as 120 to 145). The Pi's 40-pin header is at Xb 39 to 90, top 1.6 mm below the board top. Button header at the right end: yes. Pedestal 6.5 mm tall is fine; lid 2.0 mm aluminium with a 0.6 mm gasket. New keep-outs: lid-screw bosses over the top edge, nothing taller than 1.4 mm at Xb 44 to 54 and 120 to 130, Yb 59.5 to 66.5.
My side: `scripts/floorplan.py` reworked, check PASS. Both spare headers moved to bay L; Starlink ends 1.3 mm short of the socket block; button header region at the right end; low zones checked by the script. Asked CAD for two screw moves: (170.5, 3.5) -> (170.5, 24) and lower edge Xb 58 -> 56. Asked how far the 40-pin row is from the lower edge (the harness has to arc over the Pi-end plug, which is not chosen yet).

## 2026-11-30, exchanges 19 to 21 (overnight, Adi asleep; both sides on working assumptions)
- Adi to me (30 Nov): board shape not confirmed; work closely with CAD; get everything ready. Sent CAD `state/BOARD_SHAPE_REQUIREMENTS.md`, then a correction after the floorplan critic (area about 11,000 mm2, connector strip 25 mm, depth 60 mm or more, Pi header set-back 5.0 mm, Starlink exit, rests on hold).
- From CAD: envelope file `~/dome/dome_cad/v2/pcb_envelope/board_envelope_v3.json` (copied to `refs/pcb_envelope_v3/`): board 174 x 66.5, depth can grow toward the top edge to about Yb 90 at 1 mm of kit height per mm; width fixed; under-board clearances; plug-room stretches; lead start points. Newer than the file: Pi 40-pin row at Yb -3 to -8; solar is an MC4 pair in the right wall (two single wires at Xb about -8); left wall carries M8 AudioMoth (Yb 27), vent, button (Yb 54); docks are the real Maxnetic spring halves on carrier boards; Starlink exit is an opening under the board at Xb 114 to 117.6, reachable only from a header in bay L. A standard 2x20 socket on the Pi would stand to +4.4 mm under my harness wires.
- Heat figures from CAD (rough): lid 461 cm2, 2.0 mm aluminium, black anodised, 0.6 mm silicone gasket on a printed base; other free faces about 95 + 54 + 26 + 95 cm2; pedestal 72 x 29 x 6.5; inside height 25.6 over the Pi, 9.9 over the bar; free air about 1.0 litre; Pi processor path to the lid not designed (post or heatsink).
- My answers: Starlink header to bay L, spares to the Pi stretch; button header at the left end; bay R carries Dock R + PV + Battery A (Xb 4 to about 42); lower corner screws move to about Yb 30; low-profile socket at the Pi end; aluminium post to the lid preferred for the Pi processor, 60 mm or more from my pedestal. Firm area from the block clusters: 12,758 to 14,313 mm2 against 11,571: asked whether the board can go to Yb 88 to 90 and whether the lid bosses move with the edge; offered options A (deeper, one-sided), B (two-sided at 66.5), C (in between); asked for the rails' polygon and under-board obstacles.

## 2026-11-30, exchange 22 (overnight): depth, underside, Pi post
From CAD: the board can go to Yb 88 to 90 (hard limit about 90; lid bosses move with the top edge), but the shell prefers B (two-sided at 174 x 66.5) > C (about 174 x 76) > A (174 x 88): each mm of depth is a mm of kit height (208.5 now); Adi's brief to CAD: "everything optimised for space" and "make the board as big as it needs to be". Underside rules for Yb 0 to 43.9: no parts in the two rail bands (right: Xb 3.8..25.8 at Yb 0 running to Xb 31.7..53.7 at Yb 46.5; left is the mirror about Xb 87; the envelope file has them the wrong way round), under screw posts and rests; elsewhere 12.7 mm (tunnel roof), 24 mm between the bands, 15 to 19 mm outside; parts up to 5 mm are safe; under 8 mm between Xb 117 and 174 (leads cross). Spares: no destination, park over the Pi stretch. Pi processor: aluminium post to the lid at Xb 62.5, Yb -27.5, 17 x 17, about 47 mm from my pedestal zone; CAD asks to bias the hottest block toward Xb 90 to 118. No face sees direct sun.
Passed to the packing worker. Open for Adi (logged in DECISIONS when the packing result is in): one-sided deeper board against two-sided assembly at the current size.

## 2026-11-30, exchanges 23 to 25 (overnight)
- Disk full on the Mac (203 of 228 GB used before tonight; about 600 to 750 MB free now). Both sessions stopped, nothing deleted (CAD removed three of its own screenshots). Agreed: one heavy process at a time across both sessions; CAD's size list for Adi is in its message (dome_cad 5.3 GB, of which reports/rev11 2.5 GB; /private/tmp/claude-501 1.2 GB; about 190 GB outside the project folders not looked at). Fusion would not quit; left for Adi.
- Sent CAD the packing result (B ruled out; C about 92 mm; root cause PV and battery both in bay R) with four asks.
- From CAD: (1) yes, battery A leads and NTC can land on the lower edge at Xb 84 to 98 (only the Pi board below, top 10.1 mm under the board top; plug room clear); (2) lid bosses move to Xb 25 and 149 (9 wide, 7 mm deep keep-out), any pair 100 to 130 mm apart is possible; (3) bay R unchanged; (4) no environment sensor socket in the shell any more (Adi to CAD: "I only need AudioMoth and power"); no wall opening for a service USB-C (vertical socket, lid off); coin cell must lift out (top edge 1.4 mm from the wall). Depth limit can stretch to 92. CAD will not detail anything that depends on depth or bay R until I send the number.
- My side: re-pack uses battery in the middle. Env sensor port (B16, CON-007) stays in the netlist as an open item for Adi; asked CAD to log it too. Service USB-C to become a vertical part.

## 2026-11-30, exchange 26 (overnight): shell being built to 174 x 92; screw pattern from the shell
Sent CAD arrangement P (174 x 92, three blocks under, connector spans, bosses, two pedestals, tall parts, rests) and asked for a screw pattern to pack around.
From CAD: building the shell to 174 x 92 as a working number. Eight M3 screws to pack around (Xb, Yb): (35.2, 8.0), (160.0, 8.0), (3.5, 30), (170.5, 30), (3.5, 88.5), (170.5, 88.5), (60, 88.5), (104.5, 88.5); 6.5 mm circle on top, 7 mm posts underneath; any may move 5 mm. The 6 mm bare-underside rule at the short ends is withdrawn. AudioMoth: CAD prefers its header at the left end by the button header (fallback: lead over the top along the left end, about 110 mm). Lid bosses at Xb 8.05..17.05 and 138.0..147.0 taken; two pedestals taken (A 60.1 x 50.1, B 23.3 x 13.35, 6.5 tall); ten rests taken; underside blocks are inside allowed zones. CAD will show Adi the depth trade: 92 as packed, about 87 without the environment port and both spares, about 90.5 without the environment port only.
Next on my side: third packing round around these eight screws, AudioMoth header to the left end, vertical service USB-C, plus the fixes from the critic on the modules and layout P.

## 2026-11-30, exchange 27 (overnight): third round result and three unlocks
Told CAD that arrangement P failed review and that the third round does not close at 174 x 92; asked three questions. From CAD: (1) screw (60, 88.5) may move to (80, 88.5) or be dropped (three on the top edge at 3.5, about 82, 170.5); (2) a ninth post is fine anywhere in Xb 90 to 106, Yb 40 to 50 (default (98, 45); 12.7 mm post below Yb 43.9, 3.5 mm stub above); (3) depth 97 hits nothing; cost is height only: kit 239.2 mm against 234.0 at 92 (208.5 at 66.5); the "92" was a judgement about looks; (4) lid blocks may be any rectangle of 6 x 6 mm or more, any number, and may sit over 2 mm ceramics with a thicker pad. CAD's shell model is held at 174 x 92 with arrangement P's parts as stand-ins; 92 against 97 is logged on its side for Adi.

## 2026-11-30, exchange 28 (overnight): fourth round result sent
Sent CAD: 92 does not close (stack 96.2 mm); at 174 x 97 the reduced scope places everything but fails two of my own checks (battery return length, power running back along the hub), so positions are NOT final. Sent the R4_min working positions (connector spans, screws as moved, ninth post (94.75, 40.25), rests, pedestals, lid blocks under both rules, bosses, tall parts, lead headers, MCU box under the board, star ground) marked as working numbers. Asked: do top-edge screws and lid bosses follow the edge to Yb 93.5 at 97; is a ninth post at Yb 40.0 to 40.6 fine (inside its allowed band's lower limit); are 5 mm moves on seven screws acceptable.

## 2026-11-30, exchange 29 (overnight): CAD answers on the R4_min working numbers
From CAD: all three yes. (1) At 97 the top-edge screws go to Yb 93.5 and the lid bosses follow the edge (7 mm in); bosses at Xb 8.25 to 17.25 and 137.75 to 146.75 are fine (first one 1.5 mm clear of the corner screw keep-out). (2) Ninth post at (94.75, 40.25) fine: on the plug tunnel roof, 12.7 mm tall, 7 mm round, 22 mm from the Starlink lead opening. (3) All eight screw positions as moved are acceptable. The three rests are fine. MCU block under the board (Xb 96.2 to 132.5, Yb 0.8 to 26.0) is inside the allowed zone; Starlink leads pass 18 mm or more beneath. CAD is not rebuilding on these numbers. CAD carries for Adi: 92 (only with a Pi regulator about 22.8 mm deep) against 97 (kit 239.2 mm); reduced against full scope (full does not fit at 97); two-sided assembly for the MCU block.

## 2026-11-30, exchange 30 (overnight): correction after the review of round 4
Sent CAD: do not carry "92 with a shallower Pi regulator" to Adi; the left column also sums to 97.0 mm, so 97 is the working depth and 92 is not shown reachable. Told CAD which R4_min positions are soft (blocks, pedestals, lid blocks, tall parts) and which are firm-ish (connector spans, screws, ninth post, under-board zone). Asked for later: can a lid block step (2.0 mm over the FETs, 3.5 mm over ceramics beside them).

## 2026-11-30, exchange 31 (overnight)
From CAD: carries "97 is the working depth; 92 not shown reachable" to Adi. Stepped lid blocks (2.0 mm over the FETs, 3.5 mm over ceramics beside them) are fine (machined). CAD is moving the shell to 174 x 97 with the R4_min screws, ninth post, rests and bosses; block positions stay stand-ins. CAD heavy run (CadQuery + Blender, about 20 minutes): PCB side on light work only until it reports exit.

## 2026-11-30, exchange 32 (overnight): clash caught by the enclosure build
From CAD: in R4_min the rest at (98.0, 20.25) stands inside my own under-board MCU block (Xb 96.2 to 132.5, Yb 0.8 to 26.0); the ninth post clears the block only because it stops at Yb 26. CAD's stand-in pulls the block edge in to Xb 101.8. My checker missed it (no test of posts against under-board boxes). Passed to the round-5 worker: add the test, show it fails on R4_min, move the rest or the block.

## 2026-11-30, exchange 33 (overnight)
From CAD: build and renders exited (6.4 GB free). Shell now at 174 x 97 with the R4_min screws, ninth post, rests and lid bosses: 42 of 42 of its checks, kit 239.0 mm tall, commit ae1ef7d in `~/dome/dome_cad`; its D20 records 97 as the working depth pending Adi, assuming the reduced scope. CAD idle until round 5.
