#!/usr/bin/env python3
"""Floorplan checker, version V10b (4 Dec 2026, round 30): scripts/floorplan_pack_v9.py's V9 (installed unchanged) with scripts/pack_checks10.py and scripts/pack_checks10b.py on top (owner's screw rule in place of `reach`, plane perforation at the 1.3 mm pitch)
(coverage, part overlap, enclosure contacts; series charge shunts, OV barrier link, project via, PV 1.0 mm). Older checker files are not edited.

  .venv/bin/python scripts/floorplan_pack_v10b.py state/placement/layout_V17_D88.json > out/V17_D88_check.txt
  .venv/bin/python scripts/floorplan_pack_v10.py --tables

Drawings go to out/v10/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks10b as c10  # noqa: E402


def main():
    if "--tables" in sys.argv:
        import pack_checks10
        print("\n".join(pack_checks10.tables()))
        return 0
    c10.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "v10b")
    return fp.main()


if __name__ == "__main__":
    sys.exit(main())
