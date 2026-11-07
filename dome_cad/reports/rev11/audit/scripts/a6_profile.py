"""Audit A6: hole-radius profile along every screw axis, through every part on that axis (rev10 STEPs, dish frame).
For each station t along the axis, r_void = smallest radius (0..6 mm) at which the part has material (8 azimuths).
Segments of constant r_void give countersinks, clearance holes, insert holes, hole floors. Read-only."""
import json, math, sys
from pathlib import Path
import numpy as np
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON
ROOT = Path(__file__).resolve().parents[4]
L = lambda n: cq.importers.importStep(str(ROOT / f"step/rev11/dome_p1r11_{n}.step")).val()
P = {n: L(n) for n in ["a_shell", "a_cover", "adapter", "stand_bar", "stand_panel", "b_side_r", "b_side_r_lid"]}
CL = {n: BRepClass3d_SolidClassifier(s.wrapped) for n, s in P.items()}
RS = np.round(np.arange(0.0, 6.01, 0.05), 3)

def inside(n, p):
    CL[n].Perform(gp_Pnt(*p), 1e-7)
    return CL[n].State() == TopAbs_IN

def profile(origin, d, t0, t1, parts, step=0.25):
    d = np.array(d, float); d /= np.linalg.norm(d)
    a = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(d, a)
    az = [(math.cos(th) * a + math.sin(th) * b) for th in np.linspace(0, 2 * math.pi, 4, endpoint=False)]
    def solid_at(n, c, r):
        return sum(inside(n, c + r * u) for u in az) >= 3
    segs = []
    for t in np.arange(t0, t1 + 1e-9, step):
        c = np.array(origin) + t * d
        row = {}
        for n in parts:
            if solid_at(n, c, 0.0):
                row[n] = 0.0; continue
            if not solid_at(n, c, 6.0):
                row[n] = None; continue
            lo, hi = 0.0, 6.0
            for _ in range(7):
                mid = (lo + hi) / 2
                if solid_at(n, c, mid): hi = mid
                else: lo = mid
            row[n] = round(round(hi / 0.1) * 0.1, 1)
        segs.append((round(float(t), 2), row))
    # compress
    out = []
    for n in parts:
        cur = None
        for t, row in segs:
            v = row[n]
            if cur and cur[2] == v:
                cur[1] = t
            else:
                if cur: out.append(cur)
                cur = [t, t, v, n]
        out.append(cur)
    return [c for c in out if c[2] is not None]

D = 86.0
z = lambda h: -9.5 - h
cases = {}
# cover screws: axis +z (from outside the stand bar inward), t = distance from the bar's outer face z -102
for (x, y) in [(47.4, -20.0), (61.9, -48.0), (69.0, -135.0), (52.7, -187.5)]:
    cases[f"cover screw ({x}, {y})"] = ((x, y, -102.0), (0, 0, 1), 0.0, 20.0, ["stand_bar", "a_cover", "a_shell"])
# adapter screws: from the dish face of the adapter (z -6.5 = h -3) toward -z
for (x, y) in [(51.5, -38.0), (60.0, -140.0)]:
    cases[f"adapter screw ({x}, {y})"] = ((x, y, -6.5), (0, 0, -1), 0.0, 12.0, ["adapter", "a_shell"])
# pack screw (right): from the pack rear face y -192.5 along +y
cases["pack screw M4 (71, -65.5)"] = ((71.0, -192.5, -65.5), (0, 1, 0), 0.0, 40.0, ["b_side_r", "a_shell"])
# lid screws: from the lid's dish side z -22.2 toward -z
for (x, y) in [(82.0, -187.1), (131.0, -26.4)]:
    cases[f"pack lid screw ({x}, {y})"] = ((x, y, -22.2), (0, 0, -1), 0.0, 12.0, ["b_side_r_lid", "b_side_r"])
# hinge screws into the bar: from the bar outer face z -102 toward +z
for x in (29.1, 46.9):
    cases[f"hinge screw bar ({x}, -46.0)"] = ((x, -46.0, -102.5), (0, 0, 1), 0.0, 8.0, ["stand_bar", "a_cover"])
# hinge screws into the panel: axis from the panel's cylinder face
pan = P["stand_panel"]
for f in pan.Faces():
    if f.geomType() == "CYLINDER" and abs(f._geomAdaptor().Cylinder().Radius() - 2.8) < 0.01:
        ax = f._geomAdaptor().Cylinder().Axis(); dd = ax.Direction(); c = f.Center()
        dv = np.array([dd.X(), dd.Y(), dd.Z()])
        o = np.array([c.x, c.y, c.z]) - 6 * dv
        cases[f"hinge screw panel x {c.x:.0f}"] = (tuple(o), tuple(dv), 0.0, 12.0, ["stand_panel"])
        cases[f"hinge screw panel x {c.x:.0f} (reverse)"] = (tuple(o + 12 * dv), tuple(-dv), 0.0, 12.0, ["stand_panel"])
        break
res = {}
for k, (o, d, t0, t1, parts) in cases.items():
    res[k] = profile(o, d, t0, t1, parts)
    print("==", k, "origin", [round(v, 2) for v in o], "dir", [round(v, 3) for v in d])
    for s in res[k]:
        print(f"   t {s[0]:6.2f}..{s[1]:6.2f}  r_void {s[2]:4.2f}  {s[3]}")
json.dump(res, open(ROOT / "reports/rev11/audit/a6_profiles.json", "w"), indent=1)
