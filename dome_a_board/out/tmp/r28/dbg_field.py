import sys, json, math, collections
sys.path.insert(0,'scripts')
import floorplan_pack as fp, pack_checks5 as c5, outline
L=json.load(open(sys.argv[1])); mods=fp.load_modules()
fp.scope_alias(L.get('dropped'))
P={pl['id']:fp.Placed(pl,mods[pl['module']]) for pl in L['modules']}
X=c5.Ctx(L,P,L['board']['w'],L['board']['h'])
net=sys.argv[2]; n=int(sys.argv[3]); pt=(float(sys.argv[4]),float(sys.argv[5])); maxd=float(sys.argv[6]) if len(sys.argv)>6 else 3.0
cnt=collections.Counter()
for cols,rows in ((n,1),(1,n),(math.ceil(n/2),2),(2,math.ceil(n/2)),(math.ceil(n/3),3),(3,math.ceil(n/3)),(math.ceil(n/4),4),(4,math.ceil(n/4))):
  w,h=cols*1.0,rows*1.0
  for iy in range(-20,21):
    for ix in range(-20,21):
      x0,y0=round((pt[0]+ix*0.5)*4)/4-w/2, round((pt[1]+iy*0.5)*4)/4-h/2
      r=(x0,y0,x0+w,y0+h)
      if fp.pt_rect(pt[0],pt[1],r)>maxd: continue
      f=dict(id='t',net=net,amps=n,xb0=r[0],yb0=r[1],xb1=r[2],yb1=r[3])
      for m in c5.field_problems(X,f): cnt[m.split(' (')[0][:70]]+=1
for k,v in cnt.most_common(15): print(v,k)
