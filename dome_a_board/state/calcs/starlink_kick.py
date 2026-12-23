#!/usr/bin/env python3
"""Short at the far end of the Starlink lead: peak current, lead energy and the negative kick on LM74910-Q1 OUT.
Critic 2026-12-02 (b12_direct_and_pv_surge) finding H2. Output: state/calcs/starlink_kick.md

Calculation and proposal only: nothing in state/intent/ is changed by this file.
Every constant names the repo file and the datasheet page it comes from. [calc] = arithmetic here, [curve] = read by eye
from a figure, [model] = result of the lumped model of section 2. ASSUMED and NOT ON FILE figures are collected in section 9.
The script stops with an error if a rule the conclusions rest on breaks; the checks are listed in section 10.
"""
import math
import pathlib

OUT = pathlib.Path(__file__).with_suffix(".md")
L = []
A = L.append
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    assert ok, "CHECK FAILED: %s %s" % (name, detail)


def table(head, rows):
    o = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        o.append("| " + " | ".join(str(c) for c in r) + " |")
    return o


def rng(a, b, f="%.0f", unit=""):
    return (f + " to " + f) % (a, b) + unit


# ------------------------------------------------------------------ inputs
# LM74910-Q1, SNOSDE6C (state/datasheets/lm74910-q1.md; refs/datasheets/lm74910-q1.pdf)
I_ISCP = (9.5e-6, 10.5e-6, 12e-6)        # ISCP bias current min / typ / max (p.7)
V_SCP = (17.86e-3, 20e-3, 22.77e-3)      # SCP threshold with RISCP = 0 (p.8)
T_SCP = (3.0e-6, 5.5e-6)                 # tSCP_DLY typ / max, 0 to 100 mV step, CGS = 4.7 nF (p.10); no minimum given
I_HG_SINK = (0.128, 0.180)               # HGATE sink current min / typ (p.9; condition printed there: V(OV) > V(OVR))
OUT_MIN = -1.0                           # OUT, VS, CS+, CS-, ISCP, SLEEP_OV to GND absolute minimum (p.5)
CS_DIFF = 0.3                            # ISCP, CS+ to CS- absolute maximum +/-0.3 V (p.5)
OUT_VS = (-65.0, 5.0)                    # OUT to VS (p.5)
HG_OUT = (-0.3, 15.0)                    # HGATE to OUT (p.5)
# SQJA36EP, Vishay 76588 Rev. E (state/datasheets/sqja36ep.md; refs/datasheets/sqja36ep.pdf)
RDS = (1.03e-3, 1.90e-3)                 # typ 25 C / max 125 C at VGS 10 V (p.2)
QG = (86e-9, 107e-9)                     # total gate charge at 10 V typ / max (p.2)
QGS, QGD = 23.6e-9, 6e-9                 # typ (p.2)
IDM, IS_CONT = 600.0, 324.0              # pulsed drain current, continuous source (diode) current (p.1)
IAS, EAS = 48.0, 115e-3                  # single-pulse avalanche current / energy, L = 0.1 mH (p.1)
BVDSS_MIN = 40.0                         # (p.2)
BVDSS_TYP25 = 49.3                       # [curve] "Drain Source Breakdown vs. Junction Temperature", 1 mA, 25 C (p.4, rendered page)
VSD_MAX15 = 1.1                          # body diode max at 15 A (p.2)
# body diode typical, "Source Drain Diode Forward Voltage" (p.4, rendered page) [curve]; the plot ends at 100 A
VSD_25 = [(1.0, 0.66), (10.0, 0.74), (100.0, 0.86)]
VSD_150 = [(1.0, 0.43), (10.0, 0.52), (100.0, 0.70)]
# SS54, MDD Rev 2024A4 (state/datasheets/ss54.md; refs/datasheets/ss54_mdd.pdf)
SS54_VF = [(0.5, 0.25), (1, 0.31), (2, 0.39), (3, 0.45), (5, 0.54), (10, 0.70), (20, 1.00)]   # Fig. 3 typical (p.2) [curve]; ends at 20 A
SS54_IFSM, SS54_T = 120.0, 8.3e-3        # 8.3 ms single half sine (p.1); no rating against pulse width (ss54.md section 12)
# FSV12100V, onsemi Rev. 4 (state/datasheets/fsv12100v.md)
FSV_VF12 = (0.598, 0.670)                # 12 A, 25 C typ / max (p.2); Fig. 4 ends near 10 A (p.3)
FSV_IFSM = 220.0                         # (p.1)
# sense resistor and link (state/datasheets/css2h-2512k-2l00f.md, css2h-2512r-1l00f.md, p.1 of the Bourns sheet)
R1201 = 2.0e-3
L_R1201 = 5e-9                           # "< 5 nH", type K (p.1): upper bound
L_JP1201 = 2e-9                          # "< 2 nH", type R (p.1): upper bound
C1204 = 0.1e-6                           # OUT pin capacitor (state/intent/B12_starlink.yaml)
C1209 = 4.7e-6                           # SL_OUT ceramic at J1201 (B12_starlink.yaml); DC-bias loss not applied
# breaker sets (B12_starlink.yaml as of commit 8ba288c; starlink_direct.md 3.2)
SETS = {"adopted (R1204 36.5 k, R1203 499R)": 499.0, "old (R1204 24.9 k, R1203 1 k)": 1000.0}
# bus and bank
V_FULL, V_NOM = 14.6, 12.8               # two_pack_a.md section 0 (vendor-page record)
I_LOAD = 5.0                             # dish design current, starlink_direct.md section 0
# switch path, low / high (starlink_direct.md section 5 table, mohm)
R_SW_FIXED = (1.03e-3 + 1.97e-3 + 1.03e-3 + 0.99e-3, 1.90e-3 + 2.03e-3 + 1.90e-3 + 1.01e-3)   # Q1201 + R1201 + Q1202 + JP1201
R_BOARD = (5e-3, 15e-3)                  # "Board copper, bank node to header and back": NOT ON FILE, ASSUMED 5 to 15 (same row)
R_CONTACT = (0.0, 20e-3)                 # header contacts + and -, 0 / 10 mohm each (same table; Molex PS-5556 p.10)
R_WIRE = (13.2e-3, 20.9e-3 * 1.1965)     # ohm per metre of conductor: 16 AWG at 20 C / 18 AWG at 70 C (same table)
L_WIRE = (0.5e-6, 1.0e-6)                # H per metre of conductor: ASSUMED, the range of starlink_direct.md 6.2
L_BOARD_SW = (10e-9, 30e-9)              # VLOAD capacitors to J1201 and back, FETs, header: NOT ON FILE, ASSUMED
# VLOAD ceramics: C1007, C1008, C1009, C1015, C1016 = 5 x 10 uF 50 V X7R (B10_pi.yaml); C1301, C1311 1 uF (B13); 0.3 uF small
C_VL = (5 * 10e-6 * (1 - 0.624) + 2.3e-6, 5 * 10e-6 + 2.3e-6)   # typ at 14.6 V bias (-62.4 %, cl31b106kbhnnne.md "DC bias") / nominal
# bus bulk behind the load disconnect: 4 x 35SVPF39M + 4 x 10 uF (battery_side.md section 6: 231 uF nominal)
C_BUS = (4 * 39e-6 * 0.8 + 4 * 10e-6 * (1 - 0.624), 231e-6)     # -20 % polymers, biased ceramics / nominal
R_BUS = (30e-3 / 4 + 2.06e-3 + 1e-3, 30e-3 / 4 + 3.80e-3 + 6e-3)  # polymer ESR 30 mohm each (bulk_caps.md) in parallel + Q601 + Q602
#                                                                  (starlink_direct.md section 5) + JP101 1 mohm, R102 5 mohm for half of them
L_BUS = (5e-9, 20e-9)                    # bus bulk to the VLOAD capacitors: NOT ON FILE, ASSUMED
# bank: per A pack 16.2 to 41.5 mohm terminals to bank node (two_pack_a.md section 0), pack internal 0 (bound) or 50 mohm ASSUMED (thermal.md)
R_PACK = (16.2e-3, 41.5e-3 + 50e-3)
R_R501 = 1.0e-3                          # bank shunt (battery_side.md section 5)
L_PACK = (2 * 0.152 * 0.5e-6, 2 * 0.152 * 1.0e-6)   # 2 x 152 mm 18 AWG leads (two_pack_a.md section 0) at the ASSUMED 0.5 to 1 uH/m
LEADS = [0.07, 0.17, 0.25, 1.0, 3.0]     # m; 0.07 and 0.17 are the two header positions of starlink_direct.md 5.1
F301_I2T = 102.0                         # 0891010 melting I2t, A2s (two_pack_a.md section 0, fuses_lowprofile.md)
D301_VBR, D301_VC = 17.8, 26.0           # SMDJ16A (tvs_bat_smdj16a.md section 5, p.2)
SRP_1R0 = (1.0e-6, 48.0)                 # SRP1265A-1R0M: 1.0 uH, Isat 48 A (L down 20 %) (refs/datasheets/srp1265a.pdf p.1)


def fast_trip(riscp):
    lo = (I_ISCP[0] * riscp * 0.99 + V_SCP[0]) / (R1201 * 1.013)
    ty = (I_ISCP[1] * riscp + V_SCP[1]) / R1201
    hi = (I_ISCP[2] * riscp * 1.01 + V_SCP[2]) / (R1201 * 0.987)
    return lo, ty, hi


def interp_loglin(pts, i):
    """V at current i from (I, V) points, linear in log(I); clamps to the end points."""
    if i <= pts[0][0]:
        return pts[0][1]
    for (i0, v0), (i1, v1) in zip(pts, pts[1:]):
        if i <= i1:
            return v0 + (v1 - v0) * math.log(i / i0) / math.log(i1 / i0)
    return pts[-1][1]


def ss54_vf(i, model):
    """model 'flat': the 20 A point held above 20 A (a floor, not data). 'slope': the 10 to 20 A slope continued (30 mohm)."""
    if i <= 20.0:
        if i <= 0.5:
            return 0.25 * i / 0.5
        for (i0, v0), (i1, v1) in zip(SS54_VF, SS54_VF[1:]):
            if i <= i1:
                return v0 + (v1 - v0) * (i - i0) / (i1 - i0)
    return 1.00 if model == "flat" else 1.00 + (i - 20.0) * (1.00 - 0.70) / 10.0


def simulate(v, rb, lb, cbus, rq, lq, cvl, rs, ls, i_th, t_resp, i0=I_LOAD, dt=2e-9, after=150e-6):
    """Bank (v, rb, lb) -> bus bulk cbus -> (rq, lq) -> VLOAD ceramics cvl -> switch path (rs, ls) -> short.
    The short closes at t = 0 with i0 flowing. The switch opens t_resp after i_s crosses i_th. RK4."""
    def f(s, closed):
        ib, vb, iq, vv, i_s = s
        return ((v - rb * ib - vb) / lb, (ib - iq) / cbus, (vb - rq * iq - vv) / lq,
                (iq - (i_s if closed else 0.0)) / cvl, ((vv - rs * i_s) / ls) if closed else 0.0)

    def step(s, closed):
        k1 = f(s, closed)
        k2 = f([a + 0.5 * dt * b for a, b in zip(s, k1)], closed)
        k3 = f([a + 0.5 * dt * b for a, b in zip(s, k2)], closed)
        k4 = f([a + dt * b for a, b in zip(s, k3)], closed)
        return [a + dt / 6.0 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(s, k1, k2, k3, k4)]

    vb0 = v - rb * i0
    s = [i0, vb0, i0, vb0 - rq * i0, i0]
    t, t_th, i2t_bank, i2t_sw = 0.0, None, 0.0, 0.0
    didt0 = (s[3] - rs * i0) / ls
    while True:
        if t_th is None and s[4] >= i_th:
            t_th = t
        if t_th is not None and t >= t_th + t_resp:
            break
        s = step(s, True)
        t += dt
        i2t_bank += s[0] ** 2 * dt
        i2t_sw += s[4] ** 2 * dt
        assert t < 1e-3, "no trip"
    res = dict(t_th=t_th, t_off=t, ipk=s[4], ib=s[0], iq=s[2], vv=s[3], vb=s[1], didt0=didt0,
               didt_off=(s[3] - rs * s[4]) / ls, i2t_bank=i2t_bank, i2t_sw=i2t_sw)
    # after the switch opens: the upstream inductances push their current into the capacitors (no TVS in the model)
    s[4] = 0.0
    vmax, n = s[3], int(after / dt / 4)
    dt_keep = dt
    dt = 4 * dt_keep
    for _ in range(n):
        s = step(s, False)
        vmax = max(vmax, s[3], s[1])
    res["v_bus_peak"] = vmax
    return res


def corner(length, which, i_th, v=None):
    """which: 'lo' (least current), 'typ', 'hi' (most current)."""
    k = {"lo": 1, "typ": None, "hi": 0}[which]

    def pick(pair, low_gives_more_current=True):
        if k is None:
            return 0.5 * (pair[0] + pair[1])
        return pair[k] if low_gives_more_current else pair[1 - k]

    rs = pick(R_SW_FIXED) + pick(R_BOARD) + pick(R_CONTACT) + 2 * length * pick(R_WIRE)
    l_lead = 2 * length * pick(L_WIRE)
    ls = l_lead + pick(L_BOARD_SW)
    n_pack = {"lo": 1, "typ": 2, "hi": 2}[which]
    rb = pick(R_PACK) / n_pack + R_R501
    lb = pick(L_PACK) / n_pack
    cvl = pick(C_VL, low_gives_more_current=False)
    cbus = pick(C_BUS, low_gives_more_current=False)
    rq = pick(R_BUS)
    lq = pick(L_BUS)
    t_resp = {"lo": T_SCP[0], "typ": T_SCP[0] + QG[0] / I_HG_SINK[1], "hi": T_SCP[1] + QG[1] / I_HG_SINK[0]}[which]
    if v is None:
        v = {"lo": V_NOM, "typ": V_NOM, "hi": V_FULL}[which]
    r = simulate(v, rb, lb, cbus, rq, lq, cvl, rs, ls, i_th, t_resp)
    r.update(rs=rs, ls=ls, l_lead=l_lead, t_resp=t_resp, v=v, r_lead=pick(R_CONTACT) + 2 * length * pick(R_WIRE), which=which)
    return r


def decay(i0, l_loop, r_loop, model):
    """Lead current freewheeling through the clamp after the switch has opened. Returns time above 20 A, total time, diode energy, I2t."""
    i, t, e_d, i2t, t20 = i0, 0.0, 0.0, 0.0, 0.0
    dt = 5e-9
    while i > 0.05:
        vf = ss54_vf(i, model)
        i_new = i - (vf + r_loop * i) / l_loop * dt
        e_d += vf * i * dt
        i2t += i * i * dt
        if i > 20.0:
            t20 += dt
        i, t = max(i_new, 0.0), t + dt
    return t20, t, e_d, i2t


# ------------------------------------------------------------------ 0. header
A("# Starlink output: short at the far end of the lead, and the negative kick on LM74910-Q1 OUT (calculation and proposal only)\n")
A("Generated by `state/calcs/starlink_kick.py`. Do not edit by hand. New file, 2 Dec 2026, for finding H2 of "
  "`state/CRITIC/2026-12-02_b12_direct_and_pv_surge.md`. **Nothing in `state/intent/` is changed by this file.** "
  "It replaces the energy table and the two bullets on the negative kick in `starlink_direct.md` 6.2 (13 to 65 uJ at an assumed 20 A), which are wrong by two orders of magnitude. "
  "[calc] = arithmetic here; [curve] = read by eye from a datasheet figure; [model] = the lumped model of section 2. Nothing is measured.\n")

ft = {name: fast_trip(r) for name, r in SETS.items()}
ft_new, ft_old = ft["adopted (R1204 36.5 k, R1203 499R)"], ft["old (R1204 24.9 k, R1203 1 k)"]
check("fast trip of the adopted set reproduces starlink_direct.md 3.2 (11.13 / 12.62 / 14.60 A)",
      all(abs(a - b) < 0.02 for a, b in zip(ft_new, (11.13, 12.62, 14.60))), "%.2f / %.2f / %.2f A" % ft_new)
check("fast trip of the old set reproduces starlink_direct.md 3.2 (13.46 / 15.25 / 17.67 A)",
      all(abs(a - b) < 0.02 for a, b in zip(ft_old, (13.46, 15.25, 17.67))), "%.2f / %.2f / %.2f A" % ft_old)

# model self-test against the closed-form RL step with a stiff source
_r = simulate(14.6, 1e-6, 1e-9, 1.0, 1e-6, 1e-9, 1.0, 25e-3, 0.2e-6, 12.6, 3.5e-6)
_tau = 0.2e-6 / 25e-3
_t_th = -_tau * math.log(1 - (12.6 - 5.0) / (14.6 / 25e-3 - 5.0))
_an = 14.6 / 25e-3 + (5.0 - 14.6 / 25e-3) * math.exp(-(_t_th + 3.5e-6) / _tau)
check("the integrator reproduces the closed-form RL step with a stiff source within 1 %", abs(_r["ipk"] - _an) / _an < 0.01,
      "model %.1f A, closed form %.1f A" % (_r["ipk"], _an))

# ------------------------------------------------------------------ run all cases
RES = {}
for ln in LEADS:
    for w in ("lo", "typ", "hi"):
        RES[(ln, w, "new")] = corner(ln, w, {"lo": ft_new[0], "typ": ft_new[1], "hi": ft_new[2]}[w])
        RES[(ln, w, "old")] = corner(ln, w, {"lo": ft_old[0], "typ": ft_old[1], "hi": ft_old[2]}[w])
DES = [0.07, 0.17, 0.25]      # the lead lengths the enclosure allows
ipk_lo = min(RES[(ln, "lo", "new")]["ipk"] for ln in DES)
ipk_hi = max(RES[(ln, "hi", "new")]["ipk"] for ln in DES)
ipk_typ17 = RES[(0.17, "typ", "new")]["ipk"]
for ln in LEADS:
    check("peak current ordered low <= typical <= high for the %.2f m lead" % ln,
          RES[(ln, "lo", "new")]["ipk"] <= RES[(ln, "typ", "new")]["ipk"] <= RES[(ln, "hi", "new")]["ipk"],
          "%.0f / %.0f / %.0f A" % tuple(RES[(ln, w, "new")]["ipk"] for w in ("lo", "typ", "hi")))
check("even the least-current corner of every short lead (0.07 to 0.25 m) is above 20 A, the end of the SS54 forward curve",
      ipk_lo > 20.0, "lowest peak %.0f A" % ipk_lo)
check("the peak is below the SQJA36EP pulsed drain current (600 A, p.1) in every case", max(r["ipk"] for r in RES.values()) < IDM,
      "highest %.0f A" % max(r["ipk"] for r in RES.values()))

# ------------------------------------------------------------------ 1. headline
vf_lo_flat = ss54_vf(ipk_lo, "flat")
A("## 1. Result in short\n")
r17 = {w: RES[(0.17, w, "new")] for w in ("lo", "typ", "hi")}
e17 = {w: 0.5 * r17[w]["l_lead"] * r17[w]["ipk"] ** 2 for w in r17}
A("\n".join(table(
    ["Quantity (0.17 m lead, adopted breaker set)", "Least-current corner", "Middle", "Most-current corner", "Limit it is compared with", "Verdict"],
    [["Peak current when Q1202 opens [model]", "%.0f A" % r17["lo"]["ipk"], "%.0f A" % r17["typ"]["ipk"], "%.0f A" % r17["hi"]["ipk"],
      "fast-trip level %.1f / %.1f / %.1f A (p.22 eq. 6, p.7, p.8); SS54 forward curve ends at 20 A (`ss54.md` Fig. 3, p.2)" % ft_new,
      "the trip level does not set the peak; the response time and the loop do"],
     ["Energy in the lead inductance at that moment [calc]", "%.2f mJ" % (e17["lo"] * 1e3), "%.2f mJ" % (e17["typ"] * 1e3), "%.2f mJ" % (e17["hi"] * 1e3),
      "13 to 65 uJ in `starlink_direct.md` 6.2", "the old figure is low by a factor of %.0f to %.0f" % (e17["lo"] / 65e-6, e17["hi"] / 33e-6)],
     ["OUT pin with D1201 (SS54) on SL_OUT, forward drop alone", "at least -%.2f V" % ss54_vf(r17["lo"]["ipk"], "flat"),
      "-1.0 V (floor) to -%.1f V (slope continued)" % ss54_vf(r17["typ"]["ipk"], "slope"),
      "-1.0 V (floor) to -%.1f V (slope continued)" % ss54_vf(r17["hi"]["ipk"], "slope"),
      "OUT to GND -1 V absolute minimum (SNOSDE6C p.5)", "**not shown to hold.** No forward data above 20 A for this part"],
     ["OUT pin with JP1201 out (no clamp on the pin)", "-%.0f V or lower" % (BVDSS_MIN - V_FULL), "about -%.0f V" % (BVDSS_TYP25 - V_FULL), "about -%.0f V" % (BVDSS_TYP25 - V_FULL),
      "same -1 V (p.5); Q1202 avalanche 48 A (`sqja36ep.md` p.1)", "**does not hold**"],
     ["ISCP to CS- and CS+ to CS- at the peak (I x 2 mohm)", "%.2f V" % (r17["lo"]["ipk"] * R1201), "%.2f V" % (r17["typ"]["ipk"] * R1201), "%.2f V" % (r17["hi"]["ipk"] * R1201),
      "+/-0.3 V absolute maximum (p.5) = %.0f A" % (CS_DIFF / R1201), "**not shown to hold** above %.0f A" % (CS_DIFF / R1201)]])))
A("")
A("- A dead short at the end of a 0.07 to 0.25 m lead is fed by %.0f to %.0f uF of ceramic on VLOAD and %.0f to %.0f uF of bus bulk through a loop of a few tenths of a microhenry: the current rises at %s A/us [model]. "
  "The fast-trip comparator needs 3 us typ / 5.5 us max to act (p.10) and the gate another %.2f to %.2f us to discharge [calc], so the current at turn-off is **%.0f to %.0f A**, not 20 A. "
  % (C_VL[0] * 1e6, C_VL[1] * 1e6, C_BUS[0] * 1e6, C_BUS[1] * 1e6, rng(min(RES[(ln, "lo", "new")]["didt0"] for ln in DES) / 1e6, max(RES[(ln, "hi", "new")]["didt0"] for ln in DES) / 1e6),
     QG[0] / I_HG_SINK[1] * 1e6, QG[1] / I_HG_SINK[0] * 1e6, ipk_lo, ipk_hi)
  + "The review's 130 to 320 A is inside this range.")
A("- The adopted breaker set and the old one give the same peak within a few amps (section 3.3): lowering the trip level does not help here.")
A("- **Nothing on file shows the -1 V limit to hold.** What moves it closest on paper is in section 7: the clamp on the switch side of JP1201, directly at Q1202's source, "
  "with a part whose forward curve reaches 100 A (an SQJA36EP used as a diode is the only one on file). Above 100 A no part on file has data. The bench capture of section 8 decides.\n")

# ------------------------------------------------------------------ 2. model
A("## 2. Model and inputs\n")
A("```\n"
  "bank (1 or 2 A packs) --Rb, Lb--+--Rq, Lq--+--Q1201, R1201, Q1202--SL_VIN--JP1201--SL_OUT--J1201--lead--X short\n"
  "                                |          |                          |                  |\n"
  "                             C_bus       C_VL                       C1204          C1209, D1201, D1204\n"
  "                        (bus bulk)   (VLOAD ceramics)             (pin 15 OUT)      (at the header)\n"
  "```\n")
A("The short closes at t = 0 with the dish current flowing. Five states (three inductor currents, two capacitor voltages), fourth-order Runge-Kutta, 2 ns step. "
  "The switch is a resistance until it opens; it opens `t_resp` after the current crosses the fast-trip level. No TVS, no saturation, no skin effect, the short itself is 0 ohm (a bound).\n")
A("\n".join(table(["Input", "Low", "High", "Source"], [
    ["Bus voltage", "%.1f V (nominal)" % V_NOM, "%.1f V (full)" % V_FULL, "`two_pack_a.md` section 0"],
    ["Dish current before the short", "%.1f A" % I_LOAD, "", "`starlink_direct.md` section 0"],
    ["Fast-trip level, adopted set (R1203 499R)", "%.2f A" % ft_new[0], "%.2f A (typ %.2f)" % (ft_new[2], ft_new[1]), "SNOSDE6C p.22 eq. 6, p.7, p.8; `starlink_direct.md` 3.2"],
    ["Fast-trip level, old set (R1203 1 k)", "%.2f A" % ft_old[0], "%.2f A (typ %.2f)" % (ft_old[2], ft_old[1]), "same"],
    ["Comparator delay tSCP_DLY", "3.0 us (typ; no minimum is given)", "5.5 us (max)", "SNOSDE6C p.10 (0 to 100 mV step, CGS = 4.7 nF); text p.22: \"within 5 us\""],
    ["Gate discharge after that, Qg / I(HGATE sink)", "%.2f us (86 nC / 180 mA)" % (QG[0] / I_HG_SINK[1] * 1e6), "%.2f us (107 nC / 128 mA)" % (QG[1] / I_HG_SINK[0] * 1e6),
     "`sqja36ep.md` p.2; SNOSDE6C p.9. Upper bound: the FET leaves the on state before the whole charge is gone. Left out in the least-current corner"],
    ["Response time used, t_resp", "%.2f us" % (T_SCP[0] * 1e6), "%.2f us (middle %.2f)" % ((T_SCP[1] + QG[1] / I_HG_SINK[0]) * 1e6, (T_SCP[0] + QG[0] / I_HG_SINK[1]) * 1e6), "[calc]"],
    ["Switch path without lead and contacts: Q1201 + R1201 + Q1202 + JP1201", "%.2f mohm" % (R_SW_FIXED[0] * 1e3), "%.2f mohm" % (R_SW_FIXED[1] * 1e3), "`starlink_direct.md` section 5 table"],
    ["Board copper in the loop", "5 mohm", "15 mohm", "**NOT ON FILE** (no layout); ASSUMED in the same table. All of it is put in the switch loop"],
    ["Header contacts, + and -", "0", "20 mohm", "same table (Molex PS-5556 p.10, 10 mohm each, initial maximum)"],
    ["Lead resistance, per metre of conductor", "13.2 mohm (16 AWG, 20 C)", "25.0 mohm (18 AWG, 70 C)", "same table [calc from copper]"],
    ["Lead inductance, per metre of conductor (two conductors per metre of lead)", "0.5 uH", "1.0 uH", "**ASSUMED**, the range of `starlink_direct.md` 6.2; not on file"],
    ["Board, FET, sense resistor and header inductance in the switch loop", "10 nH", "30 nH", "**ASSUMED**. On file: R1201 under 5 nH, JP1201 under 2 nH (Bourns CSS2H p.1)"],
    ["VLOAD ceramics C_VL (5 x 10 uF 50 V X7R + 2.3 uF)", "%.1f uF (typ at 14.6 V bias, -62.4 %%)" % (C_VL[0] * 1e6), "%.1f uF (nominal)" % (C_VL[1] * 1e6), "`B10_pi.yaml`, `B13_spares.yaml`; `cl31b106kbhnnne.md` DC-bias table"],
    ["Bus bulk C_bus (4 x 39 uF polymer + 4 x 10 uF)", "%.0f uF" % (C_BUS[0] * 1e6), "%.0f uF (nominal)" % (C_BUS[1] * 1e6), "`battery_side.md` section 6; `bulk_caps.md`"],
    ["Bus bulk to VLOAD: polymer ESR (30 mohm each, four in parallel) + Q601 + Q602 + link / shunt", "%.1f mohm" % (R_BUS[0] * 1e3), "%.1f mohm" % (R_BUS[1] * 1e3), "`bulk_caps.md`; `starlink_direct.md` section 5; `B01_charger.yaml` (JP101, R102). Lumped into one branch"],
    ["Bus bulk to VLOAD inductance", "5 nH", "20 nH", "**ASSUMED**, not on file"],
    ["One A pack to the bank node", "16.2 mohm, 0 ohm inside the pack (bound)", "41.5 mohm + 50 mohm inside the pack (ASSUMED)", "`two_pack_a.md` section 0; `thermal.md` (50 mohm). Two packs in the middle and most-current corners, one in the least-current corner"],
    ["Pack lead inductance, 2 x 152 mm", "%.2f uH" % (L_PACK[0] * 1e6), "%.2f uH" % (L_PACK[1] * 1e6), "length `two_pack_a.md` section 0; per-metre figure ASSUMED as above; inductance inside the pack NOT ON FILE"],
])))
A("")
A("Not in the model, and what each would do: the pack's own protection (thresholds and delays NOT ON FILE; it cannot act in microseconds); the sense resistor's inductance, which makes the comparator see the edge early "
  "(5 nH x %.0f A/us = %.2f V on top of I x R: the trip starts at once, which the model already assumes within %.2f us) [calc]; the resistance of the short itself and of a corroded plug (both lower the peak)."
  % (r17["typ"]["didt0"] / 1e6, L_R1201 * r17["typ"]["didt0"], r17["typ"]["t_th"] * 1e6))
A("")

# ------------------------------------------------------------------ 3. peak current
A("## 3. Current rise, peak and stored energy [model]\n")
A("### 3.1 By lead length, adopted breaker set\n")
rows = []
for ln in LEADS:
    lo, ty, hi = (RES[(ln, w, "new")] for w in ("lo", "typ", "hi"))
    rows.append(["%.2f" % ln, rng(hi["ls"] * 1e6, lo["ls"] * 1e6, "%.2f"), rng(hi["rs"] * 1e3, lo["rs"] * 1e3, "%.0f"),
                 rng(lo["didt0"] / 1e6, hi["didt0"] / 1e6, "%.0f"),
                 "%.0f" % lo["ipk"], "%.0f" % ty["ipk"], "**%.0f**" % hi["ipk"],
                 "%.2f / %.2f / %.2f" % tuple(0.5 * x["l_lead"] * x["ipk"] ** 2 * 1e3 for x in (lo, ty, hi)),
                 "%.1f / %.1f / %.1f" % tuple(x["vv"] for x in (lo, ty, hi)),
                 "%.0f / %.0f / %.0f" % tuple(x["ib"] for x in (lo, ty, hi))])
A("\n".join(table(["Lead (m)", "Loop inductance (uH)", "Loop resistance (mohm)", "First slope (A/us)", "Peak, least-current corner (A)", "Middle (A)", "Most-current corner (A)",
                   "Energy in the lead inductance, same three corners (mJ)", "VLOAD at turn-off (V)", "Current in the pack leads at turn-off (A)"], rows)))
A("")
A("- Corners: least current = 12.8 V, high resistance and inductance, small capacitors, one pack with 50 mohm inside, 3.0 us; middle = 12.8 V, mid values, two packs, 3.0 us + 0.48 us; "
  "most current = 14.6 V, low resistance and inductance, nominal capacitors, two stiff packs, 5.5 us + 0.84 us.")
A("- With a short lead the loop is so fast that the VLOAD ceramics sag (see the VLOAD column) and the bus bulk takes over through the load-disconnect FETs; "
  "that is why the peak does not simply scale with 1 / L. With a 1 m or 3 m lead the inductance limits the slope and the peak is several times lower; the stored energy falls far less.")
A("- The bank's share is the last column: its leads hold it back in these microseconds. It is small in the least-current and middle corners and up to a third of the peak with two stiff packs on short leads.")
A("- Let-through of the event: %.3f A2s in the switch, %.4f A2s in the pack leads (0.17 m, most-current corner) against the main fuse's %.0f A2s (`two_pack_a.md` section 0): F301 does not notice it. "
  "R1201 takes I2R x t = %.1f mJ [calc]; its pulse rating is NOT ON FILE (`css2h-2512k-2l00f.md`: online calculator only)."
  % (r17["hi"]["i2t_sw"], r17["hi"]["i2t_bank"], F301_I2T, r17["hi"]["i2t_sw"] * R1201 * 1e3))
A("")
A("### 3.2 Cross-check against the datasheet's own scope shot\n")
A("Figure 9-10, \"Output Short Circuit Protection (On-The-Fly)\" (SNOSDE6C p.35, rendered page) [curve]: 5 us/div, ILOAD 40 A/div. The current ramps for about 6 us and peaks near one division, "
  "about 40 A, against the example's 20 A short-circuit setting (p.27, 1 mohm sense), then decays over more than 25 us. So TI's own capture overshoots its set point by a factor of two with a slope of about "
  "%.0f A/us, which at 12 V is a loop of about %.1f uH [calc]. The test set-up is not described. Our loop is %.2f to %.2f uH: %.0f to %.0f times faster, hence the larger overshoot.\n"
  % (40 / 6.0, 12.0 / (40 / 6.0), RES[(0.07, "hi", "new")]["ls"] * 1e6, RES[(0.25, "lo", "new")]["ls"] * 1e6,
     12.0 / (40 / 6.0) / (RES[(0.25, "lo", "new")]["ls"] * 1e6), 12.0 / (40 / 6.0) / (RES[(0.07, "hi", "new")]["ls"] * 1e6)))
A("### 3.3 Adopted breaker set against the old one\n")
rows = []
dmax = 0.0
for ln in DES:
    for w, wn in (("lo", "least"), ("typ", "middle"), ("hi", "most")):
        n, o = RES[(ln, w, "new")], RES[(ln, w, "old")]
        dmax = max(dmax, abs(o["ipk"] - n["ipk"]) / n["ipk"])
        rows.append(["%.2f" % ln, wn, "%.2f" % {"lo": ft_new[0], "typ": ft_new[1], "hi": ft_new[2]}[w], "%.0f" % n["ipk"],
                     "%.2f" % {"lo": ft_old[0], "typ": ft_old[1], "hi": ft_old[2]}[w], "%.0f" % o["ipk"], "%+.1f" % (o["ipk"] - n["ipk"]),
                     "%.0f" % (n["t_th"] * 1e9), "%.0f" % (o["t_th"] * 1e9)])
A("\n".join(table(["Lead (m)", "Corner", "Adopted: trip level (A)", "peak (A)", "Old: trip level (A)", "peak (A)", "Difference (A)", "Time to reach the level, adopted (ns)", "old (ns)"], rows)))
A("")
check("changing the breaker set moves the peak by less than 10 %", dmax < 0.10, "largest change %.1f %%" % (dmax * 100))
A("The level is reached in 0.05 to 0.4 us either way; the 3 to 6 us that follow decide the peak. Largest difference %.1f %%. "
  "The adopted set is right for the reasons of C1 of the review (connector, wire, main fuse); it does nothing for this event.\n" % (dmax * 100))

# ------------------------------------------------------------------ 4. present clamp
A("## 4. The negative excursion with the present clamp (D1201 = SS54 on SL_OUT at J1201)\n")
A("When Q1202 opens, the lead's inductance keeps its current flowing: out of C1209, then through D1201 from ground. SL_OUT sits at minus the diode's forward drop until the current has decayed.\n")
A("SS54 forward data on file: typical curve Fig. 3 (`ss54.md` section 5a, p.2), 0.54 V at 5 A, 0.70 V at 10 A, **1.00 V at 20 A, where the plot ends**; maximum 0.55 V at 5 A only (p.1). "
  "Two readings are carried above 20 A, neither is data: a floor (the 20 A value held) and the 10 to 20 A slope continued (30 mohm).\n")
rows = []
i2t_ref = SS54_IFSM ** 2 * SS54_T / 2
worst_i2t = 0.0
for ln in LEADS:
    for w, wn in (("lo", "least"), ("typ", "middle"), ("hi", "most")):
        r = RES[(ln, w, "new")]
        t20f, ttf, edf, i2f = decay(r["ipk"], r["l_lead"], r["r_lead"], "flat")
        t20s, tts, eds, i2s = decay(r["ipk"], r["l_lead"], r["r_lead"], "slope")
        worst_i2t = max(worst_i2t, i2f / i2t_ref)
        rows.append(["%.2f" % ln, wn, "%.0f" % r["ipk"], "%.2f" % (0.5 * r["l_lead"] * r["ipk"] ** 2 * 1e3),
                     ("-1.00 or lower" if r["ipk"] > 20 else "-%.2f" % ss54_vf(r["ipk"], "flat")), "-%.1f" % ss54_vf(r["ipk"], "slope"), rng(t20s * 1e6, t20f * 1e6, "%.0f"), rng(tts * 1e6, ttf * 1e6, "%.0f"),
                     "%.0f %%" % (r["ipk"] / SS54_IFSM * 100), "%.2f %%" % (i2f / i2t_ref * 100)])
A("\n".join(table(["Lead (m)", "Corner", "Peak in the diode (A)", "Energy (mJ)", "SL_OUT, floor reading (V)", "SL_OUT, slope continued (V)", "Time above 20 A, i.e. at or below -1 V (us)",
                   "Whole decay (us)", "Peak against IFSM 120 A (8.3 ms)", "I2t against 120 A, 8.3 ms half sine (%.0f A2s)" % i2t_ref], rows)))
A("")
A("- **OUT to GND, -1 V (p.5): not shown to hold in any row of the 0.07 to 0.25 m leads.** On the typical curve the diode is already at 1.00 V at 20 A, and each of those cases starts far above 20 A (only a 3 m lead in the least-current corner starts below it). "
  "The part has no forward figure above 20 A, no maximum above 5 A and no cold curve (`ss54.md` section 12).")
A("- Surge rating: the only figure is 120 A for an 8.3 ms half sine (p.1); Fig. 5 is against the number of 60 Hz cycles, not pulse width. The peak is above 120 A in the middle and most-current corners. "
  "The I2t of the event is at most %.2f %% of the rated half sine [calc], which suggests the diode survives, but a rating at tens of microseconds is NOT ON FILE: **not shown to hold**." % (worst_i2t * 100))
A("- D1204 (SMDJ16A, unidirectional) is in parallel and also conducts forward. The Brightking sheet gives no forward voltage (`tvs_bat_smdj16a.md`). "
  "The Littelfuse sheet for the same series name, a different maker, gives 3.5 V maximum at 100 A (`refs/datasheets/txt/smdj_littelfuse.txt` p.1, note 4): it does not help at -1 V.")
A("")
# clamp loop inductance
t_fall = (QGD / I_HG_SINK[1], (QGD + QGS) / I_HG_SINK[0])
A("### 4.1 The pin is not at the diode: JP1201 and the trace are in between\n")
A("Pin 15 (OUT) is on SL_VIN with 0.1 uF (C1204). D1201 is on SL_OUT, behind JP1201. While Q1202's current falls to zero, the current in that stretch has to fall with it, "
  "and the pin goes below SL_OUT by L x dI/dt, bounded by I x sqrt(L / C1204) if the fall is faster than the ring [calc].\n")
rows = []
AV_CAP = BVDSS_TYP25 - V_FULL      # Q1202 avalanches when its source is this far below ground: the excursion cannot be larger
t_mid = math.sqrt(t_fall[0] * t_fall[1])
KICK = {}
for key, name, lcl in (("drawn", "as drawn: JP1201 (under 2 nH, Bourns p.1) + trace, ASSUMED 3 to 12 nH in total", (3e-9, 12e-9)),
                       ("pin", "clamp at Q1202 source (section 7.3), ASSUMED 1 to 3 nH", (1e-9, 3e-9))):
    lo = min(lcl[0] * ipk_lo / t_fall[1], ipk_lo * math.sqrt(lcl[0] / C1204), AV_CAP)
    mid = min(0.5 * (lcl[0] + lcl[1]) * ipk_typ17 / t_mid, ipk_typ17 * math.sqrt(0.5 * (lcl[0] + lcl[1]) / C1204), AV_CAP)
    hi_raw = min(lcl[1] * ipk_hi / t_fall[0], ipk_hi * math.sqrt(lcl[1] / C1204))
    hi = min(hi_raw, AV_CAP)
    KICK[key] = (lo, mid, hi)
    rows.append([name, "%.1f V (%.0f A, %.0f ns)" % (lo, ipk_lo, t_fall[1] * 1e9), "%.1f V (%.0f A, %.0f ns)" % (mid, ipk_typ17, t_mid * 1e9),
                 "%.0f V%s (%.0f A, %.0f ns)" % (hi, ", held there by Q1202 avalanching" if hi_raw > AV_CAP else "", ipk_hi, t_fall[0] * 1e9)])
A("\n".join(table(["Clamp position", "Extra excursion at the pin, below the clamp voltage: least", "middle (0.17 m lead)", "most"], rows)))
A("")
check("with the clamp where it is drawn the pin excursion from loop inductance alone is more than 1 V in the middle case", KICK["drawn"][1] > 1.0, "%.1f V" % KICK["drawn"][1])
A("Fall time [calc]: Qgd / 180 mA = %.0f ns to (Qgd + Qgs) / 128 mA = %.0f ns (`sqja36ep.md` p.2; SNOSDE6C p.9); it lasts for about that long. The datasheet gives no allowance for an excursion of nanoseconds below -1 V (NOT ON FILE): "
  "**not shown to hold in either position.** With the clamp where it is drawn the excursion is several volts in the middle case; at the pin it is %.1f V in the middle case, for tens of nanoseconds. "
  "A capacitor at the pin only helps when the fall is faster than the ring of that capacitor with the loop.\n" % (t_fall[0] * 1e9, t_fall[1] * 1e9, KICK["pin"][1]))

# ------------------------------------------------------------------ 5. limits
A("## 5. Every limit that the event touches\n")
vs_pk = max(r["v_bus_peak"] for k, r in RES.items() if k[0] in DES)
e_sw_hi = 0.5 * (r17["hi"]["vv"] + 3.0) * r17["hi"]["ipk"] * t_fall[1]
rows = [
    ["LM74910 OUT to GND", "-1 V", "p.5", "-1.0 V or lower for 4 to 33 us on the short leads (section 4), plus the volts of 4.1 for tens of nanoseconds", "**not shown to hold**"],
    ["LM74910 ISCP to CS-, CS+ to CS-", "+/-0.3 V", "p.5", "I x R1201 = %.2f to %.2f V at the peak; 0.3 V is reached at %.0f A. R1203 (499R) and R1202 (49.9R) limit the pin currents to about %.1f and %.0f mA [calc]; no pin current rating is given"
     % (ipk_lo * R1201, ipk_hi * R1201, CS_DIFF / R1201, (ipk_hi * R1201 - 0.3) / 499 * 1e3, (ipk_hi * R1201 - 0.3) / 49.9 * 1e3),
     "**not shown to hold** above %.0f A. NEW: not in the review" % (CS_DIFF / R1201)],
    ["LM74910 CS-, VS, CS+, ISCP to GND", "-1 V", "p.5", "these sit on the drain side of Q1202, at VLOAD, which dips to %.1f V at the lowest for a few microseconds (the Pi buck's input dips with it; VS power-on reset is 2.2 to 2.7 V falling, p.7)" % min(r["vv"] for k, r in RES.items() if k[0] in DES), "holds"],
    ["LM74910 OUT to VS", "-65 V / +5 V", "p.5", "OUT at -1 to -%.0f V with VS at up to %.0f V: -%.0f V at most (clamp fitted); about -%.0f V with no clamp" % (ss54_vf(ipk_hi, "slope"), D301_VC, D301_VC + ss54_vf(ipk_hi, "slope"), BVDSS_TYP25 + 3), "holds"],
    ["LM74910 HGATE to OUT", "-0.3 V / 15 V", "p.5", "the driver ties HGATE to OUT with 128 mA or more (p.9) while R1209 + C1206 can feed about %.0f mA from the charged 33 nF [calc]; the driver's impedance while OUT slews is NOT ON FILE" % ((V_FULL + 11.1) / 1e3 * 1e3),
     "not computed; bench"],
    ["LM74910 A, VS, C, SW (input side) to GND", "70 V", "p.5", "VLOAD after the switch opens: %.1f V at most without any TVS [model]; D301 starts at %.1f V, clamps at %.1f V" % (vs_pk, D301_VBR, D301_VC), "holds"],
    ["Q1201, Q1202 drain to source", "40 V", "`sqja36ep.md` p.1", "Q1202: VLOAD + |OUT| = up to %.0f V with a clamp on OUT" % (vs_pk + ss54_vf(ipk_hi, "slope")), "holds with a clamp; avalanche without one"],
    ["Q1202 pulsed drain current", "600 A", "p.1", "%.0f to %.0f A for %.1f to %.1f us, fully on" % (ipk_lo, ipk_hi, T_SCP[0] * 1e6, (T_SCP[1] + QG[1] / I_HG_SINK[0]) * 1e6), "holds"],
    ["Q1202 while it turns off (linear region)", "SOA figure p.5: shortest line 100 us (about 7 A at 40 V); nothing for sub-microsecond pulses", "`sqja36ep.md` section 5 [curve]",
     "up to %.0f A at about %.0f V for %.0f to %.0f ns: %.2f mJ at most [calc]" % (ipk_hi, r17["hi"]["vv"] + 3, t_fall[0] * 1e9, t_fall[1] * 1e9, e_sw_hi * 1e3),
     "not shown by the curve; energy is %.1f %% of the 115 mJ avalanche figure (p.1), as a scale only" % (e_sw_hi / EAS * 100)],
    ["Q1202 avalanche (only if OUT has no clamp: JP1201 out)", "48 A, 115 mJ at 0.1 mH", "p.1", "OUT pulled to VLOAD - V(BR)DSS = %.0f V (40 V minimum, p.2) to about %.0f V (49.3 V typical at 25 C [curve, p.4]); current = whatever the bench lead carried" % (-(BVDSS_MIN - V_FULL), -(BVDSS_TYP25 - V_FULL)),
     "**does not hold** for the IC (-1 V). For the FET: holds below 48 A, not shown above"],
    ["R1201", "5 W at 70 C; 5 x for 5 s", "`css2h-2512k-2l00f.md` p.1", "%.0f W for microseconds, %.1f mJ" % (ipk_hi ** 2 * R1201, r17["hi"]["i2t_sw"] * R1201 * 1e3), "pulse rating NOT ON FILE; the energy is small"],
    ["F301 main fuse", "102 A2s", "`two_pack_a.md` section 0", "%.4f A2s in the pack leads" % r17["hi"]["i2t_bank"], "does not open"],
]
A("\n".join(table(["Item", "Limit", "Page", "In this event", "Result"], rows)))
A("")
check("VLOAD after the switch opens stays below the 40 V FETs and the 70 V pins without counting on the TVS", vs_pk < 40.0, "%.1f V" % vs_pk)
check("with JP1201 out the pin is far outside -1 V (the avalanche level decides)", -(BVDSS_MIN - V_FULL) < OUT_MIN * 10, "%.1f V" % -(BVDSS_MIN - V_FULL))

A("### 5.1 Bench configuration: JP1201 out, load on TP1202\n")
A("Then SL_VIN carries pin 15, C1204 (0.1 uF), TP1201 and the wire to the bench load, and nothing else: D1201, D1204 and C1209 are on the other side of the open link. The review is right: there is no clamp at all.\n")
rows = []
for lb_, ib_ in ((0.2e-6, 5.0), (1e-6, 5.0), (1e-6, 10.4), (2e-6, 10.4), (1e-6, ipk_typ17)):
    ring = ib_ * math.sqrt(lb_ / C1204)
    e = 0.5 * lb_ * ib_ ** 2
    rows.append(["%.1f uH" % (lb_ * 1e6), "%.1f A" % ib_, ("%.0f uJ" % (e * 1e6)) if e < 1e-3 else ("%.2f mJ" % (e * 1e3)), "-%.0f V" % ring,
                 "avalanche of Q1202 near %.0f to %.0f V on the pin" % (-(BVDSS_MIN - V_FULL), -(BVDSS_TYP25 - V_FULL)) if ring > BVDSS_MIN - V_FULL else "-%.0f V on the pin" % ring,
                 "over" if ib_ > IAS else "inside"])
A("\n".join(table(["Bench lead inductance (ASSUMED)", "Current when the switch opens fast", "Energy", "Ring into 0.1 uF if nothing clamps, I x sqrt(L / C)", "What stops it", "Against Q1202's 48 A avalanche current"], rows)))
A("")
A("- A fast opening happens on a fast trip, an overvoltage or undervoltage cut (deglitch 4 to 7 us, then the same 128 mA pull-down, p.9) and on EN low. Even 5 A in 0.2 uH of bench wire takes the pin to several volts negative. "
  "**The bring-up configuration is the one in which the -1 V limit is exceeded by the widest margin.**")
A("- With an electronic load on a metre of wire the event is certain on the first overcurrent test of the bring-up plan.\n")

# ------------------------------------------------------------------ 6. datasheet
A("## 6. What the datasheet's own application section shows\n")
A("- Section 9.4.1 \"Transient Protection\" (p.38): when the FETs turn off \"output inductance generates a negative voltage spike on the output\" and \"these transients can exceed the Absolute Maximum Ratings of the device\". "
  "Four measures: short leads; a large ground plane; \"a Schottky diode across the output and GND to absorb negative spikes\"; about 0.1 uF at the input. No part, no current, no sizing rule for the diode.")
A("- **Figure 9-27, \"Typical Application Diagram\" (p.39, rendered page):** the starred optional parts are a TVS across the input next to CIN and **a Schottky from GND to VOUT drawn at the OUT pin node, beside COUT, at Q2's source**. "
  "Nothing sits between the pin and the diode. Our D1201 is one link (JP1201) and a trace away from the pin, at the connector.")
A("- Figure 9-10 (p.35): the on-the-fly output short of section 3.2. VOUT is shown at 10 V/div: an excursion of a volt or two below ground cannot be read from it.")
A("- Section 8.3.3.3 (p.22) and Figure 8-7 (p.23): the optional deglitch capacitors on ISCP and CS+ (10 nF in Figure 9-1, p.26) slow the comparator. They are not fitted in B12 and must stay unfitted: every microsecond of delay is %.0f to %.0f A more [model]."
  % (min(RES[(ln, "lo", "new")]["didt_off"] for ln in DES) / 1e6, max(RES[(ln, "hi", "new")]["didt0"] for ln in DES) / 1e6))
A("- TI's example uses a 1 mohm sense resistor with ISCP tied to the common drain (p.31, p.32): its sense pins reach 0.3 V at 300 A. With our 2 mohm it is 150 A.\n")

# ------------------------------------------------------------------ 7. what makes it hold
A("## 7. What would make it hold on paper\n")
A("### 7.1 Clamp parts with forward-surge data on file\n")
rows = [
    ["SS54 (D1201 today)", "`ss54.md` p.1, p.2", "typ 1.00 V at 20 A, end of the curve [curve]", "NOT ON FILE", "120 A, 8.3 ms", "no"],
    ["FSV12100V (on the BOM as D103 / D104)", "`fsv12100v.md` p.2, p.3", "typ 0.598 V / max 0.670 V at 12 A; Fig. 4 ends near 10 A", "NOT ON FILE", "220 A", "no, but lower than SS54 where both have data (SS54 about %.2f V at 12 A)" % ss54_vf(12, "flat")],
    ["SMDJ16A forward (D1204)", "`tvs_bat_smdj16a.md`; Littelfuse series sheet p.1", "Brightking: none. Littelfuse: 3.5 V max at 100 A", "3.5 V max (other maker)", "300 A, 8.3 ms", "no"],
    ["**SQJA36EP body diode (gate tied to source), the switch FET already on the BOM**", "`refs/datasheets/sqja36ep.pdf` p.1, p.2, p.4 (rendered)", "typ 0.74 V at 10 A, 25 C [curve]; max 1.1 V at 15 A (p.2)",
     "**typ 0.86 V at 25 C, 0.70 V at 150 C [curve]; the plot ends at 100 A**", "324 A continuous source current, 600 A pulsed (p.1)", "typical yes up to 100 A; maximum NOT ON FILE; above 100 A NOT ON FILE"],
]
A("\n".join(table(["Part", "Source", "Forward drop where the sheet has data", "At 100 A", "Surge figure", "Shown to stay above -1 V at the currents of section 3?"], rows)))
A("")
vsd_cold = VSD_25[2][1] + (VSD_25[2][1] - VSD_150[2][1]) / 125.0 * 35.0
A("- **No part on file has forward data at %.0f to %.0f A.** The SQJA36EP's body-diode curve is the only one that reaches 100 A: 0.86 V typical at 25 C, about %.2f V at -10 C if the 25 to 150 C trend is continued [calc, extrapolated]. "
  "Its table maximum (1.1 V at 15 A, p.2) is already over 1 V, so even this is a typical-only statement. Forward recovery of a body diode at %.0f A/us is NOT ON FILE; a Schottky in parallel covers the first nanoseconds."
  % (ipk_lo, ipk_hi, vsd_cold, max(RES[(ln, "hi", "new")]["didt0"] for ln in DES) / 1e6))
A("- Datasheet that would be needed to close it with a diode alone: a Schottky or a FET of 40 V or more whose sheet gives typical and maximum forward voltage up to at least %.0f A pulsed, at -10 C to 25 C, and a non-repetitive surge rating at 10 to 100 us. None is on file." % (math.ceil(ipk_hi / 50.0) * 50))
A("")
A("### 7.2 Bringing the peak down into the range where data exists\n")
rows = []
need = {}
for w, wn in (("typ", "middle"), ("hi", "most-current")):
    base = corner(0.17, w, {"typ": ft_new[1], "hi": ft_new[2]}[w])
    lo_l, hi_l = 0.0, 20e-6
    for _ in range(28):
        mid = 0.5 * (lo_l + hi_l)
        k = {"typ": None, "hi": 0}[w]
        # same corner with extra series inductance
        save = L_BOARD_SW
        globals()["L_BOARD_SW"] = (save[0] + mid, save[1] + mid)
        r = corner(0.17, w, {"typ": ft_new[1], "hi": ft_new[2]}[w])
        globals()["L_BOARD_SW"] = save
        if r["ipk"] > 100.0:
            lo_l = mid
        else:
            hi_l = mid
    need[w] = hi_l
    rows.append([wn, "%.0f A" % base["ipk"], "%.2f uH" % (base["ls"] * 1e6), "**%.2f uH**" % (hi_l * 1e6), "%.2f uH" % ((base["ls"] + hi_l) * 1e6), "%.1f mJ" % (0.5 * (base["ls"] + hi_l) * 100.0 ** 2 * 1e3)])
A("\n".join(table(["Corner (0.17 m lead)", "Peak today", "Loop inductance today", "Series inductance to add for a 100 A peak [model]", "Total", "Energy the clamp then takes at 100 A"], rows)))
A("")
save = L_BOARD_SW
L_BOARD_SW = (save[0] + need["hi"], save[1] + need["hi"])
_chk = corner(0.17, "hi", ft_new[2])
L_BOARD_SW = save
check("the series inductance found for the most-current corner does hold the peak at 100 A or less", _chk["ipk"] <= 100.5, "%.1f A with +%.2f uH" % (_chk["ipk"], need["hi"] * 1e6))
A("- About %.1f to %.1f uH in series with the output would hold the peak at 100 A. The inductor must not saturate at 100 A, or it stops limiting. On file: SRP1265A-1R0M, 1.0 uH, saturation 48 A "
  "(`refs/datasheets/srp1265a.pdf` p.1): it saturates half-way. **No inductor on file fits**: it would have to keep about 1 uH (after its -20 %% tolerance) at 100 A and carry 10.4 A continuously; its size and cost are not on file. "
  "It would also ring with the dish's input capacitors (not on file). Listed as an option, not proposed." % (need["typ"] * 1e6, need["hi"] * 1e6))
A("- A 1 m lead does the same job by itself (section 3.1: %.0f to %.0f A), but the enclosure fixes the lead at 0.07 to 0.25 m."
  % (RES[(1.0, "lo", "new")]["ipk"], RES[(1.0, "hi", "new")]["ipk"]))
A("- A lower trip level, a smaller timer capacitor or a different RILIM change nothing (section 3.3). Nothing in the datasheet shortens the 3 to 5.5 us.")
A("- Sense pins: a 1 mohm sense resistor (CSS2H-2512R-1L00F, on file, under 2 nH) would halve the sense-pin voltage (0.3 V at 300 A) at the price of a breaker window twice as wide in amps "
  "(offset +/-2.1 mV, p.7, is +/-2.1 A on 1 mohm against +/-1.05 A) and a fast-trip floor of 17.9 to 22.8 A [calc]. Owner's call; not proposed here because the breaker window is what C1 of the review needs narrow.\n")
A("### 7.3 Where the clamp must sit\n")
A("**On SL_VIN, the switch side of JP1201, directly between Q1202's source / pin 15 and the ground return of C1204**, as Figure 9-27 (p.39) draws it. Reasons: (1) the link and trace inductance is then in series with the lead, where it is harmless, instead of between the pin and its clamp (section 4.1: volts); "
  "(2) the clamp is still there with JP1201 out (section 5.1). The TVS D1204 and C1209 stay at J1201 on SL_OUT: they are for surges arriving on the lead.\n")
A("### 7.4 Damping at J1201\n")
z = [math.sqrt(l_ / C1209) for l_ in (RES[(0.07, "hi", "new")]["l_lead"], RES[(0.25, "lo", "new")]["l_lead"])]
A("C1209 (4.7 uF nominal, DC-bias loss not applied) with the lead's %.2f to %.2f uH: characteristic impedance %.2f to %.2f ohm, ring frequency %.0f to %.0f kHz, against %.0f to %.0f mohm of lead and contacts: damping ratio %.2f to %.2f [calc]. Under-damped, as expected. "
  % (RES[(0.07, "hi", "new")]["l_lead"] * 1e6, RES[(0.25, "lo", "new")]["l_lead"] * 1e6, z[0], z[1],
     1 / (2 * math.pi * math.sqrt(RES[(0.25, "lo", "new")]["l_lead"] * C1209)) / 1e3, 1 / (2 * math.pi * math.sqrt(RES[(0.07, "hi", "new")]["l_lead"] * C1209)) / 1e3,
     RES[(0.07, "hi", "new")]["r_lead"] * 1e3, RES[(0.25, "lo", "new")]["r_lead"] * 1e3,
     RES[(0.07, "hi", "new")]["r_lead"] / (2 * z[0]), RES[(0.25, "lo", "new")]["r_lead"] / (2 * z[1]))
  + "Damping cannot hold the -1 V limit by itself: to take %.1f mJ without the node moving more than 1 V a capacitor of about %.0f uF would be needed [calc, 2E / V2]. "
  % (e17["typ"] * 1e3, round(2 * e17["typ"] / 1.0 * 1e6, -2))
  + "Its use is after the clamp lets go: a series R-C across J1201 with R near %.2f ohm and C of four times C1209 (about 22 uF; GRM32ER71E226KE15L is on file in `bulk_caps.md`) is the usual starting point "
  "[engineering rule, not from a repo document]. Proposed as an unfitted footprint pair, values from the bench capture.\n" % (0.5 * (z[0] + z[1])))

# ------------------------------------------------------------------ 7.5 proposal
A("### 7.5 Netlist change proposal for B12 (NOT applied; `B12_starlink.yaml` is not edited by this file)\n")
A("\n".join(table(["#", "Reference", "Part (all from repo files)", "Nets", "Why"], [
    ["1", "D1201 (move)", "SS54, C22452, as today", "K: **SL_VIN** at Q1202.S / U1201.15 (was SL_OUT at J1201); A: GND", "the clamp belongs at the pin (Figure 9-27, p.39); covers JP1201 out; a Schottky has no forward recovery"],
    ["2", "Q1203 (new)", "SQJA36EP-T1_GE3, C2761031, the part of Q1201 / Q1202", "D: SL_VIN; S: GND; G: GND (tied to its source: a diode)", "the only part on file with forward data to 100 A (0.86 V typ, p.4); 40 V against the 26.0 V clamp = 65 %; leakage 1 uA at 25 C, 50 uA at 125 C (p.2), only while the output is on"],
    ["3", "C1210 (new)", "1 uF 10 % 100 V X7R 0805, the value of C1301", "SL_VIN to GND, at Q1203 / D1201", "with JP1201 out the pin has 0.1 uF only; 1.1 uF lowers the fast-fall bound I x sqrt(L / C) by 3.3 for the same loop [calc]; it does nothing when the fall is slower than the ring (4.1)"],
    ["4", "D1204, C1209 (stay)", "SMDJ16A, HMK325C7475KN-TE", "SL_OUT at J1201, as today", "positive surge from the lead (`starlink_direct.md` 6.2); unchanged"],
    ["5", "R1228 + C1211 (new, NOT FITTED)", "0.22 ohm 1206 + 22 uF 25 V X7R 1210 (GRM32ER71E226KE15L)", "in series, SL_OUT to GND at J1201", "damping footprint (7.4); fit only if the capture shows a ring that matters. 25 V part on a net declared 26.0 V at the clamp: to be re-rated if it is ever fitted"],
    ["6", "C(ISCP), C(CS+)", "none", "no footprint", "the optional 10 nF deglitch parts of Figure 9-1 stay out: they add delay (section 6)"],
    ["7", "TP1202 note", "text only", "", "bench rule until the capture is done: with JP1201 out, no load on TP1202 without Q1203 / D1201 fitted on SL_VIN"],
])))
A("")
A("References Q1203, C1210, C1211 and R1228 are free since the boost stage was removed (`B12_starlink.yaml` header). Not proposed, owner's choice: a series output inductor (7.2); a 1 mohm sense resistor (7.2). After changes 1 to 3 the state on paper is: typical forward drop under 1 V up to 100 A at 25 C; "
  "**above 100 A, cold, and for the first nanoseconds: still not shown to hold.** A question for TI (not answered by the datasheet): whether OUT tolerates a few volts below ground for some microseconds, and what current the ISCP / CS pins take beyond 0.3 V.\n")

# ------------------------------------------------------------------ 8. bench
A("## 8. Bench capture that would confirm it (B4, before the order, on an LM74910 evaluation board or the first article)\n")
A("1. Circuit: LM74910-Q1 with two SQJA36EP, 2 mohm sense, R1203 499R, R1204 36.5 k, 68 nF timer, R1209 1 k + 33 nF, no deglitch capacitors. Input: the real bank (two LF-H packs on their 152 mm leads) with 5 x 10 uF + 4 x 39 uF on the bus. Output: the real lead (0.17 m and 0.07 m) and plug.")
A("2. Event: dish current or a 5 A resistor flowing, then a dead short across the far end with a low-bounce closing switch (a FET or a mercury-wetted relay; a screwdriver gives a lower peak and is not a pass). Repeat with the short closed before SL_SW_EN goes high (start into a short, Figure 9-11).")
A("3. Probes: OUT pin to GND at the pin with a spring ground (200 MHz or more, 2 V/div, offset so that -10 V is on screen); lead current with a Rogowski coil or a current probe rated %.0f A peak; ISCP to CS- and CS+ to CS- differentially; HGATE to OUT; VLOAD at pin A." % (math.ceil(ipk_hi / 100.0) * 100))
A("4. Three builds: (a) as drawn today, SS54 on SL_OUT; (b) changes 1 to 3 of section 7.5; (c) JP1201 out with 1 m of wire to an electronic load on TP1202, with and without the SL_VIN clamp (expect the unclamped run to damage the IC: do it last, on the evaluation board).")
A("5. Record: peak current (model: %.0f to %.0f A at 0.17 m), time from short to gate off, lowest OUT voltage and the time spent below -1 V, sense-pin differential, VLOAD peak. Ten shots at 14.6 V at room temperature and ten with the board at about 0 C (the clamp's drop is highest cold)."
  % (r17["lo"]["ipk"], r17["hi"]["ipk"]))
A("6. Pass: OUT never below -1 V in build (b), sense pins inside +/-0.3 V, the part still switches and still trips at the same level after the 20 shots. If the peak is above 100 A and OUT goes below -1 V even in (b): series inductor of 7.2 or a clamp part with data, before the order.\n")

# ------------------------------------------------------------------ 9. assumed
A("## 9. ASSUMED and NOT ON FILE (one list)\n")
for x in [
    "**Lead inductance 0.5 to 1 uH per metre of conductor: ASSUMED** (the range of `starlink_direct.md` 6.2). Decides the peak current and the energy. Not on file.",
    "**Board copper resistance 5 to 15 mohm and loop inductance 10 to 30 nH: ASSUMED** (no layout). Bus bulk to VLOAD inductance 5 to 20 nH: ASSUMED.",
    "**Clamp-loop inductance 3 to 12 nH as drawn, 1 to 3 nH at the pin: ASSUMED.** Decides section 4.1.",
    "Pack internal resistance 0 ohm (bound) or 50 mohm (ASSUMED, `thermal.md`); pack internal inductance and protection delay NOT ON FILE. Small effect on the peak.",
    "**SS54 forward voltage above 20 A, its maximum above 5 A, any cold figure, any surge rating against pulse width: NOT ON FILE.** Decides the verdict of section 4.",
    "**SQJA36EP body-diode drop above 100 A, its maximum at any current but 15 A, its forward recovery: NOT ON FILE.** Decides the verdict of section 7.",
    "FSV12100V forward voltage above about 12 A; Brightking SMDJ16A forward voltage at any current: NOT ON FILE.",
    "LM74910-Q1: a minimum for tSCP_DLY; any pulse-width allowance for OUT below -1 V; current ratings of ISCP, CS+, CS- beyond +/-0.3 V; HGATE driver impedance during the trip; the HGATE sink current is specified under an overvoltage condition (p.9) and is taken to apply to the fast trip.",
    "SQJA36EP: SOA below 100 us; real avalanche voltage (40 V minimum, 49.3 V typical read from a curve at 1 mA).",
    "R1201 pulse rating: NOT ON FILE (online calculator only).",
    "The gate discharge time is Qg / I(sink), an upper bound; the DC-bias loss of the VLOAD ceramics is the typical curve; polymer ESR is the sheet value at 100 kHz; C1209's bias loss is not applied.",
    "The dish's input capacitance and its behaviour during the event: NOT ON FILE (`starlink_direct.md` section 9). A short at the plug with the dish attached also discharges the dish's capacitors into the short; that current does not pass through the board.",
    "Bench lead inductance 0.2 to 2 uH in section 5.1: ASSUMED.",
    "The damping starting values of 7.4 follow a general rule, not a repo document.",
]:
    A("- " + x)
A("")

# ------------------------------------------------------------------ 10. checks
A("## 10. Checks made by the script (it stops with an error if one fails)\n")
A("\n".join(table(["Check", "Result", "Figures"], [[n, "pass" if ok else "FAIL", d] for n, ok, d in CHECKS])))
A("")
A("Computed verdicts that are not assertions because the limit is already exceeded or cannot be shown, and are reported as such: OUT to GND -1 V (sections 4, 4.1, 5.1); ISCP / CS+ to CS- +/-0.3 V (section 5); the SS54 surge rating at this pulse width (section 4).")

OUT.write_text("\n".join(L) + "\n")
print("wrote %s: %d lines, %d checks passed" % (OUT, len(L), len(CHECKS)))
print("peak 0.17 m lo/typ/hi: %.0f / %.0f / %.0f A; design range %.0f to %.0f A" % (r17["lo"]["ipk"], r17["typ"]["ipk"], r17["hi"]["ipk"], ipk_lo, ipk_hi))
