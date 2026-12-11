"""D-096 feasibility: how far can each channel group shift as a rigid body (kipython)?
Use: kipython scripts/d096_shift_room.py BOARD. Group = IC + every part within 8 mm sharing a non-GND net with it
(FETs, R, C, D). For shifts of 0.5..5 mm in 8 directions: legal if no group courtyard comes within 0.25 mm of a
non-group courtyard and all stay 0.5 mm inside the board outline. Prints the legal shifts per group."""
import sys, re, math, pcbnew
NM = 1e6; mm = lambda v: int(v * NM)
b = pcbnew.LoadBoard(sys.argv[1]); fps = {f.GetReference(): f for f in b.GetFootprints()}
outline = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outline, False); inner = pcbnew.SHAPE_POLY_SET(outline)
inner.Deflate(mm(0.5), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, 5000)
def cy(f):
    s = pcbnew.SHAPE_POLY_SET(f.GetCourtyard(pcbnew.F_CrtYd))
    if s.OutlineCount() == 0: s = pcbnew.SHAPE_POLY_SET(f.GetCourtyard(pcbnew.B_CrtYd))
    return s
CY = {r: cy(f) for r, f in fps.items()}
for ic in "U101 U304 U324 U407 U437 U105 U1001".split():
    f = fps[ic]; nets = {p.GetNetname() for p in f.Pads() if p.GetNetname() and "GND" not in p.GetNetname()}
    grp = [ic] + [r for r, g in fps.items() if r != ic and re.match(r"[RCDQL]\d", r) and (g.GetPosition() - f.GetPosition()).EuclideanNorm() < mm(8) and any(p.GetNetname() in nets for p in g.Pads())]
    gpoly = pcbnew.SHAPE_POLY_SET()
    for r in grp: gpoly.BooleanAdd(CY[r])
    others = pcbnew.SHAPE_POLY_SET()
    bb = gpoly.BBox(); bb.Inflate(mm(6))
    for r, s in CY.items():
        if r not in grp and s.OutlineCount() and s.BBox().Intersects(bb): others.BooleanAdd(s)
    others.Inflate(mm(0.25), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, 5000)
    ok = []
    for d in (0.5, 1, 1.5, 2, 3, 4, 5):
        for a in range(0, 360, 45):
            dx, dy = d * math.cos(math.radians(a)), d * math.sin(math.radians(a))
            m = pcbnew.SHAPE_POLY_SET(gpoly); m.Move(pcbnew.VECTOR2I(mm(dx), mm(dy)))
            t = pcbnew.SHAPE_POLY_SET(m); t.BooleanIntersection(others)
            o = pcbnew.SHAPE_POLY_SET(m); o.BooleanSubtract(inner)
            if t.Area() < 1e9 and o.Area() < 1e9: ok.append((d, a))
    print(ic, "group", len(grp), grp[:12], "legal shifts", ok[:12])
