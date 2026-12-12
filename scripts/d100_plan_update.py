"""D-100: write the session-11 part moves into state/placement_plan.json (x, y, rot from the board; a 'moves' entry
with the reason). Use: kipython scripts/d098_plan_update.py BOARD"""
import json, sys, os, pcbnew
NM = 1e6
MOVES = {
    "C129": "D-100: -0.25 mm x (SRP/SRN 470 nF): U101 pins 12 (FB) and 13 (SRN) shared one 0.51 mm column beside C129; the shift lets FB leave pin 12 by a 0.4 / 0.2 via (In3) so SRN can run F.Cu pin 13 -> C129.2",
    "R106": "D-100: -0.25 mm x with C129 (SRN 10 R filter) to keep the C129 / R106 courtyards apart; its in-pad SRN via moved with the pad",
    "R105": "D-100: -0.25 mm x with C129 (SRP 10 R filter) to keep the C129 / R105 courtyards apart",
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
        part.setdefault("moves", []).append({"decision": "D-100", "date": "2026-12-12", "from": list(old),
                                             "to": [part["x"], part["y"], part["rot"]], "reason": MOVES[r]})
        print(r, old, "->", (part["x"], part["y"], part["rot"]))
json.dump(plan, open(P, "w"), indent=1)
