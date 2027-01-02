"""MUN=NN mu_valida.py : joins, one-frame jumps, floor, arms and legs inside the body, knees and elbows of every delivered clip -> cand/val_NN.json"""
from mu_final import *
import json,glob
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
O='/home/claude/work/V2/muertes/';IDb=clip('Idle');tri=rig['tri']
ix_=lambda f:[i for i,n in enumerate(N) if f(n)]
TRK_=SW[:,ix_(lambda n:n in('Hips','Spine','Chest','UpperChest'))].sum(1);TB=tri[(TRK_>.9)[tri].all(1)];VB=np.unique(TB);RI=np.full(len(V),-1);RI[VB]=np.arange(len(VB));TBl=[tuple(int(a) for a in x) for x in RI[TB]]
HEAD=tri[(SW[:,I['Head']]>.9)[tri].all(1)];VH=np.unique(HEAD);RH_=np.full(len(V),-1);RH_[VH]=np.arange(len(VH));THl=[tuple(int(a) for a in x) for x in RH_[HEAD]]
PT={s+k:np.where(SW[:,ix_(lambda n:n.startswith(s) and any(q in n for q in ks))].sum(1)>.9)[0][::p] for s in('Left','Right') for k,ks,p in(('Arm',('LowerArm','Hand','Thumb','Index','Middle','Ring','Little'),6),('Leg',('LowerLeg','Foot','Toes'),8))}
D_=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12))]
def inside(t,p):
    v=0
    for d in D_:
        o=Vector(p);n=0
        for _ in range(16):
            h=t.ray_cast(o,d,2.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=2
def clava(G,H,f):
    o={}
    for nm,vs,tl in(('tronco',VB,TBl),('cabeza',VH,THl)):
        P=skin_(G[f:f+1],H[f:f+1],vs)[0];t=BVHTree.FromPolygons([tuple(p) for p in P],tl);lo,hi=P.min(0),P.max(0)
        for k,q in PT.items():
            Y=skin_(G[f:f+1],H[f:f+1],q)[0];m=((Y>lo)&(Y<hi)).all(1);b=0
            for p in Y[m]:
                l,nn,_,ds=t.find_nearest(Vector(p),.2)
                if l is not None and ds>max(b,.008) and (Vector(p)-l).dot(nn)<0 and inside(t,p): b=ds
            if b: o[k+'>'+nm]=round(b*1000)
    return o
if __name__=='__main__':
    R={};fs=sorted(glob.glob(f'{O}H/{MUN}/cmp/*.npz'));rx=sys.argv[1].split(',') if len(sys.argv)>1 else None
    C={os.path.basename(f)[:-4]:np.load(f) for f in fs}
    rel=lambda d,f:(d['G'][f].astype(float),d['H'][f]-d['H'][f,0])
    def jo(a,b): e=np.linalg.norm(a[1]-b[1],axis=1).max()*1000;g=np.degrees(Ro.from_matrix(tr(a[0][1:])@b[0][1:]).magnitude()).max();return round(float(e),3),round(float(g),3)
    idl=(IDb[0][0],IDb[1][0]-IDb[1][0,0])
    for c,d in C.items():
        if rx and not any(c.startswith(x) for x in rx): continue
        G,H=d['G'].astype(float),d['H'];n=len(G);m={}
        if not c.startswith(('Down','GetUp')): m['entra']=jo(rel(d,0),idl)
        if c.startswith(('Hit','Stagger','GetUp')): m['sale']=jo(rel(d,-1),idl)
        if c.startswith('Knockdown'): m['sale']=jo(rel(d,-1),rel(C[c.replace('Knockdown','Down')+'_Idle'],0))
        if c.startswith('GetUp'): m['entra']=jo(rel(d,0),rel(C[c.replace('GetUp','Down')+'_Idle'],0))
        if c.startswith('Down'): m['bucle']=jo(rel(d,0),rel(d,-1))
        a=np.linalg.norm(np.diff(H[:,DI],2,axis=0),axis=2)*1000;nb=np.maximum(np.maximum(np.roll(a,2,0),np.roll(a,-2,0)),np.maximum(np.roll(a,3,0),np.roll(a,-3,0)));e=a-2.5*nb-1.5;i,j=np.unravel_index(e.argmax(),e.shape);m['salto']=(round(float(e[i,j]),1),DRV[j],int(i+1),round(float(a[i,j]),1))
        u=np.einsum('nij,nij->n',np.zeros((1,1,1)),np.zeros((1,1,1)));L=LOC(G)
        for F in full.values():
            for k_,b in((1,'LowerArm'),(-1,'LowerLeg')):
                up=G[:,I[F+('UpperArm' if 'Arm' in b else 'UpperLeg')]];lo=G[:,I[F+b]];h=up[:,:,0];an=np.degrees(np.arctan2((np.cross(up[:,:,1],lo[:,:,1])*h).sum(1),(up[:,:,1]*lo[:,:,1]).sum(1)))*k_;m.setdefault('flex',{})[F+b]=(round(float(an.min())),round(float(an.max())))
        q=medir(G,H);m.update({k:q[k] for k in('hunde','donde','z_cabeza','z_pecho','z_cadera')})
        fr=sorted({n-1,*np.linspace(0,n-1,9).astype(int).tolist()}) if not c.startswith('Death') else [n//3,n//2,n-1];cl={}
        for f in fr:
            for k,v in clava(G,H,f).items():
                if v>cl.get(k,(0,))[0]: cl[k]=(v,int(f))
        m['clava']=cl;R[c]=m
    json.dump({**(json.load(open(f'{O}cand/val_{MUN}.json')) if os.path.exists(f'{O}cand/val_{MUN}.json') and rx else {}),**R},open(f'{O}cand/val_{MUN}.json','w'),default=str)
    for c,m in R.items():
        w=[]
        for k in('entra','sale','bucle'):
            if k in m and(m[k][0]>.5 or m[k][1]>.05): w.append((k,m[k]))
        if m['hunde']>10: w.append(('hunde',m['hunde'],m['donde']))
        if m['salto'][0]>2: w.append(('salto',m['salto']))
        f=m['flex'];b=[(k,v) for k,v in f.items() if v[0]<-4 or v[1]>160]
        if b: w.append(('flex',b))
        cl={k:v for k,v in m['clava'].items() if v[0]>25}
        if cl: w.append(('clava',cl))
        if w: print(MUN,c,w)
    print(MUN,len(R),'clips revisados')
