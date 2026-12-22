"""Dome P1 rev13 (final TEDx print): rev12 parts + the Geologic DOME logo, into step/rev13 and stl/rev13.

Changes from rev12 (rev13/layout.json "fixes13"):
  stand_panel  logo debossed 0.8 mm in the outer face (100 mm wide), cut while folded, then turned to the stand pose
  b_side_r/l   logo debossed 0.4 mm in each outer side face (90 mm wide); the left base is the mirror of the plain right
               base with its own cut, so neither logo is mirrored
Material is PETG (print settings only; geometry unchanged). Every other part is rev12's, rebuilt.
Logos are made in the dish frame, where "seen from outside" is defined, then taken to the build (h) frame with
A.to_h: the h -> dish export is a mirror, so a logo cut directly in h would come out mirrored.
Run: .venv/bin/python scripts/build_rev13_cq.py [part ...]
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev13_layout as R13    # noqa: E402  (first)
import build_rev12_cq as B12  # noqa: E402
import build_rev11_cq as B11  # noqa: E402
import build_rev10_cq as B10  # noqa: E402
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402
import stl_clean              # noqa: E402
import svg_logo               # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP13, STL13 = ROOT / "step" / "rev13", ROOT / "stl" / "rev13"
V2 = M.M
log, largest = A.log, A.largest


def export(shape_h, name, stl=True):
    keep = V2.STEP_OUT, V2.STL_OUT, V2.V
    V2.STEP_OUT, V2.STL_OUT, V2.V = STEP13, STL13, "p1r13"
    try:
        back = V2.export(shape_h, name, stl=False)
    finally:
        V2.STEP_OUT, V2.STL_OUT, V2.V = keep
    if stl:
        stl_clean.export_watertight(back, str(STL13 / f"dome_p1r13_{name}.stl"))
    return back


def logo_cut_h(key):
    """the logo cutter for one face, in the build (h) frame"""
    g = R13.LOGO[key]
    c = g.get("centre_dish") or g["centre_folded_dish"]
    cut, info = svg_logo.logo_cutter(g["width"], g["depth"], tuple(c), tuple(g["x_dir"]), tuple(g["normal"]))
    return A.to_h(cut), info


def cut_logo(shape, cut, label):
    """cut the logo one solid at a time and check each removal: a single cut with the 5-solid compound silently skipped
    the swoosh (OCC), which this would have shipped as a logo with no mark"""
    for i, s in enumerate(cut.Solids()):
        exp = s.intersect(shape).Volume()
        v0 = shape.Volume()
        shape = largest(shape.cut(s).clean(), f"{label} logo {i}")
        got = v0 - shape.Volume()
        if exp < 1.0 or abs(got - exp) > 0.01 * exp + 0.05:
            raise RuntimeError(f"{label}: logo piece {i} removed {got:.2f} mm3, expected {exp:.2f}")
    return shape


_PANEL11 = B11.build_stand_panel          # rev11/12 panel builder (folded at phi 180, nut pockets, then turned)


def build_stand_panel(phi):
    k = L.STAND
    py, pn = k["hinge"]
    pl = _PANEL11(180.0)                   # folded
    cut, _ = logo_cut_h("panel")
    pl = cut_logo(pl, cut, "stand panel")
    return pl.rotate(cq.Vector(0, py, L.D + pn), cq.Vector(1, py, L.D + pn), phi - 180.0)


M.build_stand_panel = build_stand_panel   # so stand_state, assemblies and audits use the logo'd panel


def build_side_packs():
    base, lid = B12.build_side_pack()
    cr, _ = logo_cut_h("pack_r")
    cl, _ = logo_cut_h("pack_l")
    right = cut_logo(base, cr, "side base R")
    left = cut_logo(A.oriented(base.mirror("YZ")), cl, "side base L")
    return right, left, lid


def main(parts=None):
    STEP13.mkdir(parents=True, exist_ok=True)
    STL13.mkdir(parents=True, exist_ok=True)
    want = lambda n: parts is None or n in parts  # noqa: E731
    out = {}
    if want("a_shell"):
        out["a_shell"] = export(B12.build_a_shell(), "a_shell")
    if want("a_cover"):
        out["a_cover"] = export(B10.build_a_cover(), "a_cover")
    if want("plate"):
        out["heat_plate"] = export(M.build_heat_plate(), "heat_plate", stl=False)
    if want("well"):
        out["well_cover"] = export(B11.build_well_cover(), "well_cover")
    if want("side"):
        sr, sl_, lid = build_side_packs()
        out["b_side_r"] = export(sr, "b_side_r")
        out["b_side_r_lid"] = export(lid, "b_side_r_lid")
        out["b_side_l"] = export(sl_, "b_side_l")
        out["b_side_l_lid"] = export(A.oriented(lid.mirror("YZ")), "b_side_l_lid")
    if want("stand"):
        pl, _ = M.stand_state(L.PROP_TILT)
        out["stand_panel"] = export(pl, "stand_panel")
        out["stand_bar"] = export(B11.build_stand_bar(), "stand_bar")
    if want("adapter"):
        dish_h = A.load_dish_h()
        pieces, left_strip = A.interface_pieces(dish_h)
        out["adapter"] = export(M.B.build_adapter(pieces, left_strip), "adapter")
    log("done")
    return out


if __name__ == "__main__":
    main(sys.argv[1:] or None)
