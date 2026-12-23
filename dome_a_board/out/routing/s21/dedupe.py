# dedupe.py BOARD: same-net vias closer than 0.12 mm -> keep the smallest diameter one (kipython, in place)
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); vs = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
rm = set(); n = 0
for i, a in enumerate(vs):
    for c in vs[i+1:]:
        if a.GetNetCode() == c.GetNetCode() and (a.GetPosition() - c.GetPosition()).EuclideanNorm() < 120000:
            big = a if a.GetWidth() > c.GetWidth() else c
            if big.m_Uuid.AsString() not in rm:
                rm.add(big.m_Uuid.AsString()); b.Remove(big); n += 1
if n: pcbnew.SaveBoard(sys.argv[1], b)
print("dedupe removed", n)
