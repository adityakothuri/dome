#!/usr/bin/env python3
"""Round 8 (30 Nov 2026): arrangement on outline U2 (state/placement/outline_U2.json: PV and dock L headers on the leg overhangs, plug pointing up).
  .venv/bin/python scripts/floorplan_gen_u2.py 81 --place     # modules, screws, furniture only, to out/tmp/r8
  .venv/bin/python scripts/floorplan_gen_u2.py 81             # with buses: state/placement/layout_U2_min.json
One hand-made arrangement, NOT an optimum. Dock R lead is SOLDERED at port 1 (PV + dock R do not fit side by side on the 16 mm overhang)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_u1 as u1  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_U2.json"


def arrange(H, under=True):
    g = fg.Gen("U2_min", H, "outline U2 (plugs on the leg overhangs), band depth %.0f mm, reduced scope, dock R soldered" % H, dropped=["ui_env", "b13_spares", "conn_spare"], outline_file=OUTLINE)
    g.boss_want = (42.5, 122.5)
    T = g.T
    g.L["variant"] = "U2"
    st, ch = MODS["b03_in"]["bounding_box"], MODS["b01_charger_a"]["bounding_box"]
    P = g.place
    # ---- right leg: PV header on the overhang, PV protection beside it, Pi regulator below
    P("conn_pv", "conn_pv", -15.25, -25.25, rot=180, why="PV header on the right leg's top edge where it overhangs the band, plug pointing up into the bay")
    P("pv", "b02_pv", 0.5, -20.0, rot=180, why="PV protection on the right leg beside the PV header: inputs face the header, protected PV leaves left and goes up the neck to the charger")
    P("pi", "b10_pi_a", -3.85, -57.6, rot=270, why="Pi regulator at the foot of the right leg: +5V_PI up the leg's inner edge to the Pi harness header")
    P("pisig", "b11_pi_sig", -15.2, -57.6, rot=90, why="Pi harness signal cluster beside the Pi regulator")
    P("charger", "b01_charger_a", 0.8, T - ch["h"], rot=180, why="charger across the top right of the band: PV in at its right end from the neck, output at its lower left corner")
    # ---- lower plug stretch
    P("conn_pi", "conn_pi", 27.0, 4.5, why="Pi harness header at the right end of the lower stretch: clear of the Pi post; its pins stand over the right rail band")
    P("conn_starlink", "conn_starlink", 54.16, 0.0, why="Starlink header")
    P("conn_battery", "conn_battery", 76.9, 3.0, instance="1", why="battery A1 header")
    P("conn_battery2", "conn_battery", 88.16, 3.0, instance="2", why="battery A2 header (PROVISIONAL J321)")
    # ---- hub: stages over the headers; the bank bar BESIDE them (not above), turned so that its lane is level with the stage tops
    HX, SY = 78.7, 29.4
    P("in1", "b03_in", HX, SY, rot=180, instance="1", why="battery A1 input stage above its header")
    P("in2", "b03_in", HX + st["w"] + 0.3, SY, rot=180, instance="2", why="battery A2 input stage (PROVISIONAL)")
    bx = HX + 2 * st["w"] + 0.6
    P("bar", "b03_bar", bx, SY + st["h"] - MODS["b03_bar"]["bounding_box"]["h"], why="bank bar left of the stages, lane along its top edge level with the stage tops: takes 18.6 mm off the hub's stack. Cost: the charger output runs about 95 mm to the shunt")
    P("ntc1", "b03_ntc", 109.2, 19.5, instance="1", why="pack A1 NTC header")
    P("ntc2", "b03_ntc", 116.4, 19.5, instance="2", why="pack A2 NTC header (PROVISIONAL J102)")
    P("port1", "b04_port", 99.5, 0.8, instance="1", why="port 1 on the lower edge left of the battery headers; dock R lead soldered to pads at its PORT+ end")
    P("port2", "b04_port", 133.0, 0.9, rot=180, instance="2", why="port 2 beside it, PORT+ end toward the left leg and the dock L header")
    P("switch", "b12_switch", 129.0, 19.6, rot=180, why="Starlink input switch under the bank bar's load exit")
    # ---- left leg: dock L header on the overhang, boost upright
    P("conn_dockL", "conn_dock", 182.85, -25.25, rot=180, instance="L", why="dock L header on the left leg's top edge where it overhangs the band, plug pointing up")
    P("boost", "b12_boost_a", 147.85, -59.15, rot=270, why="30 V boost upright on the left leg: input at its top end under the switch")
    P("audiomoth", "ui_audiomoth", 160.3, 20.0, rot=90, why="AudioMoth port at the left end")
    P("button", "ui_button", 161.2, 50.8, why="button header at the left end")
    P("sht", "b15_sht40", 169.6, min(68.0, T - 2.1), why="humidity sensor on the left short edge")
    P("shared", "b04_shared", 125.0, 55.4, why="port references above the bank bar")
    P("ts2", "b01_ts2", 54.5, 21.2, why="PROVISIONAL pack A2 comparator strip above the stages")
    P("aon", "b07_aon", 125.0, 64.3, why="always-on 3.3 V above the port references")
    P("usb", "ui_usb", 28.0, 21.2, rot=90, why="service USB-C under the charger behind the Pi harness header")
    P("coin", "ui_coin", 99.5, 62.6, rot=90, why="coin cell clip above the stages, turned: its 20 mm slide path runs along the board beside it")
    if under:
        P("mcu", "b08_mcu", -15.25, -59.2, rot=90, side="bottom", why="MCU UNDER the right leg, upright along its outer edge (10 mm clear there; 2.2 mm tall)")
        g.tp_box = (16.5, -27.5, 22.25, -10.0)
    else:
        P("mcu", "b08_mcu", 125.0, 64.3, why="MCU on top above the port references")
    return g


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r8") if (place_only or "--tmp" in a) else None
    g = u1.finish(arrange(H, under="--top" not in a), "ii", place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("wrote", os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
