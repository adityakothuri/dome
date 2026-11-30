import sys, json, subprocess, os
sys.path.insert(0,'scripts')
import floorplan_pack as fp
f=sys.argv[1]; sel=sys.argv[2] if len(sys.argv)>2 else "lanes"
L=json.load(open(f)); W,H=L['board']['w'],L['board']['h']; S=4.5
mods=fp.load_modules(); P={pl['id']:fp.Placed(pl,mods[pl['module']]) for pl in L['modules']}
X=lambda xb:(W-xb)*S+10; Y=lambda yb:(H-yb)*S+10
o=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Helvetica" font-size="7"><rect width="100%%" height="100%%" fill="white"/>'%(W*S+20,H*S+20)]
def R(r,**kw): o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>'%(X(r[2]),Y(r[3]),(r[2]-r[0])*S,(r[3]-r[1])*S," ".join('%s="%s"'%(k.replace("_","-"),v) for k,v in kw.items())))
R((0,0,W,H),fill="none",stroke="black")
for p in P.values():
    R(p.box,fill="#eee",stroke="#888"); o.append('<text x="%.1f" y="%.1f" fill="#555">%s</text>'%(X(p.box[2])+2,Y(p.box[3])+10,p.id))
    for q in p.parts:
        if q['kind'].startswith(fp.TH_KINDS) or any(d['th'] for d in q['pads']): R(q['r'],fill="#fbb",stroke="none",fill_opacity=0.6)
for s in L['screws']: o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#000"/>'%(X(s['xb']),Y(s['yb']),3.25*S))
for f_ in L['via_fields']: R((f_['xb0'],f_['yb0'],f_['xb1'],f_['yb1']),fill="#0a0" if f_['net']=='GND' else "#a0a",stroke="none")
pal=["#e6194b","#3cb44b","#4363d8","#f58231","#911eb4","#008080","#9a6324","#800000","#808000","#000075","#f032e6","#469990"]
k=0
for c in L['corridors']:
    lay=c['layer']; gnd=c.get('net')=='GND'
    if sel=="lanes" and (lay=='top' or gnd): continue
    if sel=="power" and not (lay=='top' or gnd): continue
    col=pal[k%len(pal)]; k+=1
    for r in c['rects']:
        R((r['xb0'],r['yb0'],r['xb1'],r['yb1']),fill=col,fill_opacity=0.35 if gnd else 0.75,stroke=col,stroke_dasharray="4 2" if lay=='bottom' else "none")
    r=c['rects'][len(c['rects'])//2]
    o.append('<text x="%.1f" y="%.1f" fill="%s" font-weight="bold">%s%s</text>'%(X(r['xb1']),Y(r['yb1'])-1,col,c['id'],"(b)" if lay=='bottom' else ""))
o.append('</svg>')
out='out/tmp/r11/dbg_%s.svg'%sel
open(out,'w').write("\n".join(o))
subprocess.run(['qlmanage','-t','-s','1800','-o','out/tmp/r11',out],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
