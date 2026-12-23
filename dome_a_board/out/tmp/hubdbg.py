import sys
sys.path.insert(0,'state/placement'); sys.path.insert(0,'state/placement/defs')
import modlib
of=modlib.Module.fill
def fill(self, refs, box, *a, **k):
    try: return of(self, refs, box, *a, **k)
    except ValueError as e:
        print('FILL FAIL', e)
        for r,p in self.parts.items():
            x0,y0,x1,y1=self.rect(r); print('  %-7s x %5.1f..%5.1f  yr %5.1f..%5.1f rot %d'%(r,x0,x1,-y1,-y0,p['rot']))
        raise SystemExit
modlib.Module.fill=fill
import b03_hub
m=b03_hub.modules()[0]
for r,p in m.parts.items():
    x0,y0,x1,y1=m.rect(r); print('  %-7s x %5.1f..%5.1f  yr %5.1f..%5.1f rot %d'%(r,x0,x1,-y1,-y0,p['rot']))
