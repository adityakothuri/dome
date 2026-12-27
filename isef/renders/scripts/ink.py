"""Turn the layers that lines.py makes into one two-ink drawing.  python ink.py <prefix from lines.py> <out.png>"""
import sys
from PIL import Image
pre, out = sys.argv[1:3]; K = (17, 16, 20); L = lambda k: Image.open(f"{pre}_{k}.png").split()[3]; im = Image.new("RGBA", L("paper").size, (255, 255, 255, 0))
for k, c in (("paper", (255, 255, 255)), ("ink", (82, 28, 196)), ("solid", K), ("line", K)):
    lay = Image.new("RGBA", im.size, c + (0,)); lay.putalpha(L(k)); im = Image.alpha_composite(im, lay)
im.save(out)
