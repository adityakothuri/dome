"""Find legal spots for new footprints near an anchor (kipython, read-only). Use:
  kipython scripts/find_spot.py ABS_BOARD REF:X:Y[:ROT,ROT] [REF:X:Y ...]
Tries positions on a 0.25 mm grid in rings out to 6 mm from the anchor, for each rotation given (default 0 90 180 270):
courtyard 0.1 mm clear of every other courtyard and 0.5 mm inside the board edge; every pad 0.3 mm clear of other
nets' tracks / vias / pads (zones refill round it). Prints the 5 nearest legal spots. Nothing is written."""
import math, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); NM = 1e6
SPECS = [a.split(":") for a in sys.argv[2:]]   # REF:X:Y[:ROT,ROT] ... placed one after another (each sees the last)
edge = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge, False); edge.Deflate(int(0.5 * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
for spec in SPECS:
  ref, ax, ay = spec[0], float(spec[1]), float(spec[2])
  rots = [float(r) for r in spec[3].split(",")] if len(spec) > 3 else [0, 90, 180, 270]
  f = b.FindFootprintByReference(ref)
  others = [o for o in b.GetFootprints() if o.GetReference() != ref and not o.GetReference() in [q[0] for q in SPECS[SPECS.index(spec):]]]
  cys = [(o, o.GetCourtyard(pcbnew.F_CrtYd)) for o in others]
  cop = [t for t in b.GetTracks()]
  res = []
  for r in rots:
      f.SetOrientationDegrees(r)
      for k in range(0, 25):
          rad = k * 0.25
          n = max(1, int(2 * math.pi * rad / 0.25))
          for i in range(n):
              x = ax + rad * math.cos(2 * math.pi * i / n); y = ay + rad * math.sin(2 * math.pi * i / n)
              f.SetPosition(pcbnew.VECTOR2I(int(x * NM), int(y * NM)))
              cy = f.GetCourtyard(pcbnew.F_CrtYd)
              if cy.OutlineCount() == 0:
                  continue
              bb = cy.BBox()
              ok = all(edge.Contains(pcbnew.VECTOR2I(px, py)) for px, py in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetLeft(), bb.GetBottom()), (bb.GetRight(), bb.GetBottom())))
              if ok:
                  for o, oc in cys:
                      if oc.OutlineCount() and oc.BBox().Intersects(bb) and oc.Collide(cy, int(0.1 * NM)):
                          ok = False; break
              if ok:
                  for p in f.Pads():
                      sh = p.GetEffectiveShape(pcbnew.F_Cu)
                      for t in cop:
                          if t.GetNetname() != p.GetNetname() and t.IsOnLayer(pcbnew.F_Cu) and t.GetEffectiveShape(pcbnew.F_Cu).Collide(sh, int(0.3 * NM)):
                              ok = False; break
                      if not ok: break
                      for o in others:
                          if abs(o.GetPosition().x - p.GetPosition().x) > 8 * NM or abs(o.GetPosition().y - p.GetPosition().y) > 8 * NM:
                              continue
                          for q in o.Pads():
                              if q.GetNetname() != p.GetNetname() and q.IsOnLayer(pcbnew.F_Cu) and q.GetEffectiveShape(pcbnew.F_Cu).Collide(sh, int(0.3 * NM)):
                                  ok = False; break
                          if not ok: break
                      if not ok: break
              if ok:
                  res.append((rad, round(x, 2), round(y, 2), r))
          if len(res) >= 5:
              break
  best = sorted(res)[0] if res else None
  print(ref, best)
  if best:
      f.SetOrientationDegrees(best[3]); f.SetPosition(pcbnew.VECTOR2I(int(best[1] * NM), int(best[2] * NM)))
