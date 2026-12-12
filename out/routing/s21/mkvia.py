# mkvia.py NET PADX,PADY VX,VY D,DRILL [W] [LAYER] > ops.json   (stub + via)
import sys, json
net=sys.argv[1]; p=list(map(float,sys.argv[2].split(','))); v=list(map(float,sys.argv[3].split(','))); d=list(map(float,sys.argv[4].split(',')))
w=float(sys.argv[5]) if len(sys.argv)>5 else 0.2; L=sys.argv[6] if len(sys.argv)>6 else "F.Cu"
ops=[{"op":"via","net":net,"at":v,"d":d[0],"drill":d[1]}]
if p!=v: ops.insert(0,{"op":"track","net":net,"layer":L,"w":w,"pts":[p,v]})
print(json.dumps(ops))
