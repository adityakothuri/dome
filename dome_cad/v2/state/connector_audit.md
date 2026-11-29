# Connector usability audit (prompt 3.1), first pass

28 Nov 2026. Block level, on floorplan F4 (board left). Inputs `layout/ports.json`, script `scripts/connector_audit.py`, views `out/views/ports_O*.png`. Plug sizes are from the vendor drawings in `refs/connectors/` except where marked assumed there. Nothing is printed; no person has tried any of this.

## How each result is decided

For each connector the script builds the seated plug, its mating stroke, the cable out to its minimum bend radius (or a 40 mm finger for the button), a hand zone 25 mm all round the grip, and for MC4 a 30 mm tool zone beside the plug. Each zone is sampled on a 3 mm grid and tested against the kit (dish, A, both B packs), the table (P1), a 250 mm trunk on A's outer face (P2a vertical, P2b leaning back 25 degrees; the geometry is the same, only the drip direction changes) and the ground under the sky face (P3). P4 asks whether anything stands proud of the kit's own outline. A connector fails if any zone is blocked in P1 or P2.

**What the kit rests on in P1:** nothing but A's bottom face. With A in the kickstand recess there is no kickstand, and the kit balances upright on a face 37.8 mm deep (it tips at about 5 degrees). So P1 here is "upright on the table". A real demo needs a stand or something to lean on; see Gate 1 question 4.

**Starlink Mini tilt:** Starlink gives no fixed angle (the app guides pointing). Flat against a vertical trunk the dish face is vertical, which is a poor sky view; P2b is the trunk leaning 25 degrees. A tilt bracket is outside this prompt.

## Options

| | Option | PV | Button, M8, USB |
|---|---|---|---|
| O0 | Prompt baseline | MC4 bulkheads on A's flat bottom face | bulkheads on the bottom face |
| O1 | 45 degree corners | MC4 bulkheads on corner cuts | on the other corner cut |
| O2 | Alcove | MC4 bulkheads in the roof of a 47 mm deep bay beside the Pi row | in the bay roof |
| O3 | Alcove + pigtails down | two M12 glands in the bay roof, 200 mm leads ending in MC4s | in the bay roof |
| O4 | Alcove + pigtails sideways | two M12 glands in the Pi row's side wall, facing sideways under the bay roof | in the bay roof; USB with a right-angle plug |

The alcove: the Pi row (x -47 to 74.5) is the only part of A that reaches the bottom, so it is the foot. The bottom-left corner beside it is a bay 101 wide and 47 deep, open below and to the left. In O2 to O4 the B packs sit level with the bay roof so they do not wall it in.

## Result per connector and pose (PASS = every zone clear and water drips away)

| Option | Connector | P1 table | P2a tree | P2b tree, tilted | P3 face down | P4 packed |
|---|---|---|---|---|---|---|
| O0 | MC4 + | **FAIL** (plug, stroke, bend, hand, tool) | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (stands proud) |
| O0 | MC4 - | **FAIL** (plug, stroke, bend, hand, tool) | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (stands proud) |
| O0 | Button | **FAIL** (plug, stroke, bend) | PASS | PASS | PASS | **FAIL** (stands proud) |
| O0 | M8 sensor | **FAIL** (plug, stroke, hand) | **FAIL** (hand) | **FAIL** (hand) | PASS | **FAIL** (stands proud) |
| O0 | USB AudioMoth | **FAIL** (plug, stroke, bend, hand) | PASS | PASS | PASS | **FAIL** (stands proud) |
| O1 | MC4 + | **FAIL** (plug, stroke, bend, hand, tool) | **FAIL** (hand, tool) | **FAIL** (hand, tool) | **FAIL** (hand, tool) | PASS |
| O1 | MC4 - | **FAIL** (plug, stroke, bend, hand, tool) | **FAIL** (tool) | **FAIL** (tool) | **FAIL** (hand, tool) | **FAIL** (stands proud) |
| O1 | Button | **FAIL** (bend) | PASS | PASS | PASS | PASS |
| O1 | M8 sensor | **FAIL** (plug, stroke, hand) | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (hand) | PASS |
| O1 | USB AudioMoth | **FAIL** (plug, bend, hand) | **FAIL** (plug, hand) | **FAIL** (plug, hand) | **FAIL** (plug, hand) | PASS |
| O2 | MC4 + | **FAIL** (plug, stroke, bend, hand) | PASS | PASS | **FAIL** (hand) | PASS |
| O2 | MC4 - | **FAIL** (plug, stroke, bend, hand) | **FAIL** (hand) | **FAIL** (hand) | PASS | PASS |
| O2 | Button | PASS | PASS | PASS | PASS | PASS |
| O2 | M8 sensor | PASS | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (hand) | PASS |
| O2 | USB AudioMoth | **FAIL** (bend) | PASS | PASS | **FAIL** (hand) | PASS |
| O3 | MC4 + | **FAIL** (bend, hand, tool) | PASS | PASS | PASS | PASS |
| O3 | MC4 - | **FAIL** (bend, hand, tool) | PASS | PASS | PASS | PASS |
| O3 | Button | PASS | PASS | PASS | PASS | PASS |
| O3 | M8 sensor | PASS | **FAIL** (hand) | **FAIL** (hand) | **FAIL** (hand) | PASS |
| O3 | USB AudioMoth | **FAIL** (bend) | PASS | PASS | **FAIL** (hand) | PASS |
| O4 | MC4 + | PASS | PASS | PASS | PASS | PASS |
| O4 | MC4 - | PASS | PASS | PASS | PASS | PASS |
| O4 | Button | PASS | PASS | PASS | PASS | PASS |
| O4 | M8 sensor | PASS | PASS | PASS | **FAIL** (hand) | PASS |
| O4 | USB AudioMoth | PASS | PASS | PASS | **FAIL** (hand) | PASS |

The full table with one column per zone is `connector_audit_table.md`.

## What it says

- **O0 (the prompt's positions) fails every connector in P1**: the port face is the face the kit stands on. The MC4 pair also fails on the tree, because the hand zone behind the plugs reaches the bark, and every bulkhead stands proud of the bottom face when the kit is set down.
- **O1 (45 degree corners) does not fix it.** A plug leaving at 45 degrees still needs 58 mm of drop for an MC4, and the ports on the cut are 13 to 27 mm above the table.
- **O2 (alcove) fixes the button and the M8** but not the MC4s: a mated MC4 with its cable is 62 + 20 + 33 = 115 mm long and the bay is 47 deep. 
- **O3** moves the MC4 connection onto 200 mm leads, which passes on the tree, but a gland pointing down still needs 55 mm (22 gland + 33 bend) under a 47 mm roof.
- **O4 passes every connector in P1, P2a and P2b.** The PV glands face sideways out of the Pi row's wall, under the bay roof: the leads run out of the open end of the bay, the MC4s are joined in free air with both hands and the unlocking tool, and the roof keeps rain off the glands. Button, M8 and USB sit in the roof, on the side of the wall nearest the dish so a hand clears the trunk.
- O4's two fails are both P3 (lying face down): the hand zone of the M8 and USB reaches 4 mm below the dish's sky face. Not a P1 / P2 fail; in that pose you lift the kit's edge or plug in before laying it down.

## Other connectors

| Connector | Result | Basis |
|---|---|---|
| B dock, left | PASS in all poses, block level | The pack moves straight in along x, entirely outside the dish (A's left wall is at x -148, the dish edge at -130). On a tree the 250 mm trunk only touches A (the packs' outer faces are flush with A's). Latch release position is not designed yet: re-run when it is |
| B dock, right | **Needs a relieved underside** | A is off-centre, so the right pack laps the dish by 55 mm (x 74.5 to 130). The dish there is up to 14.4 mm proud at the corner nearest A's top (x 75, y -54), against a flat pack underside at 12: 235 mm2 of the pack's footprint is too low by up to 3.4 mm. The prompt already asks for B's underside to follow the dish slope (4.6); with identical packs both get the relief. Stroke along x is otherwise clear |
| Starlink DC + Ethernet into the recess | Not a field connection | Both plugs go into the dish first; A then slides on over them (as TEDx). Checked in Phase 3 against the plug bodies (Starlink DC plug 13.3 dia x 34.5; RJ45 boot) |
| USB-C service | Internal | Lid off |

## Open details in O4 (Phase 3)

1. The button's finger zone crosses the line of the two PV leads. The leads are flexible and hang away, but the button should move to the far end of the bay or the glands to the lower half of the wall.
2. The USB bulkhead found (Multicomp MP002445) needs a 16 mm hole and a 21 mm housing; the wall is 37.8. It fits one row only. An M8 or a gland for the AudioMoth lead would be smaller.
3. MC4 on pigtails means the two 200 mm leads need a clip to park them when packed.
4. Unmated MC4s are only IP2X: caps on the pigtail ends when no panel is connected.
5. Zones are not yet tested against each other (neighbouring plugs), only against the kit, table, trunk and ground.

## Recommendation

O4. It changes the prompt's port list in two ways: PV becomes two glands with MC4 pigtails instead of two panel-mount MC4s, and every port moves to the bottom-left bay (the prompt had button, M8 and USB at the bottom right). For the PCB: PV still arrives at the board's bottom edge (about 60 mm from the glands), and the three signal harnesses are now on the same side as the board (about 60 to 90 mm) instead of across the box.
