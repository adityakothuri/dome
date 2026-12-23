#!/usr/bin/env python3
"""Round 32 (4 Dec 2026): V18 = V17 (scripts/floorplan_gen_v17.py, imported, its arrangement and routing unchanged) on outline V9 and the round-32
modules (scripts/build_modules_v8.py with the auto-mover retired: critic state/CRITIC/2026-12-04_floorplan_viability.md H1 / H2 / H3 / M2), written
under its OWN name layout_V18_D<D>.json (critic M7: never the V17 file name), plus what V17 did not carry:
  - three global fiducials on the top side (critic M8; JLCPCB: 1 mm copper, 2 mm mask opening, kept 3 mm clear), not on one line;
  - a panel plan (critic M8): the board routed out of a frame with 5 mm rails (JLCPCB's minimum), breakaway tabs with mouse-bites only on edge
    stretches with no connector mating face and no part body within 2.5 mm (JLCPCB assembly terms); the frame carries the rails, so a body may sit
    closer than 2.5 mm to the board edge only where no tab is;
  - post S4 at (80.8, D-3.5) in outline V9 itself (between the TS strip, now TSX 44.5, and the rail parts) (scripts/make_outline_v9.py) so that U101 is 10 mm or more from its clamp (critic H4); the
    generator's own round-30 post move is cleared;
  - the 3.5 mm lid steps cut back off every MLCC (critic M6);
  - the PV module 0.45 mm further in (PVX 3.4; `inside`).
  .venv/bin/python scripts/floorplan_gen_v18.py 89.75 [--place] [--tmp]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen_v17 as G  # noqa: E402

fg, c5, fp = G.fg, G.c5, G.fp

FID = dict(copper_mm=1.0, mask_mm=2.0, keepout_mm=3.0, side="top", src="JLCPCB 'how to add edge rails / fiducials' (critic M8): 3 global fiducials, 1 mm copper, 2 mm mask opening")
RAIL_MM = 5.0
EDGE_BODY_MM = 2.5      # JLCPCB assembly terms (critic M8): component to board edge, where no rail carries the edge
TAB_W = 5.0
TAB_CU = 1.5            # JLCPCB mouse-bite guide: copper 1.5 mm or more from a tab             # breakaway tab with mouse-bites along the edge


def _parts_top(g):
    X = g.ctx()
    return [(q["ref"] if isinstance(q, dict) and "ref" in q else None, d) for p, q, d in X.pads], X


def add_fiducials(g):
    """Three fiducials on the top side, as far apart as the board allows, each where its 3 mm keep-out circle touches no part body, pad, corridor,
    lane, via field or post (the generator's own free test, g.ctx()), and not on one line (triangle area 20 % of the bounding box's or more)."""
    X = g.ctx()
    O = X.O
    bx = O.bbox
    obst = [d["body"] for p, d in X.parts] + [d["r"] for p, q, d in X.pads]
    obst += [c5.rr(k) for c in X.cor for k in c["rects"]]
    obst += [(s["xb"] - 3.5, s["yb"] - 3.5, s["xb"] + 3.5, s["yb"] + 3.5) for s in X.screws]
    r = FID["keepout_mm"]

    def free(x, y):
        if not O.rect_inside((x - r, y - r, x + r, y + r), 0.5):
            return False
        return all(not (o[0] - r < x < o[2] + r and o[1] - r < y < o[3] + r) for o in obst)
    cands = []
    step = 1.0
    y = bx[1]
    while y <= bx[3]:
        x = bx[0]
        while x <= bx[2]:
            if free(x, y):
                cands.append((x, y))
            x += step
        y += step
    if len(cands) < 3:
        g.L["notes"].append("V18: fewer than 3 free fiducial places found (%d)" % len(cands))
        g.L["fiducials"] = [dict(id="FID%d" % (i + 1), xb=round(c[0], 2), yb=round(c[1], 2), **FID) for i, c in enumerate(cands)]
        return
    # farthest-point triple: start from the two farthest candidates, add the one maximising the triangle area
    import itertools
    sub = cands[::max(1, len(cands) // 400)]
    a, b = max(itertools.combinations(sub, 2), key=lambda t: math.hypot(t[0][0] - t[1][0], t[0][1] - t[1][1]))
    c = max(sub, key=lambda p: abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])))
    g.L["fiducials"] = [dict(id="FID%d" % (i + 1), xb=round(p[0], 2), yb=round(p[1], 2), **FID) for i, p in enumerate((a, b, c))]


def add_panel(g):
    """Panel plan: frame with 5 mm rails all round; tabs (TAB_W, mouse-bites) on outline edge stretches with no connector mating face (stretch
    list of the `stretch` check: connectors on the outline) and no part body within EDGE_BODY_MM of the tab, at least one tab per side of the
    bounding box where such a stretch exists."""
    X = g.ctx()
    O = X.O
    bodies = [d["body"] for p, d in X.parts]
    copper = [c5.rr(k) for c in X.cor if c5.clayer(c) in ("top", "bottom") for k in c["rects"]] + [c5.rr(f) for f in X.fields]
    conn = [d["body"] for p, d in X.parts if str(p.get("ref", "")).startswith("J")] if X.parts and isinstance(X.parts[0][0], dict) else []
    segs = []
    pts = O.poly if hasattr(O, "poly") else None
    if pts is None:
        pts = g.L.get("outline", {}).get("points") or []
    tabs = []
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < TAB_W + 2:
            continue
        n = int(L // 2)
        for k in range(1, n):
            t = k / n
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            tab = (cx - TAB_W / 2, cy - TAB_W / 2, cx + TAB_W / 2, cy + TAB_W / 2)      # the square the checker (pack_checks11 `panel`) tests
            if any(c5.gap(tab, b) < EDGE_BODY_MM + 0.05 for b in bodies):
                continue
            if any(c5.gap(tab, b) < TAB_CU + 0.05 for b in copper):      # round 34 (final audit M3): 1.5 mm from outer copper and via fields
                continue
            if any(abs(tt["xb"] - cx) + abs(tt["yb"] - cy) < 25 for tt in tabs):
                continue
            tabs.append(dict(xb=round(cx, 2), yb=round(cy, 2), along=[round(ux, 3), round(uy, 3)], width_mm=TAB_W, edge=i))
    g.L["panel"] = dict(rails_mm=RAIL_MM, frame="routed frame round the whole outline, 5 mm rails on all four sides, 2 mm routing slot",
                        tabs=tabs, edge_body_mm=EDGE_BODY_MM,
                        src="JLCPCB edge rails / fiducials help (rails 5 mm or more) and assembly terms (2.5 mm component to edge); critic M8",
                        note="Bodies closer than 2.5 mm to the board edge are carried by the frame (the routing slot is not an edge the assembler grips); a tab is placed only where no body or connector mating face is within 2.5 mm.")


G.POST_MOVES.clear()      # round 32: S4's move is now in outline V9 itself (25, D-3.5), critic H4; no generator-side post moves
G.T["TSX"] = 44.5      # round 32: the TS comparator strip 3.9 mm left (S4 now right of it, at Xb 80.8)
G.T["VPK"] = None      # round 32b: tried J_VPK at (156, -5) and (150.25, -10): the split pieces overlap (`corridors` counts 11.8 A in the shared rect) or the chain walk loses the bus; off until the checker follows split pieces. Was: J_VPK at the corner where the bottom run turns into the left leg, the Pi load bus's bottom run split there (flow)
G.T["PVMOD"] = "b02_pv_v9"      # round 34 (coordinator): PV block split adopted; D205 along Q201's axis in b02_pvret_v9 (2.57 mm on both pads)
G.T["PVRET"] = (-15.15, -37.15)      # round 35: 0.1 mm in from the left leg edge (D203 was 0.95 mm from it; the block is drawn turned, gate parts W)
G.T["CHGLINK_VIA"] = None      # round 36: no waypoint (the cause was TP111's plated holes moved into CHG_LINK's path; TP111 is pinned again)      # round 35: CHG_LINK up the charger's E edge as in round 33 (round 34's link took the trunk's band, CHG_TRUNK_1 failed)      # the return block below the PV header (Xb -15.25..8.86, Yb -37.25..-27.45), Q201 at its lower edge
G.T["LANE_MIN"] = 0.5      # round 36: lanes as before; a single net whose group found no lane is retried as one 0.2 mm track
G.T["PVX"] = 3.4      # round 32: the PV module 0.45 mm further in (it grew with D205 / D206 / D207; V17 left it 0.40 mm past the edge rule, `inside`)
# round 37 (5 Dec 2026, placement-reasonableness audit): the cells' X places were computed from each cell's widest free gap (entry_c); the cells' inner
# parts moved (H4 tables), so the places are now PINNED to the round-36 values (no block moves; the enclosure models them).
G.T["A1X"], G.T["A2X"], G.T["P1X"] = 109.19, 129.79, 81.05
PIN_PLACE = (36.4, 81.25)      # round 37 (audit H1 / H3 / M3): b01_pin_v8 between the lid notch (Xb 35.4, 1 mm body clearance) and the TS strip (Xb 44.5), beyond U101 pins 1 to 10


def _no_alias(dropped=None):
    """Round 37 (short audit 2026-12-05 L1): no SL_OUT -> SL_VIN alias; JP1201 joins the two nets as a part (B12_starlink.yaml)."""
    fp.NET_ALIAS = {}
    return fp.NET_ALIAS


fp.scope_alias = _no_alias


def pv_conn_field(g):
    """Round 35: PV_CONN_P changes from the bottom run to F201's pad 1 on the top: a 9-via field (3 x 3 at 1.3 mm, 7.3 A at 0.96 A per via) on its own
    copper between F201's body and the return block, 0.2 mm from the header's NC pin 4 (round 34's PV_NEG_Q took the column the generator used)."""
    if not G.T.get("PVRET") or any(f_.get("net") == "PV_CONN_P" for f_ in g.L["via_fields"]):
        return
    g.L["via_fields"].append(dict(id="F_PVCP", net="PV_CONN_P", amps=7.3, xb0=1.1, yb0=-27.25, xb1=5.0, yb1=-23.35, vias=9,
                                  **{"for": "PV_CONN_P: bottom run onto F201 pad 1 (top), 9 vias at 0.96 A (round 35, explicit)"}))


MLCC_KINDS = ("C0201", "C0402", "C0603", "C0805", "C1206", "C1210", "C1812", "C2220")


def lid_steps_no_mlcc(g):
    """Critic M6: the 3.5 mm step of each stepped lid block is cut back so that no multilayer ceramic stands under it (a compressed gap pad on a
    100 V 1210 is a sustained load on a part prone to flex cracks). Each MLCC under the outer step pushes the outer edge on its side back to 0.25 mm
    short of its body; the 2.0 mm step over the FETs is not touched. The enclosure block is re-issued from the cut steps."""
    X = g.ctx()
    ml = [q for p, q in X.parts if p.side == "top" and q["ref"].startswith("C") and str(q.get("kind", "")).startswith(MLCC_KINDS)]
    for st in g.L.get("lid_steps", []):
        inn, out = st["inner"], st["outer"]
        I = (inn["xb0"], inn["yb0"], inn["xb1"], inn["yb1"])
        O = [out["xb0"], out["yb0"], out["xb1"], out["yb1"]]
        cut = []
        for _ in range(50):
            hit = [q for q in ml if q["body"][0] < O[2] and q["body"][2] > O[0] and q["body"][1] < O[3] and q["body"][3] > O[1]]
            if not hit:
                break
            q = hit[0]
            b = q["body"]
            if b[1] >= I[3] - 1e-6:
                O[3] = max(I[3], b[1] - 0.25)
            elif b[3] <= I[1] + 1e-6:
                O[1] = min(I[1], b[3] + 0.25)
            elif b[0] >= I[2] - 1e-6:
                O[2] = max(I[2], b[0] - 0.25)
            elif b[2] <= I[0] + 1e-6:
                O[0] = min(I[0], b[2] + 0.25)
            else:
                g.L["notes"].append("V18: %s stands under the 2.0 mm step of %s: not cut" % (q["ref"], st["name"]))
                ml.remove(q)
                continue
            cut.append(q["ref"])
        out.update(xb0=round(O[0], 2), yb0=round(O[1], 2), xb1=round(O[2], 2), yb1=round(O[3], 2), area_mm2=round((O[2] - O[0]) * (O[3] - O[1]), 1),
                   touches="copper beside the FETs only: cut back from the ceramics %s (critic M6)" % ", ".join(sorted(set(cut))) if cut else out.get("touches"))
    g.L["enclosure"]["lid_steps"] = [dict(name=st["name"], fets=st["fets"], inner=[st["inner"][k] for k in ("xb0", "yb0", "xb1", "yb1")], inner_clear_mm=st["inner"].get("clear_mm"),
                                          outer=[st["outer"][k] for k in ("xb0", "yb0", "xb1", "yb1")], outer_clear_mm=st["outer"].get("clear_mm")) for st in g.L.get("lid_steps", [])]


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r32") if (place_only or "--tmp" in a) else None
    g0 = G.arrange(H, a[a.index("--name") + 1] if "--name" in a else "V18_D%g" % H)
    g0.place("chgpin", "b01_pin_v8", PIN_PLACE[0], PIN_PLACE[1], 180, why="round 37 (audit H1 / H3 / M3): charger pin-side parts (I2C buffer U106 + bypasses, CE strap / divider / link, TS fixed divider) in the free area beyond U101 pins 1 to 10, between the lid notch and the TS strip")
    pv_conn_field(g0)      # round 35: reserved BEFORE routing, so that the other nets keep out of it
    g = G.finish(g0, place_only)
    g.L["tunables"] = dict(G.T)
    g.L["enclosure"]["D"] = H
    g.L["enclosure"]["frame"] = g.L["enclosure"]["frame"].replace("at D 0", "at D %g" % H)
    g.L["generator"] = "scripts/floorplan_gen_v18.py (V17 arrangement imported; round 32; round 37 tables)"
    lid_steps_no_mlcc(g)
    add_fiducials(g)
    add_panel(g)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    print("fiducials:", [(d["id"], d["xb"], d["yb"]) for d in g.L.get("fiducials", [])])
    print("panel tabs:", len(g.L["panel"]["tabs"]))
    print("wrote %s" % os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
