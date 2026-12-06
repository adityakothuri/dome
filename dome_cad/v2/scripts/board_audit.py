"""Audit of the board's place in Dome A (kitV), from the STEP parts kit.py wrote. Run: .venv/bin/python v2/scripts/board_audit.py
Writes v2/pcb_envelope/board_envelope_v6.json (board V19; v5 was round 25) and board_outline_v6.step: outline, screw posts, what is under and over the board, driver access, plug travel.
Frames: STEP parts are in the dish frame (z toward the sky face; A's lid is at -z). Board frame: Xb = x + 87, Yb = y + 54.5,
heights in mm above the board's top face. CAD only: nothing here has been built or measured."""
import json
from pathlib import Path

import cadquery as cq

import board_layout as BLY

V2 = Path(__file__).resolve().parents[1]
KIT = V2 / "out" / "step" / "kitV"
V = cq.Vector
man = json.loads((KIT / "manifest.json").read_text())
CHK = json.loads((V2 / "state" / "kitV_checks.json").read_text())
LAY = (CHK.get("layout") or {}).get("file")
BL = BLY.load(LAY) if LAY else None
if not (BL and BL.get("outline")):
    raise SystemExit("kitV was not built from a V19 layout file (kit.py --V --layout=...): nothing to audit for v6")
P = {k: cq.importers.importStep(str(KIT / f"{k}.step")).val() for k in man if not k.startswith("pose_")}
brd = P["ref_board"]
bb = brd.BoundingBox()
TOP_Z, BOT_Z = bb.zmin, bb.zmax                      # lid side is -z
lidbb = P["A_lid"].BoundingBox()
ROOM = round(TOP_Z - lidbb.zmax, 2)                  # board top to the lid's inside face
XB, YB = lambda x: round(x + 87.0, 2), lambda y: round(y + 54.5, 2)
vol = lambda a, b: sum(s.Volume() for s in a.intersect(b).Solids())
FAILS = []


def check(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + "  [" + detail + "]")
    if not ok:
        FAILS.append(name)


def zone(sld):
    b = sld.BoundingBox()
    return dict(xb=[XB(b.xmin), XB(b.xmax)], yb=[YB(b.ymin), YB(b.ymax)], mm3=round(sld.Volume(), 1), z=(b.zmin, b.zmax))


top_face = min(brd.Faces(), key=lambda f: f.Center().z)
foot = lambda dz0, dz1: cq.Solid.extrudeLinear(top_face, V(0, 0, dz1 - dz0)).translate(V(0, 0, dz0 - (TOP_Z - TOP_Z)))
# outline
outer = top_face.outerWire()
pts = [(XB(v.X), YB(v.Y)) for v in outer.Vertices()]
cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
area = round(top_face.Area(), 0)
out = dict(status=f"V19 5 Dec 2026: rebuilt to the PCB session's HANDOFF_TO_CAD.md (round 39): outline {BL['outline_name']}, D {BL['D']}, 8 posts S13..S20 (S20 / S13 on brass), rests R1..R6. Layout {Path(BL['file']).name} sha256 {BL['sha256']}. Supersedes board_envelope_v5.json (round 25). Changes only by a request to the enclosure session. CAD only, nothing built", frame="Xb = enclosure x + 87, Yb = enclosure y + 54.5; Xb 0 = right end seen from behind the dish, Yb 0 = the band's lower edge (toward the packs); heights above the board's top face",
           board=dict(t=1.6, area_mm2=area, bbox_xb=[XB(bb.xmin), XB(bb.xmax)], bbox_yb=[YB(bb.ymin), YB(bb.ymax)], room_over=ROOM, room_under=3.5, sides="parts on the top (lid) side only"))
# ordered outline: walk the wire's edges
edges = outer.Edges()
out["board"]["outline_edges_xb_yb"] = sorted([[XB(e.startPoint().x), YB(e.startPoint().y), XB(e.endPoint().x), YB(e.endPoint().y)] for e in edges])

# 1. lowers in
under = cq.Solid.extrudeLinear(top_face, V(0, 0, (BOT_Z - TOP_Z) + 3.5))            # board plus 3.5 below it
worst = max(vol(brd.translate(V(0, 0, -dz)), P["A_base"]) for dz in (2, 4, 6, 8, 10, 12, 14, 16, 18, 22))
check("board lowers straight in", worst < 0.05, f"{worst:.2f} mm3")

# 2. under the board: everything of the base and the other parts inside 3.5 mm under the board
uz = []
skip = ("ref_board", "ref_board_headers", "A_lid", "A_gasket")
for k, s in P.items():
    if k in skip or k.startswith(("wing", "stand", "ref_standpart", "ref_L_", "ref_R_", "ref_starlink", "ref_hinge", "latch", "ref_screw_brd")):
        continue
    c = under.intersect(s)
    for q in c.Solids():
        if q.Volume() > 0.5:
            z = zone(q)
            uz.append(dict(what=k, xb=z["xb"], yb=z["yb"], gap_under_board=round(max(0.0, z["z"][0] - BOT_Z), 2)))
out["under_board_within_3p5"] = uz

# 3. over the board: everything inside the part room
room = cq.Solid.extrudeLinear(top_face, V(0, 0, -(ROOM - 0.01)))
oz = []
for k, s in P.items():
    if k in skip or k.startswith(("wing", "stand", "ref_standpart", "ref_L_", "ref_R_", "ref_starlink", "ref_hinge", "latch")):
        continue
    for q in room.intersect(s).Solids():
        if q.Volume() > 0.5:
            z = zone(q)
            oz.append(dict(what=k, xb=z["xb"], yb=z["yb"], from_height=round(TOP_Z - z["z"][1], 2), to_height=round(TOP_Z - z["z"][0], 2)))
out["over_board_in_part_room"] = oz

# 4. screws: positions and driver access (6 mm driver shaft straight down from the open back)
sc = []
blockers = {k: s for k, s in P.items() if (k == "A_base" or k.startswith(("ref_m8", "ref_button", "ref_vent", "ref_mc4", "ref_pi_", "ref_nvme", "ref_A0", "ref_A1", "ref_board_parts", "ref_board_headers"))) and not k.endswith(("_leads", "pi_post"))}   # V19: the board's own parts too (F301 is 4.8 mm from S13)   # leads bend aside; the Pi's heat post is bonded to the lid, so it is not there while the back is open
for k in sorted(P):
    if k.startswith("ref_screw_brd"):
        b = P[k].BoundingBox()
        x, y = (b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2
        shaft = cq.Solid.makeCylinder(3.0, 40.0, V(x, y, b.zmin - 0.05), V(0, 0, -1))
        hit = {n: round(vol(shaft, s), 1) for n, s in blockers.items() if vol(shaft, s) > 0.05}
        sm = min(BL["screws"], key=lambda q: (q["xb"] - XB(x)) ** 2 + (q["yb"] - YB(y)) ** 2)
        near = min(((q["xb"] - XB(x)) ** 2 + (q["yb"] - YB(y)) ** 2) ** 0.5 for q in BL["screws"])
        sc.append(dict(id=sm["id"] if near < 0.05 else None, xb=XB(x), yb=YB(y), post_d=7.0, hole="M3 x 6 into the post; 3.4 plated hole, no net, 6.0 pads, 7.0 keep-out (D-081)",
                       clamp="brass hex standoff M3 5 AF x 18, male 6 into an M3 x 5.7 insert in a floor pedestal; ASA sleeve 8.6 locates it, top 3.0 under the board" if sm.get("brass_standoff_required") else "M3 x 5.7 heat-set insert in the ASA post",
                       driver_blocked_by=hit))
out["screw_posts"] = sc
bad = [s for s in sc if s["driver_blocked_by"]]
check("every board screw can be reached by a straight 6 mm driver from the open back (board parts in place)", not bad and len(sc) == len(BL["screws"]) and all(q["id"] for q in sc), json.dumps(bad) if bad else f"{len(sc)} screws, ids {[q['id'] for q in sc]}")

# 5. plug travel: the six plugs on the lower edge slide in along +Yb; pull them back 6, 12 and 18 mm
plugs = P.get("ref_cab_plugs_lower_edge")
if plugs is not None:
    hit = {}
    for back in (6.0, 12.0, 18.0):
        mv = plugs.translate(V(0, -back, 0))
        for n, s in P.items():
            if (n.startswith(("ref_pi_", "ref_nvme", "ref_standoffs", "A_base", "ref_A0", "ref_A1")) or n == "ref_board") and not n.endswith(("_leads", "pi_post")):
                v = vol(mv, s)
                if v > 0.5:
                    hit[f"{n} at {back:.0f} mm back"] = round(v, 1)
    out["plug_travel"] = dict(direction="-Yb (pulled back toward the packs, over the Pi)", checked_mm=[6, 12, 18], blocked_by=hit)
    check("the lower-edge plugs have 18 mm of clear travel over the Pi", not hit, json.dumps(hit) if hit else "clear")
pp = P.get("ref_cab_plug_pi_harness")                # J1001 on the left leg's inner edge: its plug slides in along +Xb
if pp is not None:
    hit = {}
    for back in (6.0, 12.0, 18.0):
        mv = pp.translate(V(-back, 0, 0))
        for n, s in P.items():
            if (n.startswith(("ref_pi_", "ref_nvme", "ref_standoffs", "A_base", "ref_A0", "ref_A1")) or n == "ref_board") and not n.endswith(("_leads", "pi_post")):
                v = vol(mv, s)
                if v > 0.5:
                    hit[f"{n} at {back:.0f} mm back"] = round(v, 1)
    out["plug_travel_pi_harness"] = dict(direction="-Xb (pulled back toward the Pi)", checked_mm=[6, 12, 18], blocked_by=hit)
    check("the Pi harness plug (J1001) has 18 mm of clear travel", not hit, json.dumps(hit) if hit else "clear")
D = BL["D"]
ko = {q["id"]: q for q in BL["keepouts"]}
v19 = CHK.get("board_v19") or {}
out["layout"] = dict(file=BL["file"], sha256=BL["sha256"], model=BL.get("model_file"), outline=BL["outline_name"], D=D)
out["board"]["outline_xb_yb_polygon"] = BL["outline_xb_yb"]
out["board"]["corner_radius"] = BL["corner_r"]
out["rests"] = [dict(id=r["id"], xb=r["xb"], yb=r["yb"], dia=4.0, top_h=-1.6) for r in json.loads(Path(BL["file"]).read_text())["rests"]]
out["enclosure_reply"] = v19
out["rules"] = [
    f"Outline {BL['outline_name']} as drawn (outline_xb_yb_polygon), D {D}, R {BL['corner_r']} at every vertex. Inner side walls at Xb -26.2 / 200.2 (10.2 mm from the band ends); lid side bosses 1.8 mm outside Xb -16 / 190; A's top-corner facets cut to 18.5 mm for this outline (2.2 mm to the band's top corners, 1.15 to the tab stub at (190, 79.74)).",
    "Posts: the 8 of D-081 (S14..S19 on M3 x 5.7 inserts in ASA posts, S20 / S13 on brass standoffs to floor inserts). Every post top at the board underside; every screw reachable by a straight 6 mm driver with the board's parts in place.",
    "Rests R1..R6 of the layout (4 mm, flat, no preload). The round-25 rest (128.34, 20.25) is gone.",
    f"Lid: {round(ROOM, 2)} mm from the board top to the lid's inside face (tallest part 15.0). The lid carries the two stepped FET blocks and the L101 / L1001 pedestals from the layout, with gap pads.",
    "Wall ports over the band (MC4 pair, panel button) sit 0.7 mm above the board top (no board part under them) and are fitted after the board, from outside. Nothing else of the enclosure overhangs the outline.",
    f"Keep-outs held as the handoff gives them: {', '.join(ko)}. Ethernet runs under the band via (38, 28.5, h -21.2), {v19.get('eth_to_S20_axis_mm')} mm from S20's axis.",
    "Underside: 3.0 mm free under the outline except the posts, rests and the AudioMoth socket's strain relief (Xb 171..174, Yb 27.5..33.5).",
    "Not verified: any real part, the board's stiffness between posts, heat. CAD only."]
(V2 / "pcb_envelope" / "board_envelope_v6.json").write_text(json.dumps(out, indent=1))
ob = cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(a, b, -1.6) for a, b in BL["outline_xb_yb"]], close=True), [], V(0, 0, 1.6))
ob = cq.Workplane(obj=ob).edges("|Z").fillet(BL["corner_r"]).val()
cq.exporters.export(cq.Workplane(obj=ob), str(V2 / "pcb_envelope" / "board_outline_v6.step"))
print("area", area, "room over", ROOM, "under zones", len(uz), "over zones", len(oz), "FAILS", FAILS)
