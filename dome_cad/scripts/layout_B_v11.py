"""Dome B v11 + A cap v42 layout table: three B packs in one row on A's lid, chained through the middle pack.

Topology: A's lid carries one connector plug (rim half). The middle pack ("hub") has a socket in its floor that
drops onto it, and a socket in each long side. The two outer packs ("leaves") each carry one plug on their inward
long side and slide sideways onto the hub. leaf_R is built; leaf_L is its mirror.

Pack frame (as v10): x along the pack, connector end at +x; y across; z up from the floor (0) to the lid top.
Placed on A: dish x = cx - y_pack, dish y = cy - x_pack, dish z = LID_Z - z_pack (a 180 deg turn about (1, -1, 0)).
A-side numbers use the v41 layout (dish x / y, h above the adapter plate top).

Status: "verified" = checked in CAD, "assumed" = datasheet guess or placeholder, not measured on a real part.
Run directly to write reports/dome_B_layout_v11.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_A_v41 as LA  # noqa: E402

# --- battery (assumed until the part number is fixed, CLAUDE.md 14) ---
BATT = dict(l=142.0, w=85.0, t=25.0, r=1.0)   # r: plan corner radius of the shrink-wrapped pack (assumed)

# --- shell (v10 numbers, end zone 10 -> 14 so a side connector fits on the flat of the side wall) ---
T = 1.6                 # walls, floor, lid
CL = 0.3                # round the battery
E = 14.0                # end zone at +x: connectors, fuse, splices, lid screws
L = BATT["l"] + 2 * (T + CL) + E        # 159.8
W = BATT["w"] + 2 * (T + CL)            # 88.8
BOND = 0.2              # MS-polymer bond line under the lid, set by spacer bumps on the wall top
H = BATT["t"] + 2 * (T + CL) + BOND     # 29.0
R_V = 3.0               # vertical corner radius
CH_BED = 0.8            # 45 deg chamfer on every edge that lies on the print bed (base floor, lid top); a fillet
                        # there starts with a near-flat overhang and curls
BASE_TOP = H - T - BOND  # 27.2, wall top; the lid underside is at BASE_TOP + BOND
BUMPS = dict(xs=(-60.0, -20.0, 20.0, 50.0), along=2.0, across=1.0)   # 0.2 spacer pads on the long walls and ends
LID_SEAL = ("butt joint bonded with MS polymer over the full 1.6 mm wall top; two countersunk screws clamp it while "
            "it cures. A foam gasket needs clamping all round and these lids can only be screwed at one end (no room "
            "for bosses beside the battery); v10's rabbet left a 0.7 skirt and a 0.1 gap, too fine for FDM")
SCREWS = [(73.3, 24.0), (73.3, -24.0)]              # boss merges into the end wall as in v10
SCREW = dict(name="M2.5 x 8 ISO 7046 countersunk, A2, thread-forming into a 2.2 pilot",
             boss_r=5.5, boss_top=25.2, pilot_d=2.2, pilot_depth=6.0,
             lid_boss_r=4.0, hole_d=2.8, csk_d=5.0)  # lid thickened to 3.6 at each screw so the head sits flush
X_BATT = (-L / 2 + T + CL, -L / 2 + T + CL + BATT["l"])   # -78.0 .. 64.0
X_END = (X_BATT[1] + CL, L / 2 - T)                      # 64.3 .. 78.3, end zone inside the walls

# --- connector placeholder (CLAUDE.md 7.3; replace with the supplier drawing) ---
CONN = dict(face_a=8.0, face_b=20.0, plug_depth=8.0, socket_depth=5.0, status="assumed placeholder")
RIM = dict(width=1.2, proud=1.0)                     # rim frame round the plug face: 10.4 x 22.4 outside
WINDOW_CL = 0.2                                      # window round a connector body: epoxy potting gap. Potting,
                                                     # not silicone: the magnets pull each body out of its window
POCKET = dict(cl=0.2, depth=1.5)                     # socket pocket = rim outline + 0.2 a side; socket face on its floor
PLUG_PROUD = 1.5                                     # plug face stands this far out of its wall / lid (rim 1.0), so
                                                     # docked connector faces meet when the pack faces meet
FUNNEL_BOTTOM = 1.0                                  # 45 deg lead-in round the hub's floor pocket
FUNNEL_SIDE = 0.6                                    # side pockets: both packs sit on A's lid, so height is set
SLEEVE_T = 1.6                                       # wall round a connector window inside a pack
XC = 70.6                                            # connector centre along the pack (inside the end zone)
ZC_SIDE = 12.9                                       # side link centre height, 1.5 below mid-thickness (14.4): an
                                                     # upside-down leaf is 3 mm off, its plug face hits the hub face
                                                     # 1.5 mm out and the pins (~1 mm proud) cannot reach the pads
STOP_LIP = dict(w=1.0, t=1.0)                        # lip at the back of every connector window: sets the body's
                                                     # depth, dams the epoxy (fill from the face side); wires pass
                                                     # through the opening (window - 2 w)
# no floor key: a hub turned end-for-end has no socket over A's plug and stops 1.5 mm proud on it, and the pinout is
# symmetric. The v11 3 mm tab had to find its notch blind before the funnel could help, and bent across its layers.
# leaves are held down by the hub: a 45 deg tongue along each of the hub lid's long edges overhangs the leaf lid's
# chamfered inner edge (the leaf's centre of mass is outside A's wall, so without it a leaf tips on the bench)
LAP = dict(reach=1.3, tip=0.3, cl=0.4)             # tongue underside starts cl above the leaf wall top; 0.4 covers
                                                     # glue-line and print tolerance between the two lids
FUSE_ZONE = dict(box=(66.0, 76.0, -8.0, 16.0, 16.5, 25.5),   # top of the end zone: 9 mm of wire room behind
                 status="assumed: low-profile mini-blade holder, 10 A")  # the floor socket's stop lip

# --- row on A ---
LID_Z = -9.5 - LA.H_LID          # -70.5, A's lid top in the dish frame
ROW_Y0 = -147.5                  # packs' connector ends, 1.5 inside A's bottom edge, so the plug carrier
                                 # recess stays on the flat of the lid (chamfer 3)
CY = ROW_Y0 + L / 2              # pack centre y in the dish frame
PITCH = W                        # leaves touch the hub (faces mate), so the row is 3 W wide
PACKS = {"leaf_L": -PITCH, "hub": 0.0, "leaf_R": PITCH}

# --- A cap v42 (rebuilt; rib removed) ---
CAP = dict(
    lid_t=2.5, ch_lid=3.0,                            # 45 deg lid edge chamfer: the cap prints lid down (v40: R4 fillet)
    tongue=dict(inner=1.0, outer=2.0, h=0.6),         # 1.0..2.0 in from the outer face. v40's 1.2 tall tongue left
                                                      # 1.68 mm2 for a 1.77 mm2 cord (105 % fill); 0.6 gives 20 %
                                                      # squeeze and 77 % fill in the base's 1.6 x 1.8 groove
    cord_d=1.5,
    boss_d=9.0, hole_d=3.4,
    cb_d=7.2, cb_depth=3.0,                           # button head 5.7 x 1.65 + EPDM washer, sits 0.35 below the lid
    spreader=dict(x0=-70.0, x1=-14.0, y0=-134.0, y1=-74.0, depth=1.5),   # 56 x 60 (v40: x -74 broke into the
                                                                          # (-77, -87) screw seat)
    plug_xy=(0.0, CY - XC),                           # A's plug, under the hub's floor socket
    # the plug sits in a separate printed carrier fitted from inside: a 2 mm flange under the lid, with the plug rim
    # and the key tab as columns standing up through windows in the lid. The cap then prints lid down with only
    # through-holes in the lid, and the magnets pull the carrier against the lid instead of out of a bond.
    carrier=dict(x0=-13.5, x1=16.5, y0=-145.5, y1=-128.0, r=2.0, h0=53.5, cl=0.25, ch=0.4),
    # flange h 53.5..58.5 (5 thick: holds the stop lip under the plug body) and at least 2 mm of bond land round
    # the rim window; x span clears pi_stack (x < -16) and usb_wifi (x > 17); lid window 0.25 clear, 0.4 chamfer
    # at its bed-face edge against elephant foot
    sacrificial=0.3,                                  # membrane over each screw hole at the seat floor: the seat
                                                      # bridges as a full disc; drill 3.4 through after printing
)
SCREW_A = "M3 x 16 ISO 7380 A2 + M3 EPDM washer (v40 used M3 x 12: tip at h 47.5, 0.5 mm into the insert)"

ZONES_A_CHANGED = {
    "port_fuse": dict(box=(-16, 16, -146, -128, 29.5, 42), status="assumed: one 10 A blade fuse holder lying on the tray "
                      "(was the 3-way block); 12 mm of wire room under the plug"),
    "plug_body": dict(box=(-10.0, 10.0, CY - XC - 4.0, CY - XC + 4.0, 61 + PLUG_PROUD - CONN["plug_depth"], 61 + PLUG_PROUD),
                      status="assumed placeholder"),
}


def as_dict():
    return {k: v for k, v in globals().items() if k.isupper() and k != "LA"}


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "reports" / "dome_B_layout_v11.json"
    out.write_text(json.dumps(as_dict(), indent=1))
    print("wrote", out, f"(pack {L:.1f} x {W:.1f} x {H:.1f}, row y {ROW_Y0} .. {ROW_Y0 + L:.1f})")
