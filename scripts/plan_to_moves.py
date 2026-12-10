#!/usr/bin/env python3
"""state/placement_plan.json -> Copper pcb_place(moves=[...]) batches, one per block, every part locked.

  plan_to_moves.py            write out/placement/moves/NN_<block>.json (the exact pcb_place arguments)
  plan_to_moves.py --apply    also call pcb_place for each batch in order (scripts/copper_call.py), results in
                              out/placement/moves/NN_<block>.result.json
  plan_to_moves.py --apply --only <block>[,<block>]   apply only those batches

Order (mega prompt Phase 4): connectors on their edges first, then the power stages (charger, pv, ovp, packs,
switch, pi), then the rest, largest block first. force=true: the unplaced parts that pcb_sync parked overlap
 target spots only until their own batch lands (the plan itself has 0 courtyard overlaps, out/placement/plan_check.txt). Coordinates are KiCad (the plan's transform is already applied).
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = os.path.join(ROOT, "kicad", "dome-a-core")
OUT = os.path.join(ROOT, "out", "placement", "moves")
FIRST = ["charger", "pv", "pvret", "ovp", "isoA1", "isoA2", "isoP1", "isoP2", "switch", "pi"]


def batches():
    plan = json.load(open(os.path.join(ROOT, "state", "placement_plan.json")))
    by = {}
    for p in plan["parts"]:
        by.setdefault(p["block"], []).append(p)
    conn = sorted(b for b in by if b.startswith("conn_"))
    rest = sorted((b for b in by if b not in conn and b not in FIRST), key=lambda b: -len(by[b]))
    order = conn + [b for b in FIRST if b in by] + rest
    assert sorted(order) == sorted(by), "block list mismatch"
    out = []
    for i, b in enumerate(order, 1):
        moves = [{"ref": p["ref"], "x": round(p["x"], 4), "y": round(p["y"], 4), "rot": p["rot"] % 360,
                  "side": "top" if p["side"] == "top" else "bottom", "lock": True, "force": True}
                 for p in sorted(by[b], key=lambda p: p["ref"])]
        out.append(("%02d_%s" % (i, b), {"project": PROJECT, "moves": moves, "render": False, "elegance": False}))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    bs = batches()
    n = 0
    for name, args in bs:
        json.dump(args, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
        n += len(args["moves"])
    print("batches", len(bs), "moves", n)
    if "--apply" not in sys.argv:
        return
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    for name, args in bs:
        if only and name.split("_", 1)[1] not in only:
            continue
        f = os.path.join(OUT, name + ".json")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "copper_call.py"), "call", "pcb_place", "@" + f],
                           cwd=ROOT, capture_output=True, text=True, timeout=600)
        open(os.path.join(OUT, name + ".result.json"), "w").write(r.stdout + r.stderr)
        head = (r.stdout or r.stderr).strip().splitlines()[:1]
        print(name, len(args["moves"]), "rc", r.returncode, head[0][:300] if head else "")


if __name__ == "__main__":
    main()
