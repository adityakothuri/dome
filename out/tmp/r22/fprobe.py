import sys, json
lay = sys.argv[1]; net = sys.argv[2]; amps = float(sys.argv[3]); r = [float(v) for v in sys.argv[4:8]]
sys.argv = ["x", "96", "--place", "--tmp"]; sys.path.insert(0, "scripts")
import floorplan_gen_v10 as v, pack_checks5 as c5
g = v.finish(v.arrange(96.0), place_only=True)
L = json.load(open(lay))
for k in ("corridors", "via_fields", "screws", "rests", "junctions"):
    if k in L: g.L[k] = L[k]
X = g.ctx()
f = dict(id="probe", net=net, amps=amps, xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3])
print(c5.field_problems(X, f))
