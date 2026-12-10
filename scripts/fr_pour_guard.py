"""Remove autorouted copper that split a power pour (kipython).
Use: kipython scripts/fr_pour_guard.py BEFORE.kicad_pcb AFTER.kicad_pcb NETS(comma list) [--write]
BEFORE = the filled board the DSN was made from; AFTER = the session imported and REFILLED (kicad-cli --refill-zones
--save-board). NETS = the pour nets that lost connectivity (DRC unconnected went up). For each zone of those nets the
copper the refill took away (BEFORE fill minus AFTER fill) is found; every NEW track / via (not in BEFORE) that touches
that lost copper within 0.05 mm (In1, the GND plane, is skipped: vias through it are expected) marks its net, and all new copper of the marked nets is removed from AFTER (they are
re-routed later). Zone matching by UUID."""
import sys, pcbnew
NM = 1e6
before, after, nets = sys.argv[1], sys.argv[2], set(sys.argv[3].split(","))
def key(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition(); return ("v", round(p.x / 1e3), round(p.y / 1e3), t.GetNetname())
    a, b = t.GetStart(), t.GetEnd()
    e = sorted([(round(a.x / 1e3), round(a.y / 1e3)), (round(b.x / 1e3), round(b.y / 1e3))])
    return ("t", t.GetLayer(), e[0], e[1], t.GetNetname())
B = pcbnew.LoadBoard(before)
A = pcbnew.LoadBoard(after)
have = {key(t) for t in B.GetTracks()}
az = {z.m_Uuid.AsString(): z for z in A.Zones()}
lost = []
for z in B.Zones():
    if z.GetIsRuleArea() or z.GetNetname() not in nets:
        continue
    za = az.get(z.m_Uuid.AsString())
    for l in z.GetLayerSet().Seq():
        if not pcbnew.IsCopperLayer(l) or l == pcbnew.In1_Cu:
            continue
        d = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l))
        if za:
            d.BooleanSubtract(za.GetFilledPolysList(l))
        for i in range(d.OutlineCount()):      # pieces under 0.02 mm2 are fill noise, not a cut
            o = pcbnew.SHAPE_POLY_SET(); o.AddOutline(d.Outline(i))
            if o.Area() / 1e12 >= 0.02:
                lost.append((l, z.GetNetname(), o))
new = [t for t in A.GetTracks() if key(t) not in have]
bad = set()
for t in new:
    for (l, net, poly) in lost:
        if t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() != l:
            continue
        if t.Type() == pcbnew.PCB_VIA_T and not t.IsOnLayer(l):
            continue
        if net != t.GetNetname() and poly.Collide(t.GetEffectiveShape(l), int(0.05 * NM)):
            bad.add(t.GetNetname()); break
rm = [t for t in new if t.GetNetname() in bad]
for t in rm:
    A.Remove(t)
print("new items", len(new), "nets marked", len(bad), "items removed", len(rm))
print(",".join(sorted(bad)))
if "--write" in sys.argv:
    A.Save(after)
