"""Delete tracks / vias (kipython). Use: kipython scripts/del_copper.py ABS_BOARD SPEC.json [--write]
SPEC = [{"net": "CHG_SW2", "layer": "F.Cu", "a": [x,y], "b": [x,y]} | {"net": "...", "via": [x,y]}]
Match: net name ends with the given net, same layer, end points within 0.02 mm (either order). Board from the project only."""
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); spec = json.load(open(sys.argv[2])); M = pcbnew.ToMM
near = lambda p, q: abs(M(p.x) - q[0]) < 0.02 and abs(M(p.y) - q[1]) < 0.02
rm = []
for s in spec:
    for t in b.GetTracks():
        if not t.GetNetname().endswith(s["net"]):
            continue
        if "via" in s:
            if t.Type() == pcbnew.PCB_VIA_T and near(t.GetPosition(), s["via"]):
                rm.append(t)
        elif t.Type() != pcbnew.PCB_VIA_T and b.GetLayerName(t.GetLayer()) == s["layer"] and \
                ((near(t.GetStart(), s["a"]) and near(t.GetEnd(), s["b"])) or (near(t.GetStart(), s["b"]) and near(t.GetEnd(), s["a"]))):
            rm.append(t)
for t in rm:
    b.Remove(t)
print("removed", len(rm), "of", len(spec))
if "--write" in sys.argv:
    b.Save(sys.argv[1])
