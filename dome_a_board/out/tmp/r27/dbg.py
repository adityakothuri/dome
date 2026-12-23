"""debug plot (SVG -> PNG via qlmanage): dbg.py layout.json out.png [x0 y0 x1 y1] [layers]"""
import sys, json, os, subprocess
sys.path.insert(0, 'scripts')
import floorplan_pack as fp, outline
L = json.load(open(sys.argv[1])); M = fp.load_modules()
O = outline.load(L)
b = O.bbox
win = [float(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else [b[0]-2, b[1]-2, b[2]+2, b[3]+2]
w_, h_ = win[2]-win[0], win[3]-win[1]
if h_ < w_: win[3] = win[1] + w_
else: win[2] = win[0] + h_
lys = sys.argv[7].split(',') if len(sys.argv) > 7 else ['top', 'bottom', 'inner1', 'inner2']
S = 1400.0 / (win[2]-win[0])
W, H = 1400, int((win[3]-win[1])*S)
X = lambda x: (win[2]-x)*S
Y = lambda y: (win[3]-y)*S
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="100%%" height="100%%" fill="white"/>' % (W, H, W, H)]
def rect(r, fill='none', stroke='none', sw=1, op=1.0, dash=False):
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%s" opacity="%s"%s/>' % (X(r[2]), Y(r[3]), (r[2]-r[0])*S, (r[3]-r[1])*S, fill, stroke, sw, op, ' stroke-dasharray="4,3"' if dash else ''))
def text(x, y, t, size=9, color='black'):
    o.append('<text x="%.1f" y="%.1f" font-size="%d" fill="%s" font-family="Helvetica">%s</text>' % (X(x), Y(y), size, color, t))
for r in O.rects: rect(r, '#e8e8e8')
for k in range(int(win[0]//10)*10, int(win[2])+1, 10):
    o.append('<line x1="%.1f" y1="0" x2="%.1f" y2="%d" stroke="#ccc" stroke-width="0.5"/>' % (X(k), X(k), H)); text(k, win[1]+1, str(k), 8, '#888')
for k in range(int(win[1]//10)*10, int(win[3])+1, 10):
    o.append('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="#ccc" stroke-width="0.5"/>' % (Y(k), W, Y(k))); text(win[2]-1, k, str(k), 8, '#888')
col = {'top': '#d0473f', 'bottom': '#2f6fb5', 'inner1': '#777777', 'inner2': '#3c9a5f'}
for c in L['corridors']:
    if c['layer'] not in lys: continue
    for r in c['rects']:
        rect((r['xb0'], r['yb0'], r['xb1'], r['yb1']), col[c['layer']], 'none', 0, 0.35 if c['net'] != 'GND' else 0.18)
for pl in L['modules']:
    p = fp.Placed(pl, M[pl['module']])
    rect(p.box, 'none', 'black', 1)
    text(p.box[2]-0.5, p.box[3]-2, p.id, 11, '#333')
    for q in p.parts:
        for d in q['pads']:
            rect(d['r'], '#aa00aa' if d['th'] else '#c8a000', 'none', 0, 0.7)
    for z in p.lanes:
        rect(z['r'], 'none', 'orange', 1.5, 1, True)
for c in L['corridors']:
    if c['layer'] not in lys: continue
    r = c['rects'][0]
    if c.get('amps', 0) >= 1 or c['net'] == 'GND':
        text(r['xb1'], r['yb0'], c['id'], 8, col[c['layer']])
for f in L.get('via_fields', []):
    rect((f['xb0'], f['yb0'], f['xb1'], f['yb1']), 'none', 'green', 1.5)
for s in L['screws']:
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="red"/>' % (X(s['xb']), Y(s['yb']), 3.5*S)); text(s['xb'], s['yb'], s['id'], 10, 'red')
for s in L['rests']:
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="green"/>' % (X(s['xb']), Y(s['yb']), 2*S))
for j, v in L.get('junctions', {}).items():
    o.append('<circle cx="%.1f" cy="%.1f" r="2" fill="black"/>' % (X(v[0]), Y(v[1])))
o.append('</svg>')
svg = '/tmp/_dbg.svg'
open(svg, 'w').write('\n'.join(o))
subprocess.run(['qlmanage', '-t', '-s', '1400', '-o', '/tmp', svg], capture_output=True)
os.replace('/tmp/_dbg.svg.png', sys.argv[2])
