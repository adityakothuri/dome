#!/usr/bin/env python3
"""Seeded-fault run on a G1 layout (round 11): the fault lists of scripts/pack_seed_faults_u2.py (rounds 5 to 9) and scripts/pack_seed_faults_r10.py
(zones, spacing) are run as they are, then the faults of this file: one for every check that the older lists do not reach on a plain one-sided rectangle
(their fault needs a leg, a rail band or an under-board block), and the seeds for the electrical `flow` test of round 11.
  .venv/bin/python scripts/pack_seed_faults_g1.py state/placement/layout_G1_200x130.json > out/seeded_faults_G1.txt
A fault is CAUGHT when the named check FAILS and its line holds the expected words, which the unseeded line did not hold. An older fault that cannot exist
on this outline is printed as NOT APPLICABLE with the G1 fault that stands in for it; it is not counted."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack_seed_faults as sf  # noqa: E402
import pack_seed_faults_u2 as s2  # noqa: E402
import pack_seed_faults_r10 as s10  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = sf.MODS
mod, cor = sf.mod, sf.cor
# older faults that need the U outline (legs, overhang, rail bands, tunnel) or a moved-about geometry that a rectangle does not have: what replaces each here
NOT_APPLICABLE = {
    "POLYGON: Pi regulator pushed 4 mm over the right leg's inner edge": "G1: humidity sensor pushed over the lower edge",
    "POLYGON: humidity sensor moved 3 mm over the band's left end": "G1: humidity sensor pushed over the lower edge",
    "POLYGON: every screw on the left leg (Yb < 0, Xb > 140) removed": "G1: every screw within 60 mm of the upper left corner removed",
    "humidity sensor moved 10 mm in from the edge": "G1: humidity sensor moved 10 mm up from the lower edge (the older fault moves it along the edge it stands on here)",
    "port 1 bank feed moved under the charger's buck FETs": "G1: a rectangle of the bottom-layer bank feed of port 2 put under Q101 (port 1's feed is on top in this layout)",
    "lane 3V3_AON moved 0.05 mm beside lane AON_BAT": "the two lanes are on different layers here; the spacing faults of pack_seed_faults_r10.py are run below",
    "POLYGON: PV header slid 3 mm along the overhang, past its end at Xb 0": "G1: PV header moved 3 mm in from its edge",
    "TAILS: the Pi-regulator test loop TP1001 (tail not on file) moved over the right rail band (module 'pi' to Xb 5, Yb 2)": "none: outline G1 has no rail bands",
}


def faults(L):
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    find = lambda ref: next(q for p in P.values() for q in p.parts if q["ref"] == ref)
    W, H = L["board"]["w"], L["board"]["h"]
    F = []

    def f(check, words, what, fn):
        F.append((check, words, what, fn))
    f("inside", "past the allowed area", "G1: humidity sensor pushed 2 mm over the lower edge", lambda L: mod(L, "sht").update(yb=mod(L, "sht")["yb"] - 2.0))
    f("reach", "mm from a screw, limit", "G1: every screw within 60 mm of the upper left corner (Xb %.0f, Yb %.0f) removed" % (W, H),
      lambda L: L.__setitem__("screws", [s for s in L["screws"] if (s["xb"] - W) ** 2 + (s["yb"] - H) ** 2 > 60.0 ** 2]))
    f("access", "from the nearest edge", "G1: humidity sensor moved 10 mm up from the lower edge", lambda L: mod(L, "sht").update(yb=mod(L, "sht")["yb"] + 10.0))
    q101 = find("Q101")
    bot = next((c for c in L["corridors"] if c5.clayer(c) == "bottom" and c5.cnet(c) != "GND" and c.get("amps", 0) >= c5.BUS_AMPS), None)
    if bot:
        f("under bus", "Q101", "G1: a rectangle of the bottom-layer bus %s put under the charger FET Q101" % bot["id"],
          lambda L: cor(L, bot["id"])["rects"].append(dict(xb0=round(q101["cx"] - 3.2, 2), yb0=round(q101["cy"] - 1.0, 2), xb1=round(q101["cx"] + 3.2, 2), yb1=round(q101["cy"] + 1.0, 2), flow="x")))
    f("stretch", "lies on no plug-capable edge", "G1: PV header moved 3 mm in from its edge", lambda L: mod(L, "conn_pv").update(xb=mod(L, "conn_pv")["xb"] + 3.0))
    # ---- flow, electrical (round 11)
    def longer(cid, extra):
        def fn(L):
            c = cor(L, cid)
            r = dict(c["rects"][-1])
            if r["flow"] == "x":
                r.update(xb0=r["xb1"], xb1=r["xb1"] + extra)
            else:
                r.update(yb0=r["yb1"], yb1=r["yb1"] + extra)
            c["rects"].append(r)
        return fn

    def narrower(cid, w):
        def fn(L):
            for r in cor(L, cid)["rects"]:
                if r["flow"] == "x":
                    m = (r["yb0"] + r["yb1"]) / 2
                    r.update(yb0=m - w / 2, yb1=m + w / 2)
                else:
                    m = (r["xb0"] + r["xb1"]) / 2
                    r.update(xb0=m - w / 2, xb1=m + w / 2)
        return fn
    f("flow", "dock R': drawn copper drops", "FLOW: bank feed of port 1 made 90 mm longer (the chains to dock R then drop more than their budget)", longer("BAT_BANK_P1", 90.0))
    f("flow", "to the Pi': drawn copper loses", "FLOW: load bus to the Pi regulator made 150 mm longer at 1.0 mm (loss over the chain's budget)", longer("VLOAD_PI", 150.0))
    c5v = cor(L, "5V_PI")
    ln = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c5v["rects"])
    w_lim = c5.RHO_CU * (ln / 1000.0) / (c5.PI_RAIL_MOHM / 1000.0 * c5.T_OUTER) * 1000.0      # width at which this strip is exactly 2.0 mohm
    f("flow", "+5V_PI copper is", "FLOW: +5V_PI strip narrowed to %.2f mm (%.2f mm is 2.0 mohm over its %.1f mm; 5 %% past the limit)" % (w_lim / 1.05, w_lim, ln), narrower("5V_PI", w_lim / 1.05))
    g5 = next((c for c in L["corridors"] if c5.cnet(c) == "GND" and "5V_PI" in c.get("returns_for", [])), None)
    if g5:
        f("flow", "+5V_PI return copper is", "FLOW: the 5 V ground return made 8 mm longer (over 2.0 mohm back)", longer(g5["id"], 8.0))
    f("flow", "is not drawn", "FLOW: switch output SL_VIN deleted", lambda L: L["corridors"].remove(cor(L, "SL_VIN")))
    # ---- one-sided rule, posts, shared nets, channels
    f("under", "one-sided option has underside boxes", "G1: always-on block put under the board (the layout is one-sided)", lambda L: mod(L, "aon").update(side="bottom"))

    def post_in(L):
        mod(L, "aon").update(side="bottom")
        b = P["aon"].box
        L["screws"][0].update(xb=round(b[0] - 3.5 - c5.POST_CLR + 0.1, 2), yb=round((b[1] + b[3]) / 2, 2))      # post 0.4 mm from the box (0.5 wanted)
    f("posts", "aon", "G1: always-on block put under the board and screw %s moved to 0.4 mm from its box (0.5 wanted)" % L["screws"][0]["id"], post_in)
    f("shared nets", "PORT1_ISENSE", "G1: sense lane P1_SENSE deleted", lambda L: L["corridors"].remove(cor(L, "P1_SENSE")))
    bb = P["button"].box
    f("channels", "no free channel", "G1: a 3 mm wall of foreign copper drawn round the button header on the top, inner 2 and bottom",
      lambda L: L["corridors"].extend(dict(id="WALL_%s_%d" % (ly, k), net="WALL", layer=ly, amps=0.0, width_mm=3.0, rects=[dict(xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3], flow="x")], **{"from": dict(junction="W0"), "to": dict(junction="W0")})
                                      for ly in ("top", "inner", "bottom") for k, r in enumerate(((bb[0] - 5, bb[3] + 1, bb[2] + 5, bb[3] + 4), (bb[0] - 5, bb[1] - 4, bb[2] + 5, bb[1] - 1), (bb[0] - 5, bb[1] - 4, bb[0] - 2, bb[3] + 4), (bb[2] + 2, bb[1] - 4, bb[2] + 5, bb[3] + 4)))))
    return F


def main():
    path = sys.argv[1]
    L0 = json.load(open(path))
    base = sf.run(L0)
    print("seeded-fault run on %s (outline %s); unseeded: %d checks, FAIL: %s" % (os.path.relpath(path, fp.ROOT), L0.get("outline_file"), len(base), ", ".join(k for k, v in base.items() if v[0] == "FAIL") or "none"))
    print("%-12s %-14s %s" % ("check", "result", "fault -> what the check then says"))
    caught = n = 0
    seeded = set()
    lists = [("rounds 5 to 9 (pack_seed_faults_u2.py)", [(c, w, t, fn, True) for c, w, t, fn, *rest in [tuple(x) for x in s2.faults(L0)] if (rest[0] if rest else True)]),
             ("round 10 (pack_seed_faults_r10.py)", list(s10.faults(L0))), ("round 11 (this file)", [(c, w, t, fn, True) for c, w, t, fn in faults(L0)])]
    for title, fl in lists:
        print("-- %s" % title)
        for check, words, what, fn, need in fl:
            if what in NOT_APPLICABLE:
                print("%-12s %-14s %s -> replaced on this outline by: %s" % (check, "NOT APPLICABLE", what, NOT_APPLICABLE[what]))
                continue
            if not need or fn is None:
                print("%-12s %-14s %s -> the layout has nothing to seed this fault into" % (check, "SKIPPED", what))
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
            seeded.add(check)
            k = msg.find(words)
            print("%-12s %-14s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 70):k + 130] + "...") if k >= 0 else "[%s] %s" % (st, msg[:170])))
    print("%d of %d seeded faults caught. Checks with no seeded fault: %s" % (caught, n, ", ".join(k for k in base if k not in seeded) or "none"))
    return 0 if caught == n else 1


if __name__ == "__main__":
    sys.exit(main())
