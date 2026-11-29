# REPO_MAP: Phase 0 inventory for the v2 enclosure (written 28 Nov 2026)

Read-only inventory of `dome_cad/`. Nothing existing was modified. Paths are relative to the repo root. Run everything with `.venv/bin/python` (3.12).
"V" = stated in the repo as datasheet / STEP verified, "A" = assumed. Nothing here was measured by me.

## 1. Map

### 1.1 Scripts by design line (`scripts/`)

| Line | Layout (source of truth) | Build / entry | Audit, assemble, other |
| --- | --- | --- | --- |
| v41 / v42 / B v11 | `layout_A_v41.py` -> `reports/dome_A_layout_v41.json`; `layout_B_v11.py` | `build_A_v41_cq.py`, `build_A_cap_v42_cq.py`, `build_B_v11_cq.py` | `audit_A_v41.py`, `audit_B_v11.py`, `dish_interface.py` |
| v50 / v51 (rejected) | `layout_v50.py` | `build_v50_cq.py`, `concept_v50.py`, `concept_v51.py` | `audit_v50.py` |
| v52 (superseded) | `layout_v52.py` | `build_v52_cq.py`, `concept_v52.py` | `audit_v52.py`, `assemble_v52.py` |
| v53 (old design line) | `layout_v53.py` | `build_v53_cq.py`, `concept_v53.py` | `audit_v53.py`, `assemble_v53.py`, `export_print_set.py` |
| P1 rev1-9 | `layout_p1.py` -> `reports/dome_layout_p1.json` | `build_p1_cq.py` | `audit_p1.py`, `audit_p1_extra.py`, `assemble_p1.py`, `render_p1_views.py`, `render_p1_audit_views.py`, `make_p1_pdf.py`, `audit_rev9_input.py` |
| rev10-13 | `rev10/..rev13/layout.json` via `rev10_layout.py` .. `rev13_layout.py` (each loads on top of the previous) | `build_rev10_cq.py` .. `build_rev13_cq.py`, `rev10_parts.py` | `audit_rev10..13.py`, `audit_holes.py`, `hole_inventory.py`, `calc_rev10.py`, `draw_rev10.py`, `assemble_rev10..13.py`, `fea_t2c.py`, `make_bom_pdf.py` |
| rev14 concepts | `rev14/layout.json` (written by the scripts themselves) | `concept_{2lfh,4lfh,slab,spine}_rev14.py`, `product_rev14.py`, `kit_rev14.py`, `blocks_rev14.py`, `batteries_rev14.py`, `schematic_2lfh_rev14.py` | `audit_rev14.py`, `measure_dish_rev14.py`, `dish_heightfield.py` |
| **TEDx (current)** | **`tedx_layout.py` -> `tedx/layout.json`** (+ `tedx/wiring.json`) | **`tedx_build.py`** (reads only the JSON; imports `product_rev14` as helper lib) | `tedx_audit.py`, `tedx_port_audit.py`, `tedx_print_audit.py`, `tedx_fea.py`, `tedx_wiring_cad.py`, `tedx_wiring_diagram.py`, `tedx_battery_fit.py`, `tedx_battery_gcode.py`, `tedx_gauge.py`, slicing (`tedx_quality_slice.py`, `tedx_wing_slice.py`, `tedx_stand_coupon.py`), patches (`tedx_stand_hinge_fix.py`, `tedx_ear_repair.py`), pictures (`tedx_guide_renders.py`, `tedx_guide_renders2.py`, `tedx_fusion_view.py`, `make_tedx_guide_pdf.py`), `scripts/fusion/*` (Fusion MCP) |
| shared | | `stl_clean.py`, `svg_logo.py` | |
| tests/battery_fit | `tests/battery_fit/batteries.json`, `<variant>/layout.json` | `common/make_layouts.py` -> `build.py` -> `checks.py` -> `metrics.py` -> `views.py` -> `summary.py` (`vfit.py`, `deep_builders.py`, `a_section.py`) | `summary.md` |

Current source of truth: `scripts/tedx_layout.py` -> `tedx/layout.json` -> `scripts/tedx_build.py`. Design brief: `TEDX_DESIGN.md` (wins over CLAUDE.md sections 0-15).

### 1.2 Geometry folders

| Path | Content |
| --- | --- |
| `references/Starlink_G4_Mini_Dish.stp` | Starlink's official Mini STEP, dish frame, the ground truth (4 MB). Also v40 / B v10 STEPs |
| `step/dome_A_v41_{adapter,base,well_cover,release_key,coupon_base,assembly}.step` | **Starlink adapter parts**: 3 mm plate with latch arms + key channels, base with rails / nose blocks / plug well, flat well cover (2 glands), release key |
| `step/tedx/` | TEDx parts: `tedx_A_base`, `A_lid`, `adapter`, `well_cover` (cap), `release_key`, `wing_base` / `wing_L_base`, `wing_lid` / `wing_L_lid`, `stand`, `stand_pre_hingefix`, hinge leaves, coupons, `tedx_assembly`, `tedx_on_dish_{folded,open}`. **As-printed versions, deliberately put back after later runs: do not overwrite** |
| `step/` (root) | v41, v42, B v11, v50, v52, v53, P1 STEPs; `step/rev10..rev14/`, `step/concept/`, `step/superseded_*` |
| `stl/` (assembly frame), `stl/print/` (print orientation), `stl/print/{rev10..13,tedx}/` | print exports |
| `print_tedx_P1P/` (0.20 mm, current), `print_tedx_P1P_fast_0.20/`, `print_tedx_P1P_quality_0.10/`, `print_P1P_PETG/` (rev13) | sliced plates |
| `reports/dish_interface.json`, `reports/dish_heightfield.npz` | dish measurements (section 2c) |
| `reports/tedx/` | `checks.md`, `AUDIT.md`, `PORT_AUDIT.md`, `print_audit.md`, `WIRING.md`, `numbers.json`, `fea/`, `img/`, `guide/`, `slice/`, `ear_redesign_17nov/` |

### 1.3 tests/battery_fit (9 Nov 2026, A + 2 B on rev10 rules, CAD only, all "PASS, 0 failures")

| Variant | What it tested | Headline |
| --- | --- | --- |
| v0_rev10_brick | 140 x 56 x 65 brick with 2 mm clearance + lead bend room | 286 wide (13 past each dish side), 95 behind dish back; recommended then |
| v1_r567_stick | 210 x 72 x 28 stick standing on end | 224 wide, 232 deep; tips at 40 deg |
| v2_k157_plate | CU-K157 flat under the Pi in A, on edge in packs | 224 wide (inside 260), 132 behind dish back, stable; 7 A limit, separate charge pair |
| v3_talentcell_lf4011 | 105 x 70 x 90 consumer pack | 336 wide, 120 deep; barrel plug caps current near 5 A, UN38.3 unknown |
| v4_k157_flush | K157 flat against the dish side in A, on edge in packs | same envelope as v2 (224 wide, D 140, 131.9 behind dish back) |
| v5_k157_one_layer | K157 flat, Pi + boost side by side, packs flat, ports on side walls | **A 200 wide x 308 long, D 49, 40.9 behind dish back; kit 455.8 wide; A tail at y -310 (160 below the dish edge)**. Closest precedent to v2 |

## 2. What exists and works, reusable for v2

**(a) Starlink adapter + latch.** `scripts/build_A_v41_cq.py`: `interface_pieces(dish)` (crops the dish STEP to flank / pocket pieces), `build_base()` (rails under the flank lips, nose blocks x +-19..41 under the port-pocket roof), `latch_side()` / `build_adapter()` (3 mm plate, 25 mm cantilever arms, 9 x 2 x 1.2 teeth in the divots at (+-23.55, -43.17), key channels x +-20.6..29.4), `build_key()`, `build_cover()`. Inputs: `layout_A_v41.py`, `reports/dish_interface.json`, the dish STEP. Works in the "h frame" (h = -9.5 - z); `to_dish()` / `to_h()` convert.
**TEDx does not rebuild it: `tedx_build.py` lines 458-476 import the v41 STEPs** named in `layout.json` `params.V41` (`tedx_layout.py:55`): adapter intersected with A's prism and fused into A's adapter; nose blocks cut from the v41 base by box; 1.8 mm relief + pad over each arm; key channels extended to A's bottom edge; release key stretched. Then a plug well box (x -27.3..26.3, y -40.3..-4.7), a port-channel relief and `PLUG_WINDOW` are cut. v2 can do the same graft by box-intersecting the same three STEPs. Verified in CAD only; CLAUDE.md records the TEDx A base as printed and wired but does not record a latch test on the real dish.

**(b) Interference / clearance.**
- `tedx_build.py`: `dist(a, b)` (BRepExtrema min distance, l.40), `_vol_common(a, b)` (exact then fuzzy intersect volume, l.216), `_cut_best(solid, tool)` (cut with fuzzy retries, rejects no-op / gutted results, l.226), `dish_clear(solid, name)` (l.239): cuts the part by the dish half shifted in **13** directions (0.4 mm axis + 0.28 mm diagonals, set up in `main` l.315-319), then proves each direction by intersecting with the dish moved 0.75 x clearance. Only the right dish half (x > 0) is used and mirrored; the port channel is NOT symmetric (l.479-481).
- `build_A_v41_cq.py`: `shifts(cl)` (the **26-direction** set: 6 axis, 12 edge, 8 corner), `robust_cut(part, tool, shift)`, `clearance_cut(part, pieces, cl)`.
- `audit_A_v41.py`: `vol`, `dist`, boolean-free point classification against the dish, slide-in sweep at 37 positions.
- `tests/battery_fit/common/checks.py`: `bb_overlap`, `common_vol` for all-pairs printed / bought / zone checks. `tedx_port_audit.py`: sweeps connector bodies, nuts and mating plugs through the STEP solids. `product_rev14.py`: `checks(parts, comps)`.
- Known OCC trap: booleans on large boxes fail on the dish STEP's left half.

**(c) Dish measurement.**
- `scripts/dish_interface.py` -> `reports/dish_interface.json`: `flank_profile` (foot x, narrowest x, overhang, heights every 4 mm of y), `divots`, `port_pocket_sections`, `dish_bbox`, `recess_floor_z` -6.46. Uses `BRepAlgoAPI_Section`.
- `scripts/dish_heightfield.py [step]` -> `reports/dish_heightfield.npz` (`xs`, `ys`, `z`): first surface hit from behind on a 1 mm grid over x +-130, y +-149.5. Helpers that read it: `tedx_layout.py` `surf()` / `fl()`, `product_rev14.py` `surf`, `fl`, `hf_columns`.
- `scripts/measure_dish_rev14.py` -> the `dish` block of `rev14/layout.json` (latch y, recess width at the latch, heights above the recess floor).

**(d) To-scale views.** All matplotlib (Agg) or VTK; no OCC HLR, no ezdxf use found.
- `draw_rev10.py`: `section_loops(shape, axis, value)` (true B-rep section by `BRepAlgoAPI_Section` -> closed 2D loops) + `fill_loops(ax, ...)`; `plan_interior()`, `section_adapter()`. Best base for v2 plan / section drawings.
- `tests/battery_fit/common/views.py`: `tess`, `project` (flat-shaded painter's projection in matplotlib, same camera and scale per variant), `draw_section`; `a_section.py`.
- `tedx_build.py` l.1028-1066: matplotlib plan + side 3-view from the outline polygons. `product_rev14.py`: `actor`, `render(actors, cam, path, ortho=)` (VTK offscreen, shaded), `drawing()`. `tedx_guide_renders.py` (VTK + PIL labels), `tedx_wiring_diagram.py` (matplotlib), `svg_logo.py` `logo_cutter` (SVG -> B-rep).

**(e) STL export.** `scripts/stl_clean.py`: `export_watertight(shape, path, lin=0.02, ang=0.1)`, `mesh_shape`, `clean(mesh, ref_volume)`, `clean_file(src, dst, ref_volume)`, `_fan_fill`; module knob `MAX_HOLE_AREA`. Wrapper with fallbacks: `stl_out()` inside `tedx_build.main` (l.880-899). Needs trimesh.

**(f) Wall / printability.** `tedx_audit.py`: `thickness(mesh, n=6000)` (ray-cast wall thickness on the STL; gate 0.85 mm), `cylinders`, `has_hole`. `tedx_print_audit.py`: `mesh_stats` (bed fit 256 x 256 x 250, bed contact, overhang > 45 deg, floating-slab and `sublayer_mm2` gates), `slice_part` (OrcaSlicer CLI, presets in `reports/tedx/slice/presets_generic/`), `parse_gcode`. `hole_inventory.py` `inventory(shape)` (every hole axis + ligament), `audit_holes.py` (registry from the layout).

**(g) Mass / CoM / tipping.** `tedx_build.py` l.754-792: hand mass list (7 point masses), CoM, kickstand support polygon margin, hinge torque, leg bending. `tests/battery_fit/common/metrics.py`: `filament_cm3(vol, area)` (1.6 mm skin + 15 % infill), `tipping(mass_items, ...)` (flat and 10 deg slope margins), `envelope_metrics`. `calc_rev10.py` `mass_tipping(P)`; `audit_p1_extra.py` (3D tipping angles, kickstand loads). `tedx_fea.py` (CalculiX via text-to-cad; keep meshes < 40k elements).

**(h) Wing (B) mounting in TEDx.** `tedx_layout.py` l.240-279, `tedx_build.py` l.422-425 (finger on the ear), l.546-552 (finger slot, seal-band pass), TEDX_DESIGN 10.2 / 6.4. A has an "ear" each side (40 wide, x A_HALF..A_HALF+40, y TY -37.4..-1.5). The wing drops on from behind 12 mm low and slides 12 mm +y (`SLIDE`): an Anderson Powerpole PP15/45 pair mates along +y inside the ear (engage 7.9 mm), and a printed finger enters a slot in the wing. Only lock: one M3 x 10 CSK through the wing lid into an M3 x 5.7 insert in the finger (4.0 mm of thread); without its lid a wing slides off when upright. Slide clearance 0.4, seam 0.6. No magnets anywhere in the TEDx build.

## 3. Real-world dimensions v2 must respect

| Item | Value | Where stated |
| --- | --- | --- |
| Starlink Mini | **260 across x, 299 along y**, 36.7 thick overall; sky face z +6.6; bbox x +-130.01, y +-149.51, z -30.11..6.56; bottom edge y -149.5 | CLAUDE.md:326; TEDX_DESIGN.md:163; `reports/dish_interface.json:4` |
| Recess | flat floor z -6.46 (dish 13.02 thick there); trapezoid about 90 wide at the port end to 245 at the bottom edge, about 150 long; v41 outline (+-43.5, -2) .. (+-120, -149); flank walls 21 tall at the port end, 10 at y -60, 4 at y -120; lips overhang 5.7-6.3 mm from y -4 to -56 at h 10..18.5; raised back beyond the flanks about 5.3 (x 100-130); pyramid apex z -30.1 at (0, +15) | CLAUDE.md:327-332; TEDX_DESIGN.md:164-172; `tedx_layout.py:55` |
| Latch divots | 19.3 x 3.1, 1.96 deep, at (+-23.55, -43.17) and (+-41.34, -73.06) | CLAUDE.md:333; `dish_interface.json:650` |
| Mini DC jack | round opening at **x +7..+14** (centre +10.5), centre f 6.5-7.1, in the recess top wall (y +12.5) facing -y | `tedx_layout.py:116`; TEDX_DESIGN.md:554 |
| Mini Ethernet port | **13.0 x 10.1 tunnel at x -17..-4, f 2.2..12.5** (measured in the STEP at y 12.6..22); only a slim-boot plug enters | `tedx_layout.py:126` |
| Starlink DC plug | 34.45 long overall, overmold up to 13.5 dia; jack is 5.5 x 2.5 (cable bought is listed 2.1: purchase check); cable OD 4.5 (A), bend R 13.5 | `tedx_layout.py:32,71,121,237`; TEDX_DESIGN.md:109,444 |
| RJ45 plug + boot | 12.4 x 9.6 section, 34.5 behind the dish's port wall; plug 11.7 x 8 + latch; at the Pi end 26 long | `tedx_layout.py:124,130,141` |
| Plug well / window | well x -27..26, y -40..-5, f 0..12; `PLUG_WINDOW` half-width 18.3 to f 15 through A's top wall | `tedx_layout.py:32,113`; `tedx_build.py:477-489` |
| Pi 5 stack | envelope **62 x 92 x 42.5** on 2.5 posts (Pi 85 x 56, ports 3 past the edge, FFC loop 4 at the PCIe end; **NVMe Base Duo** 87.5 x 56 under it on 12 mm standoffs (A: retailer listings, not measured); Witty Pi 5 HAT+ on 11 mm standoffs, 65 long, so the last 23 mm (USB / RJ45 end) tops out 40 above the floor datum) | `tedx_layout.py:42-46` |
| Pi holes / ports | M2.5 on **58 x 49**; one diagonal M2.5 x 4 inserts (4.0 hole), the other 5.6 x 3.0 head pockets; USB stacks at x +1.1 and +19.0, RJ45 at x -17.8 from the board centre line; USB-A straight plug needs 40 incl. first bend | `tedx_layout.py:47,132-146`; TEDX_DESIGN.md:131,431 |
| Heat-set inserts (CNC Kitchen) | M3 x 5.7: **4.0 hole, 7 deep + 3.2 tip hole 4 deeper**; M2.5 x 4: 4.0 hole; M4 x 8.1: 5.6 hole (5.6 x 9-10 used); set at 230 C in PETG | `tedx_layout.py:62`; `tedx_build.py:296`; TEDX_DESIGN.md:130-132,632 |
| Printer | Bambu P1P, 0.4 nozzle, bed **256 x 256 x 250**; generic grey PETG; min wall 0.85, slide clearance 0.4, dish clearance 0.4 | `tedx_layout.py:58-60` |
| CU-K157 | **137 x 110 x 28**, 12.8 V 6.6 Ah 84.5 Wh, 4S2P 26650; mass 880 g (brief) vs 751 g (vendor); **7 A PCB + 7.3 A polyswitch; max charge 3.4 A through a SEPARATE charge pair**; three 203 mm lead pairs (charge, discharge 18 AWG, fuel gauge 26 AWG); **wire exit edge UNKNOWN**; corner chamfer 1.0 (A); UN38.3 per vendor title | `tests/battery_fit/batteries.json:87-131` |
| Other bought parts | Powerpole pair 15.8 x 7.9 x 24.6, mated 41.2; WAGO 221-415 29.9 x 18.6 x 8.3; fuse holder 50 x 17.2 x 29.2; Relay 3 Click 57.15 x 25.4 x 17 + 22 jumper room; BME688 25.5 x 17.6 x 4.6 (the fitted one is a Waveshare board, CLAUDE.md 19 Nov); 12 mm pushbutton 18 deep; vent cap 17 dia | `tedx_layout.py:69-72`; TEDX_DESIGN.md:428-444 |
| Battery actually bought | 4 x BatterySpace LF-H1P6S4R2WRH-V1, 110 x 39 x 71 nominal (worst 111.6 x 39.6 x 72.5), 12.8 V 4.5 Ah, 500 g | `tedx_layout.py:41,50`; TEDX_DESIGN.md:74 |

Frames: TEDx uses f = mm above the recess floor, z = -6.46 - f. v41 uses h = mm above the adapter plate top, z = -9.5 - h (f = h + 3.04). Do not mix them.

## 4. Baseline

**Recorded results (files on disk, not re-run in place):**

| File | Date | Result |
| --- | --- | --- |
| `reports/tedx/checks.md` | 18 Nov 22:39 | **96 checks, 0 failures** (CLAUDE.md says this file was last written by a later redesign build run; it matches the 19 Nov Ethernet-slot layout, `tedx/layout.json` 18 Nov 22:34 contains `eth_plug_dish`) |
| `reports/tedx/numbers.json` | 18 Nov 22:39 | width 305.8, length 179.6, back 80.0 above the recess floor (93.0 behind the sky face, 96.3 with stand plate), wing back 56.93, hang 31.6 below the dish edge, 22.9 past each dish side |
| `reports/tedx/AUDIT.md` | 13 Nov 17:00 | 58 audit checks, 0 failures (quotes the build at 93 checks); stale against the 18-19 Nov changes |
| `reports/tedx/PORT_AUDIT.md` | 13 Nov 17:06 | 64 checks, 0 failures; not re-run after the Duo / Ethernet changes |
| `reports/tedx/print_audit.md` | 10 Nov 21:36 | 16 plates, all fit and sliced (887 g, 33 h 23 min); superseded by later re-slices |
| `reports/tedx/WIRING.md` | 18 Nov 19:48 | 28 wires routed, 0 with no path; 1 wire touches something; the relay-side ear route is known not to prove a real wire (CLAUDE.md 19 Nov) |

**Can `tedx_build.py` be redirected?** No option and no env var: `ROOT = product_rev14.ROOT = Path(__file__).parent.parent`, and it writes `step/tedx/`, `stl/print/tedx/`, `reports/tedx/{checks.md,numbers.json,img/}` under ROOT unconditionally. It was therefore NOT run in place. Because ROOT follows the script's own location, an unmodified copy can be run from a scratch tree: `scripts/*.py`, `tedx/layout.json`, `references/Starlink_G4_Mini_Dish.stp`, the three v41 STEPs, `reports/dish_heightfield.npz`, `rev14/`, `assets/` were copied to `/private/tmp/claude-501/-Users-sandhyakothuri-dome-dome-cad/7769af84-ae33-4592-b072-d165c798f921/scratchpad/baseline/` and the copy was run there once (no repo file touched).

**Scratch run result (28 Nov 2026):** exit 0, **96 checks, 0 failures**, 419 s wall, about 1.06 GB peak memory. Its `checks.md` is identical to the recorded `reports/tedx/checks.md` and its numbers match `numbers.json` (width 305.8, length 179.6, back 80.0, hang 31.6). It wrote 17 STEPs and 15 STLs in the scratch tree only; no file under the repo's `step/`, `stl/`, `tedx/`, `reports/` or `scripts/` changed (checked by modification time). Three STLs came out **not watertight**: `tedx_wing_base`, `tedx_wing_L_base` (12.2 mm2 hole) and `tedx_coupon_wing_notch` (9.6 mm2), the known OCC meshing failure on the 16 Nov wing solid; the STEPs are valid single solids. Log: `/private/tmp/claude-501/-Users-sandhyakothuri-dome-dome-cad/7769af84-ae33-4592-b072-d165c798f921/scratchpad/baseline/build.log` (scratch, not durable).

**Environment:** `.venv/bin/python -c "import cadquery; print(cadquery.__version__)"` -> `2.8.0`. Importable: matplotlib 3.11.2, numpy 2.5.4, ezdxf 1.4.5, trimesh 5.2.0, OCP 7.9.3.1, scipy 1.18.1, vtk, PIL. Not installed: shapely. 8 GB Mac: one heavy CAD process at a time.

**Caveats for any future baseline:** the scripts and `layout.json` carry the old (wrong) Southco hinge geometry, the old ear and + on top of the WAGO piles; the on-disk stand STEP / STL are patched by `tedx_stand_hinge_fix.py`, and the wing base STLs are trimmed meshes (0.02 off the STEP). A fresh build does not reproduce the printed set.

## 5. Contradictions between the repo and the v2 decisions

1. **Dish axes.** The dish is 260 across x and 299 along y (the battery-fit brief had them swapped, `tests/battery_fit/summary.md` section 0). A 200 wide A leaves 30 mm each side to the dish edge; a 19 mm B pack plus its wall each side fits inside 260 only if the dock adds under about 11 mm per side.
2. **A 200 x 145 rectangle does not fit inside the recess.** The recess is a trapezoid, half-width 43.5 at y -2 growing to 120 at y -149; it is only 200 wide below about y -92 (flank foot extrapolated from `dish_interface.json`) to y -110 (v41 outline). A rectangle 200 wide starting near the ports must ride over the flank walls (21 mm tall at the port end, 10 at y -60) and the raised back, or sit low and hang below the dish edge (v5 hung 160 mm below). With 37 mm total depth there is no room to clear a 21 mm flank. The position along y has to be decided from the heightfield first.
3. **Pi stack is taller than the box.** Pi 5 + NVMe Base Duo + Witty Pi is 42.5 tall on 2.5 posts (stack top 50 above the recess floor in TEDx). A 37 mm outer depth cannot hold it, with or without the 28 mm K157 beside it. Either the Witty Pi / Duo goes, or the depth grows.
4. **Plan fit is marginal.** K157 110 across + Pi 62 across = 172 (fits 200), but K157 137 along y in a 145 outer box leaves 8 mm for two walls, clearance and lead bend room (battery-fit rule: 11.7 mm past the exit face for 18 AWG). K157 wire exit edge is unknown.
5. **Battery bought vs v2.** The kit that exists has 4 x LF-H (110 x 39 x 71), not a K157. No K157 is recorded as bought. A "BatterySpace 12.8 V 4.5 Ah, 132 x 109 x 19" B pack appears nowhere in the repo: 12.8 V 4.5 Ah is the LF-H's rating, but its size is 110 x 39 x 71. The B pack part number and datasheet are needed.
6. **K157 electrics.** 7 A PCB (peak load 5.5 A; polyswitch about 5.2 A when hot), separate charge and discharge pairs, back-feed risk in parallel (summary.md section 5). Mixing a 6.6 Ah K157 with 4.5 Ah B packs in parallel is not covered by any repo rule ("same battery everywhere" was the test rule).
7. **Magnetic docking.** The only magnetic design (B v11, CLAUDE.md 7.3-7.4) used a placeholder 8 x 20 pogo connector that was never sourced, and records that 4-8 N magnets do not hold a 0.75 kg pack hanging; TEDx used a 12 mm slide + Powerpole + M3 screw. A side-wall magnetic dock has no verified connector, pull force or shear support in the repo.
8. **Ethernet to the dish.** TEDX_DESIGN.md:277 says the Pi joins the Mini's WiFi; CLAUDE.md 19 Nov reverses that (the Pi's one radio hosts the camera-trap hotspot), so the cable exit "up into the recess" must pass **both** the DC cable and an RJ45 (slot 11.5 x 28 in TEDx), and the DC jack is at x +10.5, Ethernet at x -17..-4.
9. **Kickstand / hinge.** v2's list has no stand. TEDx has a fold-out back plate on two Southco E6-10-224R-50 hinges on A's ears, and `tedx_layout.py` still has that hinge wrong (holes, axis height). If v2 keeps a stand, nothing in the scripts is correct for it; if not, the ears go.
10. **Ports.** TEDx ports are on A's bottom face under the Pi: M12 PV plug (plain 12.2 hole, not an MC4 pair), two vents, 12 mm pushbutton, IP67 USB-C. v2 names MC4 pair, button, M8 and IP67 USB; no M8 part, MC4 panel part or their hole sizes exist in the repo, and v2's list has no vent (sealed-box rule, CLAUDE.md section 1). Down-facing ports hit the table on a stand (`CABLE_MAX_TILT` logic in P1).
11. **Rounded box vs current style.** TEDx is explicitly "no rounds, 45 deg chamfers" (`tedx_layout.py:33`, `R_IN/R_OUT/R_BACK = 0`); `product_rev14.py` has `rrect_prism` / `outline_prism` for rounded plans.
12. **Open hardware facts.** Relay does not switch on GPIO 8 (cause not found); the sensor is a Waveshare BME688 at 0x76; Starlink DC cable plug 2.1 vs 2.5 pin was a purchase check. `bom/` is rev13 and stale.
