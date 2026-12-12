"""pair.py REF A B [--via d,dr]: escape vias at both pads (esc best candidates), then route_astar via->via on inner layers.
Gate: keep if errors 0, parity 0, no net rise, no neck regression, total falls."""
import json, subprocess, sys, os, shutil
S=os.path.dirname(os.path.abspath(__file__)); R=os.path.expanduser("~/dome-a-pcb"); B=R+"/kicad/dome-a-core/dome-a-core.kicad_pcb"
ref,A,Bp=sys.argv[1:4]
arg=lambda k,d: sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
VIA=arg("--via","0.45,0.2")
def esc(p):
    r=subprocess.run(["kipython",S+"/esc.py",B,p,"--n","40","--r","2.5"],capture_output=True,text=True)
    d=json.loads([l for l in r.stdout.splitlines() if l.startswith("{")][0]); picks=[]
    for c in d["best"]:
        if all(abs(c["at"][0]-q["at"][0])+abs(c["at"][1]-q["at"][1])>0.3 for q in picks): picks.append(c)
        if len(picks)>=3: break
    return d["net"],d["layer"],picks
net,la,pa=esc(A); _,lb,pb=esc(Bp)
print("picks",[c["at"] for c in pa],[c["at"] for c in pb],flush=True)
base=len(json.load(open(ref))["unconnected_items"])
short=net.split("/")[-1]
for ca in pa:
    for cb in pb:
        shutil.copy(B,S+"/bak_pair.kicad_pcb")
        ops=[]
        for p,c,l in ((A,ca,la),(Bp,cb,lb)):
            if c["stub"]>0.001: ops.append({"op":"track","net":net,"layer":l,"w":0.15,"pts":["PAD:"+p,c["at"]]})
            ops.append({"op":"via","net":net,"at":c["at"],"d":c["via"][0],"drill":c["via"][1]})
        json.dump(ops,open(S+"/pair_ops.json","w"))
        subprocess.run(["kipython",S+"/ops.py",S+"/pair_ops.json"],capture_output=True)
        st="%g,%g"%tuple(ca["at"]); gl="%g,%g"%tuple(cb["at"])
        ok=False
        for L0 in ("In3.Cu","In2.Cu"):
            r=subprocess.run(["python3",S+"/rj.py",ref,short,st,gl,L0,VIA,"0.15","In3.Cu,In2.Cu,B.Cu"],capture_output=True,text=True,env=dict(os.environ,GL=L0))
            print("  ",ca["at"],cb["at"],L0,r.stdout.strip().splitlines()[-1][:150] if r.stdout.strip() else r.stderr[-150:],flush=True)
            if r.returncode==0: ok=True; break
        if ok:
            shutil.copy(S+"/drc_rj.json",ref); print("KEPT"); sys.exit(0)
        shutil.copy(S+"/bak_pair.kicad_pcb",B)
print("NONE"); sys.exit(1)
