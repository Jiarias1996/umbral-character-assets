"""which parts of the legs touch, when and how deep. legcol.py K file ..."""
import sys,bpy,numpy as np;from mathutils.bvhtree import BVHTree;from mathutils import Vector
r=np.load('/home/claude/work/rig.npz');N=[str(x) for x in r['names']];V=r['v'];W=r['W'];W=W/np.maximum(W.sum(1,keepdims=True),1e-9);tri=r['tri'];RR=r['R'];RH=r['head'];dr=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12))]
ix=lambda s:[i for i,n in enumerate(N) if n.startswith(s) and any(k in n for k in('Leg','Foot','Toes','Knee'))];L,R=(W[:,ix(s)].sum(1)>.93 for s in('Left','Right'));K=int(sys.argv[1]);zs=V[:,2]
def part(z): return 'muslo' if z>.55 else 'rodilla' if z>.38 else 'pierna' if z>.2 else 'bota'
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
for f in sys.argv[2:]:
    d=np.load(f);n=len(d['G'])-1;out=[]
    for i in np.linspace(0,n-1,min(K,n)).astype(int):
        A=np.einsum('bij,bkj->bik',d['G'][i],RR);t=d['H'][i]-np.einsum('bij,bj->bi',A,RH);P=np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',W,A),V)+W@t;tl=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(x) for x in tri[L[tri].all(1)]]);b=(0,'')
        q=np.where(R&(zs<.72))[0]
        lo,hi=P[L].min(0)-.005,P[L].max(0)+.005;q=q[((P[q]>lo)&(P[q]<hi)).all(1)][::2]
        for j in q:
            l,nn,k,ds=tl.find_nearest(Vector(P[j]),.06)
            if l is not None and ds>b[0] and ds>.002 and (Vector(P[j])-l).dot(nn)<0 and ins(tl,P[j]): b=(ds,part(zs[j]),tuple((P[j]-np.array(l)).round(3)))
        if b[0]: out.append(f'{i}:{b[0]*1000:.0f}{b[1]}')
    print(f.split('/')[-1],'sin roce' if not out else ' '.join(out),flush=True)
