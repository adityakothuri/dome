"""Remove the dangling tracks / vias and co-located same-net via pairs a kicad-cli DRC json lists (kipython).
Use: kipython scripts/clean_dangling.py ABS_BOARD DRC.json [--write]
track_dangling: the track of that net / layer / length that passes the reported point is removed.
via_dangling: the via of that net at the point. hole_to_hole between two vias of ONE net closer than 0.3 mm: the
second via is removed (the first stays and carries the same tracks: they end within its pad). Run, re-DRC, repeat
until nothing is left (removing a stub can leave the next stub dangling)."""
import json, re, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); d = json.load(open(sys.argv[2])); M = pcbnew.ToMM
near = lambda p, q, tol=0.02: abs(M(p.x) - q["x"]) < tol and abs(M(p.y) - q["y"]) < tol
tr = list(b.GetTracks()); rm = set()
for v in d["violations"]:
    it = v["items"]
    if v["type"] == "track_dangling":
        m = re.match(r"Track \[(.*?)\] on (\S+), length ([0-9.]+)", it[0]["description"])
        pt = pcbnew.VECTOR2I(int(it[0]["pos"]["x"] * 1e6), int(it[0]["pos"]["y"] * 1e6))
        for t in tr:
            if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == m.group(1) and b.GetLayerName(t.GetLayer()) == m.group(2) \
                    and abs(M(t.GetLength()) - float(m.group(3))) < 0.002 and t.HitTest(pt, 50000):
                rm.add(t.m_Uuid.AsString()); break
    elif v["type"] == "via_dangling":
        net = re.match(r"Via \[(.*?)\]", it[0]["description"]).group(1)
        for t in tr:
            if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == net and near(t.GetPosition(), it[0]["pos"]):
                rm.add(t.m_Uuid.AsString()); break
    elif v["type"] == "hole_to_hole" and all(i["description"].startswith("Via") for i in it):
        n0 = re.match(r"Via \[(.*?)\]", it[0]["description"]).group(1); n1 = re.match(r"Via \[(.*?)\]", it[1]["description"]).group(1)
        if n0 == n1:
            for t in tr:
                if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == n1 and near(t.GetPosition(), it[1]["pos"]):
                    rm.add(t.m_Uuid.AsString()); break
n = 0
for t in tr:
    if t.m_Uuid.AsString() in rm:
        b.Remove(t); n += 1
print("removed", n)
if "--write" in sys.argv and n:
    b.Save(sys.argv[1])
