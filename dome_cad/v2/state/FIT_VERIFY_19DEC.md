# Fit verification before printing, 19 Dec 2026 (white ASA, P1S, no coupons)

Adi asked for every fit to be checked before he prints, after the TEDx hinge error (Southco holes modelled wrong). Every hole in every printed part was listed from the B-rep (`scripts/hole_inventory.py` on `v2/out/step/kitF/*.step`) and compared with the bought part's own drawing or catalogue. The board was compared footprint by footprint with the KiCad file. Two real faults were found and fixed; the build is **118 / 118** (`state/kitF_checks.json`).

## Fixed today

| # | Fault | Why the checks missed it | Fix | Check now |
|---|---|---|---|---|
| 1 | **Kickstand on the Southco hinge.** The plain (moving) leaf has a sloped web on its barrel face, out to 10.0 to 10.9 mm from the axis (catalogue side view and Adi's photo, TEDx 18 Nov). The stand's hinge blocks started 10.5 mm from the axis with no relief, so the stand would have stood on the web, rocked, and been pulled crooked by its four screws. The hole pattern was already right (17.8 apart, 14 from the axis). | The hinge was drawn as two flat plates; no web, no arms. | 45° relief under each hinge block from 11.5 mm out (as on the TEDx stand that fitted). The hinge is now drawn with the moving leaf's web (worst case 10.9) and the fixed leaf's two arms, so the fold and swing checks use the real shape. | `HINGE_WEB` 0.00 mm³; fold clear; swing clear to 115°. |
| 2 | **Starlink cord grommets.** McMaster 1061T168 (the BOM's grommet) has a 7/16 in = 11.1 mm flange, 1/4 in tall, for a 3/32 in = 2.38 mm panel (McMaster table). The 8 mm holes sit between two floor plates 4.5 and 5.0 mm from the axis, so the flanges hit them by 1.1 / 0.6 mm, and the 2.6 mm wall was 0.2 mm too thick for the groove. | The grommet was drawn with a 9.6 mm flange. | A round seat r 6.0 cut 2.15 deep on both faces of each hole (wall 2.3 at the hole; 1.5 / 0.9 mm of the plates left under the seats, solid layers). | `GROMMET_SEAT`: flange zones 0.0 mm³, wall 2.30. |

## Every bought-part interface (hole as built vs the part's drawing)

| Part (BOM) | Its drawing says | Printed hole / feature | Verdict |
|---|---|---|---|
| Southco E6-10-224R-50 hinge (O1) | 4 holes Ø4.5, 17.8 apart on a leaf, rows 14 each side of the axis, axis 5.0 above the flat back, web on the plain leaf to ≈10.9 | lid Ø4.5 at x ±71.1 / ±88.9 (17.8); A M4 inserts Ø5.6 × 8.6 deep at the same points; stand pilots Ø3.4 × 8.5 at 28 mm row spacing; web relief from 11.5 | fits (fixed today) |
| ruthex M3 × 5.7 insert (A5) | Ø4.0 hole | every M3 insert hole Ø4.0, 6.0 to 6.5 deep | fits |
| ruthex M4 × 8.1 insert (A6) | Ø5.6 hole | hinge and shoulder-screw holes Ø5.6, 8.6 / 9.7 deep | fits |
| M2.5 × 4 insert, 3.5 OD (A4) | Ø3.2 hole | Pi posts Ø3.2 × 4.6 on 58 × 49 (the Pi 5 pattern) | fits |
| Shoulder screw 5 × 6, M4, head 9 × 4 (O8 / A8) | head 9.0, shank 5.0 | keyhole Ø9.6 entry, slot 5.4 wide, head pocket behind | fits (build: seat play 0) |
| Magnet 10 × 4 × 2 N52 (O6) | 10 × 4 × 2 | pockets +0.1 all round, ≥0.8 mm wall | fits |
| Mill-Max Maxnetic 878 / 879 (D1, D2) | 38 × 8 × 6.9 / 7.6, 4.0 pitch | pod and wing pocket built to those, 0.3 mm float | fits (BOM: datasheet matches) |
| WISKA ESKV 12 gland (O2) + 15 AF × 2.8 brass nut (O3) | M12 × 1.5 | Ø12.3 through 2.6 wall; nut slot 15.0 × 3.0 | fits |
| E-Switch PV0H240SS-331 button (D18) | Ø12.0 cut-out, bezel 14 × 1.5, M12 × 0.75 | Ø12.1 hole with Ø15.5 × 1.5 bezel recess | fits. **Nut size is not in any E-Switch drawing** (slot is 14 AF × 2.5); if the real nut is bigger, snip the slot's small pad off and it sits in the open slot |
| Multicomp MP002445 USB-C (O7) | round Ø16.2, nut 20.6 AF | Ø16.2, nut slot 20.6 | fits |
| McMaster 5715N12 vent (O4) | M6 × 1 | Ø6.2 | fits (nut size not published; a 10 mm driver reaches it) |
| McMaster 1061T168 grommet (O5) | Ø7.9 hole, 2.38 panel, Ø11.1 flange | Ø8.0, wall 2.3, Ø12.0 seats | fits (fixed today) |
| M3 × 30 countersunk, adapter (A1) | 90°, head 6.0 | latch plate Ø3.4 + 90° sink to Ø6.3; adapter Ø3.3 | fits; v41 plate clicked on the real dish at TEDx |
| Board, dome-a-core (19 Dec commit) | 8 mounting holes H13..H20, outline | all 460 footprints and the 40 outline segments identical to the 12 Dec file the CAD was checked against (13 Dec: holes within 0.000 mm) | fits; the board is not ordered yet, re-check if it moves |
| LF-H packs in A, product 266 in the wings | TEDx worst case 111.6 × 72.5 × 39.6; 140 × 56 × 65 | pockets checked at worst case / +1.5 | fits (build checks) |

## Print files (all 16 plates re-sliced today for white ASA)

Independent g-code audit `scripts/plate_audit_p1s.py` → `state/plate_audit_p1s.json`, reading the g-code inside each `.gcode.3mf`:
- P1S, ASA, 265 °C, textured PEI 100 °C, 5 walls, colour #F2F2F2 (white): all 16.
- Nothing outside the bed or in the excluded corner: all 16.
- First layer prints ≥ 99.9 % of every face each part stands on (dock pods 99.9 %; the release-key-tines-in-the-air fault of TEDx): all 16.
- No sub-layer underside steps (TEDx wing fault): 0 mm² on all 16.
- No flat slab in the air on a plate without supports (TEDx stand hinge heads): 0 on all plates without supports.
- Shrink allowance really in the g-code (outer size = part × 1.005 less one line width): all 15 real parts. The bench lid reads 0.3 mm short at its sharp ear corners; it is a stand-in for bench work only.
- Overhangs over the part itself: the A base has the same eight 45° boss gussets as on 17 Dec (no flat area); the stand none.
- Supports a 4 mm tool may not reach (`assembly_audit/trapped_supports.py`, 1 mm grid): only specks in a few holes of the A base (poke out) and branch ends of the trees under the wing / cover strap bars and in the mount recesses, both open-ended; no support is sealed in a closed cavity. Wing, cover and pod geometry and settings are unchanged since 17 Dec.

## What still cannot be proven without a part in hand

- The ASA's real shrink (the latch plate's 141.0 mm width is the check: guide section 4).
- The button's and the vent's nuts (not published).
- Cheap Amazon shoulder bolts (A8): head ≤ 9.0 × 4.0, thread ≤ 9.5.

## 20 Dec 2026: the A lid is printed (Adi: the whole enclosure printed, nothing cut from aluminium)

- `kit.py`: `LID_PRINT` (flat kit; `--lid-alu` restores the old lid). 3.0 mm white-ASA lid (A 1 mm deeper), countersinks printed; on its back: two 7 x 7 mm side ribs (C-shaped collars round the four side screws, open to the edge), a 5 mm hinge band (replaces the aluminium spacers, M4 x 16 still leaves 4.4 mm in the insert) and two tether lugs (4 mm cord holes, 13 mm past A's top edge; A's fence is notched under them). No heat blocks, no Pi post, no lid ears. 1.5 x 0.8 mm spike at the fence's end trimmed. 114 of 114 checks pass.
- Adapter: four drain notches cut in solid ribs were sealed voids; filled (`n_void`, the drains check now requires one shell). The plate printed from the 16 Dec STL lacked the current drains; `02_adapter` re-sliced.
- FEA (`kit_fea.py`, `DOME_KIT=kitF`, ASA): S1 seal: rim lift 0.113 mm (limit 0.15) at the lower side, Gauss SF 3.54, middle bows 0.49 mm (printed-lid criterion measured on the gasket band; the old 'any point < 0.15' was for aluminium). S3 hinge mount SF 2.05 (heel strip now under the real 37.8 mm leaf). S4 (kitF = tether lug) SF 1.80 worst of three pull directions, leaf clamp modelled. S2 2.27, S5 15.0, S6 29.0, S7 1.98, S7b 1.70, S8 3.51; S2_holes_only 1.50 fails as before (pin-only comparison case).
- Plates re-sliced: `02_adapter` (8 h 49, 212 g), `03_A_base` (12 h 22, 283 g), new `15_A_lid` (4 h 52, 159 g, no supports, no brim: with one it overruns the bed); `15_A_lid_bench` deleted. All other plates unchanged (STLs identical by volume and size). `plate_audit_p1s.py`: 16 of 16 OK. Lid mesh audit: no overhang, no floating patch, watertight, thinnest 1.1 mm on 1.1 % of the surface.
- Heat: the board's thermal calc counts no lid blocks; a plastic lid runs the box warmer: the sun test is the gate for field units. Pi: low stick-on heatsink, 15 x 15 mm or smaller, 10 mm tall at most (cable bundles pass 10.5 mm above the chip in the CAD).

- 20 Dec, later (Adi: middle ground between strength, speed and looks): visible parts re-sliced at 0.16 mm, inner-outer-inner walls, outer wall 40 mm/s at 2000 mm/s2, scarf seam, top skin 100 mm/s, top 8 / bottom 6 layers (same thickness); 5 walls, 265 C, fan unchanged. Stand ironing tried and dropped (+2 h). Hidden parts stay 0.20. plate_audit_p1s: 16 of 16 OK. Set: about 69 h, 1.39 kg. The 0.20 plates are backed up in the session scratchpad only.
