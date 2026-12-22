# Dome A and B: production document

> **Current work (22 Dec 2026): the v2 flat kit. Start at [`../HANDOFF.md`](../HANDOFF.md).** Everything below is the TEDx kit and older designs.

> **TEDx build ground truth (10 Nov 2026): [`TEDX_DESIGN.md`](TEDX_DESIGN.md).** It is the master CAD brief: A with 2 x BatterySpace LF-H1P6S4R2WRH-V1 on edge beside the Pi, two slide-on wings with 1 LF-H each, a fold-out back-plate kickstand (section 21), no boost, no GV-5 in this print, relay NC (GPIO 8 HIGH = Starlink off, F5 5 A), only the purchased parts, every size from datasheets (section 15). Where anything below disagrees (rev10-rev13 boost, glands, battery lock, ports, kickstand panel, rev14 concepts, `print_P1P_PETG/`), TEDX_DESIGN.md wins; its section 14 lists every conflict. Built and sliced as `tedx-2`: `scripts/tedx_layout.py` -> `tedx/layout.json` -> `scripts/tedx_build.py` (91 checks, incl. worst-case battery and the same with the print 0.2 mm tight) -> `scripts/tedx_fea.py` -> `scripts/tedx_print_audit.py` -> `scripts/tedx_audit.py` (59 checks); plates in **`print_tedx_P1P/`** (P1P, PETG, 923 g, ~35 h with coupons and the battery gauge `00g_pack_gauge` from `scripts/tedx_gauge.py`: try it in all four pockets before the packs arrive, `Dome_Construction.md` 3b). Build guide: [`Dome_Construction.md`](Dome_Construction.md) -> **`Dome_TEDx_Build_Guide.pdf`** (`scripts/make_tedx_guide_pdf.py`; parts check, P1P print settings, assembly with pictures). 12 Nov: `print_tedx_P1P/` now holds the **quality** plates (Adi, 12 Nov: quality only where it shows. 0.10 mm on the wing bases, all lids, the stand and their 3 coupons via `scripts/tedx_quality_slice.py`; the A base, adapter, cover, key, gauge and A-base coupons at 0.20 mm; about 63 h, 980 g; unprinted, coupon 00e is the go / no-go). **Filament is generic grey PETG, not Bambu PETG Basic** (Adi, 12 Nov): all plates in both folders are sliced with `reports/tedx/slice/presets_generic/` (Generic PETG @BBL P1P: 255 C, bed 80, max flow 12 mm3/s, fan 40-90 %); the original 0.20 mm set is in `print_tedx_P1P_fast_0.20/` (about 35 h). Pi posts changed in CAD 12 Nov (nothing was printed): one diagonal has M2.5 inserts (M2.5 x 6 through the NVMe Base), the other has 5.6 x 3.0 pockets for the heads of the NVMe Base's long bolts (`PI_POCKET`, `derived.pi_insert` / `pi_pocket`); four insert posts could not be assembled. `pi_setup/` holds the Witty Pi 5 deb and Pi setup / test scripts. 13 Nov (TEDX_DESIGN 15.5c): A's top wall had no opening for the Starlink plug and the DC slot was over the Ethernet port (the round DC jack is at x +10.5); fixed with `PLUG_WINDOW` in the A base and a well **cap** that stands on A's floor; build is 93 checks; `01_A_base` and `08_well_cover` re-sliced, the adapter (already printed) unchanged. Later 13 Nov (15.5d): `scripts/tedx_port_audit.py` (64 checks) and `scripts/tedx_wiring_cad.py` (28 wires routed and checked in the real geometry, cut list in the guide's step 10, drawn in Fusion by `scripts/fusion/tedx_electronics_in_fusion.py`); the relay's terminals take wires from the board's end, so A's top wall has a 2.9 mm `RELAY_POCKET` and the relay is wired on the bench with 18 AWG; `PLUG_WINDOW` passes a 13.5 mm plug; fuse-holder leads are 90 mm, not 102. Adi: no layout redesign (wing batteries stay flat). 16 Nov: the A base is not hidden (port wall and the top 15 mm of its side walls show), so `print_tedx_P1P/01_A_base` is now the 0.10 mm quality slice (27 h 21 min, 303 g; set is about 80 h, 995 g); the 11 h 0.20 mm one stays in `print_tedx_P1P_fast_0.20/`. 13 Nov: the release key strung twice because its print STL had the tines 1.5 mm above the bed; `tedx_build.py` now exports it tines down and `10_release_key` is re-sliced with the standard preset (24 min; unprinted). 14 Nov (Adi, after a 27 h quality A base was lost to a tangled spool: no time for quality): **`print_tedx_P1P/` is now all 0.20 mm standard plates** (same files as `print_tedx_P1P_fast_0.20/`; about 35 h, 940 g); the 0.10 mm quality plates moved to `print_tedx_P1P_quality_0.10/`. 15 Nov: the printed stand's two hinge heads came out as string: they start 3 mm above the bed and `09_stand` had no supports. `scripts/tedx_stand_coupon.py` now slices it with preset `petg_plain_sup` (supports from the bed, none in the logo) and writes `00h_coupon_stand_hinge` (one head, 37 min; unprinted); the print audit's floating-slab gate was rewritten to catch this. Same day (Adi: bigger logo): the stand's logo is 100 mm wide, not 64 (`LOGO.a_w` in `tedx_layout.py` and `layout.json`); only the stand STEP / STL were patched and re-sliced, `tedx_build.py` and the audits were not re-run. Later 15 Nov: the supported coupon held but its faces were rough, so the stand's rail ends and hinge heads now reach the plate's outer face (45° ramp to each hinge, same swing envelope; `leg_solid` in `tedx_build.py`, 93 checks pass, logo 100 mm built natively). `09_stand` (2 h 54 min, 105 g) and `00h` are sliced with `petg_plain`, no supports, floating-slab gate 0; unprinted. Only the stand STEP / STL and the assembly STEP were kept from that build run; FEA and the other audits were not re-run. 16 Nov (Adi: wing undersides deformed, adapter face shoddy; keep the design): the wing's underside flat over the recess floor was 0.1 mm above its bed face (dish cut 0.5, prism 0.4) and printed on layer 2 as a bridge in the air; `shell_part` now starts the wing at 0.52 (93 checks pass). OCC cannot mesh the new wing solid, so the wing base print STLs are the previous meshes trimmed 0.1 mm (bottom at 0.5; 0.02 off the STEP). `scripts/tedx_wing_slice.py` writes presets `petg_shell_smooth` (hybrid tree supports, 3-layer 0.2 mm interface, 0.2 gap, no brim) and `petg_plain_top` (top skin 40 mm/s, ironed) and re-slices `02`/`03` (5 h 7 min, 120 g each; later 16 Nov: first-layer fill slowed from 105 to 50 mm/s, nothing else changed), `07_adapter` (3 h 24 min, 67 g) and a new `00i_coupon_wing_hollow` (34 min, 10 g); all unprinted. The print audit has a sub-layer-step gate (`sublayer_mm2`). The wing's only lock is the M3 x 10 through the lid into A's finger insert (4.0 mm of thread), so a wing without its lid slides off when upright. 16 Nov battery re-check (no geometry change): `scripts/tedx_battery_gcode.py` measures the four pack pockets in the sliced g-code (`reports/tedx/battery_gcode.json`); it agrees with `tedx_battery_fit.py` within 0.15 mm (TEDX_DESIGN 15.5). 17 Nov (Adi: simplest possible guide, batteries arrive last, first time with heat-set inserts): `Dome_Construction.md` restructured into Phase 1 build (steps 0-12), Phase 2 full test on the bench supply incl. each wing fed through its pigtails (step 13), Phase 3 battery day with a per-pack health check and one-pack-at-a-time switch-on (step 14), use (15-17), then Reference R1-R11 (old Parts A and B and the wire table, unchanged content); new diagram `reports/tedx/guide/d05_insert.svg`; no CAD or plate change; the steps are untested by anyone. 17 Nov, later (the printed A base is unchanged and stays in use): Adi set M4 inserts in the ears' pad holes by mistake (they are plain 4.5 mm holes over hex nut pockets), removed them, and is fitting the nuts as designed in the now wider holes (pull test in guide step 3; untested). Guide step 2 now names those holes as not for inserts, and step 3 pulls each nut in with a screw. An ear redesign for a possible reprint (hollow reduced to a Powerpole tunnel under a 45° roof, pad holes 5.6 x 10 for M4 inserts, gabled wall opening) is saved as patches and a STEP / STL in `reports/tedx/ear_redesign_17nov/`: built twice (93 checks pass), first version sliced once (11 h 15 min, 307 g; the flat-lintel version still drew supports in the tunnel), second version not sliced, port / wiring / FEA audits not re-run, not applied to the scripts. 18 Nov: gluing the nuts proved too fiddly, so the hinges' fixed leaves go on at guide step 3 (nut on a card strip, M4 x 8 button heads, no glue). Checked the same day: the stand's hinge heads swing over the fixed-leaf screw heads, which `tedx_build.py`'s kickstand check does not model; the stand first touches a 2.2 mm button head at 105° open (a 3.1 mm pan head at 98°, a 4 mm socket cap at 91°), so the real range is 90-105° (dish 41-34° to the ground), not 90-120° with a stop at 122°. Only low button heads on the ear pads. **18 Nov, hinge error found on the real part:** `tedx_layout.py` has the Southco E6-10-224R-50 wrong. Catalogue p. 372, read from the drawing: each leaf's two holes are 17.8 apart (10 from the side edges) and the rows are 28 apart (14 each side of the axis), not 28 along the barrel at 8.9; the back is flat and the 10 mm barrel stands wholly on the other face, so the axis is 5.0 above the mounting face (f 65.43, not 61.93) and the hinge cannot be turned over (no stiff-direction choice; both directions exceed the 0.45 N m needed). One leaf has two arms round the barrel ends (goes on the ear), the other is plain with a web to about 10 mm from the axis (goes on the stand). Fix without reprinting A: Adi drills 3/16 in holes in the ear pads through the hinge as a template (true positions x 86.2 / 104.0, y -9.0) and uses M4 x 16 + washer + nut under the ear roof; the stand is patched by `scripts/tedx_stand_hinge_fix.py` (old insert holes filled, 45° web relief from 10.4 mm, new 5.6 x 9 insert holes at 14 from the axis: 10 deep left 0.4 mm over the block's outer ramp; logo re-cut 160 mm wide, Adi: bigger) and re-sliced as `09_stand` (3 h 0 min, 106 g; unprinted; in the g-code the four bores are empty, 5.58 mm, walled on every layer, no supports). Under the ear roof at the drilled positions the printed A base has 5.5 mm of solid, 34.8 mm of free height, and a 9 mm washer's rim is 21/24 on flat roof (3/24 over an old nut pocket, none in a wall). Later 18 Nov: the bevel under the hinge blocks now starts 11.5 mm from the axis (was 10.4, only 0.26 mm clear of the plain leaf's sloped block if that ends at 10.0, and Adi's photo puts its end nearer 10.9); it cuts about 0.3 mm into the insert bores' rims on the barrel side. `09_stand` is this version (3 h 1 min); `09_stand_v1_printing_now` is the 10.4 one Adi had already started. On the real axis the stand at 90-115° gives the dish 42-29° with the centre of mass 36-57 mm inside the base and 0.43 N m per hinge. Its swing check about the real axis: clear of A, lid, wing, the hinge's fixed half and any screw head to 115°, first touch on the fixed half at 119° (the earlier 105° screw-head limit was for the wrong geometry). `layout.json`, `tedx_build.py` (stand, ear pad holes, kickstand checks), `00h` and the FEA still carry the old hinge; the stand STEP / STL are the patched ones (`tedx_stand_pre_hingefix.step` is the old). 18 Nov, from Adi's photo: the board under the Pi is a Pimoroni **NVMe Base Duo** (87.5 x 56, 12 mm standoffs by retailer listings; Adi: assume 12, not measured), not the single Base (7 mm). `tedx_layout.py`: `PI` height 42.5 (stack top f 50), `PI_USB_END` (the last 23 mm of the Pi, not covered by the Witty Pi, tops out at f 40; the stack is two boxes, `pi_stack` to f 40 and `pi_witty` above), F6 moved from over the Pi to the top strip beside F5 (x -34.8..-17.6, upright), jumper and USB-plug zones raised 5. Re-run: `tedx_build.py` 94 checks pass, `tedx_wiring_cad.py` 28 wires route (F6 to Witty VIN is now a 77 mm run on a 90 mm lead); port audit, FEA and the guide's pictures not re-run; all STEP / STL files were put back afterwards (old-ear A base as printed, patched stand). **19 Nov, network (Adi: SPARROW's Pi must host the camera traps' hotspot, so 'the Pi joins the Mini's WiFi' in TEDX_DESIGN 277 is wrong for this kit: one radio):** Ethernet from the Pi to the Mini is back. Layout: the cap's slot (`dc_slot`) is 11.5 x 28 (was 8 x 20) for the DC cable plus an Ethernet patch cable, `starlink_cable_bay` to match, new zones `eth_plug_dish` and `eth_plug_pi`; the Mini's Ethernet opening measured in Starlink's STEP is a 13.0 x 10.1 tunnel at x -17..-4, f 2.2..12.5. `tedx_build.py` has two new rows (RJ45 + boot 12.4 x 9.6 x 34.5 from the dish port through the top-wall window under the cap; plug through the slot): 96 checks pass. Only `tedx_well_cover` STEP / STL and `08_well_cover` (25 min, 7 g; unprinted) were kept from that run. Not checked: the real cable's plug in the real Mini port (guide step 6 tests it first), the cable's bends above the cap (free space by the zones, no swept model), wiring CAD not re-run. 19 Nov (Adi's catch): a stacked WAGO 221's levers are covered by the one above, and the packs' black leads go into a -BUS WAGO on battery day, so each pile is now **+BUS underneath, -BUS on top** and is wired from the bottom up (guide steps 7 and 8a); `tedx_wiring_cad.py` still has + on top (lengths differ by about 8 mm). The front pile sits on the USB sockets' tops (f 38.7) and the rear on the Witty Pi, both lower than the layout's f 51. 19 Nov, later (Adi: 12 AWG on hand instead of 14): a 0.5 mm-grid passage check (shell + part boxes) found that the relay-side ear (layout x > 0) opens through A's side wall (y -9..-35) into the relay's jumper room, which the cradle closes on every side (end rails y -63.5..-61.5 and at the top wall, side wall x 44..45.2 to f 59, relay board as the lid); the only gaps out are about 0.8 to 1.6 mm. `tedx_wiring_cad.py` routes a zero-thickness line on a 2 mm grid and passed that ear's two wires along the 1.6 mm gap beside the board, so its '28 wires route' never proved a real wire there (any gauge). The other ear, the bus links and the wing pigtails pass with 2 mm of extra clearance, so 12 AWG (OD about 4.5) is fine there. Fix proposed to Adi, not yet done or confirmed on the part: a notch about 10 wide x 20 deep in the cradle's 1.2 mm side wall. 19 Nov, evening, A wired and powered from its two packs (Adi's report, on the SPARROW-configured Pi, host `sparrow`): Witty Pi answers at 0x51; the sensor is a **Waveshare BME688** (6-wire plug: VCC, GND, SDA, SCL to pins 1, 9, 3, 5; ADDR and CS left open), not the Adafruit board, and answers at **0x76** (chip id 0x61), so `pi_setup/test_kit.sh` and the guide's 0x77 are wrong for it; `gpio=8=op,dl` added to config.txt; the relay board has power but does **not** switch on `pinctrl set 8 op dh` (cause not found; RE1 voltage never measured). Adi accepted that for the demo: the relay rests with Starlink on and they unplug the dish to turn it off. Ethernet to the dish and internet not tested (dish indoors). `scripts/tedx_ear_repair.py` / `00j_ear_repair_plate` is an unused fallback (nut plate under the ear roof, M4 x 30 on the outer hole only; the inner hole needs M4 x 16-20). `reports/tedx/checks.md` was last written by that redesign build. `bom/Dome_P1_BOM.pdf` and `bom/bom.json` are the rev13 BOM and are stale for TEDx; the guide's Part A is the parts list. Fusion audit (section 22): rebuild the Fusion assembly with `scripts/fusion/` through the Fusion MCP after any geometry change.

Status as of 2 November 2026. **Building now: Dome P1** (simple printable prototype for the presentation around 23 Nov 2026; section P1). **Design line: Dome v53** (v52's adjustable wedge / kickstand, A sized for its real contents, two side packs that slide on from behind; section 0). Section 0b is v52 (superseded). Sections 1 to 15 describe the older line (**Dome A v42**, **Dome B v11**); their dish interface (v41), materials, connector spec and electrical rules still apply unless section 0 says otherwise. This file is the hand-off for continuing the work in Fusion 360 with Claude. It records what the product is, every dimension that matters, how each part is made and assembled, every decision taken so far (including what was tried and rejected, and why), and what is still unverified.

Everything in `step/` is real B-rep CAD generated by the CadQuery scripts in `scripts/`. The scripts are the parametric source; the STEP files are the hand-off geometry. The v40 and B v10 scripts were lost; v41 rebuilt the adapter and base (`scripts/build_A_v41_cq.py`), v42 the cap (`scripts/build_A_cap_v42_cq.py`), B v11 the packs (`scripts/build_B_v11_cq.py`). Run everything with `.venv/bin/python` (Python 3.12, CadQuery 2.8); the system Python is too new for CadQuery.

---

## P1 rev13 (9 Nov 2026): PETG on a Bambu P1P + Geologic DOME logo. (superseded for the TEDx build by TEDX_DESIGN.md, 10 Nov)

**Print:** open the plates in **`print_P1P_PETG/`** (01..11, sliced: P1P 0.4, PETG Basic, textured PEI; about 24 h 44 min, 702 g). How-to: `reports/rev13/PRINT_ON_P1P.md`. Audit: `reports/rev13/audit/audit_report.md`. BOM: `bom/Dome_P1_BOM.pdf`.

**Source and pipeline:**
- Source of truth: `rev13/layout.json`, rev12's plus `fixes13`.
- Pipeline:
  1. `build_rev13_cq.py`
  2. `audit_rev13.py`: 240 checks, 0 failures.
  3. `assemble_rev13.py`
- FEA: `FEA_REV=rev13 scripts/fea_t2c.py`.

**Changes from rev12:**
- **Material:** PETG, because the P1P has no enclosure and ASA warps. HDT is 65 °C against about 55 °C inside A on stage. Keep it out of sun and hot cars. The cover seal is not waterproof in PETG.
- **Logo:** `assets/logo/geologic_dome.svg`, converted by `scripts/svg_logo.py`.
  - Debossed 0.8 mm on the kickstand panel's outer face (100 mm).
  - Debossed 0.4 mm on each pack's outer side (90 mm). That leaves exactly 1.2 mm of wall; don't go deeper.
  - All other geometry is rev12's.
- Field units stay ASA / PA12.

## P1 rev12 (9 Nov 2026): rev11 + text-to-cad production audit fixes. (superseded by rev13 for printing)

**What to use:**
- **Print from `stl/print/rev12/`.** Every STL there is one watertight body.
- **Buy from `bom/Dome_P1_BOM.pdf`**, regenerated for rev12.
- **Audit:** `reports/rev12/audit/audit_report.md`.

**Printer:** Adi's printer is a **Bambu Lab P1P**. It is open-frame, so print the ASA shell and pack bases enclosed.

**Source and pipeline:**
- Source of truth: `rev12/layout.json`, rev11's plus a `fixes12` block.
- `scripts/rev12_layout.py` loads it on top of rev11_layout.
- Pipeline:
  1. `build_rev12_cq.py`
  2. `audit_rev12.py`: audit_rev10's 137 checks plus `audit_holes.py rev12`'s 94, 0 failures.
  3. `assemble_rev12.py`
- Optional, text-to-cad (run `source ~/dome/tools/cad_env.sh` first):
  - `cad stl dfm`
  - `scripts/fea_t2c.py`: FEA by `cad step solve`.
  - OrcaSlicer: presets in `reports/rev12/t2c/slice/presets/`.

**text-to-cad install:** a clone at `~/dome/tools/text-to-cad`, Python 3.14 uv env, isolated state, telemetry off. It is not installed into any agent app.

**New scripts:**
- `stl_clean.py`: watertight STL export.
- `hole_inventory.py`: every hole axis and its ligament in a B-rep.
- `audit_holes.py`: a registry built from the layout, so every connector and fastener needs a checked hole.

**Changes from rev11:**
- **Cover screws:** moved off the cord groove; rev11 had 0.33 mm ligaments. The front four lost their useless countersinks, since they sit under the hinge bar.
- **Cover seal (K7 FEA):** a **9th tail-centre cover screw** at (0, -186.3) and two 2.4 × 17 mm inner ribs on the cover fix the opening, from 2.2 mm to 0.16 mm. The ribs leave the harness channels 5.1 mm wide. **Use Shore 40-50A cord.**
- **Pi posts:** 5 mm tall with M2.5 × 4 heat-set inserts. rev11's 2.5 mm holes had nothing to thread into. An SSD zone sits under the NVMe Base.
- **Port holes:** 12.4 for M12 / 12 mm parts, 6.8 for RP-SMA, 16.5 for M16. They were nominal.
- **Packs:** the rear-corner crevice is filled.
- **Unchanged:** the dish interface, batteries and pack lids.

**Still open:** K4 pack pry is a handling rule (SF 1.36 with the lid on). Nothing has been printed or measured.

## P1 rev11 (6 Nov 2026): rev10 + audit fixes. (superseded by rev12)

**What to use:**
- **Print from `stl/print/rev11/`.**
- **Buy from `bom/Dome_P1_BOM.pdf`**. It is the only BOM; its source is `bom/bom.json`, and `scripts/make_bom_pdf.py` regenerates it.
- **Audit:** `reports/rev11/audit/audit_report.md`.

**Source and pipeline:**
- Source of truth: `rev11/layout.json`, a copy of rev10's plus a `fixes` block.
- `scripts/rev11_layout.py` loads it on top of rev10_layout.
- Pipeline: `build_rev11_cq.py` → `audit_rev11.py` (138 checks, 0 failures) → `assemble_rev11.py`.
- FEA: `reports/rev11/audit/fea/` (CalculiX + Gmsh env in `fea/.env`; keep meshes under about 40k elements, because the machine has 8 GB).

**Changes from rev10:**
- Hinges: Southco **E6-10-224R-50** (or its mirror 224F; mount so the stiff direction resists folding). Hole pattern 17.8 × 28, 3 mm leaf, M4 × 8 into captured M4 nuts.
- Screws and inserts: front cover screws M3 × 16. Cover insert holes 8 mm deep. Pack insert M4 × 8.1 in a 10 mm hole.
- Sensor chamber: sized for the Adafruit BME688.
- Starlink DC: the well cover has a butyl-sealed slot instead of the M12 gland, and the plug and cable are now zones.
- Relay: the **NO** contact goes to the boost's remote pin. **Starlink follows SPARROW: on unless the Pi turns it off.**
- Electrical and finish: boost fuse 15 A, TEN 60-2415WIN primary, non-lit switch, plate painted black.
- Stage angle 25°, with rubber feet.

**Batteries were locked** to BatterySpace product 266 here; on 10 Nov 2026 Adi changed them to 4 x LF-H1P6S4R2WRH-V1 (see TEDX_DESIGN.md).

## P1 rev10 (6 Nov 2026): custom PCB dropped, off-the-shelf modules

Start at `reports/rev10/README.md`. Source of truth is **`rev10/layout.json`** (hand-authored). `scripts/rev10_layout.py` loads it on top of the unchanged rev9 table, so every number not in the JSON still comes from `layout_p1.py`. Pipeline:

1. `build_rev10_cq.py` writes `step/rev10/dome_p1r10_*.step`.
2. `audit_rev10.py`: 139 checks, 0 failures.
3. `calc_rev10.py`: volume, thermal, power, mass and tipping, wiring.
4. `assemble_rev10.py` writes `Dome_P1_rev10_full_assembly.step` (ground pose, like rev9's) and `stl/print/rev10/`.
5. `draw_rev10.py` writes the six drawings, purple accent.

**What changed:**
- **Boost:** Mean Well **RSDW60F-24**, 9-36 V in, 24 V 2.5 A out, 50.8 x 25.4 x 10.5. It sits case-down on a plate widened to **124 x 72** under the brick and feeds the Starlink Mini's DC barrel through the well-cover gland. The Mini has no USB-C input.
- **Relay 3 Click** (Adi's, on jumpers) sits in the tail bay. Its NC contact holds the boost's remote pin off; energising the coil turns Starlink on.
- **Witty Pi 5 HAT+** (6-30 V in, 5 V 5 A out) powers the Pi from the bus, so there is no separate buck.
- **Bus:** WAGO 221-415 and inline ATO fuses (main 10 A, B packs 10 A each, boost 10 A, Witty Pi 5 A) in A's tip.
- **Sensor:** a **sensor chamber printed as part of the cover** (walls, 45° roof, two posts) holds the BME688 over a second M12 vent through the cover. Adi: no separate sensor part; it lives inside A. The stand bar gets a 22 mm hole for the vent.
- **GV-5-MOD-LFP:** zone reserved on the plate, fitted after TEDx. Tie pin 7 to load-minus for 4S.
- **Brick leads:** A's brick is now ordered with 18 AWG leads. Its PCM end has only 3.3 mm to the wall, which rev9 missed.
- **Reprint:** only a_cover and stand_bar. Every other part is identical to rev9.

**Findings:**
- Packing 69 %, so the shell does not grow.
- TEDx thermal is OK: Pi chip about 61 °C.
- Field: the air inside A is about 60 °C in 35 °C shade.
  - That is above the brick's 45 °C charge limit; cut PV with relay 2.
  - Long full loads throttle the Pi.
  - The folded panel covers the plate.
- Daily energy is 324 Wh with the Pi always on, against about 221 Wh/day from the 5 A GV-5. So either schedule the Pi or use a 10 A charger.
- Stand on a 10° slope: stable, least margin 39 mm.

**Order now:** the 3 bricks (5-10 business days) and the RSDW60F-24 (Digi-Key 0 / 17 weeks; OnlineComponents had 33; backup TRACO TEN 60-2415WIN).

## P1. Dome P1 (building now): simple printable prototype

Built 2 Nov 2026 for the presentation about 3 weeks out. Adi asked for a very simple prototype built from the existing CAD: easy to make, A that latches into the dish, side packs that just slide on, a fixed prop, every battery **under 100 Wh** so the kit can fly, and all the functions asked for so far. Rev 2 (same day): A widened and its battery moved so it can actually be fitted, heat plate added, PCB sizes taken from the PCB session, and an audit that covers printability, assembly and function.

**Pipeline:** `scripts/layout_p1.py` (single source of truth, `reports/dome_layout_p1.json`) → `scripts/build_p1_cq.py` (`step/dome_p1_*.step`, `stl/`; it points v53's plan, slide-frame, rail and adapter helpers and v52's export at the P1 table) → `scripts/audit_p1.py` (`reports/audit_p1.md`, **184 checks, all pass** (rev 6), CAD only: fit, printability, assembly, function coverage) → `scripts/assemble_p1.py` (`step/dome_p1_assembly.step` with bricks, Pi, PCB zone and Powerpoles as reference solids; `dome_p1_sliding.step` with the right pack half slid on; `dome_p1_ground.step` standing on the prop, ground Z 0) → `scripts/export_print_set.py p1` (`stl/print/dome_p1_*`, `reports/print_list_p1.md`) → `scripts/render_p1_views.py` (shaded CAD views, `reports/p1_doc/img/`) → `scripts/make_p1_pdf.py` (**`reports/Dome_P1_prototype.pdf`**, 17-page hand-off for non-engineers: parts, materials, manufacturing, BOM, assembly, verification, schedule; HTML printed by headless Chrome).

| Item | P1 |
| --- | --- |
| Battery | the same bought 4S2P LiFePO4 26650 **brick, 140 x 56 x 65**, in A and in each pack (PCM inside; no separate BMS).<br>**Field: 97 Wh** (8 x 3.8 Ah IFR26650-38A class cells). This is a custom order: ask BatterySpace to build product 266's layout with 3.8 Ah cells, 14 AWG leads and a UN38.3 report.<br>**Prototype: BatterySpace product 266** (12.8 V 6.6 Ah 84 Wh, 16 A PCM, UN38.3 passed, 816 g, 5 to 10 days). Same envelope, no CAD change.<br>3 bricks: 292 Wh field, 253 Wh prototype |
| A | **+-75.6** wide, constant depth **h 0..86** (underside parallel to the dish; no wedge, leg, hinge or machined insert). The v41 dish interface is grafted into the tip as in v53 (rails, nose blocks, divot latch, separate adapter, release key, well cover with the Starlink DC + Ethernet glands).<br>The side walls are thickened to 5 mm along the dovetail; A is just wide enough for the 140.6 mm brick to drop past that band. Flat 3 mm cover, 1.5 mm cord seal (20 % squeeze), 8 x M3 countersunk into inserts |
| Inside A | **Pi stack** (90 x 62 x 40) hung from the top floor over the tail, above the two corner connector pockets.<br>**A's brick** lies flat in front of it (y -127.8..-62.5, h 2..58.3), in a column clear down to the open underside, so it drops in before the cover.<br>**PCB** (dome_a_board fb0cbd7: 94 x 66 + 20 x 5 tab, 14 mm top only) under the brick on the cover, rear edge at dish y -127.5 (dish x = 47 - X; rear plugs toward the tail). 3.1 mm between the parts and the brick (1.6 mm over the 15.5 mm rear strip).<br>On the cover: inline 15 A fuse, 2 x 10 A B-bus blade block and sensor breakout by the vent |
| Heat | flat **3 mm aluminium plate** (100 x 72, cut, four M3 tapped holes) bonded with MS polymer on the cover's inner face over a 92 x 64 window, so its outside face is open. The board stands on four M3 x 3 **nylon** spacers over a **3.5 mm gap pad** squeezed to 3.0 (pad at board x 2.5..91.5, y 12..56, 1 mm off the THT tail rows). PCB session: about 5.3 W day loss; fine for the demo, field needs testing |
| Ports | rear face, **u 33** (rev 9; was 15): vent x -31, PV gland -14, RP-SMA 0, switch 14, AudioMoth USB-C 31. On the stand the rear face looks down at the table: outside keep-outs (`PORTS[...]['out']`) are checked against it; cables fit up to `CABLE_MAX_TILT` 43.7 deg with a right-angle USB-C plug and a swivel antenna |
| Side packs | x 76.6..136.4 (**6.4 mm past the dish edge each side**), y -192.5..-29, top flat at h 12.7 (the dish's flank ridge beside the recess is at h 12.07, measured from the Starlink STEP).<br>One brick upright, 4.4 mm foam above it, 20 mm lead room behind it for a 10 A inline fuse. 1.6 walls, floor printed with the base; the brick drops in through the open top, then the **top lid is bonded** on |
| Slide-on | straight along +y from behind, parallel to the dish, on a 45 deg dovetail (lip on the pack, reach 3; groove in A's band with 1.6 mm of wall behind it; 0.4 clearance) |
| A-B link | **Anderson Powerpole PP15/45** red/black pair (stacked, 8.4 x 15.8).<br>A's half is potted in a sleeve behind the end face of a pocket in A's rear corner; the pack's half sits in a block on the pack's rear end. Both are pushed in from the mating side onto 1.6 mm back lips.<br>**No rear flange (rev 3, 3 Nov; Adi: the flanges looked bad):** the block (19 x 26 x 32, n 5..37) bottoms on the pocket's end face (the stop), and its rear face is flush with A's rear face. One **M4 x 30 ISO 4762 socket head** (3 mm hex key) runs along the block above the housings (x +-71, n 30), head flush in a counterbore in the pack's rear face, into an M4 x 6 insert pressed in from the pocket end face, in a boss inside A's corner (s 26..38; 1.8 mm of side wall outside the insert).<br>Housings sit 0.5 mm short of bottoming (7.5 of 8.0 mm engaged). Assemble every pair in Anderson's standard orientation so red meets red. 18 AWG into J101 |
| Kickstand | rev 4 (3 Nov, Adi: simple printable kickstand, stable at a few dish angles). Each side: a printed **bracket** (5.7 cm3) on the cover's (+-47.4, -20) and (+-61.9, -48) screws (M3 x 12 socket heads in counterbores) with a 6 mm lug, and a printed **leg** (6 mm flat, 150 mm pivot to foot centre, R20 head; the same part both sides) on an M4 x 20 pivot with a nyloc. A second M4 x 20 with a wing nut through the lug's lock hole and one of four holes round the head sets the angle: dish **20 / 35 / 50 deg** to the ground (`KICK_TILTS`; leg 28.8 / 59.8 / 90.8 deg from the cover) or folded along the cover (lies flat; carry / tree). Rests on the tail edge of A + packs and the two leg feet. 15 deg was dropped: the leg head (pivot only 27 mm off the cover) touched the ground. Assembly and ground STEPs use 35 deg (`PROP_TILT`) |
| Printing | 13 printed parts (2 kickstand legs, one part), all within the 256 mm bed (`reports/print_list_p1.md`), about 0.4 kg ASA.<br>Supports: A shell dish side down, supports in the two rear-corner pockets and under the pocket housings and Powerpole sleeves; pack bases floor down, 5 mm supports under the connector block; everything else none.<br>Walls >= 1.2 mm (three lines) everywhere except three named spots: cord-seal lip/tongue (inherited, 0.7-1.0), the v41 adapter's 1.0 mm key-channel wall, and the key's wedge tips |
| Fitting order | A: brick (VHB), Pi stack, inline fuse, sensor, ports, Powerpole sleeves (potted), well cover, then the cover kit (plate, gap pad, PCB on spacers, B fuse block) and 8 screws. Packs: fuse + Powerpole in the block, brick, foam, lid |

**Rev 5 (3 Nov, pre-handoff audit for TEDxBoston, `reports/p1_audit/`):**
- Pi stack posts moved to the real Pi 5 M2.5 pattern, 58 x 49 (`PI_BOARD`, `PI_HOLES`). Rev 4 had them at the envelope corners, 81 x 55, and no board in the stack matches that.
- Four reserved harness zones added: the channels run under the brick's ends at x ±51..64, u 3.5..22, and the risers go behind the brick at y -140..-129, up to h 12.
- No other geometry changed.
- New scripts:
  - `scripts/audit_p1_extra.py` writes `reports/p1_audit/validity_interference.md`: export vs rebuild, clearances, 2 mm walls, tool access, 3D tipping angles, and kickstand loads with safety factors.
  - `scripts/render_p1_audit_views.py` renders the question views to `reports/p1_audit/img/`.
- Audit outputs: AUDIT_REPORT (GO WITH FIXES), INTERFACE_SHEET, HANDOFF (BOM, print settings, assembly, day plan), OPEN_QUESTIONS.

Findings that are not CAD fixes:
- A's brick needs a 10 k B3380 NTC on J302. Without it the LT8491 will not charge (PCB session, 3 Nov).
- Order the bricks and the PCB this week.
- The kickstand bracket lug (printed standing) has static SF 2.4 or more, but only 0.5 to 1.1 under a 50 N hand press. Fold the stand for handling.
- 50 deg tips backward at 16 deg or a 5 N push; use 35 deg on stage.
- Polarity depends on assembly: meter every Powerpole face (red on top) before the first mate.
- Pack fuses are sealed under the bonded lids.
- `Dome_P1_prototype.pdf` predates rev 5. It is unchanged except for the Pi posts.

**Rev 6 (3 Nov, Adi: make the build reversible and simple):**
- **Pack lids are screwed, not bonded** (`PACK_LID`). Four M3 x 8 countersunk screws per lid go into M3 x 5.7 inserts in corner bosses that hang from the wall tops, with a 45 deg cone under each so they print without support.
- **Screw positions:** two in the rear lead room, two in an 8 mm front room.
  - The pack grows 8 mm forward (`PACK_LID_ROOM`, `PACK_FRONT` -21; the brick doesn't move).
  - The lid has 3 mm pads under the screws, so the heads sit flush on the dish side.
  - The lid prints dish side down.
- **Powerpole housings are held with a drop of CA for TEDx;** epoxy potting is for the field version.
- **Backup charger:** the plan if the custom board is late is in `reports/p1_audit/BACKUP_POWER.md`. It is a Genasun/Sunforge GV-5-MOD-LFP (83 x 48 x 12) in the PCB slot, with an 18 to 20 V bench supply (27 V max).

**Rev 7 to 8 (3 Nov, Adi: a plate on A's back, then sleek like the Nintendo Switch 2):** the kickstand is now a thin back panel (`STAND`, 149 x 126 x 6 mm) on two bought Southco E6-10-220-50 constant-torque hinges (2.3 N m each, catalogue). It hangs from a printed hinge bar across A's tip end, held by the four front cover screws (M3 x 12 button heads).
- Folded, the panel is A's back face, 6.5 mm out from the cover.
- Opened, it holds any angle; use 20 to 40° (cables in the rear ports limit it to 43.7°). The audit checks 20, 35 and 40. Hinge hold SF is 2.2, 3.1 and 3.6 at those angles. If someone leans on the dish, the panel folds slowly instead of breaking.
- The hinge leaf drawing is UNVERIFIED: measure the part and update `STAND["hw"]`.
- The rev 4 legs and the rev 7 easel (plate, tie links, J-slot rails) are in `step/superseded_rev4_legs/` and `step/superseded_rev7_easel/`.
- The audit also proves the P1 latch, rails and nose blocks are identical to v41, and that A, once latched, cannot move 1.2 mm in any direction.
- PCB-side fit is re-checked in dome_a_board `audit/FIT_CHECK.md` sections 6 and 7.

**Not verified (P1):** everything not CAD.
- Real brick and Powerpole sizes (vendor drawings) and the Powerpole blind mate through a 0.15 mm window.
- Dovetail slide feel (0.4) and heat-set insert pull-out in ASA.
- Sealing: P1 is a presentation prototype; the Powerpole windows are potted, not IP67, and v53 remains the field design.
- Thermal at full sun.

**First physical test:** print the adapter and click it into a real Mini (section 14 v41 steps), then one pack base on a short A tail coupon for the slide and the Powerpole mate.

**P1 decisions:**
- Constant depth over the wedge: no kickstand hinge to make.
- One bought brick in all three places over custom cell holders: buyable now, under 100 Wh.
- Powerpole over the magnetic pogo placeholder: in stock, mates along the slide.
- Block stop + one flush M4 screw over a flexure latch: no tuning. Rev 3 dropped the rear flange (looks) and the hand thumbscrew; the pocket housings grew to n 39.4 (2.6 mm under the Pi zone) to hold the screw boss.
- A widened 6 mm (rev 2) over a rear hatch or moving A's battery into a third pack: Adi's choice.
- Brick forward of the Pi so every part can be fitted from the underside.
- Flat aluminium plate over the machined v53 insert.
- Kickstand on the old prop screws (no new inserts): pivot + lock bolt with four head holes over a ratchet or friction hinge (printable, no tuning, positive lock).

---

## 0. Dome v53 (design line): A sized for its contents, two slide-on side packs

Built 1 Nov 2026 from `scripts/concept_v53.py` (massing). Adi asked for a realistic A sized from the real PCB, battery and Pi stack, the v53 shape kept if viable, B packs sliding on the sides through the 4-pin magnetic pogo connector, and the kickstand with adjustable angle modelled and audited.

**Pipeline:** `scripts/layout_v53.py` (single source of truth, `reports/dome_layout_v53.json`) → `scripts/build_v53_cq.py` (parts to `step/dome_v53_*.step`, `stl/`; reuses v52's hinge, leg, heat insert, connector and export code by pointing `build_v52_cq` at the v53 table) → `scripts/audit_v53.py` (`reports/audit_v53.md`, **99 checks, all pass**, CAD only) → `scripts/assemble_v53.py` (`step/dome_v53_assembly.step` with cells, BMS, Pi and PCB zones as reference solids; `step/dome_v53_ground_leg{0,30,100}.step`) → `scripts/export_print_set.py`. Fusion views: `reports/fusion_v53_leg30_{front,rear,side}.png` (shaded CAD, not renders).

| Item | v53 |
| --- | --- |
| Inputs | **PCB** 94 x 66 x 1.6 final (dome_a_board, 1 Nov): 14 mm top side, pads only underneath; rear plugs J101 (Mini-Fit 2x4 RA) and J301 (VH) need 25-30 mm past the rear edge, front plugs 20 mm; 20 x 5 tab (option A) taken. The board project adopted v53 (dome_a_board commit 61f71d6); its populated envelope `../dome_a_board/out/dome_a_envelope.step` (board frame: dish x = 47 - X, dish y = -142 - Y, tilted with the underside, board bottom 8.5 up on the insert bosses) was checked against v53 on 1 Nov: 0 mm3 against shell, cover, heat insert, adapter, packs and every other zone; 14 mm to the Pi stack, 7.5 mm to A's cell block. J101 (13.0 mm) and J301 (9.5 mm) heights are the board project's assumptions. **Cells** LiFePO4 26650 4.0 Ah (BatterySpace LFP-26650-4000, 26.2 x 65.5, 95 g): no real LiFePO4 21700 reaches 4 Ah (about 3.0), Adi chose 26650. **Pi stack** Pi 5 + NVMe Base + Witty Pi 5 HAT+, 90 x 62 x 40 envelope (stack about 31-33; passive heatsink <= 8 mm, the Active Cooler hits the HAT) |
| Packs | every pack (A's own and both B) is the same block: 8 x 26650, 2 end to end x 2 side by side x 2 layers, 4S2P, 102 Wh, with a 4S BMS 65 x 35 x 10. 307 Wh total |
| A | v41 tip trapezoid until it reaches **+-70.5**, then straight back to the tail at y -192.5; 141 wide. Wedge 62 to 96 mm (as v52). A's block lies across the tail (136 long), its BMS under it; Pi stack hung from the top floor (x -50..38, y -132.5..-70.5); PCB on the cover heat insert (x +-47, y -142..-76); B-bus fuse block (2 x 10 A) and inline 15 A fuse beside the PCB; sensor breakout by the vent. Ports on the rear face (vent, PV gland, switch, AudioMoth USB-C, RP-SMA). PCB parts to Pi stack 8.1 mm |
| Side packs | x 71.5..129.7 (58.2 wide), y -192.5..-46.1; flush with the dish width (260.4 overall). Cells parallel to the underside, BMS above the rear row. 1.6 walls, bonded underside lid |
| Slide-on | packs slide on from behind **along A's underside plane** (13 deg to the dish: a rail parallel to the underside keeps one height, and the pack's top drops away from the dish as it backs out). 45 deg dovetail lip on the pack in a groove in A's side wall (thickened to 5 mm along it). Pack top is the swept dish cut along the whole path |
| A-B link | a connector block on each pack's rear end enters a pocket in A's rear corner for the last 26 mm. 4-pin magnetic pogo plug on the block's front face, socket in the pocket's end face, both square to the slide: faces meet head-on (0.00 mm), pins never wipe. Centre x +-59.5, 20 mm above the underside. Flexure latch (1.4 x 13.4 arm, 0.9 % strain) clicks into a notch in the pocket wall; release by pressing the arm's end in the block's rear face. Connector is still the 8 x 20 placeholder |
| Kickstand | v52 rev 3 unchanged: 4 mm 6061 leg in a cover pocket, dog-clutch hinge (36 teeth, 10 deg steps), thumbwheel lock. Tilt **8.9 deg (folded) to 53.0 deg (leg 100)**; stable at every step with packs on (least CoM margin 40 mm) and A alone (29 mm); leg clears everything locked and unlocked |
| Envelope / mass | 260 x 342 folded, 119 mm from the dish face at the tail; about 4.7 kg with both packs, 2.8 kg A alone (assumed masses) |

**Not verified (v53):** everything in section 14 that is not CAD; the real connector (placeholder), BMS and cell holder sizes; dovetail fit and slide feel in print (0.4 clearance); latch feel; heat from A's tail block next to the PCB plugs. **Open:** the shell prints dish side down but its tail top sits 2.9 mm below the recess top, so the recess part needs a 2.9 mm support bed (or make the tail top level with h 0); the rim hooks were dropped (A keeps the v41 rails to y -51). Removed from v52: B3, rim hooks.

**v53 decisions:** 26650 over 21700 (real capacity); A +-70.5 / packs 58.2 over concept_v53's +-78 / 48 (two columns of 26650 per pack, still flush with the dish); slide along the underside, not the dish (rail at one height; first build slid along y and the lip left its groove after 35 mm); connector on a block in A's rear corner, faces square to the slide, over side-face pads (pogo pins must meet face-on); same 8-cell block in all three packs.

---

## 0b. Dome v52 (superseded): adjustable wedge with three B packs

Chosen 29 Oct 2026 from the concepts in `scripts/concept_v50.py`, `concept_v51.py` (hinged base and tilt frame, superseded) and `concept_v52.py` (wedge + kick-leg, accepted). The boss asked for the system to act as the dish's kickstand at an adjustable angle; Adi asked for it compact, minimal, easy to make and very stable, then for smaller-looking batteries with the same capacity (kept LiFePO4, 3 B packs, same Wh, sleeker shape; side packs accepted with a narrowed dish mount).

**Pipeline:** `scripts/layout_v52.py` (single source of truth, writes `reports/dome_layout_v52.json`) → `scripts/build_v52_cq.py` (parts to `step/dome_v52_*.step`, `stl/`) → `scripts/audit_v52.py` (`reports/audit_v52.md`; **all checks pass**, CAD only) → `scripts/assemble_v52.py` (`step/dome_v52_assembly.step` in the dish frame; `step/dome_v52_ground_leg{0,30,100}.step` resting on the ground) → `scripts/export_print_set.py` (`stl/print/`, `reports/print_list.md`). Fusion views: `reports/fusion_v52_{folded,leg30,leg100,leg30_rear}.png` (shaded CAD, not renders).

| Item | v52 |
| --- | --- |
| Form | one wedge under the dish: underside a plane at 12.98° to the dish back, 48 mm deep at the dish centre (y -2) and 82 at the bottom edge (y -149.5); two 26 mm strips behind the bottom edge (A's, then B3). Folded envelope 260 x 352, 110 mm from the dish face at the tail, about 4.3 kg with dish (assumed masses) |
| A | v41 tip (y > -60: rails under the flank lips, nose blocks, divot latch, release key; the verified v41 base is grafted in below h 24) narrowing to a spine \|x\| ≤ 56; A's 8 cells in its tail strip. Two screw-on **rim hooks** (separate prints) lap the dish's bottom-edge face 3 mm to replace the rail retention lost beside the spine. v41 adapter cut to A's footprint, 6 x M3 at (±51.5, -38), (±40, -80), (±40, -148) |
| A shell / cover | 2 mm walls, 2 mm top floor; underside **cover** 3 mm, sealed by 1.5 mm silicone cord (groove in the cover, tongue on the shell rim, both following the rounded outline; 20 % squeeze, 78 % fill), countersunk M3 into bosses. Cover thickened inward to 6.5 mm under the leg pocket |
| Heat path | 6061-T6 **heat insert**, black anodised, bonded (MS polymer) in a stepped cover window: 3 mm plate, land through the window (outer face on the folded leg, which becomes the spreader), 1 mm lip in a rabbet, four machined M3 bosses for the PCB, 1.5 mm pockets under the PCB's THT connector strips, 1.5 mm insulating gap pad under the converters. Agreed with the PCB project (dome_a_board, `design/board.yaml` commit 97178f4) |
| Interior | Pi 5 + NVMe + Witty Pi (85 x 56 x 32, assumed) hung from A's top floor on 2 mm posts; PCB 94 x 66 (6008 mm² usable, ≤ 14 mm parts, top side) below it; minimum PCB-parts-to-Pi gap 4.6 mm; fuse block in the spare cell slot of A's strip |
| Ports | on the two end faces of A's tail strip: left power switch, PV gland, breather; right AudioMoth USB-C, RP-SMA. Starlink DC + Ethernet through the v41 well cover glands |
| Cells | LiFePO4 21700 (assumed 4.0 Ah), 8 per pack (4S2P, about 99 Wh) in regular rows/layers for printed holders; A, B1, B2, B3 = 32 cells. Same capacity as v42/B v11 |
| B1 / B2 | side packs x 57..127 beside the spine (mirror prints); dock by pushing up 4 mm then sliding 2 mm inward; flexure push-button latch into a notch in the spine wall; plug (8 x 20 placeholder, 1.5 proud on a 1 mm pad) into a socket in the spine wall at y -67.2 |
| B3 | strip behind A's strip (y -202.5..-176.5), slides on along +y; plug into A's strip end at x 0 |
| Pack shells | 1.6 walls/floor, bonded lid (MS polymer, 0.2 bond line) as B v11 |
| Kick-leg | 4 mm 6061 plate, laser cut, 113 x 90, folds flush into a 4.5 mm pocket in the cover; printed barrel on an M6 axle in two separate printed **hinge knuckles** (each screwed to the cover with 2 x M3 x 10 countersunk into blind inserts); 36-tooth barrel with a spring plunger = 10° leg steps |
| Tilt | dish tilt **10.1° (folded) to 50.2° (leg 100°)**, about 4° per detent; stable at every step, least centre-of-mass margin 27 mm (at 50°). Folded it rests on B3's tail and the leg barrel; from leg 20° on, on the leg foot and the dish's top rim |

**Printing (v52):** shell dish side down; cover outer face down with supports in the leg pocket only; side-pack bases open rim down with supports inside under the dish-shaped top skin; B3 top down; lids, adapter flat; barrel on an end face; knuckles and rim hooks on their sides. Every part ≤ 256 mm. Not printed: leg plate (laser cut), heat insert (machined).

**Not verified (v52):** everything in section 14 that is not CAD, plus: rim-hook retention and the narrowed mount on a real dish (the side packs take the flank space beside the spine); side-pack docking feel and latch; leg detent holding torque and plunger choice; real cell, Pi stack and connector sizes; tip/overturning in wind (not computed). Physical first test: adapter + A shell + rim hooks on a real Mini, then a side pack docking.

**v52 decisions:** kickstand wedge + fold-flat leg over a hinged base (v50) and a tilt frame (v51), for size and part count; side packs + narrowed mount over side packs clear of the recess (the recess flanks are where the volume is); cover heat insert instead of a pedestal (kept the board low under the Pi); knuckles separate so the cover prints flat; left side pack mirrored from the right (the dish is symmetric to 0.01 mm and OCC cuts on the STEP's left half corrupt solids; the audit checks it against the mirrored dish).

---

## 1. What this is

Dome is a compact version of Microsoft's SPARROW (Solar-Powered Acoustic and Remote Recording Observation Watch) for a deployment in Salonga National Park, Democratic Republic of the Congo, in January 2027 (Geologic Dome, with Pablo Berlanga Boemare; also Adi's ISEF project).

- A Starlink Mini dish is strapped to a tree.
- **Dome A** latches into the back of the dish. It holds the compute (Pi 5 + NVMe), one custom power PCB, and one 99 Wh LiFePO4 battery.
- **Dome B** packs are extra batteries. Up to three B packs dock directly onto A, each into its own port (one A + three B is the agreed maximum).
- Outside A: solar panels (to A's charger), an AudioMoth acoustic recorder (USB to the Pi), Reolink camera traps (WiFi to the Pi).

Environment: tropical rainforest. Rain, near 100% humidity, night condensation, 25 to 35 °C air, possible direct sun, insects, iron-rich laterite soil, no service for months. Everything is sealed (IP67 target), breathes through a membrane vent, carries desiccant, and electronics are conformal-coated. No airflow vents.

Design language: minimal, symmetric, flat faces and controlled radii, Starlink / SpaceX ground hardware. Nothing on the outside that has no job.

---

## 2. Hard rules for the CAD (carry these into Fusion)

1. Real CAD only: B-rep solids, STEP export. Never triangle-mesh modelling. STL is only a print export from the solid.
2. Every printed part is exactly one valid solid; check it.
3. One layout table is the single source of truth for every component and reserved zone (plug room, cable runs, connector bodies). Rebuild from it; don't patch.
4. Every revision runs interference checks: parts vs housing, parts vs parts, parts vs reserved zones, housing vs the Starlink STEP.
5. Model connector bodies as parts, not just their holes (a past version had bulkheads that would have hit the battery).
6. Fastener rule: every boss fully inside the cavity; every counterbore or spot face on flat lid at least (lid edge radius or chamfer + 1 mm) inside the outer face. Screws on a side are collinear, evenly spaced, same inset, mirror-symmetric.
7. The Starlink adapter (plate, tongue, collar) is also exported as its own part.
8. Geometry first, fillets last.
9. Audit before rendering. Never claim simulation, photoreal rendering or print testing that has not happened. Mark every dimension verified or assumed.

---

## 3. Files in this package

| Path | What it is |
| --- | --- |
| `step/dome_A_v41_assembly.step` | A v41 in position, dish frame: v41 adapter, base, well cover + v40 cap and tray |
| `step/dome_A_v41_adapter.step`, `_base`, `_well_cover`, `_release_key`, `_coupon_base` | v41 parts (STL of each in `stl/`) |
| `scripts/dish_interface.py` → `reports/dish_interface.json` | the Starlink recess measured from the official STEP (flank lips, roof pocket, divots) |
| `scripts/layout_A_v41.py` → `reports/dome_A_layout_v41.json` | v41 layout table (single source of truth) |
| `scripts/build_A_v41_cq.py`, `scripts/audit_A_v41.py` → `reports/audit_A_v41.md` | v41 build and audit; Fusion section screenshots in `reports/fusion_v41_*.png` |
| `step/dome_A_v42_B_v11_assembly.step` | the whole system in the dish frame: A v41 adapter/base/cover, v42 cap, v40 tray, A lid plug, three B v11 packs with batteries, connectors and fuse zones |
| `step/dome_A_v42_cap.step`, `_plug_carrier`, `step/dome_B_v11_hub_base`, `_hub_lid`, `_leaf_R_base`, `_leaf_R_lid`, `_leaf_L_base`, `_leaf_L_lid` | v42 cap + plug carrier and B v11 parts (assembly-frame STL of each in `stl/`) |
| `stl/print/`, `scripts/export_print_set.py` → `reports/print_list.md` | **what to print**: every printable part in print orientation, with quantities |
| `scripts/layout_B_v11.py` → `reports/dome_B_layout_v11.json` | B v11 + cap v42 layout table (pack, connector placeholder, row position, lid plug) |
| `scripts/build_B_v11_cq.py`, `scripts/build_A_cap_v42_cq.py`, `scripts/audit_B_v11.py` → `reports/audit_B_v11.md` | B v11 build, cap v42 + system assembly, audit; Fusion views in `reports/fusion_B_v11_*.png` |
| `references/` | v40 STEPs (cap reused in v41, superseded by v42), B v10 STEPs (superseded by v11) and `Starlink_G4_Mini_Dish.stp`. The v40 scripts, STLs, adapter/tray/pegs/end-cap STEPs and old reports listed below no longer exist |
| `step/dome_A_v40_assembly.step` | (v40, in `references/`) A, all parts in position, dish frame |
| `step/dome_A_v40_base.step` | A base: adapter plate, plug collar, floor, walls to h 48 |
| `step/dome_A_v40_cap.step` | A cap: lid, upper walls, port rib with three B ports, heat-spreader pocket |
| `step/dome_A_v40_tray.step` | electronics tray (Pi + PCB standoffs) |
| `step/dome_A_v40_well_cover.step` | plug-collar cover with two gland holes |
| `step/dome_A_v40_adapter.step` | the Starlink adapter alone (same geometry that is unioned into the base) |
| `step/dome_A_v40_divot_peg.step` | divot peg (print 4) |
| `step/dome_B_v10_assembly.step` | B pack with battery, plug and wire zones |
| `step/dome_B_v10_base.step`, `dome_B_v10_lid.step` | B shell halves |
| `step/dome_B_v8_end_cap.step` | printed cap for an empty A port (fits v10 ports) |
| `stl/` | print exports of every printed part |
| `scripts/build_A_v40_cq.py`, `build_B_v10_cq.py` | parametric CadQuery sources (B v8 script kept for the end cap) |
| `reference/Starlink_G4_Mini_Dish.stp` | Starlink's official Mini model, ground truth for the dish |
| `reference/user_adapter_reference.stl` | Adi's original kickstand-slot adapter (rebuilt as B-rep in A) |
| `reports/` | latest check results: fastener audit, B report, polarity key test, A+B docking check, A layout table |

---

## 4. Coordinate frame (used everywhere below)

Dish frame, from the Starlink STEP: origin at the dish centre; **x** across the dish; **+y** toward the dish's top edge; **+z** toward the sky face. The back of the dish faces -z. Inside A, heights are given as **h**, millimetres above the top of the adapter plate, with z = -9.5 - h.

B packs have their own frame in their script: x along the pack (plug end at +x), y across, z thickness (0 = floor).

---

## 5. Starlink Mini interface (verified from the official STEP)

| Feature | Value |
| --- | --- |
| Dish | 260 x 299 x 36.7, sky face at z +6.6 |
| Recess (where A sits) | flat floor at z -6.5; trapezoid about 90 wide at the port end to 245 at the bottom edge; about 150 long |
| Flank walls beside the recess | about 21 mm tall at the port end, 10 at y -60, 4 at y -120, 0 at the bottom corners |
| Pyramid apex | z -30.1 at (0, +15) |
| Power and data ports | two openings 12 x 10 at x -16 to -4 and x 8 to 16, wall at y +12.5, facing -y |
| Lip over the ports | **corrected in v41:** a roof 17.5 to 19.5 mm above the floor over a pocket about 80 wide x 14 deep (y 2.5 to 12.5), beside the plug channel; v40's 3 mm tongue on the floor hooked nothing |
| Flank lips (new in v41) | the flank walls' tops overhang the recess by 5.7 to 6.3 mm, from y -4 to -56, at h 10 to 18.5: side rails the kickstand slides under. v40's vertical wall ran into them by up to 2.6 mm, so v40 could not seat |
| Latch divots | **corrected:** 19.3 x 3.1, 1.96 deep, chamfered ends, at (±23.55, -43.17) and (±41.34, -73.06) |
| Symmetry | mirror-symmetric to 0.01 mm in every measured section (port channel excepted). OCC booleans fail on large boxes in the left half of this STEP; v41 uses the mirrored right half there |
| Adapter placement | STL frame to dish frame: y = -2 - y_stl, z = -9.5 - z_stl (zero interference) |

Load path on a tree: the strap carries A and the B packs; the dish hangs on the adapter the way Starlink's own pipe adapter holds it. A drop-stop cord is recommended (Starlink: "tethering should be used in all cases").

How existing mounts attach (survey of 16 official, commercial and printed mounts, Oct 2026): every kickstand-slot mount slides in toward the port end and clicks; the flexing latch is always on the mount, the dish features are rigid; release = press the mount's tab and slide out. Reported failures: printed tabs snapping, PLA/PETG softening in heat, rattle (fixed with rubber pads), and slot geometry differing between 2024 and 2025 dishes.

---

## 6. Dome A (v40 shell, v41 interface, v42 cap)

### 6.1 Shell

| Item | Value |
| --- | --- |
| Plan outline | true trapezoid, (-43.5, -2), (43.5, -2), (120, -149), (-120, -149); 10 mm plan corner radius; 2 mm inside the recess flank everywhere |
| Height | lid at h 61 (77 mm behind the sky face); v42 has no port rib, only the plug carrier's rim (1 mm) and the plug face (1.5 mm) under the hub; with the B row on the lid the stack ends at 106.1 mm |
| Walls / lid | 3.0 / 2.5; lid edge a 3 mm x 45° chamfer (v42; v40 had R4, which curls as a bed edge) |
| Split | base to h 48, cap from h 48 (13 mm; v40 also carried the port rib) |
| Joint | tongue (cap) in groove (base wall top), 1.5 mm silicone O-ring cord. Groove 1.6 wide x 1.8 deep; v42 tongue 1.0 wide x **0.6** tall gives 20 % squeeze and 78 % fill (v40's 1.2 tall tongue was 105 % full and could not close). The groove's 0.7 mm side walls are inherited: check them in the wall coupon |
| Fasteners | Seat floors print as full bridged discs over a 0.3 mm sacrificial layer: drill the six 3.4 holes through after printing. 6 x **M3 x 16** ISO 7380 A2 button head + M3 EPDM sealing washers into M3 x 5.7 brass heat-set inserts (standard knurled insert, about 4.6 OD, in a 4.0 hole, 7 deep). v40's M3 x 12 reached only 0.5 mm into the insert. v42 seats are 7.2 x 3.0 deep so the heads sit 0.35 below the lid (the leaves rest on them); tip at h 43, 5 mm engaged |
| Boss positions | three per diagonal, collinear, 49 mm apart, 9.5 mm from the outer face: (±51.5, -38), (±77, -87), (±102.5, -136); spot faces on flat lid |
| Heat spreader | **56** x 60 x 1.5 pocket in the lid underside over the Pi (x -70 to -14, y -134 to -74; v40's x -74 broke into the screw seat at (-77, -87)), aluminium plate bonded with thermal epoxy, 1 mm thermal pad to the CPU |

### 6.2 Starlink interface, v41 (supersedes the v40 description kept below)

- **Install:** set A on the recess floor about 25 mm short, slide it toward the ports until both latches click. **Remove:** push the printed release key in at the bottom edge (it lifts both latch arms), slide A out.
- **Side rails:** A's walls follow the flank lips at clearance (the base is cut by the official dish STEP shifted 0.5 to 0.6 mm in 26 directions), with the wall thickened inward from the floor to h 24 behind the cut. Rails take z-load.
- **Nose blocks:** two blocks off A's tip, x ±(19 to 41), reach under the port-pocket roof (z-load) and stop on the pocket back wall (y-stop).
- **Latch:** one 3 mm cantilever arm per side in the adapter (25 mm to the tooth), tooth 9 x 2 x 1.2 in each upper divot, square lock face 0.3 mm off the divot wall; base floor has a 1.8 mm relief above each arm. Peak strain at release 1.1%.
- **Release key:** printed fork, two 1.5 mm tines in 1.7 mm channels in the adapter's dish face, x ±(20.6 to 29.4); wedge tips lift the arms 1.46 mm.
- **Sealing:** the adapter is a separate part again (3 mm, h -3 to 0); the base has its own sealed 2 mm floor (h 0 to 2), so the latch cut-outs never open A. The adapter screws to the base with 6 x M3 countersunk screws into heat-set inserts in the bottoms of the six existing cap bosses. Internal heights unchanged: the battery still sits at h 2 and the v40 cap fits unchanged.
- **Pegs removed.** The well is x -27 to 26, y -38 to -5; cable window x ±17, h 0 to 11.
- **Audit (CAD only):** see `reports/audit_A_v41.md`. Zero dish interference by boolean and by boolean-free point classification; slide-in clear at 37 positions; lock engages at 0.29 mm; key releases with 0.3 mm tooth clearance; z-contact after 0.72 mm lift; rail clearance 0.31 / 0.42, nose 0.31 / 0.33 mm; still fits at 0.4 and 0.7% shrink. Seated play: 0.79 mm in y and 0.72 in z, which the strap takes up; add 1 mm EPDM foam if it rattles.

### 6.2a Starlink adapter, v40 (superseded)

- Plate rebuilt from Adi's STL, trimmed to A's rounded trapezoid; tongue kept to hook under the port lip.
- Four 16.4 x 2 through-slots at the dish divots with separate printed pegs (16 x 1.6, 1.5 mm proud), pressed and glued.
- 12 mm plug collar around the plate notch (x -27 to 26, y -40 to -2), 2 mm walls; flat collar cover (2.5 mm) with an M12 gland at (-13, -22) for the Starlink DC lead and an M16 split gland at (11, -22) for its Ethernet lead. An 11 mm window in A's tip wall lets those cables pass under the dish lip.

### 6.3 Ports on A's walls (all sealed, bodies modelled)

| Function | Part | Position |
| --- | --- | --- |
| Power and status | 12 mm IP67 vandal switch with LED ring | bottom wall, x -85, h 14 |
| Solar in | M12 IP68 cable gland, MC4 pigtail outside | bottom wall, x +85, h 14 |
| Breather | M12 membrane vent | left diagonal wall, y -100, h 13 |
| Camera WiFi | RP-SMA bulkhead | right diagonal wall, y -100, h 13 |
| AudioMoth | 12 mm IP68 USB-C bulkhead (C-to-A inside to the Pi) | left diagonal wall, y -116, h 14 |
| Service | 12 mm IP68 USB-C bulkhead | right diagonal wall, y -116, h 14 |
| Starlink DC + Ethernet | M12 and M16 glands | collar cover |

### 6.4 A's lid plug (v42; replaces the port rib)

- One connector **plug** at (0, -138.2), under the hub's floor socket, held in a separate printed **plug carrier** fitted from inside the cap: a 5 mm flange (x -13.5 to 16.5, y -145.5 to -128, h 53.5 to 58.5) against the lid underside, with the 1.0 mm rim column (10.4 x 22.4) standing up through a window in the lid (0.25 clearance, 0.4 mm chamfer at the lid top against elephant foot). At least 1.85 mm of flange land round the window, bedded in MS polymer; the magnets pull the carrier against the lid, not out of a bond. Swapping the connector means reprinting only the carrier.
- Plug face stands **1.5 mm** proud of the lid (0.5 above the rim) so it meets the hub's socket face, which sits on the floor of a 1.5 mm pocket. A 1 mm stop lip at the bottom of the carrier window sets the body's depth and dams the epoxy (0.2 potting gap, filled from the face side). Body ends at h 54.5; 11.5 mm of wire room down to the port fuse (h 42).
- No key tab (v11 had a 3 mm one): a hub turned end-for-end has no socket over A's plug and stops 1.5 mm proud on it; the tab had to find its notch blind before the funnel could guide anything.
- Plug leads go straight down to one 10 A fuse in the old fuse-block bay, then to A's battery terminals.
- The cap prints **lid down with no supports**: lid edge is a 3 mm x 45° chamfer (was R4), everything standing on the lid is on the carrier, and the tongue is on top.

### 6.4a B port rib (v39 to v41, superseded)

- Part of the cap: a hollow rib standing on the lid along A's bottom edge, x ±98, y -149 to -140, from the lid (h 61) up to h 89.8 (same height as a B pack). 2 mm walls.
- Three ports on its +y face (facing up the dish) at x = -89.8, 0, +89.8, centred at h 75.4 (a B pack's mid-thickness).
- Each port: connector socket half bedded in silicone in a window; a 1.2 mm locating pocket around it; a 1 mm x 45° lead-in funnel round the pocket (catches about ±1.2 mm of hand misalignment); a polarity key tab (2.4 x 3, 3 mm proud) on one side of the pocket.
- The rib is hollow; the three sockets' leads run along it to one 10 mm hole at (0, -144.5) down into A. The hollow is inside A's sealed volume.
- Inside A: a 3-way fuse block in the free bay between the Pi and the PCB (about x -16 to 16, y -146 to -128), one fuse per port, then to A's battery terminals.

### 6.5 Interior (from the layout table, dish frame x / y, h above plate)

| Part | x | y | h | Notes |
| --- | --- | --- | --- | --- |
| 99 Wh 4S2P 21700 LiFePO4 pack | -72 to 72 | -146 to -61 | 2 to 27 | VHB to the plate, printed corner stops |
| Tray | -72 to 71 | -146 to -61 | 27 to 29 | 2 mm, cut for the fuse bay (one B port fuse in v42) |
| Pi 5 8 GB on Pimoroni NVMe Base + 2 TB 2280 SSD | -72 to -16 | -146 to -61 | 29.5 to 57.5 | RJ45 end toward the centre; uses RJ45 + USB 3.0 stack |
| Pi plug room | -52 to -16 | -61 to -44 | 29.5 to 57.5 | right-angle RJ45 and USB-A |
| Custom PCB | 17 to 71 | -146 to -61 | 29.5 to 43.5 | see section 8 |
| USB WiFi adapter (optional) | 17 to 45 | -146 to -126 | 44.5 to 57.5 | on the PCB |
| Harness bands | both sides | -61 to -47 | 29.5 to 57.5 | |
| Plug collar | -27 to 26 | -40 to -2 | 0 to 12 | |

Iridium and the Victron were removed earlier and are not coming back.

---

## 7. Dome B v11

### 7.1 What it is

Three packs lie flat in one row on A's lid, long axis up the dish, connector ends toward A's bottom edge. They chain: the middle pack (**hub**) docks onto A, and the two outer packs (**leaves**) dock onto the hub's sides. Two print variants: the hub, and the leaf (left and right are mirror prints).

| Inside | Hub | Leaf |
| --- | --- | --- |
| 99 Wh LiFePO4 pack, 4S2P 21700, internal BMS, 142 x 85 x 25 | 1 | 1 |
| Magnetic connector halves (potted in epoxy) | 3 **sockets**: one in the floor (onto A's lid plug), one in each long side | 1 **plug** on its inward long side |
| Fuse at the pack's own cells, about 10 A (low-profile mini-blade holder, size assumed) | 1 | 1 |
| 14 AWG leads, adhesive heat-shrink butt splices | bus joining the three sockets and the fused cell lead | cell lead to the plug |

Every pack carries its own fuse because in a chain a fault in the hub's bus would otherwise be fed, unfused, by the leaves. Still no board.

### 7.2 Shell

| Item | Value |
| --- | --- |
| Size | **159.8** x 88.8 x **29.0** (0.2 bond line under the lid; leaf 89.8 wide including the plug rim; hub lid 91.4 wide including its tongues) |
| Walls, floor, lid | 1.6; vertical corners R3; every edge that lies on the print bed (base floor, lid top) is a 0.8 x 45° chamfer |
| Clearance round the pack | 0.3 (battery modelled with R1 plan corners, assumed) |
| End zone | **14 mm** at the connector end (was 10): a side connector plus rim, pocket and funnel needs about 12 mm on the flat of the side wall, clear of the battery and of the R3 corner |
| Connectors | centre 70.6 from the pack centre along the pack. Sockets sit on the floor of a 10.8 x 22.8 x **1.5** pocket (hub floor: 1 mm x 45° funnel; hub sides: 0.6 mm funnel, centred **12.9** above the floor). Leaf plug: rim 1.0 mm proud (10.4 x 22.4), plug face **1.5** proud, centred 12.9 above the floor. Docked faces meet (0.00 mm). All bodies **potted in epoxy** in windows 0.2 larger than the body, with a 1.6 mm sleeve behind ending in a 1 mm **stop lip** that sets the body's depth and dams the epoxy (fill the gap from the face side, face taped); wires leave through the lip opening (window - 2 mm). The fuse sits at the top of the end zone, leaving 9 mm of wire room behind the floor socket |
| Keys | none on the hub floor (see 6.4). Side link: connector 1.6 below mid-thickness, so an upside-down leaf is 3 mm off and its plug face stops on the hub face 1.5 mm out, beyond the reach of the pins |
| Leaf hold-down | the hub lid has a 45° tongue along each long edge (reaches 1.3 over the leaf, 0.3 tip, underside starts 0.4 above the leaf's wall top); the leaf lid's inner edge is chamfered to clear it by 0.4, leaving 0.99 mm of bond land on that wall. A leaf slides in sideways under it and can lift only 0.21 mm before the tongue bears on its wall-top spacer bumps, so it cannot tip off A or be levered off by the strap. Limit: a 45° face turns a lift into an outward push of roughly 0.4 x the lift force, resisted only by the magnets (4 to 8 N), so an unstrapped leaf can be knocked off; on the tree the strap stops the lift |
| Lid joint | **bonded butt joint**: MS polymer on the full 1.6 mm wall top; ten 0.2 mm spacer bumps on the wall top set the bond line; lid on top. Also seal the boss tops and screw threads (each screw is otherwise a leak path down its hole and out at the boss joint). Two M2.5 x 8 ISO 7046 countersunk screws at (73.3, ±24) into 2.2 pilots clamp it while curing; the lid is thickened to 3.6 under each head so it sits flush. A foam gasket was dropped: it needs clamping all round, and the lid can only be screwed at one end. Opening a pack means cutting the bead |

### 7.3 The connector

4-pin magnetic spring-pin (pogo) connector, bought as a matched pair.

| Spec to order | Value |
| --- | --- |
| Pins | 4, wired **- + + -** (symmetric, so even a flipped mating could not swap poles) |
| Magnetic interface | D-shaped (mechanically keyed), N52 magnets, 4 to 8 N pull |
| Current | 5 A continuous per pin (2 pins per pole = 10 A per port) |
| Contact resistance | ≤ 50 mΩ per pin |
| Plating | gold, ≥ 0.5 µm |
| Sealing | IP67 on **each half unmated** |
| Life | ≥ 10,000 mating cycles |
| Temperature | -40 to +85 °C; ask for 85 °C / 85% RH aging data |
| Termination | short wire leads or solder cups |
| Samples | supplier example: Johoty (johotypro.com), 5-set sample MOQ, about 2 weeks |

The current CAD uses a **placeholder outline**: an 8 x 20 mm face, 8 mm deep (plug) and 5 mm deep (socket). Replace with the supplier drawing; every dependent feature is parametric.

### 7.4 How docking works

0. Dock with the dish lying sky face down (A's lid facing up), so gravity seats the packs; strap before lifting it. Magnets alone (4 to 8 N) do not hold a 0.75 kg pack hanging under A.
1. **Hub:** lower it onto A's lid, connector end at A's bottom edge. The floor funnel catches A's plug rim and the magnets pull it flat onto the lid. Turned end-for-end, it stops 1.5 mm proud on A's plug and nothing mates.
2. **Leaves:** set each leaf on A's lid beside the hub, about 2 mm away, and push it sideways onto the hub: its chamfered lid edge slides under the hub lid's tongue, the side funnel catches the plug rim and the magnets pull it face to face. An upside-down leaf stops 1.5 mm out (plug face on the hub face, 3 mm off in height); a leaf on the wrong side has its plug facing outward. Either way the pins can't touch (CAD-verified).
3. Cap any unused hub side socket (printed cap; the hub's pads are live, as the v10 B plugs were).
4. On a tree the strap around dish, A and the packs is what holds everything. Run it across all three packs over A's footprint.

### 7.5 Packs on A (verified in CAD, `reports/audit_B_v11.md`)

- Packs at x = -88.8, 0, +88.8, face to face. Row 266.4 wide (3.2 mm past the dish each side), y -147.5 to +12.3, back of the stack at z -99.5 (106.1 mm behind the sky face, about the same as v10).
- 44 % of the pack footprint lies outside A's outline (v10: 47 %). That is the floor for three packs in one layer: A's outline holds exactly one pack footprint. Fewer outside means stacking (+28.8 mm per pack); thinner means moving packs off A onto the dish back above it.
- Zero interference between packs, between packs and every A part, and inside each pack. Hub socket centred on A's plug, each leaf plug centred on its hub socket, and every docked connector face meets its mate (0.00 mm).
- Leaves are about half over A. Their centres of mass are 14.8 mm outside A's diagonal walls; the hub lid's tongues hold their inner edges down (lift stops at 0.21 mm). Leaves sit 40 mm above the dish flanks.

### 7.6 B v10 (superseded)

v10 packs (155.8 long, one plug on the end face) slid down the dish into three separate ports on a rib on A's cap, star-wired to A. The STEPs are in `references/`.

---

## 8. A's custom PCB (to be designed)

> **Open request from the PCB project (2026-10-29):** the board needs an L-shaped extension into the centre bay, a corner chamfer, a 0.5 mm shift off the bottom wall and 10 A B-port fuses; parts of this section are out of date (Witty Pi stays, Starlink gets a regulated 15 V converter). See `requests/2026-10-29_pcb_area_and_interface.md`.

| Item | Value |
| --- | --- |
| Outline | 54 x 85, rectangular |
| Height | ≤ 14 mm with parts, **top side only** (current CAD has the board 0.5 mm above the tray; bottom-side parts would need 3 mm standoffs and raise the lid 2.5 mm) |
| Mounting | 4 x M3, 4 mm in from each corner: (4, 4), (50, 4), (4, 81), (50, 81) from the board corner |
| Replaces | SPARROW's Victron, Witty Pi 5 HAT+, Pi 3 Click Shield and its click boards |
| MPPT charger | about 10 A, LT8491 class; PV 18 to 40 V in; 4S LiFePO4 to 14.6 V. **Cap at 8 A in firmware** (port current margin) |
| Battery bus | A pack + B packs in parallel, 12.8 V nominal (10 to 14.6 V) |
| Battery monitor | INA226 |
| Pi power | 5 V, 5 A buck, out via USB-C |
| Witty Pi functions | DS3231M RTC with coin cell; scheduled wake and clean shutdown |
| Relay 3 Click function | high-side switch for the Starlink DC feed, 5 A at 12 V (the Mini draws about 25 to 40 W) |
| Environment | BME688 + SHTC3 (place near the vent; the vent is on the left wall, the board on the right, so use a small I2C breakout near the vent or move the vent) |
| Fuses | about 15 A battery, 10 A PV, 5 A Starlink output; the one B port fuse (10 A) in a separate holder in the bay; each B pack fuses its own cells |
| Pi link | one 40-pin ribbon (I2C, UART, GPIO, 5 V, GND) |
| Recommended option | one soft-start switch on A's single B port (v42): off when nothing is docked (no live plug on the lid), slow turn-on (no docking surge into A). A detects the hub by its voltage on the port before closing the switch, so no extra pin is needed. It does not soften a leaf docking onto the hub |
| Thermal | MPPT inductor and FETs on the edge nearest the right wall; about 2 W loss at typical charge |
| Finish | conformal coat (MG Chemicals 422B or similar) |

---

## 9. Electrical architecture

- **Chain (B v11).** A has one port. The hub docks onto it, and the two leaves dock onto the hub, whose bus joins its own fused cells and both leaves. Every pack fuses its own cells (about 10 A), and A fuses its port (10 A). This replaces v10's star (three ports on A, one per pack). Cost of the chain: A's single port carries all three packs' current. Charge is capped at 8 A in firmware and load is about 4 A at 12.8 V, both inside the 10 A per mated pair. A fault in the hub's bus is fed by the leaves through their own fuses.
- **Parallel, not series.** All packs are 12.8 V; capacity adds. Series would stack voltages and destroy A's electronics.
- **Current per link.** Normal operation a few amps. Worst case is midday charging with all packs low: the full charger current goes through A's port and the hub, hence the 8 A firmware cap against 10 A per mated pair.
- **Docking surge.** A pack at a very different charge level surges into the bus on contact. Rule: charge packs full before docking, which applies to a leaf onto the hub too. A's soft-start port switch only covers the hub-to-A link.
- **Live contacts.** Without the port switch A's lid plug is live (fused) when no hub is docked. A hub's side sockets are always live (recessed pads in a 1.2 mm pocket), and so is a leaf's plug. Cap unused hub sockets; add the port switch for field units.
- **Wire.** 14 AWG silicone throughout; about 40 mV drop at 5 A over the runs involved.

---

## 10. Materials and printing

| Part | Material (prototype / field) | Orientation | Supports |
| --- | --- | --- | --- |
| A base | ASA / MJF PA12 dyed black | dish side down | only in the two flank pockets |
| A adapter v41 | ASA / MJF PA12 | base-side face down, latch teeth up | none |
| A cap v42 | ASA / MJF PA12 | **lid down** | none |
| A plug carrier, tray, well cover, release key | ASA | flat (carrier flange down, key channel side up) | none |
| B hub / leaf bases | ASA / MJF PA12 | floor down | none (floor pocket, stop-lip and window roofs are bridges up to 11 mm; leaf rim is a 1 mm ledge) |
| B hub / leaf lids | ASA / MJF PA12 | top down | none |

**Print set:** `stl/print/` holds every printable part already in its print orientation (bed face at z 0), written by `scripts/export_print_set.py`, with quantities, bed contact and overhangs in `reports/print_list.md`. The other STLs in `stl/` are in the assembly frame.

ASA settings: 0.2 mm layers, 4 walls, 5 top/bottom, nozzle 260 °C, bed 100 °C, enclosure 60 °C, filament dried. Not PLA (softens in sun) and not PETG (UV). All parts fit a 256 mm bed. Field units are better in MJF PA12 (fully fused walls, no layer-line leak paths). The biggest unknown on FDM is water tightness through layer lines; test before trusting.

---

## 11. Assembly

**A**
1. Base: fit switch, PV gland, vent, RP-SMA and both USB-C bulkheads; fit the twelve M3 heat-set inserts, six in the tops of the bosses and six in their bottoms (soldering iron, about 250 °C). Screw the adapter on from the dish side with six M3 x 8 countersunk screws.
2. Battery on VHB against the corner stops, leads up.
3. Tray on the battery; Pi on the NVMe Base on M2.5 standoffs; PCB on M3 standoffs; B port fuse holder in the bay.
4. Harness: battery to PCB; PCB to Pi (USB-C power, 40-pin ribbon); switch; PV; Starlink DC and Ethernet through the collar cover glands (collar cover on a silicone bead).
5. Cap: drill the six screw holes through the 0.3 mm sacrificial layer (3.4 mm). Push the plug into the carrier from the rim end until it bottoms on the stop lip, tape its face, and fill the gap round it with epoxy from the face side. Butter the carrier flange with MS polymer and push it up from inside until its rim column stands through the lid window; let it cure. Run the plug leads down to the port fuse.
6. Bond the aluminium spreader in its pocket; thermal pad on the CPU; O-ring cord in the groove; cap on; six M3 x 16 screws with sealing washers in a star pattern (heads must sit below the lid top).
7. Plug the Starlink leads into the Mini, set A on the recess floor about 25 mm short and slide it toward the ports until both latches click (section 6.2); drop-stop cord; strap.

**B**
1. Fit the fuse holder in the end zone on the battery + lead.
2. Hub: push each socket in from its pocket until it bottoms on the stop lip, tape the face, and fill the gap from the face side with epoxy; join the three sockets' + to the fused battery + and their - to the battery - (adhesive heat shrink). Leaf: push the plug in until it bottoms on the stop lip (face 1.5 mm proud), tape, fill the gap with epoxy; splice its two + to the fused +, two - to -.
3. Battery in. Run a continuous bead of MS polymer on the wall top and a dab on each boss top, lid on (hub lid on the hub, the L and R leaf lids on their own bases), two M2.5 x 8 countersunk screws; wipe the squeeze-out and let it cure before docking.

**On the tree**: charge every pack full; with the dish sky face down, hub onto A's lid, then each leaf sideways onto the hub until the magnets pull it home; cap unused hub side sockets; strap across all three packs over A's footprint.

---

## 12. Bill of materials (per A unless noted)

| Item | Qty |
| --- | --- |
| Raspberry Pi 5 8 GB, Pimoroni NVMe Base, 2 TB 2280 SSD | 1 set |
| 99 Wh 4S2P 21700 LiFePO4 pack with BMS (142 x 85 x 25 target) | 1 per A, 1 per B |
| Custom PCB (section 8) | 1 |
| 4-pin magnetic connector pairs (section 7.3) | 3 pairs per full system: plug on A's lid + hub floor socket; 2 hub side sockets + 1 plug per leaf |
| Blade fuse holder + 10 A fuse | 1 on A (port), 1 per B (cells) |
| M3 x 16 ISO 7380 A2 + M3 EPDM washers (cap) | 6 each |
| M3 x 8 ISO 10642 countersunk A2 (adapter) | 6 |
| M3 x 5.7 brass heat-set inserts (knurl about 4.6 OD, 4.0 hole) | 12 |
| M2.5 x 8 ISO 7046 countersunk A2, thread-forming into ASA | 2 per B |
| 1.5 mm silicone O-ring cord (A) | about 0.8 m |
| MS polymer adhesive sealant (B lids, A plug carrier), 2-part epoxy (connector potting) | 1 cartridge, 1 small pack |
| Aluminium 56 x 60 x 1.5 + thermal pad | 1 |
| M12 membrane vent, M12 gland (PV), M12 + M16 glands (collar) | 1 each |
| 12 mm IP67 vandal switch with LED, 2 x 12 mm IP68 USB-C bulkheads, RP-SMA bulkhead | 1 set |
| 14 AWG silicone wire, adhesive heat-shrink butt splices | as needed |
| Silica gel 5 to 10 g, conformal coat | |

---

## 13. Decision history (what was tried, what won, why)

| Topic | Tried and rejected | Chosen | Why |
| --- | --- | --- | --- |
| Modelling method | triangle-mesh heightfield builds (v14 to v30) | B-rep CadQuery, STEP | mesh was unprintable-looking and uneditable |
| A footprint | full-dish cover, hanging off the bottom edge, shoulders | recess trapezoid only, straight diagonals | smallest, no overhang, matches the PeakDo / Pablo reference |
| A battery | 151 x 95 x 65 brick | 4S2P 21700 flat pack, 142 x 85 x 25 | 26 mm thinner A |
| Charge controller | Victron 75/15, Linovision | MPPT on the custom PCB | size; Victron dropped |
| Compute storage | bare Pi (NVMe removed by mistake) | Pi 5 + NVMe Base + 2 TB SSD | NVMe is required |
| Satellite backup | Iridium 9603N | removed | scope |
| A fastening | 16-bolt flange, external flanges, internal bosses breaking the wall | 6 collinear bosses with a wall-distance rule | looks clean, seals, passes the fastener rule |
| Side clips onto the dish | cantilever snap clips | removed | ugly; slot + strap carry the load |
| B linking | cables with inline connectors; DURASWAP; daisy chain through each pack; stacking on A's lid; ring around A; DeWalt-style blades | **each B docks straight into its own port on A (star)** with a magnetic spring-pin connector | simplest B, best electrical practice, sealed contacts |
| DURASWAP | considered for the ports | rejected | 72 x 25 x 26 panel gap; too big for a 30 mm pack and A's edge |
| B contents | BMS + monitor boards, fuses, enable switches, latch arm, magnets in walls | battery + plug + two wires + print | Adi wants B dead simple; smarts live on A |
| B size | 161 x 92 x 30 (v6); 155.8 x 88.8 x 28.8 (v10) | 159.8 x 88.8 x 28.8 (v11) | thinner walls, no latch; v11 end zone 14 mm so a side connector fits on the flat of the side wall |
| Polarity | symmetric rim/pocket | key tab + notch, D-shaped connector, - + + - pinout | a flipped pack could have reversed polarity |
| B arrangement and linking (v11) | v10 star: three ports on a rib along A's bottom edge, packs slide down into them (47 % outside A, rib was pack height); packs on the dish back above A (0 mm added, but 100 % outside A and only two fit); stacked column inside A's outline (0 % outside, +28.8 mm per pack) | **one row of three on A's lid, flush to its bottom edge; hub docks onto one plug in A's lid, leaves dock onto the hub's sides (chain)** | Adi chose one flat layer and chaining. 44 % outside A is the minimum for three packs in one layer (A's outline holds one pack footprint). Stack ends at 106 mm, same as v10. A drops to one port, one fuse and one port switch, and the rib goes |
| B lid joint (v11) | v10 rabbet + 1 mm foam tape, 2 screws at one end | MS-polymer bonded butt joint, 2 flush countersunk screws as cure clamps | foam needs clamping all round and there is no room for bosses beside the battery; the rabbet's 0.7 skirt and 0.1 gap were too fine for FDM |
| A cap print orientation (v42) | lid up with supports under the whole lid (v40); a 1 mm recess for a bonded plug carrier in the lid top | lid down, no supports: chamfered lid edge, plug carrier fitted from inside with its rim and tab through lid windows | v40-style cap stood on its 1 mm tongue (622 mm² of bed contact); the recess roof left a 2.9 mm cantilever; magnets pull an inside carrier against the lid, not out of a bond |
| Hub floor key (v11) | 3 mm key tab on A's lid into a notch in the hub floor | none | the tab had to find its notch blind before the funnel could guide, and bent across its layer lines; a hub turned end-for-end cannot mate anyway and the pinout is symmetric |
| Connector faces (v11) | plug face flush with its wall, socket at the floor of a 1.2 pocket (faces 1.2 mm apart when docked) | plug 1.5 proud, socket pocket 1.5 deep, bodies potted in epoxy | pogo pins and magnets need face contact; silicone bedding let the magnets pull bodies out |
| Dish attachment (v41) | v40: drop-in, glued rigid pegs, flat tongue | slide-in under the flank lips and pocket roof, flexing latch teeth in the upper divots, key release, separate adapter on a sealed base floor | v40 could not seat (wall hit the flank lips) and had no z-retention; this copies how every official mount works |

---

## 14. Verification status

**Checked in CAD**: dish fit of the adapter against the Starlink STEP; divot positions; all A internal parts and reserved zones (no collisions); fastener rule on all six bosses; B parts fit; three B packs docked with zero interference; polarity key blocks a flipped pack 3 mm short; overhang and bed fit.

**B v11 + A cap v42:** CAD-verified (`reports/audit_B_v11.md`, all checks pass): every part one valid solid; zero interference between packs, packs vs every A part, cap and carrier vs base / tray / layout zones (clipped to the cavity), inside each pack; connectors centred and docked faces meeting (0.00 mm); hub turned end-for-end sits 3 mm proud; upside-down leaf stops 1.5 mm out, beyond pin reach; leaves held down by the hub lid tongues (0.21 mm lift); seat-edge fastener rule, M3 x 16 and M2.5 x 8 engagement; cap cord 20 % squeeze / 78 % fill; screw seats 3.4 mm clear of the heat-spreader pocket; bed fit and a face-by-face overhang check of every part in its print orientation (bridges up to 11 mm, no cantilevers). Two independent design reviews were run on the CAD; every finding was fixed except the 0.7 mm groove walls (inherited, wall coupon) and the 45° hold-down's outward push (strap). Not verified: magnet pull, docking feel, real connector and fuse-holder sizes, the bonded lid joint and potting under water. Print test once connector samples arrive: hub and leaf end coupons (the last 25 mm of each, with the lid) docked on a cap-lid coupon with the plug carrier.

**v41 interface:** CAD-verified against Starlink's STEP only. NOT verified on a real dish. Physical test before printing the full base:
1. Record the dish's production year (2024 and 2025 slot geometry may differ).
2. Measure: flank-lip overhang at y -25 and -45 (calipers or a feeler card under the lip), divot size, roof height above the floor at the port pocket, the two plug bodies.
3. If any differ from `reports/dish_interface.json` by more than 0.3 mm, update the build and rebuild.
4. Print the adapter (whole, about 2 h) and `stl/dome_A_v41_coupon_base.stl`, screw them together, and slide onto the dish: it must click, the key must release it, and it must not rattle or bind. Only then print the full base.
5. STL note: base, adapter and coupon STLs have a few hundred sub-0.01 mm tessellation seams; slicers repair them automatically, or import the STEP directly.

**Not verified (needs parts or tests)**
1. Starlink plug bodies (placeholder still touches three latch lugs in the model): measure the two plugs.
2. Battery part number and its real size.
3. The PCB itself (does not exist yet).
4. Connector outline, real current rating and sealing: order 5 sample sets; 10 A through a mated pair for an hour (under about 30 °C rise); a few days in a wet sealed bag, then re-measure contact resistance.
5. Print tests: adapter + coupon base clicked into a real Mini; a 30 mm wall coupon (tongue, insert, screw seat); hub and leaf end coupons on a cap-lid coupon (funnels, keys, magnets).
6. Water: 30 min at 300 mm submersion with paper inside, for A and for B.
7. Thermal: thermocouple on the Pi CPU, closed box, full sun, 2 h.
8. Strap and load: full A + 3 B on a tree, a week, through rain.

---

## 15. Notes for continuing in Fusion

- Import `step/dome_A_v42_B_v11_assembly.step`; insert `references/Starlink_G4_Mini_Dish.stp` at the origin (the assembly is already in its frame).
- Rebuild natively from the numbers in sections 6 and 7 as user parameters if you want a Fusion-native timeline: outline points, `H_LID = 61`, `WALL = 3`, `LID_T = 2.5`, `PART_H = 48`, `R_CORNER = 10`, `R_LID = 4`, boss inset 10.7 from the inner wall line, pack pitch 88.8, connector centre 70.6 along the pack and 13.4 up (side links), connector `w = 8`, `h = 20` (placeholder), B `T = 1.6`, `CL = 0.3`, `E = 14`.
- Keep the layout tables (`scripts/layout_A_v41.py`, `scripts/layout_B_v11.py`) as the reference for interference checks.
- First change to make once samples arrive: replace `CONN` in `scripts/layout_B_v11.py` with the supplier drawing, rebuild B and the cap, and rerun `scripts/audit_B_v11.py`. If the real connector is longer than 8 mm along the pack, the end zone `E` grows with it.
