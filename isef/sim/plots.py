"""Draws the simulation charts from out/ into out/.  python plots.py   Every chart says SIMULATED or MODELED on it."""
import csv, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sparrow_life as S

OUT = Path(__file__).resolve().parent / "out"
INK, PURPLE, DARK, GREY = "#17131c", "#7a2cff", "#3b3645", "#8d8896"
STYLE = {"continuous": (GREY, "s"), "scheduled": (DARK, "^"), "energy-aware": (PURPLE, "o")}


def rows(name):
    return list(csv.DictReader(open(OUT / name, encoding="utf-8")))


def stamp(fig, text):
    """The label that says what kind of number this is. It sits on top so nobody can miss it."""
    if len(fig.axes) > 1:
        fig.text(.995, .005, text, ha="right", va="bottom", color="#6B6B6B", fontsize=plt.rcParams["ytick.labelsize"])
    else:
        fig.axes[0].set_title(text, loc="left")


def sparrow():
    r = json.loads((OUT / "MODELED_sparrow.json").read_text()); m, v = S.tail(); end, (a, b, c), _ = S.fit_tail(m, v, 20)
    fig, (x, y) = plt.subplots(1, 2, figsize=(9.2, 4), gridspec_kw=dict(width_ratios=[1.25, 1]), layout="constrained")
    t = np.linspace(m[-1], end, 60)
    x.plot(m / 60, v, color=INK, lw=2.4, solid_capstyle="round"); x.plot(t / 60, a - b * np.exp(t / c), color=PURPLE, lw=2.2, ls=(0, (3, 2)))
    x.axhline(20, color=GREY, lw=1); x.text(.02, 20.08, "battery shuts itself off, 20 V", color="#6B6B6B", va="bottom")
    x.text(.62, 24.5, "measured", color=INK); x.text(1.62, 21.1, "model", color=PURPLE, ha="right")
    x.plot([end / 60], [20], "o", color=PURPLE, ms=8, clip_on=False, zorder=5)
    x.set(xlabel="Hours since 10:45 on the dashboard", ylabel="Battery voltage (V)", ylim=(19.6, 25.1), xlim=(-.05, 2.85), title=f"The last {end / 60:.1f} hours of the battery")
    for i, (k, lab) in enumerate((("100Ah", "100 Ah battery"), ("50Ah", "50 Ah battery"))):
        lo, mid, hi = r[k]["life_h"]; col = PURPLE if i == 0 else GREY
        y.plot([lo, hi], [i, i], color=col, lw=7, alpha=.35, solid_capstyle="round"); y.plot([mid], [i], "o", color=col, ms=11)
        y.text(mid, i - .2, f"{mid:.0f} h", ha="center", va="bottom", color=INK, fontsize=plt.rcParams["axes.titlesize"])
    y.set(yticks=[0, 1], yticklabels=["100 Ah\nbattery", "50 Ah\nbattery"], ylim=(1.45, -.55), xlim=(0, 96), xticks=[0, 24, 48, 72, 96], xlabel="Hours, no sun, Starlink always on", title="Whole life, full to empty")
    y.grid(axis="x", color="#e6e3ea", lw=.8); y.set_axisbelow(True)
    return fig


def life():
    d = [r for r in rows("SIMULATED_summary.csv")]; kits = list(dict.fromkeys(r["setup"] for r in d))
    s = json.loads((OUT / "MODELED_sparrow.json").read_text())["100Ah"]["life_h"]
    fig, x = plt.subplots(figsize=(7, 4.4), layout="constrained")
    for i, k in enumerate(kits):
        for j, m in enumerate(("continuous", "scheduled", "energy-aware")):
            r = next(q for q in d if q["setup"] == k and q["mode"] == m); lo, mid, hi = (float(r[f"delivers_for_h_{t}"]) for t in ("low", "mid", "high")); col, mk = STYLE[m]
            yy = i + (j - 1) * .24
            x.plot([lo, hi], [yy, yy], color=col, lw=5, alpha=.35, solid_capstyle="round"); x.plot([mid], [yy], mk, color=col, ms=9)
            x.text(hi * 1.09, yy, f"{mid:.0f} h", va="center", color=INK)
            if i == 0:
                x.plot([], [], mk, color=col, ms=8, label={"continuous": "always on", "scheduled": "fixed clock", "energy-aware": "energy-aware"}[m])
    x.axvspan(s[0], s[2], color="#e9e6ee", zorder=0); x.text(s[1], -.6, "SPARROW, always on,\n9 times the battery", ha="center", va="bottom", color="#5b5763")
    x.set_xscale("log"); x.set(xlim=(2.5, 420), xticks=[3, 6, 12, 24, 48, 96, 192], yticks=range(3), ylim=(2.5, -1.12), xlabel="Hours it keeps delivering with no sun (each step doubles)")
    x.set_xticklabels([3, 6, 12, 24, 48, 96, 192]); x.minorticks_off()
    x.set_yticklabels([f"{k.replace('box + ', 'box +' + chr(10))}\n{float(next(q for q in d if q['setup'] == k)['battery_wh']):.0f} Wh" for k in kits])
    fig.legend(loc="outside lower center", ncols=3, frameon=False)
    return fig


def fair():
    d = rows("SIMULATED_fair_fight.csv"); fig, x = plt.subplots(figsize=(6.6, 4.6), layout="constrained")
    a = [r for r in d if r["family"].endswith("fixed window")]; b = [r for r in d if "queue" in r["family"]]; c = [r for r in d if "params" in r["family"]][0]
    ok = [r for r in a if float(r["delivered_pct"]) >= 90]
    f = lambda r: (float(r["delay_min"]) / 60, float(r["delivers_for_h"]))
    x.plot(*zip(*map(f, ok)), "^", color=DARK, ms=8, label="fixed clock, fixed window")
    b = sorted(b, key=f); x.plot(*zip(*map(f, b)), "-D", color="#a779ff", ms=6, lw=1.5, label="fixed clock, stops when the queue is empty")
    X, Y = f(c); x.plot([X], [Y], "o", mfc="white", mec=PURPLE, mew=2, ms=11, label="energy-aware, battery steps", zorder=4)
    X, Y = f([r for r in d if "budget" in r["family"]][0]); x.plot([X], [Y], "o", color=PURPLE, ms=13, label="energy-aware, daily budget", zorder=4)
    x.set(xlabel="Typical wait for one recording to arrive (hours)", ylabel="Hours it keeps delivering, no sun"); x.set_xlim(-.15, 8.2); x.set_ylim(0, 215)
    x.grid(color="#eeebf2", lw=.8); x.set_axisbelow(True)
    fig.legend(loc="outside lower center", ncols=2, frameon=False)
    return fig


def storm():
    d = rows("SIMULATED_storm.csv"); fig, x = plt.subplots(figsize=(6.6, 4.4), layout="constrained")
    fixed = [r for r in d if "stops when" in r["rule"]]; bud = next(r for r in d if "budget" in r["rule"]); st = next(r for r in d if "params" in r["rule"])
    f = lambda r: (float(r["wait_fair_days_min"]) / 60, float(r["domes_that_went_dark_pct"]))
    x.plot(*zip(*map(f, fixed)), "-D", color=DARK, ms=7, lw=1.5, label="fixed clock (every 1, 2, 3, 4, 6, 8 h)")
    x.plot(*[[z] for z in f(st)], "o", mfc="white", mec=PURPLE, mew=2, ms=11, label="energy-aware, battery steps")
    x.plot(*[[z] for z in f(bud)], "o", color=PURPLE, ms=14, clip_on=False, zorder=5, label="energy-aware, daily budget")
    x.set(xlabel="Typical wait for a recording on good days (hours)", ylabel="Domes that went dark in the storm (%)", ylim=(-3, 104)); x.set_xlim(0, 4.4)
    x.grid(color="#eeebf2", lw=.8); x.set_axisbelow(True)
    fig.legend(loc="outside lower center", ncols=2, frameon=False)
    return fig


FIGS = {"1_sparrow_life": (sparrow, "Voltage: read off Adi's SPARROW dashboard. Everything purple or on the right: MODELED."),
        "2_dome_life": (life, "SIMULATED: how long a Dome keeps delivering with no sun\n(marker = middle, bar = 90 % of possible Domes)"),
        "3_fair_fight": (fair, "SIMULATED: staying alive against waiting, full kit, no sun"),
        "4_storm": (storm, "SIMULATED: a storm. 5 fair days, 6 with no sun, 5 fair")}

if __name__ == "__main__":
    plt.rcParams.update({"font.size": 11, "axes.labelsize": 11, "axes.titlesize": 12, "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False})
    for k, (f, note) in FIGS.items():
        g = f(); stamp(g, note)
        if len(g.axes) > 1:
            g.get_layout_engine().set(rect=(0, .05, 1, .95))
        g.savefig(OUT / f"{k}.png", dpi=200); plt.close(g); print(k)
