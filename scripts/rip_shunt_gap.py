"""D-089a: delete the old Kelvin stubs (tracks / vias of the shunt's own two nets) that start inside the gap between a
shunt's pads, so the net ties can sit on the inner pad edges (kipython). Use: kipython scripts/rip_shunt_gap.py ABS_BOARD REF... [--write]
Deletes every track / via of the shunt's pad nets with an end point in the gap box (between the inner pad edges + 0.3 mm
into each pad, full pad width), and any track of those nets with width <= 0.26 joined to such a via."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); M = pcbnew.ToMM
refs = [a for a in sys.argv[2:] if not a.startswith("--")]
rm = {}
for r in refs:
    f = b.FindFootprintByReference(r); p1, p2 = list(f.Pads())[:2]
    nets = {p1.GetNetname(), p2.GetNetname()}
    bb1, bb2 = p1.GetBoundingBox(), p2.GetBoundingBox()
    x0, x1 = min(bb1.GetLeft(), bb2.GetLeft()), max(bb1.GetRight(), bb2.GetRight())
    lo = min(bb1.GetBottom(), bb2.GetBottom()) - 300000; hi = max(bb1.GetTop(), bb2.GetTop()) + 300000
    inbox = lambda p: x0 <= p.x <= x1 and lo <= p.y <= hi
    vias = []
    for t in b.GetTracks():
        if t.GetNetname() not in nets: continue
        pts = [t.GetPosition()] if t.Type() == pcbnew.PCB_VIA_T else [t.GetStart(), t.GetEnd()]
        if any(inbox(p) for p in pts):
            rm[t.m_Uuid.AsString()] = t
            if t.Type() == pcbnew.PCB_VIA_T: vias.append(t.GetPosition())
    for t in b.GetTracks():
        if t.GetNetname() in nets and t.Type() != pcbnew.PCB_VIA_T and t.GetWidth() <= 260000 and \
                any((p - v).EuclideanNorm() < 30000 for v in vias for p in (t.GetStart(), t.GetEnd())):
            rm[t.m_Uuid.AsString()] = t
for t in rm.values():
    print("rm", t.GetNetname().split("/")[-1], "via" if t.Type() == pcbnew.PCB_VIA_T else b.GetLayerName(t.GetLayer()))
    b.Remove(t)
print("removed", len(rm))
if "--write" in sys.argv: b.Save(sys.argv[1])
