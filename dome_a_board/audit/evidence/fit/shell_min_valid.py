"""True minimum board-to-shell distance, skipping degenerate part models (invalid solids or < 0.5 mm3)."""
import sys
from pathlib import Path
CAD = Path("/Users/sandhyakothuri/dome/dome_cad"); sys.path.insert(0, str(CAD / "scripts"))
import cadquery as cq, layout_p1 as L
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
sh = cq.importers.importStep(str(CAD / "step/dome_p1_a_shell.step")).val()
env = (cq.importers.importStep("/Users/sandhyakothuri/dome/dome_a_board/out/dome_a_envelope.step").val()
       .rotate(cq.Vector(), cq.Vector(0, 0, 1), 180).translate(cq.Vector(47.0, L.PCB_Y0, -9.5 - (L.D - L.PCB_BASE))))
best, skipped = (1e9, None), 0
for s in env.Solids():
    if not s.isValid() or s.Volume() < 0.5:
        skipped += 1; continue
    d = BRepExtrema_DistShapeShape(s.wrapped, sh.wrapped); d.Perform()
    if d.Value() < best[0]:
        b = s.BoundingBox(); best = (d.Value(), f"board x {47-b.xmax:.1f}..{47-b.xmin:.1f} y {b.ymin-L.PCB_Y0:.1f}..{b.ymax-L.PCB_Y0:.1f}")
print(f"skipped {skipped} degenerate solids; true min board->shell {best[0]:.2f} mm at {best[1]}")
