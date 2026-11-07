"""Benchmark: ASA cantilever 100 x 10 x 10, fixed at x=0, 10 N tip load (-z) spread on the end face.
Beam theory: tip deflection FL^3/(3EI) (+ shear correction), bending stress at x = 50 mm: M c / I."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fealib as F
here = Path(__file__).resolve().parent; out = here.parent / "out"
E, nu, L, b, h, P = F.ASA["E"], F.ASA["nu"], 100.0, 10.0, 10.0, 10.0
I = b * h ** 3 / 12; G = E / (2 * (1 + nu))
d_th = P * L ** 3 / (3 * E * I) + P * L / (5 / 6 * G * b * h)
s_th = P * 50 * (h / 2) / I
rows = []
for hmax in (5.0, 2.5, 1.5):
    m = F.mesh_step(here / "bench_beam.step", hmax)
    N = m["nodes"]
    fixed = np.where(N[:, 0] < 1e-6)[0]
    tri, _, _ = F.surf_select(m, lambda c, n: c[0] > L - 1e-6)
    f, A = F.nodal_force(m, tri, P, direction=(0, 0, -1))
    inp = out / f"bench_{hmax}.inp"
    F.write_inp(inp, m, F.ASA, fixed=fixed, forces=f)
    r = F.run(inp)
    tipn = np.where(N[:, 0] > L - 1e-6)[0]
    d = float(-np.mean(r["DISP"][tipn, 2]))
    mid = np.where((abs(N[:, 0] - 50) < hmax * 0.6) & (abs(N[:, 2] - h / 2) < 1e-6))[0]
    s = float(np.mean(np.abs(r["STRESS"][mid, 0])))
    rows.append(dict(hmax=hmax, elems=len(m["tet"]), tip_mm=round(d, 4), sxx_mid_MPa=round(s, 3)))
    print(rows[-1], flush=True)
res = dict(theory=dict(tip_mm=round(d_th, 4), sxx_mid_MPa=round(s_th, 3)), runs=rows,
           err_tip_pct=round(100 * (rows[-1]["tip_mm"] - d_th) / d_th, 2), err_s_pct=round(100 * (rows[-1]["sxx_mid_MPa"] - s_th) / s_th, 2))
print(res)
json.dump(res, open(out / "k_bench.json", "w"), indent=1)
