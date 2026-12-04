#!/usr/bin/env python3
"""Floorplan checker, version V9 (3 Dec 2026, round 28): scripts/floorplan_pack_v8.py's V8 with scripts/pack_checks9.py installed on top (back-to-back
charge pair in isolation / flow, copper weight from the layout's stack-up, ground-plane returns). Older checker files are not edited.

  .venv/bin/python scripts/floorplan_pack_v9.py state/placement/layout_V16_D84.json > out/V16_D84_check.txt
  .venv/bin/python scripts/floorplan_pack_v9.py --tables

Drawings go to out/v9/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks9 as c9  # noqa: E402


def main():
    if "--tables" in sys.argv:
        print("\n".join(c9.tables()))
        return 0
    c9.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "v9")
    return fp.main()


if __name__ == "__main__":
    sys.exit(main())
