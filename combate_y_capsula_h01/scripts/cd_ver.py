"""laminas rapidas (sin Blender): cd_ver.py out.png alto cols vistas clip:f0:f1:paso ...   vistas: side,q,front,out,top separadas por coma; 'out' = desde afuera del vidrio"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cd_lib import *
from PIL import Image,ImageDraw
TRI=rig['tri'];BC=np.array([[1/3,1/3,1/3],[.7,.15,.15],[.15,.7,.15],[.15,.15,.7],[.45,.45,.1],[.1,.45,.45],[.45,.1,.45]])
AL_=np.arange(len(V));COL=np.zeros((len(V),3));
for i,b in enumerate(N): COL+=SW[:,i:i+1]*np.array((.95,.72,.58) if b in('Head','Neck') else (.95,.62,.25) if b.startswith('Left') and any(k in b for k in('Arm','Elbow')) else (.35,.62,.95) if b.startswith('Right') and any(k in b for k in('Arm','Elbow')) else (1.,.85,.3) if b.startswith('Left') and any(k in b for k in('Hand','Thumb','Index','Middle','Ring','Little')) else (.45,.85,1.) if b.startswith('Right') and any(k in b for k in('Hand','Thumb','Index','Middle','Ring','Little')) else (.8,.5,.2) if b.startswith('Left') else (.25,.45,.75) if b.startswith('Right') else (.7,.7,.66))
TC=COL[TRI].mean(1);TC[np.isin(TRI[:,0],HEAD)&(V[TRI].mean(1)[:,1]>hd('Head')[1]+.02)]=(.3,.2,.15)
VW=dict(side=90,q=40,front=0,out=0,back=180,qb=130,qr=-40,sider=-90)
def shot(Y,view,h,z0=-.06,z1=1.95,cen=(0,-.12)):
    k=h/(z1-z0);w=int(h*.72);im=np.full((h,w,3),(.09,.10,.12));zb=np.full(h*w,-1e9)
    T=Y[TRI];nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    if view=='top': ex,ey,ez=np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])
    else: a=np.radians(VW[view]);ez=np.array([np.sin(a),-np.cos(a),.0]);ex=np.cross([0,0,1.],ez);ey=np.array([0,0,1.])
    P_=np.einsum('sb,tbk->stk',BC,T).reshape(-1,3);c=np.tile(TC*(.35+.65*np.clip(nn@unit(ez+.5*ex+.6*ey),0,1))[:,None],(len(BC),1));c3=np.r_[cen,0]
    u=((P_-c3)@ex*k+w/2).astype(int);v=(h-1-((P_-c3)@ey-(z0 if view!='top' else -.9))*k).astype(int);d=P_@ez;ok=(u>=0)&(u<w)&(v>=0)&(v<h);ix=v[ok]*w+u[ok];o=np.argsort(d[ok]);f=im.reshape(-1,3);f[ix[o]]=c[ok][o]
    I_=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8));D=ImageDraw.Draw(I_)
    def pr(p): p=np.asarray(p)-c3;return (p@ex*k+w/2,h-1-(p@ey-(z0 if view!='top' else -.9))*k)
    th=np.linspace(0,2*np.pi,90);g=np.stack([Cen.c[0]+RAD*np.sin(th),Cen.c[1]-RAD*np.cos(th),0*th],1)
    D.line([pr(p) for p in g],fill=(90,140,150))
    if view in('side','sider'): D.line([pr([0,Cen.c[1]-RAD,0]),pr([0,Cen.c[1]-RAD,2.])],fill=(120,220,230));D.line([pr([0,Cen.c[1]+RAD,0]),pr([0,Cen.c[1]+RAD,2.])],fill=(120,220,230))
    return I_
def sheet(out,h,cols,views,jobs):
    fr=[]
    for j in jobs:
        k,*r=j.split(':');z=np.load(k if k.endswith('.npz') else CD+f'cmp/{k}.npz');G,H=z['G'].astype(float),z['H'].astype(float);Cen.c=np.array(z['cen']) if 'cen' in z.files else np.array([0.,DIST])
        fs=[int(x) for x in r[0].split(',')] if len(r)==1 else list(range(int(r[0]),min(int(r[1]),len(G)),int(r[2]))) if r else list(range(0,len(G),max(1,len(G)//cols)))
        Y=sk(G[fs],H[fs],AL_)
        for v in views.split(','):
            row=[]
            for f,y in zip(fs,Y): x=shot(y,v,h,cen=(y[HEAD,0].mean()*.4,y[HEAD,1].mean()*.5-.1) if v!='top' else(0,0));ImageDraw.Draw(x).text((3,2),(k[13:] if not row else '')+' '+str(f),fill=(255,255,0));row.append(x)
            for q in range(0,len(row),cols): fr.append(row[q:q+cols])
    w=fr[0][0].width;S=Image.new('RGB',(w*cols,h*len(fr)))
    for r_,row in enumerate(fr):
        for c,x in enumerate(row): S.paste(x,(c*w,r_*h))
    S.save(out,quality=90);print(S.size)
if __name__=='__main__': sheet(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5:])
