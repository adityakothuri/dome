"""Stitch every GND pour island on F.Cu / B.Cu to the In1.Cu GND plane with vias (kipython).
Use: kipython scripts/gnd_stitch.py BOARD [--pitch 3.0] [--write]
For each filled island of each GND zone on F.Cu / B.Cu: candidate spots on a 0.5 mm grid, kept only where the
0.85 / 0.3 via (D-031) sits wholly inside the island with 0.2 mm to its edge, is >= 0.3 mm from any pad (no via in
pad), >= 0.25 mm from other-net copper (tracks, vias, pads) and >= 0.35 mm from other-net FILLS on every other layer
except In1 (so no other pour is cut), hole-to-hole >= 0.5 mm, outside rule areas that forbid vias. Spots are taken
greedily, at least `pitch` apart, the island's first spot nearest its centroid. Islands with no legal spot are listed.
KiCad DRC (kicad-cli, zones refilled) judges the result."""
import sys, math, pcbnew
NM = 1e6
board = sys.argv[1]
pitch = float(sys.argv[sys.argv.index("--pitch") + 1]) if "--pitch" in sys.argv else 3.0
b = pcbnew.LoadBoard(board)
gnd = b.GetNetsByName()["GND"]
VR = 0.425
COPPER = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
other_fills = []
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    if z.GetNetname() != "GND":
        for l in z.GetLayerSet().Seq():
            if pcbnew.IsCopperLayer(l):
                other_fills.append(z.GetFilledPolysList(l))
rule_areas = [z for z in b.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
items = []   # (x, y, r, net, is_pad, has_hole)
for f in b.GetFootprints():
    for p in f.Pads():
        bb = p.GetBoundingBox(); c = bb.GetCenter()
        r = math.hypot(bb.GetWidth(), bb.GetHeight()) / 2 / NM
        items.append((c.x / NM, c.y / NM, r, p.GetNetname(), True, p.GetDrillSize().x > 0, p))
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        items.append((t.GetPosition().x / NM, t.GetPosition().y / NM, t.GetWidth(pcbnew.F_Cu) / NM / 2, t.GetNetname(), False, True, t))
added = []
def legal(x, y):
    pt = pcbnew.VECTOR2I(int(x * NM), int(y * NM))
    circ = pcbnew.SHAPE_CIRCLE(pt, int(VR * NM))
    for (ix, iy, r, net, is_pad, hole, obj) in items:
        dd = math.hypot(ix - x, iy - y)
        if dd > r + VR + 1.0:
            continue
        if is_pad:
            for l in COPPER:
                if obj.IsOnLayer(l) and obj.GetEffectiveShape(l).Collide(circ, int((0.3 if net == "GND" else 0.25) * NM)):
                    return False
        else:
            if dd < r + VR + (0.25 if net != "GND" else 0.1) or (hole and dd < 0.3 + 0.5):
                return False
    for (ax, ay) in added:
        if math.hypot(ax - x, ay - y) < max(pitch, 1.0):
            return False
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() == "GND":
            continue
        if t.GetEffectiveShape(t.GetLayer()).Collide(circ, int(0.25 * NM)):
            return False
    for poly in other_fills:
        if poly.Collide(circ, int(0.35 * NM)):
            return False
    for z in rule_areas:
        if z.Outline().Collide(circ, 0):
            return False
    return True
islands = stuck = 0
for z in list(b.Zones()):
    if z.GetIsRuleArea() or z.GetNetname() != "GND":
        continue
    for l in z.GetLayerSet().Seq():
        if l not in (pcbnew.F_Cu, pcbnew.B_Cu):
            continue
        fill = z.GetFilledPolysList(l)
        for i in range(fill.OutlineCount()):
            isl = pcbnew.SHAPE_POLY_SET(); isl.AddOutline(fill.Outline(i))
            for h in range(fill.HoleCount(i)):
                isl.AddHole(fill.Hole(i, h))
            inner = pcbnew.SHAPE_POLY_SET(isl); inner.Inflate(-int((VR + 0.2) * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
            if inner.OutlineCount() == 0:
                continue
            islands += 1
            bb = isl.BBox(); c = bb.GetCenter()
            pts = []
            x0, y0 = bb.GetX() / NM, bb.GetY() / NM
            for ix in range(int(bb.GetWidth() / NM / 0.5) + 1):
                for iy in range(int(bb.GetHeight() / NM / 0.5) + 1):
                    x, y = x0 + ix * 0.5, y0 + iy * 0.5
                    if inner.Contains(pcbnew.VECTOR2I(int(x * NM), int(y * NM))):
                        pts.append((math.hypot(x - c.x / NM, y - c.y / NM), x, y))
            pts.sort()
            n0 = len(added)
            for _, x, y in pts:
                if legal(x, y):
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(int(x * NM), int(y * NM)))
                    v.SetWidth(int(0.85 * NM)); v.SetDrill(int(0.3 * NM)); v.SetNet(gnd); b.Add(v)
                    added.append((x, y)); items.append((x, y, VR, "GND", False, True, v))
                    if len(added) - n0 >= 40:
                        break
            if len(added) == n0:
                stuck += 1
                print("no spot: zone %s layer %s island at (%.1f, %.1f)" % (z.GetZoneName(), b.GetLayerName(l), c.x / NM, c.y / NM))
print("GND islands", islands, "vias added", len(added), "islands without a spot", stuck)
if "--write" in sys.argv:
    b.Save(board)
