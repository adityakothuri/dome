"""Battery fit tests: load a variant's layout.json and point the rev10 builders at it; build every bought part.

    import vfit as V
    J = V.load("v2_k157_plate")      # patches layout_p1 (via rev10_layout) in place; returns the JSON
    V.L, V.M, V.A, V.B10             # the rev10 layout table and builders, now reading this variant
    V.bought()                       # name -> (solid in the h frame, group, mass_g, colour)
    V.zones()                        # name -> (solid in the h frame, kind)

Nothing here holds a dimension of its own: every number is in the variant's layout.json (fit block) or inherited from
rev10/layout.json and scripts/layout_p1.py. Solids are built in the h frame of build_A_v41_cq (z = h, h = -9.5 - z_dish)
and exported in the dish frame.
"""
import json
import math
import sys
from pathlib import Path

import cadquery as cq

FIT = Path(__file__).resolve().parent.parent
ROOT = FIT.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import rev10_layout as R      # noqa: E402  (patches layout_p1 from rev10/layout.json first)
import build_A_v41_cq as A    # noqa: E402
import build_p1_cq as M       # noqa: E402
import build_rev10_cq as B10  # noqa: E402
import layout_p1 as L         # noqa: E402

PI_HOLES_REV10 = list(L.PI_HOLES)
BAT = json.loads((FIT / "batteries.json").read_text())
VARIANTS = ["v0_rev10_brick", "v1_r567_stick", "v2_k157_plate", "v3_talentcell_lf4011"]
box = A.box
J = F = None

GREY, DGREY, PURPLE, LPURPLE, DARK, ORANGE, GREEN = (0.72, 0.72, 0.74), (0.45, 0.45, 0.48), (0.42, 0.18, 0.66), (0.70, 0.55, 0.88), (0.2, 0.2, 0.22), (0.85, 0.6, 0.2), (0.35, 0.65, 0.4)


def load(variant):
    """Read the variant's JSON and patch the rev10 table (layout_p1) so the rev10 builders build this variant."""
    global J, F
    J = json.loads((FIT / variant / "layout.json").read_text())
    F = J["fit"]
    R.J = J                                            # sensor chamber, sensor vent (unchanged copies of rev10's)
    L.A_X, L.D, L.X_OUT, L.PACK_FRONT = F["A_X"], F["D"], F["X_OUT"], F["PACK_FRONT"]
    L.Y_TAIL = F.get("Y_TAIL", -192.5)
    # kickstand panel runs from the tail to 6 mm behind the hinge axis: follows the tail (layout_p1 derives these at import)
    L.STAND["panel_y"] = (L.Y_TAIL + 1.0, -66.0)
    L.STAND["reach"] = L.STAND["hinge"][0] - L.STAND["panel_y"][0] - L.STAND["edge_r"]
    L.STAND["phi"] = {t: L.stand_phi(t) for t in L.KICK_TILTS}
    ax, gap = L.A_X, L.GAP
    # everything layout_p1 derives from A_X / X_OUT / PACK_FRONT, recomputed in the same order
    L.CONN_BLOCK = dict(L.CONN_BLOCK, x=(ax + gap - 19.0, ax + gap))
    L.CONN = dict(L.CONN, x=L.CONN_BLOCK["x"][0] + 6.5)
    L.HOUSE_X0 = L.CONN_BLOCK["x"][0] - L.CONN_BLOCK["cl"] - L.CONN_BLOCK["wall_x"]
    # shallow units (v5, D 49): the pack's connector block must stay under the pack's top (rev10's n 37 assumed D 86)
    n1 = min(37.0, L.D - L.PACK_TOP_H - L.PACK_FLOOR - 1.4)
    L.CONN_BLOCK = dict(L.CONN_BLOCK, n=(5.0, n1))
    L.THUMB = dict(L.THUMB, x=ax - 4.6, n=min(30.0, n1 - 4.8))
    L.Y_DIAG = -2.0 - (ax - 43.5) * 147.0 / 76.5
    L.RAIL = dict(L.RAIL, lip_y1=min(L.Y_DIAG - 0.3, L.PACK_FRONT - 0.01), groove_y1=L.Y_DIAG + 1.7, y_wall=L.Y_DIAG + 2.2)
    px0, px1 = ax + gap + L.PACK_WALL, L.X_OUT - L.PACK_WALL
    L.PACK_LID = dict(L.PACK_LID, screws=[(x, y) for x in (px0 + 3.8, px1 - 3.8)
                                          for y in (L.Y_TAIL + L.PACK_WALL + 3.8, L.PACK_FRONT - L.PACK_WALL - 3.8)])
    L.COVER_SCREWS = ([(sx * 47.4, -20.0) for sx in (1, -1)] + [(sx * 61.9, -48.0) for sx in (1, -1)]
                      + [(sx * (ax - 6.6), -135.0) for sx in (1, -1)] + [(sx * (L.HOUSE_X0 + 4.5), L.Y_TAIL + 5.0) for sx in (1, -1)])
    p = J["plate"]
    L.PLATE = dict(x=tuple(p["x"]), y=tuple(p["y"]), u=tuple(p["u"]), window=p["window_inset"], material=p["material"], spacers="none")
    L.PCB_STANDOFFS = []
    if F.get("pi_holes"):
        L.PI_HOLES = [tuple(h) for h in F["pi_holes"]]
    elif not F.get("pi_posts", True):
        L.PI_HOLES = []                                # Pi not hung from the top floor (v4: on standoffs under the battery)
    else:
        L.PI_HOLES = list(PI_HOLES_REV10)
    # rear ports: rev10's PORTS (u 33, same holes); v2 adds a sealed charge port for A's battery
    ports = [dict(pt) for pt in L.PORTS]
    names = {round(q["x"]): q["name"] for q in F["ports"]}
    for pt in ports:
        pt["name"] = names.get(round(pt["x"]), pt["name"])
    if F.get("side_ports"):
        ports = []                                     # v5: the ports are on A's side walls (cut in build.py), none on the rear face
    if F.get("charge_ports") and F["charge_ports"].get("A"):
        cx, cu = F["charge_ports"]["A"]
        ports.append(dict(name="charge port M12 (A battery, sealed)", x=cx, u=cu, hole_r=6.0, nut_r=8.5, body_len=18.0, out=((9.5, 20.0),)))
    L.PORTS = ports
    return J


# ---------------------------------------------------------------- frame helpers (h frame)
def h_(ref, d):
    return d if ref == "t" else L.D - d


def zbox(z):
    """[x0, x1, y0, y1, ref, d0, d1] -> box in the h frame."""
    x0, x1, y0, y1, ref, d0, d1 = z
    ha, hb = sorted((h_(ref, d0), h_(ref, d1)))
    return box(x0, x1, y0, y1, ha, hb)


def zbounds(z):
    x0, x1, y0, y1, ref, d0, d1 = z
    ha, hb = sorted((h_(ref, d0), h_(ref, d1)))
    return [x0, x1, y0, y1, ha, hb]


def mirror_zone(z):
    x0, x1 = z[0], z[1]
    return [-x1, -x0] + list(z[2:])


def chamfer_box(b, axis, c):
    """Box with its edges parallel to `axis` ('x', 'y' or 'h') chamfered by c."""
    x0, x1, y0, y1, h0, h1 = b
    s = box(x0, x1, y0, y1, h0, h1)
    if c <= 0:
        return s
    sel = {"x": "|X", "y": "|Y", "h": "|Z"}[axis]
    return cq.Workplane().add(s).edges(sel).chamfer(c).val()


VEC = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0),
       "+h": (0, 0, 1), "-h": (0, 0, -1)}


def dir_h(d, ref):
    """Direction label in the layout ('+x', '-y', '+t', '-u' ...) -> h-frame vector. t grows with h; u grows against h."""
    if d[1] == "t":
        return VEC["+h"] if d[0] == "+" else VEC["-h"]
    if d[1] == "u":
        return VEC["-h"] if d[0] == "+" else VEC["+h"]
    return VEC[d]


def pt_h(at):
    x, y, ref, d = at
    return (x, y, h_(ref, d))


def lead(p0, d0, d1, R, L0, L1, od):
    """One wire: L0 straight along d0 from p0, a 90 deg bend of centre-line radius R toward d1, then L1 along d1.
    A swept circle (real B-rep)."""
    p0, d0, d1 = cq.Vector(*p0), cq.Vector(*d0), cq.Vector(*d1)
    a = p0 + d0 * L0
    c = a + d1 * R                                      # bend centre
    b = c + d0 * R
    mid = c + (d0 * R - d1 * R) * (1 / math.sqrt(2))
    end = b + d1 * L1
    path = cq.Wire.assembleEdges([cq.Edge.makeLine(p0, a), cq.Edge.makeThreePointArc(a, mid, b), cq.Edge.makeLine(b, end)])
    prof = cq.Wire.makeCircle(od / 2, p0, d0)
    return cq.Solid.sweep(prof, [], path, makeSolid=True, isFrenet=False, transitionMode="round")


def battery_parts(bt, side_ref, pack=False):
    """Battery body, its foam pads, its leads (or barrel plug + clip + cable) and the bend room, in the h frame."""
    key = F["battery"]
    spec = BAT["batteries"][key]
    out = {}
    z = bt["body"]
    bb = zbounds(z)
    ax = {"t": "h", "u": "h"}.get(bt["chamfer_axis"], bt["chamfer_axis"])
    body = chamfer_box(bb, ax, bt["chamfer"])
    out["body"] = (body, "battery", spec["mass_g"], PURPLE)
    # foam pads in the 2 mm gap (1.95 thick, inset 6 mm from the face edges)
    cl, ft, ins = F["clearance"], 1.95, 6.0
    x0, x1, y0, y1, h0, h1 = bb
    for f in bt["foam_faces"]:
        axis, sgn = f[1], f[0]
        if axis == "x":
            xa = x1 + 0.025 if sgn == "+" else x0 - 0.025 - ft
            pad = box(xa, xa + ft, y0 + ins, y1 - ins, h0 + ins, h1 - ins)
        elif axis == "y":
            ya = y1 + 0.025 if sgn == "+" else y0 - 0.025 - ft
            pad = box(x0 + ins, x1 - ins, ya, ya + ft, h0 + ins, h1 - ins)
        else:
            up = dir_h(f, side_ref)[2] > 0
            ha = h1 + 0.025 if up else h0 - 0.025 - ft
            pad = box(x0 + ins, x1 - ins, y0 + ins, y1 - ins, ha, ha + ft)
        out[f"foam {f}"] = (pad, "foam", pad.Volume() / 1000 * 0.03, DGREY)   # EVA foam about 0.03 g/cm3
    ex = bt["exit"]
    if "plug" in ex:
        out.update(barrel_plug(ex["plug"], spec["plug"]))
        return out
    od = BAT["meta"]["wire_od_mm"][ex["awg"]]
    R = 3 * od
    d0 = dir_h(ex["face"], side_ref)
    d1 = dir_h(ex["bend_to"], side_ref)
    p = cq.Vector(*pt_h(ex["at"])) + cq.Vector(*d0) * 0.05
    pitch_v = cq.Vector(*{"x": (1, 0, 0), "y": (0, 1, 0), "h": (0, 0, 1)}.get(ex.get("pitch_axis", ""), (0, 0, 0))) * ex.get("pitch", 0.0)
    # wires across the bend plane: offset along d0 x d1 so the pair bends side by side
    side = cq.Vector(*d0).cross(cq.Vector(*d1))
    names = [x["name"] for x in spec["leads"]] if ex["pairs"] > 1 else [spec["leads"][0]["name"]]
    for k in range(ex["pairs"]):
        awg = spec["leads"][k]["awg"] if ex["pairs"] > 1 else ex["awg"]
        odk = BAT["meta"]["wire_od_mm"][awg]
        for j, s in enumerate((-0.5, 0.5)):
            pk = p + pitch_v * (k - (ex["pairs"] - 1) / 2) + side * (s * (odk + 0.4))
            w = lead((pk.x, pk.y, pk.z), d0, d1, 3 * odk, 3.0, ex["run"], odk)
            out[f"lead {names[k]} {'+-'[j]}"] = (w, "lead", 0.0, (0.75, 0.15, 0.15) if j == 0 else DARK)
    return out


def barrel_plug(pl, ps):
    """5.5 x 2.1 right-angle barrel plug in the battery's port face, a printed retaining clip over it, and the cable
    leaving parallel to the face (so the cable needs no bend at the face)."""
    out = {}
    n = cq.Vector(*dir_h(pl["face"], "u"))
    c = cq.Vector(*dir_h(pl["cable_to"], "u"))
    p = cq.Vector(*pt_h(pl["at"])) + n * 0.05
    w, o = ps["body_w_mm"], ps["body_out_mm"]
    cw = ps["clip_wall_mm"]
    third = n.cross(c)

    def oriented_box(origin, a_len, b_half, c_half, a=n, b=c, cc=third):
        # box from origin along a (0..a_len), +-b_half along b, +-c_half along cc
        pts = []
        for da in (0, a_len):
            for db in (-b_half, b_half):
                for dc in (-c_half, c_half):
                    pts.append(origin + a * da + b * db + cc * dc)
        xs, ys, zs = [q.x for q in pts], [q.y for q in pts], [q.z for q in pts]
        return box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    body = oriented_box(p, o, w / 2, w / 2)
    relief = cq.Solid.makeCylinder(ps["relief_r_mm"], ps["relief_len_mm"], p + n * (o / 2) + c * (w / 2), c)
    out["barrel plug 5.5x2.1 (right-angle)"] = (body.fuse(relief), "link", 8.0, DARK)
    # printed clip: a saddle round the plug body, its flange bonded (VHB) to the battery's face; open toward the cable
    sad = oriented_box(p, o + cw, w / 2 + cw, w / 2 + cw).cut(oriented_box(p - n * 0.1, o + 0.2, w / 2 + 0.2, w / 2 + 0.2))
    sad = sad.cut(oriented_box(p + n * (o / 2 - ps["relief_r_mm"] - 0.2), 2 * ps["relief_r_mm"] + 0.4, w, ps["relief_r_mm"] + 0.2,
                               b=c, cc=third).translate(c * (w / 2 + 0.01)))
    fl = oriented_box(p, 1.5, w / 2 + cw + 6.0, w / 2 + cw).cut(oriented_box(p - n * 0.1, 1.7, w / 2 + 0.2, w / 2 + 0.2))
    clip = A.largest(sad.fuse(fl).clean(), "barrel clip")
    out["barrel clip (printed)"] = (clip, "printed", None, LPURPLE)
    cab_start = p + n * (o / 2) + c * (w / 2 + ps["relief_len_mm"])
    out["DC cable 2 x 18 AWG"] = (cq.Solid.makeCylinder(BAT["meta"]["wire_od_mm"]["dc_cable_2x18AWG"] / 2, 20.0, cab_start, c), "lead", 0.0, DARK)
    # button access (UNKNOWN whether one is needed): a 14 mm push-through zone on the port face beside the plug
    bz = oriented_box(p - c * (w / 2 + cw + 14.0), 6.0, 7.0, 7.0)
    out["button access (reserved, UNKNOWN)"] = (bz, "zone", 0.0, ORANGE)
    return out


def mirror(s):
    return s.mirror("YZ")


def relay(z):
    x0, x1, y0, y1, ref, u0, u1 = z
    h = lambda u: L.D - u  # noqa: E731
    rb = box(x0, x1, y0, y1, h(u0 + 1.6), h(u0))
    for rx in (x0 + 6.0, x0 + 30.0):
        rb = rb.fuse(box(rx, rx + 19.0, y0 + 2.0, y0 + 17.5, h(u0 + 1.6 + 15.3), h(u0 + 1.6)))
    rb = rb.fuse(box(x0 + 2.0, x1 - 2.0, y1 - 7.5, y1 - 0.5, h(u0 + 1.6 + 10.0), h(u0 + 1.6)))
    return rb


def port_bodies():
    out = {}
    yin = L.Y_TAIL + L.WALL
    for pt in L.PORTS:
        hh = L.D - pt["u"]
        nut = cq.Solid.makeCylinder(pt["nut_r"], 3.0, cq.Vector(pt["x"], yin, hh), cq.Vector(0, 1, 0))
        body = cq.Solid.makeCylinder(pt["hole_r"] + J["ports"]["body_r_extra"], pt["body_len"], cq.Vector(pt["x"], yin, hh), cq.Vector(0, 1, 0))
        out[f"port: {pt['name']}"] = (nut.fuse(body), "port", 12.0, DARK)
    for pt in F.get("side_ports") or []:
        ax_ = cq.Vector(*pt["axis"])                   # outward wall normal
        c = cq.Vector(pt["x"], pt["y"], L.D - pt["u"]) - ax_ * (L.WALL + 0.5)   # 0.5 inside the wall's inner face
        nut = cq.Solid.makeCylinder(pt["nut_r"], 3.0, c - ax_ * 3.0, ax_)
        body = cq.Solid.makeCylinder(pt["hole_r"] + J["ports"]["body_r_extra"], pt["body_len"], c - ax_ * pt["body_len"], ax_)
        out[f"port: {pt['name']}"] = (nut.fuse(body), "port", 12.0, DARK)
    v = R.SENSOR_VENT
    vent = cq.Solid.makeCylinder(v["nut_r"], v["nut_t"], cq.Vector(v["x"], v["y"], L.D - 3.0 - v["nut_t"]))
    vent = vent.fuse(cq.Solid.makeCylinder(v["hole_r"] - 0.1, 3.0, cq.Vector(v["x"], v["y"], L.D - 3.0 - v["nut_t"] - 3.0)))
    out["port: sensor vent M12 (cover)"] = (vent, "port", 8.0, DARK)
    return out


def pack_charge_port():
    """v2 only: sealed M12 charge connector in the pack's rear face, centred on the pack, body into the rear room."""
    cp = F["charge_ports"]
    x = (L.A_X + L.GAP + L.X_OUT) / 2
    hh = L.D - cp["pack_u"]
    y = L.Y_TAIL + L.PACK_WALL
    nut = cq.Solid.makeCylinder(8.5, 3.0, cq.Vector(x, y, hh), cq.Vector(0, 1, 0))
    body = cq.Solid.makeCylinder(8.0, 16.0, cq.Vector(x, y, hh), cq.Vector(0, 1, 0))
    hole = cq.Solid.makeCylinder(6.0, 6.0, cq.Vector(x, L.Y_TAIL - 2.0, hh), cq.Vector(0, 1, 0))
    return nut.fuse(body), hole


def bought():
    """Every bought part, connector body and battery item: name -> (solid h frame, group, mass_g, colour)."""
    out = {}
    for p in F["parts"]:
        z = p["zone"]
        if p["shape"] == "plate":
            continue                                   # the heat plate is built by the rev10 builder
        if p["shape"] == "cyl":
            b_ = zbounds(z)
            s = cq.Solid.makeCylinder((b_[1] - b_[0]) / 2, b_[5] - b_[4], cq.Vector((b_[0] + b_[1]) / 2, (b_[2] + b_[3]) / 2, b_[4]))
        else:
            s = relay(z) if p["shape"] == "relay" else zbox(z)
        grp = "zone" if p["kind"] in ("connector", "reserved") else "electronics"
        out[p["name"]] = (s, grp, p["mass_g"], GREEN if grp == "electronics" else ORANGE)
    out.update(port_bodies())
    for k, v in battery_parts(F["batt_A"], "t").items():
        out[f"A battery: {k}" if k != "body" else "A battery"] = v
    for k, v in battery_parts(F["batt_R"], "u", pack=True).items():
        nm = f"R pack battery: {k}" if k != "body" else "R pack battery"
        out[nm] = v
        out[nm.replace("R pack", "L pack")] = (mirror(v[0]), v[1], v[2], v[3])
    fz = F["pack_fuse"]
    out["R pack fuse holder"] = (zbox(fz), "electronics", 10.0, GREEN)
    out["L pack fuse holder"] = (mirror(zbox(fz)), "electronics", 10.0, GREEN)
    for side in ("a", "b"):
        hsg = M.pp_housing(side)
        out[f"Powerpole {side.upper()} R"] = (hsg, "link", 6.0, (0.85, 0.2, 0.2))
        out[f"Powerpole {side.upper()} L"] = (mirror(hsg), "link", 6.0, (0.85, 0.2, 0.2))
    for i, hg in enumerate(M.stand_hinges(L.STAND["phi_folded"])):
        out[f"Southco E6-10-220-50 hinge {'RL'[i]}"] = (hg, "stand", 30.0, DARK)
    if F.get("charge_ports"):
        cpb, _ = pack_charge_port()
        out["R pack charge port M12"] = (cpb, "port", 12.0, DARK)
        out["L pack charge port M12"] = (mirror(cpb), "port", 12.0, DARK)
    return out


def side_port_holes():
    """Holes through A's side walls for the side ports (v5)."""
    out = []
    for pt in F.get("side_ports") or []:
        ax_ = cq.Vector(*pt["axis"])
        c = cq.Vector(pt["x"], pt["y"], L.D - pt["u"])
        out.append(cq.Solid.makeCylinder(pt["hole_r"] + 0.1, 12.0, c - ax_ * 8.0, ax_))
    return out


def pack_extra_cuts():
    """Holes the rev10 pack builder does not know about (v2's charge port)."""
    if F.get("charge_ports"):
        return [pack_charge_port()[1]]
    return []


def to_d(s):
    return A.oriented(A.to_dish(s))
