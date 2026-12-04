#!/usr/bin/env python3
"""Floorplan checker V9 (3 Dec 2026, round 28): V8 (scripts/pack_checks8.py, installed unchanged) with three MODEL CORRECTIONS so that the checker
describes the board that is being designed (netlist V7, stack-up D-031). No limit, budget, figure or threshold of V8 is relaxed; each change is listed
under "Rule changes for Adi to review" in overnight/STATE.md (round 28). V8 and every older checker file stay untouched and reproduce their results.

  .venv/bin/python scripts/floorplan_pack_v9.py state/placement/layout_V16_D84.json > out/V16_D84_check.txt
  .venv/bin/python scripts/floorplan_pack_v9.py --tables

1. Back-to-back charge pair (isolation, flow). V8 (pack_checks7.netlist_packs) knew one charge FET per pack: source on CHG_BUS, drain on the pack node.
   Netlist V7 (D-032, state/intent/B04_ports.yaml) charges each dock through an LM74800 driving a common-drain pair (Q405 DGATE + Q408 HGATE, Q435 +
   Q438). V9 reads a pack's CHARGE ELEMENT from the netlist as either one FET (S on CHG_BUS, D on the node) or two FETs in series through a middle net
   that carries no other FET channel (common drain or common source), and treats the element as ONE blocking part: a walk must pass ALL its FETs.
   Its behaviour is read from the netlist and the controller's datasheet row (table CTRL): the controller is the U part whose pins drive the
   element's gates; with EN off every gate is off and only the body diodes conduct (S -> D of an N-FET); with EN on the FET on the ideal-diode gate
   pin conducts forward only (anode to cathode) and every other FET of the element conducts both ways. Required: EN on -> forward conducts, reverse
   blocked (every pack); dock packs (PACKS kind W: PRT-004, D-032 "a dock is not charged without the Pi") also: EN pin pulled down by default (a
   resistor to GND on the EN net or one series resistor away, no resistor to a power rail) and with EN off NO conduction either way. The middle
   nets join the set of nets that layout copper may not join (stricter).
2. Copper weight from the stack-up (flow, corridors, lanes, routes, balance: every resistance and every required width). The layout names its
   stack-up (`stackup`: outer_oz, inner_oz, source); thicknesses from table OZ below; widths by the formula V8's 1 oz table comes from
   (state/calcs/trace_widths.py width_mm, IPC-2221B: I = k dT^0.44 A^0.725, k 0.048 outer / 0.024 inner, dT 20 K; the IPC-2221B document itself is
   NOT on disk, so no page of it can be cited) rounded UP to 0.1 mm (the rule of pack_checks7.tw). Cross-check at load: the trace_widths.md section 1
   column "Outer 2 oz (D-031)" rows (8.5 A 1.9 mm, 12.6 A 3.2 mm, 9.8 A 2.3 mm, 7.4 A 1.6 mm, 6.7 A 1.4 mm, 11.1 A 2.7 mm) are each within +0.1 mm
   (rounding up) of the computed width, else the checker stops. A layout without `stackup` is checked at V8's 1 oz / 0.5 oz exactly.
3. Ground plane returns (`returns`). V8 models every return as a GND strip. When the layout declares `gnd_plane` (a solid GND layer, D-031,
   state/calcs/layer_count.md V6g "Plane rules" 1), V9 replaces V8's strip test by four plane tests (V8's bottom ground-fill test is kept unchanged):
   a. no copper of another net on the plane layer, and the plane is not cut under any bus of 1 A or more: at every 0.5 mm along the bus, within a
      window that reaches the needed width beyond each edge of the bus (the needed band may lie anywhere that overlaps the bus), at least the
      needed width of uncut plane, where the needed width is the inner-layer width
      for the bus current at the plane's thickness (same formula, k 0.024: layer_count.md rule 5 "12.6 A at 20 K needs a 19.5 mm band of 1 oz inner
      copper"). Cuts: the layout's declared plane cuts (slots, keep-outs), copper of other nets on the plane layer, through-hole pads of other nets +
      0.3 mm (JLC "Inner layer PTH pad hole to copper clearance: 0.3mm", datasheets/jlcpcb_capabilities.md), via fields of other nets + 0.2 mm as solid
      holes (JLC "Inner layer via hole to copper clearance: 0.2mm"; at the 1.0 mm field pitch the web between antipads is under layer_count.md rule 2's
      1.3 mm), screw holes (3.2 mm ASSUMED, + 0.5 mm, as `spacing`), and the outline less 0.5 mm (mega prompt 5.6).
   b. every power-return part has a GND via field within FIELD_NEAR (3 mm, V8's figure) of its GND pads, and the fields of a block (module) hold
      ceil(I / 0.96 A) vias for the sum of its parts' currents. 0.96 A per 0.3 mm via: layer_count.md V6g plane rule 3 (18 um average plating,
      datasheets/jlcpcb_capabilities.md "Average Hole Plating Thickness: 18um"; IPC-2221 internal-layer formula, 20 K), recomputed here. Power-return
      parts, read from the netlist: the low-side switch of every switch net (a fitted FET with drain on it and source on GND; if none, a U part with
      pins on it and on GND), every other fitted FET with source on GND and drain on a net of 1 A or more, and every connector with a GND pin and a
      pin on a net of 1 A or more (its through-hole GND pins count: layer_count.md rule 4 ties them solid to the plane; an SMD GND pin needs a field).
   c. no high-current return crosses a split: the plane is flood-filled on a 0.5 mm grid; more than one region of 25 mm2 or more (GND_ISLAND, V8's
      figure) is a split, and every bus whose band lies in more than one region, or outside the largest, fails.
   e. V8's bottom ground-fill test (one piece) becomes: every bottom fill region of 25 mm2 or more is tied to the plane by a GND via field or a
      through-hole GND pin (V8 needed one piece because the fill was its return conductor; with the plane the fill only has to be grounded).
   d. the switching stages have their OWN fields next to their switches: every low-side switch of a switch net has a GND field within 3 mm of its
      GND pads that is not within 3 mm of a switch of another stage.
   A bus that leaves a connector with NO GND pin (the PV pair J201) returns through that connector's other power pin: its return is that partner
   bus (which must be drawn), not the plane; its return resistance in `flow` is the partner bus's.
   `flow` then takes each bus's return resistance from the plane band under it (0.5 mm slices, each at min(uncut, needed width) of plane copper),
   a strip of the plane: by Rayleigh's monotonicity the plane's resistance is no higher than that of a strip of it, so the value is an upper bound
   under the same end assumption V8's return strips make. V8 took it from the GND strips (`returns_for`).
"""
import glob
import io
import json
import math
import os
import re
import sys
from contextlib import redirect_stdout

import floorplan_pack as fp
import pack_checks5 as c5
import pack_checks6 as c6
import pack_checks7 as c7
import pack_checks8 as c8

ROOT = c5.ROOT
VERSION = "V9 (3 Dec 2026, round 28: V8 + back-to-back charge pair, stack-up copper weight, ground-plane returns)"

# ---------------------------------------------------------------- 2. stack-up
OZ = {("outer", 1): (0.035, "JLC 4-layer stack-up tables: outer copper 0.035 mm (state/datasheets/jlcpcb_capabilities.md 'Stack-up'); V8's T_OUT"),
      ("outer", 2): (0.070, "state/calcs/trace_widths.py line 48 OUTER_T = 0.070 mm, 2 oz outer (DECISIONS D-031); JLC multilayer 'Finished Outer Layer Copper ... 1 oz / 2 oz'"),
      ("inner", 0.5): (0.0152, "JLC 4-layer stack-up tables: inner copper 0.0152 mm (jlcpcb_capabilities.md 'Stack-up'); V8's T_IN"),
      ("inner", 1): (0.0304, "state/calcs/layer_count.md V6g: inner 1 oz 0.0304 mm ASSUMED (2 x JLC's 0.0152 mm; jlcpcb_capabilities.md NOT ON FILE row)")}
V8_STACK = dict(outer_oz=1, inner_oz=0.5, source="checker V8 (no `stackup` in the layout)")
MD_2OZ = {8.5: 1.9, 12.6: 3.2, 9.8: 2.3, 7.4: 1.6, 6.7: 1.4, 11.1: 2.7}      # state/calcs/trace_widths.md section 1, column "Outer 2 oz (D-031)"
_ORIG = {}
_ST = {}


def ceil01(w):
    return math.ceil(w * 10 - 1e-9) / 10.0


def wf(amps, t_mm, outer=True):
    """state/calcs/trace_widths.py width_mm: IPC-2221B, 20 K."""
    k = 0.048 if outer else 0.024
    a = (amps / (k * fp.DT ** 0.44)) ** (1 / 0.725)
    return a / (t_mm / 0.0254) * 0.0254


def stack_of(L):
    s = L.get("stackup") or V8_STACK
    to, ti = OZ.get(("outer", s.get("outer_oz"))), OZ.get(("inner", s.get("inner_oz")))
    if to is None or ti is None:
        raise SystemExit("checker V9: layout stack-up %r names a copper weight with no thickness row in pack_checks9.OZ" % s)
    return dict(s, t_out=to[0], t_in=ti[0], src_out=to[1], src_in=ti[1])


def apply_stack(L):
    """Set every thickness and every width table of the older files to the layout's stack-up (restored first, so one process can check several)."""
    if not _ORIG:
        _ORIG.update(T_OUT=fp.T_OUT, T_IN=fp.T_IN, T_OUTER=c5.T_OUTER, T_INNER=c5.T_INNER, REQUIRED=list(fp.REQUIRED), REQUIRED_2PACK=list(fp.REQUIRED_2PACK),
                     FLOW_NEED=dict(c5.FLOW_NEED), TW=dict(c7.TW))
    S = stack_of(L)
    fp.T_OUT, fp.T_IN = S["t_out"], S["t_in"]
    c5.T_OUTER, c5.T_INNER = S["t_out"] * 1e-3, S["t_in"] * 1e-3
    if (S["outer_oz"], S["inner_oz"]) == (V8_STACK["outer_oz"], V8_STACK["inner_oz"]):
        fp.REQUIRED[:] = _ORIG["REQUIRED"]
        fp.REQUIRED_2PACK[:] = _ORIG["REQUIRED_2PACK"]
        c5.FLOW_NEED.clear()
        c5.FLOW_NEED.update(_ORIG["FLOW_NEED"])
        c7.TW.clear()
        c7.TW.update(_ORIG["TW"])
    else:
        for a, w_md in MD_2OZ.items():      # the cross-check against the calc's own column (2 oz outer only)
            w = ceil01(wf(a, S["t_out"]))
            if S["outer_oz"] == 2 and not (w_md - 1e-9 <= w <= w_md + 0.1 + 1e-9):
                raise SystemExit("checker V9: %.1f A at 2 oz computes %.1f mm, trace_widths.md section 1 says %.1f mm: tables disagree, stopped" % (a, w, w_md))
        fp.REQUIRED[:] = [(i, ceil01(wf(a, S["t_out"])), a) for i, w, a in _ORIG["REQUIRED"]]
        fp.REQUIRED_2PACK[:] = [(i, ceil01(wf(a, S["t_out"])), a) for i, w, a in _ORIG["REQUIRED_2PACK"]]
        c5.FLOW_NEED.clear()
        c5.FLOW_NEED.update({k: (ceil01(wf(a, S["t_out"])), a) for k, (w, a) in _ORIG["FLOW_NEED"].items()})
        c7.TW.clear()
        c7.TW.update({a: ceil01(wf(a, S["t_out"])) for a in _ORIG["TW"]})
    _ST["stack"] = S
    return S


# ---------------------------------------------------------------- 1. charge elements (back-to-back pairs)
CTRL = {      # controller part: EN pin, ideal-diode gate pin (conducts anode -> cathode only when on), other gate pins, what EN low does, source
    "LM74800QDRRRQ1": dict(en="6", dgate="1", other=("8",), off="DGATE and HGATE both off (body diodes only)",
                           src="state/datasheets/lm7480.md section 2 (Table 6-1, p.3: 1 DGATE, 6 EN/UVLO, 8 HGATE) and section 3 (p.16, p.17: 'With EN low, both the DGATE and HGATE drivers are pulled low')"),
    "LM74700QDBVRQ1": dict(en="3", dgate="5", other=(), off="GATE off, the body diode conducts forward",
                           src="state/datasheets/lm74700-q1.md section 2b (Table 5-1, p.3: 3 EN, 5 GATE); shutdown conducts through the body diode (LM74700-Q1 p.15, quoted in lm7480.md section 0)"),
}
_PARTS = {}
_EXTRA_NL = {}      # seeded faults: {"pin": {...}, "drop": set(refs)} applied to the netlist in memory


def parts_of():
    if not _PARTS:
        import yaml
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "*.yaml"))):
            d = yaml.safe_load(open(f)) or {}
            cs = d.get("components")
            for r, v in (cs.items() if isinstance(cs, dict) else []):
                if isinstance(v, dict):
                    _PARTS[r] = str(v.get("part", ""))
    return _PARTS


def nl():
    """c7.netlist() with the in-memory seed edits applied (no file is written)."""
    N = c7.netlist()
    if not _EXTRA_NL:
        return N
    pin = {k: v for k, v in N["pin"].items() if k[0] not in _EXTRA_NL.get("drop", ())}
    pin.update(_EXTRA_NL.get("pin", {}))
    return dict(pin=pin, dnp=N["dnp"], comps=(N["comps"] - set(_EXTRA_NL.get("drop", ()))))


def fets():
    """{ref: {S, D, G}} of every fitted Q part (three-terminal)."""
    N, out = nl(), {}
    for (r, pn), n in N["pin"].items():
        if re.match(r"Q\d", r) and r not in N["dnp"] and pn in ("S", "D", "G"):
            out.setdefault(r, {})[pn] = n
    return {r: v for r, v in out.items() if len(v) == 3}


def netlist_packs9():
    """{node: dict(dd=[refs], elems=[tuple of refs], mids=[nets])}. Dd: S on the node, D on BAT_BANK (as V8). Charge element: from CHG_BUS, one FET to
    the node, or two FETs through a middle net that no third FET channel touches and that is none of BAT_BANK / CHG_BUS / VBAT_SYS."""
    F = fets()
    BANK, CHG, SYS = c7.BANK_NET, c7.CHG_NET, c7.SYS_NET
    out = {}
    chan = {}
    for r, t in F.items():
        for n in (t["S"], t["D"]):
            chan.setdefault(n, set()).add(r)
    for r, t in F.items():
        if t["D"] == BANK and t["S"] not in (CHG, SYS):
            out.setdefault(t["S"], dict(dd=[], elems=[], mids=[]))["dd"].append(r)
    for r, t in F.items():
        ends = [x for x in ("S", "D") if t[x] == CHG]
        if len(ends) != 1:
            continue
        far = t["D" if ends[0] == "S" else "S"]
        if far in (BANK, SYS, CHG):
            continue
        others = chan.get(far, set()) - {r}
        if not others:
            continue
        pair = None
        if len(others) == 1:
            q = next(iter(others))
            tq = F[q]
            node = tq["S"] if tq["D"] == far else tq["D"]
            common = (t["D"] == far and tq["D"] == far) or (t["S"] == far and tq["S"] == far)
            if common and node not in (BANK, SYS, CHG) and node != far and chan.get(node):
                pair = (r, q, far, node)
        if pair:
            out.setdefault(pair[3], dict(dd=[], elems=[], mids=[]))
            out[pair[3]]["elems"].append((pair[0], pair[1]))
            out[pair[3]]["mids"].append(far)
        elif ends[0] == "S":
            out.setdefault(far, dict(dd=[], elems=[], mids=[]))["elems"].append((r,))
    # a middle net is not a pack node (it only appears above when one of its FETs also had S on CHG_BUS and D on it, which the pair claims)
    mids = {m for v in out.values() for m in v["mids"]}
    return {n: v for n, v in out.items() if n not in mids}


def packs9():
    NP = netlist_packs9()
    out = []
    for k, lb, h, hn, nd, kd in c7.PACKS:
        v = NP.get(nd, dict(dd=[], elems=[], mids=[]))
        out.append(dict(key=k, label=lb, hdr=h, hnet=hn, node=nd, kind=kd, dd=sorted(v["dd"]), elems=list(v["elems"]), mids=list(v["mids"]),
                        dc=sorted({r for e in v["elems"] for r in e})))
    return out


def walk_problems9(pk, path, kind, others, to_bank=False):
    """c7.walk_problems with the charge element as ONE part: a charge walk must pass ALL the FETs of the pack's charge element."""
    refs = [q["ref"] for p, q, a, b in path]
    nets = {a for p, q, a, b in path} | {b for p, q, a, b in path}
    out = []
    if kind == "charge":
        if c7.CHG_LINK not in refs:
            out.append("does not pass the charger link %s" % c7.CHG_LINK)
        el = pk.get("elems") or []
        if not any(all(r in refs for r in e) for e in el):
            out.append("does not pass the charge element of the pack (%s: %s, from %s to %s in the netlist): the pack is reached without its cell" % (
                " or ".join(" + ".join(e) for e in el) or "none in the netlist", "back-to-back pair" if any(len(e) == 2 for e in el) else "charge diode FET", c7.CHG_NET, pk["node"]))
        if c7.BANK_NET in nets:
            out.append("passes %s: a pack would be charged from the load rail, i.e. from another pack (D-026 item 2)" % c7.BANK_NET)
    else:
        if not any(r in refs for r in pk["dd"]):
            out.append("does not pass a discharge diode FET of the pack (%s, source on %s, drain on %s in the netlist): the pack node is joined to the bank without its cell" % (" / ".join(pk["dd"]) or "none in the netlist", pk["node"], c7.BANK_NET))
        if not to_bank and c7.BANK_NODE[0] not in refs:
            out.append("does not pass the bank shunt %s" % c7.BANK_NODE[0])
        if c7.CHG_NET in nets:
            out.append("passes %s: a load would be fed through the charger rail" % c7.CHG_NET)
    foreign = sorted(nets & others)
    if foreign:
        out.append("passes the pack node %s of ANOTHER pack (D-026 item 2: no path may join two packs)" % ", ".join(foreign))
    return out


def element_model(pk, el):
    """What the charge element el of pack pk does, read from the netlist and CTRL. dict(ctrl, part, en_net, default_off, why_default, off_fwd, off_rev,
    on_fwd, on_rev, problems)."""
    N, F, P = nl(), fets(), parts_of()
    out = dict(ctrl=None, part=None, en_net=None, default_off=False, why_default="", problems=[])
    gates = {F[r]["G"]: r for r in el if r in F}
    ctrls = sorted({r for (r, pn), n in N["pin"].items() if r.startswith("U") and n in gates and r not in N["dnp"]})
    if len(ctrls) != 1:
        out["problems"].append("its gates (%s) are driven by %d controller(s) (%s): exactly one wanted" % (", ".join(sorted(gates)), len(ctrls), ", ".join(ctrls) or "none"))
        return out
    u = ctrls[0]
    part = P.get(u, "")
    out.update(ctrl=u, part=part)
    row = CTRL.get(part)
    if row is None:
        out["problems"].append("controller %s is %s: no datasheet row in pack_checks9.CTRL (EN pin, ideal-diode gate): its behaviour cannot be read" % (u, part or "a part with no number"))
        return out
    upin = {pn: n for (r, pn), n in N["pin"].items() if r == u}
    dg = upin.get(row["dgate"])
    diode_fets = [r for r in el if F.get(r, {}).get("G") == dg]
    if not diode_fets:
        out["problems"].append("no FET of the element has its gate on %s pin %s (ideal-diode gate, %s)" % (u, row["dgate"], row["src"]))
    for r in el:
        g = F.get(r, {}).get("G")
        if g not in (upin.get(p) for p in (row["dgate"],) + tuple(row["other"])):
            out["problems"].append("FET %s's gate (%s) is on no gate pin of %s (%s)" % (r, g, u, row["src"]))
    en = upin.get(row["en"])
    out["en_net"] = en
    # default state of EN: walk through two-pin resistors (up to two hops); a resistor to GND = pull-down, a resistor to a power rail = pull-up
    R2 = {}
    for (r, pn), n in N["pin"].items():
        if re.match(r"R\d", r) and r not in N["dnp"]:
            R2.setdefault(r, {})[pn] = n
    R2 = {r: v for r, v in R2.items() if len(v) == 2}
    seen, frontier, downs, ups = {en}, [en], [], []
    if en and (c5.ncls(en).startswith("power") and en != "GND"):
        ups.append("the EN net %s is itself a power rail" % en)
    for _ in range(2):
        nxt = []
        for n in frontier:
            for r, v in R2.items():
                if n not in v.values():
                    continue
                o = [x for x in v.values() if x != n]
                o = o[0] if o else n
                if o == "GND":
                    downs.append("%s to GND on %s" % (r, n))
                elif str(c5.ncls(o)).startswith("power"):
                    ups.append("%s from %s on %s" % (r, o, n))
                elif o not in seen:
                    seen.add(o)
                    nxt.append(o)
        frontier = nxt
    out["default_off"] = bool(en) and bool(downs) and not ups
    out["why_default"] = "EN net %s: pull-down %s; pull-up %s" % (en, ", ".join(downs) or "none", ", ".join(ups) or "none")

    def reach(src, dst, fwd_only, both):
        """Nets reachable through the element's FETs: fwd_only FETs conduct S -> D (body diode / ideal diode forward), both = channel on."""
        adj = {}
        for r in el:
            t = F.get(r)
            if not t:
                continue
            adj.setdefault(t["S"], set()).add(t["D"])
            if r in both:
                adj.setdefault(t["D"], set()).add(t["S"])
        st, vis = [src], {src}
        while st:
            n = st.pop()
            for m in adj.get(n, ()):
                if m not in vis:
                    vis.add(m)
                    st.append(m)
        return dst in vis
    node = pk["node"]
    out["off_fwd"] = reach(c7.CHG_NET, node, True, ())
    out["off_rev"] = reach(node, c7.CHG_NET, True, ())
    on_both = [r for r in el if r not in diode_fets]
    out["on_fwd"] = reach(c7.CHG_NET, node, True, on_both)
    out["on_rev"] = reach(node, c7.CHG_NET, True, on_both)
    out["src"] = row["src"]
    out["off_txt"] = row["off"]
    return out


# ---------------------------------------------------------------- isolation (V9)
def check_isolation9(X):
    bad, rows = [], []
    NL, NP = nl(), netlist_packs9()
    PKS = packs9()
    nodes = {pk["node"] for pk in PKS}
    if set(NP) != nodes:
        bad.append("pack table of pack_checks7.py and the netlist disagree: the netlist has the pack nodes %s (Dd: FET source on the node, drain on %s; charge element from %s: one FET or a back-to-back pair), the table has %s" % (
            ", ".join(sorted(NP)) or "none", c7.BANK_NET, c7.CHG_NET, ", ".join(sorted(nodes))))
    for pk in PKS:
        if not any(n == pk["hnet"] for (r, pn), n in NL["pin"].items() if r == pk["hdr"]):
            bad.append("pack table: header %s has no pin on net %s in the netlist (%s): the chain table is stale" % (pk["hdr"], pk["hnet"], pk["label"]))
        if len(pk["dd"]) < 1 or len(pk["elems"]) != 1:
            bad.append("pack table: node %s of %s has %d discharge FET(s) and %d charge element(s) in the netlist (one or two, and exactly one, expected)" % (pk["node"], pk["label"], len(pk["dd"]), len(pk["elems"])))
    for ref, net in (c7.PV_SRC, c7.BANK_NODE):
        if not any(n == net for (r, pn), n in NL["pin"].items() if r == ref):
            bad.append("table: %s has no pin on net %s in the netlist" % (ref, net))
    if not any(r == c7.CHG_LINK and n == c7.CHG_NET for (r, pn), n in NL["pin"].items()) or c7.CHG_LINK in NL["dnp"]:
        bad.append("table: the charger link %s is not a FITTED part on %s in the netlist" % (c7.CHG_LINK, c7.CHG_NET))
    # ---- the charge element's behaviour (ADDED in V9)
    rows.append("charge elements (netlist + controller datasheet rows of pack_checks9.CTRL; EN on: ideal-diode FET forward only, other FETs both ways; EN off: body diodes only):")
    for pk in PKS:
        for el in pk["elems"]:
            m = element_model(pk, el)
            for pr in m["problems"]:
                bad.append("%s: charge element %s: %s" % (pk["label"], " + ".join(el), pr))
            if m["problems"]:
                continue
            need_off = pk["kind"] == "W"
            if not m["on_fwd"]:
                bad.append("%s: charge element %s does not conduct %s -> %s with EN on: the pack cannot be charged" % (pk["label"], " + ".join(el), c7.CHG_NET, pk["node"]))
            if m["on_rev"]:
                bad.append("%s: charge element %s conducts %s -> %s with EN on: the pack would discharge into the charger rail, i.e. into another pack (D-026 item 2)" % (pk["label"], " + ".join(el), pk["node"], c7.CHG_NET))
            if need_off:
                if not m["default_off"]:
                    bad.append("%s: the EN pin of %s (%s) has no default-off pull-down: %s (PRT-004, D-032: a dock is charged only when the Pi enables it)" % (pk["label"], m["ctrl"], m["part"], m["why_default"]))
                if m["off_fwd"] or m["off_rev"]:
                    bad.append("%s: charge element %s with %s EN off (%s) still conducts %s through the body diode(s) (%s): the dock is not isolated with the Pi off (PRT-004, D-032)" % (
                        pk["label"], " + ".join(el), m["ctrl"], m["off_txt"], " and ".join(d for d, f in (("%s -> %s" % (c7.CHG_NET, pk["node"]), m["off_fwd"]), ("%s -> %s" % (pk["node"], c7.CHG_NET), m["off_rev"])) if f), m["src"]))
            rows.append("  %-12s %-10s %s (%s): EN on: forward %s, reverse %s; EN off: forward %s, reverse %s; %s%s" % (
                pk["label"], " + ".join(el), m["ctrl"], m["part"], "conducts" if m["on_fwd"] else "BLOCKED", "conducts" if m["on_rev"] else "blocked",
                "conducts" if m["off_fwd"] else "blocked", "conducts" if m["off_rev"] else "blocked", m["why_default"], " (dock: must block both ways off)" if need_off else ""))
    dn = c7.not_fitted(X)
    for pk in PKS:
        for r in pk["dd"] + pk["dc"]:
            if r not in X.byref:
                bad.append("%s: its diode FET %s is not placed" % (pk["label"], r))
            elif r in dn:
                bad.append("%s: its diode FET %s is marked not fitted in its module file" % (pk["label"], r))
    ispow = c6.power_pred(X)
    for pk in PKS:
        if pk["hdr"] not in X.byref:
            continue
        for kind, (sref, snet, dref, dnet) in (("charge", (c7.PV_SRC[0], c7.PV_SRC[1], pk["hdr"], pk["hnet"])), ("discharge", (pk["hdr"], pk["hnet"], c7.BANK_NODE[0], c7.BANK_NODE[1]))):
            if sref not in X.byref or dref not in X.byref:
                bad.append("%s: %s walk not possible, %s is not placed" % (pk["label"], kind, sref if sref not in X.byref else dref))
                continue
            path = c7.derive(X, sref, snet, dref, dnet, ispow)
            if path is None:
                bad.append("%s: no %s path through the FITTED parts (%s %s to %s %s): the pack is not connected through its cell" % (pk["label"], kind, sref, snet, dref, dnet))
                continue
            probs = walk_problems9(pk, path, kind, nodes - {pk["node"]}, to_bank=True)
            for m in probs:
                bad.append("%s: its %s path %s %s" % (pk["label"], kind, " > ".join(q["ref"] for p, q, a, b in path), m))
            rows.append("  %s, %s: %s%s" % (pk["label"], kind, " > ".join([sref] + [q["ref"] for p, q, a, b in path] + [dref]), "" if not probs else "   <-- FAIL"))
    # ---- copper: nothing joins two of the nets the cells keep apart (V8's test; the middle nets of the pairs ADDED)
    mids = {m for pk in PKS for m in pk["mids"]}
    S = nodes | mids | {c7.BANK_NET, c7.CHG_NET, c7.SYS_NET}
    hits = {}

    def hit(c, other, where):
        w = hits.setdefault((c["id"], c5.cnet(c), other), [])
        if where not in w:
            w.append(where)
    lanes = c6.lanes_of(X)
    jn = {}
    for c in X.cor:
        N, layer = c5.cnet(c), c5.clayer(c)
        if N not in S:
            continue
        for e_ in ("from", "to"):
            e = c[e_]
            if e.get("junction") is not None:
                jn.setdefault(e["junction"], set()).add((N, c["id"]))
            if e.get("net") in S and e["net"] != N:
                hit(c, e["net"], "its `%s` end is entered on net %s of %s" % (e_, e["net"], e.get("module")))
            if e.get("lane") and e.get("module") in X.P:
                zs = [z for z in X.P[e["module"]].lanes if z["name"] == e["lane"]]
                if zs and not any(z["net"] == N for z in zs) and any(z["net"] in S for z in zs):
                    hit(c, zs[0]["net"], "its `%s` end is entered on the lane '%s' (%s) of %s" % (e_, e["lane"], zs[0]["net"], e["module"]))
        for k, r_ in enumerate(c["rects"]):
            r = c5.rr(r_)
            for p, q, d in X.pads:
                if d["net"] in S and d["net"] != N and (d["th"] or p.side == layer) and c5.gap(r, d["r"]) < 1e-6:
                    hit(c, d["net"], "rect %d lies on / touches pad %s.%s in %s" % (k, q["ref"], d["n"], p.id))
            for z in lanes:
                if z["net"] in S and z["net"] != N and z["layer"] == layer and c5.gap(r, z["r"]) < 1e-6:
                    hit(c, z["net"], "rect %d lies on / touches the lane '%s' of %s" % (k, z["name"], z["module"]))
            for f in X.fields:
                if f.get("net") in S and f["net"] != N and c5.gap(r, c5.rr(f)) < 1e-6:
                    hit(c, f["net"], "rect %d touches the via field %s" % (k, f.get("id", "?")))
            for c2 in X.cor:
                M = c5.cnet(c2)
                if c2 is c or M not in S or M == N or c5.clayer(c2) != layer or c["id"] > c2["id"]:
                    continue
                if any(c5.gap(r, c5.rr(k2)) < 1e-6 for k2 in c2["rects"]):
                    hit(c, M, "rect %d touches the strip %s" % (k, c2["id"]))
    for j, v in jn.items():
        if len({n for n, i in v}) > 1:
            cs = sorted(v)
            c = next(c for c in X.cor if c["id"] == cs[0][1])
            hit(c, cs[1][0], "it shares the junction %s with %s" % (j, ", ".join("%s (%s)" % (i, n) for n, i in cs[1:])))
    for (cid, N, other), ws in sorted(hits.items()):
        where = "; ".join(ws[:4]) + (" (+%d more places)" % (len(ws) - 4) if len(ws) > 4 else "")
        bad.append("%s (%s) is joined to %s: %s. These nets may meet only through the diode FETs of a cell (D-026 item 2, pack_isolation_a2.md 1.1)" % (cid, N, other, where))
    return ("isolation", bad, "pack table = netlist (%d packs: %s); every charge element behaves as its controller's datasheet says (EN on: forward only; docks: EN pulled down, blocked both ways when off); every diode FET placed and fitted; each pack charged only through its own charge element and discharged only through its own discharge diodes; no copper joins two of %s" % (
        len(PKS), ", ".join("%s on %s, Dd %s, Dc %s" % (pk["key"], pk["node"], "/".join(pk["dd"]), " | ".join("+".join(e) for e in pk["elems"])) for pk in PKS), ", ".join(sorted(S)))), \
        ["pack isolation walks V9 (fitted parts only; charge element = one FET or a back-to-back pair; the netlist-level walk between packs is scripts/intent_rules.py rule R23):"] + rows


def v4_bus_problems9(pk, bus, by_id):
    """c7.v4_bus_problems with the stack-up named in the message (the widths come from c7.tw, which V9 sets to the layout's stack-up)."""
    out = []
    grp = {"chg": [s for s in bus if s["net"] == c7.CHG_NET],
           "node": [s for s in bus if s["net"] == pk["node"] or (s["net"] == c7.BANK_NET and c7.BANK_NODE[0] not in s["after"])]}
    S = _ST.get("stack") or stack_of({})
    for role, ss in grp.items():
        a_need = c7.net_amps(c7.CHG_NET) if role == "chg" else c7.net_amps(pk["node"])
        w_need = c7.tw(a_need)
        for s in ss:
            cs = [by_id[i] for i in s["id"].split("+") if i in by_id]
            if s["amps"] < a_need - 1e-6:
                out.append("bus %s (%s) is entered at %.1f A: the design current of this copper is %.1f A (%s)" % (
                    s["id"], s["net"], s["amps"], a_need, "netlist `i` of %s" % c7.CHG_NET if role == "chg" else "netlist `i` of %s%s" % (pk["node"], ", kept at the older checker's 12 A (netlist 7.0)" if pk["node"] in c7.OLD_FLOOR else "")))
            wsum = sum(c7.cwidth(c) for c in cs)
            if cs and wsum < w_need - c7.W_TOL:
                out.append("bus %s (%s) is %.2f mm wide at its narrowest%s: %.1f A needs %.1f mm (trace_widths.py formula, %g oz outer, 20 C)" % (
                    s["id"], s["net"], wsum, " (both copies together)" if len(cs) > 1 else "", a_need, w_need, S["outer_oz"]))
    return grp, out


# ---------------------------------------------------------------- 3. plane returns
PLANE_STEP = 0.5                    # mm, raster of the plane and slice step along a bus (pack_checks5.FINE)
SCREW_HOLE_R = 1.6 + 0.5            # 3.2 mm hole ASSUMED (`spacing`, floorplan_pack.py) + 0.5 mm copper to the hole (mega prompt 5.6)
PTH_CLR, VIA_CLR = 0.3, 0.2         # JLC inner-layer PTH pad hole / via hole to copper (datasheets/jlcpcb_capabilities.md 'Traces')
PLATE_UM = 18.0                     # datasheets/jlcpcb_capabilities.md 'Average Hole Plating Thickness: 18um'
VIA_HOLE = 0.3                      # layer_count.md V6g rule 3 (0.3 mm drill)


def via_amps():
    """layer_count.md V6g plane rule 3: barrel pi x 0.3 x 0.018 mm2, IPC-2221 internal formula, 20 K -> 0.96 A."""
    a_mm2 = math.pi * VIA_HOLE * PLATE_UM / 1000.0
    a_mil2 = a_mm2 / (0.0254 ** 2)
    return 0.024 * fp.DT ** 0.44 * a_mil2 ** 0.725      # 0.9596 A (layer_count.md prints 0.96); used unrounded


def plane_on(X):
    return bool(X.L.get("gnd_plane"))


def plane_layer(X):
    return (X.L.get("gnd_plane") or {}).get("layer", "inner1")


def fit_vias(f):
    return int((f["xb1"] - f["xb0"] + 1e-6) / c5.VIA_PITCH) * int((f["yb1"] - f["yb0"] + 1e-6) / c5.VIA_PITCH)


class Plane:
    """The GND plane layer as a 0.5 mm raster: 1 = copper of the plane, 0 = cut."""
    def __init__(self, X):
        O = X.O
        self.ox, self.oy = math.floor(O.bbox[0]) - 1.0, math.floor(O.bbox[1]) - 1.0
        self.nx = int(math.ceil((O.bbox[2] + 1.0 - self.ox) / PLANE_STEP))
        self.ny = int(math.ceil((O.bbox[3] + 1.0 - self.oy) / PLANE_STEP))
        self.g = [bytearray(self.nx) for _ in range(self.ny)]
        self.cuts = []
        lay = plane_layer(X)
        for iy in range(self.ny):
            cy = self.oy + (iy + 0.5) * PLANE_STEP
            row = self.g[iy]
            for ix in range(self.nx):
                cx = self.ox + (ix + 0.5) * PLANE_STEP
                if any(q[0] <= cx <= q[2] and q[1] <= cy <= q[3] for q in O.rects) and O.rect_inside((cx, cy, cx, cy), fp.CU_EDGE - 1e-6):
                    row[ix] = 1
        for c in X.cor:
            if c5.clayer(c) == lay and c5.cnet(c) != "GND":
                for k in c["rects"]:
                    self.cut(c5.rr(k), 0.0, "%s copper of %s (%s)" % (lay, c["id"], c5.cnet(c)))
        for k in (X.L.get("gnd_plane") or {}).get("cuts", []):
            self.cut((k["xb0"], k["yb0"], k["xb1"], k["yb1"]), 0.0, "declared plane cut: %s" % k.get("what", "?"))
        for p, q, d in X.pads:
            if d["th"] and d["net"] != "GND":
                self.cut(d["r"], PTH_CLR, "through-hole pad %s.%s (%s)" % (q["ref"], d["n"], d["net"] or "no net"))
        for f in X.fields:
            if f["net"] != "GND":
                self.cut(c5.rr(f), VIA_CLR, "via field %s (%s)" % (f.get("id", "?"), f["net"]))
        for s in X.screws:
            self.disc(s["xb"], s["yb"], SCREW_HOLE_R)

    def cut(self, r, d, what):
        self.cuts.append((r, d, what))
        # a cell is cut when its centre lies in the shape grown by its clearance (centre sampling, as `disc`)
        x0 = max(0, int(math.ceil((r[0] - d - self.ox) / PLANE_STEP - 0.5 - 1e-9)))
        x1 = min(self.nx, int(math.floor((r[2] + d - self.ox) / PLANE_STEP - 0.5 + 1e-9)) + 1)
        y0 = max(0, int(math.ceil((r[1] - d - self.oy) / PLANE_STEP - 0.5 - 1e-9)))
        y1 = min(self.ny, int(math.floor((r[3] + d - self.oy) / PLANE_STEP - 0.5 + 1e-9)) + 1)
        if x1 > x0:
            for iy in range(y0, y1):
                self.g[iy][x0:x1] = bytes(x1 - x0)

    def disc(self, cx, cy, rad):
        for iy in range(max(0, int((cy - rad - self.oy) / PLANE_STEP)), min(self.ny, int((cy + rad - self.oy) / PLANE_STEP) + 1)):
            for ix in range(max(0, int((cx - rad - self.ox) / PLANE_STEP)), min(self.nx, int((cx + rad - self.ox) / PLANE_STEP) + 1)):
                if math.hypot(self.ox + (ix + 0.5) * PLANE_STEP - cx, self.oy + (iy + 0.5) * PLANE_STEP - cy) < rad:
                    self.g[iy][ix] = 0

    def ix(self, x):
        return int(math.floor((x - self.ox) / PLANE_STEP))

    def iy(self, y):
        return int(math.floor((y - self.oy) / PLANE_STEP))

    def regions(self):
        lab = [[0] * self.nx for _ in range(self.ny)]
        sizes = {}
        k = 0
        for y in range(self.ny):
            for x in range(self.nx):
                if not self.g[y][x] or lab[y][x]:
                    continue
                k += 1
                st, n = [(x, y)], 0
                lab[y][x] = k
                while st:
                    a, b = st.pop()
                    n += 1
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        a2, b2 = a + da, b + db
                        if 0 <= a2 < self.nx and 0 <= b2 < self.ny and self.g[b2][a2] and not lab[b2][a2]:
                            lab[b2][a2] = k
                            st.append((a2, b2))
                sizes[k] = n * PLANE_STEP * PLANE_STEP
        self.lab, self.sizes = lab, sizes
        return sizes

    def slices(self, c, need):
        """[(x, y, uncut mm in the window, region labels in the window)] every 0.5 mm along the corridor's rectangles."""
        out = []
        for k in c["rects"]:
            r = c5.rr(k)
            if k["flow"] == "x":
                cy = (r[1] + r[3]) / 2
                hw = need + (r[3] - r[1]) / 2
                n = max(1, int(round((r[2] - r[0]) / PLANE_STEP)))
                for i in range(n):
                    x = r[0] + (i + 0.5) * (r[2] - r[0]) / n
                    ixx = self.ix(x)
                    lo, hi = self.iy(cy - hw), self.iy(cy + hw)
                    col = [self.g[j][ixx] if 0 <= j < self.ny and 0 <= ixx < self.nx else 0 for j in range(lo, hi + 1)]
                    labs = {self.lab[j][ixx] for j in range(max(lo, 0), min(hi, self.ny - 1) + 1) if 0 <= ixx < self.nx and self.g[j][ixx]}
                    out.append((x, cy, sum(col) * PLANE_STEP, labs, (r[2] - r[0]) / n))
            else:
                cx = (r[0] + r[2]) / 2
                hw = need + (r[2] - r[0]) / 2
                n = max(1, int(round((r[3] - r[1]) / PLANE_STEP)))
                for i in range(n):
                    y = r[1] + (i + 0.5) * (r[3] - r[1]) / n
                    iyy = self.iy(y)
                    lo, hi = self.ix(cx - hw), self.ix(cx + hw)
                    row = self.g[iyy] if 0 <= iyy < self.ny else bytearray(self.nx)
                    seg = [row[j] if 0 <= j < self.nx else 0 for j in range(lo, hi + 1)]
                    labs = {self.lab[iyy][j] for j in range(max(lo, 0), min(hi, self.nx - 1) + 1) if 0 <= iyy < self.ny and row[j]}
                    out.append((cx, y, sum(seg) * PLANE_STEP, labs, (r[3] - r[1]) / n))
        return out


def plane(X):
    P = getattr(X, "_v9_plane", None)
    if P is None:
        P = X._v9_plane = Plane(X)
        P.regions()
    return P


def need_w(amps):
    S = _ST.get("stack") or stack_of({})
    return wf(amps, S["t_in"], False)


def bus_amps(X, c):
    by_id = {k["id"]: k for k in X.cor}
    t = by_id.get(c.get("doubled_with"))
    return c.get("amps", 0) + (t.get("amps", 0) if t else 0)


def partner_return(X, c):
    """A bus that ends on a connector with NO GND pin returns through that connector's other power pin (the PV pair J201: PV_CONN_P out, PV_NEG
    back to the reverse FET, whose source is the board GND): (partner net, [its corridors]) or None. Read from the placed pads at run time."""
    net = c5.cnet(c)
    for e in ("from", "to"):
        mid = c[e].get("module")
        if mid not in X.P:
            continue
        for q in X.P[mid].parts:
            nets = {d["net"] for d in q["pads"] if d["net"]}
            if not re.match(r"J\d", q["ref"]) or net not in nets or "GND" in nets:
                continue
            others = sorted(n for n in nets if n != net and float((c5.intent().get(n) or {}).get("i") or 0) >= 1.0)
            if others:
                cs = [k for k in X.cor if c5.cnet(k) in others and k.get("amps", 0) >= 1.0]
                return others[0], cs
    return None


def plane_back(X, cid, amps):
    """mohm of the return of corridor cid: its partner bus when it leaves a connector with no GND pin (partner_return), else the plane band under it
    (0.5 mm slices, each as wide as the uncut plane in the window, plane thickness)."""
    c = next((k for k in X.cor if k["id"] == cid), None)
    if c is None:
        return 0.0
    pr = partner_return(X, c)
    if pr is not None:
        by_id = {k["id"]: k for k in X.cor}
        tot = 0.0
        for k in pr[1]:
            t = by_id.get(k.get("doubled_with"))
            if t is not None and k["id"] > t["id"]:
                continue
            tot += c6.cres(k) if t is None else c6.cres(k) * c6.cres(t) / (c6.cres(k) + c6.cres(t))
        return tot
    P, need = plane(X), need_w(amps)
    S = _ST.get("stack") or stack_of({})
    r = 0.0
    for x, y, u, labs, step in P.slices(c, need):
        w = max(u, 0.05)      # the uncut plane of the window the check verifies
        r += c5.RHO_CU * (step / 1000.0) / ((w / 1000.0) * S["t_in"] * 1e-3) * 1000.0
    return r


def return_parts(X):
    """[(ref, module id, amps, why, switching)] of the power-return parts of the layout (netlist V7, read at run time)."""
    N, F, I = nl(), fets(), c5.intent()
    out = []
    amp = lambda n: float((I.get(n) or {}).get("i") or 0.0)
    done = set()
    for sn in X.switch_nets:
        lows = [r for r, t in F.items() if t["D"] == sn and t["S"] == "GND"]
        if not lows:
            lows = sorted({r for (r, pn), n in N["pin"].items() if r.startswith("U") and n == sn and r not in N["dnp"] and any(n2 == "GND" for (r2, p2), n2 in N["pin"].items() if r2 == r)})
        for r in lows:
            if r in X.byref and r not in done:
                done.add(r)
                out.append((r, X.byref[r][0].id, amp(sn), "low-side switch of %s" % sn, True))
    for r, t in sorted(F.items()):
        if r in done or t["S"] != "GND" or amp(t["D"]) < 1.0 or r not in X.byref:
            continue
        done.add(r)
        out.append((r, X.byref[r][0].id, amp(t["D"]), "FET with source on GND and drain on %s" % t["D"], False))
    for p, q in X.parts:
        if not q["ref"].startswith("J") or q["ref"] in done:
            continue
        nets = {d["net"] for d in q["pads"]}
        if "GND" in nets and any(amp(n) >= 1.0 for n in nets if n != "GND"):
            done.add(q["ref"])
            out.append((q["ref"], p.id, max(amp(n) for n in nets if n != "GND"), "connector with GND and a power pin", False))
    return out


def check_returns9(X):
    """The plane tests a to d (module docstring) and V8's bottom ground-fill test."""
    bad, rows = [], []
    lay, net = plane_layer(X), (X.L.get("gnd_plane") or {}).get("net", "GND")
    P = plane(X)
    VA = via_amps()
    big = sorted([(s, k) for k, s in P.sizes.items() if s >= fp.GND_ISLAND], reverse=True)
    main = big[0][1] if big else None
    rows.append("ground plane (%s, net %s, %s): %.3f mm copper (%s); raster %.1f mm; %d cut shapes; %d region(s) of %.0f mm2 or more (%s)" % (
        lay, net, (X.L.get("gnd_plane") or {}).get("source", "no source given"), _ST["stack"]["t_in"], _ST["stack"]["src_in"], PLANE_STEP, len(P.cuts), len(big), fp.GND_ISLAND,
        ", ".join("%.0f mm2" % s for s, k in big)))
    if net != "GND":
        bad.append("the declared plane is on net %s: the returns are GND (layer_count.md V6g rule 1)" % net)
    # a. no foreign copper on the plane layer; uncut under every bus
    for c in X.cor:
        if c5.clayer(c) == lay and c5.cnet(c) != "GND":
            bad.append("%s (%s) runs on the plane layer %s: the plane carries GND only (layer_count.md V6g rule 1)" % (c["id"], c5.cnet(c), lay))
    if len(big) > 1:
        bad.append("the plane is split into %d regions of %.0f mm2 or more (%s): a return that crosses between them has no path" % (len(big), fp.GND_ISLAND, "; ".join("%.0f mm2" % s for s, k in big[:5])))
    seen = set()
    nb = 0
    for c in X.cor:
        if c5.cnet(c) == "GND" or c.get("amps", 0) < 1.0 or c["id"] in seen:
            continue
        if c.get("doubled_with"):
            seen.add(c["doubled_with"])
        nb += 1
        a = bus_amps(X, c)
        pr = partner_return(X, c)
        if pr is not None:
            if not pr[1]:
                bad.append("%s (%.1f A) leaves a connector with no GND pin: its return is the connector's %s pin, and no bus of %s is drawn" % (c["id"], a, pr[0], pr[0]))
            rows.append("  %-14s %4.1f A  returns on its partner bus %s (%s, %.2f mohm), not on the plane: its connector has no GND pin" % (c["id"], a, "+".join(k["id"] for k in pr[1]) or "NONE", pr[0], plane_back(X, c["id"], a)))
            continue
        need = need_w(a)
        sl = P.slices(c, need)
        worst = min(sl, key=lambda t: t[2])
        if worst[2] < need - 1e-6:
            nbad = sum(1 for t in sl if t[2] < need - 1e-6)
            bad.append("plane cut under %s (%.1f A): %.1f mm of uncut plane within %.1f mm of its edges at (%.1f, %.1f), %.1f mm needed (inner %.3f mm, trace_widths.py formula); %d of %d slices short" % (
                c["id"], a, worst[2], need, worst[0], worst[1], need, _ST["stack"]["t_in"], nbad, len(sl)))
        labs = set().union(*[t[3] for t in sl]) if sl else set()
        bigl = {k for s, k in big}
        if len(big) > 1 and (len(labs & bigl) > 1 or (labs & bigl and main not in labs)):
            bad.append("the return of %s (%.1f A) crosses a split of the plane (its band touches regions %s)" % (c["id"], a, ", ".join("%.0f mm2" % P.sizes[k] for k in sorted(labs & bigl))))
        rows.append("  %-14s %4.1f A  band need %5.1f mm, least uncut %5.1f mm at (%.1f, %.1f); return %.2f mohm in the plane" % (c["id"], a, need, worst[2], worst[0], worst[1], plane_back(X, c["id"], a)))
    # b, d. via fields of the power-return parts
    gf = [f for f in X.fields if f["net"] == "GND"]
    RP = return_parts(X)
    sw_by_mod = {}
    for ref, mid, a, why, sw in RP:
        if sw:
            sw_by_mod.setdefault(mid, []).append(ref)
    by_mod = {}
    for ref, mid, a, why, sw in RP:
        p, q = X.byref[ref]
        gp = [d for d in q["pads"] if d["net"] == "GND"]
        if gp and all(d["th"] for d in gp):
            rows.append("  %-7s %-12s %4.1f A  %s: %d through-hole GND pin(s), tied solid to the plane (layer_count.md rule 4)" % (ref, mid, a, why, len(gp)))
            continue
        near = [f for f in gf if any(c5.gap(c5.rr(f), d["r"]) <= c5.FIELD_NEAR for d in gp)]
        if sw:
            own = [f for f in near if not any(c5.gap(c5.rr(f), d2["r"]) <= c5.FIELD_NEAR for m2, refs2 in sw_by_mod.items() if m2 != mid for r2 in refs2 for d2 in X.byref[r2][1]["pads"] if d2["net"] == "GND")]
            if not own:
                bad.append("switching stage %s: its switch %s (%s, %.1f A) has no GND via field of its own within %.0f mm of its GND pads (fields there: %s)" % (
                    mid, ref, why, a, c5.FIELD_NEAR, ", ".join(f.get("id", "?") for f in near) or "none"))
        elif not near:
            bad.append("%s (%s, %s, %.1f A) has no GND via field to the plane within %.0f mm of its GND pads" % (ref, mid, why, a, c5.FIELD_NEAR))
        g = by_mod.setdefault(mid, dict(a=0.0, refs=[], fields={}))
        g["a"] += a
        g["refs"].append(ref)
        for f in near:
            g["fields"][id(f)] = f
        rows.append("  %-7s %-12s %4.1f A  %s: GND fields within %.0f mm: %s" % (ref, mid, a, why, c5.FIELD_NEAR, ", ".join("%s (%d vias)" % (f.get("id", "?"), fit_vias(f)) for f in near) or "NONE"))
    for mid, g in sorted(by_mod.items()):
        have = sum(fit_vias(f) for f in g["fields"].values())
        want = math.ceil(g["a"] / VA - 1e-9)
        rows.append("  block %-12s %5.1f A (%s): %d vias next to its GND pads, %d needed at %.2f A per via" % (mid, g["a"], " + ".join(g["refs"]), have, want, VA))
        if have < want:
            bad.append("block %s returns %.1f A (%s) to the plane through %d vias next to its GND pads: %d needed at %.2f A per 0.3 mm via (layer_count.md V6g rule 3)" % (mid, g["a"], " + ".join(g["refs"]), have, want, VA))
    # bottom ground fill (V8's raster, obstacles and 25 mm2 figure unchanged). V8 asked for ONE piece because the fill was its return conductor; with
    # the plane the returns run in inner 1, and a fill region is sound when it is tied to the plane: each region of 25 mm2 or more must hold a GND
    # via field or a through-hole GND pin (an untied region is floating copper)
    regs, org = bottom_regions(X)
    bigb = [r for r in regs if r[0] >= fp.GND_ISLAND]
    nreg = len(regs)
    for n_, cx_, cy_, cells in bigb:
        t = region_tied(X, cells, org)
        rows.append("  bottom fill region %5d mm2 round (%.0f, %.0f): %s" % (n_, cx_, cy_, ("tied to the plane by " + t) if t else "NOT TIED"))
        if not t:
            bad.append("bottom ground-fill region of %d mm2 round (%.0f, %.0f) has no GND via field or through-hole GND pin tying it to the plane (floating copper)" % (n_, cx_, cy_))
    ok = "plane mode (%s on %s): no foreign copper on it, uncut under every bus of 1 A or more (%d buses, band = the inner width for its current at %.3f mm), in one piece, %d power-return part(s) with GND via fields at %.2f A per via (switching stages: their own fields); every bottom ground-fill region of %.0f mm2 or more (%d) tied to the plane (%d slivers ignored)" % (
        net, lay, nb, _ST["stack"]["t_in"], len(RP), VA, fp.GND_ISLAND, len(bigb), nreg - len(bigb))
    return ("returns", bad, ok), ["ground-plane returns V9 (%s):" % VERSION] + rows


def bottom_regions(X):
    """floorplan_pack.check's bottom ground-fill raster (1 mm grid, same obstacles, copied unchanged): [(cells, cx, cy, set of (ix, iy))], origin."""
    O = X.O
    gx0, gy0 = int(math.floor(O.bbox[0])), int(math.floor(O.bbox[1]))
    nx, ny = int(math.ceil(O.bbox[2])) - gx0, int(math.ceil(O.bbox[3])) - gy0
    blocked = [[False] * nx for _ in range(ny)]
    obst = [c5.rr(k) for c in X.cor if c5.clayer(c) == "bottom" and c5.cnet(c) != "GND" for k in c["rects"]]
    obst += [z["r"] for p in X.P.values() for z in p.lanes if z["layer"] == "bottom" and z["net"] != "GND"]
    obst += [(d["r"][0] - 0.3, d["r"][1] - 0.3, d["r"][2] + 0.3, d["r"][3] + 0.3) for p, q, d in X.pads if d["th"] and d["net"] != "GND"]
    obst += [(s["xb"] - fp.SCREW_POST / 2, s["yb"] - fp.SCREW_POST / 2, s["xb"] + fp.SCREW_POST / 2, s["yb"] + fp.SCREW_POST / 2) for s in X.screws]
    for iy in range(ny):
        for ix in range(nx):
            cx, cy = gx0 + ix + 0.5, gy0 + iy + 0.5
            if not O.rect_inside((cx, cy, cx, cy), fp.CU_EDGE - 1e-6) or not any(q_[0] <= cx <= q_[2] and q_[1] <= cy <= q_[3] for q_ in O.rects):
                blocked[iy][ix] = True
                continue
            for o in obst:
                if o[0] - 0.25 <= cx <= o[2] + 0.25 and o[1] - 0.25 <= cy <= o[3] + 0.25:
                    blocked[iy][ix] = True
                    break
    seen = [[False] * nx for _ in range(ny)]
    regions = []
    for iy in range(ny):
        for ix in range(nx):
            if blocked[iy][ix] or seen[iy][ix]:
                continue
            stack, cells = [(ix, iy)], set()
            seen[iy][ix] = True
            while stack:
                x, y = stack.pop()
                cells.add((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x2, y2 = x + dx, y + dy
                    if 0 <= x2 < nx and 0 <= y2 < ny and not blocked[y2][x2] and not seen[y2][x2]:
                        seen[y2][x2] = True
                        stack.append((x2, y2))
            n = len(cells)
            regions.append((n, gx0 + sum(c[0] for c in cells) / n + 0.5, gy0 + sum(c[1] for c in cells) / n + 0.5, cells))
    regions.sort(key=lambda r: -r[0])
    return regions, (gx0, gy0)


def region_tied(X, cells, org):
    """A bottom fill region is tied to the plane when a GND via field or a through-hole GND pad stands on one of its cells."""
    gx0, gy0 = org
    for f in X.fields:
        if f["net"] == "GND":
            r = c5.rr(f)
            for ix in range(int(math.floor(r[0])) - gx0, int(math.ceil(r[2])) - gx0):
                for iy in range(int(math.floor(r[1])) - gy0, int(math.ceil(r[3])) - gy0):
                    if (ix, iy) in cells:
                        return "field %s" % f.get("id", "?")
    for p, q, d in X.pads:
        if d["th"] and d["net"] == "GND":
            for ix in range(int(math.floor(d["r"][0] - 0.5)) - gx0, int(math.ceil(d["r"][2] + 0.5)) - gx0):
                for iy in range(int(math.floor(d["r"][1] - 0.5)) - gy0, int(math.ceil(d["r"][3] + 0.5)) - gy0):
                    if (ix, iy) in cells:
                        return "pin %s.%s" % (q["ref"], d["n"])
    return None


# ---------------------------------------------------------------- installation over V8 (no older file is edited)
_DONE = {}


def install():
    if _DONE:
        return
    c8.install()
    _DONE.update(trace=c7.trace, netlist_packs=c7.netlist_packs, packs=c7.packs, walk=c7.walk_problems, v4=c7.v4_bus_problems, iso=c7.check_isolation)
    c7.packs = packs9
    c7.walk_problems = walk_problems9
    c7.v4_bus_problems = v4_bus_problems9
    c7.check_isolation = check_isolation9
    orig_trace = _DONE["trace"]

    def trace9(X, sref, snet, dref, dnet, ispow):
        r = orig_trace(X, sref, snet, dref, dnet, ispow)
        if r is None or not plane_on(X):
            return r
        for s in r[2]:
            if s["kind"] == "bus":
                s["back"] = plane_back(X, s["id"].split("+")[0], s["amps"])
        return r
    c7.trace = trace9
    old_run = c6.run

    def run(L, P, W, H, O=None, X=None):
        res, lines = old_run(L, P, W, H, O, X)
        X = X or c5.LAST_CTX
        _ST["X"] = X
        if plane_on(X):
            r, ln = check_returns9(X)
            _ST["returns"] = r
            lines += ln
        return res, lines
    c6.run = run
    old_check, old_draw = fp.check, fp.draw

    def draw(*a, **k):
        _ST["draw"] = (a, k)
    fp.draw = draw

    def check(path, mods, show_ports=False):
        L = json.load(open(path))
        S = apply_stack(L)
        _ST.pop("returns", None)
        _ST.pop("draw", None)
        buf = io.StringIO()
        with redirect_stdout(buf):
            ok, row = old_check(path, mods, show_ports)
        out = []
        out.append("checker %s: V8 installed unchanged, then the V9 model corrections (scripts/pack_checks9.py docstring)" % VERSION)
        out.append("stack-up (layout `stackup`): outer %g oz = %.3f mm (%s); inner %g oz = %.4f mm (%s); layout source: %s" % (
            S["outer_oz"], S["t_out"], S["src_out"], S["inner_oz"], S["t_in"], S["src_in"], S.get("source", "?")))
        fails = list(row.get("fails", []))
        for ln in buf.getvalue().splitlines():
            if ln.startswith("returns ") and "returns" in _ST:
                n_, bad_, okm = _ST["returns"]
                txt = ("; ".join(bad_[:fp.MAXBAD]) + (" (+%d more)" % (len(bad_) - fp.MAXBAD) if len(bad_) > fp.MAXBAD else "")) if bad_ else okm
                ln = "%-11s %-5s %s" % ("returns", "PASS" if not bad_ else "FAIL", txt)
                fails = [f for f in fails if f != "returns"] + (["returns"] if bad_ else [])
            if ln.startswith("RESULT "):
                fl = [n for n in row.get("fails", []) if n != "returns"] + (["returns"] if "returns" in fails else [])
                ln = "RESULT %s: %s" % (L.get("option", "?"), "PASS" if not fl else "FAIL (%s)" % ", ".join(fl))
                fails = fl
            out.append(ln)
        print("\n".join(out))
        okv = not fails
        if "draw" in _ST:
            a, k = _ST["draw"]
            a = list(a)
            a[6] = okv
            old_draw(*a, **k)
        row = dict(row, ok=okv, fails=fails)
        return okv, row
    fp.check = check


def tables():
    S = stack_of({"stackup": dict(outer_oz=2, inner_oz=1, source="D-031")})
    out = ["checker %s" % VERSION, "V9 stack-up table OZ:"] + ["  %-6s %g oz: %.4f mm  (%s)" % (k[0], k[1], v[0], v[1]) for k, v in sorted(OZ.items())]
    out.append("widths at 2 oz outer / 1 oz inner (trace_widths.py formula, rounded up to 0.1 mm), against trace_widths.md section 1 'Outer 2 oz' and 'Inner 1 oz':")
    for a in sorted(set(list(MD_2OZ) + [7.0, 7.3, 8.0, 10.0, 12.0, 12.7, 15.0])):
        out.append("  %5.1f A  outer 2 oz %.1f mm%s   inner 1 oz %.1f mm" % (a, ceil01(wf(a, S["t_out"])), (" (md %.1f)" % MD_2OZ[a]) if a in MD_2OZ else "", wf(a, S["t_in"], False)))
    out.append("via current for the plane fields: %.4f A per 0.3 mm via (layer_count.md V6g rule 3; 18 um plating, jlcpcb_capabilities.md)" % via_amps())
    out.append("charge-element controllers (CTRL):")
    for k, v in CTRL.items():
        out.append("  %-16s EN pin %s, ideal-diode gate pin %s, other gate pins %s; EN low: %s  [%s]" % (k, v["en"], v["dgate"], "/".join(v["other"]) or "-", v["off"], v["src"]))
    out.append("packs and charge elements read from the netlist:")
    for pk in packs9():
        out.append("  %-12s node %-6s Dd %-12s charge element %s%s" % (pk["label"], pk["node"], "/".join(pk["dd"]), " | ".join(" + ".join(e) for e in pk["elems"]) or "NONE", (" (middle net %s)" % ", ".join(pk["mids"])) if pk["mids"] else ""))
        for el in pk["elems"]:
            m = element_model(pk, el)
            out.append("      %s" % (("; ".join(m["problems"])) if m["problems"] else "%s %s: EN on fwd %s rev %s; EN off fwd %s rev %s; %s" % (
                m["ctrl"], m["part"], m["on_fwd"], m["on_rev"], m["off_fwd"], m["off_rev"], m["why_default"])))
    return out + [""] + c8.tables()
