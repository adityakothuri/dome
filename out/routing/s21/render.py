"""render.py BOARD x0 y0 size OUT.png [--layers F.Cu,In2.Cu,In3.Cu,B.Cu] [--hl NET,NET] [--nofill]
Square crop render with net labels (kipython -> SVG -> qlmanage PNG). Fills drawn faint, tracks / pads solid,
highlighted nets in white/yellow, grid every 1 mm with labels."""
import sys, os, subprocess, tempfile, math, pcbnew
NM = 1e6
b = pcbnew.LoadBoard(sys.argv[1]); x0, y0, sz = map(float, sys.argv[2:5]); out = sys.argv[5]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
LAYS = arg("--layers", "F.Cu,In2.Cu,In3.Cu,B.Cu").split(",")
HL = set(arg("--hl", "").split(",")) - {""}
if "--nofill" not in sys.argv:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
COL = {"F.Cu": "#d03030", "In1.Cu": "#3a3", "In2.Cu": "#d08020", "In3.Cu": "#20b0b0", "In4.Cu": "#393", "B.Cu": "#4060d0"}
S = 1000.0 / sz  # px per mm
X = lambda v: (v / NM - x0) * S; Y = lambda v: (v / NM - y0) * S
sh = lambda n: n.split("/")[-1]
box = pcbnew.BOX2I(pcbnew.VECTOR2I(int(x0 * NM), int(y0 * NM)), pcbnew.VECTOR2L(int(sz * NM), int(sz * NM)))
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" viewBox="0 0 1000 1000" style="background:#111">',
     '<rect width="1000" height="1000" fill="#111"/>']
for i in range(int(sz) + 2):
    gx = (math.floor(x0) + i - x0) * S; gy = (math.floor(y0) + i - y0) * S
    o.append('<line x1="%.1f" y1="0" x2="%.1f" y2="1000" stroke="#333" stroke-width="0.5"/>' % (gx, gx))
    o.append('<line x1="0" y1="%.1f" x2="1000" y2="%.1f" stroke="#333" stroke-width="0.5"/>' % (gy, gy))
    o.append('<text x="%.1f" y="10" fill="#777" font-size="9">%d</text>' % (gx + 1, math.floor(x0) + i))
    o.append('<text x="1" y="%.1f" fill="#777" font-size="9">%d</text>' % (gy - 1, math.floor(y0) + i))


def poly(ps, fill, op, stroke="none"):
    for k in range(ps.OutlineCount()):
        ol = ps.Outline(k)
        d = "M" + " L".join("%.1f %.1f" % (X(ol.CPoint(i).x), Y(ol.CPoint(i).y)) for i in range(ol.PointCount())) + " Z"
        for h in range(ps.HoleCount(k)):
            hl = ps.Hole(k, h)
            d += " M" + " L".join("%.1f %.1f" % (X(hl.CPoint(i).x), Y(hl.CPoint(i).y)) for i in range(hl.PointCount())) + " Z"
        o.append('<path d="%s" fill="%s" fill-opacity="%.2f" fill-rule="evenodd" stroke="%s" stroke-width="0.6"/>' % (d, fill, op, stroke))


labels = []
for ln in LAYS:
    L = b.GetLayerID(ln); c = COL.get(ln, "#888")
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.IsOnLayer(L) or not z.GetBoundingBox().Intersects(box): continue
        f = z.GetFilledPolysList(L)
        if f.OutlineCount():
            hl = sh(z.GetNetname()) in HL
            poly(f, "#ffff60" if hl else c, 0.35 if hl else 0.22, c)
            bb = z.GetBoundingBox()
            labels.append(((bb.GetLeft() + bb.GetRight()) / 2, (bb.GetTop() + bb.GetBottom()) / 2, sh(z.GetNetname()) + "(" + ln[:2] + " pour)", "#999"))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() != L or not t.GetBoundingBox().Intersects(box): continue
        hl = sh(t.GetNetname()) in HL
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-opacity="0.85" stroke-width="%.1f" stroke-linecap="round"/>' % (
            X(t.GetStart().x), Y(t.GetStart().y), X(t.GetEnd().x), Y(t.GetEnd().y), "#ffffff" if hl else c, t.GetWidth() / NM * S))
        if (t.GetLength() / NM) * S > 60:
            labels.append(((t.GetStart().x + t.GetEnd().x) / 2, (t.GetStart().y + t.GetEnd().y) / 2, sh(t.GetNetname()) + "/" + ln[:3], "#ddd"))
for p in b.GetPads():
    if not p.GetBoundingBox().Intersects(box): continue
    if not any(p.IsOnLayer(b.GetLayerID(ln)) for ln in LAYS) and not p.HasHole(): continue
    ln = "F.Cu" if p.IsOnLayer(pcbnew.F_Cu) else "B.Cu"
    ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, b.GetLayerID(ln), 0, 5000, pcbnew.ERROR_INSIDE)
    hl = sh(p.GetNetname()) in HL
    poly(ps, "#ffff60" if hl else ("#e05050" if ln == "F.Cu" else "#6080f0"), 0.9, "#fff")
    labels.append((p.GetPosition().x, p.GetPosition().y, "%s.%s %s" % (p.GetParentFootprint().GetReference(), p.GetNumber(), sh(p.GetNetname())[:14]), "#000"))
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T or not t.GetBoundingBox().Intersects(box): continue
    hl = sh(t.GetNetname()) in HL
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#000" stroke-width="0.5"/>' % (X(t.GetPosition().x), Y(t.GetPosition().y), t.GetWidth() / 2 / NM * S, "#ffff60" if hl else "#c0c0c0"))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#111"/>' % (X(t.GetPosition().x), Y(t.GetPosition().y), t.GetDrill() / 2 / NM * S))
    labels.append((t.GetPosition().x, t.GetPosition().y + 0.35 * NM, sh(t.GetNetname())[:12], "#ff0"))
fs = max(7, min(12, int(S * 0.28)))
for x, y, s, c in labels:
    if 0 <= X(x) <= 1000 and 0 <= Y(y) <= 1000:
        o.append('<text x="%.1f" y="%.1f" fill="%s" font-size="%d" font-family="Helvetica" text-anchor="middle" stroke="#fff" stroke-width="0.0">%s</text>' % (X(x), Y(y), "#111" if c == "#000" else c, fs, s.replace("<", "").replace("&", "+")))
o.append("</svg>")
d = tempfile.mkdtemp(); open(d + "/r.svg", "w").write("\n".join(o))
subprocess.run(["qlmanage", "-t", "-s", "1000", "-o", d, d + "/r.svg"], capture_output=True)
os.replace(d + "/r.svg.png", out); print(out)
