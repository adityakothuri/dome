"""Hole inventory of a B-rep part (rev12 hole/connector audit).

Every cylindrical or conical face that bounds a void (concave: the material lies outside the surface) is grouped by its
axis line; each group is one hole feature (clearance bore + counterbore/countersink + insert bore on one axis). For each
hole: axis point/direction, the radius segments along the axis, through or blind, and the ligament: the least distance
from the hole's faces to any face of the part that does not touch the hole (a seal groove, another hole, an outer face).

    .venv/bin/python scripts/hole_inventory.py step/rev12/dome_p1r12_a_cover.step
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field

import numpy as np
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_REVERSED
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
from OCP.gp import gp_Pnt

AXIS_TOL = 0.05      # mm: faces whose axes are this close (and parallel) belong to one hole
MAX_R = 13.0         # mm: larger concave cylinders are pockets/fillets, not holes


@dataclass
class Hole:
    p: np.ndarray                    # a point on the axis
    d: np.ndarray                    # unit direction (sign normalised: largest component positive)
    faces: list = field(default_factory=list)
    segs: list = field(default_factory=list)   # (kind, r_min, r_max, t0, t1) along d from p
    through: bool = False
    ligament: float = math.inf
    lig_at: tuple = ()

    @property
    def r(self) -> float:            # smallest bore radius (the clearance / pilot)
        return min(s[1] for s in self.segs)

    def t_range(self):
        return min(s[3] for s in self.segs), max(s[4] for s in self.segs)

    def dist(self, q) -> float:      # distance from a point to the axis line
        v = np.asarray(q, float) - self.p
        return float(np.linalg.norm(v - v.dot(self.d) * self.d))


def _norm_dir(d):
    d = np.asarray(d, float) / np.linalg.norm(d)
    i = int(np.argmax(np.abs(d)))
    return d if d[i] > 0 else -d


def _concave(face: cq.Face, ax_p, ax_d) -> bool:
    """True when the face bounds a hole: its outward normal points toward the axis."""
    c = face.Center()
    try:
        u, v = face._uvBounds()[0:2], face._uvBounds()[2:4]
        n = face.normalAt(face.positionAt(0.5, 0.5) if hasattr(face, "positionAt") else c)
        q = face.positionAt(0.5, 0.5) if hasattr(face, "positionAt") else c
    except Exception:
        n, q = face.normalAt(c), c
    q = np.array(q.toTuple())
    radial = (q - ax_p) - (q - ax_p).dot(ax_d) * ax_d
    if np.linalg.norm(radial) < 1e-6:
        return False
    return float(np.dot(np.array(n.toTuple()), radial)) < 0.0


def inventory(shape: cq.Shape, with_ligament: bool = True) -> list[Hole]:
    holes: list[Hole] = []
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        t = s.GetType()
        if t == GeomAbs_Cylinder:
            g = s.Cylinder(); r0 = r1 = g.Radius()
        elif t == GeomAbs_Cone:
            g = s.Cone(); r0 = r1 = None
        else:
            continue
        ax = g.Axis(); p = np.array([ax.Location().X(), ax.Location().Y(), ax.Location().Z()])
        d = _norm_dir([ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()])
        if t == GeomAbs_Cylinder and r0 > MAX_R:
            continue
        if not _concave(f, p, d):
            continue
        # radius span and axial extent of the face
        vs = np.array([v.toTuple() for v in f.Vertices()] + [f.Center().toTuple()])
        bb = f.BoundingBox()
        corners = np.array([[x, y, z] for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)])
        hit = None
        for h in holes:
            if abs(abs(h.d.dot(d)) - 1) < 1e-4 and h.dist(p) < AXIS_TOL:
                hit = h
                break
        if hit is None:
            hit = Hole(p=p, d=d)
            holes.append(hit)
        tt = (corners - hit.p) @ hit.d
        t0, t1 = float(tt.min()), float(tt.max())
        if t == GeomAbs_Cylinder:
            rr = (r0, r0)
        else:
            rad = [hit.dist(v) for v in vs]
            rr = (min(rad), max(rad))
            if rr[1] > MAX_R:
                continue
        hit.faces.append(f)
        hit.segs.append(("cyl" if t == GeomAbs_Cylinder else "cone", round(rr[0], 3), round(rr[1], 3), round(t0, 3), round(t1, 3)))
    holes = [h for h in holes if h.segs]
    cls = BRepClass3d_SolidClassifier(shape.wrapped)
    for h in holes:
        h.segs.sort(key=lambda s: s[3])
        a, b = h.t_range()
        # through if the axis just beyond both ends of the bore is outside the part
        outs = []
        for t in (a - 0.3, b + 0.3):
            q = h.p + t * h.d
            cls.Perform(gp_Pnt(*q), 1e-7)
            outs.append(cls.State() != TopAbs_IN)
        h.through = all(outs)
    if with_ligament:
        _ligaments(shape, holes)
    return holes


def _ligaments(shape: cq.Shape, holes: list[Hole]) -> None:
    emap = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, emap)
    faces = shape.Faces()

    def neighbours(f):
        out = []
        for e in f.Edges():
            if emap.Contains(e.wrapped):
                lst = emap.FindFromKey(e.wrapped)
                it = iter(lst)
                for g in lst:
                    out.append(g)
        return out

    for h in holes:
        own = {f.hashCode() if hasattr(f, "hashCode") else hash(f) for f in h.faces}
        own_w = [f.wrapped for f in h.faces]
        adj = []
        for f in h.faces:
            adj += neighbours(f)
        hb = cq.Compound.makeCompound(h.faces).BoundingBox()
        best, at = math.inf, ()
        comp = cq.Compound.makeCompound(h.faces).wrapped
        for g in faces:
            if any(g.wrapped.IsSame(w) for w in own_w) or any(g.wrapped.IsSame(a) for a in adj):
                continue
            gb = g.BoundingBox()
            gap = max(gb.xmin - hb.xmax, hb.xmin - gb.xmax, gb.ymin - hb.ymax, hb.ymin - gb.ymax, gb.zmin - hb.zmax, hb.zmin - gb.zmax, 0)
            if gap > min(best, 6.0):
                continue
            ds = BRepExtrema_DistShapeShape(comp, g.wrapped)
            if ds.IsDone() and ds.Value() < best:
                best = ds.Value()
                pt = ds.PointOnShape1(1)
                at = (round(pt.X(), 2), round(pt.Y(), 2), round(pt.Z(), 2), g.geomType())
        h.ligament, h.lig_at = best, at


def describe(h: Hole) -> str:
    segs = ", ".join(f"{k} r{a:.2f}" + (f"-{b:.2f}" if b != a else "") + f" t{t0:.1f}..{t1:.1f}" for k, a, b, t0, t1 in h.segs)
    return (f"axis p=({h.p[0]:.2f},{h.p[1]:.2f},{h.p[2]:.2f}) d=({h.d[0]:.2f},{h.d[1]:.2f},{h.d[2]:.2f}) "
            f"{'THROUGH' if h.through else 'blind'} | {segs} | ligament {h.ligament:.2f} at {h.lig_at}")


if __name__ == "__main__":
    for f in sys.argv[1:]:
        shp = cq.importers.importStep(f).val()
        hs = inventory(shp)
        print(f"{f}: {len(hs)} holes")
        for h in sorted(hs, key=lambda h: tuple(np.round(h.p, 1))):
            # put the axis point at the bore's start for readability
            print("  ", describe(h))
