#!/usr/bin/env python3
"""Generate the Copper sch_apply ops for ONE schematic sheet from the intent, LIBRARY_V8 and a placement table.

Inputs (all read only):
  state/intent/B*.yaml                      refs, pins, nets, values, part, lcsc, dnp, nc
  state/LIBRARY_V8.json                     lib_id, footprint, units, pinmap (intent pin -> symbol pin numbers)
  state/schematic/sheet_assignment.yaml     which refs / units are on this sheet; rails; global nets
  state/schematic/<sheet>.yaml              the placement table (the only hand-made input), see below
Output: JSON {"sheet": "<file>.kicad_sch", "layout": "keep", "ops": [...], "rename": {placeholder: ref}} on stdout or -o.

Placement table:
  parts:                       # every ref (and every unit placement) of the sheet, nothing else
    J201: {at: [25.4, 101.6], rot: 0, mirror: none}
    U101:1: {at: [...], rot: 0}            # unit placements of split symbols are keyed REF:UNIT
  wires:                       # optional: draw these local-net connections as wires instead of labels
    - [R201.2, D202.K]         # intent pin ids; both pins must be on the same LOCAL net
  pwr_flags:                   # optional: rail -> reason (source of the rail on this sheet)
    PV_POS: "rail enters from J201 through F201"
  join_pads:                   # optional: intent pin with several symbol pins -> anchor symbol pin number
    Q201.S: "1"                # its pads are chained by wires; only the anchor pad gets the label / power symbol,
                               # so stacked pins (FET D / S, AAK diode anodes) do not get stacked overlapping symbols
  net_labels:                  # optional: local net drawn wholly by wires -> where its one name label sits on a wire
    PV_NEG: [48.26, 101.6]     # [x, y] or [x, y, rot]; without an entry the label is anchored on the net's first pin
Rules applied (SCHEMATIC_GUIDE 2, 3): explicit at / rot only (layout 'keep'); rails in sheet_assignment `rails` get power
symbols; nets reaching other sheets get global labels; other nets get local labels unless every pin is joined by
`wires`; no_connect only on intent `nc` pins; Value = intent value (intent part when the value is empty); fields LCSC,
MPN, Rating (voltage / power tokens of the value), Tolerance (% token); DNP from the intent. Split units are placed under
a placeholder reference (REF + 'TMPU' + unit) because Copper refuses a second unit of an existing reference; run
scripts/sch_units.py after the apply to rename them (the 'rename' map is in the output).
Run: .venv/bin/python scripts/sch_gen.py 03_pv_input [-o out/tmp/ops_03.json]
"""
import argparse
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kicad_lib as K  # noqa: E402
from intent_lib import load  # noqa: E402

ROOT = K.ROOT
GRID = 1.27


def on_grid(v):
    return abs(v / GRID - round(v / GRID)) < 1e-6


def fields_of(c):
    val = str(c.get("value") or "")
    f = {}
    lc = str(c.get("lcsc") or "")
    if re.match(r"C\d+$", lc):
        f["LCSC"] = lc
    elif lc:
        f["Sourcing"] = lc[:80]      # e.g. HAND-FIT (no JLC listing): no LCSC field, so no fake number reaches the BOM
    if c.get("part"):
        f["MPN"] = str(c["part"])
    # A bound in the value text is a REQUIREMENT, not the part's rating: "working voltage >= 100 V" on R201 (a 200 V part)
    # became Rating '100 V' (critic 2026-12-08 sheet 03 H2). Drop bounds and "(requirement: ...)" before reading ratings;
    # the true rating then comes from the datasheet note, not from this parser.
    val_r = re.sub(r"\(requirement:[^)]*\)", "", val)
    val_r = re.sub(r"(>=|<=|≥|≤|at least|up to)\s*\d+(?:\.\d+)?\s?(?:V|W|A)\b", "", val_r)
    rating = re.findall(r"\b\d+(?:\.\d+)?\s?(?:V|W|A)\b", val_r)
    if rating:
        f["Rating"] = " ".join(dict.fromkeys(rating))
    tol = re.findall(r"\d+(?:\.\d+)?\s?%", val)
    if tol:
        f["Tolerance"] = tol[0].replace(" ", "")
    return f


def gen(sheet, table_path=None):
    comps, nets, nc, seen, errs, _, _ = load()
    if errs:
        raise SystemExit("intent does not load: " + "; ".join(errs[:3]))
    lib = json.load(open(os.path.join(ROOT, "state", "LIBRARY_V8.json")))
    asg = yaml.safe_load(open(os.path.join(ROOT, "state", "schematic", "sheet_assignment.yaml")))
    sh = asg["sheets"][sheet]
    tp = table_path or os.path.join(ROOT, "state", "schematic", sheet + ".yaml")
    tab = yaml.safe_load(open(tp)) or {}
    parts = tab.get("parts") or {}
    split = {u["ref"]: [] for u in sh["units"]}
    for u in sh["units"]:
        split[u["ref"]].append(u["unit"])
    want_keys = [r for r in sh["refs"] if r not in split] + [f"{r}:{u}" for r, us in split.items() for u in us]
    errors = []
    for k in want_keys:
        if k not in parts:
            errors.append(f"placement table has no entry for {k}")
    for k in parts:
        if k not in want_keys:
            errors.append(f"placement table entry {k} is not on this sheet (sheet_assignment.yaml)")
    ops, rename = [], {}
    pinref = {}          # (ref, symbol pin number) -> reference used in this batch

    def symunit(ref):
        return {p["num"]: p["unit"] for p in K.symbol(lib[ref]["lib_id"])["pins"]}

    for k in want_keys:
        ref, _, unit = k.partition(":")
        c, L = comps[ref], lib[ref]
        p = parts.get(k) or {}
        at = p.get("at")
        if not at or len(at) != 2 or not all(on_grid(v) for v in at):
            errors.append(f"{k}: 'at' missing or off the 1.27 mm grid: {at}")
            continue
        op = {"op": "place", "lib_id": L["lib_id"], "footprint": L["footprint"], "at": [round(at[0], 2), round(at[1], 2)],
              "rot": int(p.get("rot", 0)), "value": str(c.get("value") or c.get("part") or ""), "fields": fields_of(c)}
        if p.get("mirror") in ("x", "y"):
            op["mirror"] = p["mirror"]
        if c.get("dnp"):
            op["dnp"] = True
        if unit:
            ph = f"{ref}TMPU{unit}"
            op["ref"], op["unit"] = ph, int(unit)
            rename[ph] = ref
            su = symunit(ref)
            for ip, nums in L["pinmap"].items():
                for n in nums:
                    if su[n] == int(unit):
                        pinref[(ref, n)] = ph
        else:
            op["ref"] = ref
            if L["units"] > 1:
                op["unit"] = "all"
            for ip, nums in L["pinmap"].items():
                for n in nums:
                    pinref[(ref, n)] = ref
        ops.append(op)
    # pins of this sheet, by intent pin
    def all_pads(pin):
        ref, ip = pin.split(".")
        return [f"{pinref[(ref, n)]}.{n}" for n in lib[ref]["pinmap"][ip] if (ref, n) in pinref]

    joined = {}
    for pin, anchor in (tab.get("join_pads") or {}).items():
        pads = all_pads(pin) if pin in seen else []
        nums = [q.split(".")[-1] for q in pads]
        if len(pads) < 2 or str(anchor) not in nums:
            errors.append(f"join_pads {pin}: needs a pin of this sheet with 2+ symbol pins and anchor among {nums}")
            continue
        for a_, b_ in zip(pads, pads[1:]):
            ops.append({"op": "wire", "from": a_, "to": b_})
        joined[pin] = [pads[nums.index(str(anchor))]]

    def sym_pins(pin):
        return joined.get(pin) or all_pads(pin)

    wired = {}
    for a, b in tab.get("wires") or []:
        na, nb = seen.get(a), seen.get(b)
        if na is None or na != nb:
            errors.append(f"wire {a} - {b}: not on one net ({na} / {nb})")
            continue
        if na in sh["rails"] or na in sh["global"]:
            errors.append(f"wire {a} - {b}: net {na} is a rail or global; wires are for local nets only")
            continue
        pa, pb = sym_pins(a), sym_pins(b)
        if not pa or not pb:
            errors.append(f"wire {a} - {b}: pin not on this sheet")
            continue
        ops.append({"op": "wire", "from": pa[0], "to": pb[0]})
        wired.setdefault(na, set()).update({a, b})
    for name in sorted(set(sh["rails"]) | set(sh["global"]) | set(sh["local"])):
        pins = [sp for p in nets[name]["pins"] for sp in sym_pins(p)]
        if not pins:
            continue
        here = [p for p in nets[name]["pins"] if sym_pins(p)]
        if name in sh["rails"]:
            ops.append({"op": "power", "pins": pins, "net": name})
        elif name in sh["global"]:
            ops.append({"op": "connect", "pins": pins, "net": name, "kind": "global"})
        else:
            # a local net whose every pin is reached by a listed wire (and has one pad) needs no label
            # it still needs its NAME (netlist_diff compares names; an unlabelled net is 'Net-(..)' = RENAMED):
            # one local label, on the wire at the table's net_labels point [x, y, rot] or else anchored on its first pin
            if name in wired and set(here) <= wired[name] and all(len(sym_pins(p)) == 1 for p in here):
                nl = (tab.get("net_labels") or {}).get(name)
                if nl:
                    if len(nl) < 2 or not all(on_grid(v) for v in nl[:2]):
                        errors.append(f"net_labels {name}: [x, y(, rot)] on the 1.27 mm grid: {nl}")
                    op = {"op": "label", "net": name, "at": [round(nl[0], 2), round(nl[1], 2)]}
                    if len(nl) > 2:
                        op["rot"] = int(nl[2])
                    ops.append(op)
                else:
                    ops.append({"op": "label", "net": name, "pin": pins[0]})
                continue
            ops.append({"op": "connect", "pins": pins, "net": name})
    for pin, why in nc.items():
        ref = pin.split(".")[0]
        if ref in lib and any((ref, n) in pinref for n in lib[ref]["pinmap"].get(pin.split(".")[1], [])):
            for sp in sym_pins(pin):
                ops.append({"op": "no_connect", "pin": sp})
    due = {r for r, v in (asg.get("pwr_flag_needed") or {}).items() if v["sheet"] == sheet}
    given = set(tab.get("pwr_flags") or {})
    for r in sorted(due - given):
        errors.append(f"pwr_flag {r}: due on this sheet ({asg['pwr_flag_needed'][r]['at']}) but not in the table")
    for rail, why in (tab.get("pwr_flags") or {}).items():
        if rail not in sh["rails"]:
            errors.append(f"pwr_flag {rail}: not a rail on this sheet")
        elif rail not in due and not str(why).startswith("THROWAWAY TEST ONLY"):
            errors.append(f"pwr_flag {rail}: its source sheet is {asg['pwr_flag_needed'].get(rail, {}).get('sheet', 'none (driven by a power_out pin)')}")
        ops.append({"op": "pwr_flag", "net": rail})
    return {"sheet": sheet + ".kicad_sch", "layout": "keep", "ops": ops, "rename": rename}, errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("-o", "--out")
    ap.add_argument("--table")
    a = ap.parse_args()
    res, errors = gen(a.sheet, a.table)
    for e in errors:
        print("ERROR", e, file=sys.stderr)
    txt = json.dumps(res, indent=1)
    if a.out:
        open(a.out, "w").write(txt)
    else:
        print(txt)
    n = {}
    for o in res["ops"]:
        n[o["op"]] = n.get(o["op"], 0) + 1
    print(f"{a.sheet}: {len(res['ops'])} ops {n}; {len(errors)} error(s)", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
