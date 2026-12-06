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
- A spring catch (printed slider, stainless spring) in the wing's bottom end clicks over the lower screw's head when the wing reaches home.
  To take the wing off: push the catch's tab (it stands 2.5 mm out of the wing's bottom face) toward the back and slide the wing down 12 mm.

Frame: kit.py's d space (x across, y along the dish, d behind the recess floor). Every number here is MY design figure; part sizes of the
bought screws, spring and connector are ASSUMED where marked, to confirm when ordering."""
from __future__ import annotations

import cadquery as cq

V = cq.Vector


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(at, d, r, l):
    return cq.Solid.makeCylinder(r, l, V(*at), V(*d))


def tri(p0, p1, p2, along):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(*p0), V(*p1), V(*p2)], close=True), [], V(*along))


def fuse(items):
    items = [i for i in items if i is not None]
    s = items[0]
    for i in items[1:]:
        s = s.fuse(i)
    return s.clean()


T = 11.8                       # slide travel: the head (8) must clear the catch's nose (3 tall, 0.3 over the head) before the slide starts; under 12 so
                               # the keyhole slot's roof is a bridge under 12 mm (critic P2) when the wing prints dish side down
DS = 30.0                      # depth (d) of the screw axes: the middle of A's side wall beside the wing
YS = (-182.0, -64.0)           # lower and upper screw (A frame, home). 118 mm apart; the lower one carries the catch
YF = -112.0                    # the dock's mating plane: above A's packs (-117.65) inside, under the side lid boss at y -92.5
# shoulder screw, ISO 7379 class, stainless: shoulder 5 x 6, thread M4 x 6.5 or shorter, head 8 x 3.5 (ASSUMED until ordered)
SH = dict(r=2.5, l=6.0, head_r=4.0, head_h=3.5, thr_r=2.0, thr_l=6.5)
PAD_T, PAD_H = 5.5, 6.0        # pad 5.5 out from the wall, 12 x 12, 45 degree gusset under it (prints dish side down)
INS = dict(r=2.8, depth=7.0)   # M4 x 6.4 heat-set insert hole: 1.1 mm of wall left inside A
KW = 5.5                       # keyhole wall: 0.2 short of the shoulder's 6.0 so the head never clamps the wall (no binding on the slide)
DOCK_X = 122.4                 # spring half / target centre line
CATCH = dict(retract=8.0, nose=(4.3, 7.3), tab=2.5)
GAP = 0.2                      # target rim 0.2 short of the spring half at home: the slot ends are the stop, the connector never carries the hang
                               # (pins still reach: 2.29 out, 1.72 compressed; the magnets pull across 0.2)


def geometry(a_half, wall, y_bot, wing_ytop, dt, a_in):
    """Every solid of the mount for the left side (x > 0), as dicts: A's additions, A's cuts, the wing's solids and cuts, the bought parts."""
    AW, WI, XWI = a_half, a_half - wall, a_half + 0.6
    pf = AW + PAD_T                                          # pad face 121.3
    kw0, kw1 = pf + 0.3, pf + 0.3 + KW                       # keyhole wall 121.6 .. 127.1
    hx0, hx1 = pf + SH["l"], pf + SH["l"] + SH["head_h"]     # head 127.3 .. 130.8
    hp1 = hx1 + 0.3                                          # head pocket outer face 131.1 (1.5 mm wall to the pack cavity)
    out = dict(a_fuse=[], a_cut=[], refs={}, w_solid=[], w_cut=[], k_cut=[], c_cut=[], zones={}, info={})
    for i, ys in enumerate(YS):
        out["a_fuse"].append(box(AW - 0.5, pf, ys - PAD_H, ys + PAD_H, DS - PAD_H, DS + PAD_H))
        out["a_fuse"].append(tri((AW - 0.5, ys - PAD_H, DS - PAD_H), (pf, ys - PAD_H, DS - PAD_H), (AW - 0.5, ys - PAD_H, DS - PAD_H - (pf - AW + 0.5)), (0, 2 * PAD_H, 0)))
        out["a_cut"].append(cyl((pf + 0.01, ys, DS), (-1, 0, 0), INS["r"], INS["depth"]))
        out["refs"][f"metal__shoulder_{i}"] = fuse([cyl((pf, ys, DS), (-1, 0, 0), SH["thr_r"], SH["thr_l"]), cyl((pf, ys, DS), (1, 0, 0), SH["r"], SH["l"]),
                                                    cyl((hx0, ys, DS), (1, 0, 0), SH["head_r"], SH["head_h"])])
        out["refs"][f"gold__insert_{i}"] = cyl((pf, ys, DS), (-1, 0, 0), INS["r"] - 0.3, 6.4).cut(cyl((pf + 0.1, ys, DS), (-1, 0, 0), SH["thr_r"], 7.0))
        # wing: solid block, then the pad's recess (45 degree roof), the keyhole, the head pocket
        top = dt if i == 0 else DS + 10.0
        out["w_solid"].append(box(XWI, hp1 + 1.5, ys - 10.0, min(ys + T + 10.0, wing_ytop), DS - 14.0, top))
        rec = box(XWI - 0.1, kw0, ys - PAD_H - 0.3, ys + T + PAD_H + 0.3, DS - PAD_H - (pf - AW + 0.5) - 0.6, DS + PAD_H + 0.3)
        rec = rec.fuse(tri((kw0, ys - PAD_H - 0.3, DS + PAD_H + 0.3), (XWI - 0.1, ys - PAD_H - 0.3, DS + PAD_H + 0.3), (XWI - 0.1, ys - PAD_H - 0.3, DS + PAD_H + 0.3 + kw0 - XWI + 0.1), (0, T + 2 * PAD_H + 0.6, 0)))
        slot = fuse([box(kw0 - 0.1, kw1 + 0.1, ys, ys + T, DS - 2.7, DS + 2.7), cyl((kw0 - 0.1, ys, DS), (1, 0, 0), 2.7, KW + 0.2),
                     cyl((kw0 - 0.1, ys + T, DS), (1, 0, 0), SH["head_r"] + 0.3, KW + 0.2)])
        pocket = box(kw1, hp1, ys - SH["head_r"] - 0.3, ys + T + SH["head_r"] + 0.3, DS - SH["head_r"] - 0.3, DS + SH["head_r"] + 0.3)
        out["w_cut"] += [rec, slot, pocket]
        out["k_cut"] += [rec, slot, pocket]
        out["zones"][f"slot_{i}"] = slot
    # ---- catch on the lower screw: a printed slider in the head pocket's x slot, nose over the head, tab out of the bottom face.
    # Fitting: spring into its pocket, slider up from the bottom face nose first, then the clip (2 mm plate, one M2.5 x 6 thread-forming
    # screw into the keyhole wall) closes the opening and carries the slider; its slot lets the tab travel.
    ys = YS[0]
    n0, n1 = ys + CATCH["nose"][0], ys + CATCH["nose"][1]
    sx0, sx1 = kw1 + 0.3, hp1 - 0.3
    CL = 2.0                                                   # clip thickness, in a recess in the bottom face
    nose = box(sx0, sx1, n0, n1, DS - 2.0, DS + 9.6).cut(tri((sx0 - 1, n1 + 0.01, DS - 2.01), (sx0 - 1, n1 + 0.01, DS + 1.0), (sx0 - 1, n0 + 1.0, DS - 2.01), (sx1 - sx0 + 2, 0, 0)))
    bar = box(sx0, sx1, y_bot + CL, n0 + 0.01, DS + 5.6, DS + 9.6)
    tx = (sx0 + sx1) / 2
    tab = box(tx - 0.8, tx + 0.8, y_bot - CATCH["tab"], y_bot + CL + 0.01, DS + 5.6, DS + 9.6)
    out["slider"] = fuse([nose, bar, tab])
    out["refs"]["metal__catch_spring"] = cyl((tx, y_bot + 8.0, DS + 9.6), (0, 0, 1), 1.9, 25.3 - 9.6)     # ASSUMED: stainless, OD 3.8, free 22, about 0.4 N/mm
    ch = fuse([box(kw1, hp1, y_bot - 0.5, n1 + 0.3, DS - 2.3, DS + 9.9 + CATCH["retract"]),       # one channel from the bottom face up to the nose (the slider goes in this way)
               box(kw1, hp1, y_bot + 4.0, y_bot + 12.0, DS + 9.9, DS + 25.3),                       # spring pocket
               box(kw0 + 0.2, hp1 + 0.25, y_bot - 0.5, y_bot + CL, DS - 2.5, DS + 19.2)])                   # recess for the clip
    clip = box(kw0 + 0.3, hp1 + 0.2, y_bot, y_bot + CL, DS - 2.4, DS + 19.1)
    clip = clip.cut(box(tx - 0.95, tx + 0.95, y_bot - 1, y_bot + CL + 1, DS + 5.4, DS + 9.8 + CATCH["retract"]))
    sxc, sdc = (kw0 + kw1) / 2, DS + 0.6
    clip = clip.cut(cyl((sxc, y_bot - 1, sdc), (0, 1, 0), 1.4, CL + 2))
    out["clip"] = clip
    out["refs"]["metal__catch_clip_screw"] = cyl((sxc, y_bot, sdc), (0, 1, 0), 1.25, 6.0).fuse(cyl((sxc, y_bot, sdc), (0, -1, 0), 2.25, 1.7))
    pilot = cyl((sxc, y_bot + CL - 0.01, sdc), (0, 1, 0), 1.05, 4.5)          # 1.4 mm short of the keyhole slot's end
    out["w_cut"] += [ch, pilot]
    out["c_cut"] += [ch, pilot]
    out["info"].update(T=T, DS=DS, YS=YS, YF=YF, keyhole_wall=KW, catch_retract=CATCH["retract"], dock_gap_at_home=GAP)
    # ---- dock: a printed pod screwed onto A's wall from inside (A's base would no longer fit a 256 mm bed with the pod printed on it). The
    # spring half is potted into the pod facing -y; its leads go through a small window in A's wall. The pod is a spare part: a damaged
    # connector is a pod swap, not a new A.
    bx0, bx1 = DOCK_X - 4.0, DOCK_X + 4.0
    lug_x1, lug_in = DOCK_X + 6.0, DOCK_X + 4.4               # outer face 128.4, inside 126.8 (1.6 wall)
    D0, D1 = 7.5, 45.5                                        # 38 mm body along d, centre 26.5
    dc = (D0 + D1) / 2
    lug_y1 = YF + 16.0
    FL = dict(y1=YF + 25.0, t=5.0, screws=((YF + 20.5, 12.0), (YF + 20.5, 24.0)))   # flange above the pod, against the wall: two M3 x 8 from inside A
    pod = box(AW, lug_x1, YF, lug_y1, D0 - 2.8, D1 + 2.8).fuse(box(AW, AW + FL["t"], lug_y1 - 0.01, FL["y1"], D0 - 2.8, D1 + 2.8))
    pod = pod.cut(box(AW - 0.1, lug_in, YF - 0.1, lug_y1 - 1.6, D0 - 0.2, D1 + 0.2))            # open toward A's wall and at its mating face
    for yy, dd in FL["screws"]:
        pod = pod.cut(cyl((AW - 0.1, yy, dd), (1, 0, 0), 1.25, FL["t"] - 1.2))                  # 2.5 mm pilots for M3 x 6 thread-forming (3.4 into the flange), 1.2 closed
    out["pod"] = pod
    out["a_cut"].append(box(WI - 0.2, AW + 0.1, YF + 4.0, YF + 12.0, 12.0, 24.0))                  # lead window through A's wall
    for yy, dd in FL["screws"]:
        out["a_cut"].append(cyl((WI - 0.1, yy, dd), (1, 0, 0), 1.7, 3.0))
    out["lug"] = dict(x=(AW, lug_x1), y=(YF, FL["y1"]), d=(D0 - 2.8, D1 + 2.8))
    R = out["refs"]
    R["metal__dock_pod_screws"] = fuse([cyl((WI, yy, dd), (1, 0, 0), 1.5, 6.0).fuse(cyl((WI, yy, dd), (-1, 0, 0), 2.75, 2.2)) for yy, dd in FL["screws"]])
    R["black__mx_spring"] = box(bx0, bx1, YF, YF + 3.75, D0, D1).fuse(box(bx0 + 1.0, bx1 - 1.0, YF - 3.16, YF, dc - 12.0, dc + 12.0))
    R["gold__mx_pins"] = fuse([cyl((DOCK_X, YF - 3.16, dc - 10 + 4 * i), (0, -1, 0), 0.75, 2.29) for i in range(6)] + [cyl((DOCK_X, YF + 5.35, dc - 10 + 4 * i), (0, 1, 0), 0.51, 3.18) for i in range(6)])
    R["metal__mx_magnets"] = fuse([cyl((DOCK_X, YF - 0.01, d), (0, -1, 0), 2.0, 0.2) for d in (D0 + 4.0, D1 - 4.0)])
    R["pcbgreen__mx_carrier"] = box(bx0 - 0.2, bx1 + 0.2, YF + 3.75, YF + 5.35, D0 - 0.2, D1 + 0.2)
    R["black__mx_potting"] = box(bx0 - 0.2, bx1 + 0.2, YF + 5.35, YF + 8.5, D0 - 0.2, D1 + 0.2).cut(R["gold__mx_pins"])
    # target in the wing: rim at YF, boss recess, pads, solder cups below
    tgt = box(bx0, bx1, YF - 7.62, YF, D0, D1).cut(box(DOCK_X - 3.15, DOCK_X + 3.15, YF - 4.32, YF + 0.1, dc - 12.3, dc + 12.3))
    R["black__mx_target"] = tgt.translate(V(0, -GAP, 0))
    R["gold__mx_pads"] = fuse([cyl((DOCK_X, YF - 3.53, dc - 10 + 4 * i), (0, -1, 0), 1.59, 0.6) for i in range(6)] + [cyl((DOCK_X, YF - 7.62, dc - 10 + 4 * i), (0, -1, 0), 1.1, 8.0) for i in range(6)]).translate(V(0, -GAP, 0))
    R["gasket__mx_dock_gasket"] = box(XWI + 0.2, lug_x1 - 0.2, YF - 1.2, YF, D0 - 2.6, D1 + 2.6).cut(box(bx0 - 0.4, bx1 + 0.4, YF - 2, YF + 1, D0 - 0.4, D1 + 0.4))   # EPDM foam ring 1.6, squeezed to 1.2
    out["zones"]["dock_inside"] = box(WI - 9.0, WI, YF + 4.0, YF + 12.0, 12.0, 24.0).fuse(R["metal__dock_pod_screws"].intersect(box(0, WI, -400, 400, -100, 100)))
    out["zones"]["dock_target"] = box(bx0 - 0.2, bx1 + 0.2, YF - 15.8, YF, D0 - 0.2, D1 + 0.2)
    out["dock_lead"] = (YF + 4.0, YF + 12.0, 18.0)              # for kit_refs.cables_u4: the leads leave the pod's window into A here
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
