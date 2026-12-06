#!/usr/bin/env python3
"""Seeded faults for checker V11 (round 32, 4 Dec 2026, V18): every V10b seed (scripts/pack_seed_faults_v10b.py, kept, unchanged faults) plus S20 to S31
for the V11 rows (critic state/CRITIC/2026-12-04_floorplan_viability.md H1 to H5, M1 to M3, M6 to M8) and K1 / K2 for the module checker V11
(scripts/cluster_check_v11.py: two-sided Kelvin, scoped PV rule), run on the module file in memory.

  .venv/bin/python scripts/pack_seed_faults_v11.py state/placement/layout_V18_D89.75.json > out/V18_seeded_faults.txt

Seeded faults for checker V10b (round 30, 4 Dec 2026): every V10 seed (scripts/pack_seed_faults_v10.py, kept) plus S16 to S18 for the owner's screw rule.
Seeded faults for checker V10 (round 29, 4 Dec 2026). A fault counts as CAUGHT when the named check FAILS with a line that holds every expected
text and the unseeded run of that check does not hold it (the rule of the older seed scripts). Faults are made in memory only: a temporary copy of
the layout, an in-memory edit of the netlist (pack_checks9._EXTRA_NL) or of a module (a copy of the loaded module table). No file of the checker,
the netlist, the modules or the layout is written.

  .venv/bin/python scripts/pack_seed_faults_v10.py state/placement/layout_V17_D88.25.json > out/V17_seeded_faults.txt

Kept from V8 / V9 (same faults, re-targeted where the V17 layout names differ):
  F1 TS lane deleted · F2 5V_AM lane deleted · F3 / F4 / F5 the netlist holds U701 / U402 / J1801 again
  N1 dock R charge path one FET (Q408 removed, Q405 drain on P1_PK) · N2 dock R EN pull-down R429 removed · N3 stack-up 1 oz / 0.5 oz
  N4 2 mm plane slot under BAT_BANK_P1 · N5 Pi buck GND field removed · N6 charger low-side GND field G_Q102 removed (V9's G_Q201 does not exist on V17: re-targeted) · N7 signal lane TS on the plane layer
The placement audit's cases (state/CRITIC/2026-12-04_overnight_5_placement.md H1, C1, M3, M4) and the V10 additions:
  S1 R501 deleted from the bank bar module         S5 bank-bar ceramic C507 deleted (C503 of the audit is no longer in the netlist, D-055)
  S6 U501 deleted from the bank bar module         S7 C112 moved onto Q101 inside the charger module
  S8 C309 moved onto U302 inside the A-cell module S9 R1212 (a new part) left out of the ADC module: an unplaced netlist part
  S10 shunt R317 left out of the A-cell module     S11 shunt R317 missing from the netlist (Q307's source net left on its own)
  S12 the old AudioMoth module placed again (R1403, not in the netlist)
  S13 the OV barrier bypassed in the netlist (Q108 / Q109 removed, JP101 pin 2 on CHG_BUS)
  S14 the L1001 pedestal moved 8 mm off its inductor
  S15 a PV_POS strip 0.75 mm from a foreign pad (passes the old 0.5 mm rule, fails D-054's 1.0 mm)
"""
import copy
import math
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
import pack_checks10 as c10  # noqa: E402
import pack_checks10b as c10b  # noqa: E402
import pack_checks11 as c11  # noqa: E402
import cluster_check_v11 as cv11  # noqa: E402


def lanes_for(extra_refs=()):
    real = c8.netlist_refs
    c8.netlist_refs = lambda: real() | set(extra_refs)
    try:
        fp.SMALL_LANES[:] = [(lid, what) for lid, what, parts, keep in c8.lane_table() if keep]
    finally:
        c8.netlist_refs = real


def run(L, extra_refs=(), nl_edit=None, mods=None):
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
            fp.check(tmp, mods or fp.load_modules())
    finally:
        os.unlink(tmp)
        c9._EXTRA_NL.clear()
    out = {}
    for ln in buf.getvalue().splitlines():
        k = ln[:11].strip()
        if ln[12:16] in ("PASS", "FAIL") and k:
            out[k] = ln
    return out


def mods_edit(fn):
    M = copy.deepcopy(fp.load_modules())
    fn(M)
    return M


def drop_part(mod, ref):
    def f(M):
        n0 = len(M[mod]["parts"])
        M[mod]["parts"] = [p for p in M[mod]["parts"] if p["ref"] != ref]
        assert len(M[mod]["parts"]) == n0 - 1, (mod, ref)
    return f


def move_onto(mod, ref, onto):
    def f(M):
        ps = {p["ref"]: p for p in M[mod]["parts"]}
        dx, dy = ps[onto]["x"] - ps[ref]["x"], ps[onto]["y"] - ps[ref]["y"]
        ps[ref]["x"] += dx
        ps[ref]["y"] += dy
        for q in ps[ref].get("pads", []):
            q["x"] += dx
            q["y"] += dy
    return f


def main():
    path = sys.argv[1]
    c11.install()
    fp.OUT = os.path.join(fp.ROOT, "out", "tmp", "seeds_v11")
    os.environ["PACK_MAXBAD"] = "999"
    fp.MAXBAD = 999
    L = json.load(open(path))
    base = run(L)
    import hashlib
    print("checker %s; layout %s sha256 %s" % (c11.VERSION, os.path.relpath(path, fp.ROOT), hashlib.sha256(open(path, "rb").read()).hexdigest()))
    print("unseeded: %s" % ", ".join("%s %s" % (k, v[12:16]) for k, v in base.items()))
    faults = []
    for fid, lane in (("F1", "TS"), ("F2", "5V_AM")):
        L2 = copy.deepcopy(L)
        L2["corridors"] = [c for c in L2["corridors"] if c["id"] != lane]
        faults.append((fid, "lane %s deleted" % lane, L2, (), None, None, "corridors", ["required lane %s is missing" % lane]))
    for fid, ref, lanes in (("F3", "U701", ("AON_PV", "AON_BAT", "3V3_AON")), ("F4", "U402", ("P1_SENSE",)), ("F5", "J1801", ("USB",))):
        faults.append((fid, "netlist holds %s again (in memory)" % ref, L, (ref,), None, None, "corridors", ["required lane %s is missing" % x for x in lanes]))
    faults.append(("N1", "dock R charge path a single FET (Q408 removed, Q405 D on P1_PK)", L, (), dict(drop={"Q408"}, pin={("Q405", "D"): "P1_PK"}), None,
                   "isolation", ["still conducts CHG_BUS -> P1_PK through the body diode"]))
    faults.append(("N2", "dock R EN pull-down R429 removed (in memory)", L, (), dict(drop={"R429"}), None, "isolation", ["the EN pin of U407 (LM74800QDRRRQ1) has no default-off pull-down"]))
    L3 = copy.deepcopy(L)
    L3["stackup"] = dict(outer_oz=1, inner_oz=0.5, source="seed N3: V8's copper")
    faults.append(("N3", "stack-up 1 oz outer / 0.5 oz inner", L3, (), None, None, "flow", ["is 2.50 mm wide at its narrowest: 8.5 A needs 3.8 mm", "1 oz outer"]))
    L4 = copy.deepcopy(L)
    bb = next(c for c in L4["corridors"] if c["id"] == "BAT_BANK_P1")
    r0 = bb["rects"][0]
    xc = (r0["xb0"] + r0["xb1"]) / 2
    L4["gnd_plane"]["cuts"] = L4["gnd_plane"].get("cuts", []) + [dict(xb0=xc - 1.0, yb0=r0["yb0"] - 30.0, xb1=xc + 1.0, yb1=r0["yb1"] + 30.0, what="seed N4: slot across the plane under BAT_BANK_P1")]
    faults.append(("N4", "2 mm plane slot across BAT_BANK_P1", L4, (), None, None, "returns", ["plane cut under BAT_BANK_P1"]))
    for fid, fld, want in (("N5", "G_U1001", ["switching stage pi: its switch U1001", "block pi returns"]), ("N6", "G_Q102", ["its switch Q102 (low-side switch of CHG_SW1"])):
        L5 = copy.deepcopy(L)
        n0 = len(L5["via_fields"])
        L5["via_fields"] = [f for f in L5["via_fields"] if f.get("id") != fld]
        L5["junctions"].pop(fld, None)
        faults.append((fid, "GND via field %s removed (%d field(s))" % (fld, n0 - len(L5["via_fields"])), L5, (), None, None, "returns", want))
    L7 = copy.deepcopy(L)
    sig = next(c for c in L7["corridors"] if c["id"] == "TS")
    sig["layer"] = "inner1"
    faults.append(("N7", "signal lane TS moved onto the plane layer inner1", L7, (), None, None, "returns", ["TS (CHG_TS_LEAD) runs on the plane layer inner1"]))
    # ---- the audit's cases and the V10 additions
    faults.append(("S1", "R501 deleted from b03_bar_v8 (module edit in memory)", L, (), None, mods_edit(drop_part("b03_bar_v8", "R501")), "coverage", ["placed in no module", "R501"]))
    faults.append(("S5", "bank-bar ceramic C507 deleted from b03_bar_v8", L, (), None, mods_edit(drop_part("b03_bar_v8", "C507")), "coverage", ["placed in no module", "C507"]))
    faults.append(("S6", "U501 deleted from b03_bar_v8", L, (), None, mods_edit(drop_part("b03_bar_v8", "U501")), "coverage", ["placed in no module", "U501"]))
    faults.append(("S7", "C112 moved onto Q101 inside b01_charger_a_v8", L, (), None, mods_edit(move_onto("b01_charger_a_v8", "C112", "Q101")), "parts", ["C112", "Q101", "courtyards overlap by"]))
    faults.append(("S8", "C309 moved onto U302 inside b03_iso_v8", L, (), None, mods_edit(move_onto("b03_iso_v8", "C309", "U302")), "parts", ["C309", "U302", "courtyards overlap by"]))
    faults.append(("S9", "R1212 left out of b04_adc_v8 (an unplaced netlist part)", L, (), None, mods_edit(drop_part("b04_adc_v8", "R1212")), "coverage", ["placed in no module", "R1212"]))
    faults.append(("S10", "charge shunt R317 left out of b03_iso_v8 (both A cells lose it)", L, (), None, mods_edit(drop_part("b03_iso_v8", "R317")), "isolation", ["its charge shunt R317 is not placed"]))
    faults.append(("S10b", "  same fault, coverage row", L, (), None, mods_edit(drop_part("b03_iso_v8", "R317")), "coverage", ["placed in no module", "R317", "R337"]))
    faults.append(("S11", "charge shunt R317 missing from the netlist (in memory)", L, (), dict(drop={"R317"}), None, "isolation", ["PK_A1 of pack A1 has 2 discharge FET(s) and 0 charge element(s)"]))
    L12 = copy.deepcopy(L)
    for d in L12["modules"]:
        if d["module"] == "ui_audiomoth_v8":
            d["module"] = "ui_audiomoth"
    L12["dropped"] = [m for m in L12.get("dropped", []) if m != "ui_audiomoth"] + ["ui_audiomoth_v8"]
    faults.append(("S12", "the old AudioMoth module (with R1403) placed again", L12, (), None, None, "coverage", ["not in the netlist", "R1403"]))
    faults.append(("S13", "OV barrier bypassed in the netlist (Q108 / Q109 removed, JP101.2 on CHG_BUS)", L, (), dict(drop={"Q108", "Q109"}, pin={("JP101", "2"): "CHG_BUS"}), None,
                   "isolation", ["charger link (D-046)", "the barrier is bypassed"]))
    L14 = copy.deepcopy(L)
    pd = next(p for p in L14["pedestals"] if p.get("ref") == "L1001")
    for k in ("xb0", "xb1"):
        pd[k] = round(pd[k] + 8.0, 2)
    faults.append(("S14", "L1001 pedestal moved 8 mm along Xb (the enclosure reader's M3 error)", L14, (), None, None, "enclosure", ["pedestal over L1001", "does not cover the body of L1001"]))
    # S15: a short PV_POS rect 0.75 mm beside a foreign top pad near the PV_POS strip (passes 0.5, fails 1.0)
    L15 = copy.deepcopy(L)
    pv = next(c for c in L15["corridors"] if c["id"] == "PV_POS")
    X = c9._ST.get("X")
    best = None
    for p, q, d in X.pads:
        if p.side != "top" or d["th"] or d["net"] in ("PV_POS",) or p.id not in ("charger", "pv"):
            continue
        for r in pv["rects"]:
            g = fp.rect_gap((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), d["r"])
            if best is None or g < best[0]:
                best = (g, d, q["ref"])
    g0, d, ref = best
    pr = d["r"]
    nr = dict(xb0=round(pr[2] + 0.75, 3), yb0=round(pr[1], 3), xb1=round(pr[2] + 1.75, 3), yb1=round(pr[3], 3), flow="x")
    pv["rects"].append(nr)
    faults.append(("S15", "PV_POS rect 0.75 mm from pad %s.%s (%s)" % (ref, d["n"], d["net"]), L15, (), None, None, "pads", ["PV_POS", "is 0.75 mm from it (1.00 needed)", "%s.%s" % (ref, d["n"])]))
    # ---- V10b (round 30): the owner's screw rule
    # round 38 (V19, outline V10, 8 posts): S16 / S17 / S18 / S26 made independent of the post set (V18: 5 posts with S4; V19: 8 posts, no S4).
    # S16 keeps the first 4 posts (S13 dropped first, as before); S17 adds posts up to 9; S18 also drops the post nearest J1701 when the layout has
    # a post within 25 mm of it (V19's S15: R6 alone is then not the only support); S26 moves the post nearest U101 to round 30's (44.9, D-3.5).
    L16 = copy.deepcopy(L)
    keep16 = [s_["id"] for s_ in L16["screws"] if s_["id"] != "S13"][:4]
    L16["screws"] = [s_ for s_ in L16["screws"] if s_["id"] in keep16]
    L16["enclosure"]["screws"] = [s_ for s_ in L16["enclosure"]["screws"] if s_["id"] in keep16]
    faults.append(("S16", "posts removed down to 4 (S13 first)", L16, (), None, None, "screw rule", ["4 screw posts: the owner's rule is 5 to 8"]))
    L17 = copy.deepcopy(L)
    for k_ in range(9 - len(L17["screws"])):
        sx = dict(id="SX%d" % k_, xb=60.0 + 10 * k_, yb=60.0, nominal=[60.0 + 10 * k_, 60.0], moved_mm=0.0, note="seed S17")
        L17["screws"].append(sx)
        L17["enclosure"]["screws"].append(dict(id=sx["id"], xb=sx["xb"], yb=sx["yb"]))
    faults.append(("S17", "extra posts up to 9", L17, (), None, None, "screw rule", ["9 screw posts: the owner's rule is 5 to 8"]))
    L18 = copy.deepcopy(L)
    j17 = next(((q_["cx"], q_["cy"]) for d_ in L["modules"] for q_ in fp.Placed(d_, fp.load_modules()[d_["module"]]).parts if q_["ref"] == "J1701"), (171.0, 77.7))
    near18 = [s_["id"] for s_ in L18["screws"] if math.hypot(s_["xb"] - j17[0], s_["yb"] - j17[1]) < 25.0]
    L18["rests"] = [r_ for r_ in L18["rests"] if r_.get("for") != "button"]
    L18["enclosure"]["rests"] = [r_ for r_ in L18["enclosure"]["rests"] if r_.get("for") != "button"]
    L18["screws"] = [s_ for s_ in L18["screws"] if s_["id"] not in near18]
    L18["enclosure"]["screws"] = [s_ for s_ in L18["enclosure"]["screws"] if s_["id"] not in near18]
    faults.append(("S18", "rest R6 under the panel-button header removed%s" % (" with post %s" % ", ".join(near18) if near18 else ""), L18, (), None, None, "screw rule", ["J1701 (top entry) push 20 N", "at the plug"]))      # round 32: "limit 0.5 mm" also stands in the PASS row, so it could never count as new))
    def near_pv(M):      # S19: the I2C pull-up R174 put with its pad 0.6 mm beside the CHG_VIN test pad TP101 (inside the charger module)
        ps = {p_["ref"]: p_ for p_ in M["b01_charger_a_v8"]["parts"]}
        t = ps["TP101"]["pads"][0]
        r = ps["R174"]
        q = min(r["pads"], key=lambda d: d["x"])
        tx = t["x"] + t["w"] / 2 + 0.6 + q["w"] / 2
        dx, dy = tx - q["x"], t["y"] - q["y"]
        r["x"] += dx
        r["y"] += dy
        for d in r["pads"]:
            d["x"] += dx
            d["y"] += dy
    faults.append(("S19", "R174 (I2C pull-up) 0.6 mm beside TP101 (CHG_VIN) in the charger module", L, (), None, mods_edit(near_pv), "pv spacing", ["TP101.1 (CHG_VIN) is 0.60 mm from R174"]))      # round 32: the unseeded row already holds "1.0 mm needed" (R139 / TP104)))
    # ---- V11 (round 32): the critic's 2026-12-04 findings, each with a fault its row must catch
    CH = "b01_charger_a_v8"

    def shift(mod, ref, dx, dy):
        def f(M):
            p_ = next(p for p in M[mod]["parts"] if p["ref"] == ref)
            p_["x"] += dx
            p_["y"] += dy
            for d in p_.get("pads", []):
                d["x"] += dx
                d["y"] += dy
        return f

    def flip(mod, ref):
        def f(M):
            p_ = next(p for p in M[mod]["parts"] if p["ref"] == ref)
            for d in p_["pads"]:
                d["x"], d["y"] = 2 * p_["x"] - d["x"], 2 * p_["y"] - d["y"]
            p_["rot"] = (p_["rot"] + 180) % 360
        return f

    def both(*fs):
        def f(M):
            for g_ in fs:
                g_(M)
        return f
    faults.append(("S20", "R181 moved 10 mm from U101 pin 9 (charger module)", L, (), None, mods_edit(shift(CH, "R181", 10.0, 0.0)), "delta rules", ["R181 (CHG_ICHG pad) is"]))
    faults.append(("S21", "C126 turned 180 degrees (boost HF capacitor crossed)", L, (), None, mods_edit(flip(CH, "C126")), "delta rules", ["hot loop 'boost output loop'", "crossed loop"]))
    faults.append(("S22", "C109 turned 180 degrees (the declared buck 4.7 uF loop capacitor reversed; round 34: the facing rule is retired)", L, (), None, mods_edit(flip(CH, "C109")), "delta rules", ["hot loop 'buck input loop through one 4.7 uF'", "crossed loop"]))
    faults.append(("S23", "D205 moved 6 mm away from Q201 (PV module)", L, (), None, mods_edit(shift("b02_pvret_v9" if "b02_pvret_v9" in fp.load_modules() and any(d_["module"] == "b02_pvret_v9" for d_ in L["modules"]) else "b02_pv_v8", "D205", -6.0, 0.0)), "delta rules", ["D205 PV_NEG pad to Q201's drain"]))
    faults.append(("S24", "D112 moved 4 mm (clamp pair no longer symmetric)", L, (), None, mods_edit(shift(CH, "D112", -4.0, 0.0)), "delta rules", ["D111 / D112 not symmetric"]))      # round 32b: the unseeded pair is symmetric now))
    faults.append(("S25", "C156 moved 12 mm from the buck pair", L, (), None, mods_edit(shift(CH, "C156", 0.0, 12.0)), "delta rules", ["C156 is", "from the Q101 drain / Q102 source pads"]))
    L26 = copy.deepcopy(L)
    u101 = next(((q_["cx"], q_["cy"]) for d_ in L["modules"] for q_ in fp.Placed(d_, fp.load_modules()[d_["module"]]).parts if q_["ref"] == "U101"), (38.0, 75.0))
    s26 = min(L26["screws"], key=lambda s_: math.hypot(s_["xb"] - u101[0], s_["yb"] - u101[1]))["id"]
    for s_ in L26["screws"] + L26["enclosure"]["screws"]:
        if s_["id"] == s26:
            s_["xb"], s_["yb"] = 44.9, round(L26["enclosure"]["D"] - 3.5, 2)
    faults.append(("S26", "post %s (nearest U101) moved to round 30's S4 place (44.9, D-3.5)" % s26, L26, (), None, None, "qfn post", ["U101's body is", "post %s" % s26]))
    L27 = copy.deepcopy(L)
    st = L27["lid_steps"][0]
    st["outer"]["yb0"] -= 12.0
    st["outer"]["yb1"] += 12.0
    faults.append(("S27", "first lid block's 3.5 mm step grown 12 mm both ways over the ceramics", L27, (), None, None, "lid mlcc", ["under the 3.5 mm step", "no gap pad on an MLCC"]))
    L28 = copy.deepcopy(L)
    L28["fiducials"] = L28["fiducials"][:2]
    faults.append(("S28", "one global fiducial removed", L28, (), None, None, "fiducials", ["2 global fiducials on the top side, 3 wanted"]))
    L29 = copy.deepcopy(L)
    X_ = c9._ST.get("X")
    jb = next(q["body"] for p, q in X_.parts if q["ref"] == "J401")
    L29["panel"]["tabs"].append(dict(xb=round(jb[2] + 1.0, 2), yb=round((jb[1] + jb[3]) / 2, 2), along=[0, 1], width_mm=5.0, edge=-1))
    faults.append(("S29", "breakaway tab put 1 mm from connector J401", L29, (), None, None, "panel", ["J401", "mouse-bite break stress"]))
    def pv_gnd(M):      # S30: a GND pad 0.5 mm from a CHG_VIN pad across two parts (passes nothing: 0.6 mm needed under the scoped rule)
        ps = {p_["ref"]: p_ for p_ in M[CH]["parts"]}
        t = next(d for d in ps["C104"]["pads"] if d["net"] == "CHG_VIN")
        r = ps["C131"]      # round 37: C154 moved to b01_pin_v8; C131 (a GND pad) takes its part in this seed
        q = next(d for d in r["pads"] if d["net"] == "GND")
        dx, dy = (t["x"] + t["w"] / 2 + 0.5 + q["w"] / 2) - q["x"], t["y"] - q["y"]
        r["x"] += dx
        r["y"] += dy
        for d in r["pads"]:
            d["x"] += dx
            d["y"] += dy
    faults.append(("S30", "C131's GND pad 0.5 mm beside C104's CHG_VIN pad (scoped rule: 0.6 mm to power nets)", L, (), None, mods_edit(pv_gnd), "pv spacing", ["C104", "C131", "0.6 mm needed"]))
    L31 = copy.deepcopy(L)
    L31["panel"]["rails_mm"] = 3.0
    faults.append(("S31", "panel rails 3 mm", L31, (), None, None, "panel", ["rails 3.0 mm, JLCPCB asks 5 mm or more"]))
    L32 = copy.deepcopy(L)      # round 32c: a hole in the middle of a bus (the Pi feed VLOAD_PI_B cut into two pieces, 24 mm missing)
    vb = next(c_ for c_ in L32["corridors"] if c_["id"] == "VLOAD_PI_B")
    rs_ = vb["rects"]
    b2_ = copy.deepcopy(vb)
    vb["rects"], vb["to"] = rs_[:2], {"junction": "J_S32A"}
    b2_["id"], b2_["rects"], b2_["from"] = "VLOAD_PI_B_S32", rs_[5:], {"junction": "J_S32B"}
    L32["junctions"]["J_S32A"] = [(rs_[1]["xb0"] + rs_[1]["xb1"]) / 2, rs_[1]["yb1"]]
    L32["junctions"]["J_S32B"] = [(rs_[5]["xb0"] + rs_[5]["xb1"]) / 2, rs_[5]["yb1"]]
    L32["corridors"].append(b2_)
    faults.append(("S32", "hole of 24 mm in the Pi feed VLOAD_PI_B (two pieces left)", L32, (), None, None, "flow", ["no corridor of VBAT_SYS between"]))
    def stale_j1001(M):      # S34: J1001 circuit 17 back on SL_DEN (the round-23 module)
        for p_ in M["conn_pi"]["parts"]:
            for d in p_["pads"]:
                if p_["ref"] == "J1001" and d["n"] == "17":
                    d["net"] = "SL_DEN"
    faults.append(("S34", "J1001 circuit 17 on SL_DEN in the module (the stale round-23 conn_pi)", L, (), None, mods_edit(stale_j1001), "pad nets", ["J1001 pin 17 is on SL_DEN", "ICHG_A_EN"]))
    def minifit_j1201(M):      # S36: J1201 back on the Mini-Fit size label
        for p_ in M["conn_starlink_dir"]["parts"]:
            if p_["ref"] == "J1201":
                p_["kind"] = "MINIFIT_2"
    faults.append(("S36", "J1201 (JST B2PS-VH) with the MINIFIT_2 kind again", L, (), None, mods_edit(minifit_j1201), "part kinds", ["J1201 is 'JST B2PS-VH'", "MINIFIT_2"]))
    L35 = copy.deepcopy(L)      # S35: a breakaway tab put on bus copper
    c35 = next(c_ for c_ in L35["corridors"] if c_["id"] == "VLOAD_PI_B")
    r35 = c35["rects"][0]
    L35["panel"]["tabs"].append(dict(xb=round((r35["xb0"] + r35["xb1"]) / 2, 2), yb=round(r35["yb0"] - 0.5, 2), along=[1, 0], width_mm=5.0, edge=-1))
    faults.append(("S35", "breakaway tab put on the Pi feed VLOAD_PI_B", L35, (), None, None, "panel", ["from copper VLOAD_PI_B"]))
    # round 37 (placement-reasonableness audit H5 / M6, short audit M1 / L1): seeds for the new and changed rows
    faults.append(("S37", "B1 undone: Q113 moved 33 mm away from Q112 (the A-chain pair split again)", L, (), None, mods_edit(shift(CH, "Q113", -33.0, 0.0)), "part links", ["Q113 (prog)", "CHG_ICHG_A"]))
    faults.append(("S38", "H1 undone: U106's VCCB bypass C155 moved 6 mm off pin 8", L, (), None, mods_edit(shift("b01_pin_v8", "C155", 0.0, 6.0)), "part links", ["C155 (decoupling)", "U106.8"]))
    faults.append(("S39", "M6 undone: D201 turned back (PV_POS 0.70 mm from D204's PV_NEG)", L, (), None, mods_edit(flip("b02_pv_v9", "D201")), "pv spacing", ["D201", "PV_POS", "PV_NEG", "1.0 mm needed"]))
    def swap_pads(mod, ref, a, b):      # a polarity / pin-order fault: the nets of two pads of one part swapped
        def f(M):
            p_ = next(p for p in M[mod]["parts"] if p["ref"] == ref)
            pa = [d for d in p_["pads"] if d["n"] == a]
            pb = [d for d in p_["pads"] if d["n"] == b]
            na, nb = pa[0]["net"], pb[0]["net"]
            for d in pa:
                d["net"] = nb
            for d in pb:
                d["net"] = na
        return f
    faults.append(("S40", "short audit M1: Q305 gate and source pads swapped (letter pins D / G / S)", L, (), None, mods_edit(swap_pads("b03_iso_v8", "Q305", "3", "4")), "pad nets", ["Q305 pin 4", "A1_DDA_G"]))
    faults.append(("S41", "short audit M1: diode D201 reversed (letter pins A / K)", L, (), None, mods_edit(swap_pads("b02_pv_v9", "D201", "1", "2")), "pad nets", ["D201 pin 1", "PV_NEG"]))
    faults.append(("S42", "short audit L1: JP1201 read as a short (both pads on SL_VIN, the stale alias)", L, (), None, mods_edit(swap_pads("conn_starlink_dir", "JP1201", "2", "2") if False else (lambda M: [d.update(net="SL_VIN") for p_ in M["conn_starlink_dir"]["parts"] if p_["ref"] == "JP1201" for d in p_["pads"]])), "pad nets", ["JP1201 pin 2", "SL_OUT"]))
    faults.append(("S43", "H4 undone: U304's CAP capacitor C308 moved 4 mm off pin 11 (gate-drive paths already FAIL unseeded, so the decoupling class is seeded)", L, (), None, mods_edit(shift("b03_iso_v8", "C308", 0.0, 4.0)), "part links", ["C308 (decoupling)", "U304.11"]))
    caught = 0
    # module checker V11 seeds (in memory, on the module file)
    mch = json.load(open(os.path.join(fp.ROOT, "state", "placement", "modules", CH + ".json")))
    f0, _ = cv11.rules(mch)
    mk = copy.deepcopy(mch)
    shift(CH, "R103", 0.0, 20.0)({CH: mk})
    fk, _ = cv11.rules(mk)
    k1 = [x for x in fk if "kelvin 'ACP / ACN" in x and "R103" in x and x not in f0]
    print("%-4s %-74s %-10s %s  (%s)" % ("K1", "R103 moved 20 mm (ACP / ACN Kelvin pair split; critic H5)", "module", "CAUGHT" if k1 else "MISSED", "kelvin ... R103"))
    mk2 = copy.deepcopy(mch)
    flip(CH, "C126")({CH: mk2})
    fk2, _ = cv11.rules(mk2)
    k2 = [x for x in fk2 if "C126" in x and x not in f0]
    print("%-4s %-74s %-10s %s  (%s)" % ("K2", "C126 turned 180 degrees (module checker)", "module", "CAUGHT" if k2 else "MISSED", "C126 faces / crossed"))
    mk3 = copy.deepcopy(mch)
    shift(CH, "C126", 0.0, 7.0)({CH: mk3})
    fk3, _ = cv11.rules(mk3)
    k3 = [x for x in fk3 if "hot loop 'boost output loop'" in x and "pad path" in x and x not in f0]
    print("%-4s %-74s %-10s %s  (%s)" % ("S33", "C126 moved 7 mm away from the boost pair, same turn (critic V18 F4)", "module", "CAUGHT" if k3 else "MISSED", "hot loop 'boost output loop' pad path"))
    caught += bool(k1) + bool(k2) + bool(k3)
    nmod = 3
    for fid, what, L2, refs, nle, mods, chk, wants in faults:
        res = run(L2, refs, nle, mods)
        line = res.get(chk, "")
        ok = line[12:16] == "FAIL" and all(w in line and w not in base.get(chk, "") for w in wants)
        caught += ok
        print("%-4s %-74s %-10s %s  (%s)" % (fid, what, chk, "CAUGHT" if ok else "MISSED", "; ".join(wants)))
        if not ok:
            print("    %s" % line[:700])
    lanes_for(())
    print("seeded faults V11: %d of %d caught (V8's F1 to F5, V9's N1 to N7, the audit's S1, S5 to S8, V10's S9 to S15, V10b's S16 to S19, V11's S20 to S32, S34 to S36, round 37's S37 to S43, module K1 / K2 / S33)" % (caught, len(faults) + nmod))
    return 0 if caught == len(faults) + nmod else 1


if __name__ == "__main__":
    sys.exit(main())
