import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for r in sys.argv[2:]:
    f=b.FindFootprintByReference(r); f.BuildCourtyardCaches()
    c=f.GetCourtyard(pcbnew.F_CrtYd if not f.IsFlipped() else pcbnew.B_CrtYd); bb=c.BBox()
    print(r, [round(v/1e6,2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())])
