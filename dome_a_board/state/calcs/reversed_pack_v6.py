#!/usr/bin/env python3
"""A pack plugged in reversed, netlist V6, updated for V7 (3 Dec 2026): fuse + crowbar TVS + isolation cell, no reverse-block stage.
V7: the dock charge path is an LM74800 back-to-back pair (critic 2026-12-03 C1, D-032): the dock has no alternate branch; the charge monitor U103 is removed.

Writes state/calcs/reversed_pack_v6.md. Run: .venv/bin/python state/calcs/reversed_pack_v6.py
Paper only, nothing measured. [calc] = arithmetic here. ASSUMED / NOT ON FILE / UNVERIFIED = not in the repo.

The fault loop (A pack, B03; a dock is the same with F401 / D401 / Q405, B04):
  pack (reversed) -> lead -> J301.3 -> F301 -> PK_A1 (driven negative) -> two branches back to GND / pack:
    (t) crowbar TVS D306 (SMDJ16A, unidirectional, anode GND): forward-biased
    (a) GND -> D107 (FSV12100V, CHG_BUS clamp) -> CHG_BUS -> body diode of the charge-diode FET Q307 (source CHG_BUS, drain PK_A1)
  Both branches end on the pack node BEHIND the fuse, so the fuse carries their sum.
  Discharge diodes Q305 / Q306 (source PK_A1, drain BAT_BANK): body diode reverse-biased, VDS = bus + |node| < 60 V. Not in the loop.
"""
import math
import pathlib

OUT = pathlib.Path(__file__).with_suffix(".md")

# ---- on file (part note, page)
FUSE_R = 7.59e-3          # 0891010 cold resistance (fuses_lowprofile.md section 2, LPM p.1)
FUSE_I2T = 102.0          # 0891010 'typical I2t' A2s (same row, p.1); melting vs clearing not stated in the note
FUSE_INT = 1000.0         # interrupting rating at 58 V DC (p.1)
TVS_IFSM, TVS_T = 300.0, 8.3e-3     # SMDJ16A peak forward surge, 8.3 ms half sine (tvs_bat_smdj16a.md section 3, p.1)
D107_IFSM = 220.0                   # FSV12100V non-repetitive peak forward surge (fsv12100v.md section 3); 8.3 ms half sine is the JEDEC form: ASSUMED same waveform
VF_TVS_100A_MAX = 3.5     # Littelfuse SMDJ series, VF < 3.5 V at 100 A, single die (refs/datasheets/txt/smdj_littelfuse.txt p.1); THE BRIGHTKING PART'S VF IS NOT ON FILE
BODY_VSD_MAX = 1.2        # NTMFS5C670NL body diode VSD max (ntmfs5c670nl.md section 5, p.2); test current not in the note
D107_VF_12A = (0.598, 0.670)   # FSV12100V VF at 12 A, 25 C: typ / max (fsv12100v.md section 4 table, p.2); VF rises with current (Fig. 4)
LM748_OUT_MIN = -0.3     # LM74800 OUT to GND abs min with V(A) > 0 (lm7480.md section 3, Q1 datasheet p.4)
INA_IIN_MAX = 5e-3        # INA228 'input current into any pin' 5 mA abs max (ina228.md section 3, p.3)
INA_PIN_MIN = -0.3        # INA228 VBUS and IN+ / IN- common mode abs min -0.3 V (ina228.md section 3, p.3)
INA_ZVBUS = (0.8e6, 1.0e6, 1.2e6)   # INA228 VBUS input impedance min / typ / max, active mode (ina228.md section 5, p.5)
INA_RFILTER_MAX = 100.0   # 'Do not use values greater than 100 ohms for RFILTER' (INA228 p.35, Figure 8-1); R152 / R153 are 10 ohm (B01_charger.yaml)
R_VBUS = 2000.0           # V6b: R160 2.00 k in series with U103 VBUS (B01_charger.yaml R160; agent's pick, needs Adi)
BQ_SR_MIN = -0.3          # BQ25756 SRP, SRN abs min -0.3 V (bq25756.md section 3, p.6)
BODY_PULSE = (440.0, 10e-6)   # NTMFS5C670NL pulsed drain current 440 A for 10 us (as quoted in calcs/pack_isolation_a2.md 3.2, p.1); no body-diode surge rating on file
E_PACK = (13.2, 14.6)     # LiFePO4 4S nominal / full (D-018 charge to 14.6 V; 13.2 V nominal ASSUMED)
LEAD_R = 0.61 * 20.95e-3  # two 305 mm 18 AWG leads (D-018); 20.95 mohm/m is the 18 AWG copper constant, not a datasheet figure [physical constant]
# ---- not on file: swept
R_PACK = [0.010, 0.030, 0.050, 0.100]          # pack internal resistance + contacts (NOT ON FILE; a2 3 used 30 ASSUMED and 50 'repo indication')
L_LEAD = [0.05e-6, 0.3e-6, 0.6e-6]             # lead + pack inductance (a2 3, the reviewer's estimate; NOT ON FILE)
TVS_MODEL = [("VF 1.5 V at 100 A (ASSUMED typical)", 0.8, (1.5 - 0.8) / 100), ("VF 3.5 V at 100 A (Littelfuse maximum)", 0.8, (VF_TVS_100A_MAX - 0.8) / 100)]
ALT_MODEL = [("alternate path 10 mohm", 1.2, 0.010), ("30 mohm", 1.2, 0.030), ("100 mohm", 1.2, 0.100)]   # knee 1.2 V = D107 + body diode, ASSUMED; slope ASSUMED
T_BMS = [0.2e-3, 2e-3, 20e-3, None]            # pack short-circuit protection delay: NOT ON FILE (None = it never acts)


def i2t_halfsine(ipk, t):
    return ipk ** 2 * t / 2


def solve(E, rp, tv, al):
    """Steady current with both branches (the L/R time constant is microseconds: section 2). Returns (I, It, Ia, Vnode)."""
    rs = rp + LEAD_R + FUSE_R
    lo, hi = 0.0, E
    for _ in range(80):                      # bisection on the node voltage magnitude
        vn = (lo + hi) / 2
        it = max(0.0, (vn - tv[1]) / tv[2])
        ia = max(0.0, (vn - al[1]) / al[2])
        if (E - vn) / rs > it + ia:
            lo = vn
        else:
            hi = vn
    it = max(0.0, (vn - tv[1]) / tv[2]); ia = max(0.0, (vn - al[1]) / al[2])
    return it + ia, it, ia, vn


def main():
    L = []
    w = L.append
    rating_tvs = i2t_halfsine(TVS_IFSM, TVS_T)
    rating_d107 = i2t_halfsine(D107_IFSM, TVS_T)
    w("# Reversed pack with fuse + crowbar TVS + isolation cell (netlist V6, updated for V7)\n")
    w("**V7 (3 Dec 2026, critic 2026-12-03 C1, D-032):** the dock charge paths are LM74800 back-to-back pairs (Q405 + Q408, Q435 + Q438). The HGATE FET's body diode points from the dock to the middle node, so the alternate branch (a) below does not exist for a dock: the crowbar carries the whole fault (section 3b). The charge monitor U103 is removed (critic M5). The A packs are unchanged.\n")
    w("Generated by `state/calcs/reversed_pack_v6.py`. Do not edit by hand. Paper only. It replaces, for V6, the reversed-pack sections of "
      "`pack_isolation_a1.md` 2 and `pack_isolation_a2.md` 3 (they analysed the LM74502 stage, which V6 removes). The owner accepted "
      "'a reversed A pack blows F301 / F321' and 'a reversed dock pack blows its fuse' (D-029 items 2, 3); this file checks whether that is what happens "
      "and what else can die on the way.\n")
    w("## 1. The circuit (as netlisted in V6)\n")
    w("- A pack: J301.3 -> F301 (0891010, 10 A) -> PK_A1. On PK_A1: crowbar D306 (SMDJ16A, cathode PK_A1, anode GND), C309, the discharge diodes "
      "Q305 / Q306 (source on PK_A1) and the charge diode Q307 (drain on PK_A1, source on CHG_BUS). Pack A2 the same (F321, D326, Q327).")
    w("- Dock: J401.2 -> F401 (same fuse) -> P1_PK with crowbar D401 on P1_PK, behind the fuse (the same order as the A packs; with the TVS on the "
      "connector side the fuse would not be in the fault loop). Dock 2 the same.")
    w("- A reversed pack drives the pack node negative. Two branches carry the current back: (t) the crowbar's forward diode; (a) GND -> D107 "
      "(charger-rail clamp, FSV12100V) -> CHG_BUS -> body diode of the pack's charge-diode FET -> pack node. Both end behind the fuse: **the fuse "
      "carries the whole fault current**. The discharge diodes see VDS = bus + |node| (under 30 V against 60 V) with their body diodes reverse-biased; "
      "the other packs are not in the loop (their charge diodes block CHG_BUS -> their nodes only in the forward sense; with CHG_BUS negative their "
      "body diodes are reverse-biased).\n")
    w("## 2. Figures used\n")
    w("| Item | Value | Source |\n|---|---|---|")
    w(f"| Fuse 0891010: cold resistance, typical I2t, interrupting | {FUSE_R*1e3:.2f} mohm, {FUSE_I2T:g} A2s, {FUSE_INT:g} A at 58 V DC | fuses_lowprofile.md section 2 (LPM p.1) |")
    w(f"| Fuse opening at 600 % | 0.03 to 0.1 s | same (p.1) |")
    w(f"| SMDJ16A forward surge | {TVS_IFSM:g} A, 8.3 ms half sine = {rating_tvs:.0f} A2s [calc] | tvs_bat_smdj16a.md section 3 (p.1) |")
    w(f"| SMDJ forward voltage | < {VF_TVS_100A_MAX} V at 100 A, single die | Littelfuse SMDJ sheet p.1 (refs/datasheets/txt/smdj_littelfuse.txt). **The Brightking part's VF is NOT ON FILE** |")
    w(f"| FSV12100V (D107) forward surge | {D107_IFSM:g} A = {rating_d107:.0f} A2s if 8.3 ms half sine [calc; waveform ASSUMED] | fsv12100v.md section 3 |")
    w(f"| NTMFS5C670NL body diode | VSD {BODY_VSD_MAX} V max; pulsed {BODY_PULSE[0]:g} A for 10 us; **no body-diode surge or I2t rating on file** | ntmfs5c670nl.md section 5 (p.2); pack_isolation_a2.md 3.2 (p.1) |")
    w(f"| Leads | 2 x 305 mm 18 AWG = {LEAD_R*1e3:.1f} mohm [physical constant] | D-018 (pack A leads); wing leads NOT ON FILE, taken the same |")
    w(f"| Pack resistance | swept {', '.join(f'{r*1e3:g}' for r in R_PACK)} mohm | **NOT ON FILE** (LF-H / PR-CU-R567 internal resistance) |")
    w(f"| Lead + pack inductance | swept {', '.join(f'{l*1e6:g}' for l in L_LEAD)} uH | **NOT ON FILE** (pack_isolation_a2.md 3, reviewer's estimate) |")
    w("| Pack short-circuit protection delay | swept 0.2 / 2 / 20 ms / never | **NOT ON FILE**: D-018 gives only '7 A protection + 7 A polyswitch' (A) and '7 A' (wing) |\n")
    tau = max(L_LEAD) / (min(R_PACK) + LEAD_R + FUSE_R)
    w(f"Rise time [calc]: the largest L/R is {max(L_LEAD)*1e6:g} uH / {(min(R_PACK)+LEAD_R+FUSE_R)*1e3:.1f} mohm = {tau*1e6:.0f} us, "
      "against fuse times of milliseconds: the current is taken at its steady value (the inductance changes nothing here, unlike the stage of a2 3 "
      "which had to break the current itself).\n")
    w("## 3. Fault current, time to melt the fuse, and each part against its rating [calc]\n")
    w("Fuse time = typical I2t / I2 (the note gives a typical I2t, not a minimum melting or maximum clearing figure: x0.5 to x3 shown in section 4). "
      "Part I2t = its branch current squared x the time the event lasts (fuse time, or the pack protection delay if shorter). Full pack 14.6 V.\n")
    w("| Pack R | TVS model | Alternate path | Total I | TVS branch | Alternate branch | Fuse melts after | TVS I2t / 375 | D107 I2t / 202 | Q307 body diode |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    worst = {"tvs": 0, "d107": 0, "ia_max": 0, "I_max": 0, "t_max": 0}
    rows = []
    for rp in R_PACK:
        for tv in TVS_MODEL:
            for al in ALT_MODEL:
                I, it, ia, vn = solve(E_PACK[1], rp, tv, al)
                tf = FUSE_I2T / I ** 2
                e_t, e_a = it ** 2 * tf, ia ** 2 * tf
                worst["tvs"] = max(worst["tvs"], e_t / rating_tvs)
                worst["d107"] = max(worst["d107"], e_a / rating_d107)
                worst["ia_max"] = max(worst["ia_max"], ia)
                worst["I_max"] = max(worst["I_max"], I)
                worst["t_max"] = max(worst["t_max"], tf)
                rows.append((rp, tv, al, I, it, ia, vn, tf))
                w(f"| {rp*1e3:g} mohm | {tv[0].split(' (')[0]} | {al[0].replace('alternate path ', '')} | {I:.0f} A | {it:.0f} A | {ia:.0f} A | "
                  f"{tf*1e3:.1f} ms | {e_t:.0f} A2s = {100*e_t/rating_tvs:.0f} % | {e_a:.0f} A2s = {100*e_a/rating_d107:.0f} % | {ia:.0f} A for {tf*1e3:.1f} ms: NO RATING ON FILE |")
    w("")
    w(f"- Highest fault current {worst['I_max']:.0f} A: under the fuse's {FUSE_INT:g} A interrupting rating. Longest fuse time {worst['t_max']*1e3:.1f} ms.")
    w(f"- TVS crowbar: at most {100*worst['tvs']:.0f} % of its 8.3 ms forward-surge I2t. D107: at most {100*worst['d107']:.0f} % of its surge I2t "
      "(waveform ASSUMED). The body diode of the pack's charge-diode FET carries up to "
      f"{worst['ia_max']:.0f} A for milliseconds: there is no rating on file to hold it against (the only pulse figure is 440 A for 10 us).")
    w("")
    w("## 3b. Docks since V7: no alternate branch, the crowbar carries it all [calc]\n")
    w("GND -> D107 -> CHG_BUS -> body diode of Q405 -> middle node is stopped by Q408, whose body diode points P1_PK -> middle node (B04_ports.yaml; lm7480.md section 3). "
      "Same table with the alternate branch removed.\n")
    w("| Pack R | TVS model | Total I = TVS branch | Fuse melts after | TVS I2t / 375 | Dock node (OUT pin of the LM74800) |")
    w("|---|---|---|---|---|---|")
    NOALT = ("no alternate path", 1e6, 1e6)
    dock_rows = []
    for rp in R_PACK:
        for tv in TVS_MODEL:
            I, it, ia, vn = solve(E_PACK[1], rp, tv, NOALT)
            tf = FUSE_I2T / I ** 2
            dock_rows.append((rp, tv, I, it, vn, tf))
            w(f"| {rp*1e3:g} mohm | {tv[0].split(' (')[0]} | {I:.0f} A | {tf*1e3:.1f} ms | {it**2*tf:.0f} A2s = {100*it**2*tf/rating_tvs:.0f} % | -{vn:.2f} V against the -0.3 V row |")
    dw = max(r[3] ** 2 * r[5] / rating_tvs for r in dock_rows)
    dpk = max(r[3] for r in dock_rows)
    dvn = max(r[4] for r in dock_rows)
    w("")
    w(f"- Dock TVS: at most {100*dw:.0f} % of its 8.3 ms forward-surge I2t; peak {dpk:.0f} A against its 300 A IFSM for under 1 ms (short-pulse rating NOT ON FILE: UNVERIFIED, as section 5).")
    w(f"- **The dock charge FETs carry nothing** in this event (V6 had tens to 250 A in Q405's body diode, no rating on file): that risk is gone for the docks.")
    w(f"- **New part at risk: the LM74800 OUT pin (U407.9 / U437.9)** sits on the dock node, which goes to -{dvn:.2f} V at worst, against OUT to GND -0.3 V abs min with V(A) > 0 "
      "(lm7480.md section 3, p.4). The datasheet gives no OUT pin current rating and no clamp structure; its own remedy is 'a Schottky diode across the output and GND to absorb negative spikes' "
      "(p.33), which here is the crowbar D401 / D431 itself at a few volts. UNVERIFIED whether the pin survives; if it fails, that dock's charge path is lost (fails open: the dock still discharges through its Dd pair; "
      "fails with HGATE stuck on: the path stays an ideal diode, still one way). Pack isolation is kept either way: Q405 (DGATE FET) still blocks P1_PK -> CHG_BUS.")
    w("")
    w("## 4. Sensitivity: the pack's own protection, and the fuse's spread [calc]\n")
    w("If the pack's protection opens first, the fuse stays whole and the event is shorter. Fuse I2t x0.5 / x1 / x3 (ASSUMED spread of melting vs "
      "clearing). Worst row of section 3 for the TVS (lowest pack R, VF 3.5 V, 100 mohm alternate path) and for the alternate path (lowest pack R, VF 3.5 V, 10 mohm).\n")
    w("| Pack protection acts after | Fuse I2t factor | Fuse opens? | TVS I2t (% of 375) | D107 I2t (% of 202) | Body diode |")
    w("|---|---|---|---|---|---|")
    tv_w = [r for r in rows if r[0] == min(R_PACK) and r[1] is TVS_MODEL[1] and r[2] is ALT_MODEL[2]][0]
    al_w = [r for r in rows if r[0] == min(R_PACK) and r[1] is TVS_MODEL[1] and r[2] is ALT_MODEL[0]][0]
    for tb in T_BMS:
        for k in (0.5, 1.0, 3.0):
            tf_t = k * FUSE_I2T / tv_w[3] ** 2
            tf_a = k * FUSE_I2T / al_w[3] ** 2
            t_t = tf_t if tb is None else min(tb, tf_t)
            t_a = tf_a if tb is None else min(tb, tf_a)
            opens = "yes" if (tb is None or tf_t <= tb) else "no: the pack opens first"
            w(f"| {'never' if tb is None else f'{tb*1e3:g} ms'} | x{k:g} | {opens} | {100*tv_w[4]**2*t_t/rating_tvs:.0f} % | {100*al_w[5]**2*t_a/rating_d107:.0f} % | {al_w[5]:.0f} A for {t_a*1e3:.2f} ms |")
    w("")
    w("## 5. Verdict\n")
    w(f"- **The fuse opens before the crowbar TVS reaches its forward-surge rating in every row** (worst {100*worst['tvs']:.0f} % of 375 A2s), as long as the pack's "
      "own protection does not act first. If it acts first, the fuse stays whole and the pack has switched itself off: the event is shorter and every "
      "part sees less. Either outcome is safe for the TVS.")
    pk_t = max(r[4] for r in rows); pk_a = max(r[5] for r in rows)
    w(f"- **D107** stays at or under {100*worst['d107']:.0f} % of its surge I2t on the ASSUMED waveform.")
    w(f"- **Peaks above the surge figures:** the TVS branch peaks at {pk_t:.0f} A (rows with a 10 mohm pack) against its 300 A IFSM, and the alternate "
      f"branch at {pk_a:.0f} A against D107's 220 A IFSM, both for under 1 ms. The datasheets rate an 8.3 ms half sine; for a sub-millisecond pulse the "
      "I2t comparison is the usual one, but neither sheet gives a short-pulse rating: UNVERIFIED for packs under about 30 mohm.")
    w("- **NOT shown safe: the body diode of the reversed A pack's own charge-diode FET** (Q307 for A1, Q327 for A2; V7: not the docks, section 3b): tens to "
      "about 250 A for milliseconds, and no body-diode surge rating is on file. The split between the TVS and this path rests on two ASSUMED slopes. If "
      "it fails short, that pack's charge diode conducts both ways: the pack feeds CHG_BUS and, through the other packs' charge diodes when they are "
      "on, can charge them: **pack isolation is lost for that pack** (the known single-fault limit, D-028 item 3a). If it fails open, that pack is never charged again. Either is found by firmware "
      "(the charger's IBAT reading and the pack's voltage; V7: the charge monitor U103 is removed) and is a board repair.")
    vn_max = max(r[6] for r in rows)
    w(f"- **Also not safe on paper: everything on the charger rail CHG_BUS and the charger output CHG_BAT / CHG_OUT, whether or not the sun is up** "
      "(the sun only decides whether U101 is powered; the pins see the same negative rail either way; V7: only an A pack reversed does this, a dock no longer reaches CHG_BUS). The alternate branch runs GND -> D107 -> "
      f"CHG_BUS, so CHG_BUS sits at least one D107 forward drop below ground: VF {D107_VF_12A[0]} V typ / {D107_VF_12A[1]} V max at 12 A (fsv12100v.md p.2) "
      f"and more at the 12 to {pk_a:.0f} A of section 3 (VF rises with current, Fig. 4), and never further than the pack node ({vn_max:.2f} V worst row) [calc]. "
      "The parts on those nets (B01_charger.yaml net lines CHG_BUS, CHG_BAT, CHG_OUT, CHG_SRP, CHG_SRN):")
    w("  - V7: the charge monitor U103 (INA228) and its R160 / R152 / R153 are removed (critic 2026-12-03 M5); their V6 rows are in git.")
    w(f"  - **U101 (charger) SRP / SRN, pins 14 / 13**, through R105 / R106 10 ohm from CHG_OUT / CHG_BAT (abs min {BQ_SR_MIN} V, bq25756.md p.6): the same "
      "excursion; NOT safe. FB (pin 12) sees CHG_BAT through the R110 / R111 divider: attenuated, not computed.")
    w("  - **The output polymers C127, C137 (CHG_OUT) and C128, C138 (CHG_BAT)**, 35SVPF39M: reverse-voltage rating NOT ON FILE (bulk_caps.md has none). "
      "The charger's output-side FETs Q103 / Q104 offer a second path GND -> body diodes -> CHG_OUT in parallel with D107 (two drops, so it carries less): "
      "no body-diode surge rating on file either.")
    w("  - Not at risk on paper: the A-pack charge-diode controllers' ANODE pins on CHG_BUS (-65 V abs min, lm74700-q1.md section 3), the LM74800 A pins on CHG_BUS (-65 V abs min, lm7480.md section 3; C to A at most the dock voltage plus the CHG_BUS excursion, under 85 V), D107 itself (section 3), R143.")
    w("- **The other packs are not in the loop** (section 1); no pack charges another during or after the event.")
    w("- Removing the TVS's dependence on an assumption needs: the Brightking SMDJ16A forward curve, the NTMFS5C670NL body-diode surge rating, the "
      "LF-H / PR-CU-R567 internal resistance and short-circuit delay. Bench: a sacrificial board, a real pack on its real leads, scope on the node, the "
      "fuse and both branches (one shunt each).\n")
    w("## 6. What the owner signs\n")
    w("> A pack plugged in reversed, on an A header or a dock, is caught by its crowbar TVS and ends with that pack's fuse open (F301, F321, F401 or F431) "
      "or with the pack's own protection switched off. Replace the fuse after checking the pack polarity. No other pack is affected. On the way, day or "
      "night, these parts are taken outside their ratings for about a millisecond and may be damaged. A pack reversed: its charge-diode FET (Q307 or Q327: "
      "tens to about 250 A in its body diode, no rating on file; if it fails short, that pack loses its isolation); the charger U101 sense pins SRP / SRN; "
      "the charger output polymers C127, C128, C137, C138 (no reverse rating on file). A dock reversed (V7): only its LM74800 OUT pin (U407 or U437, the dock "
      "node goes a few volts below ground against a -0.3 V row); the charger side is not touched. After any reversed plug: check that the pack still charges "
      "and that the charger still reports normally; if not, the board needs a repair.\n")
    w("## 7. Changes from the pre-V6 analysis\n")
    w("- The LM74502 stage, the leak-return Schottkies D302 / D322 / D404 / D434, the clamp transistor Q304 and the 30 s wait rule of "
      "`pack_isolation_a2.md` 3.4 / 3.5 are gone with the stages: **the wait rule is withdrawn** (no window exists: the fuse is always in the loop).")
    w("- The pack-side TVS changed from bidirectional (SMDJ15CA, which does NOT conduct at -14.6 V: stand-off 15 V either sign) to unidirectional (SMDJ16A): "
      "without that change a reversed pack would put -14.6 V on the pack node with nothing to open the fuse, and the charge-diode body diode alone would "
      "carry the fault.")
    OUT.write_text("\n".join(L) + "\n")
    print(f"I max {worst['I_max']:.0f} A, fuse time max {worst['t_max']*1e3:.1f} ms, TVS {100*worst['tvs']:.0f} %, D107 {100*worst['d107']:.0f} %, body diode up to {worst['ia_max']:.0f} A")


if __name__ == "__main__":
    main()
