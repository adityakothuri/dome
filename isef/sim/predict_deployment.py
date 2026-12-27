"""What should the Domes do in their first four weeks in Salonga and the Amazon?  SIMULATED, written down BEFORE they leave.

    python predict_deployment.py          writes ../field/PREDICTION_<date>.json and prints its fingerprint
Commit that file to git the same day. The date and the fingerprint prove the prediction came first. Never edit it afterwards: if the model
improves, write a new one and keep both."""
import datetime, hashlib, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dome_sim as D, year_sim as Y

DAYS = 28
SITES = {"Salonga, DR Congo": dict(open_sky=(4.2, 5.1, 5.7), source="Boende, just north of the park: 4.68 to 5.43 kWh per kW a day by season (profilesolar.com, NASA POWER data)"),
         "Amazon": dict(open_sky=(3.9, 4.7, 5.3), source="December to February: Puyo 4.40, Manaus 4.72, Iquitos 4.98 kWh per kW a day (same site). The exact place is not in the repo")}
BUILDS = {"final kit, 284 Wh": None, "TEDx kit, 230 Wh": (57.6, 57.6, 57.6, 57.6)}


def main():
    p, y = D.load_params(), json.loads((Y.HERE / "year_params.json").read_text(encoding="utf-8")); out = {}
    for site, s in SITES.items():
        for build, packs in BUILDS.items():
            r = Y.year(p, y, days=DAYS, n=600, open_sky=s["open_sky"], pack_wh=packs, seed=2027)
            q = lambda v, k=1: [round(float(x), k) for x in np.nanpercentile(v, (10, 50, 90))]
            out[f"{site} | {build}"] = dict(arrive_same_day_pct=q(r["same_day_pct"]), typical_wait_h=q(r["median_wait_h"], 2), days_dark=q(r["dark_days"]), energy_wh_per_day=q(r["wh_day"], 0),
                                            chance_never_dark_pct=round(100 * float(np.mean(r["dark_days"] < .25))), chance_something_breaks_pct=round(100 * float(np.mean(r["faults_seen"]))), recordings_arrived=q(r["arrived"], 0), recordings_made=round(r["made"]))
            print("SIMULATED |", site, "|", build, "|", out[f"{site} | {build}"])
    doc = dict(kind="SIMULATED prediction, written before deployment", written=datetime.datetime.now().astimezone().isoformat(timespec="minutes"), covers_days=DAYS, reads_as="each list is low, middle, high: 80 of 100 possible Domes fall between low and high",
               assumes="four packs, two 100 W panels hung in a gap getting 10 to 60 % of open sky, one recording every 10 minutes, the daily-budget rule, a recorder with its own battery", sites=SITES, predictions=out,
               wrong_if="the measured middle value falls outside low to high for same-day arrival, typical wait or days dark")
    f = Y.HERE.parent / "field"; f.mkdir(exist_ok=True); path = f / f"PREDICTION_{datetime.date.today()}.json"; path.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    h = hashlib.sha256(path.read_bytes()).hexdigest(); (f / (path.name + ".sha256")).write_text(h + "\n"); print("fingerprint", h)


if __name__ == "__main__":
    main()
