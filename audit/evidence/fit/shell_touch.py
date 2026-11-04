import sys
from pathlib import Path
CAD = Path("/Users/sandhyakothuri/dome/dome_cad"); sys.path.insert(0, str(CAD / "scripts"))
import cadquery as cq, layout_p1 as L
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
sh = cq.importers.importStep(str(CAD / "step/dome_p1_a_shell.step")).val()
env = (cq.importers.importStep("/Users/sandhyakothuri/dome/dome_a_board/out/dome_a_envelope.step").val()
       .rotate(cq.Vector(), cq.Vector(0, 0, 1), 180).translate(cq.Vector(47.0, L.PCB_Y0, -9.5 - (L.D - L.PCB_BASE))))
tb = sh.BoundingBox()
for s in env.Solids():
    b = s.BoundingBox()
    if b.xmax < tb.xmin or b.xmin > tb.xmax or b.ymax < tb.ymin or b.ymin > tb.ymax: continue
    d = BRepExtrema_DistShapeShape(s.wrapped, sh.wrapped); d.Perform()
    if d.Value() < 1.0:
        p1, p2 = d.PointOnShape1(1), d.PointOnShape2(1)
        ov = s.intersect(sh).Volume()
        print(f"dist {d.Value():.3f} overlap {ov:.3f} mm3 vol {s.Volume():.1f}; bbox dish x {b.xmin:.2f}..{b.xmax:.2f} y {b.ymin:.2f}..{b.ymax:.2f} u {L.D+9.5+b.zmin:.2f}..{L.D+9.5+b.zmax:.2f}; "
              f"board x {47-b.xmax:.2f}..{47-b.xmin:.2f} y {b.ymin-L.PCB_Y0:.2f}..{b.ymax-L.PCB_Y0:.2f}; point dish ({p1.X():.2f},{p1.Y():.2f}, u {L.D+9.5+p1.Z():.2f})", flush=True)
