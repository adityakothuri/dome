"""Round 38 (5 Dec 2026): CAD package for the enclosure from one layout, in the board frame (written from the V18 package's format, now as a tracked
script). Inputs: the layout, the parts dump of dump_parts.py, the outline file named by the layout. Writes board_model_<TAG>.json and
board_outline_<TAG>_boardframe.dxf (layers EDGE, HOLES, RESTS, FIDUCIALS, CABLE_KEEPOUT).

  .venv/bin/python scripts/cad_package/dump_parts.py state/placement/layout_V19_D89.75.json out/cad_V19/parts_dump.json
  .venv/bin/python scripts/cad_package/make_cad_package.py state/placement/layout_V19_D89.75.json out/cad_V19/parts_dump.json out/cad_V19 V19
"""
import json
import os
import sys

ROOT = os.path.expanduser("~/dome-a-pcb")
CONNECTORS = [
    dict(ref="J201", what="PV in, Mini-Fit Jr 2x3 right-angle, plug from +Yb (slides into the PV notch Xb -16..2.6, Yb 0.5..24)"),
    dict(ref="J301", what="pack A1, Mini-Fit Jr 2x2 RA, plug from -Yb"),
    dict(ref="J321", what="pack A2, Mini-Fit Jr 2x2 RA, plug from -Yb"),
    dict(ref="J401", what="dock R, Mini-Fit Jr 2 RA, plug from -Yb"),
    dict(ref="J431", what="dock L, Mini-Fit Jr 2 RA, plug from -Yb"),
    dict(ref="J1201", what="Starlink out, JST VH B2PS-VH 2 pin (body 7.86 x 10.9 x 8.5 mm), plug from -Yb"),
    dict(ref="J1001", what="Pi harness, Micro-Fit 43045-2001 20 pin, plug from -Xb"),
    dict(ref="J1401/J1402", what="AudioMoth, JST GH top entry"),
    dict(ref="J1701", what="panel button/LED, JST GH top entry"),
    dict(ref="J101/J102/J402/J432", what="pack NTC leads, JST GH top entry"),
]
# cable keep-outs the enclosure must respect (state/calcs/cable_clash_V10.md); h above the board top
CABLE_KEEPOUTS = [
    dict(id="PV_PLUG_AND_LEADS", rect=[-16.0, 0.5, 2.6, 60.0], h=[0.4, 11.6],
         rule="PV plug (J201 mate) and its two inner leads to the MC4 bulkheads (Yb 31.9 / 56.9 on the right wall): stay at Xb <= 2.6; no other cable crosses this box"),
    dict(id="ETH_NOT_OVER_PV", rect=[-16.0, 0.0, 20.0, 89.75], h=[0.0, 16.5],
         rule="the Pi Ethernet cable never runs over the board for Xb < 20, Yb > 0 (the PV side); it leaves its plug (Xb 29..46.8, Yb -21.5..-7) toward +Yb and goes UNDER the band"),
    dict(id="ETH_UNDER_BAND", rect=[29.0, -7.0, 62.0, 31.1], h=[-26.0, -4.2],
         rule="Ethernet cable path under the band: centre line at h -7.7 or lower once under the board (board underside h -1.6, cable r 2.6), to the grommet at Xb 56.9..60.5, Yb 28.5, h -21.2"),
    dict(id="POST_S20_CABLE", center=[49.8, 21.0], radius=6.1, h=[-26.0, -1.6],
         rule="no cable centre line within 6.1 mm of post S20's axis (post r 3.5 + Ethernet r 2.6). The kitV stand-in passes 0.7 mm from it: re-route via (38, 4.5) -> (38, 28.5) -> grommet (7.5 mm from the axis)"),
    dict(id="PI_PLUG_ROOM", rect=[27.5, -60.0, 47.0, -4.0], h=[-4.7, 13.0],
         rule="the Pi's own plug room (CAD_SYNC exchange 70): no board, post or cable other than the Pi's plugs; the right leg stops at Xb 20"),
]


def dxf(lines_, circles, out):
    s = ["0", "SECTION", "2", "ENTITIES"]
    for layer, (x0, y0), (x1, y1) in lines_:
        s += ["0", "LINE", "8", layer, "10", "%.3f" % x0, "20", "%.3f" % y0, "11", "%.3f" % x1, "21", "%.3f" % y1]
    for layer, (x, y), r in circles:
        s += ["0", "CIRCLE", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y, "40", "%.3f" % r]
    s += ["0", "ENDSEC", "0", "EOF"]
    open(out, "w").write("\n".join(s) + "\n")


def main():
    lay, dump, outdir, tag = sys.argv[1:5]
    L = json.load(open(lay))
    d = json.load(open(dump))
    od = json.load(open(os.path.join(ROOT, L["outline_file"])))
    H = L["board"]["h"]
    ev = lambda v: float(eval(str(v).replace("D", "(%r)" % H))) if isinstance(v, str) else float(v)
    poly = [[ev(x), ev(y)] for x, y in od["polygon"]]
    parts = [dict(ref=p["ref"], kind=p["kind"], side=p["side"], xb0=round(p["body"][0], 2), yb0=round(p["body"][1], 2), xb1=round(p["body"][2], 2),
                  yb1=round(p["body"][3], 2), height_mm=p["h"]) for p in d["parts"] if p.get("body")]
    tallest = sorted(({"ref": p["ref"], "h": p["height_mm"]} for p in parts if (p["height_mm"] or 0) >= 5.0), key=lambda t: -t["h"])
    os.makedirs(outdir, exist_ok=True)
    model = dict(
        name="Dome A core board, floorplan %s (layout %s)" % (tag, os.path.basename(lay)),
        status="Outline V10 OWNER-APPROVED (Adi, 5 Dec 2026, DECISIONS D-080); the enclosure must confirm it (it reaches beyond the V9 envelope strips) and the 8 posts. Parts unchanged from V18 round 37b.",
        frame="Board frame Xb/Yb in mm, seen from the part (top) side: Xb grows to the LEFT when viewed from the part side (Xb 0 = right end seen from behind the dish), Yb 0 = band lower edge (toward the packs), Yb up. Enclosure frame: x = Xb - 87, y = Yb - 54.5. Heights are above the board's top face. DO NOT MIRROR: use these numbers as given.",
        board=dict(thickness_mm=1.6, layers=4, outline_file=L["outline_file"], D=H, outline_xb_yb=poly, owner_approval=od.get("owner_approval"), envelope_extension=od.get("envelope_extension")),
        screws=[dict(id=s["id"], xb=s["xb"], yb=s["yb"], hole_mm=3.4, keepout_mm=7.0) for s in L["screws"]],
        rests=[dict(id=r["id"], xb=r["xb"], yb=r["yb"], dia_mm=4.0, note="board rest under the board (support only): " + str(r.get("for", ""))) for r in L["rests"]],
        fiducials=[dict(id=f["id"], xb=f["xb"], yb=f["yb"]) for f in L.get("fiducials", [])],
        lid_steps=L["enclosure"].get("lid_steps", []), pedestals=L["enclosure"].get("pedestals", []),
        connectors=CONNECTORS, cable_keepouts=CABLE_KEEPOUTS, parts=parts, tallest=tallest)
    json.dump(model, open(os.path.join(outdir, "board_model_%s.json" % tag), "w"), indent=1)
    ln = [("EDGE", tuple(poly[i]), tuple(poly[(i + 1) % len(poly)])) for i in range(len(poly))]
    for k in CABLE_KEEPOUTS:
        if "rect" in k:
            x0, y0, x1, y1 = k["rect"]
            ln += [("CABLE_KEEPOUT", a, b) for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))]
    cs = [("HOLES", (s["xb"], s["yb"]), 1.7) for s in L["screws"]] + [("HOLES", (s["xb"], s["yb"]), 3.5) for s in L["screws"]]
    cs += [("RESTS", (r["xb"], r["yb"]), 2.0) for r in L["rests"]] + [("FIDUCIALS", (f["xb"], f["yb"]), 0.5) for f in L.get("fiducials", [])]
    cs += [("CABLE_KEEPOUT", tuple(k["center"]), k["radius"]) for k in CABLE_KEEPOUTS if "center" in k]
    dxf(ln, cs, os.path.join(outdir, "board_outline_%s_boardframe.dxf" % tag))
    print("wrote board_model_%s.json (%d parts, %d screws, %d rests) and the DXF" % (tag, len(parts), len(model["screws"]), len(model["rests"])))


if __name__ == "__main__":
    main()
