"""Audit of Dome v53 (adjustable wedge, A sized for its contents, two slide-on side packs). CAD only.
Writes reports/audit_v53.md. Run after build_v53_cq.py.
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_v53_cq as M     # noqa: E402
import layout_A_v41 as LA    # noqa: E402
import layout_B_v11 as LB    # noqa: E402
import layout_v53 as L       # noqa: E402
from audit_B_v11 import face_nz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "reports" / "audit_v53.md"
lines, fails = [], []
RHO = 1.01e-3          # g/mm3, PA12 / ASA order of magnitude for the printed parts (solid)


def out(s=""):
    print(s, flush=True)
    lines.append(s)


def check(ok, label, detail):
    out(f"| {label} | {'pass' if ok else '**FAIL**'} | {detail} |")
    if not ok:
        fails.append(label)


def common(a, b):
    b1, b2 = a.BoundingBox(), b.BoundingBox()
    if b1.xmin > b2.xmax or b2.xmin > b1.xmax or b1.ymin > b2.ymax or b2.ymin > b1.ymax or b1.zmin > b2.zmax or b2.zmin > b1.zmax:
        return 0.0
    try:
        return abs(a.intersect(b).Volume())
    except Exception:
        return -1.0


def dist(a, b):
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    return BRepExtrema_DistShapeShape(a.wrapped, b.wrapped).Value()


def valid(s):
    from OCP.BRepCheck import BRepCheck_Analyzer
    return BRepCheck_Analyzer(s.wrapped).IsValid() and len(s.Solids()) == 1 and s.Volume() > 0


def to_d(shape_h):
    return A.oriented(A.to_dish(shape_h))


def rot_x(shape, y, z, ang):
    return shape.rotate(cq.Vector(0, y, z), cq.Vector(1, y, z), ang)


def to_d_vec(v):
    """h-frame direction (x, y, h) to the dish frame."""
    return cq.Vector(v[0], v[1], -v[2])


def conn_body(origin, a_dir, b_dir, z0, z1):
    """Connector body (placeholder 8 x 20) in the connector's local frame: face at z 0, body z0..z1 inward."""
    w, h = LB.CONN["face_a"], LB.CONN["face_b"]
    return M.M.local(A.box(-w / 2, w / 2, -h / 2, h / 2, z0, z1), M.M.frame_matrix(origin, a_dir, b_dir))


def main():
    st = ROOT / "step"
    names = ("a_shell", "a_cover", "adapter", "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid", "leg_plate", "leg_foot",
             "heat_insert", "hinge_knuckle", "hinge_barrel_l", "hinge_barrel_r", "hinge_wheel", "hinge_screw")
    P = {n: cq.importers.importStep(str(st / f"dome_v53_{n}.step")).val() for n in names}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]

    out("# Audit: Dome v53 adjustable wedge (CAD only)")
    out()
    out(f"A ({2 * L.A_X:.0f} wide, its own 8 x 26650 block across the tail) latches into the Mini's kickstand recess with "
        f"the v41 interface; two side packs ({L.X_OUT - L.A_X - L.GAP:.1f} wide, 8 x 26650 each) slide on from behind on "
        "dovetail rails and mate head-on with A through a 4-pin magnetic connector in A's rear corners; a kick-leg with a "
        "toothed hinge sets the tilt. Cell, BMS, Pi stack, PCB and connector sizes are from datasheets or vendor pages "
        "where the layout says so, otherwise assumed. The connector is the 8 x 20 placeholder.")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    for n, s in P.items():
        check(valid(s), f"one valid solid: {n}", f"{s.Volume():.0f} mm3")
    v_pack = P["b_side_r"].Volume() + P["b_side_r_lid"].Volume()
    bb = P["b_side_r"].BoundingBox()
    check(bb.xlen > 55 and bb.ylen > 140 and v_pack > 50000, "side pack shell is whole",
          f"base {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}, base + lid {v_pack:.0f} mm3")

    # ---- dish fit (seated) ----
    for n in names:
        sh = P[n] if not n.startswith("b_side_l") else P[n].mirror("YZ")   # left pack: against the mirrored dish half
        v = common(sh, dish)
        check(v < 1e-3, f"{n} vs Starlink dish", f"{v:.4f} mm3; min gap {dist(sh, dish):.2f} mm")
    teeth = to_d(A.both(A.box(LA.LATCH["tooth_x0"] - 0.5, LA.LATCH["tooth_x1"] + 0.5, -60, -30, -5, 1)))
    a_moving = [P["a_shell"], P["adapter"].cut(teeth)]
    worst = max(sum(common(s.translate(cq.Vector(0, dy, 0)), dish) for s in a_moving) for dy in range(-25, 1, 1))
    check(worst < 0.05, "A slide-in sweep, 25 mm to seated (1 mm steps)",
          f"worst overlap {worst:.3f} mm3 (latch teeth excluded: they ride over the floor)")

    # ---- A's own parts against each other ----
    for a_, b_ in (("a_shell", "a_cover"), ("a_shell", "heat_insert"), ("a_cover", "heat_insert"), ("a_shell", "adapter"),
                   ("a_cover", "hinge_knuckle"), ("a_cover", "hinge_wheel"), ("a_cover", "hinge_barrel_l"),
                   ("a_cover", "hinge_barrel_r"), ("a_cover", "leg_plate"), ("a_cover", "leg_foot"),
                   ("hinge_knuckle", "hinge_barrel_l"), ("hinge_knuckle", "hinge_barrel_r"), ("hinge_barrel_l", "hinge_wheel"),
                   ("hinge_barrel_l", "hinge_screw"), ("hinge_barrel_r", "hinge_screw"), ("leg_plate", "hinge_barrel_l"),
                   ("leg_plate", "hinge_barrel_r"), ("leg_plate", "leg_foot"), ("hinge_knuckle", "leg_plate")):
        v = common(P[a_], P[b_])
        check(v < 0.05, f"{a_} vs {b_}", f"{v:.3f} mm3")

    # ---- side packs: seated, slide-on path, retention, connector ----
    a_fixed = [P["a_shell"], P["a_cover"], P["adapter"], P["heat_insert"]]
    back = -to_d_vec(L.SLIDE)                                                 # the pack's way off, dish frame
    _, tooth_h, _ = M.latch_geometry()
    tooth_r = to_d(tooth_h)
    for side, (base_n, lid_n) in (("right", ("b_side_r", "b_side_r_lid")), ("left", ("b_side_l", "b_side_l_lid"))):
        pk = [P[base_n], P[lid_n]]
        mir = (lambda q: q) if side == "right" else (lambda q: q.mirror("YZ"))  # noqa: E731
        v = sum(common(p_, f_) for p_ in pk for f_ in a_fixed)
        check(v < 0.05, f"{side} pack seated: clear of A", f"{v:.3f} mm3 (latch tooth in its notch, block on its stop)")
        pk_free = [pk[0].cut(mir(tooth_r)), pk[1]]  # the tooth flexes on the way in
        worst, at = 0.0, 0.0
        for d in [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 14.0, 18.0, 22.5] + [float(x) for x in range(25, 150, 5)]:
            mv = [p_.translate(back * d) for p_ in pk_free]
            v = sum(common(m, f_) for m in mv for f_ in a_fixed) + sum(common(mir(m), dish) for m in mv)
            if v > worst:
                worst, at = v, d
        check(worst < 0.05, f"{side} pack slide-on path along the underside, home to 145 mm back (37 positions)",
              f"worst {worst:.3f} mm3 at {at:.1f} mm against the dish and A (latch tooth excluded: it flexes)")
    pk = [P["b_side_r"], P["b_side_r_lid"]]
    hold = {}
    for lbl, vec in (("away from the dish (0.5 mm)", cq.Vector(0, 0, -0.5)), ("outward (+x, 0.5 mm)", cq.Vector(0.5, 0, 0)),
                     ("back along the slide (0.5 mm)", back * 0.5), ("further in along the slide (0.2 mm)", back * -0.2)):
        hold[lbl] = sum(common(p_.translate(vec), f_) for p_ in pk for f_ in (P["a_shell"],))
    check(all(v > 0.05 for v in hold.values()), "seated pack is held by A in every direction but its slide",
          "; ".join(f"{k}: {v:.1f} mm3 overlap" for k, v in hold.items()) +
          " (dovetail lip, latch tooth in its notch, block on the pocket's end face; toward the dish: the dish)")
    lt = L.LATCH
    free = lt["arm"][1] - L.CONN["n"] * math.tan(math.radians(L.BASE_ANGLE))      # from the block's rear face to the root
    strain = 1.5 * lt["t"] * (lt["tooth"] - L.CONN_BLOCK["cl"]) / free ** 2
    check(strain < 0.02, "latch arm strain (ASA, yield about 3 %)",
          f"{100 * strain:.1f} % ({lt['t']} thick, {free:.1f} long, deflects "
          f"{lt['tooth'] - L.CONN_BLOCK['cl']:.1f}); release: press the arm's end in the block's rear face")
    check(common(P["b_side_r"], P["b_side_l"]) < 1e-3, "b_side_r vs b_side_l", "0 mm3")
    gap = LB.PLUG_PROUD - LB.POCKET["depth"]
    oc = M.conn_frame(1)
    sock_r = to_d(conn_body(oc, (1, 0, 0), L.N_UP, LB.POCKET["depth"], LB.POCKET["depth"] + LB.CONN["socket_depth"]))
    plug_r = to_d(conn_body(oc, (1, 0, 0), tuple(-v for v in L.N_UP), -LB.PLUG_PROUD, LB.CONN["plug_depth"] - LB.PLUG_PROUD))
    v_sp = common(sock_r, plug_r)
    check(abs(gap) < 1e-6 and v_sp < 1e-3 and dist(sock_r, plug_r) < 0.01, "connector faces meet head-on when docked",
          f"plug face {LB.PLUG_PROUD} proud of the block face, socket face {LB.POCKET['depth']} deep in the pocket's end "
          f"face: gap {gap:.2f} mm (bodies touch, {v_sp:.3f} mm3 overlap); centred at x +-{L.CONN['x']:.1f}, "
          f"{L.CONN['n']:.0f} above the underside; faces square to the slide, so the pins meet without wiping")

    # ---- cells, BMS, connector bodies in the packs ----
    cells_r = [to_d(c) for c in M.cells_side_r()]
    bms_r = to_d(M.pack_bms_r())
    shell_r = [P["b_side_r"], P["b_side_r_lid"]]
    v = sum(common(c, s) for c in cells_r + [bms_r] for s in shell_r) + sum(common(c, dish) for c in cells_r + [bms_r])
    vv = sum(common(cells_r[i], cells_r[j]) for i in range(len(cells_r)) for j in range(i + 1, len(cells_r)))
    vb = sum(common(bms_r, c) for c in cells_r) + sum(common(plug_r, c) for c in cells_r + [bms_r])
    check(len(cells_r) == 8 and v < 1e-3 and vv < 1e-3 and vb < 1e-3, "side pack: 8 x 26650, BMS and plug body inside the shell",
          f"{len(cells_r)} cells; {v:.3f} mm3 against shell/dish, {vv:.3f} between cells, {vb:.3f} BMS/plug vs cells; "
          f"min gap cells to the dish {min(dist(c, dish) for c in cells_r):.1f} mm")
    out(f"| side pack energy | note | 8 x LiFePO4 26650 4.0 Ah in 4S2P: {L.PACK_WH:.0f} Wh per pack, {3 * L.PACK_WH:.0f} Wh "
        "with A's own block |")

    # ---- A interior: cell block, zones, connector bodies ----
    zs = {n: to_d(z) for n, z in M.zones().items()}
    for pt in L.PORTS:
        zs[f"port body: {pt['name']}"] = to_d(cq.Solid.makeCylinder(pt["hole_r"] + 1.0, pt["body_len"], cq.Vector(
            pt["x"], L.Y_TAIL + L.WALL, L.h_of(L.Y_TAIL, pt["u"])), cq.Vector(0, 1, 0)))
    zs["socket body R"] = sock_r
    zs["socket body L"] = sock_r.mirror("YZ")
    a_cells = [to_d(c) for c in M.cells_a()]
    blk = zs["A 8-cell block"]
    v = sum(common(c, blk) for c in a_cells)
    check(len(a_cells) == 8 and abs(v - sum(c.Volume() for c in a_cells)) < 1.0, "A's 8 cells inside its block zone",
          f"{len(a_cells)} cells, {v:.0f} of {sum(c.Volume() for c in a_cells):.0f} mm3 inside")
    a_parts = [P["a_shell"], P["a_cover"], P["heat_insert"], P["adapter"]]
    for n, z in zs.items():
        if n.startswith("socket body"):
            v = common(z, P["a_cover"]) + common(z, P["heat_insert"])           # the socket sits in the shell's sleeve
        else:
            v = sum(common(z, p_) for p_ in a_parts)
        v += common(z, dish)
        check(v < 0.5, f"{n}: inside A, clear of shell, cover, insert, adapter, dish", f"{v:.2f} mm3")
    keys = list(zs)
    clash = []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if {keys[i], keys[j]} in ({"Pi stack", "Pi plug room"},):
                continue
            v = common(zs[keys[i]], zs[keys[j]])
            if v > 1e-3:
                clash.append(f"{keys[i]} / {keys[j]} {v:.2f}")
    check(not clash, "A's zones clear of each other", f"{len(keys)} zones; " + ("; ".join(clash) if clash else "0 mm3 everywhere"))
    gap_pi = dist(zs["PCB + 14 mm parts"], zs["Pi stack"])
    gap_front = dist(zs["front plug room (J401, J504, J501, J502)"], zs["Pi stack"])
    check(gap_pi >= 3.0, "PCB parts envelope to the Pi stack >= 3 mm", f"{gap_pi:.1f} mm (front plug room to the Pi stack {gap_front:.1f})")
    top_room = []
    for by in (0.0, 33.0, 66.0):
        yy = L.PCB_Y0 + by
        top_room.append(f"{L.h_under(yy) - L.PCB['u'][1] - L.PI['t'][1]:.1f} at board y {by:g}" if yy > L.PI["y"][0]
                        else f"{L.h_under(yy) - L.PCB['u'][1] - L.A_BLOCK['t'][1]:.1f} at board y {by:g} (under the cell block)")
    out("| room above the PCB parts | note | to the Pi stack or the cell block: " + ", ".join(top_room) + " mm |")

    # ---- A is closed underneath ----
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    holes, n_pts = [], 0
    plan_in = M.a_plan(-7.0)

    def inside(poly, x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
        return c
    for xi in np.arange(-66, 67, 6.0):
        for yi in np.arange(L.Y_TAIL + 4, L.Y_THIN - 3, 6.0):
            if not inside(plan_in, xi, yi) or any(math.hypot(xi - sx, yi - sy) < 4.0 for sx, sy in L.COVER_SCREWS):
                continue
            n_pts += 1
            hit = False
            for d in np.arange(0.3, 30.0, 0.4):
                zd = L.z_under(yi) + d
                for part in (P["a_cover"], P["heat_insert"]):
                    if BRepClass3d_SolidClassifier(part.wrapped, gp_Pnt(xi, yi, zd), 1e-4).State() == TopAbs_IN:
                        hit = True
                        break
                if hit:
                    break
            if not hit:
                holes.append((round(xi), round(yi)))
    check(not holes, "A underside closed (cover + heat insert)", f"{n_pts} plan points sampled; {len(holes)} open, e.g. {holes[:6]}")

    # ---- leg sweep, stability, loads ----
    hy, hh = M.M.hinge_axis()
    ay, az = hy, -9.5 - hh
    moving = ["leg_plate", "leg_foot", "hinge_barrel_l", "hinge_barrel_r"]
    fixed = ["a_shell", "a_cover", "adapter", "heat_insert", "hinge_knuckle", "hinge_wheel", "hinge_screw", "b_side_r",
             "b_side_l", "b_side_r_lid", "b_side_l_lid"]
    METAL = ("heat_insert", "hinge_knuckle", "hinge_barrel_l", "hinge_barrel_r", "hinge_wheel", "leg_plate", "hinge_screw")
    nrm0 = np.array([0, math.sin(math.radians(L.BASE_ANGLE)), -math.cos(math.radians(L.BASE_ANGLE))])
    low = lambda shapes: (lambda v: v[np.argmax(v @ nrm0)][1:])(np.array([p.toTuple() for s_ in shapes for p in s_.Vertices()]))  # noqa: E731
    knuckle_low = low([P["hinge_knuckle"], P["hinge_wheel"]])
    rim = np.array([149.5, -6.5])
    G = 9.81e-3
    Ms = L.MASS
    ctr = lambda s: np.array(s.Center().toTuple())  # noqa: E731

    def mass_list(with_packs):
        ms = [(Ms["dish"], ctr(dish))]
        for n in names:
            if n in moving or (not with_packs and n.startswith("b_side")):
                continue
            ms.append((P[n].Volume() * (2.7e-3 if n in METAL else RHO), ctr(P[n])))
        ms += [(Ms["cell"], ctr(c)) for c in a_cells]
        ms += [(Ms["bms"] + Ms["holder"], ctr(blk)), (Ms["pi"], ctr(zs["Pi stack"])), (Ms["pcb"], ctr(zs["PCB + 14 mm parts"])),
               (Ms["harness"], ctr(zs["PCB + 14 mm parts"]))]
        if with_packs:
            for sgn in (1, -1):
                ms += [(Ms["cell"], ctr(c) * np.array([sgn, 1, 1])) for c in cells_r]
                ms.append((Ms["bms"] + Ms["holder"], ctr(bms_r) * np.array([sgn, 1, 1])))
        return ms

    def stance(phi, with_packs, cg):
        mv = [rot_x(P[n], ay, az, phi) for n in moving]
        foot, barrel = low(mv[:2]), low(mv[2:])
        under = [np.array([y, L.z_under(y)]) for y in (L.Y_THIN, L.Y_THICK, L.Y_TAIL)]
        pts = [foot, rim, barrel, knuckle_low] + under
        nm = ["leg foot", "dish rim", "leg barrel", "hinge knuckle"] + [f"underside y {y:.0f}" for y in (L.Y_THIN, L.Y_THICK, L.Y_TAIL)]
        W = sum(m for m, _ in mass_list(with_packs)) * G
        for i, j in [(0, 1)] + [(i, j) for i in range(len(pts)) for j in range(len(pts))]:
            a_, b_ = pts[i], pts[j]
            if b_[0] <= a_[0] + 1:
                continue
            nv = np.array([b_[1] - a_[1], -(b_[0] - a_[0])])
            nv /= np.linalg.norm(nv)
            if not all(np.dot(p - a_, nv) <= 1e-6 for p in pts):
                continue
            tv = (b_ - a_) / np.linalg.norm(b_ - a_)
            sc, ln = float(np.dot(cg[1:] - a_, tv)), float(np.linalg.norm(b_ - a_))
            if 0 <= sc <= ln:
                r_a, r_b = W * (ln - sc) / ln, W * sc / ln
                r_foot = r_a if i == 0 else (r_b if j == 0 else 0.0)
                m_hinge = r_foot * abs(float(np.dot(foot - np.array([ay, az]), tv))) / 1000.0
                tilt = math.degrees(math.atan2(b_[1] - a_[1], b_[0] - a_[0]))
                arm = 0.1495 * math.sin(math.radians(abs(tilt))) + 0.03
                area = 0.260 * 0.299 * math.sin(math.radians(abs(tilt)))
                v_tip = math.sqrt(2 * W * min(sc, ln - sc) / 1000.0 / (1.2 * 1.2 * area * arm))
                return dict(tilt=abs(tilt), on=f"{nm[i]} + {nm[j]}", margin=min(sc, ln - sc), W=W, r_foot=r_foot,
                            m_hinge=m_hinge, v_tip=v_tip, moved=mv)
        return None

    def clash(mv, fixed_parts):
        return sum(common(m, P[o]) for m in mv for o in fixed_parts) + sum(common(m, dish) for m in mv)

    allres = {}
    for with_packs in (True, False):
        ms = mass_list(with_packs)
        tot = sum(m for m, _ in ms)
        cg = sum(m * c for m, c in ms) / tot
        out()
        out(f"## Kick-leg sweep, {'both side packs on' if with_packs else 'side packs off (A alone)'}")
        out()
        out(f"Mass about {tot / 1000:.2f} kg (dish 1.1, 26650 cells {Ms['cell']:.0f} g each, BMS + holder "
            f"{Ms['bms'] + Ms['holder']:.0f} g per pack, Pi stack {Ms['pi']:.0f}, PCB {Ms['pcb']:.0f}, harness {Ms['harness']:.0f}, "
            f"printed parts solid ASA, machined parts 6061; assumed). Centre of mass dish frame y {cg[1]:.0f}, z {cg[2]:.0f}. "
            "Locked: the dog teeth engage at every 10 deg of leg.")
        out()
        out("| Leg | Dish tilt | Rests on | CoM margin | Foot load | Hinge moment | Tipping wind | Clash |")
        out("|---|---|---|---|---|---|---|---|")
        res = []
        for phi in range(0, int(L.LEG["phi_max"]) + 1, 10):
            st_ = stance(phi, with_packs, cg)
            fx = [n for n in fixed if with_packs or not n.startswith("b_side")]
            cl = clash(st_["moved"], fx) if with_packs else 0.0
            if phi == 0:
                cl -= sum(common(st_["moved"][0], P[o]) for o in ("a_cover", "heat_insert"))
            res.append((phi, st_, cl))
            out(f"| {phi} deg | {st_['tilt']:.1f} deg | {st_['on']} | {st_['margin']:.0f} mm | {st_['r_foot']:.0f} N | "
                f"{st_['m_hinge']:.2f} N m | {st_['v_tip']:.0f} m/s | {cl:.1f} mm3 |")
        allres[with_packs] = res
        tilts = [r[1]["tilt"] for r in res]
        check(min(r[1]["margin"] for r in res) > 20, f"every leg position rests stably ({'packs on' if with_packs else 'A alone'})",
              f"tilt {min(tilts):.1f}..{max(tilts):.1f} deg; least centre-of-mass margin {min(r[1]['margin'] for r in res):.0f} mm")
    res = allres[True]
    worst = max(r[2] for r in res)
    unl = []
    for phi in np.arange(0.0, L.LEG["phi_max"] + 0.1, 5.0):
        mv = [rot_x(P[n], ay, az, phi).translate(cq.Vector(-L.HINGE["play"], 0, 0)) for n in moving]
        c_ = clash(mv, [n for n in fixed if n != "hinge_wheel"]) + sum(common(m, P["hinge_wheel"].translate(cq.Vector(-2.0, 0, 0))) for m in mv)
        if phi == 0:
            c_ -= sum(common(mv[0], P[o]) for o in ("a_cover", "heat_insert"))
        unl.append(c_)
    check(worst < 1.0 and max(unl) < 1.0, "leg clears the dish, A and the packs, locked and unlocked",
          f"locked (10 deg steps) worst {worst:.2f} mm3; unlocked swing (5 deg steps, leg 1.5 mm left, wheel 2 mm out) worst {max(unl):.2f} mm3")
    check(common(P["hinge_wheel"].translate(cq.Vector(-2.0, 0, 0)), P["a_cover"]) < 0.05, "thumbwheel can back off 2 mm in its bay", "")

    # ---- structure ----
    out()
    out("## Structure (design load 3 x static: knocks, a hand on the dish, wind)")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    m_s = max(r[1]["m_hinge"] for rr in allres.values() for r in rr)
    f_s = max(r[1]["r_foot"] for rr in allres.values() for r in rr)
    m_d, f_d = 3 * m_s, 3 * f_s
    H = L.HINGE
    r0, r1 = H["ring"]
    rm = (r0 + r1) / 2
    tau = m_d * 1000 / (rm * 0.5 * math.pi * (r1 ** 2 - r0 ** 2))
    sig_b = (m_d * 1000 / rm) / (H["teeth"] * (r1 - r0) * H["tooth_h"])
    check(tau < 140 / 3 and sig_b < 240 / 3, "dog clutch (6061-T6, square teeth: positive, no slip)",
          f"worst static hinge moment {m_s:.2f} N m, design {m_d:.1f} N m: tooth root shear {tau:.1f} MPa (limit 140), flank bearing {sig_b:.1f} MPa (limit 240)")
    f_scr = m_d * 1000 / (2 * H["knuckle_screw_y"])
    check(f_scr < 0.25 * 7.0 * 10 * 50 and f_scr < 5900 / 2, "knuckle anchorage (2 x M5 A4 into brass inserts in the blister)",
          f"design {f_scr:.0f} N per screw: insert bearing {f_scr / 70.0:.1f} MPa in ASA (limit 50 / 4)")
    t0, t1 = L.LEG["tongue"]
    sig_t = 6 * m_d * 1000 / (2 * (t1 - t0) * L.LEG["t"] ** 2)
    check(sig_t < 240 / 1.5, "leg tongues at the barrel (6061-T6, 2 x 15.5 x 4)", f"bending {sig_t:.0f} MPa at the design moment (yield 240)")
    sig_p = 6 * m_d * 1000 / (L.LEG["w"] * L.LEG["t"] ** 2)
    check(sig_p < 240 / 3, "leg plate (6061-T6, 90 x 4)", f"bending {sig_p:.0f} MPa at the design moment (yield 240)")
    # side pack hanging on its rail with the dish vertical on a tree (pack weight along -y on the latch tooth)
    m_pack = (P["b_side_r"].Volume() + P["b_side_r_lid"].Volume()) * RHO + 8 * Ms["cell"] + Ms["bms"] + Ms["holder"]
    f_latch = 3 * m_pack * G
    a_lock = (L.LATCH["tooth"] - L.CONN_BLOCK["cl"]) * L.LATCH["w"]
    check(f_latch / a_lock < 30 / 3, "side-pack latch tooth (ASA) with the dish vertical on a tree",
          f"pack {m_pack:.0f} g; design {f_latch:.0f} N on {a_lock:.1f} mm2 of lock face: {f_latch / a_lock:.1f} MPa bearing "
          "(ASA about 30 MPa); the strap across the packs is the primary hold on a tree")
    v_min = min(r[1]["v_tip"] for rr in allres.values() for r in rr)
    out(f"| tipping in wind | note | free-standing it tips in a frontal gust of about {v_min:.0f} m/s at the worst setting "
        "(Cd 1.2, no stakes). Stake the foot (two 6.5 mm holes) for unattended use |")
    out(f"| foot | note | worst static foot load {f_s:.0f} N (design {f_d:.0f} N) on a 90 x 15 TPU foot |")

    # ---- seal, print, envelope ----
    out()
    out("## Seal, print, envelope")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    g, t = L.GROOVE, L.TONGUE
    squeeze = (1.5 - (g["depth"] - t["h"])) / 1.5
    fill = math.pi * 1.5 ** 2 / 4 / (g["width"] * g["depth"] - (t["outer"] - t["inner"]) * t["h"])
    check(0.15 <= squeeze <= 0.3 and fill <= 0.85, "A cover cord seal", f"1.5 cord: {100 * squeeze:.0f} % squeeze, {100 * fill:.0f} % fill")
    flip = lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)  # noqa: E731
    untilt = lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), -L.BASE_ANGLE)  # noqa: E731
    jobs = [("a_shell (dish side down)", flip(P["a_shell"])), ("a_cover (outer face down)", untilt(P["a_cover"])),
            ("adapter", P["adapter"]), ("b_side_r (open rim down)", untilt(P["b_side_r"])),
            ("b_side_r_lid (flat)", untilt(P["b_side_r_lid"])), ("leg_foot (TPU, outer lip down)", untilt(P["leg_foot"]))]
    for n, s in jobs:
        b = s.BoundingBox()
        z0 = b.zmin
        bad = [f for f in s.Faces() if f.Area() > 0.3 and f.BoundingBox().zmax - z0 > 0.05 and -face_nz(f) > math.sin(math.radians(50))]
        spans = sorted((min(f.BoundingBox().xlen, f.BoundingBox().ylen) for f in bad), reverse=True)
        bed = sum(f.Area() for f in s.Faces() if f.BoundingBox().zmax - z0 < 0.02)
        check(max(b.xlen, b.ylen) <= 256 and bed >= 50, f"{n}: 256 mm bed, flat face down",
              f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}; bed contact {bed:.0f} mm2; {len(bad)} overhang faces, widest span "
              f"{spans[0] if spans else 0:.1f} mm")
    env = cq.Compound.makeCompound([P[n] for n in names if not n.startswith("leg")] + [dish]).BoundingBox()
    out(f"| envelope | note | folded: {env.xlen:.0f} wide x {env.ylen:.0f} long (dish 260 x 299), {env.zlen:.0f} mm from the "
        f"dish face to the underside at the tail; about {sum(m for m, _ in mass_list(True)) / 1000:.1f} kg with both packs "
        f"({sum(m for m, _ in mass_list(False)) / 1000:.1f} kg A alone) |")
    out()
    out(f"**{'All checks pass.' if not fails else 'FAILED: ' + ', '.join(fails)}**")
    REP.write_text("\n".join(lines) + "\n")
    print("wrote", REP)


if __name__ == "__main__":
    main()
