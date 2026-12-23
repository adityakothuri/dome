#!/usr/bin/env python3
"""Round 15: position list of a V4 layout. Reads the layout file, its outline file and the module files only.
  .venv/bin/python scripts/v4_report.py state/placement/layout_V4_D94.json > out/V4_positions.txt"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floorplan_pack as fp  # noqa: E402
import outline  # noqa: E402

L = json.load(open(sys.argv[1]))
fp.scope_alias(L.get("dropped"))
M = fp.load_modules()
O = outline.load(L)
H = L["board"]["h"]
print("POSITION LIST %s: outline %s, band 174 x %.0f mm, board %.0f mm2. Frame: Xb 0 = right end of the band seen from behind, Yb 0 = the band's lower edge. A floorplan, NOT a placement in KiCad." % (L["option"], O.name, H, O.area))
print("status of this layout: see the RESULT line of its check file; dropped from scope: %s" % ", ".join(L.get("dropped", [])))
print("\nmodules (box Xb0..Xb1, Yb0..Yb1; rot as seen from the part side; none mirrored; tallest part with its centre):")
SIDE = {(0, -1): "-Yb (lower edge)", (0, 1): "+Yb (upper edge)", (-1, 0): "-Xb", (1, 0): "+Xb"}
con = []
for pl in sorted(L["modules"], key=lambda p: (p["xb"], p["yb"])):
    p = fp.Placed(pl, M[pl["module"]])
    b = p.box
    t = max(p.parts, key=lambda q: q["h"])
    print("  %-14s %-18s Xb %7.2f..%7.2f  Yb %7.2f..%7.2f  rot %3d  tallest %-6s %4.1f mm at (%6.1f, %6.1f)  %s" % (
        p.id, pl["module"] + ((":" + pl["instance"]) if pl.get("instance") else ""), b[0], b[2], b[1], b[3], p.rot, t["ref"], t["h"], t["cx"], t["cy"], pl.get("why", "")[:110]))
    if p.face:
        con.append(p)
for r in L.get("reserved", []):
    print("  %-14s %-18s Xb %7.2f..%7.2f  Yb %7.2f..%7.2f  %s" % (r["id"], "(reserved area)", r["xb0"], r["xb1"], r["yb0"], r["yb1"], r["what"][:150]))
print("\nplug headers (position of the header part, type, the way the plug leaves, plug-room box = the header's span x the room connectors.md asks):")
for p in sorted(con, key=lambda p: p.box[0]):
    q = p.parts[0]
    need = next((v for k_, v in sorted(outline.PLUG_ROOM.items(), key=lambda t: -len(t[0])) if q["kind"].startswith(k_)), 0.0)
    b, (ox, oy) = p.box, p.out
    at = p.face[1] if ox == 0 else p.face[0]
    rm = (b[0], at - need, b[2], at) if (ox, oy) == (0, -1) else (b[0], at, b[2], at + need) if (ox, oy) == (0, 1) else (at - need, b[1], at, b[3]) if ox < 0 else (at, b[1], at + need, b[3])
    print("  %-14s %-6s %-12s centre (%7.2f, %7.2f)  box Xb %7.2f..%7.2f, Yb %7.2f..%7.2f  mates toward %-17s plug room Xb %7.2f..%7.2f, Yb %7.2f..%7.2f" % (
        p.id, q["ref"], q["kind"], q["cx"], q["cy"], b[0], b[2], b[1], b[3], SIDE[p.out], rm[0], rm[2], rm[1], rm[3]))
print("\nlead headers (top entry, JST GH; where the checker says the lead arrives):")
for ld in L.get("leads", []):
    print("  %-10s %-6s %-48s lead arrives at (%.1f, %.1f)" % (ld["module"], ld["ref"], ld["what"], ld["start"][0], ld["start"][1]))
mv = {tuple(m["to"]): m for m in O.d.get("screw_moves", [])}
print("\nposts (M3, 7 mm post under, 6.5 mm keep-out on top):")
for s in L["screws"]:
    m = mv.get((s["xb"], s["yb"]))
    how = ("MOVED from (%s, %s): %s" % (m["from"][0], m["from"][1], m["why"])) if m else ("ADDED: " + s.get("note", "")) if s["id"].startswith("X") else "where the envelope file has it"
    print("  %-4s Xb %7.2f  Yb %7.2f  %s" % (s["id"], s["xb"], s["yb"], how))
print("rests (4 mm, ASKED of the enclosure; the envelope has none): " + "; ".join("%s (%.2f, %.2f) for %s" % (r["id"], r["xb"], r["yb"], r["for"]) for r in L.get("rests", [])))
print("pedestals: " + "; ".join("Xb %.1f..%.1f, Yb %.1f..%.1f" % (p["xb0"], p["xb1"], p["yb0"], p["yb1"]) for p in L.get("pedestals", [])))
if L.get("star_ground"):
    print("star ground: Xb %.2f, Yb %.2f" % (L["star_ground"]["xb"], L["star_ground"]["yb"]))
print("\nbuses NOT drawn by the generator (%d):" % len(L.get("unrouted", [])))
for u in L.get("unrouted", []):
    print("  %-18s %s" % (u["id"], u["why"][:200]))
