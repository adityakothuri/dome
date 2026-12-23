"""Sheet 09 post step (9 Dec 2026; copied from out/sch/08_charger_ts_a1/post_labels.py, the U102 unit fields).

1. Global labels: Copper writes the Intersheetrefs field at the label anchor, so kicad-cli plots the page number ON the
   label text (sheet 05 finding, RISKS). Move it to the far end of the label body:
   anchor -/+ (0.9 x size x characters + 2.5 x size + 1.27), justified away from the label.
2. Label shapes (display only, no net change): A2_CHG_EN leaves this sheet (U102 drives it; sheets 07 / 12 read it): output
   shape. CHG_TS_COLD / CHG_TS_HOT come in (the shared threshold string is on sheet 08; U102 only reads them): input shape.
3. U102 is drawn as two units under one reference. sch_post.py lays out field stacks by Reference, which would put
   unit 2's stack on top of unit 1's, so U102 is NOT in the table's `fields:` block; its block `unit_fields:` is applied
   here per unit with sch_post.field_layout (unit 1: Reference, Value, LCSC; unit 2: Reference only).
Run after sch_post.py: .venv/bin/python out/sch/09_charger_ts_a2/post_labels.py kicad/dome-a-core/09_charger_ts_a2.kicad_sch
"""
import re
import sys

import yaml

R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")
from sch_post import TOP_SYM, field_layout  # noqa: E402

p = sys.argv[1]
s = open(p).read()
n = 0


def fix(m):
    global n
    blk = m.group(0)
    name = m.group(1)
    a = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)", blk)
    x, y, r = float(a.group(1)), float(a.group(2)), int(float(a.group(3)))
    if r not in (0, 180):
        return blk
    L = 0.9 * 1.27 * len(name) + 2.5 * 1.27 + 1.27
    L = round(round(L / 1.27) * 1.27, 2)
    nx = round(x + L, 2) if r == 0 else round(x - L, 2)
    just = "left" if r == 0 else "right"
    i = blk.index('(property "Intersheetrefs"')
    head, tail = blk[:i], blk[i:]
    tail = re.sub(r"\(at [-\d.]+ [-\d.]+ [-\d.]+\)", f"(at {nx:g} {y:g} 0)", tail, count=1)
    tail = re.sub(r"\(justify \w+\)", f"(justify {just})", tail, count=1)
    n += 1
    return head + tail


s = re.sub(r'\t\(global_label "([^"]+)".*?\n\t\)\n', fix, s, flags=re.S)

SHAPES = {"A2_CHG_EN": "output", "CHG_TS_COLD": "input", "CHG_TS_HOT": "input"}
k = 0
for name, shape in SHAPES.items():
    s, c = re.subn(r'(\t\(global_label "%s"\n\t\t\(shape )bidirectional\)' % name, r'\g<1>%s)' % shape, s)
    k += c
print(f"{k} label shape(s) set")

tab = yaml.safe_load(open(R + "/state/schematic/09_charger_ts_a2.yaml"))
uf = tab.get("unit_fields") or {}
out, last, nu = [], 0, 0
for m in TOP_SYM.finditer(s):
    sym = m.group(0)
    ref = re.search(r'^\t\t\(property "Reference" "([^"]+)"', sym, re.M)
    unit = re.search(r"^\t\t\(unit (\d+)\)", sym, re.M)
    if ref and unit and ref.group(1) in uf and int(unit.group(1)) in uf[ref.group(1)]:
        sym = field_layout(sym, uf[ref.group(1)][int(unit.group(1))], 32)
        nu += 1
    out.append(s[last:m.start()] + sym)
    last = m.end()
out.append(s[last:])
s = "".join(out)
open(p, "w").write(s)
print(f"{p}: {n} global label intersheet reference(s) placed beyond the label body; {nu} unit field stack(s) laid out")
