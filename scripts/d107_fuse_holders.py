# D-107: F301 / F321 / F401 / F431 Keystone 3557-2 (no JLC stock) -> XFCN XF-508P-B-B (JLC C19727305); J201 / J1001 JLC numbers.
# Same centre and rotation; pads 1/2 keep their nets. Usage: kipython d107_fuse_holders.py <board.kicad_pcb> [--write]
import pcbnew, sys, os
p = sys.argv[1]
b = pcbnew.LoadBoard(p)
lib = os.path.join(os.path.dirname(p), 'libs', 'dome-a-local.pretty')
FUSE_VALUE = '10 A, 32 V DC, 1000 A interrupt, 7.42 mohm cold; holder 15 to 30 A, -40 to +125 C'
FUSE_FIELDS = {'MPN': 'XFCN XF-508P-B-B', 'LCSC': 'C19727305', 'Rating': '32 V DC, 1000 A interrupt (F32 p.1)',
               'Spec': '10 A 32 V MINI fuse in holder', 'Sourcing': 'JLC C19727305 (D-107)',
               'Fuse': 'Littelfuse 0297010.WXNV (MINI 10 A, LCSC C151094): bought loose, pushed in by hand',
               'DigiKey': 'fuse only: Littelfuse 0297010.WXNV'}
J_FIELDS = {'J201': {'LCSC': 'C114098', 'Sourcing': 'JLC C114098 (D-107)'},
            'J1001': {'LCSC': 'C485576', 'MPN': 'Molex 43045-2000 (tin, D-107)', 'Sourcing': 'JLC C485576 (D-107)'}}
J1001_VALUE = 'Micro-Fit 3.0 dual row right angle, 20 circuits, tin (43045-2000)'
for ref in ['F301', 'F321', 'F401', 'F431']:
    old = b.FindFootprintByReference(ref)
    new = pcbnew.FootprintLoad(lib, 'Fuseholder_XFCN_XF-508P_MINI')
    new.SetFPID(pcbnew.LIB_ID('dome-a-local', 'Fuseholder_XFCN_XF-508P_MINI'))
    new.SetParent(b)
    b.Add(new)
    new.SetPosition(old.GetPosition())
    new.SetOrientationDegrees(old.GetOrientationDegrees())
    new.SetReference(ref)
    new.SetPath(old.GetPath())
    new.SetSheetname(old.GetSheetname()); new.SetSheetfile(old.GetSheetfile())
    for fld in old.GetFields():
        n = fld.GetName()
        if n in ('Reference', 'Value', 'Footprint', 'Datasheet', 'Description'):
            continue
        new.SetField(n, fld.GetText())
    for k, v in FUSE_FIELDS.items():
        new.SetField(k, v)
    new.SetField('Description', old.GetFieldText('Description') if hasattr(old, 'GetFieldText') else 'Fuse')
    new.SetField('Datasheet', 'refs/datasheets/xfcn_xf-508p.pdf')
    new.SetValue(FUSE_VALUE)
    for fld in new.GetFields():
        if fld.GetName() not in ('Reference', 'Value'):
            fld.SetVisible(False)
    # reference text: keep the old silk position and size
    new.Reference().SetPosition(old.Reference().GetPosition())
    new.Reference().SetTextSize(old.Reference().GetTextSize())
    new.Reference().SetTextThickness(old.Reference().GetTextThickness())
    new.Reference().SetVisible(old.Reference().IsVisible())
    new.Reference().SetTextAngleDegrees(old.Reference().GetTextAngleDegrees())
    nets = {pd.GetNumber(): pd.GetNet() for pd in old.Pads()}
    for pd in new.Pads():
        pd.SetNet(nets[pd.GetNumber()])
    b.Remove(old)
    print(ref, 'swapped', [ (pd.GetNumber(), pd.GetNetname(), round(pcbnew.ToMM(pd.GetPosition().x),2), round(pcbnew.ToMM(pd.GetPosition().y),2)) for pd in new.Pads()])

# ---- local detours: the XF-508P pins (+/-4.90, +/-1.70 from the centre) land where these crossed the old holder's middle.
# Pad 1 is square (2.6), so the top jogs start early enough to clear its corner. Offsets are board-frame mm from each holder's centre, read from the board (scratch lanes.py, 19 Dec).
F = pcbnew.FromMM; M = pcbnew.ToMM
def C(ref):
    f = b.FindFootprintByReference(ref); return M(f.GetPosition().x), M(f.GetPosition().y)
def V(c, x, y): return pcbnew.VECTOR2I(F(c[0] + x), F(c[1] + y))
def near(a, c, x, y): return abs(M(a.x) - c[0] - x) < 0.01 and abs(M(a.y) - c[1] - y) < 0.01
def find_trk(c, layer, net, s, e):
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetLayerName() == layer and t.GetNetname() == net:
            if (near(t.GetStart(), c, *s) and near(t.GetEnd(), c, *e)) or (near(t.GetStart(), c, *e) and near(t.GetEnd(), c, *s)):
                return t
    raise SystemExit('track not found %s %s %s %s' % (layer, net, s, e))
def find_via(c, net, x, y):
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA' and t.GetNetname() == net and near(t.GetPosition(), c, x, y): return t
    raise SystemExit('via not found %s %s' % (net, (x, y)))
def path(c, proto, pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetLayer(proto.GetLayer()); t.SetWidth(proto.GetWidth()); t.SetNet(proto.GetNet())
        t.SetStart(V(c, x0, y0)); t.SetEnd(V(c, x1, y1)); b.Add(t)
def replace(c, layer, net, olds, pts):
    tr = [find_trk(c, layer, net, s, e) for s, e in olds]
    proto = tr[0]; path(c, proto, pts)
    for t in tr: b.Remove(t)
    print('  rerouted', layer, net, 'via', pts)

c = C('F321')   # GND stitch via under pad 1: move it onto the D326 GND stub at (4.9, -4.2), as under F301
t = find_trk(c, 'F.Cu', 'GND', (4.9, -7.2), (4.9, -3.7)); t.SetEnd(V(c, 4.9, -4.2))
b.Remove(find_trk(c, 'F.Cu', 'GND', (4.9, -3.7), (4.6, -3.4)))
find_via(c, 'GND', 4.6, -3.4).SetPosition(V(c, 4.9, -4.2)); print('F321 GND via moved')

c = C('F301'); print('F301')
replace(c, 'B.Cu', 'SL_IMON', [((5.778, 3.682), (3.11, 1.014))], [(3.11, 1.014), (3.11, 3.682), (5.778, 3.682)])
replace(c, 'In2.Cu', 'P1_CHG_EN', [((20.066, -18.004), (0.567, 1.495)), ((0.567, 1.495), (0.567, 6.504))],
        [(20.066, -18.004), (7.0, -4.938), (7.0, 3.8), (0.567, 3.8), (0.567, 6.504)])

c = C('F431'); print('F431')
replace(c, 'B.Cu', 'I2C_A_SCL', [((4.65, -16.277), (4.65, 4.223)), ((4.65, 4.223), (6.106, 5.679))],
        [(4.65, -16.277), (4.65, -5.7), (2.95, -4.0), (2.95, 4.9), (3.729, 5.679), (6.106, 5.679)])
replace(c, 'B.Cu', 'P2_CHG_EN', [((5.15, -15.058), (5.15, 3.035)), ((5.15, 3.035), (6.563, 4.448))],
        [(5.15, -15.058), (5.15, -5.2), (3.3, -3.35), (3.3, 3.4), (4.348, 4.448), (6.563, 4.448)])
replace(c, 'In2.Cu', 'PWRBTN_B', [((-6.937, 4.237), (-5.088, 2.388)), ((-5.088, 2.388), (-5.088, -41.846))],
        [(-6.937, 4.237), (-6.937, -4.0), (-5.088, -5.849), (-5.088, -41.846)])
replace(c, 'In3.Cu', 'BTN_LED', [((-4.18, -21.12), (-4.18, 44.23))],
        [(-4.18, -21.12), (-4.18, -4.5), (-3.3, -3.62), (-3.3, 3.62), (-4.18, 4.5), (-4.18, 44.23)])

for ref, kv in J_FIELDS.items():
    f = b.FindFootprintByReference(ref)
    for k, v in kv.items(): f.SetField(k, v)
    for fld in f.GetFields():
        if fld.GetName() in kv: fld.SetVisible(False)
b.FindFootprintByReference('J1001').SetValue(J1001_VALUE)
print('J201 / J1001 fields set')
filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
if '--write' in sys.argv:
    b.Save(p); print('saved', p)
