#!/usr/bin/env python3
"""Round 13 (30 Nov 2026) checks of a module packing, written after CRITIC 2026-11-30_layout_G1 (C1, H1, H2, M1, M2). Called by scripts/floorplan_pack.py.
Every test here is ADDED to what rounds 2 to 12 test (stricter only). Files only, no KiCad.

  pads      (review H1) every corridor on an outer layer against EVERY pad of another net on that layer, in every box (the layout's `through` list is
            not read any more); PV-voltage copper 0.5 mm from pads and via fields of other nets; every bus end of 1 A or more TOUCHES a pad of its net
            that is not a test pad, or a power lane its module declares
  lanes     (review C1) every power lane a module declares (keep-out "LANE ..."): wide enough for its current by state/calcs/trace_widths.md (one layer,
            or top + bottom copy with both declared and stitched), with no pad, part, via field, strip or screw of another net in it
  flow      (review H2, DECISIONS D-023) chains derived from the pad nets for BOTH packs; copper inside modules counted; budgets from the calcs where a
            calc gives one (Pi: pi_rail.md line 45; Starlink round trip: starlink_direct.md line 217), else the plan's length target, labelled, PER BUS;
            geometric doubling-back stays a WARNING, each line with its length, drop and loss
  balance   (review M1) copper from each battery header to the bank node and back; worst current share against two_pack_a.md line 182
  routes    (review M2) the inter-block routes must be SAVED in the layout (`routes`) and are validated, not produced, at check time; every supply rail
            that joins two or more modules is drawn as corridors of a width for its load
"""
import math
import re

import pack_checks5 as c5

# ---------------------------------------------------------------- limits (source at each)
PV_CLR = 0.5             # mega prompt 5.6 / PACKING.md R10.1: PV-voltage copper "0.5 mm to every other net"
PAD_CLR = c5.SPACE       # 0.15 mm, mega prompt 5.6: copper of another net
POWER_PAD_MIN = 1.5      # mm2, state/placement/modlib.py PORT_PAD_MIN: pad copper that counts as a power pad
TOUCH_AMPS = 1.0         # ends of corridors of this current or more are tested for touching (c5.BUS_AMPS)
SL_ROUND_TRIP = (5.0, 15.0)   # mohm, state/calcs/starlink_direct.md line 217: "Board copper, bank node to header and back | 5.0 | 15.0 | ASSUMED 5 to 15"; the high figure is the limit
PACK_PATH = (16.2, 21.5)      # mohm, state/calcs/two_pack_a.md line 40: one A pack's path, low corner 16.2; "high corner without the 20 mohm contact limit: 21.5"
SHARE_MAX = 0.64              # state/calcs/two_pack_a.md line 182: "The limit is a share of 64 % at 10.9 A" (7 A pack limit / 10.9 A)
RAIL_W = 0.3             # mm, state/calcs/trace_widths.md line 18: always-on 3.3 V, 0.15 A ASSUMED peak, "0.3 mm track or wider"
RAIL_A = 0.15            # A, same line
FLOW_BUS_A = {"PV_CONN_P": 7.3, "PV_NEG": 7.3, "PV_POS": 7.3, "VBAT_SYS": 8.0, "BATA": 7.0, "BATA2": 7.0, "BANK_A1": 7.0, "BANK_A2": 7.0, "BAT_BANK_P1": 12.0, "BAT_BANK_P2": 12.0,
              "PORT1": 12.0, "PORT2": 12.0, "VLOAD_PI": 2.7, "5V_PI": 5.0}      # trace_widths.md lines 7 to 16 (as floorplan_pack.REQUIRED)
_IS_POWER = c5.is_power
DOCK_CABLE = None        # set by the outline file (`dock_cable`): Part E, enclosure exchange 56


def hv_nets():
    return {n for n, v in c5.intent().items() if float(v.get("v", 0) or 0) > c5.HV_V}


def is_hv(c, HV):
    return "PV" in c["id"] or c5.cnet(c) in HV


def width_for(amps, outer=True):
    import floorplan_pack as fp
    return fp.width_for(amps, outer)


def lanes_of(X):
    return [z for p in X.P.values() for z in getattr(p, "lanes", [])]


def lane_groups(X):
    g = {}
    for z in lanes_of(X):
        g.setdefault((z["module"], z["name"]), []).append(z)
    return g


def lane_w(z):
    return (z["r"][3] - z["r"][1]) if z["dir"] == "x" else (z["r"][2] - z["r"][0])


def cres(c):
    """mohm of a corridor: length over its narrowest width (as the bus table of floorplan_pack.py)."""
    ln = sum((k["xb1"] - k["xb0"]) if k["flow"] == "x" else (k["yb1"] - k["yb0"]) for k in c["rects"])
    w = min((k["yb1"] - k["yb0"]) if k["flow"] == "x" else (k["xb1"] - k["xb0"]) for k in c["rects"])
    t = c5.T_OUTER if c5.clayer(c) in ("top", "bottom") else c5.T_INNER
    return c5.RHO_CU * (ln / 1000.0) / ((max(w, 0.01) / 1000.0) * t) * 1000.0


def clen(c):
    return sum((k["xb1"] - k["xb0"]) if k["flow"] == "x" else (k["yb1"] - k["yb0"]) for k in c["rects"])


def sq_res(length, width, layers=1):
    """mohm of `length` mm of 1 oz outer copper `width` mm wide (on `layers` outer layers in parallel)."""
    return c5.RHO_CU * (length / 1000.0) / ((max(width, 0.01) / 1000.0) * c5.T_OUTER * layers) * 1000.0


# ---------------------------------------------------------------- pads
def check_pads(X):
    bad, n = [], 0
    HV = hv_nets()
    for c in X.cor:
        layer, net = c5.clayer(c), c5.cnet(c)
        if layer not in ("top", "bottom"):
            continue
        hv = is_hv(c, HV)
        hit = {}
        for k, r_ in enumerate(c["rects"]):
            r = c5.rr(r_)
            for p, q, d in X.pads:
                if d["th"] or p.side != layer or d["net"] == net:
                    continue      # through-hole pads: `corridors` tests them on every layer at 0.3 mm
                n += 1
                clr = PV_CLR if (hv or d["net"] in HV) else PAD_CLR
                g = c5.gap(r, d["r"])
                if g < clr - 1e-6:
                    key = "%s.%s (%s) in %s" % (q["ref"], d["n"], d["net"] or "no net", p.id)
                    o_ = (min(r[2], d["r"][2]) - max(r[0], d["r"][0]), min(r[3], d["r"][3]) - max(r[1], d["r"][1]))
                    txt = "lies on it by %.2f x %.2f mm" % o_ if (o_[0] > 1e-6 and o_[1] > 1e-6) else "is %.2f mm from it (%.2f needed)" % (g, clr)
                    if key not in hit or g < hit[key][0]:
                        hit[key] = (g, txt)
            if hv:
                for f in X.fields:
                    if f["net"] != net and c5.gap(r, c5.rr(f)) < PV_CLR - 1e-6:
                        hit["via field %s (%s)" % (f.get("id", "?"), f["net"])] = (c5.gap(r, c5.rr(f)), "is %.2f mm from it (%.2f needed for PV-voltage copper, PACKING.md R10.1)" % (c5.gap(r, c5.rr(f)), PV_CLR))
        for key, (g, txt) in sorted(hit.items(), key=lambda t: t[1][0]):
            bad.append("%s (%s, %s) %s: pad %s" % (c["id"], layer, net, txt, key) if not key.startswith("via field") else "%s (%s, %s) %s: %s" % (c["id"], layer, net, txt, key))
        # ---- ends touch
        if c.get("amps", 0) < TOUCH_AMPS:
            continue
        for end in ("from", "to"):
            e = c[end]
            if "module" not in e or e["module"] not in X.P:
                continue
            p = X.P[e["module"]]
            rk = c5.rr(c["rects"][0 if end == "from" else -1])
            if "lane" in e:
                continue      # tested in `corridors` (touching the lane)
            ok = False
            for q in p.parts:
                if q["ref"].startswith("TP") or (e.get("ref") and q["ref"] != e["ref"]):
                    continue
                for d in q["pads"]:
                    if d["net"] != net:
                        continue
                    same = d["th"] or p.side == layer
                    tot = sum(c5.area(d2["r"]) for d2 in q["pads"] if d2["net"] == net)      # a FET's three source pads together are its power pad
                    if c5.gap(rk, d["r"]) < 1e-6 and (d["th"] or tot >= POWER_PAD_MIN - 1e-9 or net == "GND"):
                        ok = True
            if not ok and any(z["net"] == net and (z["layer"] == layer) and c5.gap(rk, z["r"]) < 1e-6 for z in getattr(p, "lanes", [])):
                ok = True
            if not ok:
                bad.append("%s: its %s end (Xb %.2f..%.2f, Yb %.2f..%.2f) touches no pad of %s%s in %s that is a power pad (%.1f mm2 of pad copper of the net on the part, not a test pad) and no lane of that net" % (
                    c["id"], end, rk[0], rk[2], rk[1], rk[3], net, (" on %s" % e["ref"]) if e.get("ref") else "", p.id, POWER_PAD_MIN))
    return ("pads", bad, "%d corridors on the outer layers: none on or within %.2f mm (%.1f mm for PV-voltage copper) of a pad of another net in any box (%d pad tests; the layout's `through` list is not read); PV-voltage copper %.1f mm from foreign via fields; every bus end of %.0f A or more touches a power pad of its net or a declared lane" % (
        sum(1 for c in X.cor if c5.clayer(c) in ("top", "bottom")), PAD_CLR, PV_CLR, n, PV_CLR, TOUCH_AMPS)), []


# ---------------------------------------------------------------- module power lanes
def lane_problems(X, z):
    """What stands in a declared lane copy z (empty = free)."""
    out = []
    r, net, layer = z["r"], z["net"], z["layer"]
    for f in X.fields:
        if f["net"] != net and c5.gap(r, c5.rr(f)) < c5.SPACE - 1e-6:
            fr = c5.rr(f)
            cov = max(0.0, (min(r[3], fr[3]) - max(r[1], fr[1])) if z["dir"] == "x" else (min(r[2], fr[2]) - max(r[0], fr[0])))
            out.append("via field %s (%s) stands in it: covers %.2f of its %.2f mm" % (f.get("id", "?"), f["net"], cov, lane_w(z)))
    for c in X.cor:
        if c5.cnet(c) == net or c5.clayer(c) != layer:
            continue
        for k in c["rects"]:
            if c5.gap(r, c5.rr(k)) < c5.SPACE - 1e-6:
                out.append("%s strip %s (%s) lies in or against it" % (layer, c["id"], c5.cnet(c)))
                break
    for p, q, d in X.pads:
        if d["net"] != net and (d["th"] or p.side == layer) and c5.gap(r, d["r"]) < (0.3 if d["th"] else c5.SPACE) - 1e-6:
            out.append("pad %s.%s (%s) is in or against it" % (q["ref"], d["n"], d["net"] or "no net"))
    if layer == "top":
        for p, q in X.parts:
            if p.side == "top" and q["h"] > 0 and c5.ov(r, q["body"], 1e-4) and not any(d["net"] == net for d in q["pads"]):
                out.append("part %s stands in it" % q["ref"])
    for s in X.screws:
        if c5.pt_rect(s["xb"], s["yb"], r) < (3.25 if layer == "top" else 3.5) - 1e-6:
            out.append("screw %s stands in it" % s["id"])
    if not X.O.rect_inside(r, 0.5 - 1e-6):
        out.append("closer than 0.5 mm to the outline")
    return out


def check_lanes(X):
    bad, rows = [], []
    G = lane_groups(X)
    for (mid, name), zs in sorted(G.items()):
        amps, net = zs[0]["amps"], zs[0]["net"]
        layers = sorted({z["layer"] for z in zs})
        n = len(layers)
        need = width_for(amps / n, True)
        w = min(lane_w(z) for z in zs)
        if any(z["layer"] not in ("top", "bottom") for z in zs) or len(zs) != n or n > 2:
            bad.append("lane '%s' of %s: copies must be one on top and at most one on the bottom" % (name, mid))
        if w < need - 0.05:
            bad.append("lane '%s' of %s (%s, %.1f A) is %.2f mm wide on %s: %.1f mm needed %s (trace_widths.md, IPC-2221, 1 oz, 20 C)" % (
                name, mid, net, amps, w, " + ".join(layers), need, "on one layer" if n == 1 else "on each of the two layers"))
        if n == 2:
            zb = next(z for z in zs if z["layer"] == "bottom")
            vias = sum(int((f["xb1"] - f["xb0"] + 1e-6) / c5.VIA_PITCH) * int((f["yb1"] - f["yb0"] + 1e-6) / c5.VIA_PITCH) for f in X.fields if f["net"] == net and c5.gap(c5.rr(f), zb["r"]) < 1e-6)
            want = 2 * math.ceil(amps / 2 / c5.VIA_A - 1e-9)
            if vias < want:
                bad.append("lane '%s' of %s is doubled on the bottom: %d stitching vias of %s on its bottom copy, %d needed (%.1f A at each end at %.1f A per via)" % (name, mid, vias, net, want, amps / 2, c5.VIA_A))
        for z in zs:
            for m in lane_problems(X, z):
                bad.append("lane '%s' of %s (%s, %s): %s" % (name, mid, net, z["layer"], m))
        rows.append("  %-10s %-10s %-10s %4.1f A  %-12s %5.2f mm wide (need %.1f %s), %5.1f mm long%s" % (
            mid, name, net, amps, " + ".join(layers), w, need, "one layer" if n == 1 else "each layer", max((z["r"][2] - z["r"][0]) if z["dir"] == "x" else (z["r"][3] - z["r"][1]) for z in zs),
            ("  node %s" % zs[0]["node"]) if zs[0].get("node") else ""))
    chans = sum(len(getattr(p, "channels", [])) for p in X.P.values())
    return ("lanes", bad, "%d power lanes declared by the modules, each as wide as trace_widths.md asks for its current (doubled lanes: both copies declared and stitched), with no pad, part, via field, strip or screw of another net in them; %d free channels declared" % (len(G), chans)), \
        ["module power lanes (declared in the module files, keep-out 'LANE ...'):"] + (rows or ["  none declared"])


# ---------------------------------------------------------------- flow
def power_pred(X):
    """is_power for the placed nets, the PROVISIONAL second-pack nets included (review H2 item 4): a renamed net is a power net if the net it was renamed from is."""
    prov = set()
    for p in X.P.values():
        for q0, q in zip(p.mod["parts"], p.parts):
            for d0, d in zip(q0.get("pads", []), q["pads"]):
                if d0["net"] and d["net"] and d0["net"] != d["net"] and _IS_POWER(d0["net"]):
                    prov.add(d["net"])
    return lambda n: _IS_POWER(n) or n in prov


def pad_pt(q, net):
    """Where the current of `net` enters part q: the centroid of its pads on that net, weighted by pad area (a FET's tab, not its three small pads)."""
    ds = [d for d in q["pads"] if d["net"] == net]
    if not ds:
        return (q["cx"], q["cy"])
    w = [c5.area(d["r"]) for d in ds]
    return (sum(d["x"] * a for d, a in zip(ds, w)) / sum(w), sum(d["y"] * a for d, a in zip(ds, w)) / sum(w))


def to_strip(X, ids, pt):
    """Nearest point of the corridors `ids` to pt (pt itself if a strip already covers it: that copper is counted in the strip's own length)."""
    best = None
    for c in X.cor:
        if c["id"] not in ids:
            continue
        for k in c["rects"]:
            r = c5.rr(k)
            q = (min(max(pt[0], r[0]), r[2]), min(max(pt[1], r[1]), r[3]))
            d = abs(q[0] - pt[0]) + abs(q[1] - pt[1])
            if best is None or d < best[0]:
                best = (d, q)
    return best[1] if best else pt


def touches(X, ids, q, net):
    """True if a strip of the corridors `ids` touches a pad of `net` on part q: the bus reaches the part itself, no module copper lies between."""
    return any(c5.gap(c5.rr(k), d["r"]) < 1e-6 for c in X.cor if c["id"] in ids for k in c["rects"] for d in q["pads"] if d["net"] == net)


def mod_copper(X, p, net, a, b, amps):
    """In-module copper between points a and b of `net` in module p: (mohm, mm, width, how)."""
    ln = abs(a[0] - b[0]) + abs(a[1] - b[1])
    note = ""
    for q in p.parts:      # a two-terminal link whose pads are both on this net (the isolation link once SL_OUT is read as SL_VIN): the part, not copper, spans its pads
        big = [d for d in q["pads"] if c5.area(d["r"]) > 2.0]
        if q["ref"].startswith("JP") and len(big) == 2 and all(d["net"] == net for d in q["pads"]):
            span = abs(big[0]["x"] - big[1]["x"]) + abs(big[0]["y"] - big[1]["y"])
            box = (min(a[0], b[0]) - 0.5, min(a[1], b[1]) - 0.5, max(a[0], b[0]) + 0.5, max(a[1], b[1]) + 0.5)
            if all(box[0] <= d["x"] <= box[2] and box[1] <= d["y"] <= box[3] for d in big) and ln > span:
                ln -= span
                note = ", less %.1f mm that is the link %s itself" % (span, q["ref"])
    zs = [z for z in getattr(p, "lanes", []) if z["net"] == net]
    if zs:
        best = {}
        for z in zs:
            best.setdefault(z["name"], []).append(z)
        name, cp = max(best.items(), key=lambda t: min(lane_w(z) for z in t[1]) * len({z["layer"] for z in t[1]}))
        w, nl = min(lane_w(z) for z in cp), len({z["layer"] for z in cp})
        return sq_res(ln, w, nl), ln, w * nl, "lane '%s' %.1f mm%s%s" % (name, w, " x 2 layers" if nl == 2 else "", note)
    w = max(width_for(amps, True), 0.2)
    return sq_res(ln, w), ln, w, "ASSUMED %.1f mm (trace_widths width for %.1f A; the module declares no lane)" % (w, amps)


def twin_end_joined(X, c, other, end):
    """Round 14: the `end` of corridor c is joined to the other copy `other` (a doubled bus on another layer) by a through-hole pad of the net that
    both touch, or by a via field of the net that touches both."""
    net = c5.cnet(c)
    rk = c5.rr(c["rects"][0 if end == "from" else -1])
    for p_, q_, d in X.pads:
        if d["th"] and d["net"] == net and c5.gap(rk, d["r"]) < 1e-6 and any(c5.gap(c5.rr(k), d["r"]) < 1e-6 for k in other["rects"]):
            return True
    for f in X.fields:
        if f["net"] == net and c5.gap(rk, c5.rr(f)) < 1e-6 and any(c5.gap(c5.rr(k), c5.rr(f)) < 1e-6 for k in other["rects"]):
            return True
    return False


def trace_chain(X, sref, snet, dref, dnet, ispow):
    """Follow one chain: (parts, points, segments, notes). A segment = dict(kind bus | mod, id, net, mohm, back, mm, amps, how, after=[refs passed])."""
    old = c5.is_power
    c5.is_power = ispow
    try:
        path = c5.derive_chain(X, sref, snet, dref, dnet)
    finally:
        c5.is_power = old
    if path is None:
        return None
    by_id = {c["id"]: c for c in X.cor}
    pts = [pad_pt(X.byref[sref][1], snet)]
    prev_mod, segs, notes, passed = X.byref[sref][0], [], [], [sref]
    amps = 0.0
    hops = [(p, q, a, b) for p, q, a, b in path] + [(X.byref[dref][0], X.byref[dref][1], dnet, None)]
    for p, q, a, b in hops:
        tgt = pad_pt(q, a)
        if p.id != prev_mod.id:
            cp = c5.corridor_path(X, a, pts[-1], tgt)
            if cp is None:
                notes.append("no corridor of %s between %s and %s: the bus is not drawn" % (a, prev_mod.id, p.id))
            else:
                ids = cp[2]
                amps = max(by_id[i].get("amps", 0) + (by_id.get(by_id[i].get("doubled_with"), {}).get("amps", 0) if by_id[i].get("doubled_with") else 0) for i in ids)
                first, last = cp[0][0], cp[0][-1]
                prev_q = X.byref[passed[-1]][1]
                # copper inside the module the bus leaves and the module it enters (from the part's pad to where the corridor starts / ends)
                for m_, pa, pb, q_ in ((prev_mod, pts[-1], to_strip(X, ids, pts[-1]), prev_q), (p, to_strip(X, ids, tgt), tgt, q)):
                    if touches(X, ids, q_, a):
                        continue      # the strip stands on the part's own pad
                    r_, ln_, w_, how = mod_copper(X, m_, a, pa, pb, amps)
                    if ln_ > 0.05:
                        segs.append(dict(kind="mod", id=m_.id, net=a, mohm=r_, back=0.0, mm=ln_, amps=amps, how=how, after=list(passed)))
                seen_ = set()
                for i in ids:
                    c = by_id[i]
                    twin = by_id.get(c.get("doubled_with"))
                    if i in seen_:
                        continue      # the second copy of a doubled bus: counted in parallel with the first, once
                    if twin:
                        seen_.add(twin["id"])
                        miss_ = [e for e in ("from", "to") if not twin_end_joined(X, twin, c, e)] + [e for e in ("from", "to") if not twin_end_joined(X, c, twin, e)]
                        if miss_:      # round 14 (seeded-fault gap d): a copy carries current only if both its ends are joined to the other copy
                            notes.append("doubled bus %s + %s: not joined at %s (no through-hole pad of %s and no via field of it touching both copies there): counted as ONE copy" % (
                                c["id"], twin["id"], " and ".join(sorted(set(miss_))) + " end(s)", a))
                            twin = None
                    r_ = cres(c) if not twin else cres(c) * cres(twin) / (cres(c) + cres(twin))
                    rb = sum(cres(g) for g in X.cor if c5.cnet(g) == "GND" and i in g.get("returns_for", []))
                    segs.append(dict(kind="bus", id=i if not twin else "%s+%s" % (i, twin["id"]), net=a, mohm=r_, back=rb, mm=clen(c), amps=c.get("amps", 0) + (twin.get("amps", 0) if twin else 0),
                                     how="%s %.2f mm%s" % (c5.clayer(c), c.get("width_mm", 0), (" in parallel with %s %.2f mm" % (c5.clayer(twin), twin.get("width_mm", 0))) if twin else ""), after=list(passed)))
                open_ = c5.pt_rect(first[0], first[1], prev_mod.box) + c5.pt_rect(last[0], last[1], p.box)
                if open_ > c5.CHAIN_GAP:      # round 14: worded as a missing bus (it is one: nothing joins the two modules)
                    notes.append("no corridor of %s joins %s and %s: the bus is not drawn there (the nearest, %s, ends %.0f mm short of the two boxes)" % (a, prev_mod.id, p.id, "+".join(ids), open_))
                pts += cp[0]
        else:
            if not amps:
                amps = max([c.get("amps", 0) for c in X.cor if c5.cnet(c) == snet] or [0.0])
            r_, ln_, w_, how = mod_copper(X, p, a, pts[-1], tgt, amps)
            if ln_ > 0.05:
                segs.append(dict(kind="mod", id=p.id, net=a, mohm=r_, back=0.0, mm=ln_, amps=amps, how=how, after=list(passed)))
        pts.append(tgt)
        passed.append(q["ref"])
        if b is not None:
            pts.append(pad_pt(q, b))
        prev_mod = p
    return [q["ref"] for p, q, a, b in path], pts, segs, notes


def plan_budget(bid, no_boost):
    """(mohm, A) of a bus by the plan's own length target (PACKING.md R10.1) at the trace_widths.md width: 'plan target', no calc gives it."""
    import floorplan_pack as fp
    need = {r[0]: (r[1], r[2]) for r in fp.required_for(no_boost)}
    need.update(c5.FLOW_NEED)
    bid = bid.split("+")[0]
    key = next((k for k in sorted(c5.FLOW_LEN, key=len, reverse=True) if bid == k or bid.startswith(k + "_")), None)
    if key is None or key not in need:
        return None
    w, a = need[key]
    return c5.RHO_CU * (c5.FLOW_LEN[key] / 1000.0) / ((w / 1000.0) * c5.T_OUTER) * 1000.0, a


def check_flow(X):
    import floorplan_pack as fp
    bad, rows, erows, warn = [], [], [], []
    no_boost = fp.BOOST_MOD in set(X.L.get("dropped", []))
    alias = {"SL_OUT": "SL_VIN"} if no_boost else {}
    ispow = power_pred(X)
    cable = X.O.d.get("dock_cable")
    done_bus = set()
    pi_txt, sl_txt = "+5V_PI not drawn", ""
    for name, sref, snet, dref, dnet in c5.CHAINS + (c5.CHAINS_2PACK if "J321" in X.byref else []):
        dnet = alias.get(dnet, dnet)
        if sref not in X.byref or dref not in X.byref:
            if dref not in X.byref and sref in X.byref:
                rows.append("%s: %s is not placed (dropped scope), chain not tested" % (name, dref))
            else:
                bad.append("chain '%s': %s is not placed" % (name, sref if sref not in X.byref else dref))
            continue
        tr = trace_chain(X, sref, snet, dref, dnet, ispow)
        if tr is None:
            bad.append("chain '%s': no series path from %s to %s in the placed pad nets: the chain cannot be followed" % (name, snet, dnet))
            continue
        refs, pts, segs, notes = tr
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
        # ---- budgets
        bv = bw = 0.0
        src = []
        for s in bus:
            pb = plan_budget(s["id"], no_boost)
            if pb is None:
                continue
            bv += pb[0] * pb[1]
            bw += pb[0] * pb[1] ** 2 / 1000.0
            if s["id"] not in done_bus and s["id"] != "5V_PI" and not s["id"].startswith(("VLOAD_SL", "SL_VIN")):
                done_bus.add(s["id"])
                if s["mohm"] > pb[0] + 1e-9:      # per bus (review H2 item 2): one bus may not hide behind the others of its chain
                    bad.append("bus %s is %.2f mohm (%.1f mm at %s), its own plan target is %.2f mohm (%.0f mm at the trace_widths.md width; plan target, PACKING.md R10.1)" % (s["id"], s["mohm"], s["mm"], s["how"], pb[0], c5.FLOW_LEN[next(k for k in sorted(c5.FLOW_LEN, key=len, reverse=True) if s["id"].split("+")[0] == k or s["id"].split("+")[0].startswith(k + "_"))]))
        extra = ""
        if "Starlink" in name:
            # calc budget: board copper from the bank node (R501, where the INA228 reads) to the header and back
            k0 = next((i for i, s in enumerate(segs) if "R501" in s["after"]), len(segs))
            part = segs[k0:]
            out_, back_ = sum(s["mohm"] for s in part), sum(s["back"] for s in part)
            if out_ + back_ > SL_ROUND_TRIP[1] + 1e-9:
                bad.append("chain '%s': board copper from the bank node to the Starlink header and back is %.2f mohm (%.2f out + %.2f back), limit %.1f (starlink_direct.md line 217)" % (name, out_ + back_, out_, back_, SL_ROUND_TRIP[1]))
            sl_txt = "bank node to the Starlink header and back %.2f mohm (%.1f allowed, starlink_direct.md line 217: ASSUMED 5 to 15)" % (out_ + back_, SL_ROUND_TRIP[1])
            extra = "; CALC budget: bank node to header and back %.2f mohm of %.1f (starlink_direct.md line 217), copper in the bar and the switch included, returns inside modules in the inner-1 plane not counted" % (out_ + back_, SL_ROUND_TRIP[1])
            src.append("Starlink part: calc")
        if "the Pi" in name:
            p5 = [s for s in segs if s["net"] == "+5V_PI"]
            out_, back_ = sum(s["mohm"] for s in p5), sum(s["back"] for s in p5)
            if out_ > c5.PI_RAIL_MOHM + 1e-9:
                bad.append("+5V_PI copper is %.2f mohm from the regulator's output link to the header (in-module copper on +5V_PI included), limit %.1f each way (pi_rail.md line 45)" % (out_, c5.PI_RAIL_MOHM))
            if back_ > c5.PI_RAIL_MOHM + 1e-9:
                bad.append("+5V_PI return copper is %.2f mohm, limit %.1f each way (pi_rail.md line 45)" % (back_, c5.PI_RAIL_MOHM))
            pi_txt = "+5V_PI %.2f mohm out (copper on +5V_PI inside the regulator module included), %.2f mohm back (%.1f allowed each way, pi_rail.md line 45)" % (out_, back_, c5.PI_RAIL_MOHM)
            extra = "; CALC budget: +5V_PI %.2f out / %.2f back of %.1f mohm each way (pi_rail.md line 45)" % (out_, back_, c5.PI_RAIL_MOHM)
        cab = ""
        if cable and "dock" in name:
            rc = cable["mohm_per_m"] * cable["length_mm"] / 1000.0 / cable.get("conductors_per_pole", 1)
            cab = "; dock cable (outline file `dock_cable`): %.0f mm, %d x %s per pole = %.2f mohm each way, %.0f mV / %.2f W at 12 A both ways (%s)" % (
                cable["length_mm"], cable.get("conductors_per_pole", 1), cable.get("gauge", "?"), rc, 2 * rc * 12.0, 2 * rc * 144.0 / 1000.0, cable.get("source", "?"))
        if dvb > bv + 1e-6:
            bad.append("chain '%s': drawn bus copper drops %.0f mV, budget %.0f mV (plan target: length targets of PACKING.md R10.1 at the trace_widths.md widths)" % (name, dvb, bv))
        if dwb > bw + 1e-9:
            bad.append("chain '%s': drawn bus copper loses %.2f W, budget %.2f W (plan target)" % (name, dwb, bw))
        if rv > bv + 1e-6:
            bad.append("chain '%s': its ground returns drop %.0f mV, budget %.0f mV each way (plan target)" % (name, rv, bv))
        erows.append("%s: buses %.0f mV / %.2f W against the PLAN TARGET %.0f mV / %.2f W (no calc gives a figure: battery_side.md line 206 NOT FOUND, port_switch.md none); returns %.0f mV; copper inside modules %.2f mohm = %.0f mV (%.2f mohm of it at ASSUMED widths); ALL copper %.0f mV / %.2f W%s%s" % (
            name, dvb, dwb, bv, bw, rv, sum(s["mohm"] for s in mod), sum(s["mohm"] * s["amps"] for s in mod), assumed, dv, dw, extra, cab))
        for s in segs:
            erows.append("      %-4s %-12s %-10s %5.1f mm  %-58s %5.2f mohm%s at %4.1f A" % (s["kind"], s["id"], s["net"], s["mm"], s["how"][:58], s["mohm"], (", return %.2f" % s["back"]) if s["kind"] == "bus" else "", s["amps"]))
        if bx > c5.DOUBLE_BACK or by > c5.DOUBLE_BACK:
            warn.append("chain '%s' runs back %.0f mm along Xb and %.0f mm along Yb (figure %.0f on each): path %.0f mm for %.0f mm straight; all its copper drops %.0f mV and loses %.2f W at the bus currents (returns %.0f mV)" % (
                name, bx, by, c5.DOUBLE_BACK, c5.plen(pts), c5.dist(pts[0], pts[-1]), dv, dw, rv))
    lines = ["power chains (derived from the pad nets, both packs, both axes):"] + ["  " + r for r in rows]
    lines += ["power chains, electrical (round 13: budgets from the calcs where one exists, else PLAN TARGET per bus and per chain; copper inside modules counted):"] + ["  " + r for r in erows]
    lines += ["WARNING flow (geometric doubling-back, mega prompt 19.1; a warning by DECISIONS D-023 until Adi rules): %s" % w_ for w_ in warn] or ["flow, geometric doubling-back: no chain over %.0f mm" % c5.DOUBLE_BACK]
    return ("flow", bad, "%d power chains followed through the pad nets (second pack included): every bus inside its own budget and every chain inside its drop and loss budget, out and back; %s; %s. Geometric doubling-back (%.0f mm figure): %d WARNING line(s) below, each with its length, drop and loss (D-023)" % (
        len([r for r in erows if not r.startswith("      ")]), pi_txt, sl_txt or "no Starlink chain", c5.DOUBLE_BACK, len(warn))), lines


# ---------------------------------------------------------------- pack balance
def check_balance(X):
    if "J301" not in X.byref or "J321" not in X.byref or "R501" not in X.byref:
        return ("balance", [], "one battery input: no sharing between A packs to test"), []
    ispow = power_pred(X)
    bad, rows, R = [], [], {}
    for k, (hdr, net) in enumerate((("J301", "BATA_P"), ("J321", "BATA2_P"))):
        tr = trace_chain(X, hdr, net, "R501", "BAT_BANK", ispow)
        if tr is None:
            bad.append("pack A%d: no series path from %s to the bank node (R501, BAT_BANK)" % (k + 1, hdr))
            continue
        refs, pts, segs, notes = tr
        for n_ in notes:
            bad.append("pack A%d: %s" % (k + 1, n_))
        out_, back_ = sum(s["mohm"] for s in segs), sum(s["back"] for s in segs)
        R[k] = (out_, back_)
        rows.append("  pack A%d: %s > %s > R501 bank pad: %.2f mohm out (%s), %.2f mohm back = %.2f mohm round trip" % (
            k + 1, hdr, " > ".join(refs), out_, " + ".join("%s %.2f" % (s["id"], s["mohm"]) for s in segs), back_, out_ + back_))
    if len(R) == 2:
        r1, r2 = sum(R[0]), sum(R[1])
        lo, hi = PACK_PATH
        # worst pack = the one with the less board copper, its own path at the low corner, the other's at the high corner (two_pack_a.md section 2 model)
        near, far = min(r1, r2), max(r1, r2)
        share = (hi + far) / (hi + far + lo + near)
        share_eq = (lo + far) / (2 * lo + far + near)
        rows.append("  worst share of one A pack with the drawn copper: %.1f %% (paths %.1f / %.1f mohm of two_pack_a.md line 40, no contact spread, zero-ohm packs; it is 57 %% without board copper); with equal paths %.1f %%; limit %.0f %% (two_pack_a.md line 182). Difference between the packs' copper: %.2f mohm" % (
            100 * share, lo, hi, 100 * share_eq, 100 * SHARE_MAX, far - near))
        if share > SHARE_MAX + 1e-9:
            bad.append("worst A-pack share with the drawn copper is %.1f %% (A%d has %.2f mohm less copper than the other), limit %.0f %% (two_pack_a.md line 182)" % (100 * share, 1 if r1 < r2 else 2, far - near, 100 * SHARE_MAX))
        return ("balance", bad, "copper from the two battery headers to the bank node: A1 %.2f mohm, A2 %.2f mohm round trip; worst pack share %.1f %% (limit %.0f %%, two_pack_a.md line 182; pack paths of its line 40)" % (r1, r2, 100 * share, 100 * SHARE_MAX)), \
            ["pack balance (two_pack_a.md section 2 model, with the drawn copper):"] + rows
    return ("balance", bad, ""), ["pack balance:"] + rows


# ---------------------------------------------------------------- saved routes, supply rails
def is_rail(net):
    e = c5.intent().get(net) or {}
    return net != "GND" and str(e.get("class", "")).startswith("power")


def check_rails(X):
    """Every power-class net that joins two or more modules is drawn: corridors that reach every module, in one piece, each of a width for its load."""
    bad, rows = [], []
    ispow = power_pred(X)
    shared = {n: m for n, m in X.netmods.items() if len(m) >= 2 and (is_rail(n) or ispow(n))}
    for n in sorted(shared):
        cs = [c for c in X.cor if c5.cnet(c) == n or n in c.get("carries", [])]
        mods = sorted(shared[n])
        jn_ = X.L.get("junctions", {})
        if not cs:
            bad.append("supply rail %s joins %d modules (%s) and has no corridor: a rail is drawn with a width, not left to the signal router" % (n, len(mods), ", ".join(mods)))
            continue
        comp = {m: m for m in mods}

        def find(a):
            while comp.setdefault(a, a) != a:
                a = comp[a]
            return a
        for c in cs:
            ends = [c[e].get("module") or ("J:" + str(c[e].get("junction"))) for e in ("from", "to")]
            comp[find(ends[0])] = find(ends[1])
        # corridors of the net that touch each other join too (a branch that starts on a trunk)
        for i_, a in enumerate(cs):
            for b in cs[i_ + 1:]:
                if c5.clayer(a) == c5.clayer(b) and any(c5.gap(c5.rr(k1), c5.rr(k2)) < 1e-6 for k1 in a["rects"] for k2 in b["rects"]):
                    ea = a["from"].get("module") or ("J:" + str(a["from"].get("junction")))
                    eb = b["from"].get("module") or ("J:" + str(b["from"].get("junction")))
                    comp[find(ea)] = find(eb)
        for a in cs:      # a branch that ends on a junction standing on another strip of the rail (any layer: a via) is joined to it
            for e in ("from", "to"):
                jp = jn_.get(a[e].get("junction"))
                if not jp:
                    continue
                for b in cs:
                    if b is not a and any(c5.pt_rect(jp[0], jp[1], c5.rr(k)) < 0.3 for k in b["rects"]):
                        eb = b["from"].get("module") or ("J:" + str(b["from"].get("junction")))
                        comp[find("J:" + str(a[e]["junction"]))] = find(eb)
        groups = {find(m) for m in mods}
        miss = [m for m in mods if not any(m in (c["from"].get("module"), c["to"].get("module")) for c in cs)]
        if miss:
            bad.append("supply rail %s: no corridor of it ends in %s" % (n, ", ".join(miss)))
        elif len(groups) > 1:
            bad.append("supply rail %s: its corridors (%s) form %d separate pieces" % (n, "+".join(c["id"] for c in cs), len(groups)))
        tot = 0.0
        for c in cs:
            a = c.get("amps", 0)
            if a >= 1.0 and c5.cnet(c) == n:
                continue      # a bus: sized under `corridors`
            outer = c5.clayer(c) in ("top", "bottom")
            need = max(RAIL_W, width_for(a, outer))
            w = min((k["yb1"] - k["yb0"]) if k["flow"] == "x" else (k["xb1"] - k["xb0"]) for k in c["rects"])
            k_ = len(set(c.get("carries", [])) | {c5.cnet(c)}) if c.get("carries") else 1
            if k_ > 1:      # a rail may run in a lane with signals only if the lane is wide enough for the rail's own width beside their tracks
                need = need + (k_ - 1) * (c5.TRACK + c5.SPACE) + 2 * c5.SPACE
                if w < need - 1e-6:
                    bad.append("supply rail %s shares the lane %s with %d other net(s): the lane is %.2f mm wide, %.2f needed (%.2f for the rail + %.2f / %.2f for each other net)" % (n, c["id"], k_ - 1, w, need, max(RAIL_W, width_for(a, outer)), c5.TRACK, c5.SPACE))
                tot += cres(c)
                continue
            if w < need - 1e-6:
                bad.append("supply rail %s: corridor %s is %.2f mm wide, %.2f needed (trace_widths.md line 18: 0.3 mm track or wider; %.2f A entered)" % (n, c["id"], w, need, a))
            tot += cres(c)
        i_ = float((c5.intent().get(n) or {}).get("i") or RAIL_A)
        rows.append("  %-12s %2d modules, %d corridors (%s), small-current copper %.0f mohm in all: at most %.0f mV at %.2f A if all of it were in series (no calc sets a limit: reported)" % (
            n, len(mods), len(cs), ", ".join(c["id"] for c in cs)[:70], tot, tot * min(i_, RAIL_A) if i_ < 1 else tot * RAIL_A, min(i_, RAIL_A) if i_ < 1 else RAIL_A))
    return bad, rows, len(shared)


def check_routes(X):
    bad, rows, nr = check_rails(X)
    st = getattr(X, "route_state", None) or {}
    if "routes" not in X.L:
        bad.append("the layout holds no saved inter-block routes (`routes`): %d nets exist only as a router result at check time (review M2)" % st.get("n_free", 0))
    else:
        for m in st.get("bad", []):
            bad.append(m)
    return ("routes", bad, "%d supply rails that join two or more modules are drawn as corridors of their own, in one piece, reaching every module, %.1f mm or wider (trace_widths.md line 18); %d inter-block signal routes are SAVED in the layout file and each was validated on the channel grid (connected, capacity not exceeded)" % (
        nr, RAIL_W, st.get("n_saved", 0))), ["supply rails (power-class nets that join two or more modules):"] + rows


def check_heights(X):
    """Round 15 (STRICTER, outline V4): where the outline file lists `height_limits` (things of the enclosure that stand in the part room and do not
    move: the MC4 pins, the button's leads) no part of ours may be taller than the limit; a top-entry GH header counts mated + wire (floorplan_pack.eff_h)."""
    import floorplan_pack as fp
    bad = []
    hl = X.O.d.get("height_limits") or []
    for z in hl:
        r = tuple(X.O.ev(v) for v in z["rect"])
        for p, q in X.parts:
            if p.side == "top" and c5.ov(q["r"], r) and fp.eff_h(q) > float(z["max_h"]) + 1e-9:
                bad.append("%s (%s) counts %.1f mm at Xb %.1f..%.1f, Yb %.1f..%.1f: %s, limit %.1f mm" % (q["ref"], p.id, fp.eff_h(q), r[0], r[2], r[1], r[3], z.get("what", "?"), float(z["max_h"])))
    return ("heights", bad, "%d height-limited places of the outline file (enclosure parts standing in the part room): no part of ours over the limit under them" % len(hl)), []


def run(L, P, W, H, O=None, X=None):
    X = X or c5.LAST_CTX or c5.Ctx(L, P, W, H, O)
    res, lines = [], []
    for fn in (check_pads, check_lanes, check_balance, check_routes) + ((check_heights,) if (X.O is not None and X.O.d.get("height_limits")) else ()):
        r, ln = fn(X)
        res.append(r)
        lines += ln
    return res, lines
