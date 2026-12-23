"""kipython apply_gd.py BOARD OPS.json [--moves] : rip + add gate-drive copper, add zone, refill, save in place."""
import sys, json, pcbnew
bp, op = sys.argv[1], json.load(open(sys.argv[2]))
B = pcbnew.LoadBoard(bp); N = B.GetNetsByName(); M = pcbnew.FromMM
def net(n):
    for k in N.keys():
        s = str(k)
        if s == n or s.endswith("/" + n): return N[k]
    raise KeyError(n)
sh = lambda t: t.GetNetname().split("/")[-1]
near = lambda p, x, y: abs(p.x - M(x)) < 20000 and abs(p.y - M(y)) < 20000
rm = []
for t in B.GetTracks():
    n = sh(t)
    if n in op["rip_nets"]: rm.append(t); continue
    for r in op["rip_items"]:
        if r["net"] != n: continue
        isv = t.Type() == pcbnew.PCB_VIA_T
        if "via" in r and isv and near(t.GetPosition(), *r["via"]): rm.append(t)
        elif "layer" in r and not isv and B.GetLayerName(t.GetLayer()) == r["layer"]: rm.append(t)
        elif "seg" in r and not isv:
            (a, b) = r["seg"]; s, e = t.GetStart(), t.GetEnd()
            if (near(s, *a) and near(e, *b)) or (near(s, *b) and near(e, *a)): rm.append(t)
u = {t.m_Uuid.AsString(): t for t in rm}
for t in u.values(): B.Remove(t)
print("removed", len(u))
if "--moves" in sys.argv:
    for ref, x, y, r in op["moves"]:
        f = B.FindFootprintByReference(ref); f.SetLocked(False)
        f.SetPosition(pcbnew.VECTOR2I(M(x), M(y))); f.SetOrientationDegrees(r); f.SetLocked(True)
for L, n, w, pts in op["tracks"]:
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(B); t.SetStart(pcbnew.VECTOR2I(M(a[0]), M(a[1]))); t.SetEnd(pcbnew.VECTOR2I(M(b[0]), M(b[1])))
        t.SetWidth(M(w)); t.SetLayer(B.GetLayerID(L)); t.SetNet(net(n)); B.Add(t)
for n, x, y, d in op["vias"]:
    v = pcbnew.PCB_VIA(B); v.SetPosition(pcbnew.VECTOR2I(M(x), M(y))); v.SetWidth(M(d)); v.SetDrill(M(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net(n)); B.Add(v)
tmpl = [z for z in B.Zones() if sh(z) == "GND" and not z.GetIsRuleArea() and z.GetZoneName().startswith("PWR_GND_F.Cu")][0]
for n, L, name, pts in op["zones"]:
    if any(z.GetZoneName() == name for z in B.Zones()): continue
    z = pcbnew.ZONE(B); z.SetLayer(B.GetLayerID(L)); z.SetNet(net(n)); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(M(x), M(y))
    z.SetLocalClearance(tmpl.GetLocalClearance()); z.SetMinThickness(tmpl.GetMinThickness())
    z.SetPadConnection(tmpl.GetPadConnection()); z.SetThermalReliefGap(tmpl.GetThermalReliefGap())
    z.SetThermalReliefSpokeWidth(tmpl.GetThermalReliefSpokeWidth()); z.SetIslandRemovalMode(tmpl.GetIslandRemovalMode())
    z.SetAssignedPriority(tmpl.GetAssignedPriority()); B.Add(z)
pcbnew.ZONE_FILLER(B).Fill(B.Zones())
B.Save(bp); print("saved", bp)
