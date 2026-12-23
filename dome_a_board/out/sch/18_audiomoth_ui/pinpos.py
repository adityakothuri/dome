"""Print sheet pin positions of a symbol placed at (x, y, rot, mirror). Usage: pinpos.py LIB_ID X Y [ROT] [MIRROR]"""
import sys
sys.path.insert(0, "/Users/sandhyakothuri/dome-a-pcb/scripts")
import kicad_lib as K
from sch_style_check import xf
lid, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
rot = int(sys.argv[4]) if len(sys.argv) > 4 else 0
mir = sys.argv[5] if len(sys.argv) > 5 else None
for p in K.symbol(lid)["pins"]:
    X, Y = xf(p["at"][0], p["at"][1], x, y, rot, mir)
    print(p["num"], p["name"], round(X, 2), round(Y, 2))
