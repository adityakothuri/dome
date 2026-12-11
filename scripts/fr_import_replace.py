"""D-095: import a Freerouting session in which the low-current signal copper was rippable (kipython).
Use: kipython scripts/fr_import_replace.py PROJECT_BOARD SES OUT_BOARD NETS_FILE
NETS_FILE = one net name per line (the DSN's Sig group). For those nets every track / via on PROJECT_BOARD is
replaced by the session's copper of that net; every other net's copper is left exactly as it is on the board.
Load from and save into the same folder only (TOOLS.md: a board saved over a project rewrites its .kicad_pro)."""
import sys, pcbnew
board, ses, out, nf = sys.argv[1:5]
nets = set(l.strip() for l in open(nf) if l.strip())
orig = pcbnew.LoadBoard(board); tmp = pcbnew.LoadBoard(board)
if not pcbnew.ImportSpecctraSES(tmp, ses):
    sys.exit("SES import failed")
gone = [t for t in orig.GetTracks() if t.GetNetname() in nets]
for t in gone: orig.Remove(t)
nn = orig.GetNetsByName(); nt = nv = 0
for t in tmp.GetTracks():
    if t.GetNetname() not in nets: continue
    if t.Type() == pcbnew.PCB_VIA_T:
        v = pcbnew.PCB_VIA(orig); v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(pcbnew.F_Cu))
        v.SetDrill(t.GetDrill()); v.SetViaType(t.GetViaType()); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(nn[t.GetNetname()]); orig.Add(v); nv += 1
    elif t.Type() == pcbnew.PCB_TRACE_T:
        s = pcbnew.PCB_TRACK(orig); s.SetStart(t.GetStart()); s.SetEnd(t.GetEnd()); s.SetWidth(t.GetWidth())
        s.SetLayer(t.GetLayer()); s.SetNet(nn[t.GetNetname()]); orig.Add(s); nt += 1
print("removed", len(gone), "added tracks", nt, "vias", nv)
pcbnew.SaveBoard(out, orig)
