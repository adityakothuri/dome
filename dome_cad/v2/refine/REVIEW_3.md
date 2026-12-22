# Review 3: Dome v2 kit, variant V (round 3 state, 13 Dec 2026)

Reviewer: independent mechanical / industrial design review per `REVIEW_BRIEF.md`. No build was run. Evidence comes from:
- Round-3 docs: `ROUND_3.md`, `ASSEMBLY.md`, `HAND_CALCS.md`, `BOM.md`, `PCB_ISSUES.md`, and `MANUFACTURING.md`.
- `v2/layout/kit_refine.json`, `v2/scripts/wing_mount.py`, `v2/scripts/refine_coupons.py` and `v2/scripts/kit.py`.
- `v2/state/kitV_checks.json` (101 / 101 pass), `v2/state/coupons.json` and the views `refine/views/r3_*`.
- STEPs opened one at a time with CadQuery and probed by point classification: `dock_pod.step`, `A_gasket.step`, `A_base.step`, with the fence, stops and boss holes of `A_base.step` probed directly, plus bounding boxes of `A_lid`, `ref_A0/A1_lfh_pack`, `ref_battery_pads`, `ref_board`, `ref_hinge_spacer_L`, `ref_hinge_fixed_L` and `ref_L_lock_screw`.

How to read the scorecard: a line passes only if every item in it is met. The worst finding behind a failed line is named in the line.

## Review 2 MUST FIX: closure verified

| # | Claim | Verified |
|---|---|---|
| 1 | Shrink allowance where the printed base meets the lid, board and Pi | **Yes, as process plus geometry:**<br>- `lid_seam.fence_gap` is 0.5. In the R2 view the lid edge is at x 114.3 and the fence's inner face at 114.8.<br>- ASSEMBLY P0 makes XY compensation mandatory, measured on a 200 mm bar.<br>- Two coupons are cut from the built base (`refine_coupons.py`); both are valid single solids (`coupons.json`).<br>- The check "scale" reports the tolerance of each fit: 0.43 / 0.14 / 0.16 / 0.26 %.<br><br>**Side effect:** opening the gap took the gasket land from 1.4 to 1.15 mm. See MUST FIX 1. |

Round-3 SHOULD FIX items verified:
- **Vents:** present, but one is 0.25 mm from an insert hole (MUST FIX 2).
- **Compression stops:** present on all 10 bosses. The gasket holes round them are too tight (part of MUST FIX 1).
- **Fence:** now has a 0.5 flat top (R2 view, 114.8..115.3).
- **Countersinks:** 6.9 x 1.75.
- **Lock preload text:** corrected.

## Scorecard

| Line | Result | Evidence |
|---|---|---|
| **Shape strength** | **FAIL** (SHOULD FIX) | **Good:**<br>- Walls are uniform: A 2.6, wings 1.6.<br>- Corners are R 3.5 outside and R 0.9 inside.<br>- Gussets carry the lid bosses, hinge blocks and shoulder pads.<br>- Board posts are flared (7.1 MPa at 4 g).<br>- Compression stops give the lid seam a rigid stack.<br>- The fence now has a printable 0.5 flat.<br>- Hand calcs cover every mechanical load (lowest wing SF 11.5).<br><br>**Not met:**<br>- Still no inside wall-to-floor fillets (carried over, SHOULD FIX 6).<br>- No thermal case anywhere. The aluminium lid and the FR-4 board are both clamped rigidly to ASA, and that mismatch alone uses more than the fits' whole remaining budget at 55 C (SHOULD FIX 1). |
| **B packs** | **FAIL** (MUST FIX 2) | **Good:**<br>- Steel shoulder screws in M4 inserts.<br>- The slot ends are the stop (check "wing home").<br>- A captive M3 x 10 into a brass insert, 5.9 mm engaged; SF 12.6 down the slide.<br>- The connector carries no load (0.20 gap).<br>- The silicone chamber gives real float (mouth gap left open, P3 shims).<br>- Magnets are polarised N/S.<br>- 500-cycle argument in HAND_CALCS 2.<br><br>**Not met:**<br>- The dock pod's new air vent at d 9 runs 0.25 mm from the M3 insert hole at d 12. It cannot print as a wall, and silicone will run into the insert (MUST FIX 2).<br>- The wing's 816 g pack is loose in its case: 0.75 mm a side, nothing holds it (SHOULD FIX 2).<br>- Retention by magnets is still only the connector's own pair (NOTE 1). |
| **Looks** | **PASS** | One outer radius family (R 3.5, 0.5 back chamfer on A and the wings). The stepped seam hides the lid's cut edge. Ports are flush and grouped per side. Screws are only on the tree side, mostly under the folded stand. |
| **PCB fit** | **PASS** (with SHOULD FIX 1) | **Board:**<br>- Routed board matches V19: outline 206.0 x 149.75, H13..H20 within 0.000, 14 connectors at pin 1.<br>- Board bbox in `ref_board.step`: x +/-103.0, y -114.5..35.25.<br><br>**Checks:**<br>- Drops in straight (0.0 mm3 over 10 lifts).<br>- 3.0 clear under the board.<br>- 14 plug rooms clear.<br>- 2.10 to the lid.<br>- Brass standoffs flush.<br>- Post tops 7.0 within the 7.0 keep-out.<br><br>**Shrink:** the check "scale" covers it, with the board-post coupon tried before the base.<br><br>**Open:** thermal mismatch on the posts (SHOULD FIX 1). |
| **Build** | **FAIL** (MUST FIX 1) | **Good:**<br>- 3 screw sizes and 2 hex keys.<br>- The lid and the board self-locate.<br>- Coupons come before the 27 h print.<br>- 13 steps, about 29 min.<br>- Insert count 32 + 8 matches BOM I1..I3.<br><br>**Not met:**<br>- The A gasket as drawn is a 1.15 mm wide sponge frame, 231 mm square. It cannot be die-cut and handled as one piece. The lid may cover only 0.65 mm of it, and its stop holes are 0.075 mm radial (MUST FIX 1).<br>- The right dock pod has no print STL (SHOULD FIX 4).<br>- `MANUFACTURING.md` still describes the removed catch (SHOULD FIX 5). |
| **CAD hygiene** | **FAIL** (SHOULD FIX) | **Good:**<br>- Every part is one valid solid (checks; `dock_pod.step` re-verified valid, 5203 mm3).<br>- All interferences are 0.00.<br>- Dish gap 0.31 both sides.<br>- STEPs are in the dish frame.<br>- The latch plate is separate.<br>- Coupons come from the built base.<br><br>**Not met:**<br>- The A-side constants are still in `kit.py`, not the JSON (carried over).<br>- The A-base mesh print audit has never run.<br>- A stale `A_base_placed.stl` (6 Dec) sits in the print folder beside the new `A_base.stl`.<br>- No check covers the ligament between holes, so the 0.25 mm vent wall passed.<br>- No fillets exist, so "fillets last" is moot (SHOULD FIX 7). |

---

## MUST FIX

### 1. A gasket: 1.15 mm wide sponge on a 1.6 mm land, not located, and stop holes with no clearance
- **Parts:** `A_gasket.step`, A base wall top and fence (`kit_refine.json` `lid_seam`), `A_lid.step`.
- **Problem:** measured in `A_gasket.step` (section at mid-thickness, z -54.99).
  - **Strip width.** On both side walls (y -20, -60, -150) the strip runs x 113.2..114.35, which is **1.15 mm wide**. The top edge (x 0, x 30) runs y 36.65..37.8, also 1.15 mm. Only the bottom edge is 2.2 wide (y -192.05..-189.85).
  - **Where it sits.** The land under it is the wall top between the inner face (113.2) and the fence (114.8), 1.6 wide. The gasket's outer edge is cut to the lid's edge (114.35), so nothing locates the gasket on the land.
  - **Seal width.** The lid can shift 0.5 a side in the fence. Shifted away from a wall, it covers only **0.65 mm** of a 1.0 mm thick sponge on that side. A sponge strip about as wide as it is thick rolls over under the lid instead of compressing.
  - **Manufacture.** Die-cut closed-cell sponge needs a web of roughly 1.5 to 2 x its thickness to survive cutting and handling. A 1.15 mm web, 230 mm long on three sides, tears or stretches when it is peeled and laid. Review 2 had already called 1.4 "floppy" (NOTE 3); round 3's gap change made it 1.15.
  - **Stop holes.** The holes round the 10 compression stops are 7.15 across over 7.0 stops (x 105.85..113.0 at y -40 and -92.5), so **0.075 mm radial**. Die-cut tolerance is about +/-0.2. Sponge will lie on some stops, and the lid then does not bottom on plastic there, which defeats round 3's stop fix.
  - **Consequence.** This is the only rain seal on the box (IP67 target, rainforest). As drawn, it cannot be made or fitted reliably.
- **Fix:** geometry plus a gasket spec change. Size and look are unchanged.
  1. **Widen the land inward with a corbel at the wall top.** Add a ledge on the inner face of the top wall and both side walls, ending in a 45 degree underside so it prints without support (the base prints dish side down, so the wall top is printed last).
     - Where clear (y > -115, beside the board): 2.0 mm inward, to x +/-111.2 and y 34.5. The board edge is at x +/-103.0, more than 8 mm away.
     - Beside the packs (y < -117): 1.0 mm inward, to x +/-112.2. The packs reach x +/-110.9 (`ref_A0_lfh_pack`), and their tops are at z -53.79, only 0.9 below the gasket face. Keep 0.3 to the TEDx worst-case pack and confirm with the existing pack check.
     - The land becomes 3.6 / 2.6 wide.
  2. **Re-cut the gasket.** Inner edge 0.3 inside the new land edge, outer edge 0.3 inside the lid edge. That gives a 2.8 / 1.8 wide strip: the lid covers at least 2.3 / 1.3 at full shift, and the web is die-cuttable.
  3. **Specify the gasket PSA-backed and laid on the lid, not the base.** It is cut to the lid's outline minus 0.3, so it moves with the lid and the 0.5 fence shift cannot uncover it. Add this to BOM ("closed-cell silicone sponge 1.0, one side PSA") and to ASSEMBLY P5 (lid kit).
  4. **Gasket holes at the stops:** 8.0 across over the 7.0 stops (0.5 radial).
  5. **Add a check:** at every lid shift of +/-0.5 in x and y, the minimum lid-over-gasket overlap is 1.2 mm or more, and no gasket area lies on a stop.

### 2. Dock pod: air vent at d 9 breaks into the M3 insert hole at d 12 (0.25 mm wall)
- **Parts:** `dock_pod.step` and `dock_pod_R.step`. The source is `kit_refine.json` `dock.vents.at_d` [9.0, 44.0] against `wing_mount.py` line 138, where the flange screws are at d 12 and 24.
- **Problem:** measured in `dock_pod.step` along d at x 121.5, y -91.5:
  - solid to d 8.25, then the vent (d 8.25..9.75);
  - **solid only from d 9.75 to 10.0**;
  - then the insert hole (r 2.0 round d 12, running x 115.7..122.0, so it spans the vent's x of 121.5).

  The ligament between the vent and the insert hole is **0.25 mm**. Consequences:
  - It prints as a gap: one 0.42 line cannot fit in it.
  - Pressing the knurled insert in (it melts outward about 0.3 to 0.5) breaks into the vent.
  - At P3 the poured silicone, which must "show at both vents", flows through that vent into the insert's thread. The insert sits on the A-side face, so that pod's lower M3 x 8 screw then has no clean thread to start in.
  - The same holds in the mirrored right pod.
- **Fix:** move the vent to **d 18**, between the two inserts. That leaves 3.25 mm to each insert hole, it is still inside the chamber (d 6.2..46.8), and it is still under the flange's trapped corner (x 121.5). With P3's 30 degree tilt, air from the d 6..17 corner reaches it. The alternative is d 7.0, which leaves 2.25 to the insert and 1.35 to the flange's d 4.7 edge.
  - Set `dock.vents.at_d` to [18.0, 44.0].
  - Add a build check: in every printed part, the minimum ligament between any two holes, and between a hole and an outer face, is 1.2 mm or more. That check would have caught this.

---

## SHOULD FIX

1. **Thermal mismatch is not in any check or calc, and it is larger than the fits' remaining budget**
   - **Parts:** A lid (5052, alpha 23e-6/K) on 10 countersunk / clamped screws; board (FR-4, about 15e-6 in plane) on 8 posts; ASA base (about 80 to 95e-6/K).
   - **Lid:** from 20 C at assembly to 55 C inside the box, the ASA screw pattern grows about (85 - 23) x 35 x 1e-6 = **0.22 %**, against the lid. Over the 218.8 span that is 0.24 mm, so 0.12 a side.
     - The check "scale" allows the lid holes 0.14 % in total, and round 3 already spends 0.1 % of that on the print residual.
     - Countersunk heads cannot slip, so the outer four screws and their bosses take it every day.
   - **Board:** 0.25 % over 197 means about 0.25 mm between the outer posts. Clamped, a 30 mm post of r 4.75 (I 400 mm4, E about 1.6 GPa at 55 C) sees about 6 to 11 MPa across layers at its root, depending on end fixity. Against 20 MPa that is a daily fatigue cycle at SF 2 to 3, not the static SF 2.8 in HAND_CALCS 4.
   - **Fix:**
     - (a) Add a thermal line to HAND_CALCS and to the check "scale" (print residual + 0.22 % at 55 C).
     - (b) Lid: keep countersunk screws only on the top pair (+/-56.8, 32.65) as the datum. On the four side screws (+/-109.4), open the lid holes to 3.8 and keep the heads flush with a 7.6 countersink, so the head can float 0.2. Or use ISO 7380 button heads with an A4 washer there.
     - (c) Board: torque the board screws "head touches + 1/8 turn" so the board can slip in its 0.2 radial clearance instead of bending the posts. Name S20 / S13 (brass) as the datum.

2. **Wing pack is loose in the wing**
   - **Part:** wing base / lid. The pack is product 266, 140 x 56 x 65, 816 g (`kit.py` line 105).
   - **Problem:** 0.75 mm clearance on every face (the pack check runs 1.5 mm oversize). Nothing holds the pack: ASSEMBLY P4 says only "pack in", and the BOM has foam pads only for A.
     - At 4 g the brick hammers the 1.6 mm wing walls, the lid (2 x M3 + MS bead) and the soldered fuse and NTC on its lead end.
     - Every slide on and off rattles it.
   - **Fix:** two 2.0 mm closed-cell silicone foam pads, 40 x 40, on the wing lid's inside face over the pack, squeezed to about 1.25 (pack side 0.75 gap + 0.5 squeeze). Add one 1.5 mm pad on the pack's outer face. Add both to BOM and P4, and add a check that the worst-case pack still closes the lid with the pads at 60 % or less squeeze.

3. **A pack hold-down pads have zero preload at the nominal pack**
   - **Part:** `ref_battery_pads.step` (z -55.29..-53.79, 1.5 thick) over `ref_A0/A1_lfh_pack` (top at z -53.79).
   - **Problem:** the 1.5 mm pads exactly fill the 1.5 gap to the nominal pack, so they are not squeezed. Only a worst-case 39.6 mm pack squeezes them (0.6). A pack 0.3 short, or the pad's compression set, leaves the packs free under the 4 g case in HAND_CALCS 6. The lid now bottoms on rigid stops, so it can no longer be pushed off by these pads (critic S1 no longer applies).
   - **Fix:** use 2.5 mm soft pads. That is 1.0 squeeze at nominal and 1.6 (64 %) at worst case; at about 50 kPa x 576 mm2 x 4, roughly 120 N, it is far below the lid screws' capacity. Update BOM and HAND_CALCS 6.

4. **Right dock pod has no print STL**
   - **Problem:** `kit.py` line 1298 says "two off: the right one is the mirror (print it mirrored)", but that appears only in a code comment. `out/print_kitV/` holds only `dock_pod.stl`.
   - The pod is not symmetric in d (inserts at d 12 / 24, vents at 9 / 44), so a second copy of the left pod cannot be turned to fit the right wall's holes.
   - **Fix:** export `dock_pod_R.stl`, and add both pods to the print list and to ASSEMBLY step 3 ("L pod on the +x wall").

5. **`MANUFACTURING.md` contradicts the current kit**
   - **Problem:** it still describes the 6 Dec state:
     - "no screw to fit" and "the catch clicks";
     - catch printing (line 18) and catch assembly (lines 91 and 92);
     - a 5.5 mm tether hole (now 4.0);
     - a "1 mm x 45 degree chamfer on the back edge" of the lid (now 0.5);
     - a 0.6 gasket on the "wall top and boss tops" (now stops through gasket holes);
     - no fence, no coupons and no shrink compensation.

     It is the file a print or sheet-metal shop would be sent.
   - **Fix:** rewrite it from ROUND_3 / ASSEMBLY, or replace it with a pointer to `refine/`. Keep the lid row: laser cut, 1 x 45 bottom-edge chamfer (a secondary mill op: say so to the shop), 6.9 x 90 countersinks, anodise.

6. **Inside fillets** (carried over from reviews 1 and 2): hinge-block roots, the shoulder-pad sides and the lug-to-wall junction (8 x 11 shear root, HAND_CALCS 1). Add R 1.0 where there is 1.5 mm or more of clearance. Packs and pockets are excluded.

7. **Single source of truth and the A-base mesh audit** (carried over)
   - The A constants are still in `kit.py`.
   - The A-base print audit has never run. Cut the mesh at y -80 and audit each half in its own process.
   - Delete `out/print_kitV/A_base_placed.stl` (6 Dec): it sits beside the current `A_base.stl` and is the old base.

8. **Lid-ring coupon will not hold its shape**
   - **Part:** `coupon_lid_ring` (249.6 x 233.4 x 9.8, 28.3 cm3; `refine_coupons.py` cuts the base at d 41).
   - **Problem:** a free 2.6 mm ring this size bows by several tenths once it is off the bed, because nothing ties it. The real base is held square by its floor. A bowed ring gives a false pass (it conforms to the lid) or a false fail, which defeats the coupon's purpose.
   - **Fix:** add two 4 x 1.6 diagonal ties at the bed face, as the board-post coupon has. Also measure the coupon's diagonals before trying the lid.

9. **Coupon inserts are not in P0 or the BOM.** For "all 10 screws must start" the coupon needs inserts set in it: 6 M3, 4 M4 and 6 more M3 in the post coupon. Add 12 M3 x 5.7 and 4 M4 x 8.1 to BOM I1 / I2 as "coupons", and say "set inserts first" in P0.

10. **Hinge spacer sits on the fence**
    - **Parts:** `ref_hinge_spacer_L/R` (y 18.65..38.65, underside z -57.29), the lid's top edge (y 37.8) and the fence. Measured in `A_base.step` at x 0 and x 80: the fence runs y 38.25..39.3, with its flat top at y 38.25..38.8 and z -57.29, flush with the lid top.
    - **Problem:** the spacer runs 0.85 mm past the lid's edge. Its underside rests on the fence's flat over y 38.25..38.65. A fence printed 0.1 high props the spacer on a printed sliver 6 mm from the M4 axis, and the clamp then bends the spacer or crushes the fence edge.
    - **Fix:** cut the spacers 1.2 shorter (y 18.65..37.45) so they bear only on the lid. They are cut parts, so this is free.

11. **Shoulder screw still ASSUMED** (carried over). Confirm the ISO 7379 d1 5 / M4 thread length and head height against the supplier drawing before the wings are printed: they set the 1.1 mm skin and the 1.5 mm head-pocket wall.

## NOTE

1. **Magnets.** Retention is still only Maxnetic's N/S pair (4.5 N minimum), against the brief's "magnets + screws". Mechanically it is not needed: the screw and slots carry everything at SF 11.5 or more. Keep it flagged to Adi as a stated deviation, not a defect.
2. **Lock screw thread phase.** The captive collar's formed thread and the lug's insert are both on the screw. Their phase can hold the wing up to one pitch (0.5 mm) short of its slot ends, which opens the dock gap from 0.2 to 0.7. The pins are then at 1.22 mm of travel, still above the 1.14 mid stroke (PARTS.md lines 46 and 47), so they still work. If the dock gap is ever tightened, open the collar to 2.7 so it grips without fully forming a thread.
3. **Lid countersink** 6.9 x 1.75 in 2.0 sheet leaves a 0.25 mm straight land (87 % of thickness). It is fine at the 19 N per screw seal load, but tell the shop not to exceed 1.8 depth.
4. **Coupon height.** The 9.8 mm ring does not capture the extra pull-in of a 50 mm tall wall's top. If the lid is tight in the base but fine in the coupon, raise the compensation for the next print rather than re-cutting the lid.
5. **BOM title** still says "refinement round 1".
6. **Lid-boss insert floors.** Probed at (109.4, -40): the insert hole runs from the stop top (z -55.28) to z -49.18 (6.1 deep), with 5.6 mm of solid boss below it. ASSEMBLY P1's "only 0.4 mm of floor" warning is out of date there; check the other bosses and correct P1. The M3 x 8 countersunk tip ends 0.11 mm short of the hole bottom, which is tight: do not go longer than M3 x 8.
