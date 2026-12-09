"""Sheet 07 post step (8 Dec 2026): place each global label's Intersheetrefs field beyond the label body.

Copper writes the field at the label anchor; the project shows intersheet references (dome-a-core.kicad_pro
intersheets_ref_show = true), so kicad-cli plots the page number ON the label text (sheet 05 render: a '4' over the N of
CHG_VIN; sheet 04's CHG_VIN now shows a '5' over its C, reported, not touched here). This moves the field to the far
end of the label body: anchor -/+ (0.9 x size x characters + 2.5 x size + 1.27), justify away from the label.
Run after sch_post.py: .venv/bin/python out/sch/07_charger_ichg/post_labels.py kicad/dome-a-core/07_charger_ichg.kicad_sch
"""
import re
import sys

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

# Round 2 (critic r1 L4): the five enables are inputs to this sheet; draw them with the input shape (display only,
# no net change). CHG_ICHG (the pin) stays bidirectional.
INPUTS = ("P1_CHG_EN", "P2_CHG_EN", "A1_CHG_EN", "A2_CHG_EN", "ICHG_A_EN")
k = 0
for name in INPUTS:
    s, c = re.subn(r'(\t\(global_label "%s"\n\t\t\(shape )bidirectional\)' % name, r'\1input)', s)
    k += c
print(f"{k} enable label(s) set to input shape")
open(p, "w").write(s)
print(f"{p}: {n} global label intersheet reference(s) placed beyond the label body")
