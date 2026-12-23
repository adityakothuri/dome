#!/usr/bin/env python3
"""Build state/intent_netlist.yaml from state/intent/B*.yaml and check it.

Run: .venv/bin/python scripts/intent_check.py
Fails (exit 1) on: a pin on two nets or on none; a net name used by two blocks that is not in
_shared.yaml; a duplicate reference; a reference outside its block's number range; a net with
one pin that is not a test point or connector pin; a power net without v / i.
Lists (does not fail): components with ds: MISSING or lcsc: TBD.
"""
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "state" / "intent"
shared = yaml.safe_load((D / "_shared.yaml").read_text())["shared"]
errs, warn = [], []
comps, nets, nc, owner = {}, {}, {}, {}

def pins_of(c):
    p = c.get("pins")
    return [str(i) for i in range(1, p + 1)] if isinstance(p, int) else [str(x) for x in p]

for f in sorted(D.glob("B*.yaml")):
    b = yaml.safe_load(f.read_text())
    blk = b["block"]
    nums = {int(x) for x in re.findall(r"\d+", f.name.split("_")[0])} | {int(x) for x in b.get("also_blocks", [])}
    for ref, c in (b.get("components") or {}).items():
        if ref in comps:
            errs.append(f"{f.name}: duplicate reference {ref}")
        m = re.match(r"[A-Z]+(\d+)$", ref)
        if not m or int(m.group(1)) // 100 not in nums:
            errs.append(f"{f.name}: {ref} is outside this block's reference range")
        if "pins" not in c:
            errs.append(f"{f.name}: {ref} has no pins")
            continue
        c["block"] = blk
        comps[ref] = c
        if c.get("ds") == "MISSING":
            warn.append(f"no datasheet file: {ref} ({c.get('role', '')}, {c.get('part', c.get('value', ''))})")
        if c.get("lcsc") == "TBD":
            warn.append(f"no LCSC number: {ref} ({c.get('part', c.get('value', ''))})")
    for name, n in (b.get("nets") or {}).items():
        if name in shared:
            tgt = nets.setdefault(name, dict(shared[name], pins=[]))
        else:
            if name in nets:
                errs.append(f"{f.name}: net {name} already defined in {owner[name]} and not in _shared.yaml")
            if "class" not in n:
                errs.append(f"{f.name}: net {name} has no class")
            if n.get("class", "").startswith("power") and ("v" not in n or "i" not in n):
                errs.append(f"{f.name}: power net {name} needs v and i")
            tgt = nets.setdefault(name, dict({k: v for k, v in n.items() if k != "pins"}, pins=[]))
            owner[name] = f.name
        tgt["pins"] += n.get("pins", [])
    for pin, why in (b.get("nc") or {}).items():
        nc[pin] = why

seen = {}
for name, n in nets.items():
    for p in n["pins"]:
        if p in seen:
            errs.append(f"pin {p} on two nets: {seen[p]} and {name}")
        seen[p] = name
for p in nc:
    if p in seen:
        errs.append(f"pin {p} is both NC and on net {seen[p]}")
    seen[p] = "NC"
for ref, c in comps.items():
    for p in pins_of(c):
        if f"{ref}.{p}" not in seen:
            errs.append(f"pin {ref}.{p} is on no net and not in nc")
for p in seen:
    ref, _, pin = p.partition(".")
    if ref not in comps:
        errs.append(f"{p}: component {ref} is not declared")
    elif pin not in pins_of(comps[ref]):
        errs.append(f"{p}: {ref} has no pin {pin}")
for name, n in nets.items():
    if len(n["pins"]) == 1 and not re.match(r"(TP|J)\d+", n["pins"][0]):
        errs.append(f"net {name} has a single pin {n['pins'][0]}")
    if len(n["pins"]) == 0:
        warn.append(f"shared net {name} has no pins yet")
for name in shared:
    if name not in nets:
        warn.append(f"shared net {name} not used by any block yet")

out = {"generated_by": "scripts/intent_check.py from state/intent/*.yaml; do not edit by hand",
       "components": comps, "nets": nets, "nc": nc}
(ROOT / "state" / "intent_netlist.yaml").write_text(yaml.safe_dump(out, sort_keys=True, width=160, allow_unicode=True))
print(f"blocks: {len(list(D.glob('B*.yaml')))}  components: {len(comps)}  nets: {len(nets)}  pins: {len(seen)}  nc: {len(nc)}")
for w in warn:
    print("NOTE", w)
for e in errs:
    print("ERROR", e)
print("RESULT:", "FAIL" if errs else "PASS")
sys.exit(1 if errs else 0)
