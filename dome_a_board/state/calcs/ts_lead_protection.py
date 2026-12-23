#!/usr/bin/env python3
"""D-084 a / b (9 Dec 2026): A-pack NTC lead protection on the comparator nodes CHG_TS1 / CHG_TS2 and the re-centred
temperature window of U104 (A1) / U102 (A2). Writes, next to this file:
  ts_lead_protection.md   lead on pack + / pack -: node, U104 / U102 inputs, REGN back-feed, R141 / R149 power
  a_pack_temp_gate.md     window trips (nominal, release) and the worst-case table against PWR-006 (0 to 45 C)
History: ts_lead_protection_d016.md (pre-D-050, TS pin), a_pack_temp_gate_d050.md (D-050 values).
Run: .venv/bin/python state/calcs/ts_lead_protection.py

Every constant cites its source. ASSUMED = not on file. [calc] = arithmetic here. Nothing is measured.
Requirements: PWR-006 (charge window 0 to 45 C), SNS-007.
"""
import math
from pathlib import Path

HERE = Path(__file__).parent

# ------------------------------------------------------------------------------------------------ inputs
REGN_NOM, REGN_MIN, REGN_MAX = 5.0, 4.8, 5.2      # bq25756.txt p.11: VREGN 4.8 / 5 / 5.2 V at 20 mA (VAC >= 8 V here)
REGN_ABS, TLV_IN_ABS = 6.0, 7.0                   # bq25756.md 3 (p.6): REGN / TS abs max 6 V; tlv7022.md 3 (p.5): inputs 7 V
TLV_IN_MIN = -0.3                                 # tlv7022.md 3 (p.5): VEE - 0.3 V, or current-limited to 10 mA
VOS = 8e-3                                        # tlv7022.md 5 (p.8): offset +/-8 mV max (dual table)
VHYST_MAX, VHYST_MIN = 15e-3, 2e-3                # tlv7022.md 5 (p.8): internal hysteresis 2 / 7.2 / 15 mV
# TI p.16 Fig. 32: trip points VTH + VOS +/- VHYST/2. Unsafe side of each trip = VOS + VHYST/2 = 15.5 mV.
V_PACK, V_SURGE = 14.6, 26.0                      # SPEC 1.1 bus 9.2 to 14.6 V; intent net CHG_TS_LEAD v 26.0 (battery TVS clamp)
# BZT52C5V1 (D105 / D108): bzt52c5v1.md (Diodes / JSCJ p.2): VZ 4.8 / 5.1 / 5.4 V at IZT 5 mA, ZZT 60 ohm max,
# TC -2.7 .. +1.2 mV/C, IR 2.0 uA max at 2.0 V (25 C), 370 mW. Chosen maker hongjiacheng C19077401: own sheet NOT ON FILE
# (LCSC download blocked 9 Dec 2026); its LCSC listing gives 4.85 to 5.36 V, ZZT 60 ohm, IR 2 uA, 350 mW (parts_get 9 Dec 2026).
VZ_MIN, VZ_MAX, IZT, ZZT, VZ_TC, IR_Z, PD_Z = 4.8, 5.4, 5e-3, 60.0, 1.2e-3, 2e-6, 0.350
T_PART = 100.0                                    # board copper at the hot posts (post_heat_V10.md: 93 to 95 C at 70 C air)
# BAT54HT1G (D106 / D109): bat54ht1g.md 5 (p.2): VF max 0.24 V at 0.1 mA, 0.32 V at 1 mA, 0.40 V at 10 mA, 0.5 V at 30 mA;
# IR 2.0 uA max at 25 V (25 C); Fig. 3 (p.3) typ 0.25 uA at 3.3 V, 85 C [curve]
BAT_VF = [(0.1e-3, 0.24), (1e-3, 0.32), (10e-3, 0.40), (30e-3, 0.50)]
IR_BAT = 2e-6
# R141 / R149: Yageo AF1206FR-072K2L (C855138, the R420 / R450 part): yageo_af_antisulfur.txt p.6 'AF1206 = 1/4 W' at 70 C,
# Fig. 7 (p.6) linear derating 70 -> 155 C; p.5 AF1206 working voltage 200 V; p.7 short-time overload 2.5 x rated voltage, 5 s.
P_AF1206, T_RATED, T_ZERO = 0.25, 70.0, 155.0
NTC_R25 = 10e3                                    # ASSUMED (wing_ntc.md, charger_bq25756.md): NTC part NOT ON FILE
BETAS = (3380.0, 3435.0)                          # ASSUMED bracket, as a_pack_temp_gate_d050.md
NTC_TOL_R25, NTC_TOL_B = 0.01, 0.01               # ASSUMED: becomes a harness-NTC requirement (10 k 1 %, B 1 %)
LEAK_WC = IR_Z + IR_BAT                           # 4 uA: the two 25 C table maxima on file (zener row at 2 V, Schottky at 25 V)

# Netlist values (state/intent/B01_charger.yaml after D-085)
RS = 2.2e3                                        # R141 / R149 (was 0R)
RRTN = 22.0                                       # R152 / R153 (D-089c, 10 Dec 2026): 0603WAF220JT5E C23345, 1 %, 0.1 W (UNI-ROYAL, LCSC listing)
VAL = dict(R119=9.09e3, R120=226e3, R144=9.09e3, R145=182e3, R154=44.2e3,
           R146=16.2e3, R147=16.9e3, R148=26.7e3,            # string, 0.1 % (was 26.7 k / 37.4 k / 34.8 k)
           R166=47e3, R167=47e3, R176=47e3, R168=6.8e6, R169=6.8e6, R177=100e3,
           R150=47e3, R155=47e3, R158=47e3, R156=6.8e6, R157=6.8e6, R178=100e3, R141=RS, R149=RS,
           R152=RRTN, R153=RRTN)                     # D-089c: 22R in each NTC return (J101.2 / J102.2 to GND)
OLD = dict(VAL, R146=26.7e3, R147=37.4e3, R148=34.8e3, R141=0.0, R149=0.0, R152=0.0, R153=0.0)
TOL = {k: 0.01 for k in VAL}
TOL.update(R146=0.001, R147=0.001, R148=0.001)
W = {1: dict(rt1="R119", rt2=("R120",), rs="R141", rr="R152", rin_h="R167", rfb_h="R169", rin_c="R176", rfb_c="R168", rpu="R177"),
     2: dict(rt1="R144", rt2=("R145", "R154"), rs="R149", rr="R153", rin_h="R155", rfb_h="R157", rin_c="R158", rfb_c="R156", rpu="R178")}


def ntc(t, b, r25=NTC_R25):
    return r25 * math.exp(b * (1 / (t + 273.15) - 1 / 298.15))


def lsolve(A, y):
    n = len(y)
    M = [row[:] + [y[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def network(v, t1, t2, en1, en2, b, r25, regn, ilk):
    """Both windows and the shared string. Nodes: N1, N2, TC (cold tap), TH (hot tap), EN1, EN2. en = True: released."""
    G = [[0.0] * 6 for _ in range(6)]
    I = [0.0] * 6

    def g(a, c, r):
        G[a][a] += 1 / r
        if c is not None:
            G[c][c] += 1 / r
            G[a][c] -= 1 / r
            G[c][a] -= 1 / r

    def s(a, r, vs):
        G[a][a] += 1 / r
        I[a] += vs / r
    TC, TH = 2, 3
    for w, (N, E, t, en) in ((1, (0, 4, t1, en1)), (2, (1, 5, t2, en2))):
        d = W[w]
        s(N, v[d["rt1"]], regn)
        g(N, None, sum(v[k] for k in d["rt2"]))
        g(N, None, ntc(t, b, r25) + v[d["rs"]] + v[d["rr"]])
        I[N] -= ilk
        g(N, E, v[d["rin_h"]] + v[d["rfb_h"]])
        g(TC, E, v[d["rin_c"]] + v[d["rfb_c"]])
        if en:
            s(E, v[d["rpu"]], regn)
        else:
            G[E] = [0.0] * 6
            G[E][E] = 1.0
            I[E] = 0.0              # open-drain low (VOL at 52 uA ASSUMED ~0; 350 mV max at 3 mA, p.8)
    s(TC, v["R146"], regn)
    g(TC, TH, v["R147"])
    g(TH, None, v["R148"])
    x = lsolve(G, I)
    return x


def levels(v, w, x):
    d = W[w]
    N, E = (x[0], x[4]) if w == 1 else (x[1], x[5])
    TC, TH = x[2], x[3]
    inb = N + (E - N) * v[d["rin_h"]] / (v[d["rin_h"]] + v[d["rfb_h"]])
    coldf = TC + (E - TC) * v[d["rin_c"]] / (v[d["rin_c"]] + v[d["rfb_c"]])
    return N, coldf, inb, TH


def bis(f, lo=-40.0, hi=95.0):
    flo = f(lo)
    for _ in range(60):
        m = (lo + hi) / 2
        fm = f(m)
        if (flo <= 0) == (fm <= 0):
            lo, flo = m, fm
        else:
            hi = m
    return (lo + hi) / 2


def trips(v, w=1, b=3380.0, r25=NTC_R25, d_c=0.0, d_h=0.0, regn=REGN_NOM, ilk=0.0, other_en=True, en=True):
    """Cold and hot trip temperatures of window w. en=True: path released (EN high) = trip points; en=False: releases.
    d_c: extra node level needed above INA+ (cold); d_h: extra INB+ level relative to INB- (hot), volts."""
    def x_at(t):
        return network(v, t if w == 1 else 25.0, t if w == 2 else 25.0,
                       en if w == 1 else other_en, en if w == 2 else other_en, b, r25, regn, ilk)

    def fc(t):
        N, cf, _, _ = levels(v, w, x_at(t))
        return N - cf - d_c

    def fh(t):
        _, _, inb, TH = levels(v, w, x_at(t))
        return inb - TH - d_h
    return bis(fc), bis(fh)


def worst(v, w, b):
    """Linear stack of every term's unsafe extreme (cold: lowest trip; hot: highest trip)."""
    c0, h0 = trips(v, w, b)
    d = W[w]
    other = W[3 - w]
    names = [d["rt1"], *d["rt2"], d["rs"], d["rr"], "R146", "R147", "R148", d["rin_h"], d["rfb_h"], d["rin_c"], d["rfb_c"], d["rpu"],
             other["rin_c"], other["rfb_c"], other["rpu"]]
    rows = []

    def add(label, f):
        r = [f(-1), f(1)]
        dc = [x[0] - c0 for x in r]
        dh = [x[1] - h0 for x in r]
        rows.append((label, min(dc + [0.0]), max(dh + [0.0])))
    for k in names:
        def f(sg, k=k):
            q = dict(v)
            q[k] = v[k] * (1 + sg * TOL[k])
            return trips(q, w, b)
        add(f"{k} {TOL[k] * 100:g} %", f)
    add("NTC R25 +/-1 % (ASSUMED)", lambda sg: trips(v, w, b, r25=NTC_R25 * (1 + sg * NTC_TOL_R25)))
    add("NTC B +/-1 % (ASSUMED)", lambda sg: trips(v, w, b * (1 + sg * NTC_TOL_B)))
    add("TLV7022 VOS 8 mV + VHYST/2 7.5 mV, REGN 4.8 V (p.8, p.16)",
        lambda sg: trips(v, w, b, d_c=-sg * (VOS + VHYST_MAX / 2), d_h=sg * (VOS + VHYST_MAX / 2), regn=REGN_MIN))
    add("clamp leakage 0 to 4 uA (D105 / D108 2 uA, D106 / D109 2 uA, 25 C rows)",
        lambda sg: trips(v, w, b, ilk=LEAK_WC if sg > 0 else 0.0, regn=REGN_MIN))
    add("other window's enable low (state, not tolerance)", lambda sg: trips(v, w, b, other_en=(sg < 0)))
    return c0, h0, rows, c0 + sum(r[1] for r in rows), h0 + sum(r[2] for r in rows)


def clamp_pos(vlead, rs):
    vz = VZ_MAX + VZ_TC * (T_PART - 25.0)
    vn, i = vz, 0.0
    for _ in range(60):
        i = (vlead - vn) / rs
        vn = vz + max(0.0, i - IZT) * ZZT
    return vn, i


def vf_bat(i):
    for lim, vf in BAT_VF:
        if i <= lim:
            return vf, lim
    return BAT_VF[-1][1], BAT_VF[-1][0]


def p_derated(t):
    return P_AF1206 * min(1.0, max(0.0, (T_ZERO - t) / (T_ZERO - T_RATED)))


def tab(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out + [""]


# ================================================================================================ ts_lead_protection.md
L = ["# A-pack NTC lead protection on the window-comparator nodes (D-084 a, D-085)", "",
     "Generated by `state/calcs/ts_lead_protection.py`. Do not edit by hand. Re-issued 9 Dec 2026 for the D-050 circuit (the lead now feeds",
     "U104 / U102, not the charger TS pin); the TS-pin version is history in `ts_lead_protection_d016.md`. Window figures: `a_pack_temp_gate.md`.",
     "Closes critic 2026-12-08 sheet 08 r2 H1 and sheet 09 r2 (same item). ASSUMED = not on file. [calc] = arithmetic here.", "",
     "## 1. Circuit (A1; A2 is the same with R144, R145 + R154, R149, D108, D109, U102)", "", "```",
     " CHG_REGN --[R119 9.09k]--+-- CHG_TS1 --[R166 47k]-- U104.2 INA-   --[R167 47k]-- U104.5 INB+",
     "                          +--[R120 226k]-- GND",
     "                          +--|<|-- D105 BZT52C5V1 (K node, A GND)    FITTED (was DNP)",
     "                          +--|<|-- D106 BAT54HT1G (K node, A GND)    FITTED (was DNP)",
     "                          +--[R141 2.2k 1% 1206, was 0R]-- CHG_TS_LEAD -- J101.1 -- NTC -- J101.2 -- GND",
     "```",
     "Return wire (J101.2 straight to GND) unchanged: D-084 a keeps it, with the harness rule 'return wire sleeved' (critic H2).", ""]

L += ["## 2. Choice of R141 / R149 [calc]", "",
      "Same footprint (1206). Larger R lowers the clamp current and the resistor power; it also adds to the NTC in the divider and widens",
      "the worst-case window (the trip points are re-centred for each value; section 3 of `a_pack_temp_gate.md`).", ""]
rows = []
for rs in (1.0e3, 2.2e3, 3.3e3, 4.7e3):
    vn26, i26 = clamp_pos(V_SURGE, rs * 0.99)
    vn14, i14 = clamp_pos(V_PACK, rs * 0.99)
    p14 = (V_PACK - VZ_MIN) ** 2 / (rs * 0.99)
    p26 = (V_SURGE - VZ_MIN) ** 2 / (rs * 0.99)
    rows.append([f"{rs / 1e3:g} k", f"{vn14:.2f} V / {i14 * 1e3:.1f} mA", f"{vn26:.2f} V / {i26 * 1e3:.1f} mA",
                 f"{p14 * 1e3:.0f} mW", f"{p26 * 1e3:.0f} mW", "**chosen**" if rs == RS else ""])
L += tab(["R141 / R149", "node / zener current, lead on 14.6 V", "same at 26.0 V surge", "R power at 14.6 V", "R power at 26.0 V", ""], rows)
L += ["- 2.2 k: the R420 / R450 part already on the BOM (AF1206FR-072K2L, C855138, anti-sulfur, JLC 1,230 on 9 Dec 2026), and the",
      "  narrowest worst-case spread of the values that keep the window inside 0 to 45 C (a search of every E96 0.1 % string of 40 to 130 k total found none for 3.3 k or 4.7 k",
      "  that keeps the worst case inside 0 to 45 C). 1 k is out: the surge puts the node over the 6 V REGN limit.", ""]

L += ["## 3. Fault cases with R141 = 2.2 k (1 % low), D105 / D106 fitted [calc]", "",
      f"Worst-case zener: {VZ_MAX} V max at 5 mA plus +{VZ_TC * 1e3:.1f} mV/C to {T_PART:.0f} C board copper, plus ZZT {ZZT:.0f} ohm above 5 mA.", ""]
rsw = RS * 0.99
fr = []
for name, vl in (("lead on pack +, 14.6 V (sustained)", V_PACK), ("lead on pack + during a 26.0 V bus surge", V_SURGE)):
    vn, i = clamp_pos(vl, rsw)
    bf = (vn - REGN_MIN) / (VAL["R119"] * 0.99)
    p = (vl - VZ_MIN) ** 2 / rsw
    fr.append([name, f"**{vn:.2f} V**", f"{vn / TLV_IN_ABS * 100:.0f} % of 7 V", f"{vn / REGN_ABS * 100:.0f} % of 6 V (REGN off: pin lifted to this)",
               f"{bf * 1e6:.0f} uA into REGN (REGN on, 4.8 V)", f"{i * 1e3:.1f} mA, D105 {vn * i * 1e3:.0f} mW of {PD_Z * 1e3:.0f}",
               f"{p * 1e3:.0f} mW = {p / p_derated(T_PART) * 100:.0f} % of AF1206 at {T_PART:.0f} C ({p_derated(T_PART) * 1e3:.0f} mW)"])
i_n = (V_PACK - 0.24) / rsw
vfn, row = vf_bat(i_n)
pn = (V_PACK - 0.24) ** 2 / rsw
fr.append(["lead on -14.6 V (reversed pack, two faults)", f"**-{vfn:.2f} V** (max row {row * 1e3:.0f} mA, 25 C)",
           f"inputs behind 47 k: {(vfn - 0.3) / 47e3 * 1e6:.1f} uA, limit 10 mA (p.5)", f"REGN pin {-vfn:.2f} V vs -0.3 V: OUTSIDE by {vfn - 0.3:.2f} V",
           f"{(vfn) / (VAL['R119'] * 0.99) * 1e6:.0f} uA out of REGN", f"{i_n * 1e3:.1f} mA in D106 (200 mA rating)",
           f"{pn * 1e3:.0f} mW = {pn / p_derated(T_PART) * 100:.0f} %"])
L += tab(["Case", "Node CHG_TS1", "U104 inputs (abs max 7 V)", "REGN pin (abs max 6 V)", "back-feed", "clamp", "R141"], fr)
vn26, _ = clamp_pos(V_SURGE, rsw)
L += [f"- **U104 / U102 inputs stay inside 7 V** in both positive cases ({vn26:.2f} V worst). With REGN off (no PV) the inputs see the node with VCC",
      "  unpowered: above the 5.5 V 'fault tolerant' level of p.16 for the surge only, inside the 7 V abs max (p.5), no input current path",
      "  (inputs are clamped to VEE only, p.5).",
      f"- **REGN back-feed** is limited by R119 (9.09 k): {(vn26 - REGN_MIN) / (VAL['R119'] * 0.99) * 1e6:.0f} uA at most during the surge,"
      f" {(clamp_pos(V_PACK, rsw)[0] - REGN_MIN) / (VAL['R119'] * 0.99) * 1e6:.0f} uA sustained; with REGN off the pin is lifted to the node level,",
      f"  {vn26:.2f} V < 6 V. Before D-084 (0R, no clamp) the pin and both comparator inputs took the full 14.6 / 26 V through 9.09 k / 47 k.",
      f"- R141 power: sustained {(V_PACK - VZ_MIN) ** 2 / rsw * 1e3:.0f} mW (27 % of the 100 C derated rating). The 26 V surge case is"
      f" {(V_SURGE - VZ_MIN) ** 2 / rsw * 1e3:.0f} mW: over the derated",
      f"  continuous rating, under the 5 s short-time overload of p.7 (2.5 x rated voltage = {2.5 * math.sqrt(P_AF1206 * RS):.0f} V across it; here"
      f" {V_SURGE - VZ_MIN:.1f} V). The surge lasts as long as the TVS clamps it; seconds are not credible.",
      "- Lead at -14.6 V: still outside the REGN -0.3 V limit by 0.10 V on the 25 C max row (unchanged from the d016 issue). Needs a reversed",
      "  A pack AND the lead on its terminal; the keyed Mini-Fit prevents the first unless the harness is mis-wired (D-085: harness",
      "  continuity / polarity check in out/BRINGUP.md). Accepted, not fixed.",
      "- J101.2 (return) on pack +: unchanged, a short from the pack to GND through the GH contact; harness rule: sleeve the return wire.", "",
      "## 4. In normal running",
      "- D105 at the node level (0.5 to 3.8 V): its leakage is NOT bounded at 3.5 to 3.8 V (the table row is 2 uA at 2.0 V). It pulls the node",
      "  down = reads warmer = the cold trip moves colder. Carried in the worst-case table as 4 uA (both clamps' 25 C rows); bench item",
      "  stays (fixed 27.4 k in J101, node with D105 fitted and lifted, 25 C and hot).",
      "- NTC open / unplugged: node 96.1 % of REGN (4.61 to 5.00 V), near the zener knee. The zener can pull it down only to its own",
      "  voltage; the cold tap is 72.9 % (3.50 to 3.79 V), so open still reads cold as long as the zener holds above 3.8 V at under 0.1 mA",
      "  (not tabled; same bench item).",
      "- Clamp parts: D105 / D108 BZT52C5V1 C19077401 (hongjiacheng, JLC Preferred, 2,016,501): maker sheet NOT ON FILE (LCSC download blocked",
      "  9 Dec 2026); rows used are Diodes / JSCJ, LCSC listing agrees (4.85 to 5.36 V, 60 ohm, 2 uA). D106 / D109 BAT54HT1G C21107 (onsemi,",
      "  sheet on file, JLC 106,791).", ""]
(HERE / "ts_lead_protection.md").write_text("\n".join(L) + "\n")

# ================================================================================================ a_pack_temp_gate.md
G = ["# A-pack temperature gates: re-centred window (D-084 b, D-085)", "",
     "Generated by `state/calcs/ts_lead_protection.py`. Do not edit by hand. Re-issued 9 Dec 2026; the D-050 issue is history in",
     "`a_pack_temp_gate_d050.md` (scheme, power-up and fallback text there still apply). Closes critic sheet 08 / 09 r2 M1 (worst case).", "",
     "## 1. What changed",
     "- R141 / R149 0R -> 2.2 k (lead protection, `ts_lead_protection.md`). In series with the NTC: without a re-centre the hot trip",
     f"  would move to {trips(dict(OLD, R141=RS, R149=RS), 1, 3380)[1]:.1f} C (B3380).",
     "- **D-089c (10 Dec 2026, audit B M3): R152 / R153 22R 1 % 0603 in the NTC return** (J101.2 / J102.2 to GND; before: J101.2 straight on GND).",
     f"  The return adds to the NTC like R141 does: hot trip {trips(dict(VAL, R152=0.0, R153=0.0), 1, 3380)[1]:.2f} -> {trips(VAL, 1, 3380)[1]:.2f} C, "
     f"cold trip {trips(dict(VAL, R152=0.0, R153=0.0), 1, 3380)[0]:.2f} -> {trips(VAL, 1, 3380)[0]:.2f} C (A1, B3380, nominal). The string is NOT re-centred: the worst case stays inside 0 to 45 C (section 3).",
     f"  Fault: return wire on pack + (14.6 V): {14.6 / RRTN:.2f} A (GH contact 1 A, AWG 26: jst_gh.txt line 6), {14.6 ** 2 / RRTN:.1f} W in a 0.1 W part = "
     f"{14.6 ** 2 / RRTN / 0.1:.0f} x rating, so it opens (thick film fails open on overload; not a rated fuse, so the 0.66 A limit is what is relied on). "
     "Open return = the node reads open lead = cold = A path off (fail-safe). Before D-089c the loop was pack + -> return wire -> GND -> J301.1 -> pack -,",
     "  limited only by the pack's own protection (thresholds NOT ON FILE); RISKS sheet 08 item 7 wording corrected.",
     "- Threshold string R146 / R147 / R148: 26.7 k / 37.4 k / 34.8 k -> **16.2 k / 16.9 k / 26.7 k, 0.1 %** (taps "
     f"{(VAL['R147'] + VAL['R148']) / (VAL['R146'] + VAL['R147'] + VAL['R148']) * 100:.2f} % / {VAL['R148'] / (VAL['R146'] + VAL['R147'] + VAL['R148']) * 100:.2f} %"
     " of REGN, were 73.00 / 35.19 %). Lower string impedance also cuts the pull of the",
     "  other window's feedback on the shared taps (hot trip shift 0.54 -> 0.18 C). RT1 / RT2, the 47 k inputs, the 6.8 M feedback and the pull-ups are unchanged.",
     "- Model: nodal solution of both windows and the shared string (both feedbacks, both pull-ups), REGN-ratiometric. Comparator: TI p.16",
     "  Fig. 32, trip at VTH + VOS +/- VHYST/2; unsafe side 8 + 7.5 = 15.5 mV, taken at REGN 4.8 V.", ""]
G += ["## 2. Nominal trips and releases [calc] (other window released)", ""]
rows = []
for w in (1, 2):
    for b in BETAS:
        c, h = trips(VAL, w, b)
        cr, hr = trips(VAL, w, b, en=False)
        c2, h2 = trips(VAL, w, b, other_en=False)
        rows.append([f"A{w}", f"B{b:.0f}", f"{c:.2f} C", f"{cr:.2f} C", f"{h:.2f} C", f"{hr:.2f} C", f"{c2:.2f} / {h2:.2f} C"])
G += tab(["Pack", "NTC beta", "cold trip", "cold release", "hot trip", "hot release", "trips with the other window low"], rows)
c_old, h_old = trips(OLD, 1, 3380)
G += [f"Before D-084 (0R, old string): {c_old:.2f} / {h_old:.2f} C (A1, B3380).", "",
      "**Nominal is NOT the 1.0 / 44.0 C of D-084 b.** At 1.0 / 44.0 C the worst case reaches -1.1 C / 46.6 C (section 3, line 'target'):",
      "outside PWR-006. The window was moved inward until the worst case fits (D-085); the owner's rule, 0 to 45 C worst case, wins over",
      "the example figures.", ""]
G += ["## 3. Worst case (linear stack of each term's unsafe extreme) [calc]", ""]
for w in (1, 2):
    for b in BETAS:
        c0, h0, rr, cmin, hmax = worst(VAL, w, b)
        G += [f"### A{w}, NTC B{b:.0f} nominal: trips {c0:.2f} / {h0:.2f} C -> worst **{cmin:.2f} C / {hmax:.2f} C** "
              f"({'inside' if cmin >= 0 and hmax <= 45 else 'OUTSIDE'} 0 to 45 C)", ""]
        if w == 1 and b == BETAS[0]:
            G += tab(["Term", "cold trip moves (C, unsafe = down)", "hot trip moves (C, unsafe = up)"],
                     [[r[0], f"{r[1]:+.2f}", f"{r[2]:+.2f}"] for r in rr] + [["**sum**", f"{cmin - c0:+.2f}", f"{hmax - h0:+.2f}"]])
G += ["Comparison (A1, B3380, same terms):", ""]
cmp_rows = []
for label, v in (("before D-084: 0R, old string", OLD),
                 ("target 1.0 / 44.0 C with 2.2 k (47.5 k / 53.6 k / 78.7 k)", dict(VAL, R146=47.5e3, R147=53.6e3, R148=78.7e3)),
                 ("**D-085: 2.2 k, 16.2 k / 16.9 k / 26.7 k**", VAL)):
    c0, h0, _, cmin, hmax = worst(v, 1, 3380.0)
    cmp_rows.append([label, f"{c0:.2f} / {h0:.2f}", f"{cmin:.2f} / {hmax:.2f}"])
G += tab(["Design", "nominal cold / hot (C)", "worst cold / hot (C)"], cmp_rows)
G += ["- Not in the stack (NOT ON FILE): zener leakage at 3.5 to 3.8 V and both clamps' leakage above 25 C (hot leakage pulls the node",
      "  down: hot trip earlier = safe; at the cold trip the board is near the pack temperature, so the 25 C rows are the relevant ones);",
      "  NTC self-heating (0.5 mW, dissipation constant of an unchosen part); resistor TCR and drift.",
      "- Harness NTC requirement that follows: 10 k +/-1 % at 25 C, B 3380 to 3435 +/-1 % (the ASSUMED rows). A looser NTC needs this",
      "  table re-run before it is fitted.",
      "- Bench / acceptance (out/BRINGUP.md, critic M4): fixed resistors in J101 / J102 at the 2.2 k-corrected trip values, TP310 / TP330",
      "  read in each case (section 4).", ""]
G += ["## 4. Acceptance resistors (NTC stand-ins at J101 / J102, B3380) [calc]", ""]
ar = []
for t, what in ((-5.0, "cold: path OFF"), (10.0, "in window: path ON"), (25.0, "in window: path ON"), (40.0, "in window: path ON"),
                (50.0, "hot: path OFF")):
    ar.append([f"{t:.0f} C", f"{ntc(t, 3380) / 1e3:.2f} k", what])
ar += [["open", "-", "path OFF (reads cold)"], ["short", "0 R (node = 2.2 k to GND)", "path OFF (reads hot)"]]
G += tab(["Pack temperature", "resistor in J101 / J102", "TP310 / TP330 (A1_CHG_EN / A2_CHG_EN) with REGN up"], ar)
(HERE / "a_pack_temp_gate.md").write_text("\n".join(G) + "\n")
print("wrote ts_lead_protection.md, a_pack_temp_gate.md")
