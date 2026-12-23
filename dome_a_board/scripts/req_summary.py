#!/usr/bin/env python3
"""Count requirements passing/failing by severity. Run in every ORIENT step.

Also refuses silently-broken state: any requirement marked passing without an
evidence path that exists on disk is reported and the script exits 1.
"""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
reqs = json.loads((ROOT / "state" / "requirements.json").read_text())

tot = collections.Counter()
ok = collections.Counter()
bad = []
for r in reqs:
    tot[r["severity"]] += 1
    if r["passes"]:
        ok[r["severity"]] += 1
        ev = r.get("evidence")
        if not ev or not (ROOT / ev.split("#")[0]).exists():
            bad.append(r["id"])

print(f"Requirements: {sum(ok.values())}/{len(reqs)} passing")
for s in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
    print(f"  {s:8s} {ok[s]:3d}/{tot[s]:3d}  open: {tot[s] - ok[s]}")
if bad:
    print("PASSING WITHOUT VALID EVIDENCE:", ", ".join(bad))
    sys.exit(1)
