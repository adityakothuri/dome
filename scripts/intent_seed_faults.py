#!/usr/bin/env python3
"""Seeded faults for the intent checks (ground truth 20.5, applied to the Phase 2 netlist).

Run: .venv/bin/python scripts/intent_seed_faults.py
Copies state/intent to a temporary folder, injects one fault at a time, runs intent_check.py --check and
intent_rules.py on the copy, and reports whether a NEW failure line appeared against the unfaulted run.
Never touches state/. Exit 1 if any fault is missed.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable
SRC = ROOT / "state" / "intent"


def run(d):
    out = set()
    for script in ("intent_check.py", "intent_rules.py"):
        args = [PY, str(ROOT / "scripts" / script), "--dir", str(d)]
        if script == "intent_rules.py":
            args += ["--rules", str(SRC / "rules.yaml")]   # expectations always from the real file
        r = subprocess.run(args, capture_output=True, text=True)
        out |= {l for l in r.stdout.splitlines() if l.startswith(("FAIL", "ERROR"))}
    return out


def swap(text, a, b):
    t = re.sub(rf"\b{re.escape(a)}\b", "@@A@@", text)
    t = re.sub(rf"\b{re.escape(b)}\b", a, t)
    return t.replace("@@A@@", b)


def sub1(pat, rep):
    def f(text):
        t, n = re.subn(pat, rep, text, count=1, flags=re.M)
        assert n == 1, f"seed pattern not found: {pat}"
        return t
    return f


FAULTS = [
    ("swap SRP and SRN on the BQ25756 (critic's seed, missed on 1 Dec)", "B01_charger.yaml", lambda t: swap(t, "U101.14", "U101.13")),
    ("swap ACP and ACN on the BQ25756", "B01_charger.yaml", lambda t: swap(t, "U101.30", "U101.29")),
    ("swap IN+ and IN- on the INA228", "B03_hub.yaml", lambda t: swap(t, "U501.10", "U501.9")),
    ("flip dock header J401 polarity (critic's seed, missed)", "B04_ports.yaml", lambda t: swap(t, "J401.1", "J401.2")),
    ("flip dock header J431 polarity", "B04_ports.yaml", lambda t: swap(t, "J431.1", "J431.2")),
    ("FB bottom resistor R111 32.0k -> 3.20k (critic's seed, missed)", "B01_charger.yaml", sub1(r'(R111: \{[^\n]*value: ")32\.0k', r"\g<1>3.20k")),
    ("ICHG resistor R115 10k -> 1k", "B01_charger.yaml", sub1(r'(R115: \{[^\n]*value: ")10k', r"\g<1>1k")),
    ("load-enable pull-down R601 not fitted", "B03_hub.yaml", sub1(r"^(\s*R601: \{)", r"\g<1>dnp: true, ")),
    ("load-enable pull-down R601 removed (critic's seed)", "B03_hub.yaml", lambda t: re.sub(r"^\s*R601: \{[^\n]*\n", "", t, count=1, flags=re.M)),
    ("bus A SDA pull-up R809 not fitted", "B08_mcu.yaml", sub1(r"^(\s*R809: \{)", r"\g<1>dnp: true, ")),
    ("RTC address text changed to the INA228's (0x40)", "B08_mcu.yaml", sub1(r"real-time clock, I2C 0x52", "real-time clock, I2C 0x40")),
    ("MCU supply decoupling C502 rated 3.3 V x 1.2 only (6.3 V -> 4 V)", "B03_hub.yaml", sub1(r'(C502: \{[^\n]*? )16 V', r"\g<1>4 V")),
    ("MCU net LOAD_EN marked 5.3 V", "_shared.yaml", sub1(r"(LOAD_EN:\s+\{class: signal, v: )3\.47", r"\g<1>5.3")),
    ("FB top resistor value made TBD", "B01_charger.yaml", sub1(r'(R110: \{[^\n]*value: ")249k', r"\g<1>TBD")),
]

tmp = pathlib.Path(tempfile.mkdtemp(prefix="intent_seed_"))
base_dir = tmp / "base"
shutil.copytree(SRC, base_dir)
base = run(base_dir)
missed = 0
print(f"baseline failure lines: {len(base)}")
for i, (name, fname, fn) in enumerate(FAULTS, 1):
    d = tmp / f"f{i}"
    shutil.copytree(SRC, d)
    f = d / fname
    old = f.read_text()
    new = fn(old)
    assert new != old, f"fault {i} changed nothing"
    f.write_text(new)
    got = run(d) - base
    if got:
        print(f"{i:2d} CAUGHT  {name}\n      {sorted(got)[0][:170]}")
    else:
        missed += 1
        print(f"{i:2d} MISSED  {name}")
    shutil.rmtree(d)
shutil.rmtree(tmp)
print(f"RESULT: {len(FAULTS) - missed} of {len(FAULTS)} caught")
sys.exit(1 if missed else 0)
