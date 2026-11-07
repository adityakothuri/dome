"""Audit A5: printability of the print STLs (already in print orientation, bed at z 0) and wall thickness from the STEPs.
Overhang: triangle facing down steeper than 45 deg from vertical (n_z < -cos45), above the bed. Bridges: near-horizontal
down faces (n_z < -0.985) above the bed, grouped into connected regions; span = shorter side of the region's minimum
bounding rectangle (PCA). Walls: ray-cast thickness (audit_p1.thickness) with a 1.6 mm flag."""
import json, struct, sys
from pathlib import Path
import numpy as np
import cadquery as cq
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_p1 as AP  # noqa
STL = ROOT / "stl/print/rev11"

def read(p):
    d = p.read_bytes(); n = struct.unpack("<I", d[80:84])[0]
    a = np.frombuffer(d[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), count=n)
    return a["v"].reshape(-1, 3, 3).astype(float)

def regions(V, mask):
    idx = np.where(mask)[0]
    if len(idx) == 0: return []
    keys = np.round(V[idx].reshape(-1, 3), 3)
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    tri_v = inv.reshape(-1, 3)
    rows = np.repeat(np.arange(len(idx)), 3); cols = tri_v.ravel()
    A = coo_matrix((np.ones(len(rows)), (rows, cols + len(idx))), shape=(len(idx) + inv.max() + 1,) * 2)
    n, lab = connected_components(A + A.T, directed=False)
    out = []
    for k in np.unique(lab[:len(idx)]):
        t = idx[lab[:len(idx)] == k]
        P = V[t].reshape(-1, 3)
        xy = P[:, :2] - P[:, :2].mean(0)
        if len(xy) > 2:
            w, vec = np.linalg.eigh(np.cov(xy.T)); proj = xy @ vec
            ext = proj.max(0) - proj.min(0)
        else:
            ext = np.array([0, 0])
        cr = np.cross(V[t, 1] - V[t, 0], V[t, 2] - V[t, 0])
        out.append(dict(area=float(0.5 * np.linalg.norm(cr, axis=1).sum()), span=float(min(ext)), length=float(max(ext)),
                        z=float(P[:, 2].mean()), center=[round(float(c), 1) for c in P.mean(0)]))
    return out

res = {}
for p in sorted(STL.glob("*.stl")):
    V = read(p)
    cr = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); ar = 0.5 * np.linalg.norm(cr, axis=1)
    nz = cr[:, 2] / np.maximum(2 * ar, 1e-12)
    zmin = V[:, :, 2].min(1)
    above = zmin > 0.2
    over = above & (nz < -np.cos(np.radians(45))) & (ar > 1e-4)
    bridge = above & (nz < -0.985) & (ar > 1e-4)
    br = [r for r in regions(V, bridge) if r["area"] > 1.0]
    ov = [r for r in regions(V, over & ~bridge) if r["area"] > 1.0]
    res[p.stem] = dict(overhang_area_mm2=round(float(ar[over].sum()), 0), n_overhang_regions=len(ov),
                       bridges_over_15=[r for r in br if r["span"] > 15.0],
                       max_bridge_span=round(max([r["span"] for r in br], default=0), 1),
                       steep_overhang_regions=sorted(ov, key=lambda r: -r["area"])[:8])
    print(p.stem, "overhang mm2", res[p.stem]["overhang_area_mm2"], "max bridge", res[p.stem]["max_bridge_span"],
          "bridges>15:", [(round(r["span"], 1), round(r["length"], 1), r["center"]) for r in res[p.stem]["bridges_over_15"]])
# walls
names = ["a_shell", "a_cover", "adapter", "well_cover", "b_side_r", "b_side_r_lid", "stand_panel", "stand_bar"]
for n in names:
    s = cq.importers.importStep(str(ROOT / f"step/rev11/dome_p1r11_{n}.step")).val()
    t, wedge, miss = AP.thickness(s, n=2500)
    tt = np.array([q[0] for q in t]); pts = np.array([q[1] for q in t])
    thin = pts[tt < 1.55]
    # cluster the thin points coarsely (5 mm grid) to name locations
    cells = {}
    for q, th in zip(pts[tt < 1.55], tt[tt < 1.55]):
        k = tuple((q // 8).astype(int)); cells.setdefault(k, []).append(th)
    top = sorted(cells.items(), key=lambda kv: -len(kv[1]))[:8]
    res.setdefault("walls", {})[n] = dict(median=round(float(np.median(tt)), 2), p5=round(float(np.percentile(tt, 5)), 2),
        pct_under_1p6=round(float(np.mean(tt < 1.55) * 100), 1), pct_under_1p2=round(float(np.mean(tt < 1.2) * 100), 1),
        thin_clusters=[dict(cell_center_mm=[int(c * 8 + 4) for c in k], n=len(v), min_t=round(min(v), 2)) for k, v in top])
    print("walls", n, res["walls"][n]["median"], res["walls"][n]["pct_under_1p6"], "% <1.6", res["walls"][n]["thin_clusters"][:4])
json.dump(res, open(ROOT / "reports/rev11/audit/a5_print.json", "w"), indent=1)
