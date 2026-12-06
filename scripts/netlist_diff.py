#!/usr/bin/env python3
"""Pin-for-pin comparison of the intent netlist with a KiCad schematic netlist (ground truth section 6 item 2).

Run: .venv/bin/python scripts/netlist_diff.py INTENT KICAD_NETLIST [--brief] [--allow-unchecked-pads]
  INTENT         state/intent_netlist.yaml (the built, approved file) or a folder of block files (state/intent)
  KICAD_NETLIST  written by `kicad-cli sch export netlist --format kicadxml -o FILE SCHEMATIC.kicad_sch`
  --brief        shorter output only: the 'pad order NOT CHECKED' lines are folded into one line. It hides no
                 difference and changes no count and no exit code.
  --allow-unchecked-pads
                 exit 0 when the ONLY thing left is parts whose pad order could not be checked here (they are
                 still printed). Use it only where the footprint audit (ground truth 20.2) is on file.
  --refs SPEC    compare only these refs (comma list, or a sheet name of state/schematic/sheet_assignment.yaml):
                 for per-sheet checks during capture. Nets are still compared by name, pin by pin.
  --values       accepted and ignored: values and the fitted state are ALWAYS compared (critic 2026-12-02
                 fallbacks H3; they used to be behind this switch).
Prints, and exits 1 on any of them:
  MISSING part / pin   in the intent, not in the schematic
  EXTRA part / pin     in the schematic, not in the intent
  MOVED pin            on a different net (a net that only changed its name is printed once as RENAMED)
  NC                   a pin the intent leaves unconnected is on a net in the schematic, or the reverse
  DNP                  fitted in one and not fitted in the other (always compared: whether a part is fitted is
                       electrical)
  VALUE                the value strings differ after white space is normalised (always compared: the schematic
                       value field must carry the intent's value, rating and tolerance; ground truth 18.2)
  PAD                  a function-named part (A K / D G S / P N / B E C) whose block-file note gives the datasheet
                       pad numbers has another function on one of those pads in the schematic symbol
  UNCHECKED pads       a function-named part whose block-file note gives NO pad numbers: one line per part,
                       'pad order NOT CHECKED here: footprint audit (ground truth 20.2) owns it'. Not counted as
                       a difference; the exit code is still 1 unless --allow-unchecked-pads is given.
The diff must be empty. If it is not, fix the schematic; never edit the intent to match (hard rule 3).
Never writes.

Limits (see intent_lib.py):
  - pad numbers are compared only where the block file states them (intent_lib.pad_map reads the prose of the
    role / note; a mapping worded another way is reported as UNCHECKED, never guessed);
  - the mapping is the block file's own reading of the datasheet: a wrong note passes here and is the footprint
    audit's to find (20.2);
  - several pads with one function count as one pin for the net comparison;
  - net names are compared by their last path segment; power-symbol nets must carry the intent's net name.
"""
import argparse
import pathlib
import sys

import yaml

from intent_lib import load, load_kicad, named_pins, pad_map, read_kicad_xml

UNCHECKED_TEXT = "pad order NOT CHECKED here: footprint audit (ground truth 20.2) owns it"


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


def norm(v):
    return " ".join(str(v or "").split())


def pad_lines(icomps, kcomps, nodes):
    """PAD lines for parts with a pad mapping in the intent, and the list of (ref, reason) with none."""
    out, unchecked = [], []
    by_ref = {}
    for ref, pad, fn, net in nodes:
        by_ref.setdefault(ref, []).append((pad, fn, net))
    for ref in sorted(set(icomps) & set(kcomps)):
        if not named_pins(icomps[ref]):
            continue
        want, why = pad_map(icomps[ref])
        if want is None:
            unchecked.append((ref, why))
            continue
        have = {}
        for pad, fn, net in by_ref.get(ref, []):
            have[pad] = (fn, net)
        for pad in sorted(want):
            if pad not in have:
                out.append(f"PAD {ref}: pad {pad} is {want[pad]} by the datasheet note in the intent; the schematic symbol has no pad {pad}")
            elif have[pad][0] != want[pad]:
                out.append(f"PAD {ref}: pad {pad} is {want[pad]} by the datasheet note in the intent; the schematic symbol has {have[pad][0] or 'no function'} on it")
        for pad in sorted(set(have) - set(want)):
            fn, net = have[pad]
            if not net.startswith("unconnected-"):
                out.append(f"PAD {ref}: pad {pad} ({fn or 'no function'}) is on net {net} in the schematic; the datasheet note in the intent lists no such pad")
    return out, unchecked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("intent")
    ap.add_argument("kicad_netlist")
    ap.add_argument("--brief", action="store_true")
    ap.add_argument("--allow-unchecked-pads", action="store_true")
    ap.add_argument("--values", action="store_true", help="ignored: always on")
    ap.add_argument("--refs", help="comma list of refs, or a sheet name in state/schematic/sheet_assignment.yaml")
    a = ap.parse_args()
    icomps, ipins, errs = intent_pins(a.intent)
    kcomps, _, _, kpins, kerrs, _, _ = load_kicad(a.kicad_netlist)
    nodes = []
    if not kerrs:
        try:
            _, nodes = read_kicad_xml(a.kicad_netlist)
        except Exception as e:  # load_kicad read the same file a moment ago; reported, never a traceback
            kerrs = [f"{a.kicad_netlist} cannot be read a second time: {e}"]
    for e in errs + kerrs:
        print("ERROR", e)
    if errs or kerrs:
        print("RESULT: FAIL (an input could not be read cleanly)")
        return 1
    if a.refs:
        asg = pathlib.Path(__file__).resolve().parent.parent / "state" / "schematic" / "sheet_assignment.yaml"
        sheets = (yaml.safe_load(asg.read_text()) or {}).get("sheets", {}) if asg.exists() else {}
        keep = set(sheets[a.refs]["refs"]) if a.refs in sheets else {r.strip() for r in a.refs.split(",") if r.strip()}
        icomps = {r: c for r, c in icomps.items() if r in keep}
        kcomps = {r: c for r, c in kcomps.items() if r in keep}
        ipins = {p: n for p, n in ipins.items() if p.split(".")[0] in keep}
        kpins = {p: n for p, n in kpins.items() if p.split(".")[0] in keep}
        print(f"restricted to {len(keep)} refs ({a.refs})")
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
    # always: fitted state and value (critic 2026-12-02 fallbacks H3)
    for ref in sorted(set(icomps) & set(kcomps)):
        if bool(icomps[ref].get("dnp")) != bool(kcomps[ref].get("dnp")):
            out.append(f"DNP {ref}: intent {'not fitted' if icomps[ref].get('dnp') else 'fitted'}, schematic {'not fitted' if kcomps[ref].get('dnp') else 'fitted'}")
        # an empty intent value means "the part number" (sch_gen.py writes the MPN as Value); with no part either
        # (bare test pads) there is nothing to compare and KiCad keeps its library value; an empty schematic value also passes
        iv0, part = norm(icomps[ref].get("value")), norm(icomps[ref].get("part"))
        kv = norm(kcomps[ref].get("value"))
        ok = (kv == iv0) if iv0 else (kv in ("", part) or not part)
        iv = iv0 or part
        if not ok:
            out.append(f"VALUE {ref}: intent '{iv}', schematic '{kv}'")
    pads, unchecked = pad_lines(icomps, kcomps, nodes)
    out += pads
    for line in out:
        print(line)
    if unchecked and a.brief:
        print(f"UNCHECKED pads, {len(unchecked)} part(s): {UNCHECKED_TEXT}: {', '.join(r for r, _ in unchecked)}")
    else:
        for ref, why in unchecked:
            print(f"UNCHECKED pads {ref}: {UNCHECKED_TEXT} ({why})")
    kinds = {}
    for line in out:
        kinds[line.split(" ")[0]] = kinds.get(line.split(" ")[0], 0) + 1
    n_named = sum(1 for r in set(icomps) & set(kcomps) if named_pins(icomps[r]))
    print(f"intent: {len(icomps)} parts, {len(ipins)} pins   schematic: {len(kcomps)} parts, {len(kpins)} pins")
    print(f"compared for every part: nets pin for pin, fitted state, value string. Pad numbers of function-named parts: "
          f"{n_named - len(unchecked)} of {n_named} checked against the block-file datasheet note, {len(unchecked)} NOT CHECKED")
    print(f"differences: {len(out)} {kinds if kinds else ''}")
    if out:
        print("RESULT: DIFFERENT")
        return 1
    if unchecked and not a.allow_unchecked_pads:
        print(f"RESULT: INCOMPLETE: no difference found, but the pad order of {len(unchecked)} part(s) was not checked "
              f"(pass --allow-unchecked-pads only where the 20.2 footprint audit is on file)")
        return 1
    print("RESULT: IDENTICAL" + (f" (pad order of {len(unchecked)} part(s) NOT CHECKED here: footprint audit, ground truth 20.2)" if unchecked else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
