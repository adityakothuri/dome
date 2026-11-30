#!/usr/bin/env python3
"""Seeded-fault run on a U2 / U2b layout (round 9): the faults of scripts/pack_seed_faults_u1.py that apply, plus one for every test added in round 9
(under-board blocks against the other side, the rail-band height, the dock lead length, the soldered lead pads).
  .venv/bin/python scripts/pack_seed_faults_u2.py state/placement/layout_U2b.json > out/seeded_faults_U2b.txt
One fault at a time is put into a copy of the layout; a fault is CAUGHT when the named check FAILS and its line holds the expected words, which the
unseeded run did not have. Faults that need something the layout does not have are printed as SKIPPED, not counted."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack_seed_faults as sf  # noqa: E402
import pack_seed_faults_u1 as s1  # noqa: E402
import floorplan_pack as fp  # noqa: E402

MODS = sf.MODS
mod, cor = sf.mod, sf.cor


def faults(L):
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    find = lambda ref: next(q for p in P.values() for q in p.parts if q["ref"] == ref)
    has = lambda cid: any(c["id"] == cid for c in L["corridors"])
    under = [p for p in P.values() if p.side == "bottom"]
    F = []

    def f(check, words, what, fn, need=True):
        F.append((check, words, what, fn, need))
    # ---- faults of the U1 run that do not depend on U1's own arrangement (the short-end PV header, the notch positions are the same on U2)
    skip = ("PV header slid 6 mm up the right short end", "an under-board block entered 12 mm tall", "button header moved onto the PV protection block")
    for t in s1.faults(L):
        if not any(k in t[2] for k in skip):
            F.append(t)
    f("stretch", "outside its stretch", "POLYGON: PV header slid 3 mm along the overhang, past its end at Xb 0", lambda L: mod(L, "conn_pv").update(xb=mod(L, "conn_pv")["xb"] + 3.0))
    # ---- round 9: under-board tests
    if under:
        u0 = under[0].id
        small = min(under, key=lambda p: (p.box[2] - p.box[0]) * (p.box[3] - p.box[1])).id
        l1001, l101, lp = find("L1001"), find("L101"), (L.get("lead_pads") or [None])[0]
        q103 = find("Q103")
        j1001 = find("J1001")
        sw = next(d for d in find("U1001")["pads"] if d["net"] == "PI_SW")

        def put(mid, x, y):
            return lambda L: mod(L, mid).update(xb=round(x, 2), yb=round(y, 2))
        f("under parts", "under the inductor L1001", "UNDER: block '%s' moved under the Pi regulator's inductor" % small, put(small, l1001["cx"] - 3.0, l1001["cy"] - 3.0))
        f("under parts", "switch-node pad", "UNDER: block '%s' moved under the Pi buck's switch pin" % small, put(small, sw["x"] - 1.0, sw["y"] - 1.0))
        f("under parts", "under the hot loop", "UNDER: block '%s' moved under the charger's boost-leg hot loop (Q103)" % small, put(small, q103["cx"] - 2.0, q103["cy"] - 2.0))
        f("under parts", "lead pad", "UNDER: block '%s' moved under the soldered dock R lead pads" % small, put(small, lp["plus"][0] - 2.0, lp["plus"][1] - 2.0) if lp else (lambda L: None), lp is not None)
        f("under", "solder joint of J1001", "UNDER: block '%s' moved under the Pi harness header's solder joints" % small, put(small, j1001["cx"] - 3.0, j1001["cy"] - 3.0))
        f("under", "over the flat step", "UNDER: block '%s' moved to Yb 46 (flat step from Yb 43.9: 3.5 mm clear)" % u0, lambda L: mod(L, u0).update(yb=46.0))
        tall = next((p.id for p in under if p.mod["max_height"]["mm"] <= 5.0), None)
        f("under", "tall", "UNDER: under-board height limit set to 2.0 mm over the rail bands and under the legs in a copy of the outline file (blocks of 2.2 to 4.5 mm must fail)", "OUTLINE_H2", tall is not None)
        f("under", "A (more than", "UNDER: the Pi signal cluster is fine, the Starlink switch (7.5 A) put under the board", lambda L: mod(L, "switch").update(side="bottom", xb=60.0, yb=30.0))
        f("under", "holds a connector", "UNDER: the button header block put under the board", lambda L: mod(L, "button").update(side="bottom", xb=60.0, yb=30.0))
        f("under", "no top-side relay strip", "UNDER: the MCU's top-side test-pad strip deleted", lambda L: L.update(reserved=[r for r in L["reserved"] if r.get("relays") != "mcu"]), any(r.get("relays") == "mcu" for r in L["reserved"]))
        inner = next((c["id"] for c in L["corridors"] if c.get("layer") in ("inner", "inner2")), None)
        b0 = under[0].box
        f("under", "inner-2 run", "UNDER: inner-2 run %s moved over block '%s' (the ground next to its decoupling must stay solid)" % (inner, u0),
          lambda L: cor(L, inner)["rects"][0].update(xb0=b0[0] + 2, xb1=b0[0] + 8, yb0=b0[1] + 2, yb1=b0[1] + 6), inner is not None)
        vf = next((v for v in L.get("via_fields", []) if v["net"] != "GND"), None)
        f("fields", "in the underside box", "UNDER: a power via field moved into the box of block '%s'" % u0, lambda L: next(v for v in L["via_fields"] if v["net"] != "GND").update(xb0=b0[0] + 3, yb0=b0[1] + 3, xb1=b0[0] + 7, yb1=b0[1] + 6), vf is not None)
        f("posts", "under-board box", "UNDER: first screw moved into the box of block '%s'" % u0, lambda L: L["screws"][0].update(xb=round(b0[0] + 5, 1), yb=round(b0[1] + 5, 1)))
    # ---- round 9: dock lead length, tails
    if L.get("lead_pads"):
        def far(L):
            lp = L["lead_pads"][0]
            lp["plus"], lp["minus"] = [100.0, 21.0], [95.0, 21.0]
        f("leads", "from its carrier", "DOCK: the soldered dock R + pad moved to Xb 100 (round 8's place: 130 mm lead over the Pi)", far)
    f("metal", "tail length is not on file", "TAILS: the Pi-regulator test loop TP1001 (tail not on file) moved over the right rail band (module 'pi' to Xb 5, Yb 2)", lambda L: mod(L, "pi").update(xb=5.0, yb=2.0))
    return F


def main():
    path = sys.argv[1]
    L0 = json.load(open(path))
    base = sf.run(L0)
    print("seeded-fault run on %s (outline %s); unseeded: %d checks, FAIL: %s" % (os.path.relpath(path, fp.ROOT), L0.get("outline_file"), len(base), ", ".join(k for k, v in base.items() if v[0] == "FAIL") or "none"))
    print("%-12s %-8s %s" % ("check", "result", "fault -> what the check then says"))
    caught = n = 0
    seeded = set()
    for check, words, what, fn, need in faults(L0):
        if not need:
            print("%-12s %-8s %s -> the layout has nothing to seed this fault into" % (check, "SKIPPED", what))
            continue
        L = copy.deepcopy(L0)
        n += 1
        env = None
        try:
            if fn == "OUTLINE_H2":      # a fault in the outline file's figures: a temporary copy with the limits lowered
                d = json.load(open(os.path.join(fp.ROOT, L0["outline_file"])))
                d["under_rail_h_max"] = 2.0
                for z in d.get("under_zones", []):
                    z["max_h"] = 2.0
                env = os.path.join(fp.ROOT, "out", "tmp", "seed_outline_h2.json")
                os.makedirs(os.path.dirname(env), exist_ok=True)
                json.dump(d, open(env, "w"))
                os.environ["PACK_OUTLINE"] = env
            else:
                fn(L)
            r = sf.run(L)
            st, msg = r.get(check, ("?", "check did not run"))
        except Exception as ex:
            st, msg = "ERROR", "%s: %s" % (type(ex).__name__, ex)
        finally:
            if env:
                os.environ.pop("PACK_OUTLINE", None)
                os.remove(env)
        hit = st == "FAIL" and words in msg and (words not in base.get(check, ("", ""))[1] or msg != base[check][1])
        caught += hit
        seeded.add(check)
        k = msg.find(words)
        print("%-12s %-8s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 70):k + 110] + "...") if k >= 0 else "[%s] %s" % (st, msg[:150])))
    print("%d of %d seeded faults caught. Checks with no seeded fault: %s" % (caught, n, ", ".join(k for k in base if k not in seeded) or "none"))
    return 0 if caught == n else 1


if __name__ == "__main__":
    sys.exit(main())
