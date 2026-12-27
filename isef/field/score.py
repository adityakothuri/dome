"""Did the prediction come true?   python score.py          needs only Python

Reads what the Domes sent back and compares it with the prediction saved before they left (the newest PREDICTION file; never write one after they switch on). Put one folder per place next to this file:
    salonga/recordings.csv   made_utc, arrived_utc        one row per recording; leave arrived_utc empty if it never came
    salonga/health.csv       utc, ...                     one row an hour, written ON the Dome and sent later (see LOG_TEMPLATE_health.csv)
    salonga/broken.txt       one line per thing that broke; an empty file means nothing did
Same for amazon/. Times look like 2027-01-05T14:00. kit.txt says which build went: "final kit, 284 Wh" or "TEDx kit, 230 Wh". Writes results.json, which fills the empty boxes in ../visuals/6_deployment.png."""
import csv, json, statistics, sys
from datetime import datetime, timedelta
from pathlib import Path
H = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
T = lambda s: datetime.fromisoformat(s.strip().replace("Z", "")); NAMES = {"salonga": "Salonga, DR Congo", "amazon": "Amazon"}


def score(d, days=28):
    rec = [(T(r["made_utc"]), T(r["arrived_utc"]) if r["arrived_utc"].strip() else None) for r in csv.DictReader(open(d / "recordings.csv", encoding="utf-8"))]
    beat = sorted(T(r["utc"]) for r in csv.DictReader(open(d / "health.csv", encoding="utf-8"))); start = min([beat[0]] + [m for m, _ in rec]); end = min(max(beat[-1], max(m for m, _ in rec)), start + timedelta(days=days))
    rec = [(m, a) for m, a in rec if m <= end - timedelta(days=1)]                                      # the last day has not had its 24 hours yet
    wait = [(a - m).total_seconds() / 3600 for m, a in rec if a]; beat = [b for b in beat if b <= end] + [end]
    dark = sum(max((b - a).total_seconds() / 3600 - 1, 0) for a, b in zip(beat, beat[1:]) if (b - a) > timedelta(hours=2)) / 24     # a hole of over 2 hours in the hourly log
    broke = (d / "broken.txt").read_text(encoding="utf-8").strip().splitlines() if (d / "broken.txt").exists() else None
    return dict(days_covered=round((end - start).total_seconds() / 86400, 1), recordings=len(rec), same_day_pct=round(100 * sum(w <= 24 for w in wait) / len(rec), 1), wait_h=round(statistics.median(wait), 2) if wait else None, days_dark=round(dark, 2), broken=broke)


if __name__ == "__main__":
    pred = json.loads(sorted(Path(__file__).resolve().parent.glob("PREDICTION_*.json"))[-1].read_text(encoding="utf-8"))["predictions"]; out = {}; kit = (Path(__file__).resolve().parent / "kit.txt").read_text(encoding="utf-8").strip()
    for k, name in NAMES.items():
        if not (H / k / "recordings.csv").exists():
            print(k, "| no data yet"); continue
        r = score(H / k); p = pred[f"{name} | {kit}"]; lo, _, hi = p["typical_wait_h"]; w = r["wait_h"]
        hm = "none" if w is None else f"{round(w * 60)} min" if w < 1 else f"{int(w)} h {round(w % 1 * 60):02d}"
        out[k] = dict(same_day=f"{r['same_day_pct']:.0f}%", wait=hm, never_dark="yes" if r["days_dark"] == 0 else f"no, {r['days_dark']:.1f} days", breaks="" if r["broken"] is None else "yes" if r["broken"] else "no", raw=r)
        print(k, "|", r); print("   same day:", "as predicted" if r["same_day_pct"] >= p["arrive_same_day_pct"][0] else "WORSE than predicted", "| wait:", "no data" if w is None else "as predicted" if lo <= w <= hi else "OUTSIDE the prediction", "| dark:", "as predicted" if r["days_dark"] <= p["days_dark"][2] + .25 else "WORSE than predicted")
        if r["days_covered"] < 27.5:
            print(f"   only {r['days_covered']} of 28 days so far. Say so on the board.")
    if out:
        (H / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
