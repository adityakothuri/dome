"""TEDx layout table (TEDX_DESIGN.md): writes tedx/layout.json, the single source of truth for tedx_build.py.

Every number that positions a part lives here; tedx_build.py reads only the JSON. Change a number here, rerun this,
rerun the build. Boxes are [x0, x1, y0, y1, f0, f1] in the dish frame (x across, +y up the dish, f = mm above the
recess floor, z = -6.46 - f). "A" = assumed size (measure with calipers, TEDX_DESIGN 12), "V" = verified.

Minimisation choices taken here (TEDX_DESIGN 13.5), each recorded in "decisions":
  - back-edge round R_BACK 8 -> 5: its inner round set A's width and hang; 5 saves ~5 mm width, ~2 mm hang
  - one pack clearance everywhere (1.3 mm A, 1.5 mm wings where the lid-seal band sits), nothing extra
  - wing height derived from the flat pack, ear height = wing height, legs in the resulting step
  - GV-5 reservation dropped for this print (user, 10 Nov): the 22 mm over the Pi stays physically free

Run: .venv/bin/python scripts/tedx_layout.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tedx" / "layout.json"
hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, S = hf["xs"], hf["ys"], -6.46 - hf["z"]

P = dict(
    Y_TOP=-1.5,                 # A's top face against the recess top wall (v41)
    FLOOR=5.0,                  # adapter 3 + floor 2 over the flat recess
    WALL=2.5, LID=2.5, TOP_WALL=4.5,
    WALL_B=1.6,
    PLUG_WINDOW=dict(x=18.3, f=15.0, ch=1.5),   # opening in A's top wall for the Starlink plugs (13 Nov); sized for a 13.5 dia overmold (one guide says 13.3)
    RELAY_POCKET=dict(x0=46.5, x1=71.0, f0=50.0, f1=68.0, depth=2.9),   # recess in A's top wall at the relay's terminal end: the terminals take their wires from the board's end, 0.5 mm from the wall
    R_IN=0.0, R_OUT=0.0, R_BACK=0.0,    # no rounds: angular, chamfered (TEDX_DESIGN 11, user 10 Nov)
    CH=dict(back_max=6.0, back_min=1.5, plan_small=3.0, wing_facet_max=34.0, margin=0.3, plan_round_max=7.0, facet_blend_T=6.0),
    LOGO=dict(a_w=100.0, a_d=0.6, wing_w=88.0, wing_d=0.4),
    STAND=dict(plate_t=3.0, gap=0.3, y_top=-68.5),   # back plate over A joining the two hinge rails (user, 10 Nov: "a plate on the back of A that comes out")
    SEAM=0.6,
    CLR=0.5,                    # default part-to-part / part-to-wall
    PACK_CLR_A=1.3, PACK_CLR_B=1.5,
    PACK=[110.0, 39.0, 71.0],   # LF-H nominal L x W x H (A, +-1 vendor)
    PI=[62.0, 92.0, 42.5],      # Pi 5 (85 x 56 board, ports 3 past the edge, FFC loop 4 at the PCIe end) + NVMe Base DUO under it.
                                # 18 Nov: Adi's board is the Duo (87.5 x 56, 12 mm standoffs: retailer listings; not measured), not the single Base (7 mm): +5.0
    PI_USB_END=[23.0, 40.0],    # the Witty Pi (65 long) does not reach over the Pi's USB / RJ45 end: the last 23 mm of the envelope tops out at f 38.7 (USB stack 16 over the board), 40 taken
                                # on 7 mm standoffs + Witty Pi 5 HAT+ on 11 mm standoffs (V: Pi drawing, NVMe guide, Witty manual)
    PI_POSTS=2.5,
    PI_POCKET=dict(d=5.6, depth=3.0, od=8.4),   # head pocket in two posts: the NVMe Base long bolts enter from below (pan head <= 5.0 x 2.1, V: ISO 7045)
    PACK_TOP_GAP=1.5,           # pack top to lid underside (vendor height tolerance)
    PACK_WORST=[111.6, 39.6, 72.5],   # largest pack the pockets must take (cell + wrap + PCM tolerance, 15.5)
    LID_RELIEF_A=0.7,           # pocket in A's lid underside over each pack: 1.8 mm skin, 1.2 under the panel line
    WING_TOP_GAP=1.5,
    SEAL=dict(cord=1.5, groove_w=1.6, groove_d=1.8, tongue_w=1.0, tongue_h=0.6, band=3.0, band_in_A=0.9,
              cord_bought_mm=1000.0),
    GASKET_B=dict(material="3 mm adhesive EVA foam strip, 3 mm wide (bought)", t=3.0, land=3.0, gap=2.0, pack_yield=1.2),   # the land steps back 1.2 beside the pack: mouth 73.4 for a 71 pack
    V41=dict(adapter="step/dome_A_v41_adapter.step", base="step/dome_A_v41_base.step", key="step/dome_A_v41_release_key.step",
             outline=[[-43.5, -2.0], [43.5, -2.0], [120.0, -149.0], [-120.0, -149.0]], nose_x=[19.0, 41.0], nose_y=[-3.0, 12.5],
             arm=[19.5, 46.0, -48.5, -42.0], relief=1.8, key_x=[20.6, 29.4], key_depth=1.7, key_t=1.5),
    PRINT=dict(printer="Bambu Lab P1P, 0.4 nozzle, textured PEI", bed=[256.0, 256.0, 250.0], material="Bambu PETG Basic (2 kg bought)",
               presets="reports/rev13/slice/presets (OrcaSlicer 2.4.2): petg_shell = tree supports, petg_plain = no supports",
               min_wall=0.85, slide_clr=0.4, dish_clr=0.4),
    LID_SKIRT=8.0, LID_SKIRT_B=6.0,   # lids = back face down to TOP - skirt (the wing lid is shallower: M3 x 10 CSK reach)
    INSERT_M3=dict(hole=4.0, depth=7.0, tip=4.0, length=5.7),
    EAR_W=40.0,                 # ear width = Southco E6-10-224R-50 open width 40 (V: Southco catalogue p.372)
    TY=-37.4,                   # ear bottom face (Powerpole face): leaves ~10 mm behind the wing Powerpole for its wire bend
    SLIDE=12.0,                 # wing drop-on offset and slide length
    LEG=dict(w=14.0, h=16.5, knuckle_y=-23.0, gap=3.5),   # leaves lie flat side by side when folded
    HINGE=dict(part="Southco E6-10-224R-50", leaf=[38.0, 15.0, 3.0], knuckle_d=10.0, holes=[28.0, 17.8], hole_d=4.5, torque_Nm=1.6,
               torque_rev_Nm=2.7, static_N=155, src="V: Southco E6 catalogue p.372 (38 x 40 open, holes 17.8 x 28, 1.6 / 2.7 N m)"),
    REAL=dict(fuse_holder=[50.0, 17.2, 29.2], wago=[29.9, 18.6, 8.3], relay_board=[57.15, 25.4], relay_h=17.0, jumper_room=22.0,
              bme=[25.5, 17.6, 4.6], pp_pair=[15.8, 7.9, 24.6], pp_mated=41.2, pp_engage=8.0, usb_a_plug=40.0, gv5=[83.2, 48.8, 12.2],
              pushbutton_depth=18.0, vent_out=5.8, vent_cap_d=17.0, mocap_flange=[17.3, 22.1], mocap_stem=9.9, dc_plug=34.45,
              src="datasheets gathered 10 Nov 2026 (see TEDX_DESIGN 4 / 20)"),
)


def surf(x0, x1, y0, y1):
    m = (XS >= min(x0, x1)) & (XS <= max(x0, x1))
    n = (YS >= min(y0, y1)) & (YS <= max(y0, y1))
    sub = S[np.ix_(n, m)]
    return 0.0 if sub.size == 0 or np.all(np.isnan(sub)) else max(0.0, float(np.nanmax(sub)))


def fl(x0, x1, y0, y1):
    g = 5.0
    return round(max(surf(x0 - g, x1 + g, y0 - g, y1 + g) + 4.5, P["FLOOR"]), 2)


def r(v):
    return [round(float(a), 2) for a in v]


def main():
    W, L = P["WALL"], P["LID"]
    pl, pw, ph = P["PACK"]
    ca, cb = P["PACK_CLR_A"], P["PACK_CLR_B"]
    # ---------------- A ----------------
    pi_x = P["PI"][0] / 2
    pack_x0 = pi_x + ca                       # inner pack face (Pi side), clearance ca
    pack_x1 = pack_x0 + pw
    TOP = P["FLOOR"] + ph + P["PACK_TOP_GAP"] + L
    need = 0.0                                # chamfers are sized to the parts in the build (never set the width)
    A_HALF = round(pack_x1 + max(ca + W, need), 2)
    pack_y1 = -67.3                           # recess floor is flat (f 5) below y -66 incl. clearance
    pack_y0 = pack_y1 - pl
    a_bot = round(pack_y0 - max(ca + W, need), 2)
    inner_bot = a_bot + W
    yt_in = P["Y_TOP"] - P["TOP_WALL"]
    SPLIT = round(TOP - P["LID_SKIRT"], 2)
    top_in = TOP - L
    C = {}

    def add(name, box, color, part, src="A", kind="part"):
        C[name] = dict(box=r(box), color=color, part=part, src=src, kind=kind)

    add("starlink_well", [-27, 26, -40, -5, 0, 12], "metal", "Starlink Mini DC plug in the v41 plug well (adapter)", "V", "zone")
    # 13 Nov (found before the A base was printed): the Mini's DC jack is the ROUND opening at x +7..+14 (centre f 6.5-7.1); the 13 x 10 opening
    # at x -17..-4 is Ethernet. The old flat cover (f 9.8..12.3) had no ledge under it and sat 1.7 mm inside the plug's envelope.
    # Now a cap that stands on A's floor (f 5) round the well: inside clear to f 15 over the whole well, so the plug fits on either port.
    add("well_cover", [-29.3, 28.3, -42.3, -6.2, 5.0, 17.0], "A_part", "printed well cap: stands on A's floor round the well, 2 mm walls and roof, open toward the top wall; DC cable slot in the roof", "V", "printed")
    R_ = P["REAL"]
    add("dc_plug_room", [3.75, 17.0, -22.0, -1.5, 0.5, 13.9], "zone",
        "reserved: Starlink DC plug body (34.5 long overall incl. overmold, up to 13.5 dia) on the round DC jack at x +10.5: through the top-wall window into the well under the cap", "A", "zone")
    add("dc_cable_cross", [-14.0, 17.25, -38.0, -22.0, 0.4, 14.9], "zone", "reserved: the DC cable crosses the well under the cap from the plug's tail to the slot (S-bend, R >= 8)", "A", "zone")
    # 19 Nov (Adi: SPARROW's Pi hosts the camera traps' hotspot on its one WiFi radio, so the Starlink link has to be wired): the cap's slot
    # is 11.5 x 28 (was 8 x 20) and carries the DC cable and an Ethernet patch cable; an RJ45 plug (11.7 x 8 + latch) passes it turned
    # on its side. The Mini's Ethernet opening is 13.0 x 10.1 at x -17..-4, f 2.2..12.5 (measured in Starlink's STEP at y 12.6..22: a tunnel,
    # the jack is deeper than 10 mm), so only a plug with a slim boot goes in.
    add("dc_slot", [-17.5, -6.0, -40.0, -12.0, 15.0, 17.0], "zone", "cable slot 11.5 x 28 in the cap's roof: Starlink DC cable + Ethernet cable (passes an RJ45 plug on its side)", "A", "zone")
    add("starlink_cable_bay", [-17.5, -6.0, -40.0, -12.0, 17.1, 49.0], "cablebay", "reserved: the Starlink DC cable and the Ethernet cable rise here (only they may enter)", "V", "zone")
    add("eth_plug_dish", [-17.0, -4.0, -22.0, -1.5, 2.2, 12.4], "zone",
        "reserved: RJ45 plug + boot (12.4 x 9.6 section taken, up to 34.5 behind the dish's port wall) on the Mini's Ethernet port, through the top-wall window into the well under the cap", "A", "zone")
    # Pi: USB / Ethernet end up the dish; with the component side toward the lid, the GPIO header is on +x and the USB stacks at
    # x +1.1 and +19.0, the RJ45 at x -17.8 (V: Pi 5 mechanical drawing)
    pi_top = -53.5
    pi = [-pi_x, pi_x, pi_top - P["PI"][1], pi_top, P["FLOOR"] + P["PI_POSTS"], P["FLOOR"] + P["PI_POSTS"] + P["PI"][2]]
    ue = P["PI_USB_END"]
    add("pi_witty", [pi[0], pi[1], pi[2], pi[3] - ue[0], ue[1], pi[5]], "pi", "upper part of the stack: Witty Pi 5 HAT+ on its 11 mm standoffs, over the Pi's first 65 mm from the PCIe end", "A")
    add("pi_stack", pi[:5] + [ue[1]], "pi", "Pi 5 8 GB + Pimoroni NVMe Base DUO (under, 12 mm standoffs) + SSD + Witty Pi 5 HAT+ (top, 11 mm standoffs, stacking header; modelled as pi_witty above f 40) "
        "+ copper heatsink; 4 posts on 58 x 49 (x 49, y 58). Two diagonal posts (+24.5, low end; -24.5, top end) take M2.5 x 6 through the NVMe Base into M2.5 x 4 inserts; the other two have 5.6 x 3.0 pockets for the heads of the NVMe Base kit's long bolts, which carry the 12 mm standoffs, the Pi and the Witty Pi standoffs", "A")
    rj_f = pi[4] + 1.6 + 12.0 + 1.6 + 6.75        # centre of the Pi's RJ45 jack: posts + Duo + 12 standoff + Pi board + half the 13.5 jack
    add("eth_plug_pi", [-17.8 - 6.2, -17.8 + 6.2, pi_top, pi_top + 26.0, rj_f - 5.5, rj_f + 6.0], "zone",
        "reserved: RJ45 plug + slim boot (26 long taken) in the Pi's Ethernet jack at x -17.8, pointing up the dish", "V", "zone")
    add("pi_plug_room", [11.0, 25.5, pi_top, pi_top + R_["usb_a_plug"], 18.0 + P["PI"][2] - 37.5, 39.5 + P["PI"][2] - 37.5], "zone",
        "reserved: straight USB-A plug (CableCreation 15 cm, USB-A male) in the Pi's x +19 USB stack + its first bend", "V", "zone")
    board_bot = pi[2] + 4.0                       # FFC loop below the board's PCIe edge
    pi_holes = [[x, board_bot + 3.5 + dy] for x in (-24.5, 24.5) for dy in (0.0, 58.0)]
    pi_insert = [pi_holes[2], pi_holes[1]]         # (+24.5, low end) and (-24.5, top end): screwed to the posts
    pi_pocket = [pi_holes[0], pi_holes[3]]         # the other diagonal: bolt heads from below sit in pockets
    hdr_y = board_bot + 29.0                      # 40-pin header centre: 29 from the PCIe edge
    add("acc_gpio_jumpers", [19.5, pi_x, hdr_y - 27.0, hdr_y + 27.0, pi[5] + 0.1, pi[5] + 21.0], "access",
        "Dupont jumpers (relay) and the STEMMA cable on the Witty Pi's stacking-header pins: 14 mm housings + bend", "V", "access")
    add("acc_witty_vin", [-pi_x, pi_x, pi[2], pi[2] + 12.5, pi[5] + 0.1, top_in - 0.6], "access",
        "Witty Pi 5 KF350 VIN screw terminal + P2 switch pins at the PCIe end: screwdriver from the back", "V", "access")
    for side, sx in (("R", 1), ("L", -1)):
        x0, x1 = sorted([sx * pack_x0, sx * pack_x1])
        add(f"pack_A{side}", [x0, x1, pack_y0, pack_y1, P["FLOOR"], P["FLOOR"] + ph], "battery",
            "BatterySpace LF-H1P6S4R2WRH-V1 on edge (39 x 110 on the floor, 71 tall); PCM toward the lid; LEAD END UP THE DISH (+y): "
            "the low end is 1.3 mm from the wall; ONE strip of VHB 5952 (1.1 thick) on the large face against the OUTER wall, no EVA", "V")
    # fuse holders FHAC0001ZXJ (50 x 17.2 x 29.2, V) stand upright, 50 along y, above f 47.5
    fh = R_["fuse_holder"]
    fy0, fy1 = -61.6, -61.6 + fh[0]
    def holder(name, x0, txt):
        add(name, [x0, x0 + fh[1], fy0, fy1, top_in - 0.3 - fh[2], top_in - 0.3], "bus", txt, "V")
    holder("fuse_F2", -71.4, "F2: FHAC0001ZXJ + 10 A on pack L's + lead")
    holder("fuse_F5", -71.4 + fh[1] + 1.1, "F5: FHAC0001ZXJ + 5 A (relay terminals are 6 A), Starlink feed (+BUS -> F5 -> relay 1 COM)")
    holder("fuse_F1", 44.0 - 1.1 - fh[1], "F1: FHAC0001ZXJ + 10 A on pack R's + lead")
    add("desiccant", [2.0, 30.0, -170.0, -150.0, 45.0, 55.0], "zone", "silica gel 2 x 5 g, in the bottom strip", "A", "zone")
    # over the Pi: F6 + the WAGO bus
    # 18 Nov: F6 used to stand over the Pi (f 48..77.2). The Duo stack tops out at f 50, so it now stands in the top strip beside F5
    # (VHB to F5), over the Pi's USB / RJ45 end, which only reaches f 38.7
    holder("fuse_F6", -35.9 + 1.1, "F6: FHAC0001ZXJ + 5 A, Witty Pi VIN (16 AWG; stands beside F5, its lead runs back over the Pi to the KF350 terminal at the PCIe end)")
    wg = R_["wago"]
    add("wago_bus", [-11.0, -11.0 + wg[0], -73.0 - wg[1], -73.0 + wg[1], pi[5] + 1.0, pi[5] + 1.0 + 2 * wg[2]], "bus",
        "4 x WAGO 221-415 in two stacks back to back: each bus has 6 wires and a WAGO has 5 clamps, so +BUS = 2 WAGOs joined by a "
        "14 AWG link (8 clamps), -BUS the same. Front pair's wires enter from +y, rear pair's from -y", "V")
    wb = C["wago_bus"]["box"]
    add("acc_wago", [wb[0], wb[1], wb[2] - 14.0, wb[3] + 14.0, wb[5] + 0.1, top_in - 0.4], "access", "WAGO levers + wire entry both ways (11 strip + bend)", "V", "access")
    add("acc_wago_rear", [wb[0], wb[1], wb[2] - 14.0, wb[2], wb[4], wb[5] + 0.1], "access", "rear WAGO pair: wire entry from -y", "V", "access")
    # relay: top-right, on a printed cradle (two end rails + a side wall); mikroBUS pins point down into the jumper room
    r0 = fl(46.0, 71.4, -63.5, yt_in - 0.5)      # inner face of the seal band is x 71.7
    rb = r0 + R_["jumper_room"]                   # underside of the relay board = top of the two end rails
    add("relay_3click", [46.0, 71.4, -63.5, yt_in - 0.5, rb, rb + R_["relay_h"]], "relay",
        "MIKROE Relay 3 Click (57.15 x 25.4, 2 x Songle SRD-05VDC-SL-C, terminals 6 A); its two short ends rest on the cradle's rails "
        "(a dab of Loctite gel each); relay 1 COM <- F5, NC -> Starlink +; GPIO 8 HIGH = Starlink off", "V")
    add("relay_jumper_room", [46.0, 71.4, -61.4, yt_in - 2.6, r0, rb - 0.05], "zone",
        "reserved: 22 mm under the relay board for its header pins and the three jumpers (fit the jumpers before the board goes in)", "V", "zone")
    for nm_, bx_ in (("shelf_relay_a", [46.0, 71.4, -63.5, -61.5, 3.0, rb]), ("shelf_relay_b", [46.0, 71.4, yt_in - 2.5, yt_in - 0.5, 3.0, rb]),
                     ("shelf_wall", [44.0, 45.2, -63.5, yt_in - 0.5, 3.0, 59.0])):
        add(nm_, bx_, "A_part", "printed relay cradle (part of the A base): end rail / the wall F1 and the BME688 tape to", "V", "printed")
    rr = C["relay_3click"]["box"]
    add("acc_relay_terminals", [rr[0], rr[1], rr[2], rr[3] - 2.0, rr[5] + 0.1, top_in - 0.4], "access", "screwdriver column over the relay's screw terminals", "V", "access")
    add("bme688", [44.0 - R_["bme"][2], 44.0, -44.0, -44.0 + R_["bme"][0], 29.5, 29.5 + R_["bme"][1]], "sensor",
        "Adafruit BME688 #5046 (25.5 x 17.6 x 4.6, V) standing on edge, VHB to the cradle wall under F1; STEMMA QT 150 mm to the header", "V")
    bm = C["bme688"]["box"]
    add("acc_bme_stemma", [bm[0], bm[1], bm[2] - 6.0, bm[2] - 0.1, bm[4], bm[5]], "access", "BME688 STEMMA QT plug (short edge)", "V", "access")
    add("harness_over_pi", [-28.5, 25.6, pi[2] + 12.6, pi[3], pi[5] + 0.1, top_in - 0.4], "zone",
        "reserved: harness over the Pi (fused pack +, -BUS, Witty VIN, relay jumpers, STEMMA); the GV-5 is NOT reserved for this print", "A", "zone")
    # wiring room (10 Nov audit): pack leads, the fuse holders' 102 mm leads, splices and the run to the WAGO bus / relay
    lt = top_in - 0.4
    W_ = [("wires_lead_L", [-pack_x1, -pack_x0, pack_y1 + 0.1, fy0 - 0.1, 30.0, lt], "pack L leads across its top end to F2 / -BUS"),
          ("wires_lead_R", [pack_x0, 43.9, pack_y1 + 0.1, fy0 - 0.1, 30.0, lt], "pack R leads to F1 / -BUS"),
          ("wires_lead_R2", [44.0, pack_x1, pack_y1 + 0.1, -63.6, 30.0, lt], "pack R leads if they exit at its outer corner (in front of the relay)"),
          ("wires_under_F2F5", [-71.4, -35.9, fy0, fy1, 30.0, top_in - 0.3 - fh[2] - 0.1], "spare holder lead coiled + butt splices under F2 / F5"),
          ("wires_under_F1", [pi_x + 0.1, 39.2, fy0, -50.1, 30.0, top_in - 0.3 - fh[2] - 0.1], "F1 splice + BME STEMMA cable under F1"),
          ("wires_top", [-71.4, 43.9, fy1 + 0.1, yt_in - 0.1, 30.0, 59.4], "holder +y leads turn here and run across under the lid bosses"),
          ("wires_top_L", [-71.4, -35.9, fy1 + 0.1, yt_in - 0.1, 59.5, lt], "F2 / F5 +y lead bends"),
          ("wires_top_R", [25.7, 43.9, fy1 + 0.1, yt_in - 0.1, 59.5, lt], "F1 lead bend + wires into the relay terminals"),
          ("wires_mid", [-5.9, 10.9, pi_top + 0.1, fy1, 30.0, 59.4], "top strip down to the WAGO bus over the Pi")]
    for nm, bx, txt in W_:
        add(nm, bx, "zone", "reserved: " + txt, "A", "zone")
    # lid screws (A): 4 x M3 x 16 button head into M3 x 5.7 inserts; bosses on the top and bottom walls
    bos = []
    for (x, y) in ((-8.0, yt_in - 3.75), (8.0, yt_in - 3.75), (-27.5, inner_bot + 3.75), (27.5, inner_bot + 3.75)):
        bos.append([x, y])
        add(f"boss_A_{len(bos)}", [x - 3.75, x + 3.75, y - 3.75, y + 3.75, SPLIT - 12.0, top_in], "boss",
            "M3 x 16 button head (counterbored in the lid) into a CNC Kitchen M3 x 5.7 insert, 4.0 hole 7 deep", "V", "printed")
    # ports: bottom face, under the Pi; 1.2 mm inner pad keeps the wall 2.5 under the 1.2 mm recess (vents need a 2.0-3.5 panel)
    pad = 1.2
    ports = [dict(name="pv_plug", x=-20.0, f=35.5, hole=12.2, deep=8.0, od=17.3, proud=4.0, keep=[20, 18, 18],
                  part="MOCAP SPM1215 M12 x 1.5 plug in a plain 12.2 hole, held from inside by the SPARE vent's M12 x 1.5 nut (no printed thread)"),
             dict(name="vent_1", x=0.0, f=35.5, hole=12.2, deep=8.0, od=17.0, proud=5.8, keep=[12, 18, 18], part="Amphenol VENT-PS1YBK-N8001 (cap 17, 5.8 out, nut inside)"),
             dict(name="pushbutton", x=20.0, f=35.5, hole=12.1, deep=24.0, od=14.0, proud=1.5, keep=[25, 18, 18],
                  part="E-Switch PV0H240SS 12 mm (M12 x 0.75 nut; 18 behind the panel + solder lugs and wires)"),
             dict(name="usbc", x=-20.0, f=16.0, hole=12.2, deep=24.0, od=15.0, proud=1.5, keep=[35, 18, 18],
                  part="IP67 USB-C panel-mount extension (12 mm cutout, 0.3 m cable, OD 4.8) + dust plug"),
             dict(name="vent_2", x=0.0, f=16.0, hole=12.2, deep=8.0, od=17.0, proud=5.8, keep=[12, 18, 18], part="Amphenol VENT-PS1YBK-N8001")]
    for p in ports:
        add("port_" + p["name"], [p["x"] - 8.0, p["x"] + 8.0, inner_bot, inner_bot + pad + p["deep"], p["f"] - 8.0, p["f"] + 8.0], "port", p["part"], "V")
    add("usb_cable_run", [-pi_x, -2.0, inner_bot + pad + 24.0, pi[2] - 0.5, 8.0, 45.0], "zone",
        "reserved: the bulkhead's 0.3 m cable leaves the USB-C body, bends (R 12.5, 2.6 x OD) and coils here before running up to the plug room", "A", "zone")
    # Starlink DC cable (swept): rises out of the slot, turns -x at f 45 and is spliced to F5's lead outside the bay
    CAB = {"cable_dc": dict(od=4.5, R=13.5, minR=3.0, color="cable_dc",
                            pts=[[-10.0, -25.0, 17.0], [-10.0, -25.0, 45.0], [-25.0, -25.0, 45.0]],
                            part="Starlink Mini DC cable 25 cm, 18 AWG (OD 4.5, A), up the bay, butt-spliced to 14 AWG to F5 / -BUS")}
    lay_pad = pad

    # ---------------- ears (part of A) ----------------
    EW, TY = P["EAR_W"], P["TY"]
    # ---------------- wings ----------------
    wx0 = A_HALF + P["SEAM"]
    wpx0 = wx0 + P["WALL_B"] + cb
    wpx1 = wpx0 + pl * 0 + 71.0
    wx1 = round(wpx1 + cb + P["WALL_B"], 2)
    wy0 = a_bot + P["WALL_B"] + cb
    wpy0, wpy1 = wy0, wy0 + pl
    bfw = round(max(surf(wpx0, wpx1, wpy0, wpy1), 0.0) + 0.5 + P["WALL_B"] + 0.3, 2)
    WT = round(bfw + pw + P["WING_TOP_GAP"] + P["WALL_B"], 2)
    W_SPLIT = round(WT - P["LID_SKIRT_B"], 2)
    ear_c = A_HALF + EW / 2
    ppf = round(fl(A_HALF, A_HALF + 12.0, TY, P["Y_TOP"]) + 1.0, 2)
    pp_c = A_HALF + 6.5                                  # Powerpole pair next to A's wall (shortest leads into A)
    pp_w = [pp_c - 4.2, pp_c + 4.2]
    B = {}

    def addb(name, box, color, part, src="A", kind="part"):
        B[name] = dict(box=r(box), color=color, part=part, src=src, kind=kind)

    addb("pack_B", [wpx0, wpx1, wpy0, wpy1, bfw, bfw + pw], "battery",
         "BatterySpace LF-H1P6S4R2WRH-V1 flat (110 along y, 71 across, 39 thick); PCM end toward A; leads out of its TOP end; VHB 5952 (1.1) on its 110 x 39 side against the OUTER wall (3.0 of side play), nothing under it", "V")
    addb("pp_B", [pp_w[0], pp_w[1], TY - P["SEAM"] - 20.0, TY - P["SEAM"], ppf, ppf + 15.8], "powerpole",
         "Anderson Powerpole 30 A pair, wing half, in the notch face; mates along +y with A's ear", "V")
    addb("fuse_B", [wx0 + 17.3, wx0 + 17.3 + fh[0], wpy1 + 1.0, wpy1 + 1.0 + fh[1], bfw, bfw + fh[2]], "bus",
         "F3 / F4: FHAC0001ZXJ (50 x 17.2 x 29.2, upright) + 10 A on the pack + lead", "V")
    addb("leads_B", [wpx0, wpx0 + 14.0, wpy1, wpy1 + 6.0, bfw + 0.6, W_SPLIT - 0.2], "zone", "reserved: pack leads out of its top end at the PCM (inner) corner, top or bottom (the left wing's pack is the right one turned over)", "A", "zone")
    dy0 = wpy1 + 1.0 + fh[1] + 0.3
    dfl = round(max(surf(wx0 + 20.0, wx0 + 50.0, dy0, dy0 + 8.0), 0.0) + 0.5 + P["WALL_B"] + 0.3, 2)
    dfl = max(dfl, bfw)
    addb("desiccant_B", [wx0 + 20.0, wx0 + 50.0, dy0, dy0 + 8.0, dfl, dfl + 8.0], "zone", "silica gel 5 g (folded packet), between the fuse holder and the ear", "A", "zone")
    addb("acc_fuse_B", [wx0 + 17.3, wx0 + 17.3 + fh[0], wpy1 + 1.0, wpy1 + 1.0 + fh[1], bfw + fh[2] + 0.1, W_SPLIT - 0.2], "access", "pull the fuse with the wing lid off", "A", "access")
    addb("acc_pp_B_leads", [pp_w[0], pp_w[1], wpy1 + cb + 0.2, TY - P["SEAM"] - 20.1, ppf, ppf + 15.8], "access", "Powerpole crimps and leads", "A", "access")
    # wing lock: finger from the ear into a slot in the wing; M3 x 16 button head down through the wing top into an insert
    fing = [ear_c - 4.2, ear_c + 4.2, TY - P["SLIDE"], TY, ppf + 2.0, W_SPLIT]       # under the leg; 0.4 slot clearance in the wing
    lock = dict(x=ear_c, y=TY - P["SLIDE"] / 2 - P["SEAM"] / 2, screw="M3 x 10 countersunk ISO 10642 (flush in the wing top, hidden under the folded leg)",
                insert="CNC Kitchen M3 x 5.7 in the A finger, 4.0 hole 7 deep")
    # wing lid screws: M3 x 8 countersunk into M3 x 5.7 inserts (3 per wing)
    wbos = [[wx1 - 6.0, -44.0], [wx1 - 6.0, wpy1 + 10.0]]     # + the lock screw = 3 fixings (the notch now takes the top-inner corner)
    for i, (x, y) in enumerate(wbos):
        addb(f"boss_B_{i + 1}", [x - 3.5, x + 3.5, y - 3.5, y + 3.5, W_SPLIT - 11.0, WT - P["WALL_B"]], "boss",
             "M3 x 10 countersunk ISO 10642 into a CNC Kitchen M3 x 5.7 insert", "V", "printed")
    # ---------------- kickstand ----------------
    leg = dict(P["LEG"])
    hl = P["HINGE"]["leaf"]
    ky = P["LEG"]["knuckle_y"]
    leaf_f0 = WT + P["LEG"]["gap"]                       # both leaves 3.5 mm above the ear / wing top (flat, side by side)
    leg_f0 = leaf_f0 + hl[2]
    y_end = a_bot + P["WALL_B"] + 1.0                    # leg tip stops 1 mm inside the wing's bottom end
    kd = P["HINGE"]["knuckle_d"]
    leg.update(x_c=round(ear_c, 2), x0=round(ear_c - P["LEG"]["w"] / 2, 2), x1=round(ear_c + P["LEG"]["w"] / 2, 2), base_relief=0.0, end_chamfer=12.0, head_chamfer=3.0,
               head=r([ear_c - hl[0] / 2, ear_c + hl[0] / 2, ky - kd / 2 - hl[1], ky - kd / 2 - 0.5, leg_f0, leg_f0 + 8.0]),
               leaf_f=[round(leaf_f0, 2), round(leaf_f0 + hl[2], 2)], f0=round(leg_f0, 2), f1=round(leg_f0 + P["LEG"]["h"], 2),
               y1=round(ky - kd / 2 - 0.5, 2), y0=round(y_end, 2), knuckle=[round(ky, 2), round(leaf_f0 + hl[2] / 2, 2)],
               leaf_holes=[[round(ear_c - P["HINGE"]["holes"][0] / 2, 2), round(ear_c + P["HINGE"]["holes"][0] / 2, 2)],
                           round(P["HINGE"]["holes"][1] / 2, 2)],
               fixed_leaf=r([ear_c - hl[0] / 2, ear_c + hl[0] / 2, ky + P["HINGE"]["knuckle_d"] / 2, ky + P["HINGE"]["knuckle_d"] / 2 + hl[1],
                             leaf_f0, leaf_f0 + hl[2]]),
               moving_leaf=r([ear_c - hl[0] / 2, ear_c + hl[0] / 2, ky - P["HINGE"]["knuckle_d"] / 2 - hl[1], ky - P["HINGE"]["knuckle_d"] / 2,
                              leaf_f0, leaf_f0 + hl[2]]),
               material="PETG, printed on its side",
               fixings="fixed leaf: 2 x M4 x 8 button head into captured M4 nuts in the ear top (holes 28 apart along x, 8.9 from the "
                       "knuckle); moving leaf: 2 x M4 x 8 button head from below into CNC Kitchen M4 x 8.1 inserts in the leg's 38 mm head "
                       "(heads sit in the 3.5 mm gap)")
    leg["length"] = round(leg["y1"] - leg["y0"], 2)
    leg["fits"] = leg["f1"] <= TOP + 1e-6 and leg["fixed_leaf"][3] <= P["Y_TOP"] - 0.5

    lay = dict(
        version="tedx-1", written="2026-11-10", source="TEDX_DESIGN.md", params=P,
        derived=dict(pp_c=pp_c, ear_c=ear_c, pad=lay_pad, pi_holes=pi_holes, pi_insert=pi_insert, pi_pocket=pi_pocket, TOP=TOP, A_HALF=A_HALF, a_bot=a_bot, inner_bot=inner_bot, yt_in=yt_in, SPLIT=SPLIT, top_in=top_in,
                     WT=WT, W_SPLIT=W_SPLIT, wing_x=[wx0, wx1], ear=[A_HALF, A_HALF + EW, TY, P["Y_TOP"], 0.0, WT], ppf=ppf,
                     finger=r(fing), lock=lock, A_bosses=bos, B_bosses=wbos, leg=leg),
        A=C, B=B, ports=ports, cables=CAB,
        decisions=[
            "no rounds anywhere (user): 45-degree chamfers sized to the parts inside; a big facet on each wing's top-outer corner",
            "pack clearance 1.3 mm (A) / 1.5 mm (wings, the lid-seal band sits beside the pack); EVA fills after measuring",
            f"A depth TOP = floor 5 + pack 71 + gap {P['PACK_TOP_GAP']} + lid 2.5 = {TOP}",
            "A packs start at y -67.3 so they sit on the flat recess floor (higher -> TOP 93-96)",
            f"wing height WT = pack floor {bfw} + 39 + gap + lid = {WT}; ear height = WT; legs lie in the step to TOP",
            "GV-5 NOT reserved: with real part sizes its 83 x 49 space over the Pi collides with the fuse holders and the GPIO jumpers (user: drop it if it costs space)",
            "real part sizes (datasheets 10 Nov): FHAC0001ZXJ 50 x 17.2 x 29.2 upright; WAGO 29.9 x 18.6 x 8.3; Relay 3 Click pins down -> 22 mm jumper room; "
            "Southco E6 38 x 40 open, 1.6 N m -> ear 40 wide; Pi USB-A plug 40 mm; A packs' lead end turned up the dish",
            "wings seal with the bought 3 mm EVA (1 m of cord covers only A's ~0.66 m perimeter)",
            "v41 interface grafted: v41 adapter (latch arms, teeth, key channels) inside its outline, nose blocks from the v41 base, "
            "1.8 mm relief over each arm, key channels extended to A's bottom edge, release key 13 mm longer",
            "wing lid screws on the wing's flat back where the folded leg or the edge hides them; A lid screws at the top and bottom walls",
            "Southco leaves lie flat side by side when the leg is folded (stacked leaves would need 6 mm more depth)",
            "M4 x 8 + M4 nuts: fixed leaves to the ears; M4 x 8 + M4 x 8.1 inserts: moving leaves to the legs; M3 x 16: A lid (4); "
            "M3 x 10 CSK: wing lids (2 each) + wing locks (1 each); M3 x 8 CSK: adapter to A base; "
            "M4 x 30 have no use in this layout (spares)",
        ],
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(lay, indent=1))
    print(json.dumps(dict(TOP=TOP, A_HALF=A_HALF, a_bot=a_bot, hang=round(-149.5 - a_bot, 2), WT=WT, wing_x=[wx0, wx1],
                          kit_width=round(2 * wx1, 2), length=round(P["Y_TOP"] - a_bot, 2), leg_fits=leg["fits"], ppf=ppf)))


if __name__ == "__main__":
    main()
