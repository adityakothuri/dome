"""rev14 rough block layout (R567 battery). Block study only: no walls, rails or bosses yet.

Reads the measured "dish" block of rev14/layout.json and reports/dish_heightfield.npz,
writes "inputs" and "blocks" back into rev14/layout.json and four to-scale figures to
reports/rev14/img/. f = mm above the recess floor (dish z -6.46), positive toward the back.

Run: .venv/bin/python scripts/blocks_rev14.py
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

ROOT = Path(__file__).resolve().parent.parent
LAYOUT = ROOT / "rev14" / "layout.json"
IMG = ROOT / "reports" / "rev14" / "img"

# ---- inputs (brief + assumed shell numbers, detailed later) ----
BAT = dict(L=210.0, W=72.0, T=28.0, mass_g=726, lead_end="bottom")   # PR-CU-R567; lead end is a parameter
PI = dict(L=85.0, W=56.0, H=47.0)                                     # Pi 5 + NVMe Base + Witty Pi 5 HAT+, with jumpers
ADAPTER_T, FLOOR_T, LID_T, WALL, CL = 3.0, 2.0, 2.5, 2.0, 0.5
B_W, B_WALL, B_CL, B_END = 40.0, 1.6, 0.3, 12.0                       # B width (brief), end room for fuse + leads
PP = dict(w=8.4, h=15.8, L=25.0)                                       # Powerpole PP15/45 stacked pair
HALF_DISH = 130.0


def main():
    lay = json.loads(LAYOUT.read_text())
    dish = lay["dish"]
    hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
    xs, ys, S = hf["xs"], hf["ys"], dish["recess_floor_z"] - hf["z"]
    sky = -dish["dish_thickness_at_recess"]
    y_latch, y_bot = dish["latch_y"], dish["bottom_edge_y"]

    def surf_max(x0, x1, y0, y1):
        m = (xs >= min(x0, x1)) & (xs <= max(x0, x1))
        n = (ys >= min(y0, y1)) & (ys <= max(y0, y1))
        sub = S[np.ix_(n, m)]
        return 0.0 if sub.size == 0 or np.all(np.isnan(sub)) else float(np.nanmax(sub))

    st = dish["stations"]
    p = np.polyfit([s["y"] for s in st], [s["half_width_from_behind"] for s in st], 1)
    edge = lambda y: np.polyval(p, y)  # recess lip line seen from behind

    # ---- A ----
    f0 = ADAPTER_T + FLOOR_T
    bat = dict(x=[-BAT["W"] / 2, BAT["W"] / 2], y=[y_latch - WALL - CL - BAT["L"], y_latch - WALL - CL],
               f=[f0, f0 + BAT["T"]])
    a_low = round(bat["f"][1] + LID_T, 1)
    a_bot_y = bat["y"][0] - CL - WALL
    a_half = BAT["W"] / 2 + CL + PI["W"] + CL + WALL
    y_bay_top = float((a_half + 1.0 - p[1]) / p[0])          # V is 1 mm wider than A here
    pi = dict(x=[BAT["W"] / 2 + CL, BAT["W"] / 2 + CL + PI["W"]],
              y=[y_bay_top - WALL - PI["L"], y_bay_top - WALL], f=[f0, f0 + PI["H"]])
    a_high = round(pi["f"][1] + LID_T, 1)
    power = dict(x=[-pi["x"][1], -pi["x"][0]], y=[pi["y"][0] - 25, pi["y"][1]], f=[f0, f0 + 22])
    a_outline = [(float(edge(y_latch) - 1), y_latch), (a_half, y_bay_top), (a_half, a_bot_y),
                 (-a_half, a_bot_y), (-a_half, y_bay_top), (-float(edge(y_latch) - 1), y_latch)]

    # ---- B (right; left is the mirror) ----
    bx0, bx1 = a_half + CL, a_half + CL + B_W
    by1 = a_bot_y + 2 * B_WALL + B_END + BAT["L"]
    b_bat_x = [bx1 - B_WALL - B_CL - BAT["T"], bx1 - B_WALL - B_CL]
    b_floor = surf_max(b_bat_x[0], b_bat_x[1], a_bot_y, by1) + 0.5 + B_WALL
    b_bat = dict(x=b_bat_x, y=[a_bot_y + B_WALL + B_END, a_bot_y + B_WALL + B_END + BAT["L"]],
                 f=[b_floor, b_floor + BAT["W"]])
    b = dict(x=[bx0, bx1], y=[a_bot_y, by1], f_top=round(b_bat["f"][1] + B_CL + B_WALL, 1),
             bottom="cut to the measured dish surface + 0.5 mm")
    pp = dict(x=[bx0, bx0 + PP["w"]], y=[a_bot_y + 14, a_bot_y + 14 + PP["L"]], f=[8, 8 + PP["h"]])

    fw = BAT["W"] + 2 * (B_WALL + B_CL)
    flat_floor = surf_max(bx0, bx0 + fw, a_bot_y, by1) + 0.5 + B_WALL
    flat_top = round(flat_floor + BAT["T"] + B_CL + B_WALL, 1)

    nums = {
        "hang_below_bottom_edge": round(y_bot - a_bot_y, 1),
        "overhang_past_each_side": round(bx1 - HALF_DISH, 1),
        "overall_width": round(2 * bx1, 1),
        "A_top_over_battery": a_low, "A_top_over_pi": a_high,
        "B_top": b["f_top"], "B_above_A_battery_lid": round(b["f_top"] - a_low, 1),
        "B_above_A_pi_lid": round(b["f_top"] - a_high, 1),
        "A_depth_incl_dish": [round(a_low - sky, 1), round(a_high - sky, 1)],
        "total_depth_incl_dish": round(b["f_top"] - sky, 1),
        "pi_bay_top_below_latch": round(y_latch - pi["y"][1], 1),
        "pi_bay_bottom_past_bottom_edge": round(y_bot - pi["y"][0], 1),
        "flat_B_variant": {"overhang_past_each_side": round(bx0 + fw - HALF_DISH, 1), "B_top": flat_top,
                           "total_depth_incl_dish": round(max(flat_top, a_high) - sky, 1)},
        "cells_mass_kg": round(3 * BAT["mass_g"] / 1000, 2), "energy_Wh": round(3 * 84.48, 1),
        "heights_are": "mm above the recess floor; dish is 13.0 thick there",
    }
    lay["inputs"] = dict(battery=BAT, pi_stack=PI, adapter_t=ADAPTER_T, floor_t=FLOOR_T, lid_t=LID_T, wall=WALL,
                         cl=CL, b_width=B_W, b_wall=B_WALL, b_end_room=B_END, powerpole=PP,
                         status="block study; shell numbers assumed")
    lay["blocks"] = dict(a_battery=bat, pi_stack=pi, power_bay=power, a_outline=a_outline, a_bottom_y=a_bot_y,
                         a_low_top=a_low, a_high_top=a_high, b_right=b, b_right_battery=b_bat,
                         b_right_powerpole=pp, b_left="mirror of b_right in x", numbers=nums)
    LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    print(json.dumps(nums, indent=1))

    # ================= figures =================
    IMG.mkdir(parents=True, exist_ok=True)
    C = dict(dish="#cfcfcf", A="#4a6fa5", bat="#e0a030", pi="#3c9a5f", pwr="#b0503c", B="#7a5ea8", rec="#c0392b")

    def rect(ax, x, y, **k):
        x, y = sorted(x), sorted(y)
        ax.add_patch(Rectangle((x[0], y[0]), x[1] - x[0], y[1] - y[0], **k))

    # 1. back view
    fig, ax = plt.subplots(figsize=(8.5, 10))
    ax.contourf(xs, ys, S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.5)
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, lw=1.2, ec="k"))
    yy = np.linspace(y_latch, -143, 50)
    ax.plot(edge(yy), yy, c=C["rec"], lw=1.6, label="recess edge (measured)")
    ax.plot(-edge(yy), yy, c=C["rec"], lw=1.6)
    ax.plot([-edge(y_latch), edge(y_latch)], [y_latch] * 2, c=C["rec"], lw=1.6)
    ax.add_patch(Polygon(a_outline, closed=True, fc=C["A"], alpha=.25, ec=C["A"], lw=2, label="Dome A"))
    rect(ax, bat["x"], bat["y"], fc=C["bat"], alpha=.85, label="R567 battery")
    rect(ax, pi["x"], pi["y"], fc=C["pi"], alpha=.8, label="Pi stack (tall lid)")
    rect(ax, power["x"], power["y"], fc=C["pwr"], alpha=.6, label="power bay")
    for s in (1, -1):
        rect(ax, [s * b["x"][0], s * b["x"][1]], b["y"], fc=C["B"], alpha=.3, ec=C["B"], lw=2,
             label="B pack" if s > 0 else None)
        rect(ax, [s * b_bat["x"][0], s * b_bat["x"][1]], b_bat["y"], fc=C["bat"], alpha=.85)
        rect(ax, [s * pp["x"][0], s * pp["x"][1]], pp["y"], fc="k", label="Powerpole" if s > 0 else None)
    ax.axhline(y_bot, c="k", ls=":", lw=.8)
    ax.annotate("", (152, y_bot), (152, a_bot_y), arrowprops=dict(arrowstyle="<->"))
    ax.text(155, (y_bot + a_bot_y) / 2, f"hang\n{nums['hang_below_bottom_edge']:.0f}", va="center", fontsize=9)
    ax.annotate("", (-bx1, a_bot_y - 10), (bx1, a_bot_y - 10), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, a_bot_y - 20, f"overall {2*bx1:.0f} (dish 260, +{bx1-130:.0f} each side)", ha="center", fontsize=9)
    ax.annotate("", (-edge(y_latch), y_latch + 4), (edge(y_latch), y_latch + 4), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, y_latch + 7, f"latch, recess {2*edge(y_latch):.0f}", ha="center", fontsize=8)
    ax.text(0, 100, "raised back (pyramid; darker = higher, peak 23.6)", ha="center", fontsize=9, color="#444")
    ax.set_aspect("equal"); ax.set_xlim(-165, 180); ax.set_ylim(a_bot_y - 28, 155)
    ax.set_title("Back view, to scale (mm)")
    ax.legend(loc="upper left", fontsize=8, framealpha=.9); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(IMG / "01_back_view.png", dpi=100); plt.close(fig)

    # 2. cross-section through the Pi bay (inside the dish)
    ysec = int(round(float(np.clip((pi["y"][0] + pi["y"][1]) / 2, -140, 0))))
    j = np.argmin(abs(ys - ysec))
    fig, ax = plt.subplots(figsize=(13, 5.4))
    prof = S[j]; ok = ~np.isnan(prof)
    ax.fill_between(xs[ok], sky, prof[ok], color=C["dish"], label="dish")
    for s in (1, -1):
        lo, hi = sorted([s * b["x"][0], s * b["x"][1]])
        m = (xs >= lo) & (xs <= hi)
        bot = np.nan_to_num(S[j][m], nan=0) + 0.5
        ax.fill_between(xs[m], bot, b["f_top"], color=C["B"], alpha=.3,
                        label="B pack (bottom cut to dish)" if s > 0 else None)
        rect(ax, [s * b_bat["x"][0], s * b_bat["x"][1]], b_bat["f"], fc=C["bat"], alpha=.85)
    rect(ax, [-a_half, a_half], [0, ADAPTER_T], fc="#888", label="adapter")
    rect(ax, [-a_half, a_half], [ADAPTER_T, a_low], fc=C["A"], alpha=.22, ec=C["A"], label="Dome A")
    rect(ax, [pi["x"][0] - CL, a_half], [a_low, a_high], fc=C["A"], alpha=.22, ec=C["A"])
    rect(ax, bat["x"], bat["f"], fc=C["bat"], alpha=.85, label="R567")
    rect(ax, pi["x"], pi["f"], fc=C["pi"], alpha=.8, label="Pi stack")
    rect(ax, power["x"], power["f"], fc=C["pwr"], alpha=.6, label="power bay parts")
    for v, t in [(sky, f"sky face {sky:.1f}"), (0, "recess floor 0"), (a_low, f"A low {a_low}"),
                 (a_high, f"A high {a_high}"), (b["f_top"], f"B top {b['f_top']}")]:
        ax.axhline(v, c="k", ls=":", lw=.5); ax.text(-163, v + .8, t, fontsize=8)
    ax.axvline(130, c="k", lw=.6); ax.axvline(-130, c="k", lw=.6)
    ax.text(131, -10, "dish edge", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-165, 165); ax.set_ylim(sky - 4, b["f_top"] + 10)
    ax.set_title(f"Section across the dish at y = {ysec} (through the Pi bay). Heights in mm above the recess floor")
    ax.legend(loc="upper center", ncol=7, fontsize=8); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(IMG / "02_cross_section.png", dpi=100); plt.close(fig)

    # 3. centreline section
    fig, ax = plt.subplots(figsize=(13, 4.4))
    c0 = S[:, np.argmin(abs(xs))]; ok = ~np.isnan(c0)
    ax.fill_between(ys[ok], sky, c0[ok], color=C["dish"], label="dish (centreline)")
    rect(ax, [a_bot_y, y_latch], [0, ADAPTER_T], fc="#888", label="adapter")
    rect(ax, [a_bot_y, y_latch], [ADAPTER_T, a_low], fc=C["A"], alpha=.22, ec=C["A"], label="Dome A")
    rect(ax, bat["y"], bat["f"], fc=C["bat"], alpha=.85, label="R567")
    rect(ax, pi["y"], [a_low, a_high], fill=False, ec=C["pi"], ls="--", lw=1.5, label="Pi bay lid (beside)")
    rect(ax, b["y"], [b_floor, b["f_top"]], fill=False, ec=C["B"], ls="--", lw=1.5, label="B pack (beside)")
    for v in (sky, 0, a_low, a_high, b["f_top"]):
        ax.axhline(v, c="k", ls=":", lw=.5); ax.text(158, v + .8, f"{v:.1f}", fontsize=8)
    ax.axvline(y_bot, c="k", lw=.8); ax.text(y_bot - 2, -11, "bottom edge", fontsize=8)
    ax.axvline(y_latch, c="k", lw=.8); ax.text(y_latch - 2, 62, "latch", fontsize=8)
    ax.annotate("", (y_bot, -16), (a_bot_y, -16), arrowprops=dict(arrowstyle="<->"))
    ax.text((y_bot + a_bot_y) / 2, -22, f"hang {y_bot - a_bot_y:.0f}", ha="center", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(170, a_bot_y - 10); ax.set_ylim(sky - 12, b["f_top"] + 8)
    ax.set_xlabel("y (mm): dish top edge left, A's bottom right"); ax.set_ylabel("mm above recess floor")
    ax.set_title("Section down the centreline, latch to the bottom of A")
    ax.legend(loc="upper left", ncol=3, fontsize=8); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(IMG / "03_centreline.png", dpi=100); plt.close(fig)

    # 4. 3D overview
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(10, 8)); ax = fig.add_subplot(projection="3d")
    k = 5
    X, Y = np.meshgrid(xs[::k], ys[::k])
    ax.plot_surface(X, Y, np.nan_to_num(S[::k, ::k], nan=0), color="#bbbbbb", alpha=.55, linewidth=0)

    def prism(poly, f_lo, f_hi, col, a):
        bot = [(x, y, f_lo) for x, y in poly]; top = [(x, y, f_hi) for x, y in poly]
        faces = [bot, top] + [[bot[i], bot[(i + 1) % len(poly)], top[(i + 1) % len(poly)], top[i]]
                              for i in range(len(poly))]
        ax.add_collection3d(Poly3DCollection(faces, fc=col, alpha=a, ec="k", lw=.3))

    def boxp(x, y):
        return [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]
    prism(a_outline, 0, a_low, C["A"], .5)
    prism(boxp([pi["x"][0] - CL, a_half], [pi["y"][0] - WALL, pi["y"][1] + WALL]), a_low, a_high, C["pi"], .8)
    for s in (1, -1):
        prism(boxp(sorted([s * b["x"][0], s * b["x"][1]]), b["y"]), b_floor - 8, b["f_top"], C["B"], .7)
    ax.set_box_aspect((350, 420, 100)); ax.view_init(30, -120)
    ax.set_xlim(-175, 175); ax.set_ylim(-230, 150); ax.set_zlim(-5, 95)
    ax.set_title("Rough blocks on the dish back: A blue, Pi bay lid green, B packs purple")
    fig.tight_layout(); fig.savefig(IMG / "04_overview_3d.png", dpi=100); plt.close(fig)


if __name__ == "__main__":
    main()
