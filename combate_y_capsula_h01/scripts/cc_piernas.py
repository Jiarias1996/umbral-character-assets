"""separates the thighs: where one leg enters the other, both knees swivel out about the hip-ankle line (feet and pelvis untouched), smooth in time. cc_piernas.py in.npz out.npz"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from pk_lib import *
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
tri=rig['tri'];T={s:tri[(SW[:,[i for i,b in enumerate(N) if b.startswith(F) and any(k in b for k in('Leg','Knee','Foot','Toes'))]].sum(1)>.9)[tri].all(1)] for s,F in full.items()}
VI={s:np.unique(t) for s,t in T.items()};RM={s:(lambda r:(r.__setitem__(VI[s],np.arange(len(VI[s]))),r)[1])(np.full(len(V),-1)) for s in T};dr=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12))]
def ins(t,p):
    v=0
    for d in dr:
        o=Vector(p);n=0
        for _ in range(20):
            h=t.ray_cast(o,d,2.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=2
def depth(G,H,f):
    a=skinv(G[f:f+1],H[f:f+1],VI['L'])[0];b=skinv(G[f:f+1],H[f:f+1],VI['R'])[0];t=BVHTree.FromPolygons([tuple(p) for p in a],[tuple(x) for x in RM['L'][T['L']]]);lo,hi=a.min(0),a.max(0);q=np.where(((b>lo)&(b<hi)).all(1))[0][::2];m=0;z=0
    for j in q:
        l,nn,_,d=t.find_nearest(Vector(b[j]),.08)
        if l is not None and d>m and (Vector(b[j])-l).dot(nn)<0 and ins(t,b[j]): m=d;z=b[j][2]
    return m,z
def depthn(G,H,f):
    """deepest point below the knee: depth and horizontal way out for the right leg"""
    a=skinv(G[f:f+1],H[f:f+1],VI['L'])[0];b=skinv(G[f:f+1],H[f:f+1],VI['R'])[0];t=BVHTree.FromPolygons([tuple(p) for p in a],[tuple(x) for x in RM['L'][T['L']]]);lo,hi=a.min(0),a.max(0);q=np.where(((b>lo)&(b<hi)&(b[:,2:]<.34)).all(1))[0][::2];m=0;v=np.zeros(3)
    for j in q:
        l,nn,_,d=t.find_nearest(Vector(b[j]),.08)
        if l is not None and d>m and (Vector(b[j])-l).dot(nn)<0 and ins(t,b[j]): m=d;v=np.array(nn)*[1,1,0]
    return m,v/max(np.linalg.norm(v),1e-6)
def swivel(G,H,th):
    G=G.copy();P=H[:,1].copy()
    for s,F in full.items():
        u,l,f=I[F+'UpperLeg'],I[F+'LowerLeg'],I[F+'Foot'];ax=unit(H[:,f]-H[:,u]);sg=1 if s=='L' else -1
        # outward for a knee bent forwards: the sign comes from the side of the leg
        k=H[:,l]-(H[:,u]+ax*((H[:,l]-H[:,u])*ax).sum(1,keepdims=True));lat=G[:,1]@RR[1].T@np.array([sg,0,0.]);sgn=np.sign((np.cross(ax,k)*lat).sum(1));r=np.linalg.norm(k,axis=1)
        sgn=np.where(sgn==0,1,sgn);R=eqrot(ax,gf(sgn,3,mode='nearest')*np.radians(th));G[:,u]=R@G[:,u];G[:,l]=R@G[:,l];G[:,I[F+'KneeHelper']]=sl(G[:,u],G[:,l],.5)
    return G
def boots(G,H,root,fr,gate=0):
    """a boot that goes through the other one: the one that travels passes beside it"""
    n=len(G);off={s:np.zeros((n,3)) for s in'LR'};A={s:H[:,I[F+'Foot']].copy() for s,F in full.items()};v={s:gf(np.linalg.norm(np.gradient(A[s][:,:2],axis=0),axis=1),4,mode='nearest') for s in'LR'};lift={s:A[s][:,2] for s in'LR'}
    G1,H1=G,H;w=smooth5(np.minimum(np.arange(n),np.arange(n)[::-1])/12.)[:,None]
    for it in range(5):
        r=[depthn(G1,H1,f) for f in fr];d=np.array([x[0] for x in r])
        if d.max()<.006: break
        for s,sg in(('R',1),('L',-1)):
            push=np.zeros((n,3))
            o='L' if s=='R' else 'R'
            for f,(m,u) in zip(fr,r):
                if m>.003 and v[s][f]>v[o][f]:
                    e=u*sg*(m+.003);a,b=max(f-10,0),min(f+11,n);q=np.linalg.norm(push[a:b],axis=1)<np.linalg.norm(e);push[a:b][q]=e
            off[s]+=gf(push,6,axis=0,mode='nearest')*1.25*(smooth5((gf(v[s],3)*1000-gate*.3)/(gate*1.2))[:,None] if gate else 1)
        tg={s:A[s]+off[s]*w for s in'LR' if np.abs(off[s]).max()>1e-5};G1,P1=legs(G,H[:,1],tg,bend=4.)
        for F in full.values(): G1[:,I[F+'KneeHelper']]=sl(G1[:,I[F+'UpperLeg']],G1[:,I[F+'LowerLeg']],.5)
        q=w[:,0]==0;G1[q]=G[q];P1[q]=H[q,1];H1=FK(G1,P1,root)
    sl_=max((np.linalg.norm(np.gradient(off[s]*w,axis=0),axis=1)*1000*(v[s]*1000<.7)).max() for s in'LR')
    return G1,H1,max(np.linalg.norm(o*w,axis=1).max() for o in off.values()),sl_
def run(a,b):
    z=dict(np.load(a));G0,H0=z['G'].astype(float),z['H'].astype(float);n=len(G0);ST=4;fr=np.r_[np.arange(0,n-1,ST),n-1];root=H0[:,0].copy();d0=np.array([depth(G0,H0,f)[0] for f in fr])
    ac=lambda H:np.linalg.norm(H[2:]-2*H[1:-1]+H[:-2],axis=2)[:,1:].max()*120**2/9.81
    sc=lambda d:d.max()+4*np.maximum(d-.008,0).mean();d=d0;G,H,mv,sl_=G0,H0,0,0;B=(sc(d0),)
    if max(depthn(G0,H0,f)[0] for f in fr)>.006:
        for g in(0,.3,.6,1,1.6,2.5):
            G1,H1,m1,s1=boots(G0,H0,root,fr,g);d1=np.array([depth(G1,H1,f)[0] for f in fr]);q=sc(d1)+max(s1-1,0)*.004+max(ac(H1)-ac(H0)-2,0)*.006
            if q<B[0]: B=(q,);d,G,H,mv,sl_=d1,G1,H1,m1,s1
    best=(sc(d),d,G,H);th=np.zeros(n);w=smooth5(np.minimum(np.arange(n),np.arange(n)[::-1])/18.)
    for it in range(6):
        if d.max()<.008: break
        need=maximum_filter1d(np.interp(np.arange(n),fr,np.maximum(d-.004,0)),2*ST+1);th=np.minimum(th+need*1000*.5,14);tt=gf(maximum_filter1d(th,13),9,mode='nearest')*w
        G1=swivel(G,H,tt);H1=FK(G1,H[:,1],root);d=np.array([depth(G1,H1,f)[0] for f in fr])
        if sc(d)<best[0]: best=(sc(d),d,G1,H1)
    _,d,G1,H1=best;FT=[I[F+b] for F in full.values() for b in('Foot','Toes')]
    sp=lambda H:np.linalg.norm(H[2:]-2*H[1:-1]+H[:-2],axis=2)[:,1:].max()*120**2/9.81
    print(os.path.basename(a),f'piernas {d0.max()*1000:.0f} -> {d.max()*1000:.0f} mm, mas de 10 mm {np.mean(d0>.010):.2f} -> {np.mean(d>.010):.2f}, bota corre {mv*1000:.0f} mm, apoyada resbala {sl_:.1f} mm/c, acel {sp(H0):.1f} -> {sp(H1):.1f} g, puntas {np.abs(H1[[0,-1]]-H0[[0,-1]]).max()*1000:.3f}',flush=True);z['G']=G1;z['H']=H1;np.savez(b,**z)
if __name__=='__main__': run(*sys.argv[1:3])
