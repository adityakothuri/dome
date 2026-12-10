"""Put footprints back to given positions and lock them (kipython). Use: kipython scripts/d092_revert_part.py ABS_BOARD REF:X:Y:ROT [...]"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
for a in sys.argv[2:]:
    r, x, y, rot = a.split(":"); f = b.FindFootprintByReference(r)
    f.SetOrientationDegrees(float(rot)); f.SetPosition(pcbnew.VECTOR2I(int(float(x) * 1e6), int(float(y) * 1e6))); f.SetLocked(True)
    print(r, x, y, rot)
b.Save(sys.argv[1])
