"""esc.py BOARD REF.PAD [--r 2.5] [--w 0.2] [--via d,drill] [--n 5] [--avoid x,y,...] [--json]
Find legal escape-via spots for a pad: pad centre -> straight stub on the pad's layer -> through via (kipython).
Via size by the project rules: inside any courtyard 0.4 / 0.2 for Default / Stage / GND (D-093a), else Default
0.45 / 0.2 (D-095a), GND / Stage 0.6 / 0.3, Power / PV 0.85 / 0.3. Other nets' POURS are soft (they refill round the
via; the gate judges splits). Checks: via copper vs every other-net pad / track / via on all 6 layers (clr + 0.03),
hole to hole 0.5 mm + 0.03, stub vs other-net items on its layer (clr + 0.03), stub not over another pad of the same
footprint, 0.55 mm from the outline, keep-out rule areas. Prints the best N spots (shortest stub first)."""
import sys, math, json, os, pcbnew
sys.path.insert(0, os.path.expanduser("~/dome-a-pcb/scripts"))
import route_astar as RA
NM = 1e6; mm = lambda v: int(round(v * NM))
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
b = pcbnew.LoadBoard(sys.argv[1]); ref, num = sys.argv[2].split(".")
for nm, ni in b.GetNetsByName().items():
    RA.CLASS[RA.short(str(nm))] = ni.GetNetClassName()
R = float(arg("--r", "2.5")); W = float(arg("--w", "0.2")); NBEST = int(arg("--n", "5"))
fp = b.FindFootprintByReference(ref)
pad = [p for p in fp.Pads() if p.GetNumber() == num][0]
NET = pad.GetNetname(); S = RA.short(NET); cls = pad.GetNetClassName().split(",")
PL = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
CU = [l for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu)]
power = ("PV" in cls or "Power" in cls) and S != "GND"
if "--via" in sys.argv:
    vin = tuple(map(float, arg("--via", "").split(",")))
else:
    vin = None
P0 = pad.GetPosition()
box = pcbnew.BOX2I(pcbnew.VECTOR2I(P0.x - mm(R + 2), P0.y - mm(R + 2)), pcbnew.VECTOR2L(mm(2 * R + 4), mm(2 * R + 4)))
items = []
for t in b.GetTracks():
    if t.GetBoundingBox().Intersects(box):
        items.append((t, "via" if t.Type() == pcbnew.PCB_VIA_T else "track", ""))
for p in b.GetPads():
    if p.GetBoundingBox().Intersects(box):
        items.append((p, "pad", p.GetParentFootprint().GetReference()))
keep = [z for z in b.Zones() if z.GetIsRuleArea() and (z.GetDoNotAllowVias() or z.GetDoNotAllowTracks()) and z.GetBoundingBox().Intersects(box)]
crt = []
for f in b.GetFootprints():
    if f.GetBoundingBox(False).Intersects(box):
        f.BuildCourtyardCaches(); c = f.GetCourtyard(pcbnew.F_CrtYd if not f.IsFlipped() else pcbnew.B_CrtYd)
        if c.OutlineCount(): crt.append(c)
outline = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outline, False)
edge = pcbnew.SHAPE_POLY_SET(outline); edge.Deflate(mm(0.55), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 16)
avoid = []
if "--avoid" in sys.argv:
    v = list(map(float, arg("--avoid", "").split(","))); avoid = [(v[i], v[i + 1]) for i in range(0, len(v), 2)]


def vsize(p):
    if vin: return vin
    if power: return (0.85, 0.3)
    circ = pcbnew.SHAPE_CIRCLE(p, mm(0.2))
    inc = any(c.Collide(p, mm(0.2)) for c in crt)
    if inc and ("Default" in cls or "Stage" in cls or S == "GND"): return (0.4, 0.2)
    if "Default" in cls: return (0.45, 0.2)
    return (0.6, 0.3)


import collections
WHY = collections.Counter()
RIP = "--rip" in sys.argv
AT = list(map(float, arg("--at", "").split(","))) if "--at" in sys.argv else None
res = []
st = 0.05
n = int(R / st)
for i in range(-n, n + 1):
    for j in range(-n, n + 1):
        p = pcbnew.VECTOR2I(P0.x + mm(i * st), P0.y + mm(j * st))
        if AT is not None:
            if (i, j) != (0, 0): continue
            p = pcbnew.VECTOR2I(mm(AT[0]), mm(AT[1]))
        d = (p - P0).EuclideanNorm() / NM
        if d > R or not edge.Contains(p): continue
        if any(math.hypot(p.x / NM - ax, p.y / NM - ay) < 1.0 for ax, ay in avoid): continue
        vd, vh = vsize(p)
        via = pcbnew.SHAPE_CIRCLE(p, mm(vd / 2))
        stub = pcbnew.SHAPE_SEGMENT(P0, p, mm(W)) if d > 1e-6 else None
        ok = True; why = ""; rip = []
        for it, kind, r in items:
            n2 = it.GetNetname()
            canrip = RIP and kind in ("track", "via") and it.GetNetClassName() == "Default" and n2 != NET
            if kind != "track" and (it.HasHole() if kind == "pad" else True):
                hd = it.GetDrill() if kind == "via" else max(it.GetDrillSize().x, it.GetDrillSize().y)
                if hd > 0 and (it.GetPosition() - p).EuclideanNorm() < hd / 2 + mm(vh / 2) + mm(0.53):
                    if canrip: rip.append(it); continue
                    ok = False; why = "h2h"; break
            if n2 == NET:
                if kind == "pad" and it.GetNumber() != num and r == ref and stub and it.GetEffectiveShape(PL).Collide(stub, 0):
                    ok = False; why = "own fp pad"; break
                continue
            c = RA.clr(NET, n2, r) + 0.03
            for L in CU:
                if not it.IsOnLayer(L): continue
                sh = it.GetEffectiveShape(L)
                if sh.Collide(via, mm(c)) or (L == PL and stub and sh.Collide(stub, mm(c))):
                    if canrip: rip.append(it); break
                    ok = False; why = "%s %s" % (RA.short(n2), b.GetLayerName(L))
                    if AT: print("HIT", why, kind, r, it.m_Uuid.AsString()[:8] if kind != "pad" else it.GetNumber())
                    break
            if not ok and not AT: break
        if not ok: WHY[why] += 1; continue
        if any(z.Outline().Contains(p) for z in keep): continue
        res.append((len(rip), d, round(p.x / NM, 3), round(p.y / NM, 3), vd, vh, sorted(set(it.m_Uuid.AsString()[:8] for it in rip)), sorted(set(RA.short(it.GetNetname()) for it in rip))))
res.sort()
out = [{"rips": r[0], "stub": round(r[1], 2), "at": [r[2], r[3]], "via": [r[4], r[5]], "rip_uuid": r[6], "rip_nets": r[7]} for r in res[:NBEST]]
print(json.dumps({"pad": sys.argv[2], "net": NET, "layer": b.GetLayerName(PL), "n": len(res), "best": out, "why": WHY.most_common(8)}))
