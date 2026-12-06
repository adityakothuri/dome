"""System-level simulation of the Dome A board as it stands (intent netlist 1ddf02e, floorplan V19) inside the v2 enclosure.

NOT a circuit (SPICE) simulation: there is no schematic yet. It integrates, minute by minute, the behaviour the board's own files
specify, with every number taken from them (source in the comment):
  PV string -> BQ25756 MPPT charger (efficiency, ceilings) -> four per-pack charge paths (limits, temperature gates)
  packs -> ideal-diode OR bank -> loads (Pi 5 through its buck, Starlink through the smart switch, board quiescent)
  Pi under-voltage cut, dish SoC rule, no-host fallback, box heat balance -> A pack temperature -> charge gate.
Run: .venv/bin/python v2/scripts/board_sim.py (writes results.json, logs.json next to itself; copies of the 6 Dec run are in v2/out/board_sim/)."""
import json
import math
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent
DT = 60.0                                    # s

# ---- packs. A: 2 x LF-H 57.6 Wh, max charge 3.45 A (DECISIONS 391). Docks: PR-CU-R567 84.48 Wh, max 3.3 A (DECISIONS 645)
# per the BOARD. NB: the CAD's wings carry BatterySpace product 266 (84 Wh, 16 A PCM): same energy, different pack.
PACKS = [dict(name="A1", wh=57.6, imax=3.45, path=3.00, inside=True, r=0.06), dict(name="A2", wh=57.6, imax=3.45, path=3.00, inside=True, r=0.06),
         dict(name="dock R", wh=84.48, imax=3.3, path=2.85, inside=False, r=0.05), dict(name="dock L", wh=84.48, imax=3.3, path=2.85, inside=False, r=0.05)]
SOC = np.array([0, .05, .10, .20, .30, .40, .50, .60, .70, .80, .90, .95, 1.0])
OCV = np.array([10.0, 12.0, 12.8, 13.0, 13.1, 13.15, 13.2, 13.25, 13.3, 13.35, 13.4, 13.5, 13.6])   # 4S LiFePO4, typical (ASSUMED shape)
ocv = lambda s: float(np.interp(s, SOC, OCV))
# ---- charger: PV->bus 95 % (worst 92.5) (energy_v6, thermal.md 1); ceilings 7.34 A host + dock lines, 5.92 A A pair only, 2.21 A no host
# (energy_v6, ichg_hw_ceiling.md); absorb 14.2 V, hold 13.5 V (charger_bq25756.md 1)
EFF = 0.95
CEIL_HOST, CEIL_NOHOST = 7.34, 2.21
# ---- PV: two 100 W panels in series (D-022), derate 0.8 (ASSUMED: dirt, heat, 80 m cable), half-sine day 6:00-18:00 scaled to PSH (energy_v6 model)
P_ARRAY = 200.0 * 0.80
# ---- loads. Pi awake 4.24 W at the header, buck 90 % (energy_v6); halted 15.3 mW at 60 % (energy_v6); board idle 874 uA (energy_v6, fw)
PI_W, PI_EFF, PI_HALT_W = 4.24, 0.90, 0.0153 / 0.60
BOARD_IDLE_A = 874e-6
DISH_W = 30.0                                 # Starlink Mini typical draw, 25-40 W (Starlink spec, as the CAD and board files use); switch limit 6.7 A (thermal.md)
PI_STOP, PI_START = 10.44, 11.85              # pi_uv_cut.md: TPS56837 EN divider, nominal
DISH_MIN_SOC = 0.20                           # SPEC 1.5: dish only above 20 % SoC
# ---- temperature: A pack charge gate trips at 44.8 C, releases 43.8 (a_pack_temp_gate.md 2, B3380). Docks: same 0-45 C window via the Pi (ASSUMED)
GATE_HOT, GATE_REL = 44.8, 43.8
# box: sheds 8 W at 25 K (board RISKS R-011) = 0.32 W/K; the enclosure estimate is 11-14 W at 25 K = 0.44-0.56 W/K. Heat capacity: packs 1.04 kg,
# lid 0.17 kg Al, base 0.28 kg ASA, board + Pi ~ 0.3 kg => about 1900 J/K (my estimate)
C_BOX = 1900.0
# Salonga in January, shade: 22 C at 05:00, 31 C at 14:00 (ASSUMED climate normals); hot case 34 C


def irr(h, psh):
    """W per W of array: half-sine 06:00-18:00 whose integral is psh hours"""
    if 6 <= h < 18:
        return psh * math.pi / 24.0 * math.sin(math.pi * (h - 6) / 12.0)
    return 0.0


def run(name, days=5, psh=4.0, psh_days=None, tmax=31.0, g=0.32, host=True, dish_sched="rev10", pi_mode="on", soc0=0.6, gate_hot=GATE_HOT):
    n = int(days * 86400 / DT)
    soc = np.array([soc0] * 4, float)
    tbox = 30.0
    pi_on, gate = True, [True, True, True, True]
    log = {k: [] for k in ("t", "soc_A1", "soc_A2", "soc_R", "soc_L", "vbus", "tbox", "tout", "pv_w", "chg_a", "pi", "dish", "gateA")}
    e = dict(harvest=0.0, pi=0.0, dish=0.0, board=0.0, dish_h=0.0, pi_h=0.0, gate_off_min=0, max_tbox=0.0, min_soc=1.0, pi_cuts=0)
    for k in range(n):
        t = k * DT / 3600.0
        h = t % 24
        day = int(t // 24)
        P = psh_days[day] if psh_days else psh
        to = 22.0 + (tmax - 22.0) * max(0.0, math.sin(math.pi * (h - 5.0) / 18.0)) if 5 <= h <= 23 else 22.0
        # ---- schedules
        if pi_mode == "on":
            pi_want = True
        else:
            pi_want = (h % 6) < 0.5                           # 4 x 30 min wakes
        if dish_sched == "rev10":
            dish_want = (9 <= h < 11) or (15 <= h < 17) or (20 <= h < 20.65)   # 4 h + 0.65 h boots (rev10 schedule, energy_v6 (a))
        elif dish_sched == "1h":
            dish_want = 12 <= h < 13
        elif dish_sched == "spec":
            dish_want = True
        else:
            dish_want = False
        bank_soc = float(np.dot(soc, [p["wh"] for p in PACKS]) / sum(p["wh"] for p in PACKS))
        # ---- bus voltage: ideal-diode OR, solve sum((ocv_i - V)/r_i)+ = I
        def bus_for(I):
            lo, hi = 6.0, 14.6
            for _ in range(40):
                v = 0.5 * (lo + hi)
                s = sum(max(0.0, (ocv(soc[i]) - v) / p["r"]) for i, p in enumerate(PACKS) if soc[i] > 0.001)
                lo, hi = (v, hi) if s > I else (lo, v)
            return v
        v_est = bus_for(1.0)
        # Pi UV cut (hardware, hysteresis)
        if pi_on and v_est < PI_STOP:
            pi_on = False; e["pi_cuts"] += 1
        elif not pi_on and v_est > PI_START:
            pi_on = True
        pi_awake = pi_on and pi_want
        host_ok = host and pi_awake
        dish_on = host and pi_awake and dish_want and bank_soc > DISH_MIN_SOC       # a hung Pi runs no schedule
        p_load = (PI_W / PI_EFF if pi_awake else PI_HALT_W) + (DISH_W if dish_on else 0.0) + BOARD_IDLE_A * v_est
        i_load = p_load / max(v_est, 7.0)
        v = bus_for(i_load)
        # discharge shares
        dis = np.array([max(0.0, (ocv(soc[i]) - v) / p["r"]) if soc[i] > 0.001 else 0.0 for i, p in enumerate(PACKS)])
        if dis.sum() > 0:
            dis *= i_load / dis.sum()
        # ---- temperatures and gates (A packs at box air; docks at outside air + 3 K, ASSUMED)
        ptemp = [tbox, tbox, to + 3.0, to + 3.0]
        for i in range(4):
            if gate[i] and ptemp[i] > gate_hot:
                gate[i] = False
            elif not gate[i] and ptemp[i] < gate_hot - 1.0:
                gate[i] = True
        # ---- charging
        pv_w = P_ARRAY * irr(h, P)
        ceil = CEIL_HOST if host_ok else CEIL_NOHOST
        want = []
        for i, p in enumerate(PACKS):
            dock = not p["inside"]
            en = gate[i] and (host_ok or not dock)                  # docks charge only while the Pi runs (D-032, energy_v6)
            lim = min(p["path"], p["imax"]) if host_ok else (CEIL_NOHOST / 2 if not dock else 0.0)
            taper = 1.0 if soc[i] < 0.90 else max(0.0, (1.0 - soc[i]) / 0.10)   # CV taper above 90 % (ASSUMED shape)
            want.append(lim * taper if en else 0.0)
        want = np.array(want)
        avail_a = min(pv_w * EFF / max(v, 9.0), ceil)
        chg = want * (avail_a / want.sum()) if want.sum() > avail_a and want.sum() > 0 else want
        if not all(gate[:2]) and pv_w > 5:
            e["gate_off_min"] += 1
        p_used = float(chg.sum() * v / EFF)
        # ---- integrate packs
        for i, p in enumerate(PACKS):
            ah = p["wh"] / 12.8
            soc[i] = min(1.0, max(0.0, soc[i] + (chg[i] - dis[i]) * DT / 3600 / ah))
        # ---- box heat: Pi (all its power ends inside), its buck loss, charger loss, pack I2R inside, switch + diodes (thermal.md order 0.5 W when dish on)
        q = (PI_W / PI_EFF if pi_awake else PI_HALT_W) + p_used * (1 - EFF) + sum((chg[i] ** 2 + dis[i] ** 2) * PACKS[i]["r"] for i in range(2)) + (0.6 if dish_on else 0.05)
        tbox += (q - g * (tbox - to)) * DT / C_BOX
        # ---- bookkeeping
        e["harvest"] += p_used * DT / 3600 * EFF
        e["pi"] += (PI_W / PI_EFF if pi_awake else PI_HALT_W) * DT / 3600
        e["dish"] += (DISH_W if dish_on else 0) * DT / 3600
        e["dish_h"] += DT / 3600 if dish_on else 0
        e["pi_h"] += DT / 3600 if pi_awake else 0
        e["max_tbox"] = max(e["max_tbox"], tbox)
        e["min_soc"] = min(e["min_soc"], bank_soc)
        if k % 10 == 0:
            for key, val in zip(log, (t, *soc, v, tbox, to, pv_w, chg.sum(), int(pi_awake), int(dish_on), int(gate[0] and gate[1]))):
                log[key].append(round(float(val), 4))
    e = {k: round(v, 2) if isinstance(v, float) else v for k, v in e.items()}
    e.update(days=days, end_soc=round(bank_soc, 3), harvest_per_day=round(e["harvest"] / days, 1), dish_h_per_day=round(e["dish_h"] / days, 2),
             pi_h_per_day=round(e["pi_h"] / days, 2), heat_gate_off_h_per_day=round(e["gate_off_min"] / 60 / days, 2))
    return name, e, log


SCEN = [
    ("1 typical day, rev10 dish schedule (4 h), Pi always on", dict(psh=4.0, g=0.32)),
    ("2 same, box sheds heat as the enclosure estimate (0.5 W/K)", dict(psh=4.0, g=0.50)),
    ("3 hot spell, 34 C in the shade", dict(psh=4.0, tmax=34.0, g=0.32)),
    ("4 a week of cloud: 2 PSH", dict(days=7, psh=2.0, g=0.32)),
    ("5 Pi hung (no host): 2.21 A ceiling, docks not charged", dict(psh=4.0, host=False, g=0.32)),
    ("6 dish on all day (SPEC 1.5)", dict(psh=4.0, dish_sched="spec", g=0.32)),
    ("7 scheduled Pi (4 x 30 min), dish 1 h", dict(psh=4.0, pi_mode="sched", dish_sched="1h", g=0.32)),
    ("8 = 1 with the A packs' heat gate disabled (what the gate costs)", dict(psh=4.0, g=0.32, gate_hot=99.0)),
    ("9 = 4 (cloudy week) with the gate disabled", dict(days=7, psh=2.0, g=0.32, gate_hot=99.0)),
    ("10 = 6 (dish all day) with the gate disabled", dict(psh=4.0, dish_sched="spec", g=0.32, gate_hot=99.0)),
]

if __name__ == "__main__":
    res, logs = {}, {}
    for nm, kw in SCEN:
        n, e, log = run(nm, **kw)
        res[n], logs[n] = e, log
        print(n, json.dumps({k: e[k] for k in ("harvest_per_day", "end_soc", "min_soc", "pi_h_per_day", "dish_h_per_day", "max_tbox", "heat_gate_off_h_per_day", "pi_cuts")}))
    (OUT / "results.json").write_text(json.dumps(dict(results=res), indent=1))
    (OUT / "logs.json").write_text(json.dumps(logs))
