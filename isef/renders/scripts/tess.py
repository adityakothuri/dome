import sys,os,glob,numpy as np,time
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def tess(src,dst,lin=0.08,ang=0.12):
    r=STEPControl_Reader(); r.ReadFile(src); r.TransferRoots(); s=r.OneShape()
    BRepMesh_IncrementalMesh(s,lin,False,ang,True)
    V=[];F=[];FI=[];n=0;k=0
    e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=TopoDS.Face_s(e.Current()); l=TopLoc_Location(); t=BRep_Tool.Triangulation_s(f,l)
        if t:
            tr=l.Transformation(); rev=f.Orientation()==TopAbs_REVERSED
            m=t.NbNodes()
            for i in range(1,m+1):
                p=t.Node(i).Transformed(tr); V.append((p.X(),p.Y(),p.Z()))
            for i in range(1,t.NbTriangles()+1):
                a,b,c=t.Triangle(i).Get()
                F.append((n+a-1,n+c-1,n+b-1) if rev else (n+a-1,n+b-1,n+c-1)); FI.append(k)
            n+=m;k+=1
        e.Next()
    V=np.array(V,'f4');F=np.array(F,'i4')
    np.savez(dst,v=V,f=F,fi=np.array(FI,'i4'))
    return V.min(0).round(1),V.max(0).round(1),len(F)
if __name__=='__main__':
    for src in sys.argv[2:]:
        d=os.path.join(sys.argv[1],os.path.splitext(os.path.basename(src))[0]+'.npz')
        t=time.time()
        try: a,b,n=tess(src,d); print(os.path.basename(src),a,b,n,round(time.time()-t,1),flush=True)
        except Exception as ex: print('ERR',src,ex,flush=True)
