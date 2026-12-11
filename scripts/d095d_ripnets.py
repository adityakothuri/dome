"""Remove every track / via of the given nets (kipython). Use: kipython scripts/d095d_ripnets.py BOARD NET,NET,..."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); ns = set(sys.argv[2].split(","))
g = [t for t in b.GetTracks() if t.GetNetname().split("/")[-1] in ns]
for t in g: b.Remove(t)
print("removed", len(g)); pcbnew.SaveBoard(sys.argv[1], b)
