# Dome v2 enclosure: the critic's tests

The critic assumes the design is wrong until a test shows otherwise. A test passes only on a number produced by a script in
this repo (FEA, a geometric check, a slicer run) or on a cited datasheet figure. "Looks fine", "should hold" and hand
estimates with no margin stated are failures. Limits are fixed here before the tests are run and are not loosened afterwards;
a limit may only be changed with the reason written next to it.

Material for every printed part: ASA, E 2379 MPa, yield across layers 32 MPa (`scripts/fea_t2c.py`). Lid: aluminium 5052-H32,
E 70,300 MPa, yield 193 MPa. FEA: text-to-cad `cad step solve` (netgen + CalculiX), linear static, meshes under 40k elements.
FEA results on printed parts are only as good as the assumed across-layer strength: every structural pass is CAD-level and
still needs a printed coupon.

## S. Structure (FEA, `scripts/kit_fea.py`)

| id | Test | Load | Pass |
| --- | --- | --- | --- |
| S1 | Lid seal: the lid stays down on its gasket | gasket reaction 0.2 N per mm of rim (closed-cell silicone at 25 % squeeze on a 2.6 mm land) plus the pack pads' push plus (from 5 Dec, board V19) the board's lid heat pads, 85 N worst over the heat blocks' footprints (handoff s5), lid held only at its screws | lift at the rim under 0.15 mm everywhere (a quarter of the 0.6 mm gasket); lid stress SF 3 |
| S2 | Kickstand rail | the hinge's larger slip torque (2.7 N m per hinge) at the rail root | SF 2.0 |
| S3 | Hinge bosses on A's top wall | the same torque prying the fixed leaf: pull on its two M4 inserts | SF 2.0 |
| S4 | Tether loop | 500 N on the web between the two holes (about 10 times the kit's weight, a drop taken up by a cord) | SF 1.5 |
| S5 | Wing on its shoulder screws (from 6 Dec; was: wing tongues) | 50 N hand press on the wing's outer face, both directions, the wing held at its two keyhole slots | SF 1.5 |
| S6 | Side knock on the open kickstand | 20 N sideways at the foot | SF 1.5 |
| S7 | Strap bar on a wing | 200 N from the strap, toward the tree (a 5.4 kg kit held by friction needs about 130 N) | SF 1.5 |
| S7b | Strap bar on a side cover (A used alone) | the same 200 N; cover held at its two keyhole slots (from 6 Dec; was: at its two screws) | SF 1.5 |
| S8 | A's shoulder-screw pad (from 6 Dec) | half the strap's 200 N toward the tree and 10 N of hang on the insert's bore; 50 mm of A's base held at its cut faces | SF 1.5 |

S7 and S7b were added on 1 Dec after the independent review pointed out that a strap round the whole kit would cross the dish's face.
S3's load model was changed once, with the reason in `kit_fea.py`: the hinge's moment as a whole goes into the aluminium lid the leaf is screwed
through; S3 tests the pull-out of the two inserts from the printed boss with the wall held. The lid and base as one assembly are not modelled.

## G. Geometry and assembly (`kit.py --V`, `board_audit.py`)

| id | Test | Pass |
| --- | --- | --- |
| G1 | All kit.py checks | 100 % |
| G2 | Board audit | 100 % |
| G3 | Gasket clamping | no stretch of gasket further than 60 mm from a clamp point (screw or hook), measured along the rim |
| G4 | Every screw has a tool path with the parts that are present at that step | all |
| G5 | Wall thickness (`kit_print_audit.py`, rays through parallel walls) | no printed wall under 1.2 mm outside the named features listed in the report |
| G6 | Each printed part is one valid solid | all |
| G7 | Leads have a path | the wing's dock target to its pack cavity is open air (probes) |
| G8 | No closed voids | every printed part has one shell |
| G9 | Positive lock | every wing and side cover is held by steel in bearing that no pull can undo, not by magnets or a snap that a pull can override. Changed 6 Dec (was: "by at least one screw, not by magnets or a click"), reason: Adi chose slide and click; every pull off, up or sideways is taken by the shoulder screws' heads and shanks, and the one free direction (sliding back down) is blocked by the catch's nose bearing square on a steel head, which the load cannot push aside; only its tab releases it. Tested in kit.py ("catch" checks) |
| G10 | Cables can be fitted | every cable either passes its opening with its plug on, or is stated as made up after threading |

## P. Printing

| id | Test | Pass |
| --- | --- | --- |
| P1 | Every printed part fits the bed in a stated orientation | all |
| P2 | Overhangs in that orientation | every face steeper than 45 degrees from vertical is either on the bed, a bridge under 12 mm, or listed with its support |
| P3 | Sliced once | each part slices without errors and the layer preview has no floating regions (not run yet counts as FAIL) |

## F. Field

| id | Test | Pass |
| --- | --- | --- |
| F1 | Every opening in a sealed volume has a named seal and a named cap for when it is unused | all |
| F2 | Every bought part has a part number and a datasheet dimension behind its model | all (open ones listed) |
| F3 | Heat | a stated path and a number for every source over 1 W; no number counts as FAIL |
| F4 | Tether, strap and stand-alone use | modelled and checked |

## Verdict rule

PASS only if every S, G and P row passes and every F row passes or is listed as an accepted open item by Adi.
Results go in `state/CRITIC_REPORT.md`, one row per test with the number, the file that produced it and PASS or FAIL.
