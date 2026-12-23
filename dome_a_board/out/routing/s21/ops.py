"""ops.py OPS.json  -- apply edit ops to the PROJECT board in place (kipython; load + save in the project folder,
so the .kicad_pro trap does not apply; the caller still cmp's the .kicad_pro).
ops: {"op":"track","net":N,"layer":"F.Cu","w":0.2,"pts":[[x,y],...]}
     {"op":"via","net":N,"at":[x,y],"d":0.45,"drill":0.2}
     {"op":"del","uuid":"prefix"}                     (track / via by uuid prefix as near.py prints)
     {"op":"delbox","net":N|"*","box":[x0,y0,x1,y1],"layers":["In2.Cu"],"vias":true}  tracks wholly inside box
     {"op":"move","ref":R,"at":[x,y],"rot":deg?,"flip":false}
Net names may be short (resolved against the board's full names)."""
import sys, json, os, pcbnew
NM = 1e6; mm = lambda v: int(round(v * NM))
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B)
nets = b.GetNetsByName()
full = {}
for n in nets.keys():
    s = str(n); full.setdefault(s.split("/")[-1], s); full[s] = s
L = {b.GetLayerName(i): i for i in range(pcbnew.PCB_LAYER_ID_COUNT)}
ops = json.load(open(sys.argv[1]))
TRK = [(t.m_Uuid.AsString(), t) for t in b.GetTracks()]


PADPOS = {}
for _fp in b.GetFootprints():
    for _pd in _fp.Pads():
        PADPOS.setdefault("%s.%s" % (_fp.GetReference(), _pd.GetNumber()), [_pd.GetPosition().x / NM, _pd.GetPosition().y / NM])


def padxy(q):
    return PADPOS[q[4:]]
for o in ops:
    k = o["op"]
    if k == "track":
        net = nets[full[o["net"]]]; p = [padxy(q) if isinstance(q, str) else q for q in o["pts"]]
        for a, c in zip(p, p[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(c[0]), mm(c[1])))
            t.SetWidth(mm(o["w"])); t.SetLayer(L[o["layer"]]); t.SetNet(net); b.Add(t)
    elif k == "via":
        v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(o["at"][0]), mm(o["at"][1])))
        v.SetWidth(mm(o["d"])); v.SetDrill(mm(o["drill"])); v.SetNet(nets[full[o["net"]]]); b.Add(v)
    elif k == "del":
        hit = [e for e in TRK if e[0].startswith(o["uuid"])]
        assert len(hit) == 1, (o, len(hit))
        b.Remove(hit[0][1]); TRK.remove(hit[0])
    elif k == "delbox":
        x0, y0, x1, y1 = [mm(v) for v in o["box"]]
        inb = lambda p: x0 <= p.x <= x1 and y0 <= p.y <= y1
        n = 0
        for t in list(b.GetTracks()):
            if o["net"] != "*" and t.GetNetname() != full[o["net"]]: continue
            if t.Type() == pcbnew.PCB_VIA_T:
                if o.get("vias") and inb(t.GetPosition()): b.Remove(t); n += 1
                continue
            if b.GetLayerName(t.GetLayer()) in o.get("layers", [b.GetLayerName(t.GetLayer())]) and inb(t.GetStart()) and inb(t.GetEnd()):
                b.Remove(t); n += 1
        print("delbox removed", n)
    elif k == "move":
        fp = b.FindFootprintByReference(o["ref"])
        if "flip" in o and o["flip"] != fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetPosition(pcbnew.VECTOR2I(mm(o["at"][0]), mm(o["at"][1])))
        if "rot" in o: fp.SetOrientationDegrees(o["rot"])
    else:
        raise SystemExit("bad op %s" % k)
pcbnew.SaveBoard(B, b)
print("applied", len(ops))
