import pcbnew, os
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B, b)
print("refilled", len(b.Zones()))
