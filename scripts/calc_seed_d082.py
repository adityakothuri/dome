"""Seeded faults for the D-082 dock-pack calc paths (critic 2026-12-06 M3 / L: "seed_faults.txt tests nothing on the D-082 calc paths").

Each seed copies state/ into a temporary folder, plants one fault in the intent netlist's dock notes or in the pack datasheet file,
runs the calc that must catch it, and checks that the calc either STOPS or changes the verdict the seed targets.
Run: .venv/bin/python scripts/calc_seed_d082.py   (writes nothing in the repo; prints one line per seed and a RESULT line)
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable


def sub_in_block(text, ref, old, new):
    """Replace the first `old` after the '  <ref>:' line of the component block."""
    i = text.index(f"\n  {ref}:\n")
    j = text.index(old, i)
    return text[:j] + new + text[j + len(old):]


def run(tmp, calc):
    r = subprocess.run([PY, str(tmp / "state" / "calcs" / f"{calc}.py")], capture_output=True, text=True, cwd=tmp)
    return r.returncode, r.stdout + r.stderr, (tmp / "state" / "calcs" / f"{calc}.md")


SEEDS = [
    # (name, file, ref or None, old, new, calc, caught(rc, out, md_text) -> bool)
    ("F431 note says 7 A, F401 16 A (M3)", "state/intent_netlist.yaml", "F431", "16 A continuous", "7 A continuous",
     "protection_coordination", lambda rc, out, md: rc != 0 and "F401 and F431 notes" in out),
    ("F401 note says 7 A, F431 16 A", "state/intent_netlist.yaml", "F401", "16 A continuous", "7 A continuous",
     "protection_coordination", lambda rc, out, md: rc != 0 and "F401 and F431 notes" in out),
    ("both dock notes drop the continuous figure", "state/intent_netlist.yaml", None, "16 A continuous rating", "16 A rating",
     "protection_coordination", lambda rc, out, md: rc != 0),
    ("pack max charge 6.6 -> 9.9 A (C11-Pi must read it and leave FAIL)", "state/datasheets/batteryspace_266.md", None,
     '"Max charging current 6.6A"', '"Max charging current 9.9A"',
     "protection_coordination", lambda rc, out, md: rc == 0 and re.search(r"^\| C11-Pi \|.*9\.9 A maximum charge.*\| UNVERIFIED \|", md, re.M) is not None),
    ("wing continuous 16 -> 40 A in both notes (thermal must not use it as a steady case)", "state/intent_netlist.yaml", None,
     "16 A continuous rating", "40 A continuous rating",
     "thermal", lambda rc, out, md: rc == 0 and "40.00 A" not in md and "13.13 A" in md),
]


def main():
    ok_all = True
    for name, f, ref, old, new, calc, caught in SEEDS:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            shutil.copytree(ROOT / "state", tmp / "state", ignore=shutil.ignore_patterns("CRITIC", "placement", "stock", "nversion", "audits"))
            shutil.copytree(ROOT / "scripts", tmp / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            p = tmp / f
            t = p.read_text()
            if ref:
                t2 = sub_in_block(t, ref, old, new)
            else:
                if old not in t:
                    print(f"SEED NOT PLANTED  {name}: '{old}' not found")
                    ok_all = False
                    continue
                t2 = t.replace(old, new)
            p.write_text(t2)
            rc, out, md = run(tmp, calc)
            md_text = md.read_text() if md.exists() else ""
            hit = caught(rc, out, md_text)
            ok_all &= hit
            print(f"{'CAUGHT' if hit else 'MISSED'}  {name}  ({calc}, rc {rc})")
    # the clean tree must run
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        shutil.copytree(ROOT / "state", tmp / "state", ignore=shutil.ignore_patterns("CRITIC", "placement", "stock", "nversion", "audits"))
        shutil.copytree(ROOT / "scripts", tmp / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        for calc in ("protection_coordination", "thermal"):
            rc, out, _ = run(tmp, calc)
            print(f"{'CLEAN OK' if rc == 0 else 'CLEAN FAILS'}  {calc} on the unseeded tree (rc {rc})")
            ok_all &= rc == 0
    print("RESULT:", "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
