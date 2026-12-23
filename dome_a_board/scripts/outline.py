#!/usr/bin/env python3
"""Board outline for the packing scripts (round 6): a rectilinear polygon given as disjoint rectangles, read from state/placement/outline_*.json.

A layout names its outline file (`outline_file`) and, where the file leaves the band depth open ("D"), its depth (`board.h`). A layout without one gets the
174 x H rectangle with the rules of rounds 2 to 5 (state/placement/outline_R97.json holds the same rules as a file: the proof that nothing changed).
File keys: rects [[x0, y0, x1, y1] ...] (disjoint; "D" = band depth), band [x0, y0, x1, y1], polygon (for the drawing), D_max / D_pref,
plug_edges [{id, side S | XMIN | XMAX (the way the plug leaves), at, from, to, room, allow [module keys] (absent = any)}], windows {module key: [from, to]},
screws_fixed / screw_alt / ninth_box (absent = the board side proposes its own pattern), under_zones [{rect, max_h, what}] (underside parts allowed there
up to max_h; elsewhere the old band rules), no_part_top / no_part_bottom [{rect, what}], neighbours [{id, rect, h, what}], vent [x, y], lead_points {ref: [x, y]}.
Round 11: "W" = the layout's board.w, usable wherever "D" is (rects, band, polygon, plug edge at / from / to). Keys of the 174 mm envelope, see Outline.env:
rail_bands {right: [a0, b0, a1, b1], y1, width}, vent [x, y], lead_points {ref: [x, y]}, pi_post [x, y, size], lead_zone [x0, x1, clear], stretches (bool);
"envelope": "none" = none of them exists (G1: leads arrive at the board edge nearest their header, the vent is at the edge nearest the sensor)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUG_ROOM = {"MINIFIT": 23.4, "MICROFIT_14": 26.75, "MICROFIT": 20.35}   # connectors.md section 13 "Front needed": Mini-Fit Jr RA 10.7 + 12.7; Micro-Fit RA 7.65 + 12.7 (19.1 for 14 circuits)


def default_dict(W, H):
    return dict(name="rect %.0f x %.0f (rules of rounds 2 to 5)" % (W, H), rects=[[0, 0, W, H]], band=[0, 0, W, H], polygon=[[0, 0], [W, 0], [W, H], [0, H]], D_max=97.0, D_pref=92.0,
                plug_edges=[dict(id="bay R", side="S", at=0, **{"from": 0.0, "to": 29.5}, room=59, allow=["conn_pv", "conn_dock:R"]),
                            dict(id="Pi SD end", side="S", at=0, **{"from": 29.5, "to": 39.0}, room=59, allow=["conn_dock:R"]),
                            dict(id="over the Pi", side="S", at=0, **{"from": 39.0, "to": 98.5}, room=59, allow=["conn_spare", "conn_pi", "conn_battery"]),
                            dict(id="Pi sockets: no plug", side="S", at=0, **{"from": 98.5, "to": 145.0}, room=0, allow=[]),
                            dict(id="bay L", side="S", at=0, **{"from": 145.0, "to": 174.0}, room=59, allow=["conn_dock:L", "conn_starlink"])],
                windows={"conn_battery": [84.0, 98.0]}, legacy=True)


class Outline:
    def __init__(self, d, D=None, W=None):
        self.d = d
        self.name = d.get("name", "?")
        self.D = D if D is not None else d.get("D")
        self.W = W      # round 11: an outline file may leave the width open too ("W" = the layout's board.w)
        def ev(v):
            # round 15: "D-8" / "D+2" / "W-3.5" = the depth or width less / plus a figure (outline V4: notches and top posts move with D)
            if isinstance(v, str) and v[:1] in ("D", "W"):
                return float(self.D if v[0] == "D" else self.W) + (float(v[1:]) if len(v) > 1 else 0.0)
            return float(v)
        self.ev = ev
        self.rects = [tuple(ev(v) for v in r) for r in d["rects"]]
        self.band = tuple(ev(v) for v in d["band"])
        self.poly = [(ev(x), ev(y)) for x, y in d.get("polygon", [])]
        self.bbox = (min(r[0] for r in self.rects), min(r[1] for r in self.rects), max(r[2] for r in self.rects), max(r[3] for r in self.rects))
        self.plug = [dict(e, **{k: ev(e[k]) for k in ("at", "from", "to") if k in e}) for e in d.get("plug_edges", [])]
        self.legacy = bool(d.get("legacy"))
        self.area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in self.rects)

    def env(self, key, default=None):
        """Round 11: things that belonged to the 174 mm envelope (rail bands, vent, lead arrival points, Pi post, lead zone, lower-edge stretches) are
        outline-file data. A file that names the key gives its own value (null = absent); a file with "envelope": "none" has none of them; every other
        outline (all files of rounds 6 to 10, and the default rectangle) keeps the figure the scripts had typed in."""
        if key in self.d:
            return self.d[key]
        if self.d.get("envelope") == "none":
            return None
        return default

    def edge_point(self, x, y):
        """Nearest point of the bounding rectangle's edge to (x, y) (plain rectangles: the nearest board edge)."""
        x0, y0, x1, y1 = self.bbox
        c = [(abs(x - x0), (x0, y)), (abs(x - x1), (x1, y)), (abs(y - y0), (x, y0)), (abs(y - y1), (x, y1))]
        return min(c, key=lambda t: t[0])[1]

    def cover(self, r):
        return sum(max(0.0, min(r[2], q[2]) - max(r[0], q[0])) * max(0.0, min(r[3], q[3]) - max(r[1], q[1])) for q in self.rects)

    def rect_inside(self, r, m=0.0):
        """True if rectangle r, grown by m on every side, lies wholly on the board."""
        q = (r[0] - m, r[1] - m, r[2] + m, r[3] + m)
        a = (q[2] - q[0]) * (q[3] - q[1])
        return a <= 0 or self.cover(q) >= a - 1e-6

    def pt_inside(self, x, y, m=0.0):
        e = max(m, 1e-4)
        return self.rect_inside((x - e, y - e, x + e, y + e))

    def over(self, r, m=0.0):
        """How far (mm) rectangle r grown by m reaches past the outline: 0 if inside (largest shrink of one side that brings it in is not computed: a bound)."""
        if self.rect_inside(r, m):
            return 0.0
        lo, hi = 0.0, 200.0
        for _ in range(24):
            mid = (lo + hi) / 2
            if self.rect_inside((r[0] + mid, r[1] + mid, r[2] - mid, r[3] - mid), m) or r[2] - r[0] <= 2 * mid or r[3] - r[1] <= 2 * mid:
                hi = mid
            else:
                lo = mid
        return hi

    def edge_dist(self, r):
        """Distance from rectangle r (inside the board) to the nearest outline edge."""
        lo, hi = 0.0, 300.0
        if not self.rect_inside(r, 0.0):
            return -1.0
        for _ in range(26):
            mid = (lo + hi) / 2
            if self.rect_inside(r, mid):
                lo = mid
            else:
                hi = mid
        return lo

    def under_zone(self, r):
        for z in self.d.get("under_zones", []):
            q = z["rect"]
            if r[0] >= q[0] - 1e-6 and r[1] >= q[1] - 1e-6 and r[2] <= q[2] + 1e-6 and r[3] <= q[3] + 1e-6:
                return z
        return None


def load(L, root=ROOT):
    W, H = L["board"]["w"], L["board"]["h"]
    f = os.environ.get("PACK_OUTLINE") or L.get("outline_file")
    if f:
        p = f if os.path.isabs(f) else os.path.join(root, f)
        return Outline(json.load(open(p)), D=H, W=W)
    return Outline(default_dict(W, H), D=H, W=W)
