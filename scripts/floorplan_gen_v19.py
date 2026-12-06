#!/usr/bin/env python3
"""Round 38 (5 Dec 2026): V19 = V18 round 37b (scripts/floorplan_gen_v18.py, imported: its arrangement, tables, tunables and routing unchanged) on
outline V10, the OWNER-APPROVED solid-U outline with 8 posts (scripts/make_outline_v10.py; DECISIONS D-080). No part and no block moves.
Written under its own name layout_V19_D<D>.json.

What differs from V18:
  - OUTLINE = state/placement/outline_V10.json (posts S13..S20 from the file; the rests are re-found by the same V17 / V18 rest functions, since
    the 5.6 mm post spacing and the outline test depend on the posts and the outline);
  - fiducials PINNED (owner-approved set): FID1 (185, -6) and FID3 (95, 65) as V18, FID2 from (-18, -3) (the V9 PV overhang, gone in V10) to
    (-12, -48); each is still tested with V18's free test (3 mm keep-out clear of bodies, pads, corridors, posts, inside the outline 0.5 mm);
  - the panel tabs are re-found on the new edges (V18's add_panel, unchanged).

  caffeinate -i .venv/bin/python scripts/floorplan_gen_v19.py 89.75 [--place] [--tmp]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen_v18 as G18  # noqa: E402

G = G18.G
fg, c5 = G18.fg, G18.c5
OUTLINE = "state/placement/outline_V10.json"
G.OUTLINE = OUTLINE      # read at call time by floorplan_gen_v17.arrange() and enclosure()
FIDS = (("FID1", 185.0, -6.0), ("FID2", -12.0, -48.0), ("FID3", 95.0, 65.0))      # owner-approved set (5 Dec 2026)


def pin_fiducials(g):
    X = g.ctx()
    O = X.O
    obst = [d["body"] for p, d in X.parts] + [d["r"] for p, q, d in X.pads]
    obst += [c5.rr(k) for c in X.cor for k in c["rects"]]
    obst += [(s["xb"] - 3.5, s["yb"] - 3.5, s["xb"] + 3.5, s["yb"] + 3.5) for s in X.screws]
    r = G18.FID["keepout_mm"]
    g.L["fiducials"] = []
    for fid, x, y in FIDS:
        ok = O.rect_inside((x - r, y - r, x + r, y + r), 0.5) and all(not (o[0] - r < x < o[2] + r and o[1] - r < y < o[3] + r) for o in obst)
        if not ok:
            g.L["notes"].append("V19: pinned fiducial %s at (%.1f, %.1f) is NOT free (V18 free test)" % (fid, x, y))
        g.L["fiducials"].append(dict(id=fid, xb=x, yb=y, **G18.FID))


def reserve_q201_field(g):
    """Round 38: Q201's GND return field at its V18 place, reserved BEFORE routing (as V18's pv_conn_field), so that PV_POS_G cannot take the top
    layer round the V10 leg through it (run 2 did; repaired by scripts/patch_v19_pvret.py). NOT yet exercised by a generator run."""
    if any(f_.get("id") == "G_Q201" for f_ in g.L["via_fields"]):
        return
    g.L["via_fields"].append({"id": "G_Q201", "net": "GND", "amps": 7.4, "xb0": -6.3, "yb0": -37.35, "xb1": -3.7, "yb1": -32.15, "vias": 8,
                              "for": "plane return of Q201 (7.4 A), reserved before routing at its V18 place (round 38)"})


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r38") if (place_only or "--tmp" in a) else None
    g0 = G.arrange(H, a[a.index("--name") + 1] if "--name" in a else "V19_D%g" % H)
    g0.place("chgpin", "b01_pin_v8", G18.PIN_PLACE[0], G18.PIN_PLACE[1], 180, why="round 37 (audit H1 / H3 / M3): charger pin-side parts (I2C buffer U106 + bypasses, CE strap / divider / link, TS fixed divider) in the free area beyond U101 pins 1 to 10, between the lid notch and the TS strip")
    G18.pv_conn_field(g0)
    reserve_q201_field(g0)
    g = G.finish(g0, place_only)
    g.L["tunables"] = dict(G.T)
    g.L["enclosure"]["D"] = H
    g.L["enclosure"]["frame"] = g.L["enclosure"]["frame"].replace("at D 0", "at D %g" % H)
    g.L["generator"] = "scripts/floorplan_gen_v19.py (V18 round 37b imported unchanged; outline V10, 8 posts, pinned fiducials; round 38)"
    G18.lid_steps_no_mlcc(g)
    pin_fiducials(g)
    G18.add_panel(g)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    print("posts:", [(s["id"], s["xb"], s["yb"]) for s in g.L["screws"]])
    print("rests:", [(r["id"], r["xb"], r["yb"], r.get("for")) for r in g.L["rests"]])
    print("fiducials:", [(d["id"], d["xb"], d["yb"]) for d in g.L.get("fiducials", [])])
    print("panel tabs:", len(g.L["panel"]["tabs"]))
    print("notes (V19):", [n for n in g.L["notes"] if "V19" in n])
    print("wrote %s" % os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
