"""Where does the slicer put supports, and can a 4 mm tool (pliers tip, pick) reach each one?  (Adi, 15 Dec: on the TEDx wing the supports
inside the shoulders could not be removed.)  Run from dome_cad/: .venv/bin/python v2/scripts/assembly_audit/trapped_supports.py <part> [probe_mm]
Reads v2/out/print_kitV/<part>.stl (print orientation) and v2/out/slice_kitV/<part>/plate_1.gcode (OrcaSlicer, from kit_print_audit.py).
Air reachable = air a probe of the given diameter can reach from outside the part (erode air, flood from outside, dilate back)."""
import os as _os
KIT = _os.environ.get("DOME_KIT", "kitV")
import sys, re, json
import numpy as np, trimesh
from scipy import ndimage
part = sys.argv[1]; probe = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
mesh = trimesh.load(_os.environ.get("MESH_DIR", f"v2/out/print_{KIT}") + f"/{part}.stl")   # MESH_DIR / SLICE_DIR: audit the P1S plates (scaled meshes)
P = 1.0
vox = mesh.voxelized(P).fill()
occ = vox.matrix.copy()
pad = int(probe / P) + 2
occ = np.pad(occ, pad)
origin = vox.translation - pad * P              # centre of voxel [0,0,0]
air = ~occ
r = int(round(probe / 2 / P))
ball = np.zeros((2 * r + 1,) * 3, bool)
g = np.indices(ball.shape) - r
ball[(g ** 2).sum(0) <= r * r] = True
core = ndimage.binary_erosion(air, ball, border_value=1)   # beyond the grid is open air
lab, n = ndimage.label(core)
assert core[0, 0, 0] and lab[0, 0, 0] > 0
outside = lab == lab[0, 0, 0]
reach = ndimage.binary_dilation(outside, ball) & air
# the bed (z below the part) counts as outside, the slicer's support starts there
# --- g-code: support extrusions
z = 0.0; typ = ""; x = y = 0.0; pts = []; walls = []; wallz = []
for line in open(_os.environ.get("SLICE_DIR", f"v2/out/slice_{KIT}") + f"/{part}/plate_1.gcode"):
    if line.startswith(("; FEATURE:", ";TYPE:")):
        typ = line.split(":", 1)[1].strip(); continue
    if line.startswith(("; Z_HEIGHT:", ";Z:")):
        z = float(line.split(":", 1)[1]); continue
    if line.startswith(("G1", "G0")):
        m = dict((k, float(v)) for k, v in re.findall(r"([XYZE])([-\d.]+)", line))
        nx, ny = m.get("X", x), m.get("Y", y)
        if "E" in m and m["E"] > 0:
            if "Support" in typ:
                pts.append(((x + nx) / 2, (y + ny) / 2, z))
            elif typ == "Outer wall":
                walls.append((nx, ny)); wallz.append(z)
        x, y = nx, ny
pts = np.array(pts); walls = np.array(walls)
# g-code XY -> STL XY: the slicer may turn the part when it arranges it. Try the four quarter turns (and mirror, to be safe),
# align bounding boxes, score by how many outer-wall points of the middle layers lie on the mesh surface.
wz = np.array(wallz)
mid = (wz > 0.3 * wz.max()) & (wz < 0.7 * wz.max())
wsel = np.c_[walls[mid], wz[mid]][:: max(1, mid.sum() // 3000)]
best = None
for k in range(4):
    for mir in (1, -1):
        c, s_ = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2)
        R = np.array([[c, -s_], [s_, c]]) @ np.diag([mir, 1])
        w2 = walls[mid] @ R.T
        sec = mesh.section(plane_origin=[0, 0, float(np.median(wz[mid]))], plane_normal=[0, 0, 1]).bounds[:, :2]
        o = (sec[0] + sec[1]) / 2 - (np.percentile(w2, 0.5, 0) + np.percentile(w2, 99.5, 0)) / 2
        q = np.c_[wsel[:, :2] @ R.T + o, wsel[:, 2]]
        d = np.abs(trimesh.proximity.signed_distance(mesh, q))
        sc = float(np.mean(d < 0.6))
        if best is None or sc > best[0]:
            best = (sc, R, o, k, mir)
sc, R, off, k, mir = best
print(f"g-code to part: {k * 90} deg turn, mirror {mir}, {sc:.0%} of outer-wall points on the surface")
pts[:, :2] = pts[:, :2] @ R.T + off
idx = np.floor((pts - origin) / P + 0.5).astype(int)
ok = (idx >= 0).all(1) & (idx < np.array(reach.shape)).all(1)
inr = np.zeros(len(pts), bool)
inr[ok] = reach[idx[ok, 0], idx[ok, 1], idx[ok, 2]]
# A support tree comes out in one piece if any part of it can be gripped: group the support into connected pieces (1 mm grid,
# touching voxels) and call a piece trapped only if no voxel of it is reachable.
sup = np.zeros(reach.shape, bool)
sup[idx[ok, 0], idx[ok, 1], idx[ok, 2]] = True
plab, pn = ndimage.label(sup, structure=np.ones((3, 3, 3)))
free = np.unique(plab[sup & reach])
pid = np.zeros(len(pts), int); pid[ok] = plab[idx[ok, 0], idx[ok, 1], idx[ok, 2]]
piece_ok = np.isin(pid, free) | ~ok            # off the grid = outside the part's box, in the open
n_pieces = pn; n_trapped = len(set(range(1, pn + 1)) - set(free.tolist()))
trapped = pts[~piece_ok]
print(f"{part}: {len(pts)} support segments in {n_pieces} pieces; {n_trapped} pieces ({len(trapped)} segments) have no part a {probe} mm tool can reach"
      f" ({int((~inr).sum())} segments individually out of reach)")
inr = piece_ok
# cluster the trapped ones
if len(trapped):
    q = np.floor(trapped / 5.0).astype(int)
    keys, cnt = np.unique(q, axis=0, return_counts=True)
    m = np.zeros(reach.shape, bool)
    lab2, n2 = ndimage.label(ndimage.binary_dilation(np.isin(np.arange(1), [0]) if False else np.zeros(1), iterations=0)) if False else (None, 0)
    from collections import defaultdict
    groups = []
    used = set()
    pts_t = trapped
    # simple single-link clustering at 3 mm
    from scipy.cluster.hierarchy import fcluster, linkage
    if len(pts_t) > 1:
        sel = pts_t if len(pts_t) < 6000 else pts_t[np.random.default_rng(0).choice(len(pts_t), 6000, replace=False)]
        cl = fcluster(linkage(sel, "single"), 3.0, "distance")
        for c in np.unique(cl):
            s = sel[cl == c]
            groups.append(dict(n=int(len(s)), x=[round(float(s[:, 0].min()), 1), round(float(s[:, 0].max()), 1)], y=[round(float(s[:, 1].min()), 1), round(float(s[:, 1].max()), 1)], z=[round(float(s[:, 2].min()), 1), round(float(s[:, 2].max()), 1)]))
    groups.sort(key=lambda g: -g["n"])
    for gq in groups[:15]:
        print("  trapped:", gq)
    json.dump(dict(part=part, probe=probe, support=len(pts), trapped=len(trapped), groups=groups), open(f"v2/state/supports_{part}.json", "w"), indent=1)

# picture: the part in grey (sections) with reachable support (green) and trapped support (red), three views
if "--png" in sys.argv:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(21, 8))
    V = mesh.vertices
    good = pts[inr]
    for a, (i, j, nm) in zip(ax, ((0, 1, "top (print x, y)"), (0, 2, "front (x, z)"), (1, 2, "side (y, z)"))):
        a.scatter(V[:, i], V[:, j], s=0.2, c="0.8")
        a.scatter(good[::7, i], good[::7, j], s=0.5, c="tab:green")
        a.scatter(trapped[::3, i], trapped[::3, j], s=0.8, c="tab:red")
        a.set_aspect("equal"); a.set_title(nm); a.grid(alpha=0.3)
    fig.suptitle(f"{part}: support the slicer adds (green reachable, red NOT reachable with a {probe} mm tool)")
    fig.savefig(f"v2/out/assembly_audit_{part}_supports.png", dpi=80, bbox_inches="tight")
