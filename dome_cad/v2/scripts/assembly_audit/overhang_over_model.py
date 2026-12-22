"""Overhangs that sit over the part itself (Adi, 15 Dec: supports only where they can be reached). With supports from the bed only, every
overhang whose straight-down line meets the part prints with nothing under it, so it must be self-supporting: steeper than 45 degrees, or
a short bridge. This lists the flat ones (more than 45 degrees from vertical) by patch, with the span a bridge would have to cross.
Run from dome_cad/: .venv/bin/python v2/scripts/assembly_audit/overhang_over_model.py <part> [max_bridge_mm]"""
import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import sys, json
import numpy as np, trimesh
part = sys.argv[1]; MAXB = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
m = trimesh.load(f"v2/out/print_{KIT}/{part}.stl")
n, c, a = m.face_normals, m.triangles_center, m.area_faces
sel = np.where((n[:, 2] < -np.cos(np.radians(45))) & (c[:, 2] > m.bounds[0][2] + 0.3))[0]
org = c[sel] - np.array([0, 0, 0.02])
hit = m.ray.intersects_any(org, np.tile([0, 0, -1.0], (len(sel), 1)))
om = sel[hit]                                       # over the model
adj = m.face_adjacency
mask = np.zeros(len(m.faces), bool); mask[om] = True
adj = adj[mask[adj[:, 0]] & mask[adj[:, 1]]]
lab = trimesh.graph.connected_component_labels(adj, node_count=len(m.faces))
rows = []
for l in np.unique(lab[om]):
    f = om[lab[om] == l]
    ar = float(a[f].sum())
    if ar < 4:
        continue
    v = m.triangles[f].reshape(-1, 3)
    xy = v[:, :2] - v[:, :2].mean(0)
    w, U = np.linalg.eigh(np.cov(xy.T)) if len(xy) > 2 else (np.ones(2), np.eye(2))
    pr = xy @ U
    span = float(np.ptp(pr[:, 0])); length = float(np.ptp(pr[:, 1]))
    flat = float(np.mean(n[f, 2] < -0.97))
    rows.append(dict(area=round(ar, 1), span=round(span, 1), length=round(length, 1), z=round(float(v[:, 2].mean()), 1),
                     at=[round(float(x), 1) for x in v.mean(0)], flat_share=round(flat, 2), ok=span <= MAXB))
rows.sort(key=lambda r: (r["ok"], -r["area"]))
bad = [r for r in rows if not r["ok"]]
print(f"{part}: {len(rows)} overhang patches over the part itself; {len(bad)} wider than a {MAXB} mm bridge")
for r in bad[:25]:
    print("  ", r)
json.dump(dict(part=part, max_bridge=MAXB, patches=rows), open(f"v2/state/overhang_over_model_{part}.json", "w"), indent=1)
