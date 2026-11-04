"""Dome v52 layout table: adjustable wedge ("kickstand") under the Starlink Mini with three B packs. Single source of truth.

Architecture (accepted 29 Oct 2026; concept scripts/concept_v52.py, side packs with the narrowed mount):
  * A (the dome) latches into the Mini's kickstand recess. Its TIP (y -60..-2) is the full v41 interface: rails under
    the flank lips, nose blocks under the port roof, divot latch; below y -60 A narrows to a SPINE (|x| <= 56) so
    the side packs can use the rest of the recess. A RIM HOOK on A's tail strip hooks over the dish's bottom-edge face
    to replace the rail retention lost there. The v41 adapter is cut to A's footprint (new screw positions).
  * A's underside is a plane at BASE_ANGLE to the dish: A is a wedge 48 mm deep at the dish centre and 82 mm at the
    dish's bottom edge. A's own 8 cells sit in a 26 mm TAIL STRIP behind the dish's bottom edge (full width).
  * B1 / B2 (side packs, mirror): x 57..127 beside the spine and over the flanks beside the tip; 8 cells each.
    Docking: push up into place, slide 3 mm inward to mate the side connector, push-button latch.
  * B3: a 26 mm strip behind A's strip; slides on along +y; 8 cells.
  * Kick-leg (4 mm 6061 plate, laser cut) hinged on A's underside cover, folds flush into a 4.5 mm pocket; serrated
    hinge faces clamped by two thumb knobs set the tilt.
  * Cells: LiFePO4 21700, 8 per pack (4S2P, 99 Wh), regular rows and layers (printed holders).

Frames: dish frame (CLAUDE.md 4); A is built in the h frame (h = -9.5 - z) like v41.
"""
import json
import math
from pathlib import Path

# ---------------- wedge ----------------
Y_THIN, Y_THICK = -2.0, -149.5
Z_TOP = -6.6
D_THIN, D_THICK = 62.0, 96.0           # rev 3 (30 Oct): +14 over rev 1, for the Pi stack (36) and the 99 Wh brick (85 deep)
BASE_ANGLE = math.degrees(math.atan2(D_THICK - D_THIN, Y_THIN - Y_THICK))


def z_under(y):
    """Wedge underside z (dish frame) at y; continues behind the dish for the tail strips."""
    return Z_TOP - (D_THIN + (Y_THIN - y) * (D_THICK - D_THIN) / (Y_THIN - Y_THICK))


def h_under(y):
    return -9.5 - z_under(y)


# ---------------- footprints (dish frame x, y) ----------------
Y_SPLIT = -60.0                        # A is the full v41 outline for y > Y_SPLIT, the spine below
A_X = 56.0                             # spine half-width
GAP = 1.0                              # gap between A and a pack
X_OUT = 127.0                          # outer faces of the packs and strips (dish edge at 130)
STRIP = 36.0                           # rev 3: the 99 Wh brick stands on edge in A's strip (front wall, 25, screw bosses)
Y_A_STRIP = (Y_THICK - STRIP, Y_THICK + 0.5)
Y_B3 = (Y_THICK - 2 * STRIP - GAP, Y_THICK - STRIP - GAP)
STRIP_TOP_H = 0.0                      # strip tops level with A's dish-side face (shell prints flat dish side down;
                                       # the release key's handle rides over the strip)
R_V = 6.0                              # vertical corner radius

# ---------------- A shell ----------------
WALL, TOP_FLOOR, COVER_T = 2.0, 2.0, 3.0
GROOVE = dict(inset=0.7, width=1.6, depth=1.8)    # cord groove on the shell rim (the underside plane)
TONGUE = dict(inner=1.0, outer=2.0, h=0.6)        # on the cover: 20 % squeeze, 78 % fill with 1.5 cord
COVER_SCREW_PITCH = 55.0
BOSSES_ADAPTER = [(sx * x, y) for sx in (1, -1) for x, y in ((51.5, -38.0), (40.0, -80.0), (40.0, -148.0))]  # tip pair = v41's
TIP_GRAFT_H = 24.0                     # the v41 base (dish-cut, verified) is grafted in for y > Y_SPLIT, h < 24
RIM_HOOK = dict(x=(46.0, 56.0), lip=3.0, cl=0.5, lead=1.5, screw=3.0)   # separate screw-on hooks over the dish face edge
KEY_PATH = dict(x=45.0, depth=3.6)     # channel in the strip top so the release key handle slides over it

# ---------------- cells ----------------
CELL = dict(d=21.2, l=70.2, name="LiFePO4 21700, about 4.0 Ah / 12.8 Wh (assumed)")
SLOT, SLOTL, LAYER = 22.2, 71.3, 22.6       # slot = cell + printed holder

# ---------------- cover thickening, heat insert ----------------
POCKET_FLOOR = 2.0                     # cover floor under the leg pocket: the cover is thickened inward to pocket + 2
THICK_ZONE = dict(x=48.5, y=(-146.0, -27.0))       # footprint of the inward thickening (pocket + margin)
HEAT_INSERT = dict(land=dict(x=45.0, y=(-143.5, -81.0), z=(4.0, 6.0)),    # through the cover window; outer face on the folded leg
                   flange=dict(x=46.5, y=(-145.0, -78.0), z=(6.0, 7.0)),  # 1 mm lip in a rabbet in the thickened cover, MS polymer
                   boss=dict(r=3.0, z=(7.0, 8.5)),                        # 4 machined bosses at the PCB standoffs, M3 tapped
                   pad=1.5,
                   # 1.5 mm pockets in the plate top under the THT connector strips (PCB request 29 Oct): 3 mm of air
                   # under the leads. Kept 1 mm inside the land so the lip's bond line stays whole; islands r 4 round
                   # the bosses. Board frame (x = 47 - dish x, y = dish y + 146): rear x 5..89, y 5..11; front y 56..64
                   pockets=[dict(x=(-42.0, 42.0), y=(-141.0, -135.0)), dict(x=(-42.0, 42.0), y=(-90.0, -82.0)),
                            dict(x=(17.0, 35.0), y=(-142.5, -132.0))],   # + J101 (board x 12..30, y 3.5..14), 30 Oct
                   pocket_depth=1.5, island_r=4.0,                                               # insulating gap pad: converters straight onto the plate top
                   material="6061-T6, black anodised, 3 mm plate (4.0..7.0 from the underside) + 1.5 bosses",
                   status="agreed with the PCB project 29 Oct (converters at board x 10..85, y 12..56); pedestal dropped "
                          "29 Oct so the board stays low under the Pi")
# z values: mm inward from A's underside plane. Board bottom on the bosses = 8.5 from the underside:
PCB_BASE = HEAT_INSERT["boss"]["z"][1] - COVER_T   # 5.5 above the plain cover's inner face (v52 first issue: 4.0)
PI_POSTS = 2.0

# ---------------- A interior (dish frame x/y; heights measured from the cover's inner face) ----------------
PCB = dict(x=(-47.0, 47.0), y=(-146.0, -80.0), h=PCB_BASE + 1.6 + 14.0,
           status="PCB envelope: one piece, all parts top side <= 14 mm, board on 4 x 4 mm standoffs on the aluminium "
                  "heat insert; converters on a 1.5 mm insulating pad to its pedestal")
PCB_STANDOFFS = [(-42.0, -141.0), (42.0, -141.0), (-42.0, -85.0), (42.0, -85.0)]
PI = dict(x=(-48.0, 40.0), y=(-143.5, -87.5), t=36.0, plug_room=(40.0, 54.0),
          status="Pi 5 + Pimoroni NVMe Base + Witty Pi 5 HAT+, 88 x 56 x 36 envelope hung from A's top floor: Pi 5 "
                 "85 x 56 (ports overhang ~2.5, official drawing); NVMe Base 87.5 x 56 on 7 mm standoffs (Pimoroni kit); "
                 "Witty Pi 5 HAT+ 65 x 56 x 19 on M2.5 x 11 standoffs (UUGear manual); stack 1.5 + 1.6 + 7 + 1.6 + 11 + "
                 "1.6 + 10 = 34.3, rounded to 36 (assumed until measured). Plug room 14 mm: right-angle RJ45 and USB-A")
FUSE = dict(x=(68.0, 90.0), y=(-174.0, -152.0), h=(30.0, 90.0),
            status="3-way blade fuse block standing in A's strip beside the brick (assumed 60 x 22 x 22)")
# A's battery (rev 3, 30 Oct; Adi: "it needs to house one 99 Wh battery"): a bought 99 Wh pack, 142 x 85 x 25 with its
# BMS inside, standing on edge across A's tail strip (142 along x, 25 along y, 85 deep), on 1 mm EPDM foam, held by
# printed corner stops. Pushed to -x so the battery lead, J101's plug and the harness pass beside it at x 19..40.
BRICK = dict(x=(-124.5, 17.5), y=(-176.0, -151.0), h=(3.0, 88.0), mass_g=760.0,
             status="99 Wh LiFePO4 4S pack, 142 x 85 x 25 with BMS (target size from v42; buy one and measure)")
HARNESS = dict(x=(19.0, 40.0), y=(-176.0, -146.0), h=(30.0, 92.0),
               status="J101 (PCB battery connector) plug, the brick's lead and the harness into the strip")

# ---------------- ports (on the two end faces of A's tail strip) ----------------
PORTS = [  # side: -1 left end (x = -X_OUT), +1 right end; y along the strip; h = height above the strip underside
    # rev 3: all on the right end (the brick fills the left end of the strip)
    dict(name="power switch 12 mm IP67 LED", side=1, y=-167.25, h=18.0, hole_r=6.0, body_len=18.0),
    dict(name="PV gland M12", side=1, y=-167.25, h=34.0, hole_r=6.0, body_len=12.0),
    dict(name="breather vent M12", side=1, y=-167.25, h=50.0, hole_r=6.0, body_len=8.0),
    dict(name="AudioMoth USB-C 12 mm", side=1, y=-167.25, h=66.0, hole_r=6.0, body_len=18.0),
    dict(name="RP-SMA bulkhead (camera WiFi)", side=1, y=-167.25, h=80.0, hole_r=3.3, body_len=15.0),
]

# ---------------- B packs ----------------
PACK_WALL, PACK_FLOOR, PACK_BOND = 1.6, 1.6, 0.2
SIDE_DOCK = dict(slide=2.0, drop=4.0)            # docking path: up from 4 mm below, then 2 mm inward (the plug face
                                                 # stands 1.5 proud, so 2 mm clears it during the push-up)
SIDE_CONN = dict(y=-67.2, h=30.0)                # side connector centre: in the thin row, where the inner cell column is empty
SIDE_LATCH_Y = -103.0                            # side-pack latch notch in the spine wall
B3_CONN = dict(x=0.0, h=34.0)                    # B3 connector centre (x; height above its underside); behind the brick

# ---------------- kick-leg ----------------
LEG = dict(hinge_y=-30.0, l=108.0, w=90.0, t=4.0, pocket=4.5, pocket_x=46.5, phi_max=100.0,
           tongue=(8.0, 23.5),                 # |x| range of the two tongues (clear of the knuckle with the play)
           material="6061-T6 aluminium plate, 4 mm, laser cut")
FOOT = dict(end=5.0, over=10.0, lip=2.0, stake_r=3.25, stake_x=30.0,
            material="TPU 95A, printed; slips over the leg end; two 6.5 mm holes for tent stakes")
# Positive-lock hinge (rev 2, 30 Oct): a dog clutch, not a detent. A central knuckle (6061, machined) is bolted into the
# cover blister; the leg's two barrel halves (6061, machined, bolted to the leg's tongues) turn on an M6 x 60 A4 cap
# screw threaded into the knuckle. The left barrel half and the knuckle's left face carry 36 square dog teeth (10 deg
# leg steps). A knurled thumbwheel (M6, 30 mm) on the screw's left end, reached from under the stand, pushes the leg
# 1.5 mm right into the teeth; backed off two turns, a wave spring in the knuckle pushes it out, the leg turns, retighten.
HINGE = dict(r=14.0, ring=(10.0, 14.0), teeth=36, tooth_h=1.0, knuckle_x=(-4.5, 6.0), barrel_l=(-24.0, -4.5),
             barrel_r=(7.5, 24.0), wheel=dict(r=13.5, x=(-32.0, -24.0)), screw_d=6.0, head=dict(r=5.0, x=(24.5, 30.5)),
             knuckle_screw_y=11.0, play=1.5)


def as_dict():
    return {k: v for k, v in globals().items() if k.isupper()}


if __name__ == "__main__":
    p = Path(__file__).resolve().parent.parent / "reports" / "dome_layout_v52.json"
    p.write_text(json.dumps(as_dict(), indent=1, default=str))
    print(f"wrote {p}; base angle {BASE_ANGLE:.2f} deg; h_under thin {h_under(Y_THIN):.1f} thick {h_under(Y_THICK):.1f}; "
          f"A strip y {Y_A_STRIP}; B3 y {Y_B3}")
