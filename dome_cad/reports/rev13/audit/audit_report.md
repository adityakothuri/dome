# Dome P1 rev13: final TEDx print (PETG on a Bambu P1P, Geologic DOME logo)

9 Nov 2026. rev13 is rev12 (`reports/rev12/audit/audit_report.md`) plus two changes:
- **PETG instead of ASA**, so it prints on Adi's open-frame Bambu Lab P1P;
- **Adi's Geologic DOME logo** (`assets/logo/geologic_dome.svg`), debossed in one colour on the kickstand back panel and both side packs.

Source: `rev13/layout.json` (`fixes13`). Pipeline:
1. `build_rev13_cq.py`
2. `audit_rev13.py`
3. `assemble_rev13.py`

Print files: `print_P1P_PETG/`. How to print: `reports/rev13/PRINT_ON_P1P.md`.

## 1. Verdict

**rev13 is final and ready to print on the P1P.**

| Check | Result |
|---|---|
| CAD validation (`audit_rev13.py`) | **240 checks, 0 failures**: audit_rev10's 137 (4 inherited notes), the connector/fastener hole audit's 94, and 9 logo checks |
| Print meshes (`cad stl dfm`) | every STL one watertight body |
| Slicing (OrcaSlicer, P1P + PETG Basic, textured PEI) | all 11 parts, **0 warnings**; about **24 h 44 min, 702 g** |

**FEA in PETG:**
- K1 and K2 pass.
- K4 stays a handling rule.
- The cover seal (K7) is only marginal in PETG, so the TEDx unit is not waterproof.

## 2. Logo

**Conversion:**
- `scripts/svg_logo.py` turns the SVG's two filled paths (M / L / C / Z) into exact B-rep: lines and cubic Bézier edges.
- That gives 7 subpaths, of which 2 are holes (the counters in D and O), making 5 faces (swoosh, D, O, M, E).
- The area matches a sampled polygon within 0.005 %.

**Placement:**
- Cutters are placed in the dish frame, so "seen from outside" is defined, then mirrored into the build frame. The build→dish export is itself a mirror, and the two cancel.
- The left pack gets its own cut, not a mirrored one.

| Where | Size | Depth | Wall left behind | Notes |
|---|---|---|---|---|
| Kickstand panel, outer face | 100 × 22.4 mm, centred at y -130 (folded) | 0.8 mm | 5.2 mm | Clear of the hinge leaves (y -80..-66) and the foot strip. Reads upright from behind the stand, top toward the hinge. Prints on the plate side; strokes are bridged. |
| Right pack, outer side | 90 × 20.3 mm, centred on the face | 0.4 mm | 1.2 mm (three lines) | The 1.6 mm wall has no room inside (brick clearance 0.3), hence 0.4 deep. Text runs along the pack, top toward the dish's sky side. |
| Left pack, outer side | same | 0.4 mm | 1.2 mm | Own cut, reads correctly |

**Checks** (`reports/rev13/logo_checks.md`):
- volume removed equals logo area × depth for all 5 pieces (749 / 303 / 303 mm³);
- logo fully on the face;
- wall behind it measured by exact ray intersection at 446 points per logo;
- keep-outs.

Orientation was checked on `cad step snapshot` renders from outside: `img/panel_outside.png`, `img/pack_r_outside.png`, `img/pack_l_outside.png`.

**Build bug found and fixed:** cutting with the 5-solid logo compound in one boolean silently skipped the swoosh (only 78 % of the volume came out). `build_rev13_cq.cut_logo` now cuts piece by piece and raises if any piece removes less than its overlap.

## 3. Material: PETG

Source: Bambu Lab PETG Basic TDS V2.0 (via additive-x.com) and retailer listings.

| Property | Value |
|---|---|
| E (X-Y) | 1460 MPa |
| E (Z) | 1120 MPa |
| Tensile (X-Y) | 48 MPa |
| Tensile (Z) | 39 MPa |
| Yield used | **32 MPa**, the lowest published tensile (conservative) |
| HDT | 65 °C at 1.8 MPa |
| Vicat | 78 °C |
| ν | 0.38 (assumed) |

Inside A on stage is about 53-60 °C (rev10 estimate): OK for TEDx indoors, not for the field. Field units go back to ASA (enclosed printer) or MJF PA12.

## 4. FEA: text-to-cad `cad step solve`, PETG, rev13 geometry

Results are in `reports/rev13/fea/`. `FEA_REV=rev13 scripts/fea_t2c.py` reruns them.

netgen cannot map the logo's small faces. For K1 and K4 each logo is modelled as a pocket over its whole bounding box at full depth, which removes more material than the logo does (conservative).

| Case | rev12 (ASA) | rev13 (PETG) | Verdict |
|---|---|---|---|
| K1 kickstand panel, hinge-slip foot load | SF 3.75, foot 3.7 mm | **SF 3.81**, foot 6.3 mm (softer material) | Pass |
| K2 hinge-bar nut pockets, 270 N per nut | SF 3.25 | **SF 3.23** | Pass |
| K4 pack pry 50 N, lid on | SF 1.36 | **SF 1.34** | Handling rule (unchanged) |
| K7 cover seal + hinge bar, soft cord (~0.22 N/mm) | opens 0.16 mm of the 0.3 squeeze | opens **0.26 mm** | Marginal: dust- and splash-tight, **not waterproof**. Fine for TEDx. |
| K7, cord 0.37 N/mm | 0.26 | 0.42 | Fail (field only) |

## 5. Not verified

- Nothing has been printed, measured or tested.
- The PETG properties are from the vendor TDS and listings, not tested.
- The cord force is an estimate.
- The rev12 open items remain:
  - Starlink plug measurement before the well cover;
  - inherited dimensions to check on arrival (vent cap, bulkheads, Pi stack height, brick lead exit);
  - K4 handling rule.
