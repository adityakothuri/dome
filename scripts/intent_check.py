#!/usr/bin/env python3
"""Check the intent block files (state/intent/B*.yaml) and build state/intent_netlist.yaml.

Run: .venv/bin/python scripts/intent_check.py [--check] [--dir DIR]
  --check    never write the built netlist (use this from a reviewer or a test)
  --dir DIR  read block files from DIR instead of state/intent (implies --check)
The built file is written ONLY when the check passes (critic 2026-12-01 L1: a failed run used to leave a
netlist on disk built from faulty blocks).
Fails (exit 1) on: a pin on two nets or on none; a net name used by two blocks that is not in
_shared.yaml; a duplicate reference; a reference outside its block's number range; a net with
one pin that is not a test point or connector pin; a power net without v / i.
Lists (does not fail): components with ds: MISSING or lcsc: TBD.
This is a BOOKKEEPING check. Electrical rules are in scripts/intent_rules.py.
"""
import argparse
import sys

import yaml

from intent_lib import ROOT, load

ap = argparse.ArgumentParser()
ap.add_argument("--check", action="store_true")
ap.add_argument("--dir")
a = ap.parse_args()
comps, nets, nc, seen, errs, warn, nb = load(a.dir)
print(f"blocks: {nb}  components: {len(comps)}  nets: {len(nets)}  pins: {len(seen)}  nc: {len(nc)}")
for w in warn:
    print("NOTE", w)
for e in errs:
    print("ERROR", e)
if not errs and not a.check and not a.dir:
    out = {"generated_by": "scripts/intent_check.py from state/intent/*.yaml; do not edit by hand",
           "components": comps, "nets": nets, "nc": nc}
    (ROOT / "state" / "intent_netlist.yaml").write_text(yaml.safe_dump(out, sort_keys=True, width=160, allow_unicode=True))
print("RESULT:", "FAIL" if errs else "PASS")
sys.exit(1 if errs else 0)
