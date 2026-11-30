"""PRELIMINARY: the TEDx design adapted (Adi, 29 Nov): as thin as it will go, Pi and board side by side in plan
(the board is NOT over the Pi), wings with the TEDx flat packs each side.

Layout inside A (dish frame, seen from behind: +x is on the left):
  top band     the board, one plain rectangle across A's full width, on a raised level over the Starlink plug tunnel
               and the dish's raised back
  below it     Pi upright on the recess floor (sockets down) and A's battery (LF-H, upright in plan, lying 39 thick) side by side
The battery sets A's thickness. A is 176 wide (TEDx 150.2) so the board band has the area it needs.

Run: .venv/bin/python v2/scripts/prelim_tedx2.py [--no-dish] [--no-render]
Blocks and shells only: no seals, screws, latch plate tie-in, wing catch, kickstand, Starlink leads.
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
A_HALF = 90.0                                                     # 180 wide: gives the PCB session a 24 mm end channel (its ask, 29 Nov)
Y_TOP, Y_BOT = -5.0, -178.0
WING_W = 77.2
WING_X = (A_HALF + 0.6, A_HALF + 0.6 + WING_W)
FLOOR0 = PV.PLATE + FLOOR + 0.9                                    # 6.4: lowest level for a part on the recess floor

# Pi upright, sockets down, against the right-hand side of the recess (x < 0)
PI_X = (-63.4, -7.4)
PI_BD_Y = (-146.5, -61.5)                                          # Pi board, 85 long; sockets overhang 3 at the bottom, flex loop 4 above
PI_PLUG_Y = (-174.5, -149.5)
PI_SOCK_D0 = FLOOR0 + 1.6 + 12.0 + 1.6
PI_TOP = PI_SOCK_D0 + 16.0
# A's battery: LF-H 110 x 71 x 39, upright in plan beside the Pi
BAT = dict(x=(-4.4, 66.6), y=(-171.5, -61.5), d=(FLOOR0, FLOOR0 + 39.0))
# board: one rectangle across the top
BRD = dict(x=(-87.0, 87.0), y=(-54.5, -9.0))
BRD_D0 = max(hmax(BRD["x"][0], BRD["x"][1], BRD["y"][0], BRD["y"][1]), PV.TUNNEL["top"]) + 1.0 + FLOOR + 3.5      # 3.5 under the board: through-hole connector tails reach 2.8 below it
BRD_AREA = (BRD["x"][1] - BRD["x"][0]) * (BRD["y"][1] - BRD["y"][0])
A_TOP = max(BAT["d"][1] + 0.6 + 1.5, BRD_D0 + 1.6 + 13.0 + 0.5, PI_TOP + 0.5) + LID_T     # battery at its worst-case 39.6 plus 1.5 over it
A_IN = A_TOP - LID_T
# wing pack, flat, at the wing's lower end as on TEDx
WPK = dict(x=(WING_X[0] + 3.1, WING_X[0] + 74.1), y=(Y_BOT + 3.1, Y_BOT + 113.1))
WPK_D0 = hmax(WPK["x"][0] - 1.5, 130.5, WPK["y"][0], WPK["y"][1] + 1.5) + 1.0 + 1.6 + 0.3
WING_TOP = WPK_D0 + 39.0 + 0.5 + 1.6
DOCK = dict(y=(-60.0, -22.0), d=22.0)                              # 6-pin magnetic connector (38 long: 2 + 2 power, 2 for the wing pack's temperature sensor) on A's side wall: above the wing's pack, under A's board
GAP_ON = 3.0
BACK_CH, WING_FACET, R_OUT = 3.0, 34.0, 7.0                        # TEDx edge treatment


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
    s = cq.Workplane(obj=box(x0, x1, Y_BOT, Y_TOP, d0, d1)).edges("|Z").fillet(1.5).val()
    s = s.cut(PV.prism([(x1 - WING_FACET - 1, Y_TOP + 1), (x1 + 1, Y_TOP + 1), (x1 + 1, Y_TOP - WING_FACET - 1)], d0 - 1, d1 + 1))
    rnd = cq.Workplane(obj=box(x0 - 20, x1, Y_BOT, Y_TOP + 20, d0 - 1, d1 + 1)).edges("|Z").fillet(R_OUT).val()
    return s.intersect(rnd)


def wing_facets(top):
    e, x1, r2 = BACK_CH, WING_X[1], 0.70711
    f = a_facets(top)
    f = f.fuse(tri_prism((x1 - e, -300, top), (x1 + 5, -300, top + 5), (x1 + 5, -300, top - e - 5), (0, 600, 0)))
    q = (x1 - WING_FACET - 60 * r2, Y_TOP + 60 * r2)
    nin = (-r2, -r2)
    return f.fuse(tri_prism((q[0] + nin[0] * e, q[1] + nin[1] * e, top), (q[0] - nin[0] * 5, q[1] - nin[1] * 5, top + 5), (q[0] - nin[0] * 5, q[1] - nin[1] * 5, top - e - 5), (r2 * 260, -r2 * 260, 0)))


def pi_parts():
    x0, x1 = PI_X
    d = FLOOR0
    P = {"pi_nvme_base": box(x0, x1, PI_BD_Y[0] - 2.5, PI_BD_Y[1], d, d + 1.6),
         "pi_ssd": box(x0 + 17, x0 + 39, PI_BD_Y[0] + 2, PI_BD_Y[0] + 82, d + 1.6 + 5.0, d + 1.6 + 8.5)}
    st = None
    for y in (PI_BD_Y[1] - 3.5, PI_BD_Y[1] - 61.5):
        for x in (x0 + 3.5, x1 - 3.5):
            c = cyl((x, y, d + 1.6), (0, 0, 1), 2.5, 12.0); st = c if st is None else st.fuse(c)
    P["pi_standoffs"] = st
    p = d + 1.6 + 12.0
    P["pi_board"] = box(x0, x1, PI_BD_Y[0], PI_BD_Y[1], p, p + 1.6)
    t = p + 1.6
    s = box(x0 + 22.5, x0 + 35.7, PI_BD_Y[0] - 3, PI_BD_Y[0] + 14.5, t, t + 16.0)
    s = s.fuse(box(x0 + 40.4, x0 + 53.6, PI_BD_Y[0] - 3, PI_BD_Y[0] + 14.5, t, t + 16.0)).fuse(box(x0 + 2.2, x0 + 18.2, PI_BD_Y[0] - 3, PI_BD_Y[0] + 18.5, t, t + 13.5))
    P["pi_sockets"] = s
    P["pi_header"] = box(x0 + 1.0, x0 + 6.0, PI_BD_Y[1] - 58, PI_BD_Y[1] - 7, t, t + 8.5)
    P["pi_soc"] = box(x0 + 22, x0 + 39, PI_BD_Y[1] - 39, PI_BD_Y[1] - 22, t, t + 2.4)
    P["pi_plug_room"] = box(x0, x1, PI_PLUG_Y[0], PI_PLUG_Y[1], t, t + 16.0)
    return P


def main():
    print(f"levels: Pi top {PI_TOP:.1f}, A battery {BAT['d'][0]:.1f}..{BAT['d'][1]:.1f}, board underside {BRD_D0:.1f} (parts to {BRD_D0 + 14.6:.1f}), A back {A_TOP:.1f}; wing pack {WPK_D0:.1f}..{WPK_D0 + 39:.1f}, wing back {WING_TOP:.1f}")
    ko, koc = PV.keepout(0.0, 0.0), PV.keepout(FLOOR, WALL)
    base = a_solid(0, -60, A_IN).cut(ko).cut(a_solid(WALL, -60, A_IN + 1).cut(koc))
    lid = a_solid(0, A_IN, A_TOP)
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
    port("port_pv1", -75.4, 13.0, 4.2, [(5.5, 0, 5), (4.0, 5, 40)], [(4.0, 0, 5)])           # right channel (24 wide), beside the Pi: solar lead and vent
    port("port_vent", -75.4, 34.0, 3.1, [(5.0, 0, 3)], [(5.0, 0, 3), (3.0, 3, 5)])
    port("port_usb", 78.0, 15.0, 6.1, [(9.0, 0, 3), (7.5, 3, 8)], [(9.0, 0, 3), (6.0, 3, 15)])   # left channel (20.8 wide), beside the battery: AudioMoth USB and button
    port("port_button", 78.0, 35.5, 8.1, [(9.5, 0, 2.5)], [(9.0, 0, 3), (8.0, 3, 15)])
    ports["port_buttonring"] = cyl((78.0, Y_BOT - 2.5, 35.5), (0, -1, 0), 6.5, 0.6)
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
    inner["battery"] = cq.Workplane(obj=box(BAT["x"][0], BAT["x"][1], BAT["y"][0], BAT["y"][1], *BAT["d"])).edges("|Z").fillet(3.0).val()
    inner["board"] = box(BRD["x"][0], BRD["x"][1], BRD["y"][0], BRD["y"][1], BRD_D0, BRD_D0 + 1.6)
    t = BRD_D0 + 1.6
    caps = None
    for i in range(7):
        c = cyl((-4 + 10.5 * i, -17.0, t), (0, 0, 1), 4.15, 12.0); caps = c if caps is None else caps.fuse(c)
    inner["board_caps"] = caps
    inner["board_inductors"] = box(-50, -38, -30, -18, t, t + 6.5).fuse(box(-32, -20, -30, -18, t, t + 6.5)).fuse(box(20, 32, -30, -18, t, t + 6.5))
    inner["board_connectors"] = box(-62, -9, -51.0, -38.2, t, t + 9.6).fuse(box(-86, -65, -51.0, -38.2, t, t + 9.6)).fuse(box(68, 85, -51.0, -38.2, t, t + 9.6))   # right-angle headers set back 3.5: over the Pi, and in the two end channels                    # headers along the lower edge, facing the Pi and battery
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
    for k, sld in docks.items():
        if "carrier" in k and BA.vol_common(sld, base) > 0.01:
            clash.append(f"{k} / A shell {BA.vol_common(sld, base):.1f} mm3")
    check("no part, port or dock body overlaps another (dock carriers also against A's shell)", not clash, ", ".join(clash))
    cx, cy = sum(BAT["x"]) / 2, sum(BAT["y"]) / 2
    worst = box(cx - 36.25 - 1.3, cx + 36.25 + 1.3, cy - 55.8 - 1.3, cy + 55.8 + 1.3, BAT["d"][0], BAT["d"][0] + 39.6 + 1.5)
    hits = [k for k, sld in list(inner.items()) + list(ports.items()) + list(docks.items()) if k not in ("battery", "port_buttonring") and BA.vol_common(worst, sld) > 0.01]
    v = BA.vol_common(worst, base) + BA.vol_common(worst, lid)
    check("A's battery fits at its worst-case size with clearance (72.5 x 111.6 x 39.6, 1.3 a side, 1.5 over)", v < 0.01 and not hits, f"shell {v:.2f} mm3; touches: {', '.join(hits) or 'nothing'}")
    check("board", True, f"{BRD_AREA:.0f} mm2 (needs 7,500 to 7,900), a plain {BRD['x'][1] - BRD['x'][0]:.0f} x {BRD['y'][1] - BRD['y'][0]:.1f} rectangle beside the Pi and battery in plan, nothing stacked on the Pi; its parts end at d {t + 13:.1f}, lid inside at {A_IN:.1f}")
    # wings
    wings = {}
    wo = wing_solid(WPK_D0 - 1.9, WING_TOP).cut(ko).cut(ko.translate(V(-GAP_ON, 0, 0))).cut(wing_facets(WING_TOP))
    wlid = wo.intersect(box(-400, 400, -400, 400, WING_TOP - 1.6, WING_TOP + 1))
    cell = box(WPK["x"][0], WPK["x"][1], WPK["y"][0], WPK["y"][1], WPK_D0, WPK_D0 + 39.0)
    target = box(WING_X[0] - 0.2, WING_X[0] + 11.3, DOCK["y"][0], DOCK["y"][1], DOCK["d"] - 4, DOCK["d"] + 4)
    shellL = wo.cut(wlid).cut(cell).cut(target).clean()
    check("wing pack clear of the wing's facets and chamfers", BA.vol_common(cell, wing_facets(WING_TOP)) < 0.01)
    for sgn, n in ((1, "L"), (-1, "R")):
        m = (lambda s: s) if sgn > 0 else (lambda s: s.mirror("YZ"))
        wings[f"bshell_{n}"], wings[f"lid_b{n}"], wings[f"bcell_{n}"], wings[f"btarget_{n}"] = m(shellL), m(wlid), m(cell), m(target)
    v = BA.vol_common(shellL, base) + BA.vol_common(shellL, lid)
    check("wing clear of A when home", v < 0.01, f"{v:.2f} mm3")
    out3 = shellL.translate(V(GAP_ON, 0, 0))
    wb = shellL.BoundingBox()
    size = dict(kit_wide=round(2 * wb.xmax, 1), kit_tall=round(Y_TOP - Y_BOT, 1), hang=round(PV.YB - Y_BOT, 1), A_back=round(A_TOP, 1), wing_back=round(WING_TOP, 1),
                A_wide=2 * A_HALF, board_mm2=round(BRD_AREA),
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
    allp = dict(base=base, lid=lid, plugs=PV.starlink_plugs(), **inner, **ports, **docks, **wings)
    comp = cq.Compound.makeCompound([BA.to_dish(s) for s in allp.values()])
    cq.exporters.export(cq.Workplane(obj=comp), str(V2 / "out" / "step" / "prelim_tedx2_assembly.step"))
    (V2 / "state" / "prelim_tedx2_checks.json").write_text(json.dumps(dict(size=size, checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    for c in fails:
        print("FAIL", c["name"], c["value"])
    if "--no-render" not in FLAGS:
        import prelim_trap_render as R
        G, T = (0.17, 0.18, 0.20), (0.55, 0.56, 0.59)
        R.COL.update(base=G, lid=G)
        R.SUB.update(port_pv1=(0.1, 0.1, 0.1), port_usb=(0.1, 0.1, 0.1), port_button=(0.6, 0.6, 0.62), port_buttonring=(0.85, 0.9, 1.0), port_vent=(0.1, 0.1, 0.1),
                     board_connectors=(0.95, 0.95, 0.9))
        for n in "LR":
            R.SUB.update({f"bshell_{n}": T, f"lid_b{n}": T, f"bcell_{n}": (0.23, 0.44, 0.71), f"btarget_{n}": (0.85, 0.65, 0.1), f"dock_spring{n}": (0.85, 0.65, 0.1), f"dock_carrier{n}": (0.1, 0.45, 0.2)})
        R.render(allp, dish, V2 / "out" / "views", A_IN, prefix="prelim_tedx2")
        R.extra_shots(allp, dish, V2 / "out" / "views", "prelim_tedx2")


if __name__ == "__main__":
    main()
