"""R2 mech/doc review: polarised 2/3-terminal parts in the saved board.
For each: footprint, rotation, layer, pad -> net and absolute XY, and the silkscreen
(F.SilkS) items of the footprint that lie nearer the cathode/+ pad than the other pad
(a polarity mark). Read-only. Run with kipython."""
import sys, math, pcbnew
PCB = "/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb"
REFS = sys.argv[1:] or []
b = pcbnew.LoadBoard(PCB)
def mm(v): return pcbnew.ToMM(v)
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if REFS and ref not in REFS: continue
    pads = {p.GetNumber(): p for p in fp.Pads()}
    pos = fp.GetPosition()
    print(f"{ref} fp={fp.GetFPIDAsString()} rot={fp.GetOrientationDegrees():.1f} layer={fp.GetLayerName()} at=({mm(pos.x):.3f},{mm(pos.y):.3f}) dnp={fp.IsDNP()}")
    for n,p in sorted(pads.items()):
        q = p.GetPosition()
        print(f"   pad {n:>3} net={p.GetNetname():<32} xy=({mm(q.x):.3f},{mm(q.y):.3f}) size=({mm(p.GetSize().x):.2f},{mm(p.GetSize().y):.2f})")
    # silkscreen graphics on front silk / fab, centroid of each, nearest pad
    for layer in ("F.SilkS","F.Fab"):
        lid = b.GetLayerID(layer)
        items = [g for g in fp.GraphicalItems() if g.GetLayer()==lid and g.GetClass()!="PCB_TEXT" and g.GetClass()!="PCB_FIELD"]
        near = {}
        for g in items:
            bb = g.GetBoundingBox(); c = bb.GetCenter()
            if not pads: continue
            d = {n: math.hypot(mm(c.x-pp.GetPosition().x), mm(c.y-pp.GetPosition().y)) for n,pp in pads.items()}
            k = min(d, key=d.get)
            near[k] = near.get(k,0)+1
        print(f"   {layer}: {len(items)} graphic items; nearest-pad histogram {near}")
