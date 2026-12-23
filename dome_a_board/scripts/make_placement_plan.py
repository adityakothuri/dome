#!/usr/bin/env python3
"""Placement plan for the Dome A core board (mega prompt 19.2: ref, x, y, rotation, side, block, reason), generated from the approved floorplan.

  .venv/bin/python scripts/make_placement_plan.py            # writes state/placement_plan.json and out/placement/plan_check.txt

Sources (read only; nothing in kicad/ is opened except the footprint libraries):
  - floorplan: state/placement/layout_V19_D89.75.json = V18 round 37b parts unchanged on the owner-approved outline V10 (HANDOFF_V18.md round 38/39,
    DECISIONS D-080 / D-081). Parts are taken through scripts/floorplan_pack.Placed (the checker's own part model), so every part sits where the
    floorplan checker V11 judged it.
  - outline, posts and enclosure keep-outs: the enclosure's frozen envelope ~/dome/dome_cad/v2/pcb_envelope/board_envelope_v6.json (built from
    HANDOFF_TO_CAD round 39 for this layout hash); cross-checked against state/placement/outline_V10.json.
  - refs, block, DNP: state/intent/B*.yaml (435 refs).
  - footprints: the intent has no per-ref footprint field, so the footprint is read from the schematic's own netlist export
    (out/sch/whole/net.xml, kicad-cli) and cross-checked against the footprint audit state/footprints.json where that lists the ref.
  - courtyards and pads: the .kicad_mod files, found through kicad/dome-a-core/fp-lib-table and KiCad's default fp-lib-table.

KiCad origin of each footprint: least-squares fit of the footprint's own pads (turned by the plan rotation) onto the floorplan's pad centres,
matched by pad number; the fit residual is reported per part. The board frame (Xb grows to the LEFT seen from the part side, Yb up) maps to KiCad
(x right, y down, seen from the top) by a 180 degree turn, no mirror: X = X0 - Xb, Y = Y0 - Yb, rotation unchanged.
"""
import glob
import hashlib
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

import yaml

ROOT = os.path.expanduser("~/dome-a-pcb")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import floorplan_pack as fp  # noqa: E402

LAYOUT = "state/placement/layout_V19_D89.75.json"
OUTLINE = "state/placement/outline_V10.json"
ENVELOPE = os.path.expanduser("~/dome/dome_cad/v2/pcb_envelope/board_envelope_v6.json")
NETXML = "out/sch/whole/net.xml"
PLAN = "state/placement_plan.json"
CHECK = "out/placement/plan_check.txt"
PRJ_FPLIB = "kicad/dome-a-core/fp-lib-table"
KICAD_FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
KICAD_FPLIB = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/template/fp-lib-table"

# ---- the one transform (board frame -> KiCad). X0 / Y0 put the whole outline (Xb -16..190, Yb -60..89.75) at x 20..226, y 20.25..170 on the sheet.
X0, Y0 = 210.0, 110.0
def to_k(xb, yb):
    return (round(X0 - xb, 4), round(Y0 - yb, 4))
def to_b(x, y):
    return (round(X0 - x, 4), round(Y0 - y, 4))

FID_KEEP_R = 3.0          # pack_checks11 check_fiducials: keep-out radius 3.0 mm round each fiducial
HOLE_KEEP_D = 7.0         # D-081: 7.0 mm circle free of parts round each M3 hole
EDGE_BODY_MIN = 1.0       # mega prompt 19.3: >= 1 mm part body to edge (reported, edge connectors listed separately)
MOVE_STEPS = [0.05 * i for i in range(1, 21)]   # overlap fix: up to 1.0 mm per axis, inside the part's own module box


def sha(path):
    return hashlib.sha256(open(os.path.join(ROOT, path) if not os.path.isabs(path) else path, "rb").read()).hexdigest()


# ------------------------------------------------------------------ s-expression footprint reader
def sexp(text):
    tok = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    st = [[]]
    for t in tok:
        if t == "(":
            st.append([])
        elif t == ")":
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t[1:-1] if t.startswith('"') else t)
    return st[0][0]


def sub(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]


def libs():
    m = {}
    for path, env in ((KICAD_FPLIB, KICAD_FP_DIR), (os.path.join(ROOT, PRJ_FPLIB), None)):
        for name, uri in re.findall(r'\(lib \(name "([^"]+)"\)\s*\(type "[^"]+"\)\s*\(uri "([^"]+)"\)', open(path).read()):
            uri = uri.replace("${KICAD10_FOOTPRINT_DIR}", KICAD_FP_DIR).replace("${KIPRJMOD}", os.path.join(ROOT, "kicad/dome-a-core"))
            m[name] = uri
    return m


_FP = {}
def footprint(fpid, L):
    if fpid in _FP:
        return _FP[fpid]
    lib, name = fpid.split(":", 1)
    path = os.path.join(L[lib], name + ".kicad_mod")
    e = sexp(open(path).read())
    pads = []
    for p in sub(e, "pad"):
        at = sub(p, "at")[0]
        pads.append((str(p[1]), float(at[1]), float(at[2])))
    pts = []
    for it in e:
        if not (isinstance(it, list) and it and it[0] in ("fp_line", "fp_rect", "fp_poly", "fp_circle", "fp_arc")):
            continue
        lay = sub(it, "layer")
        if not lay or lay[0][1] != "F.CrtYd":
            continue
        if it[0] == "fp_poly":
            for xy in sub(sub(it, "pts")[0], "xy"):
                pts.append((float(xy[1]), float(xy[2])))
        elif it[0] == "fp_circle":
            c, en = sub(it, "center")[0], sub(it, "end")[0]
            r = math.hypot(float(en[1]) - float(c[1]), float(en[2]) - float(c[2]))
            pts += [(float(c[1]) - r, float(c[2]) - r), (float(c[1]) + r, float(c[2]) + r)]
        else:
            for k in ("start", "mid", "end"):
                for s in sub(it, k):
                    pts.append((float(s[1]), float(s[2])))
    cy = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)) if pts else None
    _FP[fpid] = dict(path=os.path.relpath(path, ROOT) if path.startswith(ROOT) else path, pads=pads, crtyd=cy)
    return _FP[fpid]


def rot_k(px, py, deg):
    """KiCad: footprint-local point turned by deg (counter-clockwise on screen, y down)."""
    a = math.radians(deg)
    return (px * math.cos(a) + py * math.sin(a), -px * math.sin(a) + py * math.cos(a))


def crt_rect(f, ox, oy, deg):
    x0, y0, x1, y1 = f["crtyd"]
    c = [rot_k(x, y, deg) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return (ox + min(p[0] for p in c), oy + min(p[1] for p in c), ox + max(p[0] for p in c), oy + max(p[1] for p in c))


# ------------------------------------------------------------------ geometry
def pip(x, y, poly):
    ins = False
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            ins = not ins
    return ins


def seg_hits_rect(a, b, r):
    """True if segment a-b passes through the open interior of rect r (Liang-Barsky)."""
    x0, y0, x1, y1 = r[0] + 1e-6, r[1] + 1e-6, r[2] - 1e-6, r[3] - 1e-6
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    return t0 < t1


def rect_inside(r, poly):
    if not all(pip(x, y, poly) for x, y in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))):
        return False
    return not any(seg_hits_rect(poly[i], poly[(i + 1) % len(poly)], r) for i in range(len(poly)))


def seg_rect_dist(a, b, r):
    if seg_hits_rect(a, b, r):
        return 0.0
    best = 1e9
    for i in range(21):
        t = i / 20
        x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        best = min(best, math.hypot(max(r[0] - x, 0, x - r[2]), max(r[1] - y, 0, y - r[3])))
    # exact for axis-aligned edges: also test the rect corners against the segment
    for cx, cy in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])):
        vx, vy = b[0] - a[0], b[1] - a[1]
        L2 = vx * vx + vy * vy
        t = 0 if L2 == 0 else max(0, min(1, ((cx - a[0]) * vx + (cy - a[1]) * vy) / L2))
        best = min(best, math.hypot(cx - a[0] - t * vx, cy - a[1] - t * vy))
    return best


def overlap(a, b):
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    return (dx, dy) if dx > 1e-4 and dy > 1e-4 else None


def circ_rect_dist(cx, cy, r):
    return math.hypot(max(r[0] - cx, 0, cx - r[2]), max(r[1] - cy, 0, cy - r[3]))


def chain(edges):
    """outline_edges_xb_yb (unordered segments) -> one closed polygon."""
    segs = [((round(e[0], 4), round(e[1], 4)), (round(e[2], 4), round(e[3], 4))) for e in edges]
    poly = [segs[0][0], segs[0][1]]
    used = {0}
    while len(used) < len(segs):
        for i, (a, b) in enumerate(segs):
            if i in used:
                continue
            if a == poly[-1]:
                poly.append(b); used.add(i); break
            if b == poly[-1]:
                poly.append(a); used.add(i); break
        else:
            raise SystemExit("outline edges do not chain")
    assert poly[-1] == poly[0], "outline not closed"
    return poly[:-1]


def area(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) / 2


# ------------------------------------------------------------------ main
def main():
    os.chdir(ROOT)
    out = []
    P_ = out.append
    L = json.load(open(LAYOUT))
    OD = json.load(open(OUTLINE))
    EV = json.load(open(ENVELOPE))
    D = L["board"]["h"]
    lay_sha = sha(LAYOUT)
    P_("PLACEMENT PLAN CHECK  (scripts/make_placement_plan.py, %s)" % __import__("datetime").date.today().isoformat())
    P_("layout %s sha256 %s" % (LAYOUT, lay_sha))
    P_("envelope %s: layout sha256 it was built for %s -> %s" % (ENVELOPE, EV["layout"]["sha256"], "MATCH" if EV["layout"]["sha256"] == lay_sha else "MISMATCH"))

    # ---- outline from the envelope, cross-checked with outline_V10
    ev = lambda v: float(eval(str(v).replace("D", "(%r)" % D))) if isinstance(v, str) else float(v)
    poly_v10 = [(ev(x), ev(y)) for x, y in OD["polygon"]]
    poly_env = [tuple(p) for p in EV["board"]["outline_xb_yb_polygon"]]
    same = len(poly_v10) == len(poly_env) and all(abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6 for a, b in zip(poly_v10, poly_env))
    P_("outline: envelope outline_xb_yb_polygon %s outline_V10.json polygon at D %.2f (%d vertices)" % ("==" if same else "!=", D, len(poly_env)))
    poly_b = chain(EV["board"]["outline_edges_xb_yb"])        # with the envelope's 1.0 mm corner cuts (R 1.0 at every vertex)
    poly_k = [to_k(*p) for p in poly_b]
    P_("outline with the envelope's corner cuts: %d vertices, area %.1f mm2 (envelope says %.1f; sharp polygon %.1f)" % (len(poly_b), abs(area(poly_b)), EV["board"]["area_mm2"], abs(area(poly_env))))

    # ---- transform test on the outline corners
    P_("")
    P_("TRANSFORM  X = %.1f - Xb,  Y = %.1f - Yb,  rotation unchanged (180 degree turn, no mirror; board frame Xb grows to the left seen from the part side)" % (X0, Y0))
    P_("  corner  Xb, Yb (envelope)        ->  KiCad X, Y          round trip")
    bad_rt = 0
    for i, (xb, yb) in enumerate(poly_env):
        k = to_k(xb, yb)
        rt = to_b(*k)
        ok = abs(rt[0] - xb) < 1e-9 and abs(rt[1] - yb) < 1e-9
        bad_rt += not ok
        P_("  C%02d   (%8.2f, %7.2f)  ->  (%8.2f, %7.2f)   %s" % (i + 1, xb, yb, k[0], k[1], "ok" if ok else "FAIL"))
    kx = [p[0] for p in poly_k]; ky = [p[1] for p in poly_k]
    P_("  KiCad bounding box x %.2f..%.2f, y %.2f..%.2f (all positive: %s); signed area board %.1f, KiCad %.1f (same sign = no mirror: %s)" % (
        min(kx), max(kx), min(ky), max(ky), min(kx) > 0 and min(ky) > 0, area(poly_b), area(poly_k), (area(poly_b) > 0) == (area(poly_k) > 0)))
    j201 = [p for p in poly_env if p == (-16.0, 0.5)]
    P_("  sense test: the PV leg (Xb -16..20, Yb < 0) must be at the RIGHT and BOTTOM in KiCad: leg corner (-16, -60) -> %s, Pi-side leg corner (190, -60) -> %s" % (to_k(-16, -60), to_k(190, -60)))
    P_("  round trip failures: %d" % bad_rt)

    # ---- intent, footprints
    intent = {}
    for f in sorted(glob.glob("state/intent/B*.yaml")):
        d = yaml.safe_load(open(f))
        for r, v in d["components"].items():
            intent[r] = dict(file=os.path.basename(f), block=d.get("block"), dnp=bool((v or {}).get("dnp")), fp=(v or {}).get("footprint"))
    net = {c.get("ref"): c.findtext("footprint") or "" for c in ET.parse(NETXML).getroot().iter("comp")}
    audit = {}
    for e in json.load(open("state/footprints.json")):
        for r in e["refs"]:
            audit[r] = e["footprint"]
    LB = libs()

    # ---- floorplan parts
    M = fp.load_modules()
    fp.scope_alias(L.get("dropped", []))
    placed = [fp.Placed(d, M[d["module"]]) for d in L["modules"]]
    fpparts = {}
    for p in placed:
        mparts = {q["ref"]: q for q in M[p.pl["module"]]["parts"]}
        for q in p.parts:
            q0 = mparts[q["ref0"]]
            fpparts[q["ref"]] = dict(P=p, q=q, q0=q0, rot=(q0["rot"] + p.rot) % 360, box=tuple(to_k(q["r"][0], q["r"][1]) + to_k(q["r"][2], q["r"][3])))

    rows, notes = [], []
    fp_mismatch, fit_bad, rot_fix = [], [], []
    for ref in sorted(intent, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))):
        it = intent[ref]
        fpid = it["fp"] if it["fp"] and ":" in str(it["fp"]) else net.get(ref, "")
        if ref in audit and re.fullmatch(r"[\w.-]+:[\w.,+-]+", audit[ref] or "") and audit[ref] != fpid:
            fp_mismatch.append("%s: schematic %s, footprint audit %s" % (ref, fpid, audit[ref]))
        F = footprint(fpid, LB)
        X = fpparts.get(ref)
        if X is None:
            rows.append(dict(ref=ref, missing=True)); continue
        P, q, q0, rot = X["P"], X["q"], X["q0"], X["rot"]
        # pad fit: floorplan pad centres (board frame -> KiCad) against the footprint pads turned by rot, matched by number
        fpl = {}
        for n, x, y in q["pads"] and [(d["n"], d["x"], d["y"]) for d in q["pads"]]:
            fpl.setdefault(str(n), []).append(to_k(x, y))
        fpk = {}
        for n, x, y in F["pads"]:
            if n:
                fpk.setdefault(n, []).append(rot_k(x, y, rot))
        common = [n for n in fpl if n in fpk]
        src = "pads"
        if common:
            A = [(sum(p[0] for p in fpl[n]) / len(fpl[n]), sum(p[1] for p in fpl[n]) / len(fpl[n])) for n in common]
            B = [(sum(p[0] for p in fpk[n]) / len(fpk[n]), sum(p[1] for p in fpk[n]) / len(fpk[n])) for n in common]
            ox = sum(a[0] - b[0] for a, b in zip(A, B)) / len(A)
            oy = sum(a[1] - b[1] for a, b in zip(A, B)) / len(A)
            res = max(math.hypot(a[0] - b[0] - ox, a[1] - b[1] - oy) for a, b in zip(A, B))
            # would another rotation fit the floorplan pads better? (a sign that the module's rotation convention differs for this part)
            alt = {}
            for r2 in (0, 90, 180, 270):
                B2 = [(sum(rot_k(*fp_, r2)[0] for fp_ in [(x, y) for n2, x, y in F["pads"] if n2 == n]) / len(fpk[n]),
                       sum(rot_k(*fp_, r2)[1] for fp_ in [(x, y) for n2, x, y in F["pads"] if n2 == n]) / len(fpk[n])) for n in common]
                o2x = sum(a[0] - b[0] for a, b in zip(A, B2)) / len(A); o2y = sum(a[1] - b[1] for a, b in zip(A, B2)) / len(A)
                alt[r2] = max(math.hypot(a[0] - b[0] - o2x, a[1] - b[1] - o2y) for a, b in zip(A, B2))
            best = min(alt, key=alt.get)
            if res > 0.05 and alt[best] <= 0.1:
                # the module's rot field is not the KiCad rotation for this footprint (its pads were drawn from the footprint turned another way):
                # the floorplan's PAD positions are what the checker judged, so the plan takes the rotation that reproduces them
                rot_fix.append("%s %s: module rot %d -> KiCad rot %d (pad fit %.3f -> %.3f mm over %d pad numbers)" % (ref, fpid, rot, best, res, alt[best], len(common)))
                rot = best
                B = [(sum(p[0] for p in [rot_k(x, y, rot) for n2, x, y in F["pads"] if n2 == n]) / len(fpk[n]),
                      sum(p[1] for p in [rot_k(x, y, rot) for n2, x, y in F["pads"] if n2 == n]) / len(fpk[n])) for n in common]
                ox = sum(a[0] - b[0] for a, b in zip(A, B)) / len(A)
                oy = sum(a[1] - b[1] for a, b in zip(A, B)) / len(A)
                res = alt[best]
                src = "pads, rotation from the pad fit"
            elif res > 0.05:
                fit_bad.append("%s %s: pad fit residual %.3f mm at rot %d over %d pad numbers (best rotation %d gives %.3f)" % (ref, fpid, res, rot, len(common), best, alt[best]))
        else:
            src = "centre"
            ccx, ccy = to_k(q["cx"], q["cy"])
            cr = crt_rect(F, 0, 0, rot) if F["crtyd"] else (0, 0, 0, 0)
            ox, oy = ccx - (cr[0] + cr[2]) / 2, ccy - (cr[1] + cr[3]) / 2
            res = None
            fit_bad.append("%s %s: no pad numbers in common (floorplan %s / footprint %s): origin set so the courtyard centre is the floorplan centre" % (
                ref, fpid, sorted(fpl)[:6], sorted(fpk)[:6]))
        if F["crtyd"]:
            cr = crt_rect(F, ox, oy, rot); crsrc = "footprint F.CrtYd"
        else:
            b = X["box"]; cr = (min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])); crsrc = "floorplan courtyard (no F.CrtYd in the footprint)"
        bb = q["body"]; bk = to_k(bb[0], bb[1]) + to_k(bb[2], bb[3]); body = (min(bk[0], bk[2]), min(bk[1], bk[3]), max(bk[0], bk[2]), max(bk[1], bk[3]))
        mb = to_k(P.x0, P.y0) + to_k(P.x1, P.y1); mbox = (min(mb[0], mb[2]), min(mb[1], mb[3]), max(mb[0], mb[2]), max(mb[1], mb[3]))
        why = q0.get("why") or q0.get("role") or ""
        rows.append(dict(ref=ref, footprint=fpid, x=round(ox, 3), y=round(oy, 3), rot=rot, side="top", block=P.id, module=P.pl["module"],
                         intent_block=it["block"], intent_file=it["file"], dnp=it["dnp"], height_mm=q.get("h"),
                         reason="floorplan V18 r37b / layout V19, block %s (%s): %s%s" % (P.id, P.pl["module"], why, "" if src == "pads" else " | rotation %d set by the pad fit to reproduce the floorplan's pad positions (module rot field %d)" % (rot, X["rot"]) if src.startswith("pads,") else " | origin from the floorplan centre (no pad numbers in common)"),
                         origin_from=src, pad_fit_residual_mm=None if res is None else round(res, 3), courtyard=tuple(round(v, 3) for v in cr),
                         courtyard_from=crsrc, body=tuple(round(v, 3) for v in body), block_box=tuple(round(v, 3) for v in mbox), moves=[]))

    # ---- keep-outs (KiCad frame)
    holes = [dict(id=s["id"], x=to_k(s["xb"], s["yb"])[0], y=to_k(s["xb"], s["yb"])[1], xb=s["xb"], yb=s["yb"], hole_mm=3.4, plated=True, net=None, pad_mm=6.0,
                  keepout_dia_mm=HOLE_KEEP_D, clamp=s.get("clamp"), source="board_envelope_v6.json screw_posts; D-081") for s in EV["screw_posts"]]
    fids = [dict(id=f["id"], x=to_k(f["xb"], f["yb"])[0], y=to_k(f["xb"], f["yb"])[1], xb=f["xb"], yb=f["yb"], copper_mm=f["copper_mm"], mask_mm=f["mask_mm"],
                 keepout_r_mm=FID_KEEP_R, source=LAYOUT + " fiducials") for f in L["fiducials"]]
    hard_ko, height_ko = [], []
    for o in EV["over_board_in_part_room"]:
        w = o["what"]
        if w.startswith("ref_board_") or w.startswith("ref_screw_") or w.startswith("ref_cab_"):
            continue      # our own parts / screw heads (the hole keep-out covers them) / cable plugs on our connectors
        a, b = to_k(o["xb"][0], o["yb"][0]), to_k(o["xb"][1], o["yb"][1])
        r = (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
        k = dict(what=w, rect=[round(v, 3) for v in r], rect_xb_yb=[o["xb"][0], o["yb"][0], o["xb"][1], o["yb"][1]], from_height_mm=o["from_height"], source="board_envelope_v6.json over_board_in_part_room")
        if o["from_height"] <= 1.0:
            k["rule"] = "no part: an enclosure body (wall port) stands %.1f mm over the board here" % o["from_height"]
            hard_ko.append(k)
        else:
            k["rule"] = "parts under it must be lower than %.2f mm" % o["from_height"]
            height_ko.append(k)

    # ---- checks
    byref = {r["ref"]: r for r in rows if not r.get("missing")}

    def check_part(r):
        f = []
        c = r["courtyard"]
        if not rect_inside(c, poly_k):
            f.append("courtyard outside the outline")
        for h in holes:
            d = circ_rect_dist(h["x"], h["y"], c)
            if d < HOLE_KEEP_D / 2 - 1e-6:
                f.append("courtyard %.2f mm inside the 7.0 mm keep-out of post %s" % (HOLE_KEEP_D / 2 - d, h["id"]))
        for k in hard_ko:
            ov = overlap(c, k["rect"])
            if ov:
                f.append("courtyard under %s by %.2f x %.2f mm" % (k["what"], ov[0], ov[1]))
        for fd in fids:
            d = circ_rect_dist(fd["x"], fd["y"], r["body"])
            if d < FID_KEEP_R - 1e-6:
                f.append("body %.2f mm inside fiducial %s keep-out (3.0 mm)" % (FID_KEEP_R - d, fd["id"]))
        return f

    def overlaps_of(r, others):
        res = []
        for o in others:
            if o["ref"] == r["ref"]:
                continue
            ov = overlap(r["courtyard"], o["courtyard"])
            if ov:
                res.append((o["ref"], ov))
        return res

    allr = list(byref.values())
    pairs0 = []
    for i, a in enumerate(allr):
        for b in allr[i + 1:]:
            ov = overlap(a["courtyard"], b["courtyard"])
            if ov:
                pairs0.append((a["ref"], b["ref"], ov))

    # ---- fix overlaps by small local moves inside the part's own block box (never connectors, ICs, FETs, fuses, inductors)
    FIXED_PREFIX = ("J", "F", "L")      # connectors (edge / plug rooms), fuse holders, inductors never move; power FETs / large ICs (courtyard >= 30 mm2) neither
    def movable(r):
        c = r["courtyard"]
        return not r["ref"].startswith(FIXED_PREFIX) and (c[2] - c[0]) * (c[3] - c[1]) < 30.0

    def shift(r, dx, dy):
        r["x"] = round(r["x"] + dx, 3); r["y"] = round(r["y"] + dy, 3)
        c = r["courtyard"]; r["courtyard"] = (round(c[0] + dx, 3), round(c[1] + dy, 3), round(c[2] + dx, 3), round(c[3] + dy, 3))
        b = r["body"]; r["body"] = (round(b[0] + dx, 3), round(b[1] + dy, 3), round(b[2] + dx, 3), round(b[3] + dy, 3))

    def in_block(r):
        c, m = r["courtyard"], r["block_box"]
        return c[0] >= m[0] - 1e-6 and c[1] >= m[1] - 1e-6 and c[2] <= m[2] + 1e-6 and c[3] <= m[3] + 1e-6

    fixed_log, unfixed = [], []
    for _round in range(8):
        pairs = []
        for i, a in enumerate(allr):
            for b in allr[i + 1:]:
                ov = overlap(a["courtyard"], b["courtyard"])
                if ov:
                    pairs.append((a, b, ov))
        if not pairs:
            break
        for a, b, ov in pairs:
            if not overlap(a["courtyard"], b["courtyard"]):
                continue
            cand = [r for r in (b, a) if movable(r)]
            cand.sort(key=lambda r: (r["courtyard"][2] - r["courtyard"][0]) * (r["courtyard"][3] - r["courtyard"][1]))
            if _round >= 4:      # second pass: an IC / FET of the pair may move too (never a connector, fuse holder or inductor)
                cand += [r for r in (b, a) if r not in cand and not r["ref"].startswith(FIXED_PREFIX)]
            done = False
            for r in cand:
                o = a if r is b else b
                before = {x[0] for x in overlaps_of(r, allr)}
                was_in = in_block(r)
                base_fail = check_part(r)
                for step in MOVE_STEPS:
                    for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step), (step, step), (step, -step), (-step, step), (-step, -step)):
                        shift(r, dx, dy)
                        after = {x[0] for x in overlaps_of(r, allr)}
                        ok = (o["ref"] not in after and after <= before                 # clears this pair, makes no new one
                              and (in_block(r) or not was_in) and len(check_part(r)) <= len(base_fail))
                        if ok:
                            r["moves"].append([round(dx, 3), round(dy, 3)])
                            fixed_log.append("%s moved (%+.2f, %+.2f) mm in KiCad (%s) to clear %s (overlap was %.2f x %.2f mm)" % (r["ref"], dx, dy, r["block"], o["ref"], ov[0], ov[1]))
                            r["reason"] += " | plan_check: moved (%+.2f, %+.2f) mm (KiCad x, y) inside block %s to clear the courtyard of %s (%.2f x %.2f mm overlap with the KiCad footprint courtyards)" % (dx, dy, r["block"], o["ref"], ov[0], ov[1])
                            done = True
                            break
                        shift(r, -dx, -dy)
                    if done:
                        break
                if done:
                    break
    # ---- hand moves for what the search could not clear inside the box (each checked like an automatic move; may reach past the box edge, reported)
    MANUAL = {
        "R179": ((0.0, -0.10), "Q112's KiCad courtyard (copper-lcsc TO-236AB, 4.0 mm) is 0.07 mm deeper than the floorplan model; 0.10 mm toward the ts2 strip, which has 0.5 mm free"),
        "TP1201": ((0.45, 0.0), "TP1202's schematic footprint TestPoint_2Pads_Pitch5.08mm (courtyard 8.68 mm) is 0.40 mm wider than the room between J1201 and TP1201 in the floorplan; "
                                "0.45 mm toward J401 into the free gap between the Starlink and dock R header groups (0.57 mm left to J401's courtyard)"),
        "TP1205": ((0.45, 0.0), "as TP1201 (same column, same reason)"),
    }
    manual_log = []
    for ref, ((dx, dy), why) in MANUAL.items():
        r = byref[ref]
        before = {x[0] for x in overlaps_of(r, allr)}
        bf = check_part(r)
        shift(r, dx, dy)
        after = {x[0] for x in overlaps_of(r, allr)}
        if after <= before and len(check_part(r)) <= len(bf) and after != before:
            r["moves"].append([dx, dy])
            r["reason"] += " | plan_check hand move (%+.2f, %+.2f) mm (KiCad x, y): %s" % (dx, dy, why)
            manual_log.append("%s moved (%+.2f, %+.2f) mm by hand: clears %s; %s; courtyard inside its block box: %s" % (ref, dx, dy, sorted(before - after), why, in_block(r)))
        else:
            shift(r, -dx, -dy)
            manual_log.append("%s hand move (%+.2f, %+.2f) REFUSED (overlaps before %s, after %s)" % (ref, dx, dy, sorted(before), sorted(after)))
    pairs_left = []
    for i, a in enumerate(allr):
        for b in allr[i + 1:]:
            ov = overlap(a["courtyard"], b["courtyard"])
            if ov:
                pairs_left.append((a["ref"], b["ref"], ov, a["block"], b["block"]))

    # ---- report
    P_("")
    P_("COVERAGE")
    miss = [r["ref"] for r in rows if r.get("missing")]
    plan_refs = [r["ref"] for r in rows if not r.get("missing")]
    fp_refs = list(fpparts)
    P_("  intent refs %d; in the plan %d; missing from the floorplan %d %s; floorplan refs not in the intent %d %s; duplicates in the plan %d" % (
        len(intent), len(plan_refs), len(miss), miss, len([r for r in fp_refs if r not in intent]), [r for r in fp_refs if r not in intent],
        len(plan_refs) - len(set(plan_refs))))
    P_("  DNP parts placed: %d (%s)" % (sum(r["dnp"] for r in allr), ", ".join(sorted(r["ref"] for r in allr if r["dnp"]))))
    nofp = [r["ref"] for r in allr if not r["footprint"]]
    P_("  footprints: from the schematic netlist %s (intent has no footprint field); missing %d; schematic vs footprint audit (state/footprints.json) disagreements %d" % (NETXML, len(nofp), len(fp_mismatch)))
    for m in fp_mismatch:
        P_("    " + m)
    P_("  courtyards from F.CrtYd: %d; from the floorplan model (footprint has no courtyard): %d %s" % (
        sum(r["courtyard_from"].startswith("footprint") for r in allr), sum(not r["courtyard_from"].startswith("footprint") for r in allr),
        [r["ref"] + " " + r["footprint"] for r in allr if not r["courtyard_from"].startswith("footprint")]))
    P_("")
    P_("ORIGIN FIT (footprint pads turned by the plan rotation onto the floorplan pad centres): %d of %d parts within 0.05 mm; %d flagged" % (
        sum(1 for r in allr if r["pad_fit_residual_mm"] is not None and r["pad_fit_residual_mm"] <= 0.05), len(allr), len(fit_bad)))
    for m in fit_bad:
        P_("  " + m)
    P_("  rotations taken from the pad fit (the module's rot field does not give the KiCad rotation for these footprints): %d" % len(rot_fix))
    for m in rot_fix:
        P_("    " + m)
    P_("")
    P_("OUTLINE / KEEP-OUTS (courtyards, KiCad frame; outline with the envelope's 1.0 mm corner cuts)")
    pf = {r["ref"]: check_part(r) for r in allr}
    nout = [r for r, f in pf.items() if any("outline" in x for x in f)]
    P_("  parts with a courtyard outside the outline: %d %s" % (len(nout), nout))
    for r, f in sorted(pf.items()):
        for x in f:
            if "outline" not in x:
                P_("  %s: %s" % (r, x))
    P_("  hard keep-outs: %d posts (7.0 mm circles), %d fiducials (3.0 mm radius), %d wall-port bodies: %s" % (len(holes), len(fids), len(hard_ko), [k["what"] for k in hard_ko]))
    hk = []
    for k in height_ko:
        for r in allr:
            if overlap(r["courtyard"], k["rect"]) and (r["height_mm"] or 0) > k["from_height_mm"] + 1e-6:   # equal = the gap pad's designed contact
                hk.append("%s (%.2f mm) under %s (from %.2f mm)" % (r["ref"], r["height_mm"], k["what"], k["from_height_mm"]))
    P_("  height zones (%d, envelope): parts too tall under them: %d %s" % (len(height_ko), len(hk), hk))
    edge = []
    for r in allr:
        d = min(seg_rect_dist(poly_k[i], poly_k[(i + 1) % len(poly_k)], r["body"]) for i in range(len(poly_k)))
        if d < EDGE_BODY_MIN:
            edge.append("%s %.2f" % (r["ref"], d))
    P_("  body to edge under %.1f mm (19.3; edge connectors meet the edge by design): %d: %s" % (EDGE_BODY_MIN, len(edge), ", ".join(edge)))
    P_("")
    P_("COURTYARD OVERLAPS (same side, KiCad footprint courtyards)")
    P_("  before local moves: %d pairs" % len(pairs0))
    for a, b, ov in pairs0:
        P_("    %s / %s  %.2f x %.2f mm" % (a, b, ov[0], ov[1]))
    P_("  local moves made: %d" % len(fixed_log))
    for m in fixed_log:
        P_("    " + m)
    P_("  hand moves: %d" % len(manual_log))
    for m in manual_log:
        P_("    " + m)
    P_("  remaining: %d pairs" % len(pairs_left))
    for a, b, ov, ba, bb in pairs_left:
        P_("    %s (%s) / %s (%s)  %.2f x %.2f mm" % (a, ba, b, bb, ov[0], ov[1]))
    moved_out = [r["ref"] for r in allr if r["moves"] and not in_block(r)]
    P_("  moved parts whose KiCad courtyard reaches past their block box after the move: %d %s (automatic moves never take a part out of its box, so those reached past it with the KiCad courtyard before the move; R179 / TP1201 / TP1205 are the hand moves above)" % (len(moved_out), moved_out))
    P_("  footprint changed after the floorplan (pad fit residual > 0.05 mm, origin centred on the old pads): %s" % ", ".join(m.split(":")[0] for m in fit_bad))

    # ---- HANDOFF_V18 open items, measured on the plan's own pads
    P_("")
    P_("HANDOFF_V18 OPEN ITEMS (measured on the floorplan pad model; moved parts shifted with their moves)")
    padsK = {}
    for ref, X in fpparts.items():
        mv = byref[ref]["moves"] if ref in byref else []
        sx = sum(m[0] for m in mv); sy = sum(m[1] for m in mv)
        lst = []
        for d in X["q"]["pads"]:
            a, b = to_k(d["r"][0], d["r"][1]), to_k(d["r"][2], d["r"][3])
            lst.append(dict(n=d["n"], net=d["net"], r=(min(a[0], b[0]) + sx, min(a[1], b[1]) + sy, max(a[0], b[0]) + sx, max(a[1], b[1]) + sy)))
        padsK[ref] = lst

    def pad_gap(r1, r2):
        return math.hypot(max(r2[0] - r1[2], 0, r1[0] - r2[2]), max(r2[1] - r1[3], 0, r1[1] - r2[3]))

    def same_net(a, b):
        res = {}
        for p in padsK[a]:
            for q in padsK[b]:
                if p["net"] and p["net"] == q["net"]:
                    g = pad_gap(p["r"], q["r"])
                    k = "%s.%s-%s.%s %s" % (a, p["n"], b, q["n"], p["net"])
                    if p["net"] not in res or g < res[p["net"]][0]:
                        res[p["net"]] = (g, k)
        return res

    d205 = same_net("D205", "Q201")
    P_("  1. D205 to Q201 (handoff M1 / named FAIL 1: GND pad was 8.12 mm from Q201's source; 5.0 mm asked; round 34 split: both pads <= 2.57 mm):")
    for n, (g, k) in sorted(d205.items()):
        P_("     %s: %.2f mm pad edge to pad edge  %s" % (n, g, "MEETS 5.0" if g <= 5.0 else "OVER 5.0"))
    P_("     -> %s" % ("MET by the plan" if d205 and all(g <= 5.0 for g, k in d205.values()) else "NOT MET"))
    P_("  2. Pin clamps D110 / D111 / D112 to U101 (handoff M2: 3.0 mm asked; coordinator ruling 6 mm, PENDING OWNER SIGNATURE):")
    for dref in ("D110", "D111", "D112"):
        s = same_net(dref, "U101")
        if not s:
            P_("     %s: no net shared with U101 in the pad model" % dref); continue
        g, k = min(s.values())
        P_("     %s: %.2f mm (%s)  3.0 mm: %s, 6.0 mm: %s" % (dref, g, k, "MET" if g <= 3.0 else "NOT MET", "MET" if g <= 6.0 else "NOT MET"))
    P_("  3. The 5 open checker V11 rows on V19 (out/V19_D89.75_check.txt, 43 PASS / 5 FAIL), status under this plan:")
    rowtxt = open("out/V19_D89.75_check.txt").read()
    for name in ("corridors", "flow", "shared nets", "delta rules", "part links"):
        m = re.search(r"^%s\s+(PASS|FAIL)\s+(.*)$" % re.escape(name), rowtxt, re.M)
        P_("     %-11s %s in V19. %s" % (name, m.group(1) if m else "?", {
            "corridors": "Routing item (lane lengths of the floorplan's grid router: R_PI_3V3_switch, L_conn_pi_bar, R_CHG_REGN_chgpin, L_switch_adc). Not changed by the plan; routed in KiCad.",
            "flow": "Routing item (Pi feed copper losses 0.88..1.08 W vs 0.78 / 0.91 W budgets, bottom feed pinched by battery header pins). Not changed by the plan; needs a wider / second feed when routing.",
            "shared nets": "Routing item (CHG_VABS, CHG_TS2_LEAD without a drawn lane; critic F8 found 0.1 mm paths). Not changed by the plan.",
            "delta rules": "PLACEMENT item: R112 6.38 / TP109 8.66 / TP108 8.02 mm from U101 pins 12 / 10 / 9 (6.0 mm). The plan keeps the floorplan positions: STILL OPEN (owner: lift the 6 mm limit for test pads or allow bottom-side test pads).",
            "part links": "PLACEMENT item (76 lines: gate drive R132 / R134 / R133, LM74800 DGATE, test pads far from nets, R127 REGN): the plan keeps the floorplan positions: STILL OPEN (owner ruling on M1 gate drive / space decisions M2-M4).",
        }[name]))
    P_("  Other handoff items not closed by the plan: enclosure acceptance (envelope v6 is built for this layout hash: see the header); owner signatures on the scoped D-054 rule and the 6 mm clamp distance; F3 test pads; independent pcb-critic on V19 / the plan.")

    # ---- write the plan
    plan = dict(
        name="Dome A core board placement plan",
        status="GENERATED by scripts/make_placement_plan.py from the approved floorplan (V18 round 37b parts on outline V10 = layout_V19_D89.75.json). "
               "Not yet applied: pcb_place(moves=...) block by block once the schematic is complete and synced (mega prompt 19.2, dome-kicad skill).",
        sources=dict(layout=LAYOUT, layout_sha256=lay_sha, outline=OUTLINE, envelope=ENVELOPE, envelope_sha256=sha(ENVELOPE), intent="state/intent/B*.yaml",
                     footprints=NETXML + " (schematic netlist export; intent has no footprint field), audited against state/footprints.json",
                     footprint_libs=[PRJ_FPLIB, KICAD_FPLIB]),
        transform=dict(from_frame="board frame Xb / Yb (mm), outline_V10.json / board_envelope_v6.json: seen from the part (top) side Xb grows to the LEFT, Yb up",
                       to_frame="KiCad PCB (mm), seen from the top: x right, y down",
                       x="X = %.1f - Xb" % X0, y="Y = %.1f - Yb" % Y0, rotation="KiCad rotation = floorplan part rot + module rot (counter-clockwise, unchanged: the map is a 180 degree turn, no mirror), except parts with origin_from "
                                "'pads, rotation from the pad fit': their module rot field is not KiCad's for that footprint, so the rotation is the one that puts the footprint's pads on the floorplan's pads (residual in pad_fit_residual_mm)",
                       X0=X0, Y0=Y0, inverse="Xb = %.1f - X, Yb = %.1f - Y" % (X0, Y0),
                       tested_on="every outline corner (round trip exact, all KiCad coordinates positive, signed area keeps its sign): out/placement/plan_check.txt"),
        board=dict(layers=4, thickness_mm=1.6, side="parts on F (top) only", corner_radius_mm=EV["board"]["corner_radius"],
                   outline_kicad=[list(p) for p in poly_k], outline_kicad_note="with the envelope's 1.0 mm corner cuts (outline_edges_xb_yb chained); the envelope says R 1.0 at every vertex",
                   outline_sharp_kicad=[list(to_k(*p)) for p in poly_env]),
        mounting_holes=holes, fiducials=fids, keepouts=hard_ko, height_zones=height_ko,
        parts=[dict(ref=r["ref"], x=r["x"], y=r["y"], rot=r["rot"], side=r["side"], block=r["block"], reason=r["reason"], footprint=r["footprint"],
                    dnp=r["dnp"], intent_block=r["intent_block"], module=r["module"], courtyard=list(r["courtyard"]), origin_from=r["origin_from"],
                    pad_fit_residual_mm=r["pad_fit_residual_mm"], moves=r["moves"]) for r in rows if not r.get("missing")],
    )
    json.dump(plan, open(PLAN, "w"), indent=1)
    P_("")
    P_("SUMMARY: %d refs placed (%d intent), %d overlap pairs left (%d before moves), %d parts outside the outline, %d keep-out hits, %d origin-fit flags" % (
        len(plan["parts"]), len(intent), len(pairs_left), len(pairs0), len(nout), sum(1 for f in pf.values() for x in f if "outline" not in x), len(fit_bad)))
    P_("wrote %s (sha256 %s)" % (PLAN, sha(PLAN)))
    os.makedirs(os.path.dirname(CHECK), exist_ok=True)
    open(CHECK, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
