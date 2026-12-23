"""Delete every track / via of the given nets (kipython). Use: kipython scripts/rip_nets.py ABS_BOARD NET,NET [--write]"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); nets = set(sys.argv[2].split(","))
rm = [t for t in b.GetTracks() if t.GetNetname().split("/")[-1] in nets]
for t in rm: b.Remove(t)
print("removed", len(rm))
if "--write" in sys.argv: b.Save(sys.argv[1])
