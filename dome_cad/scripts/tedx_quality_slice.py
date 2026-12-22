"""Quality plates for the parts you see: 0.10 mm layers, slower walls, gyroid 25 %. Same printer, filament, orientation and supports
as scripts/tedx_print_audit.py (the 0.20 mm set, kept in print_tedx_P1P_fast_0.20/ as the fallback).
0.10 divides the design's 0.2 mm Z grid exactly (seal tongue 0.6, logo 0.4, groove 1.8), so no feature is rounded.
Run: .venv/bin/python scripts/tedx_quality_slice.py [part ...]   -> print_tedx_P1P/NN_part.gcode.3mf, reports/tedx/quality_slice.json"""
import json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_print_audit as TA
ROOT = TA.ROOT
QP = ROOT / "reports/tedx/slice/presets_quality"
QOUT = ROOT / "reports/tedx/slice_quality"
Q = {  # only what differs from the proven 0.20 Strength presets
    "layer_height": "0.1", "initial_layer_print_height": "0.2",
    "top_shell_layers": "7", "top_shell_thickness": "1.0", "bottom_shell_layers": "7", "bottom_shell_thickness": "1.0",
    "sparse_infill_density": "25%", "sparse_infill_pattern": "gyroid",
    "outer_wall_speed": ["45", "45"], "inner_wall_speed": ["120", "120"], "sparse_infill_speed": ["150", "150"],
    "internal_solid_infill_speed": ["150", "150"], "top_surface_speed": ["80", "80"], "gap_infill_speed": ["80", "80"],
    "initial_layer_speed": ["35", "35"], "initial_layer_infill_speed": ["60", "60"],
    "default_acceleration": ["6000", "6000"], "outer_wall_acceleration": ["3000", "3000"],
    "reduce_crossing_wall": "1",
    "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2",
}
# the coupons are slices of the visible parts, so they are sliced with the same quality settings: they then prove the settings, not just the fits
COUPONS_Q = [("00c", "coupon_seal_lid", "tedx_coupon_seal_lid", "petg_plain"), ("00e", "coupon_wing_notch", "tedx_coupon_wing_notch", "petg_shell"),
             ("00f", "coupon_wing_lid", "tedx_coupon_wing_lid", "petg_plain")]
# 12 Nov (Adi): quality only where it shows. The A base sits behind the wings and the stand, so it and its three coupons
# (ports, seal base, ear) stay on the 0.20 mm plates from scripts/tedx_print_audit.py.
# 16 Nov: that was wrong for the base itself. Its port wall (button, USB-C, vents) faces the audience below the stand, and its side
# walls stand 15 mm proud of the wings. The base is sliced here too; its three coupons are fit tests and stay at 0.20.
PLATES = COUPONS_Q + [("01", "A_base", "tedx_A_base", "petg_shell"), ("02", "wing_R_base", "tedx_wing_base", "petg_shell"),
          ("03", "wing_L_base", "tedx_wing_L_base", "petg_shell"), ("04", "A_lid", "tedx_A_lid", "petg_plain"),
          ("05", "wing_R_lid", "tedx_wing_lid", "petg_plain"), ("06", "wing_L_lid", None, "petg_plain"), ("09", "stand", "tedx_stand", "petg_plain")]

def main():
    QP.mkdir(parents=True, exist_ok=True)
    for f in ("printer.json", "filament-1.json"):
        shutil.copy(TA.PRESETS / f, QP / f)
    for pr in ("petg_plain", "petg_shell"):
        d = json.loads((TA.PRESETS / f"{pr}.json").read_text())
        d.update(Q); d["name"] = pr + "_q"
        (QP / f"{pr}_q.json").write_text(json.dumps(d, indent=1))
    res = json.loads((ROOT / "reports/tedx/quality_slice.json").read_text()) if (ROOT / "reports/tedx/quality_slice.json").exists() else {}
    for num, name, stl, pr in PLATES:
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        src = TA.STL / f"{stl}.stl" if stl else TA.OUT / "_mirrored" / f"{name}.stl"
        o = QOUT / name; o.mkdir(parents=True, exist_ok=True)
        cmd = [TA.ORCA, "--load-settings", f"{QP / 'printer.json'};{QP / (pr + '_q.json')}", "--load-filaments", str(QP / "filament-1.json"),
               "--arrange", "1", "--slice", "0", "--min-save", "--outputdir", str(o), "--export-3mf", f"{name}.gcode.3mf", str(src)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=5400)
        (o / "orca.log").write_text(r.stdout + r.stderr)
        g = o / "plate_1.gcode"
        ok = r.returncode == 0 and g.exists()
        info = dict(ok=ok, **(TA.parse_gcode(g) if g.exists() else {}))
        if ok:
            txt = g.read_text(errors="ignore")[:80000]
            info["layers"] = txt.count("\n") and int(__import__("re").search(r"total layer number: (\d+)", txt).group(1))
            shutil.copy(o / f"{name}.gcode.3mf", TA.PLATES / f"{num}_{name}.gcode.3mf")
        res[name] = info
        print(num, name, info, flush=True)
        (ROOT / "reports/tedx/quality_slice.json").write_text(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
