#!/usr/bin/env python3
"""Seeded-fault run for the STRICT checker of round 13 (scripts/pack_checks6.py and the round-13 changes in floorplan_pack.py / pack_checks5.py).
The fault lists of rounds 5 to 11 are run as they are (scripts/pack_seed_faults_g1.py), then one or more faults for every test added in round 13, and the
two checks round 11 left without a seed (`depth`, `under parts`).
  .venv/bin/python scripts/pack_seed_faults_g2.py state/placement/layout_G2_192x112.json > out/seeded_faults_G2.txt
A fault is CAUGHT when the named check FAILS and its line holds the expected words, which the unseeded line did not hold."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack_seed_faults as sf  # noqa: E402
import pack_seed_faults_g1 as sg  # noqa: E402
import pack_seed_faults_u2 as s2  # noqa: E402
import pack_seed_faults_r10 as s10  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = sf.MODS
mod, cor = sf.mod, sf.cor


def faults(L):
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    find = lambda ref: next((p, q) for p in P.values() for q in p.parts if q["ref"] == ref)
    W, H = L["board"]["w"], L["board"]["h"]
    F = []

    def f(check, words, what, fn, undo=None):
        F.append((check, words, what, fn, undo))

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

    def narrower(cids, w):
        def fn(L):
            for cid in cids:
                for r in cor(L, cid)["rects"]:
                    if r["flow"] == "x":
                        m = (r["yb0"] + r["yb1"]) / 2
                        r.update(yb0=m - w / 2, yb1=m + w / 2)
                    else:
                        m = (r["xb0"] + r["xb1"]) / 2
                        r.update(xb0=m - w / 2, xb1=m + w / 2)
        return fn
    ids = {c["id"] for c in L["corridors"]}
    # ---------------- pads (review H1)
    pb = P["bar"]
    pad = next(d for q in pb.parts for d in q["pads"] if not d["th"] and d["net"] not in ("VBAT_SYS", None) and q["ref"].startswith("U"))
    f("pads", "lies on it", "PADS: a rectangle of the top bus VBAT_SYS laid over a pad of another net (%s) inside the bank bar, a module the bus ends in" % pad["net"],
      lambda L: cor(L, "VBAT_SYS")["rects"].insert(0, dict(xb0=round(pad["r"][0] - 1.5, 2), yb0=round(pad["r"][1] - 1.5, 2), xb1=round(pad["r"][2] + 1.5, 2), yb1=round(pad["r"][3] + 1.5, 2), flow="x")))

    def off_end(L):
        r = cor(L, "PORT1")["rects"][-1]
        r.update(xb0=r["xb0"] + 40.0, xb1=r["xb1"] + 40.0)
    f("pads", "touches no pad", "PADS: the last rectangle of PORT1 moved 40 mm away from the dock R pin (the end touches no pad)", off_end)
    pvp = cor(L, "PV_POS")["rects"][0]
    f("pads", "needed for PV-voltage copper", "PADS: a ground via field put 0.3 mm beside the PV-voltage strip PV_POS (0.5 needed)",
      lambda L: L["via_fields"].append(dict(id="SEED_F", net="GND", amps=1.0, xb0=pvp["xb0"], yb0=round(pvp["yb1"] + 0.3, 2), xb1=pvp["xb0"] + 1.0, yb1=round(pvp["yb1"] + 1.3, 2))))
    b2 = P["in2"].box if "in2" in P else P["in1"].box
    f("corridors", "not a module it ends in", "THROUGH: a rectangle of the top bus VLOAD_SL drawn across the box of a battery stage, a module it does not end in (the layout's `through` list names it; it is no longer read)",
      lambda L: (cor(L, "VLOAD_SL")["rects"].append(dict(xb0=round(b2[0] + 2, 2), yb0=round(b2[1] + 2, 2), xb1=round(b2[0] + 8, 2), yb1=round(b2[1] + 5, 2), flow="x")), cor(L, "VLOAD_SL").update(through=["in1", "in2", "bar", "switch"])))
    # ---------------- lanes (review C1)
    bl = next(z for z in pb.lanes if z["name"] == "bank")["r"]
    vl = next(z for z in pb.lanes if z["name"] == "vload")["r"]
    fld = dict(id="SEED_G", net="GND", amps=2.0, xb0=round((bl[0] + bl[2]) / 2, 2), yb0=round((bl[1] + bl[3]) / 2 - 1.0, 2), xb1=round((bl[0] + bl[2]) / 2 + 1.0, 2), yb1=round((bl[1] + bl[3]) / 2 + 1.0, 2))
    f("lanes", "via field SEED_G", "LANES: a ground via field put in the middle of the bank bar's 15 A lane (review C1: G_BANK_A1_1)", lambda L: L["via_fields"].append(dict(fld)))
    f("fields", "in the power lane", "LANES: the same via field, as the `fields` check sees it", lambda L: L["via_fields"].append(dict(fld)))
    f("lanes", "strip VBAT_SYS", "LANES: a rectangle of the top bus VBAT_SYS drawn across the bank bar's load-exit lane",
      lambda L: cor(L, "VBAT_SYS")["rects"].append(dict(xb0=round(vl[0] - 1, 2), yb0=round((vl[1] + vl[3]) / 2, 2), xb1=round(vl[2] + 1, 2), yb1=round((vl[1] + vl[3]) / 2 + 2, 2), flow="x")))
    kb = next(k for k in MODS["b03_bar"]["keepouts"] if k["what"].startswith("LANE name=bank"))
    y1 = kb["y1"]
    f("lanes", "mm needed on one layer", "LANES: the bank bar's lane narrowed to 6.0 mm in the module file's declaration (8.3 mm is the trace_widths.md width for 15 A)",
      lambda L: kb.update(y1=kb["y0"] + 6.0) if kb["y1"] - kb["y0"] > kb["x1"] - kb["x0"] or True else None, lambda: kb.update(y1=y1))
    old = kb["what"]
    f("lanes", "mm needed on one layer", "LANES: the bank bar's lane declared for 30 A (the lane is 8.3 mm: twice the current needs more)",
      lambda L: kb.update(what=old.replace("amps=15", "amps=30")), lambda: kb.update(what=old))
    # ---------------- flow (review H2, D-023)
    f("flow", "its own plan target", "FLOW: PV_CONN_P made 20 mm longer at its width (over its OWN plan target; its chain as a whole stays inside the pooled budget)", longer("PV_CONN_P", 20.0))
    f("flow", "bank node to the Starlink header and back is", "FLOW: switch output SL_VIN made 60 mm longer (bank node to the dish header and back over 15 mohm, starlink_direct.md line 217)", longer("SL_VIN", 60.0))
    f("flow", "+5V_PI copper is", "FLOW: the +5V_PI strip(s) narrowed to 1.0 mm (over 2.0 mohm each way with the copper inside the regulator module)", narrower([c for c in ("5V_PI", "5V_PI_B") if c in ids], 1.0))
    g5 = next((c for c in L["corridors"] if c5.cnet(c) == "GND" and "5V_PI" in c.get("returns_for", [])), None)
    if g5:
        f("flow", "+5V_PI return copper is", "FLOW: the 5 V ground return narrowed to a quarter of its width", narrower([g5["id"]], g5["width_mm"] / 4.0))
    if "BANK_A2" in ids:
        f("flow", "chain 'battery A2 to dock R': no corridor of BAT_BANK", "FLOW, second pack: the second stage's bank strip BANK_A2 and every other BAT_BANK strip but the first stage's deleted (the A2 chains are FOLLOWED now: round 11 only warned)",
          lambda L: L.__setitem__("corridors", [c for c in L["corridors"] if c5.cnet(c) != "BAT_BANK" or c["id"] == "BANK_A1"]))
        f("balance", "worst A-pack share", "BALANCE: the second stage's bank strip BANK_A2 made 160 mm longer (its pack then takes too little, the other over 64 %)", longer("BANK_A2", 160.0))
    # ---------------- routes (review M2)
    if L.get("routes"):
        n0 = sorted(k for k, v in L["routes"].items() if len(v) >= 6)[0]
        f("routes", "holds no saved inter-block routes", "ROUTES: the saved routes removed from the layout file", lambda L: L.pop("routes"))
        f("routes", "no saved route for %s" % n0, "ROUTES: the saved route of %s removed" % n0, lambda L: L["routes"].pop(n0))
        f("routes", "saved route of %s" % n0, "ROUTES: the middle third of the saved route of %s removed (its ends are no longer joined)" % n0,
          lambda L: L["routes"].__setitem__(n0, L["routes"][n0][:len(L["routes"][n0]) // 3] + L["routes"][n0][2 * len(L["routes"][n0]) // 3:]))
        f("channels", "saved routes exceed the channel capacity", "ROUTES: the saved route of %s copied onto forty other nets (grid edges over their capacity)" % n0,
          lambda L: L["routes"].update({k: L["routes"][k] + [e for e in L["routes"][n0] if e[0] != "via"] for k in sorted(L["routes"])[:40]}))
    f("routes", "supply rail +3V3_AON: corridor 3V3_AON is", "RAILS: the +3V3_AON trunk narrowed to 0.15 mm (the 0.15 mm track of round 11; 0.3 mm is the trace_widths.md figure)", narrower(["3V3_AON"], 0.15))
    br = next((c["id"] for c in L["corridors"] if c5.cnet(c) == "+3V3_AON" and c["id"].startswith("R_") and "junction" in c["to"] and c["from"].get("module")), None)
    if br:
        m_ = cor(L, br)["from"]["module"]
        f("routes", "no corridor of it ends in %s" % m_, "RAILS: the +3V3_AON branch to %s deleted (%s)" % (m_, br), lambda L: L.__setitem__("corridors", [c for c in L["corridors"] if c["id"] not in (br, br + "_stub")]))
    # ---------------- fields (review M5)
    g0 = next(f_ for f_ in L["via_fields"] if f_["net"] == "GND")
    f("fields", "of the same net", "FIELDS: a second ground via field put half over %s (their vias cannot both be there)" % g0["id"],
      lambda L: L["via_fields"].append(dict(g0, id="SEED_O", xb0=g0["xb0"] + 0.5, xb1=g0["xb1"] + 0.5)))
    # ---------------- depth, under parts (no seed in round 11)
    def deep(L):
        d = json.load(open(os.path.join(fp.ROOT, L["outline_file"])))
        d["D_max"], d["D_pref"] = H - 1.0, H - 2.0
        pth = os.path.join(fp.ROOT, "out", "tmp", "outline_seed_depth.json")
        json.dump(d, open(pth, "w"))
        L["outline_file"] = "out/tmp/outline_seed_depth.json"
    f("depth", "over the enclosure's limit", "DEPTH: the layout checked against a copy of its outline file that limits the depth to 1 mm less than the board (outline G1 itself sets no limit)", deep)
    pl, l101 = find("L101")
    sb = MODS["b15_sht40"]["bounding_box"]
    f("under parts", "sits under the inductor L101", "UNDER PARTS: the humidity sensor block put under the board directly under the charger's inductor L101",
      lambda L: mod(L, "sht").update(side="bottom", xb=round(l101["cx"] - sb["w"] / 2, 2), yb=round(l101["cy"] - sb["h"] / 2, 2)))
    return F


def main():
    path = sys.argv[1]
    L0 = json.load(open(path))
    base = sf.run(L0)
    print("seeded-fault run on %s (outline %s), STRICT checker of round 13; unseeded: %d checks, FAIL: %s" % (os.path.relpath(path, fp.ROOT), L0.get("outline_file"), len(base), ", ".join(k for k, v in base.items() if v[0] == "FAIL") or "none"))
    print("%-12s %-14s %s" % ("check", "result", "fault -> what the check then says"))
    caught = n = 0
    seeded = set()
    lists = []
    for title, mk in (("rounds 5 to 9 (pack_seed_faults_u2.py)", lambda: [(c, w, t, fn, None, True) for c, w, t, fn, *rest in [tuple(x) for x in s2.faults(L0)] if (rest[0] if rest else True)]),
                      ("round 10 (pack_seed_faults_r10.py)", lambda: [(c, w, t, fn, None, need) for c, w, t, fn, need in s10.faults(L0)]),
                      ("round 11 (pack_seed_faults_g1.py)", lambda: [(c, w, t, fn, None, True) for c, w, t, fn in sg.faults(L0)]),
                      ("round 13 (this file)", lambda: [(c, w, t, fn, undo, True) for c, w, t, fn, undo in faults(L0)])):
        try:
            lists.append((title, mk()))
        except Exception as ex:
            print("-- %s: the list could not be built on this layout (%s: %s)" % (title, type(ex).__name__, ex))
    for title, fl in lists:
        print("-- %s" % title)
        for check, words, what, fn, undo, need in fl:
            if what in sg.NOT_APPLICABLE:
                print("%-12s %-14s %s -> replaced on this outline by: %s" % (check, "NOT APPLICABLE", what, sg.NOT_APPLICABLE[what]))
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
            finally:
                if undo:
                    undo()
            hit = st == "FAIL" and words in msg and words not in base.get(check, ("", ""))[1]
            caught += hit
            seeded.add(check)
            k = msg.find(words)
            print("%-12s %-14s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 70):k + 150] + "...") if k >= 0 else "[%s] %s" % (st, msg[:170])))
    print("%d of %d seeded faults caught. Checks with no seeded fault: %s" % (caught, n, ", ".join(k for k in base if k not in seeded) or "none"))
    return 0 if caught == n else 1


if __name__ == "__main__":
    sys.exit(main())
