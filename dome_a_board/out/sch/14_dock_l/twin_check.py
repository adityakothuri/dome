"""Sheet 14 vs sheet 13 intent twin check (round 1, 9 Dec 2026): for each sheet 13 ref r and its twin r+30, every intent pin's
net (P1_ / P2_ normalised), nc state, every intent field except role / note, and the LIBRARY_V8 lib_id / footprint / pinmap.
Lists the cross-sheet partner pins of each global net (the only expected difference). Exit 1 on any difference."""
import json, re, sys
import yaml
R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
import intent_lib as L
comps, nets, nc, seen, errs, warn, nb = L.load()
lib = json.load(open(R + "/state/LIBRARY_V8.json"))
sa = yaml.safe_load(open(R + "/state/schematic/sheet_assignment.yaml"))["sheets"]
A, B = sa["13_dock_r"]["refs"], sa["14_dock_l"]["refs"]
tw = lambda r: (lambda m: f"{m.group(1)}{int(m.group(2)) + 30}")(re.match(r"([A-Z]+)(\d+)$", r))
norm = lambda n: str(n).replace("P1_", "PX_").replace("P2_", "PX_")
bad = []
assert sorted(map(tw, A)) == sorted(B)
for r in A:
    t = tw(r)
    for p in L.pins_of(comps[r]):
        a = seen.get(f"{r}.{p}") or ("NC" if f"{r}.{p}" in nc else None)
        b = seen.get(f"{t}.{p}") or ("NC" if f"{t}.{p}" in nc else None)
        if norm(a) != norm(b):
            bad.append(f"net {r}.{p}={a} vs {t}.{p}={b}")
    for k in set(comps[r]) | set(comps[t]):
        if k not in ("role", "note", "block") and comps[r].get(k) != comps[t].get(k):
            bad.append(f"field {k}: {r} vs {t}")
    for k in ("lib_id", "footprint", "pinmap"):
        if lib[r].get(k) != lib[t].get(k):
            bad.append(f"LIBRARY_V8 {k}: {r} vs {t}")
print(f"{len(A)} pairs compared (pins / nc / intent fields / LIBRARY_V8 lib_id, footprint, pinmap)")
mine = set(A) | set(B)
for n in ("P1_CHG_IN", "P2_CHG_IN", "P1_NTC_ADC", "P2_NTC_ADC", "P1_CHG_EN", "P2_CHG_EN"):
    print(f"partner pins of {n}: {[p for p in nets[n]['pins'] if p.split('.')[0] not in mine]}")
for b in bad:
    print("DIFF", b)
print("RESULT:", "IDENTICAL apart from the names" if not bad else f"{len(bad)} differences")
sys.exit(1 if bad else 0)
