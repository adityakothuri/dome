import sys, traceback
layer, net, px, py = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); ends = sys.argv[5].split(",") if len(sys.argv) > 5 else []
sys.argv = ["x", "96", "--place", "--tmp"]; sys.path.insert(0, "scripts")
import floorplan_gen_v10 as v, floorplan_gen as fgm
g = v.finish(v.arrange(96.0), place_only=True)
orig = fgm.Raster.rect
def rect(self, r, infl=0.0):
    if r[0] - infl <= px <= r[2] + infl and r[1] - infl <= py <= r[3] + infl:
        st = traceback.extract_stack()[-2]
        print("BLOCK", [round(t, 2) for t in r], infl, "line", st.lineno)
    return orig(self, r, infl)
fgm.Raster.rect = rect
g.raster(layer, net, {e: None for e in ends} if layer == "top" else {}, ends, False, (), 8.0)
