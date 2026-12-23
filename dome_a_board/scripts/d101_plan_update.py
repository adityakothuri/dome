"""D-101: write the session-12 part moves into state/placement_plan.json (x, y, rot from the board; a 'moves' entry
with the reason). Use: kipython scripts/d101_plan_update.py BOARD"""
import json, sys, os, pcbnew
NM = 1e6
MOVES = {
    "C148": "D-101: +1.29 mm x (CHG_OVP_MID VS cap, 0.1 uF 100 V): U105.9 (OUT, CHG_BUS) was boxed by pins 8 / 10, the HG in-pad via and C148.1; its 0.85 BUS via now sits where C148.1 was. C148.1 to U105.10 now 2.63 mm centre to centre (was 1.66), RISKS",
    "C147": "D-101: -0.15 mm x (CHG_OVP_CAP cap): opens a 0.2 mm F.Cu channel for the U105.10 MID link north to C147.2 between C147 and the new BUS via; pin 11 now reaches C147.1 by 0.4 / 0.2 in-pad vias + In3",
}
P = os.path.expanduser("~/dome-a-pcb/state/placement_plan.json")
plan = json.load(open(P))
b = pcbnew.LoadBoard(sys.argv[1])
for part in plan["parts"]:
    r = part["ref"]
    if r in MOVES:
        fp = b.FindFootprintByReference(r)
        old = (part["x"], part["y"], part["rot"])
        part["x"] = round(fp.GetPosition().x / NM, 3); part["y"] = round(fp.GetPosition().y / NM, 3)
        part["rot"] = round(fp.GetOrientationDegrees(), 1)
        part.setdefault("moves", []).append({"decision": "D-101", "date": "2026-12-12", "from": list(old),
                                             "to": [part["x"], part["y"], part["rot"]], "reason": MOVES[r]})
        print(r, old, "->", (part["x"], part["y"], part["rot"]))
json.dump(plan, open(P, "w"), indent=1)
