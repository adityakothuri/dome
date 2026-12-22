"""Question-answering views for the refinement rounds (13 Dec 2026). Reads the STEP files kit.py wrote (out/step/kitV, true dish frame) and draws:

  R1 section through the wing lock (plane x = lock axis): does the screw reach the insert, is the head recessed, is the collar there?
  R2 section through the lid seam at the side wall (plane y = -20): does the lid sit in the fence, gasket under it, lip at the bottom?
  R3 section through the dock (plane x = dock axis): spring half, pod cavity (float), target, 0.2 mm gap.
  R4 plan from behind with the reserved boxes: board outline, Pi, packs, plug rooms, posts.
  R5 exploded view along the assembly axis (A parts along the lid normal, wings along their slide).

Sections are 2D outlines (matplotlib): every solid cut by the plane, each part its own colour. Run:
  .venv/bin/python v2/scripts/refine_views.py [round tag]
Coordinates on the pictures: dish frame (x across, y along the dish, z toward the sky; d = -6.46 - z is depth behind the recess floor)."""
import json
import sys
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section  # noqa: E402
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir  # noqa: E402

V2 = Path(__file__).resolve().parents[1]
STEP = V2 / "out" / "step" / "kitV"
TAG = sys.argv[1] if len(sys.argv) > 1 else "r1"
OUT = V2 / "refine" / "views"
OUT.mkdir(parents=True, exist_ok=True)
RF = json.loads((V2 / "layout" / "kit_refine.json").read_text())


def load(name):
    p = STEP / f"{name}.step"
    return cq.importers.importStep(str(p)).val() if p.exists() else None


def section(shape, origin, normal):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*origin), gp_Dir(*normal)))
    sec.Build()
    edges = cq.Shape.cast(sec.Shape()).Edges()
    return [[(p.x, p.y, p.z) for p in (e.positionAt(t / 24.0) for t in range(25))] for e in edges]


def draw_section(parts, origin, normal, axes, path, title, window, notes=()):
    fig, ax = plt.subplots(figsize=(9, 7))
    for name, (shape, col) in parts.items():
        if shape is None:
            continue
        first = True
        for poly in section(shape, origin, normal):
            ax.plot([p[axes[0]] for p in poly], [p[axes[1]] for p in poly], color=col, lw=1.2, label=name if first else None)
            first = False
    ax.set_aspect("equal")
    ax.set_xlim(window[0], window[1]); ax.set_ylim(window[2], window[3])
    ax.set_xlabel("xyz"[axes[0]] + " (mm, dish frame)"); ax.set_ylabel("xyz"[axes[1]] + " (mm, dish frame; z = -6.46 - d)")
    ax.set_title(title, fontsize=10)
    for (x, y, t) in notes:
        ax.annotate(t, (x, y), fontsize=8)
    ax.legend(fontsize=7, loc="upper right")
    ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
    print(path)


def main():
    A, lid, gasket = load("A_base"), load("A_lid"), load("A_gasket")
    wing = load("wing_L_base")
    wlid = load("wing_L_lid")
    pod = load("dock_pod")
    lk = RF["wing_lock"]
    a_half = 115.8
    lx = a_half + lk['lug']['axis_dx']                # the lock screw's axis
    ref = lambda n: load(f"ref_{n}")
    # R1: wing lock section, plane x = lx, axes y (1) and z (2)
    zc = -6.46 - lk['lug']['axis_d']
    draw_section({"A base": (A, "k"), "wing base": (wing, "tab:blue"), "lock screw": (ref("L_lock_screw"), "tab:red"), "lock insert": (ref("L_lock_insert"), "goldenrod"),
                  "shoulder screw": (ref("L_shoulder_0"), "tab:gray")},
                 (lx, 0, 0), (1, 0, 0), (1, 2), OUT / f"{TAG}_R1_lock_section.png",
                 f"R1 wing lock, section x = {lx:.2f}: M3 x {lk['screw_len']:.0f} up through the wing's bottom end into the lug's insert",
                 (-198, -160, zc - 16, zc + 16))
    # R2: lid seam section at the left side wall (plane y = -20), axes x (0) and z (2)
    zt = -6.46 - 49.5
    draw_section({"A base": (A, "k"), "A lid": (lid, "tab:purple"), "gasket": (gasket, "tab:orange"), "wing base": (wing, "tab:blue")},
                 (0, -20.0, 0), (0, 1, 0), (0, 2), OUT / f"{TAG}_R2_lid_seam_side.png",
                 "R2 lid seam, section y = -20 at the +x side wall: lid in the fence, gasket under it",
                 (100, 122, zt - 8, zt + 6))
    # R2b: bottom edge (lip), plane x = 0, axes y and z
    draw_section({"A base": (A, "k"), "A lid": (lid, "tab:purple"), "gasket": (gasket, "tab:orange")},
                 (0.0, 0, 0), (1, 0, 0), (1, 2), OUT / f"{TAG}_R2b_lid_seam_bottom.png",
                 "R2b lid seam, section x = 0 at the bottom wall: lid edge under the 45 degree lip", (-197, -180, zt - 8, zt + 6))
    # R3: dock section, plane x = 122.4, axes y and z
    zd = -6.46 - 26.5
    draw_section({"A base": (A, "k"), "dock pod": (pod, "tab:green"), "spring half": (ref("L_mx_spring"), "tab:red"), "target": (ref("L_mx_target"), "tab:brown"),
                  "wing base": (wing, "tab:blue")},
                 (122.4, 0, 0), (1, 0, 0), (1, 2), OUT / f"{TAG}_R3_dock_section.png",
                 "R3 dock, section x = 122.4: spring half in the pod (0.3 float in soft silicone), target 0.2 short at home", (-132, -80, zd - 28, zd + 28))
    # R3b: dock float, plane y = -100 (across the pod), axes x and z
    draw_section({"A base": (A, "k"), "dock pod": (pod, "tab:green"), "spring half": (ref("L_mx_spring"), "tab:red")},
                 (0, -100.0, 0), (0, 1, 0), (0, 2), OUT / f"{TAG}_R3b_dock_float.png",
                 "R3b dock pod, section y = -100: cavity 0.3 mm round the spring half in x and depth", (110, 132, zd - 26, zd + 26))
    # R4 and R5: shaded (VTK)
    import prelim_trap_render as R
    import vtk  # noqa: F401
    cols = {"A_base": (0.86, 0.86, 0.84), "A_lid": (0.2, 0.21, 0.23), "wing_L_base": (0.55, 0.56, 0.59), "wing_R_base": (0.55, 0.56, 0.59),
            "wing_L_lid": (0.45, 0.46, 0.5), "wing_R_lid": (0.45, 0.46, 0.5), "latch_plate": (0.3, 0.3, 0.32), "stand": (0.35, 0.36, 0.4)}
    refs = {"ref_board": (0.1, 0.42, 0.25), "ref_A0_lfh_pack": (0.16, 0.36, 0.66), "ref_A1_lfh_pack": (0.16, 0.36, 0.66), "ref_pi_pi_board": (0.18, 0.55, 0.34),
            "ref_pi_nvme_base": (0.1, 0.3, 0.2), "ref_board_headers": (0.95, 0.95, 0.9)}
    shapes = {k: load(k) for k in list(cols) + list(refs)}
    # R4: plan from behind with the lid off: board, Pi, packs, posts
    acts = []
    for k in ("A_base", "latch_plate") + tuple(refs):
        if shapes.get(k) is not None:
            acts += R.actor(R.polydata(shapes[k], 0.15), cols.get(k, refs.get(k)))
    R.shot(acts, OUT / f"{TAG}_R4_plan_reserved.png", (0, 0, -1), (0, 1, 0), focal=(0, -80, -30), zoom=1.05)
    # R5: exploded along the assembly axis: lid up 60, packs and board up 30, wings out 40 and down 12 (their slide), latch plate down 30
    ex = {"A_base": (0, 0, 0), "A_lid": (0, 0, -70), "latch_plate": (0, 0, 35), "ref_board": (0, 0, -35), "ref_A0_lfh_pack": (0, 0, -50), "ref_A1_lfh_pack": (0, 0, -50),
          "ref_pi_pi_board": (0, 0, -20), "ref_pi_nvme_base": (0, 0, -20), "wing_L_base": (40, -12, 0), "wing_L_lid": (40, -12, -20), "wing_R_base": (-40, -12, 0), "wing_R_lid": (-40, -12, -20)}
    acts = []
    for k, d in ex.items():
        if shapes.get(k) is not None:
            acts += R.actor(R.polydata(shapes[k].translate(cq.Vector(*d)), 0.15), cols.get(k, refs.get(k, (0.6, 0.6, 0.6))))
    R.shot(acts, OUT / f"{TAG}_R5_exploded.png", (0.5, -0.7, -0.75), (0, 0, -1), focal=(0, -80, -40), zoom=1.0)


if __name__ == "__main__":
    main()
