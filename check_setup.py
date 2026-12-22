"""Is this computer ready to work on the enclosure? Run with dome_cad's Python; setup.sh / setup.ps1 run it at the end.
FAIL = the CAD build will not work. MISSING = only the named job needs it."""
import json
import os
import sys
from pathlib import Path

CAD = Path(__file__).resolve().parent / "dome_cad"
os.chdir(CAD)
sys.path[:0] = ["scripts", "v2/scripts"]
bad = 0


def check(name, fn):
    global bad
    try:
        print(f"ok       {name}: {fn()}")
    except Exception as e:                              # report every problem, not just the first
        bad += 1
        print(f"FAIL     {name}: {type(e).__name__}: {e}")


def cad():
    import cadquery as cq
    import scipy, trimesh  # noqa: E401, F401
    v = cq.Workplane().box(1, 2, 3).val().Volume()
    assert abs(v - 6) < 1e-6
    return f"CadQuery {cq.__version__}, Python {sys.version.split()[0]}"


def step():
    import cadquery as cq
    f = "v2/out/step/kitF/latch_plate.step"
    return f"{f}, {cq.importers.importStep(f).val().Volume() / 1000:.1f} cm3"


def board():
    import board_layout as B
    r = B.load(B.PCB / "layout_V19_D89.75.json")
    want = json.loads(Path("v2/state/kitF_checks.json").read_text(encoding="utf-8"))["layout"]["sha256"]
    assert r["sha256"] == want, "not the board layout the current enclosure was built from"
    assert r.get("connectors") and r.get("outline"), "outline or connector data missing"
    return f"{len(r['parts'])} parts, from {B.PCB_ROOT}"


def text():
    assert sys.flags.utf8_mode or sys.getfilesystemencoding() == "utf-8" and sys.platform != "win32", "set PYTHONUTF8=1 and open a new terminal"
    return "UTF-8"


check("CAD library", cad)
check("part files", step)
check("board layout", board)
check("text encoding", text)
import machine_paths as M  # noqa: E402
for job, name, p in (("slicing", "OrcaSlicer (2.4.2 was used; set ORCA)", M.ORCA), ("slicing", "Orca's Bambu profiles (set ORCA_PROFILES)", M.ORCA_PROFILES),
                     ("PDF guides", "Chrome or Edge (set CHROME)", M.CHROME)):
    print(f"{'ok      ' if Path(p).exists() else 'MISSING '} {name}, for {job}: {p}")
sys.exit(1 if bad else 0)
