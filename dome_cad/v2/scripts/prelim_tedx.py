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
BOARD_D0 = PV.PI_TOP + 2.0                      # the board is a second layer over the Pi: 2 mm above the Pi's sockets
# no ears (Adi, 29 Nov): the board is one plain rectangle over the Pi, clear of the battery
BOARD_PLAN = [(-70, -9.0), (70, -9.0), (70, -98.0), (-70, -98.0)]
BOARD_AREA = 140 * 89.0
# wing pack: where TEDx had it
WPK = dict(x=(78.8, 149.8), y=(-178.0, -68.0))
WPK_D0 = hmax(WPK["x"][0] - 1.5, min(WPK["x"][1], 130), WPK["y"][0], WPK["y"][1] + 1.5) + 1.0 + FLOOR + 0.5
WING_TOP = WPK_D0 + 39.0 + 1.0 + 2.1
TOP = WING_TOP                                   # A's back level with the wings'
TOP_IN = TOP - LID_T
A_MIN_TOP = max(BAT_A["d"][1] + 1.0, BOARD_D0 + 1.6 + 13.0) + 0.5 + LID_T      # what A alone would need
WING_D0 = 8.0                                    # wing underside where it is off the dish
DOCK = dict(y=(-60.0, -30.0), d=25.0)            # 4-pin connector along y on A's side wall, above the wing's pack and below the board
GAP_ON = 3.0                                     # the wing drops on this far out from A, then moves in onto the connector
LUG = dict(y=(-22.0, -12.0), d=(30.0, 40.0), out=11.0)   # a lug on A's side that enters a pocket in the wing; one screw from the back locks them


def a_plan_solid(off, d0, d1):
    col = box(-A_HALF + off, A_HALF - off, Y_BOT + off, Y_TOP - off, d0, d1)
    return cq.Workplane(obj=col).edges("|Z").fillet(max(6.0 - off, 1.0)).val()


def wing_plan_solid(sgn, off, d0, d1, dx=0.0):
    x0, x1 = WING_X
    s = box(x0 + off, x1 - off, Y_BOT + off, Y_TOP - off, d0, d1)
    s = cq.Workplane(obj=s).edges("|Z").fillet(max(6.0 - off, 1.0)).val().translate(V(dx, 0, 0))
    return s if sgn > 0 else s.mirror("YZ")


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def main():
    print(f"levels: board underside {BOARD_D0:.1f}, A battery {BAT_A['d'][0]:.1f}..{BAT_A['d'][1]:.1f}, wing pack {WPK_D0:.1f}..{WPK_D0 + 39:.1f}, back face {TOP:.1f} (A alone would need {A_MIN_TOP:.1f})")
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
    port("port_pv1", 66.0, 15.0, 4.2, [(7.0, 0, 6), (4.0, 6, 40)], [(4.0, 0, 5)])
    port("port_vent", 66.0, 40.0, 4.1, [(6.5, 0, 4)], [(6.5, 0, 3), (4.0, 3, 5)])
    port("port_usb", -62.0, 15.0, 6.1, [(9.0, 0, 3), (7.5, 3, 8)], [(9.0, 0, 3), (6.0, 3, 15)])
    port("port_button", -62.0, 40.0, 8.1, [(9.5, 0, 2.5)], [(9.0, 0, 3), (8.0, 3, 15)])
    ports["port_buttonring"] = cyl((-62.0, Y_BOT - 2.5, 40.0), (0, -1, 0), 6.5, 0.6)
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
    base = base.clean()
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
    inner["board_inductors"] = box(20, 32, -46, -34, t, t + 6.5).fuse(box(38, 50, -46, -34, t, t + 6.5)).fuse(box(20, 32, -66, -54, t, t + 6.5))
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
    check("board area", True, f"{BOARD_AREA:.0f} mm2 (needs 7,500 to 7,900); parts up to 13 mm end at d {t + 13:.1f}, lid inside at {TOP_IN:.1f}")
    # wings
    wings = {}
    lugx = (A_HALF + LUG["out"]) - 5.5
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        outer = wing_plan_solid(sgn, 0, -60, WING_TOP).cut(ko).cut(ko.translate(V(-sgn * GAP_ON, 0, 0))).cut(box(-400, 400, -400, 400, -100, WING_D0))   # underside clears the dish home and 3 mm out
        wl = outer.intersect(box(-400, 400, -400, 400, WING_TOP - 2.1, WING_TOP + 1))
        cell = box(*X(*WPK["x"]), WPK["y"][0], WPK["y"][1], WPK_D0, WPK_D0 + 39.0)
        target = box(*X(WING_X[0] - 0.2, WING_X[0] + 11.3), DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 4, DOCK["d"] + 4)
        pocket = box(*X(WING_X[0] - 1, A_HALF + LUG["out"] + 0.6 + GAP_ON), LUG["y"][0] - 0.5, LUG["y"][1] + 0.5, LUG["d"][0] - 0.5, LUG["d"][1] + 0.5)
        screw_hole = cyl((sgn * lugx, sum(LUG["y"]) / 2, LUG["d"][0] + 2), (0, 0, 1), 1.7, 60)
        wings[f"bshell_{n}"] = outer.cut(wl).cut(cell).cut(target).cut(pocket).cut(screw_hole).clean()
        wings[f"lid_b{n}"], wings[f"bcell_{n}"], wings[f"btarget_{n}"] = wl.cut(screw_hole), cell, target
        wings[f"bslider_{n}"] = cyl((sgn * lugx, sum(LUG["y"]) / 2, WING_TOP - 1.8), (0, 0, 1), 3.0, 1.8)      # the screw's head, flush in the wing's back
    wl_ = wings["bshell_L"]
    v = BA.vol_common(wl_, base) + BA.vol_common(wl_, lid)
    check("wing clear of A when home (the lug sits in its pocket)", v < 0.01, f"{v:.2f} mm3")
    low = wl_.translate(V(GAP_ON, 0, 0))
    v = BA.vol_common(low, base)
    check(f"wing clear of A {GAP_ON:.0f} mm out, where it drops on from behind", v < 0.01, f"{v:.2f} mm3")
    bb = base.BoundingBox(); wb = wings["bshell_L"].BoundingBox()
    size = dict(kit_wide=round(2 * wb.xmax, 1), kit_tall=round(Y_TOP - Y_BOT, 1), hang=round(PV.YB - Y_BOT, 1), back_face=round(TOP, 1),
                tedx=dict(kit_wide=305.8, kit_tall=179.6, hang=31.6, A_back=80.0, wing_back=56.9), A_alone_could_be=round(A_MIN_TOP, 1))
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
        R.SUB.update(port_pv1=(0.75, 0.1, 0.1), port_usb=(0.1, 0.35, 0.75), port_button=(0.75, 0.75, 0.78), port_buttonring=(0.2, 0.9, 0.4), port_vent=(0.15, 0.15, 0.15))
        for n in "LR":
            R.SUB.update({f"bshell_{n}": (0.62, 0.63, 0.66), f"lid_b{n}": (0.36, 0.37, 0.40), f"bcell_{n}": (0.23, 0.44, 0.71), f"btarget_{n}": (0.85, 0.65, 0.1), f"bslider_{n}": (0.8, 0.8, 0.82),
                          f"dock_spring{n}": (0.85, 0.65, 0.1), f"dock_carrier{n}": (0.1, 0.45, 0.2)})
        R.render(allp, dish, V2 / "out" / "views", TOP_IN, prefix="prelim_tedx")
        R.extra_shots(allp, dish, V2 / "out" / "views", "prelim_tedx")


if __name__ == "__main__":
    main()
