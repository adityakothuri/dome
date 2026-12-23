#!/usr/bin/env python3
"""Seeded faults for the one check checker V8 changes (`corridors`: required small lanes of removed blocks not asked), round 21, 2 Dec 2026.
A fault counts as CAUGHT when the `corridors` line names it and the unseeded line did not (the rule of the older seed scripts).
  .venv/bin/python scripts/pack_seed_faults_v8.py state/placement/layout_V9_D96.json > out/seeded_faults_V8.txt
Faults:
  F1  the TS lane (still asked) deleted from the layout
  F2  the 5V_AM lane (still asked) deleted from the layout
  F3  the netlist made to hold U701 again (in memory only): AON_PV, AON_BAT and 3V3_AON must be asked again
  F4  the netlist made to hold U402 again (in memory only): P1_SENSE must be asked again
  F5  the netlist made to hold J1801 again (in memory only): USB must be asked again
No file of the checker or of the netlist is written."""
import copy
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks8 as c8  # noqa: E402


def corridors_line(path, extra_refs=()):
    c8._DONE.clear()
    fp.SMALL_LANES[:] = list(c8._ORIG)
    real = c8.netlist_refs
    c8.netlist_refs = lambda: real() | set(extra_refs)
    try:
        c8.install()
    finally:
        c8.netlist_refs = real
    os.environ["PACK_MAXBAD"] = "999"
    buf = io.StringIO()
    with redirect_stdout(buf):
        fp.check(path, fp.load_modules())
    return next((ln for ln in buf.getvalue().splitlines() if ln.startswith("corridors")), "")


def main():
    path = sys.argv[1]
    L = json.load(open(path))
    base = corridors_line(path)
    print("unseeded: %s" % base[:300])
    caught = 0
    faults = []
    for fid, lane in (("F1", "TS"), ("F2", "5V_AM")):
        L2 = copy.deepcopy(L)
        L2["corridors"] = [c for c in L2["corridors"] if c["id"] != lane]
        faults.append((fid, "lane %s deleted" % lane, L2, (), "required lane %s is missing" % lane))
    for fid, ref, lanes in (("F3", "U701", ("AON_PV", "AON_BAT", "3V3_AON")), ("F4", "U402", ("P1_SENSE",)), ("F5", "J1801", ("USB",))):
        faults.append((fid, "netlist holds %s again (in memory)" % ref, L, (ref,), ["required lane %s is missing" % x for x in lanes]))
    for fid, what, L2, refs, want in faults:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=os.path.dirname(os.path.abspath(path))) as f:
            json.dump(L2, f)
            tmp = f.name
        try:
            line = corridors_line(tmp, refs)
        finally:
            os.unlink(tmp)
        wants = [want] if isinstance(want, str) else list(want)
        ok = all(w in line and w not in base for w in wants)
        caught += ok
        print("%s %-40s %s  (%s)" % (fid, what, "CAUGHT" if ok else "MISSED", "; ".join(wants)))
    print("seeded faults V8: %d of %d caught" % (caught, len(faults)))
    return 0 if caught == len(faults) else 1


if __name__ == "__main__":
    sys.exit(main())
