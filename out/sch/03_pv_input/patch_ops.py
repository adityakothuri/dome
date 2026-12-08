"""Display-only patch of the generated sch_apply ops for sheet 03 (table block `patch:`), round 2, 8 Dec 2026.

- patch.symbol: swap a ref's symbol glyph (pin numbers must be identical; checked here against LIBRARY_V8 pinmap) and drop
  the join_pads chain wires of that ref (the new glyph stacks those pins at one point).
- patch.spec / patch.rating: add a short visible 'Spec' field and override the displayed Rating (Value is never touched).
- patch.tp203: take TP203's pins out of the generated power ops and reach the rail by wire + a placed power symbol.
Run: .venv/bin/python out/sch/03_pv_input/patch_ops.py out/tmp/ops_03_pv_input.json  (rewrites it in place)
"""
import json
import sys

import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
import kicad_lib as K  # noqa: E402

ops_path = sys.argv[1]
d = json.load(open(ops_path))
tab = yaml.safe_load(open(R + "/state/schematic/03_pv_input.yaml"))
lib = json.load(open(R + "/state/LIBRARY_V8.json"))
P = tab["patch"]
ops = d["ops"]

for ref, s in P["symbol"].items():
    want = sorted(n for v in lib[ref]["pinmap"].values() for n in v)
    have = sorted(p["num"] for p in K.symbol(s["lib_id"])["pins"])
    assert want == have, f"{ref}: pin numbers differ {want} vs {have}"
    # names must agree too (D / G / S)
    names = {p["num"]: p["name"] for p in K.symbol(s["lib_id"])["pins"]}
    for ip, nums in lib[ref]["pinmap"].items():
        assert all(names[n] == ip for n in nums), f"{ref}: pin names differ for {ip}: {[names[n] for n in nums]}"
    for o in ops:
        if o["op"] == "place" and o.get("ref") == ref:
            o["lib_id"] = s["lib_id"]
            o["fields"].update(s.get("fields", {}))
    ops[:] = [o for o in ops if not (o["op"] == "wire" and "from" in o
                                     and o["from"].split(".")[0] == ref and o["to"].split(".")[0] == ref)]

for o in ops:
    if o["op"] == "place":
        if o["ref"] in P.get("spec", {}):
            o["fields"]["Spec"] = P["spec"][o["ref"]]
        if o["ref"] in P.get("rating", {}):
            o["fields"]["Rating"] = P["rating"][o["ref"]]

lib_of = {"PV_POS": "power:VCC", "GND": "power:GND"}
for net, t in P.get("tp203", {}).items():
    pin = "TP203." + t["pin"]
    hit = 0
    for o in ops:
        if o["op"] == "power" and o["net"] == net and pin in o["pins"]:
            o["pins"].remove(pin)
            hit += 1
    assert hit == 1, f"{pin} not found in the {net} power op"
    ops.append({"op": "place", "lib_id": lib_of[net], "ref": t["ref"], "value": net, "at": t["points"][-1]})
    ops.append({"op": "wire", "points": t["points"]})

# patch.flag (round 3, critic r2 L9): the rail's PWR_FLAG hangs on the F201.2 node by a stub wire, replacing the generated
# free-standing pwr_flag op (which drew a flag + its own PV_POS symbol away from the source)
for net, t in P.get("flag", {}).items():
    n0 = len(ops)
    ops[:] = [o for o in ops if not (o["op"] == "pwr_flag" and o["net"] == net)]
    assert len(ops) == n0 - 1, f"no generated pwr_flag op for {net}"
    ops.append({"op": "place", "lib_id": "power:PWR_FLAG", "ref": t["ref"], "value": "PWR_FLAG", "at": t["at"]})
    if t.get("points"):   # round 4: the flag sits directly on the drawn rail, no stub
        ops.append({"op": "wire", "points": t["points"]})

# patch.rail (round 4, critic r3 L7): a rail drawn as wires. Its pins leave the generated power op of `net` and are
# reached by the listed wire runs (every run ends on a pin or on another run's end point); the listed symbols (rail-end
# marker) carry the net name. Same net, same pins: the netlist diff checks it.
for name, t in P.get("rail", {}).items():
    net = t["net"]
    for pin in t["pins"]:
        hit = 0
        for o in ops:
            if o["op"] == "power" and o["net"] == net and pin in o["pins"]:
                o["pins"].remove(pin)
                hit += 1
        assert hit == 1, f"rail {name}: {pin} not found in the {net} power op"
    for w in t["wires"]:
        ops.append({"op": "wire", "points": w})
    for sym in t.get("symbols", []):
        o = {"op": "place", "lib_id": sym["lib_id"], "ref": sym["ref"], "value": sym.get("value", net), "at": sym["at"]}
        if "rot" in sym:
            o["rot"] = sym["rot"]
        ops.append(o)
ops[:] = [o for o in ops if not (o["op"] == "power" and not o["pins"])]

# patch.rewire (round 4, critic r3 L8): drop generated pin-to-pin chain wires and draw the listed runs + symbols instead
rw = P.get("rewire", {})
for a, b in rw.get("drop", []):
    n0 = len(ops)
    ops[:] = [o for o in ops if not (o["op"] == "wire" and {o.get("from"), o.get("to")} == {a, b})]
    assert len(ops) == n0 - 1, f"rewire: no generated wire {a} - {b}"
for w in rw.get("wires", []):
    ops.append({"op": "wire", "points": w})
for sym in rw.get("symbols", []):
    ops.append({"op": "place", "lib_id": sym["lib_id"], "ref": sym["ref"], "value": sym["value"], "at": sym["at"]})

json.dump(d, open(ops_path, "w"), indent=1)
print("patched:", ", ".join(P["symbol"]), "symbol;", len(P.get("spec", {})), "spec;", len(P.get("rating", {})), "rating;",
      len(P.get("tp203", {})), "TP203 rails;", len(P.get("flag", {})), "flag;", len(P.get("rail", {})), "rail;",
      len(P.get("rewire", {}).get("drop", [])), "rewired")
