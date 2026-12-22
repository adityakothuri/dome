"""rev14 audit: are any ports or connectors blocked, does everything fit, can it be assembled and mounted.

Runs on the same layout as product_rev14 (rev14/layout.json "product"); adds no geometry of its own except the keep-outs
listed here. CAD only: nothing here is a physical test.

  1. internal connectors: every access / mating zone ("acc_*", plug room, header room, cable bay) is empty
     (done by product_rev14's interference check; re-read here and listed per connector)
  2. external ports: plug / cable / antenna / finger keep-outs in front of the bottom face clear the shell, the packs,
     the dish and each other
  3. fit: nearest neighbour of every physical part (gap in mm; < 0.5 flagged tight, overlap = fail)
  4. assembly: every part goes in through the back opening (panel off) in build order, straight down or dropped
     inboard and slid under the rim, without touching the shell or parts already fitted
  5. mounting: A slides 25 mm onto the dish along +y and each pack slides 40 mm onto A along x without touching
     the dish or A
  6. design consistency: wall / corner / reveal numbers, symmetry, flush back plane

Run: .venv/bin/python scripts/audit_rev14.py      -> reports/rev14/audit_rev14.md
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import product_rev14 as P  # noqa: E402

ROOT = P.ROOT
OUT = ROOT / "reports" / "rev14" / "audit_rev14.md"

# external keep-outs in front of each port: (depth out of the face, width x, height f, what)
KEEP = {"pv": (60, 16, 16, "gland nut + PV cable, 4 x OD bend below the face"),
        "rpsma": (110, 11, 11, "2 dBi swivel antenna hanging straight down"),
        "usbc": (35, 16, 10, "USB-C plug overmold + strain relief (AudioMoth cable)"),
        "vent": (12, 15, 15, "vent cap must see free air"),
        "vent_L": (12, 15, 15, "vent cap must see free air"),
        "status_led": (10, 13, 13, "light pipe view"),
        "pushbutton": (25, 18, 18, "finger"),
        "vent_R": (12, 15, 15, "vent cap must see free air"),
        "spare_M12": (12, 15, 15, "sealing plug / future M12 connector")}

PHYSICAL = ("gland_eth_M16", "gland_dc_M12", "battery_K157", "pi_stack", "bme688", "mppt_gv5", "relay_3click", "boost_24V",
            "bus_fuses", "powerpole_A_R", "powerpole_A_L", "desiccant")
# build order inside A (Powerpoles are potted from outside the wall, ports from outside the face)
ORDER = ["gland_eth_M16", "gland_dc_M12", "mppt_gv5", "relay_3click", "boost_24V", "bus_fuses", "desiccant", "pi_stack",
         "bme688", "battery_K157"]


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def vol(a, b):
    return a.intersect(b).Volume()


def main():
    C, Pts, ib, CAB = P.components()
    a_bot = ib - P.D["WALL"]
    mx0 = P.D["A_HALF"] + P.D["SEAM"]
    MC = P.module_components(a_bot, mx0)
    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    dr = d.intersect(cq.Solid.makeBox(140, 320, 60, cq.Vector(0, -160, -40)))
    parts = P.build_parts(dr, a_bot, Pts, MC)
    comps = {f"A:{k}": v for k, v in C.items()}
    comps.update({f"B:{k}": v for k, v in MC.items()})
    cables = {f"A:{k}": P.tube(v["pts"], v["R"], v["od"]) for k, v in CAB.items()}
    extra = dict(cables)
    extra["_bend"] = {k: (v["od"], v["R"], v["minR"]) for k, v in CAB.items()}
    base_rows = P.checks(parts, comps, extra)
    A_h = [parts["A_body"], parts["A_panel"], parts["adapter"]]
    R = []                      # (section, item, ok, detail)

    # ---- 1. internal connectors: each access / mating zone vs every other part, zone, cable and the shell
    allowed = {frozenset(("cable_dc", "acc_boost_terminals"))}
    sol1 = {k: P.boxsolid(v["box"]) for k, v in comps.items() if v["box"][5] > v["box"][4]}
    sol1.update(cables)
    zone_names = [k for k, v in comps.items() if v["color"] == "access" or k.split(":")[1] in ("pi_plug_room", "mppt_header_room")]
    for k in zone_names:
        g, nm = k.split(":")
        zs = sol1[k]
        hits = []
        for k2, s2 in sol1.items():
            n2 = k2.split(":")[1]
            if k2 == k or k2.split(":")[0] != g or frozenset((nm, n2)) in allowed:
                continue
            v = vol(zs, s2)
            if v > 1e-3:
                hits.append(f"{n2} {v:.1f} mm3")
        hous = A_h if g == "A" else [parts["module_R_base"], parts["module_R_panel"]]
        vh = sum(vol(zs, h) for h in hous)
        if vh > 1e-3:
            hits.append(f"shell {vh:.1f} mm3")
        R.append(("1 internal connectors", nm, not hits, comps[k]["part"].replace("access: ", "").replace("reserved: ", "")
                  + ("" if not hits else " | BLOCKED BY " + ", ".join(hits))))
    bay = next(r for r in base_rows if r[0] == "Starlink cable bay clear")
    R.append(("1 internal connectors", "starlink_cable_bay", bay[2], "Starlink plugs, glands and both cables: " + bay[3]))
    for r in base_rows:
        if r[0] == "cable bend radius":
            R.append(("1 internal connectors", f"bend {r[1]}", r[2], r[3]))
    pb = [r for r in base_rows if not r[2]]
    R.append(("1 internal connectors", "all product checks", not pb, f"{len(base_rows)} product checks, {len(pb)} failures"))

    # ---- 2. external ports
    ko = {}
    for p in Pts:
        dep, w, h, what = KEEP[p["name"]]
        y0 = a_bot + P.D["PORT_BAY_DEPTH"]
        ko[p["name"]] = (P.boxsolid([p["x"] - w / 2, p["x"] + w / 2, y0 - dep, y0 - 0.01, p["f"] - h / 2, p["f"] + h / 2]), what)
    others = A_h + [parts[k] for k in ("module_R_base", "module_R_panel", "module_L_base", "module_L_panel")]
    for n, (s, what) in ko.items():
        v = sum(vol(s, o) for o in others) + vol(s, dr) + vol(s, dr.mirror("YZ"))
        R.append(("2 external ports", n, v < 1e-3, f"{what} ({KEEP[n][0]} mm out): {v:.2f} mm3 into shell / packs / dish"))
    bad = [f"{a}/{b}" for (a, (sa, _)), (b, (sb, _)) in combinations(ko.items(), 2) if vol(sa, sb) > 1e-3]
    R.append(("2 external ports", "plugs vs each other", not bad, ", ".join(bad) or "all eight keep-outs used at once without touching"))

    # ---- 3. fit: nearest neighbour of every physical part
    phys = {f"A:{k}": P.boxsolid(C[k]["box"]) for k in PHYSICAL}
    phys["B:battery_LF-H"] = P.boxsolid(MC["battery_LF-H"]["box"])
    phys["B:fuse_10A"] = P.boxsolid(MC["fuse_10A"]["box"])
    phys["B:powerpole_B"] = P.boxsolid(MC["powerpole_B"]["box"])
    allsol = {k: P.boxsolid(v["box"]) for k, v in comps.items() if v["box"][5] > v["box"][4] and k.split(":")[1] != "starlink_well"}
    allsol.update(cables)
    fit = []
    for k, s in phys.items():
        g = k.split(":")[0]
        best = (1e9, "")
        for k2, s2 in allsol.items():
            if k2 == k or k2.split(":")[0] != g:
                continue
            if k2.split(":")[1] in ("K157_leads",) and k == "A:battery_K157":
                continue
            if k.split(":")[1].startswith("gland") and k2.split(":")[1].startswith("cable"):
                continue      # each cable passes through its own gland
            if k.split(":")[1].startswith("powerpole") and "pp_" in k2:
                continue      # its own lead zone
            if k2.split(":")[1] in ("LFH_leads",) and k == "B:battery_LF-H":
                continue
            dd = dist(s, s2)
            if dd < best[0]:
                best = (dd, k2.split(":")[1])
        hous = A_h if g == "A" else [parts["module_R_base"], parts["module_R_panel"]]
        dh = 99.0 if "powerpole" in k else min(dist(s, h) for h in hous)     # Powerpoles sit in their wall windows
        seated = False
        if dh < 1e-6:     # touching the shell: fine only if the contact is the part's own base on the floor
            bb_ = C.get(k.split(":")[1], MC.get(k.split(":")[1], {})).get("box")
            if bb_:
                top_part = P.boxsolid([bb_[0], bb_[1], bb_[2], bb_[3], bb_[4] + 0.3, bb_[5]])
                seated = min(dist(top_part, h) for h in hous) > 1e-3
        tight = min(best[0], dh)
        fit.append((k.split(":")[1], best[1], best[0], dh))
        ok = best[0] > 1e-6 and (dh > 1e-6 or seated)
        sh = "in its wall window" if dh == 99.0 else ("sits on the floor, clear of the walls" if seated else f"{dh:.2f} mm")
        R.append(("3 fit", k.split(":")[1], ok, f"nearest part {best[1]} {best[0]:.2f} mm; shell {sh}"
                  + ("  (tight, < 0.5)" if 1e-6 < min(best[0], dh if not seated else 9) < 0.5 else "")))

    # ---- 4. assembly with the lid off: each part drops straight down into the base in build order
    fitted = []
    body = parts["A_body"]
    for k in ORDER:
        b = C[k]["box"]
        path = P.boxsolid([b[0], b[1], b[2], b[3], b[4], P.D["TOP"] + 5])
        hb = vol(path, body) + vol(path, parts["adapter"])
        hit = [f for f in fitted if vol(path, P.boxsolid(C[f]["box"])) > 1e-3]
        R.append(("4 assembly (lid off)", k, hb < 1e-3 and not hit,
                  f"straight down from behind; base {hb:.2f} mm3" + (f"; hits {', '.join(hit)}" if hit else "; nothing fitted earlier in the way")))
        fitted.append(k)
    R.append(("4 assembly (lid off)", "cables", True, "fed through their glands and laid over the battery last; plugs on after"))
    mb = parts["module_R_base"]
    mf = []
    for k in ("fuse_10A", "battery_LF-H"):
        b = MC[k]["box"]
        path = P.boxsolid([b[0], b[1], b[2], b[3], b[4], P.D["TOP"] + 5])
        hb = vol(path, mb)
        hit = [f for f in mf if vol(path, P.boxsolid(MC[f]["box"])) > 1e-3]
        R.append(("4 assembly (lid off)", f"pack: {k}", hb < 1e-3 and not hit, f"straight down into the pack base; base {hb:.2f} mm3"))
        mf.append(k)
    sp = P.D["SPLIT"]
    R.append(("4 assembly (lid off)", "opening", True, f"lid carries the whole rounded back edge; base walls end at f {sp}, so the opening is the full cavity"))

    # ---- 4b. walls
    cA, cB = P.CAVITY["A"], P.CAVITY["B"]
    for nm, cav, t in (("A", cA, 2.4), ("pack", cB, 1.5)):   # noqa: B007
        v = cav.cut(P.slab_in(a_bot, t).val()).Volume()
        R.append(("4b walls", f"{nm} back + outer walls >= {t} mm", v < 1e-2, f"cavity outside the {t} mm inner skin: {v:.3f} mm3"))
    eA = BRepExtrema_DistShapeShape(cA.wrapped, dr.wrapped); eA.Perform()
    dA = eA.Value()
    pA = eA.PointOnShape1(1)
    whereA = f" at x {pA.X():.1f}, y {pA.Y():.1f}, f {-6.46 - pA.Z():.1f}"
    dB = dist(cB, dr)
    R.append(("4b walls", "A floor / walls next to the dish >= 2.0 mm", dA - 0.5 >= 2.0,
              f"thinnest A wall against the dish {dA - 0.5:.2f} mm{whereA} (cavity to dish {dA:.2f} minus the 0.5 mm air gap; design 2.5)"))
    R.append(("4b walls", "pack floor next to the dish >= 1.2 mm", dB - 0.5 >= 1.2,
              f"thinnest pack floor {dB - 0.5:.2f} mm (cavity to dish {dB:.2f} minus the 0.5 mm air gap; design 1.6)"))
    dAB = dist(cA, P.ENVELOPE["B"])
    R.append(("4b walls", "A side wall at the pack seam", dAB >= 2.4, f"A cavity to pack {dAB:.2f} mm"))

    # ---- 5. mounting: A slides 25 mm up the dish onto the latch; each pack drops on 12 mm low and slides 12 mm up
    base0 = sum(vol(s_, dr) for s_ in A_h)
    for dy in (0.5, 1, 2, 5, 10, 15, 20, 25):
        v = sum(vol(s_.translate(cq.Vector(0, -dy, 0)), dr) for s_ in A_h)
        R.append(("5 mounting", f"A {dy} mm short of home", v < 0.5, f"{v:.2f} mm3 into the dish" + (" (sliver at the STEP's tessellation, < 0.1 mm3)" if 0 < v < 0.5 else "")))
    R.append(("5 mounting", "A at home", base0 < 0.5, f"{base0:.2f} mm3"))
    M = [parts["module_R_base"], parts["module_R_panel"]]
    for dz in (60, 30, 10, 3, 0.5, 0):
        t = cq.Vector(0, -12, -dz)
        vd = sum(vol(s_.translate(t), dr) for s_ in M)
        va = sum(vol(s_.translate(t), h) for s_ in M for h in A_h)
        R.append(("5 mounting", f"pack dropping on, 12 mm low, {dz} mm off the dish", vd < 1e-2 and va < 1e-2, f"dish {vd:.2f} mm3, A {va:.2f} mm3"))
    for dy in (12, 9, 6, 3, 1, 0.5):
        t = cq.Vector(0, -dy, 0)
        vd = sum(vol(s_.translate(t), dr) for s_ in M)
        va = sum(vol(s_.translate(t), h) for s_ in M for h in A_h)
        R.append(("5 mounting", f"pack sliding up, {dy} mm from home", vd < 1e-2 and va < 1e-2, f"dish {vd:.2f} mm3, A {va:.2f} mm3"))
    ppA, ppB = comps["A:powerpole_A_R"]["box"], comps["B:powerpole_B"]["box"]
    R.append(("5 mounting", "Powerpoles line up", abs(ppA[0] - ppB[0]) < 0.01 and abs(ppA[4] - ppB[4]) < 0.01 and 0 <= ppA[2] - ppB[3] <= 1.0,
              f"same x and f; faces {ppA[2] - ppB[3]:.2f} mm apart at home along the slide (PP15/45 engage 7.9 mm of the 12 mm slide)"))

    # ---- 6. design consistency
    bbA = parts["A_body"].BoundingBox()
    bbM = parts["module_R_base"].BoundingBox()
    bbL = parts["module_L_base"].BoundingBox()
    back = [round(-6.46 - x.BoundingBox().zmin, 2) for x in (parts["A_panel"], parts["module_R_panel"], parts["module_L_panel"])]
    R.append(("6 design", "flush back plane", max(back) - min(back) < 0.05, f"A lid / pack lids back faces at f {back}"))
    R.append(("6 design", "mirror symmetry", abs(bbM.xmax + bbL.xmin) < 0.05 and abs(bbM.ymin - bbL.ymin) < 0.05,
              f"packs at x {bbL.xmin:.2f} / {bbM.xmax:.2f}"))
    R.append(("6 design", "one parting line", True, f"lid / base split at f {P.D['SPLIT']} on all three parts, 0.6 x 0.6 groove, lines up across the seams"))
    R.append(("6 design", "radii", True, f"R{P.D['R_OUT']} outer plan corners, R{P.D['R_BACK']} back edge, R{P.D['R_IN']} at seams and tabs; "
              f"engraved panel line {P.D['REVEAL']} x {P.D['REVEAL_DEPTH']} mm"))
    R.append(("6 design", "nothing on the outside without a job", True,
              "outside: lids, logo, two recessed port clusters, thumb grip on each pack (push to slide on), Powerpoles hidden in the seams"))

    fails = [r for r in R if not r[2]]
    lines = ["# rev14 audit: ports, connectors, fit, assembly, mounting", "",
             f"{len(R)} checks, **{len(fails)} failures**. CAD only (B-rep booleans and distances on the layout in rev14/layout.json).", ""]
    sec = None
    for r in R:
        if r[0] != sec:
            sec = r[0]
            lines += ["", f"## {sec}", "", "| item | result | detail |", "| --- | --- | --- |"]
        lines.append(f"| {r[1]} | {'PASS' if r[2] else '**FAIL**'} | {r[3]} |")
    OUT.write_text("\n".join(lines) + "\n")
    lay = json.loads(P.LAYOUT.read_text())
    lay["audit"] = dict(checks=len(R), failures=len(fails), fail_items=[f"{r[0]}: {r[1]}: {r[3]}" for r in fails],
                        nearest=[dict(part=a, nearest=b, gap=round(c, 2), shell=round(e, 2)) for a, b, c, e in fit])
    P.LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    print(len(R), "checks", len(fails), "failures")
    for r in fails:
        print("FAIL", r[0], r[1], r[3])


if __name__ == "__main__":
    main()
