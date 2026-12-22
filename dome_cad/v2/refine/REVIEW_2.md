# Review 2: Dome v2 kit, variant V (round 2 state, 13 Dec 2026)

Reviewer: independent mechanical / industrial design review per `REVIEW_BRIEF.md`. No build was run. Evidence comes from:
- Round-2 docs: `ROUND_2.md`, `ASSEMBLY.md`, `HAND_CALCS.md`, `BOM.md`, `PCB_ISSUES.md`.
- `v2/layout/kit_refine.json`, `v2/scripts/wing_mount.py` and `v2/scripts/kit.py`.
- `v2/state/kitV_checks.json` (99 / 99 pass) and the views `refine/views/r2_*`.
- The routed board file (mounting holes).
- Three STEPs opened one at a time with CadQuery and probed by point classification: `dock_pod.step`, `A_lid.step` and `A_base.step`.

How to read the scorecard: a line passes only if every item in it is met. The worst finding behind a failed line is named in the line.

## Round-1 MUST FIX: closure verified

| # | Claim | Verified |
|---|---|---|
| 1 | Dock pod is a closed cup with a retaining shoulder | Yes, with one gap. `dock_pod.step` is one valid solid, 5234.8 mm3, with a closed 1.2 mm A-side wall and an 8 x 12 lead hole. The chamber is 1.0 larger than the mouth (R3 section), and the check "dock retention" gives 49 / 150 mm3. **But the "fill hole the size of the mouth" is mostly covered by the pod's own flange** (SHOULD FIX 2). |
| 2 | Hinge insert holes 5.6 x 8.6 | Yes. Probed in `A_base.step` at (71.1, 32.65): the hole runs from the gasket face (z -54.69) to z -46.0, which is 8.7 deep, with solid boss below it. |
| 3 | M4 x 16 everywhere | Yes: ASSEMBLY step 12, BOM S6, `kit_refine.json` `hinge` / `fasteners`, HAND_CALCS. The check "hinge screws" gives 5.4 mm of thread. |
| 4 | Tether ligament 3.0 | Yes. `A_lid.step` has 4.0 holes at (+/-108.67, 32.12), and the check "tether" gives 3.00. e/D is 1.25 and SF is 2.7 at yield (SHOULD FIX 8). |

## Scorecard

| Line | Result | Evidence |
|---|---|---|
| **Shape strength** | **FAIL** (SHOULD FIX) | **Good:**<br>- Uniform walls (A 2.6, wings 1.6).<br>- R 3.5 outside / R 0.9 inside corners.<br>- Lid bosses, hinge blocks and shoulder pads on 45 degree gussets.<br>- Board posts flared to r 4.75 (7.1 MPa, HAND_CALCS 4).<br>- Hinge holes now take the 8.1 insert, with floor left.<br>- Lid fence locates the lid.<br>- Hand calcs for every load path, with stated assumptions; lowest wing SF 11.5.<br><br>**Not met:**<br>- Still no inside wall-to-floor fillets anywhere (SHOULD FIX 5).<br>- The lid seam has no compression stop: the sponge gasket is the only thing between lid and boss under 10 screws, and the hinge clamp stack runs through it (SHOULD FIX 3).<br>- The new fence is chamfered over its full 1.0 width, so its top 0.5 mm is under one extrusion line wide (SHOULD FIX 4). |
| **B packs** | **FAIL** (SHOULD FIX) | **Good:**<br>- Steel shoulder screws in M4 inserts carry every direction.<br>- Slot ends are the stop (check "wing home": stop 1.58, pull-off 3.8, depth 5.72 mm3).<br>- Captive M3 x 10 into an M3 insert, 5.9 mm engaged; SF 12.6 down the slide.<br>- The connector carries no load (0.20 gap).<br>- Retention of the potting plug is proven by the check.<br>- Repeat use argued in HAND_CALCS 2.<br><br>**Not met:**<br>- "Connector float" is not real. The spring half sits in a confined 0.3 mm silicone film, which is near-incompressible at that shape factor. The boss-in-recess clearance is 0.15 a side against ±0.2 of slot play in depth (SHOULD FIX 1).<br>- Magnet retention is still only the connector's own pair: 4.5 N against a 10 N wing (round-1 SHOULD FIX 3, flagged to Adi). |
| **Looks** | **PASS** | One outer radius on A and the wings; flush ports grouped per side; screws only on the tree side and mostly under the folded stand. Minor items: the fence's knife edge on the most visible seam (SHOULD FIX 4) and the small countersinks (NOTE 2). |
| **PCB fit** | **FAIL** (MUST FIX 1) | **In CAD:**<br>- The routed board of 12 Dec matches V19: outline 206.0 x 149.75; H13..H20 within 0.000 of S13..S20; 14 connectors at V19 pin 1.<br>- Checks: board drops straight in (0.0 mm3 over 10 lifts); 3.0 under-board clear; 14 plug rooms clear; 2.10 to the lid.<br><br>**Not met:**<br>- The 8 mounting holes span 197.0 x 132.75 (KiCad (24.5..221.5, 32.75..165.5)) on M3 screws in 3.4 holes, which is 0.2 radial clearance. Nothing in the docs, the slicer presets or the checks allows for the printed base shrinking. At ASA's typical 0.5 % (PETG 0.3 %) the outer posts are 0.99 (0.59) mm closer together than the board's holes, so the screws cannot all start. |
| **Build** | **FAIL** (MUST FIX 1) | **Good:**<br>- 3 screw sizes; 2 hex keys plus T20 for prep.<br>- The lid self-locates.<br>- The board fits one way only.<br>- 13 steps, about 29 min.<br>- Insert counts now add up: 32 in A and 8 in the wings and pods; BOM I1 28 M3 = 20 + 4 + 4.<br><br>**Not met:**<br>- The aluminium lid (229.3 across between the fences, measured) drops into a printed fence with 0.2 clear a side. A 0.5 % shrink takes 1.15 mm off the fence span, so the lid does not go in. The same applies to the lid's 10 holes (span 218.8) over printed inserts.<br>- Dock pod potting has an air trap under the flange (SHOULD FIX 2). |
| **CAD hygiene** | **FAIL** (SHOULD FIX) | **Good:**<br>- Every printed part is one valid solid, 0.00 mm3 dropped (checks; `dock_pod.step` re-verified valid).<br>- All interferences 0.00.<br>- Dish fit both sides, gap 0.31.<br>- STEPs exported in the dish frame.<br>- The latch plate is a separate part.<br><br>**Not met:**<br>- Rebuild is not from one layout JSON: `kit_refine.json` says so itself ("Everything not listed here is still a named constant"), `wing_mount.py` still owns `SH`, `INS`, `PAD_T`, `KW`, `DOCK_X`, `GAP` and `T`, and `layout/layout.json` is stale.<br>- The mesh print audit has never run on the A base, the part with the new fence and lugs.<br>- No fillets exist, so "fillets last" is moot. |

---

## MUST FIX

### 1. No shrink allowance where the printed A base mates with fixed-size parts (aluminium lid, PCB, Pi)
- **Parts:** A base (`A_base.step`) against `A_lid.step` (laser-cut 5052), the PCB (FR-4) and the Pi 5 stack.
- **Problem:** every fit between the printed base and a part whose size does not change is drawn at nominal, with only fractions of a millimetre of clearance. Nothing compensates for print shrink:
  - **Lid in the fence.** Measured: the lid edge is at x +/-114.65 and the fence's inner face at +/-114.85, so 0.2 a side and 0.4 in total over a 229.7 span. The same 0.2 applies at the top fence (lid edge y 38.1, fence 38.3).
  - **Lid holes over inserts.** 6 countersunk M3 at (+/-109.4, -40 / -92.5) and (+/-56.8, 32.65), and 4 M4 in 4.5 holes at x +/-71.1 / +/-88.9. A countersunk head cannot take any lateral offset.
  - **Board on its posts.** 8 x M3 in 3.4 holes (0.2 radial) over 197.0 x 132.75.
  - **Pi on its posts.** M2.5 in 2.7 holes over 58 x 49.
  - **Shrink from nominal.** ASA prints about 0.4 to 0.7 % small and PETG about 0.3 %. Bambu Studio's filament "Shrinkage" setting defaults to 100 %, and no preset or document here sets it. At 0.5 %:
    - the fence span is 1.15 mm short, so the lid interferes by 0.75 mm;
    - the outer lid holes are 0.55 mm off each;
    - the outer board posts are 0.49 mm off each against 0.2 of clearance.
  - **Why the checks pass.** The v41 dish fit was checked at 0.4 and 0.7 % shrink; none of these fits were. All 99 checks run at scale 1.000, which is why they pass.
  - **Cost of finding out late.** The A base is the 27 h / 300 g print. This is found only when the lid and board are offered up.
- **Fix:** process plus two small geometry changes, no redesign.
  1. **Make XY shrink compensation a stated, mandatory print setting.** Add it to ASSEMBLY prep and MANUFACTURING. Measure it on the actual spool with a 200 mm calibration bar, not a 20 mm cube.
  2. **Add a flat calibration-frame coupon before the base.** About 2 mm thick, 15 g, about 40 min. It carries:
     - the 8 board-post insert holes;
     - the 10 lid-boss and hinge insert holes;
     - two 30 mm fence corners, at full size and position.

     Offer the real PCB and the laser-cut lid to it (or a 1:1 paper print of the lid DXF before cutting). Start the base only when both drop on.
  3. **Open the fence gap.** Set `lid_seam.fence_gap` from 0.2 to 0.5. A 0.5 seam still reads as a deliberate shadow gap; the lid is then located within 0.5, and the holes and screws do the final alignment.
  4. **Order the lid DXF after the first base is measured** (or scale it to match). Aluminium is cheap to re-cut; a 27 h base is not.
  5. **Add a kit.py check.** Run the lid in the fence, the lid holes over the inserts and the board holes over the posts at base scale 0.997 and 1.003 (the residual error after compensation). Each must still fit: lid vs fence 0.00 mm3, and every hole axis within its radial clearance.

---

## SHOULD FIX

1. **Dock "float" is effectively zero, and the boss clearance is smaller than the slot play**
   - **Part:** `wing_mount.py` lines 146 to 169; check "dock float".
   - **Problem, float:** the check proves only geometric clearance. The 0.3 mm gap round the spring half is filled with Shore A 25 to 35 silicone over the 3.5 mm mouth (potting from YF + 0.5). A bonded, confined film has a shape factor of about (38 x 3.5) / (2 x 41.5 x 0.3) ≈ 5.3, so its stiffness under compression is tens of MPa. Pushing the spring half 0.1 mm sideways would take of the order of 1 kN. In practice the spring half is fixed.
   - **Problem, boss clearance:** the spring half's boss is 6.0 x 24.0 (`bx0 + 1 .. bx1 - 1`, `dc +/- 12`) in a 6.3 x 24.6 target recess, so 0.15 a side. The keyhole slots (5.4 on a 5.0 shank) allow +/-0.2 in depth before any print tolerance. The boss can land on the recess rim during the last 3 mm of the slide; whether it slides in depends on a lead-in on the bought target that nobody has checked.
   - **Fix:**
     - (a) Take the recess lead-in from the Mill-Max 879-20-006 drawing and add a tolerance-stack check: slot play + 0.2 print error must be no more than the boss clearance + lead-in.
     - (b) Make the float real: pot only the chamber (fill from YF + 3.5 back) and leave the mouth's 0.3 gap open, so the spring half can rock on the 11 mm silicone body behind it. Or reduce the slot play to 5.2 (+/-0.1).
     - (c) Correct the dock-pod paragraph in HAND_CALCS. It computes the silicone plug against the pod (SF > 50), but the interface that can actually let go is the spring half against the silicone. Its carrier (8.4 wide) is narrower than the mouth (8.6), so it is held only by embedment of the solder cups and leads and by adhesion. Prime the connector body as well as the ASA (P3), and state the retention from cup embedment.

2. **Dock pod fill hole is mostly covered by the pod's flange: air trap**
   - **Part:** `dock_pod.step` / `dock_pod_R.step`; `wing_mount.py` lines 140 and 150.
   - **Problem:** measured at y -95.5, the flange (x 115.8..123.3, y -96..-87) covers x 118.1..123.3 of the fill opening (x 118.1..126.7). The open fill slot is only **3.4 x 38.6**, not "the size of the mouth" (ROUND_2, ASSEMBLY P3).
   - **Effect:** poured face down, a pocket about 5.2 x 38.6 x 1.6 mm (about 320 mm3) under the flange is the highest point of the cup, and it holds air.
   - **Fix:** do one of the following, and correct ROUND_2 and P3 to say which.
     - Change P3: "pour with a syringe through the 3.4 mm slot, with the pod tilted about 45 degrees A-side down so the air under the flange runs out of the slot".
     - Or add two 1.5 mm vent holes through the flange at the ends of the trapped region, clear of the inserts at d 12 and 24.

3. **Lid seam has no compression stop**
   - **Part:** A base lid bosses and hinge blocks; `A_gasket.step`.
   - **Problem:** the lid stands on 1.0 sponge that is meant to be squeezed to 0.6, but nothing sets the 0.6. Six M3 countersunk screws and four M4 hinge screws pull the 2.0 lid down until the sponge is crushed locally, so the squeeze is uneven between screws. HAND_CALCS 3 assumes 0.6 everywhere, which this makes unreliable. The hinge clamp (leaf, spacer, lid) also sits on that sponge, and the sponge takes a compression set, so the hinge screws lose preload.
   - **Fix:** raise each of the 10 boss tops 0.6 above the gasket land (WALLTOP) as a 7 mm printed ring through a hole in the gasket. The lid then bottoms on plastic at exactly 40 % squeeze and the hinge stack is rigid. Lid height is unchanged (the lid underside is already modelled at WALLTOP + 0.6). Add a check that every lid screw axis lands on a stop.

4. **The lid fence is a knife edge**
   - **Part:** A base fence (`kit_refine.json` `lid_seam`).
   - **Problem:** measured at y -80, the fence is 0 wide at its top (z -57.25), 0.25 at 0.25 down, 0.45 at 0.5 down and 0.95 at 1.1 down. The 45 degree chamfer runs across the whole 1.0 fence width. The top 0.5 mm is narrower than one 0.42 line, so it prints ragged or not at all, and chips on the most visible seam of the product.
   - **Fix:** chamfer 0.5 x 45 degrees, leaving a 0.5 flat. The fence stays 2.0 tall.

5. **Still no inside fillets** (carried over from review 1, SHOULD FIX 4)
   - **Problem:** no inside wall-to-floor fillets at the hinge boss blocks, the shoulder-screw pads, the lock lug's root on the pad, or the wing's keyhole block. These carry the stand and wing loads.
   - **Fix:** add R 1.0 (or 1 x 45 degree) wherever there is 1.5 mm or more of clearance, as the last operation.

6. **Stale statements in the docs and code** (cheap)
   - HAND_CALCS 2 still says the lock screw is "at hand torque (0.5 N m)" (now 0.2) and that the shoulder screws are "fitted once with medium thread locker" (now plastic-safe).
   - The `wing_mount.py` docstring says the lock is an "M3 x 12" (it is M3 x 10).
   - The check "wing hold ... no screw to fit" describes the removed catch.
   - **Fix:** correct all four.

7. **Lock-screw preload is a large share of the insert's rating**
   - **Problem:** 0.2 N m gives about 330 N of sustained tension on an M3 insert rated 500 N in ASA in a 55 C box (SF 1.5). For the PETG fit test, 55 C is close to PETG's 65 C HDT. "Finger-tight on the short arm" is not repeatable either. The screw needs almost no preload: the slot ends carry the load.
   - **Fix:** "turn in until the head touches, then 1/8 turn", which is about 0.05 to 0.1 N m and under 170 N.

8. **Tether ear still below SF 3**
   - **Problem:** e/D is 1.25 (hole 4.0, centre 5.0 from the tip) and the SF is 2.7 at yield against 500 N (HAND_CALCS round 2). This is the part that catches the kit if it falls from the tree.
   - **Fix:** take review 1's option B. Extend each 5 mm 6061 hinge spacer 10 mm outboard with a 5.5 hole 5.5 from its edge (several kN), and keep the lid ears as a backup.

9. **Single source of truth and the A-base print audit** (carried over)
   - **Problem:** `SH`, `INS`, `PAD_T`, `KW`, `DOCK_X`, `GAP` and `T` are still constants in `wing_mount.py`, and `layout/layout.json` is stale. The mesh print audit has never run on the A base, the part with the new fence, lugs and flared posts.
   - **Fix:** move those constants into `kit_refine.json`. Run the audit on a decimated mesh, or on the base cut in two at y -80, one process at a time.

10. **Shoulder screw is still assumed** (carried over)
    - **Problem:** the CAD uses 5 x 6 shoulder, M4 x 6.5, head 8 x 3.5. These look like ISO 7379 d1 = 5 values, but the thread length and the head height both drive the 1.1 mm skin inside A and the 1.5 mm head-pocket wall.
    - **Fix:** confirm against the supplier's drawing before printing the wings.

## NOTE

1. **R1 lock view misses the screw.** The section is at x 117.55, but the lock screw axis is at AW + 4.5 = 120.3. The view shows only the edge of the head bore, not the screw in the insert its title describes. Cut at x 120.3.
2. **Lid countersinks** are still 6.6 dia x 1.6 deep (`A_lid.step`). ISO 10642 M3 heads stand about 0.2 proud; a 6.9 x 90 degree countersink makes them flush.
3. **Gasket land is 1.4 mm wide** (wall 2.6 - fence 1.0 - gap 0.2; R2 view). A die-cut sponge frame 1.4 wide and 229 long is floppy to place. Add two tabs that key into the fence corners, or use a slightly wider land once the fence gap opens (MUST FIX 1).
4. **Shoulder-pad insert holes** are 7.0 deep with 1.1 mm of skin to A's interior. Set these inserts slowly so the skin does not bulge; any bulge is inside A.
5. **HAND_CALCS 1, "away from A".** It uses a full-circle shear-out (pi x 8 x 5.5). The real perimeter is the head circle minus the 5.4 slot opening (about 19.7 mm), and the head bears on about 17 mm2 a side of the slot. The SF is still above 20; correct the arithmetic.
6. **Dock harness.** BOM lists 2-circuit Mini-Fit housings for the docks while the pod has 6 pins (2+ / 2- / NTC pair). Confirm in the board's HARNESS.md that the paired power pins are joined inside the potting.
7. **Lid-boss M3 holes** leave a 0.4 floor (carried over; ASSEMBLY P1 already warns).
