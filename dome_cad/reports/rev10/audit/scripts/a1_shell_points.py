"""A1 follow-up: shell XOR boolean degenerates on identical shapes; compare by vertex distance + random point classification."""
import random
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
a = cq.importers.importStep("step/rev10/dome_p1r10_a_shell.step").val()
b = cq.importers.importStep("reports/rev10/audit/rebuild/dome_p1r10_a_shell.step").val()
va = sorted((round(v.X, 4), round(v.Y, 4), round(v.Z, 4)) for v in a.Vertices())
vb = sorted((round(v.X, 4), round(v.Y, 4), round(v.Z, 4)) for v in b.Vertices())
print("vertices", len(va), len(vb), "identical:", va == vb)
bb = a.BoundingBox(); random.seed(1); mism = 0; N = 4000
ca, cb = BRepClass3d_SolidClassifier(a.wrapped), BRepClass3d_SolidClassifier(b.wrapped)
for _ in range(N):
    p = gp_Pnt(random.uniform(bb.xmin, bb.xmax), random.uniform(bb.ymin, bb.ymax), random.uniform(bb.zmin, bb.zmax))
    ca.Perform(p, 1e-6); cb.Perform(p, 1e-6)
    mism += (ca.State() == TopAbs_IN) != (cb.State() == TopAbs_IN)
print("random points", N, "classification mismatches", mism)
