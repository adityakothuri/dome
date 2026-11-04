"""Audit of Dome v50 (hinged battery base + tilt frame + prop + B cassettes). CAD only.

Writes reports/audit_v50.md. Run after build_v50_cq.py.
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v50_cq as M   # noqa: E402
import layout_B_v11 as LB  # noqa: E402
import layout_v50 as L     # noqa: E402
from audit_B_v11 import face_nz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "reports" / "audit_v50.md"
lines, fails = [], []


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
    return abs(a.intersect(b).Volume())


def dist(a, b):
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    return BRepExtrema_DistShapeShape(a.wrapped, b.wrapped).Value()


def valid(s):
    from OCP.BRepCheck import BRepCheck_Analyzer
    return BRepCheck_Analyzer(s.wrapped).IsValid() and len(s.Solids()) == 1 and s.Volume() > 0


def main():
    st = ROOT / "step"
    imp = lambda n: cq.importers.importStep(str(st / n)).val()  # noqa: E731
    P = {n: imp(f"dome_v50_{n}.step") for n in ("tilt_frame", "base_tray", "base_lid", "cassette", "cassette_lid",
                                                "cam_handle", "cam_blade", "prop")}
    adapter, key = imp("dome_A_v41_adapter.step"), imp("dome_A_v41_release_key.step")
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    batt = M.BB.contents("hub")["battery"]

    out("# Audit: Dome v50 hinged battery base (CAD only)")
    out()
    out("Flat sealed base on the ground holds every battery and the electronics; the Starlink Mini latches onto a tilt "
        "frame hinged at its bottom edge; a prop clamped in a toothed rack sets 0..40 deg; three B cassettes slide into "
        "the base's left side. Connector, batteries, Pi stack and PCB are assumed sizes.")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    for n, s in list(P.items()) + [("adapter v41", adapter), ("release key v41", key)]:
        check(valid(s), f"one valid solid: {n}", f"{s.Volume():.0f} mm3")

    # ---- tilt sweep ----
    fixed = {"tray": P["base_tray"], "lid": P["base_lid"]}
    worst = []
    for th in range(0, 41, 5):
        yp = M.slider_y(th)
        moving = {"dish": M.d2g(dish, th), "adapter": M.d2g(adapter, th), "frame": M.d2g(P["tilt_frame"], th)}
        pr, _ = M.place_prop(P["prop"], th)
        v = {}
        for mn, ms in moving.items():
            for fn, fs in fixed.items():
                v[f"{mn}/{fn}"] = common(ms, fs)
        if pr is not None:
            v["prop/frame"] = common(pr, moving["frame"])
            v["prop/dish"] = common(pr, moving["dish"]) + common(pr, moving["adapter"])
            v["prop/tray"] = common(pr, P["base_tray"])
        bad = {k: round(x, 3) for k, x in v.items() if x > 1e-3}
        gap = min(dist(moving["frame"], P["base_lid"]), dist(moving["dish"], P["base_lid"]))
        worst.append((th, yp, bad, gap))
        ok = yp is not None and not bad
        check(ok, f"tilt {th:2d} deg", f"prop slider at dish y {yp:.1f}; " + (f"overlaps {bad}" if bad else "no interference")
              + f"; frame/dish to lid min gap {gap:.2f} mm")
    rk = L.RACK
    ys = [w[1] for w in worst if w[1] is not None]
    check(min(ys) >= rk["y0"] + 4 and max(ys) <= rk["y1"] - 4, "slider stays on the rack",
          f"y {min(ys):.1f}..{max(ys):.1f} inside rack {rk['y0']}..{rk['y1']} (4 mm margin)")
    scale = {th: M.slider_y(th) for th in L.TILT_SCALE}
    out("| rack scale | note | " + ", ".join(f"{t} deg at y {y:.1f}" for t, y in scale.items()) + " (engrave on the rack rail) |")

    # ---- folded ----
    f0 = M.d2g(dish, 0).BoundingBox()
    check(True, "folded envelope", f"{2 * L.BASE_X:.0f} x {L.BASE_Y1:.0f} base; dish top at Z {f0.zmax:.1f}, base bottom Z {-L.BASE_T:.0f}: "
          f"total {f0.zmax + L.BASE_T:.1f} mm; dish Y {f0.ymin:.1f}..{f0.ymax:.1f} vs base 0..{L.BASE_Y1:.0f}")

    # ---- interior ----
    for zn, z in L.ZONES.items():
        zb = M.box(*z["box"])
        v = common(zb, P["base_tray"]) + common(zb, P["base_lid"])
        check(v < 1e-3, f"zone {zn} clear of tray and lid", f"{v:.3f} mm3 ({z['status']})")
    names = list(L.ZONES)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = common(M.box(*L.ZONES[a]["box"]), M.box(*L.ZONES[b]["box"]))
            if v > 1e-3 and {a, b} != {"pcb", "wire_channel"}:
                check(False, f"zones {a} / {b}", f"{v:.1f} mm3")
    for i in range(3):
        parts = [M.cassette_to_g(s, i) for s in (P["cassette"], P["cassette_lid"], P["cam_handle"], P["cam_blade"], batt)]
        v = sum(common(p, P["base_tray"]) + common(p, P["base_lid"]) for p in parts)
        check(v < 1e-3, f"cassette B{i + 1} in its bay", f"{v:.4f} mm3 against tray and lid")
    # cam lock: blade turned up enters the lid groove; turned down it clears
    blade_up = M.cassette_to_g(P["cam_blade"], 0)
    blade_bb = blade_up.BoundingBox()
    check(blade_bb.zmax > -L.LID_T and common(blade_up, P["base_lid"]) < 1e-3, "cam lock engages the lid groove",
          f"blade top Z {blade_bb.zmax:.1f} (lid underside {-L.LID_T}), no interference")
    # connector: cassette plug face against the bay socket face
    win, rim, pocket = M.BB.conn_dims()
    plug_face_x = -L.BASE_X + L.CASSETTE["plate_t"] + LB.L + LB.PLUG_PROUD
    sock_face_x = L.X_INT[0] + LB.POCKET["depth"]
    check(abs(plug_face_x - sock_face_x) < 0.6, "cassette plug face meets the bay socket",
          f"plug face X {plug_face_x:.2f}, socket face X {sock_face_x:.2f} (cassette end clearance {L.CASSETTE['cl']} closes on push-in)")

    # ---- seal ----
    g, t = L.GROOVE, L.TONGUE
    tw = t["outer"] - t["inner"]
    squeeze = (1.5 - (g["depth"] - t["h"])) / 1.5
    fill = np.pi * 1.5 ** 2 / 4 / (g["width"] * g["depth"] - tw * t["h"])
    check(0.15 <= squeeze <= 0.3 and fill <= 0.85, "base lid cord seal", f"1.5 cord: {100 * squeeze:.0f} % squeeze, {100 * fill:.0f} % fill")

    # ---- stability ----
    out()
    out("## Stability (masses partly assumed)")
    out()
    rho = 1.01e-3  # g/mm3, MJF PA12 solid
    m = {"dish (Starlink Mini spec)": (1100.0, None), "4 bricks (assumed 700 g each)": (2800.0, None)}
    printed = sum(P[n].Volume() for n in ("base_tray", "base_lid")) + 3 * (P["cassette"].Volume() + P["cassette_lid"].Volume())
    m["printed base + cassettes"] = (printed * rho, None)
    m["frame + adapter + prop"] = ((P["tilt_frame"].Volume() + adapter.Volume() + P["prop"].Volume()) * rho, None)
    m["Pi stack, PCB, wiring (assumed)"] = (450.0, None)
    tot = sum(v for v, _ in m.values())
    out("| Item | Mass g |")
    out("|---|---|")
    for k, (v, _) in m.items():
        out(f"| {k} | {v:.0f} |")
    out(f"| total | {tot:.0f} |")
    out()
    out("| Tilt | CG height mm | Dish centre height mm | Tip angle (least) | Overturning wind (dish face-on, Cd 1.2) |")
    out("|---|---|---|---|---|")
    base_cg = np.array([0.0, L.BASE_Y1 / 2, -L.BASE_T / 2])
    m_base = tot - 1100.0 - m["frame + adapter + prop"][0]
    for th in (0, 20, 40):
        dc = M.d2g(dish, th).Center()
        fc = M.d2g(P["tilt_frame"], th).Center()
        mov = 1100.0 * np.array(dc.toTuple()) + m["frame + adapter + prop"][0] * np.array(fc.toTuple())
        cg = (m_base * base_cg + mov) / tot
        # edges of the footprint: X = +-BASE_X, Y = 0, BASE_Y1 (feet at the corners, 25 in)
        d_edge = min(L.BASE_X - abs(cg[0]), cg[1] - 0.0, L.BASE_Y1 - cg[1])
        h = cg[2] + L.BASE_T
        tip = math.degrees(math.atan2(d_edge, h))
        # wind on the dish, applied at the dish centre, overturning about the downwind rear edge
        area = 0.260 * 0.299 * max(math.sin(math.radians(90 - th)), 0.3)
        restoring = tot / 1000 * 9.81 * min(cg[1], L.BASE_Y1 - cg[1]) / 1000
        arm = (dc.z + L.BASE_T) / 1000
        v_crit = math.sqrt(restoring / arm / (0.5 * 1.2 * 1.2 * area))
        out(f"| {th} deg | {h:.0f} | {dc.z + L.BASE_T:.0f} | {tip:.0f} deg | {v_crit:.0f} m/s ({v_crit * 3.6:.0f} km/h) |")
    out()
    out("Tip angle is how far the whole unit can be tilted before it falls over. Overturning wind ignores ground friction "
        "limits and gusts; peg or strap the base in exposed sites.")

    # ---- PCB envelope against the PCB project's limits ----
    out()
    out("## PCB envelope (sent to the PCB project)")
    out()
    out("| Check | Result | Detail |")
    out("|---|---|---|")
    pb = L.ZONES["pcb"]["box"]
    w_, h_ = pb[1] - pb[0], pb[3] - pb[2]
    usable = w_ * h_ - 4 * 49
    check(usable >= 5700, "usable area >= 5,700 mm2 (target 6,200)", f"{w_:.1f} x {h_:.1f} = {w_ * h_:.0f} mm2, {usable:.0f} after 4 M3 keep-outs")
    check(min(w_, h_) >= 45, "smallest dimension >= 45", f"{min(w_, h_):.1f} mm")
    above = -L.LID_T - (pb[4] + 1.6)
    check(above >= 14, "height above the board top >= 14 everywhere", f"{above:.1f} mm to the lid underside (whole board)")
    check(w_ >= 50, "heat edge >= 50 mm against a wall", f"front edge {w_:.1f} mm at the front wall (shaded by the dish)")
    sto = L.PCB_STANDOFFS
    check(all(min(x - pb[0], pb[1] - x, y - pb[2], pb[3] - y) >= 4 for x, y in sto), ">= 4 M3 standoffs >= 4 mm from the edges",
          ", ".join(f"({x:.1f}, {y:.1f})" for x, y in sto))

    # ---- print ----
    out()
    out("## Print")
    out()
    out("| Part, orientation | Result | Detail |")
    out("|---|---|---|")
    flip = lambda s: s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)  # noqa: E731
    jobs = [("base tray", P["base_tray"], "MJF", None), ("base lid", P["base_lid"], "MJF", None),
            ("tilt frame (dish side down)", flip(P["tilt_frame"]), "FDM", None),
            ("cassette (floor down)", P["cassette"], "FDM", None), ("cassette lid (top down)", flip(P["cassette_lid"]), "FDM", None),
            ("prop (flat)", P["prop"].rotate(cq.Vector(), cq.Vector(0, 1, 0), 90), "FDM", None),
            ("cam handle", P["cam_handle"].rotate(cq.Vector(), cq.Vector(0, 1, 0), -90), "FDM", None),
            ("cam blade", P["cam_blade"].rotate(cq.Vector(), cq.Vector(0, 1, 0), 90), "FDM", None)]
    for n, s, proc, _ in jobs:
        b = s.BoundingBox()
        dims = sorted((b.xlen, b.ylen))
        if proc == "MJF":
            fit = dims[1] <= 380 and dims[0] <= 284 and b.zlen <= 380
            check(fit, f"{n}: MJF one piece", f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} in a 380 x 284 x 380 bed (FDM: split, see CLAUDE.md)")
            continue
        z0 = b.zmin
        bad = [f for f in s.Faces() if f.Area() > 0.3 and f.BoundingBox().zmax - z0 > 0.05 and -face_nz(f) > math.sin(math.radians(50))]
        spans = sorted((min(f.BoundingBox().xlen, f.BoundingBox().ylen) for f in bad), reverse=True)
        check(dims[1] <= 256, f"{n}: FDM", f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f}; {len(bad)} overhang faces, widest span "
              f"{spans[0] if spans else 0:.1f} mm")

    out()
    out(f"**{'All checks pass.' if not fails else 'FAILED: ' + ', '.join(fails)}**")
    REP.write_text("\n".join(lines) + "\n")
    print("wrote", REP)


if __name__ == "__main__":
    main()
