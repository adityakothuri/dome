"""PRELIMINARY: the Pi-across trapezoid (prelim_vert.py across) with every port modelled as a body.
Two styles to compare:  corner = bottom corners cut at 45 degrees, solar and USB on the cut faces
                        side   = square corners, solar on the left side wall, button and USB on the right
Common: Starlink power lead out of the top-left and Ethernet lead out of the top-right, both with right-angle plugs
at the dish; Pi mirrored so its sockets are on the right; one lit push button on the right side wall.
Left / right = as you stand behind the dish (left is dish +x).

Run: .venv/bin/python v2/scripts/prelim_ports.py corner|side [--no-dish] [--no-render]
"""
import json
import sys

STYLE = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("corner", "side", "notch", "flush", "kit", "wing", "up1", "up2", "rear", "pod", "pod2", "hex", "top3", "band", "chin", "fin", "rect", "twing") else "flush"
FL = STYLE in ("flush", "kit", "wing", "up1", "up2", "rear", "pod", "pod2", "hex", "top3", "band", "chin", "fin", "rect", "twing")
UP = STYLE in ("up1", "up2")                    # B packs upright beside the trapezoid, joined to it by one arm at mid height                 # kit = flush + the two B packs docked on the side walls
FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]
sys.argv = [sys.argv[0], "across"]
import cadquery as cq  # noqa: E402
import prelim_vert as PV  # noqa: E402

BA, box, WALL = PV.BA, PV.box, PV.WALL
V2, ROOT = PV.V2, PV.ROOT
CH = 20.0
ye, yk, yt, HW = PV.y_end, PV.y_knee, PV.Y_TOP, PV.HALF_W
if STYLE == "corner":
    PV.OUTLINE = [(-PV.ow(yt), yt), (PV.ow(yt), yt), (HW, yk), (HW, ye + CH), (HW - CH, ye), (-HW + CH, ye), (-HW, ye + CH), (-HW, yk)]
if not (FL or STYLE == "notch"):
    PV.BAT["x"] = (-102.0, 108.0)                   # battery 3 mm toward the left, so the button and USB socket have 25 mm behind the right wall
if FL:
    # one continuous outline: the trapezoid runs on up the recess to y -12 (over the Starlink plugs, which sit in a tunnel under
    # the floor), square bottom corners, no pockets
    yt = -12.0
    PV.OUTLINE = [(-PV.ow(yt), yt), (PV.ow(yt), yt), (HW, yk), (HW, ye), (-HW, ye), (-HW, yk)]
CHECKS = PV.CHECKS
check = PV.check
V = cq.Vector


def cyl(at, direction, r, length):
    return cq.Solid.makeCylinder(r, length, V(*at), V(*direction))


def port(at, n, hole_r, out, inside):
    """at = point on the wall's outer face, n = outward unit vector. out / inside = lists of (radius, start, length) along n / -n.
    Returns (body solid, hole solid)."""
    body = None
    for r, s, l in out:
        c = cyl([a + s * k for a, k in zip(at, n)], n, r, l)
        body = c if body is None else body.fuse(c)
    m = [-k for k in n]
    for r, s, l in inside:
        c = cyl([a + (WALL + s) * k for a, k in zip(at, m)], m, r, l)
        body = c if body is None else body.fuse(c)
    hole = cyl([a + 1.0 * k for a, k in zip(at, n)], m, hole_r, WALL + 2.0)
    return body, hole


GLAND = dict(hole_r=6.1, out=[(8.5, 0, 9), (6.5, 9, 9), (3.0, 18, 30)], inside=[(9.0, 0, 3), (6.0, 3, 6)])       # M12 gland + 6 mm cable stub
USB = dict(hole_r=8.0, out=[(11.0, 0, 3), (9.0, 3, 9)], inside=[(11.9, 0, 4), (7.5, 4, 14)])                     # sealed USB-C socket with screw cap (size assumed)
BUTTON = dict(hole_r=9.6, out=[(11.5, 0, 2.5)], inside=[(12.0, 0, 3), (9.5, 3, 17)])                            # 19 mm lit push button, short body (size assumed)
RING = dict(hole_r=0.1, out=[(8.0, 2.5, 0.6)], inside=[])                                                       # its light ring, for the picture
VENT = dict(hole_r=6.1, out=[(8.5, 0, 6)], inside=[(9.0, 0, 3), (6.0, 3, 5)])
GLAND16 = dict(hole_r=8.1, out=[(10.5, 0, 10), (8.0, 10, 10), (4.0, 20, 30)], inside=[(11.0, 0, 3.5), (8.0, 3.5, 6)])  # M16 gland, one twin-core solar cable
M8 = dict(hole_r=4.1, out=[(6.0, 0, 9)], inside=[(6.5, 0, 3), (4.0, 3, 8)])
S = 0.70711
P = {}
NX, NY = 108.6, -178.0                          # notch style: a pocket cut out of each bottom corner, x beyond NX, below NY
LEADP = dict(hole_r=4.2, out=[(7.0, 0, 6), (4.0, 6, 40)], inside=[(4.0, 0, 5)])                                  # fixed twin-core solar lead, entry glued and potted
BUTTON16 = dict(hole_r=8.1, out=[(9.5, 0, 2.5)], inside=[(9.0, 0, 3), (8.0, 3, 15)])                            # 16 mm lit push button (size assumed)
RING16 = dict(hole_r=0.1, out=[(6.5, 2.5, 0.6)], inside=[])
USBS = dict(hole_r=6.1, out=[(9.0, 0, 3), (7.5, 3, 8)], inside=[(9.0, 0, 3), (6.0, 3, 15)])                      # small sealed USB-C socket, M12 thread, with cap (size assumed)
VENT8 = dict(hole_r=4.1, out=[(6.5, 0, 4)], inside=[(6.5, 0, 3), (4.0, 3, 5)])
if STYLE == "notch":
    P["port_pv1"] = port((118.0, NY, 10.5), (0, -1, 0), **LEADP)
    P["port_button"] = port((HW, -167.0, 23.0), (1, 0, 0), **BUTTON16)
    P["port_buttonring"] = port((HW, -167.0, 23.0), (1, 0, 0), **RING16)
    P["port_usb"] = port((-118.0, NY, 15.0), (0, -1, 0), **USBS)
    P["port_vent"] = port((-118.0, NY, 31.5), (0, -1, 0), **VENT8)
if STYLE == "notch":
    pass
elif STYLE == "chin":
    # A's bottom wall is the dock, so the ports sit on the two short side walls of A's lower strip
    P["port_pv1"] = port((HW, -186.0, 21.0), (1, 0, 0), **LEADP)
    P["port_vent"] = port((HW, -166.0, 21.0), (1, 0, 0), **VENT8)
    P["port_button"] = port((-HW, -164.0, 21.0), (-1, 0, 0), **BUTTON16)
    P["port_buttonring"] = port((-HW, -164.0, 21.0), (-1, 0, 0), **RING16)
    P["port_usb"] = port((-HW, -186.0, 18.0), (-1, 0, 0), **USBS)
elif STYLE == "top3":
    P["port_pv1"] = port((110.0, ye, 31.0), (0, -1, 0), **LEADP)
    P["port_button"] = port((114.0, ye, 14.5), (0, -1, 0), **BUTTON16)
    P["port_buttonring"] = port((114.0, ye, 14.5), (0, -1, 0), **RING16)
    P["port_usb"] = port((-116.5, ye, 14.5), (0, -1, 0), **USBS)
    P["port_vent"] = port((-113.0, ye, 31.5), (0, -1, 0), **VENT8)
elif STYLE in ("kit", "wing", "pod", "hex", "band") or UP:
    # both side walls carry a B dock, so everything else is on the bottom wall: solar lead + button at the left end, USB + vent at the right
    P["port_pv1"] = port((113.5, ye, 31.0), (0, -1, 0), **LEADP)
    P["port_button"] = port((114.0, ye, 14.5), (0, -1, 0), **BUTTON16)
    P["port_buttonring"] = port((114.0, ye, 14.5), (0, -1, 0), **RING16)
    P["port_usb"] = port((-116.5, ye, 14.5), (0, -1, 0), **USBS)
    P["port_vent"] = port((-113.0, ye, 31.5), (0, -1, 0), **VENT8)
elif STYLE in ("flush", "rear", "pod2", "fin", "rect", "twing"):
    P["port_pv1"] = port((118.0, ye, 13.0), (0, -1, 0), **LEADP)          # left end of the bottom wall: fixed solar lead
    P["port_vent"] = port((118.0, ye, 30.0), (0, -1, 0), **VENT8)
    P["port_usb"] = port((-118.0, ye, 15.0), (0, -1, 0), **USBS)           # right end of the bottom wall: AudioMoth USB
    P["port_button"] = port((-HW, -164.0, 23.0), (-1, 0, 0), **BUTTON16)   # right side wall
    P["port_buttonring"] = port((-HW, -164.0, 23.0), (-1, 0, 0), **RING16)
elif STYLE == "corner":
    cl, cr = (HW - CH / 2, ye + CH / 2), (-HW + CH / 2, ye + CH / 2)
    nl, tl = (S, -S, 0), (S, S)
    P["port_pv1"] = port((cl[0], cl[1], 21.0), nl, **GLAND16)
    P["port_usb"] = port((cr[0], cr[1], 21.0), (-S, -S, 0), **USB)
    P["port_button"] = port((-HW, -168.0, 21.0), (-1, 0, 0), **BUTTON)
    P["port_buttonring"] = port((-HW, -168.0, 21.0), (-1, 0, 0), **RING)
    P["port_vent"] = port((HW, -168.0, 12.5), (1, 0, 0), **VENT)
    P["port_m8"] = port((HW, -168.0, 29.0), (1, 0, 0), **M8)
else:
    P["port_pv1"] = port((HW, -166.0, 26.0), (1, 0, 0), **GLAND)
    P["port_pv2"] = port((HW, -188.0, 26.0), (1, 0, 0), **GLAND)
    P["port_vent"] = port((HW, -177.0, 11.5), (1, 0, 0), **VENT)
    P["port_button"] = port((-HW, -166.0, 21.0), (-1, 0, 0), **BUTTON)
    P["port_buttonring"] = port((-HW, -166.0, 21.0), (-1, 0, 0), **RING)
    P["port_usb"] = port((-HW, -188.5, 18.0), (-1, 0, 0), **USB)
    P["port_m8"] = port((-115.0, ye, 31.0), (0, -1, 0), **M8)


def lead(x_box, x_dish, plug):
    """Fixed lead: potted entry boss on the top wall, cable over to a right-angle plug in the dish's socket (d 7.5)."""
    d_exit = 33.5
    boss = cyl((x_box, yt, d_exit), (0, 1, 0), 6.0, 6.0)
    pts = [V(x_box, yt - 4, d_exit), V(x_box * 0.8 + x_dish * 0.2, yt + 12, d_exit - 1.5), V(x_dish, -9, 25.0), V(x_dish, -3.0, 14.0)]
    edge = cq.Edge.makeSpline(pts, tangents=[V(0, 1, 0), V(0, 0.3, -1)])
    cable = cq.Workplane(cq.Plane(origin=pts[0], xDir=V(1, 0, 0), normal=V(0, 1, 0))).circle(2.6).sweep(cq.Workplane(obj=cq.Wire.assembleEdges([edge]))).val()
    return boss.fuse(cable).fuse(plug)


def lead_flush(x_box, x_dish, plug):
    """Flush style: the lead leaves the top wall above the tunnel roof and drops into a right-angle plug in the dish's socket."""
    boss = cyl((x_box, yt, 27.0), (0, 1, 0), 6.0, 4.0)
    pts = [V(x_box, yt - 4, 27.0), V(x_dish, -3.0, 25.0), V(x_dish, 1.0, 15.0)]
    edge = cq.Edge.makeSpline(pts, tangents=[V(0, 1, 0), V(0, 0, -1)])
    cable = cq.Workplane(cq.Plane(origin=pts[0], xDir=V(1, 0, 0), normal=V(0, 1, 0))).circle(2.6).sweep(cq.Workplane(obj=cq.Wire.assembleEdges([edge]))).val()
    return boss.fuse(cable).fuse(plug)


if FL:
    lead = lead_flush
LX = 12.0 if FL else 18.0
LEADS = {
    "lead_dc": lead(LX, 10.5, cyl((10.5, 12.0, 7.5), (0, -1, 0), 5.5, 16.0).fuse(cyl((10.5, 1.0 if FL else -3.0, 7.5), (0, 0, 1), 4.5, 8.0))),
    "lead_eth": lead(-LX, -10.5, box(-16.7, -4.3, -4.0 if FL else -8.0, 12.0, 2.7, 12.3).fuse(cyl((-10.5, 1.0 if FL else -3.0, 9.0), (0, 0, 1), 4.5, 6.0))),
}


# ---------------------------------------------------------------- B packs (kit style)
DOCK_Y, B_T, B_OUT, B_LEN = -178.0, 24.9, 126.5, 139.0      # dock centre on A's side wall; B shell thickness, reach, length
B_D0 = PV.TOP1_IN + PV.LID_T - B_T                                      # B's back face is flush with A's
DOCK_D = B_D0 + B_T / 2


def b_pack(sgn):
    """One B pack on the side sgn (+1 = real left). The same part serves both sides turned over: everything is symmetric about mid-thickness."""
    X = lambda a, b: sorted((sgn * a, sgn * b))
    x0, x1 = HW + 2.0, HW + 2.0 + B_OUT                                  # 2 mm clear of the dish's side edge; a plinth closes the gap at the dock
    y0, y1 = ye, ye + B_LEN
    outer = box(*X(x0, x1), y0, y1, B_D0, B_D0 + B_T - 1.5)
    outer = cq.Workplane(obj=outer).edges("|Z").fillet(10.0).val()
    plinth = box(*X(HW + 0.5, x0 + 1), yk - 2.0, ye + 2.0, B_D0 + 2.0, B_D0 + B_T - 3.5) if False else box(*X(HW + 0.5, x0 + 1), ye + 3.0, yk - 3.0, B_D0 + 2.0, B_D0 + B_T - 3.5)
    cavity = box(*X(x0 + 2.4, x1 - 2.4), y0 + 2.4, y1 - 2.4, B_D0 + 2.4, B_D0 + B_T)
    shell = outer.fuse(plinth).cut(cavity).clean()
    lid = cq.Workplane(obj=box(*X(x0, x1), y0, y1, B_D0 + B_T - 1.5, B_D0 + B_T)).edges("|Z").fillet(10.0).val()
    cell = box(*X(x1 - 3.4 - 109.0, x1 - 3.4), y0 + 3.5, y0 + 3.5 + 132.0, B_D0 + 3.4, B_D0 + 3.4 + 19.0)
    target = box(*X(HW + 0.5, HW + 0.5 + 11.3), DOCK_Y - 19.0, DOCK_Y + 19.0, DOCK_D - 4.0, DOCK_D + 4.0)     # Maxnetic target half 38 x 8, 11.33 tall
    fuse = box(*X(x0 + 4.0, x0 + 12.0), DOCK_Y + 30.0, DOCK_Y + 62.0, B_D0 + 5.0, B_D0 + 15.0)                 # inline fuse holder (size assumed)
    pins = cyl((sgn * (HW + 0.5), DOCK_Y - 12.0, DOCK_D - 8.0), (-sgn, 0, 0), 2.5, 5.0).fuse(cyl((sgn * (HW + 0.5), DOCK_Y + 12.0, DOCK_D + 8.0), (-sgn, 0, 0), 2.5, 5.0))
    shell = shell.cut(target)
    # hook over the dish's side edge near the pack's top end, so the pack cannot swing away from the dish
    hook = box(*X(HW + 0.6, x0 + 1), y1 - 45.0, y1 - 20.0, -16.6, B_D0 + 2.0).fuse(box(*X(HW - 7.0, x0 + 1), y1 - 45.0, y1 - 20.0, -16.6, -14.6))
    return dict(shell=shell, lid=lid, cell=cell, target=target, fuse=fuse, pins=pins, hook=hook)


def a_dock(sgn):
    """What A needs for one dock: the spring half on a small carrier behind the side wall, and two pin sockets."""
    X = lambda a, b: sorted((sgn * a, sgn * b))
    spring = box(*X(HW - WALL - 2.5, HW + 0.4), DOCK_Y - 19.0, DOCK_Y + 19.0, DOCK_D - 3.0, DOCK_D + 3.0)                 # body 6.9 tall: 2.5 behind the wall, through it, pins at the face
    spring = spring.fuse(box(*X(HW - WALL - 7.3, HW - WALL - 4.1), DOCK_Y - 11.0, DOCK_Y + 11.0, DOCK_D - 1.0, DOCK_D + 1.0))   # solder tails behind the carrier
    carrier = box(*X(HW - WALL - 4.1, HW - WALL - 2.5), DOCK_Y - 21.0, DOCK_Y + 21.0, DOCK_D - 6.0, DOCK_D + 6.0)
    cut = box(*X(HW - WALL - 1, HW + 1), DOCK_Y - 19.2, DOCK_Y + 19.2, DOCK_D - 3.2, DOCK_D + 3.2)
    cut = cut.fuse(cyl((sgn * (HW + 1), DOCK_Y - 12.0, DOCK_D - 8.0), (-sgn, 0, 0), 2.7, 6.0)).fuse(cyl((sgn * (HW + 1), DOCK_Y + 12.0, DOCK_D + 8.0), (-sgn, 0, 0), 2.7, 6.0))
    return dict(spring=spring, carrier=carrier), cut


# ---------------------------------------------------------------- B packs swept along A's slanted sides (wing style)
import math  # noqa: E402
W_T = -180.0                                    # y of the wing's lower inner corner on A's slant line (slid down until the dish is 1 mm under the wing)
W_LA, W_WP = 139.0, 126.5                       # shell along the slant, and out from it
U = (-0.6 / math.hypot(0.6, 1), 1 / math.hypot(0.6, 1)); N = (U[1], -U[0])
W_S = (36.4 - 0.6 * W_T + 0.5 * N[0], W_T + 0.5 * N[1])
W_ANG = math.degrees(math.atan2(U[1], U[0]))
W_AC = (-95.0 - W_T) / U[1]                     # dock centre along the slant (dish y about -95)


def place(shape, sgn):
    """Local frame (a along the slant from the lower inner corner, y = -(distance out from A)) -> d space, left side; mirrored for the right."""
    out = shape.rotate(V(0, 0, 0), V(0, 0, 1), W_ANG).translate(V(W_S[0], W_S[1], 0))
    return out if sgn > 0 else out.mirror("YZ")


def b_wing(sgn):
    d0 = B_D0
    outer = cq.Workplane(obj=box(0, W_LA, -W_WP, 0, d0, d0 + B_T - 1.5)).edges("|Z").fillet(12.0).val()
    cavity = box(2.4, W_LA - 2.4, -W_WP + 2.4, -2.4, d0 + 2.4, d0 + B_T)
    lid = cq.Workplane(obj=box(0, W_LA, -W_WP, 0, d0 + B_T - 1.5, d0 + B_T)).edges("|Z").fillet(12.0).val()
    cell = box(3.5, 135.5, -W_WP + 3.4, -W_WP + 3.4 + 109.0, d0 + 3.4, d0 + 22.4)
    target = box(W_AC - 19, W_AC + 19, -10.7, 0.6, DOCK_D - 4.0, DOCK_D + 4.0)
    fuse = box(20, 52, -12.0, -4.0, d0 + 5.0, d0 + 15.0)
    pins = cyl((W_AC - 24, 0.0, DOCK_D - 6.0), (0, 1, 0), 2.5, 5.0).fuse(cyl((W_AC + 24, 0.0, DOCK_D + 6.0), (0, 1, 0), 2.5, 5.0))
    shell = outer.cut(cavity).cut(target).clean()
    return {k: place(v, sgn) for k, v in dict(shell=shell, lid=lid, cell=cell, target=target, fuse=fuse, pins=pins).items()}


def a_dock_wing(sgn):
    """A's side of the dock, on the slanted wall: the wall's outer face is local y = 0.5."""
    spring = box(W_AC - 19, W_AC + 19, 0.1, 0.5 + WALL + 2.5, DOCK_D - 3.0, DOCK_D + 3.0).fuse(box(W_AC - 11, W_AC + 11, 0.5 + WALL + 4.1, 0.5 + WALL + 7.3, DOCK_D - 1.0, DOCK_D + 1.0))
    carrier = box(W_AC - 21, W_AC + 21, 0.5 + WALL + 2.5, 0.5 + WALL + 4.1, DOCK_D - 6.0, DOCK_D + 6.0)
    cut = box(W_AC - 19.2, W_AC + 19.2, -0.5, 0.5 + WALL + 1, DOCK_D - 3.2, DOCK_D + 3.2)
    cut = cut.fuse(cyl((W_AC - 24, -0.5, DOCK_D - 6.0), (0, 1, 0), 2.7, 6.0)).fuse(cyl((W_AC + 24, -0.5, DOCK_D + 6.0), (0, 1, 0), 2.7, 6.0))
    return dict(spring=place(spring, sgn), carrier=place(carrier, sgn)), place(cut, sgn)


# ---------------------------------------------------------------- B packs upright, one arm to the trapezoid (up1 / up2)
UP_W, UP_L = 115.8, 139.0                       # shell across and up (pack 109 x 132 upright, 1 clear, 2.4 walls)
UP_Y0, UP_XI = (-151.0, 131.5) if STYLE != "up2" else (-120.0, 112.0)   # up1: level with the trapezoid, just outside the dish; up2: higher and 18 mm in over the dish back
UP_YC = UP_Y0 + UP_L / 2                        # the arm sits at the pack's mid height
ARM_H = 40.0


def up_ac():
    return (UP_YC - W_T) / U[1]


def b_upright(sgn):
    X = lambda a, b: sorted((sgn * a, sgn * b))
    d0 = B_D0
    x0, x1, y0, y1 = UP_XI, UP_XI + UP_W, UP_Y0, UP_Y0 + UP_L
    xs = lambda y: 36.4 - 0.6 * y + 0.6                                   # A's slanted wall, 0.6 gap
    arm_pts = [(x0 + 1, UP_YC - ARM_H / 2), (x0 + 1, UP_YC + ARM_H / 2), (xs(UP_YC + ARM_H / 2), UP_YC + ARM_H / 2), (xs(UP_YC - ARM_H / 2), UP_YC - ARM_H / 2)]
    arm = PV.prism(arm_pts, d0, d0 + B_T - 1.5)
    arm_lid = PV.prism(arm_pts, d0 + B_T - 1.5, d0 + B_T)
    if sgn < 0:
        arm, arm_lid = arm.mirror("YZ"), arm_lid.mirror("YZ")
    outer = cq.Workplane(obj=box(*X(x0, x1), y0, y1, d0, d0 + B_T - 1.5)).edges("|Z").fillet(10.0).val()
    cavity = box(*X(x0 + 2.4, x1 - 2.4), y0 + 2.4, y1 - 2.4, d0 + 2.4, d0 + B_T)
    lid = cq.Workplane(obj=box(*X(x0, x1), y0, y1, d0 + B_T - 1.5, d0 + B_T)).edges("|Z").fillet(10.0).val().fuse(arm_lid)
    cell = box(*X(x0 + 3.4, x0 + 3.4 + 109.0), y0 + 3.5, y0 + 3.5 + 132.0, d0 + 3.4, d0 + 22.4)
    ac = up_ac()
    target = place(box(ac - 19, ac + 19, -10.7, 0.6, DOCK_D - 4.0, DOCK_D + 4.0), sgn)
    pins = place(cyl((ac - 13, 0.0, DOCK_D - 8.0), (0, 1, 0), 2.5, 5.0).fuse(cyl((ac + 13, 0.0, DOCK_D + 8.0), (0, 1, 0), 2.5, 5.0)), sgn)
    shell = outer.fuse(arm).cut(cavity).cut(target).clean()
    return dict(shell=shell, lid=lid, cell=cell, target=target, pins=pins)


def a_dock_up(sgn):
    ac = up_ac()
    spring = box(ac - 19, ac + 19, 0.1, 0.5 + WALL + 2.5, DOCK_D - 3.0, DOCK_D + 3.0).fuse(box(ac - 11, ac + 11, 0.5 + WALL + 4.1, 0.5 + WALL + 7.3, DOCK_D - 1.0, DOCK_D + 1.0))
    carrier = box(ac - 21, ac + 21, 0.5 + WALL + 2.5, 0.5 + WALL + 4.1, DOCK_D - 6.0, DOCK_D + 6.0)
    cut = box(ac - 19.2, ac + 19.2, -0.5, 0.5 + WALL + 1, DOCK_D - 3.2, DOCK_D + 3.2)
    cut = cut.fuse(cyl((ac - 13, -0.5, DOCK_D - 8.0), (0, 1, 0), 2.7, 6.0)).fuse(cyl((ac + 13, -0.5, DOCK_D + 8.0), (0, 1, 0), 2.7, 6.0))
    return dict(spring=place(spring, sgn), carrier=place(carrier, sgn)), place(cut, sgn)


# ---------------------------------------------------------------- B packs laid on A's back face, side by side (rear style)
# Reference geometry: dual battery plates (two packs side by side on one flat face) and lay-on snap packs with a face-on multi-pin connector.
R_D0 = PV.TOP1_IN + PV.LID_T + 0.5              # 0.5 mm for a gasket between A's back and the pack
R_T = 24.4                                      # 2.4 floor + 19 pack + 1.5 clear + 1.5 lid
R_Y0, R_Y1 = ye, ye + 139.0
R_CX, R_CY = 6.0, -75.0                         # connector centre: in a 14 mm zone along the packs' meeting edge, over the Pi board where A has depth under its lid


def b_rear(sgn):
    X = lambda a, b: sorted((sgn * a, sgn * b))
    x0, x1 = 0.5, HW
    outer = cq.Workplane(obj=box(*X(x0, x1), R_Y0, R_Y1, R_D0, R_D0 + R_T)).edges("|Z").fillet(8.0).faces(">Z").edges().chamfer(2.0).val()
    lid = outer.intersect(box(-400, 400, -400, 400, R_D0 + R_T - 1.5, R_D0 + R_T + 1))
    cavity = box(*X(x0 + 2.4, x1 - 2.4), R_Y0 + 2.4, R_Y1 - 2.4, R_D0 + 2.4, R_D0 + R_T - 1.5)
    target = box(*X(R_CX - 4, R_CX + 4), R_CY - 19, R_CY + 19, R_D0 - 0.4, R_D0 + 11.3)
    shell = outer.cut(lid).cut(cavity).cut(target).clean()
    cell = box(*X(x1 - 3.4 - 109.0, x1 - 3.4), R_Y0 + 3.5, R_Y0 + 135.5, R_D0 + 2.9, R_D0 + 21.9)
    return dict(shell=shell, lid=lid, cell=cell, target=target)


def a_dock_rear(sgn):
    X = lambda a, b: sorted((sgn * a, sgn * b))
    top = PV.TOP1_IN + PV.LID_T
    spring = box(*X(R_CX - 3, R_CX + 3), R_CY - 19, R_CY + 19, top - 6.5, top + 0.4).fuse(box(*X(R_CX - 1, R_CX + 1), R_CY - 11, R_CY + 11, top - 11.3, top - 8.1))
    carrier = box(*X(R_CX - 5, R_CX + 5), R_CY - 21, R_CY + 21, top - 8.1, top - 6.5)
    cut = box(*X(R_CX - 3.2, R_CX + 3.2), R_CY - 19.2, R_CY + 19.2, top - 3, top + 1)
    pegs = cyl((sgn * 60.0, R_Y0 + 20.0, top), (0, 0, 1), 3.0, 4.0).fuse(cyl((sgn * 105.0, R_Y0 + 20.0, top), (0, 0, 1), 3.0, 4.0))
    latch = box(*X(30, 52), R_Y1 + 0.3, R_Y1 + 6.0, top, top + 7.0)                     # sprung catch on A's back at the pack's upper edge (block only)
    return dict(spring=spring, carrier=carrier, pegs=pegs, latch=latch), cut


# ---------------------------------------------------------------- B pods (pod style): Adi's reference picture of 29 Nov
# A chunky faceted module on each side, long axis along A's slanted side, bottom level with A's bottom, docked on A's side wall
# with a pogo connector, four magnets and a key. Battery: BatterySpace LF-H1P6S4R2WRH-V1, 110 x 71 x 39 (57.6 Wh), lying 39 thick.
P_LA, P_WP = 120.0, 81.0                        # module along the slant, and out from it
P_S = (36.4 - 0.6 * ye + 0.5 + 0.5 * N[0], ye + 0.5 * N[1])     # lower inner corner of the slanted block, on A's slant line run on below the knee
P_D0 = 8.7                                      # underside: 1.1 mm over the highest bit of dish back under the module (7.6)
P_BAT0 = P_D0 + 2.4 + 0.5
P_TOP = P_BAT0 + 39.0 + 1.0 + 2.0


def pod_xy(a, b):
    return (P_S[0] + a * U[0] + b * N[0], P_S[1] + a * U[1] + b * N[1])


def place_pod(shape, sgn):
    out = shape.rotate(V(0, 0, 0), V(0, 0, 1), W_ANG).translate(V(P_S[0], P_S[1], 0))
    return out if sgn > 0 else out.mirror("YZ")


def b_pod(sgn):
    plan = [(HW + 0.5, ye), (HW + 0.5, yk - 0.5), pod_xy(P_LA, 0), pod_xy(P_LA, P_WP), pod_xy(0, P_WP), pod_xy(0, 0)]
    sk = cq.Sketch().polygon(plan + [plan[0]]).vertices().fillet(7.0)
    outer = cq.Workplane("XY").placeSketch(sk).extrude(P_TOP - P_D0).translate((0, 0, P_D0))
    try:
        outer = outer.faces(">Z").edges().chamfer(5.0).val()
    except Exception:
        outer = outer.val()
    isk = cq.Sketch().polygon(plan + [plan[0]]).vertices().fillet(7.0)
    cav_raw = cq.Workplane("XY").placeSketch(isk).extrude(P_TOP - 2.0 - (P_D0 + 2.4)).translate((0, 0, P_D0 + 2.4)).val()
    lid = outer.intersect(box(-400, 400, -400, 400, P_TOP - 2.0, P_TOP + 1))
    cell = box(5.0, 115.0, -76.0, -5.0, P_BAT0, P_BAT0 + 39.0).rotate(V(0, 0, 0), V(0, 0, 1), W_ANG).translate(V(P_S[0], P_S[1], 0))
    target = box(HW + 0.5, HW + 11.8, DOCK_Y - 19.0, DOCK_Y + 19.0, DOCK_D - 4.0, DOCK_D + 4.0)
    mags = None
    for yy, dd in ((DOCK_Y - 16, 14.0), (DOCK_Y + 16, 14.0), (DOCK_Y - 16, 37.0), (DOCK_Y + 16, 37.0)):
        c = cyl((HW + 0.5, yy, dd), (1, 0, 0), 4.0, 3.0)
        mags = c if mags is None else mags.fuse(c)
    pins = cyl((HW + 0.5, DOCK_Y - 12.0, DOCK_D - 8.0), (-1, 0, 0), 2.5, 5.0).fuse(cyl((HW + 0.5, DOCK_Y + 12.0, DOCK_D + 8.0), (-1, 0, 0), 2.5, 5.0))
    button = cyl(pod_xy(18.0, P_WP) + (P_D0 + 16.0,), (N[0], N[1], 0), 5.0, 1.5)
    # shell = outer skin 2.4 thick: hollow it by cutting an inset copy
    inner = outer.intersect(box(-400, 400, -400, 400, P_D0 + 2.4, P_TOP - 2.0))
    inner = cq.Workplane(obj=inner).faces("|Z").shell(-2.4).val() if False else None
    shell = outer.cut(lid).cut(cell).cut(target).clean()                      # drawn solid round the battery for now (no thin-wall hollow yet)
    parts = dict(shell=shell, lid=lid, cell=cell, target=target, mags=mags, pins=pins, button=button)
    return parts if sgn > 0 else {k: v.mirror("YZ") for k, v in parts.items()}


# ---------------------------------------------------------------- B pods moved up onto A's slanted sides (pod2 style)
# Each pod lies along the slanted side from the knee upward and is pitched so its underside follows the dish back, which rises
# along that side. It docks on the slanted wall. A's lower side walls are free again (button back on the right side wall).
Q_T = yk + 0.3                                   # the pod's lower inner corner: at the knee
Q_S = (36.4 - 0.6 * Q_T + 0.5 * N[0], Q_T + 0.5 * N[1])
Q_LA, Q_WP, Q_TH = 126.0, 90.0, 45.0             # along the slant, out from it (14 dock zone + 71 pack + 5), thick (2.4 + 0.5 + 39 + 1 + 2.1)
Q_PITCH = 7.0                                    # degrees: the pod's upper end is higher, like the dish back under it
Q_D0 = float(next((a.split("=")[1] for a in FLAGS if a.startswith("--d0=")), 1.9 if STYLE == "hex" else 1.5))   # underside at the lower end
Q_AC = (-95.0 - Q_T) / U[1]                      # dock centre along the slant (dish y about -95)
Q_DD = 27.0                                      # dock centre height


def place_q(shape, sgn, pitch=True):
    out = shape
    if pitch:
        out = out.rotate(V(0, 0, 0), V(0, 1, 0), -Q_PITCH).translate(V(0, 0, Q_D0))
    out = out.rotate(V(0, 0, 0), V(0, 0, 1), W_ANG).translate(V(Q_S[0], Q_S[1], 0))
    return out if sgn > 0 else out.mirror("YZ")


def b_pod2(sgn):
    raw = cq.Workplane(obj=box(0, Q_LA, -Q_WP, 0, 0, Q_TH)).edges("|Z").fillet(8.0)
    try:
        outer = raw.faces(">Z").edges().chamfer(7.0).faces("<Z").edges().chamfer(2.5).val()
    except Exception:
        outer = raw.val()
    lid = outer.intersect(box(-400, 400, -400, 400, Q_TH - 2.1, Q_TH + 1))
    cell = box(8.0, 118.0, -85.0, -14.0, 2.9, 41.9)
    target = place_q(box(Q_AC - 19, Q_AC + 19, -10.7, 0.6, Q_DD - 4.0, Q_DD + 4.0), sgn, pitch=False)
    mags = None
    for da, dd in ((-27, -7), (27, -7), (-27, 7), (27, 7)):
        c = cyl((Q_AC + da, -3.0, Q_DD + dd), (0, 1, 0), 4.0, 3.0)
        mags = c if mags is None else mags.fuse(c)
    pins = cyl((Q_AC - 24, 0.0, Q_DD - 6.0), (0, 1, 0), 2.5, 5.0).fuse(cyl((Q_AC + 24, 0.0, Q_DD + 6.0), (0, 1, 0), 2.5, 5.0))
    shell = place_q(outer.cut(lid).cut(cell), sgn).cut(target).clean()
    return dict(shell=shell, lid=place_q(lid, sgn), cell=place_q(cell, sgn), target=target, mags=place_q(mags, sgn, pitch=False), pins=place_q(pins, sgn, pitch=False))


def a_dock_q(sgn):
    spring = box(Q_AC - 19, Q_AC + 19, 0.1, 0.5 + WALL + 2.5, Q_DD - 3.0, Q_DD + 3.0).fuse(box(Q_AC - 11, Q_AC + 11, 0.5 + WALL + 4.1, 0.5 + WALL + 7.3, Q_DD - 1.0, Q_DD + 1.0))
    carrier = box(Q_AC - 21, Q_AC + 21, 0.5 + WALL + 2.5, 0.5 + WALL + 4.1, Q_DD - 6.0, Q_DD + 6.0)
    cut = box(Q_AC - 19.2, Q_AC + 19.2, -0.5, 0.5 + WALL + 1, Q_DD - 3.2, Q_DD + 3.2)
    cut = cut.fuse(cyl((Q_AC - 24, -0.5, Q_DD - 6.0), (0, 1, 0), 2.7, 6.0)).fuse(cyl((Q_AC + 24, -0.5, Q_DD + 6.0), (0, 1, 0), 2.7, 6.0))
    return dict(spring=place_q(spring, sgn, False), carrier=place_q(carrier, sgn, False)), place_q(cut, sgn, False)


# ---------------------------------------------------------------- B packs as in Adi's sketch of 29 Nov (hex style)
# Each B pack fills the space beside A: inner edge on A's slanted side, top edge level with A's top, outer edge parallel to the
# slant, then straight down beside A's lower strip to A's bottom edge. The kit's outline is A's own shape, scaled up.
H_W = 94.0                                       # B's width, measured across (x)
H_TOP = -12.0                                    # level with A's top edge


def hex_plan():
    xi = 36.4 - 0.6 * H_TOP + 0.6
    return [(HW + 0.5, ye), (HW + 0.5, yk - 0.5), (xi, H_TOP), (xi + H_W, H_TOP), (HW + 0.5 + H_W, yk), (HW + 0.5 + H_W, ye)]


def b_hex(sgn):
    plan = hex_plan()
    sk = cq.Sketch().polygon(plan + [plan[0]]).vertices().fillet(8.0)
    prism = cq.Workplane("XY").placeSketch(sk).extrude(260).translate((0, 0, -100)).val()
    slab = place_q(box(-300, 400, -400, 400, 0, Q_TH), 1)                       # between the pitched underside and back face
    crest = box(0, 300, -400, 400, 0, 200).rotate(V(0, 0, 0), V(0, 1, 0), 30.0).translate(V(122.0, 0, Q_TH))
    full = prism.intersect(slab).cut(place_q(crest, 1)).clean()                 # above the battery's upper end the back face falls away again
    lid = full.intersect(place_q(box(-300, 400, -400, 400, Q_TH - 2.1, Q_TH + 5), 1))
    cell = place_q(box(8.0, 118.0, -77.0, -6.0, 2.9, 41.9), 1)
    target = box(HW + 0.5, HW + 11.8, DOCK_Y - 19.0, DOCK_Y + 19.0, DOCK_D - 4.0, DOCK_D + 4.0)
    pins = cyl((HW + 0.5, DOCK_Y - 12.0, DOCK_D - 8.0), (-1, 0, 0), 2.5, 5.0).fuse(cyl((HW + 0.5, DOCK_Y + 12.0, DOCK_D + 8.0), (-1, 0, 0), 2.5, 5.0))
    mags = None
    for yy, dd in ((DOCK_Y - 16, 14.0), (DOCK_Y + 16, 14.0), (DOCK_Y - 16, 37.0), (DOCK_Y + 16, 37.0)):
        c = cyl((HW + 0.5, yy, dd), (1, 0, 0), 4.0, 3.0)
        mags = c if mags is None else mags.fuse(c)
    out_of_plan = cell.cut(prism).Volume()
    shell = full.cut(lid).cut(cell).cut(target).clean()
    parts = dict(shell=shell, lid=lid, cell=cell, target=target, pins=pins, mags=mags)
    parts = parts if sgn > 0 else {k: v.mirror("YZ") for k, v in parts.items()}
    return parts, out_of_plan


# ---------------------------------------------------------------- B packs lying on A's back, on the outer third of each side (top3 style)
# Adi, 29 Nov. LF-H pack 110 x 71 x 39 flat on A's back at each side, the middle third left free for the kickstand.
T_W, T_L, T_T = 91.0, 116.0, 45.0               # pack across, up, thick: 2.4 wall + 71 pack + 14 connector strip along the outer edge; 2.4 floor + 39 + 1 + 2.1 lid
T_D0 = PV.TOP1_IN + PV.LID_T + 0.5
T_CX, T_CY = 118.0, -169.5                      # face-on connector: over the empty space beside A's battery, the only deep spot under A's lid there


def top3_plan(off=0.0):
    """Pack outline on A's back (left pack): upright, outer edge on A's side, upper outer corner cut parallel to A's slanted side
    as close to the battery's corner as the wall allows."""
    x0, x1, y0, y1 = HW - T_W, HW, ye, ye + T_L
    c = (x0 + 73.9 + 3.4) + 0.6 * (y1 - 3.0)             # line x = c - 0.6 y through a point 3.4 outside the battery's upper outer corner
    pts = [(x0, y0), (x1, y0), (x1, (c - x1) / 0.6), (c - 0.6 * y1, y1), (x0, y1)]
    w = cq.Workplane("XY").polyline(pts).close()
    return w.offset2D(off) if off else w


def b_top3(sgn):
    x0 = HW - T_W
    raw = top3_plan().extrude(T_T).translate((0, 0, T_D0)).edges("|Z").fillet(7.0)
    try:
        outer = raw.faces(">Z").edges().chamfer(5.0).faces("<Z").edges().chamfer(1.2).val()     # 5 mm back facets; a small undercut where the pack meets A reads as a shadow line
    except Exception:
        outer = raw.val()
    lid = outer.intersect(box(-400, 400, -400, 400, T_D0 + T_T - 2.1, T_D0 + T_T + 1))
    cell = box(x0 + 2.9, x0 + 73.9, ye + 3.0, ye + 113.0, T_D0 + 2.9, T_D0 + 41.9)
    target = box(T_CX - 4, T_CX + 4, T_CY - 19, T_CY + 19, T_D0 - 0.4, T_D0 + 11.3)
    # release slider let into the back face near the upper edge (the catch itself is inside; not modelled)
    recess = box(x0 + 24, x0 + 50, ye + T_L - 16, ye + T_L - 8, T_D0 + T_T - 1.2, T_D0 + T_T + 1)
    slider = box(x0 + 26, x0 + 38, ye + T_L - 15, ye + T_L - 9, T_D0 + T_T - 1.2, T_D0 + T_T - 0.2)
    # four charge lights on the bottom edge face
    leds = None
    for i in range(4):
        c = box(x0 + 30 + 5 * i, x0 + 32.5 + 5 * i, ye - 0.3, ye + 0.6, T_D0 + 30, T_D0 + 32.5)
        leds = c if leds is None else leds.fuse(c)
    shell = outer.cut(lid).cut(cell).cut(target).clean()
    parts = dict(shell=shell, lid=lid.cut(recess), cell=cell, target=target, slider=slider, leds=leds)
    return parts if sgn > 0 else {k: v.mirror("YZ") for k, v in parts.items()}


def a_dock_top3(sgn):
    X = lambda a, b: sorted((sgn * a, sgn * b))
    top = PV.TOP1_IN + PV.LID_T
    spring = box(*X(T_CX - 3, T_CX + 3), T_CY - 19, T_CY + 19, top - 6.5, top + 0.4).fuse(box(*X(T_CX - 1, T_CX + 1), T_CY - 11, T_CY + 11, top - 11.3, top - 8.1))
    carrier = box(*X(T_CX - 4.5, T_CX + 4.5), T_CY - 21, T_CY + 21, top - 8.1, top - 6.5)
    cut = box(*X(T_CX - 3.2, T_CX + 3.2), T_CY - 19.2, T_CY + 19.2, top - 3, top + 1)
    pegs = cyl((sgn * 60.0, ye + 20.0, top), (0, 0, 1), 3.0, 4.0).fuse(cyl((sgn * 100.0, ye + 20.0, top), (0, 0, 1), 3.0, 4.0))
    # low cradle rim on A's back round the pack, only where A is under it
    ring = top3_plan(2.4).extrude(1.5).translate((0, 0, top)).val().cut(top3_plan(0.5).extrude(3).translate((0, 0, top - 1)).val())
    ring = ring.intersect(PV.outline_solid(0, top - 1, top + 3))
    if sgn < 0:
        ring = ring.mirror("YZ")
    return dict(spring=spring, carrier=carrier, pegs=pegs, rim=ring), cut


# ---------------------------------------------------------------- B packs as a band under A (chin style)
# The two LF-H packs lie end to end under A's bottom edge, each in a shell half the dish's width. Together they continue A's
# lower strip downward at the same width and with the same back face. A's back and sides stay clear (kickstand, ports).
C_W, C_H, C_T = HW - 0.5, 2.4 + 71.0 + 1.0 + 2.4, 45.0          # each pack: across, tall, thick
C_Y1 = ye - 0.6                                                  # top face of the band, 0.6 under A's bottom wall (gasket)
C_D0 = PV.TOP1_IN + PV.LID_T - C_T                               # back face flush with A's
C_CX, C_DC = 117.0, 21.8                                         # dock: a 4-pin connector standing across the wall's height, in the space beside A's battery


def b_chin(sgn):
    X = lambda a, b: sorted((sgn * a, sgn * b))
    y0 = C_Y1 - C_H
    raw = cq.Workplane(obj=box(*X(0.5, 0.5 + C_W), y0, C_Y1, C_D0, C_D0 + C_T)).edges("|Z").fillet(8.0)
    try:
        outer = raw.faces(">Z").edges().chamfer(5.0).faces("<Z").edges().chamfer(3.0).val()
    except Exception:
        outer = raw.val()
    lid = outer.intersect(box(-400, 400, -400, 400, C_D0 + C_T - 2.1, C_D0 + C_T + 1))
    cell = box(*X(3.4, 113.4), y0 + 2.9, y0 + 73.9, C_D0 + 2.9, C_D0 + 41.9)
    target = box(*X(C_CX - 4, C_CX + 4), C_Y1 - 11.3, C_Y1 + 0.4, C_DC - 15.0, C_DC + 15.0)
    leds = None
    for i in range(4):
        c = box(*X(52 + 5 * i, 54.5 + 5 * i), y0 - 0.3, y0 + 0.6, C_D0 + 30, C_D0 + 32.5)
        leds = c if leds is None else leds.fuse(c)
    release = box(*X(20, 40), y0 - 0.3, y0 + 0.8, C_D0 + 18, C_D0 + 26)
    shell = outer.cut(lid).cut(cell).cut(target).clean()
    return dict(shell=shell, lid=lid, cell=cell, target=target, leds=leds, slider=release)


def a_dock_chin(sgn):
    X = lambda a, b: sorted((sgn * a, sgn * b))
    yw = ye                                                       # outer face of A's bottom wall
    spring = box(*X(C_CX - 3, C_CX + 3), yw - 0.4, yw + WALL + 2.5, C_DC - 15.0, C_DC + 15.0).fuse(box(*X(C_CX - 1, C_CX + 1), yw + WALL + 4.1, yw + WALL + 7.3, C_DC - 8.0, C_DC + 8.0))
    carrier = box(*X(C_CX - 6, C_CX + 6), yw + WALL + 2.5, yw + WALL + 4.1, C_DC - 16.0, C_DC + 16.0)
    cut = box(*X(C_CX - 3.2, C_CX + 3.2), yw - 1, yw + WALL + 1, C_DC - 15.2, C_DC + 15.2)
    studs = cyl((sgn * 35.0, yw, C_DC), (0, -1, 0), 3.0, 4.0).fuse(cyl((sgn * 85.0, yw, C_DC), (0, -1, 0), 3.0, 4.0))
    return dict(spring=spring, carrier=carrier, pegs=studs), cut


# ---------------------------------------------------------------- B packs standing on edge along A's slanted sides (fin style)
# Adi, 29 Nov: packs vertical against the trapezoid's edges. The LF-H pack stands on its 110 x 39 side: 110 along the slant,
# 39 out from it, 71 tall. This is the orientation in his reference picture (module about 120 x 47 footprint, 81 tall).
# It pushes on square to A's slanted wall: two pins guide it, magnets pull it home, a 4-pin connector meets face-on.
F_LA, F_WP, F_TH = 130.0, 45.0, 77.0            # along the slant (14 mm connector end + 110 pack + walls), out, tall
F_AC, F_DD = 9.5, 21.0                          # connector: in the pod's lower end, standing across the wall's height
if STYLE == "fin":
    Q_PITCH = 7.0


def b_fin(sgn):
    raw = cq.Workplane(obj=box(0, F_LA, -F_WP, 0, 0, F_TH)).edges("|Z").fillet(7.0)
    try:
        outer = raw.faces(">Z").edges().chamfer(6.0).faces("<Z").edges().chamfer(2.0).val()
    except Exception:
        outer = raw.val()
    lid = outer.intersect(box(-400, 400, -400, 400, F_TH - 2.1, F_TH + 1))
    cell = box(16.9, 126.9, -42.4, -3.4, 2.9, 73.9)
    target = place_q(box(F_AC - 4, F_AC + 4, -10.7, 0.6, F_DD - 15.0, F_DD + 15.0), sgn, pitch=False)
    mags = None
    for da, dd in ((30, 20), (30, 33), (115, 24), (115, 35)):
        c = cyl((da, -3.0, dd), (0, 1, 0), 4.0, 3.0)
        mags = c if mags is None else mags.fuse(c)
    pins = cyl((45.0, 0.0, 26.0), (0, 1, 0), 2.5, 5.0).fuse(cyl((100.0, 0.0, 30.0), (0, 1, 0), 2.5, 5.0))
    leds = None
    for i in range(4):
        c = box(-0.4, 0.6, -30 + 5 * i, -27.5 + 5 * i, 40, 42.5)
        leds = c if leds is None else leds.fuse(c)
    shell = place_q(outer.cut(lid).cut(cell), sgn).cut(target).clean()
    return dict(shell=shell, lid=place_q(lid, sgn), cell=place_q(cell, sgn), target=target, mags=place_q(mags, sgn, False), pins=place_q(pins, sgn, False), leds=place_q(leds, sgn))


def a_dock_fin(sgn):
    spring = box(F_AC - 3, F_AC + 3, 0.1, 0.5 + WALL + 2.5, F_DD - 15.0, F_DD + 15.0).fuse(box(F_AC - 1, F_AC + 1, 0.5 + WALL + 4.1, 0.5 + WALL + 7.3, F_DD - 8.0, F_DD + 8.0))
    carrier = box(F_AC - 5, F_AC + 5, 0.5 + WALL + 2.5, 0.5 + WALL + 4.1, F_DD - 16.0, F_DD + 16.0)
    cut = box(F_AC - 3.2, F_AC + 3.2, -0.5, 0.5 + WALL + 1, F_DD - 15.2, F_DD + 15.2)
    cut = cut.fuse(cyl((45.0, -0.5, 26.0), (0, 1, 0), 2.7, 6.0)).fuse(cyl((100.0, -0.5, 30.0), (0, 1, 0), 2.7, 6.0))
    return dict(spring=place_q(spring, sgn, False), carrier=place_q(carrier, sgn, False)), place_q(cut, sgn, False)


# ---------------------------------------------------------------- A as a plain rectangular slab (rect style)
# Adi, 29 Nov: A as a rectangle on the lower ("connected") half of the dish back instead of a trapezoid. The slab is the dish's
# width from its top edge down to A's bottom; its underside still follows the dish back, so the two shoulders beside the recess are shallower.
# (The band style of iteration 28 used the same helper with a lower top edge; its pack functions were removed with that style.)
RECT_TOP = float(next((a.split("=")[1] for a in FLAGS if a.startswith("--top=")), -12.0))


def band_rect(off, d0, d1):
    b = box(-HW + off, HW - off, ye + off, RECT_TOP - off, d0, d1)
    return cq.Workplane(obj=b).edges("|Z").fillet(max(10.0 - off, 1.0)).val()


# ---------------------------------------------------------------- TEDx wings on the trapezoid's slanted sides (twing style)
# Adi, 29 Nov: keep the thin trapezoid A; add the TEDx side packs along its long (slanted) sides. The TEDx wing box (77.2 wide,
# 143.7 long, LF-H pack flat at its lower end, connector zone above it, big facet on the top-outer corner, 45 degree back
# chamfer, titanium grey) lies along each slanted side from the knee upward. Flat back, parallel to A's.
TW_LA, TW_WP = 168.0, 77.2                     # TEDx wing was 143.7 long; here it runs the whole slanted side so the dock clears the plugs in the Pi
import numpy as _np  # noqa: E402
_hf = _np.load(ROOT / "reports" / "dish_heightfield.npz"); _H = _np.nan_to_num(-6.46 - _hf["z"], nan=0.0)
_gx, _gy = _np.meshgrid(_hf["xs"], _hf["ys"])
_a = (_gx - Q_S[0]) * U[0] + (_gy - Q_S[1]) * U[1]; _b = (_gx - Q_S[0]) * N[0] + (_gy - Q_S[1]) * N[1]
_pm = (_a > 1.6) & (_a < 114.6) & (_b > 1.6) & (_b < 75.6)
TW_PK0 = float(_H[_pm].max()) + 1.0 + 1.6 + 0.3                  # the pack's underside: over the highest bit of dish back under it
TW_TOP = TW_PK0 + 39.0 + 0.5 + 1.6                               # the wing's back face
TW_AC = 150.0                                                    # dock centre along the slant: above the Pi's plug room inside A
TW_DD = 30.0
if STYLE == "twing":
    PV.R_CORNER = 5.0                            # tighter top corners on A, so its slanted wall stays straight up to the dock


def place_t(shape, sgn):
    out = shape.rotate(V(0, 0, 0), V(0, 0, 1), W_ANG).translate(V(Q_S[0], Q_S[1], 0))
    return out if sgn > 0 else out.mirror("YZ")


def b_twing(sgn, ko):
    c = 3.0
    raw = box(0, TW_LA, -TW_WP, 0, TW_PK0 - 1.9, TW_TOP)
    raw = raw.cut(PV.prism([(TW_LA - 34.0 - 1, -TW_WP - 1), (TW_LA + 1, -TW_WP - 1), (TW_LA + 1, -TW_WP + 34.0 + 1)], -100, 200))     # TEDx corner facet, top-outer
    raw = cq.Workplane(obj=raw).edges("|Z").edges(cq.selectors.BoxSelector((-3, -TW_WP - 3, -100), (3, -TW_WP + 3, 200))).fillet(7.0).val()   # bottom-outer corner R7
    try:
        raw = cq.Workplane(obj=raw).faces(">Z").edges().chamfer(c).val()
    except Exception:
        pass
    lidL = raw.intersect(box(-50, 400, -400, 50, TW_TOP - 1.6, TW_TOP + 1))
    cellL = box(3.1, 113.1, -74.1, -3.1, TW_PK0, TW_PK0 + 39.0)
    outer = place_t(raw, 1).cut(ko).cut(ko.translate(V(-3.0 * N[0], -3.0 * N[1], 0)))        # underside follows the dish, home and 3 mm out
    lid = place_t(lidL, 1)
    cell = place_t(cellL, 1)
    target = place_t(box(TW_AC - 15, TW_AC + 15, -10.7, 0.6, TW_DD - 4.0, TW_DD + 4.0), 1)
    mags = place_t(cyl((TW_AC - 22, -3.0, TW_DD), (0, 1, 0), 4.0, 3.0).fuse(cyl((60.0, -3.0, TW_DD), (0, 1, 0), 4.0, 3.0)), 1)
    pins = place_t(cyl((TW_AC + 11, 0.0, TW_DD - 7.0), (0, 1, 0), 2.5, 5.0).fuse(cyl((30.0, 0.0, 26.0), (0, 1, 0), 2.5, 5.0)), 1)
    shell = outer.cut(lid).cut(cell).cut(target).clean()
    parts = dict(shell=shell, lid=lid, cell=cell, target=target, mags=mags, pins=pins)
    return parts if sgn > 0 else {k: v.mirror("YZ") for k, v in parts.items()}


def a_dock_twing(sgn):
    spring = box(TW_AC - 15, TW_AC + 15, 0.1, 0.5 + WALL + 2.5, TW_DD - 3.0, TW_DD + 3.0).fuse(box(TW_AC - 8, TW_AC + 8, 0.5 + WALL + 4.1, 0.5 + WALL + 7.3, TW_DD - 1.0, TW_DD + 1.0))
    carrier = box(TW_AC - 14.5, TW_AC + 15.5, 0.5 + WALL + 2.5, 0.5 + WALL + 4.1, TW_DD - 6.0, TW_DD + 6.0)
    cut = box(TW_AC - 15.2, TW_AC + 15.2, -0.5, 0.5 + WALL + 1, TW_DD - 3.2, TW_DD + 3.2)
    cut = cut.fuse(cyl((TW_AC + 11, -0.5, TW_DD - 7.0), (0, 1, 0), 2.7, 6.0)).fuse(cyl((30.0, -0.5, 26.0), (0, 1, 0), 2.7, 6.0))
    return dict(spring=place_t(spring, sgn), carrier=place_t(carrier, sgn)), place_t(cut, sgn)


def wire(pts, r, t0, t1):
    vs = [V(*q) for q in pts]
    edge = cq.Edge.makeSpline(vs, tangents=[V(*t0), V(*t1)])
    return cq.Workplane(cq.Plane(origin=vs[0], xDir=V(1, 0, 0), normal=V(*t0))).circle(r).sweep(cq.Workplane(obj=cq.Wire.assembleEdges([edge]))).val()


WIRES = {}
if STYLE == "notch":
    # solar pair (two 16 AWG, drawn as one 5.2 mm round) from the left pocket, up past the battery's round end under the lid, to the board
    WIRES["wire_pv"] = wire([(118, NY + WALL + 5, 10.5), (117, -160, 24), (106.3, -140, 34.5), (106.0, -128, 34.5), (96, -118, 26)], 2.6, (0, 1, 0), (-1, 1, -1))
    # USB lead (4 mm) from the right pocket to the Pi's plug room
    WIRES["wire_usb"] = wire([(-118, NY + WALL + 18, 15.0), (-115, -150, 26), (-106.3, -138, 34.0), (-105.5, -128, 34.0), (-96, -120, 31), (-75, -106, 30)], 2.0, (0, 1, 0), (1, 0.4, 0))

if STYLE == "chin":
    WIRES["wire_pv"] = wire([(HW - WALL - 5, -186.0, 21.0), (114, -176, 27), (107.8, -163, 33.5), (106.4, -140, 34.0), (106.0, -128, 34.0), (96, -118, 26)], 2.6, (-1, 0.3, 0), (-1, 1, -1))
    WIRES["wire_usb"] = wire([(-HW + WALL + 18, -186.0, 18.0), (-110.5, -180, 23), (-108.8, -172, 30), (-107.2, -160, 34.2), (-106.3, -140, 34.3), (-105.5, -128, 34.0), (-96, -120, 31), (-75, -106, 30)], 2.0, (0, 1, 0.6), (1, 0.4, 0))
elif STYLE == "top3":
    WIRES["wire_pv"] = wire([(110.0, ye + WALL + 5, 31.0), (107.8, -188, 33.0), (106.6, -170, 34.0), (106.3, -140, 34.0), (106.0, -128, 34.0), (96, -118, 26)], 2.6, (0, 1, 0), (-1, 1, -1))
    WIRES["wire_usb"] = wire([(-116.5, ye + WALL + 18, 14.5), (-110, -176, 24), (-107, -168, 33), (-106.3, -140, 34.3), (-105.5, -128, 34.0), (-96, -120, 31), (-75, -106, 30)], 2.0, (0, 1, 0), (1, 0.4, 0))
elif STYLE in ("kit", "wing", "pod", "hex", "band") or UP:
    WIRES["wire_pv"] = wire([(113.5, ye + WALL + 5, 31.0), (112, -185, 33), (107.5, -165, 34.5), (106.3, -140, 34.5), (106.0, -128, 34.5), (96, -118, 26)], 2.6, (0, 1, 0), (-1, 1, -1))
    WIRES["wire_usb"] = wire([(-116.5, ye + WALL + 18, 14.5), (-112, -176, 27), (-107.5, -165, 34.3), (-106.3, -140, 34.3), (-105.5, -128, 34.0), (-96, -120, 31), (-75, -106, 30)], 2.0, (0, 1, 0), (1, 0.4, 0))
elif FL:
    WIRES["wire_pv"] = wire([(118, ye + WALL + 5, 13.0), (117, -165, 24), (106.3, -140, 34.5), (106.0, -128, 34.5), (96, -118, 26)], 2.6, (0, 1, 0), (-1, 1, -1))
    WIRES["wire_usb"] = wire([(-118, ye + WALL + 18, 15.0), (-112, -176, 27), (-107.5, -165, 34.3), (-106.3, -140, 34.3), (-105.5, -128, 34.0), (-96, -120, 31), (-75, -106, 30)], 2.0, (0, 1, 0), (1, 0.4, 0))


def main():
    body = PV.outline_solid(0, -60, PV.TOP1_IN)
    cav = PV.outline_solid(WALL, -60, PV.TOP1_IN + 1)
    if STYLE == "notch":
        for sgn in (1, -1):
            x0, x1 = sorted((sgn * NX, sgn * 200.0))
            body = body.cut(box(x0, x1, ye - 20, NY, -100, 200))
            g0, g1 = sorted((sgn * (NX - WALL), sgn * 200.0))
            cav = cav.cut(box(g0, g1, ye - 20, NY + WALL, -100, 200))
    if STYLE in ("band", "rect"):
        body = body.fuse(band_rect(0, -60, PV.TOP1_IN))
        cav = cav.fuse(band_rect(WALL, -60, PV.TOP1_IN + 1))
    base = body.cut(PV.keepout(0.0, 0.0)).cut(cav.cut(PV.keepout(PV.FLOOR, WALL)))
    for b, h in P.values():
        base = base.cut(h)
    BP, AD = {}, {}
    if STYLE == "wing":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_wing(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_wing(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bfuse_{n}": b["fuse"], f"bpins_{n}": b["pins"]})
    LIDCUT = []
    if STYLE == "rear":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_rear(sgn)
            LIDCUT.append(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_rear(sgn)
            BP.update({f"bshell_{n}": b["shell"].cut(d["pegs"]), f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"]})
    if STYLE == "hex":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b, oop = b_hex(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bmags_{n}": b["mags"], f"bpins_{n}": b["pins"]})
        check("B battery inside the pack's outline", oop < 0.01, f"{oop:.1f} mm3 outside")
    if STYLE == "twing":
        ko_ = PV.keepout(0.0, 0.0)
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_twing(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_twing(sgn, ko_)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bmags_{n}": b["mags"], f"bpins_{n}": b["pins"]})
    if STYLE == "fin":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_fin(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_fin(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bmags_{n}": b["mags"], f"bpins_{n}": b["pins"], f"bleds_{n}": b["leds"]})
    if STYLE == "pod2":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_q(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_pod2(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bmags_{n}": b["mags"], f"bpins_{n}": b["pins"]})
    if STYLE == "pod":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_pod(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bmags_{n}": b["mags"], f"bpins_{n}": b["pins"], f"bbutton_{n}": b["button"]})
    if STYLE == "chin":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_chin(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_chin(sgn)
            BP.update({f"bshell_{n}": b["shell"].cut(d["pegs"]), f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bleds_{n}": b["leds"], f"bslider_{n}": b["slider"]})
    if STYLE == "band":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_band(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_band(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bmags_{n}": b["mags"], f"bpins_{n}": b["pins"]})
    if STYLE == "top3":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_top3(sgn)
            LIDCUT.append(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_top3(sgn)
            BP.update({f"bshell_{n}": b["shell"].cut(d["pegs"]), f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bslider_{n}": b["slider"], f"bleds_{n}": b["leds"]})
    if UP:
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock_up(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_upright(sgn)
            BP.update({f"bshell_{n}": b["shell"], f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bpins_{n}": b["pins"]})
    if STYLE == "kit":
        for sgn, n in ((1, "L"), (-1, "R")):
            d, cut = a_dock(sgn)
            base = base.cut(cut)
            AD.update({f"dock_{k}{n}": v for k, v in d.items()})
            b = b_pack(sgn)
            BP.update({f"bshell_{n}": b["shell"].fuse(b["hook"]), f"lid_b{n}": b["lid"], f"bcell_{n}": b["cell"], f"btarget_{n}": b["target"], f"bfuse_{n}": b["fuse"], f"bpins_{n}": b["pins"]})
    for x in (LX, -LX):
        base = base.cut(cyl((x, yt + 1, 27.0 if FL else 33.5), (0, -1, 0), 2.7, WALL + 2))
    base = base.clean()
    lid = PV.outline_solid(0, PV.TOP1_IN, PV.TOP1_IN + PV.LID_T)
    if STYLE in ("band", "rect"):
        lid = lid.fuse(band_rect(0, PV.TOP1_IN, PV.TOP1_IN + PV.LID_T)).clean()
    if STYLE == "notch":
        for sgn in (1, -1):
            x0, x1 = sorted((sgn * NX, sgn * 200.0))
            lid = lid.cut(box(x0, x1, ye - 20, NY, -100, 200))
    for c in LIDCUT:
        lid = lid.cut(c)
    check("base is one valid solid", base.isValid() and len(base.Solids()) == 1, f"{len(base.Solids())} solid(s)")
    inner = {k: (v.mirror("YZ") if k.startswith(("pi_", "board")) else v) for k, v in dict(battery=PV.battery(), **PV.pi_stack(), **PV.board()).items()}
    if STYLE == "twing":                         # the plugs in the Pi only reach y -45.9 (its uppermost USB socket); trim the allowance to that
        inner["pi_plug_room"] = inner["pi_plug_room"].intersect(box(-400, 400, -400, -45.4, -100, 200))
    ports = {k: v[0] for k, v in P.items()}
    if STYLE in ("kit", "wing", "rear", "pod", "pod2", "hex", "top3", "band", "chin", "fin", "twing") or UP:
        bad = []
        for k, sld in AD.items():
            for a, t in list(inner.items()) + list(ports.items()) + list(WIRES.items()):
                if a != "port_buttonring" and BA.vol_common(sld, t) > 0.01:
                    bad.append(f"{k} / {a}")
        for n in "LR":
            sh = BP[f"bshell_{n}"]
            for a in [q for q in (f"bcell_{n}", f"bfuse_{n}") if q in BP]:
                if BA.vol_common(sh, BP[a]) > 0.01:
                    bad.append(f"bshell_{n} / {a}")
            v = BA.vol_common(sh, base) + (BA.vol_common(BP[f"bpins_{n}"], base) if f"bpins_{n}" in BP else BA.vol_common(sh, lid) + sum(BA.vol_common(sh, q) for q in LEADS.values()) + sum(BA.vol_common(sh, q) for q in ports.values()))
            if v > 0.01:
                bad.append(f"B pack {n} / A shell {v:.1f} mm3")
        check("docks: spring halves and carriers clear of A's parts and ports; B packs clear of A; B contents inside their shells", not bad, ", ".join(bad))
        if STYLE == "twing":
            zb = BP["bshell_L"].BoundingBox(); top = PV.TOP1_IN + PV.LID_T
            check("wing size", True, f"kit {2 * zb.xmax:.0f} wide; wing {TW_LA:.1f} along the slant x {TW_WP:.1f} out, back face {TW_TOP:.1f} against A's {top:.1f} ({TW_TOP - top:.1f} proud); pack underside {TW_PK0:.1f}; wing spans y {zb.ymin:.0f}..{zb.ymax:.0f}")
        if STYLE == "fin":
            zb = BP["bshell_L"].BoundingBox(); zl = BP["lid_bL"].BoundingBox(); top = PV.TOP1_IN + PV.LID_T
            lo = Q_D0 + F_TH / math.cos(math.radians(Q_PITCH))
            check("fin size", True, f"kit {2 * zb.xmax:.0f} wide; pod {F_LA:.0f} along the slant x {F_WP:.0f} out x {F_TH:.0f} tall; pod back face {lo:.1f} at its lower end, {zl.zmax:.1f} at its upper end; A is {top:.1f}; pod spans y {zb.ymin:.0f}..{zb.ymax:.0f}")
        if STYLE == "chin":
            hang = PV.YB - (C_Y1 - C_H)
            check("chin size", True, f"kit 260 wide; hangs {hang:.0f} below the dish with the packs on ({PV.YB - ye:.0f} without); each pack {C_W:.1f} x {C_H:.1f} x {C_T:.0f}; back face flush with A at {PV.TOP1_IN + PV.LID_T:.1f}, front at {C_D0:.1f}")
        if STYLE == "band":
            check("band size", True, f"kit {2 * (BD_X0 + BD_W):.0f} wide; B {BD_W:.1f} across x {BD_L:.0f} x {BD_T:.0f}, back face flush with A at {PV.TOP1_IN + PV.LID_T:.1f}, front at {BD_D0:.1f}; A's straight side wall {BD_L:.0f} tall")
        if STYLE == "top3":
            top = PV.TOP1_IN + PV.LID_T
            check("thickness with the packs on", True, f"{T_D0 + T_T:.1f} behind the recess floor at the packs, {top:.1f} elsewhere; free strip between the packs {2 * (HW - T_W):.0f} wide; pack {T_W:.0f} x {T_L:.0f} x {T_T:.0f}")
        if STYLE == "hex":
            zl = BP["lid_bL"].BoundingBox(); zb = BP["bshell_L"].BoundingBox(); top = PV.TOP1_IN + PV.LID_T
            check("B height", True, f"B back face from {zl.zmin + 2.1:.1f} at the bottom to {zl.zmax:.1f} at its crest; A is {top:.1f} ({zl.zmax - top:.1f} proud at the crest); underside from {zb.zmin:.1f}; kit {2 * zb.xmax:.0f} wide")
        if STYLE == "pod2":
            zb = BP["bshell_L"].BoundingBox(); zl = BP["lid_bL"].BoundingBox(); top = PV.TOP1_IN + PV.LID_T
            lo = Q_D0 + Q_TH / math.cos(math.radians(Q_PITCH))
            check("pod height", True, f"pod back face {lo:.1f} at its lower end, {zl.zmax:.1f} at its upper end; A is {top:.1f} (pod {lo - top:.1f} to {zl.zmax - top:.1f} proud); underside from {zb.zmin:.1f}")
        if STYLE == "pod":
            check("pod thickness", True, f"pod back face {P_TOP:.1f} behind the recess floor, {P_TOP - (PV.TOP1_IN + PV.LID_T):.1f} proud of A's back; underside {P_D0:.1f}; module {P_LA:.0f} x {P_WP:.0f} x {P_TOP - P_D0:.1f}")
        if STYLE == "rear":
            check("thickness with the packs on", True, f"{R_D0 + R_T:.1f} behind the recess floor over the lower {R_Y1 - R_Y0:.0f} mm; {PV.TOP1_IN + PV.LID_T:.1f} above that and with the packs off")
        bbx = BP["bshell_L"].BoundingBox()
        check("kit size", True, f"{2 * bbx.xmax:.0f} wide with both B packs; B shell {UP_W if UP else (W_WP if STYLE == 'wing' else B_OUT):.1f} x {B_LEN:.0f} x {B_T:.1f}, back face flush with A; B spans y {bbx.ymin:.0f}..{bbx.ymax:.0f}")
    for k, s in inner.items():
        v = BA.vol_common(s, base) + BA.vol_common(s, lid)
        check(f"{k} clear of the shell and lid", v < 0.01, f"{v:.2f} mm3")
    clash = []
    names = list(inner)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("_")[0] != b.split("_")[0] and BA.vol_common(inner[a], inner[b]) > 0.01:
                clash.append(f"{a} / {b}")
    for k, s in ports.items():
        if k == "port_buttonring":
            continue
        for a, t in inner.items():
            if BA.vol_common(s, t) > 0.01:
                clash.append(f"{k} / {a}")
        for k2, s2 in ports.items():
            if k2 > k and "button" not in (k + k2) and BA.vol_common(s, s2) > 0.01:
                clash.append(f"{k} / {k2}")
        v = BA.vol_common(s, lid)
        if v > 0.01:
            clash.append(f"{k} / lid")
    check("no part or port body overlaps another", not clash, ", ".join(clash))
    for k, s in LEADS.items():
        hit = [a for a, t in inner.items() if a != "pi_plug_room" and BA.vol_common(s, t) > 0.01]
        check(f"{k} clear of the parts inside", not hit, ", ".join(hit))
    for k, s in WIRES.items():
        hit = [a for a, t in inner.items() if a != "pi_plug_room" and BA.vol_common(s, t) > 0.01]
        v = BA.vol_common(s, base) + BA.vol_common(s, lid)
        check(f"{k} has a clear run from its port to the board / Pi", not hit and v < 0.01, (", ".join(hit) + f" shell {v:.1f} mm3").strip())
    if STYLE == "rect":
        import numpy as _np
        hfz = _np.load(ROOT / "reports" / "dish_heightfield.npz"); Hh = _np.nan_to_num(-6.46 - hfz["z"], nan=0.0)
        gx_, gy_ = _np.meshgrid(hfz["xs"], hfz["ys"])
        m = (gy_ < RECT_TOP - WALL) & (gy_ > PV.YB) & (abs(gx_) < HW - WALL) & (abs(gx_) > 36.4 - 0.6 * gy_)
        depth = PV.TOP1_IN - (Hh[m] + 1.0 + PV.FLOOR)
        check("room gained in the two shoulders", True, f"{m.sum():.0f} mm2 of floor beside the trapezoid, {depth.min():.0f} to {depth.max():.0f} mm deep inside (median {_np.median(depth):.0f}); {int((depth >= 18.6).sum())} mm2 deep enough for the board (18.6), {int((depth >= 30.5).sum())} mm2 for the 28 mm battery")
    bb = base.BoundingBox()
    check("size", True, f"{bb.xlen:.0f} wide x {bb.ylen:.0f} tall x {PV.TOP1_IN + PV.LID_T:.1f} thick, hangs {PV.YB - bb.ymin:.0f} below the dish")
    dish = None
    if "--no-dish" not in FLAGS:
        dish = cq.importers.importStep(str(ROOT / "references" / "Starlink_G4_Mini_Dish.stp")).val()
        dish_d = dish.intersect(cq.Solid.makeBox(160, 320, 60, V(0, -160, -40))).mirror("XY").translate(V(0, 0, -6.46))
        half = box(0, 400, -400, 100, -100, 100)
        for side, part in (("+x side", base.intersect(half)), ("-x side (mirrored)", base.mirror("YZ").intersect(half))):
            v, g = BA.vol_common(part, dish_d), BA.dist(part, dish_d)
            check(f"shell vs the dish STEP, {side}: no interference", v < 0.01, f"{v:.2f} mm3, gap {g:.2f} mm")
        ad = cq.importers.importStep(str(ROOT / "step" / "dome_A_v41_adapter.step")).val().mirror("XY").translate(V(0, 0, -6.46))
        v = BA.vol_common(ad, base)
        abb = ad.BoundingBox()
        check("v1 latch plate (v41 adapter, as it is) fits under this box without touching it", v < 1.0,
              f"{v:.1f} mm3 common; plate spans x {abb.xmin:.0f}..{abb.xmax:.0f}, y {abb.ymin:.0f}..{abb.ymax:.0f}, d {abb.zmin:.1f}..{abb.zmax:.1f}")
        if STYLE in ("kit", "wing", "rear", "pod", "pod2", "hex", "top3", "band", "chin", "fin", "twing") or UP:
            v, g = BA.vol_common(BP["bshell_L"], dish_d), BA.dist(BP["bshell_L"], dish_d)
            check("B pack vs the dish STEP: no interference", v < 0.01, f"{v:.2f} mm3, gap {g:.2f} mm")
        for k, s in LEADS.items():
            part = s if k == "lead_dc" else s.mirror("YZ")
            v = BA.vol_common(part, dish_d)
            check(f"{k} vs the dish STEP (plug inside the socket excepted)", v < 400.0, f"{v:.0f} mm3 common, all of it the plug in its socket if small")
    allp = dict(base=base, lid=lid, **inner, **ports, **LEADS, **WIRES, **AD, **BP)
    comp = cq.Compound.makeCompound([BA.to_dish(s) for s in allp.values()])
    cq.exporters.export(cq.Workplane(obj=comp), str(V2 / "out" / "step" / f"prelim_ports_{STYLE}_assembly.step"))
    (V2 / "state" / f"prelim_ports_{STYLE}_checks.json").write_text(json.dumps(CHECKS, indent=1))
    fails = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass")
    if "--no-render" not in FLAGS:
        import prelim_trap_render as R
        R.SUB.update(port_pv1=(0.75, 0.1, 0.1), port_pv2=(0.75, 0.1, 0.1), port_usb=(0.1, 0.35, 0.75), port_button=(0.75, 0.75, 0.78),
                     port_buttonring=(0.2, 0.9, 0.4), port_vent=(0.15, 0.15, 0.15), port_m8=(0.85, 0.6, 0.1), lead_dc=(0.1, 0.1, 0.1), lead_eth=(0.1, 0.35, 0.75), wire_pv=(0.85, 0.1, 0.1), wire_usb=(0.1, 0.35, 0.75))
        if STYLE == "twing":
            R.COL.update(base=(0.17, 0.18, 0.20), lid=(0.17, 0.18, 0.20))
        for n in "LR":
            R.SUB.update({f"bshell_{n}": (0.55, 0.56, 0.59) if STYLE == "twing" else (0.80, 0.80, 0.78), f"lid_b{n}": (0.55, 0.56, 0.59) if STYLE == "twing" else (0.20, 0.21, 0.23), f"bcell_{n}": (0.23, 0.44, 0.71), f"btarget_{n}": (0.85, 0.65, 0.1),
                          f"bfuse_{n}": (0.9, 0.5, 0.1), f"bpins_{n}": (0.6, 0.6, 0.6), f"dock_spring{n}": (0.85, 0.65, 0.1), f"dock_carrier{n}": (0.1, 0.45, 0.2), f"dock_pegs{n}": (0.6, 0.6, 0.6), f"dock_latch{n}": (0.9, 0.45, 0.1), f"bmags_{n}": (0.75, 0.75, 0.78), f"bbutton_{n}": (0.9, 0.45, 0.1), f"bslider_{n}": (0.9, 0.45, 0.1), f"bleds_{n}": (0.95, 0.95, 0.9), f"dock_rim{n}": (0.30, 0.31, 0.33)})
        R.render(allp, dish, V2 / "out" / "views", PV.TOP1_IN, prefix=f"prelim_ports_{STYLE}")
        R.extra_shots(allp, dish, V2 / "out" / "views", f"prelim_ports_{STYLE}")


if __name__ == "__main__":
    main()
