"""One Dome, one year in the forest. EVERYTHING IS SIMULATED.

The whole machine at once: four separate packs in two warm or cool places, the hot box, the charger's rules, the budget brain, the recorder,
the satellite link, things that break, and the people who walk in to fix them. Then it takes ONE idea out of the Dome at a time and runs the
same year again, so you can see what each idea is worth. Same weather, same bad luck, same 300 possible Domes every time.

    python year_sim.py            results to out/SIMULATED_year.csv
    python year_sim.py storm      battery level through a storm, out/SIMULATED_storm_traces.csv"""
import csv, json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dome_sim as D

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
DT = .5                                                                    # hours
FULL = dict(packs="four", brain="budget", swap=True, health=True, store=True)
WITHOUT = [("The whole Dome", {}), ("One big battery instead of four packs", dict(packs="one")), ("Always on, no energy brain", dict(brain="on")),
           ("A plain 2-hour timer, no energy brain", dict(brain="timer")), ("Broken parts go back to a lab", dict(swap=False)),
           ("No health reports, so nobody knows it failed", dict(health=False)), ("Unsent recordings are thrown away", dict(store=False)),
           ("None of these ideas", dict(packs="one", brain="on", swap=False, health=False, store=False))]


def year(p, y, days=365, n=300, seed=7503, sun_days=None, faults=True, trace=False, start=1.0, pack_wh=None, open_sky=None, **cfg):
    c = dict(FULL, **cfg)
    d = D.draw(p, n, np.random.default_rng(seed))                          # the same Domes in every variant
    if open_sky:
        d["open_sky_hours"] = np.random.default_rng(seed + 9).triangular(*open_sky, n)         # a site's own January sun
    r1, r2, r3 = (np.random.default_rng(seed + k) for k in (1, 2, 3))      # weather, faults and link each get their own dice
    t3 = lambda v: r1.triangular(*v, n) if isinstance(v, list) else np.full(n, float(v))
    pl, bx, fa, re = y["place"], y["box"], y["faults"], y["repair"]
    shade, hot, g = t3(pl["canopy_share"]["v"]), t3(pl["day_c"]["v"]), t3(bx["sheds_w_per_c"]["v"])
    # ---- weather: dull days come in runs
    if sun_days is None:
        z = np.zeros((n, days + 1)); m = pl["cloud_memory"]["v"]; e = r1.normal(size=(n, days + 1)); z[:, 0] = e[:, 0]
        for k in range(1, days + 1):
            z[:, k] = m * z[:, k - 1] + math.sqrt(1 - m * m) * e[:, k]
        sun = d["open_sky_hours"][:, None] * shade[:, None] * np.clip(1 + pl["cloud_spread"]["v"] * z, .05, 1.8)
    else:
        sun = np.tile(np.r_[sun_days, sun_days[-1]].astype(float), (n, 1))
    # ---- packs: 0, 1 inside the hot box; 2, 3 outside on the sides
    b = p["battery"]; a_wh, s_wh = b["a_pack_wh"]["v"], b["side_pack_wh"]["v"]
    cap0 = np.array([a_wh, a_wh, s_wh, s_wh]) if c["packs"] == "four" else np.array([2 * a_wh + 2 * s_wh, 0, 0, 0])
    if pack_wh:
        cap0 = np.array(pack_wh, float)                                    # another build: two inside, two on the sides
    inside = np.array([True, True, False, False])
    cap = np.outer(d["real_over_label"], cap0); have = cap * start; ok = np.ones((n, 4), bool) & (cap0 > 0)
    # ---- faults: how many hours until each thing next breaks
    rate = r2.triangular(*fa["per_year"]["v"], n)
    draw_h = lambda share: r2.exponential(1, n) / (rate * fa[share]["v"]) * 8760 if faults else np.full(n, 1e12)
    pack_h = np.column_stack([draw_h("battery_share") for _ in range(4)]); board_h, body_h = draw_h("electronics_share"), draw_h("mechanical_share")
    again = r2.exponential(1, (n, 6, 12)) / rate[:, None, None] * 8760; used = np.zeros((n, 6), int)
    share = np.array([fa["battery_share"]["v"]] * 4 + [fa["electronics_share"]["v"], fa["mechanical_share"]["v"]])
    walk = [r2.triangular(*re[k]["v"], (n, 24)) * 24 for k in ("walk_in_days", "get_ready_days", "lab_days")]; trip = np.zeros(n, int)
    board, body = np.ones(n, bool), np.ones(n, bool); visit = np.full(n, np.inf); away = np.zeros(n); visits = np.zeros(n)
    # ---- energy for one wake and send
    eff = d["supply_eff"]; mix = p["observations"]["mix"]; mb = sum(v["share"] * v["mb"] for v in mix.values())
    ai = sum(v["share"] * (v["ai_s"][0] + (v["ai_s"][2] - v["ai_s"][0]) * d["ai_speed"]) for v in mix.values())
    per_rec = ai / 3600 * d["busy_w"] / eff + mb * 8 / d["upload_mbps"] / 3600 * (d["upload_w"] + d["idle_w"] / eff)
    wake = d["boot_min"] / 60 * d["busy_w"] / eff
    find = r3.uniform(.7, 1.4, (n, 64)); fi = np.zeros(n, int); give_up = .25
    rest = d["asleep_w"] + d["sensors_w"]
    blocked = np.zeros(n, bool); spell = 3.0                               # a blockage lasts about 3 h
    # ---- the recordings
    per = 60 / p["observations"]["every_min"]["v"] * DT; K = int(days * 24 / DT)
    made_h = (np.arange(K) + .5) * DT; sent_to = np.zeros(n, int); got = np.full((n, K), np.nan, np.float32); lost = np.zeros((n, K), bool)
    box = np.full(n, 27.0); next_s = np.full(n, 1.5); alive = np.ones(n, bool); hist = np.zeros((K, n), np.float32); each = np.full(n, 6.5)
    dark = np.zeros(n); hotstop = np.zeros(n); ein = np.zeros(n); eout = np.zeros(n); lostpack = np.zeros(n); brought = np.zeros(n); tr = []
    pol = p["modes"]["energy-budget"]; idx = np.arange(n)
    for k in range(K):
        h = k * DT; day, clock = int(h // 24), (h + 6) % 24
        # ---- things break
        for j in range(4):
            bad = ok[:, j] & (h >= pack_h[:, j]); lostpack += np.where(bad, have[:, j], 0); have[bad, j] = 0; ok[bad, j] = False
        board &= ~(h >= board_h); body &= ~(h >= body_h)
        bank = have.sum(1); full = np.maximum((cap * ok).sum(1), 1e-9); soc = bank / full
        # empty: hardware stop. Comes back once it has charged to a quarter
        alive = np.where(alive, bank > .012 * full, soc > .25) & board & body & ok.any(1)
        hist[k] = soc
        # ---- people: called when it goes silent, or a planned visit
        silent = ~(board & body & ok.any(1)); weak = (cap * ok).sum(1) < .45 * cap.sum(1)
        need = (silent | weak) if c["health"] else np.zeros(n, bool)
        call = need & np.isinf(visit)
        visit = np.where(call, h + 24 * re["notice_days"]["v"] + walk[1][idx, trip % 24] + walk[0][idx, trip % 24], visit)
        if k and h % (24 * re["planned_visit_days"]["v"]) < DT:
            visit = np.where(np.isinf(visit), h, visit)
        there = h >= visit
        if there.any():
            broke = ~ok & (cap0 > 0); anyb = broke.any(1) | ~board | ~body
            hard = there & anyb & (not c["swap"])                          # has to leave the forest and come back
            fix = there & ~hard | (away > 0) & (h >= away)
            away = np.where(hard & (away == 0), h + walk[2][idx, trip % 24], away)
            for j in range(4):
                f = fix & broke[:, j]; have[f, j] = .5 * cap[f, j]; ok[f, j] = True; brought[f] += .5 * cap[f, j]          # a spare pack arrives half full
                pack_h[f, j] = h + again[f, j, used[f, j] % 12] / share[j]; used[f, j] += 1
            f = fix & ~board; board |= f; board_h[f] = h + again[f, 4, used[f, 4] % 12] / share[4]; used[f, 4] += 1
            f = fix & ~body; body |= f; body_h[f] = h + again[f, 5, used[f, 5] % 12] / share[5]; used[f, 5] += 1
            visits += fix & anyb; trip += there; away = np.where(fix, 0, away); visit = np.where(fix, np.inf, visit)
        bank = have.sum(1); full = np.maximum((cap * ok).sum(1), 1e-9); soc = bank / full      # again, because a repair changes it
        gone = away > 0; run = alive & ~gone
        # ---- the link
        u = r3.random(n); pc = d["blocked_fraction"] / (1 - d["blocked_fraction"]) * DT / spell
        blocked = np.where(blocked, u > DT / spell, u < pc)
        # ---- decide
        waiting = (k - sent_to) * per
        light = 6 <= clock < 18
        if c["brain"] == "budget":
            back = hist[max(0, k - 48)]
            paid = (soc - back >= -pol["paid_margin"]) & (soc * 100 > pol["free_above_soc"]) & (h >= 24)
            left = np.maximum(bank - 24 * pol["ration_days"] * rest, 1)
            wait = np.where(paid, pol["sunny_every_h"], np.clip(each * 24 * pol["ration_days"] / left, pol["sunny_every_h"], 24))
            go = run & (h >= next_s - 1e-9) & (soc > .05); next_s = np.where(go, h + wait, next_s)
            side_low = (have[:, 2:] < .95 * cap[:, 2:]) & ok[:, 2:]
            awake = run & light & side_low.any(1) & (sun[:, day] > .3) & (9 <= clock < 16) & (soc > .15)      # stays up to fill the side packs
        elif c["brain"] == "timer":
            go = run & (h % 2 < DT); awake = go.copy()
        else:
            go = run.copy(); awake = run.copy()
        search = np.where(blocked, give_up, d["find_min"] * find[idx, fi % 64] / 60); fi += go
        work = waiting * per_rec
        if c["brain"] == "on":
            use = (d["idle_w"] / eff + d["online_w"]) * DT + per * per_rec
        elif c["brain"] == "timer":
            use = wake + search * d["find_w"] + d["idle_w"] / eff * (1 / 3) + np.maximum(1 / 3 - search, 0) * d["online_w"] + np.where(blocked, 0, work)
        else:
            use = wake + search * (d["find_w"] + d["idle_w"] / eff) + np.where(blocked, 0, work)
            each = np.where(go, .8 * each + .2 * use, each)
        out = np.where(run, rest * DT, 0) + np.where(go, use, 0) + np.where(awake & ~go, d["idle_w"] / eff * DT, 0)
        out = np.minimum(out, bank)
        # ---- take it from the packs in step with what they hold
        have -= out[:, None] * have / np.maximum(bank, 1e-9)[:, None]
        # ---- sun
        got_wh = np.zeros(n); heat_in = np.where(run, (out / DT) * .15, 0) + np.where(awake, d["idle_w"] / eff, 0)
        if c["brain"] == "on":
            heat_in = np.where(run, d["idle_w"] / eff + .6, 0)
        if light:
            pv = p["sun"]["panel_w"]["v"] * d["derate"] * sun[:, day] * math.pi / 24 * math.sin(math.pi * (clock - 6 + DT / 2) / 12) * d["charger_eff"]
            cool = box < bx["charge_stop_c"]["v"]
            hotstop += (~cool & run) * DT
            can = ok & np.where(inside, cool[:, None], (awake | go)[:, None])                                   # side packs charge only while the computer is up
            room = np.where(can, np.minimum((cap - have) / DT, np.where(inside, 3.0 if c["packs"] == "four" else 7.34, 2.85) * 13.5), 0)
            top = np.where(awake | go, 7.34, 2.21 if c["packs"] == "four" else 7.34) * 13.5
            give = np.minimum(np.minimum(pv, top), room.sum(1)) * ~gone
            have += give[:, None] * room / np.maximum(room.sum(1), 1e-9)[:, None] * DT; got_wh = give * DT
            heat_in += give * .05
        air = pl["night_c"]["v"] + (hot - pl["night_c"]["v"]) * (max(0, math.sin(math.pi * (clock - 5) / 18)) if 5 <= clock <= 23 else 0)
        aim = air + heat_in / g; box = aim + (box - aim) * np.exp(-DT * 3600 * g / bx["stores_j_per_c"]["v"])
        ein += got_wh; eout += out
        # ---- deliver
        won = go & ~blocked & (out > .3 * use)
        for j in np.where(won & (sent_to <= k))[0]:
            got[j, sent_to[j]:k + 1] = h + DT; sent_to[j] = k + 1
        if not c["store"]:
            miss = go & ~won; lost_from = np.where(miss | ~run)[0]
            for j in lost_from:
                sent_to[j] = k + 1                                         # what could not go out is dropped
        dark += ~run * DT
        if trace:
            tr.append((h, soc.copy(), box.copy(), run.copy()))
    delay = got - made_h[None, :]; count = made_h < days * 24 - 24
    same = 100 * np.mean(np.nan_to_num(delay[:, count], nan=1e9) <= 24, 1)
    med = np.array([np.nanmedian(x) if np.isfinite(x).any() else np.nan for x in delay])
    bal = np.abs(cap.sum(1) * start + ein + brought - eout - have.sum(1) - lostpack)
    return dict(same_day_pct=same, dark_days=dark / 24, visits=visits, median_wait_h=med, hot_stop_h=hotstop, balance_wh=bal, wh_day=eout / days, faults_seen=(used > 0).any(1) | ~board | ~body | (~ok & (cap0 > 0)).any(1), made=K * per, arrived=np.isfinite(got).sum(1) * per, trace=tr, got=got, made_h=made_h, cap=cap)


STORM = [1.2] * 4 + [0.0] * 7 + [1.2] * 5


def main():
    p, y = D.load_params(), json.loads((HERE / "year_params.json").read_text(encoding="utf-8")); OUT.mkdir(exist_ok=True)
    if "stripes" in sys.argv:
        return stripes(p, y)
    if "storm" in sys.argv:
        rows = []
        for name, brain in (("always on", "on"), ("2-hour timer", "timer"), ("energy brain", "budget")):
            r = year(p, y, days=len(STORM), n=200, sun_days=STORM, faults=False, brain=brain)
            t = year(p, y, days=len(STORM), n=200, sun_days=STORM, faults=False, brain=brain, trace=True)["trace"]
            for h, s, bx, run in t:
                rows.append(dict(kind="SIMULATED", rule=name, day=round(h / 24, 4), battery_low=round(100 * np.percentile(s, 10), 2), battery_mid=round(100 * np.median(s), 2),
                                 battery_high=round(100 * np.percentile(s, 90), 2), domes_on_pct=round(100 * float(np.mean(run)), 1)))
            print(f"SIMULATED storm | {name:12s} | dark {np.median(r['dark_days']):.1f} days | same day {np.median(r['same_day_pct']):.0f} % | went dark {100 * np.mean(r['dark_days'] > .5):.0f} %")
        name = "SIMULATED_storm_traces.csv"
    else:
        rows = []
        for label, off in WITHOUT:
            r = year(p, y, **off); s = r["same_day_pct"]
            F = lambda v, k=1: round(float(v), k)
            rows.append(dict(kind="SIMULATED", dome=label, same_day_low=F(np.percentile(s, 10), 1), same_day_mid=F(np.median(s), 1), same_day_high=F(np.percentile(s, 90), 1), same_day_mean=F(s.mean(), 1),
                             dark_days_mean=F(r["dark_days"].mean(), 1), dark_days_mid=F(np.median(r["dark_days"]), 1), dark_days_bad_year=F(np.percentile(r["dark_days"], 90), 1),
                             repair_trips_mean=F(r["visits"].mean(), 2), median_wait_h=F(np.nanmedian(r["median_wait_h"]), 2), too_hot_to_charge_h_day=F(r["hot_stop_h"].mean() / 365, 2), wh_day=F(np.median(r["wh_day"]), 1)))
            print("SIMULATED |", {k: v for k, v in rows[-1].items() if k != "kind"}, "| balance", f"{r['balance_wh'].max():.1e}")
        name = "SIMULATED_year.csv"
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def stripes(p, y):
    """Day by day, for the stripe picture: the one simulated Dome of 300 that sits closest to its own version's average. Each digit is one day, 0 awake all day to 9 dark all day."""
    f = HERE / "out" / "SIMULATED_year_stripes.csv"
    with f.open("w", newline="") as h:
        w = csv.writer(h); w.writerow(["kind", "dome", "example_dark_days", "average_dark_days", "example_same_day", "average_same_day", "stripes"])
        for name, off in WITHOUT:
            r = year(p, y, trace=True, **off); day = 1 - np.array([t[3] for t in r["trace"]]).reshape(365, 48, -1).mean(1); dark, sd = day.sum(0), r["same_day_pct"]
            j = int(np.argmin(abs(dark - dark.mean()) / max(dark.std(), 1) + abs(sd - sd.mean()) / max(sd.std(), 1)))
            w.writerow(["SIMULATED", name, f"{dark[j]:.1f}", f"{dark.mean():.1f}", f"{sd[j]:.1f}", f"{sd.mean():.1f}", "".join(str(min(9, round(9 * v))) for v in day[:, j])])
    print("wrote", f.name)


if __name__ == "__main__":
    main()
