"""fast dense strips: 30k shaded points of the real skin, z-buffer in numpy. strip(out, rows) rows=[(label, body, G, H, frames, view)]"""
import sys;sys.path.insert(0,'/home/claude/scripts');sys.path.insert(0,'/home/claude/work/V2/muertes/s')
import numpy as np,json
from PIL import Image,ImageDraw
class Skin:
    def __init__(s,n,k=42000):
        r=np.load('/home/claude/work/FC/rig.npz' if n=='01' else f'/home/claude/work/H/{n}/rig.npz');s.n=n;s.N=[str(x) for x in r['names']];s.RH=r['head'].astype(float);s.RR=r['R'].astype(float);v=r['v'].astype(float);W=r['W'].astype(float);tri=r['tri'];T=v[tri];nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(nr,axis=1);nr/=np.maximum(ar,1e-12)[:,None]
        g=np.random.default_rng(1);q=g.choice(len(tri),k,p=ar/ar.sum());u=g.random((k,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);s.P=T[q,0]+u[:,:1]*(T[q,1]-T[q,0])+u[:,1:]*(T[q,2]-T[q,0]);w=W[tri[q]];s.W=(w[:,0]+u[:,:1]*(w[:,1]-w[:,0])+u[:,1:]*(w[:,2]-w[:,0])).astype(np.float32);s.nr=nr[q].astype(np.float32)
        dom=s.W.argmax(1);col=np.zeros((k,3))
        for i,b in enumerate(s.N):
            c=(.62,.60,.56)
            if b in('Head','Neck'): c=(.85,.66,.55)
            elif 'Leg' in b or 'Knee' in b: c=(.35,.45,.72) if 'Left' in b else (.72,.42,.35)
            elif 'Foot' in b or 'Toes' in b: c=(.16,.22,.4) if 'Left' in b else (.4,.18,.14)
            elif any(x in b for x in('Hand','Thumb','Index','Middle','Ring','Little')): c=(.9,.72,.6)
            elif 'Arm' in b or 'Elbow' in b: c=(.45,.6,.85) if 'Left' in b else (.88,.55,.45)
            col[dom==i]=c
        # face darker front marks: eyes side
        h=s.N.index('Head');hd=dom==h;y=s.P[hd,1];f=y<np.percentile(y,18);ix=np.where(hd)[0][~f];col[ix]*=.55
        s.col=col.astype(np.float32);s.v=v;s.Wv=W
    def pose(s,G,H):
        M=G@np.swapaxes(s.RR,1,2);t=H-np.einsum('bij,bj->bi',M,s.RH);A=np.concatenate([M,t[:,:,None]],2).reshape(len(s.N),12).astype(np.float32);B=(s.W@A).reshape(-1,3,4);return np.einsum('pij,pj->pi',B[:,:,:3],s.P.astype(np.float32))+B[:,:,3],np.einsum('pij,pj->pi',B[:,:,:3],s.nr)
    def verts(s,G,H):
        M=G@np.swapaxes(s.RR,1,2);t=H-np.einsum('bij,bj->bi',M,s.RH);A=np.concatenate([M,t[:,:,None]],2).reshape(len(s.N),12);B=(s.Wv@A).reshape(-1,3,4);return np.einsum('pij,pj->pi',B[:,:,:3],s.v)+B[:,:,3]
AZ={'s':90,'f':0,'q':35,'b':180,'z':-90,'t':0,'w':-35}
L=np.array([.35,-.55,.76]);L/=np.linalg.norm(L)
def img(sk,G,H,view='s',sz=(150,150),scale=2.1,ctr=None,zc=.8,tilt=14):
    P,N=sk.pose(G,H);a=np.radians(AZ[view]);ctr=H[1] if ctr is None else ctr;P=P-[ctr[0],ctr[1],0]
    if view=='t': R=np.array([[1,0,0],[0,1,0],[0,0,1.]])
    else:
        d=np.array([np.sin(a),-np.cos(a),0]);r=np.array([np.cos(a),np.sin(a),0]);e=np.radians(tilt);fw=d*np.cos(e)+np.array([0,0,np.sin(e)]);up=np.cross(fw,r);R=np.stack([r,up,fw])
    w,h=sz;k=w/scale;zc_=0 if view=='t' else zc*np.cos(np.radians(tilt))
    def put(Im,Q,C,rad=1):
        q=Q@R.T;x=(q[:,0]*k+w/2);y=h/2-(q[:,1]-zc_)*k;D=q[:,2];X=[];Y=[];Z=[];K=[]
        for dx in range(rad+1):
            for dy in range(rad+1): X.append((x+dx*.5).astype(int));Y.append((y+dy*.5).astype(int));Z.append(D);K.append(C)
        X,Y,Z,K=np.concatenate(X),np.concatenate(Y),np.concatenate(Z),np.concatenate(K);m=(X>=0)&(X<w)&(Y>=0)&(Y<h);X,Y,Z,K=X[m],Y[m],Z[m],K[m];o=np.argsort(Z);Im[Y[o],X[o]]=K[o]
    I=np.ones((h,w,3),np.float32)*np.array([.80,.82,.84],np.float32)
    yy=(h/2-np.arange(h))/k+zc_   # floor lines
    if view!='t':
        e=np.radians(tilt);g=np.linspace(-1.5,1.5,7);gp=np.stack(np.meshgrid(np.linspace(-1.6,1.6,500),g),-1).reshape(-1,2);gp=np.r_[gp,gp[:,::-1]];off=np.array([ctr[0]%.5,ctr[1]%.5]);Q=np.c_[gp-off,np.zeros(len(gp))];put(I,Q,np.tile(np.array([[.70,.72,.74]],np.float32),(len(Q),1)),0)
    sh=P.copy();zz=P[:,2];sh[:,2]=0;shc=np.clip(.45+zz*.5,.45,.78)[:,None]*np.ones((1,3));o=np.argsort(-zz);
    q=sh@R.T;X=(q[:,0]*k+w/2).astype(int);Y=(h/2-(q[:,1]-zc_)*k).astype(int);m=(X>=0)&(X<w)&(Y>=0)&(Y<h);o=o[m[o]];I[Y[o],X[o]]=np.minimum(I[Y[o],X[o]],shc[o])
    lam=np.clip(N@L,0,1)*.75+.35;fc=(N@R[2])>-.1;C=np.clip(sk.col*lam[:,None],0,1);C[P[:,2]<-.012]=(1,0,0);put(I,P[fc],C[fc],1);return (I*255).astype(np.uint8)
def strip(out,rows,sz=(150,150),scale=2.1,zc=.8,follow=True,tilt=14):
    wm=max(len(r[4]) for r in rows);S=Image.new('RGB',(wm*sz[0],len(rows)*sz[1]),(255,255,255));d=ImageDraw.Draw(S)
    for j,(lb,sk,G,H,fr,v) in enumerate(rows):
        for i,f in enumerate(fr):
            f=min(int(f),len(G)-1);c=H[f,1] if follow is True else H[follow or 0,1];S.paste(Image.fromarray(img(sk,G[f],H[f],v,sz,scale,c,zc,tilt)),(i*sz[0],j*sz[1]));d.text((i*sz[0]+3,j*sz[1]+2),f'{lb if i==0 else ""} {f}{v}',fill=(10,10,10))
    S.save(out,quality=88)
if __name__=='__main__':   # mu_viz.py out.jpg step NN:clip:view ...
    import time;out,st=sys.argv[1],int(sys.argv[2]);rows=[];c={}
    for a in sys.argv[3:]:
        n,k,v=a.split(':');sk=c.setdefault(n,Skin(n));import os
        f=k if '/' in k else (f'/home/claude/work/M/cmp/{k}.npz' if n=='01' else f'/home/claude/work/H/{n}/cmp/{k}.npz');d=np.load(f);rows.append((f'{n} {os.path.basename(k)[:14]}',sk,d['G'].astype(float),d['H'].astype(float),list(range(0,len(d['G']),st)),v))
    t=time.time();strip(out,rows);print(time.time()-t)
