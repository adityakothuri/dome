#!/usr/bin/env python3
"""Round 13 (30 Nov 2026): arrangement G2 on outline G1 (the ideal one-sided W x H rectangle), for the STRICT checker (scripts/pack_checks6.py) and the
modules of round 13 (bank bar with a declared 15 A lane, tighter MCU and Pi regulator, Starlink header group conn_starlink_dir). Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen_g2.py 192 112 --place     # modules + screws + furniture, to out/tmp/r13
  .venv/bin/python scripts/floorplan_gen_g2.py 192 112 --tmp       # with buses, to out/tmp/r13
  .venv/bin/python scripts/floorplan_gen_g2.py 192 112             # state/placement/layout_G2_192x112.json
  ... --one-pack                                                   # ONE battery input (one header, one stage, one NTC header, no comparator strip)

One hand-made arrangement, NOT an optimum. It follows the stack advice of CRITIC 2026-11-30_layout_G1 (H3, section 8):
  hub        battery headers on the lower edge, stages above, bank bar above the stages with its 15 A lane toward them: stage 1 lands over the shunt's
             bank pad, stage 2 at the lane's far end; a port upright each side of the hub with its dock header on the lower edge beside it
  Pi         regulator above the bar (turned 270: load bus in on its right side, 5 V out at its upper left corner), the harness header BESIDE it on the
             upper edge (not above it: that was the 126 mm stack), the signal cluster under the header
  Starlink   switch left of the bar at the level of its load exit, header group on the upper edge at the left end, link pad over the switch output
  right      charger along the upper edge, PV block under its panel end, PV header on the right end LEVEL with the block's input edge, always-on supply
             turned upright in the pocket above the PV header (its 87 V leg a few mm from the charger's panel end)
  quiet      MCU (turned 270), references, comparator strip, service USB-C in the lower right; coin cell, button, AudioMoth port down the left end
No module is mirrored. Screen frame as scripts/floorplan_gen_g1.py (sx = W - Xb).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_g1 as g1  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402
import pack_checks6 as c6  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_G1.json"


class G2(g1.G1):
    def route(self, cid, net, layer, amps, frm, to, **kw):
        """A ground return that ends on a ground via field must TOUCH the field (pack_checks5 `fields`): its end square overlaps the field's rectangle."""
        if net == "GND":
            w = kw.get("width") or max(fp.width_for(amps, layer in ("top", "bottom")), 0.2)
            h = math.ceil(w * 4 - 1e-9) / 8.0
            for key, e in (("start_ok", frm), ("end_ok", to)):
                f = next((f_ for f_ in self.L["via_fields"] if f_.get("id") == e.get("junction")), None) if "junction" in e else None
                if f is not None:
                    r = c5.rr(f)
                    kw[key] = (lambda r: lambda x, y, tx, ty: min(x + h, r[2]) - max(x - h, r[0]) > 0.2 and min(y + h, r[3]) - max(y - h, r[1]) > 0.2)(r)
            return fg.Gen.route(self, cid, net, layer, amps, frm, to, **kw)
        return fg.Gen.route(self, cid, net, layer, amps, frm, to, **kw)


def arrange(W, H, name=None, t=None):
    t = dict(t or {})
    one = bool(t.get("one_pack"))
    dropped = ["ui_env", "b13_spares", "conn_spare", "b12_boost_a"] + (["b01_ts2"] if one else [])
    fp.scope_alias(dropped)
    g = G2(name or "G2_%dx%d%s" % (W, H, "_1pack" if one else ""), H, "outline G1 (ideal one-sided rectangle), %.0f x %.0f mm, reduced scope, no boost, %s; round 13 modules, strict checker" % (W, H, "ONE battery input" if one else "two battery inputs"),
              dropped=dropped, outline_file=OUTLINE, W=W)
    g.boost, g.one = False, one
    g.L["one_sided"] = True
    g.L["variant"] = "G2"
    g.L["one_pack"] = one
    g.boss_want = (W - 190.0, W - 80.0)
    st, br, ch, pi_, pt = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a", "b10_pi_a", "b04_port"))
    S, E = g.S, g.edge
    T = H - fp.EDGE
    R = t.get("R", W - t.get("wr", 100.0))            # screen x of the right edge of stage 1
    SY = 29.4
    BY = SY + st["h"] + 0.3
    q302 = next(d for p in MODS["b03_in"]["parts"] if p["ref"] == "Q302" for d in p["pads"] if d["net"] == "BAT_BANK")
    r501 = next(d for p in MODS["b03_bar"]["parts"] if p["ref"] == "R501" for d in p["pads"] if d["net"] == "BAT_BANK" and d["w"] * d["h"] > 2)
    BR = R - (q302["x"] - r501["x"])      # screen x of the bar's right edge: the shunt's bank pad under stage 1's bank node
    CX = BR + t.get("chan", 18.5)         # charger's left end
    CY = T - ch["h"] - t.get("strip", 2.5)
    g.geo = dict(R=R, SY=SY, BY=BY, CX=CX, CY=CY, BR=BR)
    g.split_first = False
    # ---------------- hub
    E("conn_battery", "conn_battery", "S", R + 1.8 - 10.26, instance="1", why="battery A1 header on the lower edge")
    S("in1", "b03_in", R - st["w"], SY, 180, "1", "battery A1 input stage above its header")
    S("ntc1", "b03_ntc", R + 31.5, 1.0, instance="1", why="pack A1 NTC header right of the battery headers")
    if not one:
        E("conn_battery2", "conn_battery", "S", R + 1.8 - 10.26 - 11.26, instance="2", why="battery A2 header (PROVISIONAL J321) beside it")
        S("in2", "b03_in", R - 2 * st["w"] - 0.3, SY, 180, "2", "battery A2 input stage (PROVISIONAL)")
        S("ntc2", "b03_ntc", R - 27.9, 3.75, instance="2", why="pack A2 NTC header (PROVISIONAL J102) left of the battery headers")
    S("bar", "b03_bar", BR - br["w"], BY, 180, why="bank bar above the stages, its 15 A lane toward them: stage 1's bank node lands over the shunt's bank pad, stage 2's at the lane's far end; load exit on its top edge")
    # ---------------- right: charger, PV, always-on, port 1
    S("charger", "b01_charger_a", CX, CY, 180, why="charger along the upper edge: PV in at its right end, output at its lower left corner beside the shunt")
    pvb = MODS["b02_pv"]["bounding_box"]
    E("conn_pv", "conn_pv", "N", W - 0.8 - 14.81 - 3.0, why="PV header on the upper edge at the right end, right of the charger; 3 mm in from the corner so that the PV + strip passes outside its unused pin row")
    pvy = H - 3.0 - 22.25 - 4.5 - pvb["w"]      # 4.5 mm between header and block: both PV strips come round the header's unused pin row into the block's upper edge
    S("pv", "b02_pv", W - 0.76 - pvb["h"], pvy, 270, why="PV block directly under (behind) the PV header, turned 270: fuse and reverse-polarity FET on its upper edge under the header's two pins, protected PV out of its lower edge round the charger's corner into its panel end")
    S("aon", "b07_aon", W - 0.76 - 16.8, t.get("aony", pvy - 0.7 - 25.3), 270, why="always-on 3.3 V upright at the right end under the PV block: its three exits face the charger's panel end (87 V leg a few mm)")
    S("port1", "b04_port", R + 4.0, 19.5, 270, "1", "port 1 upright right of stage 1: bank feed in at its top end, PORT+ out at its lower end onto the dock R pin")
    E("conn_dockR", "conn_dock", "S", R + 23.4, instance="R", why="dock R header on the lower edge beside port 1's PORT+ end")
    # ---------------- Pi
    pix = BR - 1.0 - pi_["h"] + t.get("pidx", 3.5)
    S("pi", "b10_pi_a", pix, BY + br["h"] + t.get("gpi", 6.0), 270, why="Pi regulator above the bank bar (turned 270): load bus in on its right side, 5 V out at its upper left corner beside the harness header")
    E("conn_pi", "conn_pi", "N", pix - t.get("hg", 3.5) - 26.16, why="Pi harness header on the upper edge BESIDE the Pi regulator (review H3: not above it)")
    S("pisig", "b11_pi_sig", pix - t.get("hg", 3.5) - 8.5 - 24.0, H - 18.17 - 0.5 - 9.88, why="Pi harness signal cluster directly under the harness header")
    # ---------------- Starlink
    S("switch", "b12_switch", BR - br["w"] - 3.7 - 26.28, t.get("swy", 68.4), 180, why="Starlink input switch left of the bank bar: load bus in at its right end, output at its left end")
    E("conn_starlink", "conn_starlink_dir", "N", t.get("slx", 0.76), why="Starlink header group (PROVISIONAL, starlink_direct.md) on the upper edge at the left end: its link pad over the switch output")
    # ---------------- port 2, left end
    S("port2", "b04_port", R - 67.4, 19.5, 270, "2", "port 2 upright left of stage 2: bank feed in at its top end from the bank lane's left end, PORT+ out at its lower end onto the dock L pin")
    E("conn_dockL", "conn_dock", "S", R - 48.0, instance="L", why="dock L header on the lower edge beside port 2's PORT+ end")
    S("coin", "ui_coin", 0.76, 0.76, 180, why="coin cell clip in the lower left corner, its 20 mm slide path above it (lid off)")
    S("audiomoth", "ui_audiomoth", 0.76, t.get("amy", 38.9), 90, why="AudioMoth port upright at the left end above the coin cell's slide path")
    S("button", "ui_button", W - 27.0, 0.85, why="button header on the lower edge near the right end")
    S("sht", "b15_sht40", W - 8.0, 0.85, why="humidity sensor on the lower edge near the right end")
    # ---------------- quiet zone, lower right
    S("mcu", "b08_mcu", R + 31.5, t.get("my", 17.3), 270, why="MCU right of port 1 (turned 270): ADC side down toward the port references, USB side toward the socket")
    S("shared", "b04_shared", R + 31.5, 8.6, why="port references directly below the MCU's ADC side")
    S("usb", "ui_usb", R + 59.0, 12.0, why="service USB-C (vertical, lid off) beside the MCU's USB side")
    if not one:
        S("ts2", "b01_ts2", R + 40.5, 1.0, why="PROVISIONAL pack A2 comparator strip beside the pack A1 NTC header")
    return g


def pvb_y(g):
    return g.P["pv"].box[1]


def keep_strips(g):
    q = g.geo
    R, BY, CX, CY, BR = q["R"], q["BY"], q["CX"], q["CY"], q["BR"]
    W, H = g.W, g.H
    sx = lambda a, b, y0, y1, what: (W - b, y0, W - a, y1, what)
    pb = g.P["pi"].box
    return [sx(BR - 0.5, CX + 6.0, BY - 1.0, BY + 16.0, "charger output across to the shunt; bank feed of port 1"), sx(R + 16.0, R + 31.0, 12.0, 31.0, "port 1 output onto the dock R pin, its return"),
            sx(R - 71.0, BR - 27.0, 52.5, 64.0, "bank feed of port 2"), sx(R - 55.0, R - 40.0, 12.0, 31.0, "port 2 output onto the dock L pin, its return"),
            sx(R - 48.0, R - 0.5, 25.5, 29.2, "battery leads and their returns"), sx(R - 41.5, R - 19.8, 0.5, 14.0, "lower rim between dock L and battery 2: no screw post (a bottom lane passes straight under the NTC header here)"), sx(R + 1.0, R + 9.0, 15.0, 29.2, "battery A1 return field"),
            sx(BR - 46.0, BR + 1.0, BY + 22.8, BY + 27.0, "load bus over the bar to the switch and the Pi regulator"), sx(BR - 33.0, BR - 27.5, 60.0, BY + 27.0, "load bus down to the switch"),
            sx(10.5, 22.0, 66.0, H - 27.0, "switch output up onto the Starlink link"), (pb[0] - 6.0, pb[1] - 1.0, pb[0] + 0.5, pb[3] + 2.5, "load bus up the Pi regulator's right side"),
            (pb[2] - 0.5, H - 22.0, pb[2] + 12.0, H - 0.5, "5 V onto the Pi harness header"),
            sx(W - 20.0, W - 0.5, pvb_y(g) - 12.0, H - 22.0, "PV pins to the PV block, protected PV round the charger's corner"), sx(R + 22.5, R + 31.4, 19.0, 50.0, "lane gap between port 1 and the MCU")]


def finish(g, place_only=False):
    n0 = len(g.L["reserved"])
    for k, r in enumerate(keep_strips(g)):
        g.reserve("keep%d" % k, r[:4], None, r[4])
    g1.screws(g)
    del g.L["reserved"][n0:]
    g.furniture()
    g.L["leads"] = []
    for m, r in (("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("ntc1", "J101"), ("ntc2", "J102"), ("button", "J1701")):
        if m not in g.P:
            continue
        rule = c5.LEAD_RULES[r]
        pq = g.find(r)
        if rule[1][0] == "point":
            st = list(g.O.edge_point(pq[1]["cx"], pq[1]["cy"]))
        else:
            pc, qc = g.find(rule[1][1])
            st = [qc["cx"], pc.face[1]] if pc.out[0] == 0 else [pc.face[0], qc["cy"]]
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=[round(v, 2) for v in st]))
    if not place_only:
        buses(g)
    return g


def rail(g, net, mods, hub, width=0.5, amps=0.15, prefix=None, layers=("inner2", "bottom"), have=None):
    """A supply rail as corridors of its own: every module of `mods` joined to the rail's copper already drawn (a junction on the nearest strip of the rail
    on that layer), else to the nearest module already on the rail."""
    done, todo = [hub] + [m for m in (have or []) if m != hub], [m for m in mods if m != hub and m in g.P and m not in (have or [])]
    cen = lambda m: ((g.P[m].box[0] + g.P[m].box[2]) / 2, (g.P[m].box[1] + g.P[m].box[3]) / 2)
    quiet = bool(c5.lane_kind(net))
    while todo:
        def near_cu(m_):      # distance from the module to the rail copper already drawn (else to the nearest module on the rail)
            c_ = cen(m_)
            ds = [abs(min(max(c_[0], k["xb0"]), k["xb1"]) - c_[0]) + abs(min(max(c_[1], k["yb0"]), k["yb1"]) - c_[1]) for o in g.L["corridors"] if c5.cnet(o) == net and o.get("amps", 0) < 1.0 for k in o["rects"]]
            return min(ds + [abs(cen(d)[0] - c_[0]) + abs(cen(d)[1] - c_[1]) for d in done])
        m = min(todo, key=near_cu)
        to = min(done, key=lambda d: abs(cen(d)[0] - cen(m)[0]) + abs(cen(d)[1] - cen(m)[1]))
        todo.remove(m)
        cid = "%s_%s" % (prefix or ("R_" + net.strip("+")), m)
        pads = [d for q in g.P[m].parts for d in q["pads"] if d["net"] == net]
        px, py = sum(d["x"] for d in pads) / len(pads), sum(d["y"] for d in pads) / len(pads)
        c, cand = None, []
        src = dict(module=m, net=net)
        for layer in tuple(layers) + tuple("stub:" + l_ for l_ in layers):
            if layer.startswith("stub:"):
                # the pad cannot be left on inner 2 or the bottom (under the Pi buck's copper, a through-hole field): a top stub to a junction just outside the box
                layer = layer[5:]
                if "junction" not in src:
                    b_ = g.P[m].box
                    stub = None
                    for jx, jy in sorted(((b_[0] - 1.0, py), (b_[2] + 1.0, py), (px, b_[1] - 1.0), (px, b_[3] + 1.0)), key=lambda t: abs(t[0] - px) + abs(t[1] - py)):
                        jn = "J_%s_stub" % cid
                        g.L["junctions"][jn] = [round(jx * 4) / 4, round(jy * 4) / 4]
                        n0 = len(g.L["unrouted"])
                        stub = g.route(cid + "_stub", net, "top", amps, dict(module=m, net=net), dict(junction=jn), width=width, quiet=quiet, why="supply rail %s: top stub from the pad in %s to a via just outside its box" % (net, m))
                        if stub:
                            break
                        del g.L["unrouted"][n0:]
                        del g.L["junctions"][jn]
                    if not stub:
                        break
                    src = dict(junction="J_%s_stub" % cid)
            # nearest point of the rail's own copper on this layer
            best, alts = None, []
            for o in g.L["corridors"]:
                if c5.cnet(o) != net or c5.clayer(o) not in ("inner2", "bottom", "top") or o.get("amps", 0) >= 1.0:
                    continue      # a strip of the rail on any layer: the branch ends on it with a via
                for k in o["rects"]:
                    r = c5.rr(k)
                    qx, qy = min(max(px, r[0]), r[2]), min(max(py, r[1]), r[3])
                    if k["flow"] == "x":
                        qy = (r[1] + r[3]) / 2
                    else:
                        qx = (r[0] + r[2]) / 2
                    d_ = abs(qx - px) + abs(qy - py)
                    alts.append((d_, qx, qy, o["id"]))
                    if best is None or d_ < best[0]:
                        best = (d_, qx, qy)
            tries, seen_o = [], set()
            for d_, qx, qy, oid in sorted(alts):      # the nearest point of each of the four nearest strips of the rail
                if oid in seen_o or len(seen_o) >= 4:
                    continue
                seen_o.add(oid)
                tries.append(dict(junction="J_" + cid, _pt=[round(qx * 4) / 4, round(qy * 4) / 4]))
            tries += [dict(module=t_, net=net) for t_ in [to] + sorted((d for d in done if d != to), key=lambda d: abs(cen(d)[0] - cen(m)[0]) + abs(cen(d)[1] - cen(m)[1]))[:4]]
            for tgt in tries:
                if "_pt" in tgt:
                    g.L["junctions"]["J_" + cid] = tgt.pop("_pt")
                n0 = len(g.L["unrouted"])
                c = g.route(cid, net, layer, amps, src, tgt, width=width, quiet=quiet, same_ok=[o["id"] for o in g.L["corridors"] if c5.cnet(o) == net and o.get("amps", 0) < 1.0],
                            why="supply rail %s, %.2f mm (trace_widths.md line 18: 0.3 mm or wider), from %s to %s" % (net, width, m, "the rail's trunk" if "junction" in tgt else tgt["module"]))
                del g.L["unrouted"][n0:]
                if c:
                    ln = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c["rects"])
                    tp = g.L["junctions"][tgt["junction"]] if "junction" in tgt else g.target(tgt)[0]
                    sp = g.L["junctions"][src["junction"]] if "junction" in src else (px, py)
                    man = abs(tp[0] - sp[0]) + abs(tp[1] - sp[1])
                    g.L["corridors"].remove(c)
                    cand.append((ln > fp.DETOUR[0] * man + fp.DETOUR[1] - 12.0, ln, c, dict(g.L["junctions"]).get("J_" + cid)))
                    if not cand[-1][0]:
                        break
                    c = None
            if best:
                g.L["junctions"].pop("J_" + cid, None)
            if cand and not min(cand, key=lambda t: t[:2])[0]:
                break
        if cand:
            over, ln, c, jp = min(cand, key=lambda t: t[:2])
            g.L["corridors"].append(c)
            if "junction" in c["to"] and c["to"]["junction"] == "J_" + cid:
                g.L["junctions"]["J_" + cid] = jp
        else:
            g.L["unrouted"].append(dict(id=cid, why="no free strip of %.2f mm for the rail %s from %s" % (width, net, m)))
        done.append(m)


def buses(g):
    P = g.P
    one = g.one
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    g.L["junctions"] = {}
    g.L["junction_note"] = "G_* junctions are the centres of ground via fields"
    R = g.route
    W = g.W

    def first(cid, net, amps, a, b, tries, **kw):
        for layer, width, gates, why in tries:
            n0 = len(g.L["unrouted"])
            c = R(cid, net, layer, amps, a, b, width=width, gates=gates, why=why, **kw)
            if c:
                return c
            if (layer, width, gates, why) != tries[-1]:
                del g.L["unrouted"][n0:]
        return None
    def pick(cid, net, layers, amps, a, b, **kw):
        """The shortest strip over `layers` that is inside the checker's detour limit (1.5 x the distance of its ends + 10 mm); else the shortest found."""
        cand = []
        for layer in layers:
            n0 = len(g.L["unrouted"])
            c = R(cid, net, layer, amps, a, b, **kw)
            del g.L["unrouted"][n0:]
            if not c:
                continue
            ln = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c["rects"])
            pa, pb = g.target(a), g.target(b)
            man = min(abs(u[0] - v[0]) + abs(u[1] - v[1]) for u in pa for v in pb)
            g.L["corridors"].remove(c)
            cand.append((ln > fp.DETOUR[0] * man + fp.DETOUR[1] - 12.0, ln, c))
            if not cand[-1][0]:
                break
        if not cand:
            g.L["unrouted"].append(dict(id=cid, why="no free strip on %s" % " or ".join(layers)))
            return None
        c = min(cand, key=lambda t: t[:2])[2]
        g.L["corridors"].append(c)
        return c
    def small_rails(only3v3=False):
        """Supply rails as corridors of their own (review M2): the small ones early, the +3V3_AON branches after the lanes."""
        X = g.ctx()
        ispow = c6.power_pred(X)
        for n in sorted(X.netmods):
            ms = sorted(X.netmods[n])
            if len(ms) < 2 or not (c6.is_rail(n) or ispow(n)) or (n == "+3V3_AON") != only3v3:
                continue
            have = {c[e].get("module") for c in g.L["corridors"] if c5.cnet(c) == n or n in c.get("carries", []) for e in ("from", "to")} - {None}
            todo = [m for m in ms if m not in have]
            if not todo:
                continue
            hub = "mcu" if (n == "+3V3_AON") else (sorted(have)[0] if have else ms[0])
            g_have = [hub] + [m for m in have if m != hub]
            rail(g, n, todo + g_have[:1], g_have[0], width=0.3, amps=0.01, have=g_have, prefix="R_" + n.strip("+")[:8])      # 0.15 A is the whole rail (trace_widths.md line 18): entered on the trunk; a branch is entered at 0.01 A

    bank = dict(module="bar", lane="bank")
    vload = dict(module="bar", lane="vload")
    bl = next(z for z in P["bar"].lanes if z["name"] == "bank")["r"]
    # ---- 1. power, all on top
    first("PV_CONN_P", "PV_CONN_P", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", net="PV_CONN_P", ref="F201"),
          [("top", 3.25, None, "PV + from the header's pin outward round its unused pin row down into the fuse")])
    R("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", net="PV_NEG", ref="Q201"), why="PV - from the header's pin onto the reverse-polarity FET's pads")
    R("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", net="PV_POS", ref="F201") if False else dict(module="pv", port="PV_POS"), dict(module="charger", net="PV_POS"), why="protected PV + out of the PV block's upper edge into the charger's input capacitors")
    R("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", net="VBAT_SYS", ref="JP101"), dict(module="bar", net="VBAT_SYS", ref="R501"), why="charger output from the exit link at the charger's lower left corner across onto the shunt's system pad")
    R("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="in1", net="BATA_P", ref="F301"), why="battery A1 + from the header's back-row pin up onto its fuse")
    R("BANK_A1", "BAT_BANK", "top", 7.0, dict(module="in1", net="BAT_BANK", ref="Q302"), bank, why="bank node of stage 1 up onto the bank lane, over the shunt's bank pad")
    if not one:
        R("BATA2", "BATA2_P", "top", 7.0, dict(module="conn_battery2", net="BATA2_P"), dict(module="in2", net="BATA2_P", ref="F321"), why="battery A2 + (PROVISIONAL) from its header up onto its fuse")
        R("BANK_A2", "BAT_BANK", "top", 7.0, dict(module="in2", net="BAT_BANK", ref="Q322"), bank, why="bank node of stage 2 (PROVISIONAL) up onto the bank lane's far end")
    R("BAT_BANK_P1", "BAT_BANK", "top", 12.0, bank, dict(module="port1", net="BAT_BANK", ref="R401"), start_ok=lambda x, y, tx, ty: x <= bl[0] + 4.0,
      why="bank feed of port 1 on top from the bank lane's right end (at the shunt's bank pad) across to port 1's top end")
    R("BAT_BANK_P2", "BAT_BANK", "top", 12.0, bank, dict(module="port2", net="BAT_BANK", ref="R431"), start_ok=lambda x, y, tx, ty: x >= bl[2] - 4.0,
      why="bank feed of port 2 on top from the bank lane's left end across to port 2's top end")
    R("PORT1", "P1_PORT", "top", 12.0, dict(module="port1", net="P1_PORT", ref="D401"), dict(module="conn_dockR", net="P1_PORT"), why="port 1 output from its TVS end onto the dock R pin beside it")
    R("PORT2", "P2_PORT", "top", 12.0, dict(module="port2", net="P2_PORT", ref="D431"), dict(module="conn_dockL", net="P2_PORT"), why="port 2 output from its TVS end onto the dock L pin below it")
    first("VLOAD_SL", "VLOAD", fp.SL_DIRECT_A, vload, dict(module="switch", net="VLOAD", ref="Q1201"),
          [("top", w_, None, "load bus (6 A, starlink_direct.md) from the bar's load lane into the switch's right end, %.2f mm (2.4 needed: wider for the 15 mohm round trip of starlink_direct.md line 217)" % w_) for w_ in (4.0, 3.25, 2.5)])
    first("SL_VIN", "SL_VIN", fp.SL_DIRECT_A, dict(module="switch", net="SL_VIN", ref="D1201"), dict(module="conn_starlink", net="SL_VIN", ref="JP1221"),
          [("top", w_, None, "switch output (6 A) from its clamp diode at its left end up onto the isolation link's switch-side pad, %.2f mm" % w_) for w_ in (4.0, 3.25, 2.5)])
    R("VLOAD_PI", "VLOAD", "top", 2.7, vload, dict(module="pi", net="VLOAD"), width=1.0, why="load bus to the Pi regulator on top, 1.0 mm (0.8 needed), from the bar's load lane round the regulator's lower right corner onto its input capacitors")
    p5 = [d for d in g.pads("conn_pi", "+5V_PI")]
    p5x = sum(d["x"] for d in p5) / len(p5)
    first("5V_PI", "+5V_PI", 5.0, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
          [("top", w_, None, "+5V_PI from the regulator's exit lane onto BOTH +5 V pins of the header from behind, %.1f mm wide (pi_rail.md line 45: 2 mohm each way)" % w_) for w_ in (6.0, 5.0, 4.0)],
          end_ok=lambda x, y, tx, ty: abs(x - p5x) <= 0.6 and y <= ty)
    c5t = next((c for c in g.L["corridors"] if c["id"] == "5V_PI"), None)
    if c5t and c6.cres(c5t) + 0.4 > c5.PI_RAIL_MOHM:
        # the strip alone is over pi_rail.md's 2 mohm: a second copy on the bottom (trace_widths.md: "doubled on the bottom layer with via stitching"), each carrying half
        cb = first("5V_PI_B", "+5V_PI", 2.5, dict(module="pi", lane="p5"), dict(module="conn_pi", net="+5V_PI"),
                   [("bottom", w_, None, "second copy of +5V_PI on the bottom (5V_PI + 5V_PI_B in parallel: pi_rail.md line 45, 2 mohm each way), %.1f mm" % w_) for w_ in (6.0, 5.0, 4.0)], extra=dict(doubled_with="5V_PI"))
        if cb:
            c5t["doubled_with"] = "5V_PI_B"
            c5t["amps"] = 2.5
    fg.fields(g)
    # ---- 2. ground returns
    def r2(bus, **kw):
        nf, nj = len(g.L["via_fields"]), set(g.L["junctions"])
        c = fg.ret2(g, bus, **kw)
        if not c:
            del g.L["via_fields"][nf:]
            for j in set(g.L["junctions"]) - nj:
                del g.L["junctions"][j]
        return c
    r2("BATA", a=gnd("conn_battery"), why="battery A1 return into its minus pin")
    if not one:
        r2("BATA2", a=gnd("conn_battery2"), why="battery A2 return into its minus pin")
    for b in ("PV_POS", "PV_CONN_P", "PV_NEG", "VBAT_SYS", "BANK_A1", "BANK_A2", "BAT_BANK_P1", "BAT_BANK_P2", "VLOAD_SL", "VLOAD_PI"):
        r2(b)
    r2("SL_VIN", amps=12.0, why="ground return of SL_VIN beside it between ground via fields, drawn 6.25 mm wide (twice its current) for the 15 mohm round trip of starlink_direct.md line 217; the header's minus pin is a through-hole pin in the inner-1 plane")
    fp1 = fg._field(g, "G_PORT1_0", "GND", 12.0, (g.W - (g.geo["R"] + 18.0), 15.5), "ground end of the return of PORT1, below port 1 beside the dock R header's minus pin", maxd=6.0)
    if fp1:
        g.L["junctions"]["G_PORT1_0"] = [round((fp1["xb0"] + fp1["xb1"]) / 2, 2), round((fp1["yb0"] + fp1["yb1"]) / 2, 2)]
    r2("PORT1", a=dict(junction="G_PORT1_0") if fp1 else None, b=gnd("conn_dockR"))
    r2("PORT2", b=gnd("conn_dockL"))
    if any(c["id"] == "5V_PI_B" for c in g.L["corridors"]):
        # the bottom carries the second copy of the 5 V strip: the return is the inner-1 plane under both, drawn 16 mm wide (11 mm is the trace_widths.md width for 5 A inner)
        lz = next(z for z in P["pi"].lanes if z["name"] == "p5")["r"]
        gp = [d for d in g.pads("conn_pi", "GND")]
        gp = min(gp, key=lambda d: abs(d["x"] - p5x) + abs(d["y"] - p5[0]["y"]))
        f5 = fg._field(g, "G_5V_PI_0", "GND", 5.0, (lz[2] + 3.0, lz[1] - 2.0), "ground end of the return of 5V_PI at the regulator's exit", maxd=8.0)
        f6 = fg._field(g, "G_5V_PI_1", "GND", 5.0, (gp["x"], gp["y"] - 4.0), "ground end of the return of 5V_PI at the header's ground pin %s (a through-hole pin in the inner-1 plane)" % gp["n"], maxd=6.0)
        if f5 and f6:
            for k_, f_ in (("G_5V_PI_0", f5), ("G_5V_PI_1", f6)):
                g.L["junctions"][k_] = [round((f_["xb0"] + f_["xb1"]) / 2, 2), round((f_["yb0"] + f_["yb1"]) / 2, 2)]
            for w_ in (16.0, 14.0, 12.0, 11.0):
                n0 = len(g.L["unrouted"])
                if R("GND_5V_PI", "GND", "inner1", 5.0, dict(junction="G_5V_PI_0"), dict(junction="G_5V_PI_1"), width=w_, returns_for=["5V_PI", "5V_PI_B"],
                     why="ground return of 5V_PI + 5V_PI_B in the inner-1 plane under them, %.0f mm wide, between a ground via field at the regulator's exit and one at the header's ground pin (pi_rail.md line 45: 2 mohm each way)" % w_):
                    break
                if w_ != 11.0:
                    del g.L["unrouted"][n0:]
    else:
        r2("5V_PI", b=gnd("conn_pi"), why="ground return of 5V_PI into the header's ground pins (under 2 mohm, pi_rail.md line 45)")
    fg.fields(g)
    if "--power" in sys.argv:
        return
    # ---- 1a. lanes other copper would wall off
    lane = 0.5
    fg.LANE_CAND = 12
    fg.lanes(g, only={("charger", "mcu")})
    R("L_bar_charger", "I2C_A_SCL", "inner2", 0.02, dict(module="bar", net="I2C_A_SCL"), dict(module="charger", net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]),
      why="I2C_A from the bank monitor to the charger")
    pick("AON_PV", "PV_POS", ("inner2", "bottom"), 0.15, dict(module="charger", net="PV_POS"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply from the charger's PV capacitors beside it")
    pick("AON_BAT", "VBAT_SYS", ("inner2", "bottom"), 0.15, dict(module="charger", net="VBAT_SYS"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply from the charger's output corner")
    pick("5V_AM", "+5V_PI", ("inner2", "bottom"), 0.5, dict(module="pi", net="+5V_PI"), dict(module="audiomoth", net="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm")
    pick("3V3_AON", "+3V3_AON", ("inner2", "bottom"), 0.15, dict(module="aon", net="+3V3_AON"), dict(module="mcu", net="+3V3_AON"), width=lane, why="+3V3_AON trunk from the always-on supply to the MCU, 0.5 mm, 0.15 A (trace_widths.md line 18)")
    # ---- 1b. NTC chord
    if not one:
        pick("TS", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS"), dict(module="ts2", net="CHG_TS"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS"]), why="pack A1 NTC line from its header to the comparator strip beside it")
        pick("L_ts2_ntc2", "CHG_TS2_IN", ("inner2", "bottom"), 0.02, dict(module="ts2", net="CHG_TS2_IN"), dict(module="ntc2", net="CHG_TS2_IN"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS2_IN"]), via=[(g.W - g.geo["R"], 9.25)], why="pack A2 NTC line from its header along the lower edge (between the headers' pegs and pin rows) to the comparator strip")
        pick("L_ts2_charger", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ts2", net="CHG_TS"), dict(module="charger", net="CHG_TS"), width=1.0, quiet=True, extra=dict(carries=["CHG_TS", "CHG_REGN"]),
             why="NTC line and the comparator's supply REGN between the comparator strip and the charger, one lane 1.0 mm wide: 0.3 mm for REGN (a rail has a width: trace_widths.md line 18) beside the NTC track")
    else:
        pick("TS", "CHG_TS", ("inner2", "bottom"), 0.02, dict(module="ntc1", net="CHG_TS"), dict(module="charger", net="CHG_TS"), width=0.5, quiet=True, extra=dict(carries=["CHG_TS"]), why="pack A NTC line from its header to the charger's TS pin")
    small_rails()
    # ---- 3. sense lanes to the ADC side first
    south = lambda x, y, tx, ty: y <= ty - 0.2
    for cid, m, nets in (("P1_SENSE", "port1", ["PORT1_ISENSE", "PORT1_VSENSE"]), ("P2_SENSE", "port2", ["PORT2_ISENSE", "PORT2_VSENSE"]), ("L_switch_mcu", "switch", ["SL_IMON"]), ("L_slout_mcu", "conn_starlink", ["SL_VOUT_SENSE"])):
        w_ = max(0.5, math.ceil((len(nets) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
        pick(cid, nets[0], ("inner2", "bottom"), 0.02, dict(module=m, net=nets[0]), dict(module="mcu", net=nets[0], ref="U801"), width=w_, quiet=True, end_ok=south, extra=dict(carries=nets),
             why="sense lane for %s between %s and the MCU's ADC pins" % (", ".join(nets), m))
    R("USB", "MCU_USB_CONN_DP", "top", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, quiet=True,
      extra=dict(ref_layer="inner1", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair on top over the inner-1 ground from the socket's ESD array to the MCU's series resistors")
    for cid, m, hub_ in (("L_shared_mcu", "shared", "mcu"), ("L_sht_shared", "sht", "shared")):
        pick(cid, "I2C_A_SCL", ("inner2", "bottom"), 0.02, dict(module=m, net="I2C_A_SCL"), dict(module=hub_, net="I2C_A_SCL"), width=0.75, quiet=True, extra=dict(carries=["I2C_A_SCL", "I2C_A_SDA"]), why="I2C_A between %s and %s" % (m, hub_))
    if one:
        fg.LANE_NAMES.update({("ntc1", "charger"): "TS"})
    else:
        fg.LANE_NAMES.update({("ntc1", "charger"): "TS", ("ntc1", "ts2"): "TS"})
    fg.lanes(g, order=(("ts2", "ntc2"), ("pisig", "conn_pi"), ("bar", "mcu"), ("shared", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("port1", "shared"), ("port1", "mcu"), ("switch", "mcu"), ("pisig", "mcu"), ("charger", "mcu"), ("sht", "mcu")))
    small_rails(only3v3=True)
    fg.fields(g)
    # ---- 4. the inter-block signal routes are SAVED (review M2): what the channel router finds on the finished copper
    X = g.ctx()
    g.L.pop("routes", None)
    c5.check_channels(X)
    g.L["routes"] = X.routes_out
    g.L["routes_note"] = "net -> track edges [layer, cx, cy, dx, dy] and vias ['via', cx, cy, layer a, layer b] on the 2 mm channel grid of scripts/pack_checks5.py (origin = lower / right corner of the outline's bounding box); validated at check time"


def main():
    a = sys.argv[1:]
    W, H = float(a[0]), float(a[1])
    place_only = "--place" in a
    name = a[a.index("--name") + 1] if "--name" in a else None
    folder = os.path.join(fg.ROOT, "out", "tmp", "r13") if (place_only or "--tmp" in a) else None
    t = {}
    for k_ in ("wr", "strip", "gpi", "my", "chan", "pidx", "swy", "slx", "btny", "amy", "aony", "pvh", "hg"):
        if "--" + k_ in a:
            t[k_] = float(a[a.index("--" + k_) + 1])
    if "--one-pack" in a:
        t["one_pack"] = True
    g = finish(arrange(W, H, name, t), place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("wrote", os.path.relpath(f, fg.ROOT))
    return f


if __name__ == "__main__":
    main()
