# Round 4 (13 Dec 2026, last round)

Build: **103 of 103 checks pass**. All print STLs re-exported, `dock_pod_R.stl` added (the pods are mirror prints and do not swap); `A_base_placed.stl` (6 Dec) deleted. Coupons re-made (the ring now has two diagonal ties, 32.7 cm3). Views `refine/views/r4_*`. `MANUFACTURING.md` now opens with a pointer to `refine/` and its catch rows are gone.

## Review 3 MUST FIX: closure

| # | Finding | Fix | Proof |
|---|---|---|---|
| 1 | Gasket 1.15 mm wide, loose, lid could slide off it, stop holes too tight | 1.0 mm ledge with a 45 degree underside round the inside of every wall at the top (prints without support; steps round the two MC4 nuts by 0.3). Gasket is now a 1.6 mm adhesive-backed band stuck to the lid at its edge, so it moves with the lid; holes 7.6 round the 7.0 stops | check "gasket": with the lid moved 0.5 in x / up and 0.15 down, 97.2 % or more of the band stays on land; gasket one valid solid; every inside part still clears base, gasket and lid |
| 2 | Pod air vent 0.25 mm from an insert hole | Vents at d 18 and 44 | new check "dock pod": 3.25 mm of plastic between vents and insert holes |

## SHOULD FIX

| # | Done? | What |
|---|---|---|
| 1 Heat mismatch | Done (calc + steps) | HAND_CALCS round 4: lid 0.22 %, fence fits hot (0.32 % of 0.43 %), outer lid bosses take about 120 N (SF 4); board screws to head-touch + 1/8 turn so it slips first; brass standoffs are the datum. Lid holes not opened (a deeper countersink would leave no land in 2 mm sheet) |
| 2 Wing pack loose | Done (BOM, P4, calc) | two 1.5 mm foam pads on each wing lid; cut thinner if the real pack is at the top of its tolerance |
| 3 A pads zero preload | Done (BOM, calc) | 2.5 mm soft pads: 40 % squeeze nominal, 64 % worst case, 115 N on the stops |
| 4 No right pod STL | Done | `dock_pod_R` in the print audit list and exported; ASSEMBLY step 3 says which wall |
| 5 MANUFACTURING.md stale | Done | pointer to `refine/` at the top, catch rows removed, gasket, coupons and pods rows corrected |
| 6 Inside fillets | Skipped | as rounds 2 and 3 |
| 7 Single source / A base audit / old STL | Partly | old STL deleted; A constants still in `kit.py`; A base mesh audit still too big for 8 GB |
| 8 Coupon ring bows | Done | two diagonal ties at the bed face; P0 measures its diagonals first |
| 9 Coupon inserts | Done | P0 says set inserts first; BOM +12 M3, +4 M4 |
| 10 Hinge spacer on the fence | Done | spacer ends 0.4 short of the lid's edge |
| 11 Shoulder screw assumed | Open | needs Adi's supplier drawing |

Notes done: BOM title, P1 insert-floor note.
