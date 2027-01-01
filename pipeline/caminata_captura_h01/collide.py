"""arm/hand vs torso/legs and leg-vs-leg penetration on the skinned mesh. args: npz [nframes]"""
import bpy,numpy as np,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
d=np.load(sys.argv[1]);r=np.load(sys.argv[3] if len(sys.argv)>3 else '/home/claude/work/rig.npz');N=[str(x) for x in r['names']];V=r['v'];W=r['W'];W=W/np.maximum(W.sum(1,keepdims=True),1e-9);tri=r['tri'];RR=r['R'];RH=r['head']
def ix(f): return [i for i,n in enumerate(N) if f(n)]
side=lambda s:{'hand':ix(lambda n:n.startswith(s) and any(k in n for k in('Hand','Thumb','Index','Middle','Ring','Little'))),'fore':ix(lambda n:n.startswith(s+'LowerArm')),'up':ix(lambda n:n.startswith(s+'UpperArm') or n.startswith(s+'Elbow'))}
legs={s:ix(lambda n:n.startswith(s) and any(k in n for k in('Leg','Foot','Toes','Knee'))) for s in('Left','Right')}
tor=ix(lambda n:n in('Hips','Spine','Chest','UpperChest'))
arm_all=W[:,ix(lambda n:any(k in n for k in('Arm','Hand','Shoulder','Elbow','Thumb','Index','Middle','Ring','Little')))].sum(1)
K=int(sys.argv[2]) if len(sys.argv)>2 else 22
fr=np.linspace(0,len(d['G'])-2,K).astype(int);out={}
def add(k,f,dep,n):
    o=out.setdefault(k,[]);o.append((f,dep*1000,n))
for f in fr:
    A=np.einsum('bij,bkj->bik',d['G'][f],RR);t=d['H'][f]-np.einsum('bij,bj->bi',A,RH);M=np.einsum('vb,bij->vij',W,A);P=np.einsum('vij,vj->vi',M,V)+W@t
    def tree(mask): t_=tri[mask[tri].all(1)];return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(x) for x in t_])
    body=tree(W[:,tor+legs['Left']+legs['Right']].sum(1)>.85)
    def depth(tr,sel,mx=.07):
        m=0;n=0
        for i in np.where(sel)[0]:
            l,nn,_,dist=tr.find_nearest(Vector(P[i]),mx)
            if l is not None and (Vector(P[i])-l).dot(nn)<0 and dist>.003: m=max(m,dist);n+=1
        return m,n
    for s in('Left','Right'):
        S=side(s)
        for k,b in S.items():
            sel=W[:,b].sum(1)>.9
            if k=='up': sel&=(abs(V[:,0])>.28)
            add(s+' '+k,f,*depth(body,sel))
    lt=tree(W[:,legs['Left']].sum(1)>.95);add('legs',f,*depth(lt,(W[:,legs['Right']].sum(1)>.95)&(V[:,2]<.66)))
for k,v in out.items(): print(f"{k:12s} max {max(x[1] for x in v):5.1f} mm  ",' '.join(f"{f}:{d_:.0f}({n})" for f,d_,n in v if n))
