"""Move reference designators off pads, other silk and the board edge (kipython). Placement untouched.
Use: kipython scripts/silk_refs.py BOARD DRC.json [--write]
Only the references KiCad's DRC names in a silk_* violation are touched. For each: try spots on a 0.25 mm spiral
around the part (up to 4.5 mm out; 7 mm for parts that keep a visible reference), text at 0 and 90 degrees, at the present size, then at the JLC minimum
(0.8 mm height / 0.15 mm stroke, the project's silkscreen text rule). First spot clear of every exposed pad
(+0.2 mm), every silk line / text (+0.15 mm) and 0.6 mm inside the board edge wins (closest to the part first).
If none: the reference is hidden ONLY for plain resistors / capacitors / jumpers (R, C, JP); connectors, test
points, LEDs, diodes, fuses, ICs, transistors and inductors keep a visible reference (left where it was, listed)."""
import sys, json, re, math
import pcbnew
NM = 1e6
board, drcf = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(board)
d = json.load(open(drcf))
bad = set()
for v in d["violations"]:
    if v["type"].startswith("silk"):
        for it in v["items"]:
            m = re.match(r"Reference field of (\S+)", it["description"])
            if m:
                bad.add(m.group(1))
print("references in silk violations:", len(bad))
fps = {f.GetReference(): f for f in b.GetFootprints()}
edge = b.GetBoardEdgesBoundingBox()
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline, False)

def box(bb, m=0.0):
    return (bb.GetX() / NM - m, bb.GetY() / NM - m, (bb.GetX() + bb.GetWidth()) / NM + m, (bb.GetY() + bb.GetHeight()) / NM + m)

pads, silk, texts = [], [], {}
for f in b.GetFootprints():
    front = f.GetLayer() == pcbnew.F_Cu
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.F_Mask if front else pcbnew.B_Mask) or p.IsOnLayer(pcbnew.F_Cu if front else pcbnew.B_Cu):
            pads.append((box(p.GetBoundingBox(), 0.2), f.GetReference()))
    for g in f.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and g.Type() != pcbnew.PCB_FIELD_T and g.Type() != pcbnew.PCB_TEXT_T:
            if g.Type() == pcbnew.PCB_SHAPE_T and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                s, e = g.GetStart(), g.GetEnd(); w = g.GetWidth() / NM / 2 + 0.15
                n = max(1, int(math.hypot(e.x - s.x, e.y - s.y) / NM / 0.3))
                for k in range(n + 1):   # segment as a chain of small boxes (diagonals stay tight)
                    x = (s.x + (e.x - s.x) * k / n) / NM; y = (s.y + (e.y - s.y) * k / n) / NM
                    silk.append(((x - w, y - w, x + w, y + w), f.GetReference()))
            else:
                silk.append((box(g.GetBoundingBox(), 0.15), f.GetReference()))
    r = f.Reference()
    if r.IsVisible() and f.GetReference() not in bad:
        texts[f.GetReference()] = box(r.GetBoundingBox(), 0.15)
for dr in b.GetDrawings():
    if dr.GetLayer() == pcbnew.F_SilkS:
        silk.append((box(dr.GetBoundingBox(), 0.15), ""))

def hits(rect, lst, me=None):
    x0, y0, x1, y1 = rect
    for (a, c, e, g), ref in lst:
        if a < x1 and e > x0 and c < y1 and g > y0:
            return True
    return False

def inside(rect):
    """all four corners pushed 0.5 mm outward still inside the outline (silk to edge clearance)"""
    x0, y0, x1, y1 = rect
    for x, y in ((x0 - 0.5, y0 - 0.5), (x1 + 0.5, y0 - 0.5), (x0 - 0.5, y1 + 0.5), (x1 + 0.5, y1 + 0.5)):
        if not outline.Contains(pcbnew.VECTOR2I(int(x * NM), int(y * NM))):
            return False
    return True

spiral = sorted({(i * 0.25, j * 0.25) for i in range(-18, 19) for j in range(-18, 19)}, key=lambda p: math.hypot(*p))
# parts that must keep a visible reference get a wider search (up to 7 mm) before giving up
spiral_wide = sorted({(i * 0.25, j * 0.25) for i in range(-28, 29) for j in range(-28, 29)}, key=lambda p: math.hypot(*p))
KEEP_VISIBLE = re.compile(r"^(J|TP|D|LED|F|U|Q|L|SW|BT|Y|K|H|FID)\d")
moved, shrunk, hidden, stuck = [], [], [], []
for ref in sorted(bad):
    f = fps.get(ref)
    if not f:
        continue
    r = f.Reference()
    cx, cy = f.GetPosition().x / NM, f.GetPosition().y / NM
    h0, w0, t0 = r.GetTextHeight(), r.GetTextWidth(), r.GetTextThickness()
    a0, p0 = r.GetTextAngle(), r.GetPosition()
    done = False
    keep = bool(KEEP_VISIBLE.match(ref))
    for scale in (1.0, None, "wide"):
        if scale == "wide" and not keep:
            continue
        if scale is None or scale == "wide":
            if h0 <= 0.8 * NM + 1:
                continue
            r.SetTextHeight(int(0.8 * NM)); r.SetTextWidth(int(0.8 * NM)); r.SetTextThickness(int(0.15 * NM))
        for ang in (0, 90):
            r.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
            r.SetPosition(pcbnew.VECTOR2I(int(cx * NM), int(cy * NM)))
            bx = box(r.GetBoundingBox())
            hw, hh = (bx[2] - bx[0]) / 2 + 0.15, (bx[3] - bx[1]) / 2 + 0.15
            ox, oy = (bx[0] + bx[2]) / 2 - cx, (bx[1] + bx[3]) / 2 - cy
            for dx, dy in (spiral_wide if scale == "wide" else spiral):
                x, y = cx + dx + ox, cy + dy + oy
                rect = (x - hw, y - hh, x + hw, y + hh)
                if hits(rect, pads) or hits(rect, silk) or hits(rect, [(v, k) for k, v in texts.items()]):
                    continue
                if not inside(rect):
                    continue
                r.SetPosition(pcbnew.VECTOR2I(int((cx + dx) * NM), int((cy + dy) * NM)))
                texts[ref] = rect
                (moved if scale == 1.0 else shrunk).append(ref)
                done = True
                break
            if done:
                break
        if done:
            break
    if not done:
        r.SetTextHeight(h0); r.SetTextWidth(w0); r.SetTextThickness(t0); r.SetTextAngle(a0); r.SetPosition(p0)
        if not KEEP_VISIBLE.match(ref) and re.match(r"^(R|C|JP)\d", ref):
            r.SetVisible(False); hidden.append(ref)
        else:
            stuck.append(ref)
print("moved", len(moved), "moved at 0.8 mm", len(shrunk), "hidden", len(hidden), hidden)
print("no spot, left visible:", stuck)
if "--write" in sys.argv:
    b.Save(board)
