"""Battery fit tests: write each variant's layout JSON (authoring helper).

Each tests/battery_fit/<variant>/layout.json is a copy of rev10/layout.json (left as it is) plus:
  * edits to the copy: the boost is the 75 x 50 x 25 potted reserve, GV-5 and the optional USB WiFi zones are removed,
    the PV gland is the M12 blanking plug of the future solar port
  * a "fit" block: A's width and depth, the packs' size, every battery (body, exit, leads, foam), every bought part
    and reserved zone placed for that battery, and the orientation study
The build, checks, metrics and views read only the JSON. This script is where the numbers are worked out from
batteries.json and the clearance rules, so a change of battery or rule is made here and the JSONs are rewritten.

Frames: dish frame x, y (CLAUDE.md 4); depth is 't' = mm below A's top face (the dish side, h) or 'u' = mm up from the
common underside (A's cover and the packs' floors, h = D). Zones are [x0, x1, y0, y1, ref, d0, d1], as rev10.

Run: .venv/bin/python tests/battery_fit/common/make_layouts.py
"""
import copy
import itertools
import json
from pathlib import Path

FIT = Path(__file__).resolve().parent.parent
ROOT = FIT.parent.parent
REV10 = json.loads((ROOT / "rev10" / "layout.json").read_text())
BAT = json.loads((FIT / "batteries.json").read_text())

CL = BAT["meta"]["clearance_mm"]
OD = BAT["meta"]["wire_od_mm"]
Y_TAIL, Y_TIP, GAP, PW = -192.5, -2.0, 1.0, 1.6            # rev10 (layout_p1): A tail, A tip, A-pack gap, pack wall
PACK_TOP_H = 12.7
PACK_REAR_ROOM, PACK_FRONT_ROOM = 20.0, 8.0                 # rev10 pack: lead/fuse room behind the battery, lid-screw room ahead
LID_STACK = PACK_TOP_H + PW + 0.2                           # pack lid (h 12.7..14.3) + bond: inner top at h 14.5
DISH = dict(x=130.0, y0=-149.5, y1=149.5, back_z=-30.1, brief_w=298.5, brief_h=259.0)
REV10_ENV = dict(x_out=136.4, y_tail=-192.5, y_top=0.0)     # accepted envelope (Adi, 9 Nov): rev10's own overhangs
PLUG = BAT["batteries"]["v3_talentcell_lf4011"]["plug"]


def lead_room(awg):
    """Room past the exit face for a 90 deg bend: 3 straight + R (3 x OD) + OD/2, plus 1 mm to the next wall."""
    od = OD[awg]
    return round(3.0 + 3 * od + od / 2 + 1.0, 1)


def u_(D, t):
    return D - t


# ---------------------------------------------------------------- common A contents (rev10 positions unless noted)
def common_parts(D, ax):
    P = []

    def add(name, kind, zone, mass=0.0, part="", status="", shape="box"):
        P.append(dict(name=name, kind=kind, zone=zone, mass_g=mass, part=part, status=status, shape=shape))
    add("heat plate", "install", [-62.0, 62.0, -130.5, -58.5, "u", 3.0, 6.0], 0.0, "rev10 124 x 72 x 3 aluminium plate, bonded over the cover window", "rev10", shape="plate")
    add("boost thermal pad", "install", [-60.0, 15.0, -112.0, -62.0, "u", 6.0, 6.5], 3.0, "0.5 mm thermally conductive pad", "ESTIMATE")
    add("boost 12 to 24 V (potted, reserved box)", "install", [-60.0, 15.0, -112.0, -62.0, "u", 6.5, 31.5], 150.0,
        "potted 12 V to 24 V boost: box reserved 75 x 50 x 25 (Adi: exact size when it arrives)", "RESERVE; mass ESTIMATE (94 cm3 at about 1.6 g/cm3)")
    add("Relay 3 Click", "install", [-28.6, 28.6, -165.0, -139.6, "u", 3.0, 25.0], 20.0,
        "MIKROE-3357 Relay 3 Click (sealed SRD relays), rev10 part; moved 5 mm toward the tail", "rev10", shape="relay")
    for i, (x0, u0) in enumerate(((-44.0, 3.0), (-25.0, 3.0), (-44.0, 11.6), (-25.0, 11.6))):
        add(f"WAGO 221-415 #{i + 1}", "install", [x0, x0 + 18.6, -56.0, -26.1, "u", u0, u0 + 8.5], 6.5,
            "WAGO 221-415 5-way lever connector (2 on +, 2 on -)", "width 29.9 VENDOR; 18.6 x 8.5 ESTIMATE")
    for i, y0 in enumerate((-54.0, -38.0)):
        add(f"ATO fuse holder A{i + 1}", "install", [-44.0, -2.0, y0, y0 + 14.0, "u", 20.5, 35.5], 10.0,
            "inline ATO holder (Littelfuse FHAC0001ZXJ class)", "42 x 14 x 15 ESTIMATE (rev10)")
    add("BME688 breakout", "install", [11.5, 30.5, -36.5, -17.5, "u", 12.0, 17.0], 2.0, "Adafruit BME688 in the cover's sensor chamber", "rev10")
    add("Pi stack", "install", [-47.5, 40.5, -190.3, -128.3, "t", 4.0, 44.0], 123.0,
        "Pi 5 8 GB + NVMe Base + 2 TB SSD + Witty Pi 5 HAT+ (rev10 envelope 90 x 62 x 40, hung from the top floor)", "rev10")
    add("Pi plug room", "connector", [40.5, 54.5, -190.3, -128.3, "t", 4.0, 44.0], 0.0, "right-angle RJ45 / USB / USB-C", "rev10")
    add("Starlink DC lead + glands", "connector", [-30.0, 30.0, -38.0, -6.0, "t", 15.0, 45.0], 0.0,
        "Starlink DC lead out through the M12 gland in the well cover (rev10 zone, in 't' so it stays under the well)", "rev10")
    return P


def fuse_holders_rest(variant, D):
    """The other three A fuse holders (B left, B right, boost; rev10 had five). Where they go depends on the battery."""
    if variant == "v1_r567_stick":                         # the stick stands on the plate's right strip: under the Pi instead
        return [[-21.0, 21.0, y0, y0 + 14.0, "u", 45.0, 60.0] for y0 in (-173.0, -158.0, -143.0)]
    return [[18.0, 60.0, y0, y0 + 14.0, "u", 6.0, 21.0] for y0 in (-128.0, -112.0, -96.0)]


# ---------------------------------------------------------------- batteries
def battery(name, body, chamfer_axis, chamfer, exit_, foam_faces, mass, where):
    return dict(name=name, body=body, chamfer_axis=chamfer_axis, chamfer=chamfer, exit=exit_, foam_faces=foam_faces,
                mass_g=mass, where=where)


def variant_v0():
    b = BAT["batteries"]["v0_rev10_brick"]
    l, w, t = b["dims_mm"]
    lr = lead_room("18AWG")
    ax = 79.0                                           # A widened 3.4 mm a side so the PCM end has bend room (see study)
    D = 103.0
    # A: brick flat across x, 56 along y, 65 deep; PCM end (leads) at -x with a lead room to the wall
    xi = ax - 2.0
    x0 = -xi + lr
    bA = [x0, x0 + l, -128.3 + CL, -128.3 + CL + w, "t", 2.0 + CL, 2.0 + CL + t]
    exA = dict(face="-x", at=[x0, (bA[2] + bA[3]) / 2, "t", 2.0 + CL + t / 2], bend_to="+y", run=8.0, awg="18AWG", pairs=1)
    # pack: upright (56 across, 140 along y, 65 deep); leads out of the rear end face into the 20 mm rear room
    px0 = ax + GAP + PW
    x_out = round(px0 + CL + w + CL + PW, 2)
    yb0 = Y_TAIL + PW + PACK_REAR_ROOM + CL
    bR = [px0 + CL, px0 + CL + w, yb0, yb0 + l, "u", PW + CL, PW + CL + t]
    pack_front = round(yb0 + l + CL + PACK_FRONT_ROOM + PW, 2)
    exR = dict(face="-y", at=[px0 + CL + w / 2, yb0, "u", PW + CL + t / 2], bend_to="-u", run=15.0, awg="18AWG", pairs=1)
    fuseR = [px0 + 3.0, px0 + 45.0, Y_TAIL + PW + 2.0, Y_TAIL + PW + 16.0, "u", 50.0, 65.0]
    return dict(A_X=ax, D=D, X_OUT=x_out, PACK_FRONT=pack_front,
                batt_A=battery("A battery", bA, "t", b["corner_chamfer_mm"], exA, ["+x", "-y", "+y", "+t"], b["mass_g"],
                               "A: flat across A (140 along x, 56 along y, 65 deep), in rev10's brick bay between the Pi and the tip, over the boost"),
                batt_R=battery("pack battery", bR, "u", b["corner_chamfer_mm"], exR, ["+x", "-x", "+y"], b["mass_g"],
                               "pack: upright as rev10 (56 across, 140 along the slide, 65 deep), leads into the rear room"),
                pack_fuse=fuseR, pack_foam_top=True)


def variant_v1():
    b = BAT["batteries"]["v1_r567_stick"]
    l, w, t = b["dims_mm"]
    lr = lead_room("18AWG")
    ax = 75.6
    px0 = ax + GAP + PW
    # pack: 28 across, 72 along y, 210 deep (standing); leads out of the bottom end into a floor lead room
    inner_depth = lr + l + CL                           # floor room + battery + 2 under the lid
    D = round(inner_depth + PW + LID_STACK, 1)          # 239.9
    D = float(round(D + 0.4))
    x_out = round(px0 + CL + t + CL + PW, 2)
    yb0 = Y_TAIL + PW + PACK_REAR_ROOM + CL
    bR = [px0 + CL, px0 + CL + t, yb0, yb0 + w, "u", PW + lr, PW + lr + l]
    pack_front = round(yb0 + w + CL + PACK_FRONT_ROOM + PW, 2)
    exR = dict(face="-u", at=[px0 + CL + t / 2, yb0 + w / 2, "u", PW + lr], bend_to="-y", run=20.0, awg="18AWG", pairs=1)
    fuseR = [px0 + 4.0, px0 + 18.0, Y_TAIL + PW + 2.0, Y_TAIL + PW + 17.0, "u", 20.0, 62.0]
    # A: standing on the plate's right strip (28 across, 72 along y, 210 deep), leads out of the top end under the top floor
    bA = [22.0, 22.0 + t, -128.3 + CL, -128.3 + CL + w, "t", 2.0 + lr, 2.0 + lr + l]
    exA = dict(face="-t", at=[22.0 + t / 2, (bA[2] + bA[3]) / 2, "t", 2.0 + lr], bend_to="-x", run=12.0, awg="18AWG", pairs=1)
    return dict(A_X=ax, D=D, X_OUT=x_out, PACK_FRONT=pack_front,
                batt_A=battery("A battery", bA, "t", b["corner_chamfer_mm"], exA, ["+x", "-x", "-y", "+y"], b["mass_g"],
                               "A: standing (210 deep) on the plate's right strip beside the boost, leads up under the top floor"),
                batt_R=battery("pack battery", bR, "u", b["corner_chamfer_mm"], exR, ["+x", "-x", "+y"], b["mass_g"],
                               "pack: standing (28 across, 72 along the slide, 210 deep), leads out of the floor end"),
                pack_fuse=fuseR, pack_foam_top=False)


def variant_v2():
    b = BAT["batteries"]["v2_k157_plate"]
    l, w, t = b["dims_mm"]
    lr = lead_room("18AWG")
    ax = 75.6
    px0 = ax + GAP + PW
    # pack: 28 across, 137 along y, 110 deep; worst case: all six wires out of a long edge = the bottom face here
    inner_depth = lr + w + CL
    D = float(round(inner_depth + PW + LID_STACK + 0.4))
    x_out = round(px0 + CL + t + CL + PW, 2)
    yb0 = Y_TAIL + PW + PACK_REAR_ROOM + CL
    bR = [px0 + CL, px0 + CL + t, yb0, yb0 + l, "u", PW + lr, PW + lr + w]
    pack_front = round(yb0 + l + CL + PACK_FRONT_ROOM + PW, 2)
    exR = dict(face="-u", at=[px0 + CL + t / 2, yb0 + 30.0, "u", PW + lr], bend_to="-y", run=24.0, awg="18AWG", pairs=3,
               pitch_axis="y", pitch=12.0)
    fuseR = [px0 + 4.0, px0 + 18.0, Y_TAIL + PW + 2.0, Y_TAIL + PW + 17.0, "u", 15.0, 57.0]
    # A: flat (110 across x, 137 along y, 28 deep) under the Pi layer, wires out of the +x long edge into a side room
    tA0 = 44.0 + 3.0
    bA = [-w / 2, w / 2, -190.5 + CL, -190.5 + CL + l, "t", tA0, tA0 + t]
    exA = dict(face="+x", at=[w / 2, -150.0, "t", tA0 + t / 2], bend_to="+y", run=30.0, awg="18AWG", pairs=3,
               pitch_axis="y", pitch=12.0)
    return dict(A_X=ax, D=D, X_OUT=x_out, PACK_FRONT=pack_front,
                batt_A=battery("A battery", bA, "t", b["corner_chamfer_mm"], exA, ["-x", "-y", "+y", "-t"], b["mass_g"],
                               "A: flat (110 across, 137 along y, 28 deep) below the Pi layer, from the tail wall to the tip; wires out of the +x edge"),
                batt_R=battery("pack battery", bR, "u", b["corner_chamfer_mm"], exR, ["+x", "-x", "+y", "-y"], b["mass_g"],
                               "pack: on edge (28 across, 137 along the slide, 110 deep); six wires out of the bottom edge (worst case)"),
                pack_fuse=fuseR, pack_foam_top=False,
                charge_ports=dict(A=[-60.0, 55.0], pack_u=95.0))


def variant_v3():
    b = BAT["batteries"]["v3_talentcell_lf4011"]
    l, w, t = b["dims_mm"]                              # 105, 90, 70
    room = PLUG["room_mm"]
    ax = 75.6
    px0 = ax + GAP + PW
    # pack: 70 across (+ plug room on the outboard face, worst case), 105 along y, 90 deep
    x_out = round(px0 + CL + t + room + PW, 2)
    yb0 = Y_TAIL + PW + PACK_REAR_ROOM + CL
    bR = [px0 + CL, px0 + CL + t, yb0, yb0 + l, "u", PW + CL, PW + CL + w]
    pack_front = round(yb0 + l + CL + PACK_FRONT_ROOM + PW, 2)
    plugR = dict(face="+x", at=[px0 + CL + t, yb0 + l / 2, "u", PW + CL + w / 2], cable_to="-y")
    # A: standing 90 deep, 105 across, 70 along y; port face toward the tip with the plug room ahead of it
    D = 128.0
    bA = [-l / 2, l / 2, -128.3 + CL, -128.3 + CL + t, "t", 2.0 + CL, 2.0 + CL + w]
    plugA = dict(face="+y", at=[0.0, bA[3], "t", 2.0 + CL + w / 2], cable_to="-x")
    fuseR = [px0 + 3.0, px0 + 45.0, Y_TAIL + PW + 2.0, Y_TAIL + PW + 16.0, "u", 60.0, 75.0]
    return dict(A_X=ax, D=D, X_OUT=x_out, PACK_FRONT=pack_front,
                batt_A=battery("A battery", bA, "t", b["corner_chamfer_mm"], dict(plug=plugA), ["-x", "+x", "-y"], b["mass_g"],
                               "A: standing (105 across, 70 along y, 90 deep) in the brick bay over the boost; barrel plug toward the tip"),
                batt_R=battery("pack battery", bR, "u", b["corner_chamfer_mm"], dict(plug=plugR), ["-x", "+y", "-y"], b["mass_g"],
                               "pack: 70 across + plug room, 105 along the slide, 90 deep; barrel plug on the outboard face (worst case)"),
                pack_fuse=fuseR, pack_foam_top=True)


def variant_v4():
    """v2's plate, A's battery flat and flush under A's top floor (as close to the dish as A allows); Pi stack moved under it.
    Packs as v2 (on edge, perpendicular to the dish). Adi, 9 Nov: overhang is fine."""
    s = variant_v2()
    b = BAT["batteries"]["v2_k157_plate"]
    l, w, t = b["dims_mm"]
    x1 = 53.0                                           # 110 across: 3 mm inboard of the adapter-screw bosses at (+-60, -140)
    tA0 = 10.0 + CL                                     # as close to the dish as A allows: 2 mm under the rear adapter-screw bosses (h 2..10)
    s["batt_A"] = battery("A battery", [-x1 + (2 * x1 - w), x1, -190.5 + CL, -190.5 + CL + l, "t", tA0, tA0 + t], "t", b["corner_chamfer_mm"],
                          dict(face="+x", at=[x1, -100.0, "t", tA0 + t / 2], bend_to="+y", run=30.0, awg="18AWG", pairs=3, pitch_axis="y", pitch=12.0),
                          ["-x", "-y", "+y", "+t"], b["mass_g"],
                          "A: flat against the dish side (110 across, 137 along y, 28 deep, 2 mm under the top floor); wires out of the +x edge")
    s["overrides"] = dict(
        pi=[-47.5, 40.5, -176.0, -114.0, "t", tA0 + t + CL, tA0 + t + CL + 40.0],
        pi_posts=False,
        relay=[-28.6, 28.6, -164.0, -138.6, "u", 3.0, 25.0],
        fuse_rest=[[21.0, 63.0, y0, y0 + 14.0, "u", 6.0, 21.0] for y0 in (-128.0, -112.0, -96.0)])
    return s


def variant_v5():
    """K157 plate, one layer: every part side by side in plan, nothing stacked on the battery (Adi, 9 Nov: limit the
    depth behind the dish; overhang past the dish is fine). A widened to +-100 and lengthened to y -310; the Pi stack
    (turned 90 deg) and the boost sit side by side in the front row, the battery flat against the dish across the rear,
    the small parts in the strips beside them. The ports move from the rear face to A's side walls ahead of the packs
    (the battery fills the rear). Packs: the plate flat too."""
    b = BAT["batteries"]["v2_k157_plate"]
    l, w, t = b["dims_mm"]                              # 137, 110, 28
    lr = lead_room("18AWG")
    ax, T = 100.0, -310.0
    D = 49.0                                            # Pi stack (40) hung from the top floor: 2 + 2 + 40 + 2 + 3
    px0 = ax + GAP + PW
    # A battery: flat against the dish (2 mm under the top floor), 110 across, 137 along y, wires out of the +x long edge
    bA = [-60.0, 50.0, T + 4.0, T + 4.0 + l, "t", 2.0 + CL, 2.0 + CL + t]
    exA = dict(face="+x", at=[50.0, T + 110.0, "t", 2.0 + CL + t / 2], bend_to="+y", run=30.0, awg="18AWG", pairs=3, pitch_axis="h", pitch=8.0)
    # pack: flat, 110 across (worst-case wire exit on the inboard long edge -> lead room inboard), 137 along y
    bx0 = px0 + lr
    x_out = round(bx0 + w + CL + PW, 2)
    yb0 = T + PW + PACK_REAR_ROOM + CL
    bR = [bx0, bx0 + w, yb0, yb0 + l, "u", PW + CL, PW + CL + t]
    pack_front = round(yb0 + l + CL + PACK_FRONT_ROOM + PW, 2)
    exR = dict(face="-x", at=[bx0, yb0 + 68.0, "u", PW + CL + t / 2], bend_to="-y", run=30.0, awg="18AWG", pairs=3, pitch_axis="h", pitch=8.0)
    fuseR = [px0 + 10.0, px0 + 52.0, T + PW + 2.0, T + PW + 16.0, "u", 3.0, 18.0]
    pi = [-51.0, 11.0, -165.0, -61.0, "t", 4.0, 44.0]   # turned 90 deg: 62 across, 104 along y incl. the plug room at the front
    board_x0, board_y0 = -48.0, -163.5                  # Pi 5 board 56 x 85; holes 3.5 / 61.5 from the end away from the USB
    holes = [(board_x0 + hx, board_y0 + hy) for hx in (3.5, 52.5) for hy in (3.5, 61.5)]

    def P(name, kind, zone, mass, part, status="ESTIMATE", shape="box"):
        return dict(name=name, kind=kind, zone=zone, mass_g=mass, part=part, status=status, shape=shape)
    parts = [
        P("heat plate", "install", [12.0, 64.0, -136.0, -58.0, "u", 3.0, 6.0], 0.0, "aluminium plate 54 x 78 x 3 under the boost (was 124 x 72)", shape="plate"),
        P("boost thermal pad", "install", [12.0, 62.0, -134.0, -60.0, "u", 6.0, 6.5], 3.0, "0.5 mm pad"),
        P("boost 12 to 24 V (potted, reserved box)", "install", [12.0, 62.0, -134.0, -60.0, "u", 6.5, 31.5], 150.0, "potted boost, 50 across x 75 along y x 25 (reserve)", "RESERVE"),
        P("Pi stack", "install", [pi[0], pi[1], pi[2], pi[3] - 14.0, "t", 4.0, 44.0], 123.0, "Pi 5 + NVMe Base + SSD + Witty Pi 5 HAT+, turned 90 deg, hung from the top floor"),
        P("Pi plug room", "connector", [pi[0], pi[1], pi[3] - 14.0, pi[3], "t", 4.0, 44.0], 0.0, "right-angle RJ45 / USB / USB-C, toward the tip"),
        P("Relay 3 Click", "install", [15.0, 72.0, -164.0, -139.0, "u", 3.0, 23.0], 20.0, "MIKROE-3357 Relay 3 Click", "rev10", shape="relay"),
        P("Starlink DC lead + glands", "connector", [-30.0, 4.0, -38.0, -6.0, "t", 15.0, 30.0], 0.0,
          "lead from the M12 gland at (-13, -22): 15 mm bend room, left of the sensor chamber (rev10's zone was 30 deep)"),
        P("BME688 breakout", "install", [11.5, 30.5, -36.5, -17.5, "u", 12.0, 17.0], 2.0, "rev10"),
    ]
    for i, (x0, y0, u0) in enumerate(((76.0, -170.0, 3.0), (76.0, -170.0, 11.6), (-94.6, -170.0, 3.0), (-94.6, -170.0, 11.6))):
        parts.append(P(f"WAGO 221-415 #{i + 1}", "install", [x0, x0 + 18.6, y0, y0 + 29.9, "u", u0, u0 + 8.5], 6.5, "WAGO 221-415"))
    for i, z in enumerate(([76.0, 90.0, -182.0, -140.0, "u", 20.5, 35.5], [-76.0, -62.0, -178.0, -136.0, "u", 3.0, 18.0],
                           [-76.0, -62.0, -178.0, -136.0, "u", 18.5, 33.5], [15.0, 57.0, -164.0, -150.0, "u", 20.5, 35.5],
                           [15.0, 57.0, -149.0, -135.0, "u", 20.5, 35.5])):
        parts.append(P(f"ATO fuse holder A{i + 1}", "install", z, 10.0, "inline ATO holder"))
    # six side ports (3 a side) ahead of the packs: on the diagonal wall at y -95 and the straight wall at y -124
    n = (147.0 / (147.0 ** 2 + 76.5 ** 2) ** 0.5, 76.5 / (147.0 ** 2 + 76.5 ** 2) ** 0.5)
    side_ports = []
    for sx, names in ((-1, ("breather vent M12", "solar port: M12 blanking plug", "IP67 USB-C bulkhead (AudioMoth)")),
                      (1, ("RP-SMA bulkhead (camera WiFi)", "12 mm IP67 LED button", "charge port M12 (A battery, sealed)"))):
        for nm, yy in ((names[0], -76.0), (names[1], -97.0)):
            xd = 43.5 + (-2.0 - yy) * 76.5 / 147.0
            side_ports.append(dict(name=nm, x=sx * xd, y=yy, u=25.0, axis=[sx * n[0], n[1], 0.0], hole_r=3.3 if "SMA" in nm else 6.0, nut_r=8.5, body_len=15.0))
        side_ports.append(dict(name=names[2], x=sx * ax, y=-124.0, u=31.0, axis=[sx * 1.0, 0.0, 0.0], hole_r=6.0, nut_r=8.5, body_len=15.0))
    return dict(A_X=ax, D=D, X_OUT=x_out, PACK_FRONT=pack_front, Y_TAIL=T, parts=parts, side_ports=side_ports,
                pi_holes=holes,
                batt_A=battery("A battery", bA, "t", b["corner_chamfer_mm"], exA, ["-x", "-y", "+y", "+t"], b["mass_g"],
                               "A: flat against the dish (110 across, 137 along y, 28 deep) across the rear, nothing over or under it"),
                batt_R=battery("pack battery", bR, "u", b["corner_chamfer_mm"], exR, ["+x", "+y", "-y", "-u"], b["mass_g"],
                               "pack: flat (110 across, 137 along the slide, 28 deep); wires out of the inboard long edge"),
                pack_fuse=fuseR, pack_foam_top=False, charge_ports=dict(A=None, pack_u=20.0))


SPECS = {"v0_rev10_brick": variant_v0, "v1_r567_stick": variant_v1, "v2_k157_plate": variant_v2, "v3_talentcell_lf4011": variant_v3,
         "v4_k157_flush": variant_v4, "v5_k157_one_layer": variant_v5}


# ---------------------------------------------------------------- orientation study (massing, before any CAD)
def pack_options(key, ax=75.6):
    """Every axis order of the battery in a side pack. Width across x, length along the slide, depth -> D needed."""
    b = BAT["batteries"][key]
    dims = dict(zip("lwt", b["dims_mm"]))
    exits = b["exit"]["faces"]
    plug = key.startswith("v3")
    extra = PLUG["room_mm"] if plug else lead_room(b["leads"][0]["awg"])
    out = []
    for perm in itertools.permutations("lwt"):
        across, along, deep = perm
        # worst case over the possible exit faces: the exit face's axis gets the extra room (along y the 20 mm rear room absorbs it)
        worst = None
        for f in exits:
            ax_ = f[-1]
            add_x = extra if ax_ == across else 0.0
            add_d = extra if ax_ == deep else 0.0
            add_y = max(0.0, extra - PACK_REAR_ROOM) if ax_ == along else 0.0
            cand = (add_x, add_y, add_d)
            if worst is None or sum(cand) > sum(worst):
                worst = cand
        width = (CL if worst[0] else 2 * CL) + dims[across] + worst[0] + 2 * PW   # the room replaces one clearance
        x_out = ax + GAP + width
        length = PW + PACK_REAR_ROOM + 2 * CL + dims[along] + worst[1] + PACK_FRONT_ROOM + PW
        y_front = Y_TAIL + length
        d_need = PW + (CL if worst[2] else 2 * CL) + dims[deep] + worst[2] + LID_STACK
        ok_w = x_out <= REV10_ENV["x_out"] + 1e-6
        ok_y = y_front <= REV10_ENV["y_top"]
        why = []
        if not ok_w:
            why.append(f"too wide: packs reach x {x_out:.1f} (rev10 136.4, dish 130)")
        if not ok_y:
            why.append(f"too long: pack front at y {y_front:.1f} crosses the dish's halfway line (y 0) (or the tail drops {y_front:.0f} mm below rev10's)")
        out.append(dict(across_x=f"{dims[across]:g}", along_slide=f"{dims[along]:g}", deep=f"{dims[deep]:g}",
                        pack_w=round(width, 1), x_out=round(x_out, 1), y_front=round(y_front, 1), D_needed=round(d_need, 1),
                        protrusion_behind_dish=round(d_need + 6.5 - 20.6, 1), rule_a=ok_w and ok_y, reject=why))
    out.sort(key=lambda r: (not r["rule_a"], r["D_needed"] if r["rule_a"] else r["x_out"] + max(0, r["y_front"]), r["D_needed"]))
    return out


A_STUDY = {
    "v0_rev10_brick": [
        dict(option="flat across x, 65 along y, 56 deep (rev10 orientation)", D_needed=94.0, rule_a=False,
             reject="the front corners hit the tip taper (inner wall at x 72.1 where y -61.3) once there is 2 mm round the brick, and the PCM end has 3.6 mm to the wall where the leads need 11.7 to bend"),
        dict(option="flat across x, 56 along y, 65 deep, A widened to +-79 (CHOSEN)", D_needed=103.0, rule_a=False,
             note="fits behind the tip taper and leaves 11.7 mm at the PCM end; A 6.8 mm wider than rev10; the packs are over the rev10 envelope anyway (2 mm clearance)"),
        dict(option="standing (140 deep)", D_needed=161.0, rule_a=False, reject="58 mm deeper than the chosen layout"),
        dict(option="140 along y", D_needed=None, rule_a=False, reject="140 + 2 + 2 + 11.7 lead room does not fit between the Pi stack (y -128.3) and the well"),
    ],
    "v1_r567_stick": [
        dict(option="flat along y (210 along y)", D_needed=None, rule_a=False, reject="A's inside is 186 mm long; the stick plus clearance and lead room is 226"),
        dict(option="flat across x", D_needed=None, rule_a=False, reject="A's inside is 147 mm wide"),
        dict(option="standing 210 deep on the plate's right strip (CHOSEN)", D_needed=231.7, rule_a=True,
             note="the packs need D 240 anyway, so A matches them"),
    ],
    "v2_k157_plate": [
        dict(option="flat 137 across x, 110 along y", D_needed=None, rule_a=True,
             reject="141 + 11.7 lead room is wider than A's 147 mm inside, and 110 along y hits the tip taper in front of the Pi"),
        dict(option="flat 110 across x, 137 along y, below the Pi layer (CHOSEN)", D_needed=108.5, rule_a=True,
             note="A could be 108.5 deep; it is 142 because the packs need it (one common underside)"),
        dict(option="on edge 137 across, 110 deep", D_needed=148.0, rule_a=True, reject="stands on the boost; 40 mm deeper"),
    ],
    "v5_k157_one_layer": [
        dict(option="one layer: Pi (turned) + boost side by side in front, battery flat against the dish across the rear (Adi, 9 Nov)",
             D_needed=49.0, rule_a=False, note="A 200 wide, 308 long; packs flat, 127 wide each"),
    ],
    "v4_k157_flush": [
        dict(option="flat 110 across, 137 along y, flush under the top floor (Adi's choice, 9 Nov)", D_needed=None, rule_a=True,
             note="the Pi stack moves under the battery on standoffs; D still set by the packs (140)"),
    ],
    "v3_talentcell_lf4011": [
        dict(option="flat 70 deep (105 x 90 in plan)", D_needed=125.0, rule_a=True,
             reject="its front reaches the well and the Starlink lead room unless it drops below them (t 46), which makes A 160+ deep; also the plug then points into the cover"),
        dict(option="standing 105 deep, 90 across", D_needed=143.0, rule_a=True, reject="15 mm deeper than the chosen"),
        dict(option="standing 90 deep, 105 across, 70 along y, plug toward the tip (CHOSEN)", D_needed=128.0, rule_a=True,
             note="plug room 16 mm ahead of it, short of the Starlink lead room"),
    ],
}


# ---------------------------------------------------------------- write
def make(variant):
    s = SPECS[variant]()
    D, ax = s["D"], s["A_X"]
    J = copy.deepcopy(REV10)
    J["meta"] = dict(J["meta"], name=f"Battery fit test {variant}: copy of rev10/layout.json, edited (tests/battery_fit)",
                     source_of_truth="This file, for this test variant only. Written by tests/battery_fit/common/make_layouts.py; rev10/layout.json is untouched.",
                     edits_to_rev10=["boost zone -> 75 x 50 x 25 potted reserve box on the plate (Adi's brief)",
                                     "GV-5-MOD reserve and its header room removed (not in the brief's list for A)",
                                     "USB WiFi (optional) zone removed",
                                     "PV gland -> M12 blanking plug for the future solar port (same hole)",
                                     "relay moved 5 mm toward the tail (y -165..-139.6)",
                                     "rev10 wire zones replaced by the modelled battery leads and their bend rooms",
                                     "every battery has 2 mm clearance and foam pads; leads modelled with R >= 3 x OD"])
    J["components"] = [c for c in J["components"] if c["name"] not in ("GV-5-MOD MPPT (reserved)", "GV-5 header + ribbon room", "USB WiFi (optional)",
                                                                         "boost input pins + leads", "boost output pins + leads")]
    for c in J["components"]:
        if c["name"] == "boost 12 to 24 V":
            c.update(zone=[-60.0, 15.0, -112.0, -62.0, "u", 6.5, 31.5], size=[75.0, 50.0, 25.0], mass_g=150.0,
                     part="potted 12 V to 24 V boost, box reserved 75 x 50 x 25 (size to come from Adi)", status="RESERVE")
    J["wire_zones"] = []
    for p_ in s.get("parts", []):
        if p_["shape"] == "plate":
            J["plate"].update(x=p_["zone"][0:2], y=p_["zone"][2:4], what="3 mm aluminium plate under the boost only (v5)")
    parts = s["parts"] if "parts" in s else common_parts(D, ax)
    ov = s.get("overrides", {})
    if ov:
        pi = ov["pi"]
        for p in parts:
            if p["name"] == "Pi stack":
                p["zone"] = pi
                p["part"] += "; moved under the A battery on four M2.5 standoffs from the plate / cover"
            elif p["name"] == "Pi plug room":
                p["zone"] = [40.5, 54.5] + pi[2:]
            elif p["name"] == "Relay 3 Click":
                p["zone"] = ov["relay"]
        # four M2.5 hex standoffs (5 AF) on the Pi 5 hole pattern, from the plate (front pair) or the cover (rear pair)
        bx0, by0 = pi[0] + 1.5, (pi[2] + pi[3]) / 2 - 28.0
        for hx in (3.5, 61.5):
            for hy in (3.5, 52.5):
                x, y = bx0 + hx, by0 + hy
                on_plate = -130.5 <= y <= -58.5
                u0 = 6.0 if on_plate else 3.0
                parts.append(dict(name=f"Pi standoff ({x:.1f}, {y:.1f})", kind="install", zone=[x - 2.9, x + 2.9, y - 2.9, y + 2.9, "u", u0, D - pi[6]],
                                  mass_g=3.0, part="M2.5 brass hex standoff stack, 5 AF", status="ESTIMATE", shape="cyl"))
    rest = [] if "parts" in s else (ov.get("fuse_rest") or fuse_holders_rest(variant, D))
    for i, z in enumerate(rest):
        parts.append(dict(name=f"ATO fuse holder A{i + 3}", kind="install", zone=z, mass_g=10.0,
                          part="inline ATO holder (B left / B right / boost)", status="42 x 14 x 15 ESTIMATE", shape="box"))
    fit = dict(
        variant=variant, battery="v2_k157_plate" if variant in ("v4_k157_flush", "v5_k157_one_layer") else variant, A_X=ax, D=D, X_OUT=s["X_OUT"], PACK_FRONT=s["PACK_FRONT"], Y_TAIL=s.get("Y_TAIL", Y_TAIL),
        PACK_TOP_H=PACK_TOP_H, clearance=CL,
        batt_A=s["batt_A"], batt_R=s["batt_R"], pack_fuse=s["pack_fuse"], pack_foam_top=s["pack_foam_top"],
        charge_ports=s.get("charge_ports"), parts=parts, pi_posts=ov.get("pi_posts", True),
        ports=[dict(name="breather vent M12", x=-31.0), dict(name="solar port: M12 blanking plug", x=-14.0),
               dict(name="RP-SMA bulkhead (camera WiFi)", x=0.0), dict(name="12 mm IP67 LED button", x=14.0),
               dict(name="IP67 USB-C bulkhead (AudioMoth)", x=31.0)],
        orientation_study=dict(packs=pack_options("v2_k157_plate" if variant in ("v4_k157_flush", "v5_k157_one_layer") else variant, ax), A=A_STUDY[variant]),
        Y_TAIL_V=s.get("Y_TAIL", Y_TAIL), side_ports=s.get("side_ports"), pi_holes=s.get("pi_holes"),
        dish=DISH, accepted_envelope=REV10_ENV,
        notes=["One common underside for A and both packs: the dovetail rail, the Powerpole block and the kickstand's resting edge "
               "are all referenced to it, so D = max(A's need, the packs' need).",
               "Adapter and well cover are rev10's parts, unchanged (A's tip is unchanged in every variant)."])
    J["fit"] = fit
    out = FIT / variant / "layout.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(J, indent=1))
    print(f"{variant}: A_X {ax} D {D} X_OUT {s['X_OUT']} PACK_FRONT {s['PACK_FRONT']} -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    for v in SPECS:
        make(v)
