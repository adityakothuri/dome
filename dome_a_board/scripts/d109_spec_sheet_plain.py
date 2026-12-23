"""d109_spec_sheet_plain.py WORK_DIR OUT.pdf -- plain spec sheet for the outside DFM / routing team (needs WORK_DIR/board.png).
Same numbers as d109_handoff_pack.py; simpler layout and wording."""
import sys, os, subprocess, pathlib
CH = next((p for p in [os.environ.get('CHROME', ''), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
           r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
           if p and os.path.exists(p)), 'chrome')  # macOS or Windows; set CHROME to override
def url(p): return pathlib.Path(p).resolve().as_uri()
W, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
def T(head, rows, w=None):
    c = '<colgroup>%s</colgroup>' % ''.join('<col style="width:%s%%">' % x for x in w) if w else ''
    h = '<tr>%s</tr>' % ''.join('<th>%s</th>' % x for x in head) if head else ''
    return '<table>%s<thead>%s</thead><tbody>%s</tbody></table>' % (c, h, ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows))
U = lambda xs: '<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in xs)
css = '''@page{size:Letter;margin:18mm 18mm 18mm;@bottom-left{content:"Dome A core board, rev A";font:8pt Arial;color:#555}@bottom-right{content:"Page " counter(page) " of " counter(pages);font:8pt Arial;color:#555}}
body{font:10pt/1.35 Arial,sans-serif;color:#000;margin:0}h1{font-size:16pt;margin:0 0 1mm}h2{font-size:11.5pt;margin:5.5mm 0 1.5mm;break-after:avoid}p{margin:0 0 2mm}
table{border-collapse:collapse;width:100%;margin:0 0 2.5mm;font-size:9pt}th,td{border:.6px solid #888;padding:.9mm 1.6mm;text-align:left;vertical-align:top}th{background:#eee}tr{break-inside:avoid}
ul,ol{margin:0 0 2mm;padding-left:5.5mm}li{margin-bottom:.8mm;break-inside:avoid}img{display:block;width:72%;margin:2mm auto 1mm}.c{text-align:center;font-size:8.5pt;color:#444}'''
b = ['<h1>Dome A core board, rev A</h1><p>Spec sheet for DFM and routing, 22 Dec 2026. All dimensions in mm. Coordinates match the KiCad file.</p>',
'<p>Solar charger and battery power board. Charges four 4S LiFePO4 packs from solar and powers a Raspberry Pi 5, a Starlink Mini and an AudioMoth recorder. Used outdoors in a sealed box in high humidity.</p>',
'<p>Status: fully routed, DRC clean, not built yet. The handoff you have is from 13 Dec. A few parts, some copper and the CPL changed after that, so ask us for the latest files before you edit the layout or build.</p>',
'<img src="board.png"><p class="c">Top side</p>',
'<h2>1. Functions</h2>', T(['Block', 'Main parts', 'Rating'], [
 ['Solar input', 'J201, F201, Q201', '36 V typical, 52 V max, 7.4 A'],
 ['MPPT charger', 'U101 BQ25756, Q101-Q104, L101', '13.5 / 14.2 V out, 7.64 A max, 250 kHz'],
 ['Over-voltage cutoff', 'U105, Q108, Q109', 'Trips at about 16.5 V'],
 ['4 battery ports', 'J301, J321, J401, J431', '9.2 to 14.6 V, 10 A fuse each'],
 ['Pi supply', 'U1001 TPS56837, L1001', '5.16 V, 5 A, 500 kHz'],
 ['Starlink output', 'U1201 BTG7016A', 'Battery voltage, 5 A, 6.7 A max'],
 ['Monitoring, USB, button', 'U501, U502, U465, U1401', 'Small signals, USB 0.5 A']], (24, 40, 36)),
'<h2>2. PCB</h2>', T(None, [
 ['Size', '206.05 x 149.8, U-shaped, tolerance +/-0.2'], ['Layers / thickness', '6 layers, FR-4, 1.6'], ['Copper', '2 oz outer, 0.5 oz inner'],
 ['Finish', 'ENIG, purple mask (black is OK if purple is slow), white silkscreen'],
 ['Vias', 'Through vias only. Fill and cap all 0.20 and 0.30 holes (POFV). 124 vias are in or touching SMD pads'],
 ['Impedance control', 'Not required'], ['Test', '100% flying probe'], ['Quantity', '10 boards, 5 assembled']], (24, 76)),
T(['Layer', 'Thickness', 'Dielectric below', 'Use'], [
 ['F.Cu', '0.070', '0.2104 prepreg', 'Parts, power, short signals'], ['In1', '0.0152', '0.30 core', 'GND plane'],
 ['In2', '0.0152', '0.3584 prepreg', 'Signals, low-side gate drive'], ['In3', '0.0152', '0.30 core', 'Signals'],
 ['In4', '0.0152', '0.2104 prepreg', 'GND plane'], ['B.Cu', '0.070', '', 'Power, high-side gate drive, signals. No parts']], (12, 15, 24, 49)),
'<h2>3. Design rules</h2>', T(None, [
 ['Min track / space', '0.15 / 0.15'], ['Solar net spacing', '0.6 to power nets. 1.0 to signals, connector pads and test pads, and between PV+ and PV-. 0.15 is allowed at U101 and between solar nets at about the same voltage'],
 ['Copper to edge', '0.5'], ['Hole to hole', '0.5 target, 9 via pairs are 0.415 to 0.499'], ['Component hole ring', '0.254, except J1001 at 0.24'],
 ['Mounting holes', '8 x M3, 3.4 hole, 6.0 pad, no net. Keep a 7.0 circle clear'],
 ['Signal vias (hole / pad)', '0.20 / 0.45 (167). In or near pads: 0.20 / 0.40 (90)'], ['GND, gate drive vias', '0.30 / 0.60 (54)'], ['Power vias', '0.30 / 0.85 (567), at least 1 via per amp']], (24, 76)),
'<h2>4. Power nets</h2><p>Target width is for one 2 oz outer layer, 20 °C rise. Narrowest is the tightest single point on the board now, not counting parallel copper on other layers. * = below target.</p>',
T(['Nets', 'Max V', 'Amps', 'Target', 'Narrowest now'], [
 ['PV_CONN_P, PV_POS, PV_NEG, CHG_VIN', '52', '7.4', '1.6', '1.60'],
 ['CHG_SW1', '52', '8.2 rms', '1.8', '0.50 *'], ['CHG_SW2', '14.6', '8.2 rms', '1.8', '1.80'],
 ['CHG_BUS, CHG_OUT, CHG_LINK, CHG_BAT', '14.6', '8.5', '1.9', '0.80 *, 0.85 *, 1.10 *, 1.65 *'],
 ['P1/P2_CHG_IN, A1/A2_CHG_IN', '14.6', '8.5', '1.9', '1.20 *, 1.80 *'],
 ['CHG_OVP_MID, all _DC_MID', '14.6', '8.5', '1.9', '2.15 or more'],
 ['BATA1_P, BATA2_P', '14.6', '11.1', '2.7', '3.0 or more'], ['P1_PORT, P2_PORT', '14.6', '12.6', '3.2', '3.0 or more'],
 ['PK_A1, P2_PK', '14.6', '12.6', '3.2', '0.40 *'], ['PK_A2, P1_PK', '14.6', '12.6', '3.2', '0.55 *'],
 ['BAT_BANK, VBAT_SYS', '14.6', '12.6', '3.2 (or 2.0 top + 2.0 bottom)', '1.00 *, 0.80 *'],
 ['PI_SW', '14.6', '9.8 limit', '2.3', '0.40 *'], ['PI_5V_BUCK, +5V_PI, PI_5V_ANODE', '5.25', '5, 9.8 limit', '2.3', '2.00 *, 1.50 *, 2.65'],
 ['SL_VIN, SL_OUT', '14.6', '6.7', '1.4', '1.45'], ['AM_VBUS', '5.25', '0.57', '0.3', '0.40']], (36, 9, 14, 18, 23)),
'<h2>5. Routing notes</h2>', U(['Keep In1 and In4 as solid GND, no tracks.',
 'Charger follows the TI BQ25756 EVM layout. Keep the Q101/Q102 and Q103/Q104 loops tight to their ceramic caps.',
 'Gate drives 0.5 wide. Run each high-side gate next to its switch-node return, away from the low-side gates.',
 'Kelvin sense pairs: R101, R102 to U101. R501 to U501. R317, R337, R423, R453 to U502. Keep them away from CHG_SW1, CHG_SW2 and PI_SW.',
 'Keep feedback tracks (FB, ACUV, ACOV) away from switch nodes.',
 'U1001: input caps right at pins 8 and 9. Buck output to J1001 max 2 mΩ each way.',
 'Keep thermal vias and copper at Q101-Q104, U101, U1001 and U1201, including the U1201 copper on In2, In3 and B.Cu.',
 'USB (AM_DP, AM_DM): short, together, on F.Cu.']),
'<h2>6. Connectors and mechanical</h2>', T(['Ref', 'Part', 'Use', 'x, y'], [
 ['J201', 'Molex 39-30-1060', 'Solar. 1 = PV-, 3 = PV+', '210.6, 126.9'],
 ['J301<br>J321', 'Molex 39-30-1040', 'Packs A1, A2. 1 = GND, 3 = +', '96.21, 89.68<br>75.61, 89.68'],
 ['J401<br>J431', 'Molex 39-30-1020', 'Docks R, L. 1 = GND, 2 = +', '135.25, 92.6<br>66.2, 92.6'],
 ['J1001', 'Molex 43045-2000', 'Raspberry Pi', '49.08, 130.42'], ['J1201', 'JST B2PS-VH', 'Starlink. 1 = GND, 2 = +', '113.84, 89.8'],
 ['J1401<br>J1402<br>J1701', 'JST GH 5 / 7 / 6-pin', 'AudioMoth, Pi USB, button', '37.1, 112.3<br>52.65, 112.3<br>43.16, 32.3'],
 ['J101, J102<br>J402, J432', 'JST GH 2-pin', 'Temperature sensors', '85.93, 98.45 and 85.93, 105.7<br>142.7, 82.8 and 54.0, 101.73'],
 ['F301, F321<br>F401, F431', 'XFCN XF-508P-B-B', '10 A MINI blade fuses', '91.51, 80.85 and 70.91, 80.1<br>124.7, 80.85 and 47.71, 80.85']], (15, 24, 29, 32)),
'<p>M3 holes: (24.5, 32.75) (221.5, 32.75) (85.8, 89.0) (160.2, 89.0) (24.5, 165.5) (51.5, 165.5) (194.5, 165.5) (221.5, 165.5)</p>'
'<p>Height above board: 17.1 max to the lid. Fuses are about 16.3 or more, input caps 12.0. Below board: 3.5, no parts.</p>',
T(['Do not change without asking', 'OK to change, send us a list'], [[
 'Outline and mounting holes<br>Connector and fuse positions<br>Schematic, part numbers, pinouts<br>Solar spacing<br>GND planes<br>All parts on top',
 'Tracks, vias, pours<br>Small R and C positions, if closer to their pins<br>Thermal relief on through-hole pins, if it still carries the current<br>Mask, paste, silkscreen<br>Rails and panel']], (50, 50)),
'<h2>7. Assembly</h2>', U(['Top side only. 363 parts, 153 BOM lines, all with LCSC numbers. 20 parts are DNP.',
 'Finest pitch 0.5, smallest passive 0402. 3 fiducials.',
 'Through-hole: J201, J301, J321, J401, J431, J1001, J1201, JP1001, F301, F321, F401, F431. Power pins connect solid to 2 oz copper, so preheat and check barrel fill.',
 'Needs rails (24 parts are under 2.5 from the edge). Mouse bites, not V-cut.', 'Bake C1403, U1201 and U502 (MSL 3).',
 'Check rotations in the preview. D1201 is numbered backwards in the JLC library but its rotation is correct.']),
'<h2>8. Known issues, please check</h2>', '<ol>%s</ol>' % ''.join('<li>%s</li>' % x for x in [
 'Narrow copper on PK_A1, P2_PK, PK_A2, P1_PK, CHG_BUS, BAT_BANK and VBAT_SYS (section 4). Widen where possible.',
 'CHG_SW1 is 0.50 at the Q101 gate pad. PI_SW is 0.40 at U1001 pin 6.',
 'Some charger parts are far from U101: R107, R108, R109, C116, C117, C131 (9 to 15) and R127 (31).',
 'Pack A1 temperature parts are 30 to 39 from U104: R119, R120, R140, R141, D105, D106.',
 'U106 pad gap is 0.15, so no mask between pads. Check for bridges on pins 1-2 and 7-8.',
 '0.15 / 0.15 on 2 oz and the 0.24 ring on J1001 are at or past JLC\'s limits. Tell us if your fab can\'t do them.',
 'L1001 is fine at 5 A, but is estimated at 134 °C at the 9.8 A limit in a 70 °C box (rated 125 °C).',
 'No teardrops. 39 labels are 0.8 high (JLC minimum is 1.0).']),
'<h2>9. What we need back</h2>', U(['DFM list: issue, location, must fix or optional.', 'If the layout changes: KiCad 10 project passing DRC with our rules file, plus new Gerbers, drill, BOM and CPL.', 'List of moved parts. Ask before swapping any part.'])]
open(W + '/s.html', 'w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Dome A core board spec sheet</title><style>%s</style></head><body>%s</body></html>' % (css, ''.join(b)))
subprocess.run([CH, '--headless', '--disable-gpu', '--no-pdf-header-footer', '--print-to-pdf=' + OUT, url(W + '/s.html')], check=True, capture_output=True)
