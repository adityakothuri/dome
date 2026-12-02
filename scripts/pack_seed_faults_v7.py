#!/usr/bin/env python3
"""Seeded-fault run for checker version V7c (scripts/pack_checks7.py installed over the older checker files by scripts/floorplan_pack_v7.py).
  .venv/bin/python scripts/pack_seed_faults_v7.py > out/V7c_seeded_faults.txt

Part 1  one or more faults for every check that pack_checks7.py adds or replaces (flow V4, balance V4, isolation, underside), seeded into
        state/placement/layout_V7_D112.json (the only V4 arrangement on file; it does not pass, so a fault counts as CAUGHT when the named check FAILS
        with words its unseeded line did not hold, the rule of every older seeded-fault script). The underside faults start from a CONTROL: a small test
        module put under the board at a place where every rule is met; the control must pass `underside`.
Part 2  the older fault lists (rounds 5 to 14: pack_seed_faults_u2 / _r10 / _g1 / _g2) run twice, with the older checker and with V7c, on
        (a) layout_G2_192x112.json with the round-18 module set (the layout those lists were written for; the older checker passes it today except for
        `flow` and `balance`, which fail on the renamed net) and (b) layout_V7_D112.json. Every fault the older checker catches must be caught by V7c.
Each checker runs in its own interpreter (the older one never sees pack_checks7.py). One checker run takes about 2 s; nothing runs in parallel."""
import contextlib
import copy
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import pack_seed_faults as sf  # noqa: E402  (loads the module files, sets fp.MAXBAD)
import pack_checks5 as c5  # noqa: E402
import pack_checks6 as c6  # noqa: E402

MODS = sf.MODS
mod, cor = sf.mod, sf.cor
TMP = os.path.join(fp.ROOT, "out", "tmp", "v7c")
V7_LAYOUT = os.path.join(fp.ROOT, "state", "placement", "layout_V7_D112.json")
G2_LAYOUT = os.path.join(fp.ROOT, "state", "placement", "layout_G2_192x112.json")
R18_MODS = os.path.join("out", "tmp", "r19", "modules_R18")


def run(L):
    """One checker run on a copy of L: {check: (PASS | FAIL, text)} (pack_seed_faults.run, with the files kept under out/tmp/v7c)."""
    L = copy.deepcopy(L)
    L["option"] = "seedtmp"
    os.makedirs(TMP, exist_ok=True)
    path = os.path.join(TMP, "layout_seedtmp.json")
    json.dump(L, open(path, "w"))
    fp.OUT = TMP
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fp.check(path, MODS)
    out = {}
    for ln in buf.getvalue().splitlines():
        for st in ("PASS", "FAIL"):
            k = ln.find(" " + st + " ")
            if 0 < k <= 12 and ln[:k].strip() and not ln.startswith(" "):
                out[ln[:k].strip()] = (st, ln[k + 6:].strip())
    for f in (path, os.path.join(TMP, "floorplan_seedtmp.svg")):
        if os.path.exists(f):
            os.remove(f)
    return out


def fails(r):
    return sorted(k for k, v in r.items() if v[0] == "FAIL")


# ---------------------------------------------------------------- part 1: the V4 faults
def narrow(L, cid, w):
    for r in cor(L, cid)["rects"]:
        if r["flow"] == "x":
            m = (r["yb0"] + r["yb1"]) / 2
            r.update(yb0=m - w / 2, yb1=m + w / 2)
        else:
            m = (r["xb0"] + r["xb1"]) / 2
            r.update(xb0=m - w / 2, xb1=m + w / 2)
    cor(L, cid)["width_mm"] = w


def test_module():
    """A small module for the underside faults: 0402 resistor (0.4 mm), 0603 capacitor (0.9 mm), SOT-23-6 IC (1.45 mm). Courtyards as the module files give
    them for these packages (b03_iso.json: R314, C306, U302). The resistor's courtyard starts on the box's x = 0 edge, the capacitor's ends on x = w."""
    def part(ref, kind, h, x, y, cw, cl, pads):
        return dict(ref=ref, kind=kind, h=h, x=x, y=y, rot=0, courtyard_w=cw, courtyard_l=cl, w=cw - 0.5, l=cl - 0.5, dnp=False, side="top",
                    pads=[dict(n=n, net=net, x=x + dx, y=y + dy, w=pw, h=ph, th=False) for n, net, dx, dy, pw, ph in pads])
    return dict(module="seed_under", block="SEED", title="seeded-fault test module (not a design module)", variant_group=None, variant=None, instances=None,
                bounding_box=dict(w=6.0, h=6.0), max_height=dict(mm=1.45, part="U9901", over_9mm=[]), ports=[], keepouts=[], extra_checks={}, hot_loops=[],
                parts=[part("R9901", "R0402", 0.4, 0.93, 0.47, 1.86, 0.94, [("1", "SEED_A", -0.5, 0, 0.64, 0.54), ("2", "SEED_B", 0.5, 0, 0.64, 0.54)]),
                       part("C9901", "C0603", 0.9, 4.52, 0.73, 2.96, 1.46, [("1", "SEED_B", -0.8, 0, 0.9, 0.95), ("2", "GND", 0.8, 0, 0.9, 0.95)]),
                       part("U9901", "SOT23_5", 1.45, 3.0, 4.0, 4.1, 3.4, [("1", "SEED_A", -1.3, -0.95, 1.325, 0.6), ("2", "GND", -1.3, 0, 1.325, 0.6), ("3", "SEED_B", -1.3, 0.95, 1.325, 0.6)])])


def wall_module(length):
    """A row of 0402 resistors `length` mm long (passives, 0.4 mm): the fault that cuts the bottom ground fill of a leg without breaking any other underside rule."""
    n = int(length / 1.86)
    pt = length / n      # pitch = courtyard width (1.89 mm for the 0402's 1.86): the courtyards abut and the row is exactly `length` long
    return dict(module="seed_wall", block="SEED", title="seeded-fault test module (a row of 0402 resistors)", variant_group=None, variant=None, instances=None,
                bounding_box=dict(w=length, h=0.94), max_height=dict(mm=0.4, part="R9801", over_9mm=[]), ports=[], keepouts=[], extra_checks={}, hot_loops=[],
                parts=[dict(ref="R%d" % (9801 + k), kind="R0402", h=0.4, x=pt / 2 + pt * k, y=0.47, rot=0, courtyard_w=pt, courtyard_l=0.94, w=1.0, l=0.5, dnp=False, side="top",
                            pads=[dict(n="1", net="SEED_W%d" % k, x=pt / 2 - 0.5 + pt * k, y=0.47, w=0.64, h=0.54, th=False), dict(n="2", net="SEED_W%d" % (k + 1), x=pt / 2 + 0.5 + pt * k, y=0.47, w=0.64, h=0.54, th=False)])
                       for k in range(n)])


def place_under(L, xb, yb, module="seed_under", pid="seed_u", side="bottom"):
    L["modules"] = [m for m in L["modules"] if m["id"] != pid] + [dict(id=pid, module=module, xb=round(xb, 3), yb=round(yb, 3), rot=0, side=side)]
    L["one_sided"] = False


def free_spots(L, w, h, region):
    """Places (xb, yb) for a w x h box under the board that meet every underside rule on paper: used to find the control position. region = (x0, y0, x1, y1)."""
    import outline
    import pack_checks7 as c7
    O = outline.load(L)
    T = c7.under_table()
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L["modules"] if pl["module"] in MODS}
    X = c5.Ctx(L, P, L["board"]["w"], L["board"]["h"], O)
    obst = [c5.rr(k) for c in X.cor if c5.clayer(c) in ("bottom", "inner2") for k in c["rects"]]
    obst += [z["r"] for z in c6.lanes_of(X) if z["layer"] == "bottom"]
    obst += [c5.infl(d["r"], 1.0) for p, q, d in X.pads if d["th"]]
    obst += [c5.infl(q["body"], 1.5) for p, q in X.parts if re.match(r"L\d", q["ref"])]
    obst += [c5.infl(d["r"], 1.5) for p, q, d in X.pads if d["net"] in X.switch_nets]
    obst += [c5.infl(tuple(z["rect"]), 1.5) for z in T["low_zones"]]
    obst += [(s["xb"] - 9.5, s["yb"] - 9.5, s["xb"] + 9.5, s["yb"] + 9.5) for s in L["screws"]] + [(s["xb"] - 3, s["yb"] - 3, s["xb"] + 3, s["yb"] + 3) for s in L["rests"]]
    for hl_p in P.values():
        for hl in hl_p.mod.get("hot_loops") or []:
            qs = [q for q in hl_p.parts if q["ref0"] in hl["parts"]]
            if qs:
                obst.append(c5.infl((min(q["body"][0] for q in qs), min(q["body"][1] for q in qs), max(q["body"][2] for q in qs), max(q["body"][3] for q in qs)), 1.5))
    if "U1001" in X.byref:
        q = X.byref["U1001"][1]
        obst.append((q["cx"] - 9, q["cy"] - 9, q["cx"] + 9, q["cy"] + 9))
    out = []
    y = region[1]
    while y + h <= region[3]:
        x = region[0]
        while x + w <= region[2]:
            b = (x, y, x + w, y + h)
            if O.rect_inside(b, 1.5) and not any(c5.ov(b, o) for o in obst):
                out.append((x, y))
            x += 2.0
        y += 2.0
    return out


def v4_faults(L0, base):
    import pack_checks7 as c7
    P = {pl["id"]: fp.Placed(pl, MODS[pl["module"]]) for pl in L0["modules"]}
    F = []

    def f(check, words, what, fn, undo=None):
        F.append((check, words, what, fn, undo))
    ids = {c["id"] for c in L0["corridors"]}
    # ---------------- isolation / flow: a pack node routed straight to the bank, skipping its cell
    stage = next(c for c in L0["corridors"] if c5.cnet(c) == "PK_A1" and c["from"].get("module") == "in1")["id"]

    def skip_cell(L):
        c = cor(L, stage)
        c["net"] = "BAT_BANK"
        c["from"] = dict(c["from"], net="BAT_BANK")
        c["to"] = dict(module="bar", lane="bank")
    f("isolation", "%s (BAT_BANK) is joined to PK_A1" % stage, "SKIP THE CELL: the strip from stage 1's output FET (pack node PK_A1) re-entered as BAT_BANK copper and sent to the bank bar's lane, as the layouts before V4 had it (the cell of A1 is by-passed)", skip_cell)
    f("flow", "no run of PK_A1 strips joins in1 and isoA1", "SKIP THE CELL, as `flow` sees it: no pack-node bus reaches the cell of A1 any more", skip_cell)
    f("balance", "pack A1: no run of PK_A1 strips joins in1 and isoA1", "SKIP THE CELL, as `balance` sees it", skip_cell)
    lane = next(z for z in P["bar"].lanes if z["name"] == "bank" and z["layer"] == "top")["r"]

    def onto_lane(L):
        c = cor(L, stage)
        last = c5.rr(c["rects"][-1])
        cx = (last[0] + last[2]) / 2
        c["rects"].append(dict(xb0=round(cx - 1.5, 2), yb0=round(min(last[1], lane[1]), 2), xb1=round(cx + 1.5, 2), yb1=round(max(last[3], lane[1] + 1.0), 2), flow="y"))
        c["rects"].append(dict(xb0=round(min(cx - 1.5, lane[0] + 1.0), 2), yb0=round(lane[1], 2), xb1=round(max(cx + 1.5, lane[0] + 4.0), 2), yb1=round(lane[1] + 1.0, 2), flow="x"))
    f("isolation", "lies on / touches the lane 'bank' of bar", "SKIP THE CELL, second form: the pack-node strip of A1 (still entered as PK_A1) drawn on past its cell onto the bank bar's BAT_BANK lane", onto_lane)

    def by_junction(L):
        c = cor(L, stage)
        last = c5.rr(c["rects"][-1])
        L.setdefault("junctions", {})["J_SEED"] = [round((last[0] + last[2]) / 2, 2), round((last[1] + last[3]) / 2, 2)]
        c["to"] = dict(junction="J_SEED")
        L["corridors"].append(dict(id="SEED_BANK", net="BAT_BANK", layer="bottom", amps=7.0, width_mm=3.0, rects=[dict(xb0=last[0], yb0=last[1], xb1=last[2], yb1=last[3], flow=c["rects"][-1]["flow"])],
                                   **{"from": dict(junction="J_SEED"), "to": dict(module="bar", lane="bank")}))
    f("isolation", "it shares the junction J_SEED", "SKIP THE CELL, third form: the pack-node strip of A1 ended on a junction (a via) from which a BAT_BANK strip on the bottom leaves for the bank bar", by_junction)
    f("isolation", "its diode FET Q305 is not placed", "CELL REMOVED: the isolation cell of A1 taken off the board", lambda L: L.__setitem__("modules", [m for m in L["modules"] if m["id"] != "isoA1"]))
    f("flow", "chain 'pack A1 to the Pi': no series path from BATA1_P to +5V_PI through the FITTED parts", "CELL REMOVED, as `flow` sees it: with the cell gone the only parts left between PK_A1 and the bank are not-fitted links, which are no path",
      lambda L: L.__setitem__("modules", [m for m in L["modules"] if m["id"] != "isoA1"]))
    q305 = [m for m in MODS["b03_iso"]["parts"] if m["ref"] in ("Q305", "Q306")]
    f("isolation", "its diode FET Q305 is marked not fitted", "CELL NOT FITTED: both discharge FETs of the A cells marked `dnp` in the module file (the fallback link JP302 beside them is not fitted either: it may not become the path)",
      lambda L: [m.update(dnp=True) for m in q305], lambda: [m.update(dnp=False) for m in q305])
    f("balance", "pack A1: its path to the bank node does not pass a discharge diode FET of the pack", "CELL NOT FITTED, as `balance` sees it: the only fitted path left from PK_A1 to the bank runs backwards through its charge diode, the charger rail and a dock's cell (the older derivation would have followed the not-fitted link JP302 and said nothing)",
      lambda L: [m.update(dnp=True) for m in q305], lambda: [m.update(dnp=False) for m in q305])
    pin = c7.netlist()["pin"]
    keys = [k for k, v in pin.items() if v == "BATA1_P"]
    f("isolation", "header J301 has no pin on net BATA1_P", "NETLIST RENAME: the net BATA1_P renamed BATAX_P in the netlist the checker reads (what happened to BATA_P on 2 Dec): the pack table must fail by name",
      lambda L: [pin.__setitem__(k, "BATAX_P") for k in keys], lambda: [pin.__setitem__(k, "BATA1_P") for k in keys])
    # ---------------- flow: CHG_BUS
    for cid, pk, m_ in (("CHG_BUS_A1", "pack A1", "isoA1"), ("CHG_BUS_P1", "dock R pack", "isoP1")):
        if cid in ids:
            f("flow", "chain 'PV to %s': no run of CHG_BUS strips joins charger and %s" % (pk, m_), "CHG_BUS MISSING TO ONE PACK: the charger-rail strip %s to the cell of %s deleted" % (cid, pk),
              lambda L, cid=cid: L.__setitem__("corridors", [c for c in L["corridors"] if c["id"] != cid]))
    f("flow", "bus CHG_BUS_A1 (CHG_BUS) is 1.50 mm wide at its narrowest", "STARVED CHG_BUS: the charger-rail strip to the cell of A1 narrowed to 1.5 mm, still entered at 8.5 A", lambda L: narrow(L, "CHG_BUS_A1", 1.5))
    f("corridors", "CHG_BUS_A1 rect 0 is 1.50 mm wide", "STARVED CHG_BUS, as the older `corridors` width test sees it", lambda L: narrow(L, "CHG_BUS_A1", 1.5))

    def starve_entry(L):
        narrow(L, "CHG_BUS_R", 2.0)
        cor(L, "CHG_BUS_R")["amps"] = 4.0
    f("flow", "bus CHG_BUS_R (CHG_BUS) is entered at 4.0 A", "STARVED CHG_BUS, second form: the charger's output strip entered at 4.0 A and drawn 2.0 mm wide (the older width test follows the entered current and passes it)", starve_entry)
    f("flow", "bus CHG_BUS_R (CHG_BUS) is 2.00 mm wide at its narrowest", "STARVED CHG_BUS, second form: its width against the design current", starve_entry)
    import pack_seed_faults_g2 as g2
    f("flow", "charger rail to dock R pack (all CHG_BUS bus copper from JP101 to its charge diode) is", "CHG_BUS BUDGET: the charger-rail strip to the dock R cell made about 60 mm longer by a detour (both ends kept): over the 30 mm target",
      lambda L: g2.detour(L, "CHG_BUS_P1", 60.0))

    def grown(what):      # the resistance printed after `what` must be at least 1 mohm more than in the unseeded line
        def test(msg, base_msg):
            a, b = re.search(re.escape(what) + r" is ([\d.]+) mohm", msg), re.search(re.escape(what) + r" is ([\d.]+) mohm", base_msg)
            return bool(a) and (not b or float(a.group(1)) > float(b.group(1)) + 1.0)
        return test
    f("flow", grown("pack A1: pack node bus + bank branch (BAT_BANK + PK_A1)"), "NODE + BANK BUDGET: the bank branch of A1 (BANKL_A1) made about 60 mm longer by a detour: pack node bus + bank branch together further over their one 30 mm target (the unseeded layout is already over it; caught = the printed figure grows)",
      lambda L: g2.detour(L, "BANKL_A1", 60.0))
    # ---------------- balance
    f("balance", "worst A-pack share", "BALANCE, two A packs: the pack-node strip of A2 narrowed to 0.05 mm (A2 then takes too little, A1 over 64 %)", lambda L: narrow(L, "BANK_A2", 0.05))

    def starve3(L):
        for cid in ("BANK_A2", "PORT1", "PORT2"):
            narrow(L, cid, 0.05)
    f("balance", "four sources: worst share of pack A1", "BALANCE, four sources: the pack-node strip of A2 and both dock port strips narrowed to 0.05 mm (three sources throttled; A1 then carries over 64 % with all four on the bank)", starve3)
    f("balance", "J431 is not placed", "BALANCE: the dock L header taken off the board (the netlist has four pack inputs)", lambda L: L.__setitem__("modules", [m for m in L["modules"] if m["id"] != "conn_dockL"]))
    return F


def underside_faults(L0, base):
    """(control layout or None, text, faults). Every fault starts from the control."""
    MODS["seed_under"] = test_module()
    H = L0["board"]["h"]
    spots = [s for s in free_spots(L0, 6.0, 6.0, (0.0, 44.0, 174.0, H - 9.0))] + free_spots(L0, 6.0, 6.0, (0.0, 4.0, 174.0, 44.0))
    ctl, txt = None, "no place found"
    for n, (x, y) in enumerate(spots[:40]):
        Lc = copy.deepcopy(L0)
        place_under(Lc, x, y)
        r = run(Lc)
        if r.get("underside", ("?",))[0] == "PASS" and r.get("under", ("?",))[0] == "PASS" and fails(r) == fails(base):
            ctl, txt = Lc, "test module (R9901 0.4 mm, C9901 0.9 mm, U9901 1.45 mm; 6 x 6 mm) under the board at Xb %.1f..%.1f, Yb %.1f..%.1f (candidate %d of %d): `underside` %s; `under` %s; failing checks the same as unseeded" % (
                x, x + 6, y, y + 6, n + 1, len(spots), r["underside"][0] + " (" + r["underside"][1][:230] + ")", r["under"][0] + " (" + r["under"][1][:130] + ")")
            break
    if ctl is None:
        return None, txt, []
    cx, cy = mod(ctl, "seed_u")["xb"], mod(ctl, "seed_u")["yb"]
    F = []

    def f(check, words, what, fn, undo=None):
        F.append((check, words, what, fn, undo))
    tm = MODS["seed_under"]
    u = next(m for m in tm["parts"] if m["ref"] == "U9901")
    f("underside", "U9901 (seed_u, underside) is 2.00 mm tall", "UNDERSIDE: the IC of the test module entered 2.0 mm tall in the module file (limit 1.5)", lambda L: (u.update(h=2.0), tm["max_height"].update(mm=2.0)), lambda: (u.update(h=1.45), tm["max_height"].update(mm=1.45)))
    s = next(s_ for s_ in L0["screws"] if s_["id"] == "S13")
    for dist in (3.0, 4.5):
        f("underside", "R9901 (seed_u, underside) is %.2f mm from the centre of post S13" % dist,
          "UNDERSIDE: the test module moved so that its resistor's courtyard is %.1f mm from the centre of post S13 (limit 5.0%s)" % (dist, "; the older rules ask 3.5 mm for a part and 4.0 mm for the box: this one they pass" if dist > 4.0 else ""),
          lambda L, dist=dist: place_under(L, s["xb"] + dist, s["yb"] - 0.47))
    f("posts", "the under-board box of seed_u", "UNDERSIDE, older rule still alive: the same module 3.0 mm from the post centre, as `posts` sees its box", lambda L: place_under(L, s["xb"] + 3.0, s["yb"] - 0.47))
    f("underside", "U9901 (seed_u, underside, SOT23_5) is on a leg", "UNDERSIDE: the test module (it holds an IC) moved under the left leg (Xb 165, Yb -30): leg undersides take passives only", lambda L: place_under(L, 165.0, -30.0))
    f("underside", "R9901 (seed_u, underside) stands in Yb 0..3 along the lower edge", "UNDERSIDE: the test module moved to Yb 1.5 (its resistor in the Yb 0..3 strip along the lower edge)", lambda L: place_under(L, 100.0, 1.5))
    bb = next((c for c in L0["corridors"] if c5.clayer(c) == "bottom" and c5.cnet(c) != "GND" and c.get("amps", 0) >= 1.0), None)
    if bb:
        k = max(bb["rects"], key=lambda r: (r["xb1"] - r["xb0"]) * (r["yb1"] - r["yb0"]))
        f("underside", "sits on the bottom-layer bus %s" % bb["id"], "UNDERSIDE: the test module moved onto the bottom-layer bus %s (%s, %.1f A)" % (bb["id"], c5.cnet(bb), bb["amps"]),
          lambda L: place_under(L, (k["xb0"] + k["xb1"]) / 2 - 3.0, (k["yb0"] + k["yb1"]) / 2 - 3.0))
    gr = next((c for c in L0["corridors"] if c5.clayer(c) == "bottom" and c5.cnet(c) == "GND" and c.get("returns_for")), None)
    if gr:
        k2 = max(gr["rects"], key=lambda r: (r["xb1"] - r["xb0"]) * (r["yb1"] - r["yb0"]))
        f("underside", "sits on the bottom ground-return strip %s" % gr["id"], "UNDERSIDE: the test module moved onto the bottom ground-return strip %s (return of %s)" % (gr["id"], ", ".join(gr["returns_for"])),
          lambda L: place_under(L, (k2["xb0"] + k2["xb1"]) / 2 - 3.0, (k2["yb0"] + k2["yb1"]) / 2 - 3.0))
    MODS["seed_wall"] = wall_module(41.5)
    wall = None
    for wx, leg in ((-15.25, "right"), (147.75, "left")):      # the first place across a leg where the row breaks no other underside rule
        for wy in (-20.0, -25.0, -30.0, -35.0, -40.0, -45.0):
            Lw = copy.deepcopy(ctl)
            place_under(Lw, wx, wy, module="seed_wall", pid="seed_w")
            msg = run(Lw).get("underside", ("?", ""))[1]
            if "cut the bottom ground fill" in msg and "seed_w, underside" not in msg:
                wall = (wx, wy, leg)
                break
        if wall:
            break
    if wall:
        f("underside", "the underside parts cut the bottom ground fill into", "UNDERSIDE: a row of 22 resistors (passives, 0.4 mm) put under the %s leg from edge to edge at Yb %.0f: every other underside rule is met, the bottom ground fill of the leg is cut in two" % (wall[2], wall[1]),
          lambda L: place_under(L, wall[0], wall[1], module="seed_wall", pid="seed_w"))
    else:
        f("underside", "the underside parts cut the bottom ground fill into", "UNDERSIDE: a row of 22 resistors across the left leg at Yb -30 (no place found where it breaks no other underside rule; this one also sits on bottom copper)",
          lambda L: place_under(L, 147.75, -30.0, module="seed_wall", pid="seed_w"))
    z = (170.8, 27.5, 174.0, 33.5)
    f("underside", "C9901 (seed_u, underside) is 0.50 mm from the 2.1 mm zone 'AudioMoth strain relief'", "UNDERSIDE: the test module moved so that its capacitor's courtyard is 0.5 mm from the AudioMoth strain-relief zone (1.0 needed)",
      lambda L: place_under(L, z[0] - 0.5 - 6.0, 30.0 - 0.73))
    f("under", "one-sided option has underside boxes", "UNDERSIDE, older rule still alive: the control with the layout's `one_sided` flag left true", lambda L: L.update(one_sided=True))
    f("underside", "its module file marks U9901 as side != top", "UNDERSIDE: the test module's IC marked `side: bottom` inside the module file (the checker places whole modules on one side)",
      lambda L: u.update(side="bottom"), lambda: u.update(side="top"))
    l101 = next((q for p_ in [fp.Placed(pl, MODS[pl["module"]]) for pl in L0["modules"] if pl["id"] == "charger"] for q in p_.parts if q["ref"] == "L101"), None)
    if l101:
        f("under parts", "seed_u sits under the inductor L101", "UNDERSIDE, older rule still alive: the test module put directly under the charger's inductor L101", lambda L: place_under(L, l101["cx"] - 3.0, l101["cy"] - 3.0))
    return ctl, txt, F


def judge(st, msg, words, base_msg):
    if st != "FAIL":
        return False
    if callable(words):
        return words(msg, base_msg)
    return words in msg and words not in base_msg


def part1():
    import pack_checks7 as c7
    c7.install()
    L0 = json.load(open(V7_LAYOUT))
    base = run(L0)
    print("PART 1: faults for the checks pack_checks7.py adds or replaces, seeded into %s; checker %s" % (os.path.relpath(V7_LAYOUT, fp.ROOT), c7.VERSION))
    print("unseeded: %d checks, FAIL: %s" % (len(base), ", ".join(fails(base)) or "none"))
    print("%-12s %-8s %s" % ("check", "result", "fault -> what the check then says"))
    caught = n = 0

    def go(F, start):
        nonlocal caught, n
        for check, words, what, fn, undo in F:
            L = copy.deepcopy(start)
            n += 1
            try:
                fn(L)
                r = run(L)
                st, msg = r.get(check, ("?", "check did not run"))
            except Exception as ex:
                st, msg = "ERROR", "%s: %s" % (type(ex).__name__, ex)
            finally:
                if undo:
                    undo()
            hit = judge(st, msg, words, base.get(check, ("", ""))[1])
            caught += hit
            k = msg.find(words) if isinstance(words, str) else max(0, msg.find("pack node bus + bank branch"))
            print("%-12s %-8s %s -> %s" % (check, "CAUGHT" if hit else "MISSED", what, ("..." + msg[max(0, k - 60):k + 260] + "...") if k >= 0 else "[%s] %s" % (st, msg[:200])))
    print("-- flow V4, balance V4, isolation")
    go(v4_faults(L0, base), L0)
    print("-- underside (CAD_SYNC exchange 75, state/placement/underside_V6.json)")
    ctl, txt, F = underside_faults(L0, base)
    print("%-12s %-8s %s" % ("underside", "CONTROL" if ctl else "NO CTRL", txt))
    if ctl:
        go(F, ctl)
    print("PART 1: %d of %d seeded faults caught" % (caught, n))
    return caught == n and ctl is not None


# ---------------------------------------------------------------- part 2: the older lists, older checker against V7c
V4_WORDS = {      # an older fault whose expected words name a chain that V7c replaced (pack_checks7.py: "battery A to dock R / L" is no chain any more): the words V7c must say instead
    "chain 'battery A2 to dock R': no corridor of BAT_BANK": "chain 'pack A2 to Starlink': no run of BAT_BANK strips joins in2 and bar",
}


def old_lists(path, checker, out_json):
    """Child process: run the fault lists of rounds 5 to 14 on `path` with one checker; write [{list, check, what, status, text}] to out_json."""
    import pack_seed_faults_g1 as sg
    import pack_seed_faults_g2 as g2
    import pack_seed_faults_r10 as s10
    import pack_seed_faults_u2 as s2
    if checker == "v7":
        import pack_checks7 as c7
        c7.install()
    L0 = json.load(open(path))
    base = run(L0)
    rec = [dict(list="", check="", what="UNSEEDED", status="", text="FAIL: " + (", ".join(fails(base)) or "none"), n=len(base))]
    lists = []
    for title, mk in (("rounds 5 to 9 (pack_seed_faults_u2.py)", lambda: [(c, w, t, fn, None, True) for c, w, t, fn, *rest in [tuple(x) for x in s2.faults(L0)] if (rest[0] if rest else True)]),
                      ("round 10 (pack_seed_faults_r10.py)", lambda: [(c, w, t, fn, None, need) for c, w, t, fn, need in s10.faults(L0)]),
                      ("round 11 (pack_seed_faults_g1.py)", lambda: [(c, w, t, fn, None, True) for c, w, t, fn in sg.faults(L0)]),
                      ("round 13 (pack_seed_faults_g2.py)", lambda: [(c, w, t, fn, undo, True) for c, w, t, fn, undo in g2.faults(L0)]),
                      ("round 14 (pack_seed_faults_g2.py faults14)", lambda: [(c, w, t, fn, undo, True) for c, w, t, fn, undo in g2.faults14(L0, base)])):
        try:
            lists.append((title, mk()))
        except Exception as ex:
            rec.append(dict(list=title, check="", what="LIST", status="NOT BUILT", text="the list could not be built on this layout (%s: %s)" % (type(ex).__name__, str(ex)[:120])))
    for title, fl in lists:
        for check, words, what, fn, undo, need in fl:
            if g2.replaced(what):
                rec.append(dict(list=title, check=check, what=what, status="REPLACED", text="replaced in round 14"))
                continue
            if what in sg.NOT_APPLICABLE:
                rec.append(dict(list=title, check=check, what=what, status="NOT APPLICABLE", text=sg.NOT_APPLICABLE[what]))
                continue
            if not need or fn is None:
                rec.append(dict(list=title, check=check, what=what, status="SKIPPED", text="nothing to seed this fault into"))
                continue
            L = copy.deepcopy(L0)
            try:
                fn(L)
                st, msg = run(L).get(check, ("?", "check did not run"))
            except Exception as ex:
                st, msg = "ERROR", "%s: %s" % (type(ex).__name__, ex)
            finally:
                if undo:
                    undo()
            hit = st == "FAIL" and words in msg and words not in base.get(check, ("", ""))[1]
            status = "CAUGHT" if hit else ("ERROR" if st == "ERROR" else "MISSED")
            if checker == "v7" and not hit and words in V4_WORDS:
                words = V4_WORDS[words]
                if st == "FAIL" and words in msg and words not in base.get(check, ("", ""))[1]:
                    status = "CAUGHT (V4 name)"
            k = msg.find(words)
            rec.append(dict(list=title, check=check, what=what, status=status, text=(msg[max(0, k - 40):k + 120] if k >= 0 else "[%s] %s" % (st, msg[:140]))))
    json.dump(rec, open(out_json, "w"), indent=1)


def part2():
    os.makedirs(TMP, exist_ok=True)
    ok = True
    for label, path, mods in (("(a) layout_G2_192x112.json with the round-18 module set (%s)" % R18_MODS, G2_LAYOUT, R18_MODS), ("(b) layout_V7_D112.json with the module files of today", V7_LAYOUT, None)):
        res = {}
        for checker in ("old", "v7"):
            out = os.path.join(TMP, "oldlists_%s_%s.json" % (os.path.basename(path)[7:-5], checker))
            env = dict(os.environ, PACK_MAXBAD="999999")
            env.pop("PACK_MODS", None)
            if mods:
                env["PACK_MODS"] = mods
            p = subprocess.run([sys.executable, os.path.abspath(__file__), "--oldlists", path, checker, out], cwd=fp.ROOT, env=env, capture_output=True, text=True)
            if p.returncode != 0:
                print("PART 2 %s, checker %s: the run failed: %s" % (label, checker, p.stderr[-400:]))
                ok = False
                continue
            res[checker] = json.load(open(out))
        if len(res) != 2:
            continue
        o, v = res["old"], res["v7"]
        print("\nPART 2 %s" % label)
        print("  unseeded, older checker: %d checks, %s" % (o[0]["n"], o[0]["text"]))
        print("  unseeded, V7c:           %d checks, %s" % (v[0]["n"], v[0]["text"]))
        vd = {(r["list"], r["check"], r["what"]): r for r in v[1:]}
        cnt = {}
        print("  %-12s %-15s %-15s %s" % ("check", "older checker", "V7c", "fault"))
        for r in o[1:]:
            w = vd.get((r["list"], r["check"], r["what"]), dict(status="NOT RUN", text=""))
            cnt[(r["status"], w["status"])] = cnt.get((r["status"], w["status"]), 0) + 1
            flag = ""
            if r["status"] == "CAUGHT" and not w["status"].startswith("CAUGHT"):
                flag = "   <== caught by the older checker, NOT by V7c: %s" % w["text"][:200]
                ok = False
            print("  %-12s %-15s %-15s %s%s" % (r["check"], r["status"], w["status"], r["what"][:150], flag))
        extra = [k for k in vd if k not in {(r["list"], r["check"], r["what"]) for r in o[1:]}]
        for k in extra:
            print("  %-12s %-15s %-15s %s" % (k[1], "NOT RUN", vd[k]["status"], k[2][:150]))
        print("  counts (older checker, V7c): %s" % "; ".join("%s / %s: %d" % (a, b, n) for (a, b), n in sorted(cnt.items())))
        both = sum(n for (a, b), n in cnt.items() if a == "CAUGHT" and b.startswith("CAUGHT"))
        lost = sum(n for (a, b), n in cnt.items() if a == "CAUGHT" and not b.startswith("CAUGHT"))
        for k_, v_ in V4_WORDS.items():
            if any(b == "CAUGHT (V4 name)" for (a, b) in cnt):
                print("  CAUGHT (V4 name): the older words \"%s\" name a chain V7c no longer has; V7c says \"%s\"" % (k_, v_))
        print("  caught by the older checker: %d; of these caught by V7c: %d; lost: %d" % (both + lost, both, lost))
    return ok


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--oldlists":
        old_lists(sys.argv[2], sys.argv[3], sys.argv[4])
        return 0
    print("SEEDED FAULTS, checker version V7c (scripts/pack_seed_faults_v7.py), 2 Dec 2026\n")
    if os.environ.get("PACK_MODS"):
        print("PACK_MODS is set: part 1 needs the module files of today; unset it")
        return 2
    ok1 = part1() if "--part2" not in sys.argv else True
    ok2 = part2() if "--part1" not in sys.argv else True
    print("\nRESULT: part 1 %s; part 2 %s" % ("every fault caught" if ok1 else "NOT every fault caught", "no fault the older checker catches is lost" if ok2 else "FAULTS LOST or a run failed"))
    return 0 if ok1 and ok2 else 1


if __name__ == "__main__":
    sys.exit(main())
