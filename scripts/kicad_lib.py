#!/usr/bin/env python3
"""Read-only access to KiCad 10 symbol and footprint libraries (project tables + KiCad's standard libraries).

Used by scripts/library_v8.py, scripts/sch_gen.py and scripts/sch_style_check.py. Never writes.

  sexp(text)              -> nested lists of str (atoms; quoted strings unquoted)
  symbol(lib_id)          -> {'pins': [{num, name, type, unit, at:[x,y,rot], length, hidden}], 'props': {...},
                              'units': n, 'power': bool}  (an `extends` chain is resolved)
  footprint(fp_id)        -> {'pads': [{num, type, shape, at:[x,y,(rot)], size:[w,h], drill}], 'props': {...}}
  sym_exists / fp_exists  -> bool
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRJ = os.path.join(ROOT, "kicad", "dome-a-core")
KI = "/Applications/KiCad/KiCad.app/Contents/SharedSupport"

_TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)


def sexp(text):
    stack, cur = [], []
    pos, n = 0, len(text)
    while pos < n:
        m = _TOK.match(text, pos)
        if not m:
            break
        pos = m.end()
        if m.group(1):
            stack.append(cur)
            cur = []
        elif m.group(2):
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif m.group(3) is not None:
            cur.append(m.group(3).replace('\\"', '"').replace("\\\\", "\\"))
        elif m.group(4) is not None:
            cur.append(m.group(4))
    return cur[0] if len(cur) == 1 else cur


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def first(node, key):
    f = find(node, key)
    return f[0] if f else None


def lib_index(prj=PRJ):
    syms, fps = {}, {}
    for f in glob.glob(os.path.join(KI, "symbols", "*.kicad_sym")):
        syms[os.path.basename(f)[:-10]] = f
    for d in glob.glob(os.path.join(KI, "footprints", "*.pretty")):
        fps[os.path.basename(d)[:-7]] = d
    for tbl, dst in (("sym-lib-table", syms), ("fp-lib-table", fps)):
        p = os.path.join(prj, tbl)
        if os.path.exists(p):
            for name, uri in re.findall(r'\(name "([^"]+)"\)\(type "KiCad"\)\(uri "([^"]+)"\)', open(p).read()):
                dst[name] = uri.replace("${KIPRJMOD}", prj)
    return syms, fps


SYMS, FPS = lib_index()
_libcache = {}


def _symlib(lib):
    if lib not in _libcache:
        tree = sexp(open(SYMS[lib]).read())
        _libcache[lib] = {s[1]: s for s in find(tree, "symbol")}
    return _libcache[lib]


def sym_exists(lid):
    lib, name = lid.split(":", 1)
    return lib in SYMS and name in _symlib(lib)


def fp_exists(fid):
    lib, name = fid.split(":", 1)
    return lib in FPS and os.path.exists(os.path.join(FPS[lib], name + ".kicad_mod"))


def _props(node):
    return {p[1]: p[2] for p in find(node, "property") if len(p) > 2}


def symbol(lid):
    lib, name = lid.split(":", 1)
    s = _symlib(lib)[name]
    props = _props(s)
    ext = first(s, "extends")
    base = _symlib(lib)[ext[1]] if ext else s
    if ext:
        bp = _props(base)
        bp.update(props)
        props = bp
    pins, units = [], set()
    for sub in find(base, "symbol"):
        m = re.match(r".*_(\d+)_(\d+)$", sub[1])
        unit = int(m.group(1)) if m else 0
        if unit:
            units.add(unit)
        for p in find(sub, "pin"):
            at = first(p, "at")
            num = first(p, "number")
            nm = first(p, "name")
            ln = first(p, "length")
            pins.append({"num": num[1] if num else "", "name": nm[1] if nm else "", "type": p[1],
                         "unit": unit, "at": [float(x) for x in at[1:4]] if at else [0, 0, 0],
                         "length": float(ln[1]) if ln else 0.0, "hidden": "hide" in p or any(
                             isinstance(c, list) and c[:2] == ["hide", "yes"] for c in p)})
    return {"pins": pins, "props": props, "units": max(units) if units else 1,
            "power": bool(first(base, "power"))}


def footprint(fid):
    lib, name = fid.split(":", 1)
    t = sexp(open(os.path.join(FPS[lib], name + ".kicad_mod")).read())
    pads = []
    for p in find(t, "pad"):
        at = first(p, "at")
        sz = first(p, "size")
        dr = first(p, "drill")
        pads.append({"num": p[1], "type": p[2], "shape": p[3], "at": [float(x) for x in at[1:]] if at else [],
                     "size": [float(x) for x in sz[1:3]] if sz else [], "drill": dr[1:] if dr else None})
    return {"pads": pads, "props": _props(t)}
