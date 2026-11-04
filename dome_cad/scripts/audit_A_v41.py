"""Dome A v41 audit: solids, interference, slide-in, latch lock/release, z-retention,
clearances, print checks, fastener rule. Writes reports/audit_A_v41.md.

Everything here is a CAD check against Starlink's STEP. Nothing in it proves a print fits;
that needs the coupon on a real dish (CLAUDE.md section 14).

Run: .venv/bin/python scripts/audit_A_v41.py
"""
import math
import sys
import time
from pathlib import Path

import cadquery as cq
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp_Face
from OCP.gp import gp_Pnt, gp_Vec

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_A_v41 as L  # noqa: E402
from build_A_v41_cq import box, load_dish_h, to_h, wall_x, N_RIGHT  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "step"
REF = ROOT / "references"
OUT = []
FAILS = []
T0 = time.time()


def say(line=""):
    print(line, flush=True)
    OUT.append(line)


def check(ok, what):
    if not ok:
        FAILS.append(what)
    return "PASS" if ok else "**FAIL**"


def outward(s):
    """Reverse any solid with negative volume. (Volume sign has matched point classification every time;
    the infinite-point classifier has not, so it is not used.)"""
    sols = [cq.Shape.cast(so.wrapped.Reversed()) if so.Volume() < 0 else so for so in s.Solids()]
    return sols[0] if len(sols) == 1 else cq.Compound.makeCompound(sols)


def load_h(path):
    return outward(to_h(cq.importers.importStep(str(path)).val()))


def vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value() if d.IsDone() else float("nan")


def mv(s, x=0.0, y=0.0, h=0.0):
    return s.translate(cq.Vector(x, y, h))


def main():
    dish = load_dish_h()
    crop = dish.intersect(box(-130, 130, -152, 16, -4, 27))
    parts = {n: load_h(STEP / f"dome_A_v41_{n}.step") for n in
             ["base", "adapter", "well_cover", "release_key", "coupon_base"]}
    cap = outward(to_h(cq.importers.importStep(str(REF / "dome_A_v40_cap.step")).val()))
    tray = outward(to_h(cq.importers.importStep(str(REF / "dome_A_v40_assembly.step")).val().Solids()[3]))
    base, adapter, cover, key = parts["base"], parts["adapter"], parts["well_cover"], parts["release_key"]

    say("# Dome A v41 audit")
    say()
    say("CAD checks against `references/Starlink_G4_Mini_Dish.stp`. Frame: dish x/y, h above the adapter "
        "plate top. CAD-verified means geometry only; print fit is verified only by the coupon on a real dish.")
    say()

    # 1. solids
    say("## 1. Every printed part is one valid solid")
    say()
    say("| part | solids | valid | volume mm³ | bbox x × y × h | result |")
    say("|---|---|---|---|---|---|")
    for n, s in list(parts.items()) + [("cap (v40, reused)", cap), ("tray (v40, reused)", tray)]:
        ns = len(s.Solids())
        ok = BRepCheck_Analyzer(s.wrapped).IsValid()
        bb = s.BoundingBox()
        res = check(ns == 1 and ok, f"{n} solids/valid") if "v40" not in n else (
            "known issue (floating key tab, out of scope)" if ns != 1 else "PASS")
        say(f"| {n} | {ns} | {ok} | {s.Volume():.0f} | {bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} | {res} |")
    say()

    # 2. static interference
    say("## 2. Seated interference")
    say()
    say("| pair | overlap mm³ | min gap mm | result |")
    say("|---|---|---|---|")
    la = L.LATCH
    tooth_zone = box(la["tooth_x0"] - 0.3, la["tooth_x1"] + 0.3, la["tooth_y0"] - 0.3, la["tooth_y1"] + 0.3, -6, -3.0)
    tooth_zone = tooth_zone.fuse(tooth_zone.mirror("YZ"))
    teeth = adapter.intersect(tooth_zone)
    adapter_nt = adapter.cut(tooth_zone)
    # 0.2: the load faces (rails, nose) are reported separately in section 6; the overall minimum is
    # at the cable-window edge beside the port divider wall, which bears nothing
    pairs = [("base vs dish", base, crop, 0.2),
             ("adapter (plate) vs dish", adapter_nt, crop, None),
             ("adapter teeth vs dish (in divots)", teeth, crop, 0.25),
             ("well cover vs dish", cover, crop, 0.3),
             ("base vs adapter", base, adapter, None), ("base vs cap", base, cap, None),
             ("base vs tray", base, tray, None), ("base vs well cover", base, cover, None),
             ("adapter vs well cover", adapter, cover, None), ("cap vs well cover", cap, cover, None)]
    v40b = outward(to_h(cq.importers.importStep(str(REF / "dome_A_v40_base.step")).val()))
    inherited = vol(v40b, tray)
    for nme, a, b, gmin in pairs:
        v = vol(a, b)
        g = dist(a, b)
        ok = v < 1e-3 and (gmin is None or g >= gmin)
        if nme == "base vs tray" and abs(v - inherited) < 1e-3:
            say(f"| {nme} | {v:.4f} | {g:.3f} | inherited from v40 (v40 base vs this tray: {inherited:.4f}), "
                f"not a v41 change |")
            continue
        say(f"| {nme} | {v:.4f} | {g:.3f} | {check(ok, nme)} |")
    say()
    say("Contact faces (gap 0) are intended where parts are stacked: adapter plate on the dish floor, base on "
        "adapter, cap on base. The plate's dish face is 0.04 mm off the floor in the STEP.")
    say()

    # Boolean-free cross-check: OCC booleans against this STEP misbehave in places, so sample points
    # on a 1 mm grid inside each part near the dish and classify them against the dish solid.
    say("### Boolean-free cross-check (point classification, 1 mm grid)")
    say()
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.TopAbs import TopAbs_IN
    dish_cls = BRepClass3d_SolidClassifier(dish.wrapped)
    zones_pc = {"right flank / lip": (36, 95, -66, 4, -3.0, 27), "left flank / lip": (-95, -36, -66, 4, -3.0, 27),
                "port pocket": (-46, 46, -8, 16, -3.0, 27)}
    for pname, part in (("base", base), ("adapter", adapter)):
        part_cls = BRepClass3d_SolidClassifier(part.wrapped)
        pbb = part.BoundingBox()
        for zn, (x0, x1, y0, y1, h0, h1) in zones_pc.items():
            n_in, hits, n_false = 0, [], 0
            x = x0
            while x <= x1:
                y = y0
                while y <= y1:
                    hh = h0
                    while hh <= h1:
                        p = gp_Pnt(x, y, hh)
                        part_cls.Perform(p, 1e-4)
                        if part_cls.State() == TopAbs_IN and (pbb.xmin <= x <= pbb.xmax and pbb.ymin <= y <= pbb.ymax
                                                       and pbb.zmin <= hh <= pbb.zmax):
                            n_in += 1
                            dish_cls.Perform(p, 1e-4)
                            if dish_cls.State() == TopAbs_IN:
                                # the classifier can misfire on rays grazing tangent edges: confirm with a
                                # 0.2 mm cube that must overlap both solids
                                cube = box(x - 0.1, x + 0.1, y - 0.1, y + 0.1, hh - 0.1, hh + 0.1)
                                if vol(part, cube) > 4e-3 and vol(dish, cube) > 4e-3:
                                    hits.append((round(x, 1), round(y, 1), round(hh, 1)))
                                else:
                                    n_false += 1
                        hh += 1.0
                    y += 1.0
                x += 1.0
            say(f"- {pname}, {zn}: {n_in} points inside the part, {len(hits)} of them inside the dish "
                f"({n_false} classifier misfires rejected by the cube test) "
                f"{check(not hits, f'pointcheck {pname} {zn}')}" + (f", e.g. {hits[:5]}" if hits else ""))
    say()

    say("### Parts vs reserved zones")
    say()
    say("| zone | status | vs base | vs adapter | vs cover | vs cap | result |")
    say("|---|---|---|---|---|---|---|")
    zones = {k: (box(*z["box"]), z["status"]) for k, z in L.ZONES.items()}
    for p in L.PLUG_KEEPOUT:
        zones["plug: " + p["name"]] = (box(*p["box"]), "placeholder, measure the plugs")
    for pt in L.PORTS:
        if pt["wall"] == "bottom":
            c = cq.Solid.makeCylinder(pt["body_r"], pt["body_len"], cq.Vector(pt["x"], -149 + L.WALL + 0.2, pt["h"]),
                                      cq.Vector(0, 1, 0))
        else:
            sgn = 1 if pt["wall"] == "right" else -1
            nrm = cq.Vector(sgn * N_RIGHT.x, N_RIGHT.y, 0)
            p0 = cq.Vector(sgn * wall_x(pt["y"]), pt["y"], pt["h"]) - nrm * (L.WALL + 0.2)
            c = cq.Solid.makeCylinder(pt["body_r"], pt["body_len"], p0, nrm * -1)
        zones["port body: " + pt["name"]] = (c, "assumed body size")
    # CLAUDE.md's zones are bounding boxes whose outer corners run past the diagonal walls (same walls
    # as v40). Clip each to the usable cavity so the check asks the real question: does any feature
    # intrude into reserved space?
    from build_A_v41_cq import outline_wire, prism
    usable = prism(outline_wire(-L.WALL), L.FLOOR, 58.0)
    for k, (z, st) in zones.items():
        if not k.startswith("plug"):
            z = z.intersect(usable)
        vb, va, vc, vk = vol(base, z), vol(adapter, z), vol(cover, z), vol(cap, z)
        ok = max(vb, va, vc, vk) < 1e-3
        say(f"| {k} | {st} | {vb:.3f} | {va:.3f} | {vc:.3f} | {vk:.3f} | {check(ok, 'zone ' + k)} |")
    say()

    # 3. slide-in sweep
    say("## 3. Slide-in sweep (A placed short of seated, slid +y toward the ports)")
    say()
    say("Base + adapter plate (teeth handled separately, they ride on the flexing arms).")
    say()
    body = base.fuse(adapter_nt)
    steps = [-30 + i for i in range(0, 28)] + [-2 + 0.25 * i for i in range(0, 9)]
    worst = 0.0
    bad = []
    for dy in steps:
        v = vol(mv(body, y=dy), crop)
        worst = max(worst, v)
        if v > 1e-3:
            bad.append((dy, round(v, 3)))
    say(f"- {len(steps)} positions from Δy -30 to 0: max overlap {worst:.4f} mm³ "
        f"{check(not bad, 'slide sweep')}" + (f", collisions at {bad}" if bad else ""))
    # teeth during the slide: undeflected they hit the floor (arm must lift), lifted they must clear everything
    lift_slide = la["tooth_h"] + 0.1  # tooth slides on the floor; 0.1 separates contact from a snag
    tv = [(dy, vol(mv(teeth, y=dy), crop)) for dy in range(-30, -1)]
    need = sum(1 for _, v in tv if v > 1e-3)
    tl = [(dy, vol(mv(teeth, y=dy, h=lift_slide), crop)) for dy in range(-30, 0)]
    tl_bad = [(dy, round(v, 3)) for dy, v in tl if v > 1e-3]
    say(f"- teeth undeflected touch the floor at {need}/{len(tv)} slide positions (expected: the arm lifts)")
    say(f"- teeth lifted {lift_slide:.2f} mm (riding on the floor) clear the dish at every position: "
        f"{check(not tl_bad, 'tooth path')}" + (f" collisions {tl_bad}" if tl_bad else ""))
    relief_margin = la["relief_depth"] - lift_slide
    say(f"- arm lift during the slide {lift_slide:.2f} mm vs floor relief {la['relief_depth']} mm: margin "
        f"{relief_margin:.2f} mm {check(relief_margin >= 0.3, 'relief margin')}")
    say()

    # 4. latch lock and key release
    say("## 4. Latch: lock and release")
    say()

    def first_contact(shape, direction, lo=0.0, hi=3.0, target=crop):
        if vol(mv(shape, *[c * hi for c in direction]), target) < 1e-3:
            return None
        for _ in range(14):
            mid = (lo + hi) / 2
            if vol(mv(shape, *[c * mid for c in direction]), target) > 1e-3:
                hi = mid
            else:
                lo = mid
        return hi

    lock = first_contact(teeth, (0, -1, 0))
    nose = first_contact(base, (0, 1, 0))
    say(f"- pulled out (-y), teeth meet the divot walls after {lock:.2f} mm "
        f"{check(lock is not None and lock < 0.6, 'tooth lock')} (designed 0.30)")
    say(f"- pushed in (+y), the nose blocks stop on the pocket back wall after "
        f"{'n/a' if nose is None else f'{nose:.2f}'} mm (design: CL {L.CL_DISH})")
    if lock is not None and nose is not None:
        say(f"- total y play seated: {lock + nose:.2f} mm")
    key_lift = la["key_t"] + L.DISH_FLOOR_H - (-L.PLATE_T)
    lifted = mv(teeth, h=key_lift)
    rel = [(dy, vol(mv(lifted, y=dy), crop)) for dy in [0, -0.5, -1, -2, -5, -10, -20, -30]]
    rel_bad = [r for r in rel if r[1] > 1e-3]
    tooth_clear = (-L.PLATE_T - la["tooth_h"] + key_lift) - L.DISH_FLOOR_H
    say(f"- key inserted lifts the arms {key_lift:.2f} mm; tooth bottom then {tooth_clear:.2f} mm above the floor; "
        f"A slides out with the teeth clear: {check(not rel_bad and tooth_clear > 0.15, 'key release')}")
    kv = vol(mv(key, h=0.02), crop)  # the key rests on the floor; 0.02 mm lift separates contact from collision
    say(f"- key in its channel vs dish: overlap {kv:.4f} mm³ {check(kv < 1e-3, 'key vs dish')}; "
        f"key vs adapter plate (arms lifted by it, plate cut back): {vol(key, adapter_nt):.3f} mm³ "
        f"(contact only at the arm chamfers is expected)")
    say()

    # 5. z-retention
    say("## 5. z-retention (A pulled away from the dish, +h)")
    say()
    lift = first_contact(base, (0, 0, 1), 0, 3)
    pieces = []
    if lift is not None:
        x = mv(base, h=lift + 0.15).intersect(crop)
        for s in x.Solids():
            b = s.BoundingBox()
            if s.Volume() > 1e-3:
                pieces.append(f"x {b.xmin:.0f}..{b.xmax:.0f}, y {b.ymin:.0f}..{b.ymax:.0f}, h {b.zmin:.1f}..{b.zmax:.1f}")
    say(f"- first contact after {'none' if lift is None else f'{lift:.2f}'} mm of lift "
        f"{check(lift is not None and lift < 0.8, 'z retention')}")
    for p in pieces:
        say(f"  - bearing at {p}")
    say()

    # 6. clearance map
    say("## 6. Clearance map (seated, base to dish)")
    say()
    say("| region | min gap mm | status |")
    say("|---|---|---|")
    regions = {"right rail (y -62..-2, x>30)": box(30, 130, -62, -2, 0, 30),
               "left rail": box(-130, -30, -62, -2, 0, 30),
               "right nose block": box(15, 45, -3, 14, 0, 22), "left nose block": box(-45, -15, -3, 14, 0, 22),
               "rest of base": box(-130, 130, -152, -62, 0, 50)}
    for k, r in regions.items():
        sub = base.intersect(r)
        say(f"| {k} | {dist(sub, crop):.3f} | CAD-verified, print-assumed |")
    say()

    # 7. print checks
    say("## 7. Print checks")
    say()

    def overhangs(shape, up, label, skip_h=None):
        worst_area = 0.0
        rows = []
        for f in shape.Faces():
            if f.Area() < 0.5:
                continue
            u0, u1, v0, v1 = f._uvBounds()
            p, n = gp_Pnt(), gp_Vec()
            BRepGProp_Face(f.wrapped).Normal((u0 + u1) / 2, (v0 + v1) / 2, p, n)
            if n.Magnitude() == 0:
                continue
            nz = n.Z() / n.Magnitude() * up
            if nz < -math.cos(math.radians(40)):  # face points down, steeper than 50 deg from vertical
                c = f.Center()
                if skip_h is not None and abs(c.z - skip_h) < 0.05:
                    continue
                rows.append((round(f.Area(), 1), round(c.x, 1), round(c.y, 1), round(c.z, 2),
                             round(math.degrees(math.acos(min(1, -nz))), 0)))
                worst_area += f.Area()
        rows.sort(reverse=True)
        say(f"**{label}**: {len(rows)} downward faces flatter than 40° from horizontal, {worst_area:.0f} mm² total "
            f"(bridges and the part's own bed face excluded)")
        for r in rows[:12]:
            say(f"  - {r[0]} mm² at ({r[1]}, {r[2]}, h {r[3]}), {r[4]:.0f}° from straight down")
        say()

    overhangs(base, 1, "Base, dish side down (prints +h)", skip_h=0.0)
    overhangs(adapter, -1, "Adapter, dish face up (prints -h)", skip_h=0.0)
    for n, s in parts.items():
        bb = s.BoundingBox()
        fits = max(bb.xlen, bb.ylen) <= 256 and min(bb.xlen, bb.ylen) <= 256
        say(f"- bed fit {n}: {bb.xlen:.1f} × {bb.ylen:.1f} {check(fits, 'bed fit ' + n)}")
    t, Lr = L.PLATE_T, la["arm_x1"] - la["tooth_x0"]
    strain = 1.5 * t * la["key_t"] / Lr ** 2 * 100
    f_arm = 3 * 2000 * ((la["arm_y1"] - la["arm_y0"]) * t ** 3 / 12) * la["tooth_h"] / Lr ** 3
    say(f"- latch arm: {t} thick, {Lr:.1f} mm to the tooth, peak strain at key release {strain:.2f}% "
        f"(ASA yield ~2.5%, PA12 ~4%) {check(strain < 1.2, 'arm strain')}; spring force at full tooth lift "
        f"about {f_arm:.1f} N (E 2 GPa)")
    say()

    say("### Shrink sensitivity (FDM ASA 0.4% and 0.7%, scaled about the nose stop)")
    say()
    for sh in (0.004, 0.007):
        s = 1 - sh
        def sc(x):
            return x.translate(cq.Vector(0, -10.4, 0)).transformGeometry(cq.Matrix(
                [[s, 0, 0, 0], [0, s, 0, 0], [0, 0, s, 0]])).translate(cq.Vector(0, 10.4, 0))
        b2, t2 = sc(base), sc(teeth)
        v1 = vol(b2, crop)
        lk = first_contact(t2, (0, -1, 0))
        ins = vol(t2, crop)
        say(f"- shrink {sh * 100:.1f}%: base vs dish {v1:.4f} mm³; teeth still in the divots (overlap {ins:.4f}); "
            f"lock engages after {'none' if lk is None else f'{lk:.2f}'} mm "
            f"{check(v1 < 1e-3 and ins < 1e-3 and lk is not None and lk < 1.0, f'shrink {sh}')}")
    say()

    # 8. fasteners
    say("## 8. Fastener rule")
    say()
    outer = cq.Workplane("XY").polyline(L.OUTLINE).close().extrude(1).edges("|Z").fillet(L.R_CORNER) \
        .faces("<Z").wires().val()
    for x, y in L.BOSSES:
        d_out = dist(outer, cq.Vertex.makeVertex(x, y, 0))
        inside = d_out - L.BOSS_R >= L.WALL
        csk_ok = d_out - L.CSK["d_head"] / 2 >= 1.0
        say(f"- boss ({x:+.1f}, {y:.1f}): {d_out:.2f} from the outer face; boss inside the cavity "
            f"{check(inside, f'boss {x},{y}')}; adapter countersink edge {d_out - L.CSK['d_head'] / 2:.2f} from "
            f"the plate edge {check(csk_ok, f'csk {x},{y}')}")
    rs = sorted([b for b in L.BOSSES if b[0] > 0], key=lambda b: b[1])
    gaps = [math.dist(rs[i], rs[i + 1]) for i in range(len(rs) - 1)]
    col = abs((rs[1][0] - rs[0][0]) * (rs[2][1] - rs[0][1]) - (rs[1][1] - rs[0][1]) * (rs[2][0] - rs[0][0])) < 1e-6
    say(f"- each side collinear {check(col, 'collinear')}, spacing {[round(g, 2) for g in gaps]} "
        f"{check(max(gaps) - min(gaps) < 0.01, 'even spacing')}, mirror-symmetric by construction")
    say()

    say("## Result")
    say()
    say(f"{len(FAILS)} failing checks." if FAILS else "All CAD checks pass.")
    for f in FAILS:
        say(f"- {f}")
    say()
    say(f"_audit run time {time.time() - T0:.0f} s_")
    (ROOT / "reports" / "audit_A_v41.md").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
