#!/usr/bin/env python3
"""Round 10, after CAD_SYNC exchange 46: what the 45 mm screw-reach rule (floorplan_pack.SCREW_REACH) allows on outline S1.
  .venv/bin/python scripts/s1_reach.py > out/S1_reach.txt
UPPER BOUND, not a layout: a post is assumed at EVERY allowed place (the two bays beside the Pi and the row of three between the packs), so no real
screw pattern can reach further. A board point counts as reached when it is within 45 mm of an allowed post centre (the checker's `reach` test, 1 mm grid).
Box frame of state/placement/outline_S1.json. [calc]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402

S = json.load(open(os.path.join(fp.ROOT, "state", "placement", "outline_S1.json")))
R = fp.SCREW_REACH
KEEP = fp.SCREW_KEEP / 2        # head keep-out must lie on the board
POST = fp.SCREW_POST / 2        # post body must lie inside its bay
BOXES = 15107.0                 # out/S1_budget.txt section 2
EXTRA = [tuple(float(v) for v in t.split(",")) for t in os.environ.get("S1_EXTRA_POSTS", "").split(";") if t]      # what-if: more post places, "x,y;x,y" in the box frame
UNDER = 1258.0                  # MCU + port references + comparator strip (boxes)


def run(body_inside):
    sup = S["supports"]
    lim = S["box"]["board_limits"]
    X0, X1, Y1 = lim["x"][0], lim["x"][1], lim["top_edge_y_max"]
    m = POST if body_inside else 0.0
    zones = [(z[0] + m, z[1] + m, z[2] - m, z[3] - m) for z in sup["post_bays"]]
    zones = [(max(z[0], X0 + KEEP), z[1], min(z[2], X1 - KEEP), min(z[3], Y1 - KEEP)) for z in zones]
    pts = [tuple(p) for p in sup["post_row_between_packs"]] + EXTRA

    def reached(x, y):
        for z in zones:
            if math.hypot(max(z[0] - x, 0, x - z[2]), max(z[1] - y, 0, y - z[3])) <= R:
                return True
        return any(math.hypot(x - px, y - py) <= R for px, py in pts)
    # reached grid, 0.5 mm; then every rectangle (lower edge, top edge) on that grid: the widest X span reached everywhere
    G = 0.5
    nx, ny = int((X1 - X0) / G) + 1, int((Y1 - 2.0) / G) + 1
    grid = [[reached(X0 + i * G, 2.0 + j * G) for i in range(nx)] for j in range(ny)]
    best_any, best_top, rows = None, None, []
    for j1 in range(ny - 1, int(60 / G), -1):
        col = [True] * nx
        for j0 in range(j1, -1, -1):
            row = grid[j0]
            col = [c and r for c, r in zip(col, row)]
            if j1 - j0 < 40:
                continue
            a_, w, span = None, 0, (0, 0)
            for i, o in enumerate(col + [False]):
                if o and a_ is None:
                    a_ = i
                if not o and a_ is not None:
                    if i - 1 - a_ > w:
                        w, span = i - 1 - a_, (a_, i - 1)
                    a_ = None
            if w <= 0:
                break
            y0, y1 = 2.0 + j0 * G, 2.0 + j1 * G
            xa, xb = X0 + span[0] * G, X0 + span[1] * G
            rec = ((xb - xa) * (y1 - y0), xa, xb, y0, y1)
            if best_any is None or rec[0] > best_any[0]:
                best_any = rec
            if j1 == ny - 1 and (best_top is None or rec[0] > best_top[0]):
                best_top = rec
            if span[0] == 0 and span[1] >= nx - 2:
                rows.append(rec)
    full = max(rows) if rows else None
    return zones, pts, (best_any, best_top, full), (X0, X1, Y1)


def main():
    print("S1 screw reach, upper bound (scripts/s1_reach.py) [calc]. Reach limit %.0f mm; head keep-out %.2f mm inside the board." % (R, KEEP))
    post = S["pi_post_hole"]["rect"]
    if EXTRA:
        print("WHAT-IF: extra post places asked of the enclosure, NOT offered: %s" % ", ".join("(%.1f, %.1f)" % p for p in EXTRA))
    for body in (True, False):
        zones, pts, rows, (X0, X1, Y1) = run(body)
        print("\nPost centres allowed: %s; row between the packs %s. (%s)" % ("; ".join("X %.2f..%.2f, Y %.2f..%.2f" % (z[0], z[2], z[1], z[3]) for z in zones), ", ".join("(%.1f, %.0f)" % p for p in pts),
              "post body wholly inside its bay: the safe reading" if body else "post CENTRE anywhere in the bay: the most generous reading"))
        print("  board limits X %.1f..%.1f, top edge Y %.2f at most. Largest rectangles reached everywhere (0.5 mm grid; the Pi post notch is taken off the area):" % (X0, X1, Y1))
        print("  %-44s %-30s %9s %12s %14s" % ("case", "X span x Y span", "area mm2", "fill 1-sided", "fill, 3 under"))
        for name, rec in zip(("largest of any shape", "largest with the top edge at Y %.2f" % Y1, "largest over the full width"), rows):
            if rec is None:
                print("  %-44s none" % name)
                continue
            ar, xa, xb, y0, y1 = rec
            notch = max(0.0, min(xb, post[2] + 1) - max(xa, post[0] - 1)) * max(0.0, y1 - (post[1] - 1))
            ar -= notch
            print("  %-44s X %5.1f..%5.1f, Y %5.1f..%6.2f %9.0f %10.1f %% %12.1f %%" % (name, xa, xb, y0, y1, ar, 100 * BOXES / ar, 100 * (BOXES - UNDER) / ar))
    print("\nBoxes %.0f mm2 (reduced scope, two battery inputs, comparator; out/S1_budget.txt). 'fill, 3 under' = MCU, port references and comparator strip (%.0f mm2) under the board above Y 75." % (BOXES, UNDER))
    print("Fill reached by earlier layouts: 67 to 71 %% passed placement and FAILED wiring; 77 %% failed 8 checks (PACKING.md rounds 5 to 9).".replace("%%", "%"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
