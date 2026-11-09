"""Battery fit tests: metrics for one variant (run after build.py and checks.py), plus rev10 as built for reference.

Sizes are measured on the B-rep (bounding boxes of the exported STEPs, dish frame, kickstand folded). Masses: printed
parts from their volume and area (ASA 1.07 g/cm3, 1.6 mm of solid skin on every surface, 15 % infill inside, as the
brief asks), bought parts from layout.json / batteries.json. Tipping: the rev10 method (calc_rev10.mass_tipping): the
unit stands on the tail edge of A + packs and the panel's rounded foot; a 10 deg slope moves the centre of gravity's
ground projection by H tan 10 toward the downhill edge.

Writes <variant>/metrics.json (and tests/battery_fit/rev10_as_built_metrics.json with `rev10`).
Run: .venv/bin/python tests/battery_fit/common/metrics.py <variant> [...] | rev10
"""
import json
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vfit as V  # noqa: E402

A, L = V.A, V.L
DISH = dict(x=130.0, y0=-149.5, y1=149.5, back_z=-30.1, w=260.0, h=299.0, brief_w=298.5, brief_h=259.0, mass_g=1100.0)
ASA, PETG, ALU = 1.07, 1.27, 2.7
SKIN, INFILL = 1.6, 0.15
WH_DAY = 214.0
DRAW_A, DRAW_PEAK_A = 4.5, 5.5
EXTRA_G = dict(harness_wire=100.0, screws_inserts=60.0)


def filament_cm3(vol, area):
    skin = min(vol, area * SKIN)                # every surface gets SKIN of solid; a thin wall is solid
    return (skin + INFILL * (vol - skin)) / 1000


def bbox_all(shapes):
    bb = None
    for s in shapes:
        b = s.BoundingBox()
        bb = [b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax] if bb is None else [
            min(bb[0], b.xmin), max(bb[1], b.xmax), min(bb[2], b.ymin), max(bb[3], b.ymax), min(bb[4], b.zmin), max(bb[5], b.zmax)]
    return bb


def size(bb):
    return dict(width_x=round(bb[1] - bb[0], 1), height_y=round(bb[3] - bb[2], 1), depth_z=round(bb[5] - bb[4], 1),
                protrusion_behind_dish_back=round(DISH["back_z"] - bb[4], 1), x=[round(bb[0], 1), round(bb[1], 1)],
                y=[round(bb[2], 1), round(bb[3], 1)], z=[round(bb[4], 1), round(bb[5], 1)])


def envelope_metrics(groups):
    """groups: name -> list of dish-frame solids (A, R, L)."""
    a, r = bbox_all(groups["A"]), bbox_all(groups["R"])
    every = bbox_all(groups["A"] + groups["R"] + groups["L"])
    total_w = every[1] - every[0]
    ytop, ybot = every[3], every[2]
    return dict(
        A_outer=size(a), B_pack_outer=size(r),
        total_width_mm=round(total_w, 1),
        vs_dish_width=dict(dish_mm=DISH["w"], brief_mm=DISH["brief_w"], past_each_side_mm=round(max(0.0, every[1] - DISH["x"]), 1),
                           fits_real_dish=total_w <= DISH["w"] + 0.05, fits_brief_298_5=total_w <= DISH["brief_w"]),
        reach_up_dish_back=dict(top_y=round(ytop, 1), from_bottom_edge_mm=round(ytop - DISH["y0"], 1),
                                pct_of_dish_height_299=round(100 * (ytop - DISH["y0"]) / DISH["h"], 1),
                                pct_of_brief_259=round(100 * (ytop - DISH["y0"]) / DISH["brief_h"], 1),
                                stays_below_halfway_line=ytop <= 0.0,
                                overhang_below_bottom_edge_mm=round(max(0.0, DISH["y0"] - ybot), 1)),
        max_protrusion_behind_dish_back_mm=round(DISH["back_z"] - every[4], 1),
        within_rev10_envelope=dict(x_ok=every[1] <= 136.4 + 0.05, tail_ok=ybot >= -192.5 - 0.05, top_ok=ytop <= 0.0))


def tipping(mass_items, panel_cent_h_folded, panel_mass):
    """mass_items: list of (name, g, centre_h ndarray, group 'A'|'B'|'dish'). Returns a row per tilt and set."""
    k = L.STAND
    py, pn = k["hinge"]
    res = []
    for th_deg in L.KICK_TILTS:
        th = math.radians(th_deg)
        phi = k["phi"][th_deg]
        fy, fn = L.stand_pt(phi, k["reach"], k["v_mid"])
        s_of = lambda y, h: (y - L.Y_TAIL) * math.cos(th) + (h - L.D) * math.sin(th)  # noqa: E731
        z_of = lambda y, h: (L.D - h) * math.cos(th) + (y - L.Y_TAIL) * math.sin(th)  # noqa: E731
        s_foot = s_of(fy, L.D + fn)
        s_hinge, z_hinge = s_of(py, L.D + pn), z_of(py, L.D + pn)
        # panel centre turned from folded (180) to phi about the hinge axis (x) through (py, D + pn)
        a = math.radians(phi - 180.0)
        dy, dh = panel_cent_h_folded[1] - py, panel_cent_h_folded[2] - (L.D + pn)
        pc = np.array([0.0, py + dy * math.cos(a) - dh * math.sin(a), L.D + pn + dy * math.sin(a) + dh * math.cos(a)])
        pw = L.A_X - 1.0
        for label, packs in (("Mini + A + 2B", True), ("Mini + A", False)):
            lst = [m for m in mass_items if packs or m[3] != "B"]
            mt = sum(m[1] for m in lst) + panel_mass
            cg = (sum(m[1] * m[2] for m in lst) + panel_mass * pc) / mt
            xs, ss, H = cg[0], s_of(cg[1], cg[2]), z_of(cg[1], cg[2])
            xr = L.X_OUT if packs else L.A_X
            poly = [(-xr, 0.0), (xr, 0.0), (pw, s_foot), (-pw, s_foot)]
            names = ["backward (over the tail edge)", "side", "forward (over the panel foot)", "side"]
            margins = {}
            for i in range(4):
                (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
                ex, ey = x2 - x1, y2 - y1
                d = (ex * (ss - y1) - ey * (xs - x1)) / math.hypot(ex, ey)
                nm = names[i]
                margins[nm] = min(margins.get(nm, 1e9), d)
            shift = H * math.tan(math.radians(10.0))
            n_foot = mt / 1000 * 9.81 * ss / s_foot if s_foot else float("nan")       # flat table, N on the panel foot
            torque = n_foot * abs(s_foot - s_hinge) / 1000                               # N m about the hinge axis
            res.append(dict(tilt_deg=th_deg, set=label, mass_kg=round(mt / 1000, 2), cg_height_mm=round(float(H), 0),
                            cg_s_mm=round(float(ss), 0), foot_s_mm=round(s_foot, 0),
                            margin_flat_mm={kk: round(float(v), 0) for kk, v in margins.items()},
                            stable_flat=all(v > 0 for v in margins.values()),
                            shift_10deg_mm=round(shift, 0),
                            margin_10deg_mm={kk: round(float(v - shift), 0) for kk, v in margins.items()},
                            stable_10deg=all(v - shift > 0 for v in margins.values()),
                            hinge_torque_Nm=round(torque, 2), hinge_hold_SF=round(2 * k["hw"]["torque"] / torque, 2) if torque > 0 else None))
    return res


def electrical(key):
    b = V.BAT["batteries"][key]
    lim = b["max_discharge_A"]
    notes = []
    eff = lim
    if b.get("polyswitch"):
        eff = min(eff, 0.75 * lim)
        notes.append(f"polyswitch hold current at about 60 C is roughly 75 % of {lim:g} A = {0.75 * lim:.1f} A, under the 5.5 A peak")
    if key.startswith("v3"):
        eff = min(eff, 5.0)
        notes.append("the 5.5 x 2.1 barrel plug is typically rated 5 A or less: the connector, not the cells, sets the limit")
    return dict(max_discharge_A=lim, margin_over_5_5A=round(lim - DRAW_PEAK_A, 1), ratio_over_5_5A=round(lim / DRAW_PEAK_A, 2),
                effective_limit_hot_A=eff, effective_margin_hot_A=round(eff - DRAW_PEAK_A, 1),
                runs_whole_dome_alone=eff >= DRAW_PEAK_A, max_charge_A=b.get("max_charge_A"), charge_path=b["charge_path"],
                un38_3=b["un38_3"], notes=notes)


def main(variant):
    V.load(variant)
    d = V.FIT / variant
    rec = json.loads((d / "build.json").read_text())
    key = V.F["battery"]
    P = {n: cq.importers.importStep(str(d / r["file"])).val() for n, r in rec["printed"].items()}
    BO = V.bought()
    side = lambda n: "R" if (n.startswith("R ") or n.startswith("R_") or n.endswith(" R") or n in ("b_side_r", "b_side_r_lid")) else (  # noqa: E731
        "L" if (n.startswith("L ") or n.startswith("L_") or n.endswith(" L") or n in ("b_side_l", "b_side_l_lid")) else "A")
    groups = {"A": [], "R": [], "L": []}
    for n, s in P.items():
        groups[side(n)].append(s)
    for n, (s, g, m, c) in BO.items():
        if g in ("zone",):
            continue
        groups[side(n) if not n.startswith("Powerpole") else "A"].append(V.to_d(s))
    env = envelope_metrics(groups)
    # printed volume and filament
    pr = {}
    for n, s in P.items():
        if n == "heat_plate":
            continue
        pr[n] = dict(volume_cm3=round(s.Volume() / 1000, 1), filament_cm3=round(filament_cm3(s.Volume(), s.Area()), 1))
    vol = sum(v["volume_cm3"] for v in pr.values())
    fil = sum(v["filament_cm3"] for v in pr.values())
    # masses and CG (h frame)
    to_h = lambda c: np.array([c.x, c.y, -9.5 - c.z])  # noqa: E731
    dish = cq.importers.importStep(str(V.ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    items = [("Starlink Mini", DISH["mass_g"], to_h(dish.Center()), "dish")]
    panel_mass, panel_c = 0.0, None
    for n, s in P.items():
        g = ALU * s.Volume() / 1000 if n == "heat_plate" else ASA * filament_cm3(s.Volume(), s.Area())
        c = to_h(s.Center())
        if n == "stand_panel":
            panel_mass, panel_c = g, c
            continue
        items.append((n, g, c, "B" if side(n) in "RL" else "A"))
    for n, (s, grp, m, col) in BO.items():
        if not m:
            continue
        items.append((n, m, np.array(s.Center().toTuple()), "B" if side(n) in "RL" else "A"))
    items.append(("harness wire (estimate)", EXTRA_G["harness_wire"], np.array([0.0, -100.0, L.D - 20.0]), "A"))
    items.append(("screws, inserts, cord (estimate)", EXTRA_G["screws_inserts"], np.array([0.0, -110.0, L.D / 2]), "A"))
    tot = sum(m[1] for m in items) + panel_mass
    cg = (sum(m[1] * m[2] for m in items) + panel_mass * panel_c) / tot
    cg_d = [round(float(cg[0]), 1), round(float(cg[1]), 1), round(float(-9.5 - cg[2]), 1)]
    tip = tipping(items, panel_c, panel_mass)
    b = V.BAT["batteries"][key]
    wh = 3 * b["wh"]
    out = dict(
        variant=variant, battery=b["name"], A_X=L.A_X, D=L.D, X_OUT=L.X_OUT, PACK_FRONT=L.PACK_FRONT,
        **env,
        printed=dict(parts=pr, total_volume_cm3=round(vol, 1), filament_cm3=round(fil, 1), filament_ASA_g=round(fil * ASA, 0),
                     filament_PETG_g=round(fil * PETG, 0),
                     how="1.6 mm of solid skin on every surface + 15 % infill inside; heat plate (aluminium) excluded"),
        mass=dict(kit_g=round(tot, 0), kit_kg=round(tot / 1000, 2), battery_g_each=b["mass_g"], batteries_g=3 * b["mass_g"],
                  A_plus_2B_without_dish_g=round(tot - DISH["mass_g"], 0),
                  list_g=[(n, round(m, 1), g) for n, m, _, g in items] + [("stand_panel", round(panel_mass, 1), "A")]),
        centre_of_gravity=dict(dish_frame_mm=cg_d, h_frame_mm=[round(float(v), 1) for v in cg],
                               note="dish frame: x across, y up the dish, z toward the sky face; the dish's back is at z -30.1"),
        tipping=tip,
        tipping_summary=dict(
            flat_35=next(r["stable_flat"] for r in tip if r["tilt_deg"] == 35.0 and r["set"] == "Mini + A + 2B"),
            slope10_35=next(r["stable_10deg"] for r in tip if r["tilt_deg"] == 35.0 and r["set"] == "Mini + A + 2B"),
            least_margin_10deg_35_mm=min(next(r["margin_10deg_mm"] for r in tip if r["tilt_deg"] == 35.0 and r["set"] == "Mini + A + 2B").values()),
            all_settings_stable_10deg=all(r["stable_10deg"] for r in tip)),
        energy=dict(wh_each=b["wh"], total_wh=round(wh, 1), runtime_days_at_214Wh=round(wh / WH_DAY, 2),
                    runtime_h_at_214Wh=round(wh / WH_DAY * 24, 1), note="nameplate Wh, no sun; usable is lower (BMS cut-off, cold, ageing)"),
        electrical=electrical(key))
    (d / "metrics.json").write_text(json.dumps(out, indent=1))
    print(f"{variant}: width {out['total_width_mm']} protrusion {out['max_protrusion_behind_dish_back_mm']} "
          f"filament {out['printed']['filament_ASA_g']} g kit {out['mass']['kit_kg']} kg; tip 35 flat {out['tipping_summary']['flat_35']} "
          f"10deg {out['tipping_summary']['slope10_35']} ({out['tipping_summary']['least_margin_10deg_35_mm']} mm)")
    return out


def rev10():
    """rev10 as built (step/rev10, 0.3 mm brick clearance, 10.5 mm boost): the same envelope numbers, measured."""
    st = V.ROOT / "step" / "rev10"
    ld = lambda n: cq.importers.importStep(str(st / f"dome_p1r10_{n}.step")).val()  # noqa: E731
    gA = [ld(n) for n in ("a_shell", "a_cover", "adapter", "well_cover", "stand_bar")]
    gR = [ld("b_side_r"), ld("b_side_r_lid")]
    gL = [ld("b_side_l"), ld("b_side_l_lid")]
    # the folded panel's hinges stick out past the bar: build them with rev10's table (D 86) so rev10 is measured like the variants
    import layout_p1 as LP
    keep = LP.D
    LP.D = 86.0
    hinges = [V.to_d(h) for h in V.M.stand_hinges(LP.STAND["phi_folded"])]
    LP.D = keep
    env = envelope_metrics({"A": gA + hinges, "R": gR, "L": gL})
    pr = {n: filament_cm3(s.Volume(), s.Area()) for n, s in zip(("a_shell", "a_cover", "adapter", "well_cover", "stand_bar", "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid"), gA + gR + gL)}
    panel = ld("stand_panel")
    fil = sum(pr.values()) + filament_cm3(panel.Volume(), panel.Area())
    vol = sum(s.Volume() for s in gA + gR + gL) / 1000 + panel.Volume() / 1000
    N = json.loads((V.ROOT / "reports" / "rev10" / "calc_numbers.json").read_text())
    out = dict(variant="rev10 as built", **env,
               printed=dict(total_volume_cm3=round(vol, 1), filament_cm3=round(fil, 1), filament_ASA_g=round(fil * ASA, 0), filament_PETG_g=round(fil * PETG, 0)),
               mass=dict(kit_kg=round(N["mass_totals"]["value"]["Mini + A + 2B"]["mass_g"] / 1000, 2), source="reports/rev10/calc_numbers.json (65 % fill)"),
               tipping_rev10=[dict(tilt=r["tilt"], set=r["set"], stable_10deg=r["stable_10deg"], least_10deg=min(r["margin_10deg_mm"].values()))
                              for r in N["tipping"]["value"]],
               energy=dict(total_wh=253.5, runtime_days_at_214Wh=round(253.5 / WH_DAY, 2)),
               note="rev10 has 0.3 mm round each brick (not 2), the 10.5 mm Mean Well boost (not the 75 x 50 x 25 reserve) and its leads bent in a 3.3 mm gap")
    (V.FIT / "rev10_as_built_metrics.json").write_text(json.dumps(out, indent=1))
    print("rev10 as built:", out["total_width_mm"], out["max_protrusion_behind_dish_back_mm"], out["reach_up_dish_back"])


if __name__ == "__main__":
    args = sys.argv[1:] or V.VARIANTS
    for v in args:
        rev10() if v == "rev10" else main(v)
