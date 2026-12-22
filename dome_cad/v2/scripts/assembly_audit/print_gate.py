"""Printability gate for home production (Adi, 15 Dec 2026): supports only from the bed (preset petg_reach: support_on_build_plate_only,
no support under bridges), then for each printed part (1) no support piece a 4 mm tool cannot reach, (2) no flat overhang over the part
itself wider than a 10 mm bridge. Slices with OrcaSlicer, one part at a time (8 GB machine).
Run from dome_cad/: .venv/bin/python v2/scripts/assembly_audit/print_gate.py [part ...]"""
import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import sys, json, subprocess
from pathlib import Path
sys.path.insert(0, "scripts"); sys.path.insert(0, "v2/scripts")
import tedx_print_audit as TA
TA.OUT = Path(f"v2/out/slice_{KIT}")
PARTS = (["adapter"] if KIT == "kitF" else []) + ["A_base", "wing_L_base", "wing_R_base", "cover_L", "cover_R", "dock_pod", "dock_pod_R", "stand", "latch_plate", "wing_L_lid", "wing_R_lid"]
names = [a for a in sys.argv[1:] if not a.startswith("-")] or PARTS
res = {}
for n in names:
    if n == "A_base":                      # 243 mm wide: placed by hand off the P1P's wipe corner (kit_print_audit.slice_placed)
        import trimesh, kit_print_audit as K
        pre = json.loads((TA.PRESETS / "petg_reach.json").read_text())
        (TA.PRESETS / "petg_shell.json.bak").write_text((TA.PRESETS / "petg_shell.json").read_text())
        try:
            (TA.PRESETS / "petg_shell.json").write_text(json.dumps(pre, indent=1))
            s = K.slice_placed(n, trimesh.load(f"v2/out/print_{KIT}/{n}.stl"))
        finally:
            (TA.PRESETS / "petg_shell.json").write_text((TA.PRESETS / "petg_shell.json.bak").read_text())
            (TA.PRESETS / "petg_shell.json.bak").unlink()
    else:
        s = TA.slice_part(n, Path(f"v2/out/print_{KIT}/{n}.stl"), "petg_reach")
    g = Path(f"v2/out/slice_{KIT}/{n}/plate_1.gcode")
    r = dict(time=s.get("time"), grams=s.get("grams"))
    if g.exists():
        out = subprocess.run([sys.executable, "v2/scripts/assembly_audit/trapped_supports.py", n, "4", "--png"], capture_output=True, text=True).stdout
        r["trapped"] = [l for l in out.splitlines() if "pieces" in l]
    out = subprocess.run([sys.executable, "v2/scripts/assembly_audit/overhang_over_model.py", n, "10"], capture_output=True, text=True).stdout
    r["overhang"] = out.splitlines()
    res[n] = r
    print(n, json.dumps(r, indent=1), flush=True)
p = Path(f"v2/state/print_gate{"" if KIT == "kitV" else "_" + KIT}.json")
old = json.loads(p.read_text()) if p.exists() else {}
old.update(res); p.write_text(json.dumps(old, indent=1))
