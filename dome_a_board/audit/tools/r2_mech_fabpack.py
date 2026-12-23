"""R2 mech/doc review, lead 4: fab pack (out/fab) vs the audited design.
- BOM_JLC.csv / CPL_JLC.csv refdes sets vs audit/raw/bom.csv (kicad-cli 18 Dec) and ALL.txt DNP column
- value / LCSC per ref
- CPL position and rotation vs the saved .kicad_pcb (pcbnew), rotation offset = CPL - KiCad (mod 360)
Read-only. Run with kipython (pcbnew)."""
import csv, os, re, collections, hashlib
R = os.path.expanduser("~/dome-a-pcb")
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]
# audited BOM
aud = {r["Reference"]: r for r in csv.DictReader(open(f"{R}/audit/raw/bom.csv"))}
# expand grouped refs if any
aud2 = {}
for k,r in aud.items():
    for ref in k.split(","): aud2[ref.strip()] = r
aud = aud2
dnp = {}
for l in open(f"{R}/audit/blocks/ALL.txt"):
    if re.match(r"^[A-Z]+[0-9]+ \|", l):
        f = [x.strip() for x in l.split("|")]
        dnp[f[0]] = (f[5] == "DNP", f[2], f[3], f[4])
print(f"audited BOM refs: {len(aud)}; ALL.txt parts: {len(dnp)}; DNP in ALL.txt: {sum(1 for v in dnp.values() if v[0])}")
# JLC BOM
jb = {}
for r in csv.DictReader(open(f"{R}/out/fab/BOM_JLC.csv")):
    for ref in r["Designator"].split(","):
        ref=ref.strip()
        if ref in jb: print("DUPLICATE in BOM_JLC:", ref)
        jb[ref] = r
cpl = {}
for r in csv.DictReader(open(f"{R}/out/fab/CPL_JLC.csv")):
    if r["Designator"] in cpl: print("DUPLICATE in CPL:", r["Designator"])
    cpl[r["Designator"]] = r
print(f"BOM_JLC refs: {len(jb)} in {sum(1 for _ in open(f'{R}/out/fab/BOM_JLC.csv'))-1} lines; CPL rows: {len(cpl)}")
fitted = {k for k,v in dnp.items() if not v[0]}
nofit_kinds = re.compile(r"^(TP|NT|FID|H|MH|JP1001$)")
print("\nBOM_JLC vs CPL set difference:", sorted(set(jb)^set(cpl)))
print("In BOM_JLC but DNP in ALL.txt:", sorted(r for r in jb if r in dnp and dnp[r][0]))
print("In BOM_JLC but not in ALL.txt:", sorted(r for r in jb if r not in dnp))
miss = sorted(r for r in fitted if r not in jb)
print(f"Fitted in ALL.txt but not in BOM_JLC ({len(miss)}):", miss)
print("\nPer-ref LCSC / value mismatches (BOM_JLC vs audited bom.csv):")
n=0
for ref,r in sorted(jb.items()):
    a = aud.get(ref)
    if not a: print("  ", ref, "not in audited bom.csv"); continue
    if r["LCSC Part #"].strip() != a["LCSC"].strip():
        print(f"   {ref}: LCSC fab {r['LCSC Part #']} vs audited {a['LCSC']}"); n+=1
    if r["Comment"].strip() != a["Value"].strip():
        print(f"   {ref}: value fab '{r['Comment']}' vs audited '{a['Value']}'"); n+=1
print(f"   mismatches: {n}")
# DNP refs in the order notes
on = open(f"{R}/out/ORDER_NOTES.md").read()
m = re.search(r"DNP \(20 parts, by design\):\*\* ([^.]+)\.", on)
notes_dnp = {x.strip() for x in m.group(1).split(",")} if m else set()
all_dnp = {k for k,v in dnp.items() if v[0]}
print("\nDNP list ORDER_NOTES vs ALL.txt: only notes", sorted(notes_dnp-all_dnp), "only ALL.txt", sorted(all_dnp-notes_dnp))
# CPL vs board
import pcbnew
b = pcbnew.LoadBoard(f"{R}/kicad/dome-a-core/dome-a-core.kicad_pcb")
fps = {f.GetReference(): f for f in b.GetFootprints()}
off = collections.Counter(); posdiff=[]
rows=[]
for ref,r in sorted(cpl.items()):
    f = fps.get(ref)
    if not f: print("CPL ref not on board:", ref); continue
    x = pcbnew.ToMM(f.GetPosition().x); y = pcbnew.ToMM(f.GetPosition().y)
    cx = float(r["Mid X"].replace("mm","")); cy = float(r["Mid Y"].replace("mm",""))
    d = ((cx-x)**2 + (cy+y)**2)**0.5
    ro = (float(r["Rotation"]) - f.GetOrientationDegrees()) % 360
    fpn = f.GetFPIDAsString().split(":")[-1]
    off[(fpn, round(ro))] += 1
    if d > 0.01: posdiff.append((ref, fpn, round(d,3)))
    rows.append((ref,fpn,round(ro)))
print("\nCPL rotation offset (CPL - board) by footprint:")
for (fpn,ro),c in sorted(off.items()):
    if ro: print(f"   {fpn:45s} +{ro:3d}  x{c}  refs={[r for r,fp,o in rows if fp==fpn and o==ro]}")
print(f"   footprints with offset 0: {sum(c for (fpn,ro),c in off.items() if ro==0)} rows")
print("\nCPL position differs from board origin by > 0.01 mm:", posdiff)
# mtimes and identity of the three fab copies
import time
for p in ["kicad/dome-a-core/dome-a-core.kicad_pcb","kicad/dome-a-core/dome-a-core.kicad_sch","out/fab/dome-a-core_gerbers_jlc.zip","out/fab/BOM_JLC.csv","out/fab/CPL_JLC.csv","audit/raw/bom.csv"]:
    print(f"   {p}: mtime {time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(f'{R}/{p}')))} sha {sha(f'{R}/{p}')}")
for p in ["dome-a-core_gerbers_jlc.zip","BOM_JLC.csv","CPL_JLC.csv"]:
    for alt in ["kicad/dome-a-core/copper-out/fab","out/handoff/fab"]:
        q=f"{R}/{alt}/{p}"
        print(f"   {alt}/{p}: {'same as out/fab' if os.path.exists(q) and sha(q)==sha(f'{R}/out/fab/{p}') else ('DIFFERENT' if os.path.exists(q) else 'absent')}")
