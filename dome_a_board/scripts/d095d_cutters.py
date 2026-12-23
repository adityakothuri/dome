"""List other-net tracks / vias inside given zones' outlines on their layer (kipython).
Use: kipython scripts/d095d_cutters.py BOARD ZONE_NAME:LAYER ..."""
import sys, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
zs = {z.GetZoneName(): z for z in b.Zones()}
for spec in sys.argv[2:]:
    zn, ln = spec.split(":"); z = zs[zn]; L = b.GetLayerID(ln); o = z.Outline(); c = collections.Counter()
    for t in b.GetTracks():
        if t.GetNetname() == z.GetNetname() or not t.IsOnLayer(L): continue
        pts = [t.GetPosition()] if t.Type() == pcbnew.PCB_VIA_T else [t.GetStart(), t.GetEnd(), (t.GetStart() + t.GetEnd()) / 2]
        if any(o.Contains(pcbnew.VECTOR2I(p)) for p in pts): c[t.GetNetname().split("/")[-1]] += 1
    print(zn, ln, dict(c))
