"""Dome v52: adjustable wedge ("kickstand") under the Starlink Mini. Builds every part from scripts/layout_v52.py.

All parts are built in the h frame of build_A_v41_cq (x, y as the dish frame, z = h = -9.5 - z_dish) and exported in
the dish frame. The dish interface (rails, nose blocks, latch, adapter) is the v41 machinery, restricted to A's tip.

Parts
  a_shell       A: dish interface on top, walls, tail strip (A's cells, fuse block, ports), B sockets, open underside
  a_cover       A: sealed underside cover (cord groove), leg pocket, hinge blister with the hinge bays
  adapter       v41 adapter cut to A's footprint, screws moved inside it (release key reused unchanged)
  b_side_r/_l   side packs (base + bonded underside lid each)
  b3            rear strip pack (base + lid)
  leg_plate     4 mm 6061 plate; leg_foot (TPU); hinge_knuckle / hinge_barrel_l / _r (6061, machined, dog
                clutch), hinge_wheel (thumbwheel), hinge_screw (M6 x 60 A4)

Run: .venv/bin/python scripts/build_v52_cq.py   (~10 min: the v41 dish clearance cuts)
"""
import math
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_B_v11_cq as BB  # noqa: E402
import layout_A_v41 as LA    # noqa: E402
import layout_B_v11 as LB    # noqa: E402
import layout_v52 as L       # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP_OUT, STL_OUT = ROOT / "step", ROOT / "stl"
V = "v52"
log, box, both, prism, largest = A.log, A.box, A.both, A.prism, A.largest


# ---------------- dish clearance (v41 method, tolerant of the odd OCC failure) ----------------
def clearance_cut(part, pieces, cl, label=""):
    t0 = time.time()
    skipped = []
    for name, piece in pieces:
        for o in A.shifts(cl, True):
            for k in (1.0, 1.05, 0.95, 1.1):
                try:
                    part = A.robust_cut(part, piece, tuple(v * k for v in o))
                    break
                except RuntimeError:
                    continue
            else:
                skipped.append((name, o))
    log(f"  {label}: clearance cut {time.time() - t0:.0f} s; skipped {len(skipped)} shift(s) {skipped} (audit verifies)")
    return part


# ---------------- geometry helpers ----------------
def x_r(y):
    """Right edge of the v41 outline (A's tip) at y."""
    (x0, y0), (x1, y1) = LA.OUTLINE[1], LA.OUTLINE[2]
    return x0 + (y - y0) * (x1 - x0) / (y1 - y0)


def envelope(y0, y1, x0=-140.0, x1=140.0, h_lo=-40.0, inset=0.0):
    """Solid between h = h_lo and the wedge underside (minus `inset`) for y in [y0, y1] (y0 < y1)."""
    prof = [(y0, h_lo), (y1, h_lo), (y1, L.h_under(y1) - inset), (y0, L.h_under(y0) - inset)]
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(prof).close().extrude(x1 - x0).val()


def slab(y0, y1, t0, t1, x0=-140.0, x1=140.0):
    """Solid between (underside - t1) and (underside - t0), i.e. a layer parallel to the underside."""
    prof = [(y0, L.h_under(y0) - t1), (y1, L.h_under(y1) - t1), (y1, L.h_under(y1) - t0), (y0, L.h_under(y0) - t0)]
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(prof).close().extrude(x1 - x0).val()


def round_plan_prism(off, h0, h1):
    """Prism on A's rounded plan outline (corners R_V) offset by `off` (< 0 insets), so the cord tongue and groove
    follow the cover's real edge at every corner."""
    base = poly_prism(a_plan(), 0.0, 1.0, r=L.R_V)
    f = min(base.Faces(), key=lambda q: q.Center().z)
    w = f.outerWire().offset2D(off, "arc")[0]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, h1 - h0)).translate(cq.Vector(0, 0, h0))


def poly_prism(pts, h0, h1, r=0.0):
    w = cq.Workplane("XY").workplane(offset=h0).polyline(pts).close().extrude(h1 - h0)
    if r:
        w = w.edges("|Z").fillet(r)
    return w.val()


def a_plan(off=0.0):
    """A's plan outline (tip trapezoid, spine, tail strip) as points; off < 0 insets."""
    xs, xo = L.A_X + off, L.X_OUT + off
    ys0, ys1 = L.Y_A_STRIP[0] - off, L.Y_A_STRIP[1]
    yt = L.Y_THIN + off
    ysp = L.Y_SPLIT - off                  # the step under the tip faces -y: an inset moves it up (+y)
    pts = [(LA.OUTLINE[1][0] + off, yt), (x_r(ysp) + off, ysp), (xs, ysp), (xs, ys1 + off),
           (xo, ys1 + off), (xo, ys0), (-xo, ys0), (-xo, ys1 + off), (-xs, ys1 + off), (-xs, ysp),
           (-x_r(ysp) - off, ysp), (-LA.OUTLINE[1][0] - off, yt)]
    return pts


def side_plan(off=0.0, g=None):
    """Right side pack plan outline (g: gap to A, default L.GAP)."""
    g = L.GAP if g is None else g
    return [(L.A_X + g - off, L.Y_A_STRIP[1] + g + off), (L.X_OUT + off, L.Y_A_STRIP[1] + g + off),
            (L.X_OUT + off, L.Y_THIN + off), (LA.OUTLINE[1][0] + g - off, L.Y_THIN + off),
            (x_r(L.Y_SPLIT - g) + g - off, L.Y_SPLIT - g + off), (L.A_X + g - off, L.Y_SPLIT - g + off)]


def frame_matrix(origin, a_dir, b_dir):
    """Local -> global rigid transform: local x -> a_dir, local y -> b_dir, local z -> a x b (inward), origin on the
    face. (cq.Matrix rejects these as non-orthogonal GTrsf, so build a gp_Trsf directly.)"""
    import numpy as np
    from OCP.gp import gp_Trsf
    a, b = np.array(a_dir, float), np.array(b_dir, float)
    n = np.cross(a, b)
    t = gp_Trsf()
    t.SetValues(a[0], b[0], n[0], origin[0], a[1], b[1], n[1], origin[1], a[2], b[2], n[2], origin[2])
    return t


def local(shape, trsf):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, trsf, True).Shape())


# ---------------- connector features (local: face z=0, part at z>0, a along x, b along y) ----------------
def socket_features(depth_extra=0.0):
    win, rim, pocket = BB.conn_dims()
    p, sd, lip, st = LB.POCKET["depth"], LB.CONN["socket_depth"], LB.STOP_LIP, LB.SLEEVE_T
    sleeve = box(-pocket[0] / 2 - st, pocket[0] / 2 + st, -pocket[1] / 2 - st, pocket[1] / 2 + st, 0.5, p + sd + lip["t"] + depth_extra)
    cuts = [box(-pocket[0] / 2, pocket[0] / 2, -pocket[1] / 2, pocket[1] / 2, -1, p),
            BB.funnel(pocket[0], pocket[1], 0.8, "-z", (0, 0, 0)),
            box(-win[0] / 2, win[0] / 2, -win[1] / 2, win[1] / 2, -1, p + sd),
            box(-win[0] / 2 + lip["w"], win[0] / 2 - lip["w"], -win[1] / 2 + lip["w"], win[1] / 2 - lip["w"], -1, p + sd + lip["t"] + 5)]
    return sleeve, cuts


def plug_features():
    win, rim, _ = BB.conn_dims()
    lip, st = LB.STOP_LIP, LB.SLEEVE_T
    back = LB.CONN["plug_depth"] - LB.PLUG_PROUD
    sleeve = box(-win[0] / 2 - st, win[0] / 2 + st, -win[1] / 2 - st, win[1] / 2 + st, 0.5, back + lip["t"])
    rimb = box(-rim[0] / 2, rim[0] / 2, -rim[1] / 2, rim[1] / 2, -LB.RIM["proud"], 0.01)
    cuts = [box(-win[0] / 2, win[0] / 2, -win[1] / 2, win[1] / 2, -3, back),
            box(-win[0] / 2 + lip["w"], win[0] / 2 - lip["w"], -win[1] / 2 + lip["w"], win[1] / 2 - lip["w"], back - 0.01, back + lip["t"] + 5)]
    return sleeve, rimb, cuts


def add_socket(part, origin, a_dir, b_dir):
    m = frame_matrix(origin, a_dir, b_dir)
    sleeve, cuts = socket_features()
    part = part.fuse(local(sleeve, m))
    for c in cuts:
        part = part.cut(local(c, m))
    return part


def add_plug(part, origin, a_dir, b_dir):
    m = frame_matrix(origin, a_dir, b_dir)
    sleeve, rimb, cuts = plug_features()
    part = part.fuse(local(sleeve, m)).fuse(local(rimb, m))
    for c in cuts:
        part = part.cut(local(c, m))
    return part


# connector placements (h frame); a = 8 mm side, b = 20 mm side
def side_conn(side):
    y, hc = L.SIDE_CONN["y"], L.h_under(L.SIDE_CONN["y"]) - L.SIDE_CONN["h"]
    return (side * L.A_X, y, hc), (0, -side, 0), (0, 0, 1)           # a along y, b along h; inward = -side * x


def b3_conn():
    y = L.Y_A_STRIP[0]
    return (L.B3_CONN["x"], y, L.h_under(y) - L.B3_CONN["h"]), (0, 0, 1), (1, 0, 0)       # inward = +y (into A)


# ---------------- A shell ----------------
def build_a_shell(pieces=None, flanks=None):
    log("A shell: body")
    H = 120.0
    body = poly_prism(a_plan(), min(L.STRIP_TOP_H, 0.0), H, r=L.R_V)
    body = body.cut(box(-200, 200, L.Y_A_STRIP[1] - 0.01, 10, -10, 0))     # main body starts at h 0 (the strip at STRIP_TOP_H)
    body = body.intersect(envelope(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, inset=L.COVER_T))
    for mir in (1, -1):                                   # keep the pack spaces clear of A's outline fillets
        sp = poly_prism(side_plan(g=0.01), -10, 200)
        body = body.cut(sp if mir > 0 else sp.mirror("YZ"))
    cav = poly_prism(a_plan(-L.WALL), L.TOP_FLOOR, H, r=max(L.R_V - L.WALL, 0.5))
    cav = cav.cut(box(-200, 200, L.Y_A_STRIP[1] - L.WALL, 10, -10, L.TOP_FLOOR))  # strip interior from h -1
    cav = cav.fuse(poly_prism(a_plan(-L.WALL), L.STRIP_TOP_H + L.TOP_FLOOR, H).intersect(box(-200, 200, -300, L.Y_A_STRIP[1] - L.WALL, -10, H)))
    cav = cav.intersect(envelope(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, inset=L.COVER_T - 0.01 - 0.5))
    cav = cav.fuse(envelope(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, inset=-5).intersect(poly_prism(a_plan(-L.WALL), 0, H))
                   .intersect(slab(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, -5, L.COVER_T + 0.5)))
    s = body.cut(cav)
    # Pi posts (hung from the top floor in the spine), cover-screw bosses
    for x in (L.PI["x"][0] + 3.5, L.PI["x"][1] - 3.5):
        for y in (L.PI["y"][0] + 3.5, L.PI["y"][1] - 3.5):
            s = s.fuse(cq.Solid.makeCylinder(3.0, L.PI_POSTS, cq.Vector(x, y, LA.FLOOR - 0.01)))
    for x, y in cover_screws():
        hb = L.h_under(y) - L.COVER_T
        s = s.fuse(cq.Solid.makeCylinder(3.5, 12.0, cq.Vector(x, y, hb - 10.0)).intersect(poly_prism(a_plan(-0.01), -10, 200))
                   .intersect(envelope(y - 5, y + 5, inset=L.COVER_T)))      # end on the tilted cover face
    # adapter-screw bosses in the spine (the tip's come with the v41 graft)
    for x, y in L.BOSSES_ADAPTER:
        if y < L.Y_SPLIT:
            s = s.fuse(cq.Solid.makeCylinder(LA.BOSS_R, 10.0 - LA.FLOOR, cq.Vector(x, y, LA.FLOOR - 0.01)))
    s = largest(s.clean(), "A shell body")
    # graft the verified v41 dish interface: the v41 base (already cut by the official dish STEP with clearance,
    # 45 deg relief, rails, nose blocks, latch pads, collar, adapter-screw bosses) for the tip below h 24
    log("A shell: graft the v41 interface tip")
    v41 = A.to_h(cq.importers.importStep(str(STEP_OUT / "dome_A_v41_base.step")).val())
    v41 = A.oriented(v41)
    tip = box(-140, 140, L.Y_SPLIT, 20, -10, L.TIP_GRAFT_H)
    s = s.cut(tip).fuse(largest(v41.intersect(tip), "v41 tip"))
    s = largest(s.clean(), "A shell grafted")
    log("A shell: openings and features")
    for x, y in L.BOSSES_ADAPTER:
        if y < L.Y_SPLIT:
            s = s.cut(cq.Solid.makeCylinder(LA.INSERT_R, LA.INSERT_DEPTH + 1, cq.Vector(x, y, -1)))
    for x in (L.PI["x"][0] + 3.5, L.PI["x"][1] - 3.5):
        for y in (L.PI["y"][0] + 3.5, L.PI["y"][1] - 3.5):
            s = s.cut(cq.Solid.makeCylinder(1.25, 7.0, cq.Vector(x, y, LA.FLOOR)))
    for x, y in cover_screws():
        hb = L.h_under(y) - L.COVER_T
        s = s.cut(cq.Solid.makeCylinder(2.0, 7.5, cq.Vector(x, y, hb - 7.0)))
    # inserts for the two screw-on rim hooks (strip top, just behind the dish's bottom edge)
    for sx in (1, -1):
        xc = sx * sum(L.RIM_HOOK["x"]) / 2
        s = s.cut(cq.Solid.makeCylinder(2.0, 6.0, cq.Vector(xc, L.Y_A_STRIP[1] - 5.0, L.STRIP_TOP_H - 0.01)))
    # B sockets: side packs on the spine faces, B3 on the strip's rear face
    for side in (1, -1):
        o, a, b = side_conn(side)
        s = add_socket(s, o, a, b)
    o, a, b = b3_conn()
    s = add_socket(s, o, a, b)
    # side-pack latch notches in the spine walls
    for side in (1, -1):
        y0 = L.SIDE_LATCH_Y
        hz = L.h_under(y0) - 18
        xa, xb = sorted((side * (L.A_X - 1.6), side * (L.A_X + 0.1)))
        s = s.cut(box(xa, xb, y0 - 5, y0 + 5, hz - 3, hz + 3))
    # ports on the strip's end faces
    for pt in L.PORTS:
        x0 = pt["side"] * L.X_OUT
        h = L.h_under(pt["y"]) - L.COVER_T - pt["h"]
        s = s.cut(cq.Solid.makeCylinder(pt["hole_r"], 12, cq.Vector(x0 - pt["side"] * 6, pt["y"], h), cq.Vector(pt["side"], 0, 0)))
    # cord tongue on the rim (the groove is in the cover, so the cover prints inner face down)
    t = L.TONGUE
    tongue = (round_plan_prism(-t["inner"], -10, 200).cut(round_plan_prism(-t["outer"], -11, 201))
              .intersect(slab(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, L.COVER_T - t["h"], L.COVER_T + 0.01)))
    s = s.fuse(tongue)
    return largest(s.clean(), "A shell final")


def build_rim_hook():
    """Right rim hook (h frame): a foot screwed to the strip top and a lip over the dish's bottom-edge face."""
    rh = L.RIM_HOOK
    face_h = -9.5 - 6.56
    xa, xb = rh["x"]
    yf = L.Y_A_STRIP[1]
    foot = box(xa, xb, yf - 10.0, L.Y_THICK - 0.3, L.STRIP_TOP_H - 3.0, L.STRIP_TOP_H)
    post = box(xa, xb, yf - 3.5, L.Y_THICK - 0.3, face_h - rh["cl"] - 2.0, L.STRIP_TOP_H - 2.9)
    lip = box(xa, xb, L.Y_THICK - 0.3, L.Y_THICK + rh["lip"], face_h - rh["cl"] - 2.0, face_h - rh["cl"])
    lead = (cq.Workplane("YZ", origin=(xa, 0, 0)).polyline(
        [(L.Y_THICK + rh["lip"] - rh["lead"], face_h - rh["cl"] + 0.01), (L.Y_THICK + rh["lip"] + 0.01, face_h - rh["cl"] + 0.01),
         (L.Y_THICK + rh["lip"] + 0.01, face_h - rh["cl"] - rh["lead"])]).close().extrude(xb - xa).val())
    hook = foot.fuse(post).fuse(lip).cut(lead)
    xc = (xa + xb) / 2
    hook = hook.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(xc, yf - 5.0, L.STRIP_TOP_H - 8)))
    hook = hook.cut(cq.Solid.makeCone(3.3, 0, 3.3, cq.Vector(xc, yf - 5.0, L.STRIP_TOP_H - 3.01), cq.Vector(0, 0, 1)))
    return largest(hook.clean(), "rim hook")


def cover_screws():
    pts = []
    # boss centres 5.5 in from the outer face, so each r 4 boss overlaps its 2 mm wall by 0.5
    for y in (-20.0, -55.0):
        pts += [(sx * (x_r(y) - 5.5), y) for sx in (1, -1)]
    for y in (-76.0, -147.5):
        pts += [(sx * (L.A_X - 5.0), y) for sx in (1, -1)]
    for x in (-121.0, -73.0, -25.0, 25.0, 73.0, 121.0):      # rev 3: clear of the B3 socket at x 0
        pts.append((x, L.Y_A_STRIP[0] + 5.5))
    return pts


# ---------------- A cover ----------------
def build_a_cover():
    log("A cover")
    c = poly_prism(a_plan(), -10, 200, r=L.R_V).intersect(slab(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, 0.0, L.COVER_T))
    tz = L.THICK_ZONE                                    # thicken inward so the leg pocket keeps a 2 mm floor
    thick = box(-tz["x"], tz["x"], tz["y"][0], tz["y"][1], -10, 300).intersect(
        slab(tz["y"][0] - 1, tz["y"][1] + 1, L.COVER_T - 0.01, L.LEG["pocket"] + L.POCKET_FLOOR))
    for x, y in cover_screws():                          # clear of the shell's cover-screw bosses (r 3.5)
        thick = thick.cut(cq.Solid.makeCylinder(4.0, 310, cq.Vector(x, y, -10)))
    c = c.fuse(thick)
    for mir in (1, -1):                                   # keep the pack spaces clear of the outline fillets
        sp = poly_prism(side_plan(g=0.01), -10, 200)
        c = c.cut(sp if mir > 0 else sp.mirror("YZ"))
    g = L.GROOVE
    groove = (round_plan_prism(-g["inset"], -10, 200).cut(round_plan_prism(-g["inset"] - g["width"], -11, 201))
              .intersect(slab(L.Y_A_STRIP[0] - 5, L.Y_THIN + 5, L.COVER_T - g["depth"], L.COVER_T + 1.0)))
    c = c.cut(groove)
    # leg pocket (outer face) and hinge
    lg = L.LEG
    y0, y1 = lg["hinge_y"] - lg["l"] - L.FOOT["end"] - 1.0, lg["hinge_y"] + 2.0
    px = lg["pocket_x"]                                   # leg +-45 plus the clutch's 1.5 mm axial play
    c = c.cut(box(-px, px, y0, y1, -10, 300).intersect(slab(y0 - 1, y1 + 1, -1, lg["pocket"])))
    # PCB standoffs on the inner face, cover screws (countersunk from outside)
    # window for the aluminium heat insert's land (the insert flange bonds to the thickened inner face)
    ld, fl = L.HEAT_INSERT["land"], L.HEAT_INSERT["flange"]
    c = c.cut(box(-ld["x"] - 0.2, ld["x"] + 0.2, ld["y"][0] - 0.2, ld["y"][1] + 0.2, -10, 300)
              .intersect(slab(ld["y"][0] - 2, ld["y"][1] + 2, -1.0, L.LEG["pocket"] + L.POCKET_FLOOR + 1.0)))
    c = c.cut(box(-fl["x"] - 0.2, fl["x"] + 0.2, fl["y"][0] - 0.2, fl["y"][1] + 0.2, -10, 300)     # rabbet for the lip
              .intersect(slab(fl["y"][0] - 2, fl["y"][1] + 2, fl["z"][0] - 0.1, L.LEG["pocket"] + L.POCKET_FLOOR + 1.0)))
    for x, y in cover_screws():
        hb = L.h_under(y)
        c = c.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y, hb - 8)))
        c = c.cut(cq.Solid.makeCone(3.3, 0, 3.3, cq.Vector(x, y, hb + 0.01), cq.Vector(0, 0, -1)))
    # sealed blister round the hinge: a block on the inner face, then the hinge bays cut from outside
    H = L.HINGE
    hy0, hh0 = hinge_axis()
    hi = L.h_under(hy0) - L.COVER_T
    c = c.fuse(box(-38.0, 36.0, hy0 - 17.5, hy0 + 17.5, hh0 - 25.0, hi + 6.0)
               .intersect(envelope(hy0 - 18, hy0 + 18, inset=0.0)))   # capped at the tilted underside
    c = c.cut(box(-px, px, y0, y1, -10, 300).intersect(slab(y0 - 1, y1 + 1, -1, lg["pocket"])))  # pocket again
    # bays: barrel halves, knuckle and screw head (r 14 + 0.65), thumbwheel (r 15 + 0.5)
    c = c.cut(cq.Solid.makeCylinder(H["r"] + 0.65, 31.0 + 24.6, cq.Vector(-24.6, hy0, hh0), cq.Vector(1, 0, 0)))
    w = H["wheel"]
    c = c.cut(cq.Solid.makeCylinder(w["r"] + 0.5, w["x"][1] - w["x"][0] + 3.1, cq.Vector(w["x"][0] - 2.6, hy0, hh0),
                                    cq.Vector(1, 0, 0)))              # the wheel backs off 2 mm to unlock
    # M5 heat-set inserts (blind, sealed) for the two screws that hold the knuckle up into the blister
    for y in hinge_screws():
        c = c.cut(cq.Solid.makeCylinder(3.5, 11.0, cq.Vector(0.0, y, hh0 - 20.5)))    # M5 insert, 7 x 10
    return largest(c.clean(), "cover")


def hinge_screws():
    hy, _ = hinge_axis()
    return [hy + L.HINGE["knuckle_screw_y"], hy - L.HINGE["knuckle_screw_y"]]


def dog_teeth(x0, x1, phase):
    """36 square dog teeth (5 deg wide, 10 deg pitch) on the ring r 10..14 round the hinge axis, x0..x1 (h frame)."""
    H = L.HINGE
    hy, hh = hinge_axis()
    r0, r1 = H["ring"]
    out = None
    for k in range(H["teeth"]):
        a0 = math.radians((2 * k + phase) * 5.0)
        a1 = a0 + math.radians(5.0)
        arc = [a0 + (a1 - a0) * i / 4 for i in range(5)]
        pts = [(r1 * math.cos(a), r1 * math.sin(a)) for a in arc] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in arc[::-1]]
        t = cq.Workplane("YZ", origin=(x0, hy, hh)).polyline(pts).close().extrude(x1 - x0).val()
        out = t if out is None else out.fuse(t)
    return out


def build_hinge():
    """Positive-lock hinge (h frame): knuckle, left and right barrel halves, thumbwheel, M6 cap screw."""
    H = L.HINGE
    hy, hh = hinge_axis()
    cyl = lambda r, x0, x1: cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, hy, hh), cq.Vector(1, 0, 0))  # noqa: E731
    th = H["tooth_h"]
    kx0, kx1 = H["knuckle_x"]
    # knuckle: body, teeth on its left face (phase 1), M6 thread (5.0 tap drill), wave-spring counterbore on its right
    kn = cyl(H["r"], kx0, kx1).fuse(dog_teeth(kx0 - th, kx0 + 0.01, 1))
    kn = kn.cut(cyl(2.5, kx0 - th - 1, kx1 + 1)).cut(cyl(7.0, kx1 - 1.2, kx1 + 1))
    kn = kn.cut(box(-20, 20, hy - 20, hy + 20, hh + H["r"] - 3.0, hh + 40))          # flat underside for the screw heads
    for y in hinge_screws():                                                         # 2 x M5 up into the blister inserts
        kn = kn.cut(cq.Solid.makeCylinder(2.7, 40, cq.Vector(0.0, y, hh - 20)))
        kn = kn.cut(cq.Solid.makeCylinder(4.5, 20, cq.Vector(0.0, y, hh + 5.0)))
    # barrel halves: bodies, dog teeth on the left half's right face (phase 0), clearance bores on the screw,
    # slots for the leg tongues, M4 cross bolts
    bl0, bl1 = H["barrel_l"]
    left = cyl(H["r"], bl0, bl1 - th).fuse(dog_teeth(bl1 - th - 0.01, bl1, 0)).cut(cyl(3.1, bl0 - 1, bl1 + 1))
    right = cyl(H["r"], *H["barrel_r"]).cut(cyl(3.1, H["barrel_r"][0] - 1, H["barrel_r"][1] + 1))
    t0, t1 = L.LEG["tongue"]
    parts = []
    for part, sx in ((left, -1), (right, 1)):
        xa, xb = sorted((sx * t0, sx * t1))
        part = part.cut(box(xa - 0.05, xb + 0.05, hy - 20, hy - 5.0, -10, 300).intersect(slab(hy - 21, hy - 4, -0.05, L.LEG["t"] + 0.05)))
        part = part.cut(cq.Solid.makeCylinder(2.2, 60, cq.Vector(sx * 15.0, hy - 9.0, hh - 30)))
        parts.append(largest(part.clean(), "barrel half"))
    w = H["wheel"]
    wheel = cyl(w["r"], *w["x"]).cut(cyl(2.5, w["x"][0] - 1, w["x"][1] + 1))
    screw = cyl(H["screw_d"] / 2, w["x"][0], H["head"]["x"][0]).fuse(cyl(H["head"]["r"], *H["head"]["x"]))
    kc = kn.clean()                                  # clean() can merge the tooth faces into an invalid solid
    return dict(knuckle=largest(kc if kc.isValid() else kn, "knuckle"), barrel_l=parts[0], barrel_r=parts[1], wheel=wheel,
                screw=screw)


def build_heat_insert():
    """6061 heat insert (h frame): land through the cover window onto the folded leg, 1 mm lip in the cover's rabbet,
    four tapped bosses for the PCB; the converters sit on a gap pad straight on the plate top."""
    hi = L.HEAT_INSERT
    ld, fl, bs = hi["land"], hi["flange"], hi["boss"]
    part = box(-ld["x"], ld["x"], ld["y"][0], ld["y"][1], -10, 300).intersect(
        slab(ld["y"][0] - 1, ld["y"][1] + 1, ld["z"][0], ld["z"][1] + 0.01))
    part = part.fuse(box(-fl["x"], fl["x"], fl["y"][0], fl["y"][1], -10, 300).intersect(
        slab(fl["y"][0] - 1, fl["y"][1] + 1, fl["z"][0], fl["z"][1])))
    fz = fl["z"][1]
    for pk in hi["pockets"]:
        cut = box(pk["x"][0], pk["x"][1], pk["y"][0], pk["y"][1], -10, 300).intersect(
            slab(pk["y"][0] - 1, pk["y"][1] + 1, fz - hi["pocket_depth"], fz + 1.0))
        for x, y in L.PCB_STANDOFFS:
            cut = cut.cut(cq.Solid.makeCylinder(hi["island_r"], 310, cq.Vector(x, y, -10)))
        part = part.cut(cut)
    for x, y in L.PCB_STANDOFFS:
        col = lambda r: cq.Solid.makeCylinder(r, 310, cq.Vector(x, y, -10))   # noqa: E731  (tops parallel to the board)
        part = part.fuse(col(bs["r"]).intersect(slab(y - 5, y + 5, bs["z"][0] - 0.01, bs["z"][1])))
        part = part.cut(col(1.25).intersect(slab(y - 5, y + 5, 5.0, bs["z"][1] + 0.5)))
    return largest(part.clean(), "heat insert")


def hinge_axis():
    """Leg hinge axis (y, h): at the hinge end of the pocket, at the folded leg's mid-thickness."""
    y = L.LEG["hinge_y"]
    return y, L.h_under(y) - L.LEG["pocket"] + L.LEG["t"] / 2 + 0.5


# ---------------- leg ----------------
def build_leg():
    """Folded pose (h frame): 4 mm plate in the pocket from the hinge toward the thick end, two tongues into the barrel
    halves (one M4 cross bolt each), stake holes at the foot; TPU foot over the end."""
    lg, F = L.LEG, L.FOOT
    hy, hh = hinge_axis()
    ye = hy - lg["l"]
    lay = lambda y0, y1, t0, t1: slab(y0 - 1, y1 + 1, t0, t1)  # noqa: E731
    plate = box(-lg["w"] / 2, lg["w"] / 2, ye, hy - 16.0, -10, 300).intersect(lay(ye, hy, 0.0, lg["t"]))
    plate = plate.cut(box(-6.5, 6.5, hy - 20.0, hy, -10, 300))                       # clear the knuckle screw heads
    t0, t1 = lg["tongue"]
    for sx in (1, -1):
        xa, xb = sorted((sx * t0, sx * t1))
        plate = plate.fuse(box(xa, xb, hy - 16.5, hy - 5.0, -10, 300).intersect(lay(hy - 17, hy, 0.0, lg["t"])))
        plate = plate.cut(cq.Solid.makeCylinder(2.2, 60, cq.Vector(sx * 15.0, hy - 9.0, hh - 30)))
        plate = plate.cut(cq.Solid.makeCylinder(F["stake_r"], 400, cq.Vector(sx * F["stake_x"], ye + 5.0, -100)))
    foot = box(-lg["w"] / 2, lg["w"] / 2, ye - F["end"], ye + F["over"], -10, 300).intersect(lay(ye - F["end"], ye + F["over"], -F["lip"], lg["t"]))
    foot = foot.cut(box(-lg["w"] / 2 - 1, lg["w"] / 2 + 1, ye, ye + F["over"] + 1, -10, 300).intersect(lay(ye, ye + F["over"] + 1, 0.0, lg["t"] + 1)))
    for sx in (1, -1):
        foot = foot.cut(cq.Solid.makeCylinder(F["stake_r"], 400, cq.Vector(sx * F["stake_x"], ye + 5.0, -100)))
    return largest(plate.clean(), "leg plate"), largest(foot.clean(), "foot")


# ---------------- B packs ----------------
def pack_shell(plan, y_rng, top_h, dish_h, slide_dir):
    """Generic pack: plan polygon, top = top_h (or the dish, cut with the docking path), underside plane; returns
    (base, lid). slide_dir: +1/-1 for the side packs (x direction of the final inward slide), 0 for B3."""
    y0, y1 = y_rng
    body = poly_prism(plan, top_h, 200).intersect(envelope(y0 - 2, y1 + 2))       # sharp plan corners: a fillet on the
                                                                                    # inside corner would bulge into A
    body0 = body                                             # the lid layer is far below anything the dish cuts reach
    if dish_h is not None:
        # dish copies along the docking path (final 3 mm inward slide) plus 0.6 clearance; direct cuts (the pack
        # starts inside the dish envelope, so the robust_cut 20 % guard does not apply here)
        # the whole docking path (push up 4 mm, slide 3 mm inward) x clearance in several directions
        sd, dr = L.SIDE_DOCK["slide"], L.SIDE_DOCK["drop"]
        path = [(sx, sh) for sx in (0.0, sd / 2, sd) for sh in (0.0, dr / 2, dr) if sh == 0.0 or sx == sd]
        for sx, sh in path:
            for cx, cy, ch in ((0.0, 0.0, 0.6), (0.6, 0.0, 0.0), (-0.6, 0.0, 0.0), (0.42, 0.0, 0.42), (-0.42, 0.0, 0.42),
                               (0.0, 0.6, 0.0), (0.0, -0.6, 0.0), (0.35, 0.35, 0.35), (0.35, -0.35, 0.35),
                               (0.0, 0.42, 0.42), (0.0, -0.42, 0.42), (0.8, 0.0, 0.3), (0.0, 0.0, 1.0), (0.6, 0.0, 0.8)):
                t = cq.Vector(slide_dir * (-sx + cx), cy, -sh + ch)
                try:                                         # keep a cut only if it leaves the body whole
                    r = body.cut(dish_h.translate(t))
                    sols = sorted(r.Solids(), key=lambda q: -q.Volume())
                    if (sols and sols[0].isValid() and sols[0].Volume() > 0.85 * body.Volume()
                            and abs(sols[0].BoundingBox().zmax - body.BoundingBox().zmax) < 0.05
                            and abs(sols[0].BoundingBox().ymin - body.BoundingBox().ymin) < 0.1):    # underside intact
                        body = sols[0]
                    else:
                        log(f"    pack dish cut at {tuple(round(v, 2) for v in t)} rejected")
                except Exception:
                    log(f"    pack dish cut at {tuple(round(v, 2) for v in t)} failed")
    lid = body0.intersect(slab(y0 - 5, y1 + 5, 0.0, L.PACK_FLOOR))
    base = body.cut(slab(y0 - 5, y1 + 5, -1.0, L.PACK_FLOOR + L.PACK_BOND))
    cav = poly_prism(plan if False else plan, top_h, 200).intersect(envelope(y0 - 2, y1 + 2, inset=L.PACK_FLOOR + L.PACK_BOND - 0.01))
    return base, lid, body


def inset_poly(pts, d):
    w = cq.Workplane("XY").polyline(pts).close().wires().val().offset2D(-d, "intersection")[0]
    return [(v.X, v.Y) for v in w.Vertices()]


def build_side_pack(dish_h):
    log("side pack")
    plan = side_plan()
    base, lid, body = pack_shell(plan, (L.Y_A_STRIP[1] + L.GAP, L.Y_THIN), -3.6, dish_h, +1)   # below the recess floor
    # hollow: inset plan, top skin follows the dish (cut by the dish moved 2.2 toward the pack), open underside
    cav = poly_prism(inset_poly(plan, L.PACK_WALL), -3.6 + L.PACK_WALL, 200).intersect(
        envelope(L.Y_A_STRIP[1] - 1, L.Y_THIN + 2, inset=L.PACK_FLOOR + L.PACK_BOND - 0.01))
    for dx in (0.0, -3.0):
        cav = largest(cav.cut(dish_h.translate(cq.Vector(dx, 0, 0.6 + L.PACK_WALL))), "pack cavity dish cut")
    base = base.cut(cav)
    yc, hc = L.SIDE_CONN["y"], L.h_under(L.SIDE_CONN["y"]) - L.SIDE_CONN["h"]
    base = base.fuse(box(L.A_X + 0.05, L.A_X + L.GAP + 0.01, yc - 7, yc + 7, hc - 14, hc + 14))   # pad bridges the gap
    base = add_plug(base, (L.A_X + 0.05, yc, hc), (0, 1, 0), (0, 0, 1))  # a along y, b along h; inward = +x
    # latch arm on the inner face (flexure with a tooth into the spine notch)
    y0 = L.SIDE_LATCH_Y
    hz = L.h_under(y0) - 18
    arm = box(L.A_X + L.GAP - 0.01, L.A_X + L.GAP + 1.6, y0 - 4, y0 + 4, hz - 22, hz + 2)
    tooth = box(L.A_X + L.GAP - 1.6, L.A_X + L.GAP + 0.01, y0 - 4, y0 + 4, hz - 2, hz + 2)
    base = base.cut(box(L.A_X + L.GAP - 0.1, L.A_X + L.GAP + 3.2, y0 - 5.0, y0 + 5.0, hz - 19, hz + 3)).fuse(arm).fuse(tooth)
    # the arm's root (hz - 22..-19) is in the wall on the dish side; the tooth end is free (the underside is at hz + 18)
    return largest(base.clean(), "side base"), largest(lid.clean(), "side lid")


def build_b3():
    log("B3")
    x, (y0, y1) = L.X_OUT, L.Y_B3
    plan = [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    base, lid, body = pack_shell(plan, (y0, y1), L.STRIP_TOP_H, None, 0)
    cav = poly_prism(inset_poly(plan, L.PACK_WALL), L.STRIP_TOP_H + L.PACK_WALL, 200).intersect(
        envelope(y0 - 2, y1 + 2, inset=L.PACK_FLOOR + L.PACK_BOND - 0.01))
    base = base.cut(cav)
    hc = L.h_under(L.Y_A_STRIP[0]) - L.B3_CONN["h"]
    xc = L.B3_CONN["x"]
    base = base.fuse(box(xc - 14, xc + 14, y1 - 0.01, L.Y_A_STRIP[0], hc - 8, hc + 8))         # pad bridges the gap
    base = add_plug(base, (L.B3_CONN["x"], L.Y_A_STRIP[0], hc), (0, 0, 1), (-1, 0, 0))   # inward = -y (into B3)
    btn = cq.Solid.makeCylinder(5.0, 3, cq.Vector(0, (y0 + y1) / 2, L.STRIP_TOP_H - 1))
    base = base.cut(btn)
    return largest(base.clean(), "B3 base"), largest(lid.clean(), "B3 lid")


# ---------------- cells (zones, h frame) ----------------
def cell_slots():
    """Dict pack -> list of (x0, x1, y0, y1, layer) cell boxes; cylinders built from them in contents()."""
    out = {"A": [], "B_side_r": [], "B3": []}
    w, sl, ly = L.SLOT, L.SLOTL, L.LAYER
    # strips: 3 along x, 1 row, 3 layers (9 slots, 8 cells; A's spare slot holds the fuse block)
    for key, (ya, yb) in (("B3", L.Y_B3),):          # rev 3: A holds a bought 99 Wh brick (L.BRICK), not loose cells
        yc = (ya + yb) / 2
        for i in range(3):
            xc = -sl + i * sl
            for k in range(3):
                if i == 1 and k == 1:                 # spare slot: the B3 socket / plug and (in A) the fuse block
                    continue
                out[key].append((xc - sl / 2, xc + sl / 2, yc - w / 2, yc + w / 2, k, "x"))
    # side pack: thick row 3 columns x 2 layers, thin row 2 outer columns x 1 layer
    x1 = L.X_OUT - L.PACK_WALL
    y0 = L.Y_A_STRIP[1] + L.GAP + L.PACK_WALL
    # cells lie parallel to the 13 deg underside: their end discs swing r sin(13) = 2.4 past the axis point, so rows
    # start 2.7 in and step 70.6 along the axis (0.4 axial gap)
    c13 = math.cos(math.radians(L.BASE_ANGLE))
    r0, r1 = y0 + 2.7, y0 + 2.7 + 70.6 * c13
    for i in range(3):
        for k in range(2):
            out["B_side_r"].append((x1 - (i + 1) * w, x1 - i * w, r0, r0 + L.CELL["l"] * c13, k, "y"))
    for i in range(2):
        out["B_side_r"].append((x1 - (i + 1) * w, x1 - i * w, r1, r1 + L.CELL["l"] * c13, 0, "y"))
    return out


def cell_solids(slots, floor=None):
    floor = L.PACK_FLOOR + L.PACK_BOND if floor is None else floor
    sols = []
    for x0, x1, y0, y1, k, ax in slots:
        ym = (y0 + y1) / 2
        hb = L.h_under(ym if ax == "x" else max(y0, y1)) - floor - 0.5 - k * L.LAYER - L.CELL["d"] / 2
        if ax == "x":
            c = cq.Solid.makeCylinder(L.CELL["d"] / 2, L.CELL["l"], cq.Vector((x0 + x1) / 2 - L.CELL["l"] / 2, ym, hb), cq.Vector(1, 0, 0))
        else:
            # cells along y follow the underside slope: build at the slot's lowest point, then tilt with the plane
            c = cq.Solid.makeCylinder(L.CELL["d"] / 2, L.CELL["l"], cq.Vector((x0 + x1) / 2, y0, 0), cq.Vector(0, 1, 0))
            ang = -math.degrees(math.atan2(L.D_THICK - L.D_THIN, L.Y_THIN - L.Y_THICK))
            hb0 = L.h_under(y0) - floor - 0.5 - k * L.LAYER - L.CELL["d"] / 2
            c = c.rotate(cq.Vector((x0 + x1) / 2, y0, 0), cq.Vector((x0 + x1) / 2 + 1, y0, 0), ang).translate(cq.Vector(0, 0, hb0))
        sols.append(c)
    return sols


# ---------------- export ----------------
def export(shape_h, name, stl=True, frame="h"):
    from OCP.ShapeFix import ShapeFix_Shape
    d = A.oriented(A.to_dish(shape_h) if frame == "h" else shape_h)
    path = STEP_OUT / f"dome_{V}_{name}.step"
    f = ShapeFix_Shape(d.wrapped)
    f.Perform()
    for t in (d, cq.Shape.cast(d.wrapped.Reversed()), cq.Shape.cast(f.Shape())):
        cq.exporters.export(cq.Workplane().add(t), str(path))
        back = cq.importers.importStep(str(path)).val()
        if back.Volume() > 0 and len(back.Solids()) == 1:
            break
    else:
        raise RuntimeError(f"{name}: STEP re-import failed")
    if stl:
        cq.exporters.export(cq.Workplane().add(back), str(STL_OUT / f"dome_{V}_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    log(f"exported {name} ({back.Volume():.0f} mm3)")
    return back


def build_adapter_v52(pieces, left_strip):
    """v41 adapter with the screws moved to BOSSES_ADAPTER and the plate cut to A's footprint (tip + spine)."""
    saved = LA.BOSSES
    LA.BOSSES = L.BOSSES_ADAPTER
    try:
        ad = A.build_adapter(pieces, left_strip)
    finally:
        LA.BOSSES = saved
    keep = poly_prism(a_plan(), -10, 10).cut(box(-200, 200, -300, L.Y_A_STRIP[1] + 0.5, -20, 20))
    return largest(ad.intersect(keep.fuse(box(-60, 60, -170, L.Y_A_STRIP[1] + 0.6, -20, 20))), "adapter v52")


def main(parts=None):
    STEP_OUT.mkdir(exist_ok=True)
    STL_OUT.mkdir(exist_ok=True)
    log("loading dish")
    dish_h = A.load_dish_h()
    pieces, left_strip = A.interface_pieces(dish_h)
    fr = A.crop_box(dish_h, 38, 95, -66, 4, 5, 27)
    flanks = [(1, fr), (-1, A.mirror_x(fr))]
    out = {}
    out["a_shell"] = export(build_a_shell(pieces, flanks), "a_shell")
    cover = build_a_cover()
    out["a_cover"] = export(cover, "a_cover")
    for n, part in build_hinge().items():
        out[f"hinge_{n}"] = export(part, f"hinge_{n}")
    out["heat_insert"] = export(build_heat_insert(), "heat_insert")
    out["adapter"] = export(build_adapter_v52(pieces, left_strip), "adapter")
    sb, sl = build_side_pack(dish_h)
    out["b_side_r"] = export(sb, "b_side_r")
    out["b_side_r_lid"] = export(sl, "b_side_r_lid")
    # left pack = mirror of the right: the dish is mirror-symmetric to 0.01 mm (CLAUDE.md 5) and OCC cuts on the
    # STEP's left half leave invalid solids; the audit checks it against the mirrored right half of the dish
    out["b_side_l"] = export(A.oriented(sb.mirror("YZ")), "b_side_l")
    hk = build_rim_hook()
    out["rim_hook_r"] = export(hk, "rim_hook_r")
    out["rim_hook_l"] = export(A.oriented(hk.mirror("YZ")), "rim_hook_l")
    out["b_side_l_lid"] = export(A.oriented(sl.mirror("YZ")), "b_side_l_lid")
    b3, b3l = build_b3()
    out["b3"] = export(b3, "b3")
    out["b3_lid"] = export(b3l, "b3_lid")
    lp, ft = build_leg()
    out["leg_plate"] = export(lp, "leg_plate")
    out["leg_foot"] = export(ft, "leg_foot")
    log("done")
    return out


if __name__ == "__main__":
    main()
