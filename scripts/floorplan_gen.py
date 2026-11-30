#!/usr/bin/env python3
"""Generator of the fourth-round packings: state/placement/layout_R4.json and layout_R4_min.json. Files only, no KiCad.

  .venv/bin/python scripts/floorplan_gen.py              # write both layouts, then run scripts/floorplan_pack.py on them
  .venv/bin/python scripts/floorplan_gen.py --try 92     # write the same arrangements at another depth to a scratch folder (out/tmp), for the depth report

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

ROOT = fp.ROOT
MODS = fp.load_modules()
W = fp.BOARD_W
G = 0.25          # raster cell, mm
STEP = 1          # router node pitch in cells (0.25 mm)
TURN = 6.0        # cost of a bend, mm (keeps the corridors to a few rectangles)


class Raster:
    def __init__(self, H):
        self.nx, self.ny = int(round(W / G)), int(round(H / G))
        self.c = [bytearray(self.nx) for _ in range(self.ny)]
        self.S = None

    def rect(self, r, infl=0.0):
        x0 = max(0, int(math.floor((r[0] - infl) / G + 1e-6)))
        x1 = min(self.nx, int(math.ceil((r[2] + infl) / G - 1e-6)))
        y0 = max(0, int(math.floor((r[1] - infl) / G + 1e-6)))
        y1 = min(self.ny, int(math.ceil((r[3] + infl) / G - 1e-6)))
        if x1 <= x0:
            return
        one = b"\x01" * (x1 - x0)
        for y in range(y0, y1):
            self.c[y][x0:x1] = one

    def disc(self, cx, cy, rad):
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
        if x0 < 0 or y0 < 0 or x1 > W or y1 > self.ny * G:
            return False
        a, b = int(math.floor(x0 / G + 1e-6)), int(math.ceil(x1 / G - 1e-6))
        c, d = int(math.floor(y0 / G + 1e-6)), int(math.ceil(y1 / G - 1e-6))
        S = self.S
        return S[d][b] - S[c][b] - S[d][a] + S[c][a] == 0


class Gen:
    def __init__(self, name, H, title, dropped=()):
        self.H, self.T = H, H - fp.EDGE
        self.L = dict(option=name, arrangement="P", board={"w": W, "h": H}, one_sided=False, title=title, modules=[], reserved=[], dropped=list(dropped),
                      unplaced=[], no_lead=[], screws=[], rests=[], lid_blocks=[], lid_blocks_3p5=[], pedestals=[], bosses=[], star_ground=None, leads=[],
                      corridors=[], chains=[], junctions={}, unrouted=[], notes=[])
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
        L, H = self.L, self.H
        tp, bp = self.parts("top"), self.parts("bottom")
        # pedestals over the two power inductors, lid blocks from the modules
        for ref, what in (("L101", "charger inductor L101"), ("L1201", "boost inductor L1201")):
            p, q = self.find(ref)
            if q:
                b = q["body"]
                L["pedestals"].append(dict(xb0=round(b[0] - 0.5, 2), yb0=round(b[1] - 0.5, 2), xb1=round(b[2] + 0.5, 2), yb1=round(b[3] + 0.5, 2), clear=9.0,
                                           what=what + " (pad to the pedestal); the FET pairs have their own lid blocks"))
        for p in self.P.values():
            for lb in p.lids:
                r = lb["r"]
                L["lid_blocks"].append(dict(name=lb["name"], xb0=round(r[0], 2), yb0=round(r[1], 2), xb1=round(r[2], 2), yb1=round(r[3], 2), clear_mm=2.0, pad_mm=1.0,
                                            max_part_mm=1.2, fets=lb["fets"], area_mm2=round((r[2] - r[0]) * (r[3] - r[1]), 1)))
        # lid bosses: the pair nearest to the enclosure's (8.05, 138.0) that has nothing too tall under it and stays 3 mm from every lid block
        best = None
        for i in range(0, 2 * 150):
            a = 0.75 + i * 0.5
            for j in range(200, 261):
                b = a + j * 0.5
                if b + 9 > W - 0.75:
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
                    sc = abs(a - 8.05) + abs(b - 138.0)
                    if best is None or sc < best[0]:
                        best = (sc, a, b)
        if best:
            L["bosses"] = [[round(best[1], 2), round(best[1] + 9, 2)], [round(best[2], 2), round(best[2] + 9, 2)]]
            L["bosses_note"] = "enclosure's pair is Xb 8.05..17.05 and 138.0..147.0; this is the nearest pair with nothing too tall under it, 3 mm from lid blocks and clear of the screw heads"
        else:
            L["bosses"] = [[8.05, 17.05], [138.0, 147.0]]
            L["bosses_note"] = "NO passing pair found; the enclosure's pair is entered"
        # second lid-block rule: 3.5 mm above the board, parts up to 2.2 mm under it; grown from the first block in 0.25 mm steps, capped at 20 x 15 mm (thermal.md's block)
        blocks = []
        for lb in L["lid_blocks"]:
            r = [lb["xb0"], lb["yb0"], lb["xb1"], lb["yb1"]]

            def ok(rr):
                if rr[0] < 0.5 or rr[1] < 0.5 or rr[2] > W - 0.5 or rr[3] > H - 0.5:
                    return False
                if any(q["h"] > fp.LID_B_H + 1e-6 and fp.ov(q["body"], rr) for p, q in tp):
                    return False
                if any(fp.rect_gap(rr, (a, H - fp.BOSS_DEPTH, b, H)) < 3.0 for a, b in L["bosses"]):
                    return False
                if any(fp.pt_rect(s["xb"], s["yb"], rr) < 3.5 + 3.0 for s in L["screws"]):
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
            L["lid_blocks_3p5"].append(dict(name=lb["name"], xb0=round(r[0], 2), yb0=round(r[1], 2), xb1=round(r[2], 2), yb1=round(r[3], 2), clear_mm=3.5, pad_mm=1.5, max_part_mm=2.2,
                                            fets=lb["fets"], area_mm2=round((r[2] - r[0]) * (r[3] - r[1]), 1)))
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
            for iy in range(0, 80):
                for ix in range(-24, int((p.box[2] - p.box[0]) * 2) + 25):
                    x, y = p.box[0] + ix * 0.5, p.box[3] + 2.5 + iy * 0.5 - 10.0
                    if not (2.5 <= x <= W - 2.5 and 2.5 <= y <= H - 2.5) or fp.pt_rect(x, y, p.box) > fp.REST_NEAR - 2.0:
                        continue
                    rr = (x - 2, y - 2, x + 2, y + 2)
                    if any(fp.pt_rect(x, y, d["r"]) < 2.0 + 0.6 for _, _, d in th):
                        continue
                    if any(fp.pt_rect(x, y, q["r"]) < 2.0 + 0.1 for _, q in bp):
                        continue
                    if fp.band_hit(rr, False) or fp.band_hit(rr, True):
                        continue
                    if any(math.hypot(x - s["xb"], y - s["yb"]) < 5.6 for s in L["screws"]) or any(math.hypot(x - s["xb"], y - s["yb"]) < 4.5 for s in L["rests"]):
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
    def raster(self, layer, net, gates, ends, hv, same_ok=()):
        L, H = self.L, self.H
        R = Raster(H)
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
                    R.rect(p.box, infl)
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
                if q["kind"].split("#")[0] in ("HTSSOP20", "SOPWR8", "RGR20", "QFN36_5x6", "RPA10"):
                    R.rect(q["body"])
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
                R.rect((r["xb0"], r["yb0"], r["xb1"], r["yb1"]), 0.55 if (hv or other_hv) and cn != net else 0.05)
        e = fp.CU_EDGE
        for rr in ((0, 0, W, e), (0, H - e, W, H), (0, 0, e, H), (W - e, 0, W, H)):
            R.rect(rr)
        R.seal()
        return R

    def target(self, e):
        """Points a corridor end may stand on: the port point, the pads of a net, or a junction."""
        if "junction" in e:
            return [tuple(self.L["junctions"][e["junction"]])]
        if "net" in e:
            ds = self.pads(e["module"], e["net"], e.get("ref"))
            big = [d for d in ds if (d["r"][2] - d["r"][0]) * (d["r"][3] - d["r"][1]) >= 0.5] or ds
            return [(d["x"], d["y"]) for d in big]
        pp = self.P[e["module"]].port(e["port"])
        return [(pp["bx"], pp["by"])]

    def route(self, cid, net, layer, amps, frm, to, width=None, gates=None, ends=(), returns_for=None, why="", start_ok=None, end_ok=None, extra=None, same_ok=(), via=()):
        outer = layer in ("top", "bottom")
        need = max(fp.width_for(amps, outer), 0.2)
        req = {r[0]: r for r in fp.REQUIRED}
        if cid in req and outer:
            need = max(need, req[cid][1])
        w = width or need
        w = math.ceil(w * 4 - 1e-9) / 4.0          # widths on the 0.25 mm raster
        gates = dict(gates or {})
        hv = "PV" in cid or fp.intent()["v"].get(net, 0) > fp.HV_V
        ends = list(ends)
        for e in (frm, to):
            if "module" in e and "net" in e and e["module"] not in gates and self.P[e["module"]].side == {"top": "top", "bottom": "bottom"}.get(layer):
                gates[e["module"]] = None        # ends ON a pad of that module: its box does not stop the corridor (it is named in `through`)
            if "module" in e and e["module"] not in ends:
                ends.append(e["module"])
        R = self.raster(layer, net, gates, ends, hv, same_ok)
        h = w / 2
        pitch = STEP * G
        nxn, nyn = int(W / pitch) + 1, int(self.H / pitch) + 1

        def nodes_at(pts, okf):
            out = []
            for (tx, ty) in pts:
                for iy in range(int((ty - h - 1.0) / pitch), int((ty + h + 1.0) / pitch) + 2):
                    for ix in range(int((tx - h - 1.0) / pitch), int((tx + h + 1.0) / pitch) + 2):
                        x, y = ix * pitch, iy * pitch
                        if not R.free(x - h, y - h, x + h, y + h):
                            continue
                        if fp.pt_rect(tx, ty, (x - h, y - h, x + h, y + h)) > 0.85:
                            continue
                        if okf and not okf(x, y, tx, ty):
                            continue
                        out.append((ix, iy, tx, ty))
            return out
        S, E = nodes_at(self.target(frm), start_ok), nodes_at(self.target(to), end_ok)
        if (not S or not E) and os.environ.get("GEN_DEBUG"):
            print("DEBUG %s: start targets %s -> %d nodes; far targets %s -> %d nodes" % (cid, [(round(a, 1), round(b, 1)) for a, b in self.target(frm)][:4], len(S), [(round(a, 1), round(b, 1)) for a, b in self.target(to)][:4], len(E)))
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
                    if not (0 <= jx < nxn and 0 <= jy < nyn) or not isfree(jx, jy):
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
            for iy in range(int((vy - 3) / pitch), int((vy + 3) / pitch) + 1):
                for ix in range(int((vx - 3) / pitch), int((vx + 3) / pitch) + 1):
                    if 0 <= ix < nxn and 0 <= iy < nyn and isfree(ix, iy):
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
# The arrangement (fourth round). Xb 0 = right end seen from the part side, Yb 0 = lower (connector) edge.
# =====================================================================================================================
def arrange(name, H, full, title):
    g = Gen(name, H, title, dropped=() if full else ("ui_env", "b13_spares", "conn_spare"))
    T = g.T
    ch = MODS["b01_charger_a"]["bounding_box"]
    # ---- right half: PV and dock R in bay R, Pi harness in the Pi stretch, charger across the top
    g.place("conn_pv", "conn_pv", 7.0, 3.0, why="PV header in bay R")
    g.place("conn_dockR", "conn_dock", 24.5, 3.0, instance="R", why="dock R header in bay R, 2.7 mm from the PV header: the PV + strip comes up between them")
    g.place("conn_pi", "conn_pi", 57.36, 4.5, why="Pi harness header at the left end of the Pi stretch, next to the battery header")
    g.place("pv", "b02_pv", 7.0, 28.9, rot=90, why="PV protection behind the PV header, 3.4 mm above it: both PV wires leave the header's FRONT-row pins sideways (the back row stands behind them), come up at the two ends of the header and jog into the block from below; PV_POS and ground leave upward into the charger's panel-side column")
    g.place("port1", "b04_port", 24.7, 26.3, instance="1", why="port 1 behind dock R: bank feed in at its left end, PORT+ out at its right end over the dock pin")
    g.place("pi", "b10_pi_a", 57.4, 18.4, why="Pi regulator directly behind the Pi harness header (CRITIC H3): VLOAD in on top, +5V_PI out below onto the header's +5 V pins")
    g.place("charger", "b01_charger_a", 0.8, T - ch["h"], rot=180, why="charger turned 180 (the only handedness, module note): PV column at the right end, IC side on the top edge, polymers toward the lower edge, output corner at its lower left, toward the hub")
    # ---- battery, hub, loads to the left
    g.place("conn_battery", "conn_battery", 87.0, 3.0, why="battery A header in its window Xb 84 to 98")
    g.place("hub", "b03_hub", 86.7, 25.5, rot=180, why="hub over the battery header: fuse end and the pack-A NTC header at the right, load end at the left (bay L side). Turned 180 its bank and charger nodes open toward the lower edge")
    g.place("conn_dockL", "conn_dock", 149.15, 3.0, instance="L", why="dock L header in bay L")
    g.place("conn_starlink", "conn_starlink", 162.09, 0.0, why="Starlink header at the outer end of bay L")
    g.place("coin", "ui_coin", 118.9, 0.75, rot=90, why="coin cell clip on the lower edge in the no-plug stretch; the cell slides toward Xb 99 over bare board")
    g.place("usb", "ui_usb", 136.7, 0.8, why="vertical service USB-C on the lower edge at the left end of the no-plug stretch, beside the MCU")
    g.place("switch", "b12_switch", 138.3, 47.8, rot=90, why="Starlink input switch upright above the hub's load end: VLOAD in from below, SL_VIN out on top")
    g.place("boost", "b12_boost_a", 78.2, 51.5, why="30 V boost above the hub, input end at the left beside the switch, 3 mm from the charger and the Pi regulator")
    g.place("port2", "b04_port", 134.5, T - 18.5, rot=180, instance="2", why="port 2 on the top edge at the left: bank feed in at its right end, PORT+ out at its left end and down the left end to dock L")
    g.place("audiomoth", "ui_audiomoth", 155.8, 33.4, rot=90, why="AudioMoth port at the left end, lead header lowest (enclosure side's wish, exchange 26)")
    g.place("button", "ui_button", 158.9, 64.2, rot=90, why="button header at the left end above the AudioMoth port")
    g.place("sht", "b15_sht40", 169.6, 87.4, why="humidity sensor on the left short edge (vent end), 25 mm or more from every hot part")
    g.place("shared", "b04_shared", 78.4, 81.3, why="port references on the top edge at the right end of the boost's row (on TOP: no underside place is left that is clear of the fuse's joints and the rail band)")
    g.place("pisig", "b11_pi_sig", 110.48, T - 9.95, why="Pi harness signal cluster on the top edge (the place beside the harness header is taken by the always-on supply)")
    # ---- under the board
    g.place("mcu", "b08_mcu", 96.2, 0.8, side="bottom", why="MCU under the board between the battery header's joints and the left rail band, below the fuse's joints; the service USB-C stands beside it")
    if full:
        g.place("conn_spare1", "conn_spare", 39.0, 0.0, instance="1", why="spare 1 header in the Pi stretch")
        g.place("conn_spare2", "conn_spare", 48.18, 0.0, instance="2", why="spare 2 header in the Pi stretch")
        g.L["unplaced"].append(dict(module="b13_spares", why="no free 34.8 x 12.9 mm place: the top edge above the boost holds the port references, the Pi signal cluster and the MCU's test pads"))
        g.L["unplaced"].append(dict(module="ui_env", why="no free 9.5 x 23.2 mm (or 23.2 x 9.5) place; the enclosure has no socket for it (exchanges 23 to 25)"))
        g.L["unplaced"].append(dict(module="b07_aon", why="with the spare headers in the Pi stretch its place (Xb 36.0 to 52.8, Yb 0.75 to 26.05) is taken; no other place 3 mm from the charger, boost and Pi regulator is left"))
    else:
        g.place("aon", "b07_aon", 57.4 - 3.05 - MODS["b07_aon"]["bounding_box"]["h"], 0.75, rot=90, why="always-on 3.3 V on TOP in the Pi stretch right of the Pi header (no underside place is clear of the rail band and 3 mm from the Pi regulator): 4.5 mm from the Pi regulator, PV-voltage parts 6 mm or more from the dock R and Pi headers")
    # ---- screws: the shell's eight (top-edge ones 3.5 mm from the top edge), the alternative (80, 88.5) for (60, 88.5), and the ninth post
    top = min(H - 3.5, 88.5 + 5.0)
    g.screw("H1", 34.2, 8.0, (35.2, 8.0), "moved 1.0 mm toward the dock R header: clear of the always-on supply")
    g.screw("H2", 158.82, 8.0, (160.0, 8.0), "moved 1.2 mm to stand between the dock L and Starlink headers")
    g.screw("H3", 3.5, 35.0, (3.5, 30.0), "moved 5 mm up: the PV - strip comes round the right end of the PV header under its old place")
    g.screw("H4", 170.5, 30.0, (170.5, 30.0))
    g.screw("H5", 3.5, top, (3.5, 88.5), "in the charger's free corner")
    g.screw("H6", 170.5, top, (170.5, 88.5))
    g.screw("H7", 60.0, top, (60.0, 88.5), "at the enclosure's own position, in a place kept free in the charger's quiet side; the ALTERNATIVE (80, 88.5) leaves the charger's middle 49 mm from a screw")
    g.screw("H8", 107.2, min(H - 4.3, 92.7), (104.5, 88.5), "moved 5 mm up and left: the middle of the left half stays within 45 mm of a screw")
    # ninth post: any point of the window whose 6.5 mm circle is free of part courtyards on top and whose 7 mm post is free underneath
    tp, bp = g.parts("top"), g.parts("bottom")
    best = None
    for iy in range(0, 41):
        for ix in range(0, 65):
            x, y = 90.0 + ix * 0.25, 40.0 + iy * 0.25
            if any(fp.pt_rect(x, y, q["r"]) < 3.25 + 0.1 for _, q in tp) or any(fp.pt_rect(x, y, q["r"]) < 3.5 + 0.1 for _, q in bp):
                continue
            sc = abs(y - 40.2) * 3 + abs(x - 98.0)     # as low in the window as it goes: at Yb 40 the post also covers the lower edge between the two lower screws
            if best is None or sc < best[0]:
                best = (sc, x, y)
    if best:
        g.screw("H9", best[1], best[2], (98.0, 45.0), "NINTH post in the window Xb 90..106, Yb 40..50")
    else:
        g.L["notes"].append("ninth post: no point of the window Xb 90..106, Yb 40..50 has a free 6.5 mm circle on top")
    # relay strips for the underside modules (not in the coin cell's path)
    g.reserve("tp_mcu", (84.0, T - 6.1, 100.5, T - 0.1), "mcu", "top-side test pads and SWD pads of the MCU, through-connected; on the top edge, NOT in the coin cell's path")
    g.furniture()
    g.L["no_lead"] = []
    g.L["leads"] = [
        dict(module="audiomoth", ref="J1401", what="AudioMoth M8 lead", start=[195, 27]),
        dict(module="audiomoth", ref="J1402", what="Pi-USB cable to the AudioMoth port (inside the box)", start=[110, 0], max_mm=80, max_note="internal cable from the Pi's USB sockets (Xb 98.5 to 120 below the lower edge): 80 mm is the third round's figure"),
        dict(module="port2", ref="J432", what="wing L NTC pair (with the dock L lead)", start=[152.35, 25.25], max_mm=80, max_note="inside the box, from the back of the dock L header: port 2 stands on the top edge, 80 mm is MY figure for this internal pair"),
        dict(module="port1", ref="J402", what="wing R NTC pair (with the dock R lead)", start=[26.2, 25.25]),
        dict(module="hub", ref="J101", what="pack-A NTC pair (with the battery leads)", start=[92.1, 25.25]),
        dict(module="button", ref="J1701", what="panel button lead", start=[195, 54]),
    ]
    buses(g, full)
    return g


def buses(g, full):
    P = g.P
    bank = dict(module="hub", net="BAT_BANK", ref="R501")
    gnd = lambda m, ref=None: dict(module=m, net="GND", **({"ref": ref} if ref else {}))
    mb = P["mcu"].box
    hb, bb = P["hub"].box, P["boost"].box
    g.L["junctions"] = {"MCU_P1": [mb[0] + 14.0, mb[3] + 1.2], "MCU_P2": [mb[2] - 4.0, mb[3] + 1.2], "MCU_3V3": [mb[0] + 18.0, mb[3] + 1.2],
                        "VBAT_DOWN": [131.0, round((hb[3] + bb[1]) / 2, 2)]}
    g.L["junction_note"] = "MCU_P1 / MCU_P2 / MCU_3V3 are the points at the edge of the MCU's underside box where an inner-2 lane goes down to the bottom layer: inner 2 stays solid ground over the box itself (CRITIC H1)"
    # ---- the USB pair first: it is short and has one way to go
    g.route("USB", "MCU_USB_CONN_DP", "bottom", 0.05, dict(module="usb", net="MCU_USB_CONN_DP", ref="D1801"), dict(module="mcu", net="MCU_USB_CONN_DP"), width=1.0, gates={"mcu": "parts"},
            extra=dict(ref_layer="inner2", pair="MCU_USB_CONN_DP / MCU_USB_CONN_DM"), why="USB pair on the BOTTOM next to inner 2 (solid ground here), from vias at the socket's ESD array to the MCU's series resistors: the MCU is under the board")
    # ---- PV side
    g.route("PV_CONN_P", "PV_CONN_P", "top", 7.3, dict(module="conn_pv", net="PV_CONN_P"), dict(module="pv", port="PV_CONN_P"), why="PV + from the header's front-row pin 3, out at the left end of the header and up into the fuse")
    g.route("PV_NEG", "PV_NEG", "top", 7.3, dict(module="conn_pv", net="PV_NEG"), dict(module="pv", port="PV_NEG"), why="PV - from the header's front-row pin 1, round the right end of the header to the reverse-polarity FET")
    g.route("PV_POS", "PV_POS", "top", 7.3, dict(module="pv", port="PV_POS"), dict(module="charger", port="PV_POS"), why="protected PV + up into the head of the charger's panel-side column")
    g.ret("PV_POS", gnd("charger"), gnd("pv"), why="PV return: from the charger's ground at the panel-side column to the reverse-polarity FET's source")
    g.ret("PV_CONN_P", gnd("pv"), gnd("charger"), why="second strip of the PV return (the header wires themselves are a pair: the return of PV + is PV -, drawn as PV_NEG)")
    g.ret("PV_NEG", gnd("pv"), gnd("charger"), why="third strip of the PV return")
    # ---- battery side. Bottom layer: these cross under blocks that stand in the way on top (see PACKING.md, layer departures)
    g.route("BATA", "BATA_P", "top", 7.0, dict(module="conn_battery", net="BATA_P"), dict(module="hub", net="BATA_P", ref="F301"), gates={"hub": "parts"}, why="battery + from the header's back-row pin straight up to the fuse")
    g.ret("BATA", gnd("hub"), gnd("conn_battery"), layers=("bottom",), why="battery return from the hub's nearest ground pad into the minus pin = the star ground. The pin is boxed in by the + pin behind it, the two presence pins beside it and the fuse's joints: the strip has to go round them")
    g.route("VBAT_SYS", "VBAT_SYS", "top", 8.0, dict(module="charger", port="VBAT_SYS"), dict(junction="VBAT_DOWN"),
            why="charger output on top from the charger's exit corner along the strip above the Pi regulator and the hub to a via field left of the bank node")
    g.route("VBAT_SYS_B", "VBAT_SYS", "bottom", 8.0, dict(junction="VBAT_DOWN"), dict(module="hub", net="VBAT_SYS", ref="R501"),
            why="charger output, last 18 mm on the BOTTOM under the hub to the shunt's system pad: on top the hub's own parts stand between its top edge and the pad")
    g.route("BAT_BANK_P1", "BAT_BANK", "bottom", 12.0, dict(module="hub", net="BAT_BANK", ref="Q302"), dict(module="port1", port="BAT_BANK"),
            why="bank feed of port 1 on the BOTTOM from the bank node (Q302's drain) to port 1's left end. The 12 A run that doubles back (dock R is in bay R, the battery in the middle)")
    g.route("BAT_BANK_P2", "BAT_BANK", "bottom", 12.0, bank, dict(module="port2", port="BAT_BANK"), start_ok=lambda x, y, tx, ty: y >= ty + 3.0,
            why="bank feed of port 2 on the BOTTOM from the shunt's bank pad to port 2's right end")
    g.ret("BAT_BANK_P1", gnd("port1"), gnd("hub"))
    g.ret("BAT_BANK_P2", gnd("port2"), gnd("hub"))
    g.route("PORT1", "P1_PORT", "bottom", 12.0, dict(module="port1", port="PORT+ to the dock"), dict(module="conn_dockR", net="P1_PORT"),
            why="port 1 output on the BOTTOM from the TVS end straight down onto the dock header's back-row pin (the pin is a through-hole joint)")
    g.ret("PORT1", gnd("conn_dockR"), gnd("port1"))
    g.route("GND_PORT2", "GND", "bottom", 12.0, gnd("conn_dockL"), gnd("port2"), returns_for=["PORT2"], why="ground return of PORT2, drawn first: straight up from the dock L header's front-row pin")
    g.route("PORT2", "P2_PORT", "bottom", 12.0, dict(module="port2", port="PORT+ to the dock"), dict(module="conn_dockL", net="P2_PORT"),
            why="port 2 output on the BOTTOM from its left end down the left end of the board onto the dock L pin")
    # ---- loads
    g.route("VLOAD_SL", "VLOAD", "top", 7.5, dict(module="hub", port="VLOAD"), dict(module="switch", port="VLOAD"), why="load bus to the Starlink input switch, up the hub's left end")
    g.ret("VLOAD_SL", gnd("switch"), gnd("hub", "C602"))
    g.route("SL_VIN", "SL_VIN", "top", 7.5, dict(module="switch", port="SL_VIN"), dict(module="boost", port="SL_VIN"), why="switch output into the boost's input end")
    g.ret("SL_VIN", gnd("boost"), gnd("switch"))
    g.route("5V_PI", "+5V_PI", "top", 5.0, dict(module="pi", port="+5V_PI"), dict(module="conn_pi", net="+5V_PI"), why="+5V_PI from the ideal-diode FET straight down onto the header's +5 V pins")
    g.ret("5V_PI", gnd("conn_pi"), gnd("pi", "C1005"))
    g.L["junctions"]["SL_UP"] = [154.5, 55.0]
    g.route("SL_OUT", "SL_OUT", "inner2", 2.2, dict(module="boost", port="SL_30V / SL_OUT"), dict(junction="SL_UP"), width=4.0, via=[(100.0, 55.5)],
            why="30 V toward the Starlink header on inner 2 (4 mm for 2.2 A on the thin layer), under the boost's lower edge to a via field between the switch and the AudioMoth port. The boost's output end is at its right, the header in bay L: this run doubles back")
    g.route("SL_OUT_T", "SL_OUT", "top", 2.2, dict(junction="SL_UP"), dict(module="conn_starlink", net="SL_OUT", ref="J1201"), width=0.75,
            why="30 V, last part on top (0.75 mm, 0.6 needed) down the hub's left end to the Starlink header: on inner 2 it would have to cross the port 2 sense lane")
    g.ret(["VBAT_SYS", "VBAT_SYS_B"], gnd("hub"), gnd("charger"))
    g.ret(["SL_OUT", "SL_OUT_T"], gnd("conn_starlink"), gnd("boost"))
    # ---- small-signal lanes on inner 2 and the Pi feed. Lanes on one layer cannot cross, so the order under the hub is fixed by way points:
    # port 1 sense, +3V3_AON and the always-on battery leg run under the hub above the fuse's joints and drop to the MCU's box edge; the Pi feed runs
    # above the hub's top edge; the AudioMoth 5 V passes between them and under the hub's load exit.
    lane = 0.5
    g.route("TS", "CHG_TS", "inner2", 0.01, dict(module="hub", net="CHG_TS", ref="J101"), dict(module="charger", net="CHG_TS"), width=lane, via=[(67.0, 43.25)],
            why="pack-A NTC line from the header at the hub to the charger's TS divider: under the strip between the Pi regulator and the charger, then up under the charger's quiet side")
    g.route("P1_SENSE", "PORT1_ISENSE", "inner2", 0.01, dict(module="port1", net="PORT1_ISENSE"), dict(junction="MCU_P1"), width=1.5, via=[(88.0, 36.25), (108.0, 36.25)],
            why="port 1 sense bundle (current, voltage, references) to the MCU's ADC pins, 1.5 mm lane; down to the bottom layer at the edge of the MCU's box")
    g.route("P2_SENSE", "PORT2_ISENSE", "inner2", 0.01, dict(module="port2", net="PORT2_ISENSE"), dict(junction="MCU_P2"), width=1.5, via=[(171.5, 70.0), (156.5, 27.0)],
            why="port 2 sense bundle to the MCU's ADC pins, 1.5 mm lane: down the left end, then right above the dock L header")
    if "aon" in P:
        g.route("AON_PV", "PV_POS", "inner2", 0.15, dict(module="pv", net="PV_POS", ref="D201"), dict(module="aon", net="PV_POS"), width=lane, why="solar leg of the always-on supply (87 V net)")
        g.route("3V3_AON", "+3V3_AON", "inner2", 0.15, dict(module="aon", net="+3V3_AON", ref="C707"), dict(junction="MCU_3V3"), width=lane, via=[(88.0, 37.75), (112.0, 37.75)],
                why="+3V3_AON to the MCU (down to the bottom layer at the edge of the MCU's box)")
        g.route("AON_BAT", "VBAT_SYS", "inner2", 0.15, dict(module="hub", net="VBAT_SYS", ref="TP501"), dict(module="aon", net="VBAT_SYS"), width=lane,
                why="battery leg of the always-on supply")
    g.route("5V_AM", "+5V_PI", "inner2", 0.5, dict(module="pi", net="+5V_PI", ref="C1005"), dict(module="audiomoth", port="+5V_PI"), width=lane, via=[(145.0, 28.5), (154.0, 28.5)],
            why="+5V_PI to the AudioMoth port's VBUS switch, 0.5 mm on inner 2 (0.5 A)")
    g.route("VLOAD_PI", "VLOAD", "inner2", 2.7, dict(module="hub", port="VLOAD"), dict(module="pi", port="VLOAD"), width=5.0, via=[(149.5, 49.25), (76.0, 49.25)], start_ok=lambda x, y, tx, ty: y >= ty + 3.2,
            why="load bus to the Pi regulator on inner 2 as a 5 mm shape (layer_count.md), above the hub's top edge: doubles back from the hub's load end to the Pi stretch")
    g.ret("VLOAD_PI", gnd("pi"), gnd("hub"))
    g.L["chains"] = [
        dict(name="PV to the hub", buses=["PV_CONN_P", "PV_POS", "VBAT_SYS", "VBAT_SYS_B"]),
        dict(name="battery to port 1 (dock R)", buses=["BATA", "BAT_BANK_P1", "PORT1"]),
        dict(name="battery to port 2 (dock L)", buses=["BATA", "BAT_BANK_P2", "PORT2"]),
        dict(name="hub to Starlink", buses=["VLOAD_SL", "SL_VIN", "SL_OUT", "SL_OUT_T"]),
        dict(name="hub to the Pi", buses=["VLOAD_PI", "5V_PI"]),
    ]


def main():
    args = sys.argv[1:]
    H = 97.0
    folder = None
    if "--try" in args:
        H = float(args[args.index("--try") + 1])
        folder = os.path.join(ROOT, "out", "tmp")
    files = []
    for name, full, title in (("R4", True, "fourth round, everything: battery in the middle, charger 47 mm deep across the top right, Pi regulator behind its header"),
                              ("R4_min", False, "fourth round without the environment port and the spare outputs")):
        g = arrange(name, H, full, title + " (%.0f mm deep)" % H)
        files.append(g.save(folder))
        for u in g.L["unrouted"]:
            print("UNROUTED %s %s: %s" % (name, u["id"], u["why"]))
        for n in g.L["notes"]:
            print("NOTE %s: %s" % (name, n))
    return files


if __name__ == "__main__":
    fs = main()
    print("wrote", ", ".join(os.path.relpath(f, ROOT) for f in fs))
