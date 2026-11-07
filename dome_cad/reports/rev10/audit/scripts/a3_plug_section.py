"""Audit A3 figure: section at x = -10 (Starlink DC socket axis) and x = -13 (M12 gland axis) through the dish, adapter,
A shell, well cover, with the audit's straight-plug body (Starlink cable drawing 13.3 x 34.45) and the gland axis drawn."""
from pathlib import Path
import numpy as np
import cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
ROOT = Path(__file__).resolve().parents[4]
S = {"dish": cq.importers.importStep(str(ROOT / "references/Starlink_G4_Mini_Dish.stp")).val().Solids()[0]}
for n in ("adapter", "a_shell", "well_cover"):
    S[n] = cq.importers.importStep(str(ROOT / f"step/rev10/dome_p1r10_{n}.step")).val()
C = {n: BRepClass3d_SolidClassifier(s.wrapped) for n, s in S.items()}
col = {"dish": (0.75, 0.75, 0.75), "adapter": (0.3, 0.5, 0.85), "a_shell": (0.2, 0.2, 0.25), "well_cover": (0.85, 0.5, 0.2)}
ys = np.arange(-45, 16, 0.3); zs = np.arange(-32, -4, 0.3)
fig, axs = plt.subplots(1, 2, figsize=(14, 5.6))
for ax, x in zip(axs, (-10.0, -13.0)):
    img = np.ones((len(zs), len(ys), 3))
    for i, z in enumerate(zs):
        for j, y in enumerate(ys):
            for n, c in C.items():
                c.Perform(gp_Pnt(x, y, z), 1e-6)
                if c.State() == TopAbs_IN:
                    img[i, j] = col[n]; break
    ax.imshow(img, origin="lower", extent=(ys[0], ys[-1], zs[0], zs[-1]), aspect="equal")
    ax.add_patch(plt.Rectangle((12.5 - 34.45, -14 - 6.65), 34.45, 13.3, fill=False, ec="red", lw=2, ls="--"))
    ax.text(-20, -6.0, "straight DC plug body 13.3 x 34.45\n(Starlink cable drawing; ESTIMATE position)", color="red", fontsize=8)
    ax.axvline(-22.0, color="green", lw=1.5, ls=":"); ax.text(-21.5, -31, "M12 gland axis y -22\n(x -13)", color="green", fontsize=8)
    th = np.linspace(0, np.pi / 2, 30); R = 18
    ax.plot(-21.95 - R * np.sin(th), -14 - R + R * np.cos(th) * 0 - R * (1 - np.cos(th)) * 0 + (-R * (1 - np.cos(th))) * 0 + 0, alpha=0)  # placeholder
    yy = -21.95 - R * np.sin(th); zz = -14 - R * (1 - np.cos(th))
    ax.plot(yy, zz, color="red", lw=1.5); ax.text(-44, -27, "cable 90 deg bend at R 18\n(4 x 4.5 mm OD) needs y < -40", color="red", fontsize=8)
    ax.set_title(f"section x = {x:.0f} mm (dish frame; -z is away from the dish, into A)", fontsize=9)
    ax.set_xlabel("y mm (+y toward the dish's top edge)"); ax.set_ylabel("z mm")
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in col.values()]
axs[1].legend(handles, list(col), loc="lower right", fontsize=8)
fig.suptitle("Q: is there room for the Starlink DC plug and its cable to reach the M12 gland in the well cover?  "
             "A: the gland is directly over the straight plug's tail; no bend room before the well wall (y -36)", fontsize=10)
fig.tight_layout(); fig.savefig(ROOT / "reports/rev10/audit/img/a3_starlink_plug_section.png", dpi=110)
print("ok")
