"""D-098 cut check (kipython): for each narrowed BAT_BANK segment, remove it virtually and list the pads of the net
that are no longer connected to the net's largest copper island (zones refilled, the net's tracks, vias, pads and
fills joined by geometric contact). Use: kipython scripts/d098_cut_check.py BOARD NET X,Y[,X,Y...] -- each X,Y picks
the track segment(s) of NET through that point (all picked segments are cut together).
Prints per pad: ref.pad, footprint value; a pad listed would lose its connection without the cut copper."""
import sys, pcbnew
NM = 1e6
b = pcbnew.LoadBoard(sys.argv[1]); NET = sys.argv[2]
pts = list(map(float, sys.argv[3].split(","))); pts = [(pts[i], pts[i + 1]) for i in range(0, len(pts), 2)]
full = [str(n) for n in b.GetNetsByName().keys() if str(n).split("/")[-1] == NET][0]
cut = []
for t in b.GetTracks():
    if t.GetNetname() == full and t.Type() == pcbnew.PCB_TRACE_T:
        for x, y in pts:
            if t.HitTest(pcbnew.VECTOR2I(int(x * NM), int(y * NM)), 1000): cut.append(t)
print("cut segments:", [(b.GetLayerName(t.GetLayer()), round(t.GetWidth() / NM, 2), round(t.GetStart().x / NM, 2), round(t.GetStart().y / NM, 2), round(t.GetEnd().x / NM, 2), round(t.GetEnd().y / NM, 2)) for t in cut])


def components(skip):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    items = []  # (kind, obj, {layer: shape})
    CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
    for t in b.GetTracks():
        if t.GetNetname() != full or any(t.m_Uuid.AsString() == s.m_Uuid.AsString() for s in skip): continue
        items.append(("t", t, {L: t.GetEffectiveShape(L) for L in CU if t.IsOnLayer(L)}))
    for p in b.GetPads():
        if p.GetNetname() == full:
            items.append(("p", p, {L: p.GetEffectiveShape(L) for L in CU if p.IsOnLayer(L)}))
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != full: continue
        for L in CU:
            if not z.IsOnLayer(L): continue
            f = z.GetFilledPolysList(L)
            for k in range(f.OutlineCount()):
                fr = pcbnew.SHAPE_POLY_SET(); fr.AddOutline(f.Outline(k))
                for h in range(f.HoleCount(k)): fr.AddHole(f.Hole(k, h))
                items.append(("z", fr, {L: fr}))
    n = len(items); par = list(range(n))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i in range(n):
        for j in range(i + 1, n):
            for L, si in items[i][2].items():
                sj = items[j][2].get(L)
                if sj is None: continue
                if items[i][0] == "z" and items[j][0] == "z": continue
                if items[i][0] == "z": hit = si.Collide(sj, 0)
                elif items[j][0] == "z": hit = sj.Collide(si, 0)
                else: hit = si.Collide(sj, 0)
                if hit: par[find(i)] = find(j); break
    comp = {}
    for i in range(n): comp.setdefault(find(i), []).append(i)
    return items, comp


for label, skip in (("with", []), ("without", cut)):
    items, comp = components(skip)
    big = max(comp.values(), key=lambda c: sum(1 for i in c if items[i][0] == "p"))
    lost = [items[i][1] for c in comp.values() if c is not big for i in c if items[i][0] == "p"]
    print(label, "cut copper: islands", len(comp), "pads off the main island:",
          ["%s.%s (%s)" % (p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetParentFootprint().GetValue()[:40]) for p in lost])
