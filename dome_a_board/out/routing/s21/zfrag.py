import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); NM=1e6
want=sys.argv[2:]
for z in b.Zones():
    if z.GetIsRuleArea() or z.GetZoneName() not in want: continue
    for L in z.GetLayerSet().CuStack():
        f=z.GetFilledPolysList(L)
        for k in range(f.OutlineCount()):
            fr=pcbnew.SHAPE_POLY_SET(); fr.AddOutline(f.Outline(k))
            for h in range(f.HoleCount(k)): fr.AddHole(f.Hole(k,h))
            bb=fr.BBox()
            pads=["%s.%s"%(p.GetParentFootprint().GetReference(),p.GetNumber()) for p in b.GetPads() if p.GetNetname()==z.GetNetname() and p.IsOnLayer(L) and fr.Collide(p.GetPosition(),0)]
            vias=sum(1 for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()==z.GetNetname() and fr.Collide(t.GetPosition(),0))
            print(z.GetZoneName(), b.GetLayerName(L), k, [round(v/NM,1) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())], "area %.1f"%(fr.Area()/NM/NM), "vias",vias, pads[:12])
