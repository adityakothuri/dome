"""A base and its ear coupon, re-sliced after the 17 Nov ear change (tedx_build.py: the ear's hollow is a tunnel under a 45-degree
roof, the pad holes are M4 insert holes in solid). Preset petg_shell_A = petg_shell with hybrid tree supports, a 3-layer near-solid
interface and a 0.2 mm gap (the ear's underside is a 15-degree slope 2 to 13 mm above the bed and has to stand on supports), and the
first layer's fill at 50 mm/s. The brim stays (an 11 h part).
Run: .venv/bin/python scripts/tedx_abase_slice.py [01] [00d] -> print_tedx_P1P/01_A_base, 00d_coupon_ear (+ the fast folder)"""
import json, shutil, subprocess, sys
from pathlib import Path
import trimesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_print_audit as TA
P = TA.PRESETS


def main():
    d = json.loads((P / "petg_shell.json").read_text())
    d.update(name="petg_shell_A", support_type="tree(auto)", support_style="tree_hybrid", support_interface_top_layers="3", support_interface_spacing="0.2",
             support_top_z_distance="0.2", initial_layer_infill_speed=["50", "50"])
    d.update({a.split("=")[0]: a.split("=")[1] for a in sys.argv[1:] if "=" in a})          # one-off overrides for trials
    (P / "petg_shell_A.json").write_text(json.dumps(d, indent=1))
    want = [a for a in sys.argv[1:] if "=" not in a]
    for num, name, stl in (("00d", "coupon_ear", "tedx_coupon_ear"), ("01", "A_base", "tedx_A_base")):
        if want and num not in want:
            continue
        st = TA.mesh_stats(trimesh.load_mesh(TA.STL / f"{stl}.stl"))
        assert st["watertight"], (name, st)
        o = TA.OUT / f"{name}_ear17"; o.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([TA.ORCA, "--load-settings", f"{P / 'printer.json'};{P / 'petg_shell_A.json'}", "--load-filaments", str(P / "filament-1.json"),
                            "--arrange", "1", "--slice", "0", "--min-save", "--outputdir", str(o), "--export-3mf", f"{name}.gcode.3mf", str(TA.STL / f"{stl}.stl")],
                           capture_output=True, text=True, timeout=3000)
        (o / "orca.log").write_text(r.stdout + r.stderr)
        assert (o / f"{name}.gcode.3mf").exists(), r.stderr[-400:]
        for folder in (TA.PLATES, TA.ROOT / "print_tedx_P1P_fast_0.20"):
            shutil.copy(o / f"{name}.gcode.3mf", folder / f"{num}_{name}.gcode.3mf")
        print(num, name, TA.parse_gcode(o / "plate_1.gcode"), {k: st[k] for k in st if k in ("sublayer_mm2", "volume_cm3")})


if __name__ == "__main__":
    main()
