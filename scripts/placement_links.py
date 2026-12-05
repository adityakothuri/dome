#!/usr/bin/env python3
"""Placement connection-length metrics (5 Dec 2026, placement-reasonableness audit
state/CRITIC/2026-12-05_placement_reasonableness.md H5, mega prompt 19.2 / 19.3). One place for the floorplan checker (pack_checks11
`part links` and the `ratsnest` log line) and for the module checker.

Input: a list of parts, each dict(ref, module, pads=[dict(n, net, r=(x0, y0, x1, y1))]) in one frame (board or module).

1. Per-part LINK (the audit's method 1): for every pad of a part on every net except GND, the copper-edge gap to the nearest pad of ANOTHER part on
   the same net that stands in the SAME module (placement). A net with no other pad in the part's own module leaves the module through a lane or a
   corridor (checked by `corridors` / `shared nets`) and is not measured here. The part's worst link is the largest of its per-net minima.
2. Limits by part class (from the intent role text and the reference; FAIL when over):
     decoupling capacitor (role says bypass / decoupl / VCAP / charge pump / CAP pin): its non-GND pad to the IC pin it serves (the U* pad of that net
       nearest it) <= DECOUPLE_MM (mega prompt 19.2: 2 mm);
     pin capacitor of a sense / input pin pair (role names SRP / SRN / ACP / ACN): <= PINCAP_MM to its own pin (task 5 Dec: 3 mm);
     programming, strap, gate resistor or small-signal switch (role says gate, strap, program, OCT, I2t, ICHG, ILIM, FSW, CE, enable; or a 1 M gate
       resistor): worst link <= PROG_MM (6 mm);
     every other part: worst link <= max(OUTLIER_FLOOR_MM, OUTLIER_K x the median worst link of its module).
   Parts whose long link is inherent to the topology are listed in EXEMPT with the reason (printed, never silent).
3. RATSNEST (19.3): per net except GND a minimum spanning tree over the pads (pads of one part on one net cost 0), total length and the number of
   crossings between tree edges of different nets. Logged, not judged; the log keeps the previous value so a rise is visible.
"""
import glob
import math
import os
import re
import statistics

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECOUPLE_MM = 2.0
PINCAP_MM = 3.0
PROG_MM = 6.0
OUTLIER_FLOOR_MM = 5.0
OUTLIER_K = 3.0
SKIP_NETS = {"GND", None, ""}

# Inherent long links (the audit's own exclusions, 'known or inherent to the topology'), each with its reason. Nothing else is exempt.
EXEMPT = {
    "U502": "PAC1954 four Kelvin pairs to four distributed shunts (central placement accepted by the audit)",
}
DECOUPLE_RX = re.compile(r"bypass|decoupl|VCAP|charge[- ]pump|\bCAP\b|CAP \(pin|supply cap", re.I)
PINCAP_RX = re.compile(r"\b(SRP|SRN|ACP|ACN)\b")
PROG_RX = re.compile(r"gate resistor|gate pull|strap|programm|\bOCT\b|I2t|\bICHG\b|\bILIM\b|\bFSW\b|\bCE\b|\bDEN\b|enable|force-on|\bEN\b|switch pair|series FET|leg resistor|ICHG leg", re.I)

_ROLE = {}


def roles():
    if not _ROLE:
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
            d = yaml.safe_load(open(f)) or {}
            for r, c in (d.get("components") or {}).items():
                if isinstance(c, dict):
                    _ROLE[r] = str(c.get("role") or "")
    return _ROLE


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def part_class(ref):
    ro = roles().get(ref, "")
    if ref.startswith("C") and DECOUPLE_RX.search(ro):
        return "decoupling"
    if ref.startswith("C") and PINCAP_RX.search(ro) and "differential" not in ro.lower():
        return "pincap"
    if ref.startswith(("R", "Q", "JP", "D")) and PROG_RX.search(ro):
        return "prog"
    return "other"


def links(parts):
    """{ref: dict(module, worst, net, to, per={net: (gap, to)})}."""
    by_net = {}
    for p in parts:
        for d in p["pads"]:
            if d["net"] in SKIP_NETS:
                continue
            by_net.setdefault(d["net"], []).append((p["ref"], p["module"], d))
    out = {}
    for p in parts:
        per = {}
        for d in p["pads"]:
            n = d["net"]
            if n in SKIP_NETS:
                continue
            best = None
            for r2, m2, d2 in by_net[n]:
                if r2 == p["ref"] or m2 != p["module"]:
                    continue
                g = gap(d["r"], d2["r"])
                if best is None or g < best[0]:
                    best = (g, "%s.%s" % (r2, d2["n"]))
            if best is None:
                continue
            if n not in per or best[0] < per[n][0]:
                per[n] = best
        if per:
            n_w = max(per, key=lambda k: per[k][0])
            out[p["ref"]] = dict(module=p["module"], worst=per[n_w][0], net=n_w, to=per[n_w][1], per=per)
    return out


def decouple_gap(p, parts_by_ref):
    """For each non-GND pad of the capacitor, the gap to the nearest U* pad on that net (the IC pin it serves, any module); the WORST of those
    (a capacitor between two IC pins, e.g. an LM74800 CAP-to-VS capacitor, must be at both)."""
    worst = None
    for d in p["pads"]:
        if d["net"] in SKIP_NETS:
            continue
        best = None
        for q in parts_by_ref.values():
            if not q["ref"].startswith("U"):
                continue
            for d2 in q["pads"]:
                if d2["net"] == d["net"]:
                    g = gap(d["r"], d2["r"])
                    if best is None or g < best[0]:
                        best = (g, "%s.%s" % (q["ref"], d2["n"]), d["net"])
        if best and (worst is None or best[0] > worst[0]):
            worst = best
    return worst


def pincap_gap(p, parts_by_ref):
    ro = roles().get(p["ref"], "")
    names = set(PINCAP_RX.findall(ro))
    best = None
    for d in p["pads"]:
        if d["net"] in SKIP_NETS or not any(nm in d["net"] for nm in names):
            continue
        for q in parts_by_ref.values():
            if not q["ref"].startswith("U"):
                continue
            for d2 in q["pads"]:
                if d2["net"] == d["net"]:
                    g = gap(d["r"], d2["r"])
                    if best is None or g < best[0]:
                        best = (g, "%s.%s" % (q["ref"], d2["n"]), d["net"])
    return best


GATE_DRIVE_MM = 15.0
GATE_NET_RX = re.compile(r"HIDRV|LODRV")


def gate_drive(parts_by_ref):
    """[(res, total_mm, pin_part, fet)] for every gate resistor between a driver pin (net HIDRV* / LODRV*) and a FET gate: the driver-pin-to-
    resistor gap plus the resistor-to-gate gap (straight line, pad edge to pad edge)."""
    out = []
    for r, p in parts_by_ref.items():
        if not r.startswith("R"):
            continue
        dn = [d for d in p["pads"] if d["net"] and GATE_NET_RX.search(d["net"])]
        gn = [d for d in p["pads"] if d["net"] and not GATE_NET_RX.search(d["net"]) and d["net"] not in SKIP_NETS]
        if len(dn) != 1 or len(gn) != 1:
            continue
        a = min(((gap(dn[0]["r"], d2["r"]), q["ref"]) for q in parts_by_ref.values() if q["ref"].startswith("U") for d2 in q["pads"] if d2["net"] == dn[0]["net"]), default=None)
        b = min(((gap(gn[0]["r"], d2["r"]), q["ref"]) for q in parts_by_ref.values() if q["ref"].startswith("Q") for d2 in q["pads"] if d2["net"] == gn[0]["net"]), default=None)
        if a and b:
            out.append((r, a[0] + b[0], a[1], b[1], a[0], b[0]))
    return out


def judge(parts):
    """(fails, info_lines, rows). Each part is judged per net: the link's limit is the decoupling / pin-cap limit for those capacitors, PROG_MM when
    either end of the link is a programming / strap / gate part, the gate-drive total (GATE_DRIVE_MM) for the power-stage gate resistors, else the
    module outlier limit."""
    L = links(parts)
    by_ref = {p["ref"]: p for p in parts}
    med = {}
    for r, v in L.items():
        med.setdefault(v["module"], []).append(v["worst"])
    med = {m: statistics.median(v) for m, v in med.items()}
    cls = {p["ref"]: part_class(p["ref"]) for p in parts}
    gd = gate_drive(by_ref)
    gdr = {t[0] for t in gd}
    rows, fails = [], []
    for p in parts:
        r = p["ref"]
        c = cls[r]
        if c in ("decoupling", "pincap"):
            dg = decouple_gap(p, by_ref) if c == "decoupling" else pincap_gap(p, by_ref)
            if dg is not None:
                lim = DECOUPLE_MM if c == "decoupling" else PINCAP_MM
                rows.append((r, c, dg[0], lim, dg[1], dg[2], dg[0] <= lim + 1e-6))
                continue
            c = "other"
        if r not in L:
            continue
        v = L[r]
        worst = None
        for n, (g, to) in v["per"].items():
            tref = to.split(".")[0]
            if r in gdr or tref in gdr:
                continue      # judged as a whole gate-drive path below
            if cls.get(tref) in ("decoupling", "pincap") and r.startswith("U"):
                continue      # the capacitor's own row judges that link
            lim = PROG_MM if "prog" in (c, cls.get(tref)) else max(OUTLIER_FLOOR_MM, OUTLIER_K * med[v["module"]])
            key = (g - lim, g, lim, to, n)
            if worst is None or key > worst:
                worst = key
        if worst is None:
            continue
        rows.append((r, c, worst[1], worst[2], worst[3], worst[4], worst[0] <= 1e-6 or r in EXEMPT))
    for r, tot, u, q, a, b in gd:
        rows.append((r, "gatedrive", tot, GATE_DRIVE_MM, "%s pin %.1f + %s gate %.1f" % (u, a, q, b), "gate drive", tot <= GATE_DRIVE_MM + 1e-6))
    for r, c, val, lim, to, net, ok in rows:
        if not ok:
            fails.append("%s (%s) %.2f mm to %s on %s, limit %.1f" % (r, c, val, to, net, lim))
    fails.sort(key=lambda s: -float(re.search(r"\) ([\d.]+) mm", s).group(1)))
    info = ["exempt: " + "; ".join("%s (%s)" % kv for kv in EXEMPT.items())]
    return fails, info, rows


def worst15(parts, exclude=()):
    L = links(parts)
    items = sorted(((v["worst"], r, v["net"], v["to"], v["module"]) for r, v in L.items() if r not in exclude), reverse=True)
    return items[:15]


# ---- ratsnest (19.3)
def _mst(nodes):
    """nodes = [(part, x, y)]; Prim over complete graph, cost 0 between nodes of one part."""
    n = len(nodes)
    if n < 2:
        return []
    INF = 1e18
    dist = [INF] * n
    par = [-1] * n
    used = [False] * n
    dist[0] = 0.0
    edges = []
    for _ in range(n):
        u = min((i for i in range(n) if not used[i]), key=lambda i: dist[i])
        used[u] = True
        if par[u] >= 0 and nodes[u][0] != nodes[par[u]][0]:
            edges.append((nodes[par[u]][1:], nodes[u][1:]))
        for v in range(n):
            if used[v]:
                continue
            c = 0.0 if nodes[u][0] == nodes[v][0] else math.hypot(nodes[u][1] - nodes[v][1], nodes[u][2] - nodes[v][2])
            if c < dist[v]:
                dist[v], par[v] = c, u
    return edges


def _cross(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = o(c, d, a), o(c, d, b), o(a, b, c), o(a, b, d)
    return ((d1 > 1e-9 and d2 < -1e-9) or (d1 < -1e-9 and d2 > 1e-9)) and ((d3 > 1e-9 and d4 < -1e-9) or (d3 < -1e-9 and d4 > 1e-9))


def ratsnest(parts, sides=None):
    """(total_mm, crossings, n_edges): MST per net except GND; crossings between edges of different nets on the same side (sides: ref -> side)."""
    by_net = {}
    for p in parts:
        for d in p["pads"]:
            if d["net"] in SKIP_NETS:
                continue
            r = d["r"]
            by_net.setdefault(d["net"], []).append((p["ref"], (r[0] + r[2]) / 2, (r[1] + r[3]) / 2))
    E = []
    total = 0.0
    for n, nodes in by_net.items():
        for a, b in _mst(nodes):
            total += math.hypot(a[0] - b[0], a[1] - b[1])
            E.append((n, a, b, (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))))
    E.sort(key=lambda e: e[3][0])
    cr = 0
    for i in range(len(E)):
        ni, a, b, bi = E[i]
        for j in range(i + 1, len(E)):
            nj, c, d, bj = E[j]
            if bj[0] > bi[2]:
                break
            if ni == nj or bj[1] > bi[3] or bj[3] < bi[1]:
                continue
            if _cross(a, b, c, d):
                cr += 1
    return round(total, 1), cr, len(E)


def from_ctx(X):
    """Parts in this module's form from the floorplan checker's context (board frame)."""
    return [dict(ref=q["ref"], module=p.id, side=p.side, pads=[dict(n=str(d["n"]), net=d["net"], r=tuple(d["r"])) for d in q["pads"]]) for p, q in X.parts]


def from_dump(path):
    import json
    D = json.load(open(path))
    return [dict(ref=p["ref"], module=p["module"], side=p["side"], pads=[dict(n=d["n"], net=d["net"], r=tuple(d["r"])) for d in p["pads"]]) for p in D["parts"]]


if __name__ == "__main__":
    import sys
    P = from_dump(sys.argv[1])
    f, info, rows = judge(P)
    print("FAILS %d" % len(f))
    for s in f:
        print("  " + s)
    print("ratsnest", ratsnest(P))
    print("worst 15:")
    for w in worst15(P, exclude=tuple(sys.argv[2:])):
        print("  %-6s %6.2f %-14s to %-10s %s" % (w[1], w[0], w[2], w[3], w[4]))
