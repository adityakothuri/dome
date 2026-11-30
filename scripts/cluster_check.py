#!/usr/bin/env python3
"""Check the placement modules in state/placement/modules/*.json. Files only, no KiCad.

  .venv/bin/python scripts/cluster_check.py

Checks, per module:
  1. no two courtyards overlap (rectangles; rot in 90 degree steps swaps w and l)
  2. every decoupling capacitor in `decoupling` lies on the stated side of its IC and its pad field is
     within max_mm of the IC's pad field (courtyard gap + the two courtyard clearances)
  3. ports and keep-outs lie on or inside the bounding box (ports) / are well formed (keep-outs)
Across modules:
  4. every component of every state/intent/B*.yaml appears exactly once: in one module, or once in
     EVERY variant of one variant group (the _a / _b files are alternatives), or once per instance
     of a module that is used several times (`instances`: reference offset per copy)
Prints a table (bounding box, area, courtyard sum, fill, max height, parts over 9.0 mm).
Exit status 1 on any failure.
"""
import glob
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPS = 0.002  # coordinates are stored to 0.001 mm
TALL = 9.0


def rect(p):
    w, l = (p["courtyard_w"], p["courtyard_l"]) if p["rot"] % 180 == 0 else (p["courtyard_l"], p["courtyard_w"])
    return (p["x"] - w / 2, p["y"] - l / 2, p["x"] + w / 2, p["y"] + l / 2)


def clearance(p):
    m = re.search(r"\+ ([0-9.]+) mm per side", p.get("courtyard_rule", ""))
    return float(m.group(1)) if m else 0.0


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return (dx * dx + dy * dy) ** 0.5


def shift_ref(ref, off):
    m = re.match(r"([A-Z]+)(\d+)$", ref)
    return "%s%d" % (m.group(1), int(m.group(2)) + off)


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "state", "placement", "modules", "*.json")))
    if not files:
        print("no modules found")
        return 1
    fails, rows = [], []
    where = {}  # ref -> list of (module, variant_group, variant)
    groups = {}  # variant_group -> set of variants
    for f in files:
        m = json.load(open(f))
        name = m["module"]
        parts = m["parts"]
        by = {p["ref"]: p for p in parts}
        if len(by) != len(parts):
            fails.append("%s: a reference is listed twice" % name)
        if m.get("variant_group"):
            groups.setdefault(m["variant_group"], set()).add(m["variant"])
        for inst in (m.get("instances") or [{"ref_offset": 0}]):
            for p in parts:
                r = p["ref"] if not inst["ref_offset"] else shift_ref(p["ref"], inst["ref_offset"])
                where.setdefault(r, []).append((name, m.get("variant_group"), m.get("variant")))
        # 1 overlaps
        rs = [(p["ref"], rect(p)) for p in parts]
        n_ov = 0
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                a, b = rs[i][1], rs[j][1]
                if min(a[2], b[2]) - max(a[0], b[0]) > EPS and min(a[3], b[3]) - max(a[1], b[1]) > EPS:
                    n_ov += 1
                    if n_ov <= 12:
                        fails.append("%s: courtyards overlap: %s / %s" % (name, rs[i][0], rs[j][0]))
        for p in parts:
            if p["rot"] not in (0, 90, 180, 270):
                fails.append("%s: %s rot %s is not a 90 degree step" % (name, p["ref"], p["rot"]))
            if p.get("side") != "top":
                fails.append("%s: %s is not on the top side (underside is bare, BOARD_SHAPE_REQUIREMENTS 3)" % (name, p["ref"]))
        # bounding box recomputed
        x0 = min(r[1][0] for r in rs)
        y0 = min(r[1][1] for r in rs)
        x1 = max(r[1][2] for r in rs)
        y1 = max(r[1][3] for r in rs)
        bb = m["bounding_box"]
        if abs((x1 - x0) - bb["w"]) > 0.02 or abs((y1 - y0) - bb["h"]) > 0.02 or abs(x0) > 0.02 or abs(y0) > 0.02:
            fails.append("%s: bounding box in the file (%s x %s) does not match the parts (%.2f x %.2f from %.2f, %.2f)"
                         % (name, bb["w"], bb["h"], x1 - x0, y1 - y0, x0, y0))
        # 2 decoupling
        n_dec = 0
        worst = 0.0
        for d in m.get("decoupling", []):
            n_dec += 1
            if d["cap"] not in by or d["ic"] not in by:
                fails.append("%s: decoupling entry names a part that is not in the module: %s / %s" % (name, d["cap"], d["ic"]))
                continue
            c, ic = rect(by[d["cap"]]), rect(by[d["ic"]])
            dist = gap(c, ic) + clearance(by[d["cap"]]) + clearance(by[d["ic"]])
            worst = max(worst, dist)
            cx, cy = by[d["cap"]]["x"], by[d["cap"]]["y"]
            on_side = {"N": cy >= ic[3] - EPS, "S": cy <= ic[1] + EPS, "E": cx >= ic[2] - EPS, "W": cx <= ic[0] + EPS}[d["side"]]
            if dist > d["max_mm"] + EPS:
                fails.append("%s: %s is %.2f mm from %s pin %s (limit %.1f)" % (name, d["cap"], dist, d["ic"], d["pin"], d["max_mm"]))
            if not on_side:
                fails.append("%s: %s is not on the %s side of %s (pin %s)" % (name, d["cap"], d["side"], d["ic"], d["pin"]))
        # 3 ports, keep-outs, loops
        for p in m.get("ports", []):
            if not (-0.02 <= p["x"] <= bb["w"] + 0.02 and -0.02 <= p["y"] <= bb["h"] + 0.02):
                fails.append("%s: port %s is outside the bounding box" % (name, p["net"]))
        for k in m.get("keepouts", []):
            if k["x1"] <= k["x0"] or k["y1"] <= k["y0"]:
                fails.append("%s: keep-out '%s' has no area" % (name, k["what"]))
        for lp in m.get("hot_loops", []):
            for r in lp["parts"]:
                if r not in by:
                    fails.append("%s: hot loop '%s' names %s, not in the module" % (name, lp["name"], r))
        hmax = max(p["h"] for p in parts)
        tall = sorted(((p["ref"], p["h"]) for p in parts if p["h"] > TALL), key=lambda t: t[0])
        cy_sum = sum(p["courtyard_w"] * p["courtyard_l"] for p in parts)
        rows.append((name, len(parts), bb["w"], bb["h"], bb["w"] * bb["h"], cy_sum, hmax, tall, n_ov, n_dec, worst))

    # 4 coverage against the intent files
    intent = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "B*.yaml"))):
        for r in yaml.safe_load(open(f))["components"]:
            intent[r] = os.path.basename(f)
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
        if r not in intent:
            fails.append("%s is placed in %s but is not in any intent file" % (r, where[r][0][0]))

    print("%-20s %5s %8s %8s %8s %8s %5s %6s %4s %4s %6s  %s" % (
        "module", "parts", "w mm", "h mm", "area", "cy sum", "fill", "max h", "ovl", "dec", "worst", "over 9.0 mm"))
    for name, n, w, h, a, cs, hm, tall, ov, nd, worst in rows:
        print("%-20s %5d %8.1f %8.1f %8.0f %8.0f %4.0f%% %6.1f %4d %4d %6.2f  %s" % (
            name, n, w, h, a, cs, 100 * cs / a, hm, ov, nd, worst,
            " ".join("%s(%.1f)" % t for t in tall) or "-"))
    print("\n%d modules, %d intent components, %d placed references" % (len(rows), len(intent), len(where)))
    if fails:
        print("\nFAIL (%d)" % len(fails))
        for s in fails:
            print("  - " + s)
        return 1
    print("\nCHECK: PASS (0 courtyard overlaps, every intent component placed once, every listed decoupling capacitor in range)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
