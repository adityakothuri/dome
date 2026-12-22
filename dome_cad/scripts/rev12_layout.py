"""Dome P1 rev12: rev11 + the rev12 production audit fixes (text-to-cad + scripts/audit_holes.py).

Source of truth: rev12/layout.json (a copy of rev11's with the Pi stack zone edited, a Pi SSD zone added, the sensor
vent hole enlarged, plus a "fixes12" block). Import this first: it imports rev11_layout (which patches rev10_layout and
layout_p1), re-points everything at rev12/layout.json and applies fixes12, so every rev10/rev11 builder, audit and
drawing helper builds rev12.

    import rev12_layout as R12   # first
"""
import json
from pathlib import Path

import rev11_layout as R11        # noqa: F401  (rev10 + rev11 patches first)
import rev10_layout as R
import layout_p1 as L
import layout_A_v41 as LA

ROOT = Path(__file__).resolve().parent.parent
J = json.loads((ROOT / "rev12" / "layout.json").read_text())
FIX = J["fixes"]          # rev11's block, unchanged
FIX12 = J["fixes12"]

# ---- re-point rev10_layout / rev11_layout at the rev12 table ----
R.J = J
R11.J = J
R.ZONES.clear()
for c in J["components"]:
    R.ZONES[c["name"]] = dict(zone=R._zone(c["zone"]), kind=c["kind"], item=c)
for w in J["wire_zones"]:
    R.ZONES[w["name"]] = dict(zone=R._zone(w["zone"]), kind="wire", item=w)
R.ZONES["sensor chamber (in the cover)"] = dict(zone=R._zone(J["sensor_chamber"]["outer"]), kind="printed_box", item=J["sensor_chamber"])
L.ZONES = {n: (*v["zone"], v["item"].get("part", v["item"].get("note", ""))) for n, v in R.ZONES.items()}
L.REV10 = J
R.SENSOR_VENT = J["sensor_vent"]
R11.SENSOR_VENT = R.SENSOR_VENT
SENSOR_VENT = R.SENSOR_VENT

# ---- fixes12 ----
# rear port holes sized for FDM (the port body zones grow with hole_r)
for pt in L.PORTS:
    pt["hole_r"] = FIX12["port_hole_r"][pt["name"]]
# well cover: M16 (blanked Ethernet) hole
for g in LA.GLANDS:
    if g["name"].startswith("M16"):
        g["hole_r"] = FIX12["well_cover_m16_hole_r"]
# cover screws: move the front pairs square to the diagonal wall and the tail pair forward (both sides, mirrored)
_moves = {}
for (x0, y0), (x1, y1) in FIX12["cover_screws"]["moves"]:
    _moves[(round(x0, 2), round(y0, 2))] = (x1, y1)
    _moves[(round(-x0, 2), round(y0, 2))] = (-x1, y1)
L.COVER_SCREWS = [_moves.get((round(x, 2), round(y, 2)), (x, y)) for x, y in L.COVER_SCREWS]
L.COVER_SCREWS += [tuple(p) for p in FIX12["cover_screws"].get("add", [])]     # tail-centre screw (K7)
COVER_RIBS = FIX12.get("cover_ribs")
L.STAND["bar_screws"] = tuple(_moves[(round(x, 2), round(y, 2))] for x, y in L.STAND["bar_screws"])
FRONT_SCREWS = [(x, y) for x, y in L.COVER_SCREWS if y > -60.0]        # under the hinge bar: no countersink
# Pi posts
PI_POSTS = FIX12["pi_posts"]
L.PI_POSTS = PI_POSTS["height"]
L.PI["t"] = (R.ZONES["Pi stack"]["zone"][5], R.ZONES["Pi stack"]["zone"][6])
PACK_CORNER_FILL = FIX12["pack_corner_fill"]
COVER_INSERT_DEPTH = R11.COVER_INSERT_DEPTH


def zone_h(name):
    return R.zone_h(name)


def item(name):
    return R.item(name)
