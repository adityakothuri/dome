import json,sys
for name in sys.argv[1:]:
    m=json.load(open('state/placement/modules/%s.json'%name))
    bb=m['bounding_box']; print(name, bb, 'courtyards', m['courtyard_area_sum_mm2'], 'ratio %.2f'%(bb['area_mm2']/m['courtyard_area_sum_mm2']))
    sx=2.0; W=int(bb['w']*sx)+1; H=int(bb['h'])+1
    g=[[' ']*W for _ in range(H)]
    for p in m['parts']:
        sw=p['rot']%180!=0
        w,l=(p['courtyard_l'],p['courtyard_w']) if sw else (p['courtyard_w'],p['courtyard_l'])
        x0,x1,y0,y1=p['x']-w/2,p['x']+w/2,p['y']-l/2,p['y']+l/2
        lab=p['ref']
        for iy in range(int(y0+0.5),max(int(y0+0.5)+1,int(y1+0.5))):
            for ix in range(int(x0*sx+0.5),max(int(x0*sx+0.5)+1,int(x1*sx+0.5))):
                if 0<=iy<H and 0<=ix<W: g[iy][ix]='#'
        cx,cy=int(p['x']*sx-len(lab)/2),int(p['y'])
        for i,ch in enumerate(lab):
            if 0<=cy<H and 0<=cx+i<W: g[cy][cx+i]=ch
    for row in reversed(g): print('|'+''.join(row)+'|')
    for k in m['keepouts']: print('  keep', k)
    for pt in m['ports']: print('  port', pt['net'][:40], pt['x'], pt['y'], pt['side_of_box'], pt.get('current_A'))
