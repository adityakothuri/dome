"""rev14 alternative: ONE enclosure, four BatterySpace LF-H1P6S4R2WRH-V1 packs (4 x 57.6 = 230.4 Wh) sandwiched
two each side of the Pi stack inside A. No side packs, no Powerpoles. Simple model for a buy / no-buy comparison
against the K157 + 2 B-pack kit (product_rev14.py).

Layout from the dish up (x across, y up the dish, f above the recess floor):
  top band (y -6..-55): Starlink cable bay over the plug well (centre), GV-5 flat on the raised top-left corner,
                        boost / relay / bus / desiccant on the top-right, port cluster on the left end face
  pack band:            [LF-H][LF-H][Pi stack][LF-H][LF-H], each pack flat (39 thick), 110 down the dish
  bottom band:          the four pack leads and their own 10 A fuses, harness up over the outer packs

Same rules and helpers as product_rev14 (heightfield floors, dish cut, clamshell lid, checks).
Run: .venv/bin/python scripts/concept_4lfh_rev14.py   -> reports/rev14/img/c4_*.jpg|png, rev14/layout.json["concept_4lfh"]
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import product_rev14 as P  # noqa: E402

D = P.D
D.update(TOP=63.0, A_HALF=178.5, R_OUT=12.0, R_BACK=8.0, M_W=0.0, SEAM=0.0, TAB_W=0.0, LOGO_W=80.0, LOGO_Y=-95.0)
IMG, ROOT = P.IMG, P.ROOT
z, fl, surf, boxsolid, W, one = P.z, P.fl, P.surf, P.boxsolid, P.W, P.one
LF = (71.0, 110.0, 39.0)            # pack in place: x, y, f


def layout():
    A, Wl = D["A_HALF"], D["WALL"]
    top_in = D["TOP"] - D["LID"]
    C = {}
    C["starlink_well"] = dict(box=[-27, 26, -40, -5, 0, 12], color="metal", part="Starlink Mini DC + Ethernet plugs in the v41 plug well")
    C["gland_dc_M12"] = dict(box=[-16.5, 2.5, -34.5, -15.5, 12.3, 27.3], color="metal", part="M12 cable gland, Starlink DC")
    C["gland_eth_M16"] = dict(box=[3, 25, -40.5, -18.5, 12.3, 29.3], color="metal", part="M16 split cable gland, Starlink Ethernet")
    C["starlink_cable_bay"] = dict(box=[-16.6, 26, -40.5, -16.6, 29.6, top_in - 0.2], color="cablebay", part="reserved: Starlink cable bay")
    yb1 = -60.0                      # top of the pack band (below the port cluster)
    yb0 = yb1 - LF[1]
    # Pi in the middle, USB / Ethernet end up; plug room under the cable bay
    C["pi_plug_room"] = dict(box=[-31, 31, yb1 - 4.5, -41.0, D["FLOOR"] + 2.5, D["FLOOR"] + 24.5], color="zone",
                             part="reserved: right-angle RJ45 (Starlink), USB-A (AudioMoth), USB WiFi dongle")
    C["pi_stack"] = dict(box=[-31, 31, yb1 - 4.6 - 90, yb1 - 4.6, D["FLOOR"] + 2.5, D["FLOOR"] + 49.5], color="pi",
                         part="Pi 5 + NVMe Base + 2 TB SSD + Witty Pi 5 HAT+, 62 x 90 x 47")
    packs = {}
    xs = [31.6, 31.6 + LF[0] + 0.8]            # inner, outer (right side); mirrored for the left
    for side, sx in (("R", 1), ("L", -1)):
        for i, x0 in enumerate(xs):
            a, b = sorted([sx * x0, sx * (x0 + LF[0])])
            f0 = fl(a, b, yb0, yb1)
            nm = f"pack_{side}{'in' if i == 0 else 'out'}"
            C[nm] = dict(box=[a, b, yb0, yb1, f0, f0 + LF[2]], color="battery",
                         part="BatterySpace LF-H1P6S4R2WRH-V1, 110 x 39 x 71, 57.6 Wh, flat; PCM end toward the Pi, leads out of the low end")
            packs[nm] = (sx, C[nm]["box"])
    # bottom band: four pack fuses + lead runs
    fb = yb0 - 0.5
    C["pack_fuses"] = dict(box=[-150.0, 150.0, fb - 9.0, fb, D["FLOOR"], D["FLOOR"] + 14.0], color="bus",
                           part="four inline ATO holders, 10 A, one on each pack's + lead, in the band below the packs")
    C["harness_over_R"] = dict(box=[xs[1] + 2, xs[1] + 30, yb0, yb1 + 0.5, C["pack_Rout"]["box"][5] + 0.6, top_in - 0.4], color="zone",
                               part="reserved: fused pack leads up over the outer right pack to the bus")
    C["harness_over_L"] = dict(box=[-(xs[1] + 30), -(xs[1] + 2), yb0, yb1 + 0.5, C["pack_Lout"]["box"][5] + 0.6, top_in - 0.4], color="zone",
                               part="reserved: fused pack leads (left) up over the outer left pack, then along the top wall")
    # top band
    mf = fl(-128, -44.8, -54.5, -6.7)
    C["mppt_gv5"] = dict(box=[-128.0, -44.8, -54.5, -6.7, mf, mf + 12.2], color="mppt", part="Genasun GV-5-MOD-LFP 5 A MPPT, flat on the raised top-left")
    bo0 = fl(30, 88, -38, -8)
    C["boost_24V"] = dict(box=[30.0, 88.0, -38.0, -8.0, bo0, bo0 + 22.0], color="boost", part="24 V 2.5 A boost (RSDW60F-24) on a 58 x 30 carrier, flat")
    r0 = fl(90, 147.15, -34, -8.6)
    C["relay_3click"] = dict(box=[90.0, 147.15, -34.0, -8.6, r0, r0 + 20.0], color="relay", part="MIKROE Relay 3 Click, flat")
    b0 = fl(150, 171, -30, -8)
    C["bus_fuses"] = dict(box=[150.0, 171.0, -30.0, -8.0, b0, b0 + 24.0], color="bus", part="WAGO 221-415 bus + inline ATO holders (main, MPPT, boost, Witty Pi)")
    dz = fl(150, 175, -54, -33)
    C["desiccant"] = dict(box=[150.0, 175.0, -54.0, -33.0, dz, dz + 10], color="zone", part="silica gel 10 g")
    C["bme688"] = dict(box=[33.0, 52.0, -54.5, -40.5, 40.0, 45.0], color="sensor", part="Adafruit BME688 beside the Pi's top end")
    C["harness_top"] = dict(box=[-128.0, 149.0, yb1 + 0.5, yb1 + 1.4, 50.0, top_in - 0.4], color="zone",
                            part="reserved: thin run along the top of the pack band (MPPT out, left pack leads) to the bus")
    # ports: one cluster on the LEFT END face (no side packs now), pointing out along -x
    Pt = []
    spec = [("pv", -22.5, 33.5, 12.4), ("rpsma", -37.5, 33.5, 6.8), ("pushbutton", -52.5, 33.5, 12.4),
            ("usbc", -22.5, 17.0, 12.4), ("status_led", -37.5, 17.0, 5.2), ("vent", -52.5, 17.0, 12.4)]
    xe = -A + Wl
    for nm, y, f, hole in spec:
        C["port_" + nm] = dict(box=[xe, xe + 19.0, y - 7, y + 7, f - 7, f + 7], color="port", part=nm)
        Pt.append(dict(name=nm, y=y, f=f, hole=hole))
    # cables
    fe = 47.5
    fd = top_in - 0.4 - 2.5
    CAB = {"cable_eth": dict(od=3.8, R=15.5, minR=4.0, color="cable_eth", pts=[(14, -29.5, 29.3), (14, -29.5, fe), (14, -61, fe), (14, -61, 31.0)]),
           "cable_dc": dict(od=5.0, R=18.0, minR=3.0, color="cable_dc", pts=[(-7, -25, 27.3), (-7, -25, fd), (40, -25, fd)])}
    # the Ethernet lands in the plug room: make sure the room reaches its landing point
    C["pi_plug_room"]["box"][2] = min(C["pi_plug_room"]["box"][2], -63.0)
    C["pi_stack"]["box"][3] = C["pi_plug_room"]["box"][2] - 0.5
    C["pi_stack"]["box"][2] = C["pi_stack"]["box"][3] - 90.0
    inner_bot = fb - 9.5
    p = C["pi_stack"]["box"]
    rr_ = D["R_BACK"] - Wl
    need = D["R_BACK"] - math.sqrt(max(rr_ ** 2 - (max(p[5], C["pack_Rin"]["box"][5]) - (D["TOP"] - D["R_BACK"])) ** 2, 0.0))
    inner_bot = round(min(inner_bot, p[2] - (need - Wl) - 0.3), 1)
    return C, Pt, CAB, packs, inner_bot


def build(dish_r, a_bot, Pt):
    T, A, Wl, SP = D["TOP"], D["A_HALF"], D["WALL"], D["SPLIT"] + 5.5
    slab = P.rrect_prism(-A, A, a_bot, D["Y_TOP"], 0, T, D["R_OUT"]).faces("<Z").edges().fillet(D["R_BACK"])
    right = W(cq.Solid.makeBox(250, 600, 300, cq.Vector(0, -400, -200)))
    outer_r = slab.intersect(right).cut(W(dish_r)).cut(W(dish_r.translate(cq.Vector(0, 0, -0.5))))
    cav = W(boxsolid([0, A - Wl, a_bot + Wl, D["Y_TOP"] - Wl - 2.0, -5, T - D["LID"]]))
    cav = W(one(cav, "_c4cav0").cut(dish_r))      # floor clearance comes from the heightfield columns below
    cav = cav.cut(W(boxsolid([-1, A + 1, a_bot - 1, D["Y_TOP"] + 1, -10, D["FLOOR"]])))
    cols, _ = P.hf_columns(0.0, A + 2, a_bot - 2, D["Y_TOP"] + 2, r=D["SLOPE_FLOOR"], add=D["SLOPE_FLOOR"] + 0.5)
    cav = W(one(cav, "_c4cav1").cut(*cols.Solids()))
    sl_in = P.rrect_prism(-A + Wl, A - Wl, a_bot + Wl, D["Y_TOP"] - Wl, -20, T - Wl, D["R_OUT"] - Wl).faces("<Z").edges().fillet(D["R_BACK"] - Wl)
    cav = cav.intersect(sl_in)
    shell = outer_r.cut(cav)
    hi = W(boxsolid([-1, A + 1, a_bot - 1, D["Y_TOP"] + 1, SP, T + 5]))
    lid_r, base_r = shell.intersect(hi), shell.cut(hi)
    adapter_r = base_r.intersect(W(boxsolid([0, A, a_bot, D["Y_TOP"], -1, 3.0])))
    base_r = base_r.cut(W(boxsolid([0, A, a_bot, D["Y_TOP"], -1, 3.0])))
    mir = lambda w: w.mirror("YZ")
    base, lid, adapter = base_r.union(mir(base_r)), lid_r.union(mir(lid_r)), adapter_r.union(mir(adapter_r))
    well = W(boxsolid([-27.3, 26.3, -40.3, -4.7, -1, 12.3]))
    base, adapter = base.cut(well), adapter.cut(well)
    # port bay + holes on the left end face
    bay = cq.Workplane("YZ").workplane(offset=-A - 2).center(-37.5, z(25.25)).rect(46, 33).extrude(2 + 1.2).edges("|X").fillet(5)
    base = base.cut(bay)
    for p in Pt:
        base = base.cut(W(cq.Solid.makeCylinder(p["hole"] / 2, 10, cq.Vector(-A - 2, p["y"], z(p["f"])), cq.Vector(1, 0, 0))))
    try:
        from svg_logo import logo_cutter
        cutter, _ = logo_cutter(D["LOGO_W"], D["LOGO_DEPTH"], (0.0, D["LOGO_Y"], z(T)), (-1, 0, 0), (0, 0, -1))
        lid = W(one(lid, "c4_lid").cut(*cutter.Solids()))
    except Exception as e:
        print("logo skipped:", e)
    return {k: one(v, k) for k, v in dict(c4_base=base, c4_lid=lid, c4_adapter=adapter).items()}, one(slab, "_c4_env")


def main():
    C, Pt, CAB, packs, inner_bot = layout()
    a_bot = inner_bot - D["WALL"]
    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    dish_r = d.intersect(cq.Solid.makeBox(140, 320, 60, cq.Vector(0, -160, -40)))
    parts, env = build(dish_r, a_bot, Pt)
    cables = {k: P.tube(v["pts"], v["R"], v["od"]) for k, v in CAB.items()}
    rows = []
    for n, s in parts.items():
        k = P.SOLID_COUNT.get(n, 1)
        rows.append(("valid single solid", n, s.isValid() and k == 1, f"{k} solid(s), {s.Volume()/1000:.0f} cm3"))
    sol = {k: boxsolid(v["box"]) for k, v in C.items() if v["box"][5] > v["box"][4]}
    sol.update(cables)
    allowed = {frozenset(("cable_eth", "starlink_cable_bay")), frozenset(("cable_dc", "starlink_cable_bay")),
               frozenset(("cable_eth", "pi_plug_room"))}
    bad = [f"{a}/{b} {sa.intersect(sb).Volume():.1f}" for (a, sa), (b, sb) in combinations(sol.items(), 2)
           if frozenset((a, b)) not in allowed and sa.intersect(sb).Volume() > 1e-3]
    rows.append(("component vs component", f"{len(sol)} parts and zones", not bad, "; ".join(bad) or "no overlaps"))
    hous = list(parts.values())
    bad = [f"{k} {s.intersect(h).Volume():.1f}" for k, s in sol.items() if not k.startswith("port_") and k != "starlink_well"
           for h in hous if s.intersect(h).Volume() > 1e-3]
    rows.append(("component vs housing", "every part vs base, lid, adapter", not bad, "; ".join(bad) or "clear"))
    out = [f"{k} {s.Volume() - s.intersect(env).Volume():.1f}" for k, s in sol.items() if k != "starlink_well"
           and s.Volume() - s.intersect(env).Volume() > 1e-2]
    rows.append(("inside the enclosure", "every part", not out, "; ".join(out) or "all inside"))
    for k, v in C.items():
        b = v["box"]
        su = surf(b[0], b[1], b[2], b[3])
        if k != "starlink_well" and not k.startswith("port_"):
            rows.append(("above the dish", k, b[4] >= su + 2.0, f"bottom {b[4]:.1f}, dish {su:.1f}"))
    for k, v in CAB.items():
        rows.append(("cable bend", k, v["R"] >= v["minR"] * v["od"], f"R {v['R']} = {v['R'] / v['od']:.1f} x OD"))
    fails = [r for r in rows if not r[2]]
    A = D["A_HALF"]
    nums = dict(size=[2 * A, round(D["Y_TOP"] - a_bot, 1)], depth_incl_dish=round(D["TOP"] + 13.02, 1),
                hang_below_bottom_edge=round(-149.5 - a_bot, 1), past_each_dish_side=round(A - 130, 1),
                energy_Wh=round(4 * 57.6, 1), cell_mass_kg=2.0, checks=len(rows), failures=len(fails),
                pack_tops=[round(v["box"][5], 1) for k, v in C.items() if k.startswith("pack_")])
    lay = json.loads(P.LAYOUT.read_text())
    lay["concept_4lfh"] = dict(design={k: D[k] for k in ("TOP", "A_HALF", "R_OUT", "R_BACK", "SPLIT")}, components=C, numbers=nums)
    P.LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    (ROOT / "reports" / "rev14" / "checks_4lfh.md").write_text(
        "# 4 x LF-H in A: checks\n\n" + f"{len(rows)} checks, {len(fails)} failures.\n\n| group | item | result | detail |\n| --- | --- | --- | --- |\n"
        + "\n".join(f"| {g} | {i} | {'PASS' if ok else '**FAIL**'} | {t} |" for g, i, ok, t in rows) + "\n")
    print(json.dumps(nums))
    for r in fails:
        print("FAIL", r)
    # renders
    import batteries_rev14 as BT
    lp, _ = BT.build_LFH(lead_len=8.0)
    real = []
    for k, (sx, b) in packs.items():
        c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
        cols = [(0, 1, 0), (0, 0, -1), (-1, 0, 0)] if sx > 0 else [(0, 1, 0), (0, 0, 1), (1, 0, 0)]
        real += P.bat_actors(BT.placed(lp, cols, c), show_cells=True)
    COL = P.COL
    dish_a = P.actor(d, COL["dish"], spec=.15)
    ports = [P.actor(cq.Solid.makeCylinder(7.5, 6, cq.Vector(-A - 4.8, p["y"], z(p["f"])), cq.Vector(1, 0, 0)), COL["port"], spec=.7) for p in Pt]
    closed = [P.actor(parts["c4_base"], COL["A"]), P.actor(parts["c4_lid"], COL["panel"]), P.actor(parts["c4_adapter"], COL["adapter"])]
    inside = [P.actor(boxsolid(v["box"]), COL[v["color"]], .35 if v["color"] in ("zone", "cablebay") else 1.0)
              for k, v in C.items() if v["box"][5] > v["box"][4] and not k.startswith("pack_")]
    cab = [P.actor(cables[k], COL[v["color"]], spec=.5) for k, v in CAB.items()]
    open_ = [P.actor(parts["c4_base"], COL["A"]), P.actor(parts["c4_adapter"], COL["adapter"])]
    P.render([dish_a] + closed + ports, ((420, 260, -700), (0, -60, -40), (0, 1, 0)), IMG / "c4_r0_beauty.jpg")
    P.render([dish_a] + closed + ports, ((-420, -560, -520), (0, -90, -30), (0, 1, 0)), IMG / "c4_r1_low.jpg")
    P.render([dish_a] + open_ + inside + real + cab + ports, ((0, -80, -1000), (0, -80, -20), (0, 1, 0)), IMG / "c4_r3_open_top.jpg", ortho=200)
    P.render([dish_a] + open_ + inside + real + cab + ports, ((330, -470, -650), (0, -90, -30), (0, 1, 0)), IMG / "c4_r3_open.jpg")
    P.render([dish_a] + closed + ports, ((0, -900, -40), (0, -120, -40), (0, 0, -1)), IMG / "c4_r5_bottom.jpg", size=(1500, 600), ortho=200)
    # plan + side
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 11), gridspec_kw=dict(height_ratios=[1.6, 1]))
    ax.contourf(P.XS, P.YS, P.S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.22)
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, ls="--", ec="#777"))
    ax.add_patch(Rectangle((-A, a_bot), 2 * A, D["Y_TOP"] - a_bot, fill=False, ec="#222", lw=1.6))
    lab = {"pi_stack": "Pi 5 stack", "mppt_gv5": "GV-5 MPPT", "boost_24V": "24 V boost", "relay_3click": "relay", "bus_fuses": "bus",
           "pack_fuses": "4 pack fuses", "starlink_cable_bay": "cable\nbay", "bme688": "BME", "desiccant": "desic."}
    for k, v in C.items():
        b = v["box"]
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=P.hx_(COL[v["color"]]), alpha=.45 if v["color"] in ("zone", "cablebay") else .8,
                               ec="k", lw=.4))
        t = "LF-H 57.6 Wh\n110 x 71 x 39" if k.startswith("pack_") else lab.get(k)
        if t:
            ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, t, ha="center", va="center", fontsize=7)
    for k, v in CAB.items():
        xy = np.array([[q[0], q[1]] for q in v["pts"]])
        ax.plot(xy[:, 0], xy[:, 1], c=P.hx_(COL[v["color"]]), lw=2.4)
    ax.axhline(-149.5, c="k", ls=":", lw=.8)
    ax.text(0, a_bot - 14, f"{2 * A:.0f} wide x {D['Y_TOP'] - a_bot:.0f} tall x {D['TOP'] + 13.0:.0f} deep incl. dish; "
            f"hangs {-149.5 - a_bot:.0f} mm below the dish, {A - 130:.0f} mm past each side", ha="center", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(-A - 12, A + 12); ax.set_ylim(a_bot - 22, 12)
    ax.set_title("4 x LF-H in A, from behind with the lid off (to scale, mm; dashed = dish outline)", fontsize=10)
    xsec = 0.0
    for k in ("pack_Lout", "pack_Lin", "pi_stack", "pack_Rin", "pack_Rout"):
        b = C[k]["box"]
        ax2.add_patch(Rectangle((b[0], b[4]), b[1] - b[0], b[5] - b[4], fc=P.hx_(COL[C[k]["color"]]), ec="k", alpha=.85))
    j = int(np.argmin(abs(P.YS - (C["pack_Rin"]["box"][3]))))
    ax2.plot(P.XS, P.S[j, :], c="#777", lw=1.0, label="dish back at the top of the pack band")
    j2 = int(np.argmin(abs(P.YS - (C["pack_Rin"]["box"][2]))))
    ax2.plot(P.XS, P.S[j2, :], c="#777", ls=":", lw=1.0, label="dish back at the bottom of the pack band")
    ax2.axhline(D["TOP"] - D["LID"], c="#222", ls="--", lw=.6)
    ax2.axhline(D["TOP"], c="#222", lw=1.2)
    ax2.text(-A + 4, D["TOP"] + 1.5, f"back face {D['TOP']} mm above the recess floor (K157 kit: 57.5)", fontsize=8)
    ax2.set_xlim(-A - 8, A + 8); ax2.set_ylim(-6, 70); ax2.set_aspect("equal"); ax2.legend(fontsize=7, loc="lower center")
    ax2.set_title("Cross-section across the pack band: why the back face rises 5.5 mm (the inner packs straddle the recess's sloped side)", fontsize=9)
    fig.tight_layout(); fig.savefig(IMG / "c4_layout.png", dpi=95); plt.close(fig)


if __name__ == "__main__":
    main()
