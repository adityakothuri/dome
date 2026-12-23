#!/usr/bin/env python3
"""Floorplan checker V10 (4 Dec 2026, round 29): V9 (scripts/pack_checks9.py, installed UNCHANGED, which installs V8 and the older files unchanged) with
the corrections and additions asked by the placement audit state/CRITIC/2026-12-04_overnight_5_placement.md (H1, C1, M1, M3, M4, M6). No limit,
budget, figure or threshold of V9 is relaxed. Each item is listed under "Rule changes for Adi to review (4 Dec, round 29: floorplan checker V10)" in
overnight/STATE.md. V9 and every older checker file stay untouched and reproduce their results.

  .venv/bin/python scripts/floorplan_pack_v10.py state/placement/layout_V17_D88.json > out/V17_D88_check.txt

ADDED checks (new rows of the report; each one FAILS the layout):
  coverage   every component of the netlist (state/intent/*.yaml, fitted and not fitted) is placed exactly once in a module the layout places (an
             instance's references = the module's + ref_offset), or is named in the layout's `off_board` {ref: reason} list; every placed reference is
             in the netlist. (H1: V9 only checked that each module FILE was placed once; six netlist parts were on no board.)
  parts      no two part courtyards on the same side overlap anywhere on the board, inside a module or across modules (board frame, the checker's own
             transform). (H1: seeds S7 / S8, a capacitor moved onto a FET / a controller inside one module, were missed by every V9 check.)
  enclosure  every pedestal names its part (`ref`) and lies over that part's body (the body wholly inside the pedestal rectangle); every lid step's
             2.0 mm step lies over the bodies of the FETs it names; the layout's `enclosure` block repeats the screws, rests, pedestals and lid
             steps of the layout exactly. (M3: the enclosure's own reader put the L1001 pedestal 7.7 mm off its inductor.)
MODEL CORRECTIONS (the checker describes the board as designed, netlist D-044 .. D-060):
  1. Series charge shunts (C1 / H1, D-044). A pack's charge element is read from the netlist as V9 does, but its FET chain may start behind a
     two-terminal series part: a fitted R with one pin on CHG_BUS and the other on a net that carries the element's first FET channel and no other
     FET channel (the shunts R317 / R337 / R423 / R453). The shunt becomes PART of the element: every charge walk must pass it as well as all the
     FETs (stricter); its net joins the set of nets that layout copper may not join (stricter); the shunt must be placed and fitted (new
     isolation line). Behaviour: the shunt conducts both ways, the FETs as V9's CTRL table says.
  2. Charger link (D-046). JP101 now joins the charger output CHG_BAT to CHG_LINK, and CHG_LINK reaches CHG_BUS only through the OV barrier, a
     back-to-back FET pair (Q108 / Q109) driven by one LM74800 (U105). V9's table line "JP101 is a fitted part on CHG_BUS" is replaced by: JP101 is
     fitted, has a pin on the net of the barrier's far end, and the barrier is a two-FET element between that net and CHG_BUS whose gates are all
     driven by ONE controller with a CTRL row. Every charge walk must pass JP101 AND both barrier FETs (stricter); CHG_LINK and the barrier's
     middle net join the set of nets that copper may not join (stricter). The barrier pair is no longer mistaken for a pack (V9 would have read
     CHG_LINK as a fifth pack node and failed every layout).
  3. Via fields at the project via (M6): 0.3 mm drill, 0.85 mm pad, 1.3 mm pitch, 0.9596 A per via (state/calcs/layer_count.md V6g rules 2 and 3;
     V9 kept V8's 0.6 mm pad, 1.0 mm pitch, 1.0 A). Every field needs ~1.7x the area it did (stricter).
  4. PV-net clearance 1.0 mm (M4, D-054, NEW_PARTS_D046.md "Layout rules added"): pack_checks6.PV_CLR and floorplan_pack.PV_CLR 0.5 -> 1.0 mm
     (IPC-9592 0.1 + 0.01 V at 87.1 / 92.3 V as quoted by the critic; stricter).
"""
import io
import json
import math
import os
import re
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402
import pack_checks6 as c6  # noqa: E402
import pack_checks7 as c7  # noqa: E402
import pack_checks9 as c9  # noqa: E402

VERSION = "V10 (4 Dec 2026, round 29: V9 + coverage, part overlap, enclosure contacts, series charge shunts, OV barrier link, project via, PV 1.0 mm)"
VIA_DRILL, VIA_PAD, VIA_PITCH = 0.3, 0.85, 1.3      # layer_count.md V6g rule 2 (pitch >= 1.3 mm) and rule 3 (0.3 / 0.85 mm at 2 oz)
PV_CLR = 1.0                                        # D-054 / NEW_PARTS_D046.md "PV clearance (critic overnight_5 M4)"
BARRIER_CTRL = "LM74800QDRRRQ1"                     # U105 (B01_charger.yaml, D-046); behaviour row in pack_checks9.CTRL


def via_model():
    """The project via (layer_count.md V6g rules 2, 3) in the shared constants that the checker AND the generator size fields with."""
    c5.VIA_A = c9.via_amps()
    c5.VIA_DRILL, c5.VIA_PAD, c5.VIA_PITCH = VIA_DRILL, VIA_PAD, VIA_PITCH


# ---------------------------------------------------------------- 1. series shunts and 2. the OV barrier
def two_pin_parts():
    """{ref: (net a, net b)} of every FITTED two-pin R part (the netlist with the seed edits applied)."""
    N = c9.nl()
    out = {}
    for (r, pn), n in N["pin"].items():
        if re.match(r"R\d", r) and r not in N["dnp"]:
            out.setdefault(r, {})[pn] = n
    return {r: tuple(v[k] for k in sorted(v)) for r, v in out.items() if len(v) == 2}


def shunt_entries():
    """{net X: shunt ref}: a fitted two-pin R with one pin on CHG_BUS and the other on X, where X carries exactly one FET channel."""
    F = c9.fets()
    chan = {}
    for r, t in F.items():
        for n in (t["S"], t["D"]):
            chan.setdefault(n, set()).add(r)
    out = {}
    for r, (a, b) in two_pin_parts().items():
        if c7.CHG_NET not in (a, b) or a == b:
            continue
        x = b if a == c7.CHG_NET else a
        if x in (c7.BANK_NET, c7.SYS_NET) or len(chan.get(x, ())) != 1:
            continue
        out.setdefault(x, []).append(r)
    return {x: rs for x, rs in out.items() if len(rs) == 1}


def chains():
    """Every FET chain that starts at CHG_BUS (directly, or behind a series shunt): [(entry net, shunt or None, (fets), mid net or None, far node)].
    One FET with S on the entry and D on the far node, or two FETs through a middle net that no third FET channel touches (common drain or source)."""
    F = c9.fets()
    BANK, CHG, SYS = c7.BANK_NET, c7.CHG_NET, c7.SYS_NET
    chan = {}
    for r, t in F.items():
        for n in (t["S"], t["D"]):
            chan.setdefault(n, set()).add(r)
    entries = {CHG: None}
    entries.update({x: rs[0] for x, rs in shunt_entries().items()})
    out = []
    for r, t in F.items():
        for ent, sh in entries.items():
            ends = [x for x in ("S", "D") if t[x] == ent]
            if len(ends) != 1:
                continue
            far = t["D" if ends[0] == "S" else "S"]
            if far in (BANK, SYS, CHG) or far in entries:
                continue
            others = chan.get(far, set()) - {r}
            pair = None
            if len(others) == 1:
                q = next(iter(others))
                tq = F[q]
                node = tq["S"] if tq["D"] == far else tq["D"]
                common = (t["D"] == far and tq["D"] == far) or (t["S"] == far and tq["S"] == far)
                if common and node not in (BANK, SYS, CHG) and node != far and node not in entries:
                    pair = (r, q, far, node)
            if pair:
                out.append((ent, sh, (pair[0], pair[1]), pair[2], pair[3]))
            elif ends[0] == "S":      # one FET: S on the entry, D on the node (as V9; the node's discharge FETs share it)
                out.append((ent, sh, (r,), None, far))
    return out


def netlist_packs10():
    """V9's pack table with the shunt in the element: {node: dict(dd, elems=[(shunt?, fets...)], mids=[nets], fets=[(fets)], shunts=[refs])}. A chain
    whose far node has no discharge FET is not a pack (it is the charger-side barrier, read by barrier())."""
    F = c9.fets()
    BANK, CHG, SYS = c7.BANK_NET, c7.CHG_NET, c7.SYS_NET
    out = {}
    for r, t in F.items():
        if t["D"] == BANK and t["S"] not in (CHG, SYS):
            out.setdefault(t["S"], dict(dd=[], elems=[], mids=[], fets=[], shunts=[]))["dd"].append(r)
    for ent, sh, fs, mid, node in chains():
        if node not in out:
            continue
        v = out[node]
        v["elems"].append(((sh,) if sh else ()) + tuple(fs))
        v["fets"].append(tuple(fs))
        if sh:
            v["shunts"].append(sh)
            v["mids"].append(ent)
        if mid:
            v["mids"].append(mid)
    return out


def packs10():
    NP = netlist_packs10()
    out = []
    for k, lb, h, hn, nd, kd in c7.PACKS:
        v = NP.get(nd, dict(dd=[], elems=[], mids=[], fets=[], shunts=[]))
        out.append(dict(key=k, label=lb, hdr=h, hnet=hn, node=nd, kind=kd, dd=sorted(v["dd"]), elems=list(v["elems"]), mids=list(v["mids"]),
                        fets=list(v["fets"]), shunts=list(v["shunts"]), dc=sorted({r for e in v["fets"] for r in e})))
    return out


def barrier():
    """The charger-side element between the link JP101 and CHG_BUS (D-046): dict(link_net, fets, mid, ctrl, part, problems)."""
    N, F, P = c9.nl(), c9.fets(), c9.parts_of()
    out = dict(link_net=None, fets=(), mid=None, ctrl=None, part=None, problems=[])
    lp = {n for (r, pn), n in N["pin"].items() if r == c7.CHG_LINK}
    if c7.CHG_LINK in N["dnp"] or not lp:
        out["problems"].append("the charger link %s is not a FITTED part in the netlist" % c7.CHG_LINK)
        return out
    cand = [c for c in chains() if c[0] == c7.CHG_NET and c[1] is None and c[4] in lp and len(c[2]) == 2]
    if len(cand) != 1:
        out["problems"].append("the link %s (nets %s) reaches %s through %d two-FET barrier element(s) in the netlist: exactly one wanted (D-046)" % (
            c7.CHG_LINK, ", ".join(sorted(lp)), c7.CHG_NET, len(cand)))
        direct = c7.CHG_NET in lp
        if direct:
            out["problems"].append("the link %s has a pin on %s itself: the barrier is bypassed" % (c7.CHG_LINK, c7.CHG_NET))
        return out
    ent, sh, fs, mid, node = cand[0]
    out.update(link_net=node, fets=fs, mid=mid)
    gates = {F[r]["G"] for r in fs}
    ctrls = sorted({r for (r, pn), n in N["pin"].items() if r.startswith("U") and n in gates and r not in N["dnp"]})
    if len(ctrls) != 1:
        out["problems"].append("the barrier FETs %s are driven by %d controller(s) (%s): one wanted" % (" + ".join(fs), len(ctrls), ", ".join(ctrls) or "none"))
        return out
    out.update(ctrl=ctrls[0], part=P.get(ctrls[0], ""))
    row = c9.CTRL.get(out["part"])
    if row is None:
        out["problems"].append("barrier controller %s is %s: no row in pack_checks9.CTRL" % (ctrls[0], out["part"]))
        return out
    upin = {pn: n for (r, pn), n in N["pin"].items() if r == ctrls[0]}
    if not any(F[r]["G"] == upin.get(row["dgate"]) for r in fs):
        out["problems"].append("no barrier FET has its gate on %s pin %s (ideal-diode gate)" % (ctrls[0], row["dgate"]))
    for r in fs:
        if F[r]["G"] not in [upin.get(p) for p in (row["dgate"],) + tuple(row["other"])]:
            out["problems"].append("barrier FET %s's gate is on no gate pin of %s" % (r, ctrls[0]))
    return out


def element_model10(pk, el):
    """pack_checks9.element_model with the element's series shunt conducting both ways (the FETs as V9: EN on, the ideal-diode FET forward only,
    the others both ways; EN off, body diodes only)."""
    fets_ = tuple(r for r in el if re.match(r"Q\d", r))
    shs = [r for r in el if not re.match(r"Q\d", r)]
    m = c9._V9_element_model(pk, fets_)
    if m["problems"] or not shs:
        return m
    F = c9.fets()
    R2 = two_pin_parts()
    N = c9.nl()
    upin = {pn: n for (r, pn), n in N["pin"].items() if r == m["ctrl"]}
    row = c9.CTRL[m["part"]]
    dg = upin.get(row["dgate"])
    diode = [r for r in fets_ if F.get(r, {}).get("G") == dg]

    def reach(src, dst, both):
        adj = {}
        for r in fets_:
            t = F.get(r)
            if not t:
                continue
            adj.setdefault(t["S"], set()).add(t["D"])
            if r in both:
                adj.setdefault(t["D"], set()).add(t["S"])
        for r in shs:
            a, b = R2[r]
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        st, vis = [src], {src}
        while st:
            n = st.pop()
            for k in adj.get(n, ()):
                if k not in vis:
                    vis.add(k)
                    st.append(k)
        return dst in vis
    node = pk["node"]
    on_both = [r for r in fets_ if r not in diode]
    m.update(off_fwd=reach(c7.CHG_NET, node, ()), off_rev=reach(node, c7.CHG_NET, ()), on_fwd=reach(c7.CHG_NET, node, on_both), on_rev=reach(node, c7.CHG_NET, on_both))
    return m


def walk_problems10(pk, path, kind, others, to_bank=False):
    out = c9._V9_walk(pk, path, kind, others, to_bank)
    if kind == "charge":
        refs = [q["ref"] for p, q, a, b in path]
        B = barrier()
        if B["fets"] and not all(r in refs for r in B["fets"]):
            out.append("does not pass the charger-output barrier %s (D-046): the pack would be charged around it" % " + ".join(B["fets"]))
    return out


def check_isolation10(X):
    """pack_checks9.check_isolation9 run on the V10 pack table, with its JP101 table line replaced by the barrier test, plus: every charge shunt placed
    and fitted; the shunt nets, CHG_LINK and the barrier's middle net in the set of nets copper may not join."""
    name, bad, okm = None, [], ""
    res, rows = c9._V9_iso(X)
    name, bad, okm = res
    bad = [b for b in bad if not b.startswith("table: the charger link %s is not a FITTED part on %s" % (c7.CHG_LINK, c7.CHG_NET))]
    B = barrier()
    for pr in B["problems"]:
        bad.append("charger link (D-046): %s" % pr)
    dn = c7.not_fitted(X)
    PKS = packs10()
    for pk in PKS:
        for r in pk["shunts"]:
            if r not in X.byref:
                bad.append("%s: its charge shunt %s is not placed (D-044)" % (pk["label"], r))
            elif r in dn:
                bad.append("%s: its charge shunt %s is marked not fitted in its module file" % (pk["label"], r))
        if len(pk["shunts"]) != 1:
            bad.append("%s: %d series charge shunt(s) between %s and its charge FET in the netlist: one wanted (D-044)" % (pk["label"], len(pk["shunts"]), c7.CHG_NET))
    for r in B["fets"]:
        if r not in X.byref:
            bad.append("charger link (D-046): barrier FET %s is not placed" % r)
    # copper: the barrier nets may not be joined to CHG_BUS / CHG_BAT / anything of the isolation set by layout copper (stricter)
    S2 = [n for n in (B["link_net"], B["mid"]) if n]
    S = set(S2) | {c7.CHG_NET, c7.BANK_NET, c7.SYS_NET, "CHG_BAT"} | {pk["node"] for pk in PKS} | {m for pk in PKS for m in pk["mids"]}
    for c in X.cor:
        N_, layer = c5.cnet(c), c5.clayer(c)
        if N_ not in S2:
            continue
        for k, r_ in enumerate(c["rects"]):
            r = c5.rr(r_)
            for p, q, d in X.pads:
                if d["net"] in S and d["net"] != N_ and (d["th"] or p.side == layer) and c5.gap(r, d["r"]) < 1e-6:
                    bad.append("%s (%s) is joined to %s: rect %d touches pad %s.%s. The barrier nets meet %s only through the barrier FETs (D-046)" % (c["id"], N_, d["net"], k, q["ref"], d["n"], c7.CHG_NET))
            for c2 in X.cor:
                M_ = c5.cnet(c2)
                if c2 is c or M_ not in S or M_ == N_ or c5.clayer(c2) != layer:
                    continue
                if any(c5.gap(r, c5.rr(k2)) < 1e-6 for k2 in c2["rects"]):
                    bad.append("%s (%s) is joined to %s: rect %d touches the strip %s" % (c["id"], N_, M_, k, c2["id"]))
    rows = rows + ["charger link (V10): %s %s -> barrier %s (%s %s, middle net %s) -> %s%s" % (
        c7.CHG_LINK, B["link_net"], " + ".join(B["fets"]) or "NONE", B["ctrl"], B["part"], B["mid"], c7.CHG_NET, ("; " + "; ".join(B["problems"])) if B["problems"] else "")]
    rows += ["charge shunts (V10): " + ", ".join("%s %s" % (pk["key"], "/".join(pk["shunts"]) or "NONE") for pk in PKS)]
    okm = okm + "; V10: every pack's series charge shunt placed and fitted (%s); the charger link %s reaches %s only through the barrier %s (%s)" % (
        ", ".join("/".join(pk["shunts"]) for pk in PKS), c7.CHG_LINK, c7.CHG_NET, " + ".join(B["fets"]), B["ctrl"])
    return (name, bad, okm), rows


# ---------------------------------------------------------------- added checks
def check_coverage(X):
    N = c9.nl()
    comps = set(N["comps"])
    off = dict(X.L.get("off_board") or {})
    where = {}
    for p in X.P.values():
        for q in p.parts:
            where.setdefault(q["ref"], []).append(p.id)
    bad = []
    miss = sorted(r for r in comps if r not in where and r not in off)
    if miss:
        bad.append("%d netlist component(s) placed in no module and not in the layout's `off_board` list: %s" % (len(miss), " ".join(miss)))
    extra = sorted(r for r in where if r not in comps)
    if extra:
        bad.append("%d placed reference(s) not in the netlist: %s" % (len(extra), ", ".join("%s (%s)" % (r, where[r][0]) for r in extra)))
    dup = sorted(r for r, w in where.items() if len(w) > 1)
    if dup:
        bad.append("placed more than once: %s" % ", ".join("%s (%s)" % (r, " + ".join(where[r])) for r in dup))
    for r, why in off.items():
        if not str(why).strip():
            bad.append("off_board %s gives no reason" % r)
        if r in where:
            bad.append("off_board %s is also placed (%s)" % (r, where[r][0]))
    nfit = len(comps - set(N["dnp"]))
    return ("coverage", bad, "%d netlist components (%d fitted, %d not fitted): every one placed once (%d) or off the board with a reason (%d); no placed reference outside the netlist" % (
        len(comps), nfit, len(comps) - nfit, len([r for r in comps if r in where]), len(off))), []


def check_parts(X):
    bad = []
    items = [(p, q) for p, q in X.parts]
    items.sort(key=lambda t: t[1]["r"][0])
    n = 0
    for i in range(len(items)):
        p, q = items[i]
        a = q["r"]
        for j in range(i + 1, len(items)):
            p2, q2 = items[j]
            b = q2["r"]
            if b[0] >= a[2] - 1e-3:
                break
            if p.side != p2.side:
                continue
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 1e-3 and oy > 1e-3:
                n += 1
                bad.append("%s (%s) and %s (%s) courtyards overlap by %.2f x %.2f mm" % (q["ref"], p.id, q2["ref"], p2.id, ox, oy))
    return ("parts", bad, "%d part courtyards (board frame): no two on the same side overlap, within a module or across modules" % len(items)), []


def check_enclosure(X):
    L = X.L
    bad, rows = [], []
    body = {}
    for p, q in X.parts:
        body[q["ref"]] = q["body"]
    inside = lambda b, r: b[0] >= r[0] - 1e-6 and b[1] >= r[1] - 1e-6 and b[2] <= r[2] + 1e-6 and b[3] <= r[3] + 1e-6
    for pd in L.get("pedestals") or []:
        r = (pd["xb0"], pd["yb0"], pd["xb1"], pd["yb1"])
        ref = pd.get("ref")
        if not ref:
            bad.append("pedestal Xb %.1f..%.1f, Yb %.1f..%.1f names no part (`ref`)" % (r[0], r[2], r[1], r[3]))
            continue
        b = body.get(ref)
        if b is None:
            bad.append("pedestal over %s: %s is not placed" % (ref, ref))
            continue
        if not inside(b, r):
            bad.append("pedestal over %s (Xb %.2f..%.2f, Yb %.2f..%.2f) does not cover the body of %s (Xb %.2f..%.2f, Yb %.2f..%.2f)" % (ref, r[0], r[2], r[1], r[3], ref, b[0], b[2], b[1], b[3]))
        rows.append("  pedestal %-6s Xb %7.2f..%7.2f Yb %7.2f..%7.2f over the body Xb %7.2f..%7.2f Yb %7.2f..%7.2f" % (ref, r[0], r[2], r[1], r[3], b[0], b[2], b[1], b[3]))
    for st in L.get("lid_steps") or []:
        r = tuple(st["inner"][k] for k in ("xb0", "yb0", "xb1", "yb1"))
        for f in st.get("fets", []):
            b = body.get(f)
            if b is None:
                bad.append("lid step '%s': %s is not placed" % (st["name"], f))
            elif not inside(b, r):
                bad.append("lid step '%s': the 2.0 mm step (Xb %.2f..%.2f, Yb %.2f..%.2f) does not cover %s (Xb %.2f..%.2f, Yb %.2f..%.2f)" % (st["name"], r[0], r[2], r[1], r[3], f, b[0], b[2], b[1], b[3]))
        rows.append("  lid step %-40s 2.0 mm step Xb %7.2f..%7.2f Yb %7.2f..%7.2f over %s" % (st["name"], r[0], r[2], r[1], r[3], " + ".join(st.get("fets", []))))
    E = L.get("enclosure")
    if not E:
        bad.append("no `enclosure` block in the layout (screws, rests, pedestals, lid steps in board frame for the enclosure session)")
    else:
        if sorted((s["id"], s["xb"], s["yb"]) for s in E.get("screws", [])) != sorted((s["id"], s["xb"], s["yb"]) for s in L.get("screws", [])):
            bad.append("`enclosure`.screws differs from the layout's screws")
        if sorted((s["id"], s["xb"], s["yb"]) for s in E.get("rests", [])) != sorted((s["id"], s["xb"], s["yb"]) for s in L.get("rests", [])):
            bad.append("`enclosure`.rests differs from the layout's rests")
        if sorted((p.get("ref"), tuple(p["rect"])) for p in E.get("pedestals", [])) != sorted((p.get("ref"), (p["xb0"], p["yb0"], p["xb1"], p["yb1"])) for p in L.get("pedestals", [])):
            bad.append("`enclosure`.pedestals differs from the layout's pedestals")
        if len(E.get("lid_steps", [])) != len(L.get("lid_steps", [])):
            bad.append("`enclosure`.lid_steps differs from the layout's lid steps")
    return ("enclosure", bad, "%d pedestals each over its named part, %d lid steps each over its named FETs; the `enclosure` block repeats screws, rests, pedestals and lid steps" % (
        len(L.get("pedestals") or []), len(L.get("lid_steps") or []))), ["enclosure contacts (board frame):"] + rows


ADDED = (check_coverage, check_parts, check_enclosure)


# ---------------------------------------------------------------- installation over V9 (no older file is edited)
_DONE = {}


def install():
    if _DONE:
        return
    c9.install()
    _DONE.update(iso=c7.check_isolation)
    c9._V9_element_model = c9.element_model
    c9._V9_walk = c9.walk_problems9
    c9._V9_iso = c9.check_isolation9
    c9.netlist_packs9 = netlist_packs10
    c9.packs9 = packs10
    c9.element_model = element_model10
    c7.packs = packs10
    c7.walk_problems = walk_problems10
    c9.walk_problems9 = walk_problems10
    c7.check_isolation = check_isolation10
    via_model()
    fp.PV_CLR = PV_CLR
    c6.PV_CLR = PV_CLR
    v9_check = fp.check

    def check(path, mods, show_ports=False):
        buf = io.StringIO()
        with redirect_stdout(buf):
            ok, row = v9_check(path, mods, show_ports)
        X = c9._ST.get("X") or c5.LAST_CTX
        extra, extra_rows = [], []
        for fn in ADDED:
            (nm, bad, okm), rows = fn(X)
            txt = ("; ".join(bad[:fp.MAXBAD]) + (" (+%d more)" % (len(bad) - fp.MAXBAD) if len(bad) > fp.MAXBAD else "")) if bad else okm
            extra.append(("%-11s %-5s %s" % (nm, "PASS" if not bad else "FAIL", txt), nm, bool(bad)))
            extra_rows += rows
        lines = buf.getvalue().splitlines()
        out = ["checker %s: V9 installed unchanged, then the V10 corrections and added checks (scripts/pack_checks10.py docstring)" % VERSION,
               "via model: %.2f mm drill / %.2f mm pad on a %.1f mm pitch, %.4f A per via (layer_count.md V6g rules 2, 3); PV-net clearance %.1f mm (D-054)" % (
                   c5.VIA_DRILL, c5.VIA_PAD, c5.VIA_PITCH, c5.VIA_A, PV_CLR)]
        fails = list(row.get("fails", []))
        L = json.load(open(path))
        done_extra = False
        for ln in lines:
            if ln.startswith("RESULT "):
                fl = fails + [nm for t, nm, b in extra if b]
                ln = "RESULT %s: %s" % (L.get("option", "?"), "PASS" if not fl else "FAIL (%s)" % ", ".join(fl))
                fails = fl
            if ln.startswith("fill:") and not done_extra:
                out += [t for t, nm, b in extra]
                done_extra = True
            out.append(ln)
        if not done_extra:
            out += [t for t, nm, b in extra]
            fails = fails + [nm for t, nm, b in extra if b]
        out += [""] + extra_rows
        print("\n".join(out))
        okv = not fails
        row = dict(row, ok=okv, fails=fails)
        return okv, row
    fp.check = check


def tables():
    install()
    out = ["checker %s" % VERSION]
    B = barrier()
    out.append("charger link: %s %s -> barrier %s (%s %s, middle %s) -> %s; problems: %s" % (c7.CHG_LINK, B["link_net"], " + ".join(B["fets"]), B["ctrl"], B["part"], B["mid"], c7.CHG_NET, "; ".join(B["problems"]) or "none"))
    out.append("shunt entries: %s" % shunt_entries())
    for pk in packs10():
        out.append("  %-12s node %-6s Dd %-12s element %s  shunts %s  mids %s" % (pk["label"], pk["node"], "/".join(pk["dd"]), " | ".join(" + ".join(e) for e in pk["elems"]) or "NONE", pk["shunts"], pk["mids"]))
        for el in pk["elems"]:
            m = element_model10(pk, el)
            out.append("      %s" % (("; ".join(m["problems"])) if m["problems"] else "%s %s: EN on fwd %s rev %s; EN off fwd %s rev %s; %s" % (
                m["ctrl"], m["part"], m["on_fwd"], m["on_rev"], m["off_fwd"], m["off_rev"], m["why_default"])))
    return out
