"""Geologic DOME logo (assets/logo/geologic_dome.svg) as exact B-rep, for debossing printed parts (rev13).

The SVG is two filled paths (M / L / C / Z only): a swoosh mark and the "DOME" wordmark (translate(18 1.031)), whose D and
O carry holes. Each subpath becomes one closed wire of lines and exact cubic Bezier edges; wires are nested by
containment (outer -> face, wires inside it -> holes); SVG y (down) is flipped to +y up.

    faces = logo_faces(width=90)              # planar faces in the XY plane, centred on the origin, reading +x, up +y
    cut = logo_cutter(90, 0.8, origin, x_dir, normal)
        # solid to subtract: the logo as seen from OUTSIDE the part (looking along -normal) reads along x_dir, upright,
        # extruded from 0.01 above the face down to `depth` below it.
Check: .venv/bin/python scripts/svg_logo.py   (face/hole count and area vs a sampled-polygon area)
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import cadquery as cq

SVG = Path(__file__).resolve().parent.parent / "assets" / "logo" / "geologic_dome.svg"


def _subpaths(d: str, tx: float = 0.0, ty: float = 0.0):
    """[(segments)], segment = ('L', p0, p1) or ('C', p0, c1, c2, p1); absolute commands only"""
    toks = re.findall(r"[MLCZ]|-?\d*\.?\d+(?:e-?\d+)?", d)
    out, cur, pen, start, i = [], [], None, None, 0
    num = lambda: float(toks[i])  # noqa: E731
    while i < len(toks):
        t = toks[i]
        if t == "M":
            if cur:
                out.append(cur)
            cur = []
            pen = (float(toks[i + 1]) + tx, -(float(toks[i + 2]) + ty))
            start = pen
            i += 3
        elif t == "L":
            p = (float(toks[i + 1]) + tx, -(float(toks[i + 2]) + ty))
            if np.hypot(p[0] - pen[0], p[1] - pen[1]) > 1e-6:
                cur.append(("L", pen, p))
            pen = p
            i += 3
        elif t == "C":
            v = [float(x) for x in toks[i + 1:i + 7]]
            c1, c2, p = (v[0] + tx, -(v[1] + ty)), (v[2] + tx, -(v[3] + ty)), (v[4] + tx, -(v[5] + ty))
            cur.append(("C", pen, c1, c2, p))
            pen = p
            i += 7
        elif t == "Z":
            if np.hypot(pen[0] - start[0], pen[1] - start[1]) > 1e-6:
                cur.append(("L", pen, start))
            pen = start
            i += 1
        else:                       # implicit repeat of the last command is not used in this file
            raise ValueError(f"unexpected token {t!r}")
    if cur:
        out.append(cur)
    return out


def _paths():
    s = SVG.read_text()
    subs = []
    for m in re.finditer(r"<path\b([^>]*)/?>", s):
        a = m.group(1)
        d = re.search(r'\sd="([^"]*)"', a).group(1)
        tr = re.search(r'translate\(([-\d.]+)[ ,]+([-\d.]+)\)', a)
        tx, ty = (float(tr.group(1)), float(tr.group(2))) if tr else (0.0, 0.0)
        subs += _subpaths(d, tx, ty)
    return subs


def _sample(sp, n=24):
    pts = []
    for seg in sp:
        if seg[0] == "L":
            pts.append(seg[1])
        else:
            p0, c1, c2, p1 = map(np.array, seg[1:])
            for t in np.linspace(0, 1, n, endpoint=False):
                pts.append(tuple((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1))
    return np.array(pts)


def _area(poly):
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def _inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, np.roll(poly, -1, axis=0)):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _wire(sp, k, off):
    es = []
    for seg in sp:
        P = [cq.Vector((q[0] - off[0]) * k, (q[1] - off[1]) * k, 0) for q in seg[1:]]
        es.append(cq.Edge.makeLine(P[0], P[1]) if seg[0] == "L" else cq.Edge.makeBezier(P))
    return cq.Wire.assembleEdges(es)


def logo_faces(width: float):
    subs = _paths()
    polys = [_sample(sp) for sp in subs]
    allp = np.vstack(polys)
    lo, hi = allp.min(0), allp.max(0)
    k = width / (hi[0] - lo[0])
    off = (lo + hi) / 2                                   # centre the logo on the origin
    # nesting depth by containment: even depth = outer boundary, odd = hole in its nearest container
    depth = [sum(_inside(polys[i][0], polys[j]) for j in range(len(polys)) if j != i) for i in range(len(polys))]
    faces = []
    for i, sp in enumerate(subs):
        if depth[i] % 2:
            continue
        holes = [j for j in range(len(subs)) if depth[j] == depth[i] + 1 and _inside(polys[j][0], polys[i])]
        outer = _wire(sp, k, off)
        inner = [_wire(subs[j], k, off) for j in holes]
        f = cq.Face.makeFromWires(outer, inner)
        if f.normalAt().z < 0:
            f = cq.Face.makeFromWires(cq.Wire(outer.wrapped.Reversed()), [cq.Wire(w.wrapped.Reversed()) for w in inner])
        faces.append(f)
    ref = sum(abs(_area(p)) * (1 if d % 2 == 0 else -1) for p, d in zip(polys, depth)) * k * k
    return faces, dict(scale=k, height=(hi[1] - lo[1]) * k, n_sub=len(subs), n_holes=sum(d % 2 for d in depth),
                       area=sum(f.Area() for f in faces), area_ref=ref)


def logo_cutter(width, depth, origin, x_dir, normal):
    """Logo extruded from 0.01 outside the face to `depth` inside; reads along x_dir when seen from outside (looking
    against `normal`), with its up = normal x x_dir."""
    faces, info = logo_faces(width)
    n = cq.Vector(*normal).normalized()
    xd = cq.Vector(*x_dir).normalized()
    up = n.cross(xd)
    solids = [cq.Solid.extrudeLinear(f, cq.Vector(0, 0, -(depth + 0.01))).translate(cq.Vector(0, 0, 0.01)) for f in faces]
    comp = cq.Compound.makeCompound(solids)
    # move the global frame (x, y, z) onto (xd, up, n) at origin
    from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf
    tr = gp_Trsf()
    tr.SetDisplacement(gp_Ax3(), gp_Ax3(gp_Pnt(*origin), gp_Dir(n.x, n.y, n.z), gp_Dir(xd.x, xd.y, xd.z)))
    return comp.moved(cq.Location(tr)), info


if __name__ == "__main__":
    faces, info = logo_faces(90.0)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in info.items()}, "faces", len(faces),
          "valid", all(f.isValid() for f in faces))
    err = abs(info["area"] - info["area_ref"]) / info["area_ref"]
    print(f"area vs sampled polygon: {err * 100:.3f} %")
    assert err < 0.01
