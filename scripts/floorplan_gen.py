#!/usr/bin/env python3
"""Generator of the fourth-round packings: state/placement/layout_R4.json and layout_R4_min.json. Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen.py              # write both layouts, then run scripts/floorplan_pack.py on them
  .venv/bin/python scripts/floorplan_gen.py --try 92     # write the same arrangements at another depth to a scratch folder (out/tmp), for the depth report
  .venv/bin/python scripts/floorplan_gen.py --try 97 --outline state/placement/outline_R97.json   # round 7: R5_min on an outline FILE (proof that the
                                                         # polygon raster / router / rests / bosses give the same layout on the rectangle)
Round 7 (30 Nov 2026): raster, router, rests, bosses and lid steps work on the outline of scripts/outline.py (band + legs); the U1 arrangements are in
scripts/floorplan_gen_u1.py, which uses the Gen class of this file.

What is typed in here is the ARRANGEMENT (which module stands where, turned how) and the list of buses with their layer and width.
Everything else is computed from the module files: port and pad positions (scripts/floorplan_pack.Placed), the bus rectangles (a maze router on a
0.25 mm grid that keeps to the same rules floorplan_pack.py tests: boxes, screws, rests, through-hole pads and courtyards, lid blocks, thermal-pad ICs,
the Pi buck's bottom copper, the coin cell's path, the outline), the ground returns, rests, lid bosses, pedestals and both sets of lid blocks.
Widths: state/calcs/trace_widths.md through floorplan_pack.width_for (IPC-2221, 20 C). The router is NOT a route: it proves that a strip of the
stated width exists; the rectangles are corridors for the floorplan only.
"""
import heapq
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_pack as fp  # noqa: E402
import outline  # noqa: E402
import pack_checks5 as c5  # noqa: E402

ROOT = fp.ROOT
MODS = fp.load_modules()
W = fp.BOARD_W
G = 0.25          # raster cell, mm
STEP = 1          # router node pitch in cells (0.25 mm)
TURN = 6.0        # cost of a bend, mm (keeps the corridors to a few rectangles)


_MASK = {}


def edge_mask(O, e):
    """Rows of the raster with 1 where copper may NOT be: off the board or closer than e to the outline (round 7: any outline of disjoint rectangles).
    A cell is free if the cell grown by e lies on the board; on a plain rectangle this is the four edge strips of rounds 4 to 6."""
    key = (tuple(O.rects), e)
    if key in _MASK:
        return _MASK[key]
    bx0, by0, bx1, by1 = O.bbox
    nx, ny = int(round((bx1 - bx0) / G)), int(round((by1 - by0) / G))
    ys = sorted({r[1] for r in O.rects} | {r[3] for r in O.rects})

    def spans(ya, yb):       # x intervals covered by the board over the whole of ya..yb
        out = None
        for a, b in zip(ys, ys[1:]):
            if b <= ya + 1e-9 or a >= yb - 1e-9:
                continue
            iv = sorted((r[0], r[2]) for r in O.rects if r[1] <= a + 1e-9 and r[3] >= b - 1e-9)
            m = []
            for lo, hi in iv:
                if m and lo <= m[-1][1] + 1e-9:
                    m[-1][1] = max(m[-1][1], hi)
                else:
                    m.append([lo, hi])
            if out is None:
                out = m
            else:
                out = [[max(p[0], q[0]), min(p[1], q[1])] for p in out for q in m if min(p[1], q[1]) > max(p[0], q[0])]
        return out or []
    rows = []
    for iy in range(ny):
        y = by0 + iy * G
        row = bytearray(b"\x01" * nx)
        if y - e >= ys[0] - 1e-9 and y + G + e <= ys[-1] + 1e-9:
            for lo, hi in spans(y - e, y + G + e):
                a = max(0, int(math.ceil((lo + e - bx0) / G - 1e-6)))
                b = min(nx, int(math.floor((hi - e - bx0) / G + 1e-6)))
                if b > a:
                    row[a:b] = bytes(b - a)
        rows.append(row)
    _MASK[key] = rows
    return rows


class Raster:
    def __init__(self, O, e=None):
        self.x0, self.y0, self.x1, self.y1 = O.bbox
        self.nx, self.ny = int(round((self.x1 - self.x0) / G)), int(round((self.y1 - self.y0) / G))
        self.c = [bytearray(r) for r in edge_mask(O, e)] if e is not None else [bytearray(self.nx) for _ in range(self.ny)]
        self.S = None

    def rect(self, r, infl=0.0):
        x0 = max(0, int(math.floor((r[0] - infl - self.x0) / G + 1e-6)))
        x1 = min(self.nx, int(math.ceil((r[2] + infl - self.x0) / G - 1e-6)))
        y0 = max(0, int(math.floor((r[1] - infl - self.y0) / G + 1e-6)))
        y1 = min(self.ny, int(math.ceil((r[3] + infl - self.y0) / G - 1e-6)))
        if x1 <= x0:
            return
        one = b"\x01" * (x1 - x0)
        for y in range(y0, y1):
            self.c[y][x0:x1] = one

    def disc(self, cx, cy, rad):
        cx, cy = cx - self.x0, cy - self.y0
        for iy in range(max(0, int((cy - rad) / G) - 1), min(self.ny, int((cy + rad) / G) + 2)):
            for ix in range(max(0, int((cx - rad) / G) - 1), min(self.nx, int((cx + rad) / G) + 2)):
                dx = max(ix * G - cx, 0, cx - (ix + 1) * G)
                dy = max(iy * G - cy, 0, cy - (iy + 1) * G)
                if dx * dx + dy * dy < rad * rad:
                    self.c[iy][ix] = 1

    def seal(self):
        S = [[0] * (self.nx + 1)]
        for y in range(self.ny):
            row, acc, prev = [0], 0, S[-1]
            c = self.c[y]
            for x in range(self.nx):
                acc += c[x]
                row.append(prev[x + 1] + acc)
            S.append(row)
        self.S = S

    def free(self, x0, y0, x1, y1):
        if x0 < self.x0 or y0 < self.y0 or x1 > self.x1 or y1 > self.y1:
            return False
        a, b = int(math.floor((x0 - self.x0) / G + 1e-6)), int(math.ceil((x1 - self.x0) / G - 1e-6))
        c, d = int(math.floor((y0 - self.y0) / G + 1e-6)), int(math.ceil((y1 - self.y0) / G - 1e-6))
        S = self.S
        return S[d][b] - S[c][b] - S[d][a] + S[c][a] == 0


class Gen:
    def __init__(self, name, H, title, dropped=(), outline_file=None, W=None):
        self.H, self.T = H, H - fp.EDGE
        self.W = W = float(W) if W is not None else globals()["W"]      # round 11: the width comes from the caller (free outlines); default the 174 mm envelope
        self.L = dict(option=name, arrangement="P", board={"w": W, "h": H}, one_sided=False, title=title, modules=[], reserved=[], dropped=list(dropped),
                      unplaced=[], no_lead=[], screws=[], rests=[], lid_blocks=[], lid_steps=[], via_fields=[], pedestals=[], bosses=[], star_ground=None, leads=[],
                      corridors=[], chains=[], junctions={}, unrouted=[], notes=[])
        if outline_file:       # round 7: the board is the outline file's polygon (band depth H); without one it is the 174 x H rectangle of rounds 2 to 5
            self.L["outline_file"] = outline_file
        self.O = outline.load(self.L)
        fp.set_outline(self.O)
        self.boss_want = (8.05, 138.0)      # enclosure's pair on the 174 x 97 rectangle (left ends); arrangements on another outline set their own
        self.P = {}

    # ---------------- placement
    def place(self, id, module, xb, yb, rot=0, side="top", instance=None, why=""):
        pl = dict(id=id, module=module, xb=round(xb, 2), yb=round(yb, 2), rot=rot, mirror=False, side=side, why=why)
        if instance:
            pl["instance"] = instance
        self.L["modules"].append(pl)
        self.P[id] = fp.Placed(pl, MODS[module])
        return self.P[id]

    def reserve(self, id, r, relays, what):
        self.L["reserved"].append(dict(id=id, xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3], side="top", h=0, relays=relays, what=what))

    def screw(self, id, x, y, nominal, note=""):
        self.L["screws"].append(dict(id=id, xb=x, yb=y, nominal=list(nominal), moved_mm=round(math.hypot(x - nominal[0], y - nominal[1]), 2), note=note))

    def parts(self, side):
        return [(p, q) for p in self.P.values() if p.side == side for q in p.parts]

    def thpads(self):
        return [(p, q, d) for p in self.P.values() for q in p.parts for d in q["pads"] if d["th"]]

    def find(self, ref):
        for p in self.P.values():
            q = p.part(ref)
            if q:
                return p, q
        return None, None

    def pads(self, mid, net, ref=None):
        return [d for q in self.P[mid].parts for d in q["pads"] if d["net"] == net and (ref is None or q["ref"] == ref)]

    # ---------------- derived furniture
    def furniture(self):
        L, H, O = self.L, self.H, self.O
        B0, B1 = O.band[0], O.band[2]      # the lid bosses stand on the band's top wall
        tp, bp = self.parts("top"), self.parts("bottom")
        # pedestals over the two power inductors, lid blocks from the modules
        for ref, what in (("L101", "charger inductor L101"), ("L1201", "boost inductor L1201")):
            p, q = self.find(ref)
            if q:
                b = q["body"]
                L["pedestals"].append(dict(xb0=round(b[0] - 0.5, 2), yb0=round(b[1] - 0.5, 2), xb1=round(b[2] + 0.5, 2), yb1=round(b[3] + 0.5, 2), clear=7.5,
                                           what=what + ": pedestal underside 7.5 mm above the board, 1.0 mm pad on the 6.5 mm inductor (thermal.md assumes 1.0); the FET pairs have their own stepped lid blocks"))
        for p in self.P.values():
            for lb in p.lids:
                r = lb["r"]
                L["lid_blocks"].append(dict(name=lb["name"], xb0=round(r[0], 2), yb0=round(r[1], 2), xb1=round(r[2], 2), yb1=round(r[3], 2), clear_mm=2.0, pad_mm=1.0,
                                            max_part_mm=1.2, fets=lb["fets"], area_mm2=round((r[2] - r[0]) * (r[3] - r[1]), 1)))
        # lid bosses: the pair nearest to the enclosure's (8.05, 138.0) that has nothing too tall under it and stays 3 mm from every lid block
        best = None
        for i in range(0, 2 * 150):
            a = B0 + 0.75 + i * 0.5
            for j in range(200, 261):
                b = a + j * 0.5
                if b + 9 > B1 - 0.75:
                    continue
                ok = True
                for x0 in (a, b):
                    br = (x0, H - fp.BOSS_DEPTH, x0 + 9.0, H)
                    for p, q in tp:
                        if fp.ov(q["r"], br) and fp.eff_h(q) > fp.boss_limit(q["r"][3], H) + 1e-6:
                            ok = False
                            break
                    if ok and any(fp.rect_gap((lb["xb0"], lb["yb0"], lb["xb1"], lb["yb1"]), br) < 3.0 for lb in L["lid_blocks"]):
                        ok = False
                    if ok and any(fp.pt_rect(s["xb"], s["yb"], br) < 3.25 for s in L["screws"]):
                        ok = False
                    if not ok:
                        break
                if ok:
                    sc = abs(a - self.boss_want[0]) + abs(b - self.boss_want[1])
                    if best is None or sc < best[0]:
                        best = (sc, a, b)
        if best:
            L["bosses"] = [[round(best[1], 2), round(best[1] + 9, 2)], [round(best[2], 2), round(best[2] + 9, 2)]]
            L["bosses_note"] = "enclosure's pair is Xb %.2f..%.2f and %.2f..%.2f; this is the nearest pair 100 to 130 mm apart with nothing too tall under it, 3 mm from lid blocks and clear of the screw heads" % (self.boss_want[0], self.boss_want[0] + 9, self.boss_want[1], self.boss_want[1] + 9) if self.boss_want != (8.05, 138.0) else "enclosure's pair is Xb 8.05..17.05 and 138.0..147.0; this is the nearest pair with nothing too tall under it, 3 mm from lid blocks and clear of the screw heads"
        else:
            L["bosses"] = [[self.boss_want[0], self.boss_want[0] + 9], [self.boss_want[1], self.boss_want[1] + 9]]
            L["bosses_note"] = "NO passing pair found; the enclosure's pair is entered"
        # second lid-block rule: 3.5 mm above the board, parts up to 2.2 mm under it; grown from the first block in 0.25 mm steps, capped at 20 x 15 mm (thermal.md's block)
        blocks = []
        for lb in L["lid_blocks"]:
            r = [lb["xb0"], lb["yb0"], lb["xb1"], lb["yb1"]]

            def ok(rr):
                if not O.rect_inside(rr, 0.5 - 1e-9):
                    return False
                if any(q["h"] > fp.LID_B_H + 1e-6 and fp.ov(q["body"], rr) for p, q in tp):
                    return False
                if any(fp.rect_gap(rr, (a, H - fp.BOSS_DEPTH, b, H)) < 3.0 for a, b in L["bosses"]):
                    return False
                if any(fp.pt_rect(s["xb"], s["yb"], rr) < 3.5 + 3.0 for s in L["screws"]):
                    return False
                if any(fp.rect_gap(rr, c5.rr(pd)) < c5.LID_STEP["ped_gap"] for pd in L["pedestals"]):
                    return False
                if any(fp.ov(rr, o) for o in blocks):
                    return False
                return True
            grew = True
            while grew:
                grew = False
                for k, dv in ((0, -0.25), (2, 0.25), (1, -0.25), (3, 0.25)):
                    t = list(r)
                    t[k] += dv
                    long_, short_ = max(t[2] - t[0], t[3] - t[1]), min(t[2] - t[0], t[3] - t[1])
                    if long_ <= 20.0 + 1e-6 and short_ <= 15.0 + 1e-6 and ok(t):
                        r, grew = t, True
            blocks.append(tuple(r))
            fh = [self.find(f_)[1]["h"] for f_ in lb["fets"]]
            fb = [self.find(f_)[1]["body"] for f_ in lb["fets"]]
            inn = (min([lb["xb0"]] + [b_[0] for b_ in fb]), min([lb["yb0"]] + [b_[1] for b_ in fb]), max([lb["xb1"]] + [b_[2] for b_ in fb]), max([lb["yb1"]] + [b_[3] for b_ in fb]))
            r = [min(r[0], inn[0]), min(r[1], inn[1]), max(r[2], inn[2]), max(r[3], inn[3])]
            hi = max([q["h"] for p, q in tp if fp.ov(q["body"], tuple(r)) and not fp.ov(q["body"], inn)] or [0.0])
            L["lid_steps"].append(dict(name=lb["name"], fets=lb["fets"],
                                       inner=dict(xb0=math.floor(inn[0] * 100) / 100, yb0=math.floor(inn[1] * 100) / 100, xb1=math.ceil(inn[2] * 100) / 100, yb1=math.ceil(inn[3] * 100) / 100, clear_mm=2.0, pad_mm=round(2.0 - max(fh), 2), touches="the tops of %s (%.2f mm)" % (" and ".join(lb["fets"]), max(fh)),
                                                  area_mm2=round((inn[2] - inn[0]) * (inn[3] - inn[1]), 1)),
                                       outer=dict(xb0=math.floor(r[0] * 100) / 100, yb0=math.floor(r[1] * 100) / 100, xb1=math.ceil(r[2] * 100) / 100, yb1=math.ceil(r[3] * 100) / 100, clear_mm=3.5, pad_mm=round(3.5 - hi, 2), touches="the ceramics beside the FETs (tallest %.2f mm) and the copper between them" % hi,
                                                  area_mm2=round((r[2] - r[0]) * (r[3] - r[1]), 1)),
                                       what="ONE machined block: 2.0 mm above the board over the FETs, 3.5 mm over the rest (coordinator, fifth round; thermal.md 4.3 column B-step). A flat 3.5 mm block is NOT specified"))
        # star ground at the battery minus pin
        bm = [d for p, q, d in self.thpads() if q["kind"].startswith("MINIFIT_4") and d["net"] == "GND"]
        if bm:
            d = max(bm, key=lambda t: t["y"])
            L["star_ground"] = dict(xb=round(d["x"], 2), yb=round(d["y"], 2), why="at the battery minus pin (back row): every return meets here (CRITIC H2)")
        # rests: one near every edge connector, not under a joint, an underside part, a rail band or a screw post
        th = self.thpads()
        n = 0
        for p in self.P.values():
            if p.edge_y is None:
                continue
            if any(fp.pt_rect(s["xb"], s["yb"], p.box) <= fp.REST_NEAR - 2.0 for s in L["screws"] + L["rests"]):
                continue
            best = None
            if p.out in (None, (0, -1)):      # plug leaves by the lower edge: the search of rounds 4 to 6, behind and beside the header
                cand = [(p.box[0] + ix * 0.5, p.box[3] + 2.5 + iy * 0.5 - 10.0) for iy in range(0, 80) for ix in range(-24, int((p.box[2] - p.box[0]) * 2) + 25)]
            else:                             # round 7: a header on a short end: all round its box
                cand = [(p.box[0] - 12.0 + ix * 0.5, p.box[1] - 12.0 + iy * 0.5) for iy in range(0, int((p.box[3] - p.box[1]) * 2) + 49) for ix in range(0, int((p.box[2] - p.box[0]) * 2) + 49)]
            for x, y in cand:
                if True:
                    if not O.rect_inside((x - 2.0, y - 2.0, x + 2.0, y + 2.0), 0.5 - 1e-9) or fp.pt_rect(x, y, p.box) > fp.REST_NEAR - 2.0:
                        continue
                    rr = (x - 2, y - 2, x + 2, y + 2)
                    if any(fp.pt_rect(x, y, d["r"]) < 2.0 + 0.6 for _, _, d in th):
                        continue
                    if any(fp.pt_rect(x, y, q["r"]) < 2.0 + 0.1 for _, q in bp):
                        continue
                    if any(pp.side == "bottom" and fp.pt_rect(x, y, pp.box) < c5.REST_R + c5.POST_CLR + 0.05 for pp in self.P.values()):
                        continue      # fifth round: clear of the whole under-board BOX (the enclosure build found rest R3 inside the MCU block)
                    if any(fp.intent()["v"].get(d["net"], 0) > fp.HV_V and fp.pt_rect(x, y, d["r"]) < c5.REST_R + c5.HV_METAL for _, _, d in th):
                        continue
                    if fp.band_hit(rr, False) or fp.band_hit(rr, True):
                        continue
                    if any(math.hypot(x - s["xb"], y - s["yb"]) < 5.6 for s in L["screws"]) or any(math.hypot(x - s["xb"], y - s["yb"]) < 4.5 for s in L["rests"]):
                        continue
                    if any(fp.pt_rect(x, y, a_) < 2.1 for a_ in getattr(self, "rest_avoid", {}).get(p.id, ())):      # round 22 (generator only): bottom strips an arrangement keeps for a bus
                        continue
                    sc = fp.pt_rect(x, y, p.box) + 0.02 * abs(x - (p.box[0] + p.box[2]) / 2)
                    if best is None or sc < best[0]:
                        best = (sc, x, y)
            if best:
                n += 1
                L["rests"].append({"id": "R%d" % n, "xb": round(best[1], 2), "yb": round(best[2], 2), "for": p.id})
            else:
                L["notes"].append("no place found for a rest near %s" % p.id)

    # ---------------- router
    def raster(self, layer, net, gates, ends, hv, same_ok=(), amps=0.0, quiet=False):
        L, H = self.L, self.H
        R = Raster(self.O, fp.CU_EDGE)      # round 7: starts with everything off the board or within 0.5 mm of the outline closed
        # fifth round: the same rules scripts/pack_checks5.py tests (under bus, quiet lanes, spacing, fields)
        for s in L["screws"]:
            R.disc(s["xb"], s["yb"], c5.HOLE_R + c5.HOLE_CLR + 0.05)
        for f in L.get("via_fields", []):
            if f["net"] != net:
                R.rect(c5.rr(f), 0.55 if hv else 0.2)      # round 13: PV-voltage copper keeps 0.5 mm from foreign via fields
        # round 13 (scripts/pack_checks6.py `pads`, `lanes`): on an outer layer every pad of another net stops the strip, in every box, gate or not;
        # a power lane another net's module declares is copper of that net
        HVN = getattr(self, "_hvn", None)
        if HVN is None:
            HVN = self._hvn = {n for n, v in fp.intent()["v"].items() if v > fp.HV_V}
        if layer in ("top", "bottom"):
            for p in self.P.values():
                if p.side == layer:
                    for q in p.parts:
                        for d in q["pads"]:
                            if d["net"] != net and not d["th"]:
                                R.rect(d["r"], 0.55 if (hv or d["net"] in HVN) else 0.2)
                for z in p.lanes:
                    if z["net"] != net and z["layer"] == layer:
                        R.rect(z["r"], 0.2)
                if p.side == layer and p.id not in gates and p.id not in ends:
                    pass
        if layer != "top" and net != "GND":
            for p, q in self.parts("top"):
                own = any(d["net"] == net for d in q["pads"])
                for d in c5.exposed_pads(q):
                    if d["net"] != net:
                        R.rect(d["r"], 0.05)
                if amps >= c5.BUS_AMPS and not own:
                    if c5.is_fet(q) or c5.is_controller(q):
                        R.rect(q["body"], 0.05)
                    for d in q["pads"]:
                        if d["net"] and c5.sensitive(d["net"]) and p.id not in getattr(self, "relax", ()):
                            R.rect(d["r"], 0.3)
            if layer == "inner2":
                p, q = self.find("U1001")
                if q:
                    h_ = c5.PIBUCK_CU / 2
                    R.rect((q["cx"] - h_, q["cy"] - h_, q["cx"] + h_, q["cy"] + h_))
        if layer == "inner2":
            for c in L["corridors"]:
                if c.get("ref_layer") == "inner2":
                    for r in c["rects"]:
                        R.rect((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), 1.05)
        if quiet:
            X = self.ctx()
            for p, q, d in X.pads:
                if d["net"] in X.switch_nets:
                    R.rect(d["r"], c5.SWITCH_PAD_GAP + 0.05)
            for p, q in X.inductors:
                R.rect(q["body"], 0.05)
        gnd = net == "GND"
        side = {"top": "top", "bottom": "bottom"}.get(layer)
        if side:
            for p in self.P.values():
                if p.side != side:
                    continue
                infl = 0.5 if (hv and p.id not in ends) else 0.0
                if p.id in gates:
                    g = gates[p.id]
                    if g == "parts":      # the corridor threads between the part courtyards of that module (parts on its own net excepted)
                        for q in p.parts:
                            if not any(d["net"] == net for d in q["pads"]):
                                R.rect(q["r"], 0.1)
                    elif g is not None:
                        b = p.box
                        for rr in ((b[0], b[1], g[0], b[3]), (g[2], b[1], b[2], b[3]), (g[0], b[1], g[2], g[1]), (g[0], g[3], g[2], b[3])):
                            if rr[2] > rr[0] and rr[3] > rr[1]:
                                R.rect(rr)
                else:
                    chs = [ch["r"] for ch in p.channels if ch["layer"] == side]
                    if not chs:
                        R.rect(p.box, infl)
                    else:      # round 13: a box with declared free channels: everything but the channels is closed
                        b = p.box
                        ys = sorted({b[1], b[3]} | {v for ch in chs for v in (ch[1], ch[3])})
                        xs = sorted({b[0], b[2]} | {v for ch in chs for v in (ch[0], ch[2])})
                        for ya, yb_ in zip(ys, ys[1:]):
                            for xa, xb_ in zip(xs, xs[1:]):
                                cx_, cy_ = (xa + xb_) / 2, (ya + yb_) / 2
                                if not any(ch[0] <= cx_ <= ch[2] and ch[1] <= cy_ <= ch[3] for ch in chs):
                                    R.rect((xa, ya, xb_, yb_), infl)
            if side == "top":
                for r in L["reserved"]:
                    R.rect((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), 0.5 if hv else 0.0)
                for p in self.P.values():
                    for k in p.keep:
                        if fp.SLIDE in k["what"]:
                            R.rect(k["r"])
            for s in L["screws"]:
                R.disc(s["xb"], s["yb"], (fp.SCREW_KEEP if side == "top" else fp.SCREW_POST) / 2 + 0.05)
        if not side:        # a screw hole goes through every layer: 3.2 mm hole + 0.4 mm
            for s in L["screws"]:
                R.disc(s["xb"], s["yb"], 2.0)
        if layer == "bottom" and not gnd:
            for nb in getattr(self, "no_bottom", ()):      # round 13: strips of the bottom layer an arrangement keeps for the ground fill (a lane along an edge under the headers cuts a sliver off it)
                R.rect(nb)
            for s in L["rests"]:
                R.disc(s["xb"], s["yb"], fp.REST_D / 2 + 0.05)
        if layer in ("inner2",):
            for p in self.P.values():
                if p.side == "bottom":
                    R.rect(p.box)
        for p, q, d in self.thpads():
            if d["net"] != net:
                R.rect(d["r"], 0.35)
        if layer != "top" and not gnd:
            for p, q in self.parts("top"):
                if (q["kind"].startswith(fp.TH_KINDS) or any(d["th"] for d in q["pads"])) and p.id not in ends:
                    R.rect(q["r"])
            for lb in L["lid_blocks"]:
                R.rect((lb["xb0"], lb["yb0"], lb["xb1"], lb["yb1"]))
        if layer == "bottom" and not gnd:
            p, q = self.find("U1001")
            if q:
                h = fp.PIBUCK_CU / 2
                R.rect((q["cx"] - h, q["cy"] - h, q["cx"] + h, q["cy"] + h))
        for c in L["corridors"]:
            if fp_layer(c) != layer or c["id"] in same_ok:
                continue
            cn = c.get("net", c["id"])
            other_hv = "PV" in c["id"] or fp.intent()["v"].get(cn, 0) > fp.HV_V
            for r in c["rects"]:
                R.rect((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), 0.55 if (hv or other_hv) and cn != net else (0.2 if cn != net else 0.0))
        R.seal()
        return R

    def target(self, e):
        """Points a corridor end may stand on: the port point, the pads of a net, or a junction."""
        if "junction" in e:
            return [tuple(self.L["junctions"][e["junction"]])]
        if "lane" in e:      # round 13: a power lane the module declares: any point of it at least 1 mm inside (so the strip's end square lies on the lane)
            out = []
            for z in self.P[e["module"]].lanes:
                if z["name"] != e["lane"]:
                    continue
                r = z["r"]
                m_ = min(1.0, (r[2] - r[0]) / 2 - 0.01, (r[3] - r[1]) / 2 - 0.01)
                nx_, ny_ = max(1, int((r[2] - r[0] - 2 * m_) / 0.5)), max(1, int((r[3] - r[1] - 2 * m_) / 0.5))
                out += [(r[0] + m_ + (r[2] - r[0] - 2 * m_) * i / nx_, r[1] + m_ + (r[3] - r[1] - 2 * m_) * j / ny_) for i in range(nx_ + 1) for j in range(ny_ + 1)]
            return out
        if "net" in e:
            ds = self.pads(e["module"], e["net"], e.get("ref"))
            big = [d for d in ds if (d["r"][2] - d["r"][0]) * (d["r"][3] - d["r"][1]) >= 0.5] or ds
            if getattr(self, "_amps", 0) >= 1.0:
                # round 13 (pack_checks6 `pads`): a bus end must TOUCH a power pad of its net (1.5 mm2 of pad copper of the net on the part, not a test pad):
                # the end square has to come within the pad (third value = how near the pad centre)
                pw = []
                for q in self.P[e["module"]].parts:
                    mine = [d for d in q["pads"] if d["net"] == e["net"]]
                    if not mine or q["ref"].startswith("TP") or (e.get("ref") and q["ref"] != e["ref"]):
                        continue
                    if any(d["th"] for d in mine) or e["net"] == "GND" or sum(c5.area(d["r"]) for d in mine) >= 1.5 - 1e-9:
                        pw += mine
                if pw:
                    return [(d["x"], d["y"], max(0.1, min(d["r"][2] - d["r"][0], d["r"][3] - d["r"][1]) / 2 - 0.05)) for d in pw]
            return [(d["x"], d["y"]) for d in big]
        pp = self.P[e["module"]].port(e["port"])
        return [(pp["bx"], pp["by"])]

    def ctx(self):
        return c5.Ctx(self.L, self.P, self.W, self.H)

    def route(self, cid, net, layer, amps, frm, to, width=None, gates=None, ends=(), returns_for=None, why="", start_ok=None, end_ok=None, extra=None, same_ok=(), via=(), quiet=False):
        outer = layer in ("top", "bottom")
        need = max(fp.width_for(amps, outer), 0.2)
        req = {r[0]: r for r in fp.required_for(fp.BOOST_MOD in set(self.L.get("dropped", [])))}
        if cid in req and outer:
            need = max(need, req[cid][1])
        w = width or need
        w = math.ceil(w * 4 - 1e-9) / 4.0          # widths on the 0.25 mm raster
        gates = dict(gates or {})
        hv = "PV" in cid or fp.intent()["v"].get(net, 0) > fp.HV_V
        ends = list(ends)
        for e in (frm, to):
            if "module" in e and ("net" in e or "lane" in e or "port" in e) and e["module"] not in gates and self.P[e["module"]].side == {"top": "top", "bottom": "bottom"}.get(layer):
                gates[e["module"]] = None        # ends ON a pad of that module: its box does not stop the corridor (it is named in `through`)
            if "module" in e and e["module"] not in ends:
                ends.append(e["module"])
        self._amps = amps
        R = self.raster(layer, net, gates, ends, hv, same_ok, amps, quiet)
        h = w / 2
        pitch = STEP * G
        bb_ = self.O.bbox
        ix0, ix1, iy0, iy1 = int(math.ceil(bb_[0] / pitch - 1e-9)), int(math.floor(bb_[2] / pitch + 1e-9)), int(math.ceil(bb_[1] / pitch - 1e-9)), int(math.floor(bb_[3] / pitch + 1e-9))
        fl = lambda v: int(math.floor(v + 1e-9)) if v < 0 else int(v)      # node index of a coordinate (below zero on the legs)

        def nodes_at(pts, okf):
            out = []
            for tp_ in pts:
                tx, ty = tp_[0], tp_[1]
                tol = tp_[2] if len(tp_) > 2 else 0.85
                for iy in range(fl((ty - h - 1.0) / pitch), fl((ty + h + 1.0) / pitch) + 2):
                    for ix in range(fl((tx - h - 1.0) / pitch), fl((tx + h + 1.0) / pitch) + 2):
                        x, y = ix * pitch, iy * pitch
                        if not R.free(x - h, y - h, x + h, y + h):
                            continue
                        if fp.pt_rect(tx, ty, (x - h, y - h, x + h, y + h)) > min(tol, 0.85):
                            continue
                        if okf and not okf(x, y, tx, ty):
                            continue
                        out.append((ix, iy, tx, ty))
            return out
        onj = lambda x, y, tx, ty: abs(x - tx) <= 0.26 and abs(y - ty) <= 0.26
        if "junction" in to and end_ok is None and str(to["junction"]).startswith("J_"):
            end_ok = onj
        S, E = nodes_at(self.target(frm), start_ok), nodes_at(self.target(to), end_ok)
        if (not S or not E) and os.environ.get("GEN_DEBUG"):
            print("DEBUG %s: start targets %s -> %d nodes; far targets %s -> %d nodes" % (cid, [(round(a[0], 1), round(a[1], 1)) for a in self.target(frm)][:4], len(S), [(round(a[0], 1), round(a[1], 1)) for a in self.target(to)][:4], len(E)))
        if not S or not E:
            self.L["unrouted"].append(dict(id=cid, why="no free %s strip of %.2f mm at the %s end" % (layer, w, "start" if not S else "far")))
            return None
        DIR = ((1, 0), (-1, 0), (0, 1), (0, -1))
        freec = {}

        def isfree(jx, jy):
            key = (jx, jy)
            if key not in freec:
                x, y = jx * pitch, jy * pitch
                freec[key] = R.free(x - h, y - h, x + h, y + h)
            return freec[key]

        def search(S_, goal):
            gx = sum(t[0] for t in goal) / len(goal) * pitch
            gy = sum(t[1] for t in goal) / len(goal) * pitch
            dist, prev, pq = {}, {}, []
            for ix, iy, d0 in S_:
                for d in ((d0,) if d0 is not None else range(4)):
                    dist[(ix, iy, d)] = 0.0
                    prev[(ix, iy, d)] = None
                    heapq.heappush(pq, (abs(ix * pitch - gx) + abs(iy * pitch - gy), 0.0, ix, iy, d))
            found = None
            while pq:
                f, g_, ix, iy, d = heapq.heappop(pq)
                if g_ > dist.get((ix, iy, d), 1e18) + 1e-9:
                    continue
                if (ix, iy) in goal:
                    found = (ix, iy, d)
                    break
                for nd, (dx, dy) in enumerate(DIR):
                    jx, jy = ix + dx, iy + dy
                    if not (ix0 <= jx <= ix1 and iy0 <= jy <= iy1) or not isfree(jx, jy):
                        continue
                    ng = g_ + pitch + (TURN if nd != d else 0.0)
                    if ng < dist.get((jx, jy, nd), 1e18) - 1e-9:
                        dist[(jx, jy, nd)] = ng
                        prev[(jx, jy, nd)] = (ix, iy, d)
                        heapq.heappush(pq, (ng + abs(jx * pitch - gx) + abs(jy * pitch - gy), ng, jx, jy, nd))
            if not found:
                if os.environ.get("GEN_DEBUG"):
                    xs = [k[0] * pitch for k in dist]
                    ys = [k[1] * pitch for k in dist]
                    print("DEBUG %s: flood from the start reaches Xb %.1f..%.1f, Yb %.1f..%.1f; goal near (%.1f, %.1f); start nodes %d, goal nodes %d" % (cid, min(xs), max(xs), min(ys), max(ys), gx, gy, len(S_), len(goal)))
                return None, None
            out, st = [], found
            while st is not None:
                out.append((st[0], st[1]))
                st = prev[st]
            out.reverse()
            return out, found[2]
        legs = []
        for (vx, vy) in via:      # way points (my steering of the router, stated in the corridor): the nearest free node within 3 mm
            best = None
            for iy in range(fl((vy - 3) / pitch), fl((vy + 3) / pitch) + 1):
                for ix in range(fl((vx - 3) / pitch), fl((vx + 3) / pitch) + 1):
                    if ix0 <= ix <= ix1 and iy0 <= iy <= iy1 and isfree(ix, iy):
                        dd = abs(ix * pitch - vx) + abs(iy * pitch - vy)
                        if best is None or dd < best[0]:
                            best = (dd, ix, iy)
            if best:
                legs.append({(best[1], best[2]): (vx, vy)})
        legs.append({(ix, iy): (tx, ty) for ix, iy, tx, ty in E})
        cur = [(ix, iy, None) for ix, iy, tx, ty in S]
        nodes = []
        for goal in legs:
            seg, dlast = search(cur, goal)
            if seg is None:
                self.L["unrouted"].append(dict(id=cid, why="no free %s strip of %.2f mm between its ends" % (layer, w)))
                return None
            nodes += seg if not nodes else seg[1:]
            cur = [(seg[-1][0], seg[-1][1], dlast)]
        path = [(ix * pitch, iy * pitch) for ix, iy in nodes]
        pts = [path[0]]
        for a, b, c in zip(path, path[1:], path[2:]):
            if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
                pts.append(b)
        if len(path) > 1:
            pts.append(path[-1])
        rects = []
        if len(pts) == 1:
            x, y = pts[0]
            rects.append(dict(xb0=x - h, yb0=y - h, xb1=x + h, yb1=y + h, flow="x"))
        prev_h = None
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            horiz = abs(b[0] - a[0]) > 1e-9
            turn = prev_h is not None and prev_h != horiz      # a run that only reverses (at a way point) starts on the square it shares with the last one
            prev_h = horiz
            if horiz:
                sgn = 1 if b[0] > a[0] else -1
                xa = a[0] + sgn * h if turn else a[0] - sgn * h
                xb = b[0] + sgn * h
                rects.append(dict(xb0=min(xa, xb), yb0=a[1] - h, xb1=max(xa, xb), yb1=a[1] + h, flow="x"))
            else:
                sgn = 1 if b[1] > a[1] else -1
                ya = a[1] + sgn * h if turn else a[1] - sgn * h
                yb = b[1] + sgn * h
                rects.append(dict(xb0=a[0] - h, yb0=min(ya, yb), xb1=a[0] + h, yb1=max(ya, yb), flow="y"))
        for r in rects:
            for k in ("xb0", "yb0", "xb1", "yb1"):
                r[k] = round(r[k], 3)
        c = dict(id=cid, net=net, layer={"inner2": "inner"}.get(layer, layer), amps=amps, width_mm=w, rects=rects, why=why)
        c["from"], c["to"] = frm, to
        thr = [m for m in gates]
        if thr:
            c["through"] = thr
        if ends:
            c["ends"] = ends
        if returns_for:
            c["returns_for"] = returns_for
        if via:
            c["way_points"] = [list(v) for v in via]
        if extra:
            c.update(extra)
        self.L["corridors"].append(c)
        return c

    def ret(self, bus, frm, to, amps=None, layers=("bottom", "inner1"), why=""):
        """Ground return of a bus (or of several buses in series): on the bottom fill at the outer width, else in the inner-1 plane at the inner width."""
        buses_ = [bus] if isinstance(bus, str) else list(bus)
        bs = [c for c in self.L["corridors"] if c["id"] in buses_]
        if len(bs) != len(buses_):
            return None
        bus = buses_[0]
        a = amps or max(c["amps"] for c in bs)
        blen = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for b in bs for r in b["rects"])
        lim = fp.RETURN_LEN[0] * blen + fp.RETURN_LEN[1]
        kept = None
        for layer in layers:
            n0 = len(self.L["unrouted"])
            c = self.route("GND_" + bus, "GND", layer, a, frm, to, returns_for=buses_, why=why or "ground return of %s" % " + ".join(buses_))
            del self.L["unrouted"][n0:]
            if not c:
                continue
            ln = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c["rects"])
            if ln <= lim:
                if kept:
                    self.L["corridors"].remove(kept[1])
                return c
            if kept is None or ln < kept[0]:      # too long on this layer: keep the shorter one, try the next layer
                if kept:
                    self.L["corridors"].remove(kept[1])
                kept = (ln, c)
            else:
                self.L["corridors"].remove(c)
        if not kept:
            self.L["unrouted"].append(dict(id="GND_" + bus, why="no free return strip for %.1f A on %s" % (a, " or ".join(layers))))
        return kept[1] if kept else None

    def save(self, folder=None):
        path = os.path.join(folder or os.path.join(ROOT, "state", "placement"), "layout_%s.json" % self.L["option"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.L, f, indent=1)
        return path


def fp_layer(c):
    return {"inner": "inner2"}.get(c.get("layer", "top"), c.get("layer", "top"))


# =====================================================================================================================
# Fifth round (30 Nov 2026, after CRITIC 2026-11-30_layout_R4): via fields, lanes with the nets they carry, arrangement R5_min.
# Xb 0 = right end seen from the part side, Yb 0 = lower (connector) edge.
# =====================================================================================================================
def _field(g, fid, net, amps, pt, what="", maxd=None):
    """Reserve a via-field rectangle for a layer change of `amps` at point pt: the nearest free place that scripts/pack_checks5.field_problems accepts."""
    n = max(1, math.ceil(amps / c5.VIA_A - 1e-9))
    X = g.ctx()
    near = lambda r: fp.pt_rect(pt[0], pt[1], r) < 14.0
    X.pads = [t for t in X.pads if near(t[2]["r"])]
    X.parts = [t for t in X.parts if near(t[1]["body"])]
    shapes = []
    for k in (1, 2, 3, 4):
        a, b = math.ceil(n / k), k
        for sh in ((a, b), (b, a)):
            if sh not in shapes:
                shapes.append(sh)
    best = None
    for cols, rows in shapes:
        w, h = cols * c5.VIA_PITCH, rows * c5.VIA_PITCH
        for iy in range(-20, 21):
            for ix in range(-20, 21):
                x0, y0 = round((pt[0] + ix * 0.5) * 4) / 4 - w / 2, round((pt[1] + iy * 0.5) * 4) / 4 - h / 2
                r = (x0, y0, x0 + w, y0 + h)
                d = fp.pt_rect(pt[0], pt[1], r)
                if d > (maxd or c5.FIELD_NEAR - 0.05) or (best and d + 0.01 * (w + h) >= best[0]):
                    continue
                f = dict(id=fid, net=net, amps=amps, xb0=r[0], yb0=r[1], xb1=r[2], yb1=r[3], vias=n, **{"for": what})
                if c5.field_problems(X, f):
                    continue
                best = (d + 0.01 * (w + h), f)
    if best:
        g.L["via_fields"].append(best[1])
        return best[1]
    g.L["notes"].append("NO via-field place for %d vias of %s within %.1f mm of (%.1f, %.1f): %s" % (n, net, c5.FIELD_NEAR, pt[0], pt[1], what))
    return None


def fields(g):
    """A via field at every layer change of 1 A or more and at every ground-return end that is not a through-hole pin (the checker's rule)."""
    X = g.ctx()
    jl = {}
    for c in g.L["corridors"]:
        for end in ("from", "to"):
            if "junction" in c[end]:
                jl.setdefault(c[end]["junction"], set()).add(c5.clayer(c))
    n = 0
    for c in sorted(g.L["corridors"], key=lambda c: -c.get("amps", 0)):
        amps, net, layer = c.get("amps", 0), c5.cnet(c), c5.clayer(c)
        if amps < c5.FIELD_AMPS:
            continue
        for end in ("from", "to"):
            kind, pt, pq, d = c5.end_info(X, c, end)
            rk = c5.rr(c["rects"][0 if end == "from" else -1])
            need = (kind == "smd" and layer != ("top" if pq[0].side == "top" else "bottom")) or (kind == "junction" and len(jl.get(d, ())) > 1) or \
                   (kind == "lane" and d["layer"] != layer and not any(z["layer"] == layer for z in pq[0].lanes if z["name"] == d["name"]))
            if not need:
                continue
            if any(f["net"] == net and f.get("amps", 0) >= amps - 1e-6 and (c5.gap(c5.rr(f), rk) <= c5.FIELD_NEAR or fp.pt_rect(pt[0], pt[1], c5.rr(f)) <= c5.FIELD_NEAR) for f in g.L["via_fields"]):
                continue
            n += 1
            _field(g, "F%02d" % n, net, amps, pt, "%s, %s end (%s to %s)" % (c["id"], end, layer, "the pad of %s" % pq[1]["ref"] if kind == "smd" else ("the lane '%s'" % d["name"] if kind == "lane" else "the other layer at " + str(d))))


def ret2(g, buses_, a=None, b=None, amps=None, why=""):
    """Ground return of a bus (or buses in series / doubled): a strip beside the bus between two real ground ends. An end is the through-hole ground pin
    of a connector (a = / b = dict(module=..)) or, by default, a ground via field placed at the bus end (bottom fill to the inner-1 plane)."""
    buses_ = [buses_] if isinstance(buses_, str) else list(buses_)
    bs = [c for c in g.L["corridors"] if c["id"] in buses_]
    if not bs:
        return None
    amps = amps or max(c["amps"] for c in bs)
    name = "GND_" + buses_[0]
    l0, l1 = c5.centre_line(bs[0]), c5.centre_line(bs[-1] if len(bs) > 1 and "doubled_with" not in bs[0] else bs[0])
    ends = []
    for k, (spec, pt) in enumerate(((a, l0[0]), (b, l1[-1]))):
        if spec is not None:
            ends.append(spec)
            continue
        f = _field(g, "G_%s_%d" % (buses_[0], k), "GND", amps, pt, "ground end of the return of %s" % " + ".join(buses_), maxd=7.0)
        if not f:
            g.L["unrouted"].append(dict(id=name, why="no place for a ground via field within 7 mm of the bus end (%.1f, %.1f)" % pt))
            return None
        jn = "G_%s_%d" % (buses_[0], k)
        g.L["junctions"][jn] = [round((f["xb0"] + f["xb1"]) / 2, 2), round((f["yb0"] + f["yb1"]) / 2, 2)]
        ends.append(dict(junction=jn))
    blen = sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for c_ in bs for r in c_["rects"]) / (2 if "doubled_with" in bs[0] else 1)
    ln = lambda c_: sum((r["xb1"] - r["xb0"]) if r["flow"] == "x" else (r["yb1"] - r["yb0"]) for r in c_["rects"])
    kept = None
    for layer in ("bottom", "inner1"):
        n0 = len(g.L["unrouted"])
        c = g.route(name, "GND", layer, amps, ends[0], ends[1], returns_for=buses_, why=why or "ground return of %s, beside it, between ground via fields / through-hole ground pins" % " + ".join(buses_))
        del g.L["unrouted"][n0:]
        if not c:
            continue
        if ln(c) <= fp.RETURN_LEN[0] * blen + fp.RETURN_LEN[1]:
            if kept:
                g.L["corridors"].remove(kept)
            return c
        if kept is None or ln(c) < ln(kept):
            if kept:
                g.L["corridors"].remove(kept)
            kept = c
        else:
            g.L["corridors"].remove(c)
    if kept:
        return kept
    g.L["unrouted"].append(dict(id=name, why="no free return strip for %.1f A on the bottom or in inner 1" % amps))
    return None


LANE_CAND = 30      # junction places tried per lane at the edge of an under-board MCU box (round 7: scripts/floorplan_gen_u1.py lowers it; run time only)
LANE_NAMES = {("port1", "mcu"): "P1_SENSE", ("port2", "mcu"): "P2_SENSE", ("hub", "charger"): "TS"}


def lanes(g, order=(), only=None):
    """One lane per pair of modules for every net that must have a lane (pack_checks5.LANE_KINDS) and has none yet: a star to the MCU where the MCU is on
    the net (else to the port references, else to the first module). The lane names the nets it carries; its width is their number at 0.15 / 0.15 mm."""
    X = g.ctx()
    shared = {n: m for n, m in X.netmods.items() if len(m) >= 2}
    have = {n for c in g.L["corridors"] for n in [c5.cnet(c)] + list(c.get("carries", []))}
    groups = {}
    for n in sorted(shared):
        if n in have or not c5.lane_kind(n):
            continue
        ms = sorted(shared[n])
        hubm = "mcu" if "mcu" in ms else ("shared" if "shared" in ms else ms[0])
        for m in ms:
            if m != hubm:
                groups.setdefault((m, hubm), []).append(n)
    mb = g.P["mcu"].box if "mcu" in g.P else None
    keyf = lambda t: (order.index(t[0]) if t[0] in order else 99, -len(t[1]))
    if only is not None:      # round 11: a caller may draw some pairs early (before other copper walls them off) and the rest later
        groups = {k: v for k, v in groups.items() if k in only}
    pend = sorted(groups.items(), key=keyf)
    depth, seen = 0, {}
    while pend:
        (m, hubm), nets = pend.pop(0)
        if not nets:
            continue
        seen[(m, hubm)] = seen.get((m, hubm), 0) + 1
        depth = seen[(m, hubm)] - 1
        w = max(0.5, math.ceil((len(nets) * (c5.TRACK + c5.SPACE) + c5.SPACE) * 4 - 1e-9) / 4.0)
        cid = LANE_NAMES.get((m, hubm), "L_%s_%s" % (m, hubm)) + ("" if depth == 0 else "_%d" % depth)
        src = [d for q in g.P[m].parts for d in q["pads"] if d["net"] == nets[0]]
        sx, sy = sum(d["x"] for d in src) / len(src), sum(d["y"] for d in src) / len(src)
        why = "lane for %d net%s between %s and %s (%s)" % (len(nets), "s" if len(nets) > 1 else "", m, hubm, ", ".join(sorted({c5.lane_kind(n) for n in nets})))
        done = None
        for layer in ("inner2", "bottom"):
            if layer == "bottom" and getattr(g, "split_first", False) and len(nets) > 1 and depth < 3:
                break      # round 13: a bundle that finds no inner-2 lane is first split into narrower lanes; only a single net goes to the bottom layer
            if hubm == "mcu" and g.P["mcu"].side == "bottom":
                off = w / 2 + 0.05
                cand = [(x, mb[3] + off) for x in [mb[0] + 2 + 2.0 * i for i in range(int((mb[2] - mb[0] - 4) / 2.0) + 1)]] + \
                       [(mb[2] + off, y) for y in [mb[1] + 3 + 2.0 * i for i in range(int((mb[3] - mb[1] - 6) / 2.0) + 1)]] + \
                       [(mb[0] - off, y) for y in [mb[1] + 3 + 2.0 * i for i in range(int((mb[3] - mb[1] - 6) / 2.0) + 1)]]
                cand.sort(key=lambda p_: abs(p_[0] - sx) + abs(p_[1] - sy))
                for k, jp in enumerate(cand[:LANE_CAND]):
                    jn = "J_" + cid
                    g.L["junctions"][jn] = [round(jp[0] * 4) / 4, round(jp[1] * 4) / 4]
                    n0 = len(g.L["unrouted"])
                    done = g.route(cid, nets[0], layer, 0.02, dict(module=m, net=nets[0]), dict(junction=jn), width=w, quiet=True, extra=dict(carries=nets), why=why + "; goes down to the MCU at the edge of its box")
                    if done:
                        break
                    del g.L["unrouted"][n0:]
                    del g.L["junctions"][jn]
            else:
                n0 = len(g.L["unrouted"])
                done = g.route(cid, nets[0], layer, 0.02, dict(module=m, net=nets[0]), dict(module=hubm, net=nets[0]), width=w, quiet=True, extra=dict(carries=nets), why=why)
                if not done:
                    del g.L["unrouted"][n0:]
            if done:
                break
        if not done and len(nets) > (1 if getattr(g, "split_first", False) else 2) and depth < 3:      # a wide bundle that finds no way is tried as two narrower lanes
            h_ = len(nets) // 2
            for part in (nets[:h_], nets[h_:]):
                pend.append(((m, hubm), list(part)))
        elif not done:
            g.L["unrouted"].append(dict(id=cid, why="no free inner-2 or bottom lane of %.2f mm clear of switch nodes for %s" % (w, ", ".join(nets))))


def arrange(name, H, title, outline_file=None):
    g = Gen(name, H, title, dropped=("ui_env", "b13_spares", "conn_spare"), outline_file=outline_file)
    T = g.T
    ch = MODS["b01_charger_a"]["bounding_box"]
    hubb = MODS["b03_hub"]["bounding_box"]
    # ---- right half: unchanged against R4_min except the Pi signal cluster, which takes the always-on supply's place beside the Pi header
    g.place("conn_pv", "conn_pv", 7.0, 3.0, why="PV header in bay R (span unchanged)")
    g.place("conn_dockR", "conn_dock", 24.5, 3.0, instance="R", why="dock R header in bay R (span unchanged)")
    g.place("conn_pi", "conn_pi", 57.36, 4.5, why="Pi harness header (span unchanged)")
    g.place("pv", "b02_pv", 7.0, 28.9, rot=90, why="PV protection behind the PV header (unchanged)")
    g.place("port1", "b04_port", 24.7, 26.3, instance="1", why="port 1 behind dock R (unchanged)")
    g.place("pi", "b10_pi_a", 57.4, 18.4, why="Pi regulator directly behind the Pi harness header (unchanged)")
    g.place("charger", "b01_charger_a", 0.8, T - ch["h"], rot=180, why="charger across the top right (unchanged)")
    g.place("pisig", "b11_pi_sig", 47.4, 0.75, rot=270, why="Pi harness signal cluster BESIDE the Pi harness header, as its own definition asks (CRITIC H1): it was 96 mm away on the top edge")
    # ---- battery, folded hub, loads
    g.place("conn_battery", "conn_battery", 87.0, 3.0, why="battery A header (span unchanged)")
    g.place("hub", "b03_hub", 86.7, 25.5, rot=180, why="folded hub over the battery header: fuse across the header, FET column up to the bank node 13.6 mm left of the battery pin, bank bar across, shunt at the right edge toward the charger, load FETs on its top edge")
    g.place("conn_dockL", "conn_dock", 149.15, 3.0, instance="L", why="dock L header in bay L (span unchanged)")
    g.place("conn_starlink", "conn_starlink", 162.09, 0.0, why="Starlink header (span unchanged)")
    g.place("coin", "ui_coin", 118.9, 0.75, rot=90, why="coin cell clip (unchanged)")
    g.place("usb", "ui_usb", 136.7, 0.8, why="vertical service USB-C (unchanged)")
    hx1 = 86.7 + hubb["w"]
    p2x = round(hx1 + 4.4, 2)
    g.place("port2", "b04_port", p2x, 25.3, rot=180, instance="2", why="port 2 directly behind dock L (it was on the top edge): bank feed in at its right end from the hub's bank bar, PORT+ out at its left end 6 mm from the dock pin")
    g.place("audiomoth", "ui_audiomoth", round(p2x + 32.65 + 0.25, 2), 33.4, rot=90, why="AudioMoth port at the left end, lead header lowest (moved %.1f mm left of its R4 place for port 2)" % (p2x + 32.9 - 155.8))
    g.place("button", "ui_button", 158.9, 64.2, rot=90, why="button header at the left end (unchanged)")
    g.place("aon", "b07_aon", round(hx1 + 4.1, 2), 44.0, why="always-on 3.3 V between port 2 and the boost: its place beside the Pi header went to the Pi signal cluster; 3 mm or more from the boost")
    g.place("switch", "b12_switch", 75.6, round(25.5 + hubb["h"] + 0.35, 2), rot=90, why="Starlink input switch upright in the strip right of the boost: VLOAD in at its lower end from the hub's top edge, SL_VIN out at its upper end beside the boost's input")
    g.place("boost", "b12_boost_a", 90.5, T - 29.4, rot=180, why="30 V boost across the top edge, turned 180: input at its right end beside the switch, power flows left toward bay L")
    g.place("shared", "b04_shared", 146.8, 78.6, why="port references at the left end above the button (the only free 26.4 x 8.6 mm): 40 mm from port 2, far from port 1")
    g.place("sht", "b15_sht40", 169.6, 76.4, why="humidity sensor on the left short edge, 26 mm from the vent")
    g.place("mcu", "b08_mcu", 96.2, 0.8, side="bottom", why="MCU under the board (unchanged)")
    # ---- screws (enclosure's accepted positions, exchange 29); H8 has to stand in a free pocket of the boost, H9 in the place the hub keeps free
    top = min(H - 3.5, 88.5 + 5.0)
    g.screw("H1", 34.2, 8.0, (35.2, 8.0), "as accepted (exchange 29)")
    g.screw("H2", 158.82, 8.0, (160.0, 8.0), "as accepted")
    g.screw("H3", 3.5, 35.0, (3.5, 30.0), "as accepted")
    g.screw("H4", 170.5, 30.0, (170.5, 30.0))
    g.screw("H5", 3.5, top, (3.5, 88.5), "as accepted")
    g.screw("H6", 170.5, top, (170.5, 88.5), "as accepted")
    g.screw("H7", 60.0, top, (60.0, 88.5), "as accepted")
    tp, bp = g.parts("top"), g.parts("bottom")
    best = None
    for iy in range(-20, 21):
        for ix in range(-20, 21):
            x, y = 104.5 + ix * 0.25, 88.5 + iy * 0.25
            if math.hypot(x - 104.5, y - 88.5) > 5.0 or y > H - 3.25 or any(fp.pt_rect(x, y, q["r"]) < 3.25 + 0.1 for _, q in tp):
                continue
            sc = math.hypot(x - 107.2, y - 92.7)      # as near the accepted (107.2, 92.7) as a free place allows
            if best is None or sc < best[0]:
                best = (sc, x, y)
    if best:
        g.screw("H8", best[1], best[2], (104.5, 88.5), "in a free pocket of the boost; the accepted position was (107.2, 92.7): MOVED %.1f mm from it" % best[0])
    else:
        g.screw("H8", 107.2, min(H - 4.3, 92.7), (104.5, 88.5), "accepted position; NO free pocket found, parts stand in its keep-out")
    best = None
    for iy in range(0, 41):
        for ix in range(0, 65):
            x, y = 90.0 + ix * 0.25, 40.0 + iy * 0.25
            if any(fp.pt_rect(x, y, q["r"]) < 3.25 + 0.1 for _, q in tp) or any(fp.pt_rect(x, y, q["r"]) < 3.5 + 0.1 for _, q in bp):
                continue
            sc = abs(y - 40.25) * 3 + abs(x - 94.75)     # as near the accepted (94.75, 40.25) as the hub's free place allows
            if best is None or sc < best[0]:
                best = (sc, x, y)
    if best:
        g.screw("H9", best[1], best[2], (98.0, 45.0), "NINTH post in the place the folded hub keeps free; accepted position was (94.75, 40.25)")
    g.reserve("tp_mcu", (round(hx1 + 4.1, 2), 61.0, round(hx1 + 4.1 + 17.5, 2), 66.75), "mcu", "top-side test pads and SWD pads of the MCU, through-connected; between the always-on supply and the boost")
    g.furniture()
    g.L["leads"] = [dict(module=m, ref=r, what=c5.LEAD_RULES[r][0], start=list(c5.LEAD_RULES[r][1][1:]) if c5.LEAD_RULES[r][1][0] == "point" else [g.find(c5.LEAD_RULES[r][1][1])[1]["cx"], 0.0])
                    for m, r in (("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("hub", "J101"), ("button", "J1701"))]
    buses(g)
    return g


def buses(g):
    P = g.P
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    mb = P["mcu"].box
    g.L["junctions"] = {"MCU_3V3": [mb[0] + 18.0, mb[3] + 0.4]}
    g.L["junction_note"] = "MCU_* / J_* junctions stand at the edge of the MCU's underside box: an inner-2 lane goes down to the bottom layer there, inner 2 stays solid ground over the box. G_* junctions are the centres of ground via fields"
    # ---- 1. power on the outer layers
    g.route("USB", "MCU_USB_CONN_DP", "bottom", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts"}, quiet=True,
            extra=dict(ref_layer="inner2", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM", carries=["MCU_USB_CONN_DP", "MCU_USB_CONN_DM"]), why="USB pair on the BOTTOM next to inner 2 (solid ground here), from vias at the socket's ESD array to the MCU's series resistors")
    g.route("PV_CONN_P", "PV_CONN_P", "top", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", port="PV_CONN_P"), why="PV + from the header's front-row pin up into the fuse")
    g.route("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", port="PV_NEG"), why="PV - round the right end of the header to the reverse-polarity FET")
    g.route("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", port="PV_POS"), why="protected PV + up into the charger's panel-side column")
    g.route("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="hub", net="BATA_P", ref="F301"), gates={"hub": "parts"}, why="battery + from the header's back-row pin straight up onto the fuse's pad above it")
    g.route("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", port="VBAT_SYS"), dict(module="hub", net="VBAT_SYS", ref="R501"), gates={"hub": "parts"},
            why="charger output on top from the charger's exit corner onto the shunt's system pad at the hub's right edge: one layer, no layer change")
    g.route("BAT_BANK_P1", "BAT_BANK", "bottom", 12.0, dict(module="hub", net="BAT_BANK", ref="R501"), dict(module="port1", net="BAT_BANK", ref="R401"),
            why="bank feed of port 1 on the BOTTOM from the shunt's bank pad (right end of the bank bar) to port 1's left end: the top is closed by the charger and the Pi regulator")
    g.route("BAT_BANK_P2", "BAT_BANK", "top", 6.0, dict(module="hub", net="BAT_BANK", ref="D301"), dict(module="port2", port="BAT_BANK"), width=3.25, gates={"hub": "parts"}, extra=dict(doubled_with="BAT_BANK_P2_B"),
            why="bank feed of port 2, TOP copy, 3.25 mm (3.0 needed for half of 12 A, trace_widths.md): from the bank bar down the free strip left of the hub into port 2's right end")
    g.route("BAT_BANK_P2_B", "BAT_BANK", "bottom", 6.0, dict(module="hub", net="BAT_BANK", ref="D301"), dict(module="port2", port="BAT_BANK"), width=3.25, extra=dict(doubled_with="BAT_BANK_P2"),
            why="bank feed of port 2, BOTTOM copy, the other half of the 12 A")
    n0 = len(g.L["unrouted"])
    if not g.route("PORT1", "P1_PORT", "bottom", 12.0, dict(module="port1", port="PORT+ to the dock"), dict(module="conn_dockR", net="P1_PORT"), why="port 1 output on the BOTTOM straight down onto the dock header's pin"):
        del g.L["unrouted"][n0:]
        if not g.route("PORT1", "P1_PORT", "bottom", 12.0, dict(module="port1", net="P1_PORT"), dict(module="conn_dockR", net="P1_PORT"), why="port 1 output on the BOTTOM from the nearest pad of the port node that a strip clear of the sense parts can reach, down onto the dock header's pin"):
            del g.L["unrouted"][n0:]
            g.relax = ("port1",)
            g.route("PORT1", "P1_PORT", "bottom", 12.0, dict(module="port1", port="PORT+ to the dock"), dict(module="conn_dockR", net="P1_PORT"),
                    why="port 1 output on the BOTTOM straight down onto the dock header's pin, UNDER port 1's own sense parts (as R4): no 6.25 mm strip clear of them exists in this module; the checker fails it under 'under bus'")
            g.relax = ()
    g.route("PORT2", "P2_PORT", "bottom", 12.0, dict(module="port2", port="PORT+ to the dock"), dict(module="conn_dockL", net="P2_PORT"), why="port 2 output on the BOTTOM from its left end down onto the dock L pin: it was 101 mm")
    g.route("VLOAD_SL", "VLOAD", "top", 7.5, dict(module="hub", net="VLOAD", ref="Q602"), dict(module="switch", net="VLOAD", ref="Q1201"), gates={"hub": "parts", "switch": "parts"},
            why="load bus to the Starlink input switch in the strip between the hub and the boost. The switch stands right of the load exit: this run goes back about 20 mm")
    g.route("SL_VIN", "SL_VIN", "top", 7.5, dict(module="switch", port="SL_VIN"), dict(module="boost", port="SL_VIN"), why="switch output into the boost's input end beside it")
    g.route("5V_PI", "+5V_PI", "top", 5.0, dict(module="pi", port="+5V_PI"), dict(module="conn_pi", net="+5V_PI"), why="+5V_PI straight down onto the header's +5 V pins (as R4)")
    fields(g)
    # ---- 1b. the two inner-2 buses
    n0 = len(g.L["unrouted"])
    if not g.route("SL_OUT", "SL_OUT", "inner2", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=4.0,
                   why="30 V to the Starlink header on inner 2 (4 mm for 2.2 A on the thin layer), from the boost's output at its left end down the left part of the board onto the header's through-hole pins"):
        del g.L["unrouted"][n0:]
        g.route("SL_OUT", "SL_OUT", "bottom", 2.2, dict(module="boost", net="SL_OUT"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=0.75,
                why="30 V to the Starlink header on the BOTTOM, 0.75 mm (0.6 needed on an outer layer): no 4 mm inner-2 strip is free")
    # Pi feed: bottom (1.0 mm, 0.8 needed) in the strip between the hub and the boost to a via field in the free zone right of the hub, then a short
    # 5 mm inner-2 shape under the charger output and the port 1 feed onto the Pi regulator's top edge. In one inner-2 piece it walls inner 2 off (R4, H1).
    sw = g.P["switch"].box
    g.L["junctions"]["PI_HOP"] = [round(sw[0] + 4.0, 2), round(sw[1] - 4.5, 2)]
    n0 = len(g.L["unrouted"])
    c1 = g.route("VLOAD_PI_B", "VLOAD", "bottom", 2.7, dict(module="hub", net="VLOAD"), dict(junction="PI_HOP"), width=1.0, why="load bus to the Pi regulator, first part on the BOTTOM (1.0 mm; 0.8 needed) from the hub's load exit to a via field right of the hub")
    c2 = g.route("VLOAD_PI", "VLOAD", "inner2", 2.7, dict(junction="PI_HOP"), dict(module="pi", port="VLOAD"), width=5.0, why="load bus to the Pi regulator, last part: 5 mm inner-2 shape (layer_count.md) under the charger output and the port 1 feed onto the Pi regulator's top edge") if c1 else None
    if not (c1 and c2):
        del g.L["unrouted"][n0:]
        for c_ in (c1, c2):
            if c_:
                g.L["corridors"].remove(c_)
        del g.L["junctions"]["PI_HOP"]
        c = g.route("VLOAD_PI", "VLOAD", "inner2", 2.7, dict(module="hub", net="VLOAD"), dict(module="pi", port="VLOAD"), width=5.0,
                    why="load bus to the Pi regulator on inner 2 as ONE 5 mm shape (layer_count.md): the two-part way (bottom, then a short inner-2 hop) found no strip")
    fields(g)
    # ---- 2. lanes (inner 2, else bottom): the named ones first, then every other net that must have a lane
    lane = 0.5
    g.route("AON_PV", "PV_POS", "inner2", 0.15, dict(module="pv", net="PV_POS", ref="D201"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply (87 V net): long now, the supply stands left of the hub")
    g.route("AON_BAT", "VBAT_SYS", "inner2", 0.15, dict(module="hub", net="VBAT_SYS", ref="TP501"), dict(module="aon", net="VBAT_SYS"), width=lane, why="battery leg of the always-on supply")
    g.route("3V3_AON", "+3V3_AON", "inner2", 0.15, dict(module="aon", net="+3V3_AON", ref="C707"), dict(junction="MCU_3V3"), width=lane, why="+3V3_AON to the MCU")
    g.route("5V_AM", "+5V_PI", "inner2", 0.5, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="audiomoth", port="+5V_PI"), width=lane, why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm on inner 2 (0.5 A)")
    lanes(g, order=(("pisig", "conn_pi"), ("pisig", "mcu"), ("hub", "charger"), ("charger", "mcu"), ("port1", "mcu"), ("port2", "shared"), ("port2", "mcu"), ("hub", "mcu"), ("port1", "shared")))
    # ---- 3. ground returns (after the lanes: a return that finds no bottom strip is drawn in the inner-1 plane): beside each bus, between ground via fields or through-hole ground pins
    ret2(g, "BATA", a=gnd("conn_battery"), why="battery return: from a ground via field at the fuse end of the bus into the minus pin = the star ground")
    ret2(g, "PV_POS")
    ret2(g, "PV_CONN_P", a=None, b=None)
    ret2(g, "PV_NEG")
    ret2(g, "VBAT_SYS")
    ret2(g, "BAT_BANK_P1")
    ret2(g, ["BAT_BANK_P2", "BAT_BANK_P2_B"], amps=12.0)
    ret2(g, "PORT1", b=gnd("conn_dockR"))
    ret2(g, "PORT2", b=gnd("conn_dockL"))
    ret2(g, "VLOAD_SL")
    ret2(g, "SL_VIN")
    ret2(g, "5V_PI", b=gnd("conn_pi"))
    ret2(g, "SL_OUT", b=gnd("conn_starlink"))
    ret2(g, ["VLOAD_PI_B", "VLOAD_PI"] if any(c_["id"] == "VLOAD_PI_B" for c_ in g.L["corridors"]) else "VLOAD_PI")
    fields(g)


def main():
    args = sys.argv[1:]
    H = 97.0
    folder = None
    if "--try" in args:
        H = float(args[args.index("--try") + 1])
        folder = os.path.join(ROOT, "out", "tmp")
    of = args[args.index("--outline") + 1] if "--outline" in args else None      # round 7: the same arrangement on an outline file (the rectangle proof: state/placement/outline_R97.json)
    if of and not folder:
        folder = os.path.join(ROOT, "out", "tmp")
    g = arrange("R5_min", H, "fifth round, reduced scope (no environment port, no spare outputs): folded hub, port 2 behind dock L, boost across the top (%.0f mm deep)" % H, of)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    return [f]


if __name__ == "__main__":
    fs = main()
    print("wrote", ", ".join(os.path.relpath(f, ROOT) for f in fs))
