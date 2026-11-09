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

