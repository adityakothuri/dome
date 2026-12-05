"""Render the Dome A floorplan (every placed part, pads, copper lanes, posts) as a PCB-style SVG, seen from the part side."""
import json, sys, html

d = json.load(open(sys.argv[1]))
out = sys.argv[2]

GROUPS = {
    "solar": ["conn_pv", "pv", "pvret"],
    "charger": ["charger", "ovp", "rail", "ts2", "chgpin"],
    "packs": ["inP1", "in1", "in2", "inP2", "isoP1", "isoA1", "isoA2", "isoP2", "conn_dockR", "conn_battery", "conn_battery2", "conn_dockL", "ntcP1", "ntc1", "ntc2", "ntcP2"],
    "bank": ["bar", "adc"],
    "starlink": ["switch", "conn_starlink"],
    "pi": ["pi", "pisig", "conn_pi"],
    "ui": ["button", "audiomoth"],
}
GOF = {m: g for g, ms in GROUPS.items() for m in ms}
LABELS = {  # module id -> silkscreen label on the zone
    "charger": "MPPT CHARGER", "pv": "SOLAR IN", "isoP1": "DOCK R", "isoA1": "PACK A1", "isoA2": "PACK A2", "isoP2": "DOCK L",
    "bar": "BANK BUS", "pi": "PI 5 V", "ovp": "OV", "audiomoth": "AUDIOMOTH",
}
CONN = {"J201": "PV IN", "J401": "DOCK R", "J301": "PACK A1", "J321": "PACK A2", "J431": "DOCK L", "J1201": "STARLINK", "J1001": "PI HARNESS"}


def X(xb):
    return -xb


def Y(yb):
    return -yb


def rect(r, **a):
    x0, y0, x1, y1 = r
    attrs = " ".join('%s="%s"' % (k.replace("_", "-"), v) for k, v in a.items())
    return '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" %s/>' % (X(x1), Y(y1), x1 - x0, y1 - y0, attrs)


xs = [p[0] for p in d["outline"]]
ys = [p[1] for p in d["outline"]]
pad = 12
vx0, vx1 = X(max(xs)) - pad, X(min(xs)) + pad
vy0, vy1 = Y(max(ys)) - pad, Y(min(ys)) + pad
W, H = vx1 - vx0, vy1 - vy0

o = []
o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" class="board-svg" role="img" aria-label="Dome A core board floorplan, part side">' % (vx0, vy0, W, H))
o.append("""<style>
.pcb{fill:#123d30;stroke:#0a261e;stroke-width:.4}
.cu-top{fill:#1d5a45}
.cu-in{fill:none}
.zone{fill:transparent;stroke:none;transition:fill .2s,stroke .2s}
.body{fill:#173f33;stroke:#e8efe9;stroke-width:.16;stroke-opacity:.55}
.tall .body{fill:#1f2a28;stroke-opacity:.8}
.padm{fill:#d7b46a}
.lbl{font:700 3.1px 'Space Grotesk',Arial,sans-serif;fill:#f4f7f2;letter-spacing:.35px;text-anchor:middle;dominant-baseline:middle;paint-order:stroke;stroke:#123d30;stroke-width:.9px;stroke-linejoin:round}
.lbl-s{font-size:2.3px}
.cl{font:600 2.1px 'JetBrains Mono',Menlo,monospace;fill:#f4f7f2;text-anchor:middle;dominant-baseline:middle;paint-order:stroke;stroke:#1f2a28;stroke-width:.7px;letter-spacing:.2px}
.fid-mask{fill:#0a261e}.fid{fill:#d7b46a}
.rest{fill:none;stroke:#7fd1b9;stroke-width:.35;stroke-dasharray:.8 .6}
.screw .ring{fill:#d7b46a}.screw .hole{fill:#0d1512}
.dim line{stroke:#8a9a93;stroke-width:.25}
.dt{font:500 3px 'Inter',Arial,sans-serif;fill:#8a9a93;text-anchor:middle;dominant-baseline:middle}
</style>""")
o.append('<defs><filter id="sh" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="0.8" stdDeviation="1.2" flood-color="#000" flood-opacity=".35"/></filter></defs>')
poly = " ".join("%.2f,%.2f" % (X(x), Y(y)) for x, y in d["outline"])
o.append('<polygon class="pcb" points="%s" filter="url(#sh)"/>' % poly)

# copper lanes (top = solid copper under mask, inner/bottom omitted from the part-side view except a faint hint)
o.append('<g class="cu">')
for c in d["corridors"]:
    lay = c.get("layer", "")
    cls = "cu-top" if lay == "top" else "cu-in"
    for r in c.get("rects", []):
        o.append(rect([r["xb0"], r["yb0"], r["xb1"], r["yb1"]], **{"class": cls}))
o.append("</g>")

# functional zones (hidden until toggled / hovered from the page)
mods = {m["id"]: m for m in d["modules"]}
o.append('<g class="zones">')
for mid, m in mods.items():
    g = GOF.get(mid)
    if not g:
        continue
    o.append(rect(m["box"], **{"class": "zone z-" + g, "data-group": g, "rx": "1.2"}))
o.append("</g>")

# parts: body outline in silk, pads in metal
o.append('<g class="parts">')
for p in sorted(d["parts"], key=lambda p: -(p["h"] or 0)):
    if p["side"] != "top":
        continue
    g = GOF.get(p["module"], "")
    tall = (p["h"] or 0) >= 5
    o.append('<g class="part%s" data-group="%s" data-ref="%s">' % (" tall" if tall else "", g, html.escape(p["ref"])))
    o.append(rect(p["body"], **{"class": "body"}))
    for q in p["pads"]:
        o.append(rect(q["r"], **{"class": "padm"}))
    o.append("</g>")
o.append("</g>")

# silkscreen zone labels
o.append('<g class="silk">')
for mid, txt in LABELS.items():
    if mid not in mods:
        continue
    x0, y0, x1, y1 = mods[mid]["box"]
    cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
    vertical = (x1 - x0) < 10
    if vertical:
        o.append('<text x="%.2f" y="%.2f" transform="rotate(-90 %.2f %.2f)" class="lbl lbl-s">%s</text>' % (cx, cy, cx, cy, txt))
    else:
        o.append('<text x="%.2f" y="%.2f" class="lbl">%s</text>' % (cx, cy, txt))
byref = {p["ref"]: p for p in d["parts"]}
for ref, txt in CONN.items():
    p = byref.get(ref)
    if not p:
        continue
    x0, y0, x1, y1 = p["body"]
    cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
    if (x1 - x0) < (y1 - y0):
        o.append('<text x="%.2f" y="%.2f" transform="rotate(-90 %.2f %.2f)" class="cl">%s</text>' % (cx, cy, cx, cy, txt))
    else:
        o.append('<text x="%.2f" y="%.2f" class="cl">%s</text>' % (cx, cy, txt))
o.append("</g>")

# fiducials, rests, screws
for f in d.get("fiducials", []):
    o.append('<circle class="fid-mask" cx="%.2f" cy="%.2f" r="1"/><circle class="fid" cx="%.2f" cy="%.2f" r="0.5"/>' % (X(f["xb"]), Y(f["yb"]), X(f["xb"]), Y(f["yb"])))
for r in d["rests"]:
    o.append('<circle class="rest" cx="%.2f" cy="%.2f" r="2"/>' % (X(r["xb"]), Y(r["yb"])))
for s in d["screws"]:
    cx, cy = X(s["xb"]), Y(s["yb"])
    o.append('<g class="screw"><circle class="ring" cx="%.2f" cy="%.2f" r="3.5"/><circle class="hole" cx="%.2f" cy="%.2f" r="1.7"/></g>' % (cx, cy, cx, cy))

# dimension lines
x_min, x_max, y_min, y_max = min(xs), max(xs), min(ys), max(ys)
yd = Y(y_min) + 6
o.append('<g class="dim"><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>' % (X(x_max), yd, X(x_min), yd))
o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>' % (X(x_max), yd - 1.5, X(x_max), yd + 1.5, X(x_min), yd - 1.5, X(x_min), yd + 1.5))
o.append('<text x="%.2f" y="%.2f" class="dt">%.0f mm</text>' % ((X(x_max) + X(x_min)) / 2, yd + 4, x_max - x_min))
xd = X(x_min) + 6
o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>' % (xd, Y(y_max), xd, Y(y_min)))
o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>' % (xd - 1.5, Y(y_max), xd + 1.5, Y(y_max), xd - 1.5, Y(y_min), xd + 1.5, Y(y_min)))
cy = (Y(y_max) + Y(y_min)) / 2
o.append('<text x="%.2f" y="%.2f" transform="rotate(90 %.2f %.2f)" class="dt">%.0f mm</text></g>' % (xd + 3.6, cy, xd + 3.6, cy, y_max - y_min))
o.append("</svg>")
open(out, "w").write("\n".join(o))
print("wrote", out, "viewBox", vx0, vy0, W, H, "bytes", sum(len(s) for s in o))
