#!/usr/bin/env python3
"""Calcs for block B7 (I2C, USB to the AudioMoth, UI, other rails), harsh audit 18 Dec 2026.

Run:  timeout 300 python3 audit/tools/calcs_B7.py     (from ~/dome-a-pcb)
Reads (read-only): audit/raw/i2c_map.csv, audit/raw/netlist.xml (via audit/blocks text),
kicad/dome-a-core/dome-a-core.kicad_pcb.  Prints every input with its source, the equation, the result.
Every line of output is numbered [Cnn] so the review can cite it.
Datasheet citations: refs/datasheets/<file>.pdf p.N (page = PDF page, from the txt page markers).
ASSUMED = not on file; UNVERIFIED = no datasheet number available.
"""
import csv, math, re, collections, os

ROOT = os.path.expanduser('~/dome-a-pcb')
PCB = os.path.join(ROOT, 'kicad/dome-a-core/dome-a-core.kicad_pcb')
n_out = [0]


def out(msg):
    n_out[0] += 1
    print('[C%02d] %s' % (n_out[0], msg))


def hdr(t):
    print('\n==== %s ====' % t)

# ---------------------------------------------------------------------------
hdr('1. I2C address map, bus A (Pi GPIO2/3) and the U106 A-side segment')
# Strap nets from audit/raw/i2c_map.csv; address tables from the datasheets.
straps = {}
with open(os.path.join(ROOT, 'audit/raw/i2c_map.csv')) as f:
    for row in csv.reader(f):
        if len(row) > 6 and row[1] in ('U465', 'U501', 'U502'):
            straps[row[1]] = row[6]
out('strap nets from i2c_map.csv: %s' % straps)
ads_tab = {'GND': 0b1001000}                      # ads1115.pdf p.20 Table 7-2
ina_tab = {('GND', 'GND'): 0b1000000}             # ina237.pdf p.18 Table 7-2
pac_tab = {'GND': 0b0010000}                      # pac195x.pdf p.34 Table 6-1, '0 (GND)'
bq_addr = 0x6B                                    # bq25756.pdf p.35 '1101 011 (0x6B) by default'
amap = collections.OrderedDict()
amap['U465 ADS1115 (ADDR=%s) ads1115.pdf p.20 T7-2' % straps['U465'].split('=')[1]] = ads_tab[straps['U465'].split('=')[1]]
a1 = re.search(r'A1=(\w+)', straps['U501']).group(1); a0 = re.search(r'A0=(\w+)', straps['U501']).group(1)
amap['U501 INA237 (A1=%s, A0=%s) ina237.pdf p.18 T7-2' % (a1, a0)] = ina_tab[(a1, a0)]
amap['U502 PAC1954 (ADDRSEL=%s) pac195x.pdf p.34 T6-1' % straps['U502'].split('=')[1]] = pac_tab[straps['U502'].split('=')[1]]
amap['U101 BQ25756 behind U106 (fixed) bq25756.pdf p.35'] = bq_addr
for k, v in amap.items():
    out('  0x%02X  %s' % (v, k))
vals = list(amap.values())
out('collision check: %d devices, %d distinct addresses -> %s' % (len(vals), len(set(vals)),
    'NO COLLISION' if len(vals) == len(set(vals)) else 'COLLISION'))
out('Pi side: i2c_arm = rp1 i2c1 on GPIO2/3, clock-frequency 100000, no child nodes '
    '(refs/web/rpi/linux_rpi-6.12.y_bcm2712-rpi.dtsi lines 427-432). Pi-board dts not on file: UNVERIFIED that '
    'no Pi-5-board device sits on GPIO2/3.')
out('reserved 7-bit ranges 0x00-0x07 / 0x78-0x7F: none used (all four are 0x10..0x6B)')

# ---------------------------------------------------------------------------
hdr('2. Bus A (B side of U106) pull-up, sink current and logic levels')
VPI_nom, VPI_max = 3.3, 3.3 * 1.05      # Pi 3.3 V; +5 % ASSUMED (no Pi 5 3V3 tolerance on file)
RPU = 1800.0                            # rpi5_docs_gpio_header.txt line 99 'fixed 1.8 kOhm'
RPU_min = RPU * 0.95                    # 5 % ASSUMED tolerance (not published)
I_sink = VPI_max / RPU_min
out('Pi pull-up 1.8 k (rpi5_docs_gpio_header.txt l.99); I_sink worst = %.3f V / %.0f ohm = %.2f mA '
    '(3.465 V, -5 %% ASSUMED)' % (VPI_max, RPU_min, I_sink * 1e3))
out('device VOL rows: INA237 0.4 V @3 mA (ina237.pdf p.6), ADS1115 0.4 V @3 mA (ads1115.pdf p.5), '
    'PAC1954 0.4 V (pac195x.pdf p.7), RP1 0.4 V max, current not stated (rpi5_cm5_datasheet.pdf p.26 Table 8) '
    '-> I_sink %.2f mA < 3 mA: VOL rows apply' % (I_sink * 1e3))
# Ground offset Pi GND vs board GND (Pi return current through the J1001 harness)
rho20, alpha = 1.724e-8, 0.00393       # copper resistivity / tempco (physics constants)
d22 = 0.127e-3 * 92 ** ((36 - 22) / 39.0)   # AWG definition
A22 = math.pi * d22 ** 2 / 4
L_h = 0.100                            # HARNESS.md: 100 mm max
T_box = 70.0                           # box air used by the designer (sheet 18 note 7)
R_wire = rho20 * (1 + alpha * (T_box - 20)) * L_h / A22
R_mf = 0.020                           # Micro-Fit LLCR 10 mohm initial, 20 mohm max after tests (molex_ps-43045 p.12-13)
R_pi_end = 0.020                       # Pi-end C-Grid III crimp + header pin: ASSUMED 20 mohm (no spec on file)
n_gnd = 6                              # J1001 GND circuits 4,5,8,9,18,19
R_path = (R_wire + R_mf + R_pi_end) / n_gnd
I_pi = 5.0                             # Pi rail design current (FACTS F9)
V_off = I_pi * R_path
out('22 AWG d = %.3f mm, A = %.3f mm2 (AWG formula); wire 100 mm at 70 C = %.2f mohm; + Micro-Fit 20 mohm '
    '(PS-43045 p.13) + Pi end 20 mohm ASSUMED; 6 circuits in parallel = %.2f mohm' %
    (d22 * 1e3, A22 * 1e6, R_wire * 1e3, R_path * 1e3))
out('ground offset at 5 A Pi return: %.0f mV (Pi GND above board GND)' % (V_off * 1e3))
VOL_pi = 0.40
V_pi_low_at_board = VOL_pi + V_off
out('Pi-driven low as seen by board devices = Pi VOL 0.40 V max + %.0f mV = %.3f V' % (V_off * 1e3, V_pi_low_at_board))
checks = [
    ('INA237 U501 VIL max 0.4 V (ina237.pdf p.6)', 0.40),
    ('TCA9517A U106 B-side VILC 0.45 V TYP only (tca9517a.pdf p.7 / p.14)', 0.45),
    ('PAC1954 U502 VIL max 0.8 V (pac195x.pdf p.7)', 0.80),
    ('ADS1115 U465 VIL max 0.3*VDD = %.2f V (ads1115.pdf p.5)' % (0.3 * 3.3), 0.3 * 3.3),
]
for name, vil in checks:
    m = vil - V_pi_low_at_board
    out('  Pi low %.3f V vs %s: margin %+.0f mV -> %s' % (V_pi_low_at_board, name, m * 1e3,
                                                          'OK' if m > 0.05 else ('NO GUARANTEED MARGIN' if m >= 0 else 'VIOLATED ON PAPER')))
m0 = 0.40 - VOL_pi
out('  even with zero ground offset: Pi VOL 0.40 V max vs INA237 VIL 0.40 V max -> margin %+.0f mV' % (m0 * 1e3))
# U106 buffered low on bus A
VOL_b = (0.45, 0.52, 0.60)  # tca9517a.pdf p.7
for name, vil in [('INA237 VIL 0.4', 0.40), ('PAC1954 VIL 0.8', 0.80), ('ADS1115 VIL 0.99', 0.99), ('RP1 VIL 0.8 (cm5 p.26)', 0.80)]:
    out('  U106 B-side buffered low %.2f/%.2f/%.2f V (tca9517a p.7) + board->Pi offset seen by Pi %s: worst %.2f V vs %s -> %s' %
        (VOL_b[0], VOL_b[1], VOL_b[2], '(-%.0f mV)' % (V_off * 1e3) if 'RP1' in name else '',
         VOL_b[2] - (V_off if 'RP1' in name else 0), name,
         'OK' if VOL_b[2] - (V_off if 'RP1' in name else 0) < vil else 'NOT RECOGNISED AS LOW'))

# ---------------------------------------------------------------------------
hdr('3. Bus capacitance and rise time (bus A and the U106 A side)')


def sblocks(s, tag):
    i = 0
    while True:
        j = s.find('\t(' + tag, i)
        if j < 0:
            break
        k = j + 1; d = 0
        while True:
            c = s[k]
            if c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
            k += 1
        yield s[j + 1:k + 1]
        i = k


S = open(PCB).read()
segs = collections.defaultdict(list)
for b in sblocks(S, 'segment'):
    m = re.search(r'\(net "([^"]*)"\)', b)
    if not m:
        continue
    st = tuple(float(x) for x in re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', b).groups())
    en = tuple(float(x) for x in re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', b).groups())
    w = float(re.search(r'\(width ([\d.]+)\)', b).group(1))
    L = re.search(r'\(layer "([^"]+)"\)', b).group(1)
    segs[m.group(1)].append((L, w, st, en))
vias = collections.Counter()
for b in sblocks(S, 'via'):
    m = re.search(r'\(net "([^"]*)"\)', b)
    if m:
        vias[m.group(1)] += 1
# stackup from the .kicad_pcb (lines 47-127): F.Cu 0.07, pp 0.2104 er4.4, In1, core 0.3 er4.6, In2, pp 0.3584 er4.4, In3, core 0.3, In4, pp 0.2104, B.Cu 0.07
h_out, er_out, t_out = 0.2104, 4.4, 0.07
t_in = 0.0152
c0 = 299.792458  # mm/ns


def z_ms(w, h, er, t):   # IPC-2141 surface microstrip (approximation, mask ignored)
    return 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))


def eeff_ms(er):         # IPC-2141 approximation
    return 0.475 * er + 0.67


def z_sl(w, b, er, t):   # IPC-2141 symmetric stripline
    return 60.0 / math.sqrt(er) * math.log(4 * b / (0.67 * math.pi * (0.8 * w + t)))


w = 0.15
Zms = z_ms(w, h_out, er_out, t_out); C_ms = math.sqrt(eeff_ms(er_out)) / (c0 * Zms) * 1e3  # pF/mm
b_in = 0.3 + t_in + 0.3584 + t_in + 0.3   # In1..In4 planes (In2/In3 have no planes)
Zsl = z_sl(w, b_in, 4.5, t_in); C_sl = math.sqrt(4.5) / (c0 * Zsl) * 1e3
out('0.15 mm outer microstrip: Z0 %.1f ohm, C %.3f pF/mm; inner (In1..In4 planes, b %.3f mm) Z0 %.1f ohm, C %.3f pF/mm '
    '(IPC-2141 approximations; +30 %% margin applied below)' % (Zms, C_ms, b_in, Zsl, C_sl))
C_dev = {'U106 B pin CIO 13 pF max (tca9517a.pdf p.7)': 13.0, 'U501 INA237 pin C UNVERIFIED, 10 pF ASSUMED': 10.0,
         'U465 ADS1115 pin C UNVERIFIED, 10 pF ASSUMED': 10.0, 'U502 PAC1954 pin C UNVERIFIED, 10 pF ASSUMED': 10.0,
         'Pi RP1 pad + Pi board + header ASSUMED': 25.0, 'harness 100 mm ASSUMED 0.1 pF/mm': 10.0,
         'vias ASSUMED 0.5 pF each': 0.0}
tr_req = 300e-9   # fast-mode tR max: ads1115.pdf p.6, ina237.pdf p.7 (bus runs 100 kHz by default)
for net in ('I2C_A_SDA', 'I2C_A_SCL'):
    Lout = sum(math.dist(a, b) for L, ww, a, b in segs[net] if L in ('F.Cu', 'B.Cu'))
    Lin = sum(math.dist(a, b) for L, ww, a, b in segs[net] if L not in ('F.Cu', 'B.Cu'))
    Ctr = (Lout * C_ms + Lin * C_sl) * 1.3
    Cv = vias[net] * 0.5
    Cb = Ctr + Cv + sum(C_dev.values())
    tr = 0.8473 * RPU * Cb * 1e-12   # 30 % to 70 %: t = RC ln(0.7/0.3) = 0.8473 RC
    out('%s: board trace %.0f mm outer + %.0f mm inner -> %.1f pF (+30 %%), %d vias %.1f pF, devices/Pi/harness %.0f pF; '
        'Cb = %.0f pF; tr(30-70 %%) = 0.8473 x 1.8k x Cb = %.0f ns vs 300 ns (fast-mode tR, ads1115 p.6 / ina237 p.7) -> %s' %
        (net, Lout, Lin, Ctr, vias[net], Cv, sum(C_dev.values()), Cb, tr * 1e9, 'OK' if tr < tr_req else 'FAIL'))
    Rmax = tr_req / (0.8473 * Cb * 1e-12)
    Rmin = (VPI_max - 0.4) / 3e-3
    out('   pull-up window for this Cb: Rmin (3 mA at 0.4 V) %.0f ohm, Rmax (300 ns) %.0f ohm; 1.8 k inside -> %s' %
        (Rmin, Rmax, 'OK' if Rmin < RPU < Rmax else 'OUT'))
# A side
for net in ('/06_charger_output/CHG_SDA', '/06_charger_output/CHG_SCL'):
    Ltot = sum(math.dist(a, b) for L, ww, a, b in segs[net])
    Cb = Ltot * C_ms * 1.3 + vias[net] * 0.5 + 13.0 + 10.0
    tr = 0.8473 * 10e3 * Cb * 1e-12
    out('%s: %.1f mm, Cb %.0f pF (U106 A pin 13 pF max p.7 + BQ25756 10 pF ASSUMED); 10 k to REGN: tr %.0f ns vs 300 ns -> %s; '
        'sink at 5.2 V: %.2f mA (BQ25756 VOL 0.4 V @5 mA, bq25756.pdf p.13)' %
        (net.split('/')[-1], Ltot, Cb, tr * 1e9, 'OK' if tr < tr_req else 'FAIL', 5.2 / 9.9e3 * 1e3))

# ---------------------------------------------------------------------------
hdr('4. PI_3V3 load budget (source: Pi 5 3.3 V via J1001.11)')
loads = [
    ('U106 TCA9517A ICC (VCCB) 5 mA max, both channels high/low (tca9517a.pdf p.7)', 5.0),
    ('U501 INA237 IQ 1.1 mA max -40..125 C (ina237.pdf p.6)', 1.1),
    ('U502 PAC1954 IDD 0.535 mA max, 1024 SPS 4 ch (pac195x.pdf p.6)', 0.535),
    ('U465 ADS1115 IVDD 0.3 mA max operating (ads1115.pdf p.6)', 0.3),
    ('R416 / R446 47 k wing-NTC pull-ups, NTC shorted: 2 x 3.465/47k', 2 * 3.465 / 47.0),
    ('R1701 100R LED feed, normal: red ring 14 mA (sec. 7)', 14.0),
]
tot = sum(v for k, v in loads)
for k, v in loads:
    out('  %6.2f mA  %s' % (v, k))
out('PI_3V3 total, normal (red LED on) = %.1f mA' % tot)
tot_f = tot - 14.0 + 3.465 / 100 * 1e3
out('PI_3V3 total, J1701.1 shorted to GND (R1701 alone) = %.1f mA' % tot_f)
out('Pi 5 header 3V3 capability: NOT ON FILE for the Pi 5; CM5 regulators 600 mA each (rpi5_cm5_datasheet.pdf p.16, '
    'same PMIC family ASSUMED) -> %.0f %% of 600 mA worst' % (tot_f / 600 * 100))
out('GPIO drive (Pi rule: 16 mA per pin, 50 mA total, rpi5_docs_gpio_header.txt l.106): pull-down loads '
    'at 3.465 V: P1/P2_CHG_EN 2.7k = %.2f mA each, ICHG_A_EN 2.7k %.2f, CHG_VABS 2.2k %.2f, BTN_LED 2.2k %.2f, '
    'AM_EN 4.7k %.2f, SL_SW_EN 4.7k||(4.7k+IN) >= %.2f -> total %.1f mA < 50 mA' %
    tuple([3.465 / 2.7] * 1 + [3.465 / 2.7, 3.465 / 2.2, 3.465 / 2.2, 3.465 / 4.7, 2 * 3.465 / 4.7] +
          [2 * 3.465 / 2.7 + 3.465 / 2.7 + 2 * 3.465 / 2.2 + 3.465 / 4.7 + 2 * 3.465 / 4.7]))

# ---------------------------------------------------------------------------
hdr('5. CHG_REGN budget and REGN LDO dissipation (source: U101 REGN LDO)')
VREGN = (4.8, 5.0, 5.2)          # bq25756.pdf p.11
IREGN_lim = 70.0                 # mA, bq25756.pdf p.11 (MIN column)
Qg = 20e-9                       # BSC070N10LS5 Qg max 0-4.5 V (bsc070n10ls5.pdf p.4); x1.1 for 5 V drive ASSUMED
Qg5 = Qg * 1.1
fsw = 288e3                      # RFSW 133 k: 212/250/288 kHz (bq25756.pdf p.11)
I_g_buck = 2 * Qg5 * fsw * 1e3   # buck mode: HS+LS buck switch, HS boost ON, LS boost OFF (bq25756.pdf p.21-22 Table 6-1)
I_g_bb = 4 * Qg5 * fsw * 1e3     # buck-boost: all four switch (Table 6-1)
static = [
    ('R171 10k + R172 12.7k TS divider', 5.2 / 22.7),
    ('R119 9.09k + A1 NTC (shorted worst)', 5.2 / 9.09),
    ('R144 9.09k + A2 NTC (shorted worst)', 5.2 / 9.09),
    ('R146 16.2k chain to CHG_TS_COLD/HOT (lower bound on R, worst)', 5.2 / 16.2),
    ('R174 / R175 10k pull-ups, both low', 2 * 5.2 / 10.0),
    ('R177 / R178 100k pull-ups, both low', 2 * 5.2 / 100.0),
    ('U106 VCCA ICC 1 mA max (tca9517a.pdf p.7)', 1.0),
    ('U102 / U104 TLV7022 supply: UNVERIFIED, 0.1 mA each ASSUMED', 0.2),
]
st = sum(v for k, v in static)
for k, v in static:
    out('  %6.2f mA  %s' % (v, k))
out('static REGN load worst = %.2f mA' % st)
out('gate drive via R127 10R -> DRV_SUP: Qg %.0f nC (20 nC max at 4.5 V x1.1 ASSUMED for 5 V), fsw %.0f kHz max: '
    'buck mode 2 FETs %.1f mA, buck-boost 4 FETs %.1f mA' % (Qg5 * 1e9, fsw / 1e3, I_g_buck, I_g_bb))
for mode, Ig, VAC in (('buck at 53.45 V (ACOV max, designer)', I_g_buck, 53.45), ('buck at 36 V Vmp', I_g_buck, 36.0),
                      ('buck-boost at 15 V (VAC near VBAT)', I_g_bb, 15.0), ('4-FET bound at 53.45 V (designer method)', I_g_bb, 53.45)):
    I = Ig + st
    P = (VAC - VREGN[0]) * I * 1e-3
    out('  %-42s I_REGN %.1f mA (limit %.0f mA) P_LDO = (VAC - 4.8) x I = %.2f W vs 1 W SOA (bq25756.pdf p.21) -> %s' %
        (mode, I, IREGN_lim, P, 'OK' if (P < 1.0 and I < IREGN_lim) else 'OVER'))
out('DRV_SUP after R127: %.2f V min at buck-boost load vs VDRV_UVPZ 3.7 V (bq25756.pdf p.12) -> OK' % (VREGN[0] - I_g_bb * 1e-3 * 10))

# ---------------------------------------------------------------------------
hdr('6. AM_VBUS: TPS2553 limit, dissipation, discharge (sheet 18)')
R = 52.3
for tol, lab in ((0.99, '-1 %'), (1.0, 'nom'), (1.01, '+1 %')):
    r = R * tol
    out('  RILIM %.2f k (%s): IOSmax 22980/R^0.94 = %.0f mA, IOSnom 23950/R^0.977 = %.0f mA, IOSmin 25230/R^1.016 = %.0f mA '
        '(tps2553.pdf p.16-17 Eq.1-3)' % (r, lab, 22980 / r ** 0.94, 23950 / r ** 0.977, 25230 / r ** 1.016))
out('window: %.0f mA min (R +1 %%) to %.0f mA max (R -1 %%); USB 500 mA configured-device budget: NOT ON FILE (USB spec)' %
    (25230 / (R * 1.01) ** 1.016, 22980 / (R * 0.99) ** 0.94))
Imax = 22980 / (R * 0.99) ** 0.94 / 1e3
out('U1401 conduction at limit: %.3f^2 x 0.135 ohm (rDS(on) max, tps2553.pdf p.6) = %.0f mW' % (Imax, Imax ** 2 * 0.135 * 1e3))
tau = 4.7e3 * (150e-6 * 1.2 + 0.1e-6)
out('AM_VBUS bleed R1404 4.7k x (C1403 150 uF +20 %% + C1404): tau = %.2f s; to 0.5 V from 5.25 V: %.1f s '
    '(firmware off-time for a clean AudioMoth power cycle)' % (tau, tau * math.log(5.25 / 0.5)))
out('R1404 standing load while on: 5.25/4.7k = %.2f mA, %.1f mW' % (5.25 / 4.7, 5.25 ** 2 / 4.7))

# ---------------------------------------------------------------------------
hdr('7. Button LED ring and Q1701 (sheet 18)')
Rds = 5.0  # NX138BK RDSon max at VGS 2.5 V, ID 75 mA (nx138bk.pdf p.7)
for col, vf in (('red 1.8 V', 1.8), ('white/blue/green 2.8 V', 2.8)):
    for v33 in (3.135, 3.3):
        i = (v33 - vf) / (100 * 1.01 + Rds)
        out('  LED %s (PV0 datasheet NOT ON FILE: DECISIONS D-089d quote), PI_3V3 %.3f V: I = (V - VF)/(R1701 + RDSon) = %.1f mA' %
            (col, v33, i * 1e3))
Ish = 3.465 / (100 * 0.99)
out('J1701.1 (UI_LED_A) shorted: %.1f mA, R1701 P = %.0f mW (0603 rating NOT ON FILE; 100 mW typical class ASSUMED) at 70 C box air' %
    (Ish * 1e3, Ish ** 2 * 99 * 1e3))
Rpu_pad = 37e3  # designer's Pi pad pull-up lower bound, ASSUMED (gpio_map.md); RP1 pull values not on file
out('BTN_LED off-state with the Pi pad pull-up (37 k ASSUMED) against R1703 2.2k: %.3f V vs NX138BK VGS(th) min 0.5 V '
    '(nx138bk.pdf p.7) -> OK' % (3.465 * 2.2 / (2.2 + 37)))
out('Q1701 on: VGS = Pi VOH >= 3.3 - 0.4 = 2.9 V (cm5 p.26) > 2.5 V RDSon row -> RDSon <= 5 ohm OK')

# ---------------------------------------------------------------------------
hdr('8. ESD diodes vs line voltages')
for line, vmax, part, vrwm in (('UI_LED_A (PI_3V3 via R1701)', 3.465, 'D1703 PESD5V0S1BL', 5.0),
                                ('UI_LED_K (<= PI_3V3)', 3.465, 'D1702 PESD5V0S1BL', 5.0),
                                ('PWRBTN_A / _B (Pi J2 pads)', None, 'D1701 / D1704 PESD5V0S1BL', 5.0),
                                ('AM_DP / AM_DM (USB FS/HS <= 3.6 V)', 3.6, 'D1401 USBLC6-2SC6', 5.25),
                                ('AM_VBUS (+5V_PI max 5.245 V, sheet 2)', 5.245, 'D1401 pin 5 USBLC6-2SC6', 5.25)):
    if vmax is None:
        out('  %-38s vs %s VRWM %.2f V: J2 pad voltage NOT ON FILE -> UNVERIFIABLE (pesd5v0s1bl.pdf p.4)' % (line, part, vrwm))
    else:
        out('  %-38s %.3f V vs %s VRWM/VRM %.2f V (pesd5v0s1bl p.4 / usblc6-2 p.2) -> %s, margin %.2f V' %
            (line, vmax, part, vrwm, 'OK' if vmax < vrwm else 'OVER', vrwm - vmax))

# ---------------------------------------------------------------------------
hdr('9. USB D+/D- on the board (J1401 bulkhead <-> J1402 Pi), from the .kicad_pcb')
pads = {'J1401.2 D-': (35.85, 114.25), 'J1401.3 D+': (37.1, 114.25), 'J1402.2 D-': (50.15, 114.25), 'J1402.3 D+': (51.4, 114.25)}
# D1401 at (44.25, 111.05) rot 90; pad local coords from the footprint (SOT-23-6, x +/-1.1375, y -0.95/0/0.95)


def rot90(cx, cy, x, y):
    return (round(cx + y, 4), round(cy - x, 4))


D = {'D1401.1': rot90(44.25, 111.05, -1.1375, -0.95), 'D1401.6': rot90(44.25, 111.05, 1.1375, -0.95),
     'D1401.3': rot90(44.25, 111.05, -1.1375, 0.95), 'D1401.4': rot90(44.25, 111.05, 1.1375, 0.95)}
out('D1401 pad centres (footprint at 44.25,111.05 rot 90): %s' % D)


def graph(net):
    G = collections.defaultdict(list); nodes = []
    def key(p):
        for q in nodes:
            if math.dist(p, q) < 0.01:
                return q
        nodes.append(p); return p
    for L, ww, a, b in segs[net]:
        ka, kb = key(a), key(b); d = math.dist(a, b)
        G[ka].append((kb, d)); G[kb].append((ka, d))
    return G, key


def dijkstra(G, s):
    import heapq
    dist = {s: 0.0}; pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9):
            continue
        for v, w_ in G[u]:
            nd = d + w_
            if nd < dist.get(v, 1e9):
                dist[v] = nd; heapq.heappush(pq, (nd, v))
    return dist


res = {}
for net, a, b, dp in (('/18_audiomoth_ui/AM_DP', 'J1401.3 D+', 'J1402.3 D+', ('D1401.1', 'D1401.6')),
                      ('/18_audiomoth_ui/AM_DM', 'J1401.2 D-', 'J1402.2 D-', ('D1401.3', 'D1401.4'))):
    G, key = graph(net)
    tot = sum(math.dist(p, q) for L, ww, p, q in segs[net])
    layers = set(L for L, ww, p, q in segs[net]); widths = set(ww for L, ww, p, q in segs[net])
    da = dijkstra(G, key(pads[a]))
    main = da[key(pads[b])]
    d_diode_from_bulkhead = min(da[key(D[x])] for x in dp)
    db = dijkstra(G, key(pads[b]))
    d_diode_from_pi = min(db[key(D[x])] for x in dp)
    res[net] = main
    out('%s: layers %s, width %s mm, total copper %.2f mm, main path %s->%s %.2f mm, stub (diode branch) %.2f mm; '
        'nearest D1401 pin is %.2f mm from the bulkhead pad and %.2f mm from the Pi-side pad' %
        (net.split('/')[-1], layers, widths, tot, a, b, main, tot - main, d_diode_from_bulkhead, d_diode_from_pi))
skew_mm = abs(res['/18_audiomoth_ui/AM_DP'] - res['/18_audiomoth_ui/AM_DM'])
tpd = math.sqrt(eeff_ms(er_out)) / c0 * 1e3  # ps/mm
out('main-path mismatch %.2f mm = %.1f ps (tpd %.2f ps/mm, IPC-2141 eeff) vs Raspberry Pi P/N match 0.15 mm '
    '(rpi5_cm5_datasheet.pdf p.24, 4.2.2)' % (skew_mm, skew_mm * tpd, tpd))
# spacing on the longest parallel run: D- at y=115.383 (x 36.8..46.1), D+ at y=114.107 (x 43.9..46.5) / 112.576 (x 40.2..42.9)
s_edge = (115.383 - 114.107) - 0.15
zd = 2 * Zms * (1 - 0.48 * math.exp(-0.96 * s_edge / h_out))
out('single-ended Z0 (0.15 mm on F.Cu over In1 GND, h 0.2104 mm, er 4.4, t 0.07) = %.1f ohm; closest parallel gap %.2f mm '
    '(s/h %.1f): Zdiff ~ %.0f ohm vs 90 ohm +/-15 %% (76.5..103.5; SPEC B14 / sheet 18 note 8) -> %s' %
    (Zms, s_edge, s_edge / h_out, zd, 'OUT OF TARGET' if not 76.5 <= zd <= 103.5 else 'OK'))
# width needed for 90 ohm diff as a tight pair (s = 0.15 mm), for the fix
for ww in (0.20, 0.25, 0.30):
    for ss in (0.15, 0.20):
        z = 2 * z_ms(ww, h_out, er_out, t_out) * (1 - 0.48 * math.exp(-0.96 * ss / h_out))
        out('   fix sketch: w %.2f / s %.2f mm -> Zdiff ~ %.0f ohm (IPC-2141; confirm with the JLC impedance calculator)' % (ww, ss, z))
L_stub_nH = None
out('ESD path inductance: D- diode branch is %.1f mm of 0.15 mm trace (~1 nH/mm rule of thumb, ASSUMED) between the bulkhead '
    'line and D1401; ST: 6 nH adds 144 V at IEC 61000-4-2 di/dt 24 A/ns (usblc6-2.pdf p.4)' %
    (sum(math.dist(p, q) for L, ww, p, q in segs['/18_audiomoth_ui/AM_DM']) - res['/18_audiomoth_ui/AM_DM']))

# ---------------------------------------------------------------------------
hdr('10. Back-power scan: every J1001 signal net, what else drives it (from audit/blocks/ALL.txt)')
allt = open(os.path.join(ROOT, 'audit/blocks/ALL.txt')).read()
netlines = dict(re.findall(r'^(\S+): (.*)$', allt, re.M))
for jn in ('P1_CHG_EN', 'P2_CHG_EN', 'SL_SW_EN', 'CHG_VABS', 'AM_EN', 'BTN_LED', 'ICHG_A_EN', 'I2C_A_SDA', 'I2C_A_SCL',
           'PWRBTN_A', 'PWRBTN_B', 'PI_3V3'):
    out('  %-10s: %s' % (jn, netlines.get(jn, '?')))
print('\n(end of calcs_B7.py)')
