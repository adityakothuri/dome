import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
zn=sys.argv[2]; L=b.GetLayerID(sys.argv[3]); w=float(sys.argv[4])
for z in b.Zones():
    if z.GetZoneName()!=zn: continue
    f=pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L)); e=pcbnew.SHAPE_POLY_SET(f); e.Unfracture()
    e.Deflate(int(w*1.1/2*1e6), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 16)
    for i in range(e.OutlineCount()):
        o=e.Outline(i); bb=o.BBox()
        print("isl",i,round(o.Area()/1e12,2),[round(pcbnew.ToMM(v),2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())])
