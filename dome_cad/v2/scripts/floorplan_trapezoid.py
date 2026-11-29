"""Trapezoid slab (Adi, 29 Nov): Pi + board in the upper part of the recess trapezoid, flat 57.6 Wh pack below.
Two versions to scale: A = board inside the recess beside / under the Pi; B = board raised over the recess sides
so the battery can move up. Block level, from the dish ray-cast; not built or checked in CAD.
Run: .venv/bin/python v2/scripts/floorplan_trapezoid.py -> v2/out/views/floorplan_trapezoid.png
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from matplotlib.path import Path as MPath

V2 = Path(__file__).resolve().parent.parent
hf = np.load(V2.parent / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)
GX, GY = np.meshgrid(XS, YS)
YB = -149.5
hw = lambda y: 33.0 - 0.6 * y           # inner half-width of the recess (wall top less 2 gap, 2.6 wall, 1 clear)
W = 3.6                                  # wall + clearance round the parts
PI = [-58.5, 33.5, -101.0, -44.0]        # Pi lying across the top of the recess, just under the Starlink plugs
PLUG = [33.5, 58.5, -101.0, -44.0]       # room for plugs in the Pi's USB / Ethernet end
PI_TOP = 6.4 + 31.2


def area(p):
    x, y = np.array(p).T
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def inside(poly):
    return MPath(poly).contains_points(np.c_[GX.ravel(), GY.ravel()]).reshape(GX.shape)


def version_a():
    yt, yb, n = -44.0, -132.0, 60.5
    board = [(-hw(yb), yb), (hw(yb), yb), (hw(yt), yt), (n, yt), (n, -103), (-n, -103), (-n, yt), (-hw(yt), yt)]
    batt = [-67, 67, yb - 2 - 111, yb - 2]
    y0 = batt[2] - W
    box = [(-hw(YB) - W, YB), (-hw(YB) - W, y0), (hw(YB) + W, y0), (hw(YB) + W, YB), (hw(-2) + W, -2), (-hw(-2) - W, -2)]
    return "A. Board inside the recess, round the Pi", board, area(board), batt, box, 6.4 + 16.6


def version_b():
    lim = 16.6                                           # board stands on the dish back where it is no higher than this
    outer = [(-128, -101), (128, -101), (70, -6), (-70, -6)]
    m = inside(outer) & (H <= lim)
    for r in (PI, PLUG):
        m &= ~((GX > r[0] - 2) & (GX < r[1] + 2) & (GY > r[2] - 2) & (GY < r[3] + 2))
    batt = [-67, 67, -103 - 111, -103]
    y0 = batt[2] - W
    box = [(-131.6, -101 - W), (-70 - W, y0), (70 + W, y0), (131.6, -101 - W), (73.6, -2), (-73.6, -2)]
    return "B. Board raised over the recess sides", m, float(m.sum()), batt, box, lim + 3.4 + 2 + 1.6 + 13


fig, axs = plt.subplots(1, 2, figsize=(15, 9.5))
for ax, (title, board, a, batt, box, btop) in zip(axs, (version_a(), version_b())):
    ax.contourf(-XS, YS, H, levels=[-1, 1.5, 6, 11, 16, 21, 40], cmap="Greys", alpha=0.55)
    ax.add_patch(Rectangle((-130, YB), 260, 299, fc="none", ec="k", lw=1.2))
    if isinstance(board, list):
        ax.add_patch(Polygon([(-x, y) for x, y in board], fc="#7a3fb0", alpha=0.6, ec="#7a3fb0"))
    else:
        ax.contourf(-XS, YS, board.astype(float), levels=[0.5, 1.5], colors=["#7a3fb0"], alpha=0.6)
    ax.text(88 if isinstance(board, list) else 95, -120 if isinstance(board, list) else -75, f"board\n{a:,.0f} mm2\navailable", ha="center", va="center", color="w", weight="bold", fontsize=8)
    for k, p, c in (("Pi stack", PI, "#2e8b57"), ("plugs", PLUG, "#cc5500"), ("battery, flat\n132 x 109 x 19", batt, "#3b6fb6")):
        ax.add_patch(Rectangle((-p[1], p[2]), p[1] - p[0], p[3] - p[2], fc=c, alpha=0.65, ec=c))
        ax.text(-(p[0] + p[1]) / 2, (p[2] + p[3]) / 2, k, ha="center", va="center", color="w", weight="bold", fontsize=8)
    ax.add_patch(Polygon([(-x, y) for x, y in box], fc="none", ec="#d04a02", lw=2.2))
    bx = np.array(box)
    hang = YB - bx[:, 1].min()
    thick = max(PI_TOP, btop, 26.4) + 2.0
    ax.set_title(f"{title}\nbox {np.ptp(bx[:, 0]):.0f} wide x {np.ptp(bx[:, 1]):.0f} tall x {thick:.1f} thick ({26.4 + 2:.1f} over the battery)\n"
                 f"hangs {hang:.0f} below the dish", fontsize=10)
    print(title, "wide", round(np.ptp(bx[:, 0])), "tall", round(np.ptp(bx[:, 1])), "thick", round(thick, 1), "hang", round(hang), "board", round(a), "board top", btop)
    ax.set_aspect("equal"); ax.set_xlim(-150, 150); ax.set_ylim(-262, 155); ax.axis("off")
fig.suptitle("Dish seen from behind, top up. Grey = how far the dish back stands up. Orange = box outline. Blocks only, not built in CAD", fontsize=10)
fig.tight_layout(); out = V2 / "out" / "views" / "floorplan_trapezoid.png"; fig.savefig(out, dpi=85); print(out)
