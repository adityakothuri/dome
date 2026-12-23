#!/usr/bin/env python3
"""Calcs for audit block B4_pi_5v (sheet 16_pi_supply). Independent reviewer, 18 Dec 2026.

Every line prints: inputs, equation, source page, result. Output lines are tagged [Cnn.x] so the
review can cite them. Datasheet values carry their file and page. [curve] = read by eye from a
datasheet figure. ASSUMED = no source on file. CONST = physical/standard constant, not a datasheet value.
Run: python3 audit/tools/calcs_B4_pi_5v.py
"""
import math

def p(tag, msg):
    print(f"[{tag}] {msg}")

# ---------------------------------------------------------------------------------------------
# Datasheet inputs
# ---------------------------------------------------------------------------------------------
# TPS56837 (refs/datasheets/tps56837.pdf, SLVSGM3B)
VFB_MIN, VFB_TYP, VFB_MAX = 0.591, 0.600, 0.609          # p.5, VOUT=5V CCM, TJ -40..150
VEN_ON_TYP, VEN_ON_MAX = 1.18, 1.26                        # p.5 (no min given)
VEN_OFF_MIN, VEN_OFF_TYP = 1.00, 1.07                      # p.5 (no max given)
IP_TYP, IH_TYP = 1e-6, 3e-6                                 # p.5 / p.14, typ only
VIN_REC_MAX, VIN_ABS_MAX = 28.0, 32.0                      # p.4
EN_REC_MAX, EN_ABS_MAX = 5.5, 6.0                          # p.4
ILS_OCL = (6.0, 7.2, 8.5)                                  # p.5, ILIM-1 valley limit
IHS_OCL = (12.75, 15.0, 17.25)                             # p.6
FSW = 500e3                                                # p.6 / Table 6-1 p.13 (typ only)
TON_MIN, TOFF_MIN = 50e-9, 150e-9                          # p.6 (typ, not tested)
ISS, VREF = 6e-6, 0.6                                       # p.6, Eq.1 p.13
RDS_HS, RDS_LS = 20.4e-3, 9.5e-3                            # p.5, TJ=25C typ
RTHJA_JEDEC, RTHJA_EVM = 68.1, 30.0                        # p.5
TSD_MIN = 150.0                                            # p.6
# TPS56837 Table 6-1 p.13: 10 k -> 500 kHz, ILIM-1
# Table 7-2 p.19 (5 V, 500 kHz): L 3.3 uH, COUT 22uF x1 min / x2 typ / x10 max, C10 100-200 pF
# p.20: two GRM32ER71E226KE15L give 35 uF effective at 5 V DC bias
CEFF_PER_22UF_AT_5V = 35e-6 / 2

# MWSA1004S-3R3MT (refs/datasheets/mwsa1004s.pdf p.8, rendered): 3.3uH +/-20%, DCR 11.8 mohm max,
# Isat 12.8 A (Max. column) / 16.0 A typ, Irms 9.5 / 11.0 A
L_NOM, L_TOL, L_DCR, L_ISAT, L_IRMS = 3.3e-6, 0.20, 11.8e-3, 12.8, 9.5

# Board values from audit/blocks/B4_pi_5v.txt
R1002, R1002_T = 75.0e3, 0.001
R1020, R1020_T = 909.0, 0.01
R1004, R1004_T = 49.9, 0.01
R1003, R1003_T = 10.0e3, 0.001
R1023, R1007, R1022, R_T = 97.6e3, 10.7e3, 86.6e3, 0.01
C1012, C1012_T = 47e-9, 0.10

# Bank (FACTS.md; DECISIONS.md lines 184, 680; refs/datasheets/batteryspace_pcm_5175.pdf p.1)
PCM_CELL_CUT, PCM_CELL_TOL = 2.30, 0.08     # wing pack (product 266) PCM: "2.3 +/- 0.08 V" per cell
LFH_CUT_MIN = 8.0                           # LF-H A packs: cut-off "set at >= 8 V" (no upper bound on file)
VBAT_MAX_CHG = 14.6                          # FACTS / sheet 16 note 1
TVS_VC = 26.0                                 # D301 SMDJ16A VC 26.0 V at 115.4 A (BOM rating text, block ALL.txt)

# LM74700-Q1 (refs/datasheets/lm74700-q1.pdf)
VAK_REG = (0.013, 0.020, 0.029)              # p.6
VAK_REV = (-0.017, -0.011, -0.002)           # p.6
VCAP_UVLO_R = (5.8, 6.6, 7.7)                # p.7
ICAP = (162e-6, 300e-6, 600e-6)              # p.7 at V(VCAP)-V(ANODE)=7 V
T_EN_DLY_MAX = 110e-6                        # p.7
ICATH_MAX = 2.2e-6                           # p.7
# BSC014N04LS (refs/datasheets/bsc014n04ls.pdf p.4): RDS(on) 1.5 typ / 1.9 max @4.5V; Ciss 4300/6020 pF;
# IDSS 1 uA max @25C, 100 uA max @125C (VDS 40 V); VSD 0.82 typ / 1.0 max @50 A
RDSON_Q, CISS_MAX = 1.9e-3, 6020e-12
C1013 = 0.1e-6

# Micro-Fit 3.0 (refs/datasheets/molex_ps-43045-001_microfit.pdf): p.8 table 22 AWG, 24 ckt, W-B: 3.5 A (interpolated);
# p.12 item 1 contact 10 mohm max initial, item 2 wire termination 5 mohm max; items 10, 11: 20 mohm max change
MF_RATING_22AWG = 3.5
MF_CONTACT, MF_CRIMP, MF_DELTA_EOL = 10e-3, 5e-3, 20e-3

# Pi 5 (refs/web/rpi/docs_raspberry-pi_power-supplies.txt l.201): low-voltage detection 4.63 V +/-5 %
PI_LV, PI_LV_TOL = 4.63, 0.05
CM5_MAX = 5.25   # rpi5_cm5_datasheet.txt l.1113 (CM5 only: proxy; Pi 5 maximum NOT ON FILE)

# TPS2553 (refs/datasheets/tps2553.pdf, Eq.1 l.908-909): IOS_max[mA] = 22980 / R[kohm]^0.94
R1401 = 52.3

print("=" * 100)
print("calcs_B4_pi_5v.py  --  block B4_pi_5v, sheet 16_pi_supply")
print("=" * 100)

# ---------------------------------------------------------------------------------------------
# C01 FB divider (TPS Eq.6 p.18)
# ---------------------------------------------------------------------------------------------
top_nom = R1002 + R1020 + R1004
top_min = R1002 * (1 - R1002_T) + R1020 * (1 - R1020_T) + R1004 * (1 - R1004_T)
top_max = R1002 * (1 + R1002_T) + R1020 * (1 + R1020_T) + R1004 * (1 + R1004_T)
bot_min, bot_max = R1003 * (1 - R1003_T), R1003 * (1 + R1003_T)
v_nom = VFB_TYP * (1 + top_nom / R1003)
v_min = VFB_MIN * (1 + top_min / bot_max)
v_max = VFB_MAX * (1 + top_max / bot_min)
p("C01.1", f"VOUT = VFB x (1 + Rtop/R1003), Rtop = R1002+R1020+R1004 = {top_nom:.1f} ohm (TPS Eq.6 p.18)")
p("C01.2", f"VFB {VFB_MIN}/{VFB_TYP}/{VFB_MAX} V (p.5) -> PI_5V_BUCK min/nom/max = {v_min:.4f} / {v_nom:.4f} / {v_max:.4f} V")
p("C01.3", f"PWR-007 window 5.1 V +/-2 % = 4.998..5.202 V: max {v_max:.3f} V exceeds it by {1000*(v_max-5.202):.0f} mV")
p("C01.4", f"Table 7-2 p.19 R6 for 5 V = 73.2 k; here {top_nom/1e3:.2f} k (setpoint raised for harness drop)")

# ---------------------------------------------------------------------------------------------
# C02 EN under-voltage cut (TPS Fig.6-2, Eq.2-4 p.14), with tolerances
# Node equation: (VIN-VEN)/R1 + I_pull = VEN/R2  ->  VIN = R1*(VEN/R2 - I_pull) + VEN
#   rising: I_pull = Ip ; falling: I_pull = Ip + Ih
# ---------------------------------------------------------------------------------------------
def vin_at(ven, r1, r2, ipull):
    return r1 * (ven / r2 - ipull) + ven

start_typ = vin_at(VEN_ON_TYP, R1023, R1007, IP_TYP)
stop_typ = vin_at(VEN_OFF_TYP, R1023, R1007, IP_TYP + IH_TYP)
p("C02.1", f"VIN = R1*(VEN/R2 - Ipull) + VEN, R1=R1023 97.6k, R2=R1007 10.7k (p.14 Fig.6-2)")
p("C02.2", f"typ: START {start_typ:.3f} V (VEN 1.18, Ip 1uA)  STOP {stop_typ:.3f} V (VEN 1.07, Ip+Ih 4uA)  hyst {start_typ-stop_typ:.2f} V")
# corners: resistors +/-1 %, Ip/Ih 0.5x..1.5x ASSUMED (typ only on p.5)
corners = []
for r1 in (R1023 * (1 - R_T), R1023 * (1 + R_T)):
    for r2 in (R1007 * (1 - R_T), R1007 * (1 + R_T)):
        for k in (0.5, 1.0, 1.5):
            corners.append((r1, r2, k))
start_hi = max(vin_at(VEN_ON_MAX, r1, r2, k * IP_TYP) for r1, r2, k in corners)
start_lo_typthr = min(vin_at(VEN_ON_TYP, r1, r2, k * IP_TYP) for r1, r2, k in corners)
stop_lo = min(vin_at(VEN_OFF_MIN, r1, r2, k * (IP_TYP + IH_TYP)) for r1, r2, k in corners)
stop_hi_typthr = max(vin_at(VEN_OFF_TYP, r1, r2, k * (IP_TYP + IH_TYP)) for r1, r2, k in corners)
p("C02.3", f"START band {start_lo_typthr:.2f}..{start_hi:.2f} V (low end uses typ VEN_ON: no min on p.5; Ip 0.5-1.5x ASSUMED)")
p("C02.4", f"STOP band  {stop_lo:.2f}..{stop_hi_typthr:.2f} V (high end uses typ VEN_OFF: no max on p.5; Ip+Ih 0.5-1.5x ASSUMED)")
pcm_lo = 4 * (PCM_CELL_CUT - PCM_CELL_TOL)
pcm_hi = 4 * (PCM_CELL_CUT + PCM_CELL_TOL)
p("C02.5", f"wing pack PCM cut-off 4 x (2.30 +/- 0.08) V = {pcm_lo:.2f}..{pcm_hi:.2f} V (batteryspace_pcm_5175.pdf p.1)")
ov = pcm_hi - stop_lo
p("C02.6", f"overlap: Pi STOP min {stop_lo:.2f} V < PCM max {pcm_hi:.2f} V by {ov*1000:.0f} mV -> "
           f"{'BMS CAN CUT FIRST' if ov > 0 else 'Pi cuts first'} (balanced cells, zero path drop)")
# with cell imbalance: the PCM trips on its lowest cell; pack total at trip = cut_cell + 3*other cells
for dv in (0.05, 0.10, 0.20, 0.30):
    tot = (PCM_CELL_CUT + PCM_CELL_TOL) + 3 * (PCM_CELL_CUT + PCM_CELL_TOL + dv)
    p("C02.7", f"imbalance {dv*1000:.0f} mV (one low cell): PCM trips at pack {tot:.2f} V "
               f"{'>' if tot > stop_lo else '<'} Pi STOP min {stop_lo:.2f} V; vs STOP typ {stop_typ:.2f} V: "
               f"{'BMS first' if tot > stop_typ else 'Pi first at typ'}")
p("C02.8", f"LF-H A packs: cut-off 'set at >= 8 V' (DECISIONS l.184): only a lower bound, Pi-first NOT PROVABLE")
p("C02.9", f"designer's check (pi_uv_cut.md s.4) compared STOP min 9.36 V with an 8 V cut-off (7.65 V bus): obsolete basis")
# restart vs charger
# C02.11: can any R1023 / R1007 pair put STOP min above the PCM max + margin while START max stays under 13.38 V?
for target in (9.52, 9.70, 9.90):
    best = None
    for r2 in [10.7e3]:
        # solve R1 for stop_lo == target at the low corner (R1 -1 %, R2 +1 %, Ip+Ih x1.5, VEN_OFF 1.0)
        r1 = (target - VEN_OFF_MIN) / (VEN_OFF_MIN / (r2 * (1 + R_T)) - 1.5 * (IP_TYP + IH_TYP)) / (1 - R_T)
        s_hi = max(vin_at(VEN_ON_MAX, r1 * (1 + R_T), r2 * (1 - R_T), k * IP_TYP) for k in (0.5, 1.0, 1.5))
        s_typ = vin_at(VEN_ON_TYP, r1, r2, IP_TYP)
        st_typ = vin_at(VEN_OFF_TYP, r1, r2, IP_TYP + IH_TYP)
        p("C02.11", f"STOP min {target:.2f} V needs R1 {r1/1e3:.1f} k (R2 10.7 k): STOP typ {st_typ:.2f}, START typ {s_typ:.2f}, "
                    f"START max {s_hi:.2f} V vs charger hold min 13.08 V (designer's check value, pi_uv_cut.md s.4) / 13.38 V (s.0): "
                    f"{'FAILS 13.08' if s_hi > 13.08 else 'ok 13.08'}, {'FAILS 13.38' if s_hi > 13.38 else 'ok 13.38'}")
p("C02.10", f"START max {start_hi:.2f} V vs charger hold min 13.08 V (designer check, pi_uv_cut.md s.4; 13.38 V in s.0; not re-verified here)")

# ---------------------------------------------------------------------------------------------
# C03 EN pin voltage at the bus clamp, with and without JP1001 (Eq.4 p.14)
# ---------------------------------------------------------------------------------------------
def ven(vin, r1, r2, ipull):
    return (r2 * vin + r1 * r2 * ipull) / (r1 + r2)

for vin in (14.6, TVS_VC, VIN_ABS_MAX):
    e_open = ven(vin, R1023 * (1 - R_T), R1007 * (1 + R_T), 1.5 * (IP_TYP + IH_TYP))
    r1f = 1 / (1 / (R1023 * (1 - R_T)) + 1 / (R1022 * (1 - R_T)))
    e_jp = ven(vin, r1f, R1007 * (1 + R_T), 1.5 * (IP_TYP + IH_TYP))
    p("C03.1", f"VBAT_SYS {vin:5.1f} V: EN worst-high JP1001 open {e_open:.2f} V; JP1001 FITTED {e_jp:.2f} V "
               f"(rec max {EN_REC_MAX}, abs {EN_ABS_MAX} V, p.4)")
# VIN at which fitted EN hits 5.5 / 6.0 V
r1f = 1 / (1 / (R1023 * (1 - R_T)) + 1 / (R1022 * (1 - R_T)))
for lim in (EN_REC_MAX, EN_ABS_MAX):
    vin_lim = (lim * (r1f + R1007 * (1 + R_T)) - r1f * R1007 * (1 + R_T) * 1.5 * (IP_TYP + IH_TYP)) / (R1007 * (1 + R_T))
    p("C03.2", f"JP1001 fitted: EN reaches {lim} V at VBAT_SYS = {vin_lim:.1f} V")
p("C03.3", f"VIN: TVS clamp {TVS_VC} V = {100*TVS_VC/VIN_REC_MAX:.0f} % of 28 V rec max, {100*TVS_VC/VIN_ABS_MAX:.0f} % of 32 V abs; "
           f"SW headroom to 32 V abs = {VIN_ABS_MAX-TVS_VC:.1f} V (ringing not on file); "
           f"pack PCM over-charge 4 x 3.90+0.025 = {4*3.925:.2f} V < 16 V VRWM")

# ---------------------------------------------------------------------------------------------
# C04 Inductor (TPS Eq.8-10 p.20), duty, on/off time
# ---------------------------------------------------------------------------------------------
VOUT = v_nom
I_AM = 22980 / (R1401 * (1 - 0.01)) ** 0.94 / 1000.0    # TPS2553 Eq.1 (worst: R -1 %)
I_LOAD = 5.0 + I_AM
p("C04.0", f"load: Pi side 5.0 A (Pi 5 PSU spec, rpi5_product_brief.txt l.90) + AudioMoth TPS2553 IOS max "
           f"22980/{R1401*(0.99):.2f}^0.94 = {I_AM*1000:.0f} mA (tps2553 Eq.1) -> {I_LOAD:.2f} A")
for vin in (stop_lo, 12.8, VBAT_MAX_CHG, TVS_VC):
    for L in (L_NOM * (1 - L_TOL), L_NOM * (1 + L_TOL)):
        ipp = VOUT * (vin - VOUT) / (vin * L * FSW)
        pk = I_LOAD + ipp / 2
        rms = math.sqrt(I_LOAD ** 2 + ipp ** 2 / 12)
        D = VOUT / vin
        p("C04.1", f"VIN {vin:5.2f} V L {L*1e6:.2f}uH: D {D:.3f} ton {D/FSW*1e9:.0f} ns toff {(1-D)/FSW*1e9:.0f} ns "
                   f"Ipp {ipp:.2f} A peak@{I_LOAD:.2f}A {pk:.2f} A ({100*pk/L_ISAT:.0f} % of Isat 12.8) RMS {rms:.2f} A")
# fault: valley limit max + ripple at the highest VIN, L -20 %
for vin in (VBAT_MAX_CHG, TVS_VC):
    ipp = VOUT * (vin - VOUT) / (vin * L_NOM * (1 - L_TOL) * FSW)
    pk = ILS_OCL[2] + ipp
    p("C04.2", f"overload at valley limit max {ILS_OCL[2]} A, VIN {vin} V: peak = 8.5 + Ipp {ipp:.2f} = {pk:.2f} A "
               f"= {100*pk/L_ISAT:.0f} % of Isat 12.8 A (fixed L; roll-off not modelled); HS peak limit min {IHS_OCL[0]} A")
# min output current capability: valley min + ripple/2 with the largest L, lowest VIN in use
ipp_small = VOUT * (stop_lo - VOUT) / (stop_lo * L_NOM * (1 + L_TOL) * FSW)
i_cap = ILS_OCL[0] + ipp_small / 2
p("C04.3", f"min load at which OCL acts: valley min 6.0 + Ipp/2 ({ipp_small:.2f}/2) = {i_cap:.2f} A vs load {I_LOAD:.2f} A "
           f"-> {100*I_LOAD/i_cap:.0f} % (p.15 6.3.5)")
p("C04.4", f"duty < 62 % fixed-frequency limit (p.16) at STOP min {stop_lo:.2f} V: D = {VOUT/stop_lo:.3f}")

# ---------------------------------------------------------------------------------------------
# C05 Output capacitance (Table 7-2 p.19; p.20 effective C) and LC pole (Eq.7 p.18)
# ---------------------------------------------------------------------------------------------
c_buck = 3 * CEFF_PER_22UF_AT_5V
c_after = 1 * CEFF_PER_22UF_AT_5V
p("C05.1", f"effective C per GRM32ER71E226KE15L at 5 V = 35uF/2 = {CEFF_PER_22UF_AT_5V*1e6:.1f} uF (p.20); "
           f"buck side C1002-4: {c_buck*1e6:.1f} uF; after Q1001 C1005: {c_after*1e6:.1f} uF; "
           f"TI max 10 x = {10*CEFF_PER_22UF_AT_5V*1e6:.0f} uF; Pi 5 input C: NOT ON FILE")
fp = 1 / (2 * math.pi * math.sqrt(L_NOM * c_buck))
p("C05.2", f"LC double pole (Eq.7) with buck-side C only: {fp/1e3:.1f} kHz (TI typ 2 caps: "
           f"{1/(2*math.pi*math.sqrt(L_NOM*2*CEFF_PER_22UF_AT_5V))/1e3:.1f} kHz)")
icorms = VOUT * (VBAT_MAX_CHG - VOUT) / (math.sqrt(12) * VBAT_MAX_CHG * L_NOM * (1 - L_TOL) * FSW)
p("C05.3", f"output cap RMS current (Eq.11, VIN 14.6, L-20 %) = {icorms:.2f} A total (TI: 4 A per cap rating, p.20)")

# ---------------------------------------------------------------------------------------------
# C06 Input capacitors (Eq.12, 13 p.20)
# ---------------------------------------------------------------------------------------------
cin_eff = 13.7e-6  # designer's DC-bias figure for 5 x CL31B106KBHNNNE at 14.6 V (sheet 16 caption) -- NOT re-verified
for vin in (stop_lo, 12.8):
    icin = I_LOAD * math.sqrt(VOUT / vin * (vin - VOUT) / vin)
    p("C06.1", f"VIN {vin:.2f}: input ripple current (Eq.13) = {icin:.2f} A RMS over 5 caps; per-cap rating NOT ON FILE")
dvin = I_LOAD * 0.25 / (cin_eff * FSW)
p("C06.2", f"input ripple (Eq.12) with 13.7 uF effective = {dvin*1000:.0f} mV p-p")

# ---------------------------------------------------------------------------------------------
# C07 Soft start (Eq.1 p.13)
# ---------------------------------------------------------------------------------------------
tss = C1012 * VREF / ISS
p("C07.1", f"tSS = Css x Vref / Iss = 47nF x 0.6 / 6uA = {tss*1e3:.2f} ms (C1012 +/-10 %: {tss*0.9*1e3:.2f}..{tss*1.1*1e3:.2f} ms; Iss typ only)")
c_known = c_buck + c_after + 0.1e-6 * 3 + 10e-6
p("C07.2", f"inrush into known Cout {c_known*1e6:.0f} uF (nameplate C1402 10uF counted) = {c_known*VOUT/tss:.3f} A; "
           f"+1.1 A per mF of Pi-side capacitance (NOT ON FILE)")

# ---------------------------------------------------------------------------------------------
# C08 Ideal diode LM74700 + BSC014N04LS
# ---------------------------------------------------------------------------------------------
p("C08.1", f"VCAP {C1013*1e9:.0f} nF vs LM p.17 rule >= 10 x Ciss max = {10*CISS_MAX*1e9:.0f} nF; vs p.5 minimum 100 nF: "
           f"nominal = minimum, -10 % tolerance gives 90 nF")
for name, vu, ic in (("typ", VCAP_UVLO_R[1], ICAP[1]), ("worst", VCAP_UVLO_R[2], ICAP[0])):
    t = T_EN_DLY_MAX + C1013 * vu / ic
    p("C08.2", f"gate-drive enable delay ({name}) = 110us + 0.1uF x {vu} V / {ic*1e6:.0f} uA = {t*1e3:.2f} ms (LM Eq.1 p.13); "
               f"body diode carries the load until then")
p("C08.3", f"forward drop at 5 A: Rds max x I = {RDSON_Q*5*1000:.1f} mV < VAK_REG {VAK_REG} V -> regulated 13..29 mV (LM p.6, p.15); "
           f"P = {VAK_REG[2]*5:.3f} W max")
p("C08.4", f"LM p.17 Rds window at 5 A: 20mV/5A .. 50mV/5A = 4.0..10.0 mohm; BSC014N04LS 1.5..1.9 mohm: below the window")
p("C08.5", f"fast reverse turn-off needs V(AK) < {VAK_REV[0]*1000:.0f}..{VAK_REV[2]*1000:.0f} mV: "
           f"with a fully enhanced FET that is {abs(VAK_REV[2])/1.5e-3:.1f}..{abs(VAK_REV[0])/1.5e-3:.1f} A reverse (Rds 1.5 mohm typ)")
p("C08.6", f"reverse leakage, Pi on its USB-C, board 5 V off: I_CATHODE <= {ICATH_MAX*1e6:.1f} uA (LM p.7) + IDSS <= 1 uA @25C / "
           f"100 uA @125C (BSC p.4)")

# ---------------------------------------------------------------------------------------------
# C09 Path drop buck -> Pi header pins at 5 A, and the Pi window
# ---------------------------------------------------------------------------------------------
# 22 AWG: d = 0.127 mm * 92^((36-22)/39) (AWG definition, CONST); rho_Cu 1.724e-8 ohm m at 20 C, alpha 0.00393/K (CONST)
d = 0.127e-3 * 92 ** ((36 - 22) / 39)
A = math.pi * d * d / 4
r_m20 = 1.724e-8 / A
p("C09.0", f"22 AWG: d {d*1e3:.4f} mm, A {A*1e6:.4f} mm2, {r_m20*1e3:.2f} mohm/m at 20 C (CONST)")
I = 5.0
n5, ng = 2, 6
def drop(len_m, temp, pi_end, eol, board_cu, vfet):
    rw = r_m20 * len_m * (1 + 0.00393 * (temp - 20))
    board_end = MF_CONTACT + MF_CRIMP + (MF_DELTA_EOL if eol else 0)
    pi_end_r = pi_end + (MF_DELTA_EOL if eol else 0)
    rc = rw + board_end + pi_end_r
    d5 = I / n5 * rc
    dg = I / ng * rc
    dcu = I * board_cu * 2
    djp = I * 1.01e-3
    return d5, dg, dcu, djp, vfet, d5 + dg + dcu + djp + vfet, rc
pi_floor_hi = PI_LV * (1 + PI_LV_TOL)
pi_floor_lo = PI_LV * (1 - PI_LV_TOL)
p("C09.1", f"Pi 5 low-voltage detection 4.63 V +/-5 % = {pi_floor_lo:.3f}..{pi_floor_hi:.3f} V (power-supplies.txt l.201); "
           f"brown-out / PMIC reset level NOT ON FILE")
cases = [
    ("nominal VOUT, 80mm 25C, contacts at spec max (Pi-end 15mohm ASSUMED), Cu 1mohm ASSUMED, FET 20mV", 0.08, 25, 15e-3, False, 1e-3, VAK_REG[1], v_nom),
    ("worst initial: 100mm 60C, Pi-end 15mohm ASSUMED(=Micro-Fit max), Cu 2mohm", 0.10, 60, 15e-3, False, 2e-3, VAK_REG[2], v_min),
    ("worst initial, Pi-end 20mohm ASSUMED (designer)", 0.10, 60, 20e-3, False, 2e-3, VAK_REG[2], v_min),
    ("worst + Micro-Fit EOL +20mohm both ends (PS-43045 p.12 items 10ff)", 0.10, 60, 15e-3, True, 2e-3, VAK_REG[2], v_min),
]
for name, ln, t, pe, eol, cu, vf, vo in cases:
    d5, dg, dcu, djp, dfet, tot, rc = drop(ln, t, pe, eol, cu, vf)
    vpi = vo - tot
    p("C09.2", f"{name}: per-circuit {rc*1e3:.1f} mohm; +5V {d5*1e3:.0f} mV, GND {dg*1e3:.0f} mV, Cu {dcu*1e3:.0f} mV, "
               f"JP1002 {djp*1e3:.1f} mV, FET {dfet*1e3:.0f} mV = {tot*1e3:.0f} mV -> Pi pins {vpi:.3f} V; "
               f"margin to 4.862 V {1000*(vpi-pi_floor_hi):+.0f} mV; MEC-001c >= 5.0 V: {'PASS' if vpi >= 5.0 else 'FAIL'}")
# load-step dip sensitivity: TI Fig.7-10 p.22, 0->4 A step, 2 x 22 uF: dip roughly 0.3-0.5 div x 200 mV [curve]
for dip in (0.02, 0.05, 0.08):
    _, _, _, _, _, tot, _ = drop(0.10, 60, 15e-3, False, 2e-3, VAK_REG[2])
    p("C09.3", f"worst initial static {v_min-tot:.3f} V minus load-step dip {dip*1000:.0f} mV [curve Fig.7-10 p.22 ~60-100 mV for 0->4 A] "
               f"= {v_min-tot-dip:.3f} V ({1000*(v_min-tot-dip-pi_floor_hi):+.0f} mV to 4.862 V)")
vmax_pi = v_max - VAK_REG[0]
p("C09.4", f"no load at the Pi: {v_max:.3f} - FET min {VAK_REG[0]*1000:.0f} mV = {vmax_pi:.3f} V; + half Eco ripple "
           f"(~50 mV p-p at 10 mA, Fig.7-6 p.21 [curve], 2-cap EVM) -> ~{vmax_pi+0.025:.3f} V vs CM5 5.25 V proxy")

# ---------------------------------------------------------------------------------------------
# C10 Terminal current J1001 (Micro-Fit p.8: 3.5 A, 22 AWG, 24 ckt W-B, 30 C rise, reference only)
# ---------------------------------------------------------------------------------------------
for name, i_tot in (("Pi 5 A", 5.0), ("buck valley-limit band max (8.5 + ripple, Pi side short)", 9.8)):
    p("C10.1", f"{name}: +5V {i_tot/n5:.2f} A/circuit = {100*i_tot/n5/MF_RATING_22AWG:.0f} % of 3.5 A; "
               f"GND {i_tot/ng:.2f} A/circuit = {100*i_tot/ng/MF_RATING_22AWG:.0f} %; one +5V open: {i_tot:.1f} A = "
               f"{100*i_tot/MF_RATING_22AWG:.0f} %; INT-003 80 % rule")

# ---------------------------------------------------------------------------------------------
# C11 Thermal U1001 (p.5 thermal table), conduction loss from p.5 Rds, total from Fig.7-2 p.21 [curve]
# ---------------------------------------------------------------------------------------------
D = VOUT / 12.8
for kt, lab in ((1.0, "25C Rds"), (1.45, "hot Rds x1.45 [curve Fig.5-3/5-4, ~125 C]")):
    pc = I_LOAD ** 2 * (RDS_HS * kt * D + RDS_LS * kt * (1 - D))
    p("C11.1", f"U1001 conduction loss at {I_LOAD:.2f} A, 12.8 V, {lab}: {pc:.2f} W (switching loss: no tr/tf on file)")
eta = 0.96  # [curve] Fig.7-2 p.21, VIN 12 V, 5 A
ptot = VOUT * 5.0 * (1 / eta - 1)
pl = 5.05 ** 2 * L_DCR
pic = ptot - pl
for rth, lab in ((RTHJA_EVM, "TI EVM 30 C/W"), (RTHJA_JEDEC, "JEDEC 68.1 C/W")):
    p("C11.2", f"stage loss at 5 A (eta {eta} [curve]) {ptot:.2f} W - L1001 DCR {pl:.2f} W = IC ~{pic:.2f} W; {lab}: "
               f"rise {pic*rth:.0f} C -> Tj at 60 C board ASSUMED {60+pic*rth:.0f} C (TSD min {TSD_MIN:.0f} C)")
p("C11.3", f"L1001 RMS {math.sqrt(I_LOAD**2):.2f} A vs Irms 9.5 A (heat rating, p.8) = {100*I_LOAD/L_IRMS:.0f} %; copper loss {I_LOAD**2*L_DCR:.2f} W")

# ---------------------------------------------------------------------------------------------
# C12 Pi GPIO DC loads (power-supplies.txt l.140-143: 16 mA per pin, 50 mA combined)
# ---------------------------------------------------------------------------------------------
V33 = 3.3
loads = {
    "P1_CHG_EN (R429 2.7k, R430 33.2k->U407 EN, R183 1M->gate)": V33 / 2.7e3 + V33 / 33.2e3,
    "P2_CHG_EN (R459 2.7k, R460 33.2k)": V33 / 2.7e3 + V33 / 33.2e3,
    "SL_SW_EN (R1211 4.7k, R1201 4.7k->IN, D1205->R1213 22k)": V33 / 4.7e3 + (V33 - 0.3) / 22e3,
    "CHG_VABS (R113 2.2k)": V33 / 2.2e3,
    "ICHG_A_EN (R180 2.7k, R187 1M)": V33 / 2.7e3,
    "AM_EN (R1402 4.7k)": V33 / 4.7e3,
    "BTN_LED (R1703 2.2k)": V33 / 2.2e3,
}
tot = 0
for k, v in loads.items():
    tot += v
    p("C12.1", f"{k}: {v*1000:.2f} mA (<= 16 mA)")
p("C12.2", f"all lines high: {tot*1000:.1f} mA vs 50 mA combined")
print("=" * 100)
