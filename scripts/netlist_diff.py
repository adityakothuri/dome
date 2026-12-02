#!/usr/bin/env python3
"""Pin-for-pin comparison of the intent netlist with a KiCad schematic netlist (ground truth section 6 item 2).

Run: .venv/bin/python scripts/netlist_diff.py INTENT KICAD_NETLIST [--values]
  INTENT         state/intent_netlist.yaml (the built, approved file) or a folder of block files (state/intent)
  KICAD_NETLIST  written by `kicad-cli sch export netlist --format kicadxml -o FILE SCHEMATIC.kicad_sch`
  --values       also compare the value string and the DNP flag of every part (off by default: a schematic value
                 field need not repeat the intent's free text)
Prints, and exits 1 on any of them:
  MISSING part / pin   in the intent, not in the schematic
  EXTRA part / pin     in the schematic, not in the intent
  MOVED pin            on a different net (a net that only changed its name is printed once as RENAMED)
  NC                   a pin the intent leaves unconnected is on a net in the schematic, or the reverse
The diff must be empty. If it is not, fix the schematic; never edit the intent to match (hard rule 3).
Never writes.

Limits (see intent_lib.py): KiCad pad numbers of D G S / A K / P N / B E C parts are matched by pin function, so
several pads with one function count as one pin; net names are compared by their last path segment; power-symbol
nets must carry the intent's net name.
"""
import argparse
import pathlib
import sys

import yaml

from intent_lib import load, load_kicad


def intent_pins(path):
    """Returns (comps, {pin: net or 'NC'}, errors)."""
    p = pathlib.Path(path)
    if p.is_dir():
        comps, nets, nc, seen, errs, _, _ = load(p)
        return comps, dict(seen), errs
    try:
        d = yaml.safe_load(p.read_text())
    except (OSError, yaml.YAMLError) as e:
        return {}, {}, [f"{p} cannot be read: {e}"]
    seen = {pin: name for name, n in (d.get("nets") or {}).items() for pin in n.get("pins", [])}
    seen.update({pin: "NC" for pin in (d.get("nc") or {})})
    return d.get("components") or {}, seen, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("intent")
    ap.add_argument("kicad_netlist")
    ap.add_argument("--values", action="store_true")
    a = ap.parse_args()
    icomps, ipins, errs = intent_pins(a.intent)
    kcomps, _, _, kpins, kerrs, _, _ = load_kicad(a.kicad_netlist)
    for e in errs + kerrs:
        print("ERROR", e)
    if errs or kerrs:
        print("RESULT: FAIL (an input could not be read cleanly)")
        return 1
    out = []
    for ref in sorted(set(icomps) - set(kcomps)):
        out.append(f"MISSING part {ref}: in the intent, not in the schematic")
    for ref in sorted(set(kcomps) - set(icomps)):
        out.append(f"EXTRA part {ref}: in the schematic, not in the intent")
    renamed = {}
    inets, knets = {}, {}
    for p, n in ipins.items():
        inets.setdefault(n, set()).add(p)
    for p, n in kpins.items():
        knets.setdefault(n, set()).add(p)
    for n, ps in inets.items():
        if n != "NC" and n not in knets:
            other = {kpins.get(p) for p in ps}
            if len(other) == 1 and None not in other and knets.get(next(iter(other))) == ps:
                renamed[n] = next(iter(other))
                out.append(f"RENAMED net {n}: the same {len(ps)} pins are on net {renamed[n]} in the schematic")
    for p in sorted(ipins):
        ref = p.split(".")[0]
        if ref not in kcomps:
            continue
        want, got = ipins[p], kpins.get(p)
        if got is None:
            out.append(f"MISSING pin {p}: intent net {want}, no such pin in the schematic")
        elif want == "NC" and got != "NC":
            out.append(f"NC pin {p}: unconnected in the intent, on net {got} in the schematic")
        elif want != "NC" and got == "NC":
            out.append(f"NC pin {p}: on net {want} in the intent, unconnected in the schematic")
        elif want != got and renamed.get(want) != got:
            out.append(f"MOVED pin {p}: intent net {want}, schematic net {got}")
    for p in sorted(set(kpins) - set(ipins)):
        if p.split(".")[0] in icomps:
            out.append(f"EXTRA pin {p}: on net {kpins[p]} in the schematic, not in the intent")
    if a.values:
        for ref in sorted(set(icomps) & set(kcomps)):
            iv, kv = str(icomps[ref].get("value", "") or ""), str(kcomps[ref].get("value", "") or "")
            if iv != kv:
                out.append(f"VALUE {ref}: intent '{iv}', schematic '{kv}'")
            if bool(icomps[ref].get("dnp")) != bool(kcomps[ref].get("dnp")):
                out.append(f"DNP {ref}: intent {'not fitted' if icomps[ref].get('dnp') else 'fitted'}, schematic {'not fitted' if kcomps[ref].get('dnp') else 'fitted'}")
    for line in out:
        print(line)
    kinds = {}
    for line in out:
        kinds[line.split(" ")[0]] = kinds.get(line.split(" ")[0], 0) + 1
    print(f"intent: {len(icomps)} parts, {len(ipins)} pins   schematic: {len(kcomps)} parts, {len(kpins)} pins")
    print(f"differences: {len(out)} {kinds if kinds else ''}")
    print("RESULT:", "DIFFERENT" if out else "IDENTICAL")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
