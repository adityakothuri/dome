#!/usr/bin/env python3
"""Round 16b (1 Dec 2026): arrangement V5 on state/placement/outline_V5.json (envelope v4 + CAD_SYNC exchange 64), coordinator's decisions of round 16b.
  .venv/bin/python scripts/floorplan_gen_v5.py 94 [--place] [--tmp]
ONE hand-made arrangement, NOT an optimum. G2's hub on the lower stretch (dock R, port 1, battery 1, battery 2, Starlink group, dock L, port 2), the Pi
harness header on the left leg's inner edge with the regulator across the leg's top, PV header and PV block in the right leg, ui_audiomoth in the right leg,
quiet blocks under the charger. Posts, furniture and the bus list come from floorplan_gen_v4 / floorplan_gen_g2. No module is mirrored."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_g2 as g2  # noqa: E402
import floorplan_gen_v4 as v4g  # noqa: E402
import floorplan_pack as fp  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_V5.json"
WIDE = {"VBAT_SYS": 4.0, "PV_POS": 9.0, "BAT_BANK_P1": 7.0, "BAT_BANK_P2": 6.5, "VLOAD_PI": 2.0}      # strips longer than the plan's length target: wider (same resistance); VBAT_SYS has only a 5 mm gap beside port 1


class V5(g2.G2):
    def route(self, cid, net, layer, amps, frm, to, **kw):
        if cid in WIDE and layer == "top":
            kw["width"] = WIDE[cid]
        return g2.G2.route(self, cid, net, layer, amps, frm, to, **kw)


def arrange(H, name=None):
    dropped = ["ui_env", "b13_spares", "conn_spare", "b12_boost_a", "conn_starlink", "conn_starlink_mf2"]
    fp.scope_alias(dropped)
    g = V5(name or "V5_D%d" % H, H, "outline V5 (envelope v4 + exchange 64), band 174 x %.0f mm, one-sided, no boost, two battery inputs; Pi harness header on the left leg; strict checker" % H,
           dropped=dropped, outline_file=OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L.update(one_sided=True, variant="V5", one_pack=False)
    P = g.place
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))
    es = lambda id, module, xb, instance=None, why="": P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    SY, X1 = 36.3, 98.9
    BY = SY + st["h"] + 0.3
    # lower stretch, right to left
    es("conn_dockR", "conn_dock", 73.5, "R", "dock R header at the right end of the stretch, port 1 beside it")
    P("port1", "b04_port", 80.2, 19.5, 270, instance="1", why="port 1 upright beside the dock R header, as G2")
    es("conn_battery", "conn_battery", X1, "1", "battery A1 header, stage 1 directly behind it")
    es("conn_battery2", "conn_battery", X1 + 11.26, "2", "battery A2 header (PROVISIONAL J321)")
    es("conn_starlink", "conn_starlink_dir", 121.42, None, "Starlink header group (PROVISIONAL) between battery 2 and dock L; its link is reached along the strip above it and up between stage 2 and port 2")
    es("conn_dockL", "conn_dock", 140.6, "L", "dock L header at the left end of the stretch, port 2 beside it")
    P("port2", "b04_port", 148.0, 19.5, 270, instance="2", why="port 2 upright beside the dock L header, as G2")
    P("in1", "b03_in", X1, SY, 180, instance="1", why="battery A1 input stage behind its header; 7 mm higher than in G2: the Starlink group is 32.95 mm deep")
    P("in2", "b03_in", X1 + st["w"] + 0.3, SY, 180, instance="2", why="battery A2 input stage (PROVISIONAL)")
    P("bar", "b03_bar", X1 + 14.95, BY, 180, why="bank bar above the stages, as G2")
    P("switch", "b12_switch", 153.0, 52.5, 270, why="Starlink switch upright above port 2, left of port 2's bank feed; its output is 13 mm from the gap between stage 2 and port 2")
    # left leg: Pi
    P("conn_pi", "conn_pi", 151.5, -51.5, 90, why="Pi harness header on the left leg's inner edge, plug toward -Xb (round 16b decision 1)")
    P("pi", "b10_pi_a", 148.0, -25.0, why="Pi regulator across the leg's top above the header: 5 V out of its lower left corner down behind the header onto its +5 V pins")
    P("pisig", "b11_pi_sig", 178.5, -52.0, 90, why="Pi harness signal cluster behind the header in the leg")
    # right: charger, PV, quiet blocks
    CY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a", 0.8, CY, 180, why="charger along the top right: PV in at its right end; its output corner is 5 mm from port 1")
    P("conn_pv", "conn_pv", -15.25, 0.5 - 25.25, 180, why="PV header on the right leg's top edge, plug pointing up (exchange 64 C)")
    pvb = MODS["b02_pv"]["bounding_box"]
    P("pv", "b02_pv", -15.25, 0.5 - 25.25 - 4.5 - pvb["w"], 270, why="PV block directly behind the PV header, as G2")
    P("audiomoth", "ui_audiomoth", 152.0, 2.6, why="AudioMoth port at the left end between the Pi regulator and port 2, reaching onto the left strip (exchange 66): 19 mm from the socket's lead, 21 mm from where the Pi-USB cable comes up")
    P("aon", "b07_aon", 9.1, -28.0, 270, why="always-on supply in the right leg beside the PV header")
    P("usb", "ui_usb", 10.0, -53.0, why="service USB-C (vertical, lid off) in the right leg under the always-on supply")
    P("mcu", "b08_mcu", 43.0, 0.75, why="MCU under the charger, right of the dock R header")
    P("shared", "b04_shared", 41.8, 26.3, why="port references above the MCU")
    P("ts2", "b01_ts2", 35.0, 19.5, 90, why="PROVISIONAL pack A2 comparator strip beside the MCU")
    P("ntc1", "b03_ntc", 81.5, 1.0, instance="1", why="pack A1 NTC header on the lower edge under port 1")
    P("ntc2", "b03_ntc", 89.5, 1.0, instance="2", why="pack A2 NTC header (PROVISIONAL J102) beside it")
    P("coin", "ui_coin", 12.0, 0.75, 180, why="coin cell clip on the lower edge under the charger, slide path above it up to the charger")
    P("button", "ui_button", 168.2, 53.0, why="button header at the left end, half on the left strip, 10 mm from the button's leads")
    P("sht", "b15_sht40", 179.5, 41.0, why="humidity sensor on the left strip's edge below the vent")
    g.row_spare = 0.0
    g.geo = dict(R=174.0 - 84.6 - 18.0, SY=SY, BY=BY, CY=CY, X1=X1)
    return g


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r16") if (place_only or "--tmp" in a) else None
    g = v4g.finish(arrange(H), place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("wrote %s" % os.path.relpath(f, fg.ROOT))


if __name__ == "__main__":
    main()
