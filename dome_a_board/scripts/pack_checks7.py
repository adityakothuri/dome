#!/usr/bin/env python3
"""Checker version V7c (2 Dec 2026): the floorplan checker re-derived for the netlist with pack isolation V4 (DECISIONS D-026 item 2, D-028 item 1;
state/calcs/pack_isolation_a2.md 1.1 / 1.3) and for small parts on the underside (state/CAD_SYNC.md exchange 75). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_pack_v7.py state/placement/layout_V7_D96.json          # the wrapper that installs this file
  .venv/bin/python scripts/floorplan_pack_v7.py --tables                                    # chains, design currents, budgets, underside limits

Why a new version (PACKING.md R19.4): scripts/pack_checks5.py CHAINS and scripts/pack_checks6.py check_balance start at (J301, BATA_P) and describe the
topology before V4 (docks as loads, charger output on VBAT_SYS, nothing on CHG_BUS). On the netlist at HEAD `flow` and `balance` fail on ANY layout.
The older files (floorplan_pack.py, pack_checks5.py, pack_checks6.py, outline.py) are NOT edited: this file is installed over them at run time by
install(), so every older result stays reproducible with the older scripts.

What install() changes, and nothing else:
  flow       REPLACED by check_flow here: the chains of the V4 topology (table CHAINS below, built from PACKS and LOADS), followed through FITTED parts
             only (a not-fitted fallback link is not a path), each with the parts it must pass. Every test of pack_checks6.check_flow is kept (bus not
             drawn, doubled copies joined, per-bus plan target, chain drop / loss / return budget, Starlink 15 mohm round trip, +5V_PI 2 mohm each way,
             doubling-back as a WARNING). Added: design current and width of every bus on a V4 net (CHG_BUS, the four pack nodes, the BAT_BANK branches)
             from the netlist `i` fields; a resistance budget for the charger rail to each pack and for pack node + bank branch of each pack.
  balance    REPLACED by check_balance here: the two-A-pack test of pack_checks6 unchanged in its model and limit (two_pack_a.md), on the V4 path; ADDED
             the four-source test (mixed_bank.md section 1 model, same 64 % limit).
  isolation  ADDED: the pack table against the netlist; every cell placed; every pack reached only through its own diode FETs; no copper joining two
             of {pack nodes, CHG_BUS, BAT_BANK, VBAT_SYS}.
  underside  ADDED: the limits of state/placement/underside_V6.json (CAD_SYNC exchange 75) for every part on the bottom side.
  under      one rule of floorplan_pack.py not applied on the outlines the underside table names (UNDER_YB_MAX, the flat step of envelope v3): see the
             table's `replaces` entry. Every other `under` rule stays.
Every other check, limit and threshold is the older code, running unchanged.
"""
import glob
import json
import math
import os
import re

import floorplan_pack as fp
import pack_checks5 as c5
import pack_checks6 as c6

ROOT = c5.ROOT
VERSION = "V7c (2 Dec 2026, pack isolation V4, underside table)"
UNDER_TABLE = os.path.join(ROOT, "state", "placement", "underside_V6.json")

# ---------------------------------------------------------------- V4 topology tables (source at each). Verified against state/intent at every run (check `isolation`)
BANK_NET, CHG_NET, SYS_NET = "BAT_BANK", "CHG_BUS", "VBAT_SYS"      # state/intent/_shared.yaml lines 5, 6, 9 (notes rewritten for V4, D-028)
PV_SRC = ("J201", "PV_CONN_P")      # state/intent/B02_pv_input.yaml PV_CONN_P pins [J201.3, F201.1]; unchanged from pack_checks5.CHAINS
BANK_NODE = ("R501", "BAT_BANK")    # bank side of the INA228 shunt (_shared.yaml BAT_BANK note); unchanged from pack_checks6.check_balance
CHG_LINK = "JP101"                  # state/intent/B01_charger.yaml JP101: "charger output isolation link, CHG_BAT to CHG_BUS ... FITTED by default"
PACKS = [                           # (key, name, header, header net, pack node, kind A = LF-H in A / W = wing pack on a dock)
    ("A1", "pack A1", "J301", "BATA1_P", "PK_A1", "A"),            # B03_hub.yaml BATA1_P pins [J301.3, F301.1]; _shared.yaml PK_A1
    ("A2", "pack A2", "J321", "BATA2_P", "PK_A2", "A"),            # B03_hub.yaml BATA2_P pins [J321.3, F321.1]; B03_hub.yaml PK_A2
    ("P1", "dock R pack", "J401", "P1_PORT", "P1_PK", "W"),        # B04_ports.yaml P1_PORT (J401.2), P1_PK. Dock 1 = dock R as pack_checks5.CHAINS ("battery A to dock R", J401)
    ("P2", "dock L pack", "J431", "P2_PORT", "P2_PK", "W"),        # B04_ports.yaml P2_PORT (J431.2), P2_PK
]
LOADS = [("Starlink", "J1201", "SL_OUT"), ("the Pi", "J1001", "+5V_PI")]      # unchanged from pack_checks5.CHAINS (load part, load net)
# Chains (built by chains() from the three tables above; mega prompt 19.1; pack_isolation_a2.md 1.1 drawing):
#   charge     PV header > PV block > charger > JP101 > CHG_BUS > Dc of the pack > pack node > stage / port switch > pack header      x 4 packs
#   discharge  pack header > stage / port switch > pack node > Dd pair of the pack > BAT_BANK > R501 > VBAT_SYS > U601 FETs > VLOAD > load   x 4 packs x 2 loads
# NOT a chain any more: "battery A to dock R / L" of pack_checks5.CHAINS. A dock is a pack; that current would be one pack charging another, which D-026
# item 2 forbids in hardware. The two docks are covered as packs: 'PV to dock R / L pack' and 'dock R / L pack to <load>'.

# ---- design currents: the netlist `i` field of the net (state/intent, read at run time), never under the figure the older checker used for the same copper
OLD_FLOOR = {"P1_PK": 12.0, "P2_PK": 12.0}      # B04_ports.yaml P1_PK / P2_PK i = 7.0 (wing pack limit); floorplan_pack.REQUIRED tested this copper (BAT_BANK_P1 / P2:
                                                # bar to port shunt) at 12 A, 6.1 mm (trace_widths.md row "B port, each (earlier upper bound) 12 A"). The higher figure is KEPT
TW = {7.0: 2.9, 7.3: 3.1, 8.0: 3.5, 8.5: 3.8, 10.0: 4.7, 12.0: 6.1, 15.0: 8.3}      # mm, state/calcs/trace_widths.md column "Outer 1 oz" (rows 7 A, 7.3 A, 8 A, 8.5 A, 10 A, 12 A, 15 A)
W_TOL = 0.05                        # mm, the tolerance floorplan_pack.py uses in its width tests (`needs[...][1] - 0.05`, `w_need - 0.05`)
# ---- resistance budgets, by the method of pack_checks5 / pack_checks6 (PACKING.md R11.3): the plan's length target (PACKING.md R10.1) of copper at the
# trace_widths.md width for the design current, 1 oz outer, 20 C. PACKING.md R10.1 has NO V4 rows; each V4 bus INHERITS the target of the bus whose job it took:
CHG_LEN = 30.0                      # mm. R10.1 row "Charger to shunt (VBAT_SYS) | 8 | top | 3.5 | under 30 mm" (pack_checks5.FLOW_LEN["VBAT_SYS"]). Since V4 the charger's
                                    # output bus is CHG_BUS, from JP101 to the Dc of EACH pack: all CHG_BUS bus copper on the way to one pack, together, against 30 mm.
                                    # OPEN: the plan's owner has not written a V4 row; a dock's cell further than 30 mm of copper from JP101 fails until one is written
NODE_LEN = {"A": 30.0,              # mm. R10.1 row "Stage to bank bar (BANK_A1, BANK_A2) | 7 each | under 30 mm" (FLOW_LEN["BANK_A1"]). Since V4 that run is two buses
                                    # in series (stage > pack node bus > cell, cell > BAT_BANK branch > bar): BOTH together against the one 30 mm target
            "W": 40.0}              # mm. R10.1 row "Bank bar to port 1, to port 2 (BAT_BANK_P1 / P2) | 12 each | 40 mm" (FLOW_LEN["BAT_BANK_P1"]). Since V4: port shunt >
                                    # pack node bus > cell, cell > BAT_BANK branch > bar: BOTH together against the one 40 mm target
OFF_CHAIN = ("VBAT_SYS",)           # required buses (floorplan_pack.REQUIRED, unchanged) that no V4 chain passes: VBAT_SYS outside the bar is only the fallback level B
                                    # path JP104 (NOT FITTED, B01_charger.yaml) > R501. Its per-bus plan target is still tested, directly
# ---- pack balance
PATH_A = (16.2, 41.5)               # mohm low / high, state/calcs/mixed_bank.md section 0, table "Battery A path, per pack" Total (= two_pack_a.md line 40)
PATH_W = (23.1, 107.2)              # mohm low / high, state/calcs/mixed_bank.md section 0, table "Wing path, per pack (new)" Total
SHARE4_MAX = c6.SHARE_MAX           # 0.64: two_pack_a.md line 182 (7 A LF-H limit / 10.9 A); a wing's continuous limit is the same 7 A (mixed_bank.md section 7 table,
                                    # row "Firmware | wing continuous limit | 7 A (LF-H) | 7 A (unchanged)"), so the same share limit is applied to every pack
SHARE4_PAPER = (0.59, 0.43)         # mixed_bank.md section 1 table row "A1 + A2 + two wings | Z: zero-ohm packs (bound)": worst LF-H 59 %, worst wing 43 % (no board copper)

_NL = {}


def netlist():
    """state/intent at HEAD: {(ref, pin): net}, not-fitted references, all references."""
    if not _NL:
        import yaml
        pin, dnp, comps = {}, set(), set()
        for f in sorted(glob.glob(os.path.join(ROOT, "state", "intent", "*.yaml"))):
            d = yaml.safe_load(open(f)) or {}
            cs, ns = d.get("components"), d.get("nets")
            for r, v in (cs.items() if isinstance(cs, dict) else []):
                comps.add(r)
                if isinstance(v, dict) and v.get("dnp"):
                    dnp.add(r)
            for n, v in (ns.items() if isinstance(ns, dict) else []):
                for p in (v or {}).get("pins", []) if isinstance(v, dict) else []:
                    r, pn = str(p).split(".", 1)
                    pin[(r, pn)] = n
        _NL.update(pin=pin, dnp=dnp, comps=comps)
    return _NL


def netlist_packs():
    """Pack nodes as the netlist defines them: a net with a fitted FET whose source is on it and whose drain is on BAT_BANK (discharge diode Dd) and a
    fitted FET whose drain is on it and whose source is on CHG_BUS (charge diode Dc). {node: {dd: [refs], dc: [refs]}}"""
    NL, out = netlist(), {}
    for (r, pn), n in NL["pin"].items():
        if pn != "S" or not re.match(r"Q\d", r) or r in NL["dnp"]:
            continue
        d = NL["pin"].get((r, "D"))
        if d == BANK_NET and n not in (CHG_NET, SYS_NET):
            out.setdefault(n, dict(dd=[], dc=[]))["dd"].append(r)
        if n == CHG_NET and d and d not in (BANK_NET, SYS_NET):
            out.setdefault(d, dict(dd=[], dc=[]))["dc"].append(r)
    return out


def packs():
    NP = netlist_packs()
    return [dict(key=k, label=lb, hdr=h, hnet=hn, node=nd, kind=kd, dd=sorted(NP.get(nd, {}).get("dd", [])), dc=sorted(NP.get(nd, {}).get("dc", []))) for k, lb, h, hn, nd, kd in PACKS]


def chains():
    """(name, source part, source net, load part, load net, pack key, charge | discharge)"""
    out = [("PV to %s" % lb, PV_SRC[0], PV_SRC[1], h, hn, k, "charge") for k, lb, h, hn, nd, kd in PACKS]
    out += [("%s to %s" % (lb, ln), h, hn, lr, lnet, k, "discharge") for k, lb, h, hn, nd, kd in PACKS for ln, lr, lnet in LOADS]
    return out


def net_amps(net):
    return max(float((c5.intent().get(net) or {}).get("i") or 0.0), OLD_FLOOR.get(net, 0.0))


def tw(amps):
    """Outer 1 oz width for a design current: the trace_widths.md row, else the same formula rounded up to 0.1 mm (as floorplan_pack.required_for)."""
    return TW.get(round(amps, 2)) or math.ceil(fp.width_for(amps, True) * 10 - 1e-9) / 10.0


def role_budget(pk, role):
    """(mohm, A, mm, width mm) of the charger rail to pack pk (role 'chg') or of its pack node bus + bank branch (role 'node')."""
    ln, a = (CHG_LEN, net_amps(CHG_NET)) if role == "chg" else (NODE_LEN[pk["kind"]], net_amps(pk["node"]))
    w = tw(a)
    return c5.RHO_CU * (ln / 1000.0) / ((w / 1000.0) * c5.T_OUTER) * 1000.0, a, ln, w


def cwidth(c):
    return min((k["yb1"] - k["yb0"]) if k["flow"] == "x" else (k["xb1"] - k["xb0"]) for k in c["rects"])


def not_fitted(X):
    """References that are not fitted: `dnp` in the netlist or in the placed module file (a second instance's references included)."""
    if getattr(X, "_v7_dnp", None) is None:
        s = set(netlist()["dnp"])
        for p in X.P.values():
            for m, q in zip(p.mod["parts"], p.parts):
                if m.get("dnp"):
                    s.add(q["ref"])
        X._v7_dnp = s
    return X._v7_dnp


def derive(X, sref, snet, dref, dnet, ispow):
    """pack_checks5.derive_chain over FITTED parts only: [(module, part, net in, net out)] or None."""
    keep, old = X.parts, c5.is_power
    dn = not_fitted(X)
    X.parts = [(p, q) for p, q in keep if q["ref"] not in dn]
    c5.is_power = ispow
    try:
        return c5.derive_chain(X, sref, snet, dref, dnet)
    finally:
        X.parts, c5.is_power = keep, old


def net_graph(X, net):
    """Corridors of `net` as a graph, by what the layout DECLARES and draws: a strip joins its two ends (module or junction); two strips that touch on
    one layer join; a junction standing on another strip joins it (a via). The rules of pack_checks6.check_rails. {vertex: set(vertex)}; vertices
    ('C', id), ('M', module id), ('J', junction)."""
    cs = [c for c in X.cor if c5.cnet(c) == net]
    jn = X.L.get("junctions", {})
    adj = {}

    def link(a, b):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    def endv(c, e):
        return ("M", c[e]["module"]) if c[e].get("module") else ("J", str(c[e].get("junction")))
    for c in cs:
        for e in ("from", "to"):
            link(("C", c["id"]), endv(c, e))
    for i_, a in enumerate(cs):
        for b in cs[i_ + 1:]:
            if c5.clayer(a) == c5.clayer(b) and any(c5.gap(c5.rr(k1), c5.rr(k2)) < 1e-6 for k1 in a["rects"] for k2 in b["rects"]):
                link(("C", a["id"]), ("C", b["id"]))
        for e in ("from", "to"):
            jp = jn.get(a[e].get("junction"))
            if jp:
                for b in cs:
                    if b is not a and any(c5.pt_rect(jp[0], jp[1], c5.rr(k)) < 0.3 for k in b["rects"]):
                        link(("J", str(a[e]["junction"])), ("C", b["id"]))
    return adj


def joined_path(X, net, ma, mb):
    """Least-resistance run of strips of `net` that really joins module ma to module mb (declared ends, touching strips, junctions; other modules of the
    net may lie between: their own copper joins their pads). [vertices] or None. A doubled strip counts as its two copies in parallel."""
    import heapq
    adj = net_graph(X, net)
    by_id = {c["id"]: c for c in X.cor}
    src, dst = ("M", ma), ("M", mb)
    if src not in adj or dst not in adj:
        return None

    def cost(v):
        if v[0] != "C":
            return 1e-3
        c = by_id[v[1]]
        t = by_id.get(c.get("doubled_with"))
        return c6.cres(c) if not t else c6.cres(c) * c6.cres(t) / (c6.cres(c) + c6.cres(t))
    best, pq, n = {src: 0.0}, [(0.0, 0, src, [src])], 0
    while pq:
        d, _, v, path = heapq.heappop(pq)
        if v == dst:
            return path
        if d > best.get(v, 1e18) + 1e-12:
            continue
        for w in sorted(adj.get(v, ())):
            nd = d + cost(w)
            if nd < best.get(w, 1e18) - 1e-12:
                best[w] = nd
                n += 1
                heapq.heappush(pq, (nd, n, w, path + [w]))
    return None


def v4_nets():
    return {CHG_NET, BANK_NET} | {nd for k, lb, h, hn, nd, kd in PACKS}


def trace(X, sref, snet, dref, dnet, ispow):
    """pack_checks6.trace_chain (copied, same segments and notes) with two changes: the path is derived through FITTED parts only, and on the V4 nets
    (CHG_BUS, BAT_BANK, the pack nodes) the bus between two modules is the run of strips that really JOINS them (joined_path), not the nearest strips
    of the net (pack_checks5.corridor_path, which stays in use for every other net). (parts, points, segments, notes) or None."""
    path = derive(X, sref, snet, dref, dnet, ispow)
    if path is None:
        return None
    V4 = v4_nets()
    by_id = {c["id"]: c for c in X.cor}
    pts = [c6.pad_pt(X.byref[sref][1], snet)]
    prev_mod, segs, notes, passed = X.byref[sref][0], [], [], [sref]
    amps = 0.0
    hops = [(p, q, a, b) for p, q, a, b in path] + [(X.byref[dref][0], X.byref[dref][1], dnet, None)]
    for p, q, a, b in hops:
        tgt = c6.pad_pt(q, a)
        if p.id != prev_mod.id:
            between = []
            if a in V4:
                vp = joined_path(X, a, prev_mod.id, p.id)
                cp = None
                if vp is not None:
                    ids = [v[1] for v in vp if v[0] == "C"]
                    line, cur = [], pts[-1]
                    for i in ids:
                        ln = c5.centre_line(by_id[i])
                        if c5.dist(cur, ln[-1]) < c5.dist(cur, ln[0]):
                            ln = ln[::-1]
                        line += ln
                        cur = ln[-1]
                    cp = (line, 0.0, ids)
                    between = [(v[1], vp[k - 1][1], vp[k + 1][1]) for k, v in enumerate(vp) if v[0] == "M" and 0 < k < len(vp) - 1 and vp[k - 1][0] == "C" and vp[k + 1][0] == "C"]
                if cp is None or not cp[2]:
                    notes.append("no run of %s strips joins %s and %s (by the ends the layout enters, strips that touch, junctions): the bus is not drawn" % (a, prev_mod.id, p.id))
                    cp = None
            else:
                cp = c5.corridor_path(X, a, pts[-1], tgt)
                if cp is None:
                    notes.append("no corridor of %s between %s and %s: the bus is not drawn" % (a, prev_mod.id, p.id))
            if cp is not None:
                ids = cp[2]
                amps = max(by_id[i].get("amps", 0) + (by_id.get(by_id[i].get("doubled_with"), {}).get("amps", 0) if by_id[i].get("doubled_with") else 0) for i in ids)
                first, last = cp[0][0], cp[0][-1]
                prev_q = X.byref[passed[-1]][1]
                ids_a, ids_b = ([ids[0]], [ids[-1]]) if a in V4 else (ids, ids)
                for m_, pa, pb, q_, ids_ in ((prev_mod, pts[-1], c6.to_strip(X, ids_a, pts[-1]), prev_q, ids_a), (p, c6.to_strip(X, ids_b, tgt), tgt, q, ids_b)):
                    if c6.touches(X, ids_, q_, a):
                        continue
                    r_, ln_, w_, how = c6.mod_copper(X, m_, a, pa, pb, amps)
                    if ln_ > 0.05:
                        segs.append(dict(kind="mod", id=m_.id, net=a, mohm=r_, back=0.0, mm=ln_, amps=amps, how=how, after=list(passed)))
                for mid, ca, cb in between:      # a module of the net that the run passes through: its own copper between the two strips
                    if mid in X.P:
                        la, lb = c5.centre_line(by_id[ca]), c5.centre_line(by_id[cb])
                        pa, pb = min(((u, v) for u in (la[0], la[-1]) for v in (lb[0], lb[-1])), key=lambda t: c5.dist(t[0], t[1]))
                        r_, ln_, w_, how = c6.mod_copper(X, X.P[mid], a, pa, pb, amps)
                        if ln_ > 0.05:
                            segs.append(dict(kind="mod", id=mid, net=a, mohm=r_, back=0.0, mm=ln_, amps=amps, how=how + " (passed through)", after=list(passed)))
                seen_ = set()
                for i in ids:
                    c = by_id[i]
                    twin = by_id.get(c.get("doubled_with"))
                    if i in seen_:
                        continue
                    if twin:
                        seen_.add(twin["id"])
                        miss_ = [e for e in ("from", "to") if not c6.twin_end_joined(X, twin, c, e)] + [e for e in ("from", "to") if not c6.twin_end_joined(X, c, twin, e)]
                        if miss_:
                            notes.append("doubled bus %s + %s: not joined at %s (no through-hole pad of %s and no via field of it touching both copies there): counted as ONE copy" % (
                                c["id"], twin["id"], " and ".join(sorted(set(miss_))) + " end(s)", a))
                            twin = None
                    r_ = c6.cres(c) if not twin else c6.cres(c) * c6.cres(twin) / (c6.cres(c) + c6.cres(twin))
                    rb = sum(c6.cres(g) for g in X.cor if c5.cnet(g) == "GND" and i in g.get("returns_for", []))
                    segs.append(dict(kind="bus", id=i if not twin else "%s+%s" % (i, twin["id"]), net=a, mohm=r_, back=rb, mm=c6.clen(c), amps=c.get("amps", 0) + (twin.get("amps", 0) if twin else 0),
                                     how="%s %.2f mm%s" % (c5.clayer(c), c.get("width_mm", 0), (" in parallel with %s %.2f mm" % (c5.clayer(twin), twin.get("width_mm", 0))) if twin else ""), after=list(passed)))
                open_ = c5.pt_rect(first[0], first[1], prev_mod.box) + c5.pt_rect(last[0], last[1], p.box)
                if a not in V4 and open_ > c5.CHAIN_GAP:
                    notes.append("no corridor of %s joins %s and %s: the bus is not drawn there (the nearest, %s, ends %.0f mm short of the two boxes)" % (a, prev_mod.id, p.id, "+".join(ids), open_))
                pts += cp[0]
        else:
            if not amps:
                amps = max([c.get("amps", 0) for c in X.cor if c5.cnet(c) == snet] or [0.0])
            r_, ln_, w_, how = c6.mod_copper(X, p, a, pts[-1], tgt, amps)
            if ln_ > 0.05:
                segs.append(dict(kind="mod", id=p.id, net=a, mohm=r_, back=0.0, mm=ln_, amps=amps, how=how, after=list(passed)))
        pts.append(tgt)
        passed.append(q["ref"])
        if b is not None:
            pts.append(c6.pad_pt(q, b))
        prev_mod = p
    return [q["ref"] for p, q, a, b in path], pts, segs, notes


def v4_bus_problems(pk, bus, by_id):
    """ADDED test of the buses on the V4 nets along a path of pack pk: each entered at the design current of its copper (netlist `i`), each as wide as
    trace_widths.md asks for it. bus = the path's bus segments."""
    out = []
    grp = {"chg": [s for s in bus if s["net"] == CHG_NET],
           "node": [s for s in bus if s["net"] == pk["node"] or (s["net"] == BANK_NET and BANK_NODE[0] not in s["after"])]}
    for role, ss in grp.items():
        a_need = net_amps(CHG_NET) if role == "chg" else net_amps(pk["node"])
        w_need = tw(a_need)
        for s in ss:
            cs = [by_id[i] for i in s["id"].split("+") if i in by_id]
            if s["amps"] < a_need - 1e-6:
                out.append("bus %s (%s) is entered at %.1f A: the design current of this copper is %.1f A (%s)" % (
                    s["id"], s["net"], s["amps"], a_need, "netlist `i` of %s" % CHG_NET if role == "chg" else "netlist `i` of %s%s" % (pk["node"], ", kept at the older checker's 12 A (netlist 7.0)" if pk["node"] in OLD_FLOOR else "")))
            wsum = sum(cwidth(c) for c in cs)
            if cs and wsum < w_need - W_TOL:
                out.append("bus %s (%s) is %.2f mm wide at its narrowest%s: %.1f A needs %.1f mm (trace_widths.md, 1 oz outer, 20 C)" % (
                    s["id"], s["net"], wsum, " (both copies together)" if len(cs) > 1 else "", a_need, w_need))
    return grp, out


def walk_problems(pk, path, kind, others, to_bank=False):
    """What is wrong with a derived path for pack pk: the parts it must pass (netlist), the nets it may not touch."""
    refs = [q["ref"] for p, q, a, b in path]
    nets = {a for p, q, a, b in path} | {b for p, q, a, b in path}
    out = []
    if kind == "charge":
        if CHG_LINK not in refs:
            out.append("does not pass the charger link %s" % CHG_LINK)
        if not any(r in refs for r in pk["dc"]):
            out.append("does not pass the charge diode FET of the pack (%s, source on %s, drain on %s in the netlist): the pack is reached without its cell" % (" / ".join(pk["dc"]) or "none in the netlist", CHG_NET, pk["node"]))
        if BANK_NET in nets:
            out.append("passes %s: a pack would be charged from the load rail, i.e. from another pack (D-026 item 2)" % BANK_NET)
    else:
        if not any(r in refs for r in pk["dd"]):
            out.append("does not pass a discharge diode FET of the pack (%s, source on %s, drain on %s in the netlist): the pack node is joined to the bank without its cell" % (" / ".join(pk["dd"]) or "none in the netlist", pk["node"], BANK_NET))
        if not to_bank and BANK_NODE[0] not in refs:
            out.append("does not pass the bank shunt %s" % BANK_NODE[0])
        if CHG_NET in nets:
            out.append("passes %s: a load would be fed through the charger rail" % CHG_NET)
    foreign = sorted(nets & others)
    if foreign:
        out.append("passes the pack node %s of ANOTHER pack (D-026 item 2: no path may join two packs)" % ", ".join(foreign))
    return out


# ---------------------------------------------------------------- flow (V4)
def check_flow(X):
    bad, rows, erows, warn = [], [], [], []
    no_boost = fp.BOOST_MOD in set(X.L.get("dropped", []))
    alias = {"SL_OUT": "SL_VIN"} if no_boost else {}
    ispow = c6.power_pred(X)
    cable = X.O.d.get("dock_cable")
    by_id = {c["id"]: c for c in X.cor}
    PK = {pk["key"]: pk for pk in packs()}
    nodes = {pk["node"] for pk in PK.values()}
    done_bus, done_role, said = set(), set(), set()
    pi_txt, sl_txt = "+5V_PI not drawn", ""
    comps = netlist()["comps"]

    def once(msg):
        if msg not in said:
            said.add(msg)
            bad.append(msg)
    for name, sref, snet, dref, dnet, key, kind in chains():
        pk = PK[key]
        dnet = alias.get(dnet, dnet)
        if sref not in X.byref or dref not in X.byref:
            load_gone = kind == "discharge" and dref not in X.byref and sref in X.byref
            if load_gone:
                rows.append("%s: %s is not placed (dropped scope), chain not tested" % (name, dref))      # as pack_checks6: a dropped LOAD is scope, not a fault
            else:
                bad.append("chain '%s': %s is not placed%s" % (name, sref if sref not in X.byref else dref, " (a pack header of the netlist)" if (pk["hdr"] not in X.byref and pk["hdr"] in comps) else ""))
            continue
        path = derive(X, sref, snet, dref, dnet, ispow)
        if path is None:
            bad.append("chain '%s': no series path from %s to %s through the FITTED parts of the placed pad nets: the chain cannot be followed" % (name, snet, dnet))
            continue
        for m in walk_problems(pk, path, kind, nodes - {pk["node"]}):
            bad.append("chain '%s': its path %s %s" % (name, " > ".join([sref] + [q["ref"] for p, q, a, b in path] + [dref]), m))
        refs, pts, segs, notes = trace(X, sref, snet, dref, dnet, ispow)
        for n_ in notes:
            bad.append("chain '%s': %s" % (name, n_))
        bx = (sum(abs(v[0] - u[0]) for u, v in zip(pts, pts[1:])) - abs(pts[-1][0] - pts[0][0])) / 2
        by = (sum(abs(v[1] - u[1]) for u, v in zip(pts, pts[1:])) - abs(pts[-1][1] - pts[0][1])) / 2
        bus = [s for s in segs if s["kind"] == "bus"]
        mod = [s for s in segs if s["kind"] == "mod"]
        dv = sum(s["mohm"] * s["amps"] for s in segs)
        dw = sum(s["mohm"] * s["amps"] ** 2 for s in segs) / 1000.0
        dvb = sum(s["mohm"] * s["amps"] for s in bus)
        dwb = sum(s["mohm"] * s["amps"] ** 2 for s in bus) / 1000.0
        rv = sum(s["back"] * s["amps"] for s in bus)
        assumed = sum(s["mohm"] for s in mod if s["how"].startswith("ASSUMED"))
        rows.append("%s: %s. Path %.0f mm, straight %.0f mm; runs back %.0f mm along Xb, %.0f mm along Yb. Buses: %s" % (
            name, " > ".join([sref] + refs + [dref]), c5.plen(pts), c5.dist(pts[0], pts[-1]), bx, by, ", ".join(s["id"] for s in bus) or "none"))
        # ---- V4 nets: design current and width of every bus on the chain (ADDED)
        grp, probs = v4_bus_problems(pk, bus, by_id)
        for m in probs:
            once(m)
        # ---- budgets
        bv = bw = 0.0
        btxt = []
        for role, ss in grp.items():
            if not ss:
                continue
            rb, a, ln, w = role_budget(pk, role)
            bv += rb * a
            bw += rb * a ** 2 / 1000.0
            r = sum(s["mohm"] for s in ss)
            what = ("charger rail to %s (all %s bus copper from %s to its charge diode)" % (pk["label"], CHG_NET, CHG_LINK)) if role == "chg" else \
                   ("%s: pack node bus + bank branch (%s)" % (pk["label"], " + ".join(sorted({s["net"] for s in ss}))))
            btxt.append("%s %.2f of %.2f mohm" % ("CHG_BUS" if role == "chg" else "node+bank", r, rb))
            k_ = (key, role, tuple(s["id"] for s in ss))
            if k_ not in done_role:
                done_role.add(k_)
                if r > rb + 1e-9:
                    once("%s is %.2f mohm (%s), its target is %.2f mohm (%.0f mm at the %.1f mm of trace_widths.md for %.1f A; plan target INHERITED from PACKING.md R10.1, see pack_checks7.py)" % (
                        what, r, " + ".join("%s %.2f" % (s["id"], s["mohm"]) for s in ss), rb, ln, w, a))
        seen_key = set()
        in_grp = [id(s) for ss in grp.values() for s in ss]
        for s in bus:
            if id(s) in in_grp:
                continue
            pb = c6.plan_budget(s["id"], no_boost)
            if pb is None:
                continue
            k0 = next(k for k in sorted(c5.FLOW_LEN, key=len, reverse=True) if s["id"].split("+")[0] == k or s["id"].split("+")[0].startswith(k + "_"))
            if k0 not in seen_key:      # one target per bus and chain (pack_checks6 gave every corridor of a bus its own: stricter here)
                seen_key.add(k0)
                bv += pb[0] * pb[1]
                bw += pb[0] * pb[1] ** 2 / 1000.0
            if s["id"] not in done_bus and s["id"] != "5V_PI" and not s["id"].startswith(("VLOAD_SL", "SL_VIN")):
                done_bus.add(s["id"])
                if s["mohm"] > pb[0] + 1e-9:
                    bad.append("bus %s is %.2f mohm (%.1f mm at %s), its own plan target is %.2f mohm (%.0f mm at the trace_widths.md width; plan target, PACKING.md R10.1)" % (s["id"], s["mohm"], s["mm"], s["how"], pb[0], c5.FLOW_LEN[k0]))
        extra = ""
        if "Starlink" in name:
            k0 = next((i for i, s in enumerate(segs) if BANK_NODE[0] in s["after"]), len(segs))
            part = segs[k0:]
            out_, back_ = sum(s["mohm"] for s in part), sum(s["back"] for s in part)
            if out_ + back_ > c6.SL_ROUND_TRIP[1] + 1e-9:
                bad.append("chain '%s': board copper from the bank node to the Starlink header and back is %.2f mohm (%.2f out + %.2f back), limit %.1f (starlink_direct.md line 217)" % (name, out_ + back_, out_, back_, c6.SL_ROUND_TRIP[1]))
            sl_txt = "bank node to the Starlink header and back %.2f mohm (%.1f allowed, starlink_direct.md line 217: ASSUMED 5 to 15)" % (out_ + back_, c6.SL_ROUND_TRIP[1])
            extra = "; CALC budget: bank node to header and back %.2f mohm of %.1f (starlink_direct.md line 217), copper in the bar and the switch included, returns inside modules in the inner-1 plane not counted" % (out_ + back_, c6.SL_ROUND_TRIP[1])
        if "the Pi" in name:
            p5 = [s for s in segs if s["net"] == "+5V_PI"]
            out_, back_ = sum(s["mohm"] for s in p5), sum(s["back"] for s in p5)
            if out_ > c5.PI_RAIL_MOHM + 1e-9:
                once("+5V_PI copper is %.2f mohm from the regulator's output link to the header (in-module copper on +5V_PI included), limit %.1f each way (pi_rail.md line 45)" % (out_, c5.PI_RAIL_MOHM))
            if back_ > c5.PI_RAIL_MOHM + 1e-9:
                once("+5V_PI return copper is %.2f mohm, limit %.1f each way (pi_rail.md line 45)" % (back_, c5.PI_RAIL_MOHM))
            pi_txt = "+5V_PI %.2f mohm out (copper on +5V_PI inside the regulator module included), %.2f mohm back (%.1f allowed each way, pi_rail.md line 45)" % (out_, back_, c5.PI_RAIL_MOHM)
            extra = "; CALC budget: +5V_PI %.2f out / %.2f back of %.1f mohm each way (pi_rail.md line 45)" % (out_, back_, c5.PI_RAIL_MOHM)
        cab = ""
        if cable and pk["kind"] == "W":
            rc = cable["mohm_per_m"] * cable["length_mm"] / 1000.0 / cable.get("conductors_per_pole", 1)
            cab = "; dock cable (outline file `dock_cable`): %.0f mm, %d x %s per pole = %.2f mohm each way, %.0f mV / %.2f W at 12 A both ways (%s)" % (
                cable["length_mm"], cable.get("conductors_per_pole", 1), cable.get("gauge", "?"), rc, 2 * rc * 12.0, 2 * rc * 144.0 / 1000.0, cable.get("source", "?"))
        if dvb > bv + 1e-6:
            bad.append("chain '%s': drawn bus copper drops %.0f mV, budget %.0f mV (plan target: length targets of PACKING.md R10.1 at the trace_widths.md widths; V4 buses inherit theirs)" % (name, dvb, bv))
        if dwb > bw + 1e-9:
            bad.append("chain '%s': drawn bus copper loses %.2f W, budget %.2f W (plan target)" % (name, dwb, bw))
        if rv > bv + 1e-6:
            bad.append("chain '%s': its ground returns drop %.0f mV, budget %.0f mV each way (plan target)" % (name, rv, bv))
        erows.append("%s: buses %.0f mV / %.2f W against the PLAN TARGET %.0f mV / %.2f W%s; returns %.0f mV; copper inside modules %.2f mohm = %.0f mV (%.2f mohm of it at ASSUMED widths); ALL copper %.0f mV / %.2f W%s%s" % (
            name, dvb, dwb, bv, bw, (" (V4 roles: %s)" % "; ".join(btxt)) if btxt else "", rv, sum(s["mohm"] for s in mod), sum(s["mohm"] * s["amps"] for s in mod), assumed, dv, dw, extra, cab))
        for s in segs:
            erows.append("      %-4s %-12s %-10s %5.1f mm  %-58s %5.2f mohm%s at %4.1f A" % (s["kind"], s["id"], s["net"], s["mm"], s["how"][:58], s["mohm"], (", return %.2f" % s["back"]) if s["kind"] == "bus" else "", s["amps"]))
        if bx > c5.DOUBLE_BACK or by > c5.DOUBLE_BACK:
            warn.append("chain '%s' runs back %.0f mm along Xb and %.0f mm along Yb (figure %.0f on each): path %.0f mm for %.0f mm straight; all its copper drops %.0f mV and loses %.2f W at the bus currents (returns %.0f mV)" % (
                name, bx, by, c5.DOUBLE_BACK, c5.plen(pts), c5.dist(pts[0], pts[-1]), dv, dw, rv))
    # ---- required buses with a plan target that no V4 chain passes (the fallback path on VBAT_SYS): their own target, directly
    for k0 in OFF_CHAIN:
        cs = [c for c in X.cor if c5.cnet(c) != "GND" and (c["id"] == k0 or c["id"].startswith(k0 + "_"))]
        pb = c6.plan_budget(k0, no_boost)
        if cs and pb and not any(c["id"] in done_bus for c in cs):
            r = sum(c6.cres(c) for c in cs)
            erows.append("%s (on no V4 chain: fallback level B path, JP104 not fitted): %.2f mohm drawn, plan target %.2f mohm" % (k0, r, pb[0]))
            if r > pb[0] + 1e-9:
                bad.append("bus %s is %.2f mohm (%s), its own plan target is %.2f mohm (%.0f mm at the trace_widths.md width; plan target, PACKING.md R10.1; on no V4 chain, tested directly)" % (k0, r, "+".join(c["id"] for c in cs), pb[0], c5.FLOW_LEN[k0]))
    lines = ["power chains V4 (%s; derived from the pad nets through FITTED parts, four packs, both axes):" % VERSION] + ["  " + r for r in rows]
    lines += ["power chains V4, electrical (budgets from the calcs where one exists, else PLAN TARGET per bus and per chain; V4 buses: inherited targets, pack_checks7.py; copper inside modules counted):"] + ["  " + r for r in erows]
    lines += ["WARNING flow (geometric doubling-back, mega prompt 19.1; a warning by DECISIONS D-023 until Adi rules): %s" % w_ for w_ in warn] or ["flow, geometric doubling-back: no chain over %.0f mm" % c5.DOUBLE_BACK]
    return ("flow", bad, "%d V4 power chains (PV to each of the four packs; each pack to each load) followed through the FITTED parts, each through its own cell: every bus at its design current and width, inside its own budget, every chain inside its drop and loss budget, out and back; %s; %s. Geometric doubling-back (%.0f mm figure): %d WARNING line(s) below (D-023)" % (
        len([r for r in erows if not r.startswith("      ")]), pi_txt, sl_txt or "no Starlink chain", c5.DOUBLE_BACK, len(warn))), lines


# ---------------------------------------------------------------- pack balance (V4: four sources)
def check_balance(X):
    ispow = c6.power_pred(X)
    bad, rows, R = [], [], {}
    comps = netlist()["comps"]
    PKS = packs()
    by_id = {c["id"]: c for c in X.cor}
    nodes = {pk["node"] for pk in PKS}
    for ref in [pk["hdr"] for pk in PKS] + [BANK_NODE[0]]:
        if ref not in X.byref and (ref in comps or ref == BANK_NODE[0]):
            bad.append("%s is not placed: the netlist has four pack inputs and the bank shunt, the balance of the sources cannot be tested without it" % ref)
    for pk in PKS:
        if pk["hdr"] not in X.byref or BANK_NODE[0] not in X.byref:
            continue
        path = derive(X, pk["hdr"], pk["hnet"], BANK_NODE[0], BANK_NODE[1], ispow)
        if path is None:
            bad.append("%s: no series path from %s to the bank node (%s, %s) through the FITTED parts" % (pk["label"], pk["hdr"], BANK_NODE[0], BANK_NODE[1]))
            continue
        for m in walk_problems(pk, path, "discharge", nodes - {pk["node"]}, to_bank=True):
            bad.append("%s: its path to the bank node %s" % (pk["label"], m))
        refs, pts, segs, notes = trace(X, pk["hdr"], pk["hnet"], BANK_NODE[0], BANK_NODE[1], ispow)
        for n_ in notes:
            bad.append("%s: %s" % (pk["label"], n_))
        for m in v4_bus_problems(pk, [s for s in segs if s["kind"] == "bus"], by_id)[1]:      # a share worked out over copper that is not a bus of its current means nothing
            bad.append("%s: %s" % (pk["label"], m))
        out_, back_ = sum(s["mohm"] for s in segs), sum(s["back"] for s in segs)
        R[pk["key"]] = (out_, back_)
        rows.append("  %s: %s > %s > %s bank pad: %.2f mohm out (%s), %.2f mohm back = %.2f mohm round trip" % (
            pk["label"], pk["hdr"], " > ".join(refs), BANK_NODE[0], out_, " + ".join("%s %.2f" % (s["id"], s["mohm"]) for s in segs), back_, out_ + back_))
    ok2 = ok4 = ""
    if "A1" in R and "A2" in R:      # the two-A-pack test of pack_checks6.check_balance, model and limit unchanged (the docks unplugged)
        r1, r2 = sum(R["A1"]), sum(R["A2"])
        lo, hi = c6.PACK_PATH
        near, far = min(r1, r2), max(r1, r2)
        share = (hi + far) / (hi + far + lo + near)
        share_eq = (lo + far) / (2 * lo + far + near)
        rows.append("  two A packs alone: worst share of one A pack with the drawn copper %.1f %% (paths %.1f / %.1f mohm of two_pack_a.md line 40, no contact spread, zero-ohm packs; it is 57 %% without board copper); with equal paths %.1f %%; limit %.0f %% (two_pack_a.md line 182). Difference between the packs' copper: %.2f mohm" % (
            100 * share, lo, hi, 100 * share_eq, 100 * c6.SHARE_MAX, far - near))
        if share > c6.SHARE_MAX + 1e-9:
            bad.append("worst A-pack share with the drawn copper is %.1f %% (A%d has %.2f mohm less copper than the other), limit %.0f %% (two_pack_a.md line 182)" % (100 * share, 1 if r1 < r2 else 2, far - near, 100 * c6.SHARE_MAX))
        ok2 = "two A packs alone: A1 %.2f mohm, A2 %.2f mohm round trip, worst share %.1f %% (limit %.0f %%, two_pack_a.md line 182; pack paths of its line 40)" % (r1, r2, 100 * share, 100 * c6.SHARE_MAX)
    if len(R) == len(PKS):           # ADDED: all four sources on the bank, mixed_bank.md section 1 model: own path at the low corner, every other at the high corner
        corner = {pk["key"]: (PATH_A if pk["kind"] == "A" else PATH_W) for pk in PKS}
        cu = {k: sum(v) for k, v in R.items()}
        worst = []
        for pk in PKS:
            k = pk["key"]
            g = 1.0 / (corner[k][0] + cu[k])
            g0 = 1.0 / corner[k][0]
            rest = sum(1.0 / (corner[j][1] + cu[j]) for j in cu if j != k)
            rest0 = sum(1.0 / corner[j][1] for j in cu if j != k)
            sh, sh0 = g / (g + rest), g0 / (g0 + rest0)
            worst.append((sh, k))
            rows.append("  four sources, worst case for %s: %.1f %% of the bank current with the drawn copper (%.2f mohm round trip of its own), %.1f %% without board copper (mixed_bank.md section 1, row 'A1 + A2 + two wings', zero-ohm packs: %.0f %%); limit %.0f %%" % (
                pk["label"], 100 * sh, cu[k], 100 * sh0, 100 * (SHARE4_PAPER[0] if pk["kind"] == "A" else SHARE4_PAPER[1]), 100 * SHARE4_MAX))
            if sh > SHARE4_MAX + 1e-9:
                bad.append("four sources: worst share of %s with the drawn copper is %.1f %% (%.1f %% without board copper), limit %.0f %% (7 A pack limit at 10.9 A: two_pack_a.md line 182; model of mixed_bank.md section 1, path corners of its tables)" % (pk["label"], 100 * sh, 100 * sh0, 100 * SHARE4_MAX))
        rows.append("  path corners used: A %.1f / %.1f mohm, wing %.1f / %.1f mohm (mixed_bank.md path tables, written BEFORE V4: the Dd pair of each cell is not in them; an equal resistance added to every path only lowers the worst share. V4 path table: OWED by the calc owner)" % (PATH_A + PATH_W))
        ok4 = "four sources (mixed_bank.md section 1 model): worst share %.1f %% (%s), limit %.0f %%" % (100 * max(worst)[0], max(worst)[1], 100 * SHARE4_MAX)
    return ("balance", bad, "copper from each of the four pack headers to the bank node and back, each through its own discharge diodes; %s; %s" % (ok2, ok4)), \
        ["pack balance V4 (two_pack_a.md section 2 model for the two A packs, mixed_bank.md section 1 model for four sources, with the drawn copper):"] + rows


# ---------------------------------------------------------------- isolation (ADDED)
def check_isolation(X):
    """D-026 item 2 / D-028 item 1 on the floorplan: the pack table agrees with the netlist; every cell is on the board; each pack reaches the bank and is
    reached by the charger only through its own diode FETs; no copper of the layout joins two of the nets the cells keep apart."""
    bad, rows = [], []
    NL, NP = netlist(), netlist_packs()
    PKS = packs()
    nodes = {pk["node"] for pk in PKS}
    # ---- the table against the netlist at HEAD (so that a renamed net fails here by name, not silently in `flow`)
    if set(NP) != nodes:
        bad.append("pack table of pack_checks7.py and the netlist disagree: the netlist has the pack nodes %s (FET source on the node, drain on %s; FET drain on the node, source on %s), the table has %s" % (
            ", ".join(sorted(NP)) or "none", BANK_NET, CHG_NET, ", ".join(sorted(nodes))))
    for pk in PKS:
        if not any(n == pk["hnet"] for (r, pn), n in NL["pin"].items() if r == pk["hdr"]):
            bad.append("pack table: header %s has no pin on net %s in the netlist (%s): the chain table is stale" % (pk["hdr"], pk["hnet"], pk["label"]))
        if len(pk["dd"]) < 1 or len(pk["dc"]) != 1:
            bad.append("pack table: node %s of %s has %d discharge FET(s) and %d charge FET(s) in the netlist (one or two, and exactly one, expected)" % (pk["node"], pk["label"], len(pk["dd"]), len(pk["dc"])))
    for ref, net in (PV_SRC, BANK_NODE):
        if not any(n == net for (r, pn), n in NL["pin"].items() if r == ref):
            bad.append("table: %s has no pin on net %s in the netlist" % (ref, net))
    if not any(r == CHG_LINK and n == CHG_NET for (r, pn), n in NL["pin"].items()) or CHG_LINK in NL["dnp"]:
        bad.append("table: the charger link %s is not a FITTED part on %s in the netlist" % (CHG_LINK, CHG_NET))
    # ---- every cell on the board, fitted
    dn = not_fitted(X)
    for pk in PKS:
        for r in pk["dd"] + pk["dc"]:
            if r not in X.byref:
                bad.append("%s: its diode FET %s is not placed" % (pk["label"], r))
            elif r in dn:
                bad.append("%s: its diode FET %s is marked not fitted in its module file" % (pk["label"], r))
    # ---- each pack through its own cell (the walk of `flow` and `balance`, stated per pack)
    ispow = c6.power_pred(X)
    for pk in PKS:
        if pk["hdr"] not in X.byref:
            continue
        for kind, (sref, snet, dref, dnet) in (("charge", (PV_SRC[0], PV_SRC[1], pk["hdr"], pk["hnet"])), ("discharge", (pk["hdr"], pk["hnet"], BANK_NODE[0], BANK_NODE[1]))):
            if sref not in X.byref or dref not in X.byref:
                bad.append("%s: %s walk not possible, %s is not placed" % (pk["label"], kind, sref if sref not in X.byref else dref))
                continue
            path = derive(X, sref, snet, dref, dnet, ispow)
            if path is None:
                bad.append("%s: no %s path through the FITTED parts (%s %s to %s %s): the pack is not connected through its cell" % (pk["label"], kind, sref, snet, dref, dnet))
                continue
            probs = walk_problems(pk, path, kind, nodes - {pk["node"]}, to_bank=True)
            for m in probs:
                bad.append("%s: its %s path %s %s" % (pk["label"], kind, " > ".join(q["ref"] for p, q, a, b in path), m))
            rows.append("  %s, %s: %s%s" % (pk["label"], kind, " > ".join([sref] + [q["ref"] for p, q, a, b in path] + [dref]), "" if not probs else "   <-- FAIL"))
    # ---- copper: nothing in the layout joins two of the nets the cells keep apart
    S = nodes | {BANK_NET, CHG_NET, SYS_NET}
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
    return ("isolation", bad, "pack table = netlist (%d packs: %s); every diode FET placed and fitted; each pack charged only through its own charge diode and discharged only through its own discharge diodes (walk over fitted parts); no copper joins two of %s" % (
        len(PKS), ", ".join("%s on %s, Dd %s, Dc %s" % (pk["key"], pk["node"], "/".join(pk["dd"]), "/".join(pk["dc"])) for pk in PKS), ", ".join(sorted(S)))), \
        ["pack isolation walks (fitted parts only; the netlist-level walk between packs is scripts/intent_rules.py rule R23, not repeated here):"] + rows


# ---------------------------------------------------------------- underside (ADDED)
_UT = {}


def under_table():
    if not _UT:
        _UT.update(json.load(open(UNDER_TABLE)))
    return _UT


def fill_regions(X, extra=()):
    """Regions (cells) of GND_ISLAND mm2 or more of the bottom ground fill on the 1 mm grid of floorplan_pack.py's `returns` check, with the same obstacles
    (bottom buses, bottom lane copies, foreign through-hole pads, screw posts) plus `extra` rectangles."""
    O = X.O
    gx0, gy0 = int(math.floor(O.bbox[0])), int(math.floor(O.bbox[1]))
    nx, ny = int(math.ceil(O.bbox[2])) - gx0, int(math.ceil(O.bbox[3])) - gy0
    obst = [c5.rr(k) for c in X.cor if c5.clayer(c) == "bottom" and c5.cnet(c) != "GND" for k in c["rects"]]
    obst += [z["r"] for z in c6.lanes_of(X) if z["layer"] == "bottom" and z["net"] != "GND"]
    obst += [(d["r"][0] - 0.3, d["r"][1] - 0.3, d["r"][2] + 0.3, d["r"][3] + 0.3) for p, q, d in X.pads if d["th"] and d["net"] != "GND"]
    obst += [(s["xb"] - fp.SCREW_POST / 2, s["yb"] - fp.SCREW_POST / 2, s["xb"] + fp.SCREW_POST / 2, s["yb"] + fp.SCREW_POST / 2) for s in X.screws]
    obst += list(extra)
    blocked = [[False] * nx for _ in range(ny)]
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
    big = []
    for iy in range(ny):
        for ix in range(nx):
            if blocked[iy][ix] or seen[iy][ix]:
                continue
            stack, n, sx_, sy_ = [(ix, iy)], 0, 0, 0
            seen[iy][ix] = True
            while stack:
                x, y = stack.pop()
                n += 1
                sx_ += x
                sy_ += y
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x2, y2 = x + dx, y + dy
                    if 0 <= x2 < nx and 0 <= y2 < ny and not blocked[y2][x2] and not seen[y2][x2]:
                        seen[y2][x2] = True
                        stack.append((x2, y2))
            if n >= fp.GND_ISLAND:
                big.append((n, gx0 + sx_ / n + 0.5, gy0 + sy_ / n + 0.5))
    return sorted(big, reverse=True)


def check_underside(X):
    T = under_table()
    bad = []
    applies = X.O.name in T["applies_to_outlines"]
    under = [p for p in X.P.values() if p.side == "bottom"]
    for p in X.P.values():      # the checker places whole modules on one side: a module file that marks single parts for the other side would be judged as if they were not
        odd = [m["ref"] for m in p.mod["parts"] if m.get("side", "top") != "top"]
        if odd:
            bad.append("%s: its module file marks %s as side != top; the checker places whole modules on one side (layout `side`), so these parts would be judged on the wrong side: split the module" % (p.id, " ".join(odd[:8])))
    if under and not applies:
        return ("underside", bad, "outline %s is not named in %s: the underside parts (%s) are judged by the older `under`, `posts` and `under parts` rules only" % (X.O.name, os.path.relpath(UNDER_TABLE, ROOT), ", ".join(p.id for p in under))), []
    parts = [(p, q) for p in under for q in p.parts]
    hmax, pclr, margin = float(T["max_part_h_mm"]), float(T["post_centre_clear_mm"]), float(T["low_zone_margin_mm"])
    y0, y1 = T["lower_edge_strip_yb"]
    leg_y, passive = float(T["legs_below_yb"]), re.compile(T["legs_passive_ref"])
    for p, q in parts:
        r = q["r"]
        h = max(float(q.get("h") or 0.0), fp.eff_h(q)) if q.get("h") is not None else None
        if h is None:
            bad.append("%s (%s, underside): its module gives no height" % (q["ref"], p.id))
        elif h > hmax + 1e-9:
            bad.append("%s (%s, underside) is %.2f mm tall in its module file, limit %.1f mm (CAD_SYNC exchange 75)" % (q["ref"], p.id, h, hmax))
        for s in X.screws:
            d = c5.pt_rect(s["xb"], s["yb"], r)
            if d < pclr - 1e-6:
                bad.append("%s (%s, underside) is %.2f mm from the centre of post %s (%.1f, %.1f), limit %.1f mm (CAD_SYNC exchange 75)" % (q["ref"], p.id, d, s["id"], s["xb"], s["yb"], pclr))
        for z in T["low_zones"]:
            g = c5.gap(r, tuple(z["rect"]))
            if g < margin - 1e-6:
                bad.append("%s (%s, underside) is %.2f mm from the 2.1 mm zone '%s' (Xb %.1f..%.1f, Yb %.1f..%.1f), %.1f mm margin needed (CAD_SYNC exchange 75)" % ((q["ref"], p.id, g, z["id"]) + (z["rect"][0], z["rect"][2], z["rect"][1], z["rect"][3]) + (margin,)))
        if r[1] < y1 - 1e-6 and r[3] > y0 + 1e-6:
            bad.append("%s (%s, underside) stands in Yb %.0f..%.0f along the lower edge (its courtyard Yb %.2f..%.2f): nothing may be there (CAD_SYNC exchange 75)" % (q["ref"], p.id, y0, y1, r[1], r[3]))
        if r[1] < leg_y - 1e-6 and not passive.match(q["ref"]):
            bad.append("%s (%s, underside, %s) is on a leg (courtyard down to Yb %.2f): leg undersides take passives only (CAD_SYNC exchange 75)" % (q["ref"], p.id, q["kind"], r[1]))
        own = {d["net"] for d in q["pads"]}
        for c in X.cor:
            if c5.clayer(c) != "bottom":
                continue
            N = c5.cnet(c)
            if not any(c5.ov(c5.rr(k), r, 1e-4) for k in c["rects"]):
                continue
            if N == "GND":
                if c.get("returns_for"):
                    bad.append("%s (%s, underside) sits on the bottom ground-return strip %s (return of %s): it cuts the return" % (q["ref"], p.id, c["id"], ", ".join(c["returns_for"])))
            elif N not in own:
                bad.append("%s (%s, underside) sits on the bottom-layer %s %s (%s, %.1f A)" % (q["ref"], p.id, "bus" if c.get("amps", 0) >= c5.BUS_AMPS else "lane", c["id"], N, c.get("amps", 0)))
        for z in c6.lanes_of(X):
            if z["layer"] == "bottom" and z["net"] not in own and c5.ov(z["r"], r, 1e-4):
                bad.append("%s (%s, underside) sits on the bottom copy of the power lane '%s' (%s) of %s" % (q["ref"], p.id, z["name"], z["net"], z["module"]))
    n0 = n1 = None
    if parts:
        n0, n1 = fill_regions(X), fill_regions(X, [q["r"] for p, q in parts])
        if len(n1) > max(len(n0), 1):
            bad.append("the underside parts cut the bottom ground fill into %d regions of %.0f mm2 or more (%d without them; courtyards taken as cut-outs, 1 mm grid of the `returns` check): %s" % (
                len(n1), fp.GND_ISLAND, len(n0), "; ".join("%d mm2 round (%.0f, %.0f)" % r_ for r_ in n1[:5])))
    lines = ["underside table %s (%s): parts up to %.1f mm, %.1f mm from a post centre, %.1f mm from the zones %s, none in Yb %.0f..%.0f, legs (Yb < %.0f) passives only" % (
        os.path.relpath(UNDER_TABLE, ROOT), T["source"].split(",")[1].strip() if "," in T["source"] else T["source"], hmax, pclr, margin,
        " / ".join("Xb %.1f..%.1f Yb %.1f..%.1f" % (z["rect"][0], z["rect"][2], z["rect"][1], z["rect"][3]) for z in T["low_zones"]), y0, y1, leg_y)]
    if applies:
        lines.append("  `under` on outline %s: the Yb 43.9 flat-step rule of envelope v3 is not applied (table entry `replaces`); every other `under` rule is" % X.O.name)
    return ("underside", bad, ("%d underside parts in %s: each %.1f mm or lower, %.1f mm or more from every post centre, %.1f mm clear of the two 2.1 mm zones, outside Yb %.0f..%.0f, passives only on the legs, on no bottom bus, lane or ground-return strip; bottom ground fill in %d piece(s) with their courtyards cut out (%d without)" % (
        len(parts), ", ".join(p.id for p in under), hmax, pclr, margin, y0, y1, len(n1 or []), len(n0 or []))) if parts else
        "nothing under the board (limits of %s read: %.1f mm tall, %.1f mm from a post centre, %.1f mm from two zones, Yb %.0f..%.0f free, legs passives only)" % (os.path.relpath(UNDER_TABLE, ROOT), hmax, pclr, margin, y0, y1)), lines


# ---------------------------------------------------------------- installation over the older files (they are not edited)
_INSTALLED = {}


def install():
    """Put the V4 checks in the place of / beside the older ones. Idempotent."""
    if _INSTALLED:
        return
    _INSTALLED.update(flow=c6.check_flow, balance=c6.check_balance, run=c6.run, check=fp.check)
    c6.check_flow = check_flow          # pack_checks5.run calls c6.check_flow
    c6.check_balance = check_balance    # pack_checks6.run calls check_balance
    old_run, old_check = c6.run, fp.check

    def run(L, P, W, H, O=None, X=None):
        res, lines = old_run(L, P, W, H, O, X)
        X = X or c5.LAST_CTX
        for fn in (check_isolation, check_underside):
            r, ln = fn(X)
            res.append(r)
            lines += ln
        return res, lines

    def check(path, mods, show_ports=False):
        L = json.load(open(path))
        O = fp.outline.load(L)
        keep = fp.UNDER_YB_MAX
        if O.name in under_table()["applies_to_outlines"]:
            fp.UNDER_YB_MAX = 1e9       # the one older rule not applied there: table entry `replaces`
        try:
            print("checker %s: scripts/floorplan_pack_v7.py = floorplan_pack.py + pack_checks5.py + pack_checks6.py (unchanged files) with scripts/pack_checks7.py installed" % VERSION)
            return old_check(path, mods, show_ports)
        finally:
            fp.UNDER_YB_MAX = keep
    c6.run = run
    fp.check = check


def tables():
    """The V4 tables as text (for PACKING.md / overnight/STATE.md)."""
    out = ["checker %s" % VERSION, "packs (table PACKS, with the diode FETs the netlist at HEAD gives):"]
    for pk in packs():
        out.append("  %-12s header %s on %s, pack node %s (%.1f A), Dd %s, Dc %s" % (pk["label"], pk["hdr"], pk["hnet"], pk["node"], net_amps(pk["node"]), " / ".join(pk["dd"]) or "NONE", " / ".join(pk["dc"]) or "NONE"))
    out.append("chains:")
    for name, sref, snet, dref, dnet, key, kind in chains():
        out.append("  %-28s %s (%s) -> %s (%s)   %s" % (name, sref, snet, dref, dnet, kind))
    out.append("design currents and widths of the V4 buses (netlist `i`, trace_widths.md outer 1 oz):")
    out.append("  %-10s %4.1f A  %.1f mm" % (CHG_NET, net_amps(CHG_NET), tw(net_amps(CHG_NET))))
    for pk in packs():
        out.append("  %-10s %4.1f A  %.1f mm   (pack node bus and the BAT_BANK branch of %s)" % (pk["node"], net_amps(pk["node"]), tw(net_amps(pk["node"])), pk["label"]))
    out.append("budgets (length target at that width, 1 oz outer, 20 C):")
    for pk in packs():
        for role in ("chg", "node"):
            rb, a, ln, w = role_budget(pk, role)
            out.append("  %-12s %-34s %4.0f mm at %.1f mm, %4.1f A: %.2f mohm = %.0f mV, %.2f W" % (pk["label"], "charger rail to its charge diode" if role == "chg" else "pack node bus + bank branch", ln, w, a, rb, rb * a, rb * a * a / 1000.0))
    out.append("unchanged per-bus plan targets (pack_checks5.FLOW_LEN with floorplan_pack.REQUIRED / FLOW_NEED), no boost:")
    for k in ("PV_CONN_P", "PV_POS", "VBAT_SYS", "BATA", "BATA2", "PORT1", "PORT2", "VLOAD_SL", "SL_VIN", "VLOAD_PI"):
        pb = c6.plan_budget(k, True)
        out.append("  %-12s %4.0f mm, %4.1f A: %.2f mohm" % (k, c5.FLOW_LEN[k], pb[1], pb[0]))
    out.append("  +5V_PI       %.1f mohm each way (pi_rail.md line 45); Starlink bank node to header and back %.1f mohm (starlink_direct.md line 217)" % (c5.PI_RAIL_MOHM, c6.SL_ROUND_TRIP[1]))
    out.append("balance: two A packs %.1f / %.1f mohm, limit %.0f %% (two_pack_a.md); four sources A %.1f / %.1f, wing %.1f / %.1f mohm, limit %.0f %% (mixed_bank.md section 1)" % (c6.PACK_PATH + (100 * c6.SHARE_MAX,) + PATH_A + PATH_W + (100 * SHARE4_MAX,)))
    T = under_table()
    out.append("underside (%s): %s" % (os.path.relpath(UNDER_TABLE, ROOT), json.dumps({k: v for k, v in T.items() if k in ("applies_to_outlines", "max_part_h_mm", "post_centre_clear_mm", "low_zone_margin_mm", "lower_edge_strip_yb", "legs_below_yb", "legs_passive_ref")})))
    for z in T["low_zones"]:
        out.append("  zone %-28s Xb %.1f..%.1f, Yb %.1f..%.1f" % ((z["id"],) + (z["rect"][0], z["rect"][2], z["rect"][1], z["rect"][3])))
    return out
