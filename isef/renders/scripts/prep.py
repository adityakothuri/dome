# copy newest renders into isef/renders, crop version row to one scale and take the company mark off old versions
import os,shutil,json,numpy as np,cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
D='/home/claude/isef/renders/'; F='fin/'; Q='rough/'
def pick(n,rn): return F+n+'.png' if os.path.exists(F+n+'.png') and os.path.getsize(F+n+'.png')>0 and os.path.exists(F+n+'.json') else Q+rn+'.png'
for n in('hero','exploded','inside','dock','section'):
    p=pick(n,'v_'+n); shutil.copy(p,D+n+'.png'); shutil.copy(p[:-4]+'.json',D+n+'.json'); print(n,p,Image.open(p).size)
L=['h_dome_A_v42_B_v11_assembly','h_dome_v50_assembly_20deg','h_dome_v53_assembly','h_dome_p1_assembly','h_rev14_product_assembly','h_tedx_on_dish_folded','mod0','mod1','mod2']
for n in L:
    p=pick(n,{'mod2':'v_mod2','h_dome_v50_assembly_20deg':'h50'}.get(n,n))
    if not os.path.exists(p): continue
    im=Image.open(p); k=im.size[0]/520 if n[0]=='h' else im.size[0]/520*1; a=np.array(im); 
    al=a[...,3]>8; ys,xs=np.where(al); cx,cy=(xs.min()+xs.max())//2,(ys.min()+ys.max())//2; s=int(im.size[0]*(.27 if n[0]=='h' else .29))
    x0,y0=max(0,cx-s),max(0,cy-s); im.crop((x0,y0,x0+2*s,y0+2*s)).resize((900,900),Image.LANCZOS).save(D+'v_'+n+'.png')
