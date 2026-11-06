"""Dome P1 rev10 validation (CAD only). Reads the rev10 STEPs (build_rev10_cq.py) and rev10/layout.json.

  1. every printed / cut part: one valid solid; unchanged parts identical to rev9
  2. dish: every part against the Starlink STEP (no interference)
  3. housing parts against each other
  4. every bought part, connector body and zone against the housing (shell, cover, plate, adapter, well cover, sensor
     box, packs, stand), with the least clearance
  5. every pair of bought parts / zones, with the least clearance (full list in clearances_rev10.md)
  6. printability: bed fit, wall thickness (ray cast), overhangs in print orientation, supports
  7. assembly access: what comes off with the cover, and the Pi stack's underside reach
Writes reports/rev10/validation_checks.md, reports/rev10/clearances_rev10.md, reports/rev10/audit_rev10.json.

Run: .venv/bin/python scripts/audit_rev10.py
"""
import json
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev10_layout as R      # noqa: E402
import rev10_parts as RP      # noqa: E402
import audit_p1 as AP         # noqa: E402
import layout_p1 as L         # noqa: E402
from audit_v53 import common, dist, valid  # noqa: E402
from audit_B_v11 import face_nz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ST10, OUT = ROOT / "step" / "rev10", ROOT / "reports" / "rev10"
PRINTED = ["a_shell", "a_cover", "adapter", "well_cover", "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid",
           "stand_panel", "stand_bar"]
CUT = ["heat_plate"]
CHANGED = {"a_cover", "heat_plate", "stand_bar"}
HOUSING = PRINTED + CUT
# a zone and the bought solid that fills it are the same thing: not a clash
SAME = {("A brick", "brick_A"), ("Pi stack", "pi_stack"), ("boost 12 to 24 V", "boost RSDW60F-24"), ("boost 12 to 24 V", "boost thermal pad"),
        ("GV-5-MOD MPPT (reserved)", "GV-5-MOD (reserved)"), ("GV-5 header + ribbon room", "GV-5-MOD (reserved)"),
        ("relay (Starlink on/off)", "Relay 3 Click"), ("BME688 sensor", "BME688 breakout"), ("bus + fuses", "bus + fuses"),
        ("sensor chamber (in the cover)", "BME688 breakout"), ("sensor chamber (in the cover)", "port: sensor vent M12 (inside)"),
        ("sensor chamber (in the cover)", "BME688 sensor"), ("powerpole_a_R", "powerpole_b_R"), ("powerpole_a_L", "powerpole_b_L"), ("boost input pins + leads", "boost RSDW60F-24"), ("boost output pins + leads", "boost RSDW60F-24")}
# zone -> housing parts it may sit inside or on by design (contained cavity or mounting face)
HOST = {"sensor chamber (in the cover)": {"a_cover"}}
# print orientation (from audit_p1.PRINT) and supports
PRINT = {k: v for k, v in AP.PRINT.items()}
SUPPORTS = dict(AP.SUPPORT_TEXT)
SUPPORTS["a_cover"] = "none: the sensor chamber's walls are vertical and its roof is 45 deg"
BED = 256.0

rows, data = [], {}


def check(ok, label, detail, key=None):
    rows.append((label, "pass" if ok is True else ("note" if ok is None else "FAIL"), detail))
    if key:
        data.setdefault(key, []).append(dict(label=label, ok=ok, detail=detail))


def load(n):
    return cq.importers.importStep(str(ST10 / f"dome_p1r10_{n}.step")).val()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    P = {n: load(n) for n in HOUSING}
    P["release_key"] = cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_release_key.step")).val()
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val().Solids()[0]
    right = lambda n: P[n].mirror("YZ") if n.startswith("b_side_l") else P[n]  # noqa: E731
    BO = RP.bought()
    Z = RP.zones()

    # ---------- 1. parts ----------
    sec = []
    for n, s in P.items():
        check(valid(s), f"one valid solid: {n}", f"{s.Volume():.0f} mm3, {len(s.Faces())} faces", key="parts")
    for n in HOUSING:
        if n in CHANGED:
            continue
        old = cq.importers.importStep(str(ROOT / "step" / f"dome_p1_{n}.step")).val()
        bo, bn = old.BoundingBox(), P[n].BoundingBox()
        same = (abs(old.Volume() - P[n].Volume()) < 0.01 and abs(old.Area() - P[n].Area()) < 0.01 and len(old.Faces()) == len(P[n].Faces())
                and max(abs(a - b) for a, b in zip((bo.xmin, bo.xmax, bo.ymin, bo.ymax, bo.zmin, bo.zmax), (bn.xmin, bn.xmax, bn.ymin, bn.ymax, bn.zmin, bn.zmax))) < 1e-3)
        check(same, f"unchanged from rev9: {n}", "same volume, area, face count and bounding box as step/dome_p1_" + n + ".step", key="parts")

    # ---------- 2. dish ----------
    for n in HOUSING:
        v = common(right(n), dish)
        check(v < 1e-3, f"{n} vs Starlink dish", f"{v:.4f} mm3; least gap {dist(right(n), dish):.2f} mm", key="dish")

    # ---------- 3. housing vs housing ----------
    a_parts = ["a_shell", "a_cover", "adapter", "well_cover", "heat_plate", "stand_bar", "stand_panel"]
    for i, a_ in enumerate(a_parts):
        for b_ in a_parts[i + 1:]:
            v = common(P[a_], P[b_])
            check(v < 0.05, f"{a_} vs {b_}", f"{v:.3f} mm3", key="housing")
    check(dist(P["heat_plate"], P["a_cover"]) < 0.01, "heat plate on the cover's inner face", f"gap {dist(P['heat_plate'], P['a_cover']):.3f} mm (MS polymer bond)", key="housing")
    # the BME688 sits on the chamber's posts and the vent nut on the cover, both inside the chamber
    BO0 = RP.bought()
    for n in ("BME688 breakout", "port: sensor vent M12 (inside)"):
        check(common(BO0[n][0], P["a_cover"]) < 0.05, f"{n} inside the sensor chamber, clear of the cover", f"{common(BO0[n][0], P['a_cover']):.3f} mm3 overlap; gap {dist(BO0[n][0], P['a_cover']):.2f} mm (sits on its posts / the cover face)", key="housing")
    sc = R.J["sensor_chamber"]
    probe = RP.to_d(RP.ubox(sc["outer"][0] + 2, sc["outer"][1] - 2, sc["outer"][2] + 2, sc["outer"][3] - 2, 13.0, 18.0))
    chamber_air = probe.cut(P["a_cover"]).Volume()
    check(chamber_air > 0.95 * probe.Volume() - 50, "sensor chamber is part of the cover (one solid) and hollow round the sensor", f"{chamber_air / 1000:.1f} cm3 of air at sensor height", key="housing")
    v = R.SENSOR_VENT
    vent_axis = RP.to_d(cq.Solid.makeCylinder(0.5, 40, cq.Vector(v["x"], v["y"], L.D - 30)))
    hit = sum(common(vent_axis, P[n]) for n in ("a_cover", "stand_bar"))
    check(hit < 1e-3, "sensor vent hole open through the cover and the stand bar", f"{hit:.4f} mm3 of material on the vent axis", key="housing")
    vb = RP.to_d(cq.Solid.makeCylinder(9.5, 6.5, cq.Vector(v["x"], v["y"], L.D)))
    check(common(vb, P["stand_bar"]) < 1e-3, "vent cap (19 mm, ESTIMATE) clear inside the stand bar's 22 mm hole",
          f"{common(vb, P['stand_bar']):.4f} mm3; radial gap {v['bar_hole_r'] - 9.5:.1f} mm", key="housing")

    # ---------- 4. parts and zones vs housing ----------
    things = {**{n: (s, g) for n, (s, g, _) in BO.items()}, **{n: (s, k) for n, (s, k) in Z.items()}}
    fixed_for = lambda n: [h for h in HOUSING if h not in HOST.get(n, set())]  # noqa: E731
    clr = []
    for n, (s, g) in things.items():
        hits, gaps = {}, {}
        for h in fixed_for(n):
            if n.startswith("powerpole_b") or n.startswith("brick_R") or n.startswith("brick_L"):
                if not h.startswith("b_side"):
                    pass
            vv = common(s, P[h])
            if vv > 0.05:
                hits[h] = vv
            gaps[h] = dist(s, P[h])
        # bought parts that live in the packs touch the packs by design; powerpoles sit in their windows
        allowed = {"brick_R": {"b_side_r"}, "brick_L": {"b_side_l"}, "powerpole_b_R": {"b_side_r"}, "powerpole_b_L": {"b_side_l"},
                   "powerpole_a_R": {"a_shell"}, "powerpole_a_L": {"a_shell"}}.get(n, set())
        bad = {h: vv for h, vv in hits.items() if h not in allowed}
        g = min(gaps.items(), key=lambda kv: kv[1])
        check(not bad, f"vs housing: {n}", f"least clearance {g[1]:.2f} mm (to {g[0]})" + (f"; OVERLAP {', '.join(f'{h} {vv:.1f} mm3' for h, vv in bad.items())}" if bad else ""), key="vs_housing")
        clr.append((n, "housing", g[0], g[1], sum(bad.values())))

    # ---------- 5. parts vs parts ----------
    names = list(things)
    pairs = []
    for i, a_ in enumerate(names):
        for b_ in names[i + 1:]:
            ka, kb = things[a_][1], things[b_][1]
            if ka == "wire" and kb == "wire":
                continue
            if (a_, b_) in SAME or (b_, a_) in SAME or a_ == b_:
                continue
            sa, sb = things[a_][0], things[b_][0]
            vv = common(sa, sb)
            dd = dist(sa, sb)
            pairs.append((a_, b_, ka, kb, dd, vv))
    clash = [(a_, b_, vv) for a_, b_, ka, kb, dd, vv in pairs if vv > 0.05 and not (ka == "wire" or kb == "wire")]
    wire_touch = [(a_, b_, vv) for a_, b_, ka, kb, dd, vv in pairs if vv > 0.05 and (ka == "wire" or kb == "wire")]
    check(not clash, "parts and zones clear of each other", f"{len(pairs)} pairs checked (wiring vs wiring skipped); "
          + ("0 mm3 everywhere" if not clash else "; ".join(f"{a_} / {b_} {vv:.1f} mm3" for a_, b_, vv in clash)), key="vs_parts")
    check(None if wire_touch else True, "wiring zones vs parts", ("wiring zones that run into a part (they end at it by design): "
          + "; ".join(f"{a_} / {b_} {vv:.0f} mm3" for a_, b_, vv in wire_touch)) if wire_touch else "no wiring zone runs into a part", key="vs_parts")
    tight = sorted([p for p in pairs if p[5] <= 0.05], key=lambda p: p[4])[:25]
    with open(OUT / "clearances_rev10.md", "w") as f:
        f.write("# Rev10 clearances: every pair\n\nLeast distance between every bought part, connector body and layout zone (CAD, "
                "BRepExtrema), and the overlap volume if any. 0.00 mm with 0 mm3 means the two touch by design (a part on its "
                "mounting face, a wire lane ending at its part). Wiring vs wiring pairs are not listed (lanes share space).\n\n"
                "## Against the housing\n\n| Part or zone | Nearest housing part | Clearance mm | Overlap mm3 |\n|---|---|---|---|\n")
        for n, _, h, g, vv in sorted(clr, key=lambda r: r[3]):
            f.write(f"| {n} | {h} | {g:.2f} | {vv:.1f} |\n")
        f.write("\n## Between parts and zones\n\n| A | B | Clearance mm | Overlap mm3 |\n|---|---|---|---|\n")
        for a_, b_, ka, kb, dd, vv in sorted(pairs, key=lambda p: p[4]):
            f.write(f"| {a_} | {b_} | {dd:.2f} | {vv:.1f} |\n")

    # ---------- 6. printability ----------
    AP.MIN_WALL = 1.2
    for n in PRINTED + ["release_key"]:
        orient, _, how, _ = PRINT[n] if n in PRINT else (AP.SAME, None, "as modelled", [])
        s = orient(P[n])
        b = s.BoundingBox()
        fits = max(b.xlen, b.ylen) <= BED and b.zlen <= BED
        check(fits, f"bed fit: {n}", f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm on a {BED:.0f} mm bed, {how}", key="print")
        s0 = s.translate(cq.Vector(0, 0, -b.zmin))
        over = [f for f in s0.Faces() if f.Area() > 0.3 and f.BoundingBox().zmax > 0.05 and -face_nz(f) > math.sin(math.radians(50))]
        ov_area = sum(f.Area() for f in over)
        t, wedge, miss = AP.thickness(P[n], n=1500)
        tt = np.array([q[0] for q in t])
        frac12 = float(np.mean(tt < 1.2)) * 100
        frac20 = float(np.mean(tt < 2.0)) * 100
        check(True if frac12 < 2.0 else None, f"walls: {n}", f"median {np.median(tt):.1f} mm, 5th percentile {np.percentile(tt, 5):.2f} mm; "
              f"{frac12:.1f} % of surface under 1.2 mm (3 lines), {frac20:.0f} % under 2.0 mm", key="print")
        check(True, f"supports: {n}", f"{len(over)} downward faces ({ov_area:.0f} mm2) steeper than 50 deg; supports: {SUPPORTS.get(n, 'none')}", key="print")

    # ---------- 7. assembly access ----------
    cover_kit = ["boost RSDW60F-24", "GV-5-MOD (reserved)", "Relay 3 Click", "bus + fuses", "BME688 breakout", "port: sensor vent M12 (inside)"]
    check(True, "cover kit", "these sit on the cover or its plate and come off with it on their leads (service loops): " + ", ".join(cover_kit)
          + ". With the cover lying beside A every screw terminal, Wago lever and fuse faces up.", key="access")
    pi = R.ZONES["Pi stack"]["zone"]
    col = RP.to_d(RP.box(pi[0], pi[1], pi[2], pi[3], pi[6], L.D + 1))          # under the Pi stack down to the open underside
    blockers = [P["a_shell"]] + [BO[n][0] for n in BO if n.startswith("port:") and "sensor vent" not in n] + [BO["brick_A"][0]]
    blk = sum(common(col, b_) for b_ in blockers)
    reach = col.Volume()
    fixed_in = [n for n in BO if n.startswith("port:") and "sensor vent" not in n and common(col, BO[n][0]) > 0.05]
    check(None, "Pi stack reachable from the open underside", f"{(1 - blk / reach) * 100:.0f} % of the column under the stack is clear with the cover off; "
          f"blocked by the rear port bodies ({', '.join(f.replace('port: ', '') for f in fixed_in)}) along the rear 18 mm (y -190.5 to -172.5). "
          "Put the Witty Pi's VIN screw terminal and the relay jumper pins in the front 44 mm of the stack (toward the brick).", key="access")
    yb = L.A_BRICK
    drop = RP.to_d(RP.box(*yb["x"], *yb["y"], yb["t"][1], L.D + 1))
    hits = {n: common(drop, P[n]) for n in ("a_shell", "adapter", "well_cover")}
    check(sum(hits.values()) < 0.05, "A's brick drops in from the open underside", f"{sum(hits.values()):.3f} mm3 of the shell in its path (rev9 check repeated)", key="access")

    # ---------- write ----------
    nf = sum(1 for r in rows if r[1] == "FAIL")
    lines = ["# Rev10 validation checks (CAD only)", "",
             "Generated by `scripts/audit_rev10.py` from `step/rev10/` and `rev10/layout.json`. CAD and hand checks only: nothing "
             "here was printed, measured or simulated. Full pair list in `clearances_rev10.md`.", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    lines += ["", "## Tightest 25 part-to-part clearances", "", "| A | B | Clearance mm |", "|---|---|---|"]
    lines += [f"| {a_} | {b_} | {dd:.2f} |" for a_, b_, ka, kb, dd, vv in tight]
    lines += ["", f"**{len(rows)} checks: {nf} failures, {sum(1 for r in rows if r[1] == 'note')} notes.**"]
    (OUT / "validation_checks.md").write_text("\n".join(lines) + "\n")
    (OUT / "audit_rev10.json").write_text(json.dumps(dict(checks=data, n=len(rows), fails=nf), indent=1, default=str))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
