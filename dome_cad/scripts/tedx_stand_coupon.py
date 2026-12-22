"""Kickstand plate and a coupon of one hinge head.
15 Nov: the rail ends and hinge heads started 3 and 11.9 mm above the bed (the stand prints back face down). With no supports they
printed as string; on supports (preset petg_plain_sup) they held but the faces were rough. tedx_build.py now carries them out to the
plate's outer face, so the whole part lies on the bed and slices with petg_plain: no supports. The pivot end is a 45-degree ramp.
Run: .venv/bin/python scripts/tedx_stand_coupon.py  -> print_tedx_P1P/09_stand, 00h_coupon_stand_hinge (+ the fast folder)"""
import json, shutil, subprocess, sys
from pathlib import Path
import trimesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tedx_print_audit as TA
P = TA.PRESETS

def main():
    m = trimesh.load(TA.STL / "tedx_stand.stl")
    c = trimesh.boolean.intersection([m, trimesh.creation.box(bounds=[[62, 12, -1], [115, 76, 25]])], engine="manifold")   # right head, its rail end, a corner of the plate
    assert c.is_watertight
    c.export(TA.STL / "tedx_coupon_stand_hinge.stl")
    for num, name, stl in (("09", "stand", "tedx_stand"), ("00h", "coupon_stand_hinge", "tedx_coupon_stand_hinge")):
        o = TA.OUT / f"{name}_bed"; o.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([TA.ORCA, "--load-settings", f"{P / 'printer.json'};{P / 'petg_plain.json'}", "--load-filaments", str(P / "filament-1.json"),
                            "--arrange", "1", "--slice", "0", "--min-save", "--outputdir", str(o), "--export-3mf", f"{name}.gcode.3mf", str(TA.STL / f"{stl}.stl")],
                           capture_output=True, text=True, timeout=1800)
        (o / "orca.log").write_text(r.stdout + r.stderr)
        for folder in (TA.PLATES, TA.ROOT / "print_tedx_P1P_fast_0.20"):
            shutil.copy(o / f"{name}.gcode.3mf", folder / f"{num}_{name}.gcode.3mf")
        print(num, name, TA.parse_gcode(o / "plate_1.gcode"))

if __name__ == "__main__":
    main()
