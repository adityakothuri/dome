"""Import a Freerouting session onto the board, keeping every existing (locked) track and via (kipython).
Use: kipython scripts/fr_import.py BOARD SES OUT_BOARD
KiCad's SES import rewrites the copper from the session; the session also carries the fixed copper it was given.
This script loads the board twice, imports into one, and adds to the original only the tracks / vias that are NEW
(not matching an existing item by layer, end points, width and net), so locked copper is never touched."""
import sys, pcbnew
board, ses, out = sys.argv[1:4]
def key(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition(); return ("v", round(p.x / 1e3), round(p.y / 1e3), t.GetNetname())
    a, b = t.GetStart(), t.GetEnd()
    e = sorted([(round(a.x / 1e3), round(a.y / 1e3)), (round(b.x / 1e3), round(b.y / 1e3))])
    return ("t", t.GetLayer(), e[0], e[1], t.GetNetname())
orig = pcbnew.LoadBoard(board)
have = {key(t) for t in orig.GetTracks()}
tmp = pcbnew.LoadBoard(board)
if not pcbnew.ImportSpecctraSES(tmp, ses):
    sys.exit("SES import failed")
nets = orig.GetNetsByName()
nt = nv = 0
for t in tmp.GetTracks():
    if key(t) in have:
        continue
    if t.Type() == pcbnew.PCB_VIA_T:
        v = pcbnew.PCB_VIA(orig); v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(pcbnew.F_Cu))
        v.SetDrill(t.GetDrill()); v.SetViaType(t.GetViaType()); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(nets[t.GetNetname()]); orig.Add(v); nv += 1
    else:
        s = pcbnew.PCB_TRACK(orig); s.SetStart(t.GetStart()); s.SetEnd(t.GetEnd()); s.SetWidth(t.GetWidth())
        s.SetLayer(t.GetLayer()); s.SetNet(nets[t.GetNetname()]); orig.Add(s); nt += 1
print("tmp items", len(tmp.GetTracks()), "orig", len(have), "added tracks", nt, "vias", nv)
orig.Save(out)
