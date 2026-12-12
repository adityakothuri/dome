"""D-099 FET feed check (kipython): for a FET's source pads, list every narrow track (< WMAX mm) of their net within
R mm whose removal alone takes any of those pads off the net's main island (zones filled once, union-find by
geometric contact, as scripts/d098_cut_check.py). Empty list = the pads are fed by pour / wide copper only.
Use: kipython scripts/d099_fet_feed.py BOARD REF[:PADS] [REF[:PADS] ...] [--wmax 1.0] [--r 8]"""
import sys, pcbnew
NM = 1e6
args = [a for a in sys.argv[2:] if not a.startswith("--")]
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
WMAX, R = arg("--wmax", 1.0), arg("--r", 8.0)
args = [a for a in args if not a.replace(".", "").isdigit()]
b = pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
def polyhit(a, b):
    c = pcbnew.SHAPE_POLY_SET(a); c.BooleanIntersection(b)
    return c.OutlineCount() > 0


CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]


def build(full):
    items = []
    for t in b.GetTracks():
        if t.GetNetname() == full:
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
    edges = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            pass  # zone-zone overlap of the same net also connects
            for L, si in items[i][2].items():
                sj = items[j][2].get(L)
                if sj is None: continue
                hit = (sj.Collide(si.Outline(0).CPoint(0)) or si.Collide(sj.Outline(0).CPoint(0)) or polyhit(si, sj)) if (items[i][0] == "z" and items[j][0] == "z") else (sj.Collide(si, 0) if items[j][0] == "z" else si.Collide(sj, 0))
                if hit: edges.append((i, j)); break
    return items, edges


def comps(n, edges, skip):
    par = list(range(n))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i, j in edges:
        if i in skip or j in skip: continue
        par[find(i)] = find(j)
    return find


FPS = {f.GetReference(): f for f in b.GetFootprints()}
for spec in args:
    ref, _, pads = spec.partition(":")
    fp = FPS[ref]
    want = pads.split(",") if pads else ["1", "2", "3"]
    tp = [p for p in fp.Pads() if p.GetNumber() in want]
    full = tp[0].GetNetname()
    items, edges = build(full)
    n = len(items)
    pidx = [i for i, it in enumerate(items) if it[0] == "p"]
    tidx = [i for i in pidx if any(items[i][1].m_Uuid.AsString() == q.m_Uuid.AsString() for q in tp)]
    c = fp.GetPosition()

    def lost(skip):
        find = comps(n, edges, skip)
        cnt = {}
        for i in pidx: cnt[find(i)] = cnt.get(find(i), 0) + 1
        main = max(cnt, key=cnt.get)
        return [items[i][1].GetNumber() for i in tidx if find(i) != main]
    base = lost(set())
    bad = []
    for i, it in enumerate(items):
        if it[0] != "t" or it[1].Type() == pcbnew.PCB_VIA_T or it[1].GetWidth() >= WMAX * NM: continue
        t = it[1]
        if (t.GetStart() - c).EuclideanNorm() > R * NM and (t.GetEnd() - c).EuclideanNorm() > R * NM: continue
        l = lost({i})
        if len(l) > len(base):
            bad.append("%s w%.2f %.2f,%.2f->%.2f,%.2f loses pads %s" % (b.GetLayerName(t.GetLayer()), t.GetWidth() / NM,
                       t.GetStart().x / NM, t.GetStart().y / NM, t.GetEnd().x / NM, t.GetEnd().y / NM, l))
    print("%s %s pads %s: off-main now %s; single narrow tracks carrying them: %s" % (ref, full.split("/")[-1], want, base, bad or "none"))
