#!/usr/bin/env python3
"""Write one sub-netlist per review block: every part on the block's sheets (ref, value, MPN, LCSC,
footprint, DNP, rating fields) and every net touching them with ALL nodes on that net (so cross-sheet
connections are visible). Read-only. Run from the repo root: python3 audit/tools/blocks.py"""
import json, os

m = json.load(open("audit/raw/model.json"))
C, N = m["components"], m["nets"]
BLOCKS = {
    "B1_pv_entry":        ["03_pv_input", "04_charger_input"],
    "B2_charger":         ["04_charger_input", "05_charger_bridge", "06_charger_output", "07_charger_ichg",
                           "08_charger_ts_a1", "09_charger_ts_a2", "10_charge_ovp"],
    "B3_packs_docks":     ["11_pack_a1", "12_pack_a2", "13_dock_r", "14_dock_l", "15_bank_monitor", "10_charge_ovp"],
    "B4_pi_5v":           ["16_pi_supply"],
    "B5_starlink":        ["17_starlink"],
    "B7_i2c_usb_ui":      ["15_bank_monitor", "18_audiomoth_ui", "06_charger_output", "16_pi_supply"],
    "ALL":                None,
}
os.makedirs("audit/blocks", exist_ok=True)
pin_index = {}
for n, nodes in N.items():
    for x in nodes:
        pin_index.setdefault(x["ref"], []).append((x["pin"], x["pinfunction"], x["pintype"], n))

def keyref(r):
    d = "".join(ch for ch in r if ch.isdigit())
    return (r.rstrip("0123456789"), int(d) if d else 0)

for b, sheets in BLOCKS.items():
    refs = sorted([r for r, c in C.items() if sheets is None or any(f"/{s}/" in c["sheet"] for s in sheets)], key=keyref)
    nets = sorted({n for r in refs for (_, _, _, n) in pin_index.get(r, [])})
    with open(f"audit/blocks/{b}.txt", "w") as f:
        f.write(f"# Sub-netlist {b}; sheets: {sheets or 'all'}; source audit/raw/netlist.xml (kicad-cli 10.0.7, 18 Dec 2026)\n")
        f.write(f"# {len(refs)} parts, {len(nets)} nets\n\n## PARTS (ref | value | MPN | LCSC | footprint | DNP | Rating | Spec | Tolerance)\n")
        for r in refs:
            c = C[r]; fl = c["fields"]
            f.write(f"{r} | {c['value']} | {c['mpn']} | {c['lcsc']} | {c['footprint']} | {'DNP' if c['dnp'] else ''} | "
                    f"{fl.get('Rating','')} | {fl.get('Spec','')} {fl.get('Spec2','')} | {fl.get('Tolerance','')}\n")
        f.write("\n## PINS PER PART (ref.pin pin_name [type] -> net)\n")
        for r in refs:
            for p, fn, t, n in sorted(pin_index.get(r, []), key=lambda t: (len(t[0]), t[0])):
                f.write(f"{r}.{p} {fn} [{t}] -> {n}\n")
        f.write("\n## NETS (every node on the net, including nodes on other sheets)\n")
        for n in nets:
            f.write(f"{n}: " + ", ".join(f"{x['ref']}.{x['pin']}({x['pinfunction']})" for x in N[n]) + "\n")
    print(b, len(refs), "parts", len(nets), "nets")
