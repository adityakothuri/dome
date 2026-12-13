"""d102_power_paths.py DUMP_DIR [--net NAME] [--floor 0.8]  (.venv/bin/python; needs shapely)
Honest replacement for scripts/d099_power_paths.py (audit 12 Dec 2026, finding M4: d099 kept each eroded pour as ONE
item, so a neck that split a pour still counted as joined, and it never looked at IC power pins or fitted links).

DUMP_DIR is written by: kipython scripts/d102_dump_board.py BOARD DUMP_DIR  (stored fills, unfractured).
For every Power / PV class net except GND: take the net's copper per layer (fills, tracks, pads, vias), open it by
width w (erode w/2, dilate w/2: everything narrower than w disappears, the pieces that remain stay SEPARATE), join the
pieces across layers only where a via or through-hole pad centre lies inside opened copper on both layers, and ask
whether all current-carrying pads sit in one group. The BOTTLENECK of a net is the largest w (0.05 mm steps) at which
they still do. A net passes when bottleneck >= floor (0.8 mm; 0.3 mm for the nets trace_widths.md sizes at 0.3 mm).
Current-carrying pads: Q / F / J / L / D / NT parts, milliohm resistors, fitted (not DNP) JP links, and the IC power
pins listed in IC_PINS. Exit code 1 if any net is under its floor and not in ACCEPTED."""
import sys, os, json, math, collections
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
D = sys.argv[1]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
FLOOR = float(arg("--floor", "0.8")); ONLY = arg("--net", None)
NETW = {n: 0.3 for n in ("AM_VBUS", "CHG_VIN_DAMP", "CHG_REGN", "CHG_DRV_SUP", "CHG_VACP", "PI_3V3", "PWRBTN_A", "PWRBTN_B")}
IC_PINS = {("U1001", "8"), ("U1001", "6"), ("U1201", "*")}
# Bottlenecks accepted by the owner's standing instruction (state/DECISIONS.md D-102 e): value = accepted minimum (mm)
ACCEPTED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "d102_accepted_necks.json"))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "d102_accepted_necks.json")) else {}
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
fps = json.load(open(D + "/footprints.json")); t = json.load(open(D + "/tracks.json")); segs, vias = t["segments"], t["vias"]
zf = json.load(open(D + "/zone_fills.json")); meta = json.load(open(D + "/board_meta.json")); ncl = meta["netclass"]
def arc_pts(s, n=16):
    (x1, y1), (x2, y2), (x3, y3) = s["start"], s["mid"], s["end"]
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-9: return [s["start"], s["end"]]
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy); a1 = math.atan2(y1 - uy, x1 - ux); a2 = math.atan2(y2 - uy, x2 - ux); a3 = math.atan2(y3 - uy, x3 - ux)
    nm = lambda a: a % (2 * math.pi); ccw = nm(a2 - a1) < nm(a3 - a1); sw = nm(a3 - a1) if ccw else -nm(a1 - a3)
    return [[ux + r * math.cos(a1 + sw * i / n), uy + r * math.sin(a1 + sw * i / n)] for i in range(n + 1)]
def seg_geom(s):
    p = arc_pts(s) if s["kind"] == "arc" else [s["start"], s["end"]]
    return Point(p[0]).buffer(s["width"] / 2) if p[0] == p[-1] else LineString(p).buffer(s["width"] / 2)
def pad_geom(p):
    if p.get("poly") and len(p["poly"]) >= 3:
        g = Polygon(p["poly"]); return g if g.is_valid else g.buffer(0)
    x0, y0, x1, y1 = p["bbox"]; return Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def via_layers(v):
    a, b = LAYERS.index(v["top"]), LAYERS.index(v["bottom"]); return LAYERS[min(a, b):max(a, b) + 1]
def powerpad(f, p):
    r = f["ref"]; v = f["value"].lower()
    if r.startswith("TP"): return False
    if r.startswith("JP"): return not f["dnp"]
    if (r, p["num"]) in IC_PINS or (r, "*") in IC_PINS: return True
    if r[:1] in "QFJLD" or r.startswith("NT"): return True
    return r.startswith("R") and ("mohm" in v or "m ohm" in v)
def copper(net):
    cu = collections.defaultdict(list)
    for z in zf:
        if z["net"] == net:
            for q in z["polys"]:
                if len(q["outline"]) >= 3:
                    g = Polygon(q["outline"], [h for h in q["holes"] if len(h) >= 3]); cu[z["layer"]].append(g if g.is_valid else g.buffer(0))
    for s in segs:
        if s["net"] == net: cu[s["layer"]].append(seg_geom(s))
    for v in vias:
        if v["net"] == net:
            for L in via_layers(v): cu[L].append(Point(v["pos"]).buffer(v["dia"] / 2))
    for f in fps:
        for p in f["pads"]:
            if p["net"] == net:
                for L in p["cu_layers"]: cu[L].append(pad_geom(p))
    return {L: unary_union(g) for L, g in cu.items()}
def groups(net, cu, w):
    pieces = []
    for L, g in cu.items():
        o = g.buffer(-(w - 0.02) / 2).buffer((w - 0.02) / 2) if w > 0 else g
        for part in (o.geoms if hasattr(o, "geoms") else [o]):
            if not part.is_empty: pieces.append((L, part))
    par = list(range(len(pieces)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    def join(pt):
        idx = [i for i, (L, g) in enumerate(pieces) if g.buffer(0.02).contains(pt)]
        for i in idx[1:]: par[find(i)] = find(idx[0])
    for v in vias:
        if v["net"] == net: join(Point(v["pos"]))
    for f in fps:
        for p in f["pads"]:
            if p["net"] == net and len(p["cu_layers"]) > 1: join(Point(p["pos"]))
    res = collections.defaultdict(set)
    for f in fps:
        for p in f["pads"]:
            if p["net"] != net or not p["cu_layers"] or not powerpad(f, p): continue
            pg = pad_geom(p); hit = [i for i, (L, g) in enumerate(pieces) if L in p["cu_layers"] and g.intersects(pg)]
            res[find(hit[0]) if hit else ("lone", f["ref"], p["num"])].add(f["ref"])
    return [sorted(v) for v in res.values()]
bad = 0; rows = []
for net in sorted(ncl):
    short = net.split("/")[-1]
    if not ({"Power", "PV"} & set(ncl[net].split(","))) or short == "GND": continue   # a net can sit in two classes ("PV,Power")
    if ONLY and short != ONLY: continue
    cu = copper(net); g0 = groups(net, cu, 0)
    npads = sum(len(x) for x in g0)
    if npads < 2: continue
    floor = min(FLOOR, NETW.get(short, FLOOR)); bn = 0.0; w = 0.1; last = None
    if len(g0) > 1: bn = -1
    else:
        while w <= 3.0001:
            gs = groups(net, cu, w)
            if len(gs) > 1: last = gs; break
            bn = w; w = round(w + 0.05, 2)
    acc = ACCEPTED.get(short)
    ok = bn >= floor or (acc is not None and bn >= acc - 1e-6)
    if not ok: bad += 1
    rows.append((short, ncl[net], bn, floor, "PASS" if bn >= floor else ("ACCEPTED >= %.2f (D-102 e)" % acc if ok else "FAIL"), last))
print("net | class | bottleneck mm (largest opening width with all current-carrying pads in one group) | floor | verdict | first split")
for r in rows:
    print("%-16s %-5s %5s  floor %.2f  %s%s" % (r[0], r[1], (">=3.00" if r[2] >= 3.0 else "%.2f" % r[2]), r[3], r[4], "" if r[5] is None or r[4] == "PASS" else "  | splits into: " + " / ".join(",".join(g[:6]) for g in r[5])))
print("nets checked: %d, under floor: %d, of which accepted: %d, FAIL: %d" % (len(rows), sum(1 for r in rows if r[2] < r[3]), sum(1 for r in rows if r[4].startswith("ACC")), bad))
sys.exit(1 if bad else 0)
