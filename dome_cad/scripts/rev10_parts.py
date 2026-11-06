"""Dome P1 rev10: reference solids of every bought part, connector body and reserved zone, from rev10/layout.json.

All built in the h frame (build_A_v41_cq) and returned in the dish frame. Used by assemble_rev10, audit_rev10 and
draw_rev10, so the assembly, the interference checks and the drawings show the same thing.

  bought()   name -> (solid, group, colour)   real-shaped parts and connector bodies (modules, ports, Powerpoles)
  zones()    name -> (solid, kind)            every layout.json zone (components, connectors, wiring, reserved)
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev10_layout as R      # noqa: E402
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import layout_p1 as L         # noqa: E402

box = A.box
BLUE, GREEN, ORANGE, RED, PURPLE, GREY, DARK = (0.2, 0.45, 0.85), (0.2, 0.7, 0.3), (0.9, 0.6, 0.1), (0.85, 0.2, 0.2), (0.48, 0.25, 0.75), (0.6, 0.6, 0.62), (0.15, 0.15, 0.17)


def to_d(s):
    return A.oriented(A.to_dish(s))


def h_(u):
    return L.D - u


def ubox(x0, x1, y0, y1, u0, u1):
    return box(x0, x1, y0, y1, h_(u1), h_(u0))


def chamfered_box(x0, x1, y0, y1, h0, h1, c):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, h1 - h0, centered=False).edges("|Z").chamfer(c).val()
            .translate(cq.Vector(x0, y0, h0)))


def comp(name):
    return R.item(name)


def bought():
    out = {}
    b = L.A_BRICK
    out["brick_A"] = (chamfered_box(*b["x"], *b["y"], *b["t"], L.BRICK["corner"]), "battery", BLUE)
    pb = L.PACK_BRICK
    br = chamfered_box(*pb["x"], *pb["y"], h_(pb["u"][1]), h_(pb["u"][0]), 1.5)
    out["brick_R"] = (br, "battery", BLUE)
    out["brick_L"] = (br.mirror("YZ"), "battery", BLUE)
    # Pi stack: envelope (90 x 62 x 40, rev9) with the boards drawn inside it for the pictures
    out["pi_stack"] = (R.zone_h("Pi stack"), "compute", GREEN)
    # boost: metal case on the plate, six 1 mm pins up (trimmed to 2 mm), at the two short ends
    x0, x1, y0, y1, _, u0, u1 = comp("boost 12 to 24 V")["zone"]
    case = ubox(x0, x1, y0, y1, u0 + 0.5, u1)          # 0.5 mm thermal pad under it
    pad = ubox(x0, x1, y0, y1, u0, u0 + 0.5)
    pins = None
    xc = (x0 + x1) / 2
    for yy in (y1 - 2.5, y0 + 2.5):                    # pin rows 2.54 from each short end, 45.72 apart
        for dx in (-10.16, 0.0, 10.16):
            p = cq.Solid.makeCylinder(0.5, 2.0, cq.Vector(xc + dx, yy, h_(u1) - 2.0))
            pins = p if pins is None else pins.fuse(p)
    out["boost RSDW60F-24"] = (case.fuse(pins), "power", PURPLE)
    out["boost thermal pad"] = (pad, "power", DARK)
    # GV-5-MOD (reserved): board on a 12.7 mm IDC stack, header end toward -y
    g = comp("GV-5-MOD MPPT (reserved)")["zone"]
    gb = ubox(g[0], g[1], g[2], g[3], 6.0 + 12.7, 6.0 + 12.7 + 1.6)
    hdr = ubox(g[0] + 30.0, g[0] + 61.0, g[2] + 2.0, g[2] + 12.0, 6.0 + 1.0, 6.0 + 12.7)   # 2x12 header + IDC (ESTIMATE position)
    spc = None
    for xx, yy in ((g[1] - 5.0, g[3] - 5.0), (g[1] - 5.0, g[2] + 5.0)):
        s_ = cq.Solid.makeCylinder(2.5, 12.7, cq.Vector(xx, yy, h_(6.0 + 12.7)))
        spc = s_ if spc is None else spc.fuse(s_)
    out["GV-5-MOD (reserved)"] = (gb.fuse(hdr).fuse(spc), "power", ORANGE)
    # Relay 3 Click: board on VHB, two SRD relays (19 x 15.5 x 15.3), 2 x 3-way screw terminals on the long edge
    r = comp("relay (Starlink on/off)")["zone"]
    rb = ubox(r[0], r[1], r[2], r[3], 4.0, 5.6)
    for rx in (r[0] + 6.0, r[0] + 30.0):
        rb = rb.fuse(ubox(rx, rx + 19.0, r[2] + 2.0, r[2] + 17.5, 5.6, 5.6 + 15.3))
    rb = rb.fuse(ubox(r[0] + 2.0, r[1] - 2.0, r[3] - 7.5, r[3] - 0.5, 5.6, 5.6 + 10.0))
    out["Relay 3 Click"] = (rb, "control", RED)
    # BME688 breakout on the sensor chamber's posts
    s = comp("BME688 sensor")["zone"]
    out["BME688 breakout"] = (ubox(s[0], s[1], s[2], s[3], s[5], s[6]), "sensor", GREEN)
    # bus + fuses bundle (zone as drawn)
    out["bus + fuses"] = (R.zone_h("bus + fuses"), "power", ORANGE)
    # rear ports: the bodies behind the wall (nut + body) as parts
    yin = L.Y_TAIL + L.WALL
    for pt in L.PORTS:
        hh = h_(pt["u"])
        nut = cq.Solid.makeCylinder(pt["nut_r"], 3.0, cq.Vector(pt["x"], yin, hh), cq.Vector(0, 1, 0))
        body = cq.Solid.makeCylinder(pt["hole_r"] + R.J["ports"]["body_r_extra"], pt["body_len"], cq.Vector(pt["x"], yin, hh), cq.Vector(0, 1, 0))
        out[f"port: {pt['name']}"] = (nut.fuse(body), "port", DARK)
    v = R.SENSOR_VENT
    vent = cq.Solid.makeCylinder(v["nut_r"], v["nut_t"], cq.Vector(v["x"], v["y"], h_(3.0 + v["nut_t"])))
    vent = vent.fuse(cq.Solid.makeCylinder(v["hole_r"] - 0.1, 3.0, cq.Vector(v["x"], v["y"], h_(3.0 + v["nut_t"] + 3.0))))
    out["port: sensor vent M12 (inside)"] = (vent, "port", DARK)
    for side in ("a", "b"):
        h = M.pp_housing(side)
        out[f"powerpole_{side}_R"] = (h, "link", RED)
        out[f"powerpole_{side}_L"] = (h.mirror("YZ"), "link", RED)
    for i, hg in enumerate(M.stand_hinges(L.STAND["phi"][L.PROP_TILT])):
        out[f"friction_hinge_{'R' if i == 0 else 'L'}"] = (hg, "stand", DARK)
    return {n: (to_d(s_), g_, c_) for n, (s_, g_, c_) in out.items()}


def zones():
    return {n: (to_d(R.zone_h(n)), v["kind"]) for n, v in R.ZONES.items()}
