"""the boot in the air passes clear of the other leg: a smooth sideways detour where the meshes touch; planted feet and joins untouched.  spread.py [cyc:]file ..."""
import sys;_w=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts')
import bpy,os
from polish import *
from mathutils.bvhtree import BVHTree;from mathutils import Vector
tri=rig['tri'];Wn=Wt/np.maximum(Wt.sum(1,keepdims=True),1e-9);_d=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12))]
ix_=lambda s:[i for i,n in enumerate(N) if n.startswith(s) and any(k in n for k in('Leg','Foot','Toes','Knee'))];ML,MR=(Wn[:,ix_(s)].sum(1)>.93 for s in('Left','Right'));TL=[tuple(x) for x in tri[ML[tri].all(1)]]
def ins(t,p):
    v=0
    for d in _d:
        o=Vector(p);n=0
        for _ in range(20):
            h=t.ray_cast(o,d,2.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=2
def touch(G,H,i):
    A=np.einsum('bij,bkj->bik',G[i],RR);t=H[i]-np.einsum('bij,bj->bi',A,RH);P=np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',Wn,A),V)+Wn@t;lo,hi=P[ML].min(0)-.005,P[ML].max(0)+.005;q=np.where(MR&(V[:,2]<.58))[0];q=q[((P[q]>lo)&(P[q]<hi)).all(1)][::2]
    if not len(q): return 0.,0.
    tl=BVHTree.FromPolygons([tuple(p) for p in P],TL);b=(0.,0.)
    for j in q:
        l,nn,k,ds=tl.find_nearest(Vector(P[j]),.06)
        if l is not None and ds>b[0] and ds>.001 and (Vector(P[j])-l).dot(nn)<0 and ins(tl,P[j]): b=(ds,V[j,2])
    return b
for f in _w:
    cyc=f.startswith('cyc:');f=f[4:] if cyc else f;d=dict(np.load(f));G,H=d['G'],d['H'];n=len(G)-1;add={s:np.zeros(n+1) for s in'LR'};first=None
    for it in range(6):
        fr=list(range(0,n,4));dep=np.zeros(n+1)
        for i in fr: dep[i],_=touch(G,H,i)
        if first is None: first=dep.max()
        if dep.max()<.002: break
        cl=clearance(G,H);DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);ax=DR[:,:,0]*[1,1,0];ax/=np.linalg.norm(ax,axis=1,keepdims=True);P=H[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-hc);A={s:H[:,I[F+'Foot']].copy() for s,F in full.items()}
        for s,F in full.items():
            o='R' if s=='L' else 'L';b=np.zeros(n+1)
            for i in np.where(dep>0)[0]:
                if cl[s][i]<cl[o][i]: continue
                j0=i
                t=np.arange(n+1);r=np.abs(t-i) if not cyc else np.minimum(np.abs(t-i),n-np.abs(t-i));b=np.maximum(b,(dep[i]*1.1+.002)*np.exp(-(r/float(os.environ.get('SP','13')))**2/2))
            m=np.clip((cl[s]-.002)/.008,0,1);m=(gf(np.minimum(m[:-1],1),3,mode='wrap') if cyc else gf(m,3));m=np.r_[m,m[0]] if cyc else m;m=np.minimum(m,np.clip((cl[s]-.001)/.004,0,1));m=gf(m,1.5,mode='wrap' if 0 else 'nearest')*(cl[s]>.001)
            if not cyc: t=np.arange(n+1);e=np.clip((np.minimum(t,n-t)-2)/12,0,1);m=m*e*e*(3-2*e)
            sg=1 if s=='L' else -1;u=b*m;u[-1]=u[0] if cyc else u[-1];A[s]+=ax*(sg*u)[:,None];add[s]+=u
        G2,H2,_=legs(G,P,A);G2[:,I['Root']],H2[:,I['Root']]=G[:,I['Root']],H[:,I['Root']]
        if not cyc:
            for q in(0,1,-2,-1): G2[q],H2[q]=G[q],H[q]
        G,H=G2,H2
    print(f.split('/')[-1],'roce mm',round(first*1000,1),'->',round(dep.max()*1000,1),'en',int(dep.argmax()),'desvio max L R mm',*[round(float(add[s].max()*1000),1) for s in'LR'],flush=True);d['G'],d['H']=G,H;np.savez(f,**d)
