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
    Blocks follow the PCB session's rounds P and R4_min of 30 Nov (battery header in the middle; headers and the under-board block from R4_min, the rest from P): connector spans, two
    pedestals, tall parts and the three low blocks under the board. Stand-ins for space, not a layout."""
    X0, Y0, top = brd["x"][0], brd["y"][0], d0 + 1.6
    W, Hh = brd["x"][1] - brd["x"][0], brd["y"][1] - brd["y"][0]
    C = lambda xb0, xb1, yb0, yb1, z0, z1: box(X0 + xb0, X0 + xb1, Y0 + yb0, Y0 + yb1, top + z0, top + z1)
    U = lambda xb0, xb1, yb0, yb1, h: box(X0 + xb0, X0 + xb1, Y0 + yb0, Y0 + yb1, d0 - h, d0)
    out = {"pcbblack__board": cq.Workplane(obj=box(X0, X0 + W, Y0, Y0 + Hh, d0, top)).edges("|Z").fillet(1.5).val()}
    minifit = [(7.0, 21.81), (24.5, 30.9), (87.0, 97.26), (149.15, 155.55)]          # PV, dock R, battery A, dock L: Mini-Fit Jr right-angle, body 12.8 deep x 10 high, set back 3.5
    microfit = [(57.36, 83.52, 5.0), (162.09, 173.25, 0.5)]     # spare 1, Pi harness, spare 2, Starlink: Micro-Fit right-angle
    out["white__board_headers"] = fuse([C(a, b, 3.5, 16.3, 0, 10.0) for a, b in minifit] + [C(a, b, sb, sb + 9.9, 0, 6.9) for a, b, sb in microfit]
                                       + [C(160, 172, 60, 66, 0, 4.3), C(18, 24, 20, 25, 0, 4.3), C(150, 156, 20, 25, 0, 4.3), C(100, 106, 20, 25, 0, 4.3), C(86, 98, 52, 58, 0, 4.3)])
    out["grey__board_power"] = fuse([C(30, 42.5, 40, 52.5, 0, 7.5), C(58, 70.5, 40, 52.5, 0, 7.5), C(112, 124.5, 78.5, 91, 0, 7.5), C(46, 53, 60, 67, 0, 4.0),       # charger, Pi regulator, boost inductors
                                     C(26, 36, 58, 66, 0, 2.0), C(44, 52, 32, 40, 0, 2.0), C(60, 70, 58, 66, 0, 2.0), C(72, 80, 34, 44, 0, 2.0), C(126, 133, 80, 90, 0, 2.0)])    # FET groups
    out["black__board_ics"] = fuse([C(54, 59, 68, 73, 0, 1.0), C(38, 43, 70, 75, 0, 1.0), C(104, 109, 60, 65, 0, 1.0), C(130, 137, 40, 47, 0, 1.2), C(142, 147, 44, 49, 0, 1.0),
                                    C(112, 118, 50, 56, 0, 1.6), C(120, 126, 62, 68, 0, 1.0), C(150, 156, 36, 42, 0, 1.0), C(8, 14, 30, 36, 0, 1.0), C(140, 146, 62, 76, 0, 1.6)]
                                   + [U(101.8, 132.5, 0.8, 26.0, 2.2)])                                      # MCU, port references, always-on supply: under the board
    capxy = [(10.6, 49.7), (10.6, 58.7), (10.6, 67.7), (21.5, 85.0), (30.5, 85.0), (39.5, 85.0), (48.4, 85.0), (86.2, 85.0), (95.1, 85.0)]
    out["metal__board_caps"] = fuse([cyl((X0 + xb, Y0 + yb, top), (0, 0, 1), 4.15, 12.0) for xb, yb in capxy] + [cyl((X0 + 136.5, Y0 + 12.4, top), (0, 0, 1), 10.0, 3.2)])   # nine 12 mm capacitors, coin cell
    out["blue__board_fuse"] = C(94.9, 102.9, 31.0, 50.5, 0, 6.0).fuse(C(96.6, 101.2, 31.5, 50.0, 6.0, 15.0))               # blade fuse standing in its holder, up to 15.0
    out["metal__board_usbc"] = C(160, 169, 77, 84.5, 0, 6.5)
    ped_h = (lid_in - top) - 9.0
    ped = box(X0 + 22.4, X0 + 82.5, Y0 + 28.5, Y0 + 78.6, lid_in - ped_h, lid_in).fuse(box(X0 + 110.3, X0 + 133.6, Y0 + 77.9, Y0 + 91.25, lid_in - ped_h, lid_in))
    for a, b, c, d in ((29, 43.5, 39, 53.5), (57, 71.5, 39, 53.5), (111, 125.5, 78, 91.2)):
        ped = ped.fuse(box(X0 + a, X0 + b, Y0 + c, Y0 + d, top + 8.0, lid_in - ped_h + 0.1))
    out["alu__pedestal"] = ped                                                                                             # two blocks bonded under the lid: 9.0 over the board, 0.5 pad over the inductors
    return out


def board_u(brd, legs, d0, lid_in, hole=None, slot=None, cuts=(), hdr=None):
    """Board round the Pi (band + lower regions), outline only: a hole for the Pi processor's heat post, a slot over the Pi's
    40-pin row, a few headers. The PCB session has not packed this outline: no block positions are shown."""
    X0, Y0, top = brd["x"][0], brd["y"][0], d0 + 1.6
    slab = box(brd["x"][0], brd["x"][1], brd["y"][0], brd["y"][1], d0, top)
    for l in legs:
        slab = slab.fuse(box(l["x"][0], l["x"][1], l["y"][0], l["y"][1] + 0.5, d0, top))
    for cut in (hole, slot) + tuple(cuts):
        if cut:
            slab = slab.cut(box(cut["x"][0], cut["x"][1], cut["y"][0], cut["y"][1], d0 - 1, top + 1))
    C = lambda xb0, xb1, yb0, yb1, z0, z1: box(X0 + xb0, X0 + xb1, Y0 + yb0, Y0 + yb1, top + z0, top + z1)
    spans = ((74.5, 100.7, 5.0, 6.9, 9.9), (102.0, 108.4, 3.5, 10.0, 12.8), (109.6, 119.2, 3.5, 10.0, 12.8), (120.4, 130.0, 3.5, 10.0, 12.8), (131.2, 137.6, 3.5, 10.0, 12.8), (138.8, 145.2, 3.5, 10.0, 12.8))
    hd = fuse([C(-12.2, 2.6, -9.0, 0.5, 0, 10.0)] + [C(a, b, sb, sb + dp, 0, hh) for a, b, sb, hh, dp in spans])     # PV on the right overhang; Pi harness, Starlink, two battery and two dock headers on the lower stretch (stand-ins)
    if hdr:                                                                                    # PCB session FINAL courtyards: Mini-Fit Jr and VH right-angle 10 high, Micro-Fit 43045-2001 7.3
        hd = fuse([C(a, b, c, d, 0, 7.3 if k == "pi" else 10.0) for k, (a, b, c, d) in hdr.items()])
    return {"pcbblack__board": slab.clean(), "white__board_headers": hd}


def board_outline_solid(poly, z0, z1, r=0.0):
    """Prism of the board polygon (enclosure x, y), every vertical edge rounded to r (convex corners lose, concave corners gain board)."""
    w = cq.Wire.makePolygon([V(x, y, z0) for x, y in poly], close=True)
    s = cq.Solid.extrudeLinear(w, [], V(0, 0, z1 - z0))
    if r > 0:
        s = cq.Workplane(obj=s).edges("|Z").fillet(r).val()
    return s


def board_v19(poly, d0, r, connectors, parts, t_brd=1.6):
    """Board V19 (outline V10, handoff 5 Dec): the polygon at R r, the 14 headers as their body boxes at their heights, and every
    other part as its body box (board frame Xb/Yb -> x = Xb - 87, y = Yb - 54.5; heights above the board's top face)."""
    top = d0 + t_brd
    C = lambda b, h: box(b[0] - 87.0, b[2] - 87.0, b[1] - 54.5, b[3] - 54.5, top, top + h)
    refs = {c["ref"] for c in connectors}
    hd = fuse([C(c["body"], c["height_mm"]) for c in connectors])
    pp = [C((p["xb0"], p["yb0"], p["xb1"], p["yb1"]), p["height_mm"]) for p in parts if p["ref"] not in refs and p["height_mm"] > 0.05 and p["side"] == "top"]
    return {"pcbblack__board": board_outline_solid(poly, d0, top, r), "white__board_headers": hd, "grey__board_parts": cq.Compound.makeCompound(pp)}


def pi_post(dy, d_base, lid_in):
    """17 x 17 aluminium post from the Pi's processor lid to A's lid (heat path)."""
    x0, y0 = -55.0, -113.5 + 14.0 + dy
    top = d_base + 1.6 + 12.0 + 1.6 + 2.4
    return {"alu__pi_post": box(x0 + 22.0, x0 + 39.0, y0 + 23.0, y0 + 38.0, top + 0.3, lid_in)}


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
    out["pcbgreen__mx_carrier"] = box(*X(xi - 3.75 - 1.6, xi - 3.75), y0 - 8.5, y0 + 46.5, d - 6, d + 6)     # reaches both posts: two M2.5 thread-forming screws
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
    inside = box(*X(xi - 3.75 - 1.6 - 1.8, xi), y0 - 3, y0 + 41, d - 6, d + 6).fuse(box(*X(xi - 3.75 - 1.6 - 1.8, xi - 3.75), y0 - 8.5, y0 + 46.5, d - 6, d + 6))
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


def pv_gland(sgn, a_half, wall, y, d, nut_af=15.0, nut_t=3.0):
    """15 Dec 2026 (Adi has cable-end MC4s, not panel receptacles): an M12 x 1.5 cable gland in the wall, a tail of solar cable through it.
    Sizes are a generic nickel-plated brass M12 gland (ASSUMED, measure the part): hex 14 AF x 5 and a 15 x 14 dome nut outside, 6.5 mm of
    thread, lock nut inside. The keys keep the old MC4 names so every check that looks the port up still finds it."""
    A = lambda r, x0, l: cyl((sgn * (a_half + x0), y, d), (sgn, 0, 0), r, l)
    I = lambda r, x0, l: cyl((sgn * (a_half - wall - x0), y, d), (-sgn, 0, 0), r, l)
    body = fuse([hexprism((sgn * a_half, y, d), (sgn, 0, 0), 14.0, 5.0), A(7.5, 5.0, 14.0), A(3.1, 19.0, 40.0)])
    nut = hexprism((sgn * (a_half - wall), y, d), (-sgn, 0, 0), nut_af, nut_t).fuse(I(6.0, 0, 6.5 - wall if 6.5 > wall else 0.5))
    return {"black__mc4_body": body, "black__mc4_nut": nut, "metal__mc4_pin": I(3.1, 0, 12.0)}


def m8_socket(sgn, a_half, wall, y, d):
    """Phoenix 1456093: M10 x 0.75 mounting thread, 10 long from the O-ring seat, nut 11 AF outside, flange hex 12 inside (5), leads."""
    A = lambda r, x0, l: cyl((sgn * (a_half + x0), y, d), (sgn, 0, 0), r, l)
    I = lambda r, x0, l: cyl((sgn * (a_half - wall - x0), y, d), (-sgn, 0, 0), r, l)
    out = {"metal__m8_body": A(5.0, 0, 10 - wall).cut(A(3.3, 10 - wall - 5.5, 5.6)).fuse(hexprism((sgn * a_half, y, d), (sgn, 0, 0), 11.0, 3.0)).fuse(hexprism((sgn * (a_half - wall), y, d), (-sgn, 0, 0), 12.0, 5.0))}
    out["black__m8_insert"] = A(3.3, 10 - wall - 5.5, 1.0).fuse(I(2.2, 5.0, 6.0))
    return out


def usbc_bulkhead(sgn, a_half, wall, y, d):
    """Multicomp Pro MP002443 sealed USB-C socket (datasheet: cutout 16.0 with flats 14.9, 5/8-27 thread, nut 20.6 AF / 23.8 across corners, housing 21 long, IP67 with its cap).
    The split of the 21 mm between outside and inside is not dimensioned: 4 mm flange outside (assumed), the rest inside; a tethered cap on the flange."""
    A = lambda r, x0, l: cyl((sgn * (a_half + x0), y, d), (sgn, 0, 0), r, l)
    I = lambda r, x0, l: cyl((sgn * (a_half - wall - x0), y, d), (-sgn, 0, 0), r, l)
    body = A(10.0, 0, 4.0).cut(A(4.5, 1.0, 3.1)).fuse(hexprism((sgn * (a_half - wall), y, d), (-sgn, 0, 0), 20.6, 3.0)).fuse(I(7.5, 3.0, 21.0 - 4.0 - wall - 3.0 + 3.0))
    out = {"metal__usb_body": body, "black__usb_insert": A(4.4, 1.2, 2.0).cut(A(1.3, 1.0, 3.0)) if False else A(4.4, 1.6, 1.4), "black__usb_strain": I(4.0, 21.0 - 4.0 - wall + 3.0, 12.0)}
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


def lfh_pack_edge(pk, d0, sgn):
    """The same LF-H pack standing on edge: 39 across, 110 along the dish, 71 deep."""
    x0, x1 = pk["x"]; y0, y1 = pk["y"]
    body = cq.Workplane(obj=box(x0, x1, y0, y1, d0, d0 + 71.0)).edges("|Z").fillet(8.5).val()
    out = {"blue__lfh_pack": body, "white__lfh_label": box(x1 - 0.05, x1 + 0.15, y0 + 30, y1 - 30, d0 + 14, d0 + 57), "black__lfh_leads": fuse([cyl((x0 + 12 + 3 * i, y1 - 2, d0 + 50), (0, 1, 0), 1.0, 8.0) for i in range(2)])}
    return out if sgn > 0 else {k: v.mirror("YZ") for k, v in out.items()}


def brick_edge(pk, d0, deep, sgn):
    """A brick pack standing on edge in a wing (BatterySpace product 266: 8 x 26650, 140 x 56 x 65): pk gives its x and y spans, deep its depth."""
    x0, x1 = pk["x"]; y0, y1 = pk["y"]
    body = cq.Workplane(obj=box(x0, x1, y0, y1, d0, d0 + deep)).edges("|Y").fillet(6.0).val()
    out = {"blue__lfh_pack": body, "white__lfh_label": box(x1 - 0.05, x1 + 0.15, y0 + 30, y1 - 30, d0 + 14, d0 + deep - 14), "black__lfh_leads": fuse([cyl((x0 + 12 + 3 * i, y1 - 2, d0 + deep - 20), (0, 1, 0), 1.3, 8.0) for i in range(2)])}
    return out if sgn > 0 else {k: v.mirror("YZ") for k, v in out.items()}


def starlink_plugs():
    return {"black__starlink_plugs": box(4, 17, -26, 9, 2.2, 13.0).fuse(box(-17, -4.6, -26, 9, 2.2, 12.0)).fuse(cyl((10.5, -26, 7.5), (0, -1, 0), 2.6, 12)).fuse(cyl((-10.8, -26, 7.0), (0, -1, 0), 2.8, 12))}


# ------------------------------------------------------------------ leads and plugs (U4 arrangement, turned Pi)
def wire(points, r):
    """Round lead through the given points (straight runs, ball at each bend)."""
    parts = []
    for a, b in zip(points[:-1], points[1:]):
        va, vb = V(*a), V(*b)
        d = vb - va
        if d.Length > 1e-6:
            parts.append(cq.Solid.makeCylinder(r, d.Length, va, d))
    parts += [cq.Solid.makeSphere(r, V(*q)) for q in points[1:-1]]
    return fuse(parts)


def cables_u4(P):
    """Every lead inside A for the two-pack U with the turned Pi, as stand-ins routed clear of the parts: battery pairs, dock cables across the Pi,
    Starlink lead into the plug tunnel, Pi harness, Ethernet, PV pair, AudioMoth and button leads, plus the plugs on the board's lower edge and the
    MC4 cable connectors outside. P: t (board top), ylow (band's lower edge), a_half, wall, port_d, port_y, port_l, dock (y0, y1, d), tunnel_y0."""
    t, yl, ah, w = P["t"], P["ylow"], P["a_half"], P["wall"]
    xi = ah - w
    out, red, blk, gry = {}, [], [], []
    px = P.get("pi_dx", 0.0)                                    # the Pi's sideways move since these routes were drawn
    plug = lambda x0, x1, sb, h: box(x0, x1, yl + sb - 16.6, yl + sb + 3.0, t + 0.4, t + h)
    spans = dict(pi=(-12.5, 13.7, 5.0, 7.3), star=(15.0, 21.4, 3.5, 10.0), bat1=(22.6, 32.2, 3.5, 10.0), bat2=(33.4, 43.0, 3.5, 10.0), dockR=(44.2, 50.6, 3.5, 10.0), dockL=(51.8, 58.2, 3.5, 10.0))
    H, HS, PG = P.get("hdr"), P.get("hdr_small"), P.get("plug")
    if H:                                                       # PCB session FINAL (3 Dec): plug as wide as the courtyard less 0.4, mating at the courtyard's lower edge. The VH plug (J1201) gets
        spans = {k: (a - 87.0 + 0.2, b - 87.0 - 0.2, c, 11.0 if k == "star" else 10.0) for k, (a, b, c, d) in H.items() if k not in ("pi", "pv")}   # the Mini-Fit keep-out and 11 high (VHR-2N outline not on file: ASSUMED)
    REC = {k: 16.6 for k in spans}
    if PG:                                                      # V19 handoff s6: mating face, receptacle length and mated height per header (body boxes, not courtyards)
        spans = {k: (H[k][0] - 87.0 + 0.2, H[k][1] - 87.0 - 0.2, PG[k][0], PG[k][2]) for k in spans}
        REC = {k: PG[k][1] for k in spans}
        plug = lambda x0, x1, sb, h, rec=16.6: box(x0, x1, yl + sb - rec, yl + sb + 3.0, t + 0.4, t + h)
        out["white__plugs_lower_edge"] = fuse([plug(*v, REC[k]) for k, v in spans.items()])
    else:
        out["white__plugs_lower_edge"] = fuse([plug(*v) for k, v in spans.items() if not (H and k == "pi")])
    mid = lambda k: (spans[k][0] + spans[k][1]) / 2
    ye = lambda k: yl + spans[k][2] - REC[k]                    # where the wires leave the back of each plug
    zp = t + 5.5

    def pair(pts, r=1.05, dx=1.4):
        red.append(wire([(x - dx, y, z) for x, y, z in pts], r)); blk.append(wire([(x + dx, y, z) for x, y, z in pts], r))
    # battery pairs: each pack's leads leave its upper edge and cross the Pi to their header
    zx = 41.5 + P.get("rise", 0.0) * 0.6                    # height at which leads cross the Pi: over its 2x20 socket and its USB block
    pair([(14.0, P["pack_top"] + 0.6, 40.0), (14.0, P["pack_top"] + 4, zx), (mid("bat2"), -100.0, zx), (mid("bat2"), ye("bat2"), zp)])
    pair([(-14.0, P["pack_top"] + 0.6, 40.0), (-14.0, P["pack_top"] + 4, zx), (8.0 + px, -104.0, zx), (8.0 + px, -74.5, zx), (mid("bat1"), -74.5, zp), (mid("bat1"), ye("bat1"), zp)])
    # dock cables: carrier on each side wall, under the leg, up beside the Pi, across to the header
    dy, dd = (P["dock"][0] + P["dock"][1]) / 2, P["dock"][2]
    zR = max(zx, P["cross_z_R"] + 1.3) if P.get("cross_z_R") else zx      # V19: the dock R lead rises beside the Pi's own plug room (x -62.3: between the leg edge -67 and the room -59.5), crosses above its h 13.0 top
    pair([(-(xi - 7.0), dy, dd), (-70.0, dy, 14.0), *([(-48.0, dy, 14.0), (-48.0, -111.0, zR)] if not P.get("cross_z_R") else [(-62.3, dy, 14.0), (-62.3, -111.0, 14.0), (-62.3, -111.0, zR)]), (mid("dockR"), -111.0, zR), (mid("dockR"), -98.0, zx), (mid("dockR"), ye("dockR"), zp)], r=1.3)
    pair([(xi - 7.0, dy, dd), (70.0, dy, 14.0), (56.8, dy, 14.0), (56.8, dy, zx), (mid("dockL"), -76.0, zx), (mid("dockL"), ye("dockL"), zp)], r=1.3)
    # Starlink lead: out of its plug, back under it, down past the band's lower edge, under the band into the tunnel's end wall, to the dish's DC plug
    xs = 20.5 + px                                                   # drops past the Pi's near edge in the gap between its micro HDMI and camera sockets
    pair([(mid("star"), ye("star"), zp), (mid("star"), ye("star") - 3.0, zp), (xs, ye("star") - 3.0, zp), (xs, ye("star") - 3.0, 28.5), (xs, yl - 2.0, 28.5), (xs, yl - 2.0, 11.0), (10.5, P["tunnel_y0"] - 2.0, 10.5), (10.5, -30.0, 7.6)], r=1.05, dx=1.2)
    # Pi harness: flat bundle from the Micro-Fit plug across the Pi to a 2x20 socket on its header (far edge after the turn)
    rz = P.get("rise", 0.0)
    if H:                                                       # J1001 on the left leg's inner edge, plug from -Xb: 20-circuit Micro-Fit receptacle, 16.6 long + 3 into the header
        a, b, c, d = H["pi"]
        xf, yc = a - 87.0, (c + d) / 2 - 54.5
        rp, hp = (PG["pi"][1], PG["pi"][2]) if PG else (16.6, 7.3)       # V19: Micro-Fit receptacle 7.65 long, mated 10.81 (handoff s6)
        out["white__plug_pi_harness"] = box(xf - rp, xf + 3.0, c - 54.5 + 0.5, d - 54.5 - 0.5, t + 0.4, t + hp)
        out["grey__pi_harness"] = wire([(xf - rp, yc, t + 4.0), (xf - rp - 3.4, yc - 12.0, 34.0 + rz), (20.0 + px, -106.0, 34.0 + rz), (20.0 + px, -110.0, 34.0 + rz)], 2.2)   # flat bundle to the Pi's 40-pin row (signals, +5 V on 2 circuits)
        # panel button: 26 AWG pair in the bundle, split off to the Pi 5's J2 pads and soldered. J2's place on the Pi is ASSUMED (near its USB-C end, band side)
        gry.append(wire([(xf - rp, yc + 8.0, t + 3.0), (xf - rp - 5.4, -64.0, t + 3.0), (37.0 + px + 5.0, -63.5, t - 2.6)], 0.6))
        out["grey__pi_j2_lead"] = gry.pop()
    else:
        gry.append(wire([(mid("pi") - 6, ye("pi"), t + 4.0), (mid("pi") - 6, -100.0, 34.0 + rz), (20.0 + px, -106.0, 34.0 + rz), (20.0 + px, -110.0, 34.0 + rz)], 2.2))
    out["black__pi_gpio_socket"] = box(-5.0 + px, 46.0 + px, -115.4, -110.2, 30.2 + rz, 35.0 + rz)
    # Ethernet: low right-angle plug in the Pi's jack (right end), cable under the band into the tunnel's right wall, to the dish's Ethernet socket
    out["black__eth_plug"] = box(-53.0 + px, -35.2 + px, -76.0, -61.5, 22.0 + rz, 35.0 + rz)
    out["black__pi_usb_plug"] = box(-53.0 + px, -35.2 + px, -112.0, -99.0, 23.0 + rz, 31.0 + rz)     # right-angle USB-A plug in the Pi's lower USB 2 socket, 17.8 long: NO part number yet (lead to the board's USB header not drawn)
    if P.get("eth_route"):                                      # V19 handoff s7 ETH_UNDER_BAND: under the band via (38, 28.5, -21.2), 7.5 mm from post S20's axis, then the tunnel wall's grommet
        eth = P["eth_route"] + [(-18.0, -27.0, 8.2), (-10.8, -30.0, 7.8)]   # ends at the grommet (x -25, y -26), then on to the dish socket as before
    else:
        eth = [(-50.0 + px, -62.0, 28.0 + rz), (-50.0 + px, -58.5, 19.0 + rz), (-44.0 + px, -50.0, 12.0), (-33.0, -26.0, 10.5), (-25.0, -26.0, 10.5), (-18.0, -27.0, 8.2), (-10.8, -30.0, 7.8)]
    out["grey__eth_cable"] = wire(eth, 2.6)
    out["_eth_points"] = eth                                    # centre line, for the post-distance check (not a solid)
    # PV pair: MC4 receptacles in the right wall to the PV plug standing on the right overhang
    pv_y0 = P.get("pv_face", 0.5)                               # V19: the plug starts at J201's mating face, Yb -7.22 (handoff s12.7), not at the notch edge
    out["white__plug_pv"] = box(-99.2, -84.4, yl + pv_y0, yl + 23.9, t + 0.4, t + 11.6)        # PV plug on the right leg's top edge, mating +Yb
    md = P.get("mc4_d", P["port_d"])
    out["red__pv_lead_plus"] = wire([(-(xi - 13.5), P["port_y"][1], md), (-96.5, -8.0, md), (-95.0, yl + 27.0, t + 6.0), (-95.0, yl + 23.9, t + 6.0)], 1.3)
    out["black__pv_lead_minus"] = wire([(-(xi - 13.5), P["port_y"][0], md), (-89.0, yl + 28.5, t + 6.0), (-89.0, yl + 23.9, t + 6.0)], 1.3)
    # AudioMoth (M8) and button leads to the board's left end
    ud = P.get("usb_d", P["port_d"])
    um = P["port_l"]["m8"]
    gry.append(wire([(xi - 30.0, um, ud), (89.6, um, ud), (89.6, um, t + 7.0), (84.0, um, t + 7.0), (80.0, um, t + 3.0)], 2.4))   # AudioMoth USB lead from the socket's strain relief to the board's AudioMoth header
    gry.append(wire([(xi - 18.0, P["port_l"]["button"], P["port_d"]), (90.0, P["port_l"]["button"], P["port_d"]), (84.0, P["port_l"]["button"], t + 4.0), (80.0, P["port_l"]["button"], t + 2.0)], 1.4))
    hb = lambda yc: box(74.0, 81.0, yc - 3.0, yc + 3.0, t, t + 4.3)
    out["white__board_small_headers"] = hb(P["port_l"]["m8"]).fuse(hb(P["port_l"]["button"]))
    if HS:                                                      # FINAL: the GH top-entry headers and their leads, replacing the stand-ins above
        gry.pop(); gry.pop()
        cen = {k: ((a + b) / 2 - 87.0, (c + d) / 2 - 54.5) for k, (a, b, c, d) in HS.items()}
        out["white__board_small_headers"] = fuse([box(a - 87.0, b - 87.0, c - 54.5, d - 54.5, t, t + 4.3) for a, b, c, d in HS.values()])
        top = lambda k: (cen[k][0], cen[k][1], t + 4.3 + 2.0)                     # GH plug and the lead's first 2 mm straight up
        if PG:                                                  # V19: the GH plugs themselves, top entry, mated 7.3 high (connectors.md:374 via handoff s6)
            out["white__gh_plugs"] = fuse([box(a - 87.0 + 0.3, b - 87.0 - 0.3, c - 54.5 + 0.3, d - 54.5 - 0.3, t + 4.3, t + 7.3) for a, b, c, d in HS.values()])
        # AudioMoth: socket's strain relief, up through the left strip's gap, over the leg to J1401
        ax = P.get("am_riser_x", 89.6)                       # V19: up the middle of the board's AudioMoth notch (Xb 174..190 -> x 87..103)
        out["grey__am_socket_lead"] = wire([(xi - 30.0, um, ud), (ax, um, ud), (ax, um, t + 7.0), (cen["am_in"][0], um - 14.0, t + 7.0), ((cen["am_in"][0], cen["am_in"][1], t + 7.3 + 2.4) if PG else top("am_in"))], 2.4)
        # J1402 to the Pi's USB 2 socket: across the Pi at the leads' crossing height to the right-angle USB-A plug (part number still open)
        out["grey__am_pi_usb_lead"] = wire([top("am_pi"), (cen["am_pi"][0] - 8.0, -72.0, zx + 0.8), (55.0, -103.5, zx + 0.8), (-35.0 + px, -103.5, zx + 0.8), (-47.0 + px, -104.0, zx + 0.8), (-47.0 + px, -105.5, 31.0 + rz + 1.5)], 2.0)   # along y -103.5, behind the Pi's heat post, into the top of the right-angle plug
        # panel button and its LED ring: lead from the button's back to J1701
        bt = P["port_l"]["button"]
        out["grey__button_lead"] = wire([(xi - 18.0, bt, P["port_d"]), (90.0, bt, P["port_d"]), (86.0, bt, t + 7.0), (cen["button"][0] + 3.0, cen["button"][1] - 2.0, t + 7.0), top("button")], 1.4)
        # pack NTC leads beside each battery pair, dock-wing NTC leads beside each dock pair
        ntc = []                                                # 0.7 mm leads beside their power pairs, just above them where they cross the Pi
        zn = zx + 1.8
        ntc.append(wire([(-10.0, P["pack_top"] + 0.6, 40.0), (-10.0, P["pack_top"] + 4, zn), (6.5 + px + 5.0, -104.0, zn), (6.5 + px + 5.0, -74.5, zn), (cen["ntcA1"][0], -70.0, t + 6.3), top("ntcA1")], 0.7))
        ntc.append(wire([(18.0, P["pack_top"] + 0.6, 40.0), (18.0, P["pack_top"] + 4, zn), (44.0, -104.0, zn), (44.0, -75.0, zn), (cen["ntcA2"][0], -68.0, t + 6.3), top("ntcA2")], 0.7))
        znR = max(zn, P["cross_z_R"] + 0.7) if P.get("cross_z_R") else zn
        ntc.append(wire([(-(xi - 7.0), dy + 4.0, dd), (-70.0, dy + 4.0, 14.0), *([(-50.6, dy + 4.0, 14.0), (-50.6, -114.0, znR)] if not P.get("cross_z_R") else [(-66.0, dy + 4.0, 14.0), (-66.0, -114.0, 14.0), (-66.0, -114.0, znR)]), (-16.5, -114.0, znR), (-16.5, -98.0, zn), (-16.5, -68.0, t + 6.3), (-16.5, -55.5, t + 6.3), (cen["ntcR"][0], -52.0, t + 6.3), top("ntcR")], 0.7))
        ntc.append(wire([(xi - 7.0, dy + 4.0, dd), (70.0, dy + 4.0, 14.0), (53.0, dy + 4.0, 14.0), (53.0, dy + 4.0, zn), (53.0, -76.0, zn), (53.0, -66.0, t + 6.3), (cen["ntcL"][0], -52.0, t + 6.3), top("ntcL")], 0.7))
        out["grey__ntc_leads"] = fuse(ntc)
    # outside: MC4 cable connectors mated on the panel receptacles, and the first 60 mm of PV cable
    mc = []
    for y, plug_ in ((P["port_y"][0], False), (P["port_y"][1], True)):
        mc += [cyl((-(ah + 59.0), y, P["port_d"]), (-1, 0, 0), 9.4, 62.0), cyl((-(ah + 121.0), y, P["port_d"]), (-1, 0, 0), 3.2, 60.0)]   # 15 Dec: Adi's cable MC4 on a 40 mm tail out of the gland
    out["black__mc4_cable_connectors"] = fuse(mc)
    out["red__leads_plus"], out["black__leads_minus"] = fuse(red), fuse(blk)
    if gry:                                                     # empty once every signal lead has its own entry (V19)
        out["grey__leads_signal"] = fuse(gry)
    return out
