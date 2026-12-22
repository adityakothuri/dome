"""Go / no-go battery gauge for the TEDx print (the LF-H packs arrive after everything is printed).
Outside = PACK_WORST (111.6 x 39.6 x 72.5): if this drops into a pocket and the lid closes, any real pack will.
Open tray, printed on its 111.6 x 72.5 face so the 39.6 is the Z (accurate) axis. Two ribs keep the walls from flexing.
Two 4 mm holes in the lead end mark the two corners the leads can leave from (PCM edge).
Run: .venv/bin/python scripts/tedx_gauge.py
  -> step/tedx/tedx_pack_gauge.step, stl/print/tedx/tedx_pack_gauge.stl, print_tedx_P1P/00g_pack_gauge.gcode.3mf"""
import json, shutil, sys
from pathlib import Path
import cadquery as cq
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from stl_clean import export_watertight
P = json.loads((ROOT / "tedx/layout.json").read_text())["params"]
LEN, ACROSS, TALL = P["PACK_WORST"]          # 111.6 (6 cells), 39.6 (2 rows), 72.5 (cell axis, PCM on top)
WALL, FLOOR, RIB, EF = 1.2, 1.2, 1.2, 0.4    # EF: bed-edge chamfer, so elephant foot cannot make the gauge read big

def build():
    # print frame: x = LEN, y = TALL (PCM edge at y = TALL), z = ACROSS (open at the top)
    g = cq.Workplane("XY").box(LEN, TALL, ACROSS, centered=False).faces("<Z").edges().chamfer(EF)
    cav = cq.Workplane("XY").box(LEN - 2 * WALL, TALL - 2 * WALL, ACROSS, centered=False).translate((WALL, WALL, FLOOR))
    g = g.cut(cav)
    for x in (LEN / 3, 2 * LEN / 3):         # ribs across the 72.5, 6 mm short of the rim
        g = g.union(cq.Workplane("XY").box(RIB, TALL - 2 * WALL + 0.02, ACROSS - FLOOR - 6.0, centered=False)
                    .translate((x - RIB / 2, WALL - 0.01, FLOOR - 0.01)))
    for zc in (8.0, ACROSS - 8.0):           # lead exits: lead end (x = LEN), PCM edge, either corner across the 39
        g = g.cut(cq.Workplane("YZ").circle(2.0).extrude(WALL + 2).translate((LEN - WALL - 1, TALL - 7.0, zc)))
    try:                                     # labels engraved 0.4 into the floor (0.8 left)
        for txt, x, y in (("PCM EDGE", LEN / 6, TALL - 9.0), ("LEADS >", 5 * LEN / 6, TALL - 9.0), ("WORST-CASE PACK", LEN / 2, 8.0)):
            t = cq.Workplane("XY").text(txt, 5.0, 0.5, kind="bold").translate((x, y, FLOOR - 0.4))
            g2 = g.cut(t)
            if g2.val().isValid() and len(g2.solids().vals()) == 1:
                g = g2
    except Exception as e:
        print("labels skipped:", e)
    return g.val()

def main():
    s = build()
    bb = s.BoundingBox()
    size = [round(v, 3) for v in (bb.xlen, bb.ylen, bb.zlen)]
    one = s.isValid() and len(s.Solids()) == 1
    ok = one and all(abs(a - b) < 1e-3 for a, b in zip(size, (LEN, TALL, ACROSS)))
    print("gauge", size, "one valid solid:", one, f"{s.Volume() / 1000:.1f} cm3", "OK" if ok else "FAIL")
    if not ok:
        sys.exit(1)
    cq.exporters.export(cq.Workplane().add(s), str(ROOT / "step/tedx/tedx_pack_gauge.step"))
    stl = ROOT / "stl/print/tedx/tedx_pack_gauge.stl"
    m = export_watertight(s, str(stl))
    print("stl watertight:", m.is_watertight, "bed face z =", round(float(m.bounds[0][2]), 3))
    if "--no-slice" in sys.argv:
        return
    import tedx_print_audit as TA            # same OrcaSlicer call and presets as every other plate
    r = TA.slice_part("pack_gauge", stl, "petg_plain")
    print("slice", r)
    if r.get("ok"):
        shutil.copy(TA.OUT / "pack_gauge" / "pack_gauge.gcode.3mf", TA.PLATES / "00g_pack_gauge.gcode.3mf")
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
