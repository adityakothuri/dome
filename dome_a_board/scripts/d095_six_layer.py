"""D-095: 4 -> 6 copper layers (kipython). Use: kipython scripts/d095_six_layer.py BOARD [--write]
In3 = new signal layer, In4 = new solid GND plane (copy of every In1 zone, same net / clearances / priority).
Rule areas that covered every old copper layer are extended to all six. Tracks, vias, pads untouched.
After --write the caller restores .kicad_pro from git (SaveBoard rewrites it) and patches the stackup text."""
import sys, pcbnew
bp = sys.argv[1]; b = pcbnew.LoadBoard(bp)
print("layers before", b.GetCopperLayerCount())
old = {pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu}
b.SetCopperLayerCount(6)
en = b.GetEnabledLayers(); en.AddLayer(pcbnew.In3_Cu); en.AddLayer(pcbnew.In4_Cu); b.SetEnabledLayers(en)
b.SetLayerType(pcbnew.In3_Cu, pcbnew.LT_SIGNAL); b.SetLayerType(pcbnew.In4_Cu, pcbnew.LT_POWER)
nra = nz = 0
for z in list(b.Zones()):
    cu = {l for l in z.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)}
    if z.GetIsRuleArea():
        if old <= cu:
            ls = z.GetLayerSet(); ls.AddLayer(pcbnew.In3_Cu); ls.AddLayer(pcbnew.In4_Cu); z.SetLayerSet(ls); nra += 1
        print("rule area", z.GetZoneName(), sorted(b.GetLayerName(l) for l in z.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)))
        continue
    if cu == {pcbnew.In1_Cu}:
        c = pcbnew.ZONE(z)
        c.SetLayer(pcbnew.In4_Cu); c.SetZoneName((z.GetZoneName() or "GND") + "_In4"); b.Add(c); nz += 1
        print("In1 zone", z.GetNetname(), z.GetZoneName(), "-> In4")
print("rule areas extended", nra, "zones copied", nz, "layers after", b.GetCopperLayerCount())
if "--write" in sys.argv:
    pcbnew.SaveBoard(bp, b)
