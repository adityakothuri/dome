"""How long does a SPARROW run with no sun and Starlink always on? Two separate routes, then a check of the simulator.

Route 1, energy: battery size divided by the load. Loads from Microsoft's own paper (Lavista 2026, arXiv 2606.00108) and dish tests.
Route 2, shape: how fast the voltage falls at the very end, read off Adi's dashboard screenshot (data/sparrow_discharge_tail.csv).
    python sparrow_life.py"""
import csv, json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dome_sim as D

HERE = Path(__file__).resolve().parent


def tail():
    r = list(csv.DictReader(open(HERE / "data" / "sparrow_discharge_tail.csv", encoding="utf-8")))
    return np.array([float(x["minute"]) for x in r]), np.array([float(x["battery_v"]) for x in r])


def loads(n, rng, jetson=False):
    t = lambda a, b, c: rng.triangular(a, b, c, n)
    dish = t(16, 24, 40)                                             # W, always on
    rest = t(3, 5, 8) / t(.85, .9, .95) + 2 * t(.8, 1, 1.2) + t(.5, 1, 1.5) + t(1, 2, 3)      # Pi 5, Wi-Fi, sensors, charger and extras
    if jetson:
        rest = rest + t(5, 7.5, 10) / .9
    return dish, rest


def fit_tail(m, v, cut):
    """v = a - b exp(t / c). Grid over c, straight-line fit for a and b. Returns the minute at which v reaches cut."""
    best = None
    for c in np.arange(40, 160, .5):
        x = np.exp(m / c); A = np.column_stack([np.ones_like(m), -x]); w, *_ = np.linalg.lstsq(A, v, rcond=None)
        err = float(np.sum((A @ w - v) ** 2))
        if best is None or err < best[0]:
            best = (err, w[0], w[1], c)
    _, a, b, c = best
    return c * np.log((a - cut) / b), (a, b, c), (best[0] / len(m)) ** .5


def main():
    rng = np.random.default_rng(7503); n = 200000
    m, v = tail(); res = {"kind": "MODELED"}
    for ah in (100, 50):
        for jet in (False, True):
            dish, rest = loads(n, rng, jet)
            h = ah * 25.6 * rng.uniform(.93, 1.03, n) / (dish + rest)
            res[f"{ah}Ah{' + Jetson' if jet else ''}"] = dict(load_w=D.q(dish + rest), life_h=D.q(h))
    dish, rest = loads(n, rng)
    res["check_against_paper"] = dict(wh_per_day_dish_1h=D.q(24 * rest + dish), paper_says="about 300 Wh/day (section 4.6), 200 to 300 (Table 1)")
    for ah in (100, 50):                                             # how Microsoft means it to run: dish on one hour a day, computer always on
        res[f"normal_schedule_{ah}Ah_days"] = D.q(ah * 25.6 * rng.uniform(.93, 1.03, n) / (24 * rest + dish))
    end, abc, rms = fit_tail(m, v, 20.0)
    clock = lambda x: f"{int((645 + x) // 60) % 24}:{int(round((645 + x) % 60)) % 60:02d}"
    res["shutdown_prediction"] = dict(reaches_20V_at=clock(end), minutes_after_last_point=round(end - m[-1]), fit_error_v=round(rms, 3))
    # knee: how much charge does the measured fall use up, for each battery size?
    for ah in (100, 50):
        rate = 37.1 / (ah * 25.6)                                    # share of the battery an hour at the likely load
        best = None
        for k in np.arange(.15, 1.21, .01):
            for s0 in np.arange(.01, .14, .001):
                e = float(np.mean((8 * D.cell_v(s0 - rate * m / 60, k) - v) ** 2))
                if best is None or e < best[0]:
                    best = (e, k, s0)
        res[f"knee_{ah}Ah"] = dict(knee=round(float(best[1]), 2), left_at_start_pct=round(100 * float(best[2]), 1), fit_error_v=round(best[0] ** .5, 3))
    # shape route: slowest and fastest reading of the curve
    u = 8 * D.cell_v(np.linspace(0, 1, 100001)); g = np.linspace(0, 1, 100001)
    used = np.interp(v[0], u, g) - np.interp(v[-1], u, g)
    res["shape_route"] = dict(charge_used_in_window_pct=round(100 * float(used), 1), shortest_life_h=round(m[-1] / 60 / float(used), 1),
                              note="published small-cell curve; real big cells fall later and faster, so this is the shortest life the shape allows")
    # warning time: how long from a given voltage to 20 V, at this load
    res["warning_time_h"] = {f"{x} V": round((end - float(np.interp(-x, -v, m))) / 60, 2) for x in (24.5, 24.0, 23.0)}
    print(json.dumps(res)); (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "MODELED_sparrow.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    main()
