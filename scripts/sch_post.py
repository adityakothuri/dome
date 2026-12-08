#!/usr/bin/env python3
"""Post-process one sheet after its sch_apply: (1) rename split-unit placeholders, (2) tidy long Value texts.

(1) Copper refuses to place a second unit of a reference that already exists (DUPLICATE_REF, even on another sheet),
    so scripts/sch_gen.py places each unit of a split symbol (U101 BQ25756_3U) as REF + 'TMPU' + unit. This renames
    them to REF in the symbol's Reference property and in its instances. KiCad then treats the units on the three
    sheets as one part (checked 5 Dec on a throwaway: one <comp> in the netlist, no missing-unit ERC).
(2) The netlist check needs Value = the intent value (scripts/netlist_diff.py), and some intent values are sentences
    (connectors, TVS rows, load pads). A Value longer than --max characters is hidden and the MPN field shown instead
    (if the part has one), so the drawing stays readable without changing what the netlist carries.
(3) --table state/schematic/SHEET.yaml with a `fields:` block lays the field texts out as a left-justified stack
    (SCHEMATIC_GUIDE 3.4: Reference, Value, MPN, LCSC, Rating visible on every part; 3.7: no overlapping text).
    Copper autoplaces fields and leaves LCSC / Rating hidden; (2) alone puts the MPN where the Value was, which
    overlapped neighbours on sheet 03 (style check OVERLAP). Table block:
      fields:
        R201: {at: [x, y]}                 # first line (Reference) baseline; later lines 2.54 mm below
        R202: {at: [x, y], show: [Reference, Value, MPN, LCSC]}   # optional explicit list
    Default list: Reference, Value (if <= --max chars), MPN (if not the Value text), LCSC or Sourcing (if <= 40
    chars), Rating, Tolerance (if not inside the shown Value). Everything else on the part is hidden.
Plain text edit of a CLOSED file; idempotent. Run after every sch_apply of a sheet:
  .venv/bin/python scripts/sch_post.py PROJECT_DIR SHEET [--rename-json out/tmp/ops_SHEET.json] [--max 32] [--table T]
"""
import argparse
import json
import os
import re

TOP_SYM = re.compile(r"^\t\(symbol\n.*?^\t\)\n", re.M | re.S)


def prop_block(sym, key):
    m = re.search(r'^\t\t\(property "%s" "((?:[^"\\]|\\.)*)"\n.*?^\t\t\)\n' % re.escape(key), sym, re.M | re.S)
    return m


def set_hidden(sym, key, hide):
    m = prop_block(sym, key)
    if not m:
        return sym, False
    blk = m.group(0)
    has = "\t\t\t(hide yes)\n" in blk
    if hide and not has:
        new = re.sub(r"(^\t\t\t\(at [^\n]*\n)", r"\1\t\t\t(hide yes)\n", blk, count=1, flags=re.M)
    elif not hide and has:
        new = blk.replace("\t\t\t(hide yes)\n", "", 1)
    else:
        return sym, False
    return sym[:m.start()] + new + sym[m.end():], True


PITCH = 2.54


def field_layout(sym, spec, maxlen):
    """Stack the chosen fields of one placed symbol at spec['at'], left-justified, horizontal on screen."""
    m = re.search(r"^\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)", sym, re.M)
    rot = int(float(m.group(3))) % 360
    mir = re.search(r"^\t\t\(mirror (\w)\)", sym, re.M)
    ang = 0 if rot in (0, 180) else 90          # stored field angle that reads horizontally on the sheet
    vals = {}
    for k in re.findall(r'^\t\t\(property "([^"]+)"', sym, re.M):
        vals[k] = prop_block(sym, k).group(1)
    show = spec.get("show")
    if not show:
        v = vals.get("Value", "")
        show = ["Reference"]
        if v and len(v) <= maxlen:
            show.append("Value")
        if vals.get("MPN") and vals["MPN"] != v:
            show.append("MPN")
        for k in ("LCSC", "Sourcing"):
            if vals.get(k) and len(vals[k]) <= 40:
                show.append(k)
        for k in ("Rating", "Tolerance"):
            if vals.get(k) and not ("Value" in show and vals[k].replace(" ", "") in v.replace(" ", "")):
                show.append(k)
    # KiCad flips a field's justification when the symbol transform mirrors the text's x direction
    # (rot 90 / rot 180, or a y mirror; found on the sheet 03 render, 8 Dec): ask for 'right' there so the text
    # still reads as left-justified.
    flip = (rot in (90, 180)) != (mir is not None and mir.group(1) == "y")
    just = "right" if flip else "left"
    # optional spec['justify'] == 'right' (8 Dec 2026, sheet 04 r2, critic M1): the stack reads right-justified, so a stack
    # LEFT of its body ends at spec['at'] next to the body and the Reference sits beside it (FIELDDIST)
    if spec.get("justify") == "right":
        just = "left" if flip else "right"
    x0, y0 = spec["at"]
    for k in vals:
        if k not in show and k != "Reference":
            sym, _ = set_hidden(sym, k, True)
    for i, k in enumerate(show):
        b = prop_block(sym, k)
        if not b:
            continue
        blk = b.group(0)
        blk = re.sub(r"^\t\t\t\(at [^\n]*\n", f"\t\t\t(at {x0:g} {round(y0 + i * PITCH, 4):g} {ang})\n", blk, count=1, flags=re.M)
        blk = re.sub(r"^\t\t\t\(effects\n.*?^\t\t\t\)\n",
                     "\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n"
                     f"\t\t\t\t(justify {just})\n\t\t\t)\n", blk, count=1, flags=re.M | re.S)
        blk = blk.replace("\t\t\t(hide yes)\n", "")
        sym = sym[:b.start()] + blk + sym[b.end():]
    sym = sym.replace("\t\t(fields_autoplaced yes)\n", "")
    return sym


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("sheet")
    ap.add_argument("--rename-json")
    ap.add_argument("--max", type=int, default=32)
    ap.add_argument("--table")
    a = ap.parse_args()
    path = os.path.join(a.project, a.sheet if a.sheet.endswith(".kicad_sch") else a.sheet + ".kicad_sch")
    txt = open(path).read()
    rename = json.load(open(a.rename_json)).get("rename", {}) if a.rename_json else {}
    n_ren = 0
    for ph, ref in rename.items():
        k = txt.count(f'"{ph}"')
        txt = txt.replace(f'(property "Reference" "{ph}"', f'(property "Reference" "{ref}"').replace(f'(reference "{ph}")', f'(reference "{ref}")')
        n_ren += k
    left = [ph for ph in rename if f'"{ph}"' in txt]
    flay = {}
    if a.table:
        import yaml
        flay = (yaml.safe_load(open(a.table)) or {}).get("fields") or {}
    n_fl = 0
    out, n_val, last = [], 0, 0
    for m in TOP_SYM.finditer(txt):
        sym = m.group(0)
        v = prop_block(sym, "Value")
        if v and len(v.group(1)) > a.max and prop_block(sym, "MPN"):
            sym, c1 = set_hidden(sym, "Value", True)
            sym, c2 = set_hidden(sym, "MPN", False)
            # show the MPN where the Value text was (the MPN field is created at the symbol origin, on the body)
            vat = re.search(r"^\t\t\t\(at [^\n]*\n", prop_block(sym, "Value").group(0), re.M).group(0)
            mb = prop_block(sym, "MPN")
            sym = sym[:mb.start()] + re.sub(r"^\t\t\t\(at [^\n]*\n", lambda _: vat, mb.group(0), count=1, flags=re.M) + sym[mb.end():]
            n_val += bool(c1 or c2)
        rb = prop_block(sym, "Reference")
        if rb and rb.group(1) in flay:
            sym = field_layout(sym, flay[rb.group(1)], a.max)
            n_fl += 1
        out.append(txt[last:m.start()] + sym)
        last = m.end()
    out.append(txt[last:])
    open(path, "w").write("".join(out))
    print(f"{os.path.basename(path)}: {n_ren} placeholder reference(s) renamed, {n_val} long Value(s) hidden with MPN shown, {n_fl} field stack(s) laid out"
          + (f"; NOT renamed: {left}" if left else ""))
    return 1 if left else 0


if __name__ == "__main__":
    raise SystemExit(main())
