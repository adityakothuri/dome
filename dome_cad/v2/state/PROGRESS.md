# Progress (enclosure v2)

## Iteration 1 (28 Nov 2026)
Requirement: P0-1, P0-2, P1-1, P2-1, P2-2 (inventory, state files, dish sections, floorplan study, stack-up)
Changed: new `v2/` tree; `layout/floorplans.json`; `scripts/floorplan_study.py`
Checks: validity n/a (blocks only), interference n/a, dish fit 1.0 mm by construction, walls n/a, symmetry n/a. Baseline TEDx build re-run in a scratch copy: 96 checks, 0 failures (REPO_MAP.md)
Dims now (F4, recommended, not approved): A 222 x 195 x 37.8, kit 470 x 195 x 37.8, B past the dish sides 142 / 68, A hangs 90 below the dish, mass A / B / kit about 1.64 / 0.64 / 2.92 kg (estimates)
Coordination: PCB session (dome-a-board-78, repo ~/dome-a-pcb) gave board constraints and asked for F4 mirrored (board left, next to the MC4 bay). Agreed items are in DECISIONS.md D4, D5 and the message log summary below
- board 70 x 100 portrait, 2.5 mm standoff, 12.9 mm parts at the battery edge rising outward, tall parts in the outer third
- lid plate 9.0 mm above the board top with 2 or 3 screwed blocks down to 2.0 mm over the FETs
- battery connector on the inner long edge, near dock on the outer long edge, far dock + Starlink out on the top short edge, Pi harness + PV + signals on the bottom short edge
- 5 M3 bosses from above; 2 board-side B ports
Open risks: R1 to R6
Schedule: on time (prompt: Gate 1 on 29 to 30 Nov)
Next: P0-3 vendor drawings (running), then P2-3 connector usability audit in poses P1 to P4 on F4 and on the on-dish plan, then out/GATE_1_SUMMARY.md and stop for Adi

## Iteration 2 (28 Nov 2026)
Requirement: P0-3 vendor drawings, P2-3 connector usability audit, Gate 1 summary
Changed: `layout/ports.json`, `scripts/connector_audit.py`, `refs/connectors/`
Checks: block level only. Audit: O0 (prompt positions) fails all five connectors in P1 and the MC4 pair in P2; O4 passes all five in P1, P2a, P2b (two P3 hand-zone misses, 4 mm)
Dims now: unchanged (F4: A 222 x 195 x 37.8, kit 470 wide, hang 90)
Found: the right B pack laps the dish by 55 mm and needs up to 3.4 mm of underside relief (A is off-centre)
Open risks: R1 to R6
Schedule: Gate 1 material ready 28 Nov, one to two days ahead of the prompt
Next: STOP at HUMAN GATE 1 (`out/GATE_1_SUMMARY.md`). After approval: `pcb_envelope/` v1 to the PCB session (due 1 Dec), then Phase 3 shell CAD against the Starlink STEP

## Iteration 3 (29 Nov 2026)
Requirement: G1, E-1, E-2 (envelope v1 to the PCB session), then A-1, A-4 (first shell)
Changed: new `layout/layout.json` (single source of truth for the chosen plan), `scripts/envelope_export.py`, `pcb_envelope/`, `PCB_PROMPT_SYNC.md`, `scripts/build_a.py`, `scripts/views_a.py`
Gate 1: Adi wrote "continue" and "work recursively, AFK". Taken as go-ahead on the recommendations (D9); no option-by-option pick, so all six stay open until Gate 2
Corrections sent to the PCB session: height above the board is uniform (15.6), the spare room is under the board; "left" in my drawings is the view through the dish
Found while building:
- the dock needs a carrier board to fit behind the wall (D10); the PCB session will not design it until Adi says yes, and it means soldered wires (QUESTIONS 11)
- the PV glands hit the Pi: bay wall moved to x -62, vent moved onto that wall
- the recess wall leans: side gap raised to 2.0, battery moved 2 mm down
- a face-sealed lid needs 13 screws and an 8 mm band on every wall (D13)
Checks (`state/build_a_checks.json`): 25 of 25. Validity pass (base, lid, cavity: one solid each); interference 0 hits, parts 3.0 mm apart at the closest; dish fit 0.89 mm min gap, 0 mm3 common with Starlink's STEP (both sides); walls not scanned yet; symmetry n/a
Dims now: A 235.9 x 201 x 37.8, kit 492 x 201 x 37.8, B past the dish sides 152 / 80, hang 96.5, shell about 320 g
Not in the model yet: ports and connector bodies, board and Pi bosses, heat spreader, adapter and latch, strap slot, drip edges, corner radii, B packs
Open risks: R1 to R8
Schedule: envelope v1 delivered 29 Nov (due 1 Dec)
Next: A-5 / A-6 port holes with connector bodies as parts, then A-12 bosses, A-10 spreader, A-3 adapter

## Iteration 4 (29 Nov 2026)
Requirement: A-7 seal, A-8 lid screws, A-5 / A-6 ports with connector bodies
Changed: `layout.json` (outline, `seal`, `ports`, `past_edges`, Pi boxes), `build_a.py` (seal land, groove, 13 bosses, port holes, port bodies, plug zones)
Checks: 42 of 42. Validity pass; interference 0 hits (parts, port bodies, plug zones, bosses), port bodies 1.28 mm apart at the closest; dish fit 0.89 mm; O-ring 23 % squeeze, 73 % fill; longest screw span 93 mm; walls not scanned; symmetry n/a
Caught by the checks and fixed: Pi on the bay wall, a gland nut through the floor, glands too close to the Pi, the USB bulkhead and the vent in the board's plug zone
Connector audit rerun on the new outline: unchanged (O4 passes P1, P2a, P2b, P4; M8 and USB hand zone still short lying face down)
Dims now: A 235.9 x 201 x 37.8, kit 492 wide, hang 96.5, shell about 320 g
Open risks: R1 to R8, plus QUESTIONS 10 to 12
Next: A-12 board and Pi bosses, A-10 spreader, A-3 adapter and latch, A-13 strap, A-11 drip edges, corner radii, wall scan; then Phase 4 (B pack and dock)

## Iteration 5 (29 Nov 2026)
Requirement: A-12 board and Pi mounting, A-10 heat path, A-2 thickness
Changed: `layout.json` (`lid`, `levels_d`, Pi posts, screw positions), `build_a.py` (5 board bosses, 2 rests, 4 Pi posts, lowered Pi-row floor)
Checks: 43 of 43. Validity pass; interference 0; dish fit 0.89 mm; O-ring 23 % / 73 %; screw span 93 mm; Pi insert holes leave 1.1 mm of floor; walls not scanned; symmetry n/a
Dims now: A 235.9 x 201 x 36.9, kit 492 wide, hang 96.5; base about 185 g ASA, lid about 175 g aluminium
PCB session: accepts the AudioMoth JST GH; is building a connector table and will ask for edge room only after it (R11)
Open risks: R1 to R11
Next: corner radii, A-3 adapter and latch, A-13 strap, A-11 drip edges, A-15 Starlink exit, wall scan; then Phase 4 (B pack and dock)

## Iteration 6 (29 Nov 2026)
Requirement: B-8 (B against the dish), A-1 corner radii
Changed: `layout.json` (`dock` per-side heights, `B_shell`, port x positions), new `build_b.py` (block level), `build_a.py` (12 mm plan corner radii on every outline, land and groove)
Checks: A 43 of 43, B 4 of 4. Far B pack 1.10 mm clear of Starlink's STEP, near pack in free air; dish fit of A 0.89 mm; O-ring groove now has 9.6 mm corner radii
Dims now: A 235.9 x 201 x 36.9, B 139 x 128 x 24.9, kit 492 wide, hang 96.5
Bottom-edge plug room for the board is 19 mm for Xb 0..48 (told to the PCB session as 0..50; the re-exported height_limits.json has 0..48)
Open risks: R1 to R11
Next: A-3 adapter and latch from the v41 parts, A-15 Starlink exit, A-13 strap, A-11 drip edges, wall scan; Phase 4 dock detail (carrier pocket, alignment pins, latch, gasket, travel cap)

## Iteration 7 (29 Nov 2026)
Requirement: A-3 Starlink adapter (first half: A on the existing latch plate)
Changed: `layout.json` (`adapter`, plate top 3.1), `build_a.py` (5 blind-insert bosses for the adapter screws; checks against the v41 plate and tip)
Checks: 50 of 50. A rests on the v41 plate with 0.06 mm gap and no overlap; 0.50 mm clear of the v41 rails, nose blocks and plug well; all 5 adapter screws pass through solid plate; dish fit 0.89 mm
Dims now: unchanged (A 235.9 x 201 x 36.9, kit 492 wide)
Not done in A-3: the adapter as one new solid (plate with the new holes + tip with rails, nose blocks, plug well and cover), and the cable path from A's Starlink exit to the dish's plugs. The latch itself is v41's, verified in CAD only, never on a real dish
Open risks: R1 to R11
Next: finish A-3 and A-15 (adapter solid, Starlink exit and cable path), A-13 strap, A-11 drip edges, wall scan; Phase 4 dock detail; then section 9 audits (seeded faults, reviewer) and Gate 2

## Iteration 8, 29 Nov: dimension audit after Adi's review of the first model
- Adi: battery and Pi look too big; audit; consider Pi on the board or a board shaped round the Pi. Then: A's battery is the 57.6 Wh pack.
- Audit against sources: battery was the wrong part (K157 137 x 110 x 28 from the brief; real pack 132 x 109 x 19, vendor page re-read today). Pi 5 board 85 x 56, ports 3 past the edge (official drawing, re-read today); the drawing gives no heights, so the 31.2 stack height (Duo, 12 mm standoffs, 16 mm USB stack) is still assumed. Pi box in the layout 92 x 56 = board + ports + 4 mm flex loop: correct in plan.
- Consequence: floorplan F4 is no longer the right answer; thickness is now set by the Pi stack and by the board standing on the dish flank. D18 logged. Layout geometry not changed yet.
- PCB session's connector table arrived (asks: pedestal stops at Yb 84; board 6 mm wider). On hold with the floorplan.
- Next: block study of thinner floorplans with the 19 mm pack, after Adi's answers on the Pi stack and the lower strip.

## Iteration 9, 29 Nov: low-overhang floorplans (block level)
- Adi: flat battery, this Pi and the board, limit the overhang. Grid search of battery 134 x 111 x 20, Pi 117 x 57 x 31.2 (with plug room) and a 7,700 mm2 board (16.6 tall) against the dish ray-cast, 3.4 mm under each block.
- Result (overhang below the dish edge / thickness): all on the dish back 20 / 40.0; Pi in a strip 62 / 33.5 (37.5 without dropping the strip floor); battery alone in the recess 80 / 28.5. Zero overhang costs 46. Picture `out/views/floorplan_low_overhang.png`, script `scripts/floorplan_low_overhang.py`.
- Not included yet: walls between parts, seal band and screws, ports, docks, harness room, Starlink cable path. Each adds a few mm.
- Next: Adi picks; then rebuild layout.json and the shell for that plan.

## Iteration 10, 29 Nov: preliminary trapezoid slab (Adi's second sketch)
- Adi: thin slab, trapezoid like the PeakDo, Pi + board in the upper part, a bar battery along the bottom; find a battery that fits; make a preliminary CAD model.
- Battery found (candidate, not ordered, not decided): BatterySpace PR-CU-R567, 12.8 V 6.6 Ah 84 Wh, 8 x 26650 side by side, 210 x 72 x 28, 726 g, 18 AWG 12 in leads, 7 A PCB + 7 A polyswitch, charge 1.32 A standard / 3.3 A max, build to order 5 days, $120.75 (vendor page read 29 Nov). No one-row 57.6 Wh 18650 pack found as a stock item.
- `scripts/prelim_trap.py` (+ `prelim_trap_render.py`): shell + lid + real-size parts. 18 of 18 checks: one valid solid, every part clear of the shell and of each other, shell clear of Starlink's STEP on both sides (gap 0.90).
- Result: 257 wide x 158 tall x 41.7 thick, hangs 32 mm below the dish. Levels: Pi top 37.6, battery 10.7 to 38.7 (it sits partly over the recess sides), board underside 23.7, board parts to 38.3.
- The battery sets the thickness (28 mm pack over the low sides). Board is a U with 8,050 mm2; Starlink plugs pass under it.
- Not modelled: seal, screws, ports, B docks, Starlink plug cover and cable path, latch plate tie-in, mounting posts, fillets. Pi stack height still assumed (Duo, 12 mm standoffs).
- Outputs: `out/step/prelim_trap_{base,lid,assembly}.step`, `out/views/prelim_trap_*.png`.

## Iteration 11, 29 Nov: Adi's third sketch, two battery variants (preliminary)
- Adi: not the Pi lying across. Pi upright in the middle, board hugging it tight (cables run over the board), battery below; one CAD with the battery flat, one with it vertical.
- `scripts/prelim_vert.py flat|edge`: trapezoid shell inside the recess (2 mm from the recess wall), Pi upright (top just under the Starlink plugs, sockets down), U-shaped board 12,820 mm2 on the recess floor level with 0.5 mm to the Pi, the Pi's plug room over the board's bridge, R567 bar battery below the dish edge.
- flat: 248 wide x 200 tall x 39.6 thick, hangs 88. edge (battery on its long edge, front 2 mm behind the dish's front face): 248 x 156, 39.6 thick above and 77.9 deep at the battery (66.9 behind the recess floor), hangs 44. 18 of 18 checks each, shell 0.99 mm from Starlink's STEP.
- Thickness of the upper part is set by the Pi stack alone (37.6 assumed); the board's parts end at 22.1.
- Same gaps as iteration 10: no seal, screws, ports, docks, plug cover, posts, fillets.

## Iteration 12, 29 Nov: Pi and board pushed up, battery alternatives
- Adi: right direction; push the board and Pi up further; check two battery links; CAD with the second (R567).
- Pi turned sockets-up: its USB / Ethernet plugs (d 21.6+) now sit over a tunnel in A's floor that covers the Starlink plugs (d up to 15), and the RJ45 faces the dish's Ethernet port. The battery moves up to 1.5 mm under the board. Board bridge under the Pi's lower end cut to 6 mm; board 11,785 mm2.
- `prelim_vert.py` re-run: flat 248 x 208 x 39.6, hang 70 (was 88); edge hang 38 (was 44), 77.9 deep at the battery. 18 of 18 each, 0.99 mm to Starlink's STEP.
- The Pi cannot go higher: its base (d 6.4) would meet the Starlink plugs and their cable bend (to about y -40, assumed bend room, not measured).
- Batteries read on the vendor pages 29 Nov: product 266 (16 A, 140 x 56 x 65 brick, UN38.3 passed, charge max 6.6 A): too thick for a slab. PR-CU-R567 (7 A, 210 x 72 x 28, UN38.3 passed): modelled. Same bar shape: CU-JAS440 8 Ah 102.4 Wh 210 x 72 x 28 (over 100 Wh, not UN38.3 tested); CU-J248 20 A 210 x 72 x 40 and CU-J249 16 A 211 x 68 x 42 (both not UN38.3 tested).

## Iteration 13, 29 Nov: lower part as a dish-width rectangle
- Adi: do not hug the battery; below the dish make it a rectangle as wide as the dish corners. `prelim_vert.py`: the trapezoid's slanted sides run on to the dish width (x +/-130 at 6.5 mm below the dish edge), then straight down. Flat: 260 x 208 x 39.6, hang 70; 18 of 18; 25 mm free each side of the battery.
- PeakDo LinkPower 2 (retailer listing): 243 x 115 x 27 mm, 667 g, 99 Wh. Ours is 12.6 mm thicker; the Pi stack (31.2 assumed) sets it, then the 28 mm battery (about 37).
- Open, found while answering Adi: (1) the board's bottom edge is 1.5 mm from the battery, so right-angle plugs have no room there (PCB session wants 20 to 24 mm past two straight edges): needs the battery 20 mm lower, a shorter board, or connectors on the wings' top edges; (2) B docks: A's sides are now slanted and inside the recess, only the 64 mm tall lower rectangle has straight side walls; (3) battery 1.5 mm from the board (brief: 10 mm or a rib from hot parts); (4) the lid is 16 mm above the board's parts, so the heat pedestal gets taller; (5) Starlink cable bend room under the tunnel is assumed.

## Iteration 14, 29 Nov: minimum overhang inside the recess-trapezoid shell
- Adi: still too much overhang; push Pi and board up, do not leave the board's bottom strip thin, bring the battery closer.
- Finding: with the Pi upright the battery cannot rise above the Pi's lower end (y -134.5) plus the board's bridge. The Pi cannot rise because the NVMe Base (d 6.4) would meet the Starlink plugs and their bend (tunnel to y -40, assumed). With a 12 mm bridge (was 6) the upright layout hangs 76 (variant `flat`, board 13,209 mm2).
- New variant `across`: Pi lying across the top of the recess (y -99.5..-43.5), its plugs to one side above the board; board = full-width strip 25 mm deep under the Pi plus two wings, 8,146 mm2; battery 1.5 mm under the strip, 24 mm of it inside the recess. 260 x 163 x 39.6, hang 54. 18 of 18, 0.99 mm to Starlink's STEP.
- Area bound: the recess below y -40 holds about 19,500 mm2; Pi 5,250 + board 7,800 leaves about 6,400 for the battery, so about 46 mm of hang is the floor for this shell with a flat 210 x 72 battery; 54 is 8 mm above it.
- Still open as iteration 13: connector plug room at the board's bottom edge, B docks, battery 1.5 mm from the board, Starlink plug cover (in `across` the box stops below the plugs, nothing covers them yet).

## Iteration 15, 29 Nov: port plan proposal for the Pi-across layout
- Adi likes the Pi-across layout (54 mm hang); asked for a port plan: Starlink power out of the left like the PeakDo, Ethernet out of the right, ideas for the AudioMoth and solar ports.
- `scripts/port_plan.py` -> `out/views/port_plan.png` (seen from behind). Proposal: 1 Starlink power lead top-left, 2 Ethernet top-right, 3 solar bottom-left corner cut, 4 AudioMoth USB bottom-right corner cut, 5 button right side wall, 6 vent and 7 sensor M8 on the bottom wall. Pi mirrored so its sockets are on the right, next to the Ethernet exit. Bottom corners cut at 45 degrees (26 mm) to make down-and-out port faces.
- Web, 29 Nov: Starlink Mini power socket is a 5.5 x 2.1 barrel with Starlink's own gasket (retail listings, forum; the manual's 2.5 looks like a misprint), 12 to 48 V. PeakDo LinkPower 2 uses a short DC cable into the dish; its exit position was not confirmed from text sources (Adi: left edge).
- Not checked: cable loop room between the box top (y -40) and the dish sockets (plugs end about y -22, 18 mm of free cable), hand room at each port, B dock position. No geometry built.

## Iteration 16, 29 Nov: ports modelled on the Pi-across layout
- Adi: not sure about the 45 degree corner ports; wants a full picture with the ports in; power button nicer and easier.
- `scripts/prelim_ports.py corner|side`. Corner style fails: with a 20 mm corner cut the solar gland and the USB socket both run into the battery's lower corners (26 mm also clips the battery). It would need the box about 8 to 10 mm longer (estimate). Not built further.
- Side style passes 22 of 22: square corners; left side wall: two M12 solar glands (y -166 / -188) and the vent; right side wall: 19 mm lit push button (y -166) and the USB socket (y -188.5); sensor M8 on the bottom wall in the right bay; battery moved 3 mm to the left to give 25 mm behind the right wall. Starlink power lead top-left and Ethernet lead top-right, entries potted in the top wall at d 33.5 (over the Pi's header, no room for a gland nut behind the wall), right-angle plugs at the dish so the cables rise from the sockets and curve back to the box; the leads stay under the box's back face.
- Assumed sizes: USB socket body, the 19 mm button (20 mm behind the wall), right-angle Starlink barrel and RJ45 plugs (not sourced yet). B docks still unplaced: both side walls of the lower part now carry ports.
- Button behaviour proposed to Adi (needs the PCB session's supervisor): momentary, press = on, hold 3 s = clean shutdown, hold 10 s = force off; ring light steady / slow pulse / fast blink / off.

## Iteration 17, 29 Nov: ports in corner pockets, wire runs checked
- Adi: the solar wiring has nowhere to go (blocked by the battery); what are the three things on the right; only AudioMoth and power needed; the ports look ugly where they are.
- He was right about the wiring: in plan there are only 1.7 to 4.7 mm between the battery's upper corners and the slanted wall. The battery model was also wrong: R567 is 8 cells side by side with their axes along the 72 mm side, so its two short ends are round (R about 13), not its long edges. Fixed in `prelim_vert.py`. Wires pass the pinch high up, beside the round end and under the lid.
- `prelim_ports.py notch`: a pocket cut out of each bottom corner (21 wide x 25 tall). Left pocket roof: one fixed twin-core solar lead (potted entry, MC4s on its end). Right pocket roof: small sealed USB-C socket for the AudioMoth, and a small vent above it. Lit 16 mm push button on the left side wall above the pocket. The M8 sensor socket is dropped (sensor inside, behind the vent). Battery centred again.
- Solar pair (drawn 5.2 mm round) and USB lead (4 mm) swept from each port past the battery end to the board / Pi: both clear of battery, board, Pi, shell and lid. 24 of 24 checks; 260 x 163 x 39.6, hang 54; 0.99 mm to Starlink's STEP.
- Assumed: USB socket (M12 thread, 19 mm nut), 16 mm button (18 mm behind the wall), potted lead entries, right-angle Starlink plugs. Plugs in the pockets hang below the box's bottom edge when fitted.

## Iteration 18, 29 Nov: continuous outline, ports on the bottom wall, latch question
- Adi: no pockets, one continuous shape like before; figure out the ports; will it stay tight without the v1 lock into the Starlink Mini.
- `prelim_ports.py flush`: trapezoid runs up the recess to y -12 over the Starlink plugs (tunnel under the floor), square bottom corners. Fixed solar lead and the vent at the left end of the bottom wall, AudioMoth USB socket at the right end, 16 mm lit button on the right side wall. Starlink leads leave the top wall above the tunnel and drop into right-angle plugs. 260 x 191 x 39.6, hang 54. 25 of 25, both wire runs clear, 0.99 mm to Starlink's STEP.
- Latch: the model has NO retention to the dish. Checked: the v41 adapter plate (divot latch arms, key channels) fits under this box untouched (0.0 mm3; plate x +/-114, y -149..11, d -1.2..3.0), and the box's sides are on the same line as v41's (2 mm inside the recess wall / lip edge). Not carried over yet: the rails under the flank lips (y -4..-56) and the nose blocks under the port-pocket roof, which take the pull-off load in v41, and the 5 plate screws. That is requirement A-3 and is the next thing to build.

## Iteration 19, 29 Nov: latch confirmed by Adi, B pack brainstorm (numbers only)
- Adi: the v1 lock clicked perfectly on his real dish and held very well. Keep it (carry the rails and nose blocks over: A-3).
- PeakDo (text sources only): "slots into the back", "custom snap-on", "slides into the same slot as the SpaceX tilt mount": it uses the dish's kickstand slot too.
- B pack positions against the dish ray-cast, A = the flush model (39.6 thick), 3.4 under each pack, 2 over: one 57.6 Wh flat pack centred on the upper dish back (x +/-67, y 38..150) 43.5; two upright side by side on the upper back 47.2; custom one-row 57 Wh bar (222 x 70 x 20) across the top of the dish back 38.3, a second one below it 50.0; 84 Wh bar on the upper back 46.6; nothing fits beside the trapezoid inside the dish outline; side wings past the dish sides about 25 thick, kit about 490 wide. No geometry built.

## Iteration 20, 29 Nov: B packs adapted to the new A (side wings, magnetic dock), preliminary
- Adi: build off the existing B pack design and adapt it to this geometry; magnetic (or DuraSwap snap-on) connection, not Powerpole.
- `prelim_ports.py kit`: the earlier B shell (57.6 Wh flat pack, 24.9 thick with a 1.5 mm aluminium lid, back face flush with A) docked on each side wall of A's lower part. B shell 126.5 out x 139 long x 24.9; kit 517 wide. Dock centre y -178, d 27.15 (B's mid thickness): Mill-Max Maxnetic 6-position, spring half on a 42 x 12 carrier behind A's wall (dead until switched), shrouded target on B, two 5 mm alignment pins. The same B part serves both sides turned over (not rotated in plane, because the dock is near the pack's lower end).
- A's side wall is only 47 mm tall against B's 139 mm edge, so B's upper 90 mm stands beside the dish's side edge, 2 mm clear. A hook on B over the dish's side edge is drawn to stop it swinging; concept only.
- Both side walls are docks, so the ports are all on the bottom wall: left end solar lead (d 31) and the 16 mm button (d 14.5); right end AudioMoth USB (d 14.5) and the vent (d 31.5). Wire runs re-swept. 28 of 28 checks: dock parts clear of ports, battery and wires; B clear of A and of Starlink's STEP (0.59 mm at the hook).
- Not modelled: latches (dock_loads.md says retention at both face edges, about 291 N each under a 50 N pry at B's far end; with the dock at B's lower end the pry about the long axis is worse and the hook has to share it), face gasket, B fuse position is a guess, DuraSwap variant (body size still unknown: Amphenol drawings not obtained).

## Iteration 21, 29 Nov: B packs as wings along A's slanted sides (preliminary)
- Adi: the side-wall wings are ugly; the packs should hug the trapezoid; same batteries as the old design; sleek like the old design.
- Battery taken as the 57.6 Wh flat pack of the brief (132 x 109 x 19). The TEDx wing pack (LF-H, 110 x 71 x 39) would make a wing about 63 mm thick on the dish back. To confirm with Adi.
- Geometry limits found: no flat pack fits beside the trapezoid inside the dish outline (the triangle each side is about 6,200 mm2 against a 14,400 mm2 pack), so a hugging pack overhangs the dish side. `prelim_ports.py wing`: each B shell (139 x 126.5 x 24.9) lies with its long edge on A's slanted wall, turned 31 degrees, lower inner corner at y -180 so the dish back under it stays 1.27 mm clear with B's back face flush with A's. Kit 498 wide, B spans y -175..0. Magnetic dock (Maxnetic) on the slanted wall at about y -95, two alignment pins; carriers clear of the board parts and the wire runs. 28 of 28 checks.
- Long side on the slant with the corner at the knee would be 475 wide but 3.9 mm proud of A. Latches, gasket and edge styling not modelled.

## Iteration 22, 29 Nov: B packs upright with one arm to the trapezoid (preliminary)
- Adi: the swept wings are terrible. Packs upright along the sides of the trapezoid, joined to it only about halfway up.
- `prelim_ports.py up1`: each B shell (115.8 x 139 x 24.9, pack upright) stands just outside the dish's side edge, level with the trapezoid (y -151..-12), back face flush with A. One arm 40 mm tall crosses the dish back at the pack's mid height (y -81.5) to A's slanted wall, where the Maxnetic dock and two pins sit. Kit 495 wide. 28 of 28; B 1.16 mm from Starlink's STEP.
- `up2` (packs 31 mm higher and 19.5 mm in over the dish back, kit 456) fails: the dock lands on the Pi and its plug room, and the pack touches the dish. Not pursued.
- Not modelled: catches, gasket, fuse, arm shaping. The arm is the only link, 46 mm long: the pack's weight and any knock lever on it; no load sum yet.

## Iteration 23, 29 Nov: reference search for the B packs, rear lay-on packs modelled (preliminary)
- Adi rejected the upright packs with an arm; asked for a deep search of similar geometries and to add the most applicable.
- Two web research passes (Starlink Mini battery products and maker designs; add-on battery archetypes in other products). Findings: no product or maker design found with two battery modules on the back of a Mini: every back-mount is one pack in the kickstand recess (PeakDo LinkPower 1: trapezoid slab 243 x 115 x 27, slides toward the ports until it clicks, cable in a notch at its top edge; quick-start PDF), every dual-battery design is a separate cabled box. News reports of a Starlink Mini 2 with a 71 Wh snap-on battery and a multi-pin weatherproof connector (shape not published; not verified beyond news text). Closest precedents for two flat packs: dual battery plates in camera gear (two packs side by side on one face) and laptop slice batteries (hook one edge, swing down, latch with a second action). Every non-magnetic system that carries weight uses a two-action release. Pogo connectors need face-on mating, so Maxnetic suits lay-on docks; DuraSwap suits sliding docks.
- `prelim_ports.py rear`: both packs upright, side by side on A's back face, bottom edges level with A's, together exactly the dish's width (2 x 129.5 x 139 x 24.4, 2 mm back-edge chamfer). Face-on Maxnetic per pack in a 14 mm zone along the packs' meeting edge, over the Pi board where A has depth under its lid (connector centre x +/-6, y -75); two pegs and a catch block per pack. Ports as the flush style (button back on the right side wall). 29 of 29 checks; packs 26.7 mm from Starlink's STEP.
- Cost: 64.5 mm thick over the lower 139 mm with the packs on (39.6 without). Kit width 260, hang unchanged at 54. Open: the packs are on the face that meets the tree and the strap; catch and gasket are blocks only; connector holes go through A's aluminium lid.

## Iteration 24, 29 Nov: B pods from Adi's reference picture (preliminary)
- Adi: packs on A's back are out (a kickstand goes there). He gave a concept picture: a chunky faceted battery module on each side of the trapezoid at its lower corners, long axis along the slanted side, docked with magnets, pogo pins and a key; battery marked LiFePO4 4S3P 57.6 Wh, about 110 x 71 x 39, module about 120 x 81 x 47, kit about 330 wide.
- So the B battery is the TEDx pack, BatterySpace LF-H1P6S4R2WRH-V1 (110 x 71 x 39, vendor nominal, on hand), not the 132 x 109 x 19 flat pack. D18's note on B and the earlier B models used the wrong pack.
- `prelim_ports.py pod`: module 120 along the slant x 81 out x 45 thick, bottom level with A's bottom, inner face following A's side wall then its slant; battery lying 39 thick. Dock on A's side wall (Maxnetic 6-pin, two pins, four magnets drawn on the pod face). Ports all on A's bottom wall as in the kit style. 29 of 29 checks; pod 1.33 mm from Starlink's STEP.
- Real-dish differences from the picture: kit 457 wide (picture 330) because A is as wide as the dish at the bottom and the pods stand outside it; pod back face 53.6, 14 mm proud of A's 39.6, because part of each pod lies over the dish back (7.6 high there) and the pack is 39 thick. Higher up the slant the kit narrows (401 at the knee) but the pods get 20 mm proud.
- Not modelled: pod hollowing (drawn solid round the battery), key, catch, gasket, LEDs; magnets alone are not retention.

## Iteration 25, 29 Nov: pods moved up onto the slanted sides (preliminary)
- Adi: move the pods farther up A and closer to the reference picture.
- `prelim_ports.py pod2`: each pod (126 along the slant x 90 out x 45 thick, 7 mm back-edge chamfers) starts at the knee and runs up the slanted side to dish y -5, pitched 7 degrees so its underside follows the dish back (1.13 mm clear of Starlink's STEP). Dock on the slanted wall at about y -95: Maxnetic, two pins, four magnets drawn. A's lower side walls are free, so the ports are the flush layout again (button on the right side wall).
- Numbers: kit 414 wide (was 452). Pod back face 46.8 at its lower end rising to 60.7 at its upper end; A is 39.6, so the pods stand 7 to 21 mm proud. Cause: the dish back beside the slant rises from 0 at the bottom corner to about 15 at y -50, and the pack is 39 thick against A's 39.6 total.
- 29 of 29 checks. Still blocks: pod drawn solid round the battery, no key, catch, gasket, lights.

## Iteration 26, 29 Nov: B packs as in Adi's plan sketch (preliminary)
- Adi's sketch: each B pack fills the space beside A: inner edge on A's slanted side, top edge level with A's top, outer edge parallel to the slant, then straight down beside A's lower strip. The kit's outline is A's shape scaled up.
- `prelim_ports.py hex`: B outline as sketched, 94 wide across, top at y -12 (A's top), bottom at A's bottom. LF-H pack (110 x 71 x 39) lies along the slant inside, pitched 7 degrees with the back face; above the pack's upper end the back face falls away at 30 degrees to a low tip. Dock on A's side wall (Maxnetic, two pins, four magnets drawn); A's ports on its bottom wall. Kit 449 wide. 30 of 30 checks; 1.05 mm to Starlink's STEP; the pack is wholly inside the outline.
- Heights: B's back face 36.6 at the bottom (3 mm below A's), rising to a crest of 61.4 (21.8 proud of A) over the pack's upper end. Underside goes to -8.7 at the lower outer corner, which is off the dish.
- Blocks only: B drawn solid round the battery; no key, catch, gasket or lights.

## Iteration 27, 29 Nov: B packs flat on the outer third of A's back (preliminary)
- Adi rejected the sketch-outline packs: "just have the B pack lay on top of the outer 1/3 of each side of the trapezoid".
- `prelim_ports.py top3`: one LF-H pack (110 x 71 x 39) flat on A's back at each side, pack shell 91 across x 116 up x 45 thick, outer edge flush with A's side, bottom flush with A's bottom, 5 mm back-edge chamfers. 78 mm free strip up the middle for the kickstand. Kit width 260, hang 54 as A alone.
- Thickness 85.1 at the packs (39.6 elsewhere). Face-on Maxnetic per pack through A's lid at x +/-118, y -169.5: the empty space beside A's battery is the only spot under that part of the lid with depth for the connector. Two pegs and a catch block per pack. Ports all on A's bottom wall (solar lead and button left, USB and vent right) because the connectors now share those two spaces. Wire runs re-swept. 29 of 29; packs 30 mm from Starlink's STEP.
- Open: with the packs on, the kit is 85 thick and the packs are on the face toward the tree and strap; kickstand not designed, so the 78 mm strip is unchecked against it; catch and gasket are blocks.

## Iteration 28, 29 Nov: A with a rectangular lower half, B packs on its straight sides (preliminary)
- Adi: packs on A's back look better but still janky; should the bottom half of the trapezoid be rectangular with the B packs attached to that?
- `prelim_ports.py band`: A's lower 120 mm is the dish's full width (two shoulders over the dish back beside the trapezoid, y -83..-156), trapezoid above. Each B pack (LF-H 110 x 71 x 39; shell 88.3 across x 120 x 45) docks on A's 120 mm flat side wall, just outside the dish's side edge: back, top and bottom flush with A's rectangle; its front is at d -5.4 (A's is 3.1; the dish's front face is -13). Maxnetic at mid wall, two pins, four magnets drawn. Ports on A's bottom wall. Kit 440 wide, 39.6 thick at the back everywhere. 29 of 29; A 0.90 mm and B 1.49 mm from Starlink's STEP.
- Gains over every earlier B position: one flat back, a dock wall as long as the pack, plain rectangular packs, and A gains two shoulder volumes (about 40 x 70 mm each in plan, 26 to 36 deep) for connectors and ports. Cost: 440 wide; A covers two more triangles of the dish back.
- Not modelled: catch, gasket, pack hollowing, use of the shoulders (ports and button could move there).

## Iteration 29, 29 Nov: back to the packs on A's back, refined (preliminary)
- Adi rejected the rectangular-lower-half band ("horrid"); revert to the packs on the outer thirds of A's back and refine that.
- `prelim_ports.py top3` refined: pack outline with its upper outer corner cut parallel to A's slanted side (as close to the battery corner as the wall allows), 5 mm back facets, 1.2 mm undercut where the pack meets A (shadow line), a low cradle rim on A's back round each pack, the catch block replaced by a release slider let into the pack's back face, four charge lights on the bottom edge. Geometry otherwise as iteration 27: 91 x 116 x 45 packs, 78 mm centre strip, kit 260 wide, 85.1 thick at the packs. 29 of 29 checks.
- Still not real: the catch behind the slider, the gasket round the connector, the pack as a thin shell. The pack's upper outer corner still overhangs A's slanted side by about 23 mm (the 71 mm wide battery does not fit inside A's outline at that height).

## Iteration 30, 29 Nov: B packs as a band under A (preliminary)
- Adi: the packs on A's back look randomly placed and will get in the way of the kickstand.
- Positions now tried and rejected by Adi: straight side wings, wings along the slant, upright with an arm, corner pods (two heights), his sketch outline, on A's back (full and outer thirds), rectangular lower half with side packs.
- `prelim_ports.py chin`: the two LF-H packs end to end under A's bottom edge, each in a shell half the dish's width (129.5 x 76.8 x 45), back face flush with A's. Kit stays 260 wide and 39.6 thick at the back; A's back and sides are untouched. Dock on A's bottom wall beside A's battery: a 4-pin connector standing across the wall's height (a 6-pin is 38 long and A's wall is 32.6 inside), two studs. Ports on A's short side walls (solar lead and vent left, button and USB right). 29 of 29 checks.
- Cost: hang below the dish 131 mm with the packs on (54 without). Assumed: a 4-pin Maxnetic about 30 long (2 pins per pole, 10.4 A by the per-pin rating; length not from a drawing).

## Iteration 31, 29 Nov: B packs standing on edge along A's slanted sides (preliminary)
- Adi rejected the band under A; asked whether the models match the pack size; wants the packs vertical against the trapezoid's edges, sliding on nicely.
- Pack size in every model since iteration 24 is the LF-H at 110 x 71 x 39 (vendor nominal); what differed was which side lay down. His reference picture reads as the pack on edge (module footprint about 120 x 47, 81 tall, kit 330 wide), which I had built lying flat (81 out, 47 thick).
- `prelim_ports.py fin`: pack on its 110 x 39 side along each slanted side from the knee up. Pod 130 along the slant x 45 out x 77 tall, pitched 7 degrees with the dish back; kit 341 wide. Pod back face 79.1 at its lower end and 93.0 at its upper end, against A's 39.6. Pushes on square to the slanted wall: two pins, four magnets drawn, a 4-pin connector standing in the pod's lower end (assumed about 30 long). Ports as the flush layout. 29 of 29 checks; 1.06 mm to Starlink's STEP.
- Not modelled: the catch, a rail, the gasket, pod hollowing.

## Iteration 32, 29 Nov: A as a plain rectangular slab (preliminary)
- Adi rejected the on-edge pods and my proposal to move the batteries out of A. His idea: make A a rectangular slab on the connected (lower) half of the dish back, then add B packs later.
- `prelim_ports.py rect`: A's outline is a 260 x 191 rectangle (dish y -12 down to -203), underside still following the dish back. 26 of 26 checks; 0.90 mm to Starlink's STEP on both sides. Same parts inside as the flush model, same 39.6 thickness and 54 hang.
- Gain: two shoulders beside the recess, 11,230 mm2 of floor in total, 14 to 35 mm deep inside (median 28); 10,480 mm2 is deep enough for the board and its parts, 3,750 mm2 for the 28 mm battery. So the board could move into the shoulders and the battery could move up under the Pi (hang would drop; not built). Straight side walls 191 tall for docks.
- Note: the iteration 28 band style's pack functions were lost when the top3 functions were rewritten; that style no longer builds (it was rejected).

## Iteration 33, 29 Nov: PeakDo research (two web passes)
- Adi: hates the rectangular A too; wants A as close to the PeakDo as possible; asked for deep research on PeakDo's architecture and how they extend battery packs.
- Architecture (PeakDo manuals and FCC photos for LinkPower 3 and Ultra; maker Shenzhen WestMicro, FCC grantee 2BPRF): all flat models share one trapezoid shell 243 x 115 x 27 mm, about 645 to 667 g, 99 Wh; narrow edge about 130 with a notch about 75 x 20 (scaled from photos) holding the DC output jack; sits in the kickstand recess, wide edge about flush with the dish's bottom edge; "slide toward the Starlink Mini until you hear a clicking sound", no strap or screw, release not described; separate short 5.5 x 2.1 lead making an S-bend in the notch; ports, LCD and button on the wide edge; IP65 (LP1 IPX4). Inside LP3: one flat block of five 21700 cells about 105 x 70 x 21 and one corner PCB about 90 x 75, thermal pads to metal plates on the outer face. Output 15 to 21 V, 65 W.
- Extension: no slab takes a second battery. Extra energy comes through an input: USB-C PD, DC barrel and a magnetic breakaway DC port (charging only; 12 to 30 V, 65 W), with a bypass mode that feeds the dish from outside power. The only stacking product is the LinkPower Pod 1, a 99 Wh cylinder that is a tripod base and feeds the slab. Rivals (Ravion, Ennzia, TECSTR) are single packs with an input; multi-battery products are separate cases or tool-battery docks on a cable; Starlink's announced Mini 2 has one removable 71 Wh pack on a multi-pin connector (news only).
- Consequence for Dome: PeakDo's shell holds about 155 cm3 of cells and a small PCB; Dome A holds a Pi stack (31 tall), a 7,800 mm2 board and a battery, so it cannot be 115 x 27. The market's way to add capacity is an external pack into a dedicated input, not docked modules.

## Iteration 34, 29 Nov: the TEDx shape made thin (preliminary)
- Adi: he wants the B extension packs, so drop the PeakDo form; take the TEDx prototype's shape for A, much thinner, and work from that design.
- `scripts/prelim_tedx.py`: TEDx plan from `tedx/layout.json`: A column x +/-75.1 with an ear each side at the top (to 115.1, down to y -37.4), wings at x 75.7..152.9 notched round the ears, bottom y -181.1. A's top is y -5.0 (TEDx -1.5). One LF-H pack flat in A (on the recess floor, d 6.4..45.4), Pi across above it, board (8,309 mm2) at the top across the ears with a tab down beside the Pi; one LF-H flat in each wing where TEDx had it. Each wing drops on 12 mm low and slides up to the ear's lower face: face-on 4-pin connector there (assumed about 30 long). Ports on A's bottom wall beside the battery: solar lead and vent left, USB and button right.
- Numbers: kit 305.8 wide x 176.1 tall, hang 31.6 (as TEDx). One flat back at 58.7 behind the recess floor (TEDx: A 80.0, wings 56.9). The wings set the 58.7 (pack over the dish's raised back at 16.6); A alone would need 48.4, so A has about 10 mm spare inside under its lid.
- 22 of 22 checks: valid solid, parts clear, wing clear of A home and at the start of its slide, A 0.9 mm class and wing 0.93 / 1.30 mm from Starlink's STEP.
- Changes versus the trapezoid A: A's battery is the LF-H (57.6 Wh) not the 84 Wh bar; kit 173 Wh with both wings. Not modelled: latch plate tie-in, wing catch (TEDx used a finger and a screw), seals, kickstand, Starlink leads, wing interior beyond the pack.

## Iteration 35, 29 Nov: TEDx shape without the ears (preliminary)
- Adi: with a magnetic connection the ears are not needed; power goes across magnetically and a support screw can hold the wing.
- `prelim_tedx.py`: A is a plain column x +/-75.1 (150.2 wide), wings plain rectangles x 75.7..152.9, all y -181.1..-5.0, one flat back at 58.7. Dock on A's side wall: 4-pin magnetic connector along y at y -60..-30, d 25 (above the wing's pack, below A's board); the wing drops on from behind 3 mm out and moves in onto it; a lug on A's side (y -22..-12) enters a pocket in the wing and one screw from the wing's back goes into it. The wing's underside is relieved so it clears the dish both home and 3 mm out.
- Without the ears the board no longer fits beside the Pi, so it is a second layer over the Pi: a plain 140 x 89 rectangle (12,460 mm2), underside at d 39.6 (2 mm above the Pi's sockets), parts to 54.2 under a lid at 57.2. A now uses the thickness (A alone would need 56.2).
- 22 of 22 checks. Kit 305.8 x 176.1 x 58.7, hang 31.6.
- Open: the Pi is under the board, so the Pi's processor needs a heat path (window in the board or a side path); the screw and lug are sized by eye; connector length assumed; catch load not summed.

## Iteration 36, 29 Nov: thickness trimmed on the ear-less TEDx shape (preliminary)
- Adi: yes to this base; minimise space wherever possible; where it is too thick, reduce it.
- A: the board over the Pi drops from 2 mm above the Pi's sockets to 2 mm above its pin header (underside d 32.1) and is notched round the sockets and their plugs: 9,042 mm2. A's back falls from 58.7 to 48.7 (set equally by the board's 13 mm parts and the 39 mm battery).
- Wings: floor stack under the pack cut to 1.0 gap + 1.6 floor + 0.3 pad and 0.5 + 1.6 over it: back at 56.7 (was 58.7). They stay 8 mm proud of A because the pack's inner third lies over the dish's raised back (12.2 high there). Tried rolling the pack 8 degrees with the dish (outer edge 10 mm lower): the pack's top corner then leans 5.4 mm outward and the kit grows about 10 mm wider, so dropped.
- Kit 305.8 x 176.1, hang 31.6, A 48.7, wings 56.7. 22 of 22 checks.
- Ways to go lower that cost something else (not done): wings flush with A needs their packs off the raised dish back, kit about 381 wide; A below 48.7 needs a thinner battery than the 39 mm pack.

## Iteration 37, 29 Nov: styling pass on the TEDx-shape kit (preliminary)
- Adi: it must look very modern and sleek, like a SpaceX piece of hardware.
- `prelim_tedx.py`: one flat back at 56.7 across A and both wings (A raised from 48.7 to the wings' level; the kit's overall thickness is unchanged and A keeps 8 mm of spare room inside); only the kit's four outer plan corners are rounded (R12), the corners at the two seams are near-sharp (R1.5) with a 0.6 mm seam; 45 degree back facets cut through all three parts at once so they line up: 10 mm along the whole top edge, 3 mm round the sides and bottom (sized so they miss the packs: checked); below the dish's edge the wings come down to A's underside so the bottom edge is one line; one graphite finish. 22 of 22 checks.
- Not done: A's lid is drawn as one faceted cap (not a flat sheet), logo, port recesses, real shells and seals.

## Iteration 38, 29 Nov: TEDx edge treatment and battery fit check (preliminary)
- Adi: chamfer the edges as on the TEDx prototype, make it as sleek as possible, make sure the battery fits in the main body.
- Edge treatment taken from TEDX_DESIGN "Style" / `tedx_build.py`: one 45 degree back-edge chamfer on every exposed back edge, sized from the wing pack (3.0 mm: keeps 1.6 mm of wall at the pack's edge; TEDx built 1.5); a 34 mm plan facet on each wing's top-outer corner (TEDx cap; the inside is empty there) with the same back chamfer along it; wings' bottom-outer corners R7; seam corners near-sharp; graphite A, titanium-grey wings. Skirt under the wings removed again (empty volume).
- Battery in A, new check: a box at TEDx's worst-case pack size 111.6 x 72.5 x 39.6 with 1.3 mm a side and 1.5 over it touches nothing (shell, lid, Pi, board, ports, docks). Room at nominal size: 5.5 to the bottom wall, 2.5 to the Pi, 13.5 and 21.5 in the side channels, 9.8 over it. Ports moved 0.5 mm and the vent and lead boss made smaller to pass.
- 23 of 23 checks. Kit 305.8 x 176.1 x 56.7, hang 31.6.
- Not done: ports recessed (no room beside the battery for a recess without widening A), logo, facet end blends.

## Iteration 39, 29 Nov: back to the thin trapezoid A, TEDx wings on its slanted sides (preliminary)
- Adi: the TEDx-shape body is too thick; build off the trapezoid design; add the TEDx side packs on the trapezoid's long sides.
- Why the TEDx-shape A was thick (told to Adi): its 150 mm width rules out the 28 mm bar battery (210 long), so A took the 39 mm LF-H (48.4), and the board had to go over the Pi (48.7).
- `prelim_ports.py twing`: A is the thin trapezoid again (39.6 thick, 84 Wh bar battery, flush ports). Each wing is the TEDx wing box turned to lie along a slanted side from the knee to A's top: 168 along the slant (TEDx 143.7; lengthened so the dock sits above the plugs in the Pi) x 77.2 out, LF-H pack flat at its lower end, flat back, TEDx edge treatment (3 mm back chamfer, 34 mm facet on the top-outer corner, R7 bottom-outer corner), titanium grey against a graphite A. Dock on the slanted wall near its top (4-pin magnetic connector, two pins, magnets drawn). The wing's underside follows the dish, home and 3 mm out.
- Numbers: kit 388 wide; wing back face 58.3 against A's 39.6 (18.7 proud): the pack lies over the dish's raised back (14.3 high under its upper inner corner) and is 39 thick. 29 of 29 checks; wing 1.09 mm from Starlink's STEP. A's top corners tightened to R5 and the Pi's plug allowance trimmed to its top USB socket to clear the dock.

## Iteration 40, 29 Nov: TEDx design adapted, Pi and board side by side (preliminary)
- Adi's decision: adapt the TEDx design; as thin as possible; Pi and board fitting together with the board NOT on top of the Pi.
- `scripts/prelim_tedx2.py`: A 176 wide (TEDx 150.2) x 173 tall. Inside: the board is one plain 170 x 45.5 rectangle (7,735 mm2) across the top, on a raised level over the Starlink plug tunnel and the dish's raised back (underside d 26.9, parts to 41.5); below it, side by side on the recess floor, the Pi upright with its sockets down (top 37.6) and A's LF-H battery upright in plan, lying 39 thick (6.4..45.4). Nothing is stacked on the Pi or the battery.
- A back 49.0 (worst-case pack 39.6 + 1.5 over it + 1.5 lid); TEDx 80.0, previous thin version 48.7 with the board over the Pi. Wings: TEDx flat pack and edge treatment, back 54.3 (pack over a lower part of the dish back now that A is wider; was 56.7). Kit 331.6 wide x 173 tall, hang 28.5 (TEDx 305.8 / 31.6).
- Dock: 4-pin magnetic connector on A's side wall under the board (y -52..-22, d 19.5); wing comes on 3 mm out and moves in. Ports on A's bottom wall in the two channels outside the Pi and the battery.
- 24 of 24 checks, including the battery at its worst-case size with clearance, wing home and 3 mm out against Starlink's STEP, A 0.95 mm from it.
- A wider is what pays for the side-by-side layout: +25.8 mm of kit width. Not modelled: wing lug and screw (dropped in this rewrite, to add back), Pi heat path (now free above the Pi: 9 mm to the lid), Starlink leads, seals, latch plate.

## Iteration 41, 29 Nov: battery size re-verified, board room question sent
- Adi: this could be fine; are these the real dimensions of the TEDx battery, and is there enough space for the board?
- Battery: BatterySpace product 12976, option LF-H1P6S4R2WRH-V1, vendor page read today: "110mm (4.25") x 39mm(1.5") x 71mm(2.8")", 500 g, 12 x 18650 4S3P in black PVC, 6 in 18 AWG leads, 7 A PCB + 7 A polyswitch, charge 2.25 A standard / 3.45 A max. Matches the model (110 x 71 x 39). Never caliper-measured (TEDX_DESIGN 16 Nov); the real packs did go into the TEDx A pockets (114.2 x 40.45 x 73.2 as printed) and A ran from them on 19 Nov. The model also passes at the TEDx worst case 111.6 x 72.5 x 39.6 with clearance.
- Board: area 7,735 mm2 against the 7,500 to 7,900 the PCB session asked for; 13 mm part height with 6 mm more to the lid. Shortfall: plug room. Only about 56 mm of the lower edge (over the Pi) plus about 20 mm at each end (port channels) has 20+ mm past it; 71 mm of that edge faces the battery, whose top is 17 mm above the board top. The PCB session asked for about 54 + 45 mm in two runs. Asked it today (message sent) whether this works or needs the battery 20 mm lower or A wider. Awaiting its answer.

## Iteration 42, 29 Nov: PCB session's answer on the new board space
- PCB session (hold stays, nothing applied until Adi confirms): 170 x 45.5 works on paper. Right-angle connectors only (top entry does not fit for power even with 19 mm). Needs: one end channel 24 mm wide; 3.5 mm clear under the connector strip (Mini-Fit tails reach 2.8 below the board); at least 6 board screws and a rest behind each plug group; hot zone at the Pi end against the top edge, 10 mm from the battery stretch; pedestal about 10 tall.
- Built: A 180 wide (kit 335.6); board 174 x 45.5 (7,917 mm2) with 3.5 mm under it everywhere, parts to d 43.0 under a lid at 47.5; Pi and battery shifted so the right channel is 24 wide and the left 20.8; solar lead and vent moved to the right channel, USB and button to the left. 24 of 24 checks, battery worst case included. A back still 49.0, wings 53.8.
- Corrected a number I had given it: the Pi's pin header top is level with the board top, not 8.5 above it.
- Sent it: edge order, dock and PV positions, Starlink lead path (under the board to the tunnel's end wall), LF-H facts from today's vendor page (no NTC lead, no temperature range stated), Maxnetic ratings on file (9 A max / 7.2 A de-rated per pin, length 18 + 4(N-1), nothing on paralleling).
- For Adi: charger default (about 3.0 A is above the pack's 2.25 A standard rate, under its 3.45 A maximum); Starlink + Pi (about 10.9 A at the bus) cannot run from one 7 A pack.

## Iteration 43, 29 Nov: six-pin dock, PCB session's notes
- PCB session: the 174 x 45.5 candidate works; it will draw a candidate floorplan and send screw, rest and pedestal positions; no placement until Adi approves. It accepts 2 pins per pole on the Maxnetic as a logged exception (one pin open leaves the other at 97 % of the 7.2 A de-rated figure), and argues for the 6-pin so the wing packs' temperature can be read (no NTC lead on the LF-H; nothing in a 4-pin to carry one).
- Model: docks changed to the 6-pin (38 long, y -60..-22 on each side wall, d 22.0), which fits above the wing's pack with no other change. Found and fixed: the dock carrier was 0.6 mm into A's floor at its lower end and was not being checked against the shell; that check is now in the build. 24 of 24.
- Planned, not modelled: 10 k NTC taped to each pack (A's on a 150 mm 26 AWG pair to the board; the wings' through the two extra dock pins); the 3 mm Pi / battery gap kept clear for the Starlink wires; a rib between the board edge and the battery.
- For Adi from the PCB session: 6-pin or 4-pin dock; charger default current; no stated charge temperature range for the pack (45 C assumed); Starlink + Pi cannot run from one pack.

## Iteration 44, 29 Nov: energy objection, bar battery option put to Adi
- Adi: the LF-H in A is "an immense problem" for energy; that is why he wanted the long battery. Numbers given to him: A 57.6 against 84 Wh; kit 173 against 199 Wh.
- Option put to him, not built: the 84 Wh bar back in A inside the TEDx-style rectangle. The bar is 210 long and fills the bottom edge, so A needs about 221 for the bar plus a gap at each end for the ports: about 255 to 261 wide, kit about 411 to 417 with both wings; A about 45 thick (the board over the dish's raised back sets it); hang about 33, or about 43 if the board keeps its 45.5 depth. Waiting for his answer.
- PCB session: candidate floorplan for 174 x 45.5 received (`~/dome-a-pcb/state/floorplan_candidate.md`), paused. It wants to keep 174 x 45.5 in any new layout: depth matters more than length, minimum 44 mm, a 216 x 36 board would not work. With the bar it would lower the charge default to about 1.3 A (the bar's standard rate is 1.32 A, maximum 3.3 A). Screw (81.1, 16.5) to move to (90, 3.5) if the current layout survives.

## Iteration 45, 29 Nov: space-optimised kit with the bar battery (preliminary)
- Adi: "optimize fully for space", after calling the smaller A pack an immense energy problem. Built the bar-battery version as tightly as the parts allow.
- `scripts/prelim_tedx3.py`: A 221.2 wide (the 210 bar + 3 mm each end + walls) x 187.5 tall x 45.0 thick. Board band 174 x 45.5 across the top (the outline the PCB session asked to keep), Pi lying across below it, bar across the bottom lifted to d 9.3 so its corners clear the dish back (thickness unaffected: the board sets 45.0). Ports are not at the bar's ends: they are on A's side walls at the top corners, in the 21 mm bays the board leaves, above the wings (left: USB and vent; right: button and solar lead). Wings only as tall as pack + dock (156), at the bottom of A's sides; six-pin dock above each wing pack.
- Numbers: kit 376.8 wide x 187.5 tall, hang 43.0, A 45.0, wings 48.5, 199 Wh, bounding box 3.43 litres (58 Wh per litre). The LF-H-in-A version: 335.6 x 173.0, hang 28.5, A 49.0, wings 53.8, 173 Wh, 3.12 litres (55 Wh per litre). Earlier estimate for the bar version was about 415 wide; moving the ports to the top corners saved about 38 mm.
- 24 of 24 checks, including the bar 1.5 mm oversize in plan and 1 mm in thickness with 1 mm clearance, and A and the wings against Starlink's STEP.
- Not modelled: wing screw and lug, seals, Starlink leads, latch plate, kickstand, NTCs, rib.

## Iteration 46, 29 Nov: board room in the bar-battery layout
- Adi: is this enough area for the PCB right now?
- Area 7,917 mm2 (174 x 45.5) against the 7,500 to 7,900 the PCB session asked for; it has laid a candidate floorplan on this exact outline that passes its checks. Plug room is better than in that candidate: the whole lower edge now looks over the Pi and the two bays beside it.
- Found while answering: the tightened A left only 13.5 mm over the board, and the PCB session's fuse holder can be up to 15.0. A raised from 45.0 to 47.0 (15.5 over the board top). The wings are 48.5, so the kit's bounding box does not change. 24 of 24.
- Not yet re-checked by the PCB session against this layout (it is paused until Adi approves).

## Iteration 47, 29 Nov: more board room, A extended up the dish back (preliminary)
- Adi: give the board more space; let the enclosure sit over the recess's upper edges so the board can extend past where it is.
- `prelim_tedx3.py`: A's top edge moved from y -5 to y +16 (21 mm up the dish back, 3.5 mm past the dish's socket wall). Above y -8 A's underside is one flat step at 24.6, 1 mm over the dish's highest point there (the pyramid's apex, 23.6); the layout.json planes are only fitted up to the recess's top, so they are not used there. Board 174 x 66.5 = 11,571 mm2 (was 7,917; the PCB session asked for 7,500 to 7,900 and at least 44 deep). Board underside 30.5 (was 28.4) because it now passes over the apex; A back 49.1 (was 47.0), 0.6 mm above the wings' 48.5. Kit 376.8 wide x 208.5 tall; hang unchanged at 43.0. 24 of 24 checks; A 0.92 mm from Starlink's STEP.
- Table from the height map: each extra mm of board depth is free in thickness once the apex is covered (A 49.1 from a top edge at y +5 up to y +40).
- Consequence to design: the Starlink sockets (y +12.5) are now under A, so the plugs and their leads sit wholly under A's floor; how they are plugged in and how A slides on over them is not worked out.

## Iteration 48, 29 Nov: refinement pass (ports at real sizes, wing fixings, flush backs)
- Adi: refine this idea fully, add ports based on actual sizes.
- Ports (sizes from `refs/connectors/PARTS.md`), all on one line at mid-height of A's side walls above the wings, 25 mm apart: left Phoenix 1456093 M8 4-pin socket (AudioMoth lead; hole 10.1) and Gore PolyVent XS PMF100600 (M6); right E-Switch PV0HW40SS button with light ring (hole 12, 1.5 mm bezel) and Lapp SKINTOP ST-M 12x1.5 gland for the solar lead. A real sealed USB bulkhead (Multicomp MP002445, 16 mm hole, about 33 mm deep inside) does not fit the 21 mm bay beside the board, so the AudioMoth port is the M8 with a made-up M8 to micro-B lead (4 wires, unshielded: untested).
- Wing fixings: tongue near the bottom into a blind slot in A's wall (backing plate clears the battery's worst case), two flush M3 countersunk screws through tabs on the wing lid into inserts in bosses on A's wall top (y -58 and -108). Not analysed for strength.
- Backs flush: wings raised 0.6 to A's 49.1. Starlink leads: grommet opening 20 x 7 in the plug tunnel's end wall, between the Pi and the board's lower edge.
- New check: A slid 8, 16 and 25 mm down the dish clears Starlink's STEP, so it can still go on by sliding over the plugs as v41 did. 27 of 27.
- Not modelled: seals, lid screws, latch plate tie-in, kickstand, leads, nut flats, wall thickness limit of the M8 (its sheet is ambiguous about panel thickness).

## Iterations 49 to 52, 29 to 30 Nov (overnight, Adi asleep): detailed kit model, renders; disk full
- Adi approved the arrangement (D19) and asked for it to be built in Fusion with real connectors, MC4 ports, the Pi on the NVMe Duo, the board "as big as it needs to be", and wings that come off easily.
- `scripts/kit.py` (+ `kit_refs.py`): base tub, 0.6 gasket, 2.0 lid with the logo (120 mm, 0.3 deep; the compound cut dropped the mark and the D, now cut piece by piece), lid screws (none over the bar: nothing may overhang it by more than 1.25 mm), Pi bosses, board posts (PCB session's list), battery rails, v41 latch plate + nose blocks + rails taken from the v41 base (cutting new rails from Starlink's STEP failed in OCC), Maxnetic 878-22 / 879-20 halves at datasheet size (wing nose 3.2 long, so the wing comes on from 6 mm out), MC4 panel pair on the right wall, M8 + vent + button on the left wall, tool-free tongues with a click bump and one optional M3 lock screw per wing. 41 of 41 checks at the last run.
- Found in the renders and fixed: the wing shell's big corner facet was open (cavity not offset there). The check added for it ("closed ring") is weak: a C-shaped section also passes. Replace it with a point test at the facet.
- Pictures: `scripts/kit_mesh.py` + `scripts/kit_blender.py` (Cycles) -> `out/render/kit_1..9`. The nine on disk were rendered BEFORE the facet fix and show the hole; re-render when there is disk space.
- Fusion: not built. Fusion opened at a sign-in page that needs Adi's Autodesk login. `scripts/fusion/kit_assembly_in_fusion.py` is written and has never run.
- Disk: the volume reached 0 bytes free at about 00:45 and every command was refused for about 40 minutes. 228 GB disk, 203 GB used before tonight; swap grew from 3.5 to 4.1 GB during builds and renders. Nothing deleted except my own scratch files. Stopped heavy work at 224 MB free.
- PCB session (30 Nov): board needs about 12,800 to 14,300 mm2 on one side; two-sided at 174 x 66.5 does not fit; it is re-packing for 76 to 92 mm depth with battery A's header at Xb 84 to 98 and top-wall lid bosses at Xb 25 and 149 (not yet moved in kit.py: LID_SCREWS still has x 38). Outside env sensor socket: dropped in the shell (Adi, 29 Nov), still in the PCB spec (CON-007): open for Adi.

## Iteration 53, 30 Nov (overnight): board 174 x 92 working depth, re-render
- Disk space came back (8 GB) at about 02:00 without anyone deleting anything.
- PCB session: arrangement P needs 174 x 92 (three low blocks under the board, battery A's header at Xb 84 to 98); P then failed its own review, so only the outline, the plug-room use, my eight board screws and "any rectangle" lid blocks are stable. `kit.py`: `BRD_DEPTH = 92`, A's top edge at y +41.5, kit 234.0 tall (was 208.5); thickness, width and hang unchanged. The fitted flank planes are now cut off above the recess (they rose into the board there). Board screws are the shell's pattern; rests and top-wall bosses are P's and will move. Pi processor post (17 x 17 aluminium to the lid) added. The wing-facet check is now a point test. 42 of 42.
- Depth trade for Adi (PCB session's figures): 92 as packed; about 90.5 without the outside sensor port; about 87 without the sensor port and both spare outputs.
- Renders `out/render/kit_1..9` are of this build (facet closed). Fusion still not built: sign-in needed.

## Iteration 54, 30 Nov (overnight): board 174 x 97 working depth
- PCB session rounds 3 and 4: 92 does not close (two columns each sum to about 97); 174 x 97 places everything only with the outside sensor port and both spares removed and the MCU block under the board, and still fails two of its checks. "97 is the working depth; 92 is not shown to be reachable." Full scope does not fit even at 97.
- `kit.py`: `BRD_DEPTH = 97`, A's top edge at y +46.5, kit 239.0 tall. Board screws, ninth post, rests and top-wall lid bosses are R4_min's. Found by the build: R4_min's rest at (98.0, 20.25) stands inside its own under-board MCU block; reported, stand-in block trimmed to Xb 101.8. 42 of 42. Renders `out/render/kit_1..9` are of this build.
- Lid blocks: any rectangle, stepped allowed (told the PCB session).

## Iteration 55, 30 Nov (morning): two packs in A, U-shaped board; Fusion assembly built
- Adi (awake): "is it really worth it to have it taller and wider with less energy?" Answer given: no; only thickness was better than TEDx. He asked for (1) two LF-H packs flat in A instead of the bar and (2) an L-shaped board round the Pi to save length.
- An L with the Pi moved aside cannot be built: beside the recess the shell's floor is 15 to 19 mm high, above the Pi's base. What fits is a leg each side of the centred Pi: a U (legs 43 x 60, band 174 x D).
- `kit.py --U` -> `out/step/kitU/`, `state/kitU_checks.json`: A 231.6 wide (2 x 111.6 worst-case packs + walls + 0.6 for the tongue slots' backing plates), packs on a floor thinned to 1.6 mm, A and wings 50.23 thick (the packs' upper outer corners sit over the dish flank), board D = 70 (PCB session's area estimate: 70 to 74 all on top, 64 to 67 with three low blocks under a leg; not packed yet), kit 387.2 x 212.0 x 50.2, hang 43, 230 Wh. 36 of 36 checks. No posts in the bays (the legs are there): side bosses instead. Board blocks are blank.
- PCB session: two battery headers (not joined), plug edge is tight with the legs (71.5 mm lower stretch + two 18 mm short ends), soldered dock leads acceptable, U preferred to one leg.
- Fusion (Adi signed in): `scripts/fusion/kit_assembly_in_fusion.py` builds the assembly from `out/step/kitU/` (76 parts; Starlink Mini grounded; Dome A with Electronics and Ports sub-assemblies; Wing L / Wing R each on a slider joint along x, 0 to 40 mm, limits set). Found: only the first part of a sub-assembly followed its joint; a rigid group per sub-assembly fixes it. Viewport pictures `out/render/fusion_kitU__1..5`. Document left open and unsaved.
- Blender pictures of the variant: `out/render/kitU_1_hero, 2_back, 3_open, 9_inside_top`.

## Iteration 56, 30 Nov: wings on edge beyond the dish's side edge (variant V)
- Adi: the U version "fails to consolidate"; make the B packs smaller and have them sit perpendicular to the dish instead of flat against it.
- `kit.py --V` -> `out/step/kitV/`: each wing's LF-H stands on edge (39 across, 110 along the dish, 71 deep) just beyond the dish's side edge (x 130), flush with the dish's sky face (d -13) and 13.1 mm proud of A's back (63.3 against 50.2). A 14.6 mm neck over the dish back joins it to A and holds the dock target, so the dock is beside the pack, not above it: the wing is 58.4 wide x 128 tall (was 77.2 x 156). Kit 349.6 wide (was 387.2), 212.0 tall, 230 Wh. 36 of 36 checks; wing 0.94 mm from Starlink's STEP at home.
- Honest size: the wing's own volume is about the same (0.51 against 0.53 litre); the gain is 37.6 mm of width and 28 mm of wing height, paid for with 13 mm of depth at the wings. Making the wing flush with A's back instead would put it 13 mm in front of the dish's face.
- A wing now hangs 60 mm out from A's side wall on two tongues and one screw: not analysed.
- Fusion: assembly rebuilt from kitV in a new document; pictures `out/render/fusion_kitV__1..5`.

## Iteration 57, 30 Nov: no stacked board; board laid round and over the Pi (R1), working depth 80
- U as packed by the PCB session: 93 at first, then 76 to 81 placed, withdrawn after its review; estimate 84 to 89 two-sided, 92 one-sided; rectangle 97. The legs were cut off from the band by the short-end connectors.
- Adi: likes the wings on edge; A "too big and clunky". A stacked version (board over the Pi and packs, A about 232 x 141 x 70) was proposed and refused: "I don't prefer a stacked version. Find the necessary size for the PCB to work properly (biggest priority), and from there see if we can go without a stacked approach. I want the PCB to lay around the Pi (it can be raised if needed, as long as there's space for ports)."
- R1: the board stays at its level (underside 30.14) and runs over the Pi's low end: band 174 x D plus a connected lower region x -103 to 10.5 (to the socket block) and the left leg; hole for the Pi processor's post, slot over the 40-pin row. Four M2.5 x 8.5 standoffs on the Pi's own holes can carry it. PCB session's estimate for R1: D 68 to 80, "use 80 for any picture"; true one-sided need about 23,000 to 25,000 mm2 (no layout has wired above about 65 % fill); packing with full copper checks still running.
- `kit.py --V` now builds R1 at D = 80: kit 349.6 x 222.0, A 231.6 x 222 x 50.2, wings 63.3, board 23,310 mm2 gross. MC4 pair moved up 3 mm (PV plugs onto the right overhang). 36 of 36. Renders `kitV_1, 3, 9`; Fusion assembly rebuilt.
- Costs of R1: the Pi and its SD card come out only after the board.

## Iteration 58, 30 Nov: R1 refused; back to the U, nothing over the Pi
- Adi: "no. there is nothing on top of the Pi. we need this PCB to be U shaped around it to save space, like the PeakDo schematic I provided earlier." I had misread "it can be raised" as permission to run the board over the Pi's low end.
- `kit.py --V`: U again (legs 43 x 60 each side of the Pi), working depth D = 86 (middle of the PCB reviewer's 84 to 89 for the two-sided U; not a passing layout). Kit 349.6 x 228.0, A 231.6 x 228 x 50.2, wings 63.3, 230 Wh. 36 of 36. Renders and Fusion assembly rebuilt.
- PCB session told: R1 dropped, U2 rules stand, one passing D wanted.

## Iteration 59, 30 Nov: one pack in A (variant W)
- Adi's decisions with the PCB session (its D-022): no 30 V boost (dish straight from the battery), one-sided assembly, 4 layers, two packs in A "one may be dropped later". Then to me: "make it as small as possible and limit A's size. If needed we can run one battery pack inside A instead of 2."
- `kit.py --W` -> `out/step/kitW/`: one LF-H centred below the Pi, sitting wholly over the recess floor (d 5.0 to 44.0); the board's legs run down both sides of the Pi and the pack (43 x 133 each); band drawn at D = 50 (MY area guess, not a PCB figure: 20,138 mm2 against the PCB session's estimate of what a one-sided board needs). Kit 349.6 x 192.0, A 231.6 x 192 x 48.8, wings 63.3, 173 Wh. 36 of 36. Ports lower on the side walls (band is shallow).
- Flagged to the PCB session and Adi: Starlink's sheet gives 12 to 48 V for the Mini; a 4-cell pack falls below 12 V near empty, so the dish may drop out first when run straight from the battery.
- Open with the PCB session: real D for U3; where PV and dock L plug in now that the ports sit beside the overhangs.

## Iteration 60, 30 Nov: direction fixed; turned Pi (PCB outline U4)
- Adi's direction: two packs in A if possible; board and Pi side by side, nothing over the Pi; U-shaped board round the Pi; magnetic docks; AudioMoth output; the board working is the first priority; keep it simple; A to look like Starlink hardware. One pack in A only as a fallback. 4 layers.
- PCB session: first layout passing its copper checks on an ideal rectangle is 188 x 126 (23,688 mm2, one-sided, no boost, two battery inputs); its reviewer puts the need at 19,500 to 20,500 mm2, i.e. a band of about 87 to 94 on the two-pack U. First real U packing failed even at D = 118 for reasons of connection, not depth. Agreed changes (its outline U4): both dock leads come by wire across the top of the Pi to headers beside the battery headers; right overhang 22 mm for the PV header; the Pi turned half a turn (sockets right) and moved 23 mm left and 2 mm toward the packs, so the lower plug stretch Xb 73.5 to 147 has only the bare Pi board under it and takes all six plug headers; the Starlink lead drops past the band's lower edge into an opening in the tunnel's end wall; Ethernet enters the tunnel's right wall.
- `kit.py --V` now builds that: `pi_tf`, the two tunnel openings, the grown overhang, lid side bosses moved to y -40 (clear of the PV plug) and -92.5, band at D = 90 (middle of the estimate, still not a passing layout). Kit 349.6 x 232.0, A 231.6 x 232 x 50.2, 230 Wh. 36 of 36. Fusion assembly and renders rebuilt.
- To do when the PCB session sends its one D: rebuild once, then the styling pass on A.

## Iteration 61, 30 Nov: kickstand, leads and plugs, first styling pass (variant V)
- Adi: model all connectors (magnetic, solar, internal battery leads), put a kickstand back on A, make it look less like boxes stitched together; then: "I want this to be a production ready CAD, with all considerations necessary for field deployment."
- Kickstand: 156 x 181 x 6 plate between the wings (they stand 13 mm proud of A's back, the plate and hinges use 13), on two Southco E6-10-224R-50 hinges as measured on 18 Nov; fixed leaves screw through the lid into four M4 bosses on A's top wall (they double as lid fixings), moving leaves into 10 mm hinge blocks on the plate. Logo (120 mm, 0.6 deep) on the plate; none on the lid in V. Checks: folded clear; swings to 115 degrees clear; at 100 degrees the dish is 36.9 degrees to the ground resting on the wings' lower back corners and the plate's foot. Not checked: hinge torque against the kit's weight, tip-over margin, plate stiffness.
- Styling: 22 mm plan facets on A's two top corners (wall thickness kept), 12 mm 45 degree slope on each wing's top end, facets on the plate's lower corners.
- Leads and plugs (`kit_refs.cables_u4`): six plugs on the board's lower edge, both battery pairs, both dock cables (under the legs, up beside the Pi, across it), Starlink lead into the tunnel's end wall, Pi harness to a 2x20 socket, low right-angle Ethernet plug and cable into the tunnel's right wall, PV pair from the MC4 receptacles to the PV plug on the right overhang, AudioMoth and button leads, MC4 cable connectors outside. One check: every lead and plug clear of the shell and of parts it does not plug into. Routes are stand-ins until the PCB session fixes its header order. Found: the right-hand side lid boss sat over the PV plug; removed (lid has one side screw fewer on the right).
- 41 of 41. Fusion: 96 parts; Kickstand sub-assembly on a revolute joint about the right hinge's barrel (0 folded, 100 standing); wings on their slide joints. Pictures `kitV_1, 2, 3, 4, 10, 11` and `fusion_kitV__1..6`.

## Iteration 62, 30 Nov: wings on product 266, TEDx kickstand, field items
- Adi: wings use BatterySpace product 266 (12.8 V 6.6 Ah 84 Wh, 16 A, 140 x 56 x 65, 816 g; vendor page read 30 Nov, no tolerance stated, 1.5 mm oversize assumed); kickstand like the TEDx one, no fillets; take the TEDx look as inspiration.
- Wings: pack on edge, 2.2 mm behind the dish's face, back 59.5 (9.3 proud of A so the stand folds inside); 16 mm plan facet on the top outer corner and an engraved panel line on the lid (TEDx); two M3 lid screws into the neck; EPDM foam gasket round the dock nose; two 1.5 mm strap guide ribs on the outer face. Kit 388.4 x 232.0, 284 Wh.
- Kickstand: TEDx layout: plate low on A's back, a rail up each side to a hinge near A's top corners, hinges exposed (Southco E6-10-224R-50 as measured 18 Nov). Two other designs were refused today (plain plate on centre hinges; flush full-back panel under a cap bar).
- Hand statics (estimated masses, no FEA): kit 5.4 kg; on the stand at 100 degrees the dish is at 38.6 degrees, hinges hold with a factor of 1.7, centre of mass 71 mm and 251 mm inside the supports. Wing: 0.18 MPa shear on the two tongues when hanging; lying flat the pull at the tongues (14 N) exceeds the magnets (4.5 N), so the wing lock screw is required in the field.
- Field items: EPDM grommets with cable holes at the two tunnel openings; foam pads on the lid over A's packs; 5 g desiccant sachet (45 x 35 x 5) in two printed clips under the lid over the Pi's sockets (placed by search clear of every part, lead and the board's reserved part room); print audit (all parts fit the P1P bed; 1.06 kg PETG if solid).
- PCB session: wing ports trip at about 10 A, so product 266's 16 A does not reach the docks; dock cable one 16 AWG per pole plus an NTC pair; buy the 18 AWG lead version of the pack.
- 46 of 46. Disk: free space fell to 320 MB from swap growth (6 GB); heavy work stopped.
- Not done: cable clips, tether point, Fusion rebuild of this version, the PCB session's real band depth.

## Iteration 63, 30 Nov: consumer finish pass (design locked, D21)
- Adi: Pi held up toward the board's level without making A taller; room for the solar connections; easy assembly; a nice LED power button; the AudioMoth plugged in and out from outside; consumer-grade, gorgeous; the kickstand plate was boring.
- Pi raised 5 mm (`PI_RISE`): the most the leads crossing over it allow; it sits 5.1 mm below the board's top. Fully level would need those leads under the Pi, and the pack-to-Pi gap is 1.6 mm. Dish lead rerouted through the gap between the Pi's micro HDMI and camera sockets; left dock lead moved 0.8 mm off the board's leg; crossing height raised to 44.5.
- AudioMoth: sealed USB-C socket (Multicomp Pro MP002443, 16 mm hole with flats, 20.6 AF nut, tethered cap) low on the left wall (y -24, d 24), lead to the board's AudioMoth header. A sealed USB-A (Bulgin PX0843/A) needs a 38 mm flange and does not fit any wall: Adi uses a USB-C to micro-USB cable.
- Button: E-Switch PV0 in a 1.5 mm spot face, bezel flush; vent and button above the flat step at y -3.5 and 9.5.
- A on its own: 2 mm chamfer on the side back edges too. Kickstand plate: 9 mm border, 0.8 mm inset panel with 45 degree walls, logo engraved in the panel, finger scoop at the foot.
- New check: mated MC4 connectors and 60 mm of cable clear the dish and the right wing. 48 of 48. Renders `kitV_1, 3, 12, 14, 15`.
- Fusion not rebuilt (disk about 690 MB free, swap high).

## Iteration 64, 1 Dec: supports, board place audit, envelope v4
- Supports: two screw posts under the board's plug row, tie saddles for the dock leads, lanyard loops in A's top corner facets.
- Board audit (`scripts/board_audit.py` -> `pcb_envelope/board_envelope_v4.json`, `board_outline_v4.step`). Found and fixed: the six top-wall bosses overhung the board's top edge by 7 mm (it could not be lowered in): notches in the outline; two board screws sat under hinge bosses: screw pattern changed (13 screws). Band depth 94 (the PCB session's expected figure), 10 mm side strips beside the band: 22,306 mm2 against 21,504 for the first passing rectangle. A is 236 tall (was 232).
- Checks: kit.py --V 51 of 51 (new: the board lowers straight in); board_audit 3 of 3 (lowers in, every screw reachable by a straight driver, 18 mm plug travel over the Pi with the lid's heat post absent).
- Fusion: 105 parts, views `fusion_kitV__1..6`. CAD only; nothing built.

## Iteration 65, 1 Dec: Pi move, side covers, envelope v5 frozen, manufacturing guide
- Pi moved 5 mm toward the right leg (PCB session's round 17: lower plug stretch Xb 68.5 to 147); Pi USB plug stand-in (no part number); Pi plug room 19.5 mm.
- Plain lid bosses to x +-56.8; board screw posts follow the PCB session's working pattern (14, not final); posts over the plug tunnel stand on its roof; right strip from Yb 24; PV corner cut. Board 22,009 mm2.
- Side covers for A used alone (snap into the wing's tongue slots, cap the dock window).
- `pcb_envelope/board_envelope_v5.json` and `board_outline_v5.step`: frozen; v4 removed. `MANUFACTURING.md` written.
- kit.py --V 53 of 53; board_audit 3 of 3; Fusion 107 parts. CAD only.
- Open: the PCB layout has not passed on this outline; AudioMoth bulkhead part number; lead re-routing waits for final header positions.

## Iteration 66, 1 to 2 Dec: the critic (CRITIC.md), FEA, print audit, fixes
- `CRITIC.md` fixes the tests and limits; `scripts/kit_fea.py` (text-to-cad: netgen + CalculiX), `scripts/kit_print_audit.py` (mesh checks, wall thickness, OrcaSlicer), `scripts/critic_report.py` -> `state/CRITIC_REPORT.md`. An independent read-only review found 12 defects (3 blockers).
- Failed first, then fixed: lid seal (11 mm lift: hook lip on the bottom wall, sixth lid screw back, four small soft pads, lid 0.6 mm higher; now 0.08 mm); printed tether loop (SF 0.89: replaced by two ears on the lid, SF 3.7); hinge bosses (0.6 mm under the insert and one hole of each pair filled in by a build bug: one block per hinge, 11 deep); strap (would have crossed the dish's face: strap bars on the wings, ribs over the wall's depth, SF 2.0); side cover (tongues alone SF 0.8: two M3 screws into A's wall, SF 2.3); wing dock leads had no path (channel added, check added); wing had a closed void and floating bosses; no lock on wings (tab screw back at y -80); dock carrier had no fixing (two M2.5); grommets (round holes, cables made up after threading); lid edge was a knife edge (1 mm chamfer); thin skins (latch-plate screw pockets 0.65 -> 2.1; kickstand hinge holes: thread-forming screws); kickstand print orientation (lid side down).
- A is 231.6 x 237.6 x 50.8; kit 400.4 wide (strap bars). Board place unchanged (22,010 mm2, part room 17.1).
- kit.py --V 56 of 56; board_audit 3 of 3; FEA 9 of 9; all 9 printed parts sliced (A base 19 h 44 min, 406 g, placed at 12.2 / 16.0 without a brim).
- Verdict: PASS with two open items for Adi (F2 part numbers, F3 heat). Model limits written in CRITIC.md: S3 holds the wall (hinge moment assumed into the lid), S2 models the leaf as a preloaded joint. Nothing printed or tested.
- Disk fell to 300 MB twice during ray casting and slicing (swap); the slicer's g-code and the FEA field files were deleted afterwards (regenerable).

## Iteration 67, 5 Dec: rebuilt to board V19 (handoff round 39)
- Adi: "give the handoff to the cad agent and have it restructure the cad to account for the proper dims". Source: `~/dome-a-pcb/out/cad_V19/HANDOFF_TO_CAD.md`, `layout_V19_D89.75.json` (sha256 08ad3c96...3e38), `outline_V10.json`, `board_model_V19.json`.
- `board_layout.py` now reads the outline, connectors, keep-outs, parts and hole spec too, and refuses a model file that disagrees with the layout. `kit.py --V --layout=...` builds the board from the polygon (R 1.0), every header and all 435 parts as boxes, 8 posts (S20 / S13 brass), 6 rests, 4 lid heat blocks with pads; new V19 checks (keep-outs, plug rooms, under-board room, tab stubs, port bodies, standoffs, heights).
- Found and fixed on the enclosure side: facet hit the band corners and a tab stub (22 -> 18.5, tether ears reshaped); MC4 and button bodies 0.3 mm into the board top (ports +1.0 mm, fitted after the board); handoff's Ethernet leg at Xb 38 ran into the dish rail (re-routed at Xb 41.3, 7.5 mm from S20); dock R and NTC R leads crossed the Pi plug room (now over it); heat block / pad STEP names collided (fixed).
- kit.py 80 of 80; board_audit 4 of 4 -> `pcb_envelope/board_envelope_v6.json`, `board_outline_v6.step`; FEA S1 (85 N heat pads added) SF 3.16 / 0.116 mm, S4 SF 3.16; A base re-sliced. Reply `state/BOARD_V19_REPLY.md`: V19 accepted, no board change; one rule request (AudioMoth strain-relief exception Xb 170.5..174, Yb 26.5..34.5).
- Fusion not running: assembly not rebuilt. Next: rebuild the Fusion assembly from out/step/kitV when Fusion is open; owner checks (16 AWG into the MC4 receptacles, TGP 3000ULM dielectric, standoff part number).
