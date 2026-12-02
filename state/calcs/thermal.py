#!/usr/bin/env python3
"""Board thermal estimate (THM-001, THM-003, THM-004, REL-010). Output: state/calcs/thermal.md

Every constant names the repo file (and section or datasheet page) it comes from.
ASSUMED = not in any repo file. [calc] = arithmetic here. NOT FOUND = looked for, not in the repo.
This is a paper estimate for Gate 1. It marks no requirement as passing.
"""
import json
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

# ================================================================ inputs: Starlink switch (B12 after D-022: dish fed at bus voltage, no 30 V converter)
# state/calcs/starlink_direct.md (a calculation and PROPOSAL; state/DECISIONS.md D-022 item 1 is the decision)
P_SL_MAX, V_SL_MIN = 60.0, 12.0     # section 0: dish 60 W maximum (PARTS.md section 11); 12.0 V = the dish sheet's minimum input
I_SL_DESIGN = P_SL_MAX / V_SL_MIN   # section 2: design current 5.00 A [calc]
P_SL_AVG = (25.0, 40.0)             # section 0: average band of the dish (PARTS.md section 11)
V_SL_FW = 12.4                      # section 5.3: PROPOSED dish-off threshold at the bank node (SPEC 1.5 has 12.0 V on load today)
V_SL_DAY, V_SL_NIGHT = 12.8, 10.5   # section 7.1: voltage at the switch taken for the cases of section 2 (12.8 V by day, 10.5 V in the night bound)
VREG_Q1 = (10.5e-3, 13.4e-3)        # section 3.1: Q1201 is an ideal diode, held at 10.5 typ / 13.4 max mV until I x RDS(on) is larger (lm74910-q1.md section 5, p.8)
RDS_36_TYP = 1.03e-3                # section 0: SQJA36EP typ at 25 C (sqja36ep.md p.1, p.2). The worst column uses RDS_36[1] below (1.90 mohm, max at 125 C), as that section does
R_SL_SNS = (2.0e-3, 2.0e-3 * 1.013)  # section 3.1: R1201 CSS2H-2512K-2L00F 2 mohm; worst +1.3 % (1 % + temperature term, starlink_direct.py RSENSE_TOL)
R_SL_LINK = (1.0e-3, 1.01e-3)       # section 3.1 (link column), section 5 table: JP1201, CSS2H-2512R-1L00F used as a link
IQ_74910 = (630e-6, 750e-6)         # section 7.2: LM74910 supply current while on, typ / max (lm74910-q1.md p.7)
R_SL_LADDER = 100e3 + 5.49e3        # section 3.4: R1207 + the interim R1208 (PROPOSED; the netlisted 6.34 k moves the loss by microwatts)
R_SL_DIV = 27e3 + 3.3e3             # section 1: sense divider on SL_OUT (PROPOSED)
R_SL_PD, V_SL_EN = 4.7e3, (3.3, 3.47)   # section 7.1 (starlink_direct.py b12_loss): SL_SW_EN pull-down, held high from the 3.3 V rail, typ / max
R_SL_OUT = 4.9e-3                   # ohm, section 7.1: SL_OUT strip + return once redrawn for 6 A. ASSUMED there (no layout). As drawn for 2.2 A it was 112 mohm round trip
R_AWG18 = 0.0209                    # ohm per metre at 20 C, section 5 (wire table) [calc there from copper resistivity]
L_SL_LEAD, T_LEAD_HOT = 0.17, 70.0  # m, C: section 5.1 / 7.1, lead from a header on the lower edge, hot = 70 C. Length and gauge are that file's open question Q2: ASSUMED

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
R_AWG18_OLD = 0.021             # previous issue: ASSUMED 18 AWG
# Battery A input stage after D-017: Q301 SQJA36EP + Q302 BSC014N06NS, pair maximum at 25 C / at 125 C (calcs/battery_input_stage.md section 4.5; was 2 x SQJA36EP = 2.48 / 3.80 mohm)
R_REVBLK = (2.69e-3, 4.17e-3)   # 4.17 since the 30 Nov refresh of battery_input_stage.py (BSC014N06NS 2.27 mohm at 125 C, rendered page); was 4.15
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
BAT_T_CHG = (0.0, 45.0)         # battery A = PR-CU-R567: charge allowed below 45 C (input of this revision). No pack file exists in state/datasheets/ and DECISIONS.md D-018 item 8 records that the vendor page states no range: carried as given, not from a datasheet. 0 C is SPEC 1.5 (no charge below 0 C)
MAXNETIC_T = 80.0               # state/CAD_SYNC.md exchange 4 (dock connector -55 to +80 C)

# ================================================================ inputs: enclosure (figures of 30 Nov 2026 for the D-018 enclosure)
# "ENC" below = the enclosure session's rough heat figures: state/CAD_SYNC.md, entry "Heat figures from CAD (rough)" (lid, gasket, faces,
# free air) and exchange 22 (Pi post 17 x 17, no face in direct sun), as repeated in the input of this revision. Rough, not measured.
A_LID = 0.0461                  # m2, ENC: lid 461 cm2
T_LID = 2.0e-3                  # m, ENC: 2.0 mm aluminium, black anodised
GASKET = 0.6e-3                 # m, ENC: silicone gasket between the lid and the printed plastic base. No heat path from lid to base is counted
A_FACES = (95 + 54 + 26 + 95) * 1e-4   # m2, ENC: the other free faces, printed plastic
V_AIR = 1.0e-3                  # m3, ENC: free inside air about 1.0 litre (steady state: not used in any number)
# Lid inner face above the board top: READ from the enclosure's frozen envelope file (read only, the same file scripts/make_outline_v6.py reads),
# key board.room_over. It was typed here as 15.5 mm until 2 Dec 2026 (DECISIONS.md D-018: the lid height of the 174 x 66.5 enclosure of 29 Nov);
# the enclosure has since raised the lid and 15.5 mm is now only its part-height limit (CAD_SYNC.md, entry of 2 Dec). No file, no result.
ENVELOPE = pathlib.Path("/Users/sandhyakothuri/dome/dome_cad/v2/pcb_envelope/board_envelope_v5.json")
if not ENVELOPE.is_file():
    raise SystemExit(f"thermal.py: enclosure envelope file not found: {ENVELOPE} (the lid height board.room_over is read from it; nothing written)")
H_INSIDE = float(json.loads(ENVELOPE.read_text())["board"]["room_over"]) * 1e-3   # m
if not 5e-3 < H_INSIDE < 60e-3:
    raise SystemExit(f"thermal.py: board.room_over in {ENVELOPE} is {H_INSIDE*1e3} mm: not a lid height (nothing written)")
A_BOARD = 0.174 * 0.097         # m2, working board 174 x 97 (state/placement/PACKING.md, fourth round); 4 layers
A_BOARD_OLD = 0.174 * 0.0665    # previous working outline (the previous issue still used the 70 x 100 board in its enclosure model)
POST = (0.017, 0.017)           # m, ENC exchange 22: aluminium post from the Pi processor to the lid, 17 x 17 mm
POST_DIST = 0.102               # m, PACKING.md section 4.1: charger FET group centre is 102 mm from the Pi post (input of this revision: about 100 mm)
# Lid contact blocks over the FET pairs: PACKING.md section 3, table "Lid block area per FET pair".
# order: charger buck pair Q101 + Q102, charger boost-leg pair Q103 + Q104. (The third block of that table, over Q1203 + Q1204, left with the 30 V converter: D-022.)
# h = block underside above the board; h_top = block underside above the board over the FET packages (None = the pad does not reach them)
RULES = {
    "A": dict(name="FETs only", h=2.0e-3, h_top=2.0e-3, area=(78e-6, 70e-6), size=("12.8 x 6.1", "11.4 x 6.1")),
    "B": dict(name="FETs + neighbouring 2 mm ceramics, flat block, pad fills the gap over the FETs", h=3.5e-3, h_top=3.5e-3,
              area=(297e-6, 296e-6), size=("20.0 x 14.9", "20.0 x 14.9")),
    "B_dry": dict(name="as B, but the 1.5 mm pad PACKING.md names: it does not reach the FET packages", h=3.5e-3, h_top=None,
                  area=(297e-6, 296e-6), size=("20.0 x 14.9", "20.0 x 14.9")),
    "B_step": dict(name="as B, block stepped down to 2.0 mm over the FETs", h=3.5e-3, h_top=2.0e-3,
                   area=(297e-6, 296e-6), size=("20.0 x 14.9", "20.0 x 14.9")),
}
RULE = "A"                      # rule used for sections 3, 4.2 and 6: the blocks as drawn today ("FETs only")
BLOCK_OLD = 300e-6              # m2, what the previous issue assumed per block (15 x 20 mm, 2.0 mm over the board)
CERAMIC_SHARE = (0.3, 0.5)      # ASSUMED share of the copper under a rule-B block that the ceramics' own pads take (typ / worst): NOT FOUND, range 0.2 to 0.6
A_PKG = 30e-6                   # m2, top face of a 5 x 6 mm FET package (bsc070n10ls5.md p.10: D 4.80 to 5.35, E 5.70 to 6.10), nominal as in the previous issue
FET_H_070 = (1.05e-3, 0.90e-3)  # BSC070N10LS5 height 0.90 to 1.20 mm (bsc070n10ls5.md p.10): typ = middle [calc], worst = lowest (thickest pad)
# Pedestal over the charger inductor: PACKING.md section 4.1 (Xb 30.7 to 45.7, Yb 65.9 to 79.7). Its second pedestal (Xb 114.6 to 129.6) was the removed converter's
PED_PLAN = 0.015 * 0.0138       # m2
PED_PAD = (1.0e-3, 1.3e-3)      # m, gap pad on the inductor top. ASSUMED 1.0 mm (input of this revision); worst + 0.3 mm = the part's height tolerance (srp1265a.md)
PED_CLEAR = 9.0e-3              # m, PACKING.md section 4.1 says the pedestals are "9.0 mm clear": with a 6.2 +/- 0.3 mm part that is a 2.5 to 3.1 mm pad, not 1.0 mm
CAD_FIGURE = (13.0, 35.0)       # OLD enclosure: CAD_SYNC exchange 9, "roughly 35 C over ambient at 13 W". No such check figure exists for the new lid
T_AMB = 45.0                    # state/datasheets/_BRIEF.md system numbers; SPEC section 16.5
T_AMB2 = 35.0                   # second outside temperature asked for in this revision
# Everything below in this block is ASSUMED (no repo file gives it). Three sets: best, nominal, worst.
SIG = 5.67e-8
ENV = {
    #            lid emissivity out, convection coefficient C in h = C (dT/L)^0.25, air-to-lid film inside, plastic faces, share of the Pi's heat that takes the post, board to air
    "best":    dict(eps=0.90, C=1.42, h_in=12.0, u_wall=3.5, f_post=0.7, h_board=10.0),
    "nominal": dict(eps=0.85, C=1.42, h_in=8.0,  u_wall=2.5, f_post=0.5, h_board=8.0),
    "worst":   dict(eps=0.80, C=0.59, h_in=4.0,  u_wall=1.5, f_post=0.3, h_board=6.0),
}
ENV_OLD_WORST_EPS = 0.10        # the previous issue's worst set had a bare aluminium lid; the lid is now stated black anodised
L_CHAR = 0.18                   # m, characteristic length of the lid: ASSUMED its short side (A is 180 wide, CAD_SYNC; the lid's outline is not in this repo)
K_LID = 160.0                   # W/m.K aluminium sheet (alloy not named anywhere; 130 to 220)
L_FIN = 0.10                    # m, ASSUMED mean distance heat has to travel sideways in the lid from a contact
R_FAR = 0.05                    # m, ASSUMED radius at which a contact's heat has spread into the lid (half the 100 mm between the Pi post and the charger blocks)
K_PAD = 3.0                     # W/m.K gap pad: ASSUMED typical, no repo file names a pad (1.5 to 6 on the market)
K_CU = 390.0                    # W/m.K copper
CU_1OZ, CU_INNER = 35e-6, 15.2e-6   # state/calcs/layer_count.md: JLC04161H-7628 stack-up
RJT_FET = (10.0, 30.0)          # K/W junction to package TOP of a 5 x 6 mm FET: NOT FOUND in any FET file, ASSUMED range
R_IND_INT = (3.0, 8.0)          # K/W winding to the inductor's top face: NOT FOUND, ASSUMED range
R_JOINT = 0.5                   # K/W block to lid joint (screw or bond), per block: ASSUMED

# ================================================================ inputs: bus copper between the blocks (state/placement/PACKING.md section 5, arrangement R4_min)
RHO_CU = 1.72e-8                # ohm.m at 20 C: the figure that reproduces PACKING.md's table (97.5 mm x 6.25 mm x 35 um = 7.7 mohm) [calc]
T_CU_HOT = 85.0                 # C, copper temperature of the worst column (the design-to board)


def strip(w_mm, l_mm, t=CU_1OZ):
    return RHO_CU * l_mm * 1e-3 / (w_mm * 1e-3 * t)


# name, forward resistance (PACKING.md table, mohm column), return resistance [calc from the return strip the table gives], design current (A), which current of a case flows in it
BUS = [
    ("PV_CONN_P / PV_NEG / PV_POS (top)", (1.9 + 2.9 + 1.5) * 1e-3, strip(3.25, 25.8), 7.3, "pv"),
    ("BATA (top)", 0.8e-3, strip(3.0, 35.0), 7.0, "a"),
    ("VBAT_SYS + VBAT_SYS_B, charger output (top + bottom)", 10.3e-3, strip(3.5, 64.8), 8.0, "chg"),
    ("BAT_BANK_P1 (bottom only, 97.5 mm)", 7.7e-3, strip(36.5, 60.0, CU_INNER), 12.0, "port"),
    ("BAT_BANK_P2 (bottom)", 4.3e-3, strip(6.25, 48.5), 12.0, "port"),
    ("PORT1 (bottom)", 1.3e-3, strip(6.25, 17.2), 12.0, "port"),
    ("PORT2 (bottom only, 101.2 mm)", 8.0e-3, strip(6.25, 71.5), 12.0, "port"),
    ("VLOAD_SL (top)", 2.3e-3, strip(19.25, 19.2, CU_INNER), 7.5, "sl"),
    ("SL_VIN (top)", 4.1e-3, strip(3.25, 5.2), 7.5, "sl"),
    ("SL_OUT to the dish header, to be redrawn for 6 A: ASSUMED, forward + return in one figure (`starlink_direct.md` 7.1)", R_SL_OUT, 0.0, 6.0, "sl"),
    ("VLOAD_PI, Pi feed (inner 2)", 24.2e-3, strip(1.0, 131.2), 2.7, "pi_in"),
    ("5V_PI (top)", 1.0e-3, strip(2.0, 13.0), 5.0, "pi_out"),
]
BUS_KEY = "Bus copper between the blocks (`PACKING.md` section 5)"
B12_KEY = "B12 Starlink switch (no 30 V converter: D-022)"
SL_LEAD_KEY = "Starlink lead in the box (0.17 m of 18 AWG + contacts; length, gauge and contacts ASSUMED)"
PI_KEY = "Pi 5 + NVMe (ASSUMED bound)"
# Idle: night, no PV, Pi off, loads off, load disconnect open. state/calcs/idle_budget.md "Totals at the battery", case A: 472 uA typ / 984 uA every maximum
P_IDLE = (472e-6 * 12.8, 984e-6 * 14.6)


def bus_loss(cur, w):
    """Loss in each bus for the currents of one case. typ: 20 C copper as PACKING.md; worst: copper at 85 C. Forward and return strips both counted."""
    k = 1.0 if w == 0 else 1 + CU_TC * (T_CU_HOT - 20.0)
    return {n: cur[key] ** 2 * (rf + rr) * k for n, rf, rr, _i, key in BUS}


# ================================================================ 1. charger loss budget
def core_est(rip, L, fsw):
    """Core loss of the 10 uH SRP1265A. Bourns gives no core-loss data (srp1265a.md NOT FOUND).
    Scaled from the only figure in the repo: 0.18 W for the 6.8 uH part of the same series in the removed 30 V converter at 10.5 V in
    (boost_lm5123.md section 14, TI's generic fit). Flux swing ~ L x dI / N, N ~ sqrt(L). Exponents ASSUMED."""
    rip_b = V_CORE_REF[0] * (1 - V_CORE_REF[0] / V_CORE_REF[1]) / (L_CORE_REF * F_CORE_REF)
    br = (L * rip) / (L_CORE_REF * rip_b) / math.sqrt(L_CHG / L_CORE_REF)
    fr = fsw / F_CORE_REF
    vals = [P_CORE_REF * fr ** a * br ** b for a in (1.2, 1.6) for b in (2.0, 2.5)]
    return P_CORE_REF * fr ** 1.4 * br ** 2.2, 2.0 * max(vals)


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
SHORT_AT = len(out)            # the short answer is inserted here once the numbers exist (end of the script)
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
  "Core loss: NOT FOUND for this part; scaled from the 0.18 W of the 6.8 uH part in the removed 30 V converter (`boost_lm5123.md` section 14, the only core-loss figure on file) with ASSUMED exponents. ESTIMATE.")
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


# ================================================================ 2. heat per block, four system cases
def sl_switch(v, p_dish, w):
    """B12 with the dish drawing p_dish W at v volts (constant power: ASSUMED in starlink_direct.md section 2). Same terms as
    starlink_direct.py b12_loss (its section 7.1): both FETs, sense resistor, link, LM74910 supply, ladder, sense divider, enable pull-down.
    D1201's leakage is not in it (no figure at 14.6 V in ss54.md). w = 0 typical, 1 worst."""
    if p_dish == 0:
        return dict(i=0.0, power=0.0, total=0.0)
    i = p_dish / v
    rds = (RDS_36_TYP, RDS_36[1])[w]
    r = {"Q1201 ideal diode": max(VREG_Q1[w] * i, i ** 2 * rds), "Q1202 disconnect": i ** 2 * rds,
         "R1201 2 mohm": i ** 2 * R_SL_SNS[w], "link JP1201": i ** 2 * R_SL_LINK[w]}
    power = sum(r.values())
    r["LM74910, ladder, divider, pull-down"] = IQ_74910[w] * v + v ** 2 / R_SL_LADDER + v ** 2 / R_SL_DIV + V_SL_EN[w] ** 2 / R_SL_PD
    return dict(r, i=i, power=power, total=sum(r.values()))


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
    return board, ia ** 2 * R_LEADS_A[w], ia ** 2 * R_PACK, ia, ip


def case(name, vbus, i_chg, chg_key, p_pi, p_sl, w):
    idle = p_pi == 0 and p_sl == 0 and not chg_key          # night, Pi and loads off, load disconnect open
    b = {}
    if chg_key:
        b["B1 charger + PV input"] = CH[chg_key][w][1]["total"]
    sw = sl_switch(V_SL_NIGHT if vbus < 11.5 else V_SL_DAY, p_sl, w)
    b[B12_KEY] = sw["total"]
    pr = pi_rail(p_pi, w)
    b["B10 Pi rail"] = pr["board"]
    i_load = (pr["inp"] + p_sl + sw["total"]) / vbus
    hb, p_leads, p_pack, i_a, i_p = hub(i_load, i_chg - i_load, w)
    b["B3 / B4 / B5 / B6 bus path"] = hb
    b["B7 / B8 always-on, MCU, sensors"] = P_IDLE[w] if idle else P_AON[w]
    # currents in the buses between the blocks (PACKING.md section 5)
    cur = dict(pv=CH[chg_key][w][1]["iin"] if chg_key else 0.0, chg=i_chg, a=i_a, port=i_p,
               sl=sw["i"], pi_in=pr["inp"] / vbus, pi_out=5.0 if p_pi >= 20 else p_pi * 1.03 / V_PI_SET)
    bl = bus_loss(cur, w)
    b[BUS_KEY] = sum(bl.values())
    o = {PI_KEY: p_pi, "Pi harness and contacts": pr["harness"],
         "Battery A leads, 2 x 305 mm 18 AWG (`battery_side.md` section 5)": p_leads,
         "Battery A internal resistance (ASSUMED 50 mohm)": p_pack,
         SL_LEAD_KEY: sw["i"] ** 2 * (2 * L_SL_LEAD * R_AWG18 * (1.0, 1 + CU_TC * (T_LEAD_HOT - 20.0))[w] + 2 * R_CONTACT[w])}
    return dict(name=name, board=b, other=o, bt=sum(b.values()), ot=sum(o.values()), i_load=i_load, i_net=i_chg - i_load,
                chg=CH[chg_key][w][1] if chg_key else None, sw=sw, pr=pr, i_a=i_a, cur=cur, bus=bl)


CASES = {
    "0":   ("(0) idle: night, Pi off, Starlink off, no PV", 12.8, 0.0, None, 0.0, 0.0),
    "i":   ("(i) midday: charge 8 A, Pi 25 W, Starlink 60 W", 13.5, 8.0, "a", 25.0, 60.0),
    "ii":  ("(ii) night: Pi 25 W + Starlink 60 W from 10.5 V", 10.5, 0.0, None, 25.0, 60.0),
    "iii": ("(iii) typical day: charge 3 A, Pi 5 W, Starlink 30 W", 13.5, 3.0, "b", 5.0, 30.0),
    # two extra cases used for the junction table: the board at full load, the Pi at its ASSUMED typical 5 W
    "i5":  ("(i) with the Pi at 5 W", 13.5, 8.0, "a", 5.0, 60.0),
    "ii5": ("(ii) with the Pi at 5 W", 10.5, 0.0, None, 5.0, 60.0),
}
CS = {k: (case(*v, 0), case(*v, 1)) for k, v in CASES.items()}

K2 = ("0", "iii", "ii", "i")     # idle, typical day, Starlink + Pi (night), full charge + loads (midday)
P("## 2. Heat per block and total, four system cases\n")
P("Sources: charger from section 1 (point (a) for 8 A, point (b) for 3 A); Starlink switch from `starlink_direct.md` sections 2, 3.1 and 7.1 "
  "(the dish is fed at bus voltage since D-022: no 30 V converter; the dish is a constant-power load, ASSUMED there; switch voltage 12.8 V by day and 10.5 V in the night bound, as its 7.1; "
  "60 W is taken as 60 W, no longer as the converter's 66 W; table below); Pi rail from `pi_rail.md` section 11 "
  "(96 % / 95 % at 5 A, 25.8 W out at the 5.160 V set point; at 1 A no figure exists, ASSUMED 95 % / 90 %); bus path [calc] from `sqja36ep.md`, `ina228.md`, "
  f"`shunt_wsl2512.md`, the main fuse F301 at {R_FUSE_MAIN[0]*1e3:.1f} / {R_FUSE_MAIN[1]*1e3:.1f} mohm (cold typ / at rated current, `battery_side.md` section 5) and contacts at "
  f"5 (ASSUMED) / 10 mohm (Molex limit, same section); the battery A input-stage pair Q301 (SQJA36EP) + Q302 (BSC014N06NS) at {R_REVBLK[0]*1e3:.2f} / {R_REVBLK[1]*1e3:.2f} mohm (D-017, `battery_input_stage.md` section 4.5); "
  f"the PV fuse 0451010.MRL at {R_FUSE[0]*1e3:.1f} mohm cold (datasheet) / {R_FUSE[1]*1e3:.1f} mohm hot (ASSUMED, no hot figure in the sheet); always-on from `always_on.md` section 12; "
  f"idle (night, Pi and loads off, load disconnect open) {P_IDLE[0]*1e3:.0f} / {P_IDLE[1]*1e3:.0f} mW from `idle_budget.md` (472 / 984 uA at the battery, case A). "
  "Typical Starlink power of 30 W is ASSUMED (inside the 25 to 40 W average band of `starlink_direct.md` section 0).\n")
SW_V = (14.6, 13.6, 12.8, V_SL_FW, V_SL_MIN, 11.0, V_SL_NIGHT)
SW_NOTE = {14.6: "bank full", 12.8: "nominal; the day cases", V_SL_FW: "PROPOSED dish-off threshold at the bank node (`starlink_direct.md` 5.3)",
           V_SL_MIN: "dish sheet minimum: the design point; firmware's dish-off level today (SPEC 1.5)", 11.0: "bound: firmware cuts every load (SPEC 1.5)", V_SL_NIGHT: "bound: the night case (ii)"}
P("**Starlink switch (B12) loss at the dish current over the bank's range** [calc, terms and figures of `starlink_direct.md` 3.1 and 7.1]: Q1201 as an ideal diode (10.5 typ / 13.4 max mV x I, or I^2 x RDS(on) if larger), "
  "Q1202 at 1.03 mohm typ / 1.90 mohm hot max, R1201 2 mohm, the 1 mohm link, and the LM74910 with its ladder, sense divider and enable pull-down. Current = dish power / voltage at the switch.\n")
P("| Voltage at the switch (V) | " + " | ".join(f"{pw:.0f} W: current (A); B12 loss typ / worst (W)" for pw in (*P_SL_AVG, P_SL_MAX)) + " | Note |")
P("|---|---|---|---|---|")
for v_ in SW_V:
    P(f"| {v_:.1f} | " + " | ".join(f"{pw / v_:.2f}; {sl_switch(v_, pw, 0)['total']:.2f} / {sl_switch(v_, pw, 1)['total']:.2f}" for pw in (*P_SL_AVG, P_SL_MAX)) + f" | {SW_NOTE.get(v_, '')} |")
P("")
_d0, _d1 = sl_switch(V_SL_MIN, P_SL_MAX, 0), sl_switch(V_SL_MIN, P_SL_MAX, 1)
P(f"- At the design current ({I_SL_DESIGN:.2f} A, 60 W at 12.0 V) the four power parts lose "
  f"{_d0['power']*1e3:.0f} / {_d1['power']*1e3:.0f} mW (`starlink_direct.md` 3.1 has 153 / 190 mW); the whole block {_d0['total']:.2f} / {_d1['total']:.2f} W. "
  "With the 30 V converter the same block was 2.7 to 3.8 W at 60 W in the 30 Nov issue of this file.")
P("- Below 12.0 V the dish is outside its sheet; what it draws there is not on file (`starlink_direct.md` section 2). The 11.0 and 10.5 V rows are bounds, not predictions.\n")
P("**Bus copper between the blocks** (`PACKING.md` section 5, working arrangement R4_min on 174 x 97, 1 oz copper). Each bus is scaled from its design current to the current of the case (loss goes with current squared). "
  "Forward strip from the table's mohm column; return strip [calc] from the width and length the table gives for it, same copper figures. typ = copper at 20 C as in that table; worst = copper at 85 C (x 1.26). "
  "The return figure is on the high side: the real return also spreads into the inner-1 ground plane.\n")
P("| Bus | Forward (mohm) | Return (mohm) [calc] | Design current (A) | Loss at the design current, forward + return (W) | " + " | ".join(CASES[k][0].split(":")[0] + " typ (A; W)" for k in K2[1:]) + " |")
P("|---|---|---|---|---|---|---|---|")
for n, rf, rr, i_d, key in BUS:
    P(f"| {n} | {rf*1e3:.1f} | {rr*1e3:.1f} | {i_d:.1f} | {i_d**2*rf:.2f} + {i_d**2*rr:.2f} | " + " | ".join(f"{CS[k][0]['cur'][key]:.1f}; {CS[k][0]['bus'][n]:.2f}" for k in K2[1:]) + " |")
P("| **Total (W), typ / worst** | | | | | " + " | ".join("**" + tw((CS[k][0]["board"][BUS_KEY], CS[k][1]["board"][BUS_KEY])) + "**" for k in K2[1:]) + " |")
P("")
P(f"- The two long bottom-only runs, PORT2 (1.15 W) and BAT_BANK_P1 (1.10 W), reach those figures only at 12 A in a port. In these cases a port carries at most {max(CS[k][w]['cur']['port'] for k in K2 for w in (0, 1)):.1f} A "
  "(typ: the three packs share equally; worst: battery A takes up to 7 A and the ports the rest), so they add little here. "
  f"Bound for one wing pack alone carrying the whole night load ({abs(CS['ii'][1]['i_net']):.1f} A through dock L: BAT_BANK_P2 + PORT2, forward + return, hot copper): "
  f"{CS['ii'][1]['i_net']**2*sum(rf+rr for n, rf, rr, _i, key in BUS if n.startswith(('BAT_BANK_P2', 'PORT2')))*(1+CU_TC*(T_CU_HOT-20)):.2f} W.")
P("- Pi feed: 0.18 W forward and 0.47 W return at 2.7 A (a 1.0 mm return strip 131 mm long). Charger output: 0.66 W forward and 0.58 W return at 8 A.")
P(f"- **The dish output strip is not drawn for its new current.** `PACKING.md` drew SL_OUT for 2.2 A at 30 V (0.75 mm, 112 mohm round trip): left like that it would lose {I_SL_DESIGN**2*0.1119:.1f} W at {I_SL_DESIGN:.0f} A. "
  f"The row above is the {R_SL_OUT*1e3:.1f} mohm round trip that `starlink_direct.md` 7.1 ASSUMES for a strip redrawn for 6 A; there is no layout behind it. VLOAD_SL and SL_VIN are as drawn (for 7.5 A).\n")
P(f"**Battery A's leads are off the board but inside the enclosure.** 2 x 305 mm of 18 AWG (D-018), {R_LEADS_A[0]*1e3:.1f} / {R_LEADS_A[1]*1e3:.1f} mohm (20 C / 70 C): "
  f"**{I_A_MAX**2*R_LEADS_A[0]:.2f} / {I_A_MAX**2*R_LEADS_A[1]:.2f} W at the pack's {I_A_MAX:.0f} A limit** (`battery_side.md` section 5; was {I_A_MAX_OLD**2*R_LEADS_A_OLD[0]:.2f} / {I_A_MAX_OLD**2*R_LEADS_A_OLD[1]:.2f} W with 20 AWG at {I_A_MAX_OLD} A). It is its own row below. "
  f"How much of the net battery current goes through battery A: typ = one third (A and two wing packs share equally, ASSUMED, as before; by capacity A would take 6.6 / 15.6 = 42 %); "
  f"worst = all of it up to {I_A_MAX:.0f} A (the D-018 pack limit), the rest through the two ports. **The pack's own internal resistance is NOT FOUND** "
  "(`battery_side.md` section 1.3); the 50 mohm row is the previous issue's ASSUMPTION, kept and flagged, shown separately so it can be struck out. "
  "The pack sits under or near the box, not beside the board. Its lead and internal-resistance rows are still counted as box heat (on the safe side); if the pack is outside the box they can be struck out.\n")
P(f"**Spare outputs:** off in all cases, as before. Each one at {I_SPARE} A adds {I_SPARE**2*RON_1663[0]:.2f} / {I_SPARE**2*RON_1663[1]:.2f} W on the board "
  f"(`spares.md` section 7: 0.61 W at 53 mohm; the previous issue said 3 A, 0.27 / 0.48 W); both together {2*I_SPARE**2*RON_1663[0]:.2f} / {2*I_SPARE**2*RON_1663[1]:.2f} W, "
  f"plus {2*I_SPARE:.1f} A more through the load-disconnect pair and the bus.\n")
P("**The Starlink dish itself is outside the box.** Its 30 to 60 W is not box heat; only the switch's loss and a few centimetres of "
  "lead are. The Pi's power is box heat in full. Cooling surfaces are the lid and the free faces the enclosure session lists (section 3); nothing else is counted.\n")
P("| Block | " + " | ".join(CASES[k][0] + ", typ / worst (W)" for k in K2) + " |")
P("|---|---|---|---|---|")
for blk in ("B1 charger + PV input", B12_KEY, "B10 Pi rail", "B3 / B4 / B5 / B6 bus path", BUS_KEY, "B7 / B8 always-on, MCU, sensors"):
    P(f"| {blk} | " + " | ".join(tw((CS[k][0]["board"].get(blk, 0), CS[k][1]["board"].get(blk, 0))) for k in K2) + " |")
P("| **Board total** | " + " | ".join("**" + tw((CS[k][0]["bt"], CS[k][1]["bt"])) + "**" for k in K2) + " |")
for o in CS["i"][0]["other"]:
    P(f"| {o} | " + " | ".join(tw((CS[k][0]["other"][o], CS[k][1]["other"][o])) for k in K2) + " |")
P("| **Pi + wiring + pack, in the box, off the board** | " + " | ".join("**" + tw((CS[k][0]["ot"], CS[k][1]["ot"]), 1) + "**" for k in K2) + " |")
P("| **Total heat in the box** | " + " | ".join("**" + tw((CS[k][0]["bt"] + CS[k][0]["ot"], CS[k][1]["bt"] + CS[k][1]["ot"]), 1) + "**" for k in K2) + " |")
P("| Load current on the bus (A) | " + " | ".join(tw((CS[k][0]["i_load"], CS[k][1]["i_load"])) for k in K2) + " |")
P("| Net battery current, + = charging (A) | " + " | ".join(tw((CS[k][0]["i_net"], CS[k][1]["i_net"])) for k in K2) + " |")
P("| of which through battery A, magnitude (A) | " + " | ".join(tw((CS[k][0]["i_a"], CS[k][1]["i_a"])) for k in K2) + " |")
P("")
P(f"- Midday at full load: the loads take {CS['i'][0]['i_load']:.1f} A of the charger's 8 A, so only about {CS['i'][0]['i_net']:.1f} A "
  "reaches the packs. \"Charging at 8 A\" means 8 A out of the charger (that is what RBAT_SNS regulates), not 8 A into the batteries.")
P(f"- **Case (ii) is a bound, not an operating point any more.** Firmware switches the dish off below 12.0 V on load (SPEC 1.5; {V_SL_FW} V at the bank node is PROPOSED in `starlink_direct.md` 5.3), so \"60 W from 10.5 V\" needs a dish that still runs there and firmware that has not acted. "
  f"It is kept so the night column can be compared with the 30 Nov issue. At {V_SL_FW} V the switch carries {P_SL_MAX/V_SL_FW:.2f} A and B12 loses {sl_switch(V_SL_FW, P_SL_MAX, 0)['total']:.2f} / {sl_switch(V_SL_FW, P_SL_MAX, 1)['total']:.2f} W.")
P(f"- The board alone makes {CS['i'][0]['bt']:.1f} / {CS['i'][1]['bt']:.1f} W at midday. "
  f"With the Pi the box holds {CS['i'][0]['bt']+CS['i'][0]['ot']:.0f} W at midday and {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.0f} W on a typical day.\n")


# ================================================================ 3. box air and lid temperature
def contact_area(rule, which=None):
    blk = RULES[rule]["area"]
    d = dict(chg=blk[0] + blk[1] + PED_PLAN, pi=POST[0] * POST[1])
    return d[which] if which else sum(d.values())


def box(q_cond, q_air, ta, e, rule=RULE):
    """Three nodes: outside air, lid (mean), inside air. q_cond enters the lid through metal (blocks, pedestals, Pi post);
    q_air has to cross the inside air film to the lid or leave through the plastic faces."""
    a_in = A_LID - contact_area(rule)
    g_il, g_w = e["h_in"] * a_in, e["u_wall"] * A_FACES
    a = g_il + g_w
    tl = ta + 10.0
    for _ in range(80):
        dt = max(tl - ta, 0.05)
        hc = e["C"] * (dt / L_CHAR) ** 0.25
        hr = e["eps"] * SIG * ((tl + 273.15) ** 2 + (ta + 273.15) ** 2) * (tl + ta + 546.3)
        g_lo = (hc + hr) * A_LID
        tl = 0.5 * tl + 0.5 * (ta + (q_cond + g_il * q_air / a) / (g_lo + g_il * g_w / a))
    ti = (q_air + g_il * tl + g_w * ta) / a
    m = math.sqrt((hc + hr) / (K_LID * T_LID))
    eta = math.tanh(m * L_FIN) / (m * L_FIN)
    return dict(lid=tl, air=ti, hc=hc, hr=hr, g_lo=g_lo, eta=eta, g_il=g_il, g_w=g_w)


def r_lid_local(r, area):
    """K/W from one contact to the lid's mean temperature: the sheet as a fin (as before) plus the squeeze of the heat
    out of a small contact into the 2.0 mm sheet, ln(R_FAR / a) / (2 pi k t). [calc], radii ASSUMED."""
    a = math.sqrt(area / math.pi)
    return (1 / r["eta"] - 1) / r["g_lo"] + math.log(max(R_FAR / a, 1.0)) / (2 * math.pi * K_LID * T_LID)


def ring_r(cu, pad_t, perim, width):
    """Board copper beside a FET, cooled through the gap pad to the block: a fin of copper under a pad. [calc]"""
    if perim <= 0 or width <= 0:
        return 1e9
    kt, h = K_CU * cu, K_PAD / pad_t
    m = math.sqrt(h / kt)
    return 1.0 / (perim * math.sqrt(h * kt) * math.tanh(m * width))


def fet_paths(rule, blk, w, cu=CU_1OZ, fet_h=FET_H_070):
    """Two ways from one FET into its block. Returns (junction to block through the package top, drain copper to block through
    the pad beside the package, pad thickness on the package).
    Rule A: the block is hardly larger than the two packages; the copper under it is what is left of its area, as a strip along one 6.1 mm side.
    Rule B: the old ring (16 mm of perimeter x 4 mm, ASSUMED) less the share the ceramics' pads take, under a 3.5 mm pad."""
    R = RULES[rule]
    if R["h_top"] is None:
        rtop, gap = 1e9, None
    else:
        gap = R["h_top"] - fet_h[w]
        rtop = gap / (K_PAD * A_PKG) + RJT_FET[w]
    if rule == "A":
        perim = 6.1e-3
        width = max(R["area"][blk] - 2 * A_PKG, 0.0) / 2 / perim
    else:
        perim, width = 0.016 * (1 - CERAMIC_SHARE[w]), 0.004
    return rtop, ring_r(cu, R["h"], perim, width), gap


def fet_solve(p, rjc, rtop, rring, rsp, tb, tbrd):
    """Junction and drain-copper nodes. Junction: loss p in, RthJC to the drain copper, rtop to the block.
    Drain copper: rring to the block, rsp to the board at tbrd. Returns (Tj, heat into the block). [calc]"""
    a, b, c_, d = 1 / rjc, 1 / rtop, 1 / rring, 1 / rsp
    det = -(a + b) * (a + c_ + d) + a * a
    b1, b2 = p + b * tb, -c_ * tb - d * tbrd
    tj = (b1 * -(a + c_ + d) + a * b2) / det
    tc = ((a + b) * b2 - a * b1) / det
    return tj, (tj - tb) * b + (tc - tb) * c_


def fet_block_r(rjc, w, rule=RULE, blk=0, cu=CU_1OZ, fet_h=FET_H_070):
    """Junction to block if the block were the only way out (no heat into the board)."""
    rtop, rring, _ = fet_paths(rule, blk, w, cu, fet_h)
    return 1.0 / (1.0 / (rjc + rring) + 1.0 / rtop)


def spread_r(w, cu_outer=CU_1OZ, inner=CU_INNER, n_inner=2):
    """Board-cooled part: radial spreading in the copper from a 3 mm radius pad to 15 mm (ASSUMED geometry). [calc]
    typ: all layers stitched by vias; worst: outer layers only."""
    t = 2 * cu_outer + (n_inner * inner if w == 0 else 0.0)
    return math.log(15.0 / 3.0) / (2 * math.pi * K_CU * t)


def ind_free_r(irms, dcr_typ):
    """Inductor part-to-surroundings resistance from its own rating: 40 C rise at Irms with DCR typ. [calc]"""
    return 40.0 / (irms ** 2 * dcr_typ)


R_IND_CHG = ind_free_r(IRMS_CHG, DCR_CHG[0])
R_IND_PI = ind_free_r(PI_IND_IRATED, PI_IND_DCR)


def ind_pad_r(w, pad=None):
    pad = PED_PAD[w] if pad is None else pad
    return pad / (K_PAD * IND_L * IND_W) + R_IND_INT[w]


def two_path(p, r1, t1, r2, t2):
    return (t1 / r1 + t2 / r2 + p) / (1 / r1 + 1 / r2)


def padded(c):
    """Loss of the parts that sit under a block or a pedestal: charger Q1 to Q3 and inductor."""
    g = c["chg"]
    return g["Q1"] + g["Q2"] + g["Q3"] + g["L"] if g else 0.0


def lid_split(c, w, rule, t_chg, t_board, s=1.0, cu=CU_1OZ):
    """Heat that the padded parts of one case send into the lid (all of them are the charger's). Parts with no loss are left out
    (their pads would also carry a little board heat to the lid: not counted, on the safe side)."""
    if not c["chg"]:
        return 0.0
    sp2 = 2 * spread_r(w, cu)
    g, q = c["chg"], 0.0
    for blk, names in ((0, ("Q1", "Q2")), (1, ("Q3",))):
        pb = sum(g[n] for n in names) * s
        rtop, rring, _ = fet_paths(rule, blk, w, cu, FET_H_070)
        for n in names:
            q += fet_solve(g[n] * s, RJC_070[w], rtop, rring, sp2, t_chg + pb * R_JOINT, t_board)[1]
    rp = ind_pad_r(w)
    return q + (two_path(g["L"] * s, rp, t_chg, R_IND_CHG, t_board) - t_chg) / rp


def solve(key, w, envname, ta=T_AMB, s=1.0, rule=RULE):
    """Box temperatures for one case. s scales every loss (used for the heat-shed table). The split of the padded parts' heat
    between lid and board is not assumed any more: it follows from the pad resistances, by iteration."""
    c, e = CS[key][w], ENV[envname]
    bt, ot = c["bt"] * s, c["ot"] * s
    q_post = e["f_post"] * c["other"][PI_KEY] * s
    q_chg = 0.0
    for _ in range(40):
        qc = q_chg + q_post
        r = box(qc, bt + ot - qc, ta, e, rule)
        t_board = r["air"] + (bt - q_chg) / (e["h_board"] * 2 * A_BOARD)
        t_chg = r["lid"] + q_chg * r_lid_local(r, contact_area(rule, "chg"))
        q_chg = 0.5 * q_chg + 0.5 * lid_split(c, w, rule, t_chg, t_board, s)
    r.update(board=t_board, t_chg=t_chg, t_post=r["lid"] + q_post * r_lid_local(r, contact_area(rule, "pi")),
             q_chg=q_chg, q_post=q_post, q_metal=q_chg + q_post, q_tot=bt + ot)
    return r


def sustain(t_air_max, ta, envname="nominal", key="iii"):
    """Total box heat (same split as case iii, typ losses) that brings the inside air to t_air_max. Bisection on a scale factor."""
    if t_air_max <= ta:
        return 0.0
    lo, hi = 0.0, 30.0
    for _ in range(30):
        s = 0.5 * (lo + hi)
        lo, hi = (s, hi) if solve(key, 0, envname, ta, s)["air"] < t_air_max else (lo, s)
    return s * (CS[key][0]["bt"] + CS[key][0]["ot"])


ROWS3 = ("0", "iii", "ii", "i", "i5", "ii5")
RES = {k: (solve(k, 0, "nominal"), solve(k, 1, "worst"), solve(k, 0, "nominal", ta=T_AMB2), solve(k, 1, "worst", ta=T_AMB2)) for k in ROWS3}
n3, bst = RES["iii"][0], solve("iii", 0, "best")
RES_B = {k: solve(k, 0, "nominal", rule="B") for k in ROWS3}

P("## 3. Box air and lid temperature\n")
P("### 3.1 Model and the coefficients assumed\n")
P(f"Nodes: outside air, lid, inside air, mean board. The lid is {T_LID*1e3:.1f} mm aluminium, black anodised, {A_LID*1e4:.0f} cm2, on a {GASKET*1e3:.1f} mm silicone gasket "
  f"over a printed plastic base (enclosure session's rough figures, `CAD_SYNC.md`). The other free faces are {A_FACES*1e4:.0f} cm2 of printed plastic (95 + 54 + 26 + 95). "
  f"Free inside air is about {V_AIR*1e3:.1f} litre; that only sets how fast the air follows, not where it ends, so no number here uses it. No face is in direct sun (enclosure session), so the sun cases of the previous issue are gone.\n")
P("Heat reaches the lid by metal in two places: the charger's two blocks and its inductor pedestal, and the 17 x 17 mm aluminium post from the Pi processor "
  f"(about {POST_DIST*1e3:.0f} mm from the charger FETs, `PACKING.md` section 4.1). All other heat goes into the inside air and has to cross an air film to the lid, or leave through the plastic faces. "
  "The gasket and the plastic base are taken as no path from the lid to anything else. "
  "**New in this issue:** how much of a padded part's heat goes up into the lid and how much goes down into the board is no longer a fixed share (0.85 / 0.75 / 0.6 before). "
  "It follows from the pad and copper resistances of section 4.1, so small blocks send less into the lid. All coefficients below are ASSUMED (textbook values, none is in a repo file):\n")
P("| Coefficient | best | nominal | worst | What it stands for |\n|---|---|---|---|---|")
P(f"| Lid outside emissivity (how well the surface radiates, 0 to 1) | {ENV['best']['eps']} | {ENV['nominal']['eps']} | {ENV['worst']['eps']} | black anodised aluminium. No measured figure for this lid is in the repo: ASSUMED 0.80 to 0.90. Radiation h = eps x sigma x (Ts^2 + Ta^2)(Ts + Ta). The previous issue's worst set was a bare lid (0.10); that is no longer the stated finish |")
P(f"| Natural convection, h = C x (dT / L)^0.25, L = {L_CHAR} m | C = {ENV['best']['C']} | {ENV['nominal']['C']} | {ENV['worst']['C']} | simplified laminar air formulas: 1.42 vertical plate, 0.59 hot plate facing down. The lid's real tilt on the dish is not in the repo. L = the lid's short side, ASSUMED 180 mm |")
P(f"| Inside air to lid film (W/m2.K) | {ENV['best']['h_in']} | {ENV['nominal']['h_in']} | {ENV['worst']['h_in']} | still air in a {H_INSIDE*1e3:.1f} mm gap plus radiation to the lid's inner face. Whether the inner face is anodised too is not stated (worst: it is not) |")
P(f"| Plastic faces, inside air to outside (W/m2.K) on {A_FACES*1e4:.0f} cm2 | {ENV['best']['u_wall']} | {ENV['nominal']['u_wall']} | {ENV['worst']['u_wall']} | two air films and the wall. Wall thickness and plastic NOT FOUND (2.5 = a 3 mm wall of k 0.2 W/m.K between films of 5 and 8). Worth {ENV['nominal']['u_wall']*A_FACES:.2f} W/K nominal: small beside the lid |")
P(f"| Share of the Pi's heat that takes the post to the lid | {ENV['best']['f_post']} | {ENV['nominal']['f_post']} | {ENV['worst']['f_post']} | NOT FOUND: the post's pads, its length and how much of the Pi's power is in the processor are not in any repo file. The rest goes into the inside air |")
P(f"| Board surface to inside air (W/m2.K), both faces, {2*A_BOARD*1e4:.0f} cm2 | {ENV['best']['h_board']} | {ENV['nominal']['h_board']} | {ENV['worst']['h_board']} | gives the mean board temperature above the air. Board is 174 x 97 now ({2*A_BOARD*1e4:.0f} cm2 of surface; the previous issue's model had 140 cm2) |")
P(f"| Lid sheet conductivity {K_LID:.0f} W/m.K (alloy not named: 130 to 220), spreading length {L_FIN*1e3:.0f} mm, spread radius {R_FAR*1e3:.0f} mm | | | | how much hotter the lid is at a contact than on average (section 3.3 columns \"lid at\") |")
P("")

P("### 3.2 Check of the lid alone: rise at 13 W, all through the lid\n")
P("The previous issue checked the enclosure side's own figure here (35 C rise at 13 W for the old 0.047 m2, 1.5 mm lid, `CAD_SYNC.md` exchange 9). "
  "The enclosure side has given no such figure for the new lid, so this is only my estimate for the same 13 W, to show what the lid does by itself.\n")
P("| Lid finish, orientation | h convection + radiation (W/m2.K) | Lid mean rise at 13 W (C) | Rise at a contact that takes all 13 W (C) |\n|---|---|---|---|")
chk = {}
for lab, eps, C in (("black anodised, vertical", 0.85, 1.42), ("black anodised, facing down", 0.85, 0.59),
                    ("for comparison only: bare aluminium, vertical", ENV_OLD_WORST_EPS, 1.42)):
    r = box(CAD_FIGURE[0], 0.0, T_AMB, dict(eps=eps, C=C, h_in=8.0, u_wall=0.0))
    r["ped"] = r["lid"] + CAD_FIGURE[0] * r_lid_local(r, contact_area(RULE, "chg"))
    chk[lab] = r
    P(f"| {lab} | {r['hc']:.1f} + {r['hr']:.1f} | {r['lid']-T_AMB:.0f} | {r['ped']-T_AMB:.0f} |")
P("")
r_p, r_d, r_b = chk["black anodised, vertical"], chk["black anodised, facing down"], chk["for comparison only: bare aluminium, vertical"]
P(f"- **{r_p['lid']-T_AMB:.0f} C of mean rise at 13 W for the black anodised lid standing upright, {r_d['lid']-T_AMB:.0f} C if it faces down.** The previous issue had 24 and 30 C for the old lid: "
  f"the new lid is the same size within 2 % ({A_LID*1e4:.0f} against 470 cm2), so the lid by itself sheds the same heat as before. A bare lid would have been {r_b['lid']-T_AMB:.0f} C: the anodising matters, and it is now stated.")
P(f"- The sheet is not one even temperature: fin efficiency about {r_p['eta']:.2f} over {L_FIN*1e3:.0f} mm ({T_LID*1e3:.1f} mm sheet; 0.86 with the old 1.5 mm), "
  "and a small contact adds its own squeeze, so the lid at a block runs hotter than the lid's mean (last column).")
P("- Radiation is more than half of what the lid sheds. It assumes the lid can see surroundings at the outside air temperature. If the lid faces the back of the dish at close range this is optimistic: not in any repo file.\n")

P("### 3.3 Results at 45 C and 35 C outside\n")
P("typ losses with the nominal coefficients, and worst losses with the worst coefficients (lid facing down, lowest emissivity, weakest films, least Pi heat through the post, all at once). "
  f"Lid blocks by the rule \"{RULES[RULE]['name']}\" (78 and 70 mm2); the other rule changes the box result by little and is given under the table. Shade: no face is in direct sun.\n")
P("| Case | Heat total (W) typ / worst | Into the lid by metal (W), nominal: charger + Pi post | Lid mean (C), nominal / worst | Lid at the charger blocks (C) | **Inside air at 45 C outside (C)**, nominal / worst | Mean board (C) | **Inside air at 35 C outside (C)**, nominal / worst |")
P("|---|---|---|---|---|---|---|---|")
for k in ROWS3:
    n, wv, n35, w35 = RES[k]
    P(f"| {CASES[k][0]} | {CS[k][0]['bt']+CS[k][0]['ot']:.1f} / {CS[k][1]['bt']+CS[k][1]['ot']:.1f} | {n['q_chg']:.1f} + {n['q_post']:.1f} | {n['lid']:.0f} / {wv['lid']:.0f} | "
      f"{n['t_chg']:.0f} / {wv['t_chg']:.0f} | **{n['air']:.0f} / {wv['air']:.0f}** | {n['board']:.0f} / {wv['board']:.0f} | **{n35['air']:.0f} / {w35['air']:.0f}** |")
P("")
P(f"- With the larger blocks (\"FETs + neighbouring 2 mm ceramics\", 296 and 297 mm2) the inside air at 45 C outside, nominal, is "
  + ", ".join(f"{RES_B[k]['air']:.0f} C in {CASES[k][0].split(':')[0]}" for k in ("iii", "ii", "i")) + f": within {max(abs(RES_B[k]['air']-RES[k][0]['air']) for k in ROWS3):.0f} C of the table. The block rule decides FET temperatures (section 4.3), not the box.")
P(f"- **The SPEC's \"45 C inside the box\" does not survive.** On the typical day (about {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.0f} W in the box) "
  f"the inside air is about **{n3['air']:.0f} C** with the nominal coefficients ({bst['air']:.0f} C best, {RES['iii'][1]['air']:.0f} C worst) at 45 C outside, "
  f"{n3['air']-T_AMB:.0f} C above the outside air, and {RES['iii'][2]['air']:.0f} C at 35 C outside. The mean board temperature is higher again, about {n3['board']:.0f} C.")
P(f"- **The full-power cases cannot be cooled by this enclosure.** With the Pi at 25 W the model gives {RES['i'][0]['air']:.0f} C (midday) and "
  f"{RES['ii'][0]['air']:.0f} C (night) of inside air at 45 C outside, and still {RES['i'][2]['air']:.0f} and {RES['ii'][2]['air']:.0f} C at 35 C outside. Those are not real operating temperatures: the Pi is rated 0 to 70 C (`rpi5.md`) and would "
  "throttle or stop long before. They mean a sustained 25 W Pi in this sealed box is not possible on a hot day, with any board. The post helps (it carries half of the Pi's heat in the nominal set) but the lid is the same size as before.")
P(f"- With the Pi held at 5 W and the board at full load the inside air is {RES['i5'][0]['air']:.0f} C at midday and {RES['ii5'][0]['air']:.0f} C at night (45 C outside).")
P(f"- Idle (night, Pi and loads off, {P_IDLE[0]*1e3:.0f} / {P_IDLE[1]*1e3:.0f} mW from `idle_budget.md`): the box is at the outside temperature.")
P("- **Heat the box can shed against inside-air temperature** (same split of heat as the typical day; nominal coefficients, with the worst-to-best range in brackets) [calc]:\n")
P("| Inside air (C) | Box heat shed at 45 C outside (W) | Box heat shed at 35 C outside (W) |\n|---|---|---|")
SHED = {}
for ti in (45.0, 50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 80.0):
    v = {ta: [sustain(ti, ta, en) for en in ("nominal", "worst", "best")] for ta in (T_AMB, T_AMB2)}
    SHED[ti] = v
    P(f"| {ti:.0f} | " + " | ".join(f"**{v[ta][0]:.1f}** ({v[ta][1]:.1f} to {v[ta][2]:.1f})" for ta in (T_AMB, T_AMB2)) + " |")
P("")
P(f"- Read it against section 2: the typical day puts {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.1f} / {CS['iii'][1]['bt']+CS['iii'][1]['ot']:.1f} W into the box, the night case {CS['ii'][0]['bt']+CS['ii'][0]['ot']:.0f} / {CS['ii'][1]['bt']+CS['ii'][1]['ot']:.0f} W, "
  f"midday {CS['i'][0]['bt']+CS['i'][0]['ot']:.0f} / {CS['i'][1]['bt']+CS['i'][1]['ot']:.0f} W. At 70 C inside the box sheds {SHED[70.0][T_AMB][0]:.1f} W on a 45 C day and {SHED[70.0][T_AMB2][0]:.1f} W on a 35 C day (nominal). "
  "The worst end of each bracket is a lid facing down with weak films; the best end is not a promise either.")
T_DESIGN_AIR, T_DESIGN_BOARD = 70.0, 85.0
P(f"- **Internal temperature to design to (PROPOSAL, unchanged): inside air {T_DESIGN_AIR:.0f} C, board {T_DESIGN_BOARD:.0f} C at the board-cooled parts, lid at the "
  f"blocks {T_DESIGN_AIR:.0f} C; firmware keeps the box at or under them by shedding load (section 7).** {T_DESIGN_AIR:.0f} C is the Pi's rated limit, so "
  f"there is no point designing the board for a hotter box; {T_DESIGN_BOARD:.0f} C is the top of the -40 to +85 C part rating (REL-001). "
  "Section 4 gives every junction in that environment as well as in the literal worst cases.")
P(f"- **Battery pack A** may be charged only below {BAT_T_CHG[1]:.0f} C (input of this revision; D-018 item 8 keeps it as an assumption because the vendor page gives no range; there is no pack file in `state/datasheets/`). "
  f"It sits under or near the box. On the typical day the inside air is above 45 C whenever the outside is above about {45-(solve('iii',0,'nominal',ta=25.0)['air']-25.0):.0f} C, "
  f"and the lid's mean is {n3['lid']:.0f} C at 45 C outside and {RES['iii'][2]['lid']:.0f} C at 35 C outside. Where the pack sits against those surfaces is not modelled (no pack node, no resistance from the enclosure side): see CONCERNS.\n")


# ================================================================ 4. junction temperatures
def junctions(tlid, tboard, tair, cu=CU_1OZ, n_inner=2, inner=CU_INNER, blocks=True, rule=RULE, ped_pad=None):
    """Returns rows: (part, loss typ/worst, path text, R typ/worst, Tj typ/worst, Tj max).
    tlid = lid at the charger contacts; tlid / tboard / tair are (typ, worst) pairs.
    Parts are at their own full load whatever the system case."""
    rows = []
    a = (CH["a"][0][1], CH["a"][1][1])
    d = (CH["d"][0][1], CH["d"][1][1])
    sp = [spread_r(w, cu, inner, n_inner) for w in (0, 1)]
    R = RULES[rule]

    def fet_under_block(name, p, rjc, tjmax, pblock, blk, tl, fh):
        r, tj, gaps = [], [], []
        for w in (0, 1):
            if blocks:
                rtop, rring, gap = fet_paths(rule, blk, w, cu, fh)
                gaps.append(gap)
                r.append(1.0 / (1.0 / (rjc[w] + rring) + 1.0 / rtop))
            else:
                rtop = rring = 1e9
                r.append(rjc[w] + 2 * sp[w])
            tj.append(fet_solve(p[w], rjc[w], rtop, rring, 2 * sp[w], tl[w] + pblock[w] * R_JOINT, tboard[w])[0])
        if blocks:
            top = "pad does not reach the package" if gaps[0] is None else f"{gaps[0]*1e3:.2f} to {gaps[1]*1e3:.2f} mm of pad on the package"
            path = f"gap pad to a {R['area'][blk]*1e6:.0f} mm2 block ({top}, {R['h']*1e3:.1f} mm on the copper beside it), and down into the board copper"
        else:
            path = "board copper only"
        rows.append((name, p, path, r, tj, tjmax))

    blkA = [a[w]["Q1"] + a[w]["Q2"] for w in (0, 1)]
    tc = tlid
    fet_under_block("Charger Q1 (buck high side), 36 V 8 A", [a[w]["Q1"] for w in (0, 1)], RJC_070, TJ_070, blkA, 0, tc, FET_H_070)
    fet_under_block("Charger Q1, bound: 50 V 8 A", [d[w]["Q1"] for w in (0, 1)], RJC_070, TJ_070, [d[w]["Q1"] + d[w]["Q2"] for w in (0, 1)], 0, tc, FET_H_070)
    fet_under_block("Charger Q2 (buck low side)", [a[w]["Q2"] for w in (0, 1)], RJC_070, TJ_070, blkA, 0, tc, FET_H_070)
    fet_under_block("Charger Q3 (boost-leg high side, always on)", [a[w]["Q3"] for w in (0, 1)], RJC_070, TJ_070, [a[w]["Q3"] for w in (0, 1)], 1, tc, FET_H_070)
    fet_under_block("Charger Q4 (boost-leg low side, off in buck mode)", [0.0, 0.0], RJC_070, TJ_070, [a[w]["Q3"] for w in (0, 1)], 1, tc, FET_H_070)
    nm, pl = "Charger inductor SRP1265A-100M", [a[w]["L"] for w in (0, 1)]
    if blocks:
        rp = [ind_pad_r(w, ped_pad[w] if ped_pad else None) for w in (0, 1)]
        pd = ped_pad or PED_PAD
        tj = [two_path(pl[w], rp[w], tc[w], R_IND_CHG, tboard[w]) for w in (0, 1)]
        rows.append((nm, pl, f"pad to its pedestal ({pd[0]*1e3:.1f} to {pd[1]*1e3:.1f} mm thick, ASSUMED) in parallel with its own surface",
                     [1 / (1 / rp[w] + 1 / R_IND_CHG) for w in (0, 1)], tj, T_IND))
    else:
        rows.append((nm, pl, "own surface only", [R_IND_CHG, R_IND_CHG], [tboard[w] + pl[w] * R_IND_CHG for w in (0, 1)], T_IND))
    pic = [a[w]["IC"] for w in (0, 1)]
    rows.append(("BQ25756 (36 V; REGN loss)", pic, "thermal pad and vias into the board", [PSIJB_BQ] * 2, [tboard[w] + pic[w] * PSIJB_BQ for w in (0, 1)], TJ_BQ))
    p = [PI_BUCK_5A[0] - PI_IND_5A[1], PI_BUCK_5A[1] - PI_IND_5A[0]]
    rows.append(("TPS56837 (Pi buck) at 5 A", p, "board copper only: no thermal pad, no block", [PSIJB_568] * 2,
                 [tboard[w] + p[w] * PSIJB_568 for w in (0, 1)], TJ_568))
    p = list(PI_IND_5A)
    rows.append(("Pi-rail inductor MWSA1004S at 5 A", p, "own surface, on a hot board", [R_IND_PI] * 2, [tboard[w] + p[w] * R_IND_PI for w in (0, 1)], T_PI_IND))
    p = list(PI_DIODE_5A)
    r = [RJC_014 + sp[w] for w in (0, 1)]
    rows.append(("Ideal-diode FET BSC014N04LS at 5 A", p, "board copper", r, [tboard[w] + p[w] * r[w] for w in (0, 1)], TJ_014))
    p = [15 ** 2 * RDS_36[w] for w in (0, 1)]
    r = [RJC_36 + 2 * sp[w] for w in (0, 1)]
    rows.append(("Switch FETs SQJA36EP at 15 A, each (pair shares its copper)", p, "board copper", r, [tboard[w] + p[w] * r[w] for w in (0, 1)], TJ_36))
    p = [sl_switch(V_SL_MIN, P_SL_MAX, w)["Q1201 ideal diode"] for w in (0, 1)]
    rows.append((f"Starlink switch Q1201 SQJA36EP (ideal diode) at {I_SL_DESIGN:.2f} A; Q1202 loses less", p, "board copper", r, [tboard[w] + p[w] * r[w] for w in (0, 1)], TJ_36))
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


# the environments
P45 = (T_AMB, T_AMB)
PD = (T_DESIGN_AIR, T_DESIGN_AIR)
E_SPEC = (P45, P45, P45)
E_DESIGN = (PD, (T_DESIGN_BOARD, T_DESIGN_BOARD), PD)


def env_of(key, rule=RULE):
    n, wv = solve(key, 0, "nominal", rule=rule), solve(key, 1, "nominal", rule=rule)     # nominal box, typ / worst losses
    return (n["t_chg"], wv["t_chg"]), (n["board"], wv["board"]), (n["air"], wv["air"])


EV = {(k, ru): env_of(k, ru) for k in ("i", "ii", "i5", "ii5") for ru in ("A", "B")}
J_SPEC = junctions(*E_SPEC)
J_DES = junctions(*E_DESIGN)
J_I, J_II = junctions(*EV[("i", RULE)]), junctions(*EV[("ii", RULE)])
J_I5, J_II5 = junctions(*EV[("i5", RULE)]), junctions(*EV[("ii5", RULE)])
NIGHT = ("Starlink switch", "TPS56837", "Pi-rail", "Ideal-diode", "Switch FETs", "TPS16630", "LM5163", "RP2350")
ra0, ra1 = fet_paths("A", 0, 0), fet_paths("A", 0, 1)
rb0, rb1 = fet_paths("B", 0, 0), fet_paths("B", 0, 1)

P("## 4. Junction temperature of every hot part\n")
P("### 4.1 Thermal paths and where each resistance comes from\n")
P(f"- **FETs under a block: three resistances now, not one.** (1) Junction through the package top and the pad into the block: pad thickness = block height less the FET's height "
  f"(BSC070N10LS5 0.90 to 1.20 mm, `bsc070n10ls5.md` p.10) over 30 mm2, plus junction-to-top, which is NOT FOUND in the FET file: ASSUMED 10 (typ) to 30 (worst) K/W. "
  "(2) Junction to the drain pad (RthJC from the FET file), then from the copper beside the package up through the pad into the block. (3) From the same drain copper sideways into the board "
  "(the board-cooled figure below, twice, because a pair shares its copper). The previous issue had (1) and (2) only, with a fixed ring of copper 16 mm x 4 mm under every block. "
  f"Pad {K_PAD:.0f} W/m.K ASSUMED (no repo file names a pad). Block to lid joint {R_JOINT} K/W ASSUMED, times the block's whole load.")
P(f"- **Rule A, \"FETs only\"** (block 2.0 mm above the board, 78 / 70 mm2, `PACKING.md` section 3): the block is hardly bigger than the two packages (2 x 30 mm2), so path (2) has only "
  f"{(78-60)/2:.0f} mm2 of copper per FET: {ra0[1]:.0f} K/W. Path (1): {ra0[2]*1e3:.2f} to {ra1[2]*1e3:.2f} mm of pad = {ra0[2]/(K_PAD*A_PKG):.1f} to {ra1[2]/(K_PAD*A_PKG):.1f} K/W, plus the unknown junction-to-top: {ra0[0]:.0f} / {ra1[0]:.0f} K/W. "
  f"**Junction to block if the block were the only way out: {fet_block_r(RJC_070[0],0,'A'):.1f} / {fet_block_r(RJC_070[1],1,'A'):.1f} K/W for the charger buck pair.** The issue before 30 Nov had 9.5 / 12.8 K/W with 300 mm2 blocks. "
  "Under this rule nearly everything rests on the junction-to-top figure that no datasheet file gives.")
P(f"- **Rule B, \"FETs + neighbouring 2 mm ceramics\"** (block 3.5 mm above the board, 296 and 297 mm2): the copper ring is back (16 mm x 4 mm ASSUMED, less {CERAMIC_SHARE[0]*100:.0f} / {CERAMIC_SHARE[1]*100:.0f} % ASSUMED for the ceramics' own pads) "
  f"but under 3.5 mm of pad: {rb0[1]:.0f} / {rb1[1]:.0f} K/W. Over the FET packages the gap is {rb0[2]*1e3:.2f} to {rb1[2]*1e3:.2f} mm. **`PACKING.md` names a 1.5 mm pad for this rule: that pad touches the 2.2 mm ceramics but does not reach the FETs.** "
  f"Three variants are therefore carried in section 4.3: B = pad material fills the whole gap over the FETs ({rb0[0]:.0f} / {rb1[0]:.0f} K/W through the top; junction to block alone {fet_block_r(RJC_070[0],0,'B'):.1f} / {fet_block_r(RJC_070[1],1,'B'):.1f} K/W); "
  f"B-dry = the 1.5 mm pad as named, copper ring only ({fet_block_r(RJC_070[0],0,'B_dry'):.1f} / {fet_block_r(RJC_070[1],1,'B_dry'):.1f} K/W); "
  f"B-step = the block steps down to 2.0 mm over the FETs ({fet_block_r(RJC_070[0],0,'B_step'):.1f} / {fet_block_r(RJC_070[1],1,'B_step'):.1f} K/W).")
P(f"- **The charger inductor under its pedestal** (15 x 13.8 mm, `PACKING.md` section 4.1). Pad on the top face ({IND_L*1e3:.1f} x {IND_W*1e3:.1f} mm, `srp1265a.md`). **Pad thickness ASSUMED {PED_PAD[0]*1e3:.1f} mm** "
  f"(worst {PED_PAD[1]*1e3:.1f} mm: the part is 6.2 +/- 0.3 mm tall), which needs the pedestal underside about 7.2 mm above the board. `PACKING.md` gives the pedestal as \"9.0 mm clear\"; "
  f"at 9.0 mm the pad would be {(PED_CLEAR-IND_H[1])*1e3:.1f} to {(PED_CLEAR-IND_H[0])*1e3:.1f} mm. Both are worked (section 4.3). Winding to top face NOT FOUND: ASSUMED 3 to 8 K/W. "
  f"In parallel, the part's own cooling, taken from its rating: 40 C rise at Irms with DCR typ gives {R_IND_CHG:.0f} K/W (10 uH) [calc from `srp1265a.md` section 5].")
P(f"- **Board-cooled ICs:** junction = board temperature + loss x PsiJB (each part's datasheet file, section 10). "
  f"**Board-cooled FETs:** RthJC + spreading in the copper from a 3 mm to a 15 mm radius (ASSUMED geometry): {spread_r(0):.1f} K/W with all four layers "
  f"stitched (typ), {spread_r(1):.1f} K/W on the two outer layers only (worst) [calc]. For comparison the datasheet board figures are 50 K/W "
  "(BSC070N10LS5, 6 cm2 of 70 um) and 68 K/W (SQJA36EP, 1 inch square): those are junction to still air "
  "and already include the board-to-air step, which here is in the board temperature.")
P(f"- Every part is taken at its own full load (charger 8 A, Starlink switch {I_SL_DESIGN:.2f} A, Pi rail 5 A, bus switches 15 A, spares {I_SPARE} A), whatever the box case.")
P("- Limit = the part's maximum junction - 20 C (`_BRIEF.md`, REL-010). PASS: the worst column is inside the limit. MARGINAL: only the typ column is. FAIL: neither.\n")

P("### 4.2 Table\n")
e5, e5n = EV[("i5", RULE)], EV[("ii5", RULE)]
P(f"Lid blocks by rule A (\"FETs only\", as drawn today); both rules side by side in section 4.3. Rth for the parts under blocks = junction to block alone; the Tj columns also use the path into the board. "
  f"Environments: **SPEC** = 45 C everywhere inside, as REL-010 is worded. **Design-to** = inside air {T_DESIGN_AIR:.0f} C, board {T_DESIGN_BOARD:.0f} C, lid at the blocks "
  f"{T_DESIGN_AIR:.0f} C (section 3.3). **Pi 5 W** = the box model's own temperatures (nominal coefficients, 45 C outside; typ / worst losses) for case (i) or (ii) with the board at full load and the Pi at 5 W: "
  f"inside air {e5[2][0]:.0f} / {e5[2][1]:.0f} C, mean board {e5[1][0]:.0f} / {e5[1][1]:.0f} C, lid at the charger blocks {e5[0][0]:.0f} / {e5[0][1]:.0f} C at midday; "
  f"inside air {e5n[2][0]:.0f} / {e5n[2][1]:.0f} and mean board {e5n[1][0]:.0f} / {e5n[1][1]:.0f} C at night (no block is in use then). "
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
                           (f"Starlink RSENSE R1201 2 mohm 2512, dish design current (was 7.7 A; rating kept at the 1 W of the previous issue: the part named since, CSS2H-2512K-2L00F, is 5 W in `derating.md`)", I_SL_DESIGN, R_SL_SNS[0], 1.0)):
    pw = amps ** 2 * rr
    d85, d110 = rate * (WSL_TMAX - 85) / (WSL_TMAX - 70), rate * (WSL_TMAX - 110) / (WSL_TMAX - 70)
    vd = "PASS" if pw / d110 <= 0.5 else ("MARGINAL" if pw / d85 <= 0.5 else "FAIL")
    SH.append((nm, pw, vd, pw / d85, pw / d110))
    P(f"| {nm} | {amps:.1f} | {pw:.2f} | {rate:.1f} | {d85:.2f} / {d110:.2f} | {100*pw/d85:.0f} % / {100*pw/d110:.0f} % | {vd} |")
P("")
q1 = VERD[0]
dq1 = [J_DES[0][4][w] - T_DESIGN_AIR for w in (0, 1)]
dq1_3 = []
for w in (0, 1):
    _g = CH["b"][w][1]
    _rt, _rr, _ = fet_paths(RULE, 0, w)
    dq1_3.append(fet_solve(_g["Q1"], RJC_070[w], _rt, _rr, 2 * spread_r(w), T_DESIGN_AIR + (_g["Q1"] + _g["Q2"]) * R_JOINT, T_DESIGN_BOARD)[0] - T_DESIGN_AIR)
J_NB = junctions(*E_DESIGN, blocks=False)
J4 = {ru: junctions(*E_DESIGN, rule=ru) for ru in RULES}
J5 = {ru: junctions(*EV[("i5", ru)], rule=ru) for ru in ("A", "B")}
J_PED9 = junctions(*E_DESIGN, ped_pad=(PED_CLEAR - IND_H[1], PED_CLEAR - IND_H[0]))
FET_ROWS = (0, 1, 2, 3)
# issue before 30 Nov (300 mm2 blocks, old model), section 4.2: design-to and Pi 5 W columns, typ / worst
OLD_FET = {0: ((88, 106), (85, 110)), 1: ((92, 116), (90, 120)), 2: ((79, 85), (76, 89)), 3: ((78, 82), (76, 86))}


def cell(tj, lim):
    return f"{tj[0]:.0f} / {tj[1]:.0f} {verdict(tj, lim)}"


P("What the table says:\n")
P(f"- **Charger Q1 carries the most heat of any part on the board and is the hottest of the parts under blocks.** With the blocks as drawn (rule A) it runs {dq1[0]:.0f} / {dq1[1]:.0f} C above the lid at its block at 8 A "
  f"(and {dq1_3[0]:.0f} / {dq1_3[1]:.0f} C at 3 A) with the board at 85 C. The issue before 30 Nov had 18 / 36 C. It stays under 130 C only while the lid at the block is under about {130-dq1[1]:.0f} C (worst) to {130-dq1[0]:.0f} C (typ).")
P(f"- Under rule A the block takes only part of Q1's heat: junction to block alone is {J_DES[0][3][0]:.1f} / {J_DES[0][3][1]:.1f} K/W, so "
  f"if the block were the only way out Q1 would be at {T_DESIGN_AIR + J_DES[0][1][0]*J_DES[0][3][0] + (CH['a'][0][1]['Q1']+CH['a'][0][1]['Q2'])*R_JOINT:.0f} / "
  f"{T_DESIGN_AIR + J_DES[0][1][1]*J_DES[0][3][1] + (CH['a'][1][1]['Q1']+CH['a'][1][1]['Q2'])*R_JOINT:.0f} C. The rest goes down into the board, which is why the table's figure is lower and why it moves with the board temperature.")
_sq = next(v for v in VERD if v[0].startswith("Starlink switch"))
P(f"- The Starlink switch is not a hot part any more: Q1201 loses {_sq[1][0]*1e3:.0f} / {_sq[1][1]*1e3:.0f} mW at {I_SL_DESIGN:.2f} A and sits {_sq[2][0]-T_DESIGN_BOARD:.1f} / {_sq[2][1]-T_DESIGN_BOARD:.1f} C above the board. "
  "The 30 V converter's two FETs, inductor and controller (four rows of the previous issue) are gone with it.")
P(f"- **Without blocks** (board copper only, design-to environment): charger Q1 {J_NB[0][4][0]:.0f} / {J_NB[0][4][1]:.0f} C, Q3 {J_NB[3][4][0]:.0f} / {J_NB[3][4][1]:.0f} C, "
  f"charger inductor {J_NB[5][4][0]:.0f} / {J_NB[5][4][1]:.0f} C. And then their {padded(CS['i'][0]):.1f} W would also have to leave "
  "through the inside air, which section 3 shows it cannot.")
def short(nm):
    return "Charger Q1 at the 50 V bound" if ", bound" in nm else nm.split(" (")[0].split(",")[0]


bad5 = [f"{short(v[0])} ({v[5][0]:.0f} / {v[5][1]:.0f} C against {v[3]:.0f}, {v[4][1]})" for v in VERD if v[4][1] != "PASS"]
badd = [f"{short(v[0])} ({v[2][0]:.0f} / {v[2][1]:.0f} C against {v[3]:.0f}, {v[4][0]})" for v in VERD if v[4][0] != "PASS"]
tight = sorted(VERD, key=lambda v: v[3] - v[2][1])[:3]
P("- **In the design-to environment:** " + ("every part passes" if not badd else "these do not pass: " + "; ".join(badd)) + ". The tightest are "
  + ", ".join(f"{short(v[0])} ({v[3]-v[2][1]:.0f} C of margin in the worst column)" for v in tight) + ". That environment only exists if firmware sheds load to hold it.")
P(f"- **At 45 C outside with the board at full load and the Pi at 5 W** the model puts the mean board at "
  f"{e5[1][0]:.0f} C at midday and {e5n[1][0]:.0f} C at night (typ). Parts that do not pass there: " + ("; ".join(bad5) if bad5 else "none") + ".")
P("- The order of failure is unchanged: the box, then the board-cooled parts through a hot board, and last the power FETs. With the small blocks of rule A the power FETs are closer to the board's fate than before, "
  "because more of their heat goes into the board. A metal path from the board's ground copper to the lid would help everything at once (for example metal screw posts up to the lid: a question for the enclosure side, not calculated here).")
P("- In the literal worst cases (Pi at 25 W) nearly everything fails. That is the box result of section 3 showing up in the table, not a set of part problems.\n")

P("### 4.3 FET junctions under both lid-block rules\n")
P("Design-to environment (lid at the blocks 70 C, board 85 C). Tj typ / worst in C and the verdict against Tj max - 20 C. Rule names as in section 4.1.\n")
P("| FET | Issue before 30 Nov (300 mm2 block, 2.0 mm, old model) | **Rule A: FETs only (78 / 70 mm2, 2.0 mm)** | **Rule B: with ceramics (296 mm2, 3.5 mm), pad fills the gap** | B-dry: 1.5 mm pad as named, not touching the FETs | B-step: block stepped to 2.0 mm over the FETs |")
P("|---|---|---|---|---|---|")
for i in FET_ROWS:
    lim = J_DES[i][5] - 20
    P(f"| {J_DES[i][0]} | {OLD_FET[i][0][0]} / {OLD_FET[i][0][1]} PASS | **{cell(J4['A'][i][4], lim)}** | **{cell(J4['B'][i][4], lim)}** | {cell(J4['B_dry'][i][4], lim)} | {cell(J4['B_step'][i][4], lim)} |")
P("| Junction to block alone, charger buck pair (K/W) | 9.5 / 12.8 | " + " | ".join(f"{J4[ru][0][3][0]:.1f} / {J4[ru][0][3][1]:.1f}" for ru in ("A", "B", "B_dry", "B_step")) + " |")
P("")
P("The box model's own temperatures at 45 C outside, board at full load, Pi at 5 W (midday case):\n")
P("| FET | Issue before 30 Nov | **Rule A** | **Rule B** |\n|---|---|---|---|")
for i in FET_ROWS:
    lim = J_DES[i][5] - 20
    P(f"| {J_DES[i][0]} | {OLD_FET[i][1][0]} / {OLD_FET[i][1][1]} | **{cell(J5['A'][i][4], lim)}** | **{cell(J5['B'][i][4], lim)}** |")
P("")
P(f"- **Neither rule gives back the numbers of the issue before 30 Nov.** The old 300 mm2 figure assumed a block 2.0 mm above the board with free copper all round each FET. Rule A keeps the 2.0 mm but has no copper under the block; "
  "rule B has the copper but under 3.5 mm of pad and with a thick pad (or none) over the packages.")
_qa, _qb, _qs = J4["A"][0][4], J4["B"][0][4], J4["B_step"][0][4]
P(f"- Charger Q1, typ column: rule A {_qa[0]:.0f} C, rule B {_qb[0]:.0f} C. Worst column: rule A {_qa[1]:.0f} C, rule B {_qb[1]:.0f} C. "
  f"Rule A lives on the package-top path, so it swings with the junction-to-top figure (10 to 30 K/W ASSUMED): {_qa[1]-_qa[0]:.0f} C between its columns against {_qb[1]-_qb[0]:.0f} C for rule B, "
  f"which also has the path through the copper. B-step (big block, stepped down over the FETs) has both paths at their best: {_qs[0]:.0f} / {_qs[1]:.0f} C.")
P("- B-dry is what `PACKING.md` describes today (1.5 mm pad under a flat block 3.5 mm up). It leaves the FET tops in air. If rule B is chosen the pad over the FETs has to be about 2.5 mm, or the block has to step.")
P(f"- Charger inductor, design-to: with the ASSUMED 1.0 mm pad {J_DES[5][4][0]:.0f} / {J_DES[5][4][1]:.0f} C; "
  f"with the pedestal at 9.0 mm clear ({(PED_CLEAR-IND_H[1])*1e3:.1f} to {(PED_CLEAR-IND_H[0])*1e3:.1f} mm pad) {J_PED9[5][4][0]:.0f} / {J_PED9[5][4][1]:.0f} C. Limit 130 C: both pass; the pad thickness is worth "
  f"{J_PED9[5][4][1]-J_DES[5][4][1]:.0f} C on its worst column.\n")

# ================================================================ 5. blocks and pads
P("## 5. Which parts need a block or a pad, in priority order\n")
a0, a1 = CH["a"][0][1], CH["a"][1][1]
P("Positions are the working numbers of `PACKING.md` section 4.1 (arrangement R4_min, 174 x 97; not a placement, Gate 1 not signed).\n")
P("| Priority | Parts | Heat typ / worst (W) | Rule A block (2.0 mm above the board) | Rule B block (3.5 mm above the board) | What it needs |\n|---|---|---|---|---|---|")
P(f"| 1 | Charger Q1 + Q2 (buck leg, Q101 + Q102) | {a0['Q1']+a0['Q2']:.1f} / {a1['Q1']+a1['Q2']:.1f} | 12.8 x 6.1 = 78 mm2, Xb 17.11 to 29.86, Yb 68.74 to 74.84 | 20.0 x 14.9 = 297 mm2, Xb 11.11 to 31.11, Yb 64.24 to 79.09 | the hottest pair: the first to get the larger or stepped block |")
P(f"| 2 | Charger Q3 + Q4 (boost leg, Q103 + Q104) | {a0['Q3']:.1f} / {a1['Q3']:.1f} | 11.4 x 6.1 = 70 mm2, Xb 47.73 to 59.18, Yb 68.74 to 74.84 | 20.0 x 14.9 = 296 mm2, Xb 45.23 to 65.18, Yb 64.24 to 79.09 | Q4 is idle in buck mode but takes Q2's role whenever the string is below the battery |")
P(f"| 3 | Charger inductor L101 | {a0['L']:.1f} / {a1['L']:.1f} | pedestal 15 x 13.8 mm, Xb 30.7 to 45.7, Yb 65.9 to 79.7 | same | pad on its top face. **1.0 mm pad ASSUMED here; the pedestal is listed at 9.0 mm clear, which gives 2.5 to 3.1 mm.** One of the two has to change |")
P(f"| 4 | BQ25756 | {a0['IC']:.2f} / {a1['IC']:.2f} | none | none | 16 vias in the thermal pad (`bq25756.md` p.81), ground copper on both outer layers |")
P(f"| 5 | TPS56837 + Pi inductor | {PI_BUCK_5A[0]:.2f} / {PI_BUCK_5A[1]:.2f} | none | none | board copper only. Via array at PGND and wide pours at VIN / SW, as `pi_rail.md` section 11 already demands. About 15 x 15 mm of unbroken copper on both outer layers |")
P("| 6 | Switch FET pairs (the Starlink switch among them), shunts, eFuses | under 1 each | none | none | the bus pours they already sit in |")
P("")
P("The block over Q1203 + Q1204 (69 / 295 mm2) and the pedestal over L1201 in `PACKING.md` belong to the removed 30 V converter: the lid needs neither (D-022).\n")
P("**Which rule?** By these numbers:")
P(f"1. Rule A as drawn: charger Q1 {cell(J4['A'][0][4], 130)} in the design-to set. Small, simple, 2.0 mm pad gap. Its result hangs on the FETs' junction-to-top resistance, which no datasheet file gives.")
P(f"2. Rule B with the gap over the FETs filled: charger Q1 {cell(J4['B'][0][4], 130)}. Needs about 2.5 mm of pad over the FETs and 1.5 mm over the ceramics (two pad thicknesses under one flat block), and pads pressing on 2 mm ceramics.")
P(f"3. Rule B with a step down to 2.0 mm over the FETs: charger Q1 {cell(J4['B_step'][0][4], 130)}. Best on paper; the lid metal then has three levels (pedestal, block, step).")
P("4. The second-rule blocks reach into the 0.5 mm margin of the pedestal rectangles (`PACKING.md` section 4.1): block and pedestal are then one piece of lid metal with two levels.")
P("5. Every block and pedestal is at lid potential. The pads must insulate switch nodes at up to 58 V from it, with the pad's rated breakdown checked when a pad is chosen (no pad datasheet in the repo). "
  "Under rule B the pads also touch ceramic capacitor bodies: pressure on them is a cracking risk that is not assessed here.\n")

# ================================================================ 6. layer count
J2 = junctions(*E_DESIGN, cu=2 * CU_1OZ)
J6 = junctions(*E_DESIGN, n_inner=4, inner=CU_1OZ)
P("## 6. Is 4 layers with the `layer_count.md` stack-up thermally adequate?\n")
P("| Part, design-to environment | 4 layers, 1 oz outer, 0.5 oz inner (the stack in `layer_count.md`) | 4 layers, 2 oz outer | 6 layers, 1 oz on all (ASSUMED stack) |\n|---|---|---|---|")
for i in (0, 3, 7, 9, 10):
    P(f"| {J_DES[i][0]} | {J_DES[i][4][0]:.0f} / {J_DES[i][4][1]:.0f} C | {J2[i][4][0]:.0f} / {J2[i][4][1]:.0f} C | {J6[i][4][0]:.0f} / {J6[i][4][1]:.0f} C |")
P("")
P(f"- **4 layers is thermally adequate, and 6 layers would not fix anything that is wrong.** With the small blocks a good part of the FETs' heat goes into the board, so the copper that "
  f"matters is the outer layers around the FETs and around the board-cooled parts. 2 oz outer copper is worth about "
  f"{J_DES[0][4][0]-J2[0][4][0]:.0f} to {J_DES[0][4][1]-J2[0][4][1]:.0f} C on charger Q1 (1 to 4 C in the issue before 30 Nov, when the blocks took most of the heat) and {J_DES[10][4][1]-J2[10][4][1]:.0f} C on a switch FET at 15 A; "
  f"6 layers changes charger Q1 by {J_DES[0][4][0]-J6[0][4][0]:.0f} / {J_DES[0][4][1]-J6[0][4][1]:.0f} C (the worst column counts outer layers only) and the board-cooled parts by a few degrees.")
P("- **Recommendation: 4 layers with 2 oz outer copper.** It is the cheap half of the gain, it also halves the bus-copper loss "
  "(`trace_widths.md`), and it is what the SPEC already asks for (1.4). The open item is unchanged from `layer_count.md`: JLCPCB's 2 oz track and "
  "gap rules against the 0.4 mm pitch QFN-80 are not on disk. If 2 oz cannot be had with that package, 1 oz still passes in the design-to set by these numbers, with Q1 closer to its limit.")
P("- The stack's 0.0152 mm inner layers are close to useless for heat (and for current, as `trace_widths.md` says). Do not count on them.")
P("- What the numbers do argue for is not more layers but: a lid block that reaches both the FET tops and the copper beside them (section 4.3), a thin pad on the inductors, "
  "and a limit on what the Pi and Starlink may dissipate when the box is hot.\n")

# ================================================================ 7. firmware
P("## 7. What the board should do when hot (PROPOSAL for firmware)\n")
P("### Sensors that exist\n")
P("| Sensor | Where (floorplan regions) | What it really reads | Use |\n|---|---|---|---|")
P("| SHT40 | (172.0, 88.4), at the vent end, 25.2 mm from the nearest hot part (`PACKING.md` section 4.1) | Inside air at the coolest corner of the board. -40 to 125 C, 0.2 C typ (`sht40.md`) | the box-air number for every threshold below |")
P("| INA228 die temperature | hub, over the battery header (working positions of `PACKING.md`, not a placement) | Board temperature beside the bank shunt. +/-2 C max, range to 125 C (`ina228.md` p.5, p.6) | board temperature only. "
  "It is not a stand-in for the A pack, which is not beside the board |")
P("| RP2350 internal sensor (ADC channel 8 on the QFN-80, `rp2350b.md`) | under the board, Xb 96.2 to 132.5, Yb 0.8 to 26.0 | Its own die. Accuracy NOT FOUND in the repo file | cross-check only; alarm if it disagrees with the SHT40 by more than 10 C |")
P("| BQ25756 TS | 10 k NTC taped to pack A, 2-wire lead to J101 (D-018) | **The battery, not the board.** Stops charge at 0 C / 45 C in hardware (`charger_bq25756.md` section 5). The PR-CU-R567 has no NTC lead of its own and "
  "publishes no charge temperature range on its vendor page (D-018 item 8); 45 C is the limit given for this revision, with no pack datasheet file behind it. NTC part and beta are the enclosure side's choice: NOT FOUND | charge cut-off only |")
P("| Wing pack NTCs (two) | 10 k NTC taped to each wing pack, through two dock pins, to J402 / J432 and the ADS1115 U465 (`wing_ntc.md`) | Each wing pack's surface. A few degrees (`wing_ntc.md` section 6) | firmware opens that pack's port outside 0 to 45 C while charging |")
P("| BQ25756 die | | No die temperature channel in its ADC (`bq25756.md` section 5, \"No die temperature channel is listed\"). It only shuts down at 150 C | none |")
P("| Pi 5 SoC | on the Pi | The Pi's own temperature, readable by the Pi and reportable over the I2C link | the Pi sheds its own load |")
P("")
P("**No sensor sits in the hot zone.** Nothing reads the charger FETs or the lid. All eight ADC inputs are used (`port_switch.md` concern 5), "
  "so an NTC cannot simply be added. PROPOSAL for Gate 1: one I2C temperature sensor on the board between charger Q1 and the inductor "
  "(part to be chosen with a datasheet file and an address check against `i2c_map.md`; nothing is added silently).\n")
P("### Thresholds\n")
P(f"From the numbers (blocks as drawn, board 15 C warmer than the lid as in the design-to set): Q1 runs {dq1[1]:.0f} C above the lid at its block at 8 A and {dq1_3[1]:.0f} C at 3 A (worst columns): {T_DESIGN_AIR+dq1[1]:.0f} C and {T_DESIGN_AIR+dq1_3[1]:.0f} C at a 70 C lid, against 130 C. "
  f"So 3 A has about {130-T_DESIGN_AIR-dq1_3[1]:.0f} C of room there and 8 A about {130-T_DESIGN_AIR-dq1[1]:.0f} C. The charger makes "
  f"{CH['a'][0][1]['total']:.1f} W at 8 A and {CH['b'][0][1]['total']:.1f} W at 3 A; the Starlink switch {sl_switch(V_SL_DAY, P_SL_MAX, 0)['total']:.2f} W with the dish at 60 W and nothing when off.\n")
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


def level(t_air):
    """Shedding level of the table above for an SHT40 reading (the air trigger only)."""
    return sum(t_air >= x for x in (55.0, 62.0, 68.0, 75.0))


LVL_TXT = {0: "no shedding", 1: "level 1 (charge limited to 3 A)", 2: "level 2 (Starlink duty-cycled, Pi asked to drop load)", 3: "level 3 (Starlink off, Pi off)", 4: "level 4 (charger off)"}
P(f"- **What these thresholds mean with this model's numbers** (nominal coefficients; the worst set is in brackets): the typical day (Pi 5 W, Starlink 30 W, charge 3 A) gives "
  + "; ".join(f"{r_['air']:.0f} C inside at {ta_:.0f} C outside: {LVL_TXT[level(r_['air'])]} ({solve('iii', 1, 'worst', ta=ta_)['air']:.0f} C: {LVL_TXT[level(solve('iii', 1, 'worst', ta=ta_)['air'])].split(' (')[0]})"
              for ta_, r_ in ((45.0, n3), (35.0, n35), (25.0, n25)))
  + ". The 30 Nov issue, with the 30 V converter, had 66, 57 and 47 C (level 2, level 1, none). The SHT40 sits in the coolest corner and will read lower than this mean air figure: the thresholds have to be re-set from the bring-up measurements.\n")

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
        ("Starlink switch Q1201 and Q1202 drain copper, and R1201", "0.15 to 0.19 W at 5 A on paper (`starlink_direct.md` 3.1); the ideal diode's regulation voltage decides Q1201's share"),
        ("TPS56837 package top (PsiJT 1.4 C/W) and its inductor", "only big part with no block"),
        ("Each block and the pedestal, on the metal; the Pi post at both ends", "pad drop = FET tab - block; how much of the Pi's heat the post takes"),
        ("Lid outside: over the charger blocks, over the Pi post, at the centre, at the far corner", "how even the 2.0 mm sheet is; the real W/K of the lid"),
        ("Inside air: 10 mm above the charger, beside the Pi, at the SHT40", "offset between the SHT40 and the real air; the 45 C question"),
        ("Board at the INA228, at the RP2350, at a switch-FET pair, at the bank shunt", "mean board temperature; the INA228 offset for the thresholds"),
        ("A pack surface (where it sits under or near the box), at both ends, beside the taped NTC", "the 45 C charge limit; the offset between the NTC and the pack"),
        ("Pi 5 SoC (its own sensor) and NVMe", "what the Pi really dissipates and where it throttles"),
        ("Outside air, shaded, 100 mm from the lid", "reference")), 1):
    P(f"| {i} | {pt} | {why} |")
P("")
P("Runs: (1) charger alone at 3 A and 8 A from a bench supply at 36 V, input and output power measured (gives the real loss to set against section 1); "
  "(2) Starlink switch alone at 2.5 A and 5 A from 12.0 V and 14.6 V into a dummy load (drop across the switch against `starlink_direct.md` 3.1); (3) Pi rail at 1 A and 5 A; (4) the system cases of section 2 with the real Pi and a dummy load for the dish; "
  "(5) case (iii) with the lid facing down and facing up, to bracket the tilt; (6) the level 1 to 4 firmware actions, checked by heating the box. "
  "Also measure the charger's SW1 edges with a scope: the switching-loss rows rest on calculated edge times.\n")

# ================================================================ CONCERNS
q1v, q3v = VERD[0], VERD[3]
p12 = {n: (12.0 ** 2 * rf, 12.0 ** 2 * (rf + rr)) for n, rf, rr, _i, key in BUS if key == "port"}
p12_fwd, p12_all = sum(v[0] for v in p12.values()), sum(v[1] for v in p12.values())
P("## CONCERNS\n")
conc = [
    f"**The SPEC's 45 C inside the box is wrong by about {n3['air']-T_AMB:.0f} C on a typical day and has no meaning at full load.** Typical day "
    f"({CS['iii'][0]['bt']+CS['iii'][0]['ot']:.0f} W): inside air about {n3['air']:.0f} C nominal ({bst['air']:.0f} best, {RES['iii'][1]['air']:.0f} worst), mean board about {n3['board']:.0f} C, at 45 C outside; {RES['iii'][2]['air']:.0f} C inside at 35 C outside. "
    "Every calc that started from 45 C or from a \"60 C board\" (`pi_rail.md`, `always_on.md`) used too low a start.",
    f"**The Pi at 25 W cannot be cooled in this box, post or no post.** Cases (i) and (ii) put {CS['i'][0]['bt']+CS['i'][0]['ot']:.0f} W and {CS['ii'][0]['bt']+CS['ii'][0]['ot']:.0f} W into a box that sheds about "
    f"{SHED[70.0][T_AMB][0]:.0f} W at 70 C inside and 45 C outside ({SHED[70.0][T_AMB2][0]:.0f} W at 35 C outside). The model's {RES['i'][0]['air']:.0f} C and {RES['ii'][0]['air']:.0f} C are not reachable: the Pi (0 to 70 C, `rpi5.md`) stops first. "
    "The Pi's sustained power has to be capped by the system design; the board cannot fix it. 25 W and 5 W are both ASSUMED bounds: the Pi's real dissipation is not in the repo. "
    f"The share of it that takes the post ({ENV['worst']['f_post']} to {ENV['best']['f_post']} ASSUMED) is not known either: the post's pads and length are not in any repo file.",
    f"**Battery A (PR-CU-R567, 84 Wh, D-018) may be charged only below {BAT_T_CHG[1]:.0f} C** (lower limit {BAT_T_CHG[0]:.0f} C, SPEC 1.5). The 45 C is the figure given for this revision; D-018 item 8 records that the vendor page states no range, and there is no pack file in `state/datasheets/` to cite. "
    f"The pack sits under or near the box. This model has no pack node: it cannot say how warm the pack runs. What it can say: on the typical day the inside air is above 45 C whenever the outside is above about {45-(solve('iii',0,'nominal',ta=25.0)['air']-25.0):.0f} C, "
    f"and the lid's mean is {n3['lid']-T_AMB:.0f} C above the outside air. If the pack sees the inside air, the hardware cut-off (NTC taped to the pack, BQ25756 TS) will refuse charge on warm afternoons at Salonga's own 25 to 35 C. "
    f"If it sits outside the box in shade it follows the outside air and charges up to 45 C outside. Which of the two it is needs the enclosure side's layout and a measurement (section 8, point 12). The leads add up to {I_A_MAX**2*R_LEADS_A[1]:.2f} W at {I_A_MAX:.0f} A wherever they run.",
    f"**The lid is the only real cooler, and three things about it are still not stated.** At 13 W through the lid: {r_p['lid']-T_AMB:.0f} C rise upright, {r_d['lid']-T_AMB:.0f} C facing down. Finish is now given (black anodised: emissivity ASSUMED 0.80 to 0.90, no measured figure). "
    "Not in any repo file: the lid's tilt on the dish, what it faces (radiation is more than half of its cooling and needs a view of cool surroundings), and whether its inner face is anodised too.",
    f"**Charger Q1 carries the most heat: {q1v[2][0]:.0f} / {q1v[2][1]:.0f} C against {q1v[3]:.0f} C in the design-to environment ({q1v[4][0]}) with the blocks as drawn, {q1v[5][0]:.0f} / {q1v[5][1]:.0f} C at full load on a 45 C day with the Pi at 5 W ({q1v[4][1]})**, with {CH['a'][0][1]['Q1']:.1f} / {CH['a'][1][1]['Q1']:.1f} W in it at 36 V and 8 A. "
    f"About {100*CH['a'][0][0]['Q1 switching (V x I overlap)']/CH['a'][0][1]['Q1']:.0f} % of that is switching loss from a calculated {CH['a'][0][1]['ton']*1e9:.0f} ns turn-on (5 V drive, 3.2 V plateau). "
    "It is a model with typical-only gate charges; it needs the bench efficiency run before anyone trusts either column.",
    f"**The lid-block rule is not decided and neither rule matches the 300 mm2 the previous issue assumed.** Junction to block alone for the charger buck pair: 9.5 / 12.8 K/W before; {J4['A'][0][3][0]:.1f} / {J4['A'][0][3][1]:.1f} K/W with the 78 mm2 block (rule A), "
    f"{J4['B'][0][3][0]:.1f} / {J4['B'][0][3][1]:.1f} K/W with the 296 mm2 block and the gap over the FETs filled (rule B), {J4['B_dry'][0][3][0]:.1f} / {J4['B_dry'][0][3][1]:.1f} K/W with the 1.5 mm pad `PACKING.md` names (it does not touch the FETs), "
    f"{J4['B_step'][0][3][0]:.1f} / {J4['B_step'][0][3][1]:.1f} K/W with a stepped block. Junction-to-top of the BSC070N10LS5 is NOT FOUND (ASSUMED 10 to 30 K/W) and decides rule A; pad conductivity is ASSUMED 3 W/m.K, no pad is named in any repo file.",
    f"**Inductor pad: 1.0 mm is assumed here, the listed pedestal height gives 2.5 to 3.1 mm.** SRP1265A is 6.2 +/- 0.3 mm tall; `PACKING.md` lists the pedestals at 9.0 mm clear. With 1.0 mm the charger inductor is at {J_DES[5][4][0]:.0f} / {J_DES[5][4][1]:.0f} C in the design-to set, "
    f"with the thick pad {J_PED9[5][4][0]:.0f} / {J_PED9[5][4][1]:.0f} C (limit 130). Both pass; the enclosure side has to say which it builds.",
    f"**Bus copper is now in the budget and two 12 A runs are on the bottom layer only.** Between the blocks the copper adds {CS['i'][0]['board'][BUS_KEY]:.2f} / {CS['i'][1]['board'][BUS_KEY]:.2f} W at midday, {CS['ii'][0]['board'][BUS_KEY]:.2f} / {CS['ii'][1]['board'][BUS_KEY]:.2f} W at night and "
    f"{CS['iii'][0]['board'][BUS_KEY]:.2f} / {CS['iii'][1]['board'][BUS_KEY]:.2f} W on the typical day (forward and return strips; the return figure is on the high side because the real return also uses the inner-1 plane). "
    f"PORT2 (1.15 W) and BAT_BANK_P1 (1.10 W) reach their listed loss only at the 12 A port figure, which no case here reaches: the highest port current in the cases is {max(CS[k][w]['cur']['port'] for k in CS for w in (0,1)):.1f} A. "
    f"All four port-path runs at 12 A together would be {p12_fwd:.2f} W forward, {p12_all:.2f} W with returns, spread along about 100 mm of board, away from any block. The charger's own \"copper and capacitor ESR\" row (ASSUMED) may overlap the charger-output bus by up to {8**2*2e-3:.2f} / {8**2*5e-3:.2f} W.",
    f"**Charger core loss has no data.** {CH['a'][0][0]['L core (ESTIMATE)']:.2f} / {CH['a'][1][0]['L core (ESTIMATE)']:.2f} W is scaled from a generic TI fit for a different inductance, worked for the 30 V converter that has since been removed (`boost_lm5123.md` section 14). "
    f"The inductor is at {VERD[5][2][0]:.0f} / {VERD[5][2][1]:.0f} C in the design-to environment against 130 C, and at 81 % of its Irms rating (`srp1265a.md` concern 1).",
    f"**BQ25756 dissipation is {CH['a'][0][1]['IC']:.2f} / {CH['a'][1][1]['IC']:.2f} W at 36 V and up to {CH['d'][1][1]['IC']:.2f} W at 50 V** against TI's 1 W REGN limit. The spread is whether two or four FETs' gates switch in buck mode "
    "(not stated in the datasheet file), the 5 V gate charge (NOT FOUND) and the switching quiescent current (NOT FOUND). Its junction is recommended to 125 C; the 130 C limit used here is from the 150 C absolute maximum.",
    "**No temperature sensor is in the hot zone and the BQ25756 has no die-temperature reading.** The firmware thresholds lean on the humidity sensor at the vent end and the INA228 at the hub. "
    "A hot-zone sensor is proposed; all ADC inputs are taken, so it has to be I2C. Decision for Gate 1.",
    f"**The mean board temperature is an estimate with one number behind it** (board to air {ENV['nominal']['h_board']:.0f} W/m2.K on {2*A_BOARD*1e4:.0f} cm2). It puts the board {n3['board']-n3['air']:.0f} C above the inside air on a typical day and "
    f"{RES['i5'][0]['board']-RES['i5'][0]['air']:.0f} C at full board load. Under the board there is only 3.5 mm of air (D-018), so the lower face may do less than assumed. The RP2350 (125 C absolute, 85 C ambient rating) and the Maxnetic dock connector ({MAXNETIC_T:.0f} C maximum) have no margin for a board or box above 85 C.",
    "**Polymer capacitor life is not calculated.** The OS-CON parts are rated 1000 h at 125 C (SXV) and 5000 h at 105 C (SVPF) (`bulk_caps.md`). At a 70 to 85 C box for months the life figure matters and is not in any calc.",
    f"**Bus-path part resistances** (unchanged): main fuse {R_FUSE_MAIN[0]*1e3:.1f} / {R_FUSE_MAIN[1]*1e3:.1f} mohm, battery A leads {R_LEADS_A[0]*1e3:.1f} / {R_LEADS_A[1]*1e3:.1f} mohm, 10 mohm per contact (`battery_side.md` section 5); PV fuse {R_FUSE[0]*1e3:.1f} mohm cold (0451010.MRL datasheet). "
    f"Still ASSUMED: typical contact 5 mohm, the PV fuse hot ({R_FUSE[1]*1e3:.1f} mohm: NOT FOUND in the sheet), the Starlink lead ({L_SL_LEAD} m of 18 AWG, {R_AWG18*1e3:.1f} mohm/m, as `starlink_direct.md` 7.1; its length and gauge are that file's open question Q2), "
    f"and the pack's internal resistance (50 mohm ASSUMED and flagged, NOT FOUND for the PR-CU-R567), which alone is {I_A_MAX**2*R_PACK:.1f} W at {I_A_MAX:.0f} A if the figure is right. That row is counted as box heat although the pack may be outside the box: on the safe side, and it can be struck out.",
    f"**2 oz outer copper is recommended, 6 layers is not justified by heat.** 2 oz is worth {J_DES[0][4][0]-J2[0][4][0]:.0f} to {J_DES[0][4][1]-J2[0][4][1]:.0f} C on Q1 and would halve the bus-copper loss of concern 8. The 2 oz design rules against the QFN-80 are still not on disk (`layer_count.md`).",
    "**All of this is arithmetic on assumed coefficients.** The natural-convection formulas, emissivity, inside film, plastic-face figure, Pi post share and copper-spreading geometry are textbook values or guesses with a range, not measurements of this box. "
    "The enclosure figures themselves are marked rough by the enclosure session. The ranking of problems (box first, then the Pi's power, then pads and Q1) is robust; the individual temperatures are +/-15 C at best. Section 8 lists what has to be measured.",
    "**Schedule.** Nothing here blocks Gate 1 (Dec 2) by itself. The lid-block rule (concern 6), the inductor pad (7) and the bottom-only 12 A runs (8) need an answer before placement is frozen; concerns 2 and 3 can change the enclosure. Reported now, not at Gate 2.",
]
for i, cmsg in enumerate(conc, 1):
    P(f"{i}. {cmsg}")
P("")

# ================================================================ changes in this revision (inserted near the top)
# Headline numbers of the previous issue of thermal.md (30 Nov 2026, with the 30 V converter), copied from that file's tables (sections 2, 3.3 and 4.2).
# The lid figures at 35 C outside were not printed in that issue: they were read out of the same script's RES table before this change was made.
OLD_LOAD = {"iii": 2.73, "ii": 9.18, "i": 7.09}     # A, typ: row "Load current on the bus" of that issue's section 2 table
ENV["nominal, no Pi post"] = dict(ENV["nominal"], f_post=0.0)
SHED_NOPOST = sustain(70.0, T_AMB, "nominal, no Pi post")
OLD = {"iii": dict(board=(4.13, 6.87), b12=(1.43, 1.60), box=(9.2, 11.9), air=(66, 89), lid=(60, 71), air35=(57, 80), lid35=(51, 62)),
       "ii": dict(board=(7.44, 10.61), b12=(3.38, 3.83), box=(33.5, 39.7), air=(122, 211), lid=(91, 113), air35=(113, 204), lid35=(83, 106)),
       "i": dict(board=(12.57, 17.54), b12=(2.73, 3.10), box=(38.1, 43.5), air=(124, 197), lid=(97, 119), air35=(116, 190), lid35=(89, 113)),
       "i5": dict(board=(11.25, 16.23), b12=(2.73, 3.10), box=(16.4, 21.8), air=(81, 119), lid=(70, 88), air35=(72, 111), lid35=(62, 80)),
       "ii5": dict(board=(5.44, 8.58), b12=(3.38, 3.83), box=(10.9, 16.9), air=(73, 120), lid=(62, 78), air35=(63, 112), lid35=(53, 70))}
OLD_SHED = {(70, 45): 11.0, (60, 45): 6.3, (70, 35): 15.4, (60, 35): 10.7}
OLD_SHED_NOPOST = 9.0
# section 4.2 of the previous issue: (Tj typ, Tj worst, verdict) for the design-to, Pi 5 W and literal-worst columns
OLD_V = {"Charger Q1 (buck high side)": ((92, 112, "PASS"), (99, 136, "MARGINAL"), (133, 171, "FAIL")), "Charger Q1, bound": ((95, 121, "PASS"), (102, 146, "MARGINAL"), (136, 180, "FAIL")),
         "Charger Q2": ((85, 92, "PASS"), (92, 117, "PASS"), (126, 151, "MARGINAL")), "Charger Q3": ((85, 91, "PASS"), (92, 116, "PASS"), (126, 152, "MARGINAL")),
         "Charger Q4": ((79, 79, "PASS"), (86, 105, "PASS"), (120, 140, "MARGINAL")), "Charger inductor": ((78, 91, "PASS"), (84, 109, "PASS"), (113, 139, "MARGINAL")),
         "BQ25756": ((88, 95, "PASS"), (97, 128, "PASS"), (136, 169, "FAIL")), "TPS56837": ((97, 103, "PASS"), (94, 128, "PASS"), (144, 180, "FAIL")),
         "Pi-rail inductor": ((96, 100, "PASS"), (93, 124, "MARGINAL"), (144, 176, "FAIL")), "Ideal-diode FET": ((86, 87, "PASS"), (83, 111, "PASS"), (133, 163, "FAIL")),
         "Switch FETs SQJA36EP": ((89, 93, "PASS"), (86, 118, "PASS"), (136, 170, "MARGINAL")), "TPS16630": ((89, 91, "PASS"), (85, 116, "PASS"), (136, 168, "FAIL")),
         "LM5163": ((88, 88, "PASS"), (85, 112, "PASS"), (135, 164, "FAIL")), "PV reverse FET": ((88, 90, "PASS"), (96, 123, "PASS"), (135, 164, "FAIL")),
         "RP2350": ((87, 87, "PASS"), (84, 112, "MARGINAL"), (134, 164, "FAIL"))}
# rows of that section that no longer exist (parts removed by D-022): design-to, Pi 5 W, literal worst, limit
OLD_GONE = (("Boost QL (low side), 10.5 V 66 W", "90 / 103", "86 / 120", "128 / 163", 155), ("Boost QH (high side)", "82 / 85", "78 / 102", "120 / 144", 155),
            ("Boost inductor SRP1265A-6R8M", "76 / 81", "71 / 90", "104 / 124", 130), ("LM5123", "87 / 87", "84 / 112", "134 / 163", 130))
K_HEAD = ("iii", "ii", "i", "i5", "ii5")
IS_FET = ("Charger Q", "Ideal-diode FET", "Switch FETs", "Starlink switch", "PV reverse FET")
FETS_NOW = [v for v in VERD if v[0].startswith(IS_FET)]
hot = [max(FETS_NOW, key=lambda v: v[col][1]) for col in (2, 5, 6)]       # hottest FET, worst column: design-to, Pi 5 W, literal
q1, q1b = VERD[0], VERD[1]
marg = (f"**Yes, still marginal: {q1[5][0]:.0f} / {q1[5][1]:.0f} C against {q1[3]:.0f} C** (typ inside the limit, worst over it)" if q1[4][1] == "MARGINAL"
        else f"**No: {q1[5][0]:.0f} / {q1[5][1]:.0f} C against {q1[3]:.0f} C, {q1[4][1]}**")
chg_lines = ["## Changes in this revision (2026-12-02)\n",
             "Re-run for `state/DECISIONS.md` D-022 item 1: the Starlink Mini is fed from the battery bus and the 30 V converter (LM5123, Q1203, Q1204, L1201, R1212, its output capacitors) is off the board. "
             "The input switch stays (LM74910 with Q1201, Q1202, R1201) and now carries the dish current at battery voltage. Figures for it are those of `starlink_direct.md` sections 2, 3.1 and 7.1. Asked for by the whole-design review of 1 Dec (H3, M3).\n",
             "### What changed, exactly\n",
             "1. **Section 2, block B12:** the converter's loss table (16 lines from `boost_lm5123.md` sections 6 and 14, worked at 66 W) is removed. In its place: Q1201 as an ideal diode, Q1202, R1201, the output link, and the LM74910 with its small resistors, "
             f"at dish power / switch voltage. {I_SL_DESIGN:.2f} A at the design point (60 W at 12.0 V); a table over 14.6 to 10.5 V is added. 60 W is taken as 60 W (the converter was sized for 66 W and that figure was used before).",
             f"2. **Load current on the bus** no longer carries the converter's loss or the extra 6 W: midday {OLD_LOAD['i']:.2f} -> {CS['i'][0]['i_load']:.2f} A, night bound {OLD_LOAD['ii']:.2f} -> {CS['ii'][0]['i_load']:.2f} A, typical day {OLD_LOAD['iii']:.2f} -> {CS['iii'][0]['i_load']:.2f} A (typ). "
             "The bus-path block and the bus copper follow from that.",
             f"3. **Bus copper:** VLOAD_SL and SL_VIN carry the dish current (was the converter's input current). The 30 V output strip (55.7 mohm + return, drawn for 2.2 A) is replaced by the {R_SL_OUT*1e3:.1f} mohm round trip that `starlink_direct.md` 7.1 ASSUMES for a strip redrawn for 6 A.",
             f"4. **Starlink lead in the box:** {L_SL_LEAD} m of 18 AWG at the dish current (was 85 mm of 20 AWG at 2.2 A). Length and gauge ASSUMED, as in `starlink_direct.md` 7.1.",
             "5. **Lid model:** the third lid block (over Q1203 + Q1204) and the second inductor pedestal are removed from the contact area and from the heat that reaches the lid by metal. Two blocks and one pedestal are left, all the charger's, plus the Pi post.",
             "6. **Junction table (4.2):** the rows Boost QL, Boost QH, Boost inductor and LM5123 are removed. One row is added for the Starlink switch FET Q1201 at the dish current. The shunt table loses the boost's 5 mohm sense resistor; the Starlink sense resistor is taken at 5.00 A (was 7.7 A).",
             "7. **Sections 4.3, 5, 6, 7 and 8:** boost FET rows, the boost block and pedestal in the priority list, the boost thermocouple points and the boost-alone bench run are removed; a Starlink-switch point and run replace them.",
             "8. **Kept on purpose:** the charger's core-loss estimate is still scaled from the 0.18 W worked for the removed converter's 6.8 uH inductor (`boost_lm5123.md` section 14). It is the only core-loss figure on file; the row stays marked ESTIMATE. "
             "The names \"boost leg\" and \"boost-leg\" in this file are the BQ25756's own second half-bridge (Q103, Q104), which stays.",
             "9. **Case (ii), night, 60 W from 10.5 V,** is kept as a bound for comparison. The dish is switched off below 12.0 V on load (SPEC 1.5), so it is no longer an operating point (section 2).",
             "10. Every other input, coefficient and ASSUMED flag is as it was. Where sections 1 to 8 say \"the previous issue\" without a date they still mean the comparison the 30 Nov re-run made with the issue before it (old enclosure model); those sentences were left alone.",
             "",
             "### Not changed, and still out of date against D-021 and D-022 (reported, not fixed here)\n",
             "- **Battery side:** the bus path still has ONE battery A pack (the PR-CU-R567 bar: 7 A limit, 2 x 305 mm leads, one fuse, one input stage) and two wing packs. D-021 / D-022 item 5 put two LF-H packs in A. The second input stage and the pack-isolation circuit (D-024) are not decided, so they are not modelled. "
             f"At stake: the bus-path block ({CS['i'][0]['board']['B3 / B4 / B5 / B6 bus path']:.2f} / {CS['i'][1]['board']['B3 / B4 / B5 / B6 bus path']:.2f} W at midday) and the battery A lead and pack rows.",
             "- **Board and bus copper:** 174 x 97 mm and the R4_min arrangement of `PACKING.md`. D-022 makes the board a one-sided U and that arrangement is void; the bus-copper table and the board area are still its figures. Lid block and pedestal positions likewise.",
             "- **Outside-air design point, pack charge limit, Pi power:** unchanged inputs (45 C and 35 C outside; 45 C pack charge limit carried without a pack datasheet; Pi 5 W / 25 W ASSUMED bounds).",
             "",
             "### Headline numbers: 30 Nov issue (with the 30 V converter) -> this issue\n",
             "typ / worst losses. Inside air and lid: typ losses with the nominal coefficients / worst losses with the worst coefficients, shade. Lid = the lid's mean temperature.\n",
             "| Case | B12 on the board (W) | Board total (W) | **Heat in the box (W)** | **Inside air at 45 C outside (C)** | Lid at 45 C outside (C) | **Inside air at 35 C outside (C)** | Lid at 35 C outside (C) |",
             "|---|---|---|---|---|---|---|---|"]
for k in K_HEAD:
    o, r4 = OLD[k], RES[k]
    chg_lines.append(f"| {CASES[k][0]} | {o['b12'][0]:.2f} / {o['b12'][1]:.2f} -> **{CS[k][0]['board'][B12_KEY]:.2f} / {CS[k][1]['board'][B12_KEY]:.2f}** | "
                     f"{o['board'][0]:.2f} / {o['board'][1]:.2f} -> **{CS[k][0]['bt']:.2f} / {CS[k][1]['bt']:.2f}** | "
                     f"{o['box'][0]:.1f} / {o['box'][1]:.1f} -> **{CS[k][0]['bt']+CS[k][0]['ot']:.1f} / {CS[k][1]['bt']+CS[k][1]['ot']:.1f}** | "
                     f"{o['air'][0]} / {o['air'][1]} -> **{r4[0]['air']:.0f} / {r4[1]['air']:.0f}** | {o['lid'][0]} / {o['lid'][1]} -> **{r4[0]['lid']:.0f} / {r4[1]['lid']:.0f}** | "
                     f"{o['air35'][0]} / {o['air35'][1]} -> **{r4[2]['air']:.0f} / {r4[3]['air']:.0f}** | {o['lid35'][0]} / {o['lid35'][1]} -> **{r4[2]['lid']:.0f} / {r4[3]['lid']:.0f}** |")
chg_lines += ["",
              f"- Heat the box sheds at 70 C inside (typical-day split, nominal): {OLD_SHED[(70,45)]} -> **{SHED[70.0][T_AMB][0]:.1f} W** at 45 C outside ({OLD_SHED_NOPOST} -> {SHED_NOPOST:.1f} W if no heat took the Pi post), {OLD_SHED[(70,35)]} -> **{SHED[70.0][T_AMB2][0]:.1f} W** at 35 C outside. "
              f"At 60 C inside: {OLD_SHED[(60,45)]} -> **{SHED[60.0][T_AMB][0]:.1f} W** and {OLD_SHED[(60,35)]} -> **{SHED[60.0][T_AMB2][0]:.1f} W**. "
              "The box and its coefficients are the same. The figure is a little lower because it is worked on the typical-day split of heat, and in that split the converter's lid block and pedestal took some heat into the lid by metal; that path left with the converter.",
              "- **Why some worst-column air figures rise although the heat fell** (night 211 -> 224 C, midday 197 -> 201 C, both far outside anything real): in the model a lid block is also a metal path from a hot board to the lid. "
              "In the 30 Nov issue the converter's block and pedestal carried more into the lid than the converter lost (night, worst: 7.8 W through them against 3.1 W of loss in the parts under them; nominal 4.7 against 2.6 W). "
              "With the block gone that board heat has to cross the inside air. The nominal columns still fall in every case. It is the argument of section 4.2 again: a metal path from the board's copper to the lid is worth having whether or not a hot part sits under it.",
              f"- `starlink_direct.md` 7.1 estimated the box totals after the change at 7.8 / 10.3 W (typical day), 29.9 / 35.5 W (night) and 35.1 / 40.0 W (midday) by subtracting from the old table. "
              f"This re-run gives {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.1f} / {CS['iii'][1]['bt']+CS['iii'][1]['ot']:.1f}, {CS['ii'][0]['bt']+CS['ii'][0]['ot']:.1f} / {CS['ii'][1]['bt']+CS['ii'][1]['ot']:.1f} and {CS['i'][0]['bt']+CS['i'][0]['ot']:.1f} / {CS['i'][1]['bt']+CS['i'][1]['ot']:.1f} W. "
              "Differences come from what the patch could not follow: the bus path and its copper at the lower load current, the lead with its contacts, and the 60 W in place of 66 W.",
              f"- With both spare outputs at {I_SPARE} A as well, add {2*I_SPARE**2*RON_1663[0]:.2f} / {2*I_SPARE**2*RON_1663[1]:.2f} W to any board total.\n",
              "### FET junctions: 30 Nov issue -> this issue (Tj typ / worst in C, rule A blocks as drawn)\n",
              "| FET | Limit (C) | Design-to (lid 70 C, board 85 C) | 45 C outside, board at full load, Pi 5 W | Literal worst (Pi 25 W) |",
              "|---|---|---|---|---|"]
for v in (q1, q1b):
    o = next(ov for key, ov in OLD_V.items() if v[0].startswith(key))
    chg_lines.append(f"| {v[0]} | {v[3]:.0f} | " + " | ".join(f"{ot[0]} / {ot[1]} {ot[2]} -> **{now[0]:.0f} / {now[1]:.0f} {nv}**" for ot, now, nv in zip(o, (v[2], v[5], v[6]), v[4])) + " |")
for nm, d_, p5_, l_, lim_ in OLD_GONE[:2]:
    chg_lines.append(f"| {nm} | {lim_} | {d_} -> removed | {p5_} -> removed | {l_} -> removed |")
chg_lines += ["",
              f"- **Worst FET junction now** (highest worst-column figure among the FET rows of 4.2): design-to {short(hot[0][0])} {hot[0][2][1]:.0f} C against {hot[0][3]:.0f}; "
              f"Pi 5 W {short(hot[1][0])} {hot[1][5][1]:.0f} C against {hot[1][3]:.0f}; literal worst {short(hot[2][0])} {hot[2][6][1]:.0f} C against {hot[2][3]:.0f}. "
              "In the 30 Nov issue the same three were the charger Q1 bound at 121, 146 and 180 C. The 50 V row is a bound the PV string cannot reach (section 1); the real full-power point is the 36 V row.",
              f"- **Is the charger FET still \"marginal on the worst-case column\" (D-020 item 5: 136 C against 130 C)?** {marg} for charger Q1 at 36 V and 8 A with the Pi at 5 W on a 45 C day. "
              f"It was 99 / 136 C. Taking the converter off the board cools the box and the board around Q1 by a few degrees; it does not touch Q1's own {CH['a'][0][1]['Q1']:.1f} / {CH['a'][1][1]['Q1']:.1f} W or the small lid block over it. "
              f"In the design-to environment Q1 is {q1[2][0]:.0f} / {q1[2][1]:.0f} C ({q1[4][0]}), as before: that environment is fixed by definition and none of Q1's inputs changed.\n",
              "**Section 4.2 verdicts that changed against the 30 Nov issue** (worst-column Tj shown; rule A blocks):\n"]
moved = []
for name, _p, tj, lim, v, p5, lit in VERD:
    for key, olds in OLD_V.items():
        if name.startswith(key):
            for (_t, ot, ov), now_t, nv, col in zip(olds, (tj[1], p5[1], lit[1]), v, ("design-to", "Pi 5 W", "literal worst")):
                if nv != ov:
                    moved.append(f"{key}, {col}: {ot} -> {now_t:.0f} C against {lim:.0f} ({ov} -> {nv})")
chg_lines += [f"- {m}" for m in moved] if moved else ["- none"]
chg_lines += ["- Rows removed with their parts (design-to; Pi 5 W; literal worst; limit): " + "; ".join(f"{nm} ({d_}; {p5_}; {l_}; {lim_})" for nm, d_, p5_, l_, lim_ in OLD_GONE) + ".",
              "",
              "### Inputs that are still missing or assumed (each carried with a range)\n",
              "| Input | Value used (range) | Status |",
              "|---|---|---|",
              "| Dish below 12 V: what it draws, whether it runs | constant power (25, 40, 60 W) | ASSUMED in `starlink_direct.md` section 2; its sheet stops at 12 V. Bench test B1 there |",
              f"| Dish output strip SL_OUT, forward + return | {R_SL_OUT*1e3:.1f} mohm | ASSUMED in `starlink_direct.md` 7.1; no layout. 112 mohm as drawn for 2.2 A |",
              f"| Starlink lead inside the box | {L_SL_LEAD} m of 18 AWG, 20 C / {T_LEAD_HOT:.0f} C, + 2 contacts at 5 / 10 mohm | ASSUMED (length, gauge and header are open questions Q1, Q2 of `starlink_direct.md`); contact typ ASSUMED |",
              "| LM74910 ladder and sense divider values | 100 k + 5.49 k; 27 k + 3.3 k | PROPOSED in `starlink_direct.md` (sections 3.4 and 1), not approved; worth under 10 mW either way |",
              "| Charger inductor core loss | scaled from 0.18 W for another inductance | NOT FOUND for the part (`srp1265a.md`); reference worked for the removed converter |",
              f"| Lid outline, short side | {L_CHAR*1e3:.0f} mm | ASSUMED from the 180 mm wide body; only the area is given |",
              f"| Lid emissivity, black anodised | {ENV['nominal']['eps']} ({ENV['worst']['eps']} to {ENV['best']['eps']}) | ASSUMED; needs the anodiser's figure or a measurement |",
              "| Lid tilt, what the lid faces, inner-face finish | upright nominal, facing down worst | NOT FOUND in any repo file |",
              f"| Lid alloy conductivity | {K_LID:.0f} W/m.K (130 to 220) | ASSUMED, alloy not named |",
              f"| Plastic faces: wall thickness, material | {ENV['nominal']['u_wall']} W/m2.K ({ENV['worst']['u_wall']} to {ENV['best']['u_wall']}) | ASSUMED |",
              f"| Share of the Pi's heat through the post; post length and pads | {ENV['nominal']['f_post']} ({ENV['worst']['f_post']} to {ENV['best']['f_post']}) | NOT FOUND; \"Pi processor path to the lid not designed\" in the enclosure session's first figures |",
              "| Pi dissipation | 5 W typical, 25 W maximum | ASSUMED bounds (SPEC 1.1 gives 25 W; `rpi5.md` has no dissipation figure) |",
              f"| Gap pad: material, conductivity | {K_PAD:.0f} W/m.K (1.5 to 6) | ASSUMED, no pad named |",
              f"| Gap pad on the charger inductor | {PED_PAD[0]*1e3:.1f} mm ({PED_PAD[0]*1e3:.1f} to {PED_PAD[1]*1e3:.1f}; 2.5 to 3.1 if the pedestal stays at 9.0 mm) | ASSUMED, as asked for the 30 Nov revision |",
              f"| FET junction to package top | {RJT_FET[0]:.0f} to {RJT_FET[1]:.0f} K/W | NOT FOUND in `bsc070n10ls5.md` |",
              f"| Inductor winding to top face | {R_IND_INT[0]:.0f} to {R_IND_INT[1]:.0f} K/W | NOT FOUND in `srp1265a.md` |",
              f"| Copper under a rule-B block taken by the ceramics | {CERAMIC_SHARE[0]*100:.0f} % ({CERAMIC_SHARE[0]*100:.0f} to {CERAMIC_SHARE[1]*100:.0f}) | ASSUMED |",
              f"| Block to lid joint | {R_JOINT} K/W | ASSUMED |",
              "| Inside air film, board-to-air film, convection formulas | section 3.1 | ASSUMED textbook values |",
              "| Battery A: charge temperature limit, internal resistance, where it sits against the box | 45 C; 50 mohm; no node | 45 C as given, no pack datasheet file; resistance NOT FOUND |",
              "| Bus copper | `PACKING.md` section 5 | arrangement R4_min, void since D-022 (U-shaped board), not a placement |",
              "",
              "### What the 30 Nov revision changed (kept for the record; its own before / after numbers are in that issue, in git)\n",
              f"1. **Enclosure model replaced** with the enclosure session's rough figures: lid {A_LID*1e4:.0f} cm2, {T_LID*1e3:.1f} mm aluminium, black anodised, on a {GASKET*1e3:.1f} mm silicone gasket over a printed base (was 470 cm2, 1.5 mm, finish unknown); "
              f"other free faces {A_FACES*1e4:.0f} cm2 of plastic (was 330 cm2 of side wall, counted only in the nominal set); free air about 1.0 litre; no face in direct sun (sun columns removed); inside height 15.5 mm over the board (the lid of that enclosure; since 2 Dec read from `board_envelope_v5.json` `board.room_over`: {H_INSIDE*1e3:.1f} mm).",
              f"2. **Pi post:** a 17 x 17 mm aluminium post takes the Pi processor to the lid, about {POST_DIST*1e3:.0f} mm from the charger FETs. A share of the Pi's heat ({ENV['worst']['f_post']} / {ENV['nominal']['f_post']} / {ENV['best']['f_post']}, ASSUMED) goes straight into the lid instead of into the inside air.",
              f"3. **Board 174 x 97, 4 layers:** {2*A_BOARD*1e4:.0f} cm2 of surface for the board-to-air step (the model before had 140 cm2 from the 70 x 100 board).",
              "4. **Lid blocks as drawn** under the \"FETs only\" rule, or the larger blocks over the neighbouring 2 mm ceramics with a thicker pad (`PACKING.md` section 3). The issue before assumed 300 mm2 at 2.0 mm. "
              "Both rules are worked (section 4.3). Pedestals of 15 x 13.8 mm over the inductors replaced the old 48 x 60 mm pedestal; inductor pad 1.0 mm ASSUMED.",
              "5. **Model changes that went with it (not inputs):** the split of a padded part's heat between lid and board is computed from the pad resistances instead of a fixed 0.85 / 0.75 / 0.6; "
              "the FETs under blocks get a path down into the board as well as up into the block; the lid temperature at a contact includes the squeeze out of a small contact into the sheet; "
              "the worst coefficient set is a black anodised lid facing down (emissivity 0.80), no longer a bare lid (0.10). FET height for the pad thickness is the datasheet range, not a flat 1.2 mm.",
              "6. **Bus copper between the blocks added** to the board heat (`PACKING.md` section 5, arrangement R4_min). Table in section 2.",
              f"7. **Idle case added** ({P_IDLE[0]*1e3:.0f} / {P_IDLE[1]*1e3:.0f} mW, `idle_budget.md`).",
              f"8. **Battery A:** charge allowed below {BAT_T_CHG[1]:.0f} C, pack under or near the box. No pack file is in `state/datasheets/`; the figure is carried as given (D-018 item 8). No pack node in the model.\n"]
SHORT = [f"**The short answer.** The box, not the silicon, is still the limit. Taking the 30 V converter off the board (D-022) removes {OLD['iii']['box'][0]-(CS['iii'][0]['bt']+CS['iii'][0]['ot']):.1f} W from the typical day "
         f"({OLD['iii']['box'][0]} -> {CS['iii'][0]['bt']+CS['iii'][0]['ot']:.1f} W) and {OLD['i']['box'][0]-(CS['i'][0]['bt']+CS['i'][0]['ot']):.1f} W from midday at full load ({OLD['i']['box'][0]} -> {CS['i'][0]['bt']+CS['i'][0]['ot']:.1f} W). "
         f"The Starlink switch that is left loses {sl_switch(V_SL_MIN, P_SL_MAX, 0)['total']:.2f} / {sl_switch(V_SL_MIN, P_SL_MAX, 1)['total']:.2f} W at the dish's {I_SL_DESIGN:.2f} A. "
         f"The box itself is unchanged: on the typical-day split it sheds {SHED[70.0][T_AMB][0]:.1f} W at 70 C inside on a 45 C day and {SHED[70.0][T_AMB2][0]:.1f} W on a 35 C day (nominal; {OLD_SHED[(70,45)]} and {OLD_SHED[(70,35)]} W before, when the converter's lid block also took heat by metal), {SHED_NOPOST:.1f} W if no heat takes the Pi post (an ASSUMED half of the Pi's heat does). "
         f"The typical day now gives about {n3['air']:.0f} C inside at 45 C outside ({OLD['iii']['air'][0]} before) and {RES['iii'][2]['air']:.0f} C at 35 C outside ({OLD['iii']['air35'][0]} before); the SPEC's \"45 C inside the box\" still does not survive. "
         f"The full-power cases (Pi at 25 W, {CS['ii'][0]['bt']+CS['ii'][0]['ot']:.0f} to {CS['i'][0]['bt']+CS['i'][0]['ot']:.0f} W) still cannot be cooled by this lid. "
         f"Charger Q1 is unchanged in the design-to set ({J4['A'][0][4][0]:.0f} / {J4['A'][0][4][1]:.0f} C, {verdict(J4['A'][0][4], 130)}); on a 45 C day at full board load with the Pi at 5 W it is {VERD[0][5][0]:.0f} / {VERD[0][5][1]:.0f} C against 130 ({VERD[0][4][1]}; 99 / 136 before). "
         "The bus path still models one battery A pack and the board is still the 174 x 97 arrangement: both are out of date and are listed under the changes below. Numbers in sections 2 to 4; consequences in CONCERNS.\n"]
out[CHANGES_AT:CHANGES_AT] = chg_lines
out[SHORT_AT:SHORT_AT] = SHORT
pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("\n".join(out))
