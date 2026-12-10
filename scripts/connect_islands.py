"""Join the copper islands of each power net (kipython only).

For every net: KiCad's own connectivity (BuildConnectivity / GetConnectedItems) splits its pads into islands;
the islands are joined along a minimum spanning tree (distance = closest copper), each link by a multi-source
grid A* (route_astar.Router masks: KiCad clearances + the D-054 / D-079 DRU rules) from any free cell of the
one island's copper to any free cell of the other's.
Width per link:
- MAIN link (both islands hold copper beyond small pads: a pour or a power-part pad >= 3 mm2):
  the net's trace_widths.md width (power_zones.WIDTH), then 2/3 and 1/2 of it, never below 1.0 mm.
  Not routable at >= 1.0 mm: left open and reported (no thin track on a high-current path).
- FEED link (one island is only small pads: a decoupling cap, a sense / EN feed, an IC supply pin): 0.4 mm.
Kelvin sense tracks (0.25 mm) are never used as a start or goal, and are kept clear (route_astar).
Layers F.Cu + B.Cu (no power net on an inner layer: trace_widths.md 3), vias 0.85 / 0.3.
Use: kipython scripts/connect_islands.py BOARD OUT.jsonl [--nets a,b] [--write] [--small]
"""
import heapq
import json
import math
import sys

import numpy as np
import pcbnew

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from route_astar import Router, G, NM  # noqa: E402
from power_zones import WIDTH, full_name  # noqa: E402
from connect_power import SMALL  # noqa: E402

KELVIN_W = int(0.25 * NM)
# sense ends of the Kelvin pairs: never a start / goal of a power link (they must not join the bus there)
KELVIN_REFS = {"U502", "R103", "R104", "R105", "R106", "R502", "R503"}
KELVIN_PTS = set()


def kelvin_points(b):
    KELVIN_PTS.clear()
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() == KELVIN_W:
            KELVIN_PTS.add((t.GetStart().x, t.GetStart().y))
            KELVIN_PTS.add((t.GetEnd().x, t.GetEnd().y))


def is_kelvin(it):
    t = it.Type()
    if t == pcbnew.PCB_TRACE_T:
        return it.GetWidth() == KELVIN_W
    if t == pcbnew.PCB_VIA_T:
        p = it.GetPosition()
        return (p.x, p.y) in KELVIN_PTS
    if t == pcbnew.PCB_PAD_T:
        return it.GetParentFootprint().GetReference() in KELVIN_REFS
    return False


def island_items(b, net):
    c = b.GetConnectivity()
    pads = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname() == net]
    seen, isl = {}, []
    for p in pads:
        if id(p) in seen or p.m_Uuid.AsString() in seen:
            continue
        items = [p] + list(c.GetConnectedItems(p))
        k = len(isl)
        for it in items:
            seen[it.m_Uuid.AsString()] = k
        isl.append(items)
    return isl


def big(it):
    if it.Type() == pcbnew.PCB_ZONE_T:
        return True
    if it.Type() == pcbnew.PCB_PAD_T:
        fp = it.GetParentFootprint()
        if fp is not None and fp.IsDNP():
            return False        # a not-fitted link's pad carries nothing (JP103 / JP104 / JP302 ...)
        s = it.GetSize()
        return (s.x / NM) * (s.y / NM) >= 2.5 or it.HasHole()
    if it.Type() == pcbnew.PCB_TRACE_T:
        return it.GetWidth() >= 0.9 * NM
    return False


def anchors_of(items):
    out = []
    for it in items:
        if it.Type() == pcbnew.PCB_ZONE_T:
            continue
        if it.Type() == pcbnew.PCB_TRACE_T:
            out += [it.GetStart(), it.GetEnd()]
        else:
            out.append(it.GetPosition())
    return out


def fills_of(z, lid, anchors):
    """The fill outlines of zone z on lid that hold one of the island's anchors (a zone can hold fills of
    several islands)."""
    f = z.GetFilledPolysList(lid)
    out = pcbnew.SHAPE_POLY_SET()
    if f is None:
        return out
    for i in range(f.OutlineCount()):
        one = pcbnew.SHAPE_POLY_SET()
        one.AddOutline(f.Outline(i))
        for h in range(f.HoleCount(i)):
            one.AddHole(f.Hole(i, h))
        if any(one.Collide(a, int(0.3 * NM)) for a in anchors):
            out.AddOutline(f.Outline(i))
            for h in range(f.HoleCount(i)):
                out.AddHole(f.Hole(i, h))
    return out


def island_big(items):
    """An island carries current if it has a power-part pad (>= 3 mm2 or through-hole), a wide track, or
    more than 15 mm2 of pour; a pour fragment round a small pad does not count."""
    if any(big(x) for x in items if x.Type() != pcbnew.PCB_ZONE_T):
        return True
    anchors = anchors_of(items)
    area = 0.0
    for z in items:
        if z.Type() == pcbnew.PCB_ZONE_T:
            for lid in z.GetLayerSet().Seq():
                area += fills_of(z, lid, anchors).Area() / NM / NM
    return area > 15.0


def raster_items(r, items, L, box, shrink=0.05):
    ox, oy = box[0], box[1]
    W = int((box[2] - box[0]) / G) + 1
    H = int((box[3] - box[1]) / G) + 1
    m = np.zeros((H, W), bool)
    lid = r.layer_ids[L]
    anchors = anchors_of(items)
    for it in items:
        t = it.Type()
        if is_kelvin(it):
            continue
        if t == pcbnew.PCB_TRACE_T and it.GetLayer() != lid:
            continue
        if t == pcbnew.PCB_ZONE_T:
            if not it.IsOnLayer(lid):
                continue
            ps = fills_of(it, lid, anchors)
            if ps.OutlineCount() == 0:
                continue
            ps.Deflate(int(shrink * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
            r.raster(m, ps, ox, oy)
            continue
        if not it.IsOnLayer(lid):
            continue
        ps = pcbnew.SHAPE_POLY_SET()
        it.TransformShapeToPolygon(ps, lid, -int(shrink * NM), 5000, pcbnew.ERROR_INSIDE)
        r.raster(m, ps, ox, oy)
    return m


def pts_of(items):
    out = []
    anchors = anchors_of(items)
    for it in items:
        if is_kelvin(it):
            continue
        if it.Type() == pcbnew.PCB_ZONE_T:
            for lid in it.GetLayerSet().Seq():
                f = fills_of(it, lid, anchors)
                for i in range(f.OutlineCount()):
                    ch = f.Outline(i)
                    step = max(1, ch.PointCount() // 200)
                    for j in range(0, ch.PointCount(), step):
                        out.append((ch.CPoint(j).x / NM, ch.CPoint(j).y / NM))
        elif it.Type() == pcbnew.PCB_TRACE_T:
            out.append((it.GetStart().x / NM, it.GetStart().y / NM))
            out.append((it.GetEnd().x / NM, it.GetEnd().y / NM))
        else:
            out.append((it.GetPosition().x / NM, it.GetPosition().y / NM))
    return np.array(out) if out else np.zeros((0, 2))


def multi_astar(r, masks, vmask, starts, goals, layers, via_cost, max_nodes=900000, lcost=None):
    lc = [(lcost or {}).get(L, 1.0) for L in layers]
    H, W = vmask.shape
    gi_all = [np.argwhere(goals[L]) for L in layers]
    gc = np.vstack([g for g in gi_all if len(g)]) if any(len(g) for g in gi_all) else None
    if gc is None:
        return None
    gcen = gc.mean(axis=0)
    # admissible-ish heuristic: distance to the goal set's bounding box
    gmin, gmax = gc.min(axis=0), gc.max(axis=0)

    def h(i, j):
        di = max(gmin[0] - i, 0, i - gmax[0])
        dj = max(gmin[1] - j, 0, j - gmax[1])
        return (max(di, dj) - min(di, dj)) + 1.4142 * min(di, dj)
    dirs = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    best, prev, pq = {}, {}, []
    for l, L in enumerate(layers):
        ss = np.argwhere(starts[L] & ~masks[L])
        if len(ss) > 4000:
            # keep the start cells nearest the goal set
            d = np.abs(ss - gcen).sum(axis=1)
            ss = ss[np.argsort(d)[:4000]]
        for i, j in ss:
            k = (l, int(i), int(j))
            best[k] = 0.0
            heapq.heappush(pq, (h(i, j), 0.0, k, -1))
    n = 0
    while pq:
        f, gcost, k, d0 = heapq.heappop(pq)
        if gcost > best.get(k, 1e18) + 1e-9:
            continue
        l, i, j = k
        if goals[layers[l]][i, j]:
            path = [k]
            while k in prev:
                k = prev[k]
                path.append(k)
            return [(layers[a], b2, c) for a, b2, c in reversed(path)]
        n += 1
        if n > max_nodes:
            return None
        for d, (di, dj, c) in enumerate(dirs):
            a, b2 = i + di, j + dj
            if a < 0 or b2 < 0 or a >= H or b2 >= W or masks[layers[l]][a, b2]:
                continue
            nc = gcost + c * lc[l] + (0.0 if d == d0 or d0 < 0 else 0.3)
            kk = (l, a, b2)
            if nc < best.get(kk, 1e18):
                best[kk] = nc
                prev[kk] = k
                heapq.heappush(pq, (nc + h(a, b2), nc, kk, d))
        if not vmask[i, j]:
            for l2 in range(len(layers)):
                if l2 == l or masks[layers[l2]][i, j]:
                    continue
                kk = (l2, i, j)
                nc = gcost + via_cost
                if nc < best.get(kk, 1e18):
                    best[kk] = nc
                    prev[kk] = k
                    heapq.heappush(pq, (nc + h(i, j), nc, kk, -1))
    return None

# design currents (A), trace_widths.md section 1 (netlist i): vias per layer change = ceil(I) (rule in section 3)
CURRENT = {"CHG_SW1": 8.2, "CHG_SW2": 8.2, "PI_SW": 9.8, "CHG_VIN": 7.4, "PV_POS": 7.4, "PV_CONN_P": 7.4,
           "PV_NEG": 7.4, "PV_Q_D": 7.4, "CHG_OUT": 8.5, "CHG_BAT": 8.5, "CHG_LINK": 8.5, "CHG_OVP_MID": 8.5,
           "A1_DC_MID": 8.5, "A2_DC_MID": 8.5, "P1_DC_MID": 8.5, "P2_DC_MID": 8.5, "A1_CHG_IN": 8.5,
           "A2_CHG_IN": 8.5, "P1_CHG_IN": 8.5, "P2_CHG_IN": 8.5, "PK_A1": 12.6, "PK_A2": 12.6, "P1_PK": 12.6,
           "P2_PK": 12.6, "BATA1_P": 11.1, "BATA2_P": 11.1, "P1_PORT": 12.6, "P2_PORT": 12.6, "CHG_BUS": 8.5,
           "BAT_BANK": 12.6, "VBAT_SYS": 12.6, "SL_VIN": 6.7, "SL_OUT": 6.7, "PI_5V_BUCK": 9.8,
           "PI_5V_ANODE": 9.8, "+5V_PI": 9.8}


def keep_or_revert(r, net, n_before, bbox):
    """Refill the pours round the copper added since r.added[n_before]; if any other net's pour split, take the
    new copper out again. Returns the names of the nets it would have split ([] = kept)."""
    b = r.b
    hit = []
    for z in b.Zones():
        if z.GetIsRuleArea() or not (z.IsOnLayer(pcbnew.F_Cu) or z.IsOnLayer(pcbnew.B_Cu)):
            continue
        zb = z.GetBoundingBox()
        if zb.GetRight() / NM < bbox[0] or zb.GetLeft() / NM > bbox[2] or zb.GetBottom() / NM < bbox[1] or zb.GetTop() / NM > bbox[3]:
            continue
        hit.append(z)
    other = sorted(set(z.GetNetname() for z in hit) - {net})
    new_items = r.added[n_before:]
    for it in new_items:
        b.Remove(it)
    if hit:
        pcbnew.ZONE_FILLER(b).Fill(hit)
    b.BuildConnectivity()
    before = {n: len(island_items(b, n)) for n in other}
    for it in new_items:
        b.Add(it)
    if hit:
        pcbnew.ZONE_FILLER(b).Fill(hit)
    b.BuildConnectivity()
    broke = [n for n in other if len(island_items(b, n)) > before[n]]
    if broke:
        for it in new_items:
            b.Remove(it)
        del r.added[n_before:]
        if hit:
            pcbnew.ZONE_FILLER(b).Fill(hit)
    return broke


def reinforce(r, net, path, box, amps):
    """At every layer change of a main link add vias beside the first one, each tied by 0.8 mm stubs on both
    layers, until ceil(amps) vias carry the change (or no legal spot is left within 2.5 mm)."""
    need = int(math.ceil(amps))
    masks, vmask = r.build_masks(net, box, 0.8, 0.85, False, soft_zones=True)
    ox, oy = box[0], box[1]
    netinfo = r.b.FindNet(net)
    added = 0
    pts = [(L, ox + j * G, oy + i * G) for (L, i, j) in path]
    changes = [(pts[k][1], pts[k][2], pts[k - 1][0], pts[k][0]) for k in range(1, len(pts)) if pts[k][0] != pts[k - 1][0]]
    placed = [(x, y) for x, y, _, _ in changes]
    H, W = vmask.shape

    def free_line(L, x0, y0, x1, y1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / (G / 2)) + 1
        for t in range(n + 1):
            x = x0 + (x1 - x0) * t / n
            y = y0 + (y1 - y0) * t / n
            i, j = int(round((y - oy) / G)), int(round((x - ox) / G))
            if i < 0 or j < 0 or i >= H or j >= W or masks[L][i, j]:
                return False
        return True
    for (px, py, L1, L2) in changes:
        have = 1
        cands = []
        for di in np.arange(-2.5, 2.51, 0.2):
            for dj in np.arange(-2.5, 2.51, 0.2):
                d = math.hypot(di, dj)
                if 0.95 <= d <= 2.5:
                    cands.append((d, px + dj, py + di))
        cands.sort()
        for d, x, y in cands:
            if have >= need:
                break
            i, j = int(round((y - oy) / G)), int(round((x - ox) / G))
            if i < 0 or j < 0 or i >= H or j >= W or vmask[i, j]:
                continue
            if any(math.hypot(x - a, y - c) < 1.0 for a, c in placed):
                continue
            if not (free_line(L1, x, y, px, py) and free_line(L2, x, y, px, py)):
                continue
            v = pcbnew.PCB_VIA(r.b)
            v.SetPosition(pcbnew.VECTOR2I(int(round(x * NM)), int(round(y * NM))))
            v.SetWidth(int(0.85 * NM))
            v.SetDrill(int(0.3 * NM))
            v.SetNet(netinfo)
            v.SetLocked(True)
            r.b.Add(v)
            r.added.append(v)
            for L in (L1, L2):
                t = pcbnew.PCB_TRACK(r.b)
                t.SetStart(pcbnew.VECTOR2I(int(round(x * NM)), int(round(y * NM))))
                t.SetEnd(pcbnew.VECTOR2I(int(round(px * NM)), int(round(py * NM))))
                t.SetWidth(int(0.8 * NM))
                t.SetLayer(r.layer_ids[L])
                t.SetNet(netinfo)
                t.SetLocked(True)
                r.b.Add(t)
                r.added.append(t)
            placed.append((x, y))
            have += 1
            added += 1
    return added


def main():
    board, out = sys.argv[1], sys.argv[2]
    small = "--small" in sys.argv
    r = Router(board)
    b = r.b
    kelvin_points(b)
    if "--nets" in sys.argv:
        shorts = sys.argv[sys.argv.index("--nets") + 1].split(",")
    else:
        shorts = list(SMALL) if small else list(WIDTH)
    res = []
    for short in shorts:
        net = full_name(b, short)
        if net is None:
            continue
        w_req = SMALL[short] if small else WIDTH[short][0]
        failed = set()
        for _round in range(60):
            b.BuildConnectivity()
            isl = island_items(b, net)
            if len(isl) < 2:
                break
            P = [pts_of(x) for x in isl]
            # closest pair of islands
            best = None
            for a in range(len(isl)):
                for c in range(a + 1, len(isl)):
                    if len(P[a]) == 0 or len(P[c]) == 0:
                        continue
                    if frozenset((isl[a][0].m_Uuid.AsString(), isl[c][0].m_Uuid.AsString())) in failed:
                        continue
                    D = np.hypot(P[a][:, None, 0] - P[c][None, :, 0], P[a][:, None, 1] - P[c][None, :, 1])
                    k = np.unravel_index(np.argmin(D), D.shape)
                    if best is None or D[k] < best[0]:
                        best = (D[k], a, c, P[a][k[0]], P[c][k[1]])
            if best is None:
                break
            dist, a, c, pa, pc = best
            main_link = (not small) and island_big(isl[a]) and island_big(isl[c])
            if small:
                widths = [w_req, 0.3]
                layer_sets = [["F.Cu"], ["F.Cu", "In2.Cu"]]
            elif main_link:
                widths = [x for x in (w_req, round(w_req * 2 / 3, 2), round(w_req / 2, 2), 1.0) if x >= 1.0]
                if dist < 2.5:
                    widths += [0.7, 0.5]     # a short neck between two pours (reported as such)
                layer_sets = [["F.Cu", "B.Cu"]]
            else:
                widths = [0.4, 0.3]
                layer_sets = [["F.Cu"], ["F.Cu", "In2.Cu", "B.Cu"]]
            m = 8.0
            box = [min(pa[0], pc[0]) - m, min(pa[1], pc[1]) - m, max(pa[0], pc[0]) + m, max(pa[1], pc[1]) + m]
            path = None
            # attempts: (layers, {layer: width}, layer cost)
            tries0 = []
            tries = tries0
            if main_link:
                for wb in sorted(set(widths), reverse=True):
                    tries.append((["F.Cu", "B.Cu"], {"F.Cu": wb, "B.Cu": wb}, None))
                    if wb >= 1.0:
                        # wide on the free bottom layer, 1.0 mm on the crowded top near the pads
                        tries.append((["F.Cu", "B.Cu"], {"F.Cu": 1.0, "B.Cu": wb}, {"F.Cu": 3.0}))
            else:
                for layers in layer_sets:
                    for w0 in sorted(set(widths), reverse=True):
                        tries.append((layers, {L: w0 for L in layers}, None))
            cache = {}
            # every attempt first with the other nets' pours as hard walls, then through them (they refill round
            # the new copper; kept only if no pour splits)
            tries = [t + (False,) for t in tries0] + [t + (True,) for t in tries0]
            soft_used = False
            for layers, wl, lcost, soft in tries:
                masks = {}
                for L in layers:
                    key = (wl[L], soft)
                    if key not in cache:
                        cache[key] = r.build_masks(net, box, wl[L], 0.85, False, soft_zones=soft)
                    masks[L] = cache[key][0][L]
                vmask = cache[(wl[layers[0]], soft)][1]
                soft_used = soft
                starts = {L: raster_items(r, isl[a], L, box) for L in layers}
                goals = {L: raster_items(r, isl[c], L, box) & ~masks[L] for L in layers}
                path = multi_astar(r, masks, vmask, starts, goals, layers, 12, lcost=lcost)
                if path is not None:
                    w = wl
                    break
            rec = {"net": short, "dist_mm": round(float(dist), 2), "main": bool(main_link), "islands": len(isl),
                   "at": [round(float(pa[0]), 2), round(float(pa[1]), 2)], "to": [round(float(pc[0]), 2), round(float(pc[1]), 2)]}
            if path is None:
                rec.update(ok=False)
                res.append(rec)
                print(json.dumps(rec), flush=True)
                failed.add(frozenset((isl[a][0].m_Uuid.AsString(), isl[c][0].m_Uuid.AsString())))
                continue
            if len(path) < 2:
                failed.add(frozenset((isl[a][0].m_Uuid.AsString(), isl[c][0].m_Uuid.AsString())))
                rec.update(ok=False, why="islands touch but KiCad keeps them apart")
                res.append(rec)
                print(json.dumps(rec), flush=True)
                continue
            plen = sum(math.hypot(path[k][1] - path[k - 1][1], path[k][2] - path[k - 1][2]) for k in range(1, len(path))) * G
            if main_link and min(w[L] for L in set(p_[0] for p_ in path)) < 1.0 and plen > 3.0:
                failed.add(frozenset((isl[a][0].m_Uuid.AsString(), isl[c][0].m_Uuid.AsString())))
                rec.update(ok=False, why="only a neck under 1.0 mm longer than 3 mm fits")
                res.append(rec)
                print(json.dumps(rec), flush=True)
                continue
            # pours of other nets the new copper crosses: they must stay whole after the refill
            xs = [box[0] + p_[2] * G for p_ in path]
            ys = [box[1] + p_[1] * G for p_ in path]
            bb = (min(xs) - 1.5, min(ys) - 1.5, max(xs) + 1.5, max(ys) + 1.5)
            hit = []
            for z in b.Zones():
                if z.GetIsRuleArea() or z.GetLayer() not in (pcbnew.F_Cu, pcbnew.B_Cu) and not z.IsOnLayer(pcbnew.F_Cu):
                    continue
                zb = z.GetBoundingBox()
                if zb.GetRight() / NM < bb[0] or zb.GetLeft() / NM > bb[2] or zb.GetBottom() / NM < bb[1] or zb.GetTop() / NM > bb[3]:
                    continue
                hit.append(z)
            other = sorted(set(z.GetNetname() for z in hit) - {net})
            before = {n: len(island_items(b, n)) for n in other}
            n_before = len(r.added)
            o = r.emit(path, box[0], box[1], net, w, 0.85, 0.3, {})
            new_items = r.added[n_before:]
            if hit:
                pcbnew.ZONE_FILLER(b).Fill(hit)
            b.BuildConnectivity()
            broke = [n for n in other if len(island_items(b, n)) > before[n]]
            if broke:
                for it in new_items:
                    b.Remove(it)
                del r.added[n_before:]
                if hit:
                    pcbnew.ZONE_FILLER(b).Fill(hit)
                failed.add(frozenset((isl[a][0].m_Uuid.AsString(), isl[c][0].m_Uuid.AsString())))
                rec.update(ok=False, why="would split the pour of " + ",".join(x.split("/")[-1] for x in broke))
                res.append(rec)
                print(json.dumps(rec), flush=True)
                continue
            wmin = min(w[L] for L in set(p_[0] for p_ in path))
            extra = 0
            if main_link and o["vias"]:
                n_r = len(r.added)
                extra = reinforce(r, net, path, box, CURRENT.get(short, 1.0))
                if extra and keep_or_revert(r, net, n_r, bb):
                    extra = 0       # the extra vias would split a pour: link kept with its own vias only
            rec.update(ok=True, width=wmin, widths={L: w[L] for L in set(p_[0] for p_ in path)}, width_required=w_req,
                       neck=bool(main_link and wmin < 1.0), extra_vias=extra, **o)
            res.append(rec)
            print(json.dumps(rec), flush=True)
            # refill the zones of this net so the new track joins them
            zs = [z for z in b.Zones() if z.GetNetname() == net and not z.GetIsRuleArea()]
            if zs:
                pcbnew.ZONE_FILLER(b).Fill(zs)
    with open(out, "a") as f:
        for x in res:
            f.write(json.dumps(x) + "\n")
    if "--write" in sys.argv:
        b.Save(board)
        print("saved", board)


if __name__ == "__main__":
    main()
