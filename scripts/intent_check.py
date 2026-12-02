#!/usr/bin/env python3
"""Check the intent block files (state/intent/B*.yaml) and build state/intent_netlist.yaml.

Run: .venv/bin/python scripts/intent_check.py [--check] [--dir DIR] [--stored FILE]
  --check        never write. ALSO compares a fresh build with the stored state/intent_netlist.yaml and FAILS with a
                 STALE line if they differ (critic 2026-12-02 H3: the approved artifact was a different design from
                 the block files and nothing said so). Use this from a reviewer, a test or a gate.
  --dir DIR      read block files from DIR instead of state/intent (implies no write; no stale comparison unless
                 --stored is given, because a scratch copy is not expected to match the stored file)
  --stored FILE  the stored netlist to compare with (default state/intent_netlist.yaml)
Without --check and --dir the built file is written, and ONLY when the check passes (critic 2026-12-01 L1).
After Gate 1 that write changes an approved file: it needs a DECISIONS.md entry first (hard rule 3). This script
cannot know whether one exists, so it prints a reminder when it rewrites a file whose content changes.

Fails (exit 1) on: a pin on two nets or on none; a net name used by two blocks that is not in _shared.yaml; a
duplicate reference; a key written twice in one YAML mapping (M6); a reference outside its block's number range; a
net with one pin that is not a test point or connector pin; a power net without v / i; a YAML file that cannot be
loaded (reported as an ERROR line, never a traceback); with --check, a stale stored netlist.
Lists (does not fail): components with ds: MISSING or lcsc: TBD.
Known limit: the single-pin exemption covers every connector pin, wider than ground truth section 6
("unless intended test point").
This is a BOOKKEEPING check. Electrical rules are in scripts/intent_rules.py.
"""
import argparse
import sys

import yaml

from intent_lib import STORED, built, load, stale_lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dir")
    ap.add_argument("--stored")
    a = ap.parse_args()
    comps, nets, nc, seen, errs, warn, nb = load(a.dir)
    print(f"blocks: {nb}  components: {len(comps)}  nets: {len(nets)}  pins: {len(seen)}  nc: {len(nc)}")
    for w in warn:
        print("NOTE", w)
    for e in errs:
        print("ERROR", e)
    stale = []
    if (a.check and not a.dir) or a.stored:
        stale = stale_lines(comps, nets, nc, a.stored)
        for i, s in enumerate(stale):
            print("STALE" if i == 0 else "     ", ("state/intent_netlist.yaml differs from a fresh build of the block files: " if i == 0 else "") + s)
        if stale:
            print("      The stored netlist is NOT the design in the block files. Rebuild it deliberately "
                  "(intent_check.py without --check; after Gate 1 only with a DECISIONS.md entry).")
        else:
            print("stored netlist: identical to a fresh build")
    if not errs and not a.check and not a.dir:
        if stale_lines(comps, nets, nc):
            print("NOTE rewriting state/intent_netlist.yaml with changed content (after Gate 1 this needs a DECISIONS.md entry)")
        STORED.write_text(yaml.safe_dump(built(comps, nets, nc), sort_keys=True, width=160, allow_unicode=True))
    bad = bool(errs or stale)
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
