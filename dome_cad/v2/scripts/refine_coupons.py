"""Two calibration coupons cut from the built A base (review 2, MUST FIX 1): print them first and try them with the real aluminium lid and the
real board before the 27 h A base. Run after kit.py: .venv/bin/python v2/scripts/refine_coupons.py
- coupon_lid_ring: the A base from d 41.0 to the fence top: wall ring, fence, bottom lip, every lid and hinge boss with its stop and insert hole.
  Two diagonal ties at the bed face hold it square; measure both diagonals before trying the lid (they must match within 0.3).
  Set the inserts first. The cut lid must drop into the fence by itself, and all 10 screws must start.
- coupon_board_posts: the six printed board posts' top 7.0 mm (deep enough for the M3 x 5.7 inserts) (as in the base) plus dummies at the two brass-standoff places, on a 1.6 mm web.
  The real board must sit on all eight with all eight screws starting.
Both lie as the base prints (dish side down) and come out of the same slicer settings, XY shrinkage compensation included."""
from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq

V2 = Path(__file__).resolve().parents[1]
import os
KIT = os.environ.get("DOME_KIT", "kitV")
K = V2 / "out" / "step" / KIT
STL = V2 / "out" / f"print_{KIT}"
DROP = 21.54 if KIT == "kitF" else 0.0        # flat kit: every part stands DROP further off the dish (kit.py TD)
LV = {"BRD_D0": 30.14, "WALLTOP": 48.23, "A_TOP": 50.83}     # from kit.py's level line (board V19)
z = lambda d: -6.46 - d - DROP
V = cq.Vector


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def load(n):
    return cq.importers.importStep(str(K / f"{n}.step")).val()


def export(name, s):
    s = s.clean()
    sol = s.Solids()
    assert len(sol) == 1 and s.isValid(), f"{name}: {len(sol)} solids, valid {s.isValid()}"
    cq.exporters.export(cq.Workplane(obj=s), str(K / f"{name}.step"))
    p = s.rotate(V(0, 0, 0), V(1, 0, 0), 180)                  # dish side down, as the base prints
    bb = p.BoundingBox()
    p = p.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    cq.exporters.export(cq.Workplane(obj=p), str(STL / f"{name}.stl"), tolerance=0.02, angularTolerance=0.15)
    bb = p.BoundingBox()
    return dict(size=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)], cm3=round(s.Volume() / 1000, 1), valid=s.isValid())


def main():
    base = load("A_base")
    out = {}
    ring = base.intersect(box(-300, 300, -300, 300, z(LV["A_TOP"] + 0.5), z(41.0)))
    bb = ring.BoundingBox()                                         # review 3: two diagonal ties at the bed face so the free ring keeps its shape off the bed
    x0, x1, y0, y1 = bb.xmin + 1.5, bb.xmax - 1.5, bb.ymin + 1.5, bb.ymax - 1.5
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))):
        L = math.hypot(bx - ax, by - ay)
        tie = box(0, L, -2.0, 2.0, z(41.0 + 1.6), z(41.0)).rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(by - ay, bx - ax))).translate(V(ax, ay, 0))
        ring = ring.fuse(tie.intersect(box(bb.xmin, bb.xmax, bb.ymin, bb.ymax, -300, 300)))
    out["coupon_lid_ring"] = export("coupon_lid_ring", ring)
    pts = []
    for i in range(10, 18):
        bb = load(f"ref_screw_brd_{i}").BoundingBox()
        pts.append(((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2))
    d0, d1 = LV["BRD_D0"] - 7.0, LV["BRD_D0"]
    posts = []
    for x, y in pts:
        p = base.intersect(box(x - 6, x + 6, y - 6, y + 6, z(d1), z(d0)))
        if p.Volume() < 30:                                         # brass standoff place: a printed dummy post with an M3 pilot
            p = cq.Solid.makeCylinder(3.5, d1 - d0, V(x, y, z(d1)), V(0, 0, 1)).cut(cq.Solid.makeCylinder(1.25, d1 - d0 + 1, V(x, y, z(d1) - 0.5), V(0, 0, 1)))
        posts.append(p)
    cx, cy = sum(x for x, _ in pts) / 8, sum(y for _, y in pts) / 8
    order = sorted(pts, key=lambda q: math.atan2(q[1] - cy, q[0] - cx))
    s = posts[0]
    for p in posts[1:]:
        s = s.fuse(p)
    for a, b in zip(order, order[1:] + order[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        bar = box(0, L, -2.0, 2.0, z(d0 + 1.6), z(d0)).rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).translate(V(a[0], a[1], 0))
        s = s.fuse(bar)
    for x, y in pts:                                                # keep each screw's hole open through the web
        s = s.cut(cq.Solid.makeCylinder(1.25, 10, V(x, y, z(d1) - 1), V(0, 0, 1))) if base.intersect(box(x - 6, x + 6, y - 6, y + 6, z(d1), z(d0))).Volume() < 30 else s
    out["coupon_board_posts"] = export("coupon_board_posts", s)
    (V2 / "state" / ("coupons.json" if KIT == "kitV" else f"coupons_{KIT}.json")).write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
