import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); NM=1e6
for spec in sys.argv[2:]:
    r,n=spec.split('.'); p=[x for x in b.FindFootprintByReference(r).Pads() if x.GetNumber()==n][0]
    P=p.GetPosition(); net=p.GetNetname()
    vs=sorted(((t.GetPosition()-P).EuclideanNorm()/NM, t.GetPosition().x/NM, t.GetPosition().y/NM) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()==net)
    ps=sorted(((q.GetPosition()-P).EuclideanNorm()/NM, q.GetParentFootprint().GetReference()+"."+q.GetNumber()) for q in b.GetPads() if q.GetNetname()==net and q.GetParentFootprint().GetReference()!=r)
    print(spec, net.split('/')[-1], "vias", [(round(d,1),round(x,2),round(y,2)) for d,x,y in vs[:4]], "pads", [(round(d,1),s) for d,s in ps[:4]])
