"""D-095d: shrink power pours to corridors (kipython). Use: kipython scripts/d095d_reshape.py BOARD ZONE[,ZONE..] [--write]
For each named zone: nodes = its net's pads touching the zone's fill and its net's vias inside the outline; a minimum
spanning tree (Euclidean) joins them; the new outline = union of every pad (+0.3 mm) and every tree edge as a band of
trace_widths.md outer width x 1.2 (0.6 mm for nets not in the table), clipped to the old outline. Fill rules, net,
clearances and priority are unchanged. KiCad refill + DRC and d095d_neck.py judge the result."""
import sys, math, pcbnew
sys.path.insert(0, __file__.rsplit("/", 1)[0])
NM = 1e6; mm = lambda v: int(v * NM)
W = {"BAT_BANK": 3.2, "VBAT_SYS": 3.2, "BATA1_P": 2.7, "BATA2_P": 2.7, "PK_A1": 3.2, "PK_A2": 3.2, "P1_PORT": 3.2,
     "P2_PORT": 3.2, "P1_PK": 3.2, "P2_PK": 3.2, "CHG_BUS": 1.9, "CHG_LINK": 1.9, "CHG_OVP_MID": 1.9, "A1_DC_MID": 1.9,
     "A2_DC_MID": 1.9, "P1_DC_MID": 1.9, "P2_DC_MID": 1.9, "A1_CHG_IN": 1.9, "A2_CHG_IN": 1.9, "P1_CHG_IN": 1.9,
     "P2_CHG_IN": 1.9, "SL_VIN": 1.4, "SL_OUT": 1.4, "PI_5V_BUCK": 2.3, "PI_5V_ANODE": 2.3, "+5V_PI": 2.3}
b = pcbnew.LoadBoard(sys.argv[1]); names = set(sys.argv[2].split(","))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for z in b.Zones():
    if z.GetZoneName() not in names: continue
    net = z.GetNetname(); short = net.split("/")[-1]; w = mm(W.get(short, 0.5) * 1.2)
    L = [l for l in z.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)][0]
    old = pcbnew.SHAPE_POLY_SET(z.Outline()); fill = z.GetFilledPolysList(L)
    nodes, keep = [], pcbnew.SHAPE_POLY_SET()
    VP = {(v.GetPosition().x // 1000, v.GetPosition().y // 1000) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T and v.GetNetname() == net}
    for p in b.GetPads():
        if p.GetNetname() != net or not p.IsOnLayer(L): continue
        ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, L, mm(0.3), 5000, pcbnew.ERROR_OUTSIDE)
        if fill.OutlineCount() and fill.Collide(p.GetPosition(), mm(1.0)) or old.Contains(p.GetPosition()):
            nodes.append(p.GetPosition()); keep.BooleanAdd(ps)
    for t in b.GetTracks():
        if t.GetNetname() != net: continue
        if t.Type() == pcbnew.PCB_VIA_T:
            if old.Contains(t.GetPosition()): nodes.append(t.GetPosition())
        elif t.IsOnLayer(L) or True:
            # a track of the net that ends inside the pour joins it there (any layer: a via may sit at the end)
            for e in (t.GetStart(), t.GetEnd()):
                if old.Contains(e) and (t.IsOnLayer(L) or (e.x // 1000, e.y // 1000) in VP):
                    nodes.append(e)
    if len(nodes) < 1:
        print("skip (no nodes)", z.GetZoneName()); continue
    # Prim MST
    inn, rest, edges = [nodes[0]], nodes[1:], []
    while rest:
        best = min(((a, c) for a in inn for c in rest), key=lambda e: (e[0] - e[1]).EuclideanNorm())
        edges.append(best); inn.append(best[1]); rest.remove(best[1])
    for a, c in edges:
        s = pcbnew.SHAPE_POLY_SET(); pcbnew.SHAPE_SEGMENT(a, c, w).TransformToPolygon(s, 5000, pcbnew.ERROR_OUTSIDE); keep.BooleanAdd(s)
    for v in nodes:
        s = pcbnew.SHAPE_POLY_SET(); pcbnew.SHAPE_CIRCLE(v, w // 2).TransformToPolygon(s, 5000, pcbnew.ERROR_OUTSIDE); keep.BooleanAdd(s)
    keep.BooleanIntersection(old); keep.Simplify()
    a0, a1 = old.Area() / 1e12, keep.Area() / 1e12
    print("reshape", z.GetZoneName(), short, b.GetLayerName(L), "nodes", len(nodes), "area %.0f -> %.0f mm2" % (a0, a1))
    if keep.OutlineCount():
        z.Outline().RemoveAllContours()
        for i in range(keep.OutlineCount()):
            z.Outline().AddOutline(keep.Outline(i))
            for h in range(keep.HoleCount(i)): z.Outline().AddHole(keep.Hole(i, h), z.Outline().OutlineCount() - 1)
if "--write" in sys.argv: pcbnew.SaveBoard(sys.argv[1], b)
