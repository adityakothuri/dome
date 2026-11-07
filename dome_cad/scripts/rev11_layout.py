"""Dome P1 rev11: rev10 + the rev10 audit fixes (reports/rev10/audit/checkpoint2_report.md).

Source of truth: rev11/layout.json (a copy of rev10's with the component, zone, sensor-chamber and relay entries edited,
plus a "fixes" block for the rev9-table values rev10 inherited). Import this first: it imports rev10_layout (which
patches layout_p1 from rev10/layout.json), then re-applies everything from rev11/layout.json and the fixes block, so
every builder, audit and drawing helper of rev10 builds rev11.

    import rev11_layout as R11   # first
    R11.J, R11.FIX
"""
import copy
import json
from pathlib import Path

import rev10_layout as R          # noqa: F401  (rev10 patches first)
import layout_p1 as L
import layout_A_v41 as LA

ROOT = Path(__file__).resolve().parent.parent
J = json.loads((ROOT / "rev11" / "layout.json").read_text())
FIX = J["fixes"]

# ---- re-point rev10_layout at the rev11 table (same steps as rev10_layout.py) ----
R.J = J
R.ZONES.clear()
for c in J["components"]:
    R.ZONES[c["name"]] = dict(zone=R._zone(c["zone"]), kind=c["kind"], item=c)
for w in J["wire_zones"]:
    R.ZONES[w["name"]] = dict(zone=R._zone(w["zone"]), kind="wire", item=w)
R.ZONES["sensor chamber (in the cover)"] = dict(zone=R._zone(J["sensor_chamber"]["outer"]), kind="printed_box", item=J["sensor_chamber"])
p = J["plate"]
L.PLATE = dict(x=tuple(p["x"]), y=tuple(p["y"]), u=tuple(p["u"]), window=p["window_inset"], material=p["material"], spacers="none (no PCB)")
L.PCB_STANDOFFS = [tuple(h) for h in p["holes"]]
L.ZONES = {n: (*v["zone"], v["item"].get("part", v["item"].get("note", ""))) for n, v in R.ZONES.items()}
L.REV10 = J
L.MASS = dict(L.MASS, pi=next(c for c in J["components"] if c["name"] == "Pi stack")["mass_g"], pcb=0.0,
              harness=J["masses_g"]["harness_and_fuses"])
R.SENSOR_VENT = J["sensor_vent"]
SENSOR_VENT = R.SENSOR_VENT

# ---- fixes to the inherited rev9 / v41 tables ----
hw = FIX["hinge"]
L.STAND["hw"].update({k: (tuple(v) if isinstance(v, list) else v) for k, v in hw["hw"].items()})
L.STAND["hinge"] = tuple(hw["axis_y_n"])
L.STAND["fasteners"] = hw["fasteners"]
L.STAND["v_mid"] = L.STAND["hinge"][1] - (L.STAND["n0"] + L.STAND["t"] / 2)
L.STAND["reach"] = L.STAND["hinge"][0] - L.STAND["panel_y"][0] - L.STAND["edge_r"]
L.KICK_TILTS = tuple(FIX["kick_tilts"])
L.PROP_TILT = FIX["prop_tilt"]
L.STAND["phi"] = {t: L.stand_phi(t) for t in L.KICK_TILTS}
L.THUMB["insert_depth"] = FIX["pack_screw"]["insert_hole_depth"] - 0.5     # build cuts insert_depth + 1 from s_face - 0.5
L.THUMB["name"] = FIX["pack_screw"]["name"]
LA.GLANDS = [dict(g) for g in FIX["well_cover_glands"]]
COVER_INSERT_DEPTH = FIX["cover_insert_hole_depth"]


def zone_h(name):
    return R.zone_h(name)


def item(name):
    return R.item(name)
