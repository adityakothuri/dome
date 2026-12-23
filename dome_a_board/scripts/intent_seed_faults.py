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

Schematic-side seeds K1 to K3 (critic 2026-12-02_fallbacks_b12r2_checks.md H3) change the synthetic KiCad netlist
only and must be caught by netlist_diff.py run with NO switch: K1 pads of a diode exchanged with the pin functions
kept (PAD line), K2 a not-fitted part fitted (DNP line), K3 a value changed (VALUE line). They are printed with the
self-tests and counted as failed self-tests if missed.

Seed sources: S.. = the independent reviewer's 37 seeds (state/CRITIC/2026-12-02_intent_rule_checks.md; S02 and
S05d re-targeted because commit 9f6831b removed their parts; S07d and S24 re-targeted to R114 at 22.6k and A07 made a known blind spot on 2 Dec 2026, because revision 2 of
pack_isolation_a3 changed R114 and left R115 / Q106 as footprints: S02 now moves the Pi shutdown gate pull-down R1019 to
the FET side of series R1015, S05d swaps the two circuits of the present J1201). A.. = the first author's 14.
N.. = added with this rewrite. B.. = blind spots. X.. = the 18 seeds of the second independent review
(2026-12-02_fallbacks_b12r2_checks.md: fallback, option and bring-up parts), each with the rule that ought to catch it.
V.. = added 2 Dec 2026 for the pack-isolation circuit V4 (D-026, D-028; state/calcs/pack_isolation_a2.md 1.3): ideal diodes,
their controllers, the second A stage, the charger rail, the fallback links, and the pack-isolation walk R23.
W.. = the seeds of the review of V4 (2026-12-02_v4_netlist_and_rules.md H9, section 5) against R23: the 7 isolation faults the old walk missed, the 4 it
caught, the 2 edits of the rules table that silenced it, and its EN seed. Y.. = 15 more of the same kind added with the closed-world rewrite of R23.
Z.. = added 2 Dec 2026 for revision 2 of state/calcs/pack_isolation_a3.md (gated dock bypass, A pack sense / stage-off / test load, A2 NTC comparator,
charge monitor): the seven self-consistent faults its reviewer found passing the first issue's checks (2026-12-02_pack_isolation_a3.md section 5; Z01 to Z07),
and 15 more on the new parts and their rule rows.
D-046 to D-057 (4 Dec 2026): D46a to D57a and M1a / M1b (OV barrier, ICHG legs, A-pack temperature gates, charger I2C buffer, Dd EN feeds, soft pack-node caps, button ESD; the two pin moves critic 2026-12-04_overnight_4 M1 found unseen).
D-044 (3 Dec 2026): D44a to D44h (new rule R28 per-pack charge sense; R1, R3, R9 on the monitor U502).
V7 (3 Dec 2026): S09, S25, A07, A10, N10, Y06, Z03, Z04, Z11, Z16, Z22, V6h, V6i, V6g3, V6g4 re-targeted (their parts were removed by the M5 cuts or changed by C1). V7a to V7f (rule R27 off paths: a single-FET dock charge path that EN low cannot stop must FAIL; the LM74800 pull-down, VS capacitor and OV pin).
V6g (3 Dec 2026): V6g1 to V6g7 (rule R26 soft-termination capacitors) and blind spot V6g8 (unlimited bus load: trace_widths.py --self-test owns it); V6e3 and V6d7 re-targeted (J1001 two +5 V circuits).
V6e (3 Dec 2026): V6e1 to V6e4 (R1205 curve, J1001 +5 V / GND / AM_EN circuits, SL_OUT typing) and blind spot V6e5 (net typed below its sources: the calcs own it);
X08 and V6d7 re-targeted (R1205 is 21.5k; J1001.13 is no longer empty).
V6d (2 Dec 2026): V6d1 to V6d7 (rule R25 test pads, the empty J1001 circuit 13); S21, N04, V6o, V6p and V6c5 re-targeted because the recovery timer was removed.
V6b (2 Dec 2026, critic 2026-12-02_v6_netlist): V6j to V6p (J1201 pack-plug part, U1201 walk row, CVSGND, RGND, D1202, recovery timer) and B03 un-blinded.
V6 (2 Dec 2026, D-029): seeds whose parts were removed are re-targeted at the V6 circuit (marked 'V6 re-target' in their text) or retired
(Z01, Z05, Z06, Z08, Z10, Z13, Z14, Z17, Z18, Z20, Z23, Z24, Z25, Y15: their circuits are gone; V6b: X11, the Starlink force-on resistor, retired with JP1203 / R1228); V6a to V6i are added for the new arrangements.
A seed with options rules=fn runs against an edited COPY of rules.yaml (a table edit); every other seed uses the real file.

The synthetic KiCad netlist (emit_kicad) has the structure kicad-cli 10 writes for `--format kicadxml`
(<export><components><comp ref><value/><fields/><property name="dnp"/>..., <nets><net name><node ref pin
pinfunction/>): discretes get pad numbers plus a pin function (D G S / A K / P N), local nets a leading '/',
unconnected pins a net named 'unconnected-(REF-PadN)'. The pad numbers of a discrete are the ones its block-file
note gives (intent_lib.pad_map; several pads for one function become several nodes), else 1, 2, 3 in pin order.
The part number goes into a field named MPN. It is a test input, not a schematic.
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

from intent_lib import NAMED_PIN_SETS, built, load, pad_map, pins_of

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
        if c.get("part"):
            ET.SubElement(fs, "field", name="MPN").text = str(c["part"])
        if c.get("dnp"):
            ET.SubElement(e, "property", name="dnp")
        named = not isinstance(c["pins"], int) and any(set(map(str, c["pins"])) <= s for s in NAMED_PIN_SETS)
        pm = pad_map(c)[0] if named else None
        for i, p in enumerate(pins_of(c), 1):
            if pm:
                pad[f"{ref}.{p}"] = [(n, p) for n, fn in sorted(pm.items()) if fn == p]
            else:
                pad[f"{ref}.{p}"] = [(str(i), p) if named else (p, "")]
    ns = ET.SubElement(root, "nets")
    code = 0

    def add(name, pins):
        nonlocal code
        code += 1
        n = ET.SubElement(ns, "net", code=str(code), name=name)
        for p in pins:
            for num, fn in pad.get(p, []):
                attrs = {"ref": p.split(".")[0], "pin": num}
                if fn:
                    attrs["pinfunction"] = fn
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


def move_new(pin, net):
    """Put a pin that is on no net (an nc entry removed first) onto a net."""
    def f(b):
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


def undnp(ref):
    def f(b):
        assert b["components"][ref].get("dnp"), f"{ref} is not DNP"
        del b["components"][ref]["dnp"]
    return f


def seq(*fns):
    def f(b):
        for fn in fns:
            fn(b)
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


def add_d(ref, part, net_a, net_k):
    def f(b):
        b["components"][ref] = {"role": "seeded diode", "part": part, "value": "Schottky 1 A, 100 V, SOD-123W", "pins": ["A", "K"]}
        b["nets"].setdefault(net_a, {"pins": []}).setdefault("pins", []).append(f"{ref}.A")
        b["nets"].setdefault(net_k, {"pins": []}).setdefault("pins", []).append(f"{ref}.K")
    return f


def add_fet(ref, net_d, net_g, net_s):
    def f(b):
        b["components"][ref] = {"role": "seeded FET", "part": "NTMFS5C670NLT1G", "value": "60 V", "pins": ["D", "G", "S"]}
        for pin, net in (("D", net_d), ("G", net_g), ("S", net_s)):
            b["nets"].setdefault(net, {"pins": []}).setdefault("pins", []).append(f"{ref}.{pin}")
    return f


def add_part(ref, comp, conn):
    """A seeded part of any kind: comp = its component entry, conn = {pin: net}."""
    def f(b):
        b["components"][ref] = dict(comp)
        for pin, net in conn.items():
            b["nets"].setdefault(net, {"pins": []}).setdefault("pins", []).append(f"{ref}.{pin}")
    return f


def tst_com(b):
    """Seed Z01: the two A test loads share one new net (a self-consistent edit: class and v typed as on the nets it replaces)."""
    b["nets"]["TST_COM"] = {"class": "signal", "v": 26.0, "pins": []}
    for pin in ("R355.2", "R365.2", "Q351.D", "Q361.D"):
        move(pin, "TST_COM")(b)
    for n in ("A1_TST", "A2_TST"):
        assert not b["nets"][n]["pins"]
        del b["nets"][n]


def nothing(b):
    """No netlist fault: the seed is an edit of the rules table alone (options: rules=...)."""


# Edits of a COPY of rules.yaml (options: rules=fn). The real file is never touched; the faulted copy is passed with --rules.
def rules_del(*path):
    def f(r):
        d = r
        for k in path[:-1]:
            d = d[k]
        del d[path[-1]]
    return f


def rules_stop(net):
    def f(r):
        r["pack_isolation"]["stop_nets"].append(net)
    return f


def rules_seq(*fns):
    def f(r):
        for fn in fns:
            fn(r)
    return f


def rules_set(path, value):
    def f(r):
        d = r
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
    return f


def rules_row_del(fet, key):
    def f(r):
        row = next(d for d in r["pack_isolation"]["ideal_diodes"] if d["fet"] == fet)
        del row[key]
    return f


def rules_row_set(fet, key, value):
    def f(r):
        row = next(d for d in r["pack_isolation"]["ideal_diodes"] if d["fet"] == fet)
        row[key] = value
    return f


def net_v(net, new):
    def f(b):
        assert "v" in b["nets"][net], f"{net} has no typed v in this block"
        b["nets"][net]["v"] = new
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
#            rules=fn     the run uses a copy of rules.yaml edited by fn (a table edit that must not silence the rule)
FAULTS = [
    # ---- the reviewer's 37
    ("S01", "Q101 (buck high side) drain and source swapped", B01, swap("Q101.D", "Q101.S"), "R12", {}),
    ("S01b", "Q102 (buck low side) drain and source swapped", B01, swap("Q102.D", "Q102.S"), "R12", {}),
    ("S01c", "V6 re-target (2 Dec 2026, D-029): pack A1 crowbar TVS D306 reversed (anode on PK_A1: no crowbar for a reversed pack, a forward diode for a good one)", B03, swap("D306.A", "D306.K"), "R11", {}),
    ("S02", "D-065 re-target (4 Dec 2026; R1203 removed with SL_DEN, DEN tied to IN): Starlink IN pull-down R1211 moved behind series R1201 (on the pin side): SL_SW_EN has no pull-down on the line", B12, move("R1211.1", "SL_IN"), "R2", {}),
    ("S03", "SRP filter R105 taken from the battery end of R102", B01, move("R105.1", "CHG_BAT"), "R1", {}),
    ("S04a", "V6 re-target (2 Dec 2026, D-029): second pull-up on I2C_A_SDA to PI_3V3 (B10)", B10, add_r("R1099", "10k 1% 0402", "I2C_A_SDA", "PI_3V3"), "R3", {}),
    ("S04b", "V6 re-target (2 Dec 2026, D-029): second pull-up on I2C_A_SDA to +5V_PI (B10)", B10, add_r("R1098", "10k 1% 0402", "I2C_A_SDA", "+5V_PI"), "R3", {}),
    ("S05a", "J301 battery header circuits 1 and 3 swapped", B03, swap("J301.1", "J301.3"), "R5", {}),
    ("S05b", "J201 PV header circuits 1 and 3 swapped", B02, swap("J201.1", "J201.3"), "R5", {}),
    ("S05c", "J1001 +5 V circuit 10 (V7 calcs; was 19) swapped with circuit 14 (V6c: 5 V on the J2 button line PWRBTN_A; V6: was ID_SC)", B10, swap("J1001.10", "J1001.14"), "R5", {}),
    ("S05d", "J1201 circuits 1 and 2 swapped (re-targeted: J1201 is now 2 circuits)", B12, swap("J1201.1", "J1201.2"), "R5", {}),
    ("S06a", "V6 re-target (2 Dec 2026, D-029): R459 (dock 2 charge-diode EN pull-down) not fitted", B04, dnp("R459"), "R2", {}),
    ("S06b", "V6 re-target (2 Dec 2026, D-029): R1211 (Starlink IN pull-down) not fitted", B12, dnp("R1211"), "R2", {}),
    ("S07a", "Pi buck FB bottom R1003 10.0k -> 1.00k (46 V asked of a 5 V rail)", B10, value("R1003", "10.0k", "1.00k"), "R4", {}),
    ("S07b", "V6 re-target (2 Dec 2026, D-029): Pi buck EN divider bottom R1007 10.7k -> 1.07k (the Pi rail never starts: 106 V asked)", B10, value("R1007", "10.7k", "1.07k"), "R4", {}),
    ("S07c", "charger ACOV bottom R109 (D-064 re-target: 26.1k, one part) -> 2.61k", B01, value("R109", "26.1k", "2.61k"), "R4", {}),
    ("S07d", "charger RICHG1 R114 (D-068: 15.8k behind R181) -> 1.58k (same decade error)", B01, value("R114", "15.8k", "1.58k"), "R4", {}),
    ("S08", "INA228 A1 (U501.1) from GND to PI_3V3: 0x44 = the SHT40 (V6 rail)", B03, move("U501.1", "PI_3V3"), "R3", {}),
    ("S09", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed; S09 kept on its part): dock 1 charge-path EN pull-down R429 2.7k -> 470k", B04, value("R429", "2.7k", "470k"), "R2", {}),
    ("S10", "polymer C127 reversed", B01, swap("C127.P", "C127.N"), "R6", {}),
    ("S11", "RBAT_SNS R102 5 mohm -> 50 mohm", B01, value("R102", "5 mohm", "50 mohm"), "R4", {}),
    ("S12", "U101 SCL and SDA swapped", B01, swap("U101.1", "U101.2"), "R3", {}),
    ("S13", "U101 HIDRV1 and LODRV1 swapped", B01, swap("U101.27", "U101.25"), "R12", {}),
    ("S14", "battery TVS D301 reversed", B03, swap("D301.A", "D301.K"), "R11", {}),
    ("S15", "INA228 decoupling C502 deleted", B03, delete("C502"), "R9", {}),
    ("S16", "second R113 line (470k) in the same file", B01,
     text_append_dup('R113: {role: "seeded duplicate", value: "470k 1% 0603", pins: [1, 2]}'), "ERROR.*duplicate key", {"kicad": False}),
    ("S17", "FB absorb leg R112 wired to FBG, not FB", B01, move("R112.1", "CHG_FBG"), "R4", {}),
    ("S18", "V6 re-target (2 Dec 2026, D-029): Starlink switch line pulled UP: 10 k from SL_SW_EN to PI_3V3 (dish ON whenever the Pi 3.3 V is up)", B12, add_r("R1299", "10k 1% 0603", "SL_SW_EN", "PI_3V3"), "R2", {}),
    ("S19", "C502 written '0.1 uF 6.3 V 0402' (no dielectric)", B03, setv("C502", "0.1 uF 6.3 V 0402"), "R6", {}),
    ("S20", "bootstrap C118 25 V -> 4 V", B01, value("C118", "25 V", "4 V"), "R6", {}),
    ("S21", "V6d re-target (2 Dec 2026, timer removed): LED-gate pull-down R1703 taken to +5V_PI instead of GND (5 V on Pi GPIO13; V6c: was the pet-line pull-down R1027, V6: the button pull-up R1705, both removed)", "B17_ui.yaml", move("R1703.2", "+5V_PI"), "R7", {}),
    ("S22", "U101 SRP pin put on the CHG_SRN net", B01, move("U101.14", "CHG_SRN"), "R1", {}),
    ("S23", "U101 FB and FBG swapped", B01, swap("U101.12", "U101.11"), "R4", {}),
    ("S24", "R114 (D-068 15.8k) -> 0R (a 0 ohm set-point resistor crashed the old script; re-targeted 2 Dec 2026 from R115, which is a not-fitted footprint since revision 2 of pack_isolation_a3)", B01, value("R114", "15.8k", "0R"), "R4", {}),
    ("S25", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): a second bus-A pull-up set, 100R from I2C_A_SDA to PI_3V3 (the Pi's 1.8 k is the one set)", B10, add_r("R1099", "100R 1% 0402", "I2C_A_SDA", "PI_3V3"), "R3", {}),
    ("S26", "CE strap R122 not fitted (V6: R121 is removed; the CE pin is then held high by the bus divider, charger off for good: caught by the default build, R16)", B01, dnp("R122"), "R16", {}),
    ("S27", "PV_POS declared 48 V, not 87.1 V, in _shared.yaml", "_shared.yaml", shared_v("PV_POS", 48), "R13", {"kicad": False}),
    # ---- the first author's 14
    ("A01", "swap SRP and SRN on the BQ25756", B01, swap("U101.14", "U101.13"), "R1", {}),
    ("A02", "swap ACP and ACN on the BQ25756", B01, swap("U101.30", "U101.29"), "R1", {}),
    ("A03", "swap IN+ and IN- on the INA228", B03, swap("U501.10", "U501.9"), "R1", {}),
    ("A04", "flip dock header J401 polarity", B04, swap("J401.1", "J401.2"), "R5", {}),
    ("A05", "flip dock header J431 polarity", B04, swap("J431.1", "J431.2"), "R5", {}),
    ("A06", "FB bottom resistor R111 32.0k -> 3.20k", B01, value("R111", "32.0k", "3.20k"), "R4", {}),
    ("A07", "D-069 re-target: charger input-limit resistor R117 7.15k -> 1.0k (50 A input limit with the 2 mohm RAC_SNS, over the PV fuse)", B01, value("R117", "7.15k", "1.0k"), "R4", {}),
    ("A08", "V6 re-target (2 Dec 2026, D-029): AudioMoth EN pull-down R1402 not fitted", B14, dnp("R1402"), "R2", {}),
    ("A09", "D-065 re-target (4 Dec 2026; R1203 removed): the new ICHG_A_EN pull-down R180 removed (A-pair ceiling leg floats on with the Pi off)", B01, delete("R180"), "R2", {}),
    ("A10", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): a 10 k pull-up from I2C_A_SCL to PI_3V3 added on the board (two pull-up sets on bus A)", B10, add_r("R1098", "10k 1% 0402", "I2C_A_SCL", "PI_3V3"), "R3", {}),
    ("A11", "V6 re-target (2 Dec 2026, D-029): ADS1115 address text changed to the INA228's (0x40)", B04, role_text("U465", "0x48", "0x40"), "R3", {"kicad": False}),
    ("A12", "INA228 supply decoupling C502 16 V -> 4 V", B03, value("C502", "16 V", "4 V"), "R6", {}),
    ("A13", "V6 re-target (2 Dec 2026, D-029): Pi line SL_SW_EN typed 5.3 V", "_shared.yaml", shared_v("SL_SW_EN", 5.3), "R7", {"kicad": False}),
    ("A14", "FB top resistor value made TBD", B01, setv("R110", "TBD 0.1% 0805"), "R8", {}),
    # ---- added with this rewrite
    ("N01", "V6 re-target (2 Dec 2026, D-029): 0 ohm link between PI_3V3 and +5V_PI", B10, add_r("R1097", "0R 0402", "PI_3V3", "+5V_PI"), "R10", {}),
    ("N02", "Starlink output TVS D1204 reversed", B12, swap("D1204.A", "D1204.K"), "R11", {}),
    ("N03", "V6 re-target (2 Dec 2026, D-029): Pi buck EN divider top R1023 97.6k -> 9.76k (rail starts at about 2.4 V, never cuts)", B10, value("R1023", "97.6k", "9.76k"), "R4", {}),
    ("N04", "V6d re-target (2 Dec 2026, timer removed): AudioMoth switch EN U1401.3 put on the bus-A clock (a part not in the bus table on SCL). V6c: was the timer DONE on SCL, V6: the HAT EEPROM A0 strap, both removed", B14, move("U1401.3", "I2C_A_SCL"), "R3", {}),
    ("N05", "ADS1115 ADDR (U465.1) strapped to PI_3V3: 0x49 (V6 rail)", B04, move("U465.1", "PI_3V3"), "R3", {}),
    ("N06", "a connector that is not in rules.yaml (V6: in B10, on PI_3V3)", B10, add_conn("J1099", "GND", "PI_3V3"), "R5", {}),
    ("N07", "Pi buck EN divider bottom R1007 not fitted (EN floats ON, no low-voltage cut; V6: caught by the set-point rows, the EN is no longer an off-by-default enable)", B10, dnp("R1007"), "R4", {}),
    ("N08", "V6 re-target (2 Dec 2026, D-029): Pi force-on jumper JP1001 drawn as a fitted 0 ohm link", B10, field("JP1001", "value", "0R 0603"), "R16", {}),
    ("N09", "Pi FB top resistor R1020 taken to GND instead of the FB pin", B10, move("R1020.2", "GND"), "R4", {}),
    ("N10", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed) (B15 moved to removed/): ADS1115 decoupling C469 not fitted", B04, dnp("C469"), "R9", {}),
    ("N11", "ideal-diode FET Q1001 drain and source swapped", B10, swap("Q1001.D", "Q1001.S"), "R12", {}),
    ("N12", "resistor value that is not a number ('sixteen k')", B01, setv("R114", "sixteen k 1% 0603"), "R4", {}),
    ("N13", "tantalum-polymer C1403 reversed", B14, swap("C1403.P", "C1403.N"), "R6", {}),
    ("N14", "V6 re-target (2 Dec 2026, D-029; V7: VLOAD is VBAT_SYS): PI_5V_PG pull-up R1008 taken to VBAT_SYS (26 V on a 6 V pin; no rule: the PG line is a test pad only since V6)", B10, move("R1008.2", "VBAT_SYS"), "-", {"blind": "V6: PG is a test pad, in no logic domain and no set-point; was caught by R7 while it went to the MCU"}),
    ("N15", "two sense nets shorted: CHG_SRP and CHG_SRN merged into one net (20.5 'overlapping label')", B01, merge("CHG_SRP", "CHG_SRN"), "R1", {}),
    ("N16", "V6 re-target (2 Dec 2026, D-029): BTG7016A OUT pins split: U1201.14 on SL_OUT instead of SL_VIN", B12, move("U1201.14", "SL_OUT"), "R12", {}),
    ("N17", "V6 re-target (2 Dec 2026, D-029): Starlink trip resistor ROCT R1204 30.1k -> 3.01k", B12, value("R1204", "30.1k", "3.01k"), "R4", {}),
    ("N18", "PV fuse F201 lcsc made TBD", B02, field("F201", "lcsc", "TBD"), "R8", {}),
    # ---- the second reviewer's 18 (fallback, option and bring-up parts; critic 2026-12-02_fallbacks_b12r2_checks.md)
    ("X01", "D203 reversed (anode on PV_POS)", B02, swap("D203.A", "D203.K"), "R11", {}),
    ("X02", "charger disable link JP102 not fitted: charger off for good", B01, dnp("JP102"), "R16", {}),
    ("X03", "CE pull-up R142 returned to GND: removing JP102 no longer disables the charger", B01, move("R142.2", "GND"), "R17", {}),
    ("X04", "V6 re-target (2 Dec 2026, D-029): Starlink output link JP1201 not fitted: SL_OUT has no source", B12, dnp("JP1201"), "R15", {}),
    ("X05", "external-charger pad TP112.1 on CHG_BAT instead of CHG_BUS (text of 2 Dec: the pad moved from VBAT_SYS to CHG_BUS with V4)", B01, move("TP112.1", "CHG_BAT"), "R17", {}),
    ("X06", "external-charger pad TP203.2 on PV_NEG instead of GND", B02, move("TP203.2", "PV_NEG"), "R17", {}),
    ("X07", "V6b re-target (JP1203 / R1228 removed): a 2.2 k from PI_3V3 to the Starlink switch line SL_SW_EN (dish IN high whenever the Pi 3.3 V is up)", B12, add_r("R1298", "2.2k 1% 0402", "PI_3V3", "SL_SW_EN"), "R2", {}),
    ("X08", "V6e re-target (3 Dec 2026: R1205 is now 21.5k, curve 3): Starlink I2t resistor R1205 21.5k -> 97.6k", B12, value("R1205", "21.5k", "97.6k"), "R4", {}),
    ("X09", "J1201 changed to a Micro-Fit 2-circuit header (8.5 A), same pins", B12,
     seq(field("J1201", "part", "Molex 43045-0200"), setv("J1201", "Micro-Fit 3.0 right angle, 2 circuits, tin; 600 V; 18 AWG 8.5 A per circuit")), "R18", {}),
    ("X10", "negative clamp D1201 marked not fitted", B12, dnp("D1201"), "R16", {}),
    ("X12", "TS lead resistor R141 2.2 k with the divider unchanged (hot cut-off 64 C)", B01, setv("R141", "2.2k 1% 1206"), "R4", {}),
    ("X13", "battery fuse F301 10 A -> 30 A", B03, value("F301", "10 A", "30 A"), "R19", {}),
    ("X14", "ADC clamp D1202 cathode to +5V_PI: pad clamped at 5.6 V", B12, move("D1202.K", "+5V_PI"), "R21", {}),
    ("X15", "TS clamp D105 fitted as a 12 V zener", B01,
     seq(undnp("D105"), field("D105", "part", "BZT52C12"), setv("D105", "12 V zener (11.4 to 12.7 V at 5 mA), 500 mW, SOD-123")), "R22", {}),
    ("X16", "V6 re-target (2 Dec 2026, D-029): Starlink sense resistor R1207 1.00k -> 10.0k (ten times the voltage into the ADC)", B12, value("R1207", "1.00k", "10.0k"), "R4", {}),
    ("X17", "NTC bench stand-in R140 left fitted: hot cut-off at 26 C, no cold cut-off", B01, undnp("R140"), "R16", {}),
    ("X18", "V6 re-target (2 Dec 2026, D-029): CE divider top R142 taken to PI_3V3 instead of VBAT_SYS (JP102 out no longer disables the charger with the Pi halted)", B01, move("R142.1", "PI_3V3"), "R17", {}),
    # ---- pack isolation V4 (2 Dec 2026): the new circuit of B01 / B03 / B04
    ("V01", "discharge diode FET Q305 (A1) drain and source swapped: it conducts bank to pack", B03, swap("Q305.D", "Q305.S"), "R12", {}),
    ("V01b", "the same fault against the pack-isolation walk: Q305 reversed", B03, swap("Q305.D", "Q305.S"), "R23", {}),
    ("V02", "charge diode FET Q307 (A1) drain and source swapped: pack A1 feeds the charger rail", B03, swap("Q307.D", "Q307.S"), "R12", {}),
    ("V02b", "the same fault against the pack-isolation walk: Q307 reversed", B03, swap("Q307.D", "Q307.S"), "R23", {}),
    ("V03", "controller U302 ANODE (pin 6) and CATHODE (pin 4) swapped", B03, swap("U302.4", "U302.6"), "R12", {}),
    ("V03b", "the same fault against the pack-isolation walk: U302 ANODE / CATHODE swapped", B03, swap("U302.4", "U302.6"), "R23", {}),
    ("V04", "controller U437 (dock 2 charge diode) ANODE and CATHODE swapped", B04, swap("U437.4", "U437.6"), "R12", {}),
    ("V05", "V6 re-target (2 Dec 2026, D-029): pack A1 tied straight to BAT_BANK past its diodes: F301.2 on BAT_BANK", B03, move("F301.2", "BAT_BANK"), "R23", {}),
    ("V06", "two packs shorted together: 0 ohm link between PK_A1 and PK_A2", B03, add_r("R399", "0R 0603", "PK_A1", "PK_A2"), "R23", {}),
    ("V07", "fallback level B link JP302 (PK_A1 to BAT_BANK) fitted", B03, undnp("JP302"), "R16", {}),
    ("V07b", "the same fault against the pack-isolation walk: JP302 fitted", B03, undnp("JP302"), "R23", {}),
    ("V08", "fallback level A link JP103 (CHG_BUS to PK_A1) fitted: pack A1 can charge the others", B01, undnp("JP103"), "R16", {}),
    ("V08b", "the same fault against the pack-isolation walk: JP103 fitted", B01, undnp("JP103"), "R23", {}),
    ("V09", "second A pack fuse F321 10 A -> 30 A", B03, value("F321", "10 A", "30 A"), "R19", {}),
    ("V10", "controller supply pin on the wrong net: U324.2 (A pin of the A2 charge path, D-050 re-target: was U324.6 ANODE of the LM74700) on BAT_BANK instead of A2_CHG_IN", B03, move("U324.2", "BAT_BANK"), "R12", {}),
    ("V11", "charger landed on VBAT_SYS instead of CHG_LINK: JP101.2 on VBAT_SYS (no pack is charged; D-046 re-target: the R17 rows now name CHG_BUS by TP113, the barrier relation row catches it)", B01, move("JP101.2", "VBAT_SYS"), "R12", {}),
    ("V11b", "the same fault against the source walk: the charger no longer reaches the charger rail and the pack nodes", B01, move("JP101.2", "VBAT_SYS"), "R15", {}),
    ("V12", "external-charger pad TP112.1 on VBAT_SYS instead of CHG_BUS (it would charge nothing)", B01, move("TP112.1", "VBAT_SYS"), "R17", {}),
    ("V13", "discharge diode enable R314 fed from CHG_BUS instead of VLOAD (diode off whenever the sun is down)", B03, move("R314.1", "CHG_BUS"), "R12", {}),
    ("V14", "charge-pump capacitor C306 from VCAP to GND instead of VCAP to ANODE", B03, move("C306.2", "GND"), "R12", {}),
    ("V15", "second A header J321 circuits 1 and 3 swapped (pack reversed at the header)", B03, swap("J321.1", "J321.3"), "R5", {}),
    ("V16", "V6 re-target (2 Dec 2026, D-029): dock 1 charge-diode EN default NOT off: R429 to PI_3V3 instead of GND", B04, move("R429.2", "PI_3V3"), "R2", {}),
    ("V17", "gate of Q306 taken to the other controller's GATE net (two FETs on U302, U303 drives nothing)", B03, move("Q306.G", "A1_DDA_G"), "R12", {}),
    ("V18", "charger rail clamp D107 reversed (anode on CHG_BUS)", B01, swap("D107.A", "D107.K"), "R11", {}),
    ("V19", "pack-side clamp D326 of the second A stage not fitted", B03, dnp("D326"), "R16", {}),
    ("V20", "V6 re-target (2 Dec 2026, D-029): dock 1 tied straight to BAT_BANK past its diodes: F401.2 on BAT_BANK", B04, move("F401.2", "BAT_BANK"), "R23", {}),
    ("V21", "charge diode FET Q435 (dock 2) drain and source swapped", B04, swap("Q435.D", "Q435.S"), "R12", {}),
    ("V22", "fallback level B link JP104 (CHG_BUS to VBAT_SYS) fitted alone", B01, undnp("JP104"), "R16", {}),
    ("V22b", "the same fault against the pack-isolation walk: JP104 fitted", B01, undnp("JP104"), "R23", {}),
    ("V23", "V6 re-target (2 Dec 2026, D-029): CE divider bottom R159 280k -> 28.0k (CE never reaches VIH with JP102 out)", B01, value("R159", "280k", "28.0k"), "R4", {}),
    ("V24", "a plain Schottky from PK_A2 to PK_A1 (pack A2 charges pack A1 through a diode)", B03, add_d("D399", "PMEG10010ELRX", "PK_A2", "PK_A1"), "R23", {}),
    ("V25", "second discharge controller U303 of A1 deleted (Q306 gate floats)", B03, delete("U303"), "R12", {}),
    ("V26", "pack node capacitor C413 (P1_PK to GND: ANODE of the Dd pair, CATHODE of Dc) deleted", B04, delete("C413"), "R9", {}),
    ("V27", "charge-pump capacitor C306 0.47 uF -> 47 nF (under the 0.1 uF minimum)", B03, value("C306", "0.47 uF", "47 nF"), "R12", {}),
    ("V28", "discharge diode enable resistor R315 10k -> 1M", B03, value("R315", "10k", "1M"), "R12", {}),
    ("V29", "pack node PK_A2 typed 14.6 V instead of 26.0 V", B03, net_v("PK_A2", 14.6), "R13", {"kicad": False}),
    ("V30", "an extra FET with no controller between BAT_BANK (source) and PK_A1 (drain), not in the ideal-diode list", B03,
     add_fet("Q399", "PK_A1", "A1_DDA_G", "BAT_BANK"), "R23", {}),
    ("V31", "BAT_BANK capacitor C310 at the A1 discharge diodes 0.1 uF -> 10 nF with C330 deleted as well (CATHODE minimum 0.1 uF; C503 to C506 are not on file as the diode capacitors)", B03,
     seq(value("C310", "0.1 uF", "10 nF"), delete("C330")), "R9", {}),
    ("V32", "CHG_BUS capacitor C311 at the A1 charge diode deleted (C331 of A2 is on the same net in the same block)", B03, delete("C311"), "R9", {}),
    # ---- R23 closed world (critic 2026-12-02_v4_netlist_and_rules.md H9, section 5): W = the reviewer's seeds, the 7 that the old walk missed, the 4 it caught,
    #      the 2 table edits that silenced it and the EN seed it called 'not an isolation fault'; Y = added with the rewrite, same kind
    ("W01", "0 ohm from the gate of discharge diode Q305 to its charge-pump net (FET permanently on)", B03, add_r("R398", "0R 0603", "A1_DDA_G", "A1_DDA_VCAP"), "R23", {}),
    ("W02", "10 k from the gate of charge diode Q307 to BAT_BANK", B03, add_r("R398", "10k 1% 0402", "A1_DC_G", "BAT_BANK"), "R23", {}),
    ("W03", "a Schottky declared with pins [1, 2] (not A / K) from PK_A2 to PK_A1", B03,
     add_part("D398", {"role": "seeded diode", "part": "PMEG10010ELRX", "value": "Schottky 1 A, 100 V, SOD-123W", "pins": [1, 2]}, {1: "PK_A2", 2: "PK_A1"}), "R23", {}),
    ("W04", "a ferrite bead between PK_A1 and PK_A2", B03, add_part("FB398", {"role": "seeded ferrite bead", "value": "600 ohm at 100 MHz, 3 A, 0805", "pins": [1, 2]}, {1: "PK_A1", 2: "PK_A2"}), "R23", {}),
    ("W05", "a switch between PK_A1 and PK_A2", B03, add_part("SW398", {"role": "seeded slide switch", "value": "SPST 6 A", "pins": [1, 2]}, {1: "PK_A1", 2: "PK_A2"}), "R23", {}),
    ("W06", "an IC with pins on two pack nodes (U390: 1 PK_A1, 2 PK_A2, 3 GND)", B03,
     add_part("U390", {"role": "seeded IC", "part": "SOME-IC", "value": "3-pin IC", "pins": 3}, {1: "PK_A1", 2: "PK_A2", 3: "GND"}), "R23", {}),
    ("W07", "GND pin (7) of the A1 charge-path controller U304 on PK_A1 (D-050 re-target: LM74800 GND is pin 7)", B03, move("U304.7", "PK_A1"), "R23", {}),
    ("W08", "0 ohm across discharge diode Q305 (PK_A1 to BAT_BANK)", B03, add_r("R398", "0R 1206", "PK_A1", "BAT_BANK"), "R23", {}),
    ("W09", "100 k between PK_A1 and PK_A2", B03, add_r("R398", "100k 1% 0402", "PK_A1", "PK_A2"), "R23", {}),
    ("W10", "0 ohm from VBAT_SYS (V7: was VLOAD) to PK_A1", B03, add_r("R398", "0R 1206", "VBAT_SYS", "PK_A1"), "R23", {}),
    ("W11", "0 ohm from P2_PK to PK_A1", B04, add_r("R498", "0R 1206", "P2_PK", "PK_A1"), "R23", {}),
    ("W12", "the same 0 ohm P2_PK to PK_A1, with pack P2 deleted from the rules table (the edit that silenced R23)", B04, add_r("R498", "0R 1206", "P2_PK", "PK_A1"), "R23",
     {"rules": rules_del("pack_isolation", "packs", "P2")}),
    ("W13", "F301.2 on BAT_BANK, with BAT_BANK added to stop_nets in the rules table (the edit that silenced R23; V6 re-target)", B03, move("F301.2", "BAT_BANK"), "R23",
     {"rules": rules_stop("BAT_BANK")}),
    ("W14", "an extra 10 k from the EN net of discharge diode U302 to PI_3V3 (V6 rail)", B03,
     add_r("R398", "10k 1% 0402", "A1_DDA_EN", "PI_3V3"), "R23", {}),
    ("Y01", "a part named C399 with the value 0R between PK_A1 and PK_A2 (a link in a capacitor's reference)", B03, add_r("C399", "0R 0603", "PK_A1", "PK_A2"), "R23", {}),
    ("Y02", "a 3-pin switch between the two dock pack nodes (SW497: 1 P1_PK, 2 P2_PK, 3 GND)", B04,
     add_part("SW497", {"role": "seeded changeover switch", "value": "SPDT 6 A", "pins": 3}, {1: "P1_PK", 2: "P2_PK", 3: "GND"}), "R23", {}),
    ("Y03", "a 2-circuit header between P1_PK and P2_PK (a jumper position)", B04, add_part("J498", {"role": "seeded header, 2 circuits", "value": "2 circuits", "pins": 2}, {1: "P1_PK", 2: "P2_PK"}), "R23", {}),
    ("Y04", "1 k from the charge-pump net of dock 1 charge path U407 (V7: P1_DC_CAP) to BAT_BANK", B04, add_r("R497", "1k 1% 0402", "P1_DC_CAP", "BAT_BANK"), "R23", {}),
    ("Y05", "EN pull-up R178 of the A2 charge path fed from VBAT_SYS instead of REGN (D-050 re-target: R316 / R336 removed)", B01, move("R178.1", "VBAT_SYS"), "R23", {}),
    ("Y06", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): bank monitor U501 IN- (pin 9) on the dock 1 pack node P1_PK: the monitor's inputs join a pack node to the bank", B03, move("U501.9", "P1_PK"), "R23", {}),
    ("Y07", "a 2-pin diode with pins [1, 2] from P1_PK to CHG_BUS, around charge diode Q405", B04,
     add_part("D497", {"role": "seeded diode", "part": "PMEG10010ELRX", "value": "Schottky 1 A, 100 V, SOD-123W", "pins": [1, 2]}, {1: "P1_PK", 2: "CHG_BUS"}), "R23", {}),
    ("Y08", "a fitted link from the gate of dock 2 charge diode Q435 to its charge-pump net", B04,
     add_part("JP497", {"role": "seeded link", "value": "0R link 0603", "pins": [1, 2]}, {1: "P2_DC_G", 2: "P2_DC_CAP"}), "R23", {}),
    ("Y09", "V6 re-target (2 Dec 2026, D-029): GND pin (2) of dock 1 charge-diode controller U407 on P1_PORT", B04, move("U407.2", "P1_PORT"), "R23", {}),
    ("Y10", "a transistor with its base on P1_PK and its emitter on P2_PK (base-emitter junction as the path; collector on GND)", B04,
     add_part("Q498", {"role": "seeded NPN", "part": "MMBT3904LT1G", "value": "40 V 200 mA", "pins": ["B", "E", "C"]}, {"B": "P1_PK", "E": "P2_PK", "C": "GND"}), "R23", {}),
    ("Y11", "a pad pair (TP498, 2 pads) between P1_PK and P2_PK", B04, add_part("TP498", {"role": "seeded pad pair", "pins": 2}, {1: "P1_PK", 2: "P2_PK"}), "R23", {}),
    ("Y12", "V6 re-target (2 Dec 2026, D-029): table edit alone: the classified row of the bank monitor U501 deleted", B03, nothing, "R23",
     {"rules": rules_del("pack_isolation", "classified", "U501")}),
    ("Y13", "table edit alone: pack P2 moved from packs to other_sources (J431.2 called 'not a pack')", B04, nothing, "R23",
     {"rules": rules_seq(rules_del("pack_isolation", "packs", "P2"), rules_set(("pack_isolation", "other_sources", "J431.2"), "seeded: not a pack"))}),
    ("Y14", "U322 GND pin on PK_A2, with the gnd field deleted from the Q325 row of the rules table (D-050 re-target: the Q307 row moved to the switch table)", B03, move("U322.2", "PK_A2"), "R23",
     {"rules": rules_row_del("Q325", "gnd")}),
    ("V33", "one diode FET shorted drain to source, or one gate stuck high (critic 2026-12-02 pack_isolation_a2 H1)", None, None, "-",
     {"blind": "a failed part is not a netlist property: the guarantee is not single-fault tolerant (owner's open question, D-028 item 3a)"}),
    # ---- known blind spots on an intent netlist (expected MISSED)
    # ---- revision 2 of pack_isolation_a3 (2 Dec 2026): the new circuits of B01 / B03 / B04 / B08. Z01 to Z07 = the reviewer's seven
    ("Z02", "A2 comparator inputs swapped on channel A (U102.2 and U102.3: cold comparator inverted)", B01, swap("U102.2", "U102.3"), "R12", {}),
    ("Z03", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): bank monitor polarity swapped (U501.9 IN- and U501.10 IN+: discharge reads negative)", B03, swap("U501.9", "U501.10"), "R1", {}),
    ("Z04", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): bank monitor A1 strap (U501.1) to SDA: address 0x48, collides with the ADS1115 U465", B03, move("U501.1", "I2C_A_SDA"), "R3", {}),
    ("Z07", "D-068 re-target: R114 15.8k -> 1.58k (about 6 A with no firmware)", B01, value("R114", "15.8k", "1.58k"), "R4", {}),
    ("Z09", "V6 re-target (2 Dec 2026, D-029): dock 1 charge-diode EN pull-down R429 not fitted: the EN follows the Pi pad only", B04, dnp("R429"), "R2", {}),
    ("Z11", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): bank monitor bus pin U501.8 on CHG_BUS (the charger rail) instead of BAT_BANK", B03, move("U501.8", "CHG_BUS"), "R23", {}),
    ("Z12", "A2 comparator supplied from PI_3V3 instead of REGN (U102.8): thresholds no longer a ratio of REGN, and dead with the Pi halted (V6 rail)", B01, move("U102.8", "PI_3V3"), "R12", {}),
    ("Z15", "A2 NTC zener D108 fitted (the protection option before the owner's ruling and without its divider change)", B01, undnp("D108"), "R16", {}),
    ("Z16", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): absorb-leg FET gate pull-down R113 not fitted (CHG_VABS floats with the Pi off)", B01, dnp("R113"), "R2", {}),
    ("Z19", "hysteresis feedback R157 on the hot tap instead of pin 5 (negative feedback on channel B)", B01, move("R157.2", "CHG_TS_HOT"), "R12", {}),
    ("Z21", "ADS1115 AIN2 back on GND (U465.6): the A2 NTC node is no longer readable", B04, move("U465.6", "GND"), "R12", {}),
    ("Z22", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed): table edit alone: the classified row of the Pi buck U1001 deleted (a part on VBAT_SYS with no row)", B10, nothing, "R23",
     {"rules": rules_del("pack_isolation", "classified", "U1001")}),
    # ---- V6 (2 Dec 2026, D-029): the board without the MCU, the port switches and the A stages (fuse + crowbar + isolation cell per pack, Pi-driven enables, BTG7016A)
    ("V6a", "dock 1 crowbar TVS D401 reversed (anode on the port)", B04, swap("D401.A", "D401.K"), "R11", {}),
    ("V6b", "dock 2 fuse F431 missing (deleted; port and pack node no longer joined)", B04, delete("F431"), "R19", {}),
    ("V6c", "pack A2 fuse F321 bridged: 0 ohm from BATA2_P to PK_A2 in parallel (a fuse with a link across it)", B03, add_r("R399", "0R 1206", "BATA2_P", "PK_A2"), "R10", {}),
    ("V6d", "dock charge enables crossed at the harness (J1001.1 and J1001.6 swapped)", B10, swap("J1001.1", "J1001.6"), "R5", {}),
    ("V6e", "Starlink switch IN and DEN swapped at the part (U1201.2 and U1201.3)", B12, swap("U1201.2", "U1201.3"), "R12", {}),
    ("V6f", "dock 2 charge-diode EN tied to CHG_BUS through 10 k again (the pre-V6 wiring: the dock is live whenever the charger runs)", B04, add_r("R498", "10k 1% 0402", "P2_CHG_EN", "CHG_BUS"), "R2", {}),
    ("V6g", "Pi buck EN divider top R1023 taken from VBAT_SYS's neighbour CHG_BUS (the Pi would run only by day)", B10, move("R1023.1", "CHG_BUS"), "R12", {}),
    ("V6h", "V7 re-target (LM74800 switch row): table edit alone: the dock 1 switch row says its EN resistor R430 comes from GND (the pre-V6b pull-down wiring) instead of the Pi line", B04, nothing, "R23",
     {"rules": lambda r: next(d for d in r["pack_isolation"]["ideal_diode_switches"] if d["ctrl"] == "U407").__setitem__("en_from", "GND")}),
    ("V6i", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed) (U601): discharge diode Dd-a of A1 EN feed R314 taken from VBAT_SYS to GND (that diode off for good)", B03, move("R314.1", "GND"), "R12", {}),
    # ---- V6b (2 Dec 2026, critic 2026-12-02_v6_netlist H2, M5; recovery timer): each with the rule that ought to catch it
    ("V6j", "Starlink header J1201 back to the dock-port part (Mini-Fit Jr 39-30-1020): a wing-pack plug mates with it", B12,
     seq(field("J1201", "part", "Molex 39-30-1020"), field("J1201", "lcsc", "C240832")), "R23", {}),
    ("V6k", "table edit alone: the BTG7016A row deleted from pack_isolation classified (the walk no longer reaches J1201)", B12, nothing, "R23",
     {"rules": rules_del("pack_isolation", "classified", "U1201")}),
    ("V6l", "critic M5 seed: BTG7016A CVSGND C1201 low side moved from the device GND pin to board GND", B12, move("C1201.2", "GND"), "R12", {}),
    ("V6m", "critic M5 seed: BTG7016A RGND R1206 47R -> 4.7k (the logic ground lifts, IN never reaches its threshold)", B12, value("R1206", "47R", "4.7k"), "R4", {}),
    ("V6n", "Starlink ADC clamp D1202 marked not fitted", B12, dnp("D1202"), "R16", {}),
    ("V6o", "V6d re-target (timer removed; was R1025 to GND): BTG7016A IN pin U1201.2 put straight on the Pi line SL_SW_EN, bypassing RIN R1201", B12, move("U1201.2", "SL_SW_EN"), "R12", {}),
    ("V6p", "V6d re-target (timer removed; was REXT R1024 165k -> 300k): Pi FB top part R1020 (V7 calcs: 909R) -> 10.0k (buck output about 5.7 V)", B10, value("R1020", "909R", "10.0k"), "R4", {}),
    # ---- V6c (2 Dec 2026, D-030): panel button to the Pi's J2 pads, LED kept, dedicated timer pet
    ("V6c1", "button lines swapped onto a GPIO at the harness: J2 line J1001.14 and the LED GPIO circuit J1001.16 exchanged (the button would short Pi GPIO13's line, J2 gets the LED gate)", B10,
     swap("J1001.14", "J1001.16"), "R24", {}),
    ("V6c2", "button contact 2 tied to board GND at J1701 (circuit 4 back to GND as before V6c: a J2 pad of unknown polarity grounded)", "B17_ui.yaml", move("J1701.4", "GND"), "R24", {}),
    ("V6c3", "LED anode resistor R1701 not fitted (LED dark; a later 0 ohm fix would put the Pi 3.3 V straight on J1701 pin 1)", "B17_ui.yaml", dnp("R1701"), "R16", {}),
    ("V6c4", "a 1 M resistor from PWRBTN_A to GND (a part on a J2 line other than the button and its ESD diode; D-057 re-target: D1701 is fitted by default now)", "B17_ui.yaml", add_r("R1798", "1M 1% 0402", "PWRBTN_A", "GND"), "R24", {}),
    ("V6c5", "V6d re-target (timer removed; was the pet-line pull-down R1027): LED-gate pull-down R1703 not fitted (LED ring gate floats with the Pi halted)", "B17_ui.yaml", dnp("R1703"), "R2", {}),
    # ---- V6d (2 Dec 2026): recovery timer removed, J1001 circuit 13 empty; new rule R25 test pads (critic 2026-12-02_v6b_netlist M9, ground truth 16.3)
    ("V6d1", "Pi buck EN test pad TP1005 deleted (PI_5V_EN, the enable line, has no pad)", B10, delete("TP1005"), "R25", {}),
    ("V6d2", "SL_OUT test pad TP1205 deleted (a rail of rail_sources with no pad)", B12, delete("TP1205"), "R25", {}),
    ("V6d3", "AudioMoth EN test pad TP1403 moved from AM_EN to GND", B14, move("TP1403.1", "GND"), "R25", {}),
    ("V6d4", "table edit plus fault: the U1001.1 row deleted from test_pads en_pins AND TP1005 deleted (the name check must still see PI_5V_EN)", B10, delete("TP1005"), "R25",
     {"rules": lambda r: r["test_pads"].__setitem__("en_pins", [e for e in r["test_pads"]["en_pins"] if e["pin"] != "U1001.1"])}),
    ("V6d5", "table edit alone: an exemption added for PI_5V_EN, which has its pad (a stale exemption)", B10, nothing, "R25",
     {"rules": lambda r: r["test_pads"]["exempt"].append({"net": "PI_5V_EN", "why": "seeded"})}),
    ("V6d6", "dock 1 charge-diode EN pad TP407 marked not fitted (P1_CHG_ENP and the Pi line P1_CHG_EN left with no pad)", B04, dnp("TP407"), "R25", {}),
    ("V6d7", "V7 calcs re-target (D-038: +5 V on 10 / 20): +5 V circuit J1001.10 left without a terminal (one +5 V circuit)", B10,
     seq(lambda b: b["nets"]["+5V_PI"]["pins"].remove("J1001.10"), lambda b: b.__setitem__("nc", dict(b.get("nc") or {}, **{"J1001.10": "seeded"}))), "R5", {}),
    # ---- V6e (3 Dec 2026): J1001 four +5 V / four GND circuits, AM_EN on circuit 13; BTG7016A I2t curve 3 (R1205 21.5k); power nets re-typed
    ("V6e1", "Starlink I2t resistor R1205 back to 9.76k (curve 1: 8.3 A for ever, 104 % of the J1201 VH derated rating, Tj 149 C)", B12, value("R1205", "21.5k", "9.76k"), "R4", {}),
    ("V6e2", "harness AM_EN and GND exchanged back (AM_EN on circuit 8 beside +5 V circuit 9, GND on 13)", B10, swap("J1001.8", "J1001.13"), "R5", {}),
    ("V6e3", "V7 calcs re-target (D-038: 9 is GND): GND circuit J1001.9 moved to +5 V (three +5 V circuits, the Pi has two 5 V pins)", B10,
     move("J1001.9", "+5V_PI"), "R5", {}),
    ("V6e4", "SL_OUT typed back at the curve-1 ceiling 8.3 A (the J1201 contact current over its derated 8.0 A)", B12, lambda b: b["nets"]["SL_OUT"].__setitem__("i", 8.3), "R18", {"kicad": False}),   # net current is an intent field (as S27, V29)
    ("V6e5", "a power net typed below what its sources deliver (for example +5V_PI back at 5 A against the 9.8 A buck limit)", None, None, "-",
     {"blind": "the rules do not know what a net's sources deliver: state/calcs/trace_widths.py section 2.4 flags it (and protection_coordination.py C3, C4, C7-cu), not intent_rules.py"}),
    # ---- V6g (3 Dec 2026, critic 2026-12-03_plan_freeze fixes 2 and 4, M2): soft-termination capacitors (rule R26), J1001 two +5 V circuits
    ("V6g1", "bank-node C310 back to a standard-termination part (Samsung CL10B104KB8NNNC, C14663) with the value kept", B03,
     seq(field("C310", "part", "CL10B104KB8NNNC"), field("C310", "lcsc", "C14663")), "R26", {}),
    ("V6g2", "C1202 (VLOAD at the dish switch) keeps the GCJ part number but gets another LCSC number (C14663)", B12, field("C1202", "lcsc", "C14663"), "R26", {}),
    ("V6g3", "V7 re-target (3 Dec 2026, critic 2026-12-03 M5: the part of the V6 seed is removed) (C601): C416 value 0.1 uF -> 0.47 uF with the 0.1 uF GCJ part kept (part and value disagree)", B04, value("C416", "0.1 uF", "0.47 uF"), "R26", {}),
    ("V6g4", "a new standard-termination 10 uF 50 V ceramic on VBAT_SYS (V7: was VLOAD) (C1099, CL31B106KBHNNNE), not listed", B10,
     lambda b: (b["components"].__setitem__("C1099", {"role": "seeded part", "part": "CL31B106KBHNNNE", "lcsc": "C89632", "value": "10 uF 50 V X7R 1206", "pins": [1, 2]}),
                b["nets"]["VBAT_SYS"]["pins"].append("C1099.1"), b["nets"]["GND"]["pins"].append("C1099.2")), "R26", {}),
    ("V6g5", "table edit alone: C1007 dropped from the OPEN list of flex_caps (a standard part on VBAT_SYS nobody listed; D-053 re-target: C503 removed)", "B10_pi.yaml", nothing, "R26",
     {"rules": lambda r: [g.__setitem__("refs", [x for x in g["refs"] if x != "C1007"]) for g in r["flex_caps"]["open"]]}),
    ("V6g6", "placement note removed from C310 (H2 placement rule)", B03, lambda b: b["components"]["C310"].pop("placement"), "R26", {"kicad": False}),
    ("V6g7", "table edit alone: VBAT_SYS dropped from flex_caps nets (the Pi buck input ceramics leave the rule's scope; D-053 re-target: BAT_BANK has only soft parts now)", "B10_pi.yaml", nothing, "R26",
     {"rules": lambda r: r["flex_caps"].__setitem__("nets", [n for n in r["flex_caps"]["nets"] if n != "VBAT_SYS"])}),
    ("V6g8", "critic seed S4: a new high-side switch on VLOAD whose output net has no `i` (a load with no declared limiter)", None, None, "-",
     {"blind": "intent_rules.py does not know loads and limiters: state/calcs/trace_widths.py reads the bus load list from the netlist and STOPS on it (V6g, fix 4); seeded by `trace_widths.py --self-test` T1 to T6"}),
    # ---- V7 (3 Dec 2026, critic 2026-12-03 C1): 'off' must mean off. R27 walks the Pi-switched dock charge paths with every gate off (body diodes only)
    ("V7a", "dock 1 charge path back to ONE FET (the V6 LM74700 case the critic found): HGATE FET Q408 removed, the middle node joined to P1_PK; with EN low Q405's body diode still charges the dock",
     B04, seq(delete("Q408"), merge("P1_PK", "P1_DC_MID")), "R27", {}),
    ("V7b", "dock 2 HGATE FET Q438 drawn reversed (drain on P2_PK, source on the middle node): both body diodes point CHG_BUS -> dock, EN low blocks nothing",
     B04, swap("Q438.D", "Q438.S"), "R27", {}),
    ("V7c", "table edit alone: the off_paths row of dock 1 deleted (the Pi-switched path is no longer walked with its gates off)", B04, nothing, "R27",
     {"rules": lambda r: r["off_paths"].__setitem__("paths", [e for e in r["off_paths"]["paths"] if e.get("ctrl") != "U407"])}),
    ("V7c2", "table edit alone: the off_paths row of the A1 charge path deleted (D-050: the comparator-switched path no longer walked)", B03, nothing, "R27",
     {"rules": lambda r: r["off_paths"].__setitem__("paths", [e for e in r["off_paths"]["paths"] if e.get("ctrl") != "U304"])}),
    ("V7d", "dock 1 EN pull-down R429 2.7k -> 4.7k (the V6 value): the Pi pad pull-up lifts EN to 0.39 V, over the LM74800 shutdown level 0.3 V", B04, value("R429", "2.7k", "4.7k"), "R2", {}),
    ("V7e", "dock 2 LM74800 VS capacitor C446 not fitted", B04, dnp("C446"), "R9", {}),
    ("V7f", "dock 1 LM74800 OV pin taken off GND to the middle node (HGATE then held off by OV: the dock never charges)", B04, move("U407.5", "P1_DC_MID"), "R23", {}),
    # ---- D-044 (3 Dec 2026): per-pack charge sense. R28 (new) holds one listed shunt in each pack charge path; R1, R3, R9 hold the monitor U502
    ("D44a", "A1 charge path back on CHG_BUS: Q307 source and U304 ANODE moved off A1_CHG_IN, so shunt R317 carries nothing (A1 charge current unmeasured)",
     B03, seq(move("Q307.S", "CHG_BUS"), move("U304.2", "CHG_BUS")), "R28", {}),
    ("D44b", "dock L shunt R453 not fitted (dock L charge path open, or bridged by hand on the bench and then unmeasured)", B04, dnp("R453"), "R28", {}),
    ("D44c", "0 ohm link fitted from CHG_BUS to A2_CHG_IN beside shunt R337 (shunt bypassed, A2 reads about zero)", B03, add_r("R399", "0R 0603", "CHG_BUS", "A2_CHG_IN"), "R28", {}),
    ("D44d", "U502 SENSE3+ / SENSE3- swapped on the dock R shunt R423 (reads negative, clamps at zero in unipolar mode)", B03, swap("U502.8", "U502.7"), "R1", {}),
    ("D44e", "U502 ADDRSEL tied to VDD instead of GND (0x1F, not the 0x10 of the I2C map)", B03, move("U502.6", "PI_3V3"), "R3", {}),
    ("D44f", "table edit alone: the sense_pairs row of shunt R317 deleted (nothing checks that U502 reads the A1 shunt)", B03, nothing, "R28",
     {"rules": lambda r: r.__setitem__("sense_pairs", [e for e in r["sense_pairs"] if e.get("shunt") != "R317"])}),
    ("D44g", "A2 shunt R337 drawn as 500 mohm instead of 5 mohm (100 x the reading, 7 W at 3.7 A)", B03, value("R337", "5 mohm", "500 mohm"), "R28", {}),
    ("D44h", "U502 VDD bypass C507 not fitted", B03, dnp("C507"), "R9", {}),
    # D-046 to D-057 (4 Dec 2026, overnight audit fixes; logged in overnight/STATE.md)
    ("D46a", "OV barrier ladder top R164 drawn 1.24k instead of 124k (trip at 1.4 V: the barrier never closes, no charging)", B01, value("R164", "124k", "1.24k"), "R4", {}),
    ("D46b", "OV barrier bypassed: JP101.2 back on CHG_BUS (a shorted Q101 reaches every pack again)", B01, move("JP101.2", "CHG_BUS"), "R12", {}),
    ("D46c", "OV barrier HGATE FET Q109 source left on the common-drain node (switch shorted out)", B01, move("Q109.S", "CHG_OVP_MID"), "R12", {}),
    ("D47a", "D-068 re-target: ICHG pin series resistor R181 6.81k -> 0.681k (pin ceiling about 73 A with any dock line on)", B01, value("R181", "6.81k", "0.681k"), "R4", {}),
    ("D47b", "Q110 gate on PI_3V3 instead of the dock 1 line (ceiling raised whenever the Pi runs, not only with the dock on)", B01, move("Q110.G", "PI_3V3"), "R12", {}),
    ("D50a", "A1 comparator outputs back on the charger TS pin (one A NTC out of window stops ALL charging again)", B01, seq(move("U104.1", "CHG_TS"), move("U104.7", "CHG_TS")), "R12", {}),
    ("D50b", "A1 enable pull-up R177 from CHG_BUS instead of REGN (14.6 V on the comparator outputs, 7 V abs; A1 path on with REGN down)", B01, move("R177.1", "CHG_BUS"), "R23", {}),
    ("D50c", "TS fixed divider R172 drawn 6.8k instead of 12.7k (TS at 40 % of REGN: JEITA warm band, charge voltage cut)", B01, value("R172", "12.7k", "6.8k"), "R4", {}),
    ("D51a", "charger buffer U106 VCCA on PI_3V3 instead of REGN (the dead charger is never isolated from bus A)", B01, move("U106.1", "PI_3V3"), "R12", {}),
    ("D51b", "charger-side pull-up R174 to PI_3V3 instead of REGN", B01, move("R174.1", "PI_3V3"), "R3", {}),
    ("D48a", "A1 discharge diode a EN feed R314 back on VBAT_SYS (the pair shuts down in a bus collapse)", B03, move("R314.1", "VBAT_SYS"), "R12", {}),
    ("D53a", "pack-node capacitor C309 back to a standard-termination 1 uF part", B03, field("C309", "part", "CL10A105KB8NNNC"), "R26", {}),
    ("D57a", "button ESD diode D1701 not fitted again (default build says fitted, D-057)", "B17_ui.yaml", dnp("D1701"), "R16", {}),
    ("M1a", "critic overnight_4 M1: PAC1954 PWRDN (U502.16) moved from PI_3V3 to GND (monitor powered down, SMBus dead)", B03, move("U502.16", "GND"), "R12", {}),
    ("M1b", "critic overnight_4 M1: ADS1115 AIN0 / AIN1 swapped (dock 1 gated on dock 2's NTC)", B04, swap("U465.4", "U465.5"), "R12", {}),
    # ---- D-062 to D-067 (4 Dec 2026, critic 2026-12-04_solar_audit): its six PV seeds A to F made permanent (A re-targeted to the D-064 R109), and seeds on the new parts
    ("PVA", "audit seed A (re-targeted to D-064): ACOV bottom R109 26.1k -> 22.6k (ACOV 61.4 V, over the 54 V stand-off and the 57.9 V cold breakdown)", B01, value("R109", "26.1k", "22.6k"), "R4", {}),
    ("PVB", "audit seed B: J201 circuits 1 and 3 swapped (PV+ on the PV- pin)", B02, swap("J201.1", "J201.3"), "R5", {}),
    ("PVC", "audit seed C (D-069 re-target): input-limit resistor R117 7.15k -> 11.8k (ILIM 4.2 A, under the 6 A Isc)", B01, value("R117", "7.15k", "11.8k"), "R4", {}),
    ("PVD", "audit seed D: second PV TVS D204 not fitted", B02, dnp("D204"), "R16", {}),
    ("PVE", "audit seed E: Q201 drain and source swapped", B02, swap("Q201.D", "Q201.S"), "R12", {}),
    ("PVF", "audit seed F (H4, MISSED before R29): D201 drawn as 5.0SMDJ33CA (33 V stand-off on the 52 V string: conducts the 6 A Isc, the fuse never opens)", B02, field("D201", "part", "5.0SMDJ33CA/TR13"), "R29", {}),
    ("PVF2", "D204 drawn as a part with no rating row (5.0SMDJ48CA): stand-off unchecked", B02, field("D204", "part", "5.0SMDJ48CA"), "R29", {}),
    ("PVF3", "table edit alone: the 5.0SMDJ54CA rating row deleted from pv_tvs (D201 / D204 then unchecked)", B02, nothing, "R29",
     {"rules": lambda r: r["pv_tvs"]["parts"].pop("5.0SMDJ54CA/TR13")}),
    ("PVF4", "D201 drawn as 5.0SMDJ58CA (clamp 93.6 V, over 85 V with no accepted row)", B02, field("D201", "part", "5.0SMDJ58CA"), "R29", {}),
    ("C1a", "D205 (Q201 drain-source clamp) not fitted", B02, dnp("D205"), "R16", {}),
    ("C1b", "D-070 re-target: D206 reversed: anode on PV_POS, cathode on GND (the unidirectional clamp forward across the charger input)", B02, swap("D206.A", "D206.K"), "R29", {}),
    ("C1c", "D205 drawn as a bidirectional 33 V part across Q201 (conducts a reversed string)", B02, field("D205", "part", "5.0SMDJ33CA/TR13"), "R29", {}),
    ("C1d", "PV_POS-to-GND clamp D206 not fitted (a common-mode surge at night puts VAC at D201 + D205 in series, up to 174 V)", B02, dnp("D206"), "R16", {}),
    ("C1e", "D206 reversed: anode on PV_POS, cathode on GND (forward across the charger input in normal polarity: the string's Isc through it)", B02, swap("D206.A", "D206.K"), "R29", {}),
    ("C2a", "C108 back to the standard-termination 4.7 uF X7S part on CHG_VIN", B01, field("C108", "part", "HMK325C7475KN-TE"), "R26", {}),
    ("C2b", "C1209 back to the standard-termination 4.7 uF X7S part on SL_OUT", B12, field("C1209", "part", "HMK325C7475KN-TE"), "R26", {}),
    ("H1a", "old divider back: R108 130k -> 63.4k (input-regulation floor 20 V: one shaded panel never charges)", B01, value("R108", "130k", "63.4k"), "R4", {}),
    ("H1b", "R108 130k -> 154k (ACOV 54.3 V: over the 54 V TVS stand-off, PWR-001)", B01, value("R108", "130k", "154k"), "R4", {}),
    ("M4a", "D-069 re-target: capacitor split 5 / 3: C104 moved to the panel side of R101 (TI p.61 asks for an equal split)", B01, move("C104.P", "PV_POS"), "R12", {}),
    ("H2a", "D-068 re-target: A-pair leg R179 1.82k -> 0.82k (A-pair ceiling 6.6 A, over 2 x 90 % of the LF-H maximum)", B01, value("R179", "1.82k", "0.82k"), "R4", {}),
    ("H2b", "Q114 gate on PI_3V3 instead of ICHG_A_EN (the A-pair ceiling no longer falls with a Pi reset)", B01, move("Q114.G", "PI_3V3"), "R12", {}),
    ("H2c", "Q112 gate on the charger REGN instead of A1_CHG_EN (the A-pair leg on with A1 out of its window)", B01, move("Q112.G", "CHG_REGN"), "R12", {}),
    ("H2d", "the A-pair chain skips Q113: Q112 source straight to Q114 drain (one A path open is enough to raise the ceiling)", B01, move("Q112.S", "CHG_ICHG_A3"), "R12", {}),
    ("H2e", "D-068 re-target: dock 2 switch Q111 drain moved off the shared node CHG_ICHG_N (dock 2 line no longer raises the ceiling)", B01, move("Q111.D", "CHG_ICHG_A1"), "R4", {}),
    ("H2f", "BTG7016A DEN back on its own line J1001.17 (the Pi line now drives the A-pair ceiling AND the dish diagnosis)", B12, move("R1202.1", "ICHG_A_EN"), "R12", {}),
    # ---- D-068 to D-072 (4 Dec 2026, critic 2026-12-04_D062_D067): its missed seeds K1, K3, K10, K12 made permanent, and seeds on the new parts
    ("K1", "critic K1: D206 LCSC number changed to C522680 (a 33 V part) with the part text kept (JLC places by LCSC number)", B02, field("D206", "lcsc", "C522680"), "R29", {}),
    ("K3", "critic K3: an extra 5.0SMDJ33A from CHG_VIN to GND (converter side of R101: conducts the string every cold day)", B01, add_d("D199", "5.0SMDJ33A", "GND", "CHG_VIN"), "R29", {}),
    ("K10", "critic K10: 0 ohm bridge from CHG_ICHG_N to GND (a failed switch or a solder bridge: the no-firmware ceiling becomes 7.3 A)", B01, add_r("R199", "0R 0603", "CHG_ICHG_N", "GND"), "R4", {}),
    ("K12", "critic K12: an extra 5.0SMDJ33CA from PV_CONN_P to PV_NEG (ahead of F201)", B02, add_part("D299", {"role": "extra TVS (seed)", "part": "5.0SMDJ33CA/TR13", "lcsc": "C522680", "value": "33 V TVS", "pins": [1, 2]}, {"1": "PV_CONN_P", "2": "PV_NEG"}), "R29", {}),
    ("M2a", "both FETs of the dock 1 switch pair bridged (Q110 and Q115 drain to source): the no-firmware ceiling is lost", B01, seq(add_r("R198", "0R 0603", "CHG_ICHG_N", "CHG_ICHG_D1"), add_r("R197", "0R 0603", "CHG_ICHG_D1", "GND")), "R4", {}),
    ("M2b", "Q115 gate on PI_3V3 instead of P1_CHG_EN (the series pair is then one FET)", B01, move("Q115.G", "PI_3V3"), "R12", {}),
    ("M2c", "Q117 removed from the A-pair chain: Q114 source straight to GND", B01, seq(delete("Q117"), move("Q114.S", "GND")), "R4", {}),
    ("M2d", "TP108 moved back onto the ICHG pin net (a slipped probe then shorts the pin: limit disabled)", B01, move("TP108.1", "CHG_ICHG"), "R12", {}),
    ("DEN1", "critic H1: BTG7016A DEN tied straight to the IN line again (R1202 on SL_SW_EN: the CLS PWM reaches DEN)", B12, move("R1202.1", "SL_SW_EN"), "R12", {}),
    ("DEN2", "DEN hold capacitor C1212 removed (DEN follows the PWM through D1205)", B12, delete("C1212"), "R12", {}),
    ("DEN3", "DEN hold bleed R1213 removed (DEN stays high after the dish is off: no address reset, no sleep)", B12, delete("R1213"), "R12", {}),
    ("H3a", "negative common-mode Schottky D207 not fitted", B02, dnp("D207"), "R16", {}),
    ("H3b", "D207 reversed: anode on PV_POS (the string's Isc through it in normal running)", B02, swap("D207.A", "D207.K"), "R12", {}),
    ("H3c", "VAC pin resistor R182 bypassed: VAC pins back on PV_POS", B01, seq(move("U101.32", "PV_POS"), move("U101.33", "PV_POS")), "R12", {}),
    ("H3d", "D203 leg resistor R203 removed: D203 cathode straight on PV_POS", B02, seq(delete("R203"), move("D203.K", "PV_POS")), "R17", {}),
    ("M3a", "D205 drawn as the unidirectional 5.0SMDJ54A with its cathode on GND", B02, seq(field("D205", "part", "5.0SMDJ54A/TR13"), field("D205", "lcsc", "C522700")), "R29", {}),
    ("M4b", "R101 back to 5 mohm with R117 unchanged (input limit 2.8 A: the charger never reaches the string's power)", B01, value("R101", "2 mohm", "5 mohm"), "R4", {}),
    # ---- D-073 to D-077 (4 Dec 2026, critic 2026-12-04_D068_D072): its seeds CR1, CR4, CR9, CR10, CR11 made permanent against the fixed design
    ("CR1", "critic CR1 (re-targeted to D-073): the EVM ICHG RC fitted back ON THE PIN (R137 to pin 9, C134 fitted): a shorted C134 then puts 1.67 k on the pin", B01, seq(undnp("R137"), undnp("C134"), move("R137.1", "CHG_ICHG")), "R4", {}),
    ("CR4", "critic CR4: VAC pin resistor R182 10R -> 1k (24 V lost on the REGN supply: the charger cannot start)", B01, value("R182", "10R", "1k"), "R4", {}),
    ("CR9", "critic CR9: D203 leg resistor R203 47R -> 0R (the H3 fix undone)", B02, value("R203", "47R", "0R"), "R4", {}),
    ("CR10", "critic CR10 (re-targeted to D-074): Q110 gate resistor R183 1M -> 0R: a Q110 drain-gate short raises the no-firmware ceiling to 5.7 A", B01, value("R183", "1M", "0R"), "R4", {}),
    ("CR11", "critic CR11 (re-targeted to D-074): Q112 gate resistor R185 1M -> 0R: a Q112 drain-gate short raises it to 6.2 A into A2", B01, value("R185", "1M", "0R"), "R4", {}),
    ("CR12", "Q114 gate resistor R187 removed, gate straight on ICHG_A_EN", B01, seq(delete("R187"), move("Q114.G", "ICHG_A_EN")), "R4", {}),
    ("M2e", "ACP negative clamp D111 removed", B01, delete("D111"), "R12", {}),
    ("M2f", "VAC pin clamp D110 reversed (forward across the charger input in normal running)", B01, swap("D110.A", "D110.K"), "R12", {}),
    ("V6c6", "a button sense put back on a J2 line: 10 k pull-up from PI_3V3 on PWRBTN_A (loads J2, whose pull-up is not published)", "B17_ui.yaml",
     add_r("R1799", "10k 1% 0402", "PWRBTN_A", "PI_3V3"), "R24", {}),
    ("B01", "10 uF 50 V ceramic C122 drawn as 0402 instead of 1206 (no capacitance left under DC bias)", B01, value("C122", "1206", "0402"), "R6",
     {"blind": "no DC-bias data in the rules: 16.1 'after DC-bias derating' is not checked"}),
    ("B02", "Q101 part number changed to a 30 V FET with the value text left alone (silent substitution)", B01, field("Q101", "part", "SOME-30V-FET"), "R\\d+",
     {"blind": "no rating table per part number: FET / diode / TVS voltage ratings are outside R6 (the 20.4 derating script, state/calcs/derating.py, owns them)"}),
    ("B03", "V6 re-target (2 Dec 2026, D-029): Starlink RIS_PROT R1208 4.7k -> 47R (no current limit into the ADC clamp). V6b: no longer blind (R4 value row)", B12, value("R1208", "4.7k", "47R"), "R4", {}),
    ("B04", "TPS56837 MODE resistor R1001 10k -> 100k (other frequency / current limit row)", B10, value("R1001", "10k", "100k"), "R\\d+",
     {"blind": "MODE table row not written as a rule (listed under 'not covered')"}),
    ("B05", "undersized power trace (20.5)", None, None, "-", {"blind": "needs the routed board: copper-capacity script of 20.4, Phase 5"}),
    ("B06", "footprint with the wrong pitch (20.5)", None, None, "-", {"blind": "needs footprints: footprint audit of 20.2, Phase 3"}),
    ("B07", "decoupling capacitor present but 20 mm from its pin", None, None, "-", {"blind": "needs placement: R9 checks presence only"}),
    ("B08", "pads of a diode or FET exchanged on its symbol, on a part whose block note gives no pad numbers (D202, the power FETs: K1 on one of the 44 such parts)",
     None, None, "-", {"blind": "not a netlist property and no datasheet pad line in the intent: netlist_diff.py prints 'pad order NOT CHECKED' for the part "
                                "and exits 1 unless --allow-unchecked-pads; the 20.2 footprint audit owns it"}),
    ("B09", "the fallback is wired as its note says and still does harm: a common-positive charger (Genasun GV-5) landed on TP112 / TP203 (critic C1)",
     None, None, "-", {"blind": "needs the external charger's manual, not the netlist: R17 only holds the pads where the STOP note says they are"}),
]


# ----------------------------------------------------------------------------------------------------- the harness
def run(cmd):
    r = subprocess.run([PY] + [str(x) for x in cmd], capture_output=True, text=True, cwd=str(ROOT))
    lines = {l for l in r.stdout.splitlines() if l.startswith(("FAIL", "ERROR", "STALE"))}
    crash = r.returncode not in (0, 1) or "Traceback" in r.stderr or "RESULT:" not in r.stdout
    return lines, crash, r


def run_intent(d, rules=None):
    a, ca, _ = run([SCRIPTS / "intent_check.py", "--dir", d])
    b, cb, _ = run([SCRIPTS / "intent_rules.py", "--dir", d, "--rules", rules or SRC / "rules.yaml", "-q"])
    return a | b, ca or cb


def run_kicad(xml, meta, rules=None):
    lines, crash, _ = run([SCRIPTS / "intent_rules.py", "--kicad-netlist", xml, "--dir", meta, "--rules", rules or SRC / "rules.yaml", "-q"])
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
    _, c1, r1 = run([SCRIPTS / "netlist_diff.py", base_dir, base_xml, "--allow-unchecked-pads"])
    check("netlist_diff.py --allow-unchecked-pads: block files against their own synthetic netlist = IDENTICAL, exit 0",
          r1.returncode == 0 and not c1 and "RESULT: IDENTICAL" in r1.stdout, r1.stdout.strip().splitlines()[-2])
    _, c0, r0 = run([SCRIPTS / "netlist_diff.py", base_dir, base_xml])
    n_un = sum(1 for l in r0.stdout.splitlines() if l.startswith("UNCHECKED pads ") and "pad order NOT CHECKED here: footprint audit (ground truth 20.2) owns it" in l)
    check("netlist_diff.py with no switch: one 'pad order NOT CHECKED' line per part with no pad mapping, exit 1, no difference counted",
          r0.returncode == 1 and not c0 and n_un > 0 and "differences: 0" in r0.stdout and "RESULT: INCOMPLETE" in r0.stdout, f"{n_un} parts not checked")
    comps0 = load(base_dir)[0]
    facts = {"D203": {"1": "A", "3": "K"}, "D106": {"1": "K", "2": "A"}, "D101": {"1": "K", "2": "A"}, "Q105": {"1": "G", "2": "S", "3": "D"},
             "D103": {"1": "A", "2": "A", "3": "K"}}
    got = {r: pad_map(comps0[r])[0] for r in facts}
    check("pad mapping read from the block notes: BAS21 D203 1 = A, 3 = K; BAT54HT1G D106 1 = K, 2 = A; PMEG D101 1 = K; NX138BK Q105 1 G, 2 S, 3 D; "
          "FSV12100V D103 pads 1, 2 anode, 3 cathode (the notes cite bas21.md p.2, bat54ht1g.md p.1 / p.4, pmeg10010elr.md p.1, nx138bk.md p.2)",
          got == facts, "" if got == facts else str(got))
    check("pad mapping: a part whose note gives no pad numbers has none (D202: 'neither sheet read numbers the two terminals')", pad_map(comps0["D202"])[0] is None)
    t = base_xml.read_text()
    m = re.search(r'\s*<node ref="R429" pin="1"\s*/>', t)   # V6: was R601.1 on LOAD_EN (net removed)
    moved = tmp / "moved.xml"
    moved.write_text(re.sub(r'(<net code="\d+" name="GND">)', r'\1\n      <node ref="R429" pin="1"/>', t[: m.start()] + t[m.end():], count=1) if m else t)
    _, c2, r2 = run([SCRIPTS / "netlist_diff.py", base_dir, moved, "--allow-unchecked-pads"])
    check("netlist_diff.py: one pin moved in the netlist (R429.1 from P1_CHG_EN to GND; V6, was R601.1 on LOAD_EN) = exit 1 with a MOVED line",
          bool(m) and r2.returncode == 1 and "MOVED pin R429.1: intent net P1_CHG_EN, schematic net GND" in r2.stdout and not c2,
          next((l for l in r2.stdout.splitlines() if l.startswith("MOVED")), "no MOVED line"))
    gone = tmp / "gone.xml"
    gone.write_text(re.sub(r'\s*<node ref="C502" pin="\d"\s*/>', "", re.sub(r'\s*<comp ref="C502">.*?</comp>', "", t, flags=re.S)))
    _, c3, r3 = run([SCRIPTS / "netlist_diff.py", base_dir, gone, "--allow-unchecked-pads"])
    check("netlist_diff.py: a part removed from the netlist (C502) = exit 1 with a MISSING line", r3.returncode == 1 and "MISSING part C502" in r3.stdout and not c3)
    # ---- schematic-side seeds K1 to K3: the synthetic netlist is changed, the intent is not; default diff, no switch
    def kseed(kid, name, text, ok_edit, want):
        f = tmp / f"{kid}.xml"
        f.write_text(text)
        _, ck, rk = run([SCRIPTS / "netlist_diff.py", base_dir, f])
        hit = [l for l in rk.stdout.splitlines() if l.startswith(want)]
        check(f"{kid} {name}: caught by the default diff (a line starting '{want}', RESULT: DIFFERENT, exit 1)",
              ok_edit and rk.returncode == 1 and not ck and bool(hit) and "RESULT: DIFFERENT" in rk.stdout, hit[0][:140] if hit else "no such line")

    a1 = re.search(r'<node ref="D203" pin="1" pinfunction="A"\s*/>', t)
    k1 = re.search(r'<node ref="D203" pin="3" pinfunction="K"\s*/>', t)
    t1 = t.replace(a1.group(0), '<node ref="D203" pin="3" pinfunction="A"/>').replace(k1.group(0), '<node ref="D203" pin="1" pinfunction="K"/>') if a1 and k1 else t
    kseed("K1", "schematic only: D203 pads 1 and 3 exchanged, pin functions and nets kept", t1, bool(a1 and k1), "PAD D203")
    m2 = re.search(r'(<comp ref="D105">.*?)\s*<property name="dnp"\s*/>(.*?</comp>)', t, flags=re.S)
    t2 = t[: m2.start()] + m2.group(1) + m2.group(2) + t[m2.end():] if m2 else t
    kseed("K2", "schematic only: D105 fitted (not fitted in the intent)", t2, bool(m2), "DNP D105")
    m3 = re.search(r'(<comp ref="R1204">\s*<value>)30\.1k', t)
    t3 = t[: m3.start()] + m3.group(1) + "24.9k" + t[m3.end():] if m3 else t
    kseed("K3", "schematic only: R1204 30.1 k -> 24.9 k (V6: BTG7016A ROCT)", t3, bool(m3), "VALUE R1204")
    stored = tmp / "stored.yaml"
    comps, nets, nc, _, _, _, _ = load(base_dir)
    stored.write_text(yaml.safe_dump(built(comps, nets, nc), sort_keys=True, width=160, allow_unicode=True))
    _, c4, r4 = run([SCRIPTS / "intent_check.py", "--dir", base_dir, "--stored", stored])
    check("intent_check.py: stored netlist built from the same blocks = no STALE line, exit 0", r4.returncode == 0 and "STALE" not in r4.stdout and not c4)
    stored.write_text(stored.read_text().replace("R429.1", "R429.2x", 1))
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
            rules = None
            if opt.get("rules"):   # a table edit: an edited COPY of rules.yaml, never the real file
                r = yaml.safe_load((SRC / "rules.yaml").read_text())
                opt["rules"](r)
                rules = tmp / f"{fid}_rules.yaml"
                rules.write_text(yaml.safe_dump(r, sort_keys=False, width=200, allow_unicode=True))
            new, crash = run_intent(d, rules)
            v1, line = verdict(new - base, crash, want)
            v2 = "n/a"
            if not a.no_kicad and opt.get("kicad", True) and "blind" not in opt:
                try:
                    emit_kicad(d, d / "net.xml")
                    knew, kcrash = run_kicad(d / "net.xml", base_dir, rules)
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
