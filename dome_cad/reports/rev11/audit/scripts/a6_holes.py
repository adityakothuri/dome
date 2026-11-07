"""Audit A6 helper: list every cylindrical hole (r 1.4..4.5) in each rev10 part with its axis, grouped by axis line."""
import json
from collections import defaultdict
from pathlib import Path
import cadquery as cq
ROOT = Path(__file__).resolve().parents[4]
PARTS = ["a_shell", "a_cover", "adapter", "stand_bar", "stand_panel", "b_side_r", "b_side_r_lid", "well_cover"]
out = {}
for p in PARTS:
    s = cq.importers.importStep(str(ROOT / f"step/rev11/dome_p1r11_{p}.step")).val()
    g = defaultdict(list)
    for f in s.Faces():
        if f.geomType() != "CYLINDER":
            continue
        cy = f._geomAdaptor().Cylinder(); r = cy.Radius()
        if not 1.0 <= r <= 4.6:
            continue
        ax = cy.Axis(); d = ax.Direction(); l = ax.Location()
        dv = (round(abs(d.X()), 3), round(abs(d.Y()), 3), round(abs(d.Z()), 3))
        bb = f.BoundingBox()
        # axis line key: the two coordinates perpendicular to the main direction
        k = max(range(3), key=lambda i: dv[i])
        c = [ (bb.xmin+bb.xmax)/2, (bb.ymin+bb.ymax)/2, (bb.zmin+bb.zmax)/2 ]
        perp = tuple(round(c[i], 1) for i in range(3) if i != k)
        rng = [(bb.xmin, bb.xmax), (bb.ymin, bb.ymax), (bb.zmin, bb.zmax)][k]
        g[("xyz"[k], perp)].append((round(r, 2), round(rng[0], 2), round(rng[1], 2)))
    out[p] = {f"{k[0]} @ {k[1]}": sorted(v, key=lambda t: t[1]) for k, v in sorted(g.items())}
    print("==", p)
    for k, v in out[p].items():
        print("  ", k, v)
json.dump(out, open(ROOT / "reports/rev11/audit/a6_holes.json", "w"), indent=1)
