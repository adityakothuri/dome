# Review 4: Dome v2 kit, variant V (round 4 state, 13 Dec 2026)

Reviewer: independent mechanical / industrial design review per `REVIEW_BRIEF.md`. No build was run.

Evidence:
- Docs: `ROUND_4.md`, `ASSEMBLY.md`, `BOM.md`, `HAND_CALCS.md`, `PCB_ISSUES.md`, `REVIEW_3.md`.
- Source: `v2/layout/kit_refine.json`, `v2/scripts/kit.py` (STAND at line 131, stand build at lines 795 to 830), `v2/scripts/wing_mount.py` (lines 54 to 130).
- Results: `v2/state/kitV_checks.json` (103 / 103), `v2/state/print_audit.json`, `v2/state/coupons.json`.
- Views: `refine/views/r4_*`.
- STEPs, opened one at a time with CadQuery:
  - `A_gasket.step`: thin section at mid-thickness, every boundary wire listed.
  - `A_base.step`: point classification at the side, top and facet seams, at the stops and the hinge insert holes. It is valid, one solid.
- Catalogue check, shoulder screw: McMaster-Carr metric shoulder screws, and Elesa / Ganter ISO 7379 5-M4. Links at the end.

## Review 3 MUST FIX: closure verified

| # | Claim | Verified |
|---|---|---|
| 1 | Gasket: a 1.6 band stuck to the lid, a 1.0 ledge, 7.6 holes at the stops | **Yes.**<br>- `A_gasket.step`: outer edge = the lid's edge (x 114.3, y 37.75, y -192.05). Inner edge 112.7 / 36.15 / -190.45, so the band is 1.6 wide.<br>- `A_base.step` at y -60, z -54.5: land x 112.4..115.8 at the wall top (ledge included), fence from 114.85.<br>- With the lid moved 0.5 either way, the band stays on land at the side walls. The check "gasket" gives 97.2 % or more.<br>- Residuals are below: the stop notches leave a 1.1 mm band, and the facets have no fence (SHOULD FIX 2 and 3). |
| 2 | Pod vent moved off the insert | **Yes.** `dock.vents.at_d` is [18, 44]. The check "dock pod" gives 3.25 mm to the insert holes. |

The round 4 SHOULD FIX items were also verified:
- Hinge spacer ends 0.4 short of the lid edge (`kit.py` line 820).
- `dock_pod_R.stl` exists, and `A_base_placed.stl` is gone.
- The coupon ring has its ties (32.7 cm3).
- Heat and pad calcs are added to HAND_CALCS.
- `MANUFACTURING.md` now points to `refine/`.

## Scorecard

| Line | Result | Evidence |
|---|---|---|
| **Shape strength** | **PASS** (SHOULD FIX 6) | **Good:**<br>- Walls are uniform: A 2.6, wings 1.6.<br>- One radius family: R 3.5 outside and R 0.9 inside, with a 0.5 back chamfer.<br>- Gussets carry every boss block and pad.<br>- Board posts are flared (7.1 MPa at 4 g).<br>- Compression stops give a rigid lid stack.<br>- The heat case is calculated (lid SF 4, board slips first).<br>- Print orientation and loads are in the layer plane at every joint (HAND_CALCS 1).<br><br>**Open:** inside fillets are still skipped (carried over, not a failure risk at the computed SFs). |
| **B packs** | **FAIL** (MUST FIX 1) | **Good:**<br>- Steel shanks are on the slot ends.<br>- The captive M3 into a brass insert gives SF 12.6.<br>- The connector carries no load (0.20 gap).<br>- Float is 0.3 in silicone.<br>- Retention SF is over 40.<br>- The magnets are polarised.<br>- Wing pads are added.<br><br>**Not met:** the shoulder screw the whole mount is built round does not match the catalogue part. A real 5 / M4 shoulder screw has a 9 mm head (the keyhole passes 8.6), a 4 mm head height (the pocket allows 3.8), and 8 mm of thread (the insert hole is 7.0 deep, and 1.1 mm of skin is left to A's sealed interior). As drawn, a bought screw does not let the wing go on. |
| **Looks** | **PASS** | - Continuous R 3.5 silhouette.<br>- The stepped seam hides the lid edge on three sides.<br>- Ports are flush and grouped per side.<br>- Screws are only on the tree face, mostly under the stand.<br>- Minor: at the two top facets the gasket edge is flush with the outer face and on show (SHOULD FIX 3). |
| **PCB fit** | **PASS** | - The routed board matches V19: outline 206.0 x 149.75, H13..H20 within 0.000, 14 connectors at pin 1.<br>- Drops in straight (0.0 mm3 at 10 lifts).<br>- 3.0 under, 2.10 to the lid.<br>- 14 plug rooms clear.<br>- Post tops 7.0 within the KO 7.0.<br>- Scale and heat are covered (check "scale", HAND_CALCS round 4).<br>- The six new SOD-323 / 0603 parts are under 1.2 mm (PCB_ISSUES 1). |
| **Build** | **PASS** (SHOULD FIX 1, 4) | **Good:**<br>- 13 steps, about 29 min.<br>- 3 screw sizes and 2 hex keys.<br>- The lid, board and latch plate self-locate.<br>- Pods are marked L / R.<br>- Coupons come first, with inserts.<br>- Insert counts match the BOM (A 32, wings and pods 8).<br><br>**Open:**<br>- The gasket's position on the lid is set by hand against a cut edge, with only 0.3 radial at the stops.<br>- Insert bulge on the 0.6 stops. |
| **CAD hygiene** | **FAIL** (SHOULD FIX 5) | **Good:**<br>- Every part is one valid solid (`A_base.step` re-verified).<br>- All interferences are 0.00.<br>- Dish gap 0.31.<br>- STEPs are in the dish frame.<br>- The latch plate is separate.<br><br>**Not met:**<br>- The A constants are still in `kit.py`.<br>- `print_audit.json` holds an **A_base** entry from an older geometry: 274.5 cm3 and 242.6 wide, against 280.0 and 249.6 now. Its "thinnest 0.48 mm" and "bed 145 mm2" figures are reported as if current.<br>- The reference model of the shoulder screw is not a real part (MUST FIX 1). |

---

## MUST FIX

### 1. Wing mount: the ASSUMED shoulder screw does not match the catalogue 5 / M4 part. A bought screw stops the wing going on and bottoms in its hole
- **Parts:** A base side pads and insert holes, wing and side-cover keyholes and head pockets.
- **Source:** `kit_refine.json` `wing_mount.SH`: `head_r` 4.0, `head_h` 3.5, `thr_l` 6.5. `INS.depth` 7.0, `PAD_T` 5.5. `wing_mount.py` lines 71 to 91.
- **Problem:** two catalogues agree on the part.
  - ISO 7379 itself starts at a 6.5 mm shoulder. The 5 / M4 size is a catalogue extension.
  - McMaster-Carr and Elesa / Ganter (ISO 7379-5-M4) both list head diameter **9**, head height **4**, thread length **8**, and a 2.5 hex.
  - Against the CAD:
    - **Head 9.0 vs keyhole big hole 8.6** (`head_r + 0.3`, line 90). The head cannot enter the keyhole, so the wing (and the side cover) cannot be fitted at all.
    - **Head height 4.0 vs pocket.** The head pocket's outer face `hp1 = hx1 + 0.3` leaves 0.3 over a 3.5 head. A 4.0 head runs 0.2 into the pocket wall, which is only 1.5 thick to the pack cavity.
    - **Thread 8.0 vs a 7.0 deep insert hole.** The screw bottoms 1.0 mm before its shoulder seats on the pad. The shoulder then stands 1.0 proud, so the keyhole wall (0.2 short of the shoulder, line 61) is clamped and the wing cannot slide.
    - **Forcing it.** If the screw is forced, its tip is 0.1 from breaking through the 1.1 mm skin (pad 5.5 + wall 2.6 = 8.1) into A's sealed interior.
  - BOM S7 and the JSON have said "ASSUMED" for four rounds, and the wings must not be printed on it.
- **Fix:** small, local and parametric. No redesign, and the kit gets 2 mm wider at most.
  1. **Pick the real part.** For example, McMaster 5 mm x 6 mm shoulder, M4 x 0.7, A4 / 316 if available, else 18-8. Put its drawing values in `wing_mount.SH`: `head_r` 4.5, `head_h` 4.0, `thr_l` 8.0. Drop "ASSUMED".
  2. **Insert hole.** Make `INS.depth` 8.6 so the thread clears with 0.6. Set `PAD_T` to 6.5 (pad 1.0 further out) so the skin to A's interior stays 1.1. This also pushes the wing 1.0 out per side.
     - Alternative, if the width must not change: keep `PAD_T` and order a 5 x 6 / M4 with a short (6 mm) thread, or have the 8 mm thread cut to 6.5. Do not leave it as a field operation.
  3. **Wing side.** These follow from `SH` after a rebuild. Confirm:
     - big hole r 4.8;
     - head pocket ±4.8;
     - `hp1` = head face + 0.3;
     - the pocket wall to the pack cavity still 1.2 or more (`wing_mount.py` line 73).
  4. **Checks.** Re-run the existing "wing home", "wing: goes on" and "wing pack ... clear" checks, and the same for the side cover. Add a check that the shoulder seats (thread tip 0.5 or more short of the hole floor).

No other MUST FIX. Review 3's two MUST FIX items are closed in the CAD.

---

## SHOULD FIX

1. **Heat-set insert bulge on the 0.6 mm compression stops**
   - **Parts:** A base lid and hinge bosses.
   - **Measured:** at (109.4, -40) the insert hole starts at the stop top (z -55.29), and the stop wall round the 4.0 hole is 1.5 at r 3.5.
   - **Problem:** a knurled insert pressed flush pushes up a ring of melt, typically 0.1 to 0.3 mm. The lid then bottoms on the bulge, not the stop. Only 0.4 of squeeze exists (1.0 to 0.6), so a 0.2 bulge halves it to 20 %, under the 25 to 30 % a closed-cell sponge seal needs.
   - **Fix:** add a 0.4 x 45 degree chamfer, or a 4.6 x 0.3 counterbore, at each insert hole mouth in the stop. Set the inserts 0.1 below the stop top. Add "file or scrape the stop flat after setting; check with a straightedge" to ASSEMBLY P1.

2. **Gasket stop notches and how the gasket is placed**
   - **Parts:** `A_gasket.step` and the lid.
   - **Notch depth:** the stops (r 3.5 at x ±109.4) reach x 112.9 and the band starts at 112.7, so they overlap it by only 0.2. The 7.6 notch cuts the band to **1.1 mm** for 3.8 mm at each side stop (y -41.9..-38.1 and -94.4..-90.6). At the top stops it is 1.3 mm.
   - **Placement:** ASSEMBLY P5 places a 1.6 x 230 mm adhesive band by hand "edge flush with the lid's edge". That is about ±0.3 at best, which equals the whole 0.3 radial clearance at the notches.
   - **Fix:**
     - Order the gasket kiss-cut on its liner as one piece, with two registration holes matching two lid screw holes (for example the ±56.8 top pair). Apply it with two 3 mm pins through lid and liner.
     - Optionally, take the stops to r 3.2 where they face the wall. They then end at 112.6, clear of the band with no notch, and keep 4 MPa or less under the lid at the 115 N pad load.

3. **No fence at the two top facets: the gasket edge is on show and the seal there drops to 1.1 mm**
   - **Measured** in `A_base.step`, perpendicular to the facet at (106.55, 30): wall-top land 3.4 wide, nothing above it. The fence ends at y 20.75 (probe at x 115.3).
   - **Problem:** the lid ear's edge, and the gasket's outer edge with it, is flush with A's outer facet face. Moved 0.5 outward, 0.5 of sponge hangs outside the box: visible, in UV, and with 1.1 of seal left. The 2.8 % "off land" in the check "gasket" is mostly here.
   - **Fix:** cut the gasket's outer edge 0.5 inside the lid edge along the two facets only (the band there is 1.1 wide but always on land, and hidden). Or run the 1.0 fence round the facets outside the ear, if the ear's tether hole keeps its 3.0 ligament.

4. **Wing pad load on the 1.6 mm wing lid is not stated, and the pads are not drawn**
   - **Problem:** 2 x 40 x 40 pads at 50 % squeeze. Soft silicone foam at 50 % is about 50 to 100 kPa, so 160 to 320 N on a printed 1.6 mm lid held by 2 x M3 and an MS bead.
     - Plate estimate (73 x 147, ASA at 55 C, E about 1.6 GPa, edges bonded): about 0.15 mm bow, and 0.6 mm if the bead lets go.
     - Under creep, the squeeze relaxes.
     - No check models the pads.
   - **Fix:** name an extra-soft grade (for example Rogers BISCO HT-870, about 15 to 35 kPa at 25 %). Add the force line to HAND_CALCS round 4. Draw the pads as `ref_*_wing_pads` and add a check that the 1.5-oversize pack closes the lid with the pads at 60 % or less.

5. **Stale A-base print audit presented as current**
   - **Problem:** `state/print_audit.json` `A_base` is 274.5 cm3 and 242.6 x 233.4 x 49.8. Today's base is 280.0 cm3 and 249.6 wide, with a fence, ledge, stops, lugs and flared posts the audit never saw.
     - It reports bed contact 145 mm2, 30642 mm2 of floating patches and 0.48 mm walls.
     - Review 3 and ROUND_4 both say this audit "never ran". The file says otherwise.
   - **Fix:**
     - Delete or mark the entry `"stale": "pre-round-1 geometry"`.
     - Run the audit on the current base in two halves (cut at y -80), one process at a time.
     - At minimum, slice the current `A_base.stl` once in Orca to confirm supports and bed contact before the 20 h print.

6. **Inside fillets** (carried over from reviews 1 to 3). R 1.0 at the hinge-block roots, the shoulder-pad sides and the lug-to-wall junction. All hand-calc SFs are high, so this stays a SHOULD.

7. **Bed fit after shrink compensation**
   - **Problem:** the check "print audit: fits the P1P bed" tests the uncompensated 249.6 against 250 (256 - 2 x 3). At the mandatory 0.4 to 0.7 % XY compensation the base becomes 250.6 to 251.3. That is still on the bed, but under the 3 mm margin the check promises.
   - **Fix:** run the check with the compensation in (`scale_fit`), or state a 2.3 mm margin.

## NOTE

1. **Magnets.** Retention still relies on Maxnetic's own N / S pair (4.5 N minimum), against the brief's "magnets + screws". Mechanically it is not needed (SF 11.5 or more on metal). Keep it flagged to Adi as a stated deviation.
2. **BOM table row broken.** The Maxnetic spring-half row repeats "in the dock pods on A. Its two magnets..." in an extra fourth column. Delete the duplicate.
3. **HAND_CALCS 6** still says "1.5 mm silicone foam squeezed" for A's pack pads. Round 4 moved to 2.5 mm, so update the line. HAND_CALCS "hinge screws" lists "0.6 gasket" in the stack: it is the 0.6 stop now (same number).
4. **Lid at the bottom lip.** With the gasket now on the lid, its bottom band is squeezed about 0.4 by the lip's 45 degree cam as the lid is tilted in, and dragged a fraction of a mm. That is fine for PSA sponge. Tell the fitter to tilt in, not slide in.
5. **Lock-insert reference model** (`ref_L_lock_insert`) is drawn about 3.4 OD (R1 view). The real M3 x 5.7 knurl is about 4.6 to 5.0. It is cosmetic, but it makes the R1 view understate the lug's wall: 3.0 to the 4.1 hole is the real figure.
6. **Shoulder-screw head on show.** Once the 9 mm head is in, re-render R1 and check the 45 degree pocket roof still prints at the larger span.

## Sources (catalogue check for MUST FIX 1)
- [McMaster-Carr: metric steel shoulder screws](https://www.mcmaster.com/products/metric-steel-shoulder-screws)
- [Elesa: ISO 7379 (PDF)](https://www.elesa.com/siteassets/PDF/PDF_US/ISO%207379.pdf)
- [Ganter: ISO 7379 shoulder screws](https://ganternorm.com/en/products/3.2-Mounting-positioning-levelling-with-screws-clamping-and-supporting-elements/Swing-bolts-Shoulder-screws-Thrust-bolts/ISO-7379-Shoulder-screws)
- [ISO 7379:1983 preview (scope 6.5 to 25 mm)](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+7379-1983.pdf)
