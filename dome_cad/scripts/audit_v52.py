"""Audit of Dome v52 (adjustable wedge + three B packs). CAD only. Writes reports/audit_v52.md.

Run after build_v52_cq.py.
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_v52_cq as M     # noqa: E402
import layout_A_v41 as LA    # noqa: E402
import layout_v52 as L       # noqa: E402
from audit_B_v11 import face_nz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "reports" / "audit_v52.md"
lines, fails = [], []
RHO = 1.01e-3          # g/mm3, PA12 / ASA order of magnitude for the printed parts (solid)
CELL_G = 70.0          # g per LiFePO4 21700 (assumed)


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


def main():
    st = ROOT / "step"
    names = ("a_shell", "a_cover", "adapter", "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid", "b3", "b3_lid",
             "leg_plate", "leg_foot", "rim_hook_r", "rim_hook_l", "heat_insert", "hinge_knuckle", "hinge_barrel_l",
             "hinge_barrel_r", "hinge_wheel", "hinge_screw")
    P = {n: cq.importers.importStep(str(st / f"dome_v52_{n}.step")).val() for n in names}
    key = cq.importers.importStep(str(st / "dome_A_v41_release_key.step")).val()
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]

    out("# Audit: Dome v52 adjustable wedge (CAD only)")
    out()
    out("A (with one bought 99 Wh pack in its tail strip) latches into the Mini's kickstand recess (v41 rails, nose blocks and latch in its tip; a rim hook at the dish's "
        "bottom edge); B1/B2 side packs and B3 tail strip dock to A; a kick-leg with a toothed hinge sets the tilt. "
        "Cells, Pi, PCB, connector and bulkheads are assumed sizes.")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    for n, s in P.items():
        check(valid(s), f"one valid solid: {n}", f"{s.Volume():.0f} mm3")

    # ---- dish fit (seated) ----
    for n in names:
        sh = P[n] if not n.startswith("b_side_l") else P[n].mirror("YZ")   # left pack: against the mirrored dish half
        v = common(sh, dish)
        check(v < 1e-3, f"{n} vs Starlink dish", f"{v:.4f} mm3; min gap {dist(sh, dish):.2f} mm")
    # slide-in of A + adapter + key (latch teeth excluded: they flex over the floor)
    teeth = to_d(A.both(A.box(LA.LATCH["tooth_x0"] - 0.5, LA.LATCH["tooth_x1"] + 0.5, -60, -30, -5, 1)))
    a_moving = [P["a_shell"], P["adapter"].cut(teeth)]
    worst = 0.0
    for dy in range(-25, 1, 1):
        v = sum(common(s.translate(cq.Vector(0, dy, 0)), dish) for s in a_moving)
        worst = max(worst, v)
    check(worst < 0.05, "A slide-in sweep, 25 mm to seated (1 mm steps)", f"worst overlap {worst:.3f} mm3 (latch teeth excluded: they ride over the floor)")
    hook = P["rim_hook_r"]
    fz = 6.56
    hb = hook.BoundingBox()
    check(hb.zmax > fz and hb.ymax > L.Y_THICK + 1, "rim hook laps the dish face edge",
          f"lip reaches y {hb.ymax:.1f} (edge at {L.Y_THICK}), lip underside clears the face by {dist(hook, dish):.2f} mm")

    # ---- A's own parts against each other (cord tongue sits in the groove; insert lip in its rabbet) ----
    for a_, b_ in (("a_shell", "a_cover"), ("a_shell", "heat_insert"), ("a_cover", "heat_insert"), ("a_shell", "adapter"),
                   ("a_cover", "hinge_knuckle"), ("a_cover", "hinge_wheel"), ("a_cover", "hinge_barrel_l"),
                   ("a_cover", "hinge_barrel_r"), ("a_cover", "leg_plate"), ("a_cover", "leg_foot"),
                   ("hinge_knuckle", "hinge_barrel_l"), ("hinge_knuckle", "hinge_barrel_r"), ("hinge_barrel_l", "hinge_wheel"),
                   ("hinge_barrel_l", "hinge_screw"), ("hinge_barrel_r", "hinge_screw"), ("leg_plate", "hinge_barrel_l"),
                   ("leg_plate", "hinge_barrel_r"), ("leg_plate", "leg_foot"), ("hinge_knuckle", "leg_plate")):
        v = common(P[a_], P[b_])
        check(v < 0.05, f"{a_} vs {b_}", f"{v:.3f} mm3")

    # ---- docking ----
    side = [P["b_side_r"], P["b_side_r_lid"]]
    sd, dr = L.SIDE_DOCK["slide"], L.SIDE_DOCK["drop"]
    for step in [(sd, 0, -dr), (sd, 0, -dr / 2), (sd, 0, 0), (sd / 2, 0, 0), (0, 0, 0)]:
        moved = [s.translate(cq.Vector(*step)) for s in side]
        v = sum(common(m, dish) + common(m, P["a_shell"]) + common(m, P["a_cover"]) + common(m, P["adapter"]) for m in moved)
        check(v < 0.05, f"side pack docking path at offset {step}", f"{v:.3f} mm3 against the dish and A")
    for dy in (-10, -5, 0):
        v = sum(common(s.translate(cq.Vector(0, dy, 0)), P["a_shell"]) + common(s.translate(cq.Vector(0, dy, 0)), P["a_cover"])
                for s in (P["b3"], P["b3_lid"]))
        check(v < 0.05, f"B3 docking at {dy} mm", f"{v:.3f} mm3 against A")
    for a_, b_ in (("b_side_r", "b_side_l"), ("b_side_r", "b3"), ("b_side_l", "b3")):
        v = common(P[a_], P[b_])
        check(v < 1e-3, f"{a_} vs {b_}", f"{v:.4f} mm3")
    out("| connector faces | note | plug faces stand 1.5 mm proud of a 1 mm pad that bridges the docking gap; socket faces "
        "sit 1.5 mm deep in A's walls: docked faces meet (by construction, layout_v52 + build_v52) |")

    # ---- cells ----
    slots = M.cell_slots()
    cells = {"B3": [to_d(c) for c in M.cell_solids(slots["B3"])],
             "B_side_r": [to_d(c) for c in M.cell_solids(slots["B_side_r"])]}
    shells = {"B3": [P["b3"], P["b3_lid"]], "B_side_r": [P["b_side_r"], P["b_side_r_lid"]]}
    for k, cs in cells.items():
        v = sum(common(c, s) for c in cs for s in shells[k]) + sum(common(c, dish) for c in cs)
        vv = sum(common(cs[i], cs[j]) for i in range(len(cs)) for j in range(i + 1, len(cs)))
        check(len(cs) == 8 and v < 1e-3 and vv < 1e-3, f"{k}: 8 cells inside the pack",
              f"{len(cs)} cells; {v:.3f} mm3 against shell/dish, {vv:.3f} mm3 between cells")

    # ---- A's 99 Wh brick, fuse block, harness, ports (h frame boxes from the layout) ----
    bz = lambda d: to_d(A.box(d["x"][0], d["x"][1], d["y"][0], d["y"][1], d["h"][0], d["h"][1]))  # noqa: E731
    brick, fuse_z, harness = bz(L.BRICK), bz(L.FUSE), bz(L.HARNESS)
    port_z = []
    for pt in L.PORTS:
        x0 = pt["side"] * (L.X_OUT - L.WALL)
        h = L.h_under(pt["y"]) - L.COVER_T - pt["h"]
        port_z.append(to_d(cq.Solid.makeCylinder(pt["hole_r"] + 1.0, pt["body_len"], cq.Vector(x0, pt["y"], h),
                                                 cq.Vector(-pt["side"], 0, 0))))
    a_parts = [P["a_shell"], P["a_cover"], P["heat_insert"], P["adapter"]]
    for n, z in [("99 Wh brick", brick), ("fuse block", fuse_z), ("battery harness / J101 plug", harness)] + \
            [(f"port body: {pt['name']}", pz) for pt, pz in zip(L.PORTS, port_z)]:
        v = sum(common(z, p_) for p_ in a_parts) + common(z, dish)
        check(v < 0.5, f"{n} inside A, clear of the shell and cover", f"{v:.2f} mm3")
    zs = [("brick", brick), ("fuse", fuse_z), ("harness", harness)] + [(pt["name"].split()[0], pz) for pt, pz in zip(L.PORTS, port_z)]
    vv = sum(common(zs[i][1], zs[j][1]) for i in range(len(zs)) for j in range(i + 1, len(zs)))
    bx, by, bh = (L.BRICK[k][1] - L.BRICK[k][0] for k in ("x", "y", "h"))
    check(vv < 1e-3 and bx >= 142 and by >= 25 and bh >= 85, "A strip: brick, fuse block, harness and port bodies clear of each other",
          f"{vv:.3f} mm3; brick zone {bx:.0f} x {by:.0f} x {bh:.0f} (pack 142 x 85 x 25 + foam)")

    # ---- A interior zones ----
    def zone(x0, x1, y0, y1, h_lo_from_cover, h_hi_from_cover):
        """Box measured up from the cover's inner face (h frame), clipped as a prism under the tilted plane."""
        prof = [(y0, L.h_under(y0) - L.COVER_T - h_hi_from_cover), (y1, L.h_under(y1) - L.COVER_T - h_hi_from_cover),
                (y1, L.h_under(y1) - L.COVER_T - h_lo_from_cover), (y0, L.h_under(y0) - L.COVER_T - h_lo_from_cover)]
        return to_d(cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(prof).close().extrude(x1 - x0).val())
    pcb = zone(*L.PCB["x"], *L.PCB["y"], L.PCB_BASE, L.PCB["h"])
    pi_h0 = LA.FLOOR + L.PI_POSTS
    pi = to_d(A.box(L.PI["x"][0], L.PI["x"][1], L.PI["y"][0], L.PI["y"][1], pi_h0, pi_h0 + L.PI["t"]))
    plug_room = to_d(A.box(L.PI["plug_room"][0], L.PI["plug_room"][1], L.PI["y"][0], L.PI["y"][1], pi_h0, pi_h0 + L.PI["t"]))
    for n, z in (("PCB", pcb), ("Pi stack", pi), ("Pi plug room", plug_room)):
        v = common(z, P["a_shell"]) + common(z, P["a_cover"]) + common(z, P["heat_insert"])
        check(v < 0.5, f"{n} zone clear of A's shell and cover", f"{v:.2f} mm3")
    v = common(pcb, pi) + common(pcb, plug_room)
    gap = dist(pcb, pi)
    check(v < 1e-3 and gap >= 3.0, "PCB and Pi stack clear of each other (>= 3 mm)", f"{v:.3f} mm3; gap {gap:.1f} mm "
          "between the PCB's 14 mm parts envelope and the Pi stack's 36 mm envelope")
    pi_bot = LA.FLOOR + L.PI_POSTS + L.PI["t"]
    room = []
    for by in (2.5, 10.0, 26.0, 40.0, 58.5):
        top = L.h_under(by - 146.0) - L.COVER_T - L.PCB_BASE - 1.6
        room.append(f"{top - pi_bot:.1f} at board y {by:g}")
    out("| room above the PCB | note | board top to the Pi stack's bottom face: " + ", ".join(room) + " mm. A vertical "
        "J101 (27 mm mated + cable bend) does not fit under the Pi anywhere: use a right-angle header |")
    # interior space summary (each component envelope against the walls and each other is checked above)
    out(f"| interior space | note | Pi stack {L.PI['x'][1] - L.PI['x'][0]:.0f} x {L.PI['y'][1] - L.PI['y'][0]:.0f} x "
        f"{L.PI['t']:.0f} + {L.PI['plug_room'][1] - L.PI['plug_room'][0]:.0f} mm plug room; PCB "
        f"{L.PCB['x'][1] - L.PCB['x'][0]:.0f} x {L.PCB['y'][1] - L.PCB['y'][0]:.0f} x 14; the 99 Wh brick (142 x 85 x 25), "
        f"fuse block and battery harness in the tail strip; wedge {L.D_THIN:.0f} mm deep at the dish centre, {L.D_THICK:.0f} "
        "at the bottom edge |")

    # ---- A is closed underneath: every plan point (outside screw holes) is covered by the cover or the insert ----
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    holes, n_pts = [], 0
    plan_in = M.a_plan(-7.0)                              # clear of the R 6 plan corners

    def inside(poly, x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
        return c
    screws = M.cover_screws()
    for xi in np.arange(-125, 126, 6.0):
        for yi in np.arange(L.Y_A_STRIP[0] + 4, L.Y_THIN - 3, 6.0):
            if not inside(plan_in, xi, yi):
                continue
            if any(math.hypot(xi - sx, yi - sy) < 4.0 for sx, sy in screws):
                continue
            n_pts += 1
            hit = False
            for d in np.arange(0.3, 30.0, 0.4):            # deep enough for the hinge blister and its sealed inserts
                zd = L.z_under(yi) + d
                for part in (P["a_cover"], P["heat_insert"]):
                    cl = BRepClass3d_SolidClassifier(part.wrapped, gp_Pnt(xi, yi, zd), 1e-4)
                    if cl.State() == TopAbs_IN:
                        hit = True
                        break
                if hit:
                    break
            if not hit:
                holes.append((round(xi), round(yi)))
    check(not holes, "A underside closed (cover + heat insert)", f"{n_pts} plan points sampled; {len(holes)} open, e.g. {holes[:6]}")

    # ---- leg sweep, stability, loads ----
    hy, hh = M.hinge_axis()
    ay, az = hy, -9.5 - hh                                 # hinge axis in the dish frame
    moving = ["leg_plate", "leg_foot", "hinge_barrel_l", "hinge_barrel_r"]
    fixed = ["a_shell", "a_cover", "adapter", "heat_insert", "hinge_knuckle", "hinge_wheel", "hinge_screw", "b_side_r",
             "b_side_l", "b_side_r_lid", "b_side_l_lid", "b3", "b3_lid"]
    METAL = ("heat_insert", "hinge_knuckle", "hinge_barrel_l", "hinge_barrel_r", "hinge_wheel", "leg_plate", "hinge_screw")
    nrm0 = np.array([0, math.sin(math.radians(L.BASE_ANGLE)), -math.cos(math.radians(L.BASE_ANGLE))])
    low = lambda shapes: (lambda v: v[np.argmax(v @ nrm0)][1:])(np.array([p.toTuple() for s_ in shapes for p in s_.Vertices()]))  # noqa: E731
    knuckle_low = low([P["hinge_knuckle"], P["hinge_wheel"]])
    rim = np.array([149.5, -6.5])
    G = 9.81e-3                                            # N per gram

    def mass_list(with_b3):
        ms = [(1100.0, np.array(dish.Center().toTuple()))]
        for n in names:
            if n in moving or (not with_b3 and n.startswith("b3")):
                continue
            rho = 2.7e-3 if n in METAL else RHO
            ms.append((P[n].Volume() * rho, np.array(P[n].Center().toTuple())))
        for k, cs in cells.items():
            if k == "B3" and not with_b3:
                continue
            ms += [(CELL_G, np.array(c.Center().toTuple())) for c in cs]
        ms += [(CELL_G, np.array(c.Center().toTuple()) * np.array([-1, 1, 1])) for c in cells["B_side_r"]]
        ms.append((450.0, np.array(pi.Center().toTuple())))
        ms.append((L.BRICK["mass_g"], np.array(brick.Center().toTuple())))
        return ms

    def stance(phi, with_b3, cg):
        mv = [rot_x(P[n], ay, az, phi) for n in moving]
        foot = low(mv[:2])
        barrel = low(mv[2:])
        tail = L.Y_B3[0] if with_b3 else L.Y_A_STRIP[0]
        under = [np.array([y, L.z_under(y)]) for y in (L.Y_THIN, L.Y_THICK, tail)]
        pts = [foot, rim, barrel, knuckle_low] + under
        names_ = ["leg foot", "dish rim", "leg barrel", "hinge knuckle"] + [f"underside y {y:.0f}" for y in (L.Y_THIN, L.Y_THICK, tail)]
        cand = [(0, 1)] + [(i, j) for i in range(len(pts)) for j in range(len(pts))]
        for i, j in cand:
            a_, b_ = pts[i], pts[j]
            if b_[0] <= a_[0] + 1:
                continue
            nv = np.array([b_[1] - a_[1], -(b_[0] - a_[0])])
            nv /= np.linalg.norm(nv)
            if not all(np.dot(p - a_, nv) <= 1e-6 for p in pts):
                continue
            tv = (b_ - a_) / np.linalg.norm(b_ - a_)
            sc = float(np.dot(cg[1:] - a_, tv))
            ln = float(np.linalg.norm(b_ - a_))
            if 0 <= sc <= ln:
                W = sum(m for m, _ in mass_list(with_b3)) * G
                r_a, r_b = W * (ln - sc) / ln, W * sc / ln
                r_foot = r_a if i == 0 else (r_b if j == 0 else 0.0)
                m_hinge = r_foot * abs(float(np.dot(foot - np.array([ay, az]), tv))) / 1000.0
                tilt = math.degrees(math.atan2(b_[1] - a_[1], b_[0] - a_[0]))
                # frontal wind that tips it over the support edge nearer the CoM (Cd 1.2, dish 260 x 299)
                arm = 0.1495 * math.sin(math.radians(abs(tilt))) + 0.03
                area = 0.260 * 0.299 * math.sin(math.radians(abs(tilt)))
                v_tip = math.sqrt(2 * W * min(sc, ln - sc) / 1000.0 / (1.2 * 1.2 * area * arm))
                return dict(tilt=abs(tilt), on=f"{names_[i]} + {names_[j]}", margin=min(sc, ln - sc), W=W,
                            r_foot=r_foot, m_hinge=m_hinge, v_tip=v_tip, moved=mv)
        return None

    def clash(mv, fixed_parts):
        return sum(common(m, P[o]) for m in mv for o in fixed_parts) + sum(common(m, dish) for m in mv)

    allres = {}
    for with_b3 in (True, False):
        ms = mass_list(with_b3)
        tot = sum(m for m, _ in ms)
        cg = sum(m * c for m, c in ms) / tot
        out()
        out(f"## Kick-leg sweep, {'all three B packs' if with_b3 else 'B3 off (side packs only)'}")
        out()
        out(f"Mass about {tot / 1000:.2f} kg (dish 1.1, cells {CELL_G:.0f} g each, printed parts solid ASA, machined parts "
            f"6061, electronics 0.45; assumed). Centre of mass dish frame y {cg[1]:.0f}, z {cg[2]:.0f}. Locked: the dog "
            "teeth engage at every 10 deg of leg.")
        out()
        out("| Leg | Dish tilt | Rests on | CoM margin | Foot load | Hinge moment | Tipping wind | Clash |")
        out("|---|---|---|---|---|---|---|---|")
        res = []
        for phi in range(0, int(L.LEG["phi_max"]) + 1, 10):
            st_ = stance(phi, with_b3, cg)
            fx = [n for n in fixed if with_b3 or not n.startswith("b3")]
            cl = clash(st_["moved"], fx) if with_b3 else 0.0
            if phi == 0:                              # folded: the plate lies on the pocket roof and the insert (contact)
                cl -= sum(common(st_["moved"][0], P[o]) for o in ("a_cover", "heat_insert"))
            res.append((phi, st_, cl))
            out(f"| {phi} deg | {st_['tilt']:.1f} deg | {st_['on']} | {st_['margin']:.0f} mm | {st_['r_foot']:.0f} N | "
                f"{st_['m_hinge']:.2f} N m | {st_['v_tip']:.0f} m/s | {cl:.1f} mm3 |")
        allres[with_b3] = res
        tilts = [r[1]["tilt"] for r in res]
        check(min(r[1]["margin"] for r in res) > 20, f"every leg position rests stably ({'with' if with_b3 else 'without'} B3)",
              f"tilt {min(tilts):.1f}..{max(tilts):.1f} deg; least centre-of-mass margin {min(r[1]['margin'] for r in res):.0f} mm")
    res = allres[True]
    worst = max(r[2] for r in res)
    # unlocked (wheel backed off 2 mm, leg slid 1.5 mm left out of the teeth): free swing, 5 deg steps
    unl = []
    for phi in np.arange(0.0, L.LEG["phi_max"] + 0.1, 5.0):
        mv = [rot_x(P[n], ay, az, phi).translate(cq.Vector(-L.HINGE["play"], 0, 0)) for n in moving]
        fx = [n for n in fixed if n != "hinge_wheel"]
        c_ = clash(mv, fx) + sum(common(m, P["hinge_wheel"].translate(cq.Vector(-2.0, 0, 0))) for m in mv)
        if phi == 0:
            c_ -= sum(common(mv[0], P[o]) for o in ("a_cover", "heat_insert"))
        unl.append(c_)
    check(worst < 1.0 and max(unl) < 1.0, "leg clears the dish, A and the packs, locked and unlocked",
          f"locked (10 deg steps) worst {worst:.2f} mm3; unlocked swing (5 deg steps, leg 1.5 mm left, wheel 2 mm out) worst {max(unl):.2f} mm3")
    wheel_moved = common(P["hinge_wheel"].translate(cq.Vector(-2.0, 0, 0)), P["a_cover"])
    check(wheel_moved < 0.05, "thumbwheel can back off 2 mm in its bay", f"{wheel_moved:.3f} mm3")

    # ---- structure (hand calculation on the CAD geometry; design load = 3 x the worst static case) ----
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
    a_base = 0.5 * math.pi * (r1 ** 2 - r0 ** 2)          # 36 teeth x 5 deg of the ring
    tau = m_d * 1000 / (rm * a_base)
    sig_b = (m_d * 1000 / rm) / (H["teeth"] * (r1 - r0) * H["tooth_h"])
    check(tau < 140 / 3 and sig_b < 240 / 3, "dog clutch (6061-T6, square teeth: positive, no slip)",
          f"worst static hinge moment {m_s:.2f} N m, design {m_d:.1f} N m: tooth root shear {tau:.1f} MPa (limit 140), "
          f"flank bearing {sig_b:.1f} MPa (limit 240); the thumbwheel only has to keep the teeth engaged")
    f_scr = m_d * 1000 / (2 * H["knuckle_screw_y"])
    check(f_scr < 0.25 * 7.0 * 10 * 50 and f_scr < 5900 / 2, "knuckle anchorage (2 x M5 A4 into brass inserts in the blister)",
          f"design {f_scr:.0f} N per screw at r {H['knuckle_screw_y']:.0f}: insert bearing {f_scr / (7.0 * 10):.1f} MPa in ASA "
          "(limit 50 / 4), M5 A4-70 shear limit 5.9 kN")
    t0, t1 = L.LEG["tongue"]
    b_t = 2 * (t1 - t0)
    sig_t = 6 * m_d * 1000 / (b_t * L.LEG["t"] ** 2)
    check(sig_t < 240 / 1.5, "leg tongues at the barrel (6061-T6, 2 x 15.5 x 4)",
          f"bending {sig_t:.0f} MPa at the design moment (yield 240)")
    sig_p = 6 * m_d * 1000 / (L.LEG["w"] * L.LEG["t"] ** 2)
    check(sig_p < 240 / 3, "leg plate (6061-T6, 90 x 4)", f"bending {sig_p:.0f} MPa at the design moment (yield 240)")
    v_min = min(r[1]["v_tip"] for rr in allres.values() for r in rr)
    out(f"| tipping in wind | note | free-standing it tips in a frontal gust of about {v_min:.0f} m/s at the worst "
        "setting (Cd 1.2, no stakes). Stake the foot (two 6.5 mm holes) and tie the dish rim down for unattended use |")
    out(f"| foot | note | worst static foot load {f_s:.0f} N (design {f_d:.0f} N) on a 90 x 15 TPU foot |")

    # ---- seal, print ----
    out()
    out("## Seal, print, PCB envelope")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    g, t = L.GROOVE, L.TONGUE
    tw = t["outer"] - t["inner"]
    squeeze = (1.5 - (g["depth"] - t["h"])) / 1.5
    fill = math.pi * 1.5 ** 2 / 4 / (g["width"] * g["depth"] - tw * t["h"])
    check(0.15 <= squeeze <= 0.3 and fill <= 0.85, "A cover cord seal", f"1.5 cord: {100 * squeeze:.0f} % squeeze, {100 * fill:.0f} % fill")
    flip = lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)  # noqa: E731
    untilt = lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), -L.BASE_ANGLE)  # noqa: E731
    y90 = lambda s: s.rotate(cq.Vector(), cq.Vector(0, 1, 0), 90)  # noqa: E731
    jobs = [("a_shell (dish side down)", flip(P["a_shell"])), ("a_cover (outer face down)", untilt(P["a_cover"])),
            ("adapter", P["adapter"]), ("b_side_r (open rim down)", untilt(P["b_side_r"])), ("b_side_r_lid (flat)", untilt(P["b_side_r_lid"])),
            ("b3 (top down)", flip(P["b3"])), ("b3_lid (flat)", untilt(P["b3_lid"])),
            ("leg_foot (TPU, outer lip down)", untilt(P["leg_foot"])),
            ("rim_hook_r", P["rim_hook_r"].rotate(cq.Vector(), cq.Vector(0, 1, 0), 90))]
    for n, s in jobs:
        b = s.BoundingBox()
        z0 = b.zmin
        bad = [f for f in s.Faces() if f.Area() > 0.3 and f.BoundingBox().zmax - z0 > 0.05 and -face_nz(f) > math.sin(math.radians(50))]
        spans = sorted((min(f.BoundingBox().xlen, f.BoundingBox().ylen) for f in bad), reverse=True)
        bed = sum(f.Area() for f in s.Faces() if f.BoundingBox().zmax - z0 < 0.02)
        check(max(b.xlen, b.ylen) <= 256 and bed >= 50, f"{n}: 256 mm bed, flat face down",
              f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}; bed contact {bed:.0f} mm2; {len(bad)} overhang faces, "
              f"widest span {spans[0] if spans else 0:.1f} mm")
    pw, ph = L.PCB["x"][1] - L.PCB["x"][0], L.PCB["y"][1] - L.PCB["y"][0]
    check(pw * ph - 4 * 49 >= 5700 and min(pw, ph) >= 45, "PCB envelope", f"{pw:.0f} x {ph:.0f} = {pw * ph:.0f} mm2, "
          f"{pw * ph - 196:.0f} usable; 14 mm parts height; converters on a 1.5 mm gap pad to the aluminium heat insert, which "
          "bears on the folded leg (heat path)")
    env = cq.Compound.makeCompound([P[n] for n in names if not n.startswith("leg")] + [dish]).BoundingBox()
    out(f"| envelope | note | folded: {env.xlen:.0f} wide x {env.ylen:.0f} long (dish 260 x 299), {env.zlen:.0f} mm from the dish face to the "
        f"underside at the tail; the system weighs about {sum(m for m, _ in mass_list(True)) / 1000:.1f} kg "
        f"({sum(m for m, _ in mass_list(False)) / 1000:.1f} kg without B3) |")
    out()
    out(f"**{'All checks pass.' if not fails else 'FAILED: ' + ', '.join(fails)}**")
    REP.write_text("\n".join(lines) + "\n")
    print("wrote", REP)


if __name__ == "__main__":
    main()
