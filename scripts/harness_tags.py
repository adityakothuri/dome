"""D-089k harness tags on F.Silkscreen beside the eight harness headers (kipython). Use: kipython scripts/harness_tags.py ABS_BOARD [--write]
Text 1.0 mm / 0.15 mm, placed 0.9 mm outside the header courtyard on the first side (above, below, left, right) whose
text box lies inside the board (0.5 mm) and clear of other courtyards. Idempotent (old tag texts are replaced)."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); NM = 1e6
TAGS = {"J101": "A1 BLUE", "J301": "A1 BLUE", "J102": "A2 YELLOW", "J321": "A2 YELLOW",
        "J401": "DOCK R GREEN", "J402": "DOCK R GREEN", "J431": "DOCK L WHITE", "J432": "DOCK L WHITE"}
for d in list(b.GetDrawings()):
    if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() in TAGS.values():
        b.Remove(d)
edge = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(edge, False); edge.Deflate(int(0.5 * NM), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
cys = [(f.GetReference(), f.GetCourtyard(pcbnew.F_CrtYd)) for f in b.GetFootprints()]
for ref, txt in TAGS.items():
    f = b.FindFootprintByReference(ref); bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    cx, cy = bb.GetCenter().x, bb.GetCenter().y
    w = len(txt) * 0.9 * NM; h = 1.0 * NM
    cands = [(cx, bb.GetTop() - 0.9 * NM - h / 2), (cx, bb.GetBottom() + 0.9 * NM + h / 2),
             (bb.GetLeft() - 0.9 * NM - w / 2, cy), (bb.GetRight() + 0.9 * NM + w / 2, cy)]
    best = None
    for (x, y) in cands:
        box = pcbnew.BOX2I(pcbnew.VECTOR2I(int(x - w / 2), int(y - h / 2)), pcbnew.VECTOR2L(int(w), int(h)))
        corners = [(box.GetLeft(), box.GetTop()), (box.GetRight(), box.GetTop()), (box.GetLeft(), box.GetBottom()), (box.GetRight(), box.GetBottom())]
        if not all(edge.Contains(pcbnew.VECTOR2I(int(a), int(c))) for a, c in corners):
            continue
        hits = sum(1 for r, c in cys if r != ref and c.OutlineCount() and c.BBox().Intersects(box))
        if best is None or hits < best[0]:
            best = (hits, x, y)
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(int(1.0 * NM), int(1.0 * NM))); t.SetTextThickness(int(0.15 * NM))
    t.SetPosition(pcbnew.VECTOR2I(int(best[1]), int(best[2]))); b.Add(t)
    print(ref, txt, round(best[1] / NM, 2), round(best[2] / NM, 2), "courtyard hits", best[0])
if "--write" in sys.argv: b.Save(sys.argv[1])
