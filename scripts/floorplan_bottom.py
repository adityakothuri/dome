#!/usr/bin/env python3
"""Round 9: BOTTOM view of a layout (seen from under the board, so Xb grows to the right): under-board module boxes with their parts and heights, screw posts
(7 mm), rests (4 mm), through-hole joints of the top-side parts, soldered lead pads, bottom-layer corridors, via fields, the rail bands, the tunnel roof and
the flat step of the enclosure. Reads the layout file only (no checks). The top view is drawn by scripts/floorplan_pack.py.
  .venv/bin/python scripts/floorplan_bottom.py state/placement/layout_U2b.json      # writes out/floorplan_<option>_bottom.svg"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import outline  # noqa: E402
import pack_checks5 as c5  # noqa: E402

S = 6.0   # px per mm


def main():
    path = sys.argv[1]
    L = json.load(open(path))
    M = fp.load_modules()
    O = outline.load(L)
    P = {pl["id"]: fp.Placed(pl, M[pl["module"]]) for pl in L["modules"]}
    H = L["board"]["h"]
    bb = O.bbox
    m = 12.0
    X = lambda x: (x - bb[0] + m) * S                 # seen from below: Xb to the right
    Y = lambda y: (bb[3] - y + m + 6) * S
    out = []

    def rect(r, **kw):
        st = " ".join('%s="%s"' % (k.replace("_", "-"), v) for k, v in kw.items())
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (X(r[0]), Y(r[3]), (r[2] - r[0]) * S, (r[3] - r[1]) * S, st))

    def text(x, y, s, size=11, fill="#111", anchor="middle"):
        out.append('<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s" font-family="Helvetica, Arial, sans-serif">%s</text>' % (X(x), Y(y), size, fill, anchor, s))
    Wp, Hp = (bb[2] - bb[0] + 2 * m) * S, (bb[3] - bb[1] + 2 * m + 6) * S
    out.append('<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">' % (Wp, Hp, Wp, Hp))
    out.append('<rect width="100%" height="100%" fill="#fafafa"/>')
    out.append('<text x="12" y="22" font-size="17" font-family="Helvetica, Arial, sans-serif">Option %s, BOTTOM view (seen from under the board, Xb grows to the right): band depth %.0f mm. NOT a placement.</text>' % (L["option"], H))
    out.append('<text x="12" y="42" font-size="12" fill="#444" font-family="Helvetica, Arial, sans-serif">blue = under-board blocks (height in mm), grey dots = through-hole joints of top-side parts, circles = screw posts 7 mm / rests 4 mm, brown = bottom-layer buses, green = bottom ground returns, small squares = via fields, pink hatch = rail bands (trimmed: parts to 5 mm allowed), orange = tunnel roof (12.7 clear), grey = flat step (3.5 clear, no parts)</text>')
    out.append('<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#d66a9a" stroke-width="1"/></pattern></defs>')
    for r in O.rects:
        rect(r, fill="#ffffff", stroke="none")
    # enclosure zones under the band
    band = O.band
    rect((band[0], fp.UNDER_YB_MAX, band[2], band[3]), fill="#e4e4e4", stroke="none")
    text((band[0] + band[2]) / 2, (fp.UNDER_YB_MAX + band[3]) / 2, "flat step from Yb 43.9: 3.5 mm clear, no parts", 11, "#666")
    rect((57.4, 11.9, 116.6, fp.UNDER_YB_MAX), fill="#fde8c8", stroke="none")
    text(87.0, 40.0, "tunnel roof Xb 57.4..116.6 from Yb 11.9: 12.7 mm clear", 10, "#a05a00")
    for left in (False, True):
        pts = []
        for y in (0.0, fp.BAND_Y1):
            lo, hi = c5.band_x(y, left)
            pts.append((lo, y, hi))
        out.append('<polygon points="%s" fill="url(#h)" stroke="#d66a9a" stroke-width="0.6" opacity="0.7"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in ((pts[0][0], 0.0), (pts[0][2], 0.0), (pts[1][2], fp.BAND_Y1), (pts[1][0], fp.BAND_Y1))))
    out.append('<polygon points="%s" fill="none" stroke="#111" stroke-width="2"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in O.poly))
    # bottom copper
    for c in L.get("corridors", []):
        if c.get("layer") != "bottom":
            continue
        gnd = c.get("net") == "GND"
        for r in c["rects"]:
            rect((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), fill="#2e9e4f" if gnd else "#b5651d", opacity="0.45" if gnd else "0.6", stroke="none")
        r = c["rects"][len(c["rects"]) // 2]
        text((r["xb0"] + r["xb1"]) / 2, (r["yb0"] + r["yb1"]) / 2 - 0.6, c["id"], 9, "#3b2a12")
    for f in L.get("via_fields", []):
        rect((f["xb0"], f["yb0"], f["xb1"], f["yb1"]), fill="none", stroke="#2e9e4f" if f["net"] == "GND" else "#b5651d", stroke_width="1.2")
    # through-hole joints of top-side parts, soldered lead pads
    for p in P.values():
        if p.side != "top":
            continue
        for q in p.parts:
            for d in q["pads"]:
                if d["th"]:
                    rect(d["r"], fill="#9a9a9a", stroke="none", rx="3")
    for lp in L.get("lead_pads", []):
        for nm in ("plus", "minus"):
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f5c542" stroke="#8a6d00" stroke-width="1"/>' % (X(lp[nm][0]), Y(lp[nm][1]), lp["pad"] / 2 * S))
        text(lp["plus"][0], lp["plus"][1] + 3.2, "%s lead pads (+ at %.1f, %.1f)" % (lp["lead"], lp["plus"][0], lp["plus"][1]), 9, "#8a6d00")
    # under-board blocks
    for p in P.values():
        if p.side != "bottom":
            continue
        rect(p.box, fill="#b8d4f2", stroke="#1d4ed8", stroke_width="1.5", opacity="0.85")
        for q in p.parts:
            rect(q["r"], fill="none", stroke="#1d4ed8", stroke_width="0.5")
            if (q["r"][2] - q["r"][0]) * (q["r"][3] - q["r"][1]) > 9:
                text(q["cx"], q["cy"] - 0.5, q["ref"], 8, "#1e3a8a")
        text((p.box[0] + p.box[2]) / 2, p.box[3] - 2.2, "%s under, %.1f mm (%s)" % (p.id, p.mod["max_height"]["mm"], p.mod["max_height"]["part"]), 11, "#1e3a8a")
    for s in L.get("screws", []):
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#111" stroke-width="1.5"/>' % (X(s["xb"]), Y(s["yb"]), fp.SCREW_POST / 2 * S))
        text(s["xb"], s["yb"] - 0.6, s["id"], 9)
    for s in L.get("rests", []):
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#0f766e" stroke-width="1.5"/>' % (X(s["xb"]), Y(s["yb"]), fp.REST_D / 2 * S))
        text(s["xb"], s["yb"] - 0.6, s["id"], 8, "#0f766e")
    if L.get("star_ground"):
        text(L["star_ground"]["xb"], L["star_ground"]["yb"], "star ground", 9, "#15803d")
    for x in range(int(bb[0] // 10 * 10), int(bb[2]) + 1, 10):
        text(x, bb[3] + 2.0, "%d" % x, 9, "#555")
    for y in range(int(bb[1] // 10 * 10), int(bb[3]) + 1, 10):
        text(bb[0] - 3.5, y - 0.5, "%d" % y, 9, "#555")
    out.append("</svg>")
    f = os.path.join(fp.ROOT, "out", "floorplan_%s_bottom.svg" % L["option"])
    open(f, "w").write("\n".join(out))
    print("wrote", os.path.relpath(f, fp.ROOT))


if __name__ == "__main__":
    main()
