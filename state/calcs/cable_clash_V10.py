#!/usr/bin/env python3
"""Cable clash audit, outline V10 (owner, 5 Dec 2026: "ensure the pv in and the pi ethernet ports dont like overlap as theyre both big cables").
Writes state/calcs/cable_clash_V10.md. 3-D clearances in the board frame (Xb, Yb mm; h mm above the board's top face; board slab h -1.6..0).

Geometry (enclosure model kitV, read only from ~/dome/dome_cad by a subagent on 5 Dec 2026; never edited; file:line given per item):
  PV plug (J201 mate, right angle, mating +Yb): box Xb -12.2..2.6, Yb 0.5..23.9, h 0.4..11.6 (v2/scripts/kit_refs.py:305)
  PV inner leads (stand-ins 2.6 mm OD in CAD; here 6.0 mm OD ASSUMED for a 10 AWG PV lead, the owner's figure):
     red  MC4 (+) wall (-12.7, 56.9, 5.7) -> (-9.5, 46.5, 6.0) -> (-8.0, 27.0, 6.0) -> plug (-8.0, 23.9, 6.0)
     black MC4 (-) wall (-12.7, 31.9, 5.7) -> (-2.0, 28.5, 6.0) -> plug (-2.0, 23.9, 6.0)      (kit_refs.py, kit.py:113, 271-272; h 5.7 derived)
  Pi Ethernet plug (right angle, 17.8 mm, mouth Xb 47): box Xb 29.0..46.8, Yb -21.5..-7.0, h -4.7..8.3 (kit_refs.py:300-303)
  Ethernet cable (5.2 mm OD as modelled): (32, -7.5, 1.3) -> (32, -4, -7.7) -> (38, 4.5, -19.7) -> (54, 28.5, -21.2) -> grommet (62, 28.5, -21.2)
     (kit_refs.py:303; grommet hole Xb 56.9..60.5, Yb 28.5, h -21.2, kit.py:286-289)
  Pi USB plug (right-angle USB-A stand-in, 17.8 mm, no part number): box Xb 29.0..46.8, Yb -57.5..-44.5, h -3.7..4.3 (kit_refs.py:322-323)
  J1402 -> Pi USB lead (4 mm OD): (157.35, -2.3, 6.3) -> (149.35, -17.5, 13.6) -> (47, -49, 13.6) -> (35, -49.5, 13.6) -> (35, -51, 5.8)
  Floor under Xb 20..60, Yb 0..30: about h -26 (derived from the dish height field by the subagent; not a CAD number)
  Post S20 (49.8, 21) and S13 (124.2, 21): 7 mm round, from the board underside down to that floor (about 24.6 mm tall, derived)

  .venv/bin/python state/calcs/cable_clash_V10.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PV_PLUG = (-12.2, 0.5, 0.4, 2.6, 23.9, 11.6)
ETH_PLUG = (29.0, -21.5, -4.7, 46.8, -7.0, 8.3)
USB_PLUG = (29.0, -57.5, -3.7, 46.8, -44.5, 4.3)
R_PV, R_ETH, R_USB = 3.0, 2.6, 2.0
PV_RED = [(-12.7, 56.9, 5.7), (-9.5, 46.5, 6.0), (-8.0, 27.0, 6.0), (-8.0, 23.9, 6.0)]
PV_BLK = [(-12.7, 31.9, 5.7), (-2.0, 28.5, 6.0), (-2.0, 23.9, 6.0)]
ETH = [(32, -7.5, 1.3), (32, -4, -7.7), (38, 4.5, -19.7), (54, 28.5, -21.2), (62, 28.5, -21.2)]
ETH_FIX = [(32, -7.5, 1.3), (32, -4, -7.7), (38, 4.5, -19.7), (38, 28.5, -21.2), (62, 28.5, -21.2)]      # proposed re-route (see md)
USB = [(157.35, -2.3, 6.3), (149.35, -17.5, 13.6), (47, -49, 13.6), (35, -49.5, 13.6), (35, -51, 5.8)]
POSTS = {"S20": (49.8, 21.0), "S13": (124.2, 21.0)}
POST_R, POST_H = 3.5, (-26.0, -1.6)


def inb(O, x, y):
    """point on the board (outline rects); scripts/outline.py pt_inside() is not used: its 1e-6 area tolerance accepts every point"""
    return any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in O.rects)


def samples(pl, step=0.2):
    out = []
    for a, b in zip(pl, pl[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)) for i in range(n + 1)]
    return out


def d_box(p, b):
    dx = max(b[0] - p[0], 0, p[0] - b[3])
    dy = max(b[1] - p[1], 0, p[1] - b[4])
    dz = max(b[2] - p[2], 0, p[2] - b[5])
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def box_box(a, b):
    g = [max(a[k] - b[k + 3], 0, b[k] - a[k + 3]) for k in range(3)]
    return math.sqrt(sum(x * x for x in g)), g


def d_post(p, c):
    r = math.hypot(p[0] - c[0], p[1] - c[1])
    dz = max(POST_H[0] - p[2], 0, p[2] - POST_H[1])
    return math.hypot(max(r - POST_R, 0), dz)


def main():
    o = json.load(open(os.path.join(ROOT, "state", "placement", "outline_V10.json")))
    D = 89.75
    import sys
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import outline as ol
    O = ol.Outline(o, D=D)
    rows = []

    def add(a, b, gap, need, note=""):
        rows.append((a, b, gap, need, "ok" if gap >= need - 1e-9 else "CLASH", note))
    g, _ = box_box(PV_PLUG, ETH_PLUG)
    add("PV plug body", "Ethernet plug body", g, 0.0, "gap per axis Xb %.1f, Yb %.1f, h %.1f" % tuple(box_box(PV_PLUG, ETH_PLUG)[1]))
    add("PV plug body", "Pi USB plug body", box_box(PV_PLUG, USB_PLUG)[0], 0.0)
    for nm, pl in (("PV lead red (+)", PV_RED), ("PV lead black (-)", PV_BLK)):
        s = samples(pl)
        add(nm, "Ethernet plug body", min(d_box(p, ETH_PLUG) for p in s) - R_PV, 0.0)
        add(nm, "Ethernet cable (as modelled)", min(math.dist(p, q) for p in s for q in samples(ETH, 0.5)) - R_PV - R_ETH, 0.0)
    se = samples(ETH)
    add("Ethernet cable (as modelled)", "PV plug body", min(d_box(p, PV_PLUG) for p in se) - R_ETH, 0.0)
    for nm, c in POSTS.items():
        add("Ethernet cable (as modelled)", "post %s %s" % (nm, c), min(d_post(p, c) for p in se) - R_ETH, 0.0, "centre line %.1f mm from the post axis in plan" % min(math.hypot(p[0] - c[0], p[1] - c[1]) for p in se))
    sf = samples(ETH_FIX)
    for nm, c in POSTS.items():
        add("Ethernet cable (PROPOSED route)", "post %s %s" % (nm, c), min(d_post(p, c) for p in sf) - R_ETH, 0.0, "centre line %.1f mm from the post axis in plan" % min(math.hypot(p[0] - c[0], p[1] - c[1]) for p in sf))
    # cable vs the board slab (h -1.6..0) where the cable is over / under the outline in plan
    for nm, s, r in (("Ethernet cable (as modelled)", se, R_ETH), ("Ethernet cable (PROPOSED route)", sf, R_ETH), ("J1402 Pi USB lead", samples(USB), R_USB)):
        dd = [abs(min(p[2] + 1.6, 0) if p[2] < -1.6 else (p[2] if p[2] > 0 else 0)) for p in s if inb(O, p[0], p[1])]
        under = [p for p in s if inb(O, p[0], p[1])]
        if under:
            gap = min(max(-1.6 - p[2], p[2]) for p in under) - r
            add(nm, "board slab (V10 outline, h -1.6..0)", gap, 0.0, "%d of %d samples over / under the board in plan, h %.1f..%.1f" % (len(under), len(s), min(p[2] for p in under), max(p[2] for p in under)))
        else:
            add(nm, "board slab (V10 outline)", 99.0, 0.0, "never over or under the board in plan")
    # plug bodies vs the board in plan (a plug may not stand on the board; plug room)
    for nm, b in (("Ethernet plug body", ETH_PLUG), ("Pi USB plug body", USB_PLUG)):
        g = min(max(0.0, min(abs(b[0] - r[2]), abs(r[0] - b[3])) if not (b[0] < r[2] and r[0] < b[3]) else 0.0) if (b[1] < r[3] and r[1] < b[4]) else 99 for r in O.rects)
        add(nm, "board edge in plan (right leg Xb 20)", b[0] - 20.0, 0.0, "plug room Xb 27.5..47 (CAD_SYNC exchange 70) is off the board; the leg stops %.1f mm short of the plug's far end" % (b[0] - 20.0))
    lines = ["# Cable clash audit, outline V10: PV input vs Pi Ethernet (and Pi USB)", "",
             "Generated by `state/calcs/cable_clash_V10.py`; geometry and sources in its docstring (enclosure kitV model, read only). Board frame Xb / Yb (mm), h above the board's top face; the board slab is h -1.6..0. Owner: \"ensure the pv in and the pi ethernet ports dont like overlap as theyre both big cables\".", "",
             "| item | against | clearance (mm) | needed | result | note |", "|---|---|---|---|---|---|"]
    lines += ["| %s | %s | %.1f | %.1f | %s | %s |" % r for r in rows]
    open(os.path.join(HERE, "cable_clash_V10.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
