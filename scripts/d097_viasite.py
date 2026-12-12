"""D-097 diag (generalised from D-095e): any pad -> short F.Cu / B.Cu stub -> 0.6 / 0.3 GND via, ripping Default-class tracks that sit under the
via on In2 / the far layer (kipython). Use: kipython scripts/d095e_padvia.py BOARD REF.PAD [--write]
Candidates: 0.1 mm grid within 3 mm of the pad. The stub (0.3 mm, the pad's layer) must clear every other-net item on
that layer by 0.2 mm (PV 1.05) and other-net fills by 0.5; the via must clear everything on all layers as in
d095e_stitch.py, EXCEPT Default-class tracks on the other layers (they are ripped, net names printed for re-routing).
Choice: fewest ripped segments, then shortest stub. Prints JSON {ok, via, ripped_nets}."""
import sys, json, pcbnew
NM = 1e6; mm = lambda v: int(v * NM)
b = pcbnew.LoadBoard(sys.argv[1]); ref, num = sys.argv[2].split(".")
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pad = [p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num][0]
NET = pad.GetNetname(); CLS = pad.GetNetClassName().split(",")
VD = (0.45, 0.2) if "Default" in CLS else (0.6, 0.3) if NET == "GND" or "Stage" in CLS else (0.85, 0.3)
PL = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
R, DR, W = mm(VD[0] / 2), mm(VD[1] / 2), mm(0.15 if "Default" in CLS else 0.3)
pv = lambda it: "PV" in it.GetNetClassName().split(",")
P0 = pad.GetPosition(); box = mm(3.6)
near = lambda it: it.GetBoundingBox().Intersects(pcbnew.BOX2I(pcbnew.VECTOR2I(P0.x - box, P0.y - box), pcbnew.VECTOR2L(2 * box, 2 * box)))
others = [t for t in b.GetTracks() if t.GetNetname() != NET and near(t)] + [p for p in b.GetPads() if p.GetNetname() != NET and near(p)]
holes = [(t.GetPosition(), t.GetDrill() // 2) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and near(t)] + \
        [(p.GetPosition(), max(p.GetDrillSize().x, p.GetDrillSize().y) // 2) for p in b.GetPads() if p.GetDrillSize().x > 0 and near(p)]
zf = [(z, L, z.GetFilledPolysList(L)) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() != NET for L in CU if z.IsOnLayer(L)]
outline = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outline, False)
rippable = lambda it: it.Type() in (pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T) and it.GetNetClassName() == "Default"
best = None
for dx in range(-30, 31):
    for dy in range(-30, 31):
        p = pcbnew.VECTOR2I(P0.x + dx * mm(0.1), P0.y + dy * mm(0.1)); d = (p - P0).EuclideanNorm()
        if d > mm(3) or d < mm(0.5) or not outline.Contains(p): continue
        if best and d > best[1] and best[0] == 0: continue
        if any((h - p).EuclideanNorm() < DR + hr + mm(0.55) for h, hr in holes): continue
        via = pcbnew.SHAPE_CIRCLE(p, R); stub = pcbnew.SHAPE_SEGMENT(P0, p, W); rip = []; ok = True
        for it in others:
            cl = mm(1.05) if pv(it) else mm(0.25)
            for L in CU:
                if not it.IsOnLayer(L): continue
                sh = it.GetEffectiveShape(L)
                if sh.Collide(via, cl) or (L == PL and sh.Collide(stub, mm(0.2) if not pv(it) else mm(1.05))):
                    if rippable(it): rip.append(it)
                    else: ok = False
                    break
            if not ok: break
        if not ok: continue
        for z, L, f in (zf if "--soft" not in sys.argv else []):
            cl = mm(1.05) if pv(z) else mm(0.5)
            if f.OutlineCount() and (f.Collide(p, R + cl) or (L == PL and f.Collide(pcbnew.SEG(P0, p), W // 2 + cl))): ok = False; break
        if not ok: continue
        k = (len(rip), d)
        if best is None or k < (best[0], best[1]): best = (len(rip), d, p, rip)
if best is None:
    print(json.dumps({"ok": False})); sys.exit()
_, d, p, rip = best
nets = sorted(set(t.GetNetname() for t in rip))
if "--write" in sys.argv:
    for t in rip: b.Remove(t)
    g = b.GetNetsByName()["GND"]
    v = pcbnew.PCB_VIA(b); v.SetPosition(p); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(g); b.Add(v)
    s = pcbnew.PCB_TRACK(b); s.SetStart(P0); s.SetEnd(p); s.SetWidth(W); s.SetLayer(PL); s.SetNet(g); b.Add(s)
    pcbnew.SaveBoard(sys.argv[1], b)
print(json.dumps({"ok": True, "via": [round(p.x / NM, 2), round(p.y / NM, 2)], "stub_mm": round(d / NM, 2), "ripped": len(rip), "ripped_nets": nets}))
