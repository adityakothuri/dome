"""Unrouted connections of a board by net (kipython): python scripts/unrouted.py BOARD [--nets a,b] [--list NET]"""
import sys, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
b.BuildConnectivity()
c = b.GetConnectivity()
tot = c.GetUnconnectedCount(False)
per = collections.Counter()
items = collections.defaultdict(list)
for net in b.GetNetsByName().values():
    code = net.GetNetCode()
    if code <= 0:
        continue
    n = 0
    try:
        n = c.GetNodeCount(code) and 0
    except Exception:
        n = 0
    if n:
        per[net.GetNetname()] = n
print("unconnected", tot, "sum", sum(per.values()))
print(per.most_common(200))
if "--list" in sys.argv:
    want = sys.argv[sys.argv.index("--list") + 1]
    for k, v in items.items():
        if k.endswith(want):
            for a, z in v:
                print(k, "(%.2f, %.2f) -> (%.2f, %.2f)" % (a[0], a[1], z[0], z[1]))
