"""Dome P1 rev12: rebuild every part from rev12/layout.json (rev11 + production audit fixes) into step/rev12 and stl/rev12.

Changes from rev11 (rev12/layout.json "fixes12"; findings in reports/rev12/audit/audit_report.md):
  a_shell      cover-screw bosses/inserts follow the moved front and tail screws; Pi posts 5 mm tall, 7 mm diameter,
               with M2.5 heat-set insert holes (rev11: 2 mm posts with a 2.5 mm clearance hole, nothing to thread into);
               rear port holes 12.4 (M12 / 12 mm parts) and 6.8 (RP-SMA) for FDM
  a_cover      no countersinks under the hinge bar; screws moved off the cord-seal groove; sensor vent hole 12.4
  stand_bar    clearance holes follow the moved front cover screws
  well_cover   M16 hole 16.5
  b_side_r/l   rear corner squared over the connector block's height (rev11 left a 0.2-0.9 mm crevice)
Every STL is meshed with BRepMesh and cleaned to one watertight body (scripts/stl_clean.py).
Unchanged geometry, rebuilt: adapter, heat plate, pack lids, stand panel.
Run: .venv/bin/python scripts/build_rev12_cq.py [part ...]
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev12_layout as R12    # noqa: E402  (first)
import build_rev11_cq as B11  # noqa: E402
import build_rev10_cq as B10  # noqa: E402
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402
import layout_A_v41 as LA     # noqa: E402
import stl_clean              # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP12, STL12 = ROOT / "step" / "rev12", ROOT / "stl" / "rev12"
V2 = M.M
log, largest = A.log, A.largest


def export(shape_h, name, stl=True):
    keep = V2.STEP_OUT, V2.STL_OUT, V2.V
    V2.STEP_OUT, V2.STL_OUT, V2.V = STEP12, STL12, "p1r12"
    try:
        back = V2.export(shape_h, name, stl=False)
    finally:
        V2.STEP_OUT, V2.STL_OUT, V2.V = keep
    if stl:
        stl_clean.export_watertight(back, STL12 / f"dome_p1r12_{name}.stl")
    return back


# ---------------- A cover: rev10's builder with no countersinks under the hinge bar ----------------
def _cover_base():
    log("A cover (rev12)")
    yr = (L.Y_TAIL - 5, L.Y_THIN + 5)
    c = M.poly_prism(M.a_plan(), -10, 200, r=L.R_V).intersect(M.slab(*yr, 0.0, L.COVER_T))
    pl, w = L.PLATE, L.PLATE["window"]
    c = c.cut(M.box(pl["x"][0] + w, pl["x"][1] - w, pl["y"][0] + w, pl["y"][1] - w, L.D - L.COVER_T - 1, L.D + 1))
    g = L.GROOVE
    groove = (M.B.round_plan_prism(-g["inset"], -10, 200).cut(M.B.round_plan_prism(-g["inset"] - g["width"], -11, 201))
              .intersect(M.slab(*yr, L.COVER_T - g["depth"], L.COVER_T + 1.0)))
    c = c.cut(groove)
    rb = R12.COVER_RIBS
    if rb:                             # K7: side stiffening ribs on the inner face (u 3 is the inner face), 45 deg ends
        (y0, y1), (u0, u1) = rb["y"], rb["u"]
        hgt = u1 - u0
        prof = [(y0, -(u0 - 0.01)), (y1, -(u0 - 0.01)), (y1 - hgt, -u1), (y0 + hgt, -u1)]   # (y, n), n = -u
        for sx in (1, -1):
            x0, x1 = sorted((sx * rb["x"][0], sx * rb["x"][1]))
            c = c.fuse(M.yn_prism(prof, x0, x1))
    for x, y in L.COVER_SCREWS:
        c = c.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y, L.D - 8)))
        if (x, y) not in R12.FRONT_SCREWS:
            c = c.cut(cq.Solid.makeCone(3.3, 0, 3.3, cq.Vector(x, y, L.D + 0.01), cq.Vector(0, 0, -1)))
    return largest(c.clean(), "cover")


M.build_a_cover = _cover_base          # B10.build_a_cover adds the sensor chamber and vent on top of this


# ---------------- A shell ----------------
def build_a_shell():
    s = B11.build_a_shell()            # cover screws and port holes from the patched layout; rev11 insert depth
    hb = L.D - L.COVER_T
    for x, y in R12.FIX12["cover_screws"].get("add", []):
        # added cover screws (tail centre): the boss stands 0.7 mm off the tail wall, so the shared builder's
        # keep-the-largest-solid step drops it as an island; tie it to the wall with a web and recut the insert hole
        boss = cq.Solid.makeCylinder(3.5, 10.0, cq.Vector(x, y, hb - 10.0)).fuse(
            M.box(x - 3.5, x + 3.5, L.Y_TAIL + L.WALL - 0.5, y, hb - 10.0, hb))
        s = s.fuse(boss.intersect(M.poly_prism(M.a_plan(-0.01), -10, 200)))
        s = s.cut(cq.Solid.makeCylinder(2.0, R12.COVER_INSERT_DEPTH + 0.05, cq.Vector(x, y, hb - R12.COVER_INSERT_DEPTH)))
    pp = R12.PI_POSTS
    for x, y in L.PI_HOLES:            # 5 mm posts, 7 mm diameter, M2.5 heat-set insert holes from the post end
        s = s.fuse(cq.Solid.makeCylinder(pp["r"], pp["height"] + 0.01, cq.Vector(x, y, LA.FLOOR - 0.01)))
        end = LA.FLOOR + pp["height"]
        s = s.cut(cq.Solid.makeCylinder(pp["insert_hole_r"], pp["insert_hole_depth"] + 0.01, cq.Vector(x, y, end - pp["insert_hole_depth"])))
    return largest(s.clean(), "rev12 shell")


# ---------------- side pack: square the rear corner over the connector block ----------------
def build_side_pack():
    base, lid = M.build_side_pack()
    b, p = L.CONN_BLOCK, L.PP
    lip_s = L.PP_B["s"][0] - p["lip"]
    hollow = M.tilted_box(b["x"][0] + 1.6, b["x"][1] + L.PACK_WALL + 0.5, 1.6, lip_s, b["n"][0] + 1.6, b["hollow_n1"])
    fill = M.tilted_box(b["x"][1] - 0.01, b["x"][1] + L.PACK_WALL, 0.0, R12.PACK_CORNER_FILL["depth_s"], *b["n"]).cut(hollow)
    base = base.fuse(fill)
    return largest(base.clean(), "rev12 side base"), lid


def main(parts=None):
    STEP12.mkdir(parents=True, exist_ok=True)
    STL12.mkdir(parents=True, exist_ok=True)
    want = lambda n: parts is None or n in parts  # noqa: E731
    out = {}
    if want("a_shell"):
        out["a_shell"] = export(build_a_shell(), "a_shell")
    if want("a_cover"):
        out["a_cover"] = export(B10.build_a_cover(), "a_cover")
    if want("plate"):
        out["heat_plate"] = export(M.build_heat_plate(), "heat_plate", stl=False)
    if want("well"):
        out["well_cover"] = export(B11.build_well_cover(), "well_cover")
    if want("side"):
        sb, sl = build_side_pack()
        out["b_side_r"] = export(sb, "b_side_r")
        out["b_side_r_lid"] = export(sl, "b_side_r_lid")
        out["b_side_l"] = export(A.oriented(sb.mirror("YZ")), "b_side_l")
        out["b_side_l_lid"] = export(A.oriented(sl.mirror("YZ")), "b_side_l_lid")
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
