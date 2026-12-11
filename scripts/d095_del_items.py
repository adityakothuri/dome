"""Delete tracks / vias at given points (kipython). Use: kipython scripts/d095_del_items.py BOARD NET:X:Y[:LAYER] ...
A via is removed if its centre is within 0.05 mm of X,Y; a track if the point lies on it (within half width + 0.05)."""
import sys, pcbnew
bp = sys.argv[1]; b = pcbnew.LoadBoard(bp); n = 0; ALL = list(b.GetTracks()); gone = []
for spec in sys.argv[2:]:
    f = spec.rsplit(":", 3) if spec.count(":") >= 3 else spec.rsplit(":", 2)
    net, x, y = f[0], pcbnew.FromMM(float(f[1])), pcbnew.FromMM(float(f[2])); lay = f[3] if len(f) > 3 else None
    for t in ALL:
        if not t.GetNetname().endswith(net): continue
        if lay and b.GetLayerName(t.GetLayer()) != lay: continue
        if t.Type() == pcbnew.PCB_VIA_T:
            hit = (t.GetPosition() - pcbnew.VECTOR2I(x, y)).EuclideanNorm() < 50000
        else:
            hit = t.HitTest(pcbnew.VECTOR2I(x, y), 50000)
        if hit and t not in gone: gone.append(t); n += 1
for t in gone: b.Remove(t)
print("removed", n); pcbnew.SaveBoard(bp, b)
