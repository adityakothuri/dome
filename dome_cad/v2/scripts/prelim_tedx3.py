"""PRELIMINARY: the TEDx-style kit optimised for space with the long bar battery back in A (Adi, 29 Nov).

A (seen from behind): the board band across the top (174 x 45.5, the outline the PCB session asked to keep), the Pi lying
across below it, the 84 Wh bar battery (BatterySpace PR-CU-R567, 210 x 72 x 28) across the bottom. A is only as wide as the
bar needs (221 mm): the ports are NOT at the bar's ends but on A's side walls at the two top corners, above the wings,
where the board band leaves a 21 mm bay each side. Each wing (LF-H pack flat, TEDx edge treatment) is only as tall as its
pack and dock need and sits at the bottom of A's side.

Run: .venv/bin/python v2/scripts/prelim_tedx3.py [--no-dish] [--no-render]
Ports are real parts at datasheet sizes (refs/connectors/PARTS.md), all on one line on A's side walls above the wings:
left (seen from behind) Phoenix 1456093 M8 socket for the AudioMoth and a Gore PolyVent XS; right E-Switch PV0 12 mm
button with light ring and a Lapp SKINTOP M12 gland for the solar lead. Each wing is held by its magnetic dock, a tongue
near the bottom and two flush M3 screws through tabs on its lid into A's wall top. The Starlink leads leave A through a
grommet in the end wall of the plug tunnel. Backs of A and the wings are flush.
Not modelled: seals, lid screws, latch plate tie-in, kickstand, the leads themselves.
"""
import json
import math
import sys

FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]
sys.argv = [sys.argv[0], "across"]
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import prelim_vert as PV  # noqa: E402

BA, box, WALL, FLOOR, LID_T = PV.BA, PV.box, PV.WALL, PV.FLOOR, PV.LID_T
V2, ROOT, V = PV.V2, PV.ROOT, cq.Vector
CHECKS, check = PV.CHECKS, PV.check
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)


def hmax(x0, x1, y0, y1):
    m = (XS[None, :] >= max(x0, -130)) & (XS[None, :] <= min(x1, 130)) & (YS[:, None] >= max(y0, PV.YB)) & (YS[:, None] <= y1)
    return float(H[m].max()) if m.any() else 0.0


# ---------------------------------------------------------------- plan
A_HALF = 110.6                                                    # 221.2 wide: the 210 mm bar, 3 mm of room at each end, 2.6 walls
Y_TOP, Y_BOT = 16.0, -192.5                                        # top edge moved 21 mm up the dish back (Adi, 29 Nov: more room for the board)
Y_PLAT = -8.0                                                      # above this line A no longer follows the dish: its underside is one flat step over the dish's highest point there
WING_W = 77.2
WING_X = (A_HALF + 0.6, A_HALF + 0.6 + WING_W)
FLOOR0 = PV.PLATE + FLOOR + 0.9                                    # 6.4: lowest level for a part on the recess floor

# Pi lying across, below the board band (prelim_vert's across stack, moved 14 mm down)
PI_DY = -14.0
PI_SOCK_D0 = PV.PI_SOCK_D0
PI_TOP = PV.PI_TOP
# A's battery: the bar, across the bottom
_bx, _by = (-105.0, 105.0), (-187.5, -115.5)
_b0 = max(hmax(_bx[0] - 2.5, _bx[1] + 2.5, _by[0] - 2.5, _by[1] + 2.5) + 1.0 + FLOOR + 0.5, FLOOR0)   # clear of the dish back under its corners, oversize allowance included
BAT = dict(x=_bx, y=_by, d=(_b0, _b0 + 28.0))
# board: one rectangle across the top
BRD = dict(x=(-87.0, 87.0), y=(-54.5, Y_TOP - 4.0))
BRD_D0 = max(hmax(BRD["x"][0], BRD["x"][1], BRD["y"][0], BRD["y"][1]), PV.TUNNEL["top"]) + 1.0 + FLOOR + 3.5      # 3.5 under the board: through-hole connector tails reach 2.8 below it
BRD_AREA = (BRD["x"][1] - BRD["x"][0]) * (BRD["y"][1] - BRD["y"][0])
A_TOP = max(BAT["d"][1] + 1.0 + 1.0, BRD_D0 + 1.6 + 15.0 + 0.5, PI_TOP + 0.5) + LID_T     # bar allowed 1 mm oversize plus 1 mm over it; 15 mm over the board for the fuse in its holder (PCB session)
A_IN = A_TOP - LID_T
# wing pack, flat, at the wing's lower end as on TEDx
WING_YTOP = Y_BOT + 156.0                                         # the wing is only as tall as its pack and dock need
WPK = dict(x=(WING_X[0] + 3.1, WING_X[0] + 74.1), y=(Y_BOT + 3.1, Y_BOT + 113.1))
WPK_D0 = hmax(WPK["x"][0] - 1.5, 130.5, WPK["y"][0], WPK["y"][1] + 1.5) + 1.0 + 1.6 + 0.3
WING_TOP = max(WPK_D0 + 39.0 + 0.5 + 1.6, A_TOP)                  # flush with A's back
DOCK = dict(y=(WING_YTOP - 40.5, WING_YTOP - 2.5), d=22.0)                              # 6-pin magnetic connector (38 long: 2 + 2 power, 2 for the wing pack's temperature sensor) on A's side wall: above the wing's pack, under A's board
GAP_ON = 3.0
BACK_CH, WING_FACET, R_OUT = 3.0, 34.0, 7.0                        # TEDx edge treatment
PLATEAU = hmax(-A_HALF - 2, A_HALF + 2, Y_PLAT - WALL, Y_TOP + 2) + 1.0        # 1 mm over the dish's highest point under the extension
PORT_D = (PLATEAU + FLOOR + A_IN) / 2                              # every port on one line: mid-height of the side wall over the flat step
PORT_Y = (-22.0, 3.0)
TAB_Y, TONGUE_Y = (-58.0, -108.0), -178.0                          # wing fixings: two screw tabs, one tongue




def keepout(raise_d, grow):
    """prelim_vert's dish model, plus the flat step: the planes in layout.json are only fitted up to the recess's top."""
    return PV.keepout(raise_d, grow).fuse(box(-400, 400, Y_PLAT - grow, 90, -60, PLATEAU + raise_d)).clean()


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def tri_prism(p0, p1, p2, along):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(*p0), V(*p1), V(*p2)], close=True), [], V(*along))


def a_solid(off, d0, d1):
    return cq.Workplane(obj=box(-A_HALF + off, A_HALF - off, Y_BOT + off, Y_TOP - off, d0, d1)).edges("|Z").fillet(1.5).val()


def a_facets(top):
    e = BACK_CH
    t = tri_prism((-300, Y_TOP - e, top), (-300, Y_TOP + 5, top - e - 5), (-300, Y_TOP + 5, top + 5), (600, 0, 0))
    return t.fuse(tri_prism((-300, Y_BOT + e, top), (-300, Y_BOT - 5, top + 5), (-300, Y_BOT - 5, top - e - 5), (600, 0, 0)))


def wing_solid(d0, d1):
    """Left wing (x > 0): TEDx outline: big facet on the top-outer corner, rounded bottom-outer corner, near-sharp at the seam."""
    x0, x1 = WING_X
    s = cq.Workplane(obj=box(x0, x1, Y_BOT, WING_YTOP, d0, d1)).edges("|Z").fillet(1.5).val()
    s = s.cut(PV.prism([(x1 - WING_FACET - 1, WING_YTOP + 1), (x1 + 1, WING_YTOP + 1), (x1 + 1, WING_YTOP - WING_FACET - 1)], d0 - 1, d1 + 1))
    rnd = cq.Workplane(obj=box(x0 - 20, x1, Y_BOT, WING_YTOP + 20, d0 - 1, d1 + 1)).edges("|Z").fillet(R_OUT).val()
    return s.intersect(rnd)


def wing_facets(top):
    e, x1, r2 = BACK_CH, WING_X[1], 0.70711
    f = tri_prism((-300, WING_YTOP - e, top), (-300, WING_YTOP + 5, top - e - 5), (-300, WING_YTOP + 5, top + 5), (600, 0, 0))
    f = f.fuse(tri_prism((-300, Y_BOT + e, top), (-300, Y_BOT - 5, top + 5), (-300, Y_BOT - 5, top - e - 5), (600, 0, 0)))
    f = f.fuse(tri_prism((x1 - e, -300, top), (x1 + 5, -300, top + 5), (x1 + 5, -300, top - e - 5), (0, 600, 0)))
    q = (x1 - WING_FACET - 60 * r2, WING_YTOP + 60 * r2)
    nin = (-r2, -r2)
    return f.fuse(tri_prism((q[0] + nin[0] * e, q[1] + nin[1] * e, top), (q[0] - nin[0] * 5, q[1] - nin[1] * 5, top + 5), (q[0] - nin[0] * 5, q[1] - nin[1] * 5, top - e - 5), (r2 * 260, -r2 * 260, 0)))


def pi_parts():
    return {k: v.translate(V(0, PI_DY, 0)) for k, v in PV.pi_stack().items()}


def main():
    print(f"levels: Pi top {PI_TOP:.1f}, A battery {BAT['d'][0]:.1f}..{BAT['d'][1]:.1f}, board underside {BRD_D0:.1f} (parts to {BRD_D0 + 14.6:.1f}), A back {A_TOP:.1f}; wing pack {WPK_D0:.1f}..{WPK_D0 + 39:.1f}, wing back {WING_TOP:.1f}")
    ko, koc = keepout(0.0, 0.0), keepout(FLOOR, WALL)
    base = a_solid(0, -60, A_IN).cut(ko).cut(a_solid(WALL, -60, A_IN + 1).cut(koc))
    lid = a_solid(0, A_IN, A_TOP)
    ports = {}

    def port(name, sgn, y, d, hole_r, out, inside):
        nonlocal base
        body = None
        for r, st, l in out:
            c = cyl((sgn * (A_HALF + st), y, d), (sgn, 0, 0), r, l); body = c if body is None else body.fuse(c)
        for r, st, l in inside:
            c = cyl((sgn * (A_HALF - WALL - st), y, d), (-sgn, 0, 0), r, l); body = c if body is None else body.fuse(c)
        base = base.cut(cyl((sgn * (A_HALF + 1), y, d), (-sgn, 0, 0), hole_r, WALL + 2))
        ports[name] = body
    lo, hi = PORT_Y
    # left: Phoenix 1456093 M8 4-pin socket (hole 10.1, nut 11 AF, flange hex 12, 5 inside) for the AudioMoth lead; Gore PolyVent XS PMF100600 (M6, cap 11.2 x 4.5, thread 7)
    port("port_m8", 1, lo, PORT_D, 5.05, [(6.35, 0, 3.0), (5.0, 3.0, 10 - WALL - 3.0)], [(6.95, 0, 5.0), (2.2, 5.0, 6.0)])
    port("port_vent", 1, hi, PORT_D, 3.1, [(5.6, 0, 4.5)], [(5.0, 0, 2.5), (3.0, 2.5, 7 - WALL - 2.5)])
    # right: E-Switch PV0HW40SS (hole 12, bezel 14 x 1.5, flat button 9, body 15.4 behind the bezel, wire leads); Lapp SKINTOP ST-M 12x1.5 (30 long, thread 8, 15 AF)
    port("port_button", -1, hi, PORT_D, 6.1, [(7.0, 0, 1.5)], [(8.0, 0, 2.5), (6.0, 2.5, 15.4 - WALL - 2.5), (2.0, 15.4 - WALL, 5.0)])
    ports["port_buttonring"] = cyl((-(A_HALF + 1.5), hi, PORT_D), (-1, 0, 0), 4.5, 1.2)
    ports["port_buttoncap"] = cyl((-(A_HALF + 1.5), hi, PORT_D), (-1, 0, 0), 3.7, 1.5)
    port("port_gland", -1, lo, PORT_D, 6.15, [(8.65, 0, 9.0), (8.0, 9.0, 13.0), (3.0, 22.0, 45.0)], [(8.65, 0, 5.0), (3.0, 5.0, 10.0)])
    # Starlink leads: grommet through the end wall of the plug tunnel, between the Pi and the board's lower edge
    t = PV.TUNNEL
    base = base.cut(box(-10, 10, t["y0"] - WALL - 1, t["y0"] + 1, 7.0, 14.0))
    ports["port_grommet"] = box(-10, 10, t["y0"] - WALL - 1, t["y0"] + 1, 7.0, 14.0)
    # wing fixings on A: a boss with an M3 insert under each lid tab, and a blind slot for the tongue
    fix, tabs, tongue = {}, None, None
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        for i, y in enumerate(TAB_Y):
            base = base.fuse(box(*X(A_HALF - WALL - 8.5, A_HALF - WALL + 0.1), y - 5, y + 5, A_IN - 9.7, A_IN))
            notch = box(*X(A_HALF - 9.7, A_HALF + 1), y - 6.2, y + 6.2, A_IN - 1.5, A_TOP + 1)
            base, lid = base.cut(notch), lid.cut(notch)
            base = base.cut(cyl((sgn * (A_HALF - 5.0), y, A_IN - 1.4), (0, 0, -1), 2.0, 6.9))      # 4.0 hole for an M3 x 5.7 heat-set insert
            fix[f"port_screw{n}{i}"] = cyl((sgn * (A_HALF - 5.0), y, A_TOP), (0, 0, -1), 2.8, 1.65).fuse(cyl((sgn * (A_HALF - 5.0), y, A_TOP - 1.65), (0, 0, -1), 1.5, 8.0))
            if sgn > 0:
                tb = box(A_HALF - 9.5, WING_X[0] + 0.01, y - 6, y + 6, A_IN - 1.5, A_TOP); tabs = tb if tabs is None else tabs.fuse(tb)
        base = base.fuse(box(*X(A_HALF - WALL - 1.2, A_HALF - WALL + 0.05), TONGUE_Y - 9, TONGUE_Y + 9, 40.2, 44.8))
        base = base.cut(box(*X(A_HALF - WALL - 0.1, A_HALF + 1), TONGUE_Y - 7.4, TONGUE_Y + 7.4, 41.2, 43.8))
    tongue = box(A_HALF - WALL + 0.2, WING_X[0] + 0.01, TONGUE_Y - 7, TONGUE_Y + 7, 41.5, 43.5)
    base = base.clean()
    docks = {}
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        docks[f"dock_spring{n}"] = box(*X(A_HALF - WALL - 2.5, A_HALF + 0.4), DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 3, DOCK["d"] + 3)
        docks[f"dock_carrier{n}"] = box(*X(A_HALF - WALL - 4.1, A_HALF - WALL - 2.5), DOCK["y"][0] - 2, DOCK["y"][1] + 2, DOCK["d"] - 5, DOCK["d"] + 5)
        base = base.cut(box(*X(A_HALF - WALL - 1, A_HALF + 1), DOCK["y"][0] - 0.2, DOCK["y"][1] + 0.2, DOCK["d"] - 3.2, DOCK["d"] + 3.2))
    FA = a_facets(A_TOP)
    base, lid = base.cut(FA).clean(), lid.cut(FA)
    check("A base is one valid solid", base.isValid() and len(base.Solids()) == 1, f"{len(base.Solids())} solid(s)")
    inner = pi_parts()
    inner["battery"] = cq.Workplane(obj=box(BAT["x"][0], BAT["x"][1], BAT["y"][0], BAT["y"][1], *BAT["d"])).edges("|Y").fillet(12.0).val()   # 8 cells side by side: round short ends
    inner["board"] = box(BRD["x"][0], BRD["x"][1], BRD["y"][0], BRD["y"][1], BRD_D0, BRD_D0 + 1.6)
    t = BRD_D0 + 1.6
    caps = None
    for i in range(7):
        c = cyl((-4 + 10.5 * i, 0.0, t), (0, 0, 1), 4.15, 12.0); caps = c if caps is None else caps.fuse(c)
    inner["board_caps"] = caps
    inner["board_inductors"] = box(-50, -38, -30, -18, t, t + 6.5).fuse(box(-32, -20, -30, -18, t, t + 6.5)).fuse(box(20, 32, -30, -18, t, t + 6.5))
    inner["board_connectors"] = box(-85, 85, -51.0, -38.2, t, t + 9.6)   # right-angle headers along the whole lower edge, set back 3.5; plugs leave over the Pi and the bays beside it                    # headers along the lower edge, facing the Pi and battery
    for k, s in inner.items():
        v = BA.vol_common(s, base) + BA.vol_common(s, lid)
        check(f"{k} clear of A's shell and lid", v < 0.01, f"{v:.2f} mm3")
    clash = []
    names = list(inner)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] != b.split("_")[0] and BA.vol_common(inner[a], inner[b]) > 0.01:
                clash.append(f"{a} / {b}")
    for k, s in list(ports.items()) + list(docks.items()) + list(fix.items()):
        if k.startswith("port") and k not in ("port_buttonring", "port_buttoncap") and BA.vol_common(s, base) + (0 if "screw" in k else BA.vol_common(s, lid)) > 0.05:
            clash.append(f"{k} / A shell {BA.vol_common(s, base) + BA.vol_common(s, lid):.1f} mm3")
        for a, tt in inner.items():
            if k != "port_buttonring" and BA.vol_common(s, tt) > 0.01:
                clash.append(f"{k} / {a}")
    for k, sld in docks.items():
        if "carrier" in k and BA.vol_common(sld, base) > 0.01:
            clash.append(f"{k} / A shell {BA.vol_common(sld, base):.1f} mm3")
    check("no part, port or dock body overlaps another (dock carriers also against A's shell)", not clash, ", ".join(clash))
    worst = box(BAT["x"][0] - 0.75 - 1.0, BAT["x"][1] + 0.75 + 1.0, BAT["y"][0] - 0.75 - 1.0, BAT["y"][1] + 0.75 + 1.0, BAT["d"][0], BAT["d"][1] + 1.0 + 1.0)
    hits = [k for k, sld in list(inner.items()) + list(ports.items()) + list(docks.items()) if k not in ("battery", "port_buttonring") and BA.vol_common(worst, sld) > 0.01]
    hits += [k for k, sld in fix.items() if BA.vol_common(worst, sld) > 0.01]
    v = BA.vol_common(worst, base) + BA.vol_common(worst, lid)
    check("A's bar battery fits 1.5 mm oversize in length and width, 1 mm in thickness, with 1 mm clearance (211.5 x 73.5 x 29)", v < 0.01 and not hits, f"shell {v:.2f} mm3; touches: {', '.join(hits) or 'nothing'}")
    check("board", True, f"{BRD_AREA:.0f} mm2 (needs 7,500 to 7,900), a plain {BRD['x'][1] - BRD['x'][0]:.0f} x {BRD['y'][1] - BRD['y'][0]:.1f} rectangle beside the Pi and battery in plan, nothing stacked on the Pi; its parts end at d {t + 13:.1f}, lid inside at {A_IN:.1f}")
    # wings
    wings = {}
    wo = wing_solid(WPK_D0 - 1.9, WING_TOP).cut(ko).cut(ko.translate(V(-GAP_ON, 0, 0))).cut(wing_facets(WING_TOP))
    wlid = wo.intersect(box(-400, 400, -400, 400, WING_TOP - 1.6, WING_TOP + 1))
    cell = box(WPK["x"][0], WPK["x"][1], WPK["y"][0], WPK["y"][1], WPK_D0, WPK_D0 + 39.0)
    target = box(WING_X[0] - 0.2, WING_X[0] + 11.3, DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 4, DOCK["d"] + 4)
    shellL = wo.cut(wlid).cut(cell).cut(target).fuse(tongue).clean()
    wlid = wlid.fuse(tabs).clean()
    for k in fix:
        if "screwL" in k:
            wlid = wlid.cut(fix[k])
    check("wing pack clear of the wing's facets and chamfers", BA.vol_common(cell, wing_facets(WING_TOP)) < 0.01)
    for sgn, n in ((1, "L"), (-1, "R")):
        m = (lambda s: s) if sgn > 0 else (lambda s: s.mirror("YZ"))
        wings[f"bshell_{n}"], wings[f"lid_b{n}"], wings[f"bcell_{n}"], wings[f"btarget_{n}"] = m(shellL), m(wlid), m(cell), m(target)
    v = sum(BA.vol_common(a, b) for a in (shellL, wlid) for b in (base, lid))
    check("wing clear of A when home", v < 0.01, f"{v:.2f} mm3")
    out3 = shellL.translate(V(GAP_ON, 0, 0))
    wb = shellL.BoundingBox()
    vol = lambda w, h, t: round(w * h * t / 1e6, 2)
    size = dict(kit_wide=round(2 * wb.xmax, 1), kit_tall=round(Y_TOP - Y_BOT, 1), hang=round(PV.YB - Y_BOT, 1), A_back=round(A_TOP, 1), wing_back=round(WING_TOP, 1),
                A_wide=2 * A_HALF, board_mm2=round(BRD_AREA), kit_Wh=199, box_litres=vol(2 * wb.xmax, Y_TOP - Y_BOT, max(A_TOP, WING_TOP)), lfh_version=dict(kit_wide=335.6, kit_tall=173.0, hang=28.5, A_back=49.0, wing_back=53.8, kit_Wh=173, box_litres=vol(335.6, 173.0, 53.8)),
                was=dict(tedx=dict(kit_wide=305.8, kit_tall=179.6, hang=31.6, A_back=80.0, wing_back=56.9), previous_thin=dict(kit_wide=305.8, hang=31.6, A_back=48.7, wing_back=56.7, board="over the Pi")))
    check("size", True, json.dumps(size))
    dish = None
    if "--no-dish" not in FLAGS:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = dish.intersect(cq.Solid.makeBox(170, 320, 60, V(0, -160, -40))).mirror("XY").translate(V(0, 0, -6.46))
        half = box(0, 400, -400, 100, -100, 100)
        for nm, part in (("A, +x side", base.intersect(half)), ("A, -x side (mirrored)", base.mirror("YZ").intersect(half)), ("wing, home", shellL), (f"wing, {GAP_ON:.0f} mm out", out3)):
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"{nm} vs the dish STEP: no interference", v < 0.01, f"{v:.2f} mm3, gap {g:.2f} mm")
        for dy in (-8.0, -16.0, -25.0):
            v = BA.vol_common(base.intersect(half).translate(V(0, dy, 0)), dish_d)
            check(f"A slid {-dy:.0f} mm down the dish (how the v1 lock goes on): no interference", v < 0.01, f"{v:.2f} mm3")
    allp = dict(base=base, lid=lid, plugs=PV.starlink_plugs(), **inner, **ports, **docks, **fix, **wings)
    comp = cq.Compound.makeCompound([BA.to_dish(s) for s in allp.values()])
    cq.exporters.export(cq.Workplane(obj=comp), str(V2 / "out" / "step" / "prelim_tedx3_assembly.step"))
    (V2 / "state" / "prelim_tedx3_checks.json").write_text(json.dumps(dict(size=size, checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    for c in fails:
        print("FAIL", c["name"], c["value"])
    if "--no-render" not in FLAGS:
        import prelim_trap_render as R
        G, T = (0.17, 0.18, 0.20), (0.55, 0.56, 0.59)
        R.COL.update(base=G, lid=G)
        ST = (0.62, 0.63, 0.65)
        R.SUB.update(port_gland=(0.1, 0.1, 0.1), port_m8=ST, port_button=ST, port_buttoncap=ST, port_buttonring=(0.75, 0.9, 1.0), port_vent=(0.1, 0.1, 0.1), port_grommet=(0.1, 0.1, 0.1),
                     **{f"port_screw{n}{i}": ST for n in "LR" for i in (0, 1)},
                     board_connectors=(0.95, 0.95, 0.9))
        for n in "LR":
            R.SUB.update({f"bshell_{n}": T, f"lid_b{n}": T, f"bcell_{n}": (0.23, 0.44, 0.71), f"btarget_{n}": (0.85, 0.65, 0.1), f"dock_spring{n}": (0.85, 0.65, 0.1), f"dock_carrier{n}": (0.1, 0.45, 0.2)})
        R.render(allp, dish, V2 / "out" / "views", A_IN, prefix="prelim_tedx3")
        R.extra_shots(allp, dish, V2 / "out" / "views", "prelim_tedx3")


if __name__ == "__main__":
    main()
