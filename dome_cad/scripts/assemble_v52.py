"""Dome v52 assemblies: every part in the dish frame (step/dome_v52_assembly.step) and the system resting on the
ground at a few leg angles (step/dome_v52_ground_leg<phi>.step, ground = Z 0, dish face up). SHOW_B3 = False leaves the
B3 tail pack out of the ground views (it stays in the dish-frame assembly and the design; set True to show it). The resting edge is found
as in audit_v52.py: the lower-hull edge of the contact points (leg foot, leg barrel, hinge knuckle, dish rim, underside
corners) whose span holds the centre of mass.

Run after build_v52_cq.py:  .venv/bin/python scripts/assemble_v52.py
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v52_cq as M  # noqa: E402
import layout_v52 as L  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "step"
PARTS = [  # name, colour (grey level or rgb)
    ("a_shell", 0.12), ("a_cover", 0.16), ("adapter", 0.10), ("heat_insert", (0.25, 0.27, 0.30)),
    ("hinge_knuckle", (0.30, 0.31, 0.33)), ("hinge_wheel", (0.30, 0.31, 0.33)), ("hinge_screw", (0.7, 0.7, 0.72)),
    ("rim_hook_r", 0.16), ("rim_hook_l", 0.16),
    ("b_side_r", 0.20), ("b_side_r_lid", 0.22), ("b_side_l", 0.20), ("b_side_l_lid", 0.22), ("b3", 0.20), ("b3_lid", 0.22),
    ("leg_plate", (0.55, 0.57, 0.60)), ("leg_foot", 0.08), ("hinge_barrel_l", (0.30, 0.31, 0.33)),
    ("hinge_barrel_r", (0.30, 0.31, 0.33)),
]
LEG = ("leg_plate", "leg_foot", "hinge_barrel_l", "hinge_barrel_r")
SHOW_B3 = False


def colour(c):
    return cq.Color(*c) if isinstance(c, tuple) else cq.Color(c, c, c)


def rot_x(shape, y, z, ang):
    return shape.rotate(cq.Vector(0, y, z), cq.Vector(1, y, z), ang)


def rest(pts, cg):
    """Lower-hull edge (a, b) of 2D (y, z) points that holds the centre of mass; prefers the leg foot + rim."""
    for a in pts:
        for b in pts:
            if b[0] <= a[0] + 1:
                continue
            n = np.array([b[1] - a[1], -(b[0] - a[0])])
            n /= np.linalg.norm(n)
            if not all(np.dot(p - a, n) <= 1e-6 for p in pts):
                continue
            t = (b - a) / np.linalg.norm(b - a)
            sc = np.dot(cg - a, t)
            if 0 <= sc <= np.linalg.norm(b - a):
                return a, b
    raise RuntimeError("no stable resting edge")


def main():
    shapes = {n: cq.importers.importStep(str(STEP / f"dome_v52_{n}.step")).val() for n, _ in PARTS}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    asm = cq.Assembly(name="dome_v52_assembly")
    asm.add(cq.Workplane().add(dish), name="starlink_mini", color=cq.Color(0.86, 0.86, 0.86))
    for n, c in PARTS:
        asm.add(cq.Workplane().add(shapes[n]), name=n, color=colour(c))
    asm.save(str(STEP / "dome_v52_assembly.step"))
    print("wrote step/dome_v52_assembly.step")

    hy, hh = M.hinge_axis()
    ay, az = hy, -9.5 - hh
    nrm = np.array([0, math.sin(math.radians(L.BASE_ANGLE)), -math.cos(math.radians(L.BASE_ANGLE))])
    low = lambda s: (lambda v: v[np.argmax(v @ nrm)][1:])(np.array([p.toTuple() for p in s.Vertices()]))  # noqa: E731
    under = [np.array([y, L.z_under(y)]) for y in (L.Y_THIN, L.Y_THICK, L.Y_B3[0] if SHOW_B3 else L.Y_A_STRIP[0])]
    rim = np.array([149.5, -6.5])
    # rough masses for the resting pose (the audit has the full mass list): dish, A, side packs [, B3]
    mass = [(1100.0, dish.Center()), (1350.0, shapes["a_shell"].Center()), (1300.0, shapes["b_side_r"].Center())]
    if SHOW_B3:
        mass.append((650.0, shapes["b3"].Center()))
    cg = sum(m * np.array(c.toTuple()) for m, c in mass) / sum(m for m, _ in mass)
    for phi in (0, 30, 100):
        legs = {n: rot_x(shapes[n], ay, az, phi) for n in LEG}
        pts = [low(legs["leg_plate"].fuse(legs["leg_foot"])), low(legs["hinge_barrel_l"]), low(shapes["hinge_wheel"]), rim] + under
        a, b = rest(pts, cg[1:])
        th = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        g = cq.Assembly(name=f"dome_v52_ground_leg{phi}")
        place = lambda s: s.translate(cq.Vector(0, -a[0], -a[1])).rotate(cq.Vector(), cq.Vector(1, 0, 0), -th)  # noqa: E731
        g.add(cq.Workplane().add(place(dish)), name="starlink_mini", color=cq.Color(0.86, 0.86, 0.86))
        for n, c in PARTS:
            if n.startswith("b3") and not SHOW_B3:
                continue
            g.add(cq.Workplane().add(place(legs.get(n, shapes[n]))), name=n, color=colour(c))
        g.save(str(STEP / f"dome_v52_ground_leg{phi}.step"))
        print(f"leg {phi:3d} deg: dish tilt {abs(th):.1f} deg; wrote step/dome_v52_ground_leg{phi}.step")


if __name__ == "__main__":
    main()
