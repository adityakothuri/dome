"""Dome v2 kit: the detailed model of the arrangement Adi approved on 29 Nov (D19; block model in prelim_tedx3.py).

A (seen from behind): board band 174 x 66.5 across the top over the dish back, Pi + NVMe Base Duo lying across below it,
the 84 Wh bar battery (PR-CU-R567, 210 x 72 x 28) across the bottom. A wing each side with one LF-H pack lying flat,
a six-pin magnetic dock, a tongue and two flush M3 screws through tabs on the wing's lid.

What this adds to the block model:
- real split: base tub, 0.6 mm flat gasket on the wall top and boss tops, 2.0 mm lid (aluminium for the field, printable
  for a prototype) with the Geologic DOME logo; back chamfer = lid thickness so the split line is the chamfer's edge
- lid screws (M3 countersunk into inserts): bosses hang from the walls on 45 degree gussets, two posts stand in the bays
  beside the Pi. None over the bar: nothing may overhang it by more than its 1.25 mm end clearance or it cannot drop in
- Pi bosses (M2.5 inserts, they reach down into holes in the latch plate), board posts, battery rails
- the v1 dish lock: v41 latch plate under A, v41 nose blocks, rails under the dish's flank lips cut from Starlink's STEP
- ports at datasheet sizes (refs/connectors/PARTS.md)

Run: .venv/bin/python v2/scripts/kit.py [--no-dish] [--no-render] [--no-lock]
Frame: script space is d space (z = d = mm behind the recess floor); parts are exported in the true dish frame.
"""
import json
import sys

FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]
PI_RISE = 5.0 if any(f in FLAGS for f in ("--U", "--V", "--W")) else 0.0   # Adi: Pi held up toward the board's level. 5 mm is the most the leads crossing over it allow (its 2x20 socket and its USB block must stay under them); the board's top is then 5.1 above the Pi's
sys.argv = [sys.argv[0], "across"]
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import prelim_vert as PV  # noqa: E402
import kit_refs as KR  # noqa: E402

BA, box, WALL, FLOOR = PV.BA, PV.box, PV.WALL, PV.FLOOR
V2, ROOT, V = PV.V2, PV.ROOT, cq.Vector
CHECKS, check = PV.CHECKS, PV.check
sys.path.insert(0, str(ROOT / "scripts"))
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)


def hmax(x0, x1, y0, y1):
    m = (XS[None, :] >= max(x0, -130)) & (XS[None, :] <= min(x1, 130)) & (YS[:, None] >= max(y0, PV.YB)) & (YS[:, None] <= y1)
    return float(H[m].max()) if m.any() else 0.0


# ---------------------------------------------------------------- plan
VAR_W = "--W" in FLAGS                           # variant of V: ONE pack in A, board legs run down both sides of the Pi and the pack (Adi, 30 Nov: limit A's size)
VAR_V = "--V" in FLAGS or VAR_W                           # variant of U: wing packs on edge beyond the dish's side edge instead of flat on the dish back (Adi, 30 Nov)
VAR_U = "--U" in FLAGS or VAR_V                           # variant: two LF-H packs flat in A instead of the bar, U-shaped board with a leg each side of the Pi (Adi, 30 Nov)
NAME = "kitW" if VAR_W else "kitV" if VAR_V else "kitU" if VAR_U else "kit"
A_HALF = 115.8 if VAR_U else 110.6                                   # 221.2 wide: the 210 mm bar, 3 mm at each end (1.5 oversize + 1.25 clear per end), 2.6 walls
BRD_DEPTH = (50.0 if "--W" in FLAGS else 95.0 if "--V" in FLAGS else 94.0 if "--U" in FLAGS else 97.0)   # V: 95, the PCB session's FINAL (round 25, 3 Dec; 94 put post S5 on the battery monitor)                                 # PCB session, 30 Nov, round 4: working depth (66.5, then 92); 92 is not shown to be reachable
import os  # noqa: E402
import board_layout as BLY  # noqa: E402
BL = None                                        # --layout=<file> (or BOARD_LAYOUT): read D, posts, rests and the lid heat parts from the PCB session's floorplan file
_lf = next((f.split("=", 1)[1] for f in FLAGS if f.startswith("--layout=")), os.environ.get("BOARD_LAYOUT"))
if _lf and VAR_V and not VAR_W:
    BL = BLY.load(_lf)
    if BL["superseded"]:
        raise SystemExit(f"{_lf} is marked superseded: {BL['superseded']}")
    BRD_DEPTH = BL["D"]
Y_TOP, Y_BOT = -54.5 + BRD_DEPTH + 4.0, -192.5 - (1.6 if (VAR_V and not VAR_W) else 0.0)   # V: 1.6 mm more at the bottom for the lid's hook lip (critic S1, 1 Dec)
LIP = dict(root=1.9, land=2.3, gap=0.15)          # bottom wall 4.2 thick: the outer 1.9 carries a 45 degree lip over the lid's bevelled edge, the inner 2.3 is the gasket land
Y_PLAT = -8.0                                    # above this line A's underside is one flat step over the dish's highest point
WING_W = 77.2
WING_X = (A_HALF + 0.6, A_HALF + 0.6 + WING_W)
PLATE = PV.PLATE                                 # top of the latch plate zone under A
PI_SHIFT = 18.0                                  # U variants: the turned Pi's move toward +x. 23 until 1 Dec; 18 gives the board's lower plug stretch 5 mm more (PCB session, round 17)
PI_DY = -13.0                                    # 1 mm more than the block model: the Pi's HDMI and USB-C shells overhang its edge toward the bar
PI_TOP = PV.PI_TOP
_bx, _by = (-105.0, 105.0), (-187.5, -115.5)
_b0 = max(hmax(_bx[0] - 2.5, _bx[1] + 2.5, _by[0] - 2.5, _by[1] + 2.5) + 1.0 + FLOOR + 0.5, PV.PI_D0)
BAT = dict(x=_bx, y=_by, d=(_b0, _b0 + 28.0))
BAT_NEED = BAT["d"][1] + 2.0
if VAR_U:                                        # two LF-H packs, 110 x 71 x 39 each (worst case 111.6 x 72.5 x 39.6), side by side on a 1.6 mm floor
    _b0 = max(hmax(-113.0, 113.0, -190.0, -116.0) + 1.0 + 1.6 + 0.3 + 0.5, PV.PLATE + 1.6 + 0.3)     # + 0.5: the shell's fitted flank plane sits a little above the measured dish at the packs' upper outer corners
    BAT = dict(x=(-110.9, 110.9), y=(-188.65, -117.65), d=(_b0, _b0 + 39.0))
    PACKS = [dict(x=(0.9, 110.9), y=BAT["y"]), dict(x=(-110.9, -0.9), y=BAT["y"])]         # 0.3 mm from the tongue slots' backing plates at the worst case
    BAT_NEED = _b0 + 39.6 + 0.3
if VAR_W:                                        # one pack, centred: it sits wholly over the recess floor, so no flank corner under it
    _b0 = max(PV.PLATE, PV.HANG_SKIN) + 1.6 + 0.3     # the lower half of the pack hangs below the dish's edge, where A's skin is at its own level
    BAT = dict(x=(-55.0, 55.0), y=(-188.65, -117.65), d=(_b0, _b0 + 39.0))
    PACKS = [dict(x=BAT["x"], y=BAT["y"])]
    BAT_NEED = _b0 + 39.6 + 0.3
if VAR_V and not VAR_W:
    BAT_NEED += 0.6                              # lid 1.5 mm over a nominal pack, 0.9 over a worst-case one: room for a 2 mm soft pad at 25 to 55 % squeeze (critic 1)
PLAT_FLOOR = 2.0                                 # the flat step is a plain 2 mm floor
PLATEAU = hmax(-A_HALF - 2, A_HALF + 2, Y_PLAT - WALL, Y_TOP + 2) + 1.0
BRD = dict(x=(-87.0, 87.0), y=(-54.5, Y_TOP - 4.0))
BRD_D0 = max(PLATEAU + PLAT_FLOOR, max(hmax(BRD["x"][0], BRD["x"][1], BRD["y"][0], Y_PLAT), PV.TUNNEL["top"]) + 1.0 + FLOOR) + 3.5
BRD_AREA = (BRD["x"][1] - BRD["x"][0]) * (BRD["y"][1] - BRD["y"][0])
# U (Adi, 30 Nov: "there is nothing on top of the Pi ... U shaped around it"): a leg each side of the Pi, nothing over it. R1 (board over the Pi's low end) was built and refused.
LEGS = [dict(x=(60.0, 103.0), y=(-114.5, -54.5)), dict(x=(-103.0, -60.0), y=(-114.5, -54.5)), dict(x=(-109.0, -102.5), y=(-64.5, -54.5))] if VAR_U else []   # last: the right overhang grown 6 mm for the PV header (PCB U4)
if VAR_W:
    LEGS = [dict(x=(60.0, 103.0), y=(-187.5, -54.5)), dict(x=(-103.0, -60.0), y=(-187.5, -54.5))]
if VAR_V and not VAR_W:                          # board audit, 1 Dec: 10 mm side strips beside the band's lower part (free room between the band and the wall ports); the left one is split
    LEGS += [dict(x=(87.0, 97.0), y=(-54.5, -33.0)), dict(x=(87.0, 97.0), y=(-15.0, 15.0)), dict(x=(-97.0, -87.0), y=(-30.5, 15.0))]   # where the AudioMoth lead comes up past the board's edge
POST_HOLE = dict(x=(-34.0, -15.0), y=(-91.5, -72.5))            # for the Pi processor's heat post
BRD_AREA += sum((l["x"][1] - l["x"][0]) * (l["y"][1] - l["y"][0]) for l in LEGS)
LID_T, GASKET = 2.0, 0.6
A_IN = max(BRD_D0 + 1.6 + 15.5, BAT_NEED, PI_TOP + PI_RISE + 0.5)          # lid's inside face: 15.5 over the board top (fuse holder 15.0)
WALLTOP = A_IN - GASKET
A_TOP = A_IN + LID_T
WING_YTOP = Y_BOT + (154.0 if VAR_V else 156.0)   # V: 1.6 wall + 0.5 + 0.75 + 140 pack + 0.75 + 9 mm for the leads to turn + 1.6 wall       # V: the dock sits in the wing's neck beside the pack, not above it, so the wing is only as tall as its pack
WPK = dict(x=(WING_X[0] + 3.1, WING_X[0] + 74.1), y=(Y_BOT + 3.1, Y_BOT + 113.1))
WPK_D0 = hmax(WPK["x"][0] - 1.5, 130.5, WPK["y"][0], WPK["y"][1] + 1.5) + 1.0 + 1.6 + 0.3
WLID_T = 1.6
WING_TOP = max(WPK_D0 + 39.6 + 0.3 + WLID_T, A_TOP)                         # flush with A's back
DOCK = dict(y=(WING_YTOP - 40.5, WING_YTOP - 2.5), d=22.0)
if VAR_V:
    DOCK = dict(y=(-106.0, -68.0), d=22.0)       # as low as A's packs allow: the carrier's lower post must clear them
GAP_ON = 6.0                                     # the wing comes on sideways: its connector nose is 3.2 long and the pins stand 2.9 out of A
BACK_CH, WING_FACET, R_OUT = (1.0 if (VAR_V and not VAR_W) else LID_T), 34.0, 3.5   # V: 1 mm, so the 2 mm lid keeps a 1 mm square edge (a 2 mm bevel left a knife edge; critic 9)                     # R 3.5: the worst-case pack corner does not fit inside a 7 mm round
PORT_D = (PLATEAU + PLAT_FLOOR + WALLTOP) / 2
USB_D = 24.0                                     # AudioMoth socket centre height (V): low on the side wall, under the flat step
PORT_Y = ((-43.0, -18.0) if VAR_W else (-22.6, 2.4) if VAR_V else (-23.6, 1.4) if VAR_U else (-26.6, -1.6))                           # right wall: the MC4 pair at its 25 mm minimum pitch, just above the wing
PORT_L = dict(m8=-48.0, vent=-34.5, button=-20.5) if VAR_W else dict(m8=-24.0, vent=-3.5, button=9.5) if VAR_V else dict(m8=-27.5, vent=-14.5, button=-0.5)  # left wall: AudioMoth socket, vent, button
TAB_Y, TONGUE_Y = ((-80.0,) if (VAR_V and not VAR_W) else () if VAR_V else (-58.0,)), (-178.0, -104.0)   # V: the lock screw is back (critic 3); the side cover fills the notch when A is alone     # one optional lock screw per wing; two tongues, the upper one with a click bump
TAB_REACH, TAB_T = 7.0, 3.5
LID_SCREWS = [(96.0, "top"), (-96.0, "top"), (-74.25, "top"), (55.25, "top"), (104.2, 20.0, "side"), (-104.2, 20.0, "side"), (104.2, -46.0, "side"), (-104.2, -46.0, "side"), (84.0, -108.0, "post"), (-84.0, -108.0, "post")]   # top-wall bosses at the PCB session's Xb 12.55 and 142.5
A_FACET = 22.0                                   # plan facet on A's top corners (V)
# kickstand (V): a plate on A's back between the two wings, on two Southco E6-10-224R-50 constant-torque hinges (the TEDx hinge, as measured 18 Nov:
# each leaf 37.8 wide with two holes 17.8 apart, hole rows 14 from the axis, flat back, 10 mm barrel wholly on the other face, axis 5.0 above the mounting face)
STAND = dict(hx=80.0, leaf_w=37.8, leaf_len=20.0, leaf_t=3.0, hole_dx=8.9, row=14.0, barrel_r=5.0, axis_h=5.0, t=6.0, block_t=10.0, web=10.5, plate_top=-60.0, rail_w=40.0, bottom_gap=2.0, open_deg=100.0, spacer=5.0)   # TEDx layout: plate low on A's back, a rail up each side to its hinge
# wing pack (V): BatterySpace product 266, 12.8 V 6.6 Ah 84 Wh, 16 A, 140 x 56 x 65, 816 g (vendor page, 30 Nov); no tolerance stated: 1.5 mm oversize assumed on each size
WPACK = dict(across=56.0, along=140.0, deep=65.0, tol=0.75, wh=84.48)
Y_AX = (Y_TOP - WALL - 8.4 + 4.4) - STAND["row"]   # the fixed leaves' screws go through the lid into bosses on A's top wall
SFA = A_TOP + (STAND["spacer"] if (VAR_V and not VAR_W) else 0.0)   # face the hinges' fixed leaves sit on
HINGE_X = [sg * (STAND["hx"] + dx) for sg in (1, -1) for dx in (-STAND["hole_dx"], STAND["hole_dx"])]
if VAR_U:                                        # no posts in the bays (the legs are there): side bosses instead; top bosses provisional
    LID_SCREWS = ([(56.8, "top"), (-56.8, "top")] + [(x, "hinge") for x in HINGE_X] if VAR_V else [(A_HALF - 14.6, "top"), (-(A_HALF - 14.6), "top"), (-40.0, "top"), (40.0, "top")]) + [(sg * (A_HALF - 6.4), yy, "side") for sg in (1, -1) for yy in ((-62.0, -92.5) if VAR_W else (-40.0, -92.5) if VAR_V else (-46.0, -92.0))]     # the right-hand boss at y -40 is back: the PV plug moved to the right leg's top edge (1 Dec)
BRD_CUTS = []
if VAR_V and not VAR_W:                          # board audit, 1 Dec: the six bosses on the top wall overhang the board's top edge; without these notches it cannot be lowered in
    _n0 = Y_TOP - WALL - 8.4 - 1.0
    BRD_CUTS = [dict(x=(x - 5.2, x + 5.2), y=(_n0, Y_TOP)) for x in (56.8, -56.8)] + [dict(x=(65.9, 120.0), y=(_n0, Y_TOP)), dict(x=(-120.0, -65.9), y=(_n0, Y_TOP)), dict(x=(-87.0, -84.4), y=(-54.0, -30.5))]   # last: the PCB session's own corner cut for the PV plug (its option b)
_B = lambda xb, yb: (xb - 87.0, yb - 54.5)
BRD_SCREWS = [_B(*p) for p in ((34.2, 8.0), (158.82, 8.0), (3.5, 35.0), (170.5, 30.0), (3.5, 93.5), (170.5, 93.5), (60.0, 93.5), (107.2, 92.7), (94.75, 40.25))]   # PCB session R4_min: eight screws and the ninth post
BRD_RESTS = [_B(*p) for p in ((6.0, 17.75), (59.36, 10.67), (98.0, 20.25))]
BRD_HEADERS = [(-78.5, -45.4), (-26.5, 10.2), (59.0, 81.4)]                                                             # its header groups on the lower edge (x spans)
if VAR_U:                                        # provisional pattern for the U outline; the PCB session has not packed it yet
    BRD_SCREWS = [_B(*q) for q in ((3.5, 22.0), (170.5, 22.0)) + (((-5.0, 66.0), (170.5, BRD_DEPTH - 14.0), (40.0, BRD_DEPTH - 3.5), (118.0, BRD_DEPTH - 3.5)) if VAR_V and not VAR_W else ((3.5, BRD_DEPTH - 3.5), (170.5, BRD_DEPTH - 3.5))) + ((87.0, BRD_DEPTH - 3.5), (-12.5, -56.5), (23.5, -56.5), (150.5, -56.5), (186.5, -56.5))] + ([_B(*q) for q in ((-12.5, -129.0), (23.5, -129.0), (150.5, -129.0), (186.5, -129.0))] if VAR_W else [])
    if VAR_V and not VAR_W:                      # two more under the plug row on the band's lower edge: nothing held that 170 mm edge while six plugs are pushed in
        BRD_SCREWS += [_B(71.5, 31.5), _B(183.5, -8.0), _B(107.0, 29.5)]   # PCB session's working pattern of 1 Dec (rounds 16b, 17): not final
        BRD_SCREWS = [_B(6.5, 28.0) if q == _B(3.5, 22.0) else _B(170.5, 12.0) if q == _B(170.5, 22.0) else q for q in BRD_SCREWS]
    BRD_RESTS = []
    if VAR_V and not VAR_W:                      # PCB session FINAL, round 25 (3 Dec, ~/dome-a-pcb/state/placement/FINAL_HANDOFF.md): its 14 posts S1..S14 and three rests under headers
        BRD_SCREWS = [_B(*q) for q in ((179.7, 44.5), (-5.0, 66.0), (170.5, BRD_DEPTH - 14.0), (40.0, BRD_DEPTH - 3.5), (122.75, 91.75), (87.0, BRD_DEPTH - 3.5), (-12.5, -56.5),
                                       (23.5, -56.5), (150.5, -56.5), (186.5, -56.5), (66.3, 33.0), (183.5, -8.0), (105.09, 29.5), (14.2, 14.0))]
        BRD_RESTS = [_B(*q) for q in ((128.34, 20.25), (141.6, 28.25), (-4.71, -10.75))]
        if BL:                                   # from the PCB session's file, not typed in
            BRD_SCREWS = [(x, y) for _, x, y in BL["posts"]]
            BRD_RESTS = [(x, y) for _, x, y in BL["rests"]]
# PCB session FINAL headers (courtyards, Xb0, Xb1, Yb0, Yb1). Lower edge: plug from -Yb, mating face at Yb0. Pi harness J1001: plug from -Xb, face at Xb0. Small GH headers: top entry
HDR = dict(dockR=(71.55, 77.95, 3.0, 25.25), star=(89.75, 98.61, 4.80, 22.05), bat1=(108.74, 119.0, 3.0, 25.25), bat2=(129.34, 139.6, 3.0, 25.25), dockL=(140.6, 147.0, 3.0, 25.25),
           pi=(151.5, 165.17, -51.5, -16.34), pv=(-12.21, 2.6, -24.75, 0.5))
HDR_SMALL = dict(ntcA1=(99.74, 106.7, 1.0, 7.6), ntcA2=(120.59, 127.55, 1.0, 7.6), ntcR=(60.42, 67.38, 4.72, 11.32), ntcL=(152.52, 159.48, 4.97, 11.57), button=(155.0, 166.96, 79.2, 85.8),
                 am_in=(167.55, 178.25, -5.6, 1.0), am_pi=(150.75, 163.95, -5.6, 1.0))
PI_HOLES = [(-51.5, -110.0 + 0.0), (6.5, -110.0), (-51.5, -61.0), (6.5, -61.0)]                            # Pi 5 pattern 58 x 49, in the across stack moved by PI_DY (already included)
V41 = dict(adapter="step/dome_A_v41_adapter.step", base="step/dome_A_v41_base.step", outline=[(-43.5, -2.0), (43.5, -2.0), (120.0, -149.0), (-120.0, -149.0)],
           nose_x=(19.0, 41.0), nose_y=(-3.0, 12.5), arm=(19.5, 46.0, -48.5, -42.0), relief=1.8, screws=[(51.5, -38.0), (77.0, -87.0)])
LOGO = dict(w=120.0, depth=0.3, y=-88.0)
CLEAR = 0.4                                      # clearance to the dish in every direction for the rails


def keepout(raise_floor, grow):
    ko = PV.keepout(FLOOR if raise_floor else 0.0, grow).cut(box(-400, 400, Y_PLAT - grow, 300, -60, 300))   # the fitted flank planes are not valid above the recess: the flat step replaces them there
    return ko.fuse(box(-400, 400, Y_PLAT - grow, 90, -60, PLATEAU + (PLAT_FLOOR if raise_floor else 0.0))).clean()


def pi_tf(sld):
    """U variants (PCB session U4, 30 Nov): the Pi is turned half a turn so its sockets face right, moved 23 mm left and 2 mm toward the packs."""
    if not VAR_U:
        return sld
    c = V(-12.5, -84.5, 0)
    return sld.rotate(c, c + V(0, 0, 1), 180).translate(V(PI_SHIFT, -2.0, PI_RISE))


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def tri_prism(p0, p1, p2, along):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(*p0), V(*p1), V(*p2)], close=True), [], V(*along))


def a_solid(off, d0, d1):
    s = cq.Workplane(obj=box(-A_HALF + off, A_HALF - off, Y_BOT + off, Y_TOP - off, d0, d1)).edges("|Z").fillet(1.5).val()
    if VAR_V:                                    # big 45 degree facets on A's two top corners (nothing is in them); the wall keeps its thickness along the facet
        k = A_HALF + Y_TOP - A_FACET - off * 1.41421
        for sg in (1, -1):
            s = s.cut(PV.prism([(sg * (k - Y_TOP - 5), Y_TOP + 5), (sg * (A_HALF + 5), Y_TOP + 5), (sg * (A_HALF + 5), k - A_HALF - 5)], d0 - 1, d1 + 1))
    return s


def edge_facets(y_top, top, e=BACK_CH):
    t = tri_prism((-300, y_top - e, top), (-300, y_top + 5, top - e - 5), (-300, y_top + 5, top + 5), (600, 0, 0))
    return t.fuse(tri_prism((-300, Y_BOT + e, top), (-300, Y_BOT - 5, top + 5), (-300, Y_BOT - 5, top - e - 5), (600, 0, 0)))


def wing_solid(d0, d1):
    x0, x1 = WING_X
    s = cq.Workplane(obj=box(x0, x1, Y_BOT, WING_YTOP, d0, d1)).edges("|Z").fillet(1.5).val()
    s = s.cut(PV.prism([(x1 - WING_FACET - 1, WING_YTOP + 1), (x1 + 1, WING_YTOP + 1), (x1 + 1, WING_YTOP - WING_FACET - 1)], d0 - 1, d1 + 1))
    rnd = cq.Workplane(obj=box(x0 - 20, x1, Y_BOT, WING_YTOP + 20, d0 - 1, d1 + 1)).edges("|Z").fillet(R_OUT).val()
    return s.intersect(rnd)


def wing_facets(top):
    e, x1, r2 = BACK_CH, WING_X[1], 0.70711
    f = edge_facets(WING_YTOP, top)
    f = f.fuse(tri_prism((x1 - e, -300, top), (x1 + 5, -300, top + 5), (x1 + 5, -300, top - e - 5), (0, 600, 0)))
    q = (x1 - WING_FACET - 60 * r2, WING_YTOP + 60 * r2)
    return f.fuse(tri_prism((q[0] - r2 * e, q[1] - r2 * e, top), (q[0] + r2 * 5, q[1] + r2 * 5, top + 5), (q[0] + r2 * 5, q[1] + r2 * 5, top - e - 5), (r2 * 260, -r2 * 260, 0)))


def gusset_x(sgn, x_in, y0, y1, d_bot, reach):
    """45 degree gusset under a boss that hangs from a side wall: prints without support, dish side down."""
    xw = sgn * (A_HALF - WALL + 0.1)
    return tri_prism((sgn * x_in, y0, d_bot), (xw, y0, d_bot), (xw, y0, d_bot - reach), (0, y1 - y0, 0))


def gusset_y(x0, x1, y_in, d_bot, reach):
    yw = Y_TOP - WALL + 0.1
    return tri_prism((x0, y_in, d_bot), (x0, yw, d_bot), (x0, yw, d_bot - reach), (x1 - x0, 0, 0))


def to_d(s):
    """true dish frame -> script (d) space"""
    return s.translate(V(0, 0, 6.46)).mirror("XY")


def one(s, name, pieces=1):
    sol = s.Solids() if hasattr(s, "Solids") else [s]
    if len(sol) != 1:
        print(name, "pieces:", [(round(q.Volume(), 1), [round(c, 1) for c in (q.Center().x, q.Center().y, q.Center().z)]) for q in sol])
    if pieces > 1:
        ok = len(sol) == pieces and all(q.isValid() for q in sol)
        check(f"{name}: {pieces} valid pieces", ok, f"{len(sol)} piece(s), {sum(q.Volume() for q in sol) / 1000:.1f} cm3")
        return cq.Compound.makeCompound(sol)
    big = max(sol, key=lambda q: q.Volume())
    junk = sum(q.Volume() for q in sol) - big.Volume()
    check(f"{name} is one valid solid", big.isValid() and junk < 3.0, f"{len(sol)} solid(s), {junk:.2f} mm3 dropped, {big.Volume() / 1000:.1f} cm3")
    return big


def main():
    print(f"levels: floor in the recess {PLATE + FLOOR:.2f}, battery {BAT['d'][0]:.1f}..{BAT['d'][1]:.1f}, flat step {PLATEAU:.2f}, board {BRD_D0:.2f}, wall top {WALLTOP:.2f}, lid {A_IN:.2f}..{A_TOP:.2f}; wing pack from {WPK_D0:.2f}, wing back {WING_TOP:.2f}")
    ko, koc = keepout(False, 0.0), keepout(True, WALL)
    base = a_solid(0, -60, WALLTOP).cut(ko).cut(a_solid(WALL, -60, WALLTOP + 1).cut(koc))
    lid = a_solid(0, A_IN, A_TOP)
    ports, fix, inner = {}, {}, {}
    grow = lambda s: s.cut(ko)                                   # anything standing on the floor: trimmed to A's outer skin, so it is solid through the floor

    # ---- ports (real parts)
    def port(name, sgn, y, d, hole_r, out, inside):
        nonlocal base
        body = None
        for r, st, l in out:
            c = cyl((sgn * (A_HALF + st), y, d), (sgn, 0, 0), r, l); body = c if body is None else body.fuse(c)
        for r, st, l in inside:
            c = cyl((sgn * (A_HALF - WALL - st), y, d), (-sgn, 0, 0), r, l); body = c if body is None else body.fuse(c)
        base = base.cut(cyl((sgn * (A_HALF + 1), y, d), (-sgn, 0, 0), hole_r, WALL + 2))
        ports[name] = body
    lo, hi = PORT_Y
    refs = {}

    def side_hole(sgn, y, r):
        nonlocal base
        base = base.cut(cyl((sgn * (A_HALF + 1), y, PORT_D), (-sgn, 0, 0), r, WALL + 2))

    def add(prefix, parts):
        refs.update({k.replace("__", f"__{prefix}_", 1): v for k, v in parts.items()})
        ports[f"port_{prefix}"] = KR.fuse(list(parts.values()))
    side_hole(-1, lo, 6.25); add("mc4neg", KR.mc4(-1, A_HALF, WALL, lo, PORT_D, plug=False))      # Staubli PV-ADBP4-S2
    side_hole(-1, hi, 6.25); add("mc4pos", KR.mc4(-1, A_HALF, WALL, hi, PORT_D, plug=True))       # Staubli PV-ADSP4-S2
    if VAR_V:        # AudioMoth: a sealed USB-C socket (Multicomp Pro MP002443: 16 mm hole with two flats, 20.6 AF nut) low on the left wall, below the flat step, so its lead plugs in from outside
        base = base.cut(cyl((A_HALF + 1, PORT_L["m8"], USB_D), (-1, 0, 0), 8.0, WALL + 2).intersect(box(-400, 400, PORT_L["m8"] - 7.45, PORT_L["m8"] + 7.45, -100, 100)))
        add("m8", KR.usbc_bulkhead(1, A_HALF, WALL, PORT_L["m8"], USB_D))
        base = base.cut(cyl((A_HALF + 1, PORT_L["button"], PORT_D), (-1, 0, 0), 7.75, 1.0 + 1.5))          # 1.5 mm spot face: the button's bezel sits flush with the wall
        side_hole(1, PORT_L["button"], 6.05); add("button", KR.button(1, A_HALF - 1.5, WALL - 1.5, PORT_L["button"], PORT_D))
    else:
        side_hole(1, PORT_L["m8"], 5.05); add("m8", KR.m8_socket(1, A_HALF, WALL, PORT_L["m8"], PORT_D))
        side_hole(1, PORT_L["button"], 6.05); add("button", KR.button(1, A_HALF, WALL, PORT_L["button"], PORT_D))
    base = base.cut(cyl((A_HALF + 1, PORT_L["vent"], PORT_D), (-1, 0, 0), 3.1, WALL + 2))
    vent = {"black__vent": cyl((A_HALF, PORT_L["vent"], PORT_D), (1, 0, 0), 5.6, 4.5).fuse(cyl((A_HALF, PORT_L["vent"], PORT_D), (-1, 0, 0), 3.0, 7.0)),
            "metal__vent_nut": KR.hexprism((A_HALF - WALL, PORT_L["vent"], PORT_D), (-1, 0, 0), 10.0, 2.5)}                                   # Gore PMF100600
    add("vent", vent)
    tn = PV.TUNNEL
    if VAR_U:        # turned Pi: the Starlink lead drops past the band's lower edge into the tunnel's end wall; Ethernet enters through the tunnel's right wall
        gro = cyl((10.0, tn["y0"] - WALL - 0.5, 10.5), (0, 1, 0), 3.9, WALL + 1.0)             # round 7.8 mm holes for flanged push-in grommets (critic 5): the cables are made up after threading
        gro2 = cyl((-tn["x"] - WALL - 0.5, -26.0, 10.5), (1, 0, 0), 3.9, WALL + 1.0)
        base = base.cut(gro2); ports["port_grommet2"] = gro2
    else:
        gro = box(tn["x"] - 1, tn["x"] + WALL + 1, -36.0, -16.0, 7.0, 14.0)
    base = base.cut(gro); ports["port_grommet"] = gro

    # ---- docks: Mill-Max Maxnetic, 6 position
    docks = {}
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        inside, target = KR.maxnetic_zones(sgn, A_HALF, WALL, DOCK["y"][0], DOCK["d"])
        docks[f"dock_inside{n}"], docks[f"dock_target{n}"] = inside, target
        refs.update({k.replace("__", f"__{n}_", 1): v for k, v in KR.maxnetic(sgn, A_HALF, WALL, DOCK["y"][0], DOCK["d"]).items()})
        base = base.cut(box(*X(A_HALF - WALL - 1, A_HALF + 1), DOCK["y"][0] - 0.25, DOCK["y"][1] + 0.25, DOCK["d"] - 4.25, DOCK["d"] + 4.25))    # window for the target's shroud
        for yy in (DOCK["y"][0] - 6.0, DOCK["y"][1] + 6.0):                                                                                       # two posts the carrier board screws to
            base = base.fuse(box(*X(A_HALF - WALL - 3.75, A_HALF - WALL + 0.1), yy - 2.5, yy + 2.5, DOCK["d"] - 4, DOCK["d"] + 4)).fuse(gusset_x(sgn, A_HALF - WALL - 3.75, yy - 2.5, yy + 2.5, DOCK["d"] - 4, 3.75))   # gusset: no flat shelf to print (critic 7)
            base = base.cut(cyl((sgn * (A_HALF - WALL - 3.76), yy, DOCK["d"]), (sgn, 0, 0), 1.05, 3.2))                 # pilot for an M2.5 x 5 thread-forming screw through the carrier (critic 4)
            fix[f"screw_dock{n}{int(yy > DOCK['y'][0])}"] = cyl((sgn * (A_HALF - WALL - 3.75 - 1.6), yy, DOCK["d"]), (-sgn, 0, 0), 2.2, 1.6)

    if VAR_V and not VAR_W:
        # ---- tie saddles: the dock leads run about 60 mm along the floor under each leg; one saddle each with a tunnel for a 2.5 mm cable tie
        dyc = (DOCK["y"][0] + DOCK["y"][1]) / 2
        for sg in (1, -1):
            sx = sg * 64.0
            sad = grow(box(sx - 4.0, sx + 4.0, dyc - 5.0, dyc + 5.0, -60, 12.2)).cut(box(sx - 1.6, sx + 1.6, dyc - 6, dyc + 6, 9.2, 11.0))
            base = base.fuse(sad)

    COVER_SCREW = dict(y=(-112.5, -69.0), d=37.5)                     # side cover: two M3 x 8 straight into inserts in A's side wall (critic S7b: tongues alone reached SF 0.8 under the strap)
    if VAR_V and not VAR_W:
        for sgn in (1, -1):
            for yy in COVER_SCREW["y"]:
                xin = A_HALF - WALL - 6.0
                base = base.fuse(box(*sorted((sgn * xin, sgn * (A_HALF - WALL + 0.1))), yy - 3.5, yy + 3.5, 34.0, 41.0)).fuse(gusset_x(sgn, xin, yy - 3.5, yy + 3.5, 34.0, 6.0))
                base = base.cut(cyl((sgn * (A_HALF + 0.1), yy, COVER_SCREW["d"]), (-sgn, 0, 0), 2.0, 6.6))          # blind: 2 mm of boss left behind the insert
    # ---- lid screws: bosses on gussets, posts in the Pi bays
    BW, BD = 8.4, 6.6                                             # boss reach from the wall, boss depth (M3 x 5.7 insert)
    lid_holes, hinge_holes = [], []
    for item in LID_SCREWS:
        kind = item[-1]
        x = item[0]
        y = item[1] if len(item) == 3 else Y_TOP - WALL - BW + 4.4
        sgn = 1 if x > 0 else -1
        if kind == "side":
            x_in = A_HALF - WALL - BW
            b = box(*sorted((sgn * x_in, sgn * (A_HALF - WALL + 0.1))), y - 4.2, y + 4.2, WALLTOP - BD, WALLTOP).fuse(gusset_x(sgn, x_in, y - 4.2, y + 4.2, WALLTOP - BD, BW))
        elif kind in ("top", "hinge"):
            b = box(x - 4.5, x + 4.5, Y_TOP - WALL - BW, Y_TOP - WALL + 0.1, WALLTOP - BD, WALLTOP).fuse(gusset_y(x - 4.5, x + 4.5, Y_TOP - WALL - BW, WALLTOP - BD, BW))
        else:
            b = grow(cyl((x, y, -60), (0, 0, 1), 4.2, 60 + WALLTOP))
            b = b.fuse(grow(box(*sorted((x, sgn * (A_HALF - WALL + 0.1))), y - 1.0, y + 1.0, -60, WALLTOP - 12.0)))      # web to the side wall
        if kind == "hinge" and VAR_V and not VAR_W:                   # critic S3: each hinge's two bosses are one block, 11 deep (5 mm under the insert), tied into the corner
            BDH = 11.0
            xa, xb = sorted((sgn * (STAND["hx"] - STAND["hole_dx"] - 4.5), sgn * (STAND["hx"] + STAND["hole_dx"] + 6.0)))
            b = box(xa, xb, Y_TOP - WALL - BW, Y_TOP - WALL + 0.1, WALLTOP - BDH, WALLTOP).fuse(gusset_y(xa, xb, Y_TOP - WALL - BW, WALLTOP - BDH, BW)).intersect(a_solid(0, -60, WALLTOP))
        base = base.fuse(b)
        if kind == "hinge":                                           # M4 insert in the boss, plain 4.5 hole in the lid, button head on the hinge leaf
            hinge_holes.append((x, y))                                # cut after the loop: the second boss block of a pair used to fill the first one's hole
            lid = lid.cut(cyl((x, y, A_IN - 1), (0, 0, 1), 2.25, LID_T + 2))
            fix[f"screw_hinge_{len(fix)}"] = cyl((x, y, SFA + STAND["leaf_t"]), (0, 0, 1), 3.8, 2.2).fuse(cyl((x, y, SFA + STAND["leaf_t"]), (0, 0, -1), 2.0, STAND["leaf_t"] + STAND["spacer"] + LID_T + GASKET + 5.0))   # through the leaf and its spacer
            continue
        lid_holes.append((x, y))
    for (x, y) in hinge_holes:
        base = base.cut(cyl((x, y, WALLTOP + 0.1), (0, 0, -1), 2.8, 6.0))
    check("hinge bosses: every M4 insert hole is open (4 holes, 5.6 x 6)", all(BA.vol_common(cyl((x, y, WALLTOP - 0.5), (0, 0, -1), 2.0, 5.0), base) < 0.01 for x, y in hinge_holes), f"{len(hinge_holes)} holes")
    for (x, y) in lid_holes:
        base = base.cut(cyl((x, y, WALLTOP + 0.1), (0, 0, -1), 2.0, 6.2))
        lid = lid.cut(cyl((x, y, A_IN - 1), (0, 0, 1), 1.7, LID_T + 2)).cut(cq.Solid.makeCone(1.7, 3.3, 1.6, V(x, y, A_TOP - 1.6), V(0, 0, 1)))   # ISO 10642 M3: head 6.0 nominal (6.6 seat), 1.6 deep, 0.4 mm of plain hole left
        fix[f"screw_lid_{len(fix)}"] = cq.Solid.makeCone(1.5, 2.8, 1.3, V(x, y, A_TOP - 1.3), V(0, 0, 1)).fuse(cyl((x, y, A_TOP - 1.3), (0, 0, -1), 1.5, 6.7))

    # ---- wing fixings on A: boss + insert under each lid tab, blind slot for the tongue
    tabs = None
    tab_d0 = WALLTOP - 0.9
    for sgn, n in ((1, "L"), (-1, "R")):
        X = lambda a, b: sorted((sgn * a, sgn * b))
        for i, y in enumerate(TAB_Y):
            x_in = A_HALF - WALL - BW
            base = base.fuse(box(*X(x_in, A_HALF - WALL + 0.1), y - 8, y + 8, WALLTOP - BD - 0.9, WALLTOP)).fuse(gusset_x(sgn, x_in, y - 8, y + 8, WALLTOP - BD - 0.9, BW))
            notch = box(*X(A_HALF - TAB_REACH - 0.2, A_HALF + 1), y - 6.2, y + 6.2, tab_d0, A_TOP + 1)
            base, lid = base.cut(notch), lid.cut(notch)
            sx = sgn * (A_HALF - 3.6)
            base = base.cut(cyl((sx, y, tab_d0 + 0.1), (0, 0, -1), 2.0, 6.2))
            fix[f"screw_tab{n}{i}"] = cq.Solid.makeCone(1.5, 2.8, 1.3, V(sx, y, A_TOP - 1.3), V(0, 0, 1)).fuse(cyl((sx, y, A_TOP - 1.3), (0, 0, -1), 1.5, 6.7))
            if sgn > 0:
                tb = box(A_HALF - TAB_REACH, WING_X[0] + 0.01, y - 6, y + 6, tab_d0, A_TOP); tabs = tb if tabs is None else tabs.fuse(tb)
        for ty, deep in zip(TONGUE_Y, (0.0, 3.4)):                 # lower slot is blind in the wall (the bar is 1.25 mm behind it); the upper one has a pocket behind
            base = base.fuse(box(*X(A_HALF - WALL - 1.2 - deep, A_HALF - WALL + 0.05), ty - 9, ty + 9, 39.6, 45.4)).fuse(gusset_x(sgn, A_HALF - WALL - 1.2 - deep, ty - 9, ty + 9, 39.6, 1.2 + deep))   # 1.6 mm skins and a gusset under the plate (critic 7)
            base = base.cut(box(*X(A_HALF - WALL - 0.1 - deep, A_HALF + 1), ty - 7.4, ty + 7.4, 41.2, 43.8))
            for dd, sg2 in ((43.8, 1), (41.2, -1)):                   # 1.2 mm chamfer at the slot's mouth, for the root fillets on the tongues (critic S7b)
                base = base.cut(tri_prism((sgn * (A_HALF + 0.01), ty - 7.4, dd), (sgn * (A_HALF + 0.01), ty - 7.4, dd + sg2 * 1.21), (sgn * (A_HALF - 1.2), ty - 7.4, dd), (0, 14.8, 0)))
            if deep:
                base = base.cut(cyl((sgn * (A_HALF - WALL - 1.7), ty - 5, 43.8), (0, 1, 0), 0.6, 10.0))          # click groove in the pocket roof
    tongue = box(A_HALF - WALL + 0.2, WING_X[0] + 0.01, TONGUE_Y[0] - 7, TONGUE_Y[0] + 7, 41.5, 43.5)
    tongue = tongue.fuse(box(A_HALF - WALL - 3.1, WING_X[0] + 0.01, TONGUE_Y[1] - 7, TONGUE_Y[1] + 7, 41.5, 43.5)).fuse(cyl((A_HALF - WALL - 1.7, TONGUE_Y[1] - 4.5, 43.5), (0, 1, 0), 0.45, 9.0))

    troot = lambda xr: KR.fuse([tri_prism((xr + 0.01, ty - 7, dd), (xr + 0.01, ty - 7, dd + sg2 * 1.0), (xr - 1.0, ty - 7, dd), (0, 14.0, 0)) for ty in TONGUE_Y for dd, sg2 in ((43.5, 1), (41.5, -1))])   # 1 mm fillets at the tongues' roots
    covers = {}
    if VAR_V and not VAR_W:                                           # A on its own: a snap-on cover each side closes the dock window and the two tongue slots
        cv = cq.Workplane(obj=box(A_HALF, A_HALF + 2.5, Y_BOT + 8.0, -60.0, 12.5, 45.5)).edges("|X").fillet(3.0).val()
        cv = cv.fuse(box(A_HALF, A_HALF + 5.0, DOCK["y"][0] - 3.0, DOCK["y"][1] + 3.0, DOCK["d"] - 7.0, DOCK["d"] + 7.0))
        cv = cv.cut(box(A_HALF - 0.1, A_HALF + 3.4, DOCK["y"][0] - 0.6, DOCK["y"][1] + 0.6, DOCK["d"] - 4.6, DOCK["d"] + 4.6)).fuse(tongue.intersect(box(0, A_HALF + 0.1, -400, 400, -100, 100))).fuse(troot(A_HALF))
        cv = cv.cut(box(A_HALF - 0.1, A_HALF + 0.6, DOCK["y"][0] - 3.6, DOCK["y"][1] + 3.6, DOCK["d"] - 7.8, DOCK["d"] + 7.8).cut(box(A_HALF - 1, A_HALF + 1, DOCK["y"][0] - 0.6, DOCK["y"][1] + 0.6, DOCK["d"] - 4.6, DOCK["d"] + 4.6)))   # 0.6 mm recess for the same foam ring the wing uses
        if tabs is not None:                                          # the wing's lock tab and screw, so the cover cannot be knocked off
            cv = cv.fuse(box(A_HALF, A_HALF + 2.5, TAB_Y[0] - 6, TAB_Y[0] + 6, 40.0, A_TOP)).fuse(tabs.intersect(box(0, A_HALF + 0.3, -400, 400, -100, 200)))
            cv = cv.cut(cyl((A_HALF - 3.6, TAB_Y[0], tab_d0 - 1), (0, 0, 1), 1.7, 10)).cut(cq.Solid.makeCone(1.7, 3.0, 1.3, V(A_HALF - 3.6, TAB_Y[0], A_TOP - 1.3), V(0, 0, 1)))
        cyc = (COVER_SCREW["y"][0] + COVER_SCREW["y"][1]) / 2     # strap bar between the two screws: A alone straps to a tree the same way as the wings
        cv = cv.fuse(box(A_HALF + 2.49, A_HALF + 10.0, cyc - 17.5, cyc + 17.5, 31.0, 43.0).cut(box(A_HALF + 2.5, A_HALF + 7.0, cyc - 13.5, cyc + 13.5, 30.0, 44.0)))
        for yy in (cyc - 17.5, cyc + 13.5):
            cv = cv.fuse(box(A_HALF + 2.49, A_HALF + 10.0, yy, yy + 4.0, 16.0, 44.0))
        for yy in COVER_SCREW["y"]:
            cv = cv.cut(cyl((A_HALF - 1, yy, COVER_SCREW["d"]), (1, 0, 0), 1.7, 20))
        cv = cv.cut(box(A_HALF - 0.1, A_HALF + 3.4, DOCK["y"][0] - 0.6, DOCK["y"][1] + 0.6, DOCK["d"] - 4.6, DOCK["d"] + 4.6))     # the ribs cross the dock pocket: cut it again
        covers = {"cover_L": cv.clean(), "cover_R": cv.clean().mirror("YZ")}
    # ---- Pi bosses, board posts, battery rails
    pi = {k: pi_tf(v.translate(V(0, PI_DY, 0))) for k, v in PV.pi_stack().items()}
    st = pi["pi_standoffs"].BoundingBox()
    pi_holes = [(st.xmin + 2.5, st.ymin + 2.5), (st.xmax - 2.5, st.ymin + 2.5), (st.xmin + 2.5, st.ymax - 2.5), (st.xmax - 2.5, st.ymax - 2.5)]
    for (x, y) in pi_holes:
        base = base.fuse(cyl((x, y, 1.0), (0, 0, 1), 3.4, PV.PI_D0 + PI_RISE - 1.0)).cut(cyl((x, y, PV.PI_D0 + PI_RISE + 0.01), (0, 0, -1), 1.6, 4.6))       # M2.5 x 4 insert; the boss reaches down into a hole in the latch plate
    brd_posts = list(BRD_SCREWS)
    rest_solids = []
    for (x, y) in BRD_RESTS:
        over_tunnel = abs(x) < PV.TUNNEL["x"] + WALL + 2.5 and y > PV.TUNNEL["y0"] - WALL - 2.5
        z0 = PV.TUNNEL["top"] + 0.5 if over_tunnel else -60.0
        rest_solids.append(grow(cyl((x, y, z0), (0, 0, 1), 2.0, BRD_D0 - z0)))     # fused after the rails: R1 and R2 stand in the rail band and OCC split the base when the rails went on after them
    for (x, y) in brd_posts:
        zp0 = PV.TUNNEL["top"] + 0.5 if (abs(x) < PV.TUNNEL["x"] + WALL + 2.5 and PV.TUNNEL["y0"] - WALL - 2.5 < y < 10.0) else -60.0     # a post over the plug tunnel stands on its roof
        rest_solids.append(grow(cyl((x, y, zp0), (0, 0, 1), 3.5, BRD_D0 - zp0)))     # posts too go on after the rails (S14 and R2 stand in the rail band), holes after all posts (S1 straddles the flat step's edge)
        fix[f"screw_brd_{len(fix)}"] = cyl((x, y, BRD_D0 + 1.6), (0, 0, 1), 2.8, 2.0)
    if VAR_U:                                                     # packs sit on a floor thinned to 1.6 mm, as in the wings; a 1.2 mm rib keeps them apart
        pocket = box(BAT["x"][0] - 1.3, BAT["x"][1] + 1.3, BAT["y"][0] - 0.9, BAT["y"][1] + 0.9, -60, 60).cut(PV.keepout(1.6, 0.0)).intersect(box(-400, 400, -400, 400, -60, BAT["d"][0] + 1.0))
        base = base.cut(pocket)
    for x in ((-85.0, -30.0, 30.0, 85.0) if not VAR_U else ()):
        base = base.fuse(grow(box(x - 1.0, x + 1.0, BAT["y"][0] + 2, BAT["y"][1] - 2, -60, BAT["d"][0])))

    FA = edge_facets(Y_TOP, A_TOP)
    if VAR_V:                                                         # A on its own: its side back edges get the same 2 mm chamfer as the top and bottom
        e = BACK_CH
        for sg in (1, -1):
            FA = FA.fuse(tri_prism((sg * (A_HALF - e), -300, A_TOP), (sg * (A_HALF + 5), -300, A_TOP + 5), (sg * (A_HALF + 5), -300, A_TOP - e - 5), (0, 600, 0)))
    if VAR_V and not VAR_W:                                           # critic S1: screws alone left the lid's lower 100 mm free (11 mm of lift in FEA). The lid's bottom edge now tilts in under a lip
        yb, r_, g_ = Y_BOT, LIP["root"], LIP["gap"]
        xpr = lambda pts: cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(-300, y, d) for y, d in pts], close=True), [], V(600, 0, 0))
        base = base.fuse(grow(box(-A_HALF + WALL - 0.1, A_HALF - WALL + 0.1, yb + WALL - 0.1, yb + r_ + LIP["land"], -60, WALLTOP)).intersect(a_solid(0, -60, WALLTOP)))
        lip = xpr([(yb, WALLTOP - 0.01), (yb + r_, WALLTOP - 0.01), (yb + r_, A_IN + 1.0), (yb + r_ + 1.0, A_TOP), (yb, A_TOP)]).intersect(a_solid(0, WALLTOP - 0.02, A_TOP))
        base = base.fuse(lip)
        lid = lid.cut(xpr([(yb - 1, A_IN - 0.5), (yb + r_ + g_, A_IN - 0.5), (yb + r_ + g_, A_IN + 1.0), (yb + r_ + g_ + 1.5, A_TOP + 0.5), (yb - 1, A_TOP + 0.5)]))   # lid's bottom edge: 1 mm square, then a 1 mm chamfer that sits under the lip
    base, lid = base.cut(FA), lid.cut(FA)
    if VAR_V and not VAR_W:
        # ---- tether: an ear on the aluminium lid at each top corner facet, 5.5 mm hole, for Starlink's drop-stop cord. The printed loop in the
        # corner failed its 500 N test (SF 0.89) and trapped water (critic S4, 10); the ears stay inside A's bounding box.
        for sg in (1, -1):
            n_, t_ = V(sg / 2 ** 0.5, 1 / 2 ** 0.5, 0), V(sg / 2 ** 0.5, -1 / 2 ** 0.5, 0)
            c = V(sg * (A_HALF - A_FACET / 2), Y_TOP - A_FACET / 2, 0)
            ear = PV.prism([(q.x, q.y) for q in (c + t_ * a_ + n_ * b_ for a_, b_ in ((-10.0, -1.5), (10.0, -1.5), (6.0, 9.0), (-6.0, 9.0)))], A_IN, A_TOP)
            hc = c + n_ * 4.5
            lid = lid.fuse(ear).cut(cyl((hc.x, hc.y, A_IN - 1), (0, 0, 1), 2.75, LID_T + 2))
        lid = lid.clean()
        check("tether: an ear with a 5.5 mm hole on the lid at each top corner facet, inside A's 231.6 x 237.6 outline", lid.BoundingBox().xmax <= A_HALF + 0.01 and lid.BoundingBox().ymax <= Y_TOP + 0.01, f"lid reaches x {lid.BoundingBox().xmax:.1f}, y {lid.BoundingBox().ymax:.1f}")

    # ---- the v1 dish lock
    adapter = None
    dish = dish_d = None
    if "--no-dish" not in FLAGS:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = to_d(dish.intersect(cq.Solid.makeBox(170, 320, 60, V(0, -160, -40))))
    if "--no-lock" not in FLAGS and dish_d is not None:
        ar = V41["arm"]
        half = box(0, 400, -400, 100, -100, 100)
        mir = lambda s: s.mirror("YZ")
        # latch plate (v41 adapter, trimmed to A), rails and nose blocks (v41 base: its walls were cut from Starlink's STEP with clearance and it
        # clicked on Adi's real dish). Cutting new rails from the STEP here failed: OCC returns nothing for those cuts.
        v41a = to_d(cq.importers.importStep(str(ROOT / V41["adapter"])).val())
        v41b = to_d(cq.importers.importStep(str(ROOT / V41["base"])).val())
        band = PV.prism([(38.5 + 0.6 * 4 - 10, -4.0), (38.5 + 0.6 * 4 + 12, -4.0), (38.5 + 0.6 * 58 + 12, -58.0), (38.5 + 0.6 * 58 - 10, -58.0)], PLATE - 0.2, BRD_D0 - 3.5)
        rail = v41b.intersect(band).intersect(half)
        keep = [q for q in rail.Solids() if q.Volume() > 30.0]
        check("rails under the dish's flank lips: the v41 base's own walls, y -58 to -4", bool(keep), f"{len(keep)} piece(s), {sum(q.Volume() for q in keep) / 1000:.1f} cm3 a side")
        for q in keep:
            base = base.fuse(q).fuse(mir(q))
        for (sx_, sy_) in V41["screws"]:                              # print audit: only 0.65 mm of floor closed each latch-plate screw pocket; a pad inside makes it 2.1
            for sg_ in (1, -1):
                base = base.fuse(cyl((sg_ * sx_, sy_, 9.5), (0, 0, 1), 5.5, 1.5))
        # latch plate (v41 adapter, trimmed to A) and nose blocks (v41 base)
        adapter = v41a.intersect(box(-A_HALF, A_HALF, Y_BOT, Y_TOP, -5, 10))
        for (x, y) in pi_holes:
            adapter = adapter.cut(cyl((x, y, -5), (0, 0, 1), 4.0, 15))
        nb = v41b.intersect(box(V41["nose_x"][0] - 2, V41["nose_x"][1] + 4, V41["nose_y"][0] - 6, V41["nose_y"][1], -5.0, PLATEAU - 1.0)).intersect(half)
        nb = nb.fuse(box(tn["x"] + 0.5, V41["nose_x"][1] - 1, Y_PLAT - 0.5, -4.9, PLATE + 0.1, 16.0).cut(dish_d))       # fill between the v41 tip wall and A's step wall
        for s in (nb, mir(nb)):
            base = base.fuse(s)
        for sx in (1, -1):
            a0, a1 = sorted([sx * (ar[0] - 1.0), sx * (ar[1] + 1.0)])
            base = base.cut(box(a0, a1, ar[2] - 1.0, ar[3] + 1.0, PLATE - 0.5, PLATE + V41["relief"]))                    # room for each latch arm to lift
            for (x, y) in V41["screws"]:
                base = base.fuse(cyl((sx * x, y, PLATE + 0.05), (0, 0, 1), 3.6, FLOOR + 4.0)).cut(cyl((sx * x, y, PLATE - 0.1), (0, 0, 1), 2.0, 5.9))   # M3 insert from the dish side
    for q in rest_solids:                                             # board rests and posts (see above), then the posts' insert holes
        base = base.fuse(q)
    for (x, y) in brd_posts:
        base = base.cut(cyl((x, y, BRD_D0 + 0.01), (0, 0, -1), 2.0, 6.0))
    base = one(base.clean(), "A base")
    lid = lid.clean()

    # ---- kickstand (V), laid out like the TEDx one (Adi, 30 Nov): a plate low on A's back, a rail up each side to a hinge near A's top corners,
    # hinges in plain view. No fillets. Two designs before this were refused (a plain plate; a flush full-back panel under a cap bar).
    stand, hinge, poses, capbar = None, {}, {}, None
    if VAR_V:
        S = STAND
        fa = SFA                                                       # fixed leaves stand on 5 mm spacers: the folded plate is 8 mm off the lid, an open chimney for the lid's heat (Adi, 3 Dec)
        zb, zp = fa + S["leaf_t"], fa + S["leaf_t"] + S["t"]
        axd = fa + S["axis_h"]
        hw = A_HALF - 0.6
        y_bot, y_pt, y_rt = Y_BOT + S["bottom_gap"], S["plate_top"], Y_AX - S["web"]
        plate = box(-hw, hw, y_bot, y_pt, zb, zp)
        PB, PD = 9.0, 0.8                                             # inset panel: 9 mm border, 0.8 deep, 45 degree walls (no fillets)
        pocket = (cq.Workplane("XY").workplane(offset=zp + 0.01).center(0, (y_bot + y_pt) / 2).rect(2 * hw - 2 * PB, (y_pt - y_bot) - 2 * PB).extrude(-(PD + 0.01), taper=45).val())
        plate = plate.cut(pocket)
        plate = plate.cut(cyl((0, y_bot - 6.0, zp + 1.0), (0, 0, -1), 16.0, 3.5))                                                         # finger scoop in the foot edge, to pull the stand open
        for sg in (1, -1):
            plate = plate.cut(PV.prism([(sg * (hw - 8), y_bot - 1), (sg * (hw + 1), y_bot - 1), (sg * (hw + 1), y_bot + 8)], zb - 1, zp + 1))          # 6 mm facets on the lower corners
            x0, x1 = sorted((sg * (S["hx"] - S["rail_w"] / 2), sg * (S["hx"] + S["rail_w"] / 2)))
            plate = plate.fuse(box(x0, x1, y_pt - 0.01, y_rt - 16.0, zb, zp))                                                                       # rail
            blk = box(x0, x1, y_rt - 16.0 - 0.01, y_rt, zb, fa + S["leaf_t"] + S["block_t"])                                                        # hinge head, 10 mm thick for the M4 inserts
            blk = blk.fuse(tri_prism((x0, y_rt - 16.0, zp), (x0, y_rt - 16.0, fa + S["leaf_t"] + S["block_t"]), (x0, y_rt - 16.0 - (S["block_t"] - S["t"]), zp), (x1 - x0, 0, 0)))   # 45 degree ramp
            plate = plate.fuse(blk)
            for dx in (-S["hole_dx"], S["hole_dx"]):
                plate = plate.cut(cyl((sg * S["hx"] + dx, Y_AX - S["row"], zb - 0.01), (0, 0, 1), 1.7, 8.5))   # 3.4 pilot for a 4 mm thread-forming screw: a 5.6 mm insert hole left a 0.7 mm wall toward the hinge's web (print audit, G5)
                poses[f"metal__screw_hingem_{len(poses)}"] = cyl((sg * S["hx"] + dx, Y_AX - S["row"], fa + 0.2), (0, 0, 1), 2.0, S["leaf_t"] + 7.0)
            xl0, xl1 = sg * S["hx"] - S["leaf_w"] / 2, sg * S["hx"] + S["leaf_w"] / 2
            n = "L" if sg > 0 else "R"
            hinge[f"black__hinge_fixed_{n}"] = box(xl0, xl1, Y_AX + 4.0, Y_AX + S["leaf_len"], fa, fa + S["leaf_t"]).fuse(cyl((xl0, Y_AX, axd), (1, 0, 0), S["barrel_r"], S["leaf_w"]))
            hinge[f"alu__hinge_spacer_{n}"] = box(xl0, xl1, Y_AX, Y_AX + S["leaf_len"], A_TOP, fa)                                # 5 mm aluminium spacer under the fixed leaf (cut, two 4.5 holes)
            hinge[f"black__hinge_moving_{n}"] = box(xl0, xl1, Y_AX - S["leaf_len"], Y_AX - 4.0, fa, fa + S["leaf_t"])
        plate = plate.cut(tri_prism((-300, y_bot + 2.0, zp), (-300, y_bot - 5, zp + 5), (-300, y_bot - 5, zp - 7), (600, 0, 0)))                     # 2 mm chamfer on the foot edge
        plate = plate.cut(tri_prism((-300, y_pt - 2.0, zp), (-300, y_pt + 5, zp + 5), (-300, y_pt + 5, zp - 7), (600, 0, 0)).cut(box(-(S["hx"] + S["rail_w"] / 2), -(S["hx"] - S["rail_w"] / 2), -400, 400, -100, 200)).cut(box(S["hx"] - S["rail_w"] / 2, S["hx"] + S["rail_w"] / 2, -400, 400, -100, 200)))   # and on the plate's top edge between and outside the rails
        for q in (fix[k] for k in list(fix) if k.startswith("screw_hinge_")):
            for k in list(hinge):
                if "fixed" in k or "spacer" in k:
                    hinge[k] = hinge[k].cut(q)
        try:
            from svg_logo import logo_cutter
            cS, _ = logo_cutter(LOGO["w"], 0.6, (0.0, (y_bot + y_pt) / 2, -6.46 - (zp - PD)), (-1, 0, 0), (0, 0, -1))
            pd = BA.to_dish(plate); v0 = plate.Volume()
            for q in (cS.val() if hasattr(cS, "val") else cS).Solids():
                pd = pd.cut(q)
            sol = sorted(pd.Solids(), key=lambda q: -q.Volume())
            for q in sol[1:]:
                sol[0] = sol[0].fuse(q).clean()
            plate = to_d(sol[0])
            check("Geologic DOME logo engraved in the kickstand plate", plate.isValid() and v0 - plate.Volume() > 0.9 * 1361.7 * 0.6, f"{LOGO['w']:.0f} mm wide, 0.6 deep in the {S['t']} mm plate, {v0 - plate.Volume():.0f} mm3 removed")
        except Exception as e:                                        # noqa: BLE001
            check("Geologic DOME logo engraved in the kickstand plate", False, repr(e)[:200])
        stand = one(plate.clean(), "kickstand")
        ax0, ax1 = V(0, Y_AX, axd), V(1, Y_AX, axd)
        sense = 1 if stand.rotate(ax0, ax1, 90.0).BoundingBox().zmax > stand.BoundingBox().zmax + 50 else -1
        swing = lambda sld, deg: sld.rotate(ax0, ax1, sense * deg)
        fixedparts = [lid, base] + [h for k, h in hinge.items() if "fixed" in k or "spacer" in k]
        v = sum(BA.vol_common(stand, q) for q in fixedparts)
        check("kickstand folded: clear of the lid, the base and the hinges", v < 0.05, f"{v:.2f} mm3")
        sw = [(deg, round(sum(BA.vol_common(swing(stand, deg), q) for q in fixedparts), 1)) for deg in (15.0, 30.0, 60.0, 90.0, S["open_deg"], 115.0)]
        check("kickstand swings to 115 degrees without touching the lid, the base or the hinges' fixed leaves", all(q[1] < 0.05 for q in sw), f"(angle, overlap mm3): {sw}")
        moving = {k: v for k, v in hinge.items() if "moving" in k}
        opened = {"lid__pose_stand_open": swing(stand, S["open_deg"])}
        opened.update({k.replace("__", "__pose_open_"): swing(v, S["open_deg"]) for k, v in {**moving, **poses}.items()})
        refs.update({k: v for k, v in hinge.items() if "fixed" in k or "spacer" in k})
        refs.update({k.replace("__", "__standpart_"): v for k, v in {**moving, **poses}.items()})
        import math
        foot = swing(box(-1, 1, y_bot, y_bot + 0.1, zp - 0.1, zp), S["open_deg"]).Center()
        STAND_FOOT = (foot.y, foot.z)
    # ---- logo on the lid (engraved; reads upright from behind the dish). In V the kickstand plate covers the lid and carries the logo instead.
    try:
        if VAR_V:
            raise KeyError("no logo on the lid in V")
        from svg_logo import logo_cutter
        cS, _ = logo_cutter(LOGO["w"], LOGO["depth"], (0.0, LOGO["y"], -6.46 - A_TOP), (-1, 0, 0), (0, 0, -1))
        v0 = lid.Volume()
        ld = BA.to_dish(lid)
        for q in (cS.val() if hasattr(cS, "val") else cS).Solids():       # one piece at a time, in the dish frame: a compound cut drops the mark and the D
            ld = ld.cut(q)
        sol = sorted(ld.Solids(), key=lambda q: -q.Volume())
        for q in sol[1:]:
            sol[0] = sol[0].fuse(q).clean()
        lid = to_d(sol[0])
        check("Geologic DOME logo engraved in A's lid", lid.isValid() and v0 - lid.Volume() > 0.9 * 1361.7 * LOGO["depth"] * (LOGO["w"] / 120.0) ** 2, f"{LOGO['w']:.0f} mm wide, {LOGO['depth']} deep in the {LID_T} mm lid, {v0 - lid.Volume():.0f} mm3 removed")
    except Exception as e:                                                # noqa: BLE001
        if not VAR_V:
            check("Geologic DOME logo engraved in A's lid", False, repr(e)[:200])
    lid = one(lid, "A lid")
    gasket = one(base.intersect(box(-400, 400, (Y_BOT + LIP['root'] + LIP['gap']) if (VAR_V and not VAR_W) else -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.3)).fuse(
        base.intersect(box(-400, 400, (Y_BOT + LIP['root'] + LIP['gap']) if (VAR_V and not VAR_W) else -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.55))).fuse(base.intersect(box(-400, 400, (Y_BOT + LIP['root'] + LIP['gap']) if (VAR_V and not VAR_W) else -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.65))).intersect(box(-400, 400, -400, 400, WALLTOP, A_IN)).clean(), "A gasket" if VAR_U else "A gasket (rim and a washer on each post)", pieces=1 if VAR_U else 3)

    # ---- inside parts (reference models at datasheet sizes)
    pist = {k: pi_tf(v) for k, v in KR.pi_stack(PI_DY, PV.PI_D0).items()}
    brd = KR.board(BRD, BRD_D0, A_IN)
    brd.update(KR.pi_post(PI_DY, PV.PI_D0, A_IN))
    if VAR_U:
        bar = {}
        for i, pk in enumerate(PACKS):
            bar.update({k.replace("__", f"__A{i}_", 1): v for k, v in KR.lfh_pack(pk, BAT["d"][0], 1).items()})
        brd = KR.board_u(BRD, LEGS, BRD_D0, A_IN, cuts=BRD_CUTS, hdr=HDR if (VAR_V and not VAR_W) else None)
        globals()["BRD_AREA"] = brd["pcbblack__board"].Volume() / 1.6
        brd.update({k: pi_tf(v) for k, v in KR.pi_post(PI_DY, PV.PI_D0, A_IN - PI_RISE).items()})
    else:
        bar = KR.bar_battery(BAT)
    refs.update(pist); refs.update(brd); refs.update(bar)
    inner.update({"pi_" + k.split("__")[1]: v for k, v in pist.items()})
    inner["pi_plug_room"] = pi["pi_plug_room"]
    if VAR_V and not VAR_W:                                           # the Pi moved 5 mm toward the board's right leg: its plug room now ends 0.5 mm short of the leg's inner edge
        inner["pi_plug_room"] = pi["pi_plug_room"].intersect(box(LEGS[1]["x"][1] + 0.5, 400, -400, 400, -100, 200))
        _pr = inner["pi_plug_room"].BoundingBox()
        check("Pi's own plug room beside its sockets (Ethernet and USB plugs must be right-angle and fit in it)", _pr.xmax - _pr.xmin >= 18.0, f"{_pr.xmax - _pr.xmin:.1f} mm long, x {_pr.xmin:.1f} to {_pr.xmax:.1f}; drawn plugs 17.8")
    inner.update({"board_" + k.split("__")[1]: v for k, v in brd.items()})
    if BL:                                            # heat parts the board asks the lid for: machined 6061 blocks bonded to the lid's inside face, soft gap pad below each level
        tb = BRD_D0 + 1.6
        for hp in BL["heat"]:
            blk, pads = None, []
            for (x0, x1, y0, y1), clear, gap in hp["levels"]:
                b_ = box(x0, x1, y0, y1, tb + clear, A_IN)
                blk = b_ if blk is None else blk.fuse(b_)
                pads.append(box(x0, x1, y0, y1, tb + clear - gap, tb + clear))
            blk = blk.clean()
            pad = pads[0] if len(pads) == 1 else pads[0].cut(box(*hp["levels"][1][0][:4], tb, A_IN)).fuse(pads[1]).clean()
            refs[f"alu__heat_{hp['name']}"] = blk
            refs[f"pad__heat_{hp['name']}"] = pad
            inner[f"heat_{hp['name']}"] = blk.fuse(pad)
        check("lid heat blocks from the board's file (stepped FET blocks, inductor pedestals) drawn", bool(BL["heat"]), ", ".join(h["name"] for h in BL["heat"]))
    cab = {}
    if VAR_V and not VAR_W:
        cab = KR.cables_u4(dict(t=BRD_D0 + 1.6, ylow=BRD["y"][0], a_half=A_HALF, wall=WALL, port_d=PORT_D, port_y=PORT_Y, port_l=PORT_L, dock=(DOCK["y"][0], DOCK["y"][1], DOCK["d"]),
                                tunnel_y0=PV.TUNNEL["y0"] - WALL, pack_top=BAT["y"][1], rise=PI_RISE, usb_d=USB_D, pi_dx=PI_SHIFT - 23.0, hdr=HDR, hdr_small=HDR_SMALL))
        refs.update({k.replace("__", "__cab_", 1): v for k, v in cab.items()})
    inner["battery"] = bar["blue__bar_pack"] if not VAR_U else KR.fuse([v for k, v in bar.items() if "lfh_pack" in k])
    t = BRD_D0 + 1.6
    if VAR_V and not VAR_W:                                           # desiccant: a flat 5 g silica gel sachet (about 45 x 35 x 5) held to the lid's underside by two printed clips, over the Pi
        occupied = [sld for k, sld in inner.items() if k != "pi_plug_room"] + list(cab.values()) + list(ports.values()) + list(docks.values()) + [base]
        envelope = box(BRD["x"][0], BRD["x"][1], BRD["y"][0], BRD["y"][1], BRD_D0, A_IN)          # the board's whole 15.5 mm of part room is reserved for the PCB session, not just the stand-ins drawn there
        for l in LEGS:
            envelope = envelope.fuse(box(l["x"][0], l["x"][1], l["y"][0], l["y"][1], BRD_D0, A_IN))
        occupied.append(envelope)
        dsz = 5.0
        found = None
        for dsx, dsy in ((45.0, 35.0), (35.0, 45.0)):                # either way round (final board: the right dock lead now drops over the Pi's middle)
            for cy_ in range(-60, -130, -2):
                for cx_ in range(-40, 44, 2):
                    cand = box(cx_ - dsx / 2, cx_ + dsx / 2, cy_ - dsy / 2, cy_ + dsy / 2, A_IN - dsz, A_IN - 0.01)
                    if all(BA.vol_common(cand.translate(V(0, 0, -0.5)), q) < 0.01 for q in occupied):
                        found = (cx_, cy_)
                        break
                if found:
                    break
            if found:
                break
        if found:
            cx_, cy_ = found
            inner["desiccant"] = box(cx_ - dsx / 2, cx_ + dsx / 2, cy_ - dsy / 2, cy_ + dsy / 2, A_IN - dsz, A_IN - 0.01)
            clips = None
            for sx in (-1, 1):                                        # two printed clips bonded to the lid (the lid is a flat aluminium sheet)
                c = box(*sorted((cx_ + sx * (dsx / 2 + 0.3), cx_ + sx * (dsx / 2 + 1.5))), cy_ - 8, cy_ + 8, A_IN - dsz - 1.2, A_IN - 0.01)
                c = c.fuse(box(*sorted((cx_ + sx * (dsx / 2 + 1.5), cx_ + sx * (dsx / 2 - 2.0))), cy_ - 8, cy_ + 8, A_IN - dsz - 1.2, A_IN - dsz - 0.3))
                clips = c if clips is None else clips.fuse(c)
            refs["black__desiccant_clips"] = clips
            DESICCANT_AT = found
        check("desiccant: a 45 x 35 x 5 sachet has a place under the lid clear of every part, lead and the board's part room", found is not None, f"centre {found}, {dsx:.0f} x {dsy:.0f} (x by y)")
    if VAR_V and not VAR_W:
        bs = brd["pcbblack__board"]
        hit = {dz: round(BA.vol_common(bs.translate(V(0, 0, dz)), base), 1) for dz in (2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 22.0)}
        check("the board lowers straight into A from the back: no boss, gusset or port body overhangs its outline", max(hit.values()) < 0.05, f"worst {max(hit.values())} mm3 over 10 lifts")
    for k, s in inner.items():
        v = BA.vol_common(s, base) + BA.vol_common(s, lid) + BA.vol_common(s, gasket)
        check(f"{k} clear of A's base, gasket and lid", v < 0.01, f"{v:.2f} mm3")
    clash = []
    names = list(inner)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] != b.split("_")[0] and BA.vol_common(inner[a], inner[b]) > 0.01:
                clash.append(f"{a} / {b}")
    for k, s in list(ports.items()) + list(docks.items()) + list(fix.items()):
        if (k.startswith("port") or k.startswith("dock_inside")) and BA.vol_common(s, base) + BA.vol_common(s, lid) > 0.05:
            clash.append(f"{k} / A shell {BA.vol_common(s, base) + BA.vol_common(s, lid):.1f} mm3")
        for a, tt in inner.items():
            if not k.startswith("dock_target") and not (k.startswith("screw_brd") and a.startswith("board_board")) and BA.vol_common(s, tt) > 0.01:
                clash.append(f"{k} / {a}")
    check("no part, port, dock or screw overlaps another part", not clash, ", ".join(clash))
    if VAR_U:
        worst = KR.fuse([box(pk["x"][0] - 0.8, pk["x"][1] + 0.8, pk["y"][0] - 0.75, pk["y"][1] + 0.75, BAT["d"][0], BAT["d"][0] + 39.6) for pk in PACKS])
    else:
        worst = box(BAT["x"][0] - 1.75, BAT["x"][1] + 1.75, BAT["y"][0] - 1.75, BAT["y"][1] + 1.75, BAT["d"][0], BAT["d"][1] + 2.0)
        worst = cq.Workplane(obj=worst).edges("|Y").fillet(12.0).val()
    hits = [k for k, sld in list(inner.items()) + list(ports.items()) + list(docks.items()) + list(fix.items()) if k not in ("battery",) and BA.vol_common(worst, sld) > 0.01]
    v = BA.vol_common(worst, base) + BA.vol_common(worst, lid) + BA.vol_common(worst, gasket)
    cm = worst.intersect(base)
    print("battery worst vs base at", [(round(q.Volume(), 2), [round(c, 1) for c in (q.Center().x, q.Center().y, q.Center().z)]) for q in cm.Solids()][:6])
    check("A's pack fits at the TEDx worst case (111.6 x 72.5 x 39.6)" if VAR_W else "A's two packs fit at the TEDx worst case (111.6 x 72.5 x 39.6 each)" if VAR_U else "A's bar battery fits 1.5 mm oversize in length and width, 1 mm in thickness, with 1 mm clearance", v < 0.01 and not hits, f"shell {v:.2f} mm3; touches: {', '.join(hits) or 'nothing'}")
    lift = sum(BA.vol_common(worst.translate(V(0, 0, dz)), base) for dz in (5.0, 12.0, 20.0, 30.0, 45.0))
    check("the oversize battery drops straight in from the back (nothing overhangs it)", lift < 0.01, f"{lift:.2f} mm3 at 5 lifts")
    if cab:
        hit = {}
        for k, sld in cab.items():
            v = BA.vol_common(sld, base) + BA.vol_common(sld, lid) + (0 if "mc4_cable" in k else 0)
            if "mc4_cable" not in k and v > 0.5:
                hit[k] = round(v, 1)
            for a2, tt in inner.items():
                if a2 in ("pi_plug_room",) or (k.endswith(("eth_plug", "pi_usb_plug")) and a2.startswith("pi_")) or (k.endswith("gpio_socket") and a2.startswith("pi_")) or (k.endswith("plugs_lower_edge") and a2 == "board_board_headers") or (k.endswith(("plug_pv", "plug_pi_harness")) and a2 == "board_board_headers") or (k.endswith("pi_j2_lead") and a2.startswith("pi_")):
                    continue
                v2 = BA.vol_common(sld, tt)
                if v2 > 0.5:
                    hit[f"{k} / {a2}"] = round(v2, 1)
        check("leads and plugs: routed clear of the shell and of every part they do not plug into", not hit, json.dumps(hit) if hit else f"{len(cab)} groups clear")
    check("board", True, f"{BRD_AREA:.0f} mm2, {BRD['x'][1] - BRD['x'][0]:.0f} x {BRD['y'][1] - BRD['y'][0]:.1f}; underside {BRD_D0:.2f}, 3.5 under, {A_IN - t:.1f} over")

    # ---- wings
    wings = {}
    target = docks["dock_targetL"].intersect(box(WING_X[0] - 0.2, 400, -400, 400, -100, 100))
    target = box(WING_X[0] - 0.2, target.BoundingBox().xmax + 0.3, DOCK["y"][0] - 0.2, DOCK["y"][1] + 0.2, DOCK["d"] - 4.2, DOCK["d"] + 4.2)
    if VAR_V:
        # pack on edge (39 across, 110 along the dish, 71 deep) just beyond the dish's side edge; a neck over the dish back joins it to A and holds the dock
        x0w, xn = WING_X[0], 131.0                               # dish edge at x 130
        WP = WPACK
        PK = dict(x=(xn + 1.6 + 0.5 + WP["tol"], xn + 1.6 + 0.5 + WP["tol"] + WP["across"]), y=(Y_BOT + 1.6 + 0.5 + WP["tol"], Y_BOT + 1.6 + 0.5 + WP["tol"] + WP["along"]))
        DB = -10.8                                               # 2.2 mm behind the dish's sky face (d -13.06), so the wing's back is 10 mm proud of A's: the kickstand folds inside that
        pd0 = DB + 1.6 + 0.3 + WP["tol"]
        x1w = PK["x"][1] + WP["tol"] + 0.5 + 1.6
        DT = pd0 + WP["deep"] + WP["tol"] + 0.3 + WLID_T
        yw = WING_YTOP - Y_BOT
        neck = box(x0w, xn + 0.5, Y_BOT, WING_YTOP, -60, DT).cut(ko).cut(ko.translate(V(-GAP_ON, 0, 0)))     # neck as deep as the pack zone: one flat back, flush with the kickstand panel
        neck = neck.cut(tri_prism((x0w + 1.0, -300, DT), (x0w - 5, -300, DT + 5), (x0w - 5, -300, DT - 6), (0, 600, 0)))  # 1 mm chamfer at the seam to the panel
        ramp = box(xn, xn + 0.4, Y_BOT, WING_YTOP, 0.0, DT)
        pz = box(xn, x1w, Y_BOT, WING_YTOP, DB, DT).intersect(cq.Workplane(obj=box(xn - 20, x1w, Y_BOT, WING_YTOP, DB - 1, DT + 1)).edges("|Z").fillet(R_OUT).val())
        e = BACK_CH
        pz = pz.cut(tri_prism((x1w - e, -300, DT), (x1w + 5, -300, DT + 5), (x1w + 5, -300, DT - e - 5), (0, 600, 0))).cut(tri_prism((x1w - e, -300, DB), (x1w + 5, -300, DB + e + 5), (x1w + 5, -300, DB - 5), (0, 600, 0)))
        SL = 8.0                                                  # 45 degree slope on the wing's top end, over the room for the pack's leads
        slope = lambda sh: tri_prism((-300, WING_YTOP - SL - sh, DT), (-300, WING_YTOP + 5, DT - SL - sh - 5), (-300, WING_YTOP + 5, DT + 5), (600, 0, 0))
        wo = neck.fuse(ramp).fuse(pz).cut(edge_facets(WING_YTOP, DT).intersect(box(x0w - 1, 400, -400, 400, DT - e - 0.5, DT + 6))).cut(slope(0.0)).clean()
        wlid = wo.intersect(box(x0w + 3.0, 400, -400, 400, DT - WLID_T, DT + 1))      # the lid also covers the neck, where its two screws go
        pk_refs = KR.brick_edge(PK, pd0, WP["deep"], 1)
        cell = pk_refs["blue__lfh_pack"]
        tl = WP["tol"]
        cellw = box(PK["x"][0] - tl, PK["x"][1] + tl, PK["y"][0] - tl, PK["y"][1] + tl, pd0 - tl, pd0 + WP["deep"] + tl)
        cav = box(PK["x"][0] - tl - 0.5, PK["x"][1] + tl + 0.5, PK["y"][0] - tl - 0.5, WING_YTOP - 1.6, DB + 1.6, DT - WLID_T + 0.01).cut(slope(2.263))
        FW = 10.0                                                 # plan facet on the top outer corner, as on the TEDx wings (as large as the pack's corner allows)
        wfac = lambda sh: PV.prism([(x1w - FW - 1 - sh, WING_YTOP + 1 - sh), (x1w + 1 - sh, WING_YTOP + 1 - sh), (x1w + 1 - sh, WING_YTOP - FW - 1 - sh)], -60, 100)
        wo = wo.cut(wfac(0.0)).clean()
        cav = cav.cut(wfac(1.6 * 0.70711))
        wlid = wo.intersect(box(x0w + 3.0, 400, -400, 400, DT - WLID_T, DT + 1))      # the lid also covers the neck, where its two screws go
        gl = 8.0                                                  # engraved panel line on the lid, 8 mm in from its edges, 0.4 deep (TEDx)
        ring = box(xn + gl, x1w - gl, Y_BOT + gl, WING_YTOP - SL - 4.0, DT - 0.4, DT + 1).cut(box(xn + gl + 0.8, x1w - gl - 0.8, Y_BOT + gl + 0.8, WING_YTOP - SL - 4.8, DT - 1, DT + 2))
        WSCREW = [(x0w + 9.0, Y_BOT + 22.0), (x0w + 9.0, DOCK["y"][0] - 16.0)]       # two M3 x 8 into the neck: they clamp the lid while its MS-polymer bead cures and keep it on after
        nc = box(x0w + 1.6, xn - 1.0, Y_BOT + 1.6, DOCK["y"][0] - 3.0, 9.0, DT - WLID_T + 0.01)     # open to the lid: no closed void (critic 6)
        for (sx, sy) in WSCREW:
            nc = nc.cut(box(x0w + 1.5, sx + 4.5, sy - 4.5, sy + 4.5, 0.0, DT))                          # screw bosses are columns from the floor, joined to the wall
        nc = nc.cut(box(x0w, x0w + 12.0, TAB_Y[0] - 9, TAB_Y[0] + 9, tab_d0 - 3.0, A_TOP + 3.0)) if TAB_Y else nc                   # hollow neck below the dock
        chan = box(target.BoundingBox().xmax - 2.0, PK["x"][0], PK["y"][1] + 2.0, WING_YTOP - 1.6, 14.0, 30.0)   # the pack's leads to the dock target
        chan2 = box(x0w + 3.0, xn - 1.0, DOCK["y"][1] - 3.0, WING_YTOP - 1.6, 14.0, 30.0)               # from the target's upper end up the neck to that channel: the first version left solid plastic between them (critic 2)
        chan2 = chan2.fuse(box(x0w + 3.0, PK["x"][0], PK["y"][1] + 2.0, WING_YTOP - 1.6, 14.0, 30.0))
        shellL = wo.cut(wlid).cut(cav).cut(nc).cut(chan).cut(chan2).cut(target).fuse(tongue).fuse(troot(x0w))
        if tabs is not None:
            shellL = shellL.fuse(tabs)
        STRAP_Y = Y_BOT + 70.0                                    # strap guides: two 1.5 mm ribs 27 mm apart on the wing's outer face seat a 25 mm strap round the tree
        SB = dict(d=(DT - 22.0, DT - 10.0), slot=4.5, t=3.0, half=15.0, lug=5.0)     # strap bar: the strap's end threads round it and doubles back, so the strap never crosses the dish's face (critic)
        strap_bar = lambda xf, yc: box(xf - 0.01, xf + SB["slot"] + SB["t"], yc - SB["half"] - SB["lug"], yc + SB["half"] + SB["lug"], *SB["d"]).cut(box(xf - 1, xf + SB["slot"], yc - SB["half"], yc + SB["half"], SB["d"][0] - 1, SB["d"][1] + 1))
        shellL = shellL.fuse(strap_bar(x1w, STRAP_Y))
        for yy in (STRAP_Y - SB["half"] - SB["lug"], STRAP_Y + SB["half"]):          # each lug runs on as a rib over the wall's whole depth: the bar alone tore at a 1.6 mm wall (critic S7, SF 0.69)
            shellL = shellL.fuse(box(x1w - 0.01, x1w + SB["slot"] + SB["t"], yy, yy + SB["lug"], DB + 6.0, DT - 4.0))
        gk_o = box(x0w - 0.6, x0w + 0.6, DOCK["y"][0] - 3.4, DOCK["y"][1] + 3.4, DOCK["d"] - 7.6, DOCK["d"] + 7.6)
        shellL = shellL.cut(box(x0w - 0.1, x0w + 0.6, DOCK["y"][0] - 3.6, DOCK["y"][1] + 3.6, DOCK["d"] - 7.8, DOCK["d"] + 7.8))            # 0.6 mm recess for the dock gasket
        dock_gasket = gk_o.cut(box(x0w - 1, x0w + 1, DOCK["y"][0] - 0.4, DOCK["y"][1] + 0.4, DOCK["d"] - 4.4, DOCK["d"] + 4.4))              # 1.6 mm EPDM foam ring round the connector nose, squeezed to 1.2 between wing and A
        wscrews = []
        for (sx, sy) in WSCREW:
            shellL = shellL.cut(cyl((sx, sy, DT - WLID_T + 0.01), (0, 0, -1), 2.0, 6.5))
            wlid = wlid.cut(cyl((sx, sy, DT - WLID_T - 1), (0, 0, 1), 1.7, 6))
            wscrews.append(cyl((sx, sy, DT), (0, 0, 1), 2.85, 1.65).fuse(cyl((sx, sy, DT), (0, 0, -1), 1.5, 7.5)))
        for k in fix:
            if k.startswith("screw_tabL"):
                x, y = fix[k].Center().x, fix[k].Center().y
                shellL = shellL.cut(cyl((x, y, tab_d0 - 1), (0, 0, 1), 1.7, 10)).cut(cq.Solid.makeCone(1.7, 3.0, 1.3, V(x, y, A_TOP - 1.3), V(0, 0, 1)))
        shellL, wlidL = one(shellL.clean(), "wing base"), one(wlid.cut(ring).clean(), "wing lid")
        air = [box(x0w + 4.0, x0w + 5.0, yy_, yy_ + 1.0, 21.0, 23.0) for yy_ in (DOCK["y"][1] - 2.0, DOCK["y"][1] + 6.0, PK["y"][1] + 4.0)] + [box(xx_, xx_ + 1.0, PK["y"][1] + 4.0, PK["y"][1] + 5.0, 21.0, 23.0) for xx_ in (xn - 4.0, PK["x"][0] + 3.0)]
        v = sum(BA.vol_common(q, shellL) for q in air)
        check("wing: the dock target's leads have an open path to the pack (five probes along it are in air)", v < 0.01, f"{v:.2f} mm3 of plastic in the probes")
        check("wing base has no closed void (one shell)", len(shellL.Shells()) == 1, f"{len(shellL.Shells())} shell(s)")
        v = BA.vol_common(cellw, shellL) + BA.vol_common(cellw, wlidL)
        check(f"wing pack on edge, 1.5 mm oversize on every size ({WP['across'] + 1.5} x {WP['along'] + 1.5} x {WP['deep'] + 1.5}), clear of the wing's base and lid", v < 0.01, f"{v:.2f} mm3")
        v = BA.vol_common(shellL, box(x1w - 1.0, x1w - 0.6, -140.0, -139.6, 20.0, 24.0))
        check("wing outer wall is solid", v > 0.5, f"{v:.2f} of 0.64 mm3 of a probe in the wall")
        x1w = x1w + SB["slot"] + SB["t"]
        WING_INFO = dict(wide=round(x1w - x0w, 1), tall=round(yw, 1), back=round(DT, 2), proud_of_A=round(DT - A_TOP, 2), front=DB, kit_wide=round(2 * x1w, 1))
    else:
        wo = wing_solid(WPK_D0 - 1.9, WING_TOP).cut(ko).cut(ko.translate(V(-GAP_ON, 0, 0))).cut(wing_facets(WING_TOP))
        wlid = wo.intersect(box(-400, 400, -400, 400, WING_TOP - WLID_T, WING_TOP + 1))
        cell = KR.lfh_pack(WPK, WPK_D0, 1)["blue__lfh_pack"]
        cellw = box(WPK["x"][0] - 0.75, WPK["x"][1] + 0.75, WPK["y"][0] - 0.8, WPK["y"][1] + 0.8, WPK_D0, WPK_D0 + 39.6)
        target = docks["dock_targetL"].intersect(box(WING_X[0] - 0.2, 400, -400, 400, -100, 100))
        target = box(WING_X[0] - 0.2, target.BoundingBox().xmax + 0.3, DOCK["y"][0] - 0.2, DOCK["y"][1] + 0.2, DOCK["d"] - 4.2, DOCK["d"] + 4.2)
        wt, x0w, x1w = 1.6, WING_X[0], WING_X[1]
        cav = cq.Workplane(obj=box(x0w + wt, x1w - wt, Y_BOT + wt, WING_YTOP - wt, WPK_D0 - 1.9 + 1.6, WING_TOP - WLID_T + 0.01)).edges("|Z").fillet(1.0).val()
        sh = wt * 0.70711                                       # the big corner facet and the rounded corner, moved in by the wall thickness (the first version left the facet open)
        cav = cav.cut(PV.prism([(x1w - WING_FACET - 1 - sh, WING_YTOP + 1 - sh), (x1w + 1 - sh, WING_YTOP + 1 - sh), (x1w + 1 - sh, WING_YTOP - WING_FACET - 1 - sh)], -60, 100))
        cav = cav.intersect(cq.Workplane(obj=box(x0w - 20, x1w - wt, Y_BOT + wt, WING_YTOP + 20, -60, 100)).edges("|Z").fillet(max(R_OUT - wt, 0.5)).val())
        cav = cav.cut(wing_facets(WING_TOP).translate(V(-0.8, -0.8, -1.2))).cut(box(WING_X[0], target.BoundingBox().xmax + 1.4, DOCK["y"][0] - 1.4, DOCK["y"][1] + 1.4, DOCK["d"] - 5.6, DOCK["d"] + 5.6))
        cav = cav.cut(keepout(True, 1.6).translate(V(0, 0, -FLOOR + 1.6))).cut(keepout(True, 1.6).translate(V(-GAP_ON, 0, -FLOOR + 1.6)))
        shellL = wo.cut(wlid).cut(cav).cut(target).fuse(tongue).clean()
        wlidL = wlid.fuse(tabs).clean()
        for k in fix:
            if k.startswith("screw_tabL"):
                x, y = fix[k].Center().x, fix[k].Center().y
                wlidL = wlidL.cut(cyl((x, y, tab_d0 - 1), (0, 0, 1), 1.7, 10)).cut(cq.Solid.makeCone(1.7, 3.0, 1.3, V(x, y, A_TOP - 1.3), V(0, 0, 1)))
        shellL, wlidL = one(shellL, "wing base"), one(wlidL, "wing lid")
        v = BA.vol_common(cellw, shellL) + BA.vol_common(cellw, wlidL)
        print("wing pack worst vs base at", [(round(q.Volume(), 2), [round(c, 1) for c in (q.BoundingBox().xmin, q.BoundingBox().xmax, q.BoundingBox().ymin, q.BoundingBox().ymax, q.BoundingBox().zmin, q.BoundingBox().zmax)]) for q in cellw.intersect(shellL).Solids()][:6])
        check("wing pack at its TEDx worst case (111.6 x 72.5 x 39.6) clear of the wing's base and lid", v < 0.01, f"{v:.2f} mm3")
        fx, fy = WING_X[1] - WING_FACET / 2 - 0.57, WING_YTOP - WING_FACET / 2 - 0.57        # 0.8 mm inside the middle of the big corner facet
        v = BA.vol_common(shellL, box(fx - 0.15, fx + 0.15, fy - 0.15, fy + 0.15, 28.0, 32.0))
        check("wing wall is solid behind the big corner facet (it was open in the first build)", v > 0.3, f"{v:.2f} of 0.36 mm3 of a probe 0.8 mm inside the facet is wall")
        pk_refs = None
        WING_INFO = None
    for sgn, n in ((1, "L"), (-1, "R")):
        m = (lambda s: s) if sgn > 0 else (lambda s: s.mirror("YZ"))
        wings[f"bshell_{n}"], wings[f"lid_b{n}"], wings[f"bcell_{n}"] = m(shellL), m(wlidL), m(cell)
        src = pk_refs if pk_refs is not None else KR.lfh_pack(WPK, WPK_D0, 1)
        refs.update({k.replace("__", f"__{n}_", 1): m(v) for k, v in src.items()})
        if VAR_V:
            refs[f"gasket__{n}_lfh_dock_gasket"] = m(dock_gasket)
            refs[f"metal__{n}_lfh_lid_screws"] = m(KR.fuse(wscrews))
    v = sum(BA.vol_common(a, b) for a in (shellL, wlidL) for b in (base, lid, gasket))
    check("wing clear of A when home", v < 0.01, f"{v:.2f} mm3")
    if stand is not None:
        import math
        v = sum(BA.vol_common(stand, q) for q in (shellL, wlidL, shellL.mirror("YZ"), wlidL.mirror("YZ")))
        wing_back = WING_INFO["back"]
        ang = math.degrees(math.atan2(STAND_FOOT[1] - wing_back, STAND_FOOT[0] - Y_BOT))
        STAND_INFO = dict(axis_y=round(Y_AX, 2), axis_d=round(SFA + STAND["axis_h"], 2), open_deg=STAND["open_deg"], dish_to_ground_deg=round(ang, 1), foot=[round(STAND_FOOT[0], 1), round(STAND_FOOT[1], 1)],
                          stand_cm3=round(stand.Volume() / 1000, 1), folded_proud_of_wings=round(SFA + STAND["leaf_t"] + STAND["t"] - wing_back, 2), lid_gap=round(STAND["spacer"] + STAND["leaf_t"], 1))
        # ---- loads on the stand and the wings (hand statics from estimated masses; no FEA)
        g = 9.81
        mass = dict(dish=1.10, A=0.27 + 0.24 + 1.00 + 0.12 + 0.15 + 0.15, wing=0.15 + 0.816 + 0.05, stand=round(stand.Volume() * 1.07e-6, 2) + 0.12)     # kg: A = base + aluminium lid + two packs + Pi stack + board + small parts
        com = dict(dish=(0.0, -4.0), A=((Y_TOP + Y_BOT) / 2 - 25.0, 27.0), wing=(Y_BOT + 80.0, (WING_INFO["front"] + wing_back) / 2), stand=((Y_AX + STAND_FOOT[0]) / 2, (SFA + STAND_FOOT[1]) / 2))
        mt = mass["dish"] + mass["A"] + 2 * mass["wing"] + mass["stand"]
        cy = (mass["dish"] * com["dish"][0] + mass["A"] * com["A"][0] + 2 * mass["wing"] * com["wing"][0] + mass["stand"] * com["stand"][0]) / mt
        cd = (mass["dish"] * com["dish"][1] + mass["A"] * com["A"][1] + 2 * mass["wing"] * com["wing"][1] + mass["stand"] * com["stand"][1]) / mt
        Wp, Fp = (Y_BOT, wing_back), STAND_FOOT
        gl = math.hypot(Fp[0] - Wp[0], Fp[1] - Wp[1])
        ux, uy = (Fp[0] - Wp[0]) / gl, (Fp[1] - Wp[1]) / gl                    # along the ground, from the wings' corner to the foot
        along = lambda q: (q[0] - Wp[0]) * ux + (q[1] - Wp[1]) * uy
        s_c, s_h = along((cy, cd)), along((Y_AX, SFA + STAND["axis_h"]))
        r_foot = mt * g * s_c / gl
        torque = r_foot * abs(gl - s_h) / 1000.0
        LOADS = dict(mass_kg=round(mt, 2), com_from_wing_corner_mm=round(s_c, 1), base_mm=round(gl, 1), foot_reaction_N=round(r_foot, 1), hinge_torque_total_Nm=round(torque, 2), hinge_rating_Nm_each=1.6,
                     hinge_safety=round(2 * 1.6 / torque, 2), tip_margin_back_mm=round(gl - s_c, 1), tip_margin_front_mm=round(s_c, 1))
        check("kickstand loads at 100 degrees (hand statics, estimated masses): two 1.6 N m hinges hold the kit with a factor of 1.5 or more, and the centre of mass sits 25 mm or more inside both supports",
              LOADS["hinge_safety"] >= 1.5 and min(LOADS["tip_margin_back_mm"], LOADS["tip_margin_front_mm"]) >= 25.0, json.dumps(LOADS))
        arm, lever = 0.5 * (x1w - x0w), (TONGUE_Y[1] - TONGUE_Y[0])
        peel = mass["wing"] * g * arm / max(wing_back - 43.5 - WING_INFO["front"], 1.0)
        WLOAD = dict(wing_kg=round(mass["wing"], 2), hanging_shear_MPa_on_two_tongues=round(mass["wing"] * g / (2 * 14.0 * 2.0), 2), pull_off_at_the_tongues_N_when_lying_flat=round(peel, 1), magnet_hold_N=4.5)
        check("wing hold (hand statics): hanging on a tree the two tongues carry it in shear at under 1 MPa; lying flat the pull at the tongues exceeds the connector magnets, so the lock screw is REQUIRED in the field",
              WLOAD["hanging_shear_MPa_on_two_tongues"] < 1.0, json.dumps(WLOAD))
        # A on its own (A is a product by itself; the wings are extensions): rests on A's lower back edge and the plate's foot
        Ap = (Y_BOT + 1.0, A_TOP - 1.0)
        ma = mass["dish"] + mass["A"] + mass["stand"]
        cya = (mass["dish"] * com["dish"][0] + mass["A"] * com["A"][0] + mass["stand"] * com["stand"][0]) / ma
        cda = (mass["dish"] * com["dish"][1] + mass["A"] * com["A"][1] + mass["stand"] * com["stand"][1]) / ma
        gla = math.hypot(Fp[0] - Ap[0], Fp[1] - Ap[1])
        uxa, uya = (Fp[0] - Ap[0]) / gla, (Fp[1] - Ap[1]) / gla
        sca = (cya - Ap[0]) * uxa + (cda - Ap[1]) * uya
        sha = (Y_AX - Ap[0]) * uxa + (SFA + STAND["axis_h"] - Ap[1]) * uya
        ra = ma * g * sca / gla
        ALONE = dict(mass_kg=round(ma, 2), dish_to_ground_deg=round(math.degrees(math.atan2(Fp[1] - Ap[1], Fp[0] - Ap[0])), 1), hinge_safety=round(2 * 1.6 / max(ra * abs(gla - sha) / 1000.0, 1e-6), 2),
                     tip_margin_front_mm=round(sca, 1), tip_margin_back_mm=round(gla - sca, 1))
        check("A on its own on the kickstand (no wings): usable dish angle, hinges hold with a factor of 1.5 or more, centre of mass 25 mm or more inside both supports",
              20.0 < ALONE["dish_to_ground_deg"] < 50.0 and ALONE["hinge_safety"] >= 1.5 and min(ALONE["tip_margin_front_mm"], ALONE["tip_margin_back_mm"]) >= 25.0, json.dumps(ALONE))
        check("kickstand folded: clear of both wings; open at 100 degrees the dish stands at a usable angle (on the wings' lower back corners and the plate's foot)", v < 0.05 and 20.0 < ang < 50.0, json.dumps(STAND_INFO))
    v = sum(BA.vol_common(fix[k], b) for k in fix if k.startswith("screw_tabL") for b in (base, wlidL)) + sum(BA.vol_common(fix[k], b) for k in fix if k.startswith("screw_lid") for b in (base, lid, gasket))
    check("screws clear of the parts they pass through", v < 0.05, f"{v:.2f} mm3")
    wb = shellL.BoundingBox()
    size = dict(kit_wide=round(2 * wb.xmax, 1), kit_tall=round(Y_TOP - Y_BOT, 1), hang=round(PV.YB - Y_BOT, 1), A_back=round(A_TOP, 2), wing_back=round(WING_INFO["back"] if WING_INFO else WING_TOP, 2), wing=WING_INFO, A_wide=2 * A_HALF,
                board_mm2=round(BRD_AREA), kit_Wh=173 if VAR_W else round(115.2 + 2 * WPACK["wh"]) if VAR_V else 230 if VAR_U else 199, tedx=dict(kit_wide=305.8, kit_tall=179.6, hang=31.6, A_back=80.0, wing_back=56.9, kit_Wh=230))
    check("size", True, json.dumps(size))
    if dish_d is not None:
        half = box(0, 400, -400, 100, -100, 100)
        halves = [("A base, +x side", base.intersect(half)), ("A base, -x side (mirrored)", base.mirror("YZ").intersect(half)), ("wing, home", shellL), (f"wing, {GAP_ON:.0f} mm out", shellL.translate(V(GAP_ON, 0, 0)))]
        for nm, part in halves:
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"{nm} vs the dish STEP: no interference", v < 0.05, f"{v:.2f} mm3, gap {g:.2f} mm")
        slide = []
        for dy in (-2.5, -5.0, -8.0, -12.0, -16.0, -20.0, -25.0):
            for nm, part in halves[:2]:
                v = BA.vol_common(part.translate(V(0, dy, 0)), dish_d)
                if v > 0.05:
                    slide.append(f"{nm} at {-dy:.1f}: {v:.1f} mm3")
        mc4 = refs.get("black__cab_mc4_cable_connectors")
        if mc4 is not None:
            v = BA.vol_common(mc4, dish_d) + BA.vol_common(mc4, wings["bshell_R"]) + BA.vol_common(mc4, wings["lid_bR"])
            check("solar: the mated MC4 cable connectors and their first 60 mm of cable clear the dish and the right wing", v < 0.05, f"{v:.2f} mm3")
        check("A slides on along the dish from 25 mm short (7 positions, both sides)", not slide, "; ".join(slide) or "clear")
        if adapter is not None:
            lifts = {dz: round(max(BA.vol_common(p.translate(V(0, 0, dz)), dish_d) for _, p in halves[:2]), 1) for dz in (0.8, 1.6, 2.0, 3.0)}   # several lifts: OCC sometimes returns 0 for one of them
            check("once home A cannot lift off: lifted away from the dish it runs into the lips", sum(v > 5.0 for v in lifts.values()) >= 3, f"overlap in mm3 by lift in mm: {lifts}")
            v = BA.vol_common(adapter, base)
            check("latch plate clear of A's base", v < 0.05, f"{v:.2f} mm3")
    plugs = PV.starlink_plugs()
    refs.update(KR.starlink_plugs())
    refs.update({f"metal__{k}": v for k, v in fix.items()})
    tn = PV.TUNNEL
    if VAR_U:                                                         # split EPDM grommets with a hole for each cable (the plugs stay inside the tunnel)
        ports["port_grommet"] = ports["port_grommet"].fuse(cyl((10.0, tn["y0"] - WALL - 1.5, 10.5), (0, 1, 0), 4.8, 1.0)).fuse(cyl((10.0, tn["y0"] + 0.5, 10.5), (0, 1, 0), 4.8, 1.0)).cut(cyl((10.0, tn["y0"] - WALL - 3, 10.5), (0, 1, 0), 2.5, 12))     # 5 mm jacketed 2-core DC cable
        ports["port_grommet2"] = ports["port_grommet2"].fuse(cyl((-tn["x"] - WALL - 1.5, -26.0, 10.5), (1, 0, 0), 4.8, 1.0)).fuse(cyl((-tn["x"] + 0.5, -26.0, 10.5), (1, 0, 0), 4.8, 1.0)).cut(cyl((-tn["x"] - WALL - 3, -26.0, 10.5), (1, 0, 0), 2.9, 12))
    refs["gasket__grommet"] = ports["port_grommet"]
    if "port_grommet2" in ports:
        refs["gasket__grommet2"] = ports["port_grommet2"]
    if VAR_V and not VAR_W:
        pads = KR.fuse([box(cx - 12, cx + 12, (pk["y"][0] + pk["y"][1]) / 2 - 12, (pk["y"][0] + pk["y"][1]) / 2 + 12, BAT["d"][1], A_IN) for pk in PACKS for cx in ((pk["x"][0] + pk["x"][1]) / 2 - 25, (pk["x"][0] + pk["x"][1]) / 2 + 25)])   # four 24 x 24 pads of SOFT foam: big firm pads pushed the lid off its gasket (critic S1)
        refs["gasket__battery_pads"] = pads                           # 1.5 mm closed-cell silicone foam on the lid, squeezed to the gap: holds both packs down when the lid is on
    if covers:
        covscr = KR.fuse([cyl((A_HALF + 2.5, yy, COVER_SCREW["d"]), (1, 0, 0), 2.8, 2.0).fuse(cyl((A_HALF + 2.5, yy, COVER_SCREW["d"]), (-1, 0, 0), 1.5, 8.0)) for yy in COVER_SCREW["y"]])
        vsc = sum(BA.vol_common(covscr, q) for q in list(inner.values()) + list(docks.values()) + [v_ for k_, v_ in refs.items() if "__L_mx" in k_ and "target" not in k_ and "pads" not in k_])
        check("side cover screws: M3 x 8 into blind inserts in A's wall, clear of the dock, the board and every part", vsc < 0.01 and BA.vol_common(covscr, covers["cover_L"]) < 0.5, f"{vsc:.2f} mm3 against parts")
        vc = BA.vol_common(covers["cover_L"], lid) + (BA.vol_common(covers["cover_L"], stand) if stand is not None else 0.0) + BA.vol_common(covers["cover_L"], base) + sum(BA.vol_common(covers["cover_L"], q) for k_, q in refs.items() if "__L_mx_spring" in k_ or "__L_mx_pins" in k_)   # A's half of the dock; the target half belongs to the wing
        check("side cover (A used alone): seats on A's side, its tongues in the wing's slots, clear of the dock's pins", vc < 0.05, f"{vc:.2f} mm3; {covers['cover_L'].Volume() * 1.07 / 1000:.0f} g in ASA if solid")
    v = BA.vol_common(plugs, base)
    check("Starlink plugs clear of A", v < 0.01, f"{v:.2f} mm3")

    # ---- export: every part in the true dish frame
    out = V2 / "out" / "step" / NAME
    out.mkdir(parents=True, exist_ok=True)
    printed = dict(A_base=base, A_lid=lid, A_gasket=gasket, wing_L_base=wings["bshell_L"], wing_L_lid=wings["lid_bL"], wing_R_base=wings["bshell_R"], wing_R_lid=wings["lid_bR"])
    if adapter is not None:
        printed["latch_plate"] = adapter
    if stand is not None:
        printed["stand"] = stand
    for old in out.glob("*.step"):
        old.unlink()
    manifest = {}
    for k, sld in printed.items():
        cq.exporters.export(cq.Workplane(obj=BA.to_dish(sld)), str(out / f"{k}.step")); manifest[k] = dict(kind="made", material={"A_lid": "lid", "A_gasket": "gasket", "latch_plate": "plate", "stand": "lid", "stand_bar": "lid"}.get(k, "wing" if k.startswith("wing") else "shell"))
    for k, sld in refs.items():
        mat, nm = k.split("__", 1)
        cq.exporters.export(cq.Workplane(obj=BA.to_dish(sld)), str(out / f"ref_{nm}.step")); manifest[f"ref_{nm}"] = dict(kind="bought", material=mat)
    if stand is not None:
        for k, sld in opened.items():
            mat, nm = k.split("__", 1)
            cq.exporters.export(cq.Workplane(obj=BA.to_dish(sld)), str(out / f"{nm}.step")); manifest[nm] = dict(kind="pose", material=mat)
        (out / "stand.json").write_text(json.dumps(STAND_INFO, indent=1))
    for k, sld in covers.items():
        cq.exporters.export(cq.Workplane(obj=BA.to_dish(sld)), str(out / f"{k}.step")); manifest[k] = dict(kind="accessory", material="shell")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    if stand is not None:
        wings["lid_stand"] = stand
    allp = dict(base=base, lid=lid, gasket=gasket, **{("port_" if k.split("__")[1].split("_")[0] in ("mc4neg", "mc4pos", "m8", "button", "vent") else "ref_") + k: v for k, v in refs.items()}, **wings)
    if adapter is not None:
        allp["adapter"] = adapter
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([BA.to_dish(s) for k, s in allp.items()])), str(V2 / "out" / "step" / f"{NAME}_assembly.step"))
    vols = {k: round(s.Volume() / 1000, 1) for k, s in printed.items()}
    bed = 256.0                                                       # Bambu P1P
    fit = {}
    for k, sld in printed.items():
        bb = sld.BoundingBox()
        dims = sorted((bb.xlen, bb.ylen, bb.zlen))
        fit[k] = [round(d, 1) for d in dims]
    bad = {k: d for k, d in fit.items() if d[2] > bed - 6 or d[1] > bed - 6}
    grams = {k: round(v * 1.27, 0) for k, v in vols.items() if not k.startswith(("A_lid", "A_gasket"))}
    check("print audit: every printed part fits the P1P bed (256 x 256 x 256, 3 mm margin each side)", not bad, json.dumps(dict(sizes_mm=fit, too_big=bad, petg_g_solid_upper_bound=grams, total_g_upper_bound=sum(grams.values()))))
    (V2 / "state" / f"{NAME}_checks.json").write_text(json.dumps(dict(size=size, printed_cm3=vols, checks=CHECKS), indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print("printed volumes, cm3:", vols)
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    for c in fails:
        print("FAIL", c["name"], c["value"])
    if "--no-render" not in FLAGS:
        import prelim_trap_render as R
        G, T, ST = (0.17, 0.18, 0.20), (0.55, 0.56, 0.59), (0.62, 0.63, 0.65)
        R.COL.update(base=G, lid=(0.13, 0.14, 0.16), gasket=(0.8, 0.3, 0.2), adapter=(0.3, 0.3, 0.32), screw=ST)
        MAT = dict(gasket=(0.75, 0.25, 0.15), lid=(0.13, 0.14, 0.16), red=(0.75, 0.08, 0.06), pcbgreen=(0.10, 0.42, 0.25), pcbblack=(0.08, 0.09, 0.10), metal=ST, black=(0.07, 0.07, 0.08), gold=(0.85, 0.65, 0.15), blue=(0.16, 0.36, 0.66), alu=(0.75, 0.76, 0.78),
                   white=(0.92, 0.92, 0.88), grey=(0.33, 0.34, 0.36), glow=(0.55, 0.85, 1.0))
        for k in allp:
            if "__" in k:
                R.SUB[k] = MAT[k.split("_", 1)[1].split("__")[0]]
        for n in "LR":
            R.SUB.update({f"bshell_{n}": T, f"lid_b{n}": T, f"bcell_{n}": None})
        R.render(allp, dish, V2 / "out" / "views", A_IN, prefix=NAME)
        R.extra_shots(allp, dish, V2 / "out" / "views", NAME)


if __name__ == "__main__":
    main()
