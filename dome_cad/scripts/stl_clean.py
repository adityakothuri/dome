"""Make a print STL watertight (rev12).

OCC tessellation leaves a few zero-area triangles, detached from the part, at singular points of the B-rep: cone
apexes (pack-lid boss cones) and the pole points of the small B-spline faces the Starlink dish cut leaves on A's rails.
The B-rep is closed (every free edge is a degenerate edge), but the STL is not: text-to-cad's `cad stl dfm` reports
`not_watertight` and 5 to 19 bodies, and the open surface also spoils its wall-thickness rays.

clean(mesh) drops zero-area faces and the tiny detached pieces, merges vertices, fills the pin-holes left behind and
fixes winding; it raises if the result is not one watertight body whose volume matches the STEP's within 0.1 %.

    .venv/bin/python scripts/stl_clean.py in.stl [out.stl] [--step part.step]
"""
import sys

import numpy as np
import trimesh

AREA_EPS = 1e-6      # mm2: below this a triangle is a tessellation sliver


MAX_HOLE_AREA = 0.5  # mm2: a boundary loop enclosing more than this is not a tessellation pin-hole; refuse to fill it


def _fan_fill(m: trimesh.Trimesh) -> trimesh.Trimesh:
    """Close each small boundary loop with a fan of triangles (winding fixed afterwards by fix_normals)."""
    import networkx as nx
    edges = m.edges_sorted[trimesh.grouping.group_rows(m.edges_sorted, require_count=1)]
    g = nx.Graph()
    g.add_edges_from(map(tuple, edges))
    new = []
    for loop in nx.cycle_basis(g):
        if len(loop) < 3:
            continue
        fan = [[loop[0], loop[i], loop[i + 1]] for i in range(1, len(loop) - 1)]
        tri = m.vertices[np.array(fan, dtype=np.int64)]
        area = float(0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1).sum())
        if area > MAX_HOLE_AREA:
            raise ValueError(f"hole of {len(loop)} edges, {area:.3f} mm2: not a tessellation pin-hole")
        new += fan
    out = trimesh.Trimesh(m.vertices, np.vstack([m.faces, np.array(new, dtype=np.int64)]), process=True)
    out.update_faces(out.area_faces > 0.0)
    return out


def clean(m: trimesh.Trimesh, ref_volume: float | None = None) -> trimesh.Trimesh:
    def main_body(x):
        parts = x.split(only_watertight=False)
        if len(parts) == 1:
            return x
        parts = sorted(parts, key=lambda p: -p.area)     # keep the part; drop the detached slivers
        stray = sum(p.area for p in parts[1:])
        if stray > 1.0:
            raise ValueError(f"detached pieces carry {stray:.2f} mm2: real geometry, not slivers")
        return parts[0]

    src = trimesh.Trimesh(m.vertices.copy(), m.faces.copy(), process=True)
    m = main_body(src)
    if not m.is_watertight:
        m = _fan_fill(m)
    if not m.is_watertight:                               # fallback: drop zero-area slivers first, then fill
        m = trimesh.Trimesh(src.vertices.copy(), src.faces.copy(), process=True)
        m.update_faces(m.area_faces > AREA_EPS)
        m.remove_unreferenced_vertices()
        m = _fan_fill(main_body(m))
    trimesh.repair.fix_normals(m)
    if not m.is_watertight:
        raise ValueError("still not watertight after cleaning")
    if not m.is_volume:
        raise ValueError("not a valid volume after cleaning")
    if ref_volume is not None and abs(m.volume - ref_volume) > 1e-3 * ref_volume:
        raise ValueError(f"volume {m.volume:.1f} differs from the STEP's {ref_volume:.1f} by more than 0.1 %")
    return m


def mesh_shape(shape, lin: float = 0.02, ang: float = 0.1) -> trimesh.Trimesh:
    """Tessellate a cadquery Shape with BRepMesh (edges shared between faces, unlike a per-face export) and clean it."""
    import os
    import tempfile
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    sh = shape.copy().wrapped
    BRepMesh_IncrementalMesh(sh, lin, False, ang, True)
    fd, tmp = tempfile.mkstemp(suffix=".stl")
    os.close(fd)
    try:
        StlAPI_Writer().Write(sh, tmp)
        raw = trimesh.load(tmp, force="mesh")
    finally:
        os.remove(tmp)
    return clean(raw, shape.Volume())


def export_watertight(shape, path: str, lin: float = 0.02, ang: float = 0.1) -> trimesh.Trimesh:
    m = mesh_shape(shape, lin, ang)
    m.export(str(path))
    return m


def clean_file(src: str, dst: str | None = None, ref_volume: float | None = None) -> dict:
    raw = trimesh.load(src, force="mesh")
    before = dict(watertight=bool(raw.is_watertight), bodies=len(raw.split(only_watertight=False)))
    m = clean(raw, ref_volume)
    m.export(dst or src)
    return dict(file=dst or src, before=before, watertight=True, bodies=1, volume=float(m.volume),
                faces=int(len(m.faces)), area_dropped=float(raw.area - m.area))


if __name__ == "__main__":
    args = sys.argv[1:]
    ref = None
    if "--step" in args:
        i = args.index("--step")
        import cadquery as cq
        ref = cq.importers.importStep(args[i + 1]).val().Volume()
        del args[i:i + 2]
    print(clean_file(args[0], args[1] if len(args) > 1 else None, ref))
    np.set_printoptions(precision=3)
