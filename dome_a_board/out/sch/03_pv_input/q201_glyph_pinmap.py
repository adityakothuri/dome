"""Critic r3 L4 evidence: Q201's drawn glyph (Transistor_FET:IRF8721PBF-1) vs LIBRARY_V8 pinmap (datasheet-checked)
vs the footprint pads vs the placed sheet symbol. Run: .venv/bin/python out/sch/03_pv_input/q201_glyph_pinmap.py"""
import json, re, sys
R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
import kicad_lib as K
lib = json.load(open(R + "/state/LIBRARY_V8.json"))["Q201"]
sch = open(R + "/kicad/dome-a-core/03_pv_input.kicad_sch").read()
m = re.search(r'\(symbol\s+\(lib_id "([^"]+)"\)(?:(?!\(symbol\s+\(lib_id).)*?\(property "Reference" "Q201"', sch, re.S)
drawn = m.group(1)
pins = {p["num"]: p["name"] for p in K.symbol(drawn)["pins"]}
fp = lib["footprint"].split(":")[1]
pads = sorted(set(re.findall(r'\(pad "(\d+)"', open(R + f"/kicad/dome-a-core/libs/dome-a-local.pretty/{fp}.kicad_mod").read())), key=int)
print("Q201 BSC070N10LS5, datasheet pin table: 1-3 S, 4 G, 5-8 D (state/datasheets/bsc070n10ls5.md 2, p.1)")
print("drawn symbol on the sheet:", drawn, "(LIBRARY_V8 record:", lib["lib_id"] + ")")
print("footprint:", lib["footprint"], "pads:", pads)
ok = True
for fn, nums in lib["pinmap"].items():
    for n in nums:
        good = pins.get(n) == fn and n in pads
        ok &= good
        print(f"  intent {fn}: symbol pin {n} named {pins.get(n)!r}, pad {n} {'present' if n in pads else 'MISSING'}: {'OK' if good else 'FAIL'}")
extra = set(pins) - {n for v in lib["pinmap"].values() for n in v}
print("symbol pins outside the pinmap:", sorted(extra) or "none")
print("RESULT:", "PASS" if ok and not extra else "FAIL")
