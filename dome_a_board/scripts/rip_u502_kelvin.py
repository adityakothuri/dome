"""D-089a follow-up: remove the old Kelvin sense copper of U502 SENSE pins 7-14 (kipython).
Use: kipython scripts/rip_u502_kelvin.py ABS_BOARD [--write]
After pcb_sync the U502 SENSE pins sit on the new *_SNS_P / *_SNS_N nets while their old Kelvin tracks are still on
CHG_BUS / *_CHG_IN (wrong net). Walks from each SENSE pad along connected tracks (width <= 0.26 mm) and vias, never
through another pad, and deletes the chain; also deletes In2 junction segments 97c95dfc / afaed2a1."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); M = pcbnew.ToMM
u = b.FindFootprintByReference("U502")
pads = [p for p in u.Pads() if p.GetNumber() in [str(i) for i in range(7, 15)]]
tr = [t for t in b.GetTracks()]
def ends(t):
    return [t.GetPosition()] if t.Type() == pcbnew.PCB_VIA_T else [t.GetStart(), t.GetEnd()]
def hit(t, pt, lay):
    if t.Type() == pcbnew.PCB_VIA_T:
        return (t.GetPosition() - pt).EuclideanNorm() < t.GetWidth(pcbnew.F_Cu) / 2
    return t.IsOnLayer(lay) and any((e - pt).EuclideanNorm() < 20000 for e in ends(t))
gone = set(); frontier = []
for p in pads:
    for t in tr:
        if t.Type() != pcbnew.PCB_VIA_T and t.GetWidth() <= 260000 and t.GetLayer() == pcbnew.F_Cu and \
                any(p.HitTest(e) for e in ends(t)) and t.GetNetname().split("/")[-1] != p.GetNetname().split("/")[-1]:
            frontier.append(t)
while frontier:
    t = frontier.pop()
    k = t.m_Uuid.AsString()
    if k in gone:
        continue
    gone.add(k)
    for e in ends(t):
        lays = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu] if t.Type() == pcbnew.PCB_VIA_T else [t.GetLayer()]
        onpad = any(pd.HitTest(e) and pd.GetParentFootprint().GetReference() != "U502" for fp in b.GetFootprints() for pd in fp.Pads()
                    if abs(pd.GetPosition().x - e.x) < 3e6 and abs(pd.GetPosition().y - e.y) < 3e6)
        if onpad:
            continue
        for o in tr:
            if o.m_Uuid.AsString() in gone or o.GetNetname() != t.GetNetname():
                continue
            if o.Type() != pcbnew.PCB_VIA_T and o.GetWidth() > 260000:
                continue
            if any(hit(o, e, L) for L in lays):
                frontier.append(o)
for t in tr:
    if t.m_Uuid.AsString()[:8] in ("97c95dfc", "afaed2a1"):
        gone.add(t.m_Uuid.AsString())
n = 0
for t in tr:
    if t.m_Uuid.AsString() in gone:
        print("rm", t.GetNetname().split("/")[-1], b.GetLayerName(t.GetLayer()) if t.Type() != pcbnew.PCB_VIA_T else "via",
              round(M(ends(t)[0].x), 2), round(M(ends(t)[0].y), 2)); b.Remove(t); n += 1
print("removed", n)
if "--write" in sys.argv:
    b.Save(sys.argv[1])
