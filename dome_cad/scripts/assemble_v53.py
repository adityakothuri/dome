"""Dome v53 assemblies: every part in the dish frame (step/dome_v53_assembly.step, with the cells, BMS boards, Pi stack,
PCB and connector bodies as reference solids) and the system resting on the ground at a few leg angles
(step/dome_v53_ground_leg<phi>.step, ground = Z 0, dish face up). The resting edge is found as in audit_v53.py.

Run after build_v53_cq.py:  .venv/bin/python scripts/assemble_v53.py
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A  # noqa: E402
import build_v53_cq as M  # noqa: E402
import layout_v53 as L  # noqa: E402
from assemble_v52 import colour, rest, rot_x  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "step"
PARTS = [  # name, colour (grey level or rgb)
    ("a_shell", 0.12), ("a_cover", 0.16), ("adapter", 0.10), ("heat_insert", (0.25, 0.27, 0.30)),
    ("hinge_knuckle", (0.30, 0.31, 0.33)), ("hinge_wheel", (0.30, 0.31, 0.33)), ("hinge_screw", (0.7, 0.7, 0.72)),
    ("b_side_r", 0.20), ("b_side_r_lid", 0.22), ("b_side_l", 0.20), ("b_side_l_lid", 0.22),
    ("leg_plate", (0.55, 0.57, 0.60)), ("leg_foot", 0.08), ("hinge_barrel_l", (0.30, 0.31, 0.33)),
    ("hinge_barrel_r", (0.30, 0.31, 0.33)),
]
LEG = ("leg_plate", "leg_foot", "hinge_barrel_l", "hinge_barrel_r")


def contents():
    """Reference solids (dish frame): cells, BMS boards, A's zones."""
    to_d = lambda s: A.oriented(A.to_dish(s))  # noqa: E731
    out = []
    cells_r = [to_d(c) for c in M.cells_side_r()]
    for i, c in enumerate(cells_r):
        out += [(f"cell_R{i}", c, (0.2, 0.45, 0.85)), (f"cell_L{i}", c.mirror("YZ"), (0.2, 0.45, 0.85))]
    for i, c in enumerate(M.cells_a()):
        out.append((f"cell_A{i}", to_d(c), (0.2, 0.45, 0.85)))
    bms = to_d(M.pack_bms_r())
    out += [("bms_R", bms, (0.85, 0.2, 0.2)), ("bms_L", bms.mirror("YZ"), (0.85, 0.2, 0.2))]
    pal = {"Pi stack": (0.2, 0.7, 0.3), "PCB + 14 mm parts": (0.9, 0.6, 0.1), "A BMS": (0.85, 0.2, 0.2)}
    for n, z in M.zones().items():
        if n in pal:
            out.append((n.split(" ")[0].replace("+", "") + "_zone", to_d(z), pal[n]))
    return out


def main():
    shapes = {n: cq.importers.importStep(str(STEP / f"dome_v53_{n}.step")).val() for n, _ in PARTS}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    asm = cq.Assembly(name="dome_v53_assembly")
    asm.add(cq.Workplane().add(dish), name="starlink_mini", color=cq.Color(0.86, 0.86, 0.86))
    for n, c in PARTS:
        asm.add(cq.Workplane().add(shapes[n]), name=n, color=colour(c))
    inside = cq.Assembly(name="contents")
    for n, s, c in contents():
        inside.add(cq.Workplane().add(s), name=n, color=cq.Color(*c))
    asm.add(inside, name="contents")
    asm.save(str(STEP / "dome_v53_assembly.step"))
    print("wrote step/dome_v53_assembly.step")

    hy, hh = M.M.hinge_axis()
    ay, az = hy, -9.5 - hh
    nrm = np.array([0, math.sin(math.radians(L.BASE_ANGLE)), -math.cos(math.radians(L.BASE_ANGLE))])
    low = lambda s: (lambda v: v[np.argmax(v @ nrm)][1:])(np.array([p.toTuple() for p in s.Vertices()]))  # noqa: E731
    under = [np.array([y, L.z_under(y)]) for y in (L.Y_THIN, L.Y_THICK, L.Y_TAIL)]
    rim = np.array([149.5, -6.5])
    # rough masses for the resting pose (the audit has the full list): dish, A with its block, two side packs
    mass = [(1100.0, dish.Center()), (1700.0, shapes["a_shell"].Center()), (2 * 1000.0, shapes["b_side_r"].Center())]
    cg = sum(m * np.array(c.toTuple()) for m, c in mass) / sum(m for m, _ in mass)
    for phi in (0, 30, 100):
        legs = {n: rot_x(shapes[n], ay, az, phi) for n in LEG}
        pts = [low(legs["leg_plate"].fuse(legs["leg_foot"])), low(legs["hinge_barrel_l"]), low(shapes["hinge_wheel"]), rim] + under
        a, b = rest(pts, cg[1:])
        th = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        g = cq.Assembly(name=f"dome_v53_ground_leg{phi}")
        place = lambda s: s.translate(cq.Vector(0, -a[0], -a[1])).rotate(cq.Vector(), cq.Vector(1, 0, 0), -th)  # noqa: E731
        g.add(cq.Workplane().add(place(dish)), name="starlink_mini", color=cq.Color(0.86, 0.86, 0.86))
        for n, c in PARTS:
            g.add(cq.Workplane().add(place(legs.get(n, shapes[n]))), name=n, color=colour(c))
        g.save(str(STEP / f"dome_v53_ground_leg{phi}.step"))
        print(f"leg {phi:3d} deg: dish tilt {abs(th):.1f} deg; wrote step/dome_v53_ground_leg{phi}.step")


if __name__ == "__main__":
    main()
