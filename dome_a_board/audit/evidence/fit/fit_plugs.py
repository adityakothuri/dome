"""Mated plug + wire-exit solids for each board connector, from drawing dimensions (plugs.json), placed in P1.
Reports: min distance to every A part / zone, and whether each solid stays inside the CAD's plug room.
Also checks the two unreserved cable links between the front plug room and the side harness channels."""
import sys, json
from pathlib import Path
CAD = Path("/Users/sandhyakothuri/dome/dome_cad")
sys.path.insert(0, str(CAD / "scripts"))
import cadquery as cq
import build_A_v41_cq as A
import build_p1_cq as M
import layout_p1 as L
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = Path(__file__).parent
def to_d(s): return A.oriented(A.to_dish(s))
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value()
def ubox(x0, x1, y0, y1, u0, u1):            # dish x/y, u (mm up from A's underside) -> dish solid
    return to_d(M.B.zone_solid(x0, x1, y0, y1, "u", u0, u1))
P = {n: cq.importers.importStep(str(CAD / "step" / f"dome_p1_{n}.step")).val()
     for n in ("a_shell", "a_cover", "adapter", "heat_plate", "well_cover")}
Z = {n: to_d(M.B.zone_solid(*v[:7])) for n, v in L.ZONES.items()}
b = L.A_BRICK
Z["A brick"] = to_d(M.B.zone_solid(*b["x"], *b["y"], "t", *b["t"]))
ROOMS = {"J101": "J101 plug room (battery A + B-bus)", "J301": "J301 plug room (PV)"}
FRONT = "front plug room (J401, J504, J501, J502)"
TOP = L.PCB_BASE + 1.6                        # board top, u
spec = json.load(open(HERE / "plugs.json"))
rows = []
for ref, s in spec.items():
    bx0, bx1 = s["xc"] - s["w"] / 2, s["xc"] + s["w"] / 2          # board x
    d = s["dir"]                                                   # -1 rear (-y), +1 front (+y)
    face = s["face_y"]
    reach = s["protrude"] + s["wire"]
    by0, by1 = (face - reach, face) if d < 0 else (face, face + reach)
    x0, x1 = 47.0 - bx1, 47.0 - bx0                                # dish x
    y0, y1 = by0 + L.PCB_Y0, by1 + L.PCB_Y0                        # dish y
    u0, u1 = TOP + s.get("u0", 0.0), TOP + s["h"]
    sol = ubox(x0, x1, y0, y1, u0, u1)
    room = Z[ROOMS.get(ref, FRONT)]
    outside = sol.cut(room).Volume()
    near = {n: round(dist(sol, v), 2) for n, v in list(P.items()) + [(k, v) for k, v in Z.items()
            if "plug room" not in k and not k.startswith("PCB")]}
    worst = sorted(near.items(), key=lambda q: q[1])[:3]
    rows.append((ref, f"dish x {x0:.1f}..{x1:.1f} y {y0:.1f}..{y1:.1f} u {u0:.1f}..{u1:.1f}", round(outside, 1), worst))
    print(ref, rows[-1][1], "| outside its CAD room:", rows[-1][2], "mm3 | nearest:", worst, flush=True)
# cable links front room -> side channels (not reserved in the CAD)
for side, (x0, x1) in (("R", (38.5, 51.0)), ("L", (-51.0, -38.5))):
    lk = ubox(x0, x1, -61.5, -55.0, 3.5, 22.0)
    near = {n: round(dist(lk, v), 2) for n, v in list(P.items()) + [("A brick", Z["A brick"])]}
    hit = {n: round(lk.intersect(v).Volume(), 1) for n, v in P.items()}
    print(f"link {side} x {x0}..{x1} y -61.5..-55 u 3.5..22: overlap {hit} nearest {sorted(near.items(), key=lambda q: q[1])[:3]}", flush=True)
json.dump(rows, open(HERE / "fit_plugs.json", "w"), indent=1)
