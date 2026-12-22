"""rev14 KIT: A (2 x LF-H on edge beside the Pi, all electronics; concept_2lfh_rev14) + two slide-on B wings
(1 x LF-H each, flat) + a two-leg kickstand that folds into the step between A's back and the wings.

  A      155 wide, back 79 mm above the recess floor. Two small ears on its top corners hold A's Powerpoles.
  wings  76.8 wide each, back 57 mm (23 mm below A): a flat LF-H is 39 thick, so the wing needs no more.
         Mount: drop on from behind 12 mm low, slide 12 mm up the dish; Powerpole mates along +y into the ear.
  legs   two 6 x 20 aluminium bars lying in the step on the wings, pivoting on A's sides on Southco
         E6-10-224R-50 constant-torque hinges near the top; open 90-135 deg -> dish 42-20 deg to the ground.

Run: .venv/bin/python scripts/kit_rev14.py  -> reports/rev14/img/kit_*.jpg|png, reports/rev14/checks_kit.md, rev14/layout.json["kit"]
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import concept_2lfh_rev14 as Q  # noqa: E402  (sets the A design numbers in P.D)

P = Q.P
D = P.D
z, fl, surf, boxsolid, W, one = P.z, P.fl, P.surf, P.boxsolid, P.W, P.one
IMG, ROOT = P.IMG, P.ROOT

A = D["A_HALF"]                      # 77.5
SEAM, WALL_B = 0.6, 1.6
WING_W = 78.6                        # 71 pack + 1.3 inner clearance + walls + room for the lid's rounded outer edge
WT = 58.0                            # wing back face (A: 79)
EAR_W = 16.0                         # ear on A's top corner, holds A's Powerpole (mates along y)
TY = -40.3                           # bottom face of the ear
LEG = dict(t=6.0, h=20.0, piv_y=-12.0, piv_f=69.0, length=165.0)
HINGE = "Southco E6-10-224R-50 constant-torque hinge (2.3 N m), one per leg"


def wing_parts(dish_r, a_bot, ppf):
    x0, x1 = A + SEAM, A + SEAM + WING_W
    yt = D["Y_TOP"]
    R = D["R_OUT"]
    slab = P.rrect_prism(-x1, x1, a_bot, yt, 0, WT, R).faces("<Z").edges().fillet(D["R_BACK"])
    # keep only the wing: x >= x0, minus the notch round the ear (x < A + EAR_W + SEAM, y > TY - SEAM)
    keep = P.outline_prism([(x0, a_bot - 5), (x1 + 5, a_bot - 5), (x1 + 5, yt + 5), (A + EAR_W + SEAM, yt + 5),
                            (A + EAR_W + SEAM, TY - SEAM), (x0, TY - SEAM)], -20, WT + 5, D["R_IN"])
    outer = slab.intersect(keep).cut(W(dish_r)).cut(W(dish_r.translate(cq.Vector(0, 0, -0.5))))
    # pack and floor
    px0 = x0 + WALL_B + 1.3
    by1 = TY - SEAM - 22.5            # under the pack's Powerpole
    by0 = by1 - 110.0
    bf = max(surf(px0, px0 + 71, by0, by1), 0.0) + 0.5 + 1.6 + 0.2
    comps = {"pack": [px0, px0 + 71.0, by0, by1, bf, bf + 39.0],
             "pp_B": [A + EAR_W / 2 - 4.2, A + EAR_W / 2 + 4.2, TY - SEAM - 20.0, TY - SEAM, ppf, ppf + 15.8],
             "fuse": [A + EAR_W + SEAM + WALL_B + 1.0, A + EAR_W + SEAM + WALL_B + 41.0, by1 + 7.0, by1 + 17.0, bf, bf + 13],
             "leads": [px0, px0 + 14, by1, by1 + 6, bf + 26, bf + 38]}
    cav_in = P.rrect_prism(-x1 + WALL_B, x1 - WALL_B, a_bot + WALL_B, yt - WALL_B, -20, WT - WALL_B, R - WALL_B) \
        .faces("<Z").edges().fillet(D["R_BACK"] - WALL_B)
    cav = P.outline_prism([(x0 + WALL_B, a_bot - 5), (x1 + 5, a_bot - 5), (x1 + 5, yt + 5), (A + EAR_W + SEAM + WALL_B, yt + 5),
                           (A + EAR_W + SEAM + WALL_B, TY - SEAM - WALL_B), (x0 + WALL_B, TY - SEAM - WALL_B)],
                          bf - 0.01, WT - WALL_B, 1.0).intersect(cav_in)
    cav = W(one(cav, "_wcav").cut(dish_r.translate(cq.Vector(0, 0, -(0.5 + 1.6)))))
    shell = outer.cut(cav)
    sp = WT - 9.5
    hi = W(boxsolid([x0 - 1, x1 + 1, a_bot - 1, yt + 1, sp, WT + 5]))
    lid, base = shell.intersect(hi), shell.cut(hi)
    pp = comps["pp_B"]
    base = base.cut(W(boxsolid([pp[0] - 0.2, pp[1] + 0.2, TY - SEAM - 2.6, TY - SEAM + 1, pp[4] - 0.2, pp[5] + 0.2])))
    for i in range(5):                       # thumb grip: push here to slide the wing up the dish
        y = a_bot + 16 + i * 4.0
        lid = lid.cut(W(boxsolid([x0 + 16, x1 - 16, y, y + 1.2, WT - 0.6, WT + 1])))
    return dict(wing_base=one(base, "wing_base"), wing_lid=one(lid, "wing_lid")), comps, one(outer, "_wing_env")


def ear_parts(dish_r, a_bot, base, ppf):
    """ears on A's top corners: same height as the wings, hollow, A's Powerpole in the bottom face"""
    yt = D["Y_TOP"]
    ear = P.outline_prism([(A - 3, yt), (A + EAR_W, yt), (A + EAR_W, TY), (A - 3, TY)], 0, WT, 0)
    try:
        ear = ear.edges("|Z and >X").fillet(3.0)
        ear = ear.faces("<Z").edges(">X").fillet(6.0)
    except Exception as e_:
        print("ear fillet skipped:", e_)
    ear = ear.cut(W(dish_r)).cut(W(dish_r.translate(cq.Vector(0, 0, -0.5))))
    ef = ppf - 1.0
    pp = [A + EAR_W / 2 - 4.2, A + EAR_W / 2 + 4.2, TY, TY + 20.0, ppf, ppf + 15.8]
    pocket = boxsolid([A - 2.6, A + EAR_W - 2.0, TY + 2.0, yt - 2.0, ef, WT - 2.0])
    ear = ear.cut(W(pocket)).cut(W(boxsolid([pp[0] - 0.2, pp[1] + 0.2, TY - 1, TY + 3, pp[4] - 0.2, pp[5] + 0.2])))
    ear = ear.intersect(W(boxsolid([A - 0.01, A + EAR_W + 1, TY - 1, yt + 1, -10, WT + 1])))
    ears = ear.union(ear.mirror("YZ"))
    base = W(base).union(ears)
    # open A's side wall into the ear pocket (leads from A's Powerpole into A)
    for s in (1, -1):
        x0, x1 = sorted([s * (A - 3.0), s * (A + 0.5)])
        base = base.cut(W(boxsolid([x0, x1, TY + 2.0, -8.0, ef + 0.5, min(WT - 2.0, ef + 20.0)])))
    return one(base, "A_base_with_ears"), pp, ef


def leg_solid(alpha_deg, side):
    """one kickstand leg; alpha 0 = folded along -y on top of the wing; rotates about x through the pivot"""
    t, h, L = LEG["t"], LEG["h"], LEG["length"]
    x0 = A + SEAM + 0.5 if side > 0 else -(A + SEAM + 0.5) - t
    leg = cq.Workplane("XY").box(t, L, h).edges("|X").fillet(h / 2 - 0.5).translate((x0 + t / 2, LEG["piv_y"] - L / 2 + h / 2, z(LEG["piv_f"])))
    hinge = boxsolid([x0 - 1.5, x0 + t + 1.5, LEG["piv_y"] - 14, LEG["piv_y"] + 9.0,
                      LEG["piv_f"] - 9.0, LEG["piv_f"] + 9.0])
    s = one(leg, "_leg")
    piv = cq.Vector(0, LEG["piv_y"], z(LEG["piv_f"]))
    s = s.rotate(piv, piv + cq.Vector(1, 0, 0), alpha_deg)      # foot swings away from the dish (-z)
    return s, hinge


def stand_pose(alpha_deg, a_bot):
    """tilt of the dish to the ground with both legs at alpha: contacts = A's bottom-back corner and the leg feet"""
    L = LEG["length"] - LEG["h"] / 2
    a = math.radians(alpha_deg)
    yf, ff = LEG["piv_y"] - L * math.cos(a), LEG["piv_f"] + L * math.sin(a)
    yc, fc = a_bot + D["R_BACK"] * 0.3, D["TOP"] - D["R_BACK"] * 0.3
    tilt = math.degrees(math.atan2(ff - fc, yf - yc))
    return tilt, (yc, fc), (yf, ff)


def main():
    C, Pt, CAB, packs, inner_bot = Q.layout()
    a_bot = inner_bot - D["WALL"]
    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    dish_r = d.intersect(cq.Solid.makeBox(140, 320, 60, cq.Vector(0, -160, -40)))
    dish_full = d
    Aparts, envA = Q.build(dish_r, a_bot, Pt)
    ppf = round(fl(A, A + EAR_W, TY, D["Y_TOP"]) + 1.0, 2)      # one Powerpole height for the ear and the wing
    base, ppA, ef = ear_parts(dish_r, a_bot, Aparts["c2_base"], ppf)
    Aparts["c2_base"] = base
    wingR, wc, envW = wing_parts(dish_r, a_bot, ppf)
    mir = lambda s: s.mirror("YZ")
    wingL = {k.replace("wing", "wingL"): mir(v) for k, v in wingR.items()}
    rows = []
    for n, s in list(Aparts.items()) + list(wingR.items()):
        k = P.SOLID_COUNT.get(n, 1)
        rows.append(("valid single solid", n, s.isValid() and len(s.Solids()) == 1, f"{len(s.Solids())} solid(s), {s.Volume() / 1000:.0f} cm3"))
    # A contents vs A (incl. ears)
    sol = {k: boxsolid(v["box"]) for k, v in C.items() if v["box"][5] > v["box"][4]}
    bad = [f"{k} {s.intersect(h).Volume():.2f}" for k, s in sol.items() if not k.startswith("port_") and k != "starlink_well"
           for h in Aparts.values() if s.intersect(h).Volume() > 1e-3]
    rows.append(("A contents vs A shell (with ears)", "every part", not bad, "; ".join(bad) or "clear"))
    # wing contents
    wsol = {k: boxsolid(b) for k, b in wc.items()}
    bad = [f"{k} {s.intersect(h).Volume():.2f}" for k, s in wsol.items() if k != "pp_B" for h in wingR.values() if s.intersect(h).Volume() > 1e-3]
    rows.append(("wing contents vs wing shell", "pack, fuse, leads", not bad, "; ".join(bad) or "clear"))
    bad = [f"{a}/{b}" for (a, sa), (b, sb) in combinations(wsol.items(), 2) if sa.intersect(sb).Volume() > 1e-3]
    rows.append(("wing contents vs each other", "pack, fuse, leads, Powerpole", not bad, ", ".join(bad) or "clear"))
    # wing vs A and vs dish, at home and along the mount path
    Ash = list(Aparts.values())
    v0 = sum(w.intersect(h).Volume() for w in wingR.values() for h in Ash)
    rows.append(("wing vs A at home", "right wing (left is its mirror)", v0 < 1e-3, f"{v0:.3f} mm3"))
    for dz in (60, 20, 5, 0):
        t = cq.Vector(0, -12, -dz)
        vd = sum(w.translate(t).intersect(dish_r).Volume() for w in wingR.values())
        va = sum(w.translate(t).intersect(h).Volume() for w in wingR.values() for h in Ash)
        rows.append(("wing mounting", f"dropping on 12 mm low, {dz} mm off", vd < 1e-2 and va < 1e-2, f"dish {vd:.2f}, A {va:.2f} mm3"))
    for dy in (12, 8, 4, 1):
        t = cq.Vector(0, -dy, 0)
        vd = sum(w.translate(t).intersect(dish_r).Volume() for w in wingR.values())
        va = sum(w.translate(t).intersect(h).Volume() for w in wingR.values() for h in Ash)
        rows.append(("wing mounting", f"sliding up, {dy} mm from home", vd < 1e-2 and va < 1e-2, f"dish {vd:.2f}, A {va:.2f} mm3"))
    rows.append(("Powerpoles line up", "ear (A) / wing", abs(ppA[0] - wc["pp_B"][0]) < 0.01 and abs(ppA[2] - SEAM - wc["pp_B"][3]) < 0.01,
                 f"same x; faces {ppA[2] - wc['pp_B'][3]:.1f} mm apart at home; heights A {ppA[4]:.1f} / wing {wc['pp_B'][4]:.1f}"))
    # legs folded: clear of A, wings, dish
    legR, hinR = leg_solid(0, 1)
    vl = sum(legR.intersect(h).Volume() for h in Ash + list(wingR.values())) + legR.intersect(dish_r).Volume()
    rows.append(("kickstand folded", "leg vs A, wing, dish", vl < 1e-2, f"{vl:.3f} mm3; leg back at f {LEG['piv_f'] + LEG['h'] / 2:.0f} (A back {D['TOP']})"))
    tilts = []
    for al in (90, 100, 110, 120, 135):
        legO, _ = leg_solid(al, 1)
        vv = legO.intersect(dish_r).Volume() + sum(legO.intersect(w).Volume() for w in wingR.values())
        tilt, _, _ = stand_pose(al, a_bot)
        tilts.append((al, round(tilt, 1)))
        rows.append(("kickstand open", f"leg at {al} deg", vv < 1e-2, f"dish to ground {tilt:.0f} deg; leg clear of dish and wing ({vv:.2f} mm3)"))
    fails = [r for r in rows if not r[2]]
    xm = A + SEAM + WING_W
    nums = dict(overall=[round(2 * xm, 1), round(D["Y_TOP"] - a_bot, 1)], depth_A_incl_dish=round(D["TOP"] + 13.0, 1),
                depth_wing_incl_dish=round(WT + 13.0, 1), past_each_dish_side=round(xm - 130, 1),
                hang_below_bottom_edge=round(-149.5 - a_bot, 1), energy_Wh=230.4, packs=4, tilts=tilts,
                checks=len(rows), failures=len(fails))
    lay = json.loads(P.LAYOUT.read_text())
    lay["kit"] = dict(numbers=nums, wing=wc, ear_powerpole=ppA, leg=LEG, hinge=HINGE, wing_top=WT)
    P.LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    (ROOT / "reports" / "rev14" / "checks_kit.md").write_text(
        "# rev14 kit (A + 2 wings + kickstand): checks\n\n" + f"{len(rows)} checks, {len(fails)} failures.\n\n| group | item | result | detail |\n"
        "| --- | --- | --- | --- |\n" + "\n".join(f"| {g} | {i} | {'PASS' if ok else '**FAIL**'} | {t} |" for g, i, ok, t in rows) + "\n")
    print(json.dumps(nums))
    for r in fails:
        print("FAIL", r)

    # ---------------- renders ----------------
    import batteries_rev14 as BT
    COL = dict(P.COL)
    COL.update(wing=(.40, .41, .43), wlid=(.45, .46, .48), leg=(.72, .74, .77))
    lp, _ = BT.build_LFH(lead_len=8.0)
    realA = []
    for k, (sx, b) in packs.items():
        c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
        cols = [(0, 1, 0), (1, 0, 0), (0, 0, -1)] if sx > 0 else [(0, -1, 0), (-1, 0, 0), (0, 0, -1)]
        realA += P.bat_actors(BT.placed(lp, cols, c), show_cells=True)
    pb = wc["pack"]
    cW = ((pb[0] + pb[1]) / 2, (pb[2] + pb[3]) / 2, z((pb[4] + pb[5]) / 2))
    wpackR = BT.placed(lp, [(0, -1, 0), (0, 0, 1), (-1, 0, 0)], cW)      # leads at the top end, PCM toward A
    wpackL = BT.placed(lp, [(0, -1, 0), (0, 0, -1), (1, 0, 0)], (-cW[0], cW[1], cW[2]))
    realW = P.bat_actors(wpackR, show_cells=True) + P.bat_actors(wpackL, show_cells=True)
    dish_a = P.actor(dish_full, COL["dish"], spec=.15)
    ports = [P.actor(cq.Solid.makeCylinder(7.5 if p["hole"] > 10 else 5.0, 5, cq.Vector(p["x"], a_bot + 1.2, z(p["f"])), cq.Vector(0, -1, 0)), COL["port"], spec=.7)
             for p in Pt]
    Acl = [P.actor(Aparts["c2_base"], COL["A"]), P.actor(Aparts["c2_lid"], COL["panel"]), P.actor(Aparts["c2_adapter"], COL["adapter"])]
    Wcl = [P.actor(wingR["wing_base"], COL["wing"]), P.actor(wingR["wing_lid"], COL["wlid"]),
           P.actor(wingL["wingL_base"], COL["wing"]), P.actor(wingL["wingL_lid"], COL["wlid"])]
    legsF = [P.actor(leg_solid(0, s)[0], COL["leg"], spec=.8, sp=60) for s in (1, -1)] + \
            [P.actor(leg_solid(0, s)[1], (.15, .15, .16)) for s in (1, -1)]
    P.render([dish_a] + Acl + Wcl + legsF + ports, ((470, 300, -720), (0, -70, -40), (0, 1, 0)), IMG / "kit_r0_beauty.jpg")
    P.render([dish_a] + Acl + Wcl + legsF + ports, ((-430, -560, -560), (0, -100, -40), (0, 1, 0)), IMG / "kit_r1_low.jpg")
    P.render([dish_a] + Acl + Wcl + legsF + ports, ((0, -60, -1000), (0, -60, -30), (0, 1, 0)), IMG / "kit_r2_back.jpg", ortho=175)
    # inside: lids off
    inside = [P.actor(boxsolid(v["box"]), COL[v["color"]], .35 if v["color"] in ("zone", "cablebay") else 1.0)
              for k, v in C.items() if v["box"][5] > v["box"][4] and not k.startswith("pack_") and v["color"] != "access"]
    inside += [P.actor(boxsolid(wc["fuse"]), COL["bus"]), P.actor(boxsolid(wc["pp_B"]), COL["powerpole"]),
               P.actor(boxsolid(wc["fuse"]).mirror("YZ"), COL["bus"]), P.actor(boxsolid(wc["pp_B"]).mirror("YZ"), COL["powerpole"]),
               P.actor(boxsolid(ppA), COL["powerpole"]), P.actor(boxsolid(ppA).mirror("YZ"), COL["powerpole"])]
    cab = [P.actor(P.tube(v["pts"], v["R"], v["od"]), COL[v["color"]], spec=.5) for v in CAB.values()]
    P.render([dish_a, P.actor(Aparts["c2_base"], COL["A"]), P.actor(Aparts["c2_adapter"], COL["adapter"]),
              P.actor(wingR["wing_base"], COL["wing"]), P.actor(wingL["wingL_base"], COL["wing"])] + inside + realA + realW + cab + ports,
             ((0, -80, -1000), (0, -80, -20), (0, 1, 0)), IMG / "kit_r3_open.jpg", ortho=175)
    # mounting: right wing 12 mm low and 40 mm off, left wing home
    t = cq.Vector(0, -12, -40)
    P.render([dish_a] + Acl + [P.actor(wingR["wing_base"].translate(t), COL["wing"]), P.actor(wingR["wing_lid"].translate(t), COL["wlid"]),
                               P.actor(wingL["wingL_base"], COL["wing"]), P.actor(wingL["wingL_lid"], COL["wlid"])]
             + [P.actor(leg_solid(0, -1)[0], COL["leg"], spec=.8), P.actor(leg_solid(0, -1)[1], (.15, .15, .16))] + ports,
             ((520, -380, -560), (40, -80, -40), (0, 1, 0)), IMG / "kit_r4_mount.jpg")
    # standing on a table, legs at 120 deg
    al = 120
    tilt, Cc, Ff = stand_pose(al, a_bot)
    g = (Ff[0] - Cc[0], z(Ff[1]) - z(Cc[1]))
    phi = -math.degrees(math.atan2(g[1], g[0]))
    stand = [dish_full] + list(Aparts.values()) + list(wingR.values()) + list(wingL.values()) + [leg_solid(al, s)[0] for s in (1, -1)] + \
            [leg_solid(al, s)[1] for s in (1, -1)]
    origin = cq.Vector(0, Cc[0], z(Cc[1]))
    moved = [s.translate(-origin).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), phi) for s in stand]
    # dish must sit above the ground line: if not, flip
    if moved[0].BoundingBox().zmax < 0:
        moved = [s.translate(-origin).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), phi + 180) for s in stand]
    zmin = min(s.BoundingBox().zmin for s in moved[1:])
    ground = cq.Solid.makeBox(900, 900, 2, cq.Vector(-450, -450, zmin - 2))
    cols = [COL["dish"], COL["A"], COL["panel"], COL["adapter"], COL["wing"], COL["wlid"], COL["wing"], COL["wlid"], COL["leg"], COL["leg"],
            (.15, .15, .16), (.15, .15, .16)]
    acts = [P.actor(s, c, spec=.3) for s, c in zip(moved, cols)] + [P.actor(ground, (.86, .87, .88), spec=.05)]
    bb = moved[0].BoundingBox()
    cx, cy, cz = (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2
    P.render(acts, ((cx + 720, cy - 520, cz + 300), (cx, cy, cz - 30), (0, 0, 1)), IMG / "kit_r5_stand.jpg")
    P.render(acts, ((cx + 900, cy, cz + 60), (cx, cy, cz - 20), (0, 0, 1)), IMG / "kit_r6_stand_side.jpg", ortho=230)

    # ---------------- 3-view drawing ----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, FancyBboxPatch
    fig, axs = plt.subplots(1, 2, figsize=(14, 7.2), gridspec_kw=dict(width_ratios=[2.0, 1.0]))
    ax = axs[0]
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, ls="--", ec="#888"))
    ax.add_patch(FancyBboxPatch((-A + 10, a_bot + 10), 2 * A - 20, D["Y_TOP"] - a_bot - 20, boxstyle="round,pad=10", fc="#2b2d31", ec="k"))
    for s in (1, -1):
        x0, x1 = sorted([s * (A + SEAM), s * xm])
        ax.add_patch(FancyBboxPatch((x0 + 10, a_bot + 10), x1 - x0 - 20, (TY - SEAM) - a_bot - 20, boxstyle="round,pad=10", fc="#6b6e74", ec="k"))
        e0, e1 = sorted([s * A, s * (A + EAR_W)])
        ax.add_patch(Rectangle((e0, TY), e1 - e0, D["Y_TOP"] - TY, fc="#2b2d31", ec="k"))
        l0, l1 = sorted([s * (A + SEAM + 0.5), s * (A + SEAM + 0.5 + LEG["t"])])
        ax.add_patch(Rectangle((l0, LEG["piv_y"] - LEG["length"]), l1 - l0, LEG["length"], fc="#b8bcc2", ec="k", lw=.5))
    ax.text(0, -95, "A\n2 x LF-H + Pi + all electronics", color="white", ha="center", fontsize=9)
    ax.text(A + SEAM + WING_W / 2, -110, "B wing\n1 x LF-H", ha="center", fontsize=9, color="white")
    ax.text(-(A + SEAM + WING_W / 2), -110, "B wing\n1 x LF-H", ha="center", fontsize=9, color="white")
    ax.annotate("", (-xm, a_bot - 14), (xm, a_bot - 14), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, a_bot - 24, f"{2 * xm:.0f} mm", ha="center")
    ax.annotate("", (xm + 12, a_bot), (xm + 12, D["Y_TOP"]), arrowprops=dict(arrowstyle="<->"))
    ax.text(xm + 16, (a_bot + D["Y_TOP"]) / 2, f"{D['Y_TOP'] - a_bot:.0f} mm", rotation=90, va="center")
    ax.axhline(-149.5, c="k", ls=":", lw=.7)
    ax.text(-xm, -146, "dish bottom edge", fontsize=7)
    ax.set_aspect("equal"); ax.set_xlim(-xm - 30, xm + 40); ax.set_ylim(a_bot - 34, 160)
    ax.set_title("From behind (dashed: Starlink Mini 260 x 299)", fontsize=10)
    ax2 = axs[1]
    ax2.add_patch(Rectangle((-13, -150), 13, 299, fc="#d5d7da", ec="k"))
    ax2.text(-6.5, 60, "dish", rotation=90, ha="center", fontsize=8)
    ax2.add_patch(FancyBboxPatch((0, a_bot), D["TOP"], D["Y_TOP"] - a_bot, boxstyle="round,pad=0,rounding_size=8", fc="#2b2d31", ec="k"))
    ax2.add_patch(Rectangle((0, a_bot), WT, (TY - SEAM) - a_bot, fc="#6b6e74", ec="k", alpha=.9))
    ax2.add_patch(Rectangle((LEG["piv_f"] - LEG["h"] / 2, LEG["piv_y"] - LEG["length"]), LEG["h"], LEG["length"], fc="#b8bcc2", ec="k", lw=.5))
    ax2.annotate("", (-13, a_bot - 10), (D["TOP"], a_bot - 10), arrowprops=dict(arrowstyle="<->"))
    ax2.text(D["TOP"] / 2 - 6, a_bot - 22, f"{D['TOP'] + 13:.0f} mm incl. dish", ha="center", fontsize=8)
    ax2.text(WT + 2, -100, f"wing back\n{WT:.0f}", fontsize=7)
    ax2.set_aspect("equal"); ax2.set_xlim(-30, 110); ax2.set_ylim(a_bot - 34, 160)
    ax2.set_title("Side (kickstand folded in the step)", fontsize=10)
    fig.tight_layout(); fig.savefig(IMG / "kit_views.png", dpi=95); plt.close(fig)


if __name__ == "__main__":
    main()
