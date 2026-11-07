"""Audit C: electrical checks for rev10 from rev10/layout.json + datasheet facts (sources/datasheet_facts.md).
Writes c_electrical.json and img/schematic_rev10.svg. Every assumption is labelled ASSUMED."""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
J = json.loads((ROOT / "rev10/layout.json").read_text())
OUT = ROOT / "reports/rev10/audit"
res = {}
# ---------------- 1. wire vs fuse ----------------
AMP = {14: 36, 16: 25, 18: 20, 22: 10}          # Remington, 200 C insulation, bundled 2-3, 30 C ambient
K60 = 0.94                                        # ambient 51-60 C correction (Remington)
OHM_M = {14: 0.00828, 16: 0.0132, 18: 0.0210, 22: 0.0530}   # copper ohm/m at 20 C (standard AWG table)
rows = []
for c in J["electrical"]["circuits"]:
    a = c["awg"]; f = c["fuse_A"]; amp = AMP[a] * K60
    rows.append(dict(circuit=c["name"], awg=a, fuse_A=f or None, ampacity_60C_A=round(amp, 1),
                     protected=(f == 0 and c["name"].startswith("boost output")) or (0 < f <= amp),
                     protector=("converter current limit 125-210 % x 2.5 A = 5.3 A max" if f == 0 else f"{f} A ATO"),
                     drop_mV_at_peak=round(1000 * c["i_peak_A"] * 2 * c["len_mm"] / 1000 * OHM_M[a], 0)))
rows.append(dict(circuit="brick lead upstream of the A main fuse (and each pack fuse)", awg=18, fuse_A=None,
                 ampacity_60C_A=round(AMP[18] * K60, 1), protected=16 <= AMP[18] * K60,
                 protector="brick PCM only: over-current > 16 A, short-circuit (BatterySpace)"))
rows.append(dict(circuit="boost remote line (relay NC to R.C / -Vin)", awg=22, fuse_A=10, ampacity_60C_A=round(AMP[22] * K60, 1),
                 protected=False, protector="only the 10 A boost fuse if the remote lead shorts to +bus: 10 A > 9.4 A rating (signal carries < 1 mA normally)"))
rows.append(dict(circuit="FHAC0001ZXJ holder pigtail (16 AWG) spliced into the 14 AWG Powerpole feeds", awg=16, fuse_A=10,
                 ampacity_60C_A=round(AMP[16] * K60, 1), protected=True, protector="10 A ATO (the 16 AWG pigtail sets the circuit's weakest link)"))
res["wire_vs_fuse"] = rows
# ---------------- 2. currents ----------------
V = dict(nom=12.8, low=10.0, pcm_cut=9.2)
ETA_LOW = 0.88   # ASSUMED: RSDW60 92 % is at 24 V in only; 88 % assumed at 9-10 V in
cur = {}
for P_out, lab in ((35, "Starlink average 35 W"), (60, "Starlink rated 60 W"), (75, "Starlink unofficial boot peak 75 W (within 125 % OLP)")):
    cur[lab] = {k: round(P_out / ETA_LOW / v, 2) for k, v in V.items()}
res["boost_input_A"] = cur
pi_peak_W = 25.0      # Witty Pi 5 max output 5 V x 5 A
pi_typ_W = 5.0        # ASSUMED Pi 5 + SSD + USB WiFi typical (layout: 3.5 typ Pi stack)
ETA_W = 0.90          # ASSUMED Witty Pi buck
res["witty_pi_input_A"] = {"typ_at_12.8V": round(pi_typ_W / ETA_W / 12.8, 2), "max_at_9.2V": round(pi_peak_W / ETA_W / 9.2, 2)}
worst_bus = cur["Starlink rated 60 W"]["pcm_cut"] + res["witty_pi_input_A"]["max_at_9.2V"]
worst_boot = cur["Starlink unofficial boot peak 75 W (within 125 % OLP)"]["pcm_cut"] + res["witty_pi_input_A"]["max_at_9.2V"]
res["bus_worst_A"] = dict(rated_60W=round(worst_bus, 1), boot_75W=round(worst_boot, 1),
                          per_brick_three_parallel=round(worst_boot / 3, 1), A_alone_vs_10A_main_pct=round(100 * worst_boot / 10, 0),
                          pcm_limit_A=16)
res["fuse_loading_pct"] = {"boost 10 A at 60 W, 9.2 V": round(100 * cur["Starlink rated 60 W"]["pcm_cut"] / 10, 0),
                           "boost 10 A at 75 W boot, 9.2 V": round(100 * cur["Starlink unofficial boot peak 75 W (within 125 % OLP)"]["pcm_cut"] / 10, 0),
                           "Witty Pi 5 A at 25 W, 9.2 V": round(100 * res["witty_pi_input_A"]["max_at_9.2V"] / 5, 0),
                           "ATO 257: 110 % holds 100 h min; 135 % opens 0.75-600 s; 200 % 0.15-5 s": None,
                           "Mean Well recommendation": "12 A slow-blow on the RSDW60F input"}
# ---------------- 3. parallel mismatch ----------------
R_brick = 0.070      # ASSUMED: 4S2P 26650 LFP ~25 mOhm/cell -> 50 mOhm + PCM FETs ~20 mOhm
R_path = 2 * 0.33 * OHM_M[14] + 2 * 0.15 * OHM_M[18] * 2 + 2 * 0.0077 + 2 * 0.001 + 0.004
loop = 2 * R_brick + R_path
mism = []
for dv, lab in ((0.2, "both 'full', rested 13.4 vs 13.2 V"), (1.4, "full 13.4 V vs ~10 % SOC 12.0 V"), (3.4, "full 13.4 V vs flat 10.0 V")):
    mism.append(dict(case=lab, dV=dv, initial_A=round(dv / loop, 1)))
res["parallel_mismatch"] = dict(loop_ohm=round(loop, 3), cases=mism,
                                note="10 A fuses on both sides of the link; PCM trips at > 16 A. A flat pack docked onto full ones can blow its 10 A fuse")
# ---------------- 8. runtime ----------------
wh_nom = 3 * 12.8 * 6.6
usable = wh_nom * 0.90   # ASSUMED 90 % usable to the 9.2 V PCM cut at C/5
eta_b = 0.90             # ASSUMED boost at 12.8 V in
rt = {}
for sl in (25, 32.5, 40):
    load = sl / eta_b + pi_typ_W / ETA_W + 0.4
    rt[f"always-on, Starlink {sl} W"] = dict(load_W=round(load, 1), hours=round(usable / load, 1))
sch = J["electrical"]["schedule"]
on_h = 4.0
day = on_h * (32.5 / eta_b + 0.4) + 24 * pi_typ_W / ETA_W
rt["schedule (Starlink 4 h/day incl. nightly 1 h, Pi always on)"] = dict(Wh_per_day=round(day, 0), hours=round(usable / day * 24, 1))
res["runtime"] = dict(nominal_Wh=round(wh_nom, 1), usable_Wh=round(usable, 0), cases=rt, bom_claim="228 Wh usable; ~5 h always-on at ~42 W; 17-26 h on schedule")
# ---------------- 5. relay coil energy ----------------
res["coil_energy_Wh_day"] = {"rev10 (coil on = Starlink on), schedule 4 h": round(0.4 * on_h, 1),
                             "rev10, always-on demo": round(0.4 * 24, 1),
                             "SPARROW wiring (NC feeds Starlink, coil on = off), schedule": round(0.4 * (24 - on_h), 1)}
# ---------------- 9. thermal ----------------
SIG = 5.67e-8
def h_nat(dT, L=0.10):
    return 1.42 * (max(dT, 0.1) / L) ** 0.25
def h_rad(Ts, Ta, eps):
    T1, T2 = Ts + 273.15, Ta + 273.15
    return eps * SIG * (T1 ** 2 + T2 ** 2) * (T1 + T2)
A_plate = 0.116 * 0.064          # window (plate 124 x 72, 4 mm inset)
A_cover = 0.151 * 0.190 - A_plate
A_side = (2 * 0.19 + 0.151) * 0.086   # A's side + tail + tip walls (tip partly in the dish recess)
def solve(Ta, q_boost, q_air, eps_plate, side_credit=0.5, top_rise=10.0):
    Tair, Tp = Ta + 20, Ta + 30
    for _ in range(200):
        hp = h_nat(Tp - Ta) + h_rad(Tp, Ta, eps_plate)
        U_wall = 1 / (1 / 6.0 + 0.003 / 0.17 + 1 / (h_nat(10) + h_rad(Ta + 10, Ta, 0.9)))
        G_walls = U_wall * (A_cover + side_credit * A_side)
        G_top = 1 / (1 / 6.0 + 0.002 / 0.17 + 1 / 6.0) * 0.151 * 0.16    # top floor to the warm dish back
        G_ap = 6.0 * A_plate                                            # inside air to the plate's inner face
        # plate node: q_boost + G_ap (Tair - Tp) = hp A_plate (Tp - Ta)
        Tp_new = (q_boost + G_ap * Tair + hp * A_plate * Ta) / (G_ap + hp * A_plate)
        # air node: q_air = G_walls (Tair - Ta) + G_top (Tair - (Ta + top_rise)) + G_ap (Tair - Tp)
        Tair_new = (q_air + G_walls * Ta + G_top * (Ta + top_rise) + G_ap * Tp_new) / (G_walls + G_top + G_ap)
        Tair, Tp = 0.5 * Tair + 0.5 * Tair_new, 0.5 * Tp + 0.5 * Tp_new
    return round(Tair, 1), round(Tp, 1)
cases = {}
for lab, Ta, qb, qa in (("TEDx 22 C, Starlink 35 W, Pi typ", 22, 3.9, 5.0 / 0.9 + 0.4 + 0.1),
                        ("TEDx 22 C, Starlink 60 W, Pi peak 13 W", 22, 6.7, 13 / 0.9 + 0.4 + 0.1),
                        ("field 35 C shade, Starlink 35 W, Pi typ", 35, 3.9, 5.0 / 0.9 + 0.4 + 0.1)):
    for eps, el in ((0.09, "bare 6061 plate (eps 0.09)"), (0.9, "black-painted/anodised plate (eps 0.9)")):
        cases[f"{lab}; {el}"] = dict(zip(("air_C", "plate_C"), solve(Ta, qb, qa, eps)))
res["thermal"] = dict(model="2-node (inside air, plate) with natural convection h = 1.42 (dT/L)^0.25 + radiation; walls 3 mm ASA k 0.17; "
                      "packs shield half of A's side walls; top floor sees the dish back at ambient + 10 K. Panel open (plate exposed). ASSUMED inputs.",
                      cases=cases, limits=dict(brick_charge_C=45, brick_discharge_C=60, ASA_HDT_1p8MPa_C="86 (Prusament) - 100 (Polymaker)",
                                               boost_derating="100 % to 50 C ambient, ~80 % at 60 C", tape_8805_shear_70C_MPa=0.11))
(OUT / "c_electrical.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1)[:6000])
