#!/usr/bin/env python3
"""Area and plug-edge budget of a candidate outline (state/placement/outline_L1.json). Files only. NOT a packing: it says what a packing would need.
  .venv/bin/python scripts/outline_budget.py
Figures: module boxes from state/placement/modules/*.json; fill reached by the last packed arrangement (layout_R5_min: boxes 77.2 % of the board)."""
import json
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = lambda n: json.load(open(os.path.join(ROOT, "state", "placement", "modules", n + ".json")))
box = lambda n: M(n)["bounding_box"]["w"] * M(n)["bounding_box"]["h"]
TOP = ["b01_charger_a", "b02_pv", "b03_hub", "b04_port", "b04_port", "b04_shared", "b07_aon", "b10_pi_a", "b11_pi_sig", "b12_boost_a", "b12_switch", "b15_sht40",
       "conn_battery", "conn_dock", "conn_dock", "conn_pi", "conn_pv", "conn_starlink", "ui_audiomoth", "ui_button", "ui_coin", "ui_usb"]
hub = M("b03_hub")
stage = [p for p in hub["parts"] if p["ref"][1:].lstrip("P")[:1] == "3" or p["ref"] == "J101"]      # refs 3xx = fuse + reverse-battery stage, J101 = NTC header
stage_cy = sum(p["courtyard_w"] * p["courtyard_l"] for p in stage)
fill_mod = hub["courtyard_area_sum_mm2"] / (hub["bounding_box"]["w"] * hub["bounding_box"]["h"])
second = stage_cy / fill_mod + box("conn_battery")
base = sum(box(n) for n in TOP)
FILL = 0.772
print("reduced scope, top boxes: %.0f mm2; MCU (under): %.0f mm2" % (base, box("b08_mcu")))
print("second battery-A copy: stage parts %d, courtyards %.0f mm2 -> about %.0f mm2 of box at the hub's fill (%.0f %%), + second header %.0f mm2 = %.0f mm2" % (len(stage), stage_cy, stage_cy / fill_mod, 100 * fill_mod, box("conn_battery"), second))
LEG = 43.0 * 60.0
under = ["b04_shared", "b11_pi_sig", "b07_aon"]
print("outline U1 (state/placement/outline_U1.json): band 174 x D, legs 43 x 60. D from AREA only (no shapes packed):")
for name, top in (("all on top", base + second), ("port references, Pi signals, always-on supply under a leg (1 A or less each)", base + second - sum(box(n) for n in under))):
    for f in (FILL, 0.80):
        need = top / f
        print("  %-76s fill %.0f %%: board %.0f mm2 -> D = %.1f (U, two legs), %.1f (one leg)" % (name, 100 * f, need, (need - 2 * LEG) / 174.0, (need - LEG) / 174.0))
print("what fits a 43 x 60 leg (1.5 mm of edge margin: 41.5 x 58.5), as drawn today:")
for n in ["b01_charger_a", "b03_hub", "b04_port", "b12_boost_a", "b12_switch", "b10_pi_a", "b02_pv", "b07_aon", "b04_shared", "b11_pi_sig", "ui_audiomoth", "b08_mcu"]:
    b = M(n)["bounding_box"]
    lo, hi = min(b["w"], b["h"]), max(b["w"], b["h"])
    print("  %-14s %5.1f x %5.1f  %4.0f mm2  %s  tallest %.1f mm" % (n, b["w"], b["h"], b["w"] * b["h"], "fits" if lo <= 41.5 and hi <= 58.5 else "DOES NOT FIT", M(n)["max_height"]["mm"]))
print("  one leg holds about %.0f mm2 of boxes at %.0f %% fill" % (LEG * FILL, 100 * FILL))
W = dict(pv=M("conn_pv")["bounding_box"]["w"], dock=M("conn_dock")["bounding_box"]["w"], pi=M("conn_pi")["bounding_box"]["w"], bat=M("conn_battery")["bounding_box"]["w"], sl=M("conn_starlink")["bounding_box"]["w"])
print("header widths, footprint courtyards (connectors.md body widths in brackets): PV %.2f (13.8), dock %.2f (5.4), Pi harness %.2f (24.7), battery A %.2f (9.6) x 2, Starlink %.2f (9.7); 1 mm between neighbours" % (W["pv"], W["dock"], W["pi"], W["bat"], W["sl"]))
for name, ln, hs in (("band lower edge Xb 27..98.5 (71.5): Pi + 2 battery + Starlink + 1 dock", 71.5, [W["pi"], W["bat"], W["bat"], W["sl"], W["dock"]]),
                     ("band lower edge (71.5): Pi + 2 battery + Starlink + BOTH docks", 71.5, [W["pi"], W["bat"], W["bat"], W["sl"], W["dock"], W["dock"]]),
                     ("band lower edge (71.5), dock leads SOLDERED: Pi + 2 battery + Starlink", 71.5, [W["pi"], W["bat"], W["bat"], W["sl"]]),
                     ("right short end, about 18: PV", 18.0, [W["pv"]]), ("left short end, about 18: one dock", 18.0, [W["dock"]])):
    use = sum(hs) + (len(hs) - 1) * 1.0
    print("  %-74s %.2f mm: %s by %.2f mm" % (name, use, "fits, spare" if use <= ln else "SHORT", abs(ln - use)))
print("soldered dock leads free 2 x %.0f mm2 of header courtyard and %.1f mm of edge. Pad size and strain-relief hole: NOT DERIVED (no wire or pad figure for the dock lead in state/datasheets)" % (box("conn_dock"), 2 * W["dock"] + 2))
