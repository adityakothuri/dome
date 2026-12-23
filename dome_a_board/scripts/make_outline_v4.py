#!/usr/bin/env python3
"""Round 15 (1 Dec 2026): state/placement/outline_V4.json and outline_V4r.json, GENERATED from the enclosure's audited envelope
(dome_cad/v2/pcb_envelope/board_envelope_v4.json, read only). No number of the outline is typed here: edges, posts and the stand-ins are read from
the file. What is typed is flagged in the output's `typed` key with its source.

  .venv/bin/python scripts/make_outline_v4.py [path to board_envelope_v4.json]

D (band depth) is left open: every Yb equal to the file's top edge becomes "D", every Yb 8 below it "D-8" (notch floors), the top posts "D-3.5", the
corner posts "D-14" (enclosure, 1 Dec: these move with D; legs, overhang, side strips, lower posts and wall ports do not). Valid D 84..98.
outline_V4.json  = the outline exactly as drawn.
outline_V4r.json = the same less one RELIEF: the right strip starts at Yb 24.0 instead of 0.5 (Xb -10..0), so that the PV plug's room in front of
                   the overhang's top edge is not board (the strict checker's `stretch` rule). A board smaller than the envelope, never larger.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = sys.argv[1] if len(sys.argv) > 1 else "/Users/sandhyakothuri/dome/dome_cad/v2/pcb_envelope/board_envelope_v4.json"
POST_MOVES = {      # V4r only: posts the round-15 arrangement asks the enclosure to move (file position -> new position, why). More than the checker's 5 mm.
    (70.5, 4.5): ((41.6, 4.5), "the Pi regulator stands beside the Pi harness header at the right end of the plug stretch (Xb 46.3..73.4); the post goes to the free 8.8 mm of lower edge right of it"),
    (3.5, "D-14"): ((-5.0, 64.5), "the charger's PV end (87 V pads, test point TP101) lies under this corner post at any D; the post goes 9 mm right onto the right strip beside it (under the MC4 pins' level: head 2.0 mm, pins from 3.4)"),
    (170.5, 22.0): ((170.5, 12.0), "port 2 stands upright beside the dock L header (Xb 151.05..169.45, Yb 19.5..52.15); 10 mm down the post clears it"),
}
RELIEF_Y = 24.0      # typed: 0.5 (overhang top edge, from the file) + 23.4 (connectors.md section 13, Mini-Fit plug room) = 23.9, rounded up


def loop(edges):
    """Chain the unordered edges into one closed polygon."""
    es = [((a, b), (c, d)) for a, b, c, d in edges]
    cur = es.pop(0)
    pts = [cur[0], cur[1]]
    while es:
        k = next(i for i, e in enumerate(es) if e[0] == pts[-1] or e[1] == pts[-1])
        e = es.pop(k)
        pts.append(e[1] if e[0] == pts[-1] else e[0])
    assert pts[0] == pts[-1], "outline edges do not close"
    return pts[:-1]


def rects(edges):
    """Disjoint rectangles of the rectilinear polygon: slabs between consecutive Yb values, merged upward where the Xb interval repeats."""
    ys = sorted({e[1] for e in edges} | {e[3] for e in edges})
    vert = [(e[0], min(e[1], e[3]), max(e[1], e[3])) for e in edges if e[0] == e[2]]
    out = []
    for ya, yb in zip(ys, ys[1:]):
        ym = (ya + yb) / 2
        xs = sorted(x for x, lo, hi in vert if lo < ym < hi)
        assert len(xs) % 2 == 0
        for a, b in zip(xs[0::2], xs[1::2]):
            m = next((r for r in out if r[0] == a and r[2] == b and r[3] == ya), None)
            if m:
                m[3] = yb
            else:
                out.append([a, ya, b, yb])
    return out


def main():
    E = json.load(open(ENV))
    edges = [list(e) for e in E["board"]["outline_edges_xb_yb"]]
    D0 = E["board"]["bbox_yb"][1]
    notch = sorted({e[1] for e in edges if e[1] == e[3] and D0 - 20 < e[1] < D0})
    assert len(notch) == 1, notch
    N0 = notch[0]

    def tok(y):
        return "D" if y == D0 else ("D-%g" % (D0 - N0) if y == N0 else y)
    posts = [(p["xb"], p["yb"]) for p in E["screw_posts"]]
    moving = sorted({y for x, y in posts if y > 70.0})      # enclosure, 1 Dec: the three top posts and the two corner posts move with D
    ptok = lambda y: ("D-%g" % (D0 - y)) if y in moving else y
    over = E["over_board_in_part_room"]
    pick = lambda name: [o for o in over if o["what"] == name]
    plugs = sorted(pick("ref_cab_plugs_lower_edge"), key=lambda o: o["xb"][0])
    small = sorted(pick("ref_cab_board_small_headers"), key=lambda o: o["yb"][0])
    mc4 = pick("ref_mc4neg_mc4_pin") + pick("ref_mc4pos_mc4_pin")
    btn = pick("ref_button_btn_leads")[0]
    usb = next(u for u in E["under_board_within_3p5"] if u["what"] == "ref_m8_usb_strain")
    top_n = sorted([e[0], e[2]] for e in edges if e[1] == e[3] == N0)                       # notch floors: Xb spans
    top_n = [[min(a), max(a)] for a in top_n]
    ends = [n for n in top_n if n[0] == 0.0 or n[1] == 174.0]
    plain = [n for n in top_n if n not in ends]
    for relief in (False, True):
        ed = [list(e) for e in edges]
        if relief:
            # the strip's lower part (Xb -10..0, Yb 0.5..RELIEF_Y) is left off the board
            k = next(i for i, e in enumerate(ed) if e[0] == e[2] == -10.0 and min(e[1], e[3]) == 0.5)
            top = max(ed[k][1], ed[k][3])
            ed[k] = [-10.0, RELIEF_Y, -10.0, top]
            k = next(i for i, e in enumerate(ed) if e[1] == e[3] == 0.5 and max(e[0], e[2]) == -10.0)
            ed[k] = [min(ed[k][0], ed[k][2]), 0.5, 0.0, 0.5]
            ed += [[0.0, 0.5, 0.0, RELIEF_Y], [0.0, RELIEF_Y, -10.0, RELIEF_Y]]
        R = rects(ed)
        area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in R)
        if not relief:
            assert abs(area - E["board"]["area_mm2"]) < 1.0, (area, E["board"]["area_mm2"])
        nedge = [e for e in ed if e[1] == e[3] == 0.5 and min(e[0], e[2]) < -10.0][0]
        d = {
            "name": "V4r" if relief else "V4",
            "status": "Round 15 (1 Dec 2026): GENERATED by scripts/make_outline_v4.py from dome_cad/v2/pcb_envelope/board_envelope_v4.json (%s). %s" % (
                E["status"], "As drawn LESS one relief: right strip starts at Yb %.1f (Xb -10..0), see `relief`." % RELIEF_Y if relief else "The outline exactly as drawn."),
            "frame": E["frame"],
            "source": ENV,
            "D_range": [84, 98],
            "D_note": "enclosure session, 1 Dec 2026: FIXED from the lower edge: legs, PV overhang, both side strips (top Yb 70, left gap Yb 22..39.5), posts at Yb 22, 4.5 and -56.5, every wall port. MOVE with D: top edge, notches (Yb D-8..D, same Xb spans), three top posts (Yb D-3.5), two corner posts (Yb D-14). Valid D 84 to 98",
            "area_at_D%g_mm2" % D0: round(area, 1),
            "rules": {"one_sided": True, "layers": 4, "boost": False, "battery_inputs": 2, "clear_above_mm": 15.5, "room_over": E["board"]["room_over"], "room_under": E["board"]["room_under"],
                      "under": "nothing fitted under the board", "envelope_rules": E["rules"]},
            "rects": [[r[0], tok(r[1]), r[2], tok(r[3])] for r in R],
            "band": [0, 0, 174, "D"],
            "polygon": [[x, tok(y)] for x, y in loop(ed)],
            "envelope": "none",
            "envelope_note": "none of the 174 mm envelope's typed features exists here (no rail bands, no tunnel, no lead zone): 3.5 mm clear under the board except on the posts. vent and lead_points are declared below",
            "plug_edges": [
                {"id": "band lower edge over the Pi", "side": "S", "at": 0, "from": 73.5, "to": 147.0, "room": 29.6,
                 "note": "typed from the file's rule text ('face -Yb between Xb 73.5 and 147'). room: the stand-in plugs' wires leave 11.6 mm (Pi plug) / 13.1 mm (Mini-Fit) past the edge (dome_cad/v2/scripts/kit_refs.py: ye = yl + set-back - 16.6) and the audit pulled them back 18 mm more with nothing hit (plug_travel.checked_mm): 11.6 + 18 = 29.6"},
                {"id": "PV overhang top edge", "side": "N", "at": 0.5, "from": min(nedge[0], nedge[2]), "to": max(nedge[0], nedge[2]), "room": 23.4, "allow": ["conn_pv"],
                 "note": "edge read from the outline; room: the PV plug stand-in stands on Yb 0.5..20 and its wires bend to Yb 24 (kit_refs.py); 23.4 = connectors.md, to be CONFIRMED by the enclosure (23.9 from the edge)"}],
            "screws_fixed": [[x, ptok(y)] for x, y in posts],
            "screws_note": "the 13 posts of the file (screw_posts). The checker lets each stand up to 5 mm off (floorplan_pack.SCREW_MOVE) and allows ONE extra post; a post moved further must be changed HERE with the reason (the enclosure's rule: 'positions can move if the layout needs it')",
            "screw_moves": [],
            "lid_bosses": {"plain_bosses_xb": plain, "hinge_blocks_xb": ends, "depth": D0 - N0,
                           "note": "the Xb spans of the top-edge notches, read from the outline (the notch is the boss plus 1.0 mm each side): the board is cut away there, so nothing of ours can stand under a boss"},
            "lead_points": {"J1401": [usb["xb"][1], round(sum(usb["yb"]) / 2, 2)], "J1701": [btn["xb"][1], round(sum(btn["yb"]) / 2, 2)], "J1402": [73.5, -6.4]},
            "lead_points_note": "J1401: where the AudioMoth lead comes up in the left strip's gap (centre of ref_m8_usb_strain's Yb span at the band's edge). J1701: the button's leads at the left strip's edge (ref_button_btn_leads). J1402 (Pi-USB cable): NOT in the v4 file; TYPED from state/placement/outline_U4.json `neighbours` 'Pi socket block' (Xb 52..73.5, Yb -25..-6.4, exchange 57), its corner nearest the band: the GENEROUS reading (the plug enters that block from Xb below 52), an ASSUMPTION to be answered by the enclosure",
            "vent": [btn["xb"][1], 51.0],
            "vent_note": "left wall; Yb TYPED from dome_cad/v2/scripts/kit.py PORT_L (variant V: vent y -3.5, + 54.5 = 51.0); Xb = the left strip's edge. Not in the v4 file",
            "height_limits": [{"rect": [mc4[0]["xb"][0], min(m["yb"][0] for m in mc4), mc4[0]["xb"][1], max(m["yb"][1] for m in mc4)], "max_h": 3.0, "what": "under the MC4 pins (from 3.4 mm above the board)"},
                              {"rect": [btn["xb"][0], btn["yb"][0], btn["xb"][1], btn["yb"][1]], "max_h": 3.0, "what": "under the button's leads (from 3.4 mm above the board)"}],
            "height_limits_note": "read from over_board_in_part_room (the two fixed things besides the screw heads); tested by pack_checks6.check_heights (round 15)",
            "stand_ins": {"lower_edge_plugs_xb": [o["xb"] for o in plugs], "small_headers": [[o["xb"], o["yb"]] for o in small], "pv_plug": pick("ref_cab_plug_pv")[0],
                          "note": "the enclosure's stand-ins; they move with the headers the board side places"},
            "under_tail": {"safe_mm": 2.0, "at_usb_strain": {"rect": [usb["xb"][0], usb["yb"][0], usb["xb"][1], usb["yb"][1]], "gap": usb["gap_under_board"]}},
            "dock_cable": json.load(open(os.path.join(ROOT, "state", "placement", "outline_U4.json")))["dock_cable"],
            "dock_cable_note": "copied from outline_U4.json (exchange 56); the v4 file does not restate the cable lengths",
            "neighbours": [],
            "neighbours_note": "the v4 file lists nothing in front of the lower edge within the plug travel (plug_travel.blocked_by is empty). NOT entered: the Pi's 17 x 17 heat post (on the lid; outline_U4.json has it at Xb 100..117, Yb -38..-23, not restated in v4)",
            "typed": ["plug stretch 73.5..147 (rule text of the file)", "RELIEF_Y %.1f" % RELIEF_Y, "J1402 arrival point", "vent Yb 51.0", "D_range 84..98 (enclosure, 1 Dec)"],
        }
        if relief:
            d["screws_fixed"] = [list(POST_MOVES[(x, ptok(y))][0]) if (x, ptok(y)) in POST_MOVES else [x, ptok(y)] for x, y in posts]
            d["screw_moves"] = [{"from": list(k), "to": list(v[0]), "why": v[1]} for k, v in POST_MOVES.items()]
            d["relief"] = {"rect": [-10.0, 0.5, 0.0, RELIEF_Y], "area_mm2": round(10.0 * (RELIEF_Y - 0.5), 1),
                           "why": "the PV header (conn_pv, courtyard 14.81 mm) is wider than the overhang's 12 mm top edge (Xb -22..-10): the enclosure's own PV plug stand-in stands over the strip at Xb -10..-7.4. The strict `stretch` rule wants the plug room free of board, so the strip starts above the plug room"}
            d["plug_edges"][1]["to"] = 0.0
        f = os.path.join(ROOT, "state", "placement", "outline_%s.json" % d["name"])
        json.dump(d, open(f, "w"), indent=1)
        print("wrote %s: %d rectangles, %.1f mm2 at D = %g" % (os.path.relpath(f, ROOT), len(R), area, D0))


if __name__ == "__main__":
    main()
