"""Block-level picture of three ways to arrange a FLAT 57.6 Wh pack, the Pi stack and the board,
traded between overhang below the dish and thickness. Positions come from a grid search against the
dish ray-cast (29 Nov, PROGRESS iteration 9). Blocks only: no walls between parts, seal, ports or docks yet.

Run: .venv/bin/python v2/scripts/floorplan_low_overhang.py   ->  v2/out/views/floorplan_low_overhang.png
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

V2 = Path(__file__).resolve().parent.parent
hf = np.load(V2.parent / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], -6.46 - hf["z"]
YB = -149.5
# name, thickness, [battery, pi, board] as x0, x1, y0, y1 (dish frame), note
OPTS = [
    ("1. Everything on the dish back", 40.0,
     dict(battery=[-134, 0, -165.9, -54.9], pi=[1, 58, -165.9, -48.9], board=[58, 128, -165.9, -55.9]),
     "Pi stands in the recess, battery and board over the low sides"),
    ("2. Pi in a strip under the dish", 33.5,
     dict(battery=[-134, 0, -207.9, -96.9], pi=[1, 118, -207.9, -150.9], board=[2, 112, -147.9, -77.9]),
     "33.5 if the strip comes forward 9 mm, 37.5 if not"),
    ("3. Thinnest", 28.5,
     dict(battery=[-71, 63, -168.9, -57.9], pi=[-134, -17, -225.9, -168.9], board=[-14, 126, -225.9, -170.9]),
     "battery alone in the recess; strip comes forward 9 mm"),
    ("Today's model (wrong battery)", 36.9,
     dict(battery=[-69.5, 69.5, -172, -60], pi=[-45, 72, -234, -178], board=[-143, -73, -172, -72]), ""),
]
COL = dict(battery="#3b6fb6", pi="#2e8b57", board="#7a3fb0")
LAB = dict(battery="battery\n132 x 109 x 19", pi="Pi stack\n+ plug room", board="board")

fig, axs = plt.subplots(1, 4, figsize=(22, 8.5))
for ax, (name, t, parts, note) in zip(axs, OPTS):
    ax.contourf(-XS, YS, np.nan_to_num(H, nan=0), levels=[-1, 1.5, 6, 11, 16, 21, 40], cmap="Greys", alpha=0.55)
    ax.add_patch(Rectangle((-130, YB), 260, 299, fc="none", ec="k", lw=1.2))
    x0 = min(p[0] for p in parts.values()) - 3.6; x1 = max(p[1] for p in parts.values()) + 3.6
    y0 = min(p[2] for p in parts.values()) - 3.6; y1 = max(p[3] for p in parts.values()) + 3.6
    ax.add_patch(Rectangle((-x1, y0), x1 - x0, y1 - y0, fc="none", ec="#d04a02", lw=2.2))
    for k, p in parts.items():
        ax.add_patch(Rectangle((-p[1], p[2]), p[1] - p[0], p[3] - p[2], fc=COL[k], alpha=0.6, ec=COL[k]))
        ax.text(-(p[0] + p[1]) / 2, (p[2] + p[3]) / 2, LAB[k], ha="center", va="center", fontsize=9, color="w", weight="bold")
    over = YB - y0
    ax.annotate("", (-x1 - 8, YB), (-x1 - 8, y0), arrowprops=dict(arrowstyle="<->", color="#d04a02"))
    ax.text(-x1 - 12, (YB + y0) / 2, f"{over:.0f} below\nthe dish", ha="right", va="center", fontsize=10, color="#d04a02")
    ax.set_title(f"{name}\nbox about {x1 - x0:.0f} wide x {y1 - y0:.0f} tall x {t:.1f} thick\n{note}", fontsize=10)
    ax.text(0, 120, "dish, seen from behind\n(top of dish up)", ha="center", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(-190, 150); ax.set_ylim(-260, 155); ax.axis("off")
fig.suptitle("Flat battery, Pi and board: overhang against thickness. Grey = how far the dish back stands up (darker = higher). "
             "Orange = box outline. Block level, not yet built or checked in CAD", fontsize=11)
fig.tight_layout()
out = V2 / "out" / "views" / "floorplan_low_overhang.png"
fig.savefig(out, dpi=85); print(out)
