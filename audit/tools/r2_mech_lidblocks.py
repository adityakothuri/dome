"""R2 mech/doc review, lead 5: lid thermal-block rectangles (User.2) on the saved board.
Lists every User.2 / User.* graphic with its bbox, the board outline bbox, and for each User.2
shape: footprints whose courtyard/bbox overlaps it (with height if a 3D model offset is not used:
we print the footprint 'height' field if present), pads inside it and their nets/layers,
and F.Mask openings (pads with F.Mask) inside it. Read-only, kipython."""
import pcbnew
B = pcbnew.LoadBoard("/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
mm = pcbnew.ToMM
ec = B.GetBoardEdgesBoundingBox()
print(f"board outline bbox: x {mm(ec.GetLeft()):.2f}..{mm(ec.GetRight()):.2f}  y {mm(ec.GetTop()):.2f}..{mm(ec.GetBottom()):.2f}  size {mm(ec.GetWidth()):.2f} x {mm(ec.GetHeight()):.2f}")
users = {}
for d in B.GetDrawings():
    ln = d.GetLayerName()
    if ln.startswith("User") or ln in ("Cmts.User","Dwgs.User","Eco1.User","Eco2.User"):
        users.setdefault(ln, []).append(d)
for ln, items in users.items():
    print(f"layer {ln}: {len(items)} drawings")
shapes = [d for d in users.get("User.2", [])]
def ov(a, b): return a.Intersects(b)
for i, s in enumerate(shapes):
    bb = s.GetBoundingBox()
    print(f"\nUser.2 #{i} {s.GetClass()} bbox x {mm(bb.GetLeft()):.2f}..{mm(bb.GetRight()):.2f} y {mm(bb.GetTop()):.2f}..{mm(bb.GetBottom()):.2f} ({mm(bb.GetWidth()):.2f} x {mm(bb.GetHeight()):.2f})")
    hits = []
    for fp in B.GetFootprints():
        if fp.GetLayerName() != "F.Cu": continue
        fb = fp.GetBoundingBox(False)  # without text
        if ov(bb, fb):
            inside_pads = [p for p in fp.Pads() if bb.Contains(p.GetPosition())]
            hits.append((fp.GetReference(), fp.GetValue()[:40], len(inside_pads), len(list(fp.Pads()))))
    print("   footprints overlapping:", hits)
    # bare copper: pads with front mask opening fully inside
    exp = []
    for fp in B.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(pcbnew.F_Mask) and bb.Contains(p.GetPosition()):
                exp.append(f"{fp.GetReference()}.{p.GetNumber()}({p.GetNetname()})")
    print(f"   pads with F.Mask opening inside ({len(exp)}):", exp[:40])
    # mask-layer drawings / zones on F.Mask inside
    mz = [z for z in B.Zones() if z.IsOnLayer(pcbnew.F_Mask) and ov(bb, z.GetBoundingBox())]
    md = [d for d in B.GetDrawings() if d.GetLayer()==pcbnew.F_Mask and ov(bb, d.GetBoundingBox())]
    print(f"   F.Mask zones overlapping: {len(mz)}; F.Mask drawings overlapping: {len(md)}")
    # copper zones on F.Cu overlapping
    cz = sorted({z.GetNetname() for z in B.Zones() if z.IsOnLayer(pcbnew.F_Cu) and ov(bb, z.GetBoundingBox())})
    print("   F.Cu zone nets overlapping:", cz)
for ref in ["Q101","Q102","Q103","Q104","L101","L1001","U1001","U101"]:
    fp = B.FindFootprintByReference(ref)
    if fp:
        fb = fp.GetBoundingBox(False)
        print(f"{ref}: at ({mm(fp.GetPosition().x):.2f},{mm(fp.GetPosition().y):.2f}) rot {fp.GetOrientationDegrees():.0f} bbox x {mm(fb.GetLeft()):.2f}..{mm(fb.GetRight()):.2f} y {mm(fb.GetTop()):.2f}..{mm(fb.GetBottom()):.2f}")
