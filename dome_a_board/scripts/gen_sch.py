"""Generate the hierarchical KiCad schematic from build/board.json.

Each block file becomes one sheet. Parts are packed in rows in YAML order; every pin
gets a short wire stub and a net label, so the netlist is explicit and the sheet stays
readable. Nets used on more than one sheet (or listed in `global_nets`) get global
labels; the rest get local labels. Unused pins must be listed in `nc` and get a
no-connect flag. Never edit the output; change the YAML and rebuild.
"""
import json
import os
import sys
import uuid
from pathlib import Path

import symlib
from sexp import Sym, dumps, find, find_all, fmt_num

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("DOME_BUILD", ROOT / "build"))
KICAD_OUT = Path(os.environ.get("DOME_KICAD", ROOT / "kicad"))
FP_DIR = Path(os.environ.get("KICAD_FOOTPRINT_DIR",
                             "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"))
GRID = 1.27
STUB = 2.54
PAPERS = [("A4", 297, 210), ("A3", 420, 297), ("A2", 594, 420), ("A1", 841, 594), ("A0", 1189, 841)]
NS = uuid.UUID("5d0f0a6e-8f2b-4c47-9a57-1c1d2a0b0dae")


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(str(p) for p in parts)))


def snap(v):
    return round(round(v / GRID) * GRID, 4)


def S(*items):
    return [Sym(items[0])] + list(items[1:])


def font(size=1.27, hide=False, justify=None):
    eff = S("effects", S("font", S("size", size, size)))
    if justify:
        eff.append(S("justify", *[Sym(j) for j in justify.split()]))
    if hide:
        eff.append(S("hide", Sym("yes")))
    return eff


def prop(name, value, x, y, angle=0, hide=False, justify=None):
    return S("property", name, value, S("at", x, y, angle), font(hide=hide, justify=justify))


class Fail(Exception):
    pass


def pin_net_map(part, sym, unit):
    """Return [(pin, net or None for NC)] for the pins of one unit."""
    pins = part.get("pins", {})
    if isinstance(pins, list):
        pins = {str(i + 1): n for i, n in enumerate(pins)}
    pins = {str(k): v for k, v in pins.items()}
    nc = {str(n) for n in part.get("nc", [])}
    out = []
    for p in sym.pins_for_unit(unit):
        if p.number in pins:
            net = pins[p.number]
        elif p.name and p.name in pins:
            net = pins[p.name]
        elif p.number in nc or (p.name and p.name in nc) or p.etype == "no_connect":
            net = None
        else:
            raise Fail(f"{part['ref']}: pin {p.number} ({p.name}) of {sym.lib_id} has no net "
                       f"and is not in nc")
        out.append((p, net))
    return out


def check_pin_keys(part, sym):
    pins = part.get("pins", {})
    if isinstance(pins, list):
        if len(pins) != len(sym.pins):
            raise Fail(f"{part['ref']}: {len(pins)} nets given, {sym.lib_id} has {len(sym.pins)} pins")
        return
    known = {p.number for p in sym.pins} | {p.name for p in sym.pins}
    for k in list(pins) + [str(n) for n in part.get("nc", [])]:
        if str(k) not in known:
            raise Fail(f"{part['ref']}: pin key {k!r} not on {sym.lib_id}")


def footprint_exists(fp):
    lib, _, name = fp.partition(":")
    if lib == "dome":
        return (ROOT / "lib" / "dome.pretty" / f"{name}.kicad_mod").exists()
    return (FP_DIR / f"{lib}.pretty" / f"{name}.kicad_mod").exists()


def check_part_fields(part):
    ref = part["ref"]
    if ref.startswith("#"):
        return
    if part.get("fp_tbd"):
        return
    fp = part.get("fp", "")
    if not fp or not footprint_exists(fp):
        raise Fail(f"{ref}: footprint {fp!r} not found (or set fp_tbd: true)")
    if not part.get("dnp") and not (part.get("mpn") and part.get("lcsc")):
        raise Fail(f"{ref}: mpn and lcsc are required")


def label_len(net):
    return 2.0 + 1.1 * len(net)


def stub_dir(angle):
    # pin angle is the direction from the connection point toward the body (lib coords)
    return {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[angle]


def layout_items(block, syms):
    """One item per (part, unit) with its size including label room."""
    items = []
    for part in block["parts"]:
        sym = syms[part["sym"]]
        for unit in sorted(sym.units):
            mapping = pin_net_map(part, sym, unit)
            x0, y0, x1, y1 = sym.bbox(unit)
            room = {0: 0.0, 180: 0.0, 90: 0.0, 270: 0.0}
            for p, net in mapping:
                need = STUB + (label_len(net) if net else 1.0)
                room[p.angle] = max(room[p.angle], need)
            left, right = room[0], room[180]
            down, up = room[90], room[270]  # in schematic: 90 pins stub downward
            side_text = right == 0  # no right-side pins: put ref/value to the right
            if side_text:
                right = 2 + 1.0 * max(len(part["ref"]), len(str(part.get("value", ""))))
            w = (x1 - x0) + left + right + 8
            h = (y1 - y0) + up + down + 10  # +text room for ref/value
            items.append(dict(part=part, sym=sym, unit=unit, mapping=mapping,
                              bbox=(x0, y0, x1, y1), left=left, up=up, w=w, h=h,
                              side_text=side_text))
    return items


def pack(items, width):
    x, y, row_h, placed = 15.0, 25.0, 0.0, []
    for it in items:
        if x + it["w"] > width - 15 and x > 15:
            x, y, row_h = 15.0, y + row_h, 0.0
        x0, y0, x1, y1 = it["bbox"]
        # symbol origin: body's left edge after left labels; top edge after up labels
        ox = snap(x + 4 + it["left"] - x0)
        oy = snap(y + 5 + it["up"] + y1)  # lib y up -> schematic y down
        placed.append((it, ox, oy))
        x += it["w"]
        row_h = max(row_h, it["h"])
    return placed, y + row_h + 15


def build_sheet(block, syms, global_nets, root_uuid, project):
    sheet_uuid = uid("sheet", block["sheet"])
    items = layout_items(block, syms)
    for name, w, h in PAPERS:
        placed, used_h = pack(items, w)
        if used_h <= h - 10:
            break
    else:
        raise Fail(f"sheet {block['sheet']} does not fit on A0")
    paper = name
    body = []
    used_lib = {}
    for it, ox, oy in placed:
        part, sym, unit = it["part"], it["sym"], it["unit"]
        used_lib[sym.lib_id] = sym
        ref = part["ref"]
        iid = uid("sym", ref, unit)
        node = S("symbol", S("lib_id", sym.lib_id), S("at", ox, oy, 0), S("unit", unit),
                 S("exclude_from_sim", Sym("no")), S("in_bom", Sym("no" if ref.startswith("#") or part.get("mpn") == "-" else "yes")),
                 S("on_board", Sym("no" if ref.startswith("#") else "yes")),
                 S("dnp", Sym("yes" if part.get("dnp") else "no")), S("uuid", iid))
        x0, y0, x1, y1 = it["bbox"]
        hidden_ref = ref.startswith("#")
        if it["side_text"]:
            rpos = (snap(ox + x1 + 1.5), oy - GRID)
            vpos = (snap(ox + x1 + 1.5), oy + GRID)
        else:
            rpos = (ox + x0, snap(oy - y1 - 3.0))
            vpos = (ox + x0, snap(oy - y0 + 3.0))
        node.append(prop("Reference", ref, *rpos, hide=hidden_ref, justify="left"))
        node.append(prop("Value", str(part.get("value", sym.name)), *vpos, justify="left"))
        node.append(prop("Footprint", part.get("fp", ""), ox, oy, hide=True))
        node.append(prop("Datasheet", part.get("datasheet", "~"), ox, oy, hide=True))
        node.append(prop("Description", part.get("desc", ""), ox, oy, hide=True))
        for key in ("mpn", "lcsc", "mfr", "note"):
            if part.get(key):
                node.append(prop({"mpn": "MPN", "lcsc": "LCSC", "mfr": "Manufacturer",
                                  "note": "Note"}[key], str(part[key]), ox, oy, hide=True))
        for p in sym.pins_for_unit(unit):
            node.append(S("pin", p.number, S("uuid", uid("pin", ref, unit, p.number))))
        node.append(S("instances", S("project", project, S(
            "path", f"/{root_uuid}/{sheet_uuid}", S("reference", ref), S("unit", unit)))))
        body.append(node)
        for p, net in it["mapping"]:
            px, py = round(ox + p.x, 4), round(oy - p.y, 4)
            if net is None:
                body.append(S("no_connect", S("at", px, py), S("uuid", uid("nc", ref, p.number))))
                continue
            dx, dy = stub_dir(p.angle)
            ex, ey = round(px + dx * STUB, 4), round(py + dy * STUB, 4)
            body.append(S("wire", S("pts", S("xy", px, py), S("xy", ex, ey)),
                          S("stroke", S("width", 0), S("type", Sym("default"))),
                          S("uuid", uid("w", ref, p.number))))
            angle = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[(dx, dy)]
            just = "right" if angle in (180, 270) else "left"
            if net in global_nets:
                lab = S("global_label", net, S("shape", Sym("bidirectional")), S("at", ex, ey, angle),
                        S("fields_autoplaced", Sym("yes")), font(justify=just),
                        S("uuid", uid("gl", ref, p.number)),
                        prop("Intersheetrefs", "${INTERSHEET_REFS}", ex, ey, angle, hide=True))
            else:
                lab = S("label", net, S("at", ex, ey, angle), S("fields_autoplaced", Sym("yes")),
                        font(justify=just + " bottom"), S("uuid", uid("l", ref, p.number)))
            body.append(lab)
    head = [Sym("kicad_sch"), S("version", Sym("20250114")), S("generator", "dome_gen_sch"),
            S("generator_version", "9.0"), S("uuid", sheet_uuid), S("paper", paper),
            S("title_block", S("title", block.get("title", block["sheet"])),
              S("company", "Dome A board"), S("comment", 1, "Generated from design/blocks/"
                                               + block["sheet"] + ".yaml - do not edit"),
              *([S("comment", 2, "Reference: " + block["reference"])] if block.get("reference") else []))]
    libs = [Sym("lib_symbols")]
    for lid in sorted(used_lib):
        libs.append(used_lib[lid].sexpr)
    notes = []
    y = 12.0
    for line in block.get("notes", []):
        notes.append(S("text", line, S("exclude_from_sim", Sym("no")), S("at", 15, y, 0),
                       font(justify="left bottom"), S("uuid", uid("txt", block["sheet"], line))))
        y += 3.0
    return head + [libs] + notes + body, paper


def build_root(blocks, root_uuid, project):
    node = [Sym("kicad_sch"), S("version", Sym("20250114")), S("generator", "dome_gen_sch"),
            S("generator_version", "9.0"), S("uuid", root_uuid), S("paper", "A4"),
            S("title_block", S("title", "Dome A board"), S("comment", 1, "Generated - do not edit")),
            [Sym("lib_symbols")]]
    for i, b in enumerate(blocks):
        x, y = 20 + (i % 3) * 90, 30 + (i // 3) * 45
        su = uid("sheet", b["sheet"])
        node.append(S("sheet", S("at", x, y), S("size", 70, 25), S("exclude_from_sim", Sym("no")),
                      S("in_bom", Sym("yes")), S("on_board", Sym("yes")), S("dnp", Sym("no")),
                      S("fields_autoplaced", Sym("yes")),
                      S("stroke", S("width", 0.1524), S("type", Sym("solid"))),
                      S("fill", S("color", 0, 0, 0, 0.0)), S("uuid", su),
                      prop("Sheetname", b.get("title", b["sheet"]), x, y - 0.7, justify="left bottom"),
                      prop("Sheetfile", b["sheet"] + ".kicad_sch", x, y + 25.6, justify="left top"),
                      S("instances", S("project", project, S("path", f"/{root_uuid}", S("page", str(i + 2)))))))
    node.append(S("sheet_instances", S("path", "/", S("page", "1"))))
    return node


def main():
    data = json.loads((BUILD / "board.json").read_text())
    project = data["project"]
    only = set(sys.argv[1:])
    blocks = [b for b in data["blocks"] if not only or b["sheet"] in only]
    syms = {}
    refs = set()
    net_sheets = {}
    for b in blocks:
        for part in b["parts"]:
            if part["ref"] in refs:
                raise Fail(f"duplicate reference {part['ref']}")
            refs.add(part["ref"])
            if part["sym"] not in syms:
                syms[part["sym"]] = symlib.get(part["sym"])
            check_pin_keys(part, syms[part["sym"]])
            check_part_fields(part)
            pins = part.get("pins", {})
            for net in (pins.values() if isinstance(pins, dict) else pins):
                net_sheets.setdefault(net, set()).add(b["sheet"])
    global_nets = set(data.get("global_nets", {})) | {n for n, s in net_sheets.items() if len(s) > 1}
    out = KICAD_OUT
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.kicad_sch"):
        old.unlink()
    root_uuid = uid("root", project)
    for b in blocks:
        tree, paper = build_sheet(b, syms, global_nets, root_uuid, project)
        (out / f"{b['sheet']}.kicad_sch").write_text(dumps(tree) + "\n")
        print(f"  sheet {b['sheet']}: {len(b['parts'])} parts, {paper}")
    (out / f"{project}.kicad_sch").write_text(dumps(build_root(blocks, root_uuid, project)) + "\n")
    pro = out / f"{project}.kicad_pro"
    pro.write_text(json.dumps({"meta": {"filename": f"{project}.kicad_pro", "version": 3},
                               "sheets": [[root_uuid, "Root"]] + [[uid("sheet", b["sheet"]), b["sheet"]] for b in blocks]},
                              indent=2) + "\n")
    (out / "sym-lib-table").write_text(
        '(sym_lib_table\n\t(version 7)\n\t(lib (name "dome")(type "KiCad")'
        '(uri "${KIPRJMOD}/../lib/dome.kicad_sym")(options "")(descr "Dome project symbols"))\n)\n')
    (out / "fp-lib-table").write_text(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "dome")(type "KiCad")'
        '(uri "${KIPRJMOD}/../lib/dome.pretty")(options "")(descr "Dome project footprints"))\n)\n')
    # net summary for checks and docs
    nets = {}
    for b in blocks:
        for part in b["parts"]:
            sym = syms[part["sym"]]
            for unit in sorted(sym.units):
                for p, net in pin_net_map(part, sym, unit):
                    if net:
                        nets.setdefault(net, []).append(f"{part['ref']}.{p.number}")
    (BUILD / "nets.json").write_text(json.dumps(nets, indent=1, sort_keys=True))
    single = sorted(n for n, m in nets.items() if len(m) == 1)
    if single:
        print("  WARNING single-pin nets:", ", ".join(single))


if __name__ == "__main__":
    try:
        main()
    except Fail as e:
        sys.exit(f"gen_sch: {e}")
