#!/usr/bin/env python3
"""Round 10 (30 Nov 2026): seeded faults for the two checks that had none, `zones` and `spacing` (CRITIC 2026-11-30_layout_U2b M7).
  .venv/bin/python scripts/pack_seed_faults_r10.py state/placement/layout_X.json > out/seeded_faults_zones_spacing_X.txt
Every fault here sits JUST PAST its limit (0.1 mm for distances), not metres away. One fault at a time in a copy of the layout.
Catch rule (stricter than scripts/pack_seed_faults_u2.py line 111): the named check FAILS and its line holds words that NAME THE SEEDED ITEM and that the
unseeded line did not hold. A changed message alone does not count. Faults the layout has nothing for are printed SKIPPED and not counted."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack_seed_faults as sf  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = sf.MODS
mod = sf.mod
PAST = 0.1


def placed(L):
    return {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}


def shift_to_gap(L, mid, rect_of, target, want, axis_order=("x-", "x+", "y+", "y-")):
    """Move module `mid` rigidly so that rect_of(P[mid]) stands `want` mm from rectangle `target` (beside it, overlapping it along the other axis).
    Returns the function that does it. The module may then overlap other things: those are other checks; only the named check is read."""
    def fn(L):
        P = placed(L)
        r = rect_of(P[mid])
        m = mod(L, mid)
        cyr, cyt = (r[1] + r[3]) / 2, (target[1] + target[3]) / 2
        m["yb"] = round(m["yb"] + (cyt - cyr), 3)                 # level with the target
        m["xb"] = round(m["xb"] + (target[0] - want - r[2]), 3)   # its high-Xb side `want` mm before the target's low-Xb side
    return fn


def faults(L):
    P = placed(L)
    find = lambda ref: next(((p, q) for p in P.values() for q in p.parts if q["ref"] == ref), (None, None))
    F = []

    def f(check, words, what, fn, need=True):
        F.append((check, words, what, fn, need))
    # ---------------- zones
    hot = [p for p in P.values() if p.pl["module"].startswith(fp.HOT_MODS)]
    a, b = (hot[0], hot[1]) if len(hot) >= 2 else (None, None)
    if a:
        f("zones", "are %.1f mm apart (limit" % (fp.HOT_GAP - PAST), "ZONES: hot block '%s' moved to %.1f mm from hot block '%s' (limit %.1f)" % (b.id, fp.HOT_GAP - PAST, a.id, fp.HOT_GAP),
          shift_to_gap(L, b.id, lambda p: p.box, a.box, fp.HOT_GAP - PAST))
    pq, qq = find("U465")
    ps, qs = find("L1001")
    if qq and qs:
        f("zones", "port ADC U465", "ZONES: block '%s' moved so the port ADC U465 stands %.1f mm from the inductor L1001 (limit %.1f; another switch-node part of that block may then be nearer still)" % (pq.id, fp.QUIET_MIN - PAST, fp.QUIET_MIN),
          shift_to_gap(L, pq.id, lambda p: next(q["r"] for q in p.parts if q["ref"] == "U465"), qs["r"], fp.QUIET_MIN - PAST))
    else:
        f("zones", "port ADC U465", "ZONES: port ADC near a switch-node part", None, False)
    NV = fp.intent()["v"]
    hv = next(((p, q, d) for p in P.values() for q in p.parts for d in q["pads"] if NV.get(d["net"], 0) > fp.HV_V and p.pl["module"] == "b02_pv"), None)
    pb, qb = find("J1701")
    if hv and qb:
        tgt = hv[2]["r"]
        f("zones", "low-voltage connector J1701", "ZONES: button header J1701 moved so its nearest pad stands %.1f mm from the PV-voltage pad %s.%s (%s) (limit %.1f)" % (fp.HV_CONN_GAP - PAST, hv[1]["ref"], hv[2]["n"], hv[2]["net"], fp.HV_CONN_GAP),
          shift_to_gap(L, pb.id, lambda p: max((d["r"] for q in p.parts if q["ref"] == "J1701" for d in q["pads"] if d["net"]), key=lambda r: r[2]), tgt, fp.HV_CONN_GAP - PAST))
    else:
        f("zones", "low-voltage connector J1701", "ZONES: low-voltage connector near a PV-voltage pad", None, False)
    # ---------------- spacing
    by = {}
    for c in L.get("corridors", []):
        by.setdefault(c5.clayer(c), []).append(c)
    pair = None
    for layer, cs in by.items():
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                if c5.cnet(cs[i]) != c5.cnet(cs[j]) and c5.cnet(cs[i]) != "GND" and c5.cnet(cs[j]) != "GND":
                    pair = (cs[i]["id"], cs[j]["id"], layer)
                    break
            if pair:
                break
        if pair:
            break

    def near(L):
        ca = next(c for c in L["corridors"] if c["id"] == pair[0])
        cb = next(c for c in L["corridors"] if c["id"] == pair[1])
        r = ca["rects"][0]
        k = dict(cb["rects"][-1])
        w = k["xb1"] - k["xb0"]
        k.update(xb0=round(r["xb1"] + c5.SPACE - 0.05, 3), xb1=round(r["xb1"] + c5.SPACE - 0.05 + w, 3), yb0=r["yb0"], yb1=r["yb1"])      # a copy of B's last rectangle 0.10 mm beside A's first
        cb["rects"].append(k)
    f("spacing", "%s and %s are 0.10 mm apart" % (pair[0], pair[1]) if pair else "apart on", "SPACING: a rectangle of %s put %.2f mm beside %s on %s (limit %.2f)" % ((pair[1], c5.SPACE - 0.05, pair[0], pair[2], c5.SPACE) if pair else ("-", 0, "-", "-", 0)),
      near, pair is not None)
    cc = next((c for c in L.get("corridors", []) if c5.clayer(c) == "inner2"), None) or (L.get("corridors") or [None])[0]
    s0 = (L.get("screws") or [None])[0]

    def hole(L):
        c = next(c_ for c_ in L["corridors"] if c_["id"] == cc["id"])
        r = c["rects"][0]
        s = L["screws"][0]
        s["xb"] = round(r["xb1"] + c5.HOLE_R + c5.HOLE_CLR - PAST, 3)      # hole wall 0.4 mm from the copper (0.5 wanted)
        s["yb"] = round((r["yb0"] + r["yb1"]) / 2, 3)
    f("spacing", "%s (%s) is %.2f mm from the hole wall of %s" % (cc["id"], c5.clayer(cc), c5.HOLE_CLR - PAST, s0["id"]) if cc and s0 else "hole wall",
      "SPACING: screw %s moved so its hole wall is %.1f mm from the copper of %s (limit %.1f)" % (s0["id"] if s0 else "-", c5.HOLE_CLR - PAST, cc["id"] if cc else "-", c5.HOLE_CLR), hole, bool(cc and s0))
    return F


def main():
    path = sys.argv[1]
    L0 = json.load(open(path))
    base = sf.run(L0)
    print("seeded faults for zones and spacing on %s (outline %s); unseeded: zones %s, spacing %s" % (os.path.relpath(path, fp.ROOT), L0.get("outline_file"), base.get("zones", ("?",))[0], base.get("spacing", ("?",))[0]))
    print("%-9s %-8s %s" % ("check", "result", "fault -> what the check then says"))
    caught = n = 0
    for check, words, what, fn, need in faults(L0):
        if not need:
            print("%-9s %-8s %s -> the layout has nothing to seed this fault into" % (check, "SKIPPED", what))
            continue
        L = copy.deepcopy(L0)
        n += 1
        try:
            fn(L)
            st, msg = sf.run(L).get(check, ("?", "check did not run"))
        except Exception as ex:
            st, msg = "ERROR", "%s: %s" % (type(ex).__name__, ex)
        hit = st == "FAIL" and words in msg and words not in base.get(check, ("", ""))[1]
        caught += hit
        k = msg.find(words)
        print("%-9s %-8s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 60):k + 150] + "...") if k >= 0 else "[%s] %s" % (st, msg[:200])))
    print("%d of %d seeded faults caught (strict rule: the line must name the seeded item)" % (caught, n))
    return 0 if caught == n else 1


if __name__ == "__main__":
    sys.exit(main())
