"""rev14 minimal: two BatterySpace LF-H1P6S4R2WRH-V1 packs STANDING ON EDGE (39 x 110 face on the dish, 71 tall)
either side of the Pi stack, nothing else but the Starlink plug well, glands, cable bay and the Ethernet drop.
Smallest box that holds them: packs start where the recess floor is flat (y -66), so the back stays at 79 mm.

Run: .venv/bin/python scripts/concept_2lfh_rev14.py   -> reports/rev14/img/c2_*.jpg|png, rev14/layout.json["concept_2lfh"]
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
D.update(TOP=79.0, A_HALF=77.5, R_OUT=10.0, R_BACK=8.0, M_W=0.0, SEAM=0.0, TAB_W=0.0, LOGO_W=56.0, LOGO_Y=-110.0)
IMG, ROOT = P.IMG, P.ROOT
z, fl, surf, boxsolid, W, one = P.z, P.fl, P.surf, P.boxsolid, P.W, P.one
LF = (39.0, 110.0, 71.0)            # pack in place: x, y, f (on edge)


def layout():
    A, Wl = D["A_HALF"], D["WALL"]
    top_in = D["TOP"] - D["LID"]
    C = {}
    C["starlink_well"] = dict(box=[-27, 26, -40, -5, 0, 12], color="metal", part="Starlink Mini DC + Ethernet plugs in the v41 plug well")
    C["gland_dc_M12"] = dict(box=[-16.5, 2.5, -34.5, -15.5, 12.3, 27.3], color="metal", part="M12 cable gland, Starlink DC")
    C["gland_eth_M16"] = dict(box=[3, 25, -40.5, -18.5, 12.3, 29.3], color="metal", part="M16 split cable gland, Starlink Ethernet")
    C["starlink_cable_bay"] = dict(box=[-16.6, 26, -40.5, -16.6, 29.6, top_in - 0.2], color="cablebay", part="reserved: Starlink cable bay")
    yb1 = -66.0
    yb0 = yb1 - LF[1]
    C["pi_plug_room"] = dict(box=[-31, 31, -63.0, -41.0, D["FLOOR"] + 2.5, D["FLOOR"] + 24.5], color="zone",
                             part="reserved: right-angle RJ45 (Starlink), USB plugs")
    C["pi_stack"] = dict(box=[-31, 31, -63.5 - 90, -63.5, D["FLOOR"] + 2.5, D["FLOOR"] + 49.5], color="pi",
                         part="Pi 5 + NVMe Base + 2 TB SSD + Witty Pi 5 HAT+, 62 x 90 x 47")
    packs = {}
    for side, sx in (("R", 1), ("L", -1)):
        a_, b_ = sorted([sx * 31.5, sx * (31.5 + LF[0])])
        f0 = fl(a_, b_, yb0, yb1)
        nm = f"pack_{side}"
        C[nm] = dict(box=[a_, b_, yb0, yb1, f0, f0 + LF[2]], color="battery",
                     part="BatterySpace LF-H1P6S4R2WRH-V1 on edge: 39 x 110 face on the dish, 71 tall; PCM at the back, leads at the low end")
        packs[nm] = (sx, C[nm]["box"])
    # ---- everything else, inside the same box (no boost, no heat plate) ----
    pi = C["pi_stack"]["box"]
    # GV-5 flat on 1 mm standoffs on top of the Pi stack (22 mm free between the stack and the lid)
    C["mppt_gv5"] = dict(box=[-23.9, 23.9, pi[2] + 1.3, pi[2] + 1.3 + 83.2, pi[5] + 1.0, pi[5] + 1.0 + 12.2], color="mppt",
                         part="Genasun GV-5-MOD-LFP 5 A MPPT, 4S LiFePO4 profile, 83.2 x 47.8 x 12.2, flat on standoffs over the Pi stack")
    m = C["mppt_gv5"]["box"]
    C["mppt_header_room"] = dict(box=[-23.9, 23.9, m[3] + 0.3, m[3] + 12.0, m[4], m[5]], color="zone",
                                 part="reserved: GV-5 24-pin IDC + ribbon to a screw-terminal breakout")
    # top-left corner beside the cable bay (dish's raised corner under it)
    r0 = fl(-71.0, -45.6, -65.2, -8.0)
    C["relay_3click"] = dict(box=[-71.0, -45.6, -65.2, -8.05, r0, r0 + 20.0], color="relay",
                             part="MIKROE Relay 3 Click (MIKROE-3357), flat; relay 1 (NO) switches the Starlink 12.8 V feed")
    rr = C["relay_3click"]["box"]
    b0 = fl(-44.6, -17.6, -40.0, -8.0)
    C["bus_fuses"] = dict(box=[-44.6, -17.6, -40.0, -8.0, b0, b0 + 24.0], color="bus",
                          part="2 x WAGO 221-415 (+ and - bus) + 3 inline ATO holders: F3 MPPT 7.5 A, F4 Starlink 5 A, F5 Witty Pi 5 A")
    bu = C["bus_fuses"]["box"]
    # top-right
    C["bme688"] = dict(box=[33.0, 52.0, -63.0, -44.0, 40.0, 45.0], color="sensor",
                       part="Adafruit BME688 #5046 on a bracket beside the Pi's top end: reads the air the Pi heats (no chamber)")
    dz = fl(48.0, 74.0, -36.0, -10.0)
    C["desiccant"] = dict(box=[48.0, 74.0, -36.0, -10.0, dz, dz + 10.0], color="zone", part="silica gel 10 g")
    # pack fuses + pack leads in the strip under the Pi, above the port bodies
    yb0p = C["pack_R"]["box"][2]
    C["pack_leads"] = dict(box=[-70.5, 70.5, yb0p - 3.2, yb0p - 0.1, 50.0, 66.0], color="zone",
                           part="reserved: each pack's leads out of its low end, turning in to its fuse")
    C["pack_fuses"] = dict(box=[-29.0, 29.0, yb0p + 0.2, pi[2] - 0.6, 46.0, 70.0], color="bus",
                           part="F1 / F2: inline ATO holder + 10 A on each pack's + lead, at the pack")
    C["harness_over_mppt"] = dict(box=[-23.9, 23.9, m[2], m[3], m[5] + 0.5, top_in - 0.4], color="zone",
                                  part="reserved: fused pack leads, PV, Witty Pi VIN and relay leads over the GV-5 to the bus")
    C["harness_to_bus"] = dict(box=[-30.9, -24.4, pi[2] + 0.5, -64.0, 56.0, top_in - 0.4], color="zone",
                               part="reserved: harness up beside the GV-5 to the bus")
    # access zones (must stay empty)
    C["acc_relay_terminals"] = dict(box=[rr[0] + 1.5, rr[1], rr[2], rr[3] - 2.0, rr[5] + 0.1, top_in - 1.5], color="access",
                                    part="access: relay screw terminals from the back with the lid off")
    C["acc_bus_fuses"] = dict(box=[bu[0], bu[1], bu[2], bu[3], bu[5] + 0.1, top_in - 0.4], color="access",
                              part="access: pull any fuse, open any WAGO lever")
    C["acc_bme_stemma"] = dict(box=[52.1, 58.5, -63.0, -44.0, 40.0, 45.0], color="access", part="access: BME688 STEMMA QT cable to the Pi")
    # ports: one cluster on the bottom face, under the Pi between the pack ends
    Pt = []
    spec = [("pv", -17.0, 33.5, 12.4), ("rpsma", 0.0, 33.5, 6.8), ("pushbutton", 17.0, 33.5, 12.4),
            ("usbc", -17.0, 17.0, 12.4), ("status_led", 0.0, 17.0, 5.2), ("vent", 17.0, 17.0, 12.4)]
    fe = 47.5
    CAB = {"cable_eth": dict(od=3.8, R=15.5, minR=4.0, color="cable_eth", pts=[(14, -29.5, 29.3), (14, -29.5, fe), (14, -61, fe), (14, -61, 31.0)])}
    p = C["pi_stack"]["box"]
    rr_ = D["R_BACK"] - Wl
    hi = max(C["pack_R"]["box"][5], p[5])
    need = D["R_BACK"] - math.sqrt(max(rr_ ** 2 - (hi - (D["TOP"] - D["R_BACK"])) ** 2, 0.0))
    inner_bot = round(min(yb0, p[2]) - (need - Wl) - 1.3, 1)
    for nm, x, f, hole in spec:
        deep = 8 if nm in ("vent", "status_led") else 19
        C["port_" + nm] = dict(box=[x - 7, x + 7, inner_bot, inner_bot + deep, f - 7, f + 7], color="port", part=nm)
        Pt.append(dict(name=nm, x=x, f=f, hole=hole))
    # MPPT over the Pi: keep its header room clear of the plug room's top
    return C, Pt, CAB, packs, inner_bot


def build(dish_r, a_bot, Pt):
    T, A, Wl, SP = D["TOP"], D["A_HALF"], D["WALL"], D["TOP"] - 11.5
    slab = P.rrect_prism(-A, A, a_bot, D["Y_TOP"], 0, T, D["R_OUT"]).faces("<Z").edges().fillet(D["R_BACK"])
    right = W(cq.Solid.makeBox(250, 600, 300, cq.Vector(0, -400, -200)))
    outer_r = slab.intersect(right).cut(W(dish_r)).cut(W(dish_r.translate(cq.Vector(0, 0, -0.5))))
    cav = W(boxsolid([0, A - Wl, a_bot + Wl, D["Y_TOP"] - Wl - 2.0, -5, T - D["LID"]]))
    cav = W(one(cav, "_c2cav0").cut(dish_r))      # floor clearance comes from the heightfield columns below
    cav = cav.cut(W(boxsolid([-1, A + 1, a_bot - 1, D["Y_TOP"] + 1, -10, D["FLOOR"]])))
    cols, _ = P.hf_columns(0.0, A + 2, a_bot - 2, D["Y_TOP"] + 2, r=D["SLOPE_FLOOR"], add=D["SLOPE_FLOOR"] + 0.5)
    cav = W(one(cav, "_c2cav1").cut(*cols.Solids()))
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
    bay = cq.Workplane("XZ").workplane(offset=-(a_bot + 1.2)).center(0, z(25.25)).rect(54, 33).extrude(1.2 + 2).edges("|Y").fillet(5)
    base = base.cut(bay)
    for p in Pt:
        base = base.cut(W(cq.Solid.makeCylinder(p["hole"] / 2, 10, cq.Vector(p["x"], a_bot - 2, z(p["f"])), cq.Vector(0, 1, 0))))
    try:
        from svg_logo import logo_cutter
        cutter, _ = logo_cutter(D["LOGO_W"], D["LOGO_DEPTH"], (0.0, D["LOGO_Y"], z(T)), (-1, 0, 0), (0, 0, -1))
        lid = W(one(lid, "c2_lid").cut(*cutter.Solids()))
    except Exception as e:
        print("logo skipped:", e)
    return {k: one(v, k) for k, v in dict(c2_base=base, c2_lid=lid, c2_adapter=adapter).items()}, one(slab, "_c2_env")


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
    def _where(x):
        bb = x.BoundingBox()
        return f"x {bb.xmin:.1f}..{bb.xmax:.1f} y {bb.ymin:.1f}..{bb.ymax:.1f} f {-6.46 - bb.zmax:.1f}..{-6.46 - bb.zmin:.1f}"
    bad = [f"{k} {s.intersect(h).Volume():.2f} at {_where(s.intersect(h))}" for k, s in sol.items() if not k.startswith("port_") and k != "starlink_well"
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
                energy_Wh=round(2 * 57.6, 1), cell_mass_kg=1.0, checks=len(rows), failures=len(fails),
                pack_tops=[round(v["box"][5], 1) for k, v in C.items() if k.startswith("pack_")])
    lay = json.loads(P.LAYOUT.read_text())
    lay["concept_2lfh"] = dict(design={k: D[k] for k in ("TOP", "A_HALF", "R_OUT", "R_BACK", "SPLIT")}, components=C, numbers=nums)
    P.LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    (ROOT / "reports" / "rev14" / "checks_2lfh.md").write_text(
        "# 2 x LF-H on edge + Pi: checks\n\n" + f"{len(rows)} checks, {len(fails)} failures.\n\n| group | item | result | detail |\n| --- | --- | --- | --- |\n"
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
        cols = [(0, 1, 0), (1, 0, 0), (0, 0, -1)] if sx > 0 else [(0, -1, 0), (-1, 0, 0), (0, 0, -1)]
        real += P.bat_actors(BT.placed(lp, cols, c), show_cells=True)
    COL = P.COL
    dish_a = P.actor(d, COL["dish"], spec=.15)
    ports = [P.actor(cq.Solid.makeCylinder(7.5 if p["hole"] > 10 else 5.0, 5, cq.Vector(p["x"], a_bot + 1.2, z(p["f"])), cq.Vector(0, -1, 0)), COL["port"], spec=.7)
             for p in Pt]
    closed = [P.actor(parts["c2_base"], COL["A"]), P.actor(parts["c2_lid"], COL["panel"]), P.actor(parts["c2_adapter"], COL["adapter"])]
    inside = [P.actor(boxsolid(v["box"]), COL[v["color"]], .35 if v["color"] in ("zone", "cablebay") else 1.0)
              for k, v in C.items() if v["box"][5] > v["box"][4] and not k.startswith("pack_R") and not k.startswith("pack_L")
              and v["color"] != "access"]
    cab = [P.actor(cables[k], COL[v["color"]], spec=.5) for k, v in CAB.items()]
    open_ = [P.actor(parts["c2_base"], COL["A"]), P.actor(parts["c2_adapter"], COL["adapter"])]
    P.render([dish_a] + closed + ports, ((420, 260, -700), (0, -60, -40), (0, 1, 0)), IMG / "c2_r0_beauty.jpg")
    P.render([dish_a] + closed + ports, ((-420, -560, -520), (0, -90, -30), (0, 1, 0)), IMG / "c2_r1_low.jpg")
    P.render([dish_a] + open_ + inside + real + cab + ports, ((0, -80, -1000), (0, -80, -20), (0, 1, 0)), IMG / "c2_r3_open_top.jpg", ortho=200)
    P.render([dish_a] + open_ + inside + real + cab + ports, ((330, -470, -650), (0, -90, -30), (0, 1, 0)), IMG / "c2_r3_open.jpg")
    P.render([dish_a] + closed + ports, ((0, -900, -40), (0, -120, -40), (0, 0, -1)), IMG / "c2_r5_bottom.jpg", size=(1500, 600), ortho=200)
    # plan + side
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 11), gridspec_kw=dict(height_ratios=[1.6, 1]))
    ax.contourf(P.XS, P.YS, P.S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.22)
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, ls="--", ec="#777"))
    ax.add_patch(Rectangle((-A, a_bot), 2 * A, D["Y_TOP"] - a_bot, fill=False, ec="#222", lw=1.6))
    lab = {"pi_stack": "Pi 5 stack\n(GV-5 on top)", "pack_leads": "", "mppt_gv5": "GV-5 MPPT", "boost_24V": "24 V boost", "relay_3click": "relay", "bus_fuses": "bus",
           "pack_fuses": "F1/F2 pack fuses", "starlink_cable_bay": "cable\nbay", "bme688": "BME", "desiccant": "desic."}
    for k, v in C.items():
        b = v["box"]
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=P.hx_(COL[v["color"]]), alpha=.45 if v["color"] in ("zone", "cablebay") else .8,
                               ec="k", lw=.4))
        t = "LF-H\non edge\n39 x 110\n(71 tall)" if k.startswith("pack_") else lab.get(k)
        if t:
            ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, t, ha="center", va="center", fontsize=7)
    for k, v in CAB.items():
        xy = np.array([[q[0], q[1]] for q in v["pts"]])
        ax.plot(xy[:, 0], xy[:, 1], c=P.hx_(COL[v["color"]]), lw=2.4)
    ax.axhline(-149.5, c="k", ls=":", lw=.8)
    ax.text(0, a_bot - 14, f"{2 * A:.0f} wide x {D['Y_TOP'] - a_bot:.0f} tall x {D['TOP'] + 13.0:.0f} deep incl. dish; "
            f"hangs {-149.5 - a_bot:.0f} mm below the dish, {A - 130:.0f} mm past each side", ha="center", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(-140, 140); ax.set_ylim(a_bot - 22, 12)
    ax.set_title("2 x LF-H on edge + Pi, from behind with the lid off (to scale, mm; dashed = dish outline)", fontsize=10)
    xsec = 0.0
    for k in ("pack_L", "pi_stack", "pack_R"):
        b = C[k]["box"]
        ax2.add_patch(Rectangle((b[0], b[4]), b[1] - b[0], b[5] - b[4], fc=P.hx_(COL[C[k]["color"]]), ec="k", alpha=.85))
    j = int(np.argmin(abs(P.YS - (C["pack_R"]["box"][3]))))
    ax2.plot(P.XS, P.S[j, :], c="#777", lw=1.0, label="dish back at the top of the pack band")
    j2 = int(np.argmin(abs(P.YS - (C["pack_R"]["box"][2]))))
    ax2.plot(P.XS, P.S[j2, :], c="#777", ls=":", lw=1.0, label="dish back at the bottom of the pack band")
    ax2.axhline(D["TOP"] - D["LID"], c="#222", ls="--", lw=.6)
    ax2.axhline(D["TOP"], c="#222", lw=1.2)
    ax2.text(-A + 4, D["TOP"] + 1.5, f"back face {D['TOP']} mm above the recess floor", fontsize=8)
    ax2.set_xlim(-A - 8, A + 8); ax2.set_ylim(-6, 86); ax2.set_aspect("equal"); ax2.legend(fontsize=7, loc="lower center")
    ax2.set_title("Cross-section across the packs: each pack touches the dish only with its 39 x 110 face", fontsize=9)
    fig.tight_layout(); fig.savefig(IMG / "c2_layout.png", dpi=95); plt.close(fig)


if __name__ == "__main__":
    main()
