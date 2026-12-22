"""Wing bases, a coupon of the wing underside, and the adapter, re-sliced for finish (16 Nov).
Wing base: its underside flat is now all on the bed (tedx_build.py; the print STL is the last good mesh trimmed 0.1 mm, the OCC
mesher fails on the new solid). The hollow over the dish's back is a 15 degree slope and has to stand on supports: preset
petg_shell_smooth = petg_shell with hybrid tree supports (a grid under the hollow, trees elsewhere), a 3-layer near-solid interface, a 0.2 mm gap, no brim, outer wall 40 mm/s.
Adapter: its dish-side face is the print's top and shows below the dish's bottom edge: preset petg_plain_top = petg_plain with the
top skin at 40 mm/s, 6 top layers and ironing.
Run: .venv/bin/python scripts/tedx_wing_slice.py -> print_tedx_P1P/02, 03, 07, 00i (+ the fast folder)"""
import json, shutil, subprocess, sys
from pathlib import Path
import trimesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_print_audit as TA
P = TA.PRESETS

def preset(base, name, **kw):
    d = json.loads((P / f"{base}.json").read_text())
    d.update(kw, name=name)
    (P / f"{name}.json").write_text(json.dumps(d, indent=1))

def main():
    preset("petg_shell", "petg_shell_smooth", support_type="tree(auto)", support_style="tree_hybrid", support_interface_top_layers="3",
           support_interface_spacing="0.2", support_top_z_distance="0.2", brim_type="no_brim", outer_wall_speed=["40", "40"], initial_layer_infill_speed=["50", "50"])
    preset("petg_plain", "petg_plain_top", ironing_type="top", top_surface_speed=["40", "40"], top_shell_layers="6", top_shell_thickness="1.2")
    m = trimesh.load(TA.STL / "tedx_wing_base.stl")
    c = trimesh.boolean.intersection([m, trimesh.creation.box(bounds=[[-30, -6, -1], [8, 24, 16.5]])], engine="manifold")   # inner flat, the hollow's slope, outer flat
    assert c.is_watertight
    c.export(TA.STL / "tedx_coupon_wing_hollow.stl")
    for num, name, stl, pre in (("00i", "coupon_wing_hollow", "tedx_coupon_wing_hollow", "petg_shell_smooth"), ("02", "wing_R_base", "tedx_wing_base", "petg_shell_smooth"),
                                ("03", "wing_L_base", "tedx_wing_L_base", "petg_shell_smooth"), ("07", "adapter", "tedx_adapter", "petg_plain_top")):
        if len(sys.argv) > 1 and num not in sys.argv[1:]:
            continue
        for f in (TA.STL / f"{stl}.stl",):
            st = TA.mesh_stats(trimesh.load_mesh(f))
            assert st["watertight"] and st["sublayer_mm2"] <= 20, (name, st)
        o = TA.OUT / f"{name}_smooth"; o.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([TA.ORCA, "--load-settings", f"{P / 'printer.json'};{P / (pre + '.json')}", "--load-filaments", str(P / "filament-1.json"),
                            "--arrange", "1", "--slice", "0", "--min-save", "--outputdir", str(o), "--export-3mf", f"{name}.gcode.3mf", str(TA.STL / f"{stl}.stl")],
                           capture_output=True, text=True, timeout=3000)
        (o / "orca.log").write_text(r.stdout + r.stderr)
        for folder in (TA.PLATES, TA.ROOT / "print_tedx_P1P_fast_0.20"):
            shutil.copy(o / f"{name}.gcode.3mf", folder / f"{num}_{name}.gcode.3mf")
        print(num, name, TA.parse_gcode(o / "plate_1.gcode"), st["bed_mm2"], flush=True)

if __name__ == "__main__":
    main()
