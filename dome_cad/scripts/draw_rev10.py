"""Dome P1 rev10 drawings (reports/rev10/img/). Every drawing answers one question, written in its caption. CAD sections
and plan views from the rev10 STEPs and rev10/layout.json; the exploded view is a flat-shaded B-rep tessellation (VTK),
not a photoreal render. Purple marks what is new or changed in rev10.

  01_plan_interior      Where does every part go inside A, and how big is each one?
  02_section_adapter    How does A hold onto the dish, and where do the adapter and the shell meet?
  03_exploded           In what order do the parts go together?
  04_section_thermal    Where does the heat go?
  05_wiring             How is everything powered, and where do the wires run?
  06_overlay_rev9       What changed from rev9?

Run after build_rev10_cq.py and calc_rev10.py: .venv/bin/python scripts/draw_rev10.py [name ...]
"""
import json
import sys
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, PathPatch, Rectangle, Polygon  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev10_layout as R      # noqa: E402
import rev10_parts as RP      # noqa: E402
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ST10, IMG = ROOT / "step" / "rev10", ROOT / "reports" / "rev10" / "img"
PURPLE, PURPLE_L, INK, GREY, LGREY = "#6B2FA8", "#E6DAF3", "#222222", "#8A8A8A", "#D9D9D9"
NUM = json.loads((ROOT / "reports" / "rev10" / "calc_numbers.json").read_text())
plt.rcParams.update({"font.family": "Helvetica", "font.size": 9, "axes.edgecolor": GREY, "axes.labelcolor": INK,
                     "xtick.color": GREY, "ytick.color": GREY})

KIND_STYLE = {"install": dict(fc=PURPLE_L, ec=PURPLE, lw=1.2), "reserved": dict(fc="white", ec=PURPLE, lw=1.2, ls="--"),
              "connector": dict(fc="#F4EFFA", ec=PURPLE, lw=0.6, ls=":"), "wire": dict(fc="#FFF3D6", ec="#C8962E", lw=0.6),
              "printed_box": dict(fc="#EDEDED", ec=INK, lw=1.0)}
INHERIT = {"A brick", "Pi stack", "Pi plug room"}


def load(n):
    return cq.importers.importStep(str(ST10 / f"dome_p1r10_{n}.step")).val()


def caption(fig, q, txt):
    fig.text(0.01, 0.012, f"Question: {q}\n{txt}", fontsize=8.5, color=INK, va="bottom", ha="left", wrap=True)


def title(ax, t):
    ax.set_title(t, loc="left", color=PURPLE, fontsize=12, fontweight="bold")


def save(fig, name):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / f"{name}.png", dpi=170)
    plt.close(fig)
    print("wrote", IMG / f"{name}.png")


def outline_xy(off=0.0):
    pts = M.a_plan(off)
    return np.array(pts + [pts[0]])


# ---------------- sections ----------------
def section_loops(shape, axis, value):
    """Closed loops of the section of `shape` by the plane axis = value (dish frame), as 2D point arrays in the other two
    coordinates (x, z for axis 'y'; y, z for axis 'x')."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
    from OCP.gp import gp_Dir, gp_Pln, gp_Pnt
    from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
    from OCP.TopTools import TopTools_HSequenceOfShape
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_EDGE
    n = {"x": gp_Dir(1, 0, 0), "y": gp_Dir(0, 1, 0)}[axis]
    p = {"x": gp_Pnt(value, 0, 0), "y": gp_Pnt(0, value, 0)}[axis]
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(p, n))
    sec.Build()
    seq = TopTools_HSequenceOfShape()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    while ex.More():
        seq.Append(ex.Current())
        ex.Next()
    if seq.Length() == 0:
        return []
    wires = TopTools_HSequenceOfShape()
    ShapeAnalysis_FreeBounds.ConnectEdgesToWires_s(seq, 1e-3, False, wires)
    loops = []
    for i in range(1, wires.Length() + 1):
        w = cq.Wire(wires.Value(i))
        pts = []
        for e in w.Edges():
            m = max(4, int(e.Length() / 0.6))
            ps = [e.positionAt(t) for t in np.linspace(0, 1, m)]
            if pts and (ps[0] - pts[-1]).Length > (ps[-1] - pts[-1]).Length:
                ps = ps[::-1]
            pts += ps
        arr = np.array([(q.x, q.z) if axis == "y" else (q.y, q.z) for q in pts])
        if len(arr) > 2:
            loops.append(arr)
    return loops


def fill_loops(ax, loops, fc, ec, lw=0.8, alpha=1.0, z=2):
    if not loops:
        return
    from matplotlib.path import Path as P_

    def area(a):
        return 0.5 * np.sum(a[:-1, 0] * a[1:, 1] - a[1:, 0] * a[:-1, 1])
    verts, codes = [], []
    for i, lp in enumerate(loops):
        depth = sum(1 for j, o in enumerate(loops) if j != i and P_(o).contains_point(lp[0]))
        a = area(np.vstack([lp, lp[:1]]))
        if (depth % 2 == 0) != (a > 0):
            lp = lp[::-1]
        verts += list(lp) + [lp[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(lp) - 1) + [MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z))


# =====================================================================================================
def plan_interior():
    fig, axs = plt.subplots(1, 2, figsize=(16, 11.5))
    layers = [("Cover side: what sits on the cover and the plate (u 3 to about 25)", lambda z: z[6] <= 42 and z[4] == "u"),
              ("Dish side: what hangs from the top floor (and tall zones)", lambda z: z[4] == "t" or z[6] > 42)]
    for ax, (lab, keep) in zip(axs, layers):
        o = outline_xy()
        ax.plot(o[:, 0], o[:, 1], color=INK, lw=1.5)
        i = outline_xy(-L.WALL)
        ax.plot(i[:, 0], i[:, 1], color=GREY, lw=0.8, ls="--")
        if "Cover" in lab:
            pl = R.J["plate"]
            ax.add_patch(Rectangle((pl["x"][0], pl["y"][0]), pl["x"][1] - pl["x"][0], pl["y"][1] - pl["y"][0], fc="#C9CDD3", ec=PURPLE, lw=1.4, zorder=1))
            ax.text(pl["x"][1] - 2, pl["y"][0] + 2, f"aluminium heat plate {pl['x'][1] - pl['x'][0]:.0f} x {pl['y'][1] - pl['y'][0]:.0f} x 3", ha="right", va="bottom", fontsize=7.5, color=PURPLE)
            v = R.SENSOR_VENT
            ax.add_patch(plt.Circle((v["x"], v["y"]), v["hole_r"], fc="white", ec=PURPLE, lw=1.2, zorder=6))
        for n, zz in R.ZONES.items():
            z = zz["zone"]
            if not keep(z):
                continue
            kind = zz["kind"]
            st = dict(KIND_STYLE.get(kind, KIND_STYLE["install"]))
            if n in INHERIT:
                st.update(ec=GREY, fc="#F2F2F2")
            ax.add_patch(Rectangle((z[0], z[2]), z[1] - z[0], z[3] - z[2], zorder=3 if kind != "wire" else 2, **st))
            if kind != "wire":
                d0, d1 = (z[5], z[6])
                tag = f"{n}\n{z[1] - z[0]:.0f} x {z[3] - z[2]:.0f} x {d1 - d0:.0f}" + (f"  (u {d0:.0f}-{d1:.0f})" if z[4] == "u" else f"  (h {d0:.0f}-{d1:.0f})")
                ax.text((z[0] + z[1]) / 2, (z[2] + z[3]) / 2, tag, ha="center", va="center", fontsize=6.6, color=INK, zorder=7,
                        bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
        for pt in L.PORTS:
            ax.add_patch(Rectangle((pt["x"] - pt["nut_r"], L.Y_TAIL + L.WALL), 2 * pt["nut_r"], pt["body_len"], fc="#555555", ec="none", alpha=0.8, zorder=4))
        ax.text(0, L.Y_TAIL - 6, "rear face: vent, PV gland, RP-SMA, switch, AudioMoth USB-C (rev9, u 33)", ha="center", va="top", fontsize=7, color=GREY)
        ax.set_aspect("equal")
        ax.set_xlim(-82, 82)
        ax.set_ylim(L.Y_TAIL - 14, 4)
        ax.set_xlabel("x across the dish, mm")
        ax.set_ylabel("y toward the dish's top edge, mm")
        ax.grid(color="#EEEEEE", lw=0.5)
        title(ax, lab)
    fig.suptitle("Dome A rev10: interior plan, seen from the cover side (cover off)", x=0.01, ha="left", fontsize=14, fontweight="bold", color=INK)
    caption(fig, "Where does every part go inside A, and how big is each one?",
            "Boxes are layout.json zones: filled purple = installed now, dashed purple = reserved (GV-5 MPPT, WiFi dongle), dotted = connector / plug room, "
            "amber = wiring lane, grey = unchanged from rev9. Sizes are x by y by depth, with the depth range in u (up from the cover's outer face) or h (down from the dish side).")
    fig.subplots_adjust(left=0.05, right=0.99, top=0.93, bottom=0.08, wspace=0.12)
    save(fig, "01_plan_interior")


# =====================================================================================================
def section_adapter():
    yv = -43.17
    P = {n: load(n) for n in ("a_shell", "a_cover", "adapter", "stand_bar", "b_side_r", "b_side_l", "b_side_r_lid", "b_side_l_lid", "sensor_box")}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
    fig, ax = plt.subplots(figsize=(15, 7.6))
    fill_loops(ax, section_loops(dish, "y", yv), "#E4E6EA", GREY, 0.6)
    style = {"adapter": (PURPLE_L, PURPLE), "a_shell": ("#B9BCC2", INK), "a_cover": ("#B9BCC2", INK), "stand_bar": ("#9EA2A9", INK),
             "b_side_r": ("#A9B8C9", INK), "b_side_l": ("#A9B8C9", INK), "b_side_r_lid": ("#C3D0DE", INK), "b_side_l_lid": ("#C3D0DE", INK), "sensor_box": (PURPLE_L, PURPLE)}
    for n, s in P.items():
        fc, ec = style[n]
        fill_loops(ax, section_loops(s, "y", yv), fc, ec, 0.8, z=3)
    BO = RP.bought()
    for n in ("brick_R", "brick_L"):
        fill_loops(ax, section_loops(BO[n][0], "y", yv), "#BFD3F2", "#2E5FA8", 0.6, z=2)
    for n in ("bus + fuses", "Starlink DC lead + glands"):
        s = RP.zones()[n][0]
        fill_loops(ax, section_loops(s, "y", yv), "#FFFFFF", PURPLE, 0.8, alpha=0.6, z=2)
    notes = [((-36, -13.6), (-140, 4), "v41 latch arm + tooth in the dish's upper divot\n(clicks in; the release key lifts it)"),
             ((-63, -21), (-140, -14), "flank rail under the dish's lip (holds A against the dish)"),
             ((10, -8), (40, 4), "adapter: 3 mm, its own part, 6 x M3 into the shell's sealed floor"),
             ((20, -97), (40, -106), "cover + hinge bar (sensor vent hole is at y -27, not in this cut)"),
             ((105, -60), (80, -106), "side pack: brick upright, dovetail into A's wall"),
             ((-20, -60), (-30, -75), "bus + fuses (rev10 zone)")]
    for anchor, tp, t in notes:
        ax.annotate(t, anchor, xytext=tp, fontsize=8, color=INK, arrowprops=dict(arrowstyle="-", color=PURPLE, lw=0.8),
                    bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.5), zorder=9)
    ax.set_aspect("equal")
    ax.set_xlim(-145, 145)
    ax.set_ylim(-112, 12)
    ax.set_xlabel("x across the dish, mm")
    ax.set_ylabel("z (sky face up), mm")
    ax.grid(color="#EEEEEE", lw=0.5)
    title(ax, f"Section at y = {yv} (through the latch divots), looking toward the dish's top edge")
    caption(fig, "How does A hold onto the dish, and where do the adapter and the shell meet?",
            "Real B-rep section of the rev10 STEPs and Starlink's own STEP. Purple: the adapter, which is a separate replaceable part "
            "(step/rev10/dome_p1r10_adapter.step), screwed to the shell's sealed floor. Unchanged from rev9 (the audit proves the shell and adapter are identical).")
    fig.subplots_adjust(left=0.06, right=0.99, top=0.92, bottom=0.16)
    save(fig, "02_section_adapter")


# =====================================================================================================
def exploded():
    import render_p1_views as RV
    RV.IMG = IMG
    v = RV.View(1600, 2100)
    PRINTED, PACK, LID, METAL, DISHC = RV.PRINTED, RV.PACK, RV.LID, RV.METAL, RV.DISH
    pur = (0.48, 0.27, 0.72)
    v.add(RV.dish(), DISHC, tol=0.4)
    v.label("Starlink Mini (bought)", (60, 100, 5), "R")
    parts = [("adapter", PRINTED, (0, 0, -60), "Dish adapter (own part, unchanged)", "L"),
             ("well_cover", PRINTED, (0, 0, -95), "Well cover, Starlink DC gland", "R"),
             ("a_shell", PRINTED, (0, 0, -150), "A shell (unchanged)", "L"),
             ("heat_plate", METAL, (0, 0, -330), "Heat plate 124 x 72 x 3 (rev10: wider)", "L"),
             ("sensor_box", pur, (0, 0, -330), "Sensor box (NEW), bonded on the cover", "R"),
             ("a_cover", PRINTED, (0, 0, -390), "A cover (rev10: wider window, sensor vent hole)", "L"),
             ("stand_bar", (0.45, 0.4, 0.55), (0, 30, -450), "Hinge bar (rev10: vent clearance hole)", "R"),
             ("stand_panel", RV.STAND_P, (0, -20, -520), "Back panel (kickstand)", "L"),
             ("b_side_r", PACK, (170, -80, -170), "Side pack R", "L"), ("b_side_r_lid", LID, (170, -80, -100), "", None),
             ("b_side_l", PACK, (-170, -80, -170), "Side pack L", "R"), ("b_side_l_lid", LID, (-170, -80, -100), "", None)]
    for n, c, off, lab, side in parts:
        s = v.add(RV.mv(load(n), *off), c)
        if lab:
            bb = s.BoundingBox()
            v.label(lab, (bb.center.x, bb.center.y, bb.center.z), side)
    BO = RP.bought()
    inside_off = (0, 0, -240)
    for n, (s, g, col) in BO.items():
        if n.startswith("port") or n.startswith("friction") or n.startswith("powerpole_b") or n in ("brick_R", "brick_L"):
            continue
        off = (0, 0, -275) if n in ("boost RSDW60F-24", "boost thermal pad", "GV-5-MOD (reserved)", "Relay 3 Click", "bus + fuses", "BME688 breakout") else inside_off
        v.add(RV.mv(s, *off), col, opacity=0.95)
    for n, lab, side in (("brick_A", "A's brick 140 x 56 x 65 (rev9 place)", "R"), ("pi_stack", "Pi 5 + NVMe Base + Witty Pi stack", "R"),
                         ("boost RSDW60F-24", "Boost 12 to 24 V on the plate (NEW)", "L"), ("Relay 3 Click", "Relay 3 Click, tail bay (NEW)", "R"),
                         ("bus + fuses", "Bus + fuses in the tip (NEW)", "L"), ("GV-5-MOD (reserved)", "GV-5 MPPT reserve (after TEDx)", "R")):
        bb = BO[n][0].BoundingBox()
        off = (0, 0, -275) if n not in ("brick_A", "pi_stack") else inside_off
        v.label(lab, (bb.center.x + off[0], bb.center.y + off[1], bb.center.z + off[2]), side)
    v.camera((0, -70, -240), (0.45, -1.0, -0.35), up=(0, 0, -1), zoom=1.0)
    v.save("03_exploded_raw", margin=640)
    from PIL import Image, ImageDraw
    img = Image.open(IMG / "03_exploded_raw.png")
    W, H = img.size
    out = Image.new("RGB", (W, H + 230), "white")
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    f1, f2 = RV.font_of(46), RV.font_of(30)
    d.text((30, H + 20), "Exploded along the fitting axis (the dish normal); packs slide on from behind", fill=(107, 47, 168), font=f1)
    d.text((30, H + 90), "Question: in what order do the parts go together?", fill=(34, 34, 34), font=f2)
    d.text((30, H + 135), "Bottom to top = fitting order: adapter onto the dish, then A (brick, Pi stack, ports), then the cover kit (plate, boost, relay, bus, sensor box),", fill=(34, 34, 34), font=f2)
    d.text((30, H + 175), "cover screws, hinge bar and panel. Flat-shaded B-rep from the rev10 STEPs, not a photoreal render. Purple-labelled parts are new in rev10.", fill=(34, 34, 34), font=f2)
    out.save(IMG / "03_exploded.png")
    (IMG / "03_exploded_raw.png").unlink()
    print("wrote", IMG / "03_exploded.png")


# =====================================================================================================
def section_thermal():
    xv = -40.0
    P = {n: load(n) for n in ("a_shell", "a_cover", "adapter", "heat_plate", "stand_bar", "well_cover")}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
    BO = RP.bought()
    Z = RP.zones()
    fig, ax = plt.subplots(figsize=(15, 7.8))
    fill_loops(ax, section_loops(dish.mirror("YZ"), "x", -xv), "#E4E6EA", GREY, 0.6)
    for n, s in P.items():
        fc, ec = ("#C9CDD3", PURPLE) if n == "heat_plate" else ("#B9BCC2", INK)
        fill_loops(ax, section_loops(s, "x", xv), fc, ec, 0.8, z=3)
    cols = {"brick_A": ("#BFD3F2", "#2E5FA8"), "pi_stack": ("#CDEBD3", "#2E8B47"), "boost RSDW60F-24": (PURPLE_L, PURPLE), "boost thermal pad": ("#444444", "#444444")}
    for n, (fc, ec) in cols.items():
        fill_loops(ax, section_loops(BO[n][0], "x", xv), fc, ec, 1.0, z=4)
    for n in ("bus + fuses", "Starlink DC lead + glands", "GV-5-MOD MPPT (reserved)", "relay (Starlink on/off)"):
        fill_loops(ax, section_loops(Z[n][0], "x", xv), "white", PURPLE, 0.8, alpha=0.5, z=2)
    tc = {c["case"]: c for c in NUM["thermal_cases"]["value"]}
    tedx = tc["TEDx: 22 C room, Pi typical, Starlink on"]
    fld = tc["Field: 35 C shade, Pi typical, Starlink on"]

    def arrow(p0, p1, t, col=PURPLE):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=14, color=col, lw=1.6, zorder=8))
        ax.text(p1[0], p1[1] - 3, t, fontsize=7.8, color=col, ha="center", va="top", zorder=9, bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.5))
    zc = lambda h: -9.5 - h  # noqa: E731
    arrow((-85, zc(55)), (-85, zc(110)), "boost heat: case -> 0.5 mm pad -> plate -> outside air\n(about 3.6 W while Starlink runs)")
    arrow((-160, zc(30)), (-160, zc(105)), "Pi heat: SoC -> heatsink -> inside air -> walls -> outside")
    arrow((-160, zc(30)), (-200, zc(30)), "", col=GREY)
    arrow((-60, zc(-15)), (-60, zc(4)), "dish back (warm) -> top floor", col="#B5533C")
    ax.text(-188, zc(-30), f"Steady state, CAD areas + layout.json coefficients:\nTEDx 22 C, Pi typical, Starlink on: inside air {tedx['Ti']} C, plate {tedx['Tp']} C, SoC {tedx['soc_low_profile']} C\n"
            f"Field 35 C shade, panel folded: inside air {fld['Ti']} C, plate {fld['Tp']} C, SoC {fld['soc_low_profile']} C (brick above its 45 C charge limit)",
            fontsize=8.2, color=INK, va="top", bbox=dict(fc=PURPLE_L, ec=PURPLE, pad=4))
    ax.set_aspect("equal")
    ax.set_xlim(-205, 10)
    ax.set_ylim(-140, 25)
    ax.set_xlabel("y toward the dish's top edge, mm")
    ax.set_ylabel("z (sky face up), mm")
    ax.grid(color="#EEEEEE", lw=0.5)
    title(ax, f"Section at x = {xv:.0f} (through the boost, the brick and the Pi stack), looking from -x")
    caption(fig, "Where does the heat go?",
            "Real B-rep section. The boost (purple, on the plate) dumps its heat straight through the aluminium plate to the outside; "
            "the Pi's heat has to cross the inside air first, which is the weak link. Numbers from scripts/calc_rev10.py (hand model, not a simulation).")
    fig.subplots_adjust(left=0.06, right=0.99, top=0.92, bottom=0.14)
    save(fig, "04_section_thermal")


# =====================================================================================================
def wiring():
    fig = plt.figure(figsize=(17, 10.5))
    ax = fig.add_axes([0.01, 0.16, 0.5, 0.77])
    ax.set_xlim(0, 100)
    ax.set_ylim(4, 100)
    ax.axis("off")
    title(ax, "Power path (block diagram)")
    C1, C2, C3, BW, BH = 3, 38, 72, 24, 9
    boxes = {"pi": (C3, 92, "Pi 5 + NVMe + AudioMoth\n+ WiFi dongle (5 V)"), "witty": (C3, 76, "Witty Pi 5 HAT+\n6-30 V in, 5 V 5 A out"),
             "brick": (C1, 76, "A brick 12.8 V\n84 Wh (PCM 16 A)"), "ppL": (C1, 56, "Powerpole L\n-> B pack L (84 Wh)"), "bus": (C2, 56, "+ / - bus\n2 + 2 WAGO 221-415"),
             "boost": (C3, 56, "Boost RSDW60F-24\n12 -> 24 V, 60 W"), "ppR": (C1, 36, "Powerpole R\n-> B pack R (84 Wh)"), "star": (C3, 36, "Starlink Mini\n24 V, 25-40 W avg"),
             "pv": (C1, 14, "PV gland\n65 W panel, Voc <= 22 V"), "gv5": (C2, 14, "GV-5-MOD MPPT\n(after TEDx)"), "relay": (C3, 14, "Relay 3 Click\n(NC contact used)")}
    for k, (x, y, t) in boxes.items():
        new_ = k in ("boost", "relay", "bus", "gv5")
        ax.add_patch(Rectangle((x, y - BH / 2), BW, BH, fc=PURPLE_L if new_ else "#F2F2F2", ec=PURPLE if new_ else INK, lw=1.1, ls="--" if k in ("gv5", "pv") else "-"))
        ax.text(x + BW / 2, y, t, ha="center", va="center", fontsize=8)

    def arr(a, b, t="", col=INK, ls="-", off=(0, 1.3)):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=col, lw=1.3, ls=ls))
        if t:
            ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], t, fontsize=7.2, color=col, ha="center", bbox=dict(fc="white", ec="none", pad=0.4))
    E = lambda k: (boxes[k][0] + BW, boxes[k][1])  # noqa: E731
    W_ = lambda k: (boxes[k][0], boxes[k][1])  # noqa: E731
    Nn = lambda k: (boxes[k][0] + BW / 2, boxes[k][1] + BH / 2)  # noqa: E731
    S = lambda k: (boxes[k][0] + BW / 2, boxes[k][1] - BH / 2)  # noqa: E731
    arr((C1 + BW / 2, 76 - BH / 2), (C2 + 4, 56 + BH / 2), "main fuse 10 A\n18 AWG brick lead", off=(-2, 2))
    arr(W_("bus"), E("ppL"), "10 A, 14 AWG")
    arr((C2 + 4, 56 - BH / 2), (C1 + BW / 2, 36 + BH / 2), "10 A, 14 AWG", off=(-2, -1))
    arr((C2 + BW - 4, 56 + BH / 2), W_("witty"), "5 A, 18 AWG", off=(-2, 1))
    arr(Nn("witty"), S("pi"))
    arr(E("bus"), W_("boost"), "10 A, 16 AWG")
    arr(S("boost"), Nn("star"), "24 V, 18 AWG\n(converter limits current)", off=(10, -1))
    ax.plot([C3, C3 - 4, C3 - 4], [14, 14, 53], color=PURPLE, lw=1.3)
    ax.annotate("", xy=(C3, 53), xytext=(C3 - 4, 53), arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.3))
    ax.text(C3 - 5, 30, "remote pin: NC contact holds R.C\nto -Vin = Starlink OFF\nuntil the coil is energised", fontsize=7.2, color=PURPLE, ha="right", va="center")
    ax.plot([C3 + BW, C3 + BW + 3, C3 + BW + 3, C3 + BW], [92, 92, 14, 14], color=GREY, lw=1.2)
    ax.annotate("", xy=E("relay"), xytext=(C3 + BW + 3, 14), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
    ax.text(C3 + BW + 3.6, 50, "GPIO + 5 V\njumpers", fontsize=7.2, color=GREY, rotation=90, va="center")
    arr(E("pv"), W_("gv5"), "7.5 A, 16 AWG", ls="--")
    arr(Nn("gv5"), S("bus"), "battery 7.5 A, 16 AWG (later)", ls="--", off=(10, 0))
    ax.text(1, 5, "All - leads return to the - bus. Each fuse sits in its lead within 150 mm of the bus (inline mini-blade holders).", fontsize=7.5, color=GREY)
    # physical route
    ax2 = fig.add_axes([0.53, 0.16, 0.46, 0.77])
    o = outline_xy()
    ax2.plot(o[:, 0], o[:, 1], color=INK, lw=1.4)
    for n, zz in R.ZONES.items():
        z = zz["zone"]
        if zz["kind"] == "wire":
            ax2.add_patch(Rectangle((z[0], z[2]), z[1] - z[0], z[3] - z[2], fc="#FFE3A8", ec="#C8962E", lw=0.7, zorder=2))
            ax2.text((z[0] + z[1]) / 2, (z[2] + z[3]) / 2, n, fontsize=6.3, ha="center", va="center", rotation=90 if (z[3] - z[2]) > 3 * (z[1] - z[0]) else 0, zorder=5)
        elif n in ("bus + fuses", "boost 12 to 24 V", "relay (Starlink on/off)", "Pi stack", "A brick", "GV-5-MOD MPPT (reserved)", "sensor box (printed)", "Starlink DC lead + glands"):
            ax2.add_patch(Rectangle((z[0], z[2]), z[1] - z[0], z[3] - z[2], fc="none", ec=PURPLE if n not in INHERIT else GREY, lw=1.0, ls="-" if n != "GV-5-MOD MPPT (reserved)" else "--", zorder=3))
            ax2.text(z[0] + 1, z[3] - 1, n, fontsize=6.6, va="top", color=PURPLE if n not in INHERIT else GREY, zorder=5)
    routes = {"brick -> main fuse -> bus": [(-72, -95), (-66, -95), (-66, -56), (-30, -50)],
              "bus -> Powerpole L": [(-30, -50), (-66, -56), (-66, -125), (-58, -135), (-58, -170)],
              "bus -> Powerpole R": [(-20, -50), (66, -56), (66, -125), (59, -135), (59, -170)],
              "bus -> Witty Pi": [(-25, -52), (-64, -57), (-64, -126), (-57, -133), (-40, -150)],
              "boost out -> Starlink": [(-45, -113), (-59, -113), (-59, -57), (-13, -50), (-13, -22)],
              "relay -> boost remote": [(-20, -147), (-30, -131), (-66, -128), (-66, -60), (-45, -60)],
              "Qwiic sensor -> Pi": [(36, -20), (60, -56), (66, -125), (60, -135), (30, -150)]}
    cmap = plt.get_cmap("tab10")
    for i, (n, pts) in enumerate(routes.items()):
        a = np.array(pts)
        ax2.plot(a[:, 0], a[:, 1], color=cmap(i), lw=2.0, zorder=6, label=n)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=4, fontsize=7.2, frameon=False)
    ax2.set_aspect("equal")
    ax2.set_xlim(-82, 82)
    ax2.set_ylim(L.Y_TAIL - 4, 4)
    ax2.grid(color="#EEEEEE", lw=0.5)
    title(ax2, "Physical routes inside A (plan, cover side)")
    caption(fig, "How is everything powered, and where do the wires run?",
            "Left: every circuit with its fuse and wire size (calc_rev10: worst drop 0.09 V, 0.7 %). Right: the reserved wiring lanes (amber) in layout.json and "
            "the route each lead takes. Leads to the cover kit carry a 120 mm service loop so the cover can lie open beside A.")
    save(fig, "05_wiring")


# =====================================================================================================
def overlay():
    fig, ax = plt.subplots(figsize=(10.5, 12))
    o = outline_xy()
    ax.plot(o[:, 0], o[:, 1], color=INK, lw=1.4)
    for n, z in R.REV9_ZONES.items():
        ax.add_patch(Rectangle((z[0], z[2]), z[1] - z[0], z[3] - z[2], fc="none", ec=GREY, lw=1.0, ls="--", zorder=2))
        if n in ("PCB + 14 mm parts", "B-bus fuse block (2 x 10 A)", "inline 15 A battery fuse", "sensor breakout (BME688 + SHTC3)", "front plug room (J401, J504, J501, J502)", "J101 plug room (battery A + B-bus)"):
            ax.text(z[0] + 1, z[2] + 1, "rev9: " + n, fontsize=6.4, color=GREY, va="bottom")
    p9 = R.REV9_PLATE
    ax.add_patch(Rectangle((p9["x"][0], p9["y"][0]), p9["x"][1] - p9["x"][0], p9["y"][1] - p9["y"][0], fc="none", ec=GREY, lw=1.6, ls=":"))
    for n, zz in R.ZONES.items():
        z = zz["zone"]
        if n in INHERIT or zz["kind"] == "wire":
            continue
        ax.add_patch(Rectangle((z[0], z[2]), z[1] - z[0], z[3] - z[2], fc=PURPLE_L, ec=PURPLE, lw=1.2, alpha=0.6, zorder=3))
        ax.text(z[0] + 1, z[3] - 1, n, fontsize=6.6, color=PURPLE, va="top", zorder=5)
    p = R.J["plate"]
    ax.add_patch(Rectangle((p["x"][0], p["y"][0]), p["x"][1] - p["x"][0], p["y"][1] - p["y"][0], fc="none", ec=PURPLE, lw=1.8))
    ax.text(p["x"][0], p["y"][0] - 2, "plate: rev9 100 x 72 (grey dotted) -> rev10 124 x 72 (purple)", fontsize=7.5, color=PURPLE, va="top")
    v = R.SENSOR_VENT
    ax.add_patch(plt.Circle((v["x"], v["y"]), v["bar_hole_r"], fc="none", ec=PURPLE, lw=1.2))
    ax.text(v["x"] + 12, v["y"] + 6, "NEW sensor vent\nthrough cover + bar", fontsize=7, color=PURPLE)
    ax.set_aspect("equal")
    ax.set_xlim(-82, 82)
    ax.set_ylim(L.Y_TAIL - 4, 4)
    ax.grid(color="#EEEEEE", lw=0.5)
    title(ax, "rev9 (grey, dashed) vs rev10 (purple), plan from the cover side")
    caption(fig, "What changed from rev9?",
            "Gone: the custom PCB and its plug rooms, the 2-way B fuse block, the board's sensor breakout. New: boost + GV-5 reserve on a wider plate, relay in the tail bay, bus + fuses and a vented sensor box in the tip. "
            "Unchanged: brick, Pi stack, shell, adapter, packs, Powerpoles, ports.")
    fig.subplots_adjust(left=0.08, right=0.98, top=0.94, bottom=0.1)
    save(fig, "06_overlay_rev9")


VIEWS = {"plan": plan_interior, "adapter": section_adapter, "exploded": exploded, "thermal": section_thermal, "wiring": wiring, "overlay": overlay}

if __name__ == "__main__":
    for k in (sys.argv[1:] or VIEWS):
        VIEWS[k]()
