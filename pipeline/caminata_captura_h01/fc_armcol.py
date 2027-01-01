"""weapon, forearms and hands against trunk, legs and head, on the skinned mesh; and gap between butt and shoulder. armcol.py K clip ..."""
import bpy,sys,numpy as np;sys.path.insert(0,'/home/claude/scripts')
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import props2
r=np.load(''+__import__('os').environ.get('RIG','/home/claude/work/rig.npz')+'');N=[str(x) for x in r['names']];V=r['v'];W=r['W'];W=W/np.maximum(W.sum(1,keepdims=True),1e-9);tri=r['tri'];RR=r['R'];RH=r['head'];I={n:i for i,n in enumerate(N)};rng=np.random.default_rng(1)
def pts(kind,n=420):
    P=[]
    for o in props2.make(kind):
        me=o.data;me.calc_loop_triangles();v=np.array([x.co[:] for x in me.vertices]);t=np.array([x.vertices[:] for x in me.loop_triangles]);a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1);k=rng.choice(len(t),n,p=a/a.sum());u=rng.random((n,2));u[u.sum(1)>1]=1-u[u.sum(1)>1];P.append(v[t[k,0]]+u[:,:1]*(v[t[k,1]]-v[t[k,0]])+u[:,1:]*(v[t[k,2]]-v[t[k,0]]))
    return np.concatenate(P)
WP={'P':pts('pistol'),'S':pts('shotgun')}
_d=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12),(-.07,-1,.1),(.05,.08,1))]
def inside(tr,p):
    v=0
    for d in _d:
        o=Vector(p);n=0
        for _ in range(24):
            h=tr.ray_cast(o,d,3.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=3
ix=lambda f:[i for i,n in enumerate(N) if f(n)]
tor=ix(lambda n:n in('Hips','Spine','Chest','UpperChest','LeftShoulder','RightShoulder'));leg=ix(lambda n:any(k in n for k in('Leg','Foot','Toes','Knee')));hed=ix(lambda n:n in('Neck','Head'))
body_m=W[:,tor+leg].sum(1)>.8;head_m=W[:,hed].sum(1)>.8;S={f'{a} {s[0]}':W[:,ix(lambda n:n.startswith(s) and any(q in n for q in k))].sum(1)>.9 for s in('Left','Right') for a,k in(('antebrazo',('LowerArm',)),('mano',('Hand','Thumb','Index','Middle','Ring','Little')))}
K=int(sys.argv[1])
for c in sys.argv[2:]:
    d=np.load((c if c.endswith('.npz') else f'/home/claude/work/arm/{c}.npz'));n=len(d['G']);kind='S' if 'Shotgun' in c else 'P';out={};gap=[]
    for f in np.linspace(0,n-1 if K==1 else n-2,K).astype(int):
        A=np.einsum('bij,bkj->bik',d['G'][f],RR);t=d['H'][f]-np.einsum('bij,bj->bi',A,RH);P=np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',W,A),V)+W@t;tree=lambda m:BVHTree.FromPolygons([tuple(p) for p in P],[tuple(x) for x in tri[m[tri].all(1)]]);tb,th=tree(body_m),tree(head_m);R,p=d['G'][f,I['WeaponSocket_R']],d['H'][f,I['WeaponSocket_R']];w=WP[kind]@R.T+p
        def dep(tr,Q,mx=.09):
            m=0
            for q in Q:
                l,nn,_,ds=tr.find_nearest(Vector(q),mx)
                if l is not None and ds>.003 and (Vector(q)-l).dot(nn)<0 and ds>m and inside(tr,q): m=ds
            return m*1000
        for k,Q,tr in[('arma-cuerpo',w,tb),('arma-cabeza',w,th)]+[(k+'-cuerpo',P[m][::3],tb) for k,m in S.items()]: out.setdefault(k,[]).append((int(f),dep(tr,Q)))
        if kind=='S': b=np.array([0,-.36,.015])@R.T+p;l=tb.find_nearest(Vector(b));gap.append(l[3]*1000*(1 if (Vector(b)-l[0]).dot(l[1])>0 else -1))
    print(c,' '.join(f"{k} {max(x[1] for x in v):.0f}@{max(v,key=lambda x:x[1])[0]}" for k,v in out.items() if max(x[1] for x in v)>2),('| culata a %d..%d mm'%(min(gap),max(gap)) if gap else ''),flush=True)
