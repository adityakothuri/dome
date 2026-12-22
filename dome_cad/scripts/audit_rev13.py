"""Dome P1 rev13 validation: audit_rev10's checks on step/rev13, the connector / fastener hole audit, and the logo checks.
Writes reports/rev13/{validation_checks.md, clearances_rev13.md, audit_rev13.json, holes_audit.md, logo_checks.md}.
Exit 1 on any failure.  Run: .venv/bin/python scripts/audit_rev13.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev13_layout as R13  # noqa: E402  (first)
import build_rev13_cq as B13  # noqa: E402  (rev13 panel builder)
import svg_logo  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "reports" / "rev13"
src = (HERE / "audit_rev10.py").read_text()
for a, b in (("clearances_rev10", "clearances_rev13"), ("audit_rev10.json", "audit_rev13.json"), ("# Rev10", "# Rev13"),
             ("Rev10 clearances", "Rev13 clearances"), ("`scripts/audit_rev10.py` from `step/rev10/` and `rev10/layout.json`",
                                                       "`scripts/audit_rev13.py` (audit_rev10's checks) from `step/rev13/` and `rev13/layout.json`")):
    src = src.replace(a, b)
src = src.replace('if __name__ == "__main__":', 'if False:')
g = {"__name__": "audit_rev13_inner", "__file__": str(HERE / "audit_rev10.py")}
exec(compile(src, "audit_rev13_inner", "exec"), g)

import cadquery as cq  # noqa: E402
from OCP.BRepClass3d import BRepClass3d_SolidClassifier  # noqa: E402
from OCP.TopAbs import TopAbs_IN  # noqa: E402
from OCP.gp import gp_Pnt  # noqa: E402

g["ST10"], g["OUT"] = ROOT / "step" / "rev13", OUT
g["CHANGED"] = {"a_shell", "a_cover", "heat_plate", "stand_bar", "stand_panel", "well_cover", "b_side_r", "b_side_l"}
g["load"] = lambda n: cq.importers.importStep(str(g["ST10"] / f"dome_p1r13_{n}.step")).val()
WALL_MIN = 1.2


def logo_checks():
    rows = []
    folded = B13.A.oriented(B13.A.to_dish(B13.build_stand_panel(180.0)))
    targets = {"panel": ("stand_panel (folded)", folded, "dome_p1r12_stand_panel"),
               "pack_r": ("b_side_r", g["load"]("b_side_r"), "dome_p1r12_b_side_r"),
               "pack_l": ("b_side_l", g["load"]("b_side_l"), "dome_p1r12_b_side_l")}
    for key, (name, part, prev) in targets.items():
        lg = R13.LOGO[key]
        c = lg.get("centre_dish") or lg["centre_folded_dish"]
        cut, info = svg_logo.logo_cutter(lg["width"], lg["depth"], tuple(c), tuple(lg["x_dir"]), tuple(lg["normal"]))
        # 1. every letter is cut, and fully on the face: rev12 part minus rev13 part == the cutter inside the rev12 part
        if key == "panel":
            base = B13.A.oriented(B13.A.to_dish(B13._PANEL11(180.0)))
        else:
            base = cq.importers.importStep(str(ROOT / "step" / "rev12" / f"{prev}.step")).val()
        exp_full = sum(f.Area() for f in svg_logo.logo_faces(lg["width"])[0]) * lg["depth"]
        inside = cut.intersect(base).Volume()
        removed = base.Volume() - part.Volume()
        ok1 = abs(removed - exp_full) < 0.02 * exp_full and abs(inside - exp_full) < 0.02 * exp_full
        rows.append((f"logo {name}: all 5 pieces cut, fully on the face", ok1,
                     f"removed {removed:.1f} mm3, logo area x depth {exp_full:.1f} mm3, cutter inside the part {inside:.1f} mm3"))
        # 2. wall behind the logo floor: rays from 300 floor points inward along -normal
        n = np.array(lg["normal"], float)
        floor_pts = []
        for s in cut.Solids():
            for f in s.Faces():
                if f.geomType() == "PLANE" and abs(np.dot(np.array(f.normalAt().toTuple()), n)) > 0.99 and \
                        np.dot(np.array(f.Center().toTuple()) - np.array(c), n) < -lg["depth"] / 2:
                    vs, tris = f.tessellate(0.05, 0.2)
                    V = np.array([v.toTuple() for v in vs])
                    floor_pts += [V[list(t)].mean(axis=0) for t in tris]
        from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
        from OCP.gp import gp_Dir, gp_Lin
        isect = IntCurvesFace_ShapeIntersector()
        isect.Load(part.wrapped, 1e-6)
        thin = []
        for q in floor_pts:
            isect.Perform(gp_Lin(gp_Pnt(*(q + n * 0.001)), gp_Dir(*(-n))), 0.0, 50.0)
            ws = sorted(isect.WParameter(i) for i in range(1, isect.NbPnt() + 1))
            if len(ws) >= 2:                     # ws[0]: entering at the logo floor; ws[1]: leaving the part
                thin.append(ws[1] - ws[0])
        wmin = min(thin) if thin else float("nan")
        rows.append((f"logo {name}: wall behind the logo >= {WALL_MIN}", bool(thin) and wmin >= WALL_MIN - 0.02,
                     f"least {wmin:.2f} mm over {len(thin)} points on the logo floor (median {np.median(thin):.2f})"))
        # 3. keep-outs
        bb = cut.BoundingBox()
        if key == "panel":
            ok3 = bb.ymax < -80.0 - 2.0 and bb.ymin > -180.0
            rows.append(("logo stand_panel: clear of the hinge leaves (y > -80) and the rubber-foot strip (y < -180)", ok3,
                         f"logo y {bb.ymin:.1f}..{bb.ymax:.1f}, x {bb.xmin:.1f}..{bb.xmax:.1f}"))
        else:
            ok3 = bb.ymin > -192.5 + 10 and bb.ymax < -21 - 10 and bb.zmin > -95.5 + 5 and bb.zmax < -24 - 5
            rows.append((f"logo {name}: at least 5-10 mm inside the face edges", ok3,
                         f"logo y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f}"))
    nf = sum(not r[1] for r in rows)
    lines = ["# Rev13 logo checks", "", f"**{len(rows)} checks, {nf} failures.** Orientation (reads correctly, not mirrored) "
             "was checked on `cad step snapshot` renders from outside: `reports/rev13/audit/img/`.", "",
             "| Check | | Detail |", "|---|---|---|"]
    lines += [f"| {a} | {'PASS' if b else '**FAIL**'} | {c} |" for a, b, c in rows]
    (OUT / "logo_checks.md").write_text("\n".join(lines) + "\n")
    print(f"logo: {len(rows)} checks, {nf} failures")
    for a, b, c in rows:
        print("  ", "PASS" if b else "FAIL", a, "|", c)
    return nf


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    r1 = g["main"]()
    r2 = subprocess.call([sys.executable, str(HERE / "audit_holes.py"), "rev13"])
    r3 = logo_checks()
    sys.exit(1 if (r1 or r2 or r3) else 0)
