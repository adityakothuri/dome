#!/usr/bin/env python3
"""B3 packs/docks, run 2: twin comparison and worst-case calcs.
Every calc prints inputs, equation, source page, result. Run: python3 audit/tools/calcs_B3_packs_docks_run2.py
"""
import re, os, math
ROOT = os.path.expanduser('~/dome-a-pcb')
SUB = os.path.join(ROOT, 'audit/blocks/B3_packs_docks.txt')

def load():
    parts, pins = {}, {}
    sec = None
    for line in open(SUB):
        line = line.rstrip('\n')
        if line.startswith('## PARTS'): sec = 'parts'; continue
        if line.startswith('## PINS'): sec = 'pins'; continue
        if line.startswith('## NETS'): sec = 'nets'; continue
        if not line.strip(): continue
        if sec == 'parts':
            f = [x.strip() for x in line.split('|')]
            parts[f[0]] = f
        elif sec == 'pins':
            m = re.match(r'(\S+)\.(\S+)\s.*->\s(\S+)$', line)
            if m: pins[(m.group(1), m.group(2))] = m.group(3)
    return parts, pins

def section(t):
    print('\n' + '=' * 78 + '\n' + t + '\n' + '=' * 78)

parts, pins = load()

# ---------------------------------------------------------------- twins
def twin_compare(label, refmap, netmap):
    section('TWIN CHECK ' + label)
    diffs = 0
    for (ref, pin), net in sorted(pins.items()):
        if ref not in refmap: continue
        tref = refmap[ref]
        tnet = pins.get((tref, pin))
        exp = netmap(net)
        if tnet is None:
            print(f'  MISSING twin pin {tref}.{pin} (of {ref}.{pin} -> {net})'); diffs += 1; continue
        if exp != tnet:
            print(f'  NET DIFF {ref}.{pin} -> {net}  | twin {tref}.{pin} -> {tnet} (expected {exp})'); diffs += 1
        # value / MPN compare
    for ref, tref in sorted(refmap.items()):
        a, b = parts.get(ref), parts.get(tref)
        if a is None or b is None:
            print(f'  PART MISSING {ref} / {tref}'); diffs += 1; continue
        # compare value(1), MPN(2), footprint(4), DNP(5)
        for i, name in ((1, 'value'), (2, 'MPN'), (4, 'footprint'), (5, 'DNP')):
            if a[i] != b[i]:
                print(f'  {name.upper()} DIFF {ref}={a[i]!r} vs {tref}={b[i]!r}'); diffs += 1
    print(f'  result: {diffs} difference(s) over {len(refmap)} twin pairs')

# A1 (sheet 11, 3xx with x<20) -> A2 (+20)
a1 = [r for r in parts if re.match(r'^(C|D|F|J|JP|NT|Q|R|TP|U)3(0|1)\d$', r)]
refmap_a = {}
for r in a1:
    m = re.match(r'^([A-Z]+)(\d+)$', r); p, n = m.group(1), int(m.group(2))
    t = f'{p}{n+20}'
    if t in parts: refmap_a[r] = t
    else: print('  A1 part without +20 twin:', r)
# Extra +20 twins on the A2 side not on A1
for r in parts:
    m = re.match(r'^([A-Z]+)(\d+)$', r)
    if m and 320 <= int(m.group(2)) < 340 and m.group(1) in ('C','D','F','J','JP','NT','Q','R','TP','U'):
        if f'{m.group(1)}{int(m.group(2))-20}' not in parts: print('  A2 part without -20 twin:', r)

def nm_a(net):
    n = net.replace('/11_pack_a1/', '/12_pack_a2/').replace('A1_', 'A2_').replace('BATA1_P', 'BATA2_P')
    if n == 'PK_A1': n = '/12_pack_a2/PK_A2'
    n = n.replace('J301-', 'J321-').replace('U304-', 'U324-')
    return n
twin_compare('A1 (sheet 11) vs A2 (sheet 12), refs +20', refmap_a, nm_a)

refmap_d = {}
for r in parts:
    m = re.match(r'^([A-Z]+)(\d+)$', r)
    if m and 400 <= int(m.group(2)) < 430:
        t = f'{m.group(1)}{int(m.group(2))+30}'
        if t in parts: refmap_d[r] = t
        else: print('  dock R part without +30 twin:', r)
    if m and 430 <= int(m.group(2)) < 470 and r != 'R430':
        if f'{m.group(1)}{int(m.group(2))-30}' not in parts: print('  dock L part without -30 twin:', r)
refmap_d['R430'] = 'R460'   # R430 is dock R's EN series resistor (sheet 13); its twin is R460
def nm_d(net):
    n = net.replace('/13_dock_r/', '/14_dock_l/').replace('P1_', 'P2_')
    n = n.replace('U407-', 'U437-')
    return n
twin_compare('Dock R (sheet 13) vs dock L (sheet 14), refs +30', refmap_d, nm_d)

# Monitor channel mapping (PAC1954 / ADS1115) must map channel N to pack N consistently
section('MONITOR CHANNEL MAP (U502 PAC1954, U465 ADS1115)')
pacmap = {'11': 'SENSE1+', '12': 'SENSE1-', '13': 'SENSE2+', '14': 'SENSE2-',
          '8': 'SENSE3+', '7': 'SENSE3-', '10': 'SENSE4+', '9': 'SENSE4-'}  # pac195x.pdf Table 3-1 p.17
for pin, fn in pacmap.items():
    print(f'  U502.{pin:>2} {fn:8} (pac195x p.17 Table 3-1) -> {pins[("U502", pin)]}')
shunts = {'R317': 'A1', 'R337': 'A2', 'R423': 'P1', 'R453': 'P2'}
for r, ch in shunts.items():
    print(f'  shunt {r}: pin1 {pins[(r,"1")]}  pin2 {pins[(r,"2")]}  (current CHG_BUS -> {ch}_CHG_IN is +)')

# ---------------------------------------------------------------- calcs
section('CALC 1: U105 OV trip on CHG_BUS (sheet 10), lm7480-q1.pdf p.5 V(OVR)/V(OVF)')
R164, R165 = 124e3, 10e3
for tolR in (-0.001, 0.001):
    pass
for vovr in (1.195, 1.231, 1.267):
    for t in (-0.001, 0.001):
        top, bot = R164*(1+t), R165*(1-t)
        print(f'  Vtrip = V(OVR) x (R164+R165)/R165 = {vovr} x ({top:.0f}+{bot:.0f})/{bot:.0f} = {vovr*(top+bot)/bot:.2f} V')
print('  -> CHG_BUS can sit at up to ~17.0 V before U105 opens; SMDJ16A VBR min 17.8 V (smdj p.2), PAC1954 SENSE abs max 40 V (pac195x p.5)')

section('CALC 2: Dd pair and charge pair conduction loss (NTMFS5C670NL p.2 RDS(on) max 6.1 mohm at 10 V, hot factor 1.7 ASSUMED from NT Fig.)')
rds, hot = 6.1e-3, 1.7
for name, I, n in (('A pack Dd pair, both on, 7 A (A pack limit, record)', 7.0, 2),
                   ('A pack Dd pair, ONE FET (other gate drive lost), 7 A', 7.0, 1),
                   ('dock Dd pair, both on, 16 A (wing PCM continuous rating, batteryspace_266.md)', 16.0, 2),
                   ('dock Dd pair, ONE FET, 13.13 A (F401 135 % point)', 13.13, 1),
                   ('dock Dd pair, ONE FET, 16 A', 16.0, 1)):
    Pfet = (I/n)**2*rds*hot
    print(f'  {name}: P/FET = (I/n)^2 x Rds x {hot} = ({I}/{n})^2 x {rds} x {hot} = {Pfet:.2f} W; '
          f'Tj rise at RthJA 41 K/W (650 mm2 2 oz, NT p.1 note 2) = {Pfet*41:.0f} K')
print('  body-diode case (both drives lost), I = 7 A, VSD 1.2 V max (NT p.2): P = 7 x 1.2 / 2 = %.1f W per FET' % (7*1.2/2))

section('CALC 3: LM74700 full-conduction check at 7 A (lm74700-q1 p.6 V(AK) full conduction 34/50/57 mV)')
for n in (2, 1):
    vak = 7.0/n*rds*hot
    print(f'  V(AK) at 7 A over {n} FET(s) hot = {vak*1e3:.1f} mV (full-conduction threshold 34 to 57 mV)')

section('CALC 4: wing NTC divider (sheet 13 note 9), ADS1115 AIN0; B=3380 ASSUMED as the designer (NTC part NOT ON FILE)')
def ntc(T, R25=10e3, B=3380.0):
    return R25*math.exp(B*(1/(T+273.15)-1/298.15))
R416, R417, R418, R419, R420 = 47e3, 4.7e3, 150e3, 33e3, 2.2e3
def vadc(Rntc, V=3.3):
    load = R417+R418+R419
    # node P1_NTC: pull-up R416 from V; to GND via (Rntc+R420) || load
    Rb = 1/(1/(Rntc+R420)+1/load) if Rntc != float('inf') else load
    vn = V*Rb/(R416+Rb)
    return vn, vn*R419/load
for T in (-20, 0, 25, 45, 60, 70):
    r = ntc(T); vn, va = vadc(r)
    print(f'  T={T:>3} C Rntc={r/1e3:6.2f} k: P1_NTC={vn:.3f} V, AIN0={va*1e3:.1f} mV')
vn, va = vadc(float('inf')); print(f'  open NTC (no wing): P1_NTC={vn:.3f} V, AIN0={va*1e3:.1f} mV')
vn, va = vadc(0.0); print(f'  NTC shorted (lead to return): P1_NTC={vn:.3f} V, AIN0={va*1e3:.1f} mV')
# NTC lead shorted to GND (enclosure): P1_NTC = 0 -> AIN0 = 0
print('  NTC lead to GND: AIN0 = 0 mV  (indistinguishable from "very hot"? -> reads as T>>70 C)')
# sensitivity at 45 C
d = (vadc(ntc(44))[1]-vadc(ntc(46))[1])/2
print(f'  slope near 45 C: {d*1e6:.0f} uV/C at AIN0; LSB at FSR 0.256 V = 0.256/2^15 = 7.8 uV (FSR setting UNVERIFIED page) -> resolution not limiting')
# lead on +14.6 V with PI_3V3 at 0 (Pi off): current into the ADC pin through R418
Vf = 14.6; vm = Vf  # NTC_M via 4.7k, ignore
i_pi = (Vf-3.3)/R416
print(f'  NTC lead on pack+ 14.6 V, Pi on: current back into PI_3V3 via R416 = (14.6-3.3)/47k = {i_pi*1e6:.0f} uA')
print(f'  NTC lead on pack+ 14.6 V, Pi off: PI_3V3 fed {(14.6-0.0)/R416*1e6:.0f} uA via R416 (rail back-powered, no clamp other than loads)')

section('CALC 5: dock EN line (sheet 13 note 10): R429 2.7k pull-down, R430 33.2k series; lm7480 p.5 V(UVLOR) 1.267 V max, V(ENF) 0.3 V min')
for voh in (2.9, 3.3):
    print(f'  Pi high {voh} V: EN = {voh - 200e-9*33.2e3:.3f} V (I(EN) 200 nA max, lm7480 p.5) > 1.267 V -> ON')
print(f'  Pi GPIO load when high: 3.3/2.7k = {3.3/2.7e3*1e3:.2f} mA per line')

section('CALC 6: hot-plug of a full wing onto a live bank (inrush through Dd body diodes until the LM74700 gate comes up)')
Cbank = 0.1e-6*4 + 10e-6*5*0.6 + 0.1e-6  # C310/C330/C414/C444 + VBAT_SYS 5 x 10 uF derated 40 % at 14 V (ASSUMED) + C1010
print(f'  bank-side C ~= {Cbank*1e6:.1f} uF (4 x 0.1 uF BAT_BANK + 5 x 10 uF 1206 on VBAT_SYS derated to 60 % ASSUMED)')
for dV, Rl in ((4.4, 0.08), (14.6, 0.08)):
    print(f'  step {dV} V, loop R {Rl} ohm (pack 50 mohm PCM + fuses 2 x 7.6 mohm + contacts, ASSUMED): Ipk ~ {dV/Rl:.0f} A, tau = {Cbank*Rl*1e6:.1f} us, E = {0.5*Cbank*dV**2*1e3:.2f} mJ')
print('  NTMFS IDM 440 A 10 ms, IS 68 A (NT p.1): body diode pulse within rating; LM74700 CATHODE-ANODE min -5 V (lm74700 p.5) is respected while VSD < 5 V')
tg = 75e-6 + 0.47e-6*6.6/162e-6
print(f'  LM74700 gate-drive delay with 0.47 uF VCAP: 75 us + 0.47 uF x 6.6 V / 162 uA(min) = {tg*1e3:.1f} ms (lm74700 p.7, eq. p.13)')

section('CALC 7: Pack-to-pack mismatch 14.4 V vs 10 V: reverse stress')
print('  10 V pack Dd FETs: VDS = 14.4 - 10 = 4.4 V (60 V rating); LM74700 CATHODE-ANODE = +4.4 V (max 75 V, lm74700 p.5)')
print('  14.4 V pack charge path U304/U324 etc.: A (CHG_BUS) vs C (MID): reverse -> DGATE off within 0.5 us (lm7480 p.6); OUT-VS max 16.5 V respected')
print('  -> no pack-to-pack current while no FET is shorted. CHG_BUS dragged toward the low pack by its own charge path only.')

section('CALC 8: reverse-current energy into a dock short with the bank live (LM74700 tReverse 0.45 typ / 0.75 us max, lm74700 p.7)')
L = 100e-9  # ASSUMED loop inductance bank -> Dd -> short
for V in (13.0, 14.6):
    di = V/L
    I = di*(0.75e-6)
    print(f'  V={V}: di/dt = V/L = {V}/{L} = {di/1e6:.0f} A/us; I after 0.75 us = {I:.0f} A (NT IDM 440 A, fine); then gate sink 2.37 A typ')

section('CALC 9: bank shunt R501 and monitor ranges')
for I in (5.5, 12.6, 25.0):
    print(f'  I={I} A: R501 P = I^2 x 1 mohm = {I*I*1e-3:.3f} W (5 W at 70 C, css2h p.1); INA237 Vsense = {I*1e3*1e-3:.1f} mV (FSR 163.84 mV ADCRANGE=0)')
for I in (2.85, 7.64, 8.44):
    print(f'  charge I={I} A: R317 P = {I*I*5e-3:.3f} W (3 W at 70 C, wslp p.1); PAC Vsense = {I*5:.1f} mV (FSR 100 mV, pac195x)')
print(f'  PAC1954 |SENSE+ - SENSE-| abs max 500 mV (pac195x p.5) -> shunt current limit {0.5/5e-3:.0f} A')

section('CALC 10: OUT pin of the pack LM74800s when a pack node is pulled negative (lm7480-q1 p.4: OUT >= -0.3 V with V(A) > 0)')
print('  reversed pack/wing: D306/D401 forward-clamps the node; SMDJ16A forward VF at the fault current is NOT given as a curve')
print('  in the datasheet table (smdj p.2 gives VF 3.5 V at 100 A IFSM-type test, UNVERIFIED here); any VF > 0.3 V is over OUT abs min.')
print('  unplug under load: L x di/dt drives the node negative until D306/D401 conducts forward -> same violation, repetitive (hot-plug docks)')

section('CALC 11: discharge sharing between ideal-diode-ORed packs (fullest pack carries the load until its IR sag closes the OCV gap)')
# Two-pack model: pack k terminal = OCV_k - I_k*(r_k + Rpath); Dd conducts only for I_k >= 0.
# Rpath (A pack): leads 7.6 + contacts 20 + fuse 9.7 mohm (designer mixed_bank.md path table, high end) + Dd pair hot 5.2 mohm [calc]
Rpath = (7.6 + 20 + 9.7 + 6.1*1.7/2) * 1e-3
print(f'  Rpath per A pack = 7.6 + 20 + 9.7 + 6.1x1.7/2 = {Rpath*1e3:.1f} mohm (mixed_bank.md path table high end + NT p.2)')
for Iload in (7.7, 8.27, 12.6):
    for r in (0.03, 0.05, 0.10):   # pack IR, NOT ON FILE (mixed_bank.md line 15 ASSUMED 30..100 mohm)
        R = r + Rpath
        for dOCV in (0.0, 0.1, 0.3, 0.5):
            # pack1 alone if dOCV >= Iload*R
            if dOCV >= Iload*R: I1 = Iload
            else: I1 = (Iload*R + dOCV)/(2*R)
            flag = '  OVER 7 A (LF-H record)' if I1 > 7.0 else ''
            print(f'  load {Iload:5.2f} A, pack IR {r*1e3:3.0f} mohm, OCV gap {dOCV:.1f} V: fuller A pack I1 = {I1:5.2f} A{flag}')
print('  Source of loads: 7.7 / 8.27 A (mixed_bank.md lines 96, 110 from starlink_direct.md), 12.6 A (ARCHITECTURE_V7 line 110)')

section('CALC 12: LM74800 turn-on time vs the 5-17 ms A1_CHG_EN release at REGN start (sheet 11 note 4 OPEN item)')
for icap in (1.3e-3, 2.7e-3):
    t = 175e-6 + 0.1e-6*6.6/icap
    print(f'  TDRV_EN = 175 us + C(CAP) x V(CAP_UVLOR)/I(CAP) = 175 us + 0.1 uF x 6.6 V / {icap*1e3:.1f} mA = {t*1e6:.0f} us (lm7480 p.13 eq.1, I(CAP) p.6)')
print('  tEN(dly)_DGATE 98 / 175 / 270 us (lm7480 p.6). Both << 5 ms: U304/U324 DO turn on inside the release window.')

section('CALC 13: CHG_BAT polymer dump into a hard short at a live dock port (charge path enabled, no wing)')
C = 2*39e-6
Rloop = (15 + 2*7*1.0 + 1 + 5 + 2*6.1 + 7.6 + 10) * 1e-3   # 2x30 mohm ESR || + Q108/Q109 + JP101 + R423 + Q405/Q408 + F401 + contact/wiring ASSUMED 10
for V in (13.5, 14.2):
    Ipk = V/Rloop
    print(f'  V={V}: Rloop = {Rloop*1e3:.1f} mohm -> Ipk = {Ipk:.0f} A, tau = {C*Rloop*1e6:.1f} us; R423 sense = {Ipk*5e-3*1e3:.0f} mV vs PAC1954 500 mV abs max (pac195x p.5)')
print('  C128/C138 = 35SVPF39M 39 uF 30 mohm (ALL.txt); Q108/Q109 BSC070N10LS5 7.0 mohm max (sub-netlist rating field)')

section('CALC 14: dock EN line with R429 split into two parallel 5.6 k (B3-011 fix); pad pull-up bound 37 k from 3.465 V (designer, sheet 13 note 4, ASSUMED)')
Rpu, Vpu = 37e3, 3.465
for name, Rpd in (('as built R429 2.7 k', 2.7e3), ('fix: 5.6 k || 5.6 k', 2.8e3), ('fix, one 5.6 k open', 5.6e3), ('as built, R429 open (no pull-down)', None)):
    if Rpd is None:
        print(f'  {name}: line = {Vpu:.3f} V (pull-up only) > V(UVLOR) 1.195 V min -> dock charges with no firmware')
    else:
        v = Vpu*Rpd/(Rpd+Rpu)
        print(f'  {name}: line = {Vpu} x {Rpd/1e3:.1f}k/({Rpd/1e3:.1f}k+37k) = {v:.3f} V vs V(UVLOR) 1.195 V min (lm7480 p.5) -> {"OFF" if v<1.195 else "ON"}')
print(f'  Pi drive load with the fix: 3.3/2.8k = {3.3/2.8e3*1e3:.2f} mA (as built 1.22 mA)')
