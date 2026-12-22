# Assembly audit of the v2 kit (kitV, refine round 8), 15 Dec 2026

The 106 build checks prove the parts fit and that nothing collides. They don't check whether a hand and a tool can reach each fastener when its step comes. This audit checks that on the STEP files in `out/step/kitV/`, in build order, with tool shapes:
- a hex key: tip r 1.6 for 25 mm, then a driver handle r 7;
- a thin open-end spanner at every handle angle from -45 to +45 degrees;
- a socket or nut driver;
- the lid tilting in about its bottom edge;
- each brass standoff turning about its axis.

Scripts: `scripts/assembly_audit/` (run from `dome_cad/`). Results: `state/assembly_audit_*.json`. CAD only: nothing has been assembled.

## Verdict

Most of the build is easy. These things work as designed:
- **Board:** all 8 board screws are straight in.
- **Lid:** it tilts in cleanly over the board, the Pi and the packs.
- **Kickstand:** the hinges go on cleanly.
- **Wing lock:** the lock screws are reachable.

**Three steps cannot be done as written:**
1. The two brass standoffs can't be screwed in.
2. Four of the five panel nuts have no room for a tool.
3. The documents don't say how the Pi stack is screwed to its posts.

Fixes 1 and 2 change the A base. It is not printed yet, so now is the time.

## Blockers

### B1. Brass standoffs S20 / S13 can't be screwed in (assembly step 6)
**The problem:**
- Each standoff sits in a 5.2 AF hex bore. The standoff is 5 AF, so 5.77 mm across its corners.
- Its 6 mm male end has to turn about 12 times to thread into the floor insert, and it can't turn at all. Turned 10 degrees it is 3.7 mm3 into the plastic; at 30 degrees, 12.8 mm3 (`standoff_turn.py`).
- `kit.py` gives the bore as anti-rotation for when the board screw is tightened. That isn't needed: tightening the board screw turns the standoff the same way (clockwise), which only screws it further in.

**Fix:**
- Round bore, about 6.2 mm (`SO.bore_af` becomes a round bore). The sleeve r 4.3 keeps a 1.2 mm wall.
- A drop of plastic-safe thread locker on the male end, so the standoff stays put when a board screw is taken out.
- Screw it in with a 5 mm nut driver on the 3 mm that stands above the sleeve.

### B2. Four of the five panel nuts can't be tightened (steps 2 and 8)
**Why the MC4 pair and the button go in after the board:** their inner ends hang 2.1 mm over the board's edge, 0.7 mm above it.

| Nut | When | Spanner (any angle) | Socket / nut driver | What is in the way |
|---|---|---|---|---|
| MC4 + (17 AF, not verified) | step 8, board in | no | no (board at 15 mm) | gasket ledge 0.6 mm over the nut's top corner; floor step 2 mm under it; the other MC4 nut 8 mm away |
| MC4 - | step 8 | no | no | same, plus the lid-screw boss at y -36 |
| Button (14 AF) | step 8 | no | no (board) | its nut is 1 mm from the vent nut; gasket ledge |
| USB-C (20.6 AF) | step 2, box empty | no | no | lid-screw boss 1.5 mm from one flat, floor step 3 mm from the other. Its cut-out has flats, so the body can't be turned instead |
| Vent (10 AF) | step 2 | no | **yes**, 10 mm nut driver | - |

My spanner model is a thin, short-jawed one, smaller than a standard DIN 894. A real spanner would be blocked sooner.

**Fix (one A base change; needs your choice for the USB-C):**
- **MC4 pair and button: printed nut traps.**
  - Two ribs either side of each nut, open toward the lid side.
  - Drop the nut in. Then screw the round body in from outside by hand. The MC4 body is a round 18.8 mm; a mated cable plug makes a good handle (2 N m, Stäubli MA275).
  - Then crimp the contact and push it in from inside, as Stäubli intends.
  - Measure the real MC4 nut first: the catalogue doesn't print its across-flats size.
- **USB-C: three options.**
  1. Move the socket about 6 mm toward +y, away from the lid boss at y -40.
  2. Move that lid boss.
  3. Use a round hole plus a nut trap. The socket would then sit at whatever angle it ends up; the C plug is reversible, so it doesn't matter.

  Option 1 is the smallest change if the plateau edge allows it.

### B3. How the Pi stack is fixed to its posts is not defined (step 5, BOM S5)
**The problem:**
- Pimoroni's standoffs and screws use all four holes of both the Pi and the NVMe Base Duo.
- The posts' M2.5 inserts sit under the Base Duo. "4 x M2.5 x 6" can't reach them through a 12 mm threaded standoff.

**Fix, with no CAD change:**
- Replace Pimoroni's standoffs with **4 x M2.5 male-female hex standoffs, 12 mm body, 5 mm male thread**.
- The male end goes through the Base Duo into the post insert: 3.4 mm of thread in the 4 mm insert, in a 4.6 mm hole.
- Then the Pi goes on top with the 4 x M2.5 x 6.
- Order: Base Duo (with its SSDs) onto the posts, flex cable into the Base, Pi on.

Done in ASSEMBLY.md and BOM.md.

## Important (works, but slow or easy to get wrong)

**I1. Pi heat post missing from the BOM and the steps.**
- The CAD has a 17 x 17 aluminium post from the Pi's processor to the lid (`kit_refs.pi_post`).
- Neither BOM.md nor ASSEMBLY.md mentions it.
- Decide whether it's in the kit. If it is: cut it from 17 mm square bar, gap pad on the Pi side, bond it to the lid in P5.

**I2. The two stepped FET heat blocks need a mill** (MANUFACTURING.md: "machined 6061"). That isn't home-buildable.
- Plain blocks cut from flat bar can take the step in the gap pad's thickness instead, or two plates bonded together.
- Needs a check against the board's part heights before changing. Not changed.

**I3. Live dock pins on the bench.**
- From step 10 (packs plugged in), A's dock pins are live behind a 10 A fuse while the lid and kickstand go on.
- The side covers use the same shoulder screws and lock screw, so fit them after step 9 and swap them for the wings at step 13.

Done in ASSEMBLY.md.

**I4. Magnet polarity.**
- Sixteen attract-or-repel tests against a reference magnet is where a flipped magnet slips through.
- Stack all 16 magnets in one column; they line up by themselves. Mark the top face of the stack, then peel them off one by one, each keeping its mark.
- **A: mark out. Wings: mark into the pocket.** Every pair then attracts.
- Hang the wing to test before the wing's epoxy cures.

Done in ASSEMBLY.md.

**I5. Dock pod screws.**
- The lower screw of each pod has only 7.5 mm of straight room before the floor step, which cuts 1.2 mm into the key's path. A standard 2.0 L-key won't seat square; a **2.0 ball-end key** will.
- Once the Pi and the board are in, the pod screws are behind them. Replacing a pod means taking the board out.

Done in ASSEMBLY.md (tool).

## Minor
- **M1. Kickstand (step 12): do it with the stand folded.**
  - Folded, the fixed leaves' screws are above the stand's top edge and fully clear.
  - Open, the stand's plate is 24 mm over them.
  - The moving-leaf screws can be reached with the stand open after the hinges are on A, so the stand can be swapped without opening A.
- **To open A for service:**
  1. Fold the stand.
  2. Take out the 4 hinge screws; the stand comes off on its hinges.
  3. Take out the 6 lid screws, all of them clear.

  Lid screws 6 to 9 are under the folded stand. Lid screws 4 and 5 are under the open stand and need an L-key's short arm. Added to ASSEMBLY.md.
- **M2. Tools.**
  - Added: 2.0 ball-end key, 1.5 hex key (M2.5 ISO 7380), 10 mm nut driver.
  - The 17 and 20 mm spanners stay listed until B2 is decided.
- **M3. Gasket tape.**
  - Cutting the tape at 10 stop rings is about 20 knife cuts. Slow, but simple.
  - No change.

## Checked and fine
| Step | Check | Result |
|---|---|---|
| 7 | 8 board screws: key tip, a 7 mm-wide space for fingers to start the screw, driver handle | all clear (`pod_and_board_screws.py`) |
| 11 | lid tilted 1 to 25 degrees about its bottom edge, with heat blocks, gap pads, desiccant clips, pack pads and Pi post, against the base, board, parts, plugs, leads, Pi and packs | clear; the only contact is the lid edge on the lip it pivots under (`access.py lid`, `lid_tilt_contact.py`) |
| 12 | hinge fixed-leaf screws with the stand folded | clear |
| P5 / service | moving-leaf screws with the hinges on A and the stand open | clear |
| 13 | wing and side-cover lock screws from below | clear |
| 2 | vent nut | 10 mm nut driver clear |
| 3 | upper dock pod screw | clear |

## What changes in the CAD if you say go
One A base rebuild:
- round standoff bores (B1);
- MC4 and button nut traps (B2);
- the USB-C move you pick (B2);
- a new build check for each: "standoff turns freely" and "every panel nut is held or has tool room".

Then the build checks, print audit and coupon re-run. The wings, lid, stand and pods are unchanged.

## 16 Dec 2026: status, and the flat kit (kitF)

Adi chose a flat-bottomed A on a separate Starlink adapter on 15 Dec. Build guide: `BUILD_GUIDE_FLAT.md`. Build: `kit.py --V --flat`, 114 of 114 checks.

### Earlier findings
| Item | Status |
|---|---|
| B1 standoffs could not turn | fixed: round bores, nut driver access (check `STANDOFF_TURNS`) |
| B2 panel nuts out of reach | fixed: printed nut slots, parts screw in from outside (check `PANEL_NUTS_HELD`); solar input is two M12 glands with cable tails |
| B3 Pi stack | on M2.5 male-female standoffs (docs) |
| I5 lower pod screw out of reach | fixed: pods screw on from outside, M3 x 10 |
| I1 Pi heat post, I2 milled heat blocks, I3 live dock pins, I4 magnet marking | unchanged: I1 and I2 still open |
| Hinge holes off on the TEDx print | hinge pattern is the measured one; hole positions across A still depend on the shrink step (ASSEMBLY.md P0) |

### Found and fixed on the flat kit
1. **The first flat adapter had no latch teeth.** Its cord opening (|x| < 29 from y -62) cut both latch arms off. No check looked. Now: the v41 latch plate is its own unchanged part, the opening starts at y -39, and `LATCH_TEETH` checks teeth, arms and arm lift.
2. **One 120 mm lip under the dish's edge blocked the release key's 86 mm handle.** Now two 30 mm lips at |x| 47 to 77; check "release key".
3. **Adapter was a 700 g solid block.** Ribbed, pockets open on the dish side (up in the print): 234 g sliced, supports only at the two rail tips.
4. **Wings had a dish-shaped fin** 10.7 mm below their flat front, following the dropped dish. Removed: the wings are flat-bottomed boxes (6 h 20 min and 160 g each, was 7 h 30 min and 199 g), no supports underneath.
5. **Board rests were 4 mm pins 25 mm tall** on the flat floor (about 4 N sideways to snap one). They flare to 8 mm below their top 4 mm.
6. **Dock pod lead room** behind the solder cups 6.6 mm (was 4.6); 5 mm more was tried and cut into the wing's upper magnet wall.
7. **Kickstand statics** now use the dish 21.5 mm further from A and the adapter's mass: hinge factor 1.74, centre of mass 66 mm inside the front support.

### Tried and not taken
- **Hang-on joint for A on the adapter:** both Starlink cords are captive in A's grommets, so A is at the dish when they are plugged either way.
- **Packs sunk onto the floor (A 2.9 mm shallower):** leaves 3.0 mm under the NVMe Base Duo instead of 5.9, needs 15 mm standoffs, thins the Pi bosses' floor. `FLAT_RISE` in kit.py is the switch, for after the Pi stack's underside is measured.
- **Adapter trimmed to the recess shape (189 g):** Adi wants it as wide as A, flush (16 Dec).

### Tool access on kitF (`DOME_KIT=kitF`, same scripts)
Same results as the stepped kit: board screws clear (`pod_and_board_screws.py`), standoffs turn, vent nut clear, lid tilts in under its lip, fixed hinge leaves go on with the stand folded and moving leaves with it open. The gland and button nuts are not reachable with a socket, by design: they sit in the printed slots.

### Print gate on kitF (`state/print_gate_kitF.json`)
Supports from the bed only. No part has a flat overhang over itself wider than a 10 mm bridge (the flagged A base patches are 45 degree gussets; the wings' are lead-channel roofs 9 to 12 mm wide). Unreachable support is crumbs in screw and insert holes (A base 129 of 21,235 segments). Times and weights are in the guide.

### Not verified
Nothing printed. Adapter strength is hand statics only. Gland nut, button nut and NVMe Base underside are assumed sizes. Dock wiring not built.

## 17 Dec 2026: overnight audit before buying and printing (flat kit, kitF)

Scope (Adi): simple to build at home, wings slide on, Maxnetic kept, black ASA on a P1S, every bought part checked against its hole. CAD and datasheets only; nothing printed.

### Found and fixed in CAD

| # | Finding | Evidence | Fix |
|---|---|---|---|
| F1 | **USB-C socket hole was wrong for the part.** CAD had a 16 mm hole with two flats 14.9 apart. | Multicomp MP00244x drawing: 16.0 with ONE flat. And a flat cannot be used at all: the nut is held in its printed slot, so the body has to turn in the hole to be screwed in. | plain round 16.2 mm hole (`kit.py`) |
| F2 | **Shoulder screws on sale have 9 to 9.5 mm threads**; the insert hole was 8.5 deep, so the thread would bottom before the shoulder seated and the wing would hang loose. | McMaster 92981A146 drawing: thread 9. Amazon 5 x 6 / M4 bolts: 8 or 9.5 by listing. | hole 9.7 deep, closed by a 1.2 mm boss on the wall's inside face (0.3 clear of a worst-case A pack); `wing_mount.INS` |
| F3 | Gland nut slot only fits a **brass** M12 lock nut (15 x 3). Nylon nuts are 17 to 19 across flats and 5 thick. | Lapp, WISKA, Adam Tech, Heyco datasheets | no CAD change; BOM names the WISKA brass nut (15 x 2.8) |
| F4 | Cord holes 7.8 mm; the stock silicone grommet needs 5/16 in (7.94). | McMaster catalogue | holes 8.0 |
| F5 | The slicer's shrinkage setting did nothing from the command line: every earlier plate was at 100 %. | outer-wall extent in the g-code: 119.58 mm for a 120.00 bar | meshes scaled 1.005 in X and Y in `slice_p1s_asa.py`; g-code re-measured |
| F6 | Ports were unnamed. | | POWER, AUDIO, SOLAR, +, - engraved 0.5 deep, upright when the kit hangs on the dish |
| F7 | Wing had to be aimed at two holes blind. | | 1.2 mm cone round each keyhole's big hole |

### Found, not a CAD matter (in the BOM and guide)

- The Gore vent has no US seller and is M6 x 0.75; any M6 x 1 vent with a nut fits the plain 6.2 hole.
- SendCutSend does not countersink 2 mm sheet: six lid holes are countersunk by hand.
- The Pi posts take the 3.5 mm wide M2.5 x 4 insert (3.2 holes), not the 4.6 mm wide kind.
- E6-10-224R-50 is 1.6 / 2.7 N m (asymmetric). The stand check already used 1.6.
- The button with wire leads is not sold singly: the lug version needs four soldered wires.
- The Ethernet cable must be threaded and then given one crimped plug (an RJ45 will not pass an 8 mm hole, and the tunnel wall is too low for a bigger one).
- No extra-soft 1.6 mm silicone foam was found for the dock ring.

### Still open

I1 (Pi heat post) and I2 (stepped heat blocks): now a CNC order from the STEP files in `out/cnc/`, not quoted. Button nut and USB-C nut thickness: not in the datasheets. `coupon_board_posts` does not build for the flat kit (3 solids); the fit coupon's 120 mm bar replaces it for shrinkage.
