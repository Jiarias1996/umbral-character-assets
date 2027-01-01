"""true depth of arms and hands inside the body, and of one arm inside the other, on the real mesh (vertex inside by ray parity, distance to the surface).  tr_col.py step clip.npz ..."""
import sys;_a=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');from tr_hands import *
import os
dirs=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12),(-.07,-1,.1),(.05,.08,1))]
def inside(tr,p):
    v=0
    for d in dirs:
        o=Vector(p);n=0
        for _ in range(24):
            h=tr.ray_cast(o,d,3.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=3
LEG={s:W[:,ix(lambda n:n.startswith(s) and any(k in n for k in('Leg','Foot','Toes','Knee')))].sum(1) for s in AW};TR=W[:,ix(lambda n:n in('Hips','Spine','Chest','UpperChest'))].sum(1)
def dep(tr,P,vs):
    b=(0.,-1)
    lo=[]
    for i in vs:
        l,n,_,ds=tr.find_nearest(Vector(P[i]),.15)
        if l is not None and ds>.002 and (Vector(P[i])-l).dot(n)<0 and inside(tr,P[i]): lo.append((ds,i))
    lo.sort();return lo[-3] if len(lo)>2 else b
def check(f,st):
    d=np.load(f);G=d['G'].astype(float);H=d['H'].astype(float);R={}
    for k in range(0,len(G),st):
        P=skin(G[k],H[k])
        for F,O in(('Left','Right'),('Right','Left')):
            body=(AW[F]+UW[F]<.3);t={'tronco':mesh(P,body&(TR>.5)),'cabeza':mesh(P,body&(HW>.5)),'pierna':mesh(P,LEG['Left']+LEG['Right']>.6),'otro_brazo':mesh(P,AW[O]+UW[O]>.5)}
            for a,vs in(('mano',HV[F][::2]),('antebr',FV[F][::2])):
                for q,m in t.items():
                    if a=='antebr' and q=='cabeza': continue
                    x,i=dep(m,P,vs);e=R.setdefault((F[0]+' '+a,q),[0,0,0]);e[2]+=x>.004
                    if x>e[0]: e[0]=x;e[1]=k
        L=[mesh(P,LEG[s]>.9) for s in AW];vs=np.where(LEG['Right']>.93)[0][::4];x,i=dep(L[0],P,vs);e=R.setdefault(('pierna D','pierna I'),[0,0,0]);e[2]+=x>.004
        if x>e[0]: e[0]=x;e[1]=k
    m=len(range(0,len(G),st));print(os.path.basename(f)[:-4],' ; '.join(f'{a}/{b} {v[0]*1000:.0f}mm en {v[1]} ({v[2]}/{m})' for (a,b),v in R.items() if v[0]>.004) or 'sin choques > 4 mm',flush=True)
if __name__=='__main__':
    for f in _a[1:]: check(f,int(_a[0]))
