"""Merge vias of one net closer than 1.0 mm (two dog-bones that chose the same plane via spot): keep the first,
remove the second and tie its stub end to the kept via with a 0.3 mm F.Cu track. kipython: BOARD [--write]"""
import math, sys, pcbnew
NM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
gone, n = set(), 0
for i, a in enumerate(vias):
    if id(a) in gone:
        continue
    for c in vias[i + 1:]:
        if id(c) in gone or c.GetNetname() != a.GetNetname():
            continue
        pa, pc = a.GetPosition(), c.GetPosition()
        if math.hypot(pa.x - pc.x, pa.y - pc.y) < 1.0 * NM:
            gone.add(id(c))
            b.Remove(c)
            if (pa.x, pa.y) != (pc.x, pc.y):
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(pc); t.SetEnd(pa); t.SetWidth(int(0.3 * NM)); t.SetLayer(pcbnew.F_Cu)
                t.SetNet(a.GetNet()); t.SetLocked(True); b.Add(t)
            n += 1
print("merged", n)
if "--write" in sys.argv:
    b.Save(sys.argv[1])
