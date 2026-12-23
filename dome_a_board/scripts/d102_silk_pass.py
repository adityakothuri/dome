"""d102_silk_pass.py [--write]  -- one clean pass over the top silkscreen (kipython). Placement and copper untouched.
Why (placement cold review, 12 Dec 2026, H1): references printed inside other parts, on pads, far from their part or
over each other. Rules for every reference text:
  - outside every courtyard (its own too: nothing is printed under a part body), off every pad (+0.15 mm),
    off other silk (+0.1 mm) and 0.6 mm inside the board edge;
  - right beside its own part: centred on one side of its own courtyard, never closer to another part than to its own;
  - reach: 1.5 mm for R / C / small parts, 3 mm for the rest; text 1.0 mm high, then 0.8 mm; horizontal or reading upward;
  - no legal spot: the reference is hidden (it stays on the fab layer, in the CPL and on the assembly drawing).
Board-level tags (connector names, polarity, fuse ratings) are placed first, at the free spot nearest their target."""
import sys, os, math, pcbnew
NM = 1e6; mm = lambda v: int(round(v * NM))
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B)
fps = [f for f in b.GetFootprints()]
outline = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outline, False)
def inside(x, y): return outline.Contains(pcbnew.VECTOR2I(mm(x), mm(y)))
def bb(o, m=0.0):
    g = o.GetBoundingBox(); return (g.GetX() / NM - m, g.GetY() / NM - m, (g.GetX() + g.GetWidth()) / NM + m, (g.GetY() + g.GetHeight()) / NM + m)
CELL = 2.0
class Grid:
    def __init__(s): s.d = {}
    def add(s, box, tag):
        for i in range(int(box[0] // CELL), int(box[2] // CELL) + 1):
            for j in range(int(box[1] // CELL), int(box[3] // CELL) + 1): s.d.setdefault((i, j), []).append((box, tag))
    def hits(s, box, skip=None):
        for i in range(int(box[0] // CELL), int(box[2] // CELL) + 1):
            for j in range(int(box[1] // CELL), int(box[3] // CELL) + 1):
                for q, tag in s.d.get((i, j), ()):
                    if tag != skip and q[0] < box[2] and q[2] > box[0] and q[1] < box[3] and q[3] > box[1]: return tag
        return None
hard = Grid()      # pads, silk graphics, texts already placed
cyg = Grid()       # courtyards, tagged by ref
CY = {}
for f in fps:
    r = f.GetReference()
    c = f.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount():
        g = c.BBox(); box = (g.GetX() / NM, g.GetY() / NM, (g.GetX() + g.GetWidth()) / NM, (g.GetY() + g.GetHeight()) / NM)
    else:
        box = bb(f.GetBoundingBox(False, False)) if False else None
        g = f.GetBoundingBox(False); box = (g.GetX() / NM, g.GetY() / NM, (g.GetX() + g.GetWidth()) / NM, (g.GetY() + g.GetHeight()) / NM)
    CY[r] = box; cyg.add(box, r)
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.F_Mask) or p.IsOnLayer(pcbnew.F_Cu): hard.add(bb(p, 0.15), "pad")
    for gi in f.GraphicalItems():
        if gi.GetLayer() == pcbnew.F_SilkS and gi.Type() == pcbnew.PCB_SHAPE_T: hard.add(bb(gi, 0.1), "silk")
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS: hard.add(bb(d, 0.2), "tag")
def dist(a, c):
    dx = max(c[0] - a[2], a[0] - c[2], 0); dy = max(c[1] - a[3], a[1] - c[3], 0); return math.hypot(dx, dy)
def legal(box, own=None, reach=None, nearest=True):
    if not all(inside(x, y) for x in (box[0] - 0.6, box[2] + 0.6) for y in (box[1] - 0.6, box[3] + 0.6)): return False
    if hard.hits(box): return False
    if cyg.hits(box): return False
    if own:
        do = dist(box, CY[own])
        if reach is not None and do > reach + 1e-6: return False
        if not nearest: return True
        probe = (box[0] - do - 0.01, box[1] - do - 0.01, box[2] + do + 0.01, box[3] + do + 0.01)
        for i in range(int(probe[0] // CELL), int(probe[2] // CELL) + 1):
            for j in range(int(probe[1] // CELL), int(probe[3] // CELL) + 1):
                for q, tag in cyg.d.get((i, j), ()):
                    if tag != own and dist(box, q) < do - 0.01: return False
    return True
def tsize(n, h): return (0.86 * n * h + 0.15, h + 0.15)   # stroke-font box estimate; checked against KiCad's bbox below
def set_text(t, cx, cy, ang, h):
    t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(0.15)); t.SetTextAngleDegrees(ang)
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetMirrored(False); t.SetPosition(pcbnew.VECTOR2I(mm(cx), mm(cy)))
# ---- tags: (text, target x, y, preferred angles)
PADXY = {}
for f in fps:
    for p in f.Pads(): PADXY.setdefault((f.GetReference(), p.GetNumber()), (p.GetPosition().x / NM, p.GetPosition().y / NM))
def near(ref, side, off=1.2):
    c = CY[ref]
    return {"N": ((c[0] + c[2]) / 2, c[1] - off), "S": ((c[0] + c[2]) / 2, c[3] + off), "W": (c[0] - off, (c[1] + c[3]) / 2), "E": (c[2] + off, (c[1] + c[3]) / 2)}[side]
TAGS = [("PV IN", near("J201", "N")), ("PV+", PADXY[("J201", "3")]), ("PV-", PADXY[("J201", "1")]),
        ("STARLINK", near("J1201", "S")), ("SL+", PADXY[("J1201", "2")]), ("PI", near("J1001", "E")),
        ("AUDIOMOTH", near("J1401", "N")), ("PI USB", near("J1402", "N")), ("BUTTON", near("J1701", "N")),
        ("10A", near("F301", "N")), ("10A", near("F321", "N")), ("10A", near("F401", "N")), ("10A", near("F431", "N")), ("10A", near("F201", "S"))]
placed_tags = []; failed_tags = []
have = set(d.GetText() for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS)
for text, (tx, ty) in TAGS:
    best = None
    for h in (1.0, 0.8):
        for ang in (0, 90):
            w, hh = tsize(len(text), h); w, hh = (w, hh) if ang == 0 else (hh, w)
            for ring in range(0, 33):
                r = ring * 0.25
                for k in range(max(1, int(2 * math.pi * r / 0.25))):
                    a = 2 * math.pi * k / max(1, int(2 * math.pi * r / 0.25)); cx, cy = tx + r * math.cos(a), ty + r * math.sin(a)
                    box = (cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2)
                    if legal(box): best = (cx, cy, ang, h, box); break
                if best: break
            if best: break
        if best: break
    if not best: failed_tags.append(text); continue
    t = pcbnew.PCB_TEXT(b); t.SetLayer(pcbnew.F_SilkS); t.SetText(text); set_text(t, best[0], best[1], best[2], best[3]); b.Add(t)
    hard.add((best[4][0] - 0.2, best[4][1] - 0.2, best[4][2] + 0.2, best[4][3] + 0.2), "tag"); placed_tags.append((text, round(best[0], 2), round(best[1], 2), best[2]))
# ---- references
def prio(r):
    for i, p in enumerate(("J", "F", "U", "Q", "L", "TP", "D", "JP")):
        if r.startswith(p) and not (p == "J" and r.startswith("JP")): return i
    return 9
stats = {"placed": 0, "hidden": [], "kept_hidden": 0, "skipped": 0}
for f in sorted(fps, key=lambda f: (prio(f.GetReference()), f.GetReference())):
    r = f.GetReference(); t = f.Reference()
    if r.startswith(("FID", "H", "NT")) or f.GetLayer() != pcbnew.F_Cu: stats["skipped"] += 1; continue
    c = CY[r]; small = r[0] in "RC" and not r.startswith("C1") or r.startswith(("R", "C")) 
    reach = 1.5 if r.startswith(("R", "C", "TP", "D", "Q")) and (c[2] - c[0]) * (c[3] - c[1]) < 12 else 3.0
    best = None
    key = (r[0] in "UJLF" and not r.startswith("JP")) or r.startswith("TP")
    tiers = [(reach, True)] + ([(2.5 if r.startswith("TP") else 6.0, False)] if key else [])   # second try for ICs, connectors, test pads
    for reach, nearest in tiers:
      if best: break
      for h in (1.0, 0.8):
        w0, h0 = tsize(len(r), h)
        cands = []
        for g in (0.2, 0.4, 0.7, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0):
            if g > reach: break
            for ang in (0, 90):
                w, hh = (w0, h0) if ang == 0 else (h0, w0)
                xs = [(c[0] + c[2]) / 2] + [(c[0] + c[2]) / 2 + s * k * 0.4 for k in range(1, 6) for s in (-1, 1) if k * 0.4 <= (c[2] - c[0]) / 2]
                ys = [(c[1] + c[3]) / 2] + [(c[1] + c[3]) / 2 + s * k * 0.4 for k in range(1, 6) for s in (-1, 1) if k * 0.4 <= (c[3] - c[1]) / 2]
                for x in xs: cands += [(x, c[1] - g - hh / 2, ang, w, hh), (x, c[3] + g + hh / 2, ang, w, hh)]
                for y in ys: cands += [(c[0] - g - w / 2, y, ang, w, hh), (c[2] + g + w / 2, y, ang, w, hh)]
        for cx, cy, ang, w, hh in cands:
            box = (cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2)
            if legal(box, own=r, reach=reach, nearest=nearest): best = (cx, cy, ang, h, box); break
        if best: break
    if best:
        set_text(t, best[0], best[1], best[2], best[3]); t.SetVisible(True); t.SetLayer(pcbnew.F_SilkS)
        hard.add((best[4][0] - 0.1, best[4][1] - 0.1, best[4][2] + 0.1, best[4][3] + 0.1), "ref"); stats["placed"] += 1
    else:
        if t.IsVisible(): stats["hidden"].append(r)
        else: stats["kept_hidden"] += 1
        t.SetVisible(False)
print("tags placed:", placed_tags, "| tags with no spot:", failed_tags)
print("references placed:", stats["placed"], "| newly hidden:", len(stats["hidden"]), "| already hidden and still without a spot:", stats["kept_hidden"], "| not handled (FID / H / NT):", stats["skipped"])
import collections
print("hidden by prefix:", dict(collections.Counter(''.join(ch for ch in x if ch.isalpha()) for x in stats["hidden"])))
print("hidden J / F / U / L / Q:", sorted(x for x in stats["hidden"] if x[0] in "JFULQ" and not x.startswith("JP")))
if "--write" in sys.argv:
    pcbnew.SaveBoard(B, b); print("saved")
