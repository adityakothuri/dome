#!/usr/bin/env python3
"""Harsh audit, Phase A: parse the kicad-cli XML netlist into a domain model and
emit the mechanical lists. Read-only on the design. Run from the repo root:
    python3 audit/tools/model.py
Inputs : audit/raw/netlist.xml, kicad/dome-a-core/*.kicad_sch (for no-connect flags)
Outputs: audit/raw/{model.json, single_pin_nets.txt, unconnected_ic_pins.txt,
         power_pin_map.csv, i2c_map.csv, mpn_missing.txt}
"""
import csv, glob, json, re, sys
import xml.etree.ElementTree as ET
from collections import defaultdict

RAW = "audit/raw"
root = ET.parse(f"{RAW}/netlist.xml").getroot()

# ---------- components ----------
comps = {}
for c in root.iter("comp"):
    ref = c.get("ref")
    fields = {f.get("name"): (f.text or "") for f in c.iter("field")}
    props = {p.get("name"): p.get("value") for p in c.iter("property")}
    ls = c.find("libsource")
    comps[ref] = {
        "ref": ref,
        "value": (c.findtext("value") or ""),
        "footprint": (c.findtext("footprint") or ""),
        "lib": f"{ls.get('lib')}:{ls.get('part')}" if ls is not None else "",
        "mpn": fields.get("MPN") or fields.get("Mfr Part") or props.get("MPN") or "",
        "manufacturer": fields.get("Manufacturer") or "",
        "lcsc": fields.get("LCSC") or "",
        "dnp": ("dnp" in props) or fields.get("DNP", "").strip() not in ("", "0", "No"),
        "exclude_bom": "exclude_from_bom" in props,
        "sheet": (c.find("sheetpath").get("names") if c.find("sheetpath") is not None else ""),
        "fields": fields,
    }

# ---------- lib pin tables ----------
libpins = {}
for lp in root.iter("libpart"):
    key = f"{lp.get('lib')}:{lp.get('part')}"
    libpins[key] = {p.get("num"): (p.get("name"), p.get("type")) for p in lp.iter("pin")}

# ---------- nets ----------
nets = {}
pin_net = {}
for n in root.iter("net"):
    name = n.get("name")
    nodes = []
    for nd in n.iter("node"):
        r, p = nd.get("ref"), nd.get("pin")
        nodes.append({"ref": r, "pin": p, "pinfunction": nd.get("pinfunction") or "",
                      "pintype": nd.get("pintype") or ""})
        pin_net[(r, p)] = name
    nets[name] = nodes

def is_ic(ref):
    return re.match(r"^U\d", ref) is not None

def is_copper_only(ref):
    return re.match(r"^(TP|NT|FID|MH|H\d|#)", ref) is not None

# ---------- no-connect flags in the schematic (by position is hard; use netlist 'unconnected-' nets) ----------
# kicad-cli puts every pin without a wire on its own 'unconnected-(...)' net. A pin with a no-connect flag
# gets pintype '...+no_connect' in the node.
out = {}

# single-pin nets
single = []
for name, nodes in nets.items():
    real = [x for x in nodes if not is_copper_only(x["ref"])]
    if len(nodes) == 1 or (len(real) == 1 and not name.startswith("unconnected-")):
        n0 = nodes[0]
        nc = "no_connect" in n0["pintype"]
        single.append((name, len(nodes), ",".join(f"{x['ref']}.{x['pin']}({x['pinfunction']},{x['pintype']})" for x in nodes), nc))
with open(f"{RAW}/single_pin_nets.txt", "w") as f:
    f.write("# net | node count | nodes | flagged no-connect\n")
    f.write("# A net whose only other members are test pads / net ties is listed too (real-part count 1).\n")
    for s in sorted(single):
        f.write(" | ".join(map(str, s)) + "\n")

# unconnected IC pins (no net other than an 'unconnected-' net, and not flagged NC)
unc = []
for ref, c in comps.items():
    if not is_ic(ref):
        continue
    for num, (pname, ptype) in libpins.get(c["lib"], {}).items():
        net = pin_net.get((ref, num))
        node = next((x for x in nets.get(net, []) if x["ref"] == ref and x["pin"] == num), None) if net else None
        flagged = node is not None and "no_connect" in node["pintype"]
        if net is None or (net.startswith("unconnected-") and not flagged):
            unc.append((ref, c["value"], num, pname, ptype, net or "(none)"))
with open(f"{RAW}/unconnected_ic_pins.txt", "w") as f:
    f.write("# ref | value | pin | name | type | net  (IC pins with no net and no no-connect flag)\n")
    for u in unc:
        f.write(" | ".join(u) + "\n")
nc_flagged = []
for ref, c in comps.items():
    if not is_ic(ref):
        continue
    for num, (pname, ptype) in libpins.get(c["lib"], {}).items():
        net = pin_net.get((ref, num))
        node = next((x for x in nets.get(net, []) if x["ref"] == ref and x["pin"] == num), None) if net else None
        if node is not None and "no_connect" in node["pintype"]:
            nc_flagged.append((ref, c["value"], num, pname, ptype))
with open(f"{RAW}/nc_flagged_ic_pins.txt", "w") as f:
    f.write("# IC pins carrying a no-connect flag (each must be justified by its datasheet)\n")
    for u in nc_flagged:
        f.write(" | ".join(u) + "\n")

# power pin map
with open(f"{RAW}/power_pin_map.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ref", "value", "mpn", "pin", "pin_name", "pin_type", "net"])
    for ref, c in sorted(comps.items()):
        if not is_ic(ref):
            continue
        for num, (pname, ptype) in sorted(libpins.get(c["lib"], {}).items(), key=lambda t: (len(t[0]), t[0])):
            if ptype in ("power_in", "power_out") or re.search(r"V(CC|DD|IN|BUS|AC|BAT|S)|GND|REGN|BTST|PGND|EP|PAD|VREF|VDRV|DRV", pname or "", re.I):
                w.writerow([ref, c["value"], c["mpn"], num, pname, ptype, pin_net.get((ref, num), "(none)")])

# I2C map
i2c_nets = [n for n in nets if re.search(r"SDA|SCL", n, re.I)]
with open(f"{RAW}/i2c_map.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["net", "ref", "pin", "pin_function", "value", "mpn", "other_net_of_part (resistor pull-up rail / addr pins)"])
    for n in sorted(i2c_nets):
        for x in nets[n]:
            c = comps.get(x["ref"], {})
            other = ""
            if x["ref"].startswith("R"):
                pins = [p for p in ("1", "2") if p != x["pin"]]
                other = pin_net.get((x["ref"], pins[0]), "") if pins else ""
            elif is_ic(x["ref"]):
                addr = []
                for num, (pname, _) in libpins.get(c.get("lib", ""), {}).items():
                    if re.match(r"^A\d$|^ADDR|^ADR|^A0|^A1", pname or "", re.I):
                        addr.append(f"{pname}={pin_net.get((x['ref'], num))}")
                other = ";".join(addr)
            w.writerow([n, x["ref"], x["pin"], x["pinfunction"], c.get("value", ""), c.get("mpn", ""), other])

# MPN missing
with open(f"{RAW}/mpn_missing.txt", "w") as f:
    f.write("# ref | value | footprint | lcsc | dnp  (parts with no MPN field; copper-only refs skipped)\n")
    for ref, c in sorted(comps.items()):
        if is_copper_only(ref):
            continue
        if not c["mpn"].strip():
            f.write(f"{ref} | {c['value']} | {c['footprint']} | {c['lcsc']} | {c['dnp']}\n")

json.dump({"components": comps, "nets": nets}, open(f"{RAW}/model.json", "w"), indent=1)
print(f"components {len(comps)}, ICs {sum(is_ic(r) for r in comps)}, nets {len(nets)}")
print(f"single-pin nets {len(single)}, unconnected IC pins {len(unc)}, NC-flagged IC pins {len(nc_flagged)}, I2C nets {len(i2c_nets)}")
print("MPN missing:", sum(1 for r, c in comps.items() if not is_copper_only(r) and not c['mpn'].strip()))
