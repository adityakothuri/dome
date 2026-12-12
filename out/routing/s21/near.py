"""near.py BOARD x y r [--fill]  -- every copper item within r mm of (x, y), per layer (kipython)."""
import sys, math, pcbnew
NM = 1e6
b = pcbnew.LoadBoard(sys.argv[1]); x, y, r = map(float, sys.argv[2:5])
if "--fill" in sys.argv:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
P = pcbnew.VECTOR2I(int(x * NM), int(y * NM))
box = pcbnew.BOX2I(pcbnew.VECTOR2I(int((x - r) * NM), int((y - r) * NM)), pcbnew.VECTOR2L(int(2 * r * NM), int(2 * r * NM)))
sh = lambda n: n.split("/")[-1]
rows = []
for t in b.GetTracks():
    if not t.GetBoundingBox().Intersects(box): continue
    if t.Type() == pcbnew.PCB_VIA_T:
        rows.append(("VIA", "all", sh(t.GetNetname()), "%.2f,%.2f d%.2f/%.2f" % (t.GetPosition().x / NM, t.GetPosition().y / NM, t.GetWidth() / NM, t.GetDrill() / NM), str(t.m_Uuid.AsString())[:8]))
    else:
        rows.append(("TRK", b.GetLayerName(t.GetLayer()), sh(t.GetNetname()), "%.2f,%.2f->%.2f,%.2f w%.2f" % (t.GetStart().x / NM, t.GetStart().y / NM, t.GetEnd().x / NM, t.GetEnd().y / NM, t.GetWidth() / NM), str(t.m_Uuid.AsString())[:8]))
for p in b.GetPads():
    if not p.GetBoundingBox().Intersects(box): continue
    ls = "TH" if p.HasHole() else ("F" if p.IsOnLayer(pcbnew.F_Cu) else "B")
    bb = p.GetBoundingBox()
    rows.append(("PAD", ls, sh(p.GetNetname()), "%s.%s %.2f,%.2f bb %.2f..%.2f x %.2f..%.2f" % (p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetPosition().x / NM, p.GetPosition().y / NM, bb.GetLeft() / NM, bb.GetRight() / NM, bb.GetTop() / NM, bb.GetBottom() / NM), ""))
for z in b.Zones():
    if not z.GetBoundingBox().Intersects(box): continue
    for L in z.GetLayerSet().CuStack():
        if z.GetIsRuleArea():
            if z.Outline().Collide(P, int(r * NM)):
                rows.append(("RULE", b.GetLayerName(L), z.GetZoneName(), "", ""))
            continue
        f = z.GetFilledPolysList(L)
        if f.OutlineCount() and f.Collide(P, int(r * NM)):
            rows.append(("ZONE", b.GetLayerName(L), sh(z.GetNetname()), z.GetZoneName() + " prio %d" % z.GetAssignedPriority(), ""))
for row in sorted(rows, key=lambda q: (q[1], q[0])):
    print(*row)
