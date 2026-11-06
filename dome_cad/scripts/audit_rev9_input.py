"""Rev10 step 1: audit the rev9 hand-off STEP (Dome_P1_rev9_full_assembly.step, the ground pose on the kickstand).

  * lists every product in the STEP with its bounding box and volume, in the file's own frame (Z up, ground Z 0)
  * undoes the ground pose (PROP_TILT about A's tail edge) so each part's box is also given in the dish frame, where the
    parts are square to the axes and the boxes are their real sizes
  * measures A's usable internal cavity by booleans: A's closed outer body minus every printed part of A and minus the
    rear-corner pockets (which are open to the outside), not the bounding box
  * writes reports/rev10/rev9_input_audit.md and reports/rev10/rev9_input.json

Run: .venv/bin/python scripts/audit_rev9_input.py [path/to/Dome_P1_rev9_full_assembly.step]
"""
import json
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_A_v41_cq as A   # noqa: E402
import build_p1_cq as M      # noqa: E402
import layout_p1 as L        # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "rev10"
DEFAULT = ROOT / "step" / "dome_p1_ground.step"

# the table Adi measured (6 Nov), ground frame: name -> (size x, y, z)
ADI = {"a_shell": (151.2, 203.7, 177.3), "a_cover": (151.2, 157.8, 111.7), "adapter": (151.2, 122.1, 86.8),
       "well_cover": (57.0, 29.9, 23.1), "brick_A": (140.6, 85.8, 83.6), "pi_stack": (88.0, 73.7, 68.3),
       "pcb_zone": (94.0, 51.5, 42.6), "heat_plate": (100.0, 60.7, 43.8), "powerpole_a_R": (8.4, 29.2, 27.1),
       "friction_hinge_R": (40.0, 22.0, 22.0), "stand_panel": (149.2, 111.0, 66.0), "stand_bar": (139.0, 38.1, 29.4),
       "b_side_r": (78.8, 181.5, 156.9), "b_side_r_lid": (59.8, 141.4, 99.7), "brick_R": (56.0, 152.0, 133.5),
       "starlink_mini": (260.0, 251.4, 181.3)}

Z0 = -9.5 - L.D


def unground(s):
    """Ground pose (assemble_p1.main) back to the dish frame."""
    return s.translate(cq.Vector(0, L.Y_TAIL, Z0)).rotate(cq.Vector(0, L.Y_TAIL, Z0), cq.Vector(1, L.Y_TAIL, Z0), -L.PROP_TILT)


def leaves(asm, prefix=""):
    """(name, shape) for every leaf of an imported assembly, with its location applied."""
    out = []
    for name, sub in asm.traverse():
        if sub.obj is None:
            continue
        shapes = sub.obj.vals() if isinstance(sub.obj, cq.Workplane) else [sub.obj]
        loc = cq.Location()
        p = sub
        while p is not None:              # accumulate locations up the tree
            loc = p.loc * loc
            p = p.parent
        for s in shapes:
            if isinstance(s, cq.Shape):
                out.append((name.split("/")[-1], s.moved(loc)))
    return out


def bb(s):
    b = s.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def main(path):
    OUT.mkdir(parents=True, exist_ok=True)
    asm = cq.Assembly.importStep(str(path))
    parts = {}
    for n, s in leaves(asm):
        parts[n] = s if n not in parts else cq.Compound.makeCompound([parts[n], s])
    rows, data = [], {}
    for n, s in parts.items():
        g, d = bb(s), bb(unground(s))
        size_g = tuple(round(g[2 * i + 1] - g[2 * i], 1) for i in range(3))
        size_d = tuple(round(d[2 * i + 1] - d[2 * i], 1) for i in range(3))
        vol = s.Volume() / 1000.0
        nsol = len(s.Solids())
        valid = s.isValid()
        adi = ADI.get(n)
        diff = "" if adi is None else max(abs(a - b) for a, b in zip(adi, size_g))
        data[n] = dict(ground_bbox=[round(v, 2) for v in g], ground_size=size_g, dish_bbox=[round(v, 2) for v in d],
                       dish_size=size_d, volume_cm3=round(vol, 2), solids=nsol, valid=valid,
                       adi_size=adi, max_diff_vs_adi=None if diff == "" else round(diff, 2))
        rows.append((n, size_g, size_d, vol, nsol, valid, adi, diff))

    # ---------------- cavity ----------------
    def h2d(s):
        return A.oriented(A.to_dish(s))
    body_h = M.poly_prism(M.a_plan(), 0.0, L.D, r=L.R_V).intersect(M.envelope(L.Y_TAIL - 5, L.Y_THIN + 5, inset=0.0))
    body = h2d(body_h)
    # A's printed parts and the plate, from the file, back in the dish frame
    a_parts = [unground(parts[n]) for n in ("a_shell", "a_cover", "adapter", "well_cover") if n in parts]
    cav = body
    for p in a_parts:
        cav = cav.cut(p)
    # pockets open to the outside: the corner pockets (pack block) and the dovetail grooves
    b = L.CONN_BLOCK
    for sx in (1, -1):
        pk = M.pocket_box(b["cl"] + 0.01, -12.0, L.CONN["s_face"])
        pk = pk if sx > 0 else pk.mirror("YZ")
        cav = cav.cut(h2d(pk))
    sols = sorted(cav.Solids(), key=lambda s: -s.Volume())
    main_cav = sols[0]
    cav_v = main_cav.Volume() / 1000.0
    cb = bb(main_cav)
    body_v = body.Volume() / 1000.0
    other = [round(s.Volume() / 1000.0, 2) for s in sols[1:6]]
    # what sits in the cavity in rev9
    inside = {}
    for n in ("brick_A", "pi_stack", "pcb_zone", "heat_plate"):
        if n in parts:
            inside[n] = round(unground(parts[n]).intersect(main_cav).Volume() / 1000.0, 1)
    data["_cavity"] = dict(body_cm3=round(body_v, 1), cavity_cm3=round(cav_v, 1), cavity_bbox_dish=[round(v, 1) for v in cb],
                           smaller_voids_cm3=other, contents_cm3=inside)

    # ---------------- report ----------------
    t = []
    t.append("# Rev9 input audit (step 1 of rev10)\n")
    t.append(f"File: `{path.name}`. It is byte-identical to `step/dome_p1_ground.step` (rev9, 3 Nov), the system standing on "
             f"its kickstand at {L.PROP_TILT:.0f} deg with the ground at Z 0. Generated by `scripts/audit_rev9_input.py`.\n")
    t.append(f"**{len(parts)} leaf products** found (the file also has 2 grouping nodes, `contents` and the top assembly, "
             "which hold no geometry).\n")
    t.append("## Why the sizes in the table look too big\n")
    t.append(f"The file is tilted {L.PROP_TILT:.0f} deg about A's tail edge, so every part's bounding box is the box around a "
             "tilted part. A brick that is really 140 x 56 x 65 measures 140.6 x 85.8 x 83.6 that way. The right-hand column "
             "undoes the tilt (dish frame: x across the dish, y up the dish, z out of the sky face), where the boxes are the "
             "real part sizes.\n")
    t.append("| Product | Ground-frame box (X x Y x Z) | Your table | Max diff | Dish-frame box (real size) | Volume cm3 | Solids | Valid |")
    t.append("|---|---|---|---|---|---|---|---|")
    for n, sg, sd, vol, ns, ok, adi, diff in sorted(rows, key=lambda r: r[0]):
        f = lambda v: " x ".join(f"{x:.1f}" for x in v)  # noqa: E731
        t.append(f"| {n} | {f(sg)} | {'' if adi is None else f(adi)} | {'' if diff == '' else f'{diff:.1f}'} | {f(sd)} | "
                 f"{vol:.1f} | {ns} | {'yes' if ok else 'NO'} |")
    t.append("")
    worst = max((r[7] for r in rows if r[7] != ""), default=0)
    t.append(f"Largest difference against your table: **{worst:.1f} mm** (your numbers are rounded to 0.1 mm).\n")
    t.append("## Usable cavity inside A\n")
    t.append(f"A's closed outer body (outline, h 0 to {L.D:.0f}) is {body_v:.0f} cm3. Taking away the shell, cover, adapter and "
             f"well cover, and the two rear-corner pockets (open to the outside: the packs' connector blocks go in there), "
             f"leaves one connected air space of **{cav_v:.0f} cm3**. That is the space anything inside A can use. "
             f"Its box in the dish frame is x {cb[0]:.1f}..{cb[1]:.1f}, y {cb[2]:.1f}..{cb[3]:.1f}, z {cb[4]:.1f}..{cb[5]:.1f}.\n")
    if other:
        t.append(f"Smaller closed voids (not usable, e.g. inside bosses): {other} cm3.\n")
    t.append("Rev9 contents inside that space (cm3): " + ", ".join(f"{k} {v}" for k, v in inside.items()) + ".\n")
    (OUT / "rev9_input_audit.md").write_text("\n".join(t))
    (OUT / "rev9_input.json").write_text(json.dumps(data, indent=1))
    print("\n".join(t))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
