import sys, pcbnew, collections, math
B=pcbnew.LoadBoard(sys.argv[1])
groups={"HS1 Q101":["CHG_HIDRV1","CHG_Q101_G"],"LS1 Q102":["CHG_LODRV1","CHG_Q102_G"],"LS2 Q103":["CHG_LODRV2","CHG_Q103_G"],"HS2 Q104":["CHG_HIDRV2","CHG_Q104_G"]}
for g,nets in groups.items():
    L=collections.Counter(); W=collections.Counter(); v=0
    for t in B.GetTracks():
        if t.GetNetname().split('/')[-1] not in nets: continue
        if t.Type()==pcbnew.PCB_VIA_T: v+=1; continue
        l=t.GetLength()/1e6; L[B.GetLayerName(t.GetLayer())]+=l; W[round(t.GetWidth()/1e6,2)]+=l
    tot=sum(L.values())
    print(f"{g}: {tot:.1f} mm copper + 1.6 mm 0R, vias {v}; by layer "+", ".join(f"{k} {x:.1f}" for k,x in L.items())+"; by width "+", ".join(f"{k} mm {x:.1f}" for k,x in sorted(W.items())))
