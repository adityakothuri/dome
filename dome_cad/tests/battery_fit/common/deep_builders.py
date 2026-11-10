"""Copies of build_p1_cq.build_a_shell and build_a_cover (scripts/build_p1_cq.py, rev9/rev10 source, left unchanged)
with one change: their hard-coded heights (H = 130 for the shell body, 200 for the plan prisms) now follow A's depth.
rev10 is 86 deep, so the literals never mattered there; the battery fit variants are up to 240 deep, where the original
shell stopped short of the cover (H 130) and the cover came out empty (200). Nothing else differs; the helpers are the
rev10 ones, read through build_p1_cq's namespace.
"""
import cadquery as cq

import build_A_v41_cq as A
import build_p1_cq as P
import build_v53_cq as B
import layout_A_v41 as LA
import layout_p1 as L

log, box, largest = A.log, A.box, A.largest
envelope, slab, poly_prism = P.envelope, P.slab, P.poly_prism
a_plan, under_prism, lip_profile, pocket_box = P.a_plan, P.under_prism, P.lip_profile, P.pocket_box
mirror_if, y_cyl, pp_box, M = P.mirror_if, P.y_cyl, P.pp_box, P.M
inset_poly, tilted_box = P.inset_poly, P.tilted_box


def _top():
    return L.D + 60.0


def build_a_shell():
    log("A shell: body")
    H = L.D + 20.0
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
        s = s.fuse(cq.Solid.makeCylinder(3.5, 10.0, cq.Vector(x, y, hb - 10.0)).intersect(poly_prism(a_plan(-0.01), -10, _top())))
    for x, y in L.BOSSES_ADAPTER:                                           # adapter-screw bosses behind the tip
        if y < L.Y_SPLIT:
            s = s.fuse(cq.Solid.makeCylinder(LA.BOSS_R, 10.0 - LA.FLOOR, cq.Vector(x, y, LA.FLOOR - 0.01)))
    t = L.THUMB
    for sx in (1, -1):                                                      # pack-screw bosses forward of the pockets
        boss = y_cyl(t["boss_r"], t["x"], t["n"], L.CONN["s_face"] - 0.5, t["boss_len"] + 0.5).intersect(poly_prism(a_plan(-0.01), -10, _top()))
        s = s.fuse(mirror_if(sx)(boss))
    s = largest(s.clean(), "A shell body")
    log("A shell: graft the v41 interface tip")
    v41 = A.oriented(A.to_h(cq.importers.importStep(str(M.STEP_OUT / "dome_A_v41_base.step")).val()))
    tip = box(-140, 140, L.Y_SPLIT, 20, -10, L.TIP_GRAFT_H).intersect(poly_prism(a_plan(), -10, _top(), r=L.R_V))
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
    tongue = (B.round_plan_prism(-tg["inner"], -10, _top()).cut(B.round_plan_prism(-tg["outer"], -11, _top() + 1))
              .intersect(slab(L.Y_TAIL - 5, L.Y_THIN + 5, L.COVER_T - tg["h"], L.COVER_T + 0.01)))
    s = s.fuse(tongue)
    return largest(s.clean(), "A shell final")


# ---------------- A cover ----------------
def build_a_cover():
    log("A cover")
    yr = (L.Y_TAIL - 5, L.Y_THIN + 5)
    c = poly_prism(a_plan(), -10, _top(), r=L.R_V).intersect(slab(*yr, 0.0, L.COVER_T))
    pl, w = L.PLATE, L.PLATE["window"]                                      # window under the heat plate
    c = c.cut(box(pl["x"][0] + w, pl["x"][1] - w, pl["y"][0] + w, pl["y"][1] - w, L.D - L.COVER_T - 1, L.D + 1))
    g = L.GROOVE
    groove = (B.round_plan_prism(-g["inset"], -10, _top()).cut(B.round_plan_prism(-g["inset"] - g["width"], -11, _top() + 1))
              .intersect(slab(*yr, L.COVER_T - g["depth"], L.COVER_T + 1.0)))
    c = c.cut(groove)
    for x, y in L.COVER_SCREWS:
        c = c.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y, L.D - 8)))
        c = c.cut(cq.Solid.makeCone(3.3, 0, 3.3, cq.Vector(x, y, L.D + 0.01), cq.Vector(0, 0, -1)))
    return largest(c.clean(), "cover")



# build_side_pack copied for the same reason: its cutting boxes stop at x 200 and y -300 (the v5 packs reach x 228, y -310).
def build_side_pack():
    log("side pack")
    plan = B.side_plan()
    p, b, t = L.PP, L.CONN_BLOCK, L.THUMB
    wall_top = L.PACK_TOP_H + L.PACK_FLOOR + L.PACK_BOND                    # walls end under the bonded top lid
    outer = poly_prism(plan, L.PACK_TOP_H, L.D, r=3.0)
    base = outer.cut(box(-500, 500, -600, 100, -10, wall_top))
    base = base.cut(poly_prism(inset_poly(plan, L.PACK_WALL), wall_top - 1, L.D - L.PACK_FLOOR, r=1.4))
    lid = outer.intersect(box(-500, 500, -600, 100, L.PACK_TOP_H, L.PACK_TOP_H + L.PACK_FLOOR))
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
        base = base.fuse(boss.intersect(poly_prism(inset_poly(plan, 0.01), -10, _top())))
        base = base.cut(cq.Solid.makeCylinder(k["insert_r"], k["insert_depth"], cq.Vector(x, y, h0 - 0.01)))
        lid = lid.fuse(cq.Solid.makeCylinder(k["pad_r"], k["pad_t"] - L.PACK_FLOOR + 0.01, cq.Vector(x, y, L.PACK_TOP_H + L.PACK_FLOOR - 0.01)))
        lid = lid.cut(cq.Solid.makeCylinder(1.7, k["pad_t"] + 2, cq.Vector(x, y, L.PACK_TOP_H - 1)))
        lid = lid.cut(cq.Solid.makeCone(k["csk_r"], 0.0, k["csk_r"], cq.Vector(x, y, L.PACK_TOP_H - 0.01)))
    return largest(base.clean(), "side base"), largest(lid.clean(), "side lid")

