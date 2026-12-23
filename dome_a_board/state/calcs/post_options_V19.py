#!/usr/bin/env python3
"""Post refinement for floorplan V19 (owner, 5 Dec 2026: "it looks good. only concern is just screw posts and stuff (refine those)").
Read-only on the layout. Writes state/calcs/post_options_V19.md (+ board_flex_v19_<tag>.in.json / .json per candidate set).

  .venv/bin/python state/calcs/post_options_V19.py screen      -> candidate places (printed) + flex inputs per candidate set
  kipython state/calcs/board_flex_v19.py solve <tag>           (per set; numpy lives in KiCad's python)
  .venv/bin/python state/calcs/post_options_V19.py report      -> state/calcs/post_options_V19.md

Every set keeps the six corner posts S14..S19 (owner: corners, symmetric) and varies only the middle: a mirror pair (x, y) / (174 - x, y),
or posts ON the mirror axis Xb 87 (a top-edge post and / or a centre post), never more than 8 posts.

Criteria per post (each a pass / fail with the figure):
  keep-out    7 mm circle (r 3.5) free of every part courtyard (top and bottom), every pad, outer-layer corridor and via field; the circle + 0.5 mm
              inside the outline; 5.6 mm from rests (as post_heat_V10.free_post), 6.5 mm from fiducials (3 mm fiducial keep-out + 3.5),
              6.5 mm from lid steps / pedestals (checker `lid blocks`: 3 mm from screw posts), 3.5 + 2.5 mm from panel tab centres.
  PV pads     screw head edge (r 3.25, pack_checks5.SCREW_HEAD_R) 3.0 mm or more from every PV-voltage pad (intent v > 30 V).
  cables      plan distance post axis -> centre line of every cable path in state/calcs/cable_clash_V10.py (Ethernet as modelled in kitV, the
              proposed Ethernet re-route, PV red / black leads) 6.1 mm or more (post r 3.5 + Ethernet r 2.6). The PV leads run ABOVE the board
              (h 4.4..7.3) and the posts below it, so the PV figure is reported, not judged.
  tunnel      the post column (r 3.5) does not straddle a wall of the enclosure's Starlink plug tunnel (dome_cad/v2/scripts/prelim_vert.py:45
              TUNNEL x 27, WALL 2.6 derived from post_heat's "S13 4.1 mm clear": walls Xb 58.4..60.4 and 113.6..115.6 for Yb 12..64.5, derived,
              NOT a CAD number): a post either stands on the floor or wholly on the tunnel roof.
  heat        board temperature at the post, the post_heat_V10.py method unchanged (higher of the spreading model A and the fin excess B over
              the board mean), at 45 C and 70 C box air; ASA HDT at 1.8 MPa 92 C (Bambu ASA TDS V2.0).
  flex        state/calcs/board_flex_v19.py plate model unchanged (lid nominal / worst / 85 N, every connector push and pull 20 N, U101 strain,
              worst MLCC strain), all six rests kept.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, HERE)
LAY = os.path.join(ROOT, "state", "placement", "layout_V19_D89.75.json")
CORNERS = [("S14", -11.5, 77.25), ("S15", 185.5, 77.25), ("S16", -11.5, -55.5), ("S17", 185.5, -55.5), ("S18", 15.5, -55.5), ("S19", 158.5, -55.5)]
AXIS = 87.0
ETH = [(32, -7.5), (32, -4), (38, 4.5), (54, 28.5), (62, 28.5)]          # cable_clash_V10.py ETH (plan)
ETH_FIX = [(32, -7.5), (32, -4), (38, 4.5), (38, 28.5), (62, 28.5)]      # cable_clash_V10.py ETH_FIX (plan)
PV_RED = [(-12.7, 56.9), (-9.5, 46.5), (-8.0, 27.0), (-8.0, 23.9)]
PV_BLK = [(-12.7, 31.9), (-2.0, 28.5), (-2.0, 23.9)]
CAB_MIN = 6.1
TUN_WALLS = [(58.4, 60.4), (113.6, 115.6)]
TUN_Y = (12.0, 64.5)
DNP = set()
for _f in __import__("glob").glob(os.path.join(ROOT, "state", "intent", "*.yaml")):
    for _ln in open(_f):
        _m = __import__("re").match(r"\s+([A-Z]+[0-9]+):\s*\{.*dnp:\s*true", _ln)
        if _m:
            DNP.add(_m.group(1))
OUT_MD = os.path.join(HERE, "post_options_V19.md")
SETS_FILE = os.path.join(HERE, "post_options_V19_sets.json")


def seg_d(p, a, b):
    ax, ay = a
    bx, by = b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2))
    return math.hypot(p[0] - ax - t * (bx - ax), p[1] - ay - t * (by - ay))


def pl_d(p, pl):
    return min(seg_d(p, a, b) for a, b in zip(pl, pl[1:]))


def pt_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0.0, x - r[2]), max(r[1] - y, 0.0, y - r[3]))


class Ctx:
    def __init__(self):
        import floorplan_pack as fp
        import pack_checks5 as c5
        import outline as ol
        import post_heat_V10 as PH
        self.c5, self.PH = c5, PH
        L = json.load(open(LAY))
        self.L = L
        M = fp.load_modules()
        P = [fp.Placed(d, M[d["module"]]) for d in L["modules"]]
        self.parts = {q["ref"]: (p, q) for p in P for q in p.parts}
        nv = fp.intent()["v"]
        self.pads = [(q["ref"], d) for p in P for q in p.parts for d in q["pads"]]
        self.pvpads = [(q, d) for q, d in self.pads if nv.get(d["net"], 0) > c5.HV_V]
        self.outer = [(c["id"], c5.rr(k)) for c in L["corridors"] if c.get("layer") in ("top", "bottom") for k in c["rects"]]
        self.fields = [(f["id"], c5.rr(f)) for f in L.get("via_fields", [])]
        self.O = ol.Outline(json.load(open(os.path.join(ROOT, L["outline_file"]))), D=L["board"]["h"])
        self.lid = [(s["name"][:30], (s["outer"]["xb0"], s["outer"]["yb0"], s["outer"]["xb1"], s["outer"]["yb1"])) for s in L["lid_steps"]]
        self.lid += [(p["ref"] + " pedestal", (p["xb0"], p["yb0"], p["xb1"], p["yb1"])) for p in L["pedestals"]]
        self.srcs = [(ref, PH.LOSS[ref][0], self.parts[ref][1]["body"]) for ref in PH.LOSS if ref in self.parts]
        self.K0T = {}
        grid = [(gx + 2.0, gy + 2.0) for gx in range(int(self.O.bbox[0]), int(self.O.bbox[2]), 4) for gy in range(int(self.O.bbox[1]), int(self.O.bbox[3]), 4)
                if any(r[0] <= gx + 2 <= r[2] and r[1] <= gy + 2 <= r[3] for r in self.O.rects)]
        self.MEANS = [sum(self.fin(gx, gy, st) for gx, gy in grid) / len(grid) for nm, st in PH.STATES]

    def k0c(self, x):
        k = round(x, 3)
        if k not in self.K0T:
            self.K0T[k] = self.PH.k0(max(k, 1e-3))
        return self.K0T[k]

    def fin(self, x, y, st):
        PH = self.PH
        return sum(w / (2 * math.pi * PH.KT) * self.k0c((pt_rect(x, y, self.parts[ref][1]["body"]) + PH.R_IN) / PH.LAM) for ref, w in st.items() if ref in self.parts)

    def temp45(self, x, y):
        PH = self.PH
        dA = sum(w * PH.SPREAD_W * math.log(PH.R_OUT / (pt_rect(x, y, b) + PH.R_IN)) / math.log(PH.R_OUT / PH.R_IN) for ref, w, b in self.srcs if pt_rect(x, y, b) + PH.R_IN < PH.R_OUT)
        dB = max(self.fin(x, y, st) - mu for (nm, st), mu in zip(PH.STATES, self.MEANS))
        return 60.0 + max(dA, dB, 0.0)

    def keepout(self, x, y):
        """list of violations of the post place rules (empty = free)"""
        v = []
        if not self.O.rect_inside((x - 3.5, y - 3.5, x + 3.5, y + 3.5), 0.5):
            v.append("outline")
        for ref, (p, q) in self.parts.items():
            if pt_rect(x, y, q["r"]) < 3.5:
                v.append("part " + ref)
        for ref, d in self.pads:
            if pt_rect(x, y, d["r"]) < 3.5:
                v.append("pad %s.%s" % (ref, d["n"]))
        for cid, r in self.outer:
            if pt_rect(x, y, r) < 3.5:
                v.append("copper " + cid)
        for fid, r in self.fields:
            if pt_rect(x, y, r) < 3.5:
                v.append("via field " + fid)
        for r in self.L["rests"]:
            if math.hypot(x - r["xb"], y - r["yb"]) < 5.6:
                v.append("rest " + r["id"])
        for f in self.L.get("fiducials", []):
            if math.hypot(x - f["xb"], y - f["yb"]) < 6.5:
                v.append("fiducial " + f["id"])
        for nm, r in self.lid:
            if pt_rect(x, y, r) < 6.5:
                v.append("lid " + nm)
        for t in self.L["panel"]["tabs"]:
            if math.hypot(x - t["xb"], y - t["yb"]) < 6.0:
                v.append("panel tab %.1f mm (info: breakaway tab outside the outline, checker `panel` PASS)" % math.hypot(x - t["xb"], y - t["yb"]))
        return sorted(set(v))

    def pv_head(self, x, y):
        return min((pt_rect(x, y, d["r"]) - self.c5.SCREW_HEAD_R, "%s.%s" % (q, d["n"])) for q, d in self.pvpads)

    def tunnel(self, x, y):
        if not (TUN_Y[0] - 3.5 < y < TUN_Y[1] + 3.5):
            return True
        return all(x + 3.5 <= a or x - 3.5 >= b for a, b in TUN_WALLS)

    def cables(self, x, y):
        return dict(eth=pl_d((x, y), ETH), eth_fix=pl_d((x, y), ETH_FIX), pv=min(pl_d((x, y), PV_RED), pl_d((x, y), PV_BLK)))

    def post_row(self, pid, x, y):
        t = self.temp45(x, y)
        c = self.cables(x, y)
        pv = self.pv_head(x, y)
        ko = self.keepout(x, y)
        return dict(id=pid, xb=x, yb=y, t45=round(t, 1), t70=round(t + 25.0, 1), keepout=ko, pv_head=round(pv[0], 1), pv_pad=pv[1],
                    eth=round(c["eth"], 1), eth_fix=round(c["eth_fix"], 1), pv_lead=round(c["pv"], 1), tunnel_ok=self.tunnel(x, y),
                    nearest_body=min((round(pt_rect(x, y, q["body"]), 1), r) for r, (p, q) in self.parts.items()))


def screen():
    X = Ctx()
    res = []
    for ix in range(0, 205):                 # x -14..88 (mirror pair) step 0.5
        x = -14.0 + ix * 0.5
        if x > AXIS:
            break
        for iy in range(0, 297):             # y -58..90 step 0.5
            y = -58.0 + iy * 0.5
            if any(math.hypot(x - cx, y - cy) < 25.0 for _, cx, cy in CORNERS):
                continue
            xm = 2 * AXIS - x
            if X.keepout(x, y) or X.keepout(xm, y):
                continue
            if min(X.pv_head(x, y)[0], X.pv_head(xm, y)[0]) < 3.0:
                continue
            if not (X.tunnel(x, y) and X.tunnel(xm, y)):
                continue
            ce = min(min(X.cables(x, y)["eth"], X.cables(x, y)["eth_fix"]), min(X.cables(xm, y)["eth"], X.cables(xm, y)["eth_fix"]))
            res.append((x, y, ce))
    print("free symmetric places (both of the pair pass keep-out, PV pads, tunnel): %d" % len(res))
    ok = [r for r in res if r[2] >= CAB_MIN]
    print("  of which %d keep 6.1 mm from both Ethernet paths" % len(ok))
    T = {}
    for x, y, ce in ok:
        T[(x, y)] = max(X.temp45(x, y), X.temp45(2 * AXIS - x, y))
    by_t = sorted(T.items(), key=lambda kv: kv[1])
    print("coolest Ethernet-clear symmetric pairs (45 C air):")
    for (x, y), t in by_t[:15]:
        print("  (%.1f, %.1f) / (%.1f, %.1f): %.1f C" % (x, y, 2 * AXIS - x, y, t))
    near = sorted(T.items(), key=lambda kv: math.hypot(kv[0][0] - 49.8, kv[0][1] - 21.0))
    print("nearest Ethernet-clear pairs to S20 / S13:")
    for (x, y), t in near[:10]:
        print("  (%.1f, %.1f) / (%.1f, %.1f): %.1f C, %.1f mm from (49.8, 21)" % (x, y, 2 * AXIS - x, y, t, math.hypot(x - 49.8, y - 21)))
    ax = [y for x, y, ce in res if abs(x - AXIS) < 1e-6]
    axT = sorted((X.temp45(AXIS, y), y) for y in ax)
    print("free places ON the axis Xb 87: %d; Yb ranges %s" % (len(ax), ranges(ax)))
    for t, y in axT[:8]:
        print("  (87, %.1f): %.1f C" % (y, t))
    json.dump(dict(pairs=[[x, y, T[(x, y)]] for (x, y), t in by_t], axis=[[y, t] for t, y in axT]), open(os.path.join(HERE, "post_options_V19_search.json"), "w"))


def ranges(v):
    v = sorted(v)
    out, s = [], None
    for i, y in enumerate(v):
        if s is None:
            s = y
        if i == len(v) - 1 or v[i + 1] - y > 0.51:
            out.append("%.1f..%.1f" % (s, y))
            s = None
    return ", ".join(out)


def make_sets(spec):
    """spec: {tag: [label, [[id, x, y], ...] middle posts]} -> flex inputs from the V19 export (posts replaced)"""
    base = json.load(open(os.path.join(HERE, "board_flex_v19_V19.in.json")))
    for tag, (label, mid) in spec.items():
        d = dict(base)
        d["posts"] = [[x, y, i] for i, x, y in CORNERS] + [[x, y, i] for i, x, y in mid]
        d["set_label"] = label
        json.dump(d, open(os.path.join(HERE, "board_flex_v19_%s.in.json" % tag), "w"), indent=1)
        print("wrote board_flex_v19_%s.in.json: %s" % (tag, label))
    json.dump(spec, open(SETS_FILE, "w"), indent=1)


def flex_summary(tag):
    f = os.path.join(HERE, "board_flex_v19_%s.json" % tag)
    if not os.path.exists(f):
        return None
    B = json.load(open(f))["base"]
    lid = {c["case"]: c for c in B if c["kind"] == "lid"}
    conn = [c for c in B if c["kind"] == "conn"]
    push = max(conn, key=lambda c: c["at_load_mm"] if c["dir"] == "push" else -1)
    pull = max(conn, key=lambda c: c["at_load_mm"] if c["dir"] == "pull" else -1)
    u = max(B, key=lambda c: c["u101_ue"])
    m = max(B, key=lambda c: c["mlcc_worst_ue"])
    lost = [c["case"] for c in B if c.get("contact") and not all(x[2] for x in c["contact"]) and "85 N" not in c["case"]]
    fit = max(((v, r, c["case"]) for c in B for r, v in c["mlcc_top5"] if r not in DNP), default=(0, "-", "-"))
    return dict(lid_worst=lid["lid worst (2 x modulus, 40 % squeeze)"]["max_mm"], lid85=lid["lid 85 N fixed"]["max_mm"], push=(push["at_load_mm"], push["case"]),
                pull=(pull["at_load_mm"], pull["case"]), u101=(u["u101_ue"], u["case"]), mlcc=(m["mlcc_worst_ue"], m["mlcc_worst"], m["case"]),
                c132_85=next((v for r, v in lid["lid 85 N fixed"]["mlcc_top5"] if r == "C132"), None), lost=lost, fitted=fit)


def report():
    X = Ctx()
    spec = json.load(open(SETS_FILE))
    out = ["# Post refinement, floorplan V19 (outline V10)", "",
           "Generated by `state/calcs/post_options_V19.py report`; do not edit by hand. Method, rules and sources: the script's docstring. Owner (Adi, 5 Dec 2026): \"it looks good. only concern is just screw posts and stuff (refine those)\". Rules: 6 to 8 screws, corners, symmetric about Xb 87 where space allows, no thin board parts.", "",
           "Every set keeps the six corner posts S14 (-11.5, 77.25), S15 (185.5, 77.25), S16 (-11.5, -55.5), S17 (185.5, -55.5), S18 (15.5, -55.5), S19 (158.5, -55.5) (all pass every post rule below: section 3) and the six rests; only the middle posts differ.", ""]
    search = os.path.join(HERE, "post_options_V19_search.txt")
    rows = []
    for tag, (label, mid) in spec.items():
        pr = [X.post_row(i, x, y) for i, x, y in mid]
        fs = flex_summary(tag)
        rows.append((tag, label, mid, pr, fs))
    out += ["## 1. Middle posts per set", "", "| set | middle posts | keep-out 7 mm | PV pad to head (mm, 3.0 asked) | Ethernet as modelled / re-route (mm, 6.1 asked) | tunnel wall | board at post 45 / 70 C air (C) | over ASA HDT 92 C at 70 C air |", "|---|---|---|---|---|---|---|---|"]
    for tag, label, mid, pr, fs in rows:
        for k, p in enumerate(pr):
            out.append("| %s | %s (%g, %g) | %s | %.1f (%s) | %.1f / %.1f%s | %s | %.1f / %.1f | %s |" % (
                tag if k == 0 else "", p["id"], p["xb"], p["yb"], "free" if not p["keepout"] else "BLOCKED: " + ", ".join(p["keepout"][:4]),
                p["pv_head"], p["pv_pad"], p["eth"], p["eth_fix"], "" if min(p["eth"], p["eth_fix"]) >= CAB_MIN else " CLASH", "ok" if p["tunnel_ok"] else "STRADDLES",
                p["t45"], p["t70"], "YES (+%.1f K)" % (p["t70"] - 92.0) if p["t70"] > 92.0 else "no (%.1f K under)" % (92.0 - p["t70"])))
    out += ["", "## 2. Flex per set (plate model of board_flex_v19.py, all six rests)", "",
            "| set | what | posts | lid worst (mm) | lid 85 N (mm) | C132 (DNP) at 85 N (ue) | worst push at plug (mm) | worst pull at plug (mm) | U101 worst (ue) | worst MLCC, any (ue) | worst FITTED MLCC (ue) | lid contact lost |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for tag, label, mid, pr, fs in rows:
        if not fs:
            out.append("| %s | %s | %d | not solved | | | | | | | |" % (tag, label, 6 + len(mid)))
            continue
        out.append("| %s | %s | %d | %.3f | %.3f | %s | %.3f (%s) | %.3f (%s) | %d (%s) | %d (%s, %s) | %d (%s, %s) | %s |" % (
            tag, label, 6 + len(mid), fs["lid_worst"], fs["lid85"], fs["c132_85"] if fs["c132_85"] is not None else "-", fs["push"][0], fs["push"][1].replace(" 20 N", ""),
            fs["pull"][0], fs["pull"][1].replace(" 20 N", ""), fs["u101"][0], fs["u101"][1], fs["mlcc"][0], fs["mlcc"][1], fs["mlcc"][2], fs["fitted"][0], fs["fitted"][1], fs["fitted"][2], ", ".join(fs["lost"]) or "none"))
    out += ["", "## 3. Corner posts (unchanged in every set)", "", "| post | keep-out 7 mm | PV pad to head (mm) | board at post 45 / 70 C air (C) |", "|---|---|---|---|"]
    for i, x, y in CORNERS:
        p = X.post_row(i, x, y)
        blk = [k for k in p["keepout"] if not k.startswith("panel tab")]
        info = [k for k in p["keepout"] if k.startswith("panel tab")]
        out.append("| %s (%g, %g) | %s | %.1f (%s) | %.1f / %.1f |" % (i, x, y, ("free" if not blk else "BLOCKED: " + ", ".join(blk)) + ("; " + "; ".join(info) if info else ""), p["pv_head"], p["pv_pad"], p["t45"], p["t70"]))
    out += ["", "## 4. Top edge and the mirror axis", "", "| place | keep-out 7 mm | PV pad to head (mm) | board 45 / 70 C air (C) |", "|---|---|---|---|"]
    for nm, x, y in (("V18's top-edge post S4", 80.8, 86.25), ("top edge on the axis", 87.0, 86.25), ("top edge, mirror of S4", 93.2, 86.25), ("centre on the axis", 87.0, 21.0)):
        p = X.post_row(nm, x, y)
        out.append("| %s (%g, %g) | %s | %.1f | %.1f / %.1f |" % (nm, x, y, "free" if not p["keepout"] else "BLOCKED: " + ", ".join(p["keepout"][:5]), p["pv_head"], p["t45"], p["t70"]))
    out += ["", "No place on the top edge or on the axis Xb 87 is free (section 5: zero free places on the axis). A top-edge post would need the lanes L_ntcP1_adc / L_switch_adc re-routed (a generator run) and, to stay at 8, would replace one of a mirror pair: not symmetric. DNP parts excluded from the FITTED column (state/intent/*.yaml `dnp: true`): %s." % ", ".join(sorted(DNP))]
    out += ["", "## Verdict", "",
            "Set A (the committed V19 posts) is the best set: of the only two free symmetric regions on the board (section 5), the side-edge pair (set B) is cooler but loses the mid-band support (worst push %.3f mm against the 0.5 mm limit, J1201 pull %.2f mm, worst fitted MLCC up), sits 1.6 mm (in plan) under the PV+ lead to its MC4 bulkhead, and set C (no middle posts) is worse still. Set A keeps every push at or under 0.29 mm. Its two open points are met on the enclosure side, not by moving the posts: S20 / S13 carry the clamp on brass (70 C air: 1.1 / 2.7 K over ASA HDT 1.8 MPa) and the Ethernet cable takes the re-route 7.5 mm from S20's axis. C132, the worst MLCC by the model, is DNP (not fitted); the worst fitted is C116 (no strain limit on file: owner decision owed)." % (
                next(f["push"][0] for t, l, m, pr, f in rows if t == "B" and f), next(f["pull"][0] for t, l, m, pr, f in rows if t == "B" and f))]
    if os.path.exists(search):
        out += ["", "## 5. Search of the free places (`post_options_V19.py screen`)", "", "```"] + open(search).read().rstrip().split("\n") + ["```"]
    open(OUT_MD, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    if sys.argv[1] == "screen":
        screen()
    elif sys.argv[1] == "sets":
        make_sets(json.loads(open(sys.argv[2]).read()))
    elif sys.argv[1] == "row":
        X = Ctx()
        for a in sys.argv[2:]:
            x, y = (float(v) for v in a.split(","))
            print(json.dumps(X.post_row("P", x, y)))
    else:
        report()
