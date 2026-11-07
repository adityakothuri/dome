"""Audit A1: compare rebuilt parts (reports/rev10/audit/rebuild) with step/rev10: volume, bbox, faces, and boolean XOR volume."""
import json
from pathlib import Path
import cadquery as cq
ROOT = Path(__file__).resolve().parents[4]
A, B = ROOT / "step/rev10", ROOT / "reports/rev10/audit/rebuild"
rows = []
for p in sorted(B.glob("dome_p1r10_*.step")):
    a = cq.importers.importStep(str(A / p.name)).val(); b = cq.importers.importStep(str(p)).val()
    ba, bb = a.BoundingBox(), b.BoundingBox()
    try:
        xor = a.cut(b).Volume() + b.cut(a).Volume()
    except Exception as e:
        xor = float("nan")
    d = max(abs(getattr(ba, k) - getattr(bb, k)) / max(abs(getattr(ba, k.replace("min", "len").replace("max", "len"))), 1)
            for k in ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax"))
    r = dict(part=p.stem.replace("dome_p1r10_", ""), vol_step=a.Volume(), vol_rebuild=b.Volume(),
             dvol_pct=100 * (b.Volume() - a.Volume()) / a.Volume(), bbox_dev_pct=100 * d,
             faces=(len(a.Faces()), len(b.Faces())), xor_mm3=xor, pass_=abs(b.Volume() - a.Volume()) / a.Volume() < 1e-3 and d < 1e-3)
    rows.append(r); print(r, flush=True)
json.dump(rows, open(ROOT / "reports/rev10/audit/a1_rebuild.json", "w"), indent=1, default=str)
