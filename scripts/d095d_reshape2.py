"""D-095d (v2): shrink power pours to obstacle-aware corridors (kipython).
Use: kipython scripts/d095d_reshape2.py BOARD ZONE[,ZONE..] [--write]
Per zone: rasterise its current FILL (0.1 mm); nodes = its net's pads touching the zone and the net's vias / track ends
inside it; a tree of shortest paths INSIDE the fill joins all nodes (Prim by breadth-first search); the corridor = the
tree cells dilated to trace_widths.md outer width x 1.2 / 2, intersected with the fill, plus every node pad (+0.3 mm).
That becomes the zone outline (a subset of the old fill, so the refill shrinks nothing else). Refill + DRC + d095d_neck.py judge it."""
import sys, collections, numpy as np, pcbnew
NM = 1e6; G = 0.1; mm = lambda v: int(v * NM)
W = {"BAT_BANK": 3.2, "VBAT_SYS": 3.2, "BATA1_P": 2.7, "BATA2_P": 2.7, "PK_A1": 3.2, "PK_A2": 3.2, "P1_PORT": 3.2,
     "P2_PORT": 3.2, "P1_PK": 3.2, "P2_PK": 3.2, "CHG_BUS": 1.9, "CHG_LINK": 1.9, "CHG_OVP_MID": 1.9, "A1_DC_MID": 1.9,
     "A2_DC_MID": 1.9, "P1_DC_MID": 1.9, "P2_DC_MID": 1.9, "A1_CHG_IN": 1.9, "A2_CHG_IN": 1.9, "P1_CHG_IN": 1.9,
     "P2_CHG_IN": 1.9, "SL_VIN": 1.4, "SL_OUT": 1.4, "PI_5V_BUCK": 2.3, "PI_5V_ANODE": 2.3, "+5V_PI": 2.3}
def raster(ps, ox, oy, H, Wd):
    g = np.zeros((H, Wd), bool)
    edges = []
    for i in range(ps.OutlineCount()):
        chains = [ps.Outline(i)] + [ps.Hole(i, h) for h in range(ps.HoleCount(i))]
        for c in chains:
            n = c.PointCount()
            for k in range(n):
                a, b2 = c.CPoint(k), c.CPoint((k + 1) % n)
                edges.append((a.x / NM, a.y / NM, b2.x / NM, b2.y / NM))
    if not edges: return g
    E = np.array(edges); xs = ox + (np.arange(Wd) + 0.5) * G
    for r in range(H):
        y = oy + (r + 0.5) * G
        m = (E[:, 1] <= y) != (E[:, 3] <= y)
        if not m.any(): continue
        e = E[m]; xc = np.sort(e[:, 0] + (y - e[:, 1]) * (e[:, 2] - e[:, 0]) / (e[:, 3] - e[:, 1]))
        for k in range(0, len(xc) - 1, 2):
            g[r, (xs >= xc[k]) & (xs <= xc[k + 1])] = True
    return g
b = pcbnew.LoadBoard(sys.argv[1]); names = set(sys.argv[2].split(","))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for z in b.Zones():
    if z.GetZoneName() not in names: continue
    net = z.GetNetname(); short = net.split("/")[-1]; wr = int(round(W.get(short, 0.5) * 1.2 / 2 / G))
    L = [l for l in z.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)][0]
    old = pcbnew.SHAPE_POLY_SET(z.Outline()); fill = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L))
    if fill.OutlineCount() == 0: print("skip empty", z.GetZoneName()); continue
    bb = old.BBox(); ox, oy = bb.GetLeft() / NM - 1, bb.GetTop() / NM - 1
    Wd, H = int(bb.GetWidth() / NM / G) + 20, int(bb.GetHeight() / NM / G) + 20
    F = raster(fill, ox, oy, H, Wd)
    VP = {(v.GetPosition().x // 1000, v.GetPosition().y // 1000) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T and v.GetNetname() == net}
    pts, padpoly = [], pcbnew.SHAPE_POLY_SET()
    for p in b.GetPads():
        if p.GetNetname() != net or not p.IsOnLayer(L): continue
        ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, L, mm(0.6), 5000, pcbnew.ERROR_OUTSIDE)
        pn = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(pn, L, mm(1.0), 5000, pcbnew.ERROR_OUTSIDE)
        i = pcbnew.SHAPE_POLY_SET(ps); i.BooleanIntersection(old)
        if i.OutlineCount():
            padpoly.BooleanAdd(ps); pr = raster(pn, ox, oy, H, Wd) & F
            if pr.any(): pts.append(pr)
    for t in b.GetTracks():
        if t.GetNetname() != net or not t.IsOnLayer(L): continue
        tb = t.GetBoundingBox()
        if not old.BBox().Intersects(tb): continue
        ts = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(ts, L, mm(0.3), 5000, pcbnew.ERROR_OUTSIDE)
        m = raster(ts, ox, oy, H, Wd) & F
        if m.any(): pts.append(m)
    if len(pts) < 2: print("skip (nodes %d)" % len(pts), z.GetZoneName()); continue
    # Prim via BFS inside F
    tree = pts[0].copy(); todo = list(range(1, len(pts)))
    idx = lambda r, c: r * Wd + c
    while todo:
        par = np.full(H * Wd, -1, np.int64); seen = tree.ravel().copy(); q = collections.deque(np.flatnonzero(seen))
        targets = {}
        for k in todo:
            for f in np.flatnonzero(pts[k].ravel()): targets[f] = k
        hit = None
        while q:
            u = q.popleft()
            if u in targets: hit = u; break
            r, c = divmod(u, Wd)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < H and 0 <= cc < Wd:
                    v = rr * Wd + cc
                    if not seen[v] and F[rr, cc]: seen[v] = True; par[v] = u; q.append(v)
        if hit is None:
            tree |= pts[todo.pop(0)]; islands_n = 1; continue
        k = targets[hit]; todo.remove(k); tree |= pts[k]
        u = hit
        while u != -1 and not tree.ravel()[u] or u == hit:
            tree.ravel()[u] = True; u = par[u]
            if u == -1: break
    unreached = 0
    cor = tree.copy()
    for _ in range(wr):
        d = cor.copy(); d[1:] |= cor[:-1]; d[:-1] |= cor[1:]; d[:, 1:] |= cor[:, :-1]; d[:, :-1] |= cor[:, 1:]; cor = d
    cor &= F
    keep = pcbnew.SHAPE_POLY_SET()
    for r in range(H):
        row = cor[r]
        if not row.any(): continue
        dv = np.diff(np.concatenate(([0], row.astype(np.int8), [0]))); st, en = np.flatnonzero(dv == 1), np.flatnonzero(dv == -1)
        for a, c in zip(st, en):
            keep.NewOutline()
            for x, y in ((a, r), (c, r), (c, r + 1), (a, r + 1)):
                keep.Append(mm(ox + x * G), mm(oy + y * G))
    keep.Simplify(); keep.Inflate(mm(0.05), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, 5000, True)
    keep.BooleanAdd(padpoly); keep.BooleanIntersection(old); keep.Simplify()
    print("reshape2", z.GetZoneName(), short, b.GetLayerName(L), "nodes", len(pts), "unreached", unreached, "area %.0f -> %.0f mm2" % (old.Area() / 1e12, keep.Area() / 1e12))
    if keep.OutlineCount() and unreached == 0:
        z.Outline().RemoveAllContours()
        for i in range(keep.OutlineCount()):
            z.Outline().AddOutline(keep.Outline(i))
            for h in range(keep.HoleCount(i)): z.Outline().AddHole(keep.Hole(i, h), z.Outline().OutlineCount() - 1)
if "--write" in sys.argv: pcbnew.SaveBoard(sys.argv[1], b)
