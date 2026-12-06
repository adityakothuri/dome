#!/usr/bin/env python3
"""Post-process one sheet after its sch_apply: (1) rename split-unit placeholders, (2) tidy long Value texts.

(1) Copper refuses to place a second unit of a reference that already exists (DUPLICATE_REF, even on another sheet),
    so scripts/sch_gen.py places each unit of a split symbol (U101 BQ25756_3U) as REF + 'TMPU' + unit. This renames
    them to REF in the symbol's Reference property and in its instances. KiCad then treats the units on the three
    sheets as one part (checked 5 Dec on a throwaway: one <comp> in the netlist, no missing-unit ERC).
(2) The netlist check needs Value = the intent value (scripts/netlist_diff.py), and some intent values are sentences
    (connectors, TVS rows, load pads). A Value longer than --max characters is hidden and the MPN field shown instead
    (if the part has one), so the drawing stays readable without changing what the netlist carries.
Plain text edit of a CLOSED file; idempotent. Run after every sch_apply of a sheet:
  .venv/bin/python scripts/sch_post.py PROJECT_DIR SHEET [--rename-json out/tmp/ops_SHEET.json] [--max 32]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("sheet")
    ap.add_argument("--rename-json")
    ap.add_argument("--max", type=int, default=32)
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
        out.append(txt[last:m.start()] + sym)
        last = m.end()
    out.append(txt[last:])
    open(path, "w").write("".join(out))
    print(f"{os.path.basename(path)}: {n_ren} placeholder reference(s) renamed, {n_val} long Value(s) hidden with MPN shown"
          + (f"; NOT renamed: {left}" if left else ""))
    return 1 if left else 0


if __name__ == "__main__":
    raise SystemExit(main())
