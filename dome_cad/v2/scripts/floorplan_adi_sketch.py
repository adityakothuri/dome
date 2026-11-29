"""Adi's sketch (29 Nov) to scale: Pi in the middle of the recess, a trapezoid board wrapped round it,
flat battery below. Block level, from the dish ray-cast.
Run: .venv/bin/python v2/scripts/floorplan_adi_sketch.py -> v2/out/views/floorplan_adi_sketch.png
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
YB = -149.5
hw = lambda y: 33.0 - 0.6 * y          # inner half-width of the recess: wall top less 2 gap, 2.6 wall, 1 clear


def hmax(poly_or_rect):
    x0, x1, y0, y1 = poly_or_rect
    m = (XS[None, :] >= max(x0, -130)) & (XS[None, :] <= min(x1, 130)) & (YS[:, None] >= max(y0, YB)) & (YS[:, None] <= y1)
    return H[m].max() if m.any() else 0.0


def hpoly(poly):
    gx, gy = np.meshgrid(XS, YS)
    m = MPath([(x * 0.985, y) for x, y in poly]).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    return H[m].max()


def area(p):
    x, y = np.array(p).T
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


PI = [-28.5, 28.5, -134.0, -42.0]                      # Pi upright, USB end down; its plugs pass over the battery
yt, yb, n = -44.0, -146.0, 30.5                         # board top / bottom edge, half-width of the Pi notch
BOARD_U = [(-hw(yb), yb), (hw(yb), yb), (hw(yt), yt), (n, yt), (n, -136), (-n, -136), (-n, yt), (-hw(yt), yt)]
BATT_BELOW = [-67, 67, -264.0, -153.0]
# variant: one trapezoid wing as the board, battery on the other side
BOARD_W = [(n, -160), (128, -160), (128, YB), (hw(YB), YB), (hw(yt), yt), (n, yt)]
BATT_SIDE = [-164.5, -30.5, -160.0, -49.0]

fig, ax1 = plt.subplots(1, 1, figsize=(8, 9.5)); axs = [ax1]
for ax, title, board, batt in ((axs[0], "Your sketch to scale", BOARD_U, BATT_BELOW),):
    ax.contourf(-XS, YS, H, levels=[-1, 1.5, 6, 11, 16, 21, 40], cmap="Greys", alpha=0.55)
    ax.add_patch(Rectangle((-130, YB), 260, 299, fc="none", ec="k", lw=1.2))
    ax.add_patch(Polygon([(-x, y) for x, y in board], fc="#7a3fb0", alpha=0.6, ec="#7a3fb0"))
    bx = np.array(board)
    ax.text(-bx[:, 0].max() + 22, -120, f"board\n{area(board):,.0f} mm2", ha="center", color="w", weight="bold", fontsize=9)
    for k, p, c in (("Pi stack", PI, "#2e8b57"), ("battery\n132 x 109 x 19", batt, "#3b6fb6")):
        ax.add_patch(Rectangle((-p[1], p[2]), p[1] - p[0], p[3] - p[2], fc=c, alpha=0.65, ec=c))
        ax.text(-(p[0] + p[1]) / 2, (p[2] + p[3]) / 2, k, ha="center", va="center", color="w", weight="bold", fontsize=9)
    pts = np.vstack([bx, [[PI[0], PI[2]], [PI[1], PI[3]], [batt[0], batt[2]], [batt[1], batt[3]]]])
    x0, x1, y0, y1 = pts[:, 0].min() - 3.6, pts[:, 0].max() + 3.6, pts[:, 1].min() - 3.6, pts[:, 1].max() + 3.6
    ax.add_patch(Rectangle((-x1, y0), x1 - x0, y1 - y0, fc="none", ec="#d04a02", lw=2))
    tops = dict(pi=max(hmax(PI) + 3.4, 6.4) + 31.2,
                board=max(hpoly(board) + 3.4, 6.4) + 16.6,
                battery=(max(hmax(batt) + 3.4, 6.4) if batt[3] > YB else 0.9) + 20)
    thick = max(tops.values()) + 2.0
    ax.set_title(f"{title}\nbox about {x1 - x0:.0f} wide x {y1 - y0:.0f} tall x {thick:.1f} thick; hangs {YB - y0:.0f} below the dish\n"
                 f"tops: Pi {tops['pi']:.1f}, board {tops['board']:.1f}, battery {tops['battery']:.1f}", fontsize=10)
    print(title, {k: round(v, 1) for k, v in tops.items()}, "thick", round(thick, 1), "over", round(YB - y0), "board", round(area(board)))
    ax.set_aspect("equal"); ax.set_xlim(-150, 190); ax.set_ylim(-275, 155); ax.axis("off")
ax1.text(20, -272, "Dish seen from behind, top up. Grey = how far the dish back stands up.\nBlock level, not built or checked in CAD", ha="center", fontsize=8)
fig.tight_layout(); out = V2 / "out" / "views" / "floorplan_adi_sketch.png"; fig.savefig(out, dpi=85); print(out)
