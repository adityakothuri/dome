"""Dome P1 rev12 validation: audit_rev10's checks on step/rev12 (rev12 layout, rev11 panel builder), then the connector /
fastener hole audit (scripts/audit_holes.py). Writes reports/rev12/{validation_checks.md, clearances_rev12.md,
audit_rev12.json, holes_audit.md}. Exit 1 on any failure.

rev11 ran audit_rev10 by setting its paths, so its outputs kept rev10's names and headings; here the text is renamed.
Run: .venv/bin/python scripts/audit_rev12.py
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev12_layout  # noqa: E402,F401  (first)
import build_rev12_cq  # noqa: E402,F401  (rev11 stand panel builder, rev12 cover builder)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
src = (HERE / "audit_rev10.py").read_text()
for a, b in (("clearances_rev10", "clearances_rev12"), ("audit_rev10.json", "audit_rev12.json"), ("# Rev10", "# Rev12"),
             ("Rev10 clearances", "Rev12 clearances"), ("`scripts/audit_rev10.py` from `step/rev10/` and `rev10/layout.json`",
                                                       "`scripts/audit_rev12.py` (audit_rev10's checks) from `step/rev12/` and `rev12/layout.json`")):
    src = src.replace(a, b)
src = src.replace('if __name__ == "__main__":', 'if False:')
g = {"__name__": "audit_rev12_inner", "__file__": str(HERE / "audit_rev10.py")}
exec(compile(src, "audit_rev12_inner", "exec"), g)

import cadquery as cq  # noqa: E402
g["ST10"], g["OUT"] = ROOT / "step" / "rev12", ROOT / "reports" / "rev12"
g["CHANGED"] = {"a_shell", "a_cover", "heat_plate", "stand_bar", "stand_panel", "well_cover", "b_side_r", "b_side_l"}
g["load"] = lambda n: cq.importers.importStep(str(g["ST10"] / f"dome_p1r12_{n}.step")).val()

if __name__ == "__main__":
    (ROOT / "reports" / "rev12").mkdir(parents=True, exist_ok=True)
    r1 = g["main"]()
    r2 = subprocess.call([sys.executable, str(HERE / "audit_holes.py"), "rev12"])
    sys.exit(1 if (r1 or r2) else 0)
