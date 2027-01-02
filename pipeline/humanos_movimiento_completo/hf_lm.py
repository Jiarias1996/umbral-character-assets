"""front bake (colour + relief) with a grid in millimetres, to read landmarks.  hf_lm.py NN out.png x0 x1 z0 z1 pxmm [mode c|n|d] """
import sys;sys.path.insert(0,'/home/claude/scripts');from ex_ras import *
from PIL import Image,ImageDraw,ImageFont
import json,os
def bake(n,x0,x1,z0,z1,s,lines=True,mode='c'):
    d=np.load(f'/home/claude/work/H/{n}/fx/raw.npz');V=d['V']*1000;F=d['F'];T=V[F];k=(T[...,0].max(1)>x0)&(T[...,0].min(1)<x1)&(T[...,2].max(1)>z0)&(T[...,2].min(1)<z1)&(T[...,1].min(1)<20);T=T[k];im0=np.load(f'/home/claude/work/H/{n}/fx/im0.npy',mmap_mode='r');im2=None
    w,h=int((x1-x0)*s),int((z1-z0)*s);P=np.stack([(T[...,0]-x0)*s,(z1-T[...,2])*s],-1);gn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);gn/=np.linalg.norm(gn,axis=1,keepdims=True)+1e-9
    A=np.concatenate([d['FU'][k],d['FN'][k],np.repeat(gn[:,None],3,1)],2);a,dz,ti=raster(P,T[...,1],A,w,h);c=samp(im0,a[...,:2]).astype(float)
    if mode=='n': sh=np.clip((a[...,5:8]*np.array([-.5,-.6,.62])).sum(-1),0,1);c=np.repeat(sh[...,None]**.8,3,2)
    else: sh=np.clip(.35+.75*(a[...,2:5]*np.array([-.2,-.9,.35])).sum(-1),.2,1.2);c=c*sh[...,None]*1.5
    im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8));D=ImageDraw.Draw(im,'RGBA');f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
    if lines:
        for x in range(int(np.ceil(x0/5)*5),int(x1)+1,5): D.line([((x-x0)*s,0),((x-x0)*s,h)],fill=(0,255,255,110 if x%10 else 190));(D.text(((x-x0)*s+2,1),str(x),fill='yellow',font=f) if x%10==0 else 0)
        for z in range(int(np.ceil(z0/5)*5),int(z1)+1,5): D.line([(0,(z1-z)*s),(w,(z1-z)*s)],fill=(0,255,255,110 if z%10 else 190));D.text((2,(z1-z)*s),str(z),fill='yellow',font=f)
    return im,dz,ti
if __name__=='__main__':
    n,o=sys.argv[1:3];x0,x1,z0,z1,s=map(float,sys.argv[3:8]);im,_,_=bake(n,x0,x1,z0,z1,s,True,sys.argv[8] if len(sys.argv)>8 else 'c');im.save(o)
