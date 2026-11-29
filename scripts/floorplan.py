#!/usr/bin/env python3
"""Draw the floorplan to scale (out/floorplan.svg) and write the region table of state/floorplan.md.

Board frame from refs/pcb_envelope (CAD envelope v1): looking at the part side, Xb 0 = long edge by the
battery, Xb 70 = long edge by the wall and near dock, Yb 0 = short edge by the Pi row and port bay,
Yb 100 = short edge toward the Starlink exit. The drawing has Yb up. Checks: regions inside the board,
no two regions overlap, no region covers a boss keep-out, need <= area for every region.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
env = ROOT / "refs/pcb_envelope"
bosses = json.loads((env / "bosses.json").read_text())["bosses"]
heat = json.loads((env / "heat_path.json").read_text())
W, H = 70.0, 100.0

# id, name, x0, x1, y0, y1, colour, need_mm2 (estimate), what is in it
R = [
    ("PV", "B2 PV input", 0, 20, 0, 20, "#f4d9a0", 330, "PV header, 10 A fuse, 54 V TVS, low-side reverse FET, gate zener"),
    ("PI5V", "B10 Pi 5 V + B11 ID", 20, 48, 0, 23, "#f2b8b8", 470, "Pi harness header on the edge, TPS56837, inductor, ideal-diode FET, ID EEPROM, Pi-link isolator"),
    ("MCU", "B8 MCU, B9 RTC, B14, B16, B17, B18", 48, 70, 0, 20, "#b8d4f2", 400, "RP2350B, flash, crystal, RTC + coin cell under the board, reset supervisor, AudioMoth USB-C + switch on the edge, env and button headers on the Xb 70 edge, SHT40 in the corner behind slots, SWD pads"),
    ("MCU2", "B8 MCU (upper part), service USB-C", 50, 70, 28, 37, "#b8d4f2", 150, "vertical service USB-C, BOOTSEL/RUN buttons, status LED, test pads"),
    ("AON", "B7 always-on 3.3 V", 8, 20, 23, 37, "#cfe8c4", 130, "diode-OR, LM5163, inductor, solar-leg clamp"),
    ("CHG", "B1 MPPT charger", 20, 50, 24, 60, "#f2b8b8", 900, "BQ25756, 4 FETs, 10 uH inductor, input and output bulk, both sense resistors"),
    ("HUB", "B3 battery port, B5 monitor, B6 load disconnect", 0, 20, 38, 56, "#e0c8f0", 300, "battery header (vertical, on the Xb 0 edge), fuse, battery TVS, 1 mohm shunt + INA228, LM74502 + 2 FETs"),
    ("HUB2", "B3 / B6 (upper part)", 8, 16, 56, 66, "#e0c8f0", 70, "load-disconnect FETs, NTC header, bus test pads"),
    ("P1", "B4 port 1 (near dock)", 50, 70, 38, 62, "#f7e7a6", 300, "port header (vertical, Xb 70 edge), LM74502 + 2 FETs, shunt, sense amplifier, trip"),
    ("P2", "B4 port 2 (far dock)", 0, 18, 68, 92, "#f7e7a6", 300, "same circuit as port 1"),
    ("P2C", "B4 port 2 header", 8, 18, 92, 100, "#f7e7a6", 60, "port 2 header on the Yb 100 edge, clear of boss H3"),
    ("SL", "B12 Starlink switch + 30 V boost", 18, 52, 62, 100, "#f2b8b8", 1000, "LM74910 + 2 FETs + shunt, LM5123, 6.8 uH inductor, 2 FETs, output polymers, Starlink header on the Yb 100 edge"),
    ("SP", "B13 spare outputs x2", 52, 70, 64, 92, "#d8d8d8", 330, "2 x TPS16630, 2 headers (vertical, Xb 70 edge)"),
]
EDGE = [  # connector marks: name, x, y, w, h
    ("PV", 2, 0, 14, 5), ("Pi harness", 21, 0, 26, 6), ("AM USB-C", 49, 0, 9, 7),
    ("Battery A", 0, 42, 6, 16), ("Port 1", 64, 44, 6, 12), ("Port 2", 8.5, 94, 9, 6),
    ("Starlink", 20, 94, 13, 6), ("Spare 1", 65, 66, 5, 8), ("Spare 2", 65, 78, 5, 8),
    ("Env GH", 66, 9, 4, 5), ("Button GH", 66, 15, 4, 5), ("SHT40", 62, 1, 7, 6),
]

errs = []
def overlap(a, b):
    return a[2] < b[3] and b[2] < a[3] and a[4] < b[5] and b[4] < a[5]
for i, a in enumerate(R):
    if not (0 <= a[2] < a[3] <= W and 0 <= a[4] < a[5] <= H):
        errs.append(f"{a[0]} outside the board")
    area = (a[3] - a[2]) * (a[5] - a[4])
    if a[7] > area:
        errs.append(f"{a[0]}: need {a[7]} > area {area:.0f}")
    for b in R[i + 1:]:
        if overlap(a, b):
            errs.append(f"{a[0]} overlaps {b[0]}")
    for bo in bosses:
        r = bo["top_keepout_d"] / 2
        if a[2] - r < bo["xb"] < a[3] + r and a[4] - r < bo["yb"] < a[5] + r:
            if a[2] < bo["xb"] + r and bo["xb"] - r < a[3] and a[4] < bo["yb"] + r and bo["yb"] - r < a[5]:
                errs.append(f"{a[0]} covers boss {bo['id']} keep-out")

S = 8  # px per mm
def X(x): return 40 + x * S
def Y(y): return 40 + (H - y) * S
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(80 + W * S + 330)}" height="{int(80 + H * S)}" font-family="Helvetica,Arial,sans-serif" font-size="12">',
     '<rect width="100%" height="100%" fill="white"/>',
     f'<rect x="{X(0)}" y="{Y(H)}" width="{W * S}" height="{H * S}" fill="#fafafa" stroke="black" stroke-width="2"/>']
hz = [16, 54, 22, 100]
o.append(f'<rect x="{X(hz[0])}" y="{Y(hz[3])}" width="{(hz[1] - hz[0]) * S}" height="{(hz[3] - hz[2]) * S}" fill="none" stroke="#c00" stroke-width="2" stroke-dasharray="8 5"/>')
for rid, name, x0, x1, y0, y1, col, need, what in R:
    o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1 - x0) * S}" height="{(y1 - y0) * S}" fill="{col}" fill-opacity="0.75" stroke="#555"/>')
    o.append(f'<text x="{X(x0) + 4}" y="{Y(y1) + 15}" font-weight="bold">{rid}</text>')
for name, x, y, w, h in EDGE:
    o.append(f'<rect x="{X(x)}" y="{Y(y + h)}" width="{w * S}" height="{h * S}" fill="#333" fill-opacity="0.8"/>')
    o.append(f'<text x="{X(x) + 2}" y="{Y(y + h) + 11}" fill="white" font-size="9">{name}</text>')
for bo in bosses:
    o.append(f'<circle cx="{X(bo["xb"])}" cy="{Y(bo["yb"])}" r="{bo["top_keepout_d"] / 2 * S}" fill="white" stroke="black"/>')
    o.append(f'<circle cx="{X(bo["xb"])}" cy="{Y(bo["yb"])}" r="{1.6 * S}" fill="black"/>')
# power-flow arrows (centre to centre)
C = {r[0]: ((r[2] + r[3]) / 2, (r[4] + r[5]) / 2) for r in R}
o.append('<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#06c"/></marker></defs>')
for a, b in [("PV", "CHG"), ("CHG", "HUB"), ("HUB", "P1"), ("HUB2", "P2"), ("HUB2", "SL"), ("HUB", "PI5V"), ("SL", "SP")]:
    o.append(f'<line x1="{X(C[a][0])}" y1="{Y(C[a][1])}" x2="{X(C[b][0])}" y2="{Y(C[b][1])}" stroke="#06c" stroke-width="2.5" marker-end="url(#a)"/>')
lx = X(W) + 30
o.append(f'<text x="{lx}" y="55" font-size="14" font-weight="bold">Dome A core board, floorplan (70 x 100 mm)</text>')
o.append(f'<text x="{lx}" y="73">Part side, Yb up. Xb 0 (left) = battery edge.</text>')
o.append(f'<text x="{lx}" y="89" fill="#c00">Dashed red: heat spreader zone asked for</text>')
o.append(f'<text x="{lx}" y="105" fill="#06c">Blue arrows: power flow</text>')
yy = 130
for rid, name, x0, x1, y0, y1, col, need, what in R:
    o.append(f'<rect x="{lx}" y="{yy - 10}" width="12" height="12" fill="{col}" stroke="#555"/><text x="{lx + 18}" y="{yy}"><tspan font-weight="bold">{rid}</tspan> {name}</text>')
    yy += 18
o.append(f'<text x="{X(0)}" y="{Y(0) + 18}">Yb 0: Pi row / port bay</text><text x="{X(0)}" y="{Y(H) - 8}">Yb 100: toward Starlink exit</text>')
o.append('</svg>')
(ROOT / "out/floorplan.svg").write_text("\n".join(o))

tot = sum((r[3] - r[2]) * (r[5] - r[4]) for r in R)
T = ["| Region | Blocks | Xb (mm) | Yb (mm) | Area (mm2) | Need, estimate (mm2) | Fill | Contents |", "|---|---|---|---|---|---|---|---|"]
for rid, name, x0, x1, y0, y1, col, need, what in R:
    a = (x1 - x0) * (y1 - y0)
    T.append(f"| {rid} | {name} | {x0} to {x1} | {y0} to {y1} | {a:.0f} | {need} | {100 * need / a:.0f} % | {what} |")
T.append(f"| | **Total assigned** | | | **{tot:.0f}** of 7000 | **{sum(r[7] for r in R)}** | | rest is corridors, bosses and edge clearance |")
(ROOT / "state/floorplan_table.md").write_text("\n".join(T) + "\n")
print("\n".join(T))
print("CHECK:", "PASS" if not errs else errs)
sys.exit(1 if errs else 0)
