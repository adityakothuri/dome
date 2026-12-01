#!/usr/bin/env python3
"""Round 12 (30 Nov 2026): PROVISIONAL Starlink header module with a 2-circuit Mini-Fit Jr (state/calcs/starlink_direct.md, recommendation G: Molex
39-30-1020, the dock header's part and footprint), written as state/placement/modules/conn_starlink_mf2.json.

  .venv/bin/python scripts/make_conn_starlink_mf2.py

NOT built by state/placement/build_modules.py: the def in state/placement/defs/conn_ui.py still describes the Micro-Fit 2x2 header (to be rewritten when
the Starlink redesign is entered in the intent). Every size here is COPIED from two module files, nothing is typed from memory:
  header J1201  = the part record of J401 in conn_dock.json (courtyard 6.40 x 22.25, pads, set-back 3.5, plug room 23.4), nets P1_PORT -> SL_OUT
  TVS D1204     = the part record of D1204 in conn_starlink.json (SMC, courtyard 9.8 x 6.7), turned 90 and set directly behind the header.
                  starlink_direct.md section 6.2 changes its value to SMDJ16A: same SMC package, so the size record is unchanged.
The reference J1201 is kept (the checker's chains name it); the pad nets keep the intent's name SL_OUT (scope_alias turns it into SL_VIN without the boost).
conn_starlink.json and this file form the variant group 'conn_starlink' (exactly one of them placed): the only change to conn_starlink.json is that key.
"""
import copy
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "state", "placement", "modules")


def main():
    dock = json.load(open(os.path.join(MD, "conn_dock.json")))
    old_path = os.path.join(MD, "conn_starlink.json")
    old = json.load(open(old_path))
    j = copy.deepcopy(dock["parts"][0])
    tvs = copy.deepcopy(next(p for p in old["parts"] if p["ref"] == "D1204"))
    W = max(j["courtyard_w"], tvs["courtyard_l"])           # TVS turned 90: its 6.7 mm side across
    dx = (W - j["courtyard_w"]) / 2
    j.update(ref="J1201", x=round(j["x"] + dx, 3), role="Starlink header, 2 circuits (switched bus voltage, 5 A design, 6 A bus): circuit 1 = GND, circuit 2 = SL_OUT",
             why="Starlink header on its edge (starlink_direct.md recommendation G: the dock header's part)")
    for d in j["pads"]:
        d["x"] = round(d["x"] + dx, 3)
        if d["net"] == "P1_PORT":
            d["net"] = "SL_OUT"
    top = j["courtyard_l"]
    cy = round(top + 0.1 + tvs["courtyard_w"] / 2, 3)
    cx = round(W / 2, 3)
    off = abs(tvs["pads"][0]["x"] - tvs["x"])
    tvs.update(x=cx, y=cy, rot=90, part="SMDJ16A (starlink_direct.md section 6.2; was 5.0SMDJ36A), SMC",
               why="output TVS directly behind the header (REL-005; 16.2: protection at every external connector), turned 90 so the group is as narrow as the header")
    pw, ph = tvs["pads"][0]["h"], tvs["pads"][0]["w"]
    tvs["pads"] = [dict(n="1", net="SL_OUT", x=cx, y=round(cy + off, 3), w=pw, h=ph, th=False), dict(n="2", net="GND", x=cx, y=round(cy - off, 3), w=pw, h=ph, th=False)]
    H = round(top + 0.1 + tvs["courtyard_w"], 2)
    m = copy.deepcopy(dock)
    m.update(module="conn_starlink_mf2", block="B12", title="Starlink header group (PROVISIONAL, round 12): Mini-Fit Jr 2 circuit right-angle + output TVS behind it",
             variant_group="conn_starlink", variant="mf2", instances=None, intent_files=["B12_starlink.yaml"], parts=[j, tvs],
             ports=[dict(net="SL_OUT", x=cx, y=H, side_of_box="N", current_A=6.0, min_copper_mm=3.25, note="starlink_direct.md: 5 A design, bus sized for 6 A; drawn at the 7.5 A width of trace_widths.md"),
                    dict(net="GND", x=0.0, y=14.4, side_of_box="W", current_A=6.0, min_copper_mm=3.25, note="")],
             bounding_box=dict(w=round(W, 2), h=H, area_mm2=round(W * H, 1)),
             courtyard_area_sum_mm2=round(j["courtyard_w"] * j["courtyard_l"] + tvs["courtyard_w"] * tvs["courtyard_l"], 1),
             max_height=dict(mm=j["h"], part="J1201", over_9mm=[dict(ref="J1201", h=j["h"])]),
             on_board_area_mm2=round(W * (H - dock["board_edge_y"]), 1))
    for k in m["keepouts"]:
        k["x0"], k["x1"] = 0.0, round(W, 2)
    m["notes"] = list(dock["notes"]) + ["PROVISIONAL (round 12): made by scripts/make_conn_starlink_mf2.py from conn_dock.json (header) and conn_starlink.json (TVS); the def file is not rewritten."]
    json.dump(m, open(os.path.join(MD, "conn_starlink_mf2.json"), "w"), indent=1)
    if old.get("variant_group") != "conn_starlink":
        old["variant_group"], old["variant"] = "conn_starlink", "microfit4"
        json.dump(old, open(old_path, "w"), indent=1)
    print("wrote conn_starlink_mf2.json: %.2f x %.2f mm, header at x %.2f, TVS at (%.2f, %.2f)" % (W, H, j["x"], cx, cy))


if __name__ == "__main__":
    main()
