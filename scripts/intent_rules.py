#!/usr/bin/env python3
"""Electrical rule checks on the intent netlist (ground truth section 20.4; critic 2026-12-01 M2).

Run: .venv/bin/python scripts/intent_rules.py [--dir DIR] [--rules FILE] [-q]
Reads the block files (never writes). Expectations are in state/intent/rules.yaml, each with its source.
Exit 1 if any rule FAILS. Rules:
  R1 sense   each current-sense pair sits the right way round on its shunt
  R2 en      every enable net has a fitted resistor to GND
  R3 i2c     one fitted pull-up per bus line, every device listed, no address used twice
  R4 setpt   set-points computed from the netlist's own resistor values are inside their windows
  R5 conn    polarity-deciding connector pins are on the expected nets, and the part's note does not say otherwise
  R6 caps    ceramic capacitors at <= 50 % of rated voltage, others <= 80 % (ground truth 16.1), from the net voltage fields
  R7 logic   no net with an MCU pin is above the logic rail's voltage
  R8 tbd     no fitted part with a TBD value
NOT covered here (still owed): decoupling within 2 mm (needs placement), single-pin nets (intent_check.py).
"""
import argparse
import re
import sys

import yaml

from intent_lib import ROOT, load

ap = argparse.ArgumentParser()
ap.add_argument("--dir")
ap.add_argument("--rules")
ap.add_argument("-q", action="store_true")
a = ap.parse_args()
comps, nets, nc, seen, errs0, warn0, nb = load(a.dir)
R = yaml.safe_load(open(a.rules or (ROOT / "state/intent/rules.yaml")))
fails, notes = [], []


def fitted(ref):
    return ref in comps and not comps[ref].get("dnp")


def ohms(ref):
    v = str(comps[ref].get("value", "")).split(" ")[0]
    m = re.match(r"^([\d.]+)\s*([RkM]?)$", v)
    if not m:
        return None
    return float(m.group(1)) * {"": 1, "R": 1, "k": 1e3, "M": 1e6}[m.group(2)]


def net_of(pin):
    return seen.get(pin)


def other_pin(ref, pin):
    ps = [p for p in ("1", "2") if p != pin.split(".")[1]]
    return f"{ref}.{ps[0]}"


def par(vals):
    return 1 / sum(1 / v for v in vals)


# R1 sense pairs
for s in R.get("sense_pairs", []):
    sh = s["shunt"]
    ends = {net_of(f"{sh}.1"), net_of(f"{sh}.2")}
    for side in ("pos", "neg"):
        n = net_of(s[side])
        if n is None:
            fails.append(f"R1 {s['name']}: {s[side]} is on no net")
            continue
        end = n if n in ends else None
        if end is None:  # one series resistor allowed
            for p in nets[n]["pins"]:
                ref = p.split(".")[0]
                if ref.startswith("R") and fitted(ref) and ref != sh:
                    o = net_of(other_pin(ref, p))
                    if o in ends:
                        end = o
        want = s[f"{side}_end_has"]
        if end is None:
            fails.append(f"R1 {s['name']}: {s[side]} does not reach shunt {sh}")
        elif net_of(want) != end:
            fails.append(f"R1 {s['name']}: {s[side]} reaches the {end} end of {sh}; expected the end that holds {want} ({net_of(want)}). {s['source']}")

# R2 enables
mcu = R["mcu"]
en = {e["net"]: e["source"] for e in R.get("en_default_low", [])}
for n in nets:
    if re.search(r"(_EN|_ARM)$", n) and any(p.startswith(mcu + ".") for p in nets[n]["pins"]):
        en.setdefault(n, "auto: MCU-driven enable")
for n, src in sorted(en.items()):
    if n not in nets:
        fails.append(f"R2 enable net {n} does not exist ({src})")
        continue
    ok = False
    for p in nets[n]["pins"]:
        ref = p.split(".")[0]
        if ref.startswith("R") and fitted(ref) and net_of(other_pin(ref, p)) == "GND":
            ok = True
    if not ok:
        fails.append(f"R2 enable net {n} has no fitted resistor to GND ({src})")

# R3 i2c
for bus, b in R.get("i2c", {}).items():
    for line in (b["sda"], b["scl"]):
        pu = [p.split(".")[0] for p in nets[line]["pins"] if p[0] == "R" and fitted(p.split(".")[0]) and net_of(other_pin(p.split(".")[0], p)) == b["pullup_rail"]]
        if len(pu) != 1:
            fails.append(f"R3 {bus} {line}: {len(pu)} fitted pull-ups to {b['pullup_rail']} {pu}; expected 1")
        for p in nets[line]["pins"]:
            ref = p.split(".")[0]
            if ref.startswith("U") and ref not in b["devices"]:
                fails.append(f"R3 {bus}: {ref} is on {line} but not in the address table ({b['source']})")
    for d in b["devices"]:
        if d not in comps:
            fails.append(f"R3 {bus}: device {d} in the address table is not in the netlist")
        elif not ({net_of(p) for p in seen if p.startswith(d + ".")} >= {b["sda"], b["scl"]}):
            fails.append(f"R3 {bus}: {d} is not on both {b['sda']} and {b['scl']}")
    addr = {}
    for d, ad in b["devices"].items():
        if isinstance(ad, int):
            if ad in addr:
                fails.append(f"R3 {bus}: address 0x{ad:02X} used by {addr[ad]} and {d}")
            addr[ad] = d
    for d, ad in b["devices"].items():   # the address written in the part's role / note must agree
        if isinstance(ad, int) and d in comps:
            txt = str(comps[d].get("role", "")) + " " + str(comps[d].get("note", ""))
            said = {int(x, 16) for x in re.findall(r"\b0x([0-9A-Fa-f]{2})\b", txt)}
            if said and ad not in said:
                fails.append(f"R3 {bus}: {d} text gives {sorted(hex(x) for x in said)}, table gives 0x{ad:02X}")

# R4 set-points
for s in R.get("setpoints", []):
    refs = s.get("top", []) + s.get("bottom", []) + s.get("r", [])
    vals = {r: ohms(r) if r in comps else None for r in refs}
    if any(v is None for v in vals.values()):
        fails.append(f"R4 {s['name']}: no usable value for {[r for r, v in vals.items() if v is None]}")
        continue
    if s["kind"] == "divider":
        top = par([vals[r] for r in s["top"]])
        bot = par([vals[r] for r in s["bottom"]]) + s.get("extra_bottom_ohm", 0)
        x = s["vref"] * (1 + top / bot)
    else:
        x = s["k"] / par([vals[r] for r in s["r"]])
    line = f"R4 {s['name']}: {x:.3f} (window {s['min']} to {s['max']})"
    if s["min"] <= x <= s["max"]:
        notes.append(line + " ok")
    else:
        fails.append(line + f". {s['source']}")

# R5 connector pins
for j, m in R.get("connector_pins", {}).items():
    src = m.get("source", "")
    for pin, want in m.items():
        if pin == "source":
            continue
        got = net_of(f"{j}.{pin}")
        if got != want:
            fails.append(f"R5 {j}.{pin} is on {got}; expected {want} ({src})")
    txt = str(comps.get(j, {}).get("role", "")) + " " + str(comps.get(j, {}).get("note", ""))
    for pin, word in sorted(set(re.findall(r"pin (\d+) = ([^,;.:)]+)", txt))):
        got = net_of(f"{j}.{pin}")
        w = word.strip().lower()
        if (w.startswith("gnd") and got != "GND") or (w.startswith("port +") and got == "GND"):
            fails.append(f"R5 {j}: text says 'pin {pin} = {word.strip()}' but the net is {got}")

# R6 capacitor voltage derating
unchecked = 0
for ref, c in comps.items():
    if not ref.startswith("C") or c.get("dnp"):
        continue
    val = str(c.get("value", ""))
    m = re.search(r"(\d+(?:\.\d+)?)\s*V\b", val)
    pins = [p for p in seen if p.startswith(ref + ".")]
    ns = [seen[p] for p in pins]
    if not m:
        fails.append(f"R6 {ref}: no rated voltage in the value '{val}'")
        continue
    if "GND" not in ns or len(ns) != 2:
        unchecked += 1
        continue
    other = [n for n in ns if n != "GND"]
    v = nets[other[0]].get("v") if other else 0
    if v is None:
        unchecked += 1
        continue
    rated = float(m.group(1))
    ceramic = bool(re.search(r"X7R|X5R|X7S|X6S|C0G|NP0", val))
    lim = 0.5 if ceramic else 0.8
    if abs(v) > lim * rated + 1e-9:
        fails.append(f"R6 {ref} ({val}) on {other[0]} at {v} V: {abs(v) / rated * 100:.0f} % of rating, limit {lim * 100:.0f} %")
notes.append(f"R6 capacitors not checked (neither pin on GND, or net has no voltage): {unchecked}")

# R7 logic levels
vmax = nets[R["logic_rail"]]["v"]
for n, d in nets.items():
    if any(p.startswith(mcu + ".") for p in d["pins"]) and d.get("v") is not None and d["v"] > vmax:
        fails.append(f"R7 net {n} holds an {mcu} pin and is marked {d['v']} V (logic rail {vmax} V)")

# R8 TBD values
for ref, c in comps.items():
    if "TBD" in str(c.get("value", "")) and not c.get("dnp"):
        fails.append(f"R8 {ref}: value is TBD ({c.get('role', '')[:50]})")

by = {}
for f in fails:
    by[f[:2]] = by.get(f[:2], 0) + 1
if not a.q:
    for n in notes:
        print("NOTE", n)
    for f in fails:
        print("FAIL", f)
print("structural errors:", len(errs0))
print("rule failures:", len(fails), dict(sorted(by.items())))
print("RESULT:", "FAIL" if fails or errs0 else "PASS")
sys.exit(1 if fails or errs0 else 0)
