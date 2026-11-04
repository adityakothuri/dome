"""Measure the Starlink Mini back-recess interface from Starlink's official STEP.

Writes reports/dish_interface.json, the single source for every dish-side number
the A v41 adapter and base use. Dish frame (CLAUDE.md section 4); h = -9.5 - z.

Run: .venv/bin/python scripts/dish_interface.py
"""
import json
from pathlib import Path

import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Dir, gp_Pln, gp_Pnt

ROOT = Path(__file__).resolve().parent.parent
DISH_STEP = ROOT / "references" / "Starlink_G4_Mini_Dish.stp"


def load_dish():
    return cq.importers.importStep(str(DISH_STEP)).val().Solids()[0]


def section_edges(solid, plane):
    s = BRepAlgoAPI_Section(solid.wrapped, plane, False)
    s.Build()
    return cq.Shape.cast(s.Shape()).Edges()


def h(z):
    return round(-9.5 - z, 2)


def first_hit_x(dish, y, z, side):
    """Innermost dish x (from the recess centre) on a horizontal line at (y, z)."""
    x0, x1 = (5, 130) if side > 0 else (-130, -5)
    probe = cq.Solid.makeBox(x1 - x0, 0.2, 0.2, cq.Vector(x0, y - 0.1, z - 0.1))
    xs = [s.BoundingBox() for s in dish.intersect(probe).Solids() if s.Volume() > 1e-7]
    if not xs:
        return None
    return min(b.xmin for b in xs) if side > 0 else max(b.xmax for b in xs)


def flank_profile(dish):
    """Flank inner face vs height: foot x at the floor, narrowest x above it, flank top."""
    rows = []
    for y in range(-4, -150, -4):
        row = {"y": y}
        for side, key in ((1, "R"), (-1, "L")):
            foot = first_hit_x(dish, y, -7.0, side)
            narrow, narrow_z, top_z = None, None, None
            z = -7.0
            while z > -32:
                v = first_hit_x(dish, y, z, side)
                if v is not None:
                    top_z = z
                    if narrow is None or abs(v) < abs(narrow):
                        narrow, narrow_z = v, z
                z -= 0.5
            row[key] = {
                "foot_x": None if foot is None else round(foot, 2),
                "narrowest_x": None if narrow is None else round(narrow, 2),
                "narrowest_h": None if narrow_z is None else h(narrow_z),
                "overhang": None if (foot is None or narrow is None) else round(abs(foot) - abs(narrow), 2),
                "top_h": None if top_z is None else h(top_z),
            }
        rows.append(row)
    return rows


def divots(dish):
    out = []
    for cx, cy in [(23.3, -43), (-23.3, -43), (41.2, -73), (-41.2, -73)]:
        d = {}
        for z in (-6.45, -5.5, -4.6):
            es = [e.BoundingBox() for e in section_edges(dish, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)))]
            es = [b for b in es if cx - 15 < b.xmin and b.xmax < cx + 15 and cy - 8 < b.ymin and b.ymax < cy + 8]
            x0, x1 = min(b.xmin for b in es), max(b.xmax for b in es)
            y0, y1 = min(b.ymin for b in es), max(b.ymax for b in es)
            d[f"z{z}"] = {"x": [round(x0, 2), round(x1, 2)], "y": [round(y0, 2), round(y1, 2)],
                          "len": round(x1 - x0, 2), "wid": round(y1 - y0, 2)}
        top = d["z-6.45"]
        floor_z = None
        z = -6.4
        while z < -3.0:
            probe = cq.Solid.makeBox(1, 1, 0.05, cq.Vector((top["x"][0] + top["x"][1]) / 2 - 0.5,
                                                           (top["y"][0] + top["y"][1]) / 2 - 0.5, z))
            if dish.intersect(probe).Volume() > 1e-6:
                floor_z = z
                break
            z += 0.05
        out.append({"centre": [round((top["x"][0] + top["x"][1]) / 2, 2), round((top["y"][0] + top["y"][1]) / 2, 2)],
                    "sections": d, "bottom_z": None if floor_z is None else round(floor_z, 2),
                    "depth": None if floor_z is None else round(floor_z - (-6.46), 2)})
    return out


def port_pocket(dish):
    """YZ sections through the port-end pocket: back wall and roof underside."""
    out = {}
    for x in (-36, -30, -24, 24, 30, 36, 0):
        es = section_edges(dish, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)))
        segs = []
        for e in es:
            b = e.BoundingBox()
            if -12 <= b.ymin and b.ymax <= 20 and b.zmin >= -35 and b.zmax <= -2:
                segs.append({"y": [round(b.ymin, 2), round(b.ymax, 2)], "z": [round(b.zmin, 2), round(b.zmax, 2)],
                             "h": [h(b.zmax), h(b.zmin)]})
        out[str(x)] = segs
    return out


def main():
    dish = load_dish()
    bb = dish.BoundingBox()
    data = {
        "source": "references/Starlink_G4_Mini_Dish.stp (Starlink official)",
        "status": "measured in CAD from the STEP; NOT yet confirmed on a physical dish",
        "dish_bbox": [[round(bb.xmin, 2), round(bb.xmax, 2)], [round(bb.ymin, 2), round(bb.ymax, 2)],
                      [round(bb.zmin, 2), round(bb.zmax, 2)]],
        "recess_floor_z": -6.46,
        "flank_profile": flank_profile(dish),
        "divots": divots(dish),
        "port_pocket_sections": port_pocket(dish),
    }
    out = ROOT / "reports" / "dish_interface.json"
    out.write_text(json.dumps(data, indent=1))
    print("wrote", out)
    for r in data["flank_profile"]:
        R = r["R"]
        if R["overhang"]:
            print(f"y {r['y']:5}: foot {R['foot_x']}, narrowest {R['narrowest_x']} at h {R['narrowest_h']}, "
                  f"overhang {R['overhang']}, top h {R['top_h']}")
    for d in data["divots"]:
        s = d["sections"]["z-6.45"]
        print(f"divot {d['centre']}: {s['len']} x {s['wid']} at floor, depth {d['depth']}")


if __name__ == "__main__":
    main()
