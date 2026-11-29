"""Export pcb_envelope/ for the PCB session (enclosure mega prompt section 7).

Everything comes from v2/layout/layout.json and the dish height map
(reports/dish_heightfield.npz, a 1 mm ray-cast of Starlink's STEP).
v1 is block level: the shell is not modelled yet, so walls and floors are the
layout's nominal thicknesses.

Run: .venv/bin/python v2/scripts/envelope_export.py
"""
import json
from pathlib import Path

import numpy as np
import cadquery as cq
import ezdxf

V2 = Path(__file__).resolve().parent.parent
ROOT = V2.parent
L = json.loads((V2 / "layout" / "layout.json").read_text())
OUT = V2 / "pcb_envelope"
OUT.mkdir(exist_ok=True)
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS = hf["xs"], hf["ys"]
H = -6.46 - hf["z"]

LV, B, BR = L["levels_d"], L["parts"]["board"], L["board_rules"]
BX0, BY0 = B["x0"], B["y0"]          # dish x of Xb 0 (battery-side edge), dish y of Yb 0


def to_dish(xb, yb):
    return BX0 - xb, BY0 + yb


def to_board(x, y):
    return BX0 - x, y - BY0


def dish_max(x0, x1, y0, y1):
    s = H[np.ix_((YS >= y0) & (YS <= y1), (XS >= x0) & (XS <= x1))]
    return float(np.nanmax(s)) if s.size and np.isfinite(s).any() else None


def floor_top(x0, x1, y0, y1):
    """Inner floor level (d) under a patch: dish + gap + floor; over the recess the adapter plate; free air = floor only."""
    h = dish_max(x0, x1, y0, y1)
    if h is None:
        return LV["floor_t"]
    return max(h + LV["dish_gap"], LV["adapter_plate_top"] if h < 1.0 else 0.0) + LV["floor_t"]


def zbox(x0, x1, y0, y1, d0, d1):
    """Box in the dish frame from d0 to d1 behind the recess floor."""
    z1, z0 = -6.46 - d0, -6.46 - d1
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def main():
    w, l = B["w"], B["l"]
    x_lo, x_hi = BX0 - w, BX0
    y_lo, y_hi = BY0, BY0 + l
    lid_in = LV["lid_outer"] - LV["lid_t"]
    top_lim = BR["top_part_max"]

    # ---- height_limits.json: uniform above, mapped below
    cells = []
    for yb in range(0, int(l), 10):
        for xb in range(0, int(w), 10):
            xa, ya = to_dish(xb + 10, yb)
            ft = floor_top(xa, xa + 10, ya, ya + 10)
            cells.append(dict(xb=[xb, xb + 10], yb=[yb, yb + 10], floor_d=round(ft, 2),
                              bottom_room=round(B["bottom_d"] - ft, 2),
                              bottom_part_max=round(max(0.0, B["bottom_d"] - ft - 0.5), 1)))
    worst = min(c["bottom_room"] for c in cells)
    hl = dict(
        frame=L["meta"]["board_frame"], units="mm", status="v1, block level, from the dish height map; refreshed after the shell CAD",
        board=dict(w=w, l=l, t=B["t"], top_d=B["top_d"], bottom_d=B["bottom_d"]),
        top=dict(part_max=top_lim, lid_inner_above_board=round(lid_in - B["top_d"], 2), note=BR["top_note"],
                 heat_zone=dict(zone_b=BR["heat"]["suggested_hot_zone_b"], plate_underside=BR["heat"]["plate_under_above_board"],
                                note="inside the hot zone the spreader is 9.0 above the board top, so parts there are <= 8.0 with a 1.0 pad")),
        bottom=dict(part_max_everywhere=BR["bottom_part_max"], worst_room=round(worst, 2), note=BR["bottom_note"], cells_10mm=cells),
        past_edges=dict(BR["past_edges"],
            inner_long="3.5 mm to the battery's clearance box: connectors on this edge are vertical",
            outer_long="8.8 mm to A's wall; the near dock carrier is on that wall at Yb 26..71, 4.1 mm thick, from 1.6 to 9.6 above the board top",
            lid_screw_bosses="full-height 6.4 mm posts just off the board at (Xb 73.4, Yb 12), (73.4, 82), (73.4, -11), (-3, 119) and (73.4, 119)",
            mated_height="a vertical connector's mated plug and its wire bend must fit in 15.6 mm above the board. Mini-Fit Jr vertical does not (header 12.8, receptacle 19.6 long); Micro-Fit vertical mates at 17.6 and does not either"))
    (OUT / "height_limits.json").write_text(json.dumps(hl, indent=1))

    # ---- bosses.json
    bosses = []
    for b in BR["bosses"]:
        x, y = to_dish(b["xb"], b["yb"])
        ft = floor_top(x - 4, x + 4, y - 4, y + 4)
        bosses.append(dict(id=b["id"], xb=b["xb"], yb=b["yb"], dish_x=x, dish_y=y, top_d=B["bottom_d"], boss_height=round(B["bottom_d"] - ft, 2), **BR["boss"]))
    rests = [dict(id=r["id"], xb=r["xb"], yb=r["yb"], post_d=4.0, bottom_keepout_d=5.0) for r in BR["rests"]]
    (OUT / "bosses.json").write_text(json.dumps(dict(frame=L["meta"]["board_frame"], bosses=bosses, rests=rests, rest_note=BR["rest_note"],
                                                     free_zones="no boss or rest within Yb 0..20 of either long edge, or on the bottom short edge apart from R1 and R2"), indent=1))

    # ---- openings.json
    edge_pt = dict(pv_pos=[8, 0], pv_neg=[14, 0], button=[58, 0], usb_audiomoth=[42, 0], m8_sensor=[66, 0], vent=None, starlink_exit=[22, 100])
    ops = {}
    for k, p in L["ports"].items():
        xb, yb = to_board(p["at"][0], p["at"][1])
        ops[k] = dict(p, at_board=[round(xb, 1), round(yb, 1), round(p["at"][2] - B["top_d"], 1)], board_edge_point=edge_pt.get(k))
    dk = L["dock"]
    for side in ("near", "far"):
        xw = dk[side]["wall_x"]
        xb, yb = to_board(xw, dk[side]["centre_y"])
        ops["dock_" + side] = dict(at=[xw, dk[side]["centre_y"], dk["centre_d"]], dir=[-1 if side == "near" else 1, 0, 0], part=dk["connector"]["A_half"],
                                   size=dk["connector"]["body"], at_board=[round(xb, 1), round(yb, 1), round(dk["centre_d"] - B["top_d"], 1)],
                                   board_edge_point=[70, 50] if side == "near" else [8, 100])
    (OUT / "openings.json").write_text(json.dumps(dict(frame=L["meta"]["frame"], board_frame=L["meta"]["board_frame"], openings=ops,
                                                       note="board_edge_point = [Xb, Yb] where that harness should leave the board. Port positions are not frozen until the shell CAD and the second usability audit"), indent=1))

    # ---- heat_path.json, harness_routes.json, dock_carrier.json
    (OUT / "heat_path.json").write_text(json.dumps(dict(BR["heat"], lid_inner_above_board=round(lid_in - B["top_d"], 2),
        spreader="the lid itself is 1.5 mm aluminium sheet (whole outer face sheds the heat); a 7.1 mm aluminium pedestal bonded under it reaches the pad over the hot zone",
        rule="hot parts in the outer and upper part of the board, at least 10 mm (Xb >= 7) from the battery edge; nothing sinks heat into the floor (the dish is under it)"), indent=1))
    (OUT / "harness_routes.json").write_text(json.dumps(dict(frame=L["meta"]["board_frame"], routes=L["harness"],
        note="lengths are block-level estimates, +/- 20 mm until the shell CAD"), indent=1))
    c = dk["carrier"]
    (OUT / "dock_carrier.json").write_text(json.dumps(dict(
        status="proposal: needs Adi's yes before it is ordered (enclosure QUESTIONS 6). 4 pieces: 2 in A (spring half), 2 in the B packs (target half)",
        outline=c["size"], long_axis="along the connector's 38 mm length",
        connector=dk["connector"], connector_position="centred on the board; PCB tails through the board, body on the wall side",
        mount_holes=[dict(x=3.5, y=7.5, d=2.7, screw="M2.5 into the wall"), dict(x=41.5, y=7.5, d=2.7, screw="M2.5 into the wall")],
        mount_note="hole centres 38 mm apart on the long centre line, 3.5 mm from each end; connector body ends 0 mm from the hole keep-outs, so check this against the Mill-Max footprint and tell me if the holes must move out (the board can grow to 50 long)",
        behind_wall_max=c["behind_wall"], behind_note="carrier 1.6 + 2.5 for tails, solder and the wires. No tall header fits: wires solder flat to two pads per pole, leaving along the long axis, or use a header <= 2.5 mm high",
        pads="2 pads per pole for 16 AWG, at one short end", current="7.3 A total across 3 pins per pole"), indent=1))

    # ---- envelope.step (dish frame) and envelope_board.step (board frame)
    top = zbox(x_lo, x_hi, y_lo, y_hi, B["top_d"], B["top_d"] + top_lim)
    brd = zbox(x_lo, x_hi, y_lo, y_hi, B["bottom_d"], B["top_d"])
    bot = zbox(x_lo, x_hi, y_lo, y_hi, B["bottom_d"] - BR["bottom_part_max"], B["bottom_d"])
    for b in bosses:
        cyl = cq.Workplane("XY").circle(BR["boss"]["bottom_keepout_d"] / 2).extrude(-40).translate((b["dish_x"], b["dish_y"], -6.46 - B["bottom_d"] + 20))
        bot = bot.cut(cyl)
        top = top.cut(cq.Workplane("XY").circle(BR["boss"]["top_keepout_d"] / 2).extrude(40).translate((b["dish_x"], b["dish_y"], -6.46 - B["top_d"] - 20)))
    hz = BR["heat"]["suggested_hot_zone_b"]
    hx1, hy0 = to_dish(hz[0], hz[2])
    hx0, hy1 = to_dish(hz[1], hz[3])
    top = top.cut(zbox(hx0, hx1, hy0, hy1, B["top_d"] + BR["heat"]["plate_under_above_board"], lid_in + 1))
    asm = cq.Assembly()
    asm.add(top, name="parts_top_max", color=cq.Color(0.6, 0.4, 0.8, 0.4))
    asm.add(brd, name="board_70x100x1.6", color=cq.Color(0.1, 0.5, 0.2))
    asm.add(bot, name="parts_bottom_max", color=cq.Color(0.8, 0.6, 0.2, 0.4))
    asm.save(str(OUT / "envelope.step"))
    ok = all(s.val().isValid() for s in (top, brd, bot))
    # board frame copy: mirror x, shift, flip z to d
    def to_b(s):
        return s.translate((-BX0, -BY0, 6.46 + B["top_d"])).mirror("YZ").mirror("XY")
    asm2 = cq.Assembly()
    for n, s in (("parts_top_max", top), ("board", brd), ("parts_bottom_max", bot)):
        asm2.add(to_b(s), name=n)
    asm2.save(str(OUT / "envelope_board_frame.step"))
    bb = to_b(top).val().BoundingBox()

    # ---- envelope_plan.dxf (board frame, part side up)
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for n, col in (("OUTLINE", 7), ("BOSS", 1), ("KEEPOUT", 30), ("HEAT", 6), ("EDGE_POINTS", 3), ("NOTES", 8)):
        doc.layers.add(n, color=col)
    msp.add_lwpolyline([(0, 0), (w, 0), (w, l), (0, l)], close=True, dxfattribs={"layer": "OUTLINE"})
    for b in bosses:
        msp.add_circle((b["xb"], b["yb"]), BR["boss"]["hole_d"] / 2, dxfattribs={"layer": "BOSS"})
        msp.add_circle((b["xb"], b["yb"]), BR["boss"]["top_keepout_d"] / 2, dxfattribs={"layer": "KEEPOUT"})
        msp.add_text(b["id"], height=2, dxfattribs={"layer": "NOTES"}).set_placement((b["xb"] + 4, b["yb"]))
    for r in rests:
        msp.add_circle((r["xb"], r["yb"]), 2.5, dxfattribs={"layer": "KEEPOUT"})
        msp.add_text(r["id"] + " (bottom side only)", height=1.5, dxfattribs={"layer": "NOTES"}).set_placement((r["xb"] + 3, r["yb"]))
    msp.add_lwpolyline([(hz[0], hz[2]), (hz[1], hz[2]), (hz[1], hz[3]), (hz[0], hz[3])], close=True, dxfattribs={"layer": "HEAT"})
    msp.add_text("suggested hot zone: spreader 9.0 above the board", height=2, dxfattribs={"layer": "NOTES"}).set_placement((hz[0] + 1, hz[3] - 4))
    for k, o in ops.items():
        ep = o.get("board_edge_point")
        if ep:
            msp.add_circle(ep, 1.0, dxfattribs={"layer": "EDGE_POINTS"})
            msp.add_text(k, height=1.5, dxfattribs={"layer": "EDGE_POINTS", "rotation": 90 if ep[1] in (0, 100) else 0}).set_placement((ep[0] + 1, ep[1] + (2 if ep[1] == 0 else -14 if ep[1] == 100 else 1)))
    for txt, at in (("BATTERY this side (3 mm away)", (-4, 30)), ("A's wall + near B dock this side", (w + 2, 30))):
        msp.add_text(txt, height=2, dxfattribs={"layer": "NOTES", "rotation": 90}).set_placement(at)
    msp.add_text("Pi row / port bay this end. Seen from the lid, part side up", height=2, dxfattribs={"layer": "NOTES"}).set_placement((0, -8))
    doc.saveas(OUT / "envelope_plan.dxf")

    # ---- shell_profile.dxf (dish frame, plotted as the layout drawings: x to the right)
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for n, col in (("A_OUTER", 7), ("A_INNER", 8), ("PARTS", 5), ("B_PACKS", 6), ("DISH", 9), ("PORTS", 1)):
        doc.layers.add(n, color=col)
    o, bay, wt = L["A"]["outline"], L["A"]["bay"], LV["wall_t"]

    def a_poly(off):
        return [(o["x0"] + off, bay["y1"] + off), (bay["x1"] + off, bay["y1"] + off), (bay["x1"] + off, o["y0"] + off),
                (o["x1"] - off, o["y0"] + off), (o["x1"] - off, o["y1"] - off), (o["x0"] + off, o["y1"] - off)]
    msp.add_lwpolyline(a_poly(0), close=True, dxfattribs={"layer": "A_OUTER"})
    msp.add_lwpolyline(a_poly(wt), close=True, dxfattribs={"layer": "A_INNER"})
    rect = lambda x0, x1, y0, y1, lay: msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": lay})
    for k in ("battery", "pi_stack", "pi_plug"):
        rect(*L["parts"][k]["box"], "PARTS")
        msp.add_text(k, height=4, dxfattribs={"layer": "PARTS"}).set_placement((L["parts"][k]["box"][0] + 3, L["parts"][k]["box"][2] + 3))
    rect(x_lo, x_hi, y_lo, y_hi, "PARTS")
    msp.add_text("board 70 x 100", height=4, dxfattribs={"layer": "PARTS"}).set_placement((x_lo + 3, y_lo + 3))
    bs = dk["B_shell"]
    rect(o["x0"] - bs["out_x"], o["x0"], dk["near"]["centre_y"] - bs["along_y"] / 2, dk["near"]["centre_y"] + bs["along_y"] / 2, "B_PACKS")
    rect(o["x1"], o["x1"] + bs["out_x"], dk["far"]["centre_y"] - bs["along_y"] / 2, dk["far"]["centre_y"] + bs["along_y"] / 2, "B_PACKS")
    rect(-130, 130, -149.5, 149.5, "DISH")
    for k, p in L["ports"].items():
        msp.add_circle(p["at"][:2], p.get("hole_d", 12) / 2, dxfattribs={"layer": "PORTS"})
        msp.add_text(k, height=2.5, dxfattribs={"layer": "PORTS"}).set_placement((p["at"][0] + 2, p["at"][1] - 9))
    doc.saveas(OUT / "shell_profile.dxf")

    print(f"solids valid: {ok}; board-frame top volume bbox x {bb.xmin:.1f}..{bb.xmax:.1f} y {bb.ymin:.1f}..{bb.ymax:.1f} z {bb.zmin:.1f}..{bb.zmax:.1f}")
    print(f"top part max {top_lim}; lid inner {lid_in - B['top_d']:.2f} above board; worst room under board {worst:.2f}")
    print("bosses:", [(b["id"], b["boss_height"]) for b in bosses])
    grid = np.array([c["bottom_room"] for c in cells]).reshape(int(l) // 10, int(w) // 10)
    print("room under the board (mm), rows Yb 0..100 bottom to top, cols Xb 0..70:")
    print(np.round(grid, 1))


if __name__ == "__main__":
    main()
