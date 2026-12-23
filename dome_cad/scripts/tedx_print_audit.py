"""TEDx print audit for the Bambu Lab P1P (TEDX_DESIGN.md section 16).

For every printed part (stl/print/tedx, already in print orientation; the left wing parts and left leg are mirrored
copies of the right ones):
  - fits the P1P build volume (256 x 256 x 250, from tedx/layout.json PRINT)
  - bed contact area and overhang area steeper than 45 deg (needs support), from the mesh
  - slices it with OrcaSlicer 2.4.2 and the project's P1P / PETG Basic presets (reports/rev13/slice/presets):
    shells with tree supports (petg_shell), everything else without (petg_plain); reads print time and grams
  - writes ready-to-print plates to print_tedx_P1P/NN_<part>.gcode.3mf
Writes reports/tedx/print_audit.md and reports/tedx/print_audit.json.

Run: .venv/bin/python scripts/tedx_print_audit.py
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
PR = LAY["params"]["PRINT"]
BED = PR["bed"]
STL = ROOT / "stl" / "print" / "tedx"
OUT = ROOT / "reports" / "tedx" / "slice"
PLATES = ROOT / "print_tedx_P1P"
PRESETS = ROOT / "reports" / "tedx" / "slice" / "presets_generic"   # 12 Nov: Adi prints generic grey PETG, not Bambu PETG Basic (rev13 presets)
from machine_paths import ORCA  # noqa: E402

# print order (slow / risky first), preset, how it lies on the bed, and what to watch
COUPONS = [
    ("coupon_ports", "tedx_coupon_ports", "petg_plain", "as the A base (holes sideways)", "fit the vents, USB-C, button and the M12 plug + spare vent nut"),
    ("coupon_seal_base", "tedx_coupon_seal_base", "petg_plain", "rim up", "press an M3 insert; lay the cord; screw the lid coupon on: it must close flat"),
    ("coupon_seal_lid", "tedx_coupon_seal_lid", "petg_plain", "back face down", "M3 x 16 button head sits in its counterbore"),
    ("coupon_ear", "tedx_coupon_ear", "petg_shell", "as the A base", "Powerpole pair in the window, hinge leaf + M4 nuts, M3 insert in the finger"),
    ("coupon_wing_notch", "tedx_coupon_wing_notch", "petg_shell", "as the wing base", "slides 12 mm onto the ear coupon; Powerpoles mate"),
    ("coupon_wing_lid", "tedx_coupon_wing_lid", "petg_plain", "back face down", "lock screw M3 x 10 reaches the finger insert"),
]
PARTS = [
    ("A_base", "tedx_A_base", "petg_shell", "dish side down", "tree supports under the dish-shaped underside, the nose blocks, the ear pockets and the lock finger"),
    ("wing_R_base", "tedx_wing_base", "petg_shell_smooth", "dish side down", "tree supports under the inner third (over the dish's raised back) and the Powerpole window"),
    ("wing_L_base", "tedx_wing_L_base", "petg_shell_smooth", "dish side down (own file: its logo is not mirrored)", "as the right wing"),
    ("A_lid", "tedx_A_lid", "petg_plain", "back face (logo) down", "logo and panel line are on the bed: clean PEI, no brim over the logo"),
    ("wing_R_lid", "tedx_wing_lid", "petg_plain", "back face down", "countersinks open onto the bed (45 deg cone, prints)"),
    ("wing_L_lid", "tedx_wing_lid", "petg_plain", "back face down (mirror of R)", ""),
    ("adapter", "tedx_adapter", "petg_plain_top", "flat (A-side) face down, latch teeth up", "latch arms are 3 mm flexures: 100 % infill is set by the 4 walls; check the teeth after printing"),
    ("well_cover", "tedx_well_cover", "petg_plain", "flat", "DC slot and M16 hole"),
    ("stand", "tedx_stand", "petg_plain", "back face (logo) down, rails up", "one piece: back plate + two hinge rails; logo on the bed: clean PEI. Rail ends and hinge heads reach the bed too (15 Nov), so no supports"),
    ("release_key", "tedx_release_key", "petg_plain", "flat", "thin tines: print slowly, check they slide in the channels"),
]


def mesh_stats(m):
    b = m.bounds
    size = (b[1] - b[0]).tolist()
    fits = all(s <= lim + 1e-6 for s, lim in zip(sorted(size[:2]) + [size[2]], sorted(BED[:2]) + [BED[2]]))
    n, a, c = m.face_normals, m.area_faces, m.triangles_center
    zmin = b[0][2]
    bed = a[(n[:, 2] < -0.99) & (c[:, 2] < zmin + 0.05)].sum()
    over = a[(n[:, 2] < -np.cos(np.radians(45))) & (c[:, 2] > zmin + 0.3)].sum()
    # largest connected patch of overhang: a part printed without supports must not have a floating slab
    # (13 Nov: the release key lay tines-up, two 1133 mm2 tines over empty bed, and printed as string)
    # 15 Nov: the stand's hinge heads (557 mm2 flat each, 3 mm up) passed the old "largest overhang patch > 500" test and printed as
    # string too. Now: a FLAT patch more than 0.7 mm up (logo and panel recesses are 0.6) that is a slab, not a thin ring or strip:
    # over 100 mm2, at least 5 mm across, and filling over 20 % of its bounding box.
    sel = (n[:, 2] < -0.99) & (c[:, 2] > zmin + 0.7)
    adj = m.face_adjacency
    adj = adj[sel[adj[:, 0]] & sel[adj[:, 1]]]
    patch = 0.0
    if sel.any():
        lab = trimesh.graph.connected_component_labels(adj, node_count=len(m.faces))
        for l in np.unique(lab[sel]):
            f = np.where((lab == l) & sel)[0]
            ar = float(a[f].sum())
            v = m.triangles[f].reshape(-1, 3)
            dx, dy = np.ptp(v[:, 0]), np.ptp(v[:, 1])
            if ar > 100 and min(dx, dy) >= 5 and ar > 0.2 * dx * dy:
                patch = max(patch, ar)
    # 16 Nov: the wing bases had 2180 mm2 of their underside 0.1 mm above the bed face. The slicer left it out of layer 1 and printed it
    # on layer 2 as a bridge in the air. A flat that starts a fraction of the first layer up is a fault.
    sub = float(a[(n[:, 2] < -0.99) & (c[:, 2] > zmin + 0.05) & (c[:, 2] < zmin + 0.19)].sum())
    return dict(size=[round(s, 1) for s in size], fits=bool(fits), bed_mm2=round(float(bed)), overhang_mm2=round(float(over)), float_patch_mm2=round(patch), sublayer_mm2=round(sub),
                volume_cm3=round(float(m.volume) / 1000, 1), watertight=bool(m.is_watertight))


def slice_part(name, stl_path, preset, arrange=True):
    o = OUT / name
    o.mkdir(parents=True, exist_ok=True)
    cmd = [ORCA, "--load-settings", f"{PRESETS / 'printer.json'};{PRESETS / (preset + '.json')}",
           "--load-filaments", str(PRESETS / "filament-1.json"), "--arrange", "1" if arrange else "0", "--slice", "0", "--min-save",   # no model in the 3mf: Bambu Studio then opens it as a sliced file (Preview, Print plate)
           "--outputdir", str(o), "--export-3mf", f"{name}.gcode.3mf", str(stl_path)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    (o / "orca.log").write_text(r.stdout + r.stderr)
    g = o / "plate_1.gcode"
    res = dict(ok=r.returncode == 0 and g.exists())
    if g.exists():
        res.update(parse_gcode(g))
    return res


def parse_gcode(g):
    txt = g.read_text(errors="ignore")
    head, tail = txt[:60000], txt[-200000:]
    t = re.search(r"total estimated time: ([^\n;]+)", head)
    gr = re.search(r"filament used \[g\] = ([\d.]+)", tail)
    return dict(time=t.group(1).strip() if t else "?", grams=float(gr.group(1)) if gr else None, supports="; enable_support = 1" in txt)


def to_min(s):
    h = re.search(r"(\d+)h", s or "")
    m = re.search(r"(\d+)m", s or "")
    d = re.search(r"(\d+)d", s or "")
    return (int(d.group(1)) * 1440 if d else 0) + (int(h.group(1)) * 60 if h else 0) + (int(m.group(1)) if m else 0)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PLATES.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_mirrored"
    tmp.mkdir(exist_ok=True)
    rows = []
    jobs = [(f"00{chr(97 + j)}", *c) for j, c in enumerate(COUPONS)] + [(f"{i:02d}", *p) for i, p in enumerate(PARTS, 1)]
    for num, name, stl_name, preset, orient, note in jobs:
        i = num
        src = STL / f"{stl_name}.stl"
        m = trimesh.load_mesh(src)
        if (name.endswith("_L") or "_L_" in name) and "_L" not in stl_name:
            m.apply_transform(np.diag([-1, 1, 1, 1]))      # trimesh fixes the winding of a mirror itself
            src = tmp / f"{name}.stl"
            m.export(src)
        st = mesh_stats(m)
        g = OUT / name / "plate_1.gcode"
        fresh = g.exists() and (OUT / name / f"{name}.gcode.3mf").exists() and g.stat().st_mtime > (STL / f"{stl_name}.stl").stat().st_mtime
        sl = dict(ok=True, **parse_gcode(g)) if fresh else slice_part(name, src, preset)
        if sl.get("ok"):
            shutil.copy(OUT / name / f"{name}.gcode.3mf", PLATES / f"{i}_{name}.gcode.3mf")
        if st["sublayer_mm2"] > 20:
            raise SystemExit(f"{name}: {st['sublayer_mm2']} mm2 of flat underside sits a fraction of a layer above the bed (prints as a bridge in the air)")
        if preset.startswith("petg_plain") and preset != "petg_plain_sup" and st["float_patch_mm2"] > 0:
            raise SystemExit(f"{name}: {st['float_patch_mm2']} mm2 patch hangs over nothing and the part has no supports: wrong print orientation?")
        rows.append(dict(n=i, part=name, orient=orient, preset=preset, note=note, **st, **sl))
        print(name, st["size"], st["fits"], sl.get("time"), sl.get("grams"))
    tot_g = sum(r.get("grams") or 0 for r in rows)
    tot_min = sum(to_min(r.get("time")) for r in rows)
    ok_all = all(r["fits"] and r.get("ok") for r in rows)
    (ROOT / "reports" / "tedx" / "print_audit.json").write_text(json.dumps(dict(rows=rows, total_g=round(tot_g), total_min=tot_min), indent=1))
    L = ["# TEDx print audit: Bambu Lab P1P", "",
         f"Printer {PR['printer']}, build volume {BED[0]:.0f} x {BED[1]:.0f} x {BED[2]:.0f} mm. Material {PR['material']}. "
         f"Sliced with OrcaSlicer 2.4.2, presets {PR['presets']}.", "",
         f"**{len(rows)} plates, all fit: {all(r['fits'] for r in rows)}; all sliced: {all(r.get('ok') for r in rows)}. "
         f"Total {tot_g:.0f} g of PETG (2000 g bought), about {tot_min // 60} h {tot_min % 60} min of printing.**", "",
         "| # | part | size on the bed (mm) | fits | lies | supports | bed contact (mm2) | overhang > 45 deg (mm2) | time | g | watch |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        L.append(f"| {r['n']} | {r['part']} | {r['size'][0]} x {r['size'][1]} x {r['size'][2]} | {'yes' if r['fits'] else '**NO**'} | {r['orient']} | "
                 f"{'tree (auto)' if r.get('supports') else 'none'} | {r['bed_mm2']} | {r['overhang_mm2']} | {r.get('time', '?')} | "
                 f"{r.get('grams') or '?'} | {r['note']} |")
    (ROOT / "reports" / "tedx" / "print_audit.md").write_text("\n".join(L) + "\n")
    print("ALL OK" if ok_all else "PROBLEMS", round(tot_g), tot_min)


if __name__ == "__main__":
    main()
