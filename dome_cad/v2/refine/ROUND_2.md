# Round 2 (13 Dec 2026)

Build: **99 of 99 checks pass** (`v2/state/kitV_checks.json`). Parameters in `v2/layout/kit_refine.json` (new blocks `hinge`, `tether`, `dock.mouth_len` / `pod_side_wall`). STLs re-exported. Views `v2/refine/views/r2_*` (R3b now cuts through the pod's chamber and its closed A-side wall with the lead hole).

## Review 1 MUST FIX: closure

| # | Finding | Fix | Proof |
|---|---|---|---|
| 1 | Dock pod open on two sides; can't be potted; nothing holds the spring half | Pod is a closed cup: 1.2 mm A-side wall with an 8 x 12 lead hole matching A's window; mouth = body + 0.3 for 3.5 mm; behind it a chamber 1.0 mm larger (0.5 toward the outer wall, leaving 1.2); back fill hole the size of the mouth. Silicone fills the whole cup and locks behind both shoulders. ASSEMBLY P3 rewritten (primer, taped face with shims, leads taped, pour from the back) | check "dock retention": plug moved 0.6 mm along the slide hits the pod 49 / 150 mm3; float check still 0.00 at +-0.3; HAND_CALCS: SF over 50 against the 6.2 N magnets |
| 2 | Hinge insert holes 5.9 deep for an 8.1 insert | Holes 5.6 x 8.6 (`hinge.insert_hole`) | check "hinge bosses": insert length + 0.5 open, floor left under it |
| 3 | Hinge screw M4 x 12 in ASSEMBLY and JSON | M4 x 16 everywhere | new check "hinge screws": 5.4 mm in the insert, short of the hole's end |
| 4 | Tether ear 1.47 mm ligament | 4.0 hole moved 0.75 inward: 3.0 mm ligament, still 1.0 clear of the facet wall; break edges 0.5 | check "tether": ligament 3.00; HAND_CALCS: SF 2.7 at yield, 3.3 ultimate against 500 N |

## SHOULD FIX

| # | Done? | What |
|---|---|---|
| 1 Lock torque | Done (docs) | 0.2 N m, snug; HAND_CALCS: 330 N preload, 16 MPa under the head. Washer not added: the head bore is 6.3 and the collar sits right above it |
| 2 Thread locker on ASA | Done | plastic-safe thread locker or nylon-patch screws (ASSEMBLY tools, BOM) |
| 3 Nothing holds a wing while the lock goes in | Skipped | a 0.3 mm bump in a printed keyhole slot wears off in a few dozen cycles in PETG / ASA and fights the 500-cycle goal; the step says hold it home for the one screw. Flagged to Adi with the magnet question |
| 4 Inside fillets at boss blocks, pads, lug | Partly | lid bosses and hinge blocks already stand on 45 degree gussets; pads on gussets. The lug's root is a 45 degree underside. Plain fillets elsewhere left for a later round (risk of breaking the wing's 0.35 mm pack clearances) |
| 5 Shoulder screw still assumed | Open | needs a real catalogue part from Adi's supplier; BOM marks it ASSUMED |
| 6 Tool list | Done | 2.0 / 2.5 keys only, T20 (prep), 5 mm nut driver; step 4 now 2.5 |
| 7 Print audit not run | Partly | mesh audit run on dock pod, wing base, latch plate, stand (`v2/state/print_audit.json`): all fit and are watertight; the pod's chamber roof is an 11 mm bridge; wing thinnest 0.75 on 0.8 % of its walls (unchanged from 6 Dec, keyhole lips). A base still too big for this Mac's memory |
| 8 Single source of truth | Partly | the new hinge, tether and dock values moved to JSON; the older wing-mount constants stay in `wing_mount.py` |

Notes done: insert count corrected (32 in A), the lid-boss skin note, the live-pins warning in ASSEMBLY.
