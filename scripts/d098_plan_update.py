"""D-098: write the session-9 part moves into state/placement_plan.json (x, y, rot from the board; a 'moves' entry
with the reason). Use: kipython scripts/d098_plan_update.py BOARD"""
import json, sys, os, pcbnew
NM = 1e6
MOVES = {
    "C113": "D-098: +0.1 mm x so a 0.4 / 0.2 courtyard via fits beside U101 pin 34 (CHG_ACUV escape); VACP cap stays at pins 32 / 33",
    "Q108": "D-098: -0.5 mm y (whole OVP back-to-back pair with Q109) to open a 1.1 mm band under U105 pins 4 / 5 / 6 for two escape tracks",
    "Q109": "D-098: -0.5 mm y with Q108 (keeps the drain-to-drain spacing and courtyards clear)",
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
        part.setdefault("moves", []).append({"decision": "D-098", "date": "2026-12-12", "from": list(old),
                                             "to": [part["x"], part["y"], part["rot"]], "reason": MOVES[r]})
        print(r, old, "->", (part["x"], part["y"], part["rot"]))
json.dump(plan, open(P, "w"), indent=1)
