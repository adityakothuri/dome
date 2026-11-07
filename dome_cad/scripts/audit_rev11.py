"""Dome P1 rev11 validation: runs audit_rev10's checks on step/rev11 (rev11 layout + rev11 panel), writes reports/rev11/."""
import sys
from pathlib import Path
import cadquery as cq
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev11_layout  # noqa: E402,F401
import build_rev11_cq  # noqa: E402,F401  (rev11 stand panel builder)
import audit_rev10 as A  # noqa: E402
ROOT = Path(__file__).resolve().parent.parent
A.ST10, A.OUT = ROOT / "step" / "rev11", ROOT / "reports" / "rev11"
A.CHANGED = {"a_shell", "a_cover", "heat_plate", "stand_bar", "stand_panel", "well_cover"}
A.load = lambda n: cq.importers.importStep(str(A.ST10 / f"dome_p1r11_{n}.step")).val()
if __name__ == "__main__":
    A.main()
