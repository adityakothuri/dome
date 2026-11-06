# Dome P1 rev10 sanity audit: checkpoint 1 (inventory and plan)

## Context
Adi asked for a full pre-order audit of Dome P1 rev10 (CAD, print files, BOM, wiring, plus FEA) before parts are ordered and printed for TEDxBoston (about 24 Nov 2026). The brief is `~/Downloads/dome_p1_rev10_audit_prompt.md`. It is an audit only: no rev10 source is edited. Every output goes under `reports/rev10/audit/`. There are four checkpoints, and I stop for an OK after each one. This file is checkpoint 1.

## Ground rules for executing it
- **Do not overwrite rev10.** `scripts/build_rev10_cq.py` writes straight into `step/rev10/` and `stl/rev10/` (via `STEP10`, `STL10` and `build_v52_cq`'s `STEP_OUT`/`STL_OUT`). The rebuild check uses a wrapper, `reports/rev10/audit/scripts/rebuild_check.py`, that imports the builder, points those globals at `reports/rev10/audit/rebuild/`, and calls `main()`. Before it runs, `git status` must be clean, and I check again afterwards that `step/` and `stl/` have not changed.
- Run everything with `.venv/bin/python`. FEA runs in its own conda env (below), so the CadQuery venv is left alone.
- Reuse the existing helpers rather than rewriting them: `rev10_layout.py` (ZONES, `zone_h`), `rev10_parts.py` (`bought()`, `zones()`), `audit_rev10.py` (`check`/`load` pattern), and the mass and tipping numbers in `calc_rev10.py` (`mass_tipping`). I read their outputs and recompute independently where the brief asks for that.
- Commit to the current branch `p1-rev10` after each checkpoint: only `reports/rev10/audit/**`, with the attribution lines.
- No claim of a pass without a run. Anything not run goes into the "could not run" list along with the reason.

## 1. Inventory (found)
| Group | Files |
|---|---|
| Source of truth | `rev10/layout.json` (meta, plate, sensor_vent, sensor_chamber, components, wire_zones, ports, electrical, masses_g, thermal) on top of `scripts/layout_p1.py` (rev9 table) |
| Scripts | `scripts/rev10_layout.py`, `rev10_parts.py`, `build_rev10_cq.py`, `audit_rev10.py`, `calc_rev10.py`, `assemble_rev10.py`, `draw_rev10.py`. Inherited builders: `build_p1_cq.py`, `build_v53_cq.py`, `build_v52_cq.py`, `build_A_v41_cq.py` |
| STEP (13) | `step/rev10/`: a_shell, a_cover, adapter, well_cover, heat_plate, stand_bar, stand_panel, b_side_r/l, b_side_r/l_lid, `dome_p1r10_assembly.step` (dish frame), `Dome_P1_rev10_full_assembly.step` (ground pose) |
| STL print (11) | `stl/print/rev10/`: the 10 printed rev10 parts plus `dome_A_v41_release_key.stl`. The release key has **no rev10 STEP**: it comes from the v41 source and gets flagged under A1 |
| BOM | `BOM.md` (root, 290 lines, the full one) and `BOM.pdf`. `reports/rev10/BOM.md` (96 lines) **differs**: I diff the two and treat root `BOM.md` as authoritative unless told otherwise |
| Reports | `reports/rev10/`: components_research, VALIDATION, validation_checks, clearances_rev10, CALCULATIONS, calc_tables, calc_numbers.json, print_list_rev10, CAD_CHANGES, rev9_input_audit, `img/01..06` |

Already spotted, to confirm in checkpoint 2:
- BOM says 12 printed parts, but there are 11 STL files.
- The print list counts overhangs at >50°, but the brief asks for 45°.
- The heat plate has **no holes** for TEDx, so the boost is held only by a 0.5 mm adhesive pad (load case D8).
- The hinges go into **M4 x 4** inserts in a 6 mm bar and panel.
- The pack M4 x 6 insert gives at most 6 mm of engagement, against the 1.5d = 6 mm required.

## 2. Checkpoint 2: geometry, BOM, electrical (sections A to C)
Scripts go in `reports/rev10/audit/scripts/` and results in `reports/rev10/audit/checkpoint2_*.md` plus `img/`.

**A. Geometry**
1. Rebuild into the audit folder, then compare each part with `step/rev10/` (volume and bounding box within 0.1 %, plus face count). Flag anything that is mesh-only or can't be rebuilt: the release key (v41 source), and STL vs STEP volume for each print file.
2. Validity: `BRepCheck`/`isValid()`, solid count = 1, shell closed, no faces under 1e-6 mm², no free edges. One row per part.
3. Interference: an overlap-volume table for parts vs housing, parts vs parts, and parts vs zones (including the GV-5 zone, connector bodies, cable-bend zones and the Starlink DC plug body, 13.3 OD x 34.45). I import the assembly STEP, rebuild `bought()` and `zones()`, and add bend-radius zones where layout.json has none (min bend 5 x OD for 14/16/18 AWG silicone). Each zone I add is labelled as an audit assumption.
4. Clearances:
   - The brick lead gap (3.3 mm in CAD), measured with an 18 AWG lead (OD about 1.7 to 2.0 mm silicone) and its bend radius.
   - Pi stack height: Pi, 8 mm heatsink, 11 mm Witty Pi standoffs.
   - Switch, USB-C and RP-SMA depth behind the panel, against the ESTIMATE depths.
   - Sensor board, 25 x 25 in the 26.8 chamber, plus the Adafruit 25.5 x 17.6 case.
   - Vent cap in the 22 mm hole.
   - Tool access: hex key and screwdriver modelled as cylinders (2/2.5/3 mm keys, shank plus a hand-clearance cone), swept along each screw axis in assembly order, and intersected with everything already fitted at that step.
5. Printability, with each STL in its print orientation:
   - Wall thickness by ray casting from the faces (flag under 1.6).
   - Overhang faces past 45°, and bridge spans over 15 mm (horizontal downward faces, span = the shorter in-plane extent).
   - Insert holes: M3 4.0, M4 5.6.
   - Boss wall: checked against both readings of "1.5 x insert OD" (boss OD ≥ 1.5 x insert OD, and the wall ≥ 0.5 x OD). Both are reported, and I ask which one is meant.
   - Features loaded across layer lines are marked from the print orientation.
6. Fasteners: every screw axis in the CAD is listed against BOM section 8 (qty, length). Stack-up gives engagement (at least 1.5d into the insert), bottoming and poke-through.
7. Seals: cord groove section vs 1.5 cord (squeeze %, fill %), continuity of the groove path (closed wire, corner radius ≥ cord bend), and a seal path for every port.
8. Mass and CG:
   - Masses: CAD volume x ASA density x print-fill factor (from layout.json), plus datasheet masses (brick 816 g, Mini 1.10 kg, RSDW60F 38 g, Pi stack per layout).
   - CG, then tipping on the kickstand at 20/35/40°, flat and on a 10° slope, front and side, as support-polygon margins and tip angles.
   - Cross-check against `calc_rev10.py` (least margin 39 mm).

**B. BOM**
1. CAD ↔ BOM matrix (qty for screws, inserts, fuses, Powerpole housings and contacts, roll pins).
2. Live stock and lead time from the web for: BatterySpace 266 (LFP-4S2P-14A), RSDW60F-24 (OnlineComponents, Digi-Key, Mouser), TRACO TEN 60-2415WIN, Southco E6-10-220-50.
3. Discontinued parts: Relay 3 Click at Digi-Key, Mouser and MIKROE.
4. Re-add the line items (ranges) and compare against the $1,040 to $1,170 total.

**C. Electrical**
- Diagram file `reports/rev10/audit/schematic.svg`, generated from a small Python netlist (a Graphviz-free SVG via matplotlib so nothing gets installed), with the fuse map, wire gauges and signals.
1. Wire vs fuse: silicone-wire ampacity at 60 °C ambient for 14/16/18/22 AWG, with sources. I also check the unfused brick lead upstream of the main fuse (protected only by the PCM) and the 22 AWG relay/remote line.
2. Worst-case currents:
   - Boost input at 60 W out, datasheet efficiency, battery at 9.2 V cutoff (and 10 V).
   - Boost OLP up to 135 %.
   - Starlink boot.
   - Pi 5 + SSD + USB peak through the Witty Pi.
   - Fuse time-current curves (Littelfuse ATO) for nuisance blowing.
3. Brick PCM 14 vs 16 A against the summed worst case. Parallel bricks at mismatched SOC: inrush through about 2 x 10 A fuses, wire and contact resistance, LiFePO4 OCV curve. Charger at 5 A through the 10 A fuse.
4. RSDW60F-24 datasheet: input range, remote on/off logic and levels, required external capacitors (the BOM's 220 µF / 100 µF against Mean Well's recommendation), derating at 55 to 60 °C, minimum load.
5. Starlink control truth table: Pi off, Pi crashed, booting (GPIO8 pulled high), and running. Checks:
   - which Relay 3 Click relay the jumper actually drives (RE1 = RST, RE2 = CS); GPIO8 is SPI CE0, which is CS on a mikroBUS shield
   - polarity of the MOSFET driver on the click
   - inversion relative to SPARROW's active-low GPIO8
   - coil energy over the schedule
   - fail-safe intent, which goes to Adi as a question
6. Witty Pi 5:
   - VIN 6 to 30 V and the KF350 terminal rating against the 5 A fuse
   - the GPIOs it reserves (GPIO4, the I2C bus, any others from the manual) against the relay jumpers
   - button and LED pins for the IP67 switch, and the LED voltage (MAV0120 12 V ring)
7. Polarity: read the Powerpole housing positions (red/black z order) from the CAD for A's corners, both packs and the charger lead. I describe what happens with a reversed pack: Powerpole genders and the physical keying of the sleeve, and whether a fuse clears a reverse parallel connection before damage.
8. Runtime: usable Wh (84 x 3 x DoD x efficiency chain) for always-on and the upload schedule, against the BOM's 228 Wh / about 5 h / 17 to 26 h.
9. Thermal: sum of losses (boost at datasheet efficiency, Pi, Witty Pi loss, relay coil, SSD) and a 1-D conduction and convection network through the 3 mm plate and the ASA walls. Compared against 60 °C air, ASA HDT and the 45 °C charge limit. Cross-checked against `calc_rev10.py`'s thermal case.

## 3. Checkpoint 3: FEA (section D)
**Toolchain (Adi chose this):**
- `brew install micromamba`
- `micromamba create -p reports/rev10/audit/fea/.env -c conda-forge calculix gmsh python-gmsh meshio pyvista numpy matplotlib cadquery-ocp?` (OCP only if a STEP sub-cut needs it there; otherwise the sub-models are cut in `.venv` and exported as STEP).
- If conda-forge has no osx-arm64 `calculix`, I'll report it and ask before using the osx-64 build under Rosetta.
- Justification: CalculiX is an established open solver with an Abaqus-style input deck, and Gmsh reads STEP directly.
- The env is git-ignored. `fea/run_all.sh` re-runs every case.

**Pipeline:** sub-model cut from the real rev10 STEP (`.venv`, CadQuery) → Gmsh second-order tets (C3D10) with local refinement at the region of interest → `.inp` written by Python (material, BCs, loads, `*STATIC`) → `ccx` → `.frd` parsed with meshio or a small reader → von Mises and displacement plots (PyVista off-screen) with the peak marked, the print Z arrow, and the deformed shape with its scale stated. Three mesh levels per case, iterated until the peak stress changes by less than 10 %, and the table is reported. Singular corners and point loads are excluded or averaged over a stated patch.

**Materials:**
- ASA from a real filament TDS, cited: Polymaker PolyLite ASA, or Prusament ASA, which gives XY and Z values. E, ν, σ_t, HDT.
- Z strength is 50 % of XY unless the TDS gives one.
- At 60 °C: E and σ scaled from the TDS or a cited DMA curve, otherwise stated as an assumption (about 70 %).
- 6061-T6 from the ASM/MatWeb values.

**Load cases**, each with a hand calculation within about 2x:
1. Kickstand on a table. Kit weight distributed over the panel and the tail edge from the tipping solution, plus a 20 N side bump at the dish top. Model: stand panel, bar and the cover strip with the M3 screws.
2. Hinges. 2.3 N m (plus the holding torque at 40° from the CG) into the M4 x 4 inserts. Insert pull-out (cited insert pull-out data for ASA, or boss shear-out by hand) and boss stress.
3. Adapter latch:
   - snap-in strain on the cantilever, using the 1.46 mm deflection (or the tooth height) as a displacement BC, against ASA's allowable strain
   - holding A + 2B hanging from the Mini at 3 g through the rails, nose blocks and teeth (load shared per the v41 contact model, and the conservative "teeth only" case too)
4. B pack attachment. Pack weight x 3 g through the M4 x 30, boss, insert and pack wall, plus a 50 N pry at the far end (dovetail reaction and screw tension).
5. Tree, wind at 20 m/s. Cd 1.2 for a flat plate (plus a 2.0 upper bound), area 0.299 x 0.259 m², ρ 1.2. That gives about 22 N (Cd 1.2), applied with the moment arm. Load path: dish → adapter teeth and rails → A shell; strap reaction stated.
6. Drop equivalent: 10 g static on each brick (816 g → 80 N) onto its supports: A's top floor and VHB, and the pack floor and lid screws. Labelled as a rough equivalent.
7. Cover and seal. Cord compression force (silicone 50 to 70 Shore A, force per mm at 20 % squeeze from a cited O-ring guide) as a pressure on the cover between the 8 M3. Cover bending: does the gap between screws open more than the squeeze margin?
8. Heat plate and boost. The boost hangs from the adhesive pad at 10 g. Pad shear and peel stress vs the 3M 8805 datasheet, and the plate's MS-polymer bond line.
9. Added: **insert installation and torque**. M3 screw tightening torque (0.5 N m) giving a preload into the cover bosses, and creep at 60 °C as a note. Reason: preload on ASA bosses relaxes when warm, and that is the seal mechanism in case 7.

For each case I report: BC/load picture, peak von Mises with its location, SF in XY and Z at 23 and 60 °C, max displacement and whether it matters, the convergence table, the hand calculation, and Pass ≥ 2 / Marginal 1.5 to 2 / Fail < 1.5.

## 4. Checkpoint 4: final report
`reports/rev10/audit/audit_report.md`:
- verdict paragraph
- findings table (ID, area, finding, evidence, severity BLOCKER/MAJOR/MINOR/NOTE, fix), sorted by severity
- FEA summary table
- open questions
- checks not run, with reasons
- sources with URLs

Optional fix prototypes go in `reports/rev10/audit/proposals/` (copies only). Then stop.

## Verification
- `git diff --stat main..` after each checkpoint touches only `reports/rev10/audit/`, and a hash of `step/rev10/*` and `stl/print/rev10/*` is the same before and after.
- Every audit script re-runs from a single command (`reports/rev10/audit/run_checkpoint2.sh`, `fea/run_all.sh`) and regenerates its markdown.
- FEA solver sanity: a cantilever benchmark (rectangular ASA beam, tip load) against beam theory within 2 % before any real case.

## Questions to raise along the way (not blocking)
- Which BOM is authoritative (root `BOM.md` vs `reports/rev10/BOM.md`)?
- Meaning of the boss rule "1.5 x insert OD".
- Intended Starlink fail-safe: off when the Pi is down, or on?
