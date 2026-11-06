"""Dome P1 rev10: rebuild every part from rev10/layout.json (+ the unchanged rev9 table it inherits).

What changes from rev9 (all numbers from layout.json):
  a_cover      plate window widened for the 124 x 72 heat plate; M12 hole for the sensor vent at (21, -27) and the
               sensor chamber round it, printed as part of the cover (walls, 45 deg roof, two posts for the BME688)
  heat_plate   124 x 72 x 3 (was 100 x 72), no tapped holes (the boost sits on thermal tape)
  stand_bar    22 mm clearance hole round the sensor vent's cap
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


def sensor_chamber():
    """Sensor chamber, printed with the cover (no separate part): 1.6 mm walls standing on the cover's inner face round the
    sensor vent, closed by a 45 deg hip roof (1.6 mm normal to the slope), so the cover still prints outer face down with
    no supports. Two posts rise from the cover beside the vent nut and carry the BME688. A 6 x 3 slot in the +x wall
    takes the Qwiic cable (sealed with butyl putty)."""
    sc = R.J["sensor_chamber"]
    x0, x1, y0, y1, _, u0, u_top = sc["outer"]
    w, uw = sc["wall"], sc["wall_top_u"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ax, ay = x1 - x0, y1 - y0

    def frustum(u_base, half_x, half_y, rise, top_half):
        return (cq.Workplane("XY", origin=(cx, cy, h_(u_base))).rect(2 * half_x, 2 * half_y)
                .workplane(offset=-rise).rect(2 * (top_half + half_x - min(half_x, half_y)), 2 * (top_half + half_y - min(half_x, half_y))).loft().val())
    hx, hy = ax / 2, ay / 2
    rise_o = u_top - uw
    outer = box(x0, x1, y0, y1, h_(uw), h_(u0) + 0.01).fuse(frustum(uw, hx, hy, rise_o, min(hx, hy) - rise_o))
    dv = w * 2 ** 0.5 - w                                 # inner roof starts lower so the slope is 1.6 thick
    ihx, ihy = hx - w, hy - w
    rise_i = min(ihx, ihy) - 0.5
    inner = box(x0 + w, x1 - w, y0 + w, y1 - w, h_(uw - dv), h_(u0) + 1).fuse(frustum(uw - dv, ihx, ihy, rise_i, 0.5))
    s = outer.cut(inner)
    for px, py in sc["posts"]:
        s = s.fuse(cq.Solid.makeCylinder(sc["post_r"], sc["post_top_u"] - u0 + 0.02, cq.Vector(px, py, h_(sc["post_top_u"]))))
    sl = sc["slot"]
    s = s.cut(box(x1 - w - 1, x1 + 1, sl["y"] - sl["w"] / 2, sl["y"] + sl["w"] / 2, h_(sl["u"] + sl["h"] / 2), h_(sl["u"] - sl["h"] / 2)))
    return s


def build_a_cover():
    c = M.build_a_cover()                         # window from the patched L.PLATE
    c = c.fuse(sensor_chamber())
    v = R.SENSOR_VENT
    c = c.cut(cq.Solid.makeCylinder(v["hole_r"], 10, cq.Vector(v["x"], v["y"], L.D - 6)))
    return largest(c.clean(), "rev10 cover")


def build_stand_bar():
    b = M.build_stand_bar()
    v = R.SENSOR_VENT
    b = b.cut(cq.Solid.makeCylinder(v["bar_hole_r"], 30, cq.Vector(v["x"], v["y"], L.D - 5)))
    return largest(b.clean(), "rev10 stand bar")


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
