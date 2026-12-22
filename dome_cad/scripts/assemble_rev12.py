"""Dome P1 rev12 assemblies + print set: assemble_rev10.py run on the rev12 parts, writing
step/rev12/{Dome_P1_rev12_full_assembly,dome_p1r12_assembly}.step, stl/print/rev12/ and reports/rev12/print_list_rev12.md.

Every print STL is meshed with BRepMesh and cleaned to one watertight body (scripts/stl_clean.py); rev11's print STLs
for the shell and both pack bases were open (19 / 5 bodies). Run after build_rev12_cq.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev12_layout  # noqa: E402,F401  (first)
import build_rev12_cq  # noqa: E402,F401
import cadquery as cq  # noqa: E402
import stl_clean  # noqa: E402

_export = cq.exporters.export


def _export_watertight(w, path, *a, **k):
    """cq.exporters.export, except that STLs are meshed with BRepMesh and made watertight"""
    if str(path).lower().endswith(".stl"):
        shape = w.val() if hasattr(w, "val") else w
        return stl_clean.export_watertight(shape, str(path))
    return _export(w, path, *a, **k)


cq.exporters.export = _export_watertight

FIRST = ("Changed from rev11: a_shell (Pi posts 5 mm with M2.5 inserts, cover screws moved off the seal groove, a ninth "
         "tail-centre cover-screw boss, port holes 12.4 / 6.8), a_cover (no countersinks under the hinge bar, screws moved, "
         "tail-centre screw, two 2.4 x 17 side ribs on the inner face, sensor vent 12.4), stand_bar (screw holes "
         "follow the cover screws), well_cover (M16 hole 16.5), b_side_r / b_side_l (rear corner squared at the connector "
         "block). Unchanged: adapter, release key, pack lids, stand panel. Every STL is one watertight body.")
src = (Path(__file__).resolve().parent / "assemble_rev10.py").read_text()
src = (src.replace("rev10", "rev12").replace("p1r10", "p1r12").replace("Rev10", "Rev12")
          .replace("import rev12_layout as R", "import rev10_layout as R")
          .replace("import rev12_parts as RP", "import rev10_parts as RP"))
src = src.replace('"Changed from rev9: a_cover (with the sensor chamber printed in) and stand_bar. Every other part is identical to rev9: if you already printed those, keep them."',
                  repr(FIRST))
src = src.replace("Everything bought is in reports/rev12/BOM.md.", "Everything bought is in bom/Dome_P1_BOM.pdf.")
src = src.replace('if __name__ == "__main__":', "if True:")
exec(compile(src, "assemble_rev12", "exec"), {"__name__": "assemble_rev12", "__file__": __file__})
