import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for z in b.Zones():
    if z.GetZoneName()==sys.argv[2]:
        o=z.Outline().Outline(0); print([(round(o.CPoint(i).x/1e6,2),round(o.CPoint(i).y/1e6,2)) for i in range(o.PointCount())])
