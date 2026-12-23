import sys,os,io,contextlib
sys.path.insert(0,"scripts")
import floorplan_pack as fp, pack_checks9 as c9
c9.install()
fp.OUT=os.path.join(fp.ROOT,"out","tmp","probe")
mods=fp.load_modules() if hasattr(fp,"load_modules") else None
sys.argv=["x",sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    try: fp.main()
    except SystemExit: pass
X=c9._ST["X"]; P=c9.plane(X)
y=float(os.environ.get("Y","67.8"))
for r,d,what in P.cuts:
    if r[1]-d<=y<=r[3]+d and r[2]+d>=144.8 and r[0]-d<=192.2:
        print(round(r[0]-d,2),round(r[2]+d,2),what)
if os.environ.get("SHOW"):
    p,q=X.byref["Q433"]
    for d in q["pads"]: print("Q433 pad",d["n"],d["net"],[round(v,2) for v in d["r"]])
    for pid,pp in X.P.items():
        b=pp.box
        if b[2]>140 and b[0]<180 and b[3]>55 and b[1]<84: print("module",pid,pp.side,[round(v,2) for v in b])
    for f in X.fields:
        if f["xb1"]>140 and f["yb1"]>55: print("field",f["id"],f["xb0"],f["yb0"],f["xb1"],f["yb1"])
    for c in X.cor:
        for k in c["rects"]:
            r=(k["xb0"],k["yb0"],k["xb1"],k["yb1"])
            if r[2]>145 and r[0]<175 and r[3]>62 and r[1]<80: print("cor",c["id"],c["layer"],[round(v,2) for v in r])
