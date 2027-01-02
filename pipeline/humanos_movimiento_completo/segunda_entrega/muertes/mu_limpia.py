"""MUN=NN mu_limpia.py : the captured starts and steps of this body, cleaned once: velocity kinks of the pelvis, tremor of the first frames, feet through the floor -> pase_ok/NN"""
from mu_final import *
import glob
O='/home/claude/work/V2/muertes/';os.makedirs(f'{O}pase_ok/{MUN}',exist_ok=True)
L_=[(os.path.basename(f)[:-4],f) for f in sorted(glob.glob(f'{O}pase/{MUN}/*.npz')) if not os.path.basename(f).startswith(('Down','GetUp'))]+[(c,W+(f'H/{MUN}/cmp/' if MUN!='01' else 'M/cmp/')+c+'.npz') for c in('Hit_Front','Hit_Back','Hit_Left','Hit_Right','Stagger_Back')]
IDb=clip('Idle');NL=np.array([0. if any(k in b for k in('Leg','Foot','Toes','Knee','Hips','Root')) else 1. for b in N])
for c,f in L_:
    d=np.load(f);G,H=d['G'].astype(float),d['H'];n=len(G);root=H[:,0].copy();P=H[:,1].copy();L=LOC(G)
    w=(1-smooth5((np.arange(n)-26)/14));Ls=smoothL(L,2.,w);L=np.where(NL[None,:,None,None]>0,Ls,L)
    for _ in range(3):
        q=np.linalg.norm(np.diff(P,2,axis=0),axis=1)*1000;nb=np.maximum.reduce([np.roll(q,2),np.roll(q,-2),np.roll(q,3),np.roll(q,-3)]);e=q-2.5*nb-.8;i=int(e.argmax())+1
        if e.max()<0: break
        v=np.exp(-.5*((np.arange(n)-i)/6.)**2)[:,None];P=P*(1-v)+gf(P,4.,axis=0,mode='nearest')*v
    for r,w,i in((0,smooth5(1-np.arange(n)/8),0),(0,smooth5(1-(n-1-np.arange(n))/8),n-1)):
        dv=Ro.from_matrix(tr(L[i])@LOC(IDb[0][:1])[0]).as_rotvec();L=L@Ro.from_rotvec((w[:,None,None]*dv[None]).reshape(-1,3)).as_matrix().reshape(L.shape);P=P+w[:,None]*(IDb[1][0,1]-IDb[1][0,0]-(P[i]-root[i]))
    g=GLO(L);g,P,ap=apoya(g,P,tol=.001,rounds=3);h=FK(g,P,root);np.savez(f'{O}pase_ok/{MUN}/{c}.npz',names=N,G=g.astype(np.float32),H=h,fps=120.,TV=d['TV'],travel=d['travel'])
print(MUN,len(L_),end=' ',flush=True)
