"""Interim sheet-level check for critic 2026-12-08 r1 H4 (netlist_diff.py does not compare LCSC / MPN / footprint and
skips pad order of function-named parts). NOT a replacement for fixing netlist_diff.py (owner item, RISKS 8 Dec).

For every ref of sheet 05 (U101: unit A pads only) in a kicadxml netlist: footprint == LIBRARY_V8, LCSC == intent lcsc (when a C-number), MPN ==
intent part, and every pad's net == the intent net of the intent pin that LIBRARY_V8's pinmap puts on that pad.
Run: .venv/bin/python out/sch/05_charger_bridge/fields_pads_check.py out/sch/05_charger_bridge/net.xml   (exit 1 on any mismatch)
"""
import json
import re
import sys
import xml.etree.ElementTree as ET

import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
from intent_lib import load  # noqa: E402

SHEET = "05_charger_bridge"
import kicad_lib as K  # noqa: E402
UNIT_A = {p["num"] for p in K.symbol("dome-a-local:BQ25756_3U")["pins"] if p["unit"] == 2}  # unit B on sheet 05
comps, nets, nc, seen, errs, _, _ = load()
lib = json.load(open(R + "/state/LIBRARY_V8.json"))
refs = yaml.safe_load(open(R + "/state/schematic/sheet_assignment.yaml"))["sheets"][SHEET]["refs"]
x = ET.parse(sys.argv[1]).getroot()
fields, fps, padnet, libsrc = {}, {}, {}, {}
for c in x.iter("comp"):
    r = c.get("ref")
    fps[r] = (c.findtext("footprint") or "")
    ls = c.find("libsource")
    libsrc[r] = (ls.get("lib"), ls.get("part")) if ls is not None else None
    fields[r] = {f.get("name"): (f.text or "") for f in c.iter("field")}
for n in x.iter("net"):
    name = n.get("name").split("/")[-1]
    for nd in n.iter("node"):
        padnet[(nd.get("ref"), nd.get("pin"))] = name
bad = []
for r in refs:
    c, L, f = comps[r], lib[r], fields.get(r, {})
    if fps.get(r) != L["footprint"]:
        bad.append(f"{r}: footprint {fps.get(r)} != LIBRARY_V8 {L['footprint']}")
    lc = str(c.get("lcsc") or "")
    if re.match(r"C\d+$", lc) and f.get("LCSC") != lc:
        bad.append(f"{r}: LCSC {f.get('LCSC')} != intent {lc}")
    if c.get("part") and f.get("MPN") != str(c["part"]):
        bad.append(f"{r}: MPN {f.get('MPN')} != intent {c['part']}")
    # round 2 (critic r1 M1): the FETs must use the dome-a-local BSC070N10LS5 symbol, not a library part of another rating
    if str(c.get("part", "")).startswith("BSC070N10LS5") and libsrc.get(r) != ("dome-a-local", "BSC070N10LS5"):
        bad.append(f"{r}: symbol {libsrc.get(r)} is not dome-a-local:BSC070N10LS5")
    for ip, pads in L["pinmap"].items():
        want = seen.get(f"{r}.{ip}")
        for p in pads:
            if r == "U101" and p not in UNIT_A:
                continue   # pads of U101 units B / C: drawn on sheets 05 / 06, not yet
            got = padnet.get((r, p))
            if want in (None, "NC"):   # intent nc pin: must be on an unconnected net
                if got and not got.startswith("unconnected-"):
                    bad.append(f"{r} pad {p} ({ip}): on {got}, intent NC")
            elif got != want:
                bad.append(f"{r} pad {p} ({ip}): on {got}, intent {want}")
print(f"{len(refs)} refs: footprint, LCSC, MPN, FET symbol and pad-by-pad nets against intent + LIBRARY_V8 pinmap")
for b in bad:
    print("MISMATCH", b)
print("RESULT:", "PASS" if not bad else f"FAIL ({len(bad)})")
sys.exit(1 if bad else 0)
