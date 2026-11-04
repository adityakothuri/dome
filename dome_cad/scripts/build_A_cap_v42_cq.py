"""Dome A cap v42 (B port rib removed, one lid plug for the hub pack) and the A v42 + B v11 system assembly.

The cap is rebuilt from its numbers (CLAUDE.md 6.1, v40 STEP measurements), not patched from the v40 STEP:
walls h 48..61, 2.5 lid, tongue 1.0..2.0 in from the outer face down to h 47.4, six screw columns with recessed
button-head seats, heat-spreader pocket. Prints lid down with no supports: the lid edge is a 45 deg chamfer and
everything standing on the lid top (plug rim, key tab) is on a separate plug carrier fitted from inside, its
columns standing up through windows in the lid at layout_B_v11.CAP["plug_xy"].

Built in the h frame of build_A_v41_cq (z = h) and mapped to the dish frame for export.
Run: .venv/bin/python scripts/build_A_cap_v42_cq.py   (after build_A_v41_cq.py and build_B_v11_cq.py)
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A  # noqa: E402
import build_B_v11_cq as BB  # noqa: E402
import layout_A_v41 as LA  # noqa: E402
import layout_B_v11 as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP_OUT = ROOT / "step"
STL_OUT = ROOT / "stl"
log = A.log
box = A.box


def carrier_dims():
    """(window, rim outline) as (along dish x, along dish y) pairs."""
    win, rim, _ = BB.conn_dims()                     # (along the pack = dish y, across = dish x)
    return (win[1], win[0]), (rim[1], rim[0])


def rrect(cx, cy, lx, ly, r, h0, h1):
    return (cq.Workplane("XY").workplane(offset=h0).center(cx, cy).rect(lx, ly).extrude(h1 - h0)
            .edges("|Z").fillet(r).val())


def build_cap():
    c = B.CAP
    h0, h1 = LA.PART_H, LA.H_LID
    under = h1 - c["lid_t"]
    log("cap: shell")
    outer = cq.Workplane().add(A.prism(A.outline_wire(), h0, h1)).faces(">Z").edges().chamfer(c["ch_lid"]).val()
    cap = outer.cut(A.prism(A.outline_wire(-LA.WALL), h0 - 1, under))
    t = c["tongue"]
    cap = cap.fuse(A.prism(A.outline_wire(-t["inner"]), h0 - t["h"], h0 + 0.01, inner=[A.outline_wire(-t["outer"])]))
    for x, y in LA.BOSSES:
        cap = cap.fuse(cq.Solid.makeCylinder(c["boss_d"] / 2, under - h0 + 0.01, cq.Vector(x, y, h0)))

    # plug carrier: window in the lid for its rim column, chamfered at the lid top (the bed face)
    px, py = c["plug_xy"]
    _, rim = carrier_dims()
    k = c["carrier"]
    log("cap: cuts")
    wx, wy = rim[0] + 2 * k["cl"], rim[1] + 2 * k["cl"]
    cap = cap.cut(box(px - wx / 2, px + wx / 2, py - wy / 2, py + wy / 2, under - 1, h1 + 1))
    cap = cap.cut(BB.funnel(wx, wy, k["ch"], "+z", (px, py, h1)))
    sp = c["spreader"]
    cap = cap.cut(box(sp["x0"], sp["x1"], sp["y0"], sp["y1"], under - 0.5, under + sp["depth"]))
    for x, y in LA.BOSSES:
        seat = h1 - c["cb_depth"]
        # screw hole stops c["sacrificial"] short of the seat: printed lid down, the seat floor bridges as a full disc
        cap = cap.cut(cq.Solid.makeCylinder(c["hole_d"] / 2, seat - c["sacrificial"] - (h0 - 2), cq.Vector(x, y, h0 - 2)))
        cap = cap.cut(cq.Solid.makeCylinder(c["cb_d"] / 2, c["cb_depth"] + 2, cq.Vector(x, y, seat)))
    return A.largest(cap.clean(), "cap")


def build_carrier():
    """Printed plug carrier, fitted from inside the cap (printed flange down): a 5 mm flange against the lid underside,
    the rim column up through the lid to 1 mm proud, and the plug window with a stop lip at its bottom that sets the
    body's depth (face 1.5 proud of the lid) and dams the epoxy. Flange bedded in MS polymer."""
    c = B.CAP
    k, lip = c["carrier"], B.STOP_LIP
    h1, under = LA.H_LID, LA.H_LID - c["lid_t"]
    px, py = c["plug_xy"]
    w, rim = carrier_dims()
    part = (cq.Workplane("XY").workplane(offset=k["h0"]).center((k["x0"] + k["x1"]) / 2, (k["y0"] + k["y1"]) / 2)
            .rect(k["x1"] - k["x0"], k["y1"] - k["y0"]).extrude(under - k["h0"]).edges("|Z").fillet(k["r"]).val())
    part = part.fuse(box(px - rim[0] / 2, px + rim[0] / 2, py - rim[1] / 2, py + rim[1] / 2, under - 0.01, h1 + B.RIM["proud"]))
    body_back = h1 + B.PLUG_PROUD - B.CONN["plug_depth"]
    part = part.cut(box(px - w[0] / 2, px + w[0] / 2, py - w[1] / 2, py + w[1] / 2, body_back, h1 + 5))
    part = part.cut(box(px - w[0] / 2 + lip["w"], px + w[0] / 2 - lip["w"], py - w[1] / 2 + lip["w"], py + w[1] / 2 - lip["w"],
                        k["h0"] - 1, body_back + 0.01))
    return A.largest(part.clean(), "carrier")


def plug_body_h():
    px, py = B.CAP["plug_xy"]
    a, b = B.CONN["face_a"], B.CONN["face_b"]
    top = LA.H_LID + B.PLUG_PROUD
    return box(px - b / 2, px + b / 2, py - a / 2, py + a / 2, top - B.CONN["plug_depth"], top)


def place(shape, cx):
    """Pack frame -> dish frame for a pack whose centre is at dish x = cx (180 deg turn about (1, -1, 0))."""
    return shape.rotate(cq.Vector(), cq.Vector(1, -1, 0), 180).translate(cq.Vector(cx, B.CY, B.LID_Z))


def export_dish(shape_h, name):
    d = A.oriented(A.to_dish(shape_h))
    path = STEP_OUT / f"dome_A_v42_{name}.step"
    for attempt in (d, cq.Shape.cast(d.wrapped.Reversed())):
        cq.exporters.export(cq.Workplane().add(attempt), str(path))
        back = cq.importers.importStep(str(path)).val()
        if back.Volume() > 0 and len(back.Solids()) == 1:
            break
    else:
        raise RuntimeError(f"{name} STEP re-import failed")
    cq.exporters.export(cq.Workplane().add(back), str(STL_OUT / f"dome_A_v42_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    log(f"exported {name} ({back.Volume():.0f} mm3, re-import checked)")
    return back


def main():
    cap_d = export_dish(build_cap(), "cap")
    carrier_d = export_dish(build_carrier(), "plug_carrier")

    log("system assembly")
    parts, inside = BB.build_parts()
    v41 = {n: cq.importers.importStep(str(STEP_OUT / f"dome_A_v41_{n}.step")).val() for n in ("adapter", "base", "well_cover")}
    tray = cq.importers.importStep(str(ROOT / "references" / "dome_A_v40_assembly.step")).val().Solids()[3]
    assy = cq.Assembly(name="dome_A_v42_B_v11")
    grey = lambda g: cq.Color(g, g, g)  # noqa: E731
    for n, s in v41.items():
        assy.add(cq.Workplane().add(s), name=f"A_{n}_v41", color=grey(0.18))
    assy.add(cq.Workplane().add(cap_d), name="A_cap_v42", color=grey(0.25))
    assy.add(cq.Workplane().add(tray), name="A_tray_v40", color=grey(0.6))
    assy.add(cq.Workplane().add(carrier_d), name="A_plug_carrier_v42", color=grey(0.3))
    assy.add(cq.Workplane().add(A.oriented(A.to_dish(plug_body_h()))), name="A_lid_plug", color=cq.Color(0.8, 0.6, 0.1))
    for pack, cx in B.PACKS.items():
        base = parts["hub_base"] if pack == "hub" else parts[f"{pack}_base"]
        assy.add(cq.Workplane().add(place(base, cx)), name=f"B_{pack}_base", color=grey(0.3))
        assy.add(cq.Workplane().add(place(parts[f"{pack}_lid"], cx)), name=f"B_{pack}_lid", color=grey(0.35))
        for n, s in inside[pack].items():
            col = cq.Color(0.2, 0.4, 0.8) if n == "battery" else cq.Color(0.8, 0.6, 0.1)
            assy.add(cq.Workplane().add(place(s, cx)), name=f"B_{pack}_{n}", color=col)
    assy.save(str(STEP_OUT / "dome_A_v42_B_v11_assembly.step"))
    log("done")


if __name__ == "__main__":
    main()
