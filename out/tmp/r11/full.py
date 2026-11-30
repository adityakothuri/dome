import sys, io, contextlib
sys.path.insert(0, 'scripts')
import floorplan_pack as fp
fp.MAXBAD = 99
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ok, row = fp.check(sys.argv[1], fp.load_modules())
out = buf.getvalue().splitlines()
only = sys.argv[2:] 
for l in out:
    if "FAIL" in l[:20] or l.startswith("RESULT"):
        name = l[:11].strip()
        if only and name not in only and not l.startswith("RESULT"): continue
        print(l[:17]); [print("     -", x) for x in l[18:].split("; ")]
