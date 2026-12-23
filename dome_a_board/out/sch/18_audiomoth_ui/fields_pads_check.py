"""Interim sheet-level check for critic 2026-12-08 r1 H4, sheet 18 copy (via sheets 07, 08, 10, 11, 17) of out/sch/06_charger_output/fields_pads_check.py (netlist_diff.py does not compare LCSC / MPN / footprint and
skips pad order of function-named parts). NOT a replacement for fixing netlist_diff.py (owner item, RISKS 8 Dec).

For every ref of sheet 18 in a kicadxml netlist: footprint == LIBRARY_V8, LCSC == intent lcsc (when a C-number), MPN ==
intent part, and every pad's net == the intent net of the intent pin that LIBRARY_V8's pinmap puts on that pad.
Run: .venv/bin/python out/sch/18_audiomoth_ui/fields_pads_check.py out/sch/18_audiomoth_ui/net.xml   (exit 1 on any mismatch)
"""
import json
import re
import sys
import xml.etree.ElementTree as ET

import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
from intent_lib import load  # noqa: E402

SHEET = "18_audiomoth_ui"
import kicad_lib as K  # noqa: E402
comps, nets, nc, seen, errs, _, _ = load()
lib = json.load(open(R + "/state/LIBRARY_V8.json"))
refs = yaml.safe_load(open(R + "/state/schematic/sheet_assignment.yaml"))["sheets"][SHEET]["refs"]
x = ET.parse(sys.argv[1] if len(sys.argv) > 1 else "/Users/sandhyakothuri/dome-a-pcb/out/sch/18_audiomoth_ui/net.xml").getroot()  # r3: default path (critic r2 checks-of-checkers)
fields, fps, padnet, libsrc = {}, {}, {}, {}
for c in x.iter("comp"):
    r = c.get("ref")
    fps[r] = (c.findtext("footprint") or "")
    ls = c.find("libsource")
    libsrc[r] = (ls.get("lib"), ls.get("part")) if ls is not None else None
    fields[r] = {f.get("name"): (f.text or "") for f in c.iter("field")}
for n in x.iter("net"):
    name = n.get("name")
    name = name.split("/")[-1] if name.startswith("/") else name   # sheet 17: unconnected-(U465-ALERT/RDY-Pad2) holds a "/"
    for nd in n.iter("node"):
        padnet[(nd.get("ref"), nd.get("pin"))] = name
bad = []
for r in refs:
    c, L, f = comps[r], lib[r], fields.get(r, {})
    # sheet 17: the symbol must be the LIBRARY_V8 lib_id, except the one planned glyph swap (round 2, critic r1 M5):
    # Q1001 BSC014N04LS drawn with the KiCad SO-8 N-MOSFET glyph Transistor_FET:IRF8721PBF-1 (1-3 S, 4 G, 5-8 D, body diode)
    GLYPH = {}   # sheet 18: no glyph swap, every symbol is the LIBRARY_V8 lib_id
    if r in GLYPH:
        if libsrc.get(r) != GLYPH[r][:2]:
            bad.append(f"{r}: symbol {libsrc.get(r)} is not the planned glyph {':'.join(GLYPH[r][:2])}")
        if GLYPH[r][2] not in f.get("Description", ""):
            bad.append(f"{r}: Description does not name {GLYPH[r][2]}")
    elif libsrc.get(r) and ":".join(libsrc[r]) != L["lib_id"]:
        bad.append(f"{r}: symbol {':'.join(libsrc[r])} != LIBRARY_V8 {L['lib_id']}")
    if fps.get(r) != L["footprint"]:
        bad.append(f"{r}: footprint {fps.get(r)} != LIBRARY_V8 {L['footprint']}")
    lc = str(c.get("lcsc") or "")
    if re.match(r"C\d+$", lc) and f.get("LCSC") != lc:
        bad.append(f"{r}: LCSC {f.get('LCSC')} != intent {lc}")
    if c.get("part") and f.get("MPN") != str(c["part"]):
        bad.append(f"{r}: MPN {f.get('MPN')} != intent {c['part']}")
    # sheets 11 / 12: the NTMFS5C670NL FETs are drawn with the KiCad SO-8FL glyph (pins 1-3 S, 4 G, 5 D); the MPN / Description
    # fields must still name the real part (the glyph's own value text would name NTMFS016N06CT1G)
    if str(c.get("part", "")).startswith("NTMFS5C670NL"):
        if libsrc.get(r) != ("Transistor_FET", "NTMFS016N06CT1G"):
            bad.append(f"{r}: symbol {libsrc.get(r)} is not the planned glyph Transistor_FET:NTMFS016N06CT1G")
        if "NTMFS5C670NL" not in f.get("Description", ""):
            bad.append(f"{r}: Description does not name NTMFS5C670NL")
    for ip, pads in L["pinmap"].items():
        want = seen.get(f"{r}.{ip}")
        for p in pads:
            got = padnet.get((r, p))
            if want in (None, "NC"):   # intent nc pin: must be on an unconnected net
                if got and not got.startswith("unconnected-"):
                    bad.append(f"{r} pad {p} ({ip}): on {got}, intent NC")
            elif got != want:
                bad.append(f"{r} pad {p} ({ip}): on {got}, intent {want}")
print(f"{len(refs)} refs: lib_id, footprint, LCSC, MPN, FET symbol and pad-by-pad nets against intent + LIBRARY_V8 pinmap")
for b in bad:
    print("MISMATCH", b)
print("RESULT:", "PASS" if not bad else f"FAIL ({len(bad)})")
sys.exit(1 if bad else 0)
