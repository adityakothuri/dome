import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); NM=1e6
for t in b.GetTracks():
    if t.GetNetname().split('/')[-1]==sys.argv[2] and (len(sys.argv)<4 or b.GetLayerName(t.GetLayer())==sys.argv[3] or t.Type()==pcbnew.PCB_VIA_T):
        if t.Type()==pcbnew.PCB_VIA_T: print("VIA %.2f,%.2f %.2f"%(t.GetPosition().x/NM,t.GetPosition().y/NM,t.GetWidth()/NM))
        else: print(b.GetLayerName(t.GetLayer()),"%.2f,%.2f -> %.2f,%.2f w%.2f"%(t.GetStart().x/NM,t.GetStart().y/NM,t.GetEnd().x/NM,t.GetEnd().y/NM,t.GetWidth()/NM), t.m_Uuid.AsString()[:8])
