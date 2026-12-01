import sys,os
sys.path.insert(0,'state/placement'); sys.path.insert(0,'state/placement/defs')
import importlib, modlib
mod=importlib.import_module(sys.argv[1]); fn=sys.argv[2]
failed=[]
if hasattr(mod,'pour'):
    _p=mod.pour
    def pour(m, refs, boxes, why, near=None):
        for r in refs:
            try: _p(m,[r],boxes,why,near)
            except ValueError as e: failed.append(r)
    mod.pour=pour
_f=modlib.Module.fill
def fill(self, refs, box, *a, **k):
    for r in refs:
        try: _f(self,[r],box,*a,**k)
        except ValueError: failed.append(r)
    return box
modlib.Module.fill=fill
_ub=modlib.Module.unblock
keep={}
def ub(self):
    for k in list(self.parts):
        if k.startswith('_'): keep[k]=self.rect(k)
    _ub(self)
modlib.Module.unblock=ub
modlib.Module.build=lambda self: self
try:
    m=getattr(mod,fn)()
except Exception as e:
    import traceback; traceback.print_exc(); sys.exit()
if isinstance(m,list): m=m[0]
rs={r:m.rect(r) for r in m.parts}; rs.update(keep)
x0=min(r[0] for r in rs.values()); y0=min(r[1] for r in rs.values()); x1=max(r[2] for r in rs.values()); y1=max(r[3] for r in rs.values())
print('failed',failed,'box %.2f x %.2f'%(x1-x0,y1-y0))
sx=2.0; W=int((x1-x0)*sx)+1; H=int(y1-y0)+1
g=[[' ']*W for _ in range(H)]
for ref,r in rs.items():
    ch='.' if ref.startswith('_') else '#'
    for iy in range(int(r[1]-y0+0.5),max(int(r[1]-y0+0.5)+1,int(r[3]-y0+0.5))):
        for ix in range(int((r[0]-x0)*sx+0.5),max(int((r[0]-x0)*sx+0.5)+1,int((r[2]-x0)*sx+0.5))):
            if 0<=iy<H and 0<=ix<W and (g[iy][ix]==' ' or ch=='#'): g[iy][ix]=ch
    if not ref.startswith('_'):
        cx,cy=int(((r[0]+r[2])/2-x0)*sx-len(ref)/2),int((r[1]+r[3])/2-y0)
        for i,c in enumerate(ref):
            if 0<=cy<H and 0<=cx+i<W: g[cy][cx+i]=c
for row in reversed(g): print('|'+''.join(row)+'|')
