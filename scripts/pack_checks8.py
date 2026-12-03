#!/usr/bin/env python3
"""Floorplan checker V8 (2 Dec 2026, round 21): V7c (scripts/pack_checks7.py, installed unchanged) for netlist V6 (DECISIONS D-029).

The ONLY change against V7c: the required small lanes of `floorplan_pack.SMALL_LANES` (check `corridors`) whose defining parts are no longer in the netlist are
not asked. A lane is dropped only when the part that makes it exist is absent from state/intent/*.yaml at run time (so the lane comes back by itself if
the part returns). Nothing else is touched: every limit, budget, chain, bus, width and current is V7c's (chains, pack table and diode FETs are already
derived from the netlist at run time by pack_checks7). No older checker file and no seeded-fault script is edited.

  lane      what V7c asks                                          defining parts (any one present keeps the lane)     V6 (D-029)
  AON_PV    PV_POS to the always-on buck's solar leg               U701 (always-on buck, B07)                          B07 removed
  AON_BAT   VBAT_SYS to the always-on buck's battery leg           U701                                                B07 removed
  3V3_AON   +3V3_AON from the always-on buck to the MCU            U701, U801 (RP2350B, B08)                           B07, B08 removed
  USB       USB pair, service socket to the MCU                    J1801 (service USB-C), U801                         B08 removed
  P1_SENSE  port 1 sense lines to the references / ADC and the MCU U402 (port-1 INA186), U401 (port-1 switch)          port switches removed (D-029 item 2)
  P2_SENSE  port 2 sense lines                                     U432, U431                                          same
  TS, 5V_AM unchanged (J101 / U101 and U1401 / +5V_PI are in V6)

  .venv/bin/python scripts/floorplan_pack_v8.py state/placement/layout_V9_D96.json
  .venv/bin/python scripts/floorplan_pack_v8.py --tables
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks7 as c7  # noqa: E402

VERSION = "V8 (2 Dec 2026, round 21: V7c + SMALL_LANES of removed blocks not asked)"
LANE_PARTS = {"AON_PV": ("U701",), "AON_BAT": ("U701",), "3V3_AON": ("U701", "U801"), "USB": ("J1801", "U801"),
              "P1_SENSE": ("U402", "U401"), "P2_SENSE": ("U432", "U431")}
_ORIG = list(fp.SMALL_LANES)
_DONE = {}


def netlist_refs():
    import yaml
    refs = set()
    for f in sorted(glob.glob(os.path.join(fp.ROOT, "state", "intent", "B*.yaml"))):
        d = yaml.safe_load(open(f)) or {}
        refs |= set((d.get("components") or {}).keys())
    return refs


def lane_table():
    refs = netlist_refs()
    rows = []
    for lid, what in _ORIG:
        parts = LANE_PARTS.get(lid)
        keep = parts is None or any(p in refs for p in parts)
        rows.append((lid, what, parts, keep))
    return rows


def install():
    if _DONE:
        return
    c7.install()
    rows = lane_table()
    fp.SMALL_LANES[:] = [(lid, what) for lid, what, parts, keep in rows if keep]
    _DONE["dropped"] = [(lid, parts) for lid, what, parts, keep in rows if not keep]
    old_check = fp.check

    def check(path, mods, show_ports=False):
        print("checker %s: V7c with %d required small lane(s) not asked because their defining parts are not in the netlist: %s" % (
            VERSION, len(_DONE["dropped"]), ", ".join("%s (%s absent)" % (lid, " / ".join(p)) for lid, p in _DONE["dropped"]) or "none"))
        return old_check(path, mods, show_ports)
    fp.check = check


def tables():
    out = ["checker %s" % VERSION, "required small lanes (floorplan_pack.SMALL_LANES) against the netlist at run time:"]
    for lid, what, parts, keep in lane_table():
        out.append("  %-9s %-6s %s%s" % (lid, "ASKED" if keep else "NOT ASKED", what, ("" if parts is None else "   (defining parts: %s)" % ", ".join(parts))))
    return out + [""] + c7.tables()
