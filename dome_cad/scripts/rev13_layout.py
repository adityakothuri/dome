"""Dome P1 rev13 (final TEDx print): rev12 + PETG material + Geologic DOME logo. Source of truth: rev13/layout.json
(rev12's copy + "fixes13"). Import first: it imports rev12_layout and re-points the shared tables at rev13's JSON."""
import json
from pathlib import Path

import rev12_layout as R12        # noqa: F401  (rev10/11/12 patches first)
import rev11_layout as R11
import rev10_layout as R
import layout_p1 as L

ROOT = Path(__file__).resolve().parent.parent
J = json.loads((ROOT / "rev13" / "layout.json").read_text())
FIX13 = J["fixes13"]
R.J = R11.J = R12.J = J
L.REV10 = J
LOGO = FIX13["logo"]
MATERIAL = FIX13["material"]
FRONT_SCREWS = R12.FRONT_SCREWS
PI_POSTS = R12.PI_POSTS
COVER_RIBS = R12.COVER_RIBS
COVER_INSERT_DEPTH = R12.COVER_INSERT_DEPTH
FIX12 = R12.FIX12
PACK_CORNER_FILL = R12.PACK_CORNER_FILL
