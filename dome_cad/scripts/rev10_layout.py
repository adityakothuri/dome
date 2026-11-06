"""Dome P1 rev10: load rev10/layout.json (the single source of truth) on top of the unchanged rev9 table (layout_p1.py).

Import this before any rev9 builder or audit helper: it patches the layout_p1 module in place (ZONES, PLATE, the PCB-only
entries) so build_p1_cq, build_v53_cq's zone_solid and friends build the rev10 parts. Nothing here holds a dimension of
its own; every number comes from layout.json or from layout_p1.py.

    import rev10_layout as R   # first
    R.J            the parsed layout.json
    R.ZONES        name -> dict(zone=(x0, x1, y0, y1, ref, d0, d1), kind, item)   every placed volume
    R.zone_h(n)    the zone as an h-frame solid (build frame of build_A_v41_cq)
"""
import copy
import json
from pathlib import Path

import layout_p1 as L

ROOT = Path(__file__).resolve().parent.parent
J = json.loads((ROOT / "rev10" / "layout.json").read_text())
REV9_ZONES = copy.deepcopy(L.ZONES)
REV9_PLATE = copy.deepcopy(L.PLATE)


def _zone(z):
    if isinstance(z, str) and z.startswith("inherit:"):
        v = REV9_ZONES[z.split(":", 1)[1]]
        return tuple(v[:7])
    x0, x1, y0, y1, ref, d0, d1 = z
    return (float(x0), float(x1), float(y0), float(y1), ref, float(d0), float(d1))


ZONES = {}
for c in J["components"]:
    ZONES[c["name"]] = dict(zone=_zone(c["zone"]), kind=c["kind"], item=c)
for w in J["wire_zones"]:
    ZONES[w["name"]] = dict(zone=_zone(w["zone"]), kind="wire", item=w)
_sb = J["sensor_chamber"]
ZONES["sensor chamber (in the cover)"] = dict(zone=_zone(_sb["outer"]), kind="printed_box", item=_sb)

# ---------------- patch the rev9 table ----------------
p = J["plate"]
L.PLATE = dict(x=tuple(p["x"]), y=tuple(p["y"]), u=tuple(p["u"]), window=p["window_inset"], material=p["material"],
               spacers="none (no PCB)")
L.PCB_STANDOFFS = [tuple(h) for h in p["holes"]]          # plate holes (none for TEDx)
L.ZONES = {n: (*v["zone"], v["item"].get("part", v["item"].get("note", ""))) for n, v in ZONES.items()}
L.REV10 = J
L.MASS = dict(L.MASS, pi=next(c for c in J["components"] if c["name"] == "Pi stack")["mass_g"], pcb=0.0,
              harness=J["masses_g"]["harness_and_fuses"])
SENSOR_VENT = J["sensor_vent"]


def zone_h(name):
    """Zone as a solid in the h frame (vertical prism for 'u', box for 't')."""
    import build_v53_cq as B
    return B.zone_solid(*ZONES[name]["zone"])


def item(name):
    return ZONES[name]["item"]
