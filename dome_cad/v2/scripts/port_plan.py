"""Port plan sketch for the Pi-across trapezoid (prelim_vert.py across), seen from BEHIND the dish (left = real left).
A proposal to decide from, not built geometry. Run: .venv/bin/python v2/scripts/port_plan.py -> v2/out/views/port_plan.png"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch, Circle

V2 = Path(__file__).resolve().parent.parent
hf = np.load(V2.parent / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)
ow = lambda y: 36.4 - 0.6 * y
hw = lambda y: 32.0 - 0.6 * y
YK, YE, CH = -156.0, -203.1, 26.0                   # knee, bottom edge, bottom-corner cut
F = lambda pts: [(-x, y) for x, y in pts]            # plot with real left on the left
box = [(-ow(-40), -40), (ow(-40), -40), (130, YK), (130, YE + CH), (130 - CH, YE), (-130 + CH, YE), (-130, YE + CH), (-130, YK)]
# Pi mirrored against the first model: sockets on the real RIGHT (x < 0), next to the Ethernet exit
pi = [-30, 55, -99.5, -43.5]; plug = [-58, -33, -99.5, -43.5]
board = [(-hw(-125), -125), (hw(-125), -125), (hw(-58), -58), (59.5, -58), (59.5, -100), (-33.5, -100), (-33.5, -44), (-hw(-44), -44)]
bat = [-105, 105, -198.5, -126.5]

fig, ax = plt.subplots(figsize=(16, 8.6))
ax.contourf(-XS, YS, H, levels=[-1, 1.5, 6, 11, 16, 21, 40], cmap="Greys", alpha=0.45)
ax.add_patch(Rectangle((-130, -149.5), 260, 299, fc="none", ec="k", lw=1))
ax.add_patch(Polygon(F(box), fc="#f3efe6", ec="#d04a02", lw=2.2, alpha=0.9))
ax.add_patch(Polygon(F(board), fc="#7a3fb0", alpha=0.35, ec="#7a3fb0"))
for r, c, t in ((pi, "#2e8b57", "Pi"), (plug, "#cc5500", "Pi plugs"), (bat, "#3b6fb6", "battery")):
    ax.add_patch(Rectangle((-r[1], r[2]), r[1] - r[0], r[3] - r[2], fc=c, alpha=0.35, ec=c))
    ax.text(-(r[0] + r[1]) / 2, (r[2] + r[3]) / 2, t, ha="center", va="center", fontsize=9, color=c)
ax.text(-75, -85, "board", color="#7a3fb0", fontsize=9, ha="center"); ax.text(72, -112, "board", color="#7a3fb0", fontsize=9, ha="center")
# the dish's own sockets
for x, n in ((10.5, "dish power\nsocket"), (-10.5, "dish Ethernet\nsocket")):
    ax.add_patch(Rectangle((-x - 6, 3), 12, 9, fc="k"))
    ax.text(-x + (-34 if x > 0 else 34), 8, n, ha="center", va="center", fontsize=8)


def port(x, y, n, label, lx, ly, col="#b00020"):
    ax.add_patch(Circle((-x, y), 6.5, fc=col, ec="k", zorder=5))
    ax.text(-x, y, str(n), color="w", ha="center", va="center", fontsize=9, weight="bold", zorder=6)
    ax.annotate(label, (-x, y), (lx, ly), fontsize=9, ha="left" if lx > -x else "right", va="center",
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.8))


# cables to the dish
for x0, xs, c in ((45, 10.5, "#b00020"), (-45, -10.5, "#1a5fb4")):
    t = np.linspace(0, 1, 40)
    px = x0 + (xs - x0) * (3 * t**2 - 2 * t**3) + np.sign(x0) * 16 * np.sin(np.pi * t) * (1 - t)
    py = -40 + (3 + 40) * t - 0 * t
    ax.plot(-px, py, color=c, lw=3, solid_capstyle="round", zorder=4)
port(45, -40, 1, "1  Starlink power: fixed short lead out of the top-left,\n    sealed gland, Starlink barrel plug on the end", -150, -20)
port(-45, -40, 2, "2  Ethernet to the dish: out of the top-right,\n    split gland round a short patch cable (or an RJ45 feed-through)", 150, -20, "#1a5fb4")
port(130 - CH / 2, YE + CH / 2, 3, "3  Solar in: bottom-left corner, facing down and out.\n    Two glands with 200 mm leads to MC4 (or two panel MC4)", -150, -222)
port(-130 + CH / 2, YE + CH / 2, 4, "4  AudioMoth USB: bottom-right corner, facing down and out.\n    Sealed USB-C socket with a screw cap", 150, -222, "#1a5fb4")
port(-118, -172, 5, "5  Power button with light: right side wall", 150, -172, "#444444")
port(60, YE, 6, "6  Breather vent: bottom wall", -150, -250, "#444444")
port(-20, YE, 7, "7  Sensor (M8): bottom wall", 150, -250, "#444444")
for s in (1, -1):
    ax.plot([-s * 130, -s * 130], [-160, -176], color="#5b2a86", lw=7, alpha=0.5, solid_capstyle="butt")
ax.text(-170, -160, "B pack dock?\n(side wall, to decide)", fontsize=8, color="#5b2a86", ha="center")
ax.text(0, 45, "dish, seen from behind (only its lower half is shown)", ha="center", fontsize=10)
ax.text(0, -272, "Proposal to decide from. Positions are not built or checked in CAD yet.", ha="center", fontsize=9, style="italic")
ax.set_aspect("equal"); ax.set_xlim(-400, 400); ax.set_ylim(-280, 55); ax.axis("off")
fig.tight_layout(); out = V2 / "out" / "views" / "port_plan.png"; fig.savefig(out, dpi=90); print(out)
