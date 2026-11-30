#!/usr/bin/env python3
"""Floorplan for the 174 x 66.5 mm outline (enclosure D19, approved by Adi 29 Nov as recorded by the CAD session; CAD_SYNC exchange 17).

Frame from the enclosure session: stand behind the dish, look at the part side. Xb 0 = the board's
RIGHT-hand end, 174 = left end; Yb 0 = lower long edge (the connector edge), 45.5 = top long edge.
The drawing is as seen (Xb grows to the left). Checks: regions inside the board, no overlap, no
region or connector over a screw keep-out, need <= area, connectors inside their plug-room stretch.
Writes out/floorplan.svg and state/floorplan.md.
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
import json as _json
DATA_FILE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "state/floorplan_data.json"
_d = _json.loads(DATA_FILE.read_text())
OUT_TAG = "" if DATA_FILE.name == "floorplan_data.json" else "_" + DATA_FILE.stem.replace("floorplan_", "")
W, H = _d["board"]["w"], _d["board"]["h"]
STRETCH = [(t["name"], t["x0"], t["x1"], t["plugs"]) for t in _d["plug_stretches"]]
CONN = [(c["name"], c["x0"], c["x1"], c["set_back"], c["depth"], c["part"]) for c in _d["connectors"]]
R = [(r["id"], r["name"], r["x0"], r["x1"], r["y0"], r["y1"], r["colour"], r["need"], r["contents"]) for r in _d["regions"]]
SCREW = [(t["id"], t["x"], t["y"]) for t in _d["screws"]]
SCREW_R = _d["screw_keepout_r"]
LOW = [(k["x0"], k["x1"], k["y0"], k["y1"]) for k in _d["low_zones"]]
REST = [(t["x"], t["y"]) for t in _d["rests"]]
HOT = (_d["pedestal"]["x0"], _d["pedestal"]["x1"], _d["pedestal"]["y0"], _d["pedestal"]["y1"])
TALL = []

errs = []
def ov(a, b): return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]
boxes = [(r[0], (r[2], r[3], r[4], r[5])) for r in R]
for n, x0, x1, sb, d, part in CONN:
    boxes.append((n, (x0, x1, 0, sb + d)))
    st = [s for s in STRETCH if s[1] <= x0 and x1 <= s[2]]
    if not st or not st[0][3]: errs.append(f"{n} not inside one plug-room stretch")
for i, (na, a) in enumerate(boxes):
    if not (0 <= a[0] < a[1] <= W and 0 <= a[2] < a[3] <= H): errs.append(f"{na} outside the board")
    for nb, b in boxes[i + 1:]:
        if ov(a, b): errs.append(f"{na} overlaps {nb}")
    for sn, sx, sy in SCREW:
        if a[0] < sx + SCREW_R and sx - SCREW_R < a[1] and a[2] < sy + SCREW_R and sy - SCREW_R < a[3]:
            errs.append(f"{na} covers screw {sn}")
for r in R:
    for k in LOW:
        if ov((r[2], r[3], r[4], r[5]), k): errs.append(f"{r[0]} enters a lid-boss low zone")
    area = (r[3] - r[2]) * (r[5] - r[4])
    if r[7] > area: errs.append(f"{r[0]}: need {r[7]} > area {area:.0f}")

S = 7
def X(x): return 30 + (W - x) * S
def Y(y): return 60 + (H - y) * S
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(60 + W * S)}" height="{int(60 + H * S + 420)}" font-family="Helvetica,Arial,sans-serif" font-size="12">',
     '<rect width="100%" height="100%" fill="white"/>',
     f'<text x="30" y="24" font-size="15" font-weight="bold">Dome A core board, floorplan {W:g} x {H:g} mm: {_d["name"]}</text>',
     f'<text x="30" y="42">Part side, seen from behind the dish. Xb 0 is the right end. Lower edge = connector edge.</text>',
     f'<rect x="{X(W)}" y="{Y(H)}" width="{W * S}" height="{H * S}" fill="#fafafa" stroke="black" stroke-width="2"/>']
for rid, name, x0, x1, y0, y1, col, need, what in R:
    o.append(f'<rect x="{X(x1)}" y="{Y(y1)}" width="{(x1 - x0) * S}" height="{(y1 - y0) * S}" fill="{col}" fill-opacity="0.8" stroke="#555"/>')
    o.append(f'<text x="{X(x1) + 3}" y="{Y(y1) + 14}" font-weight="bold" font-size="11">{rid}</text>')
for n, x0, x1, sb, d, part in CONN:
    o.append(f'<rect x="{X(x1)}" y="{Y(sb + d)}" width="{(x1 - x0) * S}" height="{d * S}" fill="#333"/>')
    o.append(f'<rect x="{X(x1)}" y="{Y(sb)}" width="{(x1 - x0) * S}" height="{sb * S}" fill="#999" fill-opacity="0.5"/>')
    o.append(f'<text transform="translate({X(x1) + 11},{Y(sb + 1)}) rotate(-90)" fill="white" font-size="9">{n}</text>')
o.append(f'<rect x="{X(HOT[1])}" y="{Y(HOT[3])}" width="{(HOT[1] - HOT[0]) * S}" height="{(HOT[3] - HOT[2]) * S}" fill="none" stroke="#c00" stroke-width="2" stroke-dasharray="8 5"/>')
for k in LOW:
    o.append(f'<rect x="{X(k[1])}" y="{Y(k[3])}" width="{(k[1] - k[0]) * S}" height="{(k[3] - k[2]) * S}" fill="#888" fill-opacity="0.35" stroke="#444" stroke-dasharray="3 3"/>')
for sn, sx, sy in SCREW:
    o.append(f'<circle cx="{X(sx)}" cy="{Y(sy)}" r="{SCREW_R * S}" fill="white" stroke="black"/><circle cx="{X(sx)}" cy="{Y(sy)}" r="{1.6 * S}" fill="black"/>')
for rx, ry in REST:
    o.append(f'<circle cx="{X(rx)}" cy="{Y(ry)}" r="{2 * S}" fill="none" stroke="#06c" stroke-width="2"/>')
for n, a, b, ok in STRETCH:
    o.append(f'<line x1="{X(a)}" y1="{Y(0) + 8}" x2="{X(b)}" y2="{Y(0) + 8}" stroke="{"#0a0" if ok else "#c00"}" stroke-width="5"/>')
    o.append(f'<text x="{X(b) + 2}" y="{Y(0) + 26}" font-size="10">{n}</text>')
yy = Y(0) + 56
o.append(f'<text x="30" y="{yy}" fill="#c00">Dashed red: pedestal zone. Blue rings: rests under the board. Green / red bars: plug room / none.</text>')
for rid, name, x0, x1, y0, y1, col, need, what in R:
    yy += 18
    o.append(f'<rect x="30" y="{yy - 10}" width="12" height="12" fill="{col}" stroke="#555"/><text x="48" y="{yy}"><tspan font-weight="bold">{rid}</tspan> {name}: {what}</text>')
o.append('</svg>')
(ROOT / f"out/floorplan{OUT_TAG}.svg").write_text("\n".join(o))

tot = sum((r[3] - r[2]) * (r[5] - r[4]) for r in R); need = sum(r[7] for r in R)
conn_a = sum((c[2] - c[1]) * (c[3] + c[4]) for c in CONN)
T = [f"# Floorplan, {W:g} x {H:g} mm: {_d['name']}", "",
     "Status: WORKING OUTLINE. Adi said on 30 Nov that the board shape is not confirmed. All inputs are in `" + DATA_FILE.name + "`; a new shape is an edit of that file and a re-run. Generated by `scripts/floorplan.py`; drawing in `out/floorplan.svg`. Region needs are estimates with connector area taken out.", "",
     "Frame: seen from behind the dish, part side. Xb 0 = right end, 174 = left end. Yb 0 = lower long edge (connectors). Height: " + f"{_d['board']['height_over']} mm over the board, {_d['board']['height_under']} mm under it.", "",
     "## Connectors (all on the lower edge, right-angle, through-hole)", "",
     "| Connector | Part | Xb | Header face set back | Body to Yb |", "|---|---|---|---|---|"]
for n, x0, x1, sb, d, part in CONN:
    T.append(f"| {n} | {part} | {x0} to {x1} | {sb} mm | {sb + d:.1f} |")
T += ["", "## Regions", "", "| Region | Blocks | Xb | Yb | Area mm2 | Need mm2 | Fill | Contents |", "|---|---|---|---|---|---|---|---|"]
for rid, name, x0, x1, y0, y1, col, nd, what in R:
    a = (x1 - x0) * (y1 - y0)
    T.append(f"| {rid} | {name} | {x0} to {x1} | {y0} to {y1} | {a:.0f} | {nd} | {100 * nd / a:.0f} % | {what} |")
T += [f"| | **Total** | | | **{tot:.0f}** | **{need}** | {100 * need / tot:.0f} % | board {W * H:.0f} mm2, connectors and their set-back strips {conn_a:.0f} mm2 |", "",
      "## Screws, rests, heat", "",
      "- Screws M3, keep-out 6.5 mm: " + ", ".join(f"{n} ({x}, {y})" for n, x, y in SCREW) + ".",
      "- Rests under the board behind the plug groups: " + ", ".join(f"({x}, {y})" for x, y in REST) + ".",
      f"- Pedestal zone asked for: Xb {HOT[0]} to {HOT[1]}, Yb {HOT[2]} to {HOT[3]} (9.0 mm above the board; 7.5 over the charger and boost inductors; blocks to 2.0 over the FET groups; positions after placement).",
      "- Tall parts outside the pedestal: charger input capacitors (12.0 mm) in CHGI, fuse in its holder (up to 15.0 mm, 0.5 mm under the 15.5 mm limit: seated height must be measured) in HUB, connectors (11.6 mm mated).", "",
      "## Power flow", "",
      "PV header (right end) -> PV protection -> charger -> battery hub right beside it, with the battery A header directly below the hub. From the hub the load bus runs left along the board to the Pi buck (30 mm), the Starlink switch and boost (30 to 50 mm) and the spare switches (110 mm). Port 1 sits beside the PV block near its dock header; port 2 and the spare switches are at the left end by their headers, 110 mm of bus from the hub. The top 18 mm of the board (Yb 48 to 66.5) is left mostly free for these bus pours, test points and the fallback links.", "",
      "## Weak points of this arrangement", "",
      "- Port 2 is 110 mm of bank bus from the hub (7 A): a wide pour on the top band; drop to be sized in `calcs/trace_widths`.",
      "- Charger input capacitors (12 mm) sit above the hub, 20 mm from the charger's input FETs: the hot loop must close through ceramics at the FETs, the polymers are bulk only.",
      "- The PV block and port 1 share the right end with the dock and PV headers: 52 V and battery-voltage nets are neighbours there; creepage to be set in the rules.",
      "- No plug can leave the lower edge between Xb 98.5 and 145 (the Pi's sockets and the plugs that go into them), so both spare headers sit in bay L and the Starlink header ends 1.3 mm short of that band.",
      "- Seven screws: lower edge at Xb 56 and 122, top-middle (87, 63), and the lower-left one moved up to (170.5, 24) to make room in bay L. Grey hatched: lid-screw bosses over the top edge, parts under 1.4 mm only.",
      "", f"CHECK: {'PASS' if not errs else errs}"]
(ROOT / f"state/floorplan{OUT_TAG}.md").write_text("\n".join(T) + "\n")
print("\n".join(T[-1:])); print(f"regions {tot:.0f} mm2, need {need}, connectors {conn_a:.0f}")
sys.exit(1 if errs else 0)
