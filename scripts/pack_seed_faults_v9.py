#!/usr/bin/env python3
"""Seeded faults for checker V9 (round 28, 3 Dec 2026): V8's five faults (scripts/pack_seed_faults_v8.py, same faults, run with V9 installed) and the
faults of V9's three model corrections. A fault counts as CAUGHT when the named check FAILS with a line that holds the expected text and the unseeded
run of that check does not hold it (the rule of the older seed scripts).
  .venv/bin/python scripts/pack_seed_faults_v9.py state/placement/layout_V16_D84.json > out/V16_seeded_faults.txt
V8 faults (check `corridors`):
  F1  the TS lane deleted                       F2  the 5V_AM lane deleted
  F3  the netlist holds U701 again (in memory)  F4  the netlist holds U402 again (in memory)   F5  the netlist holds J1801 again (in memory)
V9 faults:
  N1  isolation: the dock R charge path is ONE FET (Q408 removed, Q405 drain on P1_PK; in memory): with EN off its body diode charges the dock
  N2  isolation: the dock R EN pull-down R429 removed (in memory): the EN pin has no default-off
  N3  flow: the layout's stack-up set to 1 oz outer / 0.5 oz inner: flow must fail where V8 failed (copper resistance at 1 oz)
  N4  returns: a 2 mm slot cut across the plane under the bank branch BAT_BANK_P1 (declared plane cut)
  N5  returns: the Pi buck's GND via field G_U1001 removed
  N6  returns: the PV reverse FET's GND via field G_Q201 removed
  N7  returns: a signal corridor moved onto the plane layer inner 1
No file of the checker, the netlist or the layout is written (temporary layout copies only)."""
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
import pack_checks9 as c9  # noqa: E402


def lanes_for(extra_refs=()):
    real = c8.netlist_refs
    c8.netlist_refs = lambda: real() | set(extra_refs)
    try:
        fp.SMALL_LANES[:] = [(lid, what) for lid, what, parts, keep in c8.lane_table() if keep]
    finally:
        c8.netlist_refs = real


def run(L, extra_refs=(), nl_edit=None):
    lanes_for(extra_refs)
    c9._EXTRA_NL.clear()
    if nl_edit:
        c9._EXTRA_NL.update(nl_edit)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=HERE) as f:
        json.dump(L, f)
        tmp = f.name
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            fp.check(tmp, fp.load_modules())
    finally:
        os.unlink(tmp)
        c9._EXTRA_NL.clear()
    out = {}
    for ln in buf.getvalue().splitlines():
        k = ln[:11].strip()
        if ln[12:16] in ("PASS", "FAIL") and k:
            out[k] = ln
    return out


def main():
    path = sys.argv[1]
    c9.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "tmp", "seeds_v9")
    os.environ["PACK_MAXBAD"] = "999"
    fp.MAXBAD = 999
    L = json.load(open(path))
    base = run(L)
    print("checker %s; layout %s" % (c9.VERSION, os.path.relpath(path, fp.ROOT)))
    print("unseeded: %s" % ", ".join("%s %s" % (k, v[12:16]) for k, v in base.items()))
    faults = []
    for fid, lane in (("F1", "TS"), ("F2", "5V_AM")):
        L2 = copy.deepcopy(L)
        L2["corridors"] = [c for c in L2["corridors"] if c["id"] != lane]
        faults.append((fid, "lane %s deleted" % lane, L2, (), None, "corridors", ["required lane %s is missing" % lane]))
    for fid, ref, lanes in (("F3", "U701", ("AON_PV", "AON_BAT", "3V3_AON")), ("F4", "U402", ("P1_SENSE",)), ("F5", "J1801", ("USB",))):
        faults.append((fid, "netlist holds %s again (in memory)" % ref, L, (ref,), None, "corridors", ["required lane %s is missing" % x for x in lanes]))
    faults.append(("N1", "dock R charge path a single FET (Q408 removed, Q405 D on P1_PK)", L, (), dict(drop={"Q408"}, pin={("Q405", "D"): "P1_PK"}),
                   "isolation", ["still conducts CHG_BUS -> P1_PK through the body diode"]))
    faults.append(("N2", "dock R EN pull-down R429 removed (in memory)", L, (), dict(drop={"R429"}), "isolation", ["the EN pin of U407 (LM74800QDRRRQ1) has no default-off pull-down"]))
    L3 = copy.deepcopy(L)
    L3["stackup"] = dict(outer_oz=1, inner_oz=0.5, source="seed N3: V8's copper")
    faults.append(("N3", "stack-up 1 oz outer / 0.5 oz inner", L3, (), None, "flow", ["charger rail to pack A1", "bus PV_POS is"]))
    L4 = copy.deepcopy(L)
    bb = next(c for c in L4["corridors"] if c["id"] == "BAT_BANK_P1")
    r0 = bb["rects"][0]
    xc = (r0["xb0"] + r0["xb1"]) / 2
    L4["gnd_plane"]["cuts"] = L4["gnd_plane"].get("cuts", []) + [dict(xb0=xc - 1.0, yb0=r0["yb0"] - 30.0, xb1=xc + 1.0, yb1=r0["yb1"] + 30.0, what="seed N4: slot across the plane under BAT_BANK_P1")]
    faults.append(("N4", "2 mm plane slot across BAT_BANK_P1", L4, (), None, "returns", ["plane cut under BAT_BANK_P1"]))
    for fid, fld, want in (("N5", "G_U1001", ["switching stage pi: its switch U1001", "block pi returns"]), ("N6", "G_Q201", ["Q201 (pv,"])):
        L5 = copy.deepcopy(L)
        n0 = len(L5["via_fields"])
        L5["via_fields"] = [f for f in L5["via_fields"] if f.get("id") != fld]
        L5["junctions"].pop(fld, None)
        faults.append((fid, "GND via field %s removed (%d field(s))" % (fld, n0 - len(L5["via_fields"])), L5, (), None, "returns", want))
    L7 = copy.deepcopy(L)
    sig = next(c for c in L7["corridors"] if c["id"] == "TS")
    sig["layer"] = "inner1"
    faults.append(("N7", "signal lane TS moved onto the plane layer inner1", L7, (), None, "returns", ["TS (CHG_TS_LEAD) runs on the plane layer inner1"]))
    caught = 0
    for fid, what, L2, refs, nle, chk, wants in faults:
        res = run(L2, refs, nle)
        line = res.get(chk, "")
        ok = line[12:16] == "FAIL" and all(w in line and w not in base.get(chk, "") for w in wants)
        caught += ok
        print("%s %-62s %-10s %s  (%s)" % (fid, what, chk, "CAUGHT" if ok else "MISSED", "; ".join(wants)))
        if not ok:
            print("    %s" % line[:600])
    lanes_for(())
    print("seeded faults V9: %d of %d caught (V8's F1 to F5 and V9's N1 to N7)" % (caught, len(faults)))
    return 0 if caught == len(faults) else 1


if __name__ == "__main__":
    sys.exit(main())
