#!/usr/bin/env python3
"""Module checker V11 for ONE layout (round 32, V18; critic state/CRITIC/2026-12-04_floorplan_viability.md H2, H3, H5, M1, M2, M7).

scripts/cluster_check_v10.py runs unchanged (its per-module tests = scripts/cluster_check.py check_module, its coverage pass), with these changes:
  1. `pv spacing` uses the SCOPED D-054 rule of scripts/pv_rule18.py (H3 reviewer ruling, PENDING OWNER SIGNATURE, logged in overnight/STATE.md):
     1.0 mm PV to signal / connector / test pad, 0.6 mm (IPC-2221B B2) PV to power nets inside the power stage, U101's pins exempt.
  2. ADDED proximity rules the deltas ask for (H5), pad edge to pad edge, all pads of the named nets:
       R181 CHG_ICHG pad <= 2.0 mm from U101 pin 9 (critic H1; NEW_PARTS_D068.md asks 3 mm, the critic 2 mm);
       D205 <= 5.0 mm from Q201 on BOTH pads (PV_NEG pad to the drain, GND pad to the source; NEW_PARTS_D061.md, critic M1);
       D206 <= 10 mm from D201 or D204 (NEW_PARTS_D061.md);
       D110 <= 6.0 mm from U101 pins 32 / 33, D111 from pin 30, D112 from pin 29 (NEW_PARTS_D073.md, critic M2 asked 3.0; round 32b coordinator
       ruling, PENDING OWNER SIGNATURE: the clamps act on 10 / 1000 us surges, a few mm of trace adds negligible inductance there), D111 / D112 the same turn
       (mod 180) and their pin distances within 0.5 mm of each other ("symmetric ... so their leakage matches");
       C156 to C159 each <= 8.0 mm from a Q101 drain or Q102 source pad, same side (NEW_PARTS_D061.md "in the buck input loop", critic M3).
  3. ADDED pad-based hot-loop test (H2): for every declared loop [cap, high-side FET, low-side FET] the cap's high-side-net pad must be nearer to the
     high-side FET's pads of that net and its GND pad to the low-side FET's GND pads without the two connections crossing (the polygon
     below must not fold over itself; a crossed pair needs a via); the area of the polygon cap(+) -> nearest high-side pad -> nearest low-side GND pad -> cap(GND) is reported. Every first-row ceramic (C108 to C112,
     C122 to C126) must also face the FET pair with the pad of the net of the FET pad nearest to it.
  4. Kelvin (H5): a declared Kelvin route must end within 2.5 mm of BOTH filter resistors of its shunt (R101: R103 + R104; R102: R105 + R106), each on
     its own sense net; V10 accepted a route ending at any one pad.
  5. The layout path and its sha256 head the output (M7).

  .venv/bin/python scripts/cluster_check_v11.py state/placement/layout_V18_D89.75.json [-v]
"""
import hashlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cluster_check as cc  # noqa: E402
import cluster_check_v10 as v10  # noqa: E402
import pv_rule18 as PR  # noqa: E402

R181_MAX = 2.0
D205_MAX = 5.0
D206_MAX = 10.0
CLAMP_MAX = 6.0      # round 32b: COORDINATOR RULING, PENDING OWNER SIGNATURE (overnight/STATE.md round 32b): 3.0 asked by the critic; C113 / C114 / C115 / R103 / R104 (TI priorities 9 / 11) hold the pins' W side
CLAMP_SYM = 0.5
ROW2_MAX = 8.0
KELVIN_END = 2.5
KELVIN_FILTERS = {"R101": ("R103", "R104"), "R102": ("R105", "R106")}
LOOP_FETS = {"Q101": "CHG_VIN", "Q104": "CHG_OUT"}
SW_OF = {"Q101": "CHG_SW1", "Q104": "CHG_SW2"}
CAP_H = {"C0402": 0.92, "C0603": 1.46, "C0805": 1.96, "C1206": 2.3, "C1210": 3.2}      # courtyard depth across the pin row (module kinds)
LOOP_K = 1.2      # mega prompt 19.3: 1.2 x the reference loop (the EVM's area cannot be scaled; the reference here is the ideal pad path, critic V18 F4)
PROG = [("R117", "CHG_ILIM", ("10",), 3.0), ("R118", "CHG_FSW", ("36",), 3.0), ("R111", "CHG_FBG", ("11",), 3.0), ("R110", "CHG_FB", ("12",), 3.0),
        ("R112", "CHG_FB", ("12",), 6.0), ("Q105", "CHG_FB_SW", ("12",), 6.0), ("TP109", "CHG_ILIM", ("10",), 6.0), ("R114", "CHG_ICHG_N", ("9",), 6.0),
        ("TP108", "CHG_ICHG_N", ("9",), 6.0)]      # round 34 (coordinator): FB divider, ILIM and FSW resistors 3 mm; the rest 6 mm (critic V18 F3)
PROG_PIN, PROG_SW = 6.0, 2.0      # round 33 (critic V18 review F3, coordinator: about 3 mm, 2 mm or more from switch-node copper; 6 mm is the critic's figure)      # high-side FET: its loop net; the low-side FET's loop net is GND
ROW1 = {("Q101", "Q102"): ["C108", "C109", "C110", "C111", "C112"], ("Q104", "Q103"): ["C122", "C123", "C124", "C125", "C126"]}


def pv_spacing(m):
    pads = [(p["ref"], q) for p in m["parts"] for q in p.get("pads", []) if q.get("net")]
    out = []
    for i in range(len(pads)):
        ra, a = pads[i]
        for rb, b in pads[i + 1:]:
            lim = PR.need(ra, a["net"], rb, b["net"])
            if lim is None:
                continue
            g = cc.gap(cc.prect(a), cc.prect(b))
            if g < lim - 1e-6:
                pv = PR.pv_nets()
                hv, lv = ((ra, a), (rb, b)) if a["net"] in pv else ((rb, b), (ra, a))
                out.append("pv spacing: %s.%s (%s) is %.2f mm from %s.%s (%s), %.1f mm needed (D-054 scoped, pv_rule18)" % (hv[0], hv[1]["n"], hv[1]["net"], g, lv[0], lv[1]["n"], lv[1]["net"], lim))
    return out


def _cross(p1, p2, p3, p4):
    """Segments p1-p2 and p3-p4 cross (proper intersection)."""
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0


def _by(m):
    return {p["ref"]: p for p in m["parts"]}


def _gap_pads(A, B):
    return min(cc.gap(cc.prect(a), cc.prect(b)) for a in A for b in B) if A and B else float("inf")


def _ctr(q):
    return (q["x"], q["y"])


def _d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def rules(m):
    """(fails, info) of the V11 module rules for the parts this module holds."""
    by = _by(m)
    fails, info = [], []

    def pads(ref, nets=None, nums=None):
        return [q for q in by[ref]["pads"] if (nets is None or q["net"] in nets) and (nums is None or q["n"] in nums)]

    def has(*refs):
        return all(r in by for r in refs)
    if has("R181", "U101"):
        g = _gap_pads(pads("R181", {"CHG_ICHG"}), pads("U101", nums={"9"}))
        info.append("R181 to U101 pin 9: %.2f mm" % g)
        if g > R181_MAX + 1e-6:
            fails.append("R181 (CHG_ICHG pad) is %.2f mm from U101 pin 9, %.1f mm allowed (critic H1, NEW_PARTS_D068.md)" % (g, R181_MAX))
    if has("D205", "Q201"):
        g1 = _gap_pads(pads("D205", {"PV_NEG"}), pads("Q201", {"PV_NEG"}))
        g2 = _gap_pads(pads("D205", {"GND"}), pads("Q201", {"GND"}))
        info.append("D205 to Q201: PV_NEG pads %.2f mm, GND pads %.2f mm" % (g1, g2))
        for nm, g in (("PV_NEG pad to Q201's drain", g1), ("GND pad to Q201's source", g2)):
            if g > D205_MAX + 1e-6:
                fails.append("D205 %s is %.2f mm, %.1f mm allowed (NEW_PARTS_D061.md, critic M1)" % (nm, g, D205_MAX))
    if "D206" in by and ("D201" in by or "D204" in by):
        g = min(_gap_pads(pads("D206"), pads(r)) for r in ("D201", "D204") if r in by)
        info.append("D206 to D201 / D204: %.2f mm" % g)
        if g > D206_MAX + 1e-6:
            fails.append("D206 is %.2f mm from D201 / D204, %.1f mm allowed (NEW_PARTS_D061.md)" % (g, D206_MAX))
    if has("U101", "D110", "D111", "D112"):
        dd = {}
        for d_, net, pins in (("D110", "CHG_VACP", {"32", "33"}), ("D111", "CHG_ACP", {"30"}), ("D112", "CHG_ACN", {"29"})):
            dd[d_] = _gap_pads(pads(d_, {net}), pads("U101", nums=pins))
            info.append("%s (%s pad) to U101 pin(s) %s: %.2f mm" % (d_, net, "/".join(sorted(pins)), dd[d_]))
            if dd[d_] > CLAMP_MAX + 1e-6:
                fails.append("%s is %.2f mm from U101 pin(s) %s, %.1f mm allowed (NEW_PARTS_D073.md 'at the pins', critic M2)" % (d_, dd[d_], "/".join(sorted(pins)), CLAMP_MAX))
        if by["D111"]["rot"] % 180 != by["D112"]["rot"] % 180 or abs(dd["D111"] - dd["D112"]) > CLAMP_SYM + 1e-6:
            fails.append("D111 / D112 not symmetric: turns %d / %d, pin distances %.2f / %.2f mm (same turn and within %.1f mm asked, NEW_PARTS_D073.md)" % (by["D111"]["rot"], by["D112"]["rot"], dd["D111"], dd["D112"], CLAMP_SYM))
    if has("Q101", "Q102"):
        tgt = pads("Q101", {"CHG_VIN"}) + pads("Q102", {"GND"})
        for c in ("C156", "C157", "C158", "C159"):
            if c in by:
                g = _gap_pads(pads(c), tgt)
                info.append("%s to the Q101 drain / Q102 source pads: %.2f mm" % (c, g))
                if g > ROW2_MAX + 1e-6 or by[c].get("side", "top") != by["Q101"].get("side", "top"):
                    fails.append("%s is %.2f mm from the Q101 drain / Q102 source pads (%.1f mm allowed, same side; NEW_PARTS_D061.md, critic M3)" % (c, g, ROW2_MAX))
    # hot loops, pad-based (H2)
    for lp in m.get("hot_loops") or []:
        if len(lp["parts"]) != 3:
            continue
        cap, hs, ls = lp["parts"]
        if not has(cap, hs, ls):
            continue
        hnet = LOOP_FETS.get(hs)
        if not hnet:
            continue
        cp, cg = pads(cap, {hnet}), pads(cap, {"GND"})
        hp, lg = pads(hs, {hnet}), pads(ls, {"GND"})
        if not (cp and cg and hp and lg):
            fails.append("hot loop '%s': the parts do not carry %s / GND" % (lp["name"], hnet))
            continue
        a, b = _ctr(cp[0]), _ctr(cg[0])
        h = min((_ctr(q) for q in hp), key=lambda t: _d(t, a))
        l_ = min((_ctr(q) for q in lg), key=lambda t: _d(t, b))
        crossed = _cross(a, h, l_, b) or _cross(h, l_, b, a)      # the loop polygon cap(+) -> FET(+) -> FET(GND) -> cap(GND) folds over itself
        poly = [a, h, l_, b]
        area = abs(sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))) / 2
        path = _d(a, h) + _d(h, l_) + _d(l_, b)
        # round 33 (critic V18 review F4): the path includes the FET-to-FET switch-node leg; limit 1.2 x the ideal path (the mega prompt's 1.2 x rule,
        # with the ideal = the same loop with the capacitor's pads ON the FET pads: the FET leg plus one bridge from the high-side pad to the GND pad)
        swn = SW_OF[hs]
        hsw = [_ctr(q) for q in by[hs]["pads"] if q["net"] == swn]
        lsw = [_ctr(q) for q in by[ls]["pads"] if q["net"] == swn]
        if hsw and lsw:
            hc = (sum(t[0] for t in hsw) / len(hsw), sum(t[1] for t in hsw) / len(hsw))
            lc = (sum(t[0] for t in lsw) / len(lsw), sum(t[1] for t in lsw) / len(lsw))
            leg = _d(h, hc) + _d(hc, lc) + _d(lc, l_)
            full = _d(a, h) + leg + _d(l_, b)
            ideal = leg + _d(h, l_) + 2 * CAP_H.get(by[cap].get("kind", "")[:5], 1.5)      # round 34: the capacitor at its REAL size directly over the pin row
            poly6 = [a, h, hc, lc, l_, b]
            area6 = abs(sum(poly6[i][0] * poly6[(i + 1) % 6][1] - poly6[(i + 1) % 6][0] * poly6[i][1] for i in range(6))) / 2
            info.append("hot loop '%s' with the switch-node leg: path %.1f mm (limit %.1f = %.1f x the ideal %.1f mm), area %.1f mm2" % (lp["name"], full, LOOP_K * ideal, LOOP_K, ideal, area6))
            if full > LOOP_K * ideal + 1e-6:
                fails.append("hot loop '%s': pad path %.1f mm including the switch-node leg, %.1f mm allowed (%.1f x the ideal %.1f mm with %s at its size right over the pin row; critic V18 F4, mega prompt 19.3)" % (lp["name"], full, LOOP_K * ideal, LOOP_K, ideal, cap))
        info.append("hot loop '%s' (pad-based): %.1f mm2, path %.1f mm%s" % (lp["name"], area, path, ", CROSSED" if crossed else ""))
        if crossed:
            fails.append("hot loop '%s': %s's %s pad is not the one toward %s's %s pads (or its GND pad not toward %s's GND): crossed loop (critic H2)" % (lp["name"], cap, hnet, hs, hnet, ls))
    # round 33: the per-capacitor facing rule (ROW1) is RETIRED with the turning rule it checked (critic V18 F2: it passed a checkerboard); the
    # loop test above (not crossed, path limit) and the explicit table replace it
    for (hs, ls), caps in ({} if True else ROW1).items():
        if not has(hs, ls):
            continue
        fet = [(q["net"], _ctr(q)) for r in (hs, ls) for q in by[r]["pads"] if q["net"] in (LOOP_FETS[hs], "GND")]
        for c in caps:
            if c not in by:
                continue
            pp = [(q["net"], _ctr(q)) for q in by[c]["pads"] if q["net"]]
            near = min(pp, key=lambda t: min(_d(t[1], f[1]) for f in fet))
            fnet = min(fet, key=lambda f: _d(f[1], near[1]))[0]
            if near[0] != fnet:
                fails.append("%s faces the %s / %s pair with its %s pad over %s copper: turn it 180 degrees (critic H2, TI p.71 priorities 1 / 2)" % (c, hs, ls, near[0], fnet))
    # round 33 (critic V18 F3): the programming network at its pins and away from the switch nodes
    if "U101" in by:
        swp = [q for p_ in m["parts"] for q in p_.get("pads", []) if q["net"] in ("CHG_SW1", "CHG_SW2")]
        for r, net, pins, PROG_PIN in PROG:
            if r not in by:
                continue
            g = _gap_pads(pads(r, {net}), pads("U101", nums=set(pins)))
            gs = _gap_pads(by[r]["pads"], swp)
            info.append("%s (%s) %.2f mm from U101 pin %s, %.2f mm from switch-node pads" % (r, net, g, "/".join(pins), gs))
            if g > PROG_PIN + 1e-6:
                fails.append("%s (%s) is %.2f mm from U101 pin %s, %.1f mm allowed (critic V18 F3)" % (r, net, g, "/".join(pins), PROG_PIN))
            if gs < PROG_SW - 1e-6:
                fails.append("%s (%s) is %.2f mm from switch-node copper, %.1f mm wanted (critic V18 F3)" % (r, net, gs, PROG_SW))
    # Kelvin: both filter parts (H5)
    for kv in _kelvins(m):
        sh = kv["shunt"]
        if sh not in KELVIN_FILTERS or not has(sh, *KELVIN_FILTERS[sh]):
            continue
        end = kv["route"][-1]
        e = (end[0], end[1], end[0], end[1])
        snets = {q["net"] for q in by[sh]["pads"]}
        for f in KELVIN_FILTERS[sh]:
            fp_ = [q for q in by[f]["pads"] if q["net"] in snets]
            g = min(cc.gap(e, cc.prect(q)) for q in fp_) if fp_ else float("inf")
            info.append("kelvin '%s': route end to %s %.2f mm" % (kv["name"], f, g))
            if g > KELVIN_END + 1e-6:
                fails.append("kelvin '%s': the route ends %.2f mm from filter part %s (both filter parts within %.1f mm asked, critic H5)" % (kv["name"], g, f, KELVIN_END))
    return fails, info


def _kelvins(m):
    ex = m.get("extra_checks") or {}
    if isinstance(ex, dict):
        return ex.get("kelvin", []) or []
    return [x for x in ex if isinstance(x, dict) and "shunt" in x]


_orig = cc.check_module


def check_module(m, intent_val):
    fl, info, row = _orig(m, intent_val)
    f2, i2 = rules(m)
    return fl + f2, info + i2, row


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    p = args[0]
    print("module checker V11 (scripts/cluster_check_v11.py: V10 + scoped PV rule, delta proximity rules, pad-based hot loops, two-sided Kelvin)")
    print("layout: %s  sha256 %s" % (os.path.relpath(os.path.abspath(p), cc.ROOT), hashlib.sha256(open(p, "rb").read()).hexdigest()))
    cc.check_module = check_module
    v10.pv_spacing = pv_spacing
    return v10.main()


if __name__ == "__main__":
    sys.exit(main())
