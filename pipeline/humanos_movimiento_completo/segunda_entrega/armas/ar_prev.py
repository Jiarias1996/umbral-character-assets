"""fast previews without Blender: the real skinned mesh as splatted points.   strip(rows,out)  rows: list of (label,Body,G,H,frames,view,kind)   kind: pistol/shotgun/None"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from PIL import Image,ImageDraw
def _pal(N):
    c=np.full((len(N),3),.62)
    for i,n in enumerate(N):
        if n.startswith('Left'): c[i]=(.45,.60,.78)
        elif n.startswith('Right'): c[i]=(.80,.56,.42)
        if 'Hand' in n or any(f in n for f in('Thumb','Index','Middle','Ring','Little')): c[i]=(.93,.76,.62)
        if n in('Head','Neck'): c[i]=(.90,.72,.58)
        if 'Foot' in n or 'Toes' in n: c[i]=c[i]*.55
        if n.endswith('Leg') or 'Knee' in n: c[i]=c[i]*.8
    return c
class Pts:
    C={}
    def __init__(s,B,n=90000):
        import os;r=s.r=None;s.B=B
    @staticmethod
    def get(B,path,n=70000):
        if path in Pts.C: return Pts.C[path]
        r=np.load(path);tri,v,W=r['tri'],r['v'],r['W'];T=v[tri];nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(nn,axis=1);nn=nn/np.maximum(ar[:,None],1e-12);g=np.random.default_rng(1);nm=[str(x) for x in r['names']]
        w0=W[tri].mean(1);hd=w0[:,[i for i,x in enumerate(nm) if 'Hand' in x or x=='Head' or any(f in x for f in('Thumb','Index','Middle','Ring','Little'))]].sum(1);p=ar*(1+3*hd);k=g.choice(len(tri),n,p=p/p.sum());u=g.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);P=T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0]);w=W[tri[k]];w=w[:,0]+u[:,:1]*(w[:,1]-w[:,0])+u[:,1:]*(w[:,2]-w[:,0]);ix=np.argsort(-w,axis=1)[:,:4];ww=np.take_along_axis(w,ix,1);ww=ww/ww.sum(1,keepdims=True);col=_pal(nm)[ix[:,0]]
        # eyes/face front dark mark to read the head direction
        Pts.C[path]=(P.astype(np.float32),nn[k].astype(np.float32),ix,ww.astype(np.float32),col.astype(np.float32));return Pts.C[path]
def boxpts(lo,hi,n,g):
    lo,hi=np.array(lo,float),np.array(hi,float);d=hi-lo;A=np.array([d[1]*d[2],d[0]*d[2],d[0]*d[1]]);ax=g.choice(3,n,p=A/A.sum());p=lo+g.random((n,3))*d;s=g.integers(0,2,n);N=np.zeros((n,3));i=np.arange(n);p[i,ax]=np.where(s,hi[ax],lo[ax]);N[i,ax]=np.where(s,1,-1);return p,N
_g=np.random.default_rng(0);GUN={}
def gun(k):
    if k in GUN: return GUN[k]
    if k=='pistol': b=[((-.0145,-.03,-.088),(.0145,.02,.018),1500),((-.013,-.04,.016),(.013,.145,.058),3000)]
    elif k=='cargador': b=[((-.0095,-.02,-.1),(.0095,.018,.012),900)]
    elif k=='cartucho': b=[((-.011,-.032,-.011),(.011,.033,.011),700)]
    else: b=[((-.018,-.055,0),(.018,.165,.062),3000),((-.0155,-.05,-.1),(.0155,-.006,.02),900),((-.017,-.38,-.08),(.017,-.06,.035),4000),((-.013,.16,.033),(.013,.64,.056),3000),((-.012,.16,.002),(.012,.56,.027),2500),((-.021,.19,-.012),(.021,.34,.03),2500)]
    q=[boxpts(l,h,n,_g) for l,h,n in b];P=np.concatenate([x[0] for x in q]);N=np.concatenate([x[1] for x in q])
    if k=='pistol': P=P+[0,0,.032]
    elif k=='shotgun': P=P+[0,.02,.03]
    elif k=='cargador': P=P+[0,0,.032]
    GUN[k]=(P,N);return GUN[k]
AZ={'s':90,'f':0,'q':35,'b':180,'z':-90,'Q':-35}
def shot(B,path,G,H,f,view,kind,W,Hh,sc,ctr=None,zc=.86,obj=None):
    P,Nn,ix,w,col=Pts.get(B,path);M=(G[f]@np.swapaxes(B.RR,1,2)).astype(np.float32);t=(H[f]-np.einsum('iab,ib->ia',M,B.RH)).astype(np.float32);p=0;n=0
    for j in range(4): m=M[ix[:,j]];p=p+(np.einsum('nab,nb->na',m,P)+t[ix[:,j]])*w[:,j:j+1];n=n+np.einsum('nab,nb->na',m,Nn)*w[:,j:j+1]
    c=col
    if kind:
        i=B.I['WeaponSocket_R'];q,qn=gun(kind);p=np.r_[p,q@G[f,i].T+H[f,i]];n=np.r_[n,qn@G[f,i].T];c=np.r_[c,np.tile([.13,.14,.17],(len(q),1))]
    if obj is not None: q,qn=gun(obj[0]);p=np.r_[p,q@obj[1].T+obj[2]];n=np.r_[n,qn@obj[1].T];c=np.r_[c,np.tile([.85,.12,.1],(len(q),1))]
    if ctr is None: ctr=H[f,1]
    if view=='t': x,y,dp=p[:,0]-ctr[0],p[:,1]-ctr[1],p[:,2];nz=n[:,2];cu=np.array([0,0,1.])
    else:
        a=np.radians(AZ[view]);r=np.array([np.cos(a),np.sin(a),0]);cu=np.array([np.sin(a),-np.cos(a),0]);x=(p-ctr)@r;y=p[:,2]-zc;dp=p@cu;nz=n@cu
    lit=unit_=n@np.array([.35,-.55,.75])*.5+.5;sh=(.35+.75*np.clip(lit,0,1))[:,None]*c;s=Hh/sc;u=(W/2+x*s).astype(int);v=(Hh/2-y*s).astype(int);im=np.full((Hh,W,3),.86)
    gy=int(Hh/2+zc*s) if view!='t' else Hh;im[min(gy,Hh-1):]=.70
    zb=np.full((Hh,W),-1e9);od=np.argsort(dp);R=1 if s<170 else 2
    for du in range(-R+1,R+1):
        for dv in range(-R+1,R+1):
            uu,vv=u[od]+du,v[od]+dv;k=(uu>=0)&(uu<W)&(vv>=0)&(vv<Hh);uu,vv,d=uu[k],vv[k],dp[od][k];sc_=sh[od][k];tmp=np.full((Hh,W),-1e9);ti=np.zeros((Hh,W),int);tmp[vv,uu]=d;ti[vv,uu]=np.arange(len(d));m=tmp>zb+(0 if (du,dv)==(0,0) else .012);zb[m]=tmp[m];im[m]=sc_[ti[m]]
    # silhouette edges between depths
    z=np.where(zb<-1e8,-9,zb);e=(np.abs(z-np.roll(z,1,1))>.06)|(np.abs(z-np.roll(z,1,0))>.06);e[0]=0;e[:,0]=0;im[e]*=.45;return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8))
def sheet(rows,out,W=110,Hh=170,sc=1.95,zc=.88,fix=False):
    """rows: dict(label,B,path,G,H,fr,view,kind[,obj])"""
    nc=max(len(r['fr']) for r in rows);S=Image.new('RGB',(nc*W,len(rows)*Hh),(200,200,200));D=ImageDraw.Draw(S)
    for j,r in enumerate(rows):
        for i,f in enumerate(r['fr']):
            ob=r.get('obj');ob=(ob['obj'],ob['objR'][f],ob['objP'][f]) if ob is not None and ob['objV'][f] else None
            S.paste(shot(r['B'],r['path'],r['G'],r['H'],f,r['view'],(r['kind'][i] if isinstance(r.get('kind'),list) else r.get('kind')),W,Hh,r.get('sc',sc),ctr=r['H'][r['fr'][0],1] if r.get('fix') else None,zc=r.get('zc',zc),obj=ob),(i*W,j*Hh));D.text((i*W+2,j*Hh+Hh-12),str(f),fill=(30,30,30))
        D.text((2,j*Hh+1),r['label'],fill=(180,0,0))
    S.save(out)
def rig(n): return '/home/claude/work/FC/rig.npz' if n=='01' else f'/home/claude/work/H/{n}/rig.npz'
def load(p): d=np.load(p);return d['G'].astype(float),d['H'].astype(float)
if __name__=='__main__':
    # ar_prev.py out.jpg view K W H  NN:dir:clip ...      dir: cmp/arm (work/H) or a folder
    import h_rt,os;out,view,K,W,Hh=sys.argv[1:6];K=int(K);rows=[];T={}
    for it in sys.argv[6:]:
        n,d,c=it.split(':');T.setdefault(n,h_rt.target(n));
        if d=='o': cand=[f'/home/claude/work/H/{n}/{x}/{c}.npz' for x in('cmp','arm')]
        elif d=='n': cand=[f'/home/claude/work/V2/armas/H/{n}/{x}/{c}.npz' for x in('cmp','arm')]+[f'/home/claude/work/H/{n}/{x}/{c}.npz' for x in('cmp','arm')]
        else: cand=[f'{d}/{c}.npz']
        if n=='01': cand=[f'/home/claude/work/{x}/{c}.npz' for x in('M/cmp','PK','N/arm')]
        p=[x for x in cand if os.path.exists(x)][0];G,H=load(p)
        for v in view.split(','): rows.append(dict(label=f'{n} {c} {v}',B=T[n],path=rig(n),G=G,H=H,fr=[int(round(x)) for x in np.linspace(0,len(G)-1,K)],view=v,kind='pistol' if 'Pistol' in c else 'shotgun' if 'Shotgun' in c else None))
    sheet(rows,out,int(W),int(Hh))
