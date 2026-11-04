"""Concept CAD for Dome v51: compact core ("dome") under the Starlink Mini, hinged tilt frame 0..90 deg, three B packs
latching onto the core's three open sides. Simple massing for approval only; not for printing.

Run: .venv/bin/python scripts/concept_v51.py   -> step/concept/dome_v51_concept_*.step
"""
import math
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "step" / "concept"

# ---- concept numbers (G frame: X across, Y forward from the core's rear face, Z up from the core's top) ----
CORE = dict(x=80.0, y1=216.0, t=40.0, r=10.0, ch=2.0)       # 160 x 216 x 40
PACK = dict(l=160.0, w=89.0, t=40.0, r=6.0, gap=1.0)          # B pack shell, flush with the core
HINGE_D, HINGE_G = (-152.0, -26.0), (-2.0, 8.0)              # hinge axis in the dish frame / G frame
KN_R = 7.5
BASE_KN = ((-78.0, -64.0), (-36.0, -20.0), (20.0, 36.0), (64.0, 78.0))
FRAME_KN = ((-60.0, -40.0), (40.0, 60.0))
PROP = dict(pivot=(16.0, 8.0), L=30.0, w=30.0, t=8.0)
RACK_Z = -17.5                                                # slider pin height in the dish frame (h 8)
RACK_Y = (-142.0, -100.0)
ZONES = {  # interior, G frame boxes
    "ports (rear wall)": ((-77, 77, 3, 21, -37, -3), (0.7, 0.5, 0.8)),
    "PCB 152 x 47": ((-76, 76, 23, 70, -33, -17), (0.9, 0.6, 0.1)),
    "A battery 142 x 85 x 25": ((-77, 8.6, 72, 213, -37, -11.5), (0.2, 0.45, 0.85)),
    "Pi 5 + NVMe + Witty": ((14, 77, 72, 157, -37, -5), (0.2, 0.7, 0.3)),
    "Pi plug room": ((14, 77, 157, 174, -37, -5), (0.6, 0.85, 0.6)),
    "fuse block": ((14, 74, 176, 204, -37, -11), (0.8, 0.2, 0.2)),
}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl_x(x0, x1, y, z, r):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def rbox(x0, x1, y0, y1, z0, z1, r, ch=0.0):
    w = cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0).extrude(z1 - z0)
    w = w.edges("|Z").fillet(r)
    if ch:
        w = w.faces(">Z").edges().chamfer(ch)
    return w.val()


def d2g(shape, th):
    return (shape.translate(cq.Vector(0, -HINGE_D[0], -HINGE_D[1])).rotate(cq.Vector(), cq.Vector(1, 0, 0), th)
            .translate(cq.Vector(0, *HINGE_G)))


def d2g_pt(y, z, th):
    t = math.radians(th)
    dy, dz = y - HINGE_D[0], z - HINGE_D[1]
    return dy * math.cos(t) - dz * math.sin(t) + HINGE_G[0], dy * math.sin(t) + dz * math.cos(t) + HINGE_G[1]


def slider_y(th):
    by, bz = PROP["pivot"]
    cands = [y / 20 for y in range(int(RACK_Y[0] * 20), int(RACK_Y[1] * 20))]
    return min(cands, key=lambda y: abs(math.hypot(*(a - b for a, b in zip(d2g_pt(y, RACK_Z, th), (by, bz)))) - PROP["L"]))


def core():
    c = rbox(-CORE["x"], CORE["x"], 0, CORE["y1"], -CORE["t"], 0, CORE["r"], CORE["ch"])
    for x0, x1 in BASE_KN:
        c = c.fuse(cyl_x(x0, x1, HINGE_G[0], HINGE_G[1], KN_R).fuse(box(x0, x1, HINGE_G[0] - KN_R, 0, -0.5, HINGE_G[1])))
    by, bz = PROP["pivot"]
    for xa, xb in ((PROP["w"] / 2 + 0.4, PROP["w"] / 2 + 5.4), (-PROP["w"] / 2 - 5.4, -PROP["w"] / 2 - 0.4)):
        c = c.fuse(box(xa, xb, by - 7, by + 7, -0.5, bz).fuse(cyl_x(xa, xb, by, bz, 5)))
    for i, x in enumerate((-60, -40, -20, 0, 20, 40, 60)):                     # rear-wall ports
        c = c.cut(cq.Solid.makeCylinder(5.5 if i % 2 else 6.0, 4, cq.Vector(x, -1, -20), cq.Vector(0, 1, 0)))
    return c


def packs():
    g = PACK["gap"]
    y0 = CORE["y1"] - PACK["l"]
    return {
        "B1_left": rbox(-CORE["x"] - g - PACK["w"], -CORE["x"] - g, y0, CORE["y1"], -CORE["t"], 0, PACK["r"], CORE["ch"]),
        "B2_right": rbox(CORE["x"] + g, CORE["x"] + g + PACK["w"], y0, CORE["y1"], -CORE["t"], 0, PACK["r"], CORE["ch"]),
        "B3_front": rbox(-PACK["l"] / 2, PACK["l"] / 2, CORE["y1"] + g, CORE["y1"] + g + PACK["w"], -CORE["t"], 0, PACK["r"], CORE["ch"]),
    }


def frame():
    base41 = cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_base.step")).val()
    f = max(base41.intersect(box(-150, 150, -160, 20, -33.5, 0)).Solids(), key=lambda s: s.Volume())
    for x0, x1 in FRAME_KN:
        f = f.fuse(cyl_x(x0, x1, HINGE_D[0], HINGE_D[1], KN_R).fuse(box(x0, x1, HINGE_D[0], -146, HINGE_D[1] - KN_R, -10)))
    for x0, x1 in BASE_KN:                                                     # relief round the base knuckles
        f = f.cut(cyl_x(x0 - 0.4, x1 + 0.4, HINGE_D[0], HINGE_D[1], 9.3))
    for sx in (1, -1):                                                         # rack rails
        xa, xb = sorted((sx * (PROP["w"] / 2 + 6.0), sx * (PROP["w"] / 2 + 10.0)))   # outboard of the pivot lugs
        f = f.fuse(box(xa, xb, RACK_Y[0] - 3, RACK_Y[1] + 3, -33.5 + 9, -11.5))
    return f


def prop(th):
    by, bz = PROP["pivot"]
    sy, sz = d2g_pt(slider_y(th), RACK_Z, th)
    ang = math.degrees(math.atan2(sz - bz, sy - by))
    bar = rbox(-PROP["w"] / 2, PROP["w"] / 2, -5, PROP["L"] + 5, -PROP["t"] / 2, PROP["t"] / 2, 0.01)
    return bar.rotate(cq.Vector(), cq.Vector(1, 0, 0), ang).translate(cq.Vector(0, by, bz))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    adapter = cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_adapter.step")).val()
    fr, co, pk = frame(), core(), packs()
    pin = cyl_x(-80, 80, HINGE_G[0], HINGE_G[1], 4.0)
    grey = lambda g: cq.Color(g, g, g)  # noqa: E731
    report = []
    for th in (0, 20, 45, 90):
        a = cq.Assembly(name=f"dome_v51_concept_{th}deg")
        d, f = d2g(dish, th), d2g(fr, th)
        a.add(cq.Workplane().add(d), name="starlink_mini", color=grey(0.86))
        a.add(cq.Workplane().add(d2g(adapter, th)), name="adapter", color=grey(0.15))
        a.add(cq.Workplane().add(f), name="tilt_frame", color=grey(0.13))
        a.add(cq.Workplane().add(co), name="core", color=grey(0.11))
        a.add(cq.Workplane().add(pin), name="hinge_pin", color=grey(0.7))
        p = prop(th)
        a.add(cq.Workplane().add(p), name="prop", color=grey(0.35))
        for n, s in pk.items():
            a.add(cq.Workplane().add(s), name=n, color=grey(0.2))
        a.save(str(OUT / f"dome_v51_concept_{th}deg.step"))
        clash = sum(abs(x.intersect(y).Volume()) for x in (d, f) for y in [co] + list(pk.values()))
        report.append(f"{th:2d} deg: slider y {slider_y(th):7.1f}, dish top Z {d.BoundingBox().zmax:5.0f}, "
                      f"dish/frame vs core+packs {clash:.1f} mm3")
    a = cq.Assembly(name="dome_v51_concept_layout")
    a.add(cq.Workplane().add(co.cut(box(-90, 90, 2.5, 214, -37, 20))), name="core_open", color=grey(0.25))
    for n, (b, col) in ZONES.items():
        a.add(cq.Workplane().add(box(*b)), name=n, color=cq.Color(*col))
    for n, s in pk.items():
        a.add(cq.Workplane().add(s), name=n, color=cq.Color(0.2, 0.45, 0.85))
    a.save(str(OUT / "dome_v51_concept_layout.step"))
    print("\n".join(report))
    full = [co] + list(pk.values())
    bb = cq.Compound.makeCompound(full).BoundingBox()
    print(f"core {2 * CORE['x']:.0f} x {CORE['y1']:.0f} x {CORE['t']:.0f}; with 3 B packs {bb.xlen:.0f} x {bb.ylen:.0f}; "
          f"folded height {CORE['t'] + d2g(dish, 0).BoundingBox().zmax:.1f}")


if __name__ == "__main__":
    main()
