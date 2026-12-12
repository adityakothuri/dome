import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);NM=1e6
x0,y0,x1,y1=map(float,sys.argv[2:6])
for fp in b.GetFootprints():
    c=fp.GetCourtyard(pcbnew.F_Cu); 
    if c.OutlineCount()==0: continue
    bb=c.BBox()
    if bb.GetRight()/NM<x0 or bb.GetLeft()/NM>x1 or bb.GetBottom()/NM<y0 or bb.GetTop()/NM>y1: continue
    print(fp.GetReference(),"%.2f..%.2f x %.2f..%.2f"%(bb.GetLeft()/NM,bb.GetRight()/NM,bb.GetTop()/NM,bb.GetBottom()/NM),"locked" if fp.IsLocked() else "")
