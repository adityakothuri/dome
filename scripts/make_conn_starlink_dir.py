#!/usr/bin/env python3
"""Round 13 (30 Nov 2026): PROVISIONAL Starlink header GROUP for the direct-from-battery path (DECISIONS D-022; state/calcs/starlink_direct.md
section 1 and section 4 recommendation G), written as state/placement/modules/conn_starlink_dir.json (variant 'dir' of the group 'conn_starlink').

  .venv/bin/python scripts/make_conn_starlink_dir.py

NOT built by state/placement/build_modules.py: the intent (B12_starlink.yaml) still describes the boost, and the intent is not edited. Every SIZE and
every PAD is COPIED from a part record of an existing module file (nothing typed from memory):
  J1201  header      = J401 of conn_dock.json (Molex 39-30-1020, Mini-Fit Jr 2 circuit right-angle; set-back 3.5, plug room 23.4)
  D1204  TVS         = D1204 of conn_starlink.json (SMC; value changes to SMDJ16A, same package: starlink_direct.md section 6.2)
and the seven parts starlink_direct.md section 1 KEEPS, which stood in the boost module. Their references are in the intent inside the boost's nets, so
here they carry PROVISIONAL references (flagged in the module's `provisional` list, printed by scripts/cluster_check.py on every run):
  JP1221 = JP1201 as a TWO-pad link (record of JP1002, CSS2H-2512R-1L00F): pad 1 SL_VIN (switch side), pad 2 SL_OUT (header side)
  C1241  = C1209 (4.7 uF 100 V 1210), the one ceramic kept on SL_OUT at the header
  D1223  = D1203 (BAT54H clamp on SL_VOUT_SENSE);  R1246 / R1247 = R1226 / R1227 (sense divider, now from SL_OUT)
  TP1221 = TP1201 (test point SL_VIN);  TP1222 = TP1202 (dummy-load pad pair, on SL_VIN, the switch side of the link)
D1201 (SS54) stays in b12_switch on SL_VIN: section 1 moves it to SL_OUT at J1201, which is the same copper once the link is fitted; NOT moved here.
Arrangement (header at rot 0, plug leaving toward -y): the TVS upright beside the header's pin rows, the small parts under it beside the header body,
the link upright behind the header with its header-side pad over the + pin. A declared lane (keep-out 'LANE ...') carries SL_OUT from the link to the pin.
"""
import copy
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "state", "placement", "modules")
SRC = "state/calcs/starlink_direct.md section 1 (PROPOSAL, not applied in the intent): part KEPT without the boost"


def rot(x, y, r):
    for _ in range((r % 360) // 90):
        x, y = -y, x
    return x, y


def take(mod, ref, new, x, y, r, nets, why):
    """Copy part record `ref` of module file `mod`, set at (x, y) turned r, pads re-seated; nets = {pad number: net}."""
    p = copy.deepcopy(next(q for q in json.load(open(os.path.join(MD, mod + ".json")))["parts"] if q["ref"] == ref))
    pads = []
    for d in p["pads"]:
        dx, dy = rot(d["x"] - p["x"], d["y"] - p["y"], 360 - p["rot"])
        w, h = (d["w"], d["h"]) if p["rot"] % 180 == 0 else (d["h"], d["w"])
        ex, ey = rot(dx, dy, r)
        ww, hh = (w, h) if r % 180 == 0 else (h, w)
        pads.append(dict(n=d["n"], net=nets.get(d["n"], d["net"]), x=round(x + ex, 3), y=round(y + ey, 3), w=round(ww, 3), h=round(hh, 3), th=d["th"]))
    p.update(ref=new, x=round(x, 3), y=round(y, 3), rot=r, pads=pads, why=why, role=why[:90])
    return p


def cy(p):
    return (p["courtyard_l"], p["courtyard_w"]) if p["rot"] % 180 else (p["courtyard_w"], p["courtyard_l"])


def main():
    dock = json.load(open(os.path.join(MD, "conn_dock.json")))
    parts, prov = [], []

    def add(mod, ref, new, x, y, r, nets, why, like=None):
        p = take(mod, ref, new, x, y, r, nets, why)
        parts.append(p)
        if like:
            prov.append(dict(ref=new, like=like, source=SRC))
        return p
    j = add("conn_dock", "J401", "J1201", 3.2, 11.125, 0, {"1": "GND", "2": "SL_OUT"}, "Starlink header on its edge: Mini-Fit Jr 2 circuit (starlink_direct.md recommendation G, the dock header's part); circuit 1 = GND, circuit 2 = SL_OUT")
    plus = next(d for d in j["pads"] if d["net"] == "SL_OUT")
    minus = next(d for d in j["pads"] if d["net"] == "GND")
    JW, JL = cy(j)
    # TVS upright beside the pin rows: cathode (SL_OUT) at the + pin row, anode at the - pin row
    t0 = next(q for q in json.load(open(os.path.join(MD, "conn_starlink.json")))["parts"] if q["ref"] == "D1204")
    tw = t0["courtyard_l"]      # turned 90: its short side across
    tvs = add("conn_starlink", "D1204", "D1204", JW + 0.1 + tw / 2, (plus["y"] + minus["y"]) / 2, 0, {}, "output TVS upright directly beside the header's pin rows, cathode at the + row (REL-005; SMDJ16A per starlink_direct.md 6.2, same SMC package)")
    # which rotation puts its SL_OUT pad up (+y, at the + pin row)?
    for r in (90, 270):
        parts.pop()
        tvs = add("conn_starlink", "D1204", "D1204", JW + 0.1 + tw / 2, (plus["y"] + minus["y"]) / 2 + 0.3, r, {}, tvs["why"])
        if next(d for d in tvs["pads"] if d["net"] == "SL_OUT")["y"] > tvs["y"]:
            break
    tvs["part"] = "SMDJ16A (starlink_direct.md section 6.2; was 5.0SMDJ36A), SMC"
    tp0 = next(q for q in json.load(open(os.path.join(MD, "b12_boost_a.json")))["parts"] if q["ref"] == "TP1202")
    X1 = JW + 0.1 + max(tw, tp0["courtyard_w"], tp0["courtyard_l"])      # the column beside the header is as wide as its widest part (the dummy-load pad pair)
    top = max(j["y"] + JL / 2, tvs["y"] + cy(tvs)[1] / 2)
    # link across the back: pad 2 (SL_OUT) over the + pin, pad 1 (SL_VIN) toward the far end where the switch output arrives
    l0 = next(q for q in json.load(open(os.path.join(MD, "b10_pi_a.json")))["parts"] if q["ref"] == "JP1002")
    lw, ll = l0["courtyard_w"], l0["courtyard_l"]
    lw, ll = max(lw, ll), min(lw, ll)
    link = None
    for r in (90, 270):      # upright: its 3.4 mm pad edge faces the pin, so the 2.5 mm lane meets the pad over its whole width
        link = take("b10_pi_a", "JP1002", "JP1221", plus["x"], top + 0.1 + lw / 2, r, {"1": "SL_VIN", "2": "SL_OUT"}, "isolation link in the Starlink output (REL-006), two pads (CSS2H-2512R-1L00F, as JP1002), upright behind the header: pad 2 (SL_OUT) directly over the + pin, pad 1 (SL_VIN) at the back where the switch output arrives")
        if next(d for d in link["pads"] if d["net"] == "SL_OUT" and d["w"] * d["h"] > 2)["y"] < link["y"]:
            break
    parts.append(link)
    prov.append(dict(ref="JP1221", like="JP1002", source=SRC + " (JP1201 changes to a two-pad link)"))
    # small parts under the TVS, beside the header body (courtyards read from the copied records)
    y = tvs["y"] - cy(tvs)[1] / 2 - 0.1
    c0 = add("b12_boost_a", "C1209", "C1241", 0, 0, 0, {"1": "SL_OUT", "2": "GND"}, "the one 4.7 uF 100 V ceramic kept on SL_OUT at the header (lm74910-q1.md asks 0.1 uF minimum on OUT)", like="C1209")
    cw, cl = cy(c0)
    parts.pop()
    c0 = add("b12_boost_a", "C1209", "C1241", JW + 0.1 + cw / 2, y - cl / 2, 0, {"1": "SL_OUT", "2": "GND"}, c0["why"])
    xr = JW + 0.1 + cw + 0.1
    r46 = add("b12_boost_a", "R1226", "R1246", 0, 0, 0, {"1": "SL_OUT", "2": "SL_VOUT_SENSE"}, "sense / bleed divider top, SL_OUT to SL_VOUT_SENSE (27 k per starlink_direct.md section 1)", like="R1226")
    rw, rl = cy(r46)
    parts.pop()
    if rw > X1 - xr:      # does not fit beside the capacitor: turned
        r46 = add("b12_boost_a", "R1226", "R1246", xr + rl / 2, y - rw / 2, 90, {"1": "SL_OUT", "2": "SL_VOUT_SENSE"}, r46["why"])
        rw, rl = rl, rw
    else:
        r46 = add("b12_boost_a", "R1226", "R1246", xr + rw / 2, y - rl / 2, 0, {"1": "SL_OUT", "2": "SL_VOUT_SENSE"}, r46["why"])
    y2 = y - max(cl, rl) - 0.1
    xx = JW + 0.1
    rowh = 0.0
    for src, new, nets, why in (("R1227", "R1247", {"1": "SL_VOUT_SENSE", "2": "GND"}, "sense divider bottom, SL_VOUT_SENSE to GND (3.3 k per starlink_direct.md section 1)"),
                                ("D1203", "D1223", {}, "clamp on SL_VOUT_SENSE to +3V3_AON (BAT54HT1G)"),
                                ("TP1201", "TP1221", {"1": "SL_VIN"}, "test point SL_VIN")):
        p = add("b12_boost_a", src, new, 0, 0, 0, nets, why, like=src)
        w, l = cy(p)
        parts.pop()
        if xx + w > X1 + 1e-6:
            xx, y2, rowh = JW + 0.1, y2 - rowh - 0.1, 0.0
        add("b12_boost_a", src, new, xx + w / 2, y2 - l / 2, 0, nets, why)
        xx += w + 0.1
        rowh = max(rowh, l)
    y3 = y2 - rowh - 0.1
    p = add("b12_boost_a", "TP1202", "TP1222", 0, 0, 0, {"1": "SL_VIN", "2": "GND"}, "dummy-load pad pair (bench load with the link out), on SL_VIN, the switch side of the link; not populated", like="TP1202")
    w, l = cy(p)
    parts.pop()
    r_ = 0 if w <= X1 - JW - 0.1 + 1e-6 else 90
    if r_:
        w, l = l, w
    add("b12_boost_a", "TP1202", "TP1222", JW + 0.1 + w / 2, y3 - l / 2, r_, {"1": "SL_VIN", "2": "GND"}, p["why"])
    edge = dock["board_edge_y"]
    lowest = min(q["y"] - cy(q)[1] / 2 for q in parts)
    assert lowest >= edge + 0.75, "parts beside the header reach %.2f, the board edge is at %.2f" % (lowest, edge)
    W = round(max(q["x"] + cy(q)[0] / 2 for q in parts), 2)
    H = round(max(q["y"] + cy(q)[1] / 2 for q in parts), 2)
    for a_ in range(len(parts)):
        for b_ in range(a_ + 1, len(parts)):
            A, B = parts[a_], parts[b_]
            assert not (abs(A["x"] - B["x"]) < (cy(A)[0] + cy(B)[0]) / 2 - 2e-3 and abs(A["y"] - B["y"]) < (cy(A)[1] + cy(B)[1]) / 2 - 2e-3), "courtyards overlap: %s / %s" % (A["ref"], B["ref"])
    lp2 = next(d for d in link["pads"] if d["net"] == "SL_OUT" and d["w"] * d["h"] > 2)
    lp1 = next(d for d in link["pads"] if d["net"] == "SL_VIN" and d["w"] * d["h"] > 2)
    lane = (round(plus["x"] - 1.25, 2), round(plus["y"] - plus["h"] / 2, 2), round(plus["x"] + 1.25, 2), round(lp2["y"] + lp2["h"] / 2, 2))
    m = copy.deepcopy(dock)
    keep = [dict(k, x1=W) if "plug" in k["what"] or "set-back" in k["what"] else k for k in dock["keepouts"]]
    for k in keep:
        k["x0"], k["x1"] = 0.0, JW
    keep.append(dict(what="LANE name=slout net=SL_OUT amps=6 layer=top dir=y node=J1201 :: SL_OUT from the link's header-side pad down onto the header's + pin: 2.5 mm of top copper for 6 A (2.4 mm by the formula of trace_widths.py)",
                     x0=lane[0], y0=lane[1], x1=lane[2], y1=lane[3]))
    m.update(module="conn_starlink_dir", block="B12", title="Starlink header GROUP, direct from the battery (PROVISIONAL, round 13): Mini-Fit Jr 2 circuit right-angle, output TVS, isolation link, 4.7 uF, sense divider + clamp, test pads",
             variant_group="conn_starlink", variant="dir", instances=None, intent_files=["B12_starlink.yaml"], parts=parts, provisional=prov, keepouts=keep,
             ports=[dict(net="SL_VIN (switch output onto the link's pad 1)", x=round(lp1["x"], 2), y=H, side_of_box="N", current_A=6.0, min_copper_mm=2.4, note="starlink_direct.md: 5 A design, bus sized for 6 A (2.4 mm on 1 oz outer by the formula of trace_widths.py)"),
                    dict(net="GND", x=round(minus["x"], 2), y=round(minus["y"], 2), side_of_box="inside (W)", current_A=6.0, min_copper_mm=2.4, note="header minus pin (through-hole)", entry="via field to the inner-1 ground plane at the pad"),
                    dict(net="SL_VOUT_SENSE to the MCU, +3V3_AON", x=W, y=round(y2, 2), side_of_box="E", current_A=None, min_copper_mm=None, note="")],
             bounding_box=dict(w=W, h=H, area_mm2=round(W * H, 1)), courtyard_area_sum_mm2=round(sum(q["courtyard_w"] * q["courtyard_l"] for q in parts), 1),
             max_height=dict(mm=j["h"], part="J1201", over_9mm=[dict(ref="J1201", h=j["h"])]), on_board_area_mm2=round(W * (H - edge), 1), decoupling=[], hot_loops=[])
    m["notes"] = list(dock["notes"]) + ["PROVISIONAL (round 13): made by scripts/make_conn_starlink_dir.py from part records of conn_dock, conn_starlink, b10_pi_a and b12_boost_a; the seven kept parts carry provisional references (JP1221, C1241, D1223, R1246, R1247, TP1221, TP1222) until B12_starlink.yaml is rewritten for D-022.",
                                        "Pad nets are those of the PROPOSAL (starlink_direct.md section 1): link pad 1 SL_VIN, pad 2 SL_OUT; without the boost the checker reads SL_OUT as SL_VIN (scope_alias)."]
    json.dump(m, open(os.path.join(MD, "conn_starlink_dir.json"), "w"), indent=1)
    print("wrote conn_starlink_dir.json: %.2f x %.2f mm (%.0f mm2 on the board), %d parts, %d provisional" % (W, H, W * (H - edge), len(parts), len(prov)))
    for q in parts:
        print("  %-7s %-10s at (%5.2f, %5.2f) rot %3d  %s" % (q["ref"], q["kind"], q["x"], q["y"], q["rot"], ", ".join("%s=%s" % (d["n"], d["net"]) for d in q["pads"])))


if __name__ == "__main__":
    main()
