"""TEDx build (TEDX_DESIGN.md): reads tedx/layout.json only; builds the angular A, ears, wings, well cover and kickstand,
runs every check, writes STEPs, print STLs, renders, a 3-view and the reports.

Geometry style (user 10 Nov): no rounds. Plan corners and back edges are 45-degree chamfers; every chamfer is sized
automatically to the largest value the parts inside allow (wall + clearance), capped for a consistent look.
Run: .venv/bin/python scripts/tedx_layout.py && .venv/bin/python scripts/tedx_build.py
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq
import numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import product_rev14 as PR  # noqa: E402  (helpers only: heightfield, tube, render)

ROOT = PR.ROOT
LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, Dv = LAY["params"], LAY["derived"]
PR.D["FLOOR"] = P["FLOOR"]
IMG = ROOT / "reports" / "tedx" / "img"
STEP = ROOT / "step" / "tedx"
STL = ROOT / "stl" / "print" / "tedx"
z = PR.z
boxsolid, W = PR.boxsolid, PR.W
SOLIDS = {}
K2 = 2 - math.sqrt(2)


def one(w, name):
    sol = w.solids().vals() if isinstance(w, cq.Workplane) else w.Solids()
    SOLIDS[name] = len(sol)
    return sol[0] if len(sol) == 1 else cq.Compound.makeCompound(sol)


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


# ---------------- polygon tools (plan outlines, CCW) ----------------
def area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def ccw(pts):
    return pts if area(pts) > 0 else pts[::-1]


def edges(pts):
    out = []
    for i in range(len(pts)):
        a, b = np.array(pts[i], float), np.array(pts[(i + 1) % len(pts)], float)
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([u[1], -u[0]])          # outward for CCW
        out.append((a, b, u, n))
    return out


def convex_at(pts, i):
    a, b, c = np.array(pts[i - 1]), np.array(pts[i]), np.array(pts[(i + 1) % len(pts)])
    v1, v2 = b - a, c - b
    return v1[0] * v2[1] - v1[1] * v2[0] > 0


def chamfer_corners(pts, cs):
    """replace corner i by two points c_i along its two edges"""
    out = []
    n = len(pts)
    for i in range(n):
        c = cs.get(i, 0.0)
        p = np.array(pts[i], float)
        if c <= 1e-6:
            out.append(tuple(p))
            continue
        a, b = np.array(pts[i - 1], float), np.array(pts[(i + 1) % n], float)
        out.append(tuple(p + (a - p) / np.linalg.norm(a - p) * c))
        out.append(tuple(p + (b - p) / np.linalg.norm(b - p) * c))
    return out


def round_corners(pts, rs, n=6):
    """replace corner i by an n-segment arc of radius rs[i] tangent to its two edges (plan fillet as a fine polyline:
    every polygon tool here keeps working, and at 0.2 mm layers a 1.5 mm chord is a smooth round)"""
    out = []
    m = len(pts)
    for i in range(m):
        R = rs.get(i, 0.0)
        p = np.array(pts[i], float)
        if R <= 1e-6:
            out.append(tuple(p))
            continue
        a, b = np.array(pts[i - 1], float), np.array(pts[(i + 1) % m], float)
        ua, ub = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        th = math.acos(float(np.clip(np.dot(ua, ub), -1, 1)))          # interior angle
        T = R / math.tan(th / 2)
        bis = (ua + ub) / np.linalg.norm(ua + ub)
        C = p + bis * (R / math.sin(th / 2))
        p0, p1 = p + ua * T, p + ub * T
        a0 = math.atan2(p0[1] - C[1], p0[0] - C[0])
        a1 = math.atan2(p1[1] - C[1], p1[0] - C[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            t = a0 + da * k / n
            out.append((float(C[0] + R * math.cos(t)), float(C[1] + R * math.sin(t))))
    return out


def dist2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def offset(pts, t):
    """inset every edge by t and re-intersect neighbours (works for the simple polygons here)"""
    E = edges(pts)
    lines = [(a - t * n, u) for a, b, u, n in E]
    out = []
    for i in range(len(lines)):
        p1, u1 = lines[i - 1]
        p2, u2 = lines[i]
        M = np.array([u1, -u2]).T
        if abs(np.linalg.det(M)) < 1e-9:
            out.append(tuple(p2))
            continue
        s = np.linalg.solve(M, p2 - p1)
        out.append(tuple(p1 + s[0] * u1))
    return out


def prism(pts, f0, f1):
    return cq.Workplane("XY").workplane(offset=z(f1)).polyline([tuple(map(float, p)) for p in pts]).close().extrude(f1 - f0).val()


def prism_in(pts, t, f0, f1):
    """prism of the polygon inset by t with OCC's 2D offset (sharp mitres, short edges handled)"""
    w = cq.Workplane("XY").workplane(offset=z(f1)).polyline([tuple(map(float, p)) for p in pts]).close().offset2D(-t, "intersection")
    return w.extrude(f1 - f0).val()


def back_chamfer_cut(solid, pts, top, cmap, ext_mask):
    """cut a 45-degree chamfer of size cmap[i] along plan edge i at height `top`. Edges are extended past convex
    corners only, so the half-spaces meet as clean mitres."""
    E = edges(pts)
    for i, (a, b, u, n) in enumerate(E):
        c = cmap.get(i, 0.0)
        if c <= 1e-6:
            continue
        e0 = 30.0 if ext_mask[i][0] else 0.0
        e1 = 30.0 if ext_mask[i][1] else 0.0
        A0, B0 = a - u * e0, b + u * e1
        L = np.linalg.norm(B0 - A0)
        quad = [(-c, top), (25.0, top - c - 25.0), (25.0, top + 25.0), (-c, top + 25.0)]
        # local frame: x' along u, y' along n, height f -> z
        pts3 = [cq.Vector(A0[0] + s * n[0], A0[1] + s * n[1], z(f)) for s, f in quad]
        wire = cq.Wire.makePolygon(pts3 + [pts3[0]])
        face = cq.Face.makeFromWires(wire)
        cutter = cq.Solid.extrudeLinear(face, cq.Vector(u[0] * L, u[1] * L, 0))
        solid = solid.cut(cutter)
    return solid


def ext_mask(pts):
    n = len(pts)
    return [(convex_at(pts, i), convex_at(pts, (i + 1) % n)) for i in range(n)]


# ---------------- chamfer sizing from the parts inside ----------------
def box_gap_to_edge(box, a, b, u, n, t):
    """gap from the inner face (outer edge line inset t) to the box, and whether the box faces this edge"""
    corners = [(box[0], box[2]), (box[1], box[2]), (box[1], box[3]), (box[0], box[3])]
    proj = [np.dot(np.array(c) - a, u) for c in corners]
    L = np.linalg.norm(b - a)
    if max(proj) < -1.0 or min(proj) > L + 1.0:
        return None
    s = max(np.dot(np.array(c) - a, n) for c in corners)     # most outward point (<= 0 inside)
    return (-s) - t


def max_back_chamfer(pts, boxes, t, top_in, margin):
    E = edges(pts)
    out = {}
    for i, (a, b, u, n) in enumerate(E):
        lim = 1e9
        for bx in boxes:
            g = box_gap_to_edge(bx, a, b, u, n, t)
            if g is None:
                continue
            lim = min(lim, g + (top_in - bx[5]) - margin)
        out[i] = lim + t * K2
    return out


def max_plan_chamfer(pts, i, boxes, t, margin):
    E = edges(pts)
    _, _, u1, n1 = E[i - 1]
    _, _, u2, n2 = E[i]
    V = np.array(pts[i], float)
    lim = 1e9
    for bx in boxes:
        corners = [(bx[0], bx[2]), (bx[1], bx[2]), (bx[1], bx[3]), (bx[0], bx[3])]
        g = min((-np.dot(np.array(c) - V, n1) - t) + (-np.dot(np.array(c) - V, n2) - t) for c in corners)
        lim = min(lim, g - margin)
    return lim + t * K2


DISH_SHIFTS = []          # (vector, dish half translated by it)
DISH_R = []
DISH_LOG = []


def _vol_common(a, b):
    v = 0.0
    for kw in ({}, {"tol": 1e-4}):
        try:
            v = max(v, a.intersect(b, **kw).Volume())
        except Exception:
            pass
    return v


def _cut_best(solid, tool):
    """OCC's cut is sometimes a silent no-op on these shells: try exact and fuzzy, keep the valid result that removed most"""
    best = solid
    for kw in ({}, {"tol": 1e-4}, {"tol": 1e-3}):
        try:
            r = solid.cut(tool, **kw)
        except Exception:
            continue
        if r.isValid() and 0 < r.Volume() < best.Volume() - 1e-6 and r.Volume() > 0.5 * solid.Volume():
            best = r
    return best


def dish_clear(solid, name=""):
    """clearance to the dish in EVERY direction, not only above it: without this the shells touch the dish's steep flank
    walls and the undersides of its lips with 0.00 mm (found with Fusion's measure tool, 10 Nov), and a printed part
    that is 0.2 mm fat would not slide on. Same idea as v41's 26-direction cut. Every direction is PROVEN afterwards:
    the dish moved 0.75 x the clearance that way must not touch the part; if it does, the cut is retried at other offsets."""
    dish = DISH_R[0]
    for v, t in DISH_SHIFTS:
        solid = _cut_best(solid, t)
    for v, t in DISH_SHIFTS:
        probe = dish.translate(cq.Vector(*[c * 0.75 for c in v]))
        left = _vol_common(solid, probe)
        tries = 0
        while left > 0.05 and tries < 4:
            for f in ((0.5, 1.0), (0.35, 0.7, 1.05), (0.25, 0.5, 0.75, 1.1), (0.2, 0.4, 0.6, 0.8, 1.15))[tries]:
                solid = _cut_best(solid, dish.translate(cq.Vector(*[c * f for c in v])))
            left = _vol_common(solid, probe)
            tries += 1
        if tries or left > 0.05:
            DISH_LOG.append((name, [round(c, 2) for c in v], tries, round(left, 2)))
    return solid


# ---------------- shells ----------------
def shell_part(name, pts, top, wall, lid, cav_f0, boxes, dish_r, cplan, cback, hf=True, top_wall=None):
    """outer faceted prism cut by the dish; cavity = inset polygon with matching inner chamfers; returns (outer, cavity)"""
    # 16 Nov: the wing starts at 0.52, just above the dish cut's 0.5 over the recess floor. At 0.4 that area sat 0.1 mm above the wing's
    # bed face, the slicer dropped it from layer 1 and printed 2180 mm2 of the underside as a bridge in the air on layer 2.
    outer = prism(pts, 0.52 if name == "B" else 0.4, top)        # nothing below the recess floor (0.4: avoids the coplanar recess floor): no divot fill, nothing hanging below the dish edge
    outer = back_chamfer_cut(outer, pts, top, {i: cback for i in range(len(pts))}, ext_mask(pts))
    outer = dish_clear(outer.cut(dish_r).cut(dish_r.translate(cq.Vector(0, 0, -0.5))), name)
    ipts = offset(pts, wall)
    if top_wall is not None:      # thicker wall on the top (+y) edge
        ipts = [(x, min(y, top_wall)) for x, y in ipts]
    cav = prism(ipts, cav_f0, top - lid)
    cin = max(cback - wall * K2, 0.0)
    cav = back_chamfer_cut(cav, ipts, top - lid, {i: cin for i in range(len(ipts))}, ext_mask(ipts))
    return outer, cav, ipts


def seal_parts(pts, wall, band_in, split):
    """inner rim band (adds wall), cord groove (cut from the base) and lid tongue, all following the faceted outline"""
    S = P["SEAL"]
    band = prism(offset(pts, wall - 0.01), split - S["band"], split).cut(prism(offset(pts, wall + band_in), split - S["band"] - 1, split + 1))
    gw0 = (wall + band_in - S["groove_w"]) / 2
    groove = prism(offset(pts, gw0), split - S["groove_d"], split + 0.5).cut(prism(offset(pts, gw0 + S["groove_w"]), split - S["groove_d"] - 1, split + 1))
    tw0 = gw0 + (S["groove_w"] - S["tongue_w"]) / 2
    tongue = prism(offset(pts, tw0), split - S["tongue_h"], split).cut(prism(offset(pts, tw0 + S["tongue_w"]), split - 2, split + 1))
    return band, groove, tongue, gw0


def boss_pair(x, y, f_lo, split, f_hi, d_out, hole, wall_dir, screw, back_face=None):
    """base boss (insert) + lid column (clearance + counterbore / countersink) at (x, y); wall_dir = vector to the
    nearest wall so the boss merges with it"""
    r, ext = d_out / 2, 6.0
    bx = [x - r if wall_dir[0] == 0 else (x if wall_dir[0] > 0 else x - ext), x + r if wall_dir[0] == 0 else (x + ext if wall_dir[0] > 0 else x),
          y - r if wall_dir[1] == 0 else (y if wall_dir[1] > 0 else y - ext), y + r if wall_dir[1] == 0 else (y + ext if wall_dir[1] > 0 else y)]
    base = cq.Solid.makeCylinder(r, split - f_lo, cq.Vector(x, y, z(split))).fuse(boxsolid(bx + [f_lo, split]))
    if hole:      # insert hole 4.0 x 7 + 3.2 tip clearance below it
        base = base.cut(cq.Solid.makeCylinder(2.0, 7.0, cq.Vector(x, y, z(split)))).cut(cq.Solid.makeCylinder(1.6, 11.0, cq.Vector(x, y, z(split))))
    col = cq.Solid.makeCylinder(r, f_hi - split, cq.Vector(x, y, z(f_hi))).fuse(boxsolid(bx + [split, f_hi]))
    return base, col


def screw_cuts(x, y, f_top, f_split, kind):
    """through hole 3.4 from the back face down to the split + counterbore (button) or 90-degree countersink (CSK)"""
    cut = cq.Solid.makeCylinder(1.7, f_top - f_split + 0.5, cq.Vector(x, y, z(f_top + 0.1)))
    if kind == "button":
        cut = cut.fuse(cq.Solid.makeCylinder(3.25, 2.0, cq.Vector(x, y, z(f_top + 0.1))))
    else:
        cut = cut.fuse(cq.Solid.makeCone(3.4, 1.7, 1.75, cq.Vector(x, y, z(f_top + 0.05))))
    return cut


# ---------------- build ----------------
def main():
    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    dish_r = d.intersect(cq.Solid.makeBox(160, 320, 60, cq.Vector(0, -160, -40)))
    dc, dg = P["PRINT"].get("dish_clr", 0.4), P["PRINT"].get("dish_clr", 0.4) * 0.7071
    for v_ in [(dc, 0, 0), (-dc, 0, 0), (0, dc, 0), (0, -dc, 0), (0, 0, dc), (dg, 0, dg), (-dg, 0, dg), (dg, 0, -dg), (-dg, 0, -dg),
               (0, dg, dg), (0, -dg, dg), (0, dg, -dg), (0, -dg, -dg)]:
        DISH_SHIFTS.append((v_, dish_r.translate(cq.Vector(*v_))))
    DISH_R.append(dish_r)
    A, TOP, a_bot, ytop = Dv["A_HALF"], Dv["TOP"], Dv["a_bot"], P["Y_TOP"]
    Wl, Lid, WB = P["WALL"], P["LID"], P["WALL_B"]
    WT, SPLIT, WSPLIT, top_in = Dv["WT"], Dv["SPLIT"], Dv["W_SPLIT"], Dv["top_in"]
    CH = P["CH"]
    mg = CH["margin"]
    AC = {k: v for k, v in LAY["A"].items()}
    BC = {k: v for k, v in LAY["B"].items()}
    rows = []

    # ---------- A outline (right half used for the dish cut, mirrored) ----------
    A_pts0 = ccw([(-A, a_bot), (A, a_bot), (A, ytop), (-A, ytop)])
    A_inside = [v["box"] for k, v in AC.items() if v["kind"] in ("part", "zone", "access") and k not in ("starlink_well", "well_cover", "dc_slot")
                and not k.startswith("port_")]      # lid-screw bosses merge with the wall: they never limit a chamfer
    cpA = {i: min(CH["plan_small"], max_plan_chamfer(A_pts0, i, A_inside, Wl, mg)) for i in range(4)}
    # A's top corners carry the ears (no chamfer there); bottom corners chamfered
    for i, p in enumerate(A_pts0):
        if abs(p[1] - ytop) < 1e-6:
            cpA[i] = 0.0
    RM = CH.get("plan_round_max", 7.0)
    rA = {}
    for i, p in enumerate(A_pts0):                    # fillet R = 1.707 x the chamfer leg clears the same inner corner
        if abs(p[1] - ytop) > 1e-6:
            rA[i] = round(max(0.0, min(RM, 1.707 * max_plan_chamfer(A_pts0, i, A_inside, Wl + P["SEAL"]["band_in_A"], mg))), 1)
    use_round_A = all(r >= 5.0 for r in rA.values())  # the 3.4 mm seal band needs R > 3.4 to offset cleanly
    A_pts = round_corners(A_pts0, rA) if use_round_A else chamfer_corners(A_pts0, cpA)
    cbA = max_back_chamfer(A_pts, A_inside, Wl, top_in, mg)
    # ---------- wing outline (right) ----------
    EW, TY, SE = P["EAR_W"], P["TY"], P["SEAM"]
    wx0, wx1 = Dv["wing_x"]
    nx = A + EW + SE
    B_pts0 = ccw([(wx0, a_bot), (wx1, a_bot), (wx1, ytop), (nx, ytop), (nx, TY - SE), (wx0, TY - SE)])
    B_inside = [v["box"] for k, v in BC.items() if v["kind"] != "printed"]
    w_top_in = WT - WB
    cpB = {}
    for i, p in enumerate(B_pts0):
        if abs(p[0] - wx1) < 1e-6 and abs(p[1] - ytop) < 1e-6:
            cpB[i] = round(min(CH["wing_facet_max"], wx1 - nx - 8.0, max_plan_chamfer(B_pts0, i, B_inside, WB + 1.4, mg)), 1)   # keep an 8 mm top edge
        elif abs(p[0] - wx1) < 1e-6:
            cpB[i] = round(min(CH["plan_small"], max_plan_chamfer(B_pts0, i, B_inside, WB + 1.4, mg)), 1)   # + the seal band
    B_ch = chamfer_corners(B_pts0, cpB)
    # soften: round the bottom-outer corner instead of chamfering it, and blend the two ends of the big facet
    rB0 = {}
    for i, p in enumerate(B_pts0):
        if abs(p[0] - wx1) < 1e-6 and abs(p[1] - ytop) > 1e-6:
            rB0[i] = round(max(0.0, min(RM, 1.707 * max_plan_chamfer(B_pts0, i, B_inside, WB + 1.4, mg))), 1)
    if rB0 and min(rB0.values()) >= 4.5:
        B_ch = chamfer_corners(B_pts0, {i: c for i, c in cpB.items() if i not in rB0})
        B_ch = round_corners(B_ch, {j: rB0[i] for i in rB0 for j, q in enumerate(B_ch) if dist2(q, B_pts0[i]) < 1e-9})
    Tf = CH.get("facet_blend_T", 6.0)
    fidx = {}
    for j, q in enumerate(B_ch):                      # the facet's two end points: both lie on the top or outer edge, off a corner
        a_, b_ = B_ch[j - 1], B_ch[(j + 1) % len(B_ch)]
        la, lb = math.dist(q, a_), math.dist(q, b_)
        on_top, on_out = abs(q[1] - ytop) < 1e-6 and q[0] > nx + 1, abs(q[0] - wx1) < 1e-6 and q[1] > ytop - 60
        diag = max(cpB.values()) > 10 and (abs(la - max(cpB.values()) * math.sqrt(2)) < 1e-3 or abs(lb - max(cpB.values()) * math.sqrt(2)) < 1e-3)
        if (on_top or on_out) and diag:
            fidx[j] = Tf * math.tan(math.radians(67.5))
    B_pts = round_corners(B_ch, fidx)
    cbB = max_back_chamfer(B_pts, B_inside, WB, w_top_in, mg)
    # one back chamfer for every exposed back edge (consistent look), as large as the tightest edge allows
    cb = round(max(CH["back_min"], min(CH["back_max"], min(cbA.values()), min(cbB.values()))), 2)
    rows.append(("chamfers", "sizes", cb >= CH["back_min"],
                 f"back edges {cb} mm everywhere; A corners {sorted(set(round(float(v), 1) for v in cpA.values()))}; wing corners {sorted(round(float(v), 1) for v in cpB.values())}"))

    # ---------- A shell ----------
    right = cq.Solid.makeBox(400, 600, 300, cq.Vector(0, -400, -200))
    outerA, cavA, A_in = shell_part("A", A_pts, TOP, Wl, Lid, -5.0, A_inside, dish_r, cpA, cb, top_wall=Dv["yt_in"])
    outerA, cavA = outerA.intersect(right), cavA.intersect(right)
    cols, _ = PR.hf_columns(0.0, A + 2, a_bot - 2, ytop + 2, r=3.0, add=3.5)
    cavA = cavA.cut(*cols.Solids()).cut(boxsolid([-1, A + 1, a_bot - 1, ytop + 1, -10, P["FLOOR"]])).cut(dish_r)
    shellA = outerA.cut(cavA)
    band, groove, tongue, gA = seal_parts(A_pts, Wl, P["SEAL"]["band_in_A"], SPLIT)
    for k in ("pack_AR", "pack_AL"):                                  # the band's corner facet yields 0.3 to the packs
        b = AC[k]["box"]
        band = band.cut(boxsolid([b[0] - 0.3, b[1] + 0.3, b[2] - 0.3, b[3] + 0.3, b[4], b[5] + 1]))
    shellA = shellA.fuse(band.intersect(right).cut(dish_r))
    hi = boxsolid([-1, 400, a_bot - 50, ytop + 50, SPLIT, TOP + 30])
    lidA, baseA = shellA.intersect(hi), shellA.cut(hi)
    baseA = baseA.cut(groove.intersect(right))
    lidA = lidA.fuse(tongue.intersect(right))
    adA = baseA.intersect(boxsolid([0, A, a_bot, ytop, -1, 3.0]))
    baseA = baseA.cut(boxsolid([0, A, a_bot, ytop, -1, 3.0]))
    # ears (right), part of A's base
    ear_pts = ccw([(A - 3.0, TY), (A + EW, TY), (A + EW, ytop), (A - 3.0, ytop)])
    ear = prism(ear_pts, 0.4, WT)
    # the ear's faces all meet the wing or A: no chamfers
    ear = dish_clear(ear.cut(dish_r).cut(dish_r.translate(cq.Vector(0, 0, -0.5))), "ear")
    ppf = Dv["ppf"]
    ec = A + EW / 2
    pocket = boxsolid([A - 2.4, A + EW - 2.0, TY + 2.0, ytop - 2.0, ppf - 1.0, WT - 2.0])
    ear = ear.cut(pocket)
    pc = Dv["pp_c"]
    ear = ear.cut(boxsolid([pc - 4.4, pc + 4.4, TY - 1, TY + 3, ppf - 0.2, ppf + 16.0]))          # Powerpole window
    lg = Dv["leg"]
    fl_ = lg["fixed_leaf"]
    pad = boxsolid([fl_[0], fl_[1], fl_[2], fl_[3], WT - 0.01, fl_[4]])                          # pad under the fixed leaf
    ear = ear.fuse(pad)
    yy = lg["knuckle"][0] + lg["leaf_holes"][1]
    for xx in lg["leaf_holes"][0]:                                                               # leaf screws + captured nuts
        ear = ear.cut(cq.Solid.makeCylinder(2.25, 12, cq.Vector(xx, yy, z(fl_[4] + 0.1))))
        ear = ear.cut(cq.Workplane("XY").polygon(6, 8.1).extrude(3.0).translate((xx, yy, z(WT - 2.0 + 3.0))).val())   # 2.5 mm skin over the nut (FEA ear_pry); M4 x 8 still has 2.5 mm in the nut
    fing = Dv["finger"]
    finger = boxsolid(fing).cut(cq.Solid.makeCylinder(2.0, 7.0, cq.Vector(Dv["lock"]["x"], Dv["lock"]["y"], z(fing[5])))) \
        .cut(cq.Solid.makeCylinder(1.6, 10.5, cq.Vector(Dv["lock"]["x"], Dv["lock"]["y"], z(fing[5]))))
    ear = ear.fuse(finger)
    ear = ear.intersect(boxsolid([A - 0.01, A + EW + 0.01, TY - P["SLIDE"] - 1, ytop + 1, -10, WT + 10]))
    baseA = baseA.fuse(ear)
    baseA = baseA.cut(boxsolid([A - 3.0, A + 0.5, TY + 2.0, -8.0, ppf, min(WT - 2.0, ppf + 20.0)]))  # A wall opens into the ear
    # lid bosses (A)
    for k, (x, y) in enumerate(Dv["A_bosses"]):
        if x < 0:
            continue
        wd = (0, 1) if y > -100 else (0, -1)
        bb, colm = boss_pair(x, y, SPLIT - 12.0, SPLIT, top_in + 0.01, 7.5, True, wd, "button")
        baseA = baseA.fuse(bb.intersect(right))
        lidA = lidA.fuse(colm.intersect(right))
    # Pi posts (2.5 tall, 4.0 holes for M2.5 x 4 inserts)
    pi = AC["pi_stack"]["box"]
    mir = lambda s: s.mirror("YZ")
    baseA = baseA.fuse(mir(baseA))
    # Pi posts, added after the mirror because they are not symmetric (12 Nov): the NVMe Base's bolts enter from below, so only one
    # diagonal can be screwed down (4.0 hole, M2.5 x 4 insert); the other diagonal's posts are pockets for the bolt heads
    PKT = P["PI_POCKET"]
    ptop = P["FLOOR"] + P["PI_POSTS"]
    for (px, py) in Dv["pi_insert"]:
        baseA = baseA.fuse(cq.Solid.makeCylinder(3.2, P["PI_POSTS"] + 0.5, cq.Vector(px, py, z(ptop)))).cut(cq.Solid.makeCylinder(2.0, 4.5, cq.Vector(px, py, z(ptop + 0.01))))
    for (px, py) in Dv["pi_pocket"]:
        baseA = baseA.fuse(cq.Solid.makeCylinder(PKT["od"] / 2, P["PI_POSTS"] + 0.5, cq.Vector(px, py, z(ptop)))).cut(cq.Solid.makeCylinder(PKT["d"] / 2, PKT["depth"], cq.Vector(px, py, z(ptop + 0.01))))
    baseA = baseA.cut(groove)                            # the lid-screw bosses were fused across the cord groove (Fusion: base / lid 9 mm3): cut it again
    pka = AC["pack_AR"]["box"]                               # relief over each pack: takes a pack LID_RELIEF_A taller than the gap allows
    lidA = lidA.cut(boxsolid([pka[0] - 0.9, pka[1] + 0.3, pka[2] - 0.3, pka[3] + 2.0, top_in - 0.05, top_in + P["LID_RELIEF_A"]]))
    lidA = lidA.fuse(mir(lidA))
    adA = adA.fuse(mir(adA))
    # printed relay cradle (TEDX_DESIGN 6.2): rails + wall grow from the floor, right side only
    for k_, v_ in AC.items():
        if k_.startswith("shelf_"):
            sh_ = dish_clear(boxsolid(v_["box"]).cut(dish_r).cut(dish_r.translate(cq.Vector(0, 0, -0.5))))
            baseA = baseA.fuse(sh_)
    # ---- v41 interface graft: latch arms + teeth + key channels (adapter), nose blocks (base), arm reliefs ----
    V = P["V41"]
    v41a = cq.importers.importStep(str(ROOT / V["adapter"])).val()
    v41b = cq.importers.importStep(str(ROOT / V["base"])).val()
    out41 = prism(V["outline"], -3.0, 3.0)
    Aprism = prism(A_pts, -3.0, 3.0)
    adA = adA.cut(out41).fuse(v41a.intersect(Aprism))
    for sx in (1, -1):
        k0, k1 = sorted([sx * V["key_x"][0], sx * V["key_x"][1]])
        adA = adA.cut(boxsolid([k0, k1, a_bot - 1.0, -148.0, 0.0, V["key_depth"] + 0.4]))       # key channel to A's bottom edge
        n0, n1 = sorted([sx * V["nose_x"][0], sx * V["nose_x"][1]])
        baseA = baseA.fuse(v41b.intersect(boxsolid([n0, n1, V["nose_y"][0], V["nose_y"][1], -5.0, 40.0])))
        ar = V["arm"]
        a0, a1 = sorted([sx * (ar[0] - 1.0), sx * (ar[1] + 1.0)])
        baseA = baseA.fuse(boxsolid([a0, a1, ar[2] - 1.0, ar[3] + 1.0, P["FLOOR"] - 0.01, P["FLOOR"] + 2.0]))   # pad keeps 2 mm over the relief
        baseA = baseA.cut(boxsolid([a0, a1, ar[2] - 1.0, ar[3] + 1.0, 3.0 - 0.01, 3.0 + V["relief"]]))
    key41 = cq.importers.importStep(str(ROOT / V["key"])).val()
    ext = a_bot - (-149.0)
    keep = key41.intersect(boxsolid([-60, 60, -150.0, 20, -5, 10]))
    grip = key41.intersect(boxsolid([-60, 60, -200, -150.0, -5, 10])).translate(cq.Vector(0, ext, 0))
    slab = key41.intersect(boxsolid([-60, 60, -151.0, -149.9, -5, 10]))
    keyN = keep.fuse(grip)
    for i in range(int(math.ceil(-ext)) + 1):
        keyN = keyN.fuse(slab.translate(cq.Vector(0, -i, 0)))
    keyN = keyN.clean()
    adA = max(W(adA).solids().vals() if not isinstance(adA, cq.Workplane) else adA.solids().vals(), key=lambda q: q.Volume())   # drop sub-3 mm3 slivers at y -2..-1.5
    well = boxsolid([-27.3, 26.3, -40.3, -4.7, -1, 12.3])
    baseA, adA = baseA.cut(well), adA.cut(well)
    # the dish is NOT symmetric at its port channel: the left port's boss sits where A's top wall is (Fusion: 18 mm3 into the dish)
    relief_L = boxsolid([-22.8, 18.5, ytop - 2.0, ytop + 1.0, -1.0, 17.0])   # the whole port-channel zone between the nose blocks: 0.4+ to every port boss
    baseA, adA = baseA.cut(relief_L), adA.cut(relief_L)
    # 13 Nov: plug window through A's top wall. The well stopped 1.2 mm short of the relief, so the Starlink plug could not pass from the dish's
    # ports into the well. x +-17 matches the adapter's cable window; open to f 15 (the well cap's inside height), top corners 45 deg x 1.5.
    PW = P["PLUG_WINDOW"]
    win = (cq.Workplane("XZ").polyline([(-PW["x"], z(-1.0)), (PW["x"], z(-1.0)), (PW["x"], z(PW["f"] - PW["ch"])), (PW["x"] - PW["ch"], z(PW["f"])),
                                        (-PW["x"] + PW["ch"], z(PW["f"])), (-PW["x"], z(PW["f"] - PW["ch"]))]).close().extrude(60, both=True).val()
           .intersect(boxsolid([-40, 40, ytop - P["TOP_WALL"] - 0.1, ytop + 1.0, -2.0, 30.0])))
    baseA = baseA.cut(win)
    RP = P["RELAY_POCKET"]                              # 13 Nov: room for the relay's two wires to turn up at the terminal end (pre-bent, 18 AWG)
    baseA = baseA.cut(boxsolid([RP["x0"], RP["x1"], ytop - P["TOP_WALL"] - 0.01, ytop - P["TOP_WALL"] + RP["depth"], RP["f0"], RP["f1"]]))
    # lid screw holes from the back
    for (x, y) in Dv["A_bosses"]:
        lidA = lidA.cut(screw_cuts(x, y, TOP, SPLIT, "button"))
    # ports: one recessed bay with chamfered corners on the bottom face
    yb = a_bot
    bay_pts = [(-30.5, 5.5), (30.5, 5.5), (30.5, 46.0), (-30.5, 46.0)]
    bay = cq.Workplane("XZ").workplane(offset=-(yb + 1.2)).polyline([(x, z(f)) for x, f in chamfer_corners(bay_pts, {0: 2, 1: 2, 2: 2, 3: 2})]).close() \
        .extrude(1.2 + 3).val()
    baseA = baseA.cut(bay)
    pad = Dv["pad"]
    baseA = baseA.fuse(boxsolid([-31.5, 31.5, yb + Wl - 0.01, yb + Wl + pad, 4.8, 46.7]))        # keeps the port wall 2.5 under the recess
    for p in LAY["ports"]:
        if p.get("thread"):                                                                       # printed M12 x 1.5 thread boss (6 deep)
            baseA = baseA.fuse(cq.Solid.makeCylinder(10.0, 4.8, cq.Vector(p["x"], yb + Wl + pad - 0.01, z(p["f"])), cq.Vector(0, 1, 0)))
    for p in LAY["ports"]:
        baseA = baseA.cut(cq.Solid.makeCylinder(p["hole"] / 2, 20, cq.Vector(p["x"], yb - 2, z(p["f"])), cq.Vector(0, 1, 0)))
    # engraved panel line on the lid (faceted outline inset 10) and the logo
    pl_o, pl_i = offset(A_pts0, 10.0), offset(A_pts0, 10.6)        # from the un-chamfered outline: no inverted short edges
    lidA = lidA.cut(prism(pl_o, TOP - 0.6, TOP + 1).cut(prism(pl_i, TOP - 2, TOP + 2)))
    from svg_logo import logo_cutter                    # the logo is on the stand plate, which covers this face
    # well cover: DC slot + M16 hole
    wc = AC["well_cover"]["box"]                          # cap on A's floor round the well: 2 mm walls and roof, open toward the top wall (+y)
    cover = boxsolid(wc).cut(boxsolid([wc[0] + 2.0, wc[1] - 2.0, wc[2] + 2.0, wc[3] + 1.0, wc[4] - 1.0, wc[5] - 2.0])).cut(boxsolid(AC["dc_slot"]["box"][:4] + [wc[5] - 3.0, wc[5] + 1.0]))
    cover = cq.Workplane().add(cover).edges("|Z").edges(cq.selectors.BoxSelector((wc[0] - 1, wc[2] - 1, -200), (wc[1] + 1, wc[2] + 3, 200))).chamfer(1.2).val()
    cover = cover.cut(baseA.intersect(boxsolid([wc[0] - 1, wc[1] + 1, wc[2] - 1, wc[3] + 1, wc[4] - 1, wc[5] + 1])))   # A's floor steps up 2 mm behind the well: the cap's feet follow it
    for sx in (-1, 1):                                                                                          # and 0.25 clear of that step
        cover = cover.cut(boxsolid(sorted([sx * 18.25, sx * 31.0]) + [wc[2] - 1, wc[2] + 2.01, wc[4] - 1, 7.25]))

    # ---------- wing (right) ----------
    bfw = BC["pack_B"]["box"][4]
    rightW = boxsolid([wx0 - 0.01, wx1 + 40, a_bot - 50, ytop + 50, -20, WT + 30])
    outerB, cavB, B_in = shell_part("B", B_pts, WT, WB, WB, bfw - 0.01, B_inside, dish_r, cpB, cb)
    outerB, cavB = outerB.intersect(rightW), cavB.intersect(rightW)
    cavB = cavB.cut(dish_r.translate(cq.Vector(0, 0, -(0.5 + WB))))
    shellB = outerB.cut(cavB)
    GB = P["GASKET_B"]
    Bfo = chamfer_corners(B_pts0, {i: c for i, c in cpB.items() if c > 10})     # big facet only: small chamfers would invert when offset
    land = lambda f0, f1: prism(offset(Bfo, WB - 0.01), f0, f1).cut(prism(offset(Bfo, GB["land"]), f0 - 1, f1 + 1)).intersect(
        prism(B_pts, f0 - 1, f1 + 1))
    pkb, yl = BC["pack_B"]["box"], GB["pack_yield"]          # the gasket land steps back beside the pack (both halves), so a
    pk_mouth = boxsolid([pkb[0] - yl, pkb[1] + yl, pkb[2] - yl, pkb[3] + 4.0, pkb[4], w_top_in])   # worst-case pack passes and reaches the VHB
    shellB = shellB.fuse(land(WSPLIT - 3.0, WSPLIT).cut(dish_r).cut(pk_mouth)).fuse(land(WSPLIT + GB["gap"], WSPLIT + GB["gap"] + 3.0).cut(pk_mouth))
    lidB = shellB.intersect(boxsolid([wx0 - 1, wx1 + 40, a_bot - 50, ytop + 50, WSPLIT + GB["gap"], WT + 30]))
    baseB = shellB.cut(boxsolid([wx0 - 1, wx1 + 40, a_bot - 50, ytop + 50, WSPLIT, WT + 30]))
    gB = GB["land"]
    ppB = BC["pp_B"]["box"]
    baseB = baseB.cut(boxsolid([ppB[0] - 0.2, ppB[1] + 0.2, TY - SE - 2.6, TY - SE + 1, ppB[4] - 0.2, ppB[5] + 0.2]))
    baseB = baseB.cut(boxsolid([fing[0] - 0.3, fing[1] + 0.3, TY - SE - 2.6, TY - SE + 1, fing[4] - 0.3, fing[5] + 0.3]))   # finger slot
    lx, ly = Dv["lock"]["x"], Dv["lock"]["y"]
    lockcol = cq.Solid.makeCylinder(4.0, (WT - WB) - (fing[5] + 0.4), cq.Vector(lx, ly, z(WT - WB + 0.01)))
    lidB = lidB.fuse(lockcol).cut(screw_cuts(lx, ly, WT, fing[5] + 0.4, "csk"))
    sc = P["PRINT"]["slide_clr"]
    fpass = boxsolid([fing[0] - sc, fing[1] + sc, TY - SE - P["SLIDE"] - 1.0, TY - SE + 1.0, fing[4] - sc, fing[5] + sc])
    baseB, lidB = baseB.cut(fpass), lidB.cut(fpass)      # finger passes the seal band; butyl bead seals it
    for (x, y) in Dv["B_bosses"]:
        wd = (0, 1) if y > -30 else (1, 0)
        bb, colm = boss_pair(x, y, WSPLIT - 11.0, WSPLIT, w_top_in + 0.01, 7.0, True, wd, "csk")
        colm = colm.intersect(boxsolid([x - 10, x + 10, y - 10, y + 10, WSPLIT + P["GASKET_B"]["gap"], WT]))   # gasket gap under the lid
        baseB = baseB.fuse(bb)
        lidB = lidB.fuse(colm).cut(screw_cuts(x, y, WT, WSPLIT, "csk"))
    for i in range(5):                                       # thumb grip: five chevron-straight grooves at the low end
        y0 = a_bot + 14 + i * 4.0
        lidB = lidB.cut(boxsolid([wx0 + 18, wx1 - 22, y0, y0 + 1.2, WT - 0.6, WT + 1]))
    facet_only = chamfer_corners(B_pts0, {i: c for i, c in cpB.items() if c > 10})
    lidB = lidB.cut(prism_in(facet_only, 8.0, WT - 0.6, WT + 1).cut(prism_in(facet_only, 8.6, WT - 2, WT + 2)))

    # Geologic DOME logo debossed on each wing's outer side wall (reads along the dish, upright when the kit stands)
    from svg_logo import logo_cutter as _lc
    LG = P["LOGO"]
    ly0, ly1 = a_bot + RM + 4.0, ytop - max(cpB.values()) - Tf - 4.0
    lyc, lfc = (ly0 + ly1) / 2, (bfw + 2.0 + WSPLIT - 3.0 - 2.0) / 2
    lw = min(LG["wing_w"], ly1 - ly0)
    cR, _ = _lc(lw, LG["wing_d"], (wx1, lyc, z(lfc)), (0, 1, 0), (1, 0, 0))
    cL, _ = _lc(lw, LG["wing_d"], (-wx1, lyc, z(lfc)), (0, -1, 0), (-1, 0, 0))
    baseB_plain = baseB
    baseB_L = baseB_plain.mirror("YZ").cut(*cL.Solids())
    baseB = baseB_plain.cut(*cR.Solids())
    logo_box = [wx1 - LG["wing_d"], wx1, lyc - lw / 2, lyc + lw / 2, lfc - lw * 9 / 98, lfc + lw * 9 / 98]

    # ---------- kickstand (right; left = mirror) ----------
    def leg_solid(alpha):
        def yprism(pts, x0, x1):
            return cq.Workplane("YZ").polyline([(y, z(f)) for y, f in pts]).close().extrude(x1 - x0).translate((x0, 0, 0)).val()
        SD = P["STAND"]
        y0, y1, f0, f1, ce = lg["y0"], lg["y1"], lg["f0"], TOP + SD["gap"], lg["end_chamfer"]      # rails rise to the plate's underside
        L = yprism([(y0 + 2.0, f0), (y1, f0), (y1, f1 - ce), (y1 - ce, f1), (y0 + 5.0, f1), (y0, f1 - 5.0), (y0, f0 + 2.0)], lg["x0"], lg["x1"])   # 45 deg pivot end clears the ear past 105 deg
        L = cq.Workplane().add(L).edges("|Y").chamfer(1.5).val()
        hd, ch = lg["head"], lg["head_chamfer"]
        L = L.fuse(yprism([(hd[2], hd[4]), (hd[3], hd[4]), (hd[3], hd[5] - ch), (hd[3] - ch, hd[5]), (hd[2], hd[5])], hd[0], hd[1]))
        # right half of the back plate: lies 0.3 over A's lid, from y_top (clear of the lid when the stand swings to 135) to the foot
        plate = boxsolid([0.0, lg["x1"], y0 + 5.0, SD["y_top"], f1 - 0.01, f1 + SD["plate_t"]])
        plate = cq.Workplane().add(plate).faces(">X").edges("|Y").chamfer(1.2).val()
        L = L.fuse(plate)
        # no V-groove where the rail's chamfered top edges meet the plate (FEA: a crack starter): square the rail's top 1.6 mm
        L = L.fuse(boxsolid([lg["x0"], lg["x1"], y0 + 5.0, y1 - ce, f1 - 1.6, f1 + 0.01]))
        # 15 Nov: the rail ends and hinge heads used to start 3 and 11.9 mm above the bed (the stand prints plate down): they strung with no
        # supports and came out rough on supports. Now they reach the plate's outer face, so the whole part lies on the bed. The pivot end
        # is the head's old 45-degree chamfer plane carried out to that face (same swing clearance, prints without support).
        fb, yh = f1 + SD["plate_t"], y1 - (f1 + SD["plate_t"] - hd[5] + ch) - 5.0          # yh: head grows 5 mm toward the foot for a flat on the bed
        L = L.fuse(yprism([(yh, hd[4]), (hd[3], hd[4]), (hd[3], hd[5] - ch), (yh + 5.0, fb), (yh, fb)], hd[0], hd[1]))
        pad = boxsolid([lg["x0"], lg["x1"], SD["y_top"] - 0.01, yh + 0.01, f1 - 0.01, fb])
        for xe, sg in ((lg["x0"], 1), (lg["x1"], -1)):       # 1.2 mm chamfers on the bed edges, like the plate's
            pad = pad.cut(cq.Workplane("XZ").polyline([(xe - sg * 0.01, z(fb - 1.2)), (xe - sg * 0.01, z(fb + 0.01)), (xe + sg * 1.2, z(fb + 0.01))]).close()
                          .extrude(-(yh - SD["y_top"])).val().translate(cq.Vector(0, SD["y_top"], 0)))
        L = L.fuse(pad)
        fr = 3.0                                             # 3 mm 45-degree gusset in the inside corner, rail to plate
        gus = cq.Workplane("XZ").polyline([(lg["x0"] - fr, z(f1)), (lg["x0"], z(f1)), (lg["x0"], z(f1 - fr))]).close().extrude(-(SD["y_top"] - (y0 + 5.0))).val() \
            .translate(cq.Vector(0, y0 + 5.0, 0))
        L = L.fuse(gus)
        ym = lg["knuckle"][0] - lg["leaf_holes"][1]
        for xx in lg["leaf_holes"][0]:
            L = L.cut(cq.Solid.makeCylinder(2.8, 10, cq.Vector(xx, ym, z(lg["f0"] + 10))))
        ml = boxsolid(lg["moving_leaf"])
        kn = cq.Solid.makeCylinder(P["HINGE"]["knuckle_d"] / 2 - 0.01, P["HINGE"]["leaf"][0],
                                   cq.Vector(lg["x_c"] - P["HINGE"]["leaf"][0] / 2, lg["knuckle"][0], z(lg["knuckle"][1])), cq.Vector(1, 0, 0))
        piv = cq.Vector(0, lg["knuckle"][0], z(lg["knuckle"][1]))
        return L.rotate(piv, piv + cq.Vector(1, 0, 0), alpha), ml.rotate(piv, piv + cq.Vector(1, 0, 0), alpha), kn
    legR, mleafR, knR = leg_solid(0)                     # right half of the one-piece stand (rail + hinge head + half plate)
    stand = legR.fuse(legR.mirror("YZ")).clean()
    SD = P["STAND"]
    ptop = TOP + SD["gap"] + SD["plate_t"]
    try:
        cS, _ = logo_cutter(P["LOGO"]["a_w"], P["LOGO"]["a_d"], (0.0, (lg["y0"] + 5.0 + SD["y_top"]) / 2, z(ptop)), (-1, 0, 0), (0, 0, -1))
        stand = stand.cut(*cS.Solids())
    except Exception as e:
        print("stand logo skipped:", e)
    fleafR = boxsolid(lg["fixed_leaf"])

    for nm_, sh_ in (("A_base", baseA), ("adapter", adA), ("wing_base", baseB), ("wing_lid", lidB)):
        for so in sh_.Solids():
            bb_ = so.BoundingBox()
            if len(sh_.Solids()) > 1:
                print("SOLID", nm_, round(so.Volume(), 1), [round(v, 1) for v in (bb_.xmin, bb_.xmax, bb_.ymin, bb_.ymax, -6.46 - bb_.zmax, -6.46 - bb_.zmin)])
    parts = dict(A_base=one(baseA, "A_base"), A_lid=one(lidA, "A_lid"), adapter=one(adA, "adapter"), well_cover=one(W(cover), "well_cover"), release_key=one(W(keyN), "release_key"),
                 wing_base=one(baseB, "wing_base"), wing_L_base=one(baseB_L, "wing_L_base"), wing_lid=one(lidB, "wing_lid"), stand=one(W(stand), "stand"))
    # ---------- checks ----------
    # OCC's exact common() silently returns nothing at some positions on the dish-cut shells (found 10 Nov: cutting the wing
    # at y -72 removed 4 mm3 of 130,000). Every check below therefore takes the larger of the exact and the fuzzy (1e-4) result.
    _exact = cq.Shape.intersect

    def _robust(self, *others, tol=None, **kw):
        r1 = _exact(self, *others, **kw)
        try:
            r2 = _exact(self, *others, tol=1e-4, **kw)
        except Exception:
            return r1
        return r2 if r2.Volume() > r1.Volume() + 1e-6 else r1
    cq.Shape.intersect = _robust

    def where(x):
        bb_ = x.BoundingBox()
        return f"x {bb_.xmin:.1f}..{bb_.xmax:.1f} y {bb_.ymin:.1f}..{bb_.ymax:.1f} f {-6.46 - bb_.zmax:.1f}..{-6.46 - bb_.zmin:.1f}"
    for n, s in parts.items():
        rows.append(("valid single solid", n, s.isValid() and SOLIDS.get(n, 1) == 1, f"{SOLIDS.get(n, 1)} solid(s), {s.Volume() / 1000:.1f} cm3"))
    for n, s in parts.items():
        bb = s.BoundingBox()
        dims = sorted([bb.xlen, bb.ylen, bb.zlen])
        rows.append(("print bed 256", n, dims[-1] <= 256, f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}"))
    A_h = [parts["A_base"], parts["A_lid"], parts["adapter"], parts["well_cover"]]
    B_h = [parts["wing_base"], parts["wing_lid"]]
    cab = {k: PR.tube(v["pts"], v["R"], v["od"]) for k, v in LAY["cables"].items()}
    solA = {k: boxsolid(v["box"]) for k, v in AC.items() if k not in ("starlink_well", "well_cover")}
    solA.update(cab)
    allowed = {frozenset(p) for p in [("cable_dc", "starlink_cable_bay"), ("cable_dc", "dc_slot"), ("harness_over_pi", "acc_witty_vin"),
               ("harness_over_pi", "acc_gpio_jumpers"), ("harness_over_pi", "fuse_F6"), ("harness_over_pi", "wago_bus"), ("harness_over_pi", "acc_wago"), ("harness_over_pi", "acc_wago_rear"),
               ("starlink_well", "dc_plug_room"), ("starlink_well", "dc_cable_cross"), ("dc_cable_cross", "dc_plug_room"), ("starlink_well", "eth_plug_dish"), ("eth_plug_pi", "starlink_cable_bay"), ("acc_gpio_jumpers", "acc_witty_vin"), ("cable_dc", "dc_slot")]}
    bad = []
    for (a, sa), (b, sb) in combinations(solA.items(), 2):
        if frozenset((a, b)) in allowed or a.startswith("boss") and b.startswith("boss"):
            continue
        v = sa.intersect(sb).Volume()
        if v > 1e-3:
            bad.append(f"{a}/{b} {v:.1f}")
    rows.append(("A: part vs part / zone", f"{len(solA)} items", not bad, "; ".join(bad) or "no overlaps"))
    bad = []
    for k, s in solA.items():
        if k.startswith("port_") or k.startswith("boss") or k.startswith("shelf_") or k in ("dc_slot", "mocap_M16", "cable_dc"):
            continue
        for h in A_h:
            v = s.intersect(h).Volume()
            if v > 1e-3:
                bad.append(f"{k} {v:.2f}")
    rows.append(("A: part vs shell", "every part and zone vs base, lid, adapter, well cover", not bad, "; ".join(bad) or "clear"))
    vc = parts["well_cover"].intersect(parts["A_base"]).Volume() + parts["well_cover"].intersect(parts["adapter"]).Volume()
    rows.append(("well cap vs A base and adapter", "the cap stands on A's floor round the well", vc < 1e-3, f"{vc:.3f} mm3"))
    plug = [cq.Solid.makeCylinder(6.75, 34.5, cq.Vector(sx * 10.5, 12.5, z(7.1)), cq.Vector(0, -1, 0)) for sx in (1, -1)]
    vp = sum(pl.intersect(h).Volume() for pl in plug for h in (parts["A_base"], parts["adapter"], parts["well_cover"]))
    rows.append(("Starlink plug path", "a 13.5 dia x 34.5 plug from either dish port through A's top wall into the well, under the cap", vp < 1e-3, f"{vp:.3f} mm3"))
    # 19 Nov: Ethernet. An RJ45 plug with a slim boot, 12.4 x 9.6 in section, 34.5 long, on the Mini's Ethernet opening (x -17..-4, f 2.2..12.5)
    rj = boxsolid([-10.5 - 6.2, -10.5 + 6.2, 12.5 - 34.5, 12.5, 7.35 - 4.8, 7.35 + 4.8])
    vr = sum(rj.intersect(h).Volume() for h in (parts["A_base"], parts["adapter"], parts["well_cover"]))
    rows.append(("Ethernet plug path", "an RJ45 plug + boot 12.4 x 9.6 x 34.5 from the dish's Ethernet port through A's top wall into the well, under the cap", vr < 1e-3, f"{vr:.3f} mm3"))
    sl = AC["dc_slot"]["box"]
    rows.append(("Ethernet plug through the cap", "the cap's slot passes an RJ45 plug turned on its side (11.7 along the slot, 9.6 across)", sl[1] - sl[0] >= 10.6 and sl[3] - sl[2] >= 13.0,
                 f"slot {sl[1] - sl[0]:.1f} x {sl[3] - sl[2]:.1f}"))
    solB = {k: boxsolid(v["box"]) for k, v in BC.items()}
    okB = {frozenset(("fuse_B", "acc_fuse_B")), frozenset(("leads_B", "acc_pp_B_leads"))}     # wiring zones may share space
    bad = [f"{a}/{b}" for (a, sa), (b, sb) in combinations(solB.items(), 2) if not (a.startswith("boss") and b.startswith("boss"))
           and sa.intersect(sb).Volume() > 1e-3 and frozenset((a, b)) not in okB]
    rows.append(("wing: part vs part / zone", f"{len(solB)} items", not bad, ", ".join(bad) or "no overlaps"))
    def where(x):
        bb_ = x.BoundingBox()
        return f"x {bb_.xmin:.1f}..{bb_.xmax:.1f} y {bb_.ymin:.1f}..{bb_.ymax:.1f} f {-6.46 - bb_.zmax:.1f}..{-6.46 - bb_.zmin:.1f}"
    bad = [f"{k} {s.intersect(h).Volume():.2f} at {where(s.intersect(h))}" for k, s in solB.items() if not k.startswith("boss") and k != "pp_B"
           for h in B_h if s.intersect(h).Volume() > 1e-3]
    rows.append(("wing: part vs shell", "pack, fuse, leads, desiccant, access", not bad, "; ".join(bad) or "clear"))
    for k, v in list(AC.items()) + list(BC.items()):
        b = v["box"]
        if v["kind"] in ("part",) and not k.startswith("port_") and k != "mocap_M16":
            su = PR.surf(b[0], b[1], b[2], b[3])
            rows.append(("above the dish", k, b[4] >= su + 2.0, f"bottom {b[4]:.1f}, dish {su:.1f}"))
    # walls
    dA = dist(cavA, dish_r)
    rows.append(("walls", "A floor next to the dish >= 2.0", dA - 0.5 >= 2.0, f"{dA - 0.5:.2f} mm"))
    dB = dist(cavB, dish_r)
    rows.append(("walls", "wing floor next to the dish >= 1.2", dB - 0.5 >= 1.2, f"{dB - 0.5:.2f} mm"))
    # seal
    S_ = P["SEAL"]
    sq = (S_["cord"] - (S_["groove_d"] - S_["tongue_h"])) / S_["cord"]
    fill = (math.pi * S_["cord"] ** 2 / 4) / (S_["groove_w"] * (S_["groove_d"] - S_["tongue_h"]))
    rows.append(("lid seal", "A: 1.5 mm Shore 40-50A cord", 0.15 <= sq <= 0.30 and fill <= 0.95 and gA >= P["PRINT"]["min_wall"],
                 f"squeeze {sq * 100:.0f} %, groove fill {fill * 100:.0f} %; groove side walls {gA:.2f} mm (min {P['PRINT']['min_wall']})"))
    perim = sum(np.linalg.norm(np.array(A_pts[i]) - np.array(A_pts[i - 1])) for i in range(len(A_pts)))
    rows.append(("lid seal", "A: cord length", perim * 1.05 <= S_["cord_bought_mm"], f"{perim:.0f} mm + 5 % vs {S_['cord_bought_mm']:.0f} mm bought"))
    GB = P["GASKET_B"]
    rows.append(("lid seal", "wings: EVA gasket", True, f"{GB['t']} mm EVA strip on a {GB['land']} mm land, lid {GB['gap']} mm above it: "
                 f"{(1 - GB['gap'] / GB['t']) * 100:.0f} % compression"))
    # screws
    def eng(length, through):     # thread in the 5.7 insert, and the tip stays inside the 7 + 4 mm hole
        e = length - through
        return min(e, 5.7), e <= 7.0 + 4.0
    for lab, Ls, thr in (("A lid M3 x 16 button", 16, TOP - SPLIT - 2.0), ("wing lid M3 x 10 CSK", 10, WT - WSPLIT),
                         ("wing lock M3 x 10 CSK", 10, WT - (fing[5] + 0.4))):
        e, tip = eng(Ls, thr)
        rows.append(("screws", lab, e >= 3.5 and tip, f"through {thr:.1f} mm, {e:.1f} mm of thread in the M3 x 5.7 insert; tip inside the hole: {tip}"))
    # mounting
    dish_full_r = dish_r
    A_sh = [parts["A_base"], parts["A_lid"]]               # the adapter's latch teeth flex over the dish (v41: 1.1 % strain) -> reported apart
    vt = sum(parts["adapter"].translate(cq.Vector(0, -dy, 0)).intersect(dish_full_r).Volume() for dy in (5,))
    rows.append(("mounting", "adapter teeth while sliding (info)", True, f"{vt:.1f} mm3 overlap 5 mm short of home = the teeth riding the dish before they drop into the divots"))
    for dy in (1, 5, 12, 25):
        v = sum(s.translate(cq.Vector(0, -dy, 0)).intersect(dish_full_r).Volume() for s in A_sh)
        wh = "" if v < 0.5 else " at " + "; ".join(where(s.translate(cq.Vector(0, -dy, 0)).intersect(dish_full_r)) for s in A_sh
                                                 if s.translate(cq.Vector(0, -dy, 0)).intersect(dish_full_r).Volume() > 0.5)
        rows.append(("mounting", f"A {dy} mm short of home", v < 0.5, f"{v:.2f} mm3 into the dish{wh}"))
    for t, lab in ((cq.Vector(0, -P["SLIDE"], -60), "dropping on, 60 off"), (cq.Vector(0, -P["SLIDE"], -5), "dropping on, 5 off"),
                   (cq.Vector(0, -P["SLIDE"], 0), "12 mm low"), (cq.Vector(0, -6, 0), "6 mm low"), (cq.Vector(0, -1, 0), "1 mm low"),
                   (cq.Vector(0, 0, 0), "home")):
        vd = sum(s.translate(t).intersect(dish_r).Volume() for s in B_h)
        va = sum(s.translate(t).intersect(h).Volume() for s in B_h for h in A_sh)
        wh = "" if va < 1e-2 else " at " + "; ".join(where(s.translate(t).intersect(h)) for s in B_h for h in A_sh if s.translate(t).intersect(h).Volume() > 1e-2)
        rows.append(("mounting", f"wing {lab}", vd < 1e-2 and va < 1e-2, f"dish {vd:.2f}, A {va:.2f} mm3{wh}"))
    ppA = [Dv["pp_c"] - 4.2, Dv["pp_c"] + 4.2, TY, TY + 20.0, ppf, ppf + 15.8]
    rows.append(("mounting", "Powerpoles line up", abs(ppA[0] - ppB[0]) < 0.01 and abs(ppA[4] - ppB[4]) < 0.01,
                 f"same x and height; faces {ppA[2] - ppB[3]:.1f} mm apart at home, engage 7.9 of the {P['SLIDE']} mm slide"))
    # kickstand
    folded = [legR, mleafR, knR, fleafR]
    vf = sum(s.intersect(h).Volume() for s in folded for h in A_h + B_h) + sum(s.intersect(dish_r).Volume() for s in folded)
    v_bl = parts["A_base"].intersect(parts["A_lid"]).Volume()
    v_wl = parts["wing_base"].intersect(parts["wing_lid"]).Volume()
    rows.append(("lids", "base vs lid", v_bl < 0.05 and v_wl < 0.05, f"A base / A lid {v_bl:.2f} mm3; wing base / wing lid {v_wl:.2f} mm3 (must be 0: the lid has to sit down on its seal)"))
    v_full = sum(parts[k].intersect(d).Volume() for k in ("A_base", "A_lid", "well_cover"))
    rows.append(("mounting", "A vs the WHOLE dish (both halves, port bosses included)", v_full < 0.05, f"{v_full:.2f} mm3 (the adapter's latch teeth are reported apart)"))
    rows.append(("kickstand", "folded", vf < 1e-2, f"legs, leaves, knuckle vs A, wing, dish: {vf:.3f} mm3; leg top f {lg['f1']} (back {TOP})"))
    tilts = []
    kny, knf = lg["knuckle"]
    Ltip = kny - lg["y0"]
    mass = [(1.16, 0, -6), (1.0, -122, 40), (0.30, -108, 31), (0.45, -95, 40), (1.0, -121, 34), (0.30, -121, 30), (0.08, -100, 70)]
    m = sum(a for a, _, _ in mass)
    yc = sum(a * y for a, y, _ in mass) / m
    fc = sum(a * f for a, _, f in mass) / m
    for al in (90, 105, 115, 120):                       # the hinge heads meet the fixed leaves at about 122 deg: that is the stop
        legO, mlO, _ = leg_solid(al)
        vv = sum(s.intersect(h).Volume() for s in (legO, mlO) for h in B_h + A_h + [fleafR, knR]) + legO.intersect(dish_r).Volume()
        if vv > 1e-2:
            print("KICK", al, [(nm, round(x.intersect(h).Volume(), 1), where(x.intersect(h))) for nm, x in (("leg", legO), ("leaf", mlO))
                              for h in B_h + A_h if x.intersect(h).Volume() > 1e-2])
        a = math.radians(al)
        yf, ff = kny - Ltip * math.cos(a), knf + Ltip * math.sin(a)
        Cc = (a_bot, TOP)
        g = (yf - Cc[0], ff - Cc[1])
        n_ = math.hypot(*g)
        u_ = (g[0] / n_, g[1] / n_)
        s_ = (yc - Cc[0]) * u_[0] + (fc - Cc[1]) * u_[1]
        tilt = math.degrees(math.atan2(g[1], g[0]))
        Ff = 9.81 * m * s_ / n_ / 2
        Th = Ff * (Ltip / 1000) * abs(math.cos(math.radians(tilt) + a - math.pi / 2))
        tilts.append((al, round(tilt, 1)))
        ok = vv < 1e-2 and 0 < s_ < n_ and Th < P["HINGE"]["torque_Nm"] / 2
        rows.append(("kickstand", f"open {al} deg", ok, f"dish {tilt:.0f} deg to the ground; CoM {s_:.0f} mm inside ({n_:.0f} support); "
                     f"hinge load {Th:.2f} N m per leg (rated {P['HINGE']['torque_Nm']}, est.); clear {vv:.2f} mm3"))
    I = lg["w"] * lg["h"] ** 3 / 12
    sig = (9.81 * m / 2) * Ltip / (I / (lg["h"] / 2))
    rows.append(("kickstand", "leg bending (PETG ~50 MPa)", sig < 10, f"{sig:.1f} MPa worst case (full half-weight at the tip)"))
    # external port keep-outs
    others = A_h + B_h + [mir(s) for s in B_h] + [legR, mir(legR)]
    ko = {}
    for p in LAY["ports"]:
        dep, w, h = p["keep"]
        ko[p["name"]] = boxsolid([p["x"] - w / 2, p["x"] + w / 2, a_bot + 1.2 - dep, a_bot + 1.19, p["f"] - h / 2, p["f"] + h / 2])
        v = sum(ko[p["name"]].intersect(o).Volume() for o in others)
        rows.append(("ports", p["name"], v < 1e-3, f"{p['part']}: keep-out {dep} mm out, {v:.2f} mm3 touched"))
    badk = [f"{a}/{b}" for (a, sa), (b, sb) in combinations(ko.items(), 2) if sa.intersect(sb).Volume() > 1e-3]
    rows.append(("ports", "all at once", not badk, ", ".join(badk) or "every plug and cap fits at the same time"))
    # assembly: everything drops in from the back with the lid off
    order = ["pi_stack", "pack_AR", "pack_AL", "relay_3click", "wago_bus", "bme688", "fuse_F1", "fuse_F2", "fuse_F5", "fuse_F6"]
    for k in order:
        b = AC[k]["box"]
        path = boxsolid([b[0], b[1], b[2], b[3], b[4], TOP + 5])
        v = path.intersect(parts["A_base"]).Volume()
        rows.append(("assembly", k, v < 1e-3, f"drops straight in with the lid off ({v:.2f} mm3)"))
    b = BC["pack_B"]["box"]
    v = boxsolid([b[0], b[1], b[2], b[3], b[4], WT + 5]).intersect(parts["wing_base"]).Volume()
    rows.append(("assembly", "wing pack", v < 1e-3, f"drops straight in ({v:.2f} mm3)"))
    # the packs arrive after printing: the LARGEST pack (PACK_WORST), sitting on its 1.1 mm VHB, must pass the mouth and close
    wl_, ww_, wh_ = P["PACK_WORST"]
    for k, sg in (("pack_AR", 1), ("pack_AL", -1)):
        b = AC[k]["box"]
        xo = sg * (max(abs(b[0]), abs(b[1])) + P["PACK_CLR_A"] - 1.1)
        xs = sorted([xo, xo - sg * ww_])
        bx = xs + [b[2] - 0.25, b[2] - 0.25 + wl_]
        v1 = boxsolid(bx + [b[4], TOP + 5]).intersect(parts["A_base"]).Volume()
        v2 = boxsolid(bx + [b[4], b[4] + wh_]).intersect(parts["A_lid"]).Volume()
        rows.append(("battery worst case", k, v1 < 1e-3 and v2 < 1e-3, f"{wl_} x {ww_} x {wh_} on its VHB: base {v1:.2f} mm3, lid {v2:.2f} mm3"))
    b = BC["pack_B"]["box"]
    xo = b[1] + P["PACK_CLR_B"] - 1.1
    bx = [xo - wh_, xo, b[2] - 1.0, b[2] - 1.0 + wl_]
    v1 = boxsolid(bx + [b[4], WT + 5]).intersect(parts["wing_base"]).Volume()
    v2 = boxsolid(bx + [b[4], b[4] + ww_]).intersect(parts["wing_lid"]).Volume()
    rows.append(("battery worst case", "wing pack", v1 < 1e-3 and v2 < 1e-3 and bx[3] <= BC["fuse_B"]["box"][2],
                 f"{wl_} x {wh_} x {ww_} on its VHB: base {v1:.2f} mm3, lid {v2:.2f} mm3; {BC['fuse_B']['box'][2] - bx[3]:.1f} to the fuse holder"))
    # the same pack with the print 0.2 mm tight on every side (FDM inner dimensions), free to sit off its VHB
    TOLP = 0.2
    for k, sg in (("pack_AR", 1), ("pack_AL", -1)):
        b = AC[k]["box"]
        got = None
        for dv_ in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
            xo = sg * (max(abs(b[0]), abs(b[1])) + P["PACK_CLR_A"] - 1.1 + TOLP - dv_)
            xs = sorted([xo, xo - sg * (ww_ + 2 * TOLP)])
            bx = xs + [b[2] - 0.05, b[2] - 0.05 + wl_ + 2 * TOLP]   # 0.25 clear of the band's lip; the lid relief ends 2.0 past the nominal pack
            v1 = boxsolid(bx + [b[4], TOP + 5]).intersect(parts["A_base"]).Volume()
            v2 = boxsolid(bx + [b[4], b[4] + wh_ + 0.1]).intersect(parts["A_lid"]).Volume()
            if v1 < 1e-3 and v2 < 1e-3:
                got = dv_
                break
        rows.append(("battery worst case", k + ", print 0.2 tight per side", got is not None,
                     f"{wl_} x {ww_} x {wh_} passes the mouth and the lid closes, pack {got} mm off its 1.1 VHB (press the tape; file the band corners if it binds)"
                     if got is not None else "does not pass"))
    b = BC["pack_B"]["box"]
    xc = (b[0] + b[1]) / 2
    bx = [xc - wh_ / 2 - TOLP, xc + wh_ / 2 + TOLP, b[2] - 1.0, b[2] - 1.0 + wl_ + 2 * TOLP]
    v1 = boxsolid(bx + [b[4], WT + 5]).intersect(parts["wing_base"]).Volume()
    v2 = boxsolid(bx + [b[4], b[4] + ww_ + 0.1]).intersect(parts["wing_lid"]).Volume()
    rows.append(("battery worst case", "wing pack, print 0.2 tight per side", v1 < 1e-3 and v2 < 1e-3,
                 f"centred, no VHB: base {v1:.2f} mm3, lid {v2:.2f} mm3; fuse holder {BC['fuse_B']['box'][2] - bx[3]:+.2f} mm (it is on VHB: slide it up if negative)"))
    rows.append(("battery worst case", "A lid skin over the packs", Lid - P["LID_RELIEF_A"] - 0.6 >= 1.2 - 1e-9,
                 f"{Lid - P['LID_RELIEF_A']:.1f} mm, {Lid - P['LID_RELIEF_A'] - 0.6:.1f} under the 0.6 panel line"))

    rows.append(("branding", "wing side logo", WB - LG["wing_d"] >= 1.2 - 1e-9 and logo_box[5] < WSPLIT - 3.0 and logo_box[4] > bfw,
                 f"{lw:.0f} mm long, {LG['wing_d']} deep in the {WB} wall ({WB - LG['wing_d']:.1f} left); f {logo_box[4]:.1f}..{logo_box[5]:.1f} (floor {bfw}, seal land {WSPLIT - 3.0:.1f}); y {logo_box[2]:.0f}..{logo_box[3]:.0f}"))
    rows.append(("branding", "A back plate logo", P["STAND"]["plate_t"] - P["LOGO"]["a_d"] >= 1.2,
                 f"{P['LOGO']['a_w']:.0f} mm, {P['LOGO']['a_d']} deep in the {P['STAND']['plate_t']} mm stand plate ({P['STAND']['plate_t'] - P['LOGO']['a_d']:.1f} left)"))
    bad_dc = [q for q in DISH_LOG if q[3] > 0.05]
    rows.append(("mounting", "clearance to the dish in 13 directions", not bad_dc,
                 f"{P['PRINT'].get('dish_clr', 0.4)} mm cut every way; the dish moved 0.3 mm in each direction touches nothing"
                 + (f"; retried {len(DISH_LOG)} cuts that OCC had skipped" if DISH_LOG else "") + (f"; STILL TOUCHING: {bad_dc}" if bad_dc else "")))
    fails = [r for r in rows if not r[2]]
    xm = max(p[0] for p in B_pts)
    nums = dict(depth_from_sky_face=round(TOP + 13.0 + P["STAND"]["gap"] + P["STAND"]["plate_t"], 1), depth_without_stand_plate=round(TOP + 13.0, 1), back_above_recess_floor=TOP, wing_back=WT, hang=round(-149.5 - a_bot, 1),
                width=round(2 * xm, 1), past_each_dish_side=round(xm - 130, 1), length=round(ytop - a_bot, 1),
                bounding_volume_L=round(2 * xm * (ytop - a_bot) * TOP / 1e6, 2), chamfer_back=cb, wing_facet=max(cpB.values()),
                tilts=tilts, energy_Wh=230.4, checks=len(rows), failures=len(fails),
                baseline=dict(depth=92.0, hang=33.5, width=313.4, length=181.5, bounding_volume_L=round(313.4 * 181.5 * 79 / 1e6, 2)))
    (ROOT / "reports" / "tedx").mkdir(parents=True, exist_ok=True)
    (ROOT / "reports" / "tedx" / "checks.md").write_text(
        "# TEDx build: checks\n\n" + f"{len(rows)} checks, {len(fails)} failures. CAD only.\n\n| group | item | result | detail |\n| --- | --- | --- | --- |\n"
        + "\n".join(f"| {g} | {i} | {'PASS' if ok else '**FAIL**'} | {t} |" for g, i, ok, t in rows) + "\n")
    (ROOT / "reports" / "tedx" / "numbers.json").write_text(json.dumps(nums, indent=1))
    print(json.dumps(nums))
    for r in fails:
        print("FAIL", r)
    # ---------- exports ----------
    from stl_clean import export_watertight, clean_file

    def stl_out(shape, path):
        """one watertight body per print file (OCC leaves pin-hole seams at the dish-cut faces)"""
        import trimesh as _tm
        import stl_clean as _sc
        for how in ("fine", "coarse+clean", "coarse+fill6", "coarse"):
            try:
                _sc.MAX_HOLE_AREA = 0.5
                if how == "fine":
                    export_watertight(shape, str(path))
                else:
                    cq.exporters.export(W(shape), str(path), tolerance=0.05, angularTolerance=0.2)
                    if how == "coarse+clean":
                        clean_file(str(path))
                    elif how == "coarse+fill6":      # a face OCC cannot mesh leaves a few-mm2 hole: fan-fill it, volume checked against the solid
                        _sc.MAX_HOLE_AREA = 6.0
                        clean_file(str(path), None, shape.Volume())
                        print("STL filled a small hole in", path.name)
                if _tm.load_mesh(str(path)).is_watertight:
                    return
            except Exception as e_:
                print("STL", how, "failed for", path.name, str(e_)[:80])
        print("STL NOT WATERTIGHT", path.name)

    STEP.mkdir(parents=True, exist_ok=True)
    STL.mkdir(parents=True, exist_ok=True)
    allp = dict(parts)
    allp.update(wing_L_lid=mir(parts["wing_lid"]))
    asm = cq.Assembly()
    for k, s in allp.items():
        cq.exporters.export(W(s), str(STEP / f"tedx_{k}.step"))
        asm.add(s, name=k)
    for k, v in AC.items():
        if v["kind"] == "part":
            asm.add(boxsolid(v["box"]), name="ref_" + k)
    asm.save(str(STEP / "tedx_assembly.step"))
    for k in ("A_base", "A_lid", "adapter", "well_cover", "wing_base", "wing_L_base", "wing_lid", "stand", "release_key"):
        s = parts[k]
        if k in ("A_base", "wing_base", "wing_L_base"):                  # dish side down (the open rim would put the whole floor in the air)
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
        if k == "release_key":                                           # 13 Nov: tines down. Unflipped, the 1.5 mm tines sat at z 1.5..3 over nothing and printed as string (twice)
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180)
        bb = s.BoundingBox()
        s = s.translate(cq.Vector(-bb.center.x, -bb.center.y, -bb.zmin))
        stl_out(s, STL / f"tedx_{k}.stl")
    # ---------- test coupons: cut from the real parts, printed first (TEDX_DESIGN 16) ----------
    def big(sh):
        so = sh.Solids()
        return max(so, key=lambda q: q.Volume()) if so else None
    bossx, bossy = max(Dv["A_bosses"], key=lambda q: (q[0], -q[1]))
    CP = {
        "coupon_ports": (parts["A_base"], [-34, 34, a_bot - 1, a_bot + Wl + pad + 4.0, 2.0, 49.0], True),
        "coupon_seal_base": (parts["A_base"], [bossx - 13, bossx + 13, a_bot - 1, a_bot + 15, SPLIT - 16, SPLIT + 1], False),
        "coupon_seal_lid": (parts["A_lid"], [bossx - 13, bossx + 13, a_bot - 1, a_bot + 15, SPLIT - 1, TOP + 1], False),
        "coupon_ear": (parts["A_base"], [A - 4.0, A + EW + 1, TY - 13.5, ytop + 1, -2, WT + 6], True),
        "coupon_wing_notch": (baseB_plain, [wx0 - 1, nx + 14, TY - SE - 34, TY - SE + 0.5, -2, WT + 1], True),
        "coupon_wing_lid": (parts["wing_lid"], [wx0 - 1, nx + 14, TY - SE - 34, TY - SE + 0.5, -2, WT + 1], False),
    }
    for k, (src, bx, flip) in CP.items():
        def fits(q):
            if q is None:
                return False
            b_ = q.BoundingBox()
            return (b_.xmin > bx[0] - 0.6 and b_.xmax < bx[1] + 0.6 and b_.ymin > bx[2] - 0.6 and b_.ymax < bx[3] + 0.6 and q.Volume() > 100)

        def by_cuts():
            t_ = src
            for cb_ in ([-400, bx[0], -400, 400, -100, 200], [bx[1], 400, -400, 400, -100, 200], [-400, 400, -400, bx[2], -100, 200],
                        [-400, 400, bx[3], 400, -100, 200], [-400, 400, -400, 400, -100, bx[4]], [-400, 400, -400, 400, bx[5], 200]):
                t_ = t_.cut(boxsolid(cb_), tol=1e-4)
            return big(t_)
        c_ = None
        for fn in (lambda: big(_exact(src, boxsolid(bx))), lambda: big(_exact(src, boxsolid(bx), tol=1e-4)), by_cuts):   # OCC is flaky here: take the first sane result
            c_ = fn()
            if fits(c_):
                break
            c_ = None
        if c_ is None:
            print("COUPON EMPTY", k)
            continue
        cq.exporters.export(W(c_), str(STEP / f"tedx_{k}.step"))
        if flip:
            c_ = c_.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
        bb = c_.BoundingBox()
        stl_out(c_.translate(cq.Vector(-bb.center.x, -bb.center.y, -bb.zmin)), STL / f"tedx_{k}.stl")
        print("coupon", k, round(c_.Volume() / 1000, 1), "cm3", [round(v) for v in (bb.xlen, bb.ylen, bb.zlen)])
    # ---------- renders ----------
    import batteries_rev14 as BT
    IMG.mkdir(parents=True, exist_ok=True)
    COL = dict(PR.COL)
    COL.update(A=(.13, .135, .145), panel=(.16, .165, .175), wing=(.42, .43, .45), wlid=(.47, .48, .50), leg=(.17, .175, .19), hinge=(.25, .26, .28))
    lp, _ = BT.build_LFH(lead_len=8.0)
    real = []
    for k in ("pack_AR", "pack_AL"):
        b = AC[k]["box"]
        c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
        cols_ = [(0, -1, 0), (-1, 0, 0), (0, 0, -1)]      # both packs the same way round: board up, leads at the top end
        real += PR.bat_actors(BT.placed(lp, cols_, c), show_cells=True)
    b = BC["pack_B"]["box"]
    cW = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
    real += PR.bat_actors(BT.placed(lp, [(0, -1, 0), (0, 0, 1), (-1, 0, 0)], cW), show_cells=True)
    real += PR.bat_actors(BT.placed(lp, [(0, -1, 0), (0, 0, -1), (1, 0, 0)], (-cW[0], cW[1], cW[2])), show_cells=True)
    dish_a = PR.actor(d, COL["dish"], spec=.15)
    port_a = [PR.actor(cq.Solid.makeCylinder(p["od"] / 2, p["proud"], cq.Vector(p["x"], a_bot + 1.2, z(p["f"])), cq.Vector(0, -1, 0)), COL["port"], spec=.7)
              for p in LAY["ports"]]
    closedA = [PR.actor(parts["A_base"], COL["A"], spec=.25), PR.actor(parts["A_lid"], COL["panel"], spec=.25), PR.actor(parts["adapter"], COL["adapter"])]
    wings = [PR.actor(parts["wing_base"], COL["wing"], spec=.25), PR.actor(parts["wing_lid"], COL["wlid"], spec=.25),
             PR.actor(parts["wing_L_base"], COL["wing"], spec=.25), PR.actor(mir(parts["wing_lid"]), COL["wlid"], spec=.25)]
    kick = [PR.actor(s, COL["leg"], spec=.35, sp=40) for s in (stand,)] + \
           [PR.actor(s, COL["hinge"], spec=.6) for s in (mleafR, fleafR, knR, mir(mleafR), mir(fleafR), mir(knR))]
    PR.render([dish_a] + closedA + wings + kick + port_a, ((470, 300, -720), (0, -70, -40), (0, 1, 0)), IMG / "tedx_r0_beauty.jpg")
    PR.render([dish_a] + closedA + wings + kick + port_a, ((-430, -560, -560), (0, -100, -40), (0, 1, 0)), IMG / "tedx_r1_low.jpg")
    PR.render([dish_a] + closedA + wings + kick + port_a, ((0, -60, -1000), (0, -60, -30), (0, 1, 0)), IMG / "tedx_r2_back.jpg", ortho=175)
    inside = [PR.actor(boxsolid(v["box"]), COL[v["color"]] if v["color"] in COL else (.6, .6, .6), .35 if v["kind"] in ("zone",) else 1.0)
              for k, v in AC.items() if v["kind"] in ("part", "zone") and not k.startswith("pack_") and k not in ("starlink_well",)]
    inside += [PR.actor(boxsolid(BC[k]["box"]), COL[BC[k]["color"]]) for k in ("pp_B", "fuse_B")]
    inside += [PR.actor(mir(boxsolid(BC[k]["box"])), COL[BC[k]["color"]]) for k in ("pp_B", "fuse_B")]
    inside += [PR.actor(boxsolid(ppA), COL["powerpole"]), PR.actor(mir(boxsolid(ppA)), COL["powerpole"])]
    inside += [PR.actor(s, COL["cable_dc"]) for s in cab.values()]
    open_ = [PR.actor(parts["A_base"], COL["A"]), PR.actor(parts["adapter"], COL["adapter"]), PR.actor(parts["well_cover"], COL["metal"]),
             PR.actor(parts["wing_base"], COL["wing"]), PR.actor(parts["wing_L_base"], COL["wing"])]
    PR.render([dish_a] + open_ + inside + real + port_a, ((0, -80, -1000), (0, -80, -20), (0, 1, 0)), IMG / "tedx_r3_open.jpg", ortho=175)
    PR.render([dish_a] + open_ + inside + real + port_a, ((330, -470, -650), (0, -90, -30), (0, 1, 0)), IMG / "tedx_r3b_open_persp.jpg")
    tW = cq.Vector(0, -P["SLIDE"], -40)
    PR.render([dish_a] + closedA + [PR.actor(parts["wing_base"].translate(tW), COL["wing"]), PR.actor(parts["wing_lid"].translate(tW), COL["wlid"]),
                                    PR.actor(parts["wing_L_base"], COL["wing"]), PR.actor(mir(parts["wing_lid"]), COL["wlid"])] + port_a
              + [PR.actor(s, COL["leg"]) for s in (mir(legR),)], ((520, -380, -560), (40, -80, -40), (0, 1, 0)), IMG / "tedx_r4_mount.jpg")
    # standing, legs at 120
    al = 120
    legO, mlO, _ = leg_solid(al)
    a = math.radians(al)
    yf, ff = kny - Ltip * math.cos(a), knf + Ltip * math.sin(a)
    Cc = (a_bot, TOP)
    g = (yf - Cc[0], z(ff) - z(Cc[1]))
    phi = -math.degrees(math.atan2(g[1], g[0]))
    stand = [d, parts["A_base"], parts["A_lid"], parts["adapter"], parts["wing_base"], parts["wing_lid"], parts["wing_L_base"], mir(parts["wing_lid"]),
             legO, mir(legO), mlO, mir(mlO)]
    org = cq.Vector(0, Cc[0], z(Cc[1]))
    mv = [s.translate(-org).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), phi) for s in stand]
    if mv[0].BoundingBox().zmax < 0:
        mv = [s.translate(-org).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), phi + 180) for s in stand]
    zmin = min(s.BoundingBox().zmin for s in mv[1:])
    gnd = cq.Solid.makeBox(900, 900, 2, cq.Vector(-450, -450, zmin - 2))
    cl = [COL["dish"], COL["A"], COL["panel"], COL["adapter"], COL["wing"], COL["wlid"], COL["wing"], COL["wlid"], COL["leg"], COL["leg"], COL["hinge"], COL["hinge"]]
    acts = [PR.actor(s, c, spec=.3) for s, c in zip(mv, cl)] + [PR.actor(gnd, (.86, .87, .88), spec=.05)]
    bb = mv[0].BoundingBox()
    cx, cy, cz = bb.center.x, bb.center.y, bb.center.z
    PR.render(acts, ((cx + 720, cy - 520, cz + 300), (cx, cy, cz - 30), (0, 0, 1)), IMG / "tedx_r5_stand.jpg")
    PR.render(acts, ((cx + 900, cy, cz + 60), (cx, cy, cz - 20), (0, 0, 1)), IMG / "tedx_r6_stand_side.jpg", ortho=230)
    # 3-view drawing
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Rectangle
    fig, axs = plt.subplots(1, 2, figsize=(14.5, 7.4), gridspec_kw=dict(width_ratios=[2.1, 1.0]))
    ax = axs[0]
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, ls="--", ec="#888"))
    ax.add_patch(MP(A_pts, closed=True, fc="#26282c", ec="k"))
    for s_ in (1, -1):
        ax.add_patch(MP([(s_ * x, y) for x, y in B_pts], closed=True, fc="#6c6f75", ec="k"))
        ax.add_patch(MP([(s_ * x, y) for x, y in [(A, TY), (A + EW, TY), (A + EW, ytop), (A, ytop)]], closed=True, fc="#26282c", ec="k"))
        x0, x1 = sorted([s_ * lg["x0"], s_ * lg["x1"]])
        ax.add_patch(Rectangle((x0, lg["y0"]), x1 - x0, lg["y1"] - lg["y0"], fc="#c9ccd1", ec="k", lw=.5))
    ax.text(0, -100, "A\n2 x LF-H + Pi\n+ all electronics", color="white", ha="center", fontsize=9)
    for s_ in (1, -1):
        ax.text(s_ * (wx0 + wx1) / 2 + s_ * 6, -125, "B wing\n1 x LF-H", ha="center", fontsize=9, color="white")
    ax.annotate("", (-xm, a_bot - 14), (xm, a_bot - 14), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, a_bot - 25, f"{2 * xm:.1f} mm", ha="center")
    ax.annotate("", (xm + 12, a_bot), (xm + 12, ytop), arrowprops=dict(arrowstyle="<->"))
    ax.text(xm + 16, (a_bot + ytop) / 2, f"{ytop - a_bot:.1f} mm", rotation=90, va="center")
    ax.axhline(-149.5, c="k", ls=":", lw=.7)
    ax.set_aspect("equal"); ax.set_xlim(-xm - 30, xm + 40); ax.set_ylim(a_bot - 36, 160)
    ax.set_title("From behind (dashed: Starlink Mini 260 x 299)", fontsize=10)
    ax2 = axs[1]
    ax2.add_patch(Rectangle((-13, -150), 13, 299, fc="#d5d7da", ec="k"))
    ax2.add_patch(MP([(0, a_bot), (TOP - cb, a_bot), (TOP, a_bot + cb), (TOP, ytop - cb), (TOP - cb, ytop), (0, ytop)], closed=True, fc="#26282c", ec="k"))
    ax2.add_patch(MP([(0, a_bot), (WT - cb, a_bot), (WT, a_bot + cb), (WT, TY - SE), (0, TY - SE)], closed=True, fc="#6c6f75", ec="k", alpha=.9))
    ax2.add_patch(Rectangle((lg["f0"], lg["y0"]), lg["f1"] - lg["f0"], lg["y1"] - lg["y0"], fc="#c9ccd1", ec="k", lw=.5))
    ax2.annotate("", (-13, a_bot - 10), (TOP, a_bot - 10), arrowprops=dict(arrowstyle="<->"))
    ax2.text(TOP / 2 - 6, a_bot - 22, f"{TOP + 13:.1f} mm incl. dish", ha="center", fontsize=8)
    ax2.text(WT + 2, -110, f"wing\n{WT:.1f}", fontsize=7)
    ax2.set_aspect("equal"); ax2.set_xlim(-30, 110); ax2.set_ylim(a_bot - 36, 160)
    ax2.set_title("Side (legs folded in the step)", fontsize=10)
    fig.tight_layout(); fig.savefig(IMG / "tedx_views.png", dpi=95); plt.close(fig)


if __name__ == "__main__":
    main()
