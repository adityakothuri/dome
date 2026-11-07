"""Dome P1 rev11 assemblies + print set: assemble_rev10.py run on the rev11 parts (rev11 layout and panel builder),
writing step/rev11/{Dome_P1_rev11_full_assembly,dome_p1r11_assembly}.step, stl/print/rev11/, reports/rev11/print_list_rev11.md."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev11_layout  # noqa: E402,F401
import build_rev11_cq  # noqa: E402,F401
src = (Path(__file__).resolve().parent / "assemble_rev10.py").read_text()
src = (src.replace("rev10", "rev11").replace("p1r10", "p1r11").replace("Rev10", "Rev11")
          .replace("import rev11_layout as R", "import rev11_layout as R11\nimport rev10_layout as R")
          .replace("import rev11_parts as RP", "import rev10_parts as RP"))
src = src.replace('if __name__ == "__main__":', 'if True:')
exec(compile(src, "assemble_rev11", "exec"), {"__name__": "assemble_rev11", "__file__": __file__})
