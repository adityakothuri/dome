"""d109_handoff_pack.py DUMP_DIR OUT_DIR -- block map, assembly drawing PNG and SPEC_SHEET.pdf for an outside DFM / routing
reviewer. Numbers come from the board (22 Dec 2026 measurement), out/d107/power_paths.txt, state/calcs/trace_widths.md,
out/ORDER_NOTES.md and the 20 Dec audits. Changes nothing in kicad/ or out/fab/."""
import json, sys, os, subprocess, re, pathlib
D, OUT = sys.argv[1], os.path.abspath(sys.argv[2]); IMG = OUT + '/images'
CH = next((p for p in [os.environ.get('CHROME', ''), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
           r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
           if p and os.path.exists(p)), 'chrome')  # macOS or Windows; set CHROME to override
def url(p): return pathlib.Path(p).resolve().as_uri()
def shot(src, png, w, h, scale=1):
    subprocess.run([CH, '--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=%s' % scale,
                    '--window-size=%d,%d' % (w, h), '--screenshot=' + png, url(src)], check=True, capture_output=True)
# ---------- block map ----------
BL = [('PV input', '#4fb8e3', lambda n: 200 <= n < 300), ('MPPT charger', '#5fd3b8', lambda n: 100 <= n < 200),
      ('Pack A1', '#7aa7f2', lambda n: 300 <= n < 320), ('Pack A2', '#a493f0', lambda n: 320 <= n < 340),
      ('Dock R', '#8fd694', lambda n: 400 <= n < 430), ('Dock L', '#c3dc7a', lambda n: 430 <= n < 460),
      ('Bank monitor', '#f3c969', lambda n: 460 <= n < 600), ('Pi 5 V', '#e79be0', lambda n: 1000 <= n < 1100),
      ('Starlink switch', '#f28aa8', lambda n: 1200 <= n < 1300), ('AudioMoth USB', '#f2906b', lambda n: 1400 <= n < 1500),
      ('Button', '#c9b79c', lambda n: 1700 <= n < 1800)]
OVP = {'U105', 'Q108', 'Q109', 'JP101', 'C147', 'C148', 'C149', 'C153', 'R164', 'R165', 'R173'}
fps = json.load(open(D + '/footprints.json')); m = json.load(open(D + '/board_meta.json'))
x0, y0, x1, y1 = m['edge_bbox']; s = 10.0; X = lambda v: (v - x0 + 3) * s; Y = lambda v: (v - y0 + 3) * s
W, H = int((x1 - x0 + 6) * s), int((y1 - y0 + 6) * s)
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="100%%" height="100%%" fill="#fff"/>' % (W, H, W, H)]
for e in m['edge']:
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="4" stroke-linecap="round"/>' % (X(e['start'][0]), Y(e['start'][1]), X(e['end'][0]), Y(e['end'][1])))
for f in sorted(fps, key=lambda f: f['ref']):
    r = f['ref']; c = f.get('courtyard_F')
    if not c or r.startswith(('NT', 'TP')): continue
    n = int(re.sub(r'\D', '', r) or 0); col = '#d5d5d5'
    if not r.startswith(('H', 'FID')):
        col = next((b[1] for b in BL if b[2](n)), '#d5d5d5')
        if r in OVP: col = '#f7e463'
        if r == 'D301': col = '#f3c969'
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#333" stroke-width="1"/>' % (X(c[0]), Y(c[1]), (c[2] - c[0]) * s, (c[3] - c[1]) * s, col))
    if (c[2] - c[0]) * (c[3] - c[1]) > 22 and not r.startswith('H') and not r.startswith('FID'):
        w, h = c[2] - c[0], c[3] - c[1]; v = h > 1.3 * w; cx, cy = X((c[0] + c[2]) / 2), Y((c[1] + c[3]) / 2)
        o.append('<text x="%.1f" y="%.1f" font-size="17" text-anchor="middle" dominant-baseline="central" font-family="Helvetica"%s>%s</text>' % (cx, cy, ' transform="rotate(-90 %.1f %.1f)"' % (cx, cy) if v else '', r))
lx, ly = X(72), Y(122)
o.append('<text x="%.1f" y="%.1f" font-size="26" font-weight="bold" font-family="Helvetica">Blocks (all parts on top)</text>' % (lx, ly - 14))
for i, (nm, col) in enumerate([(b[0], b[1]) for b in BL] + [('Charge over-voltage barrier', '#f7e463'), ('Holes and fiducials', '#d5d5d5')]):
    xx, yy = lx + (i % 2) * 420, ly + 12 + (i // 2) * 44
    o.append('<rect x="%.1f" y="%.1f" width="28" height="28" fill="%s" stroke="#333"/><text x="%.1f" y="%.1f" font-size="24" font-family="Helvetica">%s</text>' % (xx, yy, col, xx + 40, yy + 22, nm))
o.append('</svg>'); open(IMG + '/placement_blocks.svg', 'w').write('\n'.join(o))
shot(IMG + '/placement_blocks.svg', IMG + '/placement_blocks.png', W, H)
os.system('cp out/fab/assembly_top.svg "%s/assembly_top.svg"' % IMG)
w, h = map(float, re.search(r'width="([\d.]+)" height="([\d.]+)"', open(IMG + '/assembly_top.svg').read()).groups())
shot(IMG + '/assembly_top.svg', IMG + '/assembly_top.png', int(w) + 1, int(h) + 1)
# ---------- spec sheet ----------
def table(head, rows, cls=''):
    return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, ''.join('<th>%s</th>' % c for c in head), ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in r) for r in rows))
css = '''@page{size:Letter;margin:14mm 14mm 15mm}*{box-sizing:border-box}body{font:9.4pt/1.42 Helvetica,Arial,sans-serif;color:#1b1f1d;margin:0}
h1{font-size:20pt;margin:0 0 2mm;letter-spacing:-.2px}h2{font-size:12.5pt;margin:7mm 0 2mm;padding-top:2mm;border-top:1.5px solid #1b1f1d;break-after:avoid}
p{margin:0 0 2.2mm}.sub{color:#4d5652;margin-bottom:4mm}table{border-collapse:collapse;width:100%;margin:1mm 0 3mm;font-size:8.6pt}
th{text-align:left;font-weight:700;border-bottom:1px solid #1b1f1d;padding:1.1mm 2mm 1.1mm 0;vertical-align:bottom}td{border-bottom:.5px solid #c4cac7;padding:1.1mm 2mm 1.1mm 0;vertical-align:top}
tr{break-inside:avoid}ul,ol{margin:0 0 2.5mm;padding-left:5mm}li{margin-bottom:1.1mm;break-inside:avoid}img{width:100%;display:block}.k td:first-child{width:37mm;font-weight:700}
.warn{background:#fff2cc}.two{display:grid;grid-template-columns:1fr 1fr;gap:7mm}.box{border:1.2px solid #1b1f1d;padding:3mm 4mm;margin:3mm 1mm 3mm 0;break-inside:avoid}.box p:last-child{margin:0}'''
n = lambda t: '<span class="warn">%s</span>' % t
H_ = []
H_.append('<h1>Dome A core board, rev A</h1><p class="sub">Spec sheet for DFM and routing. 22 December 2026. Units are mm. Coordinates are the ones in the KiCad file.</p>')
H_.append('<p>This is the one power board inside a solar wildlife monitoring station. It charges a 4S LiFePO4 battery bank from solar panels and powers a Raspberry Pi 5, a Starlink Mini and an audio recorder. It sits in a sealed box in rainforest humidity for months with nobody nearby, so reliability matters more than cost or size.</p>')
H_.append('<div class="box"><p><b>Use the files dated 22 December, not the earlier handoff.</b> Since that one (13 December) we changed the MOSFET part number on Q101-Q104, Q108, Q109 and Q201, the fuse holders, the heat copper under U1201, a few short tracks, and seven connector positions in the CPL.</p><p>The board is fully routed. KiCad 10 DRC: 0 errors, 0 unconnected, 0 schematic mismatches. No board has been built yet, so nothing here is bench tested.</p></div>')
H_.append('<h2>1. What the board does</h2>' + table(['Function', 'Main parts', 'Rating'], [
 ['Solar input', 'J201, F201, TVS diodes, Q201 reverse-polarity FET', 'Series panel string, about 36 V running, 52 V max open circuit, 7.4 A'],
 ['MPPT charger', 'U101 BQ25756, Q101-Q104, L101 10 uH', '4-switch buck-boost, 250 kHz. 13.5 V hold, 14.2 V absorb, up to 7.64 A'],
 ['Charge over-voltage barrier', 'U105 LM74800, Q108, Q109', 'Cuts the charger off at about 16.5 V'],
 ['Four battery ports', 'Packs A1 and A2 (J301, J321), docks R and L (J401, J431)', '9.2 to 14.6 V. 10 A fuse, ideal diodes and a charge switch on each'],
 ['Bank bus and monitoring', 'U501, U502, U465, shunts', '12.6 A design current'],
 ['Pi 5 V supply', 'U1001 TPS56837, L1001 3.3 uH, U1002, Q1001', '5.16 V, 5 A load, 500 kHz. Current limit up to 9.8 A'],
 ['Starlink output', 'U1201 BTG7016A high-side switch', 'Battery voltage, 5 A design, 6.7 A max continuous'],
 ['AudioMoth USB, button, sensors', 'U1401, J1401, J1402, J1701, NTC headers', 'USB 0.5 A, small signals']]))
H_.append('<img src="images/placement_blocks.png" style="width:57%;margin:1mm auto 0">')
H_.append('<h2>2. Bare board</h2>' + table(['Item', 'Spec'], [
 ['Size', '206.05 x 149.8, U-shaped with two side notches, area about 217 cm². Outline tolerance +/-0.2'],
 ['Layers', '6, through vias only (no blind, buried or microvias)'],
 ['Material, thickness', 'FR-4, 1.6 finished'],
 ['Copper', '2 oz outer, 0.5 oz inner'],
 ['Finish, mask, silk', 'ENIG, purple mask (black if purple adds more than 2 days), white silk'],
 ['Vias', '<b>Epoxy fill and cap every 0.20 and 0.30 hole (POFV).</b> 124 vias sit in or touch SMD pads, so the board can\'t be built without it'],
 ['Impedance control', 'None required'],
 ['Electrical test', '100% flying probe'],
 ['Quantity', '10 boards, 5 of them assembled']], 'k'))
H_.append(table(['Layer', 'Copper', 'Dielectric below', 'Used for'], [
 ['F.Cu', '0.070', '0.2104 prepreg 7628', 'All parts, power pours, short signals'],
 ['In1', '0.0152', '0.30 core', 'Solid GND. No tracks'],
 ['In2', '0.0152', '0.3584 prepreg 7628', 'Signals, low-side gate drives, one VBAT_SYS heat island at U1201'],
 ['In3', '0.0152', '0.30 core', 'Signals, one VBAT_SYS heat island at U1201'],
 ['In4', '0.0152', '0.2104 prepreg 7628', 'Solid GND. No tracks'],
 ['B.Cu', '0.070', '', 'Second copy of the power pours, high-side gate drives, some signals. No parts']]))
H_.append('<h2>3. Design rules, and what is on the board now</h2>' + table(['Item', 'Value'], [
 ['Track / space', '0.15 / 0.15 minimum. This is JLC\'s stated limit for 2 oz multilayer, so there is no room to go lower'],
 ['Solar nets', '0.6 to other power nets. 1.0 to signals, connector pads, test pads, and between PV+ and PV-. 0.15 allowed only at U101\'s pins, in its fan-out area, and between nets that sit at nearly the same voltage'],
 ['Copper to board edge', '0.5'],
 ['Mounting holes', 'M3, 3.4 plated, 6.0 pad, not connected to any net. No parts or outer copper inside a 7.0 circle'],
 ['Component hole ring', '0.254 for 2 oz. One exception: J1001 is at 0.24'],
 ['Via to via holes', '0.5 target. Nine pairs are between 0.415 and 0.499']], 'k'))
H_.append(table(['Hole', 'Pad', 'Count', 'Where'], [
 ['0.20', '0.40', '90', 'In or next to pads, signals and GND'], ['0.20', '0.45', '167', 'Low-current signals'],
 ['0.30', '0.60', '54', 'GND and gate-drive signals'], ['0.30', '0.85', '567', 'All solar and power nets, GND stitching'],
 ['0.30', 'in pad', '6', 'Thermal holes in the U1201 pad'],
 ['1.0 to 1.8', '', '68', 'Connectors, fuse holders, header, test loops. Do not fill'],
 ['3.4 / 3.0', '', '8 / 8', 'M3 plated / connector pegs, unplated']]))
H_.append('<h2>4. Power nets</h2><p>"Target width" is for one 2 oz outer layer at 20 °C rise (IPC-2221). "Tightest spot" is the narrowest single neck between current-carrying pads on the board today. It does not add up copper running in parallel on other layers, so real capacity is often better than it looks. Highlighted values are below target.</p>')
H_.append(table(['Nets', 'Max running V', 'Design A', 'Target width', 'Tightest spot'], [
 ['PV_CONN_P, PV_POS, PV_NEG, CHG_VIN', '52', '7.4', '1.6', '1.60 (PV_POS)'],
 ['CHG_SW1, CHG_SW2 (switch nodes)', '52 / 14.6', '8.2 rms', '1.8', n('0.50 on SW1') + ', 1.80 on SW2'],
 ['CHG_OUT, CHG_BAT, CHG_LINK, CHG_OVP_MID, CHG_BUS', '14.6', '8.5', '1.9', n('0.80 on CHG_BUS, 0.85 on CHG_OUT, 1.10 on CHG_LINK, 1.65 on CHG_BAT')],
 ['A1 / A2 / P1 / P2 _CHG_IN and _DC_MID', '14.6', '8.5', '1.9', n('1.20 on P1 / P2_CHG_IN, 1.80 on A1 / A2_CHG_IN') + ', 2.15 on DC_MID'],
 ['BATA1_P, BATA2_P (pack to fuse)', '14.6', '11.1', '2.7', '3.0 or more'],
 ['P1_PORT, P2_PORT (dock to fuse)', '14.6', '12.6', '3.2', 'at least 3.0'],
 ['PK_A1, PK_A2, P1_PK, P2_PK (after the fuse)', '14.6', '12.6', '3.2', n('0.40 on PK_A1 and P2_PK, 0.55 on PK_A2 and P1_PK')],
 ['BAT_BANK, VBAT_SYS', '14.6', '12.6', '3.2, or 2.0 on each outer layer', n('1.00 on BAT_BANK, 0.80 on VBAT_SYS')],
 ['PI_SW', '14.6', '9.8 at limit', '2.3', n('0.40 at U1001 pin 6')],
 ['PI_5V_BUCK, PI_5V_ANODE, +5V_PI', '5.25', '9.8 at limit, 5 normal', '2.3', n('2.00 on PI_5V_BUCK, 1.50 on +5V_PI') + ', 2.65 on PI_5V_ANODE'],
 ['SL_VIN, SL_OUT (Starlink)', '14.6', '6.7', '1.4', '1.45'],
 ['AM_VBUS (AudioMoth)', '5.25', '0.57', '0.3', '0.40'],
 ['GND', '0', '12.6', 'Solid planes', 'In1 and In4 unbroken by tracks']]))
H_.append('<p>Use at least one 0.30 via per amp wherever a power net changes layer. During a surge the TVS diodes clamp the battery nets at about 26 V and the solar nets at about 87 V.</p>')
H_.append('<h2>5. Routing rules by block</h2><ul>'
 '<li><b>Ground.</b> Keep In1 and In4 solid. No tracks on them, and no slots under the charger or the Pi buck.</li>'
 '<li><b>Charger (U101).</b> The layout follows TI\'s BQ25756 evaluation board. Keep both switching loops small: Q101, Q102 and the input ceramics, then Q103, Q104 and the output ceramics. Gate drives are 0.5 wide. Route each high-side gate next to its own switch-node return, and keep high-side and low-side gates apart.</li>'
 '<li><b>Current sensing.</b> Kelvin connections from the shunt pads: R101 and R102 to U101, R501 to U501, and R317, R337, R423 and R453 to U502. Run each as a pair, away from CHG_SW1, CHG_SW2 and PI_SW.</li>'
 '<li><b>Feedback.</b> Take the divider tops from the regulated point and keep the FB, ACUV and ACOV tracks away from the switch nodes.</li>'
 '<li><b>Pi buck (U1001).</b> Input capacitors right at pins 8 and 9, small PI_SW copper. Buck output to J1001 must stay at or under 2 mΩ each way, because the Pi is sensitive to voltage drop.</li>'
 '<li><b>Heat.</b> The hot parts are Q101-Q104, L101, U101, U1001, L1001, U1201 and the ideal-diode FETs. Keep their pours, thermal vias and the U1201 islands on In2, In3 and B.Cu.</li>'
 '<li><b>USB (AM_DP, AM_DM).</b> Short run on F.Cu between J1402, D1401 and J1401. Not impedance controlled today. Keep the two tracks together over GND.</li></ul>')
H_.append('<h2>6. Connectors and mechanical limits</h2>' + table(['Ref', 'Part', 'Carries', 'Position (x, y)'], [
 ['J201', 'Molex Mini-Fit Jr 39-30-1060, 6-way', 'Solar in: pin 1 PV-, pin 3 PV+', '210.6, 126.9'],
 ['J301, J321', 'Molex Mini-Fit Jr 39-30-1040, 4-way', 'Packs A1, A2: pin 1 GND, pin 3 +', '96.21, 89.68 and 75.61, 89.68'],
 ['J401, J431', 'Molex Mini-Fit Jr 39-30-1020, 2-way', 'Docks R, L: pin 1 GND, pin 2 +', '135.25, 92.6 and 66.2, 92.6'],
 ['J1001', 'Molex Micro-Fit 43045-2000, 20-way', 'Pi: 5 V, GND, I2C, control', '49.08, 130.42'],
 ['J1201', 'JST B2PS-VH, 2-way', 'Starlink: pin 1 GND, pin 2 +', '113.84, 89.8'],
 ['J1401, J1402, J1701', 'JST GH 5, 7 and 6-way', 'AudioMoth, Pi USB, button', '37.1, 112.3; 52.65, 112.3; 43.16, 32.3'],
 ['J101, J102, J402, J432', 'JST GH 2-way', 'Battery temperature sensors', '85.93, 98.45; 85.93, 105.7; 142.7, 82.8; 54.0, 101.73'],
 ['F301, F321, F401, F431', 'XFCN XF-508P-B-B holder', '10 A MINI blade fuses', '91.51, 80.85; 70.91, 80.1; 124.7, 80.85; 47.71, 80.85']]))
H_.append('<p><b>M3 holes:</b> (24.5, 32.75), (221.5, 32.75), (85.8, 89.0), (160.2, 89.0), (24.5, 165.5), (51.5, 165.5), (194.5, 165.5), (221.5, 165.5).</p>'
 '<p><b>Height:</b> the lid leaves 17.1 above the board. The fuses are the tallest at 16.3 or more, then the charger input capacitors at 12.0 and the power connectors at about 10. No parts on the bottom, where there is only 3.5 of clearance and pin tails use 2.8.</p>')
H_.append('<div class="two"><div><p><b>Fixed. Please don\'t change these without asking.</b></p><ul><li>Outline, notches and M3 holes</li><li>Connector and fuse positions, and which way they face</li><li>Schematic, part numbers and connector pinouts</li><li>Solar clearances</li><li>Solid GND on In1 and In4</li><li>All parts on the top side</li></ul></div>'
 '<div><p><b>Open to change. Send us a list of what moved.</b></p><ul><li>Tracks, vias and pour shapes</li><li>Small resistors and capacitors, if they end up closer to their pins</li><li>Thermal relief on through-hole pins, if the spokes still carry the net\'s current</li><li>Mask openings, paste openings and silkscreen</li><li>Rails, tabs and panel layout</li></ul></div></div>')
H_.append('<h2>7. Assembly</h2><ul>'
 '<li>One side, top. 363 parts on 153 BOM lines, each with an LCSC number. 20 more parts are marked DNP and stay empty.</li>'
 '<li>Finest pitch is 0.5 (U101 VQFN-36, the WSON-12s, U502, U1001). Smallest passive is 0402. Three fiducials are on the board.</li>'
 '<li>Through-hole parts: J201, J301, J321, J401, J431, J1001, J1201, JP1001 and the four fuse holders. Solder with preheat and check the barrel fill, because their power pins connect solid to 2 oz copper.</li>'
 '<li>24 parts sit less than 2.5 from the edge, so the board needs rails. Use mouse bites, not V-cut.</li>'
 '<li>C1403, U1201 and U502 are moisture sensitive (MSL 3). Bake them first.</li>'
 '<li>Check rotations in the placement preview. D1201\'s pad numbers are reversed in the JLC library, but its CPL rotation is right, so don\'t turn it.</li>'
 '<li>The board gets an acrylic conformal coating after testing. Connectors, test pads and mounting holes stay uncoated.</li></ul>')
H_.append('<h2>8. Where we\'d like your eyes first</h2><ol>'
 '<li><b>Narrow necks on the battery nets.</b> PK_A1 and P2_PK go down to 0.40, PK_A2 and P1_PK to 0.55, on nets designed for 12.6 A. We estimated about 0.1 W and a few degrees at each neck. BAT_BANK, VBAT_SYS and CHG_BUS also have spots at or near 0.8 to 1.0. Widen them if you can.</li>'
 '<li><b>Switch-node necks.</b> CHG_SW1 is 0.50 beside Q101\'s gate pad and PI_SW is 0.40 at U1001 pin 6.</li>'
 '<li><b>Charger layout against TI\'s checklist.</b> R107, R108, R109, C116, C117 and C131 are 9 to 15 from their U101 pins, and R127 is 31 away. The gate drives are 19 to 26 long.</li>'
 '<li><b>Crowded area above the charger.</b> It is about 68% full while the area below is mostly empty. The empty side is the noisy one, which is why the small parts are not there.</li>'
 '<li><b>Pack A1 temperature circuit.</b> R119, R120, R140, R141, D105 and D106 are 30 to 39 from U104.</li>'
 '<li><b>U106 (VSSOP-8).</b> Pad gap is 0.15, so there is no solder mask between pads. Bridging risk on pins 1-2 and 7-8.</li>'
 '<li><b>Fab limits.</b> 0.15 / 0.15 on 2 oz, the 0.24 ring on J1001, and mask dams at U106, U101, U465, U501 and U1201. Tell us if your fab can\'t hold any of these.</li>'
 '<li><b>L1001 in overload.</b> It is fine at the 5 A Pi load. At the buck\'s 9.8 A limit in a 70 °C box our estimate is 134 °C, against a 125 °C rating.</li>'
 '<li><b>Finishing.</b> No teardrops yet. 39 reference labels are 0.8 high, under JLC\'s 1.0 minimum. 184 references are only on the assembly drawing.</li></ol>')
H_.append('<h2>9. What we\'d like back</h2><ul><li>A DFM list with each issue, its location, and whether it blocks the build or is optional.</li><li>If you change the routing: the KiCad 10 project, with a clean DRC run on the rules file that is already in the project (dome-a-core.kicad_dru). Please don\'t loosen the rules to get there.</li><li>A short list of every part moved, and any part you think we should swap. We\'ll confirm swaps before you make them.</li><li>New Gerbers, drill, BOM and CPL if anything changed.</li></ul>')
H_.append('<h2>10. Files</h2>' + table(['File', 'What it is'], [
 ['dome-a-core_kicad.zip', 'KiCad 10 project with libraries and rules'], ['dome-a-core_schematic.pdf', '18 pages: block diagram, power tree, then one page per function'],
 ['fab/', 'Gerbers and drill, BOM, CPL (JLC format)'], ['images/', '3D views, block map, and an assembly drawing with every reference']], 'k'))
html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Dome A core board, spec sheet</title><style>%s</style></head><body>%s</body></html>' % (css, '\n'.join(H_))
open(OUT + '/.spec.html', 'w').write(html)
subprocess.run([CH, '--headless', '--disable-gpu', '--no-pdf-header-footer', '--print-to-pdf=' + OUT + '/SPEC_SHEET.pdf', url(OUT + '/.spec.html')], check=True, capture_output=True)
os.remove(OUT + '/.spec.html'); print('ok', W, H)
