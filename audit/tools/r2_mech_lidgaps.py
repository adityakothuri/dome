"""R2 mech/doc review, lead 5b: inside each User.2 lid-block rectangle (the areas COATING.md says to
mask from coating), the exposed copper (pads with an F.Mask opening) and the smallest copper gap
between pads of different nets, found by binary search with SHAPE.Collide. Also the User.2 texts.
Read-only, kipython."""
import pcbnew, itertools
B = pcbnew.LoadBoard("/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
mm = pcbnew.ToMM; MM = pcbnew.FromMM
for d in B.GetDrawings():
    if d.GetLayerName()=="User.2" and d.GetClass()=="PCB_TEXT":
        print("User.2 text:", repr(d.GetText()), f"at ({mm(d.GetPosition().x):.2f},{mm(d.GetPosition().y):.2f})")
rects = [d for d in B.GetDrawings() if d.GetLayerName()=="User.2" and d.GetClass()=="PCB_SHAPE"]
def gap(sa, sb):
    lo, hi = 0.0, 3.0
    if not sa.Collide(sb, MM(hi)): return None
    if sa.Collide(sb, 0): return 0.0
    for _ in range(25):
        mid = (lo+hi)/2
        if sa.Collide(sb, MM(mid)): hi = mid
        else: lo = mid
    return hi
for i, r in enumerate(rects):
    bb = r.GetBoundingBox()
    pads = []
    for fp in B.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(pcbnew.F_Mask) and p.IsOnLayer(pcbnew.F_Cu) and bb.Contains(p.GetPosition()):
                pads.append((f"{fp.GetReference()}.{p.GetNumber()}", p.GetNetname(), p.GetEffectiveShape(pcbnew.F_Cu), fp.IsDNP()))
    if not pads: continue
    print(f"\nrect #{i} x {mm(bb.GetLeft()):.2f}..{mm(bb.GetRight()):.2f} y {mm(bb.GetTop()):.2f}..{mm(bb.GetBottom()):.2f}: {len(pads)} exposed pads; nets {sorted({n for _,n,_,_ in pads})}")
    print("   DNP pads (bare, pasted per ORDER_NOTES):", [a for a,n,s,dn in pads if dn])
    res = []
    for (a,na,sa,_),(b,nb,sb,_) in itertools.combinations(pads,2):
        if na == nb: continue
        g = gap(sa, sb)
        if g is not None: res.append((round(g,3), a, na, b, nb))
    res.sort()
    for g,a,na,b,nb in res[:8]:
        print(f"   {g:.3f} mm  {a} ({na})  <->  {b} ({nb})")
