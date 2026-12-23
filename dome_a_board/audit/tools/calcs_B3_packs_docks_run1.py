#!/usr/bin/env python3
"""Independent calcs for audit block B3_packs_docks, run 1 (18 Dec 2026).

Every calc prints its inputs, the equation, the source, and the result, tagged [Cn].
Run:  python3 audit/tools/calcs_B3_packs_docks_run1.py
Values marked ASSUMED or UNVERIFIED are not on file; the source column says so.
"""
import math

def hdr(tag, title):
    print(f"\n[{tag}] {title}")

def line(tag, txt):
    print(f"  [{tag}] {txt}")

# ---------------------------------------------------------------- sources
FUSE_IN = 10.0            # A, 0891010 rating, littelfuse_lpmini_0891.pdf p.1 Ratings table
FUSE_R = 7.59e-3          # ohm cold typ, same table
FUSE_I2T = 102.0          # A2s typ (melting, before arcing), same table
FUSE_TC = {110: (360000, math.inf), 135: (0.75, 120), 200: (0.15, 5), 350: (0.08, 0.25), 600: (0.03, 0.1)}  # p.1
# Rerating curve p.2 (read from the plotted straight line): 110 % at -40 C, 85 % at +125 C
def fuse_rerate(t):
    return (110 + (85 - 110) * (t + 40) / (125 + 40)) / 100.0
FUSE_BREAK = 1000.0       # A at 58 V DC, p.1

LFH_PROT = 7.0            # A, LF-H discharge protection (D-018 via state/calcs/two_pack_a.md line 13; no datasheet: UNVERIFIED)
WING_PCM_OC = (90.0, 110.0)  # A, PCM-LFP12.8V16A overcurrent detection, refs/datasheets/batteryspace_pcm_5175.pdf p.1
WING_PCM_R = 50e-3        # ohm max B+ to P+, same sheet
MAXNETIC_R = 25e-3        # ohm per pin, PR710 p.1
MAXNETIC_I = 7.2          # A per pin de-rated, single pin free air, PR710 p.1
TVS_VF100 = (3.5, 5.0)    # V at 100 A single / stacked die, smdj_littelfuse.txt line 48 (p.1)
TVS_IFSM = 300.0          # A, 8.3 ms half sine, smdj_littelfuse.txt line 44 (p.1)
TVS_VRWM, TVS_VBRMIN, TVS_VC = 16.0, 17.8, 26.0   # SMDJ16A row, smdj_littelfuse.txt line 130
LM7480_OUT_MIN = -0.3     # V, OUT to GND with V(A) > 0, lm7480-q1.pdf p.4 (txt line 232)
FET_IDM = 440.0           # A, tp = 10 us, ntmfs5c670nl.pdf p.1
FET_IS = 68.0             # A body diode continuous, p.1
FET_RDS = 6.1e-3          # ohm max at 10 V, p.1
PAC_DIFF_MAX = 0.5        # V |SENSE+ - SENSE-| abs max, pac195x.txt line 241 (DS p.5)
PAC_SENSE_MIN = -0.3      # V, pac195x.txt line 239
R_CHGSHUNT = 5e-3         # ohm, R317/R337/R423/R453 WSLP2512 (netlist)
R501 = 1e-3               # ohm, CSS2H-2512R-1L00F
R501_P = 5.0              # W at 70 C terminal, css2h p.1 (netlist rating field)
INA_FS = (0.16384, 0.04096)  # V, ina237.txt line 241
BANK_DESIGN = 12.6        # A, ARCHITECTURE_V7 'Calcs on V7' (FACTS F9)
LOAD_DISH = 8.27          # A, dish 60 W + Pi 5 A at 10.5 V (state/calcs/mixed_bank.md 1.1, starlink_direct.md line 392)
HCS_WTB = {('16', 2): 12.5, ('18', 4): 9.5, ('20', 4): 8.0, ('18', 2): 10.5}  # A, molex_ps-45750 p.9 wire-to-board
T_BOX = 45.0              # C inside the box (mega prompt 16.1)
DERATE = 0.8              # mega prompt 16.1

# ---------------------------------------------------------------- C1 fuse
hdr("C1", "Fuse 0891010 continuous capability at 45 C (rerating p.2, derating rule 16.1)")
rr = fuse_rerate(T_BOX)
line("C1", f"rerate(45 C) = 110 % + (85-110) % * (45+40)/165 = {rr*100:.1f} %  (lpmini p.2 line)")
line("C1", f"I_rerated = 10 A * {rr:.3f} = {FUSE_IN*rr:.2f} A ; 80 % rule -> {FUSE_IN*rr*DERATE:.2f} A continuous")
for i in (7.0, LOAD_DISH, 10.0, BANK_DESIGN):
    pct = i / (FUSE_IN * rr) * 100
    line("C1", f"I = {i:5.2f} A -> {pct:5.1f} % of rerated rating; vs 80 % rule: {'OVER' if pct > 80 else 'ok'}"
               f"; p.1 table: 110 % = 100 h min, 135 % opens in 0.75 to 120 s")

# ---------------------------------------------------------------- C2 diode-OR sharing
hdr("C2", "Ideal-diode OR (Dd pairs) current sharing: two sources, OCV difference dV, equal path R each")
line("C2", "Model: I_hi = I/2 + dV/(2R) while both conduct; I_hi = I when dV >= I*R (low pack's Dd reverse-blocked). R = pack + path.")
line("C2", "R per path: A path 16.2 to 41.5 mohm (designer mixed_bank.md table, re-used, not re-derived); pack 30 to 100 mohm ASSUMED (no datasheet)")
for I in (5.0, LOAD_DISH, BANK_DESIGN):
    for R in (0.046, 0.090, 0.141):
        for dV in (0.0, 0.1, 0.3, 0.5):
            ihi = I if dV >= I * R else I / 2 + dV / (2 * R)
            flag = "OVER LF-H 7 A" if ihi > LFH_PROT else ""
            line("C2", f"I={I:5.2f} A R={R*1e3:5.1f} mohm dV={dV:.1f} V -> high pack {ihi:5.2f} A {flag}")
line("C2", f"Single pack left (other absent / PCM tripped / no wing): it carries 100 %: dish {LOAD_DISH} A, design {BANK_DESIGN} A -> both > {LFH_PROT} A")

# ---------------------------------------------------------------- C3 wing takeover through the dock
hdr("C3", "Full wing swapped in on a partly empty bank: the wing carries the whole load until it sags to the A packs")
for I in (LOAD_DISH, BANK_DESIGN):
    for dV, Rw in ((0.5, 0.043), (0.5, 0.167), (1.0, 0.167)):
        takes_all = dV >= I * Rw
        line("C3", f"I={I:5.2f} A, dV={dV} V, R_wing={Rw*1e3:.0f} mohm (path 23..107 mixed_bank.md + pack 20..60 ASSUMED): "
                   f"wing carries {'ALL ' + str(I) + ' A' if takes_all else 'part'}; F401 at {I/(FUSE_IN*rr)*100:.0f} % of rerated")
    for npins in (2, 1):
        per = I / npins
        line("C3", f"  Maxnetic: {npins} pin(s) per pole carry {per:.2f} A each vs 7.2 A de-rated (PR710) -> "
                   f"{per/MAXNETIC_I*100:.0f} % {'OVER' if per > MAXNETIC_I else ('> 80 %' if per > 0.8*MAXNETIC_I else 'ok')}")
# two pins in parallel with 0 and 25 mohm (worst split)
I = LOAD_DISH
r1, r2 = 0.0005, MAXNETIC_R
line("C3", f"  2 pins, one 0.5 mohm one 25 mohm: low-R pin takes {I*r2/(r1+r2):.2f} A of {I} A")

# ---------------------------------------------------------------- C4 reversed pack crowbar
hdr("C4", "Reversed pack (wing on a mis-wired lead, or A pack on a mis-crimped plug): crowbar through the port TVS")
for Vp in (13.3,):
    for Rloop in (0.060, 0.100, 0.150, 0.200):
        for vf in (2.0, 3.5):
            I = (Vp - vf) / Rloop
            line("C4", f"Vpack={Vp} V, R_loop={Rloop*1e3:.0f} mohm, TVS VF={vf} V -> I = (Vp-VF)/R = {I:6.1f} A; "
                       f"wing PCM OC 90..110 A trips: {'yes' if I > 110 else ('maybe' if I > 90 else 'NO -> fuse must clear')}; "
                       f"fuse x{I/FUSE_IN:.1f} of rating")
line("C4", "R_loop parts: pack cells 4S2P ASSUMED 16..30 mohm, PCM <= 50 mohm (pcm_5175 p.1), Maxnetic 2 pins/pole 12.5 mohm x 2 poles max,"
           " Mini-Fit 2 contacts, 16 AWG dock lead, F401 7.59 mohm, in-wing fuse (not on file)")
line("C4", "TVS forward surge: IFSM 300 A, 8.3 ms half sine (p.1). Equivalent I2t = Ipk^2 * t / 2 = "
           f"{TVS_IFSM**2*0.0083/2:.0f} A2s")
for I, tmax in ((60.0, 0.1), (75.0, 0.06), (90.0, 0.04)):
    line("C4", f"I = {I:.0f} A held until the fuse opens at <= {tmax} s (p.1 table: 600 % = 0.03..0.1 s): I2t <= {I*I*tmax:.0f} A2s "
               f"vs TVS {TVS_IFSM**2*0.0083/2:.0f} A2s")
line("C4", f"Port node (P1_PK / PK_A1) during the crowbar = -VF(TVS) = -2.0 .. -{TVS_VF100[0]} V (single die, 100 A); "
           f"U407/U437/U304/U324 pin 9 OUT abs min = {LM7480_OUT_MIN} V (V(A) > 0) or V(A) (V(A) <= 0, CHG_BUS bled to 0 V at night)")
line("C4", f"Excess over abs min: {abs(-2.0 - LM7480_OUT_MIN):.1f} .. {abs(-TVS_VF100[0] - LM7480_OUT_MIN):.1f} V; no series R between the port node and pin 9 (netlist)")

# ---------------------------------------------------------------- C5 hot plug onto a dead bank
hdr("C5", "Hot plug of a full wing onto a dead bank (all other packs out): series R-L into C_bank through Dd body diodes")
C_nom = 5 * 10e-6 + 4 * 0.1e-6 + 0.1e-6 + 0.1e-6 + 0.022e-6   # C1007-9,1015-16 10 uF; C310/330/414/444; C1010; C1202; C1201 (netlist)
C_eff = 5 * 10e-6 * 0.376 + 0.62e-6                            # 10 uF 1206 at 37.6 % near 14.6 V (designer cl31b106kbhnnne.md; not re-derived)
line("C5", f"C_bank nominal = {C_nom*1e6:.1f} uF (5 x 10 uF + 0.62 uF, netlist BAT_BANK + VBAT_SYS); at 14 V ~ {C_eff*1e6:.1f} uF")
line("C5", "NOTE: designer load_inrush_v7.md lists C503..C506 (4 x 10 uF on BAT_BANK) that are NOT in the netlist; BAT_BANK has 4 x 0.1 uF only")

def sim(V, R, L, C, vd=1.0, rd=3e-3, dt=1e-9, tend=200e-6):
    i = 0.0; vc = 0.0; ipk = 0.0; i2t = 0.0; vpk = 0.0; t = 0.0
    while t < tend:
        vdrop = (vd + rd * i) if i > 0 else 0.0
        di = (V - vdrop - R * i - vc) / L * dt
        i = max(0.0, i + di)            # body diode: no reverse current
        vc += i / C * dt
        ipk = max(ipk, i); vpk = max(vpk, vc); i2t += i * i * dt; t += dt
        if i == 0.0 and t > 1e-6:
            break
    return ipk, i2t, vpk

for R in (0.040, 0.080, 0.160):
    for L in (0.1e-6, 0.3e-6, 0.6e-6):
        for C in (C_eff, C_nom):
            ipk, i2t, vpk = sim(13.4, R, L, C)
            line("C5", f"V=13.4 V R={R*1e3:3.0f} mohm L={L*1e6:.1f} uH C={C*1e6:4.1f} uF -> Ipk {ipk:6.1f} A, I2t {i2t:.3f} A2s "
                       f"({i2t/FUSE_I2T*100:.2f} % of fuse), Vc peak {vpk:5.1f} V{' (> TVS VBR 17.8 V: D301 clamps)' if vpk > TVS_VBRMIN else ''}"
                       f"; per-FET worst {ipk:.0f} A vs IDM 440 A/10 us")
line("C5", "R includes the wing PCM (<= 50 mohm), Maxnetic pins (<= 12.5 mohm/pole), leads, F401; L = dock lead + pack leads (NOT ON FILE, swept)")
line("C5", "Realistic case (bank held by A packs, dV 0.5..1.5 V): Ipk ~ (dV - Vbody)/R -> a few A to tens of A, no concern")
for dV in (0.5, 1.0, 1.5):
    for R in (0.040, 0.160):
        line("C5", f"  dV={dV} V, R={R*1e3:.0f} mohm -> Ipk <= {max(0, dV-0.7)/R:5.1f} A (body diode ~0.7 V at low current)")

# ---------------------------------------------------------------- C6 bank shunt
hdr("C6", "R501 bank shunt (1 mohm CSS2H, 5 W at 70 C terminal) and INA237 range")
for I in (BANK_DESIGN, 20.0, 40.0):
    line("C6", f"I = {I:4.1f} A -> P = I^2 R = {I*I*R501:.3f} W ({I*I*R501/R501_P*100:.1f} % of 5 W); Vsense = {I*R501*1e3:.1f} mV "
               f"vs INA237 FS 163.84 / 40.96 mV")
line("C6", "40 A = four 10 A pack fuses at once (upper bound of continuous bank current the fuses allow)")

# ---------------------------------------------------------------- C7 Kelvin error R502 tap
hdr("C7", "R502 (INA237 IN+) tap is on the BAT_BANK pour ~7.2 mm from R501's sense pad (layout parse)")
rs = 1.72e-8 / 70e-6
line("C7", f"2 oz outer copper sheet resistance = rho/t = 1.72e-8/70e-6 = {rs*1e3:.3f} mohm/sq")
for W in (3.0, 5.0, 10.0):
    Rc = rs * 7.2 / W
    line("C7", f"IF the bank current crosses the 7.2 mm between tap and pad over width {W} mm: R = {Rc*1e3:.3f} mohm -> error {Rc/R501*100:.0f} % of 1 mohm")
line("C7", "Whether bank current crosses that copper depends on the pour shape and the via at (100.925, 26.3): UNKNOWN without a field solve")

# ---------------------------------------------------------------- C8 PAC1954 sense differential
hdr("C8", "U502 (PAC1954) SENSE differential across a 5 mohm charge shunt (abs max 500 mV, pac195x p.5)")
line("C8", f"Current for 500 mV across 5 mohm = {PAC_DIFF_MAX/R_CHGSHUNT:.0f} A")
for dV, R in ((4.2, 0.040), (4.2, 0.080), (2.0, 0.040)):
    I = dV / R
    line("C8", f"dock EN already high, empty wing (10 V) plugged on CHG_BUS at 14.2 V: dV={dV} V R={R*1e3:.0f} mohm -> Ipk ~ {I:.0f} A -> "
               f"{I*R_CHGSHUNT*1e3:.0f} mV {'OVER 500 mV' if I*R_CHGSHUNT > PAC_DIFF_MAX else 'ok'}")
line("C8", "Reversed pack with that path on: designer pack_isolation_a2.md gives up to 251 A -> 1.26 V (R-015 item 3); SENSE+ on CHG_BUS also "
           "goes to -0.49 .. -2.2 V vs -0.3 V abs min (designer u105_out_negative.md)")

# ---------------------------------------------------------------- C9 TVS standoff
hdr("C9", "SMDJ16A standoff and clamp vs the bank node")
line("C9", f"14.6 V max charge / VRWM 16.0 V = {14.6/TVS_VRWM*100:.1f} % (16.1 rule for 'other parts' is 80 %)")
ov_r = 1.231 * (124e3 + 10e3) / 10e3
ov_max = 1.267 * (124e3 * 1.001 + 10e3 * 0.999) / (10e3 * 0.999)
ov_min = 1.195 * (124e3 * 0.999 + 10e3 * 1.001) / (10e3 * 1.001)
line("C9", f"U105 OV trip on CHG_OVP_MID = V(OVR) * (R164+R165)/R165 = 1.231 * 134/10 = {ov_r:.2f} V typ, {ov_min:.2f} .. {ov_max:.2f} V "
           "(lm7480-q1 p.5 V(OVR) 1.195/1.231/1.267 V; R164 124k / R165 10k 0.1 %)")
line("C9", f"A failed charger can hold CHG_BUS (and every charging PK node) at up to {ov_max:.2f} V < VBR min {TVS_VBRMIN} V: TVS leaks, does not clamp")
line("C9", f"Clamp {TVS_VC} V at 115.4 A vs BTG7016A VS abs max 28 V (btg p. Table 2) = {TVS_VC/28*100:.0f} %; TPS56837 VIN 32 V = {TVS_VC/32*100:.0f} %; "
           f"LM74700 CATHODE 75 V; INA237 VBUS 85 V; NTMFS VDS 60 V; MLCC 50 V")

# ---------------------------------------------------------------- C10 ADS1115 with supply off
hdr("C10", "ADS1115 AIN0 with 14.6 V on P1_NTC (wing + touching the NTC pin) and PI_3V3 = 0")
Vf = 14.6; Rtop = 4.7e3 + 150e3; Rbot = 33e3
Vadc = Vf * Rbot / (Rtop + Rbot); Rth = Rtop * Rbot / (Rtop + Rbot)
line("C10", f"V_ADC open = 14.6 * 33k/(154.7k+33k) = {Vadc:.2f} V ; Thevenin {Rth/1e3:.1f} k")
I_in = (Vadc - 0.3) / Rth
line("C10", f"With VDD = 0 the ESD diode to VDD conducts: I <= (V_ADC - 0.3)/R_th = {I_in*1e6:.0f} uA vs 10 mA abs max (ads1115 p.4, line 188)")
line("C10", f"Back-feed into PI_3V3 through R416 47k from 14.6 V: {14.6/47e3*1e3:.2f} mA")

# ---------------------------------------------------------------- C11 connectors
hdr("C11", "Pack connectors (Mini-Fit HCS wire-to-board, molex_ps-45750 p.9, 30 C rise, fully loaded)")
for (g, n), r in HCS_WTB.items():
    for I in (7.0, LOAD_DISH, BANK_DESIGN):
        line("C11", f"{g} AWG {n}-circuit {r} A: I = {I:5.2f} A -> {I/r*100:4.0f} % ({'OVER 80 %' if I/r > DERATE else 'ok'})")

# ---------------------------------------------------------------- C12 EN defaults
hdr("C12", "Dock EN default (P1_CHG_EN, 2.7 k pull-down R429) against a Pi pad pull-up")
for Rpu in (37e3, 50e3, 100e3):
    v = 3.465 * 2.7e3 / (2.7e3 + Rpu)
    line("C12", f"pull-up {Rpu/1e3:.0f} k (ASSUMED; designer gpio_map.md note 1 uses 37 k min) -> EN = {v*1e3:.0f} mV vs V(ENF) min 0.30 V "
                f"(lm7480-q1 p.5) -> {'OFF (shutdown)' if v < 0.30 else 'not guaranteed off'}")
line("C12", "R429 open -> EN follows the pad pull-up through R430 33.2k: rises to the pad level, above V(UVLOR) max 1.267 V: path ON with no firmware")
print("\nDone.")
