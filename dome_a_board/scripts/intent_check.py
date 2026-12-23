#!/usr/bin/env python3
"""Check the intent block files (state/intent/B*.yaml) and build state/intent_netlist.yaml.

Run: .venv/bin/python scripts/intent_check.py [--check] [--dir DIR] [--stored FILE] [--rev REV]
  --check        never write. ALSO compares a fresh build with the stored state/intent_netlist.yaml and FAILS with a
                 STALE line if they differ (critic 2026-12-02 H3: the approved artifact was a different design from
                 the block files and nothing said so). Use this from a reviewer, a test or a gate.
  --dir DIR      read block files from DIR instead of state/intent (implies no write; no stale comparison unless
                 --stored is given, because a scratch copy is not expected to match the stored file)
  --stored FILE  the stored netlist to compare with (default state/intent_netlist.yaml)
  --rev REV      check what git holds, not the working tree: the block files and the stored netlist are both read
                 with `git show REV:path` (REV = HEAD, any commit, or INDEX for what is staged). Never writes.
                 `--check --rev INDEX` is the line for a pre-commit hook and `--check --rev HEAD` the line for a
                 gate or a commit script (critic 2026-12-02 fallbacks M4: the stored file was committed stale for
                 three commits while the working tree passed). This script does not install the hook.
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
import pathlib
import shutil
import subprocess
import sys
import tempfile

import yaml

from intent_lib import ROOT, STORED, built, load, stale_lines


def export_rev(rev):
    """Copy state/intent/*.yaml and state/intent_netlist.yaml as git holds them at `rev` into a temporary folder.
    Returns (folder with the block files, path of the stored netlist, temporary root) or raises ValueError."""
    spec = "" if rev.upper() == "INDEX" else rev

    def git(*args):
        r = subprocess.run(["git", *args], capture_output=True, cwd=str(ROOT))
        if r.returncode:
            raise ValueError(f"git {' '.join(args)}: {r.stderr.decode(errors='replace').strip().splitlines()[-1] if r.stderr.strip() else 'failed'}")
        return r.stdout

    if spec:
        names = git("ls-tree", "-r", "--name-only", spec, "--", "state/intent").decode().split()
    else:
        names = git("ls-files", "--", "state/intent").decode().split()
    names = [n for n in names if n.endswith(".yaml") and pathlib.PurePosixPath(n).parent.as_posix() == "state/intent"]
    if not names:
        raise ValueError(f"no state/intent/*.yaml at {rev}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="intent_rev_"))
    d = tmp / "intent"
    d.mkdir()
    try:
        for n in names:
            (d / pathlib.PurePosixPath(n).name).write_bytes(git("show", f"{spec}:{n}"))
        stored = tmp / "intent_netlist.yaml"
        stored.write_bytes(git("show", f"{spec}:state/intent_netlist.yaml"))
    except ValueError:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return d, stored, tmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dir")
    ap.add_argument("--stored")
    ap.add_argument("--rev")
    a = ap.parse_args()
    tmp = None
    if a.rev:
        if a.dir or a.stored:
            print("ERROR --rev reads both the block files and the stored netlist from git: do not combine it with --dir or --stored")
            print("RESULT: FAIL")
            return 1
        try:
            a.dir, a.stored, tmp = export_rev(a.rev)
        except ValueError as e:
            print(f"ERROR cannot read the tree at {a.rev}: {e}")
            print("RESULT: FAIL")
            return 1
        print(f"checking what git holds at {a.rev} (block files and stored netlist), not the working tree")
    try:
        return check(a)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def check(a):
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
