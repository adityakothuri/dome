"""Rip the copper that runs from the given pads up to the first junction (kipython). Use:
  kipython scripts/rip_pad_stubs.py ABS_BOARD REF.PAD|REF [REF.PAD|REF ...] [--write]
For each pad (or every netted pad of a footprint, GND excepted: GND pads join the pours / plane) the tracks and vias
that leave it are followed while the chain has exactly one continuation; it stops at a branch, another pad or a zone
(the junction copper stays). Used before an explicit part move (D-090b / D-090d) so the moved pad leaves no stub.
Writes only with --write, only to ABS_BOARD (which must be the project board)."""
import sys, pcbnew
NM = 1e6
args = [a for a in sys.argv[2:] if not a.startswith("--")]
b = pcbnew.LoadBoard(sys.argv[1])
tracks = list(b.GetTracks())
def ends(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        return [t.GetPosition()]
    return [t.GetStart(), t.GetEnd()]
def touching(pt, net, layer_item, skip):
    out = []
    for t in tracks:
        if K(t) in skip or t.GetNetCode() != net:
            continue
        for e in ends(t):
            if (e - pt).EuclideanNorm() < 0.02 * NM and (t.Type() == pcbnew.PCB_VIA_T or layer_item is None
                                                         or layer_item.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer_item.GetLayer()):
                out.append(t); break
    return out
def pad_at(pt, net, lay):
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetCode() == net and p.HitTest(pt) and (lay is None or p.IsOnLayer(lay)):
                return True
    return False
pads = []
for a in args:
    if "." in a:
        r, n = a.split("."); pads += [p for p in b.FindFootprintByReference(r).Pads() if p.GetNumber() == n]
    else:
        pads += [p for p in b.FindFootprintByReference(a).Pads() if p.GetNetname() and p.GetNetname().split("/")[-1] != "GND"]
rm = {}
K = lambda t: t.m_Uuid.AsString()
for p in pads:
    sh = p.GetEffectiveShape(pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
    start = [t for t in tracks if t.GetNetCode() == p.GetNetCode() and K(t) not in rm and any(p.HitTest(e) for e in ends(t))]
    for t0 in start:
        cur, prev_pt = t0, None
        chain = []
        while cur is not None and K(cur) not in rm:
            chain.append(cur); rm[K(cur)] = cur
            far = [e for e in ends(cur) if not p.HitTest(e) and (prev_pt is None or (e - prev_pt).EuclideanNorm() > 0.02 * NM)]
            if cur.Type() == pcbnew.PCB_VIA_T:
                nxt = touching(cur.GetPosition(), cur.GetNetCode(), cur, rm)
                pt = cur.GetPosition()
            else:
                if not far:
                    break
                pt = far[0]
                nxt = touching(pt, cur.GetNetCode(), cur, rm)
                if pad_at(pt, cur.GetNetCode(), cur.GetLayer()):
                    break
            if len(nxt) != 1:
                break
            prev_pt, cur = pt, nxt[0]
print("ripped", len(rm), "items from", len(pads), "pads")
for t in rm.values():
    print(" ", "via" if t.Type() == pcbnew.PCB_VIA_T else b.GetLayerName(t.GetLayer()), t.GetNetname().split("/")[-1],
          [round(pcbnew.ToMM(e.x), 2) for e in ends(t)][:2])
if "--write" in sys.argv:
    for t in rm.values():
        b.Remove(t)
    b.Save(sys.argv[1])
