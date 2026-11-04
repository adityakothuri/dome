"""Dome B v11: hub and leaf packs (base + lid), rebuilt parametrically from scripts/layout_B_v11.py.

The v10 scripts were lost; shell numbers follow the v10 STEPs (1.6 walls, 0.3 clearance, 2 x M2.5 in the end zone);
the lid is now a bonded butt joint (layout LID_SEAL), with the end zone lengthened 10 -> 14 mm so a side connector fits on the flat
of the side wall. Built in the pack frame (x along the pack, connector end +x, z up from the floor).

  hub     floor socket (drops onto A's lid plug) + a socket in each long side
  leaf_R  one plug on its +y long side (sits at dish +x); leaf_L is the mirror (plug on -y)

Run: .venv/bin/python scripts/build_B_v11_cq.py   (also importable: build_parts() for the cap/assembly script)
"""
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_B_v11 as B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP_OUT = ROOT / "step"
STL_OUT = ROOT / "stl"
V = "v11"
T0 = time.time()


def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def oriented(s):
    return cq.Shape.cast(s.wrapped.Reversed()) if s.Volume() < 0 else s


def one_solid(s, label):
    sols = sorted((oriented(x) for x in s.Solids()), key=lambda x: -x.Volume())
    for x in sols[1:]:
        log(f"  {label}: dropped a {x.Volume():.3f} mm3 piece")
    return sols[0]


def rounded_box(lx, ly, z0, z1, r, cx=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, 0).rect(lx, ly).extrude(z1 - z0)
            .edges("|Z").fillet(r).val())


def funnel(a, b, depth, normal, centre):
    """45 deg lead-in: a frustum whose mouth is (a + 2 depth) x (b + 2 depth) on the face, closing to a x b
    at `depth` in. normal: '+z'|'-z'|'+y'|'-y' is the outward face normal; centre is on the face."""
    ext = 0.5
    s = (cq.Workplane("XY").rect(a + 2 * (depth + ext), b + 2 * (depth + ext))
         .extrude(depth + ext, taper=45).val().translate(cq.Vector(0, 0, -ext)))
    # built pointing +z into the part from a face at z=0 with outward normal -z
    rot = {"-z": None, "+z": ((1, 0, 0), 180), "+y": ((1, 0, 0), 90), "-y": ((1, 0, 0), -90)}[normal]
    if rot:
        s = s.rotate(cq.Vector(), cq.Vector(*rot[0]), rot[1])
    return s.translate(cq.Vector(*centre))


# ---------- shell ----------
def shell_base():
    L, W, T = B.L, B.W, B.T
    outer = (cq.Workplane("XY").rect(L, W).extrude(B.BASE_TOP).edges("|Z").fillet(B.R_V)
             .faces("<Z").edges().chamfer(B.CH_BED).val())
    cavity = rounded_box(L - 2 * T, W - 2 * T, T, B.BASE_TOP + 1, B.R_V - T)
    base = outer.cut(cavity)
    s = B.SCREW
    for x, y in B.SCREWS:
        base = base.fuse(cq.Solid.makeCylinder(s["boss_r"], s["boss_top"] - T + 0.01, cq.Vector(x, y, T - 0.01)))
    for x, y in B.SCREWS:
        base = base.cut(cq.Solid.makeCylinder(s["pilot_d"] / 2, s["pilot_depth"] + 1,
                                              cq.Vector(x, y, s["boss_top"] - s["pilot_depth"])))
    # spacer bumps on the wall top set the lid's bond line
    bp, wc, ec = B.BUMPS, W / 2 - T / 2, L / 2 - T / 2
    pads = [(x, sy * wc, bp["along"], bp["across"]) for x in bp["xs"] for sy in (1, -1)]
    pads += [(sx * ec, 0.0, bp["across"], bp["along"]) for sx in (1, -1)]
    for x, y, a, b in pads:
        base = base.fuse(box(x - a / 2, x + a / 2, y - b / 2, y + b / 2, B.BASE_TOP - 0.01, B.BASE_TOP + B.BOND))
    return base


def lap_profile(side):
    """Hub lid tongue on the long side `side` (+1 / -1), as a solid along x (45 deg underside, flat top)."""
    lp, W, z1 = B.LAP, B.W, B.H
    z0 = B.BASE_TOP + lp["cl"]
    pts = [(W / 2 - 0.01, z1), (W / 2 + lp["reach"], z1), (W / 2 + lp["reach"], z1 - lp["tip"]),
           (W / 2 + lp["reach"] - (z1 - lp["tip"] - z0), z0), (W / 2 - 0.01, z0)]
    x0, x1 = -B.L / 2 + B.R_V + 1, B.L / 2 - B.R_V - 1
    prof = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline([(side * y, z) for y, z in pts]).close()
    return prof.extrude(x1 - x0).val()


def lap_cut(side):
    """Region removed from a leaf lid's inner edge (side = the leaf's inward side) to clear the hub tongue by LAP cl."""
    lp, W = B.LAP, B.W
    zt = B.BASE_TOP + lp["cl"]                                       # tongue underside bottom
    y_ref = W / 2 - (lp["reach"] - (B.H - lp["tip"] - zt))           # where the slope meets it (leaf frame)
    z0 = zt - lp["cl"] * 2 ** 0.5
    top = B.H + 1.5
    pts = [(W / 2 + 1, z0 - (W / 2 + 1 - y_ref)), (W / 2 + 1, top), (y_ref - (top - z0), top)]
    prof = cq.Workplane("YZ", origin=(-B.L / 2 - 1, 0, 0)).polyline([(side * y, z) for y, z in pts]).close()
    return prof.extrude(B.L + 2).val()


def lid(variant="hub"):
    """variant: 'hub' (tongues on both long edges) or 'leaf_R' (lap cut on the +y edge; leaf_L is its mirror)."""
    L, W, T = B.L, B.W, B.T
    plate = (cq.Workplane("XY").workplane(offset=B.BASE_TOP + B.BOND).rect(L, W).extrude(T).edges("|Z").fillet(B.R_V)
             .faces(">Z").edges().chamfer(B.CH_BED).val())
    part = plate
    s = B.SCREW
    for x, y in B.SCREWS:
        part = part.fuse(cq.Solid.makeCylinder(s["lid_boss_r"], B.BASE_TOP - s["boss_top"] + 0.01,
                                               cq.Vector(x, y, s["boss_top"] + B.BOND)))
    if variant == "hub":
        for side in (1, -1):
            part = part.fuse(lap_profile(side))
    elif variant != "plain":                     # "plain": no hold-down features (v50 cassettes)
        part = part.cut(lap_cut(1))
    for x, y in B.SCREWS:
        part = part.cut(cq.Solid.makeCylinder(s["hole_d"] / 2, B.H - s["boss_top"] + 2, cq.Vector(x, y, s["boss_top"] - 1)))
        r = s["csk_d"] / 2
        part = part.cut(cq.Solid.makeCone(r + 1, 0, r + 1, cq.Vector(x, y, B.H + 1), cq.Vector(0, 0, -1)))
    return one_solid(part.clean(), f"lid {variant}")


# ---------- connector features ----------
def conn_dims():
    c, r, p = B.CONN, B.RIM, B.POCKET
    a, b = c["face_a"], c["face_b"]                      # a along pack x, b across (y or z)
    win = (a + 2 * B.WINDOW_CL, b + 2 * B.WINDOW_CL)     # 8.2 x 20.2
    rim = (a + 2 * (r["width"] + 0.0), b + 2 * r["width"])  # 10.4 x 22.4
    pocket = (rim[0] + 2 * p["cl"], rim[1] + 2 * p["cl"])  # 10.8 x 22.8
    return win, rim, pocket


def hub_features(base):
    T, W, xc = B.T, B.W, B.XC
    win, rim, pocket = conn_dims()
    p = B.POCKET
    sd = B.CONN["socket_depth"]
    # floor socket: sleeve round the window, then pocket + funnel + window from below
    lip = B.STOP_LIP
    base = base.fuse(box(xc - pocket[0] / 2 - 0.2, xc + pocket[0] / 2 + 0.2, -pocket[1] / 2 - 0.1, pocket[1] / 2 + 0.1,
                         T - 0.01, p["depth"] + sd + lip["t"]))
    for side in (1, -1):
        y_in = side * (W / 2 - T)
        # sleeve: from the inner wall face to the back of the socket body (pocket floor - socket depth)
        y_back = side * (W / 2 - p["depth"] - sd - lip["t"])
        ya, yb = sorted((y_in + side * 0.01, y_back))
        base = base.fuse(box(xc - pocket[0] / 2 - 0.3, xc + pocket[0] / 2 + 0.3, ya, yb,
                             T - 0.01, B.ZC_SIDE + pocket[1] / 2 + 0.3))      # down to the floor: no sliver
    # cuts
    base = base.cut(box(xc - pocket[0] / 2, xc + pocket[0] / 2, -pocket[1] / 2, pocket[1] / 2, -1, p["depth"]))
    base = base.cut(funnel(pocket[0], pocket[1], B.FUNNEL_BOTTOM, "-z", (xc, 0, 0)))
    base = base.cut(box(xc - win[0] / 2, xc + win[0] / 2, -win[1] / 2, win[1] / 2, -1, p["depth"] + sd))
    base = base.cut(box(xc - win[0] / 2 + lip["w"], xc + win[0] / 2 - lip["w"], -win[1] / 2 + lip["w"], win[1] / 2 - lip["w"],
                        -1, p["depth"] + sd + lip["t"] + 1))
    for side in (1, -1):
        y_face = side * W / 2
        ya, yb = sorted((y_face + side * 1, y_face - side * p["depth"]))
        base = base.cut(box(xc - pocket[0] / 2, xc + pocket[0] / 2, ya, yb,
                            B.ZC_SIDE - pocket[1] / 2, B.ZC_SIDE + pocket[1] / 2))
        base = base.cut(funnel(pocket[0], pocket[1], B.FUNNEL_SIDE, "+y" if side > 0 else "-y", (xc, y_face, B.ZC_SIDE)))
        ya, yb = sorted((y_face + side * 1, y_face - side * (p["depth"] + sd)))
        base = base.cut(box(xc - win[0] / 2, xc + win[0] / 2, ya, yb, B.ZC_SIDE - win[1] / 2, B.ZC_SIDE + win[1] / 2))
        ya, yb = sorted((y_face + side * 1, y_face - side * (p["depth"] + sd + lip["t"] + 1)))
        base = base.cut(box(xc - win[0] / 2 + lip["w"], xc + win[0] / 2 - lip["w"], ya, yb,
                            B.ZC_SIDE - win[1] / 2 + lip["w"], B.ZC_SIDE + win[1] / 2 - lip["w"]))
    return base


def leaf_features(base):
    """leaf_R: plug on the +y long side."""
    T, W, xc = B.T, B.W, B.XC
    win, rim, _ = conn_dims()
    st = B.SLEEVE_T
    lip = B.STOP_LIP
    y_face, y_in = W / 2, W / 2 - T
    y_back = y_face + B.PLUG_PROUD - B.CONN["plug_depth"]                    # back of the plug body
    base = base.fuse(box(xc - win[0] / 2 - st, xc + win[0] / 2 + st, y_back - lip["t"], y_in + 0.01,
                         T - 0.01, B.ZC_SIDE + win[1] / 2 + st))                # down to the floor: no sliver
    frame = box(xc - rim[0] / 2, xc + rim[0] / 2, y_face - 0.01, y_face + B.RIM["proud"],
                B.ZC_SIDE - rim[1] / 2, B.ZC_SIDE + rim[1] / 2)
    base = base.fuse(frame)
    base = base.cut(box(xc - win[0] / 2, xc + win[0] / 2, y_back, y_face + 2,
                        B.ZC_SIDE - win[1] / 2, B.ZC_SIDE + win[1] / 2))
    base = base.cut(box(xc - win[0] / 2 + lip["w"], xc + win[0] / 2 - lip["w"], y_back - lip["t"] - 1, y_back + 0.01,
                        B.ZC_SIDE - win[1] / 2 + lip["w"], B.ZC_SIDE + win[1] / 2 - lip["w"]))
    return base


# ---------- inside parts (for the assembly and audit) ----------
def contents(variant):
    c, xc = B.CONN, B.XC
    a, b = c["face_a"], c["face_b"]
    x0, x1 = B.X_BATT
    zb = B.T + B.CL
    batt = (cq.Workplane("XY").workplane(offset=zb).center((x0 + x1) / 2, 0).rect(x1 - x0, B.BATT["w"])
            .extrude(B.BATT["t"]).edges("|Z").fillet(B.BATT["r"]).val())
    out = {"battery": batt,
           "fuse_zone": box(*B.FUSE_ZONE["box"])}
    p = B.POCKET["depth"]
    if variant == "hub":
        out["socket_floor"] = box(xc - a / 2, xc + a / 2, -b / 2, b / 2, p, p + c["socket_depth"])
        for side, nm in ((1, "socket_py"), (-1, "socket_my")):
            ya, yb = sorted((side * (B.W / 2 - p), side * (B.W / 2 - p - c["socket_depth"])))
            out[nm] = box(xc - a / 2, xc + a / 2, ya, yb, B.ZC_SIDE - b / 2, B.ZC_SIDE + b / 2)
    else:
        yf = B.W / 2 + B.PLUG_PROUD
        out["plug"] = box(xc - a / 2, xc + a / 2, yf - c["plug_depth"], yf, B.ZC_SIDE - b / 2, B.ZC_SIDE + b / 2)
    return out


def mirror_y(s):
    return oriented(s.mirror("XZ"))


def build_parts():
    log("B shell")
    sb = shell_base()
    parts = {"hub_lid": lid("hub")}
    leaf_lid = lid("leaf_R")
    parts["leaf_R_lid"] = leaf_lid
    parts["leaf_L_lid"] = one_solid(mirror_y(leaf_lid), "leaf L lid")
    parts["hub_base"] = one_solid(hub_features(sb).clean(), "hub base")
    leaf = one_solid(leaf_features(sb).clean(), "leaf base")
    parts["leaf_R_base"] = leaf
    parts["leaf_L_base"] = one_solid(mirror_y(leaf), "leaf L base")
    inside = {"hub": contents("hub"), "leaf_R": contents("leaf")}
    inside["leaf_L"] = {k: mirror_y(v) for k, v in inside["leaf_R"].items()}
    return parts, inside


def export(shape, name, stl=True):
    from OCP.ShapeFix import ShapeFix_Shape
    path = STEP_OUT / f"dome_B_{V}_{name}.step"

    def fixed(x):
        f = ShapeFix_Shape(x.wrapped)
        f.Perform()
        return cq.Shape.cast(f.Shape())

    d = oriented(shape)
    for attempt in (d, cq.Shape.cast(d.wrapped.Reversed()), fixed(d)):
        cq.exporters.export(cq.Workplane().add(attempt), str(path))
        back = cq.importers.importStep(str(path)).val()
        if back.Volume() > 0 and len(back.Solids()) == 1:
            break
    else:
        raise RuntimeError(f"{name}: STEP re-import gives {len(back.Solids())} solids, volume {back.Volume():.1f}")
    if stl:
        cq.exporters.export(cq.Workplane().add(back), str(STL_OUT / f"dome_B_{V}_{name}.stl"),
                            tolerance=0.02, angularTolerance=0.1)
    log(f"exported {name} ({back.Volume():.0f} mm3, re-import checked)")
    return back


def main():
    STEP_OUT.mkdir(exist_ok=True)
    STL_OUT.mkdir(exist_ok=True)
    parts, _ = build_parts()
    for name, s in parts.items():
        export(s, name)
    log("done")


if __name__ == "__main__":
    main()
