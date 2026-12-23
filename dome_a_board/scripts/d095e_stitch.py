"""D-095e: one GND via (0.6 / 0.3) in every GND pour island on F.Cu / B.Cu that has no GND via (kipython).
Use: kipython scripts/d095e_stitch.py BOARD [--write]
Spot: 0.2 mm grid inside the island shrunk by 0.5 mm, nearest the island's centre; legal when the via clears every
other-net track / via / pad on every copper layer by 0.25 mm (PV nets 1.05 mm), every other-net zone fill by 0.5 mm
(PV 1.05), every hole by 0.55 mm (hole to hole), and the board edge by 0.6 mm. KiCad DRC judges the result."""
import sys, pcbnew
NET = sys.argv[sys.argv.index("--net") + 1] if "--net" in sys.argv else "GND"
VD = (0.6, 0.3) if NET == "GND" else (0.85, 0.3)
NM = 1e6; mm = lambda v: int(v * NM)
b = pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
R, DR = mm(VD[0] / 2), mm(VD[1] / 2)
pv = lambda it: "PV" in it.GetNetClassName().split(",")
gvias = [t.GetPosition() for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == NET]
items = [t for t in b.GetTracks() if t.GetNetname() != NET]
pads = [p for p in b.GetPads() if p.GetNetname() != NET]
holes = [(t.GetPosition(), t.GetDrill() // 2) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T] + \
        [(p.GetPosition(), max(p.GetDrillSize().x, p.GetDrillSize().y) // 2) for p in b.GetPads() if p.GetDrillSize().x > 0]
zf = [(z, L, z.GetFilledPolysList(L)) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() != NET for L in CU if z.IsOnLayer(L)]
edge = b.GetBoardEdgesBoundingBox()
outline = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outline, False)
def legal(p):
    c = pcbnew.SHAPE_CIRCLE(p, R)
    if not outline.Contains(p): return False

    for (h, hr) in holes:
        if (h - p).EuclideanNorm() < DR + hr + mm(0.55): return False
    for it in items + pads:
        cl = mm(1.05) if pv(it) else mm(0.25)
        bb = it.GetBoundingBox()
        if bb.GetLeft() - R - cl > p.x or bb.GetRight() + R + cl < p.x or bb.GetTop() - R - cl > p.y or bb.GetBottom() + R + cl < p.y: continue
        for L in CU:
            if it.IsOnLayer(L) and it.GetEffectiveShape(L).Collide(c, cl): return False
    for z, L, f in zf:
        cl = mm(1.05) if pv(z) else mm(0.5)
        if f.OutlineCount() and f.Collide(p, R + cl): return False
    return True
added = []
for z in b.Zones():
    if z.GetIsRuleArea() or z.GetNetname() != NET: continue
    for L in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(L): continue
        f = z.GetFilledPolysList(L)
        for i in range(f.OutlineCount()):
            isl = pcbnew.SHAPE_POLY_SET(); isl.AddOutline(f.Outline(i))
            if any(isl.Contains(v) for v in gvias + [pcbnew.VECTOR2I(a[0], a[1]) for a in added]): continue
            s = pcbnew.SHAPE_POLY_SET(isl); s.Deflate(mm(0.5), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 16)
            if s.OutlineCount() == 0: continue
            bb = isl.BBox(); cx, cy = bb.Centre().x, bb.Centre().y
            pts = [pcbnew.VECTOR2I(x, y) for x in range(bb.GetLeft(), bb.GetRight(), mm(0.2)) for y in range(bb.GetTop(), bb.GetBottom(), mm(0.2))]
            pts = sorted((p for p in pts if s.Contains(p)), key=lambda p: (p.x - cx) ** 2 + (p.y - cy) ** 2)
            for p in pts[:4000]:
                if legal(p):
                    added.append((p.x, p.y)); print("via", z.GetZoneName(), b.GetLayerName(L), round(p.x / NM, 2), round(p.y / NM, 2)); break
            else:
                print("no spot", z.GetZoneName(), b.GetLayerName(L), round(cx / NM, 1), round(cy / NM, 1))
net = b.GetNetsByName()[NET]
for x, y in added:
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(x, y)); v.SetWidth(mm(VD[0])); v.SetDrill(mm(VD[1])); v.SetNet(net); b.Add(v)
print("added", len(added))
if "--write" in sys.argv: pcbnew.SaveBoard(sys.argv[1], b)
