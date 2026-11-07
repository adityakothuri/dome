"""K1: kickstand panel bending. Panel (rev11, folded frame, dish coordinates: outer/leaf face z = -102, cover face z = -96)
held by the two hinge leaves (leaf contact patches x 19..57 (+mirror), y -80..-66 on z = -102, taken as rigid), loaded at the
rounded foot (y < -188.5) by the largest foot force the hinges can transmit before they slip:
N_max = 2 x 2.7 N m x 1.2 (E6-10-224F-50 forward torque +20 %) / (y_foot - y_hinge) at 25 deg (120.1 mm) = 54 N,
split at the panel angle to the ground (beta = atan(48.7 / 120.1) = 22.1 deg): 50.0 N normal (toward the cover side, +z),
20.4 N along the panel (+y, toward the hinge); plus 10 N lateral (x) from a side bump. Peak reported away from the rigid
patch edge (nodes within 1.5 mm of the patch boundary excluded: rigid-patch singularity)."""
import sys, json, math
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fealib as F
here = Path(__file__).resolve().parent; out = here.parent / "out"; img = here.parent / "img"
Nmax = 2 * 2.7 * 1.2 * 1000 / 120.1; beta = math.atan(48.7 / 120.1)
Fn, Fa, Fl = Nmax * math.cos(beta), Nmax * math.sin(beta), 10.0
def in_patch(p, grow=0.0):
    return (19 - grow <= abs(p[0]) <= 57 + grow) and (-80 - grow <= p[1] <= -66 + grow) and abs(p[2] + 102) < 1e-3
rows = []
for hmax, hl in ((6.0, 2.0), (4.0, 1.2), (3.0, 0.8), (2.4, 0.55)):
    ref = [(sx * x, -80, -99, 6, hl) for sx in (1, -1) for x in (19, 57)] + [(sx * 38, -80, -99, 10, hl) for sx in (1, -1)]
    m = F.mesh_step(here / "panel_folded.step", hmax, refine=ref)
    N = m["nodes"]
    fixed = [i for i, p in enumerate(N) if in_patch(p)]
    tri, _, _ = F.surf_select(m, lambda c, n: c[1] < -188.5)
    f1, A = F.nodal_force(m, tri, Fn, direction=(0, 0, 1))
    f2, _ = F.nodal_force(m, tri, Fa, direction=(0, 1, 0))
    f3, _ = F.nodal_force(m, tri, Fl, direction=(1, 0, 0))
    forces = {k: f1.get(k, 0) + f2.get(k, 0) + f3.get(k, 0) for k in set(f1) | set(f2) | set(f3)}
    inp = out / f"k1_{hmax}.inp"
    F.write_inp(inp, m, F.ASA, fixed=fixed, forces=forces)
    r = F.run(inp)
    excl = [i for i, p in enumerate(N) if in_patch(np.array([p[0], p[1], -102.0]), 1.5) and abs(p[2] + 102) < 1.6]
    pk, i, loc = F.peak(r, m, exclude=excl)
    raw = float(np.nanmax(r["VM"][:len(N)]))
    # through-thickness (print Z = panel normal) tension, away from the patch
    szz = r["STRESS"][:len(N), 2].copy(); szz[excl] = -1e9
    rows.append(dict(hmax=hmax, local=hl, elems=len(m["tet"]), peak_vm_excl=round(pk, 2), at=[round(v, 1) for v in loc],
                     raw_peak_vm=round(raw, 2), max_szz=round(float(np.nanmax(szz)), 2), szz_at=[round(v, 1) for v in N[int(np.nanargmax(szz))]],
                     foot_defl_mm=round(float(np.nanmax(np.linalg.norm(r["DISP"][:len(N), :3], axis=1))), 3)))
    print(rows[-1], flush=True)
umax = F.plot(m, r, img / "k1_panel.png", f"K1 panel: foot load {Nmax:.0f} N (hinge slip limit), peak {pk:.1f} MPa (rigid-patch edge excluded)", mark=loc, zarrow=(0, 0, -1), view=(0.3, -1, 0.8))
# hand check: cantilever plate from the patch line (y -80) to the foot (y -190), width 149, t 6 (minus nothing)
M = Fn * (190 - 80); sig_hand = 6 * M / (149 * 6 ** 2)
# load enters through two 38 mm patches: peak near the patch ~ M / (2 x 38 effective width + spread)
sig_hand_patch = 6 * M / ((2 * 38 + 2 * 2 * 20) * 6 ** 2)
res = dict(case="K1 panel", loads=dict(N_max=round(Nmax, 1), normal=round(Fn, 1), axial=round(Fa, 1), lateral=Fl), runs=rows,
           hand=dict(sigma_full_width=round(sig_hand, 2), sigma_patch_spread=round(sig_hand_patch, 2)),
           conv_change_pct=round(100 * abs(rows[-1]["peak_vm_excl"] - rows[-2]["peak_vm_excl"]) / rows[-1]["peak_vm_excl"], 1))
pk = rows[-1]["peak_vm_excl"]
res["SF"] = dict(xy_23C=round(F.ASA["s_xy"] / pk, 2), xy_60C=round(F.ASA["s_xy"] * F.HOT["s"] / pk, 2),
                 z_inter_23C=round(F.ASA["s_inter"] / max(rows[-1]["max_szz"], 1e-3), 2), z_inter_60C=round(F.ASA["s_inter"] * F.HOT["s"] / max(rows[-1]["max_szz"], 1e-3), 2))
print(res)
json.dump(res, open(out / "k1_panel.json", "w"), indent=1)
