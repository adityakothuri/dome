import sys
layer, net, cx, cy, w = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]); ends = sys.argv[6].split(",")
sys.argv = ["x", "96", "--place", "--tmp"]; sys.path.insert(0, "scripts")
import floorplan_gen_v10 as v, floorplan_gen as fgm
g = v.finish(v.arrange(96.0), place_only=True)
g._amps = 12.0
R = g.raster(layer, net, {e: None for e in ends} if layer == "top" else {}, ends, False, (), 12.0)
h = w / 2
bl = []
for iy in range(int(w / 0.25) + 1):
    for ix in range(int(w / 0.25) + 1):
        x, y = cx - h + ix * 0.25, cy - h + iy * 0.25
        if not R.free(x, y, x + 0.25, y + 0.25):
            bl.append((round(x, 2), round(y, 2)))
print(len(bl), bl[:5], bl[-5:])
print("rests", g.L["rests"])
