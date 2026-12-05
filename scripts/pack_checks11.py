#!/usr/bin/env python3
"""Floorplan checker V11 (4 Dec 2026, round 32, V18): V10b (scripts/pack_checks10b.py, installed unchanged) with the changes the floorplan review
state/CRITIC/2026-12-04_floorplan_viability.md asks for. Logged under "Rule changes for Adi to review (4 Dec, round 32)" in overnight/STATE.md.

  .venv/bin/python scripts/floorplan_pack_v11.py state/placement/layout_V18_D89.75.json > out/V18_D89.75_check.txt

1. M7: the first line names the layout file checked and its sha256.
2. H3 (reviewer ruling, PENDING OWNER SIGNATURE): `pv spacing` uses the scoped D-054 rule of scripts/pv_rule18.py: 1.0 mm from a PV pad to a
   pad on a low-voltage signal net and to any connector or test pad; 0.6 mm (IPC-2221B Table 6-1 B2, 31 to 100 V) to a pad on a power-stage net
   (intent class power*, which includes GND, the charger's gate-drive / bootstrap nets and the VAC divider taps); U101's pins exempt (0.5 mm QFN
   pitch, same footprint). V10b applied 1.0 mm to every pair and could not pass at the BQ25756 (critic H3: 30 module-internal FAILs).
3. ADDED `delta rules` (H5): the proximity rules of NEW_PARTS_D061 / D068 / D073 and the pad-based hot-loop test, run on the board-frame pads
   (scripts/cluster_check_v11.py `rules`, the same code the module checker runs): R181 <= 2.0 mm from U101 pin 9; D205 <= 5.0 mm from Q201 on both
   pads; D206 <= 10 mm from D201 / D204; D110 / D111 / D112 <= 6.0 mm from their pins (critic asked 3.0; round 32b coordinator ruling pending owner signature), D111 / D112 symmetric; C156 to C159 <= 8.0 mm from the
   Q101 drain / Q102 source pads; hot-loop capacitors not crossed, first-row ceramics facing the FET pad of their own net.
4. ADDED `qfn post` (H4): U101's body 10 mm or more from the clamp edge (3.5 mm radius) of every screw post.
5. ADDED `lid mlcc` (M6): no multilayer ceramic capacitor body under a lid step (2.0 or 3.5 mm), so no gap pad presses on an MLCC.
6. ADDED `fiducials` (M8): three or more global fiducials on the top side, each with its 3 mm keep-out free of part bodies, pads and copper, inside
   the outline, not on one line (triangle area 10 % or more of the board's bounding-box area / 2).
8. MODEL CORRECTION (round 32c, coordinator): `flow` (and every chain walk that uses pack_checks5.corridor_path, the nets other than the V4 set)
   took the "best run" of up to three corridors of the net by the shortest total jump, and only tested the jumps at the two ENDS against the module
   boxes (CHAIN_GAP). A hole in the MIDDLE of a bus was jumped over: with 24 mm of VLOAD_PI_B removed (two pieces left) `flow` still PASSED and
   counted the loss of the copper that was left. Now two consecutive corridors of a run must touch (copper to copper JOIN_TOL = 1.0 mm or less, the
   junction tolerance of the generator); otherwise the run is refused and the chain reports the bus as not drawn. Seed S32 (hole in VLOAD_PI_B).
12. ADDED (round 36, coordinator) `part kinds`: each placed part whose netlist part number belongs to a known connector or package family must carry
    that family's footprint kind (J1201 JST B2PS-VH had the Mini-Fit size label). Seed S36.
9. ADDED (round 34, final audit H1) `pad nets`: every placed pad's net equals the netlist's net for that (reference, pin) (state/intent, the
   instance references as placed). The round-23 J1001 module carried four stale circuits and `coverage` / `parts` compare references only. Seed S34.
10. Round 34 (V18 review F7 / final audit): screw hole 3.4 mm and keep-out 7.0 mm (the enclosure's figures; were 3.2 / 6.5, ASSUMED).
11. Round 34 (V18 review F6 / final audit M3): `panel` also keeps every breakaway tab 1.5 mm or more from outer-layer copper (corridors) and via
    fields (JLCPCB mouse-bite guide).
7. ADDED `panel` (M8): a panel plan with rails of 5 mm or more and breakaway tabs, each tab with no part body and no connector within 2.5 mm
   (JLCPCB assembly terms) of it.
"""
import hashlib
import io
import json
import math
import os
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402
import pack_checks9 as c9  # noqa: E402
import pack_checks10b as c10b  # noqa: E402
import pv_rule18 as PR  # noqa: E402
import cluster_check_v11 as cv11  # noqa: E402
import placement_links as PLK  # noqa: E402

VERSION = "V11"
QFN_POST = 10.0
POST_R = 3.5
MLCC_KINDS = ("C0201", "C0402", "C0603", "C0805", "C1206", "C1210", "C1812", "C2220")
FID_MIN = 3
FID_KEEP = 3.0
RAIL_MIN = 5.0
TAB_CLEAR = 2.5
TAB_CU = 1.5


def check_pv_spacing(X):
    pads = [(p.side, q["ref"], d) for p, q, d in X.pads if d["net"]]
    pads.sort(key=lambda t: t[2]["r"][0])
    pv = PR.pv_nets()
    bad = []
    for i in range(len(pads)):
        sa, ra, da = pads[i]
        a = da["r"]
        for j in range(i + 1, len(pads)):
            sb, rb, db = pads[j]
            b = db["r"]
            if b[0] > a[2] + PR.CLR_SIG:
                break
            if ra == rb or (sa != sb and not (da["th"] or db["th"])):
                continue
            lim = PR.need(ra, da["net"], rb, db["net"])
            if lim is None:
                continue
            g = c5.gap(a, b)
            if g < lim - 1e-6:
                ha = da["net"] in pv
                bad.append("%s.%s (%s) is %.2f mm from %s.%s (%s), %.1f mm needed" % ((ra, da["n"], da["net"], g, rb, db["n"], db["net"], lim) if ha else (rb, db["n"], db["net"], g, ra, da["n"], da["net"], lim)))
    return ("pv spacing", sorted(set(bad)), "every PV pad keeps the scoped D-054 clearance (scripts/pv_rule18.py, critic H3 ruling PENDING OWNER SIGNATURE): 1.0 mm to signal nets, connectors and test pads, 0.6 mm (IPC-2221B B2) to power-stage nets; U101's pins and pads of one footprint exempt"), []


def _board_module(X):
    """The placed parts in the form scripts/cluster_check_v11.rules reads (board frame), with each part's turn from its module file plus the
    placement turn, and the hot loops of every placed module."""
    mods = {}
    parts = []
    loops = []
    for p in X.P.values():
        name = p.mod if isinstance(p.mod, str) else (p.mod.get("module") if isinstance(p.mod, dict) else None)
        if name and name not in mods:
            try:
                mods[name] = json.load(open(os.path.join(fp.ROOT, "state", "placement", "modules", name + ".json")))
                loops += mods[name].get("hot_loops") or []
            except (OSError, ValueError):
                mods[name] = {}
    rot_of = {}
    for name, m in mods.items():
        for pp in m.get("parts", []):
            rot_of.setdefault(pp["ref"], pp.get("rot", 0))
    for p, q in X.parts:
        pads = [dict(n=d["n"], net=d["net"], x=(d["r"][0] + d["r"][2]) / 2, y=(d["r"][1] + d["r"][3]) / 2, w=d["r"][2] - d["r"][0], h=d["r"][3] - d["r"][1]) for d in q["pads"]]
        parts.append(dict(ref=q["ref"], rot=rot_of.get(q.get("ref0", q["ref"]), 0), side=p.side, pads=pads, kind=q.get("kind", "")))
    return dict(parts=parts, hot_loops=loops, extra_checks={})


def check_delta_rules(X):
    f, info = cv11.rules(_board_module(X))
    return ("delta rules", f, "R181 %s; D205 / D206, D110 to D112 at their pins (D111 / D112 symmetric), C156 to C159 in the buck loop, hot loops pad-based and not crossed (critic H1, H2, H5, M1 to M3): %s" % (
        next((s for s in info if s.startswith("R181")), "-"), "; ".join(s for s in info if s.startswith("hot loop"))))


# 5 Dec 2026 (short audit 2026-12-05 M1): the netlist names the pins of discretes by letter (D / G / S, A / K, P / N); `pad nets` skipped those
# 267 pads, so a swapped FET or diode passed. Letter pins are mapped to pad numbers HERE, by footprint kind, from the datasheet pin tables (not from
# the module builder's map):
#   power FETs TDSON-8 / DFN5x6 (SO-8FL) / TDSON-8FL: pads 1-3 S, 4 G, 5 and up (and the tab) D (bsc070n10ls5.md section 2; ntmfs5c670nl.md
#     section 2 p.1 'pins 1-3 S, 4 G, 5 (tab) D');
#   SOT-23 FET (NX138BKVL): 1 G, 2 S, 3 D (nx138bk.md section 2, p.2); SOT-23 diode: 1 A, 3 K (bas21.md pin table; the short audit asks the
#     D203 / D402 / D432 makers' tables at capture);
#   TO-277A (FSV12100V): pads 1, 2 A, pad 3 (tab) K (fsv12100v.md);
#   two-pad diodes SMA / SMC / SOD-123 / SOD-123W / SOD-323: pad 1 K, pad 2 A (KiCad Diode_SMD convention, the pin 1 = cathode band; pmeg10010elr.md
#     Table 2 p.1 'pin 1 = cathode');
#   polarised capacitors (POLY / C7343): pad 1 +, pad 2 - (KiCad CP_ convention).
LETTER_PADS = [
    (("TDSON8", "DFN5x6"), {"S": {"1", "2", "3"}, "G": {"4"}, "D": "rest"}),
    (("SOT23",), {"G": {"1"}, "S": {"2"}, "D": {"3"}, "A": {"1"}, "K": {"3"}, "B": {"1"}, "E": {"2"}, "C": {"3"}}),
    (("TO277",), {"A": {"1", "2"}, "K": {"3"}}),
    (("SMA", "SMC", "SOD123", "SOD323"), {"K": {"1"}, "A": {"2"}}),
    (("POLY", "C7343", "CP"), {"P": {"1"}, "N": {"2"}}),
]


def letter_map(kind, letters):
    """{pad number: letter} for a placed part of this footprint kind whose netlist pins are the given letters, or None (kind unknown)."""
    for kinds, tab in LETTER_PADS:
        if str(kind).startswith(kinds) and set(letters) <= set(tab):
            return tab
    return None


def check_pad_nets(X):
    N = fp.intent()["nets"]
    letters = {}
    for (r, pin) in N:
        if not str(pin).isdigit():
            letters.setdefault(r, set()).add(pin)
    bad = []
    n = nl = 0
    for p, q, d in X.pads:
        ref, num = q["ref"], str(d["n"])
        key = (ref, num)
        want = None
        if key in N:
            want = N[key]
        elif ref in letters:
            tab = letter_map(q.get("kind", ""), letters[ref])
            if tab is None:
                bad.append("%s (kind %s) has letter pins %s with no pad map in pack_checks11.LETTER_PADS" % (ref, q.get("kind"), "/".join(sorted(letters[ref]))))
                continue
            hit = [L for L, nums in tab.items() if nums != "rest" and num in nums and L in letters[ref]]
            if not hit and num.isdigit() and any(v == "rest" for v in tab.values()):
                hit = [L for L, v in tab.items() if v == "rest" and L in letters[ref]]
            if not hit:
                continue
            want = N[(ref, hit[0])]
            nl += 1
        else:
            continue
        n += 1
        if (d["net"] or None) != want:
            bad.append("%s pin %s is on %s in module %s, the netlist has %s" % (ref, num, d["net"], p.mod if isinstance(p.mod, str) else p.id, want))
    return ("pad nets", sorted(set(bad)), "%d placed pads compared pin by pin with the netlist (state/intent), %d of them letter-named pins of discretes mapped by footprint kind (short audit M1): every net matches" % (n, nl))


KIND_RULES = [(r"B\d+PS-VH", "JSTVH"), (r"39-30-10\d\d|5569-|39-29-", "MINIFIT"), (r"43045-", "MICROFIT"), (r"SM\d+B-GHS|BM\d+B-GHS", "GH_")]


def check_part_kinds(X):
    import re
    import yaml
    parts = {}
    for f in sorted(os.listdir(os.path.join(fp.ROOT, "state", "intent"))):
        if f.endswith(".yaml") and not f.startswith("_"):
            d = yaml.safe_load(open(os.path.join(fp.ROOT, "state", "intent", f))) or {}
            for r, c in (d.get("components") or {}).items():
                if isinstance(c, dict):
                    parts[r] = str(c.get("part") or "")
    bad, n = [], 0
    for p, q in X.parts:
        pn = parts.get(q["ref"]) or parts.get(q.get("ref0", ""), "")
        for rx, fam in KIND_RULES:
            if re.search(rx, pn):
                n += 1
                if not str(q.get("kind", "")).startswith(fam):
                    bad.append("%s is '%s' in the netlist but carries footprint kind %s in module %s (%s family wanted)" % (q["ref"], pn, q.get("kind"), p.id, fam))
                break
    return ("part kinds", bad, "%d connector parts: footprint kind matches the netlist part family (JST VH, Mini-Fit, Micro-Fit, GH)" % n)


def check_part_links(X):
    """Round 37 (placement-reasonableness audit H5, mega prompt 19.2): every part's nearest same-net pad in its own module within its class limit
    (scripts/placement_links.py): decoupling 2.0 mm to its IC pin, SRP / SRN / ACP / ACN pin caps 3.0 mm, programming / strap / gate parts 6.0 mm, power
    gate-drive paths 15 mm in total, every other part max(5 mm, 3 x its module's median link). Nothing is waived; the list is the work left."""
    fails, info, rows = PLK.judge(PLK.from_ctx(X))
    n = len(rows)
    return ("part links", fails, "%d parts judged by class (decoupling 2.0, pin caps 3.0, programming / strap / gate 6.0, gate drive 15 total, others 5 mm or 3 x module median); %s" % (n, info[0]))


RAT_LOG = os.path.join(fp.ROOT, "state", "placement", "ratsnest_log.json")


def ratsnest_line(X, path):
    """Mega prompt 19.3: total ratsnest length and crossing count, logged after every placement step with the previous value (state/placement/
    ratsnest_log.json, one row per layout hash). Logged, not judged."""
    tot, cr, ne = PLK.ratsnest(PLK.from_ctx(X))
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    try:
        log = json.load(open(RAT_LOG))
    except (OSError, ValueError):
        log = []
    prev = next((r for r in reversed(log) if r["sha256"] != h), None)
    if not any(r["sha256"] == h for r in log):
        log.append(dict(layout=os.path.relpath(os.path.abspath(path), fp.ROOT), sha256=h, total_mm=tot, crossings=cr, edges=ne))
        try:
            json.dump(log, open(RAT_LOG, "w"), indent=1)
        except OSError:
            pass
    pv = (" (previous %s: %.0f mm, %d crossings)" % (prev["sha256"][:8], prev["total_mm"], prev["crossings"])) if prev else ""
    return "%-11s %-5s total %.0f mm over %d tree edges (minimum spanning tree per net, GND excluded), %d crossings between nets%s (mega prompt 19.3)" % ("ratsnest", "LOG", tot, ne, cr, pv)


def check_qfn_post(X):
    bad, near = [], []
    if "U101" not in X.byref:
        return ("qfn post", ["U101 is not placed"], "")
    b = X.byref["U101"][1]["body"]
    for s in X.screws:
        dx = max(b[0] - s["xb"], 0.0, s["xb"] - b[2])
        dy = max(b[1] - s["yb"], 0.0, s["yb"] - b[3])
        d = math.hypot(dx, dy) - POST_R
        near.append((d, s["id"]))
        if d < QFN_POST - 1e-6:
            bad.append("U101's body is %.1f mm from the clamp of post %s at (%.1f, %.1f), %.0f mm wanted (critic H4: sustained bending at the charger QFN)" % (d, s["id"], s["xb"], s["yb"], QFN_POST))
    d, sid = min(near)
    return ("qfn post", bad, "U101's body %.1f mm from the nearest post clamp (%s), %.0f mm or more wanted (critic H4)" % (d, sid, QFN_POST))


def check_lid_mlcc(X):
    bad = []
    n = 0
    for st in X.L.get("lid_steps", []):
        for nm in ("inner", "outer"):
            r = c5.rr(st[nm]) if isinstance(st[nm], dict) else tuple(st[nm])
            for p, q in X.parts:
                if p.side != "top" or not q["ref"].startswith("C") or not str(q.get("kind", "")).startswith(MLCC_KINDS):
                    continue
                n += 1
                if fp.ov(q["body"], r, 1e-4):
                    bad.append("%s (%s, %.2f mm) is under the %s step of '%s' (critic M6: no gap pad on an MLCC)" % (q["ref"], q["kind"], q["h"], "2.0 mm" if nm == "inner" else "3.5 mm", st["name"]))
    return ("lid mlcc", sorted(set(bad)), "%d lid step(s): no multilayer ceramic under any step (critic M6)" % len(X.L.get("lid_steps", [])))


def check_fiducials(X):
    F = X.L.get("fiducials") or []
    bad = []
    if len([f for f in F if f.get("side", "top") == "top"]) < FID_MIN:
        bad.append("%d global fiducials on the top side, %d wanted (critic M8, JLCPCB)" % (len(F), FID_MIN))
    obst = [q["body"] for p, q in X.parts if p.side == "top"] + [d["r"] for p, q, d in X.pads]
    obst += [c5.rr(k) for c in X.cor if c5.clayer(c) == "top" for k in c["rects"]]
    for f in F:
        x, y = f["xb"], f["yb"]
        r = f.get("keepout_mm", FID_KEEP)
        if not X.O.rect_inside((x - r, y - r, x + r, y + r), 0.0):
            bad.append("fiducial %s at (%.1f, %.1f): its %.1f mm keep-out leaves the outline" % (f["id"], x, y, r))
        for o in obst:
            dx = max(o[0] - x, 0.0, x - o[2])
            dy = max(o[1] - y, 0.0, y - o[3])
            if math.hypot(dx, dy) < r - 1e-6:
                bad.append("fiducial %s at (%.1f, %.1f): a body, pad or top copper is inside its %.1f mm keep-out" % (f["id"], x, y, r))
                break
    if len(F) >= 3:
        a, b, c = [(f["xb"], f["yb"]) for f in F[:3]]
        area = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        bx = X.O.bbox
        if area < 0.1 * (bx[2] - bx[0]) * (bx[3] - bx[1]) / 2:
            bad.append("the three fiducials are nearly on one line (triangle %.0f mm2)" % area)
    return ("fiducials", bad, "%d global fiducials (1 mm copper, 2 mm mask, 3 mm keep-out) on the top side, keep-outs clear, not on one line (critic M8)" % len(F))


def check_panel(X):
    P = X.L.get("panel")
    if not P:
        return ("panel", ["no panel plan (rails, tabs) in the layout (critic M8)"], "")
    bad = []
    if P.get("rails_mm", 0) < RAIL_MIN - 1e-6:
        bad.append("rails %.1f mm, JLCPCB asks %.0f mm or more" % (P.get("rails_mm", 0), RAIL_MIN))
    tabs = P.get("tabs") or []
    if len(tabs) < 4:
        bad.append("%d breakaway tabs, 4 or more wanted to hold a %0.f x %.0f mm board" % (len(tabs), X.O.bbox[2] - X.O.bbox[0], X.O.bbox[3] - X.O.bbox[1]))
    bodies = [(q["ref"], q["body"]) for p, q in X.parts]
    cu = [(c["id"], c5.rr(k)) for c in X.cor if c5.clayer(c) in ("top", "bottom") for k in c["rects"]] + [(f.get("id", "field"), c5.rr(f)) for f in X.fields]
    for t in tabs:
        w = t.get("width_mm", 5.0) / 2
        r = (t["xb"] - w, t["yb"] - w, t["xb"] + w, t["yb"] + w)
        for ref, b in bodies:
            if c5.gap(r, b) < TAB_CLEAR - 1e-6:
                bad.append("tab at (%.1f, %.1f) is %.1f mm from %s (%.1f mm wanted: mouse-bite break stress, JLCPCB 2.5 mm)" % (t["xb"], t["yb"], c5.gap(r, b), ref, TAB_CLEAR))
                break
        for cid, b in cu:
            if c5.gap(r, b) < TAB_CU - 1e-6:
                bad.append("tab at (%.1f, %.1f) is %.2f mm from copper %s (%.1f mm wanted: JLCPCB mouse-bite guide)" % (t["xb"], t["yb"], c5.gap(r, b), cid, TAB_CU))
                break
    return ("panel", bad, "panel plan: %.0f mm rails, %d breakaway tabs each %.1f mm or more from every part body and connector; bodies nearer the edge than 2.5 mm are carried by the frame (critic M8)" % (P.get("rails_mm", 0), len(tabs), TAB_CLEAR))


JOIN_TOL = 1.0
GAPS = []


def install_joined_runs():
    orig = c5.corridor_path

    def corridor_path_joined(X, net, a, b):
        r = orig(X, net, a, b)
        if r is None or len(r[2]) < 2:
            return r
        by = {c["id"]: c for c in X.cor}
        for i, j in zip(r[2], r[2][1:]):
            g = min(c5.gap(c5.rr(p), c5.rr(q)) for p in by[i]["rects"] for q in by[j]["rects"])
            if g > JOIN_TOL + 1e-6:
                GAPS.append((net, i, j, round(g, 2)))
                return None
        return r
    c5.corridor_path = corridor_path_joined


_DONE = {}


def _no_alias(dropped=None):
    """5 Dec 2026 (short audit 2026-12-05 L1): the D-022 alias SL_OUT -> SL_VIN is stale (JP1201 joins the two nets as a part: pad 1 SL_VIN, pad 2
    SL_OUT, B12_starlink.yaml); with it the checks read JP1201 as a short. Every pad keeps its netlist net now."""
    fp.NET_ALIAS = {}
    return fp.NET_ALIAS


def install():
    if _DONE:
        return
    fp.scope_alias = _no_alias
    fp.NET_ALIAS = {}
    install_joined_runs()
    import outline as _ol      # round 36: plug room of the JST VH (J1201): the VHR-2N housing 13.3 mm long (jst_vh.pdf p.2, N type) wholly ahead of
    _ol.PLUG_ROOM.setdefault("JSTVH", 13.3 + 12.7)      # the face (no insertion overlap counted: conservative) + the 12.7 mm wire allowance of the Mini-Fit row (connectors.md section 13)
    fp.SCREW_KEEP = 7.0      # round 34: the enclosure's 7 mm keep-out (was 6.5, ASSUMED)
    c5.HOLE_R = 1.7          # round 34: the enclosure's 3.4 mm hole (was 3.2, ASSUMED)
    c10b.check_pv_spacing = check_pv_spacing
    c10b.install()
    _DONE["x"] = 1
    v10b_check = fp.check

    def check(path, mods, show_ports=False):
        buf = io.StringIO()
        with redirect_stdout(buf):
            ok, row = v10b_check(path, mods, show_ports)
        X = c9._ST.get("X") or c5.LAST_CTX
        lines = buf.getvalue().splitlines()
        new = []
        for fn in (check_pad_nets, check_part_kinds, check_delta_rules, check_part_links, check_qfn_post, check_lid_mlcc, check_fiducials, check_panel):
            nm, bad, okm = fn(X)
            txt = ("; ".join(bad[:fp.MAXBAD]) + (" (+%d more)" % (len(bad) - fp.MAXBAD) if len(bad) > fp.MAXBAD else "")) if bad else okm
            new.append((nm, bad, "%-11s %-5s %s" % (nm, "PASS" if not bad else "FAIL", txt)))
        fails = list(row.get("fails", [])) + [nm for nm, bad, _ in new if bad]
        L = json.load(open(path))
        out = ["layout: %s  sha256 %s  (checker %s: scripts/pack_checks11.py)" % (os.path.relpath(os.path.abspath(path), fp.ROOT), hashlib.sha256(open(path, "rb").read()).hexdigest(), VERSION)]
        for ln in lines:
            if ln.startswith("checker V10b"):
                out.append("checker %s: V10b installed unchanged (its pv spacing on the scoped rule), then the V11 rows (scripts/pack_checks11.py docstring)" % VERSION)
            if ln.startswith("pv spacing "):
                out.append(ln)
                out += [t[2] for t in new]
                continue
            if ln.startswith("RESULT "):
                ln = "RESULT %s: %s" % (L.get("option", "?"), "PASS" if not fails else "FAIL (%s)" % ", ".join(fails))
            out.append(ln)
        if not any(ln.startswith("pv spacing ") for ln in lines):
            out += [t[2] for t in new]
        out.append(ratsnest_line(X, path))
        print("\n".join(out))
        return not fails, dict(row, ok=not fails, fails=fails)
    fp.check = check
