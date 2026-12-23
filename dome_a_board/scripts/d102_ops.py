"""d102_ops.py OPS.json  -- audit-fix board edits (kipython; loads and saves the project board in place).
ops (mm, KiCad frame):
  {"op":"track","net":N,"layer":L,"w":0.3,"pts":[[x,y],...]}          pts may be "PAD:R1.2"
  {"op":"via","net":N,"at":[x,y],"d":0.85,"drill":0.3}
  {"op":"delseg","net":N,"layer":L,"a":[x,y],"b":[x,y],"tol":0.02}     the one segment with these ends (either order)
  {"op":"delbox","net":N,"box":[x0,y0,x1,y1],"layers":[..],"vias":false}
  {"op":"delvia","at":[x,y],"tol":0.02}
  {"op":"movevia","at":[x,y],"to":[x,y],"tol":0.02}                    track ends of the same net at the old centre follow
  {"op":"movept","net":N,"at":[x,y],"to":[x,y],"layer":L|null,"tol":0.005}   move track end points
  {"op":"fpmove","ref":R,"at":[x,y]|null,"rot":deg|null}
  {"op":"u101_paste"}                                                  rotate the 12 EP paste windows of U101 by 90 deg about the EP centre
  {"op":"drill","ref":R,"drill":1.8}                                   all PTH pads of the footprint
  {"op":"text","text":T,"near":[x,y],"to":[x,y]|null,"new":T2|null,"rot":deg|null,"delete":false}   board silk text
  {"op":"addtext","text":T,"at":[x,y],"h":1.0,"t":0.15,"rot":0,"layer":"F.Silkscreen"}
  {"op":"zone","net":N,"layer":L,"name":S,"prio":P,"pts":[[x,y],...],"clearance":0.2,"minw":0.25,"solid":true}
Net names may be short."""
import sys, json, os, math, pcbnew
NM = 1e6; mm = lambda v: int(round(v * NM)); V = lambda p: pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B)
nets = b.GetNetsByName(); full = {}
for n in nets.keys():
    s = str(n); full.setdefault(s.split("/")[-1], s); full[s] = s
L = {b.GetLayerName(i): i for i in range(pcbnew.PCB_LAYER_ID_COUNT)}
TRK = list(b.GetTracks()); FPS = {f.GetReference(): f for f in b.GetFootprints()}; DRW = list(b.GetDrawings()); ZN = list(b.Zones())
# pcbnew swig breaks GetTracks / FindFootprintByReference after a Remove in the same process: use these snapshots only
PADPOS = {}
for _fp in FPS.values():
    for _pd in _fp.Pads():
        PADPOS.setdefault("%s.%s" % (_fp.GetReference(), _pd.GetNumber()), [_pd.GetPosition().x / NM, _pd.GetPosition().y / NM])
P = lambda q: PADPOS[q[4:]] if isinstance(q, str) else q
near = lambda p, q, tol: abs(p.x / NM - q[0]) <= tol and abs(p.y / NM - q[1]) <= tol
ops = json.load(open(sys.argv[1]))
REM = []   # removals are collected and done last: pcbnew swig objects break after the first Remove in a process
def rem(it, lst):
    REM.append(it); lst.remove(it)
for o in ops:
    k = o["op"]
    if k == "track":
        net = nets[full[o["net"]]]; p = [P(q) for q in o["pts"]]
        for a, c in zip(p, p[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(V(a)); t.SetEnd(V(c)); t.SetWidth(mm(o["w"])); t.SetLayer(L[o["layer"]]); t.SetNet(net); b.Add(t); TRK.append(t)
    elif k == "via":
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(P(o["at"]))); v.SetWidth(pcbnew.F_Cu, mm(o["d"])) if False else v.SetWidth(mm(o["d"])); v.SetDrill(mm(o["drill"])); v.SetNet(nets[full[o["net"]]]); b.Add(v); TRK.append(v)
    elif k == "delseg":
        tol = o.get("tol", 0.02); hit = []
        for t in TRK:
            if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() != full[o["net"]] or b.GetLayerName(t.GetLayer()) != o["layer"]: continue
            if (near(t.GetStart(), o["a"], tol) and near(t.GetEnd(), o["b"], tol)) or (near(t.GetStart(), o["b"], tol) and near(t.GetEnd(), o["a"], tol)): hit.append(t)
        assert len(hit) == 1, (o, len(hit)); rem(hit[0], TRK)
    elif k == "delbox":
        x0, y0, x1, y1 = [mm(v) for v in o["box"]]; inb = lambda p: x0 <= p.x <= x1 and y0 <= p.y <= y1; n = 0
        for t in list(TRK):
            if o["net"] != "*" and t.GetNetname() != full[o["net"]]: continue
            if t.Type() == pcbnew.PCB_VIA_T:
                if o.get("vias") and inb(t.GetPosition()): rem(t, TRK); n += 1
                continue
            if b.GetLayerName(t.GetLayer()) in o.get("layers", [b.GetLayerName(t.GetLayer())]) and inb(t.GetStart()) and inb(t.GetEnd()): rem(t, TRK); n += 1
        print("delbox removed", n); assert n == o.get("expect", n), (o, n)
    elif k == "delvia":
        hit = [t for t in TRK if t.Type() == pcbnew.PCB_VIA_T and near(t.GetPosition(), o["at"], o.get("tol", 0.02))]
        assert len(hit) == 1, (o, len(hit)); rem(hit[0], TRK)
    elif k == "movevia":
        tol = o.get("tol", 0.02); hit = [t for t in TRK if t.Type() == pcbnew.PCB_VIA_T and near(t.GetPosition(), o["at"], tol)]
        assert len(hit) == 1, (o, len(hit)); v = hit[0]; old = v.GetPosition(); oldp = [old.x / NM, old.y / NM]; n = 0
        for t in TRK:
            if t.Type() == pcbnew.PCB_VIA_T or t.GetNetCode() != v.GetNetCode(): continue
            if near(t.GetStart(), oldp, 0.002): t.SetStart(V(o["to"])); n += 1
            if near(t.GetEnd(), oldp, 0.002): t.SetEnd(V(o["to"])); n += 1
        v.SetPosition(V(o["to"])); print("movevia", oldp, "->", o["to"], "track ends moved", n)
    elif k == "movept":
        tol = o.get("tol", 0.005); n = 0
        for t in TRK:
            if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() != full[o["net"]]: continue
            if o.get("layer") and b.GetLayerName(t.GetLayer()) != o["layer"]: continue
            if near(t.GetStart(), o["at"], tol): t.SetStart(V(o["to"])); n += 1
            if near(t.GetEnd(), o["at"], tol): t.SetEnd(V(o["to"])); n += 1
        print("movept", o["at"], "->", o["to"], "ends", n); assert n >= 1, o
    elif k == "fpmove":
        fp = FPS[o["ref"]]; lk = fp.IsLocked(); fp.SetLocked(False)
        if o.get("at"): fp.SetPosition(V(o["at"]))
        if o.get("rot") is not None: fp.SetOrientationDegrees(o["rot"])
        fp.SetLocked(lk)
    elif k == "u101_paste":
        fp = FPS["U101"]; ep = [p for p in fp.Pads() if p.GetNumber() == "37"][0]; c = ep.GetPosition(); n = 0
        for p in fp.Pads():
            if p.GetNumber() != "" or not p.GetLayerSet().Contains(pcbnew.F_Paste) or p.GetLayerSet().Contains(pcbnew.F_Cu): continue
            q = p.GetPosition(); dx, dy = q.x - c.x, q.y - c.y
            p.SetPosition(pcbnew.VECTOR2I(c.x - dy, c.y + dx)); s = p.GetSize(pcbnew.F_Paste); p.SetSize(pcbnew.F_Paste, pcbnew.VECTOR2I(s.y, s.x)); n += 1
        print("u101 paste windows rotated", n); assert n == 12
    elif k == "drill":
        fp = FPS[o["ref"]]; n = 0
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: p.SetDrillSize(pcbnew.VECTOR2I(mm(o["drill"]), mm(o["drill"]))); n += 1
        print("drill", o["ref"], n)
    elif k == "text":
        hit = [d for d in DRW if d.GetClass() == "PCB_TEXT" and d.GetText() == o["text"] and near(d.GetPosition(), o["near"], 0.05)]
        assert len(hit) == 1, (o, len(hit)); d = hit[0]
        if o.get("delete"): rem(d, DRW)
        else:
            if o.get("to"): d.SetPosition(V(o["to"]))
            if o.get("new"): d.SetText(o["new"])
            if o.get("rot") is not None: d.SetTextAngleDegrees(o["rot"])
    elif k == "addtext":
        d = pcbnew.PCB_TEXT(b); d.SetLayer(L[o.get("layer", "F.Silkscreen")]); d.SetText(o["text"]); d.SetPosition(V(o["at"]))
        h = mm(o.get("h", 1.0)); d.SetTextSize(pcbnew.VECTOR2I(h, h)); d.SetTextThickness(mm(o.get("t", 0.15)))
        if o.get("rot") is not None: d.SetTextAngleDegrees(o["rot"])
        b.Add(d); DRW.append(d)
    elif k == "zone":
        z = pcbnew.ZONE(b); z.SetLayer(L[o["layer"]]); z.SetNet(nets[full[o["net"]]]); z.SetZoneName(o["name"]); z.SetAssignedPriority(o["prio"])
        ol = z.Outline(); ol.NewOutline()
        for q in o["pts"]: ol.Append(mm(q[0]), mm(q[1]))
        z.SetLocalClearance(mm(o.get("clearance", 0.2))); z.SetMinThickness(mm(o.get("minw", 0.25)))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if o.get("solid", True) else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); ZN.append(z)
    else:
        raise SystemExit("bad op %s" % k)
for it in REM: b.Remove(it)
pcbnew.SaveBoard(B, b)
print("applied", len(ops))
