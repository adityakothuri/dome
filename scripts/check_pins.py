"""Gate: every part's symbol pin numbers must exist as pads on its footprint.

Reads build/board.json (written by build.py). Exits non-zero on any mismatch.
"""
import json
import os
import sys
from pathlib import Path

import symlib
from gen_sch import FP_DIR, ROOT
from sexp import find, find_all, loads

BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))


def pads(fp):
    lib, _, name = fp.partition(":")
    path = (ROOT / "lib" / "dome.pretty" if lib == "dome" else FP_DIR / f"{lib}.pretty") / f"{name}.kicad_mod"
    tree = loads(path.read_text())
    return {str(p[1]) for p in find_all(tree, "pad") if str(p[1])}


def main():
    data = json.loads((BUILD / "board.json").read_text())
    bad = []
    checked = 0
    for b in data["blocks"]:
        for part in b["parts"]:
            fp = part.get("fp")
            if part["ref"].startswith("#") or not fp or part.get("fp_tbd"):
                continue
            sym = symlib.get(part["sym"])
            pins = {p.number for p in sym.pins}
            fpads = pads(fp)
            missing = sorted(pins - fpads)
            unused = sorted(fpads - pins)
            checked += 1
            if missing:
                bad.append(f"{part['ref']} {part['sym']} -> {fp}: symbol pins {missing} have no pad")
            elif unused:
                print(f"  note {part['ref']}: pads {unused} have no symbol pin")
    print(f"check_pins: {checked} parts checked, {len(bad)} mismatches")
    for line in bad:
        print("  ", line)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
