"""probe2.py LAYOUT LAYER NET AMPS W X0 X1 Y0 Y1 [gate modules comma] : raster of the generator for a strip of width W, with the layout's corridors and fields."""
import sys, os, json
args = sys.argv[1:]
lay, layer, net, amps, W = args[0], args[1], args[2], float(args[3]), float(args[4])
x0, x1, y0, y1 = map(float, args[5:9])
ends = args[9].split(",") if len(args) > 9 and args[9] else []
sys.argv = ["x", "96", "--place", "--tmp"]
sys.path.insert(0, "scripts")
import floorplan_gen_v10 as v
g = v.finish(v.arrange(96.0), place_only=True)
L = json.load(open(lay)) if lay != "-" else {}
for k in ("corridors", "via_fields", "screws", "rests", "reserved", "lid_blocks"):
    if k in L:
        g.L[k] = L[k]
g._amps = amps
R = g.raster(layer, net, {e: None for e in ends} if layer == "top" else {}, ends, False, (), amps)
h = W / 2
step = 0.5
xs = [x0 + step * i for i in range(int((x1 - x0) / step) + 1)]
print("      " + "".join(("|" if abs(x - round(x / 5) * 5) < 1e-6 else " ") for x in xs))
y = y1
while y >= y0 - 1e-9:
    print("%6.1f %s" % (y, "".join("." if R.free(x - h, y - h, x + h, y + h) else "#" for x in xs)))
    y -= step
print("x from %.1f step %.1f; '|' marks multiples of 5" % (x0, step))
