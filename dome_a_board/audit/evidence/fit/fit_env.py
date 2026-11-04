"""Independent fit check: real populated board envelope (dome_a_board/out/dome_a_envelope.step) placed in P1,
minimum DISTANCE (not overlap volume) to every A part and every layout zone, including the harness zones."""
import sys, json, time
from pathlib import Path
CAD = Path("/Users/sandhyakothuri/dome/dome_cad")
sys.path.insert(0, str(CAD / "scripts"))
import cadquery as cq
import build_A_v41_cq as A
import build_p1_cq as M
import layout_p1 as L
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

def to_d(s): return A.oriented(A.to_dish(s))
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform()
    return d.Value()

t0 = time.time()
P = {n: cq.importers.importStep(str(CAD / "step" / f"dome_p1_{n}.step")).val()
     for n in ("a_shell", "a_cover", "adapter", "heat_plate", "well_cover", "prop_r", "prop_l",
               "stand_plate", "stand_rail_l", "stand_rail_r", "stand_link_l", "stand_link_r")
     if (CAD / "step" / f"dome_p1_{n}.step").exists()}
print("A parts loaded:", sorted(P), flush=True)
Z = {n: to_d(M.B.zone_solid(*v[:7])) for n, v in L.ZONES.items()}
b = L.A_BRICK
Z["A brick"] = to_d(cq.Workplane("XY").box(b["x"][1]-b["x"][0], b["y"][1]-b["y"][0], b["t"][1]-b["t"][0], centered=False)
                   .edges("|Z").chamfer(L.BRICK["corner"]).val().translate(cq.Vector(b["x"][0], b["y"][0], b["t"][0])))
env = (cq.importers.importStep("/Users/sandhyakothuri/dome/dome_a_board/out/dome_a_envelope.step").val()
       .rotate(cq.Vector(), cq.Vector(0, 0, 1), 180).translate(cq.Vector(47.0, L.PCB_Y0, -9.5 - (L.D - L.PCB_BASE))))
eb = env.BoundingBox()
print(f"loaded {time.time()-t0:.0f}s; env dish x {eb.xmin:.1f}..{eb.xmax:.1f} y {eb.ymin:.1f}..{eb.ymax:.1f} "
      f"u {L.D + 9.5 + eb.zmin:.2f}..{L.D + 9.5 + eb.zmax:.2f}", flush=True)
skip = {"PCB + 14 mm parts", "PCB rear strip (15.5 mm)", "PCB tab (J101)", "J101 plug room (battery A + B-bus)",
        "J301 plug room (PV)", "front plug room (J401, J504, J501, J502)"}
sols = env.Solids() or [env]
sb = [(s_, s_.BoundingBox()) for s_ in sols]
print(len(sb), "solids in envelope", flush=True)
def bgap(a, b):
    dx = max(a.xmin - b.xmax, 0, b.xmin - a.xmax); dy = max(a.ymin - b.ymax, 0, b.ymin - a.ymax); dz = max(a.zmin - b.zmax, 0, b.zmin - a.zmax)
    return (dx*dx + dy*dy + dz*dz) ** 0.5
def fdist(target):
    tb = target.BoundingBox()
    cand = sorted(((bgap(b_, tb), s_) for s_, b_ in sb), key=lambda q: q[0])
    best = 1e9; n = 0
    for g, s_ in cand:
        if g >= best: break
        best = min(best, dist(s_, target)); n += 1
    return best, n
res = {}
for n, s in list(P.items()) + [(k, v) for k, v in Z.items() if k not in skip]:
    d, k = fdist(s)
    res[n] = round(d, 2)
    print(f"{n:45s} {res[n]:7.2f} mm  ({k} exact)", flush=True)
for x, y in L.COVER_SCREWS:
    c = to_d(cq.Solid.makeCylinder(1.5, 12.0, cq.Vector(x, y, L.D - 12.0)))
    res[f"cover screw ({x:.1f},{y:.1f})"] = round(fdist(c)[0], 2)
    print(f"cover screw ({x:6.1f},{y:6.1f})                 {res[f'cover screw ({x:.1f},{y:.1f})']:7.2f} mm", flush=True)
json.dump(res, open(Path(__file__).parent / "fit_env.json", "w"), indent=1)
print(f"done {time.time()-t0:.0f}s")
