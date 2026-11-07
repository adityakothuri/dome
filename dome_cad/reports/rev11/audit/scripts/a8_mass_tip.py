"""Audit A8: mass, CG and tipping of Mini + A + 2B on the kickstand (independent of calc_rev10.py).
Mass: CAD volumes x ASA density x fill (two cases: 0.65 as layout.json and 1.0 solid) + datasheet / estimated masses for
bought parts (each tagged). Ground pose: the same rigid transform as assemble_rev10 (rotate about the tail-edge line), then
every solid's lowest point is checked so that only the tail edge and the panel foot touch the ground (z = 0).
Tipping: support polygon from the actual ground contacts; margin to each edge; tip-over slope = atan(margin / H)."""
import json, math, sys
from pathlib import Path
import numpy as np
import cadquery as cq
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import rev11_layout as R11  # noqa
import rev10_layout as R  # noqa
import rev11_layout  # noqa
import rev10_parts as RP  # noqa
import build_p1_cq as M    # noqa
import build_A_v41_cq as A  # noqa
import layout_p1 as L      # noqa
ST = ROOT / "step/rev11"
ld = lambda n: cq.importers.importStep(str(ST / f"dome_p1r11_{n}.step")).val()
PR = ["a_shell", "a_cover", "adapter", "well_cover", "stand_bar", "b_side_r", "b_side_l", "b_side_r_lid", "b_side_l_lid"]
P = {n: ld(n) for n in PR + ["heat_plate"]}
dish = cq.importers.importStep(str(ROOT / "references/Starlink_G4_Mini_Dish.stp")).val()
BO = RP.bought()
SRC = {"brick": "816 g BatterySpace product page", "mini": "1.10 kg Starlink Mini QSG (no kickstand)",
       "boost": "37.6 g Mean Well RSDW60 spec", "est": "ESTIMATE (audit)", "layout": "rev10/layout.json"}

def items(fill, th, panel_d=None):
    asa = 1.07e-3 * fill
    it = [("Starlink Mini", 1100.0, dish, "mini")]
    if panel_d is not None:
        it.append(("stand_panel", panel_d.Volume() * asa, panel_d, f"CAD x 1.07 x {fill}"))
    for n in PR:
        it.append((n, P[n].Volume() * asa, P[n], f"CAD x 1.07 x {fill}"))
    it.append(("heat_plate", P["heat_plate"].Volume() * 2.70e-3, P["heat_plate"], "CAD x 2.70"))
    for n, m, s in (("brick_A", 816, "brick"), ("brick_R", 816, "brick"), ("brick_L", 816, "brick"), ("pi_stack", 123, "layout"),
                    ("boost RSDW60F-24", 37.6, "boost"), ("Relay 3 Click", 20, "layout"), ("bus + fuses", 70, "layout"),
                    ("BME688 breakout", 2, "layout")):
        it.append((n, float(m), BO[n][0], s))
    for i, hg in enumerate(M.stand_hinges(L.STAND["phi"][th])):
        it.append((f"hinge {i}", 35.0, RP.to_d(hg), "est"))          # medium E6 aluminium: ESTIMATE 35 g each
    for n in [k for k in BO if k.startswith("port:")]:
        it.append((n, 12.0, BO[n][0], "est"))
    for n in ("powerpole_a_R", "powerpole_a_L", "powerpole_b_R", "powerpole_b_L"):
        it.append((n, 12.0, BO[n][0], "layout"))
    it.append(("harness A", 80.0, None, "est"))
    it.append(("pack fuse+foam R", 25.0, BO["brick_R"][0], "est")); it.append(("pack fuse+foam L", 25.0, BO["brick_L"][0], "est"))
    it.append(("screws + inserts", 30.0, P["a_cover"], "est"))
    return it

def center(s):
    if s is None:
        return np.array([0.0, -110.0, -9.5 - (L.D - 15.0)])
    c = s.Center(); return np.array([c.x, c.y, c.z])

z0 = -9.5 - L.D
def pose(th):
    t = math.radians(th)
    def f(p):   # rotate about x-axis line through (0, Y_TAIL, z0) by th, translate as assemble_rev10
        y, z = p[1] - L.Y_TAIL, p[2] - z0
        return np.array([p[0], y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)])
    def fs(s):
        return s.rotate(cq.Vector(0, L.Y_TAIL, z0), cq.Vector(1, L.Y_TAIL, z0), th).translate(cq.Vector(0, -L.Y_TAIL, -z0))
    return f, fs

out = {"tilts": []}
for th in L.KICK_TILTS:
    f, fs = pose(th)
    panel = M.build_stand_panel(L.STAND["phi"][th]); panel_d = RP.to_d(panel)
    solids = {n: fs(P[n]) for n in PR + ["heat_plate"]}
    solids["stand_panel"] = fs(panel_d); solids["Starlink Mini"] = fs(dish)
    for n in ("port: " + p["name"] for p in L.PORTS):
        solids[n] = fs(BO[n][0])
    low = {n: s.BoundingBox().zmin for n, s in solids.items()}
    zmin = min(low.values())
    # contact geometry: vertices within 0.3 mm of the ground
    contacts = []
    for n, s in solids.items():
        if low[n] - zmin < 0.3:
            for v in s.Vertices():
                if v.Z - zmin < 0.3:
                    contacts.append((v.X, v.Y))
            # sample faces too (rounded foot has few vertices)
            for e in s.Edges():
                for tt in np.linspace(0, 1, 9):
                    p = e.positionAt(tt)
                    if p.z - zmin < 0.3: contacts.append((p.x, p.y))
    pts = np.array(contacts)
    from scipy.spatial import ConvexHull
    hull = pts[ConvexHull(pts).vertices]
    for fill in (0.65, 1.0):
        it = items(fill, th, panel_d)
        m = sum(x[1] for x in it)
        cg = sum(x[1] * f(center(x[2])) for x in it) / m
        cg[2] -= zmin
        # margins: distance from CG ground projection to each hull edge (positive inside)
        c2 = cg[:2]; marg = []
        for i in range(len(hull)):
            a, b = hull[i], hull[(i + 1) % len(hull)]
            e = b - a; nrm = np.array([e[1], -e[0]]) / np.linalg.norm(e)
            d = np.dot(a - c2, nrm)
            mid = (a + b) / 2
            marg.append(dict(edge=[[round(float(v), 1) for v in a], [round(float(v), 1) for v in b]], margin_mm=round(float(d), 1),
                             tip_slope_deg=round(math.degrees(math.atan2(d, cg[2])), 1)))
        # orientation sign check: CG must be inside -> all margins same sign
        sgn = np.sign([x["margin_mm"] for x in marg])
        if (sgn < 0).all():
            for x in marg: x["margin_mm"] = -x["margin_mm"]; x["tip_slope_deg"] = -x["tip_slope_deg"]
        mins = min(x["margin_mm"] for x in marg)
        # 20 N side bump at the dish's top edge: tipping moment vs restoring about the nearest side edge
        dtop = fs(dish).BoundingBox().zmax - zmin
        row = dict(tilt=th, fill=fill, mass_kg=round(m / 1000, 3), cg_mm=[round(float(v), 1) for v in cg], ground_offset_mm=round(zmin, 3),
                   lowest_parts={k: round(v - zmin, 2) for k, v in sorted(low.items(), key=lambda kv: kv[1])[:6]},
                   support_polygon=[[round(float(v), 1) for v in p] for p in hull], edges=marg, min_margin_mm=mins,
                   min_tip_slope_deg=min(x["tip_slope_deg"] for x in marg),
                   stable_on_10deg_any_direction=min(x["tip_slope_deg"] for x in marg) > 10.0,
                   dish_top_height_mm=round(dtop, 0),
                   side_push_to_tip_N=round(m / 1000 * 9.81 * min(x["margin_mm"] for x in marg if abs(x["edge"][0][0] - x["edge"][1][0]) < 60 or True) / dtop, 1))
        out["tilts"].append(row)
        print(json.dumps({k: row[k] for k in ("tilt", "fill", "mass_kg", "cg_mm", "min_margin_mm", "min_tip_slope_deg", "lowest_parts", "side_push_to_tip_N")}))
    out.setdefault("mass_list", [(x[0], round(x[1], 1), x[3]) for x in items(0.65, th, panel_d)])
json.dump(out, open(ROOT / "reports/rev11/audit/a8_mass_tip.json", "w"), indent=1)
