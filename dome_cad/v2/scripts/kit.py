"""Dome v2 kit: the detailed model of the arrangement Adi approved on 29 Nov (D19; block model in prelim_tedx3.py).

A (seen from behind): board band 174 x 66.5 across the top over the dish back, Pi + NVMe Base Duo lying across below it,
the 84 Wh bar battery (PR-CU-R567, 210 x 72 x 28) across the bottom. A wing each side with one LF-H pack lying flat,
a six-pin magnetic dock, a tongue and two flush M3 screws through tabs on the wing's lid.

What this adds to the block model:
- real split: base tub, 0.6 mm flat gasket on the wall top and boss tops, 2.0 mm lid (aluminium for the field, printable
  for a prototype) with the Geologic DOME logo; back chamfer = lid thickness so the split line is the chamfer's edge
- lid screws (M3 countersunk into inserts): bosses hang from the walls on 45 degree gussets, two posts stand in the bays
  beside the Pi. None over the bar: nothing may overhang it by more than its 1.25 mm end clearance or it cannot drop in
- Pi bosses (M2.5 inserts, they reach down into holes in the latch plate), board posts, battery rails
- the v1 dish lock: v41 latch plate under A, v41 nose blocks, rails under the dish's flank lips cut from Starlink's STEP
- ports at datasheet sizes (refs/connectors/PARTS.md)

Run: .venv/bin/python v2/scripts/kit.py [--no-dish] [--no-render] [--no-lock]
Frame: script space is d space (z = d = mm behind the recess floor); parts are exported in the true dish frame.
"""
import json
import sys

FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]
sys.argv = [sys.argv[0], "across"]
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import prelim_vert as PV  # noqa: E402

BA, box, WALL, FLOOR = PV.BA, PV.box, PV.WALL, PV.FLOOR
V2, ROOT, V = PV.V2, PV.ROOT, cq.Vector
CHECKS, check = PV.CHECKS, PV.check
sys.path.insert(0, str(ROOT / "scripts"))
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)


def hmax(x0, x1, y0, y1):
    m = (XS[None, :] >= max(x0, -130)) & (XS[None, :] <= min(x1, 130)) & (YS[:, None] >= max(y0, PV.YB)) & (YS[:, None] <= y1)
    return float(H[m].max()) if m.any() else 0.0


# ---------------------------------------------------------------- plan
A_HALF = 110.6                                   # 221.2 wide: the 210 mm bar, 3 mm at each end (1.5 oversize + 1.25 clear per end), 2.6 walls
Y_TOP, Y_BOT = 16.0, -192.5
Y_PLAT = -8.0                                    # above this line A's underside is one flat step over the dish's highest point
WING_W = 77.2
WING_X = (A_HALF + 0.6, A_HALF + 0.6 + WING_W)
PLATE = PV.PLATE                                 # top of the latch plate zone under A
PI_DY = -14.0
PI_TOP = PV.PI_TOP
_bx, _by = (-105.0, 105.0), (-187.5, -115.5)
_b0 = max(hmax(_bx[0] - 2.5, _bx[1] + 2.5, _by[0] - 2.5, _by[1] + 2.5) + 1.0 + FLOOR + 0.5, PV.PI_D0)
BAT = dict(x=_bx, y=_by, d=(_b0, _b0 + 28.0))
PLAT_FLOOR = 2.0                                 # the flat step is a plain 2 mm floor
PLATEAU = hmax(-A_HALF - 2, A_HALF + 2, Y_PLAT - WALL, Y_TOP + 2) + 1.0
BRD = dict(x=(-87.0, 87.0), y=(-54.5, Y_TOP - 4.0))
BRD_D0 = max(PLATEAU + PLAT_FLOOR, max(hmax(BRD["x"][0], BRD["x"][1], BRD["y"][0], Y_PLAT), PV.TUNNEL["top"]) + 1.0 + FLOOR) + 3.5
BRD_AREA = (BRD["x"][1] - BRD["x"][0]) * (BRD["y"][1] - BRD["y"][0])
LID_T, GASKET = 2.0, 0.6
A_IN = max(BRD_D0 + 1.6 + 15.5, BAT["d"][1] + 2.0, PI_TOP + 0.5)          # lid's inside face: 15.5 over the board top (fuse holder 15.0)
WALLTOP = A_IN - GASKET
A_TOP = A_IN + LID_T
WING_YTOP = Y_BOT + 156.0
WPK = dict(x=(WING_X[0] + 3.1, WING_X[0] + 74.1), y=(Y_BOT + 3.1, Y_BOT + 113.1))
WPK_D0 = hmax(WPK["x"][0] - 1.5, 130.5, WPK["y"][0], WPK["y"][1] + 1.5) + 1.0 + 1.6 + 0.3
WLID_T = 1.6
WING_TOP = max(WPK_D0 + 39.6 + 0.3 + WLID_T, A_TOP)                         # flush with A's back
DOCK = dict(y=(WING_YTOP - 40.5, WING_YTOP - 2.5), d=22.0)
GAP_ON = 3.0
BACK_CH, WING_FACET, R_OUT = LID_T, 34.0, 3.5                     # R 3.5: the worst-case pack corner does not fit inside a 7 mm round
PORT_D = (PLATEAU + PLAT_FLOOR + WALLTOP) / 2
PORT_Y = (-27.0, -3.0)
TAB_Y, TONGUE_Y = (-58.0, -104.0), -178.0
TAB_REACH, TAB_T = 7.0, 3.5
LID_SCREWS = [(104.2, 9.7, "side"), (38.0, 9.4, "top"), (104.2, -46.0, "side"), (84.0, -108.0, "post")]     # x > 0 half; mirrored
BRD_SCREWS = [(-83.5, -51.0), (83.5, -30.5), (-83.5, 8.5), (83.5, 8.5), (-31.0, -51.0), (35.0, -51.0), (0.0, 8.5)]     # the PCB session's seven (29 Nov, second list), x = Xb - 87, y = Yb - 54.5
BRD_RESTS = [(-76.0, -34.5), (-64.0, -34.5), (-50.0, -34.5), (-14.0, -32.5), (5.0, -38.5), (62.0, -38.5), (71.0, -38.5), (79.0, -34.5)]
BRD_HEADERS = [(-78.5, -45.4), (-26.5, 10.2), (59.0, 81.4)]                                                             # its header groups on the lower edge (x spans)
PI_HOLES = [(-51.5, -110.0 + 0.0), (6.5, -110.0), (-51.5, -61.0), (6.5, -61.0)]                            # Pi 5 pattern 58 x 49, in the across stack moved by PI_DY (already included)
V41 = dict(adapter="step/dome_A_v41_adapter.step", base="step/dome_A_v41_base.step", outline=[(-43.5, -2.0), (43.5, -2.0), (120.0, -149.0), (-120.0, -149.0)],
           nose_x=(19.0, 41.0), nose_y=(-3.0, 12.5), arm=(19.5, 46.0, -48.5, -42.0), relief=1.8, screws=[(51.5, -38.0), (77.0, -87.0)])
LOGO = dict(w=120.0, depth=0.3, y=-88.0)
CLEAR = 0.4                                      # clearance to the dish in every direction for the rails


def keepout(raise_floor, grow):
    ko = PV.keepout(FLOOR if raise_floor else 0.0, grow)
    return ko.fuse(box(-400, 400, Y_PLAT - grow, 90, -60, PLATEAU + (PLAT_FLOOR if raise_floor else 0.0))).clean()


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def tri_prism(p0, p1, p2, along):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(*p0), V(*p1), V(*p2)], close=True), [], V(*along))


def a_solid(off, d0, d1):
    return cq.Workplane(obj=box(-A_HALF + off, A_HALF - off, Y_BOT + off, Y_TOP - off, d0, d1)).edges("|Z").fillet(1.5).val()


def edge_facets(y_top, top, e=BACK_CH):
    t = tri_prism((-300, y_top - e, top), (-300, y_top + 5, top - e - 5), (-300, y_top + 5, top + 5), (600, 0, 0))
    return t.fuse(tri_prism((-300, Y_BOT + e, top), (-300, Y_BOT - 5, top + 5), (-300, Y_BOT - 5, top - e - 5), (600, 0, 0)))


def wing_solid(d0, d1):
    x0, x1 = WING_X
    s = cq.Workplane(obj=box(x0, x1, Y_BOT, WING_YTOP, d0, d1)).edges("|Z").fillet(1.5).val()
    s = s.cut(PV.prism([(x1 - WING_FACET - 1, WING_YTOP + 1), (x1 + 1, WING_YTOP + 1), (x1 + 1, WING_YTOP - WING_FACET - 1)], d0 - 1, d1 + 1))
    rnd = cq.Workplane(obj=box(x0 - 20, x1, Y_BOT, WING_YTOP + 20, d0 - 1, d1 + 1)).edges("|Z").fillet(R_OUT).val()
    return s.intersect(rnd)


def wing_facets(top):
    e, x1, r2 = BACK_CH, WING_X[1], 0.70711
    f = edge_facets(WING_YTOP, top)
    f = f.fuse(tri_prism((x1 - e, -300, top), (x1 + 5, -300, top + 5), (x1 + 5, -300, top - e - 5), (0, 600, 0)))
    q = (x1 - WING_FACET - 60 * r2, WING_YTOP + 60 * r2)
    return f.fuse(tri_prism((q[0] - r2 * e, q[1] - r2 * e, top), (q[0] + r2 * 5, q[1] + r2 * 5, top + 5), (q[0] + r2 * 5, q[1] + r2 * 5, top - e - 5), (r2 * 260, -r2 * 260, 0)))


def gusset_x(sgn, x_in, y0, y1, d_bot, reach):
    """45 degree gusset under a boss that hangs from a side wall: prints without support, dish side down."""
    xw = sgn * (A_HALF - WALL + 0.1)
    return tri_prism((sgn * x_in, y0, d_bot), (xw, y0, d_bot), (xw, y0, d_bot - reach), (0, y1 - y0, 0))


def gusset_y(x0, x1, y_in, d_bot, reach):
    yw = Y_TOP - WALL + 0.1
    return tri_prism((x0, y_in, d_bot), (x0, yw, d_bot), (x0, yw, d_bot - reach), (x1 - x0, 0, 0))


def to_d(s):
    """true dish frame -> script (d) space"""
    return s.translate(V(0, 0, 6.46)).mirror("XY")


def one(s, name, pieces=1):
    sol = s.Solids() if hasattr(s, "Solids") else [s]
    if len(sol) != 1:
        print(name, "pieces:", [(round(q.Volume(), 1), [round(c, 1) for c in (q.Center().x, q.Center().y, q.Center().z)]) for q in sol])
    if pieces > 1:
        ok = len(sol) == pieces and all(q.isValid() for q in sol)
        check(f"{name}: {pieces} valid pieces", ok, f"{len(sol)} piece(s), {sum(q.Volume() for q in sol) / 1000:.1f} cm3")
        return cq.Compound.makeCompound(sol)
    big = max(sol, key=lambda q: q.Volume())
    junk = sum(q.Volume() for q in sol) - big.Volume()
    check(f"{name} is one valid solid", big.isValid() and junk < 3.0, f"{len(sol)} solid(s), {junk:.2f} mm3 dropped, {big.Volume() / 1000:.1f} cm3")
    return big


def main():
    print(f"levels: floor in the recess {PLATE + FLOOR:.2f}, battery {BAT['d'][0]:.1f}..{BAT['d'][1]:.1f}, flat step {PLATEAU:.2f}, board {BRD_D0:.2f}, wall top {WALLTOP:.2f}, lid {A_IN:.2f}..{A_TOP:.2f}; wing pack from {WPK_D0:.2f}, wing back {WING_TOP:.2f}")
    ko, koc = keepout(False, 0.0), keepout(True, WALL)
    base = a_solid(0, -60, WALLTOP).cut(ko).cut(a_solid(WALL, -60, WALLTOP + 1).cut(koc))
    lid = a_solid(0, A_IN, A_TOP)
    ports, fix, inner = {}, {}, {}
    grow = lambda s: s.cut(ko)                                   # anything standing on the floor: trimmed to A's outer skin, so it is solid through the floor

    # ---- ports (real parts)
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
    port("port_m8", 1, lo, PORT_D, 5.05, [(6.35, 0, 3.0), (5.0, 3.0, 10 - WALL - 3.0)], [(6.95, 0, 5.0), (2.2, 5.0, 6.0)])            # Phoenix 1456093
    port("port_vent", 1, hi, PORT_D, 3.1, [(5.6, 0, 4.5)], [(5.0, 0, 2.5), (3.0, 2.5, 7 - WALL - 2.5)])                               # Gore PMF100600
    port("port_button", -1, hi, PORT_D, 6.1, [(7.0, 0, 1.5)], [(8.0, 0, 2.5), (6.0, 2.5, 15.4 - WALL - 2.5), (2.0, 15.4 - WALL, 5.0)])  # E-Switch PV0HW40SS
    ports["port_buttonring"] = cyl((-(A_HALF + 1.5), hi, PORT_D), (-1, 0, 0), 4.5, 1.2)
    ports["port_buttoncap"] = cyl((-(A_HALF + 1.5), hi, PORT_D), (-1, 0, 0), 3.7, 1.5)
    port("port_gland", -1, lo, PORT_D, 6.15, [(8.65, 0, 9.0), (8.0, 9.0, 13.0), (3.0, 22.0, 45.0)], [(8.65, 0, 5.0), (3.0, 5.0, 10.0)])   # Lapp SKINTOP ST-M 12x1.5
    tn = PV.TUNNEL
    gro = box(tn["x"] - 1, tn["x"] + WALL + 1, -36.0, -16.0, 7.0, 14.0)      # in the tunnel's left side wall (the DC socket's side), under the board: leads drop in bay L and run under the board (PCB session, 30 Nov)
    base = base.cut(gro); ports["port_grommet"] = gro

    # ---- docks
    docks = {}
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        docks[f"dock_spring{n}"] = box(*X(A_HALF - WALL - 2.5, A_HALF + 0.4), DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 3, DOCK["d"] + 3)
        docks[f"dock_carrier{n}"] = box(*X(A_HALF - WALL - 4.1, A_HALF - WALL - 2.5), DOCK["y"][0] - 2, DOCK["y"][1] + 2, DOCK["d"] - 5, DOCK["d"] + 5)
        base = base.cut(box(*X(A_HALF - WALL - 1, A_HALF + 1), DOCK["y"][0] - 0.2, DOCK["y"][1] + 0.2, DOCK["d"] - 3.2, DOCK["d"] + 3.2))

    # ---- lid screws: bosses on gussets, posts in the Pi bays
    BW, BD = 8.4, 6.6                                             # boss reach from the wall, boss depth (M3 x 5.7 insert)
    lid_holes = []
    for sgn in (1, -1):
        for (x, y, kind) in LID_SCREWS:
            x = sgn * x
            if kind == "side":
                x_in = A_HALF - WALL - BW
                b = box(*sorted((sgn * x_in, sgn * (A_HALF - WALL + 0.1))), y - 4.2, min(y + 4.2, Y_TOP - WALL + 0.1), WALLTOP - BD, WALLTOP)
                b = b.fuse(gusset_x(sgn, x_in, y - 4.2, min(y + 4.2, Y_TOP - WALL + 0.1), WALLTOP - BD, BW))
            elif kind == "top":
                b = box(x - 4.5, x + 4.5, Y_TOP - WALL - BW, Y_TOP - WALL + 0.1, WALLTOP - BD, WALLTOP).fuse(gusset_y(x - 4.5, x + 4.5, Y_TOP - WALL - BW, WALLTOP - BD, BW))
            else:
                b = grow(cyl((x, y, -60), (0, 0, 1), 4.2, 60 + WALLTOP))
                b = b.fuse(grow(box(*sorted((x, sgn * (A_HALF - WALL + 0.1))), y - 1.0, y + 1.0, -60, WALLTOP - 12.0)))      # web to the side wall
            base = base.fuse(b)
            lid_holes.append((x, y))
    for (x, y) in lid_holes:
        base = base.cut(cyl((x, y, WALLTOP + 0.1), (0, 0, -1), 2.0, 6.2))
        lid = lid.cut(cyl((x, y, A_IN - 1), (0, 0, 1), 1.7, LID_T + 2)).cut(cq.Solid.makeCone(1.7, 3.0, 1.3, V(x, y, A_TOP - 1.3), V(0, 0, 1)))
        fix[f"screw_lid_{len(fix)}"] = cq.Solid.makeCone(1.5, 2.8, 1.3, V(x, y, A_TOP - 1.3), V(0, 0, 1)).fuse(cyl((x, y, A_TOP - 1.3), (0, 0, -1), 1.5, 6.7))

    # ---- wing fixings on A: boss + insert under each lid tab, blind slot for the tongue
    tabs = None
    tab_d0 = WALLTOP - 0.9
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        for i, y in enumerate(TAB_Y):
            x_in = A_HALF - WALL - BW
            base = base.fuse(box(*X(x_in, A_HALF - WALL + 0.1), y - 8, y + 8, WALLTOP - BD - 0.9, WALLTOP)).fuse(gusset_x(sgn, x_in, y - 8, y + 8, WALLTOP - BD - 0.9, BW))
            notch = box(*X(A_HALF - TAB_REACH - 0.2, A_HALF + 1), y - 6.2, y + 6.2, tab_d0, A_TOP + 1)
            base, lid = base.cut(notch), lid.cut(notch)
            sx = sgn * (A_HALF - 3.6)
            base = base.cut(cyl((sx, y, tab_d0 + 0.1), (0, 0, -1), 2.0, 6.2))
            fix[f"screw_tab{n}{i}"] = cq.Solid.makeCone(1.5, 2.8, 1.3, V(sx, y, A_TOP - 1.3), V(0, 0, 1)).fuse(cyl((sx, y, A_TOP - 1.3), (0, 0, -1), 1.5, 6.7))
            if sgn > 0:
                tb = box(A_HALF - TAB_REACH, WING_X[0] + 0.01, y - 6, y + 6, tab_d0, A_TOP); tabs = tb if tabs is None else tabs.fuse(tb)
        base = base.fuse(box(*X(A_HALF - WALL - 1.2, A_HALF - WALL + 0.05), TONGUE_Y - 9, TONGUE_Y + 9, 40.2, 44.8))
        base = base.cut(box(*X(A_HALF - WALL - 0.1, A_HALF + 1), TONGUE_Y - 7.4, TONGUE_Y + 7.4, 41.2, 43.8))
    tongue = box(A_HALF - WALL + 0.2, WING_X[0] + 0.01, TONGUE_Y - 7, TONGUE_Y + 7, 41.5, 43.5)

    # ---- Pi bosses, board posts, battery rails
    pi = {k: v.translate(V(0, PI_DY, 0)) for k, v in PV.pi_stack().items()}
    st = pi["pi_standoffs"].BoundingBox()
    pi_holes = [(st.xmin + 2.5, st.ymin + 2.5), (st.xmax - 2.5, st.ymin + 2.5), (st.xmin + 2.5, st.ymax - 2.5), (st.xmax - 2.5, st.ymax - 2.5)]
    for (x, y) in pi_holes:
        base = base.fuse(cyl((x, y, 1.0), (0, 0, 1), 3.4, PV.PI_D0 - 1.0)).cut(cyl((x, y, PV.PI_D0 + 0.01), (0, 0, -1), 1.6, 4.6))       # M2.5 x 4 insert; the boss reaches down into a hole in the latch plate
    brd_posts = list(BRD_SCREWS)
    for (x, y) in BRD_RESTS:
        over_tunnel = abs(x) < PV.TUNNEL["x"] + WALL + 2.5 and y > PV.TUNNEL["y0"] - WALL - 2.5
        base = base.fuse(grow(cyl((x, y, PV.TUNNEL["top"] + 0.5 if over_tunnel else -60), (0, 0, 1), 2.0, 80)).intersect(box(-400, 400, -400, 400, -60, BRD_D0)))
    for (x, y) in brd_posts:
        base = base.fuse(grow(cyl((x, y, -60), (0, 0, 1), 3.5, 60 + BRD_D0))).cut(cyl((x, y, BRD_D0 + 0.01), (0, 0, -1), 2.0, 6.0))
        fix[f"screw_brd_{len(fix)}"] = cyl((x, y, BRD_D0 + 1.6), (0, 0, 1), 2.8, 2.0)
    for x in (-85.0, -30.0, 30.0, 85.0):
        base = base.fuse(grow(box(x - 1.0, x + 1.0, BAT["y"][0] + 2, BAT["y"][1] - 2, -60, BAT["d"][0])))

    FA = edge_facets(Y_TOP, A_TOP)
    base, lid = base.cut(FA), lid.cut(FA)

    # ---- the v1 dish lock
    adapter = None
    dish = dish_d = None
    if "--no-dish" not in FLAGS:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = to_d(dish.intersect(cq.Solid.makeBox(170, 320, 60, V(0, -160, -40))))
    if "--no-lock" not in FLAGS and dish_d is not None:
        ar = V41["arm"]
        half = box(0, 400, -400, 100, -100, 100)
        mir = lambda s: s.mirror("YZ")
        # latch plate (v41 adapter, trimmed to A), rails and nose blocks (v41 base: its walls were cut from Starlink's STEP with clearance and it
        # clicked on Adi's real dish). Cutting new rails from the STEP here failed: OCC returns nothing for those cuts.
        v41a = to_d(cq.importers.importStep(str(ROOT / V41["adapter"])).val())
        v41b = to_d(cq.importers.importStep(str(ROOT / V41["base"])).val())
        band = PV.prism([(38.5 + 0.6 * 4 - 10, -4.0), (38.5 + 0.6 * 4 + 12, -4.0), (38.5 + 0.6 * 58 + 12, -58.0), (38.5 + 0.6 * 58 - 10, -58.0)], PLATE - 0.2, BRD_D0 - 3.5)
        rail = v41b.intersect(band).intersect(half)
        keep = [q for q in rail.Solids() if q.Volume() > 30.0]
        check("rails under the dish's flank lips: the v41 base's own walls, y -58 to -4", bool(keep), f"{len(keep)} piece(s), {sum(q.Volume() for q in keep) / 1000:.1f} cm3 a side")
        for q in keep:
            base = base.fuse(q).fuse(mir(q))
        # latch plate (v41 adapter, trimmed to A) and nose blocks (v41 base)
        adapter = v41a.intersect(box(-A_HALF, A_HALF, Y_BOT, Y_TOP, -5, 10))
        for (x, y) in pi_holes:
            adapter = adapter.cut(cyl((x, y, -5), (0, 0, 1), 4.0, 15))
        nb = v41b.intersect(box(V41["nose_x"][0] - 2, V41["nose_x"][1] + 4, V41["nose_y"][0] - 6, V41["nose_y"][1], -5.0, PLATEAU - 1.0)).intersect(half)
        nb = nb.fuse(box(tn["x"] + 0.5, V41["nose_x"][1] - 1, Y_PLAT - 0.5, -4.9, PLATE + 0.1, 16.0).cut(dish_d))       # fill between the v41 tip wall and A's step wall
        for s in (nb, mir(nb)):
            base = base.fuse(s)
        for sx in (1, -1):
            a0, a1 = sorted([sx * (ar[0] - 1.0), sx * (ar[1] + 1.0)])
            base = base.cut(box(a0, a1, ar[2] - 1.0, ar[3] + 1.0, PLATE - 0.5, PLATE + V41["relief"]))                    # room for each latch arm to lift
            for (x, y) in V41["screws"]:
                base = base.fuse(cyl((sx * x, y, PLATE + 0.05), (0, 0, 1), 3.6, FLOOR + 4.0)).cut(cyl((sx * x, y, PLATE - 0.1), (0, 0, 1), 2.0, 5.9))   # M3 insert from the dish side
    base = one(base.clean(), "A base")
    lid = lid.clean()

    # ---- logo on the lid (engraved; reads upright from behind the dish)
    try:
        from svg_logo import logo_cutter
        cS, _ = logo_cutter(LOGO["w"], LOGO["depth"], (0.0, LOGO["y"], -6.46 - A_TOP), (-1, 0, 0), (0, 0, -1))
        cut = to_d(cS.val() if hasattr(cS, "val") else cS)
        v0 = lid.Volume(); lid = lid.cut(cut).clean()
        sol = sorted(lid.Solids(), key=lambda q: -q.Volume())
        for q in sol[1:]:                                                 # letter counters come back as loose pieces: put them back
            sol[0] = sol[0].fuse(q).clean()
        lid = sol[0]
        check("Geologic DOME logo engraved in A's lid", lid.isValid() and v0 - lid.Volume() > 20, f"{LOGO['w']:.0f} mm wide, {LOGO['depth']} deep in the {LID_T} mm lid, {v0 - lid.Volume():.0f} mm3 removed")
    except Exception as e:                                                # noqa: BLE001
        check("Geologic DOME logo engraved in A's lid", False, repr(e)[:200])
    lid = one(lid, "A lid")
    gasket = one(base.intersect(box(-400, 400, -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.3)).fuse(
        base.intersect(box(-400, 400, -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.55))).intersect(box(-400, 400, -400, 400, WALLTOP, A_IN)).clean(), "A gasket (rim and a washer on each post)", pieces=3)

    # ---- inside parts
    inner.update(pi)
    inner["battery"] = cq.Workplane(obj=box(BAT["x"][0], BAT["x"][1], BAT["y"][0], BAT["y"][1], *BAT["d"])).edges("|Y").fillet(12.0).val()
    inner["board"] = box(BRD["x"][0], BRD["x"][1], BRD["y"][0], BRD["y"][1], BRD_D0, BRD_D0 + 1.6)
    t = BRD_D0 + 1.6
    caps = None
    for i in range(7):
        c = cyl((-4 + 10.5 * i, -8.0, t), (0, 0, 1), 4.15, 12.0); caps = c if caps is None else caps.fuse(c)
    inner["board_caps"] = caps
    inner["board_inductors"] = box(-50, -38, -30, -18, t, t + 6.5).fuse(box(-32, -20, -30, -18, t, t + 6.5)).fuse(box(20, 32, -30, -18, t, t + 6.5))
    hd = None
    for (x0, x1) in BRD_HEADERS:
        hb = box(x0, x1, -51.0, -38.2, t, t + 9.6); hd = hb if hd is None else hd.fuse(hb)
    inner["board_connectors"] = hd
    for k, s in inner.items():
        v = BA.vol_common(s, base) + BA.vol_common(s, lid) + BA.vol_common(s, gasket)
        check(f"{k} clear of A's base, gasket and lid", v < 0.01, f"{v:.2f} mm3")
    clash = []
    names = list(inner)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] != b.split("_")[0] and BA.vol_common(inner[a], inner[b]) > 0.01:
                clash.append(f"{a} / {b}")
    for k, s in list(ports.items()) + list(docks.items()) + list(fix.items()):
        if k.startswith("port") and k not in ("port_buttonring", "port_buttoncap") and BA.vol_common(s, base) + BA.vol_common(s, lid) > 0.05:
            clash.append(f"{k} / A shell {BA.vol_common(s, base) + BA.vol_common(s, lid):.1f} mm3")
        if "carrier" in k and BA.vol_common(s, base) > 0.01:
            clash.append(f"{k} / A shell {BA.vol_common(s, base):.1f} mm3")
        for a, tt in inner.items():
            if k not in ("port_buttonring",) and not (k.startswith("screw_brd") and a == "board") and BA.vol_common(s, tt) > 0.01:
                clash.append(f"{k} / {a}")
    check("no part, port, dock or screw overlaps another part", not clash, ", ".join(clash))
    worst = box(BAT["x"][0] - 1.75, BAT["x"][1] + 1.75, BAT["y"][0] - 1.75, BAT["y"][1] + 1.75, BAT["d"][0], BAT["d"][1] + 2.0)
    worst = cq.Workplane(obj=worst).edges("|Y").fillet(12.0).val()
    hits = [k for k, sld in list(inner.items()) + list(ports.items()) + list(docks.items()) + list(fix.items()) if k not in ("battery",) and BA.vol_common(worst, sld) > 0.01]
    v = BA.vol_common(worst, base) + BA.vol_common(worst, lid) + BA.vol_common(worst, gasket)
    cm = worst.intersect(base)
    print("battery worst vs base at", [(round(q.Volume(), 2), [round(c, 1) for c in (q.Center().x, q.Center().y, q.Center().z)]) for q in cm.Solids()][:6])
    check("A's bar battery fits 1.5 mm oversize in length and width, 1 mm in thickness, with 1 mm clearance", v < 0.01 and not hits, f"shell {v:.2f} mm3; touches: {', '.join(hits) or 'nothing'}")
    lift = sum(BA.vol_common(worst.translate(V(0, 0, dz)), base) for dz in (5.0, 12.0, 20.0, 30.0, 45.0))
    check("the oversize bar drops straight in from the back (nothing overhangs it)", lift < 0.01, f"{lift:.2f} mm3 at 5 lifts")
    check("board", True, f"{BRD_AREA:.0f} mm2, {BRD['x'][1] - BRD['x'][0]:.0f} x {BRD['y'][1] - BRD['y'][0]:.1f}; underside {BRD_D0:.2f}, 3.5 under, {A_IN - t:.1f} over")

    # ---- wings
    wings = {}
    wo = wing_solid(WPK_D0 - 1.9, WING_TOP).cut(ko).cut(ko.translate(V(-GAP_ON, 0, 0))).cut(wing_facets(WING_TOP))
    wlid = wo.intersect(box(-400, 400, -400, 400, WING_TOP - WLID_T, WING_TOP + 1))
    cell = box(WPK["x"][0], WPK["x"][1], WPK["y"][0], WPK["y"][1], WPK_D0, WPK_D0 + 39.0)
    cellw = box(WPK["x"][0] - 0.75, WPK["x"][1] + 0.75, WPK["y"][0] - 0.8, WPK["y"][1] + 0.8, WPK_D0, WPK_D0 + 39.6)
    target = box(WING_X[0] - 0.2, WING_X[0] + 11.3, DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 4, DOCK["d"] + 4)
    cav = wing_solid(WPK_D0 - 1.9 + 1.6, WING_TOP - WLID_T + 0.01).intersect(box(WING_X[0] + 1.6, WING_X[1] - 1.6, Y_BOT + 1.6, WING_YTOP - 1.6, -60, 100))
    cav = cav.cut(wing_facets(WING_TOP).translate(V(-0.8, -0.8, -1.2))).cut(box(WING_X[0], WING_X[0] + 13.0, DOCK["y"][0] - 1.2, DOCK["y"][1] + 1.2, DOCK["d"] - 6, DOCK["d"] + 6))
    cav = cav.cut(keepout(True, 1.6).translate(V(0, 0, -FLOOR + 1.6))).cut(keepout(True, 1.6).translate(V(-GAP_ON, 0, -FLOOR + 1.6)))
    shellL = wo.cut(wlid).cut(cav).cut(target).fuse(tongue).clean()
    wlidL = wlid.fuse(tabs).clean()
    for k in fix:
        if k.startswith("screw_tabL"):
            x, y = fix[k].Center().x, fix[k].Center().y
            wlidL = wlidL.cut(cyl((x, y, tab_d0 - 1), (0, 0, 1), 1.7, 10)).cut(cq.Solid.makeCone(1.7, 3.0, 1.3, V(x, y, A_TOP - 1.3), V(0, 0, 1)))
    shellL, wlidL = one(shellL, "wing base"), one(wlidL, "wing lid")
    v = BA.vol_common(cellw, shellL) + BA.vol_common(cellw, wlidL)
    print("wing pack worst vs base at", [(round(q.Volume(), 2), [round(c, 1) for c in (q.BoundingBox().xmin, q.BoundingBox().xmax, q.BoundingBox().ymin, q.BoundingBox().ymax, q.BoundingBox().zmin, q.BoundingBox().zmax)]) for q in cellw.intersect(shellL).Solids()][:6])
    check("wing pack at its TEDx worst case (111.6 x 72.5 x 39.6) clear of the wing's base and lid", v < 0.01, f"{v:.2f} mm3")
    for sgn, n in ((1, "L"), (-1, "R")):
        m = (lambda s: s) if sgn > 0 else (lambda s: s.mirror("YZ"))
        wings[f"bshell_{n}"], wings[f"lid_b{n}"], wings[f"bcell_{n}"], wings[f"btarget_{n}"] = m(shellL), m(wlidL), m(cell), m(target)
    v = sum(BA.vol_common(a, b) for a in (shellL, wlidL) for b in (base, lid, gasket))
    check("wing clear of A when home", v < 0.01, f"{v:.2f} mm3")
    v = sum(BA.vol_common(fix[k], b) for k in fix if k.startswith("screw_tabL") for b in (base, wlidL)) + sum(BA.vol_common(fix[k], b) for k in fix if k.startswith("screw_lid") for b in (base, lid, gasket))
    check("screws clear of the parts they pass through", v < 0.05, f"{v:.2f} mm3")
    wb = shellL.BoundingBox()
    size = dict(kit_wide=round(2 * wb.xmax, 1), kit_tall=round(Y_TOP - Y_BOT, 1), hang=round(PV.YB - Y_BOT, 1), A_back=round(A_TOP, 2), wing_back=round(WING_TOP, 2), A_wide=2 * A_HALF,
                board_mm2=round(BRD_AREA), kit_Wh=199, tedx=dict(kit_wide=305.8, kit_tall=179.6, hang=31.6, A_back=80.0, wing_back=56.9, kit_Wh=230))
    check("size", True, json.dumps(size))
    if dish_d is not None:
        half = box(0, 400, -400, 100, -100, 100)
        halves = [("A base, +x side", base.intersect(half)), ("A base, -x side (mirrored)", base.mirror("YZ").intersect(half)), ("wing, home", shellL), (f"wing, {GAP_ON:.0f} mm out", shellL.translate(V(GAP_ON, 0, 0)))]
        for nm, part in halves:
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"{nm} vs the dish STEP: no interference", v < 0.05, f"{v:.2f} mm3, gap {g:.2f} mm")
        slide = []
        for dy in (-2.5, -5.0, -8.0, -12.0, -16.0, -20.0, -25.0):
            for nm, part in halves[:2]:
                v = BA.vol_common(part.translate(V(0, dy, 0)), dish_d)
                if v > 0.05:
                    slide.append(f"{nm} at {-dy:.1f}: {v:.1f} mm3")
        check("A slides on along the dish from 25 mm short (7 positions, both sides)", not slide, "; ".join(slide) or "clear")
        if adapter is not None:
            lifts = {dz: round(max(BA.vol_common(p.translate(V(0, 0, dz)), dish_d) for _, p in halves[:2]), 1) for dz in (0.8, 1.6, 2.0, 3.0)}   # several lifts: OCC sometimes returns 0 for one of them
            check("once home A cannot lift off: lifted away from the dish it runs into the lips", sum(v > 5.0 for v in lifts.values()) >= 3, f"overlap in mm3 by lift in mm: {lifts}")
            v = BA.vol_common(adapter, base)
            check("latch plate clear of A's base", v < 0.05, f"{v:.2f} mm3")
    plugs = PV.starlink_plugs()
    v = BA.vol_common(plugs, base)
    check("Starlink plugs clear of A", v < 0.01, f"{v:.2f} mm3")

    # ---- export: every part in the true dish frame
    out = V2 / "out" / "step" / "kit"
    out.mkdir(parents=True, exist_ok=True)
    printed = dict(A_base=base, A_lid=lid, A_gasket=gasket, wing_L_base=wings["bshell_L"], wing_L_lid=wings["lid_bL"], wing_R_base=wings["bshell_R"], wing_R_lid=wings["lid_bR"])
    if adapter is not None:
        printed["latch_plate"] = adapter
    comp = lambda d: cq.Compound.makeCompound(list(d.values()))
    ref = dict(ref_battery_A=inner["battery"], ref_pack_L=wings["bcell_L"], ref_pack_R=wings["bcell_R"], ref_pi_stack=comp({k: v for k, v in inner.items() if k.startswith("pi_") and k != "pi_plug_room"}),
               ref_board=comp({k: v for k, v in inner.items() if k.startswith("board")}), ref_ports=comp({k: v for k, v in ports.items() if k != "port_grommet"}), ref_grommet=ports["port_grommet"],
               ref_docks=comp({**docks, "tL": wings["btarget_L"], "tR": wings["btarget_R"]}), ref_screws=comp(fix), ref_starlink_plugs=plugs)
    for k, s in {**printed, **ref}.items():
        cq.exporters.export(cq.Workplane(obj=BA.to_dish(s)), str(out / f"{k}.step"))
    allp = dict(base=base, lid=lid, gasket=gasket, plugs=plugs, **inner, **ports, **docks, **fix, **wings)
    if adapter is not None:
        allp["adapter"] = adapter
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([BA.to_dish(s) for k, s in allp.items() if k != "pi_plug_room"])), str(V2 / "out" / "step" / "kit_assembly.step"))
    vols = {k: round(s.Volume() / 1000, 1) for k, s in printed.items()}
    (V2 / "state" / "kit_checks.json").write_text(json.dumps(dict(size=size, printed_cm3=vols, checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print("printed volumes, cm3:", vols)
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    for c in fails:
        print("FAIL", c["name"], c["value"])
    if "--no-render" not in FLAGS:
        import prelim_trap_render as R
        G, T, ST = (0.17, 0.18, 0.20), (0.55, 0.56, 0.59), (0.62, 0.63, 0.65)
        R.COL.update(base=G, lid=(0.13, 0.14, 0.16), gasket=(0.8, 0.3, 0.2), adapter=(0.3, 0.3, 0.32), screw=ST)
        R.SUB.update(port_gland=(0.1, 0.1, 0.1), port_m8=ST, port_button=ST, port_buttoncap=ST, port_buttonring=(0.75, 0.9, 1.0), port_vent=(0.1, 0.1, 0.1), port_grommet=(0.1, 0.1, 0.1))
        for n in "LR":
            R.SUB.update({f"bshell_{n}": T, f"lid_b{n}": T, f"bcell_{n}": (0.23, 0.44, 0.71), f"btarget_{n}": (0.85, 0.65, 0.1), f"dock_spring{n}": (0.85, 0.65, 0.1), f"dock_carrier{n}": (0.1, 0.45, 0.2)})
        R.render(allp, dish, V2 / "out" / "views", A_IN, prefix="kit")
        R.extra_shots(allp, dish, V2 / "out" / "views", "kit")


if __name__ == "__main__":
    main()
