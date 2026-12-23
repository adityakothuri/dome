import sys, os
sys.argv = ["x", "96", "--place", "--tmp"]
sys.path.insert(0, "scripts")
import floorplan_gen_v10 as v
g = v.finish(v.arrange(96.0), place_only=True)
net, cell, fe = sys.argv_net if hasattr(sys, "argv_net") else (os.environ["NET"], os.environ["CELL"], os.environ["FE"])
R = g.raster(os.environ.get("LAYER", "top"), net, {cell: None, fe: None} if os.environ.get("LAYER", "top") == "top" else {}, [cell, fe], False, (), float(os.environ.get("AMPS", "10")))
h = float(os.environ.get("W", "4.75")) / 2
x0, x1 = float(os.environ["X0"]), float(os.environ["X1"])
for y in [float(os.environ["Y0"]) + 0.5 * i for i in range(int(os.environ.get("NY", "36")))]:
    row = "".join("." if R.free(x0 + 0.25 * k - h, y - h, x0 + 0.25 * k + h, y + h) else "#" for k in range(int((x1 - x0) / 0.25)))
    print("%6.1f %s" % (y, row))
# list pads of other nets near
P = g.P
for p in P.values():
    for q in p.parts:
        for d in q["pads"]:
            r = d["r"]
            if r[2] > x0 - 3 and r[0] < x1 + 3 and r[3] > float(os.environ["Y0"]) and r[1] < float(os.environ["Y0"]) + 18 and d["net"] != net:
                print(p.id, q["ref"], d["net"], [round(t, 2) for t in r])
    for z in p.lanes:
        r = z["r"]
        if r[2] > x0 - 3 and r[0] < x1 + 3 and r[3] > float(os.environ["Y0"]) and r[1] < float(os.environ["Y0"]) + 18:
            print("LANE", p.id, z["name"], z["net"], [round(t, 2) for t in r])
