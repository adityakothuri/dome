"""rev14 concept "spine": long narrow A (R567 flat, Pi stack in line below it) with short, fat
B modules (BatterySpace LF-H1P6S4R2WRH, 110 x 71 x 39 lying flat) docking on A's sides, two slots
per side. Block study only.

Reads the "dish" block of rev14/layout.json + reports/dish_heightfield.npz; writes the
"concept_spine" block back and figures to reports/rev14/img/spine_*.png.
f = mm above the recess floor (dish z -6.46), toward the back.

Run: .venv/bin/python scripts/concept_spine_rev14.py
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

BAT_A = dict(L=210.0, W=72.0, T=28.0, mass_g=726, wh=84.5, part="PR-CU-R567")
MOD = dict(L=110.0, W=71.0, T=39.0, mass_g=500, wh=57.6, part="LF-H1P6S4R2WRH", note="as sold, lying flat")
PI = dict(L=85.0, W=56.0, H=47.0)
RELAY = dict(L=57.0, W=25.0, H=20.0)
ADAPTER_T, FLOOR_T, LID_T, WALL, CL = 3.0, 2.0, 2.5, 2.0, 0.5
M_WALL, M_CL, M_GAP = 1.6, 0.3, 2.0            # module wall, clearance round the battery, gap between modules
A_HALF = 45.0                                   # Pi 56 + relay 25 + clearances + walls -> 90 wide
SLOT_TOP_Y = -60.0                              # first module slot starts here (below the high slope)


def main():
    lay = json.loads(LAYOUT.read_text())
    dish = lay["dish"]
    hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
    xs, ys, S = hf["xs"], hf["ys"], dish["recess_floor_z"] - hf["z"]
    sky = -dish["dish_thickness_at_recess"]
    y_latch, y_bot = dish["latch_y"], dish["bottom_edge_y"]
    st = dish["stations"]
    p = np.polyfit([s["y"] for s in st], [s["half_width_from_behind"] for s in st], 1)
    edge = lambda y: np.polyval(p, y)

    def surf(x0, x1, y0, y1):
        m = (xs >= min(x0, x1)) & (xs <= max(x0, x1))
        n = (ys >= min(y0, y1)) & (ys <= max(y0, y1))
        sub = S[np.ix_(n, m)]
        return 0.0 if sub.size == 0 or np.all(np.isnan(sub)) else float(np.nanmax(sub))

    f0 = ADAPTER_T + FLOOR_T
    bat = dict(x=[-BAT_A["W"] / 2, BAT_A["W"] / 2], y=[y_latch - WALL - CL - BAT_A["L"], y_latch - WALL - CL],
               f=[f0, f0 + BAT_A["T"]])
    pi_y1 = bat["y"][0] - 3.0
    pi = dict(x=[-A_HALF + WALL + CL, -A_HALF + WALL + CL + PI["W"]], y=[pi_y1 - PI["L"], pi_y1], f=[f0, f0 + PI["H"]])
    relay = dict(x=[pi["x"][1] + 1.0, pi["x"][1] + 1.0 + RELAY["W"]], y=[pi_y1 - RELAY["L"], pi_y1],
                 f=[f0, f0 + RELAY["H"]])
    a_bot_y = pi["y"][0] - CL - WALL
    a_low = round(bat["f"][1] + LID_T, 1)
    a_high = round(pi["f"][1] + LID_T, 1)
    y_full = float((A_HALF + 1 - p[1]) / p[0])         # V wide enough for the full 90 mm
    tip_half = float(edge(y_latch) - 1)
    a_outline = [(tip_half, y_latch), (A_HALF, y_full), (A_HALF, a_bot_y), (-A_HALF, a_bot_y),
                 (-A_HALF, y_full), (-tip_half, y_latch)]

    # modules: identical part, two slots per side
    mw = MOD["W"] + 2 * (M_WALL + M_CL)
    ml = MOD["L"] + 2 * (M_WALL + M_CL)
    mx = [A_HALF + CL, A_HALF + CL + mw]
    slots = []
    y = SLOT_TOP_Y
    for k in range(2):
        slots.append([y - ml, y])
        y = y - ml - M_GAP
    under = max(surf(mx[0], mx[1], s[0], s[1]) for s in slots)
    m_bat_f0 = under + 0.5 + M_WALL
    m_top = round(m_bat_f0 + MOD["T"] + M_CL + M_WALL, 1)
    hang = round(y_bot - min(a_bot_y, slots[-1][0]), 1)
    nums = {
        "A_width": 2 * A_HALF, "A_length_from_latch": round(y_latch - a_bot_y, 1),
        "A_top_over_battery": a_low, "A_top_over_pi": a_high,
        "module_outer": [round(mw, 1), round(ml, 1)], "module_top": m_top,
        "module_top_vs_A_pi_lid": round(m_top - a_high, 1),
        "overall_width": round(2 * mx[1], 1), "overhang_past_each_side": round(max(0, mx[1] - 130), 1),
        "hang_below_bottom_edge": hang,
        "total_depth_incl_dish": round(max(m_top, a_high) - sky, 1),
        "energy_Wh": {"A_only": BAT_A["wh"], "A+2": round(BAT_A["wh"] + 2 * MOD["wh"], 1),
                      "A+4": round(BAT_A["wh"] + 4 * MOD["wh"], 1)},
        "battery_mass_kg": {"A+2": round((BAT_A["mass_g"] + 2 * MOD["mass_g"]) / 1000, 2),
                            "A+4": round((BAT_A["mass_g"] + 4 * MOD["mass_g"]) / 1000, 2)},
    }
    lay["concept_spine"] = dict(battery_A=BAT_A, module_battery=MOD, pi_stack=PI, relay=RELAY,
                                a_battery=bat, pi=pi, relay_zone=relay, a_outline=a_outline, a_bottom_y=a_bot_y,
                                a_low_top=a_low, a_high_top=a_high, module_x_right=mx, module_slots_y=slots,
                                module_battery_f=[m_bat_f0, m_bat_f0 + MOD["T"]], numbers=nums,
                                status="block study; shell numbers assumed")
    LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    print(json.dumps(nums, indent=1))

    IMG.mkdir(parents=True, exist_ok=True)
    C = dict(dish="#cfcfcf", A="#4a6fa5", bat="#e0a030", pi="#3c9a5f", pwr="#b0503c", M="#7a5ea8", rec="#c0392b")

    def rect(ax, x, y, **k):
        x, y = sorted(x), sorted(y)
        ax.add_patch(Rectangle((x[0], y[0]), x[1] - x[0], y[1] - y[0], **k))

    # back view
    fig, ax = plt.subplots(figsize=(8, 11))
    ax.contourf(xs, ys, S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.5)
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, lw=1.2, ec="k"))
    yy = np.linspace(y_latch, -143, 50)
    ax.plot(edge(yy), yy, c=C["rec"], lw=1.5, label="recess edge (measured)")
    ax.plot(-edge(yy), yy, c=C["rec"], lw=1.5)
    ax.add_patch(Polygon(a_outline, closed=True, fc=C["A"], alpha=.25, ec=C["A"], lw=2, label="Dome A"))
    rect(ax, bat["x"], bat["y"], fc=C["bat"], alpha=.85, label="R567 (A)")
    rect(ax, pi["x"], pi["y"], fc=C["pi"], alpha=.8, label="Pi stack")
    rect(ax, relay["x"], relay["y"], fc=C["pwr"], alpha=.7, label="relay, fuses, WAGO")
    for s in (1, -1):
        for k, sl in enumerate(slots):
            rect(ax, [s * mx[0], s * mx[1]], sl, fc=C["M"], alpha=.3, ec=C["M"], lw=2,
                 label="B module (same part x4)" if (s > 0 and k == 0) else None)
            cx, cy = s * (mx[0] + mx[1]) / 2, (sl[0] + sl[1]) / 2
            rect(ax, [cx - MOD["W"] / 2, cx + MOD["W"] / 2], [cy - MOD["L"] / 2, cy + MOD["L"] / 2], fc=C["bat"], alpha=.6)
    ax.axhline(y_bot, c="k", ls=":", lw=.8)
    lo = min(a_bot_y, slots[-1][0])
    ax.annotate("", (140, y_bot), (140, lo), arrowprops=dict(arrowstyle="<->"))
    ax.text(143, (y_bot + lo) / 2, f"hang\n{hang:.0f}", va="center", fontsize=9)
    ax.annotate("", (-mx[1], lo - 10), (mx[1], lo - 10), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, lo - 20, f"overall {2*mx[1]:.0f} (dish 260)", ha="center", fontsize=9)
    ax.text(0, a_bot_y + 8, f"A {2*A_HALF:.0f} wide", ha="center", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-160, 170); ax.set_ylim(lo - 28, 155)
    ax.set_title("Spine concept, back view, to scale (mm)")
    ax.legend(loc="upper left", fontsize=8, framealpha=.9); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(IMG / "spine_01_back.png", dpi=100); plt.close(fig)

    # cross-section through the upper module slot (on the dish)
    ysec = int(round((slots[0][0] + slots[0][1]) / 2))
    j = np.argmin(abs(ys - ysec))
    fig, ax = plt.subplots(figsize=(13, 4.6))
    prof = S[j]; ok = ~np.isnan(prof)
    ax.fill_between(xs[ok], sky, prof[ok], color=C["dish"], label="dish")
    for s in (1, -1):
        lo_, hi_ = sorted([s * mx[0], s * mx[1]])
        m = (xs >= lo_) & (xs <= hi_)
        ax.fill_between(xs[m], np.nan_to_num(S[j][m], nan=0) + .5, m_top, color=C["M"], alpha=.3,
                        label="B module (bottom cut to dish)" if s > 0 else None)
        cx = s * (mx[0] + mx[1]) / 2
        rect(ax, [cx - MOD["W"] / 2, cx + MOD["W"] / 2], [m_bat_f0, m_bat_f0 + MOD["T"]], fc=C["bat"], alpha=.85)
    rect(ax, [-A_HALF, A_HALF], [0, ADAPTER_T], fc="#888", label="adapter")
    rect(ax, [-A_HALF, A_HALF], [ADAPTER_T, a_low], fc=C["A"], alpha=.22, ec=C["A"], label="Dome A")
    rect(ax, bat["x"], bat["f"], fc=C["bat"], alpha=.85, label="batteries")
    for v, t in [(sky, f"sky face {sky:.1f}"), (0, "recess floor 0"), (a_low, f"A {a_low}"),
                 (a_high, f"A Pi lid {a_high} (further down)"), (m_top, f"module top {m_top}")]:
        ax.axhline(v, c="k", ls=":", lw=.5); ax.text(-158, v + .8, t, fontsize=8)
    ax.axvline(130, c="k", lw=.6); ax.axvline(-130, c="k", lw=.6)
    ax.set_aspect("equal"); ax.set_xlim(-160, 160); ax.set_ylim(sky - 4, max(m_top, a_high) + 10)
    ax.set_title(f"Section across the dish at y = {ysec} (through the upper modules)")
    ax.legend(loc="upper center", ncol=6, fontsize=8); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(IMG / "spine_02_cross.png", dpi=100); plt.close(fig)

    # centreline
    fig, ax = plt.subplots(figsize=(13, 4.2))
    c0 = S[:, np.argmin(abs(xs))]; ok = ~np.isnan(c0)
    ax.fill_between(ys[ok], sky, c0[ok], color=C["dish"], label="dish")
    rect(ax, [a_bot_y, y_latch], [0, ADAPTER_T], fc="#888", label="adapter")
    rect(ax, [bat["y"][0] - 1.5, y_latch], [ADAPTER_T, a_low], fc=C["A"], alpha=.22, ec=C["A"], label="Dome A")
    rect(ax, [a_bot_y, bat["y"][0] - 1.5], [ADAPTER_T, a_high], fc=C["A"], alpha=.22, ec=C["A"])
    rect(ax, bat["y"], bat["f"], fc=C["bat"], alpha=.85, label="R567")
    rect(ax, pi["y"], pi["f"], fc=C["pi"], alpha=.8, label="Pi stack")
    for k, sl in enumerate(slots):
        rect(ax, sl, [m_bat_f0 - 2, m_top], fill=False, ec=C["M"], ls="--", lw=1.4,
             label="modules (beside)" if k == 0 else None)
    for v in (sky, 0, a_low, a_high, m_top):
        ax.axhline(v, c="k", ls=":", lw=.5); ax.text(160, v + .8, f"{v:.1f}", fontsize=8)
    ax.axvline(y_bot, c="k", lw=.8); ax.text(y_bot - 2, -11, "bottom edge", fontsize=8)
    ax.axvline(y_latch, c="k", lw=.8); ax.text(y_latch - 2, 50, "latch", fontsize=8)
    ax.annotate("", (y_bot, -17), (lo, -17), arrowprops=dict(arrowstyle="<->"))
    ax.text((y_bot + lo) / 2, -23, f"hang {hang:.0f}", ha="center", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(170, lo - 10); ax.set_ylim(sky - 14, max(m_top, a_high) + 8)
    ax.set_xlabel("y (mm): dish top edge left, A's bottom right"); ax.set_ylabel("mm above recess floor")
    ax.set_title("Spine concept, section down the centreline")
    ax.legend(loc="upper left", ncol=3, fontsize=8); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(IMG / "spine_03_centre.png", dpi=100); plt.close(fig)

    # 3D
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(10, 8)); ax = fig.add_subplot(projection="3d")
    k = 5
    X, Y = np.meshgrid(xs[::k], ys[::k])
    ax.plot_surface(X, Y, np.nan_to_num(S[::k, ::k], nan=0), color="#bbbbbb", alpha=.55, linewidth=0)

    def prism(poly, lo_, hi_, col, a):
        b = [(x, y, lo_) for x, y in poly]; t = [(x, y, hi_) for x, y in poly]
        fs = [b, t] + [[b[i], b[(i + 1) % len(poly)], t[(i + 1) % len(poly)], t[i]] for i in range(len(poly))]
        ax.add_collection3d(Poly3DCollection(fs, fc=col, alpha=a, ec="k", lw=.3))
    box = lambda x, y: [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]
    split = bat["y"][0] - 1.5
    prism([pt for pt in a_outline if pt[1] >= y_full] + [(-A_HALF, split), (A_HALF, split)][::-1][::-1]
          if False else [a_outline[0], a_outline[1], (A_HALF, split), (-A_HALF, split), a_outline[4], a_outline[5]],
          0, a_low, C["A"], .55)
    prism(box([-A_HALF, A_HALF], [a_bot_y, split]), 0, a_high, C["A"], .7)
    for s in (1, -1):
        for sl in slots:
            prism(box(sorted([s * mx[0], s * mx[1]]), sl), max(0, m_bat_f0 - 18), m_top, C["M"], .7)
    ax.set_box_aspect((300, 460, 90)); ax.view_init(32, -120)
    ax.set_xlim(-150, 150); ax.set_ylim(lo - 10, 150); ax.set_zlim(-5, 85)
    ax.set_title("Spine concept: A blue, four B modules purple")
    fig.tight_layout(); fig.savefig(IMG / "spine_04_3d.png", dpi=100); plt.close(fig)


if __name__ == "__main__":
    main()
