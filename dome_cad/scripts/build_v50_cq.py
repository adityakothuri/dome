"""Dome v50: hinged battery base ("kickstand") for the Starlink Mini. Builds every part from scripts/layout_v50.py.

Parts
  tilt_frame   dish frame. The v41 base's dish interface (slide-in rails under the flank lips, nose blocks, bosses
               for the v41 adapter's screws), cut to h 24 with an open back, plus hinge knuckles and the prop rack.
               The v41 adapter and release key are reused unchanged (step/dome_A_v41_adapter.step, _release_key).
  base_tray    G frame. Sealed electronics compartment (right column + front strip) and three open B bays.
  base_lid     G frame. Lid with the cord tongue, hinge knuckles, prop pivot lugs and the bay cam-lock grooves.
  cassette     cassette frame (= B pack frame: x along the cassette, connector end +x). One 142 x 85 x 25 brick
               in a bonded shell, plug on the end face, front plate with a quarter-turn cam lock. Print 3.
  cassette_lid, prop, cam
Assemblies at 0, 20 and 40 deg in the G frame.

Run: .venv/bin/python scripts/build_v50_cq.py   (the frame's dish clearance cut takes ~6 min)
"""
import math
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402  (dish-interface machinery, h frame helpers)
import build_B_v11_cq as BB  # noqa: E402  (connector feature helpers)
import layout_A_v41 as LA    # noqa: E402
import layout_B_v11 as LB    # noqa: E402
import layout_v50 as L       # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP_OUT, STL_OUT = ROOT / "step", ROOT / "stl"
V = "v50"
log, box, both, prism, outline_wire, largest = A.log, A.box, A.both, A.prism, A.outline_wire, A.largest


# ---------------- frames ----------------
def d2g(shape, th):
    """dish frame -> G frame at tilt th (deg)."""
    hy, hz = L.HINGE_D
    gy, gz = L.HINGE_G
    return (shape.translate(cq.Vector(0, -hy, -hz)).rotate(cq.Vector(), cq.Vector(1, 0, 0), th)
            .translate(cq.Vector(0, gy, gz)))


def d2g_pt(y, z, th):
    t = math.radians(th)
    dy, dz = y - L.HINGE_D[0], z - L.HINGE_D[1]
    return (dy * math.cos(t) - dz * math.sin(t) + L.HINGE_G[0], dy * math.sin(t) + dz * math.cos(t) + L.HINGE_G[1])


def rrect(cx, cy, lx, ly, r, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy).rect(lx, ly).extrude(z1 - z0)
            .edges("|Z").fillet(r).val())


def cyl_x(x0, x1, y, z, r):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


# ---------------- prop solution ----------------
def slider_y(th):
    """Dish-frame y of the prop's top pin on the rack for tilt th (pin at rack height), or None."""
    pz = -9.5 - L.RACK["h_pin"]
    by, bz = L.PROP["pivot_G"]
    best = None
    y = L.RACK["y1"]
    while y >= L.RACK["y0"]:
        gy, gz = d2g_pt(y, pz, th)
        d = math.hypot(gy - by, gz - bz)
        if best is None or abs(d - L.PROP["L"]) < abs(best[1] - L.PROP["L"]):
            best = (y, d)
        y -= 0.05
    return best[0] if abs(best[1] - L.PROP["L"]) < 0.1 else None


# ---------------- tilt frame (h frame, z = h) ----------------
def build_frame():
    log("frame: dish interface (v41 machinery)")
    dish = A.load_dish_h()
    pieces, left_strip = A.interface_pieces(dish)
    fr = A.crop_box(dish, 38, 95, -66, 4, 5, 27)
    flanks = [(1, fr), (-1, A.mirror_x(fr))]
    H = L.FRAME_H
    shell = prism(outline_wire(), 0, H).cut(prism(outline_wire(-LA.WALL), LA.FLOOR, H + 1))
    rb = LA.RAIL_BAND
    ring = prism(outline_wire(-LA.WALL + 0.01), rb["h0"], min(rb["h1"], H), inner=[outline_wire(-LA.WALL - rb["extra"])])
    keep = both(box(rb["x_min"], 130, rb["y0"], rb["y1"] + 10, rb["h0"] - 1, H + 1))
    f = shell.fuse(ring.intersect(keep))
    for x, y in LA.BOSSES:
        f = f.fuse(cq.Solid.makeCylinder(LA.BOSS_R, H - LA.FLOOR + 0.01, cq.Vector(x, y, LA.FLOOR - 0.01)))
    w = LA.WELL
    f = f.fuse(box(w["x0"] - w["wall"], w["x1"] + w["wall"], w["y0"] - w["wall"], w["y1"] + 2.0, 0, w["h1"])
               .cut(box(w["x0"], w["x1"], w["y0"], w["y1"] + 3.0, -1, w["h1"] + 1)))
    p = LA.LATCH["pad"]
    f = f.fuse(both(box(p["x0"], p["x1"], p["y0"], p["y1"], LA.FLOOR - 0.01, p["h1"])))
    n = LA.NOSE
    f = f.fuse(both(box(n["x0"], n["x1"], n["y0"], n["y1"], n["h0"], n["h1"])))
    # stiffening ribs across the open back (x direction), clear of the prop and rack (|x| < 21)
    for y in (-118.0, -66.0):
        for sx in (1, -1):
            xa, xb = sorted((sx * 23.6, sx * 130.0))                  # clear of the prop and rack rails
            f = f.fuse(box(xa, xb, y - 1.2, y + 1.2, LA.FLOOR - 0.01, H - 2).intersect(prism(outline_wire(-1), 0, H)))
    f = largest(f.clean(), "frame pre-cut")
    log("frame: dish clearance cuts")
    f = A.clearance_cut(f, pieces, LA.CL_DISH_AX, True, "frame")
    for k in range(1, LA.SHADOW_STEPS + 1):
        for side, crop in flanks:
            f = A.robust_cut(f, crop, (side * (LA.CL_DISH + k), 0, k))
    f = largest(f, "frame post-cut")

    log("frame: openings, knuckles, rack")
    f = f.cut(box(w["x0"], w["x1"], w["y0"], w["y1"], -1, LA.FLOOR + 0.01))          # cable passage through the floor
    cw = LA.CABLE_WINDOW
    f = f.cut(box(cw["x0"], cw["x1"], -8, 1, cw["h0"] - 1, cw["h1"]))
    la, s = LA.LATCH, LA.LATCH["slot"]
    f = f.cut(both(box(la["arm_x0"] - s - 0.5, la["arm_x1"] + 0.6, la["arm_y0"] - s - 0.5, la["arm_y1"] + s + 0.5,
                       -1, la["relief_depth"])))
    for x, y in LA.BOSSES:                                                             # adapter screw inserts
        f = f.cut(cq.Solid.makeCylinder(LA.INSERT_R, LA.INSERT_DEPTH + 1, cq.Vector(x, y, -1)))

    # hinge knuckles: axis at dish (y, z) = HINGE_D -> h = -9.5 - z
    hy, hh = L.HINGE_D[0], -9.5 - L.HINGE_D[1]
    r = L.KNUCKLE["r"]
    for x0, x1 in L.KNUCKLE["frame_x"]:
        k = cyl_x(x0, x1, hy, hh, r).fuse(box(x0, x1, hy, -146.0, hh - r, H))
        k = k.cut(cyl_x(x0 - 1, x1 + 1, hy, hh, L.PIN["d"] / 2 + 0.15))
        f = f.fuse(k)

    # base-knuckle relief: the frame's bottom wall is cut back round the axis where the base knuckles sit
    for x0, x1 in L.KNUCKLE["base_x"]:
        f = f.cut(cyl_x(x0 - L.KNUCKLE["cl"], x1 + L.KNUCKLE["cl"], hy, hh, L.KNUCKLE["relief"]))
    # prop rack: two rails with a closed slot (captive M6 pin), sawtooth on the slot's floor-side edge
    rk = L.RACK
    rail = box(rk["x_in"], rk["x_in"] + rk["rail_t"], rk["y0"] - 4, rk["y1"] + 4, LA.FLOOR - 0.01, rk["h_pin"] + 7.0)
    teeth = []
    y = rk["y0"]
    lo, hi = rk["h_pin"] - rk["slot"] / 2, rk["h_pin"] + rk["slot"] / 2
    pts = [(rk["y0"], hi)]
    while y < rk["y1"]:
        pts += [(y, lo), (y + rk["pitch"] / 2, lo - rk["tooth"])]
        y += rk["pitch"]
    pts += [(rk["y1"], lo), (rk["y1"], hi)]
    slot = cq.Workplane("YZ", origin=(rk["x_in"] - 1, 0, 0)).polyline(pts).close().extrude(rk["rail_t"] + 2).val()
    rail = rail.cut(slot)
    f = f.fuse(both(rail))
    return largest(f.clean(), "frame final")


# ---------------- base (G frame) ----------------
def sealed_outline(offset=0.0):
    """Plan outline of the sealed compartment (right column + front strip), offset outward by `offset`."""
    x0, x1 = L.X_INT[1], L.BASE_X - L.BASE_WALL
    y0, y1 = L.BASE_WALL, L.BASE_Y1 - L.BASE_WALL
    xl, yf = -L.BASE_X + L.BASE_WALL, L.FRONT_Y[0]
    pts = [(x0, y0), (x1, y0), (x1, y1), (xl, y1), (xl, yf), (x0, yf)]
    w = cq.Workplane("XY").polyline(pts).close().wires().val()
    return w.offset2D(offset, "intersection")[0] if offset else w


def build_tray():
    log("base tray")
    X, Y1, T, z_top = L.BASE_X, L.BASE_Y1, L.BASE_T, -L.LID_T
    z0 = -T
    outer = (cq.Workplane("XY").workplane(offset=z0).center(0, Y1 / 2).rect(2 * X, Y1).extrude(z_top - z0)
             .edges("|Z").fillet(L.BASE_R).faces("<Z").edges().chamfer(1.5).val())
    tray = outer
    zi = z0 + L.BASE_FLOOR
    # sealed compartment
    sw = sealed_outline()
    tray = tray.cut(cq.Solid.extrudeLinear(sw.translate(cq.Vector(0, 0, zi)), [], cq.Vector(0, 0, z_top - zi + 1)))
    # bays, open to the left face
    for y in L.BAY_YS:
        tray = tray.cut(box(-X - 1, L.BAY["x1"], y, y + L.BAY["w"], zi, z_top + 1))
    # cord groove along the sealed path (wall tops at z_top)
    g = L.GROOVE
    gro = cq.Solid.extrudeLinear(sealed_outline(g["inset"] + g["width"]).translate(cq.Vector(0, 0, z_top - g["depth"])),
                                 [sealed_outline(g["inset"]).translate(cq.Vector(0, 0, z_top - g["depth"]))],
                                 cq.Vector(0, 0, g["depth"] + 1))
    tray = tray.cut(gro)
    # lid screw pads hung off the walls near the top (clear of every zone below Z -10.5)
    for x, y in lid_screws():
        pd = L.LID_PAD
        tray = tray.fuse(cq.Solid.makeCylinder(pd["r"], z_top - pd["z0"] + 0.01, cq.Vector(x, y, pd["z0"])).intersect(outer))
        tray = tray.cut(cq.Solid.makeCylinder(2.0, 7.5, cq.Vector(x, y, z_top - 7)))
    # B sockets in the internal wall at each bay end (pocket + funnel + window + stop lip, as B v11)
    win, rim, pocket = BB.conn_dims()
    p, sd, lip = LB.POCKET["depth"], LB.CONN["socket_depth"], LB.STOP_LIP
    xw = L.X_INT[0]
    for y in L.BAY_YS:
        yc, zc = y + L.BAY["w"] / 2, zi + cassette_conn_z()
        tray = tray.fuse(box(xw, xw + p + sd + lip["t"], yc - pocket[1] / 2 - 1.6, yc + pocket[1] / 2 + 1.6,
                             zc - pocket[0] / 2 - 1.6, zc + pocket[0] / 2 + 1.6))
        tray = tray.cut(box(xw - 1, xw + p, yc - pocket[1] / 2, yc + pocket[1] / 2, zc - pocket[0] / 2, zc + pocket[0] / 2))
        tray = tray.cut(box(xw, xw + p + sd, yc - win[1] / 2, yc + win[1] / 2, zc - win[0] / 2, zc + win[0] / 2))
        tray = tray.cut(box(xw, xw + p + sd + lip["t"] + 1, yc - win[1] / 2 + lip["w"], yc + win[1] / 2 - lip["w"],
                            zc - win[0] / 2 + lip["w"], zc + win[0] / 2 - lip["w"]))
    # wall ports
    for pt in L.PORTS:
        y = Y1 if pt["wall"] == "front" else 0.0
        tray = tray.cut(cq.Solid.makeCylinder(pt["hole_r"], 12, cq.Vector(pt["x"], y - 6, pt["z"]), cq.Vector(0, 1, 0)))
    # PCB and Pi standoffs (M3 inserts in floor bosses)
    for x, y in L.PCB_STANDOFFS:
        tray = tray.fuse(cq.Solid.makeCylinder(3.5, 4.0, cq.Vector(x, y, zi - 0.01)))
        tray = tray.cut(cq.Solid.makeCylinder(2.0, 6, cq.Vector(x, y, zi - 1)))
    # rubber feet pockets
    for x in (-X + 25, X - 25):
        for y in (25.0, Y1 - 25):
            tray = tray.cut(cq.Solid.makeCylinder(6.2, 1.5, cq.Vector(x, y, z0 - 0.01)))
    return largest(tray.clean(), "tray")


def lid_screws():
    """Lid screw axes (G X, Y), each on a pad centred LID_PAD off 4 mm from its wall's sealed face."""
    o = L.LID_PAD["off"]
    wall = {"rear": lambda t: (t, L.BASE_WALL + o), "front": lambda t: (t, L.BASE_Y1 - L.BASE_WALL - o),
            "right": lambda t: (L.BASE_X - L.BASE_WALL - o, t), "bay3": lambda t: (t, L.FRONT_Y[0] + o),
            "int": lambda t: (L.X_INT[1] + o, t)}
    return [wall[w](t) for t, w in L.LID_SCREWS]


def cassette_conn_z():
    """Height of the cassette's end-face connector centre above the bay floor."""
    return LB.H / 2


def build_lid():
    log("base lid")
    X, Y1 = L.BASE_X, L.BASE_Y1
    lid = (cq.Workplane("XY").workplane(offset=-L.LID_T).center(0, Y1 / 2).rect(2 * X, Y1).extrude(L.LID_T)
           .edges("|Z").fillet(L.BASE_R).faces(">Z").edges().chamfer(L.LID_CH).val())
    t = L.TONGUE
    lid = lid.fuse(cq.Solid.extrudeLinear(sealed_outline(t["outer"]).translate(cq.Vector(0, 0, -L.LID_T - t["h"])),
                                          [sealed_outline(t["inner"]).translate(cq.Vector(0, 0, -L.LID_T - t["h"]))],
                                          cq.Vector(0, 0, t["h"] + 0.01)))
    # hinge knuckles on the rear edge
    gy, gz = L.HINGE_G
    r = L.KNUCKLE["r"]
    for x0, x1 in L.KNUCKLE["base_x"]:
        k = cyl_x(x0, x1, gy, gz, r).fuse(box(x0, x1, gy - r, 0.0, -0.5, gz))   # web stays behind the frame wall
        k = k.fuse(box(x0, x1, 0.0, 6.0, -0.5, 0.01))                            # foot onto the lid's rear strip
        k = k.cut(cyl_x(x0 - 1, x1 + 1, gy, gz, L.PIN["d"] / 2 + 0.1))
        lid = lid.fuse(k)
    # prop pivot lugs
    by, bz = L.PROP["pivot_G"]
    for sx in (1, -1):
        xa, xb = sorted((sx * (L.PROP["w"] / 2 + 0.4), sx * (L.PROP["w"] / 2 + 6.4)))
        lid = lid.fuse(box(xa, xb, by - 9, by + 9, -0.5, bz).fuse(cyl_x(xa, xb, by, bz, 6)))
    lid = lid.cut(cyl_x(-40, 40, by, bz, L.PROP["pin_d"] / 2 + 0.15))
    # screws (countersunk M3 into the tray's inserts)
    for x, y in lid_screws():
        lid = lid.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(x, y, -5)))
        lid = lid.cut(cq.Solid.makeCone(3.2, 0, 3.2, cq.Vector(x, y, 0.01), cq.Vector(0, 0, -1)))
    # cam-lock groove over each bay mouth (lid underside)
    for y in L.BAY_YS:
        lid = lid.cut(box(-X + 1.0, -X + 9.0, y + 8, y + L.BAY["w"] - 8, -L.LID_T - 0.1, -L.LID_T + 1.4))
    return largest(lid.clean(), "lid")


# ---------------- cassette (cassette frame = B pack frame) ----------------
def build_cassette():
    log("cassette")
    base = BB.shell_base()                      # B v11 shell, 159.8 x 88.8 x 27.2 + bumps
    win, rim, _ = BB.conn_dims()
    xc_face = LB.L / 2
    zc = cassette_conn_z()
    # end-face plug: window + stop lip + rim (plug face PLUG_PROUD out)
    st, lip = LB.SLEEVE_T, LB.STOP_LIP
    back = xc_face + LB.PLUG_PROUD - LB.CONN["plug_depth"]
    base = base.fuse(box(back - lip["t"], xc_face - LB.T + 0.01, -win[1] / 2 - st, win[1] / 2 + st, LB.T - 0.01, zc + win[0] / 2 + st))
    base = base.fuse(box(xc_face - 0.01, xc_face + LB.RIM["proud"], -rim[1] / 2, rim[1] / 2, zc - rim[0] / 2, zc + rim[0] / 2))
    base = base.cut(box(back, xc_face + 2, -win[1] / 2, win[1] / 2, zc - win[0] / 2, zc + win[0] / 2))
    base = base.cut(box(back - lip["t"] - 1, back + 0.01, -win[1] / 2 + lip["w"], win[1] / 2 - lip["w"],
                        zc - win[0] / 2 + lip["w"], zc + win[0] / 2 - lip["w"]))
    # front plate (the visible face in the base's side) with the cam axle hole
    bay_h = L.INNER_Z[1] - L.INNER_Z[0]
    pw, ph = L.BAY["w"] - 0.4, bay_h - 0.4
    plate = box(-LB.L / 2 - L.CASSETTE["plate_t"], -LB.L / 2 + 0.01, -pw / 2, pw / 2, 0.0, ph)
    plate = cq.Workplane().add(plate).edges("|X").fillet(1.0).val()
    base = base.fuse(plate)
    base = base.cut(cq.Solid.makeCylinder(2.2, 6, cq.Vector(-LB.L / 2 - 4, 0, ph - 4.5), cq.Vector(1, 0, 0)))
    return largest(base.clean(), "cassette")


def build_cam():
    """Quarter-turn cam lock (cassette frame): a handle disc on the plate face and a cam blade behind the plate,
    joined by an M4 x 12 screw through the plate. Turned up, the blade sits in the groove in the base lid."""
    x0 = -LB.L / 2 - L.CASSETTE["plate_t"]
    bay_h = L.INNER_Z[1] - L.INNER_Z[0]
    zc = bay_h - 0.4 - 4.5
    handle = cq.Solid.makeCylinder(7.0, 3.0, cq.Vector(x0 - 3.0, 0, zc), cq.Vector(1, 0, 0))
    handle = handle.fuse(box(x0 - 4.5, x0 - 2.9, -6.5, 6.5, zc - 1.5, zc + 1.5))
    handle = handle.cut(cq.Solid.makeCylinder(2.2, 10, cq.Vector(x0 - 6, 0, zc), cq.Vector(1, 0, 0)))
    blade = cq.Solid.makeCylinder(3.5, 3.0, cq.Vector(-LB.L / 2 + 0.3, 0, zc), cq.Vector(1, 0, 0))
    blade = blade.fuse(box(-LB.L / 2 + 0.3, -LB.L / 2 + 3.3, -2.5, 2.5, zc, zc + 6.0))
    blade = blade.cut(cq.Solid.makeCylinder(1.7, 10, cq.Vector(-LB.L / 2 - 1, 0, zc), cq.Vector(1, 0, 0)))
    return largest(handle.clean(), "cam handle"), largest(blade.clean(), "cam blade")


def cassette_to_g(shape, bay_i):
    """Cassette frame -> G: x along +X, front plate at the base's left face, sitting on the bay floor."""
    y = L.BAY_YS[bay_i] + L.BAY["w"] / 2
    x_front = -L.BASE_X + L.CASSETTE["plate_t"]               # plate outer face flush with the left face
    return shape.translate(cq.Vector(x_front + LB.L / 2, y, L.INNER_Z[0]))


# ---------------- prop ----------------
def build_prop():
    """Prop in its own frame: pivot axis at the origin along X, length along +Y."""
    pl, w, t = L.PROP["L"], L.PROP["w"], L.PROP["t"]
    body = cq.Workplane().add(box(-w / 2, w / 2, -6, pl - 10, -t / 2, t / 2)).edges("|X").fillet(3.9).val()
    tongue = cq.Workplane().add(box(-4.6, 4.6, pl - 12, pl + 6, -t / 2, t / 2)).edges("|X").fillet(3.9).val()
    prop = body.fuse(tongue)
    prop = prop.cut(cyl_x(-w, w, 0, 0, L.PROP["pin_d"] / 2 + 0.15))
    prop = prop.cut(cyl_x(-w, w, pl, 0, 3.15))
    return largest(prop.clean(), "prop")


def place_prop(prop, th):
    yp = slider_y(th)
    if yp is None:
        return None, None
    by, bz = L.PROP["pivot_G"]
    sy, sz = d2g_pt(yp, -9.5 - L.RACK["h_pin"], th)
    ang = math.degrees(math.atan2(sz - bz, sy - by))
    return prop.rotate(cq.Vector(), cq.Vector(1, 0, 0), ang).translate(cq.Vector(0, by, bz)), yp


# ---------------- export ----------------
def export(shape, name, stl=True):
    from OCP.ShapeFix import ShapeFix_Shape
    path = STEP_OUT / f"dome_{V}_{name}.step"
    d = A.oriented(shape)
    tries = [d, cq.Shape.cast(d.wrapped.Reversed())]
    f = ShapeFix_Shape(d.wrapped)
    f.Perform()
    tries.append(cq.Shape.cast(f.Shape()))
    for t in tries:
        cq.exporters.export(cq.Workplane().add(t), str(path))
        back = cq.importers.importStep(str(path)).val()
        if back.Volume() > 0 and len(back.Solids()) == 1:
            break
    else:
        raise RuntimeError(f"{name}: STEP re-import failed")
    if stl:
        cq.exporters.export(cq.Workplane().add(back), str(STL_OUT / f"dome_{V}_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    log(f"exported {name} ({back.Volume():.0f} mm3)")
    return back


def main():
    STEP_OUT.mkdir(exist_ok=True)
    STL_OUT.mkdir(exist_ok=True)
    frame_h = build_frame()
    frame = export(A.to_dish(frame_h), "tilt_frame")
    tray = export(build_tray(), "base_tray")
    lid = export(build_lid(), "base_lid")
    cas = export(build_cassette(), "cassette")
    clid = export(BB.lid("plain"), "cassette_lid")
    cam_h, cam_b = build_cam()
    cam_h, cam_b = export(cam_h, "cam_handle"), export(cam_b, "cam_blade")
    prop = export(build_prop(), "prop")
    adapter = cq.importers.importStep(str(STEP_OUT / "dome_A_v41_adapter.step")).val()
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    batt = BB.contents("hub")["battery"]
    for th in (0, 20, 40):
        log(f"assembly {th} deg")
        asm = cq.Assembly(name=f"dome_v50_{th}deg")
        grey = lambda g: cq.Color(g, g, g)  # noqa: E731
        asm.add(cq.Workplane().add(d2g(dish, th)), name="starlink_mini", color=grey(0.85))
        asm.add(cq.Workplane().add(d2g(adapter, th)), name="adapter_v41", color=grey(0.2))
        asm.add(cq.Workplane().add(d2g(frame, th)), name="tilt_frame", color=grey(0.16))
        asm.add(cq.Workplane().add(tray), name="base_tray", color=grey(0.14))
        asm.add(cq.Workplane().add(lid), name="base_lid", color=grey(0.2))
        pr, _ = place_prop(prop, th)
        if pr is not None:
            asm.add(cq.Workplane().add(pr), name="prop", color=grey(0.3))
        for i in range(3):
            asm.add(cq.Workplane().add(cassette_to_g(cas, i)), name=f"cassette_B{i + 1}", color=grey(0.26))
            asm.add(cq.Workplane().add(cassette_to_g(clid, i)), name=f"cassette_B{i + 1}_lid", color=grey(0.3))
            asm.add(cq.Workplane().add(cassette_to_g(cam_h, i)), name=f"cassette_B{i + 1}_cam_handle", color=grey(0.6))
            asm.add(cq.Workplane().add(cassette_to_g(cam_b, i)), name=f"cassette_B{i + 1}_cam_blade", color=grey(0.6))
            asm.add(cq.Workplane().add(cassette_to_g(batt, i)), name=f"B{i + 1}_battery", color=cq.Color(0.2, 0.45, 0.85))
        for zn, z in L.ZONES.items():
            asm.add(cq.Workplane().add(box(*z["box"])), name=f"zone_{zn}", color=cq.Color(0.85, 0.6, 0.1, 0.5))
        asm.save(str(STEP_OUT / f"dome_{V}_assembly_{th}deg.step"))
    log("done")


if __name__ == "__main__":
    main()
