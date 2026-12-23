#!/usr/bin/env kipython
"""Merge step: check single-run layout findings against the board file (read-only; never saved).
Run from the repo root: kipython audit/tools/verify_single.py > audit/tools/verify_single_output.txt"""
import pcbnew

b = pcbnew.LoadBoard("kicad/dome-a-core/dome-a-core.kicad_pcb")
mm = pcbnew.ToMM
zones = list(b.Zones())
for z in zones:
    pass

def zone_layers_with_net(net, x, y):
    """Copper zones of `net` whose filled polygon contains (x, y) mm, per layer."""
    out = []
    p = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    for z in zones:
        if z.GetNetname() != net:
            continue
        for lyr in z.GetLayerSet().Seq():
            if z.HitTestFilledArea(lyr, p):
                out.append(b.GetLayerName(lyr))
    return sorted(set(out))

def tracks_at(net, x, y, r=0.01):
    p = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    res = []
    for t in b.GetTracks():
        if t.GetNetname() != net or t.Type() == pcbnew.PCB_VIA_T:
            continue
        if t.HitTest(p, pcbnew.FromMM(r)):
            res.append((b.GetLayerName(t.GetLayer()), round(mm(t.GetWidth()), 3)))
    return res

def footprint(ref):
    return next(f for f in b.GetFootprints() if f.GetReference() == ref)

print("== B5-002: vias under U1201 exposed pad: which layers carry copper of the same net at each via")
fp = footprint("U1201")
for pad in fp.Pads():
    if pad.GetNumber() == "15":
        net = pad.GetNetname()
        bb = pad.GetBoundingBox()
        print(f" pad {pad.GetNumber()} net {net} size {mm(pad.GetSize().x):.2f} x {mm(pad.GetSize().y):.2f}")
        for v in b.GetTracks():
            if v.Type() != pcbnew.PCB_VIA_T:
                continue
            if bb.Contains(v.GetPosition()) or (v.GetNetname() == net and ((v.GetPosition().x-pad.GetPosition().x)**2+(v.GetPosition().y-pad.GetPosition().y)**2)**0.5 < pcbnew.FromMM(4)):
                x, y = mm(v.GetPosition().x), mm(v.GetPosition().y)
                print(f"   via ({x:.2f},{y:.2f}) net {v.GetNetname()} drill {mm(v.GetDrillValue()):.2f}"
                      f" zones-on-layers {zone_layers_with_net(v.GetNetname(), x, y)} tracks {tracks_at(v.GetNetname(), x, y)}")

print("\n== B1(run2)-003 / B2(run1) ACN: nets and copper at R182, R103, R101, R102/ACN parts")
for ref in ("R101", "R103", "R104", "R182", "Q101", "C113"):
    try:
        fp = footprint(ref)
    except StopIteration:
        continue
    for pad in fp.Pads():
        x, y = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
        print(f" {ref}.{pad.GetNumber()} net {pad.GetNetname()} at ({x:.2f},{y:.2f}) zones {zone_layers_with_net(pad.GetNetname(), x, y)}"
              f" tracks {tracks_at(pad.GetNetname(), x, y)}")

print("\n== U1201 pad-15 holes: copper of VBAT_SYS on each layer at each hole")
fp = footprint("U1201")
for pad in fp.Pads():
    if pad.GetNumber() == "15":
        x, y = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
        print(f" pad15 ({x:.2f},{y:.2f}) size {mm(pad.GetSize().x):.2f} drill {mm(pad.GetDrillSize().x):.2f} attr {pad.GetAttribute()} "
              f"copper layers {[b.GetLayerName(l) for l in pad.GetLayerSet().CuStack()]} zones {zone_layers_with_net('VBAT_SYS', x, y)}")

print("\n== PV_POS fill islands: which filled outline holds R182.1, R103.1, R101.1; island area")
def island(net, x, y):
    p = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    for z in zones:
        if z.GetNetname() != net:
            continue
        for lyr in z.GetLayerSet().Seq():
            poly = z.GetFilledPolysList(lyr)
            for i in range(poly.OutlineCount()):
                o = poly.Outline(i)
                if o.PointInside(p):
                    bb = o.BBox()
                    return (z.GetZoneName(), b.GetLayerName(lyr), i, round(abs(o.Area()) / 1e12, 1),
                            (round(mm(bb.GetX()), 1), round(mm(bb.GetY()), 1), round(mm(bb.GetRight()), 1), round(mm(bb.GetBottom()), 1)))
    return None
for ref, pin in (("R182", "1"), ("R103", "1"), ("R101", "1"), ("C101", "1"), ("F201", "2")):
    try:
        fp = footprint(ref)
    except StopIteration:
        continue
    for pad in fp.Pads():
        if pad.GetNumber() == pin:
            x, y = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
            print(f" {ref}.{pin} {pad.GetNetname()} island {island(pad.GetNetname(), x, y)}")
print("\n== tracks of PV_POS near R103 / R182 (endpoints)")
for t in b.GetTracks():
    if t.GetNetname() == "PV_POS" and t.Type() != pcbnew.PCB_VIA_T:
        s, e = t.GetStart(), t.GetEnd()
        xs = (mm(s.x), mm(s.y), mm(e.x), mm(e.y))
        if 170 < min(xs[0], xs[2]) < 200 and 28 < min(xs[1], xs[3]) < 60:
            print(f"  {b.GetLayerName(t.GetLayer())} w {mm(t.GetWidth()):.2f} ({xs[0]:.2f},{xs[1]:.2f})->({xs[2]:.2f},{xs[3]:.2f})")
    if t.GetNetname() == "PV_POS" and t.Type() == pcbnew.PCB_VIA_T:
        x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
        if 170 < x < 200 and 28 < y < 60:
            print(f"  via ({x:.2f},{y:.2f}) zones {zone_layers_with_net('PV_POS', x, y)}")
