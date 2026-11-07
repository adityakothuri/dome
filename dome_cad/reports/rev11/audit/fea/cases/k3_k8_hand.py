"""K3-K8: hand calculations (no FEA: the 8 GB machine ran out of memory on large meshes, so only the kickstand cases
K1/K2 were solved by FEA). Materials as fealib. Each case: load, formula, stress, SF (Pass >= 2, Marginal 1.5-2, Fail < 1.5)."""
import json, math
s_xy, s_z, s_int, hot = 43.8, 32.0, 11.0, 0.65
tau_int = s_int * 0.577
g = 9.81
m_A2B = 4.679 - 1.100          # kit minus the Mini, kg (a8, rev11)
m_pack = 0.816 + 0.068 + 0.025
out = {}
def verdict(sf): return "Pass" if sf >= 2 else ("Marginal" if sf >= 1.5 else "Fail")
# K3 latch: cantilever arm t 3, L 25 to the tooth; snap-in deflection = tooth height 1.2, key release lift 1.46
for lab, d in (("snap-in (tooth 1.2 mm)", 1.2), ("key release (1.46 mm lift)", 1.46)):
    eps = 1.5 * 3.0 * d / 25.0 ** 2 * 100
    out[f"K3 latch strain, {lab}"] = dict(strain_pct=round(eps, 2), allow_single=2.3, allow_repeated=1.4,
        SF_single=round(2.3 / eps, 2), SF_repeated=round(1.4 / eps, 2), verdict=verdict(1.4 / eps) + " (repeated use) / " + verdict(2.3 / eps) + " (single snap)",
        note="arm printed flat (latch teeth up): bending fibres in XY")
F3 = m_A2B * g * 3
tau = F3 / 2 / (9.0 * 2.0)
out["K3 A+2B hanging on the dish at 3 g, teeth only"] = dict(load_N=round(F3, 1), tooth_root_shear_MPa=round(tau, 2),
    SF_23C=round(tau_int / tau, 2), SF_60C=round(tau_int * hot / tau, 2), verdict=verdict(tau_int / tau),
    note="hanging top edge up, gravity pulls A toward the slide-out direction, so the two 9 x 2 tooth roots carry it in shear across layers (interlayer 11 MPa x 0.577). On a tree the strap carries A and the packs (CLAUDE.md 5); this is the strap-less bound.")
# K4 pack: 3 g along the slide on the M4 x 30 into an M4 x 8.1 insert; 50 N pry at the far end on the dovetail
F4 = m_pack * g * 3
out["K4 pack 3 g on the M4 screw"] = dict(load_N=round(F4, 1), insert_pullout_N="963 (PEM IUTA-M4, moulded ABS)", SF=round(963 / F4, 1), verdict="Pass")
R = 50 * 150 / (2 / 3 * 125); q = 2 * R / 125; sig = 6 * q * 3.0 / 1.6 ** 2
out["K4 50 N sideways pry at the pack's far end (dovetail lip)"] = dict(peak_line_load_N_mm=round(q, 2), lip_root_bending_MPa=round(sig, 1),
    SF_23C=round(s_int / sig, 2), SF_60C=round(s_int * hot / sig, 2), verdict=verdict(s_int / sig),
    note="linear reaction along 125 mm of engaged dovetail; 1.6 mm wall behind the 3 mm-reach groove bends across layers (shell prints dish side down). Do not lift or pry the kit by a pack.")
# K5 wind 20 m/s
q = 0.5 * 1.2 * 20 ** 2; A = 0.2985 * 0.259
for cd in (1.2, 2.0):
    Fw = q * A * cd
    out[f"K5 wind 20 m/s Cd {cd}"] = dict(force_N=round(Fw, 1), note="dish strapped to the tree: wind on the face presses the dish onto A (compression). Wind from behind is taken by the v41 rails and nose blocks in z: about 104 mm of flank lip; " +
        f"shear about {Fw / (2 * 52 * 2.0):.2f} MPa on 2 x 52 x 2 mm lip roots", SF=round(tau_int / (Fw / (2 * 52 * 2.0)), 1), verdict="Pass")
# K6 drop equivalent 10 g on a brick (816 g)
F6 = 0.816 * g * 10
out["K6 drop equivalent: 10 g on A's brick (VHB to the top floor)"] = dict(load_N=round(F6, 1), VHB_area_needed_mm2=round(F6 / 0.085, 0),
    note="VHB 5952 dynamic design value 85 kPa; brick face 140 x 65 = 9100 mm2. Use at least 1000 mm2 of VHB (e.g. 2 strips 19 x 30 at each end)", verdict="Pass if >= 1000 mm2 of VHB")
p = F6 / (56 * 140); sig = 0.3 * p * 56 ** 2 / 3 ** 2
out["K6 drop equivalent: pack brick onto its 3 mm lid"] = dict(lid_bending_MPa=round(sig, 2), SF=round(s_xy / sig, 0),
    screw_load_N=round(F6 / 4, 1), verdict="Pass", note="ROUGH static equivalent, not a drop simulation")
# K7 cover seal
for k in (0.37, 0.93):
    for span, wid in ((105.0, 50.0), (95.0, 50.0)):
        I = wid * 3 ** 3 / 12
        dmax = k * span ** 4 / (384 * 2379 * I)
        out[f"K7 cord {k} N/mm, span {span:.0f} mm"] = dict(cover_gap_mm=round(dmax, 2), squeeze_mm=0.30, verdict="Pass" if dmax < 0.15 else ("Marginal" if dmax < 0.3 else "Fail"))
out["K7 total cord force"] = dict(N=round(0.93 * 650, 0), per_screw_N=round(0.93 * 650 / 8, 0), insert_SF=round(730 / (0.93 * 650 / 8), 1),
    note="fixed-fixed strip of 50 mm effective width between screws; the bonded aluminium plate stiffens the middle, so this is pessimistic for the side spans")
# K8 boost on 3M 8805
F8 = 0.0376 * g * 10
out["K8 boost on 8805 tape at 10 g, 70 C"] = dict(shear_MPa=round(F8 / 1290, 4), allow_70C_MPa=0.11, SF=round(0.11 / (F8 / 1290), 0), verdict="Pass")
for k, v in out.items(): print(k, v)
json.dump(out, open("out/k3_k8_hand.json", "w"), indent=1)
