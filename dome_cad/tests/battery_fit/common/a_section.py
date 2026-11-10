"""Battery fit tests: cutaway of A and both packs, showing where the batteries lie relative to the dish.
Cut across the slide at y (the A battery's centre), seen from behind (tail side); dish in light grey.
Run after build.py: .venv/bin/python tests/battery_fit/common/a_section.py <variant>  ->  <variant>/views/section_A.png"""
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import views as W  # noqa: E402

V, A, plt = W.V, W.A, W.plt


def main(v):
    P, BO, M_ = W.load_variant(v)
    b = V.zbounds(V.F["batt_A"]["body"])
    yc = (b[2] + b[3]) / 2
    keep = A.box(-400, 400, yc, 400, -600, 600)           # keep the part ahead of the cut; look at it from the tail (-y)
    its = []
    d = W.cut(W.dish_items and __import__("cadquery").importers.importStep(str(V.ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0], A.box(0, 140, yc, 160, -40, 10))
    if d:
        P_, T = W.tess(d, 0.8)
        its.append((P_, T, W.C_DISH, None))
        its.append((P_ * np.array([-1, 1, 1]), T, W.C_DISH, None))   # left half by symmetry (OCC fails on the STEP's left half)
    for n, s in P.items():
        c = W.cut(s, keep)
        if c:
            its.append((*W.tess(c, 0.3), W.printed_colour(n), None))
    for n, (s, g) in BO.items():
        c = W.cut(s, keep)
        if c:
            its.append((*W.tess(c, 0.3), W.colour(n, g), None))
    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    W.project(its, (np.array([-1.0, 0, 0]), np.array([0, 0, -1.0])), ax)   # from the tail: screen x = -x, up = away from the dish
    ax.axhline(30.1, color=W.PURPLE, lw=0.9, ls="-.")
    ax.text(-178, 31, "dish back", color=W.PURPLE, fontsize=7, va="bottom")
    ax.set_xlim(-180, 180)
    ax.set_ylim(-15, 275)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([118, 168], [265, 265], color=W.INK, lw=1.2)
    ax.text(143, 267, "50 mm", ha="center", va="bottom", fontsize=7)
    fig.suptitle(f"{W.SHORT.get(v, v)}: where do the batteries lie? (cut across at y {yc:.0f}, seen from the tail)", x=0.02, ha="left",
                 color=W.PURPLE, fontsize=10, fontweight="bold")
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.93)
    out = V.FIT / v / "views" / "section_A.png"
    fig.savefig(out, dpi=150)
    print("wrote", out)


def plan(v):
    """A and the packs with the cover, kickstand and pack floors off, seen from behind (cover side): the plan layout."""
    P, BO, M_ = W.load_variant(v)
    its = []
    d = __import__("cadquery").importers.importStep(str(V.ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    its.append((*W.tess(d, 1.0), W.C_DISH, None))
    skip = ("a_cover", "stand_panel", "stand_bar", "heat_plate")
    for n, s in P.items():
        if n in skip:
            continue
        if n.startswith("b_side") and not n.endswith("lid"):
            c = W.cut(s, A.box(-400, 400, -400, 400, -9.5 - V.L.D + V.L.PACK_FLOOR + 0.2, 100))   # floor off
            s = c
        if n == "a_shell":
            s = s
        if s:
            its.append((*W.tess(s, 0.3), W.C_PRINT, None))
    for n, (s, g) in BO.items():
        if n.startswith("Southco"):
            continue
        its.append((*W.tess(s, 0.3), W.colour(n, g), None))
    fig, ax = plt.subplots(figsize=(8.0, 7.0))
    W.project(its, W.CAMS["back"], ax)
    ax.set_xlim(-240, 240)
    ax.set_ylim(-320, 160)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([170, 220], [150, 150], color=W.INK, lw=1.2)
    ax.text(195, 152, "50 mm", ha="center", va="bottom", fontsize=7)
    ax.axhline(-149.5, color=W.PURPLE, lw=0.8, ls="--")
    ax.text(-236, -147, "dish bottom edge", color=W.PURPLE, fontsize=7, va="bottom")
    fig.suptitle(f"{W.SHORT.get(v, v)}: plan, seen from behind with the cover, kickstand and pack floors off", x=0.02, ha="left",
                 color=W.PURPLE, fontsize=10, fontweight="bold")
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.94)
    out = V.FIT / v / "views" / "plan_inside.png"
    fig.savefig(out, dpi=150)
    print("wrote", out)



if __name__ == "__main__":
    for v in [a for a in sys.argv[1:] if not a.startswith("--")]:
        main(v)
        plan(v)
