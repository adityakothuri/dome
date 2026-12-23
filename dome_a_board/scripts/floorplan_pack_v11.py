#!/usr/bin/env python3
"""Floorplan checker, version V11 (4 Dec 2026, round 32): V10b with scripts/pack_checks11.py on top (layout hash, scoped PV rule, delta rules, QFN to post, MLCC under lid steps, fiducials, panel)
(coverage, part overlap, enclosure contacts; series charge shunts, OV barrier link, project via, PV 1.0 mm). Older checker files are not edited.

  .venv/bin/python scripts/floorplan_pack_v10b.py state/placement/layout_V18_D89.75.json > out/V18_D89.75_check.txt
  .venv/bin/python scripts/floorplan_pack_v10.py --tables

Drawings go to out/v10/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks11 as c10  # noqa: E402


def main():
    if "--tables" in sys.argv:
        import pack_checks10
        print("\n".join(pack_checks10.tables()))
        return 0
    c10.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "v11")
    return fp.main()


if __name__ == "__main__":
    sys.exit(main())
