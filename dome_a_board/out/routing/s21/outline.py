import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); o=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o, False)
for k in range(o.OutlineCount()):
    ol=o.Outline(k); pts=[(round(ol.CPoint(i).x/1e6,1),round(ol.CPoint(i).y/1e6,1)) for i in range(ol.PointCount())]
    # decimate
    print(len(pts)); print(pts[::max(1,len(pts)//60)])
