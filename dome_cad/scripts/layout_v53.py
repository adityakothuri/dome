"""Dome v53 layout table: v52's adjustable wedge with A sized for its real contents and two side packs that slide on
from behind. Single source of truth (writes reports/dome_layout_v53.json).

What changed from v52 / concept_v53, and why (1 Nov 2026):
  * Cells: LiFePO4 26650, 4.0 Ah (BatterySpace LFP-26650-4000: 26.2 x 65.5, 95 g, 12 A). No real LiFePO4 21700 reaches
    4 Ah (about 3.0 Ah tops), so 8 x 21700 would be 77 Wh, not 99. 8 x 26650 in 4S2P = 102 Wh per pack. Adi chose this.
  * Every pack (A's own and both B packs) is the same 8-cell block in a printed holder: 2 cells end to end x 2 side by
    side x 2 layers, 136 x 56.4 x 56.4, with a 4S BMS (65 x 35 x 10, vendor size) beside it.
  * A is 141 wide (+-70.5): A's block lies across A's tail (136 + 0.5 each side + 2 mm walls). That leaves 58.2 for
    each side pack (2 columns of 26650 need 54.4 + walls), so A + 2 packs + 2 gaps = 260.4, flush with the dish (260).
    concept_v53 had A +-78 and 48 mm packs, which hold only one column of 26650.
  * Side packs slide on from behind along a dovetail rail (lip on the pack, groove in A's side wall) and finish with a
    connector block on the pack's rear end entering a pocket in A's rear corner: the 4-pin magnetic pogo plug on the
    block's front face meets the socket on the pocket's end face head-on (faces normal to the slide), so the pins never
    wipe sideways. B3 is dropped (A + 2 side packs = 3 x 102 Wh, as before).
  * PCB 94 x 66 final (dome_a_board, 1 Nov): 14 mm top side, nothing under, rear plugs (J101, J301) exit -y with
    30 mm room, front plugs (J401, J504, J501, J502) +y with 20 mm. Pi 5 + NVMe Base + Witty Pi 5 HAT+ 90 x 62 x 40.
  * Kick-leg, dog-clutch hinge, heat insert and cover as v52 rev 3; the rim hooks are dropped (A keeps the v41 rails
    to y -51, as v41 did).
  * Rev 2 (1 Nov, Adi: "more simple and easily manufacturable look"): every outer face is a plane. A's top is one flat
    face (h 0) from tip to tail (rev 1 stepped up 2.9 mm behind the dish edge, which needed a support bed). Each side
    pack's top is one plane, level across x, rising from h 13.3 at the front to h 0 at the tail, flush with A's top at
    the rear face (rev 1 followed the dish: a freeform cut swept along the slide path, printed on supports). The plane
    was fitted (linear program) under the dish's flank ridge as rev 1 cut it (>= 0.6 clearance at every slide step, plus
    0.3) and over the cells and BMS (wall + 0.3 + 1.6 to spare); the nearest dish point is the flank lip over the pack's
    inner front corner. The pack backs away from the plane as it slides off (the slide drops 13 deg, the plane 5).

Frames: dish frame (CLAUDE.md 4); A is built in the h frame (h = -9.5 - z). Heights in this table are either
  'u': mm up from A's underside plane (the outer face of the cover), measured square to y (as the v52 zones), or
  't': mm down from A's top face (h = t).
"""
import json
import math
from pathlib import Path

# ---------------- wedge (v52 rev 3) ----------------
Y_THIN, Y_THICK = -2.0, -149.5
Z_TOP = -6.6
D_THIN, D_THICK = 62.0, 96.0
BASE_ANGLE = math.degrees(math.atan2(D_THICK - D_THIN, Y_THIN - Y_THICK))


def z_under(y):
    """Wedge underside z (dish frame) at y; continues behind the dish."""
    return Z_TOP - (D_THIN + (Y_THIN - y) * (D_THICK - D_THIN) / (Y_THIN - Y_THICK))


def h_under(y):
    return -9.5 - z_under(y)


def h_of(y, u):
    """h of a point u mm up from the underside at y."""
    return h_under(y) - u


# ---------------- cells and the 8-cell block ----------------
CELL = dict(d=26.2, l=65.5, mass_g=95.0, name="LiFePO4 26650 4.0 Ah 3.2 V (BatterySpace LFP-26650-4000, 12 A, 95 g)")
SLOT, SLOTL = 27.2, 66.5                # cell + printed holder, per cell
ROW_GAP = 1.0                           # between the two cells in series end to end (nickel strip + holder rib)
BLOCK = dict(l=2 * SLOTL + ROW_GAP + 2.0, w=2 * SLOT + 2.0, t=2 * SLOT + 2.0)   # 136 x 56.4 x 56.4 with holder walls
BMS = dict(l=65.0, w=35.0, t=10.0, mass_g=30.0, name="4S LiFePO4 BMS 10-20 A (TDT / Daly class, vendor size)")
PACK_WH = 8 * 3.2 * 4.0

# ---------------- footprints (dish frame x, y) ----------------
WALL, TOP_FLOOR, COVER_T = 2.0, 2.0, 3.0
A_X = BLOCK["l"] / 2 + 0.5 + WALL      # 70.5: A's block lies across the tail
GAP = 1.0                               # A to a side pack
PACK_WALL, PACK_FLOOR, PACK_BOND = 1.6, 1.6, 0.2
X_OUT = A_X + GAP + 2 * SLOT + 0.6 + 2 * PACK_WALL      # side pack outer face (129.7; dish edge at 130)
Y_TAIL = -192.5                         # A's and the packs' rear face (as concept_v53)
TAIL_TOP_H = 0.0                        # A's top is one plane (h 0) to the tail: 2.9 behind the dish's back plane there
Y_STEP = Y_THICK - 0.5                  # A's top steps from the recess (h 0, adapter on top) to the tail top here
R_V = 6.0
_c, _s = math.cos(math.radians(BASE_ANGLE)), math.sin(math.radians(BASE_ANGLE))
# side-pack cells lie parallel to the underside (2 rows along it, 2 layers up from it). Perpendicular heights n of the
# cell axes above the underside: bottom layer floor + bond + 0.5 + r, top layer one slot higher. The stacked rows lean
# back 13 deg against the pack's square end walls, so the pack is longer than the cells by their swing.
CELL_N = [PACK_FLOOR + PACK_BOND + 0.5 + CELL["d"] / 2 + k * SLOT for k in range(2)]
CELL_S0 = (PACK_WALL + 0.3 + (CELL_N[1] + CELL["d"] / 2) * _s) / _c      # along the underside from Y_TAIL
PACK_FRONT = round(Y_TAIL + (CELL_S0 + 2 * SLOTL + ROW_GAP) * _c - (CELL_N[0] - CELL["d"] / 2) * _s + PACK_WALL + 0.3, 1)
PACK_TOP = dict(h_rear=0.0, h_front=13.3)     # side-pack top plane (h at Y_TAIL and PACK_FRONT), level across x
PACK_TOP_ANGLE = math.degrees(math.atan2(PACK_TOP["h_front"] - PACK_TOP["h_rear"], PACK_FRONT - Y_TAIL))   # to the dish


def pack_top_h(y):
    return PACK_TOP["h_rear"] + (y - Y_TAIL) * (PACK_TOP["h_front"] - PACK_TOP["h_rear"]) / (PACK_FRONT - Y_TAIL)


Y_SPLIT = -60.0                         # the v41 base is grafted in for y > Y_SPLIT, h < TIP_GRAFT_H
TIP_GRAFT_H = 24.0

# ---------------- A shell ----------------
GROOVE = dict(inset=0.7, width=1.6, depth=1.8)    # cord groove in the cover rim
TONGUE = dict(inner=1.0, outer=2.0, h=0.6)        # on the shell rim: 20 % squeeze, 78 % fill with 1.5 cord
# adapter screws: v41's tip pair, then two pairs clear of the Pi stack (x -50..52) and A's block (y < -133.9)
BOSSES_ADAPTER = [(sx * x, y) for sx in (1, -1) for x, y in ((51.5, -38.0), (60.0, -80.0), (60.0, -128.0))]
COVER_SCREWS = ([(sx * 47.4, -20.0) for sx in (1, -1)] + [(sx * 61.9, -48.0) for sx in (1, -1)]
                + [(sx * 62.5, y) for sx in (1, -1) for y in (-85.0, -150.0)]       # r 3.5 into the 5 mm rail wall by 0.5
                + [(x, Y_TAIL + 5.0) for x in (-44.0, 0.0, 44.0)])

# ---------------- side-pack rail and connector ----------------
# Dovetail: lip on the pack's inner face, groove in A's side wall (wall thickened inward to 5 mm along it). 45 deg
# flanks: both print without support, and a load pulling the pack off the dish wedges it against A, not away.
RAIL = dict(u=12.0, root=4.0, reach=4.0, cl=0.4, lip_y1=-54.0, groove_y1=-52.0, wall=5.0, band=(3.0, 22.0), y_wall=-51.5)
# The pack slides along A's underside plane (13 deg to the dish), not along the dish: the rail can then run parallel to
# the underside at one height, and the pack's top drops away from the dish as it slides back. Positions along the slide
# are s (mm along the underside from the rear face, at its foot) and n (mm square to the underside).
# Connector block on the pack's rear end, inside the pocket in A's rear corner at the end of the slide. Its front face
# is square to the slide. Plug (8 x 20 placeholder, rim 1.0 / face 1.5 proud) on that face; socket at the floor of a
# 1.5 mm pocket in the pocket's end face. The block bottoms on that face, so docked faces meet head-on.
# x: inboard of the dovetail groove (groove bottom at A_X - 3.4, socket sleeve to CONN x + 7). The block is 26 long so
# the latch tooth (s 9..13) sits inside A's pocket and its arm runs free from the block's rear face to s 18.
CONN_BLOCK = dict(x=(A_X - 17.5, A_X + GAP), s=(0.0, 26.0), n=(6.4, 33.6), cl=0.4, wall=2.0, wall_x=3.1)
CONN = dict(x=A_X - 11.0, n=20.0, s_face=26.0)            # connector centre; a = 8 mm along x, b = 20 mm along n
LATCH = dict(arm=(9.0, 18.0), t=1.4, tooth=1.2, w=8.0, note="flexure on the block's inner face, tooth into a notch "
             "in the pocket's inner wall; press it through the rear face slot to release")

# ---------------- cover thickening, heat insert, PCB (v52 rev 3, PCB moved 4 mm toward the tip) ----------------
POCKET_FLOOR = 2.0
THICK_ZONE = dict(x=48.5, y=(-146.0, -27.0))
PCB_Y0 = -142.0                         # board rear edge (KiCad y 0); board y = dish y - PCB_Y0, board x = 47 - dish x
HEAT_INSERT = dict(land=dict(x=45.0, y=(PCB_Y0 + 2.5, PCB_Y0 + 65.0), z=(4.0, 6.0)),
                   flange=dict(x=46.5, y=(PCB_Y0 + 1.0, PCB_Y0 + 68.0), z=(6.0, 7.0)),
                   boss=dict(r=3.0, z=(7.0, 8.5)), pad=1.5,
                   pockets=[dict(x=(-42.0, 42.0), y=(PCB_Y0 + 5.0, PCB_Y0 + 11.0)),
                            dict(x=(-42.0, 42.0), y=(PCB_Y0 + 56.0, PCB_Y0 + 64.0)),
                            dict(x=(17.0, 35.5), y=(PCB_Y0 + 2.0, PCB_Y0 + 14.0))],     # J101 local pocket (option A)
                   pocket_depth=1.5, island_r=4.0,
                   material="6061-T6, black anodised, 3 mm plate + 1.5 bosses",
                   status="as v52, agreed with the PCB project; gap pad board x 2.5..91.5, y 11..57")
PCB_BASE = HEAT_INSERT["boss"]["z"][1]  # board bottom 8.5 up from the underside
PCB = dict(x=(-47.0, 47.0), y=(PCB_Y0, PCB_Y0 + 66.0), u=(PCB_BASE, PCB_BASE + 1.6 + 14.0),
           status="94 x 66 x 1.6, 4 layers, final (dome_a_board placement 1 Nov); 14 mm top side, tallest C418 11.9")
PCB_TAB = dict(x=(17.0, 37.0), y=(PCB_Y0 - 5.0, PCB_Y0), u=(PCB_BASE, PCB_BASE + 1.6 + 14.0),
               status="board's optional 20 x 5 tab at board x 10..30 (option A): taken")
PCB_STANDOFFS = [(47.0 - bx, PCB_Y0 + by) for bx, by in ((5, 5), (89, 5), (5, 61), (89, 61))]
PI_POSTS = 2.0
PI = dict(x=(-50.0, 38.0), y=(-132.5, -70.5), t=(TOP_FLOOR + PI_POSTS, TOP_FLOOR + PI_POSTS + 40.0), plug=(38.0, 52.0),
          mass_g=200.0,
          status="Pi 5 85 x 56 (+3 RJ45, official drawing) on Pimoroni NVMe Base (7 mm standoffs, 2280 SSD between) + Witty "
                 "Pi 5 HAT+ 65 x 56 x 19 on 11 mm standoffs (UUGear manual): stack 31-33, envelope 90 x 62 x 40 incl. a "
                 "<= 8 mm passive heatsink (the 13.7 mm Active Cooler hits the HAT). Plug room 14: right-angle RJ45 / USB-A")

# ---------------- A interior zones ('u' up from the underside or 't' down from the top face) ----------------
A_BLOCK = dict(x=(-BLOCK["l"] / 2, BLOCK["l"] / 2), y=(-190.3, -190.3 + BLOCK["w"]), t=(TOP_FLOOR, TOP_FLOOR + BLOCK["t"]), chamfer=2.9,
               status="A's 8 cells in their printed holder (vertical corners chamfered 2.9, clear of the cell ends and the wall fillets), "
                      "top against the top floor, on printed stops + VHB")
ZONES = {   # name: (x0, x1, y0, y1, ref, d0, d1, status)
    "A 8-cell block": (*A_BLOCK["x"], *A_BLOCK["y"], "t", *A_BLOCK["t"], A_BLOCK["status"]),
    "A BMS": (-32.0, 33.0, -190.0, -156.0, "t", A_BLOCK["t"][1], A_BLOCK["t"][1] + BMS["t"],
              "flat under the rear half of A's block, clear above the PCB's rear plugs"),
    "Pi stack": (*PI["x"], *PI["y"], "t", *PI["t"], PI["status"]),
    "Pi plug room": (*PI["plug"], *PI["y"], "t", *PI["t"], "right-angle RJ45, USB-A (AudioMoth), USB-C power"),
    "PCB + 14 mm parts": (*PCB["x"], *PCB["y"], "u", *PCB["u"], PCB["status"]),
    "PCB tab (option A)": (*PCB_TAB["x"], *PCB_TAB["y"], "u", *PCB_TAB["u"], PCB_TAB["status"]),
    "J101 plug room (battery A + B-bus)": (17.0, 38.0, PCB_Y0 - 30.0, PCB_Y0 - 5.0, "u", PCB_BASE, 26.0,
                                           "Mini-Fit Jr 2x4 RA at board x 10-29; receptacle + crimps + 8 x 18 AWG, 25-30 mm"),
    "J301 plug room (PV)": (-26.0, -15.0, PCB_Y0 - 30.0, PCB_Y0, "u", PCB_BASE, 26.0, "VH 2-pin RA at board x 63-72"),
    "front plug room (J401, J504, J501, J502)": (-38.5, 38.5, PCB_Y0 + 66.0, PCB_Y0 + 86.0, "u", PCB_BASE, 28.0,
                                                 "board x 9.4-84.5 at the y66 edge, 20 mm"),
    "B-bus fuse block (2 x 10 A)": (48.0, 64.0, -140.0, -100.0, "u", 7.0, 30.0, "2-way blade block, one per side pack (assumed)"),
    "inline 15 A battery fuse": (-64.0, -50.0, -140.0, -90.0, "u", 7.0, 22.0, "in the J101 harness (assumed holder 50 x 14 x 15)"),
    "sensor breakout (BME688 + SHTC3)": (-46.0, -26.0, -172.0, -147.0, "u", 3.5, 12.0, "20 x 25 on 2 x M2, Qwiic from J504, by the vent"),
}

# ---------------- ports (rear face, y = Y_TAIL) ----------------
PORTS = [dict(name=n, x=x, u=22.0, hole_r=r, body_len=bl) for n, x, r, bl in (
    ("breather vent M12", -36.0, 6.0, 8.0), ("PV gland M12", -18.0, 6.0, 12.0), ("power switch 12 mm IP67 LED", 0.0, 6.0, 18.0),
    ("AudioMoth USB-C 12 mm", 18.0, 6.0, 18.0), ("RP-SMA bulkhead (camera WiFi)", 36.0, 3.3, 15.0))]

# ---------------- side pack contents ----------------
PACK_BMS = dict(x=(X_OUT - PACK_WALL - BMS["w"] - 2.0, X_OUT - PACK_WALL - 2.0), y=(Y_TAIL + 4.0, Y_TAIL + 4.0 + BMS["l"]),
                status="above the rear cell row, on the dish side, where the wedge is deep")

# ---------------- kick-leg and hinge (v52 rev 3) ----------------
LEG = dict(hinge_y=-30.0, l=108.0, w=90.0, t=4.0, pocket=4.5, pocket_x=46.5, phi_max=100.0, tongue=(8.0, 23.5),
           material="6061-T6 aluminium plate, 4 mm, laser cut")
FOOT = dict(end=5.0, over=10.0, lip=2.0, stake_r=3.25, stake_x=30.0,
            material="TPU 95A, printed; slips over the leg end; two 6.5 mm holes for tent stakes")
HINGE = dict(r=14.0, ring=(10.0, 14.0), teeth=36, tooth_h=1.0, knuckle_x=(-4.5, 6.0), barrel_l=(-24.0, -4.5),
             barrel_r=(7.5, 24.0), wheel=dict(r=13.5, x=(-32.0, -24.0)), screw_d=6.0, head=dict(r=5.0, x=(24.5, 30.5)),
             knuckle_screw_y=11.0, play=1.5)

# ---------------- masses for the stability sweep (assumed unless noted) ----------------
MASS = dict(dish=1100.0, cell=CELL["mass_g"], bms=BMS["mass_g"], holder=60.0, pi=PI["mass_g"], pcb=90.0, harness=160.0)


SLIDE = (0.0, math.cos(math.radians(BASE_ANGLE)), -math.sin(math.radians(BASE_ANGLE)))   # forward, h frame (x, y, h)
N_UP = (0.0, -math.sin(math.radians(BASE_ANGLE)), -math.cos(math.radians(BASE_ANGLE)))   # square to the underside, toward the dish


def sn_point(x, s, n):
    """h-frame point at x, s along the underside from the rear face's foot, n square to the underside."""
    return (x, Y_TAIL + s * SLIDE[1] + n * N_UP[1], h_under(Y_TAIL) + s * SLIDE[2] + n * N_UP[2])


def as_dict():
    return {k: v for k, v in globals().items() if k.isupper()}


def summary():
    s = [f"base angle {BASE_ANGLE:.2f} deg; A +-{A_X:.1f} (141 wide), side packs x {A_X + GAP:.1f}..{X_OUT:.1f} "
         f"({X_OUT - A_X - GAP:.1f} wide), y {Y_TAIL}..{PACK_FRONT}; block {BLOCK['l']:.0f} x {BLOCK['w']:.1f} x {BLOCK['t']:.1f}; "
         f"{PACK_WH:.0f} Wh per pack, {3 * PACK_WH:.0f} Wh total"]
    for y in (Y_THIN, -71.0, PCB_Y0, A_BLOCK["y"][1], -172.5, Y_TAIL):
        s.append(f"  y {y:7.1f}: underside h {h_under(y):5.1f} (u to the top face {h_under(y) - (TAIL_TOP_H if y < Y_STEP else 0):.1f})")
    return "\n".join(s)


if __name__ == "__main__":
    p = Path(__file__).resolve().parent.parent / "reports" / "dome_layout_v53.json"
    p.write_text(json.dumps(as_dict(), indent=1, default=str))
    print(f"wrote {p}")
    print(summary())
