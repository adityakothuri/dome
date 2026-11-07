"""Audit A2: per-part B-rep validity of step/rev11 and STL vs STEP volume. Read-only on sources."""
import json, sys, struct
from pathlib import Path
import numpy as np
import cadquery as cq
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
from OCP.TopTools import TopTools_HSequenceOfShape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_SHELL
from OCP.BRep import BRep_Tool
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

ROOT = Path(__file__).resolve().parents[4]
STEP = ROOT / "step/rev11"; STL = ROOT / "stl/print/rev11"
OUT = ROOT / "reports/rev11/audit"
PARTS = ["a_shell", "a_cover", "adapter", "well_cover", "heat_plate", "stand_bar", "stand_panel",
         "b_side_r", "b_side_l", "b_side_r_lid", "b_side_l_lid"]

def stl_volume(p):
    data = p.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    if len(data) == 84 + 50 * n:
        a = np.frombuffer(data[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), count=n)
        v = a["v"].reshape(-1, 3, 3).astype(float)
    else:
        pts = [list(map(float, l.split()[1:])) for l in p.read_text().splitlines() if l.strip().startswith("vertex")]
        v = np.array(pts).reshape(-1, 3, 3)
    vol = np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6
    # open-edge count
    keys = np.round(v, 4).reshape(-1, 3)
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    tri = inv.reshape(-1, 3)
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    ext = v.reshape(-1, 3).max(0) - v.reshape(-1, 3).min(0)
    return abs(vol), int((cnt != 2).sum()), len(tri), sorted(np.round(ext, 2))

rows = []
for p in PARTS:
    s = cq.importers.importStep(str(STEP / f"dome_p1r11_{p}.step")).val()
    sh = s.wrapped
    solids = s.Solids()
    valid = BRepCheck_Analyzer(sh).IsValid()
    # free (open) edges across the shape
    fb = ShapeAnalysis_FreeBounds(sh, 1e-6, False, False)
    free = 0
    ex = TopExp_Explorer(fb.GetOpenWires(), TopAbs_EDGE)
    while ex.More(): free += 1; ex.Next()
    small = 0
    for f in s.Faces():
        if f.Area() < 1e-6: small += 1
    closed = all(sl.Closed() for sl in s.Shells())
    bb = s.BoundingBox()
    r = dict(part=p, valid=bool(valid), n_solids=len(solids), n_shells=len(s.Shells()), shells_closed=closed,
             free_edges=free, tiny_faces=small, faces=len(s.Faces()), volume=s.Volume(),
             bbox=[round(bb.xlen, 3), round(bb.ylen, 3), round(bb.zlen, 3)])
    stl = STL / f"dome_p1r11_{p}.stl"
    if stl.exists():
        v, open_e, ntri, ext = stl_volume(stl)
        r.update(stl_volume=v, stl_vs_step_pct=100 * (v - s.Volume()) / s.Volume(), stl_open_edges=open_e,
                 stl_tris=ntri, stl_extent_sorted=[float(x) for x in ext],
                 extent_match=bool(np.allclose(sorted(r["bbox"]), ext, atol=0.3)))
    rows.append(r); print(r, flush=True)
k = STL / "dome_A_v41_release_key.stl"
v, oe, nt, ext = stl_volume(k)
rows.append(dict(part="release_key (STL only)", stl_volume=v, stl_open_edges=oe, stl_tris=nt,
                 stl_extent_sorted=[float(x) for x in ext], note="no rev10 STEP; source step/dome_A_v41_release_key.step"))
kstep = ROOT / "step/dome_A_v41_release_key.step"
if kstep.exists():
    s = cq.importers.importStep(str(kstep)).val()
    rows[-1].update(valid=bool(BRepCheck_Analyzer(s.wrapped).IsValid()), n_solids=len(s.Solids()), volume=s.Volume(),
                    stl_vs_step_pct=100 * (v - s.Volume()) / s.Volume())
json.dump(rows, open(OUT / "a2_validity.json", "w"), indent=1)
