#!/usr/bin/env python3
"""Module checker for ONE layout (round 29, 4 Dec 2026; critic overnight_5 H1: scripts/cluster_check.py crashed on a full run).

scripts/cluster_check.py (untouched) checks EVERY file in state/placement/modules/, superseded ones included: a reference that sits in a V7 module and
in its round-26 predecessor appears twice with variant None, and line 401 (`sorted(x[2] for x in w)` with None among the variants) raises
TypeError before the coverage pass runs. This script runs the same per-module tests (cluster_check.check_module, imported, not copied) on exactly the
modules a layout places, and the coverage pass on that set with each placement's instance (references + ref_offset): every netlist component in
exactly one placed module instance, no placed reference outside the netlist, none placed twice. Nothing is sorted on a None.

  .venv/bin/python scripts/cluster_check_v10.py state/placement/layout_V17_D89.25.json [-v]
"""
import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cluster_check as cc  # noqa: E402


PV_V, PV_CLR = 50.0, 1.0      # round 30 (solar audit H3): PV nets = intent v over 50 V (D-054's list); 1.0 mm (D-054) to pads of other parts
_PVN = set()


def pv_spacing(m):
    """Module-internal PV clearance: a pad on a PV net within 1.0 mm (copper edge to copper edge) of a pad of ANOTHER part on a net of 50 V or less.
    Pads of one footprint are exempt (BQ25756 0.5 mm pitch: KiCad custom rule, PLAN)."""
    if not _PVN:
        import floorplan_pack as fp
        _PVN.update(n for n, v in fp.intent()["v"].items() if v > PV_V)
    pads = [(p["ref"], q) for p in m["parts"] for q in p.get("pads", []) if q.get("net")]
    out = []
    for i in range(len(pads)):
        ra, a = pads[i]
        for rb, b in pads[i + 1:]:
            if ra == rb or a["net"] == b["net"] or (a["net"] in _PVN) == (b["net"] in _PVN):
                continue
            g = cc.gap(cc.prect(a), cc.prect(b))
            if g < PV_CLR - 1e-6:
                hv, lv = ((ra, a), (rb, b)) if a["net"] in _PVN else ((rb, b), (ra, a))
                out.append("pv spacing: %s.%s (%s) is %.2f mm from %s.%s (%s), %.1f mm needed (D-054)" % (hv[0], hv[1]["n"], hv[1]["net"], g, lv[0], lv[1]["n"], lv[1]["net"], PV_CLR))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    verbose = "-v" in sys.argv
    L = json.load(open(args[0]))
    mods_dir = os.path.join(cc.ROOT, "state", "placement", "modules")
    intent, intent_val = {}, {}
    for f in sorted(os.listdir(os.path.join(cc.ROOT, "state", "intent"))):
        if f.startswith("B") and f.endswith(".yaml"):
            for r, c in (yaml.safe_load(open(os.path.join(cc.ROOT, "state", "intent", f)))["components"] or {}).items():
                intent[r] = f
                intent_val[r] = c.get("value") or c.get("part")
    fails, rows, infos, where = [], [], [], {}
    done = set()
    for pl in L["modules"]:
        name = pl["module"]
        m = json.load(open(os.path.join(mods_dir, name + ".json")))
        inst = {}
        if m.get("instances"):
            idx = {"1": 0, "R": 0, "2": 1, "L": 1}.get(str(pl.get("instance", "1")), 0)
            inst = m["instances"][idx]
        off = inst.get("ref_offset", 0)
        for p in m["parts"]:
            r = cc.shift_ref(p["ref"], off) if off else p["ref"]
            r = (inst.get("ref_map") or {}).get(r, r)
            where.setdefault(r, []).append("%s (%s)" % (pl["id"], name))
        if name in done:
            continue
        done.add(name)
        fl, info, row = cc.check_module(m, intent_val)
        fails += ["%s: %s" % (name, s) for s in fl]
        fails += ["%s: %s" % (name, s) for s in pv_spacing(m)]
        infos += ["%s: %s" % (name, s) for s in info]
        rows.append(row)
    missing = sorted(r for r in intent if r not in where)
    if missing:
        fails.append("%d netlist component(s) in no placed module: %s" % (len(missing), " ".join(missing)))
    for r in sorted(where):
        if r not in intent:
            fails.append("%s is placed in %s but is not in any intent file" % (r, where[r][0]))
        if len(where[r]) > 1:
            fails.append("%s is placed %d times: %s" % (r, len(where[r]), ", ".join(where[r])))
    print("module checker V10 on %s (%d placements, %d module files; per-module tests: scripts/cluster_check.py check_module)" % (os.path.relpath(args[0], cc.ROOT), len(L["modules"]), len(done)))
    print("%-20s %5s %8s %8s %8s %8s %5s %6s %4s %4s %6s %4s  %s" % ("module", "parts", "w mm", "h mm", "area", "cy sum", "fill", "max h", "ovl", "dec", "worst", "est", "over 9.0 mm"))
    for name, n, w, h, a, cs, hm, tall, ov_, nd, worst, ne in rows:
        print("%-20s %5d %8.1f %8.1f %8.0f %8.0f %4.0f%% %6.1f %4d %4d %6.2f %4d  %s" % (name, n, w, h, a, cs, 100 * cs / a, hm, ov_, nd, worst, ne, " ".join("%s(%.1f)" % t for t in tall) or "-"))
    print("worst = largest capacitor-pad to pin-pad distance of the module's decoupling list (copper to copper)")
    if verbose:
        print("\nmeasured (not judged unless a FAIL line says so):")
        for s in infos:
            print("  " + s)
    print("\ncoverage: %d intent components, %d placed references" % (len(intent), len(where)))
    if fails:
        print("\nFAIL (%d)" % len(fails))
        for s in fails:
            print("  - " + s)
        return 1
    print("\nCHECK: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
