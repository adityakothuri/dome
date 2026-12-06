#!/usr/bin/env python3
"""Board thermal estimate, netlist V6d (THM-001, THM-003, THM-004, REL-010). Output: state/calcs/thermal.md

V6d rewrite (2 Dec 2026): CURRENT PART SET ONLY. The hot parts left after D-029 / D-030 and the V6d timer removal are the
charger (BQ25756, four BSC070N10LS5 FETs, SRP1265A inductor, two 5 mohm sense resistors), the ideal-diode FETs
(twelve NTMFS5C670NL on the pack nodes under LM74700 control, BSC014N04LS on the Pi rail) and the two SQJA36EP of the
always-on load disconnect, the Pi buck (TPS56837 + MWSA1004S inductor) and the dish switch BTG7016A-1EPW. The 30 V
converter, LM74910 breaker, port switches, spare outputs, always-on supply and MCU rows of the previous issue are gone
(git a91b361 holds it, with its enclosure / lid model, firmware thresholds and bring-up thermocouple list).

Environment, the thermal calc's own: inside air 70 C, board 85 C at the board-cooled parts (the PROPOSAL 'internal
temperature to design to' of the previous issue's section 3.3: 70 C is the Pi's rated limit, 85 C the top of the
-40 to +85 C part rating). The ground truth's own point (16.5: 45 C inside a sealed box) is given beside it, with the
board taken 15 C above the air as in the design-to pair (ASSUMED). The box model itself is NOT re-run here.
Limit: each junction at least 20 C under its maximum (ground truth 16.5); inductors at their stated operating limit.

V7 calcs (3 Dec 2026): netlist V7. The load disconnect (U601, Q601 / Q602 SQJA36EP) is cut (D-033): its rows are gone and the
script stops if Q601 comes back. The dock charge paths are LM74800 + a back-to-back NTMFS5C670NL pair (D-032): new rows for Q405 / Q408
(and Q435 / Q438) at the charger's Pi ceiling into one dock; fourteen NTMFS5C670NL in the netlist. L1001 overload row: no stocked
3.3 uH inductor of the same class or one size up with a datasheet on file removes it (section 3), so the exception stays.

Every constant names the repo file (and section or datasheet page) it comes from. ASSUMED = not in any repo file.
[calc] = arithmetic here. NOT FOUND = looked for, not in the repo. The charger loss model and its constants are copied
unchanged from the previous issue (TI equations, bq25756.md section 8.3). Paper estimate; marks no requirement passing.
"""
import math
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
NL = yaml.safe_load((ROOT / "state/intent_netlist.yaml").read_text())
NETS, COMP = NL["nets"], NL["components"]
CHECKS = []


def stop(msg):
    print("STOP:", msg)
    sys.exit(1)


def check(text, ok):
    CHECKS.append((text, ok))
    if not ok:
        stop(text)


def grab(path, pattern, what):
    m = re.search(pattern, (ROOT / path).read_text())
    if not m:
        stop(f"{path}: no line for {what}")
    return m


# ================================================================ inputs: charger (B1), copied from the previous issue
# ================================================================ inputs: charger (B1)
# state/calcs/charger_bq25756.md
VOUT = 13.5                     # section 1: hold level, the task's operating points
FSW = (250e3, 288e3)            # section 6: 250 kHz, tolerance 212 to 288 kHz (typ, worst for switching loss)
L_CHG = 10e-6                   # section 6; srp1265a.md section 5: +/-20 %
R_SNS = 5e-3                    # sections 2, 3: RBAT_SNS and RAC_SNS both 5 mohm
# state/datasheets/bsc070n10ls5.md (page of the Infineon datasheet)
RDS45 = (7.7e-3, 8.5e-3)        # section 5 (p.4): RDS(on) at VGS 4.5 V, typ / max, 25 C
RDS10 = (6.0e-3, 7.0e-3)        # section 5 (p.4): at VGS 10 V (PV reverse FET, 12 V zener gate, pv_input.md section 3)
RDS_HOT = 1.65                  # section 5 (p.8) [curve]: factor at Tj 125 C, drawn for VGS 10 V
QGD = (6e-9, 8e-9)              # section 5 (p.4)
QGS = 7e-9                      # section 5 (p.4), typ only
QG45 = (16e-9, 20e-9)           # section 5 (p.4): 0 to 4.5 V; the 5 V figure is NOT FOUND, scaled x 5 / 4.5 [calc]
VPLT = 3.2                      # section 5 (p.4), typ only
RG = (1.0, 1.5)                 # section 5 (p.4)
QOSS = (41e-9, 54e-9)           # section 5 (p.4): at 50 V; used unscaled at every input voltage (high side at 36 V and 18 V)
QRR = (12e-9, 24e-9)            # section 5 (p.5)
VF = (0.9, 1.1)                 # section 5 (p.5): body diode at 40 A (high for 8 A, kept)
RJC_070 = (0.9, 1.5)            # section 10 (p.3)
RJA_070 = 50.0                  # section 10 (p.3): 6 cm2 of 70 um copper, still air
TJ_070 = 150.0                  # section 3 (p.3)
# state/datasheets/bq25756.md (page of the TI datasheet)
R_ON, R_OFF = 3.4, 1.0          # section 5.9 (p.12): driver turn-on / turn-off resistance, typ
VREGN = (5.0, 4.8)              # section 5.9 (p.11): 5 V typ, 4.8 V min at 20 mA
TDEAD = 45e-9                   # section 5.9 (p.12)
IQ_VAC = (0.75e-3, 3e-3)        # section 5.8 (p.8): 0.75 mA typ NOT switching. Switching figure NOT FOUND: worst ASSUMED 3 mA
PSIJB_BQ, RJA_BQ = 9.8, 29.4    # section 10 (p.7)
TJ_BQ = 150.0                   # section 3 (p.6) abs max; recommended 125 C (p.7)
# state/datasheets/srp1265a.md (Bourns p.1)
DCR_CHG = (13.2e-3, 16.5e-3)    # section 5: 10 uH, typ / max at 25 C
IRMS_CHG = 10.0                 # section 5: current for a 40 C rise
T_IND = 150.0                   # section 4: operating limit, self-heating included
IND_L, IND_W, IND_H = 13.5e-3, 12.5e-3, (5.9e-3, 6.5e-3)   # section 1: body, height 6.2 +/- 0.3 mm
CU_TC = 0.00393                 # ASSUMED: copper resistance coefficient per C (physical constant, not in a repo file)

# ================================================================ inputs: reference point for the charger's core-loss estimate
# The only core-loss figure in the repo is for the 6.8 uH SRP1265A of the 30 V converter that D-022 removed: 0.18 W at 10.5 V in, 30 V out
# (state/calcs/boost_lm5123.md section 14, TI's generic fit; frequency section 3, inductance section 4). The converter is gone; the figure is
# kept ONLY as the point core_est() scales the charger inductor from. Bourns gives no core-loss data (srp1265a.md NOT FOUND).
P_CORE_REF, V_CORE_REF = 0.18, (10.5, 30.0)
F_CORE_REF, L_CORE_REF = 434.6e3, 6.8e-6

R_CONTACT = (5e-3, 10e-3)       # per contact. Max: 10 mohm initial, Molex PS-5556 p.10 (battery_side.md section 5; HCS figure NOT FOUND). Typ 5 mohm ASSUMED (pi_rail.md section 2)
# PV fuse F201 = Littelfuse 0451010.MRL (state/intent/B02_pv_input.yaml). Nominal cold resistance 5.6 mohm, "measured at 10% of rated current, 25 C"
# (refs/datasheets/txt/littelfuse_451_453.txt p.2, 10 A row and note; state/datasheets/connectors.md section 10.3). The sheet has no voltage-drop
# column and no resistance at rated current: the HOT figure is NOT FOUND. Worst column: ASSUMED = cold x the hot / cold ratio of the main fuse F301
# (9.70 / 7.59 = 1.28, calcs/battery_side.md section 5), a different fuse family.
R_FUSE_COLD = 5.6e-3
R_FUSE = (R_FUSE_COLD, R_FUSE_COLD * 9.70 / 7.59)

def core_est(rip, L, fsw):
    """Core loss of the 10 uH SRP1265A. Bourns gives no core-loss data (srp1265a.md NOT FOUND).
    Scaled from the only figure in the repo: 0.18 W for the 6.8 uH part of the same series in the removed 30 V converter at 10.5 V in
    (boost_lm5123.md section 14, TI's generic fit). Flux swing ~ L x dI / N, N ~ sqrt(L). Exponents ASSUMED."""
    rip_b = V_CORE_REF[0] * (1 - V_CORE_REF[0] / V_CORE_REF[1]) / (L_CORE_REF * F_CORE_REF)
    br = (L * rip) / (L_CORE_REF * rip_b) / math.sqrt(L_CHG / L_CORE_REF)
    fr = fsw / F_CORE_REF
    vals = [P_CORE_REF * fr ** a * br ** b for a in (1.2, 1.6) for b in (2.0, 2.5)]
    return P_CORE_REF * fr ** 1.4 * br ** 2.2, 2.0 * max(vals)


R_SNS_AC = 2e-3   # D-069 (4 Dec 2026): RAC_SNS R101 is 2 mohm (key name kept)


def chg_boost(vin, iin, w):
    """D-072 (critic 2026-12-04_D062_D067 L2): boost-mode loss budget at the low input floor (D-064), same device constants as chg(); in boost
    Q1 is on, Q2 off, Q4 (low side, SW2) switches at D = 1 - VIN / VOUT, Q3 (high side, SW2) is the synchronous FET (bq25756.txt Table 6-1 p.21).
    The equations are the buck ones of section 8.3 mirrored to the boost leg [calc]: the datasheet prints them for buck only."""
    fsw, L = FSW[w], (L_CHG, 0.8 * L_CHG)[w]
    rds = RDS45[w] * RDS_HOT
    D = 1 - vin / VOUT
    rip = vin * D / (fsw * L)
    irms2 = iin ** 2 + rip ** 2 / 12
    iv, ip = max(iin - rip / 2, 0.0), iin + rip / 2
    qsw = QGD[w] + QGS
    ion = (VREGN[w] - VPLT) / (R_ON + RG[w])
    ioff = VPLT / (R_OFF + RG[w])
    ton, toff = qsw / ion, qsw / ioff
    r = {}
    r["Q1 conduction (on all the time)"] = irms2 * rds
    r["Q4 conduction"] = D * irms2 * rds
    r["Q4 switching (V x I overlap, at VOUT)"] = 0.5 * VOUT * (iv * ton + ip * toff) * fsw
    r["Q4 output charge"] = 0.5 * VOUT * QOSS[w] * fsw
    r["Q3 conduction"] = (1 - D) * irms2 * rds
    r["Q3 reverse recovery"] = VOUT * QRR[w] * fsw
    r["Q3 dead time"] = VF[w] * (iv + ip) * fsw * TDEAD
    r["L copper"] = irms2 * DCR_CHG[w] * (1 + CU_TC * ((100, 125)[w] - 25))
    r["L core (ESTIMATE)"] = core_est(rip, L, fsw)[w]
    qg = QG45[w] * 5.0 / 4.5
    r["BQ25756: REGN LDO drop"] = max(vin - VREGN[w], 0.0) * 2 * qg * fsw
    r["BQ25756: gate energy in the drivers"] = VREGN[w] * 2 * qg * fsw
    r["RAC_SNS 2 mohm"] = iin ** 2 * R_SNS_AC
    g = dict(Q1=r["Q1 conduction (on all the time)"], Q4=r["Q4 conduction"] + r["Q4 switching (V x I overlap, at VOUT)"] + r["Q4 output charge"],
             Q3=r["Q3 conduction"] + r["Q3 reverse recovery"] + r["Q3 dead time"], L=r["L copper"] + r["L core (ESTIMATE)"],
             IC=r["BQ25756: REGN LDO drop"] + r["BQ25756: gate energy in the drivers"], total=sum(r.values()), ip=ip, D=D)
    return r, g


def chg(vin, iout, w):
    """Buck-mode loss budget, TI equations (18) to (34), bq25756.md section 8.3 (p.62 to p.64). w = 0 typical, 1 worst."""
    fsw, L = FSW[w], (L_CHG, 0.8 * L_CHG)[w]
    rds = RDS45[w] * RDS_HOT
    D = VOUT / vin
    rip = VOUT * (1 - D) / (fsw * L)                       # charger_bq25756.md section 6 (eq. 12)
    irms2 = iout ** 2 + rip ** 2 / 12                      # eq. (20)
    iv, ip = max(iout - rip / 2, 0.0), iout + rip / 2      # eq. (23), (24)
    qsw = QGD[w] + QGS                                     # eq. (26)
    ion = (VREGN[w] - VPLT) / (R_ON + RG[w])               # eq. (27), FET gate resistance added to the driver's
    ioff = VPLT / (R_OFF + RG[w])
    ton, toff = qsw / ion, qsw / ioff                      # eq. (25)
    r = {}
    r["Q1 conduction"] = D * irms2 * rds                   # eq. (19)
    r["Q1 switching (V x I overlap)"] = 0.5 * vin * (iv * ton + ip * toff) * fsw      # eq. (22)
    r["Q1 output charge"] = 0.5 * vin * QOSS[w] * fsw      # eq. (28)
    r["Q2 conduction"] = (1 - D) * irms2 * rds             # eq. (31)
    r["Q2 reverse recovery"] = vin * QRR[w] * fsw          # eq. (33)
    r["Q2 dead time"] = VF[w] * (iv + ip) * fsw * TDEAD    # eq. (34)
    r["Q3 conduction (on all the time)"] = irms2 * rds
    r["Q4 (off in buck mode)"] = 0.0
    r["L copper"] = irms2 * DCR_CHG[w] * (1 + CU_TC * ((100, 125)[w] - 25))
    r["L core (ESTIMATE)"] = core_est(rip, L, fsw)[w]
    r["RBAT_SNS 5 mohm"] = iout ** 2 * R_SNS
    n = (2, 4)[w]                                          # FETs whose gates switch: buck leg only / all four (bsc070n10ls5.md concern 1)
    qg = QG45[w] * 5.0 / 4.5
    r["BQ25756: REGN LDO drop"] = (vin - VREGN[w]) * n * qg * fsw       # bq25756.md section 10 (p.21): PREGN
    r["BQ25756: gate energy in the drivers"] = VREGN[w] * n * qg * fsw  # [calc] all of it booked to the IC
    r["BQ25756: quiescent"] = vin * IQ_VAC[w]
    r["copper and capacitor ESR (ASSUMED)"] = iout ** 2 * (2e-3, 5e-3)[w]
    iin = VOUT * iout / vin
    for _ in range(4):
        r["RAC_SNS 5 mohm"] = iin ** 2 * R_SNS_AC
        r["PV reverse FET"] = iin ** 2 * RDS10[w] * RDS_HOT            # pv_input.md section 3
        r["PV fuse + connector (ASSUMED)"] = iin ** 2 * (R_FUSE[w] + R_CONTACT[w])   # key kept; the fuse is 0451010.MRL, cold figure from its datasheet, hot ASSUMED
        iin = (VOUT * iout + sum(r.values())) / vin
    g = dict(Q1=r["Q1 conduction"] + r["Q1 switching (V x I overlap)"] + r["Q1 output charge"],
             Q2=r["Q2 conduction"] + r["Q2 reverse recovery"] + r["Q2 dead time"],
             Q3=r["Q3 conduction (on all the time)"], Q4=0.0,
             L=r["L copper"] + r["L core (ESTIMATE)"],
             IC=r["BQ25756: REGN LDO drop"] + r["BQ25756: gate energy in the drivers"] + r["BQ25756: quiescent"],
             RBAT=r["RBAT_SNS 5 mohm"], RAC=r["RAC_SNS 5 mohm"], REV=r["PV reverse FET"],
             total=sum(r.values()), iin=iin, rip=rip, ton=ton, toff=toff, D=D)
    return r, g



# ================================================================ V6d: environment
ENV = {"design": (70.0, 85.0), "16.5": (45.0, 60.0)}   # (inside air, board) C. design: previous thermal.md section 3.3 PROPOSAL; 16.5: ground truth, board +15 C ASSUMED
MARGIN = 20.0                                          # C under each junction maximum (ground truth 16.5)
K_CU = 390.0                                           # W/m.K copper
CU_1OZ, CU_INNER = 35e-6, 15.2e-6                      # state/calcs/layer_count.md: JLC04161H-7628 stack-up


def spread_r(w, cu_outer=CU_1OZ, inner=CU_INNER, n_inner=2):
    """Board-cooled part: radial spreading in the copper from a 3 mm radius pad to 15 mm (ASSUMED geometry; previous issue). [calc]
    typ: all layers stitched by vias; worst: outer layers only."""
    t = 2 * cu_outer + (n_inner * inner if w == 0 else 0.0)
    return math.log(15.0 / 3.0) / (2 * math.pi * K_CU * t)


SPREAD = (spread_r(0), spread_r(1))
check(f"board spreading resistance reproduces the previous issue's 6.5 / 9.4 K/W (got {SPREAD[0]:.1f} / {SPREAD[1]:.1f})", round(SPREAD[0], 1) == 6.5 and round(SPREAD[1], 1) == 9.4)

# ================================================================ V6d: currents READ from the netlist and the owning calcs
r114 = float(re.match(r"([0-9.]+)k", COMP["R114"]["value"]).group(1))
ICHG_PIN = 52.0 / (r114 * 0.99)                        # bq25756.md KICHG 52 A x kohm max (p.8), 1 % resistor
ICHG_FW = float(grab("state/calcs/energy_v6.md", r"\| Charge ceiling \| ([0-9.]+) A with the Pi's register writes", "Pi charge ceiling").group(1))
# D-065 (4 Dec 2026): the energy file now carries the lower of the loop (7.50 A) and the typical pin (7.34 A); the thermal bound is the pin's TOP in any
# state (calcs/ichg_hw_ceiling.md, 'any dock line high' max), or the old 7.50 A, whichever is higher.
ICHG_FW = max(ICHG_FW, 7.50, float(grab("state/calcs/ichg_hw_ceiling.md", r"\| any dock line high[^|]*\| [0-9.]+ \| [0-9.]+ / [0-9.]+ / ([0-9.]+) \|", "pin ceiling top").group(1)))
# V6e: the pack nets' i is now the fuse-held copper current; the pack limits are READ from the notes (records, D-018 line 184)
I_PACK_A = float(re.search(r"pack limit ([0-9.]+) A, [0-9.]+ A polyswitch", NETS["BATA1_P"]["note"]).group(1))   # 7 A: LF-H (record)
I_WING = float(re.search(r"Dock pack BatterySpace product 266 \(.*?\): ([0-9.]+) A continuous rating", COMP["F401"]["note"]).group(1))   # 7 A (D-044 re-named the dock pack in the F401 note; was "Wing LF-H pack")
FUSE_A = float(re.match(r"\s*([0-9.]+) A", COMP["F301"]["value"]).group(1))
I_FUSE_HOLD = FUSE_A * (1.10 - 0.0015 * (45.0 + 40.0)) * 1.10   # 110 % holding current re-rated at 45 C (LPM p.1, p.2; fuses_lowprofile.md section 2)
I_PK_NODE = float(NETS["PK_A1"]["i"])                  # V6f: pack node design current, pack + charger through one Dd pair (trace_widths.md 2.2)
check("VLOAD and the load disconnect are cut (V7, D-033)", "VLOAD" not in NETS and "Q601" not in COMP and "U601" not in COMP)
I_PI = float(NETS["+5V_PI"]["i"])                      # 5 A
m = grab("state/calcs/pi_rail.md", r"\*\*([0-9.]+) A at the least, ([0-9.]+) A at the most\*\*", "Pi buck limit")
PI_LIM = float(m.group(2))
PI_IND_OVL = float(grab("state/calcs/pi_rail.md", r"inductor carries up to about ([0-9.]+) A DC continuously", "Pi inductor overload DC").group(1))
SL_FOREVER = float(grab("state/calcs/starlink_hss.md", r"carries at most ([0-9.]+) A for ever", "I2t ceiling").group(1))
_m = grab("state/calcs/starlink_hss.md", r"\*\*Chosen RI2t = ([0-9.]+) k 1 % \(curve ([0-9])\)\*\*", "chosen I2t curve")
SL_RI2T, SL_CURVE = _m.group(1), int(_m.group(2))
SL_DESIGN, SL_BOUND = 5.0, 6.0                         # A: 60 W at 12.0 V and at 10 V (starlink_direct.md section 2)

# ================================================================ V6d: part data
# NTMFS5C670NL (ntmfs5c670nl.md): RDS(on) at VGS 10 V 5.1 typ / 6.1 max mohm at 25 C (p.2); factor 1.6 to 1.7 at 125 C (Figure 5 [curve]);
# RthJC 2.4, RthJA 41 C/W on 650 mm2 2 oz (p.1, Note 2); TJ max 175 C (p.1); ID 12 A at TA 100 C on the RthJA basis (p.1).
# Gate: LM74700 drives about 12 to 13 V in full conduction (lm74700-q1.md, p.13), so the 10 V figures apply.
NT_R, NT_HOT, NT_RJC, NT_RJA, NT_TJ, NT_ID100 = (5.1e-3, 6.1e-3), (1.6, 1.7), 2.4, 41.0, 175.0, 12.0
VAK_REG = (0.020, 0.029)    # V, LM74700 regulated forward V(AK) 13 / 20 / 29 mV (lm74700-q1.md, p.6): the drop held while I x RDS is smaller
# BSC014N04LS (bsc014n04ls.md): 1.9 mohm max at VGS 4.5 V (p.4); Diagram 9 max line 1.4 mohm at 25 C, 2.4 at 150 C [curve] -> x 1.71 hot;
# RthJC 1.3 K/W max, TJ 150 C (pi_rail.md section 11). Loss at 5 A from pi_rail.md section 11: 0.10 typ / 0.145 max W.
B014_R, B014_HOT, B014_RJC, B014_TJ, B014_P5 = 1.9e-3, 2.4 / 1.4, 1.3, 150.0, (0.10, 0.145)
# SQJA36EP (sqja36ep.md): RDS(on) max 1.24 mohm at 25 C / 1.90 at 125 C, VGS 10 V (p.2); RthJC 0.3, RthJA 68 on 1 in2 FR4, TJ 175 C (p.1)
S36_R, S36_RJC, S36_RJA, S36_TJ = (1.24e-3, 1.90e-3), 0.3, 68.0, 175.0
# TPS56837 + MWSA1004S (pi_rail.md section 11 and section 4; tps56837.md section 10): buck IC + inductor 1.08 / 1.36 W at 5 A (TI curve, p.21),
# inductor copper 0.30 / 0.39 W; PsiJB 17.2 K/W, RthJA 30 (EVM) / 68.1 (JEDEC); TJ 150 C. Inductor 9.5 A heat rating, 11.8 mohm max,
# 125 C operating limit; 40 C rise at 9.5 A ASSUMED there.
PI_BUCK_5A, PI_IND_5A = (1.08, 1.36), (0.30, 0.39)
PSIJB_568, TJ_568 = 17.2, 150.0
PI_IND_IRATED, PI_IND_DCR, T_PI_IND = 9.5, 11.8e-3, 125.0
PI_IND_RTH = 40.0 / (PI_IND_IRATED ** 2 * PI_IND_DCR)   # K/W [calc]: 40 C rise at the heat rating (ASSUMED in pi_rail.md section 4)
# BTG7016A-1EPW (btg7016a-1epw.md): RDS(ON) 33 mohm max at 150 C (p.36); RthJA 34.8 K/W JEDEC 2s2p with vias, RthJC 6.3 K/W max (p.12);
# TJ -40 to 150 C (p.10); thermal shutdown 150 / 175 / 200 C (p.46)
BTG_R, BTG_RJA, BTG_RJC, BTG_TJ = 33e-3, 34.8, 6.3, 150.0
# SRP1265A charger inductor: 40 C rise at Irms 10 A, 13.2 mohm typ (srp1265a.md section 5) -> self-cooling resistance [calc]; limit 150 C (section 4)
CHG_IND_RTH = 40.0 / (IRMS_CHG ** 2 * DCR_CHG[0])
check(f"R1001 = 10k (ILIM-1), R1205 = {SL_RI2T}k (I2t curve {SL_CURVE}, starlink_hss.md), R114 read", COMP["R1001"]["value"].startswith("10k") and COMP["R1205"]["value"].startswith(SL_RI2T + "k"))
for ref, part in (("Q305", "NTMFS5C670NL"), ("Q405", "NTMFS5C670NL"), ("Q408", "NTMFS5C670NL"), ("Q435", "NTMFS5C670NL"), ("Q438", "NTMFS5C670NL"), ("U407", "LM74800"), ("U437", "LM74800"),
                  ("Q1001", "BSC014N04LS"), ("U1001", "TPS56837"), ("U1201", "BTG7016A"), ("Q101", "BSC070N10LS5"), ("U101", "BQ25756")):
    check(f"{ref} is {part} in the netlist", part in str(COMP[ref].get("part", "")))
n_id = sum(1 for r, c in COMP.items() if str(c.get("part", "")).startswith("NTMFS5C670NL"))
check(f"sixteen NTMFS5C670NL in the netlist: eight in the four LM74700 discharge pairs, eight in the four LM74800 charge pairs (V7 D-032 docks, D-050 A packs) (found {n_id})", n_id == 16)

# ================================================================ V6d: rows
ROWS = []   # (group, part, case, loss typ, loss worst, path text, T typ, T worst (in the design env), T worst in the 16.5 env, limit, verdict)


def verdict(t, tmax, margin=MARGIN):
    if t > tmax:
        return "OVER MAXIMUM"
    if t > tmax - margin:
        return f"OVER LIMIT (inside {tmax:.0f} C, not {margin:.0f} C under it)"
    return "ok"


def add(group, part, case, p, rpath, ptext, tmax, base="board", margin=MARGIN, xcheck=None):
    """p = (typ, worst) W; rpath = (typ, worst) K/W from the base node; base = 'board' or 'air'.
    xcheck: an independent worst-case temperature (e.g. air + loss x RthJA). Critic 2026-12-06 H4: the verdict is the worse of the two."""
    bi = 1 if base == "board" else 0
    t_des = [ENV["design"][bi] + p[w] * rpath[w] for w in (0, 1)]
    t_gt = ENV["16.5"][bi] + p[1] * rpath[1]
    v = verdict(t_des[1], tmax, margin)
    if xcheck is not None and v == "ok" and verdict(xcheck, tmax, margin) != "ok":
        v = f"cross-check {verdict(xcheck, tmax, margin)} ({xcheck:.0f} C on RthJA)"
    ROWS.append((group, part, case, p, ptext, t_des, t_gt, tmax, margin, v))


def idiode(i, w, r=NT_R, hot=NT_HOT):
    """Ideal-diode FET loss: the LM74700 holds V(AK) at its regulation level until I x RDS(on) is larger (lm74700-q1.md p.14, p.15)."""
    return i * max(VAK_REG[w], i * r[w] * hot[w])


# charger at the no-firmware ceiling and at the Pi's ceiling, 36 V in; and the Pi's ceiling at 18 V (a bound)
CPTS = [("no firmware, 36 V in", 36.0, ICHG_PIN), ("Pi ceiling, 36 V in", 36.0, ICHG_FW), ("Pi ceiling, 18 V in (bound)", 18.0, ICHG_FW)]
CHGR = {lab: (chg(v, i, 0), chg(v, i, 1)) for lab, v, i in CPTS}
for lab, v, i in CPTS:
    g0, g1 = CHGR[lab][0][1], CHGR[lab][1][1]
    for q in ("Q1", "Q2", "Q3"):
        p = (g0[q], g1[q])
        add("charger", f"{q} BSC070N10LS5 ({'buck high side' if q == 'Q1' else 'buck low side' if q == 'Q2' else 'boost-leg high side, on'})", f"{lab}, {i:.2f} A out", p, (RJC_070[0] + SPREAD[0], RJC_070[1] + SPREAD[1]),
            f"board-cooled, RthJC {RJC_070[0]} / {RJC_070[1]} + spreading {SPREAD[0]:.1f} / {SPREAD[1]:.1f} K/W", TJ_070)
    add("charger", "U101 BQ25756", f"{lab}", (g0["IC"], g1["IC"]), (PSIJB_BQ, PSIJB_BQ), f"board + loss x PsiJB {PSIJB_BQ} K/W (bq25756.md section 10, p.7)", TJ_BQ)
    add("charger", "L101 SRP1265A (winding)", f"{lab}", (g0["L"], g1["L"]), (CHG_IND_RTH, CHG_IND_RTH),
        f"air + loss x {CHG_IND_RTH:.0f} K/W (40 C rise at Irms 10 A, DCR typ [calc]); core loss an ESTIMATE", T_IND, base="air", margin=0.0)

# D-072: boost mode at the D-064 floor. Input current at most the ILIM maximum 7.27 A (D-069), typ 6.0 A (one panel's Isc, ASSUMED)
for lab, vin_b, ii in (("boost, 9 V in (floor), input limit", 9.0, (6.0, 7.27)), ("boost, 12 V in (shaded panel)", 12.0, (6.0, 7.27))):
    b0, b1 = chg_boost(vin_b, ii[0], 0)[1], chg_boost(vin_b, ii[1], 1)[1]
    for q, name in (("Q1", "Q1 BSC070N10LS5 (buck high side, ON in boost)"), ("Q4", "Q4 BSC070N10LS5 (boost low side, switching)"), ("Q3", "Q3 BSC070N10LS5 (boost high side, synchronous)")):
        add("charger, boost (D-072)", name, f"{lab}, {ii[0]:.1f} / {ii[1]:.2f} A in", (b0[q], b1[q]), (RJC_070[0] + SPREAD[0], RJC_070[1] + SPREAD[1]),
            f"board-cooled, RthJC {RJC_070[0]} / {RJC_070[1]} + spreading; boost equations mirrored from the buck set [calc]", TJ_070)
    add("charger, boost (D-072)", "L101 SRP1265A (winding)", f"{lab}, peak {b1['ip']:.1f} A worst (Isat 15.5 A)", (b0["L"], b1["L"]), (CHG_IND_RTH, CHG_IND_RTH),
        f"air + loss x {CHG_IND_RTH:.0f} K/W; core loss an ESTIMATE", T_IND, base="air", margin=0.0)
    add("charger, boost (D-072)", "U101 BQ25756", f"{lab}", (b0["IC"], b1["IC"]), (PSIJB_BQ, PSIJB_BQ), f"board + loss x PsiJB {PSIJB_BQ} K/W", TJ_BQ)

# ideal-diode FETs, worst sharing: one FET of a discharge pair carries the whole pack current (ASSUMED; regulated-mode sharing is not shown)
# Critic 2026-12-06 H4: the wing pack's 16 A is a continuous rating (PCM trips at 90 to 110 A), so a dock is not limited at 16 A for ever: the
# 10 A fuse opens between 135 % and 200 % (0.75 to 120 s at 135 %, LPM p.1). The highest current with no promised opening is the 135 % point,
# re-rated; the 45 C figure (the higher one) is used in both environments (conservative).
I_FUSE_135 = FUSE_A * (1.10 - 0.0015 * (45.0 + 40.0)) * 1.35
for lab, i in (("Dd, A pack at its limit (record)", I_PACK_A), ("Dd, any pack at its fuse's 135 % point (45 C; no opening promised below it)", I_FUSE_135),
               ("Dd, pack held at its fuse's 110 % (45 C)", I_FUSE_HOLD), ("Dd, pack node design current (pack + charger feeding the loads, V6f)", I_PK_NODE), ("Dc, charger at the Pi ceiling into one pack", ICHG_FW), ("Dc, charger no firmware", ICHG_PIN)):
    add("ideal diodes", "NTMFS5C670NL (one of the 10 under LM74700)", f"{lab}, {i:.2f} A", (idiode(i, 0), idiode(i, 1)), (NT_RJC + SPREAD[0], NT_RJC + SPREAD[1]),
        f"board-cooled, RthJC {NT_RJC} + spreading; cross-check air + loss x RthJA {NT_RJA} (650 mm2 2 oz): {ENV['design'][0] + idiode(i, 1) * NT_RJA:.0f} C", NT_TJ,
        xcheck=ENV['design'][0] + idiode(i, 1) * NT_RJA)
add("ideal diodes", "Q1001 BSC014N04LS (Pi rail)", f"Pi 5 A", B014_P5, (B014_RJC + SPREAD[0], B014_RJC + SPREAD[1]), "board-cooled, RthJC 1.3 + spreading; loss from pi_rail.md section 11", B014_TJ)
add("ideal diodes", "Q1001 BSC014N04LS (Pi rail)", f"Pi overload at the buck limit, {PI_LIM:g} A", (idiode(PI_LIM, 0, (B014_R, B014_R), (B014_HOT, B014_HOT)), idiode(PI_LIM, 1, (B014_R, B014_R), (B014_HOT, B014_HOT))),
    (B014_RJC + SPREAD[0], B014_RJC + SPREAD[1]), "board-cooled; RDS 1.9 mohm max at 4.5 V x 1.71 hot (Diagram 9 ratio at 10 V, applied to 4.5 V: ASSUMED)", B014_TJ)
# V7 (D-032): dock charge path, LM74800 + back-to-back pair. Q405 / Q435 = DGATE, the ideal-diode FET: the LM74800 regulates V(A)-V(C) at
# 6.8 / 10.5 / 13.4 mV (lm7480.md section 5, p.6) until I x RDS is larger; Q408 / Q438 = HGATE, the load-switch FET, fully on. Gate drive up to
# 14.5 V (lm7480.md section 6, p.6), so the 10 V RDS(on) figures apply. Docks are charged only with the Pi on (EN high), so only the Pi ceiling case.
VAC_7480 = (0.0105, 0.0134)
for lab, i in (("dock charge pair, charger at the Pi ceiling into one dock", ICHG_FW),):
    p405 = (i * max(VAC_7480[0], i * NT_R[0] * NT_HOT[0]), i * max(VAC_7480[1], i * NT_R[1] * NT_HOT[1]))
    p408 = (i ** 2 * NT_R[0] * NT_HOT[0], i ** 2 * NT_R[1] * NT_HOT[1])
    add("dock charge (V7)", "Q405 / Q435 NTMFS5C670NL (LM74800 DGATE, ideal diode)", f"{lab}, {i:.2f} A", p405, (NT_RJC + SPREAD[0], NT_RJC + SPREAD[1]),
        f"board-cooled, RthJC {NT_RJC} + spreading; loss = I x max(V(A)-V(C) regulation 10.5 / 13.4 mV, I x RDS hot) (lm7480.md p.6); cross-check air + loss x RthJA {NT_RJA}: {ENV['design'][0] + p405[1] * NT_RJA:.0f} C", NT_TJ)
    add("dock charge (V7)", "Q408 / Q438 NTMFS5C670NL (LM74800 HGATE, load switch)", f"{lab}, {i:.2f} A", p408, (NT_RJC + SPREAD[0], NT_RJC + SPREAD[1]),
        f"board-cooled, RthJC {NT_RJC} + spreading; fully on, I2 x RDS(on) at 10 V x 1.6 / 1.7 hot (ntmfs5c670nl.md p.2, Figure 5); cross-check air + loss x RthJA {NT_RJA}: {ENV['design'][0] + p408[1] * NT_RJA:.0f} C", NT_TJ)

# D-046 OV barrier (Q108 DGATE ideal diode, Q109 HGATE switch, BSC070N10LS5, U105 LM74800) and D-050 A charge pairs (Q307 / Q308, Q327 / Q328):
# added 4 Dec 2026 (solar audit M5). Gate drive from the LM74800 charge pump (up to 14.5 V, lm7480.md section 6), so the 10 V RDS(on) applies:
# BSC070N10LS5 6.0 typ / 7.0 max mohm at 10 V (bsc070n10ls5.md p.4) x 1.65 at 125 C (Diagram 9, p.8, as d046_calcs.py).
R070_10 = (6.0e-3, 7.0e-3)
HOT_070 = 1.65
i = ICHG_FW
pq108 = (i * max(VAC_7480[0], i * R070_10[0] * HOT_070), i * max(VAC_7480[1], i * R070_10[1] * HOT_070))
pq109 = (i ** 2 * R070_10[0] * HOT_070, i ** 2 * R070_10[1] * HOT_070)
add("OV barrier (D-046)", "Q108 BSC070N10LS5 (LM74800 DGATE, ideal diode)", f"whole charger output, {i:.2f} A", pq108, (RJC_070[0] + SPREAD[0], RJC_070[1] + SPREAD[1]),
    f"board-cooled, RthJC {RJC_070[0]} / {RJC_070[1]} + spreading; loss = I x max(regulation 10.5 / 13.4 mV, I x RDS hot)", TJ_070)
add("OV barrier (D-046)", "Q109 BSC070N10LS5 (LM74800 HGATE, switch)", f"whole charger output, {i:.2f} A", pq109, (RJC_070[0] + SPREAD[0], RJC_070[1] + SPREAD[1]),
    f"board-cooled; fully on, I2 x RDS(on) 10 V x {HOT_070} hot", TJ_070)
for lab, ia in (("A charge pair, one A pack at the loop limit", 3.10), ("A charge pair, bound: the whole ceiling into one A pack", i)):
    pa1 = (ia * max(VAC_7480[0], ia * NT_R[0] * NT_HOT[0]), ia * max(VAC_7480[1], ia * NT_R[1] * NT_HOT[1]))
    pa2 = (ia ** 2 * NT_R[0] * NT_HOT[0], ia ** 2 * NT_R[1] * NT_HOT[1])
    add("A charge (D-050)", "Q307 / Q327 NTMFS5C670NL (LM74800 DGATE)", f"{lab}, {ia:.2f} A", pa1, (NT_RJC + SPREAD[0], NT_RJC + SPREAD[1]), "board-cooled, as Q405", NT_TJ)
    add("A charge (D-050)", "Q308 / Q328 NTMFS5C670NL (LM74800 HGATE)", f"{lab}, {ia:.2f} A", pa2, (NT_RJC + SPREAD[0], NT_RJC + SPREAD[1]), "board-cooled, as Q408", NT_TJ)
# D-062 TVS D205 / D206 and D-065 Q112 to Q114: no steady loss (TVS leakage 2 uA at 54 V = 0.1 mW; the ICHG chain carries microamps). Not rows.

# Pi buck
pic = (PI_BUCK_5A[0] - PI_IND_5A[0], PI_BUCK_5A[1] - PI_IND_5A[1])
add("Pi buck", "U1001 TPS56837", "Pi 5 A", pic, (PSIJB_568, PSIJB_568), f"board + loss x PsiJB {PSIJB_568} K/W (tps56837.md section 10, p.5)", TJ_568)
add("Pi buck", "L1001 MWSA1004S (winding)", "Pi 5 A", PI_IND_5A, (PI_IND_RTH, PI_IND_RTH), f"air + loss x {PI_IND_RTH:.1f} K/W (40 C rise at 9.5 A, ASSUMED in pi_rail.md section 4)", T_PI_IND, base="air", margin=0.0)
pil = (PI_IND_OVL ** 2 * PI_IND_DCR * (1 + CU_TC * (100 - 25)), PI_IND_OVL ** 2 * PI_IND_DCR * (1 + CU_TC * (125 - 25)))
add("Pi buck", "L1001 MWSA1004S (winding)", f"Pi overload just under the valley limit, {PI_IND_OVL:g} A DC (pi_rail.md)", pil, (PI_IND_RTH, PI_IND_RTH),
    "copper only (DCR max at a 100 / 125 C winding); core and ripple loss not added", T_PI_IND, base="air", margin=0.0)

# BTG7016A: two paths given by the datasheet; the hotter is the verdict
for lab, i in (("dish design 60 W at 12 V", SL_DESIGN), ("60 W at 10 V (bound)", SL_BOUND), (f"I2t curve-{SL_CURVE} ceiling, for ever", SL_FOREVER)):
    pb = i ** 2 * BTG_R
    t_air = ENV["design"][0] + pb * BTG_RJA
    t_brd = ENV["design"][1] + pb * BTG_RJC
    base, r_ = ("air", BTG_RJA) if t_air >= t_brd else ("board", BTG_RJC)
    add("dish switch", "U1201 BTG7016A-1EPW", f"{lab}, {i:g} A", (i ** 2 * 18e-3 * 1.0, pb), (r_, r_),
        f"{base} + loss x {r_} K/W (the hotter of RthJA {BTG_RJA} from 70 C air: {t_air:.0f} C and RthJC {BTG_RJC} from the 85 C board: {t_brd:.0f} C); typ loss at 18 mohm (25 C), worst at 33 mohm (150 C max)", BTG_TJ, base=base)

check("every row carries a verdict", all(r[-1] for r in ROWS))
OVER = [r for r in ROWS if r[-1] != "ok"]

# ================================================================ write
P = []
P.append("# Board thermal estimate, netlist V7 (THM-001, THM-003, THM-004, REL-010)\n")
P.append("Generated by `state/calcs/thermal.py`. Do not edit by hand; change the script and re-run. Status: ESTIMATE for Gate 1. No requirement is marked passing here.\n")
P.append("**Final fixes (3 Dec 2026, D-039):** the firmware charge ceiling is now 3.00 A total; the 8.03 A 'Pi ceiling' rows below stay as the bound for a firmware that breaks that rule (the FETs and charger parts survive it on paper), not an operating state.\n")
P.append("**V7 calcs (3 Dec 2026): re-run on netlist V7.** Load disconnect (U601, Q601 / Q602) cut: its row is gone. Dock charge paths are LM74800 + back-to-back pairs (D-032): rows for Q405 / Q408 (and Q435 / Q438) at the charger's Pi ceiling into one dock. Pi buck set point D-037 (output up to 5.253 V) does not change any row here. "
         "**L1001 stays over (owner exception):** section 3 gives the search for a replacement. "
         "Earlier: **re-run 3 Dec 2026 on netlist V6f** (V6e: BTG7016A I2t curve re-chosen; V6f: bank and pack nets re-typed by the trace_widths.md 2.0 rule, VLOAD 12.6 A, pack node 12.6 A row added; V6d issue 2 Dec in git), **current part set only:** charger, ideal-diode FETs (and the load-disconnect FETs beside them), Pi buck, BTG7016A. "
         "Removed blocks (30 V converter, LM74910 breaker, port switches, spare outputs, always-on supply, MCU, recovery timer) have no rows; the previous issue, with its lid / box model, firmware thresholds and bring-up thermocouple list, is in git (a91b361). "
         f"**Environment: the thermal calc's own design-to, inside air {ENV['design'][0]:.0f} C and board {ENV['design'][1]:.0f} C** (previous issue section 3.3 PROPOSAL); the ground truth's 16.5 point (45 C inside the box, board {ENV['16.5'][1]:.0f} C ASSUMED) in the last column. The box model is NOT re-run for the smaller heat load. "
         f"Limit: junction at least {MARGIN:.0f} C under its maximum (16.5); inductor windings at their stated limit. typ = typical datasheet values and nominal path; worst = maximum values, worst path.\n")
P.append("## The short answer\n")
if OVER:
    P.append(f"**{len(OVER)} rows are over their limit in the {ENV['design'][0]:.0f} C / {ENV['design'][1]:.0f} C environment (worst column):**\n")
    for r in OVER:
        P.append(f"- **{r[1]}**, {r[2]}: {r[5][1]:.0f} C worst ({r[5][0]:.0f} C typ) against {r[7]:.0f} C maximum: {r[9]}.")
else:
    P.append("No row is over its limit.")
P.append("")
oks = sorted({r[1] for r in ROWS} - {r[1] for r in OVER})
P.append("Inside their limits in every case computed: " + "; ".join(oks) + ".\n")
P.append("## 1. Junction and winding temperatures\n")
P.append(f"| Block | Part | Case | Loss typ / worst (W) | Path | T typ / worst at {ENV['design'][0]:.0f} C air, {ENV['design'][1]:.0f} C board (C) | T worst at 16.5's 45 C (C) | Maximum (C) | Verdict (worst, design env) |")
P.append("|---|---|---|---|---|---|---|---|---|")
for g, part, case, p, ptext, td, tg, tmax, margin, v in ROWS:
    vv = v if v == "ok" else f"**{v}**"
    P.append(f"| {g} | {part} | {case} | {p[0]:.2f} / {p[1]:.2f} | {ptext} | {td[0]:.0f} / {td[1]:.0f} | {tg:.0f} | {tmax:.0f}{'' if margin == 0 else f' (limit {tmax - margin:.0f})'} | {vv} |")
P.append("")
P.append("## 2. Charger loss budget at the V6d operating points\n")
P.append("Model and constants unchanged from the previous issue (TI equations (18) to (34), `bq25756.md` section 8.3, p.62 to p.64; buck mode; core loss of the SRP1265A is an ESTIMATE scaled from the only figure on file). "
         f"Operating points: the no-firmware pin ceiling {ICHG_PIN:.2f} A (R114 {r114:g} k, KICHG max, NOT VERIFIED at this value) and the Pi's register ceiling {ICHG_FW:g} A (`energy_v6.md`); the 8 A pin state is removed (Q106 / R115 not fitted).\n")
P.append("| Point | Q1 | Q2 | Q3 | Inductor | BQ25756 | Block total (W) | Input current (A) |")
P.append("|---|---|---|---|---|---|---|---|")
for lab, v, i in CPTS:
    g0, g1 = CHGR[lab][0][1], CHGR[lab][1][1]
    P.append(f"| {lab}, {i:.2f} A | " + " | ".join(f"{g0[k]:.2f} / {g1[k]:.2f}" for k in ("Q1", "Q2", "Q3", "L", "IC", "total")) + f" | {g0['iin']:.2f} / {g1['iin']:.2f} |")
P.append("")
P.append("## 3. Notes and open inputs\n")
P.append(f"- Ideal-diode FETs: loss = I x max(V(AK) regulation 20 / 29 mV, I x RDS(on) hot) (`lm74700-q1.md` p.6, p.14, p.15). Worst sharing ASSUMED: one FET of a discharge pair carries the whole pack. "
         f"Current rating: 80 % of the {NT_ID100:g} A (TA 100 C, RthJA basis, p.1) = {0.8 * NT_ID100:.1f} A; the fuse-held case ({I_FUSE_HOLD:.2f} A) is {I_FUSE_HOLD / NT_ID100 * 100:.0f} % of it: over the 80 % current rule (16.1) in that fault case, inside it at the A pack's record limit ({I_PACK_A:g} A). The wing pack's {I_WING:g} A is a continuous rating, not a limit (its PCM trips at 90 to 110 A); a dock is bounded only by its fuse's 135 % point, {I_FUSE_135:.2f} A, which is {I_FUSE_135 / NT_ID100 * 100:.0f} % of the 12 A on one FET: **over the 80 % rule** in that fault band (critic 2026-12-06 H1 / H4). V6f: the pack node design current ({I_PK_NODE:g} A, pack + charger leaving through one Dd pair, trace_widths.md 2.2) is {I_PK_NODE / NT_ID100 * 100:.0f} % of the 12 A on one FET ({'over' if I_PK_NODE > 0.8 * NT_ID100 else 'inside'} the 80 % rule) and {I_PK_NODE / 2 / NT_ID100 * 100:.0f} % if the pair shares equally (sharing NOT ON FILE).")
P.append("- Board-cooled FETs use RthJC + copper spreading from a 3 mm to a 15 mm radius (ASSUMED geometry, previous issue): the board temperature carries the board-to-air step. No lid blocks are counted (the v2 enclosure's blocks are not on file for this board).")
P.append("- BTG7016A: JEDEC 2s2p RthJA assumes vias under the exposed pad into an inner plane (p.12, p.13); the board must have them. V6e: the curve-3 ceiling is chosen so that the junction stays under 130 C at it (`starlink_hss.md` sections 3 and 7).")
P.append(f"- **L1001 (V7 calcs, task: fix it if a stocked inductor of the same class or one size up removes it).** The row above uses a winding-to-air resistance of {PI_IND_RTH:.1f} K/W from '40 C rise at 9.5 A' (ASSUMED in pi_rail.md section 4) and the hot DCR. "
         "Sunlord's catalogue gives two rise notes that disagree (9.5 A 'Max' column = 20 C rise, 11.0 A 'Typ' column = 40 C, mwsa1004s-3r3mt.md section 5, notes 5 and 6, p.11) and a typical curve (about 26 C at 10.2 A, p.24 [curve]); "
         "scaled to 10.2 A and a hot winding from a 70 C start they give about 98 to 112 C, inside 125 C [calc]. **The verdict keeps the pessimistic row**: the catalogue is 'for information only' (p.2, p.8), its notes contradict each other, and the inductor also takes heat from the 85 C board, which neither figure includes. "
         "Replacements searched (live JLC lookup 3 Dec 2026): Sunlord MWSA1205S-3R3MT (one size up, 13.5 x 12.6 mm) stock 85; Bourns SRP1265A-3R3M (srp1265a.md: 6.8 mohm max, 18 A for 40 C rise, 150 C limit) not listed; Vishay IHLP5050FDER3R3M5A (ihlp5050fd-5a.pdf p.1: 5.44 mohm max, 20.2 A for 40 C, 155 C) not listed; "
         "Vishay IHLP4040DZER3R3M01 (same class, ihlp4040dz-01.pdf p.1: 14.4 mohm max, 10.0 A for 40 C) is hotter than the Sunlord part. **No stocked part with a datasheet on file removes the row: the exception stays.** Bench: thermocouple on L1001 with the Pi rail held at 9 A.")
P.append("- The Pi buck IC loss at the current limit is NOT ON FILE (TI's curve stops at 8 A out); only the inductor's overload copper loss is computed.")
P.append("- The SPEC's 45 C inside the box is not met by the box model of the previous issue (64 C nominal on a typical day at 45 C outside); that model is not re-run here for the V6d heat load. Open for Gate 1.\n")
P.append("## 4. Checks the script enforces (it stops and writes nothing if one fails)\n")
P += [f"- {t}: {'ok' if ok else 'FAIL'}" for t, ok in CHECKS]
(HERE / "thermal.md").write_text("\n".join(P) + "\n")
print(f"rows {len(ROWS)}; over: " + "; ".join(f"{r[1]} [{r[2]}] {r[5][1]:.0f} C ({r[9]})" for r in OVER))
