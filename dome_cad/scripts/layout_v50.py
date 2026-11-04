"""Dome v50 layout table: hinged battery base ("kickstand"), tilt frame on the Starlink Mini, angle prop, B cassettes.

Architecture (chosen 29 Oct 2026):
  * BASE: a flat sealed slab, footprint close to the dish's, lying on the ground. It holds every battery and all the
    electronics in one layer, so the centre of mass is as low as it can be. MJF PA12 in one piece; FDM split option.
  * TILT FRAME: the v41 dish interface (side rails under the flank lips, nose blocks, latch adapter with release key),
    cut down to a 24 mm open-backed frame, hinged to the base along the dish's bottom edge.
  * PROP: pivots on the base lid; its top slider rides in a captive toothed rack inside the frame and is clamped by
    a thumb knob. Any angle 0..40 deg (teeth 2 mm), scale engraved. Folds flat inside the frame.
  * B PACKS: three sealed cassettes (one 142 x 85 x 25 brick each) slide into bays in the base's left side and plug
    in at the bay end; a push-button flexure latch holds each one. Run 0..3 B packs.

Frames
  dish frame: as CLAUDE.md 4 (x across, +y to the dish top edge, +z to the sky face; h = -9.5 - z inside A).
  G frame (base): X = dish x, Y forward from the base's rear face, Z up from the base lid top (base bottom at -BASE_T).
  Dish frame -> G at tilt angle th: rotate about the hinge axis. Point p (y, z) -> R(th) (p - HINGE_D) + HINGE_G.

Status: "verified" = checked in CAD, "assumed" = datasheet guess or placeholder.
Run directly to write reports/dome_layout_v50.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_A_v41 as LA  # noqa: E402

# ---------------- hinge and tilt ----------------
HINGE_D = (-152.0, -26.0)     # hinge axis in the dish frame (y, z): 2.5 behind the dish's bottom edge, 16.5 below the plate
HINGE_G = (-2.0, 8.0)         # the same axis in G (Y, Z): 2 mm behind the base's rear face, 8 above the lid top
TILT_RANGE = (0.0, 40.0)      # deg; 0 = folded flat (transport, or flat mounting)
TILT_SCALE = [5, 10, 15, 20, 25, 30, 35, 40]
FRAME_H = 24.0                # tilt frame = v41 base cut at h 24 (top of the side rails); open back
PIN = dict(d=8.0, name="8 mm stainless (A2) rod, 270 long, e-clips")
KNUCKLE = dict(r=7.5, frame_x=((-112.0, -88.0), (88.0, 112.0)), base_x=((-132.0, -114.0), (-86.0, -64.0), (64.0, 86.0), (114.0, 132.0)),
               cl=0.4, relief=9.3)   # frame knuckles sit between base knuckles (2 mm axial gaps); the frame's
                                     # bottom wall is cut back to r 9.3 round the axis where the base knuckles are

# ---------------- base ----------------
BASE_X, BASE_Y0, BASE_Y1, BASE_T = 137.0, 0.0, 304.0, 40.0   # 274 x 304 x 40
BASE_WALL, BASE_FLOOR, LID_T = 3.0, 3.0, 3.0
BASE_R = 12.0                 # plan corner radius
LID_CH = 2.0                  # 45 deg chamfer on the lid top edge (lid is 3 thick)
GROOVE = dict(inset=0.7, width=1.6, depth=1.8)                    # same cord joint as the A cap (1.5 cord)
TONGUE = dict(inner=1.0, outer=2.0, h=0.6)                        # 20 % squeeze, 78 % fill (see CLAUDE.md 6.1)
INNER_Z = (-BASE_T + BASE_FLOOR, -LID_T)                          # interior -37 .. -3

# B bays (left column): open on the left face, cassettes slide in along +X
CASSETTE = dict(l=159.8 + 2.0, w=88.8, t=29.0, plate_t=2.0, cl=0.5)   # B v11 shell (159.8) + 2 mm front plate
BAY = dict(x0=-BASE_X, x1=-BASE_X + CASSETTE["l"] + CASSETTE["cl"], w=CASSETTE["w"] + 2 * CASSETTE["cl"], wall=2.0, y0=3.0)
BAY_YS = [BAY["y0"] + i * (BAY["w"] + BAY["wall"]) for i in range(3)]     # bay start Y
WALL_SEAL = 4.0               # internal walls that carry the O-ring groove (sealed-compartment boundary)
X_INT = (BAY["x1"], BAY["x1"] + WALL_SEAL)                       # internal wall between bays and electronics
Y_BAY3_FRONT = (BAY_YS[2] + BAY["w"], BAY_YS[2] + BAY["w"] + WALL_SEAL)

# sealed compartment: L = right column + front strip; everything else (bays) is outside it
RIGHT_X = (X_INT[1], BASE_X - BASE_WALL)                          # 25.3 .. 134
FRONT_Y = (Y_BAY3_FRONT[1], BASE_Y1 - BASE_WALL)

# contents of the sealed compartment, boxes (X0, X1, Y0, Y1, Z0, Z1); all ASSUMED sizes from CLAUDE.md / PCB request
Z0 = INNER_Z[0]
ZONES = {
    "A_battery":   dict(box=(RIGHT_X[1] - 85.6, RIGHT_X[1] - 0.3, 3.3, 146.0, Z0, Z0 + 25.5), status="assumed 142 x 85 x 25"),
    "wire_channel": dict(box=(RIGHT_X[0] + 4.0, RIGHT_X[1] - 86.0, 3.3, 146.0, Z0, Z0 + 20.0), status="B bus, battery leads (behind the bay sockets)"),
    "pi_stack":    dict(box=(RIGHT_X[1] - 85.5, RIGHT_X[1] - 0.5, 148.0, 204.0, Z0, Z0 + 32.0),
                        status="assumed: Pi 5 on NVMe Base + Witty Pi 5 HAT+, 85 x 56 x 32"),
    "pi_plug_room": dict(box=(RIGHT_X[0], RIGHT_X[1] - 85.5, 148.0, 204.0, Z0, Z0 + 32.0), status="right-angle RJ45 / USB-A, 17 mm"),
    "fuse_block":  dict(box=(RIGHT_X[0] + 2.0, RIGHT_X[0] + 62.0, 206.0, 234.0, Z0, Z0 + 26.0), status="assumed 3-way blade block, 10 A per B port"),
    "pcb":         dict(box=(RIGHT_X[0] + 0.5, RIGHT_X[1] - 0.5, 236.0, FRONT_Y[1] - 1.5, Z0 + 4.0, Z0 + 4.0 + 1.6 + 14.0),
                        status="PCB envelope sent to the PCB project (one piece, top-side parts <= 14, more height free)"),
    "front_ports": dict(box=(-BASE_X + BASE_WALL, X_INT[0], FRONT_Y[0], FRONT_Y[1], -30.0, -11.0), status="bulkheads, <= 18 mm behind the wall"),
}
PCB_STANDOFFS = []            # filled below: 4 x M3, 5 mm in from the envelope corners
_p = ZONES["pcb"]["box"]
PCB_STANDOFFS = [(x, y) for x in (_p[0] + 5, _p[1] - 5) for y in (_p[2] + 5, _p[3] - 5)]
PCB_HEAT_EDGE = "front edge (Y max) against the front wall with a 1 mm gap pad; the front wall is shaded by the raised dish"

# wall ports (G frame); bodies assumed
PORTS = [
    dict(name="power switch 12 mm IP67 LED", wall="front", x=-110.0, z=-20.0, hole_r=6.0, body_r=9.0, body_len=18.0),
    dict(name="breather vent M12", wall="front", x=-85.0, z=-20.0, hole_r=6.0, body_r=9.0, body_len=8.0),
    dict(name="AudioMoth USB-C 12 mm", wall="front", x=-60.0, z=-20.0, hole_r=6.0, body_r=9.0, body_len=18.0),
    dict(name="service USB-C 12 mm", wall="front", x=-35.0, z=-20.0, hole_r=6.0, body_r=9.0, body_len=18.0),
    dict(name="RP-SMA bulkhead (camera WiFi)", wall="front", x=-12.0, z=-20.0, hole_r=3.3, body_r=6.0, body_len=15.0),
    dict(name="PV gland M12", wall="front", x=14.0, z=-20.0, hole_r=6.0, body_r=9.5, body_len=12.0),
    dict(name="Starlink DC gland M12", wall="rear", x=31.0, z=-20.0, hole_r=6.1, body_r=9.5, body_len=14.0),
    dict(name="Starlink Ethernet gland M16 split", wall="rear", x=-0.0, z=-20.0, hole_r=8.1, body_r=11.0, body_len=14.0),
]
# lid screws: M3 x 10 countersunk, sealant on thread and head, into inserts in pads hung off the walls near the top
# (Z -10.5..-3) so they clear every zone; none beside the Pi stack (it reaches Z -5)
LID_PAD = dict(r=4.0, z0=-10.5, off=4.0)          # pad centre 4 mm in from the wall's sealed face
LID_SCREWS = [(40.0, "rear"), (90.0, "rear"), (128.0, "rear"),
              (60.0, "right"), (120.0, "right"), (240.0, "right"), (292.0, "right"),
              (90.0, "front"), (40.0, "front"), (-20.0, "front"), (-80.0, "front"), (-127.0, "front"),
              (-100.0, "bay3"), (-40.0, "bay3"), (60.0, "int"), (120.0, "int"), (225.0, "int")]

# ---------------- prop and rack ----------------
PROP = dict(pivot_G=(47.0, 8.0), L=43.0, w=36.0, t=8.0, pin_d=6.0)   # pivot on lugs on the lid at X 0
RACK = dict(y0=-106.0, y1=-56.0, x_in=18.6, rail_t=4.0, h_pin=8.0, pitch=2.0, tooth=1.2, slot=6.4)
# the prop's top end sits between two rails (|x| 18.6..22.6) on the frame floor; an M6 shoulder bolt through the
# prop end runs in a closed slot in both rails (captive) and a thumb knob clamps the rails onto it. Slider y runs
# -60.8 (0 deg) .. -98.7 (40 deg); teeth on the slot edge give ~1.5 mm steps (finer than 5 deg above 15 deg)

# ---------------- cassette latch ----------------
LATCH_B = dict(arm_l=22.0, arm_t=1.6, tooth=1.4, notch_x=(-BASE_X + 6.0, -BASE_X + 12.0))   # flexure on the cassette top


def as_dict():
    return {k: v for k, v in globals().items() if k.isupper() and k != "LA"}


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "reports" / "dome_layout_v50.json"
    out.write_text(json.dumps(as_dict(), indent=1))
    print("wrote", out)
    print("bays at Y", [round(y, 1) for y in BAY_YS], "bay3 front wall", Y_BAY3_FRONT, "front strip", FRONT_Y,
          "right column X", RIGHT_X)
    for k, v in ZONES.items():
        b = v["box"]
        print(f"  {k:13s} X {b[0]:7.1f}..{b[1]:7.1f}  Y {b[2]:6.1f}..{b[3]:6.1f}  Z {b[4]:6.1f}..{b[5]:6.1f}")
