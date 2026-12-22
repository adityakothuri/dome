# Round 1 (13 Dec 2026)

Build: `kit.py --V` with board V19, parameters in `v2/layout/kit_refine.json`. **97 of 97 checks pass** (`v2/state/kitV_checks.json`; baseline 95 of 95 in `v2/state/baseline_r0/`). Print STLs re-exported to `v2/out/print_kitV/` (catch and catch clip removed). Views in `v2/refine/views/r1_*`.

## Changes

| # | Part | Change | Numbers |
|---|---|---|---|
| 1 | Wing / side cover lock | Printed spring catch (slider, spring, clip, M2.5 clip screw, per side) replaced by one captive ISO 7380 M3 x 10 screw, up through the wing's bottom end into an M3 x 5.7 insert in a lock lug on A's lower shoulder-screw pad | 5.9 mm in the insert; backed out 6.5 mm it is still held by a 1.5 mm thread-formed collar and slides clear of A; head recessed 0.35. Lug 9.5 x 8 x 11, outer underside 45 degrees (no support) |
| 2 | Lid seam | 1.0 mm fence on the base's top and side walls (bottom edge already had the lip): the lid drops into a pocket, 0.2 clear | 0.4 mm of shift in x or y collides 74 to 116 mm3: the lid locates before any screw |
| 3 | A shell | Outer plan corners R 3.5 to match the wings (was 1.5) | inside radius never under 0.8 |
| 4 | Board posts (printed, 6) | Flared: r 3.5 for the top 3.5 mm (under the board's 7.0 keep-out), 45 degree cone, r 4.75 to the floor | bending stress at 4 g: 17.8 to 7.1 MPa (HAND_CALCS.md) |
| 5 | Dock pod | Spring half floats 0.3 mm in x and depth in a soft silicone potting (Shore A 25 to 35, not epoxy); pod held by 2 x M3 x 8 into M3 inserts (were thread-forming) | float check 0.00 mm3 at all four +-0.3 shifts; pods meet face-on 0.2 short at home |
| 6 | Fasteners | 3 screw sizes (M2.5 Pi only, M3, M4); 20 small parts removed (BOM.md) | |

## Not done, and why
- Discrete magnets in the wing and A: no room for retained pockets without breaking A's sealed wall. Snap and polarity come from the Maxnetic connector's own N / S magnet pair (4.5 N minimum). Deviation from the brief, flagged for Adi.
- Inside wall-to-floor fillets beside the packs: the packs sit 0.35 to 1.5 mm from the walls.
- Moving every constant from `kit.py` into the JSON: the refinement parameters are in `kit_refine.json`; older constants are still in `kit.py`.
- Print audit's mesh analysis (bed contact, overhang, thin walls) ran out of memory on the A base; STLs exported without it (`--stl-only`). The build's own bed-fit check passes (A base 49.8 x 233.4 x 249.6).
