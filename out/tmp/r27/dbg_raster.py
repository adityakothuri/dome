import sys, os
sys.argv = ['x', '84', '--tmp']
sys.path.insert(0, 'scripts')
import floorplan_gen_v15 as G
g = G.finish(G.arrange(84.0))
R = g.raster("inner2", "P2_NTC_ADC", {}, ["ntcP2", "adc"], False, (), 0.02, True)
# scan horizontal line y=50 and y=20 for blocked cells and what blocks
import floorplan_pack as fp
for y in (20.0, 35.0, 50.0, 60.0, 70.0):
    row = ''.join('.' if R.free(x - 0.25, y - 0.25, x + 0.25, y + 0.25) else '#' for x in [70 + 0.5 * i for i in range(90)])
    print('y=%5.1f  Xb70..115: %s' % (y, row))
fs = [f for f in g.L['via_fields'] if f['xb1'] > 95 and f['xb0'] < 110]
for f in fs: print('field', f['id'], f['net'], round(f['xb0'],2), round(f['yb0'],2), round(f['xb1'],2), round(f['yb1'],2))
for p, q in g.parts('top'):
    if (q['kind'].startswith(fp.TH_KINDS) or any(d['th'] for d in q['pads'])) and q['r'][2] > 95 and q['r'][0] < 110:
        print('TH', p.id, q['ref'], [round(v,2) for v in q['r']])
