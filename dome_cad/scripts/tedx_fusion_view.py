"""One STEP of the whole TEDx kit on the Starlink Mini, with the kickstand plate and both hinges, for viewing in Fusion.

    .venv/bin/python scripts/tedx_fusion_view.py [open_angle_deg]
Writes step/tedx/tedx_on_dish_folded.step and tedx_on_dish_open.step (stand swung out, default 110 deg). Dish frame.
The hinges are simple solids (two 38 x 15 x 3 leaves + a 10 mm knuckle), not Southco's model.
"""
import json
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
LAY = json.loads((ROOT / "tedx" / "layout.json").read_text())
P, lg = LAY["params"], LAY["derived"]["leg"]
ST = ROOT / "step" / "tedx"
z = lambda f: -6.46 - f  # noqa: E731


def box(b):
    return cq.Solid.makeBox(b[1] - b[0], b[3] - b[2], b[5] - b[4], cq.Vector(b[0], b[2], z(b[5])))


def load(k):
    return cq.importers.importStep(str(ST / f"tedx_{k}.step")).val()


def build(angle, name):
    C = cq.Color
    dark, lid, wing, wlid, steel = C(.13, .135, .145), C(.17, .175, .19), C(.42, .43, .45), C(.47, .48, .50), C(.62, .64, .67)
    asm = cq.Assembly(name=name)
    asm.add(cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val(), name="Starlink_Mini", color=C(.86, .87, .88))
    for k, col in (("A_base", dark), ("A_lid", lid), ("adapter", C(.10, .10, .11)), ("well_cover", C(.5, .5, .52)), ("wing_base", wing), ("wing_L_base", wing),
                   ("wing_lid", wlid), ("wing_L_lid", wlid)):
        asm.add(load(k), name=k, color=col)
    piv = cq.Vector(0, lg["knuckle"][0], z(lg["knuckle"][1]))
    rot = lambda s: s.rotate(piv, piv + cq.Vector(1, 0, 0), angle)  # noqa: E731
    asm.add(rot(load("stand")), name="kickstand_plate", color=C(.15, .155, .17))
    kd, L = P["HINGE"]["knuckle_d"], P["HINGE"]["leaf"][0]
    for sx, tag in ((1, "R"), (-1, "L")):
        m = (lambda s: s) if sx > 0 else (lambda s: s.mirror("YZ"))
        asm.add(m(box(lg["fixed_leaf"])), name=f"hinge_{tag}_fixed_leaf", color=steel)
        asm.add(m(rot(box(lg["moving_leaf"]))), name=f"hinge_{tag}_moving_leaf", color=steel)
        asm.add(m(cq.Solid.makeCylinder(kd / 2, L, cq.Vector(lg["x_c"] - L / 2, lg["knuckle"][0], z(lg["knuckle"][1])), cq.Vector(1, 0, 0))),
                name=f"hinge_{tag}_knuckle", color=steel)
    out = ST / f"{name}.step"
    asm.save(str(out))
    return out


if __name__ == "__main__":
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 110.0
    print(build(0.0, "tedx_on_dish_folded"))
    print(build(a, "tedx_on_dish_open"))
