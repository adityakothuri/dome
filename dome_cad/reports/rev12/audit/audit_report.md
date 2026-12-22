# Dome P1 rev12: production audit with text-to-cad

9 Nov 2026. rev12 is rev11 plus the fixes from this audit.
- **Where the files are:** `rev12/layout.json` (`fixes12` block), `scripts/*rev12*`, `step/rev12/`, `stl/print/rev12/`, `reports/rev12/`.
- **rev11:** left as it was.
- **Tools:** the audit used the tools of [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) (cad-server 0.11.3, cloned to `~/dome/tools/text-to-cad`):
  - `cad stl dfm` / `cad step dfm`: printability.
  - `cad step inspect`: STEP measurement.
  - `cad step solve`: FEA with netgen C3D10 and CalculiX 2.23.
  - `cad step snapshot`: images.
  - The print3d skill's OrcaSlicer preset resolver, with OrcaSlicer 2.4.2 slicing for a **Bambu Lab P1P**.
- **Isolated install:** text-to-cad runs from its own uv env, with state, launcher and telemetry kept to `~/dome/tools/` (`source ~/dome/tools/cad_env.sh`). No agent-app plugin was installed.

## 1. Verdict

**rev12 is printable on the P1P and every connector and fastener has a correct, checked hole.**

**Checks:**
- **CAD validation: 231 checks, 0 failures.**
  - `scripts/audit_rev12.py` runs audit_rev10's 137 checks on rev12 (4 inherited notes).
  - `scripts/audit_holes.py rev12` runs the new connector and fastener hole audit: 94 checks, 0 failures.
  - The same hole audit on rev11 finds **20 failures**.
- **Print meshes:** every print STL is one watertight body, within 0.01 % of its STEP volume. In rev11 the shell STL was 19 bodies and each pack base 5.
- **Slicing:** every part slices headless in OrcaSlicer for the P1P (0.4 nozzle, ASA, textured PEI) with no warnings. Total about **23 h 19 min and 598 g of ASA**.

**Stress (text-to-cad FEA):**
- The kickstand panel (K1) and the hinge-bar nut pockets (K2) hold at hinge slip: safety factor 3.75 and 3.25 across layers.
- The cover seal (K7) was rev11's field FAIL, at 2.2 mm of opening against 0.3 mm of squeeze. rev12 adds a ninth screw and two ribs, which bring it to:
  - **0.16 mm with a Shore 40-50A cord** (spec now in the BOM);
  - 0.26 mm at the low end of rev11's cord-force range;
  - 0.66 mm with a hard (70A-class) cord. Don't use one.
- The pack pry (K4) is still a handling rule: SF 1.36 at a 50 N pry with the lid on.

**Before printing:**
1. **Printer:** the P1P is open-frame. ASA's documented settings assume a 60 °C enclosure, so the 191 mm A shell and the 172 mm-tall pack bases will warp or delaminate on an open P1P. Use the P1P enclosure kit, or a draft-shield box with the door closed and a 100 °C bed. Alternatively print those three parts on an enclosed printer.
2. **Inherited open items:** order the long-lead parts, and measure the Starlink DC plug before printing the well cover.

## 2. Findings and what rev12 did

| ID | Finding (found with) | rev12 |
|---|---|---|
| T-1 | **Print STLs not watertight.** Shell: 19 bodies, 142 open edges. Pack bases: 5 bodies (`cad stl dfm`: `not_watertight`, `several_bodies`). The B-rep is closed; its only free edges are degenerate (cone apexes under the pack-lid bosses, pole points of tiny B-spline faces from the dish cut). The per-face STL export left pin-holes there, and the open mesh also spoiled the wall-thickness rays. | FIXED: `scripts/stl_clean.py` meshes with BRepMesh (edges shared between faces), drops detached zero-area slivers, fan-fills pin-holes of 0.5 mm² or less, and asserts one watertight body within 0.1 % of the STEP volume. All 11 print STLs now pass `cad stl dfm` as watertight with 1 body. |
| H-1 | **Cover-screw countersinks 0.33-0.43 mm from the cord-seal groove**, and M3 bores 0.85-1.00 mm from it, at the four front and two tail screws. The shell's insert holes were also 0.85-1.00 mm from its rim. This is a leak path and a sub-3-line wall (`audit_holes.py`, ligament check). The four front countersinks did nothing: since rev7 those screws are button heads on the hinge bar. | FIXED: no countersinks under the bar. Front pairs move 0.5 mm square to the diagonal wall, (±46.96, -20.23) and (±61.46, -48.23). The tail pair moves 1.2 mm forward to (±52.7, -186.3). The stand bar's holes follow. Every ligament is now 1.28 mm or more. |
| H-2 | **Rear port holes at exactly nominal size:** 12.0 for the M12 vent and gland, the 12 mm switch and the USB-C, and 6.6 for the RP-SMA. Sensor vent 12.2, M16 16.2. FDM holes print 0.1-0.3 mm undersize, and an M12 × 1.5 thread needs at least 12.2. | FIXED: 12.4 (M12 and 12 mm parts, sensor vent), 6.8 (RP-SMA), 16.5 (M16). Ream if a print comes out tight. |
| H-3 | **Pi stack could not be fastened.** The posts were 2 mm tall with a 2.5 mm (clearance) hole, so the BOM's M2.5 × 6 screws had nothing to thread into. The NVMe Base's SSD (2.38 mm) also hangs under the board, toward the floor. | FIXED: posts 5 mm tall and Ø7 with **M2.5 × 4 heat-set inserts** (3.6 mm hole, 5.5 deep). The stack envelope is now t 7..44 (37 mm; the stack is 31-33, ESTIMATE). A separate SSD zone under the board clears the posts. BOM: M2.5 × 4 inserts added. |
| H-4 | **Pack rear-corner crevice.** The pack's R3 plan corner left a 0.2-0.9 mm slit between the connector block and the wall on the rear face, where the K4 pry loads. Found by section raster after the DFM thin-wall flag. | FIXED: corner squared over the block's height (`pack_corner_fill`), without refilling the wire hollow. |
| K7 | **Cover seal opens between screws** (rev11: hand estimate 0.3-1.1 mm, field FAIL). text-to-cad FEA of the cover with the rev11 screw layout: **2.28 mm** at 0.93 N/mm of cord force, 2.09 mm at the tail even with the aluminium plate rigidly bonded. | FIXED in geometry, plus a cord spec:<br>• a **tail-centre cover screw** (0, -186.3) with a boss tied to the tail wall, so the three tail screws are collinear, evenly spaced and mirror-symmetric;<br>• **two 2.4 × 17 mm ribs** on the cover's inner face beside the dovetail band (x ±67.9..70.3, y -130.2..-60), with 45° ends;<br>• harness channels narrowed to 5.1 × 18.5 mm.<br>Results in section 3. |
| K4 | Pack pried sideways by 50 N (rev11 hand calc: SF 1.1). | Unchanged, handling rule. FEA with the lid on: SF 1.36 across layers at the lip's front end (1.7 just away from it). **With the lid off the open box twists (17.7 mm), so never handle a pack by its far end with the lid off.** |
| B-1 | Audit build bug: the tail-centre boss stood 0.7 mm off the tail wall, so the shared builder's keep-largest-solid step silently dropped it. The hole audit caught it ("NO HOLE on this axis"). | FIXED: boss tied to the wall with a web. |
| D-1 | The shell's dovetail groove and the packs' dovetail lip have 45° knife edges. DFM reads 0.004-0.05 mm "walls" there. | REVIEW, no change: acute 45° edges, not walls. FDM rounds them by about 0.2-0.4 mm, inside the 0.4 mm slide clearance. |
| D-2 | Overhangs: shell pocket ceilings (5,944 mm²), pack connector-block underside 5 mm off the plate, cover sensor-chamber roof at exactly 45°, the panel's R3 foot edge on the bed. | As documented: supports in the shell, plate-only supports under the pack block, none elsewhere. The cover roof at 45° is self-supporting. All sliced without warnings. |
| R-1 | rev11's audit wrapper kept rev10's output names (`audit_rev10.json`, "Rev10" headings), and `print_list_rev11.md` said only the cover and bar changed. | FIXED in rev12's wrappers. |

## 3. Stress analysis (text-to-cad `cad step solve`)

**How these were run:**
- **Setup:** CalculiX 2.23 on quadratic tets (C3D10) meshed by netgen. Auto-refinement runs when the safety factor is under 3.
- **Driver:** `scripts/fea_t2c.py`. It picks faces by geometry, so the cases rerun on a rebuilt part.
- **Material:** ASA, E 2379 MPa, ν 0.35, yield **32 MPa across layers** (the conservative value; in-plane is 43.8), as rev11. Steel leaves: E 193 GPa.
- **Peaks:** peaks at rigid fixtures or bonded edges are singular, so stress is also read away from them (`result.vtu`).
- **Outputs:** per case in `reports/rev12/t2c/fea/<case>/` (study, result, stress and displacement PNG, VTU). Selected images are in `img/`.

| Case | Model | Load | Result | Verdict |
|---|---|---|---|---|
| K1 kickstand panel | Panel folded, with 3 mm steel leaves bonded over their patches and held | Hinge-slip foot force: 50.0 N normal, 20.3 N along, 10 N sideways | Panel peak 8.5 MPa (SF **3.75**), matching rev11's Gmsh/ccx 8.5-9.6. Foot deflection 3.7 mm (8,949 el.) | Pass |
| K2 hinge-bar nut pockets | Bar outer face held where the leaf clamps it | 270 N on each of the 4 captured nuts | 9.8 MPa (SF **3.25**), matching rev11's 9.0. Deflection 0.009 mm | Pass |
| K4 pack pry, lid on | Base + lid bonded; dovetail flanks and M4 bore held | 50 N +x at the pack's far end | 23.5 MPa at the lip's front end (SF **1.36**); 19 MPa (1.7) 1.5 mm away (55k el.). Lid off: 55 MPa, 17.7 mm (open box twists) | Handling rule (as rev11) |
| K7 cover seal, rev11 screw layout (before the fix) | Cover alone, held at its 8 screw seats | Cord 0.93 N/mm (0.58 MPa on the groove floor) | Opens **2.28 mm** (tail mid-span), 2.08 mm (sides). With the plate rigidly bonded: tail 2.09, sides 0.28 | Fail |
| K7 rev12, cover + hinge bar, **soft cord (Shore 40-50A, ~0.22 N/mm, ESTIMATE)** | Bar bonded to the cover (the cord pushes the cover into the bar); 9 screws; plate left out (conservative) | 0.14 MPa | Opens **0.16 mm** (tail corner), sides 0.09, front 0.04. 5.7 MPa, SF 5.6 | Pass: 0.14 mm of the 0.3 squeeze remains |
| K7 rev12, cover + bar, cord 0.37 N/mm | same | 0.23 MPa | 0.26 mm, SF 3.4 | Marginal |
| K7 rev12, cover + bar, cord 0.93 N/mm | same | 0.58 MPa | 0.66 mm | Fail: don't use a hard cord |
| K7 rev12, cover alone (no bar, no plate) | worst case | 0.14 / 0.23 / 0.58 MPa | 0.30 / 0.50 / 1.25 mm, worst at the front strip that the bar covers in use | Bounding |

**Not modelled:**
- The bonded aluminium plate in rev12's K7. It only stiffens further, but MS polymer is too soft to count on.
- Sliding contact, bolt preload, fatigue and thermal strain (60 °C: multiply strengths by 0.65).
- The v41 latch (K3) and the K5, K6 and K8 hand calculations are unchanged from rev11: the geometry is the same, and text-to-cad's linear static solver doesn't model a snap fit.
- netgen failed on the pack's lid-boss cone apexes (rev11's pack too). K4 ran on a copy with each apex blunted by a Ø1 mm cut, 0.78 mm³ removed, far from the load path.

## 4. Printability: `cad stl dfm` (FDM, 45°, 20,000 wall rays) and OrcaSlicer P1P

**Slicer settings:** OrcaSlicer presets "Bambu Lab P1P 0.4 nozzle", "0.20mm Strength @BBL P1P" and "Bambu ASA @BBL X1C" (resolved complete by text-to-cad's `orca_presets.py`), overridden to the project's ASA settings: 4 walls, 5 top / 5 bottom, 20 % infill, 5 mm outer brim, textured PEI plate, 270 / 100 °C. Supports:
- shell: tree, everywhere;
- pack bases: tree, build plate only;
- everything else: none.

Presets and sliced `.gcode.3mf` files are in `reports/rev12/t2c/slice/`.

| Part | Watertight / bodies | Wall min / p05 (mm) | Overhang < 45° (mm²) | P1P time | ASA g | Notes |
|---|---|---|---|---|---|---|
| a_shell | yes / 1 | 0.004* / 1.6 | 5,944 | 10 h 03 | 224.4 | *dovetail groove edges (D-1); supports in the corner pockets |
| a_cover | yes / 1 | 0.7 / 1.2 | 1,352 | 1 h 52 | 54.9 | 0.7: inherited cord-groove walls; overhang = 45° chamber roof |
| adapter | yes / 1 | 1.3 / 1.3 | 0 | 1 h 10 | 42.2 | |
| release key | yes / 1 | 0.3 / 1.5 | 0 | 0 h 22 | 6.8 | 0.3: wedge tips (by design) |
| well_cover | yes / 1 | 1.2 / 1.2 | 0 | 0 h 17 | 4.4 | print only after the Starlink plug is measured |
| b_side_r, b_side_l | yes / 1 | 0.016* / 1.6 | 1,351 | 3 h 09 each | 78.6 each | *dovetail lip edges; plate supports under the block |
| b_side_r_lid, _l_lid | yes / 1 | 1.21 / 1.6 | 22 | 0 h 31 each | 16.9 each | |
| stand_panel | yes / 1 | 2.6 / 6.0 | 230 | 1 h 33 | 57.2 | R3 foot edge at the bed |
| stand_bar | yes / 1 | 2.4 / 4.4 | 0 | 0 h 42 | 16.8 | |
| **Total** | | | | **about 23 h 19** | **598** | |

text-to-cad does not measure minimum hole diameter, minimum positive feature or maximum bridge. Holes are covered by `audit_holes.py`; the bridges are the rev11-documented pocket roofs (11 mm or less) and the 7 mm STEMMA slot.

## 5. Connector and fastener hole audit (`scripts/audit_holes.py`)

The registry is built from the layout tables, so a connector added later without a hole fails.

**Round holes.** For each entry the check:
- finds the B-rep axis;
- checks the diameter against the bought part's spec;
- checks through or blind depth;
- checks the ligament to any unrelated face, at least 1.2 mm;
- checks that every part on a fastener axis is coaxial within 0.2 mm.

**Openings.** Powerpole windows and wire holes, the STEMMA slot and the Starlink DC slot are checked by sweeping the part's body or cable section through them.

**Coverage:**
- 5 rear ports;
- the sensor vent and its stand-bar cap hole;
- the M16 blank;
- 9 cover screws: bar, cover, shell insert;
- 4 adapter screws;
- 4 Pi posts;
- 2 pack M4 screws;
- 8 pack-lid screws;
- 8 hinge screws;
- 8 Powerpole window and wire-hole checks;
- 2 cable slots.

**Results:** rev11 has 91 checks and 20 failures (H-1, H-2, H-3). rev12 has **94 checks, 0 failures** (`reports/rev12/holes_audit.md`).

## 6. Checks not run / not verified

- Nothing has been printed, fitted, measured, water-tested or heated. Everything above is CAD and simulation.
- **Cord force:** the Shore 40-50A figure is an estimate from O-ring compression charts. Measure the cord, or test a cover on a short tail coupon.
- **Bought-part hole specs** (E-Switch PV series cutout, USB-C extension cutout, M2.5 insert hole 3.6) are from vendor tables. Confirm them on arrival.
- **Inherited from rev11:** Starlink plug size, TEN 60 pins, hinge "forward" direction, vent cap, bulkhead depths, Pi stack height, brick lead exit.
- **Assembly note (inherited, 0.00 mm in the pair list):** the M12 nuts inside the rear wall sit flat to flat at a 17 mm pitch. Tighten each gland from outside, with its inner nut flats aligned to its neighbours'.
