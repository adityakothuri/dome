"""Battery fit tests: the five views per variant, and the side-by-side comparison sheets.

Flat-shaded projections of the B-rep (each solid tessellated for drawing only, painter's order, one fixed light), drawn
with matplotlib. Not a photoreal render. Every view uses the same camera, limits, scale and light for every variant,
so the variants compare one to one. Neutral grey bodies, purple batteries (the accent), dark connectors.

  back       How much of the dish's back does it cover?     (from behind; dish outline, halfway line)
  side       How far does it stick out behind the dish?      (from +x; the dish's back face)
  top        Does A + 2B stay inside the dish width?         (from above the dish's top edge; 260 and 298.5 lines)
  exploded   How do the packs attach?                        (packs pulled back 130 mm along the slide axis)
  section    How do the battery, leads, fuse and connector fit in a pack?  (two cuts through the right pack)

Run after build.py and metrics.py: .venv/bin/python tests/battery_fit/common/views.py [variant ...]
Writes <variant>/views/<view>.png and tests/battery_fit/views/compare_<view>.png.
"""
import json
import math
import sys
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vfit as V  # noqa: E402

A, L = V.A, V.L
PURPLE, PURPLE_L, INK, GREY_T = "#6B2FA8", "#E6DAF3", "#222222", "#8A8A8A"
plt.rcParams.update({"font.family": "Helvetica", "font.size": 8.5})
C_PRINT, C_COVER, C_BATT, C_CONN, C_ELEC, C_LEAD_R, C_FOAM, C_DISH = (
    (0.80, 0.80, 0.82), (0.66, 0.66, 0.69), (0.48, 0.25, 0.75), (0.18, 0.18, 0.20), (0.55, 0.57, 0.60), (0.80, 0.15, 0.15), (0.40, 0.40, 0.42), (0.93, 0.93, 0.94))
DISH_C = None


# ---------------------------------------------------------------- cameras (dish frame): right, up; view dir = right x up
CAMS = {
    "back": (np.array([-1.0, 0, 0]), np.array([0, 1.0, 0])),         # from behind (-z): +x appears on the left
    "side": (np.array([0, 0, -1.0]), np.array([0, 1.0, 0])),         # from +x: depth grows to the right
    "top": (np.array([1.0, 0, 0]), np.array([0, 0, -1.0])),          # from above the top edge: depth grows upward
}
_v = np.array([0.62, -0.62, -0.48])                                  # toward the camera: right, behind the tail, cover side
_v /= np.linalg.norm(_v)
_uh = np.array([0.0, 0.0, -1.0])                                     # the cover (and the packs' floors) face up on screen
ISO_U = _uh - _uh.dot(_v) * _v
ISO_U /= np.linalg.norm(ISO_U)
ISO_R = np.cross(ISO_U, _v)
CAMS["iso"] = (ISO_R, ISO_U)
LIMITS = {"back": ((-240, 240), (-320, 160)), "side": ((-15, 275), (-320, 160)), "top": ((-240, 240), (-15, 275))}
LIGHT = np.array([-0.35, 0.55, 0.76])


def tess(shape, tol=0.4):
    vs, tris = shape.tessellate(tol, 0.4)
    P = np.array([v.toTuple() for v in vs])
    T = np.array(tris, dtype=int)
    return P, T


def project(items, cam, ax, background=(), lw=0.0):
    """items: list of (P, T, colour, cutmask). Painter's order along the view direction."""
    r, u = cam
    vdir = np.cross(r, u)                                  # points toward the camera
    polys, cols, depth = [], [], []
    lightc = LIGHT / np.linalg.norm(LIGHT)
    for P, T, col, edge in items:
        if len(T) == 0:
            continue
        tri = P[T]                                         # (n, 3, 3)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nn = np.linalg.norm(n, axis=1, keepdims=True)
        nn[nn == 0] = 1
        n = n / nn
        # light in camera space: fixed relative to the camera so every view is lit the same way
        lc = lightc[0] * r + lightc[1] * u + lightc[2] * vdir
        shade = 0.42 + 0.58 * np.abs(n @ lc)
        c = np.clip(np.outer(shade, np.array(col)), 0, 1)
        xy = np.stack([tri @ r, tri @ u], axis=-1)
        polys.extend(list(xy))
        cols.extend(list(c))
        depth.extend(list((tri @ vdir).mean(axis=1)))
    order = np.argsort(depth)
    pc = PolyCollection([polys[i] for i in order], facecolors=[cols[i] for i in order], edgecolors=[cols[i] for i in order], linewidths=0.15)
    ax.add_collection(pc)


def dish_items():
    global DISH_C
    if DISH_C is None:
        d = cq.importers.importStep(str(V.ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        P, T = tess(d, 1.0)
        DISH_C = (P, T, C_DISH, None)
    return DISH_C


def colour(n, grp):
    if grp == "battery":
        return C_BATT
    if grp in ("link", "port", "stand") or n.startswith("Powerpole"):
        return C_CONN
    if grp == "lead":
        return C_LEAD_R if n.endswith("+") else C_CONN
    if grp == "foam":
        return C_FOAM
    if grp == "printed":
        return (0.75, 0.62, 0.90)
    return C_ELEC


def load_variant(variant):
    V.load(variant)
    d = V.FIT / variant
    rec = json.loads((d / "build.json").read_text())
    P = {n: cq.importers.importStep(str(d / r["file"])).val() for n, r in rec["printed"].items()}
    BO = {n: (V.to_d(s), g) for n, (s, g, m, c) in V.bought().items() if g not in ("zone", "printed")}
    M_ = json.loads((d / "metrics.json").read_text())
    return P, BO, M_


def printed_colour(n):
    if "clip" in n:
        return (0.75, 0.62, 0.90)
    return C_COVER if n in ("a_cover", "stand_panel", "stand_bar") else C_PRINT


def items_of(P, BO, include_inside=False, offset=None):
    out = []
    for n, s in P.items():
        if n == "heat_plate" and not include_inside:
            continue
        sh = s if offset is None or not offset(n) else s.translate(cq.Vector(*offset(n)))
        Pp, T = tess(sh)
        out.append((Pp, T, printed_colour(n), None))
    if include_inside:
        for n, (s, g) in BO.items():
            sh = s if offset is None or not offset(n) else s.translate(cq.Vector(*offset(n)))
            Pp, T = tess(sh, 0.3)
            out.append((Pp, T, colour(n, g), None))
    return out


def frame(ax, lims, scale_label=True):
    ax.set_xlim(*lims[0])
    ax.set_ylim(*lims[1])
    ax.set_aspect("equal")
    ax.axis("off")
    if scale_label:                                       # 50 mm scale bar, same place on every sheet
        x0, y0 = lims[0][1] - 62, lims[1][1] - 14
        ax.plot([x0, x0 + 50], [y0, y0], color=INK, lw=1.2)
        ax.text(x0 + 25, y0 + 3, "50 mm", ha="center", va="bottom", fontsize=7, color=INK)


def draw(view, ax, data, variant):
    P, BO, M_ = data
    if view == "back":
        project([dish_items()], CAMS["back"], ax)
        project(items_of(P, BO), CAMS["back"], ax)
        # dish outline and the halfway line (screen x = -x)
        ax.plot([130, -130, -130, 130, 130], [-149.5, -149.5, 149.5, 149.5, -149.5], color=GREY_T, lw=0.8, ls="--")
        ax.axhline(0.0, color=PURPLE, lw=1.0, ls="-.")
        ax.text(-236, 2, "halfway (y 0)", color=PURPLE, fontsize=7, va="bottom", ha="left")
        r = M_["reach_up_dish_back"]
        ax.text(-236, 150, f"reaches {r['from_bottom_edge_mm']:.0f} mm up the back ({r['pct_of_dish_height_299']:.0f} % of 299)\n"
                f"hangs {r['overhang_below_bottom_edge_mm']:.0f} mm below the bottom edge", fontsize=7.5, color=INK, va="top")
        frame(ax, LIMITS["back"])
    elif view == "side":
        project([dish_items()], CAMS["side"], ax)
        project(items_of(P, BO), CAMS["side"], ax)
        ax.axvline(30.1, color=PURPLE, lw=1.0, ls="-.")                 # dish back face at z -30.1 -> screen x +30.1
        pz = M_["max_protrusion_behind_dish_back_mm"]
        ax.annotate("", xy=(30.1 + pz, -170), xytext=(30.1, -170), arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.2))
        ax.text(30.1 + pz / 2, -166, f"{pz:.0f} mm behind the dish", color=PURPLE, ha="center", va="bottom", fontsize=8, fontweight="bold")
        ax.text(31, 150, "dish back", color=PURPLE, fontsize=7, va="top")
        frame(ax, LIMITS["side"])
    elif view == "top":
        project(items_of(P, BO), CAMS["top"], ax)
        project([dish_items()], CAMS["top"], ax)
        for x, lab, ls in ((130.0, "dish 260", "--"), (149.25, "brief 298.5", ":")):
            for s in (1, -1):
                ax.axvline(s * x, color=PURPLE if x == 130.0 else GREY_T, lw=0.9, ls=ls)
            ax.text(x + 1, 268, lab, color=PURPLE if x == 130.0 else GREY_T, fontsize=7, va="top", rotation=90)
        w = M_["total_width_mm"]
        ok = M_["vs_dish_width"]["fits_real_dish"]
        ax.text(0, 268, f"A + 2B = {w:.0f} mm wide: {'inside' if ok else 'wider than'} the dish", ha="center", va="top",
                color=PURPLE if ok else INK, fontsize=8, fontweight="bold")
        frame(ax, LIMITS["top"])
    elif view == "exploded":
        def pull(n):
            moves = n.startswith(("R pack", "L pack", "b_side", "R_pack", "L_pack")) or n in ("Powerpole B R", "Powerpole B L")
            return (0.0, -130.0, 0.0) if moves else None
        outside = {n: v for n, v in BO.items() if v[1] in ("link", "port", "stand")}
        its = items_of(P, outside, include_inside=True, offset=pull)
        project(its, CAMS["iso"], ax)
        for s in (1, -1):
            x = s * (L.A_X + 30)
            p0 = np.array([x, -120.0 - 130, -9.5 - L.D / 2])
            p1 = np.array([x, -120.0 - 30, -9.5 - L.D / 2])
            r, u = CAMS["iso"]
            ax.annotate("", xy=(p1 @ r, p1 @ u), xytext=(p0 @ r, p0 @ u), arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.6))
        ax.text(0.02, 0.97, "packs slide on along +y (toward the dish's top edge) on the dovetail,\nPowerpole block into A's rear corner, one M4 screw",
                transform=ax.transAxes, fontsize=7.5, va="top", color=INK)
        frame(ax, ISO_LIMITS, scale_label=False)
    elif view == "section":
        draw_section(ax[0], ax[1], data)


def iso_limits():
    corners = np.array([[x, y, z] for x in (-235, 235) for y in (-450, 0) for z in (5, -270)])
    r, u = CAMS["iso"]
    return ((corners @ r).min() - 5, (corners @ r).max() + 5), ((corners @ u).min() - 5, (corners @ u).max() + 5)


ISO_LIMITS = iso_limits()


def cut(shape, keep_box):
    try:
        s = shape.intersect(keep_box)
        return s if s.Volume() > 1e-6 else None
    except Exception:  # noqa: BLE001
        return None


def draw_section(ax1, ax2, data):
    """Two cuts through the right pack: (1) along the slide, through the battery's centre, seen from outside (+x);
    (2) across the pack and A's rear corner at the Powerpole's height, seen from the dish side."""
    P, BO, M_ = data
    F = V.F
    b = V.zbounds(F["batt_R"]["body"])
    xc = (b[0] + b[1]) / 2
    pack_names = [n for n in P if n.startswith("b_side_r") or ("R_pack" in n)]
    bo_names = [n for n in BO if n.startswith("R pack") or n in ("Powerpole A R", "Powerpole B R")]
    keep = A.box(-400, xc, -400, 400, -600, 600)
    its = []
    for n in pack_names:
        s_ = cut(P[n], keep)
        if s_:
            its.append((*tess(s_, 0.3), C_PRINT, None))
    for n in bo_names:
        whole = any(k in n for k in ("barrel", "DC cable", "button"))   # v3: show the plug on the battery face uncut
        s_ = BO[n][0] if whole else cut(BO[n][0], keep)
        if s_:
            its.append((*tess(s_, 0.3), colour(n, BO[n][1]), None))
    project(its, CAMS["side"], ax1)
    ax1.set_xlim(5, 275)
    ax1.set_ylim(-315, 25)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.text(8, 22, f"A: cut along the slide at x {xc:.0f}, seen from outside.\n"
             "Dish side left, pack floor right, tail at the bottom.", fontsize=7, va="top", color=INK)
    ax1.plot([215, 265], [16, 16], color=INK, lw=1.2)
    ax1.text(240, 18, "50 mm", ha="center", va="bottom", fontsize=7, color=INK)
    h_pp = L.D - L.CONN["n"]
    z_pp = -9.5 - h_pp
    keep2 = A.box(40, 400, -400, 400, -600, z_pp)
    its2 = []
    for n in pack_names + ["a_shell", "a_cover"]:
        s_ = cut(P[n], keep2)
        if s_:
            its2.append((*tess(s_, 0.3), C_PRINT if n.startswith("b_") or "pack" in n else C_COVER, None))
    for n in bo_names + [k for k in BO if k.startswith("port:")]:
        s_ = cut(BO[n][0], keep2)
        if s_:
            its2.append((*tess(s_, 0.3), colour(n, BO[n][1]), None))
    project(its2, (np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ax2)
    ax2.set_xlim(40, 235)
    ax2.set_ylim(-315, 25)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.text(42, 22, f"B: cut at the Powerpole\nheight (u {L.CONN['n']:.1f}), from\nthe dish side. A's corner\nleft, the pack right.", fontsize=7, va="top", color=INK)


TITLES = {"back": "How much of the dish's back does it cover?", "side": "How far does it stick out behind the dish?",
          "top": "Does A + 2B stay inside the dish width?", "exploded": "How do the packs attach?",
          "section": "How do the battery, leads, fuse and connector fit in a pack?"}
FIGSIZE = {"back": (6.2, 6.2), "side": (5.2, 6.2), "top": (6.2, 5.2), "exploded": (6.4, 6.0), "section": (8.6, 4.6)}
SHORT = {"v0_rev10_brick": "v0  rev10 brick (BatterySpace 266)", "v1_r567_stick": "v1  R567 stick",
         "v2_k157_plate": "v2  K157 plate", "v3_talentcell_lf4011": "v3  TalentCell LF4011", "v4_k157_flush": "v4  K157 plate, flat against the dish in A", "v5_k157_one_layer": "v5  K157 plate, one layer"}


def main(variants):
    data = {}
    for v in variants:
        print("loading", v, flush=True)
        data[v] = load_variant(v)
        out = V.FIT / v / "views"
        out.mkdir(exist_ok=True)
        for view in TITLES:
            V.load(v)
            if view == "section":
                fig, ax = plt.subplots(1, 2, figsize=FIGSIZE[view], gridspec_kw=dict(width_ratios=[270, 135]))
            else:
                fig, ax = plt.subplots(figsize=FIGSIZE[view])
            draw(view, ax, data[v], v)
            fig.suptitle(f"{SHORT[v]}: {TITLES[view]}", x=0.02, ha="left", color=PURPLE, fontsize=10, fontweight="bold")
            fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.93)
            fig.savefig(out / f"{view}.png", dpi=150)
            plt.close(fig)
            print("  ", view, flush=True)
    if len(variants) == len(V.VARIANTS):
        cmp_dir = V.FIT / "views"
        cmp_dir.mkdir(exist_ok=True)
        for view in TITLES:
            w, h = FIGSIZE[view]
            if view == "section":
                fig, axs = plt.subplots(4, 2, figsize=(9.0, 15.0), gridspec_kw=dict(width_ratios=[270, 135]))
                for row, v in zip(axs, variants):
                    V.load(v)
                    draw(view, row, data[v], v)
                    row[0].set_title(SHORT[v], color=PURPLE, fontsize=9, fontweight="bold", loc="left")
            else:
                fig, axs = plt.subplots(1, 4, figsize=(w * 4 * 0.75, h * 0.8))
                for ax, v in zip(axs, variants):
                    V.load(v)
                    draw(view, ax, data[v], v)
                    ax.set_title(SHORT[v], color=PURPLE, fontsize=9, fontweight="bold", loc="left")
            fig.suptitle(f"{TITLES[view]}  (same camera and scale in every panel)", x=0.01, ha="left", color=INK, fontsize=11, fontweight="bold")
            fig.subplots_adjust(left=0.005, right=0.995, bottom=0.01, top=0.88, wspace=0.02)
            fig.savefig(cmp_dir / f"compare_{view}.png", dpi=130)
            plt.close(fig)
            print("compare", view, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or V.VARIANTS)
