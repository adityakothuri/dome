"""D-095g: pour-only keep-outs (rule areas: no zone fills; tracks, vias, pads, footprints allowed) round controller ICs
and their local small parts, so the pour no longer wraps their pins (kipython).
Use: kipython scripts/d095g_keepout.py BOARD SPEC [SPEC ...] [--margin 0.6] [--layers F.Cu,B.Cu] [--write]
SPEC: "U304" = the IC + every R / C / D within 8 mm of it sharing a non-GND net with it (courtyard <= 12 mm2);
      "parts:R107,R108" = just those parts; "pads:Q308.4" = just those pads (pad + margin).
Area = union of the parts' F/B courtyards (pads if none) grown by the margin. Named D095G_<spec>."""
import sys, re, pcbnew
NM = 1e6; mm = lambda v: int(v * NM)
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
M = float(arg("--margin", "0.6")); LAY = arg("--layers", "F.Cu").split(",")
specs = [a for a in sys.argv[2:] if not a.startswith("--") and a not in (arg("--margin", "@"), arg("--layers", "@"))]
b = pcbnew.LoadBoard(sys.argv[1])
def cy(fp):
    s = pcbnew.SHAPE_POLY_SET(fp.GetCourtyard(pcbnew.F_CrtYd))
    if s.OutlineCount() == 0: s = pcbnew.SHAPE_POLY_SET(fp.GetCourtyard(pcbnew.B_CrtYd))
    if s.OutlineCount() == 0:
        for p in fp.Pads(): p.TransformShapeToPolygon(s, pcbnew.F_Cu, 0, 5000, pcbnew.ERROR_OUTSIDE)
    return s
fps = {f.GetReference(): f for f in b.GetFootprints()}
for spec in specs:
    poly = pcbnew.SHAPE_POLY_SET(); refs = []
    if spec.startswith("pads:"):
        for pr in spec[5:].split(","):
            r, n = pr.split(".")
            for p in fps[r].Pads():
                if p.GetNumber() == n: p.TransformShapeToPolygon(poly, pcbnew.F_Cu, 0, 5000, pcbnew.ERROR_OUTSIDE)
        refs = spec[5:].split(",")
    else:
        if spec.startswith("parts:"): refs = spec[6:].split(",")
        else:
            ic = fps[spec]; nets = {p.GetNetname() for p in ic.Pads() if p.GetNetname() and "GND" not in p.GetNetname()}
            refs = [spec] + [r for r, f in fps.items() if re.match(r"[RCD]\d", r) and (f.GetPosition() - ic.GetPosition()).EuclideanNorm() < mm(8)
                             and any(p.GetNetname() in nets for p in f.Pads()) and cy(f).Area() <= 12e12]
        for r in refs: poly.BooleanAdd(cy(fps[r]))
    poly.Inflate(mm(M), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000, True); poly.Simplify()
    for i in range(poly.OutlineCount()):
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET()
        for L in LAY: ls.AddLayer(b.GetLayerID(L))
        z.SetLayerSet(ls); z.SetZoneName("D095G_" + spec.replace(":", "_").replace(",", "_")[:40] + ("_%d" % i if i else ""))
        o = z.Outline(); o.NewOutline()
        ch = poly.Outline(i)
        for k in range(ch.PointCount()): p = ch.CPoint(k); o.Append(p.x, p.y)
        b.Add(z)
    print("keepout", spec, "parts", refs, "area %.1f mm2" % (poly.Area() / 1e12))
if "--write" in sys.argv: pcbnew.SaveBoard(sys.argv[1], b)
