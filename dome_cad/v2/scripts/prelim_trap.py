"""PRELIMINARY trapezoid slab (Adi's sketch, 29 Nov): Pi across the top of the recess, board on a raised
level wrapped over and beside it, a bar battery along the bottom. For looking at, not for printing:
shell + lid + real-size parts, checked for overlaps and against Starlink's STEP. No seal, screws, ports,
docks, Starlink plug cover or fillets yet.

Parts (sizes from the makers' pages / drawings, see state/PROGRESS.md iteration 10):
  battery  BatterySpace PR-CU-R567, 12.8 V 6.6 Ah 84 Wh, 8 x 26650 side by side, 210 x 72 x 28
  Pi       Pi 5 (85 x 56, ports 3 past the end) on the Pimoroni NVMe Base Duo (87.5 x 56, 12 mm standoffs: ASSUMED height)
  board    1.6 mm, U-shaped trapezoid, parts up to 13 mm (PCB session), 2 mm under it

Run: .venv/bin/python v2/scripts/prelim_trap.py [--no-dish] [--no-render]
Writes v2/out/step/prelim_trap_*.step, v2/out/views/prelim_trap_*.png, v2/state/prelim_trap_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_a as BA  # noqa: E402  (helpers and the dish planes only; its main() is not run)

V2, ROOT = BA.V2, BA.ROOT
box, prism = BA.box, BA.prism
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)
YB = -149.5
WALL, FLOOR, LID_T = 2.6, 2.4, 1.5
PLATE = BA.LV["adapter_plate_top"]            # 3.1: the latch plate's top, A's lowest skin over the dish
CHECKS = []


def check(name, ok, value=""):
    CHECKS.append(dict(name=name, ok=bool(ok), value=value))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{value}]" if value != "" else ""))


def hmax(x0, x1, y0, y1):
    """Highest point of the dish back under a plan rectangle (0 where there is no dish)."""
    m = (XS[None, :] >= x0) & (XS[None, :] <= x1) & (YS[:, None] >= y0) & (YS[:, None] <= y1)
    return float(H[m].max()) if m.any() else 0.0


# ---------------------------------------------------------------- layout (d space: x, y dish frame, d behind the recess floor)
PI_Y = (-100.5, -44.5)                        # the 56 mm board width, just under the Starlink plugs
PI_BASE_X = (-56.5, 31.0)                     # NVMe Base Duo, 87.5 long
PI_X = (-54.0, 31.0)                          # Pi 5 board, 85 long, USB / Ethernet end at +x
PI_D0 = PLATE + FLOOR + 0.9                   # 6.4: underside of the Duo
PI_STANDOFF, PCB_T, USB_H = 12.0, 1.6, 16.0
PI_TOP = PI_D0 + PCB_T + PI_STANDOFF + PCB_T + USB_H
PLUG_X = (34.0, 59.0)                         # room for plugs in the Pi's sockets (they pass over nothing)

BAT = dict(x=(-105.0, 105.0), y=(-177.0, -105.0), t=28.0)       # R567 bar, 1 mm under the Pi's box
BAT_D0 = max(hmax(BAT["x"][0] - 1, BAT["x"][1] + 1, BAT["y"][0] - 1, BAT["y"][1] + 1) + 1.0 + FLOOR + 0.5, PI_D0)

NOTCH = 60.5                                  # half-width of the board's cut-out round the Pi and its plugs
BOARD = [(-124, -101.5), (-NOTCH, -101.5), (-NOTCH, -42.0), (NOTCH, -42.0), (NOTCH, -101.5), (124, -101.5), (90, -30.0), (-90, -30.0)]
BOARD_UNDER, BOARD_PARTS = 2.0, 13.0
bx, by_ = np.array(BOARD).T
gx, gy = np.meshgrid(XS, YS)
from matplotlib.path import Path as MPath  # noqa: E402
_m = MPath(BOARD).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
BOARD_D0 = float(H[_m].max()) + 1.0 + FLOOR + BOARD_UNDER
BOARD_TOP = BOARD_D0 + PCB_T + BOARD_PARTS

TOP_IN = max(PI_TOP, BAT_D0 + BAT["t"] + 1.0, BOARD_TOP) + 0.5
TOP = TOP_IN + LID_T
OUTLINE = [(-96, -24.0), (96, -24.0), (128.5, -102.0), (128.5, -150.0), (112, -181.5), (-112, -181.5), (-128.5, -150.0), (-128.5, -102.0)]
R_CORNER = 10.0


def outline_solid(off, d0, d1):
    c = np.mean(OUTLINE, axis=0)
    pts = []
    n = len(OUTLINE)
    for i in range(n):                         # inset each edge by `off` (convex polygon)
        p0, p1, p2 = np.array(OUTLINE[i - 1]), np.array(OUTLINE[i]), np.array(OUTLINE[(i + 1) % n])
        e1, e2 = p1 - p0, p2 - p1
        n1, n2 = np.array([-e1[1], e1[0]]) / np.hypot(*e1), np.array([-e2[1], e2[0]]) / np.hypot(*e2)
        if np.dot(n1, c - p1) < 0:
            n1, n2 = -n1, -n2
        A_ = np.array([n1, n2]); b_ = np.array([np.dot(n1, p1) + off, np.dot(n2, p1) + off])
        pts.append(tuple(np.linalg.solve(A_, b_)))
    sk = cq.Sketch().polygon(pts + [pts[0]]).vertices().fillet(max(R_CORNER - off, 1.0))
    return cq.Workplane("XY").placeSketch(sk).extrude(d1 - d0).translate((0, 0, d0)).val()


def keepout(raise_d, grow):
    """The dish (planes from layout.json, as build_a) plus: below the dish's bottom edge the back stays at the plate level."""
    ko = BA.dish_keepout(raise_d, grow)
    return ko.fuse(box(-400, 400, -400, YB, -60, PLATE + raise_d)).clean()


def pi_stack():
    y0, y1 = PI_Y
    d = PI_D0
    parts = {}
    parts["pi_nvme_base"] = box(PI_BASE_X[0], PI_BASE_X[1], y0, y1, d, d + PCB_T)
    parts["pi_ssd"] = box(-50, 30, y0 + 17, y0 + 39, d + PCB_T + 5.0, d + PCB_T + 8.5)
    st = None
    for x in (PI_X[0] + 3.5, PI_X[0] + 61.5):
        for y in (y0 + 3.5, y1 - 3.5):
            c = cq.Solid.makeCylinder(2.5, PI_STANDOFF, cq.Vector(x, y, d + PCB_T))
            st = c if st is None else st.fuse(c)
    parts["pi_standoffs"] = st
    p = d + PCB_T + PI_STANDOFF
    parts["pi_board"] = box(PI_X[0], PI_X[1], y0, y1, p, p + PCB_T)
    t = p + PCB_T
    # sockets at the +x end (Pi drawing: USB pairs centred 29.1 and 47 from one long edge, RJ45 at 10.2), 3 past the edge
    socks = box(PI_X[1] - 14.5, PI_X[1] + 3, y0 + 22.5, y0 + 35.7, t, t + USB_H)
    socks = socks.fuse(box(PI_X[1] - 14.5, PI_X[1] + 3, y0 + 40.4, y0 + 53.6, t, t + USB_H))
    socks = socks.fuse(box(PI_X[1] - 18.5, PI_X[1] + 3, y0 + 2.2, y0 + 18.2, t, t + 13.5))
    parts["pi_sockets"] = socks
    parts["pi_header"] = box(PI_X[0] + 7, PI_X[0] + 58, y1 - 6.0, y1 - 1.0, t, t + 8.5)
    parts["pi_soc"] = box(PI_X[0] + 22, PI_X[0] + 39, y0 + 22, y0 + 39, t, t + 2.4)
    return parts


def battery():
    b = box(BAT["x"][0], BAT["x"][1], BAT["y"][0], BAT["y"][1], BAT_D0, BAT_D0 + BAT["t"])
    return cq.Workplane(obj=b).edges("|X").fillet(9.0).val()        # wrapped row of 26650 cells: soft long edges


def board():
    parts = {"board": prism(BOARD, BOARD_D0, BOARD_D0 + PCB_T)}
    t = BOARD_D0 + PCB_T
    blk = lambda x0, x1, y0, y1, h: box(x0, x1, y0, y1, t, t + h)
    conn = None
    for s in (-1, 1):                                              # right-angle headers on the two straight bottom edges, facing the battery
        for k, w in enumerate((10, 6, 6, 10, 7, 7) if s > 0 else (14, 25)):
            x0 = 64 + sum(((10, 6, 6, 10, 7, 7) if s > 0 else (14, 25))[:k]) + 1.5 * k
            c = blk(*sorted((s * x0, s * (x0 + w))), -100.0, -87.2, 9.6)
            conn = c if conn is None else conn.fuse(c)
    parts["board_connectors"] = conn
    caps = None
    for i in range(7):                                             # 100SXV15M polymer caps, 8.3 x 8.3 x 12
        c = cq.Solid.makeCylinder(4.15, 12.0, cq.Vector(-52 + 10.5 * i, -35.5, t))
        caps = c if caps is None else caps.fuse(c)
    parts["board_caps"] = caps
    parts["board_inductors"] = blk(68, 80, -80, -68, 6.5).fuse(blk(84, 96, -80, -68, 6.5)).fuse(blk(-96, -84, -80, -68, 6.5))
    return parts


def starlink_plugs():
    # DC barrel plug at x +10.5, Ethernet plug in the tunnel x -17..-4 (CLAUDE.md 19 Nov), bodies about 35 long, toward -y
    return box(4, 17, -26, 9, 2.2, 13.0).fuse(box(-17, -4.6, -26, 9, 2.2, 12.0))


def main():
    print(f"levels: Pi top {PI_TOP:.1f}, battery {BAT_D0:.1f}..{BAT_D0 + BAT['t']:.1f}, board {BOARD_D0:.1f}, board parts to {BOARD_TOP:.1f}, lid outer {TOP:.1f}")
    body = outline_solid(0, -60, TOP_IN).cut(keepout(0.0, 0.0)).clean()
    cav = outline_solid(WALL, -60, TOP_IN + 1).cut(keepout(FLOOR, WALL)).clean()
    base = body.cut(cav).clean()
    lid = outline_solid(0, TOP_IN, TOP)
    check("base is one valid solid", base.isValid() and len(base.Solids()) == 1, f"{len(base.Solids())} solid(s)")
    parts = dict(battery=battery(), **pi_stack(), **board())
    parts["pi_plug_room"] = box(PLUG_X[0], PLUG_X[1], PI_Y[0], PI_Y[1], PI_D0 + PCB_T + PI_STANDOFF + PCB_T, PI_TOP)
    names = list(parts)
    for k in names:
        v = BA.vol_common(parts[k], base)
        check(f"{k} clear of the shell", v < 0.01, f"{v:.2f} mm3")
        v = BA.vol_common(parts[k], lid)
        if v > 0.01:
            check(f"{k} under the lid", False, f"{v:.2f} mm3")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] == b.split("_")[0]:
                continue
            v = BA.vol_common(parts[a], parts[b])
            if v > 0.01:
                check(f"{a} vs {b}", False, f"{v:.2f} mm3")
    check("no part overlaps another assembly's part", not any(c["name"].count(" vs ") and not c["ok"] for c in CHECKS))
    bb = base.BoundingBox()
    hang = YB - bb.ymin
    check("size", True, f"{bb.xlen:.0f} wide x {bb.ylen:.0f} tall x {TOP - 0.0:.1f} thick behind the recess floor; hangs {hang:.0f} below the dish")
    dish = None
    if "--no-dish" not in sys.argv:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_r = dish.intersect(cq.Solid.makeBox(160, 320, 60, cq.Vector(0, -160, -40)))
        dish_d = dish_r.mirror("XY").translate(cq.Vector(0, 0, -6.46))
        half = box(0, 400, -400, 100, -100, 100)
        for side, part in (("+x side", base.intersect(half)), ("-x side (mirrored)", base.mirror("YZ").intersect(half))):
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"shell vs the dish STEP, {side}: no interference", v < 0.01, f"{v:.2f} mm3, gap {g:.2f} mm")
    out = V2 / "out" / "step"
    asm = cq.Assembly()
    for n, s in dict(prelim_trap_base=base, prelim_trap_lid=lid).items():
        cq.exporters.export(cq.Workplane(obj=BA.to_dish(s)), str(out / f"{n}.step"))
    comp = cq.Compound.makeCompound([BA.to_dish(s) for s in [base, lid, starlink_plugs()] + list(parts.values())])
    cq.exporters.export(cq.Workplane(obj=comp), str(out / "prelim_trap_assembly.step"))
    (V2 / "state" / "prelim_trap_checks.json").write_text(json.dumps(dict(
        levels=dict(pi_top=PI_TOP, battery_d0=BAT_D0, board_d0=BOARD_D0, board_top=BOARD_TOP, lid_outer=TOP), checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    if "--no-render" not in sys.argv:
        import prelim_trap_render as R
        R.render(dict(base=base, lid=lid, plugs=starlink_plugs(), **parts), dish, V2 / "out" / "views", TOP)


if __name__ == "__main__":
    main()
