#!/usr/bin/env python3
"""Round 11: position list of a G1 layout (module boxes, edge connectors, screws, rests). Reads the layout file only.
  .venv/bin/python scripts/g1_report.py state/placement/layout_G1_188x126.json > out/G1_positions.txt"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floorplan_pack as fp  # noqa: E402

L = json.load(open(sys.argv[1]))
fp.scope_alias(L.get("dropped"))
M = fp.load_modules()
W, H = L["board"]["w"], L["board"]["h"]
print("POSITION LIST %s: outline G1 (ideal one-sided rectangle), %.0f x %.0f mm = %.0f mm2. Frame: Xb 0 = right end seen from the part side, Yb 0 = lower edge. A floorplan, NOT a placement in KiCad." % (L["option"], W, H, W * H))
print("dropped from scope: %s" % ", ".join(L.get("dropped", [])))
print("\nmodules (box Xb0..Xb1, Yb0..Yb1; rot as seen from the part side; none mirrored):")
SIDE = {(0, -1): "lower edge", (0, 1): "upper edge", (-1, 0): "right end (Xb 0)", (1, 0): "left end"}
con = []
for pl in sorted(L["modules"], key=lambda p: (p["xb"], p["yb"])):
    p = fp.Placed(pl, M[pl["module"]])
    b = p.box
    print("  %-14s %-16s Xb %6.2f..%6.2f  Yb %6.2f..%6.2f  rot %3d  tallest %4.1f mm  %s" % (p.id, pl["module"] + ((":" + pl["instance"]) if pl.get("instance") else ""), b[0], b[2], b[1], b[3], p.rot, M[pl["module"]]["max_height"]["mm"], pl.get("why", "")[:110]))
    if p.face:
        con.append((p.id, p.parts[0]["ref"], SIDE[p.out], b))
print("\nedge connectors (plug leaves over this edge; plug room is outside the board):")
for i, ref, side, b in con:
    print("  %-14s %-6s %-18s span %s %6.2f..%6.2f, footprint reaches %.2f mm into the board" % (i, ref, side, "Xb" if "edge" in side else "Yb", b[0] if "edge" in side else b[1], b[2] if "edge" in side else b[3], (b[3] - b[1]) if "edge" in side else (b[2] - b[0])))
print("\nscrews (M3, 6.5 mm keep-out on top, 7 mm post under; PROPOSED by the board side):")
for s in L["screws"]:
    print("  %-4s Xb %6.2f  Yb %6.2f  %s" % (s["id"], s["xb"], s["yb"], s.get("note", "")[:90]))
print("rests (4 mm): " + "; ".join("%s (%.2f, %.2f) for %s" % (r["id"], r["xb"], r["yb"], r["for"]) for r in L["rests"]))
print("lid bosses (top 7 mm): Xb " + " and ".join("%.2f..%.2f" % tuple(b) for b in L["bosses"]))
print("pedestals: " + "; ".join("Xb %.1f..%.1f, Yb %.1f..%.1f" % (p["xb0"], p["xb1"], p["yb0"], p["yb1"]) for p in L["pedestals"]))
print("star ground: Xb %.2f, Yb %.2f" % (L["star_ground"]["xb"], L["star_ground"]["yb"]))
