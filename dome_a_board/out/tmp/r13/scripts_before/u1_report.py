#!/usr/bin/env python3
"""Round 7: position list of a U1 layout for the enclosure side, fill per band and leg, bus table. Reads the layout file only (no checks).
  .venv/bin/python scripts/u1_report.py state/placement/layout_U1_min_i.json > out/U1_min_i_positions.txt"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import outline  # noqa: E402


def main():
    path = sys.argv[1]
    L = json.load(open(path))
    M = fp.load_modules()
    O = outline.load(L)
    P = {pl["id"]: fp.Placed(pl, M[pl["module"]]) for pl in L["modules"]}
    H = L["board"]["h"]
    pr = print
    pr("POSITION LIST %s: outline %s, band depth D = %.0f mm. Frame: Xb 0 = right end of the band, Yb 0 = the band's lower edge. NOT a placement." % (L["option"], O.name, H))
    pr("\nfill (top-side module boxes and reserved rectangles / region area):")
    regs = [("band Xb 0..174, Yb 0..%.0f" % H, O.band), ("right leg", (-16, -60, 27, 0)), ("left leg", (147, -60, 190, 0))]
    tot_a = tot_b = 0.0
    for name, r in regs:
        a = (r[2] - r[0]) * (r[3] - r[1])
        b = 0.0
        for p in P.values():
            if p.side == "top":
                b += max(0.0, min(p.box[2], r[2]) - max(p.box[0], r[0])) * max(0.0, min(p.box[3], r[3]) - max(p.box[1], r[1]))
        for q in L.get("reserved", []):
            b += max(0.0, min(q["xb1"], r[2]) - max(q["xb0"], r[0])) * max(0.0, min(q["yb1"], r[3]) - max(q["yb0"], r[1]))
        u = sum(max(0.0, min(p.box[2], r[2]) - max(p.box[0], r[0])) * max(0.0, min(p.box[3], r[3]) - max(p.box[1], r[1])) for p in P.values() if p.side == "bottom")
        pr("  %-28s %6.0f mm2, boxes %6.0f mm2 = %4.1f %%%s" % (name, a, b, 100 * b / a, ("; under the board %.0f mm2" % u) if u else ""))
        tot_a += a
        tot_b += b
    pr("  %-28s %6.0f mm2, boxes %6.0f mm2 = %4.1f %%" % ("whole board", tot_a, tot_b, 100 * tot_b / tot_a))
    pr("\nconnectors (plug edge, span along that edge, footprint depth into the board):")
    SIDE = {(0, -1): "band lower edge", (-1, 0): "right short end", (1, 0): "left short end"}
    for p in sorted((p for p in P.values() if p.edge_y is not None), key=lambda p: (p.out, p.box[0], p.box[1])):
        horiz = p.out[0] == 0
        ref = p.parts[0]["ref"]
        pr("  %-14s %-6s %-16s %s %7.2f..%7.2f   reaches %s %.2f   %s" % (p.id, ref, SIDE.get(p.out, "?"), "Xb" if horiz else "Yb", p.box[0] if horiz else p.box[1], p.box[2] if horiz else p.box[3],
                                                                  "Yb" if horiz else "Xb", p.box[3] if horiz else (p.box[2] if p.out[0] < 0 else p.box[0]), "PROVISIONAL" if p.provisional else ""))
    pr("\nscrews and posts (M3; 6.5 mm keep-out on top, 7 mm post under):")
    for s in L["screws"]:
        pr("  %-4s Xb %7.2f, Yb %7.2f   %s" % (s["id"], s["xb"], s["yb"], s.get("note", "")))
    for n in L.get("notes", []):
        if "screw" in n or "reach" in n:
            pr("  NOTE %s" % n)
    pr("\nrests (4 mm round, under the board):")
    for r in L.get("rests", []):
        pr("  %-4s Xb %7.2f, Yb %7.2f   for %s" % (r["id"], r["xb"], r["yb"], r.get("for", "")))
    pr("\npedestals (underside 7.5 mm above the board, 1.0 mm pad on the 6.5 mm inductor):")
    for q in L.get("pedestals", []):
        pr("  Xb %7.2f..%7.2f, Yb %7.2f..%7.2f   %s" % (q["xb0"], q["xb1"], q["yb0"], q["yb1"], q["what"].split(":")[0]))
    pr("\nstepped lid blocks (one machined block per FET pair):")
    for q in L.get("lid_steps", []):
        i, o = q["inner"], q["outer"]
        pr("  %s" % q["name"])
        pr("      2.0 mm step  Xb %7.2f..%7.2f, Yb %7.2f..%7.2f  pad %.2f mm on the FETs" % (i["xb0"], i["xb1"], i["yb0"], i["yb1"], i["pad_mm"]))
        pr("      3.5 mm step  Xb %7.2f..%7.2f, Yb %7.2f..%7.2f  pad %.2f mm on the ceramics" % (o["xb0"], o["xb1"], o["yb0"], o["yb1"], o["pad_mm"]))
    pr("\nlid bosses (top wall, 9 wide, 7 deep): %s   (%s)" % ("; ".join("Xb %.2f..%.2f" % tuple(b) for b in L.get("bosses", [])), L.get("bosses_note", "")))
    pr("\nparts counting over 5.0 mm (GH top entry = 7.3 mated + 5 wire = 12.3):")
    rows = []
    for p in P.values():
        for q in p.parts:
            if fp.eff_h(q) > 5.0:
                rows.append((-fp.eff_h(q), q["ref"], q["h"], fp.eff_h(q), q["cx"], q["cy"], p.id, p.side, "leg" if q["cy"] < 0 else "band"))
    for r in sorted(rows):
        pr("  %-6s %5.1f mm (counts %4.1f) at Xb %7.1f, Yb %6.1f  %-13s %s, %s" % r[1:])
    pr("\nlead headers (JST GH, top entry):")
    for p in P.values():
        for q in p.parts:
            if q["kind"].startswith("GH_"):
                pr("  %-6s at Xb %7.1f, Yb %6.1f  (%s)" % (q["ref"], q["cx"], q["cy"], p.id))
    if L.get("lead_pads"):
        pr("\nsoldered dock lead pads (two plated holes per lead):")
        for q in L["lead_pads"]:
            pr("  %-7s %-7s + at Xb %7.2f, Yb %7.2f; - at Xb %7.2f, Yb %7.2f; hole %.1f, pad %.1f, pitch %.1f mm, %d AWG" % (q["lead"], q["port"], q["plus"][0], q["plus"][1], q["minus"][0], q["minus"][1], q["hole"], q["pad"], q["pitch"], q["awg"]))
    else:
        pr("\nsoldered dock lead pads: none (both docks plug in)")
    pr("\nunder-board boxes:")
    ub = [p for p in P.values() if p.side == "bottom"]
    for p in ub:
        pr("  %-8s Xb %7.2f..%7.2f, Yb %7.2f..%7.2f  %.1f mm tall (%s)" % (p.id, p.box[0], p.box[2], p.box[1], p.box[3], p.mod["max_height"]["mm"], p.mod["max_height"]["part"]))
    if not ub:
        pr("  none")
    for r in L.get("reserved", []):
        pr("reserved (top): %-11s Xb %7.2f..%7.2f, Yb %7.2f..%7.2f  %s" % (r["id"], r["xb0"], r["xb1"], r["yb0"], r["yb1"], r["what"][:90]))
    sg = L.get("star_ground")
    pr("\nstar ground: %s" % ("Xb %.2f, Yb %.2f (%s)" % (sg["xb"], sg["yb"], sg["why"]) if sg else "NOT SET"))
    pr("\nmodule boxes:")
    for p in sorted(P.values(), key=lambda p: (p.side, p.box[0])):
        pr("  %-14s %-14s %-6s rot %3d  Xb %7.2f..%7.2f, Yb %7.2f..%7.2f%s" % (p.id, p.pl["module"], p.side, p.rot, p.box[0], p.box[2], p.box[1], p.box[3], "  PROVISIONAL" if p.provisional or p.mod.get("provisional") else ""))
    pr("\nbuses drawn (length along the corridor, loss at the entered current, 1 oz outer / 0.0152 mm inner, 20 C, [calc]):")
    for c in L.get("corridors", []):
        if c.get("amps", 0) < 1.0:
            continue
        ln = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c["rects"])
        w = min((r["yb1"] - r["yb0"]) if r["flow"] == "x" else (r["xb1"] - r["xb0"]) for r in c["rects"])
        t = fp.T_OUT if c.get("layer", "top") in ("top", "bottom") else fp.T_IN
        R = fp.RHO * (ln / 1000.0) / ((w / 1000.0) * (t / 1000.0))
        pr("  %-16s %-6s %5.2f mm wide %6.1f mm %5.1f A  %6.2f mohm  %5.1f mV  %5.2f W%s" % (c["id"], c.get("layer", "top"), w, ln, c["amps"], R * 1000, R * c["amps"] * 1000, R * c["amps"] ** 2, "  (ground return)" if c.get("net") == "GND" else ""))
    pr("\nNOT drawn (the generator found no strip): %s" % ("; ".join("%s (%s)" % (u["id"], u["why"]) for u in L.get("unrouted", [])) or "none"))


if __name__ == "__main__":
    main()
