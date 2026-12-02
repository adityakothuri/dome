#!/usr/bin/env python3
"""Floorplan checker, version V7c (2 Dec 2026): scripts/floorplan_pack.py with scripts/pack_checks7.py installed (pack isolation V4 chains, four-source
balance, isolation, underside table). The older checker files are not edited; run them directly to reproduce an older result.

  .venv/bin/python scripts/floorplan_pack_v7.py state/placement/layout_V7_D96.json > out/V7c_V7_D96_check.txt
  PACK_MODS=out/tmp/r19/modules_R18 .venv/bin/python scripts/floorplan_pack_v7.py state/placement/layout_V6_D96.json     # an older layout with its module set
  .venv/bin/python scripts/floorplan_pack_v7.py --tables        # the V4 chains, design currents, budgets and underside limits

Same arguments as floorplan_pack.py (--ports, --outline FILE). Drawings go to out/v7c/ so that the drawings of the older checker are not overwritten."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks7 as c7  # noqa: E402


def main():
    if "--tables" in sys.argv:
        print("\n".join(c7.tables()))
        return 0
    c7.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "v7c")
    return fp.main()


if __name__ == "__main__":
    sys.exit(main())
