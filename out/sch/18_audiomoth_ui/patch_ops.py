"""Display-only patch of the generated sch_apply ops for sheet 18 (copied from out/sch/17_starlink/patch_ops.py, itself copied unchanged in logic from out/sch/11_pack_a1/patch_ops.py; first written for sheet 10) (table block `patch:`), round 1, 9 Dec 2026, plus patch.flag (from sheet 03).
Copied unchanged in logic from out/sch/08_charger_ts_a1/patch_ops.py: patch.units (U102 TLV7022_OD drawn as its two units at their
own places, like TI Figure 35: unit 1 = channel A + supply pins, unit 2 = channel B). Derived from out/sch/04_charger_input/patch_ops.py, plus (from sheet 03) patch.symbol: a glyph swap whose pin numbers and
names must equal the LIBRARY_V8 pinmap, and drawn power symbols (GND, CHG_REGN) that may reach a pin by sitting on it.

- patch.spec: add a short visible 'Spec' field (Value is never touched; the netlist diff compares Value to the intent).
- patch.draw: nets drawn by explicit wires instead of Copper's per-pin labels / power symbols. Their pins leave the
  generated power / connect ops; the listed wire runs (points [x, y] or "REF.PIN", resolved from the library pin
  positions and the placement table), symbols (rail-start power symbols) and labels (one name per net, the CHG_VIN
  global label) are added. Checks, all must pass or the script exits non-zero:
    every pin of every drawn net on this sheet ends at least one wire;
    no wire end lands on a pin of another net (or of a GND pin);
    every wire run is orthogonal and on the 1.27 mm grid;
    every label sits on a wire of its own net.
Run: .venv/bin/python out/sch/18_audiomoth_ui/patch_ops.py out/tmp/ops_18_audiomoth_ui.json  (rewrites it in place)
"""
import json
import sys

import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
import kicad_lib as K  # noqa: E402
from intent_lib import load  # noqa: E402
from sch_style_check import xf  # noqa: E402

SHEET = "18_audiomoth_ui"
ops_path = sys.argv[1]
d = json.load(open(ops_path))
tab = yaml.safe_load(open(f"{R}/state/schematic/{SHEET}.yaml"))
lib = json.load(open(R + "/state/LIBRARY_V8.json"))
asg = yaml.safe_load(open(R + "/state/schematic/sheet_assignment.yaml"))["sheets"][SHEET]
comps, nets, nc, seen, errs, _, _ = load()
P = tab["patch"]
ops = d["ops"]
fail = []

# ---- glyph swap (patch.symbol): same pin numbers and names as the library part, checked here
libid = {r: lib[r]["lib_id"] for r in lib}
for ref, s in P.get("symbol", {}).items():
    g = K.symbol(s["lib_id"])
    want = sorted(n for v in lib[ref]["pinmap"].values() for n in v)
    have = sorted(p["num"] for p in g["pins"])
    if want != have:
        fail.append(f"{ref}: glyph pin numbers differ {want} vs {have}")
    names = {p["num"]: p["name"] for p in g["pins"]}
    for ip, nums in lib[ref]["pinmap"].items():
        if not all(names[n] == ip for n in nums):
            fail.append(f"{ref}: glyph pin names differ for {ip}: {[names[n] for n in nums]}")
    libid[ref] = s["lib_id"]
    for o in ops:
        if o["op"] == "place" and o.get("ref") == ref:
            o["lib_id"] = s["lib_id"]
            o["fields"].update(P.get("symbol_fields", {}))

# ---- pin positions (sheet coordinates) of every symbol pin placed on this sheet
pos = {}            # "REF.NUM" -> (x, y)
PARTS = {}
for key, pl in tab["parts"].items():
    if key in P.get("units", {}):
        PARTS[key + ":1"] = pl
        for u, upl in P["units"][key].items():
            PARTS[f"{key}:{u}"] = upl
    else:
        PARTS[key] = pl
for key, pl in PARTS.items():
    ref, _, unit = key.partition(":")
    sym = K.symbol(libid[ref])
    for p in sym["pins"]:
        if unit and int(p["unit"]) != int(unit):
            continue
        x, y = xf(p["at"][0], p["at"][1], pl["at"][0], pl["at"][1], int(pl.get("rot", 0)), pl.get("mirror"))
        pos[f"{ref}.{p['num']}"] = (round(x, 2), round(y, 2))

# intent pin -> net, and symbol pin -> net, for this sheet's pins
pin_net = {}
for ref in asg["refs"]:
    for ip, nums in lib[ref]["pinmap"].items():
        for n in nums:
            k = f"{ref}.{n}"
            if k in pos:
                pin_net[k] = seen.get(f"{ref}.{ip}")


def pt(p):
    if isinstance(p, str):
        if p not in pos:
            fail.append(f"point {p}: not a placed pin")
            return (0, 0)
        return pos[p]
    return (round(p[0], 2), round(p[1], 2))


def ongrid(v):
    return abs(v / 1.27 - round(v / 1.27)) < 1e-6


# ---- spec fields
for o in ops:
    if o["op"] == "place" and o.get("ref") in P.get("spec", {}):
        o["fields"]["Spec"] = P["spec"][o["ref"]]
    if o["op"] == "place" and o.get("ref") in P.get("spec2", {}):
        o["fields"]["Spec2"] = P["spec2"][o["ref"]]
    # round 2 (critic r1 L1 / L5): Rating replaced by the part's datasheet rating where sch_gen's token parser of the
    # intent value gave a mixed string ('8.5 A 14.6 V 3.03 A 8.44 A'); display only, netlist_diff does not compare Rating
    if o["op"] == "place" and o.get("ref") in P.get("rating", {}):
        o["fields"]["Rating"] = P["rating"][o["ref"]]

# ---- drawn nets
D = P["draw"]
drawn = set(D["nets"])
here = {k for k, n in pin_net.items() if n in drawn}
# placeholder refs for split units (U101TMPU1) in the generated ops
ph = {v: k for k, v in d.get("rename", {}).items()}


def gen_pin(k):
    ref, num = k.split(".")
    return f"{ph[ref]}.{num}" if ref in ph else k


removed = set()
for o in ops:
    if o["op"] in ("power", "connect") and o.get("net") in drawn:
        for p in list(o.get("pins", [])):
            removed.add(p)
        o["pins"] = []
    if o["op"] == "label" and o.get("net") in drawn:
        o["_drop"] = True
ops[:] = [o for o in ops if not o.get("_drop") and not (o["op"] in ("power", "connect") and not o.get("pins"))]
want_removed = {gen_pin(k) for k in here}
if removed != want_removed:
    fail.append(f"generated pins of drawn nets differ from the sheet pins: extra {sorted(removed - want_removed)}, missing {sorted(want_removed - removed)}")

segs = []      # (a, b, net-or-None)
ends = {}
for w in D["wires"]:
    pts = [pt(p) for p in w]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 != x1 and y0 != y1:
            fail.append(f"wire {w}: not orthogonal")
        if not all(ongrid(v) for v in (x0, y0, x1, y1)):
            fail.append(f"wire {w}: off grid")
        segs.append(((x0, y0), (x1, y1)))
    for p in (pts[0], pts[-1]):
        ends[p] = ends.get(p, 0) + 1
    ops.append({"op": "wire", "points": [list(p) for p in pts]})

# every drawn-net pin ends a wire or carries a drawn symbol; no wire end on another net's pin
symat = {tuple(s["at"]): s["value"] for s in D.get("symbols", [])}
for k in sorted(here):
    if pos[k] in symat:
        if symat[pos[k]] != pin_net[k]:
            fail.append(f"{k} ({pin_net[k]}): symbol {symat[pos[k]]} sits on it")
        continue
    if pos[k] not in ends:
        fail.append(f"{k} ({pin_net[k]}): no wire ends on it at {pos[k]}")
for p in ends:
    for k, q in pos.items():
        if q == p and pin_net.get(k) not in drawn:
            fail.append(f"wire end {p} lands on {k} ({pin_net.get(k)})")

# nets by flood fill over segments (end points and points on segments) to check labels and net separation
def on_seg(p, s):
    (x0, y0), (x1, y1) = s
    return min(x0, x1) <= p[0] <= max(x0, x1) and min(y0, y1) <= p[1] <= max(y0, y1) and (x0 == x1 == p[0] or y0 == y1 == p[1])


parent = list(range(len(segs)))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for i, s in enumerate(segs):
    for j, t in enumerate(segs):
        if j > i and (on_seg(s[0], t) or on_seg(s[1], t) or on_seg(t[0], s) or on_seg(t[1], s)):
            parent[find(i)] = find(j)
group_net = {}
for k in here:
    for i, s in enumerate(segs):
        if pos[k] in s:
            g = find(i)
            if group_net.setdefault(g, pin_net[k]) != pin_net[k]:
                fail.append(f"wire group joins {group_net[g]} and {pin_net[k]} (at {k})")
symnet = {}
for sym in D.get("symbols", []):
    o = {"op": "place", "lib_id": sym["lib_id"], "ref": sym["ref"], "value": sym["value"], "at": sym["at"]}
    if "rot" in sym:
        o["rot"] = sym["rot"]
    ops.insert(0, o)    # symbols before the wires that end on them
    hit = [find(i) for i, s in enumerate(segs) if tuple(sym["at"]) in s]
    onpin = [k for k, q in pos.items() if q == tuple(sym["at"])]
    if onpin and all(pin_net.get(k) == sym["value"] for k in onpin):
        continue
    if not hit or any(group_net.get(g) != sym["value"] for g in hit):
        fail.append(f"symbol {sym['ref']} {sym['value']}: not on a wire or pin of its net")
for lb in D.get("labels", []):
    o = {"op": "label", "net": lb["net"], "at": lb["at"]}
    for k in ("rot", "kind"):
        if k in lb:
            o[k] = lb[k]
    ops.append(o)
    hit = [find(i) for i, s in enumerate(segs) if on_seg(tuple(lb["at"]), s)]
    if not hit or any(group_net.get(g) != lb["net"] for g in hit):
        fail.append(f"label {lb['net']} at {lb['at']}: not on a wire of its net ({[group_net.get(g) for g in hit]})")
named = {group_net.get(find(i)) for i in range(len(segs))}
for n in drawn:
    if n not in {lb["net"] for lb in D.get("labels", [])} | {s["value"] for s in D.get("symbols", [])}:
        fail.append(f"net {n}: no label or symbol gives it its name")

# ---- unit split (patch.units): the generated 'unit: all' place becomes one place per unit under placeholder refs
# (REF + 'TMPU' + unit, as sch_gen.py does for split symbols); sch_post.py --rename-json renames them back to REF.
# Every net of this sheet is drawn by wires (no pin-addressed op is left), checked here.
for ref, us in P.get("units", {}).items():
    left = [o for o in ops if o["op"] in ("power", "connect", "label", "no_connect", "wire") and
            any(str(x).split(".")[0] == ref for x in (o.get("pins") or []) + [o.get("pin"), o.get("from"), o.get("to")] if x)]
    if left:
        fail.append(f"{ref}: pin-addressed ops remain, cannot split units: {left[:2]}")
    i = next(i for i, o in enumerate(ops) if o["op"] == "place" and o.get("ref") == ref)
    base = ops.pop(i)
    allu = [1] + sorted(int(u) for u in us)
    for k, u in enumerate(allu):
        o = dict(base, fields=dict(base["fields"]))
        o["ref"], o["unit"] = f"{ref}TMPU{u}", u
        if u != 1:
            o["at"] = us[u]["at"]
            o["rot"] = int(us[u].get("rot", 0))
        ops.insert(i + k, o)
        d.setdefault("rename", {})[f"{ref}TMPU{u}"] = ref
# ---- patch.flag (sheet 10, from out/sch/03_pv_input/patch_ops.py): the rail's PWR_FLAG sits on the drawn rail at its
# source, replacing the generated free-standing pwr_flag op (which would draw a flag + its own rail symbol away from it)
for net, t in P.get("flag", {}).items():
    n0 = len(ops)
    ops[:] = [o for o in ops if not (o["op"] == "pwr_flag" and o["net"] == net)]
    # a flag with `local:` is on a LOCAL net that sheet_assignment.yaml pwr_flag_needed does not list (no generated op):
    # CHG_OVP_MID feeds U105 pin 10 VS (power_in) and is driven only by the passive FETs Q108 / Q109 (RISKS sheet 10 item)
    if len(ops) != n0 - (0 if t.get("local") else 1):
        fail.append(f"flag {net}: generated pwr_flag op count does not match (local: {bool(t.get('local'))})")
    hit = [find(i) for i, s in enumerate(segs) if on_seg(tuple(t["at"]), s)]
    if not hit or any(group_net.get(g) != net for g in hit):
        fail.append(f"flag {net} at {t['at']}: not on a wire of its net ({[group_net.get(g) for g in hit]})")
    ops.insert(0, {"op": "place", "lib_id": "power:PWR_FLAG", "ref": t["ref"], "value": "PWR_FLAG", "at": t["at"]})
json.dump(d, open(ops_path, "w"), indent=1)
for f in fail:
    print("FAIL", f)
print(f"patched {SHEET}: {len(P.get('spec', {}))} spec; drawn nets {len(drawn)}, {len(segs)} wire segments, "
      f"{len(here)} pins reached, {len(D.get('labels', []))} labels, {len(D.get('symbols', []))} symbols; {len(fail)} failure(s)")
sys.exit(1 if fail else 0)
