"""PRELIMINARY, Adi's layout of 29 Nov (third sketch): Pi upright in the middle of the recess with its sockets up (their plugs pass over the Starlink plugs), the board a U
that hugs it inside the recess trapezoid (the Pi's plugs and cables pass over the board), battery below.
Two variants:  flat  = bar battery lying flat below the dish edge
               edge  = bar battery standing on its long edge below the dish edge, its front level with the dish face
For looking at, not for printing. No seal, screws, ports, docks, Starlink plug cover or fillets.

Run: .venv/bin/python v2/scripts/prelim_vert.py flat|edge [--no-dish] [--no-render]
Writes v2/out/step/prelim_vert_<v>_assembly.step, v2/out/views/prelim_vert_<v>_*.png, v2/state/prelim_vert_<v>_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_a as BA  # noqa: E402

V2, ROOT = BA.V2, BA.ROOT
box, prism = BA.box, BA.prism
VAR = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("flat", "edge", "across") else "flat"
ACROSS = VAR == "across"                       # Pi lying across the top of the recess: least overhang
YB = -149.5
WALL, FLOOR, LID_T = 2.6, 2.4, 1.5
PLATE = BA.LV["adapter_plate_top"]
DROP = -11.0                                   # edge variant: A's skin below the dish edge, 2 mm behind the dish's front face (d -13.1)
CHECKS = []


def check(name, ok, value=""):
    CHECKS.append(dict(name=name, ok=bool(ok), value=value))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{value}]" if value != "" else ""))


# ---------------------------------------------------------------- layout, d space
PCB_T, PI_STANDOFF, USB_H = 1.6, 12.0, 16.0
PI_X = (-28.0, 28.0)                           # the 56 mm board width
PI_BASE_Y = (-130.5, -43.0)                    # NVMe Base Duo, 87.5 long
PI_Y = (-128.0, -43.0)                         # Pi 5 board, 85 long; sockets at the TOP end (toward the Starlink ports), 3 past the edge; flex loop below (to y -134.5)
PI_D0 = PLATE + FLOOR + 0.9
PI_SOCK_D0 = PI_D0 + PCB_T + PI_STANDOFF + PCB_T
PI_TOP = PI_SOCK_D0 + USB_H
PLUG_Y = (-40.0, -15.0)                        # room for plugs in the Pi's sockets: above the tunnel the Starlink plugs sit in
TUNNEL = dict(x=27.0, y0=-40.0, top=15.0)      # A's floor steps up over the Starlink plugs and their cable bend (plugs are d 2.2..13)

hw = lambda y: 32.0 - 0.6 * y                  # board edge: 4.5 inside the recess wall's top line
YT, YB_BOARD, NOTCH, BRIDGE = -44.0, -147.5, 29.0, -135.5      # bridge under the Pi's lower end 12 mm (was 6: too easy to snap)
BOARD = [(-hw(YB_BOARD), YB_BOARD), (hw(YB_BOARD), YB_BOARD), (hw(YT), YT), (NOTCH, YT), (NOTCH, BRIDGE), (-NOTCH, BRIDGE), (-NOTCH, YT), (-hw(YT), YT)]
if ACROSS:
    # Pi across: flex loop x -59..-55, board x -55..30, sockets to 33, plug room 33..58 (high, over the board); y -99.5..-43.5
    PI_AX, PI_AY = (-55.0, 30.0), (-99.5, -43.5)
    YT, BRIDGE, YB_BOARD = -44.0, -100.0, -125.0                # a full-width strip 25 mm deep under the Pi, wings up both sides
    BOARD = [(-hw(YB_BOARD), YB_BOARD), (hw(YB_BOARD), YB_BOARD), (hw(YT), YT), (33.5, YT), (33.5, BRIDGE), (-59.5, BRIDGE), (-59.5, -58.0), (-hw(-58.0), -58.0)]
BOARD_D0 = PLATE + FLOOR + 2.0                 # 2 mm under the board
BOARD_PARTS = 13.0

BAT_L, BAT_W, BAT_T = 210.0, 72.0, 28.0        # BatterySpace PR-CU-R567
if VAR in ("flat", "across"):
    BAT = dict(x=(-105, 105), y=(YB_BOARD - 1.5 - BAT_W, YB_BOARD - 1.5), d=(PLATE + FLOOR + 0.5, PLATE + FLOOR + 0.5 + BAT_T))
    HANG_SKIN = PLATE
else:
    BAT = dict(x=(-105, 105), y=(-154.5 - BAT_T, -154.5), d=(DROP + FLOOR + 0.5, DROP + FLOOR + 0.5 + BAT_W))
    HANG_SKIN = DROP
TOP1_IN = max(PI_TOP, BOARD_D0 + PCB_T + BOARD_PARTS, BAT["d"][1] + 1.0 if VAR != "edge" else 0) + 0.5
TOP2_IN = BAT["d"][1] + 1.5
STEP_Y = BAT["y"][1] + 1.0 + WALL               # edge variant: the taller battery housing starts here
ow = lambda y: 36.4 - 0.6 * y                  # A's skin: 2 mm inside the recess wall's top line
y_end = BAT["y"][0] - 2.0 - WALL
HALF_W = 130.0                                 # below the dish the box is a plain rectangle as wide as the dish (Adi, 29 Nov)
y_knee = (36.4 - HALF_W) / 0.6                 # where the trapezoid's slanted sides reach the dish width (about 6.5 below the dish edge)
Y_TOP = -40.0 if ACROSS else -12.0
OUTLINE = [(-ow(Y_TOP), Y_TOP), (ow(Y_TOP), Y_TOP), (HALF_W, y_knee), (HALF_W, y_end), (-HALF_W, y_end), (-HALF_W, y_knee)]
R_CORNER = 10.0


def outline_pts(off):
    c = np.mean(OUTLINE, axis=0); pts = []; n = len(OUTLINE)
    for i in range(n):
        p0, p1, p2 = np.array(OUTLINE[i - 1]), np.array(OUTLINE[i]), np.array(OUTLINE[(i + 1) % n])
        e1, e2 = p1 - p0, p2 - p1
        n1, n2 = np.array([-e1[1], e1[0]]) / np.hypot(*e1), np.array([-e2[1], e2[0]]) / np.hypot(*e2)
        if np.dot(n1, c - p1) < 0:
            n1, n2 = -n1, -n2
        pts.append(tuple(np.linalg.solve(np.array([n1, n2]), np.array([np.dot(n1, p1) + off, np.dot(n2, p1) + off]))))
    return pts


def outline_solid(off, d0, d1):
    pts = outline_pts(off)
    sk = cq.Sketch().polygon(pts + [pts[0]]).vertices().fillet(max(R_CORNER - off, 1.0))
    return cq.Workplane("XY").placeSketch(sk).extrude(d1 - d0).translate((0, 0, d0)).val()


def keepout(raise_d, grow):
    ko = BA.dish_keepout(raise_d, grow)
    by = BA.DM["bottom_y"] - BA.DM["edge_gap"] - grow
    ko = ko.fuse(box(-400, 400, -400, by, -60, HANG_SKIN + raise_d))
    t = TUNNEL
    return ko.fuse(box(-t["x"] - grow, t["x"] + grow, t["y0"] - grow, 60, -60, t["top"] + raise_d)).clean()


def pi_stack_across():
    (x0, x1), (y0, y1) = PI_AX, PI_AY
    d = PI_D0
    P = {"pi_nvme_base": box(x0 - 2.5, x1, y0, y1, d, d + PCB_T),
         "pi_ssd": box(x0 + 1, x0 + 81, y0 + 17, y0 + 39, d + PCB_T + 5.0, d + PCB_T + 8.5)}
    st = None
    for x in (x0 + 3.5, x0 + 61.5):
        for y in (y0 + 3.5, y1 - 3.5):
            c = cq.Solid.makeCylinder(2.5, PI_STANDOFF, cq.Vector(x, y, d + PCB_T))
            st = c if st is None else st.fuse(c)
    P["pi_standoffs"] = st
    p = d + PCB_T + PI_STANDOFF
    P["pi_board"] = box(x0, x1, y0, y1, p, p + PCB_T)
    t = p + PCB_T
    s = box(x1 - 14.5, x1 + 3, y0 + 22.5, y0 + 35.7, t, t + USB_H)
    s = s.fuse(box(x1 - 14.5, x1 + 3, y0 + 40.4, y0 + 53.6, t, t + USB_H))
    s = s.fuse(box(x1 - 18.5, x1 + 3, y0 + 2.2, y0 + 18.2, t, t + 13.5))
    P["pi_sockets"] = s
    P["pi_header"] = box(x0 + 7, x0 + 58, y1 - 6.0, y1 - 1.0, t, t + 8.5)
    P["pi_soc"] = box(x0 + 22, x0 + 39, y0 + 22, y0 + 39, t, t + 2.4)
    P["pi_plug_room"] = box(x1 + 3, x1 + 28, y0, y1, PI_SOCK_D0, PI_TOP)
    return P


def pi_stack():
    if ACROSS:
        return pi_stack_across()
    x0, x1 = PI_X
    d = PI_D0
    P = {"pi_nvme_base": box(x0, x1, PI_BASE_Y[0], PI_BASE_Y[1], d, d + PCB_T),
         "pi_ssd": box(x0 + 17, x0 + 39, -127, -47, d + PCB_T + 5.0, d + PCB_T + 8.5)}
    st = None
    for y in (PI_Y[0] + 3.5, PI_Y[0] + 61.5):
        for x in (x0 + 3.5, x1 - 3.5):
            c = cq.Solid.makeCylinder(2.5, PI_STANDOFF, cq.Vector(x, y, d + PCB_T))
            st = c if st is None else st.fuse(c)
    P["pi_standoffs"] = st
    p = d + PCB_T + PI_STANDOFF
    P["pi_board"] = box(x0, x1, PI_Y[0], PI_Y[1], p, p + PCB_T)
    t = p + PCB_T
    s = box(x0 + 22.5, x0 + 35.7, PI_Y[1] - 14.5, PI_Y[1] + 3, t, t + USB_H)
    s = s.fuse(box(x0 + 40.4, x0 + 53.6, PI_Y[1] - 14.5, PI_Y[1] + 3, t, t + USB_H))
    s = s.fuse(box(x0 + 2.2, x0 + 18.2, PI_Y[1] - 18.5, PI_Y[1] + 3, t, t + 13.5))
    P["pi_sockets"] = s
    P["pi_header"] = box(x1 - 6.0, x1 - 1.0, PI_Y[0] + 7, PI_Y[0] + 58, t, t + 8.5)
    P["pi_soc"] = box(x0 + 22, x0 + 39, PI_Y[0] + 22, PI_Y[0] + 39, t, t + 2.4)
    P["pi_plug_room"] = box(x0, x1, PLUG_Y[0], PLUG_Y[1], PI_SOCK_D0, PI_TOP)
    return P


def battery():
    b = box(BAT["x"][0], BAT["x"][1], BAT["y"][0], BAT["y"][1], BAT["d"][0], BAT["d"][1])
    return cq.Workplane(obj=b).edges("|Y" if VAR != "edge" else "|X").fillet(12.0).val()   # 8 cells side by side, axes along the 72 mm side: the two short ends are round


def board():
    P = {"board": prism(BOARD, BOARD_D0, BOARD_D0 + PCB_T)}
    t = BOARD_D0 + PCB_T
    blk = lambda x0, x1, y0, y1, h: box(x0, x1, y0, y1, t, t + h)
    conn = None
    for s, widths in ((1, (10, 6, 6, 10, 7, 7)), (-1, (14, 25))):   # right-angle headers set back from the bottom edge, facing the battery
        x = 36.0 if not ACROSS else (38.0 if s > 0 else 46.0)
        for w in widths:
            c = blk(*sorted((s * x, s * (x + w))), YB_BOARD + 1.0, YB_BOARD + 13.8, 9.6)
            conn = c if conn is None else conn.fuse(c)
            x += w + 1.5
    P["board_connectors"] = conn
    caps = None
    for i in range(7):                                              # 12 mm polymer caps
        c = cq.Solid.makeCylinder(4.15, 12.0, cq.Vector(-36 - 2.2 * i, -56 - 10.5 * i, t) if not ACROSS else cq.Vector(-58 + 10.5 * i, -106.5, t))
        caps = c if caps is None else caps.fuse(c)
    P["board_caps"] = caps
    if ACROSS:
        P["board_inductors"] = blk(60, 72, -98, -86, 6.5).fuse(blk(40, 52, -80, -68, 6.5)).fuse(blk(-78, -66, -98, -86, 6.5))
        return P
    P["board_inductors"] = blk(38, 50, -106, -94, 6.5).fuse(blk(54, 66, -106, -94, 6.5)).fuse(blk(38, 50, -88, -76, 6.5))
    return P


def starlink_plugs():
    return box(4, 17, -26, 9, 2.2, 13.0).fuse(box(-17, -4.6, -26, 9, 2.2, 12.0))


def main():
    print(f"variant {VAR}: Pi top {PI_TOP:.1f}, board {BOARD_D0:.1f} (parts to {BOARD_D0 + PCB_T + BOARD_PARTS:.1f}), battery d {BAT['d'][0]:.1f}..{BAT['d'][1]:.1f}")
    body = outline_solid(0, -60, TOP1_IN)
    cav = outline_solid(WALL, -60, TOP1_IN + 1)
    lids = {"lid": outline_solid(0, TOP1_IN, TOP1_IN + LID_T)}
    if VAR == "edge":
        low = box(-400, 400, -400, STEP_Y, -100, 200)
        body = body.fuse(outline_solid(0, -60, TOP2_IN).intersect(low))
        cav = cav.fuse(outline_solid(WALL, TOP1_IN - 1, TOP2_IN + 1).intersect(box(-400, 400, -400, STEP_Y - WALL, -100, 200)))
        lids = {"lid": outline_solid(0, TOP1_IN, TOP1_IN + LID_T).cut(low), "lid_lower": outline_solid(0, TOP2_IN, TOP2_IN + LID_T).intersect(low)}
    base = body.cut(keepout(0.0, 0.0)).cut(cav.cut(keepout(FLOOR, WALL))).clean()
    check("base is one valid solid", base.isValid() and len(base.Solids()) == 1, f"{len(base.Solids())} solid(s)")
    parts = dict(battery=battery(), **pi_stack(), **board())
    names = list(parts)
    for k in names:
        v = BA.vol_common(parts[k], base) + sum(BA.vol_common(parts[k], l) for l in lids.values())
        check(f"{k} clear of the shell and lid", v < 0.01, f"{v:.2f} mm3")
    clash = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] != b.split("_")[0] and BA.vol_common(parts[a], parts[b]) > 0.01:
                clash.append(f"{a} / {b}")
    check("no part overlaps a part of another assembly (Pi, its plug room, board, battery)", not clash, ", ".join(clash))
    bb = base.BoundingBox()
    area = 0.5 * abs(sum(BOARD[i][0] * BOARD[i - 1][1] - BOARD[i][1] * BOARD[i - 1][0] for i in range(len(BOARD))))
    size = dict(wide=round(bb.xlen), tall=round(bb.ylen), thick_upper=round(TOP1_IN + LID_T, 1),
                thick_at_battery=round((TOP2_IN if VAR == "edge" else TOP1_IN) + LID_T - (HANG_SKIN if VAR == "edge" else 0.0), 1),
                behind_recess_floor_at_battery=round((TOP2_IN if VAR == "edge" else TOP1_IN) + LID_T, 1),
                hang=round(YB - bb.ymin), board_mm2=round(area))
    check("size", True, json.dumps(size))
    dish = None
    if "--no-dish" not in sys.argv:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = dish.intersect(cq.Solid.makeBox(160, 320, 60, cq.Vector(0, -160, -40))).mirror("XY").translate(cq.Vector(0, 0, -6.46))
        half = box(0, 400, -400, 100, -100, 100)
        for side, part in (("+x side", base.intersect(half)), ("-x side (mirrored)", base.mirror("YZ").intersect(half))):
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"shell vs the dish STEP, {side}: no interference", v < 0.01, f"{v:.2f} mm3, gap {g:.2f} mm")
    comp = cq.Compound.makeCompound([BA.to_dish(s) for s in [base, starlink_plugs()] + list(lids.values()) + list(parts.values())])
    cq.exporters.export(cq.Workplane(obj=comp), str(V2 / "out" / "step" / f"prelim_vert_{VAR}_assembly.step"))
    (V2 / "state" / f"prelim_vert_{VAR}_checks.json").write_text(json.dumps(dict(size=size, checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    if "--no-render" not in sys.argv:
        import prelim_trap_render as R
        R.render(dict(base=base, plugs=starlink_plugs(), **lids, **parts), dish, V2 / "out" / "views", TOP1_IN, prefix=f"prelim_vert_{VAR}")


if __name__ == "__main__":
    main()
