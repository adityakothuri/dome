"""d102_assembly_drawing.py DUMP_DIR OUT.svg -- top-side assembly drawing: every part's courtyard with its reference inside
(the silkscreen hides the references that have no free spot; this drawing has all of them). Colours: placed by JLC,
hand-fit after assembly, DNP. Input: kipython scripts/d102_dump_board.py BOARD DUMP_DIR."""
import json, sys
D, out = sys.argv[1], sys.argv[2]
fps = json.load(open(D + '/footprints.json')); meta = json.load(open(D + '/board_meta.json'))
HAND = {"F301", "F321", "F401", "F431", "J201", "J301", "J321", "J401", "J431", "J1001", "J1201", "JP1001"}
x0, y0, x1, y1 = meta['edge_bbox']; sc = 20.0; W = (x1 - x0 + 4) * sc; H = (y1 - y0 + 10) * sc
X = lambda v: (v - x0 + 2) * sc; Y = lambda v: (v - y0 + 2) * sc
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="100%%" height="100%%" fill="#ffffff"/>' % (W, H, W, H)]
for e in meta['edge']:
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="3"/>' % (X(e['start'][0]), Y(e['start'][1]), X(e['end'][0]), Y(e['end'][1])))
n = {"jlc": 0, "hand": 0, "dnp": 0}
for f in sorted(fps, key=lambda f: -((f.get('courtyard_F') or [0, 0, 0, 0])[2] - (f.get('courtyard_F') or [0, 0, 0, 0])[0])):
    c = f.get('courtyard_F') or f.get('bbox_no_text'); r = f['ref']
    if not c or r.startswith(('FID', 'H', 'NT')): continue
    if f['dnp']: fill, st, k = '#eeeeee', '#999', 'dnp'
    elif r in HAND: fill, st, k = '#ffe2b8', '#b35900', 'hand'
    elif r.startswith('TP'): fill, st, k = '#e6f0ff', '#3366cc', None
    else: fill, st, k = '#dff5df', '#2a7a2a', 'jlc'
    if k: n[k] += 1
    w, h = (c[2] - c[0]) * sc, (c[3] - c[1]) * sc
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="1"%s/>' % (X(c[0]), Y(c[1]), w, h, fill, st, ' stroke-dasharray="4 3"' if f['dnp'] else ''))
    vert = h > w * 1.3; L, T = (h, w) if vert else (w, h)
    fs = max(5.0, min(L / (0.62 * len(r)), T * 0.75, 26))
    cx, cy = X((c[0] + c[2]) / 2), Y((c[1] + c[3]) / 2)
    o.append('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="middle" dominant-baseline="central" font-family="Helvetica"%s fill="#000">%s</text>' % (cx, cy, fs, ' transform="rotate(-90 %.1f %.1f)"' % (cx, cy) if vert else '', r))
ly = Y(y1) + 60
o.append('<text x="40" y="%.1f" font-size="34" font-family="Helvetica" font-weight="bold">Dome A core board, top-side assembly drawing (all parts on top). Board 206.05 x 149.8 mm.</text>' % ly)
o.append('<text x="40" y="%.1f" font-size="28" font-family="Helvetica">Green: placed by JLC (%d). Orange: hand-fit after assembly (%d). Grey dashed: DNP, not fitted (%d). Blue: test pads (copper only).</text>' % (ly + 45, n['jlc'], n['hand'], n['dnp']))
o.append('</svg>'); open(out, 'w').write('\n'.join(o)); print(n)
