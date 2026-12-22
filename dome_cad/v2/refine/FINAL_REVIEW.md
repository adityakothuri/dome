# Final review: Dome v2 kit refinement (13 Dec 2026)

Four build-and-review rounds, each reviewed by a fresh reviewer that was given only the repo files and the scorecard (`REVIEW_BRIEF.md`). The loop stopped after round 4, as the brief sets. Round 5 (13 Dec, Adi's request after the loop): magnets that hold a wing up on their own, and the shoulder-screw MUST FIX closed. **Round 5 was not given to a fresh reviewer.**

Final build: **106 of 106 checks pass** (round 6: home-buildable dock pods and tape gasket, `ROUND_6.md`; the pod vent check went with the vents) (`v2/state/kitV_checks.json`). Parameters: `v2/layout/kit_refine.json`. CAD: `v2/out/step/kitV/` (STEP, dish frame). Print STLs: `v2/out/print_kitV/` (A base, 2 wing bases, 2 wing lids, stand, latch plate, 2 side covers, 2 dock pods, 2 calibration coupons). Docs: `ASSEMBLY.md`, `BOM.md`, `HAND_CALCS.md`, `PCB_ISSUES.md`, `ROUND_1.md` to `ROUND_4.md`, `REVIEW_1.md` to `REVIEW_4.md`, views in `views/`.

## Last scorecard (review 4)

| Line | Result | Why |
|---|---|---|
| Shape strength | PASS | Uniform walls, one radius family, gussets under every boss and pad, stepped seam with stops, hand calcs with assumptions. Inside fillets still not added (SHOULD FIX) |
| B packs | **FAIL** | Interlock, lock screw (SF 12.6), dock float and retention all pass; the assumed shoulder screw does not match the catalogue part (MUST FIX 1) |
| Looks | PASS | One silhouette, R 3.5 everywhere, lid edge hidden on three sides, screws only on the tree face |
| PCB fit | PASS | Routed board matches V19 exactly; all clearances and plug rooms checked |
| Build | PASS | 13 steps, about 29 min after prep; 3 screw sizes, 2 hex keys; lid, board and latch plate self-locate |
| CAD hygiene | FAIL (SHOULD FIX) | Valid solids and zero interferences, but older A constants still live in `kit.py`, and the A base mesh print audit needs more than 8 GB |

## MUST FIX per round and how each closed

| Round | MUST FIX | Closed by |
|---|---|---|
| 1 | Dock pod open on two sides, can't be potted, nothing holds the spring half | Round 2: closed cup, silicone plug locked behind shoulders (check "dock retention") |
| 1 | Hinge insert holes 5.9 deep for an 8.1 insert | Round 2: 8.6 deep (check) |
| 1 | Hinge screw M4 x 12 too short in the docs | Round 2: M4 x 16 everywhere (check: 5.4 mm in the insert) |
| 1 | Tether ear ligament 1.47 mm | Round 2: 4.0 hole, 3.0 mm ligament, SF 2.7 at yield / 3.3 at break |
| 2 | No allowance for the printed base shrinking against the lid, board and Pi | Round 3: fence gap 0.5, mandatory XY shrink compensation, two calibration coupons, check "scale" |
| 3 | Gasket 1.15 mm wide and loose | Round 4: 1.0 mm inside ledge, 1.6 mm band stuck to the lid (check "gasket": 97 % or more on land at any lid shift) |
| 3 | Pod air vent 0.25 mm from an insert hole | Round 4: vents moved (check: 3.25 mm) |
| 4 | **Shoulder screw: catalogue 5 / M4 parts (McMaster, Ganter, Elesa) have a 9 mm head, 4.0 tall, 8 mm thread; the CAD assumes 8 / 3.5 / 6.5. A 9 mm head does not pass the 8.6 keyhole and an 8 mm thread bottoms in the 7.0 hole** | **Closed in round 5:** head 9 x 4.0, thread M4 x 8 in `wing_mount.SH`; M4 x 8.1 inserts in 8.5 mm holes; pad 7.0 out (1.1 mm of wall kept); wing 2 mm wider each side (kit 404.4 wide); check "shoulder screws". Was: put the real part's drawing values in `kit_refine.json` `wing_mount.SH` (head_r 4.5, head_h 4.0, thr_l 8.0), insert hole 8.6 deep, pad 1.0 further out (`PAD_T` 6.5, keeps the 1.1 skin; kit about 2 mm wider), rebuild, add a check that the shoulder seats. Or find a 5 x 6 / M4 with an 8 mm head and 6 mm thread and keep the CAD |

## Still open (SHOULD FIX, logged)
- Inside R 1.0 fillets at hinge-block roots, shoulder pads and the lock lug (skipped in all rounds: gussets already carry these; risk to tight pack clearances).
- Inserts in the lid-boss stops: press slowly so the 0.6 ring does not bulge (review 4 SHOULD 1).
- No fence at the two top facets, so the gasket edge shows there (review 4 SHOULD 3).
- Wing lid pad load and pads not drawn (review 4 SHOULD 4).
- `v2/state/print_audit.json` still holds the 6 Dec A base mesh audit; it is stale (review 4 SHOULD 5).
- Bed margin after shrink compensation: the A base is 249.6 long on a 256 bed; at +0.5 % it is 250.8 (review 4 SHOULD 7).
- Tether ear SF 2.7 at yield (under 3).
- Older A constants not yet in the JSON.

## Deviations from the brief (for Adi)
- **Magnets (round 5):** 4 pairs of 10 x 4 x 2 N52 per wing, in pockets on the outside of A's pads (A's sealed wall is not cut). They hold a 1.01 kg wing up on their own with the dish upright, SF 3.4 (check "magnets"; hand calc in HAND_CALCS.md). The Maxnetic carries the power; the lock screw only reinforces. The side covers have no magnets (lock screw only).

## Hand calcs
All in `HAND_CALCS.md`, with assumptions: drop and 4 g loads on the wing mount (lowest SF 11.5), insert pull-out (lock screw SF 12.6), lid seam and gasket, board posts, tether ear, hinge screws, dock retention (SF over 40), lock-screw preload, heat mismatch (lid, fence, board), pack pads. No FEA or simulation was run for this refinement.
