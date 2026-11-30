#!/usr/bin/env python3
"""Candidate floorplan for the 174 x 45.5 mm outline (CAD_SYNC exchanges 13, 14; NOT approved).

Frame from the enclosure session: stand behind the dish, look at the part side. Xb 0 = the board's
RIGHT-hand end, 174 = left end; Yb 0 = lower long edge (the connector edge), 45.5 = top long edge.
The drawing is as seen (Xb grows to the left). Checks: regions inside the board, no overlap, no
region or connector over a screw keep-out, need <= area, connectors inside their plug-room stretch.
Writes out/floorplan_candidate.svg and state/floorplan_candidate.md.
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 174.0, 45.5
# plug-room stretches on the lower edge (exchange 14)
STRETCH = [("channel R", 0, 23.6, True), ("over the Pi", 23.6, 79.6, True), ("gap", 79.6, 82.6, False),
           ("battery, no plugs", 82.6, 153.6, False), ("channel L", 153.6, 174, True)]
# connectors: name, x0, x1, set-back of header face, body depth, part
CONN = [
    ("Dock R", 1.5, 6.9, 3.5, 12.8, "Mini-Fit Jr 2 ckt 39-30-1020"),
    ("PV", 9.0, 22.8, 3.5, 12.8, "Mini-Fit Jr 2x3 39-30-1060"),
    ("Pi harness", 26.0, 50.7, 7.0, 12.3, "Micro-Fit 14 ckt 43045-1401"),
    ("Spare 1", 53.0, 59.7, 0.5, 12.3, "Micro-Fit 2 ckt 43045-0200"),
    ("Spare 2", 61.5, 68.2, 0.5, 12.3, "Micro-Fit 2 ckt 43045-0200"),
    ("Starlink", 69.9, 79.6, 0.5, 12.3, "Micro-Fit 2x2 43045-0400"),
    ("Battery A", 155.0, 164.6, 3.5, 12.8, "Mini-Fit Jr 2x2 39-30-1040"),
    ("Dock L", 166.5, 171.9, 3.5, 12.8, "Mini-Fit Jr 2 ckt 39-30-1020"),
]
# regions: id, name, x0, x1, y0, y1, colour, need mm2 (estimate, connectors excluded), contents
R = [
    ("PV", "B2 PV protection", 7, 14, 17, 45.5, "#f4d9a0", 190, "PV fuse, 54 V TVS, reverse FET, gate zener"),
    ("AON", "B7 always-on 3.3 V", 14, 24, 17, 31, "#cfe8c4", 130, "diode-OR, LM5163, inductor"),
    ("CHGI", "B1 charger input capacitors", 14, 24, 31, 45.5, "#f2b8b8", 140, "12 mm input polymers (outside the pedestal), input sense resistor"),
    ("PI5V", "B10 Pi 5 V", 24, 40, 21, 45.5, "#f2b8b8", 320, "TPS56837, inductor, ideal-diode FET, link; directly behind the Pi header"),
    ("CHG", "B1 MPPT charger", 40, 77, 21, 45.5, "#f2b8b8", 760, "BQ25756, 4 FETs, 10 uH inductor, output capacitors, battery sense resistor"),
    ("SL", "B12 30 V boost", 77, 102, 21, 45.5, "#f2b8b8", 600, "LM5123, 2 FETs, inductor, output capacitors, selector link"),
    ("SLSW", "B12 Starlink input switch", 85, 102, 3, 21, "#f2b8b8", 300, "LM74910, 2 FETs, sense resistor, output TVS near the header"),
    ("SP", "B13 spare outputs", 102, 112, 4, 40, "#d8d8d8", 280, "2 x TPS16630, buffer, freewheel diodes"),
    ("MCU", "B8 MCU, B9 RTC", 112, 124, 4, 40, "#b8d4f2", 400, "RP2350B, flash, crystal, core regulator, supervisor"),
    ("MCU2", "B9, B14 to B18", 124, 148, 4, 18, "#b8d4f2", 330, "coin cell, small top-entry headers (env, AudioMoth, button, NTC, Pi USB), vertical service USB-C, buttons, LED"),
    ("P1", "B4 port for dock R", 124, 138, 18, 45.5, "#f7e7a6", 270, "switch FETs, shunt, sense, trip (its TVS sits at the Dock R header; bus run to it on an inner layer)"),
    ("P2", "B4 port for dock L", 138, 152, 18, 45.5, "#f7e7a6", 270, "same circuit; header in channel L"),
    ("HUB", "B3, B5, B6 battery hub", 152, 167, 17, 45.5, "#e0c8f0", 400, "fuse holder, input stage, bank shunt + INA228, load disconnect"),
    ("SHT", "B15 box humidity sensor", 167, 173, 30, 39, "#cfe8c4", 30, "SHT40 behind slots, away from heat"),
]
SCREW = [("H1", 3.5, 42), ("H2", 107, 43.5), ("H3", 170.5, 42.5), ("H4", 81.1, 16.5), ("H5", 151.5, 3.5), ("H6", 3.5, 20)]
SCREW_R = 3.25
REST = [(16, 19), (38, 21.5), (56, 15), (65, 15), (75, 15), (160, 18.5), (169, 18.5)]
HOT = (24, 102, 21, 45.5)          # pedestal zone asked for
TALL = [("fuse", 153, 160, 20, 36)]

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
    area = (r[3] - r[2]) * (r[5] - r[4])
    if r[7] > area: errs.append(f"{r[0]}: need {r[7]} > area {area:.0f}")

S = 7
def X(x): return 30 + (W - x) * S
def Y(y): return 60 + (H - y) * S
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(60 + W * S)}" height="{int(60 + H * S + 420)}" font-family="Helvetica,Arial,sans-serif" font-size="12">',
     '<rect width="100%" height="100%" fill="white"/>',
     f'<text x="30" y="24" font-size="15" font-weight="bold">Dome A core board, CANDIDATE floorplan 174 x 45.5 mm (not approved)</text>',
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
(ROOT / "out/floorplan_candidate.svg").write_text("\n".join(o))

tot = sum((r[3] - r[2]) * (r[5] - r[4]) for r in R); need = sum(r[7] for r in R)
conn_a = sum((c[2] - c[1]) * (c[3] + c[4]) for c in CONN)
T = ["# Candidate floorplan, 174 x 45.5 mm outline", "",
     "Status: CANDIDATE. The outline is the enclosure session's proposal (CAD_SYNC exchanges 13 and 14) and is not approved by Adi. Generated by `scripts/floorplan_candidate.py`; drawing in `out/floorplan_candidate.svg`. Region needs are estimates from the old floorplan with connector area taken out.", "",
     "Frame: seen from behind the dish, part side. Xb 0 = right end, 174 = left end. Yb 0 = lower long edge (connectors), 45.5 = top edge.", "",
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
      "- Tall parts outside the pedestal: charger input capacitors (12.0 mm) in CHGI, fuse in its holder (up to 15.0 mm) in HUB, connectors (11.6 mm mated).", "",
      "## Power flow", "",
      "PV header (right end) -> PV protection -> charger (hot zone, top edge) -> bank bus along the top half of the board to the hub at the left end, where battery A, the bank shunt and the load disconnect sit. The load bus comes back from the hub to the boost and the Pi buck. Both runs are 60 to 110 mm long and carry up to about 12 A: they need a full-width pour on an inner layer, to be sized in `calcs/trace_widths` when the outline is approved.", "",
      "## Weak points of this arrangement", "",
      "- Port 1's switch sits 120 mm from its dock header (the header has to be in channel R). Its surge clamp stays at the header; the run is an inner-layer pour.",
      "- The spare-output switches are about 40 mm from their headers.",
      "- The hot zone runs 19 mm past the start of the battery stretch (Xb 82.6 to 102), but only in the top half of the board, 21 mm or more from the edge that faces the battery.",
      "- The charger and the hub are at opposite ends: the bank bus and the load bus both cross the middle of the board.",
      "", f"CHECK: {'PASS' if not errs else errs}"]
(ROOT / "state/floorplan_candidate.md").write_text("\n".join(T) + "\n")
print("\n".join(T[-1:])); print(f"regions {tot:.0f} mm2, need {need}, connectors {conn_a:.0f}")
sys.exit(1 if errs else 0)
