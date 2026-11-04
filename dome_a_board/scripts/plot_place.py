"""Plot the placement from build/place_geom.json (written by check_place.py) to PNG.

Draws the board outline, plate pockets, boss islands, gap pad and sheet regions, every
courtyard coloured by sheet with its reference, pads (THT outlined), and the ratsnest
(minimum spanning tree per net; GND and large rails drawn faint). Also prints the
ratsnest length per sheet, a rough wiring-length score to compare placements.

Usage: plot_place.py [--sheet NAME] [-o out.png]
   --sheet zooms to that sheet's region and draws only its nets plus the ones crossing it.
"""
import argparse
import json
import math
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
COLORS = {"power_in": "#d62728", "witty_out": "#9467bd", "mppt": "#ff7f0e", "starlink": "#1f77b4",
          "mcu": "#2ca02c", "board": "#555555"}
FAINT = {"GND", "PGND", "AGND", "VBUS", "VBAT", "+3V3"}


def mst(points):
    """Prim's algorithm: list of edges (i, j) and total length."""
    if len(points) < 2:
        return [], 0.0
    inside, edges, total = {0}, [], 0.0
    best = {i: (math.dist(points[0], points[i]), 0) for i in range(1, len(points))}
    while best:
        i = min(best, key=lambda k: best[k][0])
        d, j = best.pop(i)
        inside.add(i)
        edges.append((j, i))
        total += d
        for k in best:
            dk = math.dist(points[i], points[k])
            if dk < best[k][0]:
                best[k] = (dk, i)
    return edges, total


def short(net):
    return net.rsplit("/", 1)[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default="")
    ap.add_argument("-o", default="")
    args = ap.parse_args()
    data = json.loads((BUILD / "board.json").read_text())
    geom = json.loads((BUILD / "place_geom.json").read_text())
    bd = data["board"]
    W, H = bd["size_mm"]
    regions = {s: p["region"] for s, p in data.get("placement", {}).items() if "region" in p}

    fig, ax = plt.subplots(figsize=(14, 10) if not args.sheet else (12, 12), dpi=110)
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.5, ec="black"))
    for t in bd.get("tabs_mm", []):
        ax.add_patch(Rectangle((t["x"][0], t["y"][0]), t["x"][1] - t["x"][0], t["y"][1] - t["y"][0],
                               fill=False, lw=1.5, ec="black"))
    for p in bd.get("tht_pockets_mm", {}).values():
        ax.add_patch(Rectangle((p["x"][0], p["y"][0]), p["x"][1] - p["x"][0], p["y"][1] - p["y"][0],
                               fc="#e8f4ff", ec="#88aacc", lw=0.6, zorder=0))
    gp = bd.get("gap_pad_mm")
    if gp:
        ax.add_patch(Rectangle((gp["x"][0], gp["y"][0]), gp["x"][1] - gp["x"][0], gp["y"][1] - gp["y"][0],
                               fill=False, ec="#bbbbbb", ls=":", lw=0.8))
    for x, y in bd["mounting_holes_mm"]:
        ax.add_patch(Circle((x, y), bd.get("tht_boss_clearance_mm", 4), fc="#eeeeee", ec="#999999", lw=0.5))
    for s, ((x0, y0), (x1, y1)) in regions.items():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=COLORS.get(s, "k"), ls="--", lw=1.0))
        ax.text(x0 + 0.5, y0 + 1.2, s, color=COLORS.get(s, "k"), fontsize=8, alpha=0.7)

    netpts, totals = {}, {}
    for fp in geom:
        if fp["staged"] or fp["bottom"]:
            continue
        col = COLORS.get(fp["sheet"], "k")
        for poly in fp["courtyard"]:
            if len(poly) > 2:
                ax.add_patch(Polygon(poly, closed=True, fc=col, alpha=0.12, ec=col, lw=0.6))
        for pad in fp["pads"]:
            w, h = pad["w"], pad["h"]
            ax.add_patch(Rectangle((pad["at"][0] - w / 2, pad["at"][1] - h / 2), w, h, fc="#b08d3c",
                                   ec="black" if pad["tht"] else "none", lw=0.4, alpha=0.8))
            if pad["net"]:
                netpts.setdefault(pad["net"], []).append((tuple(pad["at"]), fp["sheet"]))
        fs = 5 if len(fp["pads"]) < 4 else 6.5
        ax.text(fp["at"][0], fp["at"][1], fp["ref"], ha="center", va="center", fontsize=fs, zorder=5)
    for fp in geom:
        if fp["bottom"] and not fp["staged"]:
            ax.plot(*fp["at"], marker="o", ms=2, color="#888888")
            for pad in fp["pads"]:
                if pad["net"]:
                    netpts.setdefault(pad["net"], []).append((tuple(pad["at"]), fp["sheet"]))

    for net, items in netpts.items():
        pts = [p for p, _ in items]
        sheets = {s for _, s in items}
        if args.sheet and args.sheet not in sheets:
            continue
        edges, total = mst(pts)
        for s in sheets:
            totals[s] = totals.get(s, 0.0) + total / len(sheets)
        faint = short(net) in FAINT
        for i, j in edges:
            ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], lw=0.3 if faint else 0.6,
                    color="#cccccc" if faint else "#3355ff", alpha=0.6 if faint else 0.8, zorder=4)

    if args.sheet and args.sheet in regions:
        (x0, y0), (x1, y1) = regions[args.sheet]
        ax.set_xlim(x0 - 6, x1 + 6)
        ax.set_ylim(y1 + 6, y0 - 6)
    else:
        ax.set_xlim(-4, W + 4)
        ax.set_ylim(H + 4, min([-4] + [t["y"][0] - 4 for t in bd.get("tabs_mm", [])]))
    ax.set_aspect("equal")
    ax.grid(True, lw=0.2)
    ax.set_title(f"Dome A placement{' - ' + args.sheet if args.sheet else ''} (board mm, y0 = rear)")
    out = Path(args.o) if args.o else ROOT / "out" / f"place_{args.sheet or 'board'}.png"
    out.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(out, bbox_inches="tight")
    print(f"plot_place: {out}")
    print("ratsnest length per sheet (mm): " + ", ".join(f"{s} {v:.0f}" for s, v in sorted(totals.items())))


if __name__ == "__main__":
    main()
