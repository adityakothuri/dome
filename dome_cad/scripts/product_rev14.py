"""rev14 product concept: one slab, three parts (Dome A console + two full-height B side modules).

Form: the kit outline is one rounded rectangle split by two seams; A in the middle, B modules as
side packs (Switch-style). Every back face is a flush inset panel with a reveal; ports sit in two
recessed clusters on A's bottom face; Geologic DOME logo debossed on A's panel.

Inside A every bought part is a modelled solid placed from the table in components() (written to
the "product" block of rev14/layout.json): K157 battery bridging the Starlink plug well, Pi stack in
the recess below it, GV-5 MPPT, Relay 3 Click, WAGO bus + fuses, BME688 beside the Pi, Powerpoles,
ports, harness / desiccant / plug-room zones. Shell floors are cut to the official dish STEP.

Checks: validity, component vs component, component vs housing (B-rep), component floors vs the
measured dish heightfield, module vs A. Concept level: no seal grooves, bosses, rails, latch teeth.

Run: .venv/bin/python scripts/product_rev14.py [iteration-name]   (renders JPEGs to reports/rev14/img/)
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import cadquery as cq
import vtk
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_logo import logo_cutter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LAYOUT = ROOT / "rev14" / "layout.json"
IMG = ROOT / "reports" / "rev14" / "img"
STEPDIR = ROOT / "step" / "rev14"

# ---------------- design parameters (the iteration knobs) ----------------
D = dict(
    TOP=57.5,          # back plane above the recess floor (Pi 47 + posts 3 + floor 5 + lid 2.5)
    WALL=2.5, LID=2.5, FLOOR=5.0, SLOPE_FLOOR=3.0,   # recess: adapter 3 + floor 2; over the slope: 0.5 gap + 2.5 floor
    A_HALF=130.0, Y_TOP=-1.5,     # A = the whole dish width (260)
    M_W=76.8, SEAM=0.6,     # module: 71 mm battery + 1.3 mm each side for the vendor tolerance + 1.6 walls
    R_OUT=20.0,        # outer plan corners of the kit (pack outer corners)
    R_IN=2.5,          # corners at the seams
    R_BACK=8.0,        # back perimeter edge round on the outer outline
    PANEL_INSET=12.0,  # back panel inset from the part edge (past the R_BACK edge round)
    REVEAL=0.6,        # panel reveal gap
    REVEAL_DEPTH=1.0,  # reveal groove depth (a groove, never open to the cavity)
    PORT_BAY_DEPTH=1.2, BAY_X=(73.0, 126.0), BAY_F=(8.0, 44.0),
    SPLIT=46.0,        # clamshell parting line: lid = everything above (whole R_BACK edge), base below
    TAB_W=0.0, TAB_Y=-40.3,    # no tabs: the packs sit past the dish edges and push on sideways
    PP_F0=26.0,        # Powerpole housings f 26..41.8 (below the parting line)
    LOGO_W=70.0, LOGO_DEPTH=0.6, LOGO_Y=-95.0,
)

hf = np.load(ROOT / "reports" / "dish_heightfield.npz")
XS, YS, S = hf["xs"], hf["ys"], -6.46 - hf["z"]


def surf(x0, x1, y0, y1):
    m = (XS >= min(x0, x1)) & (XS <= max(x0, x1))
    n = (YS >= min(y0, y1)) & (YS <= max(y0, y1))
    sub = S[np.ix_(n, m)]
    return 0.0 if sub.size == 0 or np.all(np.isnan(sub)) else max(0.0, float(np.nanmax(sub)))


def z(f):
    return -6.46 - f


def fl(x0, x1, y0, y1):
    """lowest component bottom over a footprint: dish under it (dilated by the floor's lateral offset) + floor stack"""
    g = D["SLOPE_FLOOR"] + 2.0        # matches hf_columns: 3 mm growth + one 2 mm cell
    return round(max(surf(x0 - g, x1 + g, y0 - g, y1 + g) + D["SLOPE_FLOOR"] + 0.5 + 1.0, D["FLOOR"]), 2)


CABLE_CLEAR = 0.4          # cable runs: gap under the back panel


def components():
    """full-width A (the whole dish width); everything side by side instead of stacked down the dish.
    Left: the K157 on its long edge down the dish. Middle: Starlink cable bay over the plug well, Pi stack below it.
    Right: GV-5 flat on the raised top corner, boost / relay / bus / desiccant / BME688 in a row, one port cluster."""
    W, A = D["WALL"], D["A_HALF"]
    C = {}
    xi = A - W                                        # inner side wall
    yt = D["Y_TOP"] - W - 2.0                         # inner top wall (4.5 mm top wall)
    top_in = D["TOP"] - D["LID"]
    C["starlink_well"] = dict(box=[-27, 26, -40, -5, 0, 12], color="metal",
                              part="Starlink Mini DC + Ethernet plugs in the v41 plug well (adapter part) under its 2.5 mm well cover")
    C["gland_dc_M12"] = dict(box=[-7 - 9.5, -7 + 9.5, -25 - 9.5, -25 + 9.5, 12.3, 27.3], color="metal",
                             part="M12 x 1.5 IP68 cable gland (19 mm hex, 15 mm above the cover): Starlink DC")
    C["gland_eth_M16"] = dict(box=[14 - 11, 14 + 11, -29.5 - 11, -29.5 + 11, 12.3, 29.3], color="metal",
                              part="M16 x 1.5 IP68 split cable gland for pre-terminated cable (22 mm hex; split insert 3.5-4.5 mm): Starlink Ethernet")
    C["starlink_cable_bay"] = dict(box=[-16.6, 26, -40.5, -16.6, 29.6, top_in - 0.2], color="cablebay",
                                   part="reserved: Starlink cable bay over the plug well (nothing else may enter); cables bend R15.5-18 here")
    # K157 on the left, 110 across x, 137 down the dish; PCM side faces the Pi (+x), leads at its low corner
    kx0, kx1 = -xi + 0.5, -xi + 0.5 + 110.0
    ky1 = -18.0
    ky0 = ky1 - 137.0
    kf = fl(kx0, kx1, ky0, ky1)
    C["battery_K157"] = dict(box=[kx0, kx1, ky0, ky1, kf, kf + 28], color="battery", rot=True,
                             part="BatterySpace CU-K157-V2: LiFePO4 26650 4S2P 12.8 V 6.6 Ah 84.5 Wh, 137 x 110 x 28, 751 g, 7 A PCM, UN38.3; "
                                  "lies flat on the left, 137 down the dish; PCM side toward the Pi, leads at its low corner (photo)")
    C["K157_leads"] = dict(box=[kx1, kx1 + 6.4, ky0 + 3, ky0 + 15, kf + 6, kf + 20], color="zone",
                           part="reserved: K157 red/black 18AWG leads out of the PCM side, up the gap to the crossover")
    C["harness_mid"] = dict(box=[kx1, kx1 + 6.4, ky0 + 15.1, -45.0, 30.0, top_in - 0.4], color="zone",
                            part="reserved: K157 leads into the inline F1 10 A fuse holder here (fuse at the battery), then 14AWG up the gap "
                                 "between battery and Pi; Witty Pi VIN")
    C["harness_cross"] = dict(box=[kx1, 43.0, -45.0, -41.0, 30.0, 44.5], color="zone",
                              part="reserved: crossover under the Starlink cables to the right side")
    C["harness_top"] = dict(box=[-(A - 28.6), A - 28.6, -16.4, -9.0, 30.0, 48.0], color="zone",
                            part="reserved: Powerpole L <-> R bus run along the top wall, above the cable bay")
    # Pi stack in the middle, rotated: 62 across, 90 down the dish; USB / Ethernet end up (toward the cable bay)
    px0 = kx1 + 7.0
    C["pi_plug_room"] = dict(box=[px0, px0 + 41.0, -65.0, -46.0, D["FLOOR"] + 2.5, D["FLOOR"] + 24.5], color="zone",
                             part="reserved: right-angle RJ45 (Starlink, dropped in from the bay), right-angle USB-A (AudioMoth), USB WiFi dongle")
    C["pi_stack"] = dict(box=[px0, px0 + 62, -156.0, -66.0, D["FLOOR"] + 2.5, D["FLOOR"] + 49.5], color="pi",
                         part="Raspberry Pi 5 8 GB + Pimoroni NVMe Base + 2 TB SSD + Witty Pi 5 HAT+ + low heatsink; 62 x 90 x 47, "
                              "on 2.5 mm posts, 0.5 mm under the lid; USB / Ethernet end up")
    p = C["pi_stack"]["box"]
    # bottom wall: the lid's inner R(R_BACK - 2.5) edge round must clear the 54.5 mm stack top
    rr_ = D["R_BACK"] - W
    need = D["R_BACK"] - math.sqrt(max(rr_ ** 2 - (p[5] - (D["TOP"] - D["R_BACK"])) ** 2, 0.0))
    inner_bot = round(min(p[2], ky0) - (need - W) - 0.3, 1)
    port_y = inner_bot + 19.0
    # right: GV-5 flat on the raised top corner
    mx0, mx1 = 44.0, 44.0 + 83.2
    my1 = -17.5
    mf = fl(mx0, mx1, my1 - 47.8, my1)
    C["mppt_gv5"] = dict(box=[mx0, mx1, my1 - 47.8, my1, mf, mf + 12.2], color="mppt",
                         part="Genasun GV-5-MOD-LFP MPPT, 5 A, 4S LiFePO4, 83.2 x 47.8 x 12.2, flat on the raised top corner (dish slope under it)")
    m = C["mppt_gv5"]["box"]
    C["mppt_header_room"] = dict(box=[32.0, 43.5, -60.0, -46.0, mf, mf + 12.2], color="zone",
                                 part="reserved: GV-5 24-pin IDC + ribbon, out of its left end")
    ry1 = m[2] - 1.5
    bo0 = fl(55, 73, ry1 - 58, ry1)
    C["boost_24V"] = dict(box=[55.0, 73.0, ry1 - 58, ry1, bo0, bo0 + 28], color="boost",
                          part="24 V 2.5 A boost: Mean Well RSDW60F-24 (50.8 x 25.4 x 10.5) on a 58 x 28 carrier with screw terminals "
                               "(horizontal entry on the top edge), on edge; alt TRACO TEN 60-2415WIN")
    bo = C["boost_24V"]["box"]
    r0 = fl(75, 95, ry1 - 57.15, ry1)
    C["relay_3click"] = dict(box=[75.0, 95.0, ry1 - 57.15, ry1, r0, r0 + 25.4], color="relay",
                             part="MIKROE Relay 3 Click (MIKROE-3357) on edge, 57.15 x 25.4 x 20; relay 1 (NO) drives the boost's remote pin")
    rr = C["relay_3click"]["box"]
    bu0 = fl(97, 118, ry1 - 22, ry1)
    C["bus_fuses"] = dict(box=[97.0, 118.0, ry1 - 22, ry1, bu0, bu0 + 24], color="bus",
                          part="4 x WAGO 221-415 (+/- bus) + 5 inline ATO holders (F2/F3 B packs 10 A, F4 MPPT 7.5 A, F5 boost 10 A, F6 Witty Pi 5 A); "
                               "F1 main 10 A sits on the K157 leads in the gap beside the battery")
    bu = C["bus_fuses"]["box"]
    C["harness_R"] = dict(box=[119.0, xi - 0.3, -125.0, m[2] - 0.5 if False else -17.0, m[5] + 0.6, top_in - 0.4], color="zone",
                          part="reserved: Powerpole R + MPPT + boost leads down the right wall to the bus")
    dz = fl(97.0, 125.0, bu[2] - 30, bu[2] - 2)
    C["desiccant"] = dict(box=[97.0, 125.0, bu[2] - 30, bu[2] - 2, dz, dz + 10], color="zone", part="silica gel 10 g")
    C["bme688"] = dict(box=[77.0, 96.0, port_y + 1.5, port_y + 12.5, 40.0, 45.0], color="sensor",
                       part="Adafruit BME688 #5046 beside the Pi's top: reads the air inside A that the Pi heats (no chamber)")
    bm = C["bme688"]["box"]
    p0, p1 = -40.0, -31.6
    PF = D["PP_F0"]
    for s_, nm in ((1, "powerpole_A_R"), (-1, "powerpole_A_L")):
        x0, x1 = sorted([s_ * (A - 20.0), s_ * A])
        C[nm] = dict(box=[x0, x1, -16.4, -8.0, PF, PF + 15.8], color="powerpole",
                     part="Anderson PP15/45 red/black pair (8.4 x 15.8), A's half, potted in the side wall at the top corner; mates along x")
    for s_, nm in ((1, "R"), (-1, "L")):
        x0, x1 = sorted([s_ * (A - 20.1), s_ * (A - 28.5)])
        C[f"acc_pp_A_{nm}_leads"] = dict(box=[x0, x1, -16.4, -8.0, PF, PF + 15.8], color="access",
                                         part="access: Powerpole crimp contacts and 14AWG leads out of the housing's rear")
    # connector access zones (must stay empty)
    C["acc_witty_vin"] = dict(box=[p[1] + 0.2, p[1] + 3.8, p[2] + 6, bo[2] - 1, 42.0, top_in - 0.4], color="access",
                              part="access: Witty Pi 5 HAT+ VIN terminal at the stack's +x side")
    C["acc_bme_stemma"] = dict(box=[bm[1] + 0.1, bm[1] + 6.5, bm[2], bm[3], 40.0, 45.0], color="access",
                               part="access: BME688 STEMMA QT plug + 50 mm cable to the Pi's I2C (Qwiic SHIM)")
    C["acc_relay_terminals"] = dict(box=[rr[0], rr[1], rr[2], rr[3], rr[5] + 0.1, top_in - 0.4], color="access",
                                    part="access: Relay 3 Click screw terminals face the back; screwdriver column with the lid off")
    C["acc_boost_terminals"] = dict(box=[bo[0], bo[1], bo[2], bo[3], bo[5] + 0.1, top_in - 0.4], color="access",
                                    part="access: boost screw terminals (in, out, REM) on its top edge; screwdriver column")
    C["acc_bus_fuses"] = dict(box=[bu[0], bu[1], bu[2], bu[3], bu[5] + 0.1, top_in - 0.4], color="access",
                              part="access: pull any ATO fuse and open any WAGO lever with the lid off")
    # one port cluster, bottom right
    P = []
    spec = [("pv", 82, 33.5, "M12 IP68 cable gland, PV in to the GV-5", 12.4, 16, 9.0),
            ("rpsma", 99, 33.5, "RP-SMA bulkhead (camera-trap WiFi, to the USB WiFi dongle)", 6.8, 11, 8.0),
            ("pushbutton", 116, 33.5, "12 mm momentary pushbutton E-Switch PV0H240SS (stainless, flush)", 12.4, 15, 1.0),
            ("usbc", 82, 17, "IP67 USB-C panel mount, 12 mm cutout, tethered flush cap (AudioMoth)", 12.4, 15, 1.5),
            ("vent", 99, 17, "M12 membrane vent Amphenol VENT-PS1YBK-N8001", 12.4, 15, 4.0),
            ("status_led", 116, 17, "light pipe for the Witty Pi LED, in a 13 mm bezel", 5.2, 13, 0.6)]
    for nm, x, f, part, hole, od, proud in spec:
        C["port_" + nm] = dict(box=[x - 7, x + 7, inner_bot, inner_bot + (8 if "vent" in nm or "led" in nm else 19), f - 7, f + 7],
                               color="port", part=part)
        P.append(dict(name=nm, x=x, f=f, hole=hole, od=od, proud=proud))
    # Starlink cables (swept solids, checked like parts): centre lines in (x, y, f)
    fe = 47.5
    fd = top_in - CABLE_CLEAR - 2.5
    CAB = {"cable_eth": dict(od=3.8, R=15.5, minR=4.0, color="cable_eth",
                             pts=[(14, -29.5, 29.3), (14, -29.5, fe), (14, -61, fe), (14, -61, 31.0)],
                             part="slim Cat6 28AWG patch, 3.8 mm OD (min bend 4 x OD): Starlink Mini RJ45 -> M16 split gland -> "
                                  "straight down into the Pi 5's RJ45 (right-angle plug)"),
           "cable_dc": dict(od=5.0, R=18.0, minR=3.0, color="cable_dc",
                            pts=[(-7, -25, 27.3), (-7, -25, fd), (64, -25, fd), (64, bo[3] - 2.0, fd)],
                            part="2 x 18AWG DC lead, 5.0 mm OD: boost 24 V out (top terminal) -> over the GV-5 -> M12 gland -> Starlink Mini DC in")}
    return C, P, inner_bot, CAB


def tube(pts, R, od):
    """swept round cable through (x, y, f) points with every corner rounded to bend radius R"""
    V = [cq.Vector(x, y, z(f)) for x, y, f in pts]
    edges, cur = [], V[0]
    for i in range(1, len(V) - 1):
        u = (V[i] - V[i - 1]).normalized(); v = (V[i + 1] - V[i]).normalized()
        th = math.acos(max(-1.0, min(1.0, u.dot(v))))
        t = R * math.tan(th / 2)
        t1, t2 = V[i] - u * t, V[i] + v * t
        w = (v - u).normalized()
        c = V[i] + w * (R / math.cos(th / 2))
        mid = c - w * R
        if (t1 - cur).Length > 1e-6:
            edges.append(cq.Edge.makeLine(cur, t1))
        edges.append(cq.Edge.makeThreePointArc(t1, mid, t2))
        cur = t2
    edges.append(cq.Edge.makeLine(cur, V[-1]))
    path = cq.Wire.assembleEdges(edges)
    d0 = (V[1] - V[0]).normalized()
    prof = cq.Wire.makeCircle(od / 2, V[0], d0)
    return cq.Solid.sweep(prof, [], path, True, False, None, "transformed")


def module_components(a_bot, mx0):
    """pack past the dish edge (no dish under it): Powerpole at the top inner corner, battery below it centred across
    the pack (1.3 mm each side for vendor tolerance), fuse at the low end, harness over the battery"""
    cav0, cav1 = mx0 + 1.6, mx0 + D["M_W"] - 1.6
    bx0 = (cav0 + cav1) / 2 - 35.5
    bx1 = bx0 + 71.0
    by1 = -20.0
    by0 = by1 - 110.0
    bf = max(surf(bx0, bx1, by0, by1), 0.0) + 0.5 + 1.6 + 0.2
    top = D["TOP"] - 1.6 - 0.4
    return {"battery_LF-H": dict(box=[bx0, bx1, by0, by1, bf, bf + 39], color="battery",
                                 part="BatterySpace LF-H1P6S4R2WRH-V1: LiFePO4 18650 4S3P 12.8 V 4.5 Ah 57.6 Wh, 110 x 39 x 71 (lies on its 110 x 71 face), "
                                      "500 g, 7 A PCM; PCM end toward A, leads out of the low end (photo)"),
            "LFH_leads": dict(box=[mx0 + 2.0, mx0 + 16.0, by0 - 6, by0, bf + 26, bf + 38], color="zone",
                              part="reserved: LF-H leads out of the low end, down to the fuse"),
            "fuse_10A": dict(box=[mx0 + 8, mx0 + 48, a_bot + 6, a_bot + 16, bf, bf + 13], color="bus",
                             part="inline ATO holder FHAC0001ZXJ + 10 A, on the battery + lead"),
            "harness_B": dict(box=[mx0 + 2.0, mx0 + 14.0, a_bot + 16, -16.5, bf + 39.6, top], color="zone",
                              part="reserved: fused + and - from the fuse over the battery to the Powerpole"),
            "powerpole_B": dict(box=[mx0, mx0 + 20.0, -16.4, -8.0, D["PP_F0"], D["PP_F0"] + 15.8], color="powerpole",
                                part="Anderson PP15/45 pair, pack half, potted in its inner wall at the top corner; mates along x"),
            "acc_fuse_B": dict(box=[mx0 + 16.0, mx0 + 48, a_bot + 6, a_bot + 16, bf + 13.1, 48.0], color="access",
                               part="access: pull the pack's ATO fuse with the pack lid off"),
            "acc_pp_B_leads": dict(box=[mx0 + 20.1, mx0 + 28.5, -16.4, -8.0, D["PP_F0"], D["PP_F0"] + 15.8], color="access",
                                   part="access: pack Powerpole crimp contacts and leads")}


# ---------------- solids ----------------
def boxsolid(b):
    x0, x1, y0, y1, f0, f1 = b
    return cq.Solid.makeBox(x1 - x0, y1 - y0, f1 - f0, cq.Vector(x0, y0, z(f1)))


def W(s):
    return cq.Workplane().add(s)


def rrect_prism(x0, x1, y0, y1, f0, f1, r):
    return cq.Workplane("XY").workplane(offset=z(f1)).center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0) \
        .extrude(f1 - f0).edges("|Z").fillet(r)


def outline_prism(pts, f0, f1, r):
    wp = cq.Workplane("XY").workplane(offset=z(f1)).polyline(pts).close().extrude(f1 - f0)
    return wp.edges("|Z").fillet(r) if r else wp


def slab_in(a_bot, t, f0=-20.0):
    """the kit's outer form shrunk by t (plan and back, back edge R_BACK - t): inner surface of a t-thick skin"""
    xm = D["A_HALF"] + D["SEAM"] + D["M_W"]
    return rrect_prism(-xm + t, xm - t, a_bot + t, D["Y_TOP"] - t, f0, D["TOP"] - t, D["R_OUT"] - t).faces("<Z").edges().fillet(D["R_BACK"] - t)


def a_outline(a_bot, grow=0.0):
    A, TB, TY, Yt = D["A_HALF"], D["TAB_W"], D["TAB_Y"], D["Y_TOP"]
    if TB <= 0:
        return [(-A + grow, Yt + 5), (A - grow, Yt + 5), (A - grow, a_bot - 5), (-A + grow, a_bot - 5)]
    return [(-A - TB + grow, Yt + 5), (A + TB - grow, Yt + 5), (A + TB - grow, TY + grow), (A - grow, TY + grow), (A - grow, a_bot - 5),
            (-A + grow, a_bot - 5), (-A + grow, TY + grow), (-A - TB + grow, TY + grow)]


def m_outline(a_bot, inset=0.0):
    A, TB, TY, Yt, S_ = D["A_HALF"], D["TAB_W"], D["TAB_Y"], D["Y_TOP"], D["SEAM"]
    xm = A + S_ + D["M_W"]
    if TB <= 0:
        return [(A + S_ + inset, a_bot - 5), (xm + 5, a_bot - 5), (xm + 5, Yt + 5), (A + S_ + inset, Yt + 5)]
    return [(A + S_ + inset, a_bot - 5), (xm + 5, a_bot - 5), (xm + 5, Yt + 5), (A + TB + S_ + inset, Yt + 5),
            (A + TB + S_ + inset, TY - S_ - inset), (A + S_ + inset, TY - S_ - inset)]


def pp_x():
    c = D["A_HALF"] + D["TAB_W"] / 2
    return c - 4.2, c + 4.2


def dilated(dish, r):
    """the dish grown by r: copies moved r along all 26 directions (+ itself). Needed because the dish has overhangs
    (the flank lips), so a single straight-back shift leaves the cavity reaching into them"""
    out = [dish]
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                if (i, j, k) == (0, 0, 0):
                    continue
                n = math.sqrt(i * i + j * j + k * k)
                for rr in (r, 0.6 * r):        # two shells: fills the gaps the 26 directions leave at sharp dish edges
                    out.append(dish.translate(cq.Vector(rr * i / n, rr * j / n, rr * k / n)))
    return out


def hf_columns(x0, x1, y0, y1, r=3.0, add=3.5, fmin=None, cell=2.0):
    """stepped columns over the measured dish heightfield, grown r sideways and `add` upward: anything cut by them
    stays >= min(r, add) from every dish surface seen from behind, even the paper-thin flank lips (which offset
    copies of the B-rep cannot clear). Runs of equal height along x are merged into one box."""
    from scipy.ndimage import maximum_filter
    fmin = D["FLOOR"] if fmin is None else fmin
    Sg = np.nan_to_num(S, nan=-50.0)
    k = int(np.ceil(r)) * 2 + 1
    yy, xx = np.mgrid[-(k // 2):k // 2 + 1, -(k // 2):k // 2 + 1]
    Sd = maximum_filter(Sg, footprint=(xx ** 2 + yy ** 2) <= r * r + 1e-9)
    boxes = []
    xs_ = np.arange(x0, x1, cell)
    for yc in np.arange(y0, y1, cell):
        iy = (YS >= yc - 0.5) & (YS <= yc + cell + 0.5)
        run = None
        for xc in xs_:
            ix = (XS >= xc - 0.5) & (XS <= xc + cell + 0.5)
            sub = Sd[np.ix_(iy, ix)]
            h = float(np.ceil((sub.max() if sub.size else -50.0) + add)) if sub.size else -50.0
            h = h if h > fmin else None
            if run and h == run[2] and abs(run[1] - xc) < 1e-6:
                run[1] = xc + cell
            else:
                if run and run[2] is not None:
                    boxes.append(boxsolid([run[0], run[1], yc, yc + cell, -10, run[2]]))
                run = [xc, xc + cell, h]
        if run and run[2] is not None:
            boxes.append(boxsolid([run[0], run[1], yc, yc + cell, -10, run[2]]))
    return cq.Compound.makeCompound(boxes), len(boxes)


def cut_seq(shape, tools):
    """one tool at a time (a single 27-tool boolean ran this 8 GB Mac out of memory)"""
    for t in tools:
        shape = shape.cut(t)
    return shape


def build_parts(dish_r, a_bot, P, MC):
    """clamshell parts: every shell splits at f SPLIT into a base (to the dish) and a lid that carries the whole rounded
    back edge, so the full cavity is open for assembly. A has two Powerpole tabs at its top corners; each pack is
    notched round its tab, drops on 12 mm low and slides 12 mm up the dish to mate."""
    T, A, Wl, SP = D["TOP"], D["A_HALF"], D["WALL"], D["SPLIT"]
    TB, TY = D["TAB_W"], D["TAB_Y"]
    xm = A + D["SEAM"] + D["M_W"]
    slab = rrect_prism(-xm, xm, a_bot, D["Y_TOP"], 0, T, D["R_OUT"]).faces("<Z").edges().fillet(D["R_BACK"])
    right = W(cq.Solid.makeBox(250, 600, 300, cq.Vector(0, -400, -200)))
    slab_r = slab.intersect(right)
    slab_r = slab_r.cut(W(dish_r)).cut(W(dish_r.translate(cq.Vector(0, 0, -0.5))))
    a_cut = outline_prism(a_outline(a_bot), -20, T + 5, D["R_IN"])
    m_cut = outline_prism(m_outline(a_bot), -20, T + 5, D["R_IN"])
    a_outer_r = slab_r.intersect(a_cut)
    m_outer = slab_r.intersect(m_cut)
    ENVELOPE["A"] = one(a_outer_r.union(a_outer_r.mirror("YZ")), "_env_A")
    ENVELOPE["B"] = one(m_outer, "_env_B")
    # A cavity: main box + tab box, floors cut to the dish, back edges rounded to the skin's inner surface
    # top wall 4.5 mm (2 mm extra): the dish's port-end flank edge is a sliver there that no offset cut can clear,
    # and this end carries the latch load
    cav = W(boxsolid([0, A - Wl, a_bot + Wl, D["Y_TOP"] - Wl - 2.0, -5, T - D["LID"]]))
    if TB > 0:
        cav = cav.union(W(boxsolid([A - Wl - 1, A + TB - Wl, TY + Wl, D["Y_TOP"] - Wl, -5, T - D["LID"]])))
    cav = W(cut_seq(one(cav, "_cavA0"), dilated(dish_r, D["SLOPE_FLOOR"])))     # floor >= 2.5 everywhere, under the flank lips too
    cav = cav.cut(W(boxsolid([-1, A + TB + 1, a_bot - 1, D["Y_TOP"] + 1, -10, D["FLOOR"]])))
    cols, n = hf_columns(0.0, A + TB + 2, a_bot - 2, D["Y_TOP"] + 2, r=D["SLOPE_FLOOR"], add=D["SLOPE_FLOOR"] + 0.5)
    cav = W(one(cav, "_cavA1").cut(*cols.Solids()))
    cav = cav.intersect(slab_in(a_bot, Wl))
    CAVITY["A"] = one(cav, "_cav_A")
    shell = a_outer_r.cut(cav)
    hi = W(boxsolid([-1, A + TB + 1, a_bot - 1, D["Y_TOP"] + 1, SP, T + 5]))
    lid_r = shell.intersect(hi)
    body_r = shell.cut(hi)
    adapter_r = body_r.intersect(W(boxsolid([0, A + TB, a_bot, D["Y_TOP"], -1, 3.0])))
    body_r = body_r.cut(W(boxsolid([0, A + TB, a_bot, D["Y_TOP"], -1, 3.0])))
    # parting-line groove 0.6 x 0.6 round the outside at the split; engraved panel line on the lid (old panel edge)
    groove = slab.cut(slab_in(a_bot, 0.6)).intersect(W(boxsolid([-xm - 1, xm + 1, a_bot - 1, D["Y_TOP"] + 1, SP - 0.6, SP + 0.01])))
    body_r = body_r.cut(groove)
    pi_ = D["PANEL_INSET"]
    line = rrect_prism(-A + pi_ - D["REVEAL"], A - pi_ + D["REVEAL"], a_bot + pi_ - D["REVEAL"], D["Y_TOP"] - pi_ + D["REVEAL"],
                       T - D["REVEAL_DEPTH"], T + 2, D["R_OUT"] - pi_ + D["REVEAL"]).cut(
        rrect_prism(-A + pi_, A - pi_, a_bot + pi_, D["Y_TOP"] - pi_, T - D["REVEAL_DEPTH"] - 1, T + 3, D["R_OUT"] - pi_))
    lid_r = lid_r.cut(line)
    # Powerpole window in the tab's bottom wall (mates along y)
    ppy0, ppy1 = -16.4, -8.0
    body_r = body_r.cut(W(boxsolid([A - Wl - 1, A + 1, ppy0 - 0.2, ppy1 + 0.2, D["PP_F0"] - 0.2, D["PP_F0"] + 16.0])))
    mir = lambda w: w.mirror("YZ")
    body = body_r.union(mir(body_r))
    panel = lid_r.union(mir(lid_r))
    adapter = adapter_r.union(mir(adapter_r))
    well = W(boxsolid([-27.3, 26.3, -40.3, -4.7, -1, 12.3]))
    body = body.cut(well)
    adapter = adapter.cut(well)
    # port bays (recessed clusters) and holes on the bottom face
    yb = a_bot
    bx0, bx1, bf0, bf1 = D["BAY_X"][0], D["BAY_X"][1], D["BAY_F"][0], D["BAY_F"][1]
    for sx in (1,):
        x0, x1 = sorted([sx * bx0, sx * bx1])
        bay = cq.Workplane("XZ").workplane(offset=-(yb + D["PORT_BAY_DEPTH"])).center((x0 + x1) / 2, z((bf0 + bf1) / 2)) \
            .rect(x1 - x0, bf1 - bf0).extrude(D["PORT_BAY_DEPTH"] + 2).edges("|Y").fillet(5)
        body = body.cut(bay)
    for p in P:
        hole = cq.Solid.makeCylinder(p["hole"] / 2, 10, cq.Vector(p["x"], yb - 2, z(p["f"])), cq.Vector(0, 1, 0))
        body = body.cut(W(hole))
    try:
        cutter, _ = logo_cutter(D["LOGO_W"], D["LOGO_DEPTH"], (0.0, D["LOGO_Y"], z(T)), (-1, 0, 0), (0, 0, -1))
        panel = W(one(panel, "A_panel").cut(*cutter.Solids()))
    except Exception as e:  # logo is cosmetic: never block the build
        print("logo skipped:", e)
    # module: cavity = outline inset 1.6 inside the inner skin, floor at the battery
    bat = MC["battery_LF-H"]["box"]
    mx0 = A + D["SEAM"]
    mcav = outline_prism(m_outline(a_bot, 1.6), bat[4] - 0.01, T - 1.6, 1.0).intersect(slab_in(a_bot, 1.6))
    mcav = W(cut_seq(one(mcav, "_cavB0"), dilated(dish_r, 0.5 + 1.6)))
    CAVITY["B"] = one(mcav, "_cav_B")
    mshell = m_outer.cut(mcav)
    mlid = mshell.intersect(W(boxsolid([mx0 - 1, xm + 1, a_bot - 1, D["Y_TOP"] + 1, SP, T + 5])))
    mbase = mshell.cut(W(boxsolid([mx0 - 1, xm + 1, a_bot - 1, D["Y_TOP"] + 1, SP, T + 5])))
    mbase = mbase.cut(groove)
    mline = rrect_prism(mx0 + pi_ - D["REVEAL"], xm - pi_ + D["REVEAL"], a_bot + pi_ - D["REVEAL"], D["Y_TOP"] - pi_ + D["REVEAL"],
                        T - D["REVEAL_DEPTH"], T + 2, D["R_OUT"] - pi_ + D["REVEAL"]).cut(
        rrect_prism(mx0 + pi_, xm - pi_, a_bot + pi_, D["Y_TOP"] - pi_, T - D["REVEAL_DEPTH"] - 1, T + 3, D["R_OUT"] - pi_))
    mlid = mlid.cut(mline)
    # thumb grip: five 1.2 mm grooves across the pack's low end (push here to slide it up)
    for i in range(5):
        y0 = a_bot + 20 + i * 4.0
        mlid = mlid.cut(W(boxsolid([mx0 + 20, xm - 20, y0, y0 + 1.2, T - 0.6, T + 1])))
    mbase = mbase.cut(W(boxsolid([mx0 - 1, mx0 + 2.6, ppy0 - 0.2, ppy1 + 0.2, D["PP_F0"] - 0.2, D["PP_F0"] + 16.0])))
    out = dict(A_body=body, A_panel=panel, adapter=adapter, module_R_base=mbase, module_R_panel=mlid,
               module_L_base=mir(mbase), module_L_panel=mir(mlid))
    return {k: one(v, k) for k, v in out.items()}


SOLID_COUNT = {}
ENVELOPE = {}
CAVITY = {}


def one(w, name):
    """the part as one shape; records how many solids the build really produced (checked later)"""
    sol = w.solids().vals() if isinstance(w, cq.Workplane) else w.Solids()
    SOLID_COUNT[name] = len(sol)
    if len(sol) == 1:
        return sol[0]
    return cq.Compound.makeCompound(sol)


def port_outer(p, yb):
    return cq.Solid.makeCylinder(p["od"] / 2, p["proud"] + D["PORT_BAY_DEPTH"], cq.Vector(p["x"], yb + D["PORT_BAY_DEPTH"], z(p["f"])),
                                 cq.Vector(0, -1, 0))


# ---------------- checks ----------------
def checks(parts, comps, extra=None):
    rows = []
    for n, s in parts.items():
        k = SOLID_COUNT.get(n, len(s.Solids()))
        rows.append(("valid single solid", n, s.isValid() and k == 1, f"{k} solid(s) built, {s.Volume()/1000:.1f} cm3"))
    sol = {k: boxsolid(v["box"]) for k, v in comps.items() if v["box"][5] > v["box"][4]}
    sol.update({k: v for k, v in (extra or {}).items() if k != "_bend"})
    worst, bad = 0.0, []
    allowed = {frozenset(("A:cable_eth", "A:starlink_cable_bay")), frozenset(("A:cable_dc", "A:starlink_cable_bay")),
               frozenset(("A:cable_dc", "A:acc_boost_terminals"))}   # the DC lead lands on the boost's terminal
    for (a, sa), (b, sb) in combinations(sol.items(), 2):
        if a.split(":")[0] != b.split(":")[0] or frozenset((a, b)) in allowed:
            continue
        v = sa.intersect(sb).Volume(); worst = max(worst, v)
        if v > 1e-3:
            bad.append(f"{a}/{b} {v:.1f}")
    rows.append(("component vs component", f"{len(sol)} parts", not bad, "; ".join(bad) or f"worst {worst:.3f} mm3"))
    hous = {"A": [parts["A_body"], parts["A_panel"], parts["adapter"]], "B": [parts["module_R_base"], parts["module_R_panel"]]}
    bad = []
    for k, s in sol.items():
        grp, nm = k.split(":")
        if nm.startswith("port_") or nm.startswith("powerpole"):
            continue
        for h in hous[grp]:
            v = s.intersect(h).Volume()
            if v > 1e-3:
                bad.append(f"{nm} {v:.1f} mm3")
    rows.append(("component vs housing", "every non-port part vs its shell, panel, adapter", not bad, "; ".join(bad)))
    bad = []
    for k, s in sol.items():
        grp, nm = k.split(":")
        if nm.startswith("port_") or nm == "starlink_well":
            continue
        env = ENVELOPE[grp]
        out = s.Volume() - s.intersect(env).Volume()
        if out > 1e-2:
            bad.append(f"{nm} {out:.1f} mm3 outside")
    rows.append(("component inside its housing", "every part within the outer envelope of A / its module", not bad, "; ".join(bad)))
    for k, v in comps.items():
        b = v["box"]
        if b[5] <= b[4]:
            continue
        su = surf(b[0], b[1], b[2], b[3])
        rows.append(("component vs dish (heightfield)", k, b[4] >= su + 2.0 or "starlink_well" in k, f"bottom {b[4]:.1f}, dish {su:.1f}"))
    # the cable bay must stay empty: nothing but the two Starlink cables may enter it
    bay = sol["A:starlink_cable_bay"]
    inb = [k.split(":")[1] for k, s in sol.items() if k.startswith("A:") and k not in ("A:starlink_cable_bay", "A:cable_eth", "A:cable_dc")
           and s.intersect(bay).Volume() > 1e-3]
    rows.append(("Starlink cable bay clear", "column over the plug well, f 29.6 to the panel", not inb, ", ".join(inb) or "only the two cables"))
    for nm, (od, R, mr) in (extra or {}).get("_bend", {}).items():
        rows.append(("cable bend radius", nm, R >= mr * od, f"R {R} mm for {od} mm OD = {R/od:.1f} x OD (cable's minimum {mr:.0f} x OD)"))
    for n in ("module_R_base", "module_R_panel", "module_L_base", "module_L_panel"):
        v = sum(parts[n].intersect(parts[h]).Volume() for h in ("A_body", "A_panel", "adapter"))
        rows.append(("module vs A", n, v < 1e-3, f"{v:.3f} mm3"))
    return rows


# ---------------- render ----------------
COL = dict(A=(.155, .165, .18), panel=(.185, .195, .21), adapter=(.12, .125, .13), mod=(.43, .44, .46), mpanel=(.47, .48, .50),
           dish=(.78, .79, .80), battery=(.93, .62, .16), pi=(.22, .62, .36), mppt=(.20, .45, .85), relay=(.80, .25, .22),
           sensor=(.62, .40, .80), bus=(.95, .80, .20), port=(.78, .79, .80), powerpole=(.85, .15, .15), zone=(.55, .75, .95),
           metal=(.70, .72, .75), cablebay=(.55, .85, .70), boost=(.30, .32, .36), cable_eth=(.15, .45, .80), cable_dc=(.10, .10, .10),
           wrap=(.13, .13, .14), access=(.98, .55, .85), cells=(.24, .48, .88), cell_caps=(.75, .76, .78), nickel=(.80, .80, .78), pcm=(.15, .50, .30), pcm_parts=(.12, .12, .12),
           polyswitch=(.95, .75, .15), lead_red=(.85, .12, .12), lead_black=(.08, .08, .08), lead_tip=(.20, .20, .20), label_white=(.96, .96, .95),
           label_yellow=(.95, .88, .25))


def polydata(shape, tol=0.2):
    verts, tris = shape.tessellate(tol, 0.25)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3)
        for i in t:
            cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(40); n.SplittingOn(); n.Update()
    return n.GetOutput()


def actor(shape, rgb, op=1.0, spec=.35, sp=40):
    m = vtk.vtkPolyDataMapper(); m.SetInputData(polydata(shape))
    a = vtk.vtkActor(); a.SetMapper(m)
    pr = a.GetProperty(); pr.SetColor(*rgb); pr.SetSpecular(spec); pr.SetSpecularPower(sp); pr.SetDiffuse(.9); pr.SetAmbient(.2)
    pr.SetInterpolationToPhong()
    pr.SetOpacity(op)
    return a


def render(actors, cam, path, size=(1500, 1000), ortho=None):
    ren = vtk.vtkRenderer(); ren.SetBackground(.975, .978, .982); ren.SetBackground2(.83, .85, .88); ren.GradientBackgroundOn()
    for a in actors:
        ren.AddActor(a)
    lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(.9); lk.SetKeyToFillRatio(1.9); lk.SetKeyToHeadRatio(2.4); lk.AddLightsToRenderer(ren)
    c = ren.GetActiveCamera(); c.SetPosition(*cam[0]); c.SetFocalPoint(*cam[1]); c.SetViewUp(*cam[2])
    if ortho:
        c.ParallelProjectionOn(); c.SetParallelScale(ortho)
    else:
        c.SetViewAngle(22)
    ren.ResetCameraClippingRange()
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(*size); w.SetMultiSamples(8); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    tmp = path.with_suffix(".png")
    png = vtk.vtkPNGWriter(); png.SetFileName(str(tmp)); png.SetInputConnection(f.GetOutputPort()); png.Write()
    Image.open(tmp).convert("RGB").save(path.with_suffix(".jpg"), quality=86)
    tmp.unlink()


def drawing(C, P, a_bot, MC, tag, CAB=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, FancyBboxPatch
    hx = lambda k: "#%02x%02x%02x" % tuple(int(255 * v) for v in COL[k])
    A, xm = D["A_HALF"], D["A_HALF"] + D["SEAM"] + D["M_W"]
    fig, ax = plt.subplots(figsize=(12, 8.2))
    ax.contourf(XS, YS, S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.22)
    ax.add_patch(Rectangle((-130, -149.5), 260, 299, fill=False, lw=1, ec="#777", ls="--"))
    ax.add_patch(FancyBboxPatch((-xm + D["R_OUT"], a_bot + D["R_OUT"]), 2 * xm - 2 * D["R_OUT"], D["Y_TOP"] - a_bot - 2 * D["R_OUT"],
                                boxstyle=f"round,pad={D['R_OUT']}", fill=False, lw=2.2, ec="#222"))
    for s in (1, -1):
        ax.plot([s * A, s * A], [a_bot, D["Y_TOP"]], c="#222", lw=1.2)
        ax.plot([s * (A + D["SEAM"])] * 2, [a_bot, D["Y_TOP"]], c="#222", lw=1.2)
    lab = {"starlink_well": "", "starlink_cable_bay": "Starlink\ncable bay\n(kept clear)", "battery_K157": "K157  84.5 Wh\n137 x 110 x 28",
           "pi_stack": "Pi 5 + NVMe\n+ Witty Pi", "pi_plug_room": "RJ45\nUSB", "relay_3click": "relay", "bme688": "BME\n688",
           "mppt_gv5": "GV-5\nMPPT", "mppt_header_room": "hdr", "bus_fuses": "bus\n6 fuses", "boost_24V": "24 V\nboost",
           "harness_L": "harn.", "desiccant": "desiccant", "powerpole_A_R": "PP", "powerpole_A_L": "PP"}
    order = [k for k in ("harness_under_battery", "battery_K157", "starlink_well", "starlink_cable_bay") if k in C]
    for k in order + [k for k in C if k not in order]:
        b = C[k]["box"]
        if b[5] <= b[4]:
            continue
        col = C[k]["color"]
        alpha = .22 if k == "battery_K157" else .5 if col in ("zone", "cablebay") else .85
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=hx(col), alpha=alpha, ec="k", lw=.4,
                               ls="--" if col == "cablebay" else "-"))
        if k in lab and lab[k]:
            ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, lab[k], ha="center", va="center", fontsize=7)
    for k, v in (CAB or {}).items():
        xy = np.array([[q[0], q[1]] for q in v["pts"]])
        ax.plot(xy[:, 0], xy[:, 1], c=hx(v["color"]), lw=v["od"] * .55, solid_capstyle="round", alpha=.9)
    ax.text(20, -50, "Ethernet", fontsize=7, color=hx("cable_eth"), ha="left")
    ax.text(30, -22, "Starlink DC", fontsize=7, color=hx("cable_dc"), ha="center")
    for s in (1, -1):
        for k, v in MC.items():
            b = v["box"]
            if b[5] <= b[4] and k != "foam_fill":
                continue
            x0, x1 = sorted([s * b[0], s * b[1]])
            ax.add_patch(Rectangle((x0, b[2]), x1 - x0, b[3] - b[2], fc=hx(v["color"]), alpha=.75, ec="k", lw=.4))
        ax.text(s * (A + D["SEAM"] + D["M_W"] / 2), -145, "B pack\nLF-H 57.6 Wh", ha="center", fontsize=8)
    for p in P:
        ax.text(p["x"], a_bot - 6 - (0 if p["f"] > 30 else 7), p["name"], ha="center", fontsize=6, rotation=0)
    ax.axhline(-149.5, c="k", ls=":", lw=.8)
    ax.annotate("", (-xm, a_bot - 24), (xm, a_bot - 24), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, a_bot - 32, f"{2*xm:.0f} wide x {D['Y_TOP']-a_bot:.0f} tall x {D['TOP']+13.0:.0f} deep incl. dish (dish 260 x 299)", ha="center", fontsize=9)
    ax.annotate("", (xm + 8, -149.5), (xm + 8, a_bot), arrowprops=dict(arrowstyle="<->"))
    ax.text(xm + 11, (a_bot - 149.5) / 2, f"{-149.5 - a_bot:.0f}", fontsize=8, va="center")
    ax.set_aspect("equal"); ax.set_xlim(-xm - 12, xm + 30); ax.set_ylim(a_bot - 40, 40); ax.grid(alpha=.12)
    ax.set_title("Inside the kit from behind (panels off), to scale, mm. Starlink cables rise in the clear bay and run over the battery")
    fig.tight_layout(); fig.savefig(IMG / f"{tag}_layout.png", dpi=95); plt.close(fig)


def real_batteries(C, MC):
    """the two exact packs (batteries_rev14 models) placed at their layout boxes; leads trimmed to 25 mm (the rest is a zone)"""
    import batteries_rev14 as BT
    k = C["battery_K157"]["box"]
    kp, _ = BT.build_K157(lead_len=5.5, lead_sign=1 if C["battery_K157"].get("rot") else -1)
    kc = ((k[0] + k[1]) / 2, (k[2] + k[3]) / 2, z((k[4] + k[5]) / 2))
    if C["battery_K157"].get("rot"):
        A_ = BT.placed(kp, [(0, -1, 0), (-1, 0, 0), (0, 0, -1)], kc)      # 137 down the dish, PCM side -> +x, leads at the low corner
    else:
        A_ = BT.placed(kp, [(-1, 0, 0), (0, 1, 0), (0, 0, -1)], kc)      # PCM side -> -y, lead corner -> +x
    b = MC["battery_LF-H"]["box"]
    lp, _ = BT.build_LFH(lead_len=18.0)
    bc = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, z((b[4] + b[5]) / 2))
    BR = BT.placed(lp, [(0, 1, 0), (0, 0, -1), (-1, 0, 0)], bc)          # PCM end -> A, leads -> low end
    bcl = (-bc[0], bc[1], bc[2])
    BL = BT.placed(lp, [(0, 1, 0), (0, 0, 1), (1, 0, 0)], bcl)           # left module: same pack turned, not mirrored
    return A_, BR, BL


def bat_actors(parts, cut=False, show_cells=False):
    out = []
    for kk, v in parts.items():
        if kk == "wrap":
            op = .16 if cut else 1.0
        else:
            op = 1.0
            if not cut and kk in ("cell_caps", "nickel", "pcm", "pcm_parts", "polyswitch"):
                continue
            if not cut and kk == "cells" and not show_cells:
                continue
        for sh in v:
            out.append(actor(sh, COL[kk], op, spec=.5 if kk in ("wrap", "cells") else .3))
    return out


def k157_focus(d, parts, C, KA, cables, CAB, a_bot, tag):
    """the CU-K157-V2 on the back of the dish: ghosted kit, exploded fitting view, and a to-scale section with clearances"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    dish_a = actor(d, COL["dish"], spec=.15)
    real = [v for kk, v in C.items() if v["box"][5] > v["box"][4] and v["color"] not in ("zone", "access", "cablebay") and kk != "battery_K157"]
    ghost = [actor(parts[n], COL["A"], .10) for n in ("A_body", "adapter")] + [actor(parts[n], COL["mod"], .08) for n in ("module_R_base", "module_L_base")]
    faint = [actor(boxsolid(v["box"]), COL[v["color"]], .22) for v in real]
    cab = [actor(cables[f"A:{kk}"], COL[v["color"]], spec=.5) for kk, v in CAB.items()]
    render([dish_a] + ghost + faint + bat_actors(KA) + cab, ((260, -380, -520), (0, -100, -30), (0, 1, 0)), IMG / f"{tag}_k157_ghost.jpg")
    up = lambda sh, dz: sh.translate(cq.Vector(0, 0, -dz))
    KAx = {kk: [up(sh, 55) for sh in v] for kk, v in KA.items()}
    solid = [actor(boxsolid(v["box"]), COL[v["color"]]) for v in real]
    ex = [dish_a, actor(parts["A_body"], COL["A"]), actor(parts["adapter"], COL["adapter"]), actor(up(parts["A_panel"], 125), COL["panel"], .55),
          actor(parts["module_R_base"], COL["mod"]), actor(parts["module_L_base"], COL["mod"])] + solid + bat_actors(KAx)
    render(ex, ((380, -470, -620), (0, -100, -70), (0, 1, 0)), IMG / f"{tag}_k157_exploded.jpg")
    # section through x = 0 (y-f plane) and plan clearances
    k = C["battery_K157"]["box"]
    top_in = D["TOP"] - D["LID"]
    pi = C["pi_stack"]["box"]
    bay = C["starlink_cable_bay"]["box"]
    A = D["A_HALF"]
    gaps = dict(lid=top_in - k[5], pi=pi[0] - k[1], cable_bay=bay[0] - k[1], side_wall=k[0] - (-A + D["WALL"]),
                top_wall=(D["Y_TOP"] - D["WALL"] - 2.0) - k[3], dish=k[4] - surf(k[0], k[1], k[2], k[3]))
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 10.5), gridspec_kw=dict(height_ratios=[1, 1.5]))
    xc = (k[0] + k[1]) / 2
    ys = YS[(YS >= a_bot - 5) & (YS <= 5)]
    for xx, ls, lab in ((xc, "-", f"dish back at x = {xc:.0f} (battery centre)"), (k[0], ":", f"dish back at x = {k[0]:.0f} (battery's outer edge)")):
        j = int(np.argmin(abs(XS - xx)))
        prof = [S[int(np.argmin(abs(YS - y))), j] for y in ys]
        ax.plot(ys, prof, ls, c="#777", lw=1.2, label=lab)
    ax.fill_between([-149.5, 5], -13, 0, color="#ccd", alpha=.35, lw=0)
    ax.text(-75, -7, "Starlink Mini (dish)", ha="center", fontsize=8, color="#556")
    ax.add_patch(Rectangle((a_bot, 0), D["Y_TOP"] - a_bot, D["TOP"], fill=False, ec="#222", lw=1.2))
    ax.axhline(top_in, c="#222", lw=.6, ls="--")
    ax.add_patch(Rectangle((k[2], k[4]), k[3] - k[2], 28, fc="#2a2c30", ec="k"))
    ax.text((k[2] + k[3]) / 2, k[4] + 14, "CU-K157-V2  (137 long here, 28 thick)", color="white", ha="center", va="center", fontsize=9)
    ax.annotate(f"{gaps['lid']:.1f} mm to the lid", ((k[2] + k[3]) / 2, k[5]), ((k[2] + k[3]) / 2 - 10, 64), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=.6))
    ax.annotate(f"{gaps['dish']:.1f} mm above the dish slope", (k[2] + 30, k[4]), (k[2] + 10, 12), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=.6))
    ax.set_xlim(a_bot - 8, 8); ax.set_ylim(-14, 70); ax.set_aspect("equal"); ax.legend(fontsize=7, loc="lower left")
    ax.set_xlabel("y along the dish, mm (0 = dish centre, -149.5 = bottom edge)"); ax.set_ylabel("height above recess floor, mm")
    ax.axvline(-149.5, c="k", ls=":", lw=.7)
    ax.set_title("Side section through the battery: it lies flat on the dish's raised left side, under the lid", fontsize=10)
    ax2.contourf(XS, YS, S, levels=np.arange(-2, 25, 2), cmap="Greys", alpha=.2)
    ax2.add_patch(Rectangle((-A, a_bot), 2 * A, D["Y_TOP"] - a_bot, fill=False, ec="#222", lw=1.2))
    for kk, v in C.items():
        b = v["box"]
        if b[5] <= b[4] or v["color"] in ("zone", "access") or kk == "battery_K157":
            continue
        ax2.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=hx_(COL[v["color"]]), alpha=.45 if v["color"] == "cablebay" else .7, ec="k", lw=.4))
    ax2.add_patch(Rectangle((k[0], k[2]), k[1] - k[0], k[3] - k[2], fc="#2a2c30", alpha=.9, ec="k"))
    for i in range(4):
        x0 = k[1] - 0.8 - 2.6 - (i + 1) * 26.4
        for sy in (-1, 1):
            ax2.add_patch(Rectangle((x0, (k[2] + k[3]) / 2 + sy * 33.3 - 32.7), 26.4, 65.4, fill=False, ec="#666", lw=.5))
    ax2.add_patch(Rectangle((k[1] - 2.4, (k[2] + k[3]) / 2 - 60), 1.6, 120, fc=hx_(COL["pcm"])))
    ly = (k[2] + k[3]) / 2 - 59.5
    ax2.plot([k[1], k[1] + 3, k[1] + 3], [ly - 1.6, ly - 1.6, -45], c="#d22", lw=1.4)
    ax2.plot([k[1], k[1] + 4.5, k[1] + 4.5], [ly + 1.6, ly + 1.6, -45], c="#111", lw=1.4)
    for kk, v in CAB.items():
        xy = np.array([[q[0], q[1]] for q in v["pts"]])
        ax2.plot(xy[:, 0], xy[:, 1], c=hx_(COL[v["color"]]), lw=2.4)
    ax2.text((k[0] + k[1]) / 2, (k[2] + k[3]) / 2, "K157\n8 x 26650 inside\n137 x 110 x 28\n751 g", color="white", ha="center", va="center", fontsize=9)
    ax2.text(k[1] + 8, ly - 4, "leads -> inline F1 10 A fuse\nin the gap, then 14AWG to the bus", fontsize=6.5)
    ax2.text(k[0] + 2, k[3] + 3, f"{gaps['top_wall']:.1f} to top wall", fontsize=7)
    ax2.text(k[1] + 1, -120, f"{gaps['pi']:.1f}", fontsize=8)
    ax2.axhline(-149.5, c="k", ls=":", lw=.7)
    ax2.set_xlim(-A - 8, A + 8); ax2.set_ylim(a_bot - 6, 6); ax2.set_aspect("equal")
    ax2.set_title("Plan from behind, lid off (mirrored as seen from the tree). Gaps in mm", fontsize=10)
    fig.tight_layout(); fig.savefig(IMG / f"{tag}_k157_section.png", dpi=100); plt.close(fig)
    return {kk: round(float(v), 2) for kk, v in gaps.items()}


def hx_(rgb):
    return "#%02x%02x%02x" % tuple(int(255 * v) for v in rgb)


def battery_renders():
    import batteries_rev14 as BT
    for key, fn, cams in (("K157", BT.build_K157, ((260, -300, 230), (0, -20, 0), (0, 0, 1))),
                          ("LFH", BT.build_LFH, ((-200, 270, 170), (-25, 0, 0), (0, 0, 1)))):
        parts, _ = fn()
        render(bat_actors(parts, show_cells=(key == "LFH")), cams, IMG / f"bat_{key}_r_ext.jpg", size=(1200, 860))
        render(bat_actors(parts, cut=True), cams, IMG / f"bat_{key}_r_cut.jpg", size=(1200, 860))


def main(tag="it1", export=False):
    lay = json.loads(LAYOUT.read_text())
    C, P, inner_bot, CAB = components()
    a_bot = inner_bot - D["WALL"]
    mx0 = D["A_HALF"] + D["SEAM"]
    MC = module_components(a_bot, mx0)
    d = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
    dish_r = d.intersect(cq.Solid.makeBox(140, 320, 60, cq.Vector(0, -160, -40)))
    parts = build_parts(dish_r, a_bot, P, MC)
    comps = {f"A:{k}": v for k, v in C.items()}
    comps.update({f"B:{k}": v for k, v in MC.items()})
    cables = {f"A:{k}": tube(v["pts"], v["R"], v["od"]) for k, v in CAB.items()}
    extra = dict(cables)
    extra["_bend"] = {k: (v["od"], v["R"], v["minR"]) for k, v in CAB.items()}
    rows = checks(parts, comps, extra)
    for k, s_ in cables.items():
        rows.insert(0, ("valid single solid", k, s_.isValid(), f"swept cable, {s_.Volume()/1000:.1f} cm3"))
    KA, BR, BL = real_batteries(C, MC)
    own = {"battery_K157": ("A", KA, ("battery_K157", "K157_leads")), "battery_LFH_R": ("B", BR, ("battery_LF-H", "LFH_leads"))}
    hous = {"A": [parts["A_body"], parts["A_panel"], parts["adapter"]], "B": [parts["module_R_base"], parts["module_R_panel"]]}
    for nm, (g, bp, mine) in own.items():
        solids = [sh for v in bp.values() for sh in v]
        comp = cq.Compound.makeCompound(solids)
        vh = sum(comp.intersect(h).Volume() for h in hous[g])
        others = [(k, boxsolid(v["box"])) for k, v in comps.items() if k.startswith(g + ":") and k.split(":")[1] not in mine
                  and v["box"][5] > v["box"][4]] + [(k, v) for k, v in cables.items() if k.startswith(g + ":")]
        hit = [f"{k.split(':')[1]} {comp.intersect(o).Volume():.1f}" for k, o in others if comp.intersect(o).Volume() > 1e-3]
        rows.append(("real battery model (cells, wrap, PCM, lead stubs)", nm, vh < 1e-3 and not hit,
                     f"housing {vh:.3f} mm3; " + ("; ".join(hit) or "no part or zone touched")))
    fails = [r for r in rows if not r[2]]
    xm = mx0 + D["M_W"]
    nums = dict(overall=[round(2 * xm, 1), round(D["Y_TOP"] - a_bot, 1)], A_size=[2 * D["A_HALF"], round(D["Y_TOP"] - a_bot, 1)],
                module_size=[D["M_W"], round(D["Y_TOP"] - a_bot, 1)], back_plane_above_recess_floor=D["TOP"],
                depth_incl_dish=round(D["TOP"] + 13.02, 1), past_each_dish_side=round(xm - 130, 1),
                hang_below_bottom_edge=round(-149.5 - a_bot, 1), energy_Wh=round(84.5 + 2 * 57.6, 1),
                battery_mass_kg=round((751 + 2 * 500) / 1000, 2), checks=len(rows), failures=len(fails))
    lay["product"] = dict(design=D, A_components=C, module_R_components=MC, ports=P, a_bottom_y=a_bot, numbers=nums,
                          starlink_cables={k: dict(v, pts=[list(map(float, q)) for q in v["pts"]]) for k, v in CAB.items()},
                          status="concept: every component modelled, Starlink cable bay + cables, real battery models; "
                                 "no seals, bosses, rails, latch teeth; harness as zones")
    LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    rep = [f"# rev14 product concept ({tag}): checks", "", f"{len(rows)} checks, {len(fails)} failures.", "",
           "| group | item | result | detail |", "| --- | --- | --- | --- |"] + \
          [f"| {g} | {i} | {'PASS' if ok else '**FAIL**'} | {dt} |" for g, i, ok, dt in rows]
    (ROOT / "reports" / "rev14").mkdir(parents=True, exist_ok=True)
    (ROOT / "reports" / "rev14" / "checks_product.md").write_text("\n".join(rep) + "\n")
    print(json.dumps(nums))
    for r in fails:
        print("FAIL", r)
    IMG.mkdir(parents=True, exist_ok=True)
    drawing(C, P, a_bot, MC, tag, CAB)
    mir = lambda s: s.mirror("YZ")
    dish_a = actor(d, COL["dish"], spec=.15)
    ports = [actor(port_outer(p, a_bot), COL["port"], spec=.7, sp=60) for p in P]
    shell_closed = [actor(parts["A_body"], COL["A"]), actor(parts["A_panel"], COL["panel"]), actor(parts["adapter"], COL["adapter"]),
                    actor(parts["module_R_base"], COL["mod"]), actor(parts["module_R_panel"], COL["mpanel"]),
                    actor(parts["module_L_base"], COL["mod"]), actor(parts["module_L_panel"], COL["mpanel"])]
    real = bat_actors(KA) + bat_actors(BR, show_cells=True) + bat_actors(BL, show_cells=True)
    skip = ("battery_K157", "battery_LF-H")
    inside = [actor(boxsolid(v["box"]), COL[v["color"]], .35 if v["color"] in ("zone", "cablebay") else 1.0)
              for k, v in C.items() if v["box"][5] > v["box"][4] and k not in skip and v["color"] != "access"]
    for k, v in MC.items():
        if v["box"][5] > v["box"][4] and k not in skip and v["color"] != "access":
            b = boxsolid(v["box"]); op = .35 if v["color"] == "zone" else 1.0
            inside += [actor(b, COL[v["color"]], op), actor(mir(b), COL[v["color"]], op)]
    cab = [actor(cables[f"A:{k}"], COL[v["color"]], spec=.5) for k, v in CAB.items()]
    open_ = [actor(parts["A_body"], COL["A"]), actor(parts["adapter"], COL["adapter"]), actor(parts["module_R_base"], COL["mod"]),
             actor(parts["module_L_base"], COL["mod"])]
    render([dish_a] + shell_closed + ports, ((360, -520, -560), (0, -95, -30), (0, 1, 0)), IMG / f"{tag}_r1_hero.jpg")
    render([dish_a] + shell_closed + ports, ((420, 260, -640), (0, -60, -40), (0, 1, 0)), IMG / f"{tag}_r0_beauty.jpg")
    render([dish_a] + shell_closed + ports, ((-240, -620, -330), (0, -110, -30), (0, 1, 0)), IMG / f"{tag}_r2_low.jpg")
    render([dish_a] + open_ + inside + real + cab + ports, ((250, -420, -600), (0, -95, -30), (0, 1, 0)), IMG / f"{tag}_r3_open.jpg")
    render([dish_a] + open_ + inside + real + cab + ports, ((0, -100, -900), (0, -100, -20), (0, 1, 0)), IMG / f"{tag}_r3b_open_top.jpg", ortho=150)
    render([dish_a] + open_ + inside + real + cab, ((-150, 130, -330), (0, -45, -30), (0, 1, 0)), IMG / f"{tag}_r6_cablebay.jpg")
    render([dish_a] + shell_closed + ports, ((0, -40, -900), (0, -40, -20), (0, 1, 0)), IMG / f"{tag}_r4_back.jpg", ortho=185)
    render([dish_a] + shell_closed + ports, ((0, -900, -40), (0, -150, -40), (0, 0, -1)), IMG / f"{tag}_r5_bottom.jpg", size=(1500, 600), ortho=115)
    kg = k157_focus(d, parts, C, KA, cables, CAB, a_bot, tag)
    lay = json.loads(LAYOUT.read_text()); lay["product"]["k157_gaps"] = kg; LAYOUT.write_text(json.dumps(lay, indent=1, default=float))
    print("k157 gaps", kg)
    battery_renders()
    if export:
        STEPDIR.mkdir(parents=True, exist_ok=True)
        asm = cq.Assembly()
        for k, s in parts.items():
            cq.exporters.export(W(s), str(STEPDIR / f"rev14_{k}.step"))
            asm.add(s, name=k)
        for k, v in comps.items():
            if v["box"][5] > v["box"][4] and k.split(":")[1] not in skip:
                b = boxsolid(v["box"])
                asm.add(b, name=k.replace(":", "_"))
                if k.startswith("B:"):
                    asm.add(mir(b), name=k.replace(":", "_") + "_L")
        for k, s_ in cables.items():
            asm.add(s_, name=k.replace(":", "_"))
        for nm, bp in (("battery_K157", KA), ("battery_LFH_R", BR), ("battery_LFH_L", BL)):
            for kk, v in bp.items():
                for i, sh in enumerate(v):
                    asm.add(sh, name=f"{nm}_{kk}_{i}")
        asm.save(str(STEPDIR / "rev14_product_assembly.step"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "it1", export="--export" in sys.argv)
