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


def dish_keepout(raise_d, grow):
    """Everything A must stay out of on the dish side, grown by `grow` in plan and raised by `raise_d`.
    grow 0 / raise 0 = the dish + gaps (A's outer skin); grow WALL / raise FLOOR = the cavity's limit."""
    hx, by = DM["half_x"] + DM["edge_gap"] + grow, DM["bottom_y"] - DM["edge_gap"] - grow
    rw = DM["recess_half_width"]
    m = DM["recess_side_gap"] + grow
    y_top = 60.0
    # 1. the adapter plate level over the whole dish footprint
    ko = box(-hx, hx, by, y_top, -60, LV["adapter_plate_top"] + raise_d)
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
    body = prism(plan(0), 0.0, TOP).cut(dish_keepout(0.0, 0.0)).clean()
    cav = prism(plan(WALL), FLOOR, LID_IN).cut(dish_keepout(FLOOR + 0.1, WALL)).clean()
    lid = prism(plan(0), LID_IN, TOP)
    base = body.cut(box(-400, 400, -400, 100, LID_IN, TOP + 1)).cut(cav).clean()
    # seal land: the wall top widens inward to carry the O-ring groove, on a 45 degree underside so it prints open side up
    S = L["seal"]
    inn = S["land_w"] - WALL
    land = prism(plan(WALL), LID_IN - S["rim_h"] - inn, LID_IN).intersect(cav)
    land = land.cut(prism(plan(S["land_w"]), LID_IN - S["rim_h"], LID_IN + 1))
    taper = cq.Workplane("XY").workplane(offset=LID_IN - S["rim_h"]).polyline(plan(S["land_w"])).close().extrude(-inn, taper=-45).val()
    land = land.cut(taper)
    base = base.fuse(land)
    # lid screw bosses, full height from the floor, merged with the land
    bosses = None
    for x, y in S["screws"]:
        c = cq.Solid.makeCylinder(S["boss_d"] / 2, 60, cq.Vector(x, y, -20)).intersect(cav)
        bosses = c if bosses is None else bosses.fuse(c)
    base = base.fuse(bosses).clean()
    g0 = S["groove_from_outer"]
    groove = prism(plan(g0), LID_IN - S["groove_depth"], LID_IN + 1).cut(prism(plan(g0 + S["groove_w"]), LID_IN - S["groove_depth"] - 1, LID_IN + 2))
    base = base.cut(groove)
    for x, y in S["screws"]:
        base = base.cut(cq.Solid.makeCylinder(S["insert_hole_d"] / 2, S["insert_depth"], cq.Vector(x, y, LID_IN - S["insert_depth"])))
        lid = lid.cut(cq.Solid.makeCylinder(S["lid_hole_d"] / 2, 10, cq.Vector(x, y, LID_IN - 1)))
    base = base.clean()
    cav = cav.cut(land).cut(bosses)

    for n, s in (("A_base", base), ("A_lid", lid), ("A_cavity", cav)):
        check(f"{n}: one valid solid", s.isValid() and len(s.Solids()) == 1, f"{len(s.Solids())} solid(s), {s.Volume()/1000:.0f} cm3")

    # parts inside the cavity
    bd = L["parts"]["board"]
    boxes = {k: (v["box"], v["d"]) for k, v in L["parts"].items() if "box" in v}
    boxes["board+parts"] = ([bd["x0"] - bd["w"], bd["x0"], bd["y0"], bd["y0"] + bd["l"]],
                            [bd["bottom_d"] - L["board_rules"]["bottom_part_max"], bd["top_d"] + L["board_rules"]["top_part_max"]])
    solids = {}
    for k, (b, d) in boxes.items():
        s = box(b[0], b[1], b[2], b[3], d[0], d[1])
        solids[k] = s
        out = s.Volume() - vol_common(s, cav)
        check(f"{k} inside the free cavity (clear of walls, seal land, bosses)", out < 0.5, f"{out:.1f} mm3 outside")
    names = list(solids)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = vol_common(solids[names[i]], solids[names[j]])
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

    bbx = body.BoundingBox()
    span, sc = 0.0, S["screws"]
    for i in range(len(sc)):
        span = max(span, ((sc[i][0] - sc[(i + 1) % len(sc)][0]) ** 2 + (sc[i][1] - sc[(i + 1) % len(sc)][1]) ** 2) ** 0.5)
    check("lid screws: longest span between neighbours <= 95 mm", span <= 95, f"{span:.0f} mm, {len(sc)} screws")
    sq = 1 - (S["groove_depth"]) / S["cord_d"]
    fill = 3.14159 * S["cord_d"] ** 2 / 4 / (S["groove_w"] * S["groove_depth"])
    check("O-ring squeeze 15 to 25 %, groove fill <= 85 %", 0.15 <= sq <= 0.25 and fill <= 0.85, f"squeeze {sq*100:.0f} %, fill {fill*100:.0f} %")
    check("A thickness <= 37.8", bbx.zmax - 0.0 <= 37.81, f"{bbx.zmax:.1f} behind the recess floor; {bbx.xlen:.1f} x {bbx.ylen:.1f} in plan")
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
