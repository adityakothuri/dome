"""K2: hinge leaf screws into captured M4 nuts (panel; the bar is the same pocket in a 6.5 mm part resting on the cover).
Load: the largest moment the hinge can pass before it slips, E6-10-224F-50 at +20 %: 2.7 x 1.2 = 3.24 N m per hinge. Worst lever:
the leaf pivots on its far edge (20 mm from the axis) with the screw row 14 mm from the axis, giving 6 mm, so the 2 screws carry
3.24 / 0.006 = 540 N, 270 N each. Each nut pulls up (-z, toward the leaf face) on its pocket ceiling. The leaf face (z = -102)
over the leaf footprint is held in z (the leaf and screw head clamp the skin). The far cut faces of the block (x 15, x 61, y -91)
are fixed: the rest of the panel. Peak reported excluding hex-corner nodes (sharp re-entrant corners in CAD, singular)."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fealib as F
here = Path(__file__).resolve().parent; out = here.parent / "out"; img = here.parent / "img"
P_NUT = 3.24 / 0.006 / 2
NUTS = [(29.1, -74.0), (46.9, -74.0)]
Z_CEIL = -96.0 - 3.4
rows = []
for hmax, hl in ((3.0, 1.2), (2.0, 0.8), (1.6, 0.6)):
    ref = [(x, y, Z_CEIL, 6, hl) for x, y in NUTS]
    m = F.mesh_step(here / "panel_nut_block.step", hmax, refine=ref)
    N = m["nodes"]
    fixed = [i for i, p in enumerate(N) if abs(p[0] - 15) < 1e-3 or abs(p[0] - 61) < 1e-3 or abs(p[1] + 91) < 1e-3]
    top = {i: [3] for i, p in enumerate(N) if abs(p[2] + 102) < 1e-3 and 19 <= p[0] <= 57 and -80 <= p[1] <= -66}
    forces = {}
    for x, y in NUTS:
        tri, _, _ = F.surf_select(m, lambda c, n, x=x, y=y: abs(c[2] - Z_CEIL) < 0.05 and 2.3 < np.hypot(c[0] - x, c[1] - y) < 4.3)
        f, A = F.nodal_force(m, tri, P_NUT, direction=(0, 0, -1))
        for k, v in f.items(): forces[k] = forces.get(k, 0) + v
    inp = out / f"k2_{hmax}.inp"
    F.write_inp(inp, m, F.ASA, fixed=fixed, fixed_dofs=top, forces=forces)
    r = F.run(inp)
    # exclude nodes within 0.6 mm of a hex corner (corner radius 4.157 from the nut centre)
    excl = [i for i, p in enumerate(N) for x, y in NUTS if abs(np.hypot(p[0] - x, p[1] - y) - 4.157) < 0.6
            and abs(((np.degrees(np.arctan2(p[1] - y, p[0] - x)) + 360) % 60) - 0) < 8 or
            abs(((np.degrees(np.arctan2(p[1] - y, p[0] - x)) + 360) % 60) - 60) < 8] if False else \
           [i for i, p in enumerate(N) if any(min(np.hypot(p[0] - (x + 4.157 * np.cos(np.radians(a))), p[1] - (y + 4.157 * np.sin(np.radians(a))))
                                                   for a in range(0, 360, 60)) < 0.6 for x, y in NUTS)]
    excl += fixed
    pk, i, loc = F.peak(r, m, exclude=excl)
    s = r["STRESS"][:len(N)]
    szz = s[:, 2].copy(); szz[excl] = -1e9
    rows.append(dict(hmax=hmax, local=hl, elems=len(m["tet"]), peak_vm=round(pk, 2), at=[round(v, 2) for v in loc],
                     raw_peak=round(float(np.nanmax(r["VM"][:len(N)])), 2), max_tension_z=round(float(np.nanmax(szz)), 2),
                     umax=round(float(np.nanmax(np.linalg.norm(r["DISP"][:len(N), :3], axis=1))), 4)))
    print(rows[-1], flush=True)
F.plot(m, r, img / "k2_nut_pockets.png", f"K2 panel nut pockets: 270 N per nut (hinge slip), peak {pk:.1f} MPa (hex corners excluded)", mark=loc, zarrow=(0, 0, -1), view=(0.4, 0.3, 1))
bearing = P_NUT / (np.sqrt(3) / 2 * 7.0 ** 2 - np.pi * 2.25 ** 2)
res = dict(case="K2 nut pockets", P_per_nut=round(P_NUT, 1), runs=rows, hand=dict(bearing_MPa=round(bearing, 2)),
           conv_change_pct=round(100 * abs(rows[-1]["peak_vm"] - rows[-2]["peak_vm"]) / rows[-1]["peak_vm"], 1))
pk = rows[-1]["peak_vm"]; tz = max(rows[-1]["max_tension_z"], 1e-3)
res["SF"] = dict(xy_23C=round(F.ASA["s_xy"] / pk, 2), xy_60C=round(F.ASA["s_xy"] * F.HOT["s"] / pk, 2),
                 z_inter_23C=round(F.ASA["s_inter"] / tz, 2), z_inter_60C=round(F.ASA["s_inter"] * F.HOT["s"] / tz, 2))
print(res); json.dump(res, open(out / "k2_nut_pockets.json", "w"), indent=1)
