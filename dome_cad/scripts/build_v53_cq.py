"""Dome v53: adjustable wedge under the Starlink Mini, A sized for its real contents, two side packs that slide on
from behind. Builds every part from scripts/layout_v53.py.

All parts are built in the h frame of build_A_v41_cq (x, y as the dish frame, z = h = -9.5 - z_dish) and exported in
the dish frame. The kick-leg, dog-clutch hinge, heat insert, connector features and export are v52's
(build_v52_cq), pointed at the v53 layout; A's shell and cover, the rail, the connector pocket and the packs are new.

Parts
  a_shell       A: v41 dish interface in the tip, walls, dovetail grooves and connector pockets for the side packs,
                ports on the rear face, open underside
  a_cover       A: sealed underside cover (cord groove), leg pocket, heat-insert window, hinge blister
  adapter       v41 adapter cut to A's footprint inside the recess
  b_side_r/_l   side packs (base with dovetail lip, connector block and latch; bonded underside lid)
  leg_plate, leg_foot, heat_insert, hinge_knuckle / _barrel_l / _barrel_r / _wheel / _screw   as v52

Run: .venv/bin/python scripts/build_v53_cq.py   (~10 min)
"""
import math
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_v52_cq as M     # noqa: E402
import layout_A_v41 as LA    # noqa: E402
import layout_v53 as L       # noqa: E402

M.L, M.V = L, "v53"          # v52's hinge, leg, heat insert, connector and export code read the v53 table
V = "v53"
ROOT = M.ROOT
log, box, largest = A.log, A.box, A.largest
envelope, slab, poly_prism, inset_poly, export = M.envelope, M.slab, M.poly_prism, M.inset_poly, M.export


# ---------------- plan outlines ----------------
def y_at(x):
    """y where the v41 tip diagonal reaches x."""
    (x0, y0), (x1, y1) = LA.OUTLINE[1], LA.OUTLINE[2]
    return y0 + (x - x0) * (y1 - y0) / (x1 - x0)


def a_plan(off=0.0):
    """A's plan: the v41 tip trapezoid until it reaches A_X, then straight back to the tail; off < 0 insets."""
    xt, yt, xs, yb = LA.OUTLINE[1][0] + off, L.Y_THIN + off, L.A_X + off, L.Y_TAIL - off
    yf = y_at(L.A_X)
    return [(-xt, yt), (xt, yt), (xs, yf), (xs, yb), (-xs, yb), (-xs, yf)]


def side_plan(off=0.0):
    x0 = L.A_X + L.GAP
    return [(x0 - off, L.Y_TAIL - off), (L.X_OUT + off, L.Y_TAIL - off), (L.X_OUT + off, L.PACK_FRONT + off),
            (x0 - off, L.PACK_FRONT + off)]


def round_plan_prism(off, h0, h1):
    base = poly_prism(a_plan(), 0.0, 1.0, r=L.R_V)
    f = min(base.Faces(), key=lambda q: q.Center().z)
    w = f.outerWire().offset2D(off, "arc")[0]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, h1 - h0)).translate(cq.Vector(0, 0, h0))


# ---------------- solids that follow the underside ----------------
def under_prism(pts_xu, y0, y1):
    """Prism with an (x, u) profile (u up from the underside) running y0..y1 parallel to the underside."""
    w = cq.Wire.makePolygon([cq.Vector(x, y0, L.h_of(y0, u)) for x, u in pts_xu], close=True)
    vec = cq.Vector(0, y1 - y0, L.h_under(y1) - L.h_under(y0))
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), vec)


def zone_solid(x0, x1, y0, y1, ref, d0, d1):
    """Layout zone: 't' a box d0..d1 below A's top face; 'u' a prism d0..d1 up from the underside (vertical, as v52)."""
    if ref == "t":
        return box(x0, x1, y0, y1, d0, d1)
    return under_prism([(x0, d0), (x1, d0), (x1, d1), (x0, d1)], y0, y1)


def sn_vec(x, s, n):
    return cq.Vector(*L.sn_point(x, s, n))


def sn_prism(pts_xn, s0, s1):
    """Prism with an (x, n) profile square to the slide at s0, running along the slide to s1."""
    w = cq.Wire.makePolygon([sn_vec(x, s0, n) for x, n in pts_xn], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), sn_vec(0, s1, 0) - sn_vec(0, s0, 0))


def tilted_cyl(r, x, s0, n, length):
    """Cylinder parallel to the underside, axis n above it, from s0 along it."""
    return cq.Solid.makeCylinder(r, length, sn_vec(x, s0, n), cq.Vector(*L.SLIDE))


def tilted_box(x0, x1, s0, s1, n0, n1):
    return sn_prism([(x0, n0), (x1, n0), (x1, n1), (x0, n1)], s0, s1)


# ---------------- rail and connector geometry (right side; the left is the mirror) ----------------
def lip_profile(grow=0.0, x_out=None):
    """Dovetail lip (x, u): root RAIL.root wide at the pack face, 45 deg flanks, reaching RAIL.reach into A."""
    rl = L.RAIL
    xf = L.A_X + L.GAP
    xt = xf - rl["reach"]
    xo = xf + 0.01 if x_out is None else x_out
    hw = lambda x: rl["root"] / 2 + (xf - x) + grow  # noqa: E731
    return [(xo, rl["u"] - hw(xo)), (xt - grow, rl["u"] - hw(xt)), (xt - grow, rl["u"] + hw(xt)), (xo, rl["u"] + hw(xo))]


def pocket_box(grow, s0, s1, grow_x=None):
    """Pocket / housing in A's rear corner (grow: clearance, or clearance + wall; grow_x on the inboard side, where the
    latch notch is), open beyond A's side face."""
    b = L.CONN_BLOCK
    gx = grow if grow_x is None else grow_x
    return tilted_box(b["x"][0] - gx, L.A_X + 1.0, s0, s1, b["n"][0] - grow, b["n"][1] + grow)


def conn_frame(side_sign=1):
    """Connector centre on the pocket's end face (h frame); a along x, b along n (N_UP)."""
    c = L.CONN
    return L.sn_point(side_sign * c["x"], c["s_face"], c["n"])


def latch_geometry():
    """Right-side latch (h frame): arm slots in the block, tooth on the arm, notch in A's pocket wall. The arm runs
    along the slide from the block's rear face (its free end, pressed to release) to its root at s arm[1]."""
    b, lt = L.CONN_BLOCK, L.LATCH
    x0, t = b["x"][0], lt["t"]
    n0, n1 = L.CONN["n"] - lt["w"] / 2, L.CONN["n"] + lt["w"] / 2
    s_end = lt["arm"][1]
    slots = [sn_prism([(x0 - 0.1, n0 - 0.8), (x0 + 2 * t, n0 - 0.8), (x0 + 2 * t, n0), (x0 - 0.1, n0)], -15, s_end),
             sn_prism([(x0 - 0.1, n1), (x0 + 2 * t, n1), (x0 + 2 * t, n1 + 0.8), (x0 - 0.1, n1 + 0.8)], -15, s_end),
             sn_prism([(x0 + t, n0 - 0.8), (x0 + 2 * t, n0 - 0.8), (x0 + 2 * t, n1 + 0.8), (x0 + t, n1 + 0.8)], -15, s_end)]
    sa, sb = lt["arm"][0], lt["arm"][0] + 4.0                                # lock face at sa, ramp to sb (lead-in)
    tx = x0 - lt["tooth"]                                                   # engages tooth - clearance into the wall
    prof = [(x0 + 0.01, sa), (tx, sa + 0.3), (tx, sa + 1.0), (x0 + 0.01, sb)]       # (x, s)
    w = cq.Wire.makePolygon([sn_vec(x, sv, n0) for x, sv in prof], close=True)
    tooth = cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), sn_vec(0, 0, n1) - sn_vec(0, 0, n0))
    notch = tilted_box(tx - 0.4, x0 - 0.3, sa - 0.2, sb + 0.4, n0 - 0.4, n1 + 0.4)       # 0.2 play on the lock face
    return slots, tooth, notch


# ---------------- A shell ----------------
def build_a_shell():
    log("A shell: body")
    H = 130.0
    rl = L.RAIL
    body = poly_prism(a_plan(), L.TAIL_TOP_H, H, r=L.R_V)
    body = body.cut(box(-200, 200, L.Y_STEP, 20, -10, 0))                 # in the recess A starts at h 0 (adapter on top)
    body = body.intersect(envelope(L.Y_TAIL - 5, L.Y_THIN + 5, inset=L.COVER_T))
    cav = poly_prism(a_plan(-L.WALL), L.TOP_FLOOR, H, r=L.R_V - L.WALL)
    cav = cav.fuse(poly_prism(a_plan(-L.WALL), L.TAIL_TOP_H + L.TOP_FLOOR, H, r=L.R_V - L.WALL)
                   .intersect(box(-200, 200, -300, L.Y_STEP - L.WALL, -10, H)))
    cav = cav.intersect(envelope(L.Y_TAIL - 5, L.Y_THIN + 5, inset=-5))
    # side walls thickened inward along the rail band; housings round the connector pockets
    b = L.CONN_BLOCK
    for sx in (1, -1):
        band = under_prism([(L.A_X - rl["wall"], L.COVER_T - 0.5), (L.A_X + 0.01, L.COVER_T - 0.5), (L.A_X + 0.01, rl["band"][1]),
                            (L.A_X - rl["wall"], rl["band"][1])], L.Y_TAIL - 1, rl["y_wall"])
        house = pocket_box(b["cl"] + b["wall"], -12.0, b["s"][1] + b["wall"], grow_x=b["cl"] + b["wall_x"])
        for part in (band, house):
            cav = cav.cut(part if sx > 0 else part.mirror("YZ"))
    s = body.cut(cav)
    for x in (L.PI["x"][0] + 3.5, L.PI["x"][1] - 3.5):                     # Pi posts from the top floor
        for y in (L.PI["y"][0] + 3.5, L.PI["y"][1] - 3.5):
            s = s.fuse(cq.Solid.makeCylinder(3.0, L.PI_POSTS, cq.Vector(x, y, LA.FLOOR - 0.01)))
    for x, y in L.COVER_SCREWS:                                             # cover-screw bosses, ending on the cover
        hb = L.h_under(y) - L.COVER_T
        s = s.fuse(cq.Solid.makeCylinder(3.5, 12.0, cq.Vector(x, y, hb - 10.0)).intersect(poly_prism(a_plan(-0.01), -10, 200))
                   .intersect(envelope(y - 5, y + 5, inset=L.COVER_T)))
    for x, y in L.BOSSES_ADAPTER:                                           # adapter-screw bosses behind the tip
        if y < L.Y_SPLIT:
            s = s.fuse(cq.Solid.makeCylinder(LA.BOSS_R, 10.0 - LA.FLOOR, cq.Vector(x, y, LA.FLOOR - 0.01)))
    s = largest(s.clean(), "A shell body")
    log("A shell: graft the v41 interface tip")
    v41 = A.oriented(A.to_h(cq.importers.importStep(str(M.STEP_OUT / "dome_A_v41_base.step")).val()))
    tip = box(-140, 140, L.Y_SPLIT, 20, -10, L.TIP_GRAFT_H).intersect(poly_prism(a_plan(), -10, 200, r=L.R_V))
    s = s.cut(tip).fuse(largest(v41.intersect(tip), "v41 tip"))
    s = largest(s.clean(), "A shell grafted")
    log("A shell: openings and features")
    for x, y in L.BOSSES_ADAPTER:
        if y < L.Y_SPLIT:
            s = s.cut(cq.Solid.makeCylinder(LA.INSERT_R, LA.INSERT_DEPTH + 1, cq.Vector(x, y, -1)))
    for x in (L.PI["x"][0] + 3.5, L.PI["x"][1] - 3.5):
        for y in (L.PI["y"][0] + 3.5, L.PI["y"][1] - 3.5):
            s = s.cut(cq.Solid.makeCylinder(1.25, 7.0, cq.Vector(x, y, LA.FLOOR)))
    for x, y in L.COVER_SCREWS:
        hb = L.h_under(y) - L.COVER_T
        s = s.cut(cq.Solid.makeCylinder(2.0, 7.5, cq.Vector(x, y, hb - 7.0)))
    # dovetail grooves (open at the rear face), connector pockets, sockets, latch notches
    slots, tooth, notch = latch_geometry()
    for sx in (1, -1):
        mir = (lambda q: q) if sx > 0 else (lambda q: q.mirror("YZ"))  # noqa: E731
        s = s.cut(mir(under_prism(lip_profile(grow=L.RAIL["cl"], x_out=L.A_X + 0.5), L.Y_TAIL - 1, rl["groove_y1"])))
        s = s.cut(mir(pocket_box(b["cl"], -12.0, b["s"][1])))
        s = s.cut(mir(notch))
        s = M.add_socket(s, conn_frame(sx), (1, 0, 0), L.N_UP)                # inward = along the slide, into A
    # ports on the rear face
    for pt in L.PORTS:
        s = s.cut(cq.Solid.makeCylinder(pt["hole_r"], 8, cq.Vector(pt["x"], L.Y_TAIL - 3, L.h_of(L.Y_TAIL, pt["u"])), cq.Vector(0, 1, 0)))
    t = L.TONGUE                                                            # cord tongue on the rim
    tongue = (round_plan_prism(-t["inner"], -10, 200).cut(round_plan_prism(-t["outer"], -11, 201))
              .intersect(slab(L.Y_TAIL - 5, L.Y_THIN + 5, L.COVER_T - t["h"], L.COVER_T + 0.01)))
    s = s.fuse(tongue)
    return largest(s.clean(), "A shell final")


# ---------------- A cover (v52's, on v53's plan) ----------------
def build_a_cover():
    log("A cover")
    yr = (L.Y_TAIL - 5, L.Y_THIN + 5)
    c = poly_prism(a_plan(), -10, 200, r=L.R_V).intersect(slab(*yr, 0.0, L.COVER_T))
    tz = L.THICK_ZONE
    thick = box(-tz["x"], tz["x"], tz["y"][0], tz["y"][1], -10, 300).intersect(
        slab(tz["y"][0] - 1, tz["y"][1] + 1, L.COVER_T - 0.01, L.LEG["pocket"] + L.POCKET_FLOOR))
    for x, y in L.COVER_SCREWS:
        thick = thick.cut(cq.Solid.makeCylinder(4.0, 310, cq.Vector(x, y, -10)))
    c = c.fuse(thick)
    g = L.GROOVE
    groove = (round_plan_prism(-g["inset"], -10, 200).cut(round_plan_prism(-g["inset"] - g["width"], -11, 201))
              .intersect(slab(*yr, L.COVER_T - g["depth"], L.COVER_T + 1.0)))
    c = c.cut(groove)
    lg = L.LEG
    y0, y1 = lg["hinge_y"] - lg["l"] - L.FOOT["end"] - 1.0, lg["hinge_y"] + 2.0
    px = lg["pocket_x"]
    c = c.cut(box(-px, px, y0, y1, -10, 300).intersect(slab(y0 - 1, y1 + 1, -1, lg["pocket"])))
    ld, fl = L.HEAT_INSERT["land"], L.HEAT_INSERT["flange"]
    c = c.cut(box(-ld["x"] - 0.2, ld["x"] + 0.2, ld["y"][0] - 0.2, ld["y"][1] + 0.2, -10, 300)
              .intersect(slab(ld["y"][0] - 2, ld["y"][1] + 2, -1.0, lg["pocket"] + L.POCKET_FLOOR + 1.0)))
    c = c.cut(box(-fl["x"] - 0.2, fl["x"] + 0.2, fl["y"][0] - 0.2, fl["y"][1] + 0.2, -10, 300)
              .intersect(slab(fl["y"][0] - 2, fl["y"][1] + 2, fl["z"][0] - 0.1, lg["pocket"] + L.POCKET_FLOOR + 1.0)))
    for x, y in L.COVER_SCREWS:
        hb = L.h_under(y)
        c = c.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y, hb - 8)))
        c = c.cut(cq.Solid.makeCone(3.3, 0, 3.3, cq.Vector(x, y, hb + 0.01), cq.Vector(0, 0, -1)))
    H = L.HINGE
    hy0, hh0 = M.hinge_axis()
    hi = L.h_under(hy0) - L.COVER_T
    c = c.fuse(box(-38.0, 36.0, hy0 - 17.5, hy0 + 17.5, hh0 - 25.0, hi + 6.0).intersect(envelope(hy0 - 18, hy0 + 18, inset=0.0)))
    c = c.cut(box(-px, px, y0, y1, -10, 300).intersect(slab(y0 - 1, y1 + 1, -1, lg["pocket"])))
    c = c.cut(cq.Solid.makeCylinder(H["r"] + 0.65, 31.0 + 24.6, cq.Vector(-24.6, hy0, hh0), cq.Vector(1, 0, 0)))
    w = H["wheel"]
    c = c.cut(cq.Solid.makeCylinder(w["r"] + 0.5, w["x"][1] - w["x"][0] + 3.1, cq.Vector(w["x"][0] - 2.6, hy0, hh0), cq.Vector(1, 0, 0)))
    for y in M.hinge_screws():
        c = c.cut(cq.Solid.makeCylinder(3.5, 11.0, cq.Vector(0.0, y, hh0 - 20.5)))
    return largest(c.clean(), "cover")


# ---------------- side packs ----------------
SLIDE_STEPS = [float(d) for d in range(0, int((L.PACK_FRONT - L.Y_THICK) / L.SLIDE[1]) + 9, 4)]   # home back past the dish edge
CLEAR_DIRS = [(0.0, 0.0, 0.6), (0.6, 0.0, 0.0), (-0.6, 0.0, 0.0), (0.42, 0.0, 0.42), (-0.42, 0.0, 0.42), (0.0, 0.0, 1.0)]


def swept_cut(body, dish_c, dz_extra=0.0, steps=None, dirs=None, label="pack", probe=None):
    """Cut `body` by the dish at every position along the slide-on path (the pack moves back along the underside
    from home, so the dish moves forward along it relative to the pack), keeping a cut only if it leaves one whole
    solid with the underside intact. Rejected cuts are logged; the audit checks the result."""
    t0 = time.time()
    bad = 0
    for d in steps or SLIDE_STEPS:
        for cx, cy, ch in dirs or CLEAR_DIRS:
            t = cq.Vector(cx, d * L.SLIDE[1] + cy, d * L.SLIDE[2] + ch + dz_extra)
            try:
                r = body.cut(dish_c.translate(t))
                sols = sorted(r.Solids(), key=lambda q: -q.Volume())
                ok = (sols and sols[0].isValid() and sols[0].Volume() > 0.8 * body.Volume()
                      and abs(sols[0].BoundingBox().zmax - body.BoundingBox().zmax) < 0.05)
                if ok and probe is not None:          # some cut sequences leave a "valid" solid that later booleans empty
                    ok = sols[0].cut(probe).Volume() > 0.5 * sols[0].Volume()
                if ok:
                    body = sols[0]
                else:
                    bad += 1
                    log(f"    rejected cut at {tuple(round(v, 2) for v in t.toTuple())}")
            except Exception:
                bad += 1
                log(f"    failed cut at {tuple(round(v, 2) for v in t.toTuple())}")
    log(f"  {label}: swept dish cut {time.time() - t0:.0f} s, {bad} cut(s) rejected (audit verifies)")
    return body


def build_side_pack(dish_h):
    log("side pack")
    plan = side_plan()
    yr = (L.Y_TAIL - 2, L.PACK_FRONT + 2)
    dish_c = A.crop_box(dish_h, L.A_X - 5, L.X_OUT + 6, L.Y_THICK - 12, L.PACK_FRONT + 15, -45, 40)
    body0 = poly_prism(plan, L.TAIL_TOP_H, 200).intersect(envelope(*yr))
    body = swept_cut(body0, dish_c, label="pack body", probe=slab(yr[0] - 5, yr[1] + 5, -1.0, L.PACK_FLOOR + L.PACK_BOND))
    lid = body0.intersect(slab(yr[0] - 5, yr[1] + 5, 0.0, L.PACK_FLOOR))
    base = body.cut(slab(yr[0] - 5, yr[1] + 5, -1.0, L.PACK_FLOOR + L.PACK_BOND))
    cav = poly_prism(inset_poly(plan, L.PACK_WALL), L.TAIL_TOP_H + L.PACK_WALL, 200).intersect(
        envelope(*yr, inset=L.PACK_FLOOR + L.PACK_BOND - 0.01))
    cav = swept_cut(cav, dish_c, dz_extra=L.PACK_WALL, steps=SLIDE_STEPS[::2], dirs=[(0.0, 0.0, 0.6), (0.42, 0.0, 0.42), (-0.42, 0.0, 0.42)],
                    label="pack cavity")
    base = base.cut(cav)
    if not 0.02 * body0.Volume() < base.Volume() < 0.2 * body0.Volume():
        raise RuntimeError(f"side pack shell not hollowed ({base.Volume():.0f} mm3)")
    # the shifted dish copies miss the flank lips' thin edges at home, including the pack's top corner tucked under a
    # lip's overhang (only a copy shifted away from the pack clears that): a few cuts by the seated dish
    for t in ((0.0, 0.0, 0.3), (0.0, 0.0, 0.15), (0.0, 0.0, -0.3), (0.0, 0.0, -0.6), (0.4, 0.0, -0.4), (-0.4, 0.0, -0.4), (0.0, 0.0, -1.0)):
        try:
            r = max(base.cut(dish_c.translate(cq.Vector(*t))).Solids(), key=lambda q: q.Volume())
            if r.isValid() and r.Volume() > 0.98 * base.Volume():
                base = r
            else:
                log(f"    seated sliver cut {t} rejected")
        except Exception:
            log(f"    seated sliver cut {t} failed")
    # dovetail lip along the inner face
    base = base.fuse(under_prism(lip_profile(), L.sn_point(0, L.CONN_BLOCK["s"][1], 0)[1], L.RAIL["lip_y1"]))
    # connector block on the rear end: hollow for the plug leads, open into the pack; plug on its front face; latch arm
    b = L.CONN_BLOCK
    # rear face trimmed square to y, flush with the pack's rear face
    blk = tilted_box(b["x"][0], b["x"][1] + 0.01, -12.0, b["s"][1], *b["n"]).intersect(box(-200, 200, L.Y_TAIL, 0, -100, 300))
    hollow = tilted_box(b["x"][0] + 2 * L.LATCH["t"] + 1.6, b["x"][1] + L.PACK_WALL + 0.5, -12.0, b["s"][1] - 9.0,
                        b["n"][0] + 1.6, b["n"][1] - 1.6).intersect(box(-200, 200, L.Y_TAIL + 1.6, 0, -100, 300))
    base = base.fuse(blk).cut(hollow)
    base = M.add_plug(base, conn_frame(1), (1, 0, 0), tuple(-v for v in L.N_UP))   # inward = back along the slide
    slots, tooth, _ = latch_geometry()
    for sl in slots:
        base = base.cut(sl)
    base = base.fuse(tooth)
    return largest(base.clean(), "side base"), largest(lid.clean(), "side lid")


# ---------------- cells (zones, h frame) ----------------
def cells_side_r():
    sols = []
    x1 = L.X_OUT - L.PACK_WALL - 0.3
    for i in range(2):
        xc = x1 - L.SLOT / 2 - i * L.SLOT
        for row in range(2):
            s0 = L.CELL_S0 + row * (L.SLOTL + L.ROW_GAP) + 0.5
            for n in L.CELL_N:
                sols.append(tilted_cyl(L.CELL["d"] / 2, xc, s0, n, L.CELL["l"]))
    return sols


def pack_bms_r():
    """BMS above the top cell layer; started far enough forward that its leaning rear end clears the rear wall."""
    n0 = L.CELL_N[1] + L.CELL["d"] / 2 + 1.0
    sn = math.sin(math.radians(L.BASE_ANGLE))
    s0 = (L.PACK_WALL + 0.3 + (n0 + L.BMS["t"]) * sn) / math.cos(math.radians(L.BASE_ANGLE))
    return tilted_box(*L.PACK_BMS["x"], s0, s0 + L.BMS["l"], n0, n0 + L.BMS["t"])


def cells_a():
    bx, by, bt = L.A_BLOCK["x"], L.A_BLOCK["y"], L.A_BLOCK["t"]
    sols = []
    for xa in (bx[0] + 1.0 + 0.5, L.ROW_GAP / 2 + 0.5):
        for j in range(2):
            for k in range(2):
                yc = by[0] + 1.0 + L.SLOT / 2 + j * L.SLOT
                hc = bt[0] + 1.0 + L.SLOT / 2 + k * L.SLOT
                sols.append(cq.Solid.makeCylinder(L.CELL["d"] / 2, L.CELL["l"], cq.Vector(xa, yc, hc), cq.Vector(1, 0, 0)))
    return sols


def zones():
    out = {n: zone_solid(*z[:7]) for n, z in L.ZONES.items()}
    bx, by, bt = L.A_BLOCK["x"], L.A_BLOCK["y"], L.A_BLOCK["t"]
    out["A 8-cell block"] = (cq.Workplane("XY").box(bx[1] - bx[0], by[1] - by[0], bt[1] - bt[0], centered=False)
                             .edges("|Z").chamfer(L.A_BLOCK["chamfer"]).val().translate(cq.Vector(bx[0], by[0], bt[0])))
    return out


def build_adapter(pieces, left_strip):
    """v41 adapter with the screws moved to BOSSES_ADAPTER and the plate cut to A's footprint inside the recess."""
    saved = LA.BOSSES
    LA.BOSSES = L.BOSSES_ADAPTER
    try:
        ad = A.build_adapter(pieces, left_strip)
    finally:
        LA.BOSSES = saved
    keep = poly_prism(a_plan(), -10, 10, r=L.R_V).intersect(box(-200, 200, L.Y_STEP, 20, -20, 20))
    return largest(ad.intersect(keep), "adapter v53")


def main(parts=None):
    M.STEP_OUT.mkdir(exist_ok=True)
    M.STL_OUT.mkdir(exist_ok=True)
    log("loading dish")
    dish_h = A.load_dish_h()
    pieces, left_strip = A.interface_pieces(dish_h)
    want = lambda n: parts is None or n in parts  # noqa: E731
    out = {}
    if want("a_shell"):
        out["a_shell"] = export(build_a_shell(), "a_shell")
    if want("a_cover"):
        out["a_cover"] = export(build_a_cover(), "a_cover")
    if want("hinge"):
        for n, part in M.build_hinge().items():
            out[f"hinge_{n}"] = export(part, f"hinge_{n}")
    if want("heat_insert"):
        out["heat_insert"] = export(M.build_heat_insert(), "heat_insert")
    if want("adapter"):
        out["adapter"] = export(build_adapter(pieces, left_strip), "adapter")
    if want("side"):
        sb, sl = build_side_pack(dish_h)
        out["b_side_r"] = export(sb, "b_side_r")
        out["b_side_r_lid"] = export(sl, "b_side_r_lid")
        # left = mirror of the right (dish symmetric to 0.01 mm; OCC cuts on the STEP's left half corrupt solids)
        out["b_side_l"] = export(A.oriented(sb.mirror("YZ")), "b_side_l")
        out["b_side_l_lid"] = export(A.oriented(sl.mirror("YZ")), "b_side_l_lid")
    if want("leg"):
        lp, ft = M.build_leg()
        out["leg_plate"] = export(lp, "leg_plate")
        out["leg_foot"] = export(ft, "leg_foot")
    log("done")
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
