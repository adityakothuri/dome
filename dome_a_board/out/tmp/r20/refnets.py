import glob, yaml, os, sys
I={}; N={}
for f in sorted(glob.glob("state/intent/B*.yaml")):
    d = yaml.safe_load(open(f))
    for r,c in d["components"].items(): I[r]=c
    for n,v in (d.get("nets") or {}).items():
        for p in v.get("pins",[]):
            r,pin=p.split(".",1); N.setdefault(r,[]).append("%s:%s"%(pin,n))
for r in sys.argv[1:]:
    c=I.get(r,{})
    print("%-6s %-28s %s | %s"%(r,str(c.get("part") or c.get("value"))[:28],"DNP" if c.get("dnp") else "", " ".join(N.get(r,[]))))
    if "-v" in os.environ.get("V",""): print("      ", str(c.get("role"))[:200])
