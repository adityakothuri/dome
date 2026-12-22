"""Dome P1 rev13 assemblies + print set: assemble_rev10.py run on the rev13 parts, writing
step/rev13/{Dome_P1_rev13_full_assembly,dome_p1r13_assembly}.step, stl/print/rev13/ and reports/rev13/print_list_rev13.md.

Every print STL is meshed with BRepMesh and cleaned to one watertight body (scripts/stl_clean.py); rev11's print STLs
for the shell and both pack bases were open (19 / 5 bodies). Run after build_rev13_cq.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev13_layout  # noqa: E402,F401  (first)
import build_rev13_cq  # noqa: E402,F401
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

FIRST = ("FINAL TEDx PRINT (rev13), for a Bambu Lab P1P in PETG: open the .gcode.3mf files in reports/rev13/slice/ or slice these "
         "STLs with the same presets; see reports/rev13/PRINT_ON_P1P.md. Changed from rev12: stand_panel (Geologic DOME logo "
         "debossed 0.8 mm in the outer face, prints face down on the plate) and b_side_r / b_side_l (logo debossed 0.4 mm in "
         "each outer side face). Every other part is rev12 geometry. Every STL is one watertight body.")
import export_print_set as _EP  # noqa: E402
_wl = _EP.write_list


def _write_list_petg(rows, title, first, bought, path):
    _wl(rows, title, first, bought, path)
    t = path.read_text().replace("ASA: 0.2 mm layers, 4 walls, 5 top/bottom, 260 / 100 °C, enclosure 60 °C, dried filament (CLAUDE.md 10).",
                                 "PETG (Bambu PETG Basic) on a Bambu Lab P1P: 0.2 mm layers, 4 walls, 5 top / 5 bottom, 20 % infill, "
                                 "textured PEI, preset temperatures (about 255 / 70 °C), no enclosure needed, dried filament.")
    t = t.replace("at ASA density", "at ASA density (PETG is about 19 % heavier)")
    path.write_text(t)


_EP.write_list = _write_list_petg
src = (Path(__file__).resolve().parent / "assemble_rev10.py").read_text()
src = (src.replace("rev10", "rev13").replace("p1r10", "p1r13").replace("Rev10", "Rev13")
          .replace("import rev13_layout as R", "import rev10_layout as R")
          .replace("import rev13_parts as RP", "import rev10_parts as RP"))
src = src.replace('"Changed from rev9: a_cover (with the sensor chamber printed in) and stand_bar. Every other part is identical to rev9: if you already printed those, keep them."',
                  repr(FIRST))
src = src.replace("Everything bought is in reports/rev13/BOM.md.", "Everything bought is in bom/Dome_P1_BOM.pdf.")
src = src.replace('if __name__ == "__main__":', "if True:")
exec(compile(src, "assemble_rev13", "exec"), {"__name__": "assemble_rev13", "__file__": __file__})
