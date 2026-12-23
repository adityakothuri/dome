#!/usr/bin/env python3
"""Round 23 (3 Dec 2026): a CLEAR block drawing of one floorplan layout for the owner (not a check: scripts/floorplan_pack_v8.py is the check).
Board outline, every block with a plain-language label, connectors with their mating direction, screw posts (moved ones marked), power buses as
thin coloured strips by layer. Seen from the part side, Xb increasing to the LEFT (as every earlier drawing), Yb up.
  .venv/bin/python scripts/floorplan_final_svg.py state/placement/layout_V11_D96.json out/FINAL_floorplan.svg
Then:  qlmanage -t -s 2000 -o <dir> out/FINAL_floorplan.svg ; sips -c <h> <w> --cropOffset 0 0 <png> --out out/FINAL_floorplan.png"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import outline  # noqa: E402

NAMES = {
    "charger": "Solar charger (MPPT)", "pv": "PV protection", "conn_pv": "J201 PV in", "rail": "Charger rail parts",
    "ts2": "A2 NTC comparator", "adc": "NTC / Starlink ADC", "ntcP1": "Dock R NTC in", "ntc1": "A1 NTC", "ntc2": "A2 NTC", "ntcP2": "Dock L NTC in",
    "inP1": "Dock R fuse + crowbar", "in1": "Battery A1 fuse + crowbar", "in2": "Battery A2 fuse + crowbar", "inP2": "Dock L fuse + crowbar",
    "isoP1": "Dock R ideal-diode cell", "isoA1": "A1 ideal-diode cell", "isoA2": "A2 ideal-diode cell", "isoP2": "Dock L ideal-diode cell",
    "bar": "Bank bar: shunt, monitor", "switch": "Starlink switch", "conn_starlink": "J1201 Starlink out",
    "conn_dockR": "J401 dock R", "conn_battery": "J301 battery A1", "conn_battery2": "J321 battery A2", "conn_dockL": "J431 dock L",
    "conn_pi": "J1001 Pi harness", "pi": "Pi 5 V buck", "pisig": "Pi signal cluster", "audiomoth": "AudioMoth port", "button": "Panel button",
    "sht": "Humidity sensor", "chgpin": "Charger pins", "pvret": "pvret",
}
FILL = {"conn": "#f4c7c3", "in": "#f7d9a8", "iso": "#d9d2f0", "bar": "#c9b8ef", "charger": "#f6d0d6", "pv": "#f3e0b5", "pi": "#cfe8d8",
        "switch": "#f9d7ea", "rail": "#f2e3c4", "other": "#e6eef6"}
LAYER = {"top": "#d0473f", "bottom": "#2f6fb5", "inner": "#3c9a5f", "inner1": "#8a8a8a", "inner2": "#3c9a5f"}


def kind(i):
    if i.startswith("conn"):
        return "conn"
    for k in ("iso", "bar", "charger", "switch", "rail"):
        if i.startswith(k):
            return k
    if i in ("inP1", "in1", "in2", "inP2"):
        return "in"
    if i in ("pv",):
        return "pv"
    if i in ("pi", "pisig"):
        return "pi"
    return "other"


def main():
    src, dst = sys.argv[1], sys.argv[2]
    L = json.load(open(src))
    mods = fp.load_modules()
    O = outline.load(L)
    P = {pl["id"]: fp.Placed(pl, mods[pl["module"]]) for pl in L["modules"]}
    bb = O.bbox
    S = 6.0                              # px per mm
    M = 70.0                             # margin px
    X = lambda xb: M + (bb[2] - xb) * S  # Xb grows to the left
    Y = lambda yb: M + 60 + (bb[3] - yb) * S
    W = int((bb[2] - bb[0]) * S + 2 * M)
    H = int((bb[3] - bb[1]) * S + 2 * M + 150)
    CH = H                               # content height; the canvas is square so that qlmanage's square thumbnail keeps every edge
    W = H = max(W, H)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#ffffff"/>']
    D = L["board"]["h"]
    o.append('<text x="%d" y="40" font-size="30" font-weight="bold">Dome A core board: block floorplan, band depth D = %.0f mm (%s)</text>' % (M, D, L["option"]))
    o.append('<text x="%d" y="72" font-size="18" fill="#444">Seen from the part side. Xb grows to the left, Yb up; Yb 0 = band lower edge. Grid 10 mm. Arrows: where each plug comes from.</text>' % M)
    for r in O.rects:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#f3f3ee" stroke="none"/>' % (X(r[2]), Y(r[3]), (r[2] - r[0]) * S, (r[3] - r[1]) * S))
    for gx in range(int(bb[0] // 10) * 10, int(bb[2]) + 1, 10):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e2e2e2" stroke-width="0.6"/>' % (X(gx), Y(bb[3]), X(gx), Y(bb[1])))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#999" text-anchor="middle">%d</text>' % (X(gx), Y(bb[1]) + 16, gx))
    for gy in range(int(bb[1] // 10) * 10, int(bb[3]) + 1, 10):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e2e2e2" stroke-width="0.6"/>' % (X(bb[2]), Y(gy), X(bb[0]), Y(gy)))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#999" text-anchor="end">%d</text>' % (X(bb[2]) - 6, Y(gy) + 4, gy))
    # outline edges: draw each rect's border lightly, then the union looks right
    for r in O.rects:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#bbb" stroke-width="0.5"/>' % (X(r[2]), Y(r[3]), (r[2] - r[0]) * S, (r[3] - r[1]) * S))
    # buses (thin, under the blocks' labels)
    for c in L["corridors"]:
        if c.get("amps", 0) < 1.0 or c.get("net") == "GND":
            continue
        col = LAYER.get(c["layer"], "#999")
        for r in c["rects"]:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.18" stroke="%s" stroke-opacity="0.5" stroke-width="0.6"/>' % (
                X(r["xb1"]), Y(r["yb1"]), (r["xb1"] - r["xb0"]) * S, (r["yb1"] - r["yb0"]) * S, col, col))
    # blocks
    for i, p in P.items():
        b = p.box
        k = kind(i)
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.85" stroke="#333" stroke-width="1.2"/>' % (X(b[2]), Y(b[3]), (b[2] - b[0]) * S, (b[3] - b[1]) * S, FILL[k]))
    for i, p in P.items():
        b = p.box
        name = NAMES.get(i, i)
        w, h = (b[2] - b[0]) * S, (b[3] - b[1]) * S
        cx, cy = X((b[0] + b[2]) / 2), Y((b[1] + b[3]) / 2)
        fs = 15 if min(w, h) > 60 else 12
        vertical = h > 1.6 * w and w < 90
        words = name.split(" ")
        lines, cur = [], ""
        lim = max(6, int((h if vertical else w) / (fs * 0.55)))
        for wd in words:
            if len(cur) + len(wd) + 1 > lim and cur:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        tr = ' transform="rotate(-90 %.1f %.1f)"' % (cx, cy) if vertical else ""
        for n, ln in enumerate(lines):
            dy = (n - (len(lines) - 1) / 2) * (fs + 2)
            o.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="middle" dominant-baseline="middle" font-weight="bold" fill="#111"%s>%s</text>' % (cx, cy + dy, fs, tr, ln.replace("&", "&amp;")))
    # connectors: mating arrows
    for i, p in P.items():
        if not (i.startswith("conn") and p.face and p.out):
            continue
        fx, fy = X(p.face[0]), Y(p.face[1])
        ax, ay = fx - p.out[0] * 34, fy - p.out[1] * 34      # the plug comes from outside the face: screen x = -Xb, screen y = -Yb
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="3" marker-end="url(#ar)"/>' % (ax, ay, fx, fy))
    o.insert(2, '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#c0392b"/></marker></defs>')
    # posts
    for s in L["screws"]:
        moved = s.get("moved_mm", 0) and s["moved_mm"] > 1e-6
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" stroke="%s" stroke-width="2"/>' % (X(s["xb"]), Y(s["yb"]), 3.5 * S, "#d35400" if moved else "#222"))
        o.append('<text x="%.1f" y="%.1f" font-size="14" font-weight="bold" text-anchor="middle" dominant-baseline="middle" fill="%s">%s</text>' % (X(s["xb"]), Y(s["yb"]), "#d35400" if moved else "#222", s["id"]))
    for r in L.get("rests", []):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#16a085" stroke-width="1.5" stroke-dasharray="4 3"/>' % (X(r["xb"]), Y(r["yb"]), 2.0 * S))
    # legend
    ly = CH - 70
    o.append('<text x="%d" y="%d" font-size="15">Bus strips: <tspan fill="%s" font-weight="bold">top copper</tspan>, <tspan fill="%s" font-weight="bold">bottom copper</tspan>, <tspan fill="%s" font-weight="bold">inner 2</tspan> (1 A or more; ground returns not drawn). Circles: screw posts (orange = moved from the envelope position); dashed green: board rests.</text>' % (M, ly, LAYER["top"], LAYER["bottom"], LAYER["inner"]))
    o.append('<text x="%d" y="%d" font-size="15">Red arrows: plug direction at each board connector. Source: %s; check: scripts/floorplan_pack_v11.py (out/%s_check.txt).</text>' % (M, ly + 24, os.path.relpath(src, fp.ROOT) if hasattr(fp, "ROOT") else src, os.path.basename(src).replace("layout_", "").replace(".json", "")))
    o.append("</svg>")
    open(dst, "w").write("\n".join(o))
    print("wrote %s (%d x %d px, content height %d px: crop the PNG to %.4f of its height)" % (dst, W, H, CH, CH / H))


if __name__ == "__main__":
    main()
