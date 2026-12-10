"""Unconnected connections per net (kipython): kipython scripts/ratsnest.py BOARD [--detail NET] [--json OUT]
Uses KiCad connectivity (the ratsnest edges), not the 499-capped DRC list."""
import sys, json, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
b.BuildConnectivity()
c = b.GetConnectivity()
print("unconnected", c.GetUnconnectedCount(False))
per = collections.Counter(); edges = []
for code, net in b.GetNetsByNetcode().items():
    if code <= 0: continue
    name = net.GetNetname(); cls = net.GetNetClassName()
    for e in c.GetRatsnestForNet(code).GetEdges() if c.GetRatsnestForNet(code) else []:
        if e.IsVisible():
            s, t = e.GetSourcePos(), e.GetTargetPos()
            per[(name, cls)] += 1
            edges.append(dict(net=name, cls=cls, a=[s.x/1e6, s.y/1e6], b=[t.x/1e6, t.y/1e6]))
print("edges", len(edges), "nets", len(per))
bycls = collections.Counter()
for (n, cl), k in per.items(): bycls[cl] += k
print("by class", dict(bycls))
for (n, cl), k in sorted(per.items(), key=lambda x: -x[1]): print(f"  {k:3d} {cl:8s} {n}")
if "--json" in sys.argv:
    json.dump(edges, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=0)
