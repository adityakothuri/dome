import json, subprocess, shutil, os
S=os.path.expanduser("~/dome-a-pcb/out/routing/s21"); B=os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pcb")
P=os.path.expanduser("~/dome-a-pcb/kicad/dome-a-core/dome-a-core.kicad_pro")
d=json.load(open(S+"/"+__import__("sys").argv[1])); vs=[v for v in d["violations"] if v["type"] in("track_dangling","via_dangling","hole_to_hole")]
kept=0
for i,v in enumerate(vs):
    shutil.copy(B,S+"/s12/bak_c.kicad_pcb")
    e=dict(d); e["violations"]=[v]; json.dump(e,open(S+"/s12/one.json","w"))
    r=subprocess.run(["kipython",os.path.expanduser("~/dome-a-pcb/scripts/clean_dangling.py"),B,S+"/s12/one.json","--write"],capture_output=True,text=True)
    if subprocess.run(["cmp","-s",P,S+"/../s20/pro_pre6.json"]).returncode: subprocess.run(["git","-C",os.path.expanduser("~/dome-a-pcb"),"checkout","kicad/dome-a-core/dome-a-core.kicad_pro"]); print("PRO restored")
    subprocess.run(["kicad-cli","pcb","drc","--format","json","--schematic-parity","--severity-all","--refill-zones","-o",S+"/s12/t.json",B],capture_output=True)
    t=json.load(open(S+"/s12/t.json")); err=sum(1 for x in t["violations"] if x["severity"]=="error")
    ok = err==0 and not t["unconnected_items"] and not t.get("schematic_parity")
    if not ok: shutil.copy(S+"/s12/bak_c.kicad_pcb",B)
    else: kept+=1
    print(i, v["type"], v["items"][0]["description"][:50], "KEPT" if ok else "reverted", flush=True)
print("removed", kept, "of", len(vs))
