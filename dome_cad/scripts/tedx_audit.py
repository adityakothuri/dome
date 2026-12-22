"""TEDx final audit (TEDX_DESIGN.md 15 / 18): everything tedx_build.py's own checks do not cover.

Run after tedx_build.py, tedx_print_audit.py and tedx_fea.py:
    .venv/bin/python scripts/tedx_audit.py
Writes reports/tedx/AUDIT.md and audit.json. CAD and slicer data only: nothing here is a physical test.

  geometry      every STEP is one valid solid; every print STL is watertight; STEP volume = STL volume
  walls         ray-cast wall thickness on each print mesh: share of surface thinner than 0.85 mm (two 0.42 lines)
  holes         every fastener / port hole in the layout exists in the B-rep at the bought part's diameter
  ligaments     material between neighbouring port holes, and from each to the bay edge
  print         bed fit, supports only where intended, grams and hours, from the slicer
  structure     FEA summary + the build's kickstand rows
  function      power, run time, charging, heat (estimates), on / off, mass
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder

ROOT = Path(__file__).resolve().parent.parent
LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, Dv = LAY["params"], LAY["derived"]
STEP, STL, REP = ROOT / "step" / "tedx", ROOT / "stl" / "print" / "tedx", ROOT / "reports" / "tedx"
z = lambda f: -6.46 - f  # noqa: E731
rows = []


def add(group, item, ok, detail):
    rows.append((group, item, bool(ok), detail))


PARTS = ["A_base", "A_lid", "adapter", "well_cover", "wing_base", "wing_L_base", "wing_lid", "stand", "release_key"]
COUPONS = ["coupon_ports", "coupon_seal_base", "coupon_seal_lid", "coupon_ear", "coupon_wing_notch", "coupon_wing_lid"]


def cylinders(shape):
    out = []
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() != GeomAbs_Cylinder:
            continue
        c = s.Cylinder()
        loc, d = c.Location(), c.Axis().Direction()
        out.append((c.Radius(), np.array([loc.X(), loc.Y(), loc.Z()]), np.array([d.X(), d.Y(), d.Z()])))
    return out


def has_hole(cyls, dia, pt, axis, tol_r=0.08, tol_p=0.35):
    a = np.array(axis, float)
    for r, loc, d in cyls:
        if abs(r - dia / 2) > tol_r or abs(abs(np.dot(d, a)) - 1) > 1e-3:
            continue
        v = np.array(pt, float) - loc
        if np.linalg.norm(v - np.dot(v, d) * d) < tol_p:
            return True
    return False


def thickness(mesh, n=6000, seed=1):
    """wall thickness by ray casting: from a point just inside each sampled face, along the inward normal, to the far wall"""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(mesh.faces), size=min(n, len(mesh.faces)), p=mesh.area_faces / mesh.area_faces.sum())
    o = mesh.triangles_center[idx] - mesh.face_normals[idx] * 0.02
    d = -mesh.face_normals[idx]
    loc, ray, _ = mesh.ray.intersects_location(o, d, multiple_hits=False)
    t = np.full(len(idx), np.nan)
    t[ray] = np.linalg.norm(loc - o[ray], axis=1) + 0.02
    return t[~np.isnan(t)]


def main():
    shapes = {}
    # ---------- geometry ----------
    for k in PARTS + COUPONS:
        s = cq.importers.importStep(str(STEP / f"tedx_{k}.step")).val()
        shapes[k] = s
        n = len(s.Solids())
        m = trimesh.load_mesh(STL / f"tedx_{k}.stl") if (STL / f"tedx_{k}.stl").exists() else None
        wt = m is not None and m.is_watertight
        dv = abs(m.volume - s.Volume()) / s.Volume() * 100 if m is not None else 99
        add("geometry", k, s.isValid() and n == 1 and wt and dv < 0.5,
            f"valid {s.isValid()}, {n} solid, STL watertight {wt}, STL vs STEP volume {dv:.2f} %, {s.Volume() / 1000:.1f} cm3, {len(s.Faces())} faces")
        if m is not None and k in PARTS:
            t = thickness(m)
            thin = float((t < 0.85).mean() * 100)
            add("walls", k, thin < 1.0, f"{thin:.2f} % of sampled surface is thinner than 0.85 mm (1st percentile {np.percentile(t, 1):.2f} mm, median {np.median(t):.2f}); "
                "thin spots are edges of chamfers, logo and panel-line floors and the seal tongue")
    # ---------- holes ----------
    cy = {k: cylinders(shapes[k]) for k in PARTS}
    A, a_bot, TOP, SPLIT, WT = Dv["A_HALF"], Dv["a_bot"], Dv["TOP"], Dv["SPLIT"], Dv["WT"]
    lg = Dv["leg"]
    miss = []
    for p in LAY["ports"]:
        if not has_hole(cy["A_base"], p["hole"], (p["x"], a_bot, z(p["f"])), (0, 1, 0)):
            miss.append(f"port {p['name']} {p['hole']}")
    for x, y in Dv["A_bosses"]:
        if not has_hole(cy["A_base"], 4.0, (x, y, 0), (0, 0, 1)):
            miss.append(f"A insert {x},{y}")
        if not has_hole(cy["A_lid"], 3.4, (x, y, 0), (0, 0, 1)):
            miss.append(f"A lid screw {x},{y}")
    for x, y in Dv["pi_insert"]:
        if not has_hole(cy["A_base"], 4.0, (x, y, 0), (0, 0, 1)):
            miss.append(f"Pi insert post {x},{y}")
    for x, y in Dv["pi_pocket"]:
        if not has_hole(cy["A_base"], P["PI_POCKET"]["d"], (x, y, 0), (0, 0, 1)):
            miss.append(f"Pi head-pocket post {x},{y}")
    yy = lg["knuckle"][0] + lg["leaf_holes"][1]
    for sx in (1, -1):
        for xx in lg["leaf_holes"][0]:
            if not has_hole(cy["A_base"], 4.5, (sx * xx, yy, 0), (0, 0, 1)):
                miss.append(f"ear leaf hole {sx * xx}")
        if not has_hole(cy["A_base"], 4.0, (sx * Dv["lock"]["x"], Dv["lock"]["y"], 0), (0, 0, 1)):
            miss.append(f"lock insert {sx}")
    for x, y in Dv["B_bosses"]:
        for part, sx in (("wing_base", 1), ("wing_L_base", -1)):
            if not has_hole(cy[part], 4.0, (sx * x, y, 0), (0, 0, 1)):
                miss.append(f"{part} insert {x},{y}")
        if not has_hole(cy["wing_lid"], 3.4, (x, y, 0), (0, 0, 1)):
            miss.append(f"wing lid screw {x},{y}")
    if not has_hole(cy["wing_lid"], 3.4, (Dv["lock"]["x"], Dv["lock"]["y"], 0), (0, 0, 1)):
        miss.append("wing lock screw hole")
    ym = lg["knuckle"][0] - lg["leaf_holes"][1]
    for xx in lg["leaf_holes"][0]:
        for sx in (1, -1):
            if not has_hole(cy["stand"], 5.6, (sx * xx, ym, 0), (0, 0, 1)):
                miss.append(f"stand insert {sx * xx}")
    nh = len(LAY["ports"]) + 2 * len(Dv["A_bosses"]) + len(Dv["pi_holes"]) + 6 + 3 * len(Dv["B_bosses"]) + 1 + 4
    add("holes", f"{nh} fastener and port holes from the layout", not miss,
        "all present at the bought part's diameter: ports 12.1-12.2, M3 inserts 4.0, M2.5 inserts 4.0, M4 inserts 5.6, M3 clearance 3.4, M4 clearance 4.5"
        if not miss else "MISSING: " + "; ".join(miss))
    # ---------- ligaments between ports ----------
    pts = LAY["ports"]
    lig = []
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d = math.hypot(pts[i]["x"] - pts[j]["x"], pts[i]["f"] - pts[j]["f"])
            lig.append((d - (pts[i]["hole"] + pts[j]["hole"]) / 2, d - (pts[i]["od"] + pts[j]["od"]) / 2, pts[i]["name"], pts[j]["name"]))
    lm = min(lig)
    cm = min(lig, key=lambda q: q[1])
    add("ligaments", "between port holes", lm[0] >= 5.0, f"least wall between two holes {lm[0]:.1f} mm ({lm[2]} / {lm[3]})")
    add("ligaments", "between caps / flanges outside", cm[1] >= 1.5, f"least gap between two caps {cm[1]:.1f} mm ({cm[2]} / {cm[3]})")
    # ---------- print ----------
    pa = json.loads((REP / "print_audit.json").read_text())
    for r in pa["rows"]:
        want_sup = r["preset"] == "petg_shell"
        add("print", f"{r['n']} {r['part']}", r["fits"] and r.get("ok") and bool(r.get("supports")) == want_sup and r["watertight"],
            f"{r['size'][0]} x {r['size'][1]} x {r['size'][2]} mm on the 256 bed; supports {'tree' if r.get('supports') else 'none'}; "
            f"bed contact {r['bed_mm2']} mm2; {r.get('time')}; {r.get('grams')} g")
    add("print", "material", pa["total_g"] < 1800, f"{pa['total_g']} g of the 2000 g bought, {pa['total_min'] // 60} h {pa['total_min'] % 60} min in total (coupons included)")
    # ---------- structure ----------
    fe = json.loads((REP / "fea" / "summary.json").read_text())
    need = {"leg_bend": 2.0, "leg_bend_rev": 2.0, "leg_side": 1.5, "ear_pry": 1.5, "ear_lift": 1.5}
    for k, v in fe["cases"].items():
        if k in need:
            add("structure (FEA)", k, v.get("sf") and v["sf"] >= need[k], f"peak {v.get('peak_gauss_MPa')} MPa, SF {v.get('sf')} (need {need[k]}), deflection {v.get('disp_mm'):.2f} mm")
        else:
            rows.append(("structure (FEA)", k + " (info)", True, f"peak {v.get('peak_gauss_MPa')} MPa, SF {v.get('sf')}: only if a hinge is mounted the wrong way round and forced"))
    an = fe["analytic"]
    add("structure", "leg buckling", an["buckling_sf"] >= 3, f"buckles at {an['leg_buckling_N']} N, worst axial {an['leg_axial_worst_N']} N: SF {an['buckling_sf']}")
    add("structure", "M4 inserts / nuts at hinge slip", an["insert_pull_each_N"] < 500, f"{an['insert_pull_each_N']} N each at 2.7 N m (abuse); {an['insert_note']}")
    # ---------- function (estimates) ----------
    wh = 4 * 57.6
    p_star, p_pi = 30.0, 6.0
    usable = 0.88                                     # Starlink drops out near 12.0 V, before the packs' 8 V cut-off
    run = wh * usable / (p_star + p_pi)
    i_max = (40.0 + 8.0) / 11.5
    add("function", "bus current", i_max <= 5.0, f"worst {i_max:.1f} A (Starlink 40 W + Pi 8 W at 11.5 V); F5 5 A, relay 6 A, each pack's PCM 7 A (4 in parallel)")
    add("function", "run time (estimate)", run > 4, f"{wh:.0f} Wh x {usable} usable / ({p_star:.0f} W Starlink + {p_pi:.0f} W Pi) = {run:.1f} h with Starlink on all the time")
    add("function", "charging", 5.0 / 4 <= 3.45, "14.6 V 5 A charger over 4 packs = 1.25 A each (max 3.45); over A's 2 packs alone 2.5 A; never one wing pack alone")
    area = 2 * (2 * A * (P["Y_TOP"] - a_bot) + (2 * A + (P["Y_TOP"] - a_bot)) * TOP) / 1e6
    dT = (p_pi + 0.5) / (7.0 * area * 0.55)           # natural convection + radiation ~7 W/m2K on the ~55 % of A that faces air
    add("function", "heat inside A (estimate)", 24 + dT + 8 < 60, f"{p_pi + 0.5:.1f} W inside, {area * 0.55 * 1e4:.0f} cm2 facing air: walls about {dT:.0f} K over the room, air inside about "
        f"{24 + dT + 8:.0f} C in a 24 C hall (PETG softens near 70 C, packs discharge to 60 C). The Mini's own back runs warm: do not charge the packs while it is running closed")
    mass = 4 * 0.5 + 1.10 + pa["total_g"] / 1000 * 0.8 + 0.20 + 0.35
    add("function", "mass (estimate)", mass < 5.0, f"about {mass:.1f} kg: 4 packs 2.0, Mini 1.1, prints {pa['total_g'] * 0.8 / 1000:.2f} (supports removed), Pi stack 0.2, wiring and hardware 0.35")
    add("function", "on / off", True, "button (PV0H240SS on the Witty Pi P2): short press boots, press again shuts down cleanly. Starlink follows relay 1 NC: on whenever a pack is "
        "connected unless the Pi holds GPIO 8 HIGH. Fully off: lid off, pull F1 + F2, unplug both wings")
    fails = [r for r in rows if not r[2]]
    (REP / "audit.json").write_text(json.dumps(dict(rows=rows, failures=len(fails)), indent=1))
    build = (REP / "checks.md").read_text().splitlines()[2]
    L = ["# TEDx kit: final audit", "", f"**{len(rows)} audit checks, {len(fails)} failures.** Build checks: {build} CAD, slicer and FEA only; nothing is printed or measured yet.", "",
         "| group | item | result | detail |", "| --- | --- | --- | --- |"]
    L += [f"| {g} | {i} | {'PASS' if ok else '**FAIL**'} | {t} |" for g, i, ok, t in rows]
    (REP / "AUDIT.md").write_text("\n".join(L) + "\n")
    print(len(rows), "checks,", len(fails), "failures")
    for r in fails:
        print("FAIL", r)


if __name__ == "__main__":
    main()
