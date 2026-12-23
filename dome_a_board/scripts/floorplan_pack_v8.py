#!/usr/bin/env python3
"""Floorplan checker, version V8 (2 Dec 2026, round 21): scripts/floorplan_pack_v7.py's V7c with scripts/pack_checks8.py installed on top (netlist V6:
required small lanes whose defining parts are gone are not asked; nothing else changed). Older checker files are not edited.

  .venv/bin/python scripts/floorplan_pack_v8.py state/placement/layout_V9_D96.json > out/V9_D96_check.txt
  .venv/bin/python scripts/floorplan_pack_v8.py --tables

Drawings go to out/v8/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks8 as c8  # noqa: E402


def main():
    if "--tables" in sys.argv:
        print("\n".join(c8.tables()))
        return 0
    c8.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "v8")
    return fp.main()


if __name__ == "__main__":
    sys.exit(main())
