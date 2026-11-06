"""Dome P1 rev10 calculations: volume budget, layout options, thermal, power, mass / tipping, wiring.
Every input comes from rev10/layout.json, layout_p1.py or the rev10 STEPs; every result is written with its working to
reports/rev10/calc_numbers.json and summarised in reports/rev10/calc_tables.md (the plain-English report,
reports/rev10/CALCULATIONS.md, quotes these numbers).

Run after build_rev10_cq.py: .venv/bin/python scripts/calc_rev10.py
"""
import json
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev10_layout as R      # noqa: E402
import rev10_parts as RP      # noqa: E402
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ST10, OUT = ROOT / "step" / "rev10", ROOT / "reports" / "rev10"
J = R.J
G = 9.81
N = {}          # every number, with working


def put(k, v, how=""):
    N[k] = dict(value=v, how=how)
    return v


def load(n):
    return cq.importers.importStep(str(ST10 / f"dome_p1r10_{n}.step")).val()


def comp(n):
    return R.item(n)


# =====================================================================================================
def volume_budget(P):
    body = A.oriented(A.to_dish(M.poly_prism(M.a_plan(), 0.0, L.D, r=L.R_V).intersect(M.envelope(L.Y_TAIL - 5, L.Y_THIN + 5, inset=0.0))))
    cav = body
    for n in ("a_shell", "a_cover", "adapter", "well_cover", "heat_plate", "sensor_box"):
        cav = cav.cut(P[n])
    b = L.CONN_BLOCK
    for sx in (1, -1):
        pk = M.pocket_box(b["cl"] + 0.01, -12.0, L.CONN["s_face"])
        cav = cav.cut(A.oriented(A.to_dish(pk if sx > 0 else pk.mirror("YZ"))))
    cav = max(cav.Solids(), key=lambda s: s.Volume())
    V = cav.Volume() / 1000
    put("cavity_cm3", round(V, 1), "A's closed outer body minus shell, cover, adapter, well cover, heat plate, sensor box and the two open rear-corner pockets (rev10 STEPs)")
    Z = RP.zones()
    rows = []
    groups = {"component": [], "keepout": [], "wire": []}
    for n, (s, k) in Z.items():
        v = s.intersect(cav).Volume() / 1000          # only what lies in the cavity
        if k in ("install", "reserved"):
            g = "component"
        elif k in ("connector", "printed_box"):
            g = "keepout"
        else:
            g = "wire"
        groups[g].append((n, v))
        rows.append((n, k, round(v, 1)))
    ports = sum(s.intersect(cav).Volume() for n, (s, _, _) in RP.bought().items() if n.startswith("port:")) / 1000
    groups["keepout"].append(("rear port bodies + sensor vent nut", ports))
    comp_v = sum(v for _, v in groups["component"])
    keep_v = sum(v for _, v in groups["keepout"])
    wire_zone_v = sum(v for _, v in groups["wire"])
    need = (comp_v + keep_v) * 1.25
    put("components_cm3", round(comp_v, 1), "sum of component envelopes inside the cavity (Pi stack, brick, boost, GV-5 reserve, relay, BME688, bus + fuses, optional WiFi)")
    put("keepouts_cm3", round(keep_v, 1), "plug rooms, lead ends, ribbon room, Starlink lead, sensor box, rear port bodies")
    put("wiring_allowance_cm3", round((comp_v + keep_v) * 0.25, 1), "25 % of components + keep-outs, as the brief asks")
    put("wire_lanes_reserved_cm3", round(wire_zone_v, 1), "the wiring lanes actually reserved in layout.json (for comparison with the 25 % allowance)")
    put("needed_cm3", round(need, 1), "(components + keep-outs) x 1.25")
    put("packing_pct", round(need / V * 100, 1), "needed / cavity")
    put("free_cm3", round(V - need, 1), "cavity - needed")
    return rows, groups


# =====================================================================================================
def layouts():
    """Three candidate arrangements scored 1 (bad) to 5 (good). Fit numbers from the cavity: inner width 147.2 (x +-73.6),
    inner depth 81 (h 2 to 83), inner length 188 (y -190.5 to -2.5, tip narrowing)."""
    W, Dp = 2 * (L.A_X - L.WALL), L.D - L.COVER_T - L.TOP_FLOOR
    brick = L.BRICK
    pi = (90.0, 62.0, 40.0)
    # B: brick stood on edge beside the Pi stack across the width
    need_w_B = brick["w"] + pi[0] + 3 * 2.0          # brick 56 + Pi 90 + three 2 mm gaps
    # C: vertical column under the dish: brick flat (56 deep) + Pi stack (40) + plate kit (20)
    need_d_C = brick["w"] + pi[2] + 20.0
    c = [
        dict(name="A. Power bay in the tip (chosen)", desc="rev9 frame kept: brick flat against the top floor in the middle, Pi stack over the tail, boost and the GV-5 reserve on the aluminium plate under the brick, bus + fuses and the sealed sensor box in the tip, relay in the tail bay under the Pi",
             fit=5, fit_note=f"fits; packing {N['packing_pct']['value']} % of the cavity; shell unchanged",
             heat=4, heat_note="boost and MPPT losses go straight out through the plate; the Pi is 65 mm from the boost; the brick sits between them",
             cg=4, cg_note="heaviest part (brick, 816 g) in the middle of A, 37 mm deep: same CG as rev9",
             cable=3, cable_note="Powerpole feeds run 330 to 380 mm from the tip bus to the rear corners",
             assembly=5, assembly_note="every module except the Pi stack sits on the cover and lifts out with it; the brick drops in from below as in rev9"),
        dict(name="B. Pi stack beside the brick", desc="brick turned on its 140 x 56 face along y, Pi stack beside it across the width, power parts behind both",
             fit=1, fit_note=f"needs {need_w_B:.0f} mm of inner width; A has {W:.1f}: grows {need_w_B - W:.1f} mm in x (packs move out, system {2 * (need_w_B - W):.0f} mm wider than rev9, {L.X_OUT * 2 - 260 + 2 * (need_w_B - W):.0f} mm past the dish)",
             heat=3, heat_note="Pi beside the brick shares its heat with the battery (brick charge limit 45 C)",
             cg=3, cg_note="mass shifts 30 to 40 mm off centre in x",
             cable=4, cable_note="short runs: everything in one row",
             assembly=3, assembly_note="brick must drop in past the rail band on one side only"),
        dict(name="C. Vertical stack along the adapter axis", desc="brick flat on the cover, Pi stack above it toward the dish, power parts on top",
             fit=1, fit_note=f"needs {need_d_C:.0f} mm of inner depth; A has {Dp:.0f}: grows {need_d_C - Dp:.0f} mm in z (A 35 mm deeper, dish farther off the ground)",
             heat=2, heat_note="the Pi sits against the top floor, i.e. against the dish's warm back, with no outside face",
             cg=2, cg_note="CG 35 mm farther from the dish: worse on the stand and on the strap",
             cable=4, cable_note="short vertical runs",
             assembly=2, assembly_note="Pi stack only reachable after removing the brick"),
    ]
    for x in c:
        x["total"] = sum(x[k] for k in ("fit", "heat", "cg", "cable", "assembly"))
    put("layouts", c, "scored 1 to 5 on fit, heat, CG, cable length, assembly")
    return c


# =====================================================================================================
def thermal():
    t = J["thermal"]
    body = M.poly_prism(M.a_plan(), 0.0, L.D, r=L.R_V)
    area = {}
    for f in body.Faces():
        n = f.normalAt()
        k = "top" if n.z < -0.9 else "cover" if n.z > 0.9 else "rear" if n.y < -0.9 else "sides" if abs(n.x) > 0.9 else "tip"
        area[k] = area.get(k, 0.0) + f.Area() / 1e6
    pl = J["plate"]
    win = (pl["x"][1] - pl["x"][0] - 2 * pl["window_inset"]) * (pl["y"][1] - pl["y"][0] - 2 * pl["window_inset"]) / 1e6
    plate_in = (pl["x"][1] - pl["x"][0]) * (pl["y"][1] - pl["y"][0]) / 1e6
    put("areas_m2", {k: round(v, 4) for k, v in area.items()}, "A's outer faces by direction (CAD)")
    put("plate_window_m2", round(win, 4), "plate face open to the outside")
    U = 1 / (1 / t["h_in_W_m2K"] + t["wall_mm"] / 1000 / t["k_asa_W_mK"] + 1 / t["h_out_W_m2K"])
    put("U_wall_W_m2K", round(U, 2), f"1 / (1/h_in {t['h_in_W_m2K']} + t/k {t['wall_mm']}/1000/{t['k_asa_W_mK']} + 1/h_out {t['h_out_W_m2K']})")
    a_walls = area["cover"] - win + area["rear"] + area["tip"] + t["pack_side_credit"] * area["sides"]
    put("wall_area_m2", round(a_walls, 4), "cover minus the plate window + rear + tip + half the sides (the packs cover them with a 1 mm gap)")
    Gw = U * a_walls
    Gp_out = t["h_out_W_m2K"] * win
    rim = plate_in - win                                          # plate bonded to the cover round the window: conducts out through 3 mm ASA
    Gp_rim = rim / (t["wall_mm"] / 1000 / t["k_asa_W_mK"] + 1 / t["h_out_W_m2K"])
    Gp_out += Gp_rim
    Gp_in = t["h_in_W_m2K"] * (plate_in - 0.00129 + 0.003)       # plate's free inner face plus the boost case's top and sides
    put("G_plate_rim_W_K", round(Gp_rim, 3), "plate to outside through the bonded rim of the cover")
    put("G_walls_W_K", round(Gw, 3), "U x wall area")
    put("G_plate_out_W_K", round(Gp_out, 3), "h_out x window")
    put("G_plate_in_W_K", round(Gp_in, 3), "h_in x plate's free inner face")
    pi = comp("Pi stack")["parts"]

    def case(label, Ta, rise_dish, q_air, q_plate, solar=0.0, alpha=0.9, panel_folded=False):
        # node equations: interior air Ti, plate Tp; dish back at Ta + rise; solar on the cover as sol-air temperature
        gpo = (Gp_out - Gp_rim) * (0.35 if panel_folded else 1.0) + Gp_rim
        tsa = Ta + alpha * solar / t["h_out_W_m2K"]          # sol-air temperature of the sunlit cover
        sun_frac = (area["cover"] - win) / a_walls if solar else 0.0
        Gt = t["g_top_W_K"]
        # Ti: q_air + Gw*(Ta_eff - Ti) + Gt*(Td - Ti) + Gp_in*(Tp - Ti) = 0
        Ta_eff = Ta + sun_frac * (tsa - Ta)
        Td = Ta + rise_dish
        Tpo = Ta + (alpha * solar / t["h_out_W_m2K"] if solar else 0.0)
        Am = np.array([[Gw + Gt + Gp_in, -Gp_in], [-Gp_in, Gp_in + gpo]])
        bv = np.array([q_air + Gw * Ta_eff + Gt * Td, q_plate + gpo * Tpo])
        Ti, Tp = np.linalg.solve(Am, bv)
        return dict(case=label, Ta=Ta, q_air=round(q_air, 2), q_plate=round(q_plate, 2), Ti=round(float(Ti), 1), Tp=round(float(Tp), 1))

    pi_idle, pi_load = pi[0]["power_W"]["idle"], pi[0]["power_W"]["load"]
    ssd_typ, ssd_act = 0.3, pi[2]["power_W"]["active_on_pi_est"]
    witty_eff = pi[3]["efficiency_est"]
    st_on, st_hi = 32.5, 40.0
    eta_b = comp("boost 12 to 24 V")["efficiency"]["at_12V8_est"]
    boost_loss = lambda p: p / eta_b - p  # noqa: E731
    relay = comp("relay (Starlink on/off)")["power_W"]["coil_on"]
    wifi = comp("USB WiFi adapter (optional)")["power_W"]["typ"]
    gv5 = comp("GV-5-MOD MPPT (reserved)")["power_W"]["loss_at_65W"]

    def q_pi(p_pi, p_ssd, usb):
        p5 = p_pi + p_ssd + usb
        return p5 / witty_eff                                   # all of it ends up as heat inside A (USB loads outside excepted)

    cases = []
    tamb = J["thermal"]["ambient_C"]
    rise = J["thermal"]["dish_back_rise_K"]
    # TEDx: indoors, on the stand (panel open), Starlink on, Pi demo bursts
    cases.append(case("TEDx: 22 C room, Pi typical, Starlink on", tamb["tedx"], rise["tedx"], q_pi(4.5, ssd_typ, wifi) - 0.15 + relay, boost_loss(st_on)))
    cases.append(case("TEDx: 22 C, Pi at full load for an hour, Starlink on", tamb["tedx"], rise["tedx"], q_pi(pi_load, ssd_act, wifi) - 0.15 + relay, boost_loss(st_hi)))
    # field: 35 C shade (A is behind the dish on a tree; cover toward the trunk, panel folded)
    cases.append(case("Field: 35 C shade, Pi typical, Starlink off", tamb["field"], rise["field"], q_pi(4.5, ssd_typ, wifi) - 0.15, 0.0, panel_folded=True))
    cases.append(case("Field: 35 C shade, Pi typical, Starlink on", tamb["field"], rise["field"], q_pi(4.5, ssd_typ, wifi) - 0.15 + relay, boost_loss(st_on), panel_folded=True))
    cases.append(case("Field: 35 C, Pi full load, Starlink on, GV-5 charging", tamb["field"], rise["field"], q_pi(pi_load, ssd_act, wifi) - 0.15 + relay, boost_loss(st_hi) + gv5, panel_folded=True))
    cases.append(case("Field: 35 C, sun on a black cover (stand in the open), Pi typical, Starlink on", tamb["field"], rise["field"] + 10, q_pi(4.5, ssd_typ, wifi) - 0.15 + relay, boost_loss(st_on), solar=800.0, alpha=0.9))
    cases.append(case("Same, cover printed white (absorptance 0.3)", tamb["field"], rise["field"] + 10, q_pi(4.5, ssd_typ, wifi) - 0.15 + relay, boost_loss(st_on), solar=800.0, alpha=0.3))
    frac = t["soc_fraction_of_pi"]
    for c_ in cases:
        p_pi = pi_load if "full load" in c_["case"] else 4.5
        c_["soc_low_profile"] = round(c_["Ti"] + frac * p_pi * t["heatsink_K_W"]["low_profile"], 1)
        c_["soc_bare"] = round(c_["Ti"] + frac * p_pi * t["heatsink_K_W"]["bare"], 1)
        c_["throttles"] = c_["soc_low_profile"] >= 80.0
        pad_r = 0.0005 / (1.0 * 0.0254 * 0.0508)                   # 0.5 mm pad, k 1 W/mK, under the 2 x 1 in case
        c_["boost_case"] = round(c_["Tp"] + (c_["q_plate"] - (gv5 if "GV-5" in c_["case"] else 0)) * pad_r, 1)
        c_["brick_over_45"] = c_["Ti"] > 45.0
    put("thermal_cases", cases, "two-node steady state (interior air, plate); SoC = air + 70 % of Pi power x heatsink resistance")
    # what it would take to hold the SoC at 75 C at full load in the field
    soc_floor = tamb["field"] + frac * pi_load * t["heatsink_K_W"]["low_profile"]
    put("field_full_load_soc_floor_C", round(soc_floor, 1), "SoC at full load if A's inside air stayed at 35 C (infinite walls): 35 + 0.7 x 9.8 W x 6 K/W")
    r_need = (80.0 - cases[3]["Ti"]) / (frac * pi_load)
    put("field_full_load_R_needed_K_W", round(r_need, 2), f"heatsink resistance that would hold the SoC under 80 C at full load with the typical field air temperature ({cases[3]['Ti']} C)")
    cap = 816 * 1.0 + 350 * 1.3 + 72 * 0.9 + 123 * 0.9          # J/K: brick, printed ASA, plate, Pi stack
    put("heat_capacity_J_K", round(cap, 0), "brick 816 g x 1.0 + ASA 350 g x 1.3 + plate 72 g x 0.9 + Pi stack 123 g x 0.9 (J/gK)")
    put("tau_min", round(cap / (Gw + t["g_top_W_K"] + Gp_in) / 60.0, 0), "thermal time constant of A's inside: heat capacity / total conductance")
    put("plate_tau_min", round((72 * 0.9 + 37.6 * 0.6) / (Gp_out + Gp_in) / 60.0, 0), "plate + boost alone (72 g Al, 38 g module)")
    return cases


# =====================================================================================================
def power():
    e = J["electrical"]
    sch = e["schedule"]
    pi = comp("Pi stack")["parts"]
    eta_b = comp("boost 12 to 24 V")["efficiency"]["at_12V8_est"]
    witty = pi[3]["efficiency_est"]
    rows = [
        ("Raspberry Pi 5 8 GB", "5 V via Witty Pi", pi[0]["power_W"]["idle"], pi[0]["power_W"]["load"], "Jeff Geerling (measured)"),
        ("Samsung 990 EVO Plus 2 TB", "5 V via Pi", 0.06, 3.0, "datasheet idle; on-Pi active ESTIMATE"),
        ("Witty Pi 5 HAT+ (quiescent)", "12.8 V", 0.04, 0.04, "UUGear manual (3 mA)"),
        ("AudioMoth (USB)", "5 V via Pi", 0.1, 0.15, "ESTIMATE"),
        ("USB WiFi adapter (camera link, optional)", "5 V via Pi", 0.8, 1.5, "ESTIMATE"),
        ("BME688", "3.3 V via Pi", 0.01, 0.06, "Bosch datasheet"),
        ("Relay 3 Click coil (only while Starlink is on)", "5 V via Pi", 0.4, 0.4, "MIKROE / Songle"),
        ("Starlink Mini", "24 V via boost", 32.5, 60.0, "Starlink spec: 25 to 40 W average, 60 W rated"),
        ("Boost RSDW60F-24 loss", "12.8 V", 32.5 / eta_b - 32.5, 60.0 / 0.88 - 60.0, "Mean Well 92 % at 24 V in; 90 % assumed at 12.8 V"),
        ("Boost, remote off", "12.8 V", 0.03, 0.03, "ESTIMATE"),
        ("GV-5-MOD (after TEDx)", "12.8 V", 0.002, 2.6, "Genasun spec (standby; loss at 65 W)"),
    ]
    put("power_table", [dict(item=a, rail=b, typ_W=round(c, 2), peak_W=round(d, 2), source=s) for a, b, c, d, s in rows], "per component")
    # schedule
    slots = 24 / sch["slot_every_h"]
    on_h = slots * sch["starlink_slot_min"] / 60 + sch["nightly_window_h"]
    put("starlink_on_h", on_h, f"{slots:.0f} slots x {sch['starlink_slot_min']} min + {sch['nightly_window_h']} h nightly window (worst case: no slot absorbed)")
    boot_h = (slots + 1) * sch["boot_overhead_min"] / 60
    put("starlink_boot_h", round(boot_h, 2), f"{slots + 1:.0f} power-ups x {sch['boot_overhead_min']} min to find satellites (start the dish {sch['boot_overhead_min']:.0f} min before each slot)")
    st = {"typ": 32.5, "high": 40.0}
    pi5_typ = 4.5 + 0.3 + 0.1 + 0.8                 # Pi average with bursts + SSD + AudioMoth + WiFi, at 5 V
    days = {}
    for k, p_st in st.items():
        e_st = (on_h + boot_h) * p_st / eta_b
        e_relay = (on_h + boot_h) * 0.4 / witty
        e_pi_on = 24 * pi5_typ / witty
        e_pi_sched = (on_h + boot_h + 2.0) * pi5_typ / witty + (24 - on_h - boot_h - 2.0) * 0.04   # Pi on for the windows + 2 h of work
        e_idle = (24 - on_h - boot_h) * 0.03 + 24 * 0.04
        days[k] = dict(starlink=round(e_st, 1), relay=round(e_relay, 1), pi_always_on=round(e_pi_on, 1), pi_scheduled=round(e_pi_sched, 1),
                       standby=round(e_idle, 1), total_always_on=round(e_st + e_relay + e_pi_on + e_idle, 1),
                       total_scheduled=round(e_st + e_relay + e_pi_sched + e_idle, 1))
    put("daily_Wh", days, f"Starlink {st} W average through the boost at {eta_b:.0%}; Pi side {pi5_typ:.1f} W at 5 V through the Witty Pi at {witty:.0%}")
    usable = 0.9
    bricks = {"prototype 84 Wh": 12.8 * 6.6, "field 97 Wh": 8 * 3.2 * 3.8}
    rt = []
    for bn, wh in bricks.items():
        for n_, lab in ((1, "A alone"), (3, "A + 2B"), (4, "A + 3B")):
            store = n_ * wh * usable
            for mode in ("total_always_on", "total_scheduled"):
                d = days["typ"][mode]
                rt.append(dict(brick=bn, set=lab, store_Wh=round(store, 0), mode=mode.replace("total_", ""), hours=round(store / d * 24, 1)))
    put("runtime_no_sun", rt, f"usable = {usable:.0%} of nameplate (PCM cut at 9.2 V, LVD 11 V on the GV-5 load output); typical Starlink 32.5 W")
    # solar harvest with the GV-5 (5 A cap)
    psh = 4.0
    harvest = min(65.0, 5.0 * 14.2) * psh * 0.85
    put("gv5_daily_harvest_Wh", round(harvest, 0), f"65 W panel (the GV-5's 4S limit), {psh} peak-sun hours (Salonga, open sky, ESTIMATE), 85 % for heat, dirt and tracking")
    put("energy_balance_Wh", dict(always_on=round(harvest - days["typ"]["total_always_on"], 0), scheduled=round(harvest - days["typ"]["total_scheduled"], 0)),
        "harvest minus daily use (typical)")
    # converters
    p5_peak = pi[0]["power_W"]["load"] + 3.0 + 0.15 + 1.5 + 0.4
    put("p5_peak_W", round(p5_peak, 1), "Pi full load + SSD active + AudioMoth + WiFi + relay coil")
    put("witty_margin", round(5.0 * 5.0 / p5_peak, 2), f"Witty Pi 5 A x 5 V = 25 W against {p5_peak:.1f} W")
    put("boost_margin", round(60.0 / 40.0, 2), "60 W rating against 40 W average; 60 W peak is at the rating, 125 to 210 % OLP covers start-up")
    put("boost_in_A_at_10V", round(60.0 / 0.88 / 10.0, 1), "60 W at 88 % from a 10 V battery")
    # wire drop and fuses
    rpm = {14: 8.28, 16: 13.2, 18: 20.9, 22: 52.9}            # mohm per m, copper at 20 C
    amp = {14: 32, 16: 22, 18: 16, 22: 7}                      # A, single wire in free air (chassis wiring tables)
    wires = []
    for c in e["circuits"]:
        d = c["i_peak_A"] * rpm[c["awg"]] / 1000 * c["len_mm"] / 1000 * 2
        wires.append(dict(**c, drop_V_peak=round(d, 3), drop_pct=round(d / 12.8 * 100, 2), ampacity_A=amp[c["awg"]],
                          fuse_ok=(c["fuse_A"] == 0 or c["fuse_A"] <= amp[c["awg"]]) and (c["fuse_A"] == 0 or c["fuse_A"] >= c["i_peak_A"])))
    put("wires", wires, "drop = I_peak x R/m x length x 2 (out and back); fuse <= wire ampacity and >= peak current")
    return days, rt


# =====================================================================================================
def mass_tipping(P):
    asa = J["masses_g"]["asa_g_cm3"] / 1000 * J["masses_g"]["printed_fill"]
    BO = RP.bought()
    dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    to_h = lambda c: np.array([c.x, c.y, -9.5 - c.z])  # noqa: E731
    ml = [("Starlink Mini", J["masses_g"]["starlink_mini"], to_h(dish.Center()), "A")]
    for n in ("a_shell", "a_cover", "adapter", "well_cover", "sensor_box", "stand_bar"):
        ml.append((n, P[n].Volume() * asa, to_h(P[n].Center()), "A"))
    ml.append(("heat_plate", P["heat_plate"].Volume() * J["masses_g"]["plate_density_g_cm3"] / 1000, to_h(P["heat_plate"].Center()), "A"))
    for n, key in (("brick_A", "A brick"), ("pi_stack", "Pi stack"), ("boost RSDW60F-24", "boost 12 to 24 V"), ("Relay 3 Click", "relay (Starlink on/off)"),
                   ("bus + fuses", "bus + fuses"), ("BME688 breakout", "BME688 sensor")):
        ml.append((n, comp(key)["mass_g"], to_h(BO[n][0].Center()), "A"))
    ml.append(("harness", J["masses_g"]["harness_and_fuses"] - comp("bus + fuses")["mass_g"], np.array([0.0, -100.0, L.D - 15.0]), "A"))
    ml.append(("Powerpoles in A", 2 * J["masses_g"]["powerpole_pair"], np.array([0.0, L.Y_TAIL + 30, L.D - 15.0]), "A"))
    for sx, side in ((1, "r"), (-1, "l")):
        ml.append((f"b_side_{side}", P[f"b_side_{side}"].Volume() * asa, to_h(P[f"b_side_{side}"].Center()), "B"))
        ml.append((f"b_side_{side}_lid", P[f"b_side_{side}_lid"].Volume() * asa, to_h(P[f"b_side_{side}_lid"].Center()), "B"))
        ml.append((f"brick_{side.upper()}", comp("A brick")["mass_g"], to_h(BO[f"brick_{side.upper()}"][0].Center()), "B"))
        ml.append((f"pack {side} fuse + Powerpole + foam", 40.0, to_h(BO[f"brick_{side.upper()}"][0].Center()), "B"))
    tot = {"Mini + A + 2B": ml, "Mini + A": [m for m in ml if m[3] == "A"]}
    out = {}
    for k, lst in tot.items():
        m = sum(x[1] for x in lst)
        cg = sum(x[1] * x[2] for x in lst) / m
        out[k] = dict(mass_g=round(m, 0), cg_h=[round(float(v), 1) for v in cg])
    put("mass_list_g", [(n, round(w, 0), grp) for n, w, _, grp in ml], "printed parts at ASA 1.07 g/cm3 x 65 % (4 walls, 15 % infill); bought parts from layout.json")
    put("mass_totals", out, "")
    # tipping on the stand, on a 10 deg slope in every direction
    k = L.STAND
    res = []
    for th_deg in L.KICK_TILTS:
        th = math.radians(th_deg)
        phi = k["phi"][th_deg]
        fy, fn = L.stand_pt(phi, k["reach"], k["v_mid"])
        s_of = lambda y, h: (y - L.Y_TAIL) * math.cos(th) + (h - L.D) * math.sin(th)  # noqa: E731
        z_of = lambda y, h: (L.D - h) * math.cos(th) + (y - L.Y_TAIL) * math.sin(th)  # noqa: E731
        s_foot = s_of(fy, L.D + fn)
        pw = 74.6
        for label, packs in (("Mini + A + 2B", True), ("Mini + A", False)):
            lst = tot[label]
            mtot = sum(x[1] for x in lst)
            # panel mass, at its centre
            pm = 111.3 * asa * 1000
            py, pn = L.stand_pt(phi, (k["reach"]) / 2, k["v_mid"])
            cg = (sum(x[1] * x[2] for x in lst) + pm * np.array([0.0, py, L.D + pn])) / (mtot + pm)
            xs, ss, H = cg[0], s_of(cg[1], cg[2]), z_of(cg[1], cg[2])
            xr = L.X_OUT if packs else L.A_X
            poly = [(-xr, 0.0), (xr, 0.0), (pw, s_foot), (-pw, s_foot)]
            shift = H * math.tan(math.radians(10.0))
            margins = {}
            names = ["backward (over the tail edge)", "side", "forward (over the panel foot)", "side"]
            for i in range(4):
                (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
                ex, ey = x2 - x1, y2 - y1
                ln = math.hypot(ex, ey)
                d = (ex * (ss - y1) - ey * (xs - x1)) / ln       # distance to the edge (polygon counter-clockwise), inside positive
                margins[names[i] if i != 3 else "side "] = d
            m_flat = min(margins.values())
            res.append(dict(tilt=th_deg, set=label, mass_kg=round((mtot + pm) / 1000, 2), cg_height_mm=round(float(H), 0),
                            cg_s_mm=round(float(ss), 0), foot_s_mm=round(s_foot, 0),
                            margin_flat_mm={kk.strip(): round(float(v), 0) for kk, v in margins.items()},
                            shift_10deg_mm=round(shift, 0),
                            margin_10deg_mm={kk.strip(): round(float(v - shift), 0) for kk, v in margins.items()},
                            stable_10deg=all(v - shift > 0 for v in margins.values())))
    put("tipping", res, "support polygon: tail edge (A + packs, or A alone) on the ground and the panel's rounded foot; a 10 deg slope moves the CG's ground projection by H tan 10 toward the downhill edge")
    # adapter key / nose load
    m_d = J["masses_g"]["starlink_mini"] / 1000
    loads = []
    for th_deg in list(L.KICK_TILTS) + [90.0]:
        th = math.radians(th_deg)
        loads.append(dict(tilt=th_deg, in_plane_N=round(m_d * G * math.sin(th), 1), normal_N=round(m_d * G * math.cos(th), 1)))
    put("adapter_loads", loads, "the dish's weight on A: the in-plane part (toward the tail when the dish's top edge is up) is taken by the v41 nose blocks on the port pocket's back wall; the normal part presses the dish onto A's top floor. 90 deg = hanging on a tree, top edge up")
    return out, res


# =====================================================================================================
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    P = {n: load(n) for n in ("a_shell", "a_cover", "adapter", "well_cover", "heat_plate", "sensor_box", "stand_bar", "stand_panel",
                              "b_side_r", "b_side_r_lid", "b_side_l", "b_side_l_lid")}
    rows, groups = volume_budget(P)
    layouts()
    thermal()
    power()
    mass_tipping(P)
    (OUT / "calc_numbers.json").write_text(json.dumps(N, indent=1, default=str))
    # compact tables
    t = ["# Rev10 calculation tables (generated)", ""]
    t.append("## Volume budget")
    t.append("| Zone | Kind | In cavity cm3 |\n|---|---|---|")
    t += [f"| {n} | {k} | {v} |" for n, k, v in rows]
    for kk in ("cavity_cm3", "components_cm3", "keepouts_cm3", "wiring_allowance_cm3", "wire_lanes_reserved_cm3", "needed_cm3", "packing_pct", "free_cm3"):
        t.append(f"- {kk}: **{N[kk]['value']}** ({N[kk]['how']})")
    t.append("\n## Thermal cases")
    t.append("| Case | Heat in air W | Heat on plate W | Air C | Plate C | SoC C (low-profile sink) | SoC C (bare) | Boost case C | Throttles | Brick over 45 C |\n|---|---|---|---|---|---|---|---|---|---|")
    for c in N["thermal_cases"]["value"]:
        t.append(f"| {c['case']} | {c['q_air']} | {c['q_plate']} | {c['Ti']} | {c['Tp']} | {c['soc_low_profile']} | {c['soc_bare']} | {c['boost_case']} | {'yes' if c['throttles'] else 'no'} | {'yes' if c['brick_over_45'] else 'no'} |")
    for kk in ("areas_m2", "U_wall_W_m2K", "wall_area_m2", "G_walls_W_K", "G_plate_out_W_K", "G_plate_rim_W_K", "G_plate_in_W_K", "field_full_load_soc_floor_C", "field_full_load_R_needed_K_W", "heat_capacity_J_K", "tau_min", "plate_tau_min"):
        t.append(f"- {kk}: **{N[kk]['value']}** ({N[kk]['how']})")
    t.append("\n## Power")
    t.append("| Item | Rail | Typical W | Peak W | Source |\n|---|---|---|---|---|")
    t += [f"| {r['item']} | {r['rail']} | {r['typ_W']} | {r['peak_W']} | {r['source']} |" for r in N["power_table"]["value"]]
    t.append(f"\nStarlink on {N['starlink_on_h']['value']} h + boot {N['starlink_boot_h']['value']} h a day.\n")
    t.append("| Daily Wh | Starlink | Relay | Pi always on | Pi scheduled | Standby | Total (Pi always on) | Total (Pi scheduled) |\n|---|---|---|---|---|---|---|---|")
    for k, d in N["daily_Wh"]["value"].items():
        t.append(f"| Starlink {k} | {d['starlink']} | {d['relay']} | {d['pi_always_on']} | {d['pi_scheduled']} | {d['standby']} | {d['total_always_on']} | {d['total_scheduled']} |")
    t.append("\n| Brick | Set | Usable Wh | Pi | Hours with no sun |\n|---|---|---|---|---|")
    t += [f"| {r['brick']} | {r['set']} | {r['store_Wh']} | {r['mode']} | {r['hours']} |" for r in N["runtime_no_sun"]["value"]]
    for kk in ("gv5_daily_harvest_Wh", "energy_balance_Wh", "p5_peak_W", "witty_margin", "boost_margin", "boost_in_A_at_10V"):
        t.append(f"- {kk}: **{N[kk]['value']}** ({N[kk]['how']})")
    t.append("\n| Circuit | Fuse A | AWG | Length mm | Peak A | Drop V | Drop % | Ampacity A | Fuse OK |\n|---|---|---|---|---|---|---|---|---|")
    t += [f"| {w['name']} | {w['fuse_A'] or 'none (converter limits)'} | {w['awg']} | {w['len_mm']} | {w['i_peak_A']} | {w['drop_V_peak']} | {w['drop_pct']} | {w['ampacity_A']} | {'yes' if w['fuse_ok'] else 'NO'} |" for w in N["wires"]["value"]]
    t.append("\n## Mass and tipping")
    t.append("| Part | g | Group |\n|---|---|---|")
    t += [f"| {n} | {w} | {g} |" for n, w, g in N["mass_list_g"]["value"]]
    t.append(f"\nTotals: {N['mass_totals']['value']}\n")
    t.append("| Tilt | Set | kg | CG height mm | Flat margins mm | 10 deg shift mm | Margins on 10 deg mm | Stable on 10 deg |\n|---|---|---|---|---|---|---|---|")
    for r in N["tipping"]["value"]:
        t.append(f"| {r['tilt']:.0f} | {r['set']} | {r['mass_kg']} | {r['cg_height_mm']} | {r['margin_flat_mm']} | {r['shift_10deg_mm']} | {r['margin_10deg_mm']} | {'yes' if r['stable_10deg'] else 'NO'} |")
    t.append("\n| Tilt | Dish weight in plane N | Normal N |\n|---|---|---|")
    t += [f"| {r['tilt']:.0f} | {r['in_plane_N']} | {r['normal_N']} |" for r in N["adapter_loads"]["value"]]
    t.append("\n## Layout options")
    for c in N["layouts"]["value"]:
        t.append(f"- **{c['name']}** ({c['total']}/25): fit {c['fit']} ({c['fit_note']}); heat {c['heat']}; CG {c['cg']}; cable {c['cable']}; assembly {c['assembly']}")
    (OUT / "calc_tables.md").write_text("\n".join(t) + "\n")
    print("\n".join(t))


if __name__ == "__main__":
    main()
