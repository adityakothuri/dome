"""Dome A v2 floorplan study (enclosure mega prompt section 5).

Quick parametric blocks, not shell CAD. Every part and reserved zone in
v2/layout/floorplans.json is a box in the dish frame. The dish back comes from the
ray-cast of Starlink's STEP (reports/dish_heightfield.npz, 1 mm grid; a measurement
of the B-rep, used only to measure). Each box sits as low as the dish under its own
footprint allows (a stepped floor); the outer face is flat at the highest box top.

For every floorplan the whole arrangement is slid down the dish (dy) and the
thickness behind the recess floor is reported against how far A hangs below the
dish's bottom edge.

Run: .venv/bin/python v2/scripts/floorplan_study.py
Writes v2/state/floorplans.md, v2/state/floorplans.json, v2/out/views/floorplan_*.png
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

V2 = Path(__file__).resolve().parent.parent
ROOT = V2.parent
L = json.loads((V2 / "layout" / "floorplans.json").read_text())
R, P = L["rules"], L["parts"]
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS = hf["xs"], hf["ys"]
H = -6.46 - hf["z"]                 # mm behind the recess floor; NaN = no dish (free air)
DISH_X, DISH_Y = 130.0, 149.5
LATCH = (0.0, -43.0)                # upper divot pair, where the adapter latches


def boxes_of(fp_id):
    fp = L["floorplans"][fp_id]
    mirror = False
    if "mirror_of" in fp:
        fp, mirror = L["floorplans"][fp["mirror_of"]], True
    out = []
    for b in fp["boxes"]:
        if "p" in b:
            p = P[b["p"]]
            w, l, h = p["w"], p["l"], p["h"]
            if b.get("rot") == 90:
                w, l = l, w
        else:
            w, l, h = b["zone"]
        x0 = b["x"]
        if mirror:
            x0 = -(b["x"] + w)
        out.append(dict(n=b["n"], x0=x0, x1=x0 + w, y0=b["y"], y1=b["y"] + l, h=h, zone="zone" in b))
    return out


def dish_under(x0, x1, y0, y1):
    """Highest dish point under a footprint (mm behind the recess floor); free air = -inf."""
    ix = (XS >= x0 - 0.5) & (XS <= x1 + 0.5)
    iy = (YS >= y0 - 0.5) & (YS <= y1 + 0.5)
    if not ix.any() or not iy.any():
        return -np.inf, False
    sub = H[np.ix_(iy, ix)]
    if np.all(np.isnan(sub)):
        return -np.inf, False
    return float(np.nanmax(sub)), True


def evaluate(boxes, dy):
    rows, top = [], 0.0
    for b in boxes:
        hu, over = dish_under(b["x0"], b["x1"], b["y0"] + dy, b["y1"] + dy)
        # over the dish: 1 mm gap, and never below the 3 mm adapter level; in free air: level 0
        base = max(hu + R["dish_gap_mm"], R["recess_base_mm"]) if over else 0.0
        inner = base + R["floor_mm"]
        t = inner + b["h"] + R["lid_mm"]
        rows.append(dict(b, y0=b["y0"] + dy, y1=b["y1"] + dy, dish=hu if over else None, inner=inner, top=t))
        top = max(top, t)
    return rows, top


def outline(rows):
    m = R["side_margin_mm"]
    return (min(r["x0"] for r in rows) - m, max(r["x1"] for r in rows) + m,
            min(r["y0"] for r in rows) - m, max(r["y1"] for r in rows) + m)


def metrics(fp_id, rows, T):
    x0, x1, y0, y1 = outline(rows)
    W, Hh = x1 - x0, y1 - y0
    bs = R["b_shell"]
    kitW = W + 2 * bs["out_x"]
    mg = R["mass_g"]
    by = {r["n"]: r for r in rows}
    cx = lambda r: ((r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2)
    bat_key = "bat_b" if fp_id == "F6" else "bat_k157"
    if fp_id == "F6":
        pass
    items = [(mg[bat_key], cx(by["bat"])), (mg["pi_stack"], cx(by["pi"])), (mg["pcb"], cx(by["pcb"])),
             (mg["shell_g_per_cm2_plan"] * W * Hh / 100, ((x0 + x1) / 2, (y0 + y1) / 2))]
    mA = sum(m for m, _ in items)
    yb = (y0 + y1) / 2            # B packs centred on A's side walls
    items_k = items + [(mg["b_pack"], (x0 - bs["out_x"] / 2, yb)), (mg["b_pack"], (x1 + bs["out_x"] / 2, yb))]
    mK = sum(m for m, _ in items_k)
    cgx = sum(m * c[0] for m, c in items_k) / mK
    cgy = sum(m * c[1] for m, c in items_k) / mK
    man = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
    pcb, pi, bat = by["pcb"], by["pi"], by["bat"]
    # nearest points between two boxes, Manhattan, + 30 mm for the two plug ends
    def near(a, b):
        dx = max(a["x0"] - b["x1"], b["x0"] - a["x1"], 0)
        dy = max(a["y0"] - b["y1"], b["y0"] - a["y1"], 0)
        return dx + dy + 30
    pt = lambda x, y: dict(x0=x, x1=x, y0=y, y1=y)
    har = dict(
        pi=near(pcb, pi), bat=near(pcb, bat),
        dock_L=near(pcb, pt(x0, yb)), dock_R=near(pcb, pt(x1, yb)),
        mc4=near(pcb, pt(x0 + 25, y0)), right_ports=near(pcb, pt(x1 - 30, y0)),
        starlink=near(pcb, pt(0, -20)))
    return dict(
        A_W=W, A_H=Hh, A_T=T, A_vol_cm3=W * Hh * T / 1000, x0=x0, x1=x1, y0=y0, y1=y1,
        kit_W=kitW, kit_H=Hh, kit_T=T,
        over_L=max(0, -DISH_X - (x0 - bs["out_x"])), over_R=max(0, x1 + bs["out_x"] - DISH_X),
        A_over_side=max(0, x1 - DISH_X, -DISH_X - x0),
        hang=max(0, -DISH_Y - y0), top_y=y1,
        mass_A_g=mA, mass_kit_g=mK, cg=(cgx, cgy),
        moment_Nm=mK / 1000 * 9.81 * abs(cgy - LATCH[1]) / 1000,
        harness=har, pcb_area=(pcb["x1"] - pcb["x0"]) * (pcb["y1"] - pcb["y0"]))


def draw(fp_id, title, rows, m, T, path):
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 8), gridspec_kw=dict(width_ratios=[1.5, 1]))
    ext = [XS[0], XS[-1], YS[0], YS[-1]]
    im = ax.imshow(np.where(np.isnan(H), np.nan, H), origin="lower", extent=ext, cmap="Greys", vmin=-2, vmax=26, alpha=0.75)
    cs = ax.contour(XS, YS, np.nan_to_num(H, nan=-5), levels=[1, 5, 10, 15, 20], colors="k", linewidths=0.4)
    ax.clabel(cs, fmt="%d", fontsize=6)
    col = dict(bat="#3b6fb6", pi="#2e8b57", pcb="#7a3fb0", ssd="#b8860b")
    for r in rows:
        c = col.get(r["n"], "#888888")
        ax.add_patch(Rectangle((r["x0"], r["y0"]), r["x1"] - r["x0"], r["y1"] - r["y0"], fc=c if not r["zone"] else "none",
                               ec=c if not r["zone"] else "#cc5500", alpha=0.55 if not r["zone"] else 1, ls="-" if not r["zone"] else "--", lw=1.2))
        ax.text((r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2, f'{r["n"]}\n{r["x1"]-r["x0"]:.0f} x {r["y1"]-r["y0"]:.0f} x {r["h"]:.1f}\ntop {r["top"]:.1f}',
                ha="center", va="center", fontsize=7)
    ax.add_patch(Rectangle((m["x0"], m["y0"]), m["A_W"], m["A_H"], fc="none", ec="#5b2a86", lw=2.2))
    bs = R["b_shell"]
    yb = (m["y0"] + m["y1"]) / 2
    for bx in (m["x0"] - bs["out_x"], m["x1"]):
        ax.add_patch(Rectangle((bx, yb - bs["along_y"] / 2), bs["out_x"], bs["along_y"], fc="none", ec="#5b2a86", lw=1.2, ls=":"))
    ax.plot(*LATCH, "r+", ms=10)
    ax.set_xlim(min(-135, m["x0"] - bs["out_x"] - 8), max(135, m["x1"] + bs["out_x"] + 8))
    ax.set_ylim(min(-155, m["y0"] - 12), 155)
    ax.set_aspect("equal")
    ax.set_title(f'{fp_id}: {title}\nA {m["A_W"]:.0f} x {m["A_H"]:.0f} x {T:.1f} mm, kit {m["kit_W"]:.0f} wide, hangs {m["hang"]:.0f} below the dish', fontsize=9)
    ax.set_xlabel("x (mm), seen from behind the dish. Grey = dish back, contours = mm behind the recess floor. Dotted = B packs")
    # side section: depth behind the recess floor against y, at each box's centre x
    for r in rows:
        if r["zone"]:
            continue
        c = col.get(r["n"], "#888888")
        ax2.add_patch(Rectangle((r["y0"], r["inner"]), r["y1"] - r["y0"], r["h"], fc=c, alpha=0.5, ec=c))
        xc = (r["x0"] + r["x1"]) / 2
        prof = H[:, np.argmin(abs(XS - np.clip(xc, XS[0], XS[-1])))]
        ax2.plot(YS, prof, color=c, lw=0.9, label=f'dish under {r["n"]} (x {xc:.0f})')
    ax2.axhline(T, color="#5b2a86", lw=2)
    ax2.text(m["y0"], T + 1, f"outer face, {T:.1f} mm behind the recess floor", fontsize=8, color="#5b2a86")
    ax2.axvline(-DISH_Y, color="k", ls=":", lw=0.8)
    ax2.set_xlim(min(-155, m["y0"] - 10), 60)
    ax2.set_ylim(-8, max(60, T + 8))
    ax2.set_aspect("equal")
    ax2.legend(fontsize=7, loc="upper right")
    ax2.set_title("Side section (y against depth). Boxes at their own floor level", fontsize=9)
    ax2.set_xlabel("y (mm); dotted line = the dish's bottom edge")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    out_dir = V2 / "out" / "views"
    out_dir.mkdir(parents=True, exist_ok=True)
    res, md = {}, []
    for fp_id, fp in L["floorplans"].items():
        title = fp["title"]
        base = boxes_of(fp_id)
        scan = []
        for dy in range(30, -101, -5):
            rows, T = evaluate(base, dy)
            m = metrics(fp_id, rows, T)
            if m["top_y"] > 150:
                continue
            scan.append((dy, T, m["hang"], m["top_y"]))
        # as drawn (dy 0), thinnest, and thinnest with no hang
        picks = {"as placed": 0}
        res[fp_id] = dict(title=title, scan=scan, picks={})
        for label, dy in picks.items():
            rows, T = evaluate(base, dy)
            m = metrics(fp_id, rows, T)
            res[fp_id]["picks"][label] = dict(dy=dy, T=T, m=m, rows=rows)
            tag = label.replace(",", "").replace(" ", "_")
            draw(fp_id, f"{title} [{label}, dy {dy}]", rows, m, T, out_dir / f"floorplan_{fp_id}_{tag}.png")
    (V2 / "state" / "floorplans.json").write_text(json.dumps(res, indent=1, default=float))

    md.append("| ID | position | A W x H x T (mm) | A volume (cm3) | kit W x H x T | B past each dish side | A hangs below dish | governs T | PCB mm2 | harness pi / bat / dockL / dockR / MC4 / right ports / Starlink (mm) | kit CoM x, y | moment about latch (N m) | A / kit mass (kg) |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for fp_id, r in res.items():
        for label, p in r["picks"].items():
            m, T = p["m"], p["T"]
            gov = max(p["rows"], key=lambda q: q["top"])
            h = m["harness"]
            md.append(f'| {fp_id} | {label} (dy {p["dy"]}) | {m["A_W"]:.0f} x {m["A_H"]:.0f} x {T:.1f} | {m["A_vol_cm3"]:.0f} | '
                      f'{m["kit_W"]:.0f} x {m["kit_H"]:.0f} x {T:.1f} | {m["over_L"]:.0f} / {m["over_R"]:.0f} | {m["hang"]:.0f} | '
                      f'{gov["n"]} (dish {gov["dish"] if gov["dish"] is None else round(gov["dish"],1)}) | {m["pcb_area"]:.0f} | '
                      f'{h["pi"]:.0f} / {h["bat"]:.0f} / {h["dock_L"]:.0f} / {h["dock_R"]:.0f} / {h["mc4"]:.0f} / {h["right_ports"]:.0f} / {h["starlink"]:.0f} | '
                      f'{m["cg"][0]:.0f}, {m["cg"][1]:.0f} | {m["moment_Nm"]:.2f} | {m["mass_A_g"]/1000:.2f} / {m["mass_kit_g"]/1000:.2f} |')
    md.append("")
    md.append("Thickness against hang, per floorplan (slide the whole arrangement down the dish):")
    md.append("")
    for fp_id, r in res.items():
        md.append(f"- {fp_id}: " + ", ".join(f"hang {s[2]:.0f} -> T {s[1]:.1f}" for s in r["scan"][::3]))
    (V2 / "state" / "floorplans_table.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
