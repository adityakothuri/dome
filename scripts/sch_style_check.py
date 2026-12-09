#!/usr/bin/env python3
"""Schematic style checker (mega prompt 18.2 / 20.4; SCHEMATIC_GUIDE 3 and 4). Reads .kicad_sch files, never writes.

Per sheet it counts and lists:
  OFFGRID     symbol, wire end, label, junction or no-connect not on the 1.27 mm grid
  LONGWIRE    a wire run longer than 1/3 of the paper width (A3: 140 mm)
  CROSSING    a wire crossed by more than 2 other wires (a crossing = interior intersection with no junction)
  FOURWAY     a point where 4 or more wire ends / pins meet (project ERC ignores four_way_junction: this check owns it)
  THROUGH     a wire passing through the body of a symbol it does not end on
  OVERLAP     two visible texts (fields, labels, notes) whose estimated boxes overlap
  OFFPAGE     a visible text or symbol outside the drawing frame
  FIELDS      a part without Value, or without MPN / LCSC (or Sourcing) where the intent has them, or DNP mismatch
  FIELDDIST   a part's visible field stack more than 5.08 mm from its own body, or its Reference farther than 15.24 mm
              from its body or nearer to another part's body (critic 2026-12-08 r2 M5: F201 / D205 stacks read as
              labels of J201 / TP202 and the checker passed them)
  NCNOTE      a no-connect flag with no text note on the sheet naming 'REF.PIN' or 'REF pin PIN'
  SYMTEXT     inside a placed symbol's own graphics (library coordinates, its unit only): a library text item within
              0.25 mm of a visible pin name, or visible pin names on a symbol with 2 pins or fewer (critic 2026-12-08
              sheet 04 r1 L3: U101 unit A label 'A input sense' touching the VAC pin names, and C_Polarized_PN
              printing P / N inside all 8 polymers; OVERLAP looked only at sheet-level texts and missed both)
Text sizes are estimated (0.9 x font height per character): OVERLAP / OFFPAGE are heuristics, so read the render too.
Run: .venv/bin/python scripts/sch_style_check.py SHEET.kicad_sch [...] [--json out.json]   exit 1 if any count > 0
"""
import argparse
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_lib import find, first, sexp  # noqa: E402

GRID = 1.27
PAPER = {"A4": (297, 210), "A3": (420, 297), "A2": (594, 420)}
FRAME = 10.0   # KiCad default page border margin, mm
CHAR_W = 0.9   # stroke-font advance per character / size (sheet 03 render, 8 Dec; was 0.6, which missed overlaps)


def og(v):
    return abs(v / GRID - round(v / GRID)) > 1e-3


def xf(px, py, sx, sy, rot, mirror):
    """Library coords (y up) -> sheet coords (y down) for a symbol at (sx, sy), rot deg, mirror x|y.
    KiCad applies the mirror AFTER the rotation (sheet 10, 9 Dec 2026: Q108 at rot 90 + mirror x has its S pins at
    (144.78, 55.88) in kicad-cli ERC; mirroring first gave (134.62, 50.8)). Same result as before for rot 0 / 180."""
    y = -py
    x = px
    r = math.radians(-rot)   # KiCad symbol rotation is counter-clockwise on screen
    c, s = round(math.cos(r)), round(math.sin(r))
    X, Y = x * c - y * s, x * s + y * c
    if mirror == "x":
        Y = -Y
    elif mirror == "y":
        X = -X
    return sx + X, sy + Y


def lib_geom(libsym, unit=None):
    """Body box (x0,y0,x1,y1 in lib coords) and pins [(x, y, len, angle)] of an embedded lib symbol.
    unit: the placed unit; only sub-symbols NAME_<unit>_<style> and the common NAME_0_<style> count. Before 8 Dec 2026
    every unit was merged, so a split part (U101 BQ25756_3U unit A on sheet 04) got the box of its biggest unit and a
    note above the drawn unit read as an OVERLAP with a body that is not there (sheet 04 round 1)."""
    xs, ys, pins = [], [], []
    for sub in find(libsym, "symbol"):
        m = re.search(r"_(\d+)_(\d+)$", str(sub[1]))
        if unit is not None and m and int(m.group(1)) not in (0, unit):
            continue
        for g in find(sub, "rectangle"):
            for k in ("start", "end"):
                p = first(g, k)
                xs.append(float(p[1]))
                ys.append(float(p[2]))
        for g in find(sub, "polyline"):
            for p in find(first(g, "pts") or [], "xy"):
                xs.append(float(p[1]))
                ys.append(float(p[2]))
        for g in find(sub, "circle"):
            c = first(g, "center")
            r = float(first(g, "radius")[1])
            xs += [float(c[1]) - r, float(c[1]) + r]
            ys += [float(c[2]) - r, float(c[2]) + r]
        for p in find(sub, "pin"):
            at = first(p, "at")
            ln = first(p, "length")
            pins.append((float(at[1]), float(at[2]), float(ln[1]) if ln else 0.0, float(at[3]) if len(at) > 3 else 0.0))
    box = (min(xs), min(ys), max(xs), max(ys)) if xs else None
    return box, pins


def lib_symtext(libsym, unit=None):
    """SYMTEXT findings inside one embedded lib symbol (library coordinates; y up, but only relative boxes matter)."""
    out = []
    pn = first(libsym, "pin_names") or []
    hidden = bool(first(pn, "hide")) and (first(pn, "hide")[1:2] in (["yes"], [])) or "hide" in pn
    off = float((first(pn, "offset") or [0, 0.508])[1])
    texts, names, npins = [], [], 0
    for sub in find(libsym, "symbol"):
        m = re.search(r"_(\d+)_(\d+)$", str(sub[1]))
        if unit is not None and m and int(m.group(1)) not in (0, unit):
            continue
        for tx in find(sub, "text"):
            at = first(tx, "at")
            size = float((first(first(first(tx, "effects") or [], "font") or [], "size") or [0, 1.27])[1])
            r = float(at[3]) if len(at) > 3 else 0.0
            texts.append((tx[1], text_box(float(at[1]), float(at[2]), tx[1], size, 90 if r % 180 else 0, [])))
        for p in find(sub, "pin"):
            npins += 1
            nm = first(p, "name")
            if not nm or nm[1] in ("", "~"):
                continue
            nh = first(first(nm, "effects") or [], "hide")
            if nh and nh[1:2] == ["yes"]:
                continue
            at = first(p, "at")
            x, y, a = float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0
            ln = float((first(p, "length") or [0, 0])[1])
            size = float((first(first(first(nm, "effects") or [], "font") or [], "size") or [0, 1.27])[1])
            d = ln + off
            if a == 0:
                b = text_box(x + d, y, nm[1], size, 0, ["left"])
            elif a == 180:
                b = text_box(x - d, y, nm[1], size, 0, ["right"])
            elif a == 90:
                b = text_box(x, y + d, nm[1], size, 90, ["left"])
            else:
                b = text_box(x, y - d, nm[1], size, 90, ["right"])
            names.append((nm[1], b))
    if hidden or off <= 0:
        return out
    if names and npins <= 2:
        out.append(f"visible pin names {[n for n, _ in names]} on a {npins}-pin symbol")
    for t_, tb in texts:
        for n_, nb in names:
            if overlap(tb, nb, pad=-0.25):
                out.append(f"text '{t_}' within 0.25 mm of pin name '{n_}'")
    return out


def text_box(x, y, txt, size, rot, justify):
    # KiCad's stroke font advances about 0.9 x size per character (measured on the sheet 03 render, 8 Dec: 14 chars
    # at 1.27 mm = 16 mm); 0.6 missed real overlaps. Height 1.2 x size covers ascenders / descenders.
    w, h = max(len(txt), 1) * size * CHAR_W, size * 1.2
    if rot in (90, 270):
        w, h = h, w
    if "left" in justify:
        x0 = x if rot not in (90, 270) else x - w / 2
    elif "right" in justify:
        x0 = x - w if rot not in (90, 270) else x - w / 2
    else:
        x0 = x - w / 2
    if rot in (90, 270):
        y0 = y - h if "left" in justify else (y if "right" in justify else y - h / 2)
    else:
        y0 = y - h / 2
    return (x0, y0, x0 + w, y0 + h)


def overlap(a, b, pad=0.1):
    return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


def visible_prop(p):
    eff = first(p, "effects")
    hid = first(p, "hide") or (eff and first(eff, "hide"))
    return not (hid and hid[1:2] == ["yes"]) and p[2] != ""


def prop_text(p):
    at = first(p, "at")
    eff = first(p, "effects") or []
    font = first(eff, "font") or []
    size = float((first(font, "size") or [0, 1.27])[1])
    just = first(eff, "justify") or []
    return float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, size, just[1:]


def load_intent():
    try:
        from intent_lib import load
        comps, *_ = load()
        return comps
    except Exception:
        return {}


def check(path, intent):
    t = sexp(open(path).read())
    paper = (first(t, "paper") or ["paper", "A3"])[1]
    W, H = PAPER.get(paper, (420, 297))
    libs = {s[1]: s for s in find(first(t, "lib_symbols") or [], "symbol")}
    f = {k: [] for k in ("OFFGRID", "LONGWIRE", "CROSSING", "FOURWAY", "THROUGH", "OVERLAP", "OFFPAGE", "FIELDS", "FIELDDIST", "NCNOTE", "SYMTEXT")}
    texts, bodies, pin_pts = [], [], []
    stacks = {}   # ref -> {"ref": box of the Reference, "all": [boxes of visible fields]}
    sheet_refs = {}
    value_shown = set()
    for s in find(t, "symbol"):
        lid = first(s, "lib_id")[1]
        at = first(s, "at")
        sx, sy, rot = float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0
        mir = (first(s, "mirror") or [None, None])[1]
        props = {p[1]: p for p in find(s, "property")}
        ref = props.get("Reference", [0, 0, "?"])[2]
        power = ref.startswith("#")
        if og(sx) or og(sy):
            f["OFFGRID"].append(f"symbol {ref} at ({sx}, {sy})")
        un = first(s, "unit")
        box, pins = lib_geom(libs.get(lid, []), int(un[1]) if un else None)
        if not power and lid in libs:
            for m_ in lib_symtext(libs[lid], int(un[1]) if un else None):
                f["SYMTEXT"].append(f"{ref} ({lid}): {m_}")
        if box:
            c = [xf(x, y, sx, sy, rot, mir) for x, y in ((box[0], box[1]), (box[2], box[3]))]
            bb = (min(c[0][0], c[1][0]), min(c[0][1], c[1][1]), max(c[0][0], c[1][0]), max(c[0][1], c[1][1]))
            if not power:
                bodies.append((ref, bb))
                texts.append((f"body {ref}", bb, "body"))
        for px, py, ln, ang in pins:
            pin_pts.append((round(xf(px, py, sx, sy, rot, mir)[0], 3), round(xf(px, py, sx, sy, rot, mir)[1], 3), ref))
        for k, p in props.items():
            if visible_prop(p):
                x, y, r, size, just = prop_text(p)
                txt = p[2]
                # KiCad draws a symbol field at (stored angle + symbol rotation) and mirrors its justification with
                # the symbol transform (rot 90 / 180, or a y mirror; seen on the sheet 03 render, 8 Dec). Using the
                # stored angle alone turned every field of a rot 90 / 270 part vertical here (false OVERLAPs).
                eff_r = (r + rot) % 180 and 90 or 0
                if (int(rot) % 360 in (90, 180)) != (mir == "y"):
                    just = ["right" if j == "left" else "left" if j == "right" else j for j in just]
                tb = text_box(x, y, txt, size, eff_r, just)
                texts.append((f"{k} of {ref}", tb, "text"))
                if not power:
                    st = stacks.setdefault(ref, {"ref": None, "all": []})
                    st["all"].append(tb)
                    if k == "Reference":
                        st["ref"] = tb
        if not power:
            sheet_refs[ref] = (props, s)
            val_ = props.get("Value", [0, 0, ""])[2]
            if (("Value" in props and visible_prop(props["Value"])) or any(k in props and visible_prop(props[k]) for k in ("Spec", "Spec2"))
                    or ("MPN" in props and visible_prop(props["MPN"]) and props["MPN"][2] == val_)):
                value_shown.add(ref)   # any unit of a split symbol may carry it
    # field stacks beside their own body (FIELDDIST)
    def gap(a, b):
        dx = max(a[0] - b[2], b[0] - a[2], 0.0)
        dy = max(a[1] - b[3], b[1] - a[3], 0.0)
        return math.hypot(dx, dy)
    own = dict(bodies)
    for ref, st in stacks.items():
        if ref not in own or not st["all"]:
            continue
        u = (min(b[0] for b in st["all"]), min(b[1] for b in st["all"]), max(b[2] for b in st["all"]), max(b[3] for b in st["all"]))
        g = gap(u, own[ref])
        if g > 5.08:
            f["FIELDDIST"].append(f"{ref}: field stack {g:.1f} mm from its body (> 5.08)")
        if st["ref"]:
            gr = gap(st["ref"], own[ref])
            if gr > 15.24:
                f["FIELDDIST"].append(f"{ref}: Reference {gr:.1f} mm from its body (> 15.24)")
            near = [(gap(st["ref"], bb), r) for r, bb in bodies if r != ref]
            if near and min(near)[0] < gr:
                f["FIELDDIST"].append(f"{ref}: Reference nearer to {min(near)[1]} ({min(near)[0]:.1f} mm) than to its own body ({gr:.1f} mm)")
    # fields against the intent
    for ref, (props, s) in sheet_refs.items():
        val = props.get("Value", [0, 0, ""])[2]
        c = intent.get(ref)
        if not val:
            f["FIELDS"].append(f"{ref}: empty Value")
        # critic 2026-12-08 sheet 10 r1 M4 (seeded: a hidden Value on R164 still gave FIELDS 0): the value must be
        # readable on the drawing. A hidden Value (sch_post hides sentence-long ones) needs a visible short Spec / Spec2,
        # or a visible MPN equal to the Value (an IC whose value is its part number).
        elif ref not in value_shown:
            f["FIELDS"].append(f"{ref}: Value hidden and no visible Spec field: the value is not on the drawing")
        if c:
            if c.get("part") and not props.get("MPN", [0, 0, ""])[2]:
                f["FIELDS"].append(f"{ref}: no MPN field (intent part {c['part']})")
            lc = str(c.get("lcsc") or "")
            if re.match(r"C\d+$", lc) and props.get("LCSC", [0, 0, ""])[2] != lc:
                f["FIELDS"].append(f"{ref}: LCSC field '{props.get('LCSC', [0, 0, ''])[2]}' != intent {lc}")
            elif lc and not re.match(r"C\d+$", lc) and not props.get("Sourcing"):
                f["FIELDS"].append(f"{ref}: no LCSC and no Sourcing field (intent: {lc[:40]})")
            dnp = (first(s, "dnp") or [0, "no"])[1] == "yes"
            if dnp != bool(c.get("dnp")):
                f["FIELDS"].append(f"{ref}: DNP {dnp} in the drawing, {bool(c.get('dnp'))} in the intent")
    # wires
    wires = []
    for w in find(t, "wire"):
        pts = [(float(p[1]), float(p[2])) for p in find(first(w, "pts"), "xy")]
        for a, b in zip(pts, pts[1:]):
            wires.append((a, b))
            for x, y in (a, b):
                if og(x) or og(y):
                    f["OFFGRID"].append(f"wire end ({x}, {y})")
    junctions = {(round(float(first(j, 'at')[1]), 3), round(float(first(j, 'at')[2]), 3)) for j in find(t, "junction")}
    # runs: merge collinear touching segments for the length rule
    for (a, b) in wires:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > W / 3:
            f["LONGWIRE"].append(f"wire ({a[0]}, {a[1]}) - ({b[0]}, {b[1]}) {L:.1f} mm > {W / 3:.0f}")
    for i, (a, b) in enumerate(wires):
        n = 0
        for j, (c, d) in enumerate(wires):
            if i == j:
                continue
            if a[0] == b[0] and c[1] == d[1]:          # vertical i, horizontal j
                x, y = a[0], c[1]
                if min(a[1], b[1]) < y < max(a[1], b[1]) and min(c[0], d[0]) < x < max(c[0], d[0]) and (round(x, 3), round(y, 3)) not in junctions:
                    n += 1
            elif a[1] == b[1] and c[0] == d[0]:
                x, y = c[0], a[1]
                if min(a[0], b[0]) < x < max(a[0], b[0]) and min(c[1], d[1]) < y < max(c[1], d[1]) and (round(x, 3), round(y, 3)) not in junctions:
                    n += 1
        if n > 2:
            f["CROSSING"].append(f"wire ({a[0]}, {a[1]}) - ({b[0]}, {b[1]}) crosses {n} wires")
    ends = {}
    for a, b in wires:
        for p in (a, b):
            k = (round(p[0], 3), round(p[1], 3))
            ends[k] = ends.get(k, 0) + 1
    # stacked pins of ONE symbol (FET 1-3 S / 5-8 D on a discrete glyph) are one connection, not three or four
    # (sheet 03 round 2, 8 Dec: Q201 on the discrete glyph gave false FOURWAYs at its drain and source)
    for x, y, ref in sorted(set(pin_pts)):
        if (x, y) in ends:
            ends[(x, y)] += 1
    for k, n in ends.items():
        if n >= 4:
            f["FOURWAY"].append(f"{n} connections at ({k[0]}, {k[1]})")
    for a, b in wires:
        for ref, bb in bodies:
            ins = bb[0] + 0.3, bb[1] + 0.3, bb[2] - 0.3, bb[3] - 0.3
            if ins[0] >= ins[2] or ins[1] >= ins[3]:
                continue
            if a[1] == b[1] and ins[1] < a[1] < ins[3] and min(a[0], b[0]) < ins[2] and max(a[0], b[0]) > ins[0]:
                f["THROUGH"].append(f"wire y={a[1]} through {ref}")
            elif a[0] == b[0] and ins[0] < a[0] < ins[2] and min(a[1], b[1]) < ins[3] and max(a[1], b[1]) > ins[1]:
                f["THROUGH"].append(f"wire x={a[0]} through {ref}")
    # labels and notes
    for kind in ("label", "global_label", "hierarchical_label"):
        for l in find(t, kind):
            at = first(l, "at")
            x, y = float(at[1]), float(at[2])
            if og(x) or og(y):
                f["OFFGRID"].append(f"{kind} {l[1]} at ({x}, {y})")
            eff = first(l, "effects") or []
            size = float((first(first(eff, "font") or [], "size") or [0, 1.27])[1])
            r = float(at[3]) if len(at) > 3 else 0
            w = (len(l[1]) + (2 if kind != "label" else 0)) * size * CHAR_W
            box = (x, y - size, x + w, y) if r == 0 else (x - w, y - size, x, y) if r == 180 else \
                  (x - size, y - w, x, y) if r == 90 else (x - size, y, x, y + w)
            texts.append((f"{kind} {l[1]}", box, "text"))
    notes = []
    for tx in find(t, "text"):
        notes.append(tx[1])
        at = first(tx, "at")
        size = float((first(first(first(tx, "effects") or [], "font") or [], "size") or [0, 1.27])[1])
        # 8 Dec 2026 (sheet 04 r3, multi-line notes): the file stores a line break as the two characters '\n', which
        # kicad_lib.sexp keeps as they are; splitting only on a real newline made every multi-line note one 1000 mm line.
        lines = tx[1].replace("\\n", "\n").split("\n")
        x, y = float(at[1]), float(at[2])
        # Vertical extent by the text's justify (8 Dec 2026, same round): KiCad draws a 'bottom' block with its LAST
        # line's baseline on the anchor and a 'top' block hanging from it; only an unjustified text is centred. The old
        # model centred every block, so a bottom-justified multi-line note was checked half a block too low.
        just = (first(first(tx, "effects") or [], "justify") or [])[1:]
        pitch = size * 1.6
        hb = size * 1.2 + pitch * (len(lines) - 1)
        if len(lines) > 1 and "bottom" in just:
            y0, y1 = y - hb + size * 0.25, y + size * 0.25
        elif len(lines) > 1 and "top" in just:
            y0, y1 = y, y + hb
        else:
            y0, y1 = y - hb / 2, y + hb / 2
        texts.append((f"note '{lines[0][:20]}'", (x, y0, x + max(len(s) for s in lines) * size * CHAR_W, y1), "text"))
    for nc in find(t, "no_connect"):
        at = first(nc, "at")
        x, y = float(at[1]), float(at[2])
        if og(x) or og(y):
            f["OFFGRID"].append(f"no_connect at ({x}, {y})")
        owner = [ref for px, py, ref in pin_pts if abs(px - x) < 0.01 and abs(py - y) < 0.01]
        ref = owner[0] if owner else "?"
        if not any(re.search(r"\b%s(\.| pin )" % re.escape(ref), n) for n in notes):
            f["NCNOTE"].append(f"no-connect at ({x}, {y}) on {ref}: no note naming '{ref}.PIN'")
    for j in find(t, "junction"):
        at = first(j, "at")
        if og(float(at[1])) or og(float(at[2])):
            f["OFFGRID"].append(f"junction at ({at[1]}, {at[2]})")
    # overlaps (text-text and text-foreign-body) and off-page
    for i in range(len(texts)):
        n1, b1, k1 = texts[i]
        if k1 == "text" and (b1[0] < FRAME or b1[1] < FRAME or b1[2] > W - FRAME or b1[3] > H - FRAME):
            f["OFFPAGE"].append(f"{n1} box ({b1[0]:.1f}, {b1[1]:.1f}, {b1[2]:.1f}, {b1[3]:.1f})")
        for j in range(i + 1, len(texts)):
            n2, b2, k2 = texts[j]
            if k1 == "body" and k2 == "body":
                if overlap(b1, b2):
                    f["OVERLAP"].append(f"{n1} / {n2}")
                continue
            if "body" in (k1, k2):
                body = n1 if k1 == "body" else n2
                other = n2 if k1 == "body" else n1
                if other.endswith(" " + body.split(" ", 1)[1]):   # a part's own fields sit on its own body
                    continue
            if overlap(b1, b2):
                f["OVERLAP"].append(f"{n1} / {n2}")
    return {k: v for k, v in f.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheets", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--limit", type=int, default=8)
    a = ap.parse_args()
    intent = load_intent()
    res, total = {}, 0
    for p in a.sheets:
        r = check(p, intent)
        res[os.path.basename(p)] = r
        n = sum(len(v) for v in r.values())
        total += n
        print(f"{os.path.basename(p)}: " + ", ".join(f"{k} {len(v)}" for k, v in r.items()))
        for k, v in r.items():
            for line in v[:a.limit]:
                print(f"  {k} {line}")
            if len(v) > a.limit:
                print(f"  {k} ... {len(v) - a.limit} more")
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    print(f"RESULT: {'PASS' if total == 0 else 'FAIL'} ({total} findings)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
