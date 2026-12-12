# auto_rj.py REF [--skip a,b] : try rj.py on every non-zone link (both directions), Default/Stage nets
import json,re,subprocess,sys,os,fnmatch
S=os.path.dirname(os.path.abspath(__file__)); ref=sys.argv[1]
arg=lambda k,d: sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
skip=set(arg("--skip","").split(","))-{""}
pats=json.load(open(os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pro")))["net_settings"]["netclass_patterns"]
def cls(net):
    s=net.split("/")[-1]
    for p in pats:
        if fnmatch.fnmatchcase(net,p["pattern"]) or fnmatch.fnmatchcase(s,p["pattern"]): return p["netclass"]
    return "Default"
PAD=re.compile(r"^(?:PTH )?[Pp]ad (\S+) \[(.+?)\] of (\S+) on (\S+)")
LAY=re.compile(r" on (\S+\.Cu)")
tried=set()
def end(it):
    m=PAD.match(it["description"])
    p="%.3f,%.3f"%(it["pos"]["x"],it["pos"]["y"])
    if m: return "%s.%s"%(m.group(3),m.group(1)), ("F.Cu" if "F.Cu" in m.group(4) else "B.Cu" if "B.Cu" in m.group(4) else "In3.Cu")
    if it["description"].startswith("Via"): return p,"In3.Cu"
    l=LAY.search(it["description"]); return p,(l.group(1) if l else "F.Cu")
while True:
    d=json.load(open(ref)); prog=False
    for u in d["unconnected_items"]:
        a,b=u["items"]
        if a["description"].startswith("Zone") or b["description"].startswith("Zone"): continue
        net=re.search(r"\[(.+?)\]",a["description"]).group(1); c=cls(net); s=net.split("/")[-1]
        if s in skip or c not in ("Default","Stage"): continue
        via="0.45,0.2" if c=="Default" else "0.6,0.3"
        for x,y in ((a,b),(b,a)):
            (sp,sl),(gp,gl)=end(x),end(y)
            k=(sp,gp)
            if k in tried: continue
            tried.add(k)
            r=subprocess.run(["python3",S+"/rj.py",ref,s,sp,gp,sl,via,"0.15"],capture_output=True,text=True,env=dict(os.environ,GL=(gl if gl!="In3.Cu" else "In3.Cu")))
            ok=r.returncode==0
            print(s,sp,"->",gp,sl,"OK" if ok else "no", r.stdout.strip().splitlines()[-1][:120] if r.stdout.strip() else "",flush=True)
            if ok:
                import shutil; shutil.copy(S+"/drc_rj.json",ref); prog=True; break
        if prog: break
    if not prog: break
print("DONE",len(json.load(open(ref))["unconnected_items"]))
