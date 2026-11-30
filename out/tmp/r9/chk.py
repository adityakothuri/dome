"""placement-check helper (round 9): prints the placement checks of a layout in full. usage: chk.py layout.json [all]"""
import sys, io, contextlib
sys.path.insert(0, "/Users/sandhyakothuri/dome-a-pcb/scripts")
import floorplan_pack as fp
fp.MAXBAD = 60
PLACE = ("modules", "depth", "inside", "overlap", "stretch", "screws", "reach", "rests", "pedestal", "lid blocks", "bosses", "access", "under", "ground", "zones", "leads", "metal", "posts", "under parts", "lid steps")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ok, row = fp.check(sys.argv[1], fp.load_modules())
out = buf.getvalue().splitlines()
bad = 0
for ln in out:
    nm = ln[:11].strip()
    if ln[12:16] in ("PASS", "FAIL") and (nm in PLACE or (len(sys.argv) > 2 and sys.argv[2] == "all")):
        if ln[12:16] == "FAIL":
            bad += nm in PLACE
            print(ln[:int(sys.argv[3]) if len(sys.argv) > 3 else 2500])
    if ln.startswith("fill") or ln.startswith("RESULT"):
        print(ln)
print("PLACEMENT:", "PASS" if bad == 0 else "FAIL (%d checks)" % bad)
