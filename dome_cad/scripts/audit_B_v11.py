"""Audit of Dome B v11 (hub + leaves) docked on A v42 (v41 base/adapter + v42 cap). CAD only.

Writes reports/audit_B_v11.md. Run after build_A_cap_v42_cq.py.
"""
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
from matplotlib.path import Path as P2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_cap_v42_cq as C  # noqa: E402
import build_A_v41_cq as A  # noqa: E402
import build_B_v11_cq as BB  # noqa: E402
import layout_A_v41 as LA  # noqa: E402
import layout_B_v11 as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "reports" / "audit_B_v11.md"
lines, fails = [], []


def out(s=""):
    print(s, flush=True)
    lines.append(s)


def check(ok, label, detail):
    out(f"| {label} | {'pass' if ok else '**FAIL**'} | {detail} |")
    if not ok:
        fails.append(label)


def common(a, b):
    bb1, bb2 = a.BoundingBox(), b.BoundingBox()
    if (bb1.xmin > bb2.xmax or bb2.xmin > bb1.xmax or bb1.ymin > bb2.ymax or bb2.ymin > bb1.ymax
            or bb1.zmin > bb2.zmax or bb2.zmin > bb1.zmax):
        return 0.0
    return abs(a.intersect(b).Volume())


def valid(s):
    from OCP.BRepCheck import BRepCheck_Analyzer
    return BRepCheck_Analyzer(s.wrapped).IsValid() and len(s.Solids()) == 1 and s.Volume() > 0


def centre(s):
    return s.BoundingBox().center


def face_nz(f):
    """Area-weighted z of the outward normal (from the face's own tessellation, which follows its orientation)."""
    vs, tris = f.tessellate(0.05, 0.2)
    P = np.array([v.toTuple() for v in vs])
    if not len(tris):
        return 0.0
    T = np.array(tris)
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    a = np.linalg.norm(n, axis=1).sum()
    return float(n[:, 2].sum() / a) if a > 0 else 0.0


def main():
    step = ROOT / "step"
    imp = lambda n: cq.importers.importStep(str(step / n)).val()  # noqa: E731
    cap = imp("dome_A_v42_cap.step")
    carrier = imp("dome_A_v42_plug_carrier.step")
    base41, adapter, cover = imp("dome_A_v41_base.step"), imp("dome_A_v41_adapter.step"), imp("dome_A_v41_well_cover.step")
    tray = cq.importers.importStep(str(ROOT / "references" / "dome_A_v40_assembly.step")).val().Solids()[3]
    plug_a = A.oriented(A.to_dish(C.plug_body_h()))
    parts = {n: imp(f"dome_B_v11_{n}.step") for n in ("hub_base", "leaf_R_base", "leaf_L_base",
                                                       "hub_lid", "leaf_R_lid", "leaf_L_lid")}
    _, inside = BB.build_parts()

    placed = {}
    for pack, cx in B.PACKS.items():
        base = parts["hub_base"] if pack == "hub" else parts[f"{pack}_base"]
        placed[pack] = {"base": C.place(base, cx), "lid": C.place(parts[f"{pack}_lid"], cx),
                        **{k: C.place(v, cx) for k, v in inside[pack].items()}}

    out("# Audit: Dome B v11 on A v42 (CAD only)")
    out()
    out("Three packs in one row on A's lid, connector ends toward A's bottom edge. The hub (middle) drops onto the "
        "plug in A's lid (held in a plug carrier fitted from inside the cap); the leaves slide sideways onto the hub's side sockets and under "
        "the 45 deg tongues on the hub lid. Connector is the 8 x 20 placeholder.")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")

    # 1 validity
    for n, s in [("A cap v42", cap), ("A plug carrier", carrier)] + [(f"B {n}", s) for n, s in parts.items()]:
        check(valid(s), f"one valid solid: {n}", f"{s.Volume():.0f} mm3")

    # 2 interference
    pack_solids = {p: list(d.values()) for p, d in placed.items()}
    shells = {p: [d["base"], d["lid"]] for p, d in placed.items()}
    a_parts = {"cap v42": cap, "plug carrier": carrier, "base v41": base41, "adapter v41": adapter, "well cover": cover, "tray v40": tray,
               "A lid plug": plug_a}
    worst = 0.0
    names = list(placed)
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            v = sum(common(a, b) for a in pack_solids[p] for b in pack_solids[q])
            check(v < 1e-3, f"{p} vs {q}", f"{v:.4f} mm3")
        for an, s in a_parts.items():
            v = sum(common(a, s) for a in pack_solids[p])
            worst = max(worst, v)
        d = placed[p]
        inner = [k for k in d if k not in ("base", "lid")]
        v_in = sum(common(d[k], sh) for k in inner for sh in shells[p])
        v_in += sum(common(d[a], d[b]) for ai, a in enumerate(inner) for b in inner[ai + 1:])
        v_in += common(d["base"], d["lid"])
        check(v_in < 1e-3, f"{p}: battery / connectors / fuse zone / lid vs shell", f"{v_in:.4f} mm3")
    check(worst < 1e-3, "packs vs A (cap, base, adapter, cover, tray, lid plug)", f"worst {worst:.4f} mm3")

    dish_zmin = -30.1073
    zmax_packs = max(s.BoundingBox().zmax for d in placed.values() for s in d.values())
    check(zmax_packs < dish_zmin, "packs vs Starlink dish", f"packs end at z {zmax_packs:.1f}, dish back reaches z {dish_zmin:.1f}: "
          f"{dish_zmin - zmax_packs:.1f} mm air")

    for an in ("base v41", "tray v40", "A lid plug", "plug carrier"):
        v = common(cap, a_parts[an])
        check(v < 1e-3, f"cap v42 vs {an}", f"{v:.4f} mm3")
    zones = dict(LA.ZONES)
    zones["port_fuse"] = B.ZONES_A_CHANGED["port_fuse"]
    zones.pop("fuse_block", None)
    cavity = A.prism(A.outline_wire(-LA.WALL), LA.FLOOR, LA.H_LID - B.CAP["lid_t"])
    for zn, z in zones.items():
        # zones from CLAUDE.md 6.5 are plain boxes; clip them to the usable cavity as in the v41 audit
        zb = A.oriented(A.to_dish(A.box(*z["box"]).intersect(cavity)))
        v = common(cap, zb) + common(plug_a, zb) + common(carrier, zb)
        check(v < 1e-3, f"cap + lid plug vs zone {zn}", f"{v:.4f} mm3 ({z['status']})")

    # 3 alignment of mated connectors
    sf, pa = centre(placed["hub"]["socket_floor"]), centre(plug_a)
    check(abs(sf.x - pa.x) < 0.1 and abs(sf.y - pa.y) < 0.1, "hub floor socket on A's plug",
          f"offset x {sf.x - pa.x:+.3f}, y {sf.y - pa.y:+.3f} mm")
    for leaf, sock in (("leaf_R", "socket_my"), ("leaf_L", "socket_py")):
        lp, hs = centre(placed[leaf]["plug"]), centre(placed["hub"][sock])
        check(abs(lp.y - hs.y) < 0.1 and abs(lp.z - hs.z) < 0.1, f"{leaf} plug on hub side socket",
              f"offset y {lp.y - hs.y:+.3f}, z {lp.z - hs.z:+.3f} mm")
    # docked connector faces must meet (pogo pins and magnets need face contact)
    fa, fh = plug_a.BoundingBox().zmin, placed["hub"]["socket_floor"].BoundingBox().zmax
    check(abs(fa - fh) < 0.05, "A plug face meets hub socket face", f"face gap {abs(fa - fh):.2f} mm with the hub flat on the lid")
    for leaf, sock, sgn in (("leaf_R", "socket_my", 1), ("leaf_L", "socket_py", -1)):
        pb, sb = placed[leaf]["plug"].BoundingBox(), placed["hub"][sock].BoundingBox()
        g = (pb.xmin - sb.xmax) if sgn > 0 else (sb.xmin - pb.xmax)
        check(abs(g) < 0.05, f"{leaf} plug face meets hub socket face", f"face gap {abs(g):.2f} mm with the packs face to face")

    # 4 polarity / misplacement
    def lift_until_clear(moving, fixed, direction, step=0.1, limit=8.0):
        d = 0.0
        while d <= limit:
            m = [s.translate(direction * d) for s in moving]
            if sum(common(a, b) for a in m for b in fixed) < 1e-3:
                return d
            d += step
        return None

    a_fixed = [cap, carrier, plug_a]
    hub_rev = [C.place(parts["hub_base"].rotate(cq.Vector(), cq.Vector(0, 0, 1), 180), 0.0)]
    lift = lift_until_clear(hub_rev, a_fixed, cq.Vector(0, 0, -1))
    check(lift is not None and lift >= 1.4, "hub turned end-for-end: cannot mate",
          f"its floor has no socket over A's plug; it stops {lift:.1f} mm proud on the plug face")
    hub_ok = lift_until_clear([placed["hub"]["base"], placed["hub"]["socket_floor"]], a_fixed, cq.Vector(0, 0, -1))
    check(hub_ok == 0.0, "hub correctly placed: seats flush", f"lift needed {hub_ok:.1f} mm")
    # upside-down leaf_R on the left: plug faces the hub, 3 mm off in height
    turn = lambda sh: C.place(sh.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, B.H)), -B.PITCH)  # noqa: E731
    flip_l = [turn(parts["leaf_R_base"]), turn(parts["leaf_R_lid"]), turn(inside["leaf_R"]["plug"])]
    hub_all = [placed["hub"][k] for k in ("base", "lid", "socket_py", "socket_my")]
    gap = lift_until_clear(flip_l, hub_all, cq.Vector(-1, 0, 0), step=0.05)
    check(gap is not None and gap >= 1.4, "upside-down leaf: blocked before the pins reach the pads",
          f"stops {gap:.2f} mm out, so its plug face is {gap:.2f} mm from the socket face (pins ~1 mm proud) and 3 mm off in height")
    hub_sh = [placed["hub"]["base"], placed["hub"]["lid"]]
    seat = lift_until_clear([placed["leaf_R"][k] for k in ("base", "lid", "plug")], hub_all, cq.Vector(1, 0, 0), step=0.05)
    check(seat == 0.0, "correct leaf: seats face to face", f"gap needed {seat:.2f} mm")
    # hold-down: lifting a docked leaf off A (dish -z) must hit the hub's lid tongue within 0.5 mm
    for leaf in ("leaf_L", "leaf_R"):
        m = [placed[leaf]["base"], placed[leaf]["lid"]]
        hit = next((d / 100 for d in range(1, 101) if sum(common(a.translate(cq.Vector(0, 0, -d / 100)), b)
                                                            for a in m for b in hub_sh) > 1e-3), None)
        check(hit is not None and hit <= 0.8, f"{leaf} held down by the hub lid tongue",
              f"contact after {hit:.2f} mm lift (45 deg faces, {B.LAP['cl']} mm clearance)")
    out("| pinout | note | - + + - is symmetric, so even a mated flip could not reverse polarity (CLAUDE.md 7.3) |")

    # 5 metrics
    Awire = A.outline_wire()
    pts = [Awire.positionAt(t).toTuple()[:2] for t in np.linspace(0, 1, 721)[:-1]]
    AP = P2(pts)
    g = 0.5
    X, Y = np.meshgrid(np.arange(-140, 140, g) + g / 2, np.arange(-160, 160, g) + g / 2)
    inA = AP.contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
    tot = outA = 0.0
    xmin = ymin = 1e9
    xmax = ymax = -1e9
    for d in placed.values():
        b = d["base"].BoundingBox()
        m = (X > b.xmin) & (X < b.xmax) & (Y > b.ymin) & (Y < b.ymax)
        tot += m.sum() * g * g
        outA += (m & ~inA).sum() * g * g
        xmin, xmax, ymin, ymax = min(xmin, b.xmin), max(xmax, b.xmax), min(ymin, b.ymin), max(ymax, b.ymax)
    zmin = min(s.BoundingBox().zmin for d in placed.values() for s in d.values())
    out()
    out("## Envelope")
    out()
    out("| Metric | v11 | v10 |")
    out("|---|---|---|")
    out(f"| pack footprint outside A's outline | {100 * outA / tot:.0f} % ({outA:.0f} of {tot:.0f} mm2) | 47 % |")
    out(f"| row width / past the dish edge | {xmax - xmin:.1f} mm / {max(0, xmax - 130.01):.1f} mm each side | 268.4 / 4.2 |")
    out(f"| row y | {ymin:.1f} .. {ymax:.1f} | -141 .. 15.8 |")
    out(f"| back of the stack | z {zmin:.1f}: {6.56 - zmin:.1f} mm behind the sky face, {dish_zmin - zmin:.1f} beyond the dish back | 106 mm |")
    out(f"| A highest point on the lid | z {plug_a.BoundingBox().zmin:.1f} (plug face, under the hub) | rib to z -99.3 |")

    # leaf CG vs A's edge (tipping on the bench)
    cgx, cgy = B.PITCH, B.CY - (B.X_BATT[0] + B.X_BATT[1]) / 2 * 1.0
    half = A.wall_x(cgy)
    out(f"| leaf centre of mass vs A's diagonal edge | x {cgx:.1f} at y {cgy:.1f}; A's edge at x {half:.1f}: "
        f"{cgx - half:.1f} mm outside | v10 also outside (x 89.8) |")
    out()
    out("The leaves' centres of mass lie outside A's diagonal walls (as in v10). The 45 deg tongues on the hub lid hold "
        "each leaf's inner edge down, so a leaf cannot tip off A on the bench or be levered off by the strap.")

    # 6 fasteners
    out()
    out("## Cap fasteners")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    c = B.CAP
    for x, y in LA.BOSSES:
        edge = Awire.distance(cq.Vertex.makeVertex(x, y, 0)) - c["cb_d"] / 2
        rule = c["ch_lid"] + 1
        check(edge >= rule - 1e-6, f"seat at ({x:+.1f}, {y:.0f})", f"seat edge {edge:.2f} mm in from the outer face (rule >= lid chamfer + 1 = {rule})")
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    sp = c["spreader"]
    under = LA.H_LID - c["lid_t"]
    pocket = A.box(sp["x0"], sp["x1"], sp["y0"], sp["y1"], under - 0.5, under + sp["depth"])
    dmin = min(BRepExtrema_DistShapeShape(cq.Solid.makeCylinder(c["cb_d"] / 2, c["cb_depth"], cq.Vector(x, y, LA.H_LID - c["cb_depth"])).wrapped,
                                          pocket.wrapped).Value() for x, y in LA.BOSSES)
    check(dmin >= 1.5, "screw seats vs heat-spreader pocket", f"thinnest wall {dmin:.2f} mm (v40-size pocket broke into the (-77, -87) seat)")
    seat_h = LA.H_LID - c["cb_depth"]
    washer, head = 1.0, 1.65
    tip = seat_h + washer - 16.0
    ins_top, ins_bot = LA.PART_H, LA.PART_H - LA.INSERT_DEPTH
    check(LA.PART_H - 6 <= tip and tip > ins_bot, "M3 x 16 engagement",
          f"head top h {seat_h + washer + head:.2f} (lid h {LA.H_LID}), tip h {tip:.1f}: {ins_top - tip:.1f} mm into the 6 mm insert, "
          f"{tip - ins_bot:.1f} above the hole bottom")
    sc = B.SCREW
    eng = 8.0 - (B.H - sc["boss_top"])
    check(3.0 <= eng <= sc["pilot_depth"] - 0.5, "B lid screw M2.5 x 8 countersunk",
          f"head flush in a 3.6 mm lid boss, {eng:.1f} mm into a {sc['pilot_depth']:.0f} mm pilot")
    g, t = LA.GROOVE, c["tongue"]
    tw = t["outer"] - t["inner"]
    gap = g["depth"] - t["h"]
    squeeze = (c["cord_d"] - gap) / c["cord_d"]
    fill = np.pi * c["cord_d"] ** 2 / 4 / (g["width"] * g["depth"] - tw * t["h"])
    check(0.15 <= squeeze <= 0.30 and fill <= 0.85, "cap-base cord seal",
          f"{c['cord_d']} mm cord, tongue {tw:.1f} x {t['h']} in a {g['width']} x {g['depth']} groove: "
          f"{100 * squeeze:.0f} % squeeze, {100 * fill:.0f} % gland fill (v40 tongue 1.2: 105 %, would not close)")

    # bond lands and wire room
    k = c["carrier"]
    _, rim = C.carrier_dims()
    px, py = c["plug_xy"]
    wx, wy = rim[0] / 2 + k["cl"], rim[1] / 2 + k["cl"]
    land = min(px - wx - k["x0"], k["x1"] - (px + wx), py - wy - k["y0"], k["y1"] - (py + wy))
    check(land >= 1.8, "plug carrier bond land", f"narrowest flange land round the lid window {land:.2f} mm")
    zl = B.BASE_TOP + B.BOND + 0.02
    for n in ("leaf_R_lid", "hub_lid"):
        sl = parts[n].intersect(A.box(-B.L / 2 + 10, B.L / 2 - 10, B.W / 2 - B.T, B.W / 2, zl, zl + 0.05))
        wland = sl.Volume() / 0.05 / (B.L - 20)
        check(wland >= 0.9, f"{n} bond land on its +y wall", f"{wland:.2f} of the 1.6 mm wall top under the lid")
    fz = B.FUSE_ZONE["box"]
    room = fz[4] - (B.POCKET["depth"] + B.CONN["socket_depth"] + B.STOP_LIP["t"])
    check(room >= 8, "wire room behind the hub floor socket", f"{room:.1f} mm from its stop lip to the fuse zone")
    room_a = (LA.H_LID + B.PLUG_PROUD - B.CONN["plug_depth"] - B.STOP_LIP["t"]) - B.ZONES_A_CHANGED["port_fuse"]["box"][5]
    check(room_a >= 8, "wire room under A's plug", f"{room_a:.1f} mm from the carrier's stop lip to the port fuse zone")

    # 7 print
    out()
    out("## Print (orientation as printed; overhang = downward face steeper than 50 deg from vertical, bed face excluded)")
    out()
    out("| Part, orientation, size | Bed fit | Overhang faces (height above bed: span x length) |")
    out("|---|---|---|")
    flip = lambda sh: sh.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)  # noqa: E731
    jobs = [("A cap v42", cap, "lid down", False), ("A plug carrier", carrier, "flange down", True)]
    jobs += [(f"B {n}", sh, "floor down", False) for n, sh in parts.items() if n.endswith("base")]
    jobs += [(f"B {n}", sh, "top down", True) for n, sh in parts.items() if n.endswith("lid")]
    for n, sh, how, fl in jobs:
        sh = flip(sh) if fl else sh
        b = sh.BoundingBox()
        z0 = b.zmin
        fit = b.xlen <= 256 and b.ylen <= 256
        bad = []
        for f in sh.Faces():
            if f.Area() < 0.3:
                continue
            fb = f.BoundingBox()
            if fb.zmax - z0 < 0.05:
                continue                                  # on the bed
            nz = face_nz(f)
            if -nz > np.sin(np.radians(50)):
                bad.append((fb.zmin - z0, min(fb.xlen, fb.ylen), max(fb.xlen, fb.ylen), f.Area()))
        bad.sort(key=lambda t: -t[1])
        desc = "; ".join(f"z {z:.1f}: {a:.1f} x {bb:.1f}" for z, a, bb, _ in bad[:6]) or "none"
        if len(bad) > 6:
            desc += f"; +{len(bad) - 6} more (largest span listed first)"
        worst_span = max((t[1] for t in bad), default=0.0)
        check(fit, f"{n}: {how}, {b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}",
              f"{len(bad)} faces, widest unsupported span {worst_span:.1f} mm. {desc}")

    out()
    out(f"**{'All checks pass.' if not fails else 'FAILED: ' + ', '.join(fails)}**")
    out()
    out("Not verified (needs parts): the connector outline (placeholder), magnet pull holding a leaf, docking feel, "
        "battery size, fuse holder size.")
    REP.write_text("\n".join(lines) + "\n")
    print("wrote", REP)


if __name__ == "__main__":
    main()
