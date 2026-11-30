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
W, H = 174.0, 66.5
# plug room on the lower edge (CAD_SYNC exchange 16, 17): open bays either side of the Pi, plugs pass over the Pi
# except over its sockets
STRETCH = [("bay R (to Xb 28), then over the Pi", 0, 98.5, True), ("Pi sockets and their plugs: no plugs from this board", 98.5, 145, False), ("bay L", 145, 174, True)]
CONN = [
    ("Dock R", 8.5, 13.9, 3.5, 12.8, "Mini-Fit Jr 2 ckt 39-30-1020"),
    ("PV", 16.0, 29.8, 3.5, 12.8, "Mini-Fit Jr 2x3 39-30-1060"),
    ("Battery A", 32.0, 41.6, 3.5, 12.8, "Mini-Fit Jr 2x2 39-30-1040"),
    ("Pi harness", 60.5, 85.2, 7.0, 12.3, "Micro-Fit 14 ckt 43045-1401"),
    ("Starlink", 87.5, 97.2, 0.5, 12.3, "Micro-Fit 2x2 43045-0400"),
    ("Spare 1", 146.0, 152.7, 0.5, 12.3, "Micro-Fit 2 ckt 43045-0200"),
    ("Spare 2", 154.2, 160.9, 0.5, 12.3, "Micro-Fit 2 ckt 43045-0200"),
    ("Dock L", 163.0, 168.4, 3.5, 12.8, "Mini-Fit Jr 2 ckt 39-30-1020"),
]
R = [
    ("BTN", "B17 button header", 1, 8, 22, 30, "#b8d4f2", 30, "small top-entry header for the panel button and its LED (lead arrives at this end)"),
    ("PV", "B2 PV protection", 8, 24, 20, 37, "#f4d9a0", 190, "PV fuse, 54 V TVS, reverse FET, gate zener"),
    ("P1", "B4 port for dock R", 8, 24, 37, 56, "#f7e7a6", 270, "switch FETs, shunt, sense, trip; header 25 mm away"),
    ("CHGI", "B1 charger input capacitors", 24, 44, 46, 60, "#f2b8b8", 140, "12 mm input polymers (outside the pedestal), input sense resistor"),
    ("HUB", "B3, B5, B6 battery hub", 26, 46, 20, 46, "#e0c8f0", 400, "fuse holder, input stage, bank shunt + INA228, load disconnect; battery header directly below"),
    ("CHG", "B1 MPPT charger", 46, 74, 20, 49, "#f2b8b8", 760, "BQ25756, 4 FETs, 10 uH inductor, output capacitors, battery sense resistor"),
    ("AON", "B7 always-on 3.3 V", 46, 60, 49, 59, "#cfe8c4", 130, "diode-OR, LM5163, inductor"),
    ("PI5V", "B10 Pi 5 V", 74, 92, 20, 42, "#f2b8b8", 320, "TPS56837, inductor, ideal-diode FET, link; directly behind the Pi header"),
    ("SLSW", "B12 Starlink input switch", 74, 92, 42, 59, "#f2b8b8", 300, "LM74910, 2 FETs, sense resistor"),
    ("SL", "B12 30 V boost", 92, 118, 20, 46, "#f2b8b8", 600, "LM5123, 2 FETs, inductor, output capacitors, selector link, output TVS at the header"),
    ("MCU", "B8 MCU, B9 RTC", 120, 146, 20, 42, "#b8d4f2", 400, "RP2350B, flash, crystal, core regulator, supervisor"),
    ("MCU2", "B9, B14 to B18", 126, 144, 3, 20, "#b8d4f2", 300, "coin cell, small top-entry headers (env, AudioMoth, NTC x3, Pi USB), vertical service USB-C, buttons, LED"),
    ("SP", "B13 spare outputs", 148, 166, 20, 36, "#d8d8d8", 280, "2 x TPS16630, buffer, freewheel diodes; headers directly below"),
    ("P2", "B4 port for dock L", 148, 166, 36, 52, "#f7e7a6", 270, "same circuit as P1; header 20 mm away"),
    ("SHT", "B15 box humidity sensor", 152, 160, 54, 62, "#cfe8c4", 30, "SHT40 behind slots, far from the hot zone"),
]
SCREW = [("H1", 3.5, 3.5), ("H2", 170.5, 24), ("H3", 3.5, 63), ("H4", 170.5, 63), ("H5", 56, 3.5), ("H6", 122, 3.5), ("H7", 87, 63)]
# lid-screw bosses overhang the top edge (CAD_SYNC exchange 18): nothing taller than 1.4 mm here
LOW = [(44, 54, 59.5, 66.5), (120, 130, 59.5, 66.5)]
SCREW_R = 3.25
REST = [(11, 20), (23, 20), (37, 20), (73, 22), (92, 16), (149, 16), (158, 16), (166, 20)]
HOT = (46, 118, 20, 49)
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
     f'<text x="30" y="24" font-size="15" font-weight="bold">Dome A core board, floorplan 174 x 66.5 mm (for Gate 1)</text>',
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
(ROOT / "out/floorplan.svg").write_text("\n".join(o))

tot = sum((r[3] - r[2]) * (r[5] - r[4]) for r in R); need = sum(r[7] for r in R)
conn_a = sum((c[2] - c[1]) * (c[3] + c[4]) for c in CONN)
T = ["# Floorplan, 174 x 66.5 mm outline", "",
     "Status: PROPOSED for Gate 1. The outline is the enclosure's ground truth D19 (`~/dome/dome_cad/v2/state/DECISIONS.md`, approved by Adi 29 Nov; CAD_SYNC exchange 17). Generated by `scripts/floorplan_candidate.py`; drawing in `out/floorplan.svg`. Region needs are estimates with connector area taken out.", "",
     "Frame: seen from behind the dish, part side. Xb 0 = right end, 174 = left end. Yb 0 = lower long edge (connectors), 66.5 = top edge. Height: 15.5 mm over the board, 3.5 mm under it.", "",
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
(ROOT / "state/floorplan.md").write_text("\n".join(T) + "\n")
print("\n".join(T[-1:])); print(f"regions {tot:.0f} mm2, need {need}, connectors {conn_a:.0f}")
sys.exit(1 if errs else 0)
