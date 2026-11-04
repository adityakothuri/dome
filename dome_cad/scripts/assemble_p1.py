"""Dome P1 assemblies: every part in the dish frame with the batteries, Pi stack, PCB and Powerpole housings as reference
solids (step/dome_p1_assembly.step), and the system standing on its kickstand (PROP_TILT setting) with the ground at Z 0
(step/dome_p1_ground.step). A side pack half slid on is in step/dome_p1_sliding.step.

Run after build_p1_cq.py:  .venv/bin/python scripts/assemble_p1.py
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A  # noqa: E402
import build_p1_cq as M  # noqa: E402
import layout_p1 as L  # noqa: E402
from assemble_v52 import colour  # noqa: E402
from audit_p1 import B_zones, chamfered_box  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STEP = ROOT / "step"
PARTS = [("a_shell", 0.12), ("a_cover", 0.16), ("adapter", 0.10), ("heat_plate", (0.62, 0.64, 0.67)), ("well_cover", 0.14), ("b_side_r", 0.20), ("b_side_r_lid", 0.24),
         ("b_side_l", 0.20), ("b_side_l_lid", 0.24), ("stand_panel", 0.16), ("stand_bar", 0.16)]
BLUE, GREEN, ORANGE, RED = (0.2, 0.45, 0.85), (0.2, 0.7, 0.3), (0.9, 0.6, 0.1), (0.85, 0.2, 0.2)


def contents():
    to_d = lambda s: A.oriented(A.to_dish(s))  # noqa: E731
    z = B_zones()
    pb = L.PACK_BRICK
    brick_r = to_d(chamfered_box(*pb["x"], *pb["y"], L.h_of(0, pb["u"][1]), L.h_of(0, pb["u"][0]), 1.5))
    out = [("brick_A", to_d(z["A brick"]), BLUE), ("brick_R", brick_r, BLUE), ("brick_L", brick_r.mirror("YZ"), BLUE),
           ("pi_stack", to_d(z["Pi stack"]), GREEN), ("pcb_zone", to_d(z["PCB + 14 mm parts"]), ORANGE)]
    for i, h in enumerate(M.stand_hinges(L.STAND["phi"][L.PROP_TILT])):
        out.append((f"friction_hinge_{'R' if i == 0 else 'L'}", to_d(h), (0.15, 0.15, 0.17)))
    for side in ("a", "b"):
        h = to_d(M.pp_housing(side))
        out += [(f"powerpole_{side}_R", h, RED), (f"powerpole_{side}_L", h.mirror("YZ"), RED)]
    return out


def main():
    shapes = {n: cq.importers.importStep(str(STEP / f"dome_p1_{n}.step")).val() for n, _ in PARTS}
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    inside = contents()

    def build(name, place, moved=None, shift=0.0):
        asm = cq.Assembly(name=name)
        asm.add(cq.Workplane().add(place(dish)), name="starlink_mini", color=cq.Color(0.86, 0.86, 0.86))
        for n, c in PARTS:
            s = shapes[n] if moved is None or n not in moved else moved[n]
            asm.add(cq.Workplane().add(place(s)), name=n, color=colour(c))
        sub = cq.Assembly(name="contents")
        for n, s, c in inside:
            if moved is not None and n.endswith("_R") and not n.startswith("powerpole_a"):
                s = s.translate(cq.Vector(0, shift, 0))           # the right pack's brick and plug move with it
            sub.add(cq.Workplane().add(place(s)), name=n, color=cq.Color(*c))
        asm.add(sub, name="contents")
        asm.save(str(STEP / f"{name}.step"))
        print(f"wrote step/{name}.step")

    build("dome_p1_assembly", lambda s: s)
    half = -(L.PACK_FRONT - L.Y_TAIL) / 2
    build("dome_p1_sliding", lambda s: s, moved={n: shapes[n].translate(cq.Vector(0, half, 0)) for n in ("b_side_r", "b_side_r_lid")},
          shift=half)
    # standing on the prop: rotate the ground plane (through A's tail edge, PROP_TILT to the underside) to Z 0
    z0 = -9.5 - L.D
    th = L.PROP_TILT
    place = lambda s: s.rotate(cq.Vector(0, L.Y_TAIL, z0), cq.Vector(1, L.Y_TAIL, z0), th).translate(cq.Vector(0, -L.Y_TAIL, -z0))  # noqa: E731
    build("dome_p1_ground", place)
    print(f"ground pose: dish face {th:.0f} deg to the ground; lowest point Z {place(shapes['stand_panel']).BoundingBox().zmin:.3f}")


if __name__ == "__main__":
    main()
