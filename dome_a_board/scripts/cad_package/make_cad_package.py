"""CAD package for the enclosure from one layout, in the board frame. Round 38 wrote it from the V18 package's format; round 39 (5 Dec 2026,
owner: "create a handoff for the cad agent so they know all the exact details of the pcb floorplan") adds the mounting-hole spec (D-081), the
connector geometry (body, pin 1, mating face, plug direction, plug room, cable), the 5 mm height grid and the underside rule, and reads the parts
straight from the layout (scripts/floorplan_pack.Placed, the checker's own part model) so no checker run is needed.

Writes board_model_<TAG>.json, board_outline_<TAG>_boardframe.dxf (layers EDGE, HOLES, PADS, RESTS, FIDUCIALS, CABLE_KEEPOUT, PLUG_ROOM) and
height_grid_<TAG>.txt.

  .venv/bin/python scripts/cad_package/make_cad_package.py state/placement/layout_V19_D89.75.json out/cad_V19 V19
"""
import json
import math
import os
import sys

ROOT = os.path.expanduser("~/dome-a-pcb")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

# ---- mounting holes (DECISIONS D-081; sources in out/cad_V19/HANDOFF_TO_CAD.md section 3)
HOLE = dict(screw="M3", hole_finished_mm=3.4, plated=True, net=None, pad_dia_mm=6.0, pad_layers=["F.Cu", "B.Cu"], inner_layers="no annular ring; planes pulled back to a 5.0 mm circle",
            keepout_dia_mm=7.0, keepout_rule="no part, pad, outer-layer track or via of any net inside the 7.0 mm circle (the hole's own 6.0 mm pad only), top and bottom",
            coating_keepout_dia_mm=7.0, screw_head_max_dia_mm=6.0, screw_head_height_max_mm=2.0)
HOT_POSTS = ("S20", "S13")      # post_heat_V10.md: over ASA HDT at 1.8 MPa at 70 C air
EDGE_INSERT = "M3 x 5.7 brass heat-set insert in the ASA post, insert hole 4.0 x 6.0 mm deep (enclosure kit.py:485-486, MANUFACTURING.md:67)"
HOT_INSERT = ("M3 brass hex standoff (female-female, 5 mm AF) carrying the clamp from the board underside down to an M3 x 5.7 heat-set insert in the floor; "
              "the ASA post is only a sleeve that locates it (no ASA face under the board at this post)")
SCREW = "M3 x 6 A4 stainless, ISO 7380 button head or ISO 14580 pan head (head <= 6.0 mm dia, <= 2.0 mm high), no washer"

# ---- connectors: kind -> (mated height above the board, plug room length in front of the mating face, cable, sources)
MINIFIT_FRONT, MINIFIT_H = 23.4, 11.6       # connectors.md:138, 579 (10.7 mm receptacle + 12.7 mm free wire T)
CONN = {
    "J201": dict(part="Molex Mini-Fit Jr 39-30-1060 2x3 right angle, 2 circuits used", dir="+Yb", front=MINIFIT_FRONT, mated_h=MINIFIT_H,
                 cable="PV inner leads from the MC4 bulkheads: 16 AWG (SPEC.md:20, 70; DECISIONS D-014 table, D-045 item 3); HCS terminals take 16 to 24 AWG only (connectors.md:77): J201 CANNOT take the 10 AWG field cable (pv_cable.md) - OWNER CHECK that the inner leads are 16 AWG",
                 note="plug slides in from +Yb into the PV notch; the enclosure's plug box is Xb -12.2..2.6, Yb 0.5..23.9, h 0.4..11.6 (cable_clash_V10.py)"),
    "J301": dict(part="Molex Mini-Fit Jr 39-30-1040 2x2 right angle (pack A1)", dir="-Yb", front=MINIFIT_FRONT, mated_h=MINIFIT_H, cable="pack A1 leads, 18 AWG (connectors.md:65; DECISIONS D-014 table)"),
    "J321": dict(part="Molex Mini-Fit Jr 39-30-1040 2x2 right angle (pack A2)", dir="-Yb", front=MINIFIT_FRONT, mated_h=MINIFIT_H, cable="pack A2 leads, 18 AWG (connectors.md:65)"),
    "J401": dict(part="Molex Mini-Fit Jr 39-30-1020 2 circuit right angle (dock R)", dir="-Yb", front=MINIFIT_FRONT, mated_h=MINIFIT_H,
                 cable="dock R lead about 110-120 mm, 18 AWG (outline_V10.json dock_cable, CAD_SYNC exchange 56; D-014 table said 16 AWG: confirm)"),
    "J431": dict(part="Molex Mini-Fit Jr 39-30-1020 2 circuit right angle (dock L)", dir="-Yb", front=MINIFIT_FRONT, mated_h=MINIFIT_H,
                 cable="dock L lead about 150-160 mm, 18 AWG (outline_V10.json dock_cable; confirm as J401)"),
    "J1201": dict(part="JST VH B2PS-VH 2 pin side entry (Starlink out), plug VHR-2N", dir="-Yb", front=26.0, mated_h=None,
                  cable="Starlink DC lead, 16 AWG (DECISIONS V6b line, D-027 reversal)", note="plug room 26.0 = VHR-2N 13.3 + 12.7 wire (overnight/STATE.md round 36); mated height NOT ON FILE (header 8.5 mm)"),
    "J1001": dict(part="Molex Micro-Fit 3.0 43045-2001 20 pin right angle (Pi harness)", dir="-Xb", front=26.75, mated_h=10.81,
                  cable="Pi harness, 20 AWG (DECISIONS D-014 table, written for the 14-circuit part: confirm)", note="7.65 receptacle + 19.1 wire T (connectors.md:351); 11.0 mm over the board to work the latch (connectors.md:293)"),
}
for r, w in (("J101", "pack A1 NTC pair, 26 AWG"), ("J102", "pack A2 NTC pair, 26 AWG (PROVISIONAL header)"), ("J402", "wing R NTC pair, 26 AWG"), ("J432", "wing L NTC pair, 26 AWG"),
             ("J1401", "AudioMoth M8 / USB lead, 26 AWG"), ("J1402", "Pi USB lead to the AudioMoth port, 26 AWG"), ("J1701", "panel button + LED lead, 26 AWG")):
    CONN[r] = dict(part="JST GH top entry", dir="+h (top entry)", front=0.0, mated_h=7.3, cable=w + " (DECISIONS D-014 table rows 111 / 117)",
                   note="plug from above; mated 7.3 mm high (connectors.md:374); keep 3 mm round the body free for fingers (MY figure)")
LEADS = {"J1401": (174.0, 30.5), "J1701": (184.0, 64.0), "J1402": (147.0, -3.0)}      # outline_V10.json lead_points

CABLE_KEEPOUTS = [
    dict(id="PV_PLUG_AND_LEADS", rect=[-16.0, -7.22, 2.6, 60.0], h=[0.0, 11.6],
         rule="PV plug (J201 mate, from its face at Yb -7.22) and its two inner leads to the MC4 bulkheads (Yb 31.9 / 56.9 on the right wall): stay at Xb <= 2.6; no other cable crosses this box; nothing of the enclosure over Xb -10..-7.9, Yb 29.9..58.9 below h 3.0 except the MC4 pins"),
    dict(id="ETH_NOT_OVER_PV", rect=[-16.0, 0.0, 20.0, 89.75], h=[0.0, 16.5],
         rule="the Pi Ethernet cable never runs over the board for Xb < 20, Yb > 0 (the PV side); it leaves its plug (Xb 29..46.8, Yb -21.5..-7) toward +Yb and goes UNDER the band"),
    dict(id="ETH_UNDER_BAND", rect=[29.0, -7.0, 62.0, 31.1], h=[-26.0, -4.2],
         rule="Ethernet cable path under the band: centre line at h -7.7 or lower once under the board (board underside h -1.6, cable r 2.6), route (38, 4.5, -19.7) -> (38, 28.5, -21.2) -> grommet Xb 56.9..60.5, Yb 28.5, h -21.2"),
    dict(id="POST_S20_CABLE", center=[49.8, 21.0], radius=6.1, h=[-26.0, -1.6],
         rule="no cable centre line within 6.1 mm of post S20's axis (post r 3.5 + Ethernet r 2.6). The kitV stand-in passes 0.7 mm from it: re-route as ETH_UNDER_BAND (7.5 mm from the axis)"),
    dict(id="PI_PLUG_ROOM", rect=[27.5, -60.0, 47.0, -4.0], h=[-4.7, 13.0],
         rule="the Pi's own plug room (CAD_SYNC exchange 70): no board, post or cable other than the Pi's plugs; the right leg stops at Xb 20"),
    dict(id="AUDIOMOTH_LEAD_NOTCH", rect=[174.0, 22.0, 190.0, 39.5], h=[-26.0, 15.5],
         rule="the AudioMoth lead comes up through this notch to J1401 (lead point (174, 30.5)); no post or rib in it"),
]


def dxf(lines_, circles, out):
    s = ["0", "SECTION", "2", "ENTITIES"]
    for layer, (x0, y0), (x1, y1) in lines_:
        s += ["0", "LINE", "8", layer, "10", "%.3f" % x0, "20", "%.3f" % y0, "11", "%.3f" % x1, "21", "%.3f" % y1]
    for layer, (x, y), r in circles:
        s += ["0", "CIRCLE", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y, "40", "%.3f" % r]
    s += ["0", "ENDSEC", "0", "EOF"]
    open(out, "w").write("\n".join(s) + "\n")


def rect_lines(layer, r):
    x0, y0, x1, y1 = r
    return [(layer, a, b) for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))]


def connectors(P):
    out = []
    for p in P:
        for q in p.parts:
            if q["ref"] not in CONN:
                continue
            c = dict(CONN[q["ref"]])
            b = [round(v, 2) for v in q["body"]]
            p1 = next(d for d in q["pads"] if str(d["n"]) == "1")
            d = c["dir"]
            if d == "-Yb":
                face, room = ["Yb", b[1]], [b[0], round(b[1] - c["front"], 2), b[2], b[1]]
            elif d == "+Yb":
                face, room = ["Yb", b[3]], [b[0], b[3], b[2], round(b[3] + c["front"], 2)]
            elif d == "-Xb":
                face, room = ["Xb", b[0]], [round(b[0] - c["front"], 2), b[1], b[0], b[3]]
            else:
                face, room = ["top", q["h"]], [round(b[0] - 3, 2), round(b[1] - 3, 2), round(b[2] + 3, 2), round(b[3] + 3, 2)]
            out.append(dict(ref=q["ref"], part=c["part"], kind=q.get("kind"), body=b, height_mm=q["h"], pin1=[round(p1["x"], 2), round(p1["y"], 2), p1["net"]],
                            mating_face=face, plug_direction=d, plug_room=room, plug_room_h=[0.0, c["mated_h"]], cable=c["cable"], note=c.get("note", ""),
                            lead_point=LEADS.get(q["ref"])))
    return sorted(out, key=lambda c: c["ref"])


def height_grid(parts, O, cell=5.0):
    x0, y0, x1, y1 = -16.0, -60.0, 190.0, 90.0
    nx, ny = int(math.ceil((x1 - x0) / cell)), int(math.ceil((y1 - y0) / cell))
    G = []
    for j in range(ny):
        row = []
        for i in range(nx):
            cx0, cy0 = x0 + i * cell, y0 + j * cell
            c = (cx0, cy0, cx0 + cell, cy0 + cell)
            if O.cover(c) <= 1e-6:
                row.append(None)
                continue
            hs = [p["height_mm"] or 0.0 for p in parts if p["side"] == "top" and p["xb0"] < c[2] and p["xb1"] > c[0] and p["yb0"] < c[3] and p["yb1"] > c[1]]
            row.append(round(max(hs), 1) if hs else 0.0)
        G.append(row)
    return dict(cell_mm=cell, origin=[x0, y0], nx=nx, ny=ny, rows_from_low_yb=G,
                note="max part height above the board top in each 5 mm cell (cell i, j covers Xb x0+5i..x0+5i+5, Yb y0+5j..y0+5j+5); null = no board in the cell; screw heads (2.0 mm) not included")


def main():
    lay, outdir, tag = sys.argv[1], sys.argv[2], sys.argv[3]
    import floorplan_pack as fp
    import outline as ol
    L = json.load(open(lay))
    M = fp.load_modules()
    P = [fp.Placed(d, M[d["module"]]) for d in L["modules"]]
    od = json.load(open(os.path.join(ROOT, L["outline_file"])))
    H = L["board"]["h"]
    O = ol.Outline(od, D=H)
    ev = lambda v: float(eval(str(v).replace("D", "(%r)" % H))) if isinstance(v, str) else float(v)
    poly = [[ev(x), ev(y)] for x, y in od["polygon"]]
    parts = [dict(ref=q["ref"], kind=q.get("kind", ""), side=p.side, xb0=round(q["body"][0], 2), yb0=round(q["body"][1], 2), xb1=round(q["body"][2], 2),
                  yb1=round(q["body"][3], 2), height_mm=q.get("h")) for p in P for q in p.parts if q.get("body")]
    tallest = sorted(({"ref": p["ref"], "h": p["height_mm"], "box": [p["xb0"], p["yb0"], p["xb1"], p["yb1"]]} for p in parts if (p["height_mm"] or 0) >= 5.0), key=lambda t: (-t["h"], t["ref"]))
    os.makedirs(outdir, exist_ok=True)
    screws = []
    for s in L["screws"]:
        hot = s["id"] in HOT_POSTS
        screws.append(dict(id=s["id"], xb=s["xb"], yb=s["yb"], **HOLE, insert=HOT_INSERT if hot else EDGE_INSERT, brass_standoff_required=hot, screw_part=SCREW,
                           why=("board at the post 93 to 95 C at 70 C box air, over ASA HDT 92 C at 1.8 MPa (post_heat_V10.md)" if hot else "board at the post 85 to 85.5 C at 70 C box air, 6 to 7 K under ASA HDT 92 C (post_heat_V10.md)")))
    model = dict(
        name="Dome A core board, floorplan %s (layout %s)" % (tag, os.path.basename(lay)),
        status="Outline V10 OWNER-APPROVED (Adi, 5 Dec 2026, DECISIONS D-080); posts refined and mounting holes specified in D-081 (round 39: positions unchanged). The enclosure must confirm the outline, posts, rests and keep-outs. Handoff: out/cad_%s/HANDOFF_TO_CAD.md." % tag,
        frame="Board frame Xb/Yb in mm, seen from the part (top) side: Xb grows to the LEFT when viewed from the part side (Xb 0 = right end seen from behind the dish), Yb 0 = band lower edge (toward the packs), Yb up. Enclosure frame: x = Xb - 87, y = Yb - 54.5, d = BRD_D0 + 1.6 + h (kit.py:87). Heights h are above the board's top face (underside h -1.6). DO NOT MIRROR: use these numbers as given.",
        board=dict(thickness_mm=1.6, layers=4, corner_radius_mm=0.0, outline_file=L["outline_file"], D=H, outline_xb_yb=poly, area_mm2=round(O.area, 1),
                   owner_approval=od.get("owner_approval"), envelope_extension=od.get("envelope_extension"),
                   underside="nothing fitted under the board; only through-hole tails, 2.8 mm or less below the underside (outline_V10.json under_tail.safe_mm; rules.room_under 3.5)"),
        screws=screws,
        rests=[dict(id=r["id"], xb=r["xb"], yb=r["yb"], dia_mm=4.0, top_h_mm=-1.6, note="support only, flat top touching the board underside, no screw: " + str(r.get("for", ""))) for r in L["rests"]],
        fiducials=[dict(id=f["id"], xb=f["xb"], yb=f["yb"]) for f in L.get("fiducials", [])],
        panel_tabs=[dict(xb=t["xb"], yb=t["yb"], width_mm=t["width_mm"], along=t["along"]) for t in L.get("panel", {}).get("tabs", [])],
        panel_tabs_note="breakaway tabs to the 5 mm assembly rails (layout `panel`); after break-off a stub stays on the edge at each (height above the edge ASSUMED <= 0.5 mm): keep 1.0 mm from walls / bosses there",
        lid_steps=L["lid_steps"], pedestals=L["pedestals"], connectors=connectors(P), cable_keepouts=CABLE_KEEPOUTS,
        height_limits=od.get("height_limits"), height_grid=height_grid(parts, O), parts=parts, tallest=tallest)
    json.dump(model, open(os.path.join(outdir, "board_model_%s.json" % tag), "w"), indent=1)
    ln = [("EDGE", tuple(poly[i]), tuple(poly[(i + 1) % len(poly)])) for i in range(len(poly))]
    for k in CABLE_KEEPOUTS:
        if "rect" in k:
            ln += rect_lines("CABLE_KEEPOUT", k["rect"])
    for c in model["connectors"]:
        if c["plug_direction"] != "+h (top entry)":
            ln += rect_lines("PLUG_ROOM", c["plug_room"])
    cs = [("HOLES", (s["xb"], s["yb"]), HOLE["hole_finished_mm"] / 2) for s in L["screws"]] + [("PADS", (s["xb"], s["yb"]), HOLE["pad_dia_mm"] / 2) for s in L["screws"]]
    cs += [("HOLES", (s["xb"], s["yb"]), HOLE["keepout_dia_mm"] / 2) for s in L["screws"]]
    cs += [("RESTS", (r["xb"], r["yb"]), 2.0) for r in L["rests"]] + [("FIDUCIALS", (f["xb"], f["yb"]), 0.5) for f in L.get("fiducials", [])]
    cs += [("CABLE_KEEPOUT", tuple(k["center"]), k["radius"]) for k in CABLE_KEEPOUTS if "center" in k]
    dxf(ln, cs, os.path.join(outdir, "board_outline_%s_boardframe.dxf" % tag))
    g = model["height_grid"]
    txt = ["max part height (mm) above the board top per 5 mm cell; '.' = no board; columns Xb (left edge of the cell), rows Yb (lower edge), top row = highest Yb",
           "      " + "".join("%5d" % (g["origin"][0] + 5 * i) for i in range(g["nx"]))]
    for j in reversed(range(g["ny"])):
        txt.append("%5d " % (g["origin"][1] + 5 * j) + "".join("%5s" % ("." if v is None else ("%g" % v)) for v in g["rows_from_low_yb"][j]))
    open(os.path.join(outdir, "height_grid_%s.txt" % tag), "w").write("\n".join(txt) + "\n")
    print("wrote board_model_%s.json (%d parts, %d screws, %d rests, %d connectors), the DXF and height_grid_%s.txt" % (tag, len(parts), len(screws), len(model["rests"]), len(model["connectors"]), tag))


if __name__ == "__main__":
    main()
