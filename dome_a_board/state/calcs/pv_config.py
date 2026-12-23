#!/usr/bin/env python3
"""Panel arrangement for the board (D-022 item 2): two in series, two in parallel, or one panel.

Calculation and PROPOSAL only. Writes state/calcs/pv_config.md. Changes nothing else.
Every input names the repo file it comes from. ASSUMED = not on file, carried with a range.
Run: .venv/bin/python state/calcs/pv_config.py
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


# ------------------------------------------------------------------ panel figures on file (two sets that disagree)
# Set A: DECISIONS.md D-004 / SPEC.md 1.1 / ~/dome/dome_a_board/design/prompt.md:258-259: two 100 W "12 V" panels in series,
#        string Vmp ~36 V, Imp ~5.5 A, Voc ~44 V, design limit Voc 46 V, Isc ~6 A. Per panel = half the string voltage.
# Set B: ~/dome/dome_cad/bom/bom.json:1624: "Solar panel 50-65 W, Voc <= 22 V" (one panel, with a 5 A Genasun GV-5).
#        Vmp, Imp, Isc NOT on file: taken from set A's ratios (ASSUMED).
A = dict(name="A: 100 W panel (D-004, SPEC 1.1)", p=(99.0, 99.0), vmp=18.0, voc=22.0, voc_lim=23.0, imp=(5.5, 5.5), isc=(6.0, 6.0))
B = dict(name="B: 50 to 65 W panel (bom.json:1624)", p=(50.0, 65.0), vmp=18.0, voc=22.0, voc_lim=22.0,
         imp=(50.0 / 18.0, 65.0 / 18.0), isc=(50.0 / 18.0 * 6.0 / 5.5, 65.0 / 18.0 * 6.0 / 5.5))
ARR = (("(i) two in series", 2, 1), ("(ii) two in parallel", 1, 2), ("(iii) one panel", 1, 1))   # (name, series count, parallel count)

# Cold Voc: same method and constants as state/calcs/pv_cold_voc.py
TEMPCO_VOC = -0.0035
T_COLD = {"Salonga, cool dawn": 15.0, "Dallas burn-in, cold dawn": -10.0}
# Hot Vmp: NOT on file. ASSUMED coefficient range for Vmp and hot cell temperature range.
TEMPCO_VMP = (-0.0035, -0.0045)
T_HOT = (60.0, 75.0)

# Charger and battery
V_ABS_BOARD = 14.4     # V, top of PWR-002 (14.2 to 14.4 V)
V_ABS_PACK = 14.6      # V, pack CC/CV figure (two_pack_a.md section 0), the brief's "14.6 V absorb"
V_HOLD = 13.5          # V, hold level (charger_bq25756.md section 1)
I_OUT_MAX = 8.0        # A, PWR-003 (8.44 A worst, charger_bq25756.md section 2)
ILIM = (6.62, 6.97, 7.32)   # A, charger_bq25756.md section 3 (RILIM 2.87 k)
BQ_ABS, BQ_REC = 85.0, 70.0  # V, bq25756.md section 3 (p.6) and section 4 (p.7)
VREF_ACUV = (1.095, 1.100, 1.106)   # bq25756.md 5.5 (p.8)
VREF_ACOV = (1.184, 1.200, 1.206)
VDPM = (1.198, 1.210, 1.222)        # p.10
RDS_100 = (7.7e-3, 8.5e-3)   # ohm at 4.5 V typ / max, BSC070N10LS5 (thermal.md section 1, FET p.4)
RDS_100_10V = 7.0e-3         # ohm max at 10 V (pv_input.md section 1)
HOT = 1.65                   # x at 125 C (pv_input.md section 1, p.8)
DCR = 16.5e-3                # ohm max, SRP1265A-100M (thermal.md section 1)
R_SNS = 5e-3                 # RAC_SNS and RBAT_SNS
R_FUSE = (5.6e-3, 7.2e-3)    # 0451010.MRL cold / hot ASSUMED (thermal.md section 2)
R_CONTACT = 10e-3            # per contact, Molex PS-5556 p.10 (connectors.md 1.3)

# TVS rows: refs/datasheets/txt/5.0smdj_brightking.txt lines 118 to 163 (datasheet p.3): VRWM, VBR min, VBR max, VC, IPP
TVS = {"28CA": (28.0, 31.10, 34.40, 45.4, 110.0), "30CA": (30.0, 33.30, 36.80, 48.4, 103.0), "33CA": (33.0, 36.70, 40.60, 53.3, 93.9),
       "36CA": (36.0, 40.00, 44.20, 58.1, 86.1), "51CA": (51.0, 56.70, 62.70, 82.4, 60.7), "54CA": (54.0, 60.00, 66.30, 87.1, 57.5),
       "58CA": (58.0, 64.40, 71.20, 93.6, 53.5)}
VBR_TC = 0.001   # per C, Littelfuse figure ASSUMED for Brightking (pv_input.md open item 3)

RHO20, ALPHA = 1.724e-8, 0.00393
AWG = {10: 5.261e-6, 12: 3.309e-6, 14: 2.081e-6, 16: 1.309e-6}


def wire(awg, length, t=20.0):
    return RHO20 * (1 + ALPHA * (t - 20)) * length / AWG[awg]


def cold(voc25, t):
    return voc25 * (1 + TEMPCO_VOC * (t - 25.0))


def design_cold(voc25):
    worst = max(cold(voc25, t) for t in T_COLD.values())
    return worst, float(int(worst) + 1)


def vmp_hot(vmp25):
    mild = vmp25 * (1 + TEMPCO_VMP[0] * (T_HOT[0] - 25))
    worst = vmp25 * (1 + TEMPCO_VMP[1] * (T_HOT[1] - 25))
    return mild, worst


def need_at_connector(vb, iout, iin):
    """lowest connector voltage at which the converter can still buck (duty near 1), hot resistances, no cable"""
    out_side = iout * (R_SNS + DCR + 2 * RDS_100[1] * HOT)          # RBAT_SNS, inductor, Q3 (always on), Q1
    in_side = iin * (R_SNS + RDS_100_10V * HOT + R_FUSE[1] + 2 * R_CONTACT)   # RAC_SNS, reverse FET, fuse, two contacts
    return vb + out_side + in_side


def divider(r1, r2, r3, tol):
    tot_lo = (r1 * (1 - tol) + r2 * (1 + tol) + r3 * (1 + tol))
    tot_hi = (r1 * (1 + tol) + r2 * (1 - tol) + r3 * (1 - tol))
    acov = (VREF_ACOV[0] * tot_lo / (r3 * (1 + tol)), VREF_ACOV[1] * (r1 + r2 + r3) / r3, VREF_ACOV[2] * tot_hi / (r3 * (1 - tol)))
    acuv = (VREF_ACUV[0] * tot_lo / ((r2 + r3) * (1 + tol)), VREF_ACUV[1] * (r1 + r2 + r3) / (r2 + r3), VREF_ACUV[2] * tot_hi / ((r2 + r3) * (1 - tol)))
    dpm = (VDPM[0] * tot_lo / ((r2 + r3) * (1 + tol)), VDPM[1] * (r1 + r2 + r3) / (r2 + r3), VDPM[2] * tot_hi / ((r2 + r3) * (1 - tol)))
    return acov, acuv, dpm


# ================================================================== document
P("# Panel arrangement for the board: series, parallel or one panel (calculation and proposal only)")
P("")
P("Generated by `state/calcs/pv_config.py`. Do not edit by hand. New file, 30 Nov 2026. **Nothing is applied:** no intent file, netlist, SPEC, requirement or placement file is changed. "
  "[calc] = arithmetic in the script. ASSUMED = not on file, carried with a range. Nothing is measured.")
P("")
P("Decision this follows: `state/DECISIONS.md` D-022 item 2 (\"two 100 W panels in series, but that can be adjusted depending on what is best for the board\").")
P("")
P("## 0. Panel figures on file: two sets that disagree")
P("")
table(["", "Set A", "Set B"], [
    ["Where", "`state/DECISIONS.md` D-004; `state/SPEC.md` 1.1; `~/dome/dome_a_board/design/prompt.md:258-259`; mega prompt line 80", "`~/dome/dome_cad/bom/bom.json:1624` (list \"after_tedx\", next to a 5 A Genasun GV-5); line 1632 lists the Renogy panels as \"not used in Dome\""],
    ["What it says", "two 100 W \"12 V\" panels in series: string Vmp about 36 V, Imp about 5.5 A, Voc about 44 V, Isc about 6 A. Design limit Voc 46 V (approved)", "\"Solar panel 50-65 W, Voc <= 22 V\": one panel"],
    ["Per panel, used here", "Vmp 18 V, Voc 22 V (limit 23 V), Imp 5.5 A, Isc 6 A, 99 W [calc: half the string voltage]", "Voc 22 V; 50 to 65 W. **Vmp, Imp, Isc not on file**: ASSUMED Vmp 18 V, Imp 2.8 to 3.6 A [calc: P / 18 V], Isc 3.0 to 3.9 A [calc: set A's Isc / Imp ratio]"],
    ["Model number, datasheet, temperature coefficients", "**not on file** (RISKS R-002)", "**not on file**"],
])
P("- Both sets are the same voltage class (a \"12 V\" panel, Voc about 22 V). They differ in power and current. So the voltage results below hold for both; the current results are given for both.")
P("- Every voltage in this file moves if the real panel is not a 36-cell part. The panel datasheet is the first open question.")
P("")

# ------------------------------------------------------------------ 1. arrangements
P("## 1. The three arrangements: voltage and current at the board")
P("")
P(f"Cold open-circuit voltage: same method and constants as `pv_cold_voc.md`: Voc(T) = Voc(25) x (1 - 0.35 %/C x (T - 25)), coefficient ASSUMED, coldest case -10 C (Dallas burn-in), rounded up to the next volt. "
  f"Hot Vmp: **no figure on file**. ASSUMED coefficient {TEMPCO_VMP[0] * 100:.2f} to {TEMPCO_VMP[1] * 100:.2f} %/C and hot cell temperature {T_HOT[0]:.0f} to {T_HOT[1]:.0f} C (air 35 to 45 C plus 25 to 30 C of rise).")
P("")
rows = []
RES = {}
for S in (A, B):
    for name, ns, npar in ARR:
        w, d = design_cold(S["voc_lim"] * ns)
        sal = cold(S["voc_lim"] * ns, 15.0)
        hm, hw = vmp_hot(S["vmp"] * ns)
        imp = (S["imp"][0] * npar, S["imp"][1] * npar)
        isc = (S["isc"][0] * npar, S["isc"][1] * npar)
        pw = (S["p"][0] * ns * npar, S["p"][1] * ns * npar)
        RES[(S["name"][0], name)] = dict(cold=d, cold_raw=w, vmp=S["vmp"] * ns, hot=(hm, hw), imp=imp, isc=isc, p=pw)
        f2 = lambda t: f"{t[0]:.1f}" if abs(t[0] - t[1]) < 0.05 else f"{t[0]:.1f} to {t[1]:.1f}"
        rows.append([S["name"][0], name, f"{S['voc_lim'] * ns:.0f}", f"{sal:.1f}", f"{w:.2f}", f"**{d:.0f}**", f"{S['vmp'] * ns:.0f}", f"{hm:.1f} to {hw:.1f}",
                     f2(imp), f"**{f2(isc)}**", f"{pw[0]:.0f}" if pw[0] == pw[1] else f"{pw[0]:.0f} to {pw[1]:.0f}"])
table(["Set", "Arrangement", "Voc limit at 25 C (V)", "Cold Voc, 15 C (V)", "Cold Voc, -10 C (V)", "Design cold Voc (V)", "Vmp at 25 C (V)", "Vmp hot, ASSUMED range (V)", "Imp (A)", "Isc = maximum input current (A)", "Panel power (W)"], rows)
P("- Series: 52 V cold, as `pv_cold_voc.md`. Parallel and one panel: 26 V cold with set A's 23 V limit (25 V with set B's 22 V).")
P("- Parallel doubles the current: 12 A short-circuit for set A. One panel has today's current at half today's voltage.")
P(f"- The charger cannot use more than about {I_OUT_MAX * V_ABS_BOARD / 0.95:.0f} W at its input (8 A x 14.4 V at about 95 %, `thermal.md` section 1; `charger_bq25756.md` 7.3 gives 114 W out against a 198 W array). Two 100 W panels are oversized for it in full sun in any arrangement.")
P("")

# ------------------------------------------------------------------ 2. buck or buck-boost
P("## 2. Does the BQ25756 only ever buck, or must it also boost?")
P("")
P("Datasheet facts (`state/datasheets/bq25756.md`): input 4.2 to 70 V recommended, 85 V absolute maximum (sections 3 and 4, p.6, p.7). It is a four-switch buck-boost charger: the same FETs and inductor serve both modes. "
  "The boost equations and the boost-mode stability note are in section 8.3 (p.61 to p.65); in boost mode the high-side FET is forced on 225 ns each cycle (p.21). "
  "**No efficiency data exists for a 12.8 V battery in either mode** (section 10, p.15).")
P("")
P("Lowest voltage at the PV connector at which the converter can still work as a pure buck = battery-node voltage + drops in the two sense resistors, inductor, Q3 (always on), Q1, reverse FET, fuse and two contacts, at hot resistances [calc]. The buck's maximum duty is not on file, so this is a floor.")
P("")
rows = []
NEED = {}
for vb, lab in ((V_HOLD, "13.5 V hold"), (V_ABS_BOARD, "14.4 V absorb (PWR-002)"), (V_ABS_PACK, "14.6 V (pack CC/CV figure)")):
    for io in (3.0, 8.0):
        n = need_at_connector(vb, io, min(io, ILIM[2]))
        NEED[(vb, io)] = n
        rows.append([lab, f"{io:.0f}", f"{n - vb:.2f}", f"**{n:.2f}**"])
table(["Battery node", "Charge current (A)", "Drops (V)", "Connector voltage needed to stay in buck (V)"], rows)
CAB = (5.0, 12)   # m, AWG: the cable case used in the headroom table
rows = []
HEAD = {}
for name, ns, npar in ARR:
    r = RES[("A", name)]
    i_cab = min(r["imp"][1], ILIM[2])
    drop = i_cab * 2 * wire(CAB[1], CAB[0], 45.0)
    need = NEED[(V_ABS_BOARD, 8.0)]
    need_h = NEED[(V_HOLD, 8.0)]
    h25 = r["vmp"] - drop - need
    hm, hw = r["hot"][0] - drop - need, r["hot"][1] - drop - need
    hm_h, hw_h = r["hot"][0] - drop - need_h, r["hot"][1] - drop - need_h
    HEAD[name] = (hm, hw, hm_h, hw_h)
    verdict = "buck only, always" if hw > 0 else ("buck when cool; **boost region when hot**" if h25 > 0 else "boost region")
    rows.append([name, f"{r['vmp']:.0f}", f"{r['hot'][0]:.1f} to {r['hot'][1]:.1f}", f"{drop:.2f} at {i_cab:.1f} A", f"{h25:+.1f}", f"{hm:+.1f} to {hw:+.1f}", f"{hm_h:+.1f} to {hw_h:+.1f}", verdict])
table(["Arrangement (set A)", "Vmp 25 C (V)", "Vmp hot (V)", f"Cable drop, {CAB[0]:.0f} m of {CAB[1]} AWG (ASSUMED) (V)", f"Headroom over {NEED[(V_ABS_BOARD, 8.0)]:.2f} V at 25 C (V)",
       "Headroom hot, absorbing at 14.4 V, 8 A (V)", "Headroom hot, at the 13.5 V hold level, 8 A (V)", "Result"], rows)
P("- **Series: the converter only ever bucks in normal sun.** Even hot, the string sits 12 V or more above the battery. It nears the battery only when one panel is fully shaded and bypassed (string Vmp about 15 to 18 V, `charger_bq25756.md` section 4).")
P("- **Parallel or one panel: the converter works in the buck-boost / boost region whenever the panels are hot**, and at the end of charge in most conditions. A negative headroom means the panel's best point is below what a buck needs. The part is made for this; no component changes. What changes is that boost-mode behaviour (stability table 7-4, p.64, p.65; efficiency) stops being a corner and becomes daily operation, with no datasheet figures for a 12.8 V battery. Bench item.")
P("- Set B panels: same voltages, so the same answer.")
P("- In boost mode the inductor carries the input current, which the input limit caps at 7.3 A (`charger_bq25756.md` section 6): inside the inductor rows already calculated.")
P("")

# ------------------------------------------------------------------ 3. input window and MPPT
P("## 3. Input window (ACUV / ACOV divider) and MPPT range")
P("")
P("Equations (1) and (2) of the datasheet (bq25756.md 5.5, p.20). Reference spreads p.8, input-regulation level 1.21 V at the ACUV pin (p.10). "
  "MPPT is a full sweep from the open-circuit voltage down to VAC_DPM (4.2 to 65 V in 20 mV steps, p.40); it is off at power-up (p.45). "
  "The input voltage limit is the higher of VAC_DPM and the ACUV-pin level (p.29); whether the pin level also floors the sweep is not stated (bq25756.md concern 9).")
P("")
SER = divider(1e6, 63.4e3, 24.6e3, 0.001)
PAR_R = (1e6, 66.5e3, 45.3e3)
PAR = divider(*PAR_R, 0.01)
table(["", "Series (as in B01 today, calc 4b)", "Parallel or one panel (PROPOSAL)"], [
    ["Window the ACOV level must fit in", "above 52 V cold Voc, below the 54 V TVS stand-off: **2 V wide**", "above 26 V cold Voc, below a 33 V TVS stand-off: **7 V wide**"],
    ["R107 / R108 / R109", "1 M / 63.4 k / 24.6 k, **0.1 %** (E192)", f"1 M / {PAR_R[1] / 1e3:.1f} k / {PAR_R[2] / 1e3:.1f} k, **1 %** (E96)"],
    ["ACOV, min / typ / max (V)", f"{SER[0][0]:.2f} / {SER[0][1]:.2f} / {SER[0][2]:.2f}", f"{PAR[0][0]:.2f} / {PAR[0][1]:.2f} / {PAR[0][2]:.2f}"],
    ["Margin over cold Voc / under the stand-off (V)", f"{SER[0][0] - 51.64:.2f} / {54 - SER[0][2]:.2f}", f"{PAR[0][0] - 26.0:.2f} / {33 - PAR[0][2]:.2f}"],
    ["ACUV, charging stops below (V)", f"{SER[1][0]:.2f} / {SER[1][1]:.2f} / {SER[1][2]:.2f}", f"{PAR[1][0]:.2f} / {PAR[1][1]:.2f} / {PAR[1][2]:.2f}"],
    ["Input-regulation floor with no firmware (V)", f"{SER[2][0]:.2f} / {SER[2][1]:.2f} / {SER[2][2]:.2f}", f"{PAR[2][0]:.2f} / {PAR[2][1]:.2f} / {PAR[2][2]:.2f}"],
    ["That floor against the panel's best point", "15 V against 36 V: the fallback harvest is \"roughly 40 % of full\" (`charger_bq25756.md` section 4)", f"{PAR[2][1]:.1f} V against 14 to 18 V: about {PAR[2][1] / 18.0 * 100:.0f} to {min(100, PAR[2][1] / 14.0 * 100):.0f} % of full [calc: floor / Vmp, current taken as flat below Vmp]"],
    ["MPPT register settings", "sweep 52 V down to the floor", "sweep 26 V down to the floor: the register range covers both; firmware numbers change, hardware does not"],
])
P("- **The ACUV level must move for parallel.** Today's floor (15 V) would sit above a hot panel's best point (14 to 16 V, less cable drop) and hold the panel off its peak, with or without firmware, because the limit is the higher of the register and the pin. The proposal puts the floor near 12 V.")
P("- A floor below the battery voltage is allowed: the converter boosts. The charger's own minimum is 4.2 V (p.7, p.8).")
P("- Series keeps a 0.5 V margin between the coldest Voc and the ACOV minimum and needs 0.1 % resistors (`charger_bq25756.md` 4b). Parallel has more than 2 V each side with 1 % parts.")
P("")

# ------------------------------------------------------------------ 4. TVS and D-011
P("## 4. Input TVS: does a lower panel voltage solve the D-011 conflict?")
P("")
P("D-011: the SPEC wants stand-off >= 1.1 x cold Voc and clamp <= the charger's 85 V. At 52 V no real part does both; the 54 V part was proposed with a 1.05 margin and three exceptions (`pv_input.md` section 2). "
  "Rows below are the Brightking 5.0SMDJ table (`refs/datasheets/txt/5.0smdj_brightking.txt` lines 118 to 163, datasheet p.3). Breakdown at -10 C uses 0.1 %/C (ASSUMED, as `pv_input.md`).")
P("")
rows = []
for part, vc_cold, raw in (("54CA", 52.0, 51.64), ("58CA", 52.0, 51.64), ("28CA", 26.0, 25.82), ("30CA", 26.0, 25.82), ("33CA", 26.0, 25.82), ("36CA", 26.0, 25.82)):
    vr, bmin, bmax, vc, ipp = TVS[part]
    ok1 = vr >= 1.1 * vc_cold
    bcold = bmin * (1 - VBR_TC * 35)
    fet_need = 1.25 * (vc_cold + vc)
    rows.append([f"5.0SMDJ{part}", f"{vc_cold:.0f}", f"{vr:.0f}", f"{vr / raw:.2f}" + (" yes" if ok1 else " **NO**"), f"{bcold:.1f}", f"{bmax:.1f}", f"{vc:.1f} at {ipp:.1f} A",
                 f"{vc / BQ_ABS * 100:.0f} %" + (" **OVER**" if vc > BQ_ABS else ""), "yes" if vc <= 0.8 * BQ_ABS else "**NO**", f"{vc:.0f} %" + ("" if vc <= 80 else " **over 80**"),
                 f"{fet_need:.0f}" + (" yes" if fet_need <= 100 else " **NO**")])
table(["Part (bidirectional, 5 kW)", "Cold Voc (V)", "Stand-off (V)", "Stand-off / cold Voc (unrounded); >= 1.1 x the design figure?", "Breakdown min at -10 C (V)", "Breakdown max, 25 C (V)", "Clamp at full pulse",
       "Clamp of the 85 V abs max", "Clamp inside 80 % of 85 V (68 V)?", "Clamp of the 100 V parts", "PWR-016 as worded: FET rating needed (V); met by 100 V?"], rows)
P("- **Yes. At 26 V the conflict is gone.** The 33 V part stands off 1.28 x the cold Voc (rule 1.1), clamps at 53.3 V = 63 % of the charger's absolute maximum, inside the 80 % line, and puts 53 % on the 100 V parts. None of D-011's three exceptions is needed.")
P("- PWR-016 as worded (FET rating >= 1.25 x (cold Voc + clamp)) asks for 174 V in series, which nothing can meet. In parallel it asks for 99 V with the 33 V part or 93 V with the 30 V part: the present 100 V FETs pass.")
P("- 33 V is proposed over 30 V because the real panel's Voc is not on file: the 33 V part keeps the 1.1 rule up to a cold Voc of 30.0 V (a panel of 26.7 V at 25 C). The 30 V part gives 6 V more room under PWR-016 and is the choice if the panel datasheet confirms 22 V. Stock of either: not on file.")
P("- Series stays as `pv_input.md` has it: margin 1.05, clamp 87.1 V at the full pulse (over 85 V above 52 A), exceptions to be signed.")
P("- **New hazard with a 33 V input: wiring the two panels in series by mistake.** 44 to 52 V is above the part's breakdown (36.7 to 40.6 V). The TVS would conduct the string's 6 A at about 40 V, some 240 W against its 6.5 W steady rating (5.0smdj54ca.md section 3, same series), and fail. The 10 A fuse never opens on 6 A. A series-rated board accepts all three arrangements; a parallel-rated board does not accept series. Label at the bulkhead and in the install notes.")
P("")

# ------------------------------------------------------------------ 5. input-side part ratings
P("## 5. Input-side parts: what could drop in rating")
P("")
P("### 5.1 Input capacitors")
P("")
P("TI's minimum: 80 uF on the input \"after derating\" (bq25756.md section 4, p.7; p.65). Today: seven 100SXV15M (100 V, 15 uF, 12.0 mm tall) = 84 uF at -20 %, plus four 4.7 uF 100 V ceramics at the FETs "
  "(`state/intent/B01_charger.yaml:126` to `:138`; `bulk_caps.md` A1). `shrink_options.md` section 1 row 4: these polymers are 34 % of the charger's courtyard (788 mm2).")
P("")
rows = []
CAPS = [("7 x 100SXV15M (today)", 100.0, "84 uF at -20 %", "1059", "12.0 mm; 788 mm2 courtyard"),
        ("4 x 80SXV27MX", 80.0, "86.4 uF at -20 %", "**297** (under the 500 floor)", "8.0 mm"),
        ("63SXV parts", 63.0, "not worked: size not on file", "**357 / 111**", "not on file"),
        ("3 x 35SVPF39M", 35.0, "93.6 uF at -20 %", "1006", "6.9 mm; saves 725 mm2 [scaled] (`shrink_options.md` 1d)")]
for nm, vr, cap, stock, size in CAPS:
    cells = []
    for vcold, vclamp in ((52.0, 87.1), (26.0, 53.3)):
        s1, s2 = vcold / vr * 100, vclamp / vr * 100
        cells.append(f"{s1:.0f} % / {s2:.0f} %" + (" **over the rating**" if s2 > 100 else (" (over 80)" if s2 > 80 or s1 > 80 else "")))
    rows.append([nm, f"{vr:.0f}", cap, cells[0], cells[1], stock, size])
table(["Bulk option (`bulk_caps.md` A1, B1)", "Rating (V)", "Capacitance", "Series: cold Voc / 87.1 V clamp, of rating", "Parallel or one: cold Voc / 53.3 V clamp, of rating", "JLC stock (2026-11-28)", "Height, area"], rows)
P("- **Under the project's rules the input capacitors do not change.** A TVS clamps at about 1.6 x its stand-off, so even a 26 V panel puts 48 to 53 V on the input in a surge. A 35 V polymer would be at 152 % of its rating there, and no surge-voltage rating for these parts is on file (`bulk_caps.md` NOT FOUND). The parts that would fit (63 V or 80 V polymers) are under the 500-piece stock floor.")
P("- What parallel does give: the same seven parts sit at 26 % steady and 53 % in a surge, instead of 52 % and 87 %.")
P("- Ceramics on the PV side (C108 to C114, C116, C117; 100 V): 52 % steady in series, two points over the 50 % rule, a logged exception. 26 % in parallel: the exception goes. Their capacitance under bias rises (about -64 % at 52 V; the 26 V point is not on the curve readings on file, -52 % at 40 V is the nearest, `bulk_caps.md` A2).")
P("- Lever 1d of `shrink_options.md` (three 35 V polymers, 725 mm2, all 12 mm parts off the charger) is open only if the owner accepts a polymer above its rating during a surge, or a part with a surge rating is found. Not proposed.")
P("")
P("### 5.2 Other input-side parts")
P("")
iq_par = ILIM[2]
table(["Part", "Series (today)", "Parallel", "One panel", "Could it drop?"], [
    ["Charger FETs Q101 to Q104, BSC070N10LS5, 100 V", "52 V steady; 87.1 V clamp = 87 % (exception)", "26 V; 53.3 V clamp = 53 %", "same as parallel",
     "**No.** 60 V parts on file (BSC014N06NS, NTMFS5C670NL) would be at 89 % in a surge. An 80 V FET is not on file. Stay at 100 V and gain the margin"],
    ["Reverse-polarity FET Q201, same part", f"6 A: {36 * RDS_100_10V:.2f} / {36 * RDS_100_10V * HOT:.2f} W (`pv_input.md` section 3)",
     f"at the 7.3 A input limit: {iq_par ** 2 * RDS_100_10V:.2f} / {iq_par ** 2 * RDS_100_10V * HOT:.2f} W; at 12 A if the limit were raised: {144 * RDS_100_10V:.2f} / {144 * RDS_100_10V * HOT:.2f} W", "as series", "No. Same part, one BOM line"],
    ["RAC_SNS R101, 5 mohm 1 W", "7.3 A: 0.27 W (27 %)", f"7.3 A: 0.27 W if the limit stays; 12 A: {144 * R_SNS:.2f} W (72 %, over the 50 % rule)", "as series", "No change if the input limit stays at 7 A"],
    ["Input limit R117 (ILIM)", "2.87 k: 6.62 / 6.97 / 7.32 A, above the 6 A Isc", "**keep 2.87 k**: the charger then takes at most 7.3 A of the 11 A the pair can give", "keep", "see section 6"],
    ["PV fuse F201, 0451010.MRL 10 A 125 V", "52 V = 42 % of 125 V. A 58 V MINI blade fails the 80 % voltage rule (connectors.md concern 14)", "26 V = 21 %. A 58 V MINI blade (0997 series) would be at 45 %: a field-replaceable PV fuse becomes possible", "same as parallel", "Optional, not proposed (fuse height, connectors.md concern 12)"],
    ["Always-on regulator LM5163 (100 V)", "OR node clamped to 75 to 80 V = 78 % at 60 C (`always_on.md` section 1)", "node follows the 53.3 V main clamp or lower: 53 %", "same as parallel",
     "**No.** The SPEC's TPS62933 is 32 V absolute maximum, 30 V recommended (`tps62933.md` p.5): a 26 V cold Voc is 87 % of 30 V and the 53 V clamp is far over. LM5163 stays; its 47 ohm + small TVS could be dropped only after a re-run of `always_on.md`"],
    ["Always-on input ceramics, 3 x 2.2 uF 100 V", "52 % steady (exception)", "26 %", "26 %", "exception goes"],
    ["Bootstrap diodes, Schottky footprints, snubbers (100 V)", "as the FETs", "as the FETs", "as the FETs", "no change"],
    ["Buck-side inductor L101, sense R102, output capacitors", "set by 8 A and 14.6 V", "same", "same", "no: battery side"],
    ["PV net clearance (PRT-016: IPC-2221 for 60 V)", "52 V working", "26 V working", "26 V", "rule can stay; margin grows"],
])

# ------------------------------------------------------------------ 6. connector, fuse
P("## 6. PV connector and fuse against the higher current of parallel")
P("")
P("D-014: Mini-Fit Jr 2x3 (39-30-1060), two circuits used, HCS terminals on 16 AWG: 10 A per circuit in a 2x3 housing, 8 A at 80 % (`B02_pv_input.yaml` J201). Fuse 10 A.")
P("")
rows = []
for name, ns, npar in ARR:
    for S in (A, B):
        r = RES[(S["name"][0], name)]
        i_run = min(r["isc"][1], ILIM[2])
        i_fault = r["isc"][1]
        rows.append([name, S["name"][0], f"{r['isc'][0]:.1f}" if r["isc"][0] == r["isc"][1] else f"{r['isc'][0]:.1f} to {r['isc'][1]:.1f}", f"{i_run:.1f}",
                     f"{i_run / 8.0 * 100:.0f} %" + ("" if i_run <= 8.0 else " **OVER**"), f"{i_fault / 10.0 * 100:.0f} %" + ("" if i_fault <= 10.0 else " **over the full figure**"),
                     f"{i_fault / 10.0 * 100:.0f} %"])
table(["Arrangement", "Set", "Panel Isc (A)", "Most the charger draws, input limit kept at 7 A (A)", "Running current of the derated 8 A", "Shorted board input (failed TVS): Isc of the connector's 10 A", "Same, of the 10 A fuse"], rows)
P("- **With the input limit left at 7 A, nothing changes in normal running for any arrangement:** at most 7.3 A against the derated 8 A (92 %), the bound D-014 already uses. The pair of 100 W panels is simply not used above 7.3 A.")
P(f"- What that costs in harvest: at 7.3 A the panels sit at or above their Vmp, so the input power is at least 7.3 A x Vmp = {7.32 * 18:.0f} W cool and {7.32 * vmp_hot(18)[1]:.0f} to {7.32 * vmp_hot(18)[0]:.0f} W hot [calc], against the {I_OUT_MAX * V_ABS_BOARD / 0.95:.0f} W the charger can use at 8 A out. So the limit bites only with hot panels in full sun while the board asks for all 8 A: up to about {max(0, (1 - 7.32 * vmp_hot(18)[1] / (I_OUT_MAX * V_ABS_BOARD / 0.95)) * 100):.0f} % of that peak.")
P("- **Fault case, parallel, set A:** a shorted board input lets 12 A flow: 120 % of the connector's full figure and of the fuse rating. The 451 fuse is only specified to hold 100 % for 4 h and to open at 200 % within 5 s (connectors.md 10.3); at 120 % it may not open. In series the same fault is 6 A, which the fuse also never opens (connectors.md concern 15), but it is inside the connector's rating.")
P("- Ways out if the full 11 A is wanted or the fault case must be inside ratings: (a) bring each panel in on its own circuit pair of the same 2x3 header and its own fuse (6 A each; four leads, four bulkhead contacts); "
  "(b) Mega-Fit on 14 AWG (21 A, 16.8 A derated) which is 1.18 mm too tall mated (connectors.md slot 3.2); (c) Mini-Fit 2-circuit HCS 16 AWG (12.5 A, 10 A derated), the same part as a dock header. A 12 A or 15 A 451-series fuse is on file at 65 V (`refs/datasheets/txt/littelfuse_451_453.txt` lines 129, 130). None is proposed: the 7 A limit makes them unnecessary for running.")
P("- Set B panels in parallel: 6.1 to 7.9 A short-circuit, inside the connector's full figure.")
P("- One panel: 6 A at most. Connector, fuse, sense resistor and FET loss exactly as today.")
P("")

# ------------------------------------------------------------------ 7. cable
P("## 7. Cable loss from the panels to the box")
P("")
P("Lead length 3 to 10 m (the brief). **The cable gauge is not on file**; a \"10 AWG extension\" is on the old SPARROW list (`bom.json:1632`). 10, 12 and 14 AWG shown, copper at 45 C, both conductors [calc]. The last 0.1 to 0.2 m inside the box is 16 AWG (D-014) and is not counted.")
P("")
rows = []
CASES = (("(i) series, at the panel's best point", 5.5, 36.0), ("(i) series, at the charger's 121 W", 121.0 / 36.0, 36.0), ("(ii) parallel, at the panels' best point (limit raised)", 11.0, 18.0),
         ("(ii) parallel, input limit kept at 7.3 A", 7.32, 18.0), ("(iii) one panel", 5.5, 18.0))
for nm, i, v in CASES:
    for ln in (3.0, 10.0):
        cells = []
        for g in (10, 12, 14):
            r = 2 * wire(g, ln, 45.0)
            cells.append(f"{i * r:.2f} V, {i * r / v * 100:.1f} %, {i * i * r:.1f} W")
        rows.append([nm, f"{i:.1f}", f"{ln:.0f}"] + cells)
table(["Case (set A)", "Current (A)", "Length (m)", "10 AWG: drop, share of Vmp, loss", "12 AWG", "14 AWG"], rows)
c14 = 2 * wire(14, 10.0, 45.0)
c10 = 2 * wire(10, 10.0, 45.0)
P(f"- For the same power, parallel loses four times the watts and four times the share of voltage. At 10 m of 14 AWG and 11 A it is {11 * c14:.1f} V, more than a tenth of the panel voltage, and every volt lost pushes the converter further into its boost region (section 2).")
P(f"- With 10 AWG the parallel pair loses {7.32 * c10:.1f} V and about {7.32 ** 2 * c10:.0f} W at 7.3 A over 10 m: acceptable. So parallel sets a cable requirement that series does not: 10 AWG for long runs, or the box close to the panels.")
P("- The combiner (a Y at the tree, or two cables to the box) is extra hardware outside the board. Not on file.")
P("")

# ------------------------------------------------------------------ 8. efficiency
P("## 8. Charger loss and heat")
P("")
P("`thermal.md` section 1 has loss budgets at four points, built from the datasheet's equations (18) to (34). Two of them stand for the two voltage classes at the same 8 A output:")
P("")
table(["Item (typ / worst)", "Point (a): 36 V in, 8 A out", "Point (c): 18 V in, 8 A out", "Difference"], [
    ["Q1 total (W)", "1.75 / 2.69", "1.39 / 1.95", "-0.36 / -0.74: Q1 was the marginal part at 8 A"],
    ["Q2 total (W)", "0.79 / 1.05", "0.42 / 0.58", "-0.37 / -0.47"],
    ["Inductor (W)", "1.40 / 2.14", "1.14 / 1.56", "-0.26 / -0.58 (less ripple)"],
    ["BQ25756 (W)", "0.35 / 1.03", "0.17 / 0.51", "-0.18 / -0.52 (REGN drop falls with input voltage)"],
    ["RAC_SNS + reverse FET + fuse + connector (W)", "0.26 / 0.35", "1.01 / 1.40", "+0.75 / +1.05 (double the input current)"],
    ["**Charger block total (W)**", "**5.81 / 8.82**", "**5.39 / 7.52**", "**-0.42 / -1.30**"],
    ["Efficiency, connector to bus", "94.9 % / 92.5 %", "95.2 % / 93.5 %", "+0.3 / +1.0 points"],
    ["Input current (A)", "3.16 / 3.24", "6.30 / 6.42", ""],
])
P("- So at 18 V in and still bucking, the block runs slightly cooler than at 36 V, and the heat moves from the switching FETs to the input path. `thermal.md` itself calls every row an estimate.")
P("- **There is no loss point on file for the boost region** (input below the battery), which is where a hot parallel array works. Q3 and Q4 then switch and Q1 is on all the time. Neither the datasheet (no 12.8 V curves) nor `thermal.md` supports a number. Bench item.")
P("- Cable loss (section 7) is outside the box and is not board heat.")
P("")

# ------------------------------------------------------------------ 9. low light
P("## 9. Energy harvest in low light (qualitative: no irradiance or panel curve is on file)")
P("")
table(["Condition", "Series", "Parallel", "One panel"], [
    ["Even low light (overcast, deep canopy)", "voltage holds, current falls; converter bucks from about 30 V", "same power available; voltage near the battery, converter in or near boost", "half the power of either pair"],
    ["One panel shaded, the other lit", "bypass diode takes the shaded panel out: string falls to about 15 to 18 V at the panel, 10 to 15 V at the box on 80 m of cable; lit panel's power kept ONLY since D-064 (4 Dec 2026: floor 8.86 to 9.07 V, VAC_DPM 8.84 V; was 15 V / 24 V, which threw it away, solar audit H1; pv_input.md 8)", "lit panel gives its full current at its own voltage; nothing to bypass", "all or nothing"],
    ["Hot panels, full sun", "bucks with 12 V or more of headroom", "boost region; limited by the 7 A input limit only when 8 A is asked for", "boost region; panel smaller than the charger"],
    ["No firmware (MPPT off at power-up)", "panel held at 15 V: about 40 % of full", "panel held near 12 V: about 67 to 86 % of full", "as parallel"],
    ["Dawn start from a dead battery (always-on rail from PV)", "more voltage sooner", "the LM5163 needs about 7.5 V at its input (`always_on.md` section 7): reached later in the dawn", "as parallel"],
    ["Charger start threshold", "ACUV 13.6 V", "ACUV about 10.9 V (proposal)", "as parallel"],
])
P("- No arrangement makes more energy from the same light; the differences are losses and shade behaviour. How often the canopy shades one panel and not the other is not on file (`charger_bq25756.md` 7.3: no irradiance figure).")
P("- One panel halves the harvest whenever the array, not the charger, is the limit, which under canopy is most of the time. Whether one panel carries the station's daily energy is not answered by any file.")
P("")

# ------------------------------------------------------------------ 10. area
P("## 10. Board area (module data as quoted in `shrink_options.md`; no placement file opened)")
P("")
table(["Block (`shrink_options.md` section 2)", "Box today (mm2)", "Series", "Parallel", "One panel"], [
    ["charger", "3,494", "0", "0 under the rules. -725 [scaled] only with the 35 V polymer exception of 5.1 (lever 1d)", "as parallel"],
    ["pv (fuse, TVS, reverse FET)", "256", "0", "0: same packages (SMC TVS, same FET, same fuse)", "0"],
    ["aon (always-on 3.3 V)", "425", "0", "0; perhaps -33 (its small TVS) after a re-run of `always_on.md`", "as parallel"],
    ["PV header, 2x3 Mini-Fit", "374", "0", "0 with the 7 A limit; larger if the full 11 A is wanted (section 6)", "0"],
    ["12 mm tall parts on the charger", "7", "7", "7 (0 with the exception)", "as parallel"],
    ["**Total change**", "", "**0**", "**0** (rules kept)", "**0**"],
])
P("- **The arrangement does not change the board's size.** The charger's size comes from TI's 80 uF minimum and from the surge clamp level, and the clamp level is still about 50 V with a 26 V panel.")
P("- The only area on offer is the 725 mm2 of lever 1d, and it needs an exception that this file does not recommend.")
P("")

# ------------------------------------------------------------------ 11. comparison and recommendation
P("## 11. Comparison and recommendation")
P("")
ra, rb, rc = RES[("A", ARR[0][0])], RES[("A", ARR[1][0])], RES[("A", ARR[2][0])]
table(["", "(i) Two in series (today)", "(ii) Two in parallel", "(iii) One panel"], [
    ["Design cold Voc", f"{ra['cold']:.0f} V", f"{rb['cold']:.0f} V", f"{rc['cold']:.0f} V"],
    ["Maximum input current (set A / set B)", "6 A / 3.0 to 3.9 A", "12 A / 6.1 to 7.9 A", "6 A / 3.0 to 3.9 A"],
    ["Converter mode", "buck only in normal sun", "buck when cool, buck-boost or boost when hot and at end of charge", "as parallel"],
    ["TVS and D-011", "54 V part: margin 1.05, clamp 87.1 V over the 85 V limit at full pulse, three exceptions", "33 V part: margin 1.28, clamp 53.3 V = 63 % of the limit, **no exception**", "as parallel"],
    ["PWR-016 as worded", "needs 174 V FETs: cannot pass", "needs 99 V: passes with the present FETs", "as parallel"],
    ["ACOV divider", "2 V window, 0.1 % resistors, 0.5 V over cold Voc", "7 V window, 1 % resistors", "as parallel"],
    ["Ceramic 50 % rule on the PV side", "52 %: exception", "26 %", "26 %"],
    ["Input capacitors", "7 x 100 V polymer", "the same 7 (rules); 53 % in a surge instead of 87 %", "as parallel"],
    ["FETs, inductor, sense resistors", "as designed", "as designed", "as designed"],
    ["Connector and fuse, running", "6 A from the panels; limit 7.3 A of 8 A", "7.3 A of 8 A with the input limit kept", "6 A; limit 7.3 A of 8 A"],
    ["Connector and fuse, shorted input", "6 A: inside ratings, fuse never opens", "12 A: 120 % of both (set A)", "6 A"],
    ["Cable, 10 m of 14 AWG", f"{5.5 * c14:.1f} V, {5.5 * c14 / 36 * 100:.1f} %", f"{11 * c14:.1f} V at 11 A, {11 * c14 / 18 * 100:.0f} %: needs 10 AWG", f"{5.5 * c14:.1f} V, {5.5 * c14 / 18 * 100:.1f} %"],
    ["Charger heat at 8 A (bucking)", "5.8 / 8.8 W", "5.4 / 7.5 W; boost region not on file", "less: the panel cannot fill 8 A"],
    ["Harvest with no firmware", "about 40 %", "about 67 to 86 %", "as parallel, of half the array"],
    ["Wrong wiring at the tree", "accepts series, parallel or one panel", "series by mistake destroys the 33 V TVS", "a second panel may only be added in parallel"],
    ["External-charger fallback (REL-007)", "the only panel figure next to the GV-5 on file is \"Voc <= 22 V\" (`bom.json:1623-1624`); its input limit is not on file", "matches that figure", "matches"],
    ["Board area", "0", "0", "0"],
    ["Harvest in even low light", "full array", "full array", "half"],
])
P("**Recommendation: wire the two panels in parallel and fit the board for a 12 V-class input (cold Voc up to 30 V). Keep every 100 V part and the 7 A input limit.** Reasons:")
P("")
P("1. It removes the one conflict on the PV side that no part can solve (D-011): stand-off margin 1.28 instead of 1.05, clamp at 63 % of the charger's limit instead of over it, and PWR-016 passes as written.")
P("2. It replaces a 0.1 % divider with 0.5 V of cold-morning margin by 1 % parts with 2 V of margin each side.")
P("3. It costs four small parts and no area: the TVS and three divider resistors. The same board takes one panel with no change, so (iii) is a deployment choice, not a board choice.")
P("4. With no firmware the charger still collects most of the array's power.")
P("")
P("What it costs, plainly:")
P("")
P("- No board area is saved by any arrangement.")
P("- The charger will run in its boost region on hot days. That is unproven here: no efficiency or stability figure for a 12.8 V battery is on file. **If the bench test (T1 below) shows a problem, stay in series**; the board as designed supports series with the D-011 exceptions signed.")
P("- The tree cable must be heavier (10 AWG for a long run) and needs a combiner.")
P("- A shorted input carries 12 A through a 10 A fuse and connector until the sun goes. Per-panel inputs (section 6, option a) remove that if it matters.")
P("- A parallel-fitted board must never be given a series string.")
P("")
P("It is a close call: parallel is better for protection and margins, series is better for conversion (always buck, thin cable). The recommendation rests on the D-011 conflict being the harder one to live with for months unattended. It should not be applied before the panel datasheet is on file.")
P("")

# ------------------------------------------------------------------ 12. part changes
P("## 12. Part changes for the recommendation (PROPOSAL, not applied)")
P("")
table(["Ref", "Block", "Today", "Proposed", "Why"], [
    ["D201", "B2", "5.0SMDJ54CA/TR13 (54 V)", "5.0SMDJ33CA (33 V); 5.0SMDJ30CA if the panel datasheet confirms Voc 22 V. LCSC number and stock: not on file", "section 4"],
    ["R107", "B1", "1 M 0.1 %, >= 100 V working", "1 M 1 %, same package", "section 3"],
    ["R108", "B1", "63.4 k 0.1 %", f"{PAR_R[1] / 1e3:.1f} k 1 %", "ACUV about 10.9 V, floor about 12 V"],
    ["R109", "B1", "24.6 k 0.1 % (E192)", f"{PAR_R[2] / 1e3:.1f} k 1 %", f"ACOV {PAR[0][0]:.1f} / {PAR[0][1]:.1f} / {PAR[0][2]:.1f} V"],
    ["R117 (ILIM)", "B1", "2.87 k", "no change", "7 A limit keeps J201, F201, R101, Q201 as they are"],
    ["C101 to C107, C108 to C114", "B1", "100 V polymers and ceramics", "no change", "section 5.1"],
    ["Q101 to Q104, Q201", "B1, B2", "BSC070N10LS5 100 V", "no change", "section 5.2"],
    ["J201, F201", "B2", "Mini-Fit 2x3 on 16 AWG; 0451010.MRL", "no change", "section 6"],
    ["U (always-on), its diodes, 47 ohm, small TVS", "B7", "LM5163 and the solar-leg clamp", "no change now; `always_on.md` to re-run for a 53 V main clamp", "section 5.2"],
    ["Silkscreen and harness note", "", "", "\"PV 30 V MAX, PANELS IN PARALLEL\" at J201 and at the bulkhead", "section 4 hazard"],
    ["Firmware numbers", "", "sweep and thresholds for a 36 V string", "for an 18 V array", "section 3"],
])
P("If the owner keeps series instead: no part changes; the D-011 exceptions and the 0.1 % divider stand.")
P("")

# ------------------------------------------------------------------ 13. requirements
P("## 13. Requirement IDs touched (`state/requirements.json`; nothing edited)")
P("")
table(["ID", "How"], [
    ["PWR-001", "\"series string\" in the text; ACOV window moves from 52..54 V to 26..33 V"],
    ["PWR-013", "ACUV level moves from 13.6 V to about 10.9 V"],
    ["PWR-014", "input limit stays 7 A but is now below the array's 11 A Imp: the text says \"set from panel Imp\""],
    ["PWR-015", "inductor current in boost mode becomes a daily case (inside the rows already calculated)"],
    ["PWR-016", "passes as worded with a 26 V array; cannot pass in series"],
    ["PWR-012", "always-on regulator input: clamp falls from about 78 V to about 53 V"],
    ["PWR-031, PWR-032", "worst-case table and TI cross-check to redo for the lower input and for boost mode"],
    ["PRT-001", "TVS calc: passes both of the SPEC's conditions"],
    ["PRT-002", "reverse-polarity FET sees 26 V; night backfeed unchanged"],
    ["PRT-007", "fuse 10 A stays; DC rating need falls from 65 V to 33 V"],
    ["PRT-016", "60 V creepage rule keeps more margin"],
    ["REL-002", "derating rows: the PV-side exceptions of D-011 and the 52 % ceramic rows go"],
    ["REL-005", "PV TVS part changes"],
    ["REL-007", "external-charger fallback: a 12 V-class array suits the GV-5 figure on file"],
    ["INT-003, CON-003", "connector current unchanged in running; fault case 12 A to be accepted or designed out"],
    ["THM-001", "charger loss moves from the FETs to the input path; boost-region loss unknown"],
    ["SNS-008, FWH-001/002", "no hardware change; register values differ"],
    ["DOC-001, INT-007", "bring-up bench supply voltage and the harness / install notes (panels in parallel, cable gauge)"],
])

# ------------------------------------------------------------------ 14. open
P("## 14. Open questions and what is not on file")
P("")
for s in (
    "**The panel datasheet.** Model, Voc, Vmp, Isc, Imp, temperature coefficients of Voc and Vmp, bypass diodes. Two entries on file disagree (section 0). Everything here assumes a 36-cell, 22 V panel.",
    "Whether the array is two 100 W panels, two 50 to 65 W panels, or one. It sets the current rows of sections 1 and 6.",
    "Hot cell temperature and the Vmp coefficient (ASSUMED 60 to 75 C, -0.35 to -0.45 %/C). They decide how deep into the boost region a parallel array sits.",
    "BQ25756 efficiency, loss split and loop behaviour with the input 1 to 3 V below a 13 to 14.4 V battery. Not in the datasheet summary, not in `thermal.md`.",
    "Whether the ACUV-pin level floors the MPPT sweep (bq25756.md concern 9).",
    "The buck's maximum duty cycle (how close the input may come to the battery before the boost leg starts switching).",
    "The tree cable: gauge, length, connectors, and how two panels would be joined.",
    "Stock and LCSC numbers for 5.0SMDJ33CA / 30CA. Surge-voltage rating of the OS-CON parts. A 63 V or 80 V polymer in stock above 500.",
    "The input limit of the Genasun GV-5 fallback charger.",
    "Sun under the canopy and the station's daily energy need: whether one panel is enough.",
    "The surge level the PV input must survive, and the external arrester (still open from `pv_input.md`).",
):
    P(f"- {s}")
P("")
P("Bench tests before the choice is fixed:")
P("")
table(["#", "Test", "Gives"], [
    ["T1", "Charger on the first board (or the BQ25756EVM) from a bench supply with a series resistor to mimic a panel: input 12, 13, 14, 15, 16, 18 V into a 13.3 V and a 14.4 V battery at 3 A and 7 A. Measure input and output power, FET and inductor temperature, and look at the switch nodes for stable operation across the buck / boost change-over.", "the missing boost-region loss and stability; go / no-go for parallel"],
    ["T2", "MPPT sweep on a real 12 V-class panel, hot, with the proposed divider: does the sweep reach below the ACUV floor, and what voltage does it settle at?", "section 3; concern 9"],
    ["T3", "No-firmware run on the same panel.", "the fallback harvest figure"],
    ["T4", "Panel open-circuit voltage on a cold clear morning.", "the cold Voc assumption"],
])

OUT.write_text("\n".join(L) + "\n")
print(f"wrote {OUT} ({len(L)} lines)")
