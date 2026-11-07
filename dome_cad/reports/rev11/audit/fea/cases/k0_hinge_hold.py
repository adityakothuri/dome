"""K0: rigid-body kickstand hold (run with .venv). With frictionless contacts (worst case) the kit on its tail edge + panel foot
is a mechanism held only by the two constant-torque hinges. Panel free body: foot reaction N_P (up) at the foot, hinge reaction
and hinge moment M_h at the axis. M_h = N_P * (y_foot - y_hinge) - W_panel * (y_panel_cg - y_hinge) ... (panel weight helps or
hurts depending on side). Available: 2 x 2.3 N m x 0.8 (Southco +-20 %) = 3.68 N m. Also: hand press on the dish top edge
that makes the stand slip; Southco radial limit 155 N/hinge; 10 deg slope (gravity tilted +-10 deg in the pitch plane)."""
import json, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "scripts"))
import rev11_layout  # noqa
import layout_p1 as L  # noqa
A8 = json.loads((ROOT / "reports/rev11/audit/a8_mass_tip.json").read_text())
T_NOM, T_MIN = 2 * 2.3, 2 * 2.3 * 0.8
T_224F_MIN = 2 * 2.7 * 0.8          # Southco E6-10-224F-50 (same medium body): 2.7 N m forward, 1.6 reverse
z0 = -9.5 - L.D
def pose(th):
    t = math.radians(th)
    def f(y, z):
        yy, zz = y - L.Y_TAIL, z - z0
        return np.array([yy * math.cos(t) - zz * math.sin(t), yy * math.sin(t) + zz * math.cos(t)])
    return f
asa = 1.07e-3 * 0.65
panel_m = 111.33 * 1000 * asa / 1000            # kg (CAD volume 111.3 cm3)
rows = []
for r in [x for x in A8["tilts"] if x["fill"] == 0.65]:
    th = r["tilt"]; f = pose(th)
    W = r["mass_kg"] * 9.81
    y_cg = r["cg_mm"][1]
    phi = L.STAND["phi"][th]
    hy, hn = L.STAND["hinge"]
    yh = f(hy, -9.5 - (L.D + hn)) + np.array([0, -r["ground_offset_mm"]])
    fy, fn = L.stand_pt(phi, L.STAND["reach"], L.STAND["v_mid"])
    foot = f(fy, -9.5 - (L.D + fn)) + np.array([0, -r["ground_offset_mm"]])
    y_foot = foot[0]                               # rounded-edge centre; contact directly below it
    py_, pn_ = L.stand_pt(phi, L.STAND["reach"] / 2, L.STAND["v_mid"])
    pcg = f(py_, -9.5 - (L.D + pn_))
    Wp = panel_m * 9.81
    def hinge_moment(W_eff, ycg_eff, P_press=0.0, y_press=0.0):
        # whole kit, moments about the tail edge (y=0): N_P y_foot = W ycg + P y_press
        NP = (W_eff * ycg_eff + P_press * y_press) / y_foot
        # panel FBD about the hinge axis: foot force up at y_foot, panel weight down at its cg
        return NP, NP * (y_foot - yh[0]) - Wp * (pcg[0] - yh[0])
    NP, Mh = hinge_moment(W, y_cg)
    # dish top edge (ground frame) for a hand press: dish top point at y_dish = +149.5 (top edge), z = 0 face plane approx
    top = f(149.5, 6.6)
    P_slip = (T_MIN * 1000 - Mh) / ((y_foot - yh[0]) * top[0] / y_foot) if top[0] > 0 else float("nan")
    slope = {}
    for s in (+10, -10):
        H = r["cg_mm"][2]
        ycg_s = y_cg + H * math.tan(math.radians(s))     # gravity tilted: CG projection shifts by H tan(s)
        NPs, Mhs = hinge_moment(W * math.cos(math.radians(s)), ycg_s)
        slope[f"{s:+d} deg"] = dict(N_P=round(NPs, 1), M_h=round(Mhs, 2), SF=round(T_MIN / Mhs, 2) if Mhs > 0 else "n/a (moment reverses)", SF_224F_rubber=round(T_224F_MIN * 1000 / (Mhs - 0.5 * NPs * yh[1]), 2))
    rows.append(dict(tilt=th, panel_phi=round(phi, 1), weight_N=round(W, 1), cg_y=y_cg, foot_y=round(float(y_foot), 1),
                     hinge_y=round(float(yh[0]), 1), hinge_z=round(float(yh[1]), 1), N_foot=round(NP, 1),
                     M_hinge_Nm=round(Mh / 1000, 3), SF_hold_min_torque=round(T_MIN / (Mh / 1000), 2),
                     SF_hold_nominal=round(T_NOM / (Mh / 1000), 2), hinge_radial_N_each=round(NP / 2, 1), radial_SF=round(155 / (NP / 2), 1),
                     press_at_dish_top_to_slip_N=round(P_slip, 1),
                     SF_hold_224F=round(T_224F_MIN / (Mh / 1000), 2),
                     SF_hold_rubber_mu0p5=round(T_MIN / ((Mh - 0.5 * NP * yh[1]) / 1000), 2),
                     SF_hold_224F_rubber=round(T_224F_MIN / ((Mh - 0.5 * NP * yh[1]) / 1000), 2),
                     slope_10deg={k: dict(v, M_h=round(v["M_h"] / 1000, 3), SF=(round(T_MIN / (v["M_h"] / 1000), 2) if v["M_h"] > 0 else v["SF"])) for k, v in slope.items()}))
for x in rows:
    print(json.dumps(x))
json.dump(dict(model=__doc__, T_min_Nm=T_MIN, rows=rows), open(ROOT / "reports/rev11/audit/fea/out/k0_hinge_hold.json", "w"), indent=1)
