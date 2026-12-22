"""Ray-cast heightfield of the Starlink Mini back from the official STEP.

For each (x, y) on a grid, the first dish surface hit by a ray travelling +z from
behind the dish (z = -60). Stores z_back (dish frame) per cell in
reports/dish_heightfield.npz. Dish frame per CLAUDE.md section 4.

Run: .venv/bin/python scripts/dish_heightfield.py [step_mm]
"""
import sys
from pathlib import Path

import numpy as np
import cadquery as cq
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt

ROOT = Path(__file__).resolve().parent.parent
DISH_STEP = ROOT / "references" / "Starlink_G4_Mini_Dish.stp"


def main(step=1.0):
    dish = cq.importers.importStep(str(DISH_STEP)).val()
    inter = IntCurvesFace_ShapeIntersector()
    inter.Load(dish.wrapped, 1e-4)
    xs = np.arange(-130, 130.001, step)
    ys = np.arange(-149.5, 149.501, step)
    Z = np.full((len(ys), len(xs)), np.nan)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            inter.Perform(gp_Lin(gp_Pnt(x, y, -60), gp_Dir(0, 0, 1)), 0, 200)
            if inter.IsDone() and inter.NbPnt() > 0:
                Z[j, i] = min(inter.Pnt(k).Z() for k in range(1, inter.NbPnt() + 1))
    np.savez(ROOT / "reports" / "dish_heightfield.npz", xs=xs, ys=ys, z=Z, step=step)
    print("saved", Z.shape, np.nanmin(Z), np.nanmax(Z))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
