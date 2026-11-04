"""Dome P1: the simple printable prototype. Builds every part from scripts/layout_p1.py.

Parts are built in the h frame of build_A_v41_cq (x, y as the dish frame, z = h = -9.5 - z_dish) and exported in the
dish frame. v53's plan, slide-frame, rail and adapter helpers (build_v53_cq) and v52's export are pointed at the P1
table; with no wedge they reduce to straight prisms.

Parts
  a_shell       A: v41 dish interface in the tip, constant-depth walls, dovetail grooves, corner pockets with the
                Powerpole sleeves, thumbscrew inserts, ports under the brick, open underside
  a_cover       A: flat underside cover (cord groove, countersunk M3), window under the heat plate
  well_cover    v41 well cover (Starlink DC + Ethernet glands), lip 1.2 thick
  heat_plate    3 mm aluminium sheet bonded over the window; the PCB stands on it (cut + tapped, not printed)
  adapter       v41 adapter cut to A's footprint inside the recess (as v53, screws moved clear of the brick)
  b_side_r/_l   side packs: base (floor, walls, dovetail lip, connector block) and a bonded top lid
  stand_panel   kickstand back panel on two friction hinges (folds flat as A's back face; at PROP_TILT here)
  stand_bar     hinge bar across A's tip end, flush with the panel

Run: .venv/bin/python scripts/build_p1_cq.py [part ...]   (~5 min: the v41 dish clearance cuts for the adapter)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_v53_cq as B     # noqa: E402
import layout_A_v41 as LA    # noqa: E402
import layout_p1 as L        # noqa: E402

M = B.M
B.L = M.L = L                # v53's and v52's helpers read the P1 table
M.V = "p1"
log, box, largest = A.log, A.box, A.largest
envelope, slab, poly_prism, inset_poly, export = M.envelope, M.slab, M.poly_prism, M.inset_poly, M.export
a_plan, under_prism, tilted_box, lip_profile, pocket_box = B.a_plan, B.under_prism, B.tilted_box, B.lip_profile, B.pocket_box


def mirror_if(sx):
    return (lambda q: q) if sx > 0 else (lambda q: q.mirror("YZ"))


def y_cyl(r, x, n, s0, length):
    """Cylinder along +y from s0 (slide frame), axis at x, n."""
    return cq.Solid.makeCylinder(r, length, B.sn_vec(x, s0, n), cq.Vector(0, 1, 0))


# ---------------- Powerpole windows (right side; the left is the mirror) ----------------
def pp_box(grow, s0, s1, shrink=0.0):
    p, c = L.PP, L.CONN
    hw, hh = p["w"] / 2 + grow - shrink, p["h"] / 2 + grow - shrink
    return tilted_box(c["x"] - hw, c["x"] + hw, s0, s1, c["n"] - hh, c["n"] + hh)


def pp_housing(side="a"):
    """Reference solid of a mated Powerpole pair half (A's or the pack's)."""
    s = L.PP_A["s"] if side == "a" else L.PP_B["s"]
    return pp_box(0.0, *s)


# ---------------- A shell ----------------
def build_a_shell():
    log("A shell: body")
    H = 130.0
    rl, b, p = L.RAIL, L.CONN_BLOCK, L.PP
    body = poly_prism(a_plan(), 0.0, H, r=L.R_V).intersect(envelope(L.Y_TAIL - 5, L.Y_THIN + 5, inset=L.COVER_T))
    cav = poly_prism(a_plan(-L.WALL), L.TOP_FLOOR, H, r=L.R_V - L.WALL).intersect(envelope(L.Y_TAIL - 5, L.Y_THIN + 5, inset=-5))
    for sx in (1, -1):
        mir = mirror_if(sx)
        band = under_prism([(L.A_X - rl["wall"], L.COVER_T - 0.5), (L.A_X + 0.01, L.COVER_T - 0.5), (L.A_X + 0.01, rl["band"][1]),
                            (L.A_X - rl["wall"], rl["band"][1])], L.Y_TAIL - 1, rl["y_wall"])
        house = pocket_box(b["cl"] + b["wall"], -12.0, L.CONN["s_face"] + b["wall"], grow_x=b["cl"] + b["wall_x"])
        sleeve = pp_box(p["cl"] + p["sleeve"], L.CONN["s_face"], L.PP_A["s"][1] + p["lip"])
        for part in (band, house, sleeve):
            cav = cav.cut(mir(part))
    s = body.cut(cav)
    for x, y in L.PI_HOLES:                                                 # Pi posts from the top floor
        s = s.fuse(cq.Solid.makeCylinder(3.0, L.PI_POSTS, cq.Vector(x, y, LA.FLOOR - 0.01)))
    for x, y in L.COVER_SCREWS:                                             # cover-screw bosses, ending on the cover
        hb = L.D - L.COVER_T
        s = s.fuse(cq.Solid.makeCylinder(3.5, 10.0, cq.Vector(x, y, hb - 10.0)).intersect(poly_prism(a_plan(-0.01), -10, 200)))
    for x, y in L.BOSSES_ADAPTER:                                           # adapter-screw bosses behind the tip
        if y < L.Y_SPLIT:
            s = s.fuse(cq.Solid.makeCylinder(LA.BOSS_R, 10.0 - LA.FLOOR, cq.Vector(x, y, LA.FLOOR - 0.01)))
    t = L.THUMB
    for sx in (1, -1):                                                      # pack-screw bosses forward of the pockets
        boss = y_cyl(t["boss_r"], t["x"], t["n"], L.CONN["s_face"] - 0.5, t["boss_len"] + 0.5).intersect(poly_prism(a_plan(-0.01), -10, 200))
        s = s.fuse(mirror_if(sx)(boss))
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
    for x, y in L.PI_HOLES:
        s = s.cut(cq.Solid.makeCylinder(1.25, 7.0, cq.Vector(x, y, LA.FLOOR)))
    for x, y in L.COVER_SCREWS:
        s = s.cut(cq.Solid.makeCylinder(2.0, 7.5, cq.Vector(x, y, L.D - L.COVER_T - 7.0)))
    t = L.THUMB
    for sx in (1, -1):
        mir = mirror_if(sx)
        s = s.cut(mir(under_prism(lip_profile(grow=rl["cl"], x_out=L.A_X + 0.5), L.Y_TAIL - 1, rl["groove_y1"])))
        s = s.cut(mir(pocket_box(b["cl"], -12.0, L.CONN["s_face"])))
        s = s.cut(mir(pp_box(p["cl"], L.CONN["s_face"] - 1.0, L.PP_A["s"][1])))                       # housing window
        s = s.cut(mir(pp_box(p["cl"], L.PP_A["s"][1] - 0.1, L.PP_A["s"][1] + p["lip"] + 0.1, shrink=1.6)))   # wire hole
        s = s.cut(mir(y_cyl(t["insert_r"], t["x"], t["n"], L.CONN["s_face"] - 0.5, t["insert_depth"] + 1.0)))
    for pt in L.PORTS:
        s = s.cut(cq.Solid.makeCylinder(pt["hole_r"], 8, cq.Vector(pt["x"], L.Y_TAIL - 3, L.h_of(L.Y_TAIL, pt["u"])), cq.Vector(0, 1, 0)))
    tg = L.TONGUE
    tongue = (B.round_plan_prism(-tg["inner"], -10, 200).cut(B.round_plan_prism(-tg["outer"], -11, 201))
              .intersect(slab(L.Y_TAIL - 5, L.Y_THIN + 5, L.COVER_T - tg["h"], L.COVER_T + 0.01)))
    s = s.fuse(tongue)
    return largest(s.clean(), "A shell final")


# ---------------- A cover ----------------
def build_a_cover():
    log("A cover")
    yr = (L.Y_TAIL - 5, L.Y_THIN + 5)
    c = poly_prism(a_plan(), -10, 200, r=L.R_V).intersect(slab(*yr, 0.0, L.COVER_T))
    pl, w = L.PLATE, L.PLATE["window"]                                      # window under the heat plate
    c = c.cut(box(pl["x"][0] + w, pl["x"][1] - w, pl["y"][0] + w, pl["y"][1] - w, L.D - L.COVER_T - 1, L.D + 1))
    g = L.GROOVE
    groove = (B.round_plan_prism(-g["inset"], -10, 200).cut(B.round_plan_prism(-g["inset"] - g["width"], -11, 201))
              .intersect(slab(*yr, L.COVER_T - g["depth"], L.COVER_T + 1.0)))
    c = c.cut(groove)
    for x, y in L.COVER_SCREWS:
        c = c.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y, L.D - 8)))
        c = c.cut(cq.Solid.makeCone(3.3, 0, 3.3, cq.Vector(x, y, L.D + 0.01), cq.Vector(0, 0, -1)))
    return largest(c.clean(), "cover")


# ---------------- heat plate (bought sheet, cut and tapped; not printed) ----------------
def build_heat_plate():
    log("heat plate")
    pl = L.PLATE
    p = box(*pl["x"], *pl["y"], L.h_of(0, pl["u"][1]), L.h_of(0, pl["u"][0]))
    for x, y in L.PCB_STANDOFFS:                                            # M3 tapping holes (2.5 drill)
        p = p.cut(cq.Solid.makeCylinder(1.25, 10, cq.Vector(x, y, L.h_of(0, pl["u"][1]) - 1)))
    return largest(p, "heat plate")


# ---------------- well cover (v41's, lip 1.2 thick for three print lines; Starlink DC + Ethernet glands) ----------------
def build_well_cover():
    log("well cover")
    w = LA.WELL
    plate = box(w["x0"] - w["wall"], w["x1"] + w["wall"], w["y0"] - w["wall"], w["y1"] - 0.2, w["h1"], w["h1"] + LA.COVER_T)
    lip = box(w["x0"] + 0.2, w["x1"] - 0.2, w["y0"] + 0.2, w["y1"] - 0.4, w["h1"] - 1.5, w["h1"]) \
        .cut(box(w["x0"] + 1.4, w["x1"] - 1.4, w["y0"] + 1.4, w["y1"] - 1.6, w["h1"] - 2, w["h1"]))
    c = plate.fuse(lip)
    for g in LA.GLANDS:
        c = c.cut(cq.Solid.makeCylinder(g["hole_r"], 10, cq.Vector(g["x"], g["y"], w["h1"] - 3)))
    return largest(c.clean(), "well cover")


# ---------------- side pack ----------------
def build_side_pack():
    log("side pack")
    plan = B.side_plan()
    p, b, t = L.PP, L.CONN_BLOCK, L.THUMB
    wall_top = L.PACK_TOP_H + L.PACK_FLOOR + L.PACK_BOND                    # walls end under the bonded top lid
    outer = poly_prism(plan, L.PACK_TOP_H, L.D, r=3.0)
    base = outer.cut(box(-200, 200, -300, 100, -10, wall_top))
    base = base.cut(poly_prism(inset_poly(plan, L.PACK_WALL), wall_top - 1, L.D - L.PACK_FLOOR, r=1.4))
    lid = outer.intersect(box(-200, 200, -300, 100, L.PACK_TOP_H, L.PACK_TOP_H + L.PACK_FLOOR))
    # dovetail lip along the inner face, from the block forward
    base = base.fuse(under_prism(lip_profile(), L.Y_TAIL + b["s"][1], L.RAIL["lip_y1"]))
    # connector block: its front face is the stop on the pocket's end face
    blk = tilted_box(b["x"][0], b["x"][1] + 0.01, *b["s"], *b["n"])
    base = base.fuse(blk)
    lip_s = L.PP_B["s"][0] - p["lip"]
    hollow = tilted_box(b["x"][0] + 1.6, b["x"][1] + L.PACK_WALL + 0.5, 1.6, lip_s, b["n"][0] + 1.6, b["hollow_n1"])
    base = base.cut(hollow)
    base = base.cut(pp_box(p["cl"], L.PP_B["s"][0], b["s"][1] + 1.0))                 # housing window, open at the front
    base = base.cut(pp_box(p["cl"], lip_s - 0.1, L.PP_B["s"][0] + 0.1, shrink=1.6))   # wire hole through the back lip
    base = base.cut(y_cyl(t["hole_r"], t["x"], t["n"], -1.0, b["s"][1] + 2.0))                   # screw along the block
    base = base.cut(y_cyl(t["cbore_r"], t["x"], t["n"], -1.0, t["cbore_depth"] + 1.0))          # head flush in the rear face
    # screwed lid (rev 6): corner bosses hang from the wall tops (45 deg cone under each, so they print without support),
    # each with an M3 insert from the top; the lid has a pad under each screw and a 90 deg countersink on the dish side
    k = L.PACK_LID
    pad_bot = L.PACK_TOP_H + k["pad_t"]
    for x, y in k["screws"]:
        h0 = pad_bot + L.PACK_BOND
        boss = cq.Solid.makeCylinder(k["boss_r"], k["boss_len"], cq.Vector(x, y, h0)).fuse(
            cq.Solid.makeCone(k["boss_r"], 0.0, k["boss_r"], cq.Vector(x, y, h0 + k["boss_len"])))
        base = base.fuse(boss.intersect(poly_prism(inset_poly(plan, 0.01), -10, 200)))
        base = base.cut(cq.Solid.makeCylinder(k["insert_r"], k["insert_depth"], cq.Vector(x, y, h0 - 0.01)))
        lid = lid.fuse(cq.Solid.makeCylinder(k["pad_r"], k["pad_t"] - L.PACK_FLOOR + 0.01, cq.Vector(x, y, L.PACK_TOP_H + L.PACK_FLOOR - 0.01)))
        lid = lid.cut(cq.Solid.makeCylinder(1.7, k["pad_t"] + 2, cq.Vector(x, y, L.PACK_TOP_H - 1)))
        lid = lid.cut(cq.Solid.makeCone(k["csk_r"], 0.0, k["csk_r"], cq.Vector(x, y, L.PACK_TOP_H - 0.01)))
    return largest(base.clean(), "side base"), largest(lid.clean(), "side lid")


# ---------------- kickstand (rev 8): back panel on two friction hinges, hinge bar ----------------
def x_cyl(r, x0, x1, y, n):
    """Cylinder along +x from x0 to x1, axis at (y, h = D + n)."""
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, L.D + n), cq.Vector(1, 0, 0))


def yn_prism(pts, x0, x1):
    """Prism along +x from x0 to x1 with a (y, n) profile."""
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline([(y, L.D + n) for y, n in pts]).close().extrude(x1 - x0).val()


def yn_slot(p0, p1, w, x0, x1):
    """Stadium of width w from (y, n) p0 to p1, along +x from x0 to x1."""
    dy, dn = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dy, dn)
    s_ = x_cyl(w / 2, x0, x1, *p0).fuse(x_cyl(w / 2, x0, x1, *p1))
    if ln > 1e-6:
        oy, on = -dn / ln * w / 2, dy / ln * w / 2
        s_ = s_.fuse(yn_prism([(p0[0] + oy, p0[1] + on), (p1[0] + oy, p1[1] + on), (p1[0] - oy, p1[1] - on), (p0[0] - oy, p0[1] - on)], x0, x1))
    return s_


def build_stand_panel(phi):
    """The back panel at angle phi (deg; 180 = folded on the cover): A's outline inset 1 mm from 6 mm behind the hinge axis
    to the tail, a rounded tail edge (the foot), M4 insert holes for the hinges' panel leaves. Built folded, then turned."""
    k = L.STAND
    py, pn = k["hinge"]
    n0, t, r = k["n0"], k["t"], k["edge_r"]
    y0, y1 = k["panel_y"]
    plan = poly_prism(a_plan(-1.0), L.D + n0 - 1, L.D + n0 + t + 1, r=L.R_V - 1.0)
    pn_ = box(-200, 200, y0 + r, y1, L.D + n0, L.D + n0 + t).fuse(x_cyl(t / 2, -200, 200, y0 + r, n0 + t / 2))
    pl = pn_.intersect(plan)
    hw, ins = k["hw"], k["insert"]
    for sx in (1, -1):
        cx = sx * sum(hw["x"]) / 2
        for dx in (-hw["holes_dx"], hw["holes_dx"]):
            pl = pl.cut(cq.Solid.makeCylinder(ins["r"], ins["depth"] + 0.01, cq.Vector(cx + dx, py - hw["holes_du"], L.D + n0 + t - ins["depth"])))
    pl = largest(pl.clean(), "stand panel")
    return pl.rotate(cq.Vector(0, py, L.D + pn), cq.Vector(1, py, L.D + pn), phi - 180.0)


def build_stand_bar():
    """Hinge bar across A's tip end: A's outline inset 1 mm, flush with the panel's top, four M3 button heads into the
    cover's front inserts (the holes sit near A's edge, so no countersinks), M4 insert holes for the hinges' body leaves."""
    k = L.STAND
    py, pn = k["hinge"]
    hw, ins = k["hw"], k["insert"]
    bar = poly_prism(a_plan(-1.0), L.D, L.D + k["bar_t"], r=L.R_V - 1.0).intersect(box(-200, 200, *k["bar_y"], L.D - 1, L.D + k["bar_t"] + 1))
    for sx in (1, -1):
        for x, y in k["bar_screws"]:
            bar = bar.cut(cq.Solid.makeCylinder(1.7, 20, cq.Vector(sx * x, y, L.D - 1)))
        cx = sx * sum(hw["x"]) / 2
        for dx in (-hw["holes_dx"], hw["holes_dx"]):
            bar = bar.cut(cq.Solid.makeCylinder(ins["r"], ins["depth"] + 0.01, cq.Vector(cx + dx, py + hw["holes_du"], L.D + k["bar_t"] - ins["depth"])))
    return largest(bar.clean(), "stand bar")


def stand_hinges(phi):
    """Reference solids of the two friction hinges (body leaf + barrel fixed, panel leaf turning with the panel)."""
    k = L.STAND
    py, pn = k["hinge"]
    hw = k["hw"]
    out = []
    for sx in (1, -1):
        x0, x1 = (hw["x"][0], hw["x"][1]) if sx > 0 else (-hw["x"][1], -hw["x"][0])
        body = box(x0, x1, py, py + hw["leaf_w"], L.D + pn - hw["leaf_t"] / 2, L.D + pn + hw["leaf_t"] / 2).fuse(x_cyl(hw["barrel_r"], x0, x1, py, pn))
        leaf = box(x0, x1, py - hw["leaf_w"], py - hw["barrel_r"], L.D + pn - hw["leaf_t"] / 2, L.D + pn + hw["leaf_t"] / 2)
        out.append(body.fuse(leaf.rotate(cq.Vector(0, py, L.D + pn), cq.Vector(1, py, L.D + pn), phi - 180.0)))
    return out


def stand_state(theta=None):
    """(panel, hinge reference solids) for a setting (deg) or folded (None)."""
    phi = L.STAND["phi_folded"] if theta is None else L.STAND["phi"][theta]
    return build_stand_panel(phi), stand_hinges(phi)


def main(parts=None):
    M.STEP_OUT.mkdir(exist_ok=True)
    M.STL_OUT.mkdir(exist_ok=True)
    want = lambda n: parts is None or n in parts  # noqa: E731
    out = {}
    if want("a_shell"):
        out["a_shell"] = export(build_a_shell(), "a_shell")
    if want("a_cover"):
        out["a_cover"] = export(build_a_cover(), "a_cover")
    if want("adapter"):
        log("loading dish")
        dish_h = A.load_dish_h()
        pieces, left_strip = A.interface_pieces(dish_h)
        out["adapter"] = export(B.build_adapter(pieces, left_strip), "adapter")
    if want("plate"):
        out["heat_plate"] = export(build_heat_plate(), "heat_plate", stl=False)
    if want("well"):
        out["well_cover"] = export(build_well_cover(), "well_cover")
    if want("side"):
        sb, sl = build_side_pack()
        out["b_side_r"] = export(sb, "b_side_r")
        out["b_side_r_lid"] = export(sl, "b_side_r_lid")
        out["b_side_l"] = export(A.oriented(sb.mirror("YZ")), "b_side_l")
        out["b_side_l_lid"] = export(A.oriented(sl.mirror("YZ")), "b_side_l_lid")
    if want("stand"):
        pl, _ = stand_state(L.PROP_TILT)
        out["stand_panel"] = export(pl, "stand_panel")
        out["stand_bar"] = export(build_stand_bar(), "stand_bar")
    log("done")
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
