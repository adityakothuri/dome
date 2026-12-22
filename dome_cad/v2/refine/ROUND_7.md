# Round 7 (13 Dec 2026): packs rigid once on

Adi: "what i want is for these b packs to be rigid once attached. on v1 they could twist and rotate; they were held only by one screw and the Powerpole connectors."

## Changes (from `layout/kit_refine.json` `wing_mount.SEAT`, `KW`; rebuilt)
All of these are printed shapes. No new parts and no new assembly step.
- **Upper slot:** ends in a 90 degree V, tangent to the shank at home. The lock screw and the magnets pull the steel shank into it, so the top of the pack has no play along the slide or in depth. The V runs the full 5.7 mm of the wall, so it also resists tilting.
- **Lower slot:** its last 1.5 mm narrows to the shank's own 5.0 mm, which fixes depth. Its end is 0.3 mm past the shank, so only the upper slot acts as the stop and the two slots never fight each other.
- **Keyhole wall:** 5.7 mm (was 5.5), so the screw head sits on it at home. The slide keeps 0.3 mm of float on the pad side.
- **Pad lands:** a 0.3 mm land under each screw pad (1 mm flat with a 1 mm ramp before it) closes that pad-side float in the last 1 mm of travel. At home there is zero designed play across the slide.
- On the tree, the pack is located at the top by the V, at the bottom by the neck, and across by the head on its wall and the pad on its land, at both screws. The twist that v1 had is now resisted at both screws: hand calculation SF 6 on the wing's own weight (HAND_CALCS).

## Checks
106 of 106 pass. The new "seat" checks, for the wing and the side cover: moving the pack 0.1 mm in any direction runs into steel or a pad; the lower slot end stays clear; the lands touch their pads without overlapping. The magnets still sit 0.3 mm apart at home (SF 3.4), and the slide is clear at every step.

## Honest limits
- **Print accuracy:** the design has zero clearance, but the printed parts will be about ±0.1 mm. If a print is tight, the lock screw pulls the pack up the ramp. If it is loose, up to about 0.1 mm of play is left. The first print will show which.
- **Magnets on a tight print:** with no squeeze designed in, the magnets alone seat the pack fully. On a tight print they stop at the ramp, about 1 mm short, still holding it at about 16 N against its 10 N weight, and the screw does the rest.
- No fresh reviewer for this round.
