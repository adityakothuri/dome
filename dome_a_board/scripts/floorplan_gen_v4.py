#!/usr/bin/env python3
"""Round 15 (1 Dec 2026): arrangement V4 on the enclosure's audited outline "envelope v4" (state/placement/outline_V4r.json = the outline as drawn less the
PV plug relief; made by scripts/make_outline_v4.py), for the strict checker. Files only, no KiCad. One-sided, 4 layers, no boost, two battery inputs.

  .venv/bin/python scripts/floorplan_gen_v4.py 94 --place     # modules + posts + furniture, to out/tmp/r15
  .venv/bin/python scripts/floorplan_gen_v4.py 94 --tmp       # with buses, to out/tmp/r15
  .venv/bin/python scripts/floorplan_gen_v4.py 94             # state/placement/layout_V4_D94.json
  ... --asdrawn                                               # on outline_V4.json (no relief, posts where the file has them)

ONE hand-made arrangement, NOT an optimum, and NOT a passing one (PACKING.md Round 15). Positions are typed in Xb / Yb. No module is mirrored.
What G2 carried over: the hub's inner order (stage 1 right, stage 2 left, bank bar above them with its lane toward them, bar set 14.95 mm left of stage 1 so
that stage 1's bank node lands over the shunt's bank pad), both ports upright (bank feed in at the top, PORT+ out at the lower right corner), the charger
turned 180 along the top right, the Pi regulator turned 270 with its 5 V exit beside the harness header, the bus list (scripts/floorplan_gen_g2.buses).
What the outline forces to be different:
  lower stretch  all six plug headers side by side on Xb 73.5..147: Pi harness, battery 1, battery 2, Starlink, dock R, dock L (right to left)
  Starlink       conn_starlink_dir is 14.68 mm wide: with it the row is 79.16 mm on a 73.5 mm stretch. Placed here: conn_starlink_mf2 (6.70 mm: header + TVS),
                 the seven other kept parts as an AREA RESERVATION beside the switch (their buses are NOT drawn)
  hub            stages above the battery headers, 10 mm higher than in G2 (two battery leads have to jog in the strip between headers and stages)
  ports          port 1 raised over the dock R header; port 2 beside the dock L header at the band's left end, past the end of the plug stretch
  Pi             regulator right of the stretch beside the Pi header (the row above the headers is full)
  PV             header on the right leg's top edge (its pins lie 17 to 22 mm down in the leg), PV block behind it in the leg, charger PV end 38 mm up the band
  legs           right: PV header, PV block, always-on supply; left: MCU, service USB-C, port references
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import floorplan_gen as fg  # noqa: E402
import floorplan_gen_g2 as g2  # noqa: E402
import floorplan_pack as fp  # noqa: E402
import pack_checks5 as c5  # noqa: E402

MODS = fg.MODS
OUTLINE = "state/placement/outline_V4r.json"
OUTLINE_ASDRAWN = "state/placement/outline_V4.json"
WIDE = {"BATA": 5.25, "BATA2": 3.5, "VBAT_SYS": 6.5, "PV_POS": 9.0, "BAT_BANK_P1": 7.0, "BAT_BANK_P2": 7.0}      # strips longer than the plan's length target are drawn wider (same resistance)


class V4(g2.G2):
    def route(self, cid, net, layer, amps, frm, to, **kw):
        if cid == "SL_VIN":      # conn_starlink_mf2 has no link: the switch output ends on the header's + pin (its pads are SL_OUT, read as SL_VIN without the boost)
            to = dict(module="conn_starlink", net="SL_VIN")
        for e in (frm, to):
            if "module" in e and "net" in e and not self.pads(e["module"], e["net"], e.get("ref")):
                self.L["unrouted"].append(dict(id=cid, why="%s has no pad on %s%s (module variant of round 15)" % (e["module"], e["net"], (" at " + e["ref"]) if e.get("ref") else "")))
                return None
        if cid in WIDE and layer == "top" and not kw.get("width"):
            kw["width"] = WIDE[cid]
        return g2.G2.route(self, cid, net, layer, amps, frm, to, **kw)


def arrange(H, name=None, asdrawn=False):
    dropped = ["ui_env", "b13_spares", "conn_spare", "b12_boost_a", "conn_starlink", "conn_starlink_dir"]
    fp.scope_alias(dropped)
    g = V4(name or "V4_D%d%s" % (H, "_asdrawn" if asdrawn else ""), H, "outline %s (enclosure envelope v4%s), band 174 x %.0f mm, one-sided, no boost, two battery inputs; Starlink header = conn_starlink_mf2 + area reservation; strict checker" % (
        "V4" if asdrawn else "V4r", "" if asdrawn else ", less the PV plug relief", H), dropped=dropped, outline_file=OUTLINE_ASDRAWN if asdrawn else OUTLINE, W=174.0)
    g.boost, g.one = False, False
    g.L["one_sided"] = True
    g.L["variant"] = "V4"
    g.L["one_pack"] = False
    P = g.place
    st, br, ch = (MODS[k]["bounding_box"] for k in ("b03_in", "b03_bar", "b01_charger_a"))

    def edge_s(id, module, xb, instance=None, why=""):
        return P(id, module, xb, -MODS[module]["board_edge_y"], instance=instance, why=why)
    # ---------------- the lower plug stretch, right to left (1.0 mm between courtyards; 0.25 mm in from each end for the posts' keep-outs)
    x = 73.75
    row = {}
    for id_, mod, inst, why in (("conn_pi", "conn_pi", None, "Pi harness header at the right end of the stretch: the regulator stands right of it"),
                                ("conn_battery", "conn_battery", "1", "battery A1 header"), ("conn_battery2", "conn_battery", "2", "battery A2 header (PROVISIONAL J321)"),
                                ("conn_starlink", "conn_starlink_mf2", None, "Starlink header + TVS (conn_starlink_mf2, PROVISIONAL): conn_starlink_dir does not fit the stretch"),
                                ("conn_dockR", "conn_dock", "R", "dock R header under port 1's PORT+ end")):
        row[id_] = x
        edge_s(id_, mod, x, inst, why)
        x += MODS[mod]["bounding_box"]["w"] + 1.0
    g.row_spare = round(146.25 - 6.4 - x, 2)
    row["conn_dockR"] = x = 132.45
    g.L["modules"] = [m for m in g.L["modules"] if m["id"] != "conn_dockR"]
    del g.P["conn_dockR"]
    edge_s("conn_dockR", "conn_dock", x, "R", "dock R header under port 1's PORT+ end; the 2.3 mm left over on the stretch are between it and the Starlink header")
    edge_s("conn_dockL", "conn_dock", 139.85, "L", "dock L header at the left end of the stretch, 0.75 mm in (post at Xb 149.5); port 2 beside it")
    P("conn_pv", "conn_pv", -15.25, 0.5 - 25.25, 180, why="PV header on the right leg's top edge (Yb 0.5), plug pointing up; as far right as the leg allows (the overhang is only 10.5 mm deep, the footprint 25.25)")
    # ---------------- hub
    SY = 35.5
    BY = SY + st["h"] + 0.3
    X1 = 77.5
    P("in1", "b03_in", X1, SY, 180, instance="1", why="battery A1 input stage; its header is 23 mm to the left (the Pi header is under this stage)")
    P("in2", "b03_in", X1 + st["w"] + 0.3, SY, 180, instance="2", why="battery A2 input stage (PROVISIONAL); ends at the Starlink header's column")
    P("bar", "b03_bar", X1 + 14.95, BY, 180, why="bank bar above the stages, lane toward them, as G2")
    P("port1", "b04_port", 132.35, 27.0, 270, instance="1", why="port 1 upright, raised over the dock R header: PORT+ straight down onto its pin")
    P("port2", "b04_port", 151.05, 19.5, 270, instance="2", why="port 2 upright at the band's left end beside the dock L header")
    P("switch", "b12_switch", 123.0, BY + 0.7, 270, why="Starlink switch upright over the Starlink header's column: output at its lower end straight down onto the header, load bus in at its top end")
    # ---------------- right: charger, Pi regulator, PV
    CY = H - 8.0 - fp.EDGE - ch["h"]
    P("charger", "b01_charger_a", 0.8, CY, 180, why="charger along the top right under the hinge notch: PV in at its right end, output at its lower left corner")
    P("pi", "b10_pi_a", 46.3, 0.75, 270, why="Pi regulator right of the Pi harness header (turned 270): 5 V out of its upper left corner along the back of the header")
    P("pisig", "b11_pi_sig", 46.3, 27.3, why="Pi harness signal cluster above the Pi regulator")
    pvb = MODS["b02_pv"]["bounding_box"]
    P("pv", "b02_pv", -15.25, 0.5 - 25.25 - 4.5 - pvb["w"], 270, why="PV block directly behind the PV header in the right leg, as G2 (fuse and FET under the header's pins)")
    P("aon", "b07_aon", 0.9, -22.0, why="always-on 3.3 V in the right leg beside the PV header")
    P("coin", "ui_coin", 13.5, 0.75, 180, why="coin cell clip on the band's lower edge right of the Pi regulator, slide path above it up to the charger")
    # ---------------- left end and left leg
    P("mcu", "b08_mcu", 150.0, -52.4, why="MCU in the left leg (quiet: no power bus in the leg)")
    P("usb", "ui_usb", 148.0, -26.6, 90, why="service USB-C (vertical, lid off) above the MCU")
    P("shared", "b04_shared", 148.0, -12.0, why="port references at the top of the left leg under port 2")
    P("audiomoth", "ui_audiomoth", 142.7, 60.0, why="AudioMoth port at the left end above the two ports, 40 mm from where its lead comes up")
    P("button", "ui_button", 152.0, 73.2, 90, why="button header at the left end")
    P("sht", "b15_sht40", 179.5, 67.0, why="humidity sensor on the left strip's edge, above the vent")
    P("ts2", "b01_ts2", 63.0, H - 8.0, why="PROVISIONAL pack A2 comparator strip in the strip above the charger, between the notches")
    P("ntc1", "b03_ntc", 116.5, 26.0, 90, instance="1", why="pack A1 NTC header in the strip above the battery headers")
    P("ntc2", "b03_ntc", 146.6, 8.2, instance="2", why="pack A2 NTC header (PROVISIONAL J102) left of the dock L header")
    # the seven Starlink parts conn_starlink_mf2 does not hold: area only
    keep = [q for q in MODS["conn_starlink_dir"]["parts"] if q["ref"] not in ("J1201", "D1204")]
    a = sum(q["courtyard_w"] * q["courtyard_l"] for q in keep)
    w = 13.5
    hgt = math.ceil(a / 0.8 / w * 2) / 2.0
    g.reserve("sl_parts", (138.0, 73.3, 138.0 + w, 73.3 + hgt), None, "AREA ONLY: the seven Starlink parts conn_starlink_mf2 does not hold (%s; courtyards %.0f mm2 at 80 %% fill). Their copper is NOT drawn" % (", ".join(q["ref"] for q in keep), a))
    g.geo = dict(R=174.0 - 141.0 - 18.0, SY=SY, BY=BY, CY=CY, X1=X1)
    return g


def posts(g):
    """The enclosure's posts where the outline file has them (the checker holds each within 5 mm), plus ONE more for the 45 mm reach rule."""
    O = g.O
    for k, (x, y) in enumerate(O.d["screws_fixed"]):
        g.screw("S%d" % (k + 1), O.ev(x), O.ev(y), (O.ev(x), O.ev(y)), "enclosure post (outline file)")
    tp = g.parts("top")

    def free(x, y):
        return (O.rect_inside((x - 3.25, y - 3.25, x + 3.25, y + 3.25), 0.0) and not any(fp.pt_rect(x, y, q["r"]) < 3.35 for _, q in tp)
                and not any(fp.pt_rect(x, y, p.box) < 3.55 for p in g.P.values() if p.id != "charger")
                and not any(fp.pt_rect(x, y, (r["xb0"], r["yb0"], r["xb1"], r["yb1"])) < 3.3 for r in g.L["reserved"])
                and not any(fp.pt_rect(x, y, lb["r"]) < 7.1 for p in g.P.values() for lb in p.lids)
                and not any(fp.SLIDE in k_["what"] and fp.pt_rect(x, y, k_["r"]) < 3.35 for p in g.P.values() for k_ in p.keep))
    x, y = 107.0, 29.5
    assert free(x, y), "the extra post's place is not free"
    g.screw("X1", x, y, (x, y), "ADDED post, asked of the enclosure, in the strip between the battery headers and the stages, between the two battery leads: with the 13 posts alone the furthest board points are 49 to 60 mm from a post (limit %.0f)" % fp.SCREW_REACH)


def finish(g, place_only=False):
    posts(g)
    g.furniture()
    LB = g.O.d["lid_bosses"]
    g.L["bosses"] = [[g.O.ev(a), g.O.ev(b)] for a, b in LB["plain_bosses_xb"]]
    g.L["bosses_note"] = "the outline file's notches (the lid bosses stand where the board is cut away)"
    g.L["leads"] = []
    lp = g.O.d["lead_points"]
    for m, r in (("audiomoth", "J1401"), ("audiomoth", "J1402"), ("port2", "J432"), ("port1", "J402"), ("ntc1", "J101"), ("ntc2", "J102"), ("button", "J1701")):
        rule = c5.LEAD_RULES[r]
        if rule[1][0] == "point":
            st = [g.O.ev(v) for v in lp[r]]
        else:
            pc, qc = g.find(rule[1][1])
            st = [qc["cx"], pc.face[1]] if pc.out[0] == 0 else [pc.face[0], qc["cy"]]
        g.L["leads"].append(dict(module=m, ref=r, what=rule[0], start=[round(v, 2) for v in st]))
    if not place_only:
        g2.buses(g)
    return g


def main():
    a = sys.argv[1:]
    H = float(a[0])
    place_only = "--place" in a
    folder = os.path.join(fg.ROOT, "out", "tmp", "r15") if (place_only or "--tmp" in a) else None
    g = finish(arrange(H, a[a.index("--name") + 1] if "--name" in a else None, "--asdrawn" in a), place_only)
    f = g.save(folder)
    for u in g.L["unrouted"]:
        print("UNROUTED %s: %s" % (u["id"], u["why"]))
    for n in g.L["notes"]:
        print("NOTE: %s" % n)
    print("row spare %.2f mm; wrote %s" % (g.row_spare, os.path.relpath(f, fg.ROOT)))
    return f


if __name__ == "__main__":
    main()
