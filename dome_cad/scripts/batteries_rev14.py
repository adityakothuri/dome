"""rev14: realistic B-rep models + drawing sheets of the two exact BatterySpace packs, and the power schematic.

  A pack : BatterySpace CU-K157-V2   (product 5024)  LiFePO4 26650 4S2P "2X4S/S flat", 12.8 V 6.6 Ah 84.5 Wh, 137 x 110 x 28, 751 g
  B pack : BatterySpace LF-H1P6S4R2WRH-V1 (product 12976) LiFePO4 18650 4S3P, 12.8 V 4.5 Ah 57.6 Wh, 110 x 39 x 71, 500 g

Sources (fetched 10 Nov 2026): the two product pages and their photos. What is read from a photo, not a datasheet, is
flagged "photo" in SPEC; what is my assumption is flagged "assumed". BatterySpace publishes no drawing: confirm the
starred items with them before ordering (see ORDER_NOTES).

Each model is built in its own frame, centred on the nominal envelope:
  K157 : X = 137 length (cell axes), Y = 110 width (4 cells + PCM strip on -Y), Z = 28 thickness
  LF-H : X = 110 length (6 cells), Y = 39 width (2 cells), Z = 71 height (cell axes, PCM on +Z); leads leave the -X end

Run: .venv/bin/python scripts/batteries_rev14.py      (STEPs to step/rev14/, sheets + renders to reports/rev14/img/)
"""
import json
import math
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "reports" / "rev14" / "img"
STEPDIR = ROOT / "step" / "rev14"
LAYOUT = ROOT / "rev14" / "layout.json"

SPEC = {
    "K157": dict(
        role="Dome A (one)", sku="CU-K157-V2", product_id=5024,
        url="https://www.batteryspace.com/LiFePO4-26650-Battery-12.8V-6.6Ah-84Wh-7A-rate-2X4S/S-Flat-26650-3300.aspx",
        title="LiFePO4 26650 battery 12.8 V 6.6 Ah (84.5 Wh, 7 A rate, 2X4S/S flat, 26650-3300), UN38.3 passed",
        option="Terminal: CU-K157-V2 (6\" 18AWG red/black, one pair)", price_usd=[135.00, 136.79], lead_days="5 business days",
        cells="8 x LiFePO4 26650 3300 mAh, 4S2P", v_nom=12.8, v_max=14.6, v_cut=8.0, ah=6.6, wh=84.5,
        size=[137, 110, 28], mass_g=751, pcm="7 A limit (overcharge, overdischarge, short); 7.3 A polyswitch",
        charge="std 1.32 A, max 3.4 A; 0..45 C", discharge="max 7 A; -20..60 C",
        lead="6 in (152 mm) 18AWG red/black, open ends with heat-shrink tips",
        cell_dia=26.4, cell_len=65.4, wrap=0.8, pcm_strip=2.6,
        photo_notes=["cells lie along the 137 length, 4 across the 110 (scalloped 110 x 28 ends): photo",
                     "PCM along one 137 x 28 long side (flat side): photo",
                     "leads leave that long side at one corner: photo",
                     "two rows end to end, strap layout inside: assumed"]),
    "LFH": dict(
        role="each B module (two)", sku="LF-H1P6S4R2WRH-V1", product_id=12976,
        url="https://www.batteryspace.com/lifepo418650battery128v4050mah5184wh7aratewpcb-6.aspx",
        title="LiFePO4 18650 battery 12.8 V 4500 mAh (57.6 Wh, 7 A rate), UN38.3 passed",
        option="Terminal: V1 (6\" 18AWG open-end wires)", price_usd=[120.75, 129.95], lead_days="5-7 business days",
        cells="12 x LiFePO4 18650 1500 mAh, 4S3P", v_nom=12.8, v_max=14.6, v_cut=8.0, ah=4.5, wh=57.6,
        size=[110, 39, 71], mass_g=500, pcm="7 A limit (overcharge, overdischarge, overdrain, short); 7 A polyswitch",
        charge="std 2.25 A, max 3.45 A", discharge="std 2.25 A, max 7 A; >1000 cycles to 80 %",
        lead="6 in (152 mm) 18AWG red/black open ends (V1)",
        cell_dia=18.2, cell_len=65.0, wrap=0.4, pcm_strip=4.9,
        photo_notes=["12 blue cells upright on the 71 axis, 6 along the 110, 2 across the 39: photo",
                     "shrink sleeve open at the 39 x 71 ends (blue cells show): photo",
                     "leads leave one 39 x 71 end at its top corner and run down it: photo",
                     "PCM on the top cell ends (71 - 65 cell = 6 mm): assumed",
                     "URL says 4050 mAh / 51.84 Wh; page text and label say 4.5 Ah / 57.6 Wh: confirm"]),
}

ORDER_NOTES = [
    "Ask BatterySpace for the outline drawing and the +/- tolerance on 137 x 110 x 28 and 110 x 39 x 71 (CAD allows +1 mm on every side).",
    "Ask which face and corner the leads leave from (the CAD follows the photos) and ask for 8 in leads instead of 6 in if they will.",
    "Ask whether the K157's PCM has one common port (V2, two wires) - the CAD and schematic assume a common charge/discharge port.",
    "Ask for the PCM's overcurrent trip (stated only as 7 A) and whether it carries a 10 k NTC; the GV-5 does not need one.",
    "Ask for the UN38.3 test summary for both SKUs (required to fly or ship the kit).",
    "Confirm the LF-H capacity: the page title says 4500 mAh / 57.6 Wh, its URL 4050 mAh / 51.84 Wh.",
]


# ---------------- geometry helpers ----------------
def profile_extrude(circles, r, rect, length, axis_round):
    """union of circles (r) and a filler rect in the local XY plane, extruded along Z from -length/2,
    intersected with a box whose Z-end edges are rounded (shrink-wrap shoulders)"""
    s = None
    for (cx, cy) in circles:
        c = cq.Solid.makeCylinder(r, length, cq.Vector(cx, cy, -length / 2))
        s = c if s is None else s.fuse(c)
    (x0, x1, y0, y1) = rect
    s = s.fuse(cq.Solid.makeBox(x1 - x0, y1 - y0, length, cq.Vector(x0, y0, -length / 2))).clean()
    bb = s.BoundingBox()
    rb = cq.Workplane("XY").box(bb.xlen + 0.02, bb.ylen + 0.02, length).translate(((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, 0)) \
        .edges("not |Z").fillet(axis_round)
    return s.intersect(rb.val()).clean()


def rot_to(shape, cols):
    """rotate a shape so local X, Y, Z map to the three column vectors in cols (a proper rotation)"""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    t = gp_Trsf()
    (a, b, c) = cols
    t.SetValues(a[0], b[0], c[0], 0, a[1], b[1], c[1], 0, a[2], b[2], c[2], 0)
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def lead(p0, d, length, od=2.3):
    return cq.Solid.makeCylinder(od / 2, length, cq.Vector(*p0), cq.Vector(*d))


# ---------------- the two packs ----------------
def build_K157(lead_len=152.0, lead_sign=1):
    s = SPEC["K157"]
    L, Wd, T = s["size"]
    r, cl, t = s["cell_dia"] / 2, s["cell_len"], s["wrap"]
    ys = [-Wd / 2 + t + s["pcm_strip"] + r + i * 2 * r for i in range(4)]       # 4 across, PCM strip on -Y
    # wrap: work in a frame where the extrude axis is Z, then turn Z -> X
    circ = [(y, 0.0) for y in ys]                                               # (local Y, local Z) in the profile plane
    valley = 1.2
    outer = profile_extrude(circ, r + t, (-Wd / 2, Wd / 2, -(r + t - valley), r + t - valley), L, 3.0)
    inner = profile_extrude(circ, r, (-Wd / 2 + t, Wd / 2 - t, -(r - valley), r - valley), L - 2 * t, 2.5)
    toX = lambda sh: rot_to(sh, [(0, 1, 0), (0, 0, 1), (1, 0, 0)])             # profile (Y,Z) frame: local X->Y, Y->Z, Z->X
    wrap = toX(outer.cut(inner))
    env = toX(outer)
    parts = {"wrap": [wrap], "cells": [], "cell_caps": [], "nickel": [], "pcm": [], "pcm_parts": [], "polyswitch": [],
             "lead_red": [], "lead_black": [], "lead_tip": [], "label_white": [], "label_yellow": []}
    xr = cl / 2 + 0.6
    for sx in (-1, 1):
        for y in ys:
            x0 = sx * xr - cl / 2
            parts["cells"].append(cq.Solid.makeCylinder(r - 0.05, cl - 1.0, cq.Vector(x0 + 0.5, y, 0), cq.Vector(1, 0, 0)))
            for e in (x0, x0 + cl - 0.5):
                parts["cell_caps"].append(cq.Solid.makeCylinder(r - 1.6, 0.5, cq.Vector(e, y, 0), cq.Vector(1, 0, 0)))
    # nickel: outer-end straps join cells 1-2 and 3-4 of each row; middle plates join both rows' inner ends 1 | 2-3 | 4
    for sx in (-1, 1):
        xo = sx * (xr + cl / 2) + (0 if sx > 0 else -0.2)
        for (i, j) in ((0, 1), (2, 3)):
            parts["nickel"].append(cq.Solid.makeBox(0.2, ys[j] - ys[i] + 10, 9, cq.Vector(xo, ys[i] - 5, -4.5)))
    for grp in ((0,), (1, 2), (3,)):
        y0, y1 = ys[grp[0]] - 5, ys[grp[-1]] + 5
        parts["nickel"].append(cq.Solid.makeBox(1.0, y1 - y0, 9, cq.Vector(-0.5, y0, -4.5)))
    # PCM: 120 x 22 board along the -Y side, parts toward the cells
    yb = -Wd / 2 + t
    parts["pcm"].append(cq.Solid.makeBox(120, 1.6, 22, cq.Vector(-60, yb, -11)))
    for k, xx in enumerate((-48, -30, -12, 6, 24)):
        parts["pcm_parts"].append(cq.Solid.makeBox(9 if k % 2 == 0 else 5, 0.9, 6 if k % 2 == 0 else 4,
                                                   cq.Vector(xx, yb + 1.6, -3 if k % 2 == 0 else -2)))
    parts["polyswitch"].append(cq.Solid.makeBox(11, 0.9, 6, cq.Vector(40, yb + 1.6, -3)))
    # leads leave the -Y long side at the +X corner (photo), side by side along X
    ex = lead_sign * (L / 2 - 9)
    for nm, xx in (("lead_red", ex - 1.6), ("lead_black", ex + 1.6)):
        parts[nm].append(lead((xx, -Wd / 2 + 1.0, 0.0), (0, -1, 0), lead_len + 1.0))
        if lead_len > 60:
            parts["lead_tip"].append(lead((xx, -Wd / 2 - lead_len + 12, 0.0), (0, -1, 0), 12, 2.9))
    # labels on the +Z face, sitting on the cell crowns
    zc = r + t
    parts["label_white"].append(cq.Solid.makeBox(62, 40, 0.12, cq.Vector(-46, 2, zc)))
    parts["label_yellow"].append(cq.Solid.makeBox(62, 36, 0.12, cq.Vector(-46, -38, zc)))
    return parts, env


def build_LFH(lead_len=152.0):
    s = SPEC["LFH"]
    L, Wd, H = s["size"]
    r, cl, t = s["cell_dia"] / 2, s["cell_len"], s["wrap"]
    xs = [-L / 2 + t + r + i * 2 * r for i in range(6)]
    ys = [-(r + 0.9), r + 0.9]            # 1.8 mm insulating board between the two rows -> 39.0 wide
    circ = [(x, y) for x in xs for y in ys]
    valley = 1.0
    outer = profile_extrude(circ, r + t, (-L / 2, L / 2, -(Wd / 2 - valley), Wd / 2 - valley), H, 2.0)
    inner = profile_extrude(circ, r, (-L / 2 + t, L / 2 - t, -(Wd / 2 - t - valley), Wd / 2 - t - valley), H - 2 * t, 1.6)
    wrap = outer.cut(inner)
    # sleeve open at the two 39 x 71 ends (photo: blue cells show)
    for sx in (-1, 1):
        win = cq.Workplane("YZ").workplane(offset=sx * L / 2 - (2 if sx > 0 else -2) - 2).rect(Wd - 9, H - 12).extrude(4).edges("|X").fillet(5).val()
        wrap = wrap.cut(win)
    parts = {"wrap": [wrap], "cells": [], "cell_caps": [], "nickel": [], "pcm": [], "pcm_parts": [], "polyswitch": [],
             "lead_red": [], "lead_black": [], "lead_tip": [], "label_white": [], "label_yellow": []}
    z0 = -H / 2 + t + 0.3
    for x in xs:
        for y in ys:
            parts["cells"].append(cq.Solid.makeCylinder(r - 0.05, cl - 0.6, cq.Vector(x, y, z0 + 0.3)))
            for e in (z0, z0 + cl - 0.3):
                parts["cell_caps"].append(cq.Solid.makeCylinder(r - 1.4, 0.3, cq.Vector(x, y, e)))
    # 4S3P groups: G1 = row -Y cells 0-2, G2 = row -Y cells 3-5, G3 = row +Y cells 3-5, G4 = row +Y cells 0-2
    zb, zt = z0 - 0.2, z0 + cl
    span = lambda i0, i1, y0, y1, zz: cq.Solid.makeBox(xs[i1] - xs[i0] + 12, y1 - y0 + 12, 0.2, cq.Vector(xs[i0] - 6, y0 - 6, zz))
    parts["nickel"] += [span(0, 5, ys[0], ys[0], zb), span(0, 5, ys[1], ys[1], zb),          # bottom: G1-G2, G3-G4
                        span(3, 5, ys[0], ys[1], zt), span(0, 2, ys[0], ys[0], zt), span(0, 2, ys[1], ys[1], zt)]  # top: G2-G3, G1(-), G4(+)
    parts["pcm"].append(cq.Solid.makeBox(100, Wd - 7, 1.6, cq.Vector(-50, -(Wd - 7) / 2, zt + 0.4)))
    for k, xx in enumerate((-40, -22, -4, 14)):
        parts["pcm_parts"].append(cq.Solid.makeBox(8 if k % 2 == 0 else 5, 6, 1.8, cq.Vector(xx, -3, zt + 2.0)))
    parts["polyswitch"].append(cq.Solid.makeBox(11, 6, 1.4, cq.Vector(30, -3, zt + 2.0)))
    # leads leave the -X end at its top corner and turn down that end (photo); here they continue straight out along -X
    for nm, yy in (("lead_red", -3.0), ("lead_black", 3.0)):
        parts[nm].append(lead((-L / 2 + 1.0, yy, H / 2 - 5), (-1, 0, 0), lead_len + 1.0))
        if lead_len > 60:
            parts["lead_tip"].append(lead((-L / 2 - lead_len + 12, yy, H / 2 - 5), (-1, 0, 0), 12, 2.9))
    yc = Wd / 2
    parts["label_white"].append(cq.Solid.makeBox(46, 0.12, 50, cq.Vector(-50, yc, -26)))      # white label next to the lead end (photo)
    parts["label_yellow"].append(cq.Solid.makeBox(38, 0.12, 50, cq.Vector(0, yc, -26)))
    return parts, outer


def compound(parts, keys=None):
    sol = [s for k, v in parts.items() if keys is None or k in keys for s in v]
    return cq.Compound.makeCompound(sol)


def placed(parts, cols, center):
    """rotate (local -> cols) and move the nominal-envelope centre to `center`"""
    out = {}
    for k, v in parts.items():
        out[k] = [rot_to(s, cols).translate(cq.Vector(*center)) for s in v]
    return out


# ---------------- drawing sheets ----------------
def sheet(key, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
    s = SPEC[key]
    L, Wd, T = s["size"]
    r = s["cell_dia"] / 2
    fig = plt.figure(figsize=(13, 8.6))
    ax = fig.add_axes([0.03, 0.06, 0.62, 0.86])
    ax.set_aspect("equal"); ax.axis("off")
    ink, dim, cellc, pcmc = "#1d1f22", "#4a6fa5", "#c7d3e6" if key == "LFH" else "#d9dde3", "#3f8f5a"

    def dline(p0, p1, txt, off, horiz=True):
        if horiz:
            y = p0[1] + off
            ax.annotate("", (p0[0], y), (p1[0], y), arrowprops=dict(arrowstyle="<->", color=dim, lw=.9))
            ax.plot([p0[0], p0[0]], [p0[1], y], c=dim, lw=.4); ax.plot([p1[0], p1[0]], [p1[1], y], c=dim, lw=.4)
            ax.text((p0[0] + p1[0]) / 2, y + (2 if off > 0 else -6), txt, ha="center", fontsize=9, color=dim)
        else:
            x = p0[0] + off
            ax.annotate("", (x, p0[1]), (x, p1[1]), arrowprops=dict(arrowstyle="<->", color=dim, lw=.9))
            ax.plot([p0[0], x], [p0[1], p0[1]], c=dim, lw=.4); ax.plot([p1[0], x], [p1[1], p1[1]], c=dim, lw=.4)
            ax.text(x + (2 if off > 0 else -2), (p0[1] + p1[1]) / 2, txt, va="center", ha="left" if off > 0 else "right",
                    fontsize=9, color=dim, rotation=90)

    if key == "K157":
        # view 1 (top, cutaway): X right, Y up
        ox, oy = 0, 0
        ax.add_patch(FancyBboxPatch((ox - L / 2 + 3, oy - Wd / 2 + 3), L - 6, Wd - 6, boxstyle="round,pad=3", fc="#f3f4f6", ec=ink, lw=1.4))
        ys = [-Wd / 2 + s["wrap"] + s["pcm_strip"] + r + i * 2 * r for i in range(4)]
        xr = s["cell_len"] / 2 + 0.6
        for sx in (-1, 1):
            for i, y in enumerate(ys):
                ax.add_patch(Rectangle((ox + sx * xr - s["cell_len"] / 2, oy + y - r), s["cell_len"], 2 * r, fc=cellc, ec="#7a8494", lw=.6))
                pol = "+" if (i % 2 == 0) == (sx > 0) else "-"
                ax.text(ox + sx * (xr + s["cell_len"] / 2 - 5), oy + y, pol, ha="center", va="center", fontsize=8, color="#555")
        ax.add_patch(Rectangle((ox - 60, oy - Wd / 2 + 0.8), 120, 2.6, fc=pcmc, ec=ink, lw=.6))
        ax.text(ox, oy - Wd / 2 + 2.3, "PCM 7 A + 7.3 A PTC (under wrap)", ha="center", va="center", fontsize=6.5, color="white")
        ex = L / 2 - 9
        for xx, c in ((ex - 1.6, "#d22"), (ex + 1.6, "#111")):
            ax.plot([ox + xx, ox + xx], [oy - Wd / 2, oy - Wd / 2 - 34], c=c, lw=2.2)
        ax.text(ox + ex + 5, oy - Wd / 2 - 30, "red +, black -\n18AWG, 152 mm (6 in)\nleave the PCM side\nat this corner (photo)", fontsize=7.5, va="top")
        dline((ox - L / 2, oy + Wd / 2), (ox + L / 2, oy + Wd / 2), "137", 9)
        dline((ox - L / 2, oy - Wd / 2), (ox - L / 2, oy + Wd / 2), "110", -9, horiz=False)
        ax.text(ox, oy + Wd / 2 + 24, "TOP (label face), shown cut open: 8 x 26650, two rows end to end, 4 across", ha="center", fontsize=9.5, weight="bold")
        # view 2 (end, below): Y right, Z up
        oy2 = -Wd / 2 - 70
        for i, y in enumerate(ys):
            ax.add_patch(Circle((y, oy2), r + s["wrap"], fc="#2a2c30", ec=ink, lw=.8))
            ax.add_patch(Circle((y, oy2), r - 1.2, fc="#3b3e44", ec="none"))
        ax.add_patch(Rectangle((-Wd / 2, oy2 - (r + .5 - 1.2)), Wd, 2 * (r + .5 - 1.2), fc="#2a2c30", ec="none", zorder=0))
        dline((-Wd / 2, oy2 - T / 2), (Wd / 2, oy2 - T / 2), "110", -10)
        dline((Wd / 2, oy2 - T / 2), (Wd / 2, oy2 + T / 2), "28", 8, horiz=False)
        ax.text(0, oy2 + T / 2 + 6, "END (110 x 28): four scallops, PCM strip at the left", ha="center", fontsize=9.5, weight="bold")
        # view 3 (side), right
        ox3 = L / 2 + 60
        ax.add_patch(FancyBboxPatch((ox3 - T / 2 + 2, -L / 2 + 2), T - 4, L - 4, boxstyle="round,pad=2", fc="#2a2c30", ec=ink, lw=1))
        dline((ox3 - T / 2, -L / 2), (ox3 + T / 2, -L / 2), "28", -10)
        dline((ox3 + T / 2, -L / 2), (ox3 + T / 2, L / 2), "137", 8, horiz=False)
        ax.text(ox3, L / 2 + 6, "SIDE", ha="center", fontsize=9.5, weight="bold")
        ax.set_xlim(-L / 2 - 25, ox3 + 40); ax.set_ylim(oy2 - 40, Wd / 2 + 32)
    else:
        # view 1 (top, cutaway): X right, Y up -- looking down the cell axes
        xs = [-L / 2 + s["wrap"] + r + i * 2 * r for i in range(6)]
        ys = [-(r + 0.9), r + 0.9]
        ax.add_patch(FancyBboxPatch((-L / 2 + 2, -Wd / 2 + 2), L - 4, Wd - 4, boxstyle="round,pad=2", fc="#f3f4f6", ec=ink, lw=1.4))
        grp = {(0, 0): "G1", (1, 0): "G2", (1, 1): "G3", (0, 1): "G4"}
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                g = grp[(i // 3, j)]
                ax.add_patch(Circle((x, y), r - .1, fc=cellc, ec="#4a68a0", lw=.7))
                up = g in ("G1", "G3")
                ax.text(x, y, "+" if up else "-", ha="center", va="center", fontsize=9, color="#28406e")
        for (i0, j), g in grp.items():
            ax.text(xs[i0 * 3 + 1], ys[j] + (r + 3.5 if j else -r - 6), g + " (3P)", ha="center", fontsize=7.5, color="#28406e")
        for xx, c in ((-3, "#d22"), (3, "#111")):
            ax.plot([-L / 2, -L / 2 - 30], [xx, xx], c=c, lw=2.2)
        ax.text(-L / 2 - 32, -14, "red +, black -\n18AWG, 152 mm (6 in)\nleave this end at its\ntop corner (photo)", fontsize=7.5, va="top", ha="left")
        dline((-L / 2, Wd / 2), (L / 2, Wd / 2), "110", 9)
        dline((L / 2, -Wd / 2), (L / 2, Wd / 2), "39", 8, horiz=False)
        ax.text(0, Wd / 2 + 24, "TOP (PCM face), cut open: 12 x 18650 upright, 6 x 2, groups G1..G4 in series", ha="center", fontsize=9.5, weight="bold")
        # view 2 (front, label face): X right, Z up
        oy2 = -Wd / 2 - 75
        ax.add_patch(FancyBboxPatch((-L / 2 + 2, oy2 - T / 2 + 2), L - 4, T - 4, boxstyle="round,pad=2", fc="#2a2c30", ec=ink, lw=1))
        ax.add_patch(Rectangle((-50, oy2 - 26), 46, 50, fc="white", ec="#999", lw=.5))
        ax.add_patch(Rectangle((0, oy2 - 26), 38, 50, fc="#f2e33a", ec="#999", lw=.5))
        ax.add_patch(Rectangle((-L / 2 + 0.4, oy2 + T / 2 - 6.4), 0, 0))
        ax.add_patch(Rectangle((-L / 2 - 1, oy2 - T / 2 + 6), 2, T - 12, fc="#3d7be0", ec="none"))
        for xx, c in ((-1.5, "#d22"), (1.5, "#111")):
            ax.plot([-L / 2 - 1 + xx * 0, -L / 2 - 4, -L / 2 - 4], [oy2 + T / 2 - 5 + xx, oy2 + T / 2 - 5 + xx, oy2 - T / 2 - 18], c=c, lw=2)
        dline((-L / 2, oy2 - T / 2), (L / 2, oy2 - T / 2), "110", -12)
        dline((L / 2, oy2 - T / 2), (L / 2, oy2 + T / 2), "71", 8, horiz=False)
        ax.text(0, oy2 + T / 2 + 6, "FRONT (label face, 110 x 71); blue cells show through the open sleeve end", ha="center", fontsize=9.5, weight="bold")
        # view 3 (end), right
        ox3 = L / 2 + 55
        ax.add_patch(FancyBboxPatch((ox3 - Wd / 2 + 2, oy2 - T / 2 + 2), Wd - 4, T - 4, boxstyle="round,pad=2", fc="#2a2c30", ec=ink, lw=1))
        ax.add_patch(FancyBboxPatch((ox3 - Wd / 2 + 6.5, oy2 - T / 2 + 8), Wd - 13, T - 16, boxstyle="round,pad=3", fc="#3d7be0", ec="none"))
        dline((ox3 - Wd / 2, oy2 - T / 2), (ox3 + Wd / 2, oy2 - T / 2), "39", -12)
        ax.text(ox3, oy2 + T / 2 + 6, "END", ha="center", fontsize=9.5, weight="bold")
        ax.set_xlim(-L / 2 - 45, ox3 + 35); ax.set_ylim(oy2 - T / 2 - 30, Wd / 2 + 32)
    # info panel
    ax2 = fig.add_axes([0.66, 0.06, 0.32, 0.86]); ax2.axis("off")
    lines = [(s["sku"], 15, "bold"), (f"BatterySpace product {s['product_id']}   |   {s['role']}", 9.5, "normal"), ("", 6, "normal"),
             (f"{s['v_nom']} V nominal  ({s['v_cut']:.0f}-{s['v_max']} V)", 10.5, "normal"),
             (f"{s['ah']} Ah   {s['wh']} Wh   {s['cells']}", 10.5, "normal"),
             (f"{s['size'][0]} x {s['size'][1]} x {s['size'][2]} mm   {s['mass_g']} g", 10.5, "normal"),
             (f"PCM: {s['pcm']}", 8.8, "normal"), (f"Charge: {s['charge']}", 8.8, "normal"), (f"Discharge: {s['discharge']}", 8.8, "normal"),
             (f"Leads: {s['lead']}", 8.8, "normal"), ("UN38.3 passed (page title)", 8.8, "normal"), ("", 6, "normal"),
             ("ORDER", 10.5, "bold"), (s["option"], 9, "normal"), (f"${s['price_usd'][0]:.2f}-{s['price_usd'][1]:.2f}, {s['lead_days']}", 9, "normal"),
             ("", 6, "normal"), ("Read from the photos / assumed", 10.5, "bold")] + [("- " + n, 8.2, "normal") for n in s["photo_notes"]]
    yy = 0.98
    import textwrap
    for txt, fs, wt in lines:
        for ln in (textwrap.wrap(txt, 58) or [""]):
            ax2.text(0, yy, ln, fontsize=fs, weight=wt, va="top", transform=ax2.transAxes, color="#1d1f22")
            yy -= fs * 0.0021 + 0.012
    fig.suptitle(f"{s['title']}   (mm; vendor envelope; internal layout per photos)", fontsize=10.5, x=0.03, ha="left")
    fig.savefig(path, dpi=100); plt.close(fig)


# ---------------- power schematic ----------------
def schematic(path):
    """one-line power schematic: every branch hangs from the + bus; all packs 4S LiFePO4 in parallel"""
    import matplotlib
    matplotlib.use("Agg")
    import schemdraw
    import schemdraw.elements as e
    schemdraw.config(fontsize=9.5, lw=1.3)
    d = schemdraw.Drawing(show=False)
    X = [0.0, 6.0, 12.0, 18.0, 24.0, 30.0]
    d.add(e.Line().at((X[0] - 1, 0)).to((X[-1] + 1, 0)).color("#c0392b"))
    d.add(e.Label().at(((X[0] + X[-1]) / 2, 0.55)).label("+BUS 12.8 V nominal (10-14.6 V): WAGO 221-415, inside A", color="#c0392b"))
    d.add(e.Line().at((X[0] - 1, -14.2)).to((X[-1] + 1, -14.2)))
    d.add(e.Label().at(((X[0] + X[-1]) / 2, -14.8)).label("-BUS (WAGO 221-415). Pack leads 18AWG; bus and Starlink feed 14AWG"))

    def drop(x, y0, y1):
        d.add(e.Line().at((x, y0)).to((x, y1)))

    def pack(x, y_top, name, cells, wh, pcm):
        d.add(e.Battery().at((x, y_top)).down(2.2).reverse())
        d.add(e.Label().at((x + 0.6, y_top - 0.15)).label("+", fontsize=11))
        d.add(e.Label().at((x + 0.55, y_top - 1.1)).label(f"{name}\n{cells}, {wh}\n{pcm}", halign="left", fontsize=8.5))

    # A battery
    x = X[0]; d.add(e.Dot().at((x, 0)))
    d.add(e.Fuse().at((x, 0)).down(2.2).label("F1 10 A\nmain", loc="bottom", ofst=0.3))
    drop(x, -2.2, -6.0)
    pack(x, -6.0, "A: CU-K157-V2", "4S2P 26650", "84.5 Wh", "PCM 7 A, PTC 7.3 A")
    drop(x, -8.2, -14.2); d.add(e.Dot().at((x, -14.2)))
    # B packs
    for x, side in ((X[1], "right"), (X[2], "left")):
        d.add(e.Dot().at((x, 0)))
        d.add(e.Fuse().at((x, 0)).down(2.2).label(f"F{2 if side == 'right' else 3} 10 A\nin A", loc="bottom", ofst=0.3))
        drop(x, -2.2, -3.0)
        d.add(e.Rect(corner1=(0, 0), corner2=((x + 1.0) - (x - 1.0), (-4.1) - (-3.0)), fill="#f4f6f9").theta(0).at((x - 1.0, -3.0)))
        d.add(e.Label().at((x, -3.55)).label("Powerpole\nPP15/45", fontsize=8))
        drop(x, -4.1, -4.6)
        d.add(e.Fuse().at((x, -4.6)).down(1.6).label("10 A\nin B", loc="bottom", ofst=0.3))
        drop(x, -6.2, -7.0)
        pack(x, -7.0, f"B {side}:\nLF-H1P6S4R2WRH-V1", "4S3P 18650", "57.6 Wh", "PCM 7 A, PTC 7 A")
        drop(x, -9.2, -14.2); d.add(e.Dot().at((x, -14.2)))
    # MPPT
    x = X[3]; d.add(e.Dot().at((x, 0)))
    d.add(e.Fuse().at((x, 0)).down(2.2).label("F4 7.5 A", loc="bottom", ofst=0.3))
    drop(x, -2.2, -3.6)
    d.add(e.Rect(corner1=(0, 0), corner2=((x - 1.5 + 3.0) - (x - 1.5), (-3.6 - 2.0) - (-3.6)), fill="#f4f6f9").theta(0).at((x - 1.5, -3.6)))
    d.add(e.Label().at((x, -4.6)).label("Genasun\nGV-5-MOD-LFP\n5 A MPPT, 4S LFP"))
    drop(x, -5.6, -7.2)
    d.add(e.Solar().at((x, -7.2)).down(2.0).label("PV panel\n18-27 V\n(M12 gland)", loc="bottom", ofst=0.3))
    drop(x, -9.2, -14.2); d.add(e.Dot().at((x, -14.2)))
    # boost -> Starlink
    x = X[4]; d.add(e.Dot().at((x, 0)))
    d.add(e.Fuse().at((x, 0)).down(2.2).label("F5 10 A", loc="bottom", ofst=0.3))
    drop(x, -2.2, -3.6)
    d.add(e.Rect(corner1=(0, 0), corner2=(3.9, -2.0), fill="#f4f6f9").theta(0).at((x - 1.95, -3.6)))
    d.add(e.Label().at((x, -4.6)).label("Boost 24 V 2.5 A\nMean Well RSDW60F-24\n(alt TRACO TEN 60-2415WIN)", fontsize=8.5))
    d.add(e.Line().at((x - 1.95, -4.6)).left(0.7))
    d.add(e.Switch().at((x - 2.65, -4.6)).down(1.6).label("Relay 3 Click\nrelay 1 (NO)\nto boost REM", loc="top", ofst=0.2))
    drop(x, -5.6, -7.2)
    d.add(e.Rect(corner1=(0, 0), corner2=((x - 1.6 + 3.2) - (x - 1.6), (-7.2 - 2.0) - (-7.2)), fill="#f4f6f9").theta(0).at((x - 1.6, -7.2)))
    d.add(e.Label().at((x, -8.2)).label("Starlink Mini\nDC in 12-48 V, 25-40 W\n(M12 gland in the well)", fontsize=8.5))
    drop(x, -9.2, -14.2); d.add(e.Dot().at((x, -14.2)))
    # Witty Pi -> Pi
    x = X[5]; d.add(e.Dot().at((x, 0)))
    d.add(e.Fuse().at((x, 0)).down(2.2).label("F6 5 A", loc="bottom", ofst=0.3))
    drop(x, -2.2, -3.6)
    d.add(e.Rect(corner1=(0, 0), corner2=((x - 1.5 + 3.0) - (x - 1.5), (-3.6 - 2.0) - (-3.6)), fill="#f4f6f9").theta(0).at((x - 1.5, -3.6)))
    d.add(e.Label().at((x, -4.6)).label("Witty Pi 5 HAT+\n6-30 V in, 5 V 5 A\nRTC, schedule"))
    drop(x, -5.6, -6.6)
    d.add(e.Rect(corner1=(0, 0), corner2=((x - 1.8 + 3.6) - (x - 1.8), (-6.6 - 3.6) - (-6.6)), fill="#f4f6f9").theta(0).at((x - 1.8, -6.6)))
    d.add(e.Label().at((x, -8.4)).label("Raspberry Pi 5 8 GB\nNVMe Base + 2 TB SSD\nI2C: BME688 (inside air)\nGPIO: Relay 3 Click\nRJ45: Starlink Ethernet\nUSB-C port: AudioMoth", fontsize=8.5))
    drop(x, -10.2, -14.2); d.add(e.Dot().at((x, -14.2)))
    d.add(e.Label().at((X[0] - 1, 2.0)).label("Dome rev14 power schematic: three 4S LiFePO4 packs in parallel on one bus; every branch fused at the bus; "
                                             "each B pack fused again at its own cells", halign="left", fontsize=11))
    d.save(str(path), dpi=105)


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    STEPDIR.mkdir(parents=True, exist_ok=True)
    out = {}
    for key, fn in (("K157", build_K157), ("LFH", build_LFH)):
        parts, env = fn()
        sol = [x for v in parts.values() for x in v]
        bad = [i for i, x in enumerate(sol) if not x.isValid()]
        bb = env.BoundingBox()
        out[key] = dict(envelope=[round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)], bodies=len(sol), invalid=len(bad))
        asm = cq.Assembly()
        for k, v in parts.items():
            for i, x in enumerate(v):
                asm.add(x, name=f"{k}_{i}")
        asm.save(str(STEPDIR / f"battery_{SPEC[key]['sku']}.step"))
        sheet(key, IMG / f"bat_{key}_sheet.png")
    schematic(IMG / "schematic_power.png")
    lay = json.loads(LAYOUT.read_text())
    lay["batteries"] = dict(spec=SPEC, order_notes=ORDER_NOTES, model_check=out)
    LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
