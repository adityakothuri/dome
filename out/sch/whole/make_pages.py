"""Close-out (9 Dec 2026): draws page 1 (root block diagram + contents) and page 2 (power tree) as graphics + text only.
No symbol, no label, no wire: neither page changes the netlist. Numbers: state/intent (_shared.yaml, block files) and the
per-sheet notes built from state/calcs (sources named in the page-2 table). Usage: make_pages.py (KiCad closed).
Idempotent: page 2 is rewritten from its header; on the root, sheet positions are set and the old graphics replaced."""
import re
import textwrap
import uuid

import yaml

P = '/Users/sandhyakothuri/dome-a-pcb/kicad/dome-a-core/'
SHEETS = yaml.safe_load(open('/Users/sandhyakothuri/dome-a-pcb/state/schematic/sheets.yaml'))['sheets']
G = 1.27


def u():
    return str(uuid.uuid4())


def text(s, x, y, size=1.27, bold=False):
    s = s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    b = ' (bold yes)' if bold else ''
    return (f'\t(text "{s}"\n\t\t(exclude_from_sim no)\n\t\t(at {x:.2f} {y:.2f} 0)\n\t\t(effects\n\t\t\t(font\n'
            f'\t\t\t\t(size {size} {size}){b}\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "{u()}")\n\t)\n')


def line(pts, w=0.254, dash=False):
    xy = ' '.join(f'(xy {x:.2f} {y:.2f})' for x, y in pts)
    t = 'dash' if dash else 'default'
    return f'\t(polyline\n\t\t(pts {xy})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type {t})\n\t\t)\n\t\t(uuid "{u()}")\n\t)\n'


def arrow(x0, y0, x1, y1, w=0.254):
    """Straight arrow, horizontal or vertical, head at (x1, y1)."""
    out = line([(x0, y0), (x1, y1)], w)
    h = 1.27
    if y0 == y1:
        s = 1 if x1 > x0 else -1
        out += line([(x1 - s * h, y1 - h / 2), (x1, y1), (x1 - s * h, y1 + h / 2)], w)
    else:
        s = 1 if y1 > y0 else -1
        out += line([(x1 - h / 2, y1 - s * h), (x1, y1), (x1 + h / 2, y1 - s * h)], w)
    return out


def block_text(lines, x, y_first, size=1.27):
    """Multi-line text; KiCad anchors the LAST line's baseline (justify left bottom). Returns that baseline."""
    pitch = 1.6 * size
    last = y_first + (len(lines) - 1) * pitch
    return text('\n'.join(lines), x, last, size), last


# ---------------------------------------------------------------- page 2: power tree
ROWS = [  # rail (indent = tree level), source -> load, V, max A, enable, default with no Pi
    ('PV_POS', 'J201 PV string -> F201 10 A fuse -> Q201 reverse-polarity FET (PV_NEG) -> R101 -> CHG_VIN -> U101 BQ25756 input (sheets 03, 04)',
     '44 V typ, 51.64 V cold Voc (52 V design); 87.1 V typed (TVS clamp)', '7.4 A design (U101 input limit 6.71 / 6.99 / 7.27 A, RILIM 7.15 k; Isc about 6 A ASSUMED)',
     'sunlight; Q201 gate self-biased from PV+ (R201 / R202)', 'ON in daylight, OFF at night'),
    ('  CHG_REGN', 'U101 REGN internal LDO -> CHG_DRV_SUP gate drive, TS dividers, A1 / A2 EN pull-ups R177 / R178 (sheets 05, 06, 08, 09)',
     '4.8 to 5.2 V', '0.07 A', 'U101 VAC valid (ACUV / ACOV window, sheet 04)', 'ON whenever PV is valid'),
    ('  CHG_BAT', 'U101 4-switch buck-boost Q101 to Q104 / L101 -> CHG_OUT -> R102 5 mohm -> CHG_BAT -> JP101 (sheets 05, 06)',
     '13.48 V hold / 14.2 V absorb (FB divider + Q105); 26.0 V typed', '8.5 A typed; ICHG ceiling 2.30 A (no line high) / 6.17 A (A pair) / 7.64 A (dock line) (sheet 07)',
     'CE low via JP102 fitted (R122); CHG_VABS = Pi GPIO24 (absorb)', 'charging ON (host-less), 13.48 V hold, 2.30 A ceiling'),
    ('    CHG_BUS', 'JP101 -> CHG_LINK -> U105 LM74800 OV barrier Q108 / Q109 -> CHG_BUS -> 4 charge-path shunts (sheet 10)',
     'as CHG_BAT; barrier opens 15.98 to 17.01 V; 26.0 V typed', '8.5 A typed (same current as CHG_BAT)', 'U105 EN from VS via R173 (self-enabling)', 'ON while charging, dead at night'),
    ('      A1 / A2_CHG_IN', 'CHG_BUS -> R317 / R337 5 mohm (U502 CH1 / CH2) -> Dc U304 / U324 LM74800 -> PK_A1 / PK_A2 (sheets 11, 12)',
     'pack 9.2 to 14.6 V; 26.0 V typed', '8.5 A typed', 'A1 / A2_CHG_EN: NTC window 0.9 to 44.6 C (U104 / U102 on REGN)', 'ON if that pack NTC is in window'),
    ('      P1 / P2_CHG_IN', 'CHG_BUS -> R423 / R453 5 mohm (U502 CH3 / CH4) -> Dc U407 / U437 LM74800 -> P1_PK / P2_PK (sheets 13, 14)',
     'pack 9.2 to 14.6 V; 26.0 V typed', '8.5 A typed', 'P1 / P2_CHG_EN = Pi GPIO17 / GPIO27', 'OFF (R429 / R459 2.7 k pull-down)'),
    ('BAT_BANK', 'packs A1, A2 (J301 / J321 via F301 / F321) and wings P1, P2 (J401 / J431 via F401 / F431) -> pack nodes -> Dd ideal-diode pairs -> BAT_BANK (sheets 11 to 15)',
     '9.2 to 14.6 V; 26.0 V clamp (D301 SMDJ16A)', '12.6 A design = dish 6.7 + Pi buck 5.84 + 0.05 A', 'each Dd EN from its own pack node', 'ON whenever any pack is in'),
    ('  VBAT_SYS', 'BAT_BANK -> R501 1 mohm Kelvin shunt (U501 INA237) -> VBAT_SYS -> Pi buck U1001, Starlink switch U1201, CE divider (sheet 15)',
     '9.2 to 14.6 V; 26.0 V clamp', '12.6 A', 'none (always connected)', 'ON'),
    ('    +5V_PI', 'VBAT_SYS -> U1001 TPS56837 buck -> U1002 / Q1001 ideal diode -> J1001.19 / .20 Pi harness; U1401 AudioMoth switch (sheet 16)',
     '5.071 / 5.158 / 5.245 V buck; 4.88 V worst at the Pi at 5 A', '9.8 A at the U1001 valley limit (Pi 5 A); buck input 5.84 A', 'U1001 EN: hardware UV cut, on 11.85 V up / off 10.44 V down', 'ON above 11.85 V (Pi boots)'),
    ('      AM_VBUS', '+5V_PI -> U1401 TPS2553 -> J1401 AudioMoth USB (sheet 18)',
     '5.3 V typed', '0.448 / 0.502 / 0.562 A limit (R1401 52.3 k); typed 0.57 A', 'AM_EN = Pi GPIO23', 'OFF (R1402 pull-down)'),
    ('    SL_VIN / SL_OUT', 'VBAT_SYS -> U1201 BTG7016A high-side switch -> SL_VIN -> JP1201 1 mohm -> SL_OUT -> J1201 Starlink Mini (sheet 17)',
     'VBAT_SYS level; 26.0 V typed', '5.0 A design, 6.7 A I2t curve, fast trip 8.6 to 20.0 A latched', 'SL_SW_EN = Pi GPIO12 (IN and DEN)', 'OFF (R1211 pull-down; IN 0.24 V)'),
    ('PI_3V3', "Pi 5's own 3.3 V -> J1001.11 -> U501, U502, U465, wing NTC pull-ups, button LED R1701, SL_IMON clamp (sheets 15, 16, 17, 18)",
     '3.3 V', '0.05 A ASSUMED', 'the Pi', 'OFF with the Pi off (or halted with POWER_OFF_ON_HALT=1)'),
    ('GND', 'one net, star point at the hub; PWR_FLAG at J301.1 (pack A1 negative, sheet 11)',
     '0 V', '12.6 A return', '-', '-'),
]
COLS = [('RAIL (tree)', 34), ('SOURCE -> LOAD (sheets)', 118), ('VOLTAGE', 62), ('MAX CURRENT', 70), ('ENABLE', 56), ('DEFAULT, NO PI', 50)]
X0 = 15.24
TS = 1.524  # table text size
CH = 1.42   # mm per character at 1.524 mm stroke text (wrap budget; 1.0 at 1.27 overflowed on the first render)


def page2():
    src = open(P + '02_power_tree.kicad_sch').read()
    head = src[:src.index('\t(lib_symbols)')] + '\t(lib_symbols)\n'
    body = ''
    t, y = block_text(['POWER TREE: every rail, source -> load (page 2). No symbols on this page: it is a reading aid; the netlist is on pages 3 to 18.',
                       'Numbers: state/intent/_shared.yaml and block files (v = typed max, i = design current), U101 limits sheet 06 note 8 (charger_bq25756.md), ICHG ceilings sheet 07 / 10 (ichg_hw_ceiling.md),',
                       'Pi rail sheet 16 (pi_rail.md, pi_uv_cut.md), Starlink sheet 17 (starlink_hss.md, starlink_direct.md), AudioMoth sheet 18 (tps2553.md 8). Indent = fed from the row above it.'],
                      X0, 25.4, 1.524)
    body += t
    y = last_y = y + 6.35
    xs = [X0]
    for _, w in COLS:
        xs.append(xs[-1] + w)
    # header row
    for (name, _), x in zip(COLS, xs):
        body += text(name, x + 1.27, y, TS, bold=True)
    y += 1.27
    body += line([(X0, y), (xs[-1], y)], 0.254)
    top = y - 4.0
    for r in ROWS:
        cells = []
        for i, ((_, w), c) in enumerate(zip(COLS, r)):
            if i == 0:
                ind = len(c) - len(c.lstrip(' '))
                cells.append([' ' * ind + c.strip()])
            else:
                cells.append(textwrap.wrap(c, int((w - 4.0) / CH)))
        n = max(len(c) for c in cells)
        yf = y + 3.05
        for c, x in zip(cells, xs):
            t, _ = block_text(c, x + 1.27, yf, TS)
            body += t
        y = yf + (n - 1) * 1.6 * TS + 1.27
        y = round(y / G + 0.4999) * G
        body += line([(X0, y), (xs[-1], y)], 0.1524)
    for x in xs:
        body += line([(x, top), (x, y)], 0.1524)
    body += line([(X0, top), (xs[-1], top)], 0.1524)
    t, _ = block_text(['NOTES: "typed" = the net class limit in the intent (TVS clamp / worst case), not a running value. No Pi = Pi absent, off or booting: every Pi-driven enable is held low by its own board pull-down,',
                       'so only PV -> charger -> A packs (inside their NTC window) -> BAT_BANK -> VBAT_SYS -> +5V_PI runs by hardware. Dock (wing) charging, Starlink, AudioMoth and the absorb voltage need the Pi.'],
                      X0, y + 6.35, TS)
    body += t
    open(P + '02_power_tree.kicad_sch', 'w').write(head + body + '\t(embedded_fonts no)\n)\n')
    print('page 2: table ends at y', round(y, 2))


# ---------------------------------------------------------------- page 1: root block diagram
W, H = 45.72, 15.24
CX = [12.7 + i * 66.04 for i in range(6)]
RY = [38.1 + i * 22.86 for i in range(6)]
POS = {'03_pv_input': (0, 0), '02_power_tree': (0, 4),
       '04_charger_input': (1, 0), '05_charger_bridge': (1, 1), '06_charger_output': (1, 2), '07_charger_ichg': (1, 3),
       '08_charger_ts_a1': (1, 4), '09_charger_ts_a2': (1, 5),
       '10_charge_ovp': (2, 2),
       '11_pack_a1': (3, 0), '12_pack_a2': (3, 1), '13_dock_r': (3, 2), '14_dock_l': (3, 3),
       '15_bank_monitor': (4, 1),
       '16_pi_supply': (5, 0), '18_audiomoth_ui': (5, 1), '17_starlink': (5, 2)}
CAPTION = {'02_power_tree': 'every rail: V, A, enable', '03_pv_input': 'J201, F201, Q201, TVS', '04_charger_input': 'U101 A: VAC, ACP / ACN, bulk',
           '05_charger_bridge': 'U101 B: Q101-Q104, L101', '06_charger_output': 'U101 C: SRP / SRN, FB, CE, I2C',
           '07_charger_ichg': 'ICHG ceiling 2.30 / 6.17 / 7.64 A', '08_charger_ts_a1': 'A1 NTC window U104, TS',
           '09_charger_ts_a2': 'A2 NTC window U102', '10_charge_ovp': 'U105 OV barrier 16.5 V',
           '11_pack_a1': 'J301 F301, Dc / Dd pair', '12_pack_a2': 'J321 F321, Dc / Dd pair', '13_dock_r': 'wing 1 J401 F401, NTC',
           '14_dock_l': 'wing 2 J431 F431, NTC', '15_bank_monitor': 'R501, INA237, PAC1954, ADS1115',
           '16_pi_supply': 'U1001 buck, ideal diode, J1001', '17_starlink': 'U1201 BTG7016A, J1201', '18_audiomoth_ui': 'U1401 TPS2553, button / LED'}


def page1():
    src = open(P + 'dome-a-core.kicad_sch').read()
    end = src.index('\t(sheet_instances')
    pre = src[:end]
    # drop graphics from an earlier run (text / polyline at top level)
    pre = re.sub(r'\t\((text|polyline)\b.*?\n\t\)\n', '', pre, flags=re.S)
    blocks = pre.split('\n\t(sheet\n')
    out = [blocks[0]]
    for b in blocks[1:]:
        name = re.search(r'\(property "Sheetname" "([^"]+)"', b).group(1)
        c, r = POS[name]
        x, y = CX[c], RY[r]
        b = re.sub(r'^\t\t\(at [\d.]+ [\d.]+\)\n\t\t\(size [\d.]+ [\d.]+\)',
                   f'\t\t(at {x:.2f} {y:.2f})\n\t\t(size {W} {H})', b, count=1)
        b = re.sub(r'(\(property "Sheetname" "[^"]+"\n\t\t\t\(at )[\d.]+ [\d.]+',
                   lambda m: f'{m.group(1)}{x:.2f} {y - 0.7112:.4f}', b, count=1)
        b = re.sub(r'(\(property "Sheetfile" "[^"]+"\n\t\t\t\(at )[\d.]+ [\d.]+',
                   lambda m: f'{m.group(1)}{x:.2f} {y + H + 0.9042:.4f}', b, count=1)
        out.append(b)
    pre = '\n\t(sheet\n'.join(out)
    g = ''
    mid = lambda r: RY[r] + H / 2
    right = lambda c: CX[c] + W
    for name, (c, r) in POS.items():
        pg = next(s['page'] for s in SHEETS if s['file'] == name)
        g += text(f'p.{pg}: {CAPTION[name]}', CX[c] + 1.27, RY[r] + 5.08, 1.27)
    lab = lambda s, x, y: text(s, x, y, 1.016)
    # PV -> charger
    g += arrow(right(0), mid(0), CX[1], mid(0), 0.4)
    g += lab('PV_POS', right(0) + 1.27, mid(0) - 3.3) + lab('52 V / 7.4 A', right(0) + 1.27, mid(0) - 1.0)
    # charger group frame
    fx0, fy0, fx1, fy1 = CX[1] - 2.54, RY[0] - 6.35, right(1) + 2.54, RY[5] + H + 5.08
    g += line([(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1), (fx0, fy0)], 0.1524, dash=True)
    g += text('CHARGER U101 BQ25756 (B1), pages 4 to 9', fx0 + 1.27, fy0 - 1.27, 1.27, bold=True)
    # charger -> OVP
    g += arrow(fx1, mid(2), CX[2], mid(2), 0.4)
    g += lab('CHG_BAT', fx1 + 1.27, mid(2) - 3.3) + lab('14.2 V / 8.5 A', fx1 + 1.27, mid(2) - 1.0)
    # OVP -> 4 charge paths
    bx = right(2) + 12.7
    g += line([(right(2), mid(2)), (bx, mid(2))], 0.4)
    g += line([(bx, mid(0)), (bx, mid(3))], 0.4)
    for r in range(4):
        g += arrow(bx, mid(r), CX[3], mid(r), 0.4)
    g += lab('CHG_BUS', right(2) + 1.27, mid(2) - 3.3) + lab('8.5 A', right(2) + 1.27, mid(2) - 1.0)
    # packs -> bank monitor
    cx = right(3) + 5.08
    for r in range(4):
        g += line([(right(3), mid(r)), (cx, mid(r))], 0.4)
    g += line([(cx, mid(0)), (cx, mid(3))], 0.4)
    g += arrow(cx, mid(1), CX[4], mid(1), 0.4)
    g += lab('BAT_BANK', cx + 1.27, mid(1) - 5.6) + lab('14.6 V', cx + 1.27, mid(1) - 3.3) + lab('12.6 A', cx + 1.27, mid(1) - 1.0)
    g += lab('packs + wings', right(3) + 1.0, mid(3) + 3.3)
    # bank -> loads
    vx = right(4) + 12.7
    g += line([(right(4), mid(1)), (vx, mid(1))], 0.4)
    g += line([(vx, mid(0)), (vx, mid(2))], 0.4)
    g += arrow(vx, mid(0), CX[5], mid(0), 0.4)
    g += arrow(vx, mid(2), CX[5], mid(2), 0.4)
    g += lab('VBAT_SYS', right(4) + 1.27, mid(1) - 3.3) + lab('12.6 A', right(4) + 1.27, mid(1) - 1.0)
    g += lab('5.84 A', vx + 1.27, mid(0) - 1.0) + lab('6.7 A', vx + 1.27, mid(2) - 1.0)
    # +5V_PI 16 -> 18
    ax = CX[5] + W / 2
    g += arrow(ax, RY[0] + H + 3.81, ax, RY[1], 0.4)
    g += lab('+5V_PI 9.8 A (AudioMoth 0.57 A)', ax + 1.27, RY[1] - 2.0)
    g += text('LOADS: Pi 5, Starlink Mini, AudioMoth', CX[5], RY[0] - 6.35, 1.27, bold=True)
    g += text('PV IN', CX[0], RY[0] - 6.35, 1.27, bold=True)
    g += text('BATTERIES (B3, B4)', CX[3], RY[0] - 6.35, 1.27, bold=True)
    # contents
    yc = 196.85
    g += text('DOME A CORE BOARD: block diagram, power flows left to right (PV in -> charger -> packs -> bank -> loads). Arrows: rail, highest running V / design A (state/intent/_shared.yaml; typed clamp levels on page 2).',
              12.7, yc - 8.89, 1.27)
    g += text('Control (Pi GPIO / I2C through J1001, page 16) is not drawn here: the enables and their no-Pi defaults are on page 2. Open a box for its page.', 12.7, yc - 6.35, 1.27)
    g += text('CONTENTS', 12.7, yc, 1.524, bold=True)
    rows = [(1, 'dome-a-core', 'Block diagram and contents (this page)')] + [(s['page'], s['file'], s['title']) for s in SHEETS]
    for i, (pg, f, ti) in enumerate(rows):
        col, k = divmod(i, 9)
        x = 12.7 + col * 140.97
        y = yc + 3.81 + k * 2.54
        g += text(f'{pg}', x, y) + text(f, x + 6.35, y) + text(ti if len(ti) < 92 else ti[:89] + '...', x + 33.02, y)
    open(P + 'dome-a-core.kicad_sch', 'w').write(pre + g + src[end:])
    print('page 1 written')


page2()
page1()
