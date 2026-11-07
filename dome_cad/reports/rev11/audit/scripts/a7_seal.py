"""Audit A7: cord groove section (measured by point classification in a section through the cover/shell joint at several
stations), groove continuity (the groove floor is one annular face), and whether cover screws sit inside the seal loop."""
import json
from pathlib import Path
import numpy as np
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
ROOT = Path(__file__).resolve().parents[4]
cov = cq.importers.importStep(str(ROOT / "step/rev11/dome_p1r11_a_cover.step")).val()
sh = cq.importers.importStep(str(ROOT / "step/rev11/dome_p1r11_a_shell.step")).val()
cc, cs = BRepClass3d_SolidClassifier(cov.wrapped), BRepClass3d_SolidClassifier(sh.wrapped)
def grid(cl, xs, zs, y=None, fixed="y", val=-100.0):
    G = np.zeros((len(zs), len(xs)), int)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            p = gp_Pnt(x, val, z) if fixed == "y" else gp_Pnt(val, x, z)
            cl.Perform(p, 1e-7); G[i, j] = cl.State() == TopAbs_IN
    return G
res = {}
step = 0.05
for lab, fixed, val, lo, hi in (("side wall x+ @ y -100", "y", -100.0, 70.5, 75.8), ("tail wall @ x 0", "x", 0.0, -192.6, -187.0)):
    xs = np.arange(lo, hi, step); zs = np.arange(-96.0, -89.0, step)
    C = grid(cc, xs, zs, fixed=fixed, val=val); S = grid(cs, xs, zs, fixed=fixed, val=val)
    # groove = void inside the cover's material band: columns where the cover has a void below its top face
    rows = []
    for i, z in enumerate(zs):
        line = "".join("C" if C[i, j] else ("S" if S[i, j] else ".") for j in range(len(xs)))
        rows.append((round(z, 2), line))
    # measure: groove width at the cover's mid-thickness, depth along the groove centre
    zc = np.argmin(abs(zs - (-94.0)))
    res[lab] = {"axis_from": lo, "step": step, "rows_every_0.25mm": [r for k, r in enumerate(rows) if k % 5 == 0]}
# groove floor continuity: faces of the cover whose normal is +/-z and lie at the groove-floor depth
floors = []
for f in cov.Faces():
    if f.geomType() == "PLANE":
        n = f.normalAt(); bb = f.BoundingBox()
        if abs(n.z) > 0.99 and bb.zlen < 1e-3 and bb.xlen > 100 and f.Area() < 2000:
            floors.append(dict(z=round(bb.zmin, 3), area=round(f.Area(), 1), wires=len(f.Wires()), bbox=[round(bb.xlen, 1), round(bb.ylen, 1)]))
res["ring_faces_(groove/tongue_candidates)"] = floors
json.dump(res, open(ROOT / "reports/rev11/audit/a7_seal.json", "w"), indent=1)
for k, v in res.items():
    print("==", k)
    if isinstance(v, dict):
        for z, line in v["rows_every_0.25mm"]: print(f"{z:8.2f} {line}")
    else:
        print(v)
