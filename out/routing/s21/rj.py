# rj.py REF NET START(x,y|PAD) GOAL(x,y|PAD) [start_layer] [via d,dr] [w] [layers] -- one route_astar job + gate; revert on fail
import sys, json, subprocess, shutil, os
S=os.path.dirname(os.path.abspath(__file__)); R=os.path.expanduser("~/dome-a-pcb"); B=R+"/kicad/dome-a-core/dome-a-core.kicad_pcb"
ref,net,st,gl=sys.argv[1:5]
L0=sys.argv[5] if len(sys.argv)>5 else "In3.Cu"
via=list(map(float,(sys.argv[6] if len(sys.argv)>6 else "0.6,0.3").split(",")))
w=float(sys.argv[7]) if len(sys.argv)>7 else 0.15
lay=(sys.argv[8] if len(sys.argv)>8 else "In3.Cu,In2.Cu,B.Cu,F.Cu").split(",")
full=subprocess.run(["kipython","-c","import pcbnew;b=pcbnew.LoadBoard('%s');print([str(n) for n in b.GetNetsByName().keys() if str(n).split('/')[-1]=='%s'][0])"%(B,net)],capture_output=True,text=True).stdout.strip().splitlines()[-1]
job={"name":"rj","net":full,"width":w,"layers":lay,"via":via,"soft_zones":True,"margin":8,"max_nodes":2500000,"start_layer":L0}
if "," in st: job["start"]=list(map(float,st.split(",")))
else: job["start_pad"]=st
if "," in gl: job["goal"]=list(map(float,gl.split(","))); job["goal_radius"]=0.2; job["goal_layers"]=[os.environ.get("GL","F.Cu")]
else: job["goal_pad"]=gl
json.dump([job],open(S+"/rj_job.json","w"))
shutil.copy(B,S+"/bak_rj.kicad_pcb")
r=subprocess.run(["kipython",R+"/scripts/route_astar.py",B,S+"/rj_job.json","--grid","0.05","--safe","0.04","--write"],capture_output=True,text=True)
o=[l for l in r.stdout.splitlines() if l.startswith("{")]
print(o[0][:200] if o else r.stderr[-300:])
if not o or not json.loads(o[0]).get("ok"): shutil.copy(S+"/bak_rj.kicad_pcb",B); print("NOPATH"); sys.exit(1)
subprocess.run(["kipython",S+"/dedupe.py",B],capture_output=True)
g=subprocess.run(["python3",S+"/gate.py",ref,"rj"],capture_output=True,text=True); print(g.stdout.strip())
fell=len(json.load(open(S+"/drc_rj.json"))["unconnected_items"])<len(json.load(open(ref))["unconnected_items"])
if (g.returncode!=0 or not fell) and "keep" not in sys.argv: shutil.copy(S+"/bak_rj.kicad_pcb",B); print("REVERTED"); sys.exit(1)
