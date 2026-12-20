# D-106: J1001 MPN 43045-2001 (DigiKey 0 stock) -> 43045-2002 (same drawing SD-43045, 30 u" gold). Field only; no copper.
import pcbnew, sys
p = 'kicad/dome-a-core/dome-a-core.kicad_pcb'
b = pcbnew.LoadBoard(p)
f = b.FindFootprintByReference('J1001')
v = 'Molex 43045-2002 (30 u" gold; 43045-2001 15 u" gold also fits, D-106)'
f.SetField('MPN', v)
print('J1001 MPN ->', f.GetFieldText('MPN') if hasattr(f,'GetFieldText') else v)
if '--write' in sys.argv: b.Save(p); print('saved')
