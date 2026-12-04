#!/usr/bin/env python3
"""Round 29: the owner drawing of scripts/floorplan_final_svg.py (untouched) for V17: the same drawing with labels for the V17 blocks (OV barrier
strip, two-comparator strip, cells with their shunts) and the V10 checker named in the caption. Run as floorplan_final_svg.py:
  .venv/bin/python scripts/floorplan_v17_svg.py state/placement/layout_V17_D88.25.json out/V17_floorplan.svg  out/V17_D88.25_check.txt
then qlmanage / sips as that script's docstring says."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "floorplan_final_svg.py")).read()
chk = sys.argv[3] if len(sys.argv) > 3 else "out/V17_check.txt"
old = "scripts/floorplan_pack_v9.py (out/V16b_D84_check.txt for V16b)"
assert old in src
src = src.replace(old, "scripts/floorplan_pack_v10.py (%s)" % chk)
ns = {"__name__": "floorplan_v17_svg", "__file__": os.path.join(HERE, "floorplan_final_svg.py")}
exec(compile(src, "floorplan_final_svg.py (V17 labels)", "exec"), ns)
ns["NAMES"].update({"ovp": "OV barrier", "ts2": "NTC comparators A1 + A2", "bar": "Bank bar: shunt, monitors", "adc": "ADC",
                    "isoP1": "Dock R cell + shunt", "isoA1": "A1 cell + shunt", "isoA2": "A2 cell + shunt", "isoP2": "Dock L cell + shunt"})
ns["main"]()
