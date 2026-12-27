"""Dome energy and delivery simulator. EVERYTHING THIS PRINTS OR SAVES IS SIMULATED, NOT MEASURED.

It steps through time one minute at a time and follows the battery, the computer, the dish, the link and every single
observation. It repeats each case for many "possible Domes" whose unknown numbers are drawn from the ranges in params.json,
so each answer comes with a spread.

    python dome_sim.py                 all modes, all three battery setups, no sun  -> out/
    python dome_sim.py --draws 50      quicker
Needs numpy only (plots.py also needs matplotlib)."""
import argparse, csv, json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
KITS = {"box": (2, 0), "box + 1 side pack": (2, 1), "box + 2 side packs": (2, 2)}
MODES = ("continuous", "scheduled", "energy-aware")


# ---------------------------------------------------------------- battery voltage
def _cell_curve():
    """Resting voltage of one LiFePO4 / graphite cell against charge left. Electrode fits as collected in PyBaMM's Prada2013
    set: graphite from Chen 2020, LiFePO4 from Afshar 2017."""
    f = 96485.33
    qn, qp = 3.4e-5 * .58 * 30555 * f / 3600, 8e-5 * .374 * 22806 * f / 3600
    q = np.linspace(0, .81 * qn * .99999, 40001)
    sn, sp = np.clip(.81 - q / qn, 1e-5, 1), np.clip(.0038 + q / qp, 1e-4, .99999)
    un = (1.9793 * np.exp(-39.3631 * sn) + .2482 - .0909 * np.tanh(29.8538 * (sn - .1234))
          - .04478 * np.tanh(14.9159 * (sn - .2769)) - .0205 * np.tanh(30.4444 * (sn - .6103)))
    up = 3.4077 - .020269 * sp + .5 * np.exp(-150 * sp) - .9 * np.exp(-30 * (1 - sp))
    u = up - un
    end = int(np.argmax(u < 2.5))
    soc = 1 - q[:end] / q[end]
    grid = np.linspace(0, 1, 2001)
    return grid, np.interp(grid, soc[::-1], u[:end][::-1])


_G, _U = _cell_curve()


def cell_v(soc, knee=1.0):
    """knee < 1 squeezes the falling end of the curve into a smaller share of the charge"""
    s = np.clip(soc, 0, 1)
    edge = .2 * knee
    x = np.where(s < edge, s / knee, .2 + (s - edge) * .8 / (1 - edge))
    return np.interp(x, _G, _U)


# ---------------------------------------------------------------- inputs
def load_params(path=HERE / "params.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def draw(p, n, rng):
    """n possible Domes. The same seed gives the same Domes in every mode, so modes are compared like for like."""
    out = {}
    for group in ("battery", "computer", "dish", "link", "other", "sun"):
        for k, d in p[group].items():
            v = d["v"]
            out[k] = rng.triangular(*v, n) if isinstance(v, list) else np.full(n, float(v))
    out["ai_speed"] = rng.uniform(0, 1, n)
    return out


def observations(p, hours, seed=1):
    """One fixed list of observations: when each arrives (h), its size (MB) and its AI time (low, likely, high s)"""
    o = p["observations"]
    gap = o["every_min"]["v"]
    t = np.arange(1, int(hours * 60 / gap) + 1) * gap / 60
    names = list(o["mix"])
    kind = np.random.default_rng(seed).choice(len(names), len(t), p=[o["mix"][k]["share"] for k in names])
    mb = np.array([o["mix"][k]["mb"] for k in names])[kind]
    ai = np.array([o["mix"][k]["ai_s"] for k in names])[kind]
    return dict(t=t, mb=mb, ai=ai)


# ---------------------------------------------------------------- one case, many possible Domes at once
def simulate(p, mode, kit=(2, 2), hours=48, n=200, seed=7503, sun=None, outage=None, until_dead=False, dt=1.0,
             bank_wh=None, always_on_w=0.0, keep=False, policy=None, sun_days=None):
    """sun: None or a shade factor 0..1 (share of open-sky sun that reaches the panels). outage: (start h, end h) with no link.
    sun_days: sun hours for each day, the same for every Dome (a planned weather story).
    bank_wh / always_on_w: used by the SPARROW check. Returns per-Dome results."""
    rng = np.random.default_rng(seed)
    d = draw(p, n, rng)
    pol = policy or p["modes"][mode]
    b = p["battery"]
    label = bank_wh or kit[0] * b["a_pack_wh"]["v"] + kit[1] * b["side_pack_wh"]["v"]
    cap = label * d["real_over_label"]
    ob = observations(p, hours)
    arr_t, cum_mb = ob["t"], np.cumsum(ob["mb"])
    lo, mid, hi = ob["ai"].T
    m = len(arr_t)
    # AI seconds for each observation on each Dome: one speed per Dome
    s = d["ai_speed"][:, None]
    ai = np.where(s < .5, lo + (mid - lo) * 2 * s, mid + (hi - mid) * (2 * s - 1))
    cum_ai = np.cumsum(ai, 1)
    cum_ai0 = np.concatenate([np.zeros((n, 1)), cum_ai], 1)
    K = int(round(hours * 60 / dt))
    soc = np.ones(n); alive = np.ones(n, bool); life = np.full(n, np.nan)
    pi = np.zeros(n, int); pi_left = np.zeros(n)                     # 0 off, 1 starting, 2 on
    di = np.zeros(n, int); di_left = np.zeros(n)                     # 0 off, 1 looking for satellites, 2 online
    worked = np.zeros(n); sent = np.zeros(n)                         # AI seconds done, MB sent
    nproc = np.zeros(n, int); nsent = np.zeros(n, int)
    sess = np.zeros(n, bool); s_start = np.zeros(n); next_wake = np.full(n, 0.0)
    if mode == "energy-aware":
        next_wake[:] = pol["sunny_every_h"] if "ration_days" in pol else pol["rule"][0][1]
    up = np.ones(n, bool)
    e = {k: np.zeros(n) for k in ("computer", "dish_search", "dish_on", "sleep", "sensors", "lost_heat", "harvest", "always_on")}
    starts = np.zeros(n); dish_h = np.zeros(n); pi_h = np.zeros(n)
    recv = np.full((n, m), np.nan)
    heard = np.zeros(n); narr_old = 0                                 # recordings that arrive while the computer is on
    trace = {k: [] for k in ("h", "soc", "v", "w", "pi", "dish", "queue")} if keep else None
    day_sun = None
    if sun is not None:
        days = int(math.ceil(hours / 24)) + 1
        day_sun = d["open_sky_hours"][:, None] * np.clip(rng.normal(1, p["sun"]["day_to_day"]["v"], (n, days)), .1, 1.6) * sun
    if sun_days is not None:
        sun = 1.0; day_sun = np.tile(np.asarray(list(sun_days) + [sun_days[-1]] * 2, float), (n, 1))
    # link: each Dome flips between clear and blocked
    pb = 1 - np.exp(-dt / d["blocked_spell_min"])
    pc = pb * d["blocked_fraction"] / (1 - d["blocked_fraction"])
    r_find = rng.uniform(.7, 1.4, (n, 64)); f_i = np.zeros(n, int)
    v = 4 * cell_v(soc, d["knee"])
    idx = np.arange(n); hist = []                                     # charge left at every step, for rules that look back a day
    for k in range(K):
        h = k * dt / 60
        narr = int(np.searchsorted(arr_t, h + 1e-9, "right"))
        # ---- what does the mode want?
        if mode == "continuous":
            want_pi = alive.copy(); want_di = alive.copy()
        elif mode == "scheduled":
            T, w = pol["every_h"], pol["window_min"] / 60
            on = h >= T - 1e-9 and (h + 1e-9) % T < w - 1e-9
            want_pi = alive & on; want_di = want_pi & (pi == 2)
        else:
            go = alive & ~sess & (h >= next_wake - 1e-9)
            sess |= go; s_start = np.where(go, h, s_start)
            pct = soc * 100
            dish_ok = pct > pol["dish_allowed_above_soc"]
            done = sess & (pi == 2) & (nproc >= narr) & ((nsent >= nproc) | ~dish_ok)
            late = sess & ((h - s_start) * 60 >= pol["max_session_min"])
            end = done | late
            wait = np.full(n, float(pol.get("below_last_rule_h", 24)))
            for lim, gap in reversed(pol.get("rule", [])):
                wait = np.where(pct > lim, gap, wait)
            if "ration_days" in pol:                                  # budget rule: spend freely only when the last day paid for itself
                back = hist[int(max(0, h - 24) * 60 / dt)] if hist else soc
                paid = (soc - back >= -pol["paid_margin"]) & (pct > pol["free_above_soc"]) & (h >= 24 if pol.get("wait_a_day") else True)
                each = np.where(starts > 0, (e["computer"] + e["dish_search"] + e["dish_on"]) / np.maximum(starts, 1), pol["first_guess_wh"])
                left = np.maximum(soc * label - 24 * pol["ration_days"] * (d["asleep_w"] + d["sensors_w"]), 1.0)
                wait = np.where(paid, pol["sunny_every_h"], np.clip(each * 24 * pol["ration_days"] / left, pol["sunny_every_h"], 24))
            next_wake = np.where(end, s_start + wait, next_wake)
            sess &= ~end
            want_pi = alive & (sess | bool(pol.get("computer_stays_on")))
            want_di = alive & sess & (pi == 2) & dish_ok
        # ---- computer
        begin = want_pi & (pi == 0)
        pi = np.where(begin, 1, pi); pi_left = np.where(begin, d["boot_min"], pi_left)
        pi = np.where(~want_pi, 0, pi)
        # ---- dish
        begin = want_di & (di == 0)
        find = d["find_min"] * r_find[idx, f_i % 64]
        di = np.where(begin, 1, di); di_left = np.where(begin, find, di_left)
        f_i = f_i + begin; starts += begin
        di = np.where(~want_di, 0, di)
        # ---- link
        flip = rng.random(n)
        up = np.where(up, flip > pc, flip < pb)
        link = up & (outage is None or not (outage[0] <= h < outage[1]))
        if narr > narr_old:
            heard += (narr - narr_old) * ((pi > 0) & alive); narr_old = narr
        # ---- work done this step
        ready = pi == 2
        room = cum_ai0[idx, narr] - worked
        did = np.where(ready, np.minimum(room, dt * 60), 0.0)
        worked += did
        busy = did / (dt * 60)
        nproc = np.minimum((cum_ai <= worked[:, None] + 1e-6).sum(1), narr) if did.any() else nproc
        rate = d["upload_mbps"] / 8 * 60 * dt                         # MB a step
        have = np.where(nproc > 0, cum_mb[np.maximum(nproc, 1) - 1], 0.0) - sent
        push = np.where((di == 2) & link & ready, np.minimum(have, rate), 0.0)
        sent += push
        send = push / rate
        new = np.searchsorted(cum_mb, sent + 1e-6, "right")
        new = np.minimum(new, nproc)
        for j in np.where(new > nsent)[0]:
            recv[j, nsent[j]:new[j]] = h + dt / 60
        nsent = new
        # ---- power
        w_pi = np.where(pi == 0, 0, np.where(pi == 1, d["busy_w"], d["idle_w"] + (d["busy_w"] - d["idle_w"]) * busy)) / d["supply_eff"]
        w_find = np.where(di == 1, d["find_w"], 0)
        w_on = np.where(di == 2, d["online_w"] + np.maximum(d["upload_w"] - d["online_w"], 0) * send, 0)
        w_sl = np.where(alive, d["asleep_w"], 0); w_se = np.where(alive, d["sensors_w"], 0); w_ao = np.where(alive, always_on_w, 0)
        w = w_pi + w_find + w_on + w_sl + w_se + w_ao
        amp = w / np.maximum(v, 8)
        heat = amp ** 2 * d["resistance_ohm"]
        if mode == "energy-aware" and "ration_days" in pol:
            hist.append(soc.copy())
        got = np.zeros(n)
        if sun is not None:
            clock = (h + 6) % 24                                      # trials start at 06:00
            if 6 <= clock < 18:
                pv = d["panel_w"] * d["derate"] * day_sun[:, int(h // 24)] * math.pi / 24 * math.sin(math.pi * (clock - 6) / 12)
                top = np.where(pi == 2, d["ceiling_awake_a"], d["ceiling_asleep_a"]) * 13.5
                got = np.minimum(pv * d["charger_eff"], top) * np.where(soc < .9, 1, np.clip((1 - soc) / .1, 0, 1))
        hr = dt / 60
        soc = np.clip(soc - (w + heat - got) * hr / cap, 0, 1)
        for key, val in (("computer", w_pi), ("dish_search", w_find), ("dish_on", w_on), ("sleep", w_sl), ("sensors", w_se),
                         ("lost_heat", heat), ("harvest", got), ("always_on", w_ao)):
            e[key] += val * hr
        dish_h += (di > 0) * hr; pi_h += (pi > 0) * hr
        v = 4 * cell_v(soc, d["knee"]) - amp * d["resistance_ohm"]
        if keep:
            for key, val in zip(trace, (h, soc, v, w, pi, di, narr - nsent)):
                trace[key].append(np.copy(val))
        # ---- timers (after the step, so a short start still costs its minute)
        pi_left -= dt; di_left -= dt
        pi = np.where((pi == 1) & (pi_left <= 1e-9), 2, pi)
        di = np.where((di == 1) & (di_left <= 1e-9), 2, di)
        # ---- empty
        dead = alive & ((v < d["stop_v"]) | (soc <= 0))
        life = np.where(dead & np.isnan(life), h + hr, life)
        alive &= ~dead
        if sun is not None:                                           # comes back after a good charge (SPEC 1.5: over 25 %)
            alive |= ~alive & (soc > .25)
        sess &= alive
        if until_dead and not alive.any() and sun is None:
            break
    delay = (recv - arr_t[None, :]) * 60
    used = sum(e[k] for k in ("computer", "dish_search", "dish_on", "sleep", "sensors", "always_on", "lost_heat"))
    got_n = np.isfinite(recv).sum(1)
    with np.errstate(all="ignore"):
        med = np.array([np.nanmedian(x) if np.isfinite(x).any() else np.nan for x in delay])
    rec = np.full(n, np.nan)
    if outage:
        old = arr_t <= outage[1]
        late = recv[:, old].max(1)                                    # nan if anything from before the cut never arrived
        rec = np.maximum(0, (late - outage[1]) * 60)
    last = np.where(got_n > 0, np.nanmax(np.where(np.isfinite(recv), recv, -1), 1), 0.0)   # hour of the last delivery: the honest "life"
    return dict(sends_until_h=last, mode=mode, kit=kit, label_wh=label, hours=hours, expected=m, delivered=got_n, energy_wh=used, wh_per_obs=used / np.maximum(got_n, 1),
                median_delay_min=med, life_h=life, recovered_min=rec, starts=starts, dish_h=dish_h, pi_h=pi_h, energy=e, soc_end=soc,
                heard_awake_pct=100 * heard / m, cap_wh=cap, arr_t=arr_t, recv=recv, draws=d, trace=trace)


def q(x, qs=(5, 50, 95)):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return [float(z) for z in np.percentile(x, qs)] if len(x) else [float("nan")] * len(qs)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--draws", type=int, default=200); a.add_argument("--seed", type=int, default=7503)
    a.add_argument("--out", default=str(HERE / "out")); a = a.parse_args()
    p = load_params(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows, runs = [], []
    for kit_name, kit in KITS.items():
        for mode in MODES:
            t = simulate(p, mode, kit, hours=48, n=a.draws, seed=a.seed)                          # the 48 h target in the guide
            x = simulate(p, mode, kit, hours=48, n=a.draws, seed=a.seed, outage=(6, 12))          # six hours with no link
            l = simulate(p, mode, kit, hours=24 * 40, n=min(a.draws, 100), seed=a.seed, until_dead=True)
            got = 100 * t["delivered"] / t["expected"]
            row = dict(kind="SIMULATED", setup=kit_name, battery_wh=round(t["label_wh"], 1), mode=mode)
            for name, val in (("delivers_for_h", l["sends_until_h"]), ("alive_h", l["life_h"]), ("wh_per_observation", t["wh_per_obs"]), ("median_delay_min", t["median_delay_min"]),
                              ("delivered_pct", got), ("energy_48h_wh", t["energy_wh"]), ("dish_starts_48h", t["starts"]), ("recovery_min", x["recovered_min"])):
                for tag, z in zip(("low", "mid", "high"), q(val)):
                    row[f"{name}_{tag}"] = round(z, 3)
            row["still_delivering_at_48h_pct"] = round(100 * float(np.mean(l["sends_until_h"] >= 48)), 1)
            row["recovered_everything_pct"] = round(100 * float(np.mean(np.isfinite(x["recovered_min"]))), 1)
            rows.append(row)
            for i in range(a.draws):
                runs.append(dict(kind="SIMULATED", setup=kit_name, mode=mode, dome=i, energy_wh=round(t["energy_wh"][i], 2), delivered=int(t["delivered"][i]),
                                 expected=t["expected"], wh_per_observation=round(t["wh_per_obs"][i], 4), median_delay_min=round(t["median_delay_min"][i], 1)))
            print(f"SIMULATED | {kit_name:18s} | {mode:12s} | delivers for {row['delivers_for_h_mid']:6.1f} h ({row['delivers_for_h_low']:.1f} to {row['delivers_for_h_high']:.1f}), alive {row['alive_h_mid']:.0f} h | "
                  f"{row['wh_per_observation_mid']:.2f} Wh/obs | delay {row['median_delay_min_mid']:.0f} min | delivered {row['delivered_pct_mid']:.0f} %")
    for name, data in (("SIMULATED_summary.csv", rows), ("SIMULATED_runs.csv", runs)):
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    (out / "params_used.json").write_text(json.dumps(p, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
