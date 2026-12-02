#!/usr/bin/env python3
"""Seeded faults for the netlist checks (ground truth 20.5, applied to the Phase 2 intent netlist).

Run: .venv/bin/python scripts/intent_seed_faults.py [--only ID[,ID...]] [--no-kicad]
     .venv/bin/python scripts/intent_seed_faults.py --emit-kicad OUT.xml [--dir DIR]
Copies state/intent to a temporary folder, injects ONE fault at a time, and runs
  intent_check.py --dir COPY            and  intent_rules.py --dir COPY
  intent_rules.py --kicad-netlist XML   (XML = a synthetic kicad-cli netlist generated from the faulted copy)
against the unfaulted run. Expectations always come from the real state/intent/rules.yaml. Never touches state/.

What counts as CAUGHT (critic 2026-12-02 H6):
  - a NEW line appears whose rule id is the one this table says ought to catch the fault (`want`); a new line from
    some other rule only is reported as WRONG RULE and counted as missed;
  - a crash (traceback, exit code other than 0 / 1, or no RESULT line) is MISSED, never caught.
Faults marked blind=... are ones an intent netlist cannot show; they are kept in the list, expected MISSED, and
printed at the end as known blind spots. If one of them is ever caught the table says so (then un-mark it).
Exit 1 if any fault that is expected to be caught is missed, or if a loader / diff self-test fails.

Seed sources: S.. = the independent reviewer's 37 seeds (state/CRITIC/2026-12-02_intent_rule_checks.md; S02 and
S05d re-targeted because commit 9f6831b removed their parts: S02 now moves the Pi shutdown gate pull-down R1019 to
the FET side of series R1015, S05d swaps the two circuits of the present J1201). A.. = the first author's 14.
N.. = added with this rewrite. B.. = blind spots.

The synthetic KiCad netlist (emit_kicad) has the structure kicad-cli 10 writes for `--format kicadxml`
(<export><components><comp ref><value/><fields/><property name="dnp"/>..., <nets><net name><node ref pin
pinfunction/>): discretes get pad numbers plus a pin function (D G S / A K / P N), local nets a leading '/',
unconnected pins a net named 'unconnected-(REF-PadN)'. It is a test input, not a schematic.
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import yaml

from intent_lib import NAMED_PIN_SETS, built, load, pins_of

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable
SRC = ROOT / "state" / "intent"
SCRIPTS = ROOT / "scripts"


# ------------------------------------------------------------------------------------------- synthetic KiCad netlist
def emit_kicad(d, out):
    """Write a kicad-cli style XML netlist of the block files in folder d. Raises ValueError if they cannot be loaded."""
    comps, nets, nc, seen, errs, _, _ = load(d)
    if not comps:
        raise ValueError("; ".join(errs) or "no components")
    root = ET.Element("export", version="E")
    ET.SubElement(ET.SubElement(root, "design"), "tool").text = "intent_seed_faults.py emit_kicad (synthetic test input)"
    cs = ET.SubElement(root, "components")
    pad = {}
    for ref, c in comps.items():
        e = ET.SubElement(cs, "comp", ref=ref)
        ET.SubElement(e, "value").text = str(c.get("value", "") or "")
        fs = ET.SubElement(e, "fields")
        ET.SubElement(fs, "field", name="Description").text = str(c.get("role", ""))
        if c.get("lcsc"):
            ET.SubElement(fs, "field", name="LCSC").text = str(c["lcsc"])
        if c.get("dnp"):
            ET.SubElement(e, "property", name="dnp")
        named = not isinstance(c["pins"], int) and any(set(map(str, c["pins"])) <= s for s in NAMED_PIN_SETS)
        for i, p in enumerate(pins_of(c), 1):
            pad[f"{ref}.{p}"] = (str(i), p) if named else (p, "")
    ns = ET.SubElement(root, "nets")
    code = 0

    def add(name, pins):
        nonlocal code
        code += 1
        n = ET.SubElement(ns, "net", code=str(code), name=name)
        for p in pins:
            if p in pad:
                ref = p.split(".")[0]
                attrs = {"ref": ref, "pin": pad[p][0]}
                if pad[p][1]:
                    attrs["pinfunction"] = pad[p][1]
                ET.SubElement(n, "node", **attrs)

    for name, n in nets.items():
        add(name if name.startswith("+") or name == "GND" else "/" + name, n["pins"])
    for p in nc:
        add(f"unconnected-({p.replace('.', '-Pad')})", [p])
    ET.indent(root)
    ET.ElementTree(root).write(out, encoding="UTF-8", xml_declaration=True)


# ------------------------------------------------------------------------------------------------ fault transforms
# A transform takes the parsed block file (a dict) and edits it in place. Comments are lost on re-dump: harmless.
def swap(p1, p2):
    def f(b):
        hit = 0
        for n in b["nets"].values():
            new = []
            for p in n.get("pins", []):
                hit += p in (p1, p2)
                new.append(p2 if p == p1 else p1 if p == p2 else p)
            n["pins"] = new
        assert hit == 2, f"swap {p1} {p2}: found {hit} of 2 pins"
    return f


def move(pin, net):
    def f(b):
        hit = 0
        for n in b["nets"].values():
            if pin in n.get("pins", []):
                n["pins"].remove(pin)
                hit += 1
        assert hit == 1, f"move {pin}: found on {hit} nets"
        b["nets"].setdefault(net, {"pins": []}).setdefault("pins", []).append(pin)
    return f


def value(ref, old, new):
    def f(b):
        v = str(b["components"][ref].get("value", ""))
        assert old in v, f"{ref}: '{old}' not in value '{v}'"
        b["components"][ref]["value"] = v.replace(old, new, 1)
    return f


def setv(ref, new):
    def f(b):
        b["components"][ref]["value"] = new
    return f


def dnp(ref):
    def f(b):
        assert not b["components"][ref].get("dnp"), f"{ref} already DNP"
        b["components"][ref]["dnp"] = True
    return f


def delete(ref):
    def f(b):
        del b["components"][ref]
        for n in b["nets"].values():
            n["pins"] = [p for p in n.get("pins", []) if not p.startswith(ref + ".")]
    return f


def add_r(ref, val, net1, net2):
    def f(b):
        b["components"][ref] = {"role": "seeded part", "value": val, "pins": [1, 2]}
        b["nets"].setdefault(net1, {"pins": []}).setdefault("pins", []).append(f"{ref}.1")
        b["nets"].setdefault(net2, {"pins": []}).setdefault("pins", []).append(f"{ref}.2")
    return f


def merge(net_a, net_b):
    def f(b):
        b["nets"][net_a]["pins"] += b["nets"][net_b]["pins"]
        del b["nets"][net_b]
    return f


def field(ref, key, new):
    def f(b):
        b["components"][ref][key] = new
    return f


def role_text(ref, old, new):
    def f(b):
        assert old in b["components"][ref]["role"]
        b["components"][ref]["role"] = b["components"][ref]["role"].replace(old, new)
    return f


def shared_v(net, new):
    def f(b):
        b["shared"][net]["v"] = new
    return f


def add_conn(ref, net1, net2):
    def f(b):
        b["components"][ref] = {"role": "seeded connector", "value": "2 circuits", "pins": 2}
        b["nets"].setdefault(net1, {"pins": []}).setdefault("pins", []).append(f"{ref}.1")
        b["nets"].setdefault(net2, {"pins": []}).setdefault("pins", []).append(f"{ref}.2")
    return f


def text_append_dup(ref_line):
    """Text-level fault: a second definition of a key in the same mapping (needs the raw file, not the parsed one)."""
    def f(text):
        m = re.search(r"^(\s*)R113: \{", text, flags=re.M)
        assert m, "R113 line not found"
        return text[: m.start()] + m.group(1) + ref_line + "\n" + text[m.start():]
    f.text = True
    return f


B01, B02, B03, B04, B07, B08, B10, B12, B14, B15 = ("B01_charger.yaml", "B02_pv_input.yaml", "B03_hub.yaml", "B04_ports.yaml",
                                                   "B07_always_on.yaml", "B08_mcu.yaml", "B10_pi.yaml", "B12_starlink.yaml",
                                                   "B14_audiomoth.yaml", "B15_sht40.yaml")
# (id, description, file, transform, want = rule id expected to catch it, options)
#   options: kicad=False  the fault cannot exist in a KiCad netlist (typed voltage, YAML text, prose)
#            blind="why"  an intent netlist cannot show it: expected MISSED
FAULTS = [
    # ---- the reviewer's 37
    ("S01", "Q101 (buck high side) drain and source swapped", B01, swap("Q101.D", "Q101.S"), "R12", {}),
    ("S01b", "Q102 (buck low side) drain and source swapped", B01, swap("Q102.D", "Q102.S"), "R12", {}),
    ("S01c", "Q301 (reverse-battery FET) drain and source swapped", B03, swap("Q301.D", "Q301.S"), "R12", {}),
    ("S02", "pull-down R1019 moved to the FET side of series R1015 (re-targeted: R1220 / R1219 are gone)", B10, move("R1019.1", "PI_SHDN_G"), "R2", {}),
    ("S03", "SRP filter R105 taken from the battery end of R102", B01, move("R105.1", "CHG_BAT"), "R1", {}),
    ("S04a", "second pull-up on I2C_A_SDA to +3V3_AON", B08, add_r("R899", "10k 1% 0402", "I2C_A_SDA", "+3V3_AON"), "R3", {}),
    ("S04b", "second pull-up on I2C_A_SDA to +5V_PI", B08, add_r("R898", "10k 1% 0402", "I2C_A_SDA", "+5V_PI"), "R3", {}),
    ("S05a", "J301 battery header circuits 1 and 3 swapped", B03, swap("J301.1", "J301.3"), "R5", {}),
    ("S05b", "J201 PV header circuits 1 and 3 swapped", B02, swap("J201.1", "J201.3"), "R5", {}),
    ("S05c", "J1001 +5 V circuit 13 swapped with ID_SC circuit 11 (5 V on Pi GPIO1)", B10, swap("J1001.13", "J1001.11"), "R5", {}),
    ("S05d", "J1201 circuits 1 and 2 swapped (re-targeted: J1201 is now 2 circuits)", B12, swap("J1201.1", "J1201.2"), "R5", {}),
    ("S06a", "R309 (U301 EN/UVLO pull-down) not fitted", B03, dnp("R309"), "R2", {}),
    ("S06b", "R407 (U401 EN/UVLO bottom) not fitted", B04, dnp("R407"), "R2", {}),
    ("S07a", "Pi buck FB bottom R1003 10.0k -> 1.00k (46 V asked of a 5 V rail)", B10, value("R1003", "10.0k", "1.00k"), "R4", {}),
    ("S07b", "always-on buck FB bottom R704 204k -> 20.4k (22 V on the 3.3 V rail)", B07, value("R704", "204k", "20.4k"), "R4", {}),
    ("S07c", "charger ACOV bottom R109 24.6k -> 2.46k", B01, value("R109", "24.6k", "2.46k"), "R4", {}),
    ("S07d", "charger RICHG1 R114 16.5k -> 1.65k", B01, value("R114", "16.5k", "1.65k"), "R4", {}),
    ("S08", "INA228 A1 (U501.1) from GND to +3V3_AON: 0x44 = the SHT40", B03, move("U501.1", "+3V3_AON"), "R3", {}),
    ("S09", "LOAD_EN pull-down R601 4.7k -> 470k", B03, value("R601", "4.7k", "470k"), "R2", {}),
    ("S10", "polymer C127 reversed", B01, swap("C127.P", "C127.N"), "R6", {}),
    ("S11", "RBAT_SNS R102 5 mohm -> 50 mohm", B01, value("R102", "5 mohm", "50 mohm"), "R4", {}),
    ("S12", "U101 SCL and SDA swapped", B01, swap("U101.1", "U101.2"), "R3", {}),
    ("S13", "U101 HIDRV1 and LODRV1 swapped", B01, swap("U101.27", "U101.25"), "R12", {}),
    ("S14", "battery TVS D301 reversed", B03, swap("D301.A", "D301.K"), "R11", {}),
    ("S15", "INA228 decoupling C502 deleted", B03, delete("C502"), "R9", {}),
    ("S16", "second R113 line (470k) in the same file", B01,
     text_append_dup('R113: {role: "seeded duplicate", value: "470k 1% 0603", pins: [1, 2]}'), "ERROR.*duplicate key", {"kicad": False}),
    ("S17", "FB absorb leg R112 wired to FBG, not FB", B01, move("R112.1", "CHG_FBG"), "R4", {}),
    ("S18", "R602 (1k) from LOAD_EN straight to +3V3_AON", B03, move("R602.2", "+3V3_AON"), "R2", {}),
    ("S19", "C502 written '0.1 uF 6.3 V 0402' (no dielectric)", B03, setv("C502", "0.1 uF 6.3 V 0402"), "R6", {}),
    ("S20", "bootstrap C118 25 V -> 4 V", B01, value("C118", "25 V", "4 V"), "R6", {}),
    ("S21", "INT pull-up R123 to +5V_PI", B01, move("R123.2", "+5V_PI"), "R7", {}),
    ("S22", "U101 SRP pin put on the CHG_SRN net", B01, move("U101.14", "CHG_SRN"), "R1", {}),
    ("S23", "U101 FB and FBG swapped", B01, swap("U101.12", "U101.11"), "R4", {}),
    ("S24", "R115 10k -> 0R (crashed the old script)", B01, value("R115", "10k", "0R"), "R4", {}),
    ("S25", "bus A pull-up R809 10k -> 100R", B08, value("R809", "10k", "100R"), "R3", {}),
    ("S26", "CE strap R122 not fitted (R121 already DNP)", B01, dnp("R122"), "R2", {}),
    ("S27", "PV_POS declared 48 V, not 87.1 V, in _shared.yaml", "_shared.yaml", shared_v("PV_POS", 48), "R13", {"kicad": False}),
    # ---- the first author's 14
    ("A01", "swap SRP and SRN on the BQ25756", B01, swap("U101.14", "U101.13"), "R1", {}),
    ("A02", "swap ACP and ACN on the BQ25756", B01, swap("U101.30", "U101.29"), "R1", {}),
    ("A03", "swap IN+ and IN- on the INA228", B03, swap("U501.10", "U501.9"), "R1", {}),
    ("A04", "flip dock header J401 polarity", B04, swap("J401.1", "J401.2"), "R5", {}),
    ("A05", "flip dock header J431 polarity", B04, swap("J431.1", "J431.2"), "R5", {}),
    ("A06", "FB bottom resistor R111 32.0k -> 3.20k", B01, value("R111", "32.0k", "3.20k"), "R4", {}),
    ("A07", "ICHG resistor R115 10k -> 1k", B01, value("R115", "10k", "1k"), "R4", {}),
    ("A08", "load-enable pull-down R601 not fitted", B03, dnp("R601"), "R2", {}),
    ("A09", "load-enable pull-down R601 removed", B03, delete("R601"), "R2", {}),
    ("A10", "bus A SDA pull-up R809 not fitted", B08, dnp("R809"), "R3", {}),
    ("A11", "RTC address text changed to the INA228's (0x40)", B08, role_text("U901", "0x52", "0x40"), "R3", {"kicad": False}),
    ("A12", "INA228 supply decoupling C502 16 V -> 4 V", B03, value("C502", "16 V", "4 V"), "R6", {}),
    ("A13", "MCU net LOAD_EN typed 5.3 V", "_shared.yaml", shared_v("LOAD_EN", 5.3), "R7", {"kicad": False}),
    ("A14", "FB top resistor value made TBD", B01, setv("R110", "TBD 0.1% 0805"), "R8", {}),
    # ---- added with this rewrite
    ("N01", "0 ohm link between +3V3_AON and +5V_PI", B08, add_r("R897", "0R 0402", "+3V3_AON", "+5V_PI"), "R10", {}),
    ("N02", "Starlink output TVS D1204 reversed", B12, swap("D1204.A", "D1204.K"), "R11", {}),
    ("N03", "port 1 EN divider bottom R407 200k -> 20k (switch never turns on)", B04, value("R407", "200k", "20k"), "R4", {}),
    ("N04", "HAT EEPROM A0 (U1101.1) strapped to PI_3V3: 0x51", B10, move("U1101.1", "PI_3V3"), "R3", {}),
    ("N05", "ADS1115 ADDR (U465.1) strapped to +3V3_AON: 0x49", B04, move("U465.1", "+3V3_AON"), "R3", {}),
    ("N06", "a connector that is not in rules.yaml", B08, add_conn("J899", "GND", "+3V3_AON"), "R5", {}),
    ("N07", "Pi buck EN pull-down R1007 not fitted (EN floats ON)", B10, dnp("R1007"), "R2", {}),
    ("N08", "force-on jumper JP601 drawn as a fitted 0 ohm link", B03, field("JP601", "value", "0R 0603"), "R2", {}),
    ("N09", "Pi FB top resistor R1020 taken to GND instead of the FB pin", B10, move("R1020.2", "GND"), "R4", {}),
    ("N10", "SHT40 decoupling C1501 not fitted", B15, dnp("C1501"), "R9", {}),
    ("N11", "ideal-diode FET Q1001 drain and source swapped", B10, swap("Q1001.D", "Q1001.S"), "R12", {}),
    ("N12", "resistor value that is not a number ('sixteen k')", B01, setv("R114", "sixteen k 1% 0603"), "R4", {}),
    ("N13", "tantalum-polymer C1403 reversed", B14, swap("C1403.P", "C1403.N"), "R6", {}),
    ("N14", "PI_5V_PG pull-up R1008 taken to +5V_PI", B10, move("R1008.2", "+5V_PI"), "R7", {}),
    ("N15", "two sense nets shorted: CHG_SRP and CHG_SRN merged into one net (20.5 'overlapping label')", B01, merge("CHG_SRP", "CHG_SRN"), "R1", {}),
    ("N16", "LM74910 EN and SLEEP split: U1201.7 taken to +3V3_AON", B12, move("U1201.7", "+3V3_AON"), "R12", {}),
    ("N17", "always-on UVLO top R707 499k -> 49.9k (regulator starts at 4.8 V)", B07, value("R707", "499k", "49.9k"), "R4", {}),
    ("N18", "PV fuse F201 lcsc made TBD", B02, field("F201", "lcsc", "TBD"), "R8", {}),
    # ---- known blind spots on an intent netlist (expected MISSED)
    ("B01", "10 uF 50 V ceramic C122 drawn as 0402 instead of 1206 (no capacitance left under DC bias)", B01, value("C122", "1206", "0402"), "R6",
     {"blind": "no DC-bias data in the rules: 16.1 'after DC-bias derating' is not checked"}),
    ("B02", "Q101 part number changed to a 30 V FET with the value text left alone (silent substitution)", B01, field("Q101", "part", "SOME-30V-FET"), "R\\d+",
     {"blind": "no rating table per part number: FET / diode / TVS voltage ratings are outside R6 (the 20.4 derating script, state/calcs/derating.py, owns them)"}),
    ("B03", "LM74910 IMON resistor R1205 5.11k -> 51.1k (ten times the voltage into a 3.3 V ADC pad)", B12, value("R1205", "5.11k", "51.1k"), "R\\d+",
     {"blind": "a level an IC drives onto a net is not modelled; IMON scaling is listed under 'not covered'"}),
    ("B04", "TPS56837 MODE resistor R1001 10k -> 100k (other frequency / current limit row)", B10, value("R1001", "10k", "100k"), "R\\d+",
     {"blind": "MODE table row not written as a rule (listed under 'not covered')"}),
    ("B05", "undersized power trace (20.5)", None, None, "-", {"blind": "needs the routed board: copper-capacity script of 20.4, Phase 5"}),
    ("B06", "footprint with the wrong pitch (20.5)", None, None, "-", {"blind": "needs footprints: footprint audit of 20.2, Phase 3"}),
    ("B07", "decoupling capacitor present but 20 mm from its pin", None, None, "-", {"blind": "needs placement: R9 checks presence only"}),
]


# ----------------------------------------------------------------------------------------------------- the harness
def run(cmd):
    r = subprocess.run([PY] + [str(x) for x in cmd], capture_output=True, text=True, cwd=str(ROOT))
    lines = {l for l in r.stdout.splitlines() if l.startswith(("FAIL", "ERROR", "STALE"))}
    crash = r.returncode not in (0, 1) or "Traceback" in r.stderr or "RESULT:" not in r.stdout
    return lines, crash, r


def run_intent(d):
    a, ca, _ = run([SCRIPTS / "intent_check.py", "--dir", d])
    b, cb, _ = run([SCRIPTS / "intent_rules.py", "--dir", d, "--rules", SRC / "rules.yaml", "-q"])
    return a | b, ca or cb


def run_kicad(xml, meta):
    lines, crash, _ = run([SCRIPTS / "intent_rules.py", "--kicad-netlist", xml, "--dir", meta, "--rules", SRC / "rules.yaml", "-q"])
    return lines, crash


def verdict(new, crash, want):
    if crash:
        return "CRASH", ""
    pat = want if want.startswith("ERROR") else rf"FAIL {want}[a-z]? "
    hit = sorted(l for l in new if re.match(pat, l))
    if hit:
        return "CAUGHT", hit[0]
    return ("WRONG RULE", sorted(new)[0]) if new else ("MISSED", "")


def self_tests(tmp, base_dir, base_xml):
    """Loader, diff and stale-artifact tests. Returns the number of failed tests."""
    bad = 0

    def check(name, ok, detail=""):
        nonlocal bad
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")

    print("Loader, diff and stale-artifact self-tests")
    a, ca = run_intent(base_dir)
    k, ck = run_kicad(base_xml, base_dir)
    # lines that quote the block file's prose (role, note, part number) cannot be the same from a KiCad netlist
    prose = r"text (says|gives)|R8 \[data\].*(STILL OPEN|LCSC)|^ERROR"
    ai = {l for l in a if l.startswith("FAIL") and not re.search(prose, l)}
    ki = {l for l in k if l.startswith("FAIL") and not re.search(prose, l)}
    check("rules on the synthetic KiCad netlist give the same FAIL lines as on the block files (prose-quoting lines aside)",
          not ca and not ck and ai == ki,
          f"intent {len(ai)}, kicad {len(ki)}, only intent {len(ai - ki)}, only kicad {len(ki - ai)}" + (f" e.g. {sorted(ai ^ ki)[0][:120]}" if ai ^ ki else ""))
    _, c1, r1 = run([SCRIPTS / "netlist_diff.py", base_dir, base_xml])
    check("netlist_diff.py: block files against their own synthetic netlist = IDENTICAL, exit 0", r1.returncode == 0 and not c1, r1.stdout.strip().splitlines()[-2])
    t = base_xml.read_text()
    m = re.search(r'\s*<node ref="R601" pin="1"\s*/>', t)
    moved = tmp / "moved.xml"
    moved.write_text(re.sub(r'(<net code="\d+" name="GND">)', r'\1\n      <node ref="R601" pin="1"/>', t[: m.start()] + t[m.end():], count=1) if m else t)
    _, c2, r2 = run([SCRIPTS / "netlist_diff.py", base_dir, moved])
    check("netlist_diff.py: one pin moved in the netlist (R601.1 from LOAD_EN to GND) = exit 1 with a MOVED line",
          bool(m) and r2.returncode == 1 and "MOVED pin R601.1: intent net LOAD_EN, schematic net GND" in r2.stdout and not c2,
          next((l for l in r2.stdout.splitlines() if l.startswith("MOVED")), "no MOVED line"))
    gone = tmp / "gone.xml"
    gone.write_text(re.sub(r'\s*<node ref="C502" pin="\d"\s*/>', "", re.sub(r'\s*<comp ref="C502">.*?</comp>', "", t, flags=re.S)))
    _, c3, r3 = run([SCRIPTS / "netlist_diff.py", base_dir, gone])
    check("netlist_diff.py: a part removed from the netlist (C502) = exit 1 with a MISSING line", r3.returncode == 1 and "MISSING part C502" in r3.stdout and not c3)
    stored = tmp / "stored.yaml"
    comps, nets, nc, _, _, _, _ = load(base_dir)
    stored.write_text(yaml.safe_dump(built(comps, nets, nc), sort_keys=True, width=160, allow_unicode=True))
    _, c4, r4 = run([SCRIPTS / "intent_check.py", "--dir", base_dir, "--stored", stored])
    check("intent_check.py: stored netlist built from the same blocks = no STALE line, exit 0", r4.returncode == 0 and "STALE" not in r4.stdout and not c4)
    stored.write_text(stored.read_text().replace("R601.1", "R601.2x", 1))
    lines, c5, r5 = run([SCRIPTS / "intent_check.py", "--dir", base_dir, "--stored", stored])
    check("intent_check.py: stored netlist edited by one pin = STALE line, exit 1", r5.returncode == 1 and any(l.startswith("STALE") for l in lines) and not c5)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--no-kicad", action="store_true")
    ap.add_argument("--emit-kicad")
    ap.add_argument("--dir")
    a = ap.parse_args()
    if a.emit_kicad:
        emit_kicad(a.dir or SRC, a.emit_kicad)
        print("wrote", a.emit_kicad)
        return 0
    only = set(a.only.split(",")) if a.only else None
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="intent_seed_"))
    try:
        base_dir = tmp / "base"
        shutil.copytree(SRC, base_dir)
        base_xml = tmp / "base.xml"
        emit_kicad(base_dir, base_xml)
        base, crash0 = run_intent(base_dir)
        kbase, kcrash0 = run_kicad(base_xml, base_dir)
        print(f"baseline: {len(base)} failure / error lines on the block files, {len(kbase)} on the synthetic KiCad netlist"
              + ("  (BASELINE CRASHED)" if crash0 or kcrash0 else ""))
        bad_tests = 0 if only else self_tests(tmp, base_dir, base_xml)
        print(f"\n{'id':5} {'intent':11} {'kicad':11} {'want':4}  fault")
        missed, blind, total = [], [], 0
        for fid, name, fname, fn, want, opt in FAULTS:
            if only and fid not in only:
                continue
            total += 1
            if fn is None:
                blind.append((fid, name, opt["blind"], "not injectable"))
                print(f"{fid:5} {'-':11} {'-':11} {'-':4}  {name}  [blind spot: {opt['blind']}]")
                continue
            d = tmp / fid
            shutil.copytree(SRC, d)
            f = d / fname
            if getattr(fn, "text", False):
                f.write_text(fn(f.read_text()))
            else:
                b = yaml.safe_load(f.read_text())
                fn(b)
                f.write_text(yaml.safe_dump(b, sort_keys=False, width=200, allow_unicode=True))
            new, crash = run_intent(d)
            v1, line = verdict(new - base, crash, want)
            v2 = "n/a"
            if not a.no_kicad and opt.get("kicad", True) and "blind" not in opt:
                try:
                    emit_kicad(d, d / "net.xml")
                    knew, kcrash = run_kicad(d / "net.xml", base_dir)
                    v2, _ = verdict(knew - kbase, kcrash, want)
                except (ValueError, AssertionError) as e:
                    v2 = "CRASH"
                    line = line or str(e)
            shutil.rmtree(d)
            wshow = "ERR" if want.startswith("ERROR") else want.replace("\\d+", "*")
            print(f"{fid:5} {v1:11} {v2:11} {wshow:4}  {name}")
            if line:
                print(f"{'':35}{line[:150]}")
            if "blind" in opt:
                blind.append((fid, name, opt["blind"], v1))
            elif v1 != "CAUGHT" or v2 not in ("CAUGHT", "n/a"):
                missed.append(fid)
        if blind:
            print("\nKnown blind spots (expected MISSED on an intent netlist):")
            for fid, name, why, got in blind:
                flag = "  <-- now CAUGHT: un-mark it" if got == "CAUGHT" else ""
                print(f"  {fid} {name}\n      why: {why}  (result: {got}){flag}")
        n_exp = total - len(blind)
        print(f"\nRESULT: {n_exp - len(missed)} of {n_exp} seeded faults caught by the rule that ought to catch them"
              f" (intent netlist{'' if a.no_kicad else ' and synthetic KiCad netlist'}); {len(blind)} known blind spots; self-tests failed: {bad_tests}")
        if missed:
            print("NOT CAUGHT:", ", ".join(missed))
        return 1 if missed or bad_tests or crash0 or kcrash0 else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
