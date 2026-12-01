#!/usr/bin/env python3
"""Check the placement modules in state/placement/modules/*.json. Files only, no KiCad.

  .venv/bin/python scripts/cluster_check.py            # all modules
  .venv/bin/python scripts/cluster_check.py b01 b10    # only modules whose name starts with one of these

Third issue (30 Nov 2026, after CRITIC 2026-11-30_modules_and_layout_P section 5). Every geometric test below works on PAD
positions, which state/placement/modlib.py reads from the footprint files named in state/footprints.json (never typed in).

Per module:
  overlap     no two courtyards overlap
  mirror      the module carries no mirror flag (a part cannot be mirrored: CRITIC C1)
  pads        every part has pads from a footprint file (stand-ins and typed pads are counted and listed)
  decoupling  capacitor PAD to IC PIN pad on the net(s) they share, copper edge to copper edge, <= max_mm (mega prompt 19.2 / 19.3: 2 mm).
              (Centre to centre is printed with -v. It cannot be the limit: an 0402 whose courtyard touches the RP2350's courtyard is
              2.04 mm centre to centre, so no capacitor could pass at a QFN-80 without overlapping courtyards. MY reading.)
              Where two capacitors serve the same pin, the smaller value must be the nearer one (19.2)
  loops       each hot loop is traced through pad positions: consecutive parts must share a net (else it is not a loop);
              area = polygon through the copper centroid of each part's pads on the shared nets. Reported; the 1.2 x EVM rule cannot be judged
              (EVM areas NOT FOUND: bq25756evm.md section 7, lm5123evm.md 7.1)
  ports       a port that names a net must have a pad of that net within PORT_NEAR of the port point; and it lies on the box;
              a port set AT a pad inside the box (fourth round) needs a free lane to the box edge (ground: via field to the plane)
  keepouts    have area; a keep-out that says 'no part over X mm' holds no part taller than X
  gates       gate-drive path IC pin -> resistor -> gate pad: detour against the straight line <= max_detour_mm
  boots       bootstrap resistor between the IC pin and its capacitor (each hop <= max_mm)
  kelvin      the route declared for each Kelvin pair crosses no pad of another net and keeps min_mm from switch-node pads
  lid blocks  a rectangle of 6 x 6 mm or more holding the FET pair with nothing taller than 1.2 mm inside (enclosure side, 30 Nov)
  far         parts that must keep a distance from named nets (switch-node test pads from sense parts and the reverse)
Across modules:
  coverage    every intent component once (once per variant of a variant group, once per instance). Round 7: a reference that is in no intent
              file FAILS unless its module flags it PROVISIONAL (an instance with `provisional`, or the module's `provisional` list written by
              state/placement/modlib.py); provisional references are counted and printed on every run, never silently accepted
Limits that are MY figures (no repo file gives them) are named at the constants. Exit status 1 on any failure.
"""
import glob
import json
import math
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPS = 0.002
TALL = 9.0
TALL_LIST = 5.0      # mega prompt 1.4: list every part taller than 5 mm
PORT_NEAR = 3.0      # MY figure: a pad of the port's net this close to the port point
PAD_CLR = 0.2        # MY figure: copper clearance between a Kelvin route and a foreign pad (JLCPCB minimum is smaller)
LID_MIN = 6.0        # enclosure side, 30 Nov third round: a lid block is any rectangle of 6 x 6 mm or more, sized to its FET pair,
                     # 2.0 mm above the board with a 1.0 mm pad; nothing taller than 1.2 mm inside its rectangle. (thermal.md section 5 still
                     # assumes 15 x 20 mm blocks: its junction figures need a re-run with the sizes printed here.)


def rect(p):
    w, l = (p["courtyard_w"], p["courtyard_l"]) if p["rot"] % 180 == 0 else (p["courtyard_l"], p["courtyard_w"])
    return (p["x"] - w / 2, p["y"] - l / 2, p["x"] + w / 2, p["y"] + l / 2)


def body(p):
    w, l = (p["w"], p["l"]) if p["rot"] % 180 == 0 else (p["l"], p["w"])
    return (p["x"] - w / 2, p["y"] - l / 2, p["x"] + w / 2, p["y"] + l / 2)


def prect(q):
    return (q["x"] - q["w"] / 2, q["y"] - q["h"] / 2, q["x"] + q["w"] / 2, q["y"] + q["h"] / 2)


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def ovl(a, b, e=EPS):
    return min(a[2], b[2]) - max(a[0], b[0]) > e and min(a[3], b[3]) - max(a[1], b[1]) > e


def cc(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def shift_ref(ref, off):
    m = re.match(r"([A-Z]+)(\d+)$", ref)
    return "%s%d" % (m.group(1), int(m.group(2)) + off)


def farads(txt):
    m = re.search(r"([0-9.]+)\s*(p|n|u)F", str(txt))
    return float(m.group(1)) * {"p": 1e-12, "n": 1e-9, "u": 1e-6}[m.group(2)] if m else None


def loop_area(by, refs):
    """Polygon through the nearest pads on the nets shared by consecutive parts. Returns (area, None) or (None, why)."""
    pts = []
    n = len(refs)
    prev = None
    for i in range(n):
        a, b = by[refs[i]], by[refs[(i + 1) % n]]
        shared = [n_ for n_ in {q["net"] for q in a["pads"] if q["net"]} & {q["net"] for q in b["pads"] if q["net"]}]
        if not shared:
            return None, "%s and %s share no net" % (refs[i], refs[(i + 1) % n])
        # prefer the net that is not the one used on the previous hop (a two-pad part is entered on one pad and left on the other)
        net = sorted(shared, key=lambda n_: (n_ == prev, n_))[0]
        prev = net
        for part in (a, b):
            ps = [q for q in part["pads"] if q["net"] == net]
            wsum = sum(q["w"] * q["h"] for q in ps)
            pts.append((sum(q["x"] * q["w"] * q["h"] for q in ps) / wsum, sum(q["y"] * q["w"] * q["h"] for q in ps) / wsum))
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2, None


def seg_rects(route, width):
    out = []
    for a, b in zip(route, route[1:]):
        out.append((min(a[0], b[0]) - width / 2, min(a[1], b[1]) - width / 2, max(a[0], b[0]) + width / 2, max(a[1], b[1]) + width / 2))
    return out


def check_module(m, intent_val):
    name = m["module"]
    fails, info = [], []
    parts = m["parts"]
    by = {p["ref"]: p for p in parts}
    allpads = [(p["ref"], q) for p in parts for q in p.get("pads", [])]
    if len(by) != len(parts):
        fails.append("a reference is listed twice")
    if m.get("mirror") or any(p.get("mirror") for p in parts):
        fails.append("mirror: the module or one of its parts is mirrored; a part cannot be mirrored (CRITIC C1)")
    # overlaps
    rs = [(p["ref"], rect(p)) for p in parts]
    n_ov = 0
    for i in range(len(rs)):
        for j in range(i + 1, len(rs)):
            if ovl(rs[i][1], rs[j][1]):
                n_ov += 1
                if n_ov <= 12:
                    fails.append("courtyards overlap: %s / %s" % (rs[i][0], rs[j][0]))
    for p in parts:
        if p["rot"] not in (0, 90, 180, 270):
            fails.append("%s rot %s is not a 90 degree step" % (p["ref"], p["rot"]))
    # round 13: a power lane the module declares (keep-out "LANE ...": free copper, no parts) belongs to the box; the box must be exactly parts + lanes
    lz = [(k["x0"], k["y0"], k["x1"], k["y1"]) for k in m.get("keepouts", []) if k["what"].startswith("LANE ")]
    x0 = min([r[1][0] for r in rs] + [z[0] for z in lz])
    y0 = min([r[1][1] for r in rs] + [z[1] for z in lz])
    x1 = max([r[1][2] for r in rs] + [z[2] for z in lz])
    y1 = max([r[1][3] for r in rs] + [z[3] for z in lz])
    for k in m.get("keepouts", []):      # a declared lane holds no pad of another net and no part without a pad of its net (the layout checker tests the same on the board)
        if not k["what"].startswith("LANE "):
            continue
        kv = dict(t.split("=", 1) for t in k["what"].split("::")[0].split()[1:] if "=" in t)
        if kv.get("layer", "top") != "top":
            continue
        zr = (k["x0"], k["y0"], k["x1"], k["y1"])
        for p in parts:
            own = any(q["net"] == kv["net"] for q in p.get("pads", []))
            for q in p.get("pads", []):
                pr = (q["x"] - q["w"] / 2, q["y"] - q["h"] / 2, q["x"] + q["w"] / 2, q["y"] + q["h"] / 2)
                if q["net"] != kv["net"] and min(zr[2], pr[2]) - max(zr[0], pr[0]) > -0.15 + 1e-6 and min(zr[3], pr[3]) - max(zr[1], pr[1]) > -0.15 + 1e-6:
                    fails.append("lane '%s' (%s): pad %s.%s (%s) is in or within 0.15 mm of it" % (kv.get("name"), kv["net"], p["ref"], q["n"], q["net"]))
            pr = rect(p)
            if not own and ovl(zr, pr):
                fails.append("lane '%s' (%s): the courtyard of %s, a part with no pad on that net, reaches into it" % (kv.get("name"), kv["net"], p["ref"]))
    bb = m["bounding_box"]
    if abs((x1 - x0) - bb["w"]) > 0.02 or abs((y1 - y0) - bb["h"]) > 0.02 or abs(x0) > 0.02 or abs(y0) > 0.02:
        fails.append("bounding box in the file (%s x %s) does not match the parts (%.2f x %.2f from %.2f, %.2f)" % (bb["w"], bb["h"], x1 - x0, y1 - y0, x0, y0))
    # pads
    nopad = [p["ref"] for p in parts if not p.get("pads")]
    if nopad:
        fails.append("pads: %d part(s) have no pads from a footprint file: %s" % (len(nopad), " ".join(nopad[:12])))
    est = sorted({p["ref"] for p in parts if p.get("pad_flag") in ("EST", "STANDIN")})
    for a in range(len(allpads)):      # pads of different nets of different parts must not touch
        for b in range(a + 1, len(allpads)):
            (ra, pa), (rb, pb) = allpads[a], allpads[b]
            if ra != rb and pa["net"] != pb["net"] and ovl(prect(pa), prect(pb)):
                fails.append("pads: %s pad %s and %s pad %s overlap" % (ra, pa["n"], rb, pb["n"]))
    # decoupling, pad to pin
    worst, n_dec, bypin = 0.0, 0, {}
    for d in m.get("decoupling", []):
        n_dec += 1
        if d["cap"] not in by or d["ic"] not in by:
            fails.append("decoupling entry names a part that is not in the module: %s / %s" % (d["cap"], d["ic"]))
            continue
        c, ic = by[d["cap"]], by[d["ic"]]
        nums = []
        for a, sep, b in re.findall(r"(\d+)(?:\s*(-|/)\s*(\d+))?", str(d["pin"]).split(" ")[0]):
            nums += list(range(int(a), int(b) + 1)) if sep == "-" else [int(a)] + ([int(b)] if b else [])
        icp = [q for q in ic["pads"] if q["n"].isdigit() and int(q["n"]) in nums] if nums else []
        cnets = {q["net"] for q in c["pads"] if q["net"]}
        want = {q["net"] for q in icp if q["net"] in cnets}
        if not want:
            want = {q["net"] for q in ic["pads"] if q["net"] in cnets and q["net"] != "GND"} or {q["net"] for q in ic["pads"] if q["net"] in cnets}
            icp = [q for q in ic["pads"] if q["net"] in want]
        if not want:
            fails.append("decoupling: %s shares no net with %s (pin %s): cannot be its decoupling capacitor" % (d["cap"], d["ic"], d["pin"]))
            continue
        dist = dcc = 0.0
        for net in want:
            dn = min(gap(prect(a), prect(b)) for a in c["pads"] if a["net"] == net for b in icp if b["net"] == net)
            dist = max(dist, dn)
            dcc = max(dcc, min(cc(a, b) for a in c["pads"] if a["net"] == net for b in icp if b["net"] == net)) if net else dcc
        worst = max(worst, dist)
        info.append("decoupling %s to %s pin %s: copper to copper %.2f mm, pad centre to pad centre %.2f mm" % (d["cap"], d["ic"], d["pin"], dist, dcc))
        if dist > d["max_mm"] + EPS:
            fails.append("decoupling: %s pad is %.2f mm from the pad of %s pin %s, copper to copper (%.2f centre to centre; limit %.1f)" % (d["cap"], dist, d["ic"], d["pin"], dcc, d["max_mm"]))
        bypin.setdefault((d["ic"], str(d["pin"])), []).append((dist, farads(intent_val.get(d["cap"])), d["cap"]))
    for (ic, pin), lst in bypin.items():
        lst = [t for t in lst if t[1]]
        for a in lst:
            for b in lst:
                if a[1] < b[1] * 0.99 and a[0] > b[0] + 0.05:
                    fails.append("decoupling: at %s pin %s the smaller %s (%.2f mm) is further than the larger %s (%.2f mm): smallest value closest (19.2)" % (ic, pin, a[2], a[0], b[2], b[0]))
    # hot loops
    for lp in m.get("hot_loops", []):
        miss = [r for r in lp["parts"] if r not in by]
        if miss:
            fails.append("hot loop '%s' names %s, not in the module" % (lp["name"], miss))
            continue
        a, why = loop_area(by, lp["parts"])
        if a is None:
            fails.append("hot loop '%s' is not a loop: %s" % (lp["name"], why))
        else:
            info.append("loop '%s' [%s]: %.1f mm2 through the pads" % (lp["name"], " ".join(lp["parts"]), a))
            lp["_pad_area"] = a
    # ports
    netnames = {q["net"] for r, q in allpads if q["net"]}
    for p in m.get("ports", []):
        if not (-0.02 <= p["x"] <= bb["w"] + 0.02 and -0.02 <= p["y"] <= bb["h"] + 0.02):
            fails.append("port %s is outside the bounding box" % p["net"])
        want = p.get("nets") or ([t for t in re.findall(r"[+\w]+", p["net"]) if t in netnames][:1] if p.get("current_A") else [])   # signal bundles are not tested
        for net in want:
            ds = [gap((p["x"], p["y"], p["x"], p["y"]), prect(q)) for r, q in allpads if q["net"] == net]
            if not ds:
                fails.append("port '%s': the module has no pad on net %s" % (p["net"][:40], net))
            elif min(ds) > PORT_NEAR + EPS:
                fails.append("port '%s' is %.1f mm from the nearest pad of %s (limit %.1f, my figure)" % (p["net"][:40], min(ds), net, PORT_NEAR))
        # fourth round (added check): a port that stands AT a pad inside the box needs a free lane from the pad to the box edge
        # (ground excepted: it drops to the inner-1 plane through a via field at the pad). Any courtyard of a part with no pad on the net blocks it.
        if p.get("lane"):
            lr = tuple(p["lane"])
            net = want[0] if want else None
            for q in parts:
                if not any(d["net"] == net for d in q["pads"]):
                    if ovl(rect(q), lr):
                        fails.append("port '%s': its lane from the pad to the box edge is blocked by %s" % (p["net"][:40], q["ref"]))
                    continue
                for d in q["pads"]:   # a part ON the net may stand in the lane, but none of its pads on another net may
                    if d["net"] != net and ovl(prect(d), lr):
                        fails.append("port '%s': its lane crosses pad %s of %s (%s)" % (p["net"][:40], d["n"], q["ref"], d["net"]))
            info.append("port '%s' stands at the pad, %s" % (p["net"][:40], p.get("entry", "")))
        elif p.get("entry"):
            info.append("port '%s' stands at the pad, %s" % (p["net"][:40], p.get("entry", "")))
    # keep-outs
    for k in m.get("keepouts", []):
        if k["x1"] <= k["x0"] or k["y1"] <= k["y0"]:
            fails.append("keep-out '%s' has no area" % k["what"])
        mm = re.search(r"no parts? over ([0-9.]+) mm", k["what"])
        if mm:
            lim = float(mm.group(1))
            kr = (k["x0"], k["y0"], k["x1"], k["y1"])
            for p in parts:
                if p["h"] > lim + 1e-6 and ovl(body(p), kr) and p["ref"] not in k.get("allow", []) and p["ref"] not in re.findall(r"[A-Z]+\d+", k["what"]):
                    fails.append("keep-out '%s': %s is %.2f mm tall" % (k["what"][:50], p["ref"], p["h"]))
    # extra checks
    X = m.get("extra_checks", {})

    def pin_pads(ref, pin):
        return [q for q in by[ref]["pads"] if q["n"] == str(pin)]

    def on(ref, net):
        return [q for q in by[ref]["pads"] if q["net"] == net]
    for g in X.get("gate_paths", []):
        ip = pin_pads(g["ic"], g["pin"])[0]
        net_ic = ip["net"]
        ra = on(g["res"], net_ic)
        gate = [q for q in by[g["fet"]]["pads"] if q["net"] and q["net"] in {x["net"] for x in by[g["res"]]["pads"]} and q["net"] != net_ic]
        if not ra or not gate:
            fails.append("gate path %s.%s -> %s -> %s: the nets do not connect" % (g["ic"], g["pin"], g["res"], g["fet"]))
            continue
        rb = on(g["res"], gate[0]["net"])[0]
        d1, d2, d3 = cc(ip, ra[0]), cc(ra[0], rb), min(cc(rb, q) for q in gate)
        straight = min(cc(ip, q) for q in gate)
        det = d1 + d2 + d3 - straight
        info.append("gate %s pin %s -> %s -> %s: %.1f + %.1f + %.1f = %.1f mm, straight %.1f, detour %.1f" % (g["ic"], g["pin"], g["res"], g["fet"], d1, d2, d3, d1 + d2 + d3, straight, det))
        if det > g["max_detour_mm"] + EPS:
            fails.append("gate path %s pin %s -> %s -> %s gate: %.1f mm against %.1f straight, detour %.1f (limit %.1f)" % (g["ic"], g["pin"], g["res"], g["fet"], d1 + d2 + d3, straight, det, g["max_detour_mm"]))
    for g in X.get("boot_paths", []):
        ip = pin_pads(g["ic"], g["pin"])[0]
        ra = on(g["res"], ip["net"])
        cb = [q for q in by[g["cap"]]["pads"] if q["net"] in {x["net"] for x in by[g["res"]]["pads"]}]
        if not ra or not cb:
            fails.append("bootstrap %s.%s -> %s -> %s: the nets do not connect" % (g["ic"], g["pin"], g["res"], g["cap"]))
            continue
        rb = on(g["res"], cb[0]["net"])[0]
        d1, d2 = cc(ip, ra[0]), cc(rb, cb[0])
        info.append("bootstrap %s pin %s -> %s %.1f mm -> %s %.1f mm" % (g["ic"], g["pin"], g["res"], d1, g["cap"], d2))
        if d1 > g["max_mm"] + EPS or d2 > g["max_mm"] + EPS:
            fails.append("bootstrap %s pin %s: %s is %.1f mm from the pin and %.1f mm from %s (limit %.1f each)" % (g["ic"], g["pin"], g["res"], d1, d2, g["cap"], g["max_mm"]))
    for kv in X.get("kelvin", []):
        sh = by[kv["shunt"]]
        snets = {q["net"] for q in sh["pads"]}
        strips = seg_rects(kv["route"], kv["width"])
        a, b = kv["route"][0], kv["route"][-1]
        if min(gap((a[0], a[1], a[0], a[1]), prect(q)) for q in sh["pads"]) > 1.5:
            fails.append("kelvin '%s': the route does not start at the pads of %s" % (kv["name"], kv["shunt"]))
        ends = [gap((b[0], b[1], b[0], b[1]), prect(q)) for r, q in allpads if r != kv["shunt"] and q["net"] in snets]
        if not ends or min(ends) > 1.5:
            fails.append("kelvin '%s': the route does not end at a filter part on the sense nets" % kv["name"])
        for r, q in allpads:
            pr = prect(q)
            if q["net"] not in snets:
                for s in strips:
                    if gap(s, pr) < PAD_CLR - 1e-6:
                        fails.append("kelvin '%s': the route crosses %s pad %s (%s)" % (kv["name"], r, q["n"], q["net"]))
                        break
            if q["net"] in kv["away_from"]:
                dmin = min(gap(s, pr) for s in strips)
                if dmin < kv["min_mm"] - 1e-6:
                    fails.append("kelvin '%s': %.1f mm from %s pad %s on %s (limit %.1f)" % (kv["name"], dmin, r, q["n"], q["net"], kv["min_mm"]))
        ln = sum(abs(q[0] - p[0]) + abs(q[1] - p[1]) for p, q in zip(kv["route"], kv["route"][1:]))
        info.append("kelvin '%s': %.1f mm route, %.1f mm wide" % (kv["name"], ln, kv["width"]))
    for lb in X.get("lid_blocks", []):
        (ax, ay), (bx, by_) = lb["rect"]
        r = (min(ax, bx), min(ay, by_), max(ax, bx), max(ay, by_))
        w, h = r[2] - r[0], r[3] - r[1]
        if w < LID_MIN - 1e-6 or h < LID_MIN - 1e-6:
            fails.append("lid block '%s' is %.1f x %.1f, the minimum is %.0f x %.0f" % (lb["name"], w, h, LID_MIN, LID_MIN))
        info.append("lid block '%s': %.1f x %.1f = %.0f mm2 over %s (thermal.md section 5 assumes 15 x 20 = 300)" % (lb["name"], w, h, w * h, " ".join(lb["fets"])))
        if r[0] < -0.02 or r[1] < -0.02 or r[2] > bb["w"] + 0.02 or r[3] > bb["h"] + 0.02:
            info.append("lid block '%s' reaches %.1f mm outside the module box: the layout must keep that strip free" % (lb["name"], max(-r[0], -r[1], r[2] - bb["w"], r[3] - bb["h"])))
        for f in lb["fets"]:
            fr = body(by[f])
            if not (fr[0] >= r[0] - 1e-6 and fr[1] >= r[1] - 1e-6 and fr[2] <= r[2] + 1e-6 and fr[3] <= r[3] + 1e-6):
                fails.append("lid block '%s': %s is not wholly under it" % (lb["name"], f))
        for p in parts:
            if p["h"] > lb["max_h"] + 1e-6 and ovl(body(p), r):
                fails.append("lid block '%s': %s (%.2f mm) is inside it, limit %.1f mm" % (lb["name"], p["ref"], p["h"], lb["max_h"]))
    for fr in X.get("far_from", []):
        mine = [prect(q) for q in by[fr["ref"]]["pads"]]
        ds = [(gap(a, prect(q)), r, q["net"]) for a in mine for r, q in allpads if r != fr["ref"] and q["net"] in fr["nets"]]
        if ds and min(ds)[0] < fr["min_mm"] - 1e-6:
            d = min(ds)
            fails.append("far: %s is %.1f mm from %s (%s), wanted %.1f or more" % (fr["ref"], d[0], d[1], d[2], fr["min_mm"]))
    hmax = max(p["h"] for p in parts)
    tall = sorted(((p["ref"], p["h"]) for p in parts if p["h"] > TALL))
    cy_sum = sum(p["courtyard_w"] * p["courtyard_l"] for p in parts)
    row = (name, len(parts), bb["w"], bb["h"], bb["w"] * bb["h"], cy_sum, hmax, tall, n_ov, n_dec, worst, len(est))
    return fails, info, row


def main():
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    verbose = "-v" in sys.argv
    files = sorted(glob.glob(os.path.join(ROOT, "state", "placement", "modules", "*.json")))
    if not files:
        print("no modules found")
        return 1
    intent, intent_val = {}, {}
    for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
        for r, c in yaml.safe_load(open(f))["components"].items():
            intent[r] = os.path.basename(f)
            intent_val[r] = c.get("value") or c.get("part")
    fails, rows, where, groups, infos, over5 = [], [], {}, {}, [], []
    provisional = {}
    for f in files:
        m = json.load(open(f))
        name = m["module"]
        if m.get("variant_group"):
            groups.setdefault(m["variant_group"], set()).add(m["variant"])
        for inst in (m.get("instances") or [{"ref_offset": 0}]):
            for p in m["parts"]:
                r = p["ref"] if not inst["ref_offset"] else shift_ref(p["ref"], inst["ref_offset"])
                r = (inst.get("ref_map") or {}).get(r, r)
                where.setdefault(r, []).append((name, m.get("variant_group"), m.get("variant")))
                if inst.get("provisional"):      # round 7: an instance that is not in the intent yet (second battery-A stage)
                    provisional[r] = (name, "instance '%s': copy of %s; %s" % (inst.get("name", "?"), p["ref"], inst["provisional"]))
        for pv in m.get("provisional") or []:   # round 7: single provisional parts (state/placement/modlib.py PROVISIONAL)
            provisional[pv["ref"]] = (name, "footprint as %s; %s" % (pv["like"], pv["source"]))
        if only and not name.startswith(tuple(only)):
            continue
        fl, info, row = check_module(m, intent_val)
        fails += ["%s: %s" % (name, s) for s in fl]
        infos += ["%s: %s" % (name, s) for s in info]
        rows.append(row)
        over5 += [(name, p["ref"], p["h"]) for p in m["parts"] if p["h"] > TALL_LIST]
    if not only:
        missing = {}
        for r, f in intent.items():
            w = where.get(r, [])
            if not w:
                missing.setdefault(f, []).append(r)
                continue
            if len(w) == 1 and not w[0][1]:
                continue
            vg = {x[1] for x in w}
            variants = sorted(x[2] for x in w)
            if len(vg) == 1 and None not in vg and variants == sorted(groups[w[0][1]]):
                continue
            fails.append("%s (%s) appears %d times: %s" % (r, f, len(w), ", ".join(x[0] for x in w)))
        for f, rs in sorted(missing.items()):
            fails.append("%s: %d component(s) are in no module: %s" % (f, len(rs), " ".join(rs[:40])))
        for r in where:
            if r not in intent and r not in provisional:
                fails.append("%s is placed in %s but is not in any intent file" % (r, where[r][0][0]))
            if r not in intent and len(where[r]) > 1:
                fails.append("provisional %s appears %d times: %s" % (r, len(where[r]), ", ".join(x[0] for x in where[r])))
        for r in provisional:
            if r in intent:
                fails.append("%s is flagged PROVISIONAL in %s but is in %s now: take the flag away" % (r, provisional[r][0], intent[r]))
    print("%-20s %5s %8s %8s %8s %8s %5s %6s %4s %4s %6s %4s  %s" % (
        "module", "parts", "w mm", "h mm", "area", "cy sum", "fill", "max h", "ovl", "dec", "worst", "est", "over 9.0 mm"))
    for name, n, w, h, a, cs, hm, tall, ov_, nd, worst, ne in rows:
        print("%-20s %5d %8.1f %8.1f %8.0f %8.0f %4.0f%% %6.1f %4d %4d %6.2f %4d  %s" % (
            name, n, w, h, a, cs, 100 * cs / a, hm, ov_, nd, worst, ne, " ".join("%s(%.1f)" % t for t in tall) or "-"))
    print("worst = largest capacitor-pad to pin-pad distance of the module's decoupling list (copper to copper); est = parts on a stand-in or typed footprint")
    print("\nparts over %.1f mm (mega prompt 1.4): %s" % (TALL_LIST, "; ".join("%s %s %.1f" % t for t in sorted(over5, key=lambda t: -t[2]))))
    if verbose:
        print("\nmeasured (not judged unless a FAIL line says so):")
        for s in infos:
            print("  " + s)
    print("\n%d modules checked, %d intent components, %d placed references" % (len(rows), len(intent), len(where)))
    if provisional:
        bym = {}
        for r, (mn, why) in provisional.items():
            bym.setdefault(mn, []).append(r)
        print("\nPROVISIONAL: %d references are placed that are in NO intent file (accepted for the floorplan only; they are proposals of state/calcs/two_pack_a.md section 6):" % len(provisional))
        for mn in sorted(bym):
            print("  %-14s %2d: %s" % (mn, len(bym[mn]), " ".join(sorted(bym[mn]))))
        if verbose:
            for r in sorted(provisional):
                print("    %-6s %s" % (r, provisional[r][1]))
    if fails:
        print("\nFAIL (%d)" % len(fails))
        for s in fails:
            print("  - " + s)
        return 1
    print("\nCHECK: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
