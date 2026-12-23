"""Sheet 18 post step (9 Dec 2026; copied from out/sch/17_starlink/post_labels.py).

1. Global labels: Copper writes the Intersheetrefs field at the label anchor, so kicad-cli plots the page number ON the
   label text (sheet 05 finding, RISKS). Move it to the far end of the label body:
   anchor -/+ (0.9 x size x characters + 2.5 x size + 1.27), justified away from the label.
2. Label shapes (display only, no net change), matching sheet 16's output / passive shapes: AM_EN and BTN_LED input (Pi GPIO23 via J1001.13, GPIO13 via J1001.16), PWRBTN_A / PWRBTN_B passive (bare button contacts to J1001.14 / .15).
Run after sch_post.py: .venv/bin/python out/sch/18_audiomoth_ui/post_labels.py kicad/dome-a-core/18_audiomoth_ui.kicad_sch
"""
import re
import sys

R = "/Users/sandhyakothuri/dome-a-pcb"
sys.path.insert(0, R + "/scripts")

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

# sheet 18: AM_EN / BTN_LED come IN from the Pi (sheet 16 draws them output); PWRBTN_A / B are passive contacts (sheet 16: passive)
SHAPES = {"AM_EN": "input", "BTN_LED": "input", "PWRBTN_A": "passive", "PWRBTN_B": "passive"}
k = 0
for name, shape in SHAPES.items():
    s, c = re.subn(r'(\t\(global_label "%s"\n\t\t\(shape )bidirectional\)' % name, r'\g<1>%s)' % shape, s)
    k += c
print(f"{k} label shape(s) set")
open(p, "w").write(s)
print(f"{p}: {n} global label intersheet reference(s) placed beyond the label body")
