"""Checks that the simulator is honest with itself. Run after every change:  python self_test.py
A pass means the arithmetic is right. It does not mean the inputs are right: only bench tests do that."""
import csv
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dome_sim as D
import sparrow_life as S

p = D.load_params(); bad = []


def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"   [{info}]" if info else ""))
    if not ok:
        bad.append(name)


R = {m: D.simulate(p, m, hours=48, n=60) for m in D.MODES}
R["budget rule"] = D.simulate(p, "energy-aware", hours=96, n=60, policy=p["modes"]["energy-budget"])
R["budget rule in a storm"] = D.simulate(p, "energy-aware", hours=24 * 16, n=30, policy=p["modes"]["energy-budget"], sun_days=[1.0] * 5 + [0.0] * 6 + [1.0] * 5)
for m, r in R.items():
    gap = np.max(np.abs(r["energy_wh"] - r["energy"]["harvest"] - r["cap_wh"] * (1 - r["soc_end"])))
    check(f"{m}: energy in, out and left in the battery add up", gap < (1e-6 if r["energy"]["harvest"].max() == 0 else .5), f"worst gap {gap:.1e} Wh")
    order = np.nanmin(r["recv"] - r["arr_t"][None, :])
    check(f"{m}: nothing arrives before it was recorded", order >= -1e-9)
    check(f"{m}: never delivers more than it recorded", (r["delivered"] <= r["expected"]).all())
a, b = D.simulate(p, "energy-aware", n=20), D.simulate(p, "energy-aware", n=20)
check("same seed, same answer", np.array_equal(a["energy_wh"], b["energy_wh"]))
x = D.simulate(p, "energy-aware", n=60, outage=(6, 12))
check("nothing gets through while the link is cut", not ((x["recv"] > 6 + 1 / 60 + 1e-9) & (x["recv"] < 12)).any())
r = D.simulate(p, "continuous", hours=48, n=60, until_dead=True); d = r["draws"]
hand = r["cap_wh"] / (d["online_w"] + d["idle_w"] / d["supply_eff"] + d["sensors_w"] + d["asleep_w"])
err = np.median(np.abs(r["life_h"] / hand - 1))
check("always-on life matches battery / load by hand", err < .06, f"typical difference {100 * err:.1f} %")
for m in ("scheduled", "energy-aware"):
    one, half = D.simulate(p, m, n=120), D.simulate(p, m, n=120, dt=.5)
    e = abs(np.median(one["energy_wh"]) / np.median(half["energy_wh"]) - 1)
    check(f"{m}: half-size time steps give the same energy", e < .05, f"{100 * e:.1f} %")
pol = dict(every_h=2, rule=[[0, 2]], below_last_rule_h=2, dish_allowed_above_soc=0, max_session_min=30)
f = D.simulate(p, "energy-aware", hours=24 * 14, n=60, until_dead=True, policy=pol)
law = f["cap_wh"] / (f["energy_wh"] / f["life_h"]); check("a Dome stops only when its battery is nearly used up", np.nanmedian(np.abs(law / f["life_h"] - 1)) < .03)
ea = D.simulate(p, "energy-aware", hours=24 * 20, n=60, until_dead=True); lastv = np.nanmax(ea["recv"], 1)
check("life means still delivering, not only switched on", np.allclose(ea["sends_until_h"], lastv) and np.median(ea["life_h"] - ea["sends_until_h"]) > 10,
      f"stays on {np.median(ea['life_h']):.0f} h but delivers for {np.median(ea['sends_until_h']):.0f} h: always quote the second")
none = D.simulate(p, "energy-aware", n=40, sun=0.0)
check("zero sun gives zero harvest", none["energy"]["harvest"].max() == 0)
s = S.main(); m, v = S.tail(); _, abc, _ = S.fit_tail(m[:80], v[:80], 20)
miss = abs(abc[0] - abc[1] * np.exp(m[-1] / abc[2]) - v[-1])
check("SPARROW: the first 80 min predict the last 38 min", miss < .35, f"off by {miss:.2f} V at the end")
lo, _, hi = s["check_against_paper"]["wh_per_day_dish_1h"]; check("SPARROW: load model covers Microsoft's 300 Wh/day", lo <= 300 <= hi, f"{lo:.0f} to {hi:.0f}")
sp = D.simulate(p, "continuous", hours=200, n=60, bank_wh=2560, always_on_w=5.0, until_dead=True)
check("simulator on SPARROW's battery agrees with the separate SPARROW sum", s["100Ah"]["life_h"][0] * .85 < np.median(sp["life_h"]) < s["100Ah"]["life_h"][2] * 1.15,
      f"simulator {np.median(sp['life_h']):.0f} h, separate sum {s['100Ah']['life_h'][1]:.0f} h")
import json, year_sim as Y
y = json.loads((D.HERE / "year_params.json").read_text(encoding="utf-8"))
w = Y.year(p, y, days=120, n=60); check("whole-Dome year: energy in, out, lost and carried in add up", w["balance_wh"].max() < 1e-6, f"worst gap {w['balance_wh'].max():.1e} Wh")
check("whole-Dome year: nothing arrives before it was recorded", np.nanmin(w["got"] - w["made_h"][None, :]) >= 0)
q2 = Y.year(p, y, days=30, n=40, faults=False, sun_days=[4.0] * 30); check("whole-Dome year: good sun and no faults means no dark days", q2["dark_days"].max() < .1)
q3 = Y.year(p, y, days=60, n=40, faults=False, sun_days=[0.0] * 60); check("whole-Dome year: sixty days with no sun kills every Dome", q3["dark_days"].min() > 20)
rows = list(csv.reader(open(D.HERE.parent / "charts" / "data" / "modes.csv", encoding="utf-8"))) if (D.HERE.parent / "charts" / "data" / "modes.csv").exists() else []
check("no simulated row has leaked into the measured data", not any("SIMULATED" in " ".join(r) for r in rows))
print("\nALL PASS" if not bad else f"\n{len(bad)} FAILED: {bad}"); raise SystemExit(bool(bad))
