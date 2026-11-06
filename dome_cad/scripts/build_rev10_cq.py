"""Dome P1 rev10: rebuild every part from rev10/layout.json (+ the unchanged rev9 table it inherits).

What changes from rev9 (all numbers from layout.json):
  a_cover      plate window widened for the 124 x 72 heat plate; M12 hole for the sensor vent at (21, -27)
  heat_plate   124 x 72 x 3 (was 100 x 72), no tapped holes (the boost sits on thermal tape)
  stand_bar    22 mm clearance hole round the sensor vent's cap
  sensor_box   NEW: sealed box round the sensor vent, bonded to the cover, BME688 on two posts from its roof
Rebuilt unchanged: a_shell, adapter, well_cover, side packs (+ lids), stand_panel.

Outputs step/rev10/dome_p1r10_<part>.step and stl/rev10/dome_p1r10_<part>.stl (assembly frame; print orientation is
done by export_print_set_rev10 in assemble_rev10.py).

Run: .venv/bin/python scripts/build_rev10_cq.py [part ...]     (about 6 min with the adapter)
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev10_layout as R      # noqa: E402  (patches layout_p1 first)
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402

V2 = M.M                      # build_v52_cq: owns export, STEP_OUT, V
ROOT = Path(__file__).resolve().parent.parent
STEP10, STL10 = ROOT / "step" / "rev10", ROOT / "stl" / "rev10"
log, box, largest = A.log, A.box, A.largest


def h_(u):
    return L.D - u


def export(shape_h, name, stl=True):
    """build_v52's export (one valid solid, re-import checked), into step/rev10 with the rev10 prefix."""
    keep = V2.STEP_OUT, V2.STL_OUT, V2.V
    V2.STEP_OUT, V2.STL_OUT, V2.V = STEP10, STL10, "p1r10"
    try:
        return V2.export(shape_h, name, stl=stl)
    finally:
        V2.STEP_OUT, V2.STL_OUT, V2.V = keep


def build_a_cover():
    c = M.build_a_cover()                         # window from the patched L.PLATE
    v = R.SENSOR_VENT
    c = c.cut(cq.Solid.makeCylinder(v["hole_r"], 10, cq.Vector(v["x"], v["y"], L.D - 6)))
    return largest(c.clean(), "rev10 cover")


def build_stand_bar():
    b = M.build_stand_bar()
    v = R.SENSOR_VENT
    b = b.cut(cq.Solid.makeCylinder(v["bar_hole_r"], 30, cq.Vector(v["x"], v["y"], L.D - 5)))
    return largest(b.clean(), "rev10 stand bar")


def build_sensor_box():
    """Open toward the cover (u 3), roof at u 23. Bonded to the cover by a 2.5 mm flange whose top is a 45 deg chamfer
    (prints roof down with no supports). Two posts hang from the roof; the BME688 is taped to their ends, sensor facing
    the vent. A 6 x 3 slot in the +x wall takes the Qwiic cable (sealed with butyl putty)."""
    sb = R.J["sensor_box"]
    x0, x1, y0, y1, _, u0, u1 = sb["outer"]
    w, fl = sb["wall"], sb.get("flange", 2.5)
    outer = box(x0, x1, y0, y1, h_(u1), h_(u0))
    inner = box(x0 + w, x1 - w, y0 + w, y1 - w, h_(u1 - w), h_(u0) + 1)
    # flange: 0.5 mm flat band at the rim, then a 45 deg chamfer back up to the wall (prints roof down, no supports)
    band = box(x0 - fl, x1 + fl, y0 - fl, y1 + fl, h_(u0 + 0.5), h_(u0))
    cone = (cq.Workplane("XY", origin=(0, 0, h_(u0 + 0.5))).rect(x1 - x0 + 2 * fl, y1 - y0 + 2 * fl)
            .workplane(offset=-fl).rect(x1 - x0, y1 - y0).loft().val().translate(cq.Vector((x0 + x1) / 2, (y0 + y1) / 2, 0)))
    s = outer.fuse(band).fuse(cone).cut(inner)
    bm = next(c for c in R.J["components"] if c["name"] == "BME688 sensor")
    bx0, bx1, by0, by1, _, bu0, bu1 = bm["zone"]
    for px in (bx0 + 3.5, bx1 - 3.5):
        s = s.fuse(cq.Solid.makeCylinder(2.5, (u1 - w) - bu1 + 0.01, cq.Vector(px, (by0 + by1) / 2, h_(u1 - w) - 0.005)))
    sl = sb["slot"]
    s = s.cut(box(x1 - w - 1, x1 + 1, sl["y"] - sl["w"] / 2, sl["y"] + sl["w"] / 2, h_(sl["u"] + sl["h"] / 2), h_(sl["u"] - sl["h"] / 2)))
    return largest(s.clean(), "sensor box")


def main(parts=None):
    STEP10.mkdir(parents=True, exist_ok=True)
    STL10.mkdir(parents=True, exist_ok=True)
    want = lambda n: parts is None or n in parts  # noqa: E731
    out = {}
    if want("a_shell"):
        out["a_shell"] = export(M.build_a_shell(), "a_shell")
    if want("a_cover"):
        out["a_cover"] = export(build_a_cover(), "a_cover")
    if want("plate"):
        log("heat plate")
        out["heat_plate"] = export(M.build_heat_plate(), "heat_plate", stl=False)
    if want("sensor_box"):
        log("sensor box")
        out["sensor_box"] = export(build_sensor_box(), "sensor_box")
    if want("well"):
        out["well_cover"] = export(M.build_well_cover(), "well_cover")
    if want("side"):
        sb, sl = M.build_side_pack()
        out["b_side_r"] = export(sb, "b_side_r")
        out["b_side_r_lid"] = export(sl, "b_side_r_lid")
        out["b_side_l"] = export(A.oriented(sb.mirror("YZ")), "b_side_l")
        out["b_side_l_lid"] = export(A.oriented(sl.mirror("YZ")), "b_side_l_lid")
    if want("stand"):
        pl, _ = M.stand_state(L.PROP_TILT)
        out["stand_panel"] = export(pl, "stand_panel")
        out["stand_bar"] = export(build_stand_bar(), "stand_bar")
    if want("adapter"):
        log("loading dish")
        dish_h = A.load_dish_h()
        pieces, left_strip = A.interface_pieces(dish_h)
        out["adapter"] = export(M.B.build_adapter(pieces, left_strip), "adapter")
    log("done")
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
