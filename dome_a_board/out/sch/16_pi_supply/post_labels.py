"""Sheet 16 post step (9 Dec 2026; copied from out/sch/15_bank_monitor/post_labels.py).

1. Global labels: Copper writes the Intersheetrefs field at the label anchor, so kicad-cli plots the page number ON the
   label text (sheet 05 finding, RISKS). Move it to the far end of the label body:
   anchor -/+ (0.9 x size x characters + 2.5 x size + 1.27), justified away from the label.
2. Label shapes (display only, no net change): the Pi GPIO lines leave J1001 for the parts they drive (P1 / P2_CHG_EN,
   SL_SW_EN, AM_EN, CHG_VABS, BTN_LED, ICHG_A_EN): output. I2C_A_SCL / SDA stay bidirectional; PWRBTN_A / B (bare
   button contacts to the Pi J2 pads) passive.
Run after sch_post.py: .venv/bin/python out/sch/16_pi_supply/post_labels.py kicad/dome-a-core/16_pi_supply.kicad_sch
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

SHAPES = {n: "output" for n in ("P1_CHG_EN", "P2_CHG_EN", "SL_SW_EN", "AM_EN", "CHG_VABS", "BTN_LED", "ICHG_A_EN")}
SHAPES.update({n: "passive" for n in ("PWRBTN_A", "PWRBTN_B")})
k = 0
for name, shape in SHAPES.items():
    s, c = re.subn(r'(\t\(global_label "%s"\n\t\t\(shape )bidirectional\)' % name, r'\g<1>%s)' % shape, s)
    k += c
print(f"{k} label shape(s) set")
open(p, "w").write(s)
print(f"{p}: {n} global label intersheet reference(s) placed beyond the label body")
