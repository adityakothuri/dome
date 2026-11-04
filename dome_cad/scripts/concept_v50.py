"""Concept CAD for Dome v50 (hinged battery base). Simple massing for approval only: blocks, hinge, prop, cassette
fronts and the interior layout zones. Numbers from scripts/layout_v50.py. Not for printing.

Run: .venv/bin/python scripts/concept_v50.py   -> step/concept/dome_v50_concept_{0,20,40}deg.step
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_v50 as L  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "step" / "concept"


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl_x(x0, x1, y, z, r):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def d2g(shape, th):
    hy, hz = L.HINGE_D
    gy, gz = L.HINGE_G
    return (shape.translate(cq.Vector(0, -hy, -hz)).rotate(cq.Vector(), cq.Vector(1, 0, 0), th)
            .translate(cq.Vector(0, gy, gz)))


def d2g_pt(y, z, th):
    t = math.radians(th)
    dy, dz = y - L.HINGE_D[0], z - L.HINGE_D[1]
    return (dy * math.cos(t) - dz * math.sin(t) + L.HINGE_G[0], dy * math.sin(t) + dz * math.cos(t) + L.HINGE_G[1])


def slider_y(th):
    pz = -9.5 - L.RACK["h_pin"]
    by, bz = L.PROP["pivot_G"]
    best = min(((abs(math.hypot(*(a - b for a, b in zip(d2g_pt(y / 20, pz, th), (by, bz)))) - L.PROP["L"]), y / 20)
                for y in range(int(L.RACK["y0"] * 20), int(L.RACK["y1"] * 20))))
    return best[1]


def base_shell():
    X, Y1, T = L.BASE_X, L.BASE_Y1, L.BASE_T
    b = (cq.Workplane("XY").workplane(offset=-T).center(0, Y1 / 2).rect(2 * X, Y1).extrude(T)
         .edges("|Z").fillet(L.BASE_R).faces(">Z").edges().chamfer(L.LID_CH).val())
    # cassette fronts: shallow 0.6 mm reveal round each plate on the left face
    for y in L.BAY_YS:
        b = b.cut(box(-X - 1, -X + 0.6, y, y + L.BAY["w"], L.INNER_Z[0], L.INNER_Z[1]))
    # hinge knuckles on the rear edge
    gy, gz = L.HINGE_G
    for x0, x1 in L.KNUCKLE["base_x"]:
        b = b.fuse(cyl_x(x0, x1, gy, gz, L.KNUCKLE["r"]).fuse(box(x0, x1, gy, gy + 12, -1, gz)))
    # prop pivot lugs
    by, bz = L.PROP["pivot_G"]
    for xa, xb in ((L.PROP["w"] / 2 + 0.4, L.PROP["w"] / 2 + 6.4), (-L.PROP["w"] / 2 - 6.4, -L.PROP["w"] / 2 - 0.4)):
        b = b.fuse(box(xa, xb, by - 9, by + 9, -1, bz).fuse(cyl_x(xa, xb, by, bz, 6)))
    return b


def cassette_plates():
    X = L.BASE_X
    out = []
    for i, y in enumerate(L.BAY_YS):
        p = box(-X + 0.1, -X + 2.0, y + 0.3, y + L.BAY["w"] - 0.3, L.INNER_Z[0] + 0.3, L.INNER_Z[1] - 0.3)
        knob = cyl_x(-X - 3.0, -X + 0.2, y + L.BAY["w"] / 2, L.INNER_Z[1] - 5.0, 7.0)
        out.append((f"B{i + 1}_front", p.fuse(knob)))
    return out


def frame():
    """Tilt frame: the v41 base's interface region cut at h 24 (dish frame), plus hinge knuckles."""
    base41 = cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_base.step")).val()
    f = base41.intersect(box(-150, 150, -160, 20, -9.5 - L.FRAME_H, 0))
    f = max(f.Solids(), key=lambda s: s.Volume())
    hy, hz = L.HINGE_D
    for x0, x1 in L.KNUCKLE["frame_x"]:
        f = f.fuse(cyl_x(x0, x1, hy, hz, L.KNUCKLE["r"]).fuse(box(x0, x1, hy, -146, hz - L.KNUCKLE["r"], -10)))
    return f


def prop(th):
    yp = slider_y(th)
    by, bz = L.PROP["pivot_G"]
    sy, sz = d2g_pt(yp, -9.5 - L.RACK["h_pin"], th)
    ang = math.degrees(math.atan2(sz - bz, sy - by))
    pl, w, t = L.PROP["L"], L.PROP["w"], L.PROP["t"]
    bar = box(-w / 2, w / 2, -6, pl + 6, -t / 2, t / 2)
    return bar.rotate(cq.Vector(), cq.Vector(1, 0, 0), ang).translate(cq.Vector(0, by, bz))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    adapter = cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_adapter.step")).val()
    fr = frame()
    base = base_shell()
    plates = cassette_plates()
    pin = cyl_x(-134, 134, L.HINGE_G[0], L.HINGE_G[1], L.PIN["d"] / 2)
    grey = lambda g: cq.Color(g, g, g)  # noqa: E731
    for th in (0, 20, 40):
        a = cq.Assembly(name=f"dome_v50_concept_{th}deg")
        a.add(cq.Workplane().add(d2g(dish, th)), name="starlink_mini", color=grey(0.86))
        a.add(cq.Workplane().add(d2g(adapter, th)), name="adapter", color=grey(0.15))
        a.add(cq.Workplane().add(d2g(fr, th)), name="tilt_frame", color=grey(0.13))
        a.add(cq.Workplane().add(base), name="base", color=grey(0.11))
        a.add(cq.Workplane().add(pin), name="hinge_pin", color=grey(0.7))
        for n, p in plates:
            a.add(cq.Workplane().add(p), name=n, color=grey(0.2))
        if th > 0:
            a.add(cq.Workplane().add(prop(th)), name="prop", color=grey(0.35))
        a.save(str(OUT / f"dome_v50_concept_{th}deg.step"))
        print("wrote", f"dome_v50_concept_{th}deg.step", "prop slider y", round(slider_y(th), 1) if th else "-")
    # layout plan (interior zones) for a top-down view
    a = cq.Assembly(name="dome_v50_concept_layout")
    a.add(cq.Workplane().add(base.cut(box(-200, 200, -10, 320, L.INNER_Z[0], 40))), name="base_floor", color=grey(0.25))
    cols = {"A_battery": (0.2, 0.45, 0.85), "pi_stack": (0.2, 0.7, 0.3), "pcb": (0.9, 0.6, 0.1), "fuse_block": (0.8, 0.2, 0.2),
            "pi_plug_room": (0.6, 0.85, 0.6), "wire_channel": (0.6, 0.6, 0.6), "front_ports": (0.7, 0.5, 0.8)}
    for zn, z in L.ZONES.items():
        a.add(cq.Workplane().add(box(*z["box"])), name=zn, color=cq.Color(*cols.get(zn, (0.5, 0.5, 0.5))))
    for i, y in enumerate(L.BAY_YS):
        a.add(cq.Workplane().add(box(-L.BASE_X + 2, L.BAY["x1"] - 0.5, y + 0.5, y + L.BAY["w"] - 0.5, L.INNER_Z[0], L.INNER_Z[0] + 29)),
              name=f"B{i + 1}_cassette", color=cq.Color(0.2, 0.45, 0.85))
    a.save(str(OUT / "dome_v50_concept_layout.step"))
    print("wrote layout")


if __name__ == "__main__":
    main()
