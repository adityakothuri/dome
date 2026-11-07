"""Audit A3: interference table (overlap volume) for printed parts, bought parts, connector bodies and zones, plus audit-added
bodies that rev10 does not model: the Starlink DC plug body (Starlink cable drawing: 13.3 OD x 34.45, 5.5 x 2.5 barrel) in
the Mini's DC socket, and the cable bend it needs to reach the M12 gland. Every boolean result of 0 for a pair closer than
0.5 mm is re-checked by point classification (A1 showed OCC booleans can silently return 0 on coincident geometry)."""
import json, math, random, sys
from pathlib import Path
import numpy as np
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import rev11_layout as R11  # noqa
import rev10_layout as R  # noqa
import rev11_layout  # noqa
import rev10_parts as RP  # noqa
import layout_p1 as L     # noqa
from audit_v53 import common, dist  # noqa
ST = ROOT / "step/rev11"
HOUSING = ["a_shell", "a_cover", "adapter", "well_cover", "heat_plate", "stand_bar", "stand_panel", "b_side_r", "b_side_l",
           "b_side_r_lid", "b_side_l_lid"]
P = {n: cq.importers.importStep(str(ST / f"dome_p1r11_{n}.step")).val() for n in HOUSING}
dish = cq.importers.importStep(str(ROOT / "references/Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
BO = {n: s for n, (s, g, c) in RP.bought().items()}
Z = {n: s for n, (s, k) in RP.zones().items()}
KIND = {n: v["kind"] for n, v in R.ZONES.items()}

# ---- audit-added bodies (dish frame). DC socket measured from the Starlink STEP: opening x -16..-4, z -9..-19, face y 12.5
PLUG_X, PLUG_Z, FACE_Y, PLUG_L, PLUG_R = -10.0, -14.0, 12.5, 34.45, 13.3 / 2
plug = cq.Solid.makeCylinder(PLUG_R, PLUG_L, cq.Vector(PLUG_X, FACE_Y - 0.05, PLUG_Z), cq.Vector(0, -1, 0))
ADD = {"AUDIT Starlink DC plug body (13.3 x 34.45, straight)": plug}
# shortest cable path from the plug tail to the M12 gland (axis z through (-13, -22)): straight 90 deg bend at R = 4 x OD
# (4.5 mm 18 AWG pigtail -> R 18) starting at the plug tail; the cable's vertical leg lands at y = tail - R
tail_y = FACE_Y - PLUG_L
R_b, OD = 18.0, 4.5
ADD["AUDIT cable 90deg bend room after plug (R 18)"] = (cq.Workplane("YZ").workplane(offset=PLUG_X - OD / 2)
    .center(tail_y - R_b / 2, PLUG_Z - R_b / 2).rect(R_b + OD, R_b + OD).extrude(OD).val())
# right-angle plug alternative: body 12 tall from the socket face, cable leaves toward -z
ra = cq.Solid.makeBox(13.3, 14.0, 13.3, cq.Vector(PLUG_X - 6.65, FACE_Y - 14.0, PLUG_Z - 6.65))
ADD["AUDIT right-angle plug alternative (13.3 x 14 x 13.3)"] = ra
gl = {g["name"]: g for g in [dict(name="M12 Starlink DC", x=-13.0, y=-22.0)]}
res = dict(added=dict(plug_tail_y=tail_y, gland_axis_y=-22.0, well_inner_y=-36.0,
                      note="the gland sits directly over the straight plug's tail (y -21.95 vs -22.0): no room for any bend"))

def pts_check(a, b, n=3000):
    """fraction of random points in the bbox intersection that are inside both solids"""
    ba, bb = a.BoundingBox(), b.BoundingBox()
    lo = [max(ba.xmin, bb.xmin), max(ba.ymin, bb.ymin), max(ba.zmin, bb.zmin)]
    hi = [min(ba.xmax, bb.xmax), min(ba.ymax, bb.ymax), min(ba.zmax, bb.zmax)]
    if any(h <= l for l, h in zip(lo, hi)):
        return 0.0, 0
    ca, cb = BRepClass3d_SolidClassifier(a.wrapped), BRepClass3d_SolidClassifier(b.wrapped)
    random.seed(0); hit = 0
    for _ in range(n):
        p = gp_Pnt(*[random.uniform(l, h) for l, h in zip(lo, hi)])
        ca.Perform(p, 1e-6)
        if ca.State() != TopAbs_IN: continue
        cb.Perform(p, 1e-6)
        if cb.State() == TopAbs_IN: hit += 1
    vol = np.prod([h - l for l, h in zip(lo, hi)])
    return vol * hit / n, hit

rows = []
def pair(an, a, bn, b, group):
    v = common(a, b); d = dist(a, b)
    r = dict(group=group, a=an, b=bn, overlap_mm3=round(v, 2), clearance_mm=round(d, 2))
    if v <= 0.05 and d < 0.5:
        pv, hits = pts_check(a, b)
        r["point_check_mm3"] = round(pv, 2); r["point_hits"] = hits
    rows.append(r)

# printed parts vs dish (right-half rule: mirror the left pack/lid)
for n in HOUSING:
    s = P[n].mirror("YZ") if n.startswith("b_side_l") else P[n]
    pair(n, s, "Starlink dish", dish, "housing vs dish")
for i, a in enumerate(HOUSING):
    for b in HOUSING[i + 1:]:
        pair(a, P[a], b, P[b], "housing vs housing")
things = {**BO, **{f"zone: {k}": v for k, v in Z.items()}, **ADD}
for n, s in things.items():
    for h in HOUSING:
        pair(n, s, h, P[h], "part/zone vs housing")
for n, s in ADD.items():
    pair(n, s, "Starlink dish", dish, "added vs dish")
names = list(things)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        ka = KIND.get(a.replace("zone: ", ""), "part"); kb = KIND.get(b.replace("zone: ", ""), "part")
        if ka == "wire" and kb == "wire":
            continue
        pair(a, things[a], b, things[b], "part/zone vs part/zone")
json.dump(dict(rows=rows, **res), open(ROOT / "reports/rev11/audit/a3_interference.json", "w"), indent=1)
ov = [r for r in rows if r["overlap_mm3"] > 0.05 or r.get("point_check_mm3", 0) > 0.05]
print(len(rows), "pairs;", len(ov), "with overlap")
for r in ov:
    print(r)
