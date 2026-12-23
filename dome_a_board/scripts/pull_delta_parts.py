"""Find the smallest move that brings R112 / TP109 / TP108 within 6.0 mm (pad edge to pad edge) of their U101 pin
(plan_check 'delta rules', scripts/cluster_check_v11.py PROG: R112 CHG_FB -> pin 12, TP109 CHG_ILIM -> pin 10,
TP108 CHG_ICHG_N -> pin 9), without any courtyard overlap, inside the outline (courtyard 0.5 mm in), clear of the
plan keep-outs, 2.0 mm or more from switch-node pads (PROG_SW) and keeping the scoped PV clearance (pv_rule18).
Run with kipython (reads the placed board). Prints a JSON list of moves; writes nothing.
"""
import json
import math
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
PCB = os.path.join(ROOT, "kicad", "dome-a-core", "dome-a-core.kicad_pcb")
PLAN = json.load(open(os.path.join(ROOT, "state", "placement_plan.json")))
TARGETS = [("R112", "CHG_FB", "12"), ("TP109", "CHG_ILIM", "10"), ("TP108", "CHG_ICHG_N", "9")]
LIMIT, SW_MIN, EDGE = 5.9, 2.0, 0.5   # 6.0 rule with 0.1 mm margin
SW_NETS = {"CHG_SW1", "CHG_SW2", "PI_SW"}
mm = pcbnew.ToMM

PV = {"CHG_ACN", "CHG_ACP", "CHG_BTST1", "CHG_BTST1_C", "CHG_HIDRV1", "CHG_Q101_G", "CHG_SNB1", "CHG_SW1", "CHG_VACP",
      "CHG_VIN", "CHG_VIN_DAMP", "PV_CONN_P", "PV_NEG", "PV_POS", "PV_Q_D"}


def short(n):
    return n.split("/")[-1]


def rect_gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    return math.hypot(dx, dy)


def pad_rect(p):
    bb = p.GetBoundingBox()
    return (mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()))


def crt(f):
    bb = f.GetCourtyard(pcbnew.F_Cu).BBox()
    return (mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()))


def inside(poly, x, y):
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def rect_in_board(r, poly):
    pts = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    if not all(inside(poly, *p) for p in pts):
        return False
    for p in pts:
        if min(seg_dist(p[0], p[1], poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))) < EDGE:
            return False
    return True


def main():
    b = pcbnew.LoadBoard(PCB)
    fps = {f.GetReference(): f for f in b.Footprints()}
    u = fps["U101"]
    poly = PLAN["board"]["outline_kicad"]
    kos = [k["rect"] for k in PLAN["keepouts"]]
    moves = []
    for ref, net, pin in TARGETS:
        f = fps[ref]
        upin = [p for p in u.Pads() if p.GetNumber() == pin][0]
        ur = pad_rect(upin)
        x0, y0 = mm(f.GetPosition().x), mm(f.GetPosition().y)
        rot0 = f.GetOrientationDegrees()
        others = [(r, crt(o)) for r, o in fps.items() if r != ref]
        other_pads = [(r, short(p.GetNetname()), pad_rect(p)) for r, o in fps.items() if r != ref for p in o.Pads()]
        cur = min(rect_gap(pad_rect(p), ur) for p in f.Pads() if short(p.GetNetname()) == net)
        best = None
        ux, uy = (ur[0] + ur[2]) / 2, (ur[1] + ur[3]) / 2
        offs = sorted(((ix * 0.05, iy * 0.05) for ix in range(-160, 161) for iy in range(-160, 161)), key=lambda o: math.hypot(*o))
        rots = sorted({rot0 % 360, (rot0 + 90) % 360, (rot0 + 180) % 360, (rot0 + 270) % 360}, key=lambda r: r != rot0 % 360)
        for dx, dy in offs:
            if best:
                break
            if math.hypot(x0 + dx - ux, y0 + dy - uy) > LIMIT + 4.0:
                continue
            for rot in rots:
                f.SetOrientationDegrees(rot)
                f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + dx), pcbnew.FromMM(y0 + dy)))
                pr = [(short(p.GetNetname()), pad_rect(p)) for p in f.Pads()]
                g = min(rect_gap(r, ur) for n, r in pr if n == net)
                if g > LIMIT:
                    continue
                c = crt(f)
                if any(c[0] < o[2] and o[0] < c[2] and c[1] < o[3] and o[1] < c[3] for _, o in others):
                    continue
                if any(c[0] < k[2] and k[0] < c[2] and c[1] < k[3] and k[1] < c[3] for k in kos):
                    continue
                if not rect_in_board(c, poly):
                    continue
                bad = False
                for orf, onet, orr in other_pads:
                    for n, r in pr:
                        gg = rect_gap(r, orr)
                        if onet in SW_NETS and gg < SW_MIN:
                            bad = True
                        elif onet in PV and orf != "U101" and gg < 1.0:   # signal / test pad to PV: 1.0 mm (D-054)
                            bad = True
                        if bad:
                            break
                    if bad:
                        break
                if bad:
                    continue
                best = (math.hypot(dx, dy), round(x0 + dx, 3), round(y0 + dy, 3), rot, round(g, 2))
                break
        f.SetOrientationDegrees(rot0)
        f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
        print("%s: now %.2f mm from U101.%s at (%.2f, %.2f) rot %g; best %s" % (ref, cur, pin, x0, y0, rot0, best), file=sys.stderr)
        if best:
            moves.append({"ref": ref, "x": best[1], "y": best[2], "rot": best[3], "unlock": True, "lock": True,
                          "why": "delta rule: %s pad %.2f -> %.2f mm from U101.%s (6.0 mm), moved %.2f mm" % (net, cur, best[4], pin, best[0])})
            # occupy the new spot so the next part sees it
            f.SetOrientationDegrees(best[3])
            f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(best[1]), pcbnew.FromMM(best[2])))
    print(json.dumps(moves, indent=1))


if __name__ == "__main__":
    main()
