#!/usr/bin/env python3
"""B12 after D-022 item 1: the Starlink Mini runs from the battery bus, no 30 V boost.

Calculation and PROPOSAL only. Writes state/calcs/starlink_direct.md. Changes nothing else.
Every input names the repo file it comes from. ASSUMED = not on file, carried with a range.
Run: .venv/bin/python state/calcs/starlink_direct.py
"""
import math
import pathlib

OUT = pathlib.Path(__file__).with_suffix(".md")
L = []
P = L.append


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


# ------------------------------------------------------------------ inputs on file
# Dish (Starlink Mini specification sheet as recorded in ~/dome/dome_cad/v2/refs/connectors/PARTS.md section 11)
V_DISH_MIN_SHEET = 12.0      # V, "DC input 12 to 48 V"
P_MAX, P_AVG_HI, P_AVG_LO = 60.0, 40.0, 25.0   # W, "60 W max, 25 to 40 W average"
P_OLD_SIZING = 66.0          # W, boost_lm5123.md section 1 (30 V x 2.2 A, PWR-008)
I_OLD_CLASS = 7.5            # A, the old boost-input class (coordinator's comparison case; boost_lm5123.md: 6.98 A at 10.5 V, 7.97 A at 9.2 V)

# Bank
V_FULL, V_NOM, V_CUT = 14.6, 12.8, 8.0   # two_pack_a.md section 0 (D-018 record; cut-off "set at >= 8 V")
PACK_LIMIT = 7.0                          # A per pack, two_pack_a.md section 0
A_PATH = (16.2, 41.5)                     # mohm, pack terminals to BAT_BANK, two_pack_a.md section 0
R_PACK_ASSUMED = 50.0                     # mohm, ASSUMED in thermal.md line 39; NOT on file
SHARE = {"equal": 0.50, "no contact spread": 0.57, "full spread, 0 ohm packs": 0.72, "full spread, 50 mohm packs": 0.58}  # two_pack_a.md 2.1
P_PI_IN = 5.16 * 5.0 / 0.96               # W at the bus, pi_rail.md section 11 as used in thermal.md section 2

# LM74910-Q1 (state/datasheets/lm74910-q1.md section 5 and 8; page numbers are the datasheet's)
OCP = (1.08, 1.22, 1.32)      # V comparator rising, p.7; eq. 3 uses 1.2 V
OFFSET = 2.1e-3               # V sense offset, p.7
ISCP_BIAS = (9.5e-6, 10.5e-6, 12e-6)   # A, p.7
SCP_BASE = (17.86e-3, 20e-3, 22.77e-3)  # V, p.8
IMON_K = (82, 90, 97)         # p.7
TMR_I = (65e-6, 82.3e-6, 97e-6)  # A; 82.3 uA is the figure inside eq. 4 (p.20); 65 / 97 uA p.8
TMR_V = (1.1, 1.2, 1.4)       # V, p.8
UV_F = (0.533, 0.55, 0.573)   # V falling, p.7
UV_R = (0.585, 0.60, 0.63)    # V rising, p.7
HGATE_I = (39e-6, 55e-6, 75e-6)  # A, p.9
IQ_ON = (630e-6, 750e-6)      # A typ / max, p.7
VREG_Q1 = (3.6e-3, 10.5e-3, 13.4e-3)   # V forward regulation of Q1, p.8

# Parts already in B12 (state/intent/B12_starlink.yaml)
RSENSE, RSENSE_TOL = 2.0e-3, 0.013   # CSS2H-2512K-2L00F, 1 % + 0.3 % TCR (boost_lm5123.md section 12)
RSET = 49.9
RDS = (1.03e-3, 1.24e-3, 1.90e-3)    # SQJA36EP typ / max 25 C / max 125 C, sqja36ep.md (p.1, p.2) via boost_lm5123.md
RTH_FET = 68.0                        # C/W junction to ambient, sqja36ep.md via boost_lm5123.md section 12
CDVDT = 33e-9                         # C1206
R1_LADDER = 100e3                     # R1207

# Other path parts
R501 = (0.99, 1.01)                   # mohm, battery_side.md section 5
RLINK = (0.99, 1.01)                  # mohm, CSS2H-2512R-1L00F used as a link (css2h-2512r-1l00f.md p.1)
CONTACT = (0.0, 10.0)                 # mohm per contact: Molex PS-5556 p.10 (connectors.md 1.3). Micro-Fit figure NOT on file
JACK = (0.0, 20.0)                    # mohm for the barrel plug + socket pair: NOT on file, ASSUMED 0 to 20
CU_BOARD = (5.0, 15.0)                # mohm bank node to header, both poles: NOT on file (no layout). ASSUMED; the void R4_min layout had 8.3 mohm for VLOAD_SL + SL_VIN (thermal.md section 2)
RHO20, ALPHA = 1.724e-8, 0.00393      # copper, physical constants (as two_pack_a.md)
AWG = {16: 1.309e-6, 18: 0.823e-6, 20: 0.518e-6}   # m2, physical constants
LEADS = (0.07, 0.10, 0.17, 0.25, 0.30, 1.0, 3.0)   # m. 0.07 / 0.17: coordinator 30 Nov; 0.25: bom.json:93; rest: the brief

# Fuse per A pack: 0891010, I2t 102 A2s (fuses_lowprofile.md section 2)
FUSE_I2T = 102.0
# Thermal.md section 2: old B12 loss, typ / worst (W), and the SL copper rows (typ W)
OLD_B12 = {"(iii) typical day, dish 30 W": (1.43, 1.60), "(ii) night, dish 60 W from 10.5 V": (3.38, 3.83), "(i) midday, dish 60 W": (2.73, 3.10)}
OLD_CU = {"(iii) typical day, dish 30 W": (2.3, 0.02 + 0.03, 0.11), "(ii) night, dish 60 W from 10.5 V": (6.6, 0.15 + 0.21, 0.54), "(i) midday, dish 60 W": (5.1, 0.09 + 0.13, 0.54)}  # (old A, VLOAD_SL + SL_VIN W, SL_OUT W)
CASE_V = {"(iii) typical day, dish 30 W": (12.8, 30.0), "(ii) night, dish 60 W from 10.5 V": (10.5, 60.0), "(i) midday, dish 60 W": (12.8, 60.0)}
BOX_TOTAL = {"(iii) typical day, dish 30 W": (9.2, 11.9), "(ii) night, dish 60 W from 10.5 V": (33.5, 39.7), "(i) midday, dish 60 W": (38.1, 43.5)}
SHED_45 = [(45, 0.0), (50, 2.0), (55, 4.1), (60, 6.3), (65, 8.6), (70, 11.0), (75, 13.4), (80, 15.8)]  # thermal.md 3.3, nominal

E96 = [100, 102, 105, 107, 110, 113, 115, 118, 121, 124, 127, 130, 133, 137, 140, 143, 147, 150, 154, 158, 162, 165, 169, 174, 178, 182, 187, 191, 196,
       200, 205, 210, 215, 221, 226, 232, 237, 243, 249, 255, 261, 267, 274, 280, 287, 294, 301, 309, 316, 324, 332, 340, 348, 357, 365, 374, 383, 392,
       402, 412, 422, 432, 442, 453, 464, 475, 487, 499, 511, 523, 536, 549, 562, 576, 590, 604, 619, 634, 649, 665, 681, 698, 715, 732, 750, 768, 787,
       806, 825, 845, 866, 887, 909, 931, 953, 976]


def e96_all(lo, hi):
    out = []
    for dec in (1, 10, 100, 1000):
        for v in E96:
            x = v * dec
            if lo <= x <= hi:
                out.append(float(x))
    return out


def wire(awg, length, t=20.0):
    """mohm for one conductor"""
    return RHO20 * (1 + ALPHA * (t - 20)) * length / AWG[awg] * 1e3


# ------------------------------------------------------------------ LM74910 functions (same method as boost_lm5123.md section 12)
def breaker(rilim, rs=RSENSE):
    vt = 12.0 * RSET / rilim
    lo = (vt * OCP[0] / 1.2 * 0.99 / 1.01 - OFFSET) / (rs * (1 + RSENSE_TOL))
    hi = (vt * OCP[2] / 1.2 * 1.01 / 0.99 + OFFSET) / (rs * (1 - RSENSE_TOL))
    return lo, vt / rs, hi


def fast(riscp, rs=RSENSE):
    lo = (SCP_BASE[0] + ISCP_BIAS[0] * riscp * 0.99) / (rs * (1 + RSENSE_TOL))
    ty = (SCP_BASE[1] + ISCP_BIAS[1] * riscp) / rs
    hi = (SCP_BASE[2] + ISCP_BIAS[2] * riscp * 1.01) / (rs * (1 - RSENSE_TOL))
    return lo, ty, hi


def rimon_limit(riscp, rs=RSENSE):
    vs = SCP_BASE[2] + ISCP_BIAS[2] * riscp * 1.01 + OFFSET
    return 3.20 * (RSET * 0.99) / (IMON_K[2] / 100.0 * vs) / 1.01


def ladder(r2):
    f = (UV_F[0] * (1 + R1_LADDER * 0.99 / (r2 * 1.01)), UV_F[1] * (1 + R1_LADDER / r2), UV_F[2] * (1 + R1_LADDER * 1.01 / (r2 * 0.99)))
    r = (UV_R[0] * (1 + R1_LADDER * 0.99 / (r2 * 1.01)), UV_R[1] * (1 + R1_LADDER / r2), UV_R[2] * (1 + R1_LADDER * 1.01 / (r2 * 0.99)))
    return f, r


# ------------------------------------------------------------------ path model
def path(awg, length, corner, link=True, header_contacts=2):
    """mohm, BAT_BANK to the dish socket, both poles; Q1201 is handled as a voltage."""
    i = 0 if corner == "low" else 1
    r = R501[i] + 2 * (RDS[0] if i == 0 else RDS[2]) * 1e3          # Q601 + Q602 load disconnect (2 x SQJA36EP)
    r += CU_BOARD[i] + RSENSE * 1e3 * (1 - RSENSE_TOL if i == 0 else 1 + RSENSE_TOL)
    r += (RDS[0] if i == 0 else RDS[2]) * 1e3                        # Q1202
    if link:
        r += RLINK[i]
    r += header_contacts * CONTACT[i] + JACK[i]
    r += 2 * wire(awg, length, 20.0 if i == 0 else 70.0)
    return r


def vq1(i_a, corner):
    if corner == "low":
        return max(VREG_Q1[0], i_a * RDS[0])
    return max(VREG_Q1[2], i_a * RDS[2])


def dish_from_bank(vb, p, awg, length, corner):
    vd = vb
    for _ in range(60):
        if vd <= 0:
            return float("nan"), float("nan")
        i = p / vd
        vd_new = vb - vq1(i, corner) - i * path(awg, length, corner) * 1e-3
        if abs(vd_new - vd) < 1e-7:
            break
        vd = 0.5 * (vd + vd_new)
    return vd, p / vd


def bank_for_dish(vd, p, awg, length, corner):
    i = p / vd
    return vd + vq1(i, corner) + i * path(awg, length, corner) * 1e-3


V_FW07 = math.ceil(bank_for_dish(12.0, P_MAX, 18, 0.07, "high") * 10) / 10
V_FW = math.ceil(bank_for_dish(12.0, P_MAX, 18, 0.17, "high") * 10) / 10      # proposed dish-off threshold at the bank node
D5 = [(vq1(5.0, c) + 5.0 * path(18, ln, c) * 1e-3) for ln in (0.07, 0.30) for c in ("low", "high")]

# ================================================================== document
P("# B12 after D-022: Starlink Mini fed from the battery bus, no boost (calculation and proposal only)")
P("")
P("Generated by `state/calcs/starlink_direct.py`. Do not edit by hand. New file, 30 Nov 2026. **Nothing is applied:** no intent file, netlist, SPEC, "
  "requirement or placement file is changed. [calc] = arithmetic in the script. ASSUMED = not on file, carried with a range. Nothing is measured.")
P("")
P("Decision this follows: `state/DECISIONS.md` D-022 item 1 (\"dish runs from battery directly\"). The 30 V output of PWR-008 is superseded by the owner.")
P("")
P("## 0. Inputs and where they come from")
P("")
table(["Input", "Value", "Source"], [
    ["Dish DC input range", "12 to 48 V", "`~/dome/dome_cad/v2/refs/connectors/PARTS.md` section 11 (Starlink Mini specification sheet, status: datasheet). Same range in `~/dome/dome_cad/TEDX_DESIGN.md:268` and `state/SPEC.md` 1.1 (*verify*)"],
    ["Dish power", "60 W maximum, 25 to 40 W average", "PARTS.md section 11. `SPEC.md` 1.1 says \"up to ~60 W peak (*verify*)\"; `TEDX_DESIGN.md` 7.3 says 25 to 40 W"],
    ["Dish plug", "barrel, centre positive, 5.5 / 2.5 mm, body 13.3 x 34.45 mm. **No current rating for socket or cable**", "PARTS.md section 11"],
    ["Dish cable in the old parts list", "25 cm, 18 AWG, DC5521", "`~/dome/dome_cad/bom/bom.json:93-94`"],
    ["Design current of the dish", f"{P_MAX / V_DISH_MIN_SHEET:.2f} A = 60 W / 12 V [calc]", "coordinator, 30 Nov: maximum power at the sheet's minimum voltage"],
    ["Old sizing (comparison only)", f"{P_OLD_SIZING:.0f} W out of the boost; switch current 6.98 A at 10.5 V, 7.97 A at 9.2 V; \"{I_OLD_CLASS} A class\"", "`boost_lm5123.md` section 1"],
    ["Bank", f"{V_FULL} V full, {V_NOM} V nominal, pack cut-off \"set at >= {V_CUT:.0f} V\", {PACK_LIMIT:.0f} A per pack", "`two_pack_a.md` section 0 (vendor-page record; no pack datasheet file)"],
    ["Battery A path, pack terminals to the bank node", f"{A_PATH[0]} to {A_PATH[1]} mohm per pack; pack internal resistance NOT on file ({R_PACK_ASSUMED:.0f} mohm ASSUMED in `thermal.md`)", "`two_pack_a.md` section 0"],
    ["Discharge curve or state-of-charge table of the packs", "**NOT on file**", "searched `state/`, `~/dome`. Only pairing on file: SPEC 1.5 puts \"< 10 % or < 12.0 V on load\" in one row"],
    ["Firmware cut for the dish today", "off below 12.0 V on load; everything off below 11.0 V", "`state/SPEC.md` 1.5"],
    ["LM74910-Q1 figures", "thresholds, equations, gate currents", "`state/datasheets/lm74910-q1.md` sections 3, 5, 8 (datasheet pages named there)"],
    ["Switch FETs SQJA36EP", "40 V; 1.03 typ / 1.24 max mohm at 25 C, 1.90 mohm max at 125 C; 68 C/W", "`boost_lm5123.md` section 12 (sqja36ep.md p.1, p.2)"],
    ["Connector ratings", "per wire gauge and circuit count", "`state/datasheets/connectors.md` slots 1, 2, 3.3, 4, 5"],
    ["Wire resistance", "from copper resistivity 1.724e-8 ohm.m at 20 C, +0.393 %/C; hot = 70 C", "physical constant [calc], as `two_pack_a.md` section 0"],
])

# ------------------------------------------------------------------ 1. parts
P("## 1. What stays, what goes, what changes in B12 (PROPOSAL, not applied)")
P("")
P("Chain today: VLOAD -> Q1201 -> R1201 -> Q1202 -> SL_VIN -> boost -> SL_30V -> JP1201 -> SL_OUT -> J1201. "
  "Chain proposed: VLOAD -> Q1201 -> R1201 -> Q1202 -> SL_VIN -> JP1201 (two-pad link) -> SL_OUT -> J1201. Reference names are those of `state/intent/B12_starlink.yaml`.")
P("")
RILIM_NEW, RISCP_NEW = 36.5e3, 499.0
RIMON_NEW = max(v for v in e96_all(1000, 20000) if v <= rimon_limit(RISCP_NEW))
table(["Part", "Today", "Proposal", "Why"], [
    ["U1202 LM5123-Q1", "boost controller", "**GOES**", "D-022"],
    ["Q1203, Q1204 (NTMFS5C670NL)", "boost FETs", "**GO**", ""],
    ["L1201 SRP1265A-6R8M", "boost inductor", "**GOES**", ""],
    ["R1212 WSLP25125L000FEA 5 mohm", "boost current sense", "**GOES**", ""],
    ["R1213, R1214, C1215", "CSP / CSN filter", "**GO**", ""],
    ["R1215 to R1222, C1216 to C1222", "RT, VREF / TRK, COMP, SS, EN, PGOOD, VCC, bootstrap", "**GO** (R1220 SL_BOOST_EN pull-down included)", "three MCU lines freed: SL_BOOST_EN, SL_PG, and see R1226"],
    ["R1223, R1224, R1225, C1236", "gate resistors, snubber footprints", "**GO**", ""],
    ["C1223 to C1225", "0.1 uF 100 V at the boost", "**GO**", ""],
    ["C1226 to C1233 (8 x 4.7 uF 100 V 1210)", "boost output ceramics", "**GO**", ""],
    ["C1234, C1235 (100SXV15M, 12 mm tall)", "boost output polymers", "**GO**", "two of the 12 mm parts leave the board"],
    ["C1209 to C1212 (4 x 4.7 uF 100 V 1210)", "boost input ceramics", "**3 GO, 1 STAYS** on SL_OUT at J1201", "the LM74910 asks for 0.1 uF minimum on OUT (lm74910-q1.md section 8, p.31); one 4.7 uF damps the lead. No calc asks for more"],
    ["C1213 (35SVPF39M)", "boost input bulk", "**GOES** (footprint optional, not fitted)", "its job was the boost's input tank. TI shows 100 uF on OUT as \"optional hold-up\" only (p.26, p.27)"],
    ["C1214, TP1203, TP1204", "BIAS capacitor, SW and VCC test points", "**GO**", ""],
    ["U1201 LM74910-Q1", "input switch controller", "**STAYS**", "PWR-009, PWR-021, PRT-005, SNS-009"],
    ["Q1201, Q1202 (SQJA36EP)", "ideal-diode FET, disconnect FET", "**STAY**, same part", "section 3"],
    ["R1201 CSS2H-2512K-2L00F 2 mohm", "switch current sense", "**STAYS**, same value", "section 3"],
    ["R1202 RSET 49.9R", "", "**STAYS**", ""],
    ["R1204 RILIM", "24.9 k (breaker 9.4 / 12.0 / 14.7 A)", f"**CHANGES to {RILIM_NEW / 1e3:.1f} k**", "section 3: breaker for a 5 A load"],
    ["R1203 RISCP", "1 k (fast trip 13.5 / 15.2 / 17.7 A)", f"**CHANGES to {RISCP_NEW:.0f}R**", "section 3"],
    ["R1205 RIMON", "4.32 k (156 mV per amp)", f"**CHANGES to {RIMON_NEW / 1e3:.2f} k**", "section 3: more signal per amp, still under 3.20 V at the fast trip"],
    ["R1206, C1208, D1202", "IMON filter and clamp", "**STAY**", ""],
    ["C1205 CTMR 68 nF", "breaker time 0.69 / 0.99 / 1.61 ms", "**STAYS**", "section 3"],
    ["R1207, R1208, C1207 (UVLO ladder)", "100 k / 6.34 k: opens 8.77 / 9.23 / 9.82 V", "**R1208 value OPEN** until the bench test (section 3.4); R1207, C1207 stay", "the old value protected the boost, not the dish"],
    ["R1209, C1206 (gate slew)", "1 k, 33 nF", "**STAY**", "section 6.1"],
    ["C1201, C1202, C1203, C1204", "LM74910 pin capacitors", "**STAY**", ""],
    ["R1210, R1211", "FLT pull-up, SL_SW_EN pull-down", "**STAY**", ""],
    ["D1201 SS54", "SL_VIN negative clamp, sized for 36 A from the 6.8 uH inductor", "**STAYS**, moves to SL_OUT at J1201", "section 6.2: the stored energy is now the lead's only; the -0.3 V pins it could not protect are gone"],
    ["D1204 5.0SMDJ36A (36 V stand-off)", "TVS on the 30 V output", "**CHANGES to SMDJ16A** (the battery TVS part, D301)", "section 6.2"],
    ["JP1201 three-position selector", "30 V / bypass", "**CHANGES to a two-pad link** (same CSS2H-2512R-1L00F)", "REL-006 isolation link only. The bypass position is now the only path"],
    ["R1226, R1227 (bleed / sense divider)", "10 k + 1 k from SL_30V", "**CHANGE to 27 k + 3.3 k from SL_OUT**; R1226 can be 0603", "PWR-021 run-time check stays. 14.6 V reads 1.59 V, the 26.0 V clamp 2.83 V [calc]"],
    ["D1203 BAT54HT1G", "clamp on SL_VOUT_SENSE", "**STAYS**", ""],
    ["TP1202 dummy-load pad pair", "on SL_30V", "**STAYS**, on SL_VIN (switch side of the link)", "bench load with the link out"],
    ["TP1201", "test point SL_VIN", "**STAYS**", ""],
    ["J1201 Molex 43045-0400", "Micro-Fit 2x2, 20 AWG", "**CHANGES**, section 4", ""],
])
P("Count [calc from the block file]: 2 ICs become 1; 4 power FETs become 2; the inductor, 13 large ceramics and 3 polymers go. "
  "`shrink_options.md` section 4 gives the boost box as 1,648 mm2 and keeps the switch box of 381 mm2.")
P("")

# ------------------------------------------------------------------ 2. currents
P("## 2. Current at the dish over the bank's range")
P("")
P("The dish is taken as a constant-power load. That is ASSUMED: its behaviour below 12 V is not on file. "
  "Power figures: 25 and 40 W (average band) and 60 W (maximum), all from PARTS.md section 11. 66 W is the old boost sizing, for comparison. "
  "Voltage here is at the dish socket; section 5 adds the drop.")
P("")
vs = (14.6, 13.6, 12.8, 12.0, 11.0, 10.5, 10.0, 9.2, 8.0)
table(["Voltage at the dish (V)"] + [f"{p:.0f} W (A)" for p in (25, 40, 60, 66)] + ["Note"],
      [[f"{v:.1f}"] + [f"{p / v:.2f}" for p in (25, 40, 60, 66)] +
       [{14.6: "bank full", 12.8: "nominal", 12.0: "**sheet minimum: the design point, 5.00 A at 60 W**", 11.0: "firmware cuts every load (SPEC 1.5)",
         10.5: "old boost design minimum", 9.2: "old survival floor", 8.0: "pack cut-off"}.get(v, "")] for v in vs])
P(f"- **Design current: {P_MAX / V_DISH_MIN_SHEET:.2f} A** (60 W at 12.0 V). Average: {P_AVG_LO / V_NOM:.2f} to {P_AVG_HI / V_NOM:.2f} A at 12.8 V.")
P("- Below 12.0 V the dish is outside its sheet. Whether it keeps drawing 60 W there, reboots or stops is not on file. The rows below 12 V are a bound, not a prediction.")
P(f"- The old chain drew more from the bus for the same dish: 66 W / 90 % = {66 / 0.9:.1f} W, i.e. {66 / 0.9 / 12.0:.2f} A at 12.0 V and 6.98 A at 10.5 V (`boost_lm5123.md` section 1).")
P("- The 60 W figure is a sheet maximum. Start-up peaks and their length are not on file (the old `prompt.md:365` says \"boot spikes above 40 W\").")
P("")

# ------------------------------------------------------------------ 3. switch
P("## 3. Switch: FET loss, sense resistor, breaker and fast-trip levels, fuse")
P("")
P("### 3.1 FETs and sense resistor at the new current")
P("")
P("Q1201 is an ideal diode: the controller holds 3.6 / 10.5 / 13.4 mV across it until I x RDS(on) is larger (lm74910-q1.md section 5, p.8). Its loss is the larger of the two.")
P("")
rows = []
for name, i in (("40 W at 12.8 V", P_AVG_HI / V_NOM), ("**60 W at 12.0 V (design)**", 5.0), ("60 W at 10.0 V (bound)", 6.0), (f"{I_OLD_CLASS} A (old class, comparison)", I_OLD_CLASS), ("7.97 A (old 9.2 V case)", 7.97)):
    q1 = (max(VREG_Q1[1] * i, i * i * RDS[0]), max(VREG_Q1[2] * i, i * i * RDS[2]))
    q2 = (i * i * RDS[0], i * i * RDS[2])
    rs = i * i * RSENSE
    lk = i * i * 1e-3
    tot = (q1[0] + q2[0] + rs + lk, q1[1] + q2[1] + rs * (1 + RSENSE_TOL) + lk * 1.01)
    drop = (vq1(i, "low") + i * (RDS[0] + RSENSE + 1e-3), vq1(i, "high") + i * (RDS[2] + RSENSE * (1 + RSENSE_TOL) + 1.01e-3))
    rows.append([name, f"{i:.2f}", f"{q1[0] * 1e3:.0f} / {q1[1] * 1e3:.0f}", f"{q2[0] * 1e3:.0f} / {q2[1] * 1e3:.0f}", f"{rs * 1e3:.0f}", f"{lk * 1e3:.0f}",
                 f"{tot[0] * 1e3:.0f} / {tot[1] * 1e3:.0f}", f"{drop[0] * 1e3:.0f} / {drop[1] * 1e3:.0f}", f"{q1[1] * RTH_FET:.0f}"])
table(["Case", "Current (A)", "Q1201 typ / hot max (mW)", "Q1202 typ / hot max (mW)", "R1201 2 mohm (mW)", "Link 1 mohm (mW)", "Switch total (mW)", "Drop VLOAD to SL_OUT (mV)", "Q1201 rise at 68 C/W (C)"], rows)
P("- At 5 A the whole switch loses about 0.15 to 0.19 W. The boost chain it replaces lost 3.1 to 3.8 W at 66 W (`boost_lm5123.md` section 14).")
P("- FET ratings are far away: 5 A against 234 A (2 %), VDS 14.6 V normal and 26.0 V at the battery TVS clamp against 40 V (65 %), as before (`boost_lm5123.md` section 12).")
P("- R1201 at 5 A: 50 mW of its 5 W (1 %). Sense voltage 10 mV: inside the 6 to 30 mV range in which the offset and scaling are specified (p.7), but below the 20 mV point where IMON accuracy is stated (p.8).")
P("- A larger sense resistor (5 mohm) would halve the offset error in amps. Not proposed: 2 mohm keeps the part, the footprint and TI's characterised fast-trip setting range, and the drop stays low.")
P("")
P("### 3.2 Circuit breaker (timed) and fast trip: re-derived for a 5 A load")
P("")
P("Same equations and the same spread method as `boost_lm5123.md` section 12: R(ILIM) = 12 x RSET / (RSENSE x ILIM) (p.19 eq. 3), comparator 1.08 / 1.22 / 1.32 V against the 1.2 V in the equation (p.7), "
  "sense offset +/-2.1 mV (p.7), 1 % on RSET and RILIM, 1.3 % on RSENSE. Fast trip: (10.5 uA x RISCP) + 20 mV (p.22 eq. 6) with 9.5 / 10.5 / 12 uA and 17.86 / 20 / 22.77 mV (p.7, p.8).")
P("")
P("What the breaker has to do now: stay closed at 5.0 A with margin, and open before the lead and header are overloaded for long. "
  "It is a breaker, not a limiter: between its level and the fast trip the current is set by the bank and the wiring for up to 1.6 ms (lm74910-q1.md concern 8).")
P("")
rows = []
for r in (24.9e3, 28.0e3, 30.1e3, 33.2e3, 36.5e3, 40.2e3, 44.2e3):
    lo, ty, hi = breaker(r)
    tag = " (today)" if r == 24.9e3 else (" **(proposed)**" if r == RILIM_NEW else "")
    rows.append([f"{r / 1e3:.1f} k{tag}", f"{lo:.2f}", f"{ty:.2f}", f"{hi:.2f}", f"{lo / 5.0:.2f} x", f"{lo / 6.0:.2f} x", f"{lo / I_OLD_CLASS:.2f} x"])
table(["RILIM (E96, 1 %)", "Breaker min (A)", "typ (A)", "max (A)", "min / 5.0 A (60 W at 12 V)", "min / 6.0 A (60 W at 10 V)", f"min / {I_OLD_CLASS} A (old class)"], rows)
b_new, b_old = breaker(RILIM_NEW), breaker(24.9e3)
rows = []
for r in (0.0, 249.0, 499.0, 750.0, 1000.0):
    lo, ty, hi = fast(r)
    tag = " (today)" if r == 1000.0 else (" **(proposed)**" if r == RISCP_NEW else "")
    rows.append([f"{r:.0f}R{tag}", f"{lo:.2f}", f"{ty:.2f}", f"{hi:.2f}", "yes" if lo > b_new[2] else "**NO**", f"{hi * hi * 1.61e-3:.2f}"])
table(["RISCP", "Fast trip min (A)", "typ (A)", "max (A)", f"min above the proposed breaker's max ({b_new[2]:.1f} A)?", "Worst let-through I2t, max level for 1.61 ms (A2s)"], rows)
f_new, f_old = fast(RISCP_NEW), fast(1000.0)
gain = 0.9 * RIMON_NEW / RSET
P(f"**Proposed set for the 5 A dish: RILIM = {RILIM_NEW / 1e3:.1f} k, RISCP = {RISCP_NEW:.0f}R, RIMON = {RIMON_NEW / 1e3:.2f} k, CTMR 68 nF unchanged.**")
P("")
table(["Level", "Today (set for the boost input, 7 to 8 A)", "Proposed (set for 5 A)"], [
    ["Circuit breaker, min / typ / max", f"{b_old[0]:.1f} / {b_old[1]:.1f} / {b_old[2]:.1f} A", f"**{b_new[0]:.1f} / {b_new[1]:.1f} / {b_new[2]:.1f} A**"],
    ["Fast (short-circuit) trip, min / typ / max", f"{f_old[0]:.1f} / {f_old[1]:.1f} / {f_old[2]:.1f} A", f"**{f_new[0]:.1f} / {f_new[1]:.1f} / {f_new[2]:.1f} A**"],
    ["Breaker time (68 nF)", "0.69 / 0.99 / 1.61 ms; retry 1.54 s", "same"],
    ["Breaker min over the load it must carry", f"{b_old[0] / 6.98:.2f} x at 6.98 A, {b_old[0] / 7.97:.2f} x at 7.97 A", f"{b_new[0] / 5.0:.2f} x at 5.0 A; {b_new[0] / 6.0:.2f} x at 6.0 A"],
    ["Breaker max against the header's full rating (section 4)", "14.7 A: above every option", f"{b_new[2]:.1f} A: inside the Mini-Fit HCS 18 AWG figure (10.5 A); above the Micro-Fit figures"],
    ["Current monitor", "4.32 k: 156 mV per amp; 5 A reads 0.78 V typ", f"{RIMON_NEW / 1e3:.2f} k: {gain * RSENSE * 1e3:.0f} mV per amp; 5 A reads {gain * RSENSE * 5:.2f} V typ; limit for 3.20 V at the highest fast trip {rimon_limit(RISCP_NEW):.0f} ohm [calc]"],
    ["If the old 7.5 A class were kept instead", "RILIM 24.9 k as today", f"the proposed breaker minimum ({b_new[0]:.1f} A) is below 7.5 A: it would trip. Shown for comparison only: the 7.5 A was boost input current and no longer exists"],
])
P(f"- Offset alone is +/-2.1 mV = +/-1.05 A on 2 mohm (p.7), so the breaker window cannot be narrower than about {b_new[0]:.0f} to {b_new[2]:.0f} A around an 8 A setting.")
P(f"- With the proposed breaker a dish that drew 60 W at less than {P_MAX / b_new[0]:.1f} V would reach the breaker minimum. Section 3.4 sets the undervoltage ladder so the switch is already open there.")
P("- Start-up peaks of the dish above 6 A lasting longer than 0.7 ms would trip it and retry every 1.54 s. Not on file: bench item B3.")
P("- The datasheet gives no tolerance for the breaker in amps (lm74910-q1.md NOT FOUND); the rows hold only what it quantifies, as in the boost calc.")
P("- Firmware rule kept: pull SL_SW_EN low after a few SL_FLT_N events; the part retries for ever (lm74910-q1.md concern 14).")
P("")
P("### 3.3 Fuse")
P("")
P(f"- No fuse is proposed in the dish path. INT-005 allows one field-replaceable fuse (per pack) and wants the rest electronic. The TEDx build had a 5 A fuse (`TEDX_DESIGN.md:267`); here the breaker does that job.")
P(f"- Each A pack has its own 10 A fuse 0891010, I2t 102 A2s (`fuses_lowprofile.md` section 2). Worst let-through of the proposed switch, {f_new[2]:.1f} A for 1.61 ms: {f_new[2] ** 2 * 1.61e-3:.2f} A2s = {f_new[2] ** 2 * 1.61e-3 / FUSE_I2T * 100:.1f} % of that [calc]. The pack fuse does not open first.")
P("- A hard short is cut in 3 us typ / 5.5 us max (p.10). The peak in those microseconds is set by the lead inductance, not on file.")
P("")
P("### 3.4 Undervoltage ladder (R1207 100 k, R1208): what it should protect now")
P("")
P("Equation: falling threshold = 0.55 V x (R1 + R2) / R2, rising 0.6 V (p.32 eq. 14; spreads 0.533 / 0.55 / 0.573 and 0.585 / 0.6 / 0.63 V, p.7), 1 % resistors. "
  "The ladder senses VLOAD at the switch input (pin SW), not the dish.")
P("")
rows = []
LAD = (6.34e3, 5.90e3, 5.62e3, 5.49e3, 5.36e3, 5.23e3, 4.99e3, 4.75e3)
for r2 in LAD:
    f, r = ladder(r2)
    i_low = P_MAX / (f[0] - 0.15)
    tag = " (today)" if r2 == 6.34e3 else ""
    rows.append([f"{r2 / 1e3:.2f} k{tag}", f"{f[0]:.2f} / {f[1]:.2f} / {f[2]:.2f}", f"{r[0]:.2f} / {r[1]:.2f} / {r[2]:.2f}", f"{i_low:.2f}",
                 "yes" if i_low < b_new[0] else "**NO**", "yes" if f[2] < 12.0 else "no", f"{r[2]:.2f}"])
table(["R1208", "Opens, falling: min / typ / max (V)", "May close, rising: min / typ / max (V)", "60 W at the lowest opening voltage, less 0.15 V of drop (A)",
       f"under the proposed breaker minimum ({b_new[0]:.1f} A)?", "highest opening below firmware's 12.0 V?", "bank must reach this to close, worst part (V)"], rows)
pick = None
for r2 in sorted(LAD, reverse=True):
    f, r = ladder(r2)
    if P_MAX / (f[0] - 0.15) < b_new[0]:
        pick = r2
        break
fp, rp = ladder(pick)
P(f"- **Today's 6.34 k** opens at 8.77 to 9.82 V (`boost_lm5123.md` section 10; this script's maximum is 0.03 V lower, a rounding difference in the tolerance stack). That was chosen to keep the boost inside its limits. For a dish that needs 12 V it only stops a deep discharge with a hung processor; "
  f"at 8.77 V a 60 W load would draw {P_MAX / (8.77 - 0.15):.1f} A, above the proposed breaker minimum.")
P(f"- **Interim proposal: R1208 = {pick / 1e3:.2f} k** (largest E96 value that keeps 60 W under the proposed breaker minimum at the lowest opening voltage): opens {fp[0]:.2f} / {fp[1]:.2f} / {fp[2]:.2f} V, "
  f"may close {rp[0]:.2f} / {rp[1]:.2f} / {rp[2]:.2f} V. The highest opening ({fp[2]:.2f} V) is under firmware's 12.0 V, so firmware still acts first.")
P(f"- Cost of going higher: the worst part will not close until the bank is above the last column. With 4.75 k that is {ladder(4.75e3)[1][2]:.2f} V. "
  "Whether a part-charged bank at night sits above that is not on file (no discharge curve). So the value is left OPEN until bench test B1 gives the dish's real minimum.")
P("- This is a backstop. The working cut is firmware (section 5.3).")
P("")

# ------------------------------------------------------------------ 4. connector
P("## 4. Connector and lead")
P("")
P("Rule (mega prompt 1.3, INT-003): every circuit at or under 80 % of the maker's figure for the wire gauge. Figures from `state/datasheets/connectors.md`. "
  "Micro-Fit is tabulated there for 2, 6, 12 and 24 circuits only; **the 4-circuit row is not on file**, so the 6-circuit figure is used for the 2x2 header, as D-014 did.")
P("")
OPT = [
    ("A. Micro-Fit 2x2 43045-0400 (today), 20 AWG, one contact per pole", 5.5, 1, "slot 4 (UF3-PS p.8), 6-circuit column", "no board change"),
    ("B. Same header, 18 AWG, one contact per pole", 6.5, 1, "slot 4, 6-circuit column", "no board change. 18 AWG terminal 43030-0038 needs insulation <= 1.85 mm and is outside the 63819-0000 hand tool (connectors.md concern 17)"),
    ("C. Same header, 20 AWG, two contacts per pole (by column)", 5.5, 2, "slot 4", "sharing is not stated by the maker for Micro-Fit (NOT FOUND). The dish cable is one 18 AWG pair: two tails need a splice, which INT-001 forbids"),
    ("D. Same header, 18 AWG, two contacts per pole", 6.5, 2, "slot 4", "as C"),
    ("E. Micro-Fit 2-circuit 43045-0200, 18 AWG", 8.5, 1, "slot 5 (UF3-PS p.8), 2-circuit column", "same part as the two spare outputs; 3 mm narrower than the 2x2"),
    ("F. Micro-Fit 2-circuit, 20 AWG", 7.0, 1, "slot 5", "as E"),
    ("G. Mini-Fit Jr 2-circuit 39-30-1020, HCS terminals, 18 AWG", 10.5, 1, "slot 2 (HCS-PS p.9)", "same part as a dock port. 5.4 mm wide, 9.6 mm high, 23.4 mm of plug room (Micro-Fit: 9.65 / 8.77 / 20.35)"),
    ("H. Mini-Fit Jr 2-circuit, HCS, 16 AWG", 12.5, 1, "slot 2 (HCS-PS p.9)", "as G; a made lead, not the dish's own 18 AWG cable"),
    ("I. Mini-Fit Jr 2x2 39-30-1040, HCS, 18 AWG", 9.5, 1, "two_pack_a.md section 0 (HCS-PS p.9)", "same part as the battery A headers: a pack plug would fit. Not advised"),
]
CUR = ((P_AVG_HI / 12.0, "40 W at 12 V"), (5.0, "60 W at 12 V"), (6.0, "60 W at 10 V"), (I_OLD_CLASS, "old 7.5 A class"))
rows = []
for name, rate, n, src, note in OPT:
    cells = []
    for i, _ in CUR:
        u = i / n / (rate * 0.8) * 100
        cells.append(f"{u:.0f} %" + ("" if u <= 100 else " **OVER**"))
    one_open = f"{5.0 / rate * 100:.0f} % of the full figure" if n == 2 else "-"
    rows.append([name, f"{rate:.1f}", f"{rate * 0.8:.2f}"] + cells + [one_open, src, note])
table(["Option", "Maker figure per contact (A)", "80 % (A)"] + [f"{t} = {i:.2f} A" for i, t in CUR] + ["Two-contact options: one contact open, 5 A on the other", "Source in connectors.md", "Note"], rows)
P("Reading it:")
P("- **The present plan (A, 20 AWG) fails at 5 A:** 114 % of the derated figure. D-016 F8 already said the bypass exceeded one circuit.")
P("- B (same header, 18 AWG) passes at exactly the design point with 0.2 A in hand (96 %), and fails as soon as the dish draws more than 5.2 A, that is 60 W under 11.5 V.")
P("- C and D pass only if two contacts share, which no Micro-Fit document on file promises, and they need the dish cable split.")
P("- E (Micro-Fit 2-circuit, 18 AWG) passes at 5 and 6 A (74 %, 88 %).")
P("- G (Mini-Fit Jr 2-circuit, HCS, 18 AWG) passes every row, including the old 7.5 A (89 %), and its full figure (10.5 A) is above the proposed breaker maximum.")
P("")
P("Mix-up check for G and E, now that the dish output is bus voltage (INT-004, CON-004):")
P("- G against a dock port (same part). A wing pack plugged into the dish header: Q1201 blocks current from OUT to the bus by design (lm74910-q1.md section 8, p.18, p.27), so the pack is not joined to the bus. "
  "The dish plugged into a dock port: the port closes only when it sees a pack within 0.2 V of the bus (PWR-028), so the dish stays unpowered. No harm on paper; to be tried on the bench. Polarity must match the dock header (circuit 1 = minus, circuit 2 = plus, connectors.md slot 2).")
P("- E against a spare output (same part). Both are switched bus voltage. A spare load on the dish header loses its 3.4 A limit (`spares.md`); the dish on a spare output is limited to 3.4 A and browns out. Less clean than G.")
P("- PV is a 2x3 Mini-Fit (D-014), so CON-004 (different pin count from PV) still holds for G. Partial insertion between Mini-Fit sizes is untested (connectors.md section 14 note A).")
P("")
P("**Recommended: G. Mini-Fit Jr 2-circuit right-angle header 39-30-1020 with HCS terminals (45750 series) on an 18 AWG lead; 16 AWG if the lead is made up and not the dish's own cable.** "
  "Second choice, no new footprint family: E. If no board change at all is wanted: B, with the firmware cut of section 5.3 as a condition.")
P("- Why not stay at 96 %: the maker's figures are for a 30 C rise, and `thermal.md` 3.3 puts the inside air at about 66 C on a typical day, not the 45 C the 80 % rule assumes.")
P("- The barrel plug and the dish socket carry the same 5 A. **Their current rating is not on file** (PARTS.md section 11). Open question Q3.")
P("")

# ------------------------------------------------------------------ 5. drop
P("## 5. Voltage drop from the bank node to the dish")
P("")
P("Path, both poles, low / high corner (mohm). The bank node BAT_BANK is where the INA228 reads the voltage (`battery_side.md` section 5), so firmware thresholds are in these terms.")
P("")
table(["Element", "Low (mohm)", "High (mohm)", "Basis"], [
    ["R501 bank shunt", R501[0], R501[1], "`battery_side.md` section 5"],
    ["Q601 + Q602 load disconnect, 2 x SQJA36EP", f"{2 * RDS[0] * 1e3:.2f}", f"{2 * RDS[2] * 1e3:.2f}", "typ 25 C / max 125 C"],
    ["Board copper, bank node to header and back", CU_BOARD[0], CU_BOARD[1], "**NOT on file** (no layout). ASSUMED 5 to 15. The void R4_min arrangement had 8.3 mohm for VLOAD_SL + SL_VIN (`thermal.md` section 2). SL_OUT was drawn for 2.2 A (112 mohm round trip) and must be redrawn for 6 A"],
    ["Q1201 ideal diode", "3.6 mV", "13.4 mV, or I x 1.90 mohm if larger", "a voltage, not a resistance (p.8)"],
    ["R1201 sense", f"{RSENSE * 1e3 * (1 - RSENSE_TOL):.2f}", f"{RSENSE * 1e3 * (1 + RSENSE_TOL):.2f}", ""],
    ["Q1202", f"{RDS[0] * 1e3:.2f}", f"{RDS[2] * 1e3:.2f}", ""],
    ["Link JP1201, 1 mohm", RLINK[0], RLINK[1], ""],
    ["Header contacts, + and -", 0, 20, "0 / 10 mohm each: Molex PS-5556 p.10 (Mini-Fit, initial). The Micro-Fit figure is not on file"],
    ["Barrel plug in the dish socket, + and -", 0, 20, "**NOT on file.** ASSUMED 0 to 20 mohm for the pair"],
    ["Lead, 2 conductors", "20 C", "70 C", f"18 AWG {wire(18, 1):.1f} mohm/m, 20 AWG {wire(20, 1):.1f}, 16 AWG {wire(16, 1):.1f} at 20 C [calc]"],
])
fixed = (path(18, 0.0, "low"), path(18, 0.0, "high"))
P(f"Everything except the lead: {fixed[0]:.1f} to {fixed[1]:.1f} mohm, plus the Q1201 voltage. More than half of the high figure is the two contact allowances (40 mohm), which are limits, not likely values.")
P("")
P("### 5.1 Drop at 5.00 A (60 W with 12.0 V at the dish)")
P("")
rows = []
for ln in LEADS:
    r = []
    for g in (18, 20, 16):
        lo = vq1(5.0, "low") + 5.0 * path(g, ln, "low") * 1e-3
        hi = vq1(5.0, "high") + 5.0 * path(g, ln, "high") * 1e-3
        r.append(f"{lo * 1e3:.0f} / {hi * 1e3:.0f}")
    lead18 = (2 * wire(18, ln, 20) * 5.0, 2 * wire(18, ln, 70) * 5.0)
    note = {0.07: "header under the board, above the socket", 0.17: "header on the lower edge", 0.25: "the 25 cm cable of the old parts list"}.get(ln, "")
    rows.append([f"{ln:.2f}", f"{lead18[0]:.0f} / {lead18[1]:.0f}"] + r + [f"{5.0 * 5.0 * 2 * wire(18, ln, 70) * 1e-3:.2f}", note])
table(["Lead length (m)", "In the 18 AWG lead alone, 20 C / 70 C (mV)", "Total, 18 AWG, low / high (mV)", "Total, 20 AWG (mV)", "Total, 16 AWG (mV)", "Heat in an 18 AWG lead at 70 C (W)", "Note"], rows)
P(f"- At 0.07 to 0.30 m the lead is the small part: {2 * wire(18, 0.07) * 5:.0f} to {2 * wire(18, 0.30, 70) * 5:.0f} mV in 18 AWG. The contacts and the board decide the rest: the total is {D5[0]:.2f} to {D5[2]:.2f} V at the low corner and {D5[1]:.2f} to {D5[3]:.2f} V at the high corner.")
P("- At 1 m the lead adds about 0.21 to 0.25 V, at 3 m 0.63 to 0.75 V (18 AWG). A 3 m lead should be 16 AWG or heavier, and is outside what the short-lead thresholds below assume.")
P("")
P("### 5.2 Lowest bank-node voltage at which the dish still gets a given minimum (60 W; 40 W in brackets)")
P("")
P("The dish's real minimum operating or reboot voltage is **not on file** (the bench test of `TEDX_DESIGN.md:682` has no recorded result). The sheet says 12 V. The table gives the answer for assumed minimums.")
P("")
rows = []
for ln in LEADS:
    r = [f"{ln:.2f}"]
    for vm in (10.0, 10.5, 11.0, 12.0):
        lo, hi = bank_for_dish(vm, P_MAX, 18, ln, "low"), bank_for_dish(vm, P_MAX, 18, ln, "high")
        hi40 = bank_for_dish(vm, P_AVG_HI, 18, ln, "high")
        r.append(f"{lo:.2f} to {hi:.2f} ({hi40:.2f})")
    rows.append(r)
table(["Lead, 18 AWG (m)", "Dish minimum 10.0 V: bank (V)", "10.5 V", "11.0 V", "**12.0 V (sheet)**"], rows)
b07, b17 = bank_for_dish(12.0, P_MAX, 18, 0.07, "high"), bank_for_dish(12.0, P_MAX, 18, 0.17, "high")
P(f"- **With the sheet's 12.0 V minimum the bank node must be at {bank_for_dish(12.0, P_MAX, 18, 0.07, 'low'):.2f} to {b07:.2f} V (0.07 m lead) or up to {b17:.2f} V (0.17 m lead) while the dish draws 60 W.** At 40 W: {bank_for_dish(12.0, P_AVG_HI, 18, 0.17, 'high'):.2f} V at most.")
P("- The packs sit further up again. From the bank node to one A pack's terminals is 16.2 to 41.5 mohm per pack (`two_pack_a.md`), shared by two packs: at 7.2 A of dish + Pi that is "
  f"{7.2 * A_PATH[0] / 2 * 1e-3:.2f} to {7.2 * A_PATH[1] / 2 * 1e-3:.2f} V more, before the pack's own resistance (not on file).")
P("")
P("### 5.3 What this means for the 4S LiFePO4 bank and the firmware cut")
P("")
P(f"- **How much of the discharge lies below 12.0 V at the dish: cannot be stated. No discharge curve and no state-of-charge table for these packs is on file.** "
  "The one pairing on file is SPEC 1.5, which treats \"< 10 %\" and \"< 12.0 V on load\" as the same band. On that pairing the dish's 12 V minimum costs about the last 10 % of capacity, "
  f"plus whatever lies between 12.0 V and {b17:.2f} V on load, which the missing curve would give.")
P(f"- SPEC 1.5 already switches the dish off below 12.0 V on load. With the sheet minimum taken at the dish, that line moves up by the drop: **proposed dish-off threshold {V_FW:.1f} V at the bank node while the dish is on** "
  f"(12.0 V + the high-corner drop for the 0.17 m lead, rounded up to 0.1 V). The 0.07 m lead gives {V_FW07:.1f} V. At the low corner the true figure is about 12.1 V. Firmware can do better by adding I x R from the IMON reading; bench test B5 narrows the range.")
P(f"- The 30 V boost removed exactly this constraint: with it the dish ran to a 10.5 V bus. Without it, the usable bank range for the dish ends near {V_FW:.1f} V instead of 10.5 V. "
  "How much energy that is depends on the curve (not on file); for LiFePO4 it is commonly small, but that is not a figure from this repo.")
P("- If bench test B1 shows the dish runs below 12 V, the threshold drops by the same amount and the ladder of 3.4 follows.")
P("")

# ------------------------------------------------------------------ 6. inrush, surge
P("## 6. Inrush, surge, reverse current, bank sag")
P("")
P("### 6.1 Inrush")
P("")
P("**The dish's input capacitance is not on file.** `boost_lm5123.md` section 13 carried 470 uF as an assumption; it is kept, with a range. "
  "The gate network stays (R1209 1 k, C1206 33 nF): slew = I(HGATE) / Cdvdt, I(HGATE) 39 / 55 / 75 uA (p.9, p.19 eq. 2).")
P("")
slew = [i / CDVDT for i in HGATE_I]
slew_fast = HGATE_I[2] / (CDVDT * 0.9)
rows = []
for c in (100e-6, 470e-6, 1000e-6, 2200e-6):
    on_board = 4.7e-6
    ct = c + on_board
    rows.append([f"{c * 1e6:.0f} uF (ASSUMED)", f"{ct * slew[0]:.2f}", f"{ct * slew[1]:.2f}", f"{ct * slew_fast:.2f}", f"{V_FULL / slew_fast * 1e3:.1f} to {V_FULL / slew[0] * 1e3:.1f}",
                 "no" if ct * slew_fast < b_new[0] else "**possible**"])
table(["Capacitance in the dish", "Inrush, slow gate (A)", "typ (A)", "fast gate, Cdvdt -10 % (A)", "Ramp to 14.6 V (ms)", f"Reaches the proposed breaker minimum ({b_new[0]:.1f} A)?"], rows)
P(f"- Slew {slew[0] / 1e3:.2f} / {slew[1] / 1e3:.2f} / {slew_fast / 1e3:.2f} V/ms. The inrush reaches the proposed breaker minimum only above {b_new[0] / slew_fast * 1e6:.0f} uF. With the old 470 uF assumption it is about 1.2 A.")
P("- What is not covered: the dish's own converters starting during the ramp and adding load current to the charging current. Bench item B3.")
P("- Q1202 in its linear region during the ramp: as `boost_lm5123.md` section 13 (about 1.6 A allowed 3.5 times over). Unchanged.")
P("- The firmware sequence gets simpler: one enable. No \"switch, wait 60 ms, then boost\". D-016 F9 (force-on for the dish needed a delay) no longer needs one: a jumper to SL_SW_EN would do. Owner's call (REL-009).")
P("")
P("### 6.2 Surge on the lead, and what the clamps now cover")
P("")
P("- Before: D1204 (36 V stand-off) protected the 30 V rail, and D1201 (SS54) had to catch up to 36 A from the 6.8 uH inductor after a short, with LM5123 pins limited to -0.3 V it could not hold (`boost_lm5123.md` 13a).")
P("- Now SL_OUT is the bus behind the switch. A positive surge on the lead lifts OUT above the bus; Q1201 then blocks (reverse comparator, p.18), so **the battery TVS D301 does not see it**. The output still needs its own TVS (REL-005: the lead leaves the box).")
tv_ok = 26.0 / 40.0 * 100
table(["Check for SMDJ16A at J1201 (the D301 part; `tvs_bat_smdj16a.md` section 5, p.2)", "Figure", "Against", "Result"], [
    ["Stand-off", "16.0 V", "14.6 V full bank", f"{16.0 / 14.6:.3f} x: 1.4 V in hand (the same margin D301 has on the bus)"],
    ["Breakdown, 1 mA", "17.8 to 19.7 V", "14.6 V", "does not conduct in normal use"],
    ["Clamp at the full pulse (115.4 A, 10/1000 us)", "26.0 V", "Q1201 / Q1202 40 V", f"{tv_ok:.0f} %: inside 80 %"],
    ["Same", "26.0 V", "LM74910 pins 70 V (lm74910-q1.md section 3)", f"{26.0 / 70 * 100:.0f} %"],
    ["Same", "26.0 V", "dish input, 48 V maximum (PARTS.md section 11)", "inside the dish's own range"],
    ["Same", "26.0 V", "4.7 uF 100 V ceramic on SL_OUT", "26 %"],
    ["Same, against the sense divider", "26.0 V x 3.3 / 30.3 = 2.83 V", "3.3 V ADC pad", "inside; D1203 clamp stays as the single-fault part"],
])
P("- The two FAIL rows of `derating.md` for D1204 (58.1 V on the 60 V boost FETs and SW pin, 97 %; 89 % on the VOUT pin) disappear with the boost. The surge level the lead must survive is still not defined anywhere.")
P("- The lead is now 0.07 to 0.17 m between the box and the dish it is clipped to, not a long outdoor cable: the surge exposure is far smaller than the PV lead's. Not quantified.")
P("- Negative kick when Q1202 opens under load: OUT must not go below -1 V (lm74910-q1.md section 3, p.5); TI lists a Schottky from GND to the output (p.38). D1201 stays for that.")
e_old = 0.5 * 6.8e-6 * 36.0 ** 2
rows = []
for ln in (0.07, 0.17, 1.0, 3.0):
    for lpm in (0.5e-6, 1.0e-6):
        pass
    e = [0.5 * (2 * ln * lpm) * (f_new[2] + 5.0) ** 2 for lpm in (0.5e-6, 1.0e-6)]
    rows.append([f"{ln:.2f}", f"{2 * ln * 0.5:.2f} to {2 * ln * 1.0:.2f}", f"{e[0] * 1e6:.0f} to {e[1] * 1e6:.0f}", f"{e[1] / e_old * 100:.1f} %"])
table(["Lead (m)", "Loop inductance, ASSUMED 0.5 to 1 uH per metre of conductor (uH)", f"Energy at {f_new[2] + 5.0:.0f} A (fast-trip maximum + 5 A of overshoot, ASSUMED) (uJ)", f"Of the old case ({e_old * 1e3:.1f} mJ: 6.8 uH at 36 A)"], rows)
P("- Lead inductance is not on file; the range is an assumption. Even at 3 m the energy is a small fraction of what D1201 was sized for. The SS54's 40 V and 120 A surge figures (`ss54.md`) are ample; its forward drop at these currents (0.55 V at 5 A, about 1.0 V typical at 20 A) is at the -1 V limit at the very start of a 20 A kick. Bench capture stays on the list (B4).")
P("- A unidirectional SMDJ16A also conducts forward for a negative lead voltage. Its forward drop is not specified in the sheet, so it is not counted as the -1 V clamp.")
P("")
P("### 6.3 Reverse current from the dish")
P("")
P("- The dish's capacitors cannot feed the bus: Q1201 is regulated as a diode and a fast comparator opens it at -10.5 mV (-16 to -5 mV) in 0.5 us typ (lm74910-q1.md section 8, p.8, p.9, p.18). So a dip on the bus is not held up by the dish, and the dish is not drained by the Pi.")
P("- Q1201 closes again only when the bus is 177 mV (150 to 200 mV) above the dish side (p.8). After a bus dip the dish runs from its own capacitors until then, then recharges through a FET that is fully on: the recharge current is limited only by path resistance. Size not on file (dish capacitance).")
P("- A dish that drives voltage back up its input (not expected of a load) would be blocked the same way.")
P("- Off state (PWR-021): with SL_SW_EN low both FETs are off and their body diodes oppose. The boost's pass-through diode path, the reason for PWR-021, no longer exists. Leakage into the 30.3 k divider: 1 uA gives 30 mV, 50 uA (Q1202 at 125 C, sqja36ep.md p.2) gives 1.5 V [calc]: with the divider raised from 11 k to 30.3 k a hot, unplugged output can read up to 1.5 V. Use 10 k + 1.2 k if the run-time zero check must stay tight (2.8 V at 26 V, 19 mW at 14.6 V).")
P("")
P("### 6.4 Bank sag when the Pi and the dish step on together")
P("")
i_step_d, i_step_pi = P_MAX / 12.6, P_PI_IN / 12.6
rows = []
for name, n in (("two A packs", 2), ("one A pack (the other absent or cut out)", 1)):
    for lab, rp in (("0 ohm packs (bound)", 0.0), (f"{R_PACK_ASSUMED:.0f} mohm packs (ASSUMED)", R_PACK_ASSUMED)):
        lo, hi = (A_PATH[0] + rp) / n, (A_PATH[1] + rp) / n
        tot = i_step_d + i_step_pi
        rows.append([name, lab, f"{lo:.1f} to {hi:.1f}", f"{i_step_d * lo * 1e-3:.2f} to {i_step_d * hi * 1e-3:.2f}", f"{tot * lo * 1e-3:.2f} to {tot * hi * 1e-3:.2f}",
                     f"{tot / n:.2f}" + (" **OVER 7 A**" if tot / n > PACK_LIMIT else "")])
table(["Bank", "Pack resistance", "Source resistance at the bank node (mohm)", f"Sag for the dish alone, {i_step_d:.2f} A (V)", f"Sag for dish + Pi, {i_step_d + i_step_pi:.2f} A (V)", "Per pack, equal split (A)"], rows)
hyst_typ = (UV_R[1] - UV_F[1]) * (1 + R1_LADDER / pick)
hyst_min = (UV_R[0] - UV_F[2]) * (1 + R1_LADDER / pick)
P(f"- Step taken at 12.6 V: dish {i_step_d:.2f} A (60 W), Pi buck input {i_step_pi:.2f} A (5.16 V x 5 A at 96 %, `pi_rail.md` as used in `thermal.md`). Path figures from `two_pack_a.md` section 0; pack resistance not on file.")
P(f"- With two packs the bank node dips {(i_step_d + i_step_pi) * A_PATH[0] / 2 * 1e-3:.2f} to {(i_step_d + i_step_pi) * (A_PATH[1] + R_PACK_ASSUMED) / 2 * 1e-3:.2f} V. The dish-off threshold needs a hysteresis and a delay larger than that, or the dish cycles at the threshold.")
P(f"- Ladder chatter: the proposed ladder's hysteresis is {hyst_typ:.2f} V typical at the bus, {hyst_min:.2f} V if the rising and falling limits are taken at opposite ends (the datasheet gives them as separate rows, p.7). "
  "The rebound when the dish drops off is the \"dish alone\" column plus the board path. With one 50 mohm pack it can exceed the smaller figure, so cycling is possible on paper, as `low_voltage.md` 3.2 already found. Each cycle is a soft start. Firmware rule kept: treat SL_FLT_N with a low bus as final until the bank recovers.")
P("- The dish does not see the Pi's step through the switch except as bus voltage; the reverse block of 6.3 stops its capacitors feeding the Pi.")
P("")

# ------------------------------------------------------------------ 7. budgets
P("## 7. Heat, idle current, derating rows, R-009")
P("")
P("### 7.1 Heat budget (`thermal.md` section 2 cases with the boost loss removed)")
P("")


def b12_loss(v, p_dish):
    i = p_dish / v
    typ = max(VREG_Q1[1] * i, i * i * RDS[0]) + i * i * (RDS[0] + RSENSE + 1e-3) + IQ_ON[0] * v + v * v / (R1_LADDER + pick) + v * v / 30.3e3 + 3.3 ** 2 / 4.7e3
    wst = max(VREG_Q1[2] * i, i * i * RDS[2]) + i * i * (RDS[2] + RSENSE * (1 + RSENSE_TOL) + 1.01e-3) + IQ_ON[1] * v + v * v / (R1_LADDER + pick) + v * v / 30.3e3 + 3.47 ** 2 / 4.7e3
    return i, typ, wst


def air_from_heat(q):
    for (t0, q0), (t1, q1) in zip(SHED_45, SHED_45[1:]):
        if q0 <= q <= q1:
            return t0 + (t1 - t0) * (q - q0) / (q1 - q0)
    return float("nan")


R_OUT_NEW = 4.9e-3   # ohm, ASSUMED for the redrawn SL_OUT strip + return: same as the SL_VIN strip of the void layout (thermal.md section 2)
rows, saved = [], {}
for k, (v, pd) in CASE_V.items():
    i, typ, wst = b12_loss(v, pd)
    i_old, cu_in_old, cu_out_old = OLD_CU[k]
    cu_in_new = cu_in_old * (i / i_old) ** 2
    cu_out_new = i * i * R_OUT_NEW
    d_typ = (OLD_B12[k][0] - typ) + (cu_in_old - cu_in_new) + (cu_out_old - cu_out_new)
    d_wst = (OLD_B12[k][1] - wst) + 1.26 * ((cu_in_old - cu_in_new) + (cu_out_old - cu_out_new))
    saved[k] = (d_typ, d_wst)
    rows.append([k, f"{v:.1f}", f"{i:.2f} (was {i_old:.1f})", f"{OLD_B12[k][0]:.2f} / {OLD_B12[k][1]:.2f}", f"{typ:.2f} / {wst:.2f}",
                 f"{cu_in_old + cu_out_old:.2f}", f"{cu_in_new + cu_out_new:.2f}", f"**{d_typ:.2f} / {d_wst:.2f}**",
                 f"{BOX_TOTAL[k][0]:.1f} / {BOX_TOTAL[k][1]:.1f}", f"{BOX_TOTAL[k][0] - d_typ:.1f} / {BOX_TOTAL[k][1] - d_wst:.1f}"])
table(["Case of `thermal.md`", "Bus (V)", "Switch current (A)", "B12 before, typ / worst (W)", "B12 after (W)", "Starlink copper before, typ (W)", "after (W)",
       "Heat removed from the board, typ / worst (W)", "Box total before (W)", "Box total after (W)"], rows)
k3 = "(iii) typical day, dish 30 W"
t_before, t_after = air_from_heat(BOX_TOTAL[k3][0]), air_from_heat(BOX_TOTAL[k3][0] - saved[k3][0])
P(f"- B12 after = both FETs, sense resistor, link, LM74910 supply current, ladder, sense divider, enable pull-down [calc]. D1201's on-state leakage is not included: no figure at 14.6 V in its sheet (`ss54.md`).")
P(f"- The old Starlink copper included 0.54 W in the 2.2 A output strip (112 mohm round trip). That strip must be redrawn for 6 A; {R_OUT_NEW * 1e3:.1f} mohm is ASSUMED for it. If it were left as drawn it would lose {5.0 ** 2 * 0.1119:.1f} W at 5 A.")
P(f"- **Typical day: about {saved[k3][0]:.1f} W less in the box ({BOX_TOTAL[k3][0]:.1f} to {BOX_TOTAL[k3][0] - saved[k3][0]:.1f} W).** Read on the heat-shed table of `thermal.md` 3.3 (45 C outside, nominal): inside air about {t_before:.0f} C before, about {t_after:.0f} C after. "
  "That table is for the typical-day split of heat; the full model (`thermal.py`) has to be re-run for exact figures, and the boost's lid block and inductor pedestal disappear from it.")
P("- Night and midday at 60 W: 3.0 to 4.2 W less. Those cases are still set by the Pi at 25 W (33 to 44 W in the box) and stay impossible to cool, as `thermal.md` says.")
P(f"- The night case \"60 W from 10.5 V\" no longer exists as an operating point: the dish is off below about {V_FW:.1f} V. At {V_FW:.1f} V the switch current is "
  f"{P_MAX / V_FW:.2f} A and B12 loses {b12_loss(V_FW, 60)[1]:.2f} / {b12_loss(V_FW, 60)[2]:.2f} W.")
P("- Hot parts that go: boost QL (1.8 W at 10.5 V, the part that needed 650 mm2 of copper), QH, L1201, R1212. THM-003 loses one of its three converters. The two 12.0 mm polymers C1234 / C1235 go (MEC-008).")
P(f"- Lead in the box: 0.17 m of 18 AWG at 5 A loses {25 * 2 * wire(18, 0.17, 70) * 1e-3:.2f} W (was 0.08 to 0.12 W for 85 mm of 20 AWG at 2.2 A).")
P("- The dish is still outside the box; its 25 to 60 W is not box heat. It is clipped to the box, which `thermal.md` does not model.")
P("")
P("### 7.2 Idle budget (`idle_budget.md`: night, Pi off, dish off)")
P("")
table(["Item", "Before", "After", "Effect at the battery"], [
    ["LM74910 shutdown current (load disconnect closed, dish off)", "2.5 typ / 5 uA max (p.7)", "same", "none"],
    ["LM5123 behind the open switch", "0 (SL_VIN at 0 V)", "gone", "none"],
    ["ADC clamps D1202, D1203 on the 3.3 V rail", "2 x (2 nA typ, 2 uA bound)", "same (both stay)", "none"],
    ["SL_BOOST_EN pull-down R1220", "0 when low", "gone", "none in idle; 234 / 308 uA less while the dish is on (`idle_budget.md` enable table)"],
    ["TVS at J1201, D1201", "0 V across them when off", "same", "none"],
])
P("- **PWR-010 is not moved by this change.** The idle state had the Starlink path at 0 V already.")
P("- While the dish is on, the board's own draw for B12 falls from the boost's losses to the LM74910's 630 / 750 uA plus the ladder and divider (about 0.6 mA more through the dividers at 14.6 V).")
P("")
P("### 7.3 Derating rows (`derating.md`; not re-run here)")
P("")
i_brk = b_new[2]
table(["Row today", "Becomes"], [
    ["Q1203, Q1204 (three rows), L1201 (two rows), R1212, C1213 (two), C1209 to C1212, C1226 to C1233, C1234 / C1235 (two)", "**removed** (one C12xx 100 V ceramic stays at 15 % continuous, 26 % at the clamp)"],
    ["D1204 -> Q1203, Q1204, U1202 SW: 97 %, **FAIL**", "**removed**"],
    ["D1204 -> U1202 VOUT: 89 %, **FAIL**", "**removed**"],
    ["D1204 stand-off 94 % of 36 V; peak pulse current NOT FOUND", "SMDJ16A: 14.6 V of 16 V stand-off = 91 % (no rule; same as D301); clamp 26.0 V on 40 V FETs = 65 % (V80, PASS); surge level still not defined"],
    ["Q1201, Q1202 VDS, 27.6 V hot clamp of 40 V: 69 %, PASS", "same. Note: on the output side the clamp is now the new TVS, same part, same figure"],
    ["Q1201, Q1202 drain current 7.97 A of 234 A: 3.4 %", f"5.0 A: {5.0 / 234 * 100:.1f} %"],
    ["R1201 at the breaker maximum 14.74 A: 0.435 W, 8.7 % (P50)", f"{i_brk:.2f} A: {i_brk ** 2 * RSENSE:.3f} W, {i_brk ** 2 * RSENSE / 5 * 100:.1f} %; at the fast-trip maximum {f_new[2]:.1f} A: {f_new[2] ** 2 * RSENSE / 5 * 100:.1f} %"],
    ["D1201 SS54 reverse voltage 26 V of 40 V: 65 %", "same"],
    ["D1201 surge 36 A for about 169 us", "under 20 A for microseconds (section 6.2); no pulse rating in the sheet either way"],
    ["JP1201 normal 2.2 A / bypass 7.97 A, 63.5 mW", "one position: 5.0 A, 25 mW of 5 W. Current rating of the strip still NOT FOUND in its sheet"],
    ["J1201 normal 2.2 A of 5.5 A: 40 %, PASS; bypass NOT FOUND", "one row: 5.0 A. Option G: 60 % of the derated 8.4 A (PASS). Option B: 96 % (PASS, no margin). Option A as drawn: 114 % (**FAIL**)"],
    ["D1203 on SL_VOUT_SENSE", "same part; fault current 26 V / 27 k = 1 mA"],
    ["C1206 gate capacitor 100 V", "same: up to 14.6 + 14.5 V"],
])
P("")
P("### 7.4 RISK R-009: current per pack with the dish at battery voltage")
P("")
rows = []
for v in (12.8, V_FW, 12.0, 11.0, 10.5):
    tot = P_MAX / v + P_PI_IN / v
    tot40 = P_AVG_HI / v + P_PI_IN / v
    old = P_OLD_SIZING / 0.9 / v + P_PI_IN / v
    r = [f"{v:.1f}", f"{old:.2f}", f"{tot:.2f}", f"{tot40:.2f}"]
    for kk in ("equal", "no contact spread", "full spread, 0 ohm packs", "full spread, 50 mohm packs"):
        x = tot * SHARE[kk]
        r.append(f"{x:.2f}" + (" **OVER**" if x > PACK_LIMIT else ""))
    r.append(f"{tot:.2f}" + (" **OVER**" if tot > PACK_LIMIT else ""))
    r.append(f"{tot40:.2f}" + (" **OVER**" if tot40 > PACK_LIMIT else ""))
    rows.append(r)
table(["Bank (V)", "Before: boost 66 W at 90 % + Pi 5 A (A)", "Now: dish 60 W + Pi 5 A (A)", "Dish 40 W + Pi 5 A (A)", "Two A packs, equal split", "worst, no contact spread (57 %)",
       "worst, full spread, 0 ohm packs (72 %)", "worst, full spread, 50 mohm packs (58 %)", "One A pack alone, 60 W dish", "One A pack alone, 40 W dish"], rows)
v_one60, v_one40 = (P_MAX + P_PI_IN) / PACK_LIMIT, (P_AVG_HI + P_PI_IN) / PACK_LIMIT
v_two = (P_MAX + P_PI_IN) / (PACK_LIMIT / 0.72)
P(f"- Shares are those of `two_pack_a.md` 2.1. Pi input {P_PI_IN:.1f} W at the bus. Limit {PACK_LIMIT:.0f} A per pack.")
P(f"- **Two A packs, both present: no pack reaches 7 A at any voltage at which the dish may run**, even on the worst split with zero-ohm packs (that needs a bank below {v_two:.1f} V). "
  f"Before, the same corner was over at 9.2 V. The gain comes from two things: no boost loss, and the dish being cut near {V_FW:.1f} V instead of running to 9 V.")
P(f"- **One A pack alone: R-009 stands.** Dish at 60 W with the Pi at 5 A passes 7 A below {v_one60:.1f} V, which is the whole range in which the dish may run. With the dish at its 40 W average it passes 7 A only below {v_one40:.1f} V, so the average case fits and the 60 W peaks do not.")
P("- The board still cannot tell whether one or two A packs are present (`two_pack_a.md` 3.3). Unchanged.")
P("")

# ------------------------------------------------------------------ 8. requirements
P("## 8. Requirement IDs touched (`state/requirements.json`; nothing edited)")
P("")
table(["ID", "How"], [
    ["PWR-008", "30 V rail superseded by D-022. Text not edited; needs the owner's replacement wording (dish fed at bus voltage, 60 W)"],
    ["PWR-019, PWR-020", "boost inductor and 30 V ceramics: no longer apply"],
    ["PWR-032", "its boost part no longer applies; charger and buck parts stand"],
    ["REL-008", "\"boost bypass option\": the bypass is now the only path"],
    ["PWR-009", "the switch stays, default off; the words \"boost input\" no longer fit"],
    ["PWR-021", "stays and gets simpler: no pass-through diode path. Sense divider re-valued"],
    ["PWR-033", "switch current is now the dish's 5 A, not the boost input at 10.5 V"],
    ["PRT-005", "short on the output: breaker and fast-trip levels re-set (section 3); the inductor energy case is gone"],
    ["SNS-009", "IMON re-scaled; SL_VOUT_SENSE re-scaled"],
    ["REL-005", "output TVS changes to a 16 V part"],
    ["REL-006", "one two-pad link in place of the selector"],
    ["REL-009", "force-on for the dish no longer needs a delay (D-016 F9)"],
    ["INT-003, INT-004, CON-004", "header choice and gauge (section 4); mix-up table to redo"],
    ["PWR-031", "worst-case table for this rail to redo"],
    ["THM-001, THM-003, REL-010", "boost FETs and inductor leave the hot-part list; `thermal.py` to re-run"],
    ["REL-002", "derating rows of 7.3"],
    ["MEC-002, MEC-008", "two 12 mm parts and a 6.2 mm inductor leave the board"],
    ["MCU-004, MCU-013, MCU-014, FWH-003", "SL_BOOST_EN and SL_PG are freed; the GPIO map changes"],
    ["PWR-010", "checked: not moved"],
    ["SHO-003, DOC-001, RDB-001", "the \"30 V\" rail LED, bring-up steps and block diagram name a rail that no longer exists"],
    ["PLC-001", "the B12 block shrinks; floorplan input"],
])

# ------------------------------------------------------------------ 9. open
P("## 9. Not on file, open questions, bench tests")
P("")
P("Not on file:")
P("")
for s in (
    "The dish's real minimum operating voltage and the voltage at which it reboots (only the sheet's 12 V; the bench test of `TEDX_DESIGN.md:682` has no result).",
    "What the dish draws below 12 V, its start-up peak current and its length, its input capacitance.",
    "Current rating of the dish's barrel socket, plug and DC cable (PARTS.md section 11 says none is given); contact resistance of the plug.",
    "A discharge curve or state-of-charge table for the LF-H packs; pack internal resistance; cut-off tolerance and delay.",
    "Micro-Fit 3.0 current figures for a 4-circuit housing; Micro-Fit contact resistance; any maker statement on current sharing for Micro-Fit.",
    "Board copper resistance from the bank node to the dish header (no layout).",
    "Lead inductance; the surge level the dish lead must survive.",
    "SS54 leakage at 14.6 V and its forward drop above 20 A.",
    "A tolerance in amps for the LM74910 breaker; its behaviour in the microseconds of a hard short.",
):
    P(f"- {s}")
P("")
P("Open questions for the owner:")
P("")
P("- Q1. Header: Mini-Fit Jr 2-circuit with HCS terminals (the same part as a dock port), or keep the Micro-Fit family? If the docks become soldered leads (D-021 item 3) the sameness goes away.")
P("- Q2. Lead: the dish's own 18 AWG cable cut and crimped, or a made-up lead? Which length: 0.07 m (header under the board) or 0.17 m (header on the lower edge)? Both work; the thresholds above cover 0.17 m.")
P("- Q3. Is 5 A through the dish's barrel socket acceptable to Starlink? No rating is on file. Their own 12 V car cable implies it, but that is not a document in the repo.")
P(f"- Q4. Replacement wording for PWR-008 and the dish-off voltage in SPEC 1.5 (proposed {V_FW:.1f} V at the bank node while the dish is on, until bench tests B1 and B5).")
P("- Q5. Force-on jumper for the dish (REL-009), now that it needs no delay.")
P("")
P("Bench tests (dish, bench supply with current read-out, scope):")
P("")
table(["#", "Test", "Gives"], [
    ["B1", "Dish running and passing traffic from a bench supply through the real lead. Start at 14 V, step down 0.1 V per minute to 9 V, then back up. Record current at each step, the voltage at which it reboots or drops the link, and the voltage at which it starts again. Repeat during boot and during an upload.",
     "the dish minimum for table 5.2; the firmware dish-off threshold; R1208"],
    ["B2", "Same supply at 12.0 V and 12.8 V: current averaged over 10 minutes idle, during upload, and at start-up with snow-melt or heater modes off.", "real average and peak power against 25 to 40 / 60 W"],
    ["B3", "Scope on the lead current at power-on from 12.0 and 14.6 V through the board's switch (or a 2 V/ms ramp): peak, length, and current during the ramp.", "inrush against the breaker; the dish's input capacitance"],
    ["B4", "Short the output at the header with the switch on; capture SL_OUT and the FET gate. Repeat at the end of the lead.", "negative excursion against -1 V; fast-trip action; whether D1201 is enough"],
    ["B5", "Drop from the bank node to the dish plug at 5 A, cold and warm.", "the 0.08 to 0.41 V range of section 5.1"],
    ["B6", "Pi at full load and dish on, one A pack only, bank near 12.5 V: does the pack hold?", "R-009 with one pack"],
    ["B7", "Wing pack plug into the dish header and dish plug into a dock port (if option G is taken).", "the mix-up claims of section 4"],
])

OUT.write_text("\n".join(L) + "\n")
print(f"wrote {OUT} ({len(L)} lines)")
