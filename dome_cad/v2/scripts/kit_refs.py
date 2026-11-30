"""Reference models for the kit (bought parts and the custom board), in script (d) space, sizes from refs/connectors/PARTS.md.

Every function returns {name: solid}; the name's prefix up to "__" is the material key the Fusion script and the renderer
use (pcbgreen, pcbblack, metal, black, gold, blue, alu, white, grey, glow). These are stand-ins drawn from datasheet
envelopes, not vendor CAD: good for space and for pictures, not for footprints.
"""
import cadquery as cq
import prelim_vert as PV

box, V = PV.box, cq.Vector


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def fuse(items):
    out = None
    for s in items:
        out = s if out is None else out.fuse(s)
    return out


def hexprism(at, direction, af, length):
    r = af / 2 / 0.866
    w = cq.Wire.makePolygon([V(r * c, r * s, 0) for c, s in ((1, 0), (.5, .866), (-.5, .866), (-1, 0), (-.5, -.866), (.5, -.866))], close=True)
    s = cq.Solid.extrudeLinear(w, [], V(0, 0, length))
    d = V(*direction)
    if abs(d.z) < 0.99:
        s = s.rotate(V(0, 0, 0), V(0, 1, 0) if abs(d.x) > 0.5 else V(1, 0, 0), 90 if (d.x > 0 or d.y < 0) else -90)
    elif d.z < 0:
        s = s.mirror("XY")
    return s.translate(V(*at))


# ------------------------------------------------------------------ Pi 5 on the NVMe Base Duo, lying across
def pi_stack(dy, d_base):
    """u along the Pi from its SD end (0..85), v across from the HDMI edge (0..56), z above the Pi board's top."""
    x0, y0 = -55.0, -113.5 + 14.0 + dy                   # PV's across stack is drawn 14 mm higher; dy moves it
    d_pi = d_base + 1.6 + 12.0                           # NVMe Base Duo 1.6, 12 mm standoffs
    top = d_pi + 1.6
    P = lambda u0, u1, v0, v1, z0, z1: box(x0 + u0, x0 + u1, y0 + v0, y0 + v1, top + z0, top + z1)
    B = lambda u0, u1, v0, v1, z0, z1: box(x0 + u0, x0 + u1, y0 + v0, y0 + v1, d_base + 1.6 + z0, d_base + 1.6 + z1)
    rnd = lambda s: cq.Workplane(obj=s).edges("|Z").fillet(3.0).val()
    out = {}
    out["pcbgreen__pi_board"] = rnd(box(x0, x0 + 85, y0, y0 + 56, d_pi, top))
    out["pcbblack__nvme_base"] = rnd(box(x0 - 2.5, x0 + 85, y0, y0 + 56, d_base, d_base + 1.6))
    holes = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
    out["gold__standoffs"] = fuse([hexprism((x0 + u, y0 + v, d_base + 1.6), (0, 0, 1), 5.0, 12.0) for u, v in holes])
    out["metal__pi_sockets"] = fuse([P(67.5, 88, 40.4, 53.6, 0, 16.0), P(67.5, 88, 22.5, 35.7, 0, 16.0), P(67.0, 88, 2.2, 18.2, 0, 13.5),
                                     P(6.7, 15.7, -1.0, 6.5, 0, 3.2), P(22.5, 29.1, -1.0, 7.0, 0, 3.0), P(35.9, 42.5, -1.0, 7.0, 0, 3.0),
                                     P(22.0, 39.0, 22.0, 39.0, 0, 2.4), P(3.0, 15.0, 30.0, 42.0, 0, 2.0)])
    out["black__pi_parts"] = fuse([P(7.1, 57.9, 50.0, 55.0, 0, 2.5), P(55.0, 63.0, 20.0, 28.0, 0, 1.0), P(14.0, 19.0, 8.0, 13.0, 0, 1.0), P(1.5, 4.5, 14.0, 28.0, 0, 2.5),
                                   P(44.0, 46.5, 1.0, 22.0, 0, 5.0), P(48.0, 50.5, 1.0, 22.0, 0, 5.0), P(43.0, 53.0, 30.0, 40.0, 0, 1.0),
                                   B(78.0, 85.0, 4.0, 26.0, 0, 4.0), B(78.0, 85.0, 30.0, 52.0, 0, 4.0),
                                   B(-2.0, 76.0, 4.0, 26.0, 5.0, 7.3), B(-2.0, 76.0, 30.0, 52.0, 5.0, 7.3)])      # M.2 sockets and the two 2280 drives on 5 mm standoffs
    pins = []
    for i in range(20):
        for j in (0, 1):
            pins.append(P(8.07 + 2.54 * i, 8.71 + 2.54 * i, 50.91 + 2.54 * j, 51.55 + 2.54 * j, 2.5, 8.5))
    out["gold__pi_pins"] = fuse(pins)
    out["white__nvme_flex"] = box(x0 - 2.3, x0 - 2.0, y0 + 15.0, y0 + 27.0, d_base + 1.6, top + 1.0).fuse(P(-2.3, 3.0, 15.0, 27.0, 0.8, 1.0)).fuse(B(-2.3, 6.0, 15.0, 27.0, 0.0, 0.2))
    return out


def pi_keepin(dy, d_base):
    """one block per zone for the clash checks"""
    p = pi_stack(dy, d_base)
    return {k.split("__")[1]: v for k, v in p.items()}


# ------------------------------------------------------------------ custom board
def board(brd, d0, lid_in, headers=None):
    """Xb from the right-hand end seen from behind (x = Xb - 87), Yb from the lower edge, z above the board top.
    Blocks follow the PCB session's floorplan notes of 30 Nov (spans, pedestal zone, tall parts); positions are provisional."""
    X0, Y0, top = brd["x"][0], brd["y"][0], d0 + 1.6
    W, Hh = brd["x"][1] - brd["x"][0], brd["y"][1] - brd["y"][0]
    C = lambda xb0, xb1, yb0, yb1, z0, z1: box(X0 + xb0, X0 + xb1, Y0 + yb0, Y0 + yb1, top + z0, top + z1)
    out = {"pcbblack__board": cq.Workplane(obj=box(X0, X0 + W, Y0, Y0 + Hh, d0, top)).edges("|Z").fillet(1.5).val()}
    minifit = [(8.5, 13.9), (16.0, 29.8), (32.0, 41.6), (163.0, 168.4)]          # dock R, PV, battery A, dock L: Mini-Fit Jr right-angle, body 12.8 deep x 10 high, set back 3.5
    microfit = [(60.5, 85.2, 5.0), (87.5, 97.2, 0.5), (146.0, 152.7, 0.5), (154.2, 160.9, 0.5)]   # Pi harness, Starlink, spare 1, spare 2: Micro-Fit right-angle, 7.4 deep x 6.9 high
    out["white__board_headers"] = fuse([C(a, b, 3.5, 16.3, 0, 10.0) for a, b in minifit] + [C(a, b, sb, sb + 9.9, 0, 6.9) for a, b, sb in microfit]
                                       + [C(126, 132, 4, 9, 0, 4.3), C(134, 140, 4, 9, 0, 4.3), C(142, 150, 4, 9, 0, 4.3), C(126, 136, 13, 18, 0, 4.3), C(1.5, 7.5, 23, 29, 0, 4.3)])
    out["grey__board_power"] = fuse([C(52, 64.5, 26, 38.5, 0, 7.5), C(96, 108.5, 26, 38.5, 0, 7.5), C(74, 81, 30, 37, 0, 4.0),            # two 12.5 mm inductors, Pi regulator inductor
                                     C(50, 60, 40, 47, 0, 2.0), C(66, 72, 24, 34, 0, 2.0), C(84, 92, 22, 30, 0, 2.0), C(98, 108, 40, 47, 0, 2.0), C(110, 116, 24, 34, 0, 2.0)])   # FET groups
    out["black__board_ics"] = fuse([C(68, 73, 38, 43, 0, 1.0), C(86, 91, 36, 41, 0, 1.0), C(112, 117, 40, 45, 0, 1.0), C(130, 137, 30, 37, 0, 1.2), C(142, 147, 32, 37, 0, 1.0),
                                    C(152, 158, 44, 50, 0, 1.6), C(14, 20, 34, 40, 0, 1.0), C(134, 140, 46, 60, 0, 1.6), C(8, 14, 46, 52, 0, 1.0)]
                                   + [C(120 + 4 * i, 122.2 + 4 * i, 44, 45.2, 0, 0.6) for i in range(3)] + [C(20 + 3.2 * i, 21.6 + 3.2 * i, 8.5 + 0, 9.3, 0, 0.5) for i in range(0)])
    caps = [cyl((X0 + xb, Y0 + yb, top), (0, 0, 1), 4.15, 12.0) for xb, yb in ((29, 51), (39, 51), (29, 57), (39, 57), (123, 30), (123, 39.5))]
    out["metal__board_caps"] = fuse(caps + [cyl((X0 + 160, Y0 + 36, top), (0, 0, 1), 10.0, 3.2)])                         # six 12 mm capacitors, coin cell
    out["blue__board_fuse"] = C(28, 36, 24, 43.5, 0, 6.0).fuse(C(29.7, 34.3, 24.5, 43.0, 6.0, 15.0))                       # blade fuse standing in its holder, up to 15.0
    out["metal__board_usbc"] = C(150, 159, 22, 29.5, 0, 6.5)
    ped_h = (lid_in - top) - 9.0
    ped = box(X0 + 46, X0 + 118, Y0 + 20, Y0 + 49, lid_in - ped_h, lid_in)
    ped = ped.fuse(box(X0 + 51, X0 + 65.5, Y0 + 25, Y0 + 39.5, top + 7.5 + 0.5, lid_in - ped_h + 0.1)).fuse(box(X0 + 95, X0 + 109.5, Y0 + 25, Y0 + 39.5, top + 7.5 + 0.5, lid_in - ped_h + 0.1))
    out["alu__pedestal"] = ped                                                                                             # bonded under the lid: 9.0 over the board, 0.5 pad over the inductors
    out["gold__board_screws"] = None
    return {k: v for k, v in out.items() if v is not None}


# ------------------------------------------------------------------ Mill-Max Maxnetic, 6 position
def maxnetic(sgn, a_half, wall, y0, d):
    """Spring half 878-22-006-10 behind A's wall (flange on the wall's inner face, boss through a window, pins 2.29 above the
    boss) on a carrier board; shrouded target 879-20-006-00 in the wing, its rim seated on the flange through the window."""
    X = lambda a, b: sorted((sgn * a, sgn * b))
    yc = y0 + 19.0
    xi = a_half - wall                                   # wall's inner face
    out = {}
    out["black__mx_spring"] = box(*X(xi - 3.75, xi), y0, y0 + 38, d - 4, d + 4).fuse(box(*X(xi, xi + 3.16), yc - 12, yc + 12, d - 3, d + 3))
    pins = [cyl((sgn * (xi + 3.16), yc - 10 + 4 * i, d), (sgn, 0, 0), 0.75, 2.29) for i in range(6)]
    tails = [cyl((sgn * (xi - 3.75), yc - 10 + 4 * i, d), (-sgn, 0, 0), 0.51, 3.18) for i in range(6)]
    out["gold__mx_pins"] = fuse(pins + tails)
    out["metal__mx_magnets"] = fuse([cyl((sgn * (xi + 3.0), y, d), (sgn, 0, 0), 2.0, 0.2) for y in (y0 + 4, y0 + 34)])
    out["pcbgreen__mx_carrier"] = box(*X(xi - 3.75 - 1.6, xi - 3.75), y0 - 3, y0 + 41, d - 6, d + 6)
    # target: rim on the flange, body 7.62 back from the rim, solder cups 8.0 more
    rim = xi
    body = box(*X(rim, rim + 7.62), y0, y0 + 38, d - 4, d + 4).cut(box(*X(rim - 0.1, rim + 4.32), yc - 12.3, yc + 12.3, d - 3.15, d + 3.15))
    out["black__mx_target"] = body
    out["gold__mx_pads"] = fuse([cyl((sgn * (rim + 3.53), yc - 10 + 4 * i, d), (sgn, 0, 0), 1.59, 0.6) for i in range(6)] + [cyl((sgn * (rim + 7.62), yc - 10 + 4 * i, d), (sgn, 0, 0), 1.1, 8.0) for i in range(6)])
    return out


def maxnetic_zones(sgn, a_half, wall, y0, d):
    """(spring half + carrier inside A, target inside the wing, nose that crosses the gap) as plain blocks for the checks"""
    X = lambda a, b: sorted((sgn * a, sgn * b))
    xi = a_half - wall
    inside = box(*X(xi - 3.75 - 1.6 - 1.8, xi), y0 - 3, y0 + 41, d - 6, d + 6)
    target = box(*X(xi, xi + 7.62 + 8.0), y0, y0 + 38, d - 4, d + 4)
    return inside, target


# ------------------------------------------------------------------ ports
def mc4(sgn, a_half, wall, y, d, plug):
    """Staubli panel receptacle PV-ADBP4-S2 (socket, 34.8 outside) or PV-ADSP4-S2 (plug, 37.1 outside): M12 x 1.5, 14.9 inside, body 18.8."""
    L = 37.1 if plug else 34.8
    A = lambda r, x0, l: cyl((sgn * (a_half + x0), y, d), (sgn, 0, 0), r, l)
    I = lambda r, x0, l: cyl((sgn * (a_half - wall - x0), y, d), (-sgn, 0, 0), r, l)
    body = fuse([A(9.4, 0, 9.0), A(8.2, 9.0, 12.0), A(6.3 if plug else 7.4, 21.0, L - 21.0)])
    if not plug:
        body = body.cut(A(4.6, L - 12.0, 12.1))
    nut = hexprism((sgn * (a_half - wall), y, d), (-sgn, 0, 0), 17.0, 5.0)
    return {"black__mc4_body": body, "black__mc4_nut": nut.fuse(I(6.0, 0, 14.9 - wall)), "metal__mc4_pin": I(2.0, 14.9 - wall, 6.0).fuse(A(2.0 if plug else 0.1, L - 10.0, 9.0) if plug else A(0.1, 0, 0.1))}


def m8_socket(sgn, a_half, wall, y, d):
    """Phoenix 1456093: M10 x 0.75 mounting thread, 10 long from the O-ring seat, nut 11 AF outside, flange hex 12 inside (5), leads."""
    A = lambda r, x0, l: cyl((sgn * (a_half + x0), y, d), (sgn, 0, 0), r, l)
    I = lambda r, x0, l: cyl((sgn * (a_half - wall - x0), y, d), (-sgn, 0, 0), r, l)
    out = {"metal__m8_body": A(5.0, 0, 10 - wall).cut(A(3.3, 10 - wall - 5.5, 5.6)).fuse(hexprism((sgn * a_half, y, d), (sgn, 0, 0), 11.0, 3.0)).fuse(hexprism((sgn * (a_half - wall), y, d), (-sgn, 0, 0), 12.0, 5.0))}
    out["black__m8_insert"] = A(3.3, 10 - wall - 5.5, 1.0).fuse(I(2.2, 5.0, 6.0))
    return out


def button(sgn, a_half, wall, y, d):
    """E-Switch PV0HW40SS: hole 12, bezel 14 x 1.5, flat button 9, light ring 7.4, body 15.4 behind the bezel, wire leads."""
    A = lambda r, x0, l: cyl((sgn * (a_half + x0), y, d), (sgn, 0, 0), r, l)
    I = lambda r, x0, l: cyl((sgn * (a_half - wall - x0), y, d), (-sgn, 0, 0), r, l)
    return {"metal__btn_body": A(7.0, 0, 1.5).cut(A(4.5, 0.3, 1.3)).fuse(A(3.7, 0.3, 1.2)).fuse(hexprism((sgn * (a_half - wall), y, d), (-sgn, 0, 0), 14.0, 2.5)).fuse(I(6.0, 2.5, 15.4 - wall - 2.5)),
            "glow__btn_ring": A(4.5, 0.3, 0.9).cut(A(3.7, 0.2, 1.2)), "black__btn_leads": I(2.0, 15.4 - wall, 5.0)}


def vent_top(x, y_top, wall, d):
    """Gore PolyVent XS PMF100600 on the top wall: M6 x 0.75, cap 11.2 x 4.5 outside, thread 7, counter nut inside."""
    return {"black__vent": cyl((x, y_top, d), (0, 1, 0), 5.6, 4.5).fuse(cyl((x, y_top, d), (0, -1, 0), 3.0, 7.0)), "metal__vent_nut": hexprism((x, y_top - wall, d), (0, -1, 0), 10.0, 2.5)}


# ------------------------------------------------------------------ batteries, dish plugs
def bar_battery(bat):
    """BatterySpace PR-CU-R567: 8 x 26650 side by side, 210 x 72 x 28, shrink wrap, 12 in 18 AWG leads."""
    x0, x1 = bat["x"]; y0, y1 = bat["y"]; d0, d1 = bat["d"]
    body = cq.Workplane(obj=box(x0, x1, y0, y1, d0, d1)).edges("|Y").fillet(12.0).val()
    grooves = fuse([box(x0 + 26.25 * i - 0.6, x0 + 26.25 * i + 0.6, y0 - 1, y1 + 1, d1 - 0.5, d1 + 1) for i in range(1, 8)])
    out = {"blue__bar_pack": body.cut(grooves), "white__bar_label": box(-45, 45, y0 + 16, y1 - 16, d1 - 0.05, d1 + 0.15)}
    out["black__bar_leads"] = fuse([cyl((x0 + 14 + 3 * i, y1 - 6, d1 - 4), (0, 1, 0), 1.1, 14.0) for i in range(2)])
    return out


def lfh_pack(wpk, d0, sgn):
    """BatterySpace LF-H1P6S4R2WRH-V1: 12 x 18650, 110 x 71 x 39 flat, shrink wrap."""
    x0, x1 = wpk["x"]; y0, y1 = wpk["y"]
    body = cq.Workplane(obj=box(x0, x1, y0, y1, d0, d0 + 39.0)).edges("|X").fillet(8.5).val()
    out = {"blue__lfh_pack": body, "white__lfh_label": box(x0 + 12, x1 - 12, y0 + 30, y1 - 30, d0 + 38.95, d0 + 39.15), "black__lfh_leads": fuse([cyl((x0 + 6 + 3 * i, y1 - 2, d0 + 30), (0, 1, 0), 1.0, 12.0) for i in range(2)])}
    return out if sgn > 0 else {k: v.mirror("YZ") for k, v in out.items()}


def starlink_plugs():
    return {"black__starlink_plugs": box(4, 17, -26, 9, 2.2, 13.0).fuse(box(-17, -4.6, -26, 9, 2.2, 12.0)).fuse(cyl((10.5, -26, 7.5), (0, -1, 0), 2.6, 12)).fuse(cyl((-10.8, -26, 7.0), (0, -1, 0), 2.8, 12))}
