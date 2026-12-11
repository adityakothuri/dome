"""D-095f: remove other nets' Default-class tracks / vias that collide with copper new since BEFORE (kipython).
Use: kipython scripts/d095f_rip_victims.py BEFORE.kicad_pcb BOARD  -> prints JSON {victims:[nets], removed:n}; saves BOARD."""
import sys, json, pcbnew
NM = 1e6
def key(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition(); return ("v", p.x // 1000, p.y // 1000, t.GetNetname())
    a, b = t.GetStart(), t.GetEnd(); e = sorted([(a.x // 1000, a.y // 1000), (b.x // 1000, b.y // 1000)])
    return ("t", t.GetLayer(), e[0], e[1], t.GetNetname())
B = pcbnew.LoadBoard(sys.argv[1]); have = {key(t) for t in B.GetTracks()}
b = pcbnew.LoadBoard(sys.argv[2]); new = [t for t in b.GetTracks() if key(t) not in have]
nets = {t.GetNetname() for t in new}
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
rip = []
for t in b.GetTracks():
    if t.GetNetname() in nets or t.GetNetClassName() != "Default": continue
    if t.Type() == pcbnew.PCB_VIA_T and t.GetWidth(pcbnew.F_Cu) < 600000: continue
    tb = t.GetBoundingBox(); tb.Inflate(400000)
    for n in new:
        if not tb.Intersects(n.GetBoundingBox()): continue
        if any(t.IsOnLayer(L) and n.IsOnLayer(L) and t.GetEffectiveShape(L).Collide(n.GetEffectiveShape(L).get() if hasattr(n.GetEffectiveShape(L), "get") else n.GetEffectiveShape(L), int(0.17 * NM)) for L in CU):
            rip.append(t); break
vict = sorted({t.GetNetname() for t in rip})
for t in rip: b.Remove(t)
pcbnew.SaveBoard(sys.argv[2], b)
print(json.dumps({"victims": vict, "removed": len(rip), "new": len(new)}))
