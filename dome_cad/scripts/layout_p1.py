"""Dome P1 layout table: the simple, printable prototype for the November 2026 presentation. Single source of truth
(writes reports/dome_layout_p1.json).

What P1 is (2 Nov 2026, Adi: "very simple prototype ... easy to manufacture, nothing insane", side packs that just slide
on, every battery under the 100 Wh airline limit):
  * A is a plain box of constant depth (underside parallel to the dish, no wedge, no kick-leg, no machined parts). It
    keeps the CAD-verified v41 dish interface in its tip (rails under the flank lips, nose blocks, divot latch, separate
    adapter, release key, well cover with the Starlink glands) exactly as v53 grafts it. Rev 2 (2 Nov): A widened to
    +-75.6 and its brick moved forward of the Pi so the brick can actually be fitted (rev 1's rail band and corner
    pockets blocked it); the PCB sits under the brick on a flat 3 mm aluminium plate set into the cover (heat path).
  * Every battery (A's and both side packs') is the same bought 4S2P LiFePO4 26650 brick, 140 x 56 x 65 envelope:
    field units 8 x 3.8 Ah IFR26650-38A class cells = 97 Wh (custom order, BatterySpace or similar, under 100 Wh for
    flights); for the prototype BatterySpace product 266 (12.8 V 6.6 Ah 84 Wh, 16 A PCM, UN38.3 passed, 140 x 56 x 65,
    816 g) drops into the same bay. The PCM is inside the brick, so there is no separate BMS.
  * Side packs (mirror prints) hold one brick upright and slide straight on from behind, parallel to the dish, on a 45 deg
    dovetail (lip on the pack, groove in A's side wall). Their flat top clears the dish's flank ridge (h 12.07, measured
    from the Starlink STEP) by 0.6 along the whole slide.
  * A-B link: an Anderson Powerpole PP15/45 red/black pair (bought, blind-mating along its axis): one pair potted in a
    sleeve behind the end face of a pocket in A's rear corner, the mating pair in a block on the pack's rear end. A
    block's front face is the hard stop on the pocket's end face, with the housings 0.5 mm short of bottoming, and one
    flush M4 socket-head screw along the block, above the housings, into a heat-set insert in A holds the pack home.
    Rev 3 (3 Nov, Adi): the rear flanges are gone; the back of A and the packs is one flat face.
  * A kickstand (rev 4): two printed legs on printed brackets, M4 pivot and lock bolts, dish at 20 / 35 / 50 deg or folded.

Frames: dish frame (CLAUDE.md 4); parts built in the h frame (h = -9.5 - z). 'u' is mm up from A's underside (the cover's
outer face, h = D), 't' mm down from A's top face (h = t). With no wedge the slide frame of v53 degenerates to s = y -
Y_TAIL and n = u, so v53's helpers (sn_point, tilted_box, under_prism, lip_profile, pocket_box) work unchanged.
"""
import json
import math
from pathlib import Path

# ---------------- battery brick (bought) ----------------
BRICK = dict(l=140.0, w=56.0, t=65.0, cl=0.3, corner=3.0, mass_g=816.0,
             field="4S2P LiFePO4 26650, 8 x 3.8 Ah (IFR26650-38A class) = 97 Wh, 16 A PCM, 14 AWG leads (custom order)",
             proto="BatterySpace product 266: 12.8 V 6.6 Ah 84 Wh, 16 A PCM, UN38.3 passed, 140 x 56 x 65, 816 g",
             status="envelope from BatterySpace's listing for product 266 (vendor size, not measured)")
BRICK_WH = dict(field=8 * 3.2 * 3.8, proto=12.8 * 6.6)

# ---------------- A depth and the dish (no wedge) ----------------
Y_THIN, Y_THICK = -2.0, -149.5
Z_TOP = -6.6
DISH_RIDGE_H = 12.07                    # highest dish point over the side packs' path (x 73..134, y -192.5..0), measured
PACK_TOP_H = 12.7                       # side-pack top face (h): ridge + 0.63
D = 86.0                                # A's and the packs' underside (h); see the under-brick stack below
BASE_ANGLE = 0.0


def z_under(y):
    return -9.5 - D


def h_under(y):
    return D


def h_of(y, u):
    return D - u


# ---------------- A ----------------
WALL, TOP_FLOOR, COVER_T = 2.0, 2.0, 3.0
GAP = 1.0
PACK_WALL, PACK_FLOOR, PACK_BOND = 1.6, 1.6, 0.2
Y_TAIL = -192.5
TAIL_TOP_H = 0.0
Y_STEP = Y_THICK - 0.5
R_V = 6.0
Y_SPLIT, TIP_GRAFT_H = -60.0, 24.0      # the v41 base is grafted in for y > Y_SPLIT, h < TIP_GRAFT_H (as v53)
GROOVE = dict(inset=0.7, width=1.6, depth=1.8)
TONGUE = dict(inner=1.0, outer=2.0, h=0.6)

# rail: v53's 45 deg dovetail, straight along y, reach cut to 3 so 1.6 mm of wall stays behind the groove. The wall is
# thickened inward to RAIL.wall along the rail; A is as wide as it must be for the brick to drop past that band.
RAIL = dict(u=12.0, root=4.0, reach=3.0, cl=0.4, wall=5.0, band=(2.5, 22.0))
A_X = BRICK["l"] / 2 + BRICK["cl"] + 0.3 + RAIL["wall"]     # 75.6: brick + 0.3 clear of the band on each side
X_OUT = A_X + GAP + 2 * PACK_WALL + BRICK["w"] + 2 * BRICK["cl"]     # 136.4 (dish edge 130)

# A's brick: flat (140 x 65 in plan, 56 deep) against the top floor, in front of the Pi stack, above the PCB. Its plan
# column down to the open underside holds no shell feature, so it drops in before the cover goes on.
A_BRICK = dict(x=(-BRICK["l"] / 2 - BRICK["cl"], BRICK["l"] / 2 + BRICK["cl"]),
               y=(-62.5 - BRICK["t"] - BRICK["cl"], -62.5),
               t=(TOP_FLOOR, TOP_FLOOR + BRICK["w"] + BRICK["cl"]),
               status="A's brick lying flat, on VHB against the top floor between printed stops; drops in from the "
                      "open underside before the cover")
U_BRICK = D - A_BRICK["t"][1]           # 27.7

# ---------------- Powerpole and the A-B link ----------------
PP = dict(w=8.4, h=15.8, l=24.6, mated=41.2, cl=0.15, sleeve=1.6, lip=1.6, short=0.5,
          name="Anderson Powerpole PP15/45 red + black housings bonded side by side (stacked along u), 45 A contacts",
          status="housing 7.9 x 7.9 (8.4 over the roll-pin boss) x 24.6, mated length 41.2 (1.62 in), from Anderson "
                 "drawings: assumed, check against the part")
PP_OVERLAP = 2 * PP["l"] - PP["mated"]  # 8.0 engagement at bottoming
# block on the pack's rear end (s along y from the rear face, n = u); it enters a pocket in A's rear corner
# the block's front face bottoms on the pocket's end face (the stop); above the housings it is solid round the screw
CONN_BLOCK = dict(x=(A_X + GAP - 19.0, A_X + GAP), s=(0.0, 26.0), n=(5.0, 37.0), cl=0.4, wall=2.0, wall_x=9.0, hollow_n1=24.0)
CONN = dict(x=CONN_BLOCK["x"][0] + 6.5, n=14.7, s_face=CONN_BLOCK["s"][1])   # pocket end face = block front face
PP_A = dict(s=(CONN["s_face"], CONN["s_face"] + PP["l"]))           # A's housing, face flush with the pocket end face
PP_B = dict(s=(CONN["s_face"] + PP_OVERLAP - PP["short"] - PP["l"], CONN["s_face"] + PP_OVERLAP - PP["short"]))
HOUSE_X0 = CONN_BLOCK["x"][0] - CONN_BLOCK["cl"] - CONN_BLOCK["wall_x"]     # inboard face of the corner housing
# pack screw: along +y through the block above the housings, head flush in a counterbore in the pack's rear face, into an
# insert at the pocket's end face, in a boss inside A's corner (s 26..38); 1.8 mm of A's side wall outside the insert
THUMB = dict(x=A_X - 4.6, n=30.0, insert_r=2.8, insert_depth=8.0, hole_r=2.25, cbore_r=3.9, cbore_depth=4.5, boss_r=5.0, boss_len=12.0,
             length=30.0, name="M4 x 30 ISO 4762 socket head (stainless, 3 mm hex key) into an M4 x 6 heat-set insert in A")
Y_DIAG = -2.0 - (A_X - 43.5) * 147.0 / 76.5      # where A's tip diagonal reaches A_X (-63.7)
RAIL.update(lip_y1=Y_DIAG - 0.3, groove_y1=Y_DIAG + 1.7, y_wall=Y_DIAG + 2.2)

# ---------------- side packs ----------------
# rev 6 (3 Nov, Adi: make it reversible): the top lid is screwed, not bonded, so the fuse can be reached and a wiring
# mistake fixed. Four M3 x 8 countersunk screws (as the adapter's) into M3 x 5.7 inserts in corner bosses hanging from the
# wall tops: two in the rear lead room, two in an 8 mm front room (the pack grows 8 mm forward, -29 -> -21; the brick
# stays where it was). The lid is 3 mm thick at each screw (pads inside the walls) so the heads sit flush on the dish side.
PACK_LID_ROOM = 8.0
PACK_FRONT = -29.0 + PACK_LID_ROOM
PACK_BRICK = dict(x=(A_X + GAP + PACK_WALL + BRICK["cl"], A_X + GAP + PACK_WALL + BRICK["cl"] + BRICK["w"]),
                  y=(PACK_FRONT - PACK_LID_ROOM - PACK_WALL - BRICK["cl"] - BRICK["l"], PACK_FRONT - PACK_LID_ROOM - PACK_WALL - BRICK["cl"]),
                  u=(PACK_FLOOR + BRICK["cl"], PACK_FLOOR + BRICK["cl"] + BRICK["t"]),
                  status="brick upright, 4.4 mm of foam above it; 20 mm lead room behind it for the inline fuse")
PACK_FUSE = dict(x=(A_X + GAP + PACK_WALL + 3.0, A_X + GAP + PACK_WALL + 45.0), y=(Y_TAIL + PACK_WALL + 2.0, Y_TAIL + PACK_WALL + 16.0),
                 u=(PACK_FLOOR + 30.0, PACK_FLOOR + 45.0), status="inline ATO holder + 10 A fuse in the cell lead (assumed 42 x 14 x 15)")
_px0, _px1 = A_X + GAP + PACK_WALL, X_OUT - PACK_WALL                 # pack inner walls
PACK_LID = dict(boss_r=4.0, pad_r=3.5, pad_t=3.0, insert_r=2.0, insert_depth=7.5, boss_len=8.5, csk_r=3.4,
                screws=[(x, y) for x in (_px0 + 3.8, _px1 - 3.8) for y in (Y_TAIL + PACK_WALL + 3.8, PACK_FRONT - PACK_WALL - 3.8)],
                screw="M3 x 8 ISO 10642 countersunk A2 into M3 x 5.7 brass heat-set inserts (4 per lid)",
                status="screwed lid: unscrew 4 to reach the fuse and the brick; no glue (TEDx is indoors)")

# ---------------- electronics (dome_a_board at 21e1be4, 2 Nov: 94 x 66 + 20 x 5 tab, 14 mm top, nothing below) ----------
PCB_Y0 = A_BRICK["y"][0] + 0.3          # board rear edge; board x = 47 - dish x, board y = dish y - PCB_Y0
# heat path: flat 3 mm 6061 plate bonded on the cover's inner face over a window (outer face exposed), board on four
# 3 mm M3 spacers screwed into tapped holes in the plate, 3 mm gap pad between (PCB project: about 5.3 W day loss)
PLATE = dict(x=(-50.0, 50.0), y=(PCB_Y0 - 3.0, PCB_Y0 + 69.0), u=(COVER_T, COVER_T + 3.0), window=4.0,
             material="6061 (or any 3 mm aluminium) sheet, cut 100 x 72, four M3 tapped holes; MS polymer to the cover",
             spacers="M3 x 3 nylon spacers + M3 x 8 nylon screws: the board's plated mounting pads stay off the plate")
PCB_BASE = PLATE["u"][1] + 3.0          # 9.0: board bottom
GAP_PAD = dict(x=(47.0 - 91.5, 47.0 - 2.5), y=(PCB_Y0 + 12.0, PCB_Y0 + 56.0), t=3.5,
               note="3.5 mm soft insulating pad squeezed to 3.0 (14 %); 1 mm relief inside board y 11..57 off the THT tail rows")
PCB = dict(x=(-47.0, 47.0), y=(PCB_Y0, PCB_Y0 + 66.0), u=(PCB_BASE, PCB_BASE + 1.6 + 14.0),
           status="94 x 66 x 1.6 (dome_a_board 21e1be4), 14 mm top side (15.5 in the rear strip y < 14), nothing below")
PCB_STANDOFFS = [(47.0 - bx, PCB_Y0 + by) for bx, by in ((5, 5), (89, 5), (5, 61), (89, 61))]
PI_POSTS = 2.0
PI = dict(x=(-47.5, 40.5), y=(Y_TAIL + 2.2, Y_TAIL + 2.2 + 62.0), t=(TOP_FLOOR + PI_POSTS, TOP_FLOOR + PI_POSTS + 40.0),
          plug=(40.5, 54.5), mass_g=200.0,                 # x: between the corner housings, so it drops in from below
          status="Pi 5 + Pimoroni NVMe Base + Witty Pi 5 HAT+, 90 x 62 x 40 envelope (as v53), hung from the top floor "
                 "over the tail, above the connector pockets")
# rev 5 (3 Nov, pre-handoff audit): the stack posts sit on the real M2.5 pattern (Pi 5 mechanical drawing: 85 x 56 board,
# holes 58 x 49 at 3.5 from the edges, 23.5 from the USB/RJ45 end; the NVMe Base and the HAT+ share it). Rev 4 put them
# 3.5 in from the envelope corners (81 x 55), which no board in the stack matches. Board 1.5 in from each envelope end,
# USB/RJ45 end toward +x (the plug room).
PI_BOARD = dict(x=(PI["x"][0] + 1.5, PI["x"][0] + 1.5 + 85.0), y=(sum(PI["y"]) / 2 - 28.0, sum(PI["y"]) / 2 + 28.0))
PI_HOLES = [(PI_BOARD["x"][0] + hx, PI_BOARD["y"][0] + hy) for hx in (3.5, 61.5) for hy in (3.5, 52.5)]

ZONES = {   # name: (x0, x1, y0, y1, ref, d0, d1, status)
    "A brick": (*A_BRICK["x"], *A_BRICK["y"], "t", *A_BRICK["t"], A_BRICK["status"]),
    "Pi stack": (*PI["x"], *PI["y"], "t", *PI["t"], PI["status"]),
    "Pi plug room": (*PI["plug"], *PI["y"], "t", *PI["t"], "right-angle RJ45, USB-A (AudioMoth), USB-C power"),
    "PCB + 14 mm parts": (*PCB["x"], PCB["y"][0] + 14.0, PCB["y"][1], "u", *PCB["u"], PCB["status"]),
    "PCB rear strip (15.5 mm)": (*PCB["x"], PCB["y"][0], PCB["y"][0] + 14.0, "u", PCB_BASE, PCB_BASE + 1.6 + 15.5, "y < 14, may reach 15.5"),
    "PCB tab (J101)": (17.0, 37.0, PCB_Y0 - 5.0, PCB_Y0, "u", PCB_BASE, PCB_BASE + 1.6 + 15.5, "board's 20 x 5 tab"),
    "J101 plug room (battery A + B-bus)": (17.0, 38.0, PCB_Y0 - 30.0, PCB_Y0 - 5.0, "u", PCB_BASE, 26.0, "Mini-Fit Jr 2x4 RA, 25 mm"),
    "J301 plug room (PV)": (-26.0, -14.0, PCB_Y0 - 30.0, PCB_Y0, "u", PCB_BASE, 26.0, "VH 2-pin RA, 30 mm"),
    "front plug room (J401, J504, J501, J502)": (-38.5, 38.5, PCB_Y0 + 66.0, PCB_Y0 + 86.0, "u", PCB_BASE, 28.0, "20 mm, J401 11 tall"),
    "heat plate": (*PLATE["x"], *PLATE["y"], "u", *PLATE["u"], PLATE["material"]),
    "B-bus fuse block (2 x 10 A)": (-13.0, 16.0, -152.0, -136.0, "u", 4.0, 22.0, "2-way blade block on the cover between the J101 and J301 plug rooms (assumed 29 x 16 x 18)"),
    "inline 15 A battery fuse": (-20.0, 28.0, -171.5, -158.5, "u", 4.0, 19.0, "ATO inline holder (assumed 48 x 13 x 15)"),
    "sensor breakout (BME688 + SHTC3)": (-48.0, -28.0, -163.0, -140.0, "u", 3.5, 12.0, "20 x 25 on 2 x M2, by the vent; Qwiic from J504"),
    # rev 5: the harness from the board's front plugs (J401 Witty Pi out, J501 Pi link) back to the Pi stack. The brick
    # fills the plan between the board and the Pi, so the leads run along each side under the brick's ends (between the
    # plate and the rail band), then rise beside the Pi behind the brick. Reserved so nothing is put in their way.
    "harness channel R": (51.0, 64.0, -129.0, -55.0, "u", 3.5, 22.0, "J401 Witty Pi lead + spare, 13 x 18 channel"),
    "harness channel L": (-64.0, -51.0, -129.0, -55.0, "u", 3.5, 22.0, "J501 Pi link (GH 12) + Qwiic, 13 x 18 channel"),
    "harness riser R": (55.0, 64.0, -140.0, -129.0, "u", 3.5, 74.0, "rises behind the brick to the Pi stack (to h 12, under the adapter-screw boss at (60, -140))"),
    "harness riser L": (-64.0, -51.0, -140.0, -129.0, "u", 3.5, 74.0, "rises behind the brick to the Pi stack (to h 12, under the adapter-screw boss at (-60, -140))"),
    # PCB session (3 Nov): the front plugs' leads reach the side channels across the plate's front corners
    "harness link R": (38.5, 51.0, -61.5, -55.0, "u", 6.5, 22.0, "front plug room to channel R, over the heat plate"),
    "harness link L": (-51.0, -38.5, -61.5, -55.0, "u", 6.5, 22.0, "front plug room to channel L, over the heat plate"),
}

# ---------------- screws ----------------
BOSSES_ADAPTER = [(sx * x, y) for sx in (1, -1) for x, y in ((51.5, -38.0), (60.0, -140.0))]
COVER_SCREWS = ([(sx * 47.4, -20.0) for sx in (1, -1)] + [(sx * 61.9, -48.0) for sx in (1, -1)]
                + [(sx * (A_X - 6.6), -135.0) for sx in (1, -1)]          # r 3.5 into the rail band, behind the brick
                + [(sx * (HOUSE_X0 + 4.5), Y_TAIL + 5.0) for sx in (1, -1)])    # tail pair in the pocket housings' walls

# ---------------- ports (rear face, below the Pi) ----------------
# rev 9 (3 Nov): on the kickstand A stands on its rear edge, so the rear face looks down at the table. At u 15 the gland
# nuts touched the table at 35 deg and no cable fitted. The ports now sit at u 33, as high as the Pi stack allows inside
# (nut zone u 24.5..41.5, Pi from u 42), and each port carries an OUTSIDE keep-out: what sticks out of it in use, as
# (radius, length) segments out from the rear face (sizes ASSUMED, typical parts; measure on arrival):
#   vent/gland dome 9.5 x 12; the PV cable 4 mm radius straight for 10 mm before it bends sideways (solar cable, MC4 pigtail);
#   RP-SMA: a swivel antenna's base 5 x 25 (the antenna itself folds up along the face); switch cap 9.5 x 6;
#   USB-C: dust cap 8 x 6, then a RIGHT-ANGLE USB-C plug 6 x 16 (a straight plug does not fit on the stand).
PORT_U = 33.0
PORT_TABLE_GAP = 3.0                    # least gap from any outside keep-out to the table
PORTS = [dict(name=n, x=x, u=PORT_U, hole_r=r, nut_r=nr, body_len=bl, out=o) for n, x, r, nr, bl, o in (
    ("breather vent M12", -31.0, 6.0, 8.5, 8.0, ((9.5, 12.0),)),
    ("PV gland M12", -14.0, 6.0, 8.5, 12.0, ((9.5, 12.0), (4.0, 10.0))),
    ("RP-SMA bulkhead (camera WiFi)", 0.0, 3.3, 4.5, 15.0, ((5.0, 25.0),)),
    ("power switch 12 mm IP67 LED", 14.0, 6.0, 8.5, 18.0, ((9.5, 6.0),)),
    ("AudioMoth USB-C 12 mm", 31.0, 6.0, 8.5, 18.0, ((8.0, 6.0), (6.0, 16.0))))]


def port_table_gap(pt, theta):
    """Least height (mm) of a port's outside keep-out above the table with the unit on its kickstand at theta (deg):
    the table runs through A's rear edge; a point s out from the rear face and w toward the cover from the port axis sits
    (u - w) cos(th) - s sin(th) above it."""
    th = math.radians(theta)
    gap, s0 = 1e9, 0.0
    for r, ln in pt["out"]:
        gap = min(gap, (pt["u"] - r) * math.cos(th) - (s0 + ln) * math.sin(th))
        s0 += ln
    return gap


def cable_max_tilt():
    """Steepest stand angle (deg) at which every port's keep-out stays PORT_TABLE_GAP above the table."""
    lo, hi = 1.0, 89.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if min(port_table_gap(pt, mid) for pt in PORTS) >= PORT_TABLE_GAP:
            lo = mid
        else:
            hi = mid
    return round(lo, 1)


CABLE_MAX_TILT = cable_max_tilt()
# Starlink DC + Ethernet: v41 well cover (M12 + M16 glands) closes the well in A's tip, unchanged

# ---------------- kickstand: back panel on friction hinges (rev 8, 3 Nov: Adi wants it sleek, like the Switch 2) -------
# A thin printed panel the shape of A's back lies on the cover (its top 6.5 mm out from the cover) and is A's back face when
# folded. It hangs from two bought constant-torque hinges (Southco E6-10-220-50, 2.3 N m each, hold any angle) whose body
# leaves sit on a printed hinge bar across A's tip end, flush with the panel's top. The bar is held by the four existing
# front cover screws (+-47.4, -20) and (+-61.9, -48) as M3 x 12 button heads. Opened, the panel's tail edge and A's tail edge
# stand on the table at any dish angle from about 20 to 55 deg; the audit checks 20, 35 and 50. Hinge envelope: medium E6
# from Southco's catalogue (40 along the pin, leaf holes 5.2 at 28 apart); the leaf drawing is UNVERIFIED: measure the part.
# Frame: n = h - D (out from the cover); panel angle phi from +y toward +n; panel u from the hinge axis, v across.
PROP_TILT = 35.0                        # dish face to the ground in the assembly / ground STEP
KICK_TILTS = (20.0, 35.0, 40.0)         # settings the audit checks; with cables in the rear ports the limit is CABLE_MAX_TILT (about 44)
STAND = dict(hinge=(-60.0, 7.5),        # hinge axis (y, n): the leaves lie in the plane n 7.5 when the panel is folded
             t=6.0, n0=0.5,             # panel thickness and its gap above the cover when folded (n 0.5..6.5)
             panel_y=(-191.5, -66.0),   # panel from the tail (inset 1) to 6 mm behind the axis
             bar_y=(-54.0, -12.0), bar_t=6.5,
             gap=1.0, chamfer=1.0, edge_r=3.0,
             hw=dict(x=(18.0, 58.0), barrel_r=5.0, leaf_w=19.0, leaf_t=2.0, hole_r=2.6, holes_dx=14.0, holes_du=12.7,
                        torque=2.3, part="Southco E6-10-220-50 constant-torque hinge (medium, symmetric 2.3 N m, max static load 155 N)"),
             insert=dict(r=2.8, depth=4.0, name="M4 x 4 short brass heat-set insert (hole 5.6)"),
             bar_screws=((47.4, -20.0), (61.9, -48.0)),
             fasteners="2 x E6-10-220-50 hinges; 8 x M4 x 8 button heads + washers into 8 M4 x 4 inserts (4 in the bar, 4 in the "
                       "panel); 4 x M3 x 12 ISO 7380 button heads through the bar into the cover's front inserts")


def stand_pt(phi, u, v=0.0):
    """(y, n) of panel point (u along the panel from the axis, v across: e_v = (-sin phi, cos phi)) at angle phi."""
    p = math.radians(phi)
    py, pn = STAND["hinge"]
    return (py + u * math.cos(p) - v * math.sin(p), pn + u * math.sin(p) + v * math.cos(p))


# folded (phi 180): e_v = (0, -1), so the panel n0..n0+t sits at v = pn - n; its mid-plane is at v_mid
STAND["v_mid"] = STAND["hinge"][1] - (STAND["n0"] + STAND["t"] / 2)
STAND["reach"] = STAND["hinge"][0] - STAND["panel_y"][0] - STAND["edge_r"]       # axis to the centre of the rounded tail edge


def stand_phi(theta):
    """Panel angle at which its rounded tail edge (radius edge_r about (reach, v_mid)) touches the ground line through A's
    tail edge at dish angle theta (deg): bisection on the edge centre's height above the ground."""
    th = math.radians(theta)
    k = STAND

    def height(phi):
        y, n = stand_pt(phi, k["reach"], k["v_mid"])
        return (y - Y_TAIL) * math.sin(th) - n * math.cos(th) - k["edge_r"]
    lo, hi = 1.0, 179.0                 # height falls as the panel opens (phi from 180 toward 0)
    for _ in range(80):
        mid = (lo + hi) / 2
        if height(mid) > 0:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 6)


STAND["phi"] = {t: stand_phi(t) for t in KICK_TILTS}
STAND["phi_folded"] = 180.0

MASS = dict(dish=1100.0, brick=BRICK["mass_g"], pi=PI["mass_g"], pcb=90.0, harness=160.0, powerpole=12.0)

SLIDE = (0.0, 1.0, 0.0)
N_UP = (0.0, 0.0, -1.0)


def sn_point(x, s, n):
    return (x, Y_TAIL + s, D - n)


def ground_h(y, tilt=None):
    """Ground plane under the propped system, in the h frame (through A's tail edge, tilt (PROP_TILT) to the underside)."""
    return D + (y - Y_TAIL) * math.tan(math.radians(PROP_TILT if tilt is None else tilt))


def as_dict():
    return {k: v for k, v in globals().items() if k.isupper()}


def summary():
    return (f"A +-{A_X:.1f}, depth h 0..{D}; packs x {A_X + GAP:.1f}..{X_OUT:.1f}, y {Y_TAIL}..{PACK_FRONT}, top h {PACK_TOP_H} "
            f"(ridge {DISH_RIDGE_H}); under A's brick u 0..{U_BRICK:.1f}; Powerpole engagement {PP_B['s'][1] - PP_A['s'][0]:.1f} of "
            f"{PP_OVERLAP:.1f}; {BRICK_WH['field']:.0f} Wh field / {BRICK_WH['proto']:.0f} Wh proto per brick, x 3")


if __name__ == "__main__":
    p = Path(__file__).resolve().parent.parent / "reports" / "dome_layout_p1.json"
    p.write_text(json.dumps(as_dict(), indent=1, default=str))
    print(f"wrote {p}")
    print(summary())
