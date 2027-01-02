"""arms out of the body: where the forearm or the hand enter the trunk or the thighs, the whole arm turns about the shoulder just enough, smoothly in time. hinge(): an elbow only bends, the rest is turned at the shoulder"""
from p2_lib import *
skin=skinv
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.ndimage import maximum_filter1d
tri=rig['tri'];_d=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12))]
ix=lambda f:[i for i,n in enumerate(N) if f(n)]
WB=SW[:,ix(lambda n:n in('Hips','Spine','Chest','UpperChest','Neck','Head') or any(k in n for k in('UpperLeg','LowerLeg','Knee')))].sum(1);TB=tri[(WB>.85)[tri].all(1)];VB=np.unique(TB);RI=np.full(len(V),-1);RI[VB]=np.arange(len(VB));TB_=[tuple(x) for x in RI[TB]]
ARM={s:np.where(SW[:,ix(lambda n:n.startswith(s) and any(k in n for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little')))].sum(1)>.9)[0][::5] for s in('Left','Right')}
def inside(t,p):
    v=0
    for d in _d:
        o=Vector(p);n=0
        for _ in range(20):
            h=t.ray_cast(o,d,2.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=2
def need(G,H,f,mx=.11):
    """rotation vector (world) that each arm needs in frame f, and the depth"""
    P=skin(G[f:f+1],H[f:f+1],VB)[0];t=BVHTree.FromPolygons([tuple(p) for p in P],TB_);o={};lo,hi=P.min(0),P.max(0)
    for s,q in ARM.items():
        Y=skin(G[f:f+1],H[f:f+1],q)[0];k=((Y>lo)&(Y<hi)).all(1);best=(0,np.zeros(3))
        for p in Y[k]:
            l,nn,_,ds=t.find_nearest(Vector(p),mx)
            if l is not None and ds>.004 and ds>best[0] and (Vector(p)-l).dot(nn)<0 and inside(t,p): best=(ds,p)
        r=np.zeros(3)
        if best[0]:
            p=best[1];l=np.array(t.find_nearest(Vector(p),mx)[0]);v=l-p;v=v*(1+.004/max(best[0],1e-6));a=p-H[f,I[s+'UpperArm']];r=np.cross(a,v)/max((a@a),.03)
        o[s]=(best[0],r)
    return o
def unclip(G,H,rounds=6,step=3,sig=5,lock=1,verb=True):
    n=len(G);fr=np.arange(0,n,step);root=H[:,0]
    for k in range(rounds):
        o=[need(G,H,f) for f in fr];dm={s:max(x[s][0] for x in o) for s in ARM}
        if verb: print('  brazo en cuerpo mm',{s:round(v*1000) for s,v in dm.items()})
        if max(dm.values())<.008 or k==rounds-1: break
        for s in ARM:
            r=np.stack([np.interp(np.arange(n),fr,[x[s][1][a] for x in o]) for a in range(3)],1);m=np.linalg.norm(r,axis=1)
            if m.max()<1e-4: continue
            M_=maximum_filter1d(m,2*sig+1);ok=np.where(m>.25*m.max())[0];u=gf(r[ok[np.abs(np.arange(n)[:,None]-ok[None]).argmin(1)]],sig,axis=0,mode='nearest');u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);v=gf(u*M_[:,None],sig*.8,axis=0,mode='nearest');e=np.minimum(1,np.arange(n)/5.) if lock>=0 else np.ones(n)
            if lock>0: e=e*np.minimum(1,np.arange(n)[::-1]/5.)
            R_=Ro.from_rotvec(v*e[:,None]).as_matrix()
            for i,b in enumerate(N):
                if b.startswith(s) and any(x in b for x in('Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little')): G[:,i]=R_@G[:,i]
        H=FK(G,H[:,1],root)
    return G,H
def hinge(G):
    for s in('Left','Right'):
        u,l=I[s+'UpperArm'],I[s+'LowerArm'];y,f,x=G[:,u,:,1],G[:,l,:,1],G[:,u,:,0];c=np.cross(y,f);be=np.degrees(np.arcsin(np.clip(np.linalg.norm(c,axis=1),0,1)));be=np.where((y*f).sum(1)<0,180-be,be);c/=np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-6)
        c*=np.where((c*x).sum(1)<-.5,-1,1)[:,None];a=np.arctan2((np.cross(x,c)*y).sum(1),(x*c).sum(1))*smooth5((be-12)/20);R_=Ro.from_rotvec(y*a[:,None]).as_matrix();G[:,u]=R_@G[:,u]
        g=G[:,l];xl=g[:,:,0];cp=G[:,u,:,0]-(G[:,u,:,0]*f).sum(1)[:,None]*f;cp/=np.linalg.norm(cp,axis=1,keepdims=True);b=np.arctan2((np.cross(xl,cp)*f).sum(1),(xl*cp).sum(1))*smooth5((np.abs(np.degrees(a))-3)/12)*.0
        print('  torsion de humero grados max',s,round(float(np.degrees(np.abs(a)).max())))
    return helpers(G)

ARMV={s:ix(lambda n:n.startswith(s) and any(k in n for k in('UpperArm','LowerArm','Hand','Elbow','Thumb','Index','Middle','Ring','Little'))) for s in('Left','Right')}
OB={s:(lambda T:(T,np.unique(T)))(tri[(SW[:,ARMV[s]].sum(1)>.8)[tri].all(1)]) for s in ARMV}
def apart(G,H,mv,rounds=9,step=2,sig=6,gap=.006):
    """the arm mv (Left/Right) goes around the other arm instead of through it"""
    ot='Right' if mv=='Left' else 'Left';T,VBo=OB[ot];r_=np.full(len(V),-1);r_[VBo]=np.arange(len(VBo));T_=[tuple(x) for x in r_[T]];q=np.where(SW[:,ARMV[mv]].sum(1)>.9)[0][::4];n=len(G);fr=np.arange(0,n,step);root=H[:,0]
    for k in range(rounds):
        o=[]
        for f in fr:
            P=skin(G[f:f+1],H[f:f+1],VBo)[0];Y=skin(G[f:f+1],H[f:f+1],q)[0];lo,hi=P.min(0),P.max(0);c=((Y>lo)&(Y<hi)).all(1);b=(0,None,None)
            if c.any():
                t=BVHTree.FromPolygons([tuple(p) for p in P],T_)
                for p in Y[c]:
                    l,nn,_,d=t.find_nearest(Vector(p),.12)
                    if l is not None and d>max(b[0],.002) and (Vector(p)-l).dot(nn)<0 and inside(t,p): b=(d,p,np.array(l))
            r=np.zeros(3)
            if b[0]: v=(b[2]-b[1])*(1+gap/b[0]);a=b[1]-H[f,I[mv+'UpperArm']];r=np.cross(a,v)/max(a@a,.03)
            o.append((b[0],r))
        m=max(x[0] for x in o);print('  brazos cruzados mm',round(m*1000))
        if m<.004 or k==rounds-1: break
        r=np.stack([np.interp(np.arange(n),fr,[x[1][a] for x in o]) for a in range(3)],1);m=np.linalg.norm(r,axis=1);ok=np.where(m>.25*m.max())[0];u=gf(r[ok[np.abs(np.arange(n)[:,None]-ok[None]).argmin(1)]],sig,axis=0,mode='nearest');u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);v=gf(u*maximum_filter1d(m,2*sig+1)[:,None],sig*.8,axis=0,mode='nearest')*(np.minimum(1,np.arange(n)/8.)*np.minimum(1,np.arange(n)[::-1]/8.))[:,None];R_=Ro.from_rotvec(v).as_matrix()
        for i,b in enumerate(N):
            if b.startswith(mv) and any(x in b for x in('Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little')): G[:,i]=R_@G[:,i]
        H=FK(G,H[:,1],root)
    return G,H
