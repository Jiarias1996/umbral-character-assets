"""the first tenths of every blow, knockdown and captured death: from Idle to the captured start in 0.2 to 0.35 s instead of 0.1, trunk first, arms after, feet with a step; same length, same frames from there on.  entrada.py NN [out]"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
n=sys.argv[1];B=body(n);N_=[str(x) for x in B.N];I={x:i for i,x in enumerate(N_)};par=np.array(B.par);par[0]=0
OUT=sys.argv[2] if len(sys.argv)>2 else f'/home/claude/work/F/{n}/cmp/'
def kids(i):
    o=[i]
    for j,p in enumerate(B.par):
        if p in o and j not in o: o.append(j)
    return o
LEG=('UpperLeg','LowerLeg','Foot','Toes','KneeHelper','Heel');ARM=('Shoulder','UpperArm','LowerArm','Hand','Elbow','Thumb','Index','Middle','Ring','Little','Socket')
REG=np.array([1. if any(k in x for k in LEG) else .92 if any(k in x for k in ARM) else .9 if x in('Head','Neck') else 1. if x in('Root','Hips') else .74 for x in N_])
KEY=[I[x] for x in('Hips','UpperChest','Head','LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg')]
S=lambda u:(lambda x:x*x*x*(x*(6*x-15)+10))(np.clip(u,0,1)**.7)
def at(G,H,g):
    a=np.floor(g).astype(int);w=(g-a);b=np.minimum(a+1,len(H)-1);sh=G[a].shape
    R=Ro.from_matrix(G[a].reshape(-1,3,3));D=(R.inv()*Ro.from_matrix(G[b].reshape(-1,3,3))).as_rotvec()*np.repeat(w,sh[1])[:,None];return (R*Ro.from_rotvec(D)).as_matrix().reshape(sh),H[a]*(1-w)[:,None,None]+H[b]*w[:,None,None]
def rot(v,w):
    a=np.cross(v,w);s=np.linalg.norm(a,axis=1);c=(v*w).sum(1);return Ro.from_rotvec(a/np.maximum(s,1e-9)[:,None]*np.arctan2(s,c)[:,None]).as_matrix()
def turn(G,H,p,Q):
    pv=H[:,p].copy()
    for i in kids(p): G[:,i]=Q@G[:,i];H[:,i]=pv+np.einsum('nij,nj->ni',Q,H[:,i]-pv)
def entry(G,H,E,a=12):
    i=np.arange(E+1);u=i/E;r0=2*(E-a)/E-1;g=a+E*(r0*u+(1-r0)*u*u/2);Gt,Ht=at(G,H,g);Lt,Ot=loc(B,Gt),off(B,Gt,Ht);L0,O0=loc(B,G[:1])[0],off(B,G[:1],H[:1])[0];W=S(u[:,None]/REG[None])
    R0=Ro.from_matrix(np.repeat(L0[None],E+1,0).reshape(-1,3,3));D=(R0.inv()*Ro.from_matrix(Lt.reshape(-1,3,3))).as_rotvec()*W.reshape(-1,1);L=(R0*Ro.from_rotvec(D)).as_matrix().reshape(Lt.shape);O=O0[None]*(1-W[...,None])+Ot*W[...,None];r=H[0,0]*(1-W[:,:1])+Ht[:,0]*W[:,:1]
    Gn=np.empty_like(Lt);Hn=np.empty_like(Ht)
    for j in range(len(N_)):
        if j==0: Gn[:,0]=L[:,0];Hn[:,0]=r
        else: p=par[j];Gn[:,j]=Gn[:,p]@L[:,j];Hn[:,j]=Hn[:,p]+np.einsum('nij,nj->ni',Gn[:,p],O[:,j])
    d={s:np.linalg.norm((Ht[-1]-H[0])[I[s+'Foot'],:2]) for s in('Left','Right')};first=max(d,key=d.get)
    for s in('Left','Right'):
        f,k,h=I[s+'Foot'],I[s+'LowerLeg'],I[s+'UpperLeg'];x0,x1=(0,1.) if min(d.values())<.04 else (0,.78) if s==first else (.22,1.)
        w=S((u-x0)/(x1-x0));A=H[0,f]*(1-w)[:,None]+Ht[:,f]*w[:,None];dd=np.linalg.norm(Ht[:,f,:2]-H[0,f,:2],axis=1).max();up=(min(.055,.28*dd) if dd>.04 else 0)*4*w*(1-w);A[:,2]+=up
        Rf=Ro.from_matrix(np.repeat(G[:1,f],E+1,0));Gf=(Rf*Ro.from_rotvec((Rf.inv()*Ro.from_matrix(Gt[:,f])).as_rotvec()*w[:,None])).as_matrix()
        P=Hn[:,h];l1=np.linalg.norm(Hn[:,k]-P,axis=1);l2=np.linalg.norm(Hn[:,f]-Hn[:,k],axis=1);dist=np.clip(np.linalg.norm(A-P,axis=1),.2,(l1+l2)*.9995)
        v1,v2=P-Hn[:,k],Hn[:,f]-Hn[:,k];ax=np.cross(v1,v2);ax/=np.maximum(np.linalg.norm(ax,axis=1),1e-9)[:,None];cur=np.arctan2(np.linalg.norm(np.cross(v1,v2),axis=1),(v1*v2).sum(1));want=np.arccos(np.clip((l1**2+l2**2-dist**2)/(2*l1*l2),-1,1));Q=Ro.from_rotvec(ax*(want-cur)[:,None]).as_matrix();turn(Gn,Hn,k,Q)
        turn(Gn,Hn,h,rot(Hn[:,f]-P,A-P));turn(Gn,Hn,f,Gf@tr(Gn[:,f]))
    Go,Ho=G.copy(),H.copy();Go[:E+1],Ho[:E+1]=Gn,Hn;Go[0],Ho[0]=G[0],H[0];Go[E],Ho[E]=G[E],H[E];return Go,Ho
sp=lambda H,a,b:np.linalg.norm(np.diff(H[a:b][:,KEY],axis=0),axis=2).max()*120
if __name__=='__main__':
    R=[]
    for f in sorted(glob.glob(f'/home/claude/work/F/{n}/cmp/*.npz')):
        c=os.path.basename(f)[:-4]
        if not(c.startswith(('Hit_','Knockdown_')) or c in('Stagger_Back','Death_Back','Death_Front','Death_Left','Death_Right','Death_Collapse','Death_Slow')): continue
        d=dict(np.load(f));
        if 'entrada' in d: continue
        G=d['G'].astype(float);G=Ro.from_matrix(G.reshape(-1,3,3)).as_matrix().reshape(G.shape);H=d['H'].astype(float);best=None
        G,H=suaviza(B,G,H,[x for x in N_ if any(k in x for k in('Thumb','Index','Middle','Ring','Little'))],1,min(90,len(H)-2),5.)
        if c in('Death_Collapse','Death_Slow'): d['G'],d['H'],d['entrada']=G.astype(np.float32),H,0;os.remove(OUT+c+'.npz') if os.path.lexists(OUT+c+'.npz') else 0;np.savez(OUT+c+'.npz',**d);continue
        for E in((24,30) if c.startswith('Hit') else (24,30,36,42)):
            g,h=entry(G,H,E);v=sp(h,0,E+8);ju=lambda q:np.linalg.norm(np.diff(q[E-3:E+5],2,axis=0),axis=2).max()*1000;v+=max(0,ju(h)-max(6,1.15*ju(H)))*.6
            if best is None or v<best[0]-.4: best=(v,E,g,h)
            if v<5: break
        v,E,g,h=best;R.append((c,round(sp(H,0,30),1),round(v,1),E,round(float(np.linalg.norm(np.diff(h[E-2:E+4],2,axis=0),axis=2).max()*1000),1)));d['G'],d['H'],d['entrada']=g.astype(np.float32),h,E
        p=OUT+c+'.npz'
        if os.path.lexists(p): os.remove(p)
        np.savez(p,**d)
    print(n,R,flush=True)
