#!/usr/bin/env python3
"""Floorplan checker, version V10 (4 Dec 2026, round 29): scripts/floorplan_pack_v9.py's V9 (installed unchanged) with scripts/pack_checks10.py on top
(coverage, part overlap, enclosure contacts; series charge shunts, OV barrier link, project via, PV 1.0 mm). Older checker files are not edited.

  .venv/bin/python scripts/floorplan_pack_v10.py state/placement/layout_V17_D88.json > out/V17_D88_check.txt
  .venv/bin/python scripts/floorplan_pack_v10.py --tables

Drawings go to out/v10/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks10 as c10  # noqa: E402


def main():
    if "--tables" in sys.argv:
        print("\n".join(c10.tables()))
        return 0
    c10.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "v10")
    return fp.main()


if __name__ == "__main__":
    sys.exit(main())
