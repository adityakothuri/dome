"""rev14 concept "slab": one flat back plane over the lower half of the Starlink Mini.

A is a rounded rectangle (Pi stack in the recess tip, relay / fuses / WAGO beside it over the
dish's sloped back) and a body below it holding the K157 plate flat in the
recess. Two B modules (one LF-H1P6S4R2WRH each, lying flat) fill the lower corners, flush with A's
back plane, so the whole kit reads as one rectangle.

Concept massing only: solid bodies with the underside cut to the official dish STEP, no shells,
rails, bosses or ports. Writes the "concept_slab" block of rev14/layout.json and shaded VTK views
plus to-scale drawings to reports/rev14/img/slab_*.png.

Run: .venv/bin/python scripts/concept_slab_rev14.py
"""
import json
from pathlib import Path

import numpy as np
import cadquery as cq
import vtk

ROOT = Path(__file__).resolve().parent.parent
LAYOUT = ROOT / "rev14" / "layout.json"
IMG = ROOT / "reports" / "rev14" / "img"

BAT_A = dict(L=137.0, W=110.0, T=28.0, mass_g=751, wh=84.5, part="BatterySpace CU-K157-V2 (26650 4S2P flat)")
MOD = dict(L=110.0, W=71.0, T=39.0, mass_g=500, wh=57.6, part="BatterySpace LF-H1P6S4R2WRH (18650 4S3P)")
PI = dict(X=85.0, Y=56.0, H=47.0)
ADAPTER_T, FLOOR_T, LID_T, WALL, CL = 3.0, 2.0, 2.5, 2.0, 0.5
M_WALL, M_CL, SEAM = 1.6, 0.3, 0.6
R_PLAN, R_TOP = 14.0, 5.0


def layout(dish):
    y_latch = dish["latch_y"]
    st = dish["stations"]
    p = np.polyfit([s["y"] for s in st], [s["half_width_from_behind"] for s in st], 1)
    V = lambda y: float(np.polyval(p, y))
    slope = lambda x: 0.265 * (130 - x)                      # side-face height (measured fit)
    f0 = ADAPTER_T + FLOOR_T
    pi = dict(x=[-PI["X"] / 2, PI["X"] / 2], y=[y_latch - 4.2 - PI["Y"], y_latch - 4.2], f=[f0, f0 + PI["H"]])
    band_y = [pi["y"][0] - CL - 1.0, y_latch]                # band ends just below the Pi
    bat = dict(x=[-BAT_A["L"] / 2, BAT_A["L"] / 2], y=[band_y[0] - 1.5 - BAT_A["W"], band_y[0] - 1.5],
               f=[f0, f0 + BAT_A["T"]])
    assert V(bat["y"][1]) >= BAT_A["L"] / 2 + CL, "K157 top corners would sit on the slope"
    a_bot = min(bat["y"][0] - CL - WALL, band_y[0] - SEAM - (MOD["L"] + 2 * (M_WALL + M_CL)))
    body_half = BAT_A["L"] / 2 + CL + WALL
    mx0 = body_half + SEAM
    mw = MOD["W"] + 2 * (M_WALL + M_CL)
    mx1 = mx0 + mw
    # module battery floor must clear the highest dish point under it
    mbx = [mx0 + M_WALL + M_CL, mx1 - M_WALL - M_CL]
    my = [a_bot, band_y[0] - SEAM]
    worst = slope(max(mbx[0], V(my[1] - M_WALL - M_CL))) if V(my[1]) < mbx[1] else 0.0
    m_bat_f0 = worst + 0.5 + M_WALL
    top = round(max(pi["f"][1] + LID_T, m_bat_f0 + MOD["T"] + M_CL + M_WALL), 1)
    assert my[1] - my[0] >= MOD["L"] + 2 * (M_WALL + M_CL) - 1e-6, "module does not fit beside the K157"
    return dict(top=top, pi=pi, band_y=band_y, bat=bat, a_bot=a_bot, body_half=body_half, half=mx1,
                mod_x=[mx0, mx1], mod_y=my, mod_bat_f=[m_bat_f0, m_bat_f0 + MOD["T"]], worst_under_module=worst)


def z(f):
    return -6.46 - f


def build(L, dish_right):
    """Right halves cut by the (right half of the) dish, then mirrored: OCC fails on the STEP's left half."""
    top = L["top"]
    H = top

    def slab(x0, x1, y0, y1, r_corners):
        w = cq.Workplane("XY").workplane(offset=z(top)).center((x0 + x1) / 2, (y0 + y1) / 2) \
            .rect(x1 - x0, y1 - y0).extrude(H)
        if r_corners:
            w = w.edges("|Z").edges(r_corners).fillet(R_PLAN)
        return w

    half = L["half"]
    bh = L["body_half"]
    band = cq.Workplane("XY").workplane(offset=z(top)).center(0, (L["a_bot"] + L["band_y"][1]) / 2).rect(
        2 * bh, L["band_y"][1] - L["a_bot"]).extrude(H)
    band = band.edges("|Z").fillet(R_PLAN)
    band = band.faces("<Z").edges().fillet(R_TOP)
    mod = cq.Workplane("XY").workplane(offset=z(top)).center(
        (L["mod_x"][0] + L["mod_x"][1]) / 2, (L["mod_y"][0] + L["mod_y"][1]) / 2).rect(
        L["mod_x"][1] - L["mod_x"][0], L["mod_y"][1] - L["mod_y"][0]).extrude(H)
    mod = mod.edges("|Z").edges(cq.selectors.BoxSelector((L["mod_x"][1] - 1, -400, -200),
                                                          (L["mod_x"][1] + 1, 50, 50))).fillet(R_PLAN)
    mod = mod.edges("|Z").edges(cq.selectors.BoxSelector((L["mod_x"][0] - 1, -400, -200),
                                                          (L["mod_x"][0] + 1, 50, 50))).fillet(3)
    mod = mod.faces("<Z").edges().fillet(R_TOP)

    right = cq.Workplane("XY").box(400, 600, 400, centered=(False, True, True)).translate((0, 0, 0))
    shifted = dish_right.translate(cq.Vector(0, 0, -0.5))
    cut2 = lambda w: w.cut(cq.Workplane().add(dish_right)).cut(cq.Workplane().add(shifted))
    a_r = cut2(band.intersect(right))
    a = a_r.union(a_r.mirror("YZ"))
    m_r = cut2(mod)
    return a.val(), m_r.val(), m_r.mirror("YZ").val()


# ---------------- VTK rendering ----------------
def polydata(shape, tol=0.2):
    verts, tris = shape.tessellate(tol, 0.25)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3)
        for i in t:
            cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.SplittingOn(); n.Update()
    return n.GetOutput()


def actor(shape, rgb, spec=0.25, rough=1.0):
    m = vtk.vtkPolyDataMapper(); m.SetInputData(polydata(shape))
    a = vtk.vtkActor(); a.SetMapper(m)
    pr = a.GetProperty(); pr.SetColor(*rgb); pr.SetSpecular(spec); pr.SetSpecularPower(30); pr.SetDiffuse(.85)
    pr.SetAmbient(.18)
    return a


def render(actors, cam, path, size=(1600, 1100), ortho=False, scale=None):
    ren = vtk.vtkRenderer(); ren.SetBackground(.96, .965, .97); ren.SetBackground2(.86, .875, .9)
    ren.GradientBackgroundOn()
    for a in actors:
        ren.AddActor(a)
    ren.UseShadowsOff()
    lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(.85); lk.AddLightsToRenderer(ren)
    c = ren.GetActiveCamera()
    c.SetPosition(*cam[0]); c.SetFocalPoint(*cam[1]); c.SetViewUp(*cam[2])
    if ortho:
        c.ParallelProjectionOn(); c.SetParallelScale(scale)
    else:
        c.SetViewAngle(24)
    ren.ResetCameraClippingRange()
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(*size)
    w.SetMultiSamples(8); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    png = vtk.vtkPNGWriter(); png.SetFileName(str(path)); png.SetInputConnection(f.GetOutputPort()); png.Write()


def drawings(L, dish):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
    xs, ys, S = hf["xs"], hf["ys"], dish["recess_floor_z"] - hf["z"]
    sky = -dish["dish_thickness_at_recess"]
    C = dict(dish="#d3d5d8", A="#3a3f47", M="#8a93a0", bat="#e0a030", pi="#3c9a5f")

    def rect(ax, x, y, **k):
        x, y = sorted(x), sorted(y)
        ax.add_patch(Rectangle((x[0], y[0]), x[1] - x[0], y[1] - y[0], **k))

    # back view with contents
    fig, ax = plt.subplots(figsize=(9, 8.6))
    ax.contourf(xs, ys, S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.35)
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, lw=1.2, ec="k"))
    st = dish["stations"]; p = np.polyfit([s["y"] for s in st], [s["half_width_from_behind"] for s in st], 1)
    yy = np.linspace(dish["latch_y"], -143, 40)
    ax.plot(np.polyval(p, yy), yy, c="#c0392b", lw=1.2, label="recess edge"); ax.plot(-np.polyval(p, yy), yy, c="#c0392b", lw=1.2)
    h, by, bh = L["half"], L["band_y"], L["body_half"]
    ax.plot([-bh, bh, bh, -bh, -bh], [by[1], by[1], L["a_bot"], L["a_bot"], by[1]], c=C["A"], lw=2.2,
            label="Dome A outline")
    for s in (1, -1):
        rect(ax, [s * L["mod_x"][0], s * L["mod_x"][1]], L["mod_y"], fc=C["M"], alpha=.35, ec=C["M"], lw=2,
             label="B module" if s > 0 else None)
        cx, cy = s * sum(L["mod_x"]) / 2, sum(L["mod_y"]) / 2
        rect(ax, [cx - MOD["W"] / 2, cx + MOD["W"] / 2], [cy - MOD["L"] / 2, cy + MOD["L"] / 2], fc=C["bat"], alpha=.55)
    rect(ax, L["bat"]["x"], L["bat"]["y"], fc=C["bat"], alpha=.85, label="batteries (K157 in A)")
    rect(ax, L["pi"]["x"], L["pi"]["y"], fc=C["pi"], alpha=.85, label="Pi stack")
    for s, t in ((1, "fuses\nWAGO"), (-1, "relay")):
        ax.text(s * 56, (by[0] + by[1]) / 2, t, ha="center", va="center", fontsize=8, color=C["A"])
    ax.axhline(-149.5, c="k", ls=":", lw=.8)
    ax.annotate("", (h + 14, -149.5), (h + 14, L["a_bot"]), arrowprops=dict(arrowstyle="<->"))
    ax.text(h + 17, (L["a_bot"] - 149.5) / 2, f"{-149.5 - L['a_bot']:.0f}", va="center", fontsize=9)
    ax.annotate("", (-h, L["a_bot"] - 10), (h, L["a_bot"] - 10), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, L["a_bot"] - 19, f"{2*h:.0f} overall  (dish 260)", ha="center", fontsize=9)
    ax.annotate("", (-h - 12, by[1]), (-h - 12, L["a_bot"]), arrowprops=dict(arrowstyle="<->"))
    ax.text(-h - 15, (by[1] + L["a_bot"]) / 2, f"{by[1]-L['a_bot']:.0f}", ha="right", va="center", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(-185, 185); ax.set_ylim(L["a_bot"] - 28, 155)
    ax.legend(loc="upper left", fontsize=8, framealpha=.9); ax.grid(alpha=.15)
    ax.set_title("Back view, to scale (mm)")
    fig.tight_layout(); fig.savefig(IMG / "slab_d1_back.png", dpi=100); plt.close(fig)

    # cross-sections: through the band (Pi) and through the body (K157 + modules)
    fig, axs = plt.subplots(2, 1, figsize=(12, 6.4))
    for ax, ysec, title in ((axs[0], round(sum(L["pi"]["y"]) / 2), "through the Pi band"),
                            (axs[1], round(sum(L["mod_y"]) / 2), "through the K157 and the B modules")):
        j = np.argmin(abs(ys - ysec)); prof = np.nan_to_num(S[j], nan=np.nan); ok = ~np.isnan(prof)
        ax.fill_between(xs[ok], sky, prof[ok], color=C["dish"], label="dish")
        under = np.where(np.isnan(S[j]), 0, S[j]) + .5
        if ax is axs[0]:
            m = abs(xs) <= bh
            ax.fill_between(xs[m], np.maximum(under[m], 0), L["top"], color=C["A"], alpha=.2, label="Dome A")
            rect(ax, L["pi"]["x"], L["pi"]["f"], fc=C["pi"], alpha=.85, label="Pi stack")
        else:
            m = abs(xs) <= bh
            ax.fill_between(xs[m], np.maximum(under[m], 0), L["top"], color=C["A"], alpha=.2, label="Dome A")
            rect(ax, L["bat"]["x"], L["bat"]["f"], fc=C["bat"], alpha=.85, label="K157")
            for s in (1, -1):
                lo, hi = sorted([s * L["mod_x"][0], s * L["mod_x"][1]])
                mm = (xs >= lo) & (xs <= hi)
                ax.fill_between(xs[mm], under[mm], L["top"], color=C["M"], alpha=.35, label="B module" if s > 0 else None)
                cx = s * sum(L["mod_x"]) / 2
                rect(ax, [cx - MOD["W"] / 2, cx + MOD["W"] / 2], L["mod_bat_f"], fc=C["bat"], alpha=.6)
        for v, t in ((sky, f"sky face {sky:.1f}"), (0, "recess floor 0"), (L["top"], f"back plane {L['top']}")):
            ax.axhline(v, c="k", ls=":", lw=.5); ax.text(-182, v + 1, t, fontsize=8)
        ax.axvline(130, c="k", lw=.5); ax.axvline(-130, c="k", lw=.5)
        ax.set_aspect("equal"); ax.set_xlim(-185, 185); ax.set_ylim(sky - 3, L["top"] + 8)
        ax.set_title(f"Section across the dish at y = {ysec}, {title}", fontsize=10)
        ax.legend(loc="upper center", ncol=5, fontsize=7); ax.grid(alpha=.15)
    fig.tight_layout(); fig.savefig(IMG / "slab_d2_sections.png", dpi=100); plt.close(fig)


def main():
    lay = json.loads(LAYOUT.read_text())
    dish = lay["dish"]
    L = layout(dish)
    nums = {
        "back_plane_above_floor": L["top"],
        "depth_incl_dish": round(L["top"] + dish["dish_thickness_at_recess"], 1),
        "overall_width": round(2 * L["half"], 1), "past_each_dish_side": round(L["half"] - 130, 1),
        "overall_height_latch_to_bottom": round(L["band_y"][1] - L["a_bot"], 1),
        "hang_below_bottom_edge": round(-149.5 - L["a_bot"], 1),
        "highest_dish_point_under_module_battery": round(L["worst_under_module"], 1),
        "energy_Wh": round(BAT_A["wh"] + 2 * MOD["wh"], 1),
        "battery_mass_kg": round((BAT_A["mass_g"] + 2 * MOD["mass_g"]) / 1000, 2),
    }
    lay["concept_slab"] = dict(battery_A=BAT_A, module_battery=MOD, layout=L, numbers=nums,
                               status="concept massing; shells, rails, ports not modelled")
    LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    print(json.dumps(nums, indent=1))

    IMG.mkdir(parents=True, exist_ok=True)
    drawings(L, dish)

    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    right = cq.Solid.makeBox(140, 320, 60, cq.Vector(0, -160, -40))
    dish_right = d.intersect(right)
    a, mr, ml = build(L, dish_right)
    for nm, s in (("A", a), ("module_R", mr), ("module_L", ml)):
        print(nm, "valid", s.isValid(), "solids", len(s.Solids()), "vol cm3", round(s.Volume() / 1000, 1))
    GRAPHITE, MODC, DISH, ACC = (.20, .215, .235), (.33, .35, .38), (.82, .83, .85), (.93, .94, .95)
    acts = [actor(d, DISH, .1), actor(a, GRAPHITE, .35), actor(mr, MODC, .3), actor(ml, MODC, .3)]
    render(acts, ((330, -430, -520), (0, -60, -30), (0, 1, 0)), IMG / "slab_r1_iso.png")
    render(acts, ((-360, -520, -300), (0, -70, -20), (0, 1, 0)), IMG / "slab_r2_iso_low.png")
    render(acts, ((0, -10, -900), (0, -10, -20), (0, 1, 0)), IMG / "slab_r3_back.png", ortho=True, scale=185)
    render(acts, ((900, -10, -30), (0, -10, -30), (0, 0, -1)), IMG / "slab_r4_side.png", size=(1600, 700),
           ortho=True, scale=110)
    render([actor(d, DISH, .1), actor(a, GRAPHITE, .35), actor(mr.translate(cq.Vector(70, -40, -25)), MODC, .3),
            actor(ml, MODC, .3)], ((330, -430, -520), (0, -60, -30), (0, 1, 0)), IMG / "slab_r5_module_out.png")


if __name__ == "__main__":
    main()
