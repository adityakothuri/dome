#!/usr/bin/env python3
"""Board thermal estimate (THM-001, THM-003, THM-004, REL-010). Output: state/calcs/thermal.md

Every constant names the repo file (and section or datasheet page) it comes from.
ASSUMED = not in any repo file. [calc] = arithmetic here. NOT FOUND = looked for, not in the repo.
This is a paper estimate for Gate 1. It marks no requirement as passing.
"""
import math
import pathlib

out = []
P = out.append


def tw(pair, nd=2):
    return f"{pair[0]:.{nd}f} / {pair[1]:.{nd}f}"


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
DCR_BST = (9.5e-3, 11.5e-3)     # section 5: 6.8 uH
IRMS_CHG, IRMS_BST = 10.0, 11.5  # section 5: current for a 40 C rise
T_IND = 150.0                   # section 4: operating limit, self-heating included
IND_L, IND_W, IND_H = 13.5e-3, 12.5e-3, (5.9e-3, 6.5e-3)   # section 1: body, height 6.2 +/- 0.3 mm
CU_TC = 0.00393                 # ASSUMED: copper resistance coefficient per C (physical constant, not in a repo file)

# ================================================================ inputs: boost (B12), state/calcs/boost_lm5123.md sections 6 and 14
# name: (W at 10.5 V, W at 12.8 V, exponent of load current used to scale to 30 W [calc])   all at 66 W out
BOOST = {
    "QL conduction": (0.46, 0.28, 2), "QL switching": (0.83, 0.68, 1), "QL recovery": (0.26, 0.26, 0),
    "QL Coss": (0.25, 0.25, 0), "QH conduction": (0.25, 0.21, 2), "QH dead time": (0.15, 0.13, 1),
    "L copper": (0.68, 0.46, 2), "L core": (0.18, 0.20, 0), "RS 5 mohm": (0.25, 0.17, 2),
    "LM5123": (0.11, 0.13, 0), "COUT ESR": (0.04, 0.03, 2), "bleed": (0.08, 0.08, 0),
    "Q1 ideal diode": (0.09, 0.08, 1), "RSENSE 2 mohm": (0.10, 0.07, 2), "Q2 disconnect": (0.09, 0.06, 2),
    "LM74910": (0.01, 0.01, 0),
}
QL_SW_ALT = 0.38 / 0.83         # section 6: second estimate of QL switching with the datasheet driver figures (0.38 W vs 0.83 W)
P_SL_SIZED = 66.0               # section 1: all boost numbers are at 66 W (30 V x 2.2 A); used as is for the SPEC's 60 W
F_BST, L_BST = 434.6e3, 6.8e-6  # section 3, section 4
RJC_670, RJA_670, TJ_670 = 2.4, 41.0, 175.0     # state/datasheets/ntmfs5c670nl.md section 10 (p.1), section 3 (p.1)
PSIJB_5123, TJ_5123 = 17.8, 150.0               # state/datasheets/lm5123-q1.md section 10 (p.7); derated above 125 C

# ================================================================ inputs: Pi rail (B10), state/calcs/pi_rail.md section 11
# (revision of 2026-11-29: set point 5.160 V, output 25.8 W at 5 A; the previous issue used 5.21 V, 26.0 W, 1.09 / 1.37 W)
V_PI_SET = 5.16                 # pi_rail.md section 3, option D (75.0 k + 1.00 k over 10.0 k)
PI_BUCK_5A = (1.08, 1.36)       # buck IC + inductor at 96 % / 95 % (TI curve, p.21), pi_rail.md section 11 table
PI_IND_5A = (0.30, 0.39)        # inductor copper, 25 C / 100 C winding
PI_DIODE_5A = (0.10, 0.145)     # ideal-diode FET BSC014N04LS
PI_HARNESS_5A = (0.42, 0.81)    # harness and contacts, 20 AWG since D-014 (pi_rail.md section 11 table, revision after F-39; was 0.45 / 0.85 at 22 AWG); ASSUMED contact resistances there; in the box, not on the board
PI_OUT_5A = 25.8                # W at the buck output, 5.16 V x 5 A (pi_rail.md section 11)
PI_EFF_1A = (0.95, 0.90)        # ASSUMED: no efficiency figure at 1 A in any repo file
PSIJB_568, RJA_568_EVM, RJA_568_JEDEC, TJ_568 = 17.2, 30.0, 68.1, 150.0   # state/datasheets/tps56837.md section 10 (p.5)
RJC_014, TJ_014 = 1.3, 150.0    # pi_rail.md section 11 (BSC014N04LS RthJC 1.3 K/W max, 50 K/W on 6 cm2); sqja36ep.md alternatives
PI_IND_IRATED, PI_IND_DCR, T_PI_IND = 9.5, 11.8e-3, 125.0   # pi_rail.md section 4: MWSA1004S; 40 C rise at 9.5 A is ASSUMED there

# ================================================================ inputs: bus path, ports, spares, always-on
RDS_36 = (1.24e-3, 1.90e-3)     # state/datasheets/sqja36ep.md section 5 (p.2): max at 25 C / max at 125 C, VGS 10 V
RJC_36, RJA_36, TJ_36 = 0.3, 68.0, 175.0   # sqja36ep.md section 10 (p.1): RthJA on 1 inch square FR4
R_SH_MAIN, R_SH_PORT = 1e-3, 2e-3          # state/datasheets/ina228.md section 8; state/datasheets/shunt_wsl2512.md
WSL_P70, WSL_TMAX = 1.0, 170.0  # shunt_wsl2512.md section 3 (p.1, p.2): 1 W at 70 C, -65 to +170 C. Derating curve NOT FOUND
R_CONTACT = (5e-3, 10e-3)       # per contact. Max: 10 mohm initial, Molex PS-5556 p.10 (battery_side.md section 5; HCS figure NOT FOUND). Typ 5 mohm ASSUMED (pi_rail.md section 2)
# PV fuse F201 = Littelfuse 0451010.MRL (state/intent/B02_pv_input.yaml). Nominal cold resistance 5.6 mohm, "measured at 10% of rated current, 25 C"
# (refs/datasheets/txt/littelfuse_451_453.txt p.2, 10 A row and note; state/datasheets/connectors.md section 10.3). The sheet has no voltage-drop
# column and no resistance at rated current: the HOT figure is NOT FOUND. Worst column: ASSUMED = cold x the hot / cold ratio of the main fuse F301
# (9.70 / 7.59 = 1.28, calcs/battery_side.md section 5), a different fuse family.
R_FUSE_COLD = 5.6e-3
R_FUSE = (R_FUSE_COLD, R_FUSE_COLD * 9.70 / 7.59)
R_FUSE_OLD = (3e-3, 6e-3)       # previous issue: ASSUMED, no part named
R_FUSE_MAIN = (7.59e-3, 9.70e-3)   # F301 Littelfuse 0891010: cold typ / at rated current (97 mV at 10 A). state/calcs/battery_side.md section 5; fuses_lowprofile.md
R_AWG20 = 0.0333                # ohm per metre, 20 AWG solid copper at 20 C: PHYSICAL CONSTANT as worked in calcs/battery_side.md section 1.3 (33.3 mohm/m). Starlink lead: 20 AWG per DECISIONS.md D-014
R_AWG18_OLD = 0.021             # previous issue: ASSUMED 18 AWG
# Battery A input stage after D-017: Q301 SQJA36EP + Q302 BSC014N06NS, pair maximum at 25 C / at 125 C (calcs/battery_input_stage.md section 4.5; was 2 x SQJA36EP = 2.48 / 3.80 mohm)
R_REVBLK = (2.69e-3, 4.15e-3)
R_LEADS_A = (12.80e-3, 15.31e-3)   # battery A leads, 2 x 305 mm 18 AWG (D-018), at 20 C / 70 C copper: battery_side.md section 5 (computed from copper resistivity, flagged there; off the board, inside the enclosure)
R_LEADS_A_OLD = (20.32e-3, 24.31e-3)   # previous issue: 20 AWG leads of the CU-JAS351
I_A_MAX, I_A_MAX_OLD = 7.0, 7.3 # A, battery A (PR-CU-R567, 84 Wh "bar") protection limit: DECISIONS.md D-018; battery_side.md design input. Was 7.3 A (D-015)
R_PACK = 0.050                  # ASSUMED pack source resistance, KEPT AND FLAGGED (boost_lm5123.md concern 22). Internal resistance of the PR-CU-R567: NOT FOUND (battery_side.md section 1.3)
RON_1663 = (30.44e-3, 53e-3)    # state/datasheets/tps1663.md section 5 (p.8, p.9): typ / max over temperature
I_SPARE = 3.4                   # A per spare output: state/calcs/spares.md section 7 (0.61 W at 53 mohm); the previous issue used 3 A
PSIJB_1663, RJA_1663, TJ_1663_REC, TJ_1663 = 10.2, 32.2, 125.0, 150.0   # tps1663.md section 10 (p.7)
P_5163, PSIJB_5163, TJ_5163 = 0.165, 16.3, 150.0   # state/calcs/always_on.md section 12; state/datasheets/lm5163.md section 10 (p.5)
P_AON = (0.15, 0.66)            # [calc] 3.3 V rail heat on the board: typ ASSUMED 30 mA load; worst 150 mA (always_on.md section 12, ASSUMED there) + 0.165 W
P_RP, RJA_RP, TJ_RP = 0.0511, 40.5, 125.0   # state/datasheets/rp2350a.md section 10 (line "51.1 mW ... 40.5 C/W", DS p.1345), abs max DS p.1336
TJ_228 = 150.0                  # ina228.md section 3; die sensor -40 to 125 C, +/-2 C max (p.5, p.6)
P_PI = {"max": 25.0, "typ": 5.0}   # state/SPEC.md 1.1 (25 W). rpi5.md gives the 5 V / 5 A class and "800mA" typical bare-board
#                                    current but no dissipation figure: both numbers are ASSUMED bounds, as the task says.
PI_T_MAX = 70.0                 # state/datasheets/rpi5.md section "Temperature" ([PB] p.3): 0 to 70 C
BAT_T_CHG = (0.0, 45.0)         # battery A = PR-CU-R567: NO charge temperature range is published for it or for the wing packs (DECISIONS.md D-018 item 8). 45 C is KEPT AS AN ASSUMPTION; 0 C is SPEC 1.5 (no charge below 0 C)
MAXNETIC_T = 80.0               # state/CAD_SYNC.md exchange 4 (dock connector -55 to +80 C)

# ================================================================ inputs: enclosure
A_LID = 0.047                   # m2, state/CAD_SYNC.md exchange 9 (A is 235.9 x 201 mm, exchange 8)
T_LID = 1.5e-3                  # m, refs/pcb_envelope/heat_path.json "spreader"
PED = (0.048, 0.060)            # m, heat_path.json note: pedestal about 48 x 60 mm in plan (STALE: old enclosure). Height 6.5 mm since D-018 (was 7.1 mm): the height is not used in this model
PED_GAP, BLOCK_GAP = 9.0e-3, 2.0e-3   # pedestal underside above the board top: lid 15.5 mm over the board (D-018) less the 6.5 mm pedestal = 9.0 mm [calc]; same figure as heat_path.json gave before. Block gap 2.0 mm: heat_path.json, STALE
BLOCK = (0.015, 0.020)          # heat_path.json block_size, blocks_max 3
BOX_H = 0.0378                  # CAD_SYNC exchange 8: A is 235.9 x 201 x 37.8
A_SIDE = 2 * (0.2359 + 0.201) * BOX_H          # [calc] side-wall area
A_BOARD = 0.070 * 0.100         # state/floorplan.md: 70 x 100 mm
CAD_FIGURE = (13.0, 35.0)       # CAD_SYNC exchange 9: "roughly 35 C over ambient at 13 W", unverified
T_AMB = 45.0                    # state/datasheets/_BRIEF.md system numbers; SPEC section 16.5
# Everything below in this block is ASSUMED (no repo file gives it). Three sets: best, nominal, worst.
SIG = 5.67e-8
ENV = {
    #            lid emissivity out, convection coefficient C in h = C (dT/L)^0.25, air-to-lid film inside, side walls help?
    "best":    dict(eps=0.90, C=1.42, h_in=12.0, walls=True,  f_cond=0.85, h_board=10.0),
    "nominal": dict(eps=0.85, C=1.42, h_in=8.0,  walls=True,  f_cond=0.75, h_board=8.0),
    "worst":   dict(eps=0.10, C=0.59, h_in=4.0,  walls=False, f_cond=0.60, h_board=6.0),
}
L_CHAR = 0.20                   # m, characteristic length of the lid (its short side)
U_WALL = 2.5                    # W/m2.K air to outside through a 3 mm plastic side wall (films 5 and 8 W/m2.K, k 0.2 W/m.K)
K_LID = 160.0                   # W/m.K aluminium sheet (alloy not named anywhere; 130 to 220)
L_FIN = 0.10                    # m, mean distance the pedestal's heat has to travel sideways in the lid
SUN = 500.0                     # W/m2 on the lid plane (for example 1000 W/m2 at 60 degrees, or broken canopy)
ALPHA = {"dark paint or black anodise": 0.9, "white paint": 0.3}   # solar absorptivity; both finishes have eps about 0.85
K_PAD = 3.0                     # W/m.K gap pad: ASSUMED typical, no repo file names a pad
K_CU = 390.0                    # W/m.K copper
CU_1OZ, CU_INNER = 35e-6, 15.2e-6   # state/calcs/layer_count.md: JLC04161H-7628 stack-up
RJT_FET = (10.0, 30.0)          # K/W junction to package TOP of a 5 x 6 mm FET: NOT FOUND in any FET file, ASSUMED range
R_IND_INT = (3.0, 8.0)          # K/W winding to the inductor's top face: NOT FOUND, ASSUMED range
R_JOINT = 0.5                   # K/W block screw joint + pedestal + epoxy, per block: ASSUMED


# ================================================================ 1. charger loss budget
def core_est(rip, L, fsw):
    """Core loss of the 10 uH SRP1265A. Bourns gives no core-loss data (srp1265a.md NOT FOUND).
    Scaled from the only figure in the repo: 0.18 W for the 6.8 uH part of the same series in the boost at 10.5 V
    (boost_lm5123.md section 14, TI's generic fit). Flux swing ~ L x dI / N, N ~ sqrt(L). Exponents ASSUMED."""
    rip_b = 10.5 * (1 - 10.5 / 30.0) / (L_BST * F_BST)
    br = (L * rip) / (L_BST * rip_b) / math.sqrt(L_CHG / L_BST)
    fr = fsw / F_BST
    vals = [0.18 * fr ** a * br ** b for a in (1.2, 1.6) for b in (2.0, 2.5)]
    return 0.18 * fr ** 1.4 * br ** 2.2, 2.0 * max(vals)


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
        r["RAC_SNS 5 mohm"] = iin ** 2 * R_SNS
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


OPS = [("a", 36.0, 8.0), ("b", 36.0, 3.0), ("c", 18.0, 8.0), ("d", 50.0, 8.0)]
CH = {k: (chg(v, i, 0), chg(v, i, 1)) for k, v, i in OPS}

P("# Board thermal estimate (THM-001, THM-003, THM-004, REL-010)\n")
P("Generated by `state/calcs/thermal.py`. Do not edit by hand; change the script and re-run. Status: ESTIMATE for Gate 1. "
  "No requirement is marked passing here.\n")
P("Markers: every input is named with its repo file in the script comments and in the tables. ASSUMED = not in any repo file. "
  "[calc] = arithmetic here. NOT FOUND = looked for and not in the repo. Two columns run through the file: "
  "**typ** (typical datasheet values, nominal thermal path) and **worst** (maximum datasheet values, worst assumed path).\n")
P("**The short answer.** The box, not the silicon, is the limit. The SPEC's \"45 C inside the box\" does not survive: with a "
  "45 C day outside, the air inside is far above 45 C in every case with the Pi and the Starlink running, and the full-power cases "
  "(Pi at 25 W) cannot be cooled by a 0.047 m2 lid at all. Numbers in sections 2 and 3; consequences in CONCERNS.\n")

CHANGES_AT = len(out)          # the "changes in this revision" list is inserted here once the numbers exist (end of the script)

P("## 1. Charger loss budget (new: `charger_bq25756.md` has none)\n")
P("Model: buck mode (PV above the battery) at all four points. Q1 = buck high side, Q2 = buck low side, Q3 = boost-leg high side, "
  "on all the time, Q4 = boost-leg low side, off (roles from `bsc070n10ls5.md` section 2). Equations are TI's (18) to (34) as "
  "recorded in `bq25756.md` section 8.3 (p.62 to p.64):\n")
P("- Conduction: D x IL_RMS^2 x RDS(on) for Q1, (1 - D) x the same for Q2, IL_RMS^2 x RDS(on) for Q3. RDS(on) = 7.7 typ / 8.5 max mohm "
  "at 4.5 V (p.4) x 1.65 hot [curve, p.8, drawn for 10 V].")
P("- **Switching-loss model (Q1):** P = 0.5 x VIN x (Ivalley x ton + Ipeak x toff) x fSW, ton = QSW / Ion, toff = QSW / Ioff, "
  "QSW = QGD + QGS, Ion = (VREGN - Vplateau) / Ron, Ioff = Vplateau / Roff (eq. 22 to 27). **Gate-drive data used:** driver 3.4 ohm on, "
  "1.0 ohm off (`bq25756.md` 5.9, p.12) plus the FET's own gate resistance 1.0 typ / 1.5 max ohm (FET p.4); REGN 5.0 typ / 4.8 min V "
  "(p.11); plateau 3.2 V, QGD 6 typ / 8 max nC, QGS 7 nC (FET p.4). "
  f"Result at point (a): ton {CH['a'][0][1]['ton']*1e9:.0f} / {CH['a'][1][1]['ton']*1e9:.0f} ns, "
  f"toff {CH['a'][0][1]['toff']*1e9:.0f} / {CH['a'][1][1]['toff']*1e9:.0f} ns [calc]. The slow turn-on comes from only "
  "1.8 V of drive above the plateau.")
P("- Q1 output charge 0.5 x VIN x Qoss x fSW (eq. 28), Qoss 41 / 54 nC at 50 V used unscaled. Q2 reverse recovery VIN x Qrr x fSW "
  "(eq. 33), Qrr 12 / 24 nC; TI books it to the low side, physically most of it lands in Q1. Q2 dead time VF x (Ivalley + Ipeak) x fSW x 45 ns (eq. 34).")
P("- Inductor copper: IL_RMS^2 x DCR (13.2 typ / 16.5 max mohm, `srp1265a.md`) at a 100 C / 125 C winding (copper coefficient ASSUMED 0.393 %/C). "
  "Core loss: NOT FOUND for this part; scaled from the boost's 0.18 W (`boost_lm5123.md` section 14) with ASSUMED exponents. ESTIMATE.")
P("- IC: PREGN = (VAC - VREGN) x QG(total) x fSW (`bq25756.md` section 10, p.21) + the 5 V gate energy + quiescent. Typ counts the two "
  "switching FETs, worst counts all four (the datasheet does not say whether the idle leg refreshes its bootstrap). QG at 5 V is NOT FOUND: "
  "the 4.5 V figure x 5 / 4.5. Quiescent current while switching is NOT FOUND: 0.75 mA (not switching, p.8) typ, ASSUMED 3 mA worst.")
P("- worst = 288 kHz, inductance -20 %, every maximum at once. That stack is pessimistic; the truth lies between the columns.\n")
P("**Which numbers are estimates:** everything in this section is a calculation from datasheet values, not a measurement. Softest first: "
  "core loss (no data), switching loss (typical-only gate charges, a driver model, no ringing or layout inductance), IC quiescent while "
  "switching, copper / ESR. The conduction and sense-resistor rows are solid.\n")
hdr = "| Item | " + " | ".join(f"({k}) {v:.0f} V, {i:.0f} A typ / worst (W)" for k, v, i in OPS) + " |"
P(hdr)
P("|---" * 5 + "|")
for name in CH["a"][0][0]:
    P(f"| {name} | " + " | ".join(tw((CH[k][0][0][name], CH[k][1][0][name])) for k, _, _ in OPS) + " |")
for lab, key in (("**Q1 total**", "Q1"), ("**Q2 total**", "Q2"), ("**Q3 total**", "Q3"), ("**Inductor total**", "L"),
                 ("**BQ25756 total**", "IC"), ("**Charger block total (W)**", "total")):
    P(f"| {lab} | " + " | ".join("**" + tw((CH[k][0][1][key], CH[k][1][1][key])) + "**" for k, _, _ in OPS) + " |")
P("| Output power (W) | " + " | ".join(f"{VOUT*i:.1f}" for _, _, i in OPS) + " |")
P("| Efficiency, PV connector to bus | " + " | ".join(
    f"{100*VOUT*i/(VOUT*i+CH[k][0][1]['total']):.1f} % / {100*VOUT*i/(VOUT*i+CH[k][1][1]['total']):.1f} %" for k, _, i in OPS) + " |")
P("| Input current (A) | " + " | ".join(tw((CH[k][0][1]["iin"], CH[k][1][1]["iin"])) for k, _, _ in OPS) + " |")
P("| Inductor ripple p-p (A) | " + " | ".join(tw((CH[k][0][1]["rip"], CH[k][1][1]["rip"])) for k, _, _ in OPS) + " |")
P("")
P(f"- Point (d) is a bound, not a real operating point: the assumed string has Voc 44 V at 25 C (SPEC 1.1) and cannot deliver "
  f"{VOUT*8:.0f} W at 50 V. Point (c) needs {CH['c'][0][1]['iin']:.1f} A from a string with Imp 5.5 A, so it is also a bound. "
  "Point (a) is the real full-power case.")
P(f"- REGN loss against TI's 1 W limit (`bq25756.md` concern 14): {CH['a'][0][1]['IC']:.2f} / {CH['a'][1][1]['IC']:.2f} W at 36 V, "
  f"{CH['d'][0][1]['IC']:.2f} / {CH['d'][1][1]['IC']:.2f} W at 50 V (whole IC).")
P("- No TI figure exists to check this against: the EVM guide has no efficiency curve, loss breakdown or temperature data "
  "(`bq25756evm.md` NOT FOUND list), and the datasheet's efficiency curves are for 20 V batteries and up (`bq25756.md` section 10).\n")


# ================================================================ 2. heat per block, three system cases
def boost(col, scale, w):
    """col 0 = 10.5 V, 1 = 12.8 V; scale = load / 66 W; w = 0 uses the lighter QL switching estimate."""
    r = {}
    for k, (a, b, e) in BOOST.items():
        v = (a, b)[col] * scale ** e
        if k == "QL switching" and w == 0:
            v *= QL_SW_ALT
        r[k] = v
    g = dict(QL=sum(v for k, v in r.items() if k.startswith("QL")), QH=sum(v for k, v in r.items() if k.startswith("QH")),
             L=r["L copper"] + r["L core"], IC=r["LM5123"], RS=r["RS 5 mohm"], total=sum(r.values()))
    return g


def pi_rail(p_pi, w):
    if p_pi >= 20:
        return dict(board=PI_BUCK_5A[w] + PI_DIODE_5A[w], harness=PI_HARNESS_5A[w], inp=PI_OUT_5A + PI_BUCK_5A[w] + PI_DIODE_5A[w])
    pout = p_pi * 1.03                                                   # [calc] harness share, scaled
    loss = pout * (1 / PI_EFF_1A[w] - 1) + (0.020, 0.029)[w] * p_pi / V_PI_SET  # buck (ASSUMED efficiency) + regulated diode drop
    return dict(board=loss, harness=PI_HARNESS_5A[w] * (p_pi / 25.0) ** 2, inp=pout + loss)


def hub(i_load, i_net, w):
    """Bus path. i_load through the load-disconnect pair; i_net (charge or discharge) through the main shunt.
    typ: split equally between battery A and two B packs (ASSUMED, as before).
    worst: battery A carries all of it up to its 7 A limit (D-018), the rest is shared by the two ports.
    Returns board loss, battery A lead loss (in the box, off the board), pack internal loss (ASSUMED resistance), battery A current."""
    ia = abs(i_net) / 3.0 if w == 0 else min(abs(i_net), I_A_MAX)
    ip = (abs(i_net) - ia) / 2.0
    board = (i_net ** 2 * R_SH_MAIN + 2 * i_load ** 2 * RDS_36[w]                      # bank shunt, load-disconnect pair
             + ia ** 2 * (R_FUSE_MAIN[w] + 2 * R_CONTACT[w] + R_REVBLK[w])             # A: fuse F301 + J301 (4-circuit header, still one contact per pole) + input-stage pair Q301 / Q302 (D-017)
             + 2 * ip ** 2 * (2 * RDS_36[w] + R_SH_PORT + 2 * R_CONTACT[w]))           # two ports: pair + shunt + connector loop
    return board, ia ** 2 * R_LEADS_A[w], ia ** 2 * R_PACK, ia


def case(name, vbus, i_chg, chg_key, p_pi, p_sl, w):
    b = {}
    if chg_key:
        b["B1 charger + PV input"] = CH[chg_key][w][1]["total"]
    col = 0 if vbus < 11.5 else 1
    bs = boost(col, p_sl / P_SL_SIZED if p_sl < 50 else 1.0, w)
    b["B12 Starlink switch + boost"] = bs["total"]
    pr = pi_rail(p_pi, w)
    b["B10 Pi rail"] = pr["board"]
    i_load = (pr["inp"] + (p_sl if p_sl < 50 else P_SL_SIZED) + bs["total"]) / vbus
    hb, p_leads, p_pack, i_a = hub(i_load, i_chg - i_load, w)
    b["B3 / B4 / B5 / B6 bus path"] = hb
    b["B7 / B8 always-on, MCU, sensors"] = P_AON[w]
    o = {"Pi 5 + NVMe (ASSUMED bound)": p_pi, "Pi harness and contacts": pr["harness"],
         "Battery A leads, 2 x 305 mm 18 AWG (`battery_side.md` section 5)": p_leads,
         "Battery A internal resistance (ASSUMED 50 mohm)": p_pack,
         "Starlink lead in the box (85 mm 20 AWG + contacts; length and contacts ASSUMED)": (2.2 * (p_sl / P_SL_SIZED if p_sl < 50 else 1)) ** 2 * (0.17 * R_AWG20 + 2 * R_CONTACT[w])}
    return dict(name=name, board=b, other=o, bt=sum(b.values()), ot=sum(o.values()), i_load=i_load, i_net=i_chg - i_load,
                chg=CH[chg_key][w][1] if chg_key else None, bst=bs, pr=pr, i_a=i_a)


CASES = {
    "i":   ("(i) midday: charge 8 A, Pi 25 W, Starlink 60 W", 13.5, 8.0, "a", 25.0, 60.0),
    "ii":  ("(ii) night: Pi 25 W + Starlink 60 W from 10.5 V", 10.5, 0.0, None, 25.0, 60.0),
    "iii": ("(iii) typical day: charge 3 A, Pi 5 W, Starlink 30 W", 13.5, 3.0, "b", 5.0, 30.0),
    # two extra cases used for the junction table: the board at full load, the Pi at its ASSUMED typical 5 W
    "i5":  ("(i) with the Pi at 5 W", 13.5, 8.0, "a", 5.0, 60.0),
    "ii5": ("(ii) with the Pi at 5 W", 10.5, 0.0, None, 5.0, 60.0),
}
CS = {k: (case(*v, 0), case(*v, 1)) for k, v in CASES.items()}

P("## 2. Heat per block and total, three system cases\n")
P("Sources: charger from section 1 (point (a) for 8 A, point (b) for 3 A); boost from `boost_lm5123.md` sections 6 and 14 "
  "(its table is for 66 W out and is used unscaled for the SPEC's 60 W, about 10 % on the safe side; 12.8 V column at midday, 10.5 V "
  "column at night; typ uses that file's lighter switching estimate, 0.38 W instead of 0.83 W); Pi rail from `pi_rail.md` section 11 "
  "(96 % / 95 % at 5 A, 25.8 W out at the 5.160 V set point; at 1 A no figure exists, ASSUMED 95 % / 90 %); bus path [calc] from `sqja36ep.md`, `ina228.md`, "
  f"`shunt_wsl2512.md`, the main fuse F301 at {R_FUSE_MAIN[0]*1e3:.1f} / {R_FUSE_MAIN[1]*1e3:.1f} mohm (cold typ / at rated current, `battery_side.md` section 5) and contacts at "
  f"5 (ASSUMED) / 10 mohm (Molex limit, same section); the battery A input-stage pair Q301 (SQJA36EP) + Q302 (BSC014N06NS) at {R_REVBLK[0]*1e3:.2f} / {R_REVBLK[1]*1e3:.2f} mohm (D-017, `battery_input_stage.md` section 4.5); "
  f"the PV fuse 0451010.MRL at {R_FUSE[0]*1e3:.1f} mohm cold (datasheet) / {R_FUSE[1]*1e3:.1f} mohm hot (ASSUMED, no hot figure in the sheet); always-on from `always_on.md` section 12. "
  "Typical Starlink power of 30 W is ASSUMED.\n")
P(f"**Battery A's leads are off the board but inside the enclosure.** 2 x 305 mm of 18 AWG (D-018), {R_LEADS_A[0]*1e3:.1f} / {R_LEADS_A[1]*1e3:.1f} mohm (20 C / 70 C): "
  f"**{I_A_MAX**2*R_LEADS_A[0]:.2f} / {I_A_MAX**2*R_LEADS_A[1]:.2f} W at the pack's {I_A_MAX:.0f} A limit** (`battery_side.md` section 5; was {I_A_MAX_OLD**2*R_LEADS_A_OLD[0]:.2f} / {I_A_MAX_OLD**2*R_LEADS_A_OLD[1]:.2f} W with 20 AWG at {I_A_MAX_OLD} A). It is its own row below. "
  f"How much of the net battery current goes through battery A: typ = one third (A and two wing packs share equally, ASSUMED, as before; by capacity A would take 6.6 / 15.6 = 42 %); "
  f"worst = all of it up to {I_A_MAX:.0f} A (the D-018 pack limit), the rest through the two ports. **The pack's own internal resistance is NOT FOUND** "
  "(`battery_side.md` section 1.3); the 50 mohm row is the previous issue's ASSUMPTION, kept and flagged, shown separately so it can be struck out. "
  "Since D-018 the pack is not beside the board: it lies at the bottom of the enclosure with the Pi between it and the board, so this row's heat is released there, not at the board.\n")
P(f"**Spare outputs:** off in all three cases, as before. Each one at {I_SPARE} A adds {I_SPARE**2*RON_1663[0]:.2f} / {I_SPARE**2*RON_1663[1]:.2f} W on the board "
  f"(`spares.md` section 7: 0.61 W at 53 mohm; the previous issue said 3 A, 0.27 / 0.48 W); both together {2*I_SPARE**2*RON_1663[0]:.2f} / {2*I_SPARE**2*RON_1663[1]:.2f} W, "
  f"plus {2*I_SPARE:.1f} A more through the load-disconnect pair and the bus.\n")
P("**The Starlink dish itself is outside the box.** Its 30 to 60 W is not box heat; only the boost's loss and a few centimetres of "
  "lead are. The Pi's power is box heat in full. The dish's own warm back is under the box floor, which is why the floor is not "
  "counted as a cooling surface (`heat_path.json` rule).\n")
P("| Block | " + " | ".join(CASES[k][0] + ", typ / worst (W)" for k in ("i", "ii", "iii")) + " |")
P("|---|---|---|---|")
for blk in ("B1 charger + PV input", "B12 Starlink switch + boost", "B10 Pi rail", "B3 / B4 / B5 / B6 bus path", "B7 / B8 always-on, MCU, sensors"):
    P(f"| {blk} | " + " | ".join(tw((CS[k][0]["board"].get(blk, 0), CS[k][1]["board"].get(blk, 0))) for k in ("i", "ii", "iii")) + " |")
P("| **Board total** | " + " | ".join("**" + tw((CS[k][0]["bt"], CS[k][1]["bt"])) + "**" for k in ("i", "ii", "iii")) + " |")
for o in CS["i"][0]["other"]:
    P(f"| {o} | " + " | ".join(tw((CS[k][0]["other"][o], CS[k][1]["other"][o])) for k in ("i", "ii", "iii")) + " |")
P("| **Pi + wiring + pack, in the box, off the board** | " + " | ".join("**" + tw((CS[k][0]["ot"], CS[k][1]["ot"]), 1) + "**" for k in ("i", "ii", "iii")) + " |")
P("| **Total heat in the box** | " + " | ".join("**" + tw((CS[k][0]["bt"] + CS[k][0]["ot"], CS[k][1]["bt"] + CS[k][1]["ot"]), 1) + "**" for k in ("i", "ii", "iii")) + " |")
P("| Load current on the bus (A) | " + " | ".join(tw((CS[k][0]["i_load"], CS[k][1]["i_load"])) for k in ("i", "ii", "iii")) + " |")
P("| Net battery current, + = charging (A) | " + " | ".join(tw((CS[k][0]["i_net"], CS[k][1]["i_net"])) for k in ("i", "ii", "iii")) + " |")
P("| of which through battery A, magnitude (A) | " + " | ".join(tw((CS[k][0]["i_a"], CS[k][1]["i_a"])) for k in ("i", "ii", "iii")) + " |")
P("")
P(f"- Midday at full load: the loads take {CS['i'][0]['i_load']:.1f} A of the charger's 8 A, so only about {CS['i'][0]['i_net']:.1f} A "
  "reaches the packs. \"Charging at 8 A\" means 8 A out of the charger (that is what RBAT_SNS regulates), not 8 A into the batteries.")
P(f"- CAD's 13 W figure matches the **board alone** at midday ({CS['i'][0]['bt']:.1f} / {CS['i'][1]['bt']:.1f} W). It leaves the Pi out. "
  f"With the Pi the box holds {CS['i'][0]['bt']+CS['i'][0]['ot']:.0f} W at midday and {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.0f} W on a typical day.\n")


# ================================================================ 3. box air and lid temperature
def box(q_cond, q_air, ta, e, sun_w=0.0):
    """Three nodes: ambient, lid (mean), inside air. q_cond goes through pads and the pedestal straight into the lid;
    q_air has to cross the inside air film to the lid (and, if allowed, the plastic side walls)."""
    a_in = A_LID - PED[0] * PED[1]
    g_il, g_w = e["h_in"] * a_in, (U_WALL * A_SIDE if e["walls"] else 0.0)
    a = g_il + g_w
    tl = ta + 20.0
    for _ in range(300):
        dt = max(tl - ta, 0.05)
        hc = e["C"] * (dt / L_CHAR) ** 0.25
        hr = e["eps"] * SIG * ((tl + 273.15) ** 2 + (ta + 273.15) ** 2) * (tl + ta + 546.3)
        g_lo = (hc + hr) * A_LID
        tl = 0.5 * tl + 0.5 * (ta + (q_cond + sun_w + g_il * q_air / a) / (g_lo + g_il * g_w / a))
    ti = (q_air + g_il * tl + g_w * ta) / a
    m = math.sqrt((hc + hr) / (K_LID * T_LID))
    eta = math.tanh(m * L_FIN) / (m * L_FIN)
    t_ped = tl + q_cond * (1 / eta - 1) / g_lo
    return dict(lid=tl, air=ti, ped=t_ped, hc=hc, hr=hr, g_lo=g_lo, eta=eta)


def padded(c):
    """Heat of the parts that sit under a block or the pedestal: charger Q1 to Q3 and inductor, boost QL, QH and inductor."""
    q = c["bst"]["QL"] + c["bst"]["QH"] + c["bst"]["L"]
    if c["chg"]:
        q += c["chg"]["Q1"] + c["chg"]["Q2"] + c["chg"]["Q3"] + c["chg"]["L"]
    return q


def solve(key, w, envname, ta=T_AMB, sun_w=0.0, pads=True):
    c, e = CS[key][w], ENV[envname]
    q_cond = e["f_cond"] * padded(c) if pads else 0.0
    q_board_air = c["bt"] - q_cond
    r = box(q_cond, q_board_air + c["ot"], ta, e, sun_w)
    r["board"] = r["air"] + q_board_air / (e["h_board"] * 2 * A_BOARD)
    r["q_cond"], r["q_board_air"] = q_cond, q_board_air
    return r


P("## 3. Box air and lid temperature\n")
P("### 3.1 Model and the coefficients assumed\n")
P("Three nodes: outside air, lid (1.5 mm aluminium, 0.047 m2, `CAD_SYNC.md` exchange 9), inside air. Heat from the parts under the "
  "blocks and the pedestal goes by conduction into the lid; all other heat (rest of the board, Pi, wiring) goes into the inside air "
  "and has to cross an air film to reach the lid. All coefficients below are ASSUMED (textbook values, none is in a repo file):\n")
P("| Coefficient | best | nominal | worst | What it stands for |\n|---|---|---|---|---|")
P(f"| Lid outside emissivity | {ENV['best']['eps']} | {ENV['nominal']['eps']} | {ENV['worst']['eps']} | painted or anodised / bare aluminium. Radiation h = eps x sigma x (Ts^2 + Ta^2)(Ts + Ta) |")
P(f"| Natural convection, h = C x (dT / L)^0.25, L = {L_CHAR} m | C = {ENV['best']['C']} | {ENV['nominal']['C']} | {ENV['worst']['C']} | simplified laminar air formulas: 1.42 vertical plate, 0.59 hot plate facing down. The lid's real tilt on the dish is not in the repo |")
P(f"| Inside air to lid film (W/m2.K) | {ENV['best']['h_in']} | {ENV['nominal']['h_in']} | {ENV['worst']['h_in']} | still air plus radiation to the lid's inner face (worst: bare aluminium inside) |")
P(f"| Plastic side walls help | yes | yes | no | {A_SIDE:.3f} m2 [calc] x {U_WALL} W/m2.K (3 mm wall, k 0.2). Wall material and thickness NOT FOUND. Floor never counted |")
P(f"| Share of padded parts' heat that reaches the lid by conduction | {ENV['best']['f_cond']} | {ENV['nominal']['f_cond']} | {ENV['worst']['f_cond']} | rest spreads into the board (see section 4 for the pad path) |")
P(f"| Board surface to inside air (W/m2.K), both faces, {2*A_BOARD*1e4:.0f} cm2 | {ENV['best']['h_board']} | {ENV['nominal']['h_board']} | {ENV['worst']['h_board']} | gives the mean board temperature above the air |")
P(f"| Lid sheet conductivity {K_LID:.0f} W/m.K, spreading length {L_FIN*1e3:.0f} mm | | | | fin efficiency of the sheet, for the temperature right at the pedestal |")
P("")

P("### 3.2 Check of the enclosure side's figure: 35 C rise at 13 W, all through the lid\n")
P("| Lid finish, orientation | h convection + radiation (W/m2.K) | Lid mean rise at 13 W (C) | Rise at the pedestal (C) |\n|---|---|---|---|")
chk = {}
for lab, eps, C in (("painted / anodised, vertical", 0.85, 1.42), ("painted / anodised, facing down", 0.85, 0.59),
                    ("bare aluminium, vertical", 0.10, 1.42), ("bare aluminium, facing down", 0.10, 0.59)):
    r = box(CAD_FIGURE[0], 0.0, T_AMB, dict(eps=eps, C=C, h_in=8.0, walls=False))
    chk[lab] = r
    P(f"| {lab} | {r['hc']:.1f} + {r['hr']:.1f} | {r['lid']-T_AMB:.0f} | {r['ped']-T_AMB:.0f} |")
P("")
r_p, r_b = chk["painted / anodised, vertical"], chk["bare aluminium, vertical"]
P(f"- My estimate brackets CAD's 35 C: **{r_p['lid']-T_AMB:.0f} C if the lid's outside is painted or anodised, {r_b['lid']-T_AMB:.0f} C if it is bare "
  f"aluminium** (vertical), and worse if the lid faces down. CAD's figure is believable for a lid somewhere between the two. "
  "**The finish of the lid is worth more than any change on the board: it must not be left bare, inside or outside.**")
P(f"- The sheet is too thin to be one even temperature: fin efficiency about {r_p['eta']:.2f} over {L_FIN*1e3:.0f} mm, so the lid at the pedestal "
  "runs hotter than the lid's mean (last column).")
P("- The 13 W in that figure is the board alone. The Pi's heat is not in it and does not go through the pedestal; it goes through the "
  "inside air, which is the weak link.\n")

P("### 3.3 Results at 45 C outside\n")
P("typ losses with the nominal coefficients, and worst losses with the worst coefficients (bare aluminium lid facing down, no help from the walls, all at once: "
  "the large worst figures are not reachable temperatures, they show what a bare lid would do). Sun case ASSUMED: "
  f"{SUN:.0f} W/m2 on the lid plane (for example full sun at 60 degrees off the normal), absorbed fraction 0.9 for a dark lid "
  f"({0.9*SUN*A_LID:.0f} W) or 0.3 for a white one ({0.3*SUN*A_LID:.0f} W), nominal coefficients, typ losses.\n")
P("| Case | Heat total (W) typ / worst | Lid mean (C) shade, nominal / worst | Lid at pedestal (C) | **Inside air (C)** shade, nominal / worst | Mean board (C) | Inside air, sun on a dark lid (C) | Inside air, sun on a white lid (C) |")
P("|---|---|---|---|---|---|---|---|")
RES = {}
for k in ("i", "ii", "iii", "i5", "ii5"):
    n, wv = solve(k, 0, "nominal"), solve(k, 1, "worst")
    sd = solve(k, 0, "nominal", sun_w=0.9 * SUN * A_LID)
    sw = solve(k, 0, "nominal", sun_w=0.3 * SUN * A_LID)
    RES[k] = (n, wv, sd, sw)
    P(f"| {CASES[k][0]} | {CS[k][0]['bt']+CS[k][0]['ot']:.1f} / {CS[k][1]['bt']+CS[k][1]['ot']:.1f} | {n['lid']:.0f} / {wv['lid']:.0f} | "
      f"{n['ped']:.0f} / {wv['ped']:.0f} | **{n['air']:.0f} / {wv['air']:.0f}** | {n['board']:.0f} / {wv['board']:.0f} | {sd['air']:.0f} | {sw['air']:.0f} |")
P("")
bst = solve("iii", 0, "best")


def sustain(t_air_max, ta, key="iii"):
    """Total box heat (same split as case iii, typ, nominal) that brings the inside air to t_air_max. Bisection on a scale factor."""
    c0 = CS[key][0]
    lo, hi = 0.0, 20.0
    for _ in range(60):
        s = 0.5 * (lo + hi)
        qc = ENV["nominal"]["f_cond"] * padded(c0) * s
        r = box(qc, (c0["bt"] * s - qc) + c0["ot"] * s, ta, ENV["nominal"])
        lo, hi = (s, hi) if r["air"] < t_air_max else (lo, s)
    return s * (c0["bt"] + c0["ot"])


n3 = RES["iii"][0]
P(f"- **The SPEC's \"45 C inside the box\" does not survive.** On the typical day (about {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.0f} W in the box) "
  f"the inside air is about **{n3['air']:.0f} C** with the nominal coefficients ({bst['air']:.0f} C best, {RES['iii'][1]['air']:.0f} C worst), "
  f"{n3['air']-T_AMB:.0f} C above the outside air. The mean board temperature is higher again, about {n3['board']:.0f} C.")
P(f"- **The full-power cases cannot be cooled by this enclosure.** With the Pi at 25 W the model gives {RES['i'][0]['air']:.0f} C (midday) and "
  f"{RES['ii'][0]['air']:.0f} C (night) of inside air. Those are not real operating temperatures: the Pi is rated 0 to 70 C (`rpi5.md`) and would "
  "throttle or die long before. They mean a sustained 25 W Pi in this sealed box is not possible at 45 C outside, with any board.")
P(f"- With the Pi held at 5 W and the board at full load the inside air is still {RES['i5'][0]['air']:.0f} C at midday and {RES['ii5'][0]['air']:.0f} C at night.")
P("- Heat the box can shed for a given inside-air limit (same split as the typical day, nominal coefficients, shade) [calc]:\n")
P("| Outside air (C) | Total box heat for 70 C inside (W) | For 60 C inside (W) | For 45 C inside (W) |\n|---|---|---|---|")
for ta in (45.0, 35.0, 25.0):
    P(f"| {ta:.0f} | {sustain(70, ta):.1f} | {sustain(60, ta):.1f} | {sustain(45, ta) if ta < 45 else 0:.1f} |")
P("")
T_DESIGN_AIR, T_DESIGN_BOARD = 70.0, 85.0
P(f"- **Internal temperature to design to (PROPOSAL): inside air {T_DESIGN_AIR:.0f} C, board {T_DESIGN_BOARD:.0f} C at the board-cooled parts, lid at the "
  f"pedestal {T_DESIGN_AIR:.0f} C; firmware keeps the box at or under them by shedding load (section 7).** {T_DESIGN_AIR:.0f} C is the Pi's rated limit, so "
  f"there is no point designing the board for a hotter box; {T_DESIGN_BOARD:.0f} C is the top of the -40 to +85 C part rating (REL-001). "
  "Section 4 gives every junction in that environment as well as in the literal worst cases.")
P(f"- Sun on a dark lid adds about {RES['iii'][2]['air']-n3['air']:.0f} C to the inside air on the typical day; a white lid about "
  f"{RES['iii'][3]['air']-n3['air']:.0f} C. If the lid can see the sun it should be white (high emissivity, low solar absorption), not black. "
  "Whether the dish shades the lid is not in any repo file.\n")


# ================================================================ 4. junction temperatures
def ring_r(cu, pad_t):
    """Board copper around one 5 x 6 mm FET, cooled through the gap pad to the block: fin of copper under a pad. [calc]
    Perimeter 16 mm (three sides of the body), width 4 mm, both ASSUMED; top layer only (conservative)."""
    kt, h = K_CU * cu, K_PAD / pad_t
    m = math.sqrt(h / kt)
    return 1.0 / (0.016 * math.sqrt(h * kt) * math.tanh(m * 0.004))


def fet_block_r(rjc, w, cu=CU_1OZ, pad_t=BLOCK_GAP, fet_h=1.2e-3):
    """Junction to block: RthJC, then (copper ring through the 2.0 mm pad) in parallel with (package top through the 0.8 mm pad)."""
    top = (pad_t - fet_h) / (K_PAD * 30e-6) + RJT_FET[w]
    ring = ring_r(cu, pad_t)
    return rjc + 1.0 / (1.0 / ring + 1.0 / top)


def spread_r(w, cu_outer=CU_1OZ, inner=CU_INNER, n_inner=2):
    """Board-cooled part: radial spreading in the copper from a 3 mm radius pad to 15 mm (ASSUMED geometry). [calc]
    typ: all layers stitched by vias; worst: outer layers only."""
    t = 2 * cu_outer + (n_inner * inner if w == 0 else 0.0)
    return math.log(15.0 / 3.0) / (2 * math.pi * K_CU * t)


def ind_free_r(irms, dcr_typ):
    """Inductor part-to-surroundings resistance from its own rating: 40 C rise at Irms with DCR typ. [calc]"""
    return 40.0 / (irms ** 2 * dcr_typ)


R_IND_CHG, R_IND_BST = ind_free_r(IRMS_CHG, DCR_CHG[0]), ind_free_r(IRMS_BST, DCR_BST[0])
R_IND_PI = ind_free_r(PI_IND_IRATED, PI_IND_DCR)


def ind_pad_r(w):
    gap = PED_GAP - IND_H[1 - w] if w == 0 else PED_GAP - IND_H[0]      # typ: 6.5 mm part (2.5 mm pad); worst: 5.9 mm part (3.1 mm pad)
    return gap / (K_PAD * IND_L * IND_W) + R_IND_INT[w], gap


def two_path(p, r1, t1, r2, t2):
    return (t1 / r1 + t2 / r2 + p) / (1 / r1 + 1 / r2)


def junctions(tped, tboard, tair, cu=CU_1OZ, n_inner=2, inner=CU_INNER, blocks=True):
    """Returns rows: (part, loss typ/worst, path text, R typ/worst, Tj typ/worst, Tj max).
    tped / tboard / tair are (typ, worst) pairs. Parts are at their own full load whatever the system case."""
    rows = []
    a = (CH["a"][0][1], CH["a"][1][1])
    d = (CH["d"][0][1], CH["d"][1][1])
    b10 = (boost(0, 1.0, 0), boost(0, 1.0, 1))
    sp = [spread_r(w, cu, inner, n_inner) for w in (0, 1)]

    def fet_under_block(name, p, rjc, tjmax, pblock):
        if blocks:
            r = [fet_block_r(rjc[w], w, cu) for w in (0, 1)]
            tj = [tped[w] + pblock[w] * R_JOINT + p[w] * r[w] for w in (0, 1)]
            path = "gap pad to block (0.8 mm on the package, 2.0 mm on the copper beside it, 3 W/m.K ASSUMED)"
        else:
            r = [rjc[w] + sp[w] * 2 for w in (0, 1)]
            tj = [tboard[w] + p[w] * r[w] for w in (0, 1)]
            path = "board copper only"
        rows.append((name, p, path, r, tj, tjmax))

    blkA = [a[w]["Q1"] + a[w]["Q2"] for w in (0, 1)]
    fet_under_block("Charger Q1 (buck high side), 36 V 8 A", [a[w]["Q1"] for w in (0, 1)], RJC_070, TJ_070, blkA)
    fet_under_block("Charger Q1, bound: 50 V 8 A", [d[w]["Q1"] for w in (0, 1)], RJC_070, TJ_070, [d[w]["Q1"] + d[w]["Q2"] for w in (0, 1)])
    fet_under_block("Charger Q2 (buck low side)", [a[w]["Q2"] for w in (0, 1)], RJC_070, TJ_070, blkA)
    fet_under_block("Charger Q3 (boost-leg high side, always on)", [a[w]["Q3"] for w in (0, 1)], RJC_070, TJ_070, [a[w]["Q3"] for w in (0, 1)])
    fet_under_block("Charger Q4 (boost-leg low side, off in buck mode)", [0.0, 0.0], RJC_070, TJ_070, [a[w]["Q3"] for w in (0, 1)])
    for nm, pl, rfree in (("Charger inductor SRP1265A-100M", [a[w]["L"] for w in (0, 1)], R_IND_CHG),
                          ("Boost inductor SRP1265A-6R8M", [b10[w]["L"] for w in (0, 1)], R_IND_BST)):
        if blocks:
            rp = [ind_pad_r(w)[0] for w in (0, 1)]
            tj = [two_path(pl[w], rp[w], tped[w], rfree, tboard[w]) for w in (0, 1)]
            rows.append((nm, pl, f"pad to the pedestal ({ind_pad_r(0)[1]*1e3:.1f} to {ind_pad_r(1)[1]*1e3:.1f} mm thick: the part is 6.2 +/- 0.3 mm, not 8.0) in parallel with its own surface",
                         [1 / (1 / rp[w] + 1 / rfree) for w in (0, 1)], tj, T_IND))
        else:
            rows.append((nm, pl, "own surface only", [rfree, rfree], [tboard[w] + pl[w] * rfree for w in (0, 1)], T_IND))
    pic = [a[w]["IC"] for w in (0, 1)]
    rows.append(("BQ25756 (36 V; REGN loss)", pic, "thermal pad and vias into the board", [PSIJB_BQ] * 2, [tboard[w] + pic[w] * PSIJB_BQ for w in (0, 1)], TJ_BQ))
    blkC = [b10[w]["QL"] + b10[w]["QH"] for w in (0, 1)]
    fet_under_block("Boost QL (low side), 10.5 V 66 W", [b10[w]["QL"] for w in (0, 1)], (RJC_670, RJC_670), TJ_670, blkC)
    fet_under_block("Boost QH (high side)", [b10[w]["QH"] for w in (0, 1)], (RJC_670, RJC_670), TJ_670, blkC)
    p = [b10[w]["IC"] for w in (0, 1)]
    rows.append(("LM5123", p, "board copper", [PSIJB_5123] * 2, [tboard[w] + p[w] * PSIJB_5123 for w in (0, 1)], TJ_5123))
    p = [PI_BUCK_5A[0] - PI_IND_5A[1], PI_BUCK_5A[1] - PI_IND_5A[0]]
    rows.append(("TPS56837 (Pi buck) at 5 A", p, "board copper only: no thermal pad, outside the pedestal", [PSIJB_568] * 2,
                 [tboard[w] + p[w] * PSIJB_568 for w in (0, 1)], TJ_568))
    p = list(PI_IND_5A)
    rows.append(("Pi-rail inductor MWSA1004S at 5 A", p, "own surface, on a hot board", [R_IND_PI] * 2, [tboard[w] + p[w] * R_IND_PI for w in (0, 1)], T_PI_IND))
    p = list(PI_DIODE_5A)
    r = [RJC_014 + sp[w] for w in (0, 1)]
    rows.append(("Ideal-diode FET BSC014N04LS at 5 A", p, "board copper", r, [tboard[w] + p[w] * r[w] for w in (0, 1)], TJ_014))
    p = [15 ** 2 * RDS_36[w] for w in (0, 1)]
    r = [RJC_36 + 2 * sp[w] for w in (0, 1)]
    rows.append(("Switch FETs SQJA36EP at 15 A, each (pair shares its copper)", p, "board copper", r, [tboard[w] + p[w] * r[w] for w in (0, 1)], TJ_36))
    p = [I_SPARE ** 2 * RON_1663[w] for w in (0, 1)]
    rows.append((f"TPS16630 at {I_SPARE} A, each", p, "PowerPAD into the board", [PSIJB_1663] * 2, [tboard[w] + p[w] * PSIJB_1663 for w in (0, 1)], TJ_1663))
    rows.append(("LM5163 at 150 mA (ASSUMED load)", [P_5163] * 2, "board copper", [PSIJB_5163] * 2, [tboard[w] + P_5163 * PSIJB_5163 for w in (0, 1)], TJ_5163))
    p = [CH["c"][w][1]["REV"] for w in (0, 1)]
    r = [RJC_070[w] + sp[w] for w in (0, 1)]
    rows.append(("PV reverse FET BSC070N10LS5 (18 V point, highest input current)", p, "board copper", r, [tboard[w] + p[w] * r[w] for w in (0, 1)], TJ_070))
    rows.append(("RP2350 (not a hot part; limited by the board)", [P_RP] * 2, "board copper", [RJA_RP] * 2, [tboard[w] + P_RP * RJA_RP for w in (0, 1)], TJ_RP))
    return rows


def verdict(tj, lim):
    return "PASS" if tj[1] <= lim else ("MARGINAL" if tj[0] <= lim else "FAIL")


# the three environments
E_SPEC = ((T_AMB, T_AMB), (T_AMB, T_AMB), (T_AMB, T_AMB))
E_DESIGN = ((T_DESIGN_AIR, T_DESIGN_AIR), (T_DESIGN_BOARD, T_DESIGN_BOARD), (T_DESIGN_AIR, T_DESIGN_AIR))


def env_of(key):
    n, wv = solve(key, 0, "nominal"), solve(key, 1, "nominal")     # nominal box, typ / worst losses
    return (n["ped"], wv["ped"]), (n["board"], wv["board"]), (n["air"], wv["air"])


J_SPEC = junctions(*E_SPEC)
J_DES = junctions(*E_DESIGN)
J_I, J_II = junctions(*env_of("i")), junctions(*env_of("ii"))
J_I5, J_II5 = junctions(*env_of("i5")), junctions(*env_of("ii5"))
NIGHT = ("Boost", "LM5123", "TPS56837", "Pi-rail", "Ideal-diode", "Switch FETs", "TPS16630", "LM5163", "RP2350")

P("## 4. Junction temperature of every hot part\n")
P("### 4.1 Thermal paths and where each resistance comes from\n")
P(f"- **FETs under a block.** Block underside is 2.0 mm above the board (`heat_path.json`); the FETs are 1.2 mm tall at most, so the pad is "
  f"0.8 mm on the package and 2.0 mm on the copper beside it. Pad {K_PAD:.0f} W/m.K ASSUMED (no repo file names a pad). Junction to the drain pad: "
  "RthJC from the FET file. From the drain copper up through the pad: a copper fin under a pad, 16 mm of perimeter x 4 mm (ASSUMED geometry), "
  f"top copper only: **{ring_r(CU_1OZ, BLOCK_GAP):.1f} K/W with 1 oz, {ring_r(2*CU_1OZ, BLOCK_GAP):.1f} K/W with 2 oz** [calc]. Through the package top: "
  f"{(BLOCK_GAP-1.2e-3)/(K_PAD*30e-6):.1f} K/W of pad [calc] + junction-to-top, which is NOT FOUND in either FET file: ASSUMED 10 (best) to 30 (worst) K/W. "
  f"Total junction to block: {fet_block_r(RJC_070[0],0):.1f} / {fet_block_r(RJC_070[1],1):.1f} K/W for the charger FET, "
  f"{fet_block_r(RJC_670,0):.1f} / {fet_block_r(RJC_670,1):.1f} K/W for the boost FET. Block joint, pedestal and epoxy: {R_JOINT} K/W ASSUMED, times the block's whole load.")
P(f"- **Inductors under the pedestal.** Pad on the top face ({IND_L*1e3:.1f} x {IND_W*1e3:.1f} mm, `srp1265a.md`), winding to top face NOT FOUND: ASSUMED 3 to 8 K/W. "
  f"In parallel, the part's own cooling, taken from its rating: 40 C rise at Irms with DCR typ gives {R_IND_CHG:.0f} K/W (10 uH) and {R_IND_BST:.0f} K/W (6.8 uH) [calc from `srp1265a.md` section 5].")
P(f"- **Board-cooled ICs:** junction = board temperature + loss x PsiJB (each part's datasheet file, section 10). "
  f"**Board-cooled FETs:** RthJC + spreading in the copper from a 3 mm to a 15 mm radius (ASSUMED geometry): {spread_r(0):.1f} K/W with all four layers "
  f"stitched (typ), {spread_r(1):.1f} K/W on the two outer layers only (worst) [calc]. For comparison the datasheet board figures are 50 K/W "
  "(BSC070N10LS5, 6 cm2 of 70 um), 41 K/W (NTMFS5C670NL, 650 mm2 of 2 oz) and 68 K/W (SQJA36EP, 1 inch square): those are junction to still air "
  "and already include the board-to-air step, which here is in the board temperature.")
P(f"- Every part is taken at its own full load (charger 8 A, boost 66 W at 10.5 V, Pi rail 5 A, switches 15 A, spares {I_SPARE} A), whatever the box case.")
P("- Limit = the part's maximum junction - 20 C (`_BRIEF.md`, REL-010). PASS: the worst column is inside the limit. MARGINAL: only the typ column is. FAIL: neither.\n")

P("### 4.2 Table\n")
P(f"Environments: **SPEC** = 45 C everywhere inside, as REL-010 is worded. **Design-to** = inside air {T_DESIGN_AIR:.0f} C, board {T_DESIGN_BOARD:.0f} C, lid at the pedestal "
  f"{T_DESIGN_AIR:.0f} C (section 3.3). **Pi 5 W** = the box model's own temperatures (nominal coefficients, 45 C outside, shade; typ / worst losses) for case (i) or (ii) with the board at full load and the Pi at 5 W: "
  f"inside air {env_of('i5')[2][0]:.0f} / {env_of('i5')[2][1]:.0f} C, mean board {env_of('i5')[1][0]:.0f} / {env_of('i5')[1][1]:.0f} C, lid at the pedestal {env_of('i5')[0][0]:.0f} / {env_of('i5')[0][1]:.0f} C at midday; "
  f"{env_of('ii5')[2][0]:.0f} / {env_of('ii5')[2][1]:.0f}, {env_of('ii5')[1][0]:.0f} / {env_of('ii5')[1][1]:.0f} and {env_of('ii5')[0][0]:.0f} / {env_of('ii5')[0][1]:.0f} C at night. "
  "**Literal worst** = case (i) or (ii) exactly as given, Pi at 25 W. Charger parts use case (i), everything else case (ii).\n")
P("| Part | Loss typ / worst (W) | Path | Rth typ / worst (K/W) | Tj max, limit (C) | Tj SPEC 45 C (C) | **Tj design-to (C), margin to the limit** | **Verdict, design-to** | Tj, Pi 5 W (C) | Verdict, Pi 5 W | Tj literal worst (C) | Verdict, literal |")
P("|---|---|---|---|---|---|---|---|---|---|---|---|")
VERD = []
for idx, row in enumerate(J_DES):
    name, p, path, r, tj, tmax = row
    night = name.startswith(NIGHT)
    lit = (J_II if night else J_I)[idx][4]
    p5 = (J_II5 if night else J_I5)[idx][4]
    lim = tmax - 20
    extra = " (105 against the 125 C recommended maximum)" if name.startswith("TPS16630") else ""
    v = (verdict(tj, lim), verdict(p5, lim), verdict(lit, lim))
    VERD.append((name, p, tj, lim, v, p5, lit))
    P(f"| {name} | {tw(p)} | {path} | {r[0]:.1f} / {r[1]:.1f} | {tmax:.0f}, {lim:.0f}{extra} | {J_SPEC[idx][4][0]:.0f} / {J_SPEC[idx][4][1]:.0f} | "
      f"**{tj[0]:.0f} / {tj[1]:.0f}** (margin {lim-tj[0]:.0f} / {lim-tj[1]:.0f}) | **{v[0]}** | {p5[0]:.0f} / {p5[1]:.0f} | {v[1]} | {lit[0]:.0f} / {lit[1]:.0f} | {v[2]} |")
P("")

# shunts: judged by power against a derated rating, because no thermal resistance exists for them
P("**Shunts** (no thermal resistance in any file, so they are judged by power). WSL2512: 1 W at 70 C, maximum 170 C (`shunt_wsl2512.md`); the derating "
  "curve is NOT FOUND, ASSUMED linear from 70 C to zero at 170 C (for the CSS2H bank shunt that line is the datasheet's own). Rule for sense parts: 50 % (`charger_bq25756.md` section 2).\n")
P("| Shunt | Current (A) | Loss (W) | Rating at 70 C (W) | Derated rating at an 85 C / 110 C board (W) [ASSUMED curve] | Use at 85 C / 110 C | Verdict |\n|---|---|---|---|---|---|---|")
SH = []
for nm, amps, rr, rate in (("Bank shunt 1 mohm (INA228), CSS2H-2512R-1L00F: 5 W at a 70 C terminal, straight line to zero at 170 C (`css2h-2512r-1l00f.md` p.1, p.3; `battery_side.md` section 3)", 15.0, R_SH_MAIN, 5.0),
                           ("Port shunt 2 mohm WSL2512, at the highest trip 10.7 A", 10.7, R_SH_PORT, WSL_P70),
                           ("Charger RBAT_SNS 5 mohm 2512 1 W, 8 A", 8.0, R_SNS, 1.0),
                           ("Charger RAC_SNS 5 mohm 2512 1 W, 7.3 A input limit", 7.32, R_SNS, 1.0),
                           ("Boost RS 5 mohm 2512 (2 W asked in `boost_lm5123.md`), 9.2 V", 8.0, 5e-3, 2.0),
                           ("Starlink RSENSE 2 mohm 2512, 7.7 A", 7.66, 2e-3, 1.0)):
    pw = amps ** 2 * rr
    d85, d110 = rate * (WSL_TMAX - 85) / (WSL_TMAX - 70), rate * (WSL_TMAX - 110) / (WSL_TMAX - 70)
    vd = "PASS" if pw / d110 <= 0.5 else ("MARGINAL" if pw / d85 <= 0.5 else "FAIL")
    SH.append((nm, pw, vd, pw / d85, pw / d110))
    P(f"| {nm} | {amps:.1f} | {pw:.2f} | {rate:.1f} | {d85:.2f} / {d110:.2f} | {100*pw/d85:.0f} % / {100*pw/d110:.0f} % | {vd} |")
P("")
q1 = VERD[0]
dq1 = [CH["a"][w][1]["Q1"] * fet_block_r(RJC_070[w], w) + (CH["a"][w][1]["Q1"] + CH["a"][w][1]["Q2"]) * R_JOINT for w in (0, 1)]
dq1_3 = [CH["b"][w][1]["Q1"] * fet_block_r(RJC_070[w], w) + (CH["b"][w][1]["Q1"] + CH["b"][w][1]["Q2"]) * R_JOINT for w in (0, 1)]
dql = [boost(0, 1, w)["QL"] * fet_block_r(RJC_670, w) + (boost(0, 1, w)["QL"] + boost(0, 1, w)["QH"]) * R_JOINT for w in (0, 1)]
P("What the table says:\n")
P(f"- **Charger Q1 carries the most heat of any part on the board and is the hottest of the parts under blocks.** It runs {dq1[0]:.0f} / {dq1[1]:.0f} C above the lid at the pedestal at 8 A (and {dq1_3[0]:.0f} / {dq1_3[1]:.0f} C at 3 A). "
  f"It stays under 130 C only while the lid at the pedestal is under {130-dq1[1]:.0f} C (worst) to {130-dq1[0]:.0f} C (typ). Most of that rise is the 2.0 mm of pad over the copper.")
P(f"- Boost QL runs {dql[0]:.0f} / {dql[1]:.0f} C above the pedestal; its 175 C rating gives it more room than the charger FETs have.")
J_NB = junctions(*E_DESIGN, blocks=False)
P(f"- **Without blocks** (board copper only, design-to environment): charger Q1 {J_NB[0][4][0]:.0f} / {J_NB[0][4][1]:.0f} C, Q3 {J_NB[3][4][0]:.0f} / {J_NB[3][4][1]:.0f} C, "
  f"boost QL {J_NB[8][4][0]:.0f} / {J_NB[8][4][1]:.0f} C, charger inductor {J_NB[5][4][0]:.0f} / {J_NB[5][4][1]:.0f} C. And then their {padded(CS['i'][0]):.1f} W would also have to leave "
  "through the inside air, which section 3 shows it cannot.")
bad5 = [f"{v[0].split(' (')[0].split(',')[0]} ({v[5][0]:.0f} / {v[5][1]:.0f} C against {v[3]:.0f}, {v[4][1]})" for v in VERD if v[4][1] != "PASS"]
P(f"- **In the design-to environment every part passes**, the tightest being the Pi-rail inductor ({VERD[12][3]-VERD[12][2][1]:.0f} C of margin), the Pi buck "
  f"({VERD[11][3]-VERD[11][2][1]:.0f} C) and charger Q1 ({VERD[0][3]-VERD[0][2][1]:.0f} C). That environment only exists if firmware sheds load to hold it.")
P(f"- **At 45 C outside with the board at full load, the box does not hold that environment even with the Pi at 5 W:** the model puts the mean board at "
  f"{env_of('i5')[1][0]:.0f} C at midday and {env_of('ii5')[1][0]:.0f} C at night. The parts under blocks still pass, because they are tied to the lid. "
  "The board-cooled parts are the ones that do not: " + "; ".join(bad5) + ".")
P("- So the order of failure is: the box, then the board-cooled parts through a hot board, and only last the power FETs. More copper under the "
  "board-cooled parts does not help when the board itself has nowhere to send the heat; a conduction path from the board's ground copper to the lid would "
  "(for example metal standoffs at the five M3 bosses up to the lid: an idea for CAD, not calculated here).")
P("- In the literal worst cases (Pi at 25 W) nearly everything fails. That is the box result of section 3 showing up in the table, not a set of part problems.\n")

# ================================================================ 5. blocks and pads
P("## 5. Which parts need a block or a pad, in priority order\n")
a0, a1, b0, b1 = CH["a"][0][1], CH["a"][1][1], boost(0, 1, 0), boost(0, 1, 1)
P("| Priority | Parts | Heat typ / worst (W) | What it needs | Board area to keep flat and clear for it |\n|---|---|---|---|---|")
P(f"| 1 | Charger Q1 + Q2 (buck leg) | {a0['Q1']+a0['Q2']:.1f} / {a1['Q1']+a1['Q2']:.1f} | Block 1, 15 x 20 mm. Both FETs side by side under it, drain copper filling the rest of the footprint | 15 x 20 = 300 mm2, nothing taller than 1.2 mm inside it |")
P(f"| 2 | Boost QL + QH | {b0['QL']+b0['QH']:.1f} / {b1['QL']+b1['QH']:.1f} | Block 2, 15 x 20 mm, same arrangement | 300 mm2 |")
P(f"| 3 | Charger Q3 + Q4 (boost leg) | {a0['Q3']:.1f} / {a1['Q3']:.1f} | Block 3, 15 x 20 mm. Q4 is idle in buck mode but takes Q2's role whenever the string is below the battery | 300 mm2 |")
P(f"| 4 | Charger inductor | {a0['L']:.1f} / {a1['L']:.1f} | Pad to the pedestal on its top face. **Pad must be 2.5 to 3.1 mm, not 1.0 mm**: the part is 6.2 +/- 0.3 mm under a 9.0 mm pedestal. Or CAD lowers the pedestal locally to 7.5 mm | body 13.5 x 12.5 = 169 mm2 under the pedestal |")
P(f"| 5 | Boost inductor | {b0['L']:.1f} / {b1['L']:.1f} | Same pad, same thickness | 169 mm2 under the pedestal |")
P(f"| 6 | BQ25756 | {a0['IC']:.2f} / {a1['IC']:.2f} | No block. 16 vias in the thermal pad (`bq25756.md` p.81), ground copper on both outer layers. Benefits from sitting beside block 1 | none extra |")
P(f"| 7 | TPS56837 + Pi inductor | {PI_BUCK_5A[0]:.2f} / {PI_BUCK_5A[1]:.2f} | Board copper only (outside the pedestal by the floorplan). Via array at PGND and wide pours at VIN / SW, as `pi_rail.md` section 11 already demands | about 15 x 15 mm of unbroken copper around it on both outer layers |")
P("| 8 | Switch FET pairs, shunts, eFuses | under 1 each | Board copper only | the bus pours they already sit in |")
P("")
P("**Are three 15 x 20 mm blocks enough?** Yes for the three FET groups, with nothing to spare: there are exactly three groups "
  "(charger buck leg, charger boost leg, boost pair) and three blocks. They are not enough for anything else, so the Pi buck cannot have one, "
  "and a fourth would be needed if the boost ever gets a second low-side FET (the fallback in `boost_lm5123.md` concern 1). "
  "Three things have to be right for the blocks to work as calculated:")
P(f"1. The pad over the copper is 2.0 mm thick and is the largest resistance in the chain. If CAD brings the blocks down to 1.5 mm (0.3 mm over a 1.2 mm FET), "
  f"the charger FET's junction-to-block figure falls from {fet_block_r(RJC_070[0],0):.1f} to {fet_block_r(RJC_070[0],0,pad_t=1.5e-3):.1f} K/W (typ) [calc]. Ask CAD.")
P("2. The pedestal has to be over the parts. The floorplan puts the charger at Yb 24 to 60 and asks for a zone of Xb 16 to 54, Yb 22 to 100 "
  "(38 x 78 mm); CAD's pedestal is about 48 x 60 mm over Xb 18 to 66, Yb 34 to 94 (`heat_path.json`). As drawn, the bottom 10 mm of the charger region "
  "is outside it. Either the pedestal grows or the charger FETs and inductor sit above Yb 34.")
P("3. Every block and the pedestal are at lid potential. The pads must insulate switch nodes at up to 58 V from it, with the pad's rated "
  "breakdown checked when a pad is chosen (no pad datasheet in the repo).\n")

# ================================================================ 6. layer count
J2 = junctions(*E_DESIGN, cu=2 * CU_1OZ)
J6 = junctions(*E_DESIGN, n_inner=4, inner=CU_1OZ)
P("## 6. Is 4 layers with the `layer_count.md` stack-up thermally adequate?\n")
P("| Part, design-to environment | 4 layers, 1 oz outer, 0.5 oz inner (the stack in `layer_count.md`) | 4 layers, 2 oz outer | 6 layers, 1 oz on all (ASSUMED stack) |\n|---|---|---|---|")
for i in (0, 3, 8, 11, 13, 14):
    P(f"| {J_DES[i][0]} | {J_DES[i][4][0]:.0f} / {J_DES[i][4][1]:.0f} C | {J2[i][4][0]:.0f} / {J2[i][4][1]:.0f} C | {J6[i][4][0]:.0f} / {J6[i][4][1]:.0f} C |")
P("")
P(f"- **4 layers is thermally adequate, and 6 layers would not fix anything that is wrong.** The heat leaves upward through the pads, so the copper that "
  f"matters is the top layer under the blocks and the outer layers around the board-cooled parts. 2 oz outer copper is worth about "
  f"{J_DES[0][4][0]-J2[0][4][0]:.0f} to {J_DES[0][4][1]-J2[0][4][1]:.0f} C on charger Q1 and {J_DES[14][4][1]-J2[14][4][1]:.0f} C on a switch FET at 15 A; "
  f"6 layers changes the FETs under blocks by nothing in this model and the board-cooled parts by a few degrees.")
P("- **Recommendation: 4 layers with 2 oz outer copper.** It is the cheap half of the gain, it also halves the bus-copper loss "
  "(`trace_widths.md`), and it is what the SPEC already asks for (1.4). The open item is unchanged from `layer_count.md`: JLCPCB's 2 oz track and "
  "gap rules against the 0.4 mm pitch QFN-80 are not on disk. If 2 oz cannot be had with that package, 1 oz still works by these numbers, with Q1 closer to its limit.")
P("- The stack's 0.0152 mm inner layers are close to useless for heat (and for current, as `trace_widths.md` says). Do not count on them.")
P("- What the numbers do argue for is not more layers but: a finished (not bare) lid, thinner pads under the blocks, the pedestal over the charger, "
  "and a limit on what the Pi and Starlink may dissipate when the box is hot.\n")

# ================================================================ 7. firmware
P("## 7. What the board should do when hot (PROPOSAL for firmware)\n")
P("### Sensors that exist\n")
P("| Sensor | Where (floorplan regions) | What it really reads | Use |\n|---|---|---|---|")
P("| SHT40 | MCU corner, Xb 62 to 69, Yb 1 to 7, behind slots | Inside air at the coolest corner of the board. -40 to 125 C, 0.2 C typ (`sht40.md`) | the box-air number for every threshold below |")
P("| INA228 die temperature | HUB region (positions in this table are the previous 70 x 100 floorplan: STALE, see `floorplan.md`) | Board temperature beside the bank shunt. +/-2 C max, range to 125 C (`ina228.md` p.5, p.6) | board temperature only. "
  "It is no longer a stand-in for the A pack: since D-018 the pack is at the bottom of the enclosure with the Pi between it and the board |")
P("| RP2350 internal sensor (ADC channel 8 on the QFN-80, `rp2350b.md`) | MCU region, Xb 48 to 70, Yb 0 to 20 | Its own die. Accuracy NOT FOUND in the repo file | cross-check only; alarm if it disagrees with the SHT40 by more than 10 C |")
P("| BQ25756 TS | 10 k NTC taped to pack A, 2-wire lead to J101 (D-018) | **The battery, not the board.** Stops charge at 0 C / 45 C in hardware (`charger_bq25756.md` section 5). The PR-CU-R567 has no NTC lead of its own and "
  "publishes no charge temperature range: 45 C is an assumption (D-018 item 8). NTC part and beta are the enclosure side's choice: NOT FOUND | charge cut-off only |")
P("| Wing pack NTCs (two) | 10 k NTC taped to each wing pack, through two dock pins, to J402 / J432 and the ADS1115 U465 (`wing_ntc.md`) | Each wing pack's surface. A few degrees (`wing_ntc.md` section 6) | firmware opens that pack's port outside 0 to 45 C while charging |")
P("| BQ25756 die | | No die temperature channel in its ADC (`bq25756.md` section 5, \"No die temperature channel is listed\"). It only shuts down at 150 C | none |")
P("| Pi 5 SoC | on the Pi | The Pi's own temperature, readable by the Pi and reportable over the I2C link | the Pi sheds its own load |")
P("")
P("**No sensor sits in the hot zone.** Nothing reads the charger FETs, the boost FETs or the lid. All eight ADC inputs are used (`port_switch.md` concern 5), "
  "so an NTC cannot simply be added. PROPOSAL for Gate 1: one I2C temperature sensor on the board between charger Q1 and the pedestal edge "
  "(part to be chosen with a datasheet file and an address check against `i2c_map.md`; nothing is added silently).\n")
P("### Thresholds\n")
P(f"From the numbers: Q1 runs {dq1[1]:.0f} C above the pedestal at 8 A and {dq1_3[1]:.0f} C at 3 A (worst columns), so 3 A is safe at any lid temperature the box "
  f"can reach while the Pi is alive, and 8 A is safe only with the lid at the pedestal under about {130-dq1[1]:.0f} C. The charger makes "
  f"{CH['a'][0][1]['total']:.1f} W at 8 A and {CH['b'][0][1]['total']:.1f} W at 3 A; the boost {boost(1,1,0)['total']:.1f} W at 60 W and nothing when off.\n")
P("| Level | Trigger (either sensor), 60 s average | Action | Release |\n|---|---|---|---|")
P("| 1 | SHT40 air >= 55 C, or INA228 die >= 70 C | Charge current limit to 3 A (drop the ICHG parallel leg, or the register). Log it | air <= 50 C and die <= 65 C |")
P("| 2 | air >= 62 C, or die >= 78 C | Starlink to its night pattern (15 min every 2 h, SPEC 1.5) even by day. Ask the Pi to drop its load | air <= 57 C |")
P("| 3 | air >= 68 C, or die >= 85 C | Starlink off. Pi shutdown request, wait 60 s, cut 5 V (the Pi is rated to 70 C). Charger stays at 3 A | air <= 58 C for 10 min |")
P("| 4 | air >= 75 C, or die >= 95 C | Charger off (EN_CHG = 0 / CE high). Only the always-on rail stays up | air <= 60 C for 10 min |")
P("| Hardware, no firmware | pack NTC at 45 C | BQ25756 suspends charge by itself (TS divider) | automatic |")
P("")
P("- With the proposed hot-zone sensor: charge current to 3 A when it reads 100 C, charger off at 115 C (Q1 would be near its 130 C limit at 8 A a little above that).")
P("- These are starting values. They are tied to the SHT40 corner, which reads lower than the air over the power stages; the offsets come from the "
  "bring-up measurements in section 8, and the thresholds are then moved, not guessed.")
n35, n25 = solve("iii", 0, "nominal", ta=35.0), solve("iii", 0, "nominal", ta=25.0)
P(f"- **What these thresholds mean with this model's numbers:** the typical day (Pi 5 W, Starlink 30 W, charge 3 A) gives {n3['air']:.0f} C inside at 45 C outside, "
  f"{n35['air']:.0f} C at 35 C outside and {n25['air']:.0f} C at 25 C outside. So at the SPEC's 45 C the station reaches level 3 and has to switch the Pi off; "
  "at 35 C it sits at level 2 with the Starlink duty-cycled; only around 25 C does the typical load run without any shedding. "
  "If the bring-up measurements confirm the model, the typical load itself is too much for this box in the hot hours.\n")

# ================================================================ 8. bring-up measurements
P("## 8. Measurements needed at bring-up (thermocouple points)\n")
P("Type K or T fine-wire thermocouples, taped or epoxied; box closed and sealed, lid fitted with its real finish, 2 h per point until the lid changes less than 1 C in 10 min. "
  "Log the SHT40, INA228 and RP2350 readings beside them.\n")
P("| # | Point | Why |\n|---|---|---|")
for i, (pt, why) in enumerate((
        ("Charger Q1 drain tab copper, at the package edge", "hottest part; junction = this + loss x RthJC"),
        ("Charger Q2 and Q3 drain tab copper", "loss split between the three FETs (the switching model)"),
        ("Charger inductor, side of the body", "core loss is an estimate with no data behind it"),
        ("BQ25756 package top (PsiJT 0.2 C/W, `bq25756.md` section 10)", "REGN loss; whether the idle leg switches"),
        ("Boost QL and QH drain tab copper", "the 0.83 W / 0.38 W switching question in `boost_lm5123.md` concern 1"),
        ("Boost inductor body", "same as the charger's"),
        ("TPS56837 package top (PsiJT 1.4 C/W) and its inductor", "only big part with no block"),
        ("Each block, at its screw; pedestal underside", "pad drop = FET tab - block; joint drop = block - pedestal"),
        ("Lid outside: over the pedestal, at the centre, at the far corner", "fin efficiency of the 1.5 mm sheet; the real W/K of the lid"),
        ("Inside air: 10 mm above the charger, beside the Pi, at the SHT40", "offset between the SHT40 and the real air; the 45 C question"),
        ("Board at the INA228, at the RP2350, at a switch-FET pair, at the bank shunt", "mean board temperature; the INA228 offset for the thresholds"),
        ("A pack surface (bottom of the enclosure, under the Pi), at both ends, beside the taped NTC", "the 45 C charge limit; the offset between the NTC and the pack"),
        ("Pi 5 SoC (its own sensor) and NVMe", "what the Pi really dissipates and where it throttles"),
        ("Outside air, shaded, 100 mm from the lid", "reference")), 1):
    P(f"| {i} | {pt} | {why} |")
P("")
P("Runs: (1) charger alone at 3 A and 8 A from a bench supply at 36 V, input and output power measured (gives the real loss to set against section 1); "
  "(2) boost alone at 30 W and 60 W from 10.5 V and 12.8 V; (3) Pi rail at 1 A and 5 A; (4) the three system cases with the real Pi and a dummy load for the dish; "
  "(5) case (iii) with a lamp or sun on the lid; (6) the level 1 to 4 firmware actions, checked by heating the box. "
  "Also measure SW1 and the boost switch node edges with a scope: the switching-loss rows rest on calculated edge times.\n")

# ================================================================ CONCERNS
q1v, q3v = VERD[0], VERD[3]
P("## CONCERNS\n")
conc = [
    f"**The SPEC's 45 C inside the box is wrong by about {n3['air']-T_AMB:.0f} C on a typical day and has no meaning at full load.** Typical day "
    f"({CS['iii'][0]['bt']+CS['iii'][0]['ot']:.0f} W): inside air about {n3['air']:.0f} C nominal ({bst['air']:.0f} best, {RES['iii'][1]['air']:.0f} worst), mean board about {n3['board']:.0f} C, at 45 C outside. "
    "Every calc that started from 45 C or from a \"60 C board\" (`boost_lm5123.md`, `pi_rail.md`, `always_on.md`) used too low a start.",
    f"**The Pi at 25 W cannot be cooled in this box.** Cases (i) and (ii) put {CS['i'][0]['bt']+CS['i'][0]['ot']:.0f} W and {CS['ii'][0]['bt']+CS['ii'][0]['ot']:.0f} W into a box that sheds about "
    f"{sustain(70,45):.0f} W at 70 C inside and 45 C outside ({sustain(70,35):.0f} W at 35 C outside). The model's {RES['i'][0]['air']:.0f} C and {RES['ii'][0]['air']:.0f} C are not reachable: the Pi (0 to 70 C, `rpi5.md`) stops first. "
    "The Pi's sustained power has to be capped by the system design; the board cannot fix it. 25 W and 5 W are both ASSUMED bounds: the Pi's real dissipation is not in the repo.",
    f"**Battery A (PR-CU-R567, 84 Wh, D-018) is in this enclosure and is charged only between {BAT_T_CHG[0]:.0f} and {BAT_T_CHG[1]:.0f} C** (SPEC 1.5; the vendor publishes no charge temperature range, so 45 C is an ASSUMPTION, D-018 item 8). "
    f"In this model the inside air is above 45 C whenever the outside is above about {45-(n3['air']-T_AMB):.0f} C on a typical day (rise {n3['air']-T_AMB:.0f} C), so a correctly working TS cut-off would refuse to charge the A pack on warm afternoons at Salonga's own 25 to 35 C. "
    "**Geometry changed with D-018 and this model does not follow it:** the pack is no longer beside the board. It lies at the bottom of the enclosure and the Pi lies between it and the board, so the nearer heat source for the pack is the Pi (5 to 25 W, ASSUMED bounds), not the board; "
    "the model has one inside-air node and no pack node, so it cannot say how much warmer or cooler the pack is than that air. No thermal resistance for the new arrangement is invented here: it needs the enclosure session's figures (section \"Stale inputs\" at the top). "
    f"The NTC taped to the pack reads the pack's surface, so the cut-off acts on the pack's own temperature. The leads add up to {I_A_MAX**2*R_LEADS_A[1]:.2f} W inside the enclosure at {I_A_MAX:.0f} A.",
    f"**Lid finish decides the result.** At 13 W through the lid: {r_p['lid']-T_AMB:.0f} C rise painted or anodised, {r_b['lid']-T_AMB:.0f} C bare (CAD's figure: 35 C). "
    "The lid's finish, its inside face, its tilt and whether the dish shades it are not in any repo file. Bare aluminium is the worst choice; white outside is the best if the sun can reach it "
    f"(dark lid in sun: +{RES['iii'][2]['air']-n3['air']:.0f} C inside; white: +{RES['iii'][3]['air']-n3['air']:.0f} C).",
    f"**Charger Q1 carries the most heat: {q1v[2][0]:.0f} / {q1v[2][1]:.0f} C against {q1v[3]:.0f} C in the design-to environment ({q1v[4][0]}), {q1v[5][0]:.0f} / {q1v[5][1]:.0f} C at full load on a 45 C day with the Pi at 5 W ({q1v[4][1]})**, with {CH['a'][0][1]['Q1']:.1f} / {CH['a'][1][1]['Q1']:.1f} W in it at 36 V and 8 A. "
    f"About {100*CH['a'][0][0]['Q1 switching (V x I overlap)']/CH['a'][0][1]['Q1']:.0f} % of that is switching loss from a calculated {CH['a'][0][1]['ton']*1e9:.0f} ns turn-on (5 V drive, 3.2 V plateau). "
    "It is a model with typical-only gate charges; it needs the bench efficiency run before anyone trusts either column.",
    f"**The 2.0 mm pad over the copper is the biggest resistance in the FET path** ({ring_r(CU_1OZ, BLOCK_GAP):.0f} K/W from the drain copper to the block; {ring_r(CU_1OZ, 1.5e-3):.0f} K/W if the pad were 1.5 mm). Junction-to-top of both FET types is NOT FOUND "
    "(ASSUMED 10 to 30 K/W), pad conductivity is ASSUMED 3 W/m.K, no pad is named in any repo file. Ask CAD for blocks at 1.5 mm.",
    f"**The inductors do not reach the pedestal with a 1.0 mm pad.** SRP1265A is 6.2 +/- 0.3 mm tall; the pedestal is at 9.0 mm; the gap is 2.5 to 3.1 mm. `heat_path.json` assumed 8.0 mm parts. "
    "A 3 mm pad works on paper; a local step in the pedestal is better.",
    "**The pedestal as drawn does not cover the charger region.** Charger at Yb 24 to 60 (`floorplan.md`), pedestal over Yb 34 to 94 and 48 x 60 mm (`heat_path.json`); the floorplan asked for Xb 16 to 54, Yb 22 to 100. Not agreed with CAD yet.",
    f"**Charger core loss has no data.** {CH['a'][0][0]['L core (ESTIMATE)']:.2f} / {CH['a'][1][0]['L core (ESTIMATE)']:.2f} W is scaled from a generic TI fit for a different inductance. "
    f"The inductor is at {VERD[5][2][0]:.0f} / {VERD[5][2][1]:.0f} C in the design-to environment against 130 C, and at 81 % of its Irms rating (`srp1265a.md` concern 1).",
    f"**BQ25756 dissipation is {CH['a'][0][1]['IC']:.2f} / {CH['a'][1][1]['IC']:.2f} W at 36 V and up to {CH['d'][1][1]['IC']:.2f} W at 50 V** against TI's 1 W REGN limit. The spread is whether two or four FETs' gates switch in buck mode "
    "(not stated in the datasheet file), the 5 V gate charge (NOT FOUND) and the switching quiescent current (NOT FOUND). Its junction is recommended to 125 C; the 130 C limit used here is from the 150 C absolute maximum.",
    f"**No temperature sensor is in the hot zone and the BQ25756 has no die-temperature reading.** The firmware thresholds lean on the SHT40 in the coolest corner and the INA228 on the battery edge. "
    "A hot-zone sensor is proposed; all ADC inputs are taken, so it has to be I2C. Decision for Gate 1.",
    f"**The mean board temperature is an estimate with one number behind it** (board to air {ENV['nominal']['h_board']:.0f} W/m2.K on {2*A_BOARD*1e4:.0f} cm2). It puts the board {n3['board']-n3['air']:.0f} C above the inside air on a typical day and "
    f"{RES['i5'][0]['board']-RES['i5'][0]['air']:.0f} C at full board load. The RP2350 (125 C absolute, 85 C ambient rating) and the Maxnetic dock connector ({MAXNETIC_T:.0f} C maximum) have no margin for a board or box above 85 C.",
    "**Polymer capacitor life is not calculated.** The OS-CON parts are rated 1000 h at 125 C (SXV) and 5000 h at 105 C (SVPF) (`bulk_caps.md`). At a 70 to 85 C box for months the life figure matters and is not in any calc.",
    f"**Bus-path resistances: the main fuse, battery A's leads and the contact maximum now come from `battery_side.md` section 5** ({R_FUSE_MAIN[0]*1e3:.1f} / {R_FUSE_MAIN[1]*1e3:.1f} mohm fuse, "
    f"{R_LEADS_A[0]*1e3:.1f} / {R_LEADS_A[1]*1e3:.1f} mohm leads, 10 mohm per contact). The PV fuse is {R_FUSE[0]*1e3:.1f} mohm cold from its datasheet (0451010.MRL); the Starlink lead is 20 AWG ({R_AWG20*1e3:.1f} mohm/m, D-014). Still ASSUMED: typical contact 5 mohm, the PV fuse hot ({R_FUSE[1]*1e3:.1f} mohm: NOT FOUND in the sheet), the Starlink lead length (85 mm), "
    f"and the pack's internal resistance (50 mohm ASSUMED and flagged, NOT FOUND for the PR-CU-R567), which alone is {I_A_MAX**2*R_PACK:.1f} W at {I_A_MAX:.0f} A if the figure is right. "
    f"With battery A at {I_A_MAX} A the fuse is {I_A_MAX**2*R_FUSE_MAIN[0]:.2f} / {I_A_MAX**2*R_FUSE_MAIN[1]:.2f} W and the leads {I_A_MAX**2*R_LEADS_A[0]:.2f} / {I_A_MAX**2*R_LEADS_A[1]:.2f} W: no longer negligible in the night case.",
    f"**2 oz outer copper is recommended, 6 layers is not justified by heat.** 2 oz is worth {J_DES[0][4][0]-J2[0][4][0]:.0f} to {J_DES[0][4][1]-J2[0][4][1]:.0f} C on Q1. The 2 oz design rules against the QFN-80 are still not on disk (`layer_count.md`).",
    "**All of this is arithmetic on assumed coefficients.** The natural-convection formulas, emissivities, inside film, wall figures and copper-spreading geometry are textbook values, not measurements of this box. "
    "The ranking of problems (box first, lid finish, pads, then Q1) is robust; the individual temperatures are +/-15 C at best. Section 8 lists what has to be measured.",
    "**Schedule.** Nothing here blocks Gate 1 (Dec 2) by itself, but items 1 to 4 and 7 to 8 need answers from Adi and CAD before placement, and items 2 and 3 can change the enclosure. Reported now, not at Gate 2.",
]
for i, cmsg in enumerate(conc, 1):
    P(f"{i}. {cmsg}")
P("")

# ================================================================ changes in this revision (inserted near the top)
# Headline numbers of the previous issue of thermal.md (before F-35 / F-36 / D-015 were taken in), copied from that file's tables.
OLD = {"i": dict(board=(10.01, 14.30), box=(35.5, 40.3), air=(150, 420)),
       "ii": dict(board=(5.46, 8.26), box=(31.6, 38.2), air=(145, 422)),
       "iii": dict(board=(3.76, 6.41), box=(8.8, 11.5), air=(72, 167))}
OLD_SHED70 = 8.3
OLD_BOARD_II5_W = 138.0   # previous issue (D-015 pack), section 4.2 header: night, Pi 5 W, worst column mean board
i_pv = 7.32               # A, highest input current limit (charger_bq25756.md section 3), for the fuse figures quoted below
i_sl = 2.2
chg_lines = ["## Changes in this revision (2026-11-30, D-018: battery A = PR-CU-R567, 84 Wh; board 174 x 66.5 working outline)\n",
             f"1. **Battery A is the PR-CU-R567 \"bar\":** leads 2 x 305 mm of 18 AWG, {R_LEADS_A[0]*1e3:.1f} / {R_LEADS_A[1]*1e3:.1f} mohm (was {R_LEADS_A_OLD[0]*1e3:.1f} / {R_LEADS_A_OLD[1]*1e3:.1f} mohm, 20 AWG), limit {I_A_MAX:.0f} A (was {I_A_MAX_OLD} A). "
             f"Lead loss at the limit {I_A_MAX**2*R_LEADS_A[0]:.2f} / {I_A_MAX**2*R_LEADS_A[1]:.2f} W (was {I_A_MAX_OLD**2*R_LEADS_A_OLD[0]:.2f} / {I_A_MAX_OLD**2*R_LEADS_A_OLD[1]:.2f} W). Section 2 and concerns re-computed.",
             "2. **Pack internal resistance: NOT FOUND for the new pack.** The 50 mohm assumption is kept and flagged; its row can be struck out.",
             "3. **No battery beside the board any more.** The pack is at the bottom of the enclosure, the Pi lies between it and the board. Text that placed the pack next to the board or used the INA228 as a stand-in for the pack is rewritten "
             "(section 2 lead paragraph, section 6 sensor table and bench list, the battery concern). No number follows from it: the model has no pack node.",
             f"4. **Pedestal 6.5 mm tall under a lid 15.5 mm over the board** (D-018): underside {PED_GAP*1e3:.1f} mm above the board, the same gap as before, so the inductor pad thickness of section 4 stands.",
             f"5. **Charge temperature window:** {BAT_T_CHG[0]:.0f} to {BAT_T_CHG[1]:.0f} C. No range is published for either pack (D-018 item 8); 45 C is an assumption, 0 C is SPEC 1.5. The -10 C figure of the old pack is gone.",
             "6. Two wing-pack NTC inputs added to the sensor table (`wing_ntc.md`).",
             "7. Nothing else is touched: charger, boost, Pi buck, spares, always-on losses and the whole enclosure model are as in the previous issue.",
             "",
             "### Stale inputs: these are still the OLD enclosure and need the enclosure session's figures before sections 3 to 5 mean anything for the D-018 enclosure\n",
             "| Input in this file | Value used | Source it came from | What is known now |",
             "|---|---|---|---|",
             f"| Lid area | {A_LID} m2 | CAD_SYNC exchange 9 (A was 235.9 x 201 mm) | NOT FOUND for the D-018 enclosure |",
             f"| Lid sheet thickness, conductivity | {T_LID*1e3:.1f} mm, {K_LID:.0f} W/m.K (ASSUMED alloy) | heat_path.json | NOT FOUND |",
             f"| Enclosure height, side-wall area | {BOX_H*1e3:.1f} mm, {A_SIDE:.3f} m2 | CAD_SYNC exchange 8 | D-018 gives 15.5 mm over the board and 3.5 mm under; outer size NOT FOUND in this repo |",
             f"| Lid characteristic length, spreading length | {L_CHAR} m, {L_FIN} m | derived from the old lid | follow the new lid |",
             f"| Pedestal plan size and position | {PED[0]*1e3:.0f} x {PED[1]*1e3:.0f} mm at old board coordinates | heat_path.json | height 6.5 mm known (D-018); plan size and position on the 174 x 66.5 board NOT FOUND |",
             f"| Block size and gap | {BLOCK[0]*1e3:.0f} x {BLOCK[1]*1e3:.0f} mm, {BLOCK_GAP*1e3:.1f} mm over the board | heat_path.json | NOT FOUND |",
             f"| Board area for the board-to-air step | {A_BOARD*1e4:.0f} cm2 (70 x 100) | old floorplan | working outline 174 x 66.5 = 115.7 cm2 (`floorplan.md`; shape not confirmed, D-018 heading). NOT applied: a new board in the old enclosure model would be a hybrid |",
             f"| Enclosure side's check figure | {CAD_FIGURE[1]:.0f} C rise at {CAD_FIGURE[0]:.0f} W | CAD_SYNC exchange 9 | for the old enclosure |",
             "| Where the Pi's and the pack's heat go | one inside-air node | this model | Pi now lies between the board and the pack: needs at least a second air node or the enclosure session's resistances. Not invented here |",
             "| Board coordinates in sections 5 and 6 (Xb, Yb) | old 70 x 100 floorplan | `floorplan.md` previous issue | redrawn on 174 x 66.5; positions here are stale |",
             "| All film and convection coefficients | section 3.1 | ASSUMED textbook values | unchanged status |",
             "",
             "**How the headline numbers moved** (typ / worst; inside air = typ losses with nominal coefficients / worst losses with worst coefficients, 45 C outside, shade; OLD enclosure model in both columns):\n",
             "| Case | Board total (W), before -> now | Heat in the box (W), before -> now | Inside air at 45 C outside (C), before -> now |",
             "|---|---|---|---|"]
for k in ("i", "ii", "iii"):
    o = OLD[k]
    chg_lines.append(f"| {CASES[k][0]} | {o['board'][0]:.2f} / {o['board'][1]:.2f} -> {CS[k][0]['bt']:.2f} / {CS[k][1]['bt']:.2f} | "
                     f"{o['box'][0]:.1f} / {o['box'][1]:.1f} -> **{CS[k][0]['bt']+CS[k][0]['ot']:.1f} / {CS[k][1]['bt']+CS[k][1]['ot']:.1f}** | "
                     f"{o['air'][0]} / {o['air'][1]} -> **{RES[k][0]['air']:.0f} / {RES[k][1]['air']:.0f}** |")
d_ii = (CS["ii"][1]["bt"] + CS["ii"][1]["ot"]) - OLD["ii"]["box"][1]
chg_lines += ["",
              f"- Night case, worst column: {d_ii:+.2f} W in the box. The only terms that move are battery A's leads and its current cap ({I_A_MAX:.0f} A instead of {I_A_MAX_OLD} A in the worst column: "
              f"leads {I_A_MAX**2*R_LEADS_A[1]-I_A_MAX_OLD**2*R_LEADS_A_OLD[1]:+.2f} W, assumed pack resistance {(I_A_MAX**2-I_A_MAX_OLD**2)*R_PACK:+.2f} W, and the current that A no longer carries moves to the two ports).",
              f"- Heat the box can shed at 70 C inside and 45 C outside: {OLD_SHED70} W before, {sustain(70, 45):.1f} W now (the enclosure model is unchanged). No conclusion of the previous issue changes.",
              f"- With both spare outputs at {I_SPARE} A as well, add {2*I_SPARE**2*RON_1663[0]:.2f} / {2*I_SPARE**2*RON_1663[1]:.2f} W to any board total.\n"]
# verdicts of the previous issue's section 4.2 that differ now: (Pi 5 W column worst Tj, verdict), (literal column worst Tj, verdict)
OLD_V = {"Charger Q1 (buck high side)": ((110, "PASS"), (132, "MARGINAL")), "Charger Q1, bound": ((120, "PASS"), (142, "MARGINAL")), "Charger Q2": ((89, "PASS"), (111, "PASS")),
         "Charger Q3": ((86, "PASS"), (108, "PASS")), "Charger Q4": ((74, "PASS"), (96, "PASS")), "Charger inductor": ((120, "PASS"), (158, "MARGINAL")),
         "Boost inductor": ((98, "PASS"), (138, "MARGINAL")), "BQ25756": ((163, "MARGINAL"), (237, "FAIL")), "Boost QL": ((94, "PASS"), (117, "PASS")), "Boost QH": ((74, "PASS"), (98, "PASS")),
         "LM5123": ((139, "MARGINAL"), (219, "FAIL")), "TPS56837": ((156, "MARGINAL"), (236, "FAIL")), "Pi-rail inductor": ((152, "FAIL"), (232, "FAIL")),
         "Ideal-diode FET": ((139, "MARGINAL"), (219, "FAIL")), "Switch FETs SQJA36EP": ((145, "PASS"), (226, "FAIL")), "TPS16630": ((144, "MARGINAL"), (224, "FAIL")),
         "LM5163": ((140, "MARGINAL"), (220, "FAIL")), "PV reverse FET": ((158, "MARGINAL"), (232, "FAIL")), "RP2350": ((139, "MARGINAL"), (219, "FAIL"))}
moved = []
for name, _p, _tj, lim, v, p5, lit in VERD:
    for key, ((o5, ov5), (ol, ovl)) in OLD_V.items():
        if name.startswith(key):
            if v[1] != ov5:
                moved.append(f"{key} {o5} -> {p5[1]:.0f} C against {lim:.0f} ({ov5} -> {v[1]}, Pi 5 W column)")
            if v[2] != ovl:
                moved.append(f"{key} {ol} -> {lit[1]:.0f} C against {lim:.0f} ({ovl} -> {v[2]}, literal column)")
chg_lines += [f"- **Section 4.2:** mean board in the night case with the Pi at 5 W, worst column: {OLD_BOARD_II5_W:.0f} -> {env_of('ii5')[1][1]:.0f} C. "
              "Verdicts that change against the previous issue (all 19 rows compared, both night columns): " + ("; ".join(moved) if moved else "none") + ".\n"]
out[CHANGES_AT:CHANGES_AT] = chg_lines

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
