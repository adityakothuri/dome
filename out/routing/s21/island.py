"""island.py BOARD ZONE_NAME LAYER [--write]  -- a stitch via into every fill fragment of a GND zone that has no via
(kipython). Candidate = 0.05 grid point whose via disc (0.4 if it meets a courtyard, else 0.6) lies inside the
fragment; checks other-net copper on all layers (clr 0.18, pours soft), hole to hole 0.53, keep-outs, edge."""
import sys, os, math, json, pcbnew
NM = 1e6; mm = lambda v: int(round(v * NM))
b = pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
zn, ln = sys.argv[2], sys.argv[3]
L = b.GetLayerID(ln)
z = [q for q in b.Zones() if q.GetZoneName() == zn][0]
net = z.GetNet(); NET = z.GetNetname()
f = z.GetFilledPolysList(L)
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
crt = []
for fp in b.GetFootprints():
    fp.BuildCourtyardCaches(); c = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    if c.OutlineCount(): crt.append(c)
added = []
for k in range(f.OutlineCount()):
    frag = pcbnew.SHAPE_POLY_SET(); frag.AddOutline(f.Outline(k))
    for h in range(f.HoleCount(k)): frag.AddHole(f.Hole(k, h))
    bb = frag.BBox()
    vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == NET and frag.Contains(t.GetPosition())]
    pads = [p for p in b.GetPads() if p.GetNetname() == NET and p.IsOnLayer(L) and frag.Contains(p.GetPosition())]
    print("frag", k, "bbox", [round(v / NM, 2) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())], "area %.2f" % (frag.Area() / NM / NM), "vias", len(vias), "pads", ["%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber()) for p in pads])
    if vias or not pads: continue
    box = pcbnew.BOX2I(pcbnew.VECTOR2I(bb.GetLeft() - mm(2), bb.GetTop() - mm(2)), pcbnew.VECTOR2L(bb.GetWidth() + mm(4), bb.GetHeight() + mm(4)))
    items = [t for t in b.GetTracks() if t.GetBoundingBox().Intersects(box) and t.GetNetname() != NET]
    items += [p for p in b.GetPads() if p.GetBoundingBox().Intersects(box) and p.GetNetname() != NET]
    holes = [(t.GetPosition(), t.GetDrill()) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetBoundingBox().Intersects(box)]
    holes += [(p.GetPosition(), max(p.GetDrillSize().x, p.GetDrillSize().y)) for p in b.GetPads() if p.HasHole() and p.GetBoundingBox().Intersects(box)]
    best = None
    x = bb.GetLeft()
    while x <= bb.GetRight():
        y = bb.GetTop()
        while y <= bb.GetBottom():
            p = pcbnew.VECTOR2I(x, y)
            if frag.Contains(p):
                inc = any(c.Collide(p, mm(0.2)) for c in crt)
                vd, vh = (0.4, 0.2) if inc else (0.6, 0.3)
                disc = pcbnew.SHAPE_POLY_SET(); disc.NewOutline()
                for a in range(16):
                    disc.Append(int(x + mm(vd / 2) * math.cos(a * math.pi / 8)), int(y + mm(vd / 2) * math.sin(a * math.pi / 8)))
                inside = all(frag.Contains(disc.COutline(0).CPoint(i)) for i in range(16))
                if inside and not any((hp - p).EuclideanNorm() < hd / 2 + mm(vh / 2 + 0.53) for hp, hd in holes):
                    circ = pcbnew.SHAPE_CIRCLE(p, mm(vd / 2)); ok = True
                    for it in items:
                        for LL in CU:
                            if it.IsOnLayer(LL) and it.GetEffectiveShape(LL).Collide(circ, mm(0.18 if "PV" not in it.GetNetClassName() else 1.05)):
                                ok = False; break
                        if not ok: break
                    if ok:
                        score = (vd > 0.5) * -1  # prefer the bigger via
                        if best is None or score < best[0]:
                            best = (score, x, y, vd, vh)
            y += mm(0.05)
        x += mm(0.05)
    if best:
        print("  via", round(best[1] / NM, 3), round(best[2] / NM, 3), best[3], best[4])
        added.append(best)
    else:
        print("  no spot")
if "--write" in sys.argv and added:
    for _, x, y, vd, vh in added:
        v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(x, y)); v.SetWidth(mm(vd)); v.SetDrill(mm(vh)); v.SetNet(net); b.Add(v)
    pcbnew.SaveBoard(sys.argv[1], b); print("written", len(added))
