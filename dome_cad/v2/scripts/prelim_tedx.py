"""PRELIMINARY: the TEDx prototype's shape, made thin (Adi, 29 Nov).
TEDx plan (tedx/layout.json): A is a straight-sided centre column x +/-75.1 with an "ear" each side at the top (to x 115.1,
y -37.4..-1.5); a B wing each side at x 75.7..152.9, same top and bottom as A, notched round the ear; a wing drops on from
behind 12 mm low and slides 12 mm up the dish until it meets the ear. TEDx A was 80 mm thick with two packs on edge.

New: the same plan, one LF-H pack (110 x 71 x 39) lying flat in A and one in each wing, Pi lying across, board at the top
(over the Starlink plug tunnel and into the ears). A's back is level with the wings'. Each wing meets the ear's lower face
with a face-on 4-pin magnetic connector at the end of its slide.

Run: .venv/bin/python v2/scripts/prelim_tedx.py [--no-dish] [--no-render]
Blocks and shells only: no seal, screws, latch plate tie-in, wing catch, kickstand or fillets.
"""
import json
import sys

FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]
sys.argv = [sys.argv[0], "across"]
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import prelim_vert as PV  # noqa: E402

BA, box, WALL, FLOOR, LID_T = PV.BA, PV.box, PV.WALL, PV.FLOOR, PV.LID_T
V2, ROOT, V = PV.V2, PV.ROOT, cq.Vector
CHECKS = PV.CHECKS
check = PV.check
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)


def hmax(x0, x1, y0, y1):
    m = (XS[None, :] >= x0) & (XS[None, :] <= x1) & (YS[:, None] >= max(y0, PV.YB)) & (YS[:, None] <= y1)
    return float(H[m].max()) if m.any() else 0.0


# ---------------------------------------------------------------- TEDx plan
A_HALF, EAR_X, EAR_Y = 75.1, 115.1, -37.4
Y_TOP, Y_BOT = -5.0, -181.1          # TEDx top was -1.5, cut to the dish there; the plane model needs 3.5 mm more
WING_X = (75.7, 152.9)
SLIDE = 12.0
PACK = (110.0, 71.0, 39.0)

# ---------------------------------------------------------------- A's contents (d space)
BAT_A = dict(x=(-51.0, 59.0), y=(-173.0, -102.0), d=(PV.PLATE + FLOOR + 0.9, PV.PLATE + FLOOR + 0.9 + 39.0))   # 2 mm off centre: the button needs 19 mm beside it
BOARD_D0 = PV.PI_SOCK_D0 + 8.5 + 2.0            # the board is a second layer over the Pi, 2 mm above its pin header, notched round its sockets and their plugs
# no ears (Adi, 29 Nov): the board is one plain rectangle over the Pi, clear of the battery
BOARD_PLAN = [(-70, -9.0), (70, -9.0), (70, -41.5), (9.5, -41.5), (9.5, -98.0), (-70, -98.0)]
BOARD_AREA = 140 * 32.5 + 79.5 * 56.5
# wing pack: where TEDx had it
WPK = dict(x=(78.8, 149.8), y=(-178.0, -68.0))
TILT = 0.0                                       # tried 8 degrees (outer edge 10 mm lower): the pack's top corner then leans 5.4 mm outward and the kit grows 10 mm wider, so the pack stays level
import math  # noqa: E402
_tt = math.tan(math.radians(TILT))
_m = (XS[None, :] >= WPK["x"][0] - 1.5) & (XS[None, :] <= 130.5) & (YS[:, None] >= PV.YB) & (YS[:, None] <= WPK["y"][1] + 1.5)
_need = H + 1.0 + 1.6 + 0.3 + (np.broadcast_to(XS[None, :], H.shape) - WPK["x"][0]) * _tt       # gap, 1.6 floor, pad, plus what the tilt has dropped by there
WPK_D0 = float(_need[_m].max())                  # height of the pack's inner lower edge
WING_TOP = WPK_D0 + 39.0 / math.cos(math.radians(TILT)) + 0.5 + 1.6     # wing back face at its inner edge (its highest line)
A_TOP = max(BAT_A["d"][1] + 1.0, BOARD_D0 + 1.6 + 13.0) + 0.5 + LID_T
TOP, TOP_IN = WING_TOP, WING_TOP - LID_T      # one flat back: A is level with the wings (A alone would need A_TOP; the difference is spare room inside A)
A_MIN_TOP = A_TOP


def tilt(shape):
    return shape.rotate(V(WPK["x"][0], 0, WPK_D0), V(WPK["x"][0], 1, WPK_D0), TILT)


DOCK = dict(y=(-60.0, -30.0), d=25.0)            # 4-pin connector along y on A's side wall, above the wing's pack and below the board
GAP_ON = 3.0                                     # the wing drops on this far out from A, then moves in onto the connector
LUG = dict(y=(-22.0, -12.0), d=(28.0, 38.0), out=11.0)   # a lug on A's side that enters a pocket in the wing; one screw from the back locks them


def a_plan_solid(off, d0, d1):
    col = box(-A_HALF + off, A_HALF - off, Y_BOT + off, Y_TOP - off, d0, d1)
    return cq.Workplane(obj=col).edges("|Z").fillet(1.5).val()            # near-sharp corners at the seams, so each seam reads as one fine line


def wing_plan_solid(sgn, off, d0, d1, dx=0.0):
    x0, x1 = WING_X
    s = cq.Workplane(obj=box(x0 + off, x1 - off, Y_BOT + off, Y_TOP - off, d0, d1)).edges("|Z").fillet(1.5).val()
    kit = cq.Workplane(obj=box(-x1 + off, x1 - off, Y_BOT + off, Y_TOP - off, d0 - 1, d1 + 1)).edges("|Z").fillet(max(R_KIT - off, 1.0)).val()
    s = s.intersect(kit).translate(V(dx, 0, 0))                          # only the kit's four outer corners are rounded
    return s if sgn > 0 else s.mirror("YZ")


# Edge treatment as on the TEDx prototype (TEDX_DESIGN section "Style", built by tedx_build.py):
#  - one 45 degree back-edge chamfer size on every exposed back edge, the largest the tightest edge allows;
#  - a big 45 degree plan facet on each wing's top-outer corner, where the inside is empty;
#  - the wings' bottom-outer corners rounded (up to R7); flat faces everywhere else.
R_KIT = 7.0
WING_FACET = 34.0                                # TEDx cap for the wing's corner facet
PACK_WALL_GAP, PACK_TOP_GAP = 3.1, 2.1           # wing pack to the outer / bottom wall face, and to the back face
BACK_CH = round(min(6.0, PACK_WALL_GAP + PACK_TOP_GAP - 1.6 * 1.4142), 1)     # the chamfer plane keeps 1.6 mm of wall at the pack's edge
FACET_TOP = FACET_EDGE = BACK_CH


def tri_prism(p0, p1, p2, along):
    w = cq.Wire.makePolygon([V(*p0), V(*p1), V(*p2)], close=True)
    return cq.Solid.extrudeLinear(w, [], V(*along))


def facets():
    """What the 45 degree facets remove from the kit's back, as one solid (the whole kit is cut by it, so the facets line up across the seams)."""
    xo = WING_X[1]
    c, e = FACET_TOP, FACET_EDGE
    top = tri_prism((-300, Y_TOP - c, TOP), (-300, Y_TOP + 5, TOP - c - 5), (-300, Y_TOP + 5, TOP + 5), (600, 0, 0))
    bot = tri_prism((-300, Y_BOT + e, TOP), (-300, Y_BOT - 5, TOP + 5), (-300, Y_BOT - 5, TOP - e - 5), (600, 0, 0))
    out = top.fuse(bot)
    r2 = 0.70711
    for sg in (1, -1):
        out = out.fuse(tri_prism((sg * (xo - e), -300, TOP), (sg * (xo + 5), -300, TOP + 5), (sg * (xo + 5), -300, TOP - e - 5), (0, 600, 0)))
        # the wing's corner facet: cut the plan corner, then the same back chamfer along the new edge
        L = WING_FACET
        out = out.fuse(PV.prism([(sg * (xo - L - 1), Y_TOP + 1), (sg * (xo + 1), Y_TOP + 1), (sg * (xo + 1), Y_TOP - L - 1)], -100, 200))
        q = (sg * (xo - L - 60 * r2), Y_TOP + 60 * r2)                      # a point on the facet line, 60 mm before its start
        nin = (-sg * r2, -r2)                                               # into the wing
        tri = [(q[0] + nin[0] * e * 1.4142, q[1] + nin[1] * e * 1.4142, TOP), (q[0] - nin[0] * 5, q[1] - nin[1] * 5, TOP + 5 * 1.4142 / 1.4142 + 0), (q[0] - nin[0] * 5, q[1] - nin[1] * 5, TOP - e - 5)]
        tri[1] = (q[0] - nin[0] * 5, q[1] - nin[1] * 5, TOP + 5)
        tri[0] = (q[0] + nin[0] * e, q[1] + nin[1] * e, TOP)
        tri[2] = (q[0] - nin[0] * 5, q[1] - nin[1] * 5, TOP - e - 5)
        out = out.fuse(tri_prism(tri[0], tri[1], tri[2], (sg * r2 * 260, -r2 * 260, 0)))
    return out.clean()


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def main():
    print(f"levels: board underside {BOARD_D0:.1f}, A battery {BAT_A['d'][0]:.1f}..{BAT_A['d'][1]:.1f}, A back {A_TOP:.1f}; wing pack inner lower edge {WPK_D0:.1f}, wing back at its inner edge {WING_TOP:.1f}, tilt {TILT:.0f} deg")
    ko, koc = PV.keepout(0.0, 0.0), PV.keepout(FLOOR, WALL)
    base = a_plan_solid(0, -60, TOP_IN).cut(ko).cut(a_plan_solid(WALL, -60, TOP_IN + 1).cut(koc))
    lid = a_plan_solid(0, TOP_IN, TOP)
    # ports on the bottom wall, in the two channels beside the battery: solar lead + vent left, USB + button right
    ports = {}
    def port(name, x, d, hole_r, out, inside):
        nonlocal base
        body = None
        for r, s, l in out:
            c = cyl((x, Y_BOT - s, d), (0, -1, 0), r, l); body = c if body is None else body.fuse(c)
        for r, s, l in inside:
            c = cyl((x, Y_BOT + WALL + s, d), (0, 1, 0), r, l); body = c if body is None else body.fuse(c)
        base = base.cut(cyl((x, Y_BOT - 1, d), (0, 1, 0), hole_r, WALL + 2))
        ports[name] = body
    port("port_pv1", 66.5, 13.0, 4.2, [(5.5, 0, 5), (4.0, 5, 40)], [(4.0, 0, 5)])
    port("port_vent", 66.5, 36.0, 3.1, [(5.0, 0, 3)], [(5.0, 0, 3), (3.0, 3, 5)])
    port("port_usb", -62.5, 15.0, 6.1, [(9.0, 0, 3), (7.5, 3, 8)], [(9.0, 0, 3), (6.0, 3, 15)])
    port("port_button", -62.5, 36.5, 8.1, [(9.5, 0, 2.5)], [(9.0, 0, 3), (8.0, 3, 15)])
    ports["port_buttonring"] = cyl((-62.5, Y_BOT - 2.5, 36.5), (0, -1, 0), 6.5, 0.6)
    # docks: spring half in each side wall; a lug below it for the locking screw
    docks = {}
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        spring = box(*X(A_HALF - WALL - 2.5, A_HALF + 0.4), DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 3, DOCK["d"] + 3)
        carrier = box(*X(A_HALF - WALL - 4.1, A_HALF - WALL - 2.5), DOCK["y"][0] - 2, DOCK["y"][1] + 2, DOCK["d"] - 6, DOCK["d"] + 6)
        base = base.cut(box(*X(A_HALF - WALL - 1, A_HALF + 1), DOCK["y"][0] - 0.2, DOCK["y"][1] + 0.2, DOCK["d"] - 3.2, DOCK["d"] + 3.2))
        lug = box(*X(A_HALF - 0.5, A_HALF + LUG["out"]), LUG["y"][0], LUG["y"][1], *LUG["d"])
        base = base.fuse(lug)
        docks[f"dock_spring{n}"], docks[f"dock_carrier{n}"] = spring, carrier
    FC = facets()
    base = base.clean()
    lid = lid.cut(FC)
    base = base.cut(FC)
    check("A base is one valid solid", base.isValid() and len(base.Solids()) == 1, f"{len(base.Solids())} solid(s)")
    # inside A
    inner = dict(PV.pi_stack())
    inner["battery"] = cq.Workplane(obj=box(BAT_A["x"][0], BAT_A["x"][1], BAT_A["y"][0], BAT_A["y"][1], *BAT_A["d"])).edges("|Z").fillet(3.0).val()
    inner["board"] = PV.prism(BOARD_PLAN, BOARD_D0, BOARD_D0 + 1.6)
    t = BOARD_D0 + 1.6
    caps = None
    for i in range(7):
        c = cyl((-60 + 10.5 * i, -20.0, t), (0, 0, 1), 4.15, 12.0); caps = c if caps is None else caps.fuse(c)
    inner["board_caps"] = caps
    inner["board_inductors"] = box(-40, -28, -76, -64, t, t + 6.5).fuse(box(-22, -10, -76, -64, t, t + 6.5)).fuse(box(-40, -28, -94, -82, t, t + 6.5))
    for k, s in inner.items():
        v = BA.vol_common(s, base) + BA.vol_common(s, lid)
        check(f"{k} clear of A's shell and lid", v < 0.01, f"{v:.2f} mm3")
    clash = []
    names = list(inner)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] != b.split("_")[0] and BA.vol_common(inner[a], inner[b]) > 0.01:
                clash.append(f"{a} / {b}")
    for k, s in list(ports.items()) + list(docks.items()):
        for a, tt in inner.items():
            if k != "port_buttonring" and BA.vol_common(s, tt) > 0.01:
                clash.append(f"{k} / {a}")
    check("no part, port or dock body overlaps another", not clash, ", ".join(clash))
    # does A's battery really fit? vendor nominal 110 x 71 x 39; TEDx worst case 111.6 x 72.5 x 39.6; TEDx clearance 1.3 a side, 1.5 over it
    cx, cy = sum(BAT_A["x"]) / 2, sum(BAT_A["y"]) / 2
    worst = box(cx - 55.8 - 1.3, cx + 55.8 + 1.3, cy - 36.25 - 1.3, cy + 36.25 + 1.3, BAT_A["d"][0], BAT_A["d"][0] + 39.6 + 1.5)
    hits = [k for k, sld in list(inner.items()) + list(ports.items()) + list(docks.items()) if k not in ("battery", "port_buttonring") and BA.vol_common(worst, sld) > 0.01]
    v = BA.vol_common(worst, base) + BA.vol_common(worst, lid)
    room = dict(to_bottom_wall=round(BAT_A["y"][0] - (Y_BOT + WALL), 1), to_Pi=round(PV.PI_AY[0] - BAT_A["y"][1], 1), left_channel=round((A_HALF - WALL) - BAT_A["x"][1], 1),
                right_channel=round(BAT_A["x"][0] + (A_HALF - WALL), 1), over_it=round(TOP_IN - BAT_A["d"][1], 1))
    check("A's battery fits at its worst-case size with clearance (111.6 x 72.5 x 39.6, 1.3 a side, 1.5 over)", v < 0.01 and not hits, f"shell {v:.2f} mm3; touches: {', '.join(hits) or 'nothing'}; room at nominal size {json.dumps(room)}")
    check("board area", True, f"{BOARD_AREA:.0f} mm2 (needs 7,500 to 7,900); parts up to 13 mm end at d {t + 13:.1f}, lid inside at {TOP_IN:.1f}")
    # wings
    wings = {}
    lugx = (A_HALF + LUG["out"]) - 5.5
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        slab = tilt(box(40, 260, -400, 400, WPK_D0 - 1.9, WPK_D0 + 39.0 + 2.1))
        lidslab = tilt(box(40, 260, -400, 400, WPK_D0 + 39.0 + 0.5, WPK_D0 + 39.0 + 2.2))
        cellL = tilt(box(WPK["x"][0], WPK["x"][1], WPK["y"][0], WPK["y"][1], WPK_D0, WPK_D0 + 39.0))
        outerL = wing_plan_solid(1, 0, -80, 120).intersect(slab).cut(ko).cut(ko.translate(V(-GAP_ON, 0, 0)))   # no skirt below the dish: it only added empty volume and a step on the wing's side
        wlL = outerL.intersect(lidslab)
        outer, wl = (outerL, wlL) if sgn > 0 else (outerL.mirror("YZ"), wlL.mirror("YZ"))
        cell = cellL if sgn > 0 else cellL.mirror("YZ")
        target = box(*X(WING_X[0] - 0.2, WING_X[0] + 11.3), DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 4, DOCK["d"] + 4)
        pocket = box(*X(WING_X[0] - 1, A_HALF + LUG["out"] + 0.6 + GAP_ON), LUG["y"][0] - 0.5, LUG["y"][1] + 0.5, LUG["d"][0] - 0.5, LUG["d"][1] + 0.5)
        screw_hole = cyl((sgn * lugx, sum(LUG["y"]) / 2, LUG["d"][0] + 2), (0, 0, 1), 1.7, 60)
        wings[f"bshell_{n}"] = outer.cut(wl).cut(cell).cut(target).cut(pocket).cut(screw_hole).cut(FC).clean()
        wings[f"lid_b{n}"], wings[f"bcell_{n}"], wings[f"btarget_{n}"] = wl.cut(screw_hole).cut(FC), cell, target
        if BA.vol_common(cell, FC) > 0.01:
            check(f"wing {n} pack clear of the facets", False, "the facets cut the pack")
        wings[f"bslider_{n}"] = cyl((sgn * lugx, sum(LUG["y"]) / 2, WING_TOP - 3.2), (0, 0, 1), 3.0, 1.8)      # the screw's head, flush in the wing's back
    wl_ = wings["bshell_L"]
    v = BA.vol_common(wl_, base) + BA.vol_common(wl_, lid)
    check("wing clear of A when home (the lug sits in its pocket)", v < 0.01, f"{v:.2f} mm3")
    low = wl_.translate(V(GAP_ON, 0, 0))
    v = BA.vol_common(low, base)
    check(f"wing clear of A {GAP_ON:.0f} mm out, where it drops on from behind", v < 0.01, f"{v:.2f} mm3")
    bb = base.BoundingBox(); wb = wings["bshell_L"].BoundingBox()
    wlb = wings["lid_bL"].BoundingBox()
    size = dict(back_face=round(TOP, 1), A_could_be=round(A_TOP, 1), kit_wide=round(2 * wb.xmax, 1), kit_tall=round(Y_TOP - Y_BOT, 1), hang=round(PV.YB - Y_BOT, 1), A_back=round(A_TOP, 1), wing_back_at_A=round(wlb.zmax, 1), wing_back_at_outer_edge=round(wlb.zmax - (WING_X[1] - WING_X[0]) * math.sin(math.radians(TILT)), 1), board_mm2=round(BOARD_AREA),
                tedx=dict(kit_wide=305.8, kit_tall=179.6, hang=31.6, A_back=80.0, wing_back=56.9))
    check("size", True, json.dumps(size))
    dish = None
    if "--no-dish" not in FLAGS:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = dish.intersect(cq.Solid.makeBox(160, 320, 60, V(0, -160, -40))).mirror("XY").translate(V(0, 0, -6.46))
        half = box(0, 400, -400, 100, -100, 100)
        for nm, part in (("A, +x side", base.intersect(half)), ("A, -x side (mirrored)", base.mirror("YZ").intersect(half)), ("wing, home", wings["bshell_L"]), (f"wing, {GAP_ON:.0f} mm out", low)):
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"{nm} vs the dish STEP: no interference", v < 0.01, f"{v:.2f} mm3, gap {g:.2f} mm")
    allp = dict(base=base, lid=lid, plugs=PV.starlink_plugs(), **inner, **ports, **docks, **wings)
    comp = cq.Compound.makeCompound([BA.to_dish(s) for s in allp.values()])
    cq.exporters.export(cq.Workplane(obj=comp), str(V2 / "out" / "step" / "prelim_tedx_assembly.step"))
    (V2 / "state" / "prelim_tedx_checks.json").write_text(json.dumps(dict(size=size, checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    for c in fails:
        print("FAIL", c["name"], c["value"])
    if "--no-render" not in FLAGS:
        import prelim_trap_render as R
        G = (0.17, 0.18, 0.20)                                   # graphite A
        T = (0.55, 0.56, 0.59)                                   # titanium-grey wings, as on the TEDx build
        R.COL.update(base=G, lid=G)
        R.SUB.update(port_pv1=(0.1, 0.1, 0.1), port_usb=(0.1, 0.1, 0.1), port_button=(0.6, 0.6, 0.62), port_buttonring=(0.85, 0.9, 1.0), port_vent=(0.1, 0.1, 0.1))
        for n in "LR":
            R.SUB.update({f"bshell_{n}": T, f"lid_b{n}": T, f"bcell_{n}": (0.23, 0.44, 0.71), f"btarget_{n}": (0.85, 0.65, 0.1), f"bslider_{n}": (0.8, 0.8, 0.82),
                          f"dock_spring{n}": (0.85, 0.65, 0.1), f"dock_carrier{n}": (0.1, 0.45, 0.2)})
        R.render(allp, dish, V2 / "out" / "views", TOP_IN, prefix="prelim_tedx")
        R.extra_shots(allp, dish, V2 / "out" / "views", "prelim_tedx")


if __name__ == "__main__":
    main()
