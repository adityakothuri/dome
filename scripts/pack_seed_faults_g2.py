#!/usr/bin/env python3
"""Seeded-fault run for the STRICT checker of rounds 13 and 14 (scripts/pack_checks6.py and the round-13 changes in floorplan_pack.py / pack_checks5.py).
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


# ---------------------------------------------------------------- round 14: the four gaps of the round-13 run, and the seeds that were built wrong
R14_REPLACED = {      # older seed -> why it is not run here and which round-14 seed replaces it
    "POLYGON: Starlink header moved to Xb 110 on the lower edge (over the Pi sockets: no plug edge there)":
        "outline G1 has plug room along every edge, so Xb 110 is no fault here (the U outlines' no-plug stretch does not exist); replaced by R14 seed "
        "'STRETCH: the Starlink header's edge given a no-plug stretch where the header stands' and 'STRETCH: a raised neighbour put in the PV header's plug room'",
    "G1: PV header moved 3 mm in from its edge":
        "that seed added 3 mm to Xb, which on G2 slides the PV header ALONG the upper edge it stands on (no fault); replaced by R14 seed 'STRETCH: PV header moved 3 mm in, square to its edge'",
    "FLOW: bank feed of port 1 made 90 mm longer (the chains to dock R then drop more than their budget)":
        "that seed added a rectangle past the corridor's end, so the end no longer reached port 1 and the chain failed as 'not joined'; replaced by R14 seed with a U-shaped detour that keeps both ends",
    "FLOW: load bus to the Pi regulator made 150 mm longer at 1.0 mm (loss over the chain's budget)":
        "same fault in the seed (end moved off the regulator); replaced by R14 seed with a detour that keeps both ends",
    "BALANCE: the second stage's bank strip BANK_A2 made 160 mm longer (its pack then takes too little, the other over 64 %)":
        "160 mm past the end moved the end and gave only 61.3 %; replaced by R14 seed: a detour that keeps both ends, long enough by the two_pack_a.md model to pass 64 %",
}
R14_REPLACED_PREFIX = {"FLOW: +5V_PI strip narrowed to": "that seed narrowed only the top copy of a DOUBLED bus; the bottom copy in parallel kept +5V_PI at 1.2 mohm, under the limit, so it was no fault; "
                                                          "replaced by R14 seed: both copies narrowed so that the drawn copper is 5 % past 2.0 mohm"}


def replaced(what):
    if what in R14_REPLACED:
        return R14_REPLACED[what]
    return next((v for k, v in R14_REPLACED_PREFIX.items() if what.startswith(k)), None)


def detour(L, cid, extra):
    """Make corridor cid about `extra` mm longer with a U-shaped detour in the middle of its longest rectangle; both ends stay where they are."""
    c = cor(L, cid)
    k = max(range(len(c["rects"])), key=lambda i: (c["rects"][i]["xb1"] - c["rects"][i]["xb0"]) if c["rects"][i]["flow"] == "x" else (c["rects"][i]["yb1"] - c["rects"][i]["yb0"]))
    r = c["rects"][k]
    h = extra / 2.0
    if r["flow"] == "x":
        wd = r["yb1"] - r["yb0"]
        xm = (r["xb0"] + r["xb1"]) / 2 - wd
        new = [dict(xb0=r["xb0"], yb0=r["yb0"], xb1=xm, yb1=r["yb1"], flow="x"), dict(xb0=xm, yb0=r["yb0"], xb1=xm + wd, yb1=r["yb1"] + h, flow="y"),
               dict(xb0=xm, yb0=r["yb0"] + h, xb1=xm + 2 * wd, yb1=r["yb1"] + h, flow="x"), dict(xb0=xm + wd, yb0=r["yb0"], xb1=xm + 2 * wd, yb1=r["yb1"] + h, flow="y"),
               dict(xb0=xm + 2 * wd, yb0=r["yb0"], xb1=r["xb1"], yb1=r["yb1"], flow="x")]
    else:
        wd = r["xb1"] - r["xb0"]
        ym = (r["yb0"] + r["yb1"]) / 2 - wd
        new = [dict(xb0=r["xb0"], yb0=r["yb0"], xb1=r["xb1"], yb1=ym, flow="y"), dict(xb0=r["xb0"], yb0=ym, xb1=r["xb1"] + h, yb1=ym + wd, flow="x"),
               dict(xb0=r["xb0"] + h, yb0=ym, xb1=r["xb1"] + h, yb1=ym + 2 * wd, flow="y"), dict(xb0=r["xb0"], yb0=ym + wd, xb1=r["xb1"] + h, yb1=ym + 2 * wd, flow="x"),
               dict(xb0=r["xb0"], yb0=ym + 2 * wd, xb1=r["xb1"], yb1=r["yb1"], flow="y")]
    c["rects"][k:k + 1] = new


def outline_copy(L, name, change):
    d = json.load(open(os.path.join(fp.ROOT, L["outline_file"])))
    change(d)
    pth = os.path.join(fp.ROOT, "out", "tmp", "r14", "outline_seed_%s.json" % name)
    os.makedirs(os.path.dirname(pth), exist_ok=True)
    json.dump(d, open(pth, "w"))
    L["outline_file"] = os.path.relpath(pth, fp.ROOT)


def faults14(L, base):
    import re
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    F = []

    def f(check, words, what, fn):
        F.append((check, words, what, fn, None))
    W, H = L["board"]["w"], L["board"]["h"]
    # ---- stretch (gap a)
    sl = next((p for p in P.values() if p.pl["module"].startswith("conn_starlink")), None)
    side = {(0, -1): "S", (-1, 0): "XMIN", (1, 0): "XMAX", (0, 1): "N"}
    if sl is not None and sl.face:
        sd = side[sl.out]
        horiz = sd in ("S", "N")
        lo, hi = (sl.box[0], sl.box[2]) if horiz else (sl.box[1], sl.box[3])

        def noplug(d):
            O = fp.outline.load(L)
            new = []
            for e in d["plug_edges"]:
                at = O.ev(e["at"])
                fr, to = O.ev(e["from"]), O.ev(e["to"])
                if e["side"] == sd and fr < lo < to:
                    new += [dict(e, id=e["id"] + " (a)", to=lo - 2.0), dict(id="seed: no plug", side=sd, at=at, **{"from": lo - 2.0, "to": hi + 2.0}, room=0.0, allow=[]),
                            dict(e, id=e["id"] + " (b)", **{"from": hi + 2.0})]
                else:
                    new.append(e)
            d["plug_edges"] = new
        f("stretch", "outside its stretch", "STRETCH: the Starlink header's edge given a no-plug stretch (room 0, nothing allowed, like the U's 'Pi sockets: no plug') where the header stands (outline copy)",
          lambda L: outline_copy(L, "noplug", noplug))
    pv = P.get("conn_pv")
    if pv is not None and pv.face:
        f("stretch", "lies on no plug-capable edge", "STRETCH: PV header moved 3 mm in, square to its edge (its mating face 3 mm short of the set-back connectors.md states)",
          lambda L: mod(L, "conn_pv").update(xb=round(mod(L, "conn_pv")["xb"] - 3.0 * pv.out[0], 3), yb=round(mod(L, "conn_pv")["yb"] - 3.0 * pv.out[1], 3)))
        fx, fy = pv.face
        nb = [fx - 2.0, fy + 5.0, fx + 2.0, fy + 9.0] if pv.out == (0, 1) else ([fx - 2.0, fy - 9.0, fx + 2.0, fy - 5.0] if pv.out == (0, -1) else ([fx + 5.0, fy - 2.0, fx + 9.0, fy + 2.0] if pv.out == (1, 0) else [fx - 9.0, fy - 2.0, fx - 5.0, fy + 2.0]))
        f("stretch", "runs into the neighbour", "STRETCH: a raised neighbour (4 x 4 mm, 5 mm high) put 5 mm in front of the PV header's face, inside its plug room (outline copy)",
          lambda L: outline_copy(L, "neighbour", lambda d: d.setdefault("neighbours", []).append(dict(id="seed block", rect=nb, h=5.0, note="seeded"))))
    # ---- leads (gap c)
    if "button" in P:
        f("leads", "J1701", "LEADS: button header moved 45 mm along the edge it stands on (inside the board; the nearest-edge rule passed this; limit 40)",
          lambda L: mod(L, "button").update(xb=round(mod(L, "button")["xb"] + 45.0, 2)))
        f("leads", "declares no arrival point", "LEADS: the outline's declared arrival point of the button lead removed (the test must fail, not pass vacuously)",
          lambda L: outline_copy(L, "nolead", lambda d: d.get("lead_points", {}).pop("J1701", None)))
    # ---- flow (gap d and the seeds built wrong)
    ids = {c["id"] for c in L["corridors"]}
    m5 = re.search(r"\+5V_PI ([\d.]+) mohm out", base.get("flow", ("", ""))[1])
    cs5 = [cor(L, c) for c in ("5V_PI", "5V_PI_B") if c in ids]
    if m5 and cs5:
        import pack_checks6 as c6
        rs = [c6.cres(c) for c in cs5]
        par = 1.0 / sum(1.0 / r for r in rs)
        modc = float(m5.group(1)) - par
        fac = par / (c5.PI_RAIL_MOHM * 1.05 - modc)

        def nar5(L):
            for c in cs5:
                for r in cor(L, c["id"])["rects"]:
                    if r["flow"] == "x":
                        m, w = (r["yb0"] + r["yb1"]) / 2, (r["yb1"] - r["yb0"]) * fac
                        r.update(yb0=m - w / 2, yb1=m + w / 2)
                    else:
                        m, w = (r["xb0"] + r["xb1"]) / 2, (r["xb1"] - r["xb0"]) * fac
                        r.update(xb0=m - w / 2, xb1=m + w / 2)
        f("flow", "+5V_PI copper is", "FLOW: BOTH copies of the doubled +5V_PI bus narrowed to %.0f %% of their width (drawn copper %.2f mohm, 5 %% past the 2.0 mohm limit)" % (100 * fac, c5.PI_RAIL_MOHM * 1.05), nar5)
        f("flow", "not joined at", "FLOW: the bottom copy of +5V_PI cut 4 mm short of the header (its end no longer joined to the top copy): it may not count in parallel",
          lambda L: cor(L, "5V_PI_B")["rects"].__setitem__(-1, dict(cor(L, "5V_PI_B")["rects"][-1], **({"xb1": cor(L, "5V_PI_B")["rects"][-1]["xb1"] - 4.0, "xb0": cor(L, "5V_PI_B")["rects"][-1]["xb0"] - 4.0} if cor(L, "5V_PI_B")["rects"][-1]["flow"] == "x" else {"yb1": cor(L, "5V_PI_B")["rects"][-1]["yb1"] - 4.0, "yb0": cor(L, "5V_PI_B")["rects"][-1]["yb0"] - 4.0}))))
    if "BAT_BANK_P1" in ids:
        f("flow", "dock R': drawn bus copper drops", "FLOW: bank feed of port 1 made about 90 mm longer by a detour (both ends kept; the chains to dock R then drop more than their budget)", lambda L: detour(L, "BAT_BANK_P1", 90.0))
    if "VLOAD_PI" in ids:
        f("flow", "to the Pi': drawn bus copper loses", "FLOW: load bus to the Pi regulator made about 150 mm longer by a detour (both ends kept; loss over the chain's budget)", lambda L: detour(L, "VLOAD_PI", 150.0))
    mb = re.search(r"A1 ([\d.]+) mohm, A2 ([\d.]+) mohm", base.get("balance", ("", ""))[1])
    if mb and "BANK_A2" in ids:
        import pack_checks6 as c6
        near = min(float(mb.group(1)), float(mb.group(2)))
        lo_, hi_ = c6.PACK_PATH
        far_need = (c6.SHARE_MAX * (hi_ + lo_ + near) - hi_) / (1 - c6.SHARE_MAX) + 2.0
        cb = cor(L, "BANK_A2")
        wmin = min((r["yb1"] - r["yb0"]) if r["flow"] == "x" else (r["xb1"] - r["xb0"]) for r in cb["rects"])
        ext = max(0.0, far_need - float(mb.group(2))) * wmin / c6.sq_res(1.0, 1.0)
        f("balance", "worst A-pack share", "BALANCE: BANK_A2 made about %.0f mm longer by a detour (both ends kept; A2 copper then about %.1f mohm, enough by the two_pack_a.md model to pass 64 %%)" % (ext, far_need), lambda L: detour(L, "BANK_A2", ext))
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
                      ("round 13 (this file)", lambda: [(c, w, t, fn, undo, True) for c, w, t, fn, undo in faults(L0)]),
                      ("round 14 (this file: the four gaps, and the seeds of earlier rounds that were built wrong)", lambda: [(c, w, t, fn, undo, True) for c, w, t, fn, undo in faults14(L0, base)])):
        try:
            lists.append((title, mk()))
        except Exception as ex:
            print("-- %s: the list could not be built on this layout (%s: %s)" % (title, type(ex).__name__, ex))
    for title, fl in lists:
        print("-- %s" % title)
        for check, words, what, fn, undo, need in fl:
            if replaced(what):
                print("%-12s %-14s %s -> %s" % (check, "REPLACED", what, replaced(what)))
                continue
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
