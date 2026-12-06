#!/usr/bin/env python3
"""Round 38 (5 Dec 2026): one scripted repair of the V19 layout after generator run 2 (the round's generator-run limit was used up).

Cause (found by diffing layout_V18 / layout_V19): outline V10 extends the right leg below Yb -38, so the router drew PV_POS_G (the PV + gate feed
F201 -> R201 / R203, 0.5 mm) on the TOP layer round the lower end of the PV return block (Xb -6.25, Yb -38.5..-31) instead of V18's inner-2 run.
PV copper keeps 1.0 mm from foreign via fields, so Q201's 8-via GND return field G_Q201 (V18: Xb -6.3..-3.7, Yb -37.35..-32.15) found no place
(`returns` FAIL: 7.4 A with 0 vias next to Q201's GND pads).

Repair: PV_POS_G and G_Q201 are restored EXACTLY as in layout_V18_D89.75.json (round 37b, commit 266b4e4), where both passed every check. The checker
is then re-run on the patched file, which re-tests every clearance (pads, spacing, PV 1.0 mm, fields, under bus) against the V19 copper around them.
floorplan_gen_v19.py now reserves G_Q201 before routing (reserve_q201_field) so a later run gives the same result; that path has NOT been run.

  .venv/bin/python scripts/patch_v19_pvret.py state/placement/layout_V19_D89.75.json
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    path = sys.argv[1]
    L = json.load(open(path))
    R = json.load(open(os.path.join(ROOT, "state", "placement", "layout_V18_D89.75.json")))
    c18 = next(c for c in R["corridors"] if c["id"] == "PV_POS_G")
    f18 = next(f for f in R["via_fields"] if f["id"] == "G_Q201")
    L["corridors"] = [copy.deepcopy(c18) if c["id"] == "PV_POS_G" else c for c in L["corridors"]]
    L["via_fields"] = [f for f in L["via_fields"] if f["id"] != "G_Q201"] + [copy.deepcopy(f18)]
    L["notes"] = [n for n in L["notes"] if "plane return of Q201" not in n]
    L["notes"].append("round 38: PV_POS_G and G_Q201 restored from layout_V18_D89.75.json by scripts/patch_v19_pvret.py (the V10 leg let PV_POS_G take the top layer through G_Q201's place)")
    L["patched_by"] = "scripts/patch_v19_pvret.py (round 38)"
    json.dump(L, open(path, "w"), indent=1)
    print("patched %s: PV_POS_G -> %s %s, G_Q201 restored" % (path, c18["layer"], [(r["xb0"], r["yb0"], r["xb1"], r["yb1"]) for r in c18["rects"]]))


if __name__ == "__main__":
    main()
