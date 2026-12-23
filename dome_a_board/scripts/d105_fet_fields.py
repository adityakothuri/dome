"""D-105 (19 Dec 2026): BSC070N10LS5ATMA1 (JLC stock 3) -> Infineon BSC0805LS (C534374) on Q101-Q104, Q108, Q109, Q201.
Board side: footprint fields only (LCSC, MPN; Q201 value). No geometry change. kipython scripts/d105_fet_fields.py"""
import os, pcbnew
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B)
for r in ["Q101", "Q102", "Q103", "Q104", "Q108", "Q109", "Q201"]:
    f = b.FindFootprintByReference(r)
    for k, v in (("LCSC", "C534374"), ("MPN", "BSC0805LS")):
        f.SetField(k, v)
    if r == "Q201": f.SetValue("BSC0805LS")
    print(r, f.GetValue(), f.GetFieldText("LCSC"), f.GetFieldText("MPN"))
pcbnew.SaveBoard(B, b)
