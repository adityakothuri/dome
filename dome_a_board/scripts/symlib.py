"""Load schematic symbols from the KiCad libraries and the project library.

`get("Device:R")` returns a Symbol with the flattened S-expression (ready to embed
in a schematic's lib_symbols) and its pins in library coordinates (y up).
"""
import copy
import os
from pathlib import Path

from sexp import Sym, find, find_all, loads

KICAD_SYM_DIR = Path(os.environ.get(
    "KICAD_SYMBOL_DIR",
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"))
ROOT = Path(__file__).resolve().parent.parent
PROJECT_LIBS = {"dome": ROOT / "lib" / "dome.kicad_sym"}

_cache = {}


def _lib(name):
    if name not in _cache:
        path = PROJECT_LIBS.get(name) or KICAD_SYM_DIR / f"{name}.kicad_sym"
        if not path.exists():
            raise FileNotFoundError(f"symbol library {name} not found at {path}")
        tree = loads(path.read_text())
        _cache[name] = {s[1]: s for s in find_all(tree, "symbol")}
    return _cache[name]


class Pin:
    def __init__(self, number, name, x, y, angle, length, etype, unit, hidden):
        self.number, self.name = number, name
        self.x, self.y, self.angle, self.length = x, y, angle, length
        self.etype, self.unit, self.hidden = etype, unit, hidden

    def __repr__(self):
        return f"Pin({self.number} {self.name} u{self.unit} {self.etype})"


class Symbol:
    def __init__(self, lib_id, sexpr):
        self.lib_id = lib_id
        self.sexpr = sexpr
        self.pins = []
        self.units = set()
        name = lib_id.split(":", 1)[1]
        for sub in find_all(sexpr, "symbol"):
            # sub-symbol names are "<name>_<unit>_<style>"
            unit, style = (int(v) for v in sub[1].rsplit("_", 2)[1:])
            if style > 1:
                continue
            if unit:
                self.units.add(unit)
            for p in find_all(sub, "pin"):
                at = find(p, "at")
                hidden = any(isinstance(c, list) and c[0] == "hide" and c[1] == "yes" for c in p) \
                    or Sym("hide") in p
                self.pins.append(Pin(
                    number=find(p, "number")[1], name=find(p, "name")[1],
                    x=float(at[1]), y=float(at[2]), angle=int(float(at[3])),
                    length=float(find(p, "length")[1]), etype=str(p[1]),
                    unit=unit, hidden=hidden))
        if not self.units:
            self.units = {1}
        self.name = name

    def pins_for_unit(self, unit):
        return [p for p in self.pins if p.unit in (0, unit)]

    def bbox(self, unit):
        """(xmin, ymin, xmax, ymax) in library coords from body graphics and pins."""
        xs, ys = [], []
        for p in self.pins_for_unit(unit):
            xs.append(p.x)
            ys.append(p.y)
        for sub in find_all(self.sexpr, "symbol"):
            u = int(sub[1].rsplit("_", 2)[1])
            if u not in (0, unit):
                continue
            for g in sub:
                if not isinstance(g, list):
                    continue
                for key in ("start", "end", "center"):
                    pt = find(g, key)
                    if pt:
                        xs.append(float(pt[1]))
                        ys.append(float(pt[2]))
                pts = find(g, "pts")
                if pts:
                    for xy in find_all(pts, "xy"):
                        xs.append(float(xy[1]))
                        ys.append(float(xy[2]))
        if not xs:
            return (-2.54, -2.54, 2.54, 2.54)
        return (min(xs), min(ys), max(xs), max(ys))


def get(lib_id):
    lib, name = lib_id.split(":", 1)
    syms = _lib(lib)
    if name not in syms:
        raise KeyError(f"symbol {lib_id} not found")
    s = copy.deepcopy(syms[name])
    ext = find(s, "extends")
    if ext:
        parent = copy.deepcopy(syms[ext[1]])
        pname = ext[1]
        props = {p[1]: p for p in find_all(s, "property")}
        flat = [Sym("symbol"), name]
        for c in parent[2:]:
            if isinstance(c, list) and c[0] == "property":
                flat.append(props.pop(c[1], c))
            elif isinstance(c, list) and c[0] == "symbol":
                c[1] = name + c[1][len(pname):]
                flat.append(c)
            else:
                flat.append(c)
        # child-only properties go before the sub-symbols
        idx = next(i for i, c in enumerate(flat) if isinstance(c, list) and c[0] == "symbol")
        for p in props.values():
            flat.insert(idx, p)
        s = flat
    s[1] = f"{lib}:{name}"
    return Symbol(f"{lib}:{name}", s)
