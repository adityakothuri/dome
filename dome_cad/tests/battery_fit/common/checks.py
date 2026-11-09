"""Battery fit tests: validity and interference checks for one variant (run after build.py).

  1. validity: every printed STEP re-imports as exactly one valid solid with positive volume; every bought solid valid
  2. interference (common volume, mm3): printed vs printed, bought vs printed, bought vs bought, zones vs everything
     (intended contacts are faces, so they give 0; the mated Powerpole pairs are the one intended overlap)
  3. battery clearance: least distance from each battery body to every printed part and every other part >= 2.0 mm
     (its own foam pads, leads and plug excluded)
  4. containment: everything inside A stays inside A's outline and depth; everything in a pack inside the pack
  5. dish: A shell, adapter, well cover, right pack base and lid, kickstand vs Starlink's official STEP (right half: OCC
     booleans fail on the left half of that STEP; the parts are mirror-symmetric)

Writes <variant>/checks.md and <variant>/checks.json. Exit code 1 if anything fails.
Run: .venv/bin/python tests/battery_fit/common/checks.py <variant> [...]
"""
import json
import sys
import time
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vfit as V  # noqa: E402

A, M, L = V.A, V.M, V.L
TOL = 0.01                                  # mm3
CLEAR = 2.0
T0 = time.time()
INTENDED = {frozenset(("Powerpole A R", "Powerpole B R")), frozenset(("Powerpole A L", "Powerpole B L"))}


def log(m):
    print(f"[{time.time() - T0:6.1f}s] {m}", flush=True)


def bb_overlap(a, b, g=0.0):
    return not (a.xmax + g < b.xmin or b.xmax + g < a.xmin or a.ymax + g < b.ymin or b.ymax + g < a.ymin
                or a.zmax + g < b.zmin or b.zmax + g < a.zmin)


def common_vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception as e:  # noqa: BLE001
        return f"boolean failed: {e}"


def owner(n):
    """Battery an item belongs to (its own foam / leads / plug are not 'other parts' for the clearance check)."""
    for k in ("A battery", "R pack battery", "L pack battery"):
        if n.replace("_", " ").startswith(k):
            return k
    return None


def side_of(n):
    if n.startswith("R pack") or n in ("b_side_r", "b_side_r_lid") or n.endswith(" R") or "R_pack" in n:
        return "R"
    if n.startswith("L pack") or n in ("b_side_l", "b_side_l_lid") or n.endswith(" L") or "L_pack" in n:
        return "L"
    return "A"


def main(variant):
    V.load(variant)
    d = V.FIT / variant
    rec = json.loads((d / "build.json").read_text())
    res = dict(variant=variant, validity=[], interference=[], clearance=[], containment=[], dish=[], fails=0)
    # ---------------- 1. validity
    P = {}
    for n, r in rec["printed"].items():
        s = cq.importers.importStep(str(d / r["file"])).val()
        ok = len(s.Solids()) == 1 and s.isValid() and s.Volume() > 0
        res["validity"].append(dict(part=n, solids=len(s.Solids()), valid=s.isValid(), volume_cm3=round(s.Volume() / 1000, 2), ok=ok))
        res["fails"] += not ok
        P[n] = A.oriented(A.to_h(s))
    BO = V.bought()
    for n, (s, grp, m, c) in BO.items():
        if grp == "printed":
            continue
        ok = s.isValid() and s.Volume() > 0
        if not ok:
            res["validity"].append(dict(part=n, solids=len(s.Solids()), valid=s.isValid(), volume_cm3=round(s.Volume() / 1000, 3), ok=False))
            res["fails"] += 1
    BO = {n: v for n, v in BO.items() if v[1] != "printed"}
    # closure: A's shell reaches the cover, the cover and the packs end on the common underside, the packs' tops at PACK_TOP_H
    def hb(n):
        b = P[n].BoundingBox()
        return b.zmin, b.zmax
    closure = [("a_shell top floor at h 0", hb("a_shell")[0], 0.0), ("a_shell cord tongue into the cover groove (h D - 3 + 0.6)", hb("a_shell")[1], L.D - L.COVER_T + L.TONGUE["h"]),
               ("a_cover outer face at h D", hb("a_cover")[1], L.D), ("b_side_r floor at h D", hb("b_side_r")[1], L.D),
               ("b_side_r_lid top at PACK_TOP_H", hb("b_side_r_lid")[0], L.PACK_TOP_H)]
    res["closure"] = []
    for nm, got, want in closure:
        ok = abs(got - want) < 0.05
        res["closure"].append(dict(what=nm, h=round(got, 2), want=round(want, 2), ok=ok))
        res["fails"] += not ok
    log(f"validity: {len(P)} printed + {len(BO)} bought, {res['fails']} failures")
    # ---------------- 2. interference
    items = [(n, s, "printed") for n, s in P.items()] + [(n, v[0], "zone" if v[1] == "zone" else "bought") for n, v in BO.items()]
    bbs = {n: s.BoundingBox() for n, s, _ in items}
    npair = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (na, sa, ka), (nb, sb, kb) = items[i], items[j]
            if ka == kb == "zone":
                continue
            if not bb_overlap(bbs[na], bbs[nb]):
                continue
            if owner(na) and owner(na) == owner(nb):
                continue                                    # a battery and its own foam / leads / plug touch by design
            npair += 1
            v = common_vol(sa, sb)
            if isinstance(v, str) or v > TOL:
                intended = frozenset((na, nb)) in INTENDED
                res["interference"].append(dict(a=na, b=nb, kinds=f"{ka}/{kb}", overlap_mm3=v if isinstance(v, str) else round(v, 3),
                                                intended=intended, note="mated Powerpole housings (7.5 mm engagement)" if intended else ""))
                res["fails"] += not intended
    log(f"interference: {npair} candidate pairs, {sum(not r['intended'] for r in res['interference'])} unintended overlaps")
    # ---------------- 3. battery clearance
    for bn in ("A battery", "R pack battery", "L pack battery"):
        b = BO[bn][0]
        bbb = b.BoundingBox()
        worst = (1e9, None)
        for n, s, k in items:
            if n == bn or owner(n) == bn or k == "zone":
                continue
            if not bb_overlap(bbb, bbs[n], g=CLEAR + 1):
                continue
            dist = b.distance(s)
            if dist < worst[0]:
                worst = (dist, n)
        ok = worst[0] >= CLEAR - 1e-3
        res["clearance"].append(dict(battery=bn, least_mm=round(worst[0], 2), to=worst[1], ok=ok))
        res["fails"] += not ok
    log("clearance done")
    # ---------------- 4. containment
    a_env = M.poly_prism(M.a_plan(), 0.0, L.D, r=L.R_V)
    pk_env = M.poly_prism(V.M.B.side_plan(), L.PACK_TOP_H, L.D, r=3.0)
    for n, s, k in items:
        if k == "printed":
            continue
        sd = side_of(n)
        if n.startswith("Southco") or n.startswith("Powerpole") or n.startswith("port:"):
            continue                                        # hinges sit outside on the bar; Powerpoles bridge A and pack; port nuts in the wall
        env = a_env if sd == "A" else (pk_env if sd == "R" else pk_env.mirror("YZ"))
        inside = common_vol(s, env)
        vol = s.Volume()
        ok = not isinstance(inside, str) and inside >= vol - 0.05
        if not ok:
            res["containment"].append(dict(part=n, inside_mm3=inside if isinstance(inside, str) else round(inside, 2), volume_mm3=round(vol, 2), ok=False))
            res["fails"] += 1
    res["containment_checked"] = sum(1 for n, s, k in items if k != "printed")
    log("containment done")
    # ---------------- 5. dish
    log("loading the Starlink STEP")
    dish = A.load_dish_h()
    right = dish.intersect(A.box(0.0, 140.0, -160.0, 160.0, -40.0, 60.0))
    res["dish_half_cm3"] = round(right.Volume() / 1000, 1)          # sanity: the half dish is really there
    if right.Volume() < 0.3 * dish.Volume():
        res["fails"] += 1
        res["dish"].append(dict(part="(dish half)", overlap_mm3="half-dish boolean failed", ok=False))
    for n in ("a_shell", "adapter", "well_cover", "b_side_r", "b_side_r_lid", "stand_panel", "stand_bar", "a_cover"):
        part_r = P[n].intersect(A.box(0.0, 400.0, -400.0, 400.0, -100.0, 600.0))
        v = common_vol(part_r, right)
        ok = not isinstance(v, str) and v <= 0.05
        res["dish"].append(dict(part=n, overlap_mm3=v if isinstance(v, str) else round(v, 3), ok=ok))
        res["fails"] += not ok
    log(f"dish done; total failures {res['fails']}")
    (d / "checks.json").write_text(json.dumps(res, indent=1))
    write_md(d, res)
    return res["fails"]


def write_md(d, r):
    t = [f"# Checks: {r['variant']}", "",
         ("**Result: " + ("PASS, 0 failures" if r["fails"] == 0 else f"FAIL, {r['fails']} failures") + ".** CAD only "
         "(B-rep booleans and distances in CadQuery/OCC). Nothing here is a print, a fit test or a measurement."), "",
         "## 1. Validity (every printed part one valid solid)", "", "| part | solids | valid | volume cm3 |", "| --- | --- | --- | --- |"]
    t += [f"| {v['part']} | {v['solids']} | {v['valid']} | {v['volume_cm3']} |" for v in r["validity"]]
    t += ["", "Closure (the shell really reaches the cover; packs end on the common underside):", "", "| what | h | want | ok |", "| --- | --- | --- | --- |"]
    t += [f"| {v['what']} | {v['h']} | {v['want']} | {v['ok']} |" for v in r["closure"]]
    t += ["", "## 2. Interference (common volume > 0.01 mm3)", ""]
    if r["interference"]:
        t += ["| a | b | kinds | overlap mm3 | intended |", "| --- | --- | --- | --- | --- |"]
        t += [f"| {v['a']} | {v['b']} | {v['kinds']} | {v['overlap_mm3']} | {'yes: ' + v['note'] if v['intended'] else '**NO**'} |" for v in r["interference"]]
    else:
        t.append("None.")
    t += ["", "Pairs checked: every printed part, bought part, battery item and reserved zone against every other (bounding boxes first); "
          "zone-vs-zone and a battery vs its own foam, leads and plug are skipped.", "",
          "## 3. Battery clearance (least distance to anything that is not its own foam / leads / plug, >= 2.0 mm)", "",
          "| battery | least mm | to | ok |", "| --- | --- | --- | --- |"]
    t += [f"| {v['battery']} | {v['least_mm']} | {v['to']} | {v['ok']} |" for v in r["clearance"]]
    t += ["", f"## 4. Containment ({r['containment_checked']} parts and zones inside A's or a pack's envelope)", ""]
    t += ["All inside." if not r["containment"] else "\n".join(f"- **{v['part']}** sticks out: {v['inside_mm3']} of {v['volume_mm3']} mm3 inside" for v in r["containment"])]
    t += ["", "## 5. Housing vs the Starlink Mini (official STEP, right half)", "", "| part | overlap mm3 | ok |", "| --- | --- | --- |"]
    t += [f"| {v['part']} | {v['overlap_mm3']} | {v['ok']} |" for v in r["dish"]]
    t += ["", f"Half-dish solid used: {r.get('dish_half_cm3')} cm3 (sanity check that the boolean kept it)."]
    (d / "checks.md").write_text("\n".join(t) + "\n")


if __name__ == "__main__":
    bad = 0
    for v in sys.argv[1:] or V.VARIANTS:
        bad += main(v)
    sys.exit(1 if bad else 0)
