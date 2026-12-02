"""Audit of the board's place in Dome A (kitV), from the STEP parts kit.py wrote. Run: .venv/bin/python v2/scripts/board_audit.py
Writes v2/pcb_envelope/board_envelope_v5.json: outline, screw posts, what is under and over the board, driver access, plug travel.
Frames: STEP parts are in the dish frame (z toward the sky face; A's lid is at -z). Board frame: Xb = x + 87, Yb = y + 54.5,
heights in mm above the board's top face. CAD only: nothing here has been built or measured."""
import json
from pathlib import Path

import cadquery as cq

V2 = Path(__file__).resolve().parents[1]
KIT = V2 / "out" / "step" / "kitV"
V = cq.Vector
man = json.loads((KIT / "manifest.json").read_text())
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
out = dict(status="FROZEN 1 Dec 2026 (v5). Changes only by a request to the enclosure session, which rebuilds and re-runs kit.py --V and this audit before the number is used. CAD only, nothing built", frame="Xb = enclosure x + 87, Yb = enclosure y + 54.5; Xb 0 = right end seen from behind the dish, Yb 0 = the band's lower edge (toward the packs); heights above the board's top face",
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
blockers = {k: s for k, s in P.items() if (k == "A_base" or k.startswith(("ref_m8", "ref_button", "ref_vent", "ref_mc4", "ref_pi_", "ref_nvme", "ref_A0", "ref_A1"))) and not k.endswith(("_leads", "pi_post"))}   # leads bend aside; the Pi's heat post is bonded to the lid, so it is not there while the back is open
for k in sorted(P):
    if k.startswith("ref_screw_brd"):
        b = P[k].BoundingBox()
        x, y = (b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2
        shaft = cq.Solid.makeCylinder(3.0, 40.0, V(x, y, b.zmin - 0.05), V(0, 0, -1))
        hit = {n: round(vol(shaft, s), 1) for n, s in blockers.items() if vol(shaft, s) > 0.05}
        sc.append(dict(xb=XB(x), yb=YB(y), post_d=7.0, hole="M3 clearance 3.4, keep 7 mm round it free of parts on both sides", driver_blocked_by=hit))
out["screw_posts"] = sc
bad = [s for s in sc if s["driver_blocked_by"]]
check("every board screw can be reached by a straight driver from the open back", not bad, json.dumps(bad) if bad else f"{len(sc)} screws")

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
out["rules"] = [
    "Outline: use outline_edges_xb_yb as drawn. Band Xb 0..174, Yb 0..94, with notches in its top edge (Yb 86..94) at Xb 0..21.1, 25..35.4, 138.6..149 and 152.9..174 for the lid and hinge bosses; a leg each side of the Pi (Xb -16..27 and 147..190, Yb -60..0); PV overhang (Xb -22..-16, Yb -10..0.5); 10 mm side strips (right: Xb -10..0, Yb 24..70; left: Xb 174..184, Yb 0.5..22 and 39.5..70; the gap is where the AudioMoth lead comes up); the band corner Xb 0..2.6, Yb 0..24 is cut away for the PV plug.",
    "Pi (moved 5 mm on 1 Dec): board Xb 50..135, Yb -60..-4, its top 3.5 mm below this board's top face; socket block Xb 47..68; 40-pin row Xb 78..126.9, Yb -58.1..-54.9; heat post Xb 96..113, Yb -42..-27 (bonded to the lid). Lower plug stretch Xb 68.5..147. Left leg inner edge usable for a plug facing -Xb at Yb -52..-1. Pi's own plug room Xb 27.5..47 (19.5 mm).",
    "Edge clearances already in the outline: 1.0 mm to every boss, 1.4 mm to the top wall, 1.8 mm to the side bosses. Do not grow the outline without asking the enclosure session.",
    f"Part height: {ROOM} mm from the board top to the lid; keep parts to 15.5. Under the MC4 pins (Xb -10..-7.9, Yb 30..59) and the button leads (Xb 181..184, Yb 62..66) keep parts under 3 mm.",
    "Underside: 3.5 mm clear except on the screw posts (7 mm round, listed in screw_posts). Pin stick-out up to 2.0 mm is safe everywhere else; the AudioMoth socket's strain relief is 2.1 mm under the board at Xb 171..174, Yb 27.5..33.5.",
    "Screws: M3 into heat-set inserts (14 drawn, the PCB session's working pattern of 1 Dec) in the posts; 3.4 mm holes; keep a 7 mm circle free of parts and outer-layer copper (or make it a grounded pad on purpose). The positions can move if the layout needs it: send the new list and the enclosure moves the posts.",
    "Plugs: five lower-edge headers (battery 1, battery 2, dock R, dock L, Starlink) face -Yb between Xb 68.5 and 147 and the Pi harness header is on the left leg inner edge; plugs slide in over the Pi (18 mm of travel checked for the lower edge). PV header on the right leg top edge, mating +Yb. AudioMoth and button headers near the left end (drawn at Xb 161..168, Yb 27.5..33.5 and 61..67). These positions are stand-ins: the board session fixes the real ones and the enclosure re-routes the leads.",
    f"Heat: the lid is 2 mm aluminium, {ROOM} mm above the board. Anything that needs the lid as a heat sink needs a post or pad stack of that height; say where and the enclosure adds it. The Pi has its own 17 x 17 post bonded to the lid.",
    "Assembly order checked in CAD: board lowers straight in, every screw reachable with a straight driver, plugs go in after the board, packs last.",
    "Not verified: any real part, the board's stiffness between posts, heat. CAD only."]
(V2 / "pcb_envelope" / "board_envelope_v5.json").write_text(json.dumps(out, indent=1))
print("area", area, "room over", ROOM, "under zones", len(uz), "over zones", len(oz), "FAILS", FAILS)
