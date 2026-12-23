"""d102_hide_refs.py REF [REF ...] -- hide the silk reference of the named parts (kipython). Used for diode / transistor
references in the dense charger strip that silk_refs.py could not place without overlapping other silk (D-102 h).
The reference stays on the fab layer and in the CPL."""
import sys, os, pcbnew
B = os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
b = pcbnew.LoadBoard(B); n = 0
for f in b.GetFootprints():
    if f.GetReference() in sys.argv[1:] and f.Reference().IsVisible():
        f.Reference().SetVisible(False); n += 1
pcbnew.SaveBoard(B, b); print("hidden", n)
