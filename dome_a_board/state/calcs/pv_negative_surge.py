#!/usr/bin/env python3
"""Negative-going surge on the PV input in daylight (critic 2026-12-01 M5; critic 2026-12-02 H4, M4, L6).
Output: state/calcs/pv_negative_surge.md

Revision 2, 2 Dec 2026. Calculation and proposal only: nothing in state/intent/ is changed by this file.
Every constant names the repo file and datasheet page it comes from. [calc] = arithmetic here, [curve] = read by eye from a
rendered datasheet figure, [model] = the hand model stated in the section. ASSUMED / NOT ON FILE figures are collected in section 9.
The script stops with an error if a rule the conclusions rest on breaks; the checks are listed in section 10.
"""
import math
import pathlib

out = []
P = out.append
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    assert ok, "CHECK FAILED: %s %s" % (name, detail)


def table(head, rows):
    P("| " + " | ".join(head) + " |")
    P("|" + "---|" * len(head))
    for r in rows:
        P("| " + " | ".join(str(c) for c in r) + " |")
    P("")


def loglog(pts, x):
    """Interpolate on log-log axes between (x, y) points; extends the end segments."""
    pts = sorted(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1 or (x1, y1) == pts[-1]:
            return y0 * (x / x0) ** (math.log(y1 / y0) / math.log(x1 / x0))


def lin(pts, x):
    pts = sorted(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1 or (x1, y1) == pts[-1]:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def semilog(pts, i):
    """V against log(I)."""
    pts = sorted(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if i <= x1 or (x1, y1) == pts[-1]:
            return y0 + (y1 - y0) * math.log(i / x0) / math.log(x1 / x0)


# ---- inputs
VPV = 36.0                  # string at its working point, SPEC 1.1 (assumed panel; RISKS R-002)
VOC_COLD = 52.0             # cold open-circuit voltage used in pv_input.md
N_POLY, C_POLY = 7, 15e-6   # C101 to C107, 100SXV15M 15 uF 100 V polymer, +/-20 %, 40 mohm (B01_charger.yaml; bulk_caps.md)
N_CER, C_CER = 4, 4.7e-6    # C108 to C111, HMK325C7475KN-TE 4.7 uF 100 V X7S +/-10 % (B01_charger.yaml)
CER_BIAS_40V = 0.52         # typical loss of that part at 40 V DC bias (bulk_caps.md DC-bias row, p.2) [curve]; used for the 36 V point
C_SMALL = 1e-6 + 0.1e-6 * 2  # C113 1 uF, C112, C114 100 nF (B01_charger.yaml); their bias loss is NOT ON FILE
# which side of R101 each capacitor is on (B01_charger.yaml nets PV_POS and CHG_VIN)
C_PV_SIDE = 3 * C_POLY + 1e-6 + 0.1e-6               # C101 to C103, C113, C114
C_CONV_SIDE = 4 * C_POLY + N_CER * C_CER + 0.1e-6    # C104 to C107, C108 to C111, C112
IPP, TD = 57.5, 1000e-6     # 5.0SMDJ54CA rated pulse, 10/1000 us, td = time to 50 % (5.0smdj54ca.md p.3, Fig. 3 p.4)
TVS_VBR = (60.0, 66.3)      # breakdown min / max at 1 mA (5.0smdj54ca.md section 5, p.3)
TVS_VC = 87.1               # clamp at IPP (p.3)
TVS_DERATE = {25: 1.00, 45: 0.84, 60: 0.72, 85: 0.52}   # Fig. 2 pulse derating, straight line to 0 at 150 C (5.0smdj54ca.md, p.4) [curve]
R101 = 5e-3                 # RAC_SNS (B01_charger.yaml)
R_FILT, C_FILT = 20.0, 0.47e-6   # R103 + R104 10R each, C115 470 nF between ACP and ACN (B01_charger.yaml)
# BSC070N10LS5, Infineon Rev. 2.2 (bsc070n10ls5.md; refs/datasheets/bsc070n10ls5.pdf)
CISS = (2100e-12, 2700e-12)  # typ / max at 50 V (p.4); Diagram 11 (p.8) [curve] shows about 2300 pF at 5 V and 2600 pF at 0 V, typical
VTH = (1.1, 1.7, 2.3)       # VGS(th) min / typ / max at 49 uA, 25 C (p.4)
GFS = (36.0, 73.0)          # transconductance min / typ at 40 A (p.4)
QGD = (6e-9, 8e-9)          # typ / max (p.4)
RG = (1.0, 1.5)             # gate resistance typ / max (p.4)
EAS = 55e-3                 # avalanche energy, single pulse, 50 A (p.3)
VDS_MAX, ID_PULSE, IS_PULSE = 100.0, 318.0, 318.0   # p.3; diode pulse current p.5
TJ_MAX = 150.0              # p.3
# Diagram 10 (p.8), typical VGS(th) at 49 uA against Tj [curve, rendered page]
VTH_T = [(-40, 1.98), (25, 1.68), (85, 1.33), (100, 1.24), (125, 1.08), (150, 0.90)]
# Diagram 3 (p.6), safe operating area, TC = 25 C, single pulse, read at the right-hand end of each line (VDS 87 to 100 V) [curve, +/-40 %]
SOA_100V = [(1e-6, 200.0), (1e-5, 30.0), (1e-4, 3.0), (1e-3, 0.28), (1e-2, 0.085)]
# Diagram 4 (p.6), max. transient thermal impedance junction to case, single pulse [curve]
ZTH = [(1e-6, 0.0085), (1e-5, 0.03), (1e-4, 0.13), (1e-3, 0.6), (1e-2, 1.0)]
# Diagram 11 (p.8), typical Crss against VDS, pF [curve]; its integral from 0 to 80 V is about 5 nC, in line with Qgd 6 nC typ (p.4)
CRSS = [(0, 500e-12), (2, 260e-12), (4, 200e-12), (10, 150e-12), (20, 90e-12), (30, 50e-12), (40, 22e-12), (50, 16e-12), (60, 13e-12), (100, 11e-12)]
# Diagram 12 (p.8), body diode forward characteristic [curve]; table: 0.9 typ / 1.1 max at 40 A, 25 C (p.5)
VSD_TYP = [(1, 0.72), (10, 0.80), (40, 0.90), (100, 0.97)]
VSD_MAX = [(1, 0.84), (10, 0.95), (40, 1.10), (100, 1.25)]
VZ = 12.0                   # D202 BZT52C12 nominal (bzt52c12.md); 500 mW (section 3)
RG_FEED, RG_DIS = 100e3, 1e6  # R201, R202 (B02_pv_input.yaml)
VAC_MIN = -0.3              # BQ25756 VAC, ACP, ACN absolute minimum (bq25756.md absolute maximum table, datasheet p.6)
AC_DIFF = 0.3               # ACP relative to ACN, +/-0.3 V (bq25756.md, p.6)
VAC_OK = 4.2                # VAC operating minimum (bq25756.md section 4 and 5.x, p.7, p.8)
FSV_VF12 = (0.598, 0.670)   # FSV12100V at 12 A, 25 C typ / max (fsv12100v.md p.2); curve ends near 10 A (p.3)
FSV_IFSM = 220.0
# BAS21, Nexperia 1 July 2022 (bas21.md)
BAS21_IFSM_1US, BAS21_VR = 9.0, 200.0     # p.3
BAS21_VF_MAX = {0.1: 1.0, 0.2: 1.25}      # table maxima at 100 / 200 mA, 25 C (p.4)
BAS21_VF3 = {25: (0.74, 0.75), 150: (0.41, None)}   # Fig. 1 at 3 mA, typ / max [curve, +/-0.05 V] (bas21.md section 5, p.4)
ISC_STRING = 6.0            # string short-circuit current (pv_input.md inputs; DECISIONS D-004)

C_IN = N_POLY * C_POLY + N_CER * C_CER + C_SMALL
C_IN_LOW = N_POLY * C_POLY * 0.8 + N_CER * C_CER * 0.9 * (1 - CER_BIAS_40V)   # -20 % polymers, -10 % and biased ceramics, small parts not counted
Q_IN, Q_IN_LOW = C_IN * VPV, C_IN_LOW * VPV
tau_pulse = TD / math.log(2)            # exponential tail that is at 50 % after td
Q_PULSE = IPP * tau_pulse               # charge of one rated 10/1000 pulse [calc], rise ignored
rpar = RG_FEED * RG_DIS / (RG_FEED + RG_DIS)
DIV = RG_DIS / (RG_FEED + RG_DIS)
check("capacitance and charge of revision 1 are reproduced (125.0 uF, 4.50 mC)", abs(C_IN * 1e6 - 125.0) < 0.05 and abs(Q_IN * 1e3 - 4.50) < 0.005,
      "%.1f uF, %.2f mC" % (C_IN * 1e6, Q_IN * 1e3))
check("capacitors on the two sides of R101 add up to the total", abs(C_PV_SIDE + C_CONV_SIDE - C_IN) < 1e-9,
      "%.1f + %.1f uF" % (C_PV_SIDE * 1e6, C_CONV_SIDE * 1e6))


def vth_hot(t):
    """Minimum threshold at temperature: the typical curve of Diagram 10 scaled (ratio) and shifted (offset). Neither is a datasheet value."""
    typ_t, typ_25 = lin(VTH_T, t), lin(VTH_T, 25)
    return VTH[0] * typ_t / typ_25, VTH[0] - (typ_25 - typ_t), typ_t


def bas21_vf(t):
    """Typical at 3 mA, straight line between the 25 C and 150 C curve points."""
    return BAS21_VF3[25][0] + (BAS21_VF3[150][0] - BAS21_VF3[25][0]) * (t - 25) / 125.0


def tvs_v(i, k):
    return TVS_VBR[k] + (TVS_VC - TVS_VBR[k]) * i / IPP


CORN = {  # stress corners of Q201 at 25 C
    "least": dict(ciss=CISS[0], qgd=QGD[0], gfs=GFS[1], vth=VTH[2], tvs=0, cin=C_IN_LOW, neg_target=True),
    "typical": dict(ciss=CISS[0], qgd=QGD[0], gfs=GFS[1], vth=VTH[1], tvs=0, cin=C_IN, neg_target=True),
    "most": dict(ciss=CISS[1], qgd=QGD[1], gfs=GFS[0], vth=VTH[0], tvs=1, cin=C_IN, neg_target=False),
}


def as_drawn(ipk, c, dt=0.2e-6):
    """Circuit without D203. Surge = ipk x exp(-t / tau_pulse), a current source. Returns None if the capacitors swallow it."""
    if ipk * tau_pulse <= c["cin"] * VPV:
        return None
    t0 = -tau_pulse * math.log(1 - c["cin"] * VPV / (ipk * tau_pulse))   # capacitors empty
    t, vg, vds, phase = t0, VZ, 0.0, "on"
    e = e_m = 0.0
    t_on = t_m = t_tail = 0.0
    i_lin = ppk = None
    while True:
        i_s = ipk * math.exp(-t / tau_pulse)
        vp = c["vth"] + i_s / c["gfs"]
        i_body = i_s if phase != "tail" else max(min(i_s, c["gfs"] * (vg - c["vth"])), 0.0)
        vpos = -(2 * semilog(VSD_TYP, max(i_body, 1.0)) + i_body * R101) if (c["neg_target"] and i_body > 0.5) else 0.0
        ig = (vg - DIV * vpos) / rpar
        if phase == "on":
            vg -= ig * dt / c["ciss"]
            t_on += dt
            if vg <= vp:
                phase, i_lin = "miller", i_s
        elif phase == "miller":
            vg = vp
            vds = min(vds + ig * dt / (lin(CRSS, vds) * c["qgd"] / QGD[0]), tvs_v(i_s, c["tvs"]))
            e += vds * i_s * dt
            e_m += vds * i_s * dt
            ppk = max(ppk or 0.0, vds * i_s)
            t_m += dt
            if vds >= tvs_v(i_s, c["tvs"]):
                phase = "tail"
        else:
            i_f = min(i_s, c["gfs"] * (vg - c["vth"]))
            if i_f <= 0.0:
                break
            vcl = tvs_v(i_s - i_f, c["tvs"])
            e += vcl * i_f * dt
            ppk = max(ppk or 0.0, vcl * i_f)
            vg -= ig * dt / c["ciss"]
            t_tail += dt
        t += dt
        if t > 20e-3:
            break
    dwell = t_m + t_tail
    vcl = tvs_v(i_lin, c["tvs"])
    return dict(t0=t0, t_on=t_on, t_m=t_m, t_tail=t_tail, dwell=dwell, e=e, e_m=e_m, i_lin=i_lin, vcl=vcl, ppk=ppk,
                pmean=e / dwell, ieq=e / dwell / vcl, soa=loglog(SOA_100V, dwell), dtj=e / dwell * loglog(ZTH, dwell))


def with_d203(ipk, c):
    """Circuit with D203 (BAS21 from the gate to PV_POS). The gate follows PV_POS one diode drop above it."""
    if ipk * tau_pulse <= c["cin"] * VPV:
        return None
    t0 = -tau_pulse * math.log(1 - c["cin"] * VPV / (ipk * tau_pulse))
    i_s = ipk * math.exp(-t0 / tau_pulse)          # current when the node is nearly empty
    r_path = (BAS21_VF_MAX[0.2] - BAS21_VF_MAX[0.1]) / 0.1 + (RG[1] if c["tvs"] else RG[0])   # diode slope between its two table points + FET gate resistance
    t_m = math.sqrt(2 * r_path * c["qgd"] * c["cin"] / i_s)     # Miller charge leaves while PV_POS keeps falling at I / C
    i_d_pk = (i_s / c["cin"]) * t_m / r_path
    tau_x = c["cin"] / c["gfs"]                    # the FET then shuts itself: its own current is what discharges the node
    vcl = tvs_v(i_s, c["tvs"])
    e = vcl * i_s * (tau_x + 0.5 * t_m)
    width = tau_x + 0.5 * t_m                      # rectangle of the same energy at full current and clamp voltage
    return dict(t0=t0, i=i_s, t_m=t_m, tau_x=tau_x, e=e, vcl=vcl, width=width, i_d_pk=i_d_pk, dvdt=i_s / c["cin"],
                soa=loglog(SOA_100V, width), dtj=vcl * i_s * loglog(ZTH, width), t_total=t_m + 3 * tau_x)


P("# Negative-going surge on the PV input in daylight (critic 2026-12-01 M5) (calculation and proposal only)\n")
P("Generated by `state/calcs/pv_negative_surge.py`. Do not edit by hand. **Nothing in `state/intent/` is changed by this file.** "
  "[calc] = arithmetic here; [curve] = read by eye from a rendered datasheet figure; [model] = the hand model stated in the section. Nothing is measured, nothing is simulated in a circuit simulator.\n")
P("**Revision 2, 2 Dec 2026** (after `state/CRITIC/2026-12-02_b12_direct_and_pv_surge.md`, findings H4, M4 and L6). Revision 1 was the file of 2 Dec 2026, commit 5c4e44c. What changed:\n")
for x in [
    "NEW 3.1: Q201 as drawn leaves the on state slowly and stands the TVS clamp voltage in linear mode. Revision 1 stopped at \"the FET is still on\" and missed this, which is the larger hazard (H4).",
    "NEW 4.1: ACP to ACN (+/-0.3 V) with surge current flowing backwards through R101 (H4, last bullet).",
    "Section 5, option C: \"Yes by construction ... 0.6 V against 1.1 V minimum threshold\" was a 25 C figure with a round diode drop. Replaced by 5.1 to 5.4: turn-off time and energy with D203, the margin by temperature (0.1 to 0.35 V, not 0.5 V), the single-part failures D203 adds, and ACP to ACN (M4).",
    "Section 5, side effects: the sentence \"Q201 only needs to be on while PV+ is above about 13 V\" had no basis and is removed; the real statement is in 5.5. The reversed-string level of VAC is said plainly to be not computed.",
    "Section 2: the 57.5 A pulse is named for what it is here, a yardstick (the TVS's own rated pulse); the TVS does not conduct while Q201 is on. DC-bias loss and tolerance are now applied as a low figure beside the nominal one (L6).",
    "Section 4: the body-diode drop is taken at each current from Diagram 12 instead of the 40 A figure everywhere (L6).",
    "Section 5, option C cost: the peak diode current is tens of milliamps while the Miller charge leaves, not \"microamps to milliamps\".",
    "Section 6: the bench check of revision 1 (a 1 ohm short from 36 V) was not a negative surge; replaced by the review's capacitor-bank shot.",
    "NEW 7: what surge level the PV lead is designed for (none is defined) and the level at which each part reaches its limit. NEW 8: other circuits from documents on file. NEW 9: one list of ASSUMED / NOT ON FILE. NEW 10: the script's checks.",
    "Since revision 1, D203 has been put into `B02_pv_input.yaml` as a proposal (commit b3d0287). This file does not change it.",
]:
    P("- " + x)
P("")

# ------------------------------------------------------------------ 1
P("## 1. The case\n")
P("`pv_input.md` section 3 treats a negative surge with Q201 off (reversed string, or night). In daylight Q201 is ON (gate at the 12 V zener), "
  "so PV_NEG is board ground through its channel. A surge that drives PV+ below PV- then finds this path: "
  "GND, Q102 body diode, CHG_SW1, Q101 body diode, CHG_VIN, R101, PV_POS, F201, connector; and back in at PV-, through Q201 from drain to source, to GND. "
  "In Q201 this current runs drain to source, the direction its body diode blocks: only the channel carries it, so when the gate lets go the FET takes voltage. "
  "The bidirectional TVS D201 (breakdown 60.0 to 66.3 V) does not conduct while Q201 is on, because the body diodes hold the node at about two diode drops. "
  "Q104's body diode points from CHG_SW2 to the battery side and blocks the battery from holding the input up (review H4, first bullet). "
  f"The BQ25756 pins VAC (32, 33), ACP (30) and ACN (29) sit on PV_POS / CHG_VIN behind 10 ohm each; their absolute minimum is {VAC_MIN} V and ACP to ACN is limited to +/-{AC_DIFF} V "
  "(`bq25756.md` absolute maximum table, datasheet p.6).\n")

# ------------------------------------------------------------------ 2
P("## 2. What the input capacitors absorb first [calc]\n")
P(f"- Capacitance on PV_POS + CHG_VIN: {N_POLY} x 15 uF polymer + {N_CER} x 4.7 uF ceramic + 1.2 uF = {C_IN*1e6:.1f} uF nominal. "
  f"Low figure: {C_IN_LOW*1e6:.0f} uF (polymers at -20 %, `bulk_caps.md`; ceramics at -10 % and at the typical {CER_BIAS_40V*100:.0f} % DC-bias loss of the 40 V point, `bulk_caps.md` p.2 [curve]; the 1.2 uF of small parts not counted).")
P(f"- Of the nominal figure {C_PV_SIDE*1e6:.1f} uF is on the panel side of R101 (C101 to C103, C113, C114) and {C_CONV_SIDE*1e6:.1f} uF on the converter side (C104 to C112) (`B01_charger.yaml`).")
P(f"- Charge at the {VPV:.0f} V working point: {Q_IN*1e3:.2f} mC nominal, {Q_IN_LOW*1e3:.2f} mC low. The node cannot go negative until a surge has removed this charge.")
P(f"- Yardstick used below: one pulse of the TVS's own rating ({IPP} A, 10/1000 us, `5.0smdj54ca.md` p.3) carries about {Q_PULSE*1e3:.0f} mC (exponential tail, tau = td / ln 2 = {tau_pulse*1e6:.0f} us). "
  f"The capacitors hold {Q_IN/Q_PULSE*100:.1f} % of that. **The TVS does not conduct in this phase; 57.5 A is not a surge level the board is specified for (section 7), only the largest long pulse the TVS itself is rated to take once Q201 has opened.**")
i_ok_long = Q_IN / tau_pulse
t20 = 20e-6 / math.log(2)
P(f"- Largest 10/1000 us surge the capacitors swallow whole: {i_ok_long:.1f} A peak ({Q_IN_LOW/tau_pulse:.1f} A with the low figure). Largest 8/20 us surge (tau about {t20*1e6:.0f} us): {Q_IN/t20:.0f} A peak ({Q_IN_LOW/t20:.0f} A low).")
P(f"- At the full {IPP} A the capacitors are empty after about {Q_IN/IPP*1e6:.0f} us ({Q_IN_LOW/IPP*1e6:.0f} us low).\n")

# ------------------------------------------------------------------ 3
P("## 3. How long Q201 stays on, as drawn (no D203) [calc]\n")
P(f"The gate discharges through R201 parallel R202 = {rpar/1e3:.1f} k toward the collapsed PV+ node. Time for the gate to fall from {VZ:.0f} V to the threshold "
  "(target taken as 0 V, the moment PV+ reaches ground):\n")
rows = []
for c in CISS:
    tau = rpar * c
    ts = [tau * math.log(VZ / v) for v in (VTH[2], VTH[1], VTH[0])]
    rows.append([f"{c*1e12:.0f} pF", f"{tau*1e3:.2f} ms", f"{ts[0]*1e3:.2f} ms", f"{ts[1]*1e3:.2f} ms", f"{ts[2]*1e3:.2f} ms"])
table(["Ciss", "tau", "to VGS(th) max 2.3 V", "to VGS(th) typ 1.7 V", "to VGS(th) min 1.1 V"], rows)
P("Ciss is the 50 V figure (p.4). Diagram 11 (p.8) [curve] shows the typical Ciss rising only to about 2300 pF at 5 V and 2600 pF at 0 V, so the table's two rows bracket it. "
  "The true target is not 0 V: with the body diodes conducting PV+ sits near -2 V, and the gate heads for 0.909 x that, which shortens these times by about a tenth. Take 0.3 to 0.6 ms: "
  "the FET is still fully on for the whole front of the surge, and what happens when it lets go is 3.1.\n")

P("### 3.1 Q201 in linear mode while it lets go (review H4) [model]\n")
P("The gate does not jump from on to off. With a surge current I still flowing, the FET can carry it only while VGS is above VGS(th) + I / gfs. From there:\n")
P("1. **Miller phase.** The drain voltage rises from near zero to the TVS level. The gate is held at VGS(th) + I / gfs while the gate-drain charge (Qgd 6 nC typ, 8 nC max, p.4) leaves through the 90.9 k: "
  "that takes about Qgd x 90.9 k / VGS, some tenths of a millisecond. The FET carries the whole surge current at a rising voltage. The rise follows the typical Crss curve (Diagram 11, p.8) [curve], scaled by 8 / 6 in the most-stress corner: "
  "the drain spends most of this phase at a few volts and the last part of it climbing fast.")
P("2. **Tail.** VGS decays on from there to VGS(th) with the gate time constant. The FET carries gfs x (VGS - VGS(th)), a falling share; the rest goes to D201. The FET stands the clamp voltage.")
P("")
P(f"Model: surge = I x exp(-t / {tau_pulse*1e6:.0f} us) as a current source; gfs constant at {GFS[0]:.0f} S (min) or {GFS[1]:.0f} S (typ) (p.4, measured at 40 A; it is lower at small current, which stretches the tail); "
  f"D201 on a straight line from its breakdown ({TVS_VBR[0]:.1f} / {TVS_VBR[1]:.1f} V) to {TVS_VC} V at {IPP} A; 25 C thresholds. "
  "Corners: least stress = Ciss 2100 pF, Qgd 6 nC, gfs 73 S, VGS(th) 2.3 V, low capacitance; most stress = 2700 pF, 8 nC, 36 S, 1.1 V. A hot FET has a lower threshold (5.2) and sits beyond the most-stress corner.\n")
LEVELS = [5.0, 10.0, 20.0, 40.0, IPP]
rows = []
AD = {}
for ipk in LEVELS:
    for cn in ("least", "typical", "most"):
        r = as_drawn(ipk, CORN[cn])
        AD[(ipk, cn)] = r
        if r is None:
            rows.append([f"{ipk:.1f} A", cn, "swallowed by the capacitors", "", "", "", "", "", "", ""])
            continue
        rows.append([f"{ipk:.1f} A", cn, f"{r['i_lin']:.1f} A", f"{r['vcl']:.0f} V", f"{r['t_m']*1e6:.0f} + {r['t_tail']*1e6:.0f} = {r['dwell']*1e6:.0f} us",
                     f"{r['e']*1e3:.0f} mJ ({r['e_m']*1e3:.0f} in the Miller phase)", f"{r['ppk']:.0f} W", f"{r['ieq']:.1f} A",
                     f"{r['soa']:.2f} A", f"{r['ieq']/r['soa']:.1f} x over" if r['ieq'] > r['soa'] else f"inside ({r['ieq']/r['soa']*100:.0f} %)"])
table(["Surge peak (10/1000 us)", "Corner", "Current when the FET starts to limit", "Clamp level", "Dwell: Miller + tail", "Energy in Q201", "Peak power",
       "Same energy as a rectangle at the clamp voltage for the dwell", "SOA at 87 to 100 V for that pulse length, 25 C case [curve]", "Result"], rows)
r57 = {cn: AD[(IPP, cn)] for cn in ("least", "typical", "most")}
tail_lo = rpar * CISS[0] * math.log((VTH[2] + IPP / GFS[1]) / VTH[2])
tail_hi = rpar * CISS[1] * math.log((VTH[0] + IPP / GFS[0]) / VTH[0])
check("the tail alone at a constant 57.5 A reproduces the review's 56 to 220 us", abs(tail_lo * 1e6 - 56) < 3 and abs(tail_hi * 1e6 - 220) < 5,
      "%.0f to %.0f us" % (tail_lo * 1e6, tail_hi * 1e6))
check("as drawn, the rated 57.5 A pulse puts Q201 outside its safe operating area in every corner", all(r57[c]["ieq"] > r57[c]["soa"] for c in r57),
      ", ".join("%s %.1f A against %.2f A" % (c, r57[c]["ieq"], r57[c]["soa"]) for c in r57))
check("as drawn, the energy at 57.5 A is above the 55 mJ avalanche figure in every corner", all(r57[c]["e"] > EAS for c in r57),
      ", ".join("%s %.0f mJ" % (c, r57[c]["e"] * 1e3) for c in r57))
# largest surge that stays inside the SOA as drawn
LIM_AD = {}
for cn in ("least", "typical", "most"):
    best, ipk = None, 0.5
    while ipk <= 60.0:
        r = as_drawn(ipk, CORN[cn])
        if r is None or r["ieq"] <= r["soa"]:
            best = ipk
        else:
            break
        ipk += 0.25
    LIM_AD[cn] = best
P("How the table is read:")
P("- Safe operating area: Diagram 3 (p.6, rendered page) [curve, good to about +/-40 %], case at 25 C, single pulse, read where each line ends at 87 to 100 V: about 200 A for 1 us, 30 A for 10 us, 3 A for 100 us, 0.28 A for 1 ms, 0.085 A for 10 ms. "
  "Interpolated on the log axes for the dwell of each row. The review read 35 A, 4 A and 0.4 A at 80 to 90 V; same lines.")
P(f"- Avalanche rating: {EAS*1e3:.0f} mJ at 50 A (p.3). This is linear mode at 60 to 87 V, below the 100 V breakdown, so that figure is a scale for the energy, not the applicable rating; the applicable one is the SOA.")
P(f"- **At the yardstick pulse (57.5 A) the FET takes {r57['least']['e']*1e3:.0f} to {r57['most']['e']*1e3:.0f} mJ over {r57['least']['dwell']*1e6:.0f} to {r57['most']['dwell']*1e6:.0f} us "
  f"at up to {max(r57[c]['ppk'] for c in r57)/1e3:.1f} kW: {r57['least']['ieq']/r57['least']['soa']:.0f} to {r57['most']['ieq']/r57['most']['soa']:.0f} times outside the curve, "
  f"and {r57['least']['e']/EAS:.1f} to {r57['most']['e']/EAS:.1f} times the avalanche energy figure.** "
  f"Of that, {r57['least']['e_m']*1e3:.0f} to {r57['most']['e_m']*1e3:.0f} mJ falls in the Miller phase, which the review's 140 to 550 mJ (tail only, constant 57.5 A, gate heading for 0 V) did not count; the tail here is smaller than the review's because the surge has decayed to {r57['most']['i_lin']:.0f} to {r57['least']['i_lin']:.0f} A by then and the gate heads for a negative node in two of the corners.")
P(f"- Largest 10/1000 us surge for which the equivalent rectangle stays inside the 25 C curve: {min(LIM_AD.values()):.1f} to {max(LIM_AD.values()):.1f} A over the three corners [model]. "
  f"The capacitors swallow {Q_IN_LOW/tau_pulse:.1f} to {i_ok_long:.1f} A whole, so **as drawn, the window between \"nothing happens\" and \"Q201 outside its SOA\" is a few amps wide**, and narrower with a hot case (the curve is for 25 C; about half at 85 C if derated in a straight line to 150 C, ASSUMED). "
  "The review put the limit near 10 to 15 A; same range.")
P("- This is the long-surge case (10/1000 us class). An 8/20 us surge up to the level of section 2 is over before the gate has moved; then section 4 is the whole story.")
P("- What a failed Q201 does: shorted, it removes reverse-polarity protection with no sign; open, charging stops (review H4).\n")

# ------------------------------------------------------------------ 4
P("## 4. Pin voltage while the body diodes carry the surge, as drawn [calc]\n")
rows = []
for i in (10.0, 40.0, IPP):
    lo, hi = -2 * semilog(VSD_TYP, i), -2 * semilog(VSD_MAX, i)
    rows.append([f"{i:.1f} A", f"{lo:.2f} to {hi:.2f} V", f"{lo - i*R101:.2f} to {hi - i*R101:.2f} V", "outside", f"{i*R101:.3f} V ({i*R101/AC_DIFF*100:.0f} % of 0.3 V)"])
table(["Surge current after the capacitors are empty", "CHG_VIN (two body diodes, typ to max at that current, 25 C)", "PV_POS = VAC pin (adds R101)", "Against the -0.3 V limit", "ACP to ACN (4.1)"], rows)
P("Body-diode drop per current from Diagram 12 (p.8, rendered page) [curve]: typical 0.72 / 0.80 / 0.97 V and maximum 0.84 / 0.95 / 1.25 V at 1 / 10 / 100 A, 25 C, with the table's 0.9 / 1.1 V at 40 A (p.5). "
  "Hot diodes drop less (typical 0.66 V at 10 A, 150 C); the pins are outside -0.3 V at any temperature.\n")
P(f"So for any daylight negative surge that carries more than {Q_IN_LOW*1e3:.2f} to {Q_IN*1e3:.2f} mC before Q201 opens, VAC, ACP and ACN go to about -1.6 to -2.6 V "
  "for some tenths of a millisecond, and the seven polymer capacitors are reverse-biased by the same amount "
  f"(their reverse-voltage rating is NOT ON FILE). The body diodes themselves are inside their rating ({IS_PULSE:.0f} A diode pulse current, p.5). "
  "Then Q201 lets go as in 3.1, and D201 clamps PV- to PV+ at up to 87.1 V across Q201.\n")
P("### 4.1 ACP to ACN with surge current flowing backwards through R101 [calc]\n")
frac = C_CONV_SIDE / C_IN
att_tau_s, att_tau_f = t20, R_FILT * C_FILT
tstar = math.log(att_tau_s / att_tau_f) * att_tau_s * att_tau_f / (att_tau_s - att_tau_f)
att = att_tau_s / (att_tau_s - att_tau_f) * (math.exp(-tstar / att_tau_s) - math.exp(-tstar / att_tau_f))
i_lim_body = AC_DIFF / R101
i_lim_cap = AC_DIFF / (R101 * frac)
i_lim_820 = AC_DIFF / (R101 * frac * att)
rows = [
    ["Capacitors discharging (with or without D203)", f"{frac*100:.0f} % of the surge: the share of the capacitance that sits on the converter side of R101", f"{IPP*frac*R101:.3f} V ({IPP*frac*R101/AC_DIFF*100:.0f} %)", f"{i_lim_cap:.0f} A"],
    ["Body diodes conducting (as drawn only)", "the whole surge", f"{IPP*R101:.4f} V ({IPP*R101/AC_DIFF*100:.0f} %)", f"{i_lim_body:.0f} A"],
    [f"8/20 us surge the capacitors swallow ({Q_IN/t20:.0f} A)", f"{frac*100:.0f} %, then the 10R + 10R / 470 nF pin filter ({R_FILT*C_FILT*1e6:.1f} us) passes {att*100:.0f} % of the peak [calc]",
     f"{Q_IN/t20*frac*R101*att:.2f} V at the pins ({Q_IN/t20*frac*R101*att/AC_DIFF*100:.0f} %); {Q_IN/t20*frac*R101:.2f} V across R101", f"{i_lim_820:.0f} A"],
]
table(["Phase", "Current in R101, converter side to panel side", f"ACP to ACN at {IPP} A (limit +/-{AC_DIFF} V, p.6)", "Surge current at which 0.3 V is reached"], rows)
P("- The split by capacitance ignores the polymers' 40 mohm ESR (`bulk_caps.md`), which decides the split in the first microseconds. The pin filter does nothing for a phase that lasts 78 us or more.")
P(f"- As drawn the body-diode phase is at {IPP*R101/AC_DIFF*100:.0f} % of the limit at the yardstick pulse and over it above {i_lim_body:.0f} A, for 0.3 to 0.6 ms. With D203 that phase does not exist (5.1) and the limit moves to {i_lim_cap:.0f} A, above the TVS's own rating.")
P("- The same sense resistor sees the charging current of the capacitors in a positive surge. Not part of this file; `pv_input.md` does not cover it either.\n")
check("ACP to ACN at 57.5 A stays inside +/-0.3 V in the capacitor phase (the case that remains with D203)", IPP * frac * R101 < AC_DIFF, "%.3f V" % (IPP * frac * R101))
check("ACP to ACN at 57.5 A in the body-diode phase is inside the limit, by less than 10 %", 0.9 * AC_DIFF < IPP * R101 < AC_DIFF, "%.4f V" % (IPP * R101))

# ------------------------------------------------------------------ 5
P("## 5. Options\n")
m25 = (VTH[0] - BAS21_VF3[25][1], VTH[1] - BAS21_VF3[25][0])
table(["Option", "What it does", "Holds VAC above -0.3 V?", "Cost"], [
    [f"A. Fit D103 (FSV12100V, already on the board as a DNP footprint across Q102)", "takes over from one body diode", f"No: {FSV_VF12[0]} / {FSV_VF12[1]} V at 12 A plus Q101's body diode", "none"],
    [f"B. Schottky from GND (anode) to PV_POS (cathode) at the connector, FSV12100V (IFSM {FSV_IFSM:.0f} A)", "clamps the node at one Schottky drop",
     f"No at surge current ({FSV_VF12[0]} V typ at 12 A; above about 12 A NOT ON FILE); at the microamp level of a reversed string its drop is NOT ON FILE either",
     "1 part, TO-277; leaks up to 100 uA at 100 V 25 C and milliamps hot (`fsv12100v.md` concern 2), in daylight only. Does nothing for 3.1"],
    [f"**C. Small diode across R201, anode on the gate, cathode on PV_POS (D203 = BAS21, {BAS21_VR:.0f} V, on the BOM already as D402 / D432)**",
     "the gate follows PV+ down one diode drop above it; Q201 opens while the capacitors still hold a little charge, in microseconds instead of tenths of a millisecond (5.1); the surge then meets the blocking FET and D201",
     f"Yes on paper: PV_POS stops at VGS(th) minus the diode drop, {m25[0]:.2f} V (minimum threshold) to {m25[1]:.2f} V (typical) above ground at 25 C, 0.1 to 0.3 V with a minimum-threshold FET at 85 to 100 C (5.2). The minimum threshold when hot is an estimate, not a datasheet figure",
     f"1 SOT-23; peak diode current tens of milliamps while the Miller charge leaves (5.1) against {BAS21_IFSM_1US:.0f} A for 1 us (`bas21.md` p.3). Adds one single-part failure (5.3)"],
    ["D. Series resistance in the VAC pin feed", "limits pin current", "does not protect ACP / ACN, the capacitors or Q201; not shown in the datasheet", "not pursued"],
])

P("### 5.1 With D203: turn-off time, and where the surge current goes [model]\n")
P("1. **Capacitors discharge.** The surge flows through Q201's channel (fully on) and out of the input capacitors; the converter-side share passes R101 backwards (4.1). PV_POS falls at I / C. The gate stays at 12 V until PV_POS is below about 11.4 V, then follows it one diode drop higher.")
P("2. **Miller phase.** When the gate reaches VGS(th) + I / gfs the drain starts to rise. Qgd leaves through D203 into PV_POS, driven by PV_POS still falling: t = sqrt(2 x r x Qgd x C / I), r = the diode's slope between its two table points (2.5 ohm, p.4) plus the FET's gate resistance (1.0 / 1.5 ohm, p.4) [calc].")
P("3. **The FET shuts itself.** In saturation its own current is what still discharges the node, and the node is its gate drive: the current decays with tau = C / gfs. The rest of the surge moves to D201 at the same rate. PV_POS comes to rest at VGS(th) minus the diode drop, above ground (5.2).")
P("4. **D201 carries the rest of the surge** at 60 to 87.1 V, which is the waveform its rating is written for (`5.0smdj54ca.md` p.3). Q201 blocks that voltage plus what is left on PV_POS.")
P("")
rows = []
DD = {}
for ipk in LEVELS:
    for cn in ("least", "most"):
        r = with_d203(ipk, CORN[cn])
        DD[(ipk, cn)] = r
        if r is None:
            rows.append([f"{ipk:.1f} A", cn, "swallowed by the capacitors", "", "", "", "", "", "", ""])
            continue
        rows.append([f"{ipk:.1f} A", cn, f"{r['i']:.1f} A after {r['t0']*1e6:.0f} us", f"{r['dvdt']/1e6:.2f} V/us", f"{r['t_m']*1e6:.2f} us, {r['i_d_pk']*1e3:.0f} mA peak in D203",
                     f"{r['tau_x']*1e6:.1f} us", f"{r['e']*1e3:.1f} mJ ({r['e']/EAS*100:.0f} % of 55 mJ)", f"{r['width']*1e6:.1f} us", f"{r['soa']:.0f} A",
                     f"{r['i']/r['soa']*100:.0f} % at 25 C; {r['i']/(r['soa']*(TJ_MAX-85)/(TJ_MAX-25))*100:.0f} % at an 85 C case"])
table(["Surge peak (10/1000 us)", "Corner", "Current when the FET starts to limit", "PV_POS slope", "Miller phase", "Decay time constant C / gfs", "Energy in Q201",
       "Rectangle of the same energy at full current and clamp voltage", "SOA for that pulse length, 87 to 100 V, 25 C case [curve]", "Current against the SOA"], rows)
d57 = {cn: DD[(IPP, cn)] for cn in ("least", "most")}
check("with D203, the 57.5 A pulse keeps Q201 inside the 25 C safe operating area in both corners", all(d57[c]["i"] <= d57[c]["soa"] for c in d57),
      ", ".join("%s %.0f A of %.0f A" % (c, d57[c]["i"], d57[c]["soa"]) for c in d57))
check("with D203, the energy in Q201 at 57.5 A is below the 55 mJ avalanche figure", all(d57[c]["e"] < EAS for c in d57),
      ", ".join("%s %.1f mJ" % (c, d57[c]["e"] * 1e3) for c in d57))
check("D203 peak current is inside its 9 A, 1 us rating by a factor of 10 or more", max(r["i_d_pk"] for r in DD.values() if r) * 10 < BAS21_IFSM_1US,
      "%.0f mA" % (max(r["i_d_pk"] for r in DD.values() if r) * 1e3))
derate85 = (TJ_MAX - 85) / (TJ_MAX - 25)
lim_hot = {cn: d57[cn]["soa"] * derate85 for cn in d57}
P(f"- Turn-off takes {d57['least']['t_m']*1e6 + 3*d57['least']['tau_x']*1e6:.0f} to {d57['most']['t_m']*1e6 + 3*d57['most']['tau_x']*1e6:.0f} us (Miller phase plus three time constants) against 300 to 900 us as drawn. "
  f"Energy at the yardstick pulse {d57['least']['e']*1e3:.0f} to {d57['most']['e']*1e3:.0f} mJ against {r57['least']['e']*1e3:.0f} to {r57['most']['e']*1e3:.0f} mJ as drawn. The review's hand figure was about 11 mJ at most; the most-stress corner here uses the minimum gfs and comes out higher.")
P(f"- **25 C case: inside the SOA at every level up to the TVS's rating, at {d57['least']['i']/d57['least']['soa']*100:.0f} to {d57['most']['i']/d57['most']['soa']*100:.0f} % at 57.5 A.** "
  f"Hot case: the datasheet gives no SOA derating rule. With the usual straight line to zero at {TJ_MAX:.0f} C (ASSUMED) the curve is at {derate85*100:.0f} % at an 85 C case: "
  f"the most-stress corner is then inside up to about {lim_hot['most']:.0f} A and the least-stress corner up to about {lim_hot['least']:.0f} A. **Above about {lim_hot['most']:.0f} A with a hot FET: not shown to hold.** "
  f"For scale, D201's own rating at 85 C ambient is {IPP*TVS_DERATE[85]:.0f} A (Fig. 2, `5.0smdj54ca.md`).")
P(f"- Transient thermal impedance (Diagram 4, p.6) [curve] as a second view: {d57['most']['vcl']*d57['most']['i']/1e3:.1f} kW for {d57['most']['width']*1e6:.1f} us x {loglog(ZTH, d57['most']['width']):.3f} K/W = {d57['most']['dtj']:.0f} K of junction rise in the most-stress corner at 57.5 A [calc]: "
  f"from 25 C fine, from 85 C it ends at {85 + d57['most']['dtj']:.0f} C against {TJ_MAX:.0f} C. Same conclusion.")
P("- Q201 after it has opened: D201's clamp plus the 0.1 to 1 V left on PV_POS, 88 V at 57.5 A: 88 % of 100 V. Inside the absolute maximum, **outside the 80 % rule above 38 A** (`pv_input.md` section 2; D-011 item 4 asks for that exception). D203 does not change this.")
P("- gfs is taken constant. At the end of the decay the real gfs is lower and the last amps take longer at low power; not modelled.\n")

P("### 5.2 Gate margin, hot (review M4) [calc]\n")
P("What has to hold: when PV_POS reaches 0 V the gate is one D203 drop above it, and that must be below Q201's threshold, or the FET still conducts and pulls the node through the body diodes. Margin = VGS(th) - VF(D203). It is also the voltage at which PV_POS comes to rest.\n")
rows = []
MARG = {}
for t in (25, 60, 85, 100):
    ratio, offs, typ = vth_hot(t)
    vf = bas21_vf(t)
    vfm = vf + (BAS21_VF3[25][1] - BAS21_VF3[25][0])
    MARG[t] = (offs - vfm, ratio - vfm, typ - vf)
    rows.append([f"{t} C", f"{typ:.2f} V", f"{offs:.2f} to {ratio:.2f} V" if t != 25 else f"{VTH[0]:.2f} V (table, p.4)", f"{vf:.2f} V typ, {vfm:.2f} V max",
                 f"**{offs - vfm:.2f} to {ratio - vfm:.2f} V**" if t != 25 else f"**{VTH[0] - vfm:.2f} V**", f"{typ - vf:.2f} V", f"{offs - vfm - VAC_MIN:.2f} V or more"])
table(["Junction", "VGS(th) typical (Diagram 10, p.8) [curve]", "VGS(th) minimum: typical curve shifted / scaled from the 1.1 V table value (an estimate)", "D203 drop at 3 mA (`bas21.md` Fig. 1, p.4) [curve, +/-0.05 V]",
       "Margin, minimum-threshold FET", "Margin, typical FET", "PV_POS resting level above the -0.3 V pin limit"], rows)
check("the gate margin with a minimum-threshold FET stays positive up to 100 C on both estimates", MARG[100][0] > 0.0, "%.2f to %.2f V at 100 C" % (MARG[100][0], MARG[100][1]))
check("the 25 C margin is below the 0.5 V that revision 1 stated", MARG[25][1] < 0.5, "%.2f V" % MARG[25][1])
P(f"- **Corrected figure: {MARG[100][0]:.2f} to {MARG[25][1]:.2f} V with a minimum-threshold FET between 100 C and 25 C, not 0.5 V.** Revision 1 subtracted a round 0.6 V from the 25 C minimum. The review's 0.1 to 0.4 V is confirmed.")
P("- The threshold falls about 5.9 mV per kelvin (Diagram 10); the diode's drop falls about 2.6 mV per kelvin (between its 25 C and 150 C curves). The margin therefore shrinks by about 3 mV per kelvin and reaches zero for a minimum-threshold FET near "
  f"{25 + MARG[25][1] / ((lin(VTH_T, 25) - lin(VTH_T, 125)) / 100.0 - (BAS21_VF3[25][0] - BAS21_VF3[150][0]) / 125.0):.0f} C on the shifted estimate [calc].")
P("- **A minimum threshold when hot is NOT ON FILE**: the datasheet gives the 25 C limits (p.4) and one typical curve. The two estimates are mine; the review's \"about 0.8 V at 100 C\" is the scaled one.")
P("- The diode drop is taken at 3 mA, the smallest current the curve can be read at; the current is 0.2 to 1.3 mA while the node falls (Ciss x dV/dt) and microamps at rest, where the drop is lower and the margin larger. Its figure at microamps is NOT ON FILE. "
  "During the Miller phase the current is tens of milliamps and the drop up to about 1 V; PV_POS is then still 1 to 2 V above ground, so that is not where the margin is set.")
P("- The margin is to the FET conducting 49 uA (the threshold's test current, p.4), not amps. A slightly negative margin would mean a weak pull on the node, not a short.\n")

P("### 5.3 The single-part failures D203 adds [calc]\n")
table(["Failure", "What happens", "Seen by anything?"], [
    ["D203 shorted", f"PV+ is on the gate net with no series resistance. D202 (12 V, 500 mW, `bzt52c12.md` section 3) takes whatever the string delivers: up to {ISC_STRING:.0f} A at 12 V = {ISC_STRING*VZ:.0f} W [calc] until it fails. "
     "If it fails short, the string is shorted through D202 and D203 (F201 is 10 A and never opens on a 6 A string): no charging, two small parts carrying the string's current. "
     f"If it fails open, the gate goes to PV+, up to {VOC_COLD:.0f} V against a +/-20 V rating (p.3): Q201's gate oxide fails",
     "charging stops (PV voltage collapses or Q201 dies); no dedicated signal"],
    ["D203 open (or a dry joint)", "the circuit is revision 1's again: slow turn-off, 3.1 and 4 apply in the next long negative surge", "no. Normal operation is identical; a latent fault. The bench shot of section 6 is the only test, per board"],
    ["D203 leaky", "leakage 100 nA max at 200 V and 25 C, 4.2 uA at 85 C (`bas21.md` section 5, Fig. 2) adds to the 0.24 to 0.4 mA in R201", "no effect"],
])
P("A resistor in series with D203 would limit the shorted case but costs margin: the gate then lags PV_POS by I x R on top of the diode drop (1 k x 1.2 mA = 1.2 V at 57.5 A [calc]), more than the whole margin of 5.2. Two diodes in series double the drop. Neither is proposed. "
  f"The diode works at {TVS_VC - VZ:.0f} V of its {BAS21_VR:.0f} V ({(TVS_VC - VZ)/BAS21_VR*100:.0f} %) at the clamp and at microamps to milliamps; a short is not a likely failure, but it is a new one and the owner should see it.\n")
check("D203 reverse voltage at the clamp is inside 80 % of its rating", (TVS_VC - VZ) < 0.8 * BAS21_VR, "%.1f V of %.0f V" % (TVS_VC - VZ, BAS21_VR))

P("### 5.4 ACP to ACN with D203\n")
P(f"Section 4.1: only the capacitor phase remains. {IPP*frac*R101:.3f} V at the yardstick pulse ({IPP*frac*R101/AC_DIFF*100:.0f} % of 0.3 V), 0.3 V at {i_lim_cap:.0f} A, which is beyond D201's rating. Holds on paper up to the TVS rating.\n")

P("### 5.5 Other states with D203 (side effects)\n")
P("- Normal running: the diode is reverse-biased by PV+ minus 12 V (24 to 40 V); leakage as in 5.3. No effect.")
P(f"- Dawn, dusk, cloud edge, MPPT sweep: in steady state the gate is the lower of 12 V and 0.909 x PV+ with or without the diode (R201 / R202). The FET is driven to 4.5 V or more, the level its on-resistance is specified at (p.4), for PV+ above {4.5/DIV:.1f} V; "
  f"the charger's input floor is {VAC_OK} V (`bq25756.md`, p.7, p.8). Below the threshold the body diode carries the return current (source to drain), as it does at dawn today. On a fast dip the gate now follows at once instead of after 0.2 ms; nothing breaks (review M4). "
  "The sentence of revision 1 about \"13 V\" is withdrawn: 13.2 V is only where the zener starts to clamp.")
P("- Start-up from a dark panel: gate rises through R201 as before (the diode is reverse-biased while PV+ is above the gate).")
P("- Positive surge with the gate at 12 V: the diode stands 87.1 - 12 = 75.1 V of its 200 V.")
P("- Reversed string: gate near -0.6 V through D202, Q201 off, body diode blocking. D203 in series with D202 from GND to PV_POS is one more path in parallel with the two body diodes. "
  "**The level of VAC is still not computed and cannot be from data on file**: Q201's leakage (1 uA max at 25 C, 100 uA at 125 C, p.4) returns through junctions whose drop at microamps is NOT ON FILE; it is some tenths of a volt below ground, against -0.3 V, for as long as the string is reversed. "
  "D203 does nothing for it. Option B, or a small 100 V Schottky from GND to PV_POS (`refs/datasheets/pmeg10010elr.pdf` and `b1100.pdf` are on file, not read for this), would; its drop at microamps has to be read first.\n")

# ------------------------------------------------------------------ 6
P("## 6. Proposal\n")
P("**Keep option C (D203, one BAS21 across R201), now in `B02_pv_input.yaml` as a proposal, with three conditions.** It removes both hazards of the circuit as drawn (pins at -2 V in section 4, Q201 far outside its SOA in 3.1) and is the only option of section 5 that touches the second one. Conditions:\n")
P(f"1. The owner sets a surge level for the PV lead (section 7). On paper the D203 circuit holds to the TVS's 57.5 A with a 25 C FET and to about {lim_hot['most']:.0f} A with an 85 C FET in the worst corner; above that it is not shown to hold.")
P("2. The owner accepts the new single-part failure of 5.3 (or asks for a different part: none on file does better, section 8).")
P("3. The bench shot below is run before the order (it needs a BQ25756 evaluation board or the first article, one BSC070N10LS5, the gate network and the TVS).")
P("")
P("Still open and not closed by C: 88 % of rating on Q201 above 38 A (D-011 exception); the reversed-string level of VAC (5.5); the hot minimum threshold (5.2). Option B stays on offer for the reversed-string level only.\n")
P("**Bench shot (replaces revision 1's, which shorted the input through 1 ohm and was not a negative surge):** PV input at 36 V from a supply through a diode, input capacitors charged, charger running. "
  "Discharge a capacitor bank charged to 36 V or more into the input **reversed** (bank + to PV-, bank - to PV+) through 0.5 to 1 ohm (the review's shot): 72 to 144 A at the first instant while the input capacitors still hold 36 V, 36 to 72 A once they are empty, tens of millicoulombs if the bank is a few thousand microfarads [calc]. "
  "Scope: PV_POS to GND at the VAC pin, Q201 gate to source, Q201 drain to source, current in the lead; ACP to ACN differentially. Pass: PV_POS never below -0.3 V; the gate below Q201's threshold while PV_POS is still above ground; the FET current gone within 20 us of the drain starting to rise; "
  "ACP to ACN inside +/-0.3 V. A 36 V bank cannot reach D201's breakdown (60 V): Q201 then stands about 36 V, not 87 V, so this shot proves the gate and the pins, not the SOA figure of 5.1; that needs a bank above about 70 V or a surge generator, on a sacrificial board. Repeat with Q201 heated to 85 to 100 C (hot-air), and once with D203 lifted to see the difference (expect Q201 to be damaged in that run: last, on a sacrificial part).\n")

# ------------------------------------------------------------------ 7
P("## 7. What surge level the PV lead is designed for\n")
P("**None is defined.** What the repo says:\n")
table(["Where", "What it says"], [
    ["`state/SPEC.md` 1.2, block B2 (and the ground truth, same row)", "\"Survive lightning surge on a long tree cable, wrong polarity, night backfeed\"; rule: TVS stand-off at least 1.1 x cold Voc and clamp at or below the BQ25756 absolute maximum. No waveform, no amplitude"],
    ["`state/requirements.json` PRT-001", "\"PV TVS standoff/clamp calc saved and within charger abs max.\" Not passing, no evidence path. No level"],
    ["`state/requirements.json` REL-005", "\"ESD/TVS protection on every line that leaves the enclosure.\" No level"],
    ["`state/DECISIONS.md` D-011 (PROPOSED)", "5 kW bidirectional TVS, 54 V stand-off; exceptions asked: BQ25756 over 80 % of rating in a surge, 100 V parts over 80 % \"above 38 A of surge\""],
    ["`state/calcs/pv_input.md` inputs and open item 1", "\"Surge the board must survive: NOT DEFINED anywhere. An external arrester at the cable entry is approved (D-004) but its type and let-through are not chosen\"; the board TVS holds the charger inside 85 V up to 52 A at 25 C, 41 A at 85 C; \"anything larger is the external arrester's job\""],
    ["`pv_input.md` open item 2", "no 8/20 us rating or clamp curve in any TVS sheet read"],
])
P("So the owner has to choose. The table gives, for a 10/1000 us current pulse on the PV lead, the level at which each part reaches its limit [calc / model, 25 C unless said]:\n")
rows = [
    ["Negative, daylight", "input capacitors swallow it whole, nothing else happens", f"{Q_IN_LOW/tau_pulse:.1f} to {i_ok_long:.1f} A (8/20 us: {Q_IN_LOW/t20:.0f} to {Q_IN/t20:.0f} A)", "section 2"],
    ["Negative, daylight, **as drawn**", "VAC / ACP / ACN below -0.3 V; polymer capacitors reverse-biased", "anything above the line before", "section 4"],
    ["Negative, daylight, **as drawn**", "Q201 outside its SOA while it lets go", f"{min(LIM_AD.values()):.1f} to {max(LIM_AD.values()):.1f} A", "3.1"],
    ["Negative, daylight, **as drawn**", "ACP to ACN 0.3 V", f"{i_lim_body:.0f} A", "4.1"],
    ["Negative, daylight, **with D203**", "Q201 SOA during the microseconds of turn-off, 85 C case (derating ASSUMED)", f"about {lim_hot['most']:.0f} to {lim_hot['least']:.0f} A", "5.1"],
    ["Negative, daylight, **with D203**", "Q201 SOA, 25 C case", f"{d57['most']['soa']:.0f} to {d57['least']['soa']:.0f} A: above the TVS rating", "5.1"],
    ["Negative, daylight, **with D203**", "ACP to ACN 0.3 V (capacitor phase)", f"{i_lim_cap:.0f} A (8/20 us: {i_lim_820:.0f} A at the pins)", "4.1"],
    ["Either polarity, Q201 off or opened", "100 V parts at 80 % (80 V): Q201, charger FETs, capacitors", "38 A", "`pv_input.md` section 2"],
    ["Positive", "BQ25756 pins at 85 V absolute maximum", "52 A at 25 C, 41 A with the TVS at 85 C", "`pv_input.md` section 2"],
    ["Either polarity", f"D201 at its rated pulse; derated {TVS_DERATE[45]*100:.0f} % at 45 C, {TVS_DERATE[60]*100:.0f} % at 60 C, {TVS_DERATE[85]*100:.0f} % at 85 C ambient (Fig. 2)",
     f"{IPP} A; {IPP*TVS_DERATE[45]:.0f} / {IPP*TVS_DERATE[60]:.0f} / {IPP*TVS_DERATE[85]:.0f} A", "`5.0smdj54ca.md` p.3, p.4"],
    ["Either polarity", "Q201 at 100 V absolute maximum", "not reached inside the TVS rating (87.1 V + 1 V)", "5.1"],
]
table(["Surge", "Limit reached", "At a peak of", "Section"], rows)
P(f"Reading: with D203 the first limits met are the 80 % rule (38 A), the hot FET during turn-off (about {lim_hot['most']:.0f} A worst corner) and the hot TVS ({IPP*TVS_DERATE[85]:.0f} to {IPP*TVS_DERATE[45]:.0f} A): "
  "**a design level of about 30 A at 10/1000 us at the board, with the rest left to the external arrester, is what the parts support on paper.** Without D203 the level is the 3 A the capacitors swallow. "
  "Whether 30 A at the board is enough for \"lightning on a long tree cable\" depends on the arrester (type and let-through not chosen, `pv_input.md` open item 1) and is not a calculation this repo can make.\n")

# ------------------------------------------------------------------ 8
P("## 8. Would a different, better-known circuit do this job with parts whose ratings fit? (documents on file only)\n")
P("The present circuit is the low-side N-FET of a reverse-battery note (the review names TI SLVA139 Figure 2; `pv_input.md` cites TI SLVAE57B Fig. 4-8). It is a reverse-polarity circuit; neither note is on file in full, and nothing on file presents it as a surge circuit.\n")
table(["Circuit", "Document on file", "Ratings against this input (87.1 V clamp, -87.1 V in a negative surge)", "Verdict"], [
    ["Series ideal-diode controller in the positive line, LM74700-Q1", "`lm74700-q1.md` (ANODE +/-65 V, p.5; reverse turn-off 0.45 us typ / 0.75 us max, p.7, quoted by the review)", "65 V is below the TVS breakdown (60.0 to 66.3 V)", "does not fit (D-011 item 2)"],
    ["Same, LM7480x-Q1 / LM749x0-Q1", "`lm7480-q1.md`, `lm74910-q1.md` (A -65 / 70 V, p.5; 74 V for the H part)", "70 to 74 V against 87.1 V", "does not fit"],
    ["Same, LM5050-1", "`lm5050-1.md` (IN, OUT, VS 100 V; every pin -0.3 V minimum to its ground, p.4; gate off in 25 to 350 ns, p.6)",
     "positive surge fits. Negative: needs TI's Figure 31 floating-ground circuit (two more Schottkys, p.20), and draws about 3.5 mA at night (`lm5050-1.md` verdict, F-18)", "not better: see the next row as well"],
    ["Any series blocking FET in the positive line that opens at once", "[calc]",
     f"it opens with the input capacitors still charged, so it stands their voltage plus the clamp: {VPV:.0f} to {VOC_COLD:.0f} V + 87.1 V = {VPV + TVS_VC:.0f} to {VOC_COLD + TVS_VC:.0f} V. The 100 V FETs and the 100 V controller do not fit; no 150 V FET or controller is on file",
     "does not fit with parts on file"],
    ["Low-side FET with its gate from the converter's low-side driver through a diode, 1 M gate to rail (Libre Solar MPPT 2420)", "`state/refs/OPEN_HARDWARE_REFERENCES.md` section 2.1 (line 136)",
     "same FET position as ours; gate discharge through 1 M is slower than ours. Its own page limits it to \"around 70 V\" open-circuit voltage", "not a surge circuit either; not better"],
    ["**Low-side FET with a fast gate discharge (ours + D203)**", "this file", "the FET opens after the capacitors have emptied through it, so it stands the clamp plus about 1 V: 88 V of 100 V", "fits the absolute maximum, not the 80 % rule above 38 A"],
    ["Gate discharge by a transistor instead of a diode: BSS84L as a follower (source on the gate, gate on PV_POS)", "`bss84l.md` (VGS(th) -0.9 to -2.0 V; VGS +/-20 V, p.2)",
     "leaves the gate up to 2.0 V above PV_POS, above Q201's 1.1 V minimum; its gate would see 24 to 75 V in normal running", "does not fit"],
    ["Same with MMBT3904L or NX138BK", "`mmbt3904l.md` (VEBO 6 V, p.1), `nx138bk.md` (VGS +/-20 V, p.3)", "an NPN or N-FET can only act once PV_POS is a junction drop below ground, which is already past -0.3 V; emitter-base and gate ratings are exceeded by the normal 36 to 87 V", "does not fit"],
])
P("**Answer: no circuit on file does this job better with parts whose ratings fit.** The series ideal-diode approach, which is the usual one in charger front ends (review, item 2), fails here on voltage twice over: on the controller's rating, and on the blocking FET, which would see the capacitor voltage plus the clamp. "
  "The low-side FET with a fast gate is the form that fits a 100 V FET, because it lets the capacitors discharge before it opens.\n")
P("To be fetched before anyone concludes more:")
for x in [
    "TI SLVA139 (reverse current / battery protection circuits) and TI SLVAE57B in full (only a keyword scan and p.17, p.18 are recorded in `state/refs/VENDOR_REFERENCE_DESIGNS.md`): what, if anything, they say about turn-off speed of the low-side FET.",
    "TI TIDA-010042 design guide (TIDUEJ8): what TI's own MPPT reference uses on the panel side (the review could not confirm it).",
    "A datasheet for a reverse-tolerant ideal-diode or surge-stopper controller rated 100 V or more on both sides of ground, and for a 150 V FET, if the series approach is to be looked at again.",
    "A 100 V small-signal PNP datasheet, if a follower with current gain is wanted in place of D203 (same one-junction drop, lower impedance). None is on file.",
    "The reverse-voltage rating of the 100SXV15M polymer capacitors, and a minimum-threshold-against-temperature figure for the BSC070N10LS5 (from Infineon; the sheet has the typical curve only).",
]:
    P("- " + x)
P("")

# ------------------------------------------------------------------ 9
P("## 9. ASSUMED and NOT ON FILE (one list)\n")
for x in [
    "**The surge level: NOT DEFINED** (section 7). The 57.5 A, 10/1000 us pulse is the TVS's own rating, used as a yardstick. The surge is modelled as a current source with an exponential tail; its source voltage and impedance are not on file.",
    "**BSC070N10LS5 minimum VGS(th) above 25 C: NOT ON FILE.** Estimated from the typical curve (shifted and scaled). Decides the margin of 5.2.",
    "**SOA derating with case temperature: NOT ON FILE**; a straight line to zero at 150 C is ASSUMED. Decides the hot limit of 5.1 and section 7. The SOA itself is read by eye from Diagram 3, +/-40 %, at the 87 to 100 V end of each line.",
    "gfs is the 40 A figure (36 min / 73 typ S) used as a constant; the FET temperature in service is not on file (the review's 85 to 100 C is used).",
    "Qgd is the 50 V, 40 A figure (6 / 8 nC) used for a swing to 60 to 87 V; Ciss at low VDS from the typical Diagram 11.",
    "**BAS21 forward drop at 0.2 to 1.3 mA and at microamps, and its maximum when hot: NOT ON FILE**; the 3 mA curve points (+/-0.05 V) and a straight line between 25 C and 150 C are used. Its slope resistance is taken from the two table maxima.",
    "D201 between its breakdown and its clamp: a straight line between two table points, not a curve. No 8/20 us data.",
    "Polymer capacitor reverse-voltage rating: NOT ON FILE. DC-bias loss of the 4.7 uF X7S at 36 V: the 40 V typical point is used; the 1 uF and 100 nF parts are not derated (no data).",
    "Body-diode drops are Diagram 12 read by eye; Schottky (FSV12100V) drop above about 12 A and at microamps: NOT ON FILE.",
    "Reversed-string level of VAC: not computed, data NOT ON FILE (5.5).",
    "What the BQ25756 does while its input collapses during the surge (it is switching, Q104 held on in buck mode): not in the datasheet notes; not modelled. The converter's own draw from the capacitors is ignored (it shortens the capacitor phase slightly).",
    "Capacitor ESR and lead inductance are not in the model; the split of surge current across R101 is by capacitance only.",
    "BZT52C12 surge capability (for the D203-short case): NOT ON FILE (`bzt52c12.md` section 12).",
]:
    P("- " + x)
P("")

# ------------------------------------------------------------------ 10
P("## 10. Checks made by the script (it stops with an error if one fails)\n")
table(["Check", "Result", "Figures"], [[n, "pass" if ok else "FAIL", d] for n, ok, d in CHECKS])
P("Computed verdicts that are not assertions because the limit is already exceeded or cannot be shown, and are reported as such: VAC / ACP / ACN below -0.3 V as drawn (section 4); Q201 over the 80 % rule above 38 A (5.1); "
  "Q201 with D203 and a hot case above the level of 5.1; the reversed-string level of VAC (5.5).")

pathlib.Path(__file__).with_suffix(".md").write_text("\n".join(out) + "\n")
print("written", len(out), "lines;", len(CHECKS), "checks passed;", f"C_in {C_IN*1e6:.1f} uF, Q_in {Q_IN*1e3:.2f} mC, pulse {Q_PULSE*1e3:.0f} mC")
