#!/usr/bin/env python3
"""Round 10: the area the board needs, as a list (for the enclosure to reason about shapes). Arithmetic on the module files and on the copper of an
EXISTING layout; nothing is placed and no size here is a packed result.
  .venv/bin/python scripts/g1_blocks.py [state/placement/layout_U2b_fallback.json] > out/G1_blocks.txt"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402
import s1_budget as sb  # noqa: E402

MODS = fp.load_modules()
ROOM = {"MINIFIT": 23.4, "MICROFIT_14": 26.75, "MICROFIT": 20.35}


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(fp.ROOT, "state", "placement", "layout_U2b_fallback.json")
    P = sb.placed_all()
    print("Area list for outline G1 (scripts/g1_blocks.py). Reduced scope, two battery inputs, comparator strip. [calc] NOT a packed result.")
    print("\n1. Blocks (module box = courtyards of its parts with the routing room inside the block)")
    print("   %-11s %-16s %5s %14s %8s %7s %6s  %s" % ("id", "module", "parts", "box mm", "mm2", "tallest", "max A", "under-board candidate (5 mm or lower, 1 A or less, no connector)"))
    tb = tc = tu = 0.0
    under = []
    for i, p in sorted(P.items(), key=lambda t: -(t[1].w * t[1].h)):
        m = p.mod
        if p.pl["module"].startswith("conn_"):
            continue
        a = p.w * p.h
        tb += a
        amps = max([q["current_A"] or 0 for q in m["ports"]] or [0])
        conn = [q["ref"] for q in m["parts"] if q["kind"].startswith(fp.CONN_KINDS) and q["kind"] != "PADS4"]
        ok = m["max_height"]["mm"] <= fp.UNDER_H_MAX and amps <= fp.UNDER_AMP and not conn
        if ok:
            tu += a
            under.append(i)
        print("   %-11s %-16s %5d %6.2f x %5.2f %8.0f %7.1f %6.1f  %s" % (i, p.pl["module"], len(m["parts"]), p.w, p.h, a, m["max_height"]["mm"], amps, "yes" if ok else ("no: " + ("connector %s" % conn[0] if conn else ("%.1f A" % amps if amps > fp.UNDER_AMP else "%.1f mm" % m["max_height"]["mm"])))))
    print("   blocks total %.0f mm2; under-board candidates (%s) %.0f mm2" % (tb, ", ".join(under), tu))
    print("\n2. Edge connectors (footprint box to the board edge; plug room is OUTSIDE the board)")
    print("   %-14s %-12s %14s %8s %10s" % ("id", "part kind", "box mm", "mm2", "plug room"))
    for i, p in sorted(P.items()):
        if not p.pl["module"].startswith("conn_"):
            continue
        a = (p.box[2] - p.box[0]) * (p.box[3] - p.box[1])
        tc += a
        k = p.parts[0]["kind"]
        need = next(v for kk, v in sorted(ROOM.items(), key=lambda t: -len(t[0])) if k.startswith(kk))
        print("   %-14s %-12s %6.2f x %5.2f %8.0f %8.2f mm in front of the face" % (i, k, p.box[2] - p.box[0], p.box[3] - p.box[1], a, need))
    slide = 400.0
    print("   connectors total %.0f mm2 over %.1f mm of edge (+ 1 mm between neighbours); coin cell slide path %.0f mm2 of bare board" % (tc, sum(p.w for i, p in P.items() if p.pl["module"].startswith("conn_")), slide))
    # ---- copper of an existing layout
    L = json.load(open(path))
    print("\n3. Copper outside the boxes, measured on %s (a layout that FAILS corridors, returns, flow, fields, shared nets, channels: buses are missing, so this is a LOW figure)" % os.path.relpath(path, fp.ROOT))
    PL = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"]}
    boxes = [p.box for p in PL.values() if p.side == "top"]
    acc = {}
    for c in L["corridors"]:
        lay = c5.clayer(c)
        kind = "ground returns" if c5.cnet(c) == "GND" else ("buses of 1 A or more" if c.get("amps", 0) >= 1.0 else "lanes")
        for r in c["rects"]:
            rr = c5.rr(r)
            a = c5.area(rr)
            inb = 0.0
            if lay == "top":
                for b in boxes:
                    inb += max(0.0, min(rr[2], b[2]) - max(rr[0], b[0])) * max(0.0, min(rr[3], b[3]) - max(rr[1], b[1]))
            e = acc.setdefault((lay, kind), [0.0, 0.0, 0])
            e[0] += a
            e[1] += a - min(a, inb)
            e[2] += 1
    print("   %-8s %-22s %6s %9s %24s" % ("layer", "kind", "rects", "area mm2", "of it outside top boxes"))
    top_out = 0.0
    for (lay, kind), (a, o, n) in sorted(acc.items()):
        print("   %-8s %-22s %6d %9.0f %24s" % (lay, kind, n, a, "%.0f" % o if lay == "top" else "-"))
        if lay == "top":
            top_out += o
    vf = sum(c5.area(c5.rr(f)) for f in L.get("via_fields", []))
    sk = len(L.get("screws", [])) * math.pi * (fp.SCREW_KEEP / 2) ** 2
    print("   via fields: %d, %.0f mm2 (every layer). Screw keep-outs on top: %d x %.0f = %.0f mm2. Top copper outside boxes: %.0f mm2" % (len(L.get("via_fields", [])), vf, len(L.get("screws", [])), math.pi * (fp.SCREW_KEEP / 2) ** 2, sk, top_out))
    missing = [u["id"] for u in L.get("unrouted", [])]
    print("   not drawn in that layout: %s" % (", ".join(missing) or "none"))
    # ---- sizes by fill
    need1 = tb + tc + slide
    print("\n4. Board size by fill (boxes + connector footprints + slide path = %.0f mm2 one-sided; %.0f with the under-board candidates under; top-side relay strips for their test pads not counted)" % (need1, need1 - tu))
    print("   fill = boxes / board. Reached so far: 67 to 71 %% placed and failed wiring; 77 %% failed 8 checks. NO fill has passed the full checker, so none of these sizes is proven.".replace("%%", "%"))
    print("   %-10s %-6s %12s %18s %18s %18s" % ("case", "fill", "board mm2", "2 : 1", "1.5 : 1", "1.2 : 1"))
    for name, need in (("one-sided", need1), ("two-sided", need1 - tu)):
        for fill in (0.75, 0.70, 0.65, 0.60):
            a = need / fill
            dims = ["%.0f x %.0f" % (math.sqrt(a * r), math.sqrt(a / r)) for r in (2.0, 1.5, 1.2)]
            print("   %-10s %4.0f %% %12.0f %18s %18s %18s" % (name, 100 * fill, a, dims[0], dims[1], dims[2]))
    full = sum(MODS[n]["bounding_box"]["w"] * MODS[n]["bounding_box"]["h"] * k for n, k in (("ui_env", 1), ("b13_spares", 1), ("conn_spare", 2)))
    print("\n5. Full scope adds: ui_env %.2f x %.2f, b13_spares %.2f x %.2f, 2 x conn_spare %.2f x %.2f = %.0f mm2 of boxes (%.0f mm2 of board at 70 %% fill), 16.3 mm of plug edge, buses VLOAD_SP 6.8 A (2.9 mm), SP1_OUT / SP2_OUT 3.4 A (1.1 mm)" % (
        MODS["ui_env"]["bounding_box"]["w"], MODS["ui_env"]["bounding_box"]["h"], MODS["b13_spares"]["bounding_box"]["w"], MODS["b13_spares"]["bounding_box"]["h"], MODS["conn_spare"]["bounding_box"]["w"], MODS["conn_spare"]["bounding_box"]["h"], full, full / 0.7))
    return 0


if __name__ == "__main__":
    sys.exit(main())
