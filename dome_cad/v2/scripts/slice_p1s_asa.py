"""Print files for the flat kit on a Bambu P1S in ASA (Adi, 16 Dec 2026: he is borrowing a P1S).
1. writes v2/print/presets_p1s_asa/: the slicer's own "Bambu Lab P1S 0.4 nozzle" and "Generic ASA" profiles, flattened, plus this kit's
   process presets (the P1P ones, same motion system) re-targeted at the P1S;
2. slices every part of v2/out/print_kitF/ one at a time and copies the sliced plates to v2/print_kitF_P1S_ASA/.
Run from dome_cad/: DOME_KIT=kitF .venv/bin/python v2/scripts/slice_p1s_asa.py [part ...]   (--presets-only writes the presets and stops)"""
import sys, json, shutil, os
from pathlib import Path
os.environ.setdefault("DOME_KIT", "kitF")
sys.path.insert(0, "scripts"); sys.path.insert(0, "v2/scripts")
from machine_paths import ORCA_PROFILES  # noqa: E402
SYS = Path(ORCA_PROFILES)
SRC = Path("reports/tedx/slice/presets_generic")
DST = Path("v2/print/presets_p1s_asa")
PRINTER = "Bambu Lab P1S 0.4 nozzle"
SHRINK = "100%"                                         # the slicer's own compensation did nothing from the command line (measured in the g-code, 17 Dec), so
ASA_COLOUR = os.environ.get("ASA_COLOUR", "#F2F2F2")              # 19 Dec 2026: Adi loaded WHITE ASA (was black on 17 Dec); colour only, same settings
VIS = dict(layer_height="0.16", top_shell_layers="8", bottom_shell_layers="6", outer_wall_speed=["40", "40"], outer_wall_acceleration=["2000", "2000"],
           wall_sequence="inner-outer-inner wall", seam_slope_type="external", top_surface_speed=["100", "100"], support_top_z_distance="0.16")
# 22 Dec 2026, Adi's printed wing: a split line 3 mm under the rim, exactly where sparse infill turns into the solid cap over the wire tunnel (z 67.24..67.56)
# and the part fan jumped from 10 to 80 %. So: overhang fan 40 %, no extra fan on internal bridges, slower bridges; denser support roofs (ragged recess edges).
CLEAN = dict(bridge_speed=["30", "30"], internal_bridge_speed=["50", "50"], slowdown_for_curled_perimeters=["1", "1"])
ROOF = dict(support_interface_spacing="0", support_top_z_distance="0.2")
def like(p, ch):                                        # keep each key's own form (list or plain string)
    return {k: (v if isinstance(p.get(k, v), list) else v[0]) if isinstance(v, list) else v for k, v in ch.items()}
XY_SCALE = float(os.environ.get("ASA_XY_SCALE", "1.005"))   # the meshes are scaled in X and Y here instead: 1.005 = 0.5 % ASA shrinkage; Z is left alone


def flat(kind, name):
    d = json.loads((SYS / kind / f"{name}.json").read_text())
    if d.get("inherits"):
        base = flat(kind, d["inherits"])
        base.update(d)
        d = base
    return d


def presets():
    DST.mkdir(parents=True, exist_ok=True)
    m = flat("machine", PRINTER)
    m.update(name=PRINTER, inherits=PRINTER, type="machine", curr_bed_type="Textured PEI Plate", printer_settings_id="")
    m["from"] = "User"
    (DST / "printer.json").write_text(json.dumps(m, indent=1))
    f = flat("filament", "Generic ASA")
    nm = "Generic ASA @BBL P1S (Dome)"
    f.update(name=nm, inherits="Generic ASA", type="filament", compatible_printers=[PRINTER], filament_settings_id=[nm])
    f["from"] = "User"
    # 17 Dec 2026 (Adi: black ASA, strength and rigidity first). Layer bond is what an ASA print lacks, so: hotter, much less part fan,
    # the chamber fan turned down so the closed P1S stays warm, and XY shrinkage compensated (ASA shrinks about 0.5 % on cooling;
    # the board is FR4 and does not, so uncompensated the eight board screws would be 0.9 mm off over the board's 174 mm).
    f.update(nozzle_temperature=["265"], nozzle_temperature_initial_layer=["265"], fan_max_speed=["40"], fan_min_speed=["10"], overhang_fan_speed=["40"], internal_bridge_fan_speed=["10"],
             during_print_exhaust_fan_speed=["30"], filament_shrink=[SHRINK], filament_colour=[ASA_COLOUR], default_filament_colour=[ASA_COLOUR])
    (DST / "filament-1.json").write_text(json.dumps(f, indent=1))
    reach = None
    for src, dst in (("petg_reach", "asa_reach"), ("petg_plain", "asa_plain"), ("petg_plain_top", "asa_plain_top")):
        p = json.loads((SRC / f"{src}.json").read_text())
        p.update(name=dst, inherits="0.20mm Strength @BBL X1C", compatible_printers=[PRINTER])
        p.update(wall_loops="5", sparse_infill_density="25%", top_shell_layers="6", bottom_shell_layers="5", inner_wall_speed=["150", "150"],
                 sparse_infill_speed=["180", "180"], internal_solid_infill_speed=["150", "150"])          # 5 loops = 2.25 mm: A's 2.6 mm walls and every rib print solid
        p.update(like(p, CLEAN)); p.update(ROOF)
        (DST / f"{dst}.json").write_text(json.dumps(p, indent=1))
        reach = p if dst == "asa_reach" else reach
    rb = dict(reach, name="asa_reach_brim", brim_type="outer_only", brim_width="5", brim_object_gap="0.1")     # small tall parts: a brim against ASA corner lift
    (DST / "asa_reach_brim.json").write_text(json.dumps(rb, indent=1))
    pb = dict(json.loads((DST / "asa_plain.json").read_text()), name="asa_plain_brim", brim_type="outer_only", brim_width="5", brim_object_gap="0.1")
    (DST / "asa_plain_brim.json").write_text(json.dumps(pb, indent=1))
    # 20 Dec 2026 (Adi: a middle ground between strength, speed and looks): the parts seen from outside get 0.16 mm layers, a slower,
    # gentler outer wall printed between inner walls, a scarf seam and slower top skins; shell thickness kept (top 8 x 0.16 = 1.28,
    # bottom 6 x 0.16 = 0.96, 5 walls, 265 C, low fan unchanged). Hidden / functional parts stay at 0.20.
    for base in ("asa_reach", "asa_reach_brim", "asa_plain"):
        v = dict(json.loads((DST / f"{base}.json").read_text()), name=f"{base}_vis", **{**VIS, **ROOF})
        (DST / f"{base}_vis.json").write_text(json.dumps(v, indent=1))
    so = dict(json.loads((DST / "asa_plain_vis.json").read_text()), name="asa_plain_vis_solid", sparse_infill_density="100%", sparse_infill_pattern="zig-zag")
    (DST / "asa_plain_vis_solid.json").write_text(json.dumps(so, indent=1))      # A's 3 mm lid: had 0.8 mm of sparse infill inside, so 107 m of internal bridge on one layer
    # the stand (23 Dec 2026): Adi's first one had no brim, one end came out rough on top, worse toward the edge: the end curled up and the nozzle dragged through the
    # last layers. So a wide brim that touches the part, a slower first layer, and every top face ironed (the letters' floors too: he wants them smoother).
    iv = dict(json.loads((DST / "asa_reach_vis.json").read_text()), name="asa_reach_vis_iron", ironing_type="top", ironing_speed="50", ironing_spacing="0.15", ironing_flow="10%",
              brim_type="outer_only", brim_width="8", brim_object_gap="0")
    iv.update(like(iv, dict(initial_layer_speed=["30", "30"], initial_layer_infill_speed=["40", "40"])))
    (DST / "asa_reach_vis_iron.json").write_text(json.dumps(iv, indent=1))
    # A base (the name kit_print_audit.slice_placed loads): the part is 250.9 mm wide after scaling, so tree supports, which stand beside
    # the walls and flare on the first layer, reached 0.2 mm from the bed's edge. Plain supports stay under what they hold up.
    shell = dict(reach, **{**VIS, **ROOF}); shell.update(name="asa_shell", support_type=os.environ.get("A_SUPPORT", "normal(auto)"), support_style="snug", raft_first_layer_expansion="0")
    # 24 Dec 2026, before its first print. The plate of 22 Dec bridged the 54 mm plug tunnel roof (4,291 mm2) in the air: petg_reach skips support
    # under bridges. Now it is held up. All its supports are hidden, so the roof keeps the 0.2 line gap the printed wings had.
    # First layer slowed as on the stand; the brim is A_BRIM below.
    # 7 bottom layers, not 6: with 8 on top the 2.5 mm floor and tunnel roof had one sparse layer inside (as the A lid had); now they are solid.
    shell.update(bridge_no_support="0", support_interface_spacing="0.2", bottom_shell_layers="7")
    shell.update(like(shell, dict(initial_layer_speed=["30", "30"], initial_layer_infill_speed=["40", "40"])))
    (DST / "petg_shell.json").write_text(json.dumps(shell, indent=1))      # the name kit_print_audit.slice_placed loads for the A base
    return {k: f.get(k) for k in ("nozzle_temperature", "hot_plate_temp", "during_print_exhaust_fan_speed", "textured_plate_temp", "fan_max_speed", "fan_min_speed", "filament_shrink", "filament_max_volumetric_speed")}


# part: (plate number, process)
PARTS = {"fit_coupon": ("00", "asa_reach_brim"),
         "latch_plate": ("01", "asa_plain"), "adapter": ("02", "asa_reach"), "A_base": ("03", "asa_shell (vis)"), "wing_L_base": ("04", "asa_reach_brim_vis"), "wing_R_base": ("05", "asa_reach_brim_vis"),
         "wing_L_lid": ("06", "asa_plain_vis"), "wing_R_lid": ("07", "asa_plain_vis"), "stand": ("08", "asa_reach_vis_iron"), "dock_pod": ("09", "asa_reach_brim"), "dock_pod_R": ("10", "asa_reach_brim"),
         "cover_L": ("11", "asa_reach_brim_vis"), "cover_R": ("12", "asa_reach_brim_vis"), "release_key": ("13", "asa_plain_brim"), "dock_solder_jig": ("14", "asa_plain"),
         "A_lid": ("15", "asa_plain_vis_solid")}           # printed lid (19 Dec): replaces the aluminium lid and its bench copy

A_BRIM = float(os.environ.get("A_BRIM", "8"))                 # A base: brim width, mm, cut to what the bed has free (kit_print_audit.bed_brim); 0 = none
PLACE_Y = {"stand": 37.0}                                      # front edge of the part on the bed, mm (centred in x)

if __name__ == "__main__":
    print("filament:", presets())
    if "--presets-only" in sys.argv:
        sys.exit(0)
    import trimesh
    import tedx_print_audit as TA
    import kit_print_audit as K
    TA.PRESETS = DST.resolve()
    TA.OUT = Path("v2/out/slice_kitF_p1s_asa").resolve()
    K.STL = Path("v2/out/print_kitF").resolve()
    OUT = Path("v2/print_kitF_P1S_ASA"); OUT.mkdir(exist_ok=True)
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or list(PARTS)
    sp = Path("v2/state/print_p1s_asa.json")
    res = json.loads(sp.read_text()) if sp.exists() else {}
    for n in names:
        num, proc = PARTS[n]
        stl = Path(f"v2/out/print_kitF/{n}.stl").resolve()
        m = trimesh.load(stl)
        c = (m.bounds[0] + m.bounds[1]) / 2
        m.apply_translation([-c[0], -c[1], 0]); m.apply_scale([XY_SCALE, XY_SCALE, 1.0])
        sc_dir = TA.OUT / "_scaled"; sc_dir.mkdir(parents=True, exist_ok=True)
        stl_s = sc_dir / f"{n}.stl"; m.export(stl_s)
        if n in PLACE_Y:                                       # with its brim it only fits clear of the bed's wipe corner (18 x 28) when moved back
            m.apply_translation([128.0, PLACE_Y[n] - m.bounds[0][1], 0]); m.export(stl_s)
        r = K.slice_placed(n, m, A_BRIM) if n == "A_base" else TA.slice_part(n, stl_s, proc, arrange=n not in PLACE_Y)
        src = TA.OUT / n / f"{n}.gcode.3mf"
        if r.get("ok") and src.exists():
            shutil.copy(src, OUT / f"{num}_{n}.gcode.3mf")
        res[n] = dict(plate=f"{num}_{n}.gcode.3mf", process=proc, xy_scale=XY_SCALE, **{k: r.get(k) for k in ("ok", "time", "grams", "supports", "moves_in_excluded_corner")})
        print(n, res[n], flush=True)
        sp.write_text(json.dumps(res, indent=1))
