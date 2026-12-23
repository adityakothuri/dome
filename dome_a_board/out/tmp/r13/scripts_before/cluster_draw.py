#!/usr/bin/env python3
"""Draw the placement modules: out/modules/<name>.svg (10 px per mm) and out/modules/all.svg (all modules
side by side at one scale, with their bounding box sizes).

  .venv/bin/python scripts/cluster_draw.py

Courtyards are filled by body height (see the legend), bodies drawn as an inner outline, DNP parts dashed,
ports as arrows with net name and current, hot loops as red outlines through the part centres, keep-outs hatched.
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "modules")
S = 10.0  # px per mm
PAD = 14.0  # mm of margin around a module for arrows and labels
BANDS = [(0.0, "#e8e8e8", "pads only"), (1.3, "#cfe3f7", "to 1.3"), (2.8, "#a9d3a5", "to 2.8"), (5.0, "#f6e08a", "to 5.0"),
         (9.0, "#f3b061", "to 9.0"), (99.0, "#e2696b", "over 9.0 mm")]


def colour(h):
    for lim, c, _ in BANDS:
        if h <= lim:
            return c
    return BANDS[-1][1]


def dims(p, body=False):
    w, l = (p["w"], p["l"]) if body else (p["courtyard_w"], p["courtyard_l"])
    return (w, l) if p["rot"] % 180 == 0 else (l, w)


def draw_module(m, ox, oy, scale, maxlab=200):
    """Return SVG fragments for one module with its lower-left corner at (ox, oy) px (y up from oy)."""
    bb = m["bounding_box"]
    X = lambda x: ox + x * scale
    Y = lambda y: oy - y * scale
    o = []
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#ffffff" stroke="#333" stroke-width="1.2" stroke-dasharray="6 3"/>'
             % (X(0), Y(bb["h"]), bb["w"] * scale, bb["h"] * scale))
    for k in m.get("keepouts", []):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#hatch)" stroke="#888" stroke-width="0.8"><title>%s</title></rect>'
                 % (X(k["x0"]), Y(k["y1"]), (k["x1"] - k["x0"]) * scale, (k["y1"] - k["y0"]) * scale, k["what"]))
        o.append('<text x="%.1f" y="%.1f" font-size="%.1f" fill="#555">%s</text>'
                 % (X(k["x0"]) + 2, Y(k["y1"]) + 0.9 * scale, 0.8 * scale, k["what"][:int((k["x1"] - k["x0"]) * 2.4) + 4]))
    for p in m["parts"]:
        w, l = dims(p)
        bw, bl = dims(p, True)
        dash = ' stroke-dasharray="3 2"' if p.get("dnp") else ""
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#444" stroke-width="0.6"%s><title>%s %s h %.2f mm: %s</title></rect>'
                 % (X(p["x"] - w / 2), Y(p["y"] + l / 2), w * scale, l * scale, colour(p["h"]), dash,
                    p["ref"], p["part"].replace("&", "and").replace("<", "").replace('"', ""), p["h"],
                    p["why"].replace("&", "and").replace("<", "").replace('"', "")))
        if min(bw, bl) * scale > 12:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#777" stroke-width="0.5"/>'
                     % (X(p["x"] - bw / 2), Y(p["y"] + bl / 2), bw * scale, bl * scale))
        fs = max(0.55, min(1.4, min(w / max(len(p["ref"]), 1) * 1.5, l * 0.75))) * scale
        if w < l and w < 2.2:
            o.append('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="middle" transform="rotate(-90 %.1f %.1f)" fill="#111">%s</text>'
                     % (X(p["x"]), Y(p["y"]) + fs * 0.35, min(1.2 * scale, l / max(len(p["ref"]), 1) * 1.5 * scale), X(p["x"]), Y(p["y"]), p["ref"]))
        else:
            o.append('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="middle" fill="#111">%s</text>'
                     % (X(p["x"]), Y(p["y"]) + fs * 0.35, fs, p["ref"]))
        if p["h"] > 5.0 and min(w, l) > 5:
            o.append('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="middle" fill="#333">%.1f mm</text>'
                     % (X(p["x"]), Y(p["y"]) + fs * 0.35 + 1.3 * scale, 0.9 * scale, p["h"]))
    pos = {p["ref"]: (p["x"], p["y"]) for p in m["parts"]}
    for lp in m.get("hot_loops", []):
        pts = " ".join("%.1f,%.1f" % (X(pos[r][0]), Y(pos[r][1])) for r in lp["parts"] if r in pos)
        o.append('<polygon points="%s" fill="#ff0000" fill-opacity="0.10" stroke="#d00000" stroke-width="1.6"><title>%s: %.0f mm2</title></polygon>'
                 % (pts, lp["name"], lp["estimated_loop_area_mm2"]))
    for i, p in enumerate(m.get("ports", [])):
        dx, dy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[p["side_of_box"][-2] if p["side_of_box"].startswith("inside") else p["side_of_box"]]   # fourth round: a port standing AT a pad is drawn with the arrow of the edge its lane runs to
        a = 4.5
        x1, y1 = X(p["x"]), Y(p["y"])
        x2, y2 = X(p["x"] + dx * a), Y(p["y"] + dy * a)
        big = (p.get("current_A") or 0) >= 3
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" marker-start="url(#dot)" marker-end="url(#arr)"/>'
                 % (x1, y1, x2, y2, "#0b57a4" if big else "#555", 2.4 if big else 1.2))
        lab = p["net"][:maxlab] + (" %g A" % p["current_A"] if p.get("current_A") else "")
        if dx:
            o.append('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="%s" fill="#0b3d75">%s</text>'
                     % (x2 + dx * 4, y2 + 3, 0.95 * scale, "start" if dx > 0 else "end", lab))
        else:
            tx, ty = x2 + 3, (y2 - 6 if dy > 0 else y2 + 6)
            o.append('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="%s" fill="#0b3d75" transform="rotate(-90 %.1f %.1f)">%s</text>'
                     % (tx, ty, 0.95 * scale, "start" if dy > 0 else "end", tx, ty, lab))
    return o


DEFS = ('<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="8" stroke="#bbb" stroke-width="2"/></pattern>'
        '<marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#0b57a4"/></marker>'
        '<marker id="dot" markerWidth="6" markerHeight="6" refX="3" refY="3"><circle cx="3" cy="3" r="2.2" fill="#0b57a4"/></marker></defs>')


def legend(x, y, scale):
    o = ['<text x="%.1f" y="%.1f" font-size="12" fill="#222">body height:</text>' % (x, y)]
    cx = x + 80
    for lim, c, name in BANDS:
        o.append('<rect x="%.1f" y="%.1f" width="16" height="12" fill="%s" stroke="#444" stroke-width="0.5"/>' % (cx, y - 10, c))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#222">%s</text>' % (cx + 20, y, name))
        cx += 30 + 7 * len(name)
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#222">dashed outline = bounding box; dashed part = not fitted; red = hot loop; blue arrow = port (thick: 3 A or more); hatched = keep-out</text>'
             % (x, y + 16))
    return o


def title_of(m):
    bb = m["bounding_box"]
    return "%s   %.1f x %.1f mm = %.0f mm2, max height %.1f mm (%s)" % (
        m["module"], bb["w"], bb["h"], bb["area_mm2"], m["max_height"]["mm"], m["max_height"]["part"])


def main():
    os.makedirs(OUT, exist_ok=True)
    mods = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "state", "placement", "modules", "*.json")))]
    for m in mods:
        bb = m["bounding_box"]
        W, H = (bb["w"] + 2 * PAD) * S, (bb["h"] + 2 * PAD) * S + 50
        o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H),
             DEFS, '<rect width="100%" height="100%" fill="#fafafa"/>',
             '<text x="12" y="22" font-size="15" fill="#111">%s</text>' % title_of(m),
             '<text x="12" y="40" font-size="12" fill="#444">%s. 10 px per mm.</text>' % m["title"].replace("&", "and")]
        o += draw_module(m, PAD * S, 50 + (bb["h"] + PAD) * S, S)
        o += legend(12, H - 24, S)
        o.append("</svg>")
        open(os.path.join(OUT, m["module"] + ".svg"), "w").write("\n".join(o))
    # one sheet, shelf-packed
    s = 4.0
    gap, sheet_w = 44.0, 640.0  # mm
    x = y = gap
    rowh = 0.0
    place = []
    for m in sorted(mods, key=lambda m: -m["bounding_box"]["h"]):
        bb = m["bounding_box"]
        if x + bb["w"] + gap > sheet_w and x > gap:
            x, y, rowh = gap, y + rowh + gap, 0.0
        place.append((m, x, y))
        x += bb["w"] + gap
        rowh = max(rowh, bb["h"])
    total_h = y + rowh + gap
    W, H = sheet_w * s, total_h * s + 70
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H),
         DEFS, '<rect width="100%" height="100%" fill="#fafafa"/>',
         '<text x="12" y="22" font-size="16" fill="#111">Dome A placement modules, all at %.0f px per mm (variants _a / _b are alternatives)</text>' % s]
    for m, mx, my in place:
        bb = m["bounding_box"]
        o += draw_module(m, mx * s, 40 + (my + bb["h"]) * s, s, 22)
        o.append('<text x="%.1f" y="%.1f" font-size="12" fill="#111">%s</text>' % (mx * s, 40 + my * s - 22, m["module"]))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#444">%.1f x %.1f mm, %.0f mm2, h %.1f</text>'
                 % (mx * s, 40 + my * s - 9, bb["w"], bb["h"], bb["area_mm2"], m["max_height"]["mm"]))
    o += legend(12, H - 24, s)
    o.append("</svg>")
    open(os.path.join(OUT, "all.svg"), "w").write("\n".join(o))
    print("drew %d modules to %s" % (len(mods), OUT))


if __name__ == "__main__":
    main()
