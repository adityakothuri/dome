"""Audit A1: rebuild every rev10 part from source into reports/rev10/audit/rebuild/ (never step/rev10)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import build_rev10_cq as BR  # noqa: E402
OUT = ROOT / "reports" / "rev10" / "audit" / "rebuild"
(OUT / "stl").mkdir(parents=True, exist_ok=True)
BR.STEP10, BR.STL10 = OUT, OUT / "stl"
BR.main(sys.argv[1:] or None)
