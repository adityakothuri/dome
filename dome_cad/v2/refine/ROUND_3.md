# Round 3 (13 Dec 2026)

Build: **101 of 101 checks pass**. Calibration coupons `coupon_lid_ring` (28 cm3, 249.6 x 233.4 x 9.8) and `coupon_board_posts` (6.7 cm3, 7.0 tall) by `v2/scripts/refine_coupons.py`, both one valid solid (`v2/state/coupons.json`), STEP in `out/step/kitV/`, STL in `out/print_kitV/`. All print STLs re-exported. Views `refine/views/r3_*` (R1 now cuts the lock screw's axis, x 120.3).

## Review 2 MUST FIX: closure

| # | Finding | Fix | Proof |
|---|---|---|---|
| 1 | No allowance for the printed base's shrink against the lid, board and Pi | Fence gap 0.2 to 0.5 (`lid_seam.fence_gap`); XY shrinkage compensation made a mandatory, measured slicer setting (ASSEMBLY P0); two coupons cut from the built base itself, printed and tried with the real lid and board before the A base; the build reports the scale error each fit takes | check "scale": lid in fence 0.43 %, lid holes 0.14 %, board holes 0.16 %, Pi 0.26 %, all above the 0.1 % residual after compensation; check "lid seam": 0.5 clear, 0.7 mm shift collides 78 to 253 mm3 |

## SHOULD FIX

| # | Done? | What |
|---|---|---|
| 1 Dock float / boss clearance / retention calc | Partly | Potting now only in the chamber and fill hole; the mouth's 0.3 gap is kept open with two shim strips in P3, so the body can rock on the silicone behind it. HAND_CALCS states the real retention (cups embedded, primed body and carrier: SF over 40) and P3 primes the connector. Open: the target recess's lead-in is not on the Mill-Max drawing we have; check the boss entry on the first connector samples |
| 2 Fill-hole air trap | Done | two 1.5 mm vents through the flange at the trapped corner (d 9 and 44, clear of the inserts); P3 pours with a syringe, tilted 30 degrees A side down, until silicone shows at both vents |
| 3 No compression stop | Done | 0.6 mm printed stop ring (r 3.5) on all 10 lid and hinge bosses, through holes in the gasket; insert holes now cut from the stop's top (lid-boss floor 0.4 to 1.0). check "lid compression stops" |
| 4 Fence knife edge | Done | back-edge chamfer 1.0 to 0.5 (`shell.back_ch`): the fence keeps a 0.5 flat top; the same 0.5 on the wings' backs, so the radii and chamfers stay one family |
| 5 Inside fillets | Skipped | load-carrying blocks already stand on 45 degree gussets; adding fillets as a last operation on a 279 cm3 shell with 60 cuts risks the 0.35 mm wing-pack clearances for little gain |
| 6 Stale statements | Done | HAND_CALCS 2 (torque, thread locker), wing_mount docstring (M3 x 10), the "wing hold" check text |
| 7 Lock-screw preload | Done | "head touches, then 1/8 turn" (80 to 170 N, SF 3 or more on the insert at 55 C) |
| 8 Tether ear below SF 3 at yield | Skipped | spacers extended outboard would stick out past A's silhouette (locked look); the ear is SF 2.7 at yield and 3.3 at break, and yield there is local |
| 9 Single source / A base audit | Partly | wing-mount numbers (`T`, `DS`, `YF`, `SH`, `PAD_T`, `PAD_H`, `INS`, `KW`, `DOCK_X`, `GAP`) moved to `kit_refine.json` `wing_mount`. The older A constants stay in `kit.py`. The A base mesh audit still does not fit in this Mac's 8 GB |
| 10 Shoulder screw assumed | Open | marked ASSUMED in the JSON and BOM; needs the supplier's drawing |

Notes done: R1 view on the screw axis; countersinks 6.9 x 1.75 (heads flush); HAND_CALCS keyhole shear-out arithmetic corrected (2170 N per head).
