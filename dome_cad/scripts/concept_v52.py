"""Concept CAD for Dome v52: compact wedge dome under the Starlink Mini with a fold-flat kick-leg for variable tilt,
B packs as wedge side slices plus one pack on the thick end. Simple massing for approval; not for printing.

The wedge's underside is a plane at BASE_ANGLE to the dish. The kick-leg is a flat plate hinged on the underside's
thick (dish-bottom-edge) end; folded it sits flush in a pocket in the underside. Opened by PHI, it lifts the thick end;
the unit then stands on the leg's free edge and the wedge's thin-end edge (or the dish's top rim, whichever is lower).

Run: .venv/bin/python scripts/concept_v52.py   -> step/concept/dome_v52_concept_*.step
"""
import math
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "step" / "concept"

Y_THIN, Y_THICK = -2.0, -149.5          # dish-frame y of the wedge's thin end and thick end (dish bottom edge)
Z_TOP = -6.6                            # wedge top (the recess floor); cut to the dish back
D_THIN, D_THICK = 42.0, 70.0            # wedge depth below the dish back plane at each end
BASE_ANGLE = math.degrees(math.atan2(D_THICK - D_THIN, Y_THIN - Y_THICK))
DOME_X = 80.0                           # centre dome (A) half-width
Y_TAIL = Y_THICK - 46.0                 # third B pack: a 45 mm wedge tail on the thick end (same planes)
PACK_X1 = 128.0                         # side packs out to the dish width
LEG = dict(l=135.0, w=150.0, t=6.0)     # kick-leg plate


def z_under(y):
    """Wedge underside z at dish-frame y."""
    return Z_TOP - (D_THIN + (Y_THIN - y) * (D_THICK - D_THIN) / (Y_THIN - Y_THICK))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def wedge(x0, x1, dish):
    prof = [(Y_THIN, Z_TOP), (Y_THICK, Z_TOP), (Y_THICK, z_under(Y_THICK)), (Y_THIN, z_under(Y_THIN))]
    w = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(prof).close().extrude(x1 - x0)
    w = w.edges("|X").fillet(4).val()
    w = w.cut(dish.translate(cq.Vector(0, 0, -0.8)))
    return max(w.Solids(), key=lambda s: s.Volume())


def leg_geometry(phi):
    """Hinge point and leg foot (dish frame y, z) for opening angle phi (deg). The leg is hinged at the thin end and
    folds toward the thick end; opening swings its foot down and back like an easel."""
    hy = Y_THIN - 6.0
    hz = z_under(hy)
    u = np.array([Y_THICK - Y_THIN, z_under(Y_THICK) - z_under(Y_THIN)])
    u /= np.linalg.norm(u)                                   # folded direction: along the underside toward the thick end
    t = math.radians(phi)
    # rotate u away from the dish (toward -z): u points to -y, so a positive rotation turns it downward
    d = np.array([u[0] * math.cos(t) - u[1] * math.sin(t), u[0] * math.sin(t) + u[1] * math.cos(t)])
    if d[1] > u[1] + 1e-9 and phi > 0:
        d = np.array([u[0] * math.cos(t) + u[1] * math.sin(t), -u[0] * math.sin(t) + u[1] * math.cos(t)])
    return np.array([hy, hz]), np.array([hy, hz]) + LEG["l"] * d


CG = np.array([-74.2, -29.5])           # dish frame (y, z) of the loaded unit (assumed masses, see main)


def tilt(phi, dish_pts):
    """Resting position: the edge of the lower hull of the contact points (dish rim, wedge underside ends, tail
    corner, leg foot) whose span contains the centre of mass. Returns (tilt deg, contact a, contact b)."""
    _, foot = leg_geometry(phi)
    pts = [foot] + list(dish_pts) + [np.array([y, z_under(y)]) for y in (Y_THIN, Y_THICK, Y_TAIL)]
    for a in pts:
        for b in pts:
            if b[0] <= a[0] + 1:
                continue
            n = np.array([b[1] - a[1], -(b[0] - a[0])])
            n /= np.linalg.norm(n)                        # points away from the dish (-z side)
            if not all(np.dot(p - a, n) <= 1e-6 for p in pts):
                continue
            tv = (b - a) / np.linalg.norm(b - a)
            sc = np.dot(CG - a, tv)
            if 0 <= sc <= np.linalg.norm(b - a):
                return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), a, b
    raise RuntimeError("no stable resting edge")


def to_ground(shape, a, b):
    """Rotate/translate dish-frame geometry so the support line a-b is the ground (Z = 0), dish face up."""
    th = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    s = shape.translate(cq.Vector(0, -a[0], -a[1])).rotate(cq.Vector(), cq.Vector(1, 0, 0), -th)
    return s


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    rim = [np.array([149.5, -6.5])]
    dome = wedge(-DOME_X, DOME_X, dish)
    # leg pocket in the underside
    hy = Y_THIN - 6.0
    y_end = hy - LEG["l"] - 1
    pocket = cq.Workplane("YZ", origin=(-LEG["w"] / 2 - 0.5, 0, 0)).polyline(
        [(hy + 4, z_under(hy + 4) - 1), (y_end, z_under(y_end) - 1),
         (y_end, z_under(y_end) + LEG["t"] + 0.5), (hy + 4, z_under(hy + 4) + LEG["t"] + 0.5)]
    ).close().extrude(LEG["w"] + 1).val()
    dome = dome.cut(pocket)
    side_l = wedge(-PACK_X1, -DOME_X - 1.0, dish)
    side_r = wedge(DOME_X + 1.0, PACK_X1, dish)
    yt0, yt1 = Y_THICK - 1.0, Y_TAIL
    rear = (cq.Workplane("YZ", origin=(-DOME_X, 0, 0))
            .polyline([(yt0, Z_TOP), (yt1, Z_TOP), (yt1, z_under(yt1)), (yt0, z_under(yt0))]).close()
            .extrude(2 * DOME_X).edges("|X").fillet(4).val())
    grey = lambda g: cq.Color(g, g, g)  # noqa: E731
    report = []
    # masses (g) and centres, dish frame (y, z): dish, dome A, two side packs, rear pack (assumed)
    masses = [(1100, (0.0, 0.0)), (2000, (-75.0, -35.0)), (1600, (-75.0, -35.0)), (800, ((Y_THICK + Y_TAIL) / 2, -45.0))]
    cg = sum(m * np.array(c) for m, c in masses) / sum(m for m, _ in masses)
    for phi in (0, 10, 20, 35, 50, 65, 80, 95):
        th, a, b = tilt(phi, rim)
        h, foot = leg_geometry(phi)
        # leg plate along h -> foot
        ang = math.degrees(math.atan2(foot[1] - h[1], foot[0] - h[0]))
        leg = box(-LEG["w"] / 2, LEG["w"] / 2, 0, LEG["l"], -LEG["t"], 0).rotate(cq.Vector(), cq.Vector(1, 0, 0), ang) \
            .translate(cq.Vector(0, h[0], h[1]))
        asm = cq.Assembly(name=f"dome_v52_concept_leg{phi}")
        for n, s, c in (("starlink_mini", dish, grey(0.86)), ("dome_A", dome, grey(0.12)), ("B1_left_wedge", side_l, grey(0.2)),
                        ("B2_right_wedge", side_r, grey(0.2)), ("B3_rear", rear, grey(0.2)), ("kick_leg", leg, grey(0.35))):
            asm.add(cq.Workplane().add(to_ground(s, a, b)), name=n, color=c)
        asm.save(str(OUT / f"dome_v52_concept_leg{phi}.step"))
        tv = (b - a) / np.linalg.norm(b - a)
        sc = float(np.dot(cg - a, tv))
        margin = min(sc, np.linalg.norm(b - a) - sc)
        report.append(f"leg {phi:2d} deg -> dish tilt {th:5.1f} deg (stands on y {a[0]:.0f} and y {b[0]:.0f}); "
                      f"CG {'inside' if margin > 0 else 'OUTSIDE'} the support by {margin:.0f} mm")
    print(f"base angle {BASE_ANGLE:.1f} deg")
    print("CG (dish frame y, z):", np.round(cg, 1))
    print("\n".join(report))
    print(f"dome A {2 * DOME_X:.0f} wide, {dome.Volume() / 1e6:.2f} L; side packs {side_l.Volume() / 1e6:.2f} L each")


if __name__ == "__main__":
    main()
