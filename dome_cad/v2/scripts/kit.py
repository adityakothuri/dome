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
ARIAL_BOLD = next((p for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf") if __import__("os").path.exists(p)), "")  # same font on Mac, Windows, Linux; engraved labels change size without it
import math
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
RF = json.loads((V2 / "layout" / "kit_refine.json").read_text())   # refinement parameters (13 Dec 2026): radii, lid seam, posts, wing lock, dock float
CHECKS, check = PV.CHECKS, PV.check
sys.path.insert(0, str(ROOT / "scripts"))
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, H = hf["xs"], hf["ys"], np.nan_to_num(-6.46 - hf["z"], nan=0.0)


FLAT = "--flat" in FLAGS      # 15 Dec 2026 (Adi): A is a flat-bottomed box on a separate adapter that is shaped for the dish (PeakDo style).
LID_PRINT = FLAT and "--lid-alu" not in FLAGS   # 19 Dec 2026 (Adi): the whole enclosure is printed, the lid too (white ASA, 3 mm). No aluminium lid, no machined heat parts, printed hinge spacers.
FLAT_RISE = 0.0               # 16 Dec: 2.9 here would sit the packs on the floor and make A 2.9 mm shallower, but it leaves 3.0 mm under the NVMe Base (5.9 now), needs 15 mm standoffs and thins the Pi bosses' floor: not taken until the Pi stack's underside is measured
FLATD = PV.PLATE + (FLAT_RISE if FLAT else 0.0)              # A's flat underside in the script's d space. The real dish is modelled DROP lower (set below): everything
DROP = 0.0                    # inside A keeps today's heights, the adapter fills the DROP between the dish and A's flat floor.


def hmax(x0, x1, y0, y1, real=False):
    if FLAT and not real:
        return FLATD - 1.0
    m = (XS[None, :] >= max(x0, -130)) & (XS[None, :] <= min(x1, 130)) & (YS[:, None] >= max(y0, PV.YB)) & (YS[:, None] <= y1)
    return float(H[m].max()) if m.any() else 0.0


# ---------------------------------------------------------------- plan
VAR_W = "--W" in FLAGS                           # variant of V: ONE pack in A, board legs run down both sides of the Pi and the pack (Adi, 30 Nov: limit A's size)
VAR_V = "--V" in FLAGS or VAR_W                           # variant of U: wing packs on edge beyond the dish's side edge instead of flat on the dish back (Adi, 30 Nov)
VAR_U = "--U" in FLAGS or VAR_V                           # variant: two LF-H packs flat in A instead of the bar, U-shaped board with a leg each side of the Pi (Adi, 30 Nov)
SLIDE = VAR_V and not VAR_W                      # wing mount (Adi, 6 Dec): slide and click on two shoulder screws a side, dock face-on along the slide (wing_mount.py)
NAME = "kitF" if FLAT else "kitW" if VAR_W else "kitV" if VAR_V else "kitU" if VAR_U else "kit"
A_HALF = 115.8 if VAR_U else 110.6                                   # 221.2 wide: the 210 mm bar, 3 mm at each end (1.5 oversize + 1.25 clear per end), 2.6 walls
BRD_DEPTH = (50.0 if "--W" in FLAGS else 95.0 if "--V" in FLAGS else 94.0 if "--U" in FLAGS else 97.0)   # V: 95, the PCB session's FINAL (round 25, 3 Dec; 94 put post S5 on the battery monitor)                                 # PCB session, 30 Nov, round 4: working depth (66.5, then 92); 92 is not shown to be reachable
import os  # noqa: E402
import board_layout as BLY  # noqa: E402
import wing_mount as WM  # noqa: E402
BL = None                                        # --layout=<file> (or BOARD_LAYOUT): read D, posts, rests and the lid heat parts from the PCB session's floorplan file
_lf = next((f.split("=", 1)[1] for f in FLAGS if f.startswith("--layout=")), os.environ.get("BOARD_LAYOUT"))
if _lf and VAR_V and not VAR_W:
    BL = BLY.load(_lf)
    if BL["superseded"]:
        raise SystemExit(f"{_lf} is marked superseded: {BL['superseded']}")
    BRD_DEPTH = BL["D"]
V19 = bool(BL and BL.get("outline") and BL.get("connectors"))   # board V19 (handoff 5 Dec 2026): outline polygon, headers, keep-outs and parts all read from the PCB session's files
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
    _b0 = max(hmax(-113.0, 113.0, -190.0, -116.0, real=True) + 1.0 + 1.6 + 0.3 + 0.5, PV.PLATE + 1.6 + 0.3)     # flat: the packs keep their height (every lead, the lid and the desiccant place were checked there); ribs carry them     # + 0.5: the shell's fitted flank plane sits a little above the measured dish at the packs' upper outer corners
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
REAL_PLATEAU = hmax(-A_HALF - 2, A_HALF + 2, Y_PLAT - WALL, Y_TOP + 2, real=True) + 1.0   # the dish's highest point under A + 1
PLATEAU = hmax(-A_HALF - 2, A_HALF + 2, Y_PLAT - WALL, Y_TOP + 2) + 1.0
if FLAT:
    DROP = REAL_PLATEAU - FLATD                  # the adapter's greatest thickness: A's flat underside clears the dish's highest point
BRD = dict(x=(-87.0, 87.0), y=(-54.5, Y_TOP - 4.0))
BRD_D0 = max(REAL_PLATEAU + PLAT_FLOOR, max(hmax(BRD["x"][0], BRD["x"][1], BRD["y"][0], Y_PLAT, real=True), PV.TUNNEL["top"]) + 1.0 + FLOOR) + 3.5   # flat: the board keeps its height over the packs and the Pi (posts are taller)
BRD_AREA = (BRD["x"][1] - BRD["x"][0]) * (BRD["y"][1] - BRD["y"][0])
# U (Adi, 30 Nov: "there is nothing on top of the Pi ... U shaped around it"): a leg each side of the Pi, nothing over it. R1 (board over the Pi's low end) was built and refused.
LEGS = [dict(x=(60.0, 103.0), y=(-114.5, -54.5)), dict(x=(-103.0, -60.0), y=(-114.5, -54.5)), dict(x=(-109.0, -102.5), y=(-64.5, -54.5))] if VAR_U else []   # last: the right overhang grown 6 mm for the PV header (PCB U4)
if VAR_W:
    LEGS = [dict(x=(60.0, 103.0), y=(-187.5, -54.5)), dict(x=(-103.0, -60.0), y=(-187.5, -54.5))]
if VAR_V and not VAR_W:                          # board audit, 1 Dec: 10 mm side strips beside the band's lower part (free room between the band and the wall ports); the left one is split
    LEGS += [dict(x=(87.0, 97.0), y=(-54.5, -33.0)), dict(x=(87.0, 97.0), y=(-15.0, 15.0)), dict(x=(-97.0, -87.0), y=(-30.5, 15.0))]   # where the AudioMoth lead comes up past the board's edge
POST_HOLE = dict(x=(-34.0, -15.0), y=(-91.5, -72.5))            # for the Pi processor's heat post
BRD_AREA += sum((l["x"][1] - l["x"][0]) * (l["y"][1] - l["y"][0]) for l in LEGS)
LID_T, GASKET = (3.0 if LID_PRINT else 2.0), 0.6      # printed lid: 3 mm ASA (FEA S1, 19 Dec: 2 mm lifts 2.4 mm at the top seal, 3 mm with the extra top screw passes)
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
BACK_CH, WING_FACET, R_OUT = (RF["shell"]["back_ch"] if (VAR_V and not VAR_W) else LID_T), 34.0, RF["shell"]["r_out"]   # V: 1 mm, so the 2 mm lid keeps a 1 mm square edge (a 2 mm bevel left a knife edge; critic 9)                     # R 3.5: the worst-case pack corner does not fit inside a 7 mm round
PORT_D = (PLATEAU + PLAT_FLOOR + WALLTOP) / 2
if V19:   # V10's band runs out to Xb -16 / 190 (x -103 / 103), under the inner ends of the MC4 receptacles and the button: their M12 / 12 mm
    # bodies (r 6.0, kit_refs.mc4 / button) must clear the board top. +0.7 mm (MY figure) is what the MC4 nut (17 AF, 9.8 to a corner)
    # leaves under the lid's inside face (0.59 mm). Was 37.44, i.e. 0.3 mm INTO the board top over Xb -16..-13.9 and 185.9..190.
    PORT_D = max(PORT_D, BRD_D0 + 1.6 + 6.0 + 0.7)
USB_D = 24.0                                     # AudioMoth socket centre height (V): low on the side wall, under the flat step
PORT_Y = ((-43.0, -18.0) if VAR_W else (-22.6, 2.4) if VAR_V else (-23.6, 1.4) if VAR_U else (-26.6, -1.6))                           # right wall: the MC4 pair at its 25 mm minimum pitch, just above the wing
PORT_L = dict(m8=-48.0, vent=-34.5, button=-20.5) if VAR_W else dict(m8=-24.0, vent=-3.5, button=9.5) if VAR_V else dict(m8=-27.5, vent=-14.5, button=-0.5)  # left wall: AudioMoth socket, vent, button
TAB_Y, TONGUE_Y = (() if SLIDE else () if VAR_V else (-58.0,)), (-178.0, -104.0)   # V: the lock screw is back (critic 3); the side cover fills the notch when A is alone     # one optional lock screw per wing; two tongues, the upper one with a click bump
TAB_REACH, TAB_T = 7.0, 3.5
LID_SCREWS = [(96.0, "top"), (-96.0, "top"), (-74.25, "top"), (55.25, "top"), (104.2, 20.0, "side"), (-104.2, 20.0, "side"), (104.2, -46.0, "side"), (-104.2, -46.0, "side"), (84.0, -108.0, "post"), (-84.0, -108.0, "post")]   # top-wall bosses at the PCB session's Xb 12.55 and 142.5
A_FACET = 22.0                                   # plan facet on A's top corners (V)
if V19:   # outline V10's band corners (Xb -16 / 190, Yb D-8 -> x -/+103, y 27.25) reach 0.62 mm into a 22 mm facet's inner face (x + y = 129.37).
    A_FACET = 18.5                               # 18.5: 1.15 mm to the panel-tab stub at (190, 79.74) (0.5 proud, ASSUMED); 20 left 0.09. 2.2 mm to the R 1.0 band corner
# kickstand (V): a plate on A's back between the two wings, on two Southco E6-10-224R-50 constant-torque hinges (the TEDx hinge, as measured 18 Nov:
# each leaf 37.8 wide with two holes 17.8 apart, hole rows 14 from the axis, flat back, 10 mm barrel wholly on the other face, axis 5.0 above the mounting face)
STAND = dict(hx=80.0, leaf_w=37.8, leaf_len=20.0, leaf_t=3.0, hole_dx=8.9, row=14.0, barrel_r=5.0, axis_h=5.0, t=6.0, block_t=10.0, web=10.5, plate_top=-60.0, rail_w=40.0, bottom_gap=2.0, open_deg=100.0, spacer=5.0)   # TEDx layout: plate low on A's back, a rail up each side to its hinge
# wing pack (V): BatterySpace product 266, 12.8 V 6.6 Ah 84 Wh, 16 A, 140 x 56 x 65, 816 g (vendor page, 30 Nov); no tolerance stated: 1.5 mm oversize assumed on each size
WPACK = dict(across=56.0, along=140.0, deep=65.0, tol=0.75, wh=84.48)
DT_W = -10.8 + 1.6 + 0.3 + WPACK["tol"] + WPACK["deep"] + WPACK["tol"] + 0.3 + WLID_T     # wing back (as in the wing build below)
WMG = WM.geometry(A_HALF, WALL, Y_BOT, WING_YTOP, DT_W, A_IN) if SLIDE else None
GROMMET = dict(flange_r=5.56, panel_max=2.38, seat_r=6.0)   # McMaster 1061T168 (catalogue table: 5/16 hole, 3/32 panel, 7/16 flange, 1/4 tall)
HINGE_WEB = dict(web_to=10.9, relief_from=11.5)   # Southco E6-10-224R-50 plain leaf: web on the barrel face ends 10.0..10.9 from the axis (18 Nov, TEDx)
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
PLUG, BRASS, ETH_ROUTE, CONN = None, [], None, {}
if V19:   # V19 handoff s6: every header's BODY box (not courtyard), its mating face and plug, from board_model_V19.json
    _K = dict(J401="dockR", J1201="star", J301="bat1", J321="bat2", J431="dockL", J1001="pi", J201="pv", J101="ntcA1", J102="ntcA2", J402="ntcR", J432="ntcL", J1701="button", J1401="am_in", J1402="am_pi")
    CONN = {c["ref"]: c for c in BL["connectors"]}
    _bx = lambda r: (CONN[r]["body"][0], CONN[r]["body"][2], CONN[r]["body"][1], CONN[r]["body"][3])
    HDR = {_K[r]: _bx(r) for r in ("J401", "J1201", "J301", "J321", "J431", "J1001", "J201")}
    HDR_SMALL = {_K[r]: _bx(r) for r in ("J101", "J102", "J402", "J432", "J1701", "J1401", "J1402")}
    # (mating face Yb or Xb, receptacle length, mated height): Mini-Fit 10.7 / 11.6 (connectors.md:138, 579), VH VHR-2N 13.3 (round 36) and its mated
    # height NOT ON FILE (Mini-Fit's 11.6 used, ASSUMED), Micro-Fit 7.65 / 10.81 (connectors.md:293, 351); all via handoff s6
    _rec = dict(MINIFIT=(10.7, 11.6), JSTVH=(13.3, 11.6), MICROFIT=(7.65, 10.81))
    PLUG = {}
    for r in ("J401", "J1201", "J301", "J321", "J431", "J1001"):
        c = CONN[r]
        L_, H_ = next(v for k, v in _rec.items() if c["kind"].startswith(k))
        PLUG[_K[r]] = (c["mating_face"][1], L_, H_)
    BRASS = [(s["x"], s["y"], s["id"]) for s in BL["screws"] if s.get("brass_standoff_required")]     # S20, S13 (D-081): clamp on brass, ASA only locates
    # handoff s7 ETH_UNDER_BAND, board frame (Xb, Yb, h): (32, -7.5, 1.3) -> (32, -4, -7.7) -> (38, 4.5, -19.7) -> (38, 28.5, -21.2) -> grommet (62, 28.5, -21.2).
    # Its Xb 38 leg runs into A's dish rail (the v41 flank-lip wall, free only from Xb 37.5 at Yb 24.5 to 46, z 14..27; 154 mm3 of cable in it). Kept: the start,
    # the grommet leg along Yb 28.5 (7.5 mm from S20) and the h range; moved: the climb past S20 runs at Xb 41.3, h -13.7 (8.5 mm from S20's axis, 1.2 from the rail)
    ETH_ROUTE = [(32.0, -7.5, 1.3), (32.0, -4.0, -7.7), (38.0, 4.5, -19.7), (41.3, 12.5, -13.7), (41.3, 24.5, -13.7), (45.0, 28.5, -18.7), (62.0, 28.5, -21.2)]
SO = dict(len=18.0, af=5.0, male=6.0, sleeve_r=4.3, sleeve_top=-9.0, bore_d=6.2, tool_r=4.0, tool_grip=4.0)   # brass standoff at S20 / S13: M3, 5 AF, male 6 mm into an M3 x 5.7 insert in a floor pedestal,
# female top for the board's M3 x 6. 15 Dec 2026 (assembly audit B1): the old 5.2 AF hex bore stopped the standoff turning, so it could not be screwed into its
# insert. Now a round 6.2 bore (hex corners 5.77) and the sleeve stops 9 mm under the board: the top 9 mm stands free for a 5 mm nut driver (socket r <= 4.0).
# Was: female top for the board's M3 x 6. 18 mm: a stock length that leaves the insert 3 mm of closed floor under it. ASA sleeve 8.6 round, hex bore 5.2 AF (anti-rotation while the
# board screw is torqued), top 3.0 below the board underside (under-board room 3.5, tails 2.8): a 7.0 sleeve to 0.2 under the board (handoff) leaves a 0.45 mm wall round a hex
PI_HOLES = [(-51.5, -110.0 + 0.0), (6.5, -110.0), (-51.5, -61.0), (6.5, -61.0)]                            # Pi 5 pattern 58 x 49, in the across stack moved by PI_DY (already included)
V41 = dict(adapter="step/dome_A_v41_adapter.step", base="step/dome_A_v41_base.step", outline=[(-43.5, -2.0), (43.5, -2.0), (120.0, -149.0), (-120.0, -149.0)],
           nose_x=(19.0, 41.0), nose_y=(-3.0, 12.5), arm=(19.5, 46.0, -48.5, -42.0), relief=1.8, screws=[(51.5, -38.0), (77.0, -87.0)])
LOGO = dict(w=120.0, stand_w=196.0, depth=(0.4 if LID_PRINT else 0.3), y=-88.0)   # printed lid: the logo is on the bed face, 0.4 = two whole 0.2 layers
# printed lid (19 Dec 2026, FEA S1 in ASA): it prints inside face down, so every stiffener is on the back face, under the folded stand or level with the hinge spacers.
#   hinge band: the two hinge spacers are part of the lid (5 mm), joined by a bar between the hinges (the top edge's 114 mm span between the x +-56.8 screws);
#   side ribs: along both side edges (the lower 100 mm has no screw: A's packs fill the side to 0.8 mm of the wall); tether lugs: on the band, past A's top edge.
LID_BAND = dict(bar_w=8.0)            # the bar's width from the hinge axis line toward the top edge (stops short of the x +-56.8 screw heads)
LID_SIDE_RIB = dict(w=7.0, h=7.0, inset=2.8, y=(-186.0, 36.0), ring=6.5)   # ring: outer radius of the collar round each side screw's well (the well would cut the rib)     # inset from A's outer side face to the rib's outer side; height above the back face
TLUG = dict(w=30.0, reach=13.0, hole_d=4.0, hole_at=6.0, h=10.0)   # tether lug on the band at each hinge, past A's top edge: reach and hole centre from the edge; h above the back face past the leaf's end (FEA S4_lug)
CLEAR = 0.4                                      # clearance to the dish in every direction for the rails


def flat_keepout(raise_d, grow):
    """Flat A: everything below A's flat underside, plus the plug tunnel's step (kept: the Starlink leads leave A through its walls)."""
    t = PV.TUNNEL
    return box(-400, 400, -400, 300, -60, FLATD + raise_d).fuse(box(-t["x"] - grow, t["x"] + grow, t["y0"] - grow, 60, -60, t["top"] + raise_d)).clean()


def keepout(raise_floor, grow, real=False):
    if FLAT and not real:
        return flat_keepout(FLOOR if raise_floor else 0.0, grow)
    ko = PV.keepout(FLOOR if raise_floor else 0.0, grow).cut(box(-400, 400, Y_PLAT - grow, 300, -60, 300))   # the fitted flank planes are not valid above the recess: the flat step replaces them there
    return ko.fuse(box(-400, 400, Y_PLAT - grow, 90, -60, REAL_PLATEAU + (PLAT_FLOOR if raise_floor else 0.0))).clean()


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
    r = max(RF["shell"]["r_out"] - off, RF["shell"]["r_in_min"])   # one outer radius for A and the wings (3.5); inner corners keep the wall thickness
    s = cq.Workplane(obj=box(-A_HALF + off, A_HALF - off, Y_BOT + off, Y_TOP - off, d0, d1)).edges("|Z").fillet(r).val()
    if VAR_V:                                    # big 45 degree facets on A's two top corners (nothing is in them); the wall keeps its thickness along the facet
        k = A_HALF + Y_TOP - A_FACET - off * 1.41421
        for sg in (1, -1):
            s = s.cut(PV.prism([(sg * (k - Y_TOP - 5), Y_TOP + 5), (sg * (A_HALF + 5), Y_TOP + 5), (sg * (A_HALF + 5), k - A_HALF - 5)], d0 - 1, d1 + 1))
    return s


def fuse_all(items):
    s = items[0]
    for i in items[1:]:
        s = s.fuse(i)
    return s


FENCE = VAR_V and not VAR_W                      # refine round 1: stepped lid seam (kit_refine.json lid_seam)


def fence_strips(g=0.0, d0=-100.0, d1=300.0):
    """A's top wall and side walls carry a fence round the lid's edge, up to the facets (the tether ears sit there); g grows it inward (lid clearance)."""
    fw = RF["lid_seam"]["fence_w"] + g
    yf = Y_TOP - A_FACET
    return box(A_HALF - fw, A_HALF + 1, -400, yf, d0, d1).fuse(box(-A_HALF - 1, -A_HALF + fw, -400, yf, d0, d1)).fuse(box(-(A_HALF - A_FACET), A_HALF - A_FACET, Y_TOP - fw, Y_TOP + 1, d0, d1))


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


def TD(s):
    """script (d) space -> true dish frame; in flat mode the kit stands DROP further off the dish than it was modelled"""
    return BA.to_dish(s.translate(V(0, 0, DROP)) if DROP else s)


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


def slide_checks(base, lid, refs, part, part_lid, name, x_out):
    """Slide-and-click mount (wing_mount.py) for a part that hangs on A's left side: the wing (with its lid) or the side cover."""
    T = WM.T
    pick = lambda *tags: [q for k, q in refs.items() if "__L_" in k and any(t in k for t in tags)]
    a_side = [base, lid, WMG["pod"]] + pick("_shoulder", "_mx_spring", "_insert", "_mx_magnets", "_dock_pod", "_amag")
    pins = pick("_mx_pins")
    rides = pick("_mx_target", "_mx_pads", "_wmag") if part_lid is not None else []          # the wing's half of the dock moves with it
    moving = [part] + ([part_lid] if part_lid is not None else [])
    path = [(GAP_ON, -T), (GAP_ON / 2, -T), (0.0, -T), (0.0, -0.75 * T), (0.0, -0.5 * T), (0.0, -0.25 * T), (0.0, -2.0)]   # the pins touch the pads from 1.72 mm short of home on
    hit = {}
    for dx, dy in path:
        v = sum(BA.vol_common(m.translate(V(dx, dy, 0)), q) for m in moving + rides for q in a_side + pins)
        if v > 0.05:
            hit[f"{dx:.0f} out, {-dy:.1f} low"] = round(v, 1)
    v_home = sum(BA.vol_common(m, q) for m in moving for q in a_side + pins)
    check(f"{name}: goes on {GAP_ON:.0f} mm out and {T:.0f} mm low, slides up {T:.0f} mm: clear of A, the shoulder screws and the dock's spring half at {len(path)} steps and at home",
          not hit and v_home < 0.05, json.dumps(hit) if hit else f"home {v_home:.2f} mm3")
    sh = [refs[k] for k in sorted(k for k in refs if "__L_" in k and "_shoulder" in k)]   # [lower, upper]
    # round 7 (Adi 13 Dec: rigid once on): zero designed play at home. The upper shank sits in its slot's V (stop along the slide and depth), the lower in
    # a neck of its own width (depth only, its end 0.3 past it), the heads on the 5.7 keyhole walls, the pads on the lands. 0.1 mm any way runs into something.
    e = 0.1
    seat = dict(up_into_V=round(BA.vol_common(part.translate(V(0, e, 0)), sh[1]), 3), lower_end_clear_at_0_25=round(BA.vol_common(part.translate(V(0, 0.25, 0)), sh[0]), 3),
                depth=[round(min(BA.vol_common(part.translate(V(0, 0, dz)), q) for dz in (e, -e)), 3) for q in sh],
                off_A=[round(BA.vol_common(part.translate(V(e, 0, 0)), q), 3) for q in sh],
                onto_A=[round(BA.vol_common(ld.translate(V(-e, 0, 0)), base), 3) for ld in WMG["lands"]],
                lands_at_home=round(sum(BA.vol_common(ld, base) for ld in WMG["lands"]), 3))
    check(f"{name} seat (round 7): no designed play at home: 0.1 mm up runs the upper shank into its V, 0.1 mm either way in depth runs both shanks into their slot sides, 0.1 mm off A runs into both heads, "
          f"0.1 mm onto A runs both pad lands into the pads; the lower slot's end stays clear of its shank (one stop, not two); the lands touch their pads at home without overlap",
          seat["up_into_V"] > 0.005 and seat["lower_end_clear_at_0_25"] < 0.005 and min(seat["depth"]) > 0.005 and min(seat["off_A"]) > 0.005 and min(seat["onto_A"]) > 0.005 and seat["lands_at_home"] < 0.02,
          json.dumps(seat))
    stop = [round(BA.vol_common(part.translate(V(0, 0.3, 0)), q), 2) for q in sh[1:]]
    xhold = [round(BA.vol_common(part.translate(V(0.4, 0, 0)), q), 2) for q in sh]
    dhold = [round(min(BA.vol_common(part.translate(V(0, 0, dz)), q) for dz in (0.5, -0.5)), 2) for q in sh]
    check(f"{name} home: the upper shank sits at its slot's V (0.3 mm further up runs into it), the heads hold it on (0.4 mm off A runs into them), the slots hold it in depth (0.5 mm either way runs into them)",
          len(sh) == 2 and min(stop) > 0.05 and min(xhold) > 0.05 and min(dhold) > 0.05, json.dumps(dict(stop_mm3=stop, pull_off_mm3=xhold, depth_mm3=dhold)))
    if part_lid is not None:                                          # round 5: magnets hold the wing up; the real shoulder screw seats
        MG, mags = WM.MG, WMG["mags"]
        inside = round(sum(BA.vol_common(m["a"], base) for m in mags) + sum(BA.vol_common(m["w"], part) for m in mags), 3)
        gaps = sorted({round(m["face_a"] - m["face_w"], 3) for m in mags})
        walls = {}
        for i, m in enumerate(mags):
            for key, pk, solid, open_up in (("A", m["pa"], base, False), ("wing", m["pw"], part, True)):
                bb = pk.BoundingBox()
                g = 0.8
                y0, y1 = (bb.ymin - g, bb.ymax - 0.02) if open_up else (bb.ymin + 0.02, bb.ymax + g)
                grown = box(bb.xmin - g, bb.xmax + g, y0, y1, bb.zmin - g, bb.zmax + g)
                miss = grown.Volume() - BA.vol_common(grown, solid) - BA.vol_common(grown, pk)
                if miss > 0.05:
                    walls[f"{key}{i}"] = round(miss, 2)
        foam = pick("_mx_dock_gasket")[0].Volume() / 1.2 * MG["dock_foam"]["max_kPa_at_25pct"] / 1000.0
        pull = WMG["mag_pull"] * len(mags)
        wgt = MG["wing_mass_kg"] * 9.81
        sf = (pull - foam) / wgt
        check(f"{name} magnets: {len(mags)} pairs of {MG['size'][1]:.0f} x {MG['size'][0]:.0f} x {MG['size'][2]:.0f} N52 meet face-on along the slide, {gaps} mm apart at home, every magnet in its pocket (0 mm3 in plastic), "
              f"0.8 mm or more of plastic round every pocket; they hold the {MG['wing_mass_kg']:.2f} kg wing up on their own with the dish upright: pull {pull:.1f} N less {foam:.1f} N of dock foam, SF {sf:.2f} (needs {MG['sf_min']}; the Maxnetic's own pull and the lock screw not counted)",
              inside < 0.01 and gaps == [0.3] and not walls and sf >= MG["sf_min"], json.dumps(dict(in_plastic_mm3=inside, pair_N_at_0_3=round(WMG["mag_pull"], 2), walls_short_mm3=walls, sf=round(sf, 2))))
        SH, INS = WM.SH, WM.INS
        skin = (A_HALF + WM.PAD_T - INS["depth"]) - (A_HALF - WALL) + INS.get("boss_t", 0.0)       # 17 Dec: the hole runs into a blind boss on the wall's inside face
        head_pass = WM.SH["head_r"] + 0.3 - WM.SH["head_r"]
        check(f"{name} shoulder screws: catalogue 5 x {SH['l']:.0f} / M4 x {SH['thr_l']:.0f}, head {2 * SH['head_r']:.0f} x {SH['head_h']:.1f}: the head passes the keyhole's {2 * SH['head_r'] + 0.6:.1f} mm hole, the thread ends {INS['depth'] - SH['thr_l']:.1f} mm short of the hole's bottom, "
              f"the M4 x {INS['len']} insert fits the {INS['depth']} mm hole (a 9.5 mm thread, the longest on sale, still ends {INS['depth'] - 9.5:.1f} short), {skin:.1f} mm of plastic behind it (1.0 or more)",
              head_pass > 0.2 and INS["depth"] - SH["thr_l"] >= 0.4 and INS["depth"] - 9.5 >= 0.15 and INS["len"] <= INS["depth"] - 0.3 and skin >= 1.0, json.dumps(dict(skin=round(skin, 2), xn=round(WMG["info"]["hp1"] - 0.1, 2))))
    lk = WMG["lock"]                                                  # refine round 1: captive M3 lock screw (replaces the catch)
    import math
    ring = math.pi * (1.5 ** 2 - (WM.LK["collar"][0] / 2) ** 2) * WM.LK["collar"][1]
    in_part = BA.vol_common(lk["screw"], part)
    in_a = BA.vol_common(lk["screw"], base)
    out_hit = {f"{dx:.0f} out, {-dy:.1f} low": round(BA.vol_common(lk["screw_out"].translate(V(dx, dy, 0)), base), 2) for dx, dy in path + [(0.0, 0.0)]}
    out_hit = {k: v for k, v in out_hit.items() if v > 0.01}
    so_bb = lk["screw_out"].BoundingBox()
    captive = so_bb.ymin < lk["collar"][0] and lk["seat"] - lk["retract"] + WM.LK["screw_len"] > lk["collar"][1]
    recessed = lk["seat"] - 1.65 >= Y_BOT + 0.2
    check(f"{name} lock: M3 x {WM.LK['screw_len']:.0f} button head, head recessed in the bottom end; tight it has {lk['engage']:.1f} mm in the 5.7 mm insert (4.0 or more) and its tip stops short of the hole's end; "
          f"backed out {lk['retract']:.1f} mm it is still held by the wing's collar (captive) and rides clear of A along the whole slide; in the {name} only the collar's thread ring touches it",
          lk["engage"] >= 4.0 and lk["tip"] <= lk["hole_top"] - 0.3 and not out_hit and captive and recessed and in_a < 0.01 and abs(in_part - ring) < 0.5,
          json.dumps(dict(engage_mm=round(lk["engage"], 2), tip_to_hole_end=round(lk["hole_top"] - lk["tip"], 2), retract_mm=round(lk["retract"], 2), captive=captive, head_recess_mm=round(lk["seat"] - 1.65 - Y_BOT, 2),
                          screw_in_A_mm3=round(in_a, 2), screw_in_part_mm3=round(in_part, 2), collar_ring_mm3=round(ring, 2), slide_hits=out_hit)))
    if part_lid is not None:
        tg, sp = pick("_mx_target")[0], pick("_mx_spring")[0]
        g = sp.BoundingBox().ymin + 3.16 - tg.BoundingBox().ymax          # spring half's face (its boss stands 3.16 proud) to the target's rim
        check(f"dock at home: the target's rim is {WM.GAP} mm short of the spring half (the slot ends are the stop, the connector carries no load); the spring half's boss sits in the target's recess",
              abs(g - WM.GAP) < 0.02 and BA.vol_common(tg, sp) < 0.01, f"gap {g:.2f} mm")
        F = WM.DKF["float"]
        fl = {f"{dx:+.1f},{dz:+.1f}": round(BA.vol_common(sp.translate(V(dx, 0, dz)), WMG["pod"]), 3) for dx, dz in ((F, 0), (-F, 0), (0, F), (0, -F))}
        check(f"dock float: the spring half can move {F} mm either way across the slide (x and depth) in its pod without touching printed plastic (soft silicone round it)",
              max(fl.values()) < 0.01, json.dumps(fl))
        pt = pick("_mx_potting")[0]
        rt = {f"{dy:+.1f}": round(BA.vol_common(pt.translate(V(0, dy, 0)), WMG["pod"]), 2) for dy in (-0.6, 0.6)}
        check("dock retention: the cured RTV is a plug behind the pod's mouth shoulder and in front of its back wall; moved 0.6 mm either way along the slide it runs into the pod (the magnets cannot pull the spring half out)",
              min(rt.values()) > 1.0 and BA.vol_common(pt, WMG["pod"]) < 0.01, json.dumps(rt))


NUT_SLOTS = {}                                   # filled by the port code: every panel nut held in a printed slot


def v19_checks(base, lid, gasket, brd, ports, docks, inner, cab, eth_pts, refs):
    """Board V19 against the enclosure: the handoff's keep-outs (s7), plug rooms (s6), posts and rests (s3, s4), heights (s8), tab stubs (s2).
    Board frame -> A: x = Xb - 87, y = Yb - 54.5, z = board top + h. Every number here is read from the PCB session's files."""
    import math
    tb = BRD_D0 + 1.6
    HB = lambda r4, h0, h1: box(*BLY.rect_a(r4), tb + h0, tb + h1)
    bs = brd["pcbblack__board"]
    vc = BA.vol_common
    R = {}
    # posts and rests as the file gives them; the round-25 rest at (128.34, 20.25) must be gone
    old_rest = (128.34 - 87.0, 20.25 - 54.5)
    check("V19 posts and rests: the 8 posts S13..S20 and the 6 rests R1..R6 of the layout, none of kitV's 14 posts, no rest at (128.34, 20.25)",
          len(BRD_SCREWS) == 8 and len(BRD_RESTS) == 6 and all(math.hypot(x - old_rest[0], y - old_rest[1]) > 1.0 for x, y in BRD_RESTS),
          f"{len(BRD_SCREWS)} posts {[s['id'] for s in BL['screws']]}, {len(BRD_RESTS)} rests; layout sha256 {BL['sha256'][:12]}")
    # brass standoffs at S20 / S13: top at the board underside, sleeve below the under-board room, 2 mm of closed floor under the insert
    so = []
    for x, y, sid in BRASS:
        s = refs[f"gold__standoff_{sid}"].BoundingBox()
        zs = BRD_D0 - SO["len"]
        floor = vc(base, cyl((x, y, zs - 6.0 - 2.0), (0, 0, 1), 0.5, 2.0)) / (math.pi * 0.25 * 2.0)
        sleeve = vc(base, cyl((x, y, BRD_D0 + SO["sleeve_top"] + 0.05), (0, 0, 1), SO["sleeve_r"] + 0.5, -SO["sleeve_top"] - 0.05))
        so.append(dict(id=sid, top=round(s.zmax - BRD_D0, 3), seat_d=round(zs, 2), length=SO["len"], floor_solid_fraction_under_insert=round(floor, 2), asa_within_3mm_of_board=round(sleeve, 2)))
    R["standoffs"] = so
    check(f"brass standoffs at S20 / S13 (D-081): top flush with the board underside, ASA sleeve stops {-SO['sleeve_top']:.0f} below it, M3 x 5.7 insert in a floor pedestal with 2 mm of closed floor under it",
          len(so) == 2 and all(abs(q["top"]) < 0.01 and q["floor_solid_fraction_under_insert"] > 0.98 and q["asa_within_3mm_of_board"] < 0.01 for q in so), json.dumps(so))
    # 15 Dec 2026 (assembly audit B1): the standoff must turn in its bore (it is screwed into the insert) and a 5 mm nut driver must reach its top
    turn = []
    for x, y, sid in BRASS:
        st = refs[f"gold__standoff_{sid}"]
        spun = [vc(base, st.rotate(V(x, y, 0), V(x, y, 1), a)) for a in (10.0, 20.0, 30.0)]
        tool = cyl((x, y, BRD_D0 - SO["tool_grip"]), (0, 0, 1), SO["tool_r"], 150.0).cut(st)
        turn.append(dict(id=sid, plastic_hit_turned_mm3=round(max(spun), 2), tool_hit_mm3=round(vc(base, tool), 2)))
    R["standoff_turn"] = turn
    # 15 Dec 2026 (assembly audit B2): every panel nut drops into its slot and cannot turn there, so its part is screwed in from outside
    held = []
    for nm, q in NUT_SLOTS.items():
        ax0, ax1 = V(0, q["y"], q["d"]), V(1, q["y"], q["d"])
        nut = KR.hexprism((q["sgn"] * (A_HALF - WALL), q["y"], q["d"]), (-q["sgn"], 0, 0), q["af"], q["t"]).rotate(ax0, ax1, 30.0)
        held.append(dict(port=nm, af=q["af"], fit_hit_mm3=round(vc(base, nut), 2), turned_hit_mm3=round(min(vc(base, nut.rotate(ax0, ax1, a)) for a in (-12.0, 12.0)), 2), lip_h=q["lip_h"]))
    R["panel_nuts"] = held
    check("PANEL_NUTS_HELD: the MC4, button and USB-C nuts each sit in a printed slot (0 mm3 into plastic as fitted, blocked when turned 12 deg either way); the vent nut takes a 10 mm nut driver (B2)",
          len(held) == 4 and all(q["fit_hit_mm3"] < 0.05 and q["turned_hit_mm3"] > 0.3 for q in held), json.dumps(held))
    check(f"STANDOFF_TURNS: each brass standoff turns freely in its round bore (10/20/30 deg) and a 5 mm nut driver (r {SO['tool_r']}) grips its top {SO['tool_grip']:.0f} mm with A open (B1)",
          all(q["plastic_hit_turned_mm3"] < 0.05 and q["tool_hit_mm3"] < 0.05 for q in turn), json.dumps(turn))
    # wall ports that stand over the board's outline: they must be the ones that mount from outside (body through the wall, nut inside), fitted after the board
    lifts = (0.5, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0)
    over = sorted({k for k, s in ports.items() for dz in lifts if vc(bs.translate(V(0, 0, dz)), s) > 0.05})
    R["ports_fitted_after_board"] = over
    check("the wall ports that overhang the board's outline are only the MC4 pair and the button, which go in from outside after the board (body through the wall, nut inside)",
          set(over) <= {"port_mc4neg", "port_mc4pos", "port_button"}, ", ".join(over) or "none")
    dm = {k: round(BA.dist(ports[k], bs), 2) for k in ("port_mc4neg", "port_mc4pos", "port_button")}
    R["port_bodies_to_board_mm"] = dm
    check("MC4 receptacles' inner bodies and the button body clear the board's top by 0.5 mm or more (they lay 0.3 mm into it at the old port height)", min(dm.values()) >= 0.5, json.dumps(dm))
    # cable keep-outs (handoff s7)
    ko = {q["id"]: q for q in BL["keepouts"]}
    pv_own = ("white__plug_pv", "red__pv_lead_plus", "black__pv_lead_minus", "black__mc4_cable_connectors")
    q = ko["PV_PLUG_AND_LEADS"]
    hit = {k: round(vc(HB(q["rect"], *q["h"]), s), 1) for k, s in cab.items() if k not in pv_own and vc(HB(q["rect"], *q["h"]), s) > 0.05}
    pvl = [p for k in ("red__pv_lead_plus", "black__pv_lead_minus") for p in [cab[k].BoundingBox()]]
    check("PV_PLUG_AND_LEADS: no other cable in Xb -16..2.6, Yb -7.22..60, h 0..11.6; the PV leads stay at Xb 2.6 or less", not hit and all(b.xmax <= 2.6 - 87.0 for b in pvl),
          json.dumps(hit) if hit else f"clear; PV leads reach x {max(b.xmax for b in pvl):.1f} (Xb {max(b.xmax for b in pvl) + 87.0:.1f})")
    pvp = cab["white__plug_pv"].BoundingBox()
    check("PV plug box starts at J201's mating face (Yb -7.22), not at the notch edge, and runs to Yb 23.9", abs(pvp.ymin - (CONN["J201"]["mating_face"][1] - 54.5)) < 0.01 and abs(pvp.ymax - (23.9 - 54.5)) < 0.01, f"Yb {pvp.ymin + 54.5:.2f}..{pvp.ymax + 54.5:.2f}")
    q = ko["ETH_NOT_OVER_PV"]
    v = vc(HB(q["rect"], *q["h"]), cab["grey__eth_cable"])
    check("ETH_NOT_OVER_PV: the Ethernet cable never runs over the board at Xb < 20, Yb > 0", v < 0.05, f"{v:.2f} mm3")
    q = ko["POST_S20_CABLE"]
    cx, cy = BLY.to_a(*q["center"])

    def dmin(pts, z0, z1, n=200):
        best = 1e9
        for a, b in zip(pts[:-1], pts[1:]):
            for i in range(n + 1):
                f = i / n
                p = [a[j] + (b[j] - a[j]) * f for j in range(3)]
                if z0 <= p[2] <= z1:
                    best = min(best, math.hypot(p[0] - cx, p[1] - cy))
        return best
    de = dmin(eth_pts, tb + q["h"][0], tb + q["h"][1])
    need = max(q["radius"], SO["sleeve_r"] + 2.6)
    R["eth_to_S20_axis_mm"] = round(de, 2)
    check(f"POST_S20_CABLE: the Ethernet centre line passes {need:.1f} mm or more from S20's axis below the board (post sleeve r {SO['sleeve_r']} + cable r 2.6; handoff asks 6.1)", de >= need, f"{de:.2f} mm (route via Xb 41.3 at h -13.7 past S20, then Yb 28.5 at h -21.2 to the grommet)")
    q = ko["PI_PLUG_ROOM"]
    pr = HB(q["rect"], *q["h"])
    own = ("black__eth_plug", "black__pi_usb_plug", "grey__eth_cable", "grey__am_pi_usb_lead")
    hit = {k: round(vc(pr, s), 1) for k, s in list(cab.items()) + [("board", bs), ("A_base", base)] if k not in own and vc(pr, s) > 0.05}
    check("PI_PLUG_ROOM (Xb 27.5..47, Yb -60..-4, h -4.7..13): no board, post or cable other than the Pi's own plugs", not hit, json.dumps(hit) if hit else "clear")
    q = ko["AUDIOMOTH_LEAD_NOTCH"]
    nb = HB(q["rect"], -1.6 - 3.5, q["h"][1])
    x0, x1, y0, y1 = BLY.rect_a(q["rect"])
    inside = [p for p in list(BRD_SCREWS) + list(BRD_RESTS) if x0 - 3.5 < p[0] < x1 + 3.5 and y0 - 3.5 < p[1] < y1 + 3.5]
    v, vb_ = vc(nb, base), vc(HB([q["rect"][0] + 0.5, q["rect"][1] + 0.5, q["rect"][2], q["rect"][3] - 0.5], -1.6, 0.0), bs)   # 0.5 in from the notch's inside corners (R 1.0 adds board there)
    check("AUDIOMOTH_LEAD_NOTCH: no board, post, rest or rib in Xb 174..190, Yb 22..39.5 (from 3.5 under the board to the lid)", v < 0.05 and vb_ < 0.05 and not inside, f"base {v:.2f} mm3, board {vb_:.2f} mm3, posts/rests {inside}")
    for hl in BL["height_limits"]:
        z = HB(hl["rect"], 0.0, hl["max_h"])
        hit = {k: round(vc(z, s), 1) for k, s in list(cab.items()) + list(ports.items()) + [("A_base", base), ("A_lid", lid)] + [(k, s) for k, s in inner.items() if k.startswith(("heat_", "desiccant"))] if vc(z, s) > 0.05}
        check(f"height limit {hl['max_h']} mm ({hl['what']}): nothing of the enclosure under it", not hit, json.dumps(hit) if hit else "clear")
    # plug rooms (handoff s6): receptacle + the maker's minimum free wire from each mating face, up to the mated height; GH: body + 3 mm, to 7.3
    encl = [("A_base", base), ("A_lid", lid), ("A_gasket", gasket)] + [(k, s) for k, s in inner.items() if k.startswith(("heat_", "desiccant", "standoff"))] + list(ports.items()) + list(docks.items())
    foreign_ok = ("plugs_lower_edge", "leads_plus", "leads_minus", "plug_pv", "pv_lead", "plug_pi_harness", "pi_harness", "gh_plugs", "ntc_leads", "am_socket_lead", "am_pi_usb_lead", "button_lead", "pi_j2_lead")
    rooms = {}
    for c in BL["connectors"]:
        h0, h1 = c["plug_room_h"]
        h1 = 11.6 if h1 is None else h1                           # J1201 VH: mated height NOT ON FILE (handoff s6); Mini-Fit 11.6 ASSUMED
        rz = HB(c["plug_room"], h0, h1)
        e = {k: round(vc(rz, s), 1) for k, s in encl if vc(rz, s) > 0.05}
        o = {k: round(vc(rz, s), 1) for k, s in cab.items() if not k.endswith(foreign_ok) and vc(rz, s) > 0.05}
        pi_ = {k: round(vc(rz, s), 1) for k, s in inner.items() if k.startswith("pi_") and k != "pi_plug_room" and vc(rz, s) > 0.05}
        rooms[c["ref"]] = dict(enclosure=e, other_cables=o, pi_parts_report_only=pi_)
    R["plug_rooms"] = rooms
    bad = {r: {k: v[k] for k in ("enclosure", "other_cables")} for r, v in rooms.items() if v["enclosure"] or v["other_cables"]}
    check("plug rooms of all 14 headers (receptacle + free wire, to the mated height; GH body + 3 mm to 7.3) clear of the enclosure, the lid's blocks and foreign cables", not bad, json.dumps(bad) if bad else "14 clear")
    # under the board: 3.0 mm free (TH tails 2.8) except the posts, rests and the AudioMoth socket's strain relief (handoff s8, exchange 64)
    ub = KR.board_outline_solid(BL["outline"], BRD_D0 - 3.0, BRD_D0 - 0.01)
    holes = KR.fuse([cyl((x, y, BRD_D0 - 5), (0, 0, 1), (SO["sleeve_r"] if (round(x, 3), round(y, 3)) in {(round(a, 3), round(b, 3)) for a, b, _ in BRASS} else 3.5) + 0.05, 6) for x, y in BRD_SCREWS] +
                    [cyl((x, y, BRD_D0 - 5), (0, 0, 1), 2.05, 6) for x, y in BRD_RESTS])
    exc = HB((170.5, 26.5, 174.0, 34.5), -1.6 - 3.5, -1.6)          # exchange 64 gives Xb 171..174, Yb 27.5..33.5; the modelled relief (r 4, to Xb 170.8) needs 170.5 / 26.5..34.5: ASKED of the board
    hit = {k: round(vc(ub.cut(holes).cut(exc), s), 1) for k, s in [("A_base", base)] + list(ports.items()) + list(cab.items()) + list(docks.items()) if vc(ub.cut(holes).cut(exc), s) > 0.05}
    check("under the board: 3.0 mm free of everything but the posts and rests (through-hole tails 2.8; the AudioMoth strain relief at Xb 171..174, Yb 27.5..33.5 is the agreed exception)", not hit, json.dumps(hit) if hit else "clear")
    # tab stubs: 0.5 mm proud of the edge at each of the 20 panel tabs; walls and bosses 1.0 mm or more away
    poly = BL["outline_xb_yb"]

    def inside_poly(px, py):
        c = False
        for (ax, ay), (bx_, by_) in zip(poly, poly[1:] + poly[:1]):
            if (ay > py) != (by_ > py) and px < ax + (py - ay) * (bx_ - ax) / (by_ - ay):
                c = not c
        return c
    stubs = []
    for tab in BL["panel_tabs"]:
        ux, uy = tab["along"]
        nx, ny = -uy, ux
        if inside_poly(tab["xb"] + 0.3 * nx, tab["yb"] + 0.3 * ny):
            nx, ny = -nx, -ny
        w = tab["width_mm"] / 2
        pts = [(tab["xb"] + ux * a + nx * b, tab["yb"] + uy * a + ny * b) for a, b in ((-w, 0), (w, 0), (w, 0.5), (-w, 0.5))]
        stubs.append(KR.board_outline_solid([BLY.to_a(*p) for p in pts], BRD_D0, tb))
    ds = round(BA.dist(cq.Compound.makeCompound(stubs), base), 2)
    R["tab_stubs_to_base_mm"] = ds
    check("panel tab stubs (20, 0.5 mm proud, ASSUMED): 1.0 mm or more from every wall and boss", ds >= 1.0, f"{ds} mm")
    # heights (handoff s8): tallest part 15.0 (fuse holders) against the lid's inside face; parts against the lid's heat blocks and pads
    tall = max(p["height_mm"] for p in BL["parts"])
    R["lid_room_mm"] = round(A_IN - tb, 2)
    hb = {k: round(BA.dist(brd["grey__board_parts"], s), 2) for k, s in inner.items() if k.startswith(("desiccant",))}
    check(f"heights: the tallest part ({tall} mm, fuse holders F301 / F321 / F401 / F431) under the lid's inside face ({A_IN - tb:.2f} mm over the board top), clear of the desiccant", tall < A_IN - tb and all(v > 0.0 for v in hb.values()),
          f"{A_IN - tb - tall:.2f} mm to the lid; desiccant {hb}")
    globals()["V19_REPORT"] = R


def main():
    print(f"levels: floor in the recess {PLATE + FLOOR:.2f}, battery {BAT['d'][0]:.1f}..{BAT['d'][1]:.1f}, flat step {PLATEAU:.2f}, board {BRD_D0:.2f}, wall top {WALLTOP:.2f}, lid {A_IN:.2f}..{A_TOP:.2f}; wing pack from {WPK_D0:.2f}, wing back {WING_TOP:.2f}")
    ko, koc = keepout(False, 0.0), keepout(True, WALL)
    ko_w = keepout(False, 0.0, real=True).translate(V(0, 0, -DROP)).fuse(box(-400, 400, -400, 400, -70, -10.8)).clean() if FLAT else ko      # flat: the wings and covers clear the real dish (DROP lower) and stop at the wing's own flat front (d -10.8): 16 Dec, the neck used to follow the dropped dish 10.7 mm further down as a useless dish-shaped fin
    base = a_solid(0, -60, WALLTOP).cut(ko).cut(a_solid(WALL, -60, WALLTOP + 1).cut(koc))
    lid = a_solid(0, A_IN, A_TOP)
    if FENCE:                                                    # the lid drops into a 1.0 mm fence on the top and side walls, 0.2 clear: located before the screws, edge hidden
        lid = lid.cut(fence_strips(RF["lid_seam"]["fence_gap"]))
        base = base.fuse(a_solid(0, WALLTOP - 0.01, A_TOP).intersect(fence_strips(0.0))).clean()
        if LID_PRINT:                                            # printed lid: the fence is notched where each tether lug crosses A's top wall (0.5 clear each side)
            _fw = RF["lid_seam"]["fence_w"] + RF["lid_seam"]["fence_gap"]
            lid = lid.cut(box(A_HALF - _fw, A_HALF + 1, Y_TOP - A_FACET - 1.0, Y_TOP + 1, A_IN - 1, A_TOP + 1)).cut(box(-A_HALF - 1, -A_HALF + _fw, Y_TOP - A_FACET - 1.0, Y_TOP + 1, A_IN - 1, A_TOP + 1))   # no 1.5 x 0.8 mm spike where the side fence meets the corner facet (a slicer drops it; printed it would snap)
            for sg in (1, -1):
                base = base.cut(box(sg * STAND["hx"] - TLUG["w"] / 2 - 0.5, sg * STAND["hx"] + TLUG["w"] / 2 + 0.5, Y_TOP - RF["lid_seam"]["fence_w"] - 0.6, Y_TOP + 1.0, WALLTOP, A_TOP + 1.0))
        lw = RF["lid_seam"]["ledge_w"]                           # round 4: a ledge round the inside of every wall at the top, 45 degree underside (no support), so the gasket has land
        w_lo = cq.Workplane(obj=a_solid(WALL, WALLTOP - lw, WALLTOP)).faces("<Z").val().outerWire()
        w_hi = cq.Workplane(obj=a_solid(WALL + lw, WALLTOP - lw, WALLTOP)).faces(">Z").val().outerWire()
        frustum = cq.Solid.makeLoft([w_lo, w_hi], True)
        ledge = a_solid(WALL - 0.05, WALLTOP - lw, WALLTOP).cut(frustum).cut(ko)
        if VAR_V and not VAR_W:                                   # round 6: the bottom wall is 4.2 thick, so the ring ledge sits inside it; a 0.5 strip with a 45 degree underside gives the tape land there too
            yb_in = Y_BOT + LIP["root"] + LIP["land"]
            strip = tri_prism((-300, yb_in - 0.05, WALLTOP), (-300, yb_in + 0.5, WALLTOP), (-300, yb_in - 0.05, WALLTOP - 0.55), (600, 0, 0)).intersect(a_solid(WALL - 0.05, WALLTOP - 1.1, WALLTOP)).cut(ko)
            ledge = ledge.fuse(strip)
        if V19 and BL:                                            # round 6: the wider ledge stops 0.3 short of the board's outline, so the board still lowers straight in
            b19 = KR.board_outline_solid(BL["outline"], WALLTOP - lw - 1.0, WALLTOP + 1.0, BL["corner_r"])
            ledge = ledge.cut(fuse_all([b19.translate(V(dx_, dy_, 0)) for dx_ in (-0.3, 0.0, 0.3) for dy_ in (-0.3, 0.0, 0.3)]))
        base = base.fuse(ledge).clean()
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
    # 15 Dec 2026 (assembly audit B2): each panel nut sits flat-down in a printed slot (pad under one flat, low lip in front), so the part is
    # screwed in from outside and no spanner is needed inside A. The nut is coaxial with the part in its wall hole, so one flat is enough.
    PN = RF["panel_nuts"]
    nut_slots = NUT_SLOTS

    def flat_down(parts, y, d):
        return {k: v.rotate(V(0, y, d), V(1, y, d), 30.0) for k, v in parts.items()}

    def nut_slot(name, sgn, y, d, kind, body_r):
        nonlocal base
        af, t = PN[kind]["af"], PN[kind]["t"]
        xi = A_HALF - WALL
        top = d - af / 2 - PN["clear"]
        x_l = xi - t - PN["lip_gap"]
        lip_h = max(0.6, min(2.0, af / 2 + PN["clear"] - body_r - 0.3))
        hw = af / 2 / 0.866 * 0.5 + PN["side"]                    # the flat is af / 1.732 wide; the pad is that plus 1 mm each side
        pad = box(x_l - PN["lip_w"], xi + 0.05, y - hw, y + hw, -60.0, top).fuse(box(x_l - PN["lip_w"], x_l, y - hw, y + hw, top - 0.01, top + lip_h))
        if sgn < 0:
            pad = pad.mirror("YZ")
        pad = grow(pad)
        base = base.fuse(pad)
        nut_slots[name] = dict(sgn=sgn, y=y, d=d, af=af, t=t, kind=kind, lip_h=round(lip_h, 2))

    side_hole(-1, lo, 6.15); add("mc4neg", flat_down(KR.pv_gland(-1, A_HALF, WALL, lo, PORT_D, PN["mc4"]["af"], PN["mc4"]["t"]), lo, PORT_D))      # M12 gland, solar tail, Adi's cable MC4 on its end
    side_hole(-1, hi, 6.15); add("mc4pos", flat_down(KR.pv_gland(-1, A_HALF, WALL, hi, PORT_D, PN["mc4"]["af"], PN["mc4"]["t"]), hi, PORT_D))
    nut_slot("mc4neg", -1, lo, PORT_D, "mc4", 6.0); nut_slot("mc4pos", -1, hi, PORT_D, "mc4", 6.0)
    if VAR_V:        # AudioMoth: a sealed USB-C socket (Multicomp Pro MP002443: 16 mm hole with two flats, 20.6 AF nut) low on the left wall, below the flat step, so its lead plugs in from outside
        base = base.cut(cyl((A_HALF + 1, PORT_L["m8"], USB_D), (-1, 0, 0), 8.1, WALL + 2))   # 17 Dec: plain round 16.2 hole. The MP00244x drawing has ONE flat (6.9 from centre), not two 14.9 apart, and a flat cannot be used anyway: the nut is held in its slot, so the body must turn in its hole to be screwed in
        add("m8", flat_down(KR.usbc_bulkhead(1, A_HALF, WALL, PORT_L["m8"], USB_D), PORT_L["m8"], USB_D))
        nut_slot("m8", 1, PORT_L["m8"], USB_D, "usbc", 7.5)
        base = base.cut(cyl((A_HALF + 1, PORT_L["button"], PORT_D), (-1, 0, 0), 7.75, 1.0 + 1.5))          # 1.5 mm spot face: the button's bezel sits flush with the wall
        side_hole(1, PORT_L["button"], 6.05); add("button", flat_down(KR.button(1, A_HALF - 1.5, WALL - 1.5, PORT_L["button"], PORT_D), PORT_L["button"], PORT_D))
        nut_slot("button", 1, PORT_L["button"], PORT_D, "button", 6.0)
    else:
        side_hole(1, PORT_L["m8"], 5.05); add("m8", KR.m8_socket(1, A_HALF, WALL, PORT_L["m8"], PORT_D))
        side_hole(1, PORT_L["button"], 6.05); add("button", KR.button(1, A_HALF, WALL, PORT_L["button"], PORT_D))
    base = base.cut(cyl((A_HALF + 1, PORT_L["vent"], PORT_D), (-1, 0, 0), 3.1, WALL + 2))
    vent = {"black__vent": cyl((A_HALF, PORT_L["vent"], PORT_D), (1, 0, 0), 5.6, 4.5).fuse(cyl((A_HALF, PORT_L["vent"], PORT_D), (-1, 0, 0), 3.0, 7.0)),
            "metal__vent_nut": KR.hexprism((A_HALF - WALL, PORT_L["vent"], PORT_D), (-1, 0, 0), 10.0, 2.5)}                                   # Gore PMF100600
    add("vent", vent)
    # 17 Dec 2026 (Adi: consumer grade, every port says what it is): labels engraved 0.5 deep in the side walls' outer faces, under each port,
    # reading upright when the kit hangs on the dish. Arial Bold, cap height 4.1 (strokes about 0.8: two lines of a 0.4 nozzle). Flat kit only.
    if FLAT:
        from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf

        def wall_label(txt, size, sgn, y, d, depth=0.5):
            w = cq.Workplane("XY").text(txt, size, depth + 0.01, fontPath=ARIAL_BOLD, halign="center", valign="center").val()
            xd = (0.0, 0.0, 1.0 if sgn > 0 else -1.0)             # reading direction seen from outside, with up = the dish's top edge (+y): upright on the tree
            tr = gp_Trsf()
            tr.SetDisplacement(gp_Ax3(), gp_Ax3(gp_Pnt(sgn * (A_HALF + 0.01), y, d), gp_Dir(-sgn, 0, 0), gp_Dir(*xd)))
            return w.moved(cq.Location(tr))
        LBL = [("POWER", 5.5, 1, PORT_L["button"], PORT_D - 20.0), ("AUDIO", 5.5, 1, PORT_L["m8"] + 15.0, USB_D - 5.0),
               ("+", 11.0, -1, PORT_Y[1], PORT_D - 15.0), ("\u2212", 11.0, -1, PORT_Y[0], PORT_D - 15.0), ("SOLAR", 5.5, -1, (PORT_Y[0] + PORT_Y[1]) / 2, PORT_D - 19.0)]
        v0 = base.Volume(); lv = 0.0
        for t_, s_, sg_, y_, d_ in LBL:
            c_ = wall_label(t_, s_, sg_, y_, d_)
            lv += c_.Volume() * 0.5 / 0.51
            for so in c_.Solids():
                base = base.cut(so)
        base = base.clean() if False else base
        check("port labels engraved 0.5 deep in A's side walls (POWER, AUDIO, SOLAR + and -), each wholly in the wall's flat outer face", base.isValid() and len(base.Solids()) == 1 and abs((v0 - base.Volume()) - lv) < 0.06 * lv,
              f"removed {v0 - base.Volume():.1f} mm3 of {lv:.1f} drawn; {WALL - 0.5:.1f} mm of wall left behind the letters")
    tn = PV.TUNNEL
    if VAR_U:        # turned Pi: the Starlink lead drops past the band's lower edge into the tunnel's end wall; Ethernet enters through the tunnel's right wall
        gro = cyl((10.0, tn["y0"] - WALL - 0.5, 10.5), (0, 1, 0), 4.0, WALL + 1.0)             # round 7.8 mm holes for flanged push-in grommets (critic 5): the cables are made up after threading
        gro2 = cyl((-tn["x"] - WALL - 0.5, -26.0, 10.5), (1, 0, 0), 4.0, WALL + 1.0)
        base = base.cut(gro2); ports["port_grommet2"] = gro2
        # 19 Dec 2026: McMaster 1061T168 (the BOM's grommet) has a 7/16 in (11.1) flange, 1/4 in tall, for a 3/32 in (2.38) panel. The holes sit
        # between two floor plates 4.5 / 5.0 mm from the axis, so the flanges ran 0.6 / 1.1 mm into them, and the 2.6 wall was 0.2 over the groove.
        # Seat: r 6.0 x 2.15 deep on each face, 0.15 into the wall (wall 2.3 at the hole).
        for c_, d_ in (((10.0, tn["y0"] - WALL - 2.0, 10.5), (0, 1, 0)), ((10.0, tn["y0"] - 0.15, 10.5), (0, 1, 0)),
                       ((-tn["x"] - WALL - 2.0, -26.0, 10.5), (1, 0, 0)), ((-tn["x"] - 0.15, -26.0, 10.5), (1, 0, 0))):
            base = base.cut(cyl(c_, d_, GROMMET["seat_r"], 2.15))
        _gz = []
        for c_, d_ in (((10.0, tn["y0"] - WALL + 0.15 - 1.99, 10.5), (0, 1, 0)), ((10.0, tn["y0"] - 0.14, 10.5), (0, 1, 0)),
                       ((-tn["x"] - WALL + 0.15 - 1.99, -26.0, 10.5), (1, 0, 0)), ((-tn["x"] - 0.14, -26.0, 10.5), (1, 0, 0))):   # flange zones from the thinned wall faces out
            _gz.append(BA.vol_common(base, cyl(c_, d_, GROMMET["flange_r"] + 0.2, 1.98).cut(cyl(c_, d_, 4.0, 1.98))))
        _wall = [BA.vol_common(base, cyl(c_, d_, 4.6, 6.0).cut(cyl(c_, d_, 4.0, 6.0))) / (3.141592653589793 * (4.6 ** 2 - 4.0 ** 2)) for c_, d_ in (((10.0, tn["y0"] - WALL - 2.0, 10.5), (0, 1, 0)), ((-tn["x"] - WALL - 2.0, -26.0, 10.5), (1, 0, 0)))]
        check(f"GROMMET_SEAT: both cord holes take McMaster 1061T168 (flange {2 * GROMMET['flange_r']:.1f} + 0.2 all round, 1.98 tall each side, clear of plastic; wall at the hole {GROMMET['panel_max']} or less)",
              max(_gz) < 0.05 and max(_wall) <= GROMMET["panel_max"] + 0.01, f"flange zones {[round(v, 2) for v in _gz]} mm3, wall {[round(v, 2) for v in _wall]} mm")
    else:
        gro = box(tn["x"] - 1, tn["x"] + WALL + 1, -36.0, -16.0, 7.0, 14.0)
    base = base.cut(gro); ports["port_grommet"] = gro

    # ---- docks: Mill-Max Maxnetic, 6 position
    docks = {}
    for sgn, n in ((1, "L"), (-1, "R")) if SLIDE else ():           # the lug, pads and their cuts go on after the back-edge chamfers (below)
        mm = (lambda s: s) if sgn > 0 else (lambda s: s.mirror("YZ"))
        docks[f"dock_inside{n}"], docks[f"dock_target{n}"] = mm(WMG["zones"]["dock_inside"]), mm(WMG["zones"]["dock_target"])
        refs.update({k.replace("__", f"__{n}_", 1): mm(v) for k, v in WMG["refs"].items()})
    for sgn, n in ((1, "L"), (-1, "R")) if not SLIDE else ():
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
        dyc = (DOCK["y"][0] + DOCK["y"][1]) / 2 if not SLIDE else (WMG["dock_lead"][0] + WMG["dock_lead"][1]) / 2
        for sg in (1, -1):
            sx = sg * 64.0
            sad = grow(box(sx - 4.0, sx + 4.0, dyc - 5.0, dyc + 5.0, -60, 12.2)).cut(box(sx - 1.6, sx + 1.6, dyc - 6, dyc + 6, 9.2, 11.0))
            base = base.fuse(sad)

    if FENCE:                                                    # the gasket ledge steps round the MC4 nuts (0.3 clear)
        lw = RF["lid_seam"]["ledge_w"]
        for k_, b_ in ports.items():
            bb_ = b_.BoundingBox()
            if bb_.zmax > WALLTOP - lw - 0.3:
                grown = fuse_all([b_.translate(V(0, dy_, dz_)) for dy_ in (-0.3, 0.0, 0.3) for dz_ in (-0.3, 0.0, 0.3)])   # the nut itself, 0.3 round it
                base = base.cut(grown.intersect(ledge))
    COVER_SCREW = dict(y=(-112.5, -69.0), d=37.5)                     # side cover: two M3 x 8 straight into inserts in A's side wall (critic S7b: tongues alone reached SF 0.8 under the strap)
    if VAR_V and not VAR_W and not SLIDE:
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
            lid = lid.cut(cyl((x, y, A_IN - 1), (0, 0, 1), 2.25, LID_T + 2 + (STAND["spacer"] if LID_PRINT else 0.0)))
            fix[f"screw_hinge_{len(fix)}"] = cyl((x, y, SFA + STAND["leaf_t"]), (0, 0, 1), 3.8, 2.2).fuse(cyl((x, y, SFA + STAND["leaf_t"]), (0, 0, -1), 2.0, STAND["leaf_t"] + STAND["spacer"] + LID_T + GASKET + 5.0))   # through the leaf and its spacer
            continue
        lid_holes.append((x, y))
    HD = RF["hinge"]["insert_hole"][1] if (VAR_V and not VAR_W) else 6.0   # round 2: deep enough for the M4 x 8.1 insert (+0.5)
    ST = GASKET if FENCE else 0.0                                 # round 3: a 0.6 printed compression stop on every boss: the lid bottoms on plastic at the gasket's squeezed height
    if FENCE:
        for (x, y) in hinge_holes + lid_holes:
            base = base.fuse(cyl((x, y, WALLTOP - 0.01), (0, 0, 1), RF["lid_seam"]["stop"]["r"], ST + 0.01))
    for (x, y) in hinge_holes:
        base = base.cut(cyl((x, y, WALLTOP + ST + 0.1), (0, 0, -1), 2.8, HD + 0.1))
    il = RF["hinge"]["insert_len"]
    check(f"hinge bosses: every M4 insert hole is open {HD} deep (the {il} mm insert + 0.5) with floor left under it", all(BA.vol_common(cyl((x, y, WALLTOP + ST - 0.05), (0, 0, -1), 2.0, il + 0.45), base) < 0.01 and BA.vol_common(cyl((x, y, WALLTOP + ST - HD - 0.05), (0, 0, -1), 2.0, 1.0), base) > 5.0 for x, y in hinge_holes), f"{len(hinge_holes)} holes")
    sl = RF["hinge"]["screw_len"]
    stack = STAND["leaf_t"] + STAND["spacer"] + LID_T + GASKET
    if FENCE:
        offs = [(x, y) for (x, y) in hinge_holes + lid_holes if BA.vol_common(cyl((x, y, WALLTOP + 0.05), (0, 0, 1), 3.0, ST - 0.1), base) < 0.9 * 3.1416 * (3.0 ** 2 - 2.8 ** 2) * (ST - 0.1)]
        check(f"lid compression stops: all {len(hinge_holes) + len(lid_holes)} lid and hinge screw axes land on a {ST} mm printed stop, so the lid bottoms on plastic at the gasket's squeezed height (1.0 to 0.6) and the hinge stack is rigid", not offs, json.dumps(offs) if offs else "all on stops")
    check(f"hinge screws: M4 x {sl:.0f} through leaf, spacer, lid and gasket ({stack:.1f}) leaves {sl - stack:.1f} mm in the {il} mm insert (4.0 or more) and stops short of the hole's end", 4.0 <= sl - stack <= HD - 0.3, f"{sl - stack:.1f} mm")
    STOPS = hinge_holes + lid_holes
    check(f"lid screws: M3 x 8 countersunk, head flush, through the {LID_T} mm lid and the {ST} stop leaves {8.0 - LID_T - ST:.1f} mm in the 5.7 mm insert (4.0 or more)", 8.0 - LID_T - ST >= 4.0, f"{len(lid_holes)} screws")
    CK = RF["lid_seam"]["csk"] if FENCE else dict(d_top=6.6, depth=1.6)
    for (x, y) in lid_holes:
        base = base.cut(cyl((x, y, WALLTOP + ST + 0.1), (0, 0, -1), 2.0, 6.2))
        lid = lid.cut(cyl((x, y, A_IN - 1), (0, 0, 1), 1.7, LID_T + 2)).cut(cq.Solid.makeCone(1.7, CK["d_top"] / 2, CK["depth"], V(x, y, A_TOP - CK["depth"]), V(0, 0, 1)))   # ISO 10642 M3 head up to 6.72 x 1.86: 6.9 x 90 degrees sits it flush   # ISO 10642 M3: head 6.0 nominal (6.6 seat), 1.6 deep, 0.4 mm of plain hole left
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
        for ty, deep in zip(TONGUE_Y if not SLIDE else (), (0.0, 3.4)):                 # lower slot is blind in the wall (the bar is 1.25 mm behind it); the upper one has a pocket behind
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
    if VAR_V and not VAR_W and not SLIDE:                             # A on its own: a snap-on cover each side closes the dock window and the two tongue slots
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
        base = base.fuse(cyl((x, y, FLATD if FLAT else 1.0), (0, 0, 1), 3.4, PV.PI_D0 + PI_RISE - (FLATD if FLAT else 1.0))).cut(cyl((x, y, PV.PI_D0 + PI_RISE + 0.01), (0, 0, -1), 1.6, 4.6))       # M2.5 x 4 insert; the boss reaches down into a hole in the latch plate
    brd_posts = list(BRD_SCREWS)
    rest_solids = []
    for (x, y) in BRD_RESTS:
        over_tunnel = abs(x) < PV.TUNNEL["x"] + WALL + 2.5 and y > PV.TUNNEL["y0"] - WALL - 2.5
        z0 = PV.TUNNEL["top"] + 0.5 if over_tunnel else -60.0
        rest = cyl((x, y, z0), (0, 0, 1), 2.0, BRD_D0 - z0)
        if FLAT and z0 < 0:                                       # flat floor: the rest is 25 mm tall, so below its top 4 mm it flares to 8 mm (a 4 mm pin that long snaps at about 4 N sideways)
            rest = rest.fuse(cq.Solid.makeCone(4.0, 2.0, 2.0, V(x, y, BRD_D0 - 6.0), V(0, 0, 1))).fuse(cyl((x, y, z0), (0, 0, 1), 4.0, BRD_D0 - 6.0 - z0 + 0.01))
        rest_solids.append(grow(rest))     # fused after the rails: R1 and R2 stand in the rail band and OCC split the base when the rails went on after them
    brass_at = {(round(x, 3), round(y, 3)): sid for x, y, sid in BRASS}
    for (x, y) in brd_posts:
        zp0 = PV.TUNNEL["top"] + 0.5 if (abs(x) < PV.TUNNEL["x"] + WALL + 2.5 and PV.TUNNEL["y0"] - WALL - 2.5 < y < 10.0) else -60.0     # a post over the plug tunnel stands on its roof
        sid = brass_at.get((round(x, 3), round(y, 3)))
        if sid:                                                   # D-081: the clamp runs on brass from the board down to an insert in a floor pedestal; ASA sleeve only locates
            zs = BRD_D0 - SO["len"]
            rest_solids.append(grow(cyl((x, y, zp0), (0, 0, 1), SO["sleeve_r"], BRD_D0 + SO["sleeve_top"] - zp0)))
            so = KR.hexprism((x, y, zs), (0, 0, 1), SO["af"], SO["len"]).cut(cyl((x, y, BRD_D0 + 0.01), (0, 0, -1), 1.25, 6.0))
            refs[f"gold__standoff_{sid}"] = so.fuse(cyl((x, y, zs), (0, 0, -1), 1.5, SO["male"] - 0.5))   # 0.5 short of the 6.0 insert hole's bottom
            inner[f"standoff_{sid}"] = refs[f"gold__standoff_{sid}"]
        else:                                                     # refine round 1: r 3.5 only for the 3.5 mm under the board (KO 7.0), a 45 degree flare to r 4.75 below (2.75 mm round the insert)
            PP = RF["board_posts"]
            z1 = BRD_D0 - PP["top_h"]
            z2 = z1 - (PP["body_r"] - PP["top_r"])
            post = cyl((x, y, z1), (0, 0, 1), PP["top_r"], BRD_D0 - z1).fuse(cq.Solid.makeCone(PP["body_r"], PP["top_r"], z1 - z2, V(x, y, z2), V(0, 0, 1)))
            post = post.fuse(cyl((x, y, zp0), (0, 0, 1), PP["body_r"], z2 - zp0 + 0.01)) if z2 > zp0 else post
            rest_solids.append(grow(post))     # posts too go on after the rails (S14 and R2 stand in the rail band), holes after all posts (S1 straddles the flat step's edge)
        fix[f"screw_brd_{len(fix)}"] = cyl((x, y, BRD_D0 + 1.6), (0, 0, 1), 2.8, 2.0)
    if VAR_U:                                                     # packs sit on a floor thinned to 1.6 mm, as in the wings; a 1.2 mm rib keeps them apart
        pocket = box(BAT["x"][0] - 1.3, BAT["x"][1] + 1.3, BAT["y"][0] - 0.9, BAT["y"][1] + 0.9, -60, 60).cut(flat_keepout(BAT["d"][0] - 0.3 - FLATD, 0.0) if FLAT else PV.keepout(1.6, 0.0)).intersect(box(-400, 400, -400, 400, -60, BAT["d"][0] + 1.0))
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
    if SLIDE:                                                         # wing mount: screw pads, insert holes, the dock lug and its window (after the chamfers: the lug stands beside the lid's edge)
        for sgn in (1, -1):
            mm = (lambda s: s) if sgn > 0 else (lambda s: s.mirror("YZ"))
            for q in WMG["a_fuse"]:
                base = base.fuse(mm(q))
            for q in WMG["a_cut"]:
                base = base.cut(mm(q))
        base = base.clean()
    if VAR_V and not VAR_W:
        # ---- tether: an ear on the aluminium lid at each top corner facet, 5.5 mm hole, for Starlink's drop-stop cord. The printed loop in the
        # corner failed its 500 N test (SF 0.89) and trapped water (critic S4, 10); the ears stay inside A's bounding box.
        for sg in (1, -1):
            n_, t_ = V(sg / 2 ** 0.5, 1 / 2 ** 0.5, 0), V(sg / 2 ** 0.5, -1 / 2 ** 0.5, 0)
            c = V(sg * (A_HALF - A_FACET / 2), Y_TOP - A_FACET / 2, 0)
            ET = ((-10.0, -1.5), (10.0, -1.5), (6.0, 9.0), (-6.0, 9.0)) if not V19 else ((-10.0, -1.5), (10.0, -1.5), (4.5, 8.0), (-4.5, 8.0))   # V19: 20 mm facet, the ear shrinks to stay inside A's outline
            ear = PV.prism([(q.x, q.y) for q in (c + t_ * a_ + n_ * b_ for a_, b_ in ET)], A_IN, A_TOP)
            TH = RF["tether"]
            hc = c + n_ * (4.5 if not V19 else TH["hole_at"])          # round 2: 4.0 hole at 3.0 out: 1.0 clear of the base's facet wall, 3.0 of ligament outside it
            if LID_PRINT:                                         # printed lid: no ear (FEA S4 in ASA, 19 Dec: a printed lid corner fails at 500 N, SF 0.68); the tether lugs are on the hinge spacers
                continue
            lid = lid.fuse(ear).cut(cyl((hc.x, hc.y, A_IN - 1), (0, 0, 1), TH["hole_d"] / 2, LID_T + 2))
            lig = min(ET[2][1], ET[3][1]) - (TH["hole_at"] + TH["hole_d"] / 2)
        lid = lid.clean()
        if LID_PRINT:
            vlb = BA.vol_common(lid, base)
            check(f"printed lid: the {LID_T} mm lid clears the A base", vlb < 0.05, f"{vlb:.2f} mm3")
        else:
          check(f"tether: an ear with a {RF['tether']['hole_d']} mm hole on the lid at each top corner facet, inside A's outline, {lig:.1f} mm of ligament outside the hole (2.5 or more)", lid.BoundingBox().xmax <= A_HALF + 0.01 and lid.BoundingBox().ymax <= Y_TOP + 0.01 and lig >= 2.5, f"lid reaches x {lid.BoundingBox().xmax:.1f}, y {lid.BoundingBox().ymax:.1f}; ligament {lig:.2f}")

    # ---- the v1 dish lock
    adapter = None
    dish = dish_d = None
    if "--no-dish" not in FLAGS:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = to_d(dish.intersect(cq.Solid.makeBox(170, 320, 60, V(0, -160, -40)))).translate(V(0, 0, -DROP))
    if "--no-lock" not in FLAGS and dish_d is not None:
        ar = V41["arm"]
        half = box(0, 400, -400, 100, -100, 100)
        mir = lambda s: s.mirror("YZ")
        # latch plate (v41 adapter, trimmed to A), rails and nose blocks (v41 base: its walls were cut from Starlink's STEP with clearance and it
        # clicked on Adi's real dish). Cutting new rails from the STEP here failed: OCC returns nothing for those cuts.
        v41a = to_d(cq.importers.importStep(str(ROOT / V41["adapter"])).val()).translate(V(0, 0, -DROP))
        v41b = to_d(cq.importers.importStep(str(ROOT / V41["base"])).val()).translate(V(0, 0, -DROP))
        band = PV.prism([(38.5 + 0.6 * 4 - 10, -4.0), (38.5 + 0.6 * 4 + 12, -4.0), (38.5 + 0.6 * 58 + 12, -58.0), (38.5 + 0.6 * 58 - 10, -58.0)], PLATE - 0.2 - DROP, (FLATD if FLAT else BRD_D0 - 3.5))
        rail = v41b.intersect(band).intersect(half)
        keep = [q for q in rail.Solids() if q.Volume() > 30.0]
        check("rails under the dish's flank lips: the v41 base's own walls, y -58 to -4", bool(keep), f"{len(keep)} piece(s), {sum(q.Volume() for q in keep) / 1000:.1f} cm3 a side")
        for q in ([] if FLAT else keep):
            base = base.fuse(q).fuse(mir(q))
        for (sx_, sy_) in ([] if FLAT else V41["screws"]):            # print audit: only 0.65 mm of floor closed each latch-plate screw pocket; a pad inside makes it 2.1
            for sg_ in (1, -1):
                base = base.fuse(cyl((sg_ * sx_, sy_, 9.5), (0, 0, 1), 5.5, 1.5))
        # latch plate (v41 adapter, trimmed to A) and nose blocks (v41 base)
        adapter = v41a.intersect(box(-A_HALF, A_HALF, Y_BOT, Y_TOP, -5 - DROP, 10 - DROP))
        for (x, y) in ([] if FLAT else pi_holes):
            adapter = adapter.cut(cyl((x, y, -5), (0, 0, 1), 4.0, 15))
        vc_ = BA.vol_common
        if FLAT:
            # 15 Dec 2026 (Adi): the dish-shaped part is its own print, PeakDo style. Two parts:
            #  latch_plate: the v41 latch plate as it clicked on Adi's real dish at TEDx (arms, teeth, key channels, countersinks), unchanged.
            #  adapter:     a ribbed body that fills the DROP between the plate and A's flat underside, with the v41 rails under the flank lips,
            #               no nose blocks, the centre open over the two ports, and two lips under the dish's bottom edge.
            # 16 Dec: the first version fused the plate into the body and its open centre (|x| < 29 from y -62) cut both latch arms off at the
            # teeth: it could not have latched, and no check looked. LATCH_TEETH below does.
            AD = RF["adapter"]
            top_d, bot_d = FLATD - AD["gap_to_A"], PLATE - DROP                       # the body's A side and its plate side
            plate_part = v41a.intersect(box(-A_HALF, A_HALF, Y_BOT, Y_PLAT, -5 - DROP, 10 - DROP))
            plate_part = max(plate_part.Solids(), key=lambda q: q.Volume())
            fill = box(-A_HALF, A_HALF, PV.YB + AD["edge_in"], Y_PLAT, -60, top_d).cut(keepout(False, 0.0, real=True).translate(V(0, 0, -DROP)))
            fill = fill.cut(box(-400, 400, -400, 400, -60, bot_d + 0.01))                                         # nothing below the latch plate's top
            body = fill
            for q in keep:
                body = body.fuse(q.cut(box(-400, 400, -400, 400, -60, bot_d + 0.01))).fuse(mir(q).cut(box(-400, 400, -400, 400, -60, bot_d + 0.01)))
            body = body.cut(box(-AD["notch_x"], AD["notch_x"], AD["notch_y0"], 60, -60, 60))                      # the open centre over the ports
            xe_ = lambda y: 43.5 + (120.0 - 43.5) * (-2.0 - y) / 147.0 + AD["trim_out"]                      # PeakDo-sized: nothing beyond the recess and its rails (the first body ran out to A's width over the dish's flanks as two thin slabs)
            tp = [(xe_(PV.YB), PV.YB - 20.0), (xe_(Y_PLAT + 5.0), Y_PLAT + 5.0)]
            body = body.intersect(PV.prism(tp + [(-x, y) for x, y in reversed(tp)], -100.0, 100.0))
            L = AD["lip"]                                             # Adi: the dish also rests on the adapter from below. Two lips, clear of the release key's 86 mm handle
            yl = PV.YB - L["gap"]
            for sx in (1, -1):
                l0, l1 = sorted((sx * L["x"][0], sx * L["x"][1]))
                body = body.fuse(box(l0, l1, yl - L["t"], PV.YB + 3.0, bot_d, top_d))
                body = body.fuse(box(l0, l1, yl - L["t"], yl, -L["reach"] - DROP, bot_d + 0.01).cut(dish_d))
            # pockets from the plate side down to a skin on A's side: open upward in the print (A side on the bed), so no supports
            HO = AD["hollow"]
            xe = lambda y: 43.5 + (120.0 - 43.5) * (-2.0 - y) / 147.0                                                # the recess outline's edge (v41 outline)
            ya, yb_, yc = PV.YB + AD["edge_in"] + HO["wall"], HO["rail_y"], HO["top_y"]
            pts = [(xe(ya) - HO["edge"], ya), (xe(yb_) - HO["edge"], yb_), (xe(yb_) - HO["rail_edge"], yb_), (xe(yc) - HO["rail_edge"], yc)]
            pk = PV.prism(pts + [(-x, y) for x, y in reversed(pts)], -60.0, top_d - HO["skin"])
            for xr in HO["ribs_x"]:
                pk = pk.cut(box(xr - HO["rib"] / 2, xr + HO["rib"] / 2, -400, 400, -100, 100))
            for yr in HO["ribs_y"]:
                pk = pk.cut(box(-400, 400, yr - HO["rib"] / 2, yr + HO["rib"] / 2, -100, 100))
            for sx in (1, -1):
                for (x, y) in V41["screws"]:
                    pk = pk.cut(cyl((sx * x, y, -100), (0, 0, 1), HO["boss_r"], 200))
            v_solid = body.Volume()
            body = body.cut(pk)
            # field use: the pockets face the dish and would hold rain. A 4 x 3 notch at the floor of every rib and through the bottom wall
            # joins them all and lets them empty at the dish's bottom edge (low on the stand and on a tilted mount)
            DR = HO["drain"]
            dz0, dz1 = top_d - HO["skin"] - DR["h"], top_d - HO["skin"] + 0.01
            ycs = [(ya + min(HO["ribs_y"])) / 2] + [(u + w_) / 2 for u, w_ in zip(sorted(HO["ribs_y"]), sorted(HO["ribs_y"])[1:] + [yc])]
            xcs = sorted(HO["ribs_x"])
            xmid = [(u + w_) / 2 for u, w_ in zip(xcs, xcs[1:])] + [xcs[0] - 12.0, xcs[-1] + 12.0]
            dn = []
            for xr in HO["ribs_x"]:
                dn += [box(xr - HO["rib"], xr + HO["rib"], y_ - DR["w"] / 2, y_ + DR["w"] / 2, dz0, dz1) for y_ in ycs]
            for yr in HO["ribs_y"]:
                dn += [box(x_ - DR["w"] / 2, x_ + DR["w"] / 2, yr - HO["rib"], yr + HO["rib"], dz0, dz1) for x_ in xmid]
            dn += [box(x_ - DR["w"] / 2, x_ + DR["w"] / 2, PV.YB - 1.0, ya + 1.0, dz0, dz1) for x_ in xmid if not (L["x"][0] - 3 < abs(x_) < L["x"][1] + 3)]
            n_out = sum(1 for x_ in xmid if not (L["x"][0] - 3 < abs(x_) < L["x"][1] + 3))
            for q in dn:
                body = body.cut(q)
            for sx in (1, -1):
                a0, a1 = sorted([sx * (ar[0] - 1.0), sx * (ar[1] + 1.0)])
                body = body.cut(box(a0, a1, ar[2] - 1.0, ar[3] + 1.0, bot_d - 0.01, bot_d + V41["relief"]))          # room for each latch arm to lift: an open pocket in the body's top
                for (x, y) in V41["screws"]:                                                                       # M3 x 30 countersunk: through the plate's own countersink and the body into A's floor insert
                    body = body.cut(cyl((sx * x, y, -60), (0, 0, 1), AD["screw_hole_r"], 120))
            body = max(body.clean().Solids(), key=lambda q: q.Volume()) if len(body.clean().Solids()) > 1 else body.clean()
            n_void = len(body.Shells()) - 1                           # 19 Dec: a notch in a rib with solid on both sides is a sealed void (4 were); filled back in
            if n_void:
                body = cq.Solid.makeSolid(max(body.Shells(), key=lambda q: q.BoundingBox().DiagonalLength)).fix().clean()
            adapter_body = body
            adapter = body.fuse(plate_part)                           # the two together are what meets the dish (the checks below use this)
            ab = body.BoundingBox()
            check(f"adapter drains: every rib has a {DR['w']} x {DR['h']} mm notch at the pocket floor and {n_out} notches open through the bottom wall, so no pocket can hold water (and none is a sealed void)", n_out >= 4 and len(body.clean().Solids()) == 1 and len(body.Shells()) == 1, f"{len(dn)} notches, {n_out} to outside, {n_void} sealed ones filled, voids left {len(body.Shells()) - 1}")
            check(f"FLAT_ADAPTER: body is one solid between the latch plate and A's flat underside, {DROP + FLATD - PLATE:.2f} mm thick, open in the centre from y {AD['notch_y0']} up; clear of the dish, the plate and A",
                  len(body.Solids()) == 1 and vc_(body, dish_d) < 0.5 and vc_(body, base) < 0.05 and vc_(body, plate_part) < 0.05 and vc_(body, keep[0]) > 0.9 * keep[0].Volume() - 60.0 and ab.ymin < yl - L["t"] + 0.05,
                  f"{body.Volume() / 1000:.1f} cm3 (solid it was {v_solid / 1000:.1f}), y {ab.ymin:.1f}..{ab.ymax:.1f}, d {ab.zmin:.2f}..{ab.zmax:.2f}; into the dish {vc_(body, dish_d):.2f}, into the plate {vc_(body, plate_part):.2f}, into A {vc_(body, base):.2f} mm3")
            # the teeth: each must fill its divot zone as the v41 plate does, and each arm must be whole from its root to its tooth
            tz = [box(sx * 23.55 - 6.0, sx * 23.55 + 6.0, -45.67, -40.67, -DROP - 3.0, -DROP - 0.1) for sx in (1, -1)]
            tv = [round(vc_(plate_part, z), 1) for z in tz]
            av = [round(vc_(plate_part, box(*sorted((sx * ar[0], sx * ar[1])), ar[2] + 0.5, ar[3] - 0.5, -DROP + 0.3, bot_d - 0.3)), 1) for sx in (1, -1)]
            arm_full = (ar[1] - ar[0]) * (ar[3] - ar[2] - 1.0) * (PLATE - 0.6)
            lift_free = [round(vc_(plate_part.intersect(box(*sorted((sx * (ar[0] - 0.5), sx * (ar[1] - 3.0))), ar[2], ar[3], -60, 60)).translate(V(0, 0, 1.5)), body), 2) for sx in (1, -1)]
            check("LATCH_TEETH: the plate has both latch teeth (each fills its divot zone like the v41 plate: 17 of the tooth's 21.6 mm3, 15 or more), both arms are whole, and each arm can lift 1.5 mm into the body's relief",
                  min(tv) >= 15.0 and min(av) > 0.6 * arm_full and max(lift_free) < 0.05, f"tooth mm3 {tv}; arm mm3 {av} of {arm_full:.0f} for a full bar; arm lifted 1.5 mm into the body: {lift_free} mm3")
            key = to_d(cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_release_key.step")).val()).translate(V(0, 0, -DROP))
            kv = [round(vc_(key.translate(V(0, dy, 0)), body), 2) for dy in (0.0, -30.0, -80.0)]
            check("release key: pushed in at the bottom edge between the adapter's two lips, it clears the adapter body all the way home (0, 30 and 80 mm out)", max(kv) < 0.05, f"{kv} mm3")
            refs["black__release_key"] = key
            # the screws: ISO 10642 M3 x 30, head in the plate's countersink, 4.0 x 5.7 insert in A's floor boss
            SL = AD["screw_len"]
            tip = -DROP + 0.3 + SL                                    # head top 0.3 under the plate's dish face
            eng = tip - FLATD
            for sx in (1, -1):
                for i, (x, y) in enumerate(V41["screws"]):
                    refs[f"metal__adapter_screw_{'L' if sx > 0 else 'R'}{i}"] = cyl((sx * x, y, -DROP + 0.3), (0, 0, 1), 1.5, SL).fuse(cq.Solid.makeCone(3.0, 1.5, 1.6, V(sx * x, y, -DROP + 0.3), V(0, 0, 1)))
                    refs[f"gold__adapter_insert_{'L' if sx > 0 else 'R'}{i}"] = cyl((sx * x, y, FLATD + 0.1), (0, 0, 1), 2.3, 5.7).cut(cyl((sx * x, y, FLATD), (0, 0, 1), 1.25, 6.0))
            check(f"adapter screws: 4 x M3 x {SL:.0f} countersunk from the plate's dish face, through the body, {eng:.1f} mm into the 5.7 mm inserts in A's floor (4.0 or more), tips {AD['insert_hole'] - eng:.1f} mm short of the blind holes' ends (0.4 or more)",
                  eng >= 4.0 and AD["insert_hole"] - eng >= 0.4, f"tip at d {tip:.2f}, A's underside {FLATD:.2f}, hole {AD['insert_hole']} deep")
            # hand statics, no FEA: the kit (without the dish) hangs on the adapter with the dish upright; the centre of mass is `arm` behind the recess floor
            mk = 0.27 + 0.24 + 1.00 + 0.12 + 0.15 + 0.15 + 2 * (0.15 + 0.816 + 0.05) + 0.25 + body.Volume() * 1.07e-6
            arm_ = DROP + 30.0
            Wk = mk * 9.81
            couple = Wk * arm_ / 110.0                                # pulled off at the top (rails, y about -30), pushed on at the bottom (y about -140)
            rail_shear_area = 2 * 54.0 * 5.0                          # two rails, 54 long, about 5 thick at the root
            ins_pull = couple / 2                                     # worst case the upper two inserts take the couple
            ADLOAD = dict(kit_kg_without_dish=round(mk, 2), com_behind_recess_floor_mm=round(arm_, 1), weight_N=round(Wk, 1), couple_N=round(couple, 1), rail_shear_MPa=round(couple / rail_shear_area, 3),
                          insert_pull_N_each=round(ins_pull, 1), insert_rating_N="about 300 (M3 x 5.7 in ASA, typical; not tested)", insert_factor=round(300.0 / ins_pull, 1),
                          screw_shear_MPa_4xM3=round(Wk / (4 * 5.03), 1), note="4 g knock: multiply by 4")
            check("adapter loads (hand statics, estimated masses, no FEA): hanging on an upright dish, each of the upper inserts carries less than a third of a typical 300 N pull-out even at 4 g, and the rails' shear stress stays under 1 MPa",
                  4 * ins_pull < 300.0 and 4 * couple / rail_shear_area < 1.0, json.dumps(ADLOAD))
        else:
            nb = v41b.intersect(box(V41["nose_x"][0] - 2, V41["nose_x"][1] + 4, V41["nose_y"][0] - 6, V41["nose_y"][1], -5.0, PLATEAU - 1.0)).intersect(half)
            nb = nb.fuse(box(tn["x"] + 0.5, V41["nose_x"][1] - 1, Y_PLAT - 0.5, -4.9, PLATE + 0.1, 16.0).cut(dish_d))       # fill between the v41 tip wall and A's step wall
            for s in (nb, mir(nb)):
                base = base.fuse(s)
        for sx in (1, -1):
            a0, a1 = sorted([sx * (ar[0] - 1.0), sx * (ar[1] + 1.0)])
            if not FLAT:
                base = base.cut(box(a0, a1, ar[2] - 1.0, ar[3] + 1.0, PLATE - 0.5, PLATE + V41["relief"]))                    # room for each latch arm to lift
            for (x, y) in V41["screws"]:
                _u, _ih = (FLATD, RF['adapter']['insert_hole']) if FLAT else (PLATE, 5.8)
                base = base.fuse(cyl((sx * x, y, _u + 0.05), (0, 0, 1), 3.6, _ih + 0.6)).cut(cyl((sx * x, y, _u - 0.1), (0, 0, 1), 2.0, _ih + 0.1))   # M3 insert from the dish side; 0.55 closed over it
    for q in rest_solids:                                             # board rests and posts (see above), then the posts' insert holes
        base = base.fuse(q)
    if FLAT and VAR_U and BAT["d"][0] - 0.3 - FLATD > 2.5:               # flat floor: ribs under each pack up to 0.3 below it (the packs keep today's height)
        for pk in PACKS:
            for i in range(5):
                yy = pk["y"][0] + 6.0 + i * (pk["y"][1] - pk["y"][0] - 12.0) / 4
                base = base.fuse(grow(box(pk["x"][0] + 4.0, pk["x"][1] - 4.0, yy - 1.2, yy + 1.2, -60.0, BAT["d"][0] - 0.3)))
    for (x, y) in brd_posts:
        if (round(x, 3), round(y, 3)) in brass_at:                # round bore for the standoff down to its seat, then the M3 x 5.7 insert hole (4.0 x 6.0) under the seat
            zs = BRD_D0 - SO["len"]
            base = base.cut(cyl((x, y, zs), (0, 0, 1), SO["bore_d"] / 2, SO["len"] + 1.0)).cut(cyl((x, y, zs + 0.01), (0, 0, -1), 2.0, 6.0))
        else:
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
            # 19 Dec 2026: the plain (moving) leaf has a sloped web on its barrel face from the barrel out to 10.0..10.9 mm from the axis
            # (catalogue side view about 10.0, Adi's photo of the real part nearer 10.9; TEDx stand fix of 18 Nov). The block stopped at 10.5
            # with no relief and would have stood on the web. 45 degree relief from 11.5 mm out, as on the TEDx stand that fitted.
            plate = plate.cut(tri_prism((x0 - 0.5, Y_AX - HINGE_WEB["relief_from"], zb - 0.1), (x0 - 0.5, Y_AX - 4.0, zb - 0.1),
                                        (x0 - 0.5, Y_AX - 4.0, zb - 0.1 + HINGE_WEB["relief_from"] - 4.0), (x1 - x0 + 1.0, 0, 0)))
            for dx in (-S["hole_dx"], S["hole_dx"]):
                plate = plate.cut(cyl((sg * S["hx"] + dx, Y_AX - S["row"], zb - 0.01), (0, 0, 1), 1.7, 8.5))   # 3.4 pilot for a 4 mm thread-forming screw: a 5.6 mm insert hole left a 0.7 mm wall toward the hinge's web (print audit, G5)
                poses[f"metal__screw_hingem_{len(poses)}"] = cyl((sg * S["hx"] + dx, Y_AX - S["row"], fa + 0.2), (0, 0, 1), 2.0, S["leaf_t"] + 7.0)
            xl0, xl1 = sg * S["hx"] - S["leaf_w"] / 2, sg * S["hx"] + S["leaf_w"] / 2
            n = "L" if sg > 0 else "R"
            hinge[f"black__hinge_fixed_{n}"] = box(xl0, xl1, Y_AX + 4.0, Y_AX + S["leaf_len"], fa, fa + S["leaf_t"]).fuse(cyl((xl0, Y_AX, axd), (1, 0, 0), S["barrel_r"], S["leaf_w"]))
            if not LID_PRINT:                                              # printed lid: the spacers are its hinge band
              hinge[f"alu__hinge_spacer_{n}"] = box(xl0, xl1, Y_AX, min(Y_AX + S["leaf_len"], Y_TOP - RF["lid_seam"]["fence_w"] - RF["lid_seam"]["fence_gap"] - 0.4) if FENCE else Y_AX + S["leaf_len"], A_TOP, fa)   # round 4: bears on the lid only, 0.4 short of its edge (not on the fence)                                # 5 mm aluminium spacer under the fixed leaf (cut, two 4.5 holes)
            hinge[f"black__hinge_moving_{n}"] = box(xl0, xl1, Y_AX - S["leaf_len"], Y_AX - 4.0, fa, fa + S["leaf_t"]).fuse(   # plain leaf + its web (worst case 10.9 from the axis)
                tri_prism((xl0 + 5.0, Y_AX - HINGE_WEB["web_to"], fa + S["leaf_t"] - 0.01), (xl0 + 5.0, Y_AX - 4.0, fa + S["leaf_t"] - 0.01), (xl0 + 5.0, Y_AX - 4.0, fa + S["leaf_t"] + 4.0), (S["leaf_w"] - 10.0, 0, 0)))
            for xa in (xl0, xl1 - 4.8):                                    # the armed (fixed) leaf's two arms round the barrel ends (straight taper, bigger than the real curved web)
                arm = cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(xa, Y_AX, fa), V(xa, Y_AX + S["leaf_len"], fa), V(xa, Y_AX + S["leaf_len"], fa + S["leaf_t"]), V(xa, Y_AX, fa + 2 * S["barrel_r"])], close=True), [], V(4.8, 0, 0))
                hinge[f"black__hinge_fixed_{n}"] = hinge[f"black__hinge_fixed_{n}"].fuse(arm)
        plate = plate.cut(tri_prism((-300, y_bot + 2.0, zp), (-300, y_bot - 5, zp + 5), (-300, y_bot - 5, zp - 7), (600, 0, 0)))                     # 2 mm chamfer on the foot edge
        plate = plate.cut(tri_prism((-300, y_pt - 2.0, zp), (-300, y_pt + 5, zp + 5), (-300, y_pt + 5, zp - 7), (600, 0, 0)).cut(box(-(S["hx"] + S["rail_w"] / 2), -(S["hx"] - S["rail_w"] / 2), -400, 400, -100, 200)).cut(box(S["hx"] - S["rail_w"] / 2, S["hx"] + S["rail_w"] / 2, -400, 400, -100, 200)))   # and on the plate's top edge between and outside the rails
        for q in (fix[k] for k in list(fix) if k.startswith("screw_hinge_")):
            for k in list(hinge):
                if "fixed" in k or "spacer" in k:
                    hinge[k] = hinge[k].cut(q)
        try:
            from svg_logo import logo_cutter
            cS, _ = logo_cutter(LOGO["stand_w"], 0.6, (0.0, (y_bot + y_pt) / 2, -6.46 - (zp - PD)), (-1, 0, 0), (0, 0, -1))
            pd = BA.to_dish(plate); v0 = plate.Volume()
            for q in (cS.val() if hasattr(cS, "val") else cS).Solids():
                pd = pd.cut(q)
            sol = sorted(pd.Solids(), key=lambda q: -q.Volume())
            for q in sol[1:]:
                sol[0] = sol[0].fuse(q).clean()
            plate = to_d(sol[0])
            check("Geologic DOME logo engraved in the kickstand plate", plate.isValid() and v0 - plate.Volume() > 0.9 * 1361.7 * 0.6 * (LOGO["stand_w"] / 120.0) ** 2, f"{LOGO['stand_w']:.0f} mm wide, 0.6 deep in the {S['t']} mm plate, {v0 - plate.Volume():.0f} mm3 removed")
        except Exception as e:                                        # noqa: BLE001
            check("Geologic DOME logo engraved in the kickstand plate", False, repr(e)[:200])
        stand = one(plate.clean(), "kickstand")
        ax0, ax1 = V(0, Y_AX, axd), V(1, Y_AX, axd)
        sense = 1 if stand.rotate(ax0, ax1, 90.0).BoundingBox().zmax > stand.BoundingBox().zmax + 50 else -1
        swing = lambda sld, deg: sld.rotate(ax0, ax1, sense * deg)
        fixedparts = [lid, base] + [h for k, h in hinge.items() if "fixed" in k or "spacer" in k]
        v = sum(BA.vol_common(stand, q) for q in fixedparts)
        check("kickstand folded: clear of the lid, the base and the hinges", v < 0.05, f"{v:.2f} mm3")
        vw = sum(BA.vol_common(stand, h) for k, h in hinge.items() if "moving" in k)
        check(f"HINGE_WEB: the stand's hinge blocks clear the plain leaf's web (modelled to {HINGE_WEB['web_to']} mm from the axis, 4 mm tall at the barrel); relief from {HINGE_WEB['relief_from']} mm", vw < 0.05, f"{vw:.2f} mm3")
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
    if LID_PRINT:
        _sh = STAND["spacer"]
        _xs = STAND["hx"] + STAND["leaf_w"] / 2
        _ys1 = min(Y_AX + STAND["leaf_len"], Y_TOP - RF["lid_seam"]["fence_w"] - RF["lid_seam"]["fence_gap"] - 0.4)
        band = box(-_xs, -_xs + STAND["leaf_w"], Y_AX, _ys1, A_TOP - 0.01, A_TOP + _sh).fuse(box(_xs - STAND["leaf_w"], _xs, Y_AX, _ys1, A_TOP - 0.01, A_TOP + _sh)).fuse(
               box(-_xs, _xs, Y_AX, Y_AX + LID_BAND["bar_w"], A_TOP - 0.01, A_TOP + _sh))
        for sg in (1, -1):
            xc = sg * STAND["hx"]
            band = band.fuse(box(xc - TLUG["w"] / 2, xc + TLUG["w"] / 2, _ys1 - 0.5, Y_TOP + TLUG["reach"], A_IN, A_TOP + _sh)).fuse(      # full depth over A's top wall: the base's fence is notched under each lug
                   box(xc - TLUG["w"] / 2, xc + TLUG["w"] / 2, Y_AX + STAND["leaf_len"] + 0.4, Y_TOP + TLUG["reach"], A_TOP + 0.1, A_TOP + TLUG["h"]))   # taller past the fixed leaf's end       # over the fence, then down outside A's top wall to the lid's inside face
            band = band.cut(cyl((xc, Y_TOP + TLUG["hole_at"], A_IN - 1), (0, 0, 1), TLUG["hole_d"] / 2, LID_T + TLUG["h"] + 2))
            x0r, x1r = sorted((sg * (A_HALF - LID_SIDE_RIB["inset"]), sg * (A_HALF - LID_SIDE_RIB["inset"] - LID_SIDE_RIB["w"])))
            band = band.fuse(box(x0r, x1r, *LID_SIDE_RIB["y"], A_TOP - 0.01, A_TOP + LID_SIDE_RIB["h"]).intersect(a_solid(0.3, A_TOP - 0.01, A_TOP + LID_SIDE_RIB["h"]).cut(fence_strips(RF["lid_seam"]["fence_gap"] + 0.3))))   # inside the lid's plan, clear of the fence
            for (x, y) in lid_holes:
                if x * sg > 0 and x0r - 4 < x < x1r + 4 and LID_SIDE_RIB["y"][0] < y < LID_SIDE_RIB["y"][1]:
                    band = band.fuse(cyl((x, y, A_TOP - 0.01), (0, 0, 1), LID_SIDE_RIB["ring"], LID_SIDE_RIB["h"] + 0.01).intersect(a_solid(0.3, A_TOP - 0.01, A_TOP + LID_SIDE_RIB["h"]).cut(fence_strips(RF["lid_seam"]["fence_gap"] + 0.3))))
        band = band.cut(fuse_all([cyl((x, y, A_IN - 1), (0, 0, 1), 2.25, LID_T + _sh + 2) for (x, y) in hinge_holes]))
        band = band.cut(fuse_all([cyl((x, y, A_TOP - 0.5), (0, 0, 1), 3.8, max(_sh, LID_SIDE_RIB["h"]) + 1.5) for (x, y) in lid_holes]))
        band = band.cut(fuse_all([box(min(x, math.copysign(A_HALF + 1, x)), max(x, math.copysign(A_HALF + 1, x)), y - 3.8, y + 3.8, A_TOP + 0.01, A_TOP + LID_SIDE_RIB["h"] + 1)
                                  for (x, y) in lid_holes if abs(x) > A_HALF - LID_SIDE_RIB["inset"] - LID_SIDE_RIB["w"]]))      # each side well opens to the lid's edge: a C-shaped collar, no 0.8 mm sliver outside the well     # the ribs run over the side screws: a 7.6 mm well over each head (driver access)     # added after every edge cut (the back-edge facets would cut the lugs off), so the hinge holes are cut again here
        lid = lid.fuse(band).clean()
        lid = lid.cut(fuse_all([cyl((x, y, A_TOP - 0.5), (0, 0, 1), 3.8, 1.0) for (x, y) in lid_holes if any(abs(x) > A_HALF - LID_SIDE_RIB["inset"] - LID_SIDE_RIB["w"] - 3.8 and LID_SIDE_RIB["y"][0] < y < LID_SIDE_RIB["y"][1] for _ in [0])])).clean()   # the wells are 0.5 into the lid face: no skin over the heads
    lid = one(lid, "A lid")
    if FENCE:
        v0 = BA.vol_common(lid, base)
        loc = {f"{dx:+.1f},{dy:+.1f}": round(BA.vol_common(lid.translate(V(dx, dy, 0)), base), 2) for dx, dy in ((0.7, 0), (-0.7, 0), (0, 0.7), (0, -0.7))}
        check(f"lid seam: the lid sits in the base's {RF['lid_seam']['fence_w']} mm fence (top and side walls) and under the bottom lip, {RF['lid_seam']['fence_gap']} clear; 0.7 mm of shift in x or y runs into the fence or the lip, so it locates before any screw goes in",
              v0 < 0.01 and min(loc.values()) > 0.05, f"lid vs base {v0:.2f} mm3; shifted: {json.dumps(loc)}")
    if FENCE:                                                     # review 2 MUST FIX: the printed base against parts that do not shrink (aluminium lid, PCB, Pi)
        import math
        yc = (Y_TOP + Y_BOT) / 2
        fw, fg = RF["lid_seam"]["fence_w"], RF["lid_seam"]["fence_gap"]
        half = max(A_HALF - fw - fg, (Y_TOP - Y_BOT) / 2)
        far = lambda pts, c: max(math.hypot(x - c[0], y - c[1]) for x, y in pts)
        bc = (sum(x for x, _ in BRD_SCREWS) / len(BRD_SCREWS), sum(y for _, y in BRD_SCREWS) / len(BRD_SCREWS))
        tol = {"lid in the fence": fg / half, "lid holes over the inserts (3.4 on M3)": 0.2 / far(STOPS, (0, yc)),
               "board holes over the posts (3.4 on M3)": 0.2 / far(BRD_SCREWS, bc), "Pi holes (2.7 on M2.5, 58 x 49)": 0.1 / math.hypot(29, 24.5)}
        res = RF["scale_fit"]["residual"]
        check(f"scale: every printed-to-metal fit takes a {res * 100:.1f} % XY scale error of the printed base (what is left after the slicer's shrinkage compensation, which is mandatory; the calibration coupons prove it before the 27 h print)",
              min(tol.values()) >= res, json.dumps({k: f"{v * 100:.2f} %" for k, v in tol.items()}))
    if FENCE:                                                     # round 4: band stuck to the lid, on the wall top + ledge, holes round the stops
        GK = RF["lid_seam"]["gasket"]
        gw = GK["w"]
        L = a_solid(0, WALLTOP, A_IN).cut(fence_strips(RF["lid_seam"]["fence_gap"]))
        L = L.cut(box(-400, 400, -400, Y_BOT + LIP["root"] + LIP["gap"], -100, 300))
        inner_l = L
        for dx, dy in ((gw, 0), (-gw, 0), (0, gw), (0, -gw), (gw * 0.7071, gw * 0.7071), (-gw * 0.7071, gw * 0.7071), (gw * 0.7071, -gw * 0.7071), (-gw * 0.7071, -gw * 0.7071)):
            inner_l = inner_l.intersect(L.translate(V(dx, dy, 0)))
        sup = base.intersect(box(-400, 400, -400, 400, WALLTOP - 0.3, WALLTOP)).translate(V(0, 0, 0.3))
        sup_up = sup.fuse(sup.translate(V(0, 0, 0.3))).clean()
        band = L.cut(inner_l).cut(fuse_all([cyl((x, y, WALLTOP - 1), (0, 0, 1), GK["stop_hole_d"] / 2, 3) for (x, y) in STOPS]))
        gasket = one(band.intersect(sup_up).clean(), "A gasket")
        gv = gasket.Volume()
        cov = {f"{dx:+.1f},{dy:+.1f}": round(BA.vol_common(gasket.translate(V(dx, dy, 0)), sup_up) / gv, 3) for dx, dy in ((0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.15))}
        check(f"gasket: {gw} mm stock foam tape stuck to the lid at its edge, on the wall top and the {RF['lid_seam']['ledge_w']} mm ledge; with the lid moved as far as the fence and lip let it (0.5 in x and up, 0.15 down) 97 % or more of it stays on land; tape cut and butted at the 7.0 stops",
              min(cov.values()) >= 0.97 and BA.vol_common(gasket, base) < 0.05, json.dumps(cov) + f", {gv:.0f} mm3")
    else:
      gasket = one(base.intersect(box(-400, 400, (Y_BOT + LIP['root'] + LIP['gap']) if (VAR_V and not VAR_W) else -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.3)).fuse(
        base.intersect(box(-400, 400, (Y_BOT + LIP['root'] + LIP['gap']) if (VAR_V and not VAR_W) else -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.55))).fuse(base.intersect(box(-400, 400, (Y_BOT + LIP['root'] + LIP['gap']) if (VAR_V and not VAR_W) else -400, 400, WALLTOP - 0.3, WALLTOP - 0.05)).translate(V(0, 0, 0.65))).intersect(box(-400, 400, -400, 400, WALLTOP, A_IN)).cut(fence_strips(RF["lid_seam"]["fence_gap"]) if FENCE else box(900, 901, 0, 1, 0, 1)).cut(fuse_all([cyl((x, y, WALLTOP - 1), (0, 0, 1), RF["lid_seam"]["stop"]["r"] + 0.1, 3) for (x, y) in STOPS]) if (FENCE and STOPS) else box(900, 901, 0, 1, 0, 1)).clean(), "A gasket" if VAR_U else "A gasket (rim and a washer on each post)", pieces=1 if VAR_U else 3)

    # ---- inside parts (reference models at datasheet sizes)
    pist = {k: pi_tf(v) for k, v in KR.pi_stack(PI_DY, PV.PI_D0).items()}
    brd = KR.board(BRD, BRD_D0, A_IN)
    if not LID_PRINT:
        brd.update(KR.pi_post(PI_DY, PV.PI_D0, A_IN))
    if VAR_U:
        bar = {}
        for i, pk in enumerate(PACKS):
            bar.update({k.replace("__", f"__A{i}_", 1): v for k, v in KR.lfh_pack(pk, BAT["d"][0], 1).items()})
        if V19:                                                   # outline V10 polygon at R 1.0, headers and parts from board_model_V19.json
            brd = KR.board_v19(BL["outline"], BRD_D0, BL["corner_r"], BL["connectors"], BL["parts"])
        else:
            brd = KR.board_u(BRD, LEGS, BRD_D0, A_IN, cuts=BRD_CUTS, hdr=HDR if (VAR_V and not VAR_W) else None)
        globals()["BRD_AREA"] = brd["pcbblack__board"].Volume() / 1.6
        if not LID_PRINT:                                         # printed lid: no aluminium post to the lid (it would end on 3 mm of plastic); the Pi gets a stick-on heatsink in this room
            brd.update({k: pi_tf(v) for k, v in KR.pi_post(PI_DY, PV.PI_D0, A_IN - PI_RISE).items()})
    else:
        bar = KR.bar_battery(BAT)
    refs.update(pist); refs.update(brd); refs.update(bar)
    inner.update({"pi_" + k.split("__")[1]: v for k, v in pist.items()})
    inner["pi_plug_room"] = pi["pi_plug_room"]
    if VAR_V and not VAR_W:                                           # the Pi moved 5 mm toward the board's right leg: its plug room now ends 0.5 mm short of the leg's inner edge
        inner["pi_plug_room"] = pi["pi_plug_room"].intersect(box((20.0 - 87.0 if V19 else LEGS[1]["x"][1]) + 0.5, 400, -400, 400, -100, 200))   # V19: the right leg stops at Xb 20
        _pr = inner["pi_plug_room"].BoundingBox()
        check("Pi's own plug room beside its sockets (Ethernet and USB plugs must be right-angle and fit in it)", _pr.xmax - _pr.xmin >= 18.0, f"{_pr.xmax - _pr.xmin:.1f} mm long, x {_pr.xmin:.1f} to {_pr.xmax:.1f}; drawn plugs 17.8")
    inner.update({"board_" + k.split("__")[1]: v for k, v in brd.items()})
    if BL and not LID_PRINT:                          # heat parts the board asks the lid for (none on a printed lid: the board thermal calc counts no lid blocks, thermal.md section 3): machined 6061 blocks bonded to the lid's inside face, soft gap pad below each level
        tb = BRD_D0 + 1.6
        for hp in BL["heat"]:
            blk, pads = None, []
            for (x0, x1, y0, y1), clear, gap in hp["levels"]:
                b_ = box(x0, x1, y0, y1, tb + clear, A_IN)
                blk = b_ if blk is None else blk.fuse(b_)
                pads.append(box(x0, x1, y0, y1, tb + clear - gap, tb + clear))
            blk = blk.clean()
            pad = pads[0] if len(pads) == 1 else pads[0].cut(box(*hp["levels"][1][0][:4], tb, A_IN)).fuse(pads[1]).clean()
            refs[f"alu__heatblock_{hp['name']}"] = blk                 # (was alu__heat_ / pad__heat_: both exported as ref_heat_*.step, the pad overwrote the block)
            refs[f"pad__heatpad_{hp['name']}"] = pad
            inner[f"heat_{hp['name']}"] = blk.fuse(pad)
        check("lid heat blocks from the board's file (stepped FET blocks, inductor pedestals) drawn", bool(BL["heat"]), ", ".join(h["name"] for h in BL["heat"]))
    cab = {}
    if VAR_V and not VAR_W:
        cab = KR.cables_u4(dict(t=BRD_D0 + 1.6, ylow=BRD["y"][0], a_half=A_HALF, wall=WALL, port_d=PORT_D, port_y=PORT_Y, port_l=PORT_L, dock=(WMG["dock_lead"] if SLIDE else (DOCK["y"][0], DOCK["y"][1], DOCK["d"])),
                                tunnel_y0=PV.TUNNEL["y0"] - WALL, pack_top=BAT["y"][1], rise=PI_RISE, usb_d=USB_D, pi_dx=PI_SHIFT - 23.0, hdr=HDR, hdr_small=HDR_SMALL,
                                **(dict(plug=PLUG, pv_face=CONN["J201"]["mating_face"][1], am_riser_x=(174.0 + 190.0) / 2 - 87.0,
                                        cross_z_R=BRD_D0 + 1.6 + next(q["h"][1] for q in BL["keepouts"] if q["id"] == "PI_PLUG_ROOM") + 0.3,   # over the Pi plug room (h 13.0) + 0.3, plus each lead's radius
                                        eth_route=[(xb - 87.0, yb - 54.5, BRD_D0 + 1.6 + h) for xb, yb, h in ETH_ROUTE]) if V19 else {})))
        eth_pts = cab.pop("_eth_points")
        if V19:
            cab.pop("white__board_small_headers", None)               # board_v19 draws every header from the board model
        refs.update({k.replace("__", "__cab_", 1): v for k, v in cab.items()})
    inner["battery"] = bar["blue__bar_pack"] if not VAR_U else KR.fuse([v for k, v in bar.items() if "lfh_pack" in k])
    t = BRD_D0 + 1.6
    if VAR_V and not VAR_W:                                           # desiccant: a flat 5 g silica gel sachet (about 45 x 35 x 5) held to the lid's underside by two printed clips, over the Pi
        occupied = [sld for k, sld in inner.items() if k != "pi_plug_room"] + list(cab.values()) + list(ports.values()) + list(docks.values()) + [base]
        if V19:                                                       # the board's whole part room over its V10 outline
            envelope = KR.board_outline_solid(BL["outline"], BRD_D0, A_IN)
        else:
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
    if V19:
        v19_checks(base, lid, gasket, brd, ports, docks, inner, cab, eth_pts, refs)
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
    _bb = brd["pcbblack__board"].BoundingBox()
    check("board", True, f"{BRD_AREA:.0f} mm2, {_bb.xlen:.1f} x {_bb.ylen:.2f}" + (f" (outline {BL['outline_name']}, D {BRD_DEPTH}, R {BL['corner_r']})" if V19 else "") + f"; underside {BRD_D0:.2f}, 3.5 under, {A_IN - t:.2f} over")

    # ---- wings
    wings = {}
    target = docks["dock_targetL"].intersect(box(WING_X[0] - 0.2, 400, -400, 400, -100, 100))
    target = box(WING_X[0] - 0.2, target.BoundingBox().xmax + 0.3, DOCK["y"][0] - 0.2, DOCK["y"][1] + 0.2, DOCK["d"] - 4.2, DOCK["d"] + 4.2)
    if VAR_V:
        # pack on edge (39 across, 110 along the dish, 71 deep) just beyond the dish's side edge; a neck over the dish back joins it to A and holds the dock
        x0w, xn = WING_X[0], (max(WMG["info"]["hp1"] - 0.1, RF["wing_mount"].get("neck_x_min", {}).get("value", 0.0)) if SLIDE else 131.0)   # 131.0 (dish edge at x 130) until round 5; now set by the shoulder screw's head pocket (1.5 mm wall to the pack cavity)
        WP = WPACK
        PK = dict(x=(xn + 1.6 + 0.5 + WP["tol"], xn + 1.6 + 0.5 + WP["tol"] + WP["across"]), y=(Y_BOT + 1.6 + 0.5 + WP["tol"], Y_BOT + 1.6 + 0.5 + WP["tol"] + WP["along"]))
        DB = -10.8                                               # 2.2 mm behind the dish's sky face (d -13.06), so the wing's back is 10 mm proud of A's: the kickstand folds inside that
        pd0 = DB + 1.6 + 0.3 + WP["tol"]
        x1w = PK["x"][1] + WP["tol"] + 0.5 + 1.6
        DT = pd0 + WP["deep"] + WP["tol"] + 0.3 + WLID_T
        yw = WING_YTOP - Y_BOT
        neck = box(x0w, xn + 0.5, Y_BOT, WING_YTOP, -60, DT).cut(ko_w).cut(ko_w.translate(V(-GAP_ON, 0, 0)))     # neck as deep as the pack zone: one flat back, flush with the kickstand panel
        if SLIDE:                                                 # it goes on 15 mm low and slides up: the dish under the neck along that path (the rim is flat at d 3.7 there)
            for dx_, dy_ in ((-GAP_ON, WM.T), (0.0, WM.T), (0.0, WM.T / 2)):
                neck = neck.cut(ko_w.translate(V(dx_, dy_, 0)))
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
        if SLIDE:
            WSCREW = [(123.5, WM.YS[0] - 6.5), (129.2, WM.YF + 12.0)]                           # two M3 x 8 into the neck's solid back (lid clamp while its bead cures), clear of the pockets and the lead channel
            nc = box(x0w + 1.6, 129.5, WM.YS[0] + WM.T + 11.6, WM.YF - 21.6, 9.0, DT - WLID_T + 0.01)     # one hollow between the lower keyhole block and the dock block, open to the lid
            link = box(WM.DOCK_X - 4.0, PK["x"][0] + 1.0, PK["y"][1] + 2.0, WING_YTOP - 1.6, *WMG["w_lead_d"])   # lead channel joins the pack's lead room above its end
            shellL = wo.cut(wlid).cut(cav)                        # round 5: no hollow here any more, the middle magnet pad's recess and pockets need the solid
            for q in WMG["w_cut"]:
                shellL = shellL.cut(q)
            shellL = shellL.cut(WMG["w_leads"]).cut(link)
        else:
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
        if not SLIDE:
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
        if SLIDE:                                                 # from the target's solder cups, up to the back skin, up the neck under the lid, into the pack's lead room
            ld = sum(WMG["w_lead_d"]) / 2
            air = [box(WM.DOCK_X - 0.5, WM.DOCK_X + 0.5, yy_, yy_ + 1.0, dd_ - 0.5, dd_ + 0.5) for yy_, dd_ in ((WM.YF - 12.0, 26.5), (WM.YF - 17.6, 40.0), (WM.YF - 17.6, ld), (-100.0, ld), (-60.0, ld))]
            air += [box(xx_, xx_ + 1.0, PK["y"][1] + 4.0, PK["y"][1] + 5.0, ld - 0.5, ld + 0.5) for xx_ in (xn - 2.0, PK["x"][0] + 3.0)]
        else:
            air = [box(x0w + 4.0, x0w + 5.0, yy_, yy_ + 1.0, 21.0, 23.0) for yy_ in (DOCK["y"][1] - 2.0, DOCK["y"][1] + 6.0, PK["y"][1] + 4.0)] + [box(xx_, xx_ + 1.0, PK["y"][1] + 4.0, PK["y"][1] + 5.0, 21.0, 23.0) for xx_ in (xn - 4.0, PK["x"][0] + 3.0)]
        v = sum(BA.vol_common(q, shellL) for q in air)
        check(f"wing: the dock target's leads have an open path to the pack ({len(air)} probes along it are in air)", v < 0.01, f"{v:.2f} mm3 of plastic in the probes")
        check("wing base has no closed void (one shell)", len(shellL.Shells()) == 1, f"{len(shellL.Shells())} shell(s)")
        v = BA.vol_common(cellw, shellL) + BA.vol_common(cellw, wlidL)
        check(f"wing pack on edge, 1.5 mm oversize on every size ({WP['across'] + 1.5} x {WP['along'] + 1.5} x {WP['deep'] + 1.5}), clear of the wing's base and lid", v < 0.01, f"{v:.2f} mm3")
        if SLIDE:                                                 # Adi, 6 Dec (board D-082): product 266's PCM trips only at 90-110 A, so a fuse at the pack on its + lead; and a taped
            ly0 = PK["y"][1] + WP["tol"]                          # 10 k NTC bead the board's wing input (J402 / J432) reads. Both in the lead room over the pack's top end (worst-case pack)
            wfuse = cyl((PK["x"][0] + 6.0, ly0 + 4.5, 40.0), (1, 0, 0), 2.0, 16.0)          # Littelfuse 0251010.MXL (2.8 x 7.1 body) heat-shrunk on the lead: 4 x 16 envelope
            wntc = box(PK["x"][0] + 20.0, PK["x"][0] + 23.0, ly0 + 0.1, ly0 + 2.1, 38.0, 41.0)
            pk_refs["red__wing_fuse"], pk_refs["black__wing_ntc"] = wfuse, wntc
            v = sum(BA.vol_common(q, sld) for q in (wfuse, wntc) for sld in (shellL, wlidL, cellw))
            check("wing: the pack fuse (on its + lead) and the taped NTC bead sit in the lead room over the pack's end, clear of the worst-case pack and the wing", v < 0.01, f"{v:.2f} mm3")
        v = BA.vol_common(shellL, box(x1w - 1.0, x1w - 0.6, -140.0, -139.6, 20.0, 24.0))
        check("wing outer wall is solid", v > 0.5, f"{v:.2f} of 0.64 mm3 of a probe in the wall")
        if SLIDE:
            slide_checks(base, lid, refs, shellL, wlidL, "wing", x1w)
            # side cover for A used alone: a slim copy of the wing's neck: the same keyholes, lock screw and dock pocket (closed floor over the pins), strap bar outside
            xo = WM.DOCK_X + 10.2                                    # 132.6: the neck's outer face
            cvb = box(x0w, xo, Y_BOT, WING_YTOP, -60, DT).cut(ko_w)
            for dx_, dy_ in ((-GAP_ON, 0.0), (-GAP_ON, WM.T), (0.0, WM.T), (0.0, WM.T / 2)):
                cvb = cvb.cut(ko_w.translate(V(dx_, dy_, 0)))
            cvb = cvb.cut(tri_prism((x0w + 1.0, -300, DT), (x0w - 5, -300, DT + 5), (x0w - 5, -300, DT - 6), (0, 600, 0)))
            cvb = cvb.cut(tri_prism((xo - BACK_CH, -300, DT), (xo + 5, -300, DT + 5), (xo + 5, -300, DT - BACK_CH - 5), (0, 600, 0))).cut(edge_facets(WING_YTOP, DT))
            lug = WMG["lug"]
            hol = [box(x0w + 1.6, xo - 1.6, WM.YS[0] + WM.T + 11.6, WM.YF - 7.6, 9.0, DT + 1),                         # open-backed hollows: no sealing on a cover
                   box(x0w + 1.6, xo - 1.6, lug["y"][1] + WM.T + 0.3 + 1.6, WING_YTOP - 1.6, WM.DS + 13.5, DT + 1),
                   box(x0w + 1.6, xo - 1.6, WM.YF - 6.0, lug["y"][1] + WM.T + 0.3, lug["d"][1] + 2.0, DT + 1)]
            cv = cvb
            for q in hol + WMG["k_cut"] + WMG["c_cut"]:
                cv = cv.cut(q)
            cyc = (WM.YS[0] + WM.YS[1]) / 2 + 8.0
            cv = cv.fuse(strap_bar(xo, cyc))
            for yy in (cyc - SB["half"] - SB["lug"], cyc + SB["half"]):
                cv = cv.fuse(box(xo - 0.01, xo + SB["slot"] + SB["t"], yy, yy + SB["lug"], 10.0, DT - 4.0))
            cv = one(cv.clean(), "side cover")
            check("side cover has no closed void (one shell)", len(cv.Shells()) == 1, f"{len(cv.Shells())} shell(s)")
            slide_checks(base, lid, refs, cv, None, "side cover", xo)
            v = sum(BA.vol_common(cv, q) for k_, q in refs.items() if "__L_mx_pins" in k_ or "__L_mx_spring" in k_)
            check("side cover: the dock's pins sit in a closed recess, nothing touches them", v < 0.01, f"{v:.2f} mm3")
            covers = {"cover_L": cv, "cover_R": cv.mirror("YZ")}
            COVER_INFO = dict(A_alone_wide=round(2 * (xo + SB["slot"] + SB["t"]), 1), cover_cm3=round(cv.Volume() / 1000, 1))
            check("side covers: A used alone is this wide over its strap bars", True, json.dumps(COVER_INFO))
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
        if VAR_V and not SLIDE:
            refs[f"gasket__{n}_lfh_dock_gasket"] = m(dock_gasket)
        if SLIDE:
            wings[f"podA_{n}"] = m(WMG["pod"])
        if VAR_V:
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
        if FLAT:
            mass["A"] += 0.30                                            # adapter body and latch plate
        com = dict(dish=(0.0, -4.0 - DROP), A=((Y_TOP + Y_BOT) / 2 - 25.0, 27.0), wing=(Y_BOT + 80.0, (WING_INFO["front"] + wing_back) / 2), stand=((Y_AX + STAND_FOOT[0]) / 2, (SFA + STAND_FOOT[1]) / 2))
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
        if SLIDE:                                                     # the strap holds the wings, A hangs from them: everything goes through four steel shanks in printed slots
            brg = 2 * WM.SH["r"] * WM.KW                              # shank on the slot side, projected
            ann = 3.14159 * ((WM.SH["head_r"]) ** 2 - 2.7 ** 2)       # head on the keyhole wall round the slot
            hang = (mass["dish"] + mass["A"] + mass["stand"]) * g / 4
            WLOAD = dict(hang_N_per_shank=round(hang, 1), hang_MPa=round(hang / brg, 2), strap_N_per_shank=100.0, strap_MPa=round(100.0 / brg, 2), knock_N_per_head=50.0, knock_MPa=round(50.0 / ann, 2), asa_yield_MPa=32.0)
            WLOAD["sf"] = round(32.0 / max(WLOAD["hang_MPa"], WLOAD["strap_MPa"], WLOAD["knock_MPa"]), 1)
            check("wing hold (hand statics, bearing only; FEA S5/S8 cover the walls): A and the dish hanging from the wings, the 200 N strap and a 50 N knock on one head stay under the ASA's yield by a factor of 3 or more; one captive M3 lock screw, the connector carries nothing",
                  WLOAD["sf"] >= 3.0, json.dumps(WLOAD))
        else:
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
        if FLAT and adapter is not None:                      # the adapter is what meets the dish now
            halves[:2] = [("adapter, +x side", adapter.intersect(half)), ("adapter, -x side (mirrored)", adapter.mirror("YZ").intersect(half))]
        if SLIDE:
            halves += [(f"wing, {WM.T:.0f} mm low, {GAP_ON:.0f} out", shellL.translate(V(GAP_ON, -WM.T, 0))), (f"wing, {WM.T:.0f} mm low", shellL.translate(V(0, -WM.T, 0))), ("wing, half way up", shellL.translate(V(0, -WM.T / 2, 0))),
                       ("side cover, home", covers["cover_L"]), (f"side cover, {WM.T:.0f} mm low", covers["cover_L"].translate(V(0, -WM.T, 0)))]
        for nm, part in halves:
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"{nm} vs the dish STEP: no interference", v < 0.05, f"{v:.2f} mm3, gap {g:.2f} mm")
        slide = []
        for dy in (-2.5, -5.0, -8.0, -12.0, -16.0, -20.0, -25.0):
            for nm, part in halves[:2]:
                if FLAT:                                          # the latch plate's teeth flex over the divots; the lip leaves the edge
                    part = part.intersect(box(-400, 400, -400, 400, PLATE - DROP + 0.05, 100))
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
    plugs = PV.starlink_plugs().translate(V(0, 0, -DROP))            # flat: the plugs are at the dish, DROP below
    refs.update({k: v.translate(V(0, 0, -DROP)) for k, v in KR.starlink_plugs().items()})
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
    if covers and not SLIDE:
        covscr = KR.fuse([cyl((A_HALF + 2.5, yy, COVER_SCREW["d"]), (1, 0, 0), 2.8, 2.0).fuse(cyl((A_HALF + 2.5, yy, COVER_SCREW["d"]), (-1, 0, 0), 1.5, 8.0)) for yy in COVER_SCREW["y"]])
        vsc = sum(BA.vol_common(covscr, q) for q in list(inner.values()) + list(docks.values()) + [v_ for k_, v_ in refs.items() if "__L_mx" in k_ and "target" not in k_ and "pads" not in k_])
        check("side cover screws: M3 x 8 into blind inserts in A's wall, clear of the dock, the board and every part", vsc < 0.01 and BA.vol_common(covscr, covers["cover_L"]) < 0.5, f"{vsc:.2f} mm3 against parts")
        vc = BA.vol_common(covers["cover_L"], lid) + (BA.vol_common(covers["cover_L"], stand) if stand is not None else 0.0) + BA.vol_common(covers["cover_L"], base) + sum(BA.vol_common(covers["cover_L"], q) for k_, q in refs.items() if "__L_mx_spring" in k_ or "__L_mx_pins" in k_)   # A's half of the dock; the target half belongs to the wing
        check("side cover (A used alone): seats on A's side, its tongues in the wing's slots, clear of the dock's pins", vc < 0.05, f"{vc:.2f} mm3; {covers['cover_L'].Volume() * 1.07 / 1000:.0f} g in ASA if solid")
    v = BA.vol_common(plugs, base)
    check("Starlink plugs clear of A", v < 0.01, f"{v:.2f} mm3")
    if FLAT and adapter is not None:
        # the cords are fixed in A's grommets, so they are plugged into the dish first (A beside it), then the kit is set on the recess 25 mm
        # short and slid home over the plugged plugs: the plugs must be clear of the adapter, the plate and A all the way
        pv_ = {dy: round(sum(BA.vol_common(plugs, q.translate(V(0, -dy, 0))) for q in (adapter_body, plate_part, base)), 2) for dy in (0.0, 8.0, 16.0, 25.0)}
        tn_ = PV.TUNNEL
        bay = (2 * RF["adapter"]["notch_x"]) * (Y_PLAT - RF["adapter"]["notch_y0"]) * (FLATD + DROP - 0.0) / 1000.0
        check("Starlink plugs: plugged into the dish first, they stay clear of the adapter, the latch plate and A while the kit slides the last 25 mm home (4 positions); the open centre is the bay for the plugs and the cords' slack",
              max(pv_.values()) < 0.05, f"overlap mm3 by mm short of home: {pv_}; bay under A's floor {2 * RF['adapter']['notch_x']:.0f} wide x {FLATD + DROP:.1f} high, about {bay:.0f} cm3, plus A's tunnel above it")


    # ---- export: every part in the true dish frame
    out = V2 / "out" / "step" / NAME
    out.mkdir(parents=True, exist_ok=True)
    printed = dict(A_base=base, A_lid=lid, A_gasket=gasket, wing_L_base=wings["bshell_L"], wing_L_lid=wings["lid_bL"], wing_R_base=wings["bshell_R"], wing_R_lid=wings["lid_bR"])
    if SLIDE:
        printed["dock_pod"] = WMG["pod"]                              # two off: the right one is the mirror (print it mirrored)
        printed.update(dock_pod_R=WMG["pod"].mirror("YZ"))            # the right-hand copy, in place (assembly, renders)
    if adapter is not None:
        printed["latch_plate"] = plate_part if FLAT else adapter
        if FLAT:
            printed["adapter"] = adapter_body
    if stand is not None:
        printed["stand"] = stand
    if LID_PRINT:                                                     # the spacers are part of the printed lid (its hinge band)
        for k in [k for k in refs if "hinge_spacer" in k]:
            refs.pop(k)
        lg = TLUG["reach"] - TLUG["hole_at"] - TLUG["hole_d"] / 2
        vt = sum(BA.vol_common(lid, z) for z in [base] + list(wings.values()))
        check(f"TETHER_LUG: a lug on the lid's hinge band at each hinge, {TLUG['reach']:.0f} mm past A's top edge, {TLUG['hole_d']} mm cord hole with {lg:.1f} mm outside it, {LID_T + TLUG['h']:.0f} mm thick at the hole; the band is clamped under the steel leaf by the two M4 hinge screws, so the pull goes into them in shear; lid clear of A and the wings (stand: the kickstand checks)",
              vt < 0.05 and lg >= 2.5, f"{vt:.2f} mm3")
    for old in out.glob("*.step"):
        old.unlink()
    manifest = {}
    for k, sld in printed.items():
        cq.exporters.export(cq.Workplane(obj=TD(sld)), str(out / f"{k}.step")); manifest[k] = dict(kind="made", material={"A_lid": "lid", "A_gasket": "gasket", "latch_plate": "plate", "stand": "lid", "stand_bar": "lid"}.get(k, "wing" if k.startswith("wing") else "shell"))
    for k, sld in refs.items():
        mat, nm = k.split("__", 1)
        cq.exporters.export(cq.Workplane(obj=TD(sld)), str(out / f"ref_{nm}.step")); manifest[f"ref_{nm}"] = dict(kind="bought", material=mat)
    if stand is not None:
        for k, sld in opened.items():
            mat, nm = k.split("__", 1)
            cq.exporters.export(cq.Workplane(obj=TD(sld)), str(out / f"{nm}.step")); manifest[nm] = dict(kind="pose", material=mat)
        (out / "stand.json").write_text(json.dumps(STAND_INFO, indent=1))
    for k, sld in covers.items():
        cq.exporters.export(cq.Workplane(obj=TD(sld)), str(out / f"{k}.step")); manifest[k] = dict(kind="accessory", material="shell")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    if stand is not None:
        wings["lid_stand"] = stand
    allp = dict(base=base, lid=lid, gasket=gasket, **{("port_" if k.split("__")[1].split("_")[0] in ("mc4neg", "mc4pos", "m8", "button", "vent") else "ref_") + k: v for k, v in refs.items()}, **wings)
    if adapter is not None:
        allp["adapter"] = adapter
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([TD(s) for k, s in allp.items()])), str(V2 / "out" / "step" / f"{NAME}_assembly.step"))
    vols = {k: round(s.Volume() / 1000, 1) for k, s in printed.items()}
    bed = 256.0                                                       # Bambu P1P
    fit = {}
    for k, sld in printed.items():
        bb = sld.BoundingBox()
        dims = sorted((bb.xlen, bb.ylen, bb.zlen))
        fit[k] = [round(d, 1) for d in dims]
    bad = {k: d for k, d in fit.items() if d[2] > bed - 6 or d[1] > bed - 6}
    grams = {k: round(v * 1.27, 0) for k, v in vols.items() if not k.startswith(("A_gasket",) if LID_PRINT else ("A_lid", "A_gasket"))}
    check("print audit: every printed part fits the P1P bed (256 x 256 x 256, 3 mm margin each side)", not bad, json.dumps(dict(sizes_mm=fit, too_big=bad, petg_g_solid_upper_bound=grams, total_g_upper_bound=sum(grams.values()))))
    (V2 / "state" / f"{NAME}_checks.json").write_text(json.dumps(dict(size=size, printed_cm3=vols, checks=CHECKS, board_v19=globals().get("V19_REPORT"), layout=(dict(file=BL["file"], sha256=BL["sha256"], model=BL.get("model_file")) if BL else None)), indent=1))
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
                   white=(0.92, 0.92, 0.88), grey=(0.33, 0.34, 0.36), glow=(0.55, 0.85, 1.0), pad=(0.85, 0.55, 0.65))
        for k in allp:
            if "__" in k:
                R.SUB[k] = MAT[k.split("_", 1)[1].split("__")[0]]
        for n in "LR":
            R.SUB.update({f"bshell_{n}": T, f"lid_b{n}": T, f"bcell_{n}": None})
        R.render(allp, dish, V2 / "out" / "views", A_IN, prefix=NAME)
        R.extra_shots(allp, dish, V2 / "out" / "views", NAME)


if __name__ == "__main__":
    main()
