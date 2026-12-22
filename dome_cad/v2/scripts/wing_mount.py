"""Slide-and-click wing mount (Adi, 6 Dec 2026: on the TEDx kit only the Powerpole and one screw held a pack; the v2 wing hung on two
14 x 2 mm printed tongues, the dock magnets and one M3 screw. "make sure the magnetic connector packs are better engineered to be stable
but also easy to put on/off"; he chose slide and click).

How it works (left wing, x > 0; the right one is the mirror):
- Two stainless shoulder screws stand out of each of A's side walls, in printed pads on the outside of the wall (heat-set inserts; nothing
  inside A). The wing has a keyhole for each: set the wing against A 12 mm low, the heads go through the big holes, slide the wing up 12 mm.
  The shanks run down the slots (in the wing's frame) and stop at the slot ends. The heads behind the 5.5 mm keyhole walls hold the wing
  against A; the shanks in the slots hold it in height and depth. Steel and printed walls in bearing carry every load: hanging, the strap,
  a knock, a lift.
- On a tree the strap holds the wings and A hangs from them: A's weight pushes the shanks into the slot ends, the same way the wing went on.
- The dock connector now meets face-on along the slide: Mill-Max's spring half faces down out of a lug on A's wall, the target faces up in
  the wing. It carries none of the loads; the slot ends set home.
- Lock (13 Dec 2026, refine round 1; replaces the 6 Dec spring catch): one captive M3 x 10 button-head screw up through the wing's bottom end
  into an M3 brass insert in the lower pad's lug. The slot ends locate the wing; the screw only clamps it there. To take the wing off: back the
  screw out until it turns free of the insert (it stays in the wing), slide the wing down 12 mm, lift it away.

Frame: kit.py's d space (x across, y along the dish, d behind the recess floor). Every number here is MY design figure; part sizes of the
bought screws, spring and connector are ASSUMED where marked, to confirm when ordering."""
from __future__ import annotations

import json
from pathlib import Path

import cadquery as cq

RF = json.loads((Path(__file__).resolve().parents[1] / "layout" / "kit_refine.json").read_text())   # refinement parameters (13 Dec 2026): lock screw, dock float
LK, DKF = RF["wing_lock"], RF["dock"]

V = cq.Vector


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(at, d, r, l):
    return cq.Solid.makeCylinder(r, l, V(*at), V(*d))


def tri(p0, p1, p2, along):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(*p0), V(*p1), V(*p2)], close=True), [], V(*along))


def prism_yd(pts, x0, length):
    """A prism along +x from x0, its section given as (y, d) points."""
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(x0, y, d) for y, d in pts], close=True), [], V(length, 0, 0))


def fuse(items):
    items = [i for i in items if i is not None]
    s = items[0]
    for i in items[1:]:
        s = s.fuse(i)
    return s.clean()


WM = RF["wing_mount"]           # every mount number lives in kit_refine.json (review 2: single source of truth)
T = WM["T"]                    # slide travel; under 12 so the keyhole slot's roof is a bridge under 12 mm when the wing prints dish side down
DS = WM["DS"]                  # depth (d) of the screw axes: the middle of A's side wall beside the wing
YS = (LK["ys_lower"], LK["ys_upper"])   # lower and upper screw (A frame, home), 118 apart; the lower pad carries the lock lug
YF = WM["YF"]                  # the dock's mating plane: above A's packs inside, under the side lid boss
SH = {k: v for k, v in WM["SH"].items() if k != "status"}   # shoulder screw (ASSUMED until ordered)
PAD_T, PAD_H = WM["PAD_T"], WM["PAD_H"]   # pad out from the wall, 12 x 12, 45 degree gusset under it
INS = WM["INS"]                # M4 x 8.1 heat-set insert in a 5.6 x 8.5 hole: 1.1 mm of wall left inside A (round 5)
KW = WM["KW"]                  # keyhole wall: 5.7 in the 6.0 between pad and head (round 7: the head sits on it at home; 0.3 of float on the pad side for the slide)
SEAT = WM["SEAT"]              # round 7: zero-play seat at home (V end on the upper slot, depth neck on the lower, lands under the pads)
DOCK_X = WM["DOCK_X"]          # spring half / target centre line
LUG = LK["lug"]                 # lock lug on the lower pad (kit_refine.json)
GAP = WM["GAP"]                # target rim short of the spring half at home: the slot ends are the stop, the connector never carries the hang

MG = RF["magnets"]             # round 5: magnet pairs that hold the wing up on their own (kit_refine.json)


def pair_pull(br, dims, gap):
    """Pull in N between two equal block magnets magnetised along their thickness, coaxial, faces gap mm apart: the closed-form charge-model
    result for two cuboids (Akoun and Yonnet 1984), with Br in tesla and sizes in mm. A hand calculation, not a simulation; it matches the
    point-dipole value at long range."""
    import itertools
    import math
    mu0 = 4e-7 * math.pi
    a, b, c = (x / 2 for x in dims)
    g = 2 * c + gap
    tot = 0.0
    for i, j, k, l, p, q in itertools.product((0, 1), repeat=6):
        u = (-1) ** j * a - (-1) ** i * a
        v = (-1) ** l * b - (-1) ** k * b
        w = g + (-1) ** q * c - (-1) ** p * c
        r = math.sqrt(u * u + v * v + w * w)
        t = -r * w
        if u:
            t -= u * w * math.log(r - u)
        if v:
            t -= v * w * math.log(r - v)
        if u and v:
            t += u * v * math.atan(u * v / (r * w))
        tot += (-1) ** (i + j + k + l + p + q) * t
    return -br * br / (4 * math.pi * mu0) * tot * 1e-6


def geometry(a_half, wall, y_bot, wing_ytop, dt, a_in):
    """Every solid of the mount for the left side (x > 0), as dicts: A's additions, A's cuts, the wing's solids and cuts, the bought parts."""
    AW, WI, XWI = a_half, a_half - wall, a_half + 0.6
    pf = AW + PAD_T                                          # pad face 121.3
    kw0, kw1 = pf + 0.3, pf + 0.3 + KW                       # keyhole wall 121.6 .. 127.1
    hx0, hx1 = pf + SH["l"], pf + SH["l"] + SH["head_h"]     # head 127.3 .. 130.8
    hp1 = hx1 + 0.3                                          # head pocket outer face 131.1 (1.5 mm wall to the pack cavity)
    out = dict(a_fuse=[], a_cut=[], refs={}, w_solid=[], w_cut=[], k_cut=[], c_cut=[], zones={}, info={})
    for i, ys in enumerate(YS):
        lg = 0.0
        out["a_fuse"].append(box(AW - 0.5, pf, ys - PAD_H - lg, ys + PAD_H, DS - PAD_H, DS + PAD_H))
        out["a_fuse"].append(tri((AW - 0.5, ys - PAD_H - lg, DS - PAD_H), (pf, ys - PAD_H - lg, DS - PAD_H), (AW - 0.5, ys - PAD_H - lg, DS - PAD_H - (pf - AW + 0.5)), (0, 2 * PAD_H + lg, 0)))
        if INS.get("boss_t"):                                   # 17 Dec: blind boss inside A behind the insert hole, so a 9 to 9.5 mm thread does not bottom
            out["a_fuse"].append(cyl((WI + 0.05, ys, DS), (-1, 0, 0), INS["boss_r"], INS["boss_t"] + 0.05))
        out["a_cut"].append(cyl((pf + 0.01, ys, DS), (-1, 0, 0), INS["r"], INS["depth"]))
        out["refs"][f"metal__shoulder_{i}"] = fuse([cyl((pf, ys, DS), (-1, 0, 0), SH["thr_r"], SH["thr_l"]), cyl((pf, ys, DS), (1, 0, 0), SH["r"], SH["l"]),
                                                    cyl((hx0, ys, DS), (1, 0, 0), SH["head_r"], SH["head_h"])])
        out["refs"][f"gold__insert_{i}"] = cyl((pf, ys, DS), (-1, 0, 0), INS["r"] - 0.3, INS["len"]).cut(cyl((pf + 0.1, ys, DS), (-1, 0, 0), SH["thr_r"], INS["len"] + 0.6))
        # wing: solid block, then the pad's recess (45 degree roof), the keyhole, the head pocket
        top = dt if i == 0 else DS + 10.0
        out["w_solid"].append(box(XWI, hp1 + 1.5, y_bot if i == 0 else ys - 10.0, min(ys + T + 10.0, wing_ytop), DS - 14.0, top))
        r0 = ys - PAD_H - lg - 0.3                               # recess floor at home: 0.3 under the pad (or the lug)
        rec = box(XWI - 0.1, kw0, r0, ys + T + PAD_H + 0.3, DS - PAD_H - (pf - AW + 0.5) - 0.6, DS + PAD_H + 0.3)
        rec = rec.fuse(tri((kw0, r0, DS + PAD_H + 0.3), (XWI - 0.1, r0, DS + PAD_H + 0.3), (XWI - 0.1, r0, DS + PAD_H + 0.3 + kw0 - XWI + 0.1), (0, ys + T + PAD_H + 0.3 - r0, 0)))
        # round 7: a land on the recess face under the pad's lower edge closes the pad-side float in the last land_flat mm (ramp before it)
        yb, lh, lf, lr, ldh = ys - PAD_H, SEAT["land_h"], SEAT["land_flat"], SEAT["land_ramp"], SEAT["land_d_half"]
        land = cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(kw0 + 0.05, r0 - 0.05, DS - ldh), V(kw0 - lh, r0 - 0.05, DS - ldh), V(kw0 - lh, yb + lf, DS - ldh),
                                                           V(kw0, yb + lf + lr, DS - ldh), V(kw0 + 0.05, yb + lf + lr, DS - ldh)], close=True), [], V(0, 0, 2 * ldh))
        rec = rec.cut(land)
        out.setdefault("lands", []).append(land)
        hole = cyl((kw0 - 0.1, ys + T, DS), (1, 0, 0), SH["head_r"] + 0.3, KW + 0.2)
        if WM.get("lead_in"):                                   # 17 Dec: a cone round the big hole's mouth steers the screw head in when the wing is offered up by feel
            li = WM["lead_in"]
            hole = hole.fuse(cq.Solid.makeCone(SH["head_r"] + 0.3 + li, SH["head_r"] + 0.3, li, V(kw0 - 0.01, ys + T, DS), V(1, 0, 0)))
        r_s = SH["r"]
        if i == 1:                                              # upper slot: its end touches the shank at home 45 degrees either side of the slide (the stop, and depth)
            rf = SEAT.get("v_flank_r")
            if rf:                                              # round 8: gothic arch, each flank an arc of radius rf internally tangent to the shank
                g = (rf - r_s) * 0.5 ** 0.5                     # arc centres sit back from the shank's centre along each contact direction
                arcs = [cq.Solid.makeCylinder(rf, KW + 0.2, V(kw0 - 0.1, ys + g, DS - s * g), V(1, 0, 0)) for s in (1, -1)]
                vend = arcs[0].intersect(arcs[1])
            else:                                               # round 7: 90 degree V with flat flanks
                ap = r_s * 2 ** 0.5
                vend = prism_yd([(ys + 0.01, DS - 2.7), (ys - ap + 2.7, DS - 2.7), (ys - ap, DS), (ys - ap + 2.7, DS + 2.7), (ys + 0.01, DS + 2.7)], kw0 - 0.1, KW + 0.2)
            slot = fuse([box(kw0 - 0.1, kw1 + 0.1, ys, ys + T, DS - 2.7, DS + 2.7), vend, hole])
        else:                                                   # lower slot: the last neck_len mm is the shank's own width (depth only); its end clears the shank
            n, ec = SEAT["neck_len"], SEAT["neck_end_clear"]
            prof = prism_yd([(ys - ec, DS - r_s), (ys + n, DS - r_s), (ys + n + 0.2, DS - 2.7), (ys + T, DS - 2.7), (ys + T, DS + 2.7), (ys + n + 0.2, DS + 2.7), (ys + n, DS + r_s), (ys - ec, DS + r_s)], kw0 - 0.1, KW + 0.2)
            slot = fuse([prof, cyl((kw0 - 0.1, ys - ec, DS), (1, 0, 0), r_s, KW + 0.2), hole])
        pocket = box(kw1, hp1, ys - SH["head_r"] - 0.3, ys + T + SH["head_r"] + 0.3, DS - SH["head_r"] - 0.3, DS + SH["head_r"] + 0.3)
        out["w_cut"] += [rec, slot, pocket]
        out["k_cut"] += [rec, slot, pocket]
        out["zones"][f"slot_{i}"] = slot
    # ---- lock (13 Dec 2026; replaces the printed spring catch): one captive M3 screw per wing, up through the wing's bottom end into an M3 x 5.7
    # insert in a lock lug that stands on the lower pad. Tightening pulls the wing onto the slot ends, so the slots locate and the screw only clamps.
    # Captive: a 1.5 mm collar of 2.5 mm hole above the head bore is threaded by the screw once at assembly; backed out, the screw stays in the wing.
    ys = YS[0]
    lug_bot, lug_top = ys - PAD_H, ys - PAD_H + LUG["y_len"]
    ld0, ld1 = LUG["d"]
    lx1 = AW + LUG["x_out"]
    lug = box(AW - 0.5, lx1, lug_bot, lug_top, ld0, ld1).cut(tri((pf, lug_bot - 1, ld0 - 0.01), (lx1 + 0.01, lug_bot - 1, ld0 - 0.01), (lx1 + 0.01, lug_bot - 1, ld0 + (lx1 - pf)), (0, LUG["y_len"] + 2, 0)))   # outer underside at 45 degrees: no support
    out["a_fuse"].append(lug)
    lx, ldc = AW + LUG["axis_dx"], LUG["axis_d"]
    ih, idp = LK["insert_hole"]
    out["a_cut"].append(cyl((lx, lug_bot - 0.01, ldc), (0, 1, 0), ih / 2, idp + 0.01))
    out["refs"]["gold__lock_insert"] = cyl((lx, lug_bot, ldc), (0, 1, 0), ih / 2 - 0.3, 5.7).cut(cyl((lx, lug_bot - 0.1, ldc), (0, 1, 0), 1.25, 6.0))
    # the wing's channel for the lug: 0.3 round it, as long as the slide; its outer floor follows the lug's 45 degree underside so the keyhole wall stays whole
    c0 = lug_bot - 0.3
    chan = box(XWI - 0.1, lx1 + 0.3, c0, lug_top + T + 0.3, ld0 - 0.3, ld1 + 0.3).cut(tri((kw0, c0 - 1, ld0 - 0.31), (lx1 + 0.31, c0 - 1, ld0 - 0.31), (lx1 + 0.31, c0 - 1, ld0 - 0.3 + (lx1 + 0.3 - kw0)), (0, lug_top + T - c0 + 3, 0)))
    out["w_cut"].append(chan)
    out["k_cut"].append(chan)
    out["zones"]["lock_channel"] = chan
    hb_d, hb_h = LK["head_bore"]
    co_d, co_h = LK["collar"]
    r0 = c0                                                     # the channel floor under the lug (wing frame, home)
    bore = fuse([cyl((lx, y_bot - 0.1, ldc), (0, 1, 0), hb_d / 2, hb_h + 0.1),
                 cyl((lx, y_bot + hb_h - 0.01, ldc), (0, 1, 0), co_d / 2, co_h + 0.02),
                 cyl((lx, y_bot + hb_h + co_h, ldc), (0, 1, 0), LK["clear_bore"] / 2, r0 - (y_bot + hb_h + co_h) + 0.1)])
    out["w_cut"].append(bore)
    out["c_cut"].append(bore)
    L = LK["screw_len"]
    seat = y_bot + hb_h                                         # head's underside when tight
    screw = cyl((lx, seat, ldc), (0, 1, 0), 1.5, L).fuse(cyl((lx, seat, ldc), (0, -1, 0), 2.85, 1.65))   # ISO 7380 M3: head 5.7 x 1.65, recessed 0.35
    out["refs"]["metal__lock_screw"] = screw
    retract = (seat + L) - (r0 - 0.3)                           # backed out until its tip is 0.3 under the channel floor: free to slide
    out["lock"] = dict(x=lx, d=ldc, seat=seat, tip=seat + L, lug_bot=lug_bot, hole_top=lug_bot + idp, retract=retract, engage=seat + L - lug_bot,
                       screw=screw, screw_out=screw.translate(V(0, -retract, 0)), collar=(y_bot + hb_h, y_bot + hb_h + co_h), recess_floor=r0, lug=lug)
    out["info"].update(T=T, DS=DS, YS=YS, YF=YF, keyhole_wall=KW, lock_retract=round(retract, 2), lock_engage=round(seat + L - lug_bot, 2), dock_gap_at_home=GAP)
    # ---- magnets (round 5, Adi 13 Dec: "the magnets should hold a pack up by itself, and the screws just reinforce it"). Block magnets
    # 10 x 4 x 2 N52 in pairs that meet face-on ALONG the slide: A's half in the underside of a pad (facing -y), the wing's half in the floor
    # of that pad's recess (facing +y), 0.3 mm apart at home, so they pull the wing home and hold it there against its own weight. One pair
    # under each screw pad, two under a new magnet pad between the lower pad and the dock. Glued (epoxy) in pockets 0.1 mm larger, faces flush.
    mw, ml, mt = MG["size"]
    mc = MG["clear"]
    mx = AW + MG["x_from_wall"]
    M = MG["mid"]
    m_y0, m_y1 = M["y0"], M["y0"] + M["h"]
    md0, md1 = DS - M["d_half"], DS + M["d_half"]
    out["a_fuse"].append(box(AW - 0.5, pf, m_y0, m_y1, md0, md1))
    out["a_fuse"].append(tri((AW - 0.5, m_y0, md0), (pf, m_y0, md0), (AW - 0.5, m_y0, md0 - (pf - AW + 0.5)), (0, M["h"], 0)))
    mr0 = m_y0 - 0.3
    mrec = box(XWI - 0.1, pf + 0.3, mr0, m_y1 + T + 0.3, md0 - (pf - AW + 0.5) - 0.6, md1 + 0.3)
    mrec = mrec.fuse(tri((pf + 0.3, mr0, md1 + 0.3), (XWI - 0.1, mr0, md1 + 0.3), (XWI - 0.1, mr0, md1 + 0.3 + pf + 0.3 - XWI + 0.1), (0, m_y1 + T + 0.3 - mr0, 0)))
    out["w_cut"].append(mrec)
    out["k_cut"].append(mrec)
    out["zones"]["mag_pad_recess"] = mrec
    stations = [(YS[1] - PAD_H, (DS,)), (YS[0] - PAD_H, (DS,)), (m_y0, (DS - M["d_off"], DS + M["d_off"]))]
    out["mags"] = []
    for j, (y0, dcs) in enumerate(stations):
        for k, dcen in enumerate(dcs):
            fa = y0                                                   # A's pad underside (faces -y)
            fw = y0 - 0.3                                             # the wing's recess floor at home (faces +y)
            pa = box(mx - mw / 2 - mc, mx + mw / 2 + mc, fa - 0.01, fa + mt + mc, dcen - ml / 2 - mc, dcen + ml / 2 + mc)
            pw = box(mx - mw / 2 - mc, mx + mw / 2 + mc, fw - mt - mc, fw + 0.01, dcen - ml / 2 - mc, dcen + ml / 2 + mc)
            ma = box(mx - mw / 2, mx + mw / 2, fa, fa + mt, dcen - ml / 2, dcen + ml / 2)
            mwg = box(mx - mw / 2, mx + mw / 2, fw - mt, fw, dcen - ml / 2, dcen + ml / 2)
            out["a_cut"].append(pa)
            out["w_cut"].append(pw)
            out["refs"][f"metal__amag_{j}{k}"] = ma
            out["refs"][f"metal__wmag_{j}{k}"] = mwg
            out["mags"].append(dict(a=ma, w=mwg, pa=pa, pw=pw, face_a=fa, face_w=fw, d=dcen))
    out["mag_pull"] = pair_pull(MG["Br_T"], (mw, ml, mt), 0.3)
    out["info"].update(magnets=len(out["mags"]), mag_pair_N_at_0_3=round(out["mag_pull"], 2), hp1=hp1)
    # ---- dock: a printed pod screwed onto A's wall from inside (A's base would no longer fit a 256 mm bed with the pod printed on it). The
    # spring half is potted into the pod facing -y; its leads go through a small window in A's wall. The pod is a spare part: a damaged
    # connector is a pod swap, not a new A.
    bx0, bx1 = DOCK_X - 4.0, DOCK_X + 4.0
    lug_x1, lug_in = DOCK_X + 6.0, DOCK_X + 4.4               # outer face 128.4, inside 126.8 (1.6 wall)
    D0, D1 = 7.5, 45.5                                        # 38 mm body along d, centre 26.5
    dc = (D0 + D1) / 2
    LR = DKF.get("lead_room_extra", 0.0)                   # 16 Dec (Adi: the connector as easy as possible): more room behind the solder cups for the leads to turn
    lug_y1 = YF + 16.0 + LR
    FLH = 7.6 if LR else 9.0                                  # with the longer chamber the flange is 7.6 tall (0.7 rim round each sunk head), so the wing's pocket still ends 1.1 mm short of the upper magnet's wall
    FL = dict(y1=lug_y1 + FLH, t=DKF["pod_flange_t"], screws=((lug_y1 + FLH / 2, 12.0), (lug_y1 + FLH / 2, 24.0)))   # flange above the pod, against the wall: two M3 x 8 button heads from inside A into M3 x 5.7 inserts
    F = DKF["float"]                                         # the spring half floats this much in x and d in soft silicone
    pod = box(AW, lug_x1, YF, lug_y1, D0 - 2.8, D1 + 2.8).fuse(box(AW, AW + FL["t"], lug_y1 - 0.01, FL["y1"], D0 - 2.8, D1 + 2.8))
    # round 2 (review 1, MUST FIX 1): a closed cup that is potted on the bench. Mouth = body + float; behind it a chamber 1.0 mm larger (0.5 toward
    # the pod's thin outer wall) so the cured silicone is a plug locked behind the mouth's shoulder and in front of the fill hole's shoulder; the
    # A side is a 1.2 mm wall with a lead hole matching A's window; the back is a fill hole the size of the mouth (pour face down).
    SH_Y = YF + DKF["mouth_len"]
    cw = AW + DKF["pod_side_wall"]
    mouth = box(bx0 - F, bx1 + F, YF - 0.1, SH_Y, D0 - F, D1 + F)
    # round 6 (Adi: "manufacturable at home ... not unnecessarily complex"): the chamber is open on the A side, so the spring half goes in from
    # there and the chamber is filled with ordinary RTV silicone sealant straight from the tube, smoothed flush; no pour, no fill hole, no vents,
    # no shims. A's wall closes it when the pod is screwed on. The cured RTV is still a plug behind the mouth's shoulder.
    chamber = box(AW - 0.1, bx1 + F + 0.5, SH_Y, lug_y1 - 1.6, D0 - F - 1.0, D1 + F + 1.0)
    cavity = fuse([mouth, chamber])
    pod = pod.cut(cavity)
    if LR:                                                   # the longer chamber's roof (print: A face down) would be a 12.9 mm bridge: a 45 degree corner at its far end keeps the flat under 10
        xr, ye = bx1 + F + 0.5, lug_y1 - 1.6
        fil = tri((xr + 0.01, ye + 0.01, D0 - F - 1.0), (xr - 3.2, ye + 0.01, D0 - F - 1.0), (xr + 0.01, ye - 3.2, D0 - F - 1.0), (0, 0, D1 - D0 + 2 * F + 2.0))
        pod = pod.fuse(fil).clean()
        chamber = chamber.cut(fil)
        cavity = cavity.cut(fil)
    # 15 Dec 2026 (assembly audit I5; Adi: nothing out of reach): the pod is screwed on from OUTSIDE. M3 x 10 button heads go through its
    # flange (heads sunk flush) into M3 x 5.7 inserts pressed into A's wall from outside, in blind bosses inside A: no key inside A, no hole
    # into A, and a pod can be changed without opening A. (Was: screws from inside A, the lower one unreachable once the Pi and board were in.)
    for yy, dd in FL["screws"]:
        pod = pod.cut(cyl((AW - 0.1, yy, dd), (1, 0, 0), 1.7, FL["t"] + 0.2)).cut(cyl((AW + FL["t"] + 0.01, yy, dd), (-1, 0, 0), 3.1, 1.9))
    out["pod_cavity"] = cavity
    out["pod"] = pod
    out["a_cut"].append(box(WI - 0.2, AW + 0.1, YF + 4.0 + LR, YF + 12.0 + LR, 12.0, 24.0))                  # lead window through A's wall
    for yy, dd in FL["screws"]:
        out["a_fuse"].append(cyl((WI + 0.05, yy, dd), (-1, 0, 0), 3.7, 5.3))                         # blind boss inside A: 1.4 mm closed behind the insert hole
        out["a_cut"].append(cyl((AW + 0.01, yy, dd), (-1, 0, 0), 2.0, 6.5))                          # M3 x 5.7 insert, 4.0 x 6.5 hole from outside
    out["lug"] = dict(x=(AW, lug_x1), y=(YF, FL["y1"]), d=(D0 - 2.8, D1 + 2.8))
    R = out["refs"]
    xh = AW + FL["t"] - 1.9                                                                          # under the sunk head
    R["metal__dock_pod_screws"] = fuse([cyl((xh, yy, dd), (-1, 0, 0), 1.5, 10.0).fuse(cyl((xh, yy, dd), (1, 0, 0), 2.85, 1.65)) for yy, dd in FL["screws"]])   # ISO 7380 M3 x 10, from outside
    R["gold__dock_pod_inserts"] = fuse([cyl((AW, yy, dd), (-1, 0, 0), 2.0, 5.7).cut(cyl((AW + 0.1, yy, dd), (-1, 0, 0), 1.5, 6.0)) for yy, dd in FL["screws"]])
    R["black__mx_spring"] = box(bx0, bx1, YF, YF + 3.75, D0, D1).fuse(box(bx0 + 1.0, bx1 - 1.0, YF - 3.16, YF, dc - 12.0, dc + 12.0))
    R["gold__mx_pins"] = fuse([cyl((DOCK_X, YF - 3.16, dc - 10 + 4 * i), (0, -1, 0), 0.75, 2.29) for i in range(6)] + [cyl((DOCK_X, YF + 3.75, dc - 10 + 4 * i), (0, 1, 0), 1.105, 6.05) for i in range(6)])   # 878-22-006-00: solder cups 2.21 x 6.05 behind the body (no board)
    R["metal__mx_magnets"] = fuse([cyl((DOCK_X, YF - 0.01, d), (0, -1, 0), 2.0, 0.2) for d in (D0 + 4.0, D1 - 4.0)])
    R["black__mx_potting"] = chamber.intersect(box(AW, 400, YF, lug_y1, -100, 100)).cut(R["black__mx_spring"]).cut(R["gold__mx_pins"])   # soft silicone (Shore A 25-35), chamber and fill hole only (review 2): the mouth's 0.3 gap stays open so the body can rock on the silicone behind it; the plug locks behind the shoulders
    out["pod_shoulder_y"] = SH_Y
    # target in the wing: rim at YF, boss recess, pads, solder cups below
    tgt = box(bx0, bx1, YF - 7.62, YF, D0, D1).cut(box(DOCK_X - 3.15, DOCK_X + 3.15, YF - 4.32, YF + 0.1, dc - 12.3, dc + 12.3))
    R["black__mx_target"] = tgt.translate(V(0, -GAP, 0))
    R["gold__mx_pads"] = fuse([cyl((DOCK_X, YF - 3.53, dc - 10 + 4 * i), (0, -1, 0), 1.59, 0.6) for i in range(6)] + [cyl((DOCK_X, YF - 7.62, dc - 10 + 4 * i), (0, -1, 0), 1.1, 8.0) for i in range(6)]).translate(V(0, -GAP, 0))
    R["gasket__mx_dock_gasket"] = box(XWI + 0.2, lug_x1 - 0.2, YF - 1.2, YF, D0 - 2.6, D1 + 2.6).cut(box(bx0 - 0.4, bx1 + 0.4, YF - 2, YF + 1, D0 - 0.4, D1 + 0.4))   # EPDM foam ring 1.6, squeezed to 1.2
    out["zones"]["dock_inside"] = box(WI - 9.0, WI, YF + 4.0 + LR, YF + 12.0 + LR, 12.0, 24.0)                 # the leads' room inside A (the bosses are part of A now)
    out["info"].update(dock_cup_end_to_chamber_end=round((lug_y1 - 1.6) - (YF + 3.75 + 6.05), 2))   # room for the soldered leads to turn toward A's window
    out["zones"]["dock_target"] = box(bx0 - 0.2, bx1 + 0.2, YF - 15.8, YF, D0 - 0.2, D1 + 0.2)
    out["dock_lead"] = (YF + 4.0 + LR, YF + 12.0 + LR, 18.0)              # for kit_refs.cables_u4: the leads leave the pod's window into A here
    out["dock_y"] = (YF, FL["y1"])
    # wing side of the dock
    out["w_solid"].append(box(XWI, hp1 + 1.5, YF - 20.0, min(FL["y1"] + T + 2.0, wing_ytop), 3.0, dt))
    out["w_solid"].append(box(XWI, hp1 + 1.5, YF - 20.0, wing_ytop, D1 + 3.1, dt))                      # back skin over the lead channel
    pocket = box(XWI - 0.1, lug_x1 + 0.3, YF - 0.3, FL["y1"] + T + 0.3, -20.0, D1 + 3.1)     # open on the dish side: the lug stands 1 mm off the dish rim
    out["w_cut"] += [pocket, box(XWI - 0.1, lug_x1 - 0.2, YF - 1.2, YF - 0.2, -20.0, D1 + 2.6), box(bx0 - 0.2, bx1 + 0.2, YF - 7.82 - GAP, YF + 0.1, D0 - 0.2, D1 + 0.2)]
    leads = fuse([box(DOCK_X - 3.0, DOCK_X + 3.0, YF - 16.0, YF - 7.6, dc - 11.0, dc + 11.0),                # solder cups
                  box(DOCK_X - 4.0, DOCK_X + 3.6, YF - 18.4, YF - 15.8, dc - 11.0, D1 + 10.7),               # leads turn up to the back skin
                  box(DOCK_X - 4.0, DOCK_X + 3.6, YF - 18.4, wing_ytop - 1.6, D1 + 4.7, D1 + 10.7)])         # and run up the neck, under the lid, to the pack's end
    out["w_leads"] = leads
    out["w_lead_d"] = (D1 + 4.7, D1 + 10.7)
    out["c_cut"] += [pocket, box(DOCK_X - 3.6, DOCK_X + 3.6, YF - 6.0, YF, dc - 12.6, dc + 12.6)]     # the cover: a closed floor under the lug, a recess over the boss and pins
    out["info"].update(dock_face_y=YF, lug=out["lug"])
    return out
