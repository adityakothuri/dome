"""Check views of the A shell: sections of the exported STEP with the layout's part boxes on top.
Each view answers one question (see the titles). Run after build_a.py.

Run: .venv/bin/python v2/scripts/views_a.py
Writes v2/out/views/a_plan_d<d>.png, a_section_y<y>.png, a_section_x<x>.png
"""
import json
from pathlib import Path

import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

V2 = Path(__file__).resolve().parent.parent
ROOT = V2.parent
L = json.loads((V2 / "layout" / "layout.json").read_text())
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], -6.46 - hf["z"]
COL = dict(battery="#3b6fb6", pi_stack="#2e8b57", pi_usb_end="#2e8b57", pi_plug="#cc5500", board="#7a3fb0")


def load(n):
    s = cq.importers.importStep(str(V2 / "out" / "step" / f"dome_v2_{n}.step")).val()
    return s.translate(cq.Vector(0, 0, 6.46)).mirror("XY")          # back to d space


def cut_edges(shape, axis, at):
    """Edges of the section of `shape` by the plane axis = at, as lists of 2D points (the two other axes)."""
    big = 1000
    o = {"z": cq.Vector(-big, -big, at - 0.01), "y": cq.Vector(-big, at - 0.01, -big), "x": cq.Vector(at - 0.01, -big, -big)}[axis]
    sz = {"z": (2 * big, 2 * big, 0.02), "y": (2 * big, 0.02, 2 * big), "x": (0.02, 2 * big, 2 * big)}[axis]
    slab = shape.intersect(cq.Solid.makeBox(*sz, o))
    keep = {"z": (0, 1), "y": (0, 2), "x": (1, 2)}[axis]
    out = []
    for e in slab.Edges():
        pts = [e.positionAt(t) for t in np.linspace(0, 1, 12)]
        out.append([(p.toTuple()[keep[0]], p.toTuple()[keep[1]]) for p in pts])
    return out


def boxes():
    b = {k: (v["box"], v["d"]) for k, v in L["parts"].items() if "box" in v}
    bd, br = L["parts"]["board"], L["board_rules"]
    b["board"] = ([bd["x0"] - bd["w"], bd["x0"], bd["y0"], bd["y0"] + bd["l"]], [bd["bottom_d"], bd["top_d"]])
    b["board parts"] = (b["board"][0], [bd["top_d"], bd["top_d"] + br["top_part_max"]])
    return b


def main():
    base, lid = load("A_base"), load("A_lid")
    out = V2 / "out" / "views"
    B = boxes()
    # plan at d 33: does everything sit inside the walls, the seal land and the bosses?
    for dcut in (33.0, 12.0):
        fig, ax = plt.subplots(figsize=(13, 10))
        for e in cut_edges(base, "z", dcut):
            ax.plot(*zip(*e), color="k", lw=0.8)
        for k, (b, d) in B.items():
            if d[0] <= dcut <= d[1]:
                ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=COL.get(k, "#bbbbbb"), alpha=0.35, ec=COL.get(k, "#888888")))
                ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, k, ha="center", fontsize=8)
        for k, p in L["ports"].items():
            ax.plot(p["at"][0], p["at"][1], "r+", ms=9)
            ax.text(p["at"][0] + 2, p["at"][1] + 2, f'{k} (d {p["at"][2]})', fontsize=6, color="r")
        for i, (x, y) in enumerate(L["seal"]["screws"]):
            ax.text(x, y, str(i + 1), fontsize=6, color="b", ha="center", va="center")
        ax.add_patch(Rectangle((-130, -149.5), 260, 299, fc="none", ec="grey", ls=":"))
        dk, bs = L["dock"], L["dock"]["B_shell"]
        for side, x0 in (("near", L["A"]["outline"]["x0"] - bs["out_x"]), ("far", L["A"]["outline"]["x1"])):
            yc = dk[side]["centre_y"]
            ax.add_patch(Rectangle((x0, yc - bs["along_y"] / 2), bs["out_x"], bs["along_y"], fc="#cdb7e6", alpha=0.4, ec="#5b2a86"))
            ax.text(x0 + bs["out_x"] / 2, yc, "B pack", ha="center", fontsize=9)
            ax.plot([dk[side]["wall_x"]] * 2, [yc - 19, yc + 19], color="r", lw=3)
        ax.set_aspect("equal"); ax.set_xlim(-290, 215); ax.set_ylim(-255, 155)
        ax.set_title(f"A base cut {dcut:.0f} mm behind the recess floor (black = shell material edges). Dotted = dish outline. "
                     "x to the right = seen through the dish from the sky side", fontsize=9)
        fig.tight_layout(); fig.savefig(out / f"a_plan_d{dcut:.0f}.png", dpi=100); plt.close(fig)
    # sections across (constant y) and along (constant x): shell against the dish and the parts
    for axis, at in (("y", -120.0), ("y", -80.0), ("y", -210.0), ("x", -110.0), ("x", 0.0)):
        fig, ax = plt.subplots(figsize=(14, 4.5))
        for s, c in ((base, "k"), (lid, "#5b2a86")):
            for e in cut_edges(s, axis, at):
                ax.plot(*zip(*e), color=c, lw=0.9)
        if axis == "y":
            j = np.argmin(abs(YS - at))
            if abs(YS[j] - at) < 1:
                ax.fill_between(XS, -13, np.nan_to_num(H[j], nan=-13), color="#cccccc")
            lo, hi, a0, a1 = 2, 3, 0, 1
            ax.set_xlim(-165, 95)
        else:
            i = np.argmin(abs(XS - at))
            ax.fill_between(YS, -13, np.nan_to_num(H[:, i], nan=-13), color="#cccccc")
            lo, hi, a0, a1 = 0, 1, 2, 3
            ax.set_xlim(-255, -30)
        for k, (b, d) in B.items():
            if b[lo] <= at <= b[hi]:
                ax.add_patch(Rectangle((b[a0], d[0]), b[a1] - b[a0], d[1] - d[0], fc=COL.get(k, "#bbbbbb"), alpha=0.35, ec=COL.get(k, "#888888")))
                ax.text((b[a0] + b[a1]) / 2, (d[0] + d[1]) / 2, k, ha="center", fontsize=7)
        ax.set_aspect("equal"); ax.set_ylim(-15, 42)
        ax.set_title(f"Section at {axis} = {at:.0f}: shell (black), lid (purple), dish from the ray-cast (grey), part boxes. Up = away from the sky face", fontsize=9)
        fig.tight_layout(); fig.savefig(out / f"a_section_{axis}{at:.0f}.png", dpi=100); plt.close(fig)
    print("views written")


if __name__ == "__main__":
    main()
