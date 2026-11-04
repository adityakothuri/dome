"""Audit of Dome P1 (simple prototype: constant-depth A, two slide-on side packs, fixed prop). CAD only.
Writes reports/audit_p1.md. Run after build_p1_cq.py.

Four parts:
  1. Fit: every part against the Starlink STEP, against each other and against every layout zone; the A slide-in and the
     side-pack slide-on paths; connector mating; screws in whole bosses.
  2. Printability: each printed part in its print orientation: one valid solid, the 256 mm bed, bed contact, every
     downward face either a short bridge or inside a declared support zone, and wall thickness by ray casting (>= 1.2 mm,
     three 0.4 mm lines; the inherited cord-groove lip is the one allowed exception, 0.7 mm = two lines).
  3. Assembly: every bought part can reach its place along its fitting direction (the brick, Pi stack and fuses through
     the open underside before the cover, PCB + heat plate + fuse block with the cover, Powerpole housings into their
     windows, the pack bricks through the packs' open tops, the well cover), and the stability on the prop.
  4. Function: the product's functions (CLAUDE.md 1, 8, 9 and the PCB project's connections) mapped to the checks above.
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_p1_cq as M      # noqa: E402
import layout_A_v41 as LA    # noqa: E402
import layout_p1 as L        # noqa: E402
from audit_B_v11 import face_nz  # noqa: E402
from audit_v53 import common, dist, valid  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "reports" / "audit_p1.md"
NAMES = ("a_shell", "a_cover", "adapter", "heat_plate", "well_cover", "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid", "stand_panel", "stand_bar")
EXTRA = {"release_key": "step/dome_A_v41_release_key.step"}
ASA = 1.07e-3          # g/mm3 solid; printed parts at 4 walls / 15 % infill weigh about 65 % of solid (assumed)
MIN_WALL, BRIDGE_MAX = 1.2, 12.0
lines, fails, results = [], [], {}


def out(s=""):
    print(s, flush=True)
    lines.append(s)


def check(ok, label, detail, key=None):
    out(f"| {label} | {'pass' if ok else '**FAIL**'} | {detail} |")
    if not ok:
        fails.append(label)
    if key:
        results.setdefault(key, []).append(bool(ok))


def section(title):
    out()
    out(f"## {title}")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")


def to_d(shape_h):
    return A.oriented(A.to_dish(shape_h))


def hbox(x0, x1, y0, y1, h0, h1):
    """h-frame box as a dish-frame solid."""
    return to_d(M.box(x0, x1, y0, y1, h0, h1))


def mv(s, dy=0.0, dx=0.0, dz=0.0):
    return s.translate(cq.Vector(dx, dy, dz))


def chamfered_box(x0, x1, y0, y1, h0, h1, c):
    """Brick envelope with its vertical (plan) corners chamfered: shrink-wrapped bricks have rounded corners (assumed R >= c)."""
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, h1 - h0, centered=False).edges("|Z").chamfer(c).val()
            .translate(cq.Vector(x0, y0, h0)))


def B_zones():
    z = {n: M.B.zone_solid(*v[:7]) for n, v in L.ZONES.items()}
    b = L.A_BRICK
    z["A brick"] = chamfered_box(*b["x"], *b["y"], *b["t"], L.BRICK["corner"])
    return z


# ---------------- printability helpers ----------------
FLIP = lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)  # noqa: E731
UNFLIP = lambda p: (p[0], -p[1], -p[2])  # noqa: E731
SAME = lambda s: s  # noqa: E731
Y90 = lambda s: s.rotate(cq.Vector(), cq.Vector(0, 1, 0), 90)  # noqa: E731
UNY90 = lambda p: (-p[2], p[1], p[0])  # noqa: E731
YM90 = lambda s: s.rotate(cq.Vector(), cq.Vector(0, 1, 0), -90)  # noqa: E731
UNYM90 = lambda p: (p[2], p[1], -p[0])  # noqa: E731
_hy, _hz = L.STAND["hinge"][0], -9.5 - L.D - L.STAND["hinge"][1]      # plate hinge axis in the dish frame
_hp = L.STAND["phi"][L.PROP_TILT] - 180.0                              # the panel STEP is at PROP_TILT; built folded
PLATE_FLAT = lambda s: s.rotate(cq.Vector(0, _hy, _hz), cq.Vector(1, _hy, _hz), _hp)  # noqa: E731   folded: outer face is lowest


def UNPLATE(p):
    """Point in the panel's print pose (folded, outer face on the bed) back to the dish frame."""
    a_ = math.radians(-_hp)
    y, z = p[1] - _hy, p[2] - _hz
    return (p[0], _hy + y * math.cos(a_) - z * math.sin(a_), _hz + y * math.sin(a_) + z * math.cos(a_))


# part: (print orientation, its inverse for points, how it lies, declared support zones as h-frame boxes)
_pk = (L.CONN_BLOCK["x"][0] - 1, L.A_X + L.GAP + 1, L.Y_TAIL - 1, L.Y_TAIL + L.CONN_BLOCK["s"][1] + 1, L.D - L.CONN_BLOCK["n"][0] - 1, L.D + 1)
_house = (L.HOUSE_X0 - 1, L.A_X + 1, L.Y_TAIL - 1, L.Y_TAIL + L.PP_A["s"][1] + 3, L.D - L.CONN_BLOCK["n"][1] - 6.0, L.D + 1)
PRINT = {
    "a_shell": (FLIP, UNFLIP, "dish side down", [_house, (-_house[1], -_house[0], *_house[2:]),
                                                 (-80, 80, L.Y_SPLIT - 1, 5, -5, L.TIP_GRAFT_H)]),
    "a_cover": (SAME, None, "outer face down", []),
    "adapter": (SAME, None, "base-side face down, latch teeth up", []),
    "b_side_r": (SAME, None, "floor down", [_pk]),
    "b_side_l": (SAME, None, "floor down", [(-_pk[1], -_pk[0], *_pk[2:])]),
    "b_side_r_lid": (FLIP, UNFLIP, "dish side down", []),
    "b_side_l_lid": (FLIP, UNFLIP, "dish side down", []),
    "stand_panel": (PLATE_FLAT, UNPLATE, "back panel: outer face down", []),
    "stand_bar": (SAME, None, "hinge bar: outer face down", []),
    "well_cover": (SAME, None, "plate down, lip up", []),
    "release_key": (FLIP, UNFLIP, "flat, channel side up", []),
}
SUPPORT_TEXT = {"a_shell": "in the two rear-corner connector pockets, under the pocket housings and Powerpole sleeves; "
                           "the v41 tip's flank-rail steps",
                "b_side_r": "5 mm under the connector block", "b_side_l": "5 mm under the connector block"}


def in_box(p_h, b):
    return b[0] <= p_h[0] <= b[1] and b[2] <= p_h[1] <= b[3] and b[4] <= p_h[2] <= b[5]


def thickness(shape, n=3000, seed=1):
    """Local wall thickness at n area-weighted surface points: distance along the inward normal to the next surface,
    counted only when that surface does not touch the start face (an acute edge, e.g. a 45 deg dovetail corner or a foot
    cut at 20 deg, is a wedge, not a thin wall). Returns [(t, point)], wedge-only count, misses."""
    from OCP.gp import gp_Dir, gp_Lin, gp_Pnt
    from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
    from OCP.TopAbs import TopAbs_FACE, TopAbs_VERTEX
    from OCP.TopExp import TopExp
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape, TopTools_IndexedMapOfShape
    fmap = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape.wrapped, TopAbs_FACE, fmap)
    vmap = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_VERTEX, TopAbs_FACE, vmap)
    adj = set()
    for i in range(1, vmap.Extent() + 1):
        fl = [fmap.FindIndex(f) for f in vmap.FindFromIndex(i)]
        adj.update((a_, b_) for a_ in fl for b_ in fl)
    tri_a, tri_b, tri_c, tri_f = [], [], [], []
    for i in range(1, fmap.Extent() + 1):
        verts, tris = cq.Face(fmap.FindKey(i)).tessellate(0.2, 0.3)
        if not tris:
            continue
        V = np.array([v.toTuple() for v in verts])
        T = np.array(tris)
        tri_a.append(V[T[:, 0]]); tri_b.append(V[T[:, 1]]); tri_c.append(V[T[:, 2]]); tri_f.append(np.full(len(T), i))
    a, b, c, fi = (np.concatenate(q) for q in (tri_a, tri_b, tri_c, tri_f))
    cr = np.cross(b - a, c - a)
    area = 0.5 * np.linalg.norm(cr, axis=1)
    keep = area > 1e-4
    a, b, c, fi, cr, area = a[keep], b[keep], c[keep], fi[keep], cr[keep], area[keep]
    nrm = cr / (2 * area[:, None])
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(area), size=n, p=area / area.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s1 = np.sqrt(r1)
    pts = (1 - s1)[:, None] * a[idx] + (s1 * (1 - r2))[:, None] * b[idx] + (s1 * r2)[:, None] * c[idx]
    inter = IntCurvesFace_ShapeIntersector()
    inter.Load(shape.wrapped, 1e-4)
    out_t, wedge, miss = [], 0, 0
    for p, d, f0 in zip(pts, nrm[idx], fi[idx]):
        inter.Perform(gp_Lin(gp_Pnt(*(p - 0.005 * d)), gp_Dir(*(-d))), 0.02, 1e4)
        hits = sorted((inter.WParameter(i), fmap.FindIndex(inter.Face(i))) for i in range(1, inter.NbPnt() + 1))
        if not hits:
            miss += 1
            continue
        wall = [h for h in hits if (int(f0), h[1]) not in adj]
        if hits[0][0] < MIN_WALL and (not wall or wall[0][0] > hits[0][0] + 1e-6):
            wedge += 1
        out_t.append(((wall[0][0] if wall else 1e3) + 0.005, p))
    return out_t, wedge, miss


def main():
    st = ROOT / "step"
    P = {n: cq.importers.importStep(str(st / f"dome_p1_{n}.step")).val() for n in NAMES}
    P.update({n: cq.importers.importStep(str(ROOT / f)).val() for n, f in EXTRA.items()})
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
    right = lambda n: P[n].mirror("YZ") if n.endswith("_l") or n.startswith("b_side_l") else P[n]  # noqa: E731
    zones = {n: to_d(z) for n, z in B_zones().items()}
    shell = P["a_shell"]

    out("# Audit: Dome P1 simple prototype (CAD only)")
    out()
    out(f"A is a constant-depth box ({2 * L.A_X:.1f} wide, {L.D:.0f} mm deep from the recess floor) on the v41 dish "
        f"interface. Its {L.BRICK['l']:.0f} x {L.BRICK['w']:.0f} x {L.BRICK['t']:.0f} LiFePO4 brick lies flat in front of the Pi stack, "
        "above the PCB, which stands on a 3 mm aluminium plate set into the cover. Two side packs (one brick each) slide on "
        "from behind on dovetails and mate through Anderson Powerpole pairs in A's rear corners; each connector block "
        f"bottoms in its pocket (the stop) and one flush M4 screw along it holds the pack; the rear face is flat. A printed back panel on two friction hinges (folds flat as A's back face) stands the dish at any angle from about 20 to 55 deg; checked at {', '.join(f'{t:.0f}' for t in L.KICK_TILTS) } deg or folds flat. PCB numbers are "
        "dome_a_board 9b9f5d8 (3 Nov); battery and Powerpole sizes are vendor sizes; masses are assumed.")

    # ======================= 1. fit =======================
    section("1. Fit")
    for n, s in P.items():
        check(valid(s), f"one valid solid: {n}", f"{s.Volume():.0f} mm3", key="parts")
    for n in [n for n in P if n != "release_key"]:
        v = common(right(n), dish)
        check(v < 1e-3, f"{n} vs Starlink dish", f"{v:.4f} mm3; min gap {dist(right(n), dish):.2f} mm", key="dish")
    teeth = to_d(A.both(A.box(LA.LATCH["tooth_x0"] - 0.5, LA.LATCH["tooth_x1"] + 0.5, -60, -30, -5, 1)))
    a_moving = [shell, P["adapter"].cut(teeth)]
    worst = max(sum(common(mv(s, dy), dish) for s in a_moving) for dy in range(-25, 1, 1))
    check(worst < 0.05, "A slide-in sweep, 25 mm to seated (1 mm steps)", f"worst overlap {worst:.3f} mm3 (latch teeth "
          "excluded; v41 latch, key and rails verified in reports/audit_A_v41.md)", key="dish")
    a_parts = ("a_shell", "a_cover", "adapter", "heat_plate", "well_cover", "stand_panel", "stand_bar")
    for i, a_ in enumerate(a_parts):
        for b_ in a_parts[i + 1:]:
            v = common(P[a_], P[b_])
            check(v < 0.05, f"{a_} vs {b_}", f"{v:.3f} mm3", key="parts")
    check(dist(P["stand_bar"], P["a_cover"]) < 0.01, "hinge bar sits on the cover", f"gap {dist(P['stand_bar'], P['a_cover']):.3f} mm", key="prop")
    check(dist(P["heat_plate"], P["a_cover"]) < 0.01, "heat plate sits on the cover's inner face", "bond line by MS polymer", key="heat")
    for zn, z in zones.items():
        hits = {n: common(z, P[n]) for n in ("a_shell", "a_cover", "adapter", "well_cover") + (("heat_plate",) if zn != "heat plate" else ())}
        v = sum(hits.values())
        check(v < 0.05, f"zone clear of A's parts: {zn}", f"{v:.3f} mm3" + ("" if v < 0.05 else f" {hits}"), key="zones")
    keys = [k for k in zones]
    clash = [f"{a_} / {b_} {common(zones[a_], zones[b_]):.1f}" for i, a_ in enumerate(keys) for b_ in keys[i + 1:]
             if common(zones[a_], zones[b_]) > 0.05]
    check(not clash, "A's zones clear of each other", f"{len(keys)} zones; " + ("; ".join(clash) if clash else "0 mm3 everywhere"), key="zones")
    check(dist(zones["Pi stack"], zones["PCB + 14 mm parts"]) >= 3.0, "PCB parts to the Pi stack >= 3 mm",
          f"{dist(zones['Pi stack'], zones['PCB + 14 mm parts']):.1f} mm", key="zones")
    gb = min(dist(zones["A brick"], zones["PCB + 14 mm parts"]), dist(zones["A brick"], zones["PCB rear strip (15.5 mm)"]))
    check(gb >= 1.5, "PCB parts to A's brick >= 1.5 mm", f"{gb:.1f} mm (14 mm parts {dist(zones['A brick'], zones['PCB + 14 mm parts']):.1f}, "
          f"15.5 mm rear strip {dist(zones['A brick'], zones['PCB rear strip (15.5 mm)']):.1f})", key="zones")
    # the PCB project's populated envelope (out/dome_a_envelope.step, KiCad STEP frame: rear edge at Y 0, front at Y -66,
    # board bottom at Z 0) placed as a rigid body: 180 deg about the dish normal, board bottom PCB_BASE above the underside
    env_p = ROOT.parent / "dome_a_board" / "out" / "dome_a_envelope.step"
    if env_p.exists():
        env = (cq.importers.importStep(str(env_p)).val().rotate(cq.Vector(), cq.Vector(0, 0, 1), 180)
               .translate(cq.Vector(47.0, L.PCB_Y0, -9.5 - (L.D - L.PCB_BASE))))
        hits = {n: common(env, P[n]) for n in ("a_shell", "a_cover", "heat_plate", "adapter", "well_cover")}
        hits.update({zn: common(env, zones[zn]) for zn in ("A brick", "Pi stack", "Pi plug room", "B-bus fuse block (2 x 10 A)",
                                                           "inline 15 A battery fuse", "sensor breakout (BME688 + SHTC3)")})
        eb = env.BoundingBox()
        bad = {k: round(v, 2) for k, v in hits.items() if v > 0.05}
        check(not bad, "PCB project's populated envelope (dome_a_board 9b9f5d8) placed rigidly",
              f"0 mm3 against shell, cover, plate, adapter, well cover, brick, Pi, fuses, sensor; plugs reach dish y {eb.ymin:.1f}"
              f"..{eb.ymax:.1f} (rear plugs toward the tail); parts top {-9.5 - eb.zmax:.1f} h vs brick {L.A_BRICK['t'][1]:.1f}; "
              f"tails {L.D - L.PLATE['u'][1] - (-9.5 - eb.zmin):.1f} mm above the plate" + (f"; CLASH {bad}" if bad else ""), key="zones")
    ports = {pt["name"]: to_d(cq.Solid.makeCylinder(pt["nut_r"], pt["body_len"], cq.Vector(pt["x"], L.Y_TAIL + L.WALL + 0.05, L.h_of(0, pt["u"])),
                                                    cq.Vector(0, 1, 0))) for pt in L.PORTS}
    for pn, pb in ports.items():
        v = common(pb, shell) + sum(common(pb, z) for z in zones.values())
        check(v < 0.05, f"port body + nut clear inside A: {pn}", f"{v:.3f} mm3", key="ports")
    pk = list(ports)
    pc = [f"{a_}/{b_}" for i, a_ in enumerate(pk) for b_ in pk[i + 1:] if common(ports[a_], ports[b_]) > 0.05]
    check(not pc, "port nuts clear of each other", "; ".join(pc) or "0 mm3", key="ports")
    for x, y in L.COVER_SCREWS:
        scr = to_d(cq.Solid.makeCylinder(1.5, 9.0, cq.Vector(x, y, L.D - 9.0)))
        ring = to_d(cq.Solid.makeCylinder(3.4, 6.0, cq.Vector(x, y, L.D - L.COVER_T - 6.0)).cut(cq.Solid.makeCylinder(2.1, 7, cq.Vector(x, y, L.D - 10))))
        inside = common(ring, shell) / ring.Volume()
        check(common(scr, shell) < 0.05 and inside > 0.85, f"cover screw ({x:.1f}, {y:.1f}) in a whole boss",
              f"boss {100 * inside:.0f} % solid round the insert", key="seal")
    # side packs
    brick = to_d(chamfered_box(*L.PACK_BRICK["x"], *L.PACK_BRICK["y"], L.h_of(0, L.PACK_BRICK["u"][1]), L.h_of(0, L.PACK_BRICK["u"][0]), 1.5))
    fuse = hbox(*L.PACK_FUSE["x"], *L.PACK_FUSE["y"], L.h_of(0, L.PACK_FUSE["u"][1]), L.h_of(0, L.PACK_FUSE["u"][0]))
    for n, z in (("brick", brick), ("inline 10 A fuse", fuse)):
        v = common(z, P["b_side_r"]) + common(z, P["b_side_r_lid"])
        check(v < 0.05, f"side pack: {n} inside the shell", f"{v:.3f} mm3", key="packs")
    check(common(brick, fuse) < 0.05, "side pack: fuse clear of the brick", "", key="packs")
    a_all = [shell, P["a_cover"], P["adapter"]]
    check(common(P["b_side_r"], P["b_side_l"]) < 1e-3, "b_side_r vs b_side_l", "0 mm3", key="packs")
    for side, (bn, ln) in (("right", ("b_side_r", "b_side_r_lid")), ("left", ("b_side_l", "b_side_l_lid"))):
        v = sum(common(p_, f_) for p_ in (P[bn], P[ln]) for f_ in a_all)
        check(v < 0.05, f"{side} pack seated: clear of A", f"{v:.3f} mm3", key="packs")
        check(dist(P[bn], shell) < 0.01, f"{side} pack: connector block bottoms on the pocket end face (the stop)", f"gap {dist(P[bn], shell):.3f} mm", key="packs")
    rear = hbox(-200, 200, L.Y_TAIL - 30, L.Y_TAIL - 0.01, -50, 200)
    vr = sum(common(P[n], rear) for n in ("a_shell", "b_side_r", "b_side_l", "b_side_r_lid", "b_side_l_lid"))
    check(vr < 0.01, "flat rear face: nothing behind A's tail plane (no flanges)", f"{vr:.3f} mm3 behind y {L.Y_TAIL}", key="packs")
    pk_r = [P["b_side_r"], P["b_side_r_lid"]]
    dcrop = dish.intersect(cq.Solid.makeBox(80, 200, 60, cq.Vector(66, -150, -40)))
    travel = L.PACK_FRONT - L.Y_TAIL + 5.0
    worst_d = worst_a = 0.0
    for dy in np.arange(2.0, travel + 0.1, 2.0):
        for p_ in pk_r:
            worst_d = max(worst_d, common(mv(p_, -dy), dcrop))
            worst_a = max(worst_a, sum(common(mv(p_, -dy), f_) for f_ in a_all))
    check(worst_d < 1e-3 and worst_a < 0.05, f"slide-on path, {travel:.0f} mm in 2 mm steps (dish and A)",
          f"worst overlap with the dish {worst_d:.4f} mm3, with A {worst_a:.3f} mm3", key="packs")
    top_gap = min(dist(mv(pk_r[1], -dy), dcrop) for dy in np.arange(0.0, travel, 10.0))
    check(top_gap >= 0.5, "pack top to the dish along the slide (10 mm steps)", f"least gap {top_gap:.2f} mm", key="packs")
    hold = {k: sum(common(mv(p_, dy, dx, dz), f_) for p_ in pk_r for f_ in a_all)
            for k, (dx, dy, dz) in {"+x (off A)": (0.5, 0, 0), "-x": (-0.5, 0, 0), "toward the dish": (0, 0, 0.5),
                                    "away from the dish": (0, 0, -0.5), "+y (forward)": (0, 0.5, 0)}.items()}
    check(all(v > 0.05 for v in hold.values()), "seated pack is held by A in every direction but back along the slide (thumbscrew)",
          "; ".join(f"{k} {v:.1f} mm3" for k, v in hold.items()), key="packs")
    ppa, ppb = to_d(M.pp_housing("a")), to_d(M.pp_housing("b"))
    va, vb, vx = common(ppa, shell), common(ppb, P["b_side_r"]), common(ppb, shell) + common(ppa, P["b_side_r"])
    check(va < 0.05 and vb < 0.05 and vx < 0.05, "Powerpole housings sit in their windows", f"A {va:.3f}, pack {vb:.3f}, crossed {vx:.3f} mm3", key="link")
    check(dist(ppa, shell) < 0.2 and dist(ppb, P["b_side_r"]) < 0.2, "housings bear on their back lips",
          f"A {dist(ppa, shell):.2f}, pack {dist(ppb, P['b_side_r']):.2f} mm", key="link")
    ba, bb_ = ppa.BoundingBox(), ppb.BoundingBox()
    off, eng = math.hypot(ba.center.x - bb_.center.x, ba.center.z - bb_.center.z), bb_.ymax - ba.ymin
    check(off < 0.3 and abs(eng - (L.PP_OVERLAP - L.PP["short"])) < 0.01, "Powerpole pair coaxial and engaged when home",
          f"axis offset {off:.2f} mm; engagement {eng:.1f} of {L.PP_OVERLAP:.1f} mm ({L.PP['short']} short of bottoming)", key="link")
    t = L.THUMB
    sf = L.CONN["s_face"]
    head = to_d(M.y_cyl(3.5, t["x"], t["n"], 0.5, 4.0))                             # ISO 4762 M4 head, 7 x 4, seated 0.5 under the face
    scr = to_d(M.y_cyl(2.0, t["x"], t["n"], t["cbore_depth"], t["length"]))
    ins = to_d(M.y_cyl(t["insert_r"] + 1.2, t["x"], t["n"], sf, t["insert_depth"]).cut(M.y_cyl(t["insert_r"] + 0.05, t["x"], t["n"], sf - 1, 10)))
    tip = t["cbore_depth"] + t["length"]
    vs = common(scr, shell) + common(scr, P["b_side_r"]) + common(head, P["b_side_r"]) + common(head, shell)
    check(vs < 0.05 and common(ins, shell) / ins.Volume() > 0.9 and sf + 2.0 <= tip <= sf + t["insert_depth"] + 0.5,
          f"pack screw M4 x {t['length']:.0f}: head flush in the rear face, shank clear along the block, tip in the insert",
          f"wall round the insert {100 * common(ins, shell) / ins.Volume():.0f} % solid (1.2 mm ring); {tip - sf:.1f} mm into the "
          f"{t['insert_depth']:.0f} mm insert bore", key="packs")
    # heat path
    pl, gp = L.PLATE, L.GAP_PAD
    w = pl["window"]
    win = (pl["x"][1] - pl["x"][0] - 2 * w) * (pl["y"][1] - pl["y"][0] - 2 * w)
    pad_in = pl["x"][0] <= gp["x"][0] and gp["x"][1] <= pl["x"][1] and pl["y"][0] <= gp["y"][0] and gp["y"][1] <= pl["y"][1]
    gap = L.PCB_BASE - pl["u"][1]
    squeeze = 1 - gap / gp["t"]
    check(pad_in and 0.10 <= squeeze <= 0.25 and common(hbox(pl["x"][0] + w + 1, pl["x"][1] - w - 1, pl["y"][0] + w + 1, pl["y"][1] - w - 1,
                                                                 L.D - 0.5, L.D + 0.5), P["a_cover"]) < 0.01,
          "heat path: board -> gap pad -> aluminium plate -> outside", f"pad {gp['x'][1] - gp['x'][0]:.0f} x {gp['y'][1] - gp['y'][0]:.0f} "
          f"inside the plate; board {gap:.1f} mm above the plate, {gp['t']} mm pad squeezed {100 * squeeze:.0f} % (THT tails 1.5 mm, pad 1 mm off their rows); {win:.0f} mm2 of plate open to the "
          "outside through the cover window", key="heat")

    # ======================= 2. printability =======================
    section("2. Printability (each printed part in its print orientation)")
    total_g = 0.0
    for n, (orient, unorient, how, sup) in PRINT.items():
        s = orient(P[n])
        b = s.BoundingBox()
        z0 = b.zmin
        bed = sum(f.Area() for f in s.Faces() if f.BoundingBox().zmax - z0 < 0.02)
        unsup = []
        n_sup = n_bridge = 0
        for f in s.Faces():
            fb = f.BoundingBox()
            if f.Area() < 0.3 or fb.zmax - z0 < 0.05 or -face_nz(f) <= math.sin(math.radians(50)):
                continue
            span = min(fb.xlen, fb.ylen)
            c = f.Center().toTuple()
            c_d = unorient(c) if unorient else c
            c_h = (c_d[0], c_d[1], -9.5 - c_d[2])
            if any(in_box(c_h, bx) for bx in sup):
                n_sup += 1
            elif span <= BRIDGE_MAX or f.Area() < 5.0:
                n_bridge += 1
            else:
                unsup.append(f"{span:.0f} mm at ({c_h[0]:.0f}, {c_h[1]:.0f}, h {c_h[2]:.0f})")
        g = P[n].Volume() * ASA
        total_g += g
        check(max(b.xlen, b.ylen) <= 256 and b.zlen <= 256 and bed >= 50 and not unsup,
              f"{n}: {how}", f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}; bed {bed:.0f} mm2; {n_bridge} short bridges (<= {BRIDGE_MAX:.0f} mm), "
              f"{n_sup} faces on declared supports ({SUPPORT_TEXT.get(n, 'none')})" + (f"; UNSUPPORTED: {'; '.join(unsup)}" if unsup else ""),
              key="print")
        ts, wedge, miss = thickness(P[n])
        allow = []
        if n == "a_cover":      # the cord groove's outer lip (inset 0.7, inherited from v42; two 0.35 lines)
            allow = [lambda p: -9.5 - p[2] > L.D - L.COVER_T - 0.1]
        if n == "a_shell":      # the cord tongue on the rim (1.0 x 0.6)
            allow = [lambda p: -9.5 - p[2] > L.D - L.COVER_T - 0.1]
        if n == "adapter":      # v41: 1.0 mm between the key channels and the latch-arm slots (verified dish interface)
            allow = [lambda p: abs(p[0]) < 32.0 and -60.0 < p[1] < -30.0]
        if n == "release_key":  # v41 key: the tines' wedge tips taper on purpose (they lift the latch arms 1.46 mm)
            allow = [lambda p: p[1] > -52.0]
        thin = [(tt, p) for tt, p in ts if tt < MIN_WALL - 0.02 and not any(a_(p) for a_ in allow)]
        thin_allowed = [tt for tt, p in ts if tt < MIN_WALL - 0.02 and any(a_(p) for a_ in allow)]
        tmin = min(tt for tt, _ in ts)
        where = "; ".join(f"{tt:.2f} at ({p[0]:.0f}, {p[1]:.0f}, h {-9.5 - p[2]:.0f})" for tt, p in sorted(thin, key=lambda q: q[0])[:4])
        check(not thin and miss < 0.01 * len(ts), f"{n}: wall thickness >= {MIN_WALL} mm",
              f"{len(ts)} points; min wall {tmin:.2f} mm; {len(thin)} below {MIN_WALL} outside the allowed spots; {wedge} points on acute edges (wedges, not walls)" + (f" ({where})" if where else "")
              + (f"; allowed thin spots {min(thin_allowed):.2f} mm ({ {'release_key': 'key tine wedge tips', 'adapter': 'v41 key channel to latch slot, 1.0 = 2-3 lines; first test print'}.get(n, 'cord seal lip/tongue, 2 lines, inherited') })" if thin_allowed else ""), key="print")
    out(f"| print mass | note | about {total_g:.0f} g of solid; at 4 walls / 15 % infill about {0.65 * total_g:.0f} g of ASA (one 1 kg spool) |")

    # ======================= 3. assembly =======================
    section("3. Assembly (every bought part can reach its place)")
    order = []

    def sweep(z, by, dv=(0.0, 0.0, -1.0), travel=None, step=2.0):
        """Overlap of z moved out along dv (dish frame; -z = away from the dish = out the open underside) with `by`."""
        if travel is None:
            travel = (z.BoundingBox().zmax - (-9.5 - L.D)) + 1.0
        ks = np.arange(step, travel + step, step)
        return sum(common(z.translate(cq.Vector(*(k * np.array(dv)))), s) for k in ks for s in by)

    def column(name, z, by=(shell,), label=None, key="assembly"):
        v = sweep(z, by)
        check(v < 0.05, label or f"{name}: drops in through the open underside", f"{v:.3f} mm3 of A met along the way (2 mm steps)", key=key)
        order.append(name)

    for zn in ("A brick", "Pi stack", "inline 15 A battery fuse", "sensor breakout (BME688 + SHTC3)"):
        column(zn, zones[zn])
    kit = [zones[n] for n in ("PCB + 14 mm parts", "PCB rear strip (15.5 mm)", "PCB tab (J101)", "B-bus fuse block (2 x 10 A)")] + [P["heat_plate"]]
    v = sum(sweep(z, (shell,)) for z in kit)
    check(v < 0.05, "cover kit (heat plate, PCB on spacers, B fuse block) goes on with the cover", f"{v:.3f} mm3 of A met along the way", key="assembly")
    column("well cover", P["well_cover"], label="well cover (Starlink DC + Ethernet glands) fits from inside A", key="starlink")
    out_a = sweep(ppa, (shell,), dv=(0.0, -1.0, 0.0), travel=L.PP_A["s"][1] + 15.0)
    check(out_a < 0.05, "A's Powerpole pair pushes into its sleeve from the pocket", f"{out_a:.3f} mm3", key="link")
    out_b = sweep(ppb, (P["b_side_r"],), dv=(0.0, 1.0, 0.0), travel=L.PP["l"] + 2.0)
    check(out_b < 0.05, "pack's Powerpole pair pushes into the block from its front", f"{out_b:.3f} mm3", key="link")
    v = sweep(brick, (P["b_side_r"],), dv=(0.0, 0.0, 1.0), travel=L.D - L.PACK_TOP_H)
    check(v < 0.05, "pack brick drops in through the pack's open top (lid screwed on after)", f"{v:.3f} mm3", key="packs")
    out("| fitting order | note | A: brick (VHB to the top floor), Pi stack on its posts, inline 15 A fuse, sensor breakout, "
        "ports and Powerpole sleeves (potted), well cover with its glands, then the cover kit (heat plate bonded, PCB on four "
        "3 mm spacers over the gap pad, B fuse block) and eight M3 screws (four of them through the kickstand brackets). Packs: fuse + Powerpole in the block (potted), brick, "
        "foam, lid on 4 x M3 x 8 countersunk screws (unscrew to reach the fuse) |")

    # kickstand back panel and stability, at every checked setting
    section("Kickstand and stability")
    k = L.STAND
    hpts = lambda s: np.array([(v.X, v.Y, -9.5 - v.Z) for v in s.Vertices()])  # noqa: E731
    rails = [P["stand_bar"]]
    fixed = [P[n] for n in ("a_shell", "a_cover", "adapter", "well_cover", "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid")]

    def stand_at(theta):
        """Panel and the two hinges (dish frame) at a setting, or folded (None)."""
        pl, hs = M.stand_state(theta)
        return to_d(pl), [to_d(h_) for h_ in hs]

    hw = k["hw"]
    heads = [to_d(cq.Solid.makeCylinder(2.85, 1.7, cq.Vector(sx * x, y, L.D + k["bar_t"]))) for sx in (1, -1) for x, y in k["bar_screws"]]
    hs0 = [to_d(h_) for h_ in M.stand_hinges(k["phi_folded"])]
    dh = min(dist(h_, hd) for h_ in hs0 for hd in heads)
    check(dh >= 0.5, "hinges on the bar, clear of the bar screw heads",
          f"least gap {dh:.2f} mm; hinges at x +-{hw['x'][0]:.0f}..{hw['x'][1]:.0f}; checked settings {', '.join(f'{t:.0f} deg (panel {p_ - 180:+.1f} deg from folded)' for t, p_ in k['phi'].items())}; "
          "the hinges hold any angle in between", key="prop")
    for t in list(k["phi"]) + [None]:
        label = f"{t:.0f} deg" if t is not None else "folded"
        pl, hs = stand_at(t)
        v = sum(common(pl, f_) for f_ in fixed + rails) + sum(common(h_, f_) for h_ in hs for f_ in fixed)
        dmin = min(dist(pl, f_) for f_ in fixed + rails)
        check(v < 0.05 and dmin > 0.3, f"panel {label}: clear of A, packs and the hinge bar", f"{v:.3f} mm3; least gap {dmin:.2f} mm", key="prop")
    for t in (None, L.PROP_TILT):
        pl, hs = stand_at(t)
        tb = sum(common(h_, pl) for h_ in hs)
        check(tb < 1.0, f"hinges: barrel and leaves clear of the panel ({'folded' if t is None else f'{t:.0f} deg'})", f"{tb:.2f} mm3", key="prop")

    def mass_list(packs, stand):
        to_h = lambda c: np.array([c.x, c.y, -9.5 - c.z])  # noqa: E731
        ml = [(L.MASS["dish"], to_h(dish.Center()))]
        for s_ in [P[n] for n in ("a_shell", "a_cover", "adapter", "well_cover")] + rails + stand:
            ml.append((s_.Volume() * ASA * 0.65, to_h(s_.Center())))
        ml.append((P["heat_plate"].Volume() * 2.7e-3, to_h(P["heat_plate"].Center())))
        b = L.A_BRICK
        ml.append((L.MASS["brick"], np.array([0.0, sum(b["y"]) / 2, sum(b["t"]) / 2])))
        ml.append((L.MASS["pi"], np.array([sum(L.PI["x"]) / 2, sum(L.PI["y"]) / 2, sum(L.PI["t"]) / 2])))
        ml.append((L.MASS["pcb"] + L.MASS["harness"], np.array([0.0, sum(L.PCB["y"]) / 2, L.D - 15.0])))
        if packs:
            pb = L.PACK_BRICK
            for sx in (1, -1):
                ml.append((L.MASS["brick"], np.array([sx * sum(pb["x"]) / 2, sum(pb["y"]) / 2, L.D - sum(pb["u"]) / 2])))
                for n in ("b_side_r", "b_side_r_lid"):
                    c = to_h(P[n].Center())
                    ml.append((P[n].Volume() * ASA * 0.65, np.array([sx * c[0], c[1], c[2]])))
        return ml

    others = [hpts(dish)] + [hpts(s_) for s_ in fixed + rails]
    port_out = {}                                     # what sticks out of each rear port in use (layout PORTS 'out')
    for pt in L.PORTS:
        s0, segs = 0.0, []
        for r_, ln in pt["out"]:
            segs.append(to_d(cq.Solid.makeCylinder(r_, ln, cq.Vector(pt["x"], L.Y_TAIL - s0 - ln, L.D - pt["u"]), cq.Vector(0, 1, 0))))
            s0 += ln
        port_out[pt["name"]] = segs
    vpo = sum(common(sg, f_) for sgs in port_out.values() for sg in sgs for f_ in fixed + rails)
    check(vpo < 0.05, "rear ports: plugs, glands and cable starts clear of A, packs and the kickstand",
          f"{vpo:.3f} mm3 (ports at u {L.PORT_U:.0f}; right-angle USB-C plug, swivel antenna)", key="ports")
    for t, phi in k["phi"].items():
        th = math.radians(t)
        pl, hs = stand_at(t)
        g0, g1 = -400.0, 300.0
        prof = [(g0, L.ground_h(g0, t)), (g1, L.ground_h(g1, t)), (g1, 600.0), (g0, 600.0)]
        ground = to_d(cq.Workplane("YZ", origin=(-300, 0, 0)).polyline(prof).close().extrude(600).val())
        below = max(float(np.max(p_[:, 2] - np.array([L.ground_h(y, t) for y in p_[:, 1]]))) for p_ in others + [hpts(h_) for h_ in hs])
        vin = common(pl, ground)
        dfoot = dist(pl, ground)
        vp = sum(common(sg, ground) for sgs in port_out.values() for sg in sgs)
        dp = min(dist(sg, ground) for sgs in port_out.values() for sg in sgs)
        worst = min(L.PORTS, key=lambda q: L.port_table_gap(q, t))
        check(vp < 0.05 and dp >= L.PORT_TABLE_GAP - 0.05, f"{t:.0f} deg: rear-port plugs and cables clear the table",
              f"{vp:.3f} mm3 into the table; least gap {dp:.1f} mm ({worst['name']}); cables fit up to {L.CABLE_MAX_TILT:.1f} deg", key="ports")
        vpp = sum(common(sg, pl) for sgs in port_out.values() for sg in sgs)
        check(vpp < 0.05, f"{t:.0f} deg: rear-port plugs clear of the kickstand panel", f"{vpp:.3f} mm3", key="ports")
        check(below < 0.05 and vin < 0.05 and dfoot < 0.1, f"{t:.0f} deg: rests on A's tail edge and the panel's tail edge, nothing else below the ground",
              f"deepest other point {below:.3f} mm; panel into the ground {vin:.3f} mm3, panel edge to the ground {dfoot:.3f} mm", key="prop")
        s_of = lambda y, h: (y - L.Y_TAIL) * math.cos(th) + (h - L.D) * math.sin(th)  # noqa: E731
        fy, fn = L.stand_pt(phi, k["reach"], k["v_mid"])
        s_foot = s_of(fy, L.D + fn)
        for packs in (True, False):
            ml = mass_list(packs, [pl])
            m = sum(w_ for w_, _ in ml)
            cg = sum(w_ * c for w_, c in ml) / m
            s_cg = s_of(cg[1], cg[2])
            margin = min(s_cg, s_foot - s_cg)
            check(margin > 20.0, f"{t:.0f} deg: stable {'with both packs' if packs else 'A alone'}",
                  f"{m / 1000:.2f} kg; centre of mass {s_cg:.0f} mm along the ground from the tail edge, panel edge at {s_foot:.0f}: "
                  f"margin {margin:.0f} mm ({'backward, over the tail edge' if s_cg < s_foot - s_cg else 'forward, over the panel edge'})", key="prop")
            # friction hinges: the panel edge's load about the hinge axis against 2 x rated torque
            if packs:
                up = (math.sin(th), -math.cos(th))
                N = m / 1000 * 9.81 * s_cg / s_foot
                py_, pn_ = k["hinge"]
                Mh = abs((fy - py_) * N * up[1] - (fn - pn_) * N * up[0]) / 1000
                check(2 * k["hw"]["torque"] / Mh >= 2.0, f"{t:.0f} deg: friction hinges hold the angle",
                      f"panel edge {N:.1f} N; {Mh:.2f} N m about the hinges against 2 x {k['hw']['torque']} N m rated: SF {2 * k['hw']['torque'] / Mh:.1f}", key="prop")
    g, tg = L.GROOVE, L.TONGUE
    squeeze = (1.5 - (g["depth"] - tg["h"])) / 1.5
    fill = math.pi * 1.5 ** 2 / 4 / (g["width"] * g["depth"] - (tg["outer"] - tg["inner"]) * tg["h"])
    check(0.15 <= squeeze <= 0.3 and fill <= 0.85, "A cover cord seal", f"1.5 cord: {100 * squeeze:.0f} % squeeze, {100 * fill:.0f} % fill", key="seal")
    env = cq.Compound.makeCompound([P[n] for n in P if not n.startswith("stand")] + [dish]).BoundingBox()
    out(f"| envelope | note | {env.xlen:.1f} wide x {env.ylen:.0f} long (dish 260 x 299; packs {L.X_OUT - 130:.1f} mm past each dish edge), "
        f"{env.zlen:.0f} mm from the dish face to the underside; about {sum(w_ for w_, _ in mass_list(True, [P["stand_panel"]])) / 1000:.1f} kg with both packs |")

    # ======================= 4. function =======================
    out()
    out("## 4. Function coverage")
    out()
    out("Each function the system has to deliver (CLAUDE.md 1, 8, 9; dome_a_board connections), and the checks above that "
        "show the prototype provides it. A function passes only if every check under it passes.")
    out()
    out("| Function | How P1 provides it | Checks | Result |")
    out("|---|---|---|---|")
    funcs = [
        ("Mount on the Starlink Mini, latch and release", "v41 adapter + grafted tip: slides under the flank lips, clicks into the divots, release key", "dish"),
        ("Hold every part without collision", "layout zones for brick, Pi, PCB, plug rooms, fuses, sensor, plate", "zones"),
        ("Compute (Pi 5 + NVMe + Witty Pi)", "stack hung from the top floor over the tail, plug room beside it; J501 harness to the PCB", "zones"),
        ("Power board (MPPT, Starlink 15 V, Pi power, monitor)", "94 x 66 board on the heat plate, all six plugs have room", "zones"),
        ("Board cooling", "gap pad to a 3 mm aluminium plate open to the outside (PCB project: about 5.3 W)", "heat"),
        ("Battery in A (97 Wh field / 84 Wh proto)", "one brick, fused 15 A inline, into J101", "assembly"),
        ("Extra batteries (2 slide-on packs)", "dovetail slide, held by A in all directions, block stop + flush M4 screw, fused 10 A each", "packs"),
        ("A-to-pack power link", "Anderson Powerpole PP15/45 pairs, coaxial, 7.5 mm engaged, 45 A contacts on a 10 A fuse", "link"),
        ("Solar in, camera WiFi, AudioMoth USB, power switch, breather", "five rear-face ports with nut room", "ports"),
        ("Starlink DC + Ethernet", "v41 well cover with M12 + M16 glands; J401 15 V output on the board's front edge", "starlink"),
        ("Environment sensing", "BME688 + SHTC3 breakout beside the vent, Qwiic from J504", "zones"),
        ("Weather sealing (prototype level)", "1.5 mm cord in the cover, insert bosses whole; Powerpole windows potted", "seal"),
        ("Stand-alone demo stand (kickstand)", "printed back panel on two friction hinges, any angle; checked at " + " / ".join(f"{t:.0f}" for t in L.KICK_TILTS) + " deg or folds; stable at each with and without packs", "prop"),
        ("Printable on a 256 mm FDM printer", "every part fits, overhangs bridged or on declared supports, walls >= 1.2 mm", "print"),
        ("Buildable", "every bought part reaches its place; fitting order", "assembly"),
    ]
    for f, how, k in funcs:
        r = results.get(k, [])
        ok = bool(r) and all(r)
        out(f"| {f} | {how} | {len(r)} ({k}) | {'pass' if ok else '**FAIL**'} |")
        if not ok:
            fails.append(f"function: {f}")
    out()
    out("**Not covered by CAD:** magnet-free Powerpole blind mating feel and the 0.15 mm window fit, dovetail slide feel, "
        "heat-set insert pull-out, water tightness, thermal at full sun (PCB project: fine for a room-temperature demo; field "
        "needs testing), real brick and Powerpole dimensions (vendor drawings), J302 NTC cable: its vertical GH plug "
        f"(7.3 mm mated, JST drawing via the PCB session) under the brick leaves {L.U_BRICK - L.PCB_BASE - 1.6 - 7.3:.1f} mm for the cable to turn sideways.")
    out()
    out(f"**{'All checks pass.' if not fails else 'FAILED: ' + ', '.join(fails)}**")
    REP.write_text("\n".join(lines) + "\n")
    print("wrote", REP)


if __name__ == "__main__":
    main()
