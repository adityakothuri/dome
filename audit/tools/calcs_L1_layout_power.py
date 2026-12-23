#!/usr/bin/env python3
"""L1_layout_power: hand calcs (losses, temperatures, IPC capacities, via capacity, Kelvin-error impact).
Run from the repo root:  python3 audit/tools/calcs_L1_layout_power.py > audit/tools/calcs_L1_layout_power_out.txt
Every line prints inputs, equation, source and result, tagged [C-nn]. Datasheet numbers are read from
refs/datasheets/txt/<part>.txt at the line given; the PDF page is looked up from the '=== PAGE' markers.
Values read from a figure (not text) say 'figure read' and the page."""
import math, re

def page(fn, line):
    txt = open(f"refs/datasheets/txt/{fn}.txt").read()
    if "=== PAGE" not in txt:          # pdftotext form-feed pages
        return txt.split("\n")[:line - 1].__str__().count("\\x0c") + 1
    p = None
    for i, l in enumerate(open(f"refs/datasheets/txt/{fn}.txt"), 1):
        m = re.match(r"=== PAGE (\d+) ===", l)
        if m:
            p = int(m.group(1))
        if i == line:
            return p
def src(fn, line):
    return f"refs/datasheets/txt/{fn}.txt:{line} (PDF p.{page(fn, line)})"
def say(tag, s):
    print(f"[{tag}] {s}")

# ---------------- datasheet values (each with its line)
BSC_R45 = 8.5e-3;  BSC_R45_src = src("bsc070n10ls5", 149)    # RDS(on) max at VGS 4.5 V (line 148-149 table)
BSC_R10 = 7.0e-3;  BSC_R10_src = src("bsc070n10ls5", 147)    # RDS(on) max at VGS 10 V
BSC_QGD = 8e-9;    BSC_QGD_src = src("bsc070n10ls5", 183)    # Qgd max
BSC_QG = 20e-9;    BSC_QG_src = src("bsc070n10ls5", 186)     # Qg max 0..4.5 V
BSC_QOSS = 54e-9;  BSC_QOSS_src = src("bsc070n10ls5", 190)   # Qoss max at 50 V
BSC_VPL = 3.2;     BSC_VPL_src = src("bsc070n10ls5", 187)    # plateau typ
BSC_RG = 1.0;      BSC_RG_src = src("bsc070n10ls5", 150)     # gate resistance typ
K_HOT = 1.4        # RDS(on) at Tj 100 C normalised to 25 C: figure read, bsc070n10ls5.pdf p.8 Diagram 9
FSW = 250e3;       FSW_src = src("bq25756", 804)             # RFSW_SYNC 133k (R118 = 133k) -> 250 kHz typ
R_DRV_ON = 3.4;    R_DRV_src = src("bq25756", 812)           # HIDRV/LODRV pull-up 3.4 ohm typ
R_DRV_OFF = 1.0;   R_DRVoff_src = src("bq25756", 815)        # pull-down 1.0 ohm typ
V_DRV = 5.0        # REGN / DRV_SUP 5 V (driver test condition, same lines)
L_DCR = 16.5e-3;   L_DCR_src = src("srp1265a", 105)          # SRP1265A-100M DCR max
TPS_ETA_5A = 0.965; TPS_ETA_98 = 0.95   # figure read, tps56837.pdf p.9 Fig 5-17 (VIN 12 V, VOUT 5 V, 500 kHz): ~96.5 % at 5 A, ~95 % at 8-10 A
NTM_R10 = 6.1e-3;  NTM_src = src("ntmfs5c670nl", 86)         # NTMFS5C670NL RDS(on) max VGS 10 V
NTM_K = 1.4        # ASSUMED same normalisation as the BSC curve (ntmfs5c670nl.pdf normalised-RDS figure not read)
BTG_R150 = 33e-3;  BTG_src = src("btg7016a-1epw", 223)       # BTG7016A RDS(ON) max at 150 C
BTG_R25 = 18e-3;   BTG25_src = src("btg7016a-1epw", 222)
BTG_RTHJA = 34.8;  BTG_RTH_src = src("btg7016a-1epw", 611)
BQ_RTHJA = 29.4;   BQ_RTH_src = src("bq25756", 417)
TPS_RTHJA_EVM = 30.0; TPS_RTH_src = src("tps56837", 271)
NTM_RTHJA = 41.0;  NTM_RTH_src = src("ntmfs5c670nl", 55)
FUSE_R = 7.59e-3   # F301/F321/F401/F431 cold resistance, from the BOM value field (audit/blocks/ALL.txt, F301 line); fuse datasheet not re-read here

say("C-00", "datasheet values: BSC070N10LS5 RDS(on) max 8.5 mohm @4.5 V " + BSC_R45_src + ", 7.0 mohm @10 V " + BSC_R10_src +
    f"; Qgd max 8 nC {BSC_QGD_src}; Qg max 20 nC {BSC_QG_src}; Qoss max 54 nC {BSC_QOSS_src}; plateau 3.2 V {BSC_VPL_src}; RG 1.0 ohm {BSC_RG_src}; "
    f"hot factor 1.4 at Tj 100 C (figure read, bsc070n10ls5.pdf p.8 Diagram 9). BQ25756 fSW 250 kHz at 133k {FSW_src}; driver 3.4 / 1.0 ohm {R_DRV_src}. "
    f"SRP1265A-100M DCR max 16.5 mohm {L_DCR_src}. NTMFS5C670NL 6.1 mohm max {NTM_src}. BTG7016A RDS(ON) 18 mohm typ 25 C {BTG25_src}, 33 mohm max 150 C {BTG_src}, RthJA 34.8 K/W {BTG_RTH_src}. "
    f"BQ25756 RthJA 29.4 K/W {BQ_RTH_src}; TPS56837 effective RthJA 30 K/W on TI EVM {TPS_RTH_src}; NTMFS RthJA 41 K/W (650 mm2 2 oz pad) {NTM_RTH_src}.")

# ---------------- IPC-2221B and via capacity
def ipc_I(w_mm, t_mm, dT, outer):
    k = 0.048 if outer else 0.024
    A = (w_mm / 0.0254) * (t_mm / 0.0254)
    return k * dT ** 0.44 * A ** 0.725
def ipc_w(I, t_mm, dT, outer):
    k = 0.048 if outer else 0.024
    A = (I / (k * dT ** 0.44)) ** (1 / 0.725)
    return A / (t_mm / 0.0254) * 0.0254
say("C-01", "IPC-2221B: I = k dT^0.44 A^0.725 (A mil2; k 0.048 outer, 0.024 inner). IPC-2152 charts are NOT on file: no IPC-2152 number below is verified. dT = 20 K (45 C box air -> 65 C copper).")
for I in (6.7, 7.4, 8.5, 9.8, 12.6):
    say("C-02", f"{I:5.1f} A at dT 20 K needs: outer 2 oz (0.070 mm) {ipc_w(I, 0.070, 20, True):.2f} mm; inner 0.5 oz (0.0152 mm) {ipc_w(I, 0.0152, 20, False):.2f} mm; "
                f"outer with the inner-layer k (conservative stand-in for IPC-2152 still air) {ipc_w(I, 0.070, 20, False):.2f} mm")
d, p, Lz = 0.30, 0.018, 1.58
A_barrel = math.pi * p * (d + p)        # mm2
A_mil2 = A_barrel / 0.0254 ** 2
say("C-03", f"via 0.30 mm drill, 18 um wall (JLC average plating, state/datasheets/jlcpcb_capabilities.md line 20, a designer copy, UNVERIFIED primary): barrel {A_barrel:.4f} mm2 = {A_mil2:.1f} mil2; "
            f"IPC-2221B inner k at 20 K -> {0.024*20**0.44*A_mil2**0.725:.2f} A; TI rule of thumb 1 to 2 A per 10-mil via at 1 oz (bq25756.pdf p.71 Table 9-1, txt line 4510)")
R_via = 2.02e-8 * Lz * 1e-3 / (A_barrel * 1e-6)
say("C-04", f"via resistance through 1.58 mm at 65 C: {R_via*1e3:.2f} mohm; at 3.04 A (worst via, VBAT_SYS into U1001.8): {3.04**2*R_via*1e3:.1f} mW; at 3.65 A (CHG_LINK B.Cu feed): {3.65**2*R_via*1e3:.1f} mW")

# ---------------- charger stage loss, buck mode (PV 36 V Vmp ASSUMED in FACTS F4; battery 14.4 V; ICHG 8.44 A design ceiling)
Vin, Vo, Io = 36.0, 14.4, 8.44
D = Vo / Vin
R_hot = BSC_R45 * K_HOT
P_q101 = Io ** 2 * D * R_hot
P_q102 = Io ** 2 * (1 - D) * R_hot
P_q104 = Io ** 2 * R_hot          # boost high side held on in buck mode
Ig_on = (V_DRV - BSC_VPL) / (R_DRV_ON + BSC_RG); Ig_off = BSC_VPL / (R_DRV_OFF + BSC_RG)
t_r = BSC_QGD / Ig_on; t_f = BSC_QGD / Ig_off
P_sw = 0.5 * Vin * Io * (t_r + t_f) * FSW
P_oss = BSC_QOSS * Vin * FSW      # Qoss of the switching pair charged/discharged once per cycle (order-of-magnitude)
P_L = Io ** 2 * L_DCR * 1.2       # 1.2: copper TCR at ~70 C (0.00393/K x 50 K)
P_gate_ic = 2 * BSC_QG * FSW * (Vin - V_DRV)   # REGN LDO drops VAC to 5 V for the two switching gates (bq25756: REGN from VAC; UNVERIFIED path)
P_R101 = 7.4 ** 2 * 2e-3; P_R102 = Io ** 2 * 5e-3
say("C-05", f"charger buck mode Vin {Vin} V (ASSUMED Vmp, FACTS F4), Vbat {Vo} V, I {Io} A, D {D:.2f}, RDS hot {R_hot*1e3:.1f} mohm (8.5 x 1.4)")
say("C-05", f"  Q101 cond I^2 D R = {P_q101:.2f} W; Q102 cond I^2 (1-D) R = {P_q102:.2f} W; Q104 (held on) I^2 R = {P_q104:.2f} W")
say("C-05", f"  Q101 switching 0.5 V I (tr+tf) fsw: Ig_on {(Ig_on):.2f} A, Ig_off {Ig_off:.2f} A, tr {t_r*1e9:.1f} ns, tf {t_f*1e9:.1f} ns -> {P_sw:.2f} W; Qoss V fsw {P_oss:.2f} W (body-diode reverse recovery: Qrr not read, BLIND)")
say("C-05", f"  L101 DCR {L_DCR*1e3} mohm x1.2 -> {P_L:.2f} W (core loss BLIND, no core-loss data in srp1265a.txt); IC gate-drive LDO {P_gate_ic:.2f} W; R101 {P_R101:.2f} W; R102 {P_R102:.2f} W")
P_chg = P_q101 + P_q102 + P_q104 + P_sw + P_oss + P_L + P_gate_ic + P_R101 + P_R102
Pout = Vo * Io
say("C-05", f"  charger stage total {P_chg:.2f} W for {Pout:.0f} W out -> efficiency {Pout/(Pout+P_chg)*100:.1f} %; cross-check bq25756.pdf p.15 Fig 5-1 (VBAT 20 V, 36 Vin, ~8 A, figure read ~96 %): "
            f"96 % of {Pout:.0f} W would be {Pout*(1/0.96-1):.2f} W")

# ---------------- charge path from the charger output to one pack at 8.5 A
Ic = 8.5
P_path = {"JP101 1 mohm": Ic**2*1e-3, "Q108+Q109 2 x 7.0 mohm x1.4 (LM74800 gate drive assumed >= 10 V)": 2*Ic**2*BSC_R10*K_HOT,
          "R317 5 mohm": Ic**2*5e-3, "Q307+Q308 2 x 6.1 mohm x1.4": 2*Ic**2*NTM_R10*NTM_K, "F301 7.59 mohm (cold)": Ic**2*FUSE_R,
          "copper CHG_BAT+CHG_LINK+CHG_OVP_MID+CHG_BUS+A1_CHG_IN+A1_DC_MID+PK_A1(charge) (layout_L1_paths_out.txt)": 0.224+0.206+0.02+0.10+0.10+0.05+0.35}
for k, v in P_path.items():
    say("C-06", f"charge path at {Ic} A: {k}: {v:.2f} W")
P_cpath = sum(P_path.values())
say("C-06", f"charge path total {P_cpath:.2f} W")

# ---------------- discharge, worst case one pack alone 12.6 A, Pi rail 9.8 A at the buck limit, dish 6.7 A
Id = 12.6
P_dis = {"F301 7.59 mohm": Id**2*FUSE_R, "Q305 || Q306 (6.3 A each) 6.1 mohm x1.4": 2*(Id/2)**2*NTM_R10*NTM_K, "R501 1 mohm": Id**2*1e-3,
         "copper PK_A1 (1.02 W) + BAT_BANK (0.13) + VBAT_SYS (1.20) (layout_L1_paths_out.txt)": 1.02+0.13+1.20,
         "BTG7016A at 6.7 A, 33 mohm (150 C max)": 6.7**2*BTG_R150, "JP1201 1 mohm": 6.7**2*1e-3, "copper SL_VIN+SL_OUT": 0.03,
         "TPS56837 at 9.8 A, eta 95 % (figure read)": 5.1*9.8*(1/TPS_ETA_98-1), "copper PI_SW+PI_5V_BUCK+PI_5V_ANODE+5V_PI": 0.20+0.18+0.02+0.10,
         "Q1001 BSC014N04LS 1.9 mohm @4.5 V (BOM rating) x1.4": 9.8**2*1.9e-3*1.4, "JP1002 1 mohm": 9.8**2*1e-3, "GND planes": 0.25}
for k, v in P_dis.items():
    say("C-07", f"discharge worst (12.6 A one pack): {k}: {v:.2f} W")
P_d = sum(P_dis.values())
say("C-07", f"discharge worst total on the board {P_d:.2f} W")
P_typ = {"bank 5.5 A typical (FACTS F9): fuse + Dd FETs + R501 + copper scaled by (5.5/12.6)^2": (P_dis['F301 7.59 mohm'] + P_dis['Q305 || Q306 (6.3 A each) 6.1 mohm x1.4'] + P_dis['R501 1 mohm'] + 2.35) * (5.5/12.6)**2,
         "TPS56837 at 3 A (Pi 5 typical, ASSUMED), eta ~96.5 %": 5.1*3*(1/TPS_ETA_5A-1), "BTG7016A at 2.5 A (dish typical, ASSUMED), 25 mohm": 2.5**2*0.025}
say("C-08", "typical night: " + "; ".join(f"{k} {v:.2f} W" for k, v in P_typ.items()) + f"; total {sum(P_typ.values()):.2f} W")

# ---------------- temperatures (model stated; every coefficient ASSUMED, no enclosure thermal data on file)
A_board = 21687e-6   # m2, layout_L1_out.txt A-04
for h in (6.0, 10.0):
    for name, P in (("noon worst (charger 8.44 A + charge path + Pi 5 A + dish 5 A)", P_chg + P_cpath + 5.1*5*(1/TPS_ETA_5A-1) + 5.0**2*0.025 + 0.3),
                    ("night worst (12.6 A one pack)", P_d), ("night typical", sum(P_typ.values()))):
        dT = P / (h * 2 * A_board)
        say("C-09", f"board mean rise over box air = P / (h x 2 x A_board): {name}: P {P:.1f} W, h {h} W/m2K (still air + radiation, ASSUMED), A_board {A_board*1e6:.0f} mm2 -> {dT:.0f} K (board at {45+dT:.0f} C in 45 C box air)")
# hot parts: junction = board mean + P x (part-to-board resistance). Part-to-board resistance is not on file for this copper: use RthJA from the datasheets' own test boards as the bound.
for name, P, R, src_ in (("Q104 (CHG_OUT tab, no vias)", P_q104, NTM_RTHJA, "NTMFS 650 mm2 2 oz figure used as a proxy for TDSON-8; BSC070N10LS5 RthJA not read"),
                         ("Q108 / Q109 each", Ic**2*BSC_R10*K_HOT, NTM_RTHJA, "same proxy"),
                         ("U101 BQ25756 (gate LDO + quiescent)", P_gate_ic + 0.05, BQ_RTHJA, BQ_RTH_src),
                         ("U1001 TPS56837 at 5 A", 5.1*5*(1/TPS_ETA_5A-1), TPS_RTHJA_EVM, TPS_RTH_src),
                         ("U1001 TPS56837 at 9.8 A", 5.1*9.8*(1/TPS_ETA_98-1), TPS_RTHJA_EVM, TPS_RTH_src),
                         ("U1201 BTG7016A at 6.7 A, 33 mohm", 6.7**2*BTG_R150, BTG_RTHJA, BTG_RTH_src)):
    say("C-10", f"{name}: P {P:.2f} W x RthJA {R} K/W = +{P*R:.0f} K over local air ({src_}); in a 45 C box: Tj ~ {45+P*R:.0f} C before the board-heating term of C-09")
# Kelvin-error impact (from layout_L1_out.txt E-04)
say("C-11", "input sense: ACN pin tap 1.46 mV below the R101 pad at 7.4 A = +9.9 % on IAC (ACP-ACN reads 16.26 mV for a true 14.8 mV): input current limit and the IBUS ADC read ~10 % high")
say("C-11", "output sense: SRP tap 2.33 mV above the R102 pad at 8.5 A = +5.5 % on ICHG (SRP-SRN reads 44.8 mV for a true 42.5 mV): charge current regulates ~5 % low; the copper TCR (0.39 %/K) makes the error drift with temperature")

# ---------------- C-12: the 12.6 A design current vs the 10 A pack fuse, and the necks re-scaled to lower currents
say("C-12", "F301/F321/F401/F431: Littelfuse LP-Mini 10 A (audit/blocks/ALL.txt line 164); opening time at 110 % of rating 360,000 s min, at 135 % 0.75 s min / 120 s max "
            "(refs/datasheets/txt/littelfuse_lpmini_0891.txt lines 27-31, PDF p.1); temperature rerating curve on the same sheet (figure, not read)")
say("C-12", f"12.6 A worst bank draw from one pack = {12.6/10*100:.0f} % of the 10 A fuse: between the 110 % (hours) and 135 % (<=120 s) points -> a single pack cannot deliver 12.6 A for long; the fuse, not the copper, bounds the sustained current near 10-11 A")
I_real = 5.0 + 25.5 / 0.965 / 11.0 + 0.3
say("C-12", f"realistic one-pack night load (ASSUMED): Starlink 5 A (FACTS F9) + Pi 5 V 5 A x 5.1 V / 0.965 / 11 V pack low = {25.5/0.965/11:.2f} A + 0.3 A rest = {I_real:.1f} A")
for name, m126, P126, dT126 in (("PK_A1 discharge", 0.26, 1.025, 11.3), ("PK_A2 discharge", 0.28, 0.795, 8.5), ("P1_PK discharge", 0.29, 0.799, 11.3),
                                ("P2_PK discharge", 0.22, 1.152, 20.7), ("BAT_BANK from P1", 0.42, 0.340, 3.6), ("VBAT_SYS", 0.75, 1.197, 10.9)):
    out = []
    for I in (10.0, I_real):
        s = I / 12.6
        out.append(f"at {I:.1f} A: IPC margin {m126/s:.2f}, copper loss {P126*s*s:.2f} W, local rise {dT126*s*s:.1f} K")
    say("C-12", f"{name} (12.6 A: margin {m126}, {P126} W, {dT126} K, layout_L1_paths_out.txt): " + "; ".join(out))
for name, m98, P98, dT98 in (("PI_SW", 0.29, 0.200, 10.7), ("PI_5V_BUCK", 0.62, 0.184, 3.3)):
    s = 5.0 / 9.8
    say("C-12", f"{name} at the 5 A Pi design load instead of the 9.8 A valley limit: IPC margin {m98/s:.2f}, copper loss {P98*s*s:.3f} W, local rise {dT98*s*s:.1f} K")
s = 8.2 / 8.2
say("C-12", "CHG_SW1 Q101 source strip (w_eff 0.57 mm, 8.2 A, 104 mW, 2.5 K): carried at full charge current every on-time; margin 0.44 (layout_L1_paths_out.txt line 59)")

# ---------------- C-13: series resistance between the FB sense point (R102.2 / CHG_BAT) and pack A1 at the charge current
R_chain = {"JP101": 1e-3, "Q108+Q109 (7.0 mohm max x1.4 each)": 2 * BSC_R10 * K_HOT, "R317": 5e-3, "Q307+Q308 (6.1 mohm max x1.4 each)": 2 * NTM_R10 * NTM_K,
           "F301 (cold)": FUSE_R, "copper (1.05 W / 8.5^2, C-06)": 1.05 / 8.5 ** 2}
Rt = sum(R_chain.values())
say("C-13", "FB top R110.1 sits on CHG_BAT at R102.2 (layout_L1_out.txt E-05/E-06); series path to the pack: " + ", ".join(f"{k} {v*1e3:.1f} mohm" for k, v in R_chain.items()))
for I in (8.5, 4.0, 1.0):
    say("C-13", f"  at {I} A: pack terminal sits {I*Rt*1e3:.0f} mV below the regulated CHG_BAT point (total {Rt*1e3:.1f} mohm)")
