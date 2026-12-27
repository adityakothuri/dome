"""The hard questions. All output is SIMULATED and goes to out/.   python explore.py
 1 fair fight: is the energy-aware mode better than the BEST fixed schedule, not only the one we picked?
 2 which part of the energy-aware rule does the work?
 3 which unknown number moves the answer most? (measure that one first)
 4 what if the recorder needs the computer on?
 5 how little sun is enough to run forever?
 6 where does being energy-aware really pay? A storm: good days, dark days, good days"""
import csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dome_sim as D

OUT = D.HERE / "out"


def save(name, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def life(p, mode, pol, n=50, days=30, **k):
    r = D.simulate(p, mode, hours=24 * days, n=n, until_dead=True, policy=pol, **k)
    l, alive = r["sends_until_h"], np.where(np.isnan(r["life_h"]), 24 * days, r["life_h"])      # l: hours it keeps delivering
    want = np.array([np.sum(r["arr_t"] <= x) for x in l])
    return dict(delivers_for_h=np.median(l), low=np.percentile(l, 5), high=np.percentile(l, 95), alive_h=np.median(alive), delay_min=np.nanmedian(r["median_delay_min"]),
                wh_per_obs=np.median(r["wh_per_obs"]), delivered_pct=np.median(100 * r["delivered"] / np.maximum(want, 1)), starts_day=np.median(r["starts"] / np.maximum(l, 1) * 24)), r, l


def rnd(d):
    return {k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in d.items()}


def main():
    p = D.load_params(); ea = p["modes"]["energy-aware"]
    rows = []
    for T in (1, 2, 3, 4, 6, 8, 12):
        for w in (10, 15, 20, 30, 45):
            m, *_ = life(p, "scheduled", dict(every_h=T, window_min=w)); rows.append(rnd(dict(kind="SIMULATED", family="fixed clock, fixed window", every_h=T, window_min=w, **m)))
        m, *_ = life(p, "energy-aware", dict(ea, rule=[[0, T]], below_last_rule_h=T)); rows.append(rnd(dict(kind="SIMULATED", family="fixed clock, stops when the queue is empty", every_h=T, window_min="", **m)))
    m, *_ = life(p, "energy-aware", ea); rows.append(rnd(dict(kind="SIMULATED", family="energy-aware rule in params.json", every_h="2/4/12/24", window_min="", **m)))
    m, *_ = life(p, "energy-aware", p["modes"]["energy-budget"]); rows.append(rnd(dict(kind="SIMULATED", family="energy budget rule (candidate)", every_h="changes", window_min="", **m)))
    save("SIMULATED_fair_fight.csv", rows)
    for x in rows:
        if x["window_min"] in ("", 20) or x["every_h"] in (2,): print({k: x[k] for k in ("family", "every_h", "window_min", "delivers_for_h", "alive_h", "delay_min", "delivered_pct", "wh_per_obs", "starts_day")})
    # 2 parts of the rule
    parts = [("fixed 2 h clock, 20 min window", "scheduled", dict(every_h=2, window_min=20)),
             ("+ stop when the queue is empty", "energy-aware", dict(ea, rule=[[0, 2]], below_last_rule_h=2)),
             ("+ wake less often as the battery drops", "energy-aware", ea)]
    rows = [rnd(dict(kind="SIMULATED", rule=a, **life(p, b, c)[0])) for a, b, c in parts]; save("SIMULATED_rule_parts.csv", rows); print(*rows, sep="\n")
    # 3 what matters most
    _, r, l = life(p, "energy-aware", dict(ea, rule=[[0, 2]], below_last_rule_h=2), n=400, days=21)
    rank = lambda x: np.argsort(np.argsort(x))
    rows = []
    for k, x in r["draws"].items():
        if np.ptp(x) > 0 and k not in ("derate", "charger_eff", "open_sky_hours"):
            lo, hi = x <= np.percentile(x, 20), x >= np.percentile(x, 80)
            rows.append(dict(kind="SIMULATED", number=k, rank_correlation=float(np.corrcoef(rank(x), rank(l))[0, 1]), hours_when_low=float(np.median(l[lo])), hours_when_high=float(np.median(l[hi]))))
    rows = [rnd(x) for x in sorted(rows, key=lambda x: -abs(x["rank_correlation"]))]; save("SIMULATED_what_matters.csv", rows); print(*rows[:8], sep="\n")
    e = r["energy"]; tot = sum(e[k] for k in ("computer", "dish_search", "dish_on", "sleep", "sensors", "lost_heat"))
    print("share of energy, 2 h clock:", {k: round(float(np.median(100 * e[k] / tot)), 1) for k in ("computer", "dish_search", "dish_on", "sleep", "sensors", "lost_heat")})
    # 4 recorder
    rows = []
    for name, pol in (("recorder has its own battery, computer sleeps", ea), ("computer stays on to listen", dict(ea, computer_stays_on=True))):
        m, *_ = life(p, "energy-aware", pol); h = D.simulate(p, "energy-aware", hours=48, n=100, policy=pol)
        rows.append(rnd(dict(kind="SIMULATED", case=name, heard_if_recorder_dies_with_computer_pct=float(np.median(h["heard_awake_pct"])), **m)))
    save("SIMULATED_recorder.csv", rows); print(*rows, sep="\n")


def sun():
    """How little sun is enough? Counts recordings that arrive within a day. A Dome that goes dark and later sends an old pile does not get credit."""
    p = D.load_params(); ea = p["modes"]["energy-aware"]; rows = []
    three = dict(ea, rule=[[0, 3]], below_last_rule_h=3, dish_allowed_above_soc=0)
    for name, mode, pol in (("continuous", "continuous", None), ("scheduled", "scheduled", None), ("3 h clock, stops when empty", "energy-aware", three), ("energy-aware", "energy-aware", ea), ("energy budget", "energy-aware", p["modes"]["energy-budget"])):
        for f in (.02, .05, .1, .15, .2, .3, .5, 1.0):
            r = D.simulate(p, mode, hours=24 * 21, n=40, sun=f, policy=pol)
            wait = (r["recv"] - r["arr_t"][None, :]); ok = (r["arr_t"] > 24 * 7) & (r["arr_t"] <= 24 * 20)      # skip the first week: it runs on the full battery
            w = 100 * np.mean(np.nan_to_num(wait[:, ok], nan=1e9) <= 24, 1)
            rows.append(rnd(dict(kind="SIMULATED", mode=name, share_of_open_sky_sun=f, same_day_pct=np.median(w), same_day_low=np.percentile(w, 5), median_wait_min=60 * np.nanmedian(wait[:, ok]))))
    save("SIMULATED_sun.csv", rows); print(*rows, sep="\n")


STORM = [1.0] * 5 + [0.0] * 6 + [1.0] * 5                            # sun hours a day under trees: 5 fair days, 6 dark, 5 fair


def storm():
    p = D.load_params(); ea = p["modes"]["energy-aware"]; rows = []
    tests = [("always on", "continuous", None), ("fixed 2 h clock, 20 min window", "scheduled", None)]
    tests += [(f"fixed {T} h clock, stops when the queue is empty", "energy-aware", dict(ea, rule=[[0, T]], below_last_rule_h=T, dish_allowed_above_soc=0)) for T in (1, 2, 3, 4, 6, 8)]
    tests += [("energy-aware rule in params.json", "energy-aware", ea),
              ("energy budget rule (candidate)", "energy-aware", p["modes"]["energy-budget"])]
    for name, mode, pol in tests:
        r = D.simulate(p, mode, hours=24 * len(STORM), n=60, sun_days=STORM, policy=pol)
        wait = (r["recv"] - r["arr_t"][None, :]) * 60; good = r["arr_t"] <= 120; dark = (r["arr_t"] > 120) & (r["arr_t"] <= 264)
        on_time = 100 * np.mean(np.nan_to_num(wait, nan=1e9) <= 24 * 60, 1)
        rows.append(rnd(dict(kind="SIMULATED", rule=name, within_24h_pct=np.median(on_time), within_24h_low=np.percentile(on_time, 5), delivered_pct=np.median(100 * r["delivered"] / r["expected"]),
                             wait_fair_days_min=np.nanmedian(wait[:, good]), wait_dark_days_min=np.nanmedian(wait[:, dark]), domes_that_went_dark_pct=100 * np.mean(np.isfinite(r["life_h"])))))
    save("SIMULATED_storm.csv", rows); print(*rows, sep="\n")


if __name__ == "__main__":
    want = sys.argv[1:] or ["main", "sun", "storm"]                  # python explore.py storm   runs one part
    for part in want:
        {"main": main, "sun": sun, "storm": storm}[part]()
