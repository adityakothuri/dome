"""Dome A v2 shell build (enclosure mega prompt phase 3), from v2/layout/layout.json.

Works in "d space": x, y as the dish frame, third axis d = mm behind the recess floor
(d = -6.46 - z). Parts are converted back to the dish frame for STEP export.

Iteration 3 scope: base tub + flat lid with the dish-side shape, checked against
Starlink's STEP. No ports, bosses, seal or fillets yet.

Run: .venv/bin/python v2/scripts/build_a.py
Writes v2/out/step/*.step, v2/state/build_a_checks.json
"""
import json
import sys
from pathlib import Path

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

V2 = Path(__file__).resolve().parent.parent
ROOT = V2.parent
L = json.loads((V2 / "layout" / "layout.json").read_text())
LV, DM, A = L["levels_d"], L["dish_model"], L["A"]
TOP = LV["lid_outer"]
LID_IN = TOP - LV["lid_t"]
WALL, FLOOR, GAP = LV["wall_t"], LV["floor_t"], LV["dish_gap"]
HANG = LV["hang_floor_outer"]
CHECKS = []


def check(name, ok, value=""):
    CHECKS.append(dict(name=name, ok=bool(ok), value=value))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{value}]" if value != "" else ""))


def prism(pts, d0, d1):
    return cq.Workplane("XY").polyline(pts).close().extrude(d1 - d0).translate((0, 0, d0)).val()


def box(x0, x1, y0, y1, d0, d1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, d1 - d0, cq.Vector(x0, y0, d0))


def plan(off=0.0):
    o, b = A["outline"], A["bay"]
    return [(o["x0"] + off, b["y1"] + off), (b["x1"] + off, b["y1"] + off), (b["x1"] + off, o["y0"] + off),
            (o["x1"] - off, o["y0"] + off), (o["x1"] - off, o["y1"] - off), (o["x0"] + off, o["y1"] - off)]


def plan_sketch(off):
    pts = plan(off)
    r = max(A["corner_r"] - off, 1.0)
    return cq.Sketch().polygon(pts + [pts[0]]).vertices().fillet(r)


def plan_solid(off, d0, d1):
    """A's plan outline, inset by `off`, with rounded corners, from d0 to d1."""
    return cq.Workplane("XY").placeSketch(plan_sketch(off)).extrude(d1 - d0).translate((0, 0, d0)).val()


def dish_keepout(raise_d, grow):
    """Everything A must stay out of on the dish side, grown by `grow` in plan and raised by `raise_d`.
    grow 0 / raise 0 = the dish + gaps (A's outer skin); grow WALL / raise FLOOR = the cavity's limit."""
    hx, by = DM["half_x"] + DM["edge_gap"] + grow, DM["bottom_y"] - DM["edge_gap"] - grow
    rw = DM["recess_half_width"]
    m = DM["recess_side_gap"] + grow
    y_top = 60.0
    # 1. the adapter plate level over the whole dish footprint
    ko = box(-hx, hx, by, y_top, -60, LV["adapter_plate_top"] + raise_d)
    # beside the dish (not below its bottom edge) the floor stays at the recess-floor level
    ko = ko.fuse(box(-400, 400, by, y_top, -60, 0.0 + raise_d))
    # 2. the flanks: under both planes, outside the recess wall line
    fo, fc = DM["flank_outer"], DM["flank_crown"]
    for s in (-1, 1):
        w = lambda y: rw["a"] + rw["b"] * y - m
        region = prism([(s * w(by), by), (s * hx, by), (s * hx, y_top), (s * w(y_top), y_top)], -60, 60)
        # outer plane: profile in x-d, extruded along y
        prof = [(s * 0.0, -60), (s * hx, -60), (s * hx, fo["d0"] + fo["per_x"] * hx + GAP + raise_d), (s * 0.0, fo["d0"] + GAP + raise_d)]
        outer = cq.Workplane("XZ").polyline(prof).close().extrude(-(y_top - by)).translate((0, by, 0)).val()
        # crown plane: profile in y-d, extruded along x
        profc = [(by, -60), (y_top, -60), (y_top, fc["d0"] + fc["per_y"] * y_top + GAP + raise_d), (by, fc["d0"] + fc["per_y"] * by + GAP + raise_d)]
        crown = cq.Workplane("YZ").polyline(profc).close().extrude(hx if s > 0 else -hx).val()
        ko = ko.fuse(region.intersect(outer).intersect(crown))
    return ko.clean()


def to_dish(s):
    return s.mirror("XY").translate(cq.Vector(0, 0, -6.46))


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def vol_common(a, b):
    v = 0.0
    for kw in ({}, {"tol": 1e-4}):
        try:
            v = max(v, a.intersect(b, **kw).Volume())
        except Exception:
            pass
    return v


def main():
    body = plan_solid(0, HANG, TOP).cut(dish_keepout(0.0, 0.0)).clean()
    cav = plan_solid(WALL, HANG + FLOOR, LID_IN).cut(dish_keepout(FLOOR + 0.1, WALL)).clean()
    lid = plan_solid(0, LID_IN, TOP)
    base = body.cut(box(-400, 400, -400, 100, LID_IN, TOP + 1)).cut(cav).clean()
    # seal land: the wall top widens inward to carry the O-ring groove, on a 45 degree underside so it prints open side up
    S = L["seal"]
    inn = S["land_w"] - WALL
    land = plan_solid(WALL, LID_IN - S["rim_h"] - inn, LID_IN).intersect(cav)
    land = land.cut(plan_solid(S["land_w"], LID_IN - S["rim_h"], LID_IN + 1))
    taper = cq.Workplane("XY").workplane(offset=LID_IN - S["rim_h"]).placeSketch(plan_sketch(S["land_w"])).extrude(-inn, taper=-45).val()
    land = land.cut(taper)
    base = base.fuse(land)
    # lid screw bosses, full height from the floor, merged with the land
    bosses = None
    for x, y in S["screws"]:
        c = cq.Solid.makeCylinder(S["boss_d"] / 2, 60, cq.Vector(x, y, -20)).intersect(cav)
        bosses = c if bosses is None else bosses.fuse(c)
    base = base.fuse(bosses).clean()
    g0 = S["groove_from_outer"]
    groove = plan_solid(g0, LID_IN - S["groove_depth"], LID_IN + 1).cut(plan_solid(g0 + S["groove_w"], LID_IN - S["groove_depth"] - 1, LID_IN + 2))
    base = base.cut(groove)
    for x, y in S["screws"]:
        base = base.cut(cq.Solid.makeCylinder(S["insert_hole_d"] / 2, S["insert_depth"], cq.Vector(x, y, LID_IN - S["insert_depth"])))
        lid = lid.cut(cq.Solid.makeCylinder(S["lid_hole_d"] / 2, 10, cq.Vector(x, y, LID_IN - 1)))
    # board bosses and rests, Pi posts: stand on the floor
    bd, br = L["parts"]["board"], L["board_rules"]
    posts, keep = [], []
    for b_ in br["bosses"] + br["rests"]:
        x, y = bd["x0"] - b_["xb"], bd["y0"] + b_["yb"]
        screw = b_["id"].startswith("H")
        r = 3.5 if screw else 2.0
        posts.append((cq.Solid.makeCylinder(r, 60, cq.Vector(x, y, -20)).intersect(cav).intersect(box(-400, 400, -400, 100, -20, bd["bottom_d"])),
                      (x, y, bd["bottom_d"], 2.0, 5.9) if screw else None))
        keep.append(cq.Solid.makeCylinder((br["boss"]["bottom_keepout_d"] if screw else 5.0) / 2, 60, cq.Vector(x, y, -20)))
    pp = L["parts"]["pi_stack"]["posts"]
    for x, y in pp["holes"]:
        posts.append((cq.Solid.makeCylinder(pp["post_d"] / 2, 60, cq.Vector(x, y, -20)).intersect(cav).intersect(box(-400, 400, -400, 100, -20, pp["top_d"])),
                      (x, y, pp["top_d"], pp["hole_d"] / 2, pp["hole_depth"])))
    for solid, hole in posts:
        base = base.fuse(solid)
    for solid, hole in posts:
        if hole:
            x, y, top, r, depth = hole
            base = base.cut(cq.Solid.makeCylinder(r, depth, cq.Vector(x, y, top - depth)))
        cav = cav.cut(solid)
    # adapter screws: blind inserts pressed in from underneath, in short bosses on the recess floor
    AD = L["adapter"]
    for x, y in AD["screws"]:
        c = cq.Solid.makeCylinder(AD["boss_d"] / 2, 60, cq.Vector(x, y, -20)).intersect(cav).intersect(box(-400, 400, -400, 100, -20, AD["boss_top_d"]))
        if c.Volume() > 1:
            base = base.fuse(c)
            cav = cav.cut(c)
    for x, y in AD["screws"]:
        base = base.cut(cq.Solid.makeCylinder(AD["hole_d"] / 2, AD["hole_depth"] + 1, cq.Vector(x, y, LV["adapter_plate_top"] - 1)))
    # ports: a hole through the wall, and the connector's body inside as a part (nut against the wall, then the body)
    port_bodies = {}
    for k, pt in L["ports"].items():
        if "nut_d" not in pt:
            continue
        at, dv = cq.Vector(*pt["at"]), cq.Vector(*pt["dir"])
        base = base.cut(cq.Solid.makeCylinder(pt["hole_d"] / 2, WALL + 2, at + dv * 1.0, dv * -1))
        inner = at - dv * (WALL + 0.05)
        port_bodies[k] = cq.Solid.makeCylinder(pt["nut_d"] / 2, pt["nut_t"], inner, dv * -1).fuse(
            cq.Solid.makeCylinder(pt["body_d"] / 2, pt["inside_len"], inner, dv * -1))
    base = base.clean()
    cav = cav.cut(land).cut(bosses)

    for n, s in (("A_base", base), ("A_lid", lid), ("A_cavity", cav)):
        check(f"{n}: one valid solid", s.isValid() and len(s.Solids()) == 1, f"{len(s.Solids())} solid(s), {s.Volume()/1000:.0f} cm3")

    # parts inside the cavity
    boxes = {k: (v["box"], v["d"]) for k, v in L["parts"].items() if "box" in v}
    boxes["board+parts"] = ([bd["x0"] - bd["w"], bd["x0"], bd["y0"], bd["y0"] + bd["l"]],
                            [bd["bottom_d"] - L["board_rules"]["bottom_part_max"], bd["top_d"] + L["board_rules"]["top_part_max"]])
    pe = L["board_rules"]["past_edges"]
    bx0, bx1, by0, by1 = boxes["board+parts"][0]
    boxes["board plugs, bottom edge"] = ([bx1 - pe["bottom_xb"][1], bx1 - pe["bottom_xb"][0], by0 - pe["bottom"], by0], [bd["top_d"], bd["top_d"] + 10.5])
    boxes["board plugs, top edge"] = ([bx1 - pe["top_xb"][1], bx1 - pe["top_xb"][0], by1, by1 + pe["top"] - 0.1], [bd["top_d"], bd["top_d"] + 10.5])
    solids = {}
    for k, (b, d) in boxes.items():
        s = box(b[0], b[1], b[2], b[3], d[0], d[1])
        if k == "board+parts":
            under = box(b[0], b[1], b[2], b[3], d[0], bd["bottom_d"])
            for c in keep:
                under = under.cut(c)
            s = box(b[0], b[1], b[2], b[3], bd["bottom_d"], d[1]).fuse(under)
        solids[k] = s
        out = s.Volume() - vol_common(s, cav)
        check(f"{k} inside the free cavity (clear of walls, seal land, bosses)", out < 0.5, f"{out:.1f} mm3 outside")
    for k, body_k in port_bodies.items():
        v = vol_common(body_k, base)
        check(f"port {k}: body clear of the shell inside", v < 0.05, f"{v:.2f} mm3")
        for n2, s2 in solids.items():
            v = vol_common(body_k, s2)
            if v > 0.01 or dist(body_k, s2) < 1.0:
                check(f"port {k} vs {n2}: 1 mm clear", False, f"{v:.1f} mm3, gap {dist(body_k, s2):.2f}")
    pk = list(port_bodies)
    worst = min((dist(port_bodies[pk[i]], port_bodies[pk[j]]), pk[i], pk[j]) for i in range(len(pk)) for j in range(i + 1, len(pk)))
    check("port bodies: at least 1 mm between any two", worst[0] >= 1.0, f"{worst[0]:.2f} mm ({worst[1]} / {worst[2]})")
    names = list(solids)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = vol_common(solids[names[i]], solids[names[j]])
            if names[i].startswith("board") and names[j].startswith("board"):
                continue
            check(f"{names[i]} vs {names[j]}: no overlap", v < 0.01, f"{v:.2f} mm3, gap {dist(solids[names[i]], solids[names[j]]):.2f}")

    # against Starlink's STEP (right half; the left side of A is checked mirrored, as in v41 / TEDx)
    if "--no-dish" not in sys.argv:
        d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_r = d.intersect(cq.Solid.makeBox(160, 320, 60, cq.Vector(0, -160, -40)))
        dish_d = dish_r.mirror("XY").translate(cq.Vector(0, 0, -6.46))
        half = box(0, 400, -400, 100, -100, 100)
        for side, part in (("+x side", body.intersect(half)), ("-x side (mirrored)", body.mirror("YZ").intersect(half))):
            v = vol_common(part, dish_d)
            g = dist(part, dish_d)
            check(f"A vs the dish STEP, {side}: no interference", v < 0.01, f"{v:.2f} mm3")
            check(f"A vs the dish STEP, {side}: gap 0.5 to 2.5 mm", 0.5 <= g <= 2.5, f"{g:.2f} mm")

    skin = min(p_[1][2] - p_[1][4] for p_ in posts if p_[1]) - HANG
    floor_skin = min((h[2] - h[4]) - (HANG if h[1] < DM["bottom_y"] else -99) for s_, h in posts if h and h[1] < DM["bottom_y"])
    check("Pi post insert holes leave >= 1.0 mm of floor", floor_skin >= 1.0, f"{floor_skin:.2f} mm")
    if "--no-dish" not in sys.argv:
        imp = lambda n: cq.importers.importStep(str(ROOT / "step" / n)).val().mirror("XY").translate(cq.Vector(0, 0, -6.46))
        plate = imp("dome_A_v41_adapter.step")
        v, g = vol_common(base, plate), dist(base, plate)
        check("A base sits on the v41 adapter plate: no overlap, gap <= 0.2", v < 0.01 and g <= 0.2, f"{v:.2f} mm3, gap {g:.2f}")
        tip = imp("dome_A_v41_base.step").intersect(box(-200, 200, -44.5, 60, -10, 27.1))
        v, g = vol_common(base, tip), dist(base, tip)
        check("A base clear of the v41 tip (rails, nose blocks, plug well)", v < 0.01 and g >= 0.3, f"{v:.2f} mm3, gap {g:.2f}")
        for x, y in AD["screws"]:
            col = cq.Solid.makeCylinder(1.7, 2.9, cq.Vector(x, y, 0.1))
            inside = vol_common(col, plate) / col.Volume()
            check(f"adapter screw ({x}, {y}) passes through solid plate", inside > 0.95, f"{inside*100:.0f} % of the screw's path is plate")
    bbx = body.BoundingBox()
    span, sc = 0.0, S["screws"]
    for i in range(len(sc)):
        span = max(span, ((sc[i][0] - sc[(i + 1) % len(sc)][0]) ** 2 + (sc[i][1] - sc[(i + 1) % len(sc)][1]) ** 2) ** 0.5)
    check("lid screws: longest span between neighbours <= 95 mm", span <= 95, f"{span:.0f} mm, {len(sc)} screws")
    sq = 1 - (S["groove_depth"]) / S["cord_d"]
    fill = 3.14159 * S["cord_d"] ** 2 / 4 / (S["groove_w"] * S["groove_depth"])
    check("O-ring squeeze 15 to 25 %, groove fill <= 85 %", 0.15 <= sq <= 0.25 and fill <= 0.85, f"squeeze {sq*100:.0f} %, fill {fill*100:.0f} %")
    check("A thickness <= 37.0 behind the recess floor", bbx.zmax <= 37.0 and True, f"{bbx.zmax:.1f} behind the recess floor; {bbx.xlen:.1f} x {bbx.ylen:.1f} in plan")
    vshell = base.Volume() + lid.Volume()
    print(f"shell volume {vshell/1000:.0f} cm3 -> {vshell/1000*1.07:.0f} g in ASA (solid walls)")

    out = V2 / "out" / "step"
    out.mkdir(parents=True, exist_ok=True)
    for n, s in (("A_base", base), ("A_lid", lid)):
        cq.exporters.export(cq.Workplane(obj=to_dish(s)), str(out / f"dome_v2_{n}.step"))
    (V2 / "state" / "build_a_checks.json").write_text(json.dumps(CHECKS, indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS)} checks, {len(fails)} failed")


if __name__ == "__main__":
    main()
