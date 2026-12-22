# Dome v2 kit: assembly

> **16 Dec 2026: for the flat kit (flat-bottomed A on a separate Starlink adapter, `kit.py --V --flat`) use `BUILD_GUIDE_FLAT.md`.** This file describes the stepped kit and still carries three steps that were changed on 15 Dec for both kits: the brass standoffs now turn in round bores (step 6 is no longer open), the wall parts screw in from outside into printed nut slots and the solar input is two cable glands (step 8), and the dock pods are screwed on from outside with M3 x 10 (step 3).

CAD-checked only: nothing has been assembled yet. Times are estimates for someone who has done it once.
Views are in `refine/views/` (round tag in the name).

## Tools

Hex keys 1.5 (Pi screws), 2.0 and 2.5 mm, and a **2.0 mm ball-end key** (the lower dock-pod screws: a plain L-key can't seat square there). 10 mm nut driver (vent nut). T20 driver (prep only). 5 mm spanner or nut driver (standoffs). Thin 17 mm and 20 mm open spanners (MC4, USB-C nuts; **in the current CAD neither fits, see ASSEMBLY_AUDIT B2**). Soldering iron with a heat-set insert tip. Crimp tool for Molex Mini-Fit / Micro-Fit and JST GH (or buy the leads made up). Plastic-safe thread locker (not a standard anaerobic one: it cracks ASA where it wicks past the insert), or shoulder screws with a pre-applied nylon patch. Isopropyl alcohol.

## Prep (done once, not in the 30 minutes)

P0. **Print settings (before any A part).** Measure the spool's XY shrink on a 200 mm bar and set it as the filament's XY shrinkage compensation in the slicer: it is mandatory, the defaults are 100 %. Then print the two calibration coupons `coupon_lid_ring` and `coupon_board_posts` (dish side down, same settings), measure the ring's two diagonals (within 0.3 of each other), set their inserts (6 M3 + 4 M4 in the ring, 6 M3 in the posts) and try them: the cut aluminium lid must drop into the ring's fence by itself and all 10 lid and hinge screws must start; the real board must sit on all eight posts with all eight screws starting. Only then print the A base.

P1. **Inserts** (iron at about 250 C for ASA, insert pushed in square until flush; let each cool before the next).
- A base: M3 x 5.7 in the 6 lid bosses, 6 board posts, 2 floor pedestals (S20, S13), 4 latch-plate pads, 2 lock lugs (the block above the lower shoulder-screw pad on each side, insert from its bottom face). M4 in the 4 hinge bosses and the 4 shoulder-screw pads (8.5 mm holes). M2.5 x 4 in the 4 Pi posts. **32 inserts** (20 M3, 8 M4 x 8.1 hinge / shoulder, 4 M2.5). The lid-boss and hinge insert holes start at the top of the printed stop rings.
- Each wing base: 2 x M3 x 5.7 (lid screws). Each dock pod: 2 x M3 x 5.7 in its flange. **8 inserts.**

P2. **Leads.** Crimp or buy every board lead (see the board's HARNESS.md). Solder the Pi 5 J2 button pair. Thread the Starlink DC cable and the Ethernet cable through their grommets in A's tunnel walls, then fit their inside plugs (an RJ45 will not pass the grommet).

P3. **Dock pods.** Each pod is open on the side that goes against A. Solder the six leads to the Maxnetic spring half. Lay the pod mating face down on a strip of masking tape on a flat table. Push the spring half into the mouth from the open side until its face sits on the tape (flush with the pod's face). Fill the chamber round the solder cups with ordinary clear or black RTV silicone sealant (neutral cure, hardware store) straight from the tube, leads coming out of the open side, and smooth it flush with a wet finger or a card. Let it cure 24 h, then peel the tape. The cured silicone locks behind the mouth's shoulder and lets the connector rock a little to meet the wing.

P3b. **Magnets (round 5; marking method from the 15 Dec audit).** Stack all 16 magnets in one column (they line up by themselves) and draw a pen mark on the top face. Peel them off one at a time, marking each new top face before you take it, so every magnet carries the mark on the same pole. Glue them in with a little 2-part epoxy, face flush: in A, the 4 pockets on the undersides of the pads on each side (one under each shoulder-screw pad, two under the middle pad), **mark facing out**; in each wing, the 4 pockets in the recess floors, **mark facing down into the pocket**. Every pair then attracts. Before the wing's epoxy sets, hang the wing on A once: a flipped magnet pushes it away. Let cure.

P4. **Wings.** Per wing: solder the Littelfuse 0251010.MXL into the pack's + lead at the pack, heat-shrink it; tape the 10 k NTC bead to the pack's top end; solder the target's six cups; bed the target face up in its pocket with RTV; pack in; bead of MS polymer on the lid rim; two 1.5 mm foam pads (40 x 40) on the lid's inside face over the pack; lid on with 2 x M3 x 8 button heads. Cure.

P5. **Lid kit.** Bond the four heat blocks with their gap pads, the two desiccant clips and the four 2.5 mm foam pads to the lid's inside face. Stick the 2 mm foam tape round the lid's inside face, outer edge flush with the lid's edge. Where it meets one of the 10 stop rings, cut it and start again on the far side of the ring. Kickstand: screw the hinges' moving leaves to the stand (4 x 4 mm thread-forming x 10).

P6. **Pi stack.** Fit the SSDs to the NVMe Base Duo. Do not use Pimoroni's standoffs: the stack is built in A on 4 x M2.5 male-female standoffs (12 mm body, 5 mm male), step 5.

## Assembly (about 33 minutes; 29 before the 15 Dec audit added the Pi standoffs and the side covers in step 9b)

| # | Action | Time | Tool | View |
|---|---|---|---|---|
| 1 | Latch plate onto A's underside (it locates on the four Pi bosses that reach through it), 4 x M3 x 8 countersunk | 2 min | 2.0 key | R5 exploded |
| 2 | USB-C socket into the left wall, nut inside; vent into the left wall, nut inside | 2 min | 20 mm spanner | - |
| 3 | Dock pods (`dock_pod` on the +x wall, the left wing's side; `dock_pod_R` on the -x wall; they are mirror prints and do not swap): leads through the window in each side wall, pod onto its RTV bead; 2 x M3 x 8 button heads from inside A into the pod's inserts (the lower one with the ball-end key). These screws are behind the Pi and the board afterwards | 3 min | 2.0 ball-end key | R3 dock section |
| 4 | Shoulder screws: 4, a drop of plastic-safe thread locker each, snug | 2 min | 2.5 key | R1 lock section |
| 5 | Pi stack: Base Duo onto the 4 posts, held by the male ends of 4 M2.5 male-female standoffs (12 mm) screwed through it into the post inserts; flex cable into the Base; Pi on top, 4 x M2.5 x 6 into the standoffs | 3 min | 5 mm nut driver, 1.5 key | R4 plan |
| 6 | Brass standoffs into S20 and S13. **OPEN (ASSEMBLY_AUDIT B1): in the current CAD the hex bore stops them turning, so they cannot be screwed in; the fix is a round bore and a drop of thread locker** | 1 min | 5 mm nut driver | R4 plan |
| 7 | Board: lower it straight in (it only fits one way: the outline is a U round the Pi), 8 x M3 x 6 button heads, each turned until the head touches, then 1/8 turn (the board must be able to slip a little as the box warms) | 3 min | 2.0 key | R4 plan |
| 8 | MC4 receptacles (right wall) and the button (left wall) from outside, nuts inside. **OPEN (ASSEMBLY_AUDIT B2): no spanner or socket reaches these nuts with the board in; the proposed fix is printed nut traps, so the bodies screw in from outside** | 3 min | 17 mm spanner | - |
| 9 | Plug in every lead: Pi harness, Starlink, both docks, PV, the GH plugs (NTCs, button, AudioMoth); tie the dock leads to their saddles | 4 min | - | R4 plan |
| 9b | Side covers on both sides (same shoulder screws and lock screw as a wing; lock screw until it stops). From step 10 A's dock pins are live, so cover them before the packs go in | 2 min | 2.0 key | - |
| 10 | Packs: drop both into their pocket, plug each in | 1 min | - | R4 plan |
| 11 | Lid (gasket already stuck on): bottom edge in under the lip, lower it into the fence (it locates itself), 6 x M3 x 8 countersunk until the lid sits on the printed stops (the tape is cut round each stop; it is then squeezed 1.0 to 0.6) | 3 min | 2.0 key | R2, R2b seam sections |
| 12 | Kickstand, **folded flat** (the fixed leaves' screws are then above the stand's top edge; open, the plate sits 24 mm over them): spacers, then the hinges' fixed leaves over them, 4 x M4 x 16 button heads through the lid into A (5.4 mm in each insert) | 2 min | 2.5 key | R5 exploded |
| 13 | Wings: take a side cover off (lock screw out about 13 turns, slide it down 12 mm), then hold the wing 12 mm low against A's side so the screw heads enter the keyholes and slide it up; the magnets pull it the last few mm and hold it there on their own (and the dock connects). Then turn its lock screw in from below until it stops, then 1/8 turn more: it draws the top screw into its V seat and the pads onto their lands, and the wing is solid (no play any way) | 1 min | 2.0 key | R1 lock section |

Never set A down with a wing off and no side cover on: A's dock pins are live behind a 10 A fuse. Fit a side cover first (same lock screw).

Opening A (service): fold the stand; take out the 4 hinge screws (the stand comes off on its hinges); take out the 6 lid screws. Lid screws 6 to 9 are under the folded stand, so the stand must be off or open for them.

Taking a wing off: back its M3 x 10 lock screw out about 13 turns until the wing slides (the screw stays in the wing), pull the wing down 12 mm against the magnets (about 3.5 kg of pull), lift away.
