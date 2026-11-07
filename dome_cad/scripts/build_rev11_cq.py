"""Dome P1 rev11: rebuild every part from rev11/layout.json (rev10 + audit fixes) into step/rev11 and stl/rev11.

Changes from rev10 (all from rev11/layout.json "fixes" and the edited sensor chamber / components):
  a_shell      cover-insert holes 8.0 deep (was 7.0); pack-screw insert hole 10 deep for a standard M4 x 8.1 insert
  a_cover      sensor chamber sized for the Adafruit BME688 (5046) and its STEMMA QT plug
  stand_bar    hinge insert holes on Southco's medium E6 pattern (17.8 along the pin x 28 across)
  stand_panel  same; panel angles recomputed for the 3 mm leaf (hinge axis at n 8.0)
  well_cover   Starlink DC gland moved so the short pigtail's bend fits (see fixes.well_cover_glands)
Unchanged geometry, rebuilt: adapter, heat plate, side packs and lids.
Run: .venv/bin/python scripts/build_rev11_cq.py [part ...]
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev11_layout as R11    # noqa: E402  (first)
import build_rev10_cq as B10  # noqa: E402
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP11, STL11 = ROOT / "step" / "rev11", ROOT / "stl" / "rev11"
V2 = M.M
log, largest = A.log, A.largest


def export(shape_h, name, stl=True):
    keep = V2.STEP_OUT, V2.STL_OUT, V2.V
    V2.STEP_OUT, V2.STL_OUT, V2.V = STEP11, STL11, "p1r11"
    try:
        return V2.export(shape_h, name, stl=stl)
    finally:
        V2.STEP_OUT, V2.STL_OUT, V2.V = keep


def build_a_shell():
    s = M.build_a_shell()
    hb = L.D - L.COVER_T
    extra = R11.COVER_INSERT_DEPTH - 7.0
    if extra > 0:
        for x, y in L.COVER_SCREWS:                       # deepen the cover-insert holes (rev10: 7.0 deep)
            s = s.cut(cq.Solid.makeCylinder(2.0, extra + 0.05, cq.Vector(x, y, hb - R11.COVER_INSERT_DEPTH)))
    return largest(s.clean(), "rev11 shell")


_PANEL10 = M.build_stand_panel        # the rev10 builder, before rev11 replaces it


def _nut_pockets(shape, holes, h_under, depth):
    """hex pockets for captured M4 nuts (DIN 934, 7.0 AF x 3.2) from the part's cover-side face, plus the clearance holes"""
    n = R11.FIX["hinge"]["nut"]
    d_corner = n["af"] / (3 ** 0.5 / 2)
    for x, y in holes:
        shape = shape.cut(cq.Solid.makeCylinder(n["hole_r"], 30, cq.Vector(x, y, h_under - 10)))
        pk = cq.Workplane("XY", origin=(x, y, h_under - 0.01)).polygon(6, d_corner).extrude(depth + 0.01).val()
        shape = shape.cut(pk)
    return shape


def hinge_holes(side):
    k = L.STAND; py, _ = k["hinge"]; hw = k["hw"]
    out = []
    for sx in (1, -1):
        cx = sx * sum(hw["x"]) / 2
        for dx in (-hw["holes_dx"], hw["holes_dx"]):
            out.append((cx + dx, py + hw["holes_du"] if side == "bar" else py - hw["holes_du"]))
    return out


def build_stand_bar():
    k = L.STAND
    saved = dict(k["insert"]); k["insert"].update(r=0.01, depth=0.01)      # no insert holes; nut pockets instead
    try:
        b = B10.build_stand_bar()
    finally:
        k["insert"].update(saved)
    b = _nut_pockets(b, hinge_holes("bar"), L.D, R11.FIX["hinge"]["nut"]["pocket_depth"])
    return largest(b.clean(), "rev11 stand bar")


def build_stand_panel(phi):
    k = L.STAND
    saved = dict(k["insert"]); k["insert"].update(r=0.01, depth=0.01)
    try:
        pl = _PANEL10(180.0)                                               # folded, then pockets, then turn
    finally:
        k["insert"].update(saved)
    py, pn = k["hinge"]
    pl = _nut_pockets(pl, hinge_holes("panel"), L.D + k["n0"], R11.FIX["hinge"]["nut"]["pocket_depth"])
    pl = largest(pl.clean(), "rev11 stand panel")
    return pl.rotate(cq.Vector(0, py, L.D + pn), cq.Vector(1, py, L.D + pn), phi - 180.0)


M.build_stand_panel = build_stand_panel     # so stand_state / assemble / audits use the rev11 panel


def build_well_cover():
    import layout_A_v41 as LA
    w = M.build_well_cover()
    sl = R11.FIX["well_cover_slot"]
    w = w.cut(A.box(*sl["x"], *sl["y"], LA.WELL["h1"] - 5, LA.WELL["h1"] + 10))
    nx = R11.FIX["well_cover_lip_notch"]["x"]
    w = w.cut(A.box(*nx, LA.WELL["y1"] - 4.0, LA.WELL["y1"] + 1.0, LA.WELL["h1"] - 2.0, LA.WELL["h1"] - 0.01))
    return largest(w.clean(), "rev11 well cover")


def main(parts=None):
    STEP11.mkdir(parents=True, exist_ok=True)
    STL11.mkdir(parents=True, exist_ok=True)
    want = lambda n: parts is None or n in parts  # noqa: E731
    out = {}
    if want("a_shell"):
        out["a_shell"] = export(build_a_shell(), "a_shell")
    if want("a_cover"):
        out["a_cover"] = export(B10.build_a_cover(), "a_cover")
    if want("plate"):
        out["heat_plate"] = export(M.build_heat_plate(), "heat_plate", stl=False)
    if want("well"):
        out["well_cover"] = export(build_well_cover(), "well_cover")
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
        dish_h = A.load_dish_h()
        pieces, left_strip = A.interface_pieces(dish_h)
        out["adapter"] = export(M.B.build_adapter(pieces, left_strip), "adapter")
    log("done")
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
