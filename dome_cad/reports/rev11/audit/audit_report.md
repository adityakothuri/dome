# Dome P1 rev11: final audit report (TEDx build)

6 Nov 2026. rev11 is rev10 with the rev10 audit's fixes (`reports/rev10/audit/checkpoint2_report.md`). All rev11 files are in `rev11/`, `scripts/*rev11*`, `step/rev11/` and `stl/print/rev11/`. rev10 was not changed; its hashes were checked against `reports/rev10/audit/source_hashes_before.txt`. **Bill of materials: `bom/Dome_P1_BOM.pdf`** (hinge: E6-10-224R-50, the in-stock mirror of the 224F analysed here; identical torque) (source `bom/bom.json`). Every other BOM has been deleted.

## 1. Verdict

**Yes: rev11 is buildable and safe for TEDx. Print all parts except the well cover, which waits until the Starlink plug is measured. Order the long-lead items today.**

**CAD checks:**
- Every part rebuilds from `rev11/layout.json`.
- Each part is one valid solid, and each STL matches its STEP within 0.02 %.
- The validation suite (`scripts/audit_rev11.py`) runs **138 checks with 0 failures**. It now covers the Starlink plug and its cable route.
- Every screw engages at least 1.5 × its diameter (or a steel nut) and stops short of the hole floor.

**Kickstand (the focus):**
- Rigid-body analysis (K0) and FEA (K1, K2) show that it holds at **25° on stage** with the Southco **E6-10-224F-50** hinges and rubber feet.
  - Hinge-hold safety factor 2.84 on a flat table and 2.41 on a 10° slope.
  - The panel and the nut pockets have safety factors of 4.8 or more at the largest load the hinges can pass before they slip.
- Two limits remain, and they are handling rules, not print blockers:
  1. A **forward push of about 17 N** (21 N sideways) at the dish's top edge tips the kit over at 25°. Keep hands off the dish on stage.
  2. Never lift or pry the kit by a B pack: a 50 N sideways pry overloads the dovetail (K4).

**Field use (not TEDx):** the cover seal may open between screws (K7), and the latch is marginal for many release cycles.

## 2. Findings

### 2a. rev10 findings and what rev11 did

| ID | Finding (rev10) | rev11 status |
|---|---|---|
| B-1 | Bricks 5-10 business days; could arrive after TEDx | OPEN (order today, expedited). Batteries are locked and never change. |
| B-2 | RSDW60F-24 stock gone | FIXED in the BOM: TRACO TEN 60-2415WIN is the primary part (same footprint, pins and remote logic). |
| M-1 | Hinge holes didn't match Southco | FIXED: 17.8 mm along the pin × 28 mm across, 3 mm leaf, hinge axis n 8.0. Bar and panel rebuilt. |
| M-2 | Hinge screws bottomed out in 4 mm inserts | FIXED: M4 × 8 buttons into **captured M4 nuts** (hex pockets from the underside, open at the top when printed). Engagement 2.1 / 2.4 mm of steel thread; tips stay inside the part. |
| M-3 | Front cover M3 × 12 engaged 2.5 mm | FIXED: M3 × 16; full 5.7 mm in the insert, 1.5 mm to the hole floor. |
| M-4 | Starlink plug had no route to the gland | FIXED: the M12 gland is replaced by an 8 × 12 mm slot sealed with butyl, and the well-cover lip is notched over the plug. The plug (≤ 12 × 11 mm for 35 mm) and its R ≤ 12 cable bend are now layout zones: 1.0 mm and 0.5 mm clear. |
| M-5 | Tips over with a light knock | MITIGATED: stage angle 25°, rubber feet, hands off the dish. |
| M-6 | Brick lead pinched in its 3.3 mm gap | OPEN (procedure): measure the lead exit, line the wall with Kapton, don't crush the lead with the cover. |
| M-7 / M-8 | Pack and rear-cover screws bottomed exactly | FIXED: pack insert hole 10 mm deep with a standard M4 × 8.1 insert (8.1 mm engaged, 1.75 mm to spare); cover insert holes 8 mm deep (M3 × 10 csk leaves 1 mm). |
| M-11 | Chamber too small for the Adafruit BME688 | FIXED: chamber x 4..42, posts clear of the vent nut, STEMMA plug toward a 7 × 3.5 slot. |
| E-1 / E-3 | Relay logic inverted relative to SPARROW | FIXED (Adi's decision): the relay's **NO** contact goes between boost pin 3 and pin 2. Coil off, Pi off or Pi crashed = Starlink ON, as in SPARROW, whose code runs unmodified. |
| E-2 | Powerpoles are genderless | OPEN (procedure): roll-pin each pair, red on top, meter every face before the first mate. The brick PCM and the fuses clear a reversed mate. |
| E-4 | Boost fuse 10 A | FIXED: 15 A ATO. |
| E-7 | Switch LED can't be driven | FIXED: non-illuminated IP67 momentary switch to Witty Pi P2. |
| E-8 | Bare plate runs hot | FIXED in the BOM: paint the plate's outer face black. Plate about 60 °C, air about 53 °C at TEDx (estimate). |

### 2b. New in rev11

| ID | Finding | Severity | Fix |
|---|---|---|---|
| K0 | With the stock E6-10-220-50 and its −20 % torque tolerance, the hinge-hold safety factor is 1.75 at 20° and 1.91 at 25°. | MAJOR | E6-10-224F-50 (2.7 N·m, same body). Mount it so the stiff direction resists the panel folding. |
| K4 | A 50 N sideways pry on a pack's far end overloads the dovetail lip (safety factor 1.1). | MINOR for TEDx | Handling rule. Field: thicken the groove wall. |
| K7 | Cord force may open the cover gap between screws (estimate 0.3-1.1 mm against 0.3 mm of squeeze). | NOTE for TEDx / MAJOR for field | Field: more screws or a ribbed cover, plus screw-hole sealing. |
| K3 | Latch strain on key release is 1.05 %: safety factor 2.2 for a single snap, 1.33 for repeated use. | NOTE | Fine for a demo. Field units in MJF PA12. |

## 3. FEA and stability summary

Toolchain: Gmsh 4.15 (second-order tets, C3D10) feeding CalculiX 2.22, both from conda-forge on osx-arm64, scripts in `reports/rev11/audit/fea/`. Benchmark: an ASA cantilever came within 1.1 % of beam theory for deflection and 0 % for stress.

Materials:
- ASA: PolyLite (E 2379 MPa, strength 43.8 MPa in-plane, 32 MPa across layers); interlayer 11 MPa (Prusament).
- At 60 °C: strength × 0.65 (assumption).

Images: `fea/img/k1_panel.png`, `fea/img/k2_nut_pockets.png`.

| Case | Method | Load | Peak | Safety factor | Verdict |
|---|---|---|---|---|---|
| K0 hinge hold, 25°, E6-10-224F-50 + rubber feet | rigid body | kit 4.68 kg | hinge moment 1.92 N·m (−0.4 with feet) | 2.84 flat / 2.41 on a 10° slope | Pass |
| K0 tip-over | rigid body | push at the dish's top edge | 17 N forward / 21 N sideways at 25° | stable on slopes up to 42.6° | Handling rule |
| K1 panel bending | FEA, 4 meshes (13k to 98k elements) | 54 N foot force (hinge slip) | 8.5-9.6 MPa beside the leaf edge (rigid-patch singularity excluded; last change 11 %) | 5.2 in-plane (3.4 at 60 °C); 2.2 across layers (1.4 at 60 °C) | Pass at 23 °C; 60 °C is field-only |
| K2 nut pockets | FEA, 3 meshes (6k to 41k elements, converged 2.3 %) | 270 N per nut (hinge slip) | 9.0 MPa | 4.9 in-plane (3.2 at 60 °C); 1.4 across layers at the sharp pocket edge (singular), about 4.7 at service load | Pass at service; Marginal at the slip extreme |
| K3 latch snap / release | hand calc | 1.2 / 1.46 mm deflection | 0.86 / 1.05 % strain | single snap 2.7 / 2.2 | Pass (demo) |
| K3 A + 2B hanging at 3 g, teeth only | hand calc | 105 N | 2.9 MPa tooth-root shear | 2.2 (1.4 at 60 °C) | Pass (strap normally carries this) |
| K4 pack 3 g on the M4 screw | hand calc | 27 N | — | 36 | Pass |
| K4 50 N pry | hand calc | 50 N | 10 MPa lip bending across layers | 1.1 | Fail (handling rule) |
| K5 wind 20 m/s | hand calc | 22-37 N | 0.1-0.2 MPa | > 35 | Pass |
| K6 10 g drop equivalent (rough) | hand calc | 80 N per brick | — | Pass with ≥ 1000 mm² of VHB | Pass |
| K7 cover seal | hand calc | 0.37-0.93 N/mm cord | gap 0.29-1.1 mm | — | Field Fail; TEDx n/a |
| K8 boost on 8805 tape, 70 °C | hand calc | 3.7 N | 0.003 MPa | 38 | Pass |

**Not run as FEA** (the machine has 8 GB of RAM and large meshes crashed it): K3-K8 are hand calculations, and K1 converged to 11 % rather than under 10 % (the peak sits next to a rigid-boundary singularity). Hand checks agree with FEA within 2× for K1 (6.2 vs 8.5 MPa) and K2 (10.2 MPa bearing vs 9.0).

## 4. Open questions

1. The real Starlink Mini DC socket and plug size (5.5 × 2.1 or × 2.5) and body dimensions. Print the well cover only after measuring.
2. TEN 60-2415WIN height and pin positions against the CAD zone (50.8 × 25.4 × 10.5): check against the datasheet or the part on arrival.
3. Which direction is "forward" (2.7 N·m) on the E6-10-224F-50: check by hand on arrival and mount accordingly.
4. Vent cap diameter (22 mm hole), bulkhead depths, Pi stack heights, brick lead exit: measure on arrival.

## 5. Checks not run

- FEA of K3-K8: memory limit; hand calculations used instead.
- Stock at Mouser, McMaster and Amazon, and live stock at Digi-Key (vendors block automated checks): every BOM link is either a verified product page or an exact-part-number search.
- Any physical test: print, fit, water, thermal. Nothing has been printed or measured.

## 6. Sources

`reports/rev10/audit/sources/datasheet_facts.md` (every datasheet URL), plus:
- [Southco E6 catalogue](https://files.southco.com/static/Literature/e6-ct.en.pdf) (the E6-10-224F-50 row)
- [E6-10-224F-50 listing (Marek)](https://www.marek.eu/en/new-products/19678/e6-10-constant-torque-position-control-hinge.html)
- [Adafruit 5046](https://www.adafruit.com/product/5046) (25.5 × 17.6 × 4.6 mm per [Core Electronics](https://core-electronics.com.au/adafruit-bme688-temperature-humidity-pressure-and-gas-sensor-stemma-qt.html))
- [Microsoft SPARROW](https://github.com/microsoft/SPARROW), `starlink_sleep_schedule.py`
