"""Dome A v41: Starlink adapter (slide-in, latched) and A base, rebuilt parametrically.

Everything is built in the "h frame" (x, y as the dish frame, z = h above the adapter plate
top) and mapped to the dish frame (z = -9.5 - h) only for export. Numbers come from
scripts/layout_A_v41.py; dish-side numbers from reports/dish_interface.json.

The dish clearances are not hand-sketched: the base and adapter are cut by copies of the
real Starlink STEP shifted by the clearance in every direction, so every face that meets the
dish follows it at CL. A second set of shifts adds a 45 deg relief above the flank lips so
the base prints dish side down without flat overhangs.

The cap, tray and v40 cap's loose key tab are reused unchanged from the v40 STEP.

Run: .venv/bin/python scripts/build_A_v41_cq.py
"""
import math
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_A_v41 as L  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "references"
STEP_OUT = ROOT / "step"
STL_OUT = ROOT / "stl"
V = "v41"
T0 = time.time()


def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)


# ---------- frame helpers ----------
def to_dish(s):
    return s.mirror("XY").translate(cq.Vector(0, 0, -9.5))


def to_h(s):
    return s.translate(cq.Vector(0, 0, 9.5)).mirror("XY")


def box(x0, x1, y0, y1, h0, h1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, h1 - h0, cq.Vector(x0, y0, h0))


def mirror_x(s):
    return s.mirror("YZ")


def both(s):
    return s.fuse(mirror_x(s))


def oriented(s):
    """OCC booleans on this STEP occasionally return an inside-out solid (negative volume)."""
    if s.Volume() < 0:
        log("  reversed an inside-out solid")
        return cq.Shape.cast(s.wrapped.Reversed())
    return s


def largest(shape, label):
    sols = sorted((oriented(s) for s in shape.Solids()), key=lambda s: -s.Volume())
    if len(sols) > 1:
        for s in sols[1:]:
            b = s.BoundingBox()
            log(f"  {label}: dropped a {s.Volume():.3f} mm3 piece at x {b.xmin:.1f}..{b.xmax:.1f}, "
                f"y {b.ymin:.1f}..{b.ymax:.1f}, h {b.zmin:.1f}..{b.zmax:.1f}")
    return sols[0]


# ---------- outline ----------
def outline_wire(offset=0.0):
    w = (cq.Workplane("XY").polyline(L.OUTLINE).close().extrude(1)
         .edges("|Z").fillet(L.R_CORNER).faces("<Z").wires().val())
    if offset:
        w = w.offset2D(offset, "arc")[0]
    return w


def prism(wire, h0, h1, inner=None):
    w = wire.translate(cq.Vector(0, 0, h0))
    inn = [i.translate(cq.Vector(0, 0, h0)) for i in (inner or [])]
    return cq.Solid.extrudeLinear(w, inn, cq.Vector(0, 0, h1 - h0))


def wall_x(y):
    """Outer face of the right diagonal wall at y (straight part)."""
    (x0, y0), (x1, y1) = L.OUTLINE[1], L.OUTLINE[2]
    return x0 + (y - y0) * (x1 - x0) / (y1 - y0)


N_RIGHT = cq.Vector(147.0, 76.5, 0).normalized()


# ---------- dish ----------
def crop_box(dish, x0, x1, y0, y1, h0, h1):
    """dish ∩ box, retrying with nudged bounds: OCC silently returns an empty result for some boxes."""
    for j in (0.0, 0.13, -0.17, 0.31):
        c = dish.intersect(box(x0 - j, x1 + j, y0 - j, y1 + j, h0 - j, h1 + j))
        if c.Volume() > 1.0:
            return c
    raise RuntimeError(f"dish crop failed for box {(x0, x1, y0, y1, h0, h1)}")


def interface_pieces(dish):
    """Dish pieces A can touch, as separate overlapping solids (each is cut separately, so the retry
    jitter in crop_box can never open a seam). Right side measured; left side is the mirror (the left
    half of Starlink's STEP fails OCC booleans; point classification of the real left pocket strip
    matches the mirror at all 65,941 points of a 0.5 mm grid). Port channel: true geometry."""
    right = {"flank": crop_box(dish, 36, 95, -66, -6, 5, 27),
             "flank_front": crop_box(dish, 46, 95, -10, 16, 5, 27),
             "pocket_strip": crop_box(dish, 34, 48, -10, 16, -4, 27)}
    pieces = [(f"R {k}", v) for k, v in right.items()] + [(f"L {k}", mirror_x(v)) for k, v in right.items()]
    pieces.append(("port channel", crop_box(dish, -36, 36, -8, 16, -4, 27)))
    for k, v in pieces:
        log(f"interface piece {k}: {v.Volume():.0f} mm3")
    return pieces, mirror_x(right["pocket_strip"])


def load_dish_h():
    d = cq.importers.importStep(str(REF / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
    return to_h(d)


def robust_cut(part, tool, shift):
    """part - tool moved by shift; retries fuzzy, then nudged 0.01 mm, when OCC returns a null shape."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.TopTools import TopTools_ListOfShape
    for fuzz, nudge in ((0.0, 0.0), (1e-4, 0.0), (1e-3, 0.0), (1e-4, 0.01), (1e-4, 0.03), (1e-4, 0.07)):
        t = tool.translate(cq.Vector(*shift) + cq.Vector(nudge, nudge, nudge))
        op = BRepAlgoAPI_Cut()
        a, b = TopTools_ListOfShape(), TopTools_ListOfShape()
        a.Append(part.wrapped)
        b.Append(t.wrapped)
        op.SetArguments(a)
        op.SetTools(b)
        if fuzz:
            op.SetFuzzyValue(fuzz)
        op.Build()
        if op.IsDone() and not op.Shape().IsNull():
            res = cq.Shape.cast(op.Shape())
            if res.Solids() and res.Volume() < 0:  # right shape, inside-out
                res = cq.Shape.cast(res.wrapped.Reversed())
            # OCC sometimes returns a valid but empty or gutted result. A dish clearance cut only
            # trims skin, so reject anything that loses more than 20% (the audit then verifies the
            # final parts with boolean-free point classification against the dish)
            lost = part.Volume() - res.Volume()
            if abs(lost) < 1e-3 and not res.Solids():  # tool missed; OCC returned a bare shell
                return part
            if res.Solids() and res.Volume() > 0 and -1.0 <= lost <= 0.2 * part.Volume():   # >= -1: OCC noise
                if fuzz or nudge:
                    log(f"    cut at shift {shift} needed fuzz {fuzz} nudge {nudge}")
                return res
            log(f"    cut at shift {shift} rejected (fuzz {fuzz} nudge {nudge}): lost {lost:.4f} mm3")
    raise RuntimeError(f"boolean cut failed at shift {shift}")


def shifts(cl, dirs3d=True):
    """Axis, edge-diagonal and corner-diagonal shifts. Axis shifts alone leave ~0 clearance at convex
    dish edges (the diagonal between two shifted copies is uncovered)."""
    cx, cy, cz = cl
    out = [(cx, 0, 0), (-cx, 0, 0), (0, cy, 0), (0, -cy, 0)]
    e = min(cl[:2] if not dirs3d else cl) / math.sqrt(2)
    out += [(sx * e, sy * e, 0) for sx in (1, -1) for sy in (1, -1)]
    if dirs3d:
        out += [(0, 0, cz), (0, 0, -cz)]
        out += [(sx * e, 0, sz * e) for sx in (1, -1) for sz in (1, -1)]
        out += [(0, sy * e, sz * e) for sy in (1, -1) for sz in (1, -1)]
        c = min(cl) / math.sqrt(3)
        out += [(sx * c, sy * c, sz * c) for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)]
    return out


def clearance_cut(part, pieces, cl, dirs3d=True, label=""):
    t0 = time.time()
    offs = shifts(cl, dirs3d)
    for name, piece in pieces:
        for o in offs:
            part = robust_cut(part, piece, o)
    log(f"  {label}: clearance cut, {len(pieces)} pieces x {len(offs)} shifts {cl}, {time.time() - t0:.0f} s")
    return part


# ---------- base ----------
def build_base(pieces, left_strip, dish_flanks):
    log("base: shell")
    outer = outline_wire()
    shell = prism(outer, 0, L.PART_H)
    cavity = prism(outline_wire(-L.WALL), L.FLOOR, L.PART_H + 1)
    base = shell.cut(cavity)

    # inner wall thickening behind the flank lips (lip cut would otherwise breach the wall)
    rb = L.RAIL_BAND
    ring = prism(outline_wire(-L.WALL + 0.01), rb["h0"], rb["h1"], inner=[outline_wire(-L.WALL - rb["extra"])])
    keep = both(box(rb["x_min"], 130, rb["y0"], rb["y1"] + 10, rb["h0"] - 1, rb["h1"] + 1))
    base = base.fuse(ring.intersect(keep))

    # cap bosses (full height, inserts top for the cap and bottom for the adapter)
    for x, y in L.BOSSES:
        base = base.fuse(cq.Solid.makeCylinder(L.BOSS_R, L.PART_H - L.FLOOR + 0.01,
                                               cq.Vector(x, y, L.FLOOR - 0.01)))

    # plug collar walls round the well
    w = L.WELL
    collar = box(w["x0"] - w["wall"], w["x1"] + w["wall"], w["y0"] - w["wall"], w["y1"] + 2.0, 0, w["h1"]) \
        .cut(box(w["x0"], w["x1"], w["y0"], w["y1"] + 3.0, -1, w["h1"] + 1))
    base = base.fuse(collar)

    # latch pad: thicker floor over each latch arm so the arm has room to lift
    p = L.LATCH["pad"]
    base = base.fuse(both(box(p["x0"], p["x1"], p["y0"], p["y1"], L.FLOOR - 0.01, p["h1"])))

    # nose blocks (cut to shape by the dish below)
    n = L.NOSE
    base = base.fuse(both(box(n["x0"], n["x1"], n["y0"], n["y1"], n["h0"], n["h1"])))
    base = largest(base.clean(), "base pre-cut")

    log("base: dish clearance cuts")
    base = clearance_cut(base, pieces, L.CL_DISH_AX, True, "base")
    for k in range(1, L.SHADOW_STEPS + 1):
        for side, crop in dish_flanks:
            t = time.time()
            base = robust_cut(base, crop, (side * (L.CL_DISH + k), 0, k))
            log(f"    relief k={k} side {side:+d} {time.time() - t:.0f} s")
    log("  base: 45 deg relief above the flank lips")
    base = largest(base, "base post-cut")

    log("base: openings")
    # well hole through the floor, cable window through the tip wall
    base = base.cut(box(w["x0"], w["x1"], w["y0"], w["y1"], -1, L.FLOOR + 0.01))
    cw = L.CABLE_WINDOW
    base = base.cut(box(cw["x0"], cw["x1"], -8, 1, cw["h0"] - 1, cw["h1"]))

    # latch relief pockets in the floor underside
    la = L.LATCH
    s = la["slot"]
    base = base.cut(both(box(la["arm_x0"] - s - 0.5, la["arm_x1"] + 0.6, la["arm_y0"] - s - 0.5,
                             la["arm_y1"] + s + 0.5, -1, la["relief_depth"])))

    # wall ports
    for pt in L.PORTS:
        if pt["wall"] == "bottom":
            c = cq.Solid.makeCylinder(pt["hole_r"], 12, cq.Vector(pt["x"], -149 - 6, pt["h"]), cq.Vector(0, 1, 0))
        else:
            sgn = 1 if pt["wall"] == "right" else -1
            nrm = cq.Vector(sgn * N_RIGHT.x, N_RIGHT.y, 0)
            p0 = cq.Vector(sgn * wall_x(pt["y"]), pt["y"], pt["h"]) - nrm * 6
            c = cq.Solid.makeCylinder(pt["hole_r"], 12, p0, nrm)
        base = base.cut(c)

    # O-ring groove in the wall top
    g = L.GROOVE
    groove = prism(outline_wire(-g["inset"]), L.PART_H - g["depth"], L.PART_H + 1,
                   inner=[outline_wire(-g["inset"] - g["width"])])
    base = base.cut(groove)

    # insert holes: top (cap screws) and bottom (adapter screws)
    for x, y in L.BOSSES:
        base = base.cut(cq.Solid.makeCylinder(L.INSERT_R, L.INSERT_DEPTH + 1,
                                              cq.Vector(x, y, L.PART_H - L.INSERT_DEPTH)))
        base = base.cut(cq.Solid.makeCylinder(L.INSERT_R, L.INSERT_DEPTH + 1, cq.Vector(x, y, -1)))
    return largest(base.clean(), "base final")


# ---------- adapter ----------
def latch_side():
    """Right-hand latch pieces in the h frame: (slot cutter, tooth, key chamfer cutter, key channel)."""
    la = L.LATCH
    s = la["slot"]
    pt = -L.PLATE_T
    slot = box(la["arm_x0"] - s, la["arm_x1"], la["arm_y0"] - s, la["arm_y1"] + s, pt - 1, 1) \
        .cut(box(la["arm_x0"], la["arm_x1"] + 1, la["arm_y0"], la["arm_y1"], pt - 2, 2))
    # tooth: square lock face at -y, lead chamfer on the +y top edge
    y0, y1, th, ld = la["tooth_y0"], la["tooth_y1"], la["tooth_h"], la["tooth_lead"]
    prof = (cq.Workplane("YZ", origin=(la["tooth_x0"], 0, 0))
            .polyline([(y0, pt + 0.01), (y0, pt - th), (y1 - ld, pt - th), (y1, pt - th + ld), (y1, pt + 0.01)])
            .close().extrude(la["tooth_x1"] - la["tooth_x0"]))
    tooth = prof.val()
    # 45 deg chamfer on the arm's -y dish-side edge where the key slides under it
    c = la["key_chamfer"]
    cham = (cq.Workplane("YZ", origin=(la["key_x0"] - 0.1, 0, 0))
            .polyline([(la["arm_y0"] - 0.01, pt - 0.01), (la["arm_y0"] + c, pt - 0.01), (la["arm_y0"] - 0.01, pt + c)])
            .close().extrude(la["key_x1"] - la["key_x0"] + 0.2)).val()
    channel = box(la["key_x0"], la["key_x1"], -151, la["arm_y0"] - s + 0.01, pt - 1, pt + la["key_depth"])
    return slot, tooth, cham, channel


def build_adapter(pieces, left_strip):
    log("adapter: plate")
    pt = L.PLATE_T
    plate = prism(outline_wire(), -pt, 0)
    n = L.NOSE
    plate = plate.fuse(both(box(n["x0"], n["x1"], n["y0"], n["y1"], -pt, 0)))
    w, cw = L.WELL, L.CABLE_WINDOW
    plate = plate.cut(box(w["x0"], w["x1"], w["y0"], w["y1"], -pt - 1, 1))
    plate = plate.cut(box(cw["x0"], cw["x1"], w["y1"] - 0.5, 20, -pt - 1, 1))
    plate = largest(plate.clean(), "adapter pre-cut")

    # features first: they are all clear of the dish pieces (y < -10), and booleans on a freshly
    # dish-cut solid have crashed OCC
    log("adapter: latch, key channel, screws")
    slot, tooth, cham, channel = latch_side()
    plate = plate.cut(both(slot)).cut(both(channel)).cut(both(cham))
    plate = plate.fuse(both(tooth))
    hc = L.CSK["d_head"] / 2
    for x, y in L.BOSSES:
        plate = plate.cut(cq.Solid.makeCylinder(L.CSK["d_hole"] / 2, pt + 2, cq.Vector(x, y, -pt - 1)))
        plate = plate.cut(cq.Solid.makeCone(hc + 0.01, 0, hc + 0.01, cq.Vector(x, y, -pt - 0.01), cq.Vector(0, 0, 1)))
    plate = largest(plate.clean(), "adapter features")
    plate = clearance_cut(plate, pieces, (L.CL_PLATE, L.CL_PLATE, 0), False, "adapter")
    return largest(plate, "adapter final")


def build_key():
    la = L.LATCH
    t = la["key_t"]
    tine_w = la["key_x1"] - la["key_x0"] - 0.6
    xc = (la["key_x0"] + la["key_x1"]) / 2
    tip_y = L.DIVOT_UP["y0"] - 0.5
    h0 = L.DISH_FLOOR_H
    tine = box(xc - tine_w / 2, xc + tine_w / 2, -151.0, tip_y, h0, h0 + t)
    wedge = (cq.Workplane("YZ", origin=(xc - tine_w / 2 - 0.1, 0, 0))
             .polyline([(tip_y + 0.01, h0 + t + 0.01), (tip_y - 3.0, h0 + t + 0.01), (tip_y + 0.01, h0 + 0.3)])
             .close().extrude(tine_w + 0.2)).val()
    tine = tine.cut(wedge)
    handle = box(-xc - 18, xc + 18, -168.0, -151.0, h0, h0 + 3.0)
    key = both(tine).fuse(handle)
    grip = cq.Solid.makeCylinder(5, 5, cq.Vector(0, -161.5, h0 - 1))
    return largest(key.cut(grip).clean(), "key")


# ---------- well cover ----------
def build_cover():
    w = L.WELL
    plate = box(w["x0"] - w["wall"], w["x1"] + w["wall"], w["y0"] - w["wall"], w["y1"] - 0.2,
                w["h1"], w["h1"] + L.COVER_T)
    lip = box(w["x0"] + 0.2, w["x1"] - 0.2, w["y0"] + 0.2, w["y1"] - 0.4, w["h1"] - 1.5, w["h1"]) \
        .cut(box(w["x0"] + 1.2, w["x1"] - 1.2, w["y0"] + 1.2, w["y1"] - 1.4, w["h1"] - 2, w["h1"]))
    cover = plate.fuse(lip)
    for g in L.GLANDS:
        cover = cover.cut(cq.Solid.makeCylinder(g["hole_r"], 10, cq.Vector(g["x"], g["y"], w["h1"] - 3)))
    return largest(cover.clean(), "cover")


def export(shape, name, stl=True, frame="h"):
    """Write STEP (and STL), then re-import it. The mirror into the dish frame can leave a solid whose
    stored orientation the STEP writer flips; if the re-import is inside-out, write the reversed solid."""
    d = oriented(to_dish(shape) if frame == "h" else shape)
    path = STEP_OUT / f"dome_A_{V}_{name}.step"
    from OCP.ShapeFix import ShapeFix_Shape

    def fixed(x):
        f = ShapeFix_Shape(x.wrapped)
        f.Perform()
        return cq.Shape.cast(f.Shape())

    rev = cq.Shape.cast(d.wrapped.Reversed())
    for attempt in (d, rev, fixed(d), fixed(rev)):
        cq.exporters.export(cq.Workplane().add(attempt), str(path))
        back = cq.importers.importStep(str(path)).val()
        if back.Volume() > 0 and len(back.Solids()) == 1:
            break
    else:
        raise RuntimeError(f"{name}: STEP re-import gives {len(back.Solids())} solids, volume {back.Volume():.1f}")
    if stl:
        cq.exporters.export(cq.Workplane().add(back), str(STL_OUT / f"dome_A_{V}_{name}.stl"),
                            tolerance=0.02, angularTolerance=0.1)
    log(f"exported {name} ({back.Volume():.0f} mm3, re-import checked)")
    return back


def main():
    STEP_OUT.mkdir(exist_ok=True)
    STL_OUT.mkdir(exist_ok=True)
    log("loading dish")
    dish = load_dish_h()
    pieces, left_strip = interface_pieces(dish)
    fr = crop_box(dish, 38, 95, -66, 4, 5, 27)
    flanks = [(1, fr), (-1, mirror_x(fr))]
    log(f"flank crops {flanks[0][1].Volume():.0f} / {flanks[1][1].Volume():.0f} mm3 (should match)")

    base = build_base(pieces, left_strip, flanks)
    halves = [base.intersect(box(0, 130, -160, 20, -5, 60)).Volume(), base.intersect(box(-130, 0, -160, 20, -5, 60)).Volume()]
    log(f"base halves right / left {halves[0]:.1f} / {halves[1]:.1f} mm3 (asymmetry {halves[0] - halves[1]:+.1f}; "
        f"the well and cable window are offset by design)")
    adapter = build_adapter(pieces, left_strip)
    cover = build_cover()
    key = build_key()

    out = {nme: export(s, nme) for s, nme in [(base, "base"), (adapter, "adapter"), (cover, "well_cover"),
                                                (key, "release_key")]}

    log("coupon")
    # cut from the re-imported, verified dish-frame parts (no second mirror): y > -64, h < 26
    cut = cq.Solid.makeBox(260, 84, 36, cq.Vector(-130, -64, -9.5 - 26))
    # Only the base is cut: the full adapter is a 3 mm plate and is printed whole for the trial fit (a cut
    # adapter coupon round-trips through STEP inside-out in every schema tried)
    export(largest(out["base"].intersect(cut), "coupon base"), "coupon_base", frame="dish")

    log("assembly")
    v40 = cq.importers.importStep(str(REF / "dome_A_v40_assembly.step")).val().Solids()
    cap = cq.importers.importStep(str(REF / "dome_A_v40_cap.step")).val()
    tray = v40[3]
    assy = cq.Assembly(name=f"dome_A_{V}")
    assy.add(cq.Workplane().add(out["adapter"]), name="adapter", color=cq.Color(0.15, 0.15, 0.15))
    assy.add(cq.Workplane().add(out["base"]), name="base", color=cq.Color(0.2, 0.2, 0.2))
    assy.add(cq.Workplane().add(cap), name="cap_v40", color=cq.Color(0.25, 0.25, 0.25))
    assy.add(cq.Workplane().add(tray), name="tray_v40", color=cq.Color(0.6, 0.6, 0.6))
    assy.add(cq.Workplane().add(out["well_cover"]), name="well_cover", color=cq.Color(0.3, 0.3, 0.3))
    assy.save(str(STEP_OUT / f"dome_A_{V}_assembly.step"))
    log("done")


if __name__ == "__main__":
    main()
